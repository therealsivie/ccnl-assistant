from pathlib import Path

import pytest

from ccnl_assistant.pdf import (
    Riga,
    compatta_colonne,
    leggi_pdf,
    pulisci_pagine,
    ricuci_parole,
    tabella_markdown,
    unisci_righe,
    unisci_tabelle_spezzate,
)


def scrivi_pdf(file: Path, contenuti: list[str]) -> Path:
    """Un PDF minimo, una pagina per ogni contenuto scritto con gli operatori del formato."""
    figli = " ".join(f"{4 + 2 * i} 0 R" for i in range(len(contenuti)))
    oggetti = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        f"<< /Type /Pages /Kids [{figli}] /Count {len(contenuti)} >>",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    for i, contenuto in enumerate(contenuti):
        oggetti += [
            "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 600 800] "
            f"/Resources << /Font << /F1 3 0 R >> >> /Contents {5 + 2 * i} 0 R >>",
            f"<< /Length {len(contenuto)} >>\nstream\n{contenuto}\nendstream",
        ]
    testo, posizioni = "%PDF-1.4\n", []
    for n, oggetto in enumerate(oggetti, start=1):
        posizioni.append(len(testo))
        testo += f"{n} 0 obj\n{oggetto}\nendobj\n"
    inizio = len(testo)
    testo += f"xref\n0 {len(oggetti) + 1}\n0000000000 65535 f \n" + "".join(f"{p:010} 00000 n \n" for p in posizioni)
    testo += f"trailer << /Size {len(oggetti) + 1} /Root 1 0 R >>\nstartxref\n{inizio}\n%%EOF\n"
    file.write_text(testo, encoding="latin-1", newline="\n")
    return file


def scritta(testo: str, x: int, y: int) -> str:
    return f"BT /F1 11 Tf {x} {y} Td ({testo}) Tj ET"


def linea(x0: int, y0: int, x1: int, y1: int) -> str:
    return f"{x0} {y0} m {x1} {y1} l S"


FRASE = "Il lavoratore ha diritto a un periodo di riposo secondo le regole qui indicate"


def test_segue_la_pagina_e_non_l_ordine_interno_del_pdf(tmp_path):
    tabella = [
        scritta(t, x, y) for t, x, y in [("Base", 60, 605), ("Limite", 210, 605), ("0 - 4", 60, 585), ("3", 210, 585)]
    ]
    bordi = [linea(50, y, 350, y) for y in (620, 600, 580)] + [linea(x, 580, x, 620) for x in (50, 200, 350)]
    testo = [scritta(FRASE, 50, 700), scritta("nelle misure seguenti:", 50, 680), scritta(FRASE, 50, 540)]
    righe = leggi_pdf(scrivi_pdf(tmp_path / "a.pdf", ["\n".join([*tabella, *bordi, *testo])]))  # la tabella è la prima
    assert [r.testo for r in righe] == [FRASE, "nelle misure seguenti:", "Base Limite 0 - 4 3", FRASE]
    assert righe[2].tabella == (("Base", "Limite"), ("0 - 4", "3"))


def test_le_sottolineature_non_fanno_perdere_testo(tmp_path):
    righe_testo = [scritta(FRASE, 50, y) for y in (700, 685, 670)]
    segni = [linea(50, y, 200, y) for y in (697, 682, 667)] + [linea(x, 667, x, 697) for x in (50, 120, 200)]
    righe = leggi_pdf(scrivi_pdf(tmp_path / "a.pdf", ["\n".join([*righe_testo, *segni])]))
    assert [r.testo for r in righe] == [FRASE] * 3


def test_due_colonne(tmp_path):
    contenuto = [scritta(f"sinistra numero {n}", 50, 750 - 15 * n) for n in range(25)]
    contenuto += [scritta(f"destra numero {n}", 330, 750 - 15 * n) for n in range(25)]
    testi = [r.testo for r in leggi_pdf(scrivi_pdf(tmp_path / "a.pdf", ["\n".join(contenuto)]))]
    assert testi == [f"sinistra numero {n}" for n in range(25)] + [f"destra numero {n}" for n in range(25)]


def test_toglie_i_rimandi_alle_note(tmp_path):
    def piccolo(testo: str, x: float, y: float) -> str:
        return f"BT /F1 6 Tf {x} {y} Td ({testo}) Tj ET"

    # In Helvetica a 11 punti "scade nel 2019" finisce a 124,6, "superficie in m" a 120,9
    contenuto = [scritta(FRASE, 50, 740), scritta(FRASE, 50, 720), scritta(FRASE, 50, 700)]
    contenuto += [scritta("scade nel 2019", 50, 680), piccolo("23", 124.6, 685)]
    contenuto += [scritta("superficie in m", 50, 660), piccolo("2", 120.9, 665)]
    righe = leggi_pdf(scrivi_pdf(tmp_path / "a.pdf", ["\n".join(contenuto)]))
    assert [r.testo for r in righe[3:]] == ["scade nel 2019", "superficie in m2"]


