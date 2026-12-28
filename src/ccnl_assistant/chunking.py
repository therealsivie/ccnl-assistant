"""Chunking: trasforma il testo di un CCNL in un chunk per ogni articolo.

Struttura attesa del documento:

    # Titolo del contratto
    Versione: ...
    Validità: dal 1 gennaio 2025 al 31 dicembre 2027
    ## TITOLO IV — FERIE, PERMESSI E FESTIVITÀ
    ### Art. 30 — Ferie
    testo dell'articolo...
"""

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
    raise NotImplementedError("pulisci")


def leggi_validita(testo: str) -> tuple[date, date]:
    """Legge le due date dalla riga "Validità: dal 1 gennaio 2025 al 31 dicembre 2027".

    Solleva ValueError se la riga non c'è.
    """
    raise NotImplementedError("leggi_validita")


def chunk_per_articolo(testo: str, ccnl: str) -> list[Chunk]:
    """Divide un CCNL già pulito in un Chunk per articolo, nell'ordine del documento."""
    raise NotImplementedError("chunk_per_articolo")
