import traccia


def accordo(numero: int, tipo: str, stipula: str | None, scadenza: str | None = None) -> dict:
    return {
        "idAccordo": numero,
        "tipologiaAccordo": tipo,
        "titolo": "",
        "dataStipula": stipula,
        "dataDecorrenza": None,
        "dataScadenzaContrattuale": scadenza,
    }


ACCORDI = [
    accordo(4, "Accordo di rinnovo", "2025-07-28", "2028-08-31"),
    accordo(3, "Testo definitivo", "2022-03-09", "2025-03-31"),
    accordo(2, "Accordo di rinnovo", "2022-03-09", "2025-03-31"),
    accordo(1, "Testo definitivo", "2018-12-13", "2021-12-31"),
]
CONTRATTO = {
    "codice": "H601",
    "sezione": "CCNL settore vigenti o ultrattivi",
    "titolo": "CCNL CED | ICT",
    "datori": "ASSOCED",
    "dipendenti": 12345,
}


def test_servono_ultimo_testo_completo_e_accordi_successivi():
    # Il rinnovo firmato lo stesso giorno (2) è già dentro il testo completo (3)
    assert [a["idAccordo"] for a in traccia.da_scaricare(ACCORDI)] == [4, 3]


def test_senza_testo_completo_servono_tutti():
    rinnovi = [accordo(2, "Accordo di rinnovo", "2024-01-01"), accordo(1, "Verbale Integrativo", None)]
    assert traccia.da_scaricare(rinnovi) == rinnovi


def test_rigenerare_conserva_le_colonne_scritte_a_mano(monkeypatch, tmp_path):
    monkeypatch.setattr(traccia, "FONTI", tmp_path)
    prima = traccia.scrivi_traccia([CONTRATTO], {"H601": ACCORDI}, "2026-11-30", "")
    assert "| 0/2 |  |  |  |" in prima

    compilata = prima.replace("| 0/2 |  |  |  |", "| 0/2 | ced | sì | controllare le paghe |")
    (tmp_path / "H601").mkdir()
    (tmp_path / "H601" / "2025-07-28-accordo-di-rinnovo-4.pdf").touch()
    dopo = traccia.scrivi_traccia([CONTRATTO], {"H601": ACCORDI}, "2026-11-30", compilata)
    assert "| 1/2 | ced | sì | controllare le paghe |" in dopo
    assert "CCNL CED / ICT" in dopo  # una barra nel titolo romperebbe la tabella


def test_conta_le_scansioni(monkeypatch, tmp_path):
    monkeypatch.setattr(traccia, "FONTI", tmp_path)
    (tmp_path / "H601").mkdir()
    for a, scansione in zip(ACCORDI[:2], [True, False], strict=True):
        (tmp_path / "H601" / f"{traccia.nome_pdf(a, scansione)}.pdf").touch()
    assert "| 2/2 (1 scansioni) |" in traccia.riga_contratto(CONTRATTO, ACCORDI, ["", "", ""], "2026-01-01")


def test_segnala_la_scadenza_passata():
    vuote = ["", "", ""]
    assert "2028-08-31 |" in traccia.riga_contratto(CONTRATTO, ACCORDI, vuote, "2026-01-01")
    assert "2028-08-31 ⚠" in traccia.riga_contratto(CONTRATTO, ACCORDI, vuote, "2029-01-01")
