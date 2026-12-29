from datetime import date

import pytest

from ccnl_assistant.db import versioni
from ccnl_assistant.load import carica, leggi_cartella
from ccnl_assistant.retrieval import cerca

ARTICOLO = "### Art. 1 — Ferie\n\nSpettano 20 giorni di ferie."


def scrivi(
    cartella, file, articoli=ARTICOLO, validita="dal 1° gennaio 2025 al 31 dicembre 2027", titolo="## TITOLO I — X"
):
    testo = f"# Contratto {file}\n\nValidità: {validita}\n\n{titolo}\n\n{articoli}\n"
    (cartella / f"{file}.md").write_text(testo, encoding="utf-8")


def test_due_contratti_insieme_non_si_mescolano(conn, embedder, tmp_path):
    scrivi(tmp_path, "commercio-2025-2027", ARTICOLO.replace("20", "26"))
    scrivi(tmp_path, "metalmeccanici-2025-2027")
    assert carica(conn, embedder, tmp_path) == 2
    for ccnl, giorni in [("commercio", "26"), ("metalmeccanici", "20")]:
        (trovato,) = cerca(conn, embedder, ["giorni di ferie"], ccnl, date(2026, 6, 1))
        assert (trovato.ccnl, trovato.nome) == (ccnl, f"Contratto {ccnl}-2025-2027")
        assert giorni in trovato.testo


@pytest.mark.parametrize(
    ("modifica", "errore"),
    [
        ({"articoli": "### Art. 1 - Ferie\n\nTesto"}, "intestazione non riconosciuta"),  # trattino corto
        ({"articoli": f"{ARTICOLO}\n\n{ARTICOLO}"}, "articoli ripetuti: 1"),
        ({"titolo": ""}, "prima del primo titolo"),
        ({"articoli": "Testo senza articoli"}, "nessun articolo"),
        ({"validita": "dal 1 gennaio 2025"}, "Validità"),
    ],
)
def test_un_file_scritto_male_si_ferma_e_dice_quale(tmp_path, modifica, errore):
    scrivi(tmp_path, "commercio-2025-2027", **modifica)
    with pytest.raises(ValueError, match=f"commercio-2025-2027.md: .*{errore}"):
        leggi_cartella(tmp_path)


def test_versioni_sovrapposte(tmp_path):
    scrivi(tmp_path, "commercio-2025-2027")
    scrivi(tmp_path, "commercio-2027-2029", validita="dal 1 dicembre 2027 al 31 dicembre 2029")
    with pytest.raises(ValueError, match="si sovrappongono"):
        leggi_cartella(tmp_path)


PAGHE = "### Tabella {} — Minimi\n\nValidità: {}\n\n| Livello | Mese |\n| --- | --- |\n| B | {} |"


def test_una_tabella_puo_valere_meno_del_contratto(conn, embedder, tmp_path):
    tabelle = [
        PAGHE.format("A", "dal 1 gennaio 2025 al 31 dicembre 2025", "983,16"),
        PAGHE.format("B", "dal 1 gennaio 2026 al 31 dicembre 2026", "1.003,16"),
    ]
    scrivi(tmp_path, "colf-2025-2027", "\n\n".join([ARTICOLO, *tabelle]))
    carica(conn, embedder, tmp_path)

    def in_vigore(giorno):
        return {c.id for c in cerca(conn, embedder, ["minimi livello B ferie"], "colf", giorno)}

    assert [(v.valido_dal.year, v.valido_al.year) for v in versioni(conn)] == [(2025, 2027)]  # le tabelle non contano
    ferie = "colf:art-1@2025-01-01"
    assert in_vigore(date(2025, 12, 31)) == {ferie, "colf:tabella-a@2025-01-01"}
    assert in_vigore(date(2026, 1, 1)) == {ferie, "colf:tabella-b@2026-01-01"}
    assert in_vigore(date(2027, 1, 1)) == {ferie}  # scaduta: meglio "non lo so" della paga vecchia


def test_una_tabella_fuori_dal_contratto_si_ferma(tmp_path):
    scrivi(tmp_path, "colf-2025-2027", PAGHE.format("A", "dal 1 gennaio 2028 al 31 dicembre 2028", "9"))
    with pytest.raises(ValueError, match="Tabella A: la validità .* è fuori"):
        leggi_cartella(tmp_path)
