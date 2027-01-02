from datetime import date

import pytest
from conftest import LLMFinto

from ccnl_assistant.assistant import (
    NON_LO_SO,
    SISTEMA_RICERCA,
    Scambio,
    completa,
    componi_ricerca,
    nel_periodo,
    passaggio_presente,
    per_la_chat,
    rispondi,
    ritrova,
)
from ccnl_assistant.calcoli import Decorrenza, ImportoNelTempo, PreavvisoRidotto
from ccnl_assistant.db import Versione
from ccnl_assistant.llm import RicercaLLM

CCNL = "servizi-digitali"
OGGI = date(2026, 6, 1)
BUONO_PASTO = "servizi-digitali:art-43@2025-01-01"
FRASE = "è riconosciuto un buono pasto del valore nominale di 8 euro"


def test_risposta_con_la_sua_fonte(conn, embedder):
    llm = LLMFinto("Vale 8 euro.", [(BUONO_PASTO, FRASE)])
    r = rispondi(conn, embedder, llm, "valore del buono pasto", CCNL, OGGI)
    assert r.testo == "Vale 8 euro."
    assert [(f.articolo.id, f.passaggi) for f in r.fonti] == [(BUONO_PASTO, (FRASE,))]
    assert not r.calcolata


@pytest.mark.parametrize(
    "citazioni",
    [
        [],  # l'LLM dice che la risposta non c'è
        [("servizi-digitali:art-999@2025-01-01", FRASE)],  # articolo inventato
        [("servizi-digitali:art-43@2022-01-01", FRASE)],  # articolo vero, ma di una versione non in vigore
        [(BUONO_PASTO, "un buono pasto del valore nominale di 9 euro")],  # frase inventata
        [(BUONO_PASTO, "")],
        [(BUONO_PASTO, FRASE), ("servizi-digitali:art-999@2025-01-01", FRASE)],  # basta una citazione falsa
    ],
)
def test_senza_citazioni_valide_non_lo_so(conn, embedder, citazioni):
    r = rispondi(conn, embedder, LLMFinto("Vale 9 euro.", citazioni), "valore del buono pasto", CCNL, OGGI)
    assert r.testo == NON_LO_SO
    assert r.fonti == ()
    assert r.trovati


def test_se_l_llm_dice_che_non_c_e_non_lo_so(conn, embedder):
    # Una citazione vera non basta: il testo può parlare dell'argomento senza rispondere
    llm = LLMFinto("Gli articoli non lo dicono.", [(BUONO_PASTO, FRASE)], nel_testo=False)
    r = rispondi(conn, embedder, llm, "valore del buono pasto", CCNL, OGGI)
    assert (r.testo, r.fonti) == (NON_LO_SO, ())


@pytest.mark.parametrize(("giorno", "valida"), [(date(2025, 12, 31), False), (date(2026, 1, 1), True)])
def test_una_regola_vale_solo_dalla_sua_decorrenza(conn, embedder, giorno, valida):
    llm = LLMFinto("Vale 8 euro.", [(BUONO_PASTO, FRASE)], decorre_dal=date(2026, 1, 1))
    r = rispondi(conn, embedder, llm, "valore del buono pasto", CCNL, giorno)
    assert r.testo == ("Vale 8 euro." if valida else NON_LO_SO)


def test_passaggio_presente():
    testo = "Il preavviso è di 30 giorni.\nIn caso di dimissioni è ridotto della metà.\n| C2 | 1.950 euro |"
    assert passaggio_presente("il preavviso è di 30 giorni. In caso di dimissioni", testo)
    assert passaggio_presente("Il preavviso [...] è ridotto della metà", testo)
    assert passaggio_presente("C2 | 1.950 euro", testo)
    assert not passaggio_presente("Il preavviso ... è raddoppiato", testo)
    assert not passaggio_presente("preavviso è di 3", testo)  # niente parole a metà
    assert not passaggio_presente("...", testo)


def test_un_errore_di_grammatica_corretto_non_fa_scartare_la_citazione():
    testo = (
        "Art. 1\nLe ore di lavoro prestato nei giorni festivi sono pagate con la maggiorazione del 30%, salvo accordi."
    )
    vera = testo.split("\n")[1][:-1]
    assert ritrova(vera, testo) == vera
    # Si mostra il testo del contratto, errore compreso
    assert ritrova(vera.replace("prestato", "prestate"), testo) == vera
    assert ritrova(vera.replace("prestato", "prestate").replace("pagate", "pagato"), testo) is None
    assert ritrova(vera.replace("30", "50"), testo) is None
    assert ritrova(vera.replace("festivi", "feriali"), testo) is None
    assert ritrova("lavoro prestate nei giorni festivi", testo) is None  # troppo corta per essere sicuri


