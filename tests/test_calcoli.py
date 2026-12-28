from datetime import date

import pytest

from ccnl_assistant.calcoli import (
    Decorrenza,
    FerieMaturate,
    FrazioneMese,
    ImportoNelTempo,
    PreavvisoRidotto,
    Soglia,
    compare,
    esegui,
    in_lettere,
    mesi_maturati,
)

PIU_DI_15 = Soglia(giorni=15, compresa=False)
ALMENO_15 = Soglia(giorni=15, compresa=True)
OGGI = date(2026, 6, 15)


@pytest.mark.parametrize(
    ("evento", "giorno", "soglia", "inizio", "giorni"),
    [
        ("assunzione", date(2026, 4, 15), PIU_DI_15, "Sì", 16),
        ("assunzione", date(2026, 4, 16), PIU_DI_15, "No", 15),
        ("assunzione", date(2026, 4, 16), ALMENO_15, "Sì", 15),  # stesso caso, contratto diverso
        ("assunzione", date(2026, 2, 14), PIU_DI_15, "No", 15),
        ("assunzione", date(2028, 2, 14), PIU_DI_15, "Sì", 16),  # anno bisestile
        ("cessazione", date(2026, 1, 16), PIU_DI_15, "Sì", 16),
        ("cessazione", date(2026, 4, 14), PIU_DI_15, "No", 14),
    ],
)
def test_frazione_mese(evento, giorno, soglia, inizio, giorni):
    testo = esegui(FrazioneMese(tipo="frazione_mese", evento=evento, data=giorno, soglia=soglia), OGGI)
    assert testo is not None
    assert testo.startswith(inizio)
    assert f"sono {giorni} giorni" in testo


def test_mesi_maturati():
    assert mesi_maturati(date(2026, 1, 1), date(2026, 12, 31), PIU_DI_15) == 12
    assert mesi_maturati(date(2026, 1, 20), date(2026, 5, 31), PIU_DI_15) == 4
    assert mesi_maturati(date(2025, 11, 1), date(2026, 2, 10), PIU_DI_15) == 3  # a cavallo d'anno
    assert mesi_maturati(date(2026, 3, 10), date(2026, 3, 20), PIU_DI_15) == 0  # 11 giorni nello stesso mese


def test_ferie_maturate():
    c = FerieMaturate(
        tipo="ferie_maturate", dal=date(2026, 3, 1), al=date(2026, 6, 30), giorni_annui=22, soglia=PIU_DI_15
    )
    assert "7,33 giorni" in (esegui(c, OGGI) or "")
    assert esegui(c.model_copy(update={"al": date(2025, 1, 1)}), OGGI) is None


def test_importo_nel_tempo():
    importi = [("2025-09-01", "1.732,26 euro"), ("2026-06-01", "1.774,51 euro"), ("2027-03-01", "1.816,76 euro")]
    c = ImportoNelTempo(
        tipo="importo_nel_tempo",
        voce="Paga base",
        decorrenze=[Decorrenza(dal=date.fromisoformat(d), importo=i) for d, i in importi],
    )
    assert "1.774,51" in (esegui(c, date(2026, 6, 1)) or "")
    assert "1.732,26" in (esegui(c, date(2026, 5, 31)) or "")
    assert esegui(c, date(2025, 8, 31)) is None  # nessun importo ancora in vigore


def test_preavviso_ridotto():
    assert "7,5 giorni" in (esegui(PreavvisoRidotto(tipo="preavviso_ridotto", giorni_interi=15, regola=""), OGGI) or "")


def test_in_lettere():
    casi = {15: "quindici", 21: "ventuno", 26: "ventisei", 28: "ventotto", 90: "novanta", 120: "centoventi"}
    assert {n: in_lettere(n) for n in casi} == casi


def test_compare():
    assert compare("26", "nella misura di ventisei giorni")
    assert compare("1.950 euro", "| C2 | 1.950 euro |")
    assert not compare("15", "entro 150 giorni")
