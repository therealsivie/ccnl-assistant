import os
from collections.abc import Iterator, Sequence
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
import psycopg
import pytest

from ccnl_assistant.calcoli import Calcolo
from ccnl_assistant.contratto import SceltaContratto
from ccnl_assistant.db import connetti
from ccnl_assistant.embeddings import DIMENSIONI
from ccnl_assistant.llm import Citazione, RicercaChatLLM, RicercaLLM, RispostaLLM
from ccnl_assistant.load import carica
from ccnl_assistant.retrieval import tokenizza

DATI = Path(__file__).parents[1] / "data"


class EmbedderFinto:
    """Conta le parole in un vettore: niente modello da scaricare e risultati sempre uguali."""

    def domanda(self, testo: str) -> np.ndarray:
        vettore = np.full(DIMENSIONI, 1e-6)  # mai tutto zero: la distanza coseno non sarebbe definita
        for parola in tokenizza(testo):
            vettore[sum(parola.encode()) % DIMENSIONI] += 1
        return vettore

    def documenti(self, testi: Sequence[str]) -> list[np.ndarray]:
        return [self.domanda(t) for t in testi]


class LLMFinto:
    """Cerca con la domanda così com'è e dà una risposta decisa dal test. Ricorda l'ultimo messaggio ricevuto."""

    def __init__(
        self,
        risposta: str = "",
        citazioni: Sequence[tuple[str, str]] = (),
        calcolo: Calcolo | None = None,
        nel_testo: bool = True,
        decorre_dal: date | None = None,
        scelta: tuple[str, str | None] = ("incerto", None),
        completa: str | None = None,
        giorno: date | None = None,
        senza_periodo: str | None = None,
        dedotta: bool = False,
    ):
        self.messaggio = ""
        self.richieste: list[str] = []
        self._scelta = scelta
        self._completa = completa
        self._giorno, self._senza_periodo = giorno, senza_periodo
        self._esito = RispostaLLM(
            risposta=risposta,
            citazioni=[Citazione(articolo=a, passaggio=p) for a, p in citazioni],
            nel_testo=nel_testo,
            decorre_dal=decorre_dal,
            calcolo=calcolo,
            dedotta=dedotta,
        )

    def genera(self, sistema: str, messaggio: str, forma: type) -> Any:
        self.messaggio = messaggio
        self.richieste.append(messaggio)
        if issubclass(forma, SceltaContratto):
            return forma(contratto=self._scelta[0], indizio=self._scelta[1])
        if not issubclass(forma, RicercaLLM):
            return self._esito
        domanda = messaggio.split("<domanda>\n")[1].removesuffix("\n</domanda>")
        ricerca = {"riscritta": domanda, "giorno": self._giorno, "senza_periodo": self._senza_periodo}
        if forma is RicercaChatLLM:
            ricerca["domanda_completa"] = self._completa or domanda
        return forma(**ricerca)


@pytest.fixture
def embedder() -> EmbedderFinto:
    return EmbedderFinto()


@pytest.fixture
def conn(embedder: EmbedderFinto) -> Iterator[psycopg.Connection]:
    """Database con i CCNL di esempio. Ogni test gira in una transazione annullata alla fine."""
    url = os.environ.get("TEST_DATABASE_URL")
    if url is None:
        if "CI" in os.environ:
            pytest.fail("in CI il database deve esserci: manca TEST_DATABASE_URL")
        pytest.skip("serve un PostgreSQL con pgvector: imposta TEST_DATABASE_URL")
    with connetti(url) as connessione, connessione.transaction(force_rollback=True):
        carica(connessione, embedder, DATI)
        yield connessione