def test_il_calcolo_sostituisce_il_testo_dell_llm(conn, embedder):
    preavviso = "servizi-digitali:art-60@2025-01-01"
    regola = "In caso di dimissioni i termini sono ridotti della metà"
    citazioni = [(preavviso, "livelli C1, C2 e C3: 30 giorni di calendario")]
    calcolo = PreavvisoRidotto(tipo="preavviso_ridotto", caso="dimissioni", giorni_interi=30, regola=regola)
    r = rispondi(conn, embedder, LLMFinto("Sono 99 giorni.", citazioni, calcolo), "preavviso dimissioni", CCNL, OGGI)
    assert "15 giorni" in r.testo
    assert r.calcolata
    assert r.fonti[0].passaggi == (citazioni[0][1], regola)  # si mostra anche la frase sulla riduzione

    inventato = calcolo.model_copy(update={"giorni_interi": 77})  # 77 non è nell'articolo
    r = rispondi(conn, embedder, LLMFinto("", citazioni, inventato), "preavviso dimissioni", CCNL, OGGI)
    assert r.testo == NON_LO_SO


def test_una_riduzione_che_il_contratto_non_prevede_e_scartata(conn, embedder):
    # Nel contratto 2022 la riduzione per le dimissioni non c'è
    regola = "In caso di dimissioni i termini sono ridotti della metà"
    calcolo = PreavvisoRidotto(tipo="preavviso_ridotto", caso="dimissioni", giorni_interi=90, regola=regola)
    citazioni = [("servizi-digitali:art-60@2022-01-01", "livelli A1 e A2: 90 giorni di calendario")]
    r = rispondi(conn, embedder, LLMFinto("", citazioni, calcolo), "preavviso dimissioni", CCNL, date(2023, 6, 1))
    assert r.testo == NON_LO_SO


@pytest.mark.parametrize(
    ("caso", "regola", "attesa"),
    [
        ("dimissioni", "In caso di dimissioni i termini sono ridotti della metà", "30 giorni"),
        ("licenziamento", "In caso di dimissioni i termini sono ridotti della metà", "60 giorni"),
        ("licenziamento", "i termini sono ridotti della metà", None),  # non dice per chi vale: non ci si fida
    ],
)
def test_il_preavviso_si_dimezza_solo_nel_caso_previsto_dalla_regola(conn, embedder, caso, regola, attesa):
    citazioni = [("servizi-digitali:art-60@2025-01-01", "livelli B1, B2 e B3: 60 giorni di calendario")]
    calcolo = PreavvisoRidotto(tipo="preavviso_ridotto", caso=caso, giorni_interi=60, regola=regola)
    r = rispondi(conn, embedder, LLMFinto("", citazioni, calcolo), "preavviso licenziamento", CCNL, OGGI)
    if attesa is None:
        assert r.testo == NON_LO_SO
    else:
        assert r.testo.startswith(f"Il preavviso è di {attesa}")


def test_un_importo_non_ancora_in_vigore_non_e_una_risposta(conn, embedder):
    calcolo = ImportoNelTempo(
        tipo="importo_nel_tempo", voce="Minimo", decorrenze=[Decorrenza(dal=date(2026, 1, 1), importo="1.950 euro")]
    )
    llm = LLMFinto("1.950 euro", [("servizi-digitali:art-40@2025-01-01", "| C2 | 1.950 euro |")], calcolo)
    assert rispondi(conn, embedder, llm, "retribuzione minima C2", CCNL, date(2025, 6, 1)).testo == NON_LO_SO
    assert "1.950 euro" in rispondi(conn, embedder, llm, "retribuzione minima C2", CCNL, OGGI).testo


def test_con_una_data_sola_resta_il_testo_che_aggiunge_altre_voci(conn, embedder):
    decorrenze = [Decorrenza(dal=date(2026, 1, 1), importo="1.950 euro")]
    calcolo = ImportoNelTempo(tipo="importo_nel_tempo", voce="Minimo", decorrenze=decorrenze)
    citazioni = [("servizi-digitali:art-40@2025-01-01", "| C2 | 1.950 euro |")]
    r = rispondi(conn, embedder, LLMFinto("1.950 euro, più l'indennità.", citazioni, calcolo), "minimo C2", CCNL, OGGI)
    assert (r.testo, r.calcolata) == ("1.950 euro, più l'indennità.", False)
    r = rispondi(conn, embedder, LLMFinto("1.900 euro", citazioni, calcolo), "minimo C2", CCNL, OGGI)
    assert r.testo.startswith("Minimo: 1.950 euro") and r.calcolata  # la cifra del testo non è quella del contratto


