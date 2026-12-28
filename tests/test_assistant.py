from datetime import date

import pytest

from ccnl_assistant.assistant import NON_LO_SO, rispondi
from ccnl_assistant.llm import RispostaLLM

OGGI = date(2026, 6, 1)
BUONO_PASTO = "servizi-digitali:art-43@2025-01-01"


class LLMFinto:
    """Restituisce una risposta decisa dal test e ricorda il messaggio ricevuto."""

    def __init__(self, risposta: str = "", articoli: tuple[str, ...] = ()):
        self._esito = RispostaLLM(risposta=risposta, articoli=list(articoli))
        self.messaggio = ""

    def rispondi(self, sistema: str, messaggio: str) -> RispostaLLM:
        self.messaggio = messaggio
        return self._esito


def test_risposta_con_la_sua_fonte(conn, embedder):
    r = rispondi(conn, embedder, LLMFinto("Vale 8 euro.", (BUONO_PASTO,)), "valore del buono pasto", OGGI)
    assert r.testo == "Vale 8 euro."
    assert [c.id for c in r.fonti] == [BUONO_PASTO]


@pytest.mark.parametrize(
    "articoli",
    [
        (),  # l'LLM dice che la risposta non c'è
        ("servizi-digitali:art-999@2025-01-01",),  # articolo inventato
        ("servizi-digitali:art-43@2022-01-01",),  # articolo vero, ma di una versione non in vigore
        (BUONO_PASTO, "servizi-digitali:art-999@2025-01-01"),  # basta una citazione falsa
    ],
)
def test_senza_citazioni_valide_non_lo_so(conn, embedder, articoli):
    r = rispondi(conn, embedder, LLMFinto("Vale 9 euro.", articoli), "valore del buono pasto", OGGI)
    assert r.testo == NON_LO_SO
    assert r.fonti == ()
    assert r.trovati


def test_l_llm_vede_solo_la_versione_in_vigore(conn, embedder):
    llm = LLMFinto()
    rispondi(conn, embedder, llm, "valore del buono pasto", date(2023, 6, 1))
    assert "7 euro" in llm.messaggio
    assert "2023-06-01" in llm.messaggio
    assert "@2025-01-01" not in llm.messaggio


def test_senza_contratto_in_vigore_non_chiama_l_llm(conn, embedder):
    llm = LLMFinto("Vale 8 euro.", (BUONO_PASTO,))
    assert rispondi(conn, embedder, llm, "valore del buono pasto", date(2030, 1, 1)).testo == NON_LO_SO
    assert llm.messaggio == ""
