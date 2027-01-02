"""Domande di valutazione e metriche. Solo funzioni pure: niente database e niente LLM."""

import json
import re
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path


def id_articolo(id_: str) -> str:
    """Toglie il numero della parte: le citazioni si valutano sull'articolo."""
    return id_.split("#")[0]


@dataclass(frozen=True)
class Caso:
    """Una domanda di valutazione con quello che ci aspettiamo."""

    domanda: str
    data: date  # il giorno a cui si riferisce la domanda: decide la versione del contratto
    atteso: str | None  # id del chunk con la risposta; None = la risposta non è nel testo
    risposta: str  # la risposta giusta, per chi rilegge a mano
    valori: tuple[str, ...]  # la risposta deve contenere almeno uno di questi
    # Il resto della regola, se tacerlo inganna: almeno uno per ogni gruppo. Vuoto = non si misura
    anche: tuple[tuple[str, ...], ...] = ()
    precedenti: tuple[tuple[str, str], ...] = ()  # domande e risposte già fatte nella stessa chat
    # Solo nella chat che capisce il contratto: quale deve scegliere ("incerto" e "assente" compresi) e quello di prima
    contratto: str | None = None
    attuale: str | None = None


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
                anche=tuple(tuple(gruppo) for gruppo in dati.get("anche", [])),
                precedenti=tuple((d, r) for d, r in dati.get("precedenti", [])),
                contratto=dati.get("contratto"),
                attuale=dati.get("attuale"),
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


def comincia_al_contrario(risposta: str, attesa: str) -> bool:
    """Vero se una comincia con "sì" e l'altra con "no": il valore può esserci, ma la risposta è sbagliata."""

    def prima_parola(testo: str) -> str:
        parole = re.findall(r"\w+", testo.lower())
        return parole[0] if parole else ""

    return {prima_parola(risposta), prima_parola(attesa)} == {"sì", "no"}


def importi(testo: str) -> list[float]:
    """Gli importi in euro, nell'ordine in cui compaiono. Senza la parola "euro" servono i centesimi: "1.774,51"."""
    numero = r"(?<![\w.,])(\d+(?:\.\d{3})*(?:,\d+)?)"
    trovati = re.finditer(rf"€\s*{numero}|{numero}\s*(?:euro\b|€)|{numero}(?<=,\d\d)(?!\s*%)", testo, re.IGNORECASE)
    return [float((t[1] or t[2] or t[3]).replace(".", "").replace(",", ".")) for t in trovati]


@dataclass(frozen=True)
class Esito:
    """Che cosa ha risposto l'assistente a un caso. Nessuna citazione = "non lo so"."""

    caso: Caso
    risposta: str
    citazioni: tuple[str, ...]

    @property
    def rifiutata(self) -> bool:
        return not self.citazioni

    @property
    def corretta(self) -> bool:
        return (
            not self.rifiutata
            and contiene_valore(self.risposta, self.caso.valori)
            and not comincia_al_contrario(self.risposta, self.caso.risposta)
        )

    @property
    def completa(self) -> bool:
        return self.corretta and all(contiene_valore(self.risposta, gruppo) for gruppo in self.caso.anche)

    @property
    def da_rileggere(self) -> bool:
        """Vero se l'importo giusto c'è ma non è il primo: può essere solo nominato, e la risposta darne un altro.

        Vale solo per gli euro: con giorni e ore il primo numero è spesso innocuo ("su cinque giorni, 22 di ferie").
        """
        giusti = importi(" ; ".join(self.caso.valori))
        passaggi = importi(self.caso.risposta)  # "tre scatti da 25 euro, cioè 75"
        detti = [i for i in importi(self.risposta) if i not in importi(self.caso.domanda)]
        return self.corretta and bool(giusti) and bool(detti) and detti[0] not in giusti + passaggi


def riepilogo(esiti: Sequence[Esito]) -> dict[str, tuple[int, int]]:
    """Per ogni metrica restituisce (quanti, su quanti): con numeri così piccoli una percentuale inganna."""
    con_risposta = [e for e in esiti if e.caso.atteso is not None]
    senza_risposta = [e for e in esiti if e.caso.atteso is None]
    da_completare = [e for e in esiti if e.caso.anche]
    con_importo = [e for e in con_risposta if importi(" ; ".join(e.caso.valori))]
    rilettura = {
        "da rileggere: apre con un altro importo": (sum(e.da_rileggere for e in con_importo), len(con_importo))
    }
    completezza = {"risposta completa": (sum(e.completa for e in da_completare), len(da_completare))}
    return {
        "articolo atteso citato": (sum(e.caso.atteso in e.citazioni for e in con_risposta), len(con_risposta)),
        "citato solo l'articolo atteso": (
            sum(e.citazioni == (e.caso.atteso,) for e in con_risposta),
            len(con_risposta),
        ),
        "risposta corretta": (sum(e.corretta for e in con_risposta), len(con_risposta)),
        **(rilettura if con_importo else {}),
        **(completezza if da_completare else {}),
        "rifiuti corretti": (sum(e.rifiutata for e in senza_risposta), len(senza_risposta)),
        "rifiuti sbagliati": (sum(e.rifiutata for e in con_risposta), len(con_risposta)),
    }
