"""Misura la demo com'è sul sito, ricerca in PHP compresa: python scripts/prova_demo.py ced [http://127.0.0.1:8013 ...]

Con l'indirizzo chiama l'LLM vero con la chiave del file .env: da due a tre chiamate a domanda, a pagamento.
Più indirizzi si dividono le domande, perché il server PHP di prova ne serve una alla volta.
Senza indirizzo riscrive solo i risultati, dalle risposte già salvate in data/reali/.
"""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from typing import Any

import httpx2

from ccnl_assistant.config import Impostazioni
from ccnl_assistant.evaluation import DOMANDE, RISULTATI, articolo, contratto, elenco_da_rileggere
from ccnl_assistant.metrics import Caso, Esito, id_articolo, leggi_casi, riepilogo
from demo import CARTELLA_REALI

# La pagina si apre sul CED con questa risposta già in vista: lì ogni domanda arriva dopo un'altra
APERTURA = (
    "Quanto vale il ticket restaurant?",
    "Il ticket restaurant, come indennità sostitutiva del servizio mensa, è pari a 8,00 euro giornalieri per le "
    "aziende con più di 10 dipendenti che non hanno attivato il servizio mensa.",
)


def chiedi(indirizzo: str, ccnl: str, chiave: str, caso: Caso) -> dict[str, Any]:
    # La data è il giorno in cui si fa la domanda: a quale periodo si riferisce lo deve capire la demo
    corpo: dict[str, Any] = {"contratto": ccnl, "domanda": caso.domanda, "data": str(caso.data), "chiave": chiave}
    if caso.contratto:  # lo deve capire la demo
        corpo |= {"contratto": "da-capire", "attuale": caso.attuale}
    precedenti = caso.precedenti or ((APERTURA,) if ccnl == "ced" and not caso.contratto else ())
    corpo["precedenti"] = [{"domanda": d, "risposta": r} for d, r in precedenti]
    risposta = httpx2.post(f"{indirizzo}/llm/chiedi.php", json=corpo, timeout=110).json()
    return {"domanda": caso.domanda, "chiesta": str(caso.data), **risposta}


def main(serie: str, *indirizzi: str) -> None:
    casi, file = leggi_casi(DOMANDE / f"domande-{serie}.jsonl"), CARTELLA_REALI / f"demo-{serie}.json"
    if indirizzi:
        segreta = Impostazioni().llm_api_key
        chiave = segreta.get_secret_value() if segreta else ""
        scelti = [indirizzi[i % len(indirizzi)] for i in range(len(casi))]
        with ThreadPoolExecutor(4) as gruppo:
            nuove = list(gruppo.map(lambda i, c: chiedi(i, contratto(casi), chiave, c), scelti, casi))
        file.write_text(json.dumps(nuove, ensure_ascii=False, indent=1), encoding="utf-8")  # anche se qualcuna manca
        if errori := [f"{r['domanda']}: {r['errore']}" for r in nuove if "errore" in r]:
            raise SystemExit("\n".join(errori))
    salvate = {(r["domanda"], r["chiesta"]): r for r in json.loads(file.read_text(encoding="utf-8"))}
    esiti = []
    for c in casi:
        r = salvate[c.domanda, str(c.data)]
        esiti.append(Esito(c, r["risposta"], tuple(dict.fromkeys(id_articolo(f["id"]) for f in r["fonti"]))))
    misure = riepilogo(esiti)
    if da_capire := [c for c in casi if c.contratto]:
        giusti = sum(salvate[c.domanda, str(c.data)].get("contratto") == c.contratto for c in da_capire)
        misure = {"contratto giusto": (giusti, len(da_capire))} | misure
    righe = [f"# Risposte della demo ({date.today()})", "", "| Misura | Risultato |", "| --- | --- |"]
    righe += [f"| {nome} | {quanti} su {totale} |" for nome, (quanti, totale) in misure.items()]
    righe += elenco_da_rileggere(esiti)
    righe += ["", "| Domanda | Chiesta il | Giorno capito | Attesa | Ottenuta | Citati |"]
    righe.append("| --- | --- | --- | --- | --- | --- |")
    for e in esiti:
        r = salvate[e.caso.domanda, str(e.caso.data)]
        giorno = r.get("data", "nessuno")  # se chiede quale contratto non arriva a cercare il giorno
        citati = ", ".join(articolo(id_) for id_ in e.citazioni) or "nessuno"
        testo = " ".join(e.risposta.split()).replace("|", "\\|")
        if e.caso.contratto:
            citati += f" ({r.get('contratto')})"
        righe.append(f"| {e.caso.domanda} | {e.caso.data} | {giorno} | {e.caso.risposta} | {testo} | {citati} |")
    (RISULTATI / f"demo-{serie}.md").write_text("\n".join(righe) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
