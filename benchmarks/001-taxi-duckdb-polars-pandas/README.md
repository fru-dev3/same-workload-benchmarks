# 001: DuckDB vs Polars vs Pandas: 3 years of NYC taxi trips on an 8 GB laptop

**Question.** You have a laptop and a growing pile of real data. Which tool answers five everyday questions fastest, with the least memory, as the data grows from 1 month to 3 years of NYC taxi trips? And where does each tool stop?

## Answer (this job, this machine)

| Size | Trips | Fastest (cold, median) | Least memory | Pandas |
|---|---|---|---|---|
| 1 month | 3.5M | **Polars** 0.36 s | DuckDB 0.13 GB | finished, 2.81 s, 1.04 GB |
| 3 months | 11.2M | **Polars** 0.82 s | DuckDB 0.23 GB | finished, 10.54 s, 2.41 GB |
| 6 months | 24.1M | **Polars** 1.86 s | DuckDB 0.35 GB | **hit the 5 GB memory wall** |
| 1 year | 48.7M | **DuckDB** 4.77 s (Polars 5.05 s, ranges overlap) | DuckDB 0.47 GB | out (stopped at 6 months) |
| 3 years | 128.2M | **DuckDB** 10.12 s (Polars 11.30 s) | DuckDB 0.55 GB | out (stopped at 6 months) |

- **Overall winner for 3 years of trips on this 8 GB laptop: DuckDB.** 128 million trips, five questions, 10.1 s cold, 0.55 GB peak memory.
- **Use Polars instead when** your data is a few months (up to about 24M rows here): it was 1.4x to 3x faster than DuckDB up to 6 months.
- **Pandas** has the shortest job (70 lines vs 81 and 82) and works up to 3 months here, then passes our 5 GB memory limit.

## The job

Real public data: NYC TLC yellow taxi trip records (Parquet, from the official TLC CloudFront host), 2023-01 to 2025-12, plus the taxi zone lookup table. Five questions, the same filters for every tool:

1. Trips and average total fare by pickup hour
2. Trips and revenue by pickup borough (join with the zone table)
3. Card trips: average tip percent and share tipped, by distance band
4. Trips to or from JFK, LaGuardia and Newark: count, average total, average distance
5. Trips and revenue per month, with month-over-month revenue growth

Each tool runs the five questions on 1 month, 3 months, 6 months, 1 year and 3 years of files. Code is idiomatic for each tool, following its own docs (DuckDB: SQL on the Parquet files; Polars: lazy API with the streaming engine; Pandas: read only the needed columns with pyarrow, vectorized expressions). The job code sits between `# --- job start ---` and `# --- job end ---` in [`jobs/`](jobs/). After every size, [`check_results.py`](check_results.py) compares all answers: **all answers match** ([results/raw/answer-check.txt](results/raw/answer-check.txt)).

## Setup

| | |
|---|---|
| Machine | MacBook Pro 13-inch 2018 (Intel Core i5-8259U, 4 cores, 8 threads), 8 GB RAM, internal SSD |
| OS | macOS 15.8.2 |
| Software | Python 3.12.16, DuckDB 2.0.1, Polars 2.2.0, pandas 3.1.2, pyarrow 27.0.0, numpy 2.5.5 |
| Data | 37 Parquet files plus zone CSV, 2.16 GB for 3 years, checked against [data_manifest.csv](data_manifest.csv) (SHA-256) |
| Runs | 5 reps per tool and size, each in a fresh process: run 1 cold (new process), run 2 warm (same process), tool order rotates each rep |
| Memory | macOS physical footprint of the process, peak, sampled while it runs |
| Stop rules | footprint over 5 GB, system memory available under 8%, or over 600 s. A tool that stops is not tried at larger sizes. |
| Quiet gate | a run starts only when 1-minute load is 4 or lower, at least 30% memory is available and no video render is running |
| Date | 2026-12-27 |
| Cost | $0 (local machine, public data) |

## Scorecard

Total time for all 5 questions. Median of 5 runs, min to max in brackets. Peak memory is the highest of the 5 runs. Lines are the job code only.

