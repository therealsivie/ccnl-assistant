# CCNL Assistant

Ask a question about an Italian collective labour agreement (CCNL) and get an answer that **cites the article it
comes from**, or an honest "I don't know". Pick a date and it answers from the version in force on that day.

Example: the meal voucher is worth 8 euros today and was worth 7 in 2023. Same question, two dates, two different
articles cited.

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
        Q[Question + date] --> F[Articles in force<br>on that date]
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

**Answers** (citations and refusals): **not measured yet**. The script is ready and needs an LLM key.

```bash
uv run python -m ccnl_assistant.evaluation ricerca    # retrieval, no key needed
uv run python -m ccnl_assistant.evaluation risposte   # citations and refusals, calls the LLM
```

The second script also counts questions refused by mistake: a system that always says "I don't know" would otherwise
score 5 out of 5 on refusals.

## Design choices

- **One chunk per article.** An article covers one topic and is the unit people cite. Fixed-size chunks would cut
  tables in half and blur the citation.
- **The date filter runs before the search.** Articles from other versions are never candidates, so the LLM cannot mix them up.
- **The user picks the date.** Letting the LLM infer it from the question is handier but harder to verify.
- **Citations are checked in code, not just requested in the prompt.** One article the LLM was never given is enough to
  reject the answer.
- **Local embeddings** (`multilingual-e5-small`): no key and no GPU. The lighter multilingual MiniLM truncates at 128 tokens,
  and the longest article here has 183.
- **No approximate vector index.** With 33 rows exact search is instant, and an approximate index combined with a date filter
  can drop results.

## Limitations

- The corpus is tiny: 16 or 17 articles per version, so five results already cover almost a third of it. recall@1 says more than recall@5.
- With 25 questions, a single one moves a score by 4 points.
- The citation check proves the article was retrieved, not that it supports the answer. That is what the evaluation is for.
- A question that mentions a year is still answered for the selected date.
- One agreement at a time: search does not filter by CCNL yet.
- Real agreements are messier than the sample. [docs/ccnl-reali.md](docs/ccnl-reali.md) (in Italian) explains how to get
  them from the CNEL archive; their text is not republished here.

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
