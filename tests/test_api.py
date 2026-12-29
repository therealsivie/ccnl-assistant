from collections.abc import Iterator
from typing import Any

import pytest
from conftest import LLMFinto
from fastapi.testclient import TestClient

from ccnl_assistant.api import app, dai_connessione, dai_embedder, dai_llm_o_503
from ccnl_assistant.llm import ErroreLLM

CCNL = "servizi-digitali"
BUONO_PASTO = "servizi-digitali:art-43@2025-01-01"


class LLMGuasto(LLMFinto):
    def genera(self, sistema: str, messaggio: str, forma: type) -> Any:
        raise ErroreLLM("dettaglio interno")


@pytest.fixture
def client(conn, embedder) -> Iterator[TestClient]:
    app.dependency_overrides = {
        dai_connessione: lambda: conn,
        dai_embedder: lambda: embedder,
        dai_llm_o_503: lambda: LLMFinto("Vale 8 euro.", [(BUONO_PASTO, "valore nominale di 8 euro")]),
    }
    yield TestClient(app)
    app.dependency_overrides = {}


def test_domanda(client):
    r = client.post(
        "/api/domanda", json={"ccnl": CCNL, "domanda": "valore del buono pasto", "data": "2026-06-01"}
    ).json()
    assert r["risposta"] == "Vale 8 euro."
    assert r["data"] == "2026-06-01"
    assert [(f["id"], f["valido_al"], f["passaggi"]) for f in r["fonti"]] == [
        (BUONO_PASTO, "2027-12-31", ["valore nominale di 8 euro"])
    ]
    assert r["calcolata"] is False


def test_nella_vecchia_versione_quella_fonte_non_vale(client):
    r = client.post(
        "/api/domanda", json={"ccnl": CCNL, "domanda": "valore del buono pasto", "data": "2023-06-01"}
    ).json()
    assert r["fonti"] == []
    assert r["risposta"].startswith("Non lo so")


def test_domanda_vuota(client):
    assert client.post("/api/domanda", json={"ccnl": CCNL, "domanda": ""}).status_code == 422


def test_errore_del_provider_senza_dettagli_interni(client):
    app.dependency_overrides[dai_llm_o_503] = lambda: LLMGuasto()
    r = client.post("/api/domanda", json={"ccnl": CCNL, "domanda": "buono pasto", "data": "2026-06-01"})
    assert r.status_code == 502
    assert "dettaglio interno" not in r.text


def test_contratto_non_caricato(client):
    assert client.post("/api/domanda", json={"ccnl": "altro", "domanda": "buono pasto"}).status_code == 404


def test_versioni(client):
    nome = "CCNL di esempio per i dipendenti del settore Servizi Digitali"
    assert client.get("/api/versioni").json() == [
        {"ccnl": CCNL, "nome": nome, "valido_dal": "2022-01-01", "valido_al": "2024-12-31"},
        {"ccnl": CCNL, "nome": nome, "valido_dal": "2025-01-01", "valido_al": "2027-12-31"},
    ]


def test_pagina(client):
    assert "Assistente CCNL" in client.get("/").text
    for nome in ("stile.css", "app.css", "app.js", "fonts/Geist-Regular.woff2"):
        assert client.get(f"/{nome}").status_code == 200
    assert client.get("/../api.py").status_code == 404