def test_una_scansione_si_ferma(tmp_path):
    with pytest.raises(ValueError, match="scansione"):
        leggi_pdf(scrivi_pdf(tmp_path / "a.pdf", [""]))


def test_toglie_intestazioni_e_numeri_di_pagina_ma_non_i_valori():
    pagine = [["CCNL di prova", *(f"{x} {'x' * n}" for x in "abcdef"), "7", str(n + 2)] for n in range(1, 7)]
    righe = pulisci_pagine(pagine)
    assert [r.testo for r in righe if r.pagina == 3] == [*(f"{x} xxx" for x in "abcdef"), "7"]


def test_toglie_l_indice():
    assert pulisci_pagine([["Art. 1 (Ferie) .......... 17", "Art. 1 (Ferie)"]]) == [Riga("Art. 1 (Ferie)", 1)]


def test_una_tabella_su_due_pagine_torna_una_sola():
    prima, dopo = (("Livello", "Paga"), ("1", "10")), (("Livello", "Paga"), ("2", "9"))
    (unita,) = unisci_tabelle_spezzate([Riga("", 1, prima), Riga("", 2, dopo)])
    assert unita.tabella == (("Livello", "Paga"), ("1", "10"), ("2", "9"))
    assert tabella_markdown(prima) == "| Livello | Paga |\n| --- | --- |\n| 1 | 10 |"


def test_unisci_righe():
    righe = ["Una riga lunga che continua", "sotto.", "- primo punto", "- secondo punto"]
    assert unisci_righe(righe, 25) == "Una riga lunga che continua sotto.\n- primo punto\n- secondo punto"


def test_toglie_le_intestazioni_che_cambiano_con_il_capitolo():
    corpo = ["frase che continua da pagina a pagina", "altra frase", "terza", "quarta", "quinta", "sesta", "settima"]
    pagine = [[f"testo della pagina {'i' * (n + 1)}", *corpo[n % 3 :]] for n in range(20)]
    for n in (4, 6, 8):  # solo sulle pagine dispari
        pagine[n].insert(0, "Sezione quarta - Rapporto di lavoro")
    pagine[15].insert(0, "Dichiarazione a verbale")
    testi = [r.testo for r in pulisci_pagine(pagine)]
    assert "Sezione quarta - Rapporto di lavoro" not in testi
    assert "Dichiarazione a verbale" in testi
    assert all(f"testo della pagina {'i' * (n + 1)}" in testi for n in range(20))


@pytest.mark.parametrize(
    ("prima", "dopo", "attese"),
    [
        ("I giorni indi-", "cati nel comma", ["I giorni indicati", "nel comma"]),
        ("durata del con-", "tratto.", ["durata del contratto."]),
        ("corsi tecnico-", "pratici di base", ["corsi tecnico-pratici", "di base"]),
        ("IMPRE-", "SE DEL SETTORE", ["IMPRESE", "DEL SETTORE"]),
        ("firmato da Cgil-", "Cisl e altri", ["firmato da Cgil-", "Cisl e altri"]),
        ("vedi pag. 12-", "13 del testo", ["vedi pag. 12-", "13 del testo"]),
    ],
)
def test_ricuce_le_parole_spezzate(prima, dopo, attese):
    righe = [Riga("Alle imprese i corsi tecnico-pratici", 1), Riga(prima, 1), Riga(dopo, 2)]
    assert [r.testo for r in ricuci_parole(righe)[1:]] == attese


def test_ricuce_anche_nelle_celle():
    celle = (("tra- smissione dei dati", "corsi pre- e post-lavoro"), ("Ricerca- Sviluppo", "9"))
    (riga,) = ricuci_parole([Riga("", 1, celle)])
    assert riga.tabella == (("trasmissione dei dati", "corsi pre- e post-lavoro"), ("Ricerca- Sviluppo", "9"))
    assert riga.testo.startswith("trasmissione dei dati")


def test_compatta_le_colonne_sfasate():
    sfasata = (("", "Liv.", "2024", "", "2025"), ("Quadro", "", "", "52", "60"), ("", "I", "", "46", "54"))
    assert compatta_colonne(sfasata) == (("Liv.", "2024", "2025"), ("Quadro", "52", "60"), ("I", "46", "54"))
    crocette = (("", "Sì", "No"), ("Ferie", "X", ""), ("Permessi", "", "X"))  # qui la posizione conta
    assert compatta_colonne(crocette) == crocette
