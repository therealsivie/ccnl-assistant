"""Valutazione: python -m ccnl_assistant.evaluation [ricerca|risposte] [--serie <nome>]

"ricerca" misura il retriever e non usa l'LLM. "risposte" misura il sistema intero e richiede una chiave.
Serie "verifica": domande scritte dopo aver visto gli errori sulle prime e prima di correggerli.
Serie "calcoli": giorni, ratei, preavvisi e decorrenze.
Serie "parlato": parole di tutti i giorni, scritte prima di correggere la fusione delle ricerche.
Serie "contratto": non dice quale contratto leggere, lo deve capire l'assistente. Servono i quattro CCNL reali.
Serie "ced": domande su un CCNL reale, che va prima scaricato (docs/ccnl-reali.md).
Serie "date", "precedente", "chat", "dedotte" e "casi-simili": sullo stesso CCNL, le misura anche la demo.
Per un altro contratto basta aggiungere eval/domande-<nome>.jsonl.
Le risposte dell'LLM si riusano finché contratto, domanda, istruzioni e modello non cambiano: --da-capo le richiede.
I risultati finiscono in eval/risultati/, con le singole risposte da rileggere a mano.
"""

import argparse
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from typing import get_args

import psycopg

from ccnl_assistant.assistant import Risposta, Scambio, rispondi
from ccnl_assistant.config import Impostazioni
from ccnl_assistant.contratto import Scelta, capisci_e_rispondi
from ccnl_assistant.db import connetti
from ccnl_assistant.embeddings import MODELLO, Embedder, EmbedderE5
from ccnl_assistant.llm import LLM, crea_llm
from ccnl_assistant.memoria import LLMConMemoria
from ccnl_assistant.metrics import Caso, Esito, id_articolo, leggi_casi, recall_at_k, riepilogo
from ccnl_assistant.retrieval import Metodo, cerca

DOMANDE = Path("eval")
RISULTATI = Path("eval/risultati")
MEMORIA = Path("data/reali/memoria")  # fuori dal repo: le risposte citano i contratti reali
VALORI_K = (1, 3, 5, 8)  # 8 è quanti ne riceve l'LLM


def valuta_ricerca(conn: psycopg.Connection, embedder: Embedder, casi: Sequence[Caso]) -> str:
    """Recall@k dei tre metodi sulle domande che hanno una risposta, più l'elenco degli errori."""
    ccnl = contratto(casi)
    con_risposta = [c for c in casi if c.atteso is not None]
    attesi = [c.atteso or "" for c in con_risposta]
    righe = [
        f"# Ricerca ({date.today()})",
        "",
        f"{len(con_risposta)} domande con risposta. Embedding: `{MODELLO}`.",
        "",
        "| Metodo | " + " | ".join(f"recall@{k}" for k in VALORI_K) + " |",
        "| --- |" + " --- |" * len(VALORI_K),
    ]
    errori = [
        "",
        "## Articolo atteso non al primo posto",
        "",
        "| Metodo | Domanda | Atteso | Primi tre |",
        "|---|---|---|---|",
    ]
    for metodo in get_args(Metodo):
        classifiche = [
            [id_articolo(a.id) for a in cerca(conn, embedder, [c.domanda], ccnl, c.data, max(VALORI_K), metodo)]
            for c in con_risposta
        ]
        recall = [recall_at_k(classifiche, attesi, k) for k in VALORI_K]
        righe.append(f"| {metodo} | " + " | ".join(f"{r:.2f}" for r in recall) + " |")
        for caso, classifica in zip(con_risposta, classifiche, strict=True):
            if classifica[:1] != [caso.atteso]:
                primi = ", ".join(articolo(id_) for id_ in classifica[:3])
                errori.append(f"| {metodo} | {caso.domanda} | {articolo(caso.atteso or '')} | {primi} |")
    return "\n".join(righe + errori) + "\n"


