from datetime import date

import pytest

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
