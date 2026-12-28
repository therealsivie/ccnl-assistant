# Ricerca (2026-12-28)

18 domande con risposta. Embedding: `intfloat/multilingual-e5-small`.

| Metodo | recall@1 | recall@3 | recall@5 |
| --- | --- | --- | --- |
| bm25 | 0.67 | 0.83 | 0.89 |
| vettori | 0.72 | 0.94 | 0.94 |
| ibrido | 0.67 | 0.83 | 0.94 |

## Articolo atteso non al primo posto

| Metodo | Domanda | Atteso | Primi tre |
|---|---|---|---|
| bm25 | Quanto prende di base un quinto livello? | art-172@2025 | art-2@2025, art-172@2025, art-14@2025 |
| bm25 | Quanti giorni di vacanza ho all'anno? | art-130@2025 | art-193@2025, art-188@2025, art-43@2025 |
| bm25 | Mi sposo: quanti giorni posso stare a casa? | art-121@2025 | art-103@2025, art-124@2025, art-87@2025 |
| bm25 | Quante ore di permesso retribuito ci sono in un anno, in totale? | art-119@2025 | art-123@2025, art-98@2025, art-119@2025 |
| bm25 | Sono un quarto livello da tre anni e voglio licenziarmi: quanto preavviso devo dare? | art-193@2025 | art-188@2025, art-4@2025, art-195@2025 |
| bm25 | Un secondo livello con sei anni di anzianità viene licenziato: quanto preavviso gli spetta? | art-188@2025 | art-166@2025, art-194@2025, art-188@2025 |
| vettori | Qual era la paga base di un terzo livello? | art-172@2022 | art-2@2022, art-2@2022, art-172@2022 |
| vettori | Quanti giorni di vacanza ho all'anno? | art-130@2025 | art-96@2025, art-130@2025, art-43@2025 |
| vettori | Sono un quarto livello da tre anni e voglio licenziarmi: quanto preavviso devo dare? | art-193@2025 | art-188@2025, art-194@2025, art-193@2025 |
| vettori | Un secondo livello con sei anni di anzianità viene licenziato: quanto preavviso gli spetta? | art-188@2025 | art-194@2025, art-70@2025, art-188@2025 |
| vettori | Per quanto tempo di malattia mi tengono il posto? | art-144@2025 | art-101@2025, art-151@2025, art-92@2025 |
| ibrido | Quanti giorni di vacanza ho all'anno? | art-130@2025 | art-43@2025, art-188@2025, art-193@2025 |
| ibrido | Mi sposo: quanti giorni posso stare a casa? | art-121@2025 | art-125@2025, art-54bis@2025, art-154@2025 |
| ibrido | Quante ore di permesso retribuito ci sono in un anno, in totale? | art-119@2025 | art-123@2025, art-119@2025, art-98@2025 |
| ibrido | Sono un quarto livello da tre anni e voglio licenziarmi: quanto preavviso devo dare? | art-193@2025 | art-188@2025, art-193@2025, art-194@2025 |
| ibrido | Un secondo livello con sei anni di anzianità viene licenziato: quanto preavviso gli spetta? | art-188@2025 | art-194@2025, art-188@2025, art-193@2025 |
| ibrido | Per quanto tempo di malattia mi tengono il posto? | art-144@2025 | art-151@2025, art-101@2025, art-145@2025 |
