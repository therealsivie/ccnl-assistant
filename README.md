# CCNL Assistant

Chat with an Italian collective labour agreement (CCNL). Every answer **quotes the exact clause it comes from**, or is an
honest "I don't know". Dates and amounts are computed by code, not by the LLM. Pick an agreement and a
date, and it answers from the version in force on that day.

Example, from the agreement for data-processing centres: the meal voucher is worth 8 euros today and was worth 6 in June 2025.
Same question, two dates, two versions of the same article.

[![The online demo: the voucher is 8 euros today and 6 in June 2025, the cited article opens, and a question the agreement does not cover gets "I don't know"](docs/demo.gif)](https://www.leonardosivieri.it/ccnl/)

It has been measured on four real agreements: data-processing centres, commerce, domestic work and temporary work agencies
([results](#results)). **[Try the chat demo](https://www.leonardosivieri.it/ccnl/)** (in Italian): recorded answers need no key. [How it differs from the app](#online-demo).

> The agreements in [`data/`](data) are **invented**; the texts of the real ones are not in this repository. This is a portfolio
> project, **not legal advice**.

## Run it

```bash
cp .env.example .env    # then set LLM_API_KEY
docker compose up       # http://localhost:8000
```

The first build downloads the embedding model (about 500 MB). The LLM can be Anthropic or any OpenAI-compatible API,
including a local one: see [.env.example](.env.example).

![A chat about meal vouchers and notice periods: each answer quotes the clauses it relies on](docs/demo.png)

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
        R -->|top 8| L[LLM reads the rule] --> G{Quoted clauses and<br>numbers in the article?}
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

Pay tables often sit in an annex or in a separate document, and change more often than the agreement. [`tabelle.py`](scripts/tabelle.py)
reads the ones for commerce and domestic work without an LLM. **Each table has its own validity dates**, so an old wage is never a
candidate. For commerce, code checks that every wage equals the previous one plus the increase written in the agreement: 100 checks, no
mismatch, and two totals misprinted in the official PDF.

## Online demo

[`demo/`](demo) is a chat for any PHP hosting, with one conversation per agreement and one for people who do not know theirs. It opens on recorded answers, free to browse. A
visitor can switch the LLM on by pasting their own Anthropic key, which is sent with each question and never stored.

```bash
php -S 127.0.0.1:8013 -t demo      # try it locally
python scripts/demo.py             # rebuild the page data, never calls the LLM
python scripts/demo.py reali       # add the real agreements found in data/reali/
```

In this repository the page has only the invented agreement, with 54 recorded answers. The files with the real texts are ignored by git and
uploaded only to the website, where visitors can open a cited article but not download the full text.

Every push to `main` that changes `demo/` [publishes it](.github/workflows/deploy.yml) once its tests pass. The hosting blocks FTP from GitHub, so
the workflow sends a signed archive over HTTPS to [a small script](demo/_deploy/hook.php), which never touches the files that exist only on the
server.

**It searches differently from the app**, because the embedding model cannot run on PHP hosting. The LLM rewrites the question and picks
articles from the index by meaning, BM25 adds others, and up to 12 are passed on, plus at most three found with
the visitor's own words and the clause that says who the rules apply to. BM25 alone failed on "minimo tabellare", which one
agreement calls "paga base nazionale conglobata". Citation checks and calculations are rewritten in PHP, and
[a test](tests/test_demo_php.py) compares them with the Python ones.

**It also reads the date from the question**, as the app does. "In 2024" selects the agreement in force then; "I was hired in
2020" must not. Code checks the date, filters the articles, and the chat shows the day used, so a wrong guess is visible.

**It can work out the agreement too.** In the chat "Non so quale contratto", one more LLM call picks it from what the visitor says about their
job, and must copy the words it relied on. If code cannot find them in the visitor's messages, the demo asks instead of guessing. The chat
shows those words, and the visitor can switch agreement.

One run on the four real agreements (137 questions, 276 LLM calls, about $0.42):

| Question set | Correct answers | Correct refusals |
| --- | --- | --- |
| [Data-processing centres](eval/risultati/demo-ced.md) | 18 of 18 | 4 of 4 |
| [Commerce](eval/risultati/demo-commercio.md) | 25 of 25 | 3 of 3 |
| [Domestic work](eval/risultati/demo-domestico.md) | 19 of 19 | 4 of 4 |
| [Temporary work agencies](eval/risultati/demo-somministrazione.md) | 15 of 15 (first run: 14) | 2 of 2 |
| [Questions that mention a period](eval/risultati/demo-date.md) | 8 of 8 (first run: 7) | 2 of 2 |
| [Questions about the previous agreement](eval/risultati/demo-precedente.md) | 4 of 5 | 3 of 3 |
| [Rules that nearly cover the case](eval/risultati/demo-dedotte.md) | 7 of 7 | 4 of 4 |
| [Similar cases, written to check that fix](eval/risultati/demo-casi-simili.md) | 3 of 3 | 3 of 3 |
| [Follow-up questions in a chat](eval/risultati/demo-chat.md) | 10 of 10 (first run: 9) | 2 of 2 |

Then 18 questions sent without saying which agreement applies (45 LLM calls, about $0.04):

| Question set | Right agreement, or right to ask | Correct answers | Correct refusals |
| --- | --- | --- | --- |
| [Agreement worked out from the question](eval/risultati/demo-contratto.md) | 18 of 18 (first run: 17) | 12 of 12 (first run: 11) | 6 of 6 |

The miss was my check, not the LLM: it copied "la signora che mi pulisce casa" where the question said "alla signora", so the demo asked which
agreement. Code now forgives a different article at the start of the copied words, nothing else, and I asked only that question again. I wrote
these questions myself and they are few: real visitors will describe their jobs in less tidy ways.

**Measured again with longer articles.** The demo now gets articles whole up to 20,000 characters, like the app. This changed what the LLM
reads for 61 of the 155 questions, so I asked only those again (62 calls, about $0.17), keeping the articles picked in the first run. The
tables above include them. One wrong refusal became a right answer and no answer got worse in the end, but on average the LLM now reads
about 36% more text per question.

**What the first run of the 137 questions got wrong.** Two misses came from one bug in my own check, which rejected harmless words such as "how much" when the LLM
completed a question. I fixed it and asked only those two again. In one of them the metric had counted as correct an answer about dismissal
instead of resignation, because the number was in it: I found it by reading. One correct answer was marked wrong because it said "at the most
they are ten", a wording the expected values did not include; I added it.

**Still open.** The old pay table expired five months before the agreement did, so the LLM flags its own correct answer as deduced and the demo
says "I don't know".

**Complete answers: 9 of 10.** For ten questions I also check that the answer does not leave out part of the rule. The incomplete one is about
paid leave in a shop: it mentions the hours that replace abolished public holidays, but not that they are 32.

The demo remembers the last four exchanges: they stay in the page and are sent with the next question. When it completes a question, it shows
how it understood it. Results vary between runs: the question about the old pay table was answered correctly in earlier ones.

Earlier problems that led to changes, made after seeing the errors:

- **"What was the voucher like under the previous agreement?" got "I don't know".** The LLM had the right articles, but looked for an even older
  agreement. Telling it when the question was asked did not help. Now the first call also removes the period from the question.
- **Answers deduced by joining clauses.** Asked about vouchers for remote work under the old agreement, the demo said "yes" by joining two real
  clauses, although neither gives the rule. Now the LLM must declare when an answer is deduced, and code turns it into a refusal. This relies on
  the LLM being honest about it, so it is weaker than the citation check.
- **"Ticket" is both a meal voucher and a health charge.** Once the first call picked the second meaning, and the demo gave a wrong answer with a
  genuine quote. Now code discards a rewritten question that contains words or numbers the visitor did not write.
- **A right answer was refused over one letter.** The agreement has a grammar mistake that the LLM corrects while copying. Code now accepts one
  word with a different final vowel, in a quote of at least 12 words, never a number, and shows the agreement's own text.

To pay for the visitors' questions, copy `demo/llm/configurazione.esempio.php` to `configurazione.php` and add a key. It stays on the server,
with daily, monthly and per-visitor limits.

## Results

[30 questions](eval/domande.jsonl), written before the retriever: 25 have an answer, 5 do not. Some are deliberately
awkward, such as a pay table that only applies from a later date.

**Retrieval**, on the 25 questions with an answer ([every miss](eval/risultati/ricerca.md)):

| Method | recall@1 | recall@3 | recall@5 | recall@8 |
| --- | --- | --- | --- | --- |
| BM25 | 0.76 | 0.88 | 0.96 | **1.00** |
| Vectors | **0.88** | **0.96** | 0.96 | 0.96 |
| Hybrid (used by the app) | 0.80 | 0.92 | 0.96 | **1.00** |

Hybrid search did **not** beat plain vectors here. The questions are phrased the way an employee would ask them, so they
share few words with the agreement; BM25 then latches onto common words like "days", and rank fusion gives its vote the
same weight. At recall@1 the gap is two questions out of 25, too small to call a winner. I kept hybrid because it was the design chosen
up front, and picking the winner on the same questions used to measure it would overstate the result.

**Answers**, with `claude-haiku-5-5`, one run of the current code:

| Question set | Correct answers | Correct refusals |
| --- | --- | --- |
| [Main](eval/domande.jsonl) | 25 of 25 | 5 of 5 |
| [Held-out](eval/domande-verifica.jsonl) | 15 of 16 | 4 of 4 |
| [Calculations](eval/domande-calcoli.jsonl) | 13 of 13 | 1 of 1 |
| [Everyday wording](eval/domande-parlato.jsonl) | 13 of 16 | 4 of 4 |
| Real: [data-processing centres](eval/domande-ced.jsonl) | 18 of 18 (first run: 17) | 4 of 4 |
| Real: [commerce](eval/domande-commercio.jsonl) | 25 of 25 (first run: 24) | 3 of 3 |
| Real: [domestic work](eval/domande-domestico.jsonl) | 18 of 19 | 4 of 4 |
| Real: [temporary work agencies](eval/domande-somministrazione.jsonl) | 15 of 15 | 2 of 2 |
| [Questions that mention a period](eval/risultati/risposte-date.md) | 8 of 8 | 2 of 2 |
| [Questions about the previous agreement](eval/risultati/risposte-precedente.md) | 4 of 5 | 3 of 3 |
| [Follow-up questions in a chat](eval/risultati/risposte-chat.md) | 10 of 10 | 2 of 2 (first run: 1) |
| [Rules that nearly cover the case](eval/risultati/risposte-dedotte.md) | 6 of 7 | 4 of 4 (first run: 3) |
| [Similar cases](eval/risultati/risposte-casi-simili.md) | 3 of 3 | 3 of 3 |

**An earlier version of this page said that no answer gave a wrong figure. That was not true.** Asked about June 2024, the app gave a base pay of
€ 1.816,30, which started only in September, and named the right one, € 1.794,68, at the end. The metric found the right figure in the text
and counted the answer as correct. I then read every answer in the app and demo results whose first figure is not the expected one, and found
no other wrong figure. Now, when an answer names an amount that starts after the day of the question, code asks once more and picks the amount
itself.

**The evaluation now flags that kind of answer.** If an answer counted as correct opens with a different amount from the expected one, the
report lists it to be read by hand. It flags none of the current answers to the 80 questions about an amount (app and demo). On every earlier version of the results saved
in git it flags four: the wrong one above, and three that named another date's amount first but then gave the right one. It covers euros
only, because with days and hours it was all false alarms ("on a five-day week, 22 days"), and it misses a wrong amount that comes after
the right one.

The seven misses left are refusals, and two answers leave out part of the rule. The first eight sets scored 147 of 147 before the app learned to
read periods and to refuse deduced answers, and 142 now. Three of the seven misses are caused by the new "deduced" check, and it stopped at least
two answers that the agreement does not give. The others:

- Twice the search missed the article (a pay rise after two years in a family, vouchers on sick days).
- Twice the LLM itself said that the text does not give the rule.

I have not tuned the instructions on these questions, because a fix made for a few known cases proves nothing about the next ones.

**This does not mean it is always right.**

- The sets are small, and the errors found on them guided the fixes, so none of them is an independent check any more.
- LLMs vary between runs. While fixing the last errors, a few questions flipped between a right answer and "I don't know" when repeated
  16 times. One, about pay on public holidays, was still refused 3 times out of 16.
- "Correct" means that the expected value is in the answer. Some answers about paid leave are marked correct although they leave out part
  of the rule, such as the hours that replace abolished public holidays, or the hourly allowance for baby sitters on top of their pay.

When in doubt the system is built to refuse: a missing answer does less harm than a wrong one.

Every answer: [main](eval/risultati/risposte.md), [held-out](eval/risultati/risposte-verifica.md),
[calculations](eval/risultati/risposte-calcoli.md), [everyday wording](eval/risultati/risposte-parlato.md),
[data-processing centres](eval/risultati/risposte-ced.md), [commerce](eval/risultati/risposte-commercio.md),
[domestic work](eval/risultati/risposte-domestico.md), [agencies](eval/risultati/risposte-somministrazione.md).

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
| A pay table that starts next year was quoted as current in three runs out of three, even though the prompt forbids it | The LLM reports the start date it read, and code compares it with the chosen date |
| "The articles don't say", with a real quote attached, counted as an answer | The LLM must state whether the rule is in the text; if not, the answer is a refusal |
| A correct amount was rejected because the table says "€ 1.649,30" and the LLM wrote "1.649,30 euro" | Code compares the number and ignores the currency |
| An article that says "smart working is not telework" reached the LLM in pieces, without that sentence: twice it applied one rule to the other | Articles are now passed whole up to 20,000 characters instead of 8,000 |
| A pay table with four dates: the LLM opened with an amount not yet in force, and the metric **scored it as correct** | If an answer names a later start date without using the calculation, code asks again |
| An amount with one start date was replaced by the calculated one, and the allowance mentioned next to it was lost | With a single date code checks the figure and the date, and keeps the LLM's sentence |
| A right quote was rejected because it copied the title of a list and the line needed, skipping those between | [Code accepts it](src/ccnl_assistant/elenchi.py) and shows the cut, unless a skipped line is another title or has the same label: "Group C" is 20 days under one title and 30 under the next |
| "Is 4 October a holiday?" was read as October 2027, when the agreement has ended | A day without a year means the closest one covered by the agreement |
| With 260 articles instead of 16, five results sometimes missed the right one | The LLM now receives eight |

For the "ticket" one I wrote the everyday-wording questions first: 13 to 15 of 16 before, 16 of 16 after. My first idea, giving BM25
only the rewritten question, helped on the invented agreement but hurt on the real one, which does say "ticket": the right article
was in the top five 47 times out of 54 instead of 54. I chose the final version by comparing four options on all the question sets,
so none of them is an independent check of this fix.

Two other things I tried did not survive. Asking the model to write out its reasoning in a JSON field improved the scores, but on one
question the provider's safety filter cut off 7 requests out of 12; with built-in reasoning it was 0 out of 24. And asking
it to state the rule before saying yes or no made it worse, so I removed it.

### On real agreements

Four real agreements are loaded so far. The [tracker](docs/traccia-ccnl.md) (in Italian) lists all 1,166 in force and how far each one is.
Retrieval with the hybrid method, using the question as typed:

| Agreement | recall@1 | recall@5 | recall@8 |
| --- | --- | --- | --- |
| Data-processing centres, 18 questions | 0.67 | 0.89 | 1.00 |
| Commerce, 25 | 0.60 | 0.92 | 0.92 |
| Domestic work, 19 | 0.47 | 0.89 | 0.95 |
| Temporary work agencies, 15 | 0.87 | 1.00 | 1.00 |

In the app the LLM also rewrites the question: in that setting the right article was missing from the first eight for 2 of the 77 questions.

The app was then asked the same 18 questions as the demo, without saying which agreement applies (45 LLM calls, about $0.024):

| Question set | Right agreement, or right to ask | Correct answers | Correct refusals |
| --- | --- | --- | --- |
| [Agreement worked out from the question](eval/risultati/risposte-contratto.md) | 18 of 18 | 12 of 12 (first run: 11) | 6 of 6 |

The miss was in the search. "I have the agreement for data-processing centres, level four: what is my base pay?" names the agreement, and for the
vectors that name resembles every article about such centres: the pay table was 2nd for BM25, 28th for the vectors and 17th after fusion. Code now
removes the agreement's name from the search, when at least three words of it appear in a row. As a wider check, without the LLM, I added the full
name to all the questions on the four agreements: the article was in the first eight 75 times out of 77 before and 77 after. Another idea, always keeping the
top BM25 results, made it worse. I then asked only that question again.

One answer counted as correct is badly worded: on Christmas pay it gives the right 60%, but opens by saying that the agreement has no specific
rate for Christmas, which is in its list of holidays.

The first one was the actual agreement for Italian data-processing companies (277 articles, some over 40,000 characters).
Its 2025 renewal lists only what changed, so [`converti_ced.py`](scripts/converti_ced.py) rebuilds the full text from two PDFs.
The text is not in this repo: [docs/ccnl-reali.md](docs/ccnl-reali.md) (in Italian) explains how to get it.

```bash
uv run python -m ccnl_assistant.evaluation ricerca                     # retrieval, no key needed
uv run python -m ccnl_assistant.evaluation risposte                    # citations and refusals, calls the LLM
uv run python -m ccnl_assistant.evaluation risposte --serie verifica   # or calcoli, parlato, ced...
```

The evaluation (not the app) stores LLM answers on disk and reuses them, so a repeated run costs nothing. The key covers everything the LLM receives, article text
included: if an agreement, the prompt or the model changes, the question is asked again. `--da-capo` ignores the stored answers, which is
needed to see how much they vary.

The script also counts questions refused by mistake: a system that always says "I don't know" would otherwise get full marks
on refusals.

## Design choices

- **One chunk per article**, split only if it is long. An article covers one topic and is the unit people cite. Fixed-size chunks would cut
  tables in half and blur the citation.
- **The agreement and date filters run before the search.** Articles from other agreements or versions are never candidates, so
  the LLM cannot mix them up.
- **The user picks the date, the question can change it.** If it mentions another period ("in 2023", "under the old agreement") the LLM
  works out the day, code filters the articles on it, and the page shows which day was used.
- **Deduced answers are refused.** Every quote can be true while no clause gives the rule: joining them is an interpretation.
- **Quotes are checked in code, not just requested in the prompt.** The article must be one the LLM was given, and the quoted
  clause must really be in it. One false quote is enough to reject the answer: the LLM is told which clause did not match and
  tries again, three times at most.
- **The scope of a rule travels with it.** Who is left out of an allowance can be written once, at the start of its section, where the
  search does not look. Code adds that article to the ones found.
- **The LLM reads, code computes.** The LLM extracts dates, thresholds and amounts; every number it takes from the agreement must
  appear in the cited article, and tested functions produce the result.
- **The server stores no chats.** The page sends the last exchanges, used only to complete questions like "and for level A2?".
  Code rejects a completed question with words or numbers that nobody wrote, and the page shows the one it used.
- **Local embeddings** (`multilingual-e5-small`): no key and no GPU. The lighter multilingual MiniLM truncates at 128 tokens,
  and the longest sample article has 183.
- **No approximate vector index.** With about a thousand rows exact search is fast, and an approximate index combined with a date filter
  can drop results.

## Limitations

- The sample corpus is tiny: 16 or 17 articles per version, so eight results cover half of it. There recall@1 says more than recall@8.
- The question sets are small: one question moves a score by 4 to 6 points.
- The questions and expected answers were written by the author of the system, not by independent users.
- The check proves that the clause exists, not that it is the right one or that no exception applies.
- Only four kinds of calculation run in code. For anything else the LLM still does the maths.
- Four real agreements have been evaluated, with 15 to 25 answerable questions each. A new one can be loaded, but needs its own questions to be trusted.
- Pay tables have to be added by hand when they come out: the ones for domestic work expire on 31 December 2026.
- PDF conversion has been tried on a handful of agreements, and the points it flags need a human look.
- Annexes of the real agreements are not loaded, apart from the pay tables of commerce and domestic work.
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

## To do

Updated by hand: new ideas go at the bottom of the right group.

**Understanding the question**

- [x] Demo: work out the agreement from the question ("I work in retail, how much notice..."). If the question does not say, ask.
- [x] Do the same in the app, with the same instructions (a test checks that both send the same request).
- [x] Measure it in the app: `evaluation risposte --serie contratto`.
- [ ] Go beyond matching words, in the demo too: agents that work out what is being asked, split it if needed and route each part to the
      right agreement, search or calculation.
- [x] Remember previous messages in the demo. The app already does.
- [x] App: show the completed question and check that its meaning has not changed, as the demo does.
- [x] App: read the date from the question, as the demo does.

**Quality**

- [x] Measure the dates that the demo reads from the questions, and repeat the data-processing questions.
- [x] Demo: answer questions about "the previous agreement".
- [x] Demo: refuse answers deduced by joining two clauses when neither gives the rule.
- [x] App: when a quote does not match, tell the LLM which one; add the article on the scope of a section, as the demo does.
- [x] App: refuse deduced answers too. The demo now takes its instructions from the app, and a test checks it.
- [x] Repeat all the measurements of the app with the new instructions.
- [x] Do not read a date that comes back every year ("is 4 October a holiday?") as a period.
- [x] Bring the longer articles to the demo, then measure it again.
- [x] Demo: stop a misread question from getting a wrong answer, as with "ticket" (meal voucher or health charge).
- [x] Accept a quote when the LLM only corrects a grammar mistake in the agreement, without loosening the check on figures.
- [x] Measure commerce, domestic work and agencies through the demo.
- [x] Detect incomplete answers, such as paid leave without the hours that replace abolished holidays. Only measured, on ten questions.
- [x] Metric: flag an answer that contains the right amount but opens with another one.
- [x] Accept a quote that skips lines of a list, without letting it join a heading to the wrong line.
- [ ] Get questions written by someone else, to have an independent check.

**Agreements**

- [ ] Load the 2027 pay tables for domestic work: the current ones expire on 31 December 2026.
- [ ] Load the logistics agreement: it is converted, but some rules apply only to cooperatives or artisans and the answer must say so.
- [ ] Convert the next agreements in the [tracker](docs/traccia-ccnl.md).

**Release**

- [x] Publish the demo and check that the hosting lets PHP call the LLM provider.
- [x] Add the project to the portfolio pages, in Italian and English.

**Later**

- [ ] MCP server that exposes the calculations.
- [ ] Scheduled updates with Airflow, Snowflake as the warehouse, deployment on AWS.

## License

[MIT](LICENSE). The Geist font has its own license, the [SIL Open Font License](src/ccnl_assistant/static/fonts/OFL.txt).
