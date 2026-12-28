"""Carica nel database i CCNL della cartella dati: python -m ccnl_assistant.load"""

import re
from pathlib import Path

import psycopg

from ccnl_assistant.chunking import Chunk, chunk_per_articolo, pulisci
from ccnl_assistant.config import Impostazioni
from ccnl_assistant.db import connetti, sostituisci_chunk
from ccnl_assistant.embeddings import Embedder, EmbedderE5


def leggi_cartella(cartella: Path) -> list[Chunk]:
    """Legge i file <ccnl>-<anno>-<anno>.md: gli anni distinguono le versioni dello stesso contratto."""
    chunk: list[Chunk] = []
    for file in sorted(cartella.glob("*.md")):
        ccnl = re.sub(r"-\d{4}-\d{4}$", "", file.stem)
        chunk += chunk_per_articolo(pulisci(file.read_text(encoding="utf-8")), ccnl)
    if not chunk:
        raise ValueError(f"nessun articolo trovato in {cartella}")
    return chunk


def carica(conn: psycopg.Connection, embedder: Embedder, cartella: Path) -> int:
    chunk = leggi_cartella(cartella)
    sostituisci_chunk(conn, chunk, embedder.documenti([c.testo_da_indicizzare() for c in chunk]))
    return len(chunk)


if __name__ == "__main__":
    impostazioni = Impostazioni()
    with connetti(impostazioni.database_url) as conn:
        print(f"Articoli caricati: {carica(conn, EmbedderE5(), impostazioni.cartella_dati)}")
