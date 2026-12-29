"""Aggiunge ai contratti le tabelle delle paghe, che nei PDF sono tra gli allegati: python scripts/tabelle.py

Legge i numeri dal PDF senza LLM e li controlla prima di scrivere: nel Commercio ogni paga deve essere la precedente
più l'aumento scritto nel contratto. Ogni tabella ha la sua validità, così a ogni data ne esiste una sola.
I file da scaricare sono indicati in docs/ccnl-reali.md. Si può rilanciare: sostituisce le tabelle già aggiunte.
"""

import re
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

import pdfplumber

from ccnl_assistant.calcoli import MESI, data

DATI = Path("data/reali")
FONTI = DATI / "fonti"
SEZIONE = "## TABELLE RETRIBUTIVE"
NUMERO = r"\d[\d.]*,\d\d"

LIVELLI = ["Quadri", "I", "II", "III", "IV", "V", "VI", "VII", "Operatori di vendita, I categoria"]
LIVELLI.append("Operatori di vendita, II categoria")


@dataclass
class Tabella:
    """I minimi del Commercio da una certa data. Per ogni livello: paga base, altri elementi, contingenza, totale."""

    lettera: str
    dal: date
    righe: list[list[str]]  # 4 numeri per livello, "" se manca; il quinto è il totale corretto dal 2020


def euro(testo: str) -> float:
    return float(testo.replace(".", "").replace(",", "."))


def leggi_commercio(testo: str) -> list[Tabella]:
    """Le tabelle "MINIMI CONTRATTUALI DA NOVEMBRE 2026", una riga per livello."""
    tabelle = []
    pezzi = re.split(r"(?i)tab\. ([A-Z])\s*-?\s*MINIMI CONTRATTUALI DA (\w+) (\d{4})", testo)
    for lettera, mese, anno, corpo in zip(pezzi[1::4], pezzi[2::4], pezzi[3::4], pezzi[4::4], strict=True):
        righe = []
        for riga in re.findall(rf"(?m)^(?:QUADRI|[IV]+|I+ categoria)((?: {NUMERO})+) *$", corpo):
            n = riga.split()
            # "Altri elementi" c'è solo per i Quadri (260,76) e per il VII livello (5,16)
            if len(righe) not in (0, 7):
                n.insert(1, "")
            righe.append(n + [""] * (5 - len(n)))
        if len(righe) != len(LIVELLI) or any(len(r) != 5 for r in righe):
            raise ValueError(f"tabella {lettera}: lette {len(righe)} righe, la forma non è quella attesa")
        tabelle.append(Tabella(lettera, date(int(anno), MESI.index(mese.lower()) + 1, 1), righe))
    return tabelle


def leggi_aumenti(contratto: str) -> dict[date, list[float]]:
    """La tabella dell'articolo "Aumenti retributivi mensili": per ogni decorrenza, l'aumento di ogni livello."""
    trovato = re.search(r"— Aumenti retributivi mensili\n[\s\S]*?\n((?:\|.*\n)+)", contratto)
    if trovato is None:
        raise ValueError("articolo sugli aumenti non trovato")
    intestazione, _, *righe = [[c.strip() for c in r.split("|")[1:-1]] for r in trovato[1].splitlines()]
    righe = [r for r in righe if len(r) > 2 and re.search(r"\d", r[1])]
    aumenti = {}
    for colonna, titolo in enumerate(intestazione):
        if d := re.search(r"(\d+)[._](\d+)[._](\d{4})", titolo):
            aumenti[date(int(d[3]), int(d[2]), int(d[1]))] = [euro(r[colonna].strip("€ ")) for r in righe]
    return aumenti


