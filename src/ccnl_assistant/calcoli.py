"""I calcoli li fa il codice: l'LLM legge i numeri nel contratto e nella domanda, qui si decide il risultato."""

import calendar
import re
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field

MESI = [
    "gennaio",
    "febbraio",
    "marzo",
    "aprile",
    "maggio",
    "giugno",
    "luglio",
    "agosto",
    "settembre",
    "ottobre",
    "novembre",
    "dicembre",
]


class Soglia(BaseModel):
    giorni: int = Field(description="Quanti giorni servono perché una frazione di mese conti come mese intero")
    compresa: bool = Field(description='true se il testo dice "almeno" o "superiore o uguale", false se "superiore"')


class FrazioneMese(BaseModel):
    """Stabilire se il mese in cui si è stati assunti, o si è cessati, conta come mese intero."""

    tipo: Literal["frazione_mese"]
    evento: Literal["assunzione", "cessazione"]
    data: date = Field(description="Primo giorno di lavoro se assunzione, ultimo giorno se cessazione")
    soglia: Soglia


class FerieMaturate(BaseModel):
    """Quanti giorni di ferie si maturano tra due date, a dodicesimi."""

    tipo: Literal["ferie_maturate"]
    dal: date
    al: date
    giorni_annui: int = Field(description="Giorni di ferie per un anno intero nella situazione di chi chiede")
    soglia: Soglia


class Decorrenza(BaseModel):
    dal: date
    importo: str = Field(description='Copiato dal testo, es. "1.774,51 euro"')


class ImportoNelTempo(BaseModel):
    """Un importo che il contratto fissa a partire da una o più date.

    Solo se la risposta è l'importo così com'è: non se va moltiplicato, sommato o diviso.
    """

    tipo: Literal["importo_nel_tempo"]
    voce: str = Field(description='Che cos\'è, es. "Paga base del livello IV"')
    decorrenze: list[Decorrenza] = Field(description="Tutte le date con il loro importo, anche quelle future")


CasoRecesso = Literal["dimissioni", "licenziamento"]

# Ogni contratto lo scrive a modo suo: "dimissioni", "recesso del lavoratore", "recesso da parte dell'azienda"...
_RECESSO_DI = r"recesso (?:da parte )?(?:del |dell['’]\s?|della )"
FORME_RECESSO: dict[CasoRecesso, str] = {
    "dimissioni": rf"dimission|dimett|{_RECESSO_DI}(?:lavorat|dipendent|prestator)",
    "licenziamento": rf"licenzia|{_RECESSO_DI}(?:datore|aziend|impres)",
}


class PreavvisoRidotto(BaseModel):
    """Un preavviso, quando il contratto ne prevede la riduzione della metà in certi casi."""

    tipo: Literal["preavviso_ridotto"]
    caso: CasoRecesso = Field(
        description="Come finisce il rapporto nella domanda: dimissioni se se ne va il lavoratore, licenziamento se "
        "lo decide l'azienda. Se la domanda non lo dice, non usare questo calcolo"
    )
    giorni_interi: int = Field(description="I giorni prima della riduzione")
    regola: str = Field(description="La frase che prevede la riduzione della metà, copiata alla lettera dall'articolo")


Calcolo = FrazioneMese | FerieMaturate | ImportoNelTempo | PreavvisoRidotto


def esegui(calcolo: Calcolo, giorno: date) -> str | None:
    """La risposta in parole. None se il calcolo non dà una risposta, per esempio se nessun importo è in vigore."""
    match calcolo:
        case FrazioneMese():
            return _frazione_mese(calcolo)
        case FerieMaturate():
            return _ferie_maturate(calcolo)
        case ImportoNelTempo():
            return _importo(calcolo, giorno)
        case PreavvisoRidotto(giorni_interi=n, caso=caso):
            if caso in casi_previsti(calcolo.regola):
                return f"Il preavviso è di {numero(n / 2)} giorni: {n} ridotti della metà."
            return f"Il preavviso è di {n} giorni: la riduzione della metà non vale in caso di {caso}."


def numeri_dal_contratto(calcolo: Calcolo) -> list[str]:
    """I valori che devono comparire nell'articolo citato: se mancano, l'LLM li ha inventati."""
    match calcolo:
        case FrazioneMese(soglia=s):
            return [str(s.giorni)]
        case FerieMaturate(soglia=s, giorni_annui=n):
            return [str(s.giorni), str(n)]
        case ImportoNelTempo(decorrenze=d):
            return [x.importo for x in d]
        case PreavvisoRidotto(giorni_interi=n):
            return [str(n)]


def regola_dal_contratto(calcolo: Calcolo) -> str | None:
    """La frase che autorizza il calcolo, da ritrovare nell'articolo.

    Un conto esatto su una regola inventata resta sbagliato.
    """
    return calcolo.regola if isinstance(calcolo, PreavvisoRidotto) else None


def casi_previsti(regola: str) -> set[CasoRecesso]:
    """Per quali casi vale la riduzione, letto dalla frase del contratto. Vuoto se la frase non lo dice."""
    return {caso for caso, forme in FORME_RECESSO.items() if re.search(forme, regola, re.IGNORECASE)}


def dimezza(regola: str) -> bool:
    """Vero se la frase parla davvero di una riduzione della metà."""
    return re.search(r"\bmetà\b|dimezza|\b50 ?%|\b(?:50|cinquanta) per cento", regola, re.IGNORECASE) is not None


