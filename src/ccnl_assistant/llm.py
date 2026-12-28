"""Adattatori per i provider LLM. Il resto del codice conosce solo il protocollo LLM."""

import json
from typing import Protocol

import anthropic
import openai
from pydantic import BaseModel, Field, ValidationError

from ccnl_assistant.config import Impostazioni

MAX_TOKEN = 16_000


class RispostaLLM(BaseModel):
    """La forma obbligata della risposta: separa il testo dagli articoli su cui si basa."""

    risposta: str = Field(description="La risposta alla domanda, in italiano")
    articoli: list[str] = Field(description="Gli id degli articoli usati; lista vuota se la risposta non c'è")


class ErroreLLM(Exception):
    """Il provider non ha dato una risposta utilizzabile."""


class LLM(Protocol):
    def rispondi(self, sistema: str, messaggio: str) -> RispostaLLM: ...


class LLMAnthropic:
    def __init__(self, modello: str, api_key: str | None, base_url: str | None):
        self._modello = modello
        self._client = anthropic.Anthropic(api_key=api_key, base_url=base_url, timeout=60)

    def rispondi(self, sistema: str, messaggio: str) -> RispostaLLM:
        try:
            esito = self._client.messages.parse(
                model=self._modello,
                max_tokens=MAX_TOKEN,
                system=sistema,
                messages=[{"role": "user", "content": messaggio}],
                output_format=RispostaLLM,
            )
        except (anthropic.AnthropicError, ValidationError) as errore:
            raise ErroreLLM(str(errore)) from errore
        if esito.stop_reason != "end_turn" or esito.parsed_output is None:
            raise ErroreLLM(f"risposta interrotta: {esito.stop_reason}")
        return esito.parsed_output


class LLMOpenAI:
    """OpenAI e API compatibili. Usa la modalità JSON semplice, la più diffusa tra i server compatibili."""

    def __init__(self, modello: str, api_key: str | None, base_url: str | None):
        self._modello = modello
        # I server locali non controllano la chiave, ma la libreria ne vuole una.
        chiave = api_key or ("locale" if base_url else None)
        try:
            self._client = openai.OpenAI(api_key=chiave, base_url=base_url, timeout=60)
        except openai.OpenAIError as errore:
            raise ErroreLLM(str(errore)) from errore

    def rispondi(self, sistema: str, messaggio: str) -> RispostaLLM:
        schema = json.dumps(RispostaLLM.model_json_schema(), ensure_ascii=False)
        try:
            esito = self._client.chat.completions.create(
                model=self._modello,
                messages=[
                    {
                        "role": "system",
                        "content": f"{sistema}\n\nRispondi solo con un JSON con questo schema:\n{schema}",
                    },
                    {"role": "user", "content": messaggio},
                ],
                response_format={"type": "json_object"},
            )
            return RispostaLLM.model_validate_json(esito.choices[0].message.content or "")
        except (openai.OpenAIError, ValidationError) as errore:
            raise ErroreLLM(str(errore)) from errore


def crea_llm(impostazioni: Impostazioni) -> LLM:
    classe = LLMAnthropic if impostazioni.llm_provider == "anthropic" else LLMOpenAI
    chiave = impostazioni.llm_api_key.get_secret_value() if impostazioni.llm_api_key else None
    return classe(impostazioni.llm_modello, chiave, impostazioni.llm_base_url)
