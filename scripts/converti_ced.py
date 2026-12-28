"""Ricostruisce le due versioni del CCNL CED, ICT, Professioni Digitali e STP (codice CNEL H601) dai PDF.

Uso: uv run --with pypdf python scripts/converti_ced.py

Legge data/reali/fonti/ced-2022.pdf e ced-2025.pdf, scrive data/reali/ced-2022-2025.md e ced-2025-2028.md.

Il PDF del 2025 non è un testo completo: riporta gli articoli modificati e nuovi, e degli altri dice solo
"Articolo Invariato". Il testo in vigore si ottiene quindi unendo i due documenti.
"""

import re
from dataclasses import dataclass
from pathlib import Path

CARTELLA = Path("data/reali")

INTESTAZIONE_PAGINA = re.compile(r"^CCNL CED, ICT, Professioni Digitali e STP.*\n\s*\d+\s*\n", re.MULTILINE)
INIZIO_ARTICOLO = re.compile(r"^\s*Art\. *(\d+)(?:[ \-–]*(bis|ter)\b)?\s*(?=\(|Specifiche)")
STATO = re.compile(r"\s*[-–]?\s*(?:Articolo|Titolo)\s+(Invariato|Modificato|Nuovo|Abrogato)\s*$", re.IGNORECASE)
RIGA_PAGA = re.compile(r"^(Quadri di\s+direzione|Quadri|I{1,3}S?|IV|VI?)\s+((?:€ [\d.,]+\s*){5})$", re.MULTILINE)

# Dal 2022 al 2025 è stato inserito un nuovo art. 271: gli ultimi due sono slittati di uno.
NUOVO_NUMERO = {"271": "272", "272": "273"}


@dataclass
class Articolo:
    numero: str
    titolo: str
    rubrica: str
    stato: str  # invariato, modificato, nuovo, abrogato; vuoto nel testo del 2022
    testo: str


def leggi_pdf(file: Path, prima_pagina: int) -> str:
    from pypdf import PdfReader

    pagine = PdfReader(file).pages[prima_pagina - 1 :]
    testo = "\n".join(p.extract_text() for p in pagine)
    testo = INTESTAZIONE_PAGINA.sub("", testo)
    return testo.split("ALLEGATI n. 9")[0]  # gli allegati del 2022 hanno articoli con una numerazione propria


def tabella_paga(testo: str) -> str:
    """Il PDF perde la struttura della tabella A: la ricompone in Markdown, una colonna per ogni decorrenza."""
    if "TABELLA A - " not in testo:
        return testo
    inizio, fine = testo.index("TABELLA A - "), testo.index("Indennità di funzione per i quadri")
    blocco = testo[inizio:fine]
    date = re.findall(r"AL ?(\d\d/\d\d/\d{4})", blocco)
    righe = [
        "Paga base lorda mensile per livello, con le date di decorrenza di ogni importo.",
        "",
        "| Livello | " + " | ".join(f"dal {d}" for d in date) + " |",
        "| --- |" + " --- |" * len(date),
    ]
    trovate = RIGA_PAGA.findall(blocco)
    if len(date) != 4 or len(trovate) != 9:
        raise ValueError(f"tabella A non riconosciuta: {len(date)} date, {len(trovate)} livelli")
    for livello, importi in trovate:
        valori = re.findall(r"[\d.,]+", importi)[: len(date)]  # l'ultima colonna è l'aumento totale
        righe.append(f"| {' '.join(livello.split())} | " + " | ".join(f"{v} euro" for v in valori) + " |")
    return testo[:inizio] + "\n".join(righe) + "\n\n" + testo[fine:]


def unisci_righe(testo: str) -> str:
    """Il PDF va a capo a fine pagina: riunisce le righe spezzate, non gli elenchi e le tabelle."""
    risultato: list[str] = []
    spezzata = False
    for riga in (r.strip() for r in testo.splitlines()):
        nuovo_punto = re.match(r"[•\-−–|]|\w\)|\d+[.)]", riga)
        if spezzata and riga and not nuovo_punto:
            risultato[-1] += " " + riga
        else:
            risultato.append(riga)
        spezzata = len(riga) > 80 and not riga.endswith((".", ":", ";", "|"))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(risultato)).strip()


