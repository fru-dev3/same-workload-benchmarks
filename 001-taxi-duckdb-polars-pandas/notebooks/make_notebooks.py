"""Write the filmable notebook and the DuckDB Local UI files.

  notebooks/taxi_showdown.ipynb    Jupyter: Polars and Pandas cells (DuckDB too), time and peak memory,
                                   then the official charts
  notebooks/duckdb_ui_setup.sql    creates views trips_1m ... trips_3y in notebooks/taxi.duckdb
  notebooks/duckdb_ui_cells.sql    the five questions as DuckDB UI notebook cells
Usage: python notebooks/make_notebooks.py   (data paths come from jobs/common.py)
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE.parent / "jobs"))
from common import SIZES, ZONES_CSV, files_for, window_for  # noqa: E402
import duckdb_job  # noqa: E402  (the SQL text only)


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n")}


def code(text):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": text.strip("\n")}


cells = [
    md("""
# Your laptop vs 3 years of NYC taxi trips
**DuckDB vs Polars vs Pandas.** Same 5 questions, same files, same machine (MacBook Pro 13-inch 2018, 8 GB RAM).

1. Busiest hours  2. Revenue by borough  3. Tip patterns  4. Airport trips  5. Month-over-month growth

Data: NYC TLC yellow taxi trip records (Parquet). 1 month = 3.5 million trips, 1 year = 48.7 million, 3 years = 128 million.
"""),
    code("""
from nb_helpers import show_code, run, race, official_table, official_chart
"""),
    md("## Polars: lazy scan, streaming engine"),
    code('show_code("polars")'),
    code('polars_1y = run("polars", "1y")'),
    md("## Pandas: read only the needed columns with pyarrow, then group"),
    code('show_code("pandas")'),
    code('pandas_1y = run("pandas", "1y")'),
    md("## Now 3 years: 128 million trips on an 8 GB laptop"),
    code('polars_3y = run("polars", "3y")'),
    code('pandas_3y = run("pandas", "3y")'),
    md("## DuckDB from Python (the same SQL as in the DuckDB UI)"),
    code('show_code("duckdb")'),
    code('duckdb_3y = run("duckdb", "3y")'),
    md("## The official numbers (5 clean runs each, quiet machine)"),
    code("official_table()"),
    code('official_chart("time_cold")'),
    code('official_chart("peak_memory")'),
    md("## Quick race (one demo run each, one after the other)"),
    code('race("1m")'),
]
nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                   "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
(HERE / "taxi_showdown.ipynb").write_text(json.dumps(nb, indent=1))

# DuckDB Local UI: a small database file holding only views over the Parquet files.
# Paths are relative to the test folder, so start the UI from there (open_duckdb_ui.command does).


def rel(p):
    return os.path.relpath(p, ROOT)


setup = ["-- Run once from the test folder: duckdb notebooks/taxi.duckdb < notebooks/duckdb_ui_setup.sql",
         f"CREATE OR REPLACE VIEW zones AS SELECT * FROM read_csv('{rel(ZONES_CSV)}');"]
for size in SIZES:
    start, end = window_for(size)
    files = ", ".join(f"'{rel(f)}'" for f in files_for(size))
    setup.append(f"CREATE OR REPLACE VIEW trips_{size} AS SELECT * FROM read_parquet([{files}], union_by_name = true)\n"
                 f"  WHERE tpep_pickup_datetime >= TIMESTAMP '{start}' AND tpep_pickup_datetime < TIMESTAMP '{end}';")
setup.append("CREATE OR REPLACE VIEW trips AS SELECT * FROM trips_1m;")
(HERE / "duckdb_ui_setup.sql").write_text("\n".join(setup) + "\n")

ui = ["-- DuckDB Local UI cells. Paste each block into its own cell. The UI shows the time of each cell.",
      "-- Cell 0: choose the size (trips_1m, trips_1y or trips_3y)",
      "CREATE OR REPLACE VIEW trips AS SELECT * FROM trips_3y;",
      "",
      "-- Cell 1: how many trips?",
      "SELECT count(*) AS trips FROM trips;"]
for i, (name, q) in enumerate([("busiest hours", duckdb_job.Q1), ("revenue by borough", duckdb_job.Q2),
                               ("tip patterns", duckdb_job.Q3), ("airport trips", duckdb_job.Q4),
                               ("month over month", duckdb_job.Q5)], start=2):
    ui += ["", f"-- Cell {i}: {name}", q.strip() + ";"]
(HERE / "duckdb_ui_cells.sql").write_text("\n".join(ui) + "\n")
print("wrote", HERE / "taxi_showdown.ipynb", HERE / "duckdb_ui_setup.sql", HERE / "duckdb_ui_cells.sql")
