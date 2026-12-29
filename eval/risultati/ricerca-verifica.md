# Ricerca (2026-12-29)

16 domande con risposta. Embedding: `intfloat/multilingual-e5-small`.

| Metodo | recall@1 | recall@3 | recall@5 | recall@8 |
| --- | --- | --- | --- | --- |
| bm25 | 0.38 | 0.75 | 0.88 | 0.94 |
| vettori | 0.81 | 0.94 | 0.94 | 1.00 |
| ibrido | 0.56 | 0.88 | 0.88 | 1.00 |

## Articolo atteso non al primo posto

| Metodo | Domanda | Atteso | Primi tre |
|---|---|---|---|
| bm25 | Dopo sei anni nella stessa ditta quanto prende in più al mese un C3? | art-41@2025 | art-2@2025, art-10@2025, art-30@2025 |
| bm25 | Ho lavorato dal 1 al 14 aprile e poi sono andato via: aprile conta per le ferie? | art-30@2025 | art-22@2025, art-30@2025, art-10@2025 |
| bm25 | Qual è la paga base di un A2? | art-40@2025 | art-60@2025, art-40@2025, art-10@2025 |
| bm25 | Se l'azienda licenzia un B2 quanto preavviso deve dare? | art-60@2025 | art-10@2025, art-60@2025, art-41@2025 |
| bm25 | Lavoro mezza giornata da 5 ore: ho diritto al ticket per il pranzo? | art-43@2025 | art-50@2025, art-43@2025, art-21@2025 |
| bm25 | Il ticket mi spetta anche nei giorni in cui lavoro da casa? | art-43@2025 | art-60@2025, art-30@2025, art-43@2025 |
| bm25 | Lavoro da casa solo cinque giorni al mese: mi rimborsano internet? | art-50@2025 | art-30@2025, art-20@2025, art-60@2025 |
| bm25 | Fino a quando dura il contratto attuale? | art-2@2025 | art-61@2025, art-1@2025, art-2@2025 |
| bm25 | Il ticket mi spettava anche nei giorni in cui lavoravo da casa? | art-43@2022 | art-30@2022, art-32@2022, art-60@2022 |
| bm25 | Quanto prendeva almeno un A1? | art-40@2022 | art-11@2022, art-43@2022, art-2@2022 |
| vettori | Dopo sei anni nella stessa ditta quanto prende in più al mese un C3? | art-41@2025 | art-42@2025, art-11@2025, art-10@2025 |
| vettori | Qual è la paga base di un A2? | art-40@2025 | art-11@2025, art-10@2025, art-40@2025 |
| vettori | Il ticket mi spetta anche nei giorni in cui lavoro da casa? | art-43@2025 | art-50@2025, art-43@2025, art-21@2025 |
| ibrido | Dopo sei anni nella stessa ditta quanto prende in più al mese un C3? | art-41@2025 | art-10@2025, art-42@2025, art-2@2025 |
| ibrido | Ho lavorato dal 1 al 14 aprile e poi sono andato via: aprile conta per le ferie? | art-30@2025 | art-22@2025, art-30@2025, art-32@2025 |
| ibrido | Qual è la paga base di un A2? | art-40@2025 | art-10@2025, art-40@2025, art-60@2025 |
| ibrido | Se l'azienda licenzia un B2 quanto preavviso deve dare? | art-60@2025 | art-10@2025, art-60@2025, art-50@2025 |
| ibrido | Lavoro da casa solo cinque giorni al mese: mi rimborsano internet? | art-50@2025 | art-30@2025, art-20@2025, art-50@2025 |
| ibrido | Il ticket mi spettava anche nei giorni in cui lavoravo da casa? | art-43@2022 | art-32@2022, art-30@2022, art-42@2022 |
| ibrido | Quanto prendeva almeno un A1? | art-40@2022 | art-11@2022, art-40@2022, art-60@2022 |
