from pathlib import Path

import pytest

from ccnl_assistant.pdf import Riga, leggi_pdf, pulisci_pagine, tabella_markdown, unisci_righe, unisci_tabelle_spezzate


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
