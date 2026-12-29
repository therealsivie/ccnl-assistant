"""Chunking: trasforma il testo di un CCNL in un chunk per ogni articolo.

Struttura attesa del documento:

    # Titolo del contratto
    Versione: ...
    Validità: dal 1 gennaio 2025 al 31 dicembre 2027
    ## TITOLO IV — FERIE, PERMESSI E FESTIVITÀ
    ### Art. 30 — Ferie
    testo dell'articolo...
    ### Tabella A — Minimi retributivi
    Validità: dal 1 gennaio 2026 al 31 dicembre 2026

Un articolo o una tabella può avere una sua riga "Validità", quando dura meno del contratto: le paghe cambiano prima.
"""

import re
from collections import Counter
from dataclasses import dataclass
from datetime import date

MESI = {
    "gennaio": 1,
    "febbraio": 2,
    "marzo": 3,
    "aprile": 4,
    "maggio": 5,
    "giugno": 6,
    "luglio": 7,
    "agosto": 8,
    "settembre": 9,
    "ottobre": 10,
    "novembre": 11,
    "dicembre": 12,
}

# Il modello di embedding legge 512 token: 1200 caratteri di italiano ci stanno con margine.
MAX_CARATTERI = 1200

_DATA = rf"(\d+)°? ({'|'.join(MESI)}) (\d{{4}})"
VALIDITA = re.compile(rf"^Validità: dal {_DATA} al {_DATA}", re.MULTILINE)
NOME = re.compile(r"^# (.+)$", re.MULTILINE)
ARTICOLO = re.compile(r"^### (?:Art\. )?((?<=Art\. )\S+|Tabella \S+) — (.+)$", re.MULTILINE)
TITOLO = re.compile(r"^## (.+)$", re.MULTILINE)


@dataclass(frozen=True)
class Chunk:
    """Un articolo, o una sua parte se è lungo, con i metadati per filtrare e citare."""

    ccnl: str  # es. "servizi-digitali"
    titolo: str  # es. "TITOLO IV — FERIE, PERMESSI E FESTIVITÀ"
    articolo: str  # es. "30", oppure "Tabella A"
    rubrica: str  # es. "Ferie"
    testo: str  # il corpo dell'articolo, senza la riga di intestazione
    valido_dal: date
    valido_al: date  # ultimo giorno di validità, compreso
    parte: int = 0  # 0 = articolo intero, altrimenti 1, 2, 3...
    nome: str = ""  # il titolo del contratto, da mostrare a chi legge

    @property
    def id(self) -> str:
        """Identifica articolo e versione, es. "servizi-digitali:art-30@2025-01-01".

        Le parti di un articolo lungo aggiungono il loro numero: "...@2025-01-01#2".
        """
        nome = self.articolo.lower().replace(" ", "-") if self.e_tabella else f"art-{self.articolo}"
        id_articolo = f"{self.ccnl}:{nome}@{self.valido_dal.isoformat()}"
        return f"{id_articolo}#{self.parte}" if self.parte else id_articolo

    @property
    def e_tabella(self) -> bool:
        return self.articolo.startswith("Tabella ")

    @property
    def etichetta(self) -> str:
        """Come si cita: "Art. 30" oppure "Tabella A"."""
        return self.articolo if self.e_tabella else f"Art. {self.articolo}"

    def testo_da_indicizzare(self) -> str:
        """Il testo usato per la ricerca: aggiunge titolo e rubrica al corpo.

        Così un articolo che dice solo "26 giorni" porta con sé anche la parola "ferie".
        """
        return f"{self.titolo}\n{self.etichetta} — {self.rubrica}\n{self.testo}"


def pulisci(testo: str) -> str:
    """Toglie i commenti HTML, gli spazi a fine riga e le righe vuote ripetute.

    Tra due paragrafi resta al massimo una riga vuota. Il risultato non ha spazi
    o righe vuote all'inizio e alla fine.
    """
    testo = re.sub(r"<!--.*?-->", "", testo, flags=re.DOTALL)
    testo = "\n".join(riga.rstrip() for riga in testo.splitlines())
    return re.sub(r"\n{3,}", "\n\n", testo).strip()


