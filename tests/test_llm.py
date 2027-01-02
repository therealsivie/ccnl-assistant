"""Gli adattatori parlano con un piccolo server HTTP locale che imita le risposte dei provider."""

import json
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any

import pytest
from pydantic import SecretStr

from ccnl_assistant.config import Impostazioni
from ccnl_assistant.llm import ErroreLLM, RispostaInutilizzabile, RispostaLLM, crea_llm, riprova

VALIDA = json.dumps(
    {
        "risposta": "8 euro",
        "citazioni": [{"articolo": "art-43", "passaggio": "8 euro"}],
        "nel_testo": True,
        "decorre_dal": None,
        "calcolo": None,
        "dedotta": False,
    }
)


class ServerFinto:
    def __init__(self) -> None:
        self.stato = 200
        self.corpo: dict[str, Any] = {}
        self.richiesta: dict[str, Any] = {}
        self.percorso = ""
        self.chiamate = 0
        finto = self

        class Gestore(BaseHTTPRequestHandler):
            def do_POST(self) -> None:
                finto.percorso = self.path
                finto.chiamate += 1
                finto.richiesta = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                dati = json.dumps(finto.corpo).encode()
                self.send_response(finto.stato)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(dati)))
                self.end_headers()
                self.wfile.write(dati)

            def log_message(self, format: str, *args: Any) -> None:
                pass

        self.http = HTTPServer(("127.0.0.1", 0), Gestore)
        self.url = f"http://127.0.0.1:{self.http.server_port}"


@pytest.fixture
def server() -> Iterator[ServerFinto]:
    finto = ServerFinto()
    threading.Thread(target=finto.http.serve_forever, args=(0.01,), daemon=True).start()
    yield finto
    finto.http.shutdown()
    finto.http.server_close()


def corpo_anthropic(testo: str, stop_reason: str = "end_turn") -> dict[str, Any]:
    return {
        "id": "msg_1",
        "type": "message",
        "role": "assistant",
        "model": "m",
        "content": [{"type": "text", "text": testo}],
        "stop_reason": stop_reason,
        "stop_sequence": None,
        "usage": {"input_tokens": 1, "output_tokens": 1},
    }


def corpo_openai(testo: str) -> dict[str, Any]:
    messaggio = {"role": "assistant", "content": testo}
    return {
        "id": "c1",
        "object": "chat.completion",
        "created": 0,
        "model": "m",
        "choices": [{"index": 0, "message": messaggio, "finish_reason": "stop"}],
    }


def impostazioni(provider: str, url: str) -> Impostazioni:
    return Impostazioni.model_validate(
        {"llm_provider": provider, "llm_modello": "m", "llm_api_key": SecretStr("x"), "llm_base_url": url}
    )


def test_anthropic(server):
    server.corpo = corpo_anthropic(VALIDA)
    esito = crea_llm(impostazioni("anthropic", server.url)).genera("regole", "domanda", RispostaLLM)
    assert (esito.risposta, esito.citazioni[0].articolo) == ("8 euro", "art-43")
    assert server.percorso == "/v1/messages"
    assert server.richiesta["system"] == "regole"
    assert server.richiesta["output_config"]["format"]["type"] == "json_schema"


def test_openai(server):
    server.corpo = corpo_openai(VALIDA)
    esito = crea_llm(impostazioni("openai", server.url)).genera("regole", "domanda", RispostaLLM)
    assert (esito.risposta, esito.citazioni[0].articolo) == ("8 euro", "art-43")
    assert server.percorso == "/chat/completions"
    assert server.richiesta["response_format"] == {"type": "json_object"}


@pytest.mark.parametrize(
    ("provider", "stato", "corpo"),
    [
        ("anthropic", 200, corpo_anthropic('{"risposta": "a met')),
        ("anthropic", 200, corpo_anthropic(VALIDA, "max_tokens")),
        ("anthropic", 200, corpo_anthropic('{"risposta": "a met', "refusal")),
        ("anthropic", 401, {"type": "error", "error": {"type": "authentication_error", "message": "no"}}),
        ("openai", 200, corpo_openai("non è JSON")),
        ("openai", 401, {"error": {"message": "no"}}),
    ],
)
def test_risposte_inutilizzabili(server, provider, stato, corpo):
    server.stato, server.corpo = stato, corpo
    with pytest.raises(ErroreLLM):
        crea_llm(impostazioni(provider, server.url)).genera("regole", "domanda", RispostaLLM)


def test_senza_chiave_l_errore_e_chiaro():
    with pytest.raises(ErroreLLM, match="manca LLM_API_KEY"):
        crea_llm(Impostazioni.model_validate({"llm_api_key": None}))


def test_un_rifiuto_del_provider_non_si_ripete(server):
    server.corpo = corpo_anthropic('{"risposta": "a met', "refusal")
    with pytest.raises(ErroreLLM, match="rifiutata"):
        crea_llm(impostazioni("anthropic", server.url)).genera("regole", "domanda", RispostaLLM)
    assert server.chiamate == 1


def test_riprova_solo_le_risposte_inutilizzabili():
    esiti: list[Exception | str] = [RispostaInutilizzabile("tronca"), "buona"]

    def chiama() -> str:
        esito = esiti.pop(0)
        if isinstance(esito, Exception):
            raise esito
        return esito

    assert riprova(chiama) == "buona"

    esiti = [ErroreLLM("chiave errata"), "mai raggiunta"]
    with pytest.raises(ErroreLLM):
        riprova(chiama)
    assert esiti == ["mai raggiunta"]
