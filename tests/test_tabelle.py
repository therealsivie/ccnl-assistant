from datetime import date

from tabelle import Tabella, controlla, leggi_aumenti, leggi_commercio

LIVELLI = ["QUADRI 100,00 10,00 20,00 130,00"] + [
    f"{n} 100,00 20,00 120,00" for n in ["I", "II", "III", "IV", "V", "VI"]
]
LIVELLI += ["VII 100,00 5,00 20,00 125,00", "OPERATORI DI VENDITA"]
LIVELLI += ["I categoria 100,00 20,00 120,00", "II categoria 100,00 20,00 120,00 120,01"]
PAGINA = "Tab. L\nMINIMI CONTRATTUALI DA NOVEMBRE 2026\nQUALIFICATI altri el.\n" + "\n".join(LIVELLI) + "\n486"
CONTRATTO = """### Art. 217 — Aumenti retributivi mensili

| Livello | 1.11.2026 | Totale |
| --- | --- | --- |
| Quadro | € 60,76 | € 60,76 |
| Operatori di vendita |  |  |
| I categoria | 15 | 15 |
"""


def test_leggi_commercio():
    (t,) = leggi_commercio(PAGINA)
    assert (t.lettera, t.dal, len(t.righe)) == ("L", date(2026, 11, 1), 10)
    assert t.righe[0] == ["100,00", "10,00", "20,00", "130,00", ""]
    assert t.righe[1] == ["100,00", "", "20,00", "120,00", ""]  # la colonna vuota non sposta le altre
    assert t.righe[9][4] == "120,01"


def test_leggi_aumenti():
    assert leggi_aumenti(CONTRATTO) == {date(2026, 11, 1): [60.76, 15.0]}


def test_controlla_segnala_somme_e_aumenti_che_non_tornano():
    prima = Tabella("A", date(2026, 1, 1), [["100,00", "", "20,00", "120,00", ""]])
    giusta = Tabella("B", date(2026, 11, 1), [["110,00", "", "20,00", "130,00", ""]])
    sbagliata = Tabella("B", date(2026, 11, 1), [["111,00", "", "20,00", "130,00", ""]])
    aumenti = {date(2026, 11, 1): [10.0]}
    assert controlla([prima, giusta], aumenti) == []
    assert len(controlla([prima, sbagliata], aumenti)) == 2