def controlla(tabelle: list[Tabella], aumenti: dict[date, list[float]]) -> list[str]:
    """Le incongruenze oltre un centesimo di arrotondamento: somme di riga e aumenti tra una tabella e l'altra."""
    dubbi = []
    for i, t in enumerate(tabelle):
        for livello, riga in enumerate(t.righe):
            somma = sum(euro(n) for n in riga[:3] if n)
            if abs(somma - euro(riga[3])) > 0.025:
                dubbi.append(f"tab. {t.lettera}, {LIVELLI[livello]}: totale {riga[3]}, ma la somma fa {somma:.2f}")
            if i:
                attesa = euro(tabelle[i - 1].righe[livello][0]) + aumenti[t.dal][livello]
                if abs(attesa - euro(riga[0])) > 0.015:
                    dubbi.append(f"tab. {t.lettera}, {LIVELLI[livello]}: paga {riga[0]}, attesa {attesa:.2f}")
    return dubbi


def scrivi_commercio(t: Tabella, al: date) -> str:
    colonne = ["Livello", "Paga base", "Altri elementi", "Contingenza + EDR", "Totale mensile"]
    if any(r[4] for r in t.righe):
        colonne.append("Totale mensile dal 1 gennaio 2020, se modificato")
    righe = [[nome, *r][: len(colonne)] for nome, r in zip(LIVELLI, t.righe, strict=True)]
    rubrica = f"Minimi contrattuali da {MESI[t.dal.month - 1]} {t.dal.year}: paga base e retribuzione mensile"
    return intestazione(f"Tabella {t.lettera}", rubrica, t.dal, al) + tabella_md(colonne, righe)


def intestazione(nome: str, rubrica: str, dal: date, al: date) -> str:
    return f"### {nome} — {rubrica}\n\nValidità: dal {data(dal)} al {data(al)}\n\nImporti lordi in euro.\n\n"


def tabella_md(colonne: list[str], righe: list[list[str]]) -> str:
    return "\n".join(f"| {' | '.join(r)} |" for r in [colonne, ["---"] * len(colonne), *righe])


def aggiungi(file: Path, tabelle: list[str]) -> None:
    contratto = file.read_text(encoding="utf-8").split(SEZIONE)[0].rstrip()
    file.write_text("\n\n".join([contratto, SEZIONE, *tabelle]) + "\n", encoding="utf-8", newline="\n")
    print(f"{file.name}: {len(tabelle)} tabelle")


def testo_pagine(file: Path, prima: int, ultima: int) -> str:
    with pdfplumber.open(file) as pdf:
        return "\n".join(pdf.pages[i - 1].extract_text() for i in range(prima, ultima + 1))


def commercio() -> None:
    tabelle = leggi_commercio(testo_pagine(FONTI / "commercio-2026.pdf", 483, 488))
    nel_2019 = {t.dal: t for t in leggi_commercio(testo_pagine(FONTI / "commercio-2019.pdf", 443, 447))}
    for t in tabelle:
        if (altra := nel_2019.get(t.dal)) and [r[:4] for r in altra.righe] != [r[:4] for r in t.righe]:
            print(f"  da guardare: tab. {t.lettera} diversa tra il PDF 2019 e il PDF 2026")
    file = [DATI / "commercio-2015-2019.md", DATI / "commercio-2023-2027.md"]
    aumenti = {k: v for f in file for k, v in leggi_aumenti(f.read_text(encoding="utf-8")).items()}
    for dubbio in controlla(tabelle, aumenti):
        print("  da guardare:", dubbio)

    fine = [t.dal - timedelta(days=1) for t in tabelle[1:]] + [date(2027, 3, 31)]
    scritte = [scrivi_commercio(t, al) for t, al in zip(tabelle, fine, strict=True)]
    vecchie = sum(t.dal < date(2023, 4, 1) for t in tabelle)
    aggiungi(file[0], scritte[:vecchie])
    aggiungi(file[1], scritte[vecchie:])


