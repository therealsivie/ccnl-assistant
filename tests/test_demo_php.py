"""La demo online ha i controlli riscritti in PHP: qui si verifica che diano gli stessi risultati di Python."""

import json
import re
import shutil
import socket
import subprocess
import time
from collections.abc import Iterator
from dataclasses import replace
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from typing import Any

import httpx2
import pytest
from test_elenchi import CELLE, DOPPIE, ELENCO, LETTERE, PAGHE, TABELLA

from ccnl_assistant.assistant import (
    NON_LO_SO,
    Scambio,
    componi_chat,
    componi_correzione,
    componi_futuro,
    concludi,
    nel_periodo,
    nomina_il_futuro,
    risponde,
    ritrova,
    stesse_parole,
    verifica,
)
from ccnl_assistant.calcoli import MESI
from ccnl_assistant.chunking import Chunk
from ccnl_assistant.contratto import CHI_RIGUARDA, componi_scelta
from ccnl_assistant.db import Versione
from ccnl_assistant.llm import RicercaLLM, RispostaLLM
from ccnl_assistant.load import leggi_cartella
from ccnl_assistant.metrics import leggi_casi
from ccnl_assistant.retrieval import BM25, ricomponi
from demo import articoli_interi, istruzioni, periodi_di, prepara_testo

RADICE = Path(__file__).parents[1]
PHP = shutil.which("php")
pytestmark = pytest.mark.skipif(PHP is None, reason="serve PHP")

CHUNK = leggi_cartella(RADICE / "data")
ARTICOLI = [a for a in articoli_interi(CHUNK) if a.valido_dal.year == 2025]
OGGI = date(2026, 6, 15)
FERIE, PASTO, PREAVVISO = (f"servizi-digitali:art-{n}@2025-01-01" for n in (30, 43, 60))
TESTI = {a.id: a.testo for a in ARTICOLI}


def esito(articolo: str, passaggio: str, calcolo: dict[str, Any] | None = None, **altro: Any) -> dict[str, Any]:
    base = {"risposta": "Risposta.", "nel_testo": True, "decorre_dal": None, "calcolo": calcolo, "dedotta": False}
    return base | {"citazioni": [{"articolo": articolo, "passaggio": passaggio}]} | altro


def in_python(caso: dict[str, Any], giorno: date, articoli: list[Chunk]) -> dict[str, Any] | None:
    """La stessa conclusione di rispondi(), senza ricerca né LLM."""
    e = RispostaLLM.model_validate(caso)
    rifiuto = {"risposta": NON_LO_SO, "calcolata": False, "fonti": []}
    if not risponde(e, giorno):
        return rifiuto
    fonti = verifica(e, articoli)
    if fonti is None:
        return None
    testo, calcolata = concludi(e, giorno)
    if not fonti or testo is None:
        return rifiuto
    citate = [{"id": f.articolo.id, "passaggi": list(f.passaggi)} for f in fonti]
    return {"risposta": testo, "calcolata": calcolata, "fonti": citate}


def test_le_righe_saltate_si_accettano_come_in_python():
    """Ogni coppia di righe degli elenchi di prova, più tutte quelle degli articoli del contratto inventato."""
    testi = [ELENCO, TABELLA, CELLE, PAGHE, DOPPIE, LETTERE, *(a.testo for a in ARTICOLI)]
    coppie = []
    for testo in testi:
        righe = [r for r in testo.splitlines() if re.search(r"\w", r)]
        coppie += [(f"{a}\n{b}", testo) for a in righe for b in righe]
        coppie += [(f"{a.strip('| ').split('|')[0]} {b}", testo) for a in righe for b in righe if a.startswith("|")]
    attesi = [ritrova(passaggio, testo) for passaggio, testo in coppie]
    assert sum("[...]" in (a or "") for a in attesi) > 20
    uscita = subprocess.run(
        [str(PHP), str(RADICE / "tests/confronta_elenchi.php")],
        input=json.dumps(coppie, ensure_ascii=False),
        capture_output=True,
        encoding="utf-8",
        check=True,
    )
    assert json.loads(uscita.stdout) == attesi


