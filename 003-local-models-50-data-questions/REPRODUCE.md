# Reproduce test 003 (free local models, 50 data questions)

Expected cost: **$0** (local machine, public data, free models). Disk: about 6 GB for data and the database, plus the models (about 2 to 6 GB each). Time: about 20 minutes of download and build, then roughly 10 to 60 minutes per model.

## 1. Code and Python

```bash
git clone https://github.com/fru-dev3/same-workload-benchmarks.git
cd same-workload-benchmarks/003-local-models-50-data-questions
python3.12 -m venv .venv            # or: uv venv --python 3.12 .venv
.venv/bin/pip install -r requirements.txt
```

## 2. Data and database

```bash
./get_taxi.sh                       # 2025 TLC files, checked against data_manifest.csv
.venv/bin/python get_so_posts.py    # Stack Overflow post columns, 58 files
.venv/bin/python build_db.py        # builds data/bench.duckdb and prints row counts
.venv/bin/python test_grade.py      # prints ALL OK
```

Expected row counts: taxi_trips 48,722,573; so_questions 23,366,051; so_answers 34,522,499; so_question_tags 69,381,203. If TLC republished a month, `get_taxi.sh` says so and a few gold answers may move slightly.

## 3. Models

Install [Ollama](https://ollama.com), start it (`ollama serve`), and pull the models named in the scorecard by tag. Check the digest against `results/runs/<model>.json`.

## 4. Run, grade, summarize

```bash
.venv/bin/python run_models.py --model <tag> [--model <tag> ...] --tries 3
.venv/bin/python grade.py
.venv/bin/python summarize.py       # results/scorecard.csv and .md, charts/*.png
```

A quick check of the whole chain with one small model and three questions:

```bash
.venv/bin/python run_models.py --model qwen2.5-coder:1.5b --tries 1 --only T01,T12,S11 --no-wait
.venv/bin/python grade.py
```

A stopped run picks up where it left off. Delete `results/raw/<model>/` to start a model again.
