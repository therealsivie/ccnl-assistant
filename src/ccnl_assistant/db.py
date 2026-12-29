"""PostgreSQL con pgvector: una riga per ogni chunk, con le date di validità e l'embedding."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date

import numpy as np
import psycopg
from pgvector.psycopg import register_vector
from psycopg import sql
from psycopg.rows import class_row

from ccnl_assistant.chunking import Chunk
from ccnl_assistant.embeddings import DIMENSIONI

# Nessun indice approssimato (HNSW): con poche decine di righe la ricerca esatta è immediata,
# e un indice approssimato insieme a un filtro per data può perdere risultati.
SCHEMA = sql.SQL("""
CREATE TABLE chunk (
    id         text PRIMARY KEY,
    ccnl       text NOT NULL,
    titolo     text NOT NULL,
    articolo   text NOT NULL,
    rubrica    text NOT NULL,
    testo      text NOT NULL,
    valido_dal date NOT NULL,
    valido_al  date NOT NULL,  -- ultimo giorno di validità, compreso
    parte      int NOT NULL,   -- 0 = articolo intero
    nome       text NOT NULL,  -- il titolo del contratto
    embedding  vector({dimensioni}) NOT NULL
)
""").format(dimensioni=sql.Literal(DIMENSIONI))


def connetti(url: str) -> psycopg.Connection:
    conn = psycopg.connect(url, autocommit=True)
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    register_vector(conn)
    return conn


def sostituisci_chunk(conn: psycopg.Connection, chunk: Sequence[Chunk], embedding: Sequence[np.ndarray]) -> None:
    """Sostituisce tutto il contenuto della tabella. In una transazione: o tutto o niente."""
    with conn.transaction():
        conn.execute("DROP TABLE IF EXISTS chunk")
        conn.execute(SCHEMA)
        for c, vettore in zip(chunk, embedding, strict=True):
            conn.execute(
                "INSERT INTO chunk VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (
                    c.id,
                    c.ccnl,
                    c.titolo,
                    c.articolo,
                    c.rubrica,
                    c.testo,
                    c.valido_dal,
                    c.valido_al,
                    c.parte,
                    c.nome,
                    vettore,
                ),
            )


def chunk_in_vigore(conn: psycopg.Connection, ccnl: str, giorno: date) -> list[Chunk]:
    """Tutti gli articoli di un contratto validi in quel giorno."""
    with conn.cursor(row_factory=class_row(Chunk)) as cur:
        return cur.execute(
            """
            SELECT ccnl, titolo, articolo, rubrica, testo, valido_dal, valido_al, parte, nome
            FROM chunk WHERE ccnl = %s AND %s BETWEEN valido_dal AND valido_al ORDER BY id
            """,
            (ccnl, giorno),
        ).fetchall()


def id_piu_simili(conn: psycopg.Connection, vettore: np.ndarray, ccnl: str, giorno: date, limite: int) -> list[str]:
    """Gli id degli articoli del contratto validi in quel giorno, dal più vicino al più lontano (distanza coseno)."""
    righe = conn.execute(
        """
        SELECT id FROM chunk WHERE ccnl = %s AND %s BETWEEN valido_dal AND valido_al
        ORDER BY embedding <=> %s, id LIMIT %s
        """,
        (ccnl, giorno, vettore, limite),
    ).fetchall()
    return [id_ for (id_,) in righe]


@dataclass(frozen=True)
class Versione:
    ccnl: str
    nome: str
    valido_dal: date
    valido_al: date


def versioni(conn: psycopg.Connection) -> list[Versione]:
    """I contratti presenti nel database con i loro periodi di validità, dal più vecchio."""
    with conn.cursor(row_factory=class_row(Versione)) as cur:
        periodi = cur.execute(
            "SELECT DISTINCT ccnl, nome, valido_dal, valido_al FROM chunk ORDER BY ccnl, valido_dal"
        ).fetchall()

    # Una tabella delle paghe dura meno del suo contratto: un periodo compreso in un altro non è una versione
    def compreso(v: Versione) -> bool:
        return any(
            a != v and a.ccnl == v.ccnl and a.valido_dal <= v.valido_dal and v.valido_al <= a.valido_al for a in periodi
        )

    return [v for v in periodi if not compreso(v)]
