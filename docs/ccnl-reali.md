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

## Le tabelle delle paghe

Per Commercio e Lavoro domestico le paghe stanno in allegati o accordi separati. Dopo aver convertito i due contratti:

```bash
uv run python scripts/tabelle.py
```

Servono `fonti/commercio-2019.pdf`, `fonti/commercio-2026.pdf` e, per il domestico, i documenti scaricati con
`traccia.py scarica H501`. Lo script segnala i numeri che non tornano. I totali dei Quadri di novembre 2015 e giugno 2016 sono
sbagliati di 10 euro già nel PDF ufficiale, e restano come sono stampati.

In un file scritto a mano una tabella si indica così, con date comprese in quelle del contratto:

```markdown
### Tabella A — Minimi retributivi

Validità: dal 1 gennaio 2026 al 31 dicembre 2026
```

**I minimi del lavoro domestico cambiano ogni 1° gennaio:** quelli caricati valgono fino al 31 dicembre 2026. Senza la tabella
nuova la risposta è "non lo so".

## Un altro contratto

L'elenco di tutti i contratti, con lo stato di avanzamento, è in [traccia-ccnl.md](traccia-ccnl.md). I primi due passi si
possono fare con `uv run python scripts/traccia.py scarica <codice CNEL>`.

1. Apri l'[archivio contratti del CNEL](https://www.cnel.it/archivio-contratti/entra-nell-archivio), scegli la
   sezione del settore privato o pubblico e cerca il contratto. Se riusi i testi, il CNEL chiede di citare la fonte.
2. Scarica sia il testo in vigore sia quello precedente. Spesso un rinnovo contiene solo le modifiche: per avere
   una versione completa serve il testo coordinato.
3. Converti i PDF, dal più vecchio. Serve la chiave LLM in `.env`:

   ```bash
   uv run python -m ccnl_assistant.ingestion vecchio.pdf --nome commercio
   uv run python -m ccnl_assistant.ingestion rinnovo.pdf --nome commercio --rinnova data/reali/commercio-2022-2024.md
   ```

   - `--rinnova` serve se il nuovo PDF riporta solo le modifiche. Se ha il testo completo, non usarlo.
   - `--prolunga` tiene in vigore il vecchio contratto fino al giorno prima del nuovo, se tra i due c'è un buco.
   - `--dal` e `--al` indicano le date a mano, se il PDF non è chiaro.

   Poi apri il file `.controlli.txt` accanto al `.md`: elenca i punti da guardare, con la pagina. Le più importanti sono le
   tabelle ricostruite e gli articoli mancanti. Se il PDF è una scansione serve prima un OCR.
4. Il risultato è `data/reali/<nome>-<anno>-<anno>.md`. Se vuoi correggerlo o scriverlo a mano, la forma è questa:

   ```markdown
   # Titolo del contratto

   Validità: dal 1 aprile 2024 al 31 marzo 2027

   ## TITOLO I — DISPOSIZIONI GENERALI

   ### Art. 1 — Sfera di applicazione

   Testo dell'articolo...
   ```

   I separatori sono trattini lunghi (`—`).
5. In `.env` imposta `CARTELLA_DATI=data/reali` e riavvia. Se un file non ha la forma giusta, il caricamento si ferma e
   dice quale file correggere: un articolo saltato in silenzio diventerebbe un "non lo so" sbagliato.
6. Scrivi una serie di domande in `eval/domande-<nome>.jsonl`, con risposta e articolo attesi: solo così sai quanto
   fidarti delle risposte su quel contratto.

## Limiti

- `CARTELLA_DATI` indica una cartella sola, senza le sottocartelle: metti lì tutti i contratti che vuoi usare. Se sono più
  di uno, nella pagina compare un menu per scegliere.
- Un contratto scaduto ma ancora applicato in attesa del rinnovo va indicato a mano, allungando la data finale.
- Alcuni PDF di rinnovo lasciano tra parentesi quadre il testo sostituito. Viene tolto solo se c'era nel vecchio articolo, altrimenti è segnalato.
- Meglio il PDF pubblicato da chi ha firmato il contratto: nella versione di un editore gli aumenti del Commercio 2024 differivano di un centesimo.
- Se in un contratto la numerazione degli articoli ricomincia in ogni sezione, la conversione ne tiene solo una parte.
- Le modifiche parziali ("al comma 2 le parole X sono sostituite da Y") vengono riportate sotto il vecchio testo, non applicate.
- I risultati della valutazione valgono per il contratto inventato. Per uno reale servono domande nuove.
