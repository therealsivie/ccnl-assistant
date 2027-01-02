# Assistente CCNL: design della v1

## Obiettivo

Rispondere a domande su un CCNL citando sempre l'articolo, dire "non lo so" se la risposta non è nel
testo, distinguere la versione in vigore da quelle precedenti. È un progetto da portfolio: ogni scelta
deve essere spiegabile e misurata.

## Come funziona

1. **Caricamento:** ogni articolo di ogni versione diventa un chunk con le sue date di validità. Se supera 1200
   caratteri diventa più chunk.
2. **Ricerca:** l'LLM riscrive la domanda con i termini dei contratti. BM25 (con le parole di entrambe le
   formulazioni unite) e vettori (una ricerca per formulazione) cercano solo tra gli articoli del contratto scelto, validi alla data scelta;
   il nome del contratto si toglie dalla domanda, perché non distingue un suo articolo da un altro;
   le classifiche si fondono con la Reciprocal Rank Fusion. Agli articoli trovati si aggiunge quello che dice a chi si
   applica il loro titolo, perché un'esclusione può stare scritta solo lì.
   Se la domanda parla di un altro periodo ("nel 2023", "col vecchio contratto") l'LLM indica il giorno, e il codice
   filtra gli articoli su quello. La pagina lo mostra.
   In una chat l'LLM completa prima la domanda ("e per un C1?"): il codice la scarta se contiene parole o numeri che
   nessuno ha scritto, e la pagina la mostra.
3. **Risposta:** l'LLM riceve solo gli articoli trovati, per intero anche se la ricerca ne ha trovato una parte, e indica quali ha usato.
4. **Controllo:** l'LLM riporta le frasi su cui si basa. Se una frase non è davvero in un articolo trovato, il codice
   scarta la risposta e la richiede, dicendo quale frase non coincide. Dopo tre tentativi dice "non lo so".
   Dice "non lo so" anche se la risposta nasce unendo più regole, perché nessuna frase la dice.
5. **Calcolo:** giorni, ratei, preavvisi ridotti e importi alla data li calcola il codice, con i numeri letti dall'LLM.

## Scelte

| Tema | Scelta | Alternativa scartata |
| --- | --- | --- |
| Chunking | Un chunk per articolo, diviso in parti se è lungo | Lunghezza fissa: spezza elenchi e tabelle, e la citazione diventa ambigua |
| PDF | L'LLM indica le righe, il codice copia il testo | Farlo riscrivere all'LLM: un numero cambiato non si noterebbe |
| Articoli saltati dall'LLM | Il codice cerca da sé le righe che sembrano articoli e richiede quelle mancanti | Fidarsi: due articoli erano spariti senza errori |
| Lettura del PDF | `pdfplumber`, secondo la posizione sulla pagina | `pypdf`: segue l'ordine interno del file e spostava le tabelle |
| BM25 | Scritto a mano in Python | Ricerca testuale di PostgreSQL: comoda, ma non è BM25 |
| Vettori | PostgreSQL con pgvector | Database vettoriale dedicato: un servizio in più, inutile a questa scala |
| Embedding | `multilingual-e5-small` in locale | MiniLM multilingue: tronca a 128 token. API: richiede una chiave |
| LLM | Anthropic o API compatibile con OpenAI, da `.env` | Un solo provider nel codice |
| Contratto | Scelto dall'utente, filtrato prima della ricerca | Dedotto dalla domanda: due contratti usano le stesse parole |
| Versione | Data scelta dall'utente, oggi come default; se la domanda ne indica un'altra vale quella, e si mostra | Ignorare il periodo scritto nella domanda: risponde con la regola di un altro momento |
| Date | `valido_al` è l'ultimo giorno valido, compreso | Primo giorno non valido: diverso da come lo scrive il contratto |

## Valutazione

30 domande scritte prima del retriever, 5 delle quali senza risposta nel testo.

- **Ricerca:** recall@1, @3 e @5 per BM25, vettori e ibrido.
- **Citazioni:** articolo e versione citati corrispondono a quelli attesi.
- **Rifiuti:** quanti dei 5 sono corretti, e quante delle altre 25 domande vengono rifiutate per errore.

Limite noto: ogni versione ha meno di 20 articoli, quindi recall@5 è facile da alzare, e con 25 domande
una sola risposta sposta il risultato di 4 punti.

La CI usa un LLM finto e non richiede chiavi. La valutazione con il modello vero gira in locale.

## Fuori dalla v1

LangGraph, MCP, Airflow, Snowflake, AWS, aggiornamento incrementale con hash.
