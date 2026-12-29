# Ricerca (2026-12-29)

25 domande con risposta. Embedding: `intfloat/multilingual-e5-small`.

| Metodo | recall@1 | recall@3 | recall@5 | recall@8 |
| --- | --- | --- | --- | --- |
| bm25 | 0.76 | 0.88 | 0.96 | 1.00 |
| vettori | 0.88 | 0.96 | 0.96 | 0.96 |
| ibrido | 0.80 | 0.92 | 0.96 | 1.00 |

## Articolo atteso non al primo posto

| Metodo | Domanda | Atteso | Primi tre |
|---|---|---|---|
| bm25 | Se mi dimetto da livello C1 quanto preavviso devo dare? | art-60@2025 | art-10@2025, art-60@2025, art-40@2025 |
| bm25 | Ho diritto a staccare il telefono la sera? | art-50@2025 | art-30@2025, art-41@2025, art-42@2025 |
| bm25 | Dopo dodici anni in azienda ho qualche giorno di vacanza in più? | art-30@2025 | art-10@2025, art-30@2025, art-22@2025 |
| bm25 | Qual è il numero massimo di ore extra che mi possono chiedere in un anno? | art-21@2025 | art-31@2025, art-21@2025, art-1@2025 |
| bm25 | Posso avere un part-time da 12 ore a settimana? | art-22@2025 | art-10@2025, art-30@2025, art-21@2025 |
| bm25 | Quanto mi danno per internet se lavoro da casa dieci giorni al mese? | art-50@2025 | art-30@2025, art-60@2025, art-10@2025 |
| vettori | Mi hanno assunto il 20 marzo: quel mese conta per maturare le ferie? | art-30@2025 | art-22@2025, art-30@2025, art-42@2025 |
| vettori | Di quanto cresce la paga di un B2 ogni due anni che resta in azienda? | art-41@2025 | art-11@2025, art-2@2025, art-10@2025 |
| vettori | Qual era lo stipendio minimo di un C2? | art-40@2022 | art-11@2022, art-40@2022, art-10@2022 |
| ibrido | Se mi dimetto da livello C1 quanto preavviso devo dare? | art-60@2025 | art-10@2025, art-60@2025, art-11@2025 |
| ibrido | Posso avere un part-time da 12 ore a settimana? | art-22@2025 | art-30@2025, art-21@2025, art-10@2025 |
| ibrido | Di quanto cresce la paga di un B2 ogni due anni che resta in azienda? | art-41@2025 | art-11@2025, art-30@2025, art-2@2025 |
| ibrido | Quanto mi danno per internet se lavoro da casa dieci giorni al mese? | art-50@2025 | art-30@2025, art-50@2025, art-42@2025 |
| ibrido | Qual era lo stipendio minimo di un C2? | art-40@2022 | art-11@2022, art-40@2022, art-10@2022 |
