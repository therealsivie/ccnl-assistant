"""Carica nel database i CCNL della cartella dati: python -m ccnl_assistant.load"""

import re
from collections.abc import Iterable
from datetime import date
from itertools import pairwise
from pathlib import Path

import psycopg

from ccnl_assistant.chunking import TITOLO, Chunk, chunk_per_articolo, leggi_validita, pulisci
from ccnl_assistant.config import Impostazioni
from ccnl_assistant.db import connetti, sostituisci_chunk
from ccnl_assistant.embeddings import Embedder, EmbedderE5


def leggi_cartella(cartella: Path) -> list[Chunk]:
    """Legge i file <ccnl>-<anno>-<anno>.md: gli anni distinguono le versioni dello stesso contratto."""
    chunk: list[Chunk] = []
    versioni: list[tuple[str, date, date]] = []
    for file in sorted(cartella.glob("*.md")):
        ccnl = re.sub(r"-\d{4}-\d{4}$", "", file.stem)
        try:
            testo = pulisci(file.read_text(encoding="utf-8"))
            nuovi = chunk_per_articolo(testo, ccnl)
            versioni.append((ccnl, *leggi_validita(TITOLO.split(testo)[0])))
        except ValueError as errore:
            raise ValueError(f"{file.name}: {errore}") from errore
        if not nuovi:
            raise ValueError(f"{file.name}: nessun articolo trovato")
        chunk += nuovi
    if not chunk:
        raise ValueError(f"nessun contratto trovato in {cartella}")
    controlla_versioni(versioni)
    return chunk


def controlla_versioni(versioni: Iterable[tuple[str, date, date]]) -> None:
    """Due versioni dello stesso contratto valide lo stesso giorno darebbero due risposte diverse."""
    for (ccnl, dal, al), (altro, dal_dopo, _) in pairwise(sorted(versioni)):
        if ccnl == altro and dal_dopo <= al:
            raise ValueError(f"{ccnl}: le versioni dal {dal} e dal {dal_dopo} si sovrappongono")


def carica(conn: psycopg.Connection, embedder: Embedder, cartella: Path) -> int:
    chunk = leggi_cartella(cartella)
    sostituisci_chunk(conn, chunk, embedder.documenti([c.testo_da_indicizzare() for c in chunk]))
    return len(chunk)


if __name__ == "__main__":
    impostazioni = Impostazioni()
    with connetti(impostazioni.database_url) as conn:
        print(f"Articoli caricati: {carica(conn, EmbedderE5(), impostazioni.cartella_dati)}")
