import pytest
from conftest import LLMFinto
from pydantic import ValidationError

from ccnl_assistant.assistant import Scambio
from ccnl_assistant.contratto import CHI_RIGUARDA, Scelta, forma_scelta, indizio_vero, scegli_contratto

PRIMA = [Scambio("Faccio la colf: quante ferie ho?", "26 giorni. Lavoro in un negozio.")]


@pytest.mark.parametrize(
    ("indizio", "atteso"),
    [
        ("lavoro in un negozio", "lavoro in un negozio"),
        ("sono un commesso", None),  # parole che la persona non ha scritto
        ("lavoro in un neg", None),  # una parola a metà
        ("la signora che stira", "signora che stira"),  # nel testo è "alla signora"
        ("L'anziano", "anziano"),  # nel testo è "all'anziano"
        ("signora stira", None),  # l'articolo si perdona solo all'inizio
        ("la ", None),
        ("", None),
    ],
)
def test_l_indizio_deve_essere_scritto_davvero(indizio, atteso):
    assert indizio_vero(indizio, "Lavoro in un  negozio, insieme alla signora che stira all'anziano") == atteso


@pytest.mark.parametrize(
    ("scelta", "attuale", "atteso"),
    [
        (("commercio", "in un negozio"), None, Scelta("commercio", "in un negozio")),
        (("assente", "negozio"), None, Scelta("assente", "negozio")),
        (("commercio", None), None, Scelta("incerto")),
        (("incerto", "negozio"), None, Scelta("incerto")),
        (("incerto", None), "domestico", Scelta("domestico")),  # senza un altro lavoro si resta dove si era
        (("domestico", None), "domestico", Scelta("domestico")),
        (("commercio", "in un negozio"), "domestico", Scelta("commercio", "in un negozio")),
        (("domestico", "Faccio la colf"), None, Scelta("domestico", "Faccio la colf")),  # detto prima nella chat
        (("commercio", "Lavoro in un negozio"), None, Scelta("incerto")),  # parole di una risposta, non della persona
    ],
)
def test_scelta(scelta, attuale, atteso):
    llm = LLMFinto(scelta=scelta)
    assert scegli_contratto(llm, "E in un negozio?", CHI_RIGUARDA, PRIMA, attuale) == atteso


def test_l_llm_puo_nominare_solo_i_contratti_caricati():
    with pytest.raises(ValidationError):
        forma_scelta(["ced"])(contratto="commercio", indizio=None)
