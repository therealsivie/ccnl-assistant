"""Tiene la traccia di tutti i CCNL vigenti e scarica i PDF dall'archivio pubblico del CNEL.

Uso:
  uv run --with openpyxl python scripts/traccia.py aggiorna           # riscrive docs/traccia-ccnl.md
  uv run --with openpyxl python scripts/traccia.py aggiorna --nuovi   # riscarica anche i dati dal CNEL
  uv run python scripts/traccia.py scarica H011 C011                  # scarica i PDF di questi contratti

`aggiorna` conserva le colonne compilate a mano (Convertito, Verificato, Note) e ricalcola tutto il resto.
I PDF finiscono in data/reali/fonti/<codice>/, che resta fuori dal repo.
"""

import argparse
import base64
import io
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
TRACCIA = RADICE / "docs/traccia-ccnl.md"
FONTI = RADICE / "data/reali/fonti"
COPIA = RADICE / "data/reali/cnel"  # copia locale delle risposte del CNEL

PAGINA_ELENCO = "https://www.cnel.it/archivio-contratti/entra-nell-archivio/dati-applicazione-dal-2018"
ARCHIVIO = "https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi"

# Ordine di lavoro: (sottosezione usata dal CNEL, titolo della fase)
FASI = [
    ("CCNL settore vigenti o ultrattivi", "Fase 1 — CCNL di settore del privato"),
    ("Settore pubblico", "Fase 2 — Settore pubblico"),
    ("CCNL dirigenti settore privato", "Fase 3 — Dirigenti del privato"),
    ("contratti aziendali di livello nazionale", "Fase 4 — Contratti aziendali nazionali"),
    ("altri CCNL", "Fase 5 — Altri CCNL"),
    ("CCNL di nuovo deposito", "Fase 6 — CCNL depositati da poco"),
    ("parasubordinati", "Fase 7 — Collaboratori"),
    ("Settore privato - AEC", "Fase 8 — Accordi per lavoratori autonomi (AEC)"),
]
COLONNE = ["Codice", "Contratto", "Datori", "Dipendenti", "Scadenza", "Testo completo", "PDF"]
A_MANO = ["Convertito", "Verificato", "Note"]

MODELLO = """\
# Traccia dei CCNL

Tutti i {totale} contratti nazionali vigenti secondo l'archivio del CNEL (elenco aggiornato al {aggiornato},
documenti letti il {letto}). In ogni fase si parte dai contratti con più dipendenti.

## Come si usa

Per ogni contratto, dall'alto verso il basso:

1. **PDF**: `uv run python scripts/traccia.py scarica H011`. I file vanno in `data/reali/fonti/H011/`, fuori dal
   repo.
2. **Convertito**: `uv run python -m ccnl_assistant.ingestion file.pdf --nome commercio`, poi si guarda il file
   `.controlli.txt`. Nella colonna si scrive il nome del file `.md`. I dettagli sono in
   [ccnl-reali.md](ccnl-reali.md).
3. **Verificato**: `sì` solo quando ci sono domande di valutazione per quel contratto e i risultati vanno bene.
4. Si rigenera il file: `uv run --with openpyxl python scripts/traccia.py aggiorna`. Le ultime tre colonne si
   scrivono a mano e restano; le altre vengono ricalcolate, quindi modificarle non serve.

## Come si legge

- **Dipendenti**: dati INPS 2025; per il settore pubblico conto annuale 2024. Servono a decidere l'ordine e in alcuni
  casi sono molto più bassi del vero: gli operai agricoli (A011) risultano poche migliaia.
  `0` vuol dire che il dato manca o che nessuna azienda lo dichiara.
- **Scadenza**: la più lontana tra gli accordi depositati. ⚠ vuol dire che è passata: il contratto può valere ancora,
  oppure il rinnovo non è stato depositato e va cercato sui siti di chi firma.
- **Testo completo**: data di firma dell'ultimo testo completo depositato. `no` vuol dire che il contratto va
  ricostruito dai singoli accordi: è il caso più difficile.
- **PDF**: scaricati/necessari. Servono l'ultimo testo completo e tutto ciò che è stato firmato dopo.
  Le scansioni non hanno testo: vanno passate da un OCR, oppure si cerca il PDF originale sui siti di chi firma.

## Riepilogo

| Fase | Contratti | Dipendenti | Quota del privato | Documenti | PDF completi | Convertiti | Verificati |
| --- | --- | --- | --- | --- | --- | --- | --- |
{riepilogo}
{tabelle}

Fonte: [archivio dei contratti collettivi del CNEL](https://www.cnel.it/archivio-contratti).
"""