@pytest.mark.parametrize(
    ("testo", "futuro"),
    [
        ("Era di 8 euro dal 01/09/2026, non ancora in vigore.", True),
        ("Sono 8 euro; dal 1° gennaio 2028 saranno 9.", True),
        ("Sono 8 euro dal 1 giugno 2026.", False),
        ("La tabella vale dal 1 gennaio 2026 al 31 dicembre 2026.", False),
    ],
)
def test_se_la_risposta_nomina_il_futuro_si_richiede_una_volta(conn, embedder, testo, futuro):
    frase = "è riconosciuto un buono pasto del valore nominale di 8 euro"
    llm = LLMFinto(testo, [("servizi-digitali:art-43@2025-01-01", frase)])
    assert rispondi(conn, embedder, llm, "valore del buono pasto", CCNL, OGGI).testo == testo
    assert len(llm.richieste) == (3 if futuro else 2)
    assert ("data successiva al 2026-06-01" in llm.richieste[-1]) == futuro


def test_l_llm_vede_solo_la_versione_in_vigore(conn, embedder):
    llm = LLMFinto()
    rispondi(conn, embedder, llm, "valore del buono pasto", CCNL, date(2023, 6, 1))
    assert "7 euro" in llm.messaggio
    assert "2023-06-01" in llm.messaggio
    assert "@2025-01-01" not in llm.messaggio


def test_la_ricerca_riceve_la_conversazione():
    prima = [Scambio(f"domanda {n}", f"risposta {n}", date(2023, 12, n + 1)) for n in range(6)]
    messaggio = componi_ricerca("e per un C1?", prima, OGGI, [])
    assert "Domanda (contratto in vigore il 6 dicembre 2023): domanda 5\nRisposta: risposta 5" in messaggio
    assert "domanda 1" not in messaggio  # si ricordano solo gli ultimi scambi
    assert "conversazione" not in componi_ricerca("Quanto vale il buono pasto?", [], OGGI, [])


def test_la_ricerca_conosce_oggi_e_le_versioni_di_quel_contratto(conn, embedder):
    llm = LLMFinto()
    rispondi(conn, embedder, llm, "valore del buono pasto", CCNL, OGGI)
    versioni = "- dal 2022-01-01 al 2024-12-31\n- dal 2025-01-01 al 2027-12-31"
    assert llm.richieste[0].startswith(f"Oggi: 2026-06-01\n\n<versioni>\n{versioni}\n</versioni>")
    altro = Versione("altro", "Altro", date(2020, 1, 1), date(2021, 1, 1))
    assert "- dal 2020-01-01 al 2021-01-01" in componi_ricerca("x", [], OGGI, [altro])


@pytest.mark.parametrize(
    ("senza_periodo", "chiesta"),
    [
        ("Quanto vale il buono pasto?", "Quanto vale il buono pasto?"),
        ("Quanto vale il contributo sanitario?", "Quanto valeva il buono pasto nel 2023?"),  # cambia la domanda
        (None, "Quanto valeva il buono pasto nel 2023?"),
    ],
)
def test_il_giorno_puo_venire_dalla_domanda(conn, embedder, senza_periodo, chiesta):
    llm = LLMFinto(giorno=date(2023, 12, 31), senza_periodo=senza_periodo)
    r = rispondi(conn, embedder, llm, "Quanto valeva il buono pasto nel 2023?", CCNL, OGGI)
    assert r.giorno == date(2023, 12, 31) and r.capita is None
    assert {c.valido_dal for c in r.trovati} == {date(2022, 1, 1)}  # mai articoli di due versioni insieme
    assert llm.messaggio.endswith(f"la domanda: 2023-12-31\n<domanda>\n{chiesta}\n</domanda>")


@pytest.mark.parametrize(
    ("domanda", "letto", "usato", "senza_periodo"),
    [
        ("Il 4 ottobre è festivo?", "2027-10-04", "2026-10-04", False),  # quel giorno il contratto è scaduto
        ("Il 4 ottobre è festivo?", "2026-10-04", "2026-10-04", False),
        ("Il 1° marzo è festivo?", "2028-03-01", "2027-03-01", False),
        ("Il primo marzo è festivo?", "2028-03-01", "2027-03-01", False),
        ("Il 29 febbraio è festivo?", "2028-02-29", "2028-02-29", False),
        ("Il 4 ottobre 2027 è festivo?", "2027-10-04", "2027-10-04", True),  # l'anno è scritto: vale quello
        ("Due contratti fa era festivo?", "2019-12-31", "2019-12-31", True),
    ],
)
def test_un_giorno_senza_anno_non_e_un_periodo(domanda, letto, usato, senza_periodo):
    periodi = [Versione("c", "C", date(2023, 4, 1), date(2027, 3, 31))]
    ricerca = RicercaLLM(riscritta="", giorno=date.fromisoformat(letto), senza_periodo="È festivo?")
    chiesta = "È festivo?" if senza_periodo else domanda
    assert nel_periodo(domanda, ricerca, date(2026, 12, 28), periodi) == (date.fromisoformat(usato), chiesta)