def casi() -> Iterator[tuple[dict[str, Any], date]]:
    frase_ferie = TESTI[FERIE].split("\n")[0]
    giorni = [date(2023, 12, 25) + timedelta(days=n) for n in range(0, 800, 3)]
    for i, d in enumerate(giorni):  # anche fine mese e anno bisestile
        soglia = {"giorni": 15, "compresa": i % 2 == 0}
        evento = "assunzione" if i % 4 < 2 else "cessazione"
        yield (
            esito(FERIE, frase_ferie, {"tipo": "frazione_mese", "evento": evento, "data": str(d), "soglia": soglia}),
            OGGI,
        )
        fine = d + timedelta(days=(i * 37) % 500 - 20)
        ferie = {"tipo": "ferie_maturate", "dal": str(d), "al": str(fine), "giorni_annui": [22, 26, 23][i % 3]}
        yield esito(FERIE, frase_ferie, ferie | {"soglia": soglia}), OGGI
    for riga in TESTI[PREAVVISO].split("\n"):
        for caso in ("dimissioni", "licenziamento"):
            for n in (90, 60, 15, 45):
                calcolo = {"tipo": "preavviso_ridotto", "caso": caso, "giorni_interi": n, "regola": riga or "x"}
                yield esito(PREAVVISO, TESTI[PREAVVISO].split("\n")[0], calcolo), OGGI
    minimi = next(a for a in ARTICOLI if a.articolo == "40")
    importi = {"tipo": "importo_nel_tempo", "voce": "Minimo B3"}
    for importo in ("2.250 euro", "€ 2250", "250", "9.999 euro", "euro"):
        decorrenze = [{"dal": "2026-01-01", "importo": importo}]
        for giorno in (OGGI, date(2025, 12, 31), date(2026, 1, 1)):
            uno = esito(minimi.id, minimi.testo.split("\n")[0], importi | {"decorrenze": decorrenze})
            yield uno, giorno
            yield uno | {"risposta": f"Sono {importo}, più un'indennità."}, giorno
    pasto = TESTI[PASTO]
    for frase in (pasto, pasto.upper(), pasto[:40] + " ... " + pasto[-40:], "Frase inventata", "...", "", "8 euro"):
        yield esito(PASTO, frase), OGGI
    # Una vocale finale corretta va bene, due no; mai un numero, una parola diversa o una frase corta
    parola = next(p for p in pasto.split() if len(p) > 6 and p.isalpha() and p[-1] in "aeio")
    altra = next(p for p in pasto.split() if len(p) > 6 and p.isalpha() and p[-1] in "aeio" and p != parola)
    storta = pasto.replace(parola, parola[:-1] + "u", 1)
    yield esito(PASTO, storta), OGGI
    yield esito(PASTO, storta.replace(altra, altra[:-1] + "u", 1)), OGGI
    yield esito(PASTO, pasto.replace("8", "9", 1)), OGGI
    yield esito(PASTO, pasto.replace(parola, "tutt'altro", 1)), OGGI
    yield esito(PASTO, " ".join(storta.split()[:6])), OGGI
    yield esito("servizi-digitali:art-43@2022-01-01", pasto), OGGI  # un'altra versione del contratto
    yield esito(PASTO, pasto, nel_testo=False), OGGI
    yield esito(PASTO, pasto, decorre_dal="2026-06-15"), OGGI
    yield esito(PASTO, pasto, decorre_dal="2026-06-16"), OGGI
    yield esito(PASTO, pasto) | {"citazioni": []}, OGGI


def test_php_e_python_danno_le_stesse_conclusioni():
    tutti = list(casi())
    articoli = {a.id: {"testo": a.testo, "indice": a.testo_da_indicizzare()} for a in ARTICOLI}
    dati = {"articoli": articoli, "casi": [{"esito": e, "giorno": str(g)} for e, g in tutti]}
    uscita = subprocess.run(
        [str(PHP), str(RADICE / "tests/confronta.php")],
        input=json.dumps(dati).encode(),
        capture_output=True,
        check=True,
    )
    ottenuti = json.loads(uscita.stdout)
    attesi = [in_python(e, g, ARTICOLI) for e, g in tutti]
    diversi = [(c, a, o) for c, a, o in zip(tutti, attesi, ottenuti, strict=True) if a != o]
    assert diversi == []
    testi = {a["risposta"][:12] for a in attesi if a}  # i casi coprono davvero ogni esito
    assert {"Sì, gennaio ", "No, gennaio ", "Il preavviso", "Minimo B3: 2", NON_LO_SO[:12], "Risposta."} <= testi
    assert None in attesi


def lungo() -> list[Chunk]:
    """Il contratto inventato con un altro nome e un articolo in più, così lungo da rendere necessaria la ricerca."""
    chunk = [replace(c, ccnl="lungo") for c in CHUNK if c.valido_dal.year == 2025]
    parti = ["Clausola generica sugli adempimenti amministrativi. " * 20] * 45
    return chunk + [
        replace(chunk[0], articolo="99", rubrica="Allegato", testo=p, parte=i) for i, p in enumerate(parti, 1)
    ]


def confronta_ricerca(chunk: list[Chunk], domande: list[str], cartella: Path) -> None:
    """La ricerca in PHP deve dare gli stessi articoli e testi di quella in Python, nello stesso ordine."""
    file = cartella / "contratto.php"
    file.write_text(prepara_testo(chunk), encoding="utf-8", newline="\n")
    uscita = subprocess.run(
        [str(PHP), str(RADICE / "tests/confronta_ricerca.php"), str(file)],
        input=json.dumps(domande).encode(),
        capture_output=True,
        check=True,
    )
    bm25 = BM25([c.testo_da_indicizzare() for c in chunk])
    attesi = []
    for domanda in domande:
        punti = sorted((-p, c.id, c) for c, p in zip(chunk, bm25.punteggi(domanda), strict=True) if p > 0)
        trovati = ricomponi([c for _, _, c in punti[:60]], chunk)[:12]
        attesi.append([[c.id, c.testo_da_indicizzare()] for c in trovati])
    assert json.loads(uscita.stdout) == attesi


