# Usare un CCNL reale

Il repo contiene solo contratti inventati. I testi reali si scaricano dall'archivio del CNEL e restano sul
tuo computer: la cartella `data/reali/` è esclusa da git.

1. Apri l'[archivio contratti del CNEL](https://www.cnel.it/archivio-contratti/entra-nell-archivio), scegli la
   sezione del settore privato o pubblico e cerca il contratto. Se riusi i testi, il CNEL chiede di citare la fonte.
2. Scarica sia il testo in vigore sia quello precedente. Spesso un rinnovo contiene solo le modifiche: per avere
   una versione completa serve il testo coordinato.
3. Ricava il testo dal documento. Per un PDF puoi usare `pdftotext -layout contratto.pdf contratto.txt`. Se il PDF
   è una scansione serve prima un OCR.
4. Salva ogni versione in `data/reali/<nome>-<anno>-<anno>.md`, per esempio `commercio-2024-2027.md`, con questa forma:

   ```markdown
   # Titolo del contratto

   Validità: dal 1 aprile 2024 al 31 marzo 2027

   ## TITOLO I — DISPOSIZIONI GENERALI

   ### Art. 1 — Sfera di applicazione

   Testo dell'articolo...
   ```

   I separatori sono trattini lunghi (`—`). Togli intestazioni, numeri di pagina e indice, e controlla a mano le tabelle.
5. In `.env` imposta `CARTELLA_DATI=data/reali` e riavvia.

## Limiti

- Tieni nella cartella un solo contratto, con le sue versioni: la ricerca non filtra ancora per CCNL.
- Un contratto scaduto ma ancora applicato in attesa del rinnovo va indicato a mano, allungando la data finale.
- I risultati della valutazione valgono per il contratto inventato. Per uno reale servono domande nuove.
