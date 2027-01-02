from collections.abc import Iterator
from datetime import date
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
    assert r["calcolata"] is False and r["capita"] is None


def test_la_data_della_risposta_puo_venire_dalla_domanda(client):
    llm = LLMFinto(giorno=date(2023, 12, 31))
    app.dependency_overrides[dai_llm_o_503] = lambda: llm
    prima = [{"domanda": "Quanto vale il buono pasto?", "risposta": "Vale 8 euro.", "data": "2026-06-01"}]
    domanda = {"ccnl": CCNL, "domanda": "E nel 2023?", "data": "2026-06-01", "precedenti": prima}
    assert client.post("/api/domanda", json=domanda).json()["data"] == "2023-12-31"
    assert "Domanda (contratto in vigore il 1 giugno 2026): Quanto vale" in llm.richieste[0]


def test_la_domanda_completata_torna_alla_pagina(client):
    intera = "Quanto vale il buono pasto per un part-time?"
    app.dependency_overrides[dai_llm_o_503] = lambda: LLMFinto(completa=intera)
    prima = [{"domanda": "Quanto vale il buono pasto?", "risposta": "Vale 8 euro."}]
    domanda = {"ccnl": CCNL, "domanda": "E per un part-time?", "data": "2026-06-01", "precedenti": prima}
    assert client.post("/api/domanda", json=domanda).json()["capita"] == intera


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


def test_senza_contratto_lo_capisce_dalla_domanda(client):
    llm = LLMFinto("Vale 8 euro.", [(BUONO_PASTO, "valore nominale di 8 euro")], scelta=(CCNL, "azienda digitale"))
    app.dependency_overrides[dai_llm_o_503] = lambda: llm
    domanda = "Lavoro in un'azienda digitale: valore del buono pasto"
    r = client.post("/api/domanda", json={"domanda": domanda, "data": "2026-06-01"}).json()
    assert (r["ccnl"], r["indizio"], r["risposta"]) == (CCNL, "azienda digitale", "Vale 8 euro.")
    assert f"- {CCNL}: CCNL di esempio" in llm.richieste[0]  # senza una descrizione vale il titolo


@pytest.mark.parametrize(
    ("scelta", "testo"),
    [(("incerto", None), "Dipende dal contratto."), (("assente", "buono pasto"), "Il contratto di cui parli non è")],
)
def test_se_il_contratto_non_si_capisce_lo_chiede(client, scelta, testo):
    llm = LLMFinto("Vale 8 euro.", scelta=scelta)
    app.dependency_overrides[dai_llm_o_503] = lambda: llm
    r = client.post("/api/domanda", json={"domanda": "valore del buono pasto"}).json()
    assert r["ccnl"] is None and r["indizio"] is None and r["fonti"] == [] and r["risposta"].startswith(testo)
    assert len(llm.richieste) == 1  # non si paga una risposta su un contratto tirato a indovinare


def test_contratto_non_caricato(client):
    assert client.post("/api/domanda", json={"attuale": "altro", "domanda": "buono pasto"}).status_code == 404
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
