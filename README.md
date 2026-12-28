# CCNL Assistant

Ask a question about an Italian collective labour agreement (CCNL) and get an answer that **cites the article it
comes from**, or an honest "I don't know". Pick a date and it answers from the version in force on that day.

Example: the meal voucher is worth 8 euros today and was worth 7 in 2023. Same question, two dates, two different
articles cited.

![The assistant answering a question about meal vouchers in 2023, with the cited article below](docs/demo.png)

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
        Q[Question + date] --> W[LLM rewrites it<br>in contract terms] --> F[Articles in force<br>on that date]
        C --> F
        F --> K[BM25] --> R[Rank fusion]
        F --> V[Vectors] --> R
        R -->|top 5| L[LLM] --> G{Every cited article<br>was retrieved?}
        G -->|yes| OK[Answer + articles]
        G -->|no| NO[I don't know]
    end
```

| Module | Role |
| --- | --- |
| [`chunking.py`](src/ccnl_assistant/chunking.py) | Splits an agreement into articles |
| [`retrieval.py`](src/ccnl_assistant/retrieval.py) | BM25 written from scratch, vector search, reciprocal rank fusion |
| [`assistant.py`](src/ccnl_assistant/assistant.py) | Prompt and citation check |
| [`metrics.py`](src/ccnl_assistant/metrics.py), [`evaluation.py`](src/ccnl_assistant/evaluation.py) | Evaluation |
| [`api.py`](src/ccnl_assistant/api.py) | FastAPI and the web page |

Code comments and domain names are in Italian, like the agreements.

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
| [Main](eval/domande.jsonl), 25 + 5 unanswerable | 24 to 25 of 25 | 25 of 25 | 5 of 5 |
| [Held-out](eval/domande-verifica.jsonl), 16 + 4 | 14 to 16 of 16 | 15 to 16 of 16 | 4 of 4 |
| [Real agreement](eval/domande-ced.jsonl), 18 + 4 | 17 to 18 of 18 | 18 of 18 | 3 to 4 of 4 |

Every answer from the last run, which was the best one: [main](eval/risultati/risposte.md),
[held-out](eval/risultati/risposte-verifica.md), [real agreement](eval/risultati/risposte-ced.md).

### From 13 to 16 out of 16

The first version scored 23 to 24 of 25 on the main set. Before fixing anything I wrote the held-out questions, to check that
the errors were real and that the fixes were not just fitted to the questions. It scored 13 of 16 in all three runs.

| Problem | Fix |
| --- | --- |
| People say "pay rise", the agreement says "seniority increment": the article was not found | The LLM rewrites the question in contract language, and both versions are searched |
| Rules that start on a later date were quoted instead of refused | The prompt says that a rule not yet in force is not an answer |
| "Yes... so it does not count": the answer contradicted itself, and the metric **scored it as correct** | More built-in reasoning; the metric now rejects answers that open with the wrong yes or no |
| On long articles the LLM saw one part and missed the exception further down | Search on the parts, answer from the whole article |

Two things I tried did not survive. Asking the model to write out its reasoning in a JSON field improved the scores, but on one
question the provider's safety filter cut off 7 requests out of 12; with built-in reasoning it was 0 out of 24. And asking
it to state the rule before saying yes or no made it worse, so I removed it. The self-contradiction is rarer but **not
solved**: it still shows up on questions that count calendar days.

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
uv run python -m ccnl_assistant.evaluation risposte --serie verifica   # held-out questions
```

The script also counts questions refused by mistake: a system that always says "I don't know" would otherwise get full marks
on refusals.

## Design choices

- **One chunk per article**, split only if it is long. An article covers one topic and is the unit people cite. Fixed-size chunks would cut
  tables in half and blur the citation.
- **The date filter runs before the search.** Articles from other versions are never candidates, so the LLM cannot mix them up.
- **The user picks the date.** Letting the LLM infer it from the question is handier but harder to verify.
- **Citations are checked in code, not just requested in the prompt.** One article the LLM was never given is enough to
  reject the answer.
- **Local embeddings** (`multilingual-e5-small`): no key and no GPU. The lighter multilingual MiniLM truncates at 128 tokens,
  and the longest sample article has 183.
- **No approximate vector index.** With about a thousand rows exact search is fast, and an approximate index combined with a date filter
  can drop results.

## Limitations

- The sample corpus is tiny: 16 or 17 articles per version, so five results already cover almost a third of it. recall@1 says more than recall@5.
- The question sets are small: one question moves a score by 4 to 6 points.
- The questions and expected answers were written by the author of the system, not by independent users.
- The citation check proves the article was retrieved, not that it supports the answer. That is what the evaluation is for.
- A question that mentions a year is still answered for the selected date.
- One agreement at a time: search does not filter by CCNL yet.
- Annexes of the real agreement are not loaded.
- Each question takes two LLM calls.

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

LangGraph for multi-step questions, an MCP server for calculations such as accrued holidays, Airflow for scheduled updates,
Snowflake as the warehouse, deployment on AWS.
