"""Adattatore per le API di Anthropic: la forma della risposta è garantita da uno schema."""

import anthropic
from pydantic import BaseModel, ValidationError

from ccnl_assistant.llm import ErroreLLM, RispostaInutilizzabile, riprova

MAX_TOKEN = 16_000


class LLMAnthropic:
    def __init__(self, modello: str, api_key: str, base_url: str | None):
        self._modello = modello
        self._client = anthropic.Anthropic(api_key=api_key, base_url=base_url, timeout=60)

    def genera[T: BaseModel](self, sistema: str, messaggio: str, forma: type[T]) -> T:
        return riprova(lambda: self._genera(sistema, messaggio, forma))

    def _genera[T: BaseModel](self, sistema: str, messaggio: str, forma: type[T]) -> T:
        try:
            esito = self._client.messages.parse(
                model=self._modello,
                max_tokens=MAX_TOKEN,
                system=sistema,
                messages=[{"role": "user", "content": messaggio}],
                output_format=forma,
            )
        except ValidationError as errore:
            raise RispostaInutilizzabile(str(errore)) from errore
        except anthropic.AnthropicError as errore:
            raise ErroreLLM(str(errore)) from errore
        if esito.stop_reason != "end_turn" or esito.parsed_output is None:
            raise RispostaInutilizzabile(f"risposta interrotta: {esito.stop_reason}")
        return esito.parsed_output
