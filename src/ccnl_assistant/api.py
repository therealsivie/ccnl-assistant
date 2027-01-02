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
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from ccnl_assistant.assistant import MAX_DOMANDA, Fonte, Scambio, rispondi
from ccnl_assistant.config import Impostazioni
from ccnl_assistant.contratto import SENZA_CONTRATTO, Scelta, capisci_e_rispondi
from ccnl_assistant.db import Versione, connetti, versioni
from ccnl_assistant.embeddings import Embedder, EmbedderE5
from ccnl_assistant.llm import LLM, ErroreLLM, crea_llm

PAGINA = Path(__file__).parent / "static"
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


class ScambioAPI(BaseModel):
    domanda: str = Field(max_length=MAX_DOMANDA)
    risposta: str = Field(max_length=3000)
    data: date | None = None  # il giorno a cui si riferiva la risposta


class Domanda(BaseModel):
    domanda: str = Field(min_length=3, max_length=MAX_DOMANDA)
    ccnl: str | None = Field(default=None, max_length=100)  # uno di /api/versioni; se manca si capisce dalla domanda
    attuale: str | None = Field(default=None, max_length=100)  # se ccnl manca, quello capito prima nella stessa chat
    data: date | None = None  # se manca, oggi. Se la domanda parla di un altro periodo, vale quello
    precedenti: list[ScambioAPI] = Field(default=[], max_length=10)  # il server non conserva le chat


class FonteAPI(BaseModel):
    id: str
    titolo: str
    articolo: str
    rubrica: str
    parte: int  # 0 = articolo intero
    testo: str
    valido_dal: date
    valido_al: date
    passaggi: list[str]  # le frasi esatte su cui si basa la risposta


class RispostaAPI(BaseModel):
    risposta: str
    data: date  # il giorno a cui si riferisce la risposta: può venire dalla domanda
    fonti: list[FonteAPI]  # vuota quando l'assistente non sa rispondere
    calcolata: bool  # vero se il risultato viene dal codice e non dall'LLM
    capita: str | None  # la domanda completata con la conversazione; null se è quella scritta
    ccnl: str | None  # il contratto letto; null se non si è capito quale e la risposta lo chiede
    indizio: str | None  # le parole della domanda da cui si è capito il contratto


@app.post("/api/domanda")
def fai_domanda(
    richiesta: Domanda,
    conn: Connessione,
    embedder: Annotated[Embedder, Depends(dai_embedder)],
    llm: Annotated[LLM, Depends(dai_llm_o_503)],
) -> RispostaAPI:
    if not {richiesta.ccnl, richiesta.attuale} - {None} <= {v.ccnl for v in versioni(conn)}:
        raise HTTPException(404, "Questo contratto non è caricato.")
    giorno = richiesta.data or date.today()
    try:
        precedenti = [Scambio(s.domanda, s.risposta, s.data) for s in richiesta.precedenti]
        if richiesta.ccnl:
            scelta = Scelta(richiesta.ccnl)
            esito = rispondi(conn, embedder, llm, richiesta.domanda, richiesta.ccnl, giorno, precedenti)
        else:
            scelta, esito = capisci_e_rispondi(
                conn, embedder, llm, richiesta.domanda, giorno, precedenti, richiesta.attuale
            )
    except ErroreLLM as errore:
        log.error("errore del provider LLM: %s", errore)
        raise HTTPException(502, "Il servizio che genera le risposte non è disponibile. Riprova tra poco.") from errore
    capito = scelta.contratto not in SENZA_CONTRATTO
    return RispostaAPI(
        risposta=esito.testo,
        data=esito.giorno or giorno,
        fonti=[componi_fonte(f) for f in esito.fonti],
        calcolata=esito.calcolata,
        capita=esito.capita,
        ccnl=scelta.contratto if capito else None,
        indizio=scelta.indizio if capito else None,
    )


def componi_fonte(fonte: Fonte) -> FonteAPI:
    a = fonte.articolo
    return FonteAPI(
        id=a.id,
        titolo=a.titolo,
        articolo=a.articolo,
        rubrica=a.rubrica,
        parte=a.parte,
        testo=a.testo,
        valido_dal=a.valido_dal,
        valido_al=a.valido_al,
        passaggi=list(fonte.passaggi),
    )


@app.get("/api/versioni")
def elenca_versioni(conn: Connessione) -> list[Versione]:
    return versioni(conn)


@app.get("/salute")
def salute() -> dict[str, str]:
    return {"stato": "ok"}


# Per ultima: risponde a tutti gli indirizzi non definiti sopra
app.mount("/", StaticFiles(directory=PAGINA, html=True))
