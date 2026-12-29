"""Dal PDF alle righe di testo, senza intestazioni e numeri di pagina."""

import re
from collections import Counter
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pdfplumber
from pdfplumber.page import Page

BORDO = 3  # quante righe in cima e in fondo alla pagina possono essere intestazioni
MIN_CARATTERI = 200  # sotto questa media per pagina il PDF è quasi certamente una scansione
INIZIO_ARTICOLO = re.compile(r"art(?:icolo|\.)? *\d+", re.IGNORECASE)
VOCE_INDICE = re.compile(r"(?:\. ?){5,}\s*\d*\s*$|…{2,}\s*\d*\s*$")


type Tabella = tuple[tuple[str, ...], ...]


@dataclass(frozen=True)
class Riga:
    testo: str
    pagina: int  # a partire da 1
    tabella: Tabella | None = None  # le celle, se la "riga" è una tabella con i bordi


type RigaPagina = str | Tabella


def leggi_pdf(file: Path) -> list[Riga]:
    """Le righe del PDF nell'ordine in cui si leggono sulla pagina."""
    pagine = _leggi_tutte(file)
    if sum(len(r) if isinstance(r, str) else MIN_CARATTERI for p in pagine for r in p) < MIN_CARATTERI * len(pagine):
        raise ValueError(f"{file.name}: quasi nessun testo, sembra una scansione. Serve prima un OCR")
    return ricuci_parole(unisci_tabelle_spezzate(pulisci_pagine(pagine)))


def _leggi_tutte(file: Path) -> list[list[RigaPagina]]:
    """Legge secondo la posizione sulla pagina: l'ordine interno del PDF può essere diverso."""
    with pdfplumber.open(file) as pdf:
        quante = len(pdf.pages)
    # Un processo per blocco di pagine: l'analisi è lenta e usa solo la CPU.
    blocchi = [(file, da, min(da + 20, quante)) for da in range(0, quante, 20)]
    if len(blocchi) == 1:
        gruppi = [_leggi_pagine(*blocchi[0])]
    else:
        with ProcessPoolExecutor(min(4, len(blocchi))) as gruppo:
            gruppi = list(gruppo.map(_leggi_pagine, *zip(*blocchi, strict=True)))
    return [p for g in gruppi for p in g]


def leggi_allineate(file: Path, pagine: Sequence[int]) -> str:
    """Il testo di alcune pagine con le colonne allineate da spazi: serve a capire le tabelle senza bordi."""
    with pdfplumber.open(file, pages=list(pagine)) as pdf:
        return "\n".join(p.extract_text(layout=True) for p in pdf.pages)


def _leggi_pagine(file: Path, da: int, a: int) -> list[list[RigaPagina]]:
    with pdfplumber.open(file, pages=list(range(da + 1, a + 1))) as pdf:
        pagine = []
        for p in pdf.pages:
            pagine.append([r for colonna in _colonne(_senza_rimandi(p)) for r in _leggi_pagina(colonna)])
            p.close()  # altrimenti pdfplumber tiene in memoria tutte le pagine già lette
        return pagine


def _senza_rimandi(pagina: Page) -> Page:
    """Toglie i numerini che rimandano alle note: incollati al testo cambierebbero i numeri ("2019" + nota 23)."""
    rimandi: set[tuple[float, float]] = set()
    parola = ""  # le lettere attaccate prima del carattere in esame
    base = None  # l'ultimo carattere di misura normale
    fine = 0.0  # dove finisce il carattere precedente, anche se è un numerino: "23" sono due cifre
    for c in pagina.chars:
        attaccato, fine = -1 < c["x0"] - fine < 2, c["x1"]
        if (
            base
            and attaccato
            and c["text"].isdigit()
            and c["size"] < 0.75 * base["size"]
            and base["top"] - 2 < c["top"] < c["bottom"] < base["bottom"] - 1
            and parola.lower() not in {"m", "cm", "km", "mm"}  # metri quadri, non una nota
        ):
            rimandi.add((c["x0"], c["top"]))
            continue
        parola = "" if not c["text"].strip() else (parola if attaccato else "") + c["text"]
        base = c if c["text"].strip() else None
    if not rimandi:
        return pagina
    return pagina.filter(lambda o: o["object_type"] != "char" or (o["x0"], o["top"]) not in rimandi)


def _colonne(pagina: Page) -> list[Page]:
    """Se la pagina è stampata su due colonne le separa: altrimenti ogni riga mescolerebbe due frasi."""
    righe = pagina.extract_text_lines(return_chars=False)
    x0, _, x1, _ = pagina.bbox
    centro = (x0 + x1) / 2
    parole = pagina.extract_words()
    a_cavallo = {round(p["top"]) for p in parole if p["x0"] < centro + 4 and p["x1"] > centro - 4}
    sinistra = sum(p["x1"] <= centro for p in parole)
    if len(righe) < 20 or len(a_cavallo) > 0.1 * len(righe) or not 0.3 < sinistra / len(parole) < 0.7:
        return [pagina]
    if pagina.find_tables():  # una tabella larga lascia vuoto il centro, ma non è una pagina su due colonne
        return [pagina]
    _, y0, _, y1 = pagina.bbox
    return [pagina.crop((x0, y0, centro, y1)), pagina.crop((centro, y0, x1, y1))]