def chiedi(url: str) -> bytes:
    """Scarica un indirizzo, riprovando due volte se la rete fa i capricci."""
    for tentativo in range(3):
        try:
            with urllib.request.urlopen(url, timeout=60) as risposta:
                return risposta.read()
        except OSError:
            if tentativo == 2:
                raise
            time.sleep(2 * (tentativo + 1))
    raise AssertionError("irraggiungibile")


def numero(valore: object) -> int:
    return int(valore) if isinstance(valore, int | float) else 0


def leggi_elenco(nuovi: bool) -> tuple[list[dict], str]:
    """I CCNL vigenti dall'Excel del CNEL, con i dipendenti, e la data di aggiornamento del file."""
    import openpyxl  # serve solo qui: non è una dipendenza dell'app

    file = COPIA / "applicazione.xlsx"
    if nuovi or not file.exists():
        pagina = chiedi(PAGINA_ELENCO).decode("utf-8", "replace")
        trovato = re.search(r'href="([^"]+\.xlsx[^"]*)"', pagina)
        if not trovato:
            sys.exit("Non trovo più l'Excel nella pagina del CNEL: " + PAGINA_ELENCO)
        percorso = urllib.parse.quote(trovato[1].replace("&#x27;", "'"), safe="/?=&'%")
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(chiedi("https://www.cnel.it" + percorso))

    libro = openpyxl.load_workbook(file, read_only=True)
    guida = [c for riga in libro["guida al file"].iter_rows(values_only=True) for c in riga]
    aggiornato = next((c.date().isoformat() for c in guida if hasattr(c, "date")), "?")
    intestazione, *righe = libro["1 - dati quantitativi"].iter_rows(values_only=True)
    contratti = []
    for valori in righe:
        riga = dict(zip(intestazione, valori, strict=False))
        if riga["status"] != "vigente":
            continue  # confluiti in altri contratti o cessati
        # Per il pubblico il 2025 non c'è ancora: si usa l'ultimo anno disponibile
        dipendenti = numero(riga["n° dipendenti 2025"]) or numero(riga["n° dipendenti 2024"])
        contratti.append(
            {
                "codice": str(riga["CCNL id"]).strip(),
                "sezione": riga["Settore privato e pubblico - sottosezione"],
                "titolo": str(riga["CCNL titolo"]),
                "datori": str(riga["firmatari datoriali"] or ""),
                "dipendenti": dipendenti,
            }
        )
    return contratti, aggiornato


def leggi_accordi(codice: str, nuovi: bool) -> list[dict]:
    """Tutti gli accordi depositati per un contratto, dal più recente."""
    file = COPIA / "accordi" / f"{codice}.json"
    if nuovi or not file.exists():
        risposta = json.loads(chiedi(f"{ARCHIVIO}/cerca/accordi/codice-ccnl/{codice}?pageSize=200"))
        pagina = risposta["pagedList"]
        if pagina["totalElements"] != len(pagina["content"]):
            raise RuntimeError(f"{codice}: il CNEL ha dato solo una parte degli accordi")
        campi = ["idAccordo", "tipologiaAccordo", "titolo", "dataStipula", "dataDecorrenza", "dataScadenzaContrattuale"]
        accordi = [{c: a[c] for c in campi} for a in pagina["content"]]
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps(accordi, ensure_ascii=False, indent=1), encoding="utf-8")
    return json.loads(file.read_text(encoding="utf-8"))


