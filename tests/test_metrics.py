from datetime import date
from pathlib import Path

import pytest

from ccnl_assistant.chunking import Chunk, chunk_per_articolo, pulisci
from ccnl_assistant.metrics import (
    Caso,
    Esito,
    comincia_al_contrario,
    contiene_valore,
    importi,
    leggi_casi,
    recall_at_k,
    riepilogo,
)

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


def test_comincia_al_contrario():
    assert comincia_al_contrario("Sì, conta. Anzi no: servono 15 giorni.", "No: servono 15 giorni.")
    assert not comincia_al_contrario("No, servono 15 giorni.", "No: servono 15 giorni.")
    assert not comincia_al_contrario("Servono 15 giorni.", "No: servono 15 giorni.")
    assert not comincia_al_contrario("Non lo so", "No")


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
    assert r["risposta corretta"] == (2, 3)
    assert r["rifiuti corretti"] == (1, 2)
    assert r["rifiuti sbagliati"] == (1, 3)


def test_una_risposta_corretta_puo_essere_incompleta():
    caso = Caso("q", date(2026, 1, 1), "art-1", "", ("7,45",), anche=(("0,84", "ottantaquattro"),))
    esiti = [Esito(caso, t, ("art-1",)) for t in ("7,45 euro", "7,45 euro più 0,84", "8 euro più 0,84")]
    assert riepilogo(esiti)["risposta corretta"] == (2, 3)
    assert riepilogo(esiti)["risposta completa"] == (1, 3)


def test_importi():
    assert importi("€ 1.816,30 dal 01/09/2024, poi 8 euro e 1.774,51") == [1816.30, 8, 1774.51]
    assert importi("15 giorni, il 7,50% e l'art. 172") == []


@pytest.mark.parametrize(
    ("risposta", "atteso"),
    [
        ("La paga è di € 1.816,30 dal 01/09/2024; quella in vigore è € 1.794,68.", True),  # l'errore vero
        ("La paga è di € 1.794,68; dal 01/09/2024 sarà di € 1.816,30.", False),
        ("Oltre ai 1.500 euro che prendi oggi, il minimo è 1.794,68 euro.", False),  # importo della domanda
        ("La paga è di € 1.816,30.", False),  # è già sbagliata: non serve rileggerla
    ],
)
def test_da_rileggere_se_apre_con_un_altro_importo(risposta, atteso):
    caso = Caso("Prendo 1.500 euro: è giusto?", date(2024, 6, 15), "art-1", "", ("1.794,68",))
    esito = Esito(caso, risposta, ("art-1",))
    assert esito.da_rileggere == atteso
    assert riepilogo([esito])["da rileggere: apre con un altro importo"] == (int(atteso), 1)


def test_i_passaggi_della_risposta_attesa_non_sono_un_altro_importo():
    caso = Caso("q", date(2026, 1, 1), "art-1", "75 euro: tre scatti da 25 euro.", ("75 euro",))
    assert not Esito(caso, "Tre scatti da 25 euro, cioè 75 euro.", ("art-1",)).da_rileggere


def test_con_i_giorni_il_primo_numero_non_conta():
    caso = Caso("q", date(2026, 1, 1), "art-1", "", ("22 giorni",))
    assert not Esito(caso, "Su cinque giorni, anzi 5 giorni, le ferie sono 22 giorni.", ("art-1",)).da_rileggere
    assert "da rileggere: apre con un altro importo" not in riepilogo([Esito(caso, "22 giorni", ("art-1",))])


@pytest.mark.parametrize(
    ("file", "totale", "senza_risposta"),
    [("domande", 30, 5), ("domande-verifica", 20, 4), ("domande-calcoli", 14, 1), ("domande-parlato", 20, 4)],
)
def test_le_domande_sono_coerenti_con_il_contratto(file, totale, senza_risposta):
    chunk: dict[str, Chunk] = {}
    for ccnl in (RADICE / "data").glob("*.md"):
        chunk |= {c.id: c for c in chunk_per_articolo(pulisci(ccnl.read_text(encoding="utf-8")), "servizi-digitali")}

    casi = leggi_casi(RADICE / "eval" / f"{file}.jsonl")
    assert len(casi) == totale
    assert sum(c.atteso is None for c in casi) == senza_risposta
    for caso in casi:
        if caso.atteso is not None:
            atteso = chunk[caso.atteso]
            assert atteso.valido_dal <= caso.data <= atteso.valido_al, caso.domanda
            assert contiene_valore(caso.risposta, caso.valori), caso.domanda
