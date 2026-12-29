from argparse import Namespace
from dataclasses import replace
from datetime import date
from typing import Any, ClassVar

import pytest
from test_pdf import scritta, scrivi_pdf

from ccnl_assistant.ingestion import (
    Articolo,
    Intestazione,
    StrutturaLLM,
    TabellaLLM,
    ValiditaLLM,
    applica_rinnovo,
    componi_tabella,
    controlla,
    esegui,
    estrai_articoli,
    normalizza_numero,
    scegli_articoli,
    scegli_sequenza,
    separa_intestazione,
    trova_struttura,
    trova_validita,
)
from ccnl_assistant.load import leggi_cartella
from ccnl_assistant.pdf import Riga


class LLMFinto:
    """Risponde secondo la forma richiesta."""

    def __init__(self, *risposte: Any):
        self._risposte = {type(r).__name__: r for r in risposte}

    def genera(self, sistema: str, messaggio: str, forma: type) -> Any:
        return self._risposte[forma.__name__]


def voce(riga: int, tipo: str, numero: str = "", rubrica: str = "", stato: str = "testo_completo") -> Intestazione:
    return Intestazione.model_validate(
        {"riga": riga, "ultima_riga": riga, "tipo": tipo, "numero": numero, "rubrica": rubrica, "stato": stato}
    )


def converti(testo: list[str], intestazioni: list[Intestazione]):
    righe = [Riga(t, 1) for t in testo]
    tagli, dubbi = scegli_articoli(righe, intestazioni)
    documento = estrai_articoli(righe, tagli, {})
    return documento.articoli, dubbi + documento.dubbi


@pytest.mark.parametrize(("scritto", "atteso"), [("30", "30"), ("37 bis", "37bis"), ("54-TER", "54ter"), ("X", "")])
def test_normalizza_numero(scritto, atteso):
    assert normalizza_numero(scritto) == atteso


def test_la_sequenza_esclude_indice_rinvii_e_allegati():
    indice = [("1", 5), ("2", 5), ("2bis", 5), ("3", 5)]
    contratto = [("1", 900), ("2", 900), ("2120", 50), ("2bis", 900), ("3", 900)]
    allegato = [("1", 900), ("2", 900)]
    assert scegli_sequenza([*indice, *contratto, *allegato]) == [4, 5, 7, 8]


def test_i_suffissi_latini_restano_in_ordine():
    # In ordine alfabetico "duodecim" verrebbe prima di "undecim" e l'articolo andrebbe perso
    numeri = ["11", "11bis", "11novies", "11decem", "11undecim", "11duodecim", "12"]
    assert scegli_sequenza([(n, 900) for n in numeri]) == list(range(len(numeri)))


@pytest.mark.parametrize(
    ("riga", "rubrica", "attese"),
    [
        ("Art. 30 (Ferie)", "Ferie", ("Ferie", "")),
        ("Art 24 (Durata dell'apprendistato)", "Durata dell'apprendistato", ("Durata dell'apprendistato", "")),
        ("Art. 54-bis (Periodo di prova) – Articolo Nuovo", "Periodo di prova", ("Periodo di prova", "")),
        ("Articolo 5 - Ferie. Il lavoratore riposa.", "FERIE", ("Ferie", "Il lavoratore riposa.")),
        ("Articolo 11-duodecim - Indennità", "Indennità", ("Indennità", "")),
        ("Art. 41 - Fine rapporto (T.F.R.)", "Fine rapporto (T.F.R.)", ("Fine rapporto (T.F.R.)", "")),
        ("Art. 7 (Nuovo orario)", "Nuovo orario", ("Nuovo orario", "")),
        ("Art. 30 (Ferie)", "Permessi", None),  # inventata dall'LLM
    ],
)
def test_separa_intestazione(riga, rubrica, attese):
    assert separa_intestazione(riga, rubrica) == attese


