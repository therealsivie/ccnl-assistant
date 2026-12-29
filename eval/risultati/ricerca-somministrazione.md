# Ricerca (2026-12-29)

15 domande con risposta. Embedding: `intfloat/multilingual-e5-small`.

| Metodo | recall@1 | recall@3 | recall@5 | recall@8 |
| --- | --- | --- | --- | --- |
| bm25 | 0.80 | 0.93 | 0.93 | 0.93 |
| vettori | 1.00 | 1.00 | 1.00 | 1.00 |
| ibrido | 0.87 | 1.00 | 1.00 | 1.00 |

## Articolo atteso non al primo posto

| Metodo | Domanda | Atteso | Primi tre |
|---|---|---|---|
| bm25 | Quante volte possono prorogarmi lo stesso contratto? | art-22@2025 | art-12@2025, art-11@2025, art-51@2025 |
| bm25 | Sono in disponibilità e mi sposo: quanti giorni ho? | art-32sexies@2025 | art-34@2025, art-32sexies@2025, art-37@2025 |
| bm25 | In un MOG quante ore mi devono pagare come minimo? | art-51@2025 | art-51bis@2025, art-51@2025, art-51@2025 |
| ibrido | Quante volte possono prorogarmi lo stesso contratto? | art-22@2025 | art-35@2025, art-12@2025, art-22@2025 |
| ibrido | In un MOG quante ore mi devono pagare come minimo? | art-51@2025 | art-51bis@2025, art-51@2025, art-51@2025 |
