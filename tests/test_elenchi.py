import pytest

from ccnl_assistant.elenchi import con_righe_saltate

ELENCO = """I termini sono i seguenti:
1) Fino a cinque anni:
Gruppo A: 60 giorni;
Gruppo B: 30 giorni;
Gruppo C: 20 giorni.
2) Oltre cinque anni:
Gruppo A: 90 giorni;
Gruppo B: 45 giorni;
Gruppo C: 30 giorni."""
# Il titolo del gruppo è una riga con solo la prima cella
TABELLA = """| a) fino a cinque anni: |  |
| --- | --- |
| Quadri | 60 giorni |
| V e VI | 20 giorni |
| Oltre cinque anni |  |
| Quadri | 90 giorni |
| V e VI | 30 giorni |"""
# Il titolo del gruppo è nella prima cella della sua prima riga
CELLE = """|  |  |  |
| --- | --- | --- |
| Fino a cinque anni | Quadri | 60 giorni |
|  | 3 e 4 | 30 giorni |
|  | 5 e 6 | 20 giorni |
| Oltre cinque anni | Quadri | 90 giorni |
|  | 3 e 4 | 45 giorni |
|  | 5 e 6 | 30 giorni |"""
PAGHE = """| Livello | 2025 | 2026 |
| --- | --- | --- |
| I | 46 | 109 |
| IV | 30 | 70 |
| Operatori di vendita |  |  |
| I categoria | 28 | 66 |

| Livello | 2027 | 2028 |
| --- | --- | --- |
| V | 27 | 63 |"""
DOPPIE = """| Durata della prova: |  |
| --- | --- |
| Secondo livello | 60 giorni |
| Secondo livello | 45 giorni |"""
LETTERE = """Spettano i seguenti permessi:
a) matrimonio: 15 giorni;
b) lutto: 3 giorni;
c) esami: 5 giorni."""


@pytest.mark.parametrize(
    ("testo", "copiato", "mostrato"),
    [
        (ELENCO, "1) Fino a cinque anni: Gruppo C: 20 giorni", "1) Fino a cinque anni: [...] Gruppo C: 20 giorni."),
        (ELENCO, "2) Oltre cinque anni: Gruppo C: 30 giorni", "2) Oltre cinque anni: [...] Gruppo C: 30 giorni."),
        (
            TABELLA,
            "a) fino a cinque anni: V e VI 20 giorni",
            "| a) fino a cinque anni: [...] V e VI | 20 giorni |",
        ),
        (CELLE, "Oltre cinque anni | 5 e 6 | 30 giorni", "Oltre cinque anni [...] 5 e 6 | 30 giorni |"),
        (PAGHE, "Livello | 2025 | 2026 | IV | 30 | 70", "| Livello | 2025 | 2026 [...] IV | 30 | 70 |"),
        (LETTERE, "i seguenti permessi: c) esami: 5 giorni", "i seguenti permessi: [...] c) esami: 5 giorni."),
    ],
)
def test_si_possono_saltare_righe_dello_stesso_gruppo(testo, copiato, mostrato):
    assert con_righe_saltate(copiato, testo) == mostrato


@pytest.mark.parametrize(
    ("testo", "copiato"),
    [
        (ELENCO, "1) Fino a cinque anni: Gruppo C: 30 giorni"),  # la riga è del gruppo 2
        (ELENCO, "1) Fino a cinque anni: Gruppo A: 90 giorni"),
        (ELENCO, "I termini sono i seguenti: Gruppo C: 20 giorni"),  # nasconde da quando vale
        (ELENCO, "2) Oltre cinque anni: Gruppo C: 20 giorni"),  # all'indietro
        (ELENCO, "1) Fino a cinque anni: Gruppo C: 25 giorni"),  # numero inventato
        (ELENCO, "1) Fino a cinque anni: 20 giorni"),  # righe a metà
        (TABELLA, "a) fino a cinque anni: V e VI 30 giorni"),
        (TABELLA, "a) fino a cinque anni: Quadri 90 giorni"),
        (CELLE, "Fino a cinque anni | 5 e 6 | 30 giorni"),
        (CELLE, "Fino a cinque anni | Quadri | 60 giorni | 5 e 6 | 30 giorni"),
        (PAGHE, "Livello | 2025 | 2026 | I categoria | 28 | 66"),  # nasconde "Operatori di vendita"
        (PAGHE, "Livello | 2025 | 2026 | V | 27 | 63"),  # un'altra tabella, con altre date
        (DOPPIE, "Durata della prova: Secondo livello | 45 giorni"),  # nasconde che ce n'è un'altra da 60
        (ELENCO, ""),
    ],
)
def test_un_titolo_non_si_unisce_alla_riga_di_un_altro_gruppo(testo, copiato):
    assert con_righe_saltate(copiato, testo) is None
