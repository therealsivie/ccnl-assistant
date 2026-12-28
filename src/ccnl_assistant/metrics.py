"""Domande di valutazione e metriche. Solo funzioni pure: niente database e niente LLM."""

import json
import re
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path


@dataclass(frozen=True)
class Caso:
    """Una domanda di valutazione con quello che ci aspettiamo."""

    domanda: str
    data: date  # il giorno a cui si riferisce la domanda: decide la versione del contratto
    atteso: str | None  # id del chunk con la risposta; None = la risposta non è nel testo
    risposta: str  # la risposta giusta, per chi rilegge a mano
    valori: tuple[str, ...]  # la risposta deve contenere almeno uno di questi


def leggi_casi(percorso: Path) -> list[Caso]:
    casi = []
    for riga in percorso.read_text(encoding="utf-8").splitlines():
        dati = json.loads(riga)
        casi.append(
            Caso(
                domanda=dati["domanda"],
                data=date.fromisoformat(dati["data"]),
                atteso=dati["atteso"],
                risposta=dati["risposta"],
                valori=tuple(dati["valori"]),
            )
        )
    return casi


def recall_at_k(classifiche: Sequence[Sequence[str]], attesi: Sequence[str], k: int) -> float:
    """Frazione di domande in cui il chunk atteso è tra i primi k risultati."""
    trovati = [atteso in classifica[:k] for classifica, atteso in zip(classifiche, attesi, strict=True)]
    return sum(trovati) / len(trovati)


def contiene_valore(risposta: str, valori: Sequence[str]) -> bool:
    """Vero se nella risposta compare almeno un valore, come parola intera ("8 euro" non è in "28 euro")."""
    return any(re.search(rf"(?<![\w.,]){re.escape(v)}(?!\w)", risposta, re.IGNORECASE) for v in valori)


@dataclass(frozen=True)
class Esito:
    """Che cosa ha risposto l'assistente a un caso. Nessuna citazione = "non lo so"."""

    caso: Caso
    risposta: str
    citazioni: tuple[str, ...]

    @property
    def rifiutata(self) -> bool:
        return not self.citazioni


def riepilogo(esiti: Sequence[Esito]) -> dict[str, tuple[int, int]]:
    """Per ogni metrica restituisce (quanti, su quanti): con numeri così piccoli una percentuale inganna."""
    con_risposta = [e for e in esiti if e.caso.atteso is not None]
    senza_risposta = [e for e in esiti if e.caso.atteso is None]
    return {
        "articolo atteso citato": (sum(e.caso.atteso in e.citazioni for e in con_risposta), len(con_risposta)),
        "citato solo l'articolo atteso": (
            sum(e.citazioni == (e.caso.atteso,) for e in con_risposta),
            len(con_risposta),
        ),
        "valore atteso nella risposta": (
            sum(not e.rifiutata and contiene_valore(e.risposta, e.caso.valori) for e in con_risposta),
            len(con_risposta),
        ),
        "rifiuti corretti": (sum(e.rifiutata for e in senza_risposta), len(senza_risposta)),
        "rifiuti sbagliati": (sum(e.rifiutata for e in con_risposta), len(con_risposta)),
    }