def test_la_ricerca_in_php_e_uguale_a_quella_in_python(tmp_path):
    domande = [c.domanda for f in ("", "-calcoli", "-parlato") for c in leggi_casi(RADICE / f"eval/domande{f}.jsonl")]
    confronta_ricerca(lungo(), [*domande, "clausola", "xyz", "È PIÙ di 2.250 euro?"], tmp_path)


@pytest.mark.parametrize("ccnl", ["ced", "commercio", "domestico", "somministrazione"])
def test_la_ricerca_e_uguale_sui_contratti_reali(ccnl, tmp_path):
    cartella = RADICE / "data/reali"
    if not list(cartella.glob(f"{ccnl}-*.md")):
        pytest.skip("i contratti reali restano fuori dal repo")
    casi = leggi_casi(RADICE / f"eval/domande-{ccnl}.jsonl")
    giorno = date(2026, 12, 28)
    chunk = [c for c in leggi_cartella(cartella) if c.ccnl == ccnl and c.valido_dal <= giorno <= c.valido_al]
    confronta_ricerca(chunk, [c.domanda for c in casi], tmp_path)


class ProviderFinto(BaseHTTPRequestHandler):
    risposte: list[tuple[int, dict[str, Any]]] = []
    ricevute: list[dict[str, Any]] = []
    chiavi: list[str | None] = []

    def do_POST(self) -> None:
        self.ricevute.append(json.loads(self.rfile.read(int(self.headers["content-length"]))))
        self.chiavi.append(self.headers["x-api-key"])
        stato, contenuto = self.risposte.pop(0) if len(self.risposte) > 1 else self.risposte[0]
        testo = json.dumps(contenuto, ensure_ascii=False)
        corpo = json.dumps({"stop_reason": "end_turn", "content": [{"type": "text", "text": testo}]}).encode()
        self.send_response(stato)
        self.end_headers()
        self.wfile.write(corpo)

    def log_message(self, format: str, *args: Any) -> None: ...