def test_il_testo_viene_dal_pdf():
    testo = [
        "TITOLO I",
        "REGOLE GENERALI",
        "Art. 1 (Ferie)",
        "Spettano 26 giorni.",
        "TITOLO II — PAGA",
        "Art. 2 (Paga)",
        "9 euro.",
    ]
    voci = [voce(0, "titolo"), voce(2, "articolo", "1", "Ferie"), voce(4, "titolo"), voce(5, "articolo", "2", "Paga")]
    articoli, dubbi = converti(testo, voci)
    assert [(a.titolo, a.numero, a.rubrica, a.testo) for a in articoli] == [
        ("TITOLO I — REGOLE GENERALI", "1", "Ferie", "Spettano 26 giorni."),
        ("TITOLO II — PAGA", "2", "Paga", "9 euro."),
    ]
    assert dubbi == []


def test_un_articolo_saltato_dall_llm_viene_richiesto():
    righe = [Riga(t, 1) for t in ["Art. 1 (Ferie)", "26 giorni.", "art. 9 del codice.", "Art. 2 – Paga", "9 euro."]]
    prima, seconda = voce(0, "articolo", "1", "Ferie"), voce(3, "articolo", "2", "Paga")

    class Distratto:
        messaggi: ClassVar[list[str]] = []

        def genera(self, sistema: str, messaggio: str, forma: type) -> Any:
            self.messaggi.append(messaggio)
            return StrutturaLLM(intestazioni=[prima] if len(self.messaggi) == 1 else [prima, seconda], tabelle=[])

    struttura = trova_struttura(righe, Distratto())
    assert [i.numero for i in struttura.intestazioni] == ["1", "2"]
    assert "saltate: 3." in Distratto.messaggi[1]
    # Se manca anche la seconda volta, almeno lo dice
    _, dubbi = scegli_articoli(righe, [prima])
    assert "sembra un articolo" in dubbi[0]


def test_un_sottotitolo_scambiato_per_titolo_non_taglia_l_articolo():
    lungo = "testo che non deve sparire " * 15
    voci = [voce(0, "articolo", "1", "Livelli"), voce(1, "titolo"), voce(3, "articolo", "2", "Paga")]
    articoli, _ = converti(["Art. 1 (Livelli)", "Area tecnica", lungo, "Art. 2 (Paga)", "9 euro."], voci)
    assert lungo.strip() in articoli[0].testo
    assert "Area tecnica" in articoli[0].testo


def test_gli_allegati_restano_fuori():
    testo = ["Art. 1 (Ferie)", "26 giorni.", "ALLEGATO A", "Art. 1 (Statuto)", "altro"]
    articoli, dubbi = converti(testo, [voce(0, "articolo", "1", "Ferie"), voce(3, "articolo", "1", "Statuto")])
    assert [a.testo for a in articoli] == ["26 giorni."]
    assert "allegato" in dubbi[0]


ORIGINALE = "Livello Paga\nPrimo 1.900 euro\nSecondo 1.700 euro"


def test_tabella_ricostruita():
    righe = [["Primo", "1.900 euro"], ["Secondo", "1.700 euro"]]
    tabella = componi_tabella(TabellaLLM(titolo="", colonne=["Livello", "Paga"], righe=righe), ORIGINALE)
    assert tabella.splitlines()[2] == "| Primo | 1.900 euro |"
    # Senza intestazioni nel testo, quelle aggiunte dall'LLM si tolgono
    senza = componi_tabella(TabellaLLM(titolo="", colonne=["Grado", "Euro"], righe=righe), ORIGINALE[13:])
    assert "Grado" not in senza


@pytest.mark.parametrize("paga", ["1.800 euro", "", "1.700 euro lordi"])
def test_una_tabella_con_un_valore_cambiato_e_scartata(paga):
    tabella = TabellaLLM(titolo="", colonne=["Livello", "Paga"], righe=[["Primo", "1.900 euro"], ["Secondo", paga]])
    with pytest.raises(ValueError, match="parole"):
        componi_tabella(tabella, ORIGINALE)


DURATA = "Il contratto decorre dal 1° gennaio 2025 e scade il 31 dicembre 2027."


