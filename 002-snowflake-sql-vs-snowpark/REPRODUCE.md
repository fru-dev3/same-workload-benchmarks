# Reproduce test 002 (Snowflake: SQL worksheet vs Snowpark Python)

Expected cost: **about 2.5 Snowflake credits** for SF1, SF10 and SF100 at 5 repetitions on an X-Small warehouse (our run: 0.72 credits for SF1 plus SF10, 1.69 for SF100, estimated from warehouse resume cycles). A new 30-day trial account comes with free credits. The runner stops itself at `--budget-credits` (default 4).

The data is `SNOWFLAKE_SAMPLE_DATA`, which every Snowflake account has, so there is nothing to load. It is TPC-H-derived data (see the TPC note in `METHODOLOGY.md`).

## 1. Snowflake side

You need a role that can create a warehouse, a database and temporary functions. The runner creates:

- warehouse `BENCH_XS_WH`: X-Small, `AUTO_SUSPEND = 60`, `STATEMENT_TIMEOUT_IN_SECONDS = 900`
- database `BENCH_LAB`, schema `S002` (only the four report tables)

## 2. Client side

```bash
git clone https://github.com/fru-dev3/same-workload-benchmarks.git
cd same-workload-benchmarks/002-snowflake-sql-vs-snowpark
python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Add a named connection to `~/.snowflake/connections.toml` (see the Snowflake docs for the format; key-pair auth recommended). Never commit that file.

## 3. Run

```bash
.venv/bin/python bench_snowflake.py --connection <your-connection> --scales TPCH_SF1 --reps 1 --results /tmp/sf-smoke   # about 3 minutes
.venv/bin/python bench_snowflake.py --connection <your-connection> --scales TPCH_SF1 TPCH_SF10 --reps 5
.venv/bin/python summarize.py --price-per-credit 2.00
```

### What the runner does

- Four ways to build the same daily revenue table: **SQL** (`worksheets/daily_revenue.sql`), **Snowpark DataFrame**, **Snowpark with a Python UDF**, **Snowpark with a vectorized (pandas) UDF** (`worksheets/daily_revenue_snowpark.py`).
- Session setting `USE_CACHED_RESULT = FALSE`, so no run is answered from the result cache.
- For each repetition and version: suspend the warehouse (this also drops its local data cache), resume it, run once (**cold**), run again (**warm**), suspend.
- Order of the versions rotates each repetition.
- Every query is tagged. At the end the runner saves `QUERY_HISTORY_BY_SESSION` (server time, compile time, execution time, bytes scanned) and `WAREHOUSE_METERING_HISTORY` (credits).
- After each scale it checks that all four tables hold the same totals.

### Credits and dollars

- X-Small uses 1 credit per hour, billed per second with a 60 second minimum each time the warehouse resumes (Snowflake docs, warehouse considerations).
- `summarize.py` reports a **standalone daily job** cost: run time plus 60 s idle before auto-suspend, at least 60 s, times 30 days.
- Dollars use `--price-per-credit`. We used $2.00, the on-demand Standard edition price for AWS US East (Ohio) in Snowflake's pricing guide (https://www.snowflake.com/pricing/pricing-guide/). On Enterprise ($3.00) multiply every dollar figure by 1.5. Your contract price may differ.

## 4. Snowsight (what the film shows)

- SQL worksheet: paste `worksheets/daily_revenue.sql`, run.
- Python worksheet: paste `worksheets/daily_revenue_snowpark.py`, set Handler to `main`, add packages `pandas` and `numpy`, run.
- Compare in **Monitoring > Query History** (filter by warehouse `BENCH_XS_WH`) and open **Query Profile** for each.