def leggi_validita(testo: str) -> tuple[date, date]:
    """Legge le due date dalla riga "Validità: dal 1 gennaio 2025 al 31 dicembre 2027".

    Solleva ValueError se la riga non c'è.
    """
    trovata = VALIDITA.search(testo)
    if trovata is None:
        raise ValueError("riga 'Validità: dal ... al ...' non trovata")
    giorno_dal, mese_dal, anno_dal, giorno_al, mese_al, anno_al = trovata.groups()
    return (
        date(int(anno_dal), MESI[mese_dal], int(giorno_dal)),
        date(int(anno_al), MESI[mese_al], int(giorno_al)),
    )


def dividi(testo: str, massimo: int = MAX_CARATTERI) -> list[str]:
    """Divide un articolo lungo in parti, senza spezzare paragrafi, elenchi e tabelle se non è inevitabile.

    Prova prima a tagliare tra i paragrafi, poi tra le righe, poi tra le frasi.
    """
    if len(testo) <= massimo:
        return [testo]
    for separatore in ("\n\n", "\n", ". "):
        pezzi = testo.split(separatore)
        if len(pezzi) == 1:
            continue
        parti, corrente = [], ""
        for pezzo in pezzi:
            unito = corrente + separatore + pezzo if corrente else pezzo
            if corrente and len(unito) > massimo:
                parti.append(corrente)
                corrente = pezzo
            else:
                corrente = unito
        parti.append(corrente)
        return [sotto for parte in parti for sotto in dividi(parte, massimo)]
    return [testo]


def controlla_struttura(testo: str) -> None:
    for riga in re.findall(r"^###.*$", testo, re.MULTILINE):
        if not ARTICOLO.fullmatch(riga):
            raise ValueError(f"intestazione non riconosciuta: {riga!r}. Serve '### Art. 30 — Ferie'")
    if ARTICOLO.search(TITOLO.split(testo)[0]):
        raise ValueError("ci sono articoli prima del primo titolo ('## TITOLO I — ...')")
    numeri = Counter(numero for numero, _ in ARTICOLO.findall(testo))
    if doppi := [numero for numero, quanti in numeri.items() if quanti > 1]:
        raise ValueError(f"articoli ripetuti: {', '.join(doppi)}")


def chunk_per_articolo(testo: str, ccnl: str) -> list[Chunk]:
    """Divide un CCNL già pulito in un Chunk per articolo, o più d'uno se è lungo, nell'ordine del documento.

    Solleva ValueError se una parte del documento andrebbe persa: un articolo che manca in silenzio
    diventa un "non lo so" sbagliato.
    """
    # Solo l'inizio: più avanti possono esserci le validità dei singoli articoli
    periodo = leggi_validita(TITOLO.split(testo)[0])
    controlla_struttura(testo)
    trovato = NOME.search(testo)
    nome = trovato[1] if trovato else ccnl
    chunk: list[Chunk] = []
    # Il documento è una sequenza di TITOLI, ognuno con dentro i suoi articoli.
    # split() con gruppi di cattura restituisce: [prima, intestazione, corpo, intestazione, corpo, ...]
    titoli = TITOLO.split(testo)
    for titolo, corpo_titolo in zip(titoli[1::2], titoli[2::2], strict=True):
        articoli = ARTICOLO.split(corpo_titolo)
        for numero, rubrica, corpo in zip(articoli[1::3], articoli[2::3], articoli[3::3], strict=True):
            corpo = corpo.strip()
            dal, al = leggi_validita(corpo) if corpo.startswith("Validità:") else periodo
            if not periodo[0] <= dal <= al <= periodo[1]:
                raise ValueError(f"{numero}: la validità dal {dal} al {al} è fuori da quella del contratto")
            parti = dividi(corpo)
            for i, parte in enumerate(parti, start=1):
                numero_parte = i if len(parti) > 1 else 0
                chunk.append(Chunk(ccnl, titolo, numero, rubrica, parte, dal, al, numero_parte, nome))
    return chunk
