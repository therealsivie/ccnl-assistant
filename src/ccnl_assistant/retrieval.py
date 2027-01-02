"""Ricerca degli articoli: BM25 per le parole esatte, vettori per il significato, fusione dei due."""

import math
import re
from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import replace
from datetime import date
from typing import Literal

import psycopg

from ccnl_assistant.chunking import Chunk
from ccnl_assistant.db import chunk_in_vigore, id_piu_simili
from ccnl_assistant.embeddings import Embedder

# Oltre questa lunghezza un articolo non viene ricomposto: all'LLM arrivano solo le parti trovate. Restano divise solo
# le classificazioni del personale e i programmi di formazione. Con 8000 si perdeva la frase che distingue smart
# working e telelavoro, e la regola dell'uno finiva applicata all'altro.
MAX_ARTICOLO = 20000

Metodo = Literal["bm25", "vettori", "ibrido"]

# Parole troppo comuni per distinguere un articolo da un altro.
_STOPWORD = (
    "il lo la i gli le un una uno di a da in con su per tra fra e o che del dello della dei degli delle al allo alla "
    "ai agli alle dal dalla nel nella nei nelle sul sulla è sono ho ha hai mi ti si se non quanti quante quanto quanta "
    "come cosa qual quale quali quando chi"
)
STOPWORD = frozenset(_STOPWORD.split())


def tokenizza(testo: str) -> list[str]:
    """Divide in parole minuscole, senza stopword e senza vocali finali (ferie/feria -> fer).

    I numeri restano interi, punto delle migliaia compreso, e così i livelli come "c2".
    """
    token = []
    for parola in re.findall(r"\d+(?:\.\d+)*|\w+", testo.lower()):
        if parola in STOPWORD:
            continue
        token.append(parola.rstrip("aeiouàèéìòù") or parola)
    return token


def senza_nome(domanda: str, nome: str) -> str:
    """La domanda senza il nome del contratto, che non distingue un suo articolo da un altro.

    Per i vettori "contratto dei centri elaborazione dati" somiglia a tutti gli articoli che parlano di quei centri, e
    copre ciò che si chiede. Si tolgono almeno tre parole di fila del nome: due possono essere un termine del
    contratto ("rapporto di lavoro").
    """
    trovate = [m for m in re.finditer(r"\w+", domanda) if m.group().lower() not in STOPWORD]
    parole = [m.group().lower() for m in trovate]
    del_nome = [p for p in re.findall(r"\w+", nome.lower()) if p not in STOPWORD]
    terne = set(zip(del_nome, del_nome[1:], del_nome[2:], strict=False))
    via = {i + j for i in range(len(parole) - 2) if tuple(parole[i : i + 3]) in terne for j in range(3)}
    resto = domanda
    for i in sorted(via, reverse=True):
        resto = resto[: trovate[i].start()] + resto[trovate[i].end() :]
    # Se non resta niente da cercare, meglio la domanda com'è
    return " ".join(resto.split()) if len(via) < len(parole) else domanda


class BM25:
    """Un articolo vale di più se contiene le parole della domanda, soprattutto quelle rare.

    k1 frena le ripetizioni: la decima volta che una parola compare conta poco.
    b corregge per la lunghezza: un articolo lungo contiene più parole per caso.
    """

    def __init__(self, documenti: Sequence[str], k1: float = 1.5, b: float = 0.75):
        self._k1, self._b = k1, b
        self._frequenze = [Counter(tokenizza(d)) for d in documenti]
        self._lunghezze = [f.total() for f in self._frequenze]
        self._lunghezza_media = sum(self._lunghezze) / len(documenti) if documenti else 0.0
        self._documenti_con = Counter(termine for f in self._frequenze for termine in f)

    def _idf(self, termine: str) -> float:
        n, n_t = len(self._frequenze), self._documenti_con[termine]
        return math.log((n - n_t + 0.5) / (n_t + 0.5) + 1)

    def punteggi(self, domanda: str) -> list[float]:
        """Un punteggio per documento, nell'ordine dei documenti. Zero = nessuna parola in comune."""
        termini = set(tokenizza(domanda))
        risultato = []
        for frequenze, lunghezza in zip(self._frequenze, self._lunghezze, strict=True):
            punteggio = 0.0
            for termine in sorted(termini & frequenze.keys()):
                f = frequenze[termine]
                norma = self._k1 * (1 - self._b + self._b * lunghezza / self._lunghezza_media)
                punteggio += self._idf(termine) * f * (self._k1 + 1) / (f + norma)
            risultato.append(punteggio)
        return risultato