| Size | Tool | Status | Cold, median (min to max) | Warm, median (min to max) | Peak memory | Job lines |
|---|---|---|---|---|---|---|
| 1 month | DuckDB | finished | 1.09 s (1.02 to 1.22) | 0.46 s (0.41 to 0.50) | 0.13 GB | 81 |
| 1 month | Polars | finished | 0.36 s (0.34 to 0.55) | 0.32 s (0.31 to 0.35) | 0.39 GB | 82 |
| 1 month | Pandas | finished | 2.81 s (2.73 to 3.27) | 2.60 s (2.49 to 2.69) | 1.04 GB | 70 |
| 3 months | DuckDB | finished | 1.70 s (1.51 to 1.83) | 0.96 s (0.93 to 0.99) | 0.23 GB | 81 |
| 3 months | Polars | finished | 0.82 s (0.81 to 0.83) | 0.81 s (0.79 to 0.84) | 0.79 GB | 82 |
| 3 months | Pandas | finished | 10.54 s (10.26 to 10.92) | 9.37 s (9.15 to 10.11) | 2.41 GB | 70 |
| 6 months | DuckDB | finished | 2.57 s (2.30 to 2.72) | 1.83 s (1.78 to 1.89) | 0.35 GB | 81 |
| 6 months | Polars | finished | 1.86 s (1.77 to 2.56) | 1.87 s (1.77 to 2.42) | 1.31 GB | 82 |
| 6 months | Pandas | stopped: memory footprint passed 5 GB | n/a | n/a | 5.04 GB | 70 |
| 1 year | DuckDB | finished | 4.77 s (4.64 to 5.34) | 3.81 s (3.72 to 4.99) | 0.47 GB | 81 |
| 1 year | Polars | finished | 5.05 s (3.76 to 5.77) | 4.83 s (3.85 to 6.36) | 1.74 GB | 82 |
| 1 year | Pandas | not run (stopped at 6 months) | | | | |
| 3 years | DuckDB | finished | 10.12 s (9.35 to 10.50) | 10.35 s (9.73 to 10.67) | 0.55 GB | 81 |
| 3 years | Polars | finished | 11.30 s (10.75 to 12.76) | 12.40 s (11.76 to 13.83) | 1.96 GB | 82 |
| 3 years | Pandas | not run (stopped at 6 months) | | | | |

Files: [scorecard.csv](results/scorecard.csv), per-step times [summary_steps.csv](results/summary_steps.csv), every process [summary_process.csv](results/summary_process.csv), raw [runs-20261227-003929.jsonl](results/raw/runs-20261227-003929.jsonl).

## Where Pandas breaks

At 6 months (24.1M trips, 408 MB of Parquet files) Pandas finished the first pass (cold) in 43.9 s with a peak of 4.65 GB. In the second pass in the same process it passed the 5 GB limit during question 3 and was stopped (peak 5.04 GB, 64.9 s after start). At 3 months it finished all 5 runs with a peak of 2.41 GB. Details: [breaking_point.json](results/breaking_point.json).

The 5 GB limit is a rule of this test, not a crash. It keeps an 8 GB laptop usable: during that one Pandas run, swap use already grew from 7.8 GB to 9.2 GB.

## Charts

| | |
|---|---|
| ![cold](charts/time_cold.png) | ![memory](charts/peak_memory.png) |
| ![warm](charts/time_warm.png) | ![3 years per question](charts/steps_3y.png) |

Dark versions for video are in [charts/dark/](charts/dark/). [charts/race.html](charts/race.html) replays the measured medians as a race (open with `?size=3y`, add `&names=0` to hide the names).

## Limits of this result

- One machine, one date. A faster laptop, more RAM, Apple silicon or another OS can change the order, mainly at small sizes where all three finish in seconds.
- The laptop was a normal machine, not a clean lab: other apps and a macOS background process (mediaanalysisd) were running, and 1.7 to 9.1 GB of swap was in use before runs. Every run started only after the quiet gate passed (load 2.1 to 4.0, 30 to 57% memory available). At 01:42, during the 4th 1-year rep, an idle desktop app was closed, which freed memory; the spread (min to max) shows the effect.
- The OS file cache cannot be cleared without admin rights, so "cold" means a new process, not a cold disk.
- Run 2 (warm) re-reads the files in the same process; it shows how much a tool gains from a warm process, not a cached result.
- Idiomatic default code, no tuning. Pandas could go further with chunking or other libraries, but then it is a different job.
- The DuckDB Local UI shown in the film needs DuckDB 1.5.6 on an Intel Mac (the UI extension is not published for 2.0.x on Intel macOS). All timed numbers use DuckDB 2.0.1 from Python.

## Reproduce

See [REPRODUCE.md](REPRODUCE.md): download script, pinned requirements, runner, summary and the notebooks. Expected cost: $0. Full run: 30 to 90 minutes on a similar laptop, depending on the quiet gate.

## Disclaimer

Independent test, not sponsored by DuckDB Labs, the Polars project or the pandas project. Data: NYC Taxi and Limousine Commission trip records, published as public data on nyc.gov. Measured facts with the setup above; your results will differ with your data and machine.