def leggi_articoli(testo: str) -> dict[str, Articolo]:
    """Scorre le righe tenendo a mente il titolo e l'articolo corrente."""
    articoli: dict[str, Articolo] = {}
    titolo, corrente, nel_titolo = "", None, False
    for riga in tabella_paga(testo).splitlines():
        if re.match(r"\s*TITOLO [IVXL]+\b", riga):
            titolo, corrente, nel_titolo = STATO.sub("", riga.strip()), None, True
        elif trovato := INIZIO_ARTICOLO.match(riga):
            numero = trovato[1] + (trovato[2] or "")
            corrente = Articolo(numero, titolo, "", "", riga[trovato.end() :] + "\n")
            if numero in articoli:
                raise ValueError(f"articolo {numero} doppio")
            articoli[numero], nel_titolo = corrente, False
        elif corrente:
            corrente.testo += riga + "\n"
        elif nel_titolo and riga.strip() and (riga.isupper() or " — " not in titolo):
            titolo += (" " if " — " in titolo else " — ") + riga.strip()
    for a in articoli.values():
        separa_rubrica(a)
    return articoli


def separa_rubrica(a: Articolo) -> None:
    """ "(Ferie) - Articolo Invariato" + testo -> rubrica, stato, testo. La rubrica può stare su due righe."""
    if a.testo.startswith("("):
        profondita, i = 0, 0
        for i, c in enumerate(a.testo):  # noqa: B007 (i serve dopo il ciclo)
            profondita += (c == "(") - (c == ")")
            if profondita == 0:
                break
        rubrica, resto = a.testo[1:i], a.testo[i + 1 :]
    else:
        rubrica, _, resto = a.testo.partition("\n")
    prima_riga, _, seguito = resto.partition("\n")
    if stato := STATO.search(prima_riga):
        a.stato, prima_riga = stato[1].lower(), STATO.sub("", prima_riga)
    a.rubrica = " ".join(rubrica.split())
    a.testo = unisci_righe(prima_riga + "\n" + seguito)


def aggiorna(vecchi: dict[str, Articolo], novita: dict[str, Articolo]) -> dict[str, Articolo]:
    """Il testo in vigore: parte dal 2022 e applica le novità. Un articolo mai citato nel 2025 resta com'era."""
    risultato = {}
    for a in vecchi.values():
        numero = NUOVO_NUMERO.get(a.numero, a.numero)
        risultato[numero] = Articolo(numero, a.titolo, a.rubrica, "invariato", a.testo)
    for n in novita.values():
        vecchio = risultato.get(n.numero)
        if n.stato == "abrogato":
            del risultato[n.numero]
        elif n.stato in ("modificato", "nuovo"):
            risultato[n.numero] = n
        elif vecchio is None:
            raise ValueError(f"art. {n.numero} invariato ma assente nel 2022")
        if vecchio and n.stato != "nuovo" and semplifica(vecchio.rubrica) != semplifica(n.rubrica):
            print(
                f"  da controllare, art. {n.numero}: '{vecchio.rubrica}' -> '{n.rubrica}' ({n.stato or 'senza stato'})"
            )
    return risultato


def semplifica(testo: str) -> str:
    return re.sub(r"\W", "", testo.lower())


def ordine(a: Articolo) -> tuple[int, str]:
    trovato = re.match(r"(\d+)(\w*)", a.numero)
    assert trovato
    return int(trovato[1]), trovato[2]


def scrivi(file: Path, validita: str, articoli: dict[str, Articolo]) -> None:
    righe = ["# CCNL CED, ICT, Professioni Digitali e STP", "", f"Validità: {validita}"]
    titolo = ""
    for a in sorted(articoli.values(), key=ordine):
        if not a.testo:
            print(f"  art. {a.numero} senza testo, saltato: {a.rubrica}")
            continue
        if a.titolo != titolo:
            titolo = a.titolo
            righe += ["", f"## {titolo}"]
        righe += ["", f"### Art. {a.numero} — {a.rubrica}", "", a.testo]
    file.write_text("\n".join(righe) + "\n", encoding="utf-8", newline="\n")
    print(f"{file}: {len(articoli)} articoli")


def main() -> None:
    vecchi = leggi_articoli(leggi_pdf(CARTELLA / "fonti" / "ced-2022.pdf", prima_pagina=17))
    novita = leggi_articoli(leggi_pdf(CARTELLA / "fonti" / "ced-2025.pdf", prima_pagina=8))
    # Il CCNL 2022 scadeva il 31 marzo 2025, ma il suo ultimo articolo lo tiene in vigore fino al contratto
    # successivo, che decorre dal 1 settembre 2025.
    scrivi(CARTELLA / "ced-2022-2025.md", "dal 1 aprile 2022 al 31 agosto 2025", vecchi)
    scrivi(CARTELLA / "ced-2025-2028.md", "dal 1 settembre 2025 al 31 agosto 2028", aggiorna(vecchi, novita))


if __name__ == "__main__":
    main()
