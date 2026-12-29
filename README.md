# CCNL Assistant

Chat with an Italian collective labour agreement (CCNL). Every answer **quotes the exact clause it comes from**, or is an
honest "I don't know". Dates and amounts are computed by code, not by the LLM. Pick an agreement and a
date, and it answers from the version in force on that day.

Example: the meal voucher is worth 8 euros today and was worth 7 in 2023. Same question, two dates, two different
articles cited.

![A chat about notice periods: each answer quotes the clauses it relies on](docs/demo.png)

> The agreements in [`data/`](data) are **invented**. This is a portfolio project, **not legal advice**.

## Run it

```bash
cp .env.example .env    # then set LLM_API_KEY
docker compose up       # http://localhost:8000
```

The first build downloads the embedding model (about 500 MB). The LLM can be Anthropic or any OpenAI-compatible API,
including a local one: see [.env.example](.env.example).

## How it works

```mermaid
flowchart LR
    subgraph Load
        A[Agreement text] --> B[One chunk per article<br>with validity dates] --> C[(PostgreSQL<br>pgvector)]
    end
    subgraph Ask
        Q[Question + agreement<br>+ date] --> W[LLM rewrites it<br>in contract terms] --> F[Its articles in force<br>on that date]
        C --> F
        F --> K[BM25] --> R[Rank fusion]
        F --> V[Vectors] --> R
        R -->|top 5| L[LLM reads the rule] --> G{Quoted clauses and<br>numbers in the article?}
        G -->|yes| K2[Code does the maths] --> OK[Answer + clauses]
        G -->|no| NO[I don't know]
    end
```

| Module | Role |
| --- | --- |
| [`pdf.py`](src/ccnl_assistant/pdf.py), [`ingestion.py`](src/ccnl_assistant/ingestion.py) | From a PDF to clean articles, renewals included |
| [`chunking.py`](src/ccnl_assistant/chunking.py) | Splits an agreement into articles |
| [`retrieval.py`](src/ccnl_assistant/retrieval.py) | BM25 written from scratch, vector search, reciprocal rank fusion |
| [`assistant.py`](src/ccnl_assistant/assistant.py) | Prompt, chat memory and citation check |
| [`calcoli.py`](src/ccnl_assistant/calcoli.py) | Months accrued, holidays, notice and amounts by date |
| [`metrics.py`](src/ccnl_assistant/metrics.py), [`evaluation.py`](src/ccnl_assistant/evaluation.py) | Evaluation |
| [`api.py`](src/ccnl_assistant/api.py) | FastAPI and the web page |

Code comments and domain names are in Italian, like the agreements.

### Add an agreement

```bash
uv run python -m ccnl_assistant.ingestion agreement.pdf --nome commercio
uv run python -m ccnl_assistant.ingestion renewal.pdf --nome commercio --rinnova data/reali/commercio-2022-2024.md
```

This turns a PDF into the Markdown file the app loads. A renewal that lists only what changed is merged into the previous text.
**The LLM only says on which line each article starts; code copies the text from the PDF**, so the LLM cannot alter a figure. Bordered
tables are read from their drawn lines. Tables without borders are rebuilt by the LLM and discarded if a single word differs from the
original. Anything doubtful goes to a `.controlli.txt` file with the page to check.

Tried on two agreements, five PDFs and about 1,600 pages:

| Agreement | Checked against | Result |
| --- | --- | --- |
| Data-processing centres, 2022 and 2025 renewal | an earlier hand-written converter | every article found, plus one it had merged into its neighbour |
| Commerce, 2019 (598 pages) | the table of contents printed in the PDF | 259 of 259 articles, all with the right heading |
| Commerce, 2024 renewal | the official 2026 consolidated text | all 20 changed articles found; 18 match closely, the other two are laid out differently in the official text |

The second agreement was new to the tool and exposed real bugs: words hyphenated at line ends, footnote numbers glued to figures
("2019" + note 23 = "201923"), replaced text left in square brackets, and **two articles the LLM skipped without any error**. Code now
looks for article headings on its own, asks the LLM again about the ones it missed, and reports any still missing.

