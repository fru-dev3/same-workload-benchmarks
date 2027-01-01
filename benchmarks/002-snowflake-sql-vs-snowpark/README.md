# 002: The same daily revenue report, built twice in Snowflake: SQL worksheet vs Snowpark Python

**Question.** You need one daily revenue table in Snowflake. Should you write it in a SQL worksheet or in Snowpark Python? What does each cost in time, credits, dollars per month and lines of code, and when does the choice matter?

**Status.** Code and method are public. Results are not published here. You can run the test on your own Snowflake account with [REPRODUCE.md](REPRODUCE.md).

## The job

One table, `DAILY_REVENUE`, with one row per ship day, region and customer segment: line items, gross revenue, net revenue (after discount), tax, and a sales commission with four tiers (1% of a line's net value under 1,000; 2% under 10,000; 3% under 50,000; 4% from 50,000). It joins five tables: line items, orders, customers, nations, regions.

## Four ways to build it

| Version | File | How the commission rule runs |
|---|---|---|
| SQL worksheet | `worksheets/daily_revenue.sql` | `CASE WHEN` in SQL |
| Snowpark DataFrame | `worksheets/daily_revenue_snowpark.py`, `variant="dataframe"` | `F.when(...)` chain, which Snowpark turns into SQL |
| Snowpark + Python UDF | same file, `variant="udf"` | a plain Python function, row by row |
| Snowpark + vectorized UDF | same file, `variant="vudf"` | a pandas function on batches of rows |

All four write the same table, and the runner checks that their totals match after every scale.

## Data, and why

`SNOWFLAKE_SAMPLE_DATA.TPCH_SF1`, `TPCH_SF10` and `TPCH_SF100`: 6.0 million, 60 million and 600 million line items. This sample data is in every Snowflake account, so there is nothing to load or pay for, and anyone can rerun the exact same input. It is **TPC-H-derived** data. This is not a TPC-H benchmark (see the TPC note in [METHODOLOGY.md](../METHODOLOGY.md)).

## Setup

| | |
|---|---|
| Account | 30-day trial, AWS US East (Ohio), Snowflake 10.44.109 |
| Warehouse | own X-Small warehouse `BENCH_XS_WH`, auto-suspend 60 s, nothing else running on it |
| Cache | `USE_CACHED_RESULT = FALSE`; warehouse suspended before every cold run (drops its local data cache) |
| Client | Python 3.11.15, snowflake-snowpark-python 1.60.0, connector 4.8.1 |
| Repetitions | 5 per version and scale, cold and warm, version order rotates |
| Features | generally available features only |
| Date | 2026-12-26 |

Pricing used for dollars: X-Small uses 1 credit per hour, per-second billing, 60 s minimum per resume (Snowflake docs). Dollars use $2.00 per credit, the on-demand Standard edition price for AWS US East (Ohio) in Snowflake's pricing guide. On Enterprise ($3.00) multiply by 1.5. Your price may differ.

## Reproduce

See [REPRODUCE.md](REPRODUCE.md). Expected cost: about 2.5 credits for SF1, SF10 and SF100.

## Disclaimer

Independent test, not sponsored or reviewed by Snowflake. Measured on one trial account, one region and one warehouse size, on one date. Snowflake is a trademark of Snowflake Inc.
