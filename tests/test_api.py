from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from ccnl_assistant.api import app, dai_connessione, dai_embedder, dai_llm_o_503
from ccnl_assistant.llm import ErroreLLM, RispostaLLM

BUONO_PASTO = "servizi-digitali:art-43@2025-01-01"


class LLMFinto:
    def rispondi(self, sistema: str, messaggio: str) -> RispostaLLM:
        if "guasto" in messaggio:
            raise ErroreLLM("dettaglio interno")
        return RispostaLLM(risposta="Vale 8 euro.", articoli=[BUONO_PASTO])


@pytest.fixture
def client(conn, embedder) -> Iterator[TestClient]:
    app.dependency_overrides = {
        dai_connessione: lambda: conn,
        dai_embedder: lambda: embedder,
        dai_llm_o_503: LLMFinto,
    }
    yield TestClient(app)
    app.dependency_overrides = {}


def test_domanda(client):
    r = client.post("/api/domanda", json={"domanda": "valore del buono pasto", "data": "2026-06-01"}).json()
    assert r["risposta"] == "Vale 8 euro."
    assert r["data"] == "2026-06-01"
    assert [(f["id"], f["valido_al"]) for f in r["fonti"]] == [(BUONO_PASTO, "2027-12-31")]


def test_nella_vecchia_versione_quella_fonte_non_vale(client):
    r = client.post("/api/domanda", json={"domanda": "valore del buono pasto", "data": "2023-06-01"}).json()
    assert r["fonti"] == []
    assert r["risposta"].startswith("Non lo so")


def test_domanda_vuota(client):
    assert client.post("/api/domanda", json={"domanda": ""}).status_code == 422


def test_errore_del_provider_senza_dettagli_interni(client):
    r = client.post("/api/domanda", json={"domanda": "buono pasto guasto", "data": "2026-06-01"})
    assert r.status_code == 502
    assert "dettaglio interno" not in r.text


def test_versioni(client):
    assert client.get("/api/versioni").json() == [
        {"valido_dal": "2022-01-01", "valido_al": "2024-12-31"},
        {"valido_dal": "2025-01-01", "valido_al": "2027-12-31"},
    ]


def test_pagina(client):
    assert "Assistente CCNL" in client.get("/").text
