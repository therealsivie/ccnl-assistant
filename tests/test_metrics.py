from datetime import date
from pathlib import Path

import pytest

from ccnl_assistant.chunking import Chunk, chunk_per_articolo, pulisci
from ccnl_assistant.metrics import Caso, Esito, contiene_valore, leggi_casi, recall_at_k, riepilogo

RADICE = Path(__file__).parents[1]


def test_recall_at_k():
    classifiche = [["a", "b", "c"], ["x", "a", "y"], ["z", "w", "q"]]
    assert recall_at_k(classifiche, ["a", "a", "a"], 1) == pytest.approx(1 / 3)
    assert recall_at_k(classifiche, ["a", "a", "a"], 3) == pytest.approx(2 / 3)


def test_contiene_valore_cerca_parole_intere():
    assert contiene_valore("Il buono vale 8 euro.", ["8 euro"])
    assert contiene_valore("Sì, si applica.", ["sì"])
    assert contiene_valore("La maggiorazione è del 50%.", ["50%"])
    assert not contiene_valore("Il buono vale 28 euro.", ["8 euro"])
    assert not contiene_valore("Spettano 1.950 euro.", ["950"])


def test_riepilogo():
    noto = Caso("q", date(2026, 1, 1), "art-1", "", ("8 euro",))
    ignoto = Caso("q", date(2026, 1, 1), None, "", ())
    r = riepilogo(
        [
            Esito(noto, "8 euro", ("art-1",)),
            Esito(noto, "8 euro", ("art-1", "art-2")),
            Esito(noto, "non lo so", ()),
            Esito(ignoto, "non lo so", ()),
            Esito(ignoto, "12 euro", ("art-2",)),
        ]
    )
    assert r["articolo atteso citato"] == (2, 3)
    assert r["citato solo l'articolo atteso"] == (1, 3)
    assert r["valore atteso nella risposta"] == (2, 3)
    assert r["rifiuti corretti"] == (1, 2)
    assert r["rifiuti sbagliati"] == (1, 3)


def test_le_domande_sono_coerenti_con_il_contratto():
    chunk: dict[str, Chunk] = {}
    for file in (RADICE / "data").glob("*.md"):
        chunk |= {c.id: c for c in chunk_per_articolo(pulisci(file.read_text(encoding="utf-8")), "servizi-digitali")}

    casi = leggi_casi(RADICE / "eval" / "domande.jsonl")
    assert len(casi) == 30
    assert sum(c.atteso is None for c in casi) == 5
    for caso in casi:
        if caso.atteso is not None:
            atteso = chunk[caso.atteso]
            assert atteso.valido_dal <= caso.data <= atteso.valido_al, caso.domanda
            assert contiene_valore(caso.risposta, caso.valori), caso.domanda