# Le colonne del PDF, da sinistra: tabella, titolo, nomi delle colonne
DOMESTICO = [
    ("A", "Lavoratori conviventi (art. 14, comma 1, lettera a): valori mensili", ["Valori mensili", "Indennità"]),
    ("B", "Lavoratori conviventi fino a 30 ore settimanali (art. 14, comma 2)", ["Valori mensili"]),
    ("C", "Lavoratori non conviventi (art. 14, comma 1, lettera b): paga oraria", ["Valori orari"]),
    (
        "D",
        "Assistenza notturna (art. 10): valori mensili",
        ["Assistenza a persone autosufficienti", "Assistenza a persone non autosufficienti"],
    ),
    ("E", "Presenza notturna (art. 11)", ["Valori mensili"]),
    (
        "F",
        "Indennità di vitto e alloggio, valori giornalieri per tutti i livelli",
        ["Pranzo e/o colazione", "Cena", "Alloggio", "Totale indennità vitto e alloggio"],
    ),
    ("G", "Lavoratori di cui all'art. 14, comma 9", ["Valori orari"]),
    (
        "H",
        "Indennità art. 34, comma 3 (baby sitter fino al sesto anno del bambino)",
        ["Valori mensili", "Valori mensili lavoratori tabella B", "Valori orari"],
    ),
    (
        "I",
        "Indennità art. 34, comma 4 (assistenza a più persone non autosufficienti)",
        ["Valori mensili", "Valori orari"],
    ),
    ("L", "Indennità art. 34, comma 7 (certificazione di qualità UNI 11766)", ["Valori mensili"]),
]
LIVELLI_DOMESTICO = ["Liv. unico", "A", "AS", "B", "BS", "C", "CS", "D", "DS"]


def domestico() -> None:
    """Una tabella sola, larga 19 colonne: si legge per posizione, perché il testo spezza i numeri ("1 .053,39")."""
    with pdfplumber.open(FONTI / "H501/2026-02-11-accordo-economico-245798.pdf") as pdf:
        pagina = pdf.pages[1]
        griglia = max(pagina.find_tables(), key=lambda t: len(t.rows[-1].cells))
        celle = [c for c in griglia.rows[-1].cells if c]
        # In ogni cella dell'ultima riga ci sono tutti i livelli, uno sotto l'altro
        colonne = [
            {round(r["top"]): re.sub(r"\s", "", r["text"]) for r in pagina.crop(c).extract_text_lines()} for c in celle
        ]
    altezze = sorted(colonne[0])
    attese = 1 + sum(len(c) for _, _, c in DOMESTICO)
    if len(colonne) != attese or [colonne[0][y] for y in altezze] != [x.replace(" ", "") for x in LIVELLI_DOMESTICO]:
        raise ValueError(f"tabella del lavoro domestico: {len(colonne)} colonne su {attese}, livelli {colonne[0]}")

    parti, usate = [], 1
    for lettera, titolo, nomi in DOMESTICO:
        gruppo = colonne[usate : usate + len(nomi)]
        usate += len(nomi)
        righe = []
        for livello, y in zip(LIVELLI_DOMESTICO, altezze, strict=True):
            valori = [next((v for y2, v in c.items() if abs(y2 - y) <= 3), "") for c in gruppo]
            if any(valori):
                righe.append(["Tutti" if lettera == "F" else livello, *valori])
        letti, presenti = sum(bool(v) for r in righe for v in r[1:]), sum(len(c) for c in gruppo)
        if letti != presenti or not all(re.fullmatch(NUMERO, v) for r in righe for v in r[1:] if v):
            raise ValueError(f"tabella {lettera}: letti {letti} valori su {presenti}: {righe}")
        parti.append(f"Tabella {lettera} - {titolo}\n\n{tabella_md(['Livello', *nomi], righe)}")
    # I minimi si aggiornano ogni 1° gennaio (art. 38): questi non valgono oltre il 2026
    inizio = intestazione(
        "Tabella A-L", "Minimi retributivi 2026, vitto e alloggio", date(2026, 1, 1), date(2026, 12, 31)
    )
    aggiungi(DATI / "domestico-2025-2028.md", [inizio + "\n\n".join(parti)])


if __name__ == "__main__":
    commercio()
    domestico()