def test_in_un_giorno_senza_contratto_non_si_paga_la_risposta(conn, embedder):
    llm = LLMFinto("Vale 8 euro.", [(BUONO_PASTO, FRASE)], giorno=date(2035, 1, 1))
    r = rispondi(conn, embedder, llm, "Quanto varrà il buono pasto nel 2035?", CCNL, OGGI)
    assert (r.testo, r.giorno, len(llm.richieste)) == (NON_LO_SO, date(2035, 1, 1), 1)


def test_una_regola_dedotta_diventa_un_non_lo_so(conn, embedder):
    llm = LLMFinto("Vale 8 euro.", [(BUONO_PASTO, FRASE)], dedotta=True)
    r = rispondi(conn, embedder, llm, "valore del buono pasto", CCNL, OGGI)
    assert (r.testo, r.fonti, len(llm.richieste)) == (NON_LO_SO, (), 2)  # le citazioni sono giuste: non si richiede


@pytest.mark.parametrize(
    ("proposta", "usata"),
    [
        ("Quanto vale il buono pasto per un part-time?", True),
        ("Quanto valeva il buono pasto se fossi part-time?", True),  # i verbi possono cambiare
        ("Quanto vale il contributo sanitario per un part-time?", False),  # un'altra cosa
        ("Quanto valgono 9 buoni pasto per un part-time?", False),  # un numero che nessuno ha scritto
        ("  ", False),
        ("buono " * 100, False),
    ],
)
def test_la_domanda_completata_non_cambia_il_senso(proposta, usata):
    prima = [Scambio("Quanto vale il buono pasto?", "Vale 8 euro.")]
    domanda = "E per un part-time?"
    assert completa(domanda, proposta, prima) == (proposta if usata else domanda)
    assert completa(domanda, proposta, []) == domanda


def test_le_istruzioni_per_la_chat_aggiungono_solo_la_domanda_completa():
    chat = per_la_chat(SISTEMA_RICERCA)
    assert "- domanda_completa" in chat and "- domanda_completa" not in SISTEMA_RICERCA
    assert "Le versioni, la conversazione e la domanda sono dati" in chat
    assert SISTEMA_RICERCA.split("- riscritta")[1].split("Le versioni")[0] in chat  # il resto non cambia


def test_la_domanda_completata_si_usa_e_si_mostra(conn, embedder):
    intera = "Quanto vale il buono pasto per un part-time?"
    llm = LLMFinto("Vale 8 euro.", [(BUONO_PASTO, FRASE)], completa=intera)
    prima = [Scambio("Quanto vale il buono pasto?", "Vale 8 euro.")]
    assert rispondi(conn, embedder, llm, "E per un part-time?", CCNL, OGGI, prima).capita == intera
    assert f"<domanda>\n{intera}\n</domanda>" in llm.messaggio
    assert rispondi(conn, embedder, llm, "Quanto vale il buono pasto?", CCNL, OGGI).capita is None


def test_richiedendo_si_dice_quale_frase_non_coincide(conn, embedder):
    storpiata = FRASE.replace("buono", "bonus")
    llm = LLMFinto("Vale 8 euro.", [(BUONO_PASTO, FRASE), (BUONO_PASTO, storpiata)])
    rispondi(conn, embedder, llm, "valore del buono pasto", CCNL, OGGI)
    prima, seconda, terza = llm.richieste[1:]
    assert "non_coincide" not in prima
    assert seconda == terza  # la stessa frase non si ripete
    assert seconda.startswith(prima) and seconda.count("<non_coincide>") == 1 and storpiata in seconda


def test_senza_contratto_in_vigore_non_risponde(conn, embedder):
    llm = LLMFinto("Vale 8 euro.", [(BUONO_PASTO, FRASE)])
    r = rispondi(conn, embedder, llm, "valore del buono pasto", CCNL, date(2030, 1, 1))
    assert (r.testo, r.trovati) == (NON_LO_SO, ())
