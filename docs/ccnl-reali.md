# Usare un CCNL reale

Il repo contiene solo contratti inventati. I testi reali si scaricano dall'archivio del CNEL e restano sul
tuo computer: la cartella `data/reali/` è esclusa da git.

## Esempio pronto: CCNL CED, ICT, Professioni Digitali e STP (codice CNEL H601)

1. Dalla [pagina del rinnovo sul sito di Assoced](https://www.assoced.it/rinnovo-ccnlced) scarica la "stesura del
   9 marzo 2022" e l'accordo del 28 luglio 2025 "con indice e testo ricercabile". Salvali in `data/reali/fonti/` come
   `ced-2022.pdf` e `ced-2025.pdf`.
2. Converti e carica:

   ```bash
   uv run --with pypdf python scripts/converti_ced.py
   CARTELLA_DATI=data/reali uv run python -m ccnl_assistant.load
   ```

Il convertitore risolve quattro problemi tipici dei contratti veri:

- **Il rinnovo non è un testo completo.** Riporta solo gli articoli modificati e segna gli altri "Articolo Invariato":
  il testo in vigore nasce dall'unione dei due documenti.
- **La numerazione slitta.** Un nuovo art. 271 sposta gli ultimi due, quindi non si può unire solo per numero.
- **C'è un buco tra le date.** Il contratto 2022 scade il 31 marzo 2025 e il nuovo parte il 1 settembre 2025. L'ultimo
  articolo tiene in vigore il vecchio fino al nuovo, e così è caricato.
- **Il PDF perde le tabelle.** Quella delle paghe viene ricomposta, e lo script si ferma se non trova tutti i livelli.

Gli allegati non sono inclusi.

## Un altro contratto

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
5. In `.env` imposta `CARTELLA_DATI=data/reali` e riavvia. Se un file non ha la forma giusta, il caricamento si ferma e
   dice quale file correggere: un articolo saltato in silenzio diventerebbe un "non lo so" sbagliato.
6. Scrivi una serie di domande in `eval/domande-<nome>.jsonl`, con risposta e articolo attesi: solo così sai quanto
   fidarti delle risposte su quel contratto.

## Limiti

- `CARTELLA_DATI` indica una cartella sola, senza le sottocartelle: metti lì tutti i contratti che vuoi usare. Se sono più
  di uno, nella pagina compare un menu per scegliere.
- Un contratto scaduto ma ancora applicato in attesa del rinnovo va indicato a mano, allungando la data finale.
- I risultati della valutazione valgono per il contratto inventato. Per uno reale servono domande nuove.