def valuta_risposte(conn: psycopg.Connection, embedder: Embedder, llm: LLM, modello: str, casi: Sequence[Caso]) -> str:
    """Citazioni e rifiuti del sistema intero, più tutte le risposte da rileggere a mano."""
    ccnl = contratto(casi)

    def rispondi_a(c: Caso) -> tuple[Scelta, Risposta]:
        precedenti = [Scambio(d, r) for d, r in c.precedenti]
        if c.contratto is None:
            return Scelta(ccnl), rispondi(conn, embedder, llm, c.domanda, ccnl, c.data, precedenti)
        return capisci_e_rispondi(conn, embedder, llm, c.domanda, c.data, precedenti, c.attuale)

    # Il tempo se ne va in attesa dell'LLM: cinque domande alla volta. La connessione regola da sola gli accessi.
    with ThreadPoolExecutor(5) as gruppo:
        scelte, risposte = zip(*gruppo.map(rispondi_a, casi), strict=True)
    esiti = [
        Esito(c, r.testo, tuple(dict.fromkeys(id_articolo(f.articolo.id) for f in r.fonti)))
        for c, r in zip(casi, risposte, strict=True)
    ]
    misure = riepilogo(esiti)
    if da_capire := [(c, s) for c, s in zip(casi, scelte, strict=True) if c.contratto]:
        misure = {"contratto giusto": (sum(c.contratto == s.contratto for c, s in da_capire), len(da_capire))} | misure
    righe = [
        f"# Risposte ({date.today()})",
        "",
        f"Modello: `{modello}`.",
        "",
        "| Misura | Risultato |",
        "| --- | --- |",
    ]
    righe += [f"| {nome} | {quanti} su {totale} |" for nome, (quanti, totale) in misure.items()]
    righe += elenco_da_rileggere(esiti)
    righe += ["", "## Tutte le risposte", "", "| Domanda | Data | Attesa | Ottenuta | Citati | Atteso trovato |"]
    righe.append("| --- | --- | --- | --- | --- | --- |")
    righe += [riga_risposta(c, r, s) for c, r, s in zip(casi, risposte, scelte, strict=True)]
    return "\n".join(righe) + "\n"


def elenco_da_rileggere(esiti: Sequence[Esito]) -> list[str]:
    """Le risposte contate come corrette che però aprono con un altro importo: decide chi legge."""
    domande = [f"- {e.caso.domanda} ({e.caso.data})" for e in esiti if e.da_rileggere]
    return ["", "## Da rileggere: aprono con un altro importo", "", *domande] if domande else []


def contratto(casi: Sequence[Caso]) -> str:
    """Il contratto a cui si riferisce una serie, letto dagli id attesi: "ced:art-179@2025-09-01" -> "ced"."""
    return next(c.atteso for c in casi if c.atteso).split(":")[0]


def riga_risposta(caso: Caso, risposta: Risposta, scelta: Scelta) -> str:
    citati = ", ".join(dict.fromkeys(articolo(f.articolo.id) for f in risposta.fonti)) or "nessuno"
    if caso.contratto:
        citati += f" ({scelta.contratto})"
    # Se l'articolo atteso non era tra quelli trovati, l'errore è della ricerca e non dell'LLM.
    trovato = (
        "-" if caso.atteso is None else "sì" if caso.atteso in {id_articolo(c.id) for c in risposta.trovati} else "no"
    )
    testo = " ".join(risposta.testo.split()).replace("|", "\\|")
    # Se la domanda parla di un altro periodo: il giorno in cui si chiede e quello capito
    data = f"{caso.data} → {risposta.giorno}" if risposta.giorno not in (None, caso.data) else caso.data
    return f"| {caso.domanda} | {data} | {caso.risposta} | {testo} | {citati} | {trovato} |"


def articolo(id_: str) -> str:
    """ "servizi-digitali:art-30@2025-01-01" -> "art-30@2025" """
    return id_articolo(id_).split(":")[-1][:-6]


def main() -> None:
    parser = argparse.ArgumentParser(description="Valuta la ricerca o le risposte dell'assistente")
    parser.add_argument("cosa", choices=["ricerca", "risposte"])
    parser.add_argument(
        "--serie",
        choices=sorted(f.stem.removeprefix("domande-") for f in DOMANDE.glob("domande-*.jsonl")),
        help="un file eval/domande-<serie>.jsonl; senza, usa le 30 domande principali",
    )
    parser.add_argument("--da-capo", action="store_true", help="paga di nuovo tutte le risposte, senza memoria")
    argomenti = parser.parse_args()
    cosa, suffisso = argomenti.cosa, f"-{argomenti.serie}" if argomenti.serie else ""

    impostazioni = Impostazioni()
    casi, embedder = leggi_casi(DOMANDE / f"domande{suffisso}.jsonl"), EmbedderE5()
    with connetti(impostazioni.database_url) as conn:
        if cosa == "ricerca":
            if any(c.contratto for c in casi):
                parser.error("questa serie non dice il contratto: si misura solo con risposte")
            testo = valuta_ricerca(conn, embedder, casi)
        else:
            i = impostazioni
            llm = crea_llm(i)
            if not argomenti.da_capo:
                modello = f"{i.llm_provider} {i.llm_base_url} {i.llm_modello} {i.llm_impegno}"
                llm = LLMConMemoria(llm, modello, MEMORIA)
            testo = valuta_risposte(conn, embedder, llm, i.llm_modello, casi)
            if isinstance(llm, LLMConMemoria):
                print(f"Risposte pagate: {llm.pagate}, riusate: {llm.riusate}\n")
    RISULTATI.mkdir(parents=True, exist_ok=True)
    (RISULTATI / f"{cosa}{suffisso}.md").write_text(testo, encoding="utf-8", newline="\n")
    print(testo)


if __name__ == "__main__":
    main()