def porta_libera() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
def sito(tmp_path: Path) -> Iterator[Any]:
    """La cartella llm/ servita da PHP, con un provider finto: nessuna chiamata a pagamento."""
    for nome in ("chiedi.php", "controlli.php", "ricerca.php"):
        shutil.copy(RADICE / "demo/llm" / nome, tmp_path)
    (tmp_path / "istruzioni.json").write_text(json.dumps(istruzioni("finto", "high", CHUNK)), encoding="utf-8")
    ProviderFinto.ricevute, ProviderFinto.chiavi, ProviderFinto.risposte = [], [], [(200, esito(PASTO, TESTI[PASTO]))]
    provider = ThreadingHTTPServer(("127.0.0.1", 0), ProviderFinto)
    Thread(target=provider.serve_forever, daemon=True).start()
    porta = porta_libera()
    comando = [str(PHP), "-S", f"127.0.0.1:{porta}", "-t", str(tmp_path)]
    processo = subprocess.Popen(comando, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    class Sito:
        def configura(self, **valori: Any) -> None:
            base = {"acceso": True, "chiave": "segreta", "massimo_al_giorno": 100, "massimo_al_mese": 1000}
            base |= {"massimo_per_persona": 10, "indirizzo": f"http://127.0.0.1:{provider.server_port}/"}
            testo = json.dumps(base | valori)
            (tmp_path / "configurazione.php").write_text(f"<?php return json_decode('{testo}', true);")

        def acceso(self) -> bool:
            return client.get("/chiedi.php").json()["acceso"]

        def chiedi(self, domanda: str = "Quanto vale il ticket?", data: str = "2026-06-15", **altro: Any):
            return client.post("/chiedi.php", json={"domanda": domanda, "data": data}, **altro)

        def invia(self, corpo: dict[str, str]):
            return client.post("/chiedi.php", json=corpo)

        def testo(self, nome: str) -> str:
            return client.get(f"/{nome}").text

    with httpx2.Client(base_url=f"http://127.0.0.1:{porta}", timeout=10) as client:
        for _ in range(100):
            try:
                client.get("/chiedi.php")
                break
            except httpx2.TransportError:
                time.sleep(0.05)
        yield Sito()
    processo.terminate()
    processo.wait()
    provider.shutdown()


def test_risponde_con_la_fonte_e_solo_la_versione_in_vigore(sito):
    sito.configura()
    assert sito.acceso()
    dati = sito.chiedi().json()
    assert dati["risposta"] == "Risposta."
    assert dati["fonti"][0]["id"] == PASTO
    messaggio = ProviderFinto.ricevute[1]["messages"][0]["content"]
    assert PASTO in messaggio and "@2022-01-01" not in messaggio
    assert "segreta" not in sito.testo("configurazione.php") + sito.testo("contatore.php")


def test_la_chiave_di_chi_visita_si_usa_e_non_si_salva(sito, tmp_path):
    sito.configura(acceso=False, chiave="")
    chiave = "sk-ant-prova-1234567890"
    prima = {f.name: f.read_bytes() for f in tmp_path.iterdir()}
    corpo = {"domanda": "Quanto vale il ticket?", "data": "2026-06-15"}
    risposta = sito.invia(corpo | {"chiave": chiave})
    assert risposta.json()["risposta"] == "Risposta."
    assert ProviderFinto.chiavi == [chiave, chiave]  # una per trovare gli articoli, una per rispondere
    assert chiave not in risposta.text
    assert {f.name: f.read_bytes() for f in tmp_path.iterdir()} == prima  # nessun file scritto
    assert sito.invia(corpo | {"chiave": "password"}).status_code == 422
    assert sito.invia(corpo).status_code == 503  # senza chiave
    assert len(ProviderFinto.ricevute) == 2
    ProviderFinto.risposte = [(401, {})]
    assert "non è valida" in sito.invia(corpo | {"chiave": chiave}).json()["errore"]


def test_citazione_inventata_si_richiede_e_poi_si_rifiuta(sito):
    sito.configura()
    ProviderFinto.risposte = [(200, esito(PASTO, "Frase inventata"))]
    assert sito.chiedi().json()["risposta"] == NON_LO_SO
    assert len(ProviderFinto.ricevute) == 3  # la ricerca e due tentativi


def test_spento_o_senza_chiave_non_chiama_il_provider(sito):
    assert not sito.acceso()  # senza configurazione
    for valori in ({"acceso": False}, {"chiave": ""}):
        sito.configura(**valori)
        assert not sito.acceso()
        assert sito.chiedi().status_code == 503
    assert ProviderFinto.ricevute == []


# Una domanda sono due chiamate: i primi due limiti contano le chiamate, il terzo le domande
@pytest.mark.parametrize(
    ("limite", "quanti"), [("massimo_al_giorno", 4), ("massimo_al_mese", 4), ("massimo_per_persona", 2)]
)
def test_finito_il_limite_non_si_spende_piu(sito, limite, quanti):
    sito.configura(**{limite: quanti})
    assert [sito.chiedi().status_code for _ in range(4)] == [200, 200, 503, 503]
    assert len(ProviderFinto.ricevute) == 4


def test_contatore_rovinato_spegne_la_demo(sito, tmp_path):
    sito.configura()
    (tmp_path / "contatore.php").write_text("rovinato")
    assert not sito.acceso()
    assert sito.chiedi().status_code == 503
    assert ProviderFinto.ricevute == []


def test_richieste_sbagliate_e_provider_guasto(sito):
    sito.configura()
    assert sito.chiedi(domanda="x" * 201).status_code == 422
    assert sito.chiedi(data="2026-02-30").status_code == 422
    assert sito.chiedi(headers={"Sec-Fetch-Site": "cross-site"}).status_code == 403
    assert ProviderFinto.ricevute == []
    ProviderFinto.risposte = [(500, {})]
    risposta = sito.chiedi()
    assert risposta.status_code == 503 and "segreta" not in risposta.text


def test_un_contratto_lungo_si_cerca_prima_di_chiedere(sito, tmp_path):
    (tmp_path / "contratti").mkdir()
    (tmp_path / "contratti/lungo.php").write_text(prepara_testo(lungo()), encoding="utf-8", newline="\n")
    sito.configura(massimo_per_persona=1)
    pasto = PASTO.replace("servizi-digitali", "lungo")
    riscritta = {"riscritta": "xyz", "articoli": ["43", "inventato"]}
    ProviderFinto.risposte = [(200, riscritta), (200, esito(pasto, TESTI[PASTO]))]
    corpo = {"contratto": "lungo", "domanda": "Clausola generica?", "data": "2026-06-15"}
    dati = sito.invia(corpo).json()
    assert dati["fonti"][0]["id"] == pasto
    assert dati["fonti"][0]["articolo"] == {"nome": "Art. 43", "rubrica": "Buoni pasto", "testo": TESTI[PASTO]}
    indice, messaggio = (r["messages"][0]["content"] for r in ProviderFinto.ricevute)
    assert "43 — Buoni pasto" in indice and "Clausola generica sugli" not in indice
    # Nessuna parola in comune con la domanda: l'articolo arriva solo perché scelto dall'indice
    ricevuti = re.findall(r'<articolo id="([^"]+)">', messaggio)
    assert ricevuti[0] == pasto and len(set(ricevuti)) == len(ricevuti)
    assert len(ricevuti) == 12  # l'articolo 1, il campo di applicazione del contratto intero, non si aggiunge
    assert sito.invia(corpo).status_code == 503  # le due chiamate contano come una domanda sola
    assert sito.testo("contratti/lungo.php") == ""  # il testo intero non si scarica
    for sconosciuto in ("altro", "../configurazione", "contratti/lungo"):
        assert sito.invia(corpo | {"contratto": sconosciuto}).status_code == 422
    assert len(ProviderFinto.ricevute) == 2


@pytest.mark.parametrize(
    ("giorno", "usato", "versione"),
    [
        (None, "2026-06-15", "2025-01-01"),  # la domanda non parla di date: vale oggi
        ("2023-12-31", "2023-12-31", "2022-01-01"),
        ("2023-02-30", "2026-06-15", "2025-01-01"),  # una data che non esiste non si usa
        ("ieri", "2026-06-15", "2025-01-01"),
        ("2035-01-01", "2035-01-01", None),  # nessun contratto: non si chiede nemmeno la risposta
    ],
)
def test_il_giorno_viene_dalla_domanda(sito, giorno, usato, versione):
    sito.configura()
    scelta = {"riscritta": "buono pasto", "giorno": giorno, "senza_periodo": "Quant'è il ticket?", "articoli": []}
    ProviderFinto.risposte = [(200, scelta), (200, esito("nessuno", "x", nel_testo=False))]
    assert sito.chiedi().json()["data"] == usato
    indice = ProviderFinto.ricevute[0]["messages"][0]["content"]
    assert indice.startswith('Oggi: 2026-06-15\n\n<indice dal="2022-01-01" al="2024-12-31">')
    risposte = [r["messages"][0]["content"] for r in ProviderFinto.ricevute[1:]]
    assert len(risposte) == (1 if versione else 0)
    for testo in risposte:  # mai articoli di due versioni insieme
        assert f"Giorno a cui si riferisce la domanda: {usato}" in testo
        # Chi risponde non deve leggere "il contratto precedente": ha già davanti gli articoli di allora
        chiesta = "Quanto vale il ticket?" if usato == "2026-06-15" else "Quant'è il ticket?"
        assert testo.endswith(f"<domanda>\n{chiesta}\n</domanda>")
        assert set(re.findall(r'id="[^"@]+@([\d-]+)', testo)) == {versione}


@pytest.mark.parametrize("giorno", ["2029-10-04", "2026-10-04", "2030-03-01", "2028-02-29"])
@pytest.mark.parametrize("anno", ["", " 2023", " del 2023"])
def test_un_giorno_senza_anno_si_legge_come_nell_app(sito, giorno, anno):
    letto = date.fromisoformat(giorno)
    domanda = f"Il {letto.day}° {MESI[letto.month - 1]}{anno} è festivo?"
    sito.configura()
    ProviderFinto.risposte = [
        (200, {"riscritta": "", "giorno": giorno, "senza_periodo": "È festivo?", "articoli": []}),
        (200, esito("nessuno", "x", nel_testo=False)),
    ]
    periodi = [Versione("c", "C", dal, al) for dal, al in periodi_di(CHUNK)]
    usato, chiesta = nel_periodo(
        domanda, RicercaLLM(riscritta="", giorno=letto, senza_periodo="È festivo?"), OGGI, periodi
    )
    assert sito.chiedi(domanda).json()["data"] == str(usato)
    for richiesta in ProviderFinto.ricevute[1:]:
        assert richiesta["messages"][0]["content"].endswith(f"<domanda>\n{chiesta}\n</domanda>")


@pytest.mark.parametrize("senza_periodo", [None, "", " ", 5])
def test_se_manca_la_domanda_senza_periodo_si_usa_quella_scritta(sito, senza_periodo):
    sito.configura()
    scelta = {"riscritta": "", "giorno": "2023-12-31", "senza_periodo": senza_periodo, "articoli": []}
    ProviderFinto.risposte = [(200, scelta), (200, esito("nessuno", "x", nel_testo=False))]
    sito.chiedi()
    assert "<domanda>\nQuanto vale il ticket?\n</domanda>" in ProviderFinto.ricevute[1]["messages"][0]["content"]


@pytest.mark.parametrize(
    ("domanda", "senza_periodo", "va_bene"),
    [
        ("Con il contratto prima di questo quanto era il ticket?", "Quanto è il ticket?", True),
        ("Un quinto livello quanto prendeva nel 2023?", "Quanto prende un quinto livello?", True),
        ("Nel vecchio contratto dovevano pagarmi 20 ore?", "Devono pagarmi 20 ore?", True),
        ("Com'era il ticket con il contratto precedente?", "Quanto vale il ticket?", True),
        ("Nel 2023 potevo lasciare il lavoro se volevo?", "Posso lasciare il lavoro se voglio?", True),
        # Qui "ticket" è diventato un'altra cosa: si risponderebbe a una domanda che nessuno ha fatto
        ("Con il contratto prima di questo quanto era il ticket?", "Qual è il contributo sanitario (ticket)?", False),
        ("Con tre anni quanto preavviso davo nel 2023?", "Con 5 anni quanto preavviso do?", False),
    ],
)
def test_togliendo_il_periodo_non_si_cambia_la_domanda(sito, domanda, senza_periodo, va_bene):
    assert stesse_parole(senza_periodo, domanda) is va_bene  # l'app decide allo stesso modo
    sito.configura()
    scelta = {"riscritta": "", "giorno": "2023-12-31", "senza_periodo": senza_periodo, "articoli": []}
    ProviderFinto.risposte = [(200, scelta), (200, esito("nessuno", "x", nel_testo=False))]
    sito.chiedi(domanda)
    chiesta = senza_periodo if va_bene else domanda
    assert ProviderFinto.ricevute[1]["messages"][0]["content"].endswith(f"<domanda>\n{chiesta}\n</domanda>")


def test_la_domanda_si_completa_con_la_conversazione(sito):
    sito.configura()
    prima = [{"domanda": f"Domanda {i}?", "risposta": "Vale 8 euro."} for i in range(5)]
    prima.append({"domanda": "Quanto vale il buono pasto?", "risposta": "8 euro.", "giorno": "2025-06-15"})
    completa = "Quanto vale il buono pasto nel 2023?"
    scelta = {"domanda_completa": completa, "riscritta": "", "giorno": "2023-12-31", "articoli": []}
    ProviderFinto.risposte = [(200, scelta), (200, esito("nessuno", "x", nel_testo=False))]
    dati = sito.invia({"domanda": "E nel 2023?", "data": "2026-06-15", "precedenti": prima}).json()
    assert dati["capita"] == completa
    ricerca, risposta = ProviderFinto.ricevute
    assert "domanda_completa" in ricerca["output_config"]["format"]["schema"]["required"]
    messaggio = ricerca["messages"][0]["content"]
    assert "Domanda (contratto in vigore il 15 giugno 2025): Quanto vale il buono pasto?" in messaggio
    assert "Domanda 2?" in messaggio and "Domanda 1?" not in messaggio  # solo gli ultimi quattro scambi
    scambi = [Scambio(s["domanda"], s["risposta"], OGGI.replace(year=2025) if "giorno" in s else None) for s in prima]
    assert componi_chat(scambi) in messaggio  # la stessa conversazione che manda l'app
    assert completa in risposta["messages"][0]["content"] and "Domanda 2?" not in risposta["messages"][0]["content"]


def test_completando_la_domanda_i_verbi_possono_cambiare(sito):
    sito.configura()
    completa = "Se fossi un B2 e volessi dimettermi, quanto preavviso devo dare?"
    ProviderFinto.risposte = [(200, {"domanda_completa": completa}), (200, esito("nessuno", "x", nel_testo=False))]
    prima = [{"domanda": "Voglio dimettermi: che preavviso devo dare?", "risposta": "30 giorni."}]
    dati = sito.invia({"domanda": "E se fossi un B2?", "data": "2026-06-15", "precedenti": prima}).json()
    assert dati["capita"] == completa


@pytest.mark.parametrize("completa", ["Quanto vale il premio fedeltà?", "Quanto valgono 9 buoni?", "", None])
def test_una_domanda_completata_male_non_si_usa(sito, completa):
    sito.configura()
    ProviderFinto.risposte = [(200, {"domanda_completa": completa}), (200, esito("nessuno", "x", nel_testo=False))]
    prima = [{"domanda": "Quanto vale il buono pasto?", "risposta": "8 euro."}]
    dati = sito.invia({"domanda": "E per i part-time?", "data": "2026-06-15", "precedenti": prima}).json()
    assert "capita" not in dati
    assert ProviderFinto.ricevute[1]["messages"][0]["content"].endswith("<domanda>\nE per i part-time?\n</domanda>")


@pytest.fixture
def negozio(sito, tmp_path):
    """Il sito con due contratti veri, qui con il testo di quello inventato."""
    sito.configura()
    (tmp_path / "contratti").mkdir()
    for nome in ("commercio", "domestico"):
        testo = prepara_testo([replace(c, ccnl=nome) for c in CHUNK])
        (tmp_path / "contratti" / f"{nome}.php").write_text(testo, encoding="utf-8", newline="\n")

    def chiedi(domanda: str, scelta: dict[str, Any], **altro: Any) -> dict[str, Any]:
        ProviderFinto.ricevute.clear()
        ProviderFinto.risposte = [(200, scelta), (200, {}), (200, esito("nessuno", "x", nel_testo=False))]
        return sito.invia({"contratto": "da-capire", "domanda": domanda, "data": "2026-06-15"} | altro).json()

    return chiedi


def test_il_contratto_si_capisce_dalla_domanda(negozio):
    scelta = {"contratto": "commercio", "indizio": "lavoro in un negozio"}
    dati = negozio("Lavoro in un  negozio: quante ferie ho?", scelta)
    assert (dati["contratto"], dati["indizio"], dati["risposta"]) == ("commercio", "lavoro in un negozio", NON_LO_SO)
    prima, *altre = ProviderFinto.ricevute
    assert "- domestico: Lavoro domestico: chi lavora in casa" in prima["messages"][0]["content"]
    assert len(altre) == 2 and "commercio:art-" in altre[1]["messages"][0]["content"]


@pytest.mark.parametrize(
    ("contratto", "indizio", "atteso"),
    [
        ("commercio", "sono un commesso", "incerto"),  # parole che la persona non ha scritto
        ("commercio", "lavoro in un neg", "incerto"),  # una parola a metà
        ("commercio", " ", "incerto"),
        ("commercio", None, "incerto"),
        ("incerto", "lavoro in un negozio", "incerto"),
        (None, None, "incerto"),
        ("assente", "negozio", "assente"),
        ("ced", "negozio", "assente"),  # conosciuto, ma il testo non è stato caricato
        ("../istruzioni", "negozio", "assente"),
    ],
)
def test_se_il_contratto_non_e_chiaro_si_chiede(negozio, contratto, indizio, atteso):
    dati = negozio("Lavoro in un negozio: quante ferie ho?", {"contratto": contratto, "indizio": indizio})
    assert dati["contratto"] == atteso and dati["fonti"] == [] and "data" not in dati
    assert len(ProviderFinto.ricevute) == 1  # non si paga una risposta su un contratto tirato a indovinare


@pytest.mark.parametrize(
    ("indizio", "atteso", "mostrato"),
    [
        ("la signora che pulisce casa", "domestico", "signora che pulisce casa"),  # nella domanda è "alla signora"
        ("L'anziano", "domestico", "anziano"),  # nella domanda è "all'anziano"
        ("la signora che stira", "incerto", None),
        ("signora pulisce casa", "incerto", None),  # l'articolo si perdona solo all'inizio
        ("la", "incerto", None),
        ("la ", "incerto", None),
    ],
)
def test_nell_indizio_puo_cambiare_solo_l_articolo_iniziale(negozio, indizio, atteso, mostrato):
    domanda = "Quante ferie spettano alla signora che pulisce casa all'anziano?"
    dati = negozio(domanda, {"contratto": "domestico", "indizio": indizio})
    assert (dati["contratto"], dati.get("indizio")) == (atteso, mostrato)


@pytest.mark.parametrize("attuale", ["", "domestico"])
@pytest.mark.parametrize("prima", [[], [("Faccio la colf: quante ferie ho?", "26 giorni. " * 50)] * 5])
def test_l_app_e_la_demo_chiedono_il_contratto_allo_stesso_modo(negozio, prima, attuale):
    # Le domande di eval/domande-contratto.jsonl misurano così anche l'app: la richiesta è la stessa
    domanda = "Lavoro in un negozio: quante ferie ho?"
    inviati = [{"domanda": d, "risposta": r} for d, r in prima]
    negozio(domanda, {"contratto": "incerto", "indizio": None}, attuale=attuale, precedenti=inviati)
    richiesta = ProviderFinto.ricevute[0]
    messaggio = componi_scelta(domanda, CHI_RIGUARDA, [Scambio(d, r) for d, r in prima], attuale)
    assert richiesta["messages"][0]["content"] == messaggio


def test_la_chat_resta_sul_contratto_finche_non_si_cambia_lavoro(negozio):
    prima = [{"domanda": "Faccio la colf: quante ferie ho?", "risposta": "26 giorni. Lavoro in un negozio."}]
    for incerto in ({"contratto": "incerto", "indizio": None}, {"contratto": "domestico", "indizio": None}):
        dati = negozio("E di prova?", incerto, attuale="domestico", precedenti=prima)
        assert dati["contratto"] == "domestico" and "indizio" not in dati
    cambiato = {"contratto": "commercio", "indizio": "in un negozio"}
    assert negozio("E in un negozio?", cambiato, attuale="domestico", precedenti=prima)["contratto"] == "commercio"
    # L'indizio deve venire dalla persona, non da una risposta
    assert negozio("E di prova?", cambiato, attuale="", precedenti=prima)["contratto"] == "incerto"
    della_colf = {"contratto": "domestico", "indizio": "Faccio la colf"}
    assert negozio("E di prova?", della_colf, attuale="ced", precedenti=prima)["contratto"] == "domestico"


def test_capire_il_contratto_conta_nei_limiti(negozio, tmp_path):
    negozio("Lavoro in un negozio: quante ferie ho?", {"contratto": "commercio", "indizio": "negozio"})
    stato = json.loads((tmp_path / "contatore.php").read_text(encoding="utf-8").split("\n", 1)[1])
    assert stato["oggi"] == 3 and list(stato["persone"].values()) == [1]  # una domanda, tre chiamate


@pytest.mark.parametrize("precedenti", [None, [], "x", [1, {"domanda": "Solo questa?"}]])
def test_senza_conversazione_la_ricerca_resta_quella_di_prima(sito, precedenti):
    sito.configura()
    sito.invia({"domanda": "Quanto vale il ticket?", "data": "2026-06-15", "precedenti": precedenti})
    ricerca = ProviderFinto.ricevute[0]
    assert "conversazione" not in ricerca["messages"][0]["content"]
    assert "domanda_completa" not in json.dumps(ricerca)


@pytest.mark.parametrize(("dedotta", "risposta"), [(True, NON_LO_SO), (False, "Risposta."), (None, "Risposta.")])
def test_una_regola_dedotta_diventa_un_non_lo_so(sito, dedotta, risposta):
    sito.configura()
    ProviderFinto.risposte = [(200, {}), (200, esito(PASTO, TESTI[PASTO], dedotta=dedotta))]
    dati = sito.chiedi().json()
    assert dati["risposta"] == risposta
    assert bool(dati["fonti"]) == (dedotta is not True)
    assert len(ProviderFinto.ricevute) == 2  # non si richiede: la citazione è giusta, manca la regola
    assert "dedotta" in ProviderFinto.ricevute[1]["output_config"]["format"]["schema"]["required"]


def test_con_un_articolo_arriva_il_campo_di_applicazione_del_suo_titolo(sito, tmp_path):
    base = lungo()
    pasto = next(c for c in base if c.articolo == "43")
    campo = replace(pasto, articolo="42bis", rubrica="Campo di applicazione", testo="Escluso chi è assente.")
    del_contratto = replace(campo, articolo="1", testo="Vale per tutti.")
    altrove = replace(campo, articolo="98", titolo="TITOLO XCVIII — ALTRO", testo="Vale altrove.")
    (tmp_path / "contratti").mkdir()
    base = [c for c in base if c.articolo != "1"]
    testo = prepara_testo([*base, del_contratto, campo, altrove])
    (tmp_path / "contratti/lungo.php").write_text(testo, encoding="utf-8", newline="\n")
    sito.configura()
    ProviderFinto.risposte = [(200, {"riscritta": "xyz", "articoli": ["43"]}), (200, esito("nessuno", "x"))]
    sito.invia({"contratto": "lungo", "domanda": "Clausola generica?", "data": "2026-06-15"})
    messaggio = ProviderFinto.ricevute[1]["messages"][0]["content"]
    assert "Escluso chi è assente." in messaggio and "Vale altrove." not in messaggio
    assert "Vale per tutti." not in messaggio  # l'articolo 1 riguarda il contratto intero


def test_al_secondo_tentativo_si_dice_quale_frase_non_coincide(sito):
    sito.configura()
    storpiata = TESTI[PASTO].replace("buono", "bonus", 1)
    assert storpiata != TESTI[PASTO]
    ProviderFinto.risposte = [(200, {}), (200, esito(PASTO, storpiata)), (200, esito(PASTO, TESTI[PASTO]))]
    assert sito.chiedi().json()["risposta"] == "Risposta."
    primo, secondo = (r["messages"][0]["content"] for r in ProviderFinto.ricevute[1:])
    assert storpiata not in primo and secondo == primo + componi_correzione([storpiata])  # come nell'app


@pytest.mark.parametrize(
    "frase",
    [
        "8 euro dal 16/06/2026",
        "8 euro dal 1° luglio 2026.",
        "8 euro dal 15.06.2026",
        "dall'1 marzo 2027",
        "al 1/1/2030",
    ],
)
def test_il_futuro_si_richiede_come_nell_app(sito, frase):
    sito.configura()
    risposta = esito(PASTO, TESTI[PASTO]) | {"risposta": frase}
    ProviderFinto.risposte = [(200, risposta)]
    assert sito.chiedi().json()["risposta"] == frase  # la seconda volta si accetta
    richieste = [r["messages"][0]["content"] for r in ProviderFinto.ricevute[1:]]
    futuro = nomina_il_futuro(RispostaLLM.model_validate(risposta), OGGI)
    assert len(richieste) == 1 + futuro
    assert not futuro or richieste[1] == richieste[0] + componi_futuro(OGGI)


def test_una_riscrittura_sbagliata_non_nasconde_cio_che_dice_la_domanda(sito, tmp_path):
    (tmp_path / "contratti").mkdir()
    (tmp_path / "contratti/lungo.php").write_text(prepara_testo(lungo()), encoding="utf-8", newline="\n")
    sito.configura()
    # Riscritta e articoli scelti parlano d'altro, e da soli riempirebbero tutti i posti
    altro = " ".join(c.testo for c in lungo() if c.articolo not in ("43", "99"))
    scelta = {"riscritta": altro, "articoli": ["1", "30", "40", "60"]}
    ProviderFinto.risposte = [(200, scelta), (200, esito("nessuno", "x", nel_testo=False))]
    sito.invia({"contratto": "lungo", "domanda": "Quanto vale il buono pasto?", "data": "2026-06-15"})
    assert PASTO.replace("servizi-digitali", "lungo") in ProviderFinto.ricevute[1]["messages"][0]["content"]


def test_una_tabella_delle_paghe_ha_il_suo_periodo_nell_indice(sito, tmp_path):
    chunk = lungo()
    tabella = replace(chunk[0], articolo="Tabella A", rubrica="Minimi", valido_al=date(2025, 6, 30))
    (tmp_path / "contratti").mkdir()
    (tmp_path / "contratti/lungo.php").write_text(prepara_testo([*chunk, tabella]), encoding="utf-8", newline="\n")
    sito.configura()
    sito.invia({"contratto": "lungo", "domanda": "Quanto prende un B3?", "data": "2026-06-15"})
    indice = ProviderFinto.ricevute[0]["messages"][0]["content"]
    assert indice.count("<indice dal=") == 1  # la tabella non è una versione del contratto
    assert "Tabella A — Minimi (dal 2025-01-01 al 2025-06-30)" in indice
