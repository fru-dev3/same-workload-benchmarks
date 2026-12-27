# Reproduce test 001 (DuckDB vs Polars vs Pandas on NYC taxi trips)

Expected cost: **$0** (local machine, public data). Expected time: about 15 minutes of setup and download, then 30 to 60 minutes for the full benchmark on an 8 GB laptop.

## 1. Get the code and a Python environment

```bash
git clone https://github.com/fru-dev3/same-workload-benchmarks.git
cd same-workload-benchmarks/001-taxi-duckdb-polars-pandas
python3.12 -m venv .venv            # or: uv venv --python 3.12 .venv
.venv/bin/pip install -r requirements.txt
```

## 2. Download the data (2.1 GB, 37 files)

```bash
./download_data.sh
```

Files come from the official NYC TLC host (`d37ci6vzurychx.cloudfront.net`). The script checks every file against `data_manifest.csv`. If TLC republished a month since our run, it tells you, and your row counts may differ slightly.

## 3. Quick check (about 1 minute)

```bash
.venv/bin/python bench.py --sizes 1m --reps 1 --results /tmp/taxi-smoke
.venv/bin/python check_results.py /tmp/taxi-smoke/answers      # prints ALL ANSWERS MATCH
```

## 4. Full benchmark

Close heavy apps first. The runner waits until the machine is quiet (1-minute load under 4, at least 30% memory free, no video render running).

```bash
.venv/bin/python bench.py --sizes 1m 3m 6m 1y 3y --reps 5 --mem-limit-gb 5 --time-limit 600
.venv/bin/python check_results.py results/answers
.venv/bin/python summarize.py        # writes results/*.csv and charts/*.png
.venv/bin/python make_race.py        # writes charts/race.html (animated replay)
```

### What the runner does

- Every repetition starts a **fresh Python process** per tool. Run 1 in that process is **cold**, run 2 is **warm**.
- Tool order rotates each repetition (DuckDB, Polars, Pandas, then Polars, Pandas, DuckDB, ...).
- Memory is the macOS **physical footprint** of the process (what Activity Monitor shows as Memory), sampled every 0.1 s, plus the kernel's lifetime peak.
- A run is stopped and marked **did not finish** if its footprint passes 5 GB, if free system memory drops under 8%, or if it runs past 600 s. A tool that did not finish is not tried again at that size or larger.
- If a video render starts during a run, that run is thrown away and repeated.

### Changing the rules

- Bigger machine: raise `--mem-limit-gb` (we used 5 GB on an 8 GB machine so the OS and the runner keep room).
- Other sizes: edit `SIZES` in `jobs/common.py`.

## 5. The notebooks (what the film shows)

```bash
cd notebooks
python make_notebooks.py               # writes taxi_showdown.ipynb and the DuckDB UI files
./open_jupyter.command                 # JupyterLab with Polars and Pandas cells (DuckDB too)
./open_duckdb_ui.command               # DuckDB Local UI on the same files
```

The notebook numbers are single demo runs. The published numbers are the 5-repetition runs above.

Note: the DuckDB Local UI extension was not published for Intel Macs in DuckDB 2.0.x when we ran this, so the UI scene on our Intel test machine uses the DuckDB 1.5.6 command line app with the `ui` extension. All timed DuckDB numbers use DuckDB 2.0.1 from Python.
