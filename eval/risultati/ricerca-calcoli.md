# Ricerca (2026-12-29)

13 domande con risposta. Embedding: `intfloat/multilingual-e5-small`.

| Metodo | recall@1 | recall@3 | recall@5 | recall@8 |
| --- | --- | --- | --- | --- |
| bm25 | 0.77 | 1.00 | 1.00 | 1.00 |
| vettori | 0.92 | 1.00 | 1.00 | 1.00 |
| ibrido | 1.00 | 1.00 | 1.00 | 1.00 |

## Articolo atteso non al primo posto

| Metodo | Domanda | Atteso | Primi tre |
|---|---|---|---|
| bm25 | Mi hanno assunto il 18 settembre 2025: settembre conta per le ferie? | art-30@2025 | art-2@2025, art-30@2025, art-32@2025 |
| bm25 | Assunto il 20 gennaio 2026, lavoro cinque giorni a settimana: quante ferie avrò maturato al 31 maggio 2026? | art-30@2025 | art-20@2025, art-30@2025, art-2@2025 |
| bm25 | Un D1 che si dimette quanto preavviso deve dare? | art-60@2025 | art-10@2025, art-60@2025, art-40@2025 |
| vettori | Sono stato assunto il 16 aprile 2026, aprile vale come mese per le ferie? | art-30@2025 | art-40@2025, art-30@2025, art-22@2025 |