def da_scaricare(accordi: list[dict]) -> list[dict]:
    """I documenti che servono per il testo in vigore: l'ultimo testo completo e ciò che è stato firmato dopo.

    Senza un testo completo servono tutti: il contratto va ricostruito dagli accordi.
    """
    completi = [a["dataStipula"] for a in accordi if a["tipologiaAccordo"] == "Testo definitivo" and a["dataStipula"]]
    if not completi:
        return accordi
    base = max(completi)
    return [
        a
        for a in accordi
        if (a["dataStipula"] or "") > base or (a["dataStipula"] == base and a["tipologiaAccordo"] == "Testo definitivo")
    ]


def nome_pdf(accordo: dict, scansione: bool = False) -> str:
    """Es. 2026-02-03-testo-definitivo-246574: data, tipo e numero dell'accordo nell'archivio."""
    tipo = re.sub(r"[^a-z]+", "-", (accordo["tipologiaAccordo"] or "accordo").lower()).strip("-")
    return f"{accordo['dataStipula'] or 'senza-data'}-{tipo}{'-scansione' * scansione}-{accordo['idAccordo']}"


def scaricato(codice: str, accordo: dict) -> Path | None:
    return next((FONTI / codice).glob(f"*-{accordo['idAccordo']}.*"), None)


def e_scansione(contenuto: bytes) -> bool:
    """Vero se le prime pagine non hanno testo: il convertitore non le legge, serve prima un OCR."""
    import pdfplumber

    with pdfplumber.open(io.BytesIO(contenuto)) as pdf:
        return sum(len(p.extract_text() or "") for p in pdf.pages[:5]) < 200


def scarica(codice: str) -> None:
    accordi = da_scaricare(leggi_accordi(codice, nuovi=False))
    if not accordi:
        print(f"{codice}: nessun documento nell'archivio del CNEL")
    for accordo in accordi:
        if scaricato(codice, accordo):
            continue
        risposta = json.loads(chiedi(f"{ARCHIVIO}/scarica/accordi/{accordo['idAccordo']}"))["model"]
        contenuto = base64.b64decode(risposta["fileContent"])
        estensione = Path(risposta["simpleFileName"]).suffix.lower()
        if estensione == ".pdf" and b"%PDF" not in contenuto[:1024]:
            print(f"{codice}: {accordo['idAccordo']} non è un PDF valido, saltato")
            continue
        scansione = estensione == ".pdf" and e_scansione(contenuto)
        file = FONTI / codice / (nome_pdf(accordo, scansione) + estensione)
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(contenuto)
        print(f"{codice}: {file.name} ({len(contenuto) / 1e6:.1f} MB)")


def cella(testo: str, massimo: int = 0) -> str:
    """Testo adatto a una cella: una riga sola, senza barre verticali, accorciato se serve."""
    testo = " ".join(testo.split()).replace("|", "/")
    return testo[: massimo - 1].rstrip() + "…" if massimo and len(testo) > massimo else testo


def leggi_a_mano(testo: str) -> dict[str, list[str]]:
    """Le colonne compilate a mano nella traccia esistente, per codice."""
    trovate = {}
    for riga in testo.splitlines():
        celle = [c.strip() for c in riga.strip().strip("|").split("|")]
        if len(celle) == len(COLONNE) + len(A_MANO) and re.fullmatch(r"[A-Z0-9]{4}", celle[0]):
            trovate[celle[0]] = celle[len(COLONNE) :]
    return trovate


