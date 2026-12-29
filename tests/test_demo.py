from datetime import date
from pathlib import Path

import pytest

from ccnl_assistant.assistant import Fonte, Risposta, RispostaLLM
from ccnl_assistant.load import leggi_cartella
from ccnl_assistant.metrics import Caso
from demo import SoloMemoria, componi


def test_componi_mette_ogni_articolo_una_volta_sola():
    chunk = leggi_cartella(Path("data"))
    ferie = next(c for c in chunk if c.articolo == "30" and c.valido_dal.year == 2025)
    caso = Caso("Quante ferie ho?", date(2026, 6, 15), ferie.id, "22 giorni", ())
    dati = componi(chunk, [(caso, Risposta("22 giorni.", (Fonte(ferie, ("22 giorni",)),), ()))] * 2)
    assert [v["dal"] for v in dati["versioni"]] == ["2022-01-01", "2025-01-01"]  # pyright: ignore
    assert dati["domande"][0]["fonti"] == [{"id": ferie.id, "passaggi": ["22 giorni"]}]  # pyright: ignore
    assert ferie.id in dati["articoli"]  # pyright: ignore


def test_la_demo_non_paga_mai_l_llm():
    with pytest.raises(SystemExit):
        SoloMemoria().genera("istruzioni", "domanda", RispostaLLM)