@pytest.mark.parametrize(
    ("al", "frase", "valida"),
    [
        (date(2027, 12, 31), DURATA, True),
        (date(2028, 12, 31), DURATA, False),  # data diversa dalla frase
        (date(2028, 12, 31), DURATA.replace("2027", "2028"), False),  # frase che non è nel testo
    ],
)
def test_le_date_devono_essere_nel_testo(al, frase, valida):
    llm = LLMFinto(ValiditaLLM(nome="Prova", dal=date(2025, 1, 1), al=al, frase=frase))
    assert (trova_validita([Riga(DURATA, 1)], llm).al is not None) == valida


VECCHI = [
    Articolo("1", "TITOLO I", "Ferie", "26 giorni."),
    Articolo("2", "TITOLO I", "Paga", "7 euro."),
    Articolo("3", "TITOLO II", "Premio", "100 euro."),
    Articolo("4", "TITOLO II", "Deposito", "Presso il CNEL."),
]


def rinnova(*novita: Articolo) -> tuple[dict[str, str], list[str]]:
    esito = applica_rinnovo(VECCHI, novita)
    return {a.numero: f"{a.rubrica}: {a.testo}" for a in esito.articoli}, esito.dubbi


def test_rinnovo_con_ogni_tipo_di_modifica():
    risultato, dubbi = rinnova(
        Articolo("1", "", "Ferie", "", "invariato"),
        Articolo("2", "TITOLO I", "Paga", "8 euro."),
        Articolo("2bis", "TITOLO I", "Pasto", "6 euro.", "nuovo"),
        Articolo("3", "", "Premio", "", "abrogato"),
    )
    assert risultato == {
        "1": "Ferie: 26 giorni.",
        "2": "Paga: 8 euro.",
        "2bis": "Pasto: 6 euro.",
        "4": "Deposito: Presso il CNEL.",
    }
    assert dubbi == []


def test_rinnovo_che_fa_slittare_i_numeri():
    risultato, dubbi = rinnova(
        Articolo("4", "TITOLO II", "Formazione", "8 ore.", "nuovo"), Articolo("5", "", "Deposito", "", "invariato")
    )
    assert risultato["4"] == "Formazione: 8 ore."
    assert risultato["5"] == "Deposito: Presso il CNEL."
    assert any("era l'art. 4" in d for d in dubbi)


def test_una_modifica_parziale_tiene_il_vecchio_testo_e_lo_segnala():
    modifica = 'Le parole "7 euro" sono sostituite da "8 euro".'
    risultato, dubbi = rinnova(Articolo("2", "", "Paga", modifica, "modifica_parziale"))
    assert "7 euro." in risultato["2"] and modifica in risultato["2"]
    assert any("da coordinare" in d for d in dubbi)


def test_il_testo_soppresso_tra_quadre_sparisce_solo_se_era_nel_vecchio():
    risultato, dubbi = rinnova(Articolo("1", "", "Ferie", "[26 giorni] 28 giorni, [salvo accordi locali] l'anno."))
    assert risultato["1"] == "Ferie: 28 giorni, [salvo accordi locali] l'anno."
    assert ["tolto" in d for d in dubbi] == [True, False]


def test_un_articolo_invariato_che_non_esiste_e_segnalato():
    risultato, dubbi = rinnova(Articolo("9", "", "Mensa", "", "invariato"))
    assert "9" not in risultato
    assert any("non c'è" in d for d in dubbi)


def test_controlla_i_buchi():
    assert controlla([VECCHI[0], replace(VECCHI[3], testo="")]) == [
        "pag. 0: art. 4 (Deposito) senza testo, escluso",
        "numeri mancanti nella sequenza: 2, 3",
    ]


