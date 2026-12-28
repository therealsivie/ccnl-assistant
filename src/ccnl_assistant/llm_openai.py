"""Adattatore per OpenAI e le API compatibili. Usa la modalità JSON semplice, la più diffusa."""

import json

import openai
from pydantic import ValidationError

from ccnl_assistant.llm import ErroreLLM, RispostaLLM


class LLMOpenAI:
    def __init__(self, modello: str, api_key: str, base_url: str | None):
        self._modello = modello
        self._client = openai.OpenAI(api_key=api_key, base_url=base_url, timeout=60)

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
