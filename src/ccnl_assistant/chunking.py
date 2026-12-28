"""Chunking: trasforma il testo di un CCNL in un chunk per ogni articolo.

Struttura attesa del documento:

    # Titolo del contratto
    Versione: ...
    Validità: dal 1 gennaio 2025 al 31 dicembre 2027
    ## TITOLO IV — FERIE, PERMESSI E FESTIVITÀ
    ### Art. 30 — Ferie
    testo dell'articolo...
"""

import re
from dataclasses import dataclass
from datetime import date

MESI = {
    "gennaio": 1,
    "febbraio": 2,
    "marzo": 3,
    "aprile": 4,
    "maggio": 5,
    "giugno": 6,
    "luglio": 7,
    "agosto": 8,
    "settembre": 9,
    "ottobre": 10,
    "novembre": 11,
    "dicembre": 12,
}

VALIDITA = re.compile(r"^Validità: dal (\d+) (\w+) (\d{4}) al (\d+) (\w+) (\d{4})", re.MULTILINE)
ARTICOLO = re.compile(r"^### Art\. (\S+) — (.+)$", re.MULTILINE)
TITOLO = re.compile(r"^## (.+)$", re.MULTILINE)


@dataclass(frozen=True)
class Chunk:
    """Un articolo in una certa versione del contratto, con i metadati per filtrare e citare."""

    ccnl: str  # es. "servizi-digitali"
    titolo: str  # es. "TITOLO IV — FERIE, PERMESSI E FESTIVITÀ"
    articolo: str  # es. "30"
    rubrica: str  # es. "Ferie"
    testo: str  # il corpo dell'articolo, senza la riga di intestazione
    valido_dal: date
    valido_al: date  # ultimo giorno di validità, compreso

    @property
    def id(self) -> str:
        """Identifica articolo e versione, es. "servizi-digitali:art-30@2025-01-01"."""
        return f"{self.ccnl}:art-{self.articolo}@{self.valido_dal.isoformat()}"

    def testo_da_indicizzare(self) -> str:
        """Il testo usato per la ricerca: aggiunge titolo e rubrica al corpo.

        Così un articolo che dice solo "26 giorni" porta con sé anche la parola "ferie".
        """
        return f"{self.titolo}\nArt. {self.articolo} — {self.rubrica}\n{self.testo}"


def pulisci(testo: str) -> str:
    """Toglie i commenti HTML, gli spazi a fine riga e le righe vuote ripetute.

    Tra due paragrafi resta al massimo una riga vuota. Il risultato non ha spazi
    o righe vuote all'inizio e alla fine.
    """
    testo = re.sub(r"<!--.*?-->", "", testo, flags=re.DOTALL)
    testo = "\n".join(riga.rstrip() for riga in testo.splitlines())
    return re.sub(r"\n{3,}", "\n\n", testo).strip()


def leggi_validita(testo: str) -> tuple[date, date]:
    """Legge le due date dalla riga "Validità: dal 1 gennaio 2025 al 31 dicembre 2027".

    Solleva ValueError se la riga non c'è.
    """
    trovata = VALIDITA.search(testo)
    if trovata is None:
        raise ValueError("riga 'Validità: dal ... al ...' non trovata")
    giorno_dal, mese_dal, anno_dal, giorno_al, mese_al, anno_al = trovata.groups()
    return (
        date(int(anno_dal), MESI[mese_dal], int(giorno_dal)),
        date(int(anno_al), MESI[mese_al], int(giorno_al)),
    )


def chunk_per_articolo(testo: str, ccnl: str) -> list[Chunk]:
    """Divide un CCNL già pulito in un Chunk per articolo, nell'ordine del documento."""
    valido_dal, valido_al = leggi_validita(testo)
    chunk: list[Chunk] = []
    # Il documento è una sequenza di TITOLI, ognuno con dentro i suoi articoli.
    # split() con gruppi di cattura restituisce: [prima, intestazione, corpo, intestazione, corpo, ...]
    parti = TITOLO.split(testo)
    for titolo, corpo_titolo in zip(parti[1::2], parti[2::2], strict=True):
        articoli = ARTICOLO.split(corpo_titolo)
        for numero, rubrica, corpo in zip(articoli[1::3], articoli[2::3], articoli[3::3], strict=True):
            chunk.append(Chunk(ccnl, titolo, numero, rubrica, corpo.strip(), valido_dal, valido_al))
    return chunk