Scans need OCR first, and an agreement whose article numbers restart in each section is not supported.

Restart to load the new file. Several agreements can live in the same folder: the page then shows a menu to choose one. Loading stops with
the file name and the reason if an article would be lost, or if two versions of an agreement overlap.

## Results

[30 questions](eval/domande.jsonl), written before the retriever: 25 have an answer, 5 do not. Some are deliberately
awkward, such as a pay table that only applies from a later date.

**Retrieval**, on the 25 questions with an answer ([every miss](eval/risultati/ricerca.md)):

| Method | recall@1 | recall@3 | recall@5 |
| --- | --- | --- | --- |
| BM25 | 0.76 | 0.88 | 0.96 |
| Vectors | **0.88** | **0.96** | 0.96 |
| Hybrid (used by the app) | 0.80 | 0.92 | 0.96 |

Hybrid search did **not** beat plain vectors here. The questions are phrased the way an employee would ask them, so they
share few words with the agreement; BM25 then latches onto common words like "days", and rank fusion gives its vote the
same weight. The gap is two questions out of 25, too small to call a winner. I kept hybrid because it was the design chosen
up front, and picking the winner on the same questions used to measure it would overstate the result.

**Answers**, with `claude-haiku-5-5`. LLMs vary between runs, so each set was run four times and the table shows the range:

| Question set | Correct answers | Expected article cited | Correct refusals |
| --- | --- | --- | --- |
| [Main](eval/domande.jsonl), 25 + 5 unanswerable | 25 of 25 | 25 of 25 | 4 to 5 of 5 |
| [Held-out](eval/domande-verifica.jsonl), 16 + 4 | 15 to 16 of 16 | 16 of 16 | 4 of 4 |
| [Calculations](eval/domande-calcoli.jsonl), 13 + 1 | 12 to 13 of 13 | 12 to 13 of 13 | 1 of 1 |
| [Everyday wording](eval/domande-parlato.jsonl), 16 + 4 | 16 of 16 | 16 of 16 | 4 of 4 |
| [Real agreement](eval/domande-ced.jsonl), 18 + 4 | 18 of 18 | 18 of 18 | 4 of 4 |

**This does not mean it is always right.** The sets are small, and errors found on them guided the fixes. "Correct" means that
the expected value is in the answer: on the real agreement, some answers about paid leave are marked correct although they leave
out a rule for recent hires. The worst error left is occasional: in one run out of four it halved the notice for a dismissal, a
reduction that only applies to resignations. Code now checks which party the clause names, but these figures predate that fix.

Every answer from the last run: [main](eval/risultati/risposte.md), [held-out](eval/risultati/risposte-verifica.md),
[calculations](eval/risultati/risposte-calcoli.md), [everyday wording](eval/risultati/risposte-parlato.md), [real agreement](eval/risultati/risposte-ced.md).

### What went wrong and how it was fixed

The first version scored 23 to 24 of 25 on the main set. Before fixing anything I wrote the held-out questions, to check that
the errors were real and that the fixes were not just fitted to the questions. It scored 13 of 16 in all three runs. I did the
same for calculations: 8 to 9 of 13 before, 13 of 13 after.

| Problem | Fix |
| --- | --- |
| People say "pay rise", the agreement says "seniority increment": the article was not found | The LLM rewrites the question in contract language, and both versions are searched |
| Rules that start on a later date were quoted instead of refused | The prompt says that a rule not yet in force is not an answer |
| "Yes... so it does not count": the answer contradicted itself, and the metric **scored it as correct** | The LLM only reads the threshold and the dates, and code decides; the metric now rejects answers that open with the wrong yes or no |
| On long articles the LLM saw one part and missed the exception further down | Search on the parts, answer from the whole article |
| With calculations in code, the LLM once applied a halved notice period that the older agreement does not have: exact maths on an invented rule | The clause that allows the reduction must be quoted, and code checks that it is in the article |
| "Ticket" never appears in the agreement, so BM25 matched only words like "days", and its vote pushed the right article out of the top five | BM25 now searches the words of both versions together and casts one vote instead of two |

