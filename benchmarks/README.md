# Same workload. Same rules. Real results.

Open, reproducible head-to-head tests of data tools. Each folder is one test: the same job for every tool, idiomatic code, 5 or more runs, cold and warm, and every number traceable to a raw log in this folder.

| # | Test | Question | Status |
|---|---|---|---|
| 001 | [DuckDB vs Polars vs Pandas](001-taxi-duckdb-polars-pandas/) | Your laptop vs 3 years of NYC taxi trips: who answers 5 real questions fastest, and who runs out of memory first? | results published |
| 002 | [Snowflake: SQL worksheet vs Snowpark Python](002-snowflake-sql-vs-snowpark/) | The same daily revenue report built twice: time, credits, dollars per month, lines of code | code and method published, results not published |
| 003 | [Free local models, 50 data questions](003-local-models-50-data-questions/) | Which free model (9B or under) answers the most plain-English data questions right, and how often is it wrong but sure? | harness published, runs pending |

Each test folder has:

- `README.md`: the question, setup, versions, sizes, prices, date, results and caveats
- `REPRODUCE.md`: exact steps and expected cost
- the job code for every tool, the runner, the summary script
- `results/`: raw run logs (JSON lines) and summary CSVs
- `charts/`: the charts used in the video

Rules for every test: [METHODOLOGY.md](METHODOLOGY.md). Found something unfair? Open an issue with the change and we will rerun.

License: MIT.