def reciprocal_rank_fusion(classifiche: Sequence[Sequence[str]], k: int = 60) -> list[str]:
    """Fonde più classifiche: ogni id riceve 1 / (k + posizione) da ciascuna e si sommano.

    Usa solo le posizioni, perché i punteggi di BM25 e la distanza coseno non sono confrontabili.
    """
    punteggi: defaultdict[str, float] = defaultdict(float)
    for classifica in classifiche:
        for posizione, id_ in enumerate(classifica, start=1):
            punteggi[id_] += 1 / (k + posizione)
    return sorted(punteggi, key=lambda id_: (-punteggi[id_], id_))


def ricomponi(trovati: Iterable[Chunk], tutti: Iterable[Chunk], limite: int = MAX_ARTICOLO) -> list[Chunk]:
    """Sostituisce ogni parte trovata con il suo articolo intero, una volta sola.

    Si cerca sulle parti, più precise, ma si risponde sull'articolo: l'eccezione a una regola sta spesso
    qualche paragrafo più sotto. Gli articoli lunghissimi restano divisi.
    """
    parti: defaultdict[tuple[str, str], list[Chunk]] = defaultdict(list)
    for c in tutti:
        parti[c.ccnl, c.articolo].append(c)
    risultato: dict[str, Chunk] = {}
    for c in trovati:
        sorelle = sorted(parti[c.ccnl, c.articolo], key=lambda s: s.parte)
        if c.parte and sum(len(s.testo) for s in sorelle) <= limite:
            c = replace(c, testo="\n\n".join(s.testo for s in sorelle), parte=0)
        risultato.setdefault(c.id, c)
    return list(risultato.values())


def campi_di_applicazione(trovati: Sequence[Chunk], tutti: Iterable[Chunk]) -> list[Chunk]:
    """Gli articoli che dicono a chi si applica il titolo di quelli trovati, se non ci sono già.

    Chi è escluso da un'indennità può stare scritto una volta sola, all'inizio del titolo: la ricerca non lo trova.
    L'articolo 1 no: riguarda il contratto intero, e su un singolo articolo non dice niente di più.
    """
    titoli = {c.titolo for c in trovati}
    gia = {"1"} | {c.articolo for c in trovati}
    campi = [
        c
        for c in tutti
        if c.titolo in titoli
        and c.articolo not in gia
        and re.search(r"(campo|sfera) di applicazione", c.rubrica, re.IGNORECASE)
    ]
    return ricomponi(campi, campi)


def cerca(
    conn: psycopg.Connection,
    embedder: Embedder,
    domande: Sequence[str],
    ccnl: str,
    giorno: date,
    k: int = 5,
    metodo: Metodo = "ibrido",
    candidati: int = 20,
) -> list[Chunk]:
    """I k articoli più pertinenti tra quelli del contratto validi quel giorno, più il loro campo di applicazione.

    `domande` contiene formulazioni diverse della stessa domanda. BM25 ne unisce le parole e dà una classifica sola:
    una formulazione senza parole del contratto trova articoli a caso, e con un voto suo peserebbe quanto le altre.
    I vettori ne danno una per formulazione, perché il significato si coglie sulla frase intera.

    Il filtro su contratto e data viene prima della ricerca: gli altri contratti e le altre versioni non sono candidati.
    """
    in_vigore = {c.id: c for c in chunk_in_vigore(conn, ccnl, giorno)}
    if not in_vigore:
        return []
    nome = next(iter(in_vigore.values())).nome
    domande = [senza_nome(d, nome) for d in domande]
    classifiche: list[list[str]] = []
    if metodo != "vettori":
        punteggi = BM25([c.testo_da_indicizzare() for c in in_vigore.values()]).punteggi(" ".join(domande))
        trovati = sorted((-p, id_) for id_, p in zip(in_vigore, punteggi, strict=True) if p > 0)
        classifiche.append([id_ for _, id_ in trovati[:candidati]])
    if metodo != "bm25":
        classifiche += [id_piu_simili(conn, embedder.domanda(d), ccnl, giorno, candidati) for d in domande]
    trovati = (in_vigore[id_] for id_ in reciprocal_rank_fusion(classifiche))
    primi = ricomponi(trovati, in_vigore.values())[:k]
    return primi + campi_di_applicazione(primi, in_vigore.values())
