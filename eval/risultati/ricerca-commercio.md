# Ricerca (2026-12-29)

25 domande con risposta. Embedding: `intfloat/multilingual-e5-small`.

| Metodo | recall@1 | recall@3 | recall@5 | recall@8 |
| --- | --- | --- | --- | --- |
| bm25 | 0.40 | 0.80 | 0.88 | 0.92 |
| vettori | 0.48 | 0.76 | 0.76 | 0.84 |
| ibrido | 0.60 | 0.80 | 0.92 | 0.92 |

## Articolo atteso non al primo posto

| Metodo | Domanda | Atteso | Primi tre |
|---|---|---|---|
| bm25 | Sono un quarto livello, lavoro qui da sette anni e mi licenziano: quanto preavviso mi spetta? | art-251@2023 | art-115@2023, art-251@2023, art-256@2023 |
| bm25 | Sono un quarto livello con tre anni di anzianità e voglio dimettermi: quanto preavviso devo dare? | art-256@2023 | art-124@2023, art-209@2023, art-251@2023 |
| bm25 | Un quadro con dodici anni di servizio si dimette: con quanto anticipo deve avvisare? | art-256@2023 | art-251@2023, art-256@2023, art-209@2023 |
| bm25 | Quanti giorni di ferie ho in un anno? | art-162@2023 | art-163@2023, art-162@2023, art-94@2023 |
| bm25 | Quanto può durare la prova per un terzo livello? | art-124@2023 | art-52@2023, art-124@2023, art-44@2023 |
| bm25 | Quanto mi pagano in più se faccio la quarantatreesima ora in una settimana? | art-152@2023 | art-142@2023, art-141@2023, art-143@2023 |
| bm25 | Sto male da tanto: dopo quanti giorni di malattia possono licenziarmi? | art-190@2023 | art-199@2023, art-201@2023, art-191@2023 |
| bm25 | Mi sposo: quanti giorni di congedo ho? | art-173@2023 | art-176@2023, art-173@2023, art-172@2023 |
| bm25 | Di quanto è aumentata la paga di un quarto livello a novembre 2025? | art-217@2023 | art-211@2023, tabella-l@2026, art-24@2023 |
| bm25 | Il 4 ottobre è festivo? | art-157@2023 | art-163@2023, art-158@2023, art-157@2023 |
| bm25 | Quanto prende al mese di paga base un quarto livello? | tabella-l@2026 | art-216@2023, tabella-l@2026, art-24@2023 |
| bm25 | Quanto prende in tutto al mese un quinto livello, contingenza compresa? | tabella-l@2026 | art-63@2023, art-211@2023, art-81@2023 |
| bm25 | Qual è la paga base di un quarto livello? | tabella-i@2025 | art-216@2023, tabella-i@2025, art-24@2023 |
| bm25 | Qual è la paga base di un quarto livello? | tabella-m@2027 | art-216@2023, tabella-m@2027, art-24@2023 |
| bm25 | Che paga base aveva un terzo livello? | tabella-e@2018 | art-212@2015, art-23@2015, tabella-e@2018 |
| vettori | Sono un quarto livello, lavoro qui da sette anni e mi licenziano: quanto preavviso mi spetta? | art-251@2023 | art-256@2023, art-251@2023, art-165@2023 |
| vettori | Un quadro con dodici anni di servizio si dimette: con quanto anticipo deve avvisare? | art-256@2023 | art-251@2023, art-130@2023, art-256@2023 |
| vettori | Quanti giorni di ferie ho in un anno? | art-162@2023 | art-94@2023, art-162@2023, art-165@2023 |
| vettori | Quanto mi pagano in più se faccio la quarantatreesima ora in una settimana? | art-152@2023 | art-142@2023, art-225@2023, art-99@2023 |
| vettori | Quanto mi pagano al decimo giorno di malattia? | art-191@2023 | art-193@2023, art-191@2023, art-196@2023 |
| vettori | Quante ore di permesso ho in un anno se in negozio siamo in 8? | art-161@2023 | art-174@2023, art-161@2023, art-136@2023 |
| vettori | Ogni quanto scatta l'anzianità e quante volte al massimo? | art-209@2023 | art-208@2023, art-209@2023, art-199@2023 |
| vettori | Sto alla cassa tutti i giorni e pago io gli ammanchi: mi spetta qualcosa in più? | art-222@2023 | art-107@2023, art-193@2023, art-224@2023 |
| vettori | Di quanto è aumentata la paga di un quarto livello a novembre 2025? | art-217@2023 | tabella-l@2026, art-24@2023, art-217@2023 |
| vettori | Quanto prende al mese di paga base un quarto livello? | tabella-l@2026 | art-225@2023, art-132@2023, art-13@2023 |
| vettori | Qual è la paga base di un quarto livello? | tabella-i@2025 | art-115@2023, art-13@2023, art-216@2023 |
| vettori | Qual è la paga base di un quarto livello? | tabella-m@2027 | art-115@2023, art-13@2023, art-216@2023 |
| vettori | Che paga base aveva un terzo livello? | tabella-e@2018 | art-13@2015, art-212@2015, art-113@2015 |
| ibrido | Sono un quarto livello con tre anni di anzianità e voglio dimettermi: quanto preavviso devo dare? | art-256@2023 | art-124@2023, art-251@2023, art-256@2023 |
| ibrido | Un quadro con dodici anni di servizio si dimette: con quanto anticipo deve avvisare? | art-256@2023 | art-251@2023, art-256@2023, art-124@2023 |
| ibrido | Quanti giorni di ferie ho in un anno? | art-162@2023 | art-94@2023, art-162@2023, art-163@2023 |
| ibrido | Quanto mi pagano in più se faccio la quarantatreesima ora in una settimana? | art-152@2023 | art-142@2023, art-141@2023, art-140@2023 |
| ibrido | Sto alla cassa tutti i giorni e pago io gli ammanchi: mi spetta qualcosa in più? | art-222@2023 | art-107@2023, art-193@2023, art-198@2023 |
| ibrido | Di quanto è aumentata la paga di un quarto livello a novembre 2025? | art-217@2023 | tabella-l@2026, art-24@2023, art-217@2023 |
| ibrido | Quanto prende in tutto al mese un quinto livello, contingenza compresa? | tabella-l@2026 | art-124@2023, art-210@2023, art-115@2023 |
| ibrido | Qual è la paga base di un quarto livello? | tabella-i@2025 | art-216@2023, art-115@2023, art-24@2023 |
| ibrido | Qual è la paga base di un quarto livello? | tabella-m@2027 | art-216@2023, art-115@2023, art-24@2023 |
| ibrido | Che paga base aveva un terzo livello? | tabella-e@2018 | art-212@2015, tabella-e@2018, art-206@2015 |
