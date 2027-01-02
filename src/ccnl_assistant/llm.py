"""Che cosa chiediamo a un LLM, qualunque sia il provider. Gli adattatori sono in llm_anthropic e llm_openai."""

from collections.abc import Callable
from datetime import date
from typing import Protocol

from pydantic import BaseModel, Field

from ccnl_assistant.calcoli import Calcolo
from ccnl_assistant.config import Impostazioni


class RicercaLLM(BaseModel):
    riscritta: str = Field(description="La domanda riscritta con i termini tipici di un CCNL")
    giorno: date | None = Field(description="Il giorno a cui si riferisce la domanda; null se è oggi")
    senza_periodo: str | None = Field(description="La domanda al presente, senza il periodo; null se il giorno è null")


class RicercaChatLLM(RicercaLLM):
    domanda_completa: str = Field(description="La domanda, comprensibile anche senza leggere la conversazione")


class Citazione(BaseModel):
    articolo: str = Field(description="L'id dell'articolo, copiato esattamente")
    passaggio: str = Field(description="La frase o la riga di tabella che contiene la regola, copiata alla lettera")


class RispostaLLM(BaseModel):
    """La forma obbligata della risposta: separa il testo dagli articoli su cui si basa.

    Niente campo per il ragionamento: chiedere al modello di scriverlo fa scattare un filtro del provider, che
    interrompe la risposta. Per farlo ragionare prima di rispondere c'è l'impostazione LLM_IMPEGNO.
    """

    risposta: str = Field(description="La risposta alla domanda, in italiano")
    citazioni: list[Citazione] = Field(description="Gli articoli usati; lista vuota se la risposta non c'è")
    nel_testo: bool = Field(
        description="true se gli articoli contengono la regola che decide la domanda, anche con altre parole o con "
        "un calcolo; false se la regola non c'è o sta in un testo a cui rimandano"
    )
    decorre_dal: date | None = Field(
        description="La data da cui il testo fa valere la regola riportata, anche se è futura. Null se non la indica"
    )
    calcolo: Calcolo | None = Field(description="Solo se la domanda richiede uno di questi calcoli, altrimenti null")
    dedotta: bool = Field(
        description="true se nessun passaggio dice la regola per il caso chiesto e la risposta nasce unendo più regole "
        "o estendendo una regola generale, o scritta per un altro caso, a uno che il testo non nomina. false se un "
        "passaggio la dice, anche con altre parole: applicarla ai dati della persona, seguire il rinvio di un "
        "articolo a un altro fornito, sommare o calcolare non è dedurre"
    )


class ErroreLLM(Exception):
    """Il provider non ha dato una risposta utilizzabile."""


class RispostaInutilizzabile(ErroreLLM):
    """Il modello ha risposto, ma il JSON è incompleto o non rispetta lo schema."""


def riprova[T](chiama: Callable[[], T], tentativi: int = 3) -> T:
    """Ripete la chiamata se la risposta è inutilizzabile: capita di rado, e di solito basta richiederla.

    Gli errori di rete non passano di qui: li ripetono già gli SDK.
    """
    for _ in range(tentativi - 1):
        try:
            return chiama()
        except RispostaInutilizzabile:
            continue
    return chiama()


class LLM(Protocol):
    def genera[T: BaseModel](self, sistema: str, messaggio: str, forma: type[T]) -> T: ...


def crea_llm(impostazioni: Impostazioni) -> LLM:
    """Importa solo l'SDK del provider scelto: caricarli tutti costa diversi secondi."""
    if impostazioni.llm_api_key is None:
        raise ErroreLLM("manca LLM_API_KEY nel file .env")
    chiave = impostazioni.llm_api_key.get_secret_value()
    if impostazioni.llm_provider == "anthropic":
        from ccnl_assistant.llm_anthropic import LLMAnthropic

        return LLMAnthropic(impostazioni.llm_modello, chiave, impostazioni.llm_base_url, impostazioni.llm_impegno)

    from ccnl_assistant.llm_openai import LLMOpenAI

    return LLMOpenAI(impostazioni.llm_modello, chiave, impostazioni.llm_base_url)
