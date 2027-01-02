from dataclasses import replace
from datetime import date

import pytest

from ccnl_assistant.chunking import Chunk
from ccnl_assistant.db import chunk_in_vigore
from ccnl_assistant.retrieval import (
    BM25,
    MAX_ARTICOLO,
    campi_di_applicazione,
    cerca,
    reciprocal_rank_fusion,
    ricomponi,
    senza_nome,
    tokenizza,
)

CCNL = "servizi-digitali"
DOCUMENTI = [
    "Il preavviso per il livello C2 è di 30 giorni di calendario",
    "Il lavoratore ha diritto a 26 giorni di ferie retribuite",
    "Il buono pasto ha un valore di 8 euro",
]


def test_tokenizza():
    assert tokenizza("Quanto vale il livello C2? 1.950 euro") == ["val", "livell", "c2", "1.950", "eur"]


CED = "Contratto Collettivo Nazionale di Lavoro per i Dipendenti da Centri Elaborazione Dati (C.E.D.), Imprese ICT"
DOMESTICO = "Contratto collettivo nazionale di lavoro sulla disciplina del rapporto di lavoro domestico"


@pytest.mark.parametrize(
    ("domanda", "nome", "attesa"),
    [
        ("Paga base del CCNL dei centri elaborazione dati?", CED, "Paga base del CCNL dei ?"),
        ("Dipendenti dei centri di elaborazione dati: ferie", CED, "dei di : ferie"),
        ("Cessazione del rapporto di lavoro", DOMESTICO, "Cessazione del rapporto di lavoro"),  # un termine vero
        ("Chi inserisce dati ha un'indennità?", CED, "Chi inserisce dati ha un'indennità?"),
        ("Centri elaborazione dati", CED, "Centri elaborazione dati"),  # non resterebbe niente da cercare
        ("Quante ferie ho?", "", "Quante ferie ho?"),
    ],
)
def test_senza_nome(domanda, nome, attesa):
    assert senza_nome(domanda, nome) == attesa


def test_il_nome_del_contratto_non_entra_nella_ricerca(conn, embedder):
    giorno = date(2026, 6, 1)
    nome = chunk_in_vigore(conn, CCNL, giorno)[0].nome
    sola, con_nome = (
        [c.id for c in cerca(conn, embedder, [d], CCNL, giorno, metodo="bm25")]
        for d in ("valore del buono pasto", f"{nome}: valore del buono pasto")
    )
    assert con_nome == sola


def test_bm25_trova_il_termine_esatto():
    punteggi = BM25(DOCUMENTI).punteggi("livello C2")
    assert punteggi[0] > 0
    assert punteggi[1:] == [0, 0]


def test_bm25_premia_le_parole_rare():
    bm25 = BM25(DOCUMENTI)  # "giorni" è in due documenti, "ferie" in uno
    assert bm25.punteggi("ferie")[1] > bm25.punteggi("giorni")[1]


def test_bm25_calcolo_a_mano():
    # Un documento su due contiene "a1", una volta, e i documenti hanno la lunghezza media:
    # idf = ln((2 - 1 + 0.5) / (1 + 0.5) + 1) = ln 2, e la parte sulla frequenza vale 1.
    assert BM25(["a1 b1", "c1 d1"]).punteggi("a1") == pytest.approx([0.693147, 0], abs=1e-6)


def test_rrf():
    assert reciprocal_rank_fusion([["b", "c", "d"], ["d", "b", "c"]]) == ["b", "d", "c"]
    assert reciprocal_rank_fusion([["z"], ["a"]]) == ["a", "z"]  # a parità, ordine alfabetico
    assert reciprocal_rank_fusion([[], ["a"]]) == ["a"]


@pytest.mark.parametrize(
    ("giorno", "quanti"),
    [
        (date(2021, 12, 31), 0),
        (date(2022, 1, 1), 16),
        (date(2024, 12, 31), 16),  # ultimo giorno della vecchia versione, compreso
        (date(2025, 1, 1), 17),
        (date(2028, 1, 1), 0),
    ],
)
def test_in_vigore_vale_una_sola_versione(conn, giorno, quanti):
    assert len(chunk_in_vigore(conn, CCNL, giorno)) == quanti


@pytest.mark.parametrize("metodo", ["bm25", "vettori", "ibrido"])
@pytest.mark.parametrize(("giorno", "valore"), [(date(2023, 6, 1), "7 euro"), (date(2026, 6, 1), "8 euro")])
def test_cerca_nella_versione_giusta(conn, embedder, metodo, giorno, valore):
    risultati = cerca(conn, embedder, ["valore del buono pasto"], CCNL, giorno, k=3, metodo=metodo)
    assert risultati[0].articolo == "43"
    assert valore in risultati[0].testo
    assert all(c.valido_dal <= giorno <= c.valido_al for c in risultati)


def test_una_seconda_formulazione_aggiunge_risultati(conn, embedder):
    giorno = date(2026, 6, 1)
    sola = cerca(conn, embedder, ["zzz"], CCNL, giorno, metodo="bm25")
    insieme = cerca(conn, embedder, ["zzz", "buono pasto"], CCNL, giorno, metodo="bm25")
    assert sola == []
    assert insieme[0].articolo == "43"


def test_le_formulazioni_danno_a_bm25_un_voto_solo(conn, embedder):
    # Della domanda originale il contratto conosce solo parole generiche, come "anche" e "giorni".
    domande = [
        "Il ticket mi spettava anche nei giorni in cui lavoravo da casa?",
        "Il buono pasto spetta in lavoro agile?",
    ]
    assert cerca(conn, embedder, domande, CCNL, date(2023, 6, 15), metodo="bm25")[0].articolo == "43"


def test_nessun_contratto_in_vigore(conn, embedder):
    assert cerca(conn, embedder, ["ferie"], CCNL, date(2030, 1, 1)) == []


def parte(articolo: str, numero: int, testo: str) -> Chunk:
    return Chunk("prova", "T", articolo, "R", testo, date(2025, 1, 1), date(2025, 12, 31), numero)


def test_ricomponi_restituisce_l_articolo_intero_una_volta_sola():
    tutti = [parte("1", 1, "regola"), parte("1", 2, "eccezione"), parte("2", 0, "altro")]
    risultato = ricomponi([tutti[1], tutti[2], tutti[0]], tutti)
    assert [(c.articolo, c.parte, c.testo) for c in risultato] == [("1", 0, "regola\n\neccezione"), ("2", 0, "altro")]


def test_ricomponi_lascia_divisi_gli_articoli_lunghissimi():
    tutti = [parte("1", 1, "x" * MAX_ARTICOLO), parte("1", 2, "y")]
    assert ricomponi([tutti[1]], tutti) == [tutti[1]]


def test_con_un_articolo_arriva_il_campo_di_applicazione_del_suo_titolo():
    indennita = replace(parte("10", 0, "spetta"), titolo="INDENNITÀ")
    campo = replace(indennita, articolo="9", rubrica="Campo di applicazione")
    due_parti = [replace(campo, testo="esclusi", parte=1), replace(campo, testo="i part-time", parte=2)]
    altrove = replace(campo, articolo="20", titolo="APPRENDISTATO")
    del_contratto = replace(campo, articolo="1")
    aggiunti = campi_di_applicazione([indennita], [del_contratto, *due_parti, indennita, altrove])
    assert [(c.articolo, c.testo) for c in aggiunti] == [("9", "esclusi\n\ni part-time")]
    assert campi_di_applicazione([campo], [*due_parti, indennita]) == []  # c'è già