def test_dal_pdf_al_file_caricabile(tmp_path):
    testo = [
        "TITOLO I - REGOLE",
        "Art. 1 (Ferie)",
        "Spettano 26 giorni di ferie per ogni anno di servizio prestato.",
        "Art. 2 (Durata)",
    ]
    testo += [DURATA.replace("°", ""), "Il presente testo sostituisce ogni accordo precedente tra le stesse parti."]
    pdf = scrivi_pdf(tmp_path / "a.pdf", ["\n".join(scritta(t, 50, 750 - 20 * i) for i, t in enumerate(testo))])
    voci = [voce(0, "titolo"), voce(1, "articolo", "1", "Ferie"), voce(3, "articolo", "2", "Durata")]
    validita = ValiditaLLM(nome="Prova", dal=date(2025, 1, 1), al=date(2027, 12, 31), frase=testo[4])
    llm = LLMFinto(StrutturaLLM(intestazioni=voci, tabelle=[]), validita)
    argomenti = Namespace(
        pdf=pdf,
        nome="prova",
        rinnova=None,
        prolunga=False,
        dal=None,
        al=None,
        cartella=tmp_path / "md",
        sovrascrivi=False,
    )
    assert esegui(argomenti, llm).name == "prova-2025-2027.md"
    ferie, durata = leggi_cartella(tmp_path / "md")
    assert (ferie.id, ferie.titolo, ferie.testo) == ("prova:art-1@2025-01-01", "TITOLO I — REGOLE", testo[2])
    assert "31 dicembre 2027" in durata.testo
    with pytest.raises(ValueError, match="esiste già"):  # mai sovrascrivere senza dirlo
        esegui(argomenti, llm)


def intesta(riga: int, tipo: str, numero: str = "", rubrica: str = "", stato: str = "testo_completo") -> Intestazione:
    return Intestazione.model_validate(
        {"riga": riga, "ultima_riga": riga, "tipo": tipo, "numero": numero, "rubrica": rubrica, "stato": stato}
    )


def test_le_parti_di_un_articolo_non_sono_titoli():
    testo = [
        "Art. 1 - Diritti sindacali",
        "Parte I",
        "Permessi retribuiti fino a 24 giornate.",
        "Parte II",
        "Assemblee in azienda.",
        "Art. 2 - Appalti",
        "Regole sugli appalti.",
    ]
    intestazioni = [
        intesta(0, "articolo", "1", "Diritti sindacali"),
        intesta(1, "titolo"),
        intesta(3, "titolo"),
        intesta(5, "articolo", "2", "Appalti"),
    ]
    articoli, _ = converti(testo, intestazioni)
    assert [a.numero for a in articoli] == ["1", "2"]
    assert "24 giornate" in articoli[0].testo and "Assemblee" in articoli[0].testo
    assert articoli[1].testo == "Regole sugli appalti." and articoli[1].titolo == ""


def test_dopo_un_articolo_invariato_il_titolo_resta_un_titolo():
    testo = ["Art. 1 - Ferie", "TITOLO II ORARIO", "Art. 2 - Orario", "40 ore."]
    intestazioni = [
        intesta(0, "articolo", "1", "Ferie", "invariato"),
        intesta(1, "titolo"),
        intesta(2, "articolo", "2", "Orario"),
    ]
    articoli, _ = converti(testo, intestazioni)
    assert articoli[-1].titolo == "TITOLO II — ORARIO"


def test_una_norma_transitoria_resta_nel_suo_articolo():
    norma = "Per gli impiegati in servizio alla data del 1° aprile 1975 viene mantenuto lo scaglione di 25 giorni."
    testo = ["Art. 1 - Ferie", "Spettano 22 giorni.", "Norma transitoria", norma, "Art. 2 - Orario", "40 ore."]
    intestazioni = [
        intesta(0, "articolo", "1", "Ferie"),
        intesta(2, "titolo"),
        intesta(4, "articolo", "2", "Orario"),
    ]
    articoli, _ = converti(testo, intestazioni)
    assert norma in articoli[0].testo
    assert articoli[1].titolo == ""


def test_una_voce_dell_indice_non_e_un_articolo():
    testo = [
        "Art. 1 - Ferie . . . . . . . . . . . 14",
        "Un indice con molto testo, più lungo di quello dell'articolo vero e proprio.",
        "Art. 1 - Ferie",
        "Spettano 22 giorni.",
    ]
    articoli, _ = converti(testo, [intesta(0, "articolo", "1", "Ferie"), intesta(2, "articolo", "1", "Ferie")])
    assert [a.testo for a in articoli] == ["Spettano 22 giorni."]
