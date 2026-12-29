# Ricerca (2026-12-29)

16 domande con risposta. Embedding: `intfloat/multilingual-e5-small`.

| Metodo | recall@1 | recall@3 | recall@5 | recall@8 |
| --- | --- | --- | --- | --- |
| bm25 | 0.00 | 0.56 | 0.69 | 0.75 |
| vettori | 0.62 | 0.88 | 1.00 | 1.00 |
| ibrido | 0.31 | 0.69 | 0.88 | 0.94 |

## Articolo atteso non al primo posto

| Metodo | Domanda | Atteso | Primi tre |
|---|---|---|---|
| bm25 | Se faccio solo la mattina, quattro ore, il pranzo me lo pagano? | art-43@2022 | art-21@2022, art-31@2022, art-20@2022 |
| bm25 | Mi davano qualcosa per mangiare quando andavo in ufficio? | art-43@2022 |  |
| bm25 | Quanto mi danno per mangiare nei giorni in cui sto a casa a lavorare? | art-43@2025 | art-60@2025, art-30@2025, art-32@2025 |
| bm25 | Se resto fino a tardi in ufficio mi pagano di più anche le prime ore? | art-21@2025 | art-22@2025, art-43@2025, art-21@2025 |
| bm25 | Quanto mi pagavano in più se lavoravo nei giorni di festa? | art-21@2022 | art-10@2022, art-22@2022, art-60@2022 |
| bm25 | Sono un B1 e voglio andarmene: quanti giorni prima devo avvisare? | art-60@2025 | art-10@2025, art-60@2025, art-2@2025 |
| bm25 | Quanto tempo prima dovevano avvisare un D2 se lo mandavano via? | art-60@2022 | art-22@2022, art-60@2022, art-2@2022 |
| bm25 | Sono un B3 appena arrivato: per quanto tempo possono mandarmi via senza avvisare? | art-10@2025 | art-22@2025, art-10@2025, art-60@2025 |
| bm25 | Quante ore posso prendermi per andare dal medico o fare commissioni, in una ditta da cento persone? | art-31@2025 | art-21@2025, art-50@2025, art-31@2025 |
| bm25 | Le ore libere che non usavo le perdevo o me le pagavano? | art-31@2022 | art-21@2022, art-31@2022, art-20@2022 |
| bm25 | Quanti giorni di vacanza avevo lavorando dal lunedì al venerdì? | art-30@2022 | art-20@2022, art-60@2022, art-30@2022 |
| bm25 | Quanti soldi in più al mese prendeva un A1 ogni due anni? | art-41@2022 | art-30@2022, art-10@2022, art-42@2022 |
| bm25 | Oltre allo stipendio di luglio arriva qualcos'altro in estate? | art-42@2025 | art-32@2025, art-42@2025 |
| bm25 | Mi devono dare loro il computer se sto a casa a lavorare? | art-50@2025 | art-60@2025, art-30@2025, art-42@2025 |
| bm25 | Quante ore a settimana devo fare come minimo se non lavoro a orario pieno? | art-22@2025 | art-21@2025, art-20@2025, art-22@2025 |
| bm25 | Quanto prendeva al mese un B3? | art-40@2022 | art-10@2022, art-30@2022, art-42@2022 |
| vettori | Quanto tempo prima dovevano avvisare un D2 se lo mandavano via? | art-60@2022 | art-10@2022, art-60@2022, art-2@2022 |
| vettori | Sono un B3 appena arrivato: per quanto tempo possono mandarmi via senza avvisare? | art-10@2025 | art-60@2025, art-10@2025, art-2@2025 |
| vettori | Quanti giorni di vacanza avevo lavorando dal lunedì al venerdì? | art-30@2022 | art-20@2022, art-30@2022, art-22@2022 |
| vettori | Quanti soldi in più al mese prendeva un A1 ogni due anni? | art-41@2022 | art-40@2022, art-10@2022, art-11@2022 |
| vettori | Quante ore a settimana devo fare come minimo se non lavoro a orario pieno? | art-22@2025 | art-21@2025, art-20@2025, art-22@2025 |
| vettori | Quanto prendeva al mese un B3? | art-40@2022 | art-42@2022, art-60@2022, art-10@2022 |
| ibrido | Se faccio solo la mattina, quattro ore, il pranzo me lo pagano? | art-43@2022 | art-21@2022, art-43@2022, art-20@2022 |
| ibrido | Quanto mi danno per mangiare nei giorni in cui sto a casa a lavorare? | art-43@2025 | art-30@2025, art-50@2025, art-20@2025 |
| ibrido | Se resto fino a tardi in ufficio mi pagano di più anche le prime ore? | art-21@2025 | art-22@2025, art-21@2025, art-43@2025 |
| ibrido | Quanto mi pagavano in più se lavoravo nei giorni di festa? | art-21@2022 | art-30@2022, art-22@2022, art-32@2022 |
| ibrido | Sono un B1 e voglio andarmene: quanti giorni prima devo avvisare? | art-60@2025 | art-10@2025, art-60@2025, art-2@2025 |
| ibrido | Sono un B3 appena arrivato: per quanto tempo possono mandarmi via senza avvisare? | art-10@2025 | art-60@2025, art-10@2025, art-22@2025 |
| ibrido | Quanti giorni di vacanza avevo lavorando dal lunedì al venerdì? | art-30@2022 | art-20@2022, art-30@2022, art-60@2022 |
| ibrido | Quanti soldi in più al mese prendeva un A1 ogni due anni? | art-41@2022 | art-10@2022, art-30@2022, art-11@2022 |
| ibrido | Mi devono dare loro il computer se sto a casa a lavorare? | art-50@2025 | art-42@2025, art-30@2025, art-60@2025 |
| ibrido | Quante ore a settimana devo fare come minimo se non lavoro a orario pieno? | art-22@2025 | art-21@2025, art-20@2025, art-22@2025 |
| ibrido | Quanto prendeva al mese un B3? | art-40@2022 | art-10@2022, art-42@2022, art-60@2022 |