For the last one I wrote the everyday-wording questions first: 13 to 15 of 16 before, 16 of 16 after. My first idea, giving BM25
only the rewritten question, helped on the invented agreement but hurt on the real one, which does say "ticket": the right article
was in the top five 47 times out of 54 instead of 54. I chose the final version by comparing four options on all the question sets,
so none of them is an independent check of this fix.

Two other things I tried did not survive. Asking the model to write out its reasoning in a JSON field improved the scores, but on one
question the provider's safety filter cut off 7 requests out of 12; with built-in reasoning it was 0 out of 24. And asking
it to state the rule before saying yes or no made it worse, so I removed it.

### On a real agreement

The same system runs on the actual agreement for Italian data-processing companies (277 articles, some over 40,000 characters).
Its 2025 renewal lists only what changed, so [`converti_ced.py`](scripts/converti_ced.py) rebuilds the full text from two PDFs.
The text is not in this repo: [docs/ccnl-reali.md](docs/ccnl-reali.md) (in Italian) explains how to get it.

| Method, 18 questions | recall@1 | recall@3 | recall@5 |
| --- | --- | --- | --- |
| BM25 | 0.67 | 0.83 | 0.89 |
| Vectors | **0.72** | **0.94** | **0.94** |
| Hybrid | 0.67 | 0.83 | **0.94** |

These figures use the question as typed, without the rewriting step. The last fix in the table above came from errors on
this set, so its score is not an independent check.

```bash
uv run python -m ccnl_assistant.evaluation ricerca                     # retrieval, no key needed
uv run python -m ccnl_assistant.evaluation risposte                    # citations and refusals, calls the LLM
uv run python -m ccnl_assistant.evaluation risposte --serie verifica   # or calcoli, parlato, ced
```

The script also counts questions refused by mistake: a system that always says "I don't know" would otherwise get full marks
on refusals.

## Design choices

- **One chunk per article**, split only if it is long. An article covers one topic and is the unit people cite. Fixed-size chunks would cut
  tables in half and blur the citation.
- **The agreement and date filters run before the search.** Articles from other agreements or versions are never candidates, so
  the LLM cannot mix them up.
- **The user picks the date.** Letting the LLM infer it from the question is handier but harder to verify.
- **Quotes are checked in code, not just requested in the prompt.** The article must be one the LLM was given, and the quoted
  clause must really be in it. One false quote is enough to reject the answer.
- **The LLM reads, code computes.** The LLM extracts dates, thresholds and amounts; every number it takes from the agreement must
  appear in the cited article, and tested functions produce the result.
- **The server stores no chats.** The page sends the last exchanges, used only to complete questions like "and for level A2?".
- **Local embeddings** (`multilingual-e5-small`): no key and no GPU. The lighter multilingual MiniLM truncates at 128 tokens,
  and the longest sample article has 183.
- **No approximate vector index.** With about a thousand rows exact search is fast, and an approximate index combined with a date filter
  can drop results.

## Limitations

- The sample corpus is tiny: 16 or 17 articles per version, so five results already cover almost a third of it. recall@1 says more than recall@5.
- The question sets are small: one question moves a score by 4 to 6 points.
- The questions and expected answers were written by the author of the system, not by independent users.
- The check proves that the clause exists, not that it is the right one or that no exception applies.
- Only four kinds of calculation run in code. For anything else the LLM still does the maths.
- A question that mentions a year is still answered for the selected date.
- Only one real agreement has been evaluated. A new one can be loaded, but its answers need their own questions to be trusted.
- PDF conversion has been tried on two agreements only, and the points it flags need a human look.
- Annexes of the real agreement are not loaded.
- Each question takes at least two LLM calls.

## Development

```bash
uv sync
docker compose up -d db
export TEST_DATABASE_URL=postgresql://ccnl:ccnl@localhost:5432/ccnl
uv run pytest
```

Tests use a fake LLM and fake embeddings, so they need no key and no model. Without `TEST_DATABASE_URL` the database tests
are skipped locally; in CI they always run.

## Next steps

LangGraph for multi-step questions, an MCP server to expose the calculations, Airflow for scheduled updates,
Snowflake as the warehouse, deployment on AWS.
