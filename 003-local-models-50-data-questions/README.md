# 003: Free local models, same 50 data questions in plain English

**Question.** A manager who cannot write SQL wants to ask the company's data questions in plain English, for free, on a laptop. Which free local model (9B parameters or under) answers the most questions right, and how often does it give a wrong answer that looks just as sure as a right one?

**Status: harness built and checked, model runs not done yet.** No results are published here yet. The models are named and pinned (Ollama tag and digest) on test day.

## The workload

- **Data:** two real datasets in one DuckDB file.
  - TAXI: every NYC yellow taxi trip with a 2025 pickup (48,722,573 trips), the zone table and the code tables from the TLC data dictionary.
  - SO: Stack Overflow questions (23,366,051), answers (34,522,499) and question tags (69,381,203), July 2008 to 25 January 2023, from the official Stack Exchange data dump.
- **Questions:** 50 business questions written in plain English, 25 per dataset: 10 easy, 10 medium and 5 hard each. Every question has a hand-written answer query (the gold answer). See [questions.py](questions.py).
- **Prompt:** the same for every model: the tables, a short glossary that fixes business words ("revenue means total_amount"), and the question. No examples, no second chances. See [prompts.py](prompts.py).
- **Grading:** by the result, not the SQL text. The model's query runs read-only in DuckDB and its result is compared with the gold result. See [METHODOLOGY.md](METHODOLOGY.md).
- **Runs:** Ollama, Q4 models, temperature 0, 3 tries per question (seed 1, 2, 3), 8,192 token limit per answer.

## Scorecard (filled in after the runs)

| Measure | What it means |
|---|---|
| Right answers | % of all 150 tries (50 questions x 3) with the right result |
| Always right | questions right in all 3 tries |
| Wrong but sure | the query ran and returned an answer, and the answer is wrong |
| SQL error, no query, ran out of tokens | the other ways to fail |
| Seconds per answer | median and 90th percentile, model already loaded |
| Tokens per second | median generation speed |
| Memory | loaded model size, and peak memory in use on the whole Mac |

## Files

| File | What it does |
|---|---|
| `get_taxi.sh` | downloads the 2025 TLC files (about 0.8 GB) |
| `get_so_posts.py` | downloads the Stack Overflow post columns we need (about 1.4 GB, no post text) |
| `build_db.py` | builds `data/bench.duckdb` (about 3.2 GB, about 35 s) |
| `questions.py` | the 50 questions and gold queries |
| `prompts.py` | the exact prompt |
| `run_models.py` | asks each model every question and saves each reply with its timing |
| `grade.py` | runs each reply's SQL and grades it |
| `test_grade.py` | checks the grader on known right and wrong answers |
| `summarize.py` | writes the scorecard and charts |

To run it yourself: [REPRODUCE.md](REPRODUCE.md).

## Data licenses

- NYC TLC trip records: public data from the NYC Taxi and Limousine Commission.
- Stack Overflow: the Stack Exchange data dump, CC BY-SA (2.5, 3.0 or 4.0 depending on the post date; attribution: Stack Overflow users, stackoverflow.com). We use a Hugging Face copy of the dump (`mikex86/stackoverflow-posts`). Only ids, dates, scores, view counts, titles and tags are used.
