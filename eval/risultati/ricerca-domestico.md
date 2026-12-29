# Ricerca (2026-12-29)

19 domande con risposta. Embedding: `intfloat/multilingual-e5-small`.

| Metodo | recall@1 | recall@3 | recall@5 | recall@8 |
| --- | --- | --- | --- | --- |
| bm25 | 0.32 | 0.84 | 0.95 | 0.95 |
| vettori | 0.47 | 0.68 | 0.79 | 1.00 |
| ibrido | 0.47 | 0.84 | 0.89 | 0.95 |

## Articolo atteso non al primo posto

| Metodo | Domanda | Atteso | Primi tre |
|---|---|---|---|
| bm25 | La badante convive con mia madre: quante ore può lavorare al massimo a settimana? | art-14@2025 | art-17@2025, art-14@2025, art-13@2025 |
| bm25 | La mia colf non convive: qual è l'orario massimo settimanale? | art-14@2025 | art-6@2025, art-14@2025, art-50@2025 |
| bm25 | La colf viene 30 ore a settimana da sei anni e la licenzio: quanto preavviso devo darle? | art-40@2025 | art-13@2025, art-40@2025, art-14@2025 |
| bm25 | Faccio la colf 10 ore a settimana da un anno e mi licenziano: quanto preavviso mi spetta? | art-40@2025 | art-17@2025, art-40@2025, art-29@2025 |
| bm25 | Sono una badante da 40 ore a settimana, lavoro qui da otto anni e voglio andarmene: quanti giorni prima devo dirlo? | art-40@2025 | art-13@2025, art-40@2025, art-14@2025 |
| bm25 | Quanto dura la prova per una badante convivente? | art-12@2025 | art-27@2025, art-12@2025, art-29@2025 |
| bm25 | La badante si ammala dopo tre anni di lavoro: per quanto tempo devo tenerle il posto? | art-27@2025 | art-29@2025, art-7@2025, art-14@2025 |
| bm25 | Con un anno di anzianità, per quanti giorni di malattia viene pagata la colf? | art-27@2025 | art-29@2025, art-27@2025, art-41@2025 |
| bm25 | Quanto si paga in più se la colf lavora il giorno di Natale? | art-16@2025 | art-34@2025, art-50@2025, art-6@2025 |
| bm25 | Dopo due anni con la stessa famiglia ho un aumento? | art-37@2025 | art-38@2025, art-41@2025, art-55@2025 |
| bm25 | Mi sposo e faccio la colf: ho diritto a un congedo? | art-24@2025 | art-21@2025, art-24@2025, art-50@2025 |
| bm25 | Quanto prende all'ora una baby sitter B Super che non convive? | tabella-a-l@2026 | art-34@2025, art-9@2025, tabella-a-l@2026 |
| bm25 | Quanto vale al giorno vitto e alloggio? | tabella-a-l@2026 | art-38@2025, art-36@2025, tabella-a-l@2026 |
| vettori | Quante ferie ha una colf in un anno? | art-17@2025 | art-6@2025, art-17@2025, art-51@2025 |
| vettori | La mia colf non convive: qual è l'orario massimo settimanale? | art-14@2025 | art-6@2025, art-14@2025, art-13@2025 |
| vettori | Quanto dura la prova per una badante convivente? | art-12@2025 | art-27@2025, art-33@2025, art-12@2025 |
| vettori | La colf a ore, livello B, quanti giorni di prova fa? | art-12@2025 | art-14@2025, art-20@2025, art-9@2025 |
| vettori | Quanto si paga in più se la colf lavora il giorno di Natale? | art-16@2025 | art-41@2025, art-6@2025, art-39@2025 |
| vettori | Dopo due anni con la stessa famiglia ho un aumento? | art-37@2025 | art-40@2025, art-19@2025, art-27@2025 |
| vettori | Quanto è la paga oraria minima di una colf livello B? | tabella-a-l@2026 | art-9@2025, art-6@2025, art-14@2025 |
| vettori | Quanto devo dare al mese a una badante convivente livello CS? | tabella-a-l@2026 | art-14@2025, art-36@2025, art-55@2025 |
| vettori | Quanto prende all'ora una baby sitter B Super che non convive? | tabella-a-l@2026 | art-10@2025, art-14@2025, art-9@2025 |
| vettori | Quanto vale al giorno vitto e alloggio? | tabella-a-l@2026 | art-36@2025, tabella-a-l@2026, art-38@2025 |
| ibrido | La mia colf non convive: qual è l'orario massimo settimanale? | art-14@2025 | art-6@2025, art-14@2025, art-13@2025 |
| ibrido | Faccio la colf 10 ore a settimana da un anno e mi licenziano: quanto preavviso mi spetta? | art-40@2025 | art-17@2025, art-40@2025, art-15@2025 |
| ibrido | Quanto dura la prova per una badante convivente? | art-12@2025 | art-27@2025, art-12@2025, art-29@2025 |
| ibrido | La colf a ore, livello B, quanti giorni di prova fa? | art-12@2025 | art-14@2025, art-12@2025, art-10@2025 |
| ibrido | La badante si ammala dopo tre anni di lavoro: per quanto tempo devo tenerle il posto? | art-27@2025 | art-29@2025, art-27@2025, art-39@2025 |
| ibrido | Quanto si paga in più se la colf lavora il giorno di Natale? | art-16@2025 | art-6@2025, art-39@2025, art-51@2025 |
| ibrido | Dopo due anni con la stessa famiglia ho un aumento? | art-37@2025 | art-40@2025, art-38@2025, art-55@2025 |
| ibrido | Quanto devo dare al mese a una badante convivente livello CS? | tabella-a-l@2026 | art-14@2025, art-36@2025, tabella-a-l@2026 |
| ibrido | Quanto prende all'ora una baby sitter B Super che non convive? | tabella-a-l@2026 | art-10@2025, art-14@2025, art-9@2025 |
| ibrido | Quanto vale al giorno vitto e alloggio? | tabella-a-l@2026 | art-36@2025, art-38@2025, tabella-a-l@2026 |
