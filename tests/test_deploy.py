"""Lo script che pubblica la demo sul sito: chi può usarlo e che cosa non deve mai toccare."""

import hashlib
import hmac
import io
import shutil
import socket
import subprocess
import time
import zipfile
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import httpx2
import pytest

DEPLOY = Path(__file__).parents[1] / "demo/_deploy"
PHP = shutil.which("php")
pytestmark = pytest.mark.skipif(PHP is None, reason="serve PHP")

SEGRETO = "s" * 64
DEMO = {
    "index.html": "nuova",
    "llm/chiedi.php": "<?php // nuovo",
    "_deploy/hook.php": (DEPLOY / "hook.php").read_text("utf-8"),
}
# Esistono solo sul server: perderli vorrebbe dire ricaricarli a mano
SOLO_SUL_SERVER = ["dati-reali.js", "llm/contratti/ced.php", "llm/configurazione.php", "llm/contatore.php"]


def con_zip() -> list[str]:
    """Su Windows l'estensione zip di PHP c'è ma va accesa."""
    moduli = subprocess.run([str(PHP), "-m"], capture_output=True, text=True, check=True).stdout.split()
    if "zip" in moduli:
        return []
    return ["-d", f"extension_dir={Path(str(PHP)).resolve().parent / 'ext'}", "-d", "extension=zip"]


def archivio(file: dict[str, str]) -> bytes:
    memoria = io.BytesIO()
    with zipfile.ZipFile(memoria, "w") as z:
        for nome, testo in file.items():
            z.writestr(nome, testo)
    return memoria.getvalue()


@pytest.fixture(scope="module")
def server(tmp_path_factory: pytest.TempPathFactory) -> Iterator[tuple[Path, httpx2.Client]]:
    cartella = tmp_path_factory.mktemp("sito")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        porta = s.getsockname()[1]
    comando = [str(PHP), *con_zip(), "-S", f"127.0.0.1:{porta}", "-t", str(cartella)]
    processo = subprocess.Popen(comando, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with httpx2.Client(base_url=f"http://127.0.0.1:{porta}", timeout=10) as client:
        for _ in range(100):
            try:
                client.get("/")
                break
            except httpx2.TransportError:
                time.sleep(0.05)
        yield cartella, client
    processo.terminate()
    processo.wait()


class Sito:
    def __init__(self, cartella: Path, client: httpx2.Client) -> None:
        self.cartella, self.client = cartella / "ccnl", client
        shutil.rmtree(self.cartella, ignore_errors=True)
        for nome in ("index.html", *SOLO_SUL_SERVER):
            self.scrivi(nome, "vecchio")
        self.scrivi("_deploy/config.php", f"<?php return ['secret' => '{SEGRETO}'];")
        shutil.copy(DEPLOY / "hook.php", self.cartella / "_deploy")
        (cartella / "fuori.txt").write_text("vecchio")

    def scrivi(self, nome: str, testo: str) -> None:
        (self.cartella / nome).parent.mkdir(parents=True, exist_ok=True)
        (self.cartella / nome).write_text(testo, encoding="utf-8")

    def leggi(self, nome: str) -> str:
        return (self.cartella / nome).read_text(encoding="utf-8")

    def richiesta(self, file: dict[str, str], segreto: str = SEGRETO, eta: int = 0) -> dict[str, Any]:
        zip_ = archivio(file)
        ora, commit = str(int(time.time()) - eta), "a" * 40
        firmato = f"{ora}.{commit}.{hashlib.sha256(zip_).hexdigest()}".encode()
        firma = hmac.new(segreto.encode(), firmato, hashlib.sha256).hexdigest()
        testate = {"X-Deploy-Timestamp": ora, "X-Deploy-Commit": commit, "X-Deploy-Signature": firma}
        return {"content": zip_, "headers": testate}

    def manda(self, richiesta: dict[str, Any]) -> httpx2.Response:
        return self.client.post("/ccnl/_deploy/hook.php", **richiesta)


@pytest.fixture
def sito(server: tuple[Path, httpx2.Client]) -> Sito:
    return Sito(*server)


def test_pubblica_solo_i_file_cambiati_e_toglie_quelli_spariti(sito: Sito):
    dati = sito.manda(sito.richiesta(DEMO | {"tema.js": "x"})).json()
    assert sorted(dati["scritti"]) == ["index.html", "llm/chiedi.php", "tema.js"]
    assert sito.leggi("index.html") == "nuova"
    dati = sito.manda(sito.richiesta(DEMO | {"index.html": "nuovissima"})).json()
    assert (dati["scritti"], dati["cancellati"]) == (["index.html"], ["tema.js"])
    assert not (sito.cartella / "tema.js").exists()


def test_i_file_che_vivono_solo_sul_server_non_si_toccano(sito: Sito):
    intrusi = [*SOLO_SUL_SERVER, "_deploy/config.php", "_deploy/state/firme.json", "../fuori.txt", "./dati-reali.js"]
    intrusi += ["llm//contratti/ced.php", "LLM/Contratti/ced.php"]
    dati = sito.manda(sito.richiesta(DEMO | dict.fromkeys(intrusi, "intruso"))).json()
    assert dati["ok"] and sorted(dati["scartati"]) == sorted(intrusi)
    assert sito.manda(sito.richiesta(DEMO | {"tema.js": "x"})).json()["cancellati"] == []
    assert {sito.leggi(n) for n in SOLO_SUL_SERVER} == {"vecchio"}
    assert SEGRETO in sito.leggi("_deploy/config.php")
    assert (sito.cartella.parent / "fuori.txt").read_text() == "vecchio"


def test_rifiuta_chi_non_ha_il_segreto(sito: Sito):
    assert sito.client.get("/ccnl/_deploy/hook.php").status_code == 405
    assert sito.manda({"content": archivio(DEMO)}).status_code == 400
    assert sito.manda(sito.richiesta(DEMO, segreto="x" * 64)).status_code == 401
    assert sito.manda(sito.richiesta(DEMO, eta=600)).status_code == 401
    cambiata = sito.richiesta(DEMO) | {"content": archivio(DEMO | {"index.html": "altra"})}
    assert sito.manda(cambiata).status_code == 401
    assert sito.leggi("index.html") == "vecchio"


def test_la_stessa_richiesta_vale_una_volta(sito: Sito):
    richiesta = sito.richiesta(DEMO)
    assert [sito.manda(richiesta).status_code for _ in range(2)] == [200, 401]


def test_un_archivio_sbagliato_non_cambia_niente(sito: Sito):
    assert sito.manda(sito.richiesta({"index.html": "altro sito"})).status_code == 500
    assert sito.leggi("index.html") == "vecchio"


def test_senza_segreto_sul_server_e_spento(sito: Sito):
    sito.scrivi("_deploy/config.php", "<?php return ['secret' => ''];")
    assert sito.manda(sito.richiesta(DEMO, segreto="")).status_code == 503
