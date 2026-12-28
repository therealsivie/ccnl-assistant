"""Adattatore per le API di Anthropic: la forma della risposta è garantita da uno schema."""

import anthropic
from anthropic.types import OutputConfigParam
from pydantic import BaseModel, ValidationError

from ccnl_assistant.llm import ErroreLLM, RispostaInutilizzabile, riprova

MAX_TOKEN = 16_000


class LLMAnthropic:
    def __init__(self, modello: str, api_key: str, base_url: str | None, impegno: str):
        self._modello = modello
        self._impegno = impegno
        self._client = anthropic.Anthropic(api_key=api_key, base_url=base_url, timeout=60)

    def genera[T: BaseModel](self, sistema: str, messaggio: str, forma: type[T]) -> T:
        return riprova(lambda: self._genera(sistema, messaggio, forma))

    def _genera[T: BaseModel](self, sistema: str, messaggio: str, forma: type[T]) -> T:
        opzioni: OutputConfigParam = {"format": {"type": "json_schema", "schema": anthropic.transform_schema(forma)}}
        if self._impegno:
            opzioni["effort"] = self._impegno  # type: ignore[typeddict-item]
        try:
            esito = self._client.messages.create(
                model=self._modello,
                max_tokens=MAX_TOKEN,
                system=sistema,
                messages=[{"role": "user", "content": messaggio}],
                output_config=opzioni,
            )
        except anthropic.AnthropicError as errore:
            raise ErroreLLM(str(errore)) from errore

        # Prima il motivo dell'interruzione, poi il JSON: un rifiuto lascia un testo a metà, e ripetere non serve.
        if esito.stop_reason == "refusal":
            categoria = esito.stop_details.category if esito.stop_details else None
            raise ErroreLLM(f"risposta rifiutata dal provider: {categoria}")
        if esito.stop_reason != "end_turn":
            raise RispostaInutilizzabile(f"risposta interrotta: {esito.stop_reason}")
        testo = "".join(b.text for b in esito.content if b.type == "text")
        try:
            return forma.model_validate_json(testo)
        except ValidationError as errore:
            raise RispostaInutilizzabile(str(errore)) from errore
