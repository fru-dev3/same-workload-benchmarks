# Apache Hop Visual ETL Pipeline Demo

Part of [frudevplus](../../../README.md). Get just this project:

```bash
git clone --depth 1 https://github.com/fru-dev3/frudevplus.git
cd frudevplus/data-engineering/apache-hop/visual-etl-bad-rows
```

Companion files for the tutorial "Apache Hop: Build a Visual ETL Pipeline That Catches Bad Rows (Free, Local)".

All data is made up for Kettle Ridge Co., a fictional camping gear shop unrelated to Pentaho Kettle.

## What is in this folder

- `data/orders.csv`: 45 rows (40 November orders plus 5 planted duplicate rows; 1 order uses a SKU missing from `products.json`).
- `data/returns.csv`: 16 rows (mixed `yyyy-MM-dd` and `MM/dd/yyyy` dates, 1 planted bad date `TBD`, and 1 orphan order ID `W-50399`).
- `data/products.json`: 6 product SKUs and their categories.
- `steps/pipeline-build.md`: Step-by-step box settings for `refunds-by-category-week.hpl` and `weekly-refunds.hwf`.
- `sql/verify.sql`: SQLite verification queries run in Hop's Database perspective.
- `scripts/run-weekly.sh`: Example `hop-run.sh` wrapper script and cron line for scheduling.
- `prompts/ai-assistant.txt`: Local Ollama AI Assistant prompt and settings tested with network off.
- `answer-key.md`: Expected row counts, reject line, 11 summary rows, category totals, workflow check, and AI rubric.

## Requirements

- OpenJDK 21 (Hop 2.20.0 requires Java 21; avoid Adoptium/Temurin per Hop's supported JVM list)
- Apache Hop 2.20.0 client zip (`https://hop.apache.org/download/`)
- Optional (for the local AI Assistant test): Ollama with `qwen3:4b-instruct`

## Quick start

1. Create a Hop project named `kettle-ridge-etl` pointing to this folder (or copy `data/` into your project home) and create an empty `out/` directory.
2. Build `refunds-by-category-week.hpl` and `weekly-refunds.hwf` following `steps/pipeline-build.md`.
3. Run the pipeline once before adding the error hop to see `us date` stop on `TBD`, then add the red error hop to `returns rejects` and run again.
4. Check the metrics, `out/returns-rejects.csv`, and `sql/verify.sql` against `answer-key.md`.
