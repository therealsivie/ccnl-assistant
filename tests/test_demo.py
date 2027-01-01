import json
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

import demo
from ccnl_assistant.assistant import Fonte, Risposta, RispostaLLM
from ccnl_assistant.load import leggi_cartella
from ccnl_assistant.metrics import Caso
from demo import SoloMemoria, componi, periodi_di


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


def test_una_tabella_delle_paghe_non_e_una_versione():
    contratto = [c for c in leggi_cartella(Path("data")) if c.valido_dal.year == 2025]
    tabella = replace(contratto[0], articolo="Tabella A", valido_al=date(2025, 6, 30))
    assert periodi_di([*contratto, tabella]) == [(contratto[0].valido_dal, contratto[0].valido_al)]


def test_le_risposte_salvate_dalla_demo_ritrovano_gli_articoli(tmp_path, monkeypatch):
    monkeypatch.setattr(demo, "CARTELLA_REALI", tmp_path)
    chunk = leggi_cartella(Path("data"))
    assert demo.risposte_della_demo("prova", chunk) == {}
    fonte = {"id": chunk[0].id, "passaggi": ["frase"]}
    salvata = {"domanda": "Vale?", "chiesta": "2026-06-15", "risposta": "Sì.", "calcolata": False, "fonti": [fonte]}
    (tmp_path / "demo-prova.json").write_text(json.dumps([salvata]), encoding="utf-8")
    risposta = demo.risposte_della_demo("prova", chunk)["Vale?", "2026-06-15"]
    assert risposta.testo == "Sì." and risposta.fonti[0].articolo.id == chunk[0].id


def test_l_app_e_la_demo_hanno_la_stessa_grafica():
    # Due copie, perché si pubblicano in posti diversi: chi ne cambia una deve cambiare anche l'altra
    demo_css, app_css = Path("demo/demo.css"), Path("src/ccnl_assistant/static/stile.css")
    assert demo_css.read_bytes() == app_css.read_bytes()


def test_la_scelta_del_contratto_conosce_tutti_quelli_della_demo():
    valori = demo.SceltaContratto.model_json_schema()["properties"]["contratto"]["enum"]
    assert valori == [*demo.REALI, "incerto", "assente"] and demo.CHI_RIGUARDA.keys() == demo.REALI.keys()