def _leggi_pagina(pagina: Page) -> list[RigaPagina]:
    elementi: list[tuple[float, RigaPagina]] = []
    resto = pagina
    for t in pagina.find_tables():
        celle = tuple(tuple(" ".join((c or "").split()) for c in riga) for riga in t.extract())
        celle = _senza_vuote(celle)
        # Un riquadro intorno al testo non è una tabella
        if len(celle) < 2 or len(celle[0]) < 2 or any(INIZIO_ARTICOLO.match(c) for r in celle for c in r):
            continue
        senza = resto.filter(lambda o, bbox=t.bbox: not _dentro(o, bbox))
        tolte = _conta_parole(resto) - _conta_parole(senza)
        # Le sottolineature sembrano bordi: se le celle perdono o spezzano una parola, quella non è una tabella
        if tolte != Counter(" ".join(c for r in celle for c in r).split()):
            continue
        elementi.append((t.bbox[1], celle))
        resto = senza
    elementi += [(r["top"], r["text"]) for r in resto.extract_text_lines(return_chars=False)]
    risultato: list[RigaPagina] = []
    for _, elemento in sorted(elementi, key=lambda e: e[0]):
        risultato.append(elemento)
    return risultato


def _dentro(oggetto: dict[str, Any], bbox: tuple[float, float, float, float]) -> bool:
    x, y = (oggetto["x0"] + oggetto["x1"]) / 2, (oggetto["top"] + oggetto["bottom"]) / 2
    return bbox[0] <= x <= bbox[2] and bbox[1] <= y <= bbox[3]


def _conta_parole(pagina: Page) -> Counter[str]:
    return Counter(p["text"] for p in pagina.extract_words())


def _senza_vuote(celle: Tabella) -> Tabella:
    righe = [r for r in celle if any(r)]
    piene = [i for i in range(len(righe[0])) if any(r[i] for r in righe)] if righe else []
    return tuple(tuple(r[i] for i in piene) for r in righe)


def unisci_tabelle_spezzate(righe: Sequence[Riga]) -> list[Riga]:
    """Una tabella che continua nella pagina dopo torna una sola, senza ripetere l'intestazione."""
    risultato: list[Riga] = []
    for r in righe:
        prima = risultato[-1] if risultato else None
        if (
            prima
            and r.tabella
            and prima.tabella
            and r.pagina > prima.pagina
            and len(r.tabella[0]) == len(prima.tabella[0])
        ):
            nuove = r.tabella[1:] if r.tabella[0] == prima.tabella[0] else r.tabella
            # La pagina resta la prima; l'ultima serve solo a capire se la tabella continua ancora
            risultato[-1] = Riga(prima.testo, prima.pagina, prima.tabella + nuove)
        else:
            risultato.append(r)
    return risultato


def tabella_markdown(celle: Tabella) -> str:
    righe = ["| " + " | ".join(c.replace("|", "/") for c in r) + " |" for r in celle]
    return "\n".join([righe[0], "| " + " | ".join("---" for _ in celle[0]) + " |", *righe[1:]])


def pulisci_pagine(pagine: Sequence[Sequence[RigaPagina]]) -> list[Riga]:
    """Toglie le righe che si ripetono ai bordi di molte pagine e le voci dell'indice con i puntini."""
    bordi = [{*range(min(BORDO, len(p))), *range(max(0, len(p) - BORDO), len(p))} for p in pagine]
    ai_bordi = [
        (numero, r)
        for numero, (pagina, bordo) in enumerate(zip(pagine, bordi, strict=True), start=1)
        for i, r in enumerate(pagina)
        if i in bordo and isinstance(r, str)
    ]
    ripetute = Counter(chiave for _, chiave in {(n, _chiave(r)) for n, r in ai_bordi})
    minimo = max(3, 0.3 * len(pagine))  # non la metà: pagine pari e dispari possono avere intestazioni diverse
    # Un numero da solo a fine pagina può essere il numero di pagina o un valore: si toglie solo se cresce con le pagine
    scarti = Counter(int(r) - n for n, r in ai_bordi if r.strip().isdecimal())
    scarto = scarti.most_common(1)[0][0] if scarti else 0

    di_capitolo = _intestazioni_di_capitolo(pagine)
    risultato = []
    for numero, (pagina, bordo) in enumerate(zip(pagine, bordi, strict=True), start=1):
        for i, r in enumerate(pagina):
            if i == 0 and numero in di_capitolo:
                continue
            if not isinstance(r, str):
                risultato.append(_riga_tabella(compatta_colonne(r), numero))
                continue
            ripetuta = i in bordo and ripetute[_chiave(r)] >= minimo
            numero_di_pagina = not r.strip().isdecimal() or int(r) - numero == scarto
            if not (ripetuta and numero_di_pagina) and not VOCE_INDICE.search(r):
                risultato.append(Riga(" ".join(r.split()), numero))
    return risultato


