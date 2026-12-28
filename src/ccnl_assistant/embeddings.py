"""Embedding: trasformano un testo in un vettore che ne rappresenta il significato."""

from collections.abc import Sequence
from typing import Protocol

import numpy as np

MODELLO = "intfloat/multilingual-e5-small"
DIMENSIONI = 384


class Embedder(Protocol):
    """Quello che serve al resto del codice: nei test lo sostituisce un embedder finto."""

    def documenti(self, testi: Sequence[str]) -> list[np.ndarray]: ...

    def domanda(self, testo: str) -> np.ndarray: ...


class EmbedderE5:
    """multilingual-e5-small eseguito in locale con ONNX: nessuna chiave e nessuna GPU.

    Il modello è addestrato con due prefissi diversi per domande e documenti: senza, peggiora.
    """

    def __init__(self) -> None:
        # Import qui e non in cima: è lento, e i test con l'embedder finto non ne hanno bisogno.
        from fastembed import TextEmbedding
        from fastembed.common.model_description import ModelSource, PoolingType

        if MODELLO not in {m["model"] for m in TextEmbedding.list_supported_models()}:
            TextEmbedding.add_custom_model(
                model=MODELLO,
                pooling=PoolingType.MEAN,
                normalization=True,
                sources=ModelSource(hf=MODELLO),
                dim=DIMENSIONI,
                model_file="onnx/model.onnx",
            )
        self._modello = TextEmbedding(MODELLO)

    def documenti(self, testi: Sequence[str]) -> list[np.ndarray]:
        return list(self._modello.embed([f"passage: {t}" for t in testi]))

    def domanda(self, testo: str) -> np.ndarray:
        return next(iter(self._modello.embed([f"query: {testo}"])))
