from datetime import date

import pytest

from ccnl_assistant.calcoli import (
    Decorrenza,
    FerieMaturate,
    FrazioneMese,
    ImportoNelTempo,
    PreavvisoRidotto,
    Soglia,
    casi_previsti,
    compare,
    dimezza,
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


@pytest.mark.parametrize(
    ("regola", "casi"),
    [
        ("In caso di dimissioni i termini sono ridotti della metà", {"dimissioni"}),
        ("Per il lavoratore dimissionario il preavviso è ridotto al 50%", {"dimissioni"}),
        ("Il preavviso è dimezzato in caso di recesso da parte del lavoratore", {"dimissioni"}),
        ("In caso di recesso dell'azienda i termini sono ridotti del 50 per cento", {"licenziamento"}),
        ("In caso di licenziamento o dimissioni i termini sono ridotti della metà", {"licenziamento", "dimissioni"}),
        ("I termini sono ridotti della metà", set()),
    ],
)
def test_la_riduzione_si_riconosce_con_parole_diverse(regola, casi):
    assert dimezza(regola)
    assert casi_previsti(regola) == casi


def test_una_frase_senza_riduzione():
    assert not dimezza("In caso di dimissioni il preavviso è di 150 giorni")


def test_preavviso_ridotto():
    regola = "In caso di dimissioni i termini sono ridotti della metà"
    calcolo = PreavvisoRidotto(tipo="preavviso_ridotto", caso="dimissioni", giorni_interi=15, regola=regola)
    assert "7,5 giorni" in (esegui(calcolo, OGGI) or "")


def test_in_lettere():
    casi = {15: "quindici", 21: "ventuno", 26: "ventisei", 28: "ventotto", 90: "novanta", 120: "centoventi"}
    assert {n: in_lettere(n) for n in casi} == casi


def test_compare():
    assert compare("26", "nella misura di ventisei giorni")
    assert compare("1.950 euro", "| C2 | 1.950 euro |")
    assert not compare("15", "entro 150 giorni")


def test_la_valuta_non_conta_ma_il_numero_si():
    riga = "| V | € 1.649,30 | € 1.689,53 |"
    assert compare("1.649,30 euro", riga)
    assert compare("€ 1.689,53", riga)
    assert not compare("1.649,31 euro", riga)
    assert not compare("649,30 euro", "| V | 11.649,30 |")
    assert not compare("euro", riga)


def test_il_punto_delle_migliaia_non_conta():
    assert compare("1.292,46 euro", "| IV | 1292,46 |")
    assert compare("1292,46", "| IV | 1.292,46 |")
    assert not compare("292,46", "| IV | 1.292,46 |")
    assert not compare("1.292", "| IV | 1.292,46 |")
