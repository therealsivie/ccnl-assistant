"""Citazioni che saltano righe di un elenco o di una tabella: il titolo e la riga che serve, senza quelle in mezzo.

Le stesse righe si ripetono sotto titoli diversi ("Gruppo C: 20 giorni" fino a cinque anni, 30 oltre). Quindi si può
saltare solo una riga dello stesso gruppo: se in mezzo c'è un altro titolo, la citazione resta sbagliata.
"""

import re

LETTERA = re.compile(r"\s*\(?(?:\d{1,2}|[a-z]{1,2})\)", re.IGNORECASE)  # "a) ...", "2) ..."


def _parole(testo: str) -> list[str]:
    return re.findall(r"\w+", testo.lower())


def _celle(riga: str) -> list[str]:
    """Le celle di una riga di tabella, vuota se non lo è."""
    return [c.strip() for c in riga.strip().strip("|").split("|")] if riga.strip().startswith("|") else []


def _e_titolo(righe: list[str], i: int) -> bool:
    """Vero se la riga apre un gruppo: intestazione di tabella, riga con solo la prima cella, o due punti finali."""
    celle = _celle(righe[i])
    if not celle:
        return righe[i].rstrip().endswith(":")
    intestazione = i + 1 < len(righe) and not _parole(righe[i + 1])  # sotto c'è "| --- | --- |"
    return intestazione or not any(celle[1:]) or celle[0].endswith(":")


def si_puo_saltare(righe: list[str], i: int, arrivo: int) -> bool:
    """Vero se la riga i appartiene allo stesso gruppo di quella di arrivo."""
    celle, celle_arrivo = _celle(righe[i]), _celle(righe[arrivo])
    if celle_arrivo:
        if len(celle) != len(celle_arrivo) or not any(celle):  # una riga vuota apre un'altra tabella
            return False
        if not _parole(righe[i]):  # "| --- | --- |" sotto l'intestazione
            return True
        if celle[0] and celle[0] == celle_arrivo[0]:  # due righe con la stessa etichetta: non si sa quale vale
            return False
        # Prima cella vuota: vale il titolo scritto più su, e una prima cella piena ne aprirebbe un altro
        return not _e_titolo(righe, i) and (bool(celle_arrivo[0]) or not celle[0])
    # Fuori dalle tabelle: una voce che finisce con ";", scritta come quella di arrivo (con o senza lettera)
    stesso_tipo = bool(LETTERA.match(righe[i])) == bool(LETTERA.match(righe[arrivo]))
    return not celle and righe[i].rstrip().endswith(";") and stesso_tipo


def _segui(copiate: list[str], righe: list[str], i: int, inizio: int = 0) -> str | None:
    """Il testo del contratto che dà tutte le parole copiate, partendo dalla parola "inizio" della riga i."""
    trovate = list(re.finditer(r"\w+", righe[i]))[inizio:]
    parole = [m.group().lower() for m in trovate]
    riga = righe[i][trovate[0].start() if inizio else 0 :].strip()
    if copiate == parole:
        return riga
    uscite = [(parole, riga)]
    prima_cella = next(iter(_celle(righe[i])), "")
    if inizio == 0 and _parole(prima_cella) not in ([], parole):
        uscite.append((_parole(prima_cella), prima_cella))  # il titolo può stare accanto alla prima riga del gruppo
    for lette, pezzo in uscite:
        resto = copiate[len(lette) :]
        if copiate[: len(lette)] != lette:
            continue
        for j in range(i + 1, len(righe)):
            if _parole(righe[j])[:1] != resto[:1] or not all(si_puo_saltare(righe, k, j) for k in range(i + 1, j)):
                continue
            if seguito := _segui(resto, righe, j):
                taglio = pezzo != riga or any(_parole(r) for r in righe[i + 1 : j])
                return f"{pezzo.rstrip(' |')} [...] {seguito.lstrip(' |')}" if taglio else f"{pezzo}\n{seguito}"
    return None


def con_righe_saltate(passaggio: str, testo: str) -> str | None:
    """Il passaggio con "[...]" dove mancano righe, o None se non c'è o se unisce righe di gruppi diversi."""
    copiate, righe = _parole(passaggio), [r for r in testo.splitlines() if r.strip()]
    for i, riga in enumerate(righe):
        for inizio, parola in enumerate(_parole(riga)):
            if [parola] == copiate[:1] and (trovato := _segui(copiate, righe, i, inizio)):
                return trovato
    return None
