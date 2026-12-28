"""Che cosa chiediamo a un LLM, qualunque sia il provider. Gli adattatori sono in llm_anthropic e llm_openai."""

from typing import Protocol

from pydantic import BaseModel, Field

from ccnl_assistant.config import Impostazioni


class RispostaLLM(BaseModel):
    """La forma obbligata della risposta: separa il testo dagli articoli su cui si basa."""

    risposta: str = Field(description="La risposta alla domanda, in italiano")
    articoli: list[str] = Field(description="Gli id degli articoli usati; lista vuota se la risposta non c'è")


class ErroreLLM(Exception):
    """Il provider non ha dato una risposta utilizzabile."""


class LLM(Protocol):
    def rispondi(self, sistema: str, messaggio: str) -> RispostaLLM: ...


def crea_llm(impostazioni: Impostazioni) -> LLM:
    """Importa solo l'SDK del provider scelto: caricarli tutti costa diversi secondi."""
    if impostazioni.llm_api_key is None:
        raise ErroreLLM("manca LLM_API_KEY nel file .env")
    chiave = impostazioni.llm_api_key.get_secret_value()
    if impostazioni.llm_provider == "anthropic":
        from ccnl_assistant.llm_anthropic import LLMAnthropic

        return LLMAnthropic(impostazioni.llm_modello, chiave, impostazioni.llm_base_url)

    from ccnl_assistant.llm_openai import LLMOpenAI

    return LLMOpenAI(impostazioni.llm_modello, chiave, impostazioni.llm_base_url)