def riga_contratto(contratto: dict, accordi: list[dict], a_mano: list[str], oggi: str) -> str:
    servono = da_scaricare(accordi)
    presi = [f for a in servono if (f := scaricato(contratto["codice"], a))]
    scansioni = sum("-scansione-" in f.name for f in presi)
    scadenza = max((a["dataScadenzaContrattuale"] or "" for a in accordi), default="")
    completi = [a["dataStipula"] or "" for a in accordi if a["tipologiaAccordo"] == "Testo definitivo"]
    celle = [
        contratto["codice"],
        cella(contratto["titolo"], 110),
        cella(contratto["datori"], 60),
        f"{contratto['dipendenti']:,}".replace(",", "."),
        f"{scadenza} ⚠" if scadenza and scadenza < oggi else scadenza or "?",
        max(completi, default="") or "no",
        f"{len(presi)}/{len(servono)}" + (f" ({scansioni} scansioni)" if scansioni else ""),
        *a_mano,
    ]
    return "| " + " | ".join(celle) + " |"


def scrivi_traccia(contratti: list[dict], accordi: dict[str, list[dict]], aggiornato: str, vecchia: str) -> str:
    oggi = date.today().isoformat()
    a_mano = leggi_a_mano(vecchia)
    privati = sum(c["dipendenti"] for c in contratti if c["sezione"] != "Settore pubblico") or 1
    tabelle, riepilogo = [], []
    for sezione, titolo in FASI:
        gruppo = sorted(
            (c for c in contratti if c["sezione"] == sezione), key=lambda c: (-c["dipendenti"], c["codice"])
        )
        note = [a_mano.get(c["codice"], [""] * len(A_MANO)) for c in gruppo]
        servono = [(c["codice"], da_scaricare(accordi[c["codice"]])) for c in gruppo]
        completi = sum(bool(s) and all(scaricato(codice, a) for a in s) for codice, s in servono)
        dipendenti = sum(c["dipendenti"] for c in gruppo)
        quota = "—" if sezione == "Settore pubblico" else f"{100 * dipendenti / privati:.1f}%".replace(".", ",")
        celle = [
            titolo,
            len(gruppo),
            f"{dipendenti:,}".replace(",", "."),
            quota,
            sum(len(s) for _, s in servono),
            completi,
            sum(bool(n[0]) for n in note),
            sum(bool(n[1]) for n in note),
        ]
        riepilogo.append("| " + " | ".join(map(str, celle)) + " |")
        testata = COLONNE + A_MANO
        tabelle += [f"\n## {titolo}\n", "| " + " | ".join(testata) + " |", "|" + " --- |" * len(testata)]
        tabelle += [riga_contratto(c, accordi[c["codice"]], n, oggi) for c, n in zip(gruppo, note, strict=True)]

    return MODELLO.format(
        totale=f"{len(contratti):,}".replace(",", "."),
        aggiornato=aggiornato,
        letto=oggi,
        riepilogo="\n".join(riepilogo),
        tabelle="\n".join(tabelle),
    )


def aggiorna(nuovi: bool) -> None:
    contratti, aggiornato = leggi_elenco(nuovi)
    ignote = {c["sezione"] for c in contratti} - {s for s, _ in FASI}
    if ignote:
        sys.exit(f"Il CNEL usa sezioni nuove, vanno aggiunte a FASI: {ignote}")
    codici = [c["codice"] for c in contratti]
    with ThreadPoolExecutor(4) as gruppo:  # poche richieste insieme, per non pesare sul CNEL
        accordi = dict(zip(codici, gruppo.map(lambda c: leggi_accordi(c, nuovi), codici), strict=True))
    vecchia = TRACCIA.read_text(encoding="utf-8") if TRACCIA.exists() else ""
    TRACCIA.write_text(scrivi_traccia(contratti, accordi, aggiornato, vecchia), encoding="utf-8", newline="\n")
    print(f"{TRACCIA.relative_to(RADICE)}: {len(contratti)} contratti")


if __name__ == "__main__":
    lettore = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    comandi = lettore.add_subparsers(dest="comando", required=True)
    comandi.add_parser("aggiorna").add_argument("--nuovi", action="store_true", help="riscarica i dati dal CNEL")
    comandi.add_parser("scarica").add_argument("codici", nargs="+")
    scelte = lettore.parse_args()
    if scelte.comando == "aggiorna":
        aggiorna(scelte.nuovi)
    else:
        for codice in scelte.codici:
            scarica(codice.upper())
