"""API HTTP e pagina web: uvicorn ccnl_assistant.api:app"""

import logging
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Annotated

import psycopg
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from ccnl_assistant.assistant import rispondi
from ccnl_assistant.config import Impostazioni
from ccnl_assistant.db import connetti, versioni
from ccnl_assistant.embeddings import Embedder, EmbedderE5
from ccnl_assistant.llm import LLM, ErroreLLM, crea_llm

PAGINA = Path(__file__).parent / "static" / "index.html"
log = logging.getLogger("uvicorn.error")


# Le dipendenze di FastAPI: i test le sostituiscono con versioni finte.
def dai_connessione() -> Iterator[psycopg.Connection]:
    with connetti(Impostazioni().database_url) as conn:
        yield conn


@lru_cache
def dai_embedder() -> Embedder:
    return EmbedderE5()


@lru_cache
def dai_llm() -> LLM:
    return crea_llm(Impostazioni())


def dai_llm_o_503() -> LLM:
    try:
        return dai_llm()
    except ErroreLLM as errore:
        raise HTTPException(503, f"Assistente non configurato: {errore}") from errore


@asynccontextmanager
async def avvio(_: FastAPI) -> AsyncIterator[None]:
    dai_embedder()  # caricare il modello richiede qualche secondo: meglio all'avvio che alla prima domanda
    yield


app = FastAPI(title="Assistente CCNL", lifespan=avvio)
Connessione = Annotated[psycopg.Connection, Depends(dai_connessione)]


class Domanda(BaseModel):
    domanda: str = Field(min_length=3, max_length=500)
    data: date | None = None  # se manca, oggi


class Fonte(BaseModel):
    id: str
    titolo: str
    articolo: str
    rubrica: str
    parte: int  # 0 = articolo intero
    testo: str
    valido_dal: date
    valido_al: date


class RispostaAPI(BaseModel):
    risposta: str
    data: date
    fonti: list[Fonte]  # vuota quando l'assistente non sa rispondere


class Versione(BaseModel):
    valido_dal: date
    valido_al: date


@app.post("/api/domanda")
def fai_domanda(
    richiesta: Domanda,
    conn: Connessione,
    embedder: Annotated[Embedder, Depends(dai_embedder)],
    llm: Annotated[LLM, Depends(dai_llm_o_503)],
) -> RispostaAPI:
    giorno = richiesta.data or date.today()
    try:
        esito = rispondi(conn, embedder, llm, richiesta.domanda, giorno)
    except ErroreLLM as errore:
        log.error("errore del provider LLM: %s", errore)
        raise HTTPException(502, "Il servizio che genera le risposte non è disponibile. Riprova tra poco.") from errore
    fonti = [Fonte.model_validate(f, from_attributes=True) for f in esito.fonti]
    return RispostaAPI(risposta=esito.testo, data=giorno, fonti=fonti)


@app.get("/api/versioni")
def elenca_versioni(conn: Connessione) -> list[Versione]:
    return [Versione(valido_dal=dal, valido_al=al) for dal, al in versioni(conn)]


@app.get("/salute")
def salute() -> dict[str, str]:
    return {"stato": "ok"}


@app.get("/", include_in_schema=False)
def pagina() -> FileResponse:
    return FileResponse(PAGINA)