def giorni_nel_mese(anno: int, mese: int, dal: date, al: date) -> int:
    """Quanti giorni di quel mese cadono tra le due date, estremi compresi."""
    primo, ultimo = date(anno, mese, 1), date(anno, mese, calendar.monthrange(anno, mese)[1])
    return max(0, (min(al, ultimo) - max(dal, primo)).days + 1)


def mese_conta(giorni: int, anno: int, mese: int, soglia: Soglia) -> bool:
    if giorni == calendar.monthrange(anno, mese)[1]:
        return True
    return giorni >= soglia.giorni if soglia.compresa else giorni > soglia.giorni


def mesi_maturati(dal: date, al: date, soglia: Soglia) -> int:
    mesi = range(dal.year * 12 + dal.month - 1, al.year * 12 + al.month)
    anni_mesi = [(m // 12, m % 12 + 1) for m in mesi]
    return sum(mese_conta(giorni_nel_mese(a, m, dal, al), a, m, soglia) for a, m in anni_mesi)


def _frazione_mese(c: FrazioneMese) -> str:
    anno, mese = c.data.year, c.data.month
    fine_mese = date(anno, mese, calendar.monthrange(anno, mese)[1])
    dal, al = (c.data, fine_mese) if c.evento == "assunzione" else (date(anno, mese, 1), c.data)
    giorni = giorni_nel_mese(anno, mese, dal, al)
    inizio = "Sì, {} conta" if mese_conta(giorni, anno, mese, c.soglia) else "No, {} non conta"
    return (
        f"{inizio.format(MESI[mese - 1])} come mese intero: dal {dal.day} al {al.day} sono {giorni} giorni "
        f"e il contratto richiede {_richiesti(c.soglia)} giorni."
    )


def _ferie_maturate(c: FerieMaturate) -> str | None:
    if c.al < c.dal:
        return None
    mesi = mesi_maturati(c.dal, c.al, c.soglia)
    return (
        f"Dal {data(c.dal)} al {data(c.al)} maturi {numero(c.giorni_annui * mesi / 12)} giorni di ferie: "
        f"{mesi} mesi su 12, con {c.giorni_annui} giorni all'anno. "
        f"Una frazione di mese conta come mese intero se ha {_richiesti(c.soglia)} giorni."
    )


def _importo(c: ImportoNelTempo, giorno: date) -> str | None:
    in_vigore = [d for d in c.decorrenze if d.dal <= giorno]
    if not in_vigore:
        return None
    attuale = max(in_vigore, key=lambda d: d.dal)
    return f"{c.voce}: {attuale.importo}, importo in vigore dal {data(attuale.dal)}."


def _richiesti(soglia: Soglia) -> str:
    return f"almeno {soglia.giorni}" if soglia.compresa else f"più di {soglia.giorni}"


def data(d: date) -> str:
    return f"{d.day} {MESI[d.month - 1]} {d.year}"


def numero(x: float) -> str:
    """7.333 -> "7,33", 13.0 -> "13"."""
    return f"{x:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def in_lettere(n: int) -> str:
    """Da 0 a 999, come nei contratti: 26 -> "ventisei"."""
    unita = [
        "zero",
        "uno",
        "due",
        "tre",
        "quattro",
        "cinque",
        "sei",
        "sette",
        "otto",
        "nove",
        "dieci",
        "undici",
        "dodici",
        "tredici",
        "quattordici",
        "quindici",
        "sedici",
        "diciassette",
        "diciotto",
        "diciannove",
    ]
    decine = ["venti", "trenta", "quaranta", "cinquanta", "sessanta", "settanta", "ottanta", "novanta"]
    if n < 20:
        return unita[n]
    if n < 100:
        base, resto = decine[n // 10 - 2], n % 10
        return base if not resto else (base[:-1] if resto in (1, 8) else base) + unita[resto]
    centinaia, resto = divmod(n, 100)
    return ("" if centinaia == 1 else unita[centinaia]) + "cento" + (in_lettere(resto) if resto else "")


def parole(testo: str) -> str:
    """Solo parole e numeri, minuscoli e separati da uno spazio: così punteggiatura e a capo non contano."""
    return f" {' '.join(re.findall(r'\w+', testo.lower()))} "


def compare(valore: str, testo: str) -> bool:
    """Vero se il valore è nel testo, in cifre o in lettere.

    Valuta e punto delle migliaia non contano: l'LLM scrive "1.649,30 euro", la tabella "€ 1649,30".
    """
    valore = re.sub(r"€|\beuro\b", "", valore, flags=re.IGNORECASE).strip()
    if not valore:
        return False
    if re.fullmatch(r"\d[\d.,]*", valore):
        migliaia = r"(?<=\d)\.(?=\d{3}(?!\d))"
        valore, testo = re.sub(migliaia, "", valore), re.sub(migliaia, "", testo)
        # Il numero intero: "649,30" non è in "11.649,30"
        if re.search(rf"(?<!\d)(?<!\d[.,]){re.escape(valore)}(?![.,]?\d)", testo):
            return True
        return valore.isdigit() and int(valore) < 1000 and parole(in_lettere(int(valore))) in parole(testo)
    return parole(valore) in parole(testo)
