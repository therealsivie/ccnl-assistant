from datetime import date
from pathlib import Path

import pytest

from ccnl_assistant.chunking import Chunk, chunk_per_articolo, dividi, leggi_validita, pulisci

DATI = Path(__file__).parents[1] / "data"


def leggi_chunk(versione: str) -> dict[str, Chunk]:
    """I chunk di una versione del contratto, indicizzati per numero di articolo."""
    testo = (DATI / f"servizi-digitali-{versione}.md").read_text(encoding="utf-8")
    return {c.articolo: c for c in chunk_per_articolo(pulisci(testo), "servizi-digitali")}


def test_pulisci_toglie_commenti_e_righe_vuote_ripetute():
    sporco = "<!-- nota\nsu due righe -->\nriga 1   \n\n\n\nriga 2\n"
    assert pulisci(sporco) == "riga 1\n\nriga 2"


def test_pulisci_tratta_ogni_commento_da_solo():
    assert pulisci("<!-- a -->testo<!-- b -->") == "testo"


def test_leggi_validita():
    testo = "# Contratto\nValidità: dal 1 marzo 2022 al 31 dicembre 2024\n"
    assert leggi_validita(testo) == (date(2022, 3, 1), date(2024, 12, 31))


def test_leggi_validita_senza_la_riga():
    with pytest.raises(ValueError):
        leggi_validita("niente date qui")


def test_un_chunk_per_articolo():
    attuale = leggi_chunk("2025-2027")
    assert len(attuale) == 17
    assert list(attuale)[0] == "1"
    assert list(attuale)[-1] == "61"  # l'ultimo articolo non va perso


def test_metadati():
    ferie = leggi_chunk("2025-2027")["30"]
    assert ferie.id == "servizi-digitali:art-30@2025-01-01"
    assert ferie.titolo == "TITOLO IV — FERIE, PERMESSI E FESTIVITÀ"
    assert ferie.rubrica == "Ferie"
    assert ferie.valido_al == date(2027, 12, 31)


def test_il_testo_contiene_solo_il_suo_articolo():
    chunk = leggi_chunk("2025-2027")
    ferie = chunk["30"].testo
    assert ferie.startswith("Il lavoratore ha diritto")
    assert ferie.endswith("è considerata mese intero.")
    assert "TITOLO V" not in chunk["32"].testo  # il titolo successivo non finisce nell'articolo prima


def test_la_tabella_resta_intera():
    minimi = leggi_chunk("2025-2027")["40"].testo
    assert "| A1 | 3.400 euro |" in minimi
    assert "| D2 | 1.600 euro |" in minimi


def test_le_versioni_restano_distinte():
    vecchia, attuale = leggi_chunk("2022-2024"), leggi_chunk("2025-2027")
    assert vecchia["43"].id != attuale["43"].id
    assert "7 euro" in vecchia["43"].testo
    assert "8 euro" in attuale["43"].testo
    assert "50" not in vecchia  # il lavoro agile arriva solo con il rinnovo 2025


def test_dividi_taglia_dove_fa_meno_danni():
    assert dividi("breve", 10) == ["breve"]
    assert dividi("aaaa\n\nbbbb\n\ncccc", 10) == ["aaaa\n\nbbbb", "cccc"]  # tra i paragrafi
    assert dividi("aaaa\nbbbb\ncccc", 10) == ["aaaa\nbbbb", "cccc"]  # tra le righe
    assert dividi("parola" * 5, 10) == ["parola" * 5]  # niente punti in cui tagliare


def test_un_articolo_lungo_diventa_piu_parti():
    paragrafi = "\n\n".join(f"{n} " + "x" * 700 for n in range(3))
    testo = f"Validità: dal 1 gennaio 2025 al 31 dicembre 2025\n\n## TITOLO I — A\n\n### Art. 7 — Lungo\n\n{paragrafi}"
    chunk = chunk_per_articolo(testo, "prova")
    assert [c.id for c in chunk] == [f"prova:art-7@2025-01-01#{n}" for n in (1, 2, 3)]
    assert all(c.rubrica == "Lungo" for c in chunk)
