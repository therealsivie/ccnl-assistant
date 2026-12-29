"""Memoria delle risposte dell'LLM, usata solo dalla valutazione: una domanda già fatta non si paga due volte."""

import hashlib
import json
from collections import Counter
from pathlib import Path
from threading import Lock

from pydantic import BaseModel, ValidationError

from ccnl_assistant.llm import LLM


class LLMConMemoria:
    """Riusa una risposta solo se l'LLM riceverebbe esattamente le stesse cose.

    La chiave è l'impronta di modello, istruzioni, forma della risposta e messaggio. Il messaggio contiene il testo
    degli articoli e la data: se il CCNL cambia, cambia la chiave e la domanda viene rifatta.
    """

    def __init__(self, llm: LLM, modello: str, cartella: Path):
        self._llm, self._modello, self._cartella = llm, modello, cartella
        self._volte: Counter[str] = Counter()
        self._blocco = Lock()  # la valutazione fa più domande insieme
        self.pagate = self.riusate = 0

    def genera[T: BaseModel](self, sistema: str, messaggio: str, forma: type[T]) -> T:
        percorso = self._cartella / f"{self._chiave(sistema, messaggio, forma)}.json"
        try:
            esito = forma.model_validate_json(percorso.read_text(encoding="utf-8"))
        except (FileNotFoundError, ValidationError):  # mai chiesta, oppure file rovinato
            esito = self._llm.genera(sistema, messaggio, forma)
            self._cartella.mkdir(parents=True, exist_ok=True)
            percorso.write_text(esito.model_dump_json(), encoding="utf-8")
            with self._blocco:
                self.pagate += 1
            return esito
        with self._blocco:
            self.riusate += 1
        return esito

    def _chiave(self, sistema: str, messaggio: str, forma: type[BaseModel]) -> str:
        parti = [self._modello, sistema, messaggio, forma.model_json_schema()]
        chiave = hashlib.sha256(json.dumps(parti, ensure_ascii=False).encode()).hexdigest()
        # Una citazione sbagliata si richiede con lo stesso messaggio: il secondo tentativo non deve ridare il primo
        with self._blocco:
            self._volte[chiave] += 1
            return f"{chiave}-{self._volte[chiave]}"
