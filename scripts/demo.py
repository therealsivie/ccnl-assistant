"""Prepara i dati della demo statica: python scripts/demo.py

La cartella demo/ gira senza server: mostra le risposte già date dall'assistente sul contratto inventato.
Qui non si chiama mai l'LLM: le risposte vengono dalla memoria della valutazione, e se ne manca una ci si ferma.
"""

import json
from collections.abc import Sequence
from datetime import date
from pathlib import Path

from pydantic import BaseModel

from ccnl_assistant.assistant import Risposta, rispondi
from ccnl_assistant.chunking import Chunk
from ccnl_assistant.config import Impostazioni
from ccnl_assistant.db import connetti
from ccnl_assistant.embeddings import EmbedderE5
from ccnl_assistant.evaluation import DOMANDE, MEMORIA
from ccnl_assistant.load import leggi_cartella
from ccnl_assistant.memoria import LLMConMemoria
from ccnl_assistant.metrics import Caso, leggi_casi
from ccnl_assistant.retrieval import ricomponi

CONTRATTO = Path("data")  # solo quello inventato: i testi reali non si ripubblicano
CCNL = "servizi-digitali"
SERIE = ["calcoli", "parlato", "verifica"]
USCITA = Path("demo/dati.js")

# La stessa cosa chiesta in momenti diversi: la demo permette di passare dall'una all'altra
CONFRONTI = [
    [
        ("Il ticket mi spettava anche nei giorni in cui lavoravo da casa?", "2023-06-15"),
        ("Il ticket mi spetta anche nei giorni in cui lavoro da casa?", "2026-06-15"),
    ],
    [
        ("Quanto prendeva al mese un B3?", "2023-06-15"),
        ("Quanto prende al minimo un B3?", "2025-12-31"),
        ("Quanto prende al minimo un B3?", "2026-01-01"),
    ],
    [
        ("Che maggiorazione avevano le prime ore di straordinario?", "2023-06-15"),
        ("Se resto fino a tardi in ufficio mi pagano di più anche le prime ore?", "2026-06-15"),
    ],
]

# Le prime della lista dopo i confronti: un calcolo, una regola con un'eccezione e un "non lo so" per versione
IN_EVIDENZA = [
    "Assunto il 20 gennaio 2026, lavoro cinque giorni a settimana: quante ferie avrò maturato al 31 maggio 2026?",
    "Quanti giorni di malattia mi pagano?",
    "Sono un A2 e mi dimetto: quanti giorni di preavviso?",
    "C'era il diritto a non rispondere al telefono la sera?",
    "Sono un A1 e mi dimetto: quanti giorni di preavviso?",
]


class SoloMemoria:
    """Al posto dell'LLM: se una risposta non è in memoria si ferma, invece di pagarla."""

    def genera[T: BaseModel](self, sistema: str, messaggio: str, forma: type[T]) -> T:
        raise SystemExit("Una risposta non è in memoria: lancia prima la valutazione delle risposte.")


def componi(chunk: Sequence[Chunk], coppie: Sequence[tuple[Caso, Risposta]]) -> dict[str, object]:
    """Articoli, versioni e risposte in una forma sola, senza ripetere i testi degli articoli."""
    periodi = sorted({(c.valido_dal, c.valido_al) for c in chunk})
    articoli = [
        a for p in periodi for v in [[c for c in chunk if (c.valido_dal, c.valido_al) == p]] for a in ricomponi(v, v)
    ]
    posizioni = {(c.domanda, str(c.data)): i for i, (c, _) in enumerate(coppie)}
    confronti = [[posizioni[voce] for voce in gruppo] for gruppo in CONFRONTI if all(v in posizioni for v in gruppo)]
    conosciuti = {a.id for a in articoli}
    citati = {f.articolo.id for _, r in coppie for f in r.fonti}
    if citati - conosciuti:
        raise ValueError(f"articoli citati ma assenti: {citati - conosciuti}")
    return {
        "preparata": str(date.today()),
        "versioni": [{"dal": str(dal), "al": str(al)} for dal, al in periodi],
        "articoli": {
            a.id: {
                "nome": f"Art. {a.articolo}" if not a.e_tabella else a.articolo,
                "rubrica": a.rubrica,
                "testo": a.testo,
                "indice": a.testo_da_indicizzare(),
                "dal": str(a.valido_dal),
                "al": str(a.valido_al),
            }
            for a in articoli
        },
        "domande": [
            {
                "domanda": c.domanda,
                "data": str(c.data),
                "risposta": r.testo,
                "calcolata": r.calcolata,
                "fonti": [{"id": f.articolo.id, "passaggi": list(f.passaggi)} for f in r.fonti],
            }
            for c, r in coppie
        ],
        "confronti": confronti,
    }


def main() -> None:
    i, embedder = Impostazioni(), EmbedderE5()
    modello = f"{i.llm_provider} {i.llm_base_url} {i.llm_modello} {i.llm_impegno}"
    coppie: list[tuple[Caso, Risposta]] = []
    with connetti(i.database_url) as conn:
        for serie in SERIE:
            llm = LLMConMemoria(SoloMemoria(), modello, MEMORIA)
            for caso in leggi_casi(DOMANDE / f"domande-{serie}.jsonl"):
                coppie.append((caso, rispondi(conn, embedder, llm, caso.domanda, CCNL, caso.data)))
    coppie.sort(key=lambda c: IN_EVIDENZA.index(c[0].domanda) if c[0].domanda in IN_EVIDENZA else len(IN_EVIDENZA))
    dati = json.dumps(componi(leggi_cartella(CONTRATTO), coppie), ensure_ascii=False, indent=1)
    # Un file .js e non .json: così la pagina si apre anche con un doppio clic, senza server
    USCITA.write_text(f"window.DATI = {dati};\n", encoding="utf-8", newline="\n")
    print(f"{USCITA}: {len(coppie)} risposte, {USCITA.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
