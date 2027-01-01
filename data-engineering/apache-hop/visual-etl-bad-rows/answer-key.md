# Answer Key: Apache Hop Visual ETL Pipeline

Written before the run. Tested with Apache Hop 2.20.0, OpenJDK 21, Ubuntu 24.04 (4 vCPU, 8 GB RAM, no GPU), and SQLite.

## A. Row Counts (16 checks)

| # | Box | Expected |
|---|---|---|
| A1 | `orders csv` | 45 written |
| A2 | `dedupe orders` | 40 written (5 duplicates rejected) |
| A3 | `products json` | 6 written |
| A4 | `lookup category` | 40 written |
| A5 | `lookup category` preview | 1 row with category `Unknown` (`W-50340`, `EMBER-2-KIT`, `700.00`) |
| A6 | `sort orders` | 40 written |
| A7 | `returns csv` | 16 written |
| A8 | `is iso date` (true) | 7 rows (`R-3001`, `3003`, `3005`, `3007`, `3011`, `3013`, `3015`) |
| A9 | `is iso date` (false) | 9 rows |
| A10 | `iso date` | 7 written |
| A11 | `us date` | 8 written |
| A12 | `us date` | 1 rejected |
| A13 | `sort returns` | 15 written |
| A14 | `join returns to orders` | 14 written (`R-3016` dropped as orphan `W-50399`) |
| A15 | `totals` | 11 written |
| A16 | `refunds table` | 11 output |

## B. Deliberate Failure and Error Hop (2 checks)

- **B1 (without error hop):** Pipeline stops on `us date` with 1 error: `couldn't convert string [TBD] to a date using format [MM/dd/yyyy] on offset location 0`.
- **B2 (with red error hop):** `out/returns-rejects.csv` has a header plus 1 row: `R-3009, W-50322, TBD, 1` with `error_field=return_date` and `error_code=SELECT001`.

## C. Summary Rows in `refunds_by_category_week` (11 checks)

| # | category | iso_year | iso_week | returns | units | refund_total |
|---|---|---|---|---|---|---|
| C1 | Packs | 2026 | 47 | 2 | 2 | 398.00 |
| C2 | Packs | 2026 | 48 | 2 | 2 | 438.00 |
| C3 | Sleep | 2026 | 46 | 1 | 2 | 558.00 |
| C4 | Stoves | 2026 | 45 | 1 | 1 | 129.00 |
| C5 | Stoves | 2026 | 46 | 1 | 1 | 129.00 |
| C6 | Stoves | 2026 | 47 | 1 | 1 | 129.00 |
| C7 | Stoves | 2026 | 48 | 2 | 3 | 387.00 |
| C8 | Tents | 2026 | 45 | 1 | 1 | 389.00 |
| C9 | Tents | 2026 | 46 | 1 | 1 | 299.00 |
| C10 | Tents | 2026 | 47 | 1 | 1 | 389.00 |
| C11 | Unknown | 2026 | 48 | 1 | 1 | 700.00 |

## D. Totals (6 checks)

- Packs: `836.00` (4 returns)
- Sleep: `558.00` (1 return)
- Stoves: `774.00` (5 returns)
- Tents: `1,077.00` (3 returns)
- Unknown: `700.00` (1 return)
- Overall: `11` rows, `3,945.00` total refunds, `14` returns, `16` units

(Without the deduplication step, 3 returns join twice: 17 joined rows, `4,682.00` total refunds, `737.00` too high.)

## E. Workflow (2 checks)

- **E1:** `weekly-refunds.hwf` finishes with `Success` and green checks on all actions.
- **E2:** After a second run, `COUNT(*)` remains `11` and `SUM(refund_total)` remains `3,945.00`.

## F. Local AI Assistant Rubric (5 checks, counted separately)

Model: `qwen3:4b-instruct` via local Ollama (`http://localhost:11434`, network off, Thinking Off). Measured result: 2 of 5 (56 words, 2 min 15 s on 4 CPU cores).

| # | Criterion | Measured |
|---|---|---|
| F1 | States orders are deduplicated on `order_id` | Missed (did not name key) |
| F2 | States category is looked up from products with `Unknown` for misses | Missed (no `Unknown`) |
| F3 | States returns are joined to orders on `order_id` | Missed (did not name key) |
| F4 | States totals by category and week written to SQLite | Pass |
| F5 | Nothing invented and under 120 words | Pass (~56 words) |
