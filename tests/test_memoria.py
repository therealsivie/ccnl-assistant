from pathlib import Path
from typing import Any

from pydantic import BaseModel

from ccnl_assistant.llm import RicercaLLM
from ccnl_assistant.memoria import LLMConMemoria


class LLMContato:
    """Dà ogni volta una risposta diversa, così si vede se è stata riusata."""

    def __init__(self) -> None:
        self.chiamate = 0

    def genera(self, sistema: str, messaggio: str, forma: type[BaseModel]) -> Any:
        self.chiamate += 1
        return RicercaLLM(riscritta=str(self.chiamate), giorno=None, senza_periodo=None)


def chiedi(llm: LLMContato, cartella: Path, messaggio: str, modello: str = "m", sistema: str = "regole") -> str:
    """Ogni volta una memoria nuova sulla stessa cartella, come in due valutazioni diverse."""
    return LLMConMemoria(llm, modello, cartella).genera(sistema, messaggio, RicercaLLM).riscritta


def test_la_stessa_domanda_si_paga_una_volta(tmp_path):
    llm = LLMContato()
    assert [chiedi(llm, tmp_path, "Art. 1: 8 euro") for _ in range(3)] == ["1", "1", "1"]


def test_se_cambia_il_contratto_la_domanda_si_rifa(tmp_path):
    llm = LLMContato()
    assert chiedi(llm, tmp_path, "Art. 1: 8 euro") == "1"
    assert chiedi(llm, tmp_path, "Art. 1: 9 euro") == "2"
    assert chiedi(llm, tmp_path, "Art. 1: 8 euro", modello="altro") == "3"
    assert chiedi(llm, tmp_path, "Art. 1: 8 euro", sistema="altre regole") == "4"


def test_un_nuovo_tentativo_non_ripete_la_risposta_scartata(tmp_path):
    llm = LLMContato()
    for _ in range(2):  # la seconda valutazione riusa entrambi i tentativi, nello stesso ordine
        memoria = LLMConMemoria(llm, "m", tmp_path)
        assert [memoria.genera("regole", "x", RicercaLLM).riscritta for _ in range(2)] == ["1", "2"]
    assert llm.chiamate == 2


def test_un_file_rovinato_si_richiede(tmp_path):
    llm = LLMContato()
    chiedi(llm, tmp_path, "x")
    next(tmp_path.iterdir()).write_text("{", encoding="utf-8")
    assert chiedi(llm, tmp_path, "x") == "2"