def _intestazioni_di_capitolo(pagine: Sequence[Sequence[RigaPagina]]) -> set[int]:
    """Le pagine che iniziano con il nome del capitolo: la stessa prima riga su almeno 3 pagine vicine.

    Solo la prima riga: in fondo alla pagina si ripetono anche frasi vere del contratto.
    """
    prime: dict[str, list[int]] = {}
    for numero, pagina in enumerate(pagine, start=1):
        if pagina and isinstance(r := pagina[0], str) and len(r) > 5 and not INIZIO_ARTICOLO.match(r):
            prime.setdefault(" ".join(r.split()), []).append(numero)
    trovate: set[int] = set()
    for numeri in prime.values():
        vicine: list[int] = []
        for n in [*numeri, 10**9]:  # l'ultimo chiude l'ultimo gruppo
            if vicine and n - vicine[-1] > 2:  # 2: può stare solo sulle pagine pari o solo sulle dispari
                trovate.update(vicine if len(vicine) >= 3 else [])
                vicine = []
            vicine.append(n)
    return trovate


def ricuci_parole(righe: Sequence[Riga]) -> list[Riga]:
    """Riporta intere le parole spezzate a fine riga ("indi-" / "cati"), sulla riga dove iniziano."""
    note = Counter(p.lower() for r in righe for p in re.findall(r"[^\W\d_]+(?:-[^\W\d_]+)*", r.testo))
    risultato: list[Riga] = []
    for r in righe:
        if r.tabella:  # nelle celle gli a capo sono già diventati spazi
            celle = tuple(tuple(_ricuci_cella(c, note) for c in riga) for riga in r.tabella)
            risultato.append(_riga_tabella(celle, r.pagina))
            continue
        prima = risultato[-1] if risultato else None
        inizio = re.search(r"([^\W\d_]+)-$", prima.testo) if prima and not prima.tabella else None
        fine = re.match(r"([^\W\d_]+)(\S*)\s*", r.testo) if inizio else None
        if prima and inizio and fine and (unita := _unita(inizio[1], fine[1], note)):
            risultato[-1] = Riga(prima.testo[: inizio.start()] + unita + fine[2], prima.pagina)
            r = Riga(r.testo[fine.end() :], r.pagina)
            if not r.testo:
                continue
        risultato.append(r)
    return risultato


def _ricuci_cella(cella: str, note: Counter[str]) -> str:
    return re.sub(r"([^\W\d_]+)- ([^\W\d_]+)", lambda m: _unita(m[1], m[2], note) or m[0], cella)


def _unita(inizio: str, fine: str, note: Counter[str]) -> str | None:
    """La parola intera, o None se il trattino non spezzava una parola.

    Il trattino resta se nel documento la parola si scrive così ("tecnico-pratica").
    """
    intera, composta = note[(inizio + fine).lower()], note[f"{inizio}-{fine}".lower()]
    if not intera and not composta and (not fine[0].islower() or fine in {"e", "ed", "o"}):  # "pre- e post-"
        return None
    return f"{inizio}-{fine}" if composta > intera else inizio + fine


def _riga_tabella(celle: Tabella, pagina: int) -> Riga:
    return Riga(" ".join(c for riga in celle for c in riga if c), pagina, celle)


def compatta_colonne(celle: Tabella) -> Tabella:
    """Unisce due colonne vicine se nessuna riga le usa entrambe.

    Con le celle unite nel PDF, il valore può finire una colonna più in là della sua intestazione.
    """
    colonne: list[list[str]] = []
    for nuova in zip(*celle, strict=True):
        if colonne and not any(a and b for a, b in zip(colonne[-1], nuova, strict=True)):
            colonne[-1] = [a or b for a, b in zip(colonne[-1], nuova, strict=True)]
        else:
            colonne.append(list(nuova))
    return tuple(zip(*colonne, strict=True)) if len(colonne) > 1 else celle


def _chiave(riga: str) -> str:
    """Uguale su tutte le pagine anche se cambia il numero: "Pagina 12" e "Pagina 13" diventano "Pagina #"."""
    return re.sub(r"\d+", "#", " ".join(riga.split()))


def unisci_righe(righe: Sequence[str], larghezza: int) -> str:
    """Il PDF va a capo a fine riga: riunisce le frasi spezzate, non gli elenchi e le tabelle.

    `larghezza` è la lunghezza di una riga piena: una riga molto più corta finisce lì di proposito.
    """
    risultato: list[str] = []
    spezzata = False
    for riga in (r.strip() for r in righe):
        nuovo_punto = re.match(r"[•\-−–|]|\w\)|\d+[.)]", riga)
        if spezzata and riga and not nuovo_punto:
            risultato[-1] += " " + riga
        else:
            risultato.append(riga)
        spezzata = len(riga) > 0.75 * larghezza and not riga.endswith((".", ":", ";", "|"))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(risultato)).strip()


def larghezza_piena(righe: Sequence[Riga]) -> int:
    lunghezze = sorted(len(r.testo) for r in righe if r.testo and not r.tabella)
    return lunghezze[int(len(lunghezze) * 0.8)] if lunghezze else 0
