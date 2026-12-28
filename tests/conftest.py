import os
from collections.abc import Iterator, Sequence
from pathlib import Path

import numpy as np
import psycopg
import pytest

from ccnl_assistant.db import connetti
from ccnl_assistant.embeddings import DIMENSIONI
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
