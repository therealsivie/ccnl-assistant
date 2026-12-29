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
    pagine = [p for g in gruppi for p in g]
    if sum(len(r) if isinstance(r, str) else MIN_CARATTERI for p in pagine for r in p) < MIN_CARATTERI * len(pagine):
        raise ValueError(f"{file.name}: quasi nessun testo, sembra una scansione. Serve prima un OCR")
    return unisci_tabelle_spezzate(pulisci_pagine(pagine))


def leggi_allineate(file: Path, pagine: Sequence[int]) -> str:
    """Il testo di alcune pagine con le colonne allineate da spazi: serve a capire le tabelle senza bordi."""
    with pdfplumber.open(file, pages=list(pagine)) as pdf:
        return "\n".join(p.extract_text(layout=True) for p in pdf.pages)


def _leggi_pagine(file: Path, da: int, a: int) -> list[list[RigaPagina]]:
    with pdfplumber.open(file, pages=list(range(da + 1, a + 1))) as pdf:
        return [[r for colonna in _colonne(p) for r in _leggi_pagina(colonna)] for p in pdf.pages]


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

    risultato = []
    for numero, (pagina, bordo) in enumerate(zip(pagine, bordi, strict=True), start=1):
        for i, r in enumerate(pagina):
            if not isinstance(r, str):
                risultato.append(Riga(" ".join(c for riga in r for c in riga if c), numero, r))
                continue
            ripetuta = i in bordo and ripetute[_chiave(r)] >= minimo
            numero_di_pagina = not r.strip().isdecimal() or int(r) - numero == scarto
            if not (ripetuta and numero_di_pagina) and not VOCE_INDICE.search(r):
                risultato.append(Riga(" ".join(r.split()), numero))
    return risultato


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
