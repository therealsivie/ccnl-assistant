"""Misura la demo com'è sul sito, ricerca in PHP compresa: python scripts/prova_demo.py ced [http://127.0.0.1:8013]

Con l'indirizzo chiama l'LLM vero con la chiave del file .env: da due a tre chiamate a domanda, a pagamento.
Senza indirizzo riscrive solo i risultati, dalle risposte già salvate in data/reali/.
"""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date

import httpx2

from ccnl_assistant.config import Impostazioni
from ccnl_assistant.evaluation import DOMANDE, RISULTATI, articolo
from ccnl_assistant.metrics import Caso, Esito, id_articolo, leggi_casi, riepilogo
from demo import CARTELLA_REALI


def chiedi(indirizzo: str, ccnl: str, chiave: str, caso: Caso) -> dict[str, object]:
    corpo = {"contratto": ccnl, "domanda": caso.domanda, "data": str(caso.data), "chiave": chiave}
    risposta = httpx2.post(f"{indirizzo}/llm/chiedi.php", json=corpo, timeout=110)
    if risposta.status_code != 200:
        raise SystemExit(f"{caso.domanda}: {risposta.json().get('errore')}")
    return {"domanda": caso.domanda, **risposta.json()}


def main(ccnl: str, indirizzo: str = "") -> None:
    casi, file = leggi_casi(DOMANDE / f"domande-{ccnl}.jsonl"), CARTELLA_REALI / f"demo-{ccnl}.json"
    if indirizzo:
        segreta = Impostazioni().llm_api_key
        chiave = segreta.get_secret_value() if segreta else ""
        with ThreadPoolExecutor(4) as gruppo:
            nuove = list(gruppo.map(lambda c: chiedi(indirizzo, ccnl, chiave, c), casi))
        file.write_text(json.dumps(nuove, ensure_ascii=False, indent=1), encoding="utf-8")
    salvate = {(r["domanda"], r["data"]): r for r in json.loads(file.read_text(encoding="utf-8"))}
    esiti = []
    for c in casi:
        r = salvate[c.domanda, str(c.data)]
        esiti.append(Esito(c, r["risposta"], tuple(dict.fromkeys(id_articolo(f["id"]) for f in r["fonti"]))))
    righe = [f"# Risposte della demo ({date.today()})", "", "| Misura | Risultato |", "| --- | --- |"]
    righe += [f"| {nome} | {quanti} su {totale} |" for nome, (quanti, totale) in riepilogo(esiti).items()]
    righe += ["", "| Domanda | Data | Attesa | Ottenuta | Citati |", "| --- | --- | --- | --- | --- |"]
    for e in esiti:
        citati = ", ".join(articolo(id_) for id_ in e.citazioni) or "nessuno"
        testo = " ".join(e.risposta.split()).replace("|", "\\|")
        righe.append(f"| {e.caso.domanda} | {e.caso.data} | {e.caso.risposta} | {testo} | {citati} |")
    (RISULTATI / f"demo-{ccnl}.md").write_text("\n".join(righe) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
