"""Helpers for the filmable notebooks.

show_code(engine)     shows the engine's job code (the same file the benchmark runs)
run(engine, size)     runs the job in a fresh process, prints each question's time as it
                      finishes, watches peak memory, and stops the run at the 5 GB line
                      (the same rule as the benchmark), so a memory wall is safe to film.
race(size)            runs all three, one after the other, and draws the result
official_chart()      draws the clean-run numbers from results/scorecard.csv

Numbers shown in a notebook are a demo. The published numbers come from bench.py
(5 repetitions on a quiet machine), see results/.
"""
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "jobs"))

from common import QUESTIONS, SIZES  # noqa: E402
from memstat import footprint  # noqa: E402

LABEL = {"duckdb": "DuckDB", "polars": "Polars", "pandas": "Pandas"}
COLOR = {"duckdb": "#E8B10C", "polars": "#2F6FDE", "pandas": "#7B3FA0"}
SIZE_LABEL = {"1m": "1 month", "3m": "3 months", "6m": "6 months", "1y": "1 year", "3y": "3 years"}
STEP_LABEL = {"load": "load / scan setup", **{q: q.split("_", 1)[1].replace("_", " ") for q in QUESTIONS}}


def show_code(engine):
    from IPython.display import Markdown, display
    text = (ROOT / "jobs" / f"{engine}_job.py").read_text()
    body = text.split("# --- job start ---")[1].split("# --- job end ---")[0].strip()
    n = sum(1 for ln in body.splitlines() if ln.strip() and not ln.strip().startswith("#"))
    display(Markdown(f"**{LABEL[engine]}: {n} lines of job code**\n\n```python\n{body}\n```"))


def run(engine, size="1m", mem_limit_gb=5.0, quiet=False):
    """Run one engine once (cold, fresh process). Returns a dict with times and peak memory."""
    out = Path(tempfile.mkdtemp()) / "run.jsonl"
    cmd = [sys.executable, str(ROOT / "jobs" / "run_one.py"), "--engine", engine, "--size", size,
           "--runs", "1", "--out", str(out)]
    if not quiet:
        print(f"{LABEL[engine]} on {SIZE_LABEL[size]} of NYC yellow taxi trips")
    t0 = time.perf_counter()
    p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    peak, seen, stopped = 0, 0, ""
    steps = {}
    while p.poll() is None:
        try:
            cur, pk = footprint(p.pid)
            peak = max(peak, cur, pk)
        except Exception:
            cur = 0
        if cur > mem_limit_gb * 2**30:
            stopped = f"MEMORY WALL: passed {mem_limit_gb:g} GB of RAM, stopped"
            p.kill()
            break
        seen = _drain(out, seen, steps, quiet)
        time.sleep(0.1)
    p.wait()
    _drain(out, seen, steps, quiet)
    wall = time.perf_counter() - t0
    if not stopped and p.returncode != 0:
        stopped = "ERROR: " + (p.stderr.read() or "")[-300:]
    total = steps.get("total")
    res = {"engine": engine, "size": size, "total_s": total, "wall_s": round(wall, 2),
           "peak_gb": round(peak / 2**30, 2), "stopped": stopped, "steps": steps}
    if not quiet:
        if stopped:
            print(f"\n  {stopped} after {wall:.1f} s (peak {peak / 2**30:.2f} GB)")
        else:
            print(f"\n  TOTAL {total:.2f} s   peak memory {peak / 2**30:.2f} GB")
    return res


def _drain(path, seen, steps, quiet):
    if not path.exists():
        return seen
    with open(path) as f:
        lines = f.readlines()
    for line in lines[seen:]:
        r = json.loads(line)
        if r["step"] in STEP_LABEL or r["step"] == "total":
            steps[r["step"]] = r["seconds"]
            if not quiet and r["step"] != "total":
                print(f"  {STEP_LABEL[r['step']]:<22} {r['seconds']:8.2f} s   memory {r['footprint_mb'] / 1024:5.2f} GB")
    return len(lines)


def race(size="1m", engines=("duckdb", "polars", "pandas")):
    """One after the other (never at the same time, so they do not fight for RAM), then a chart."""
    results = [run(e, size) for e in engines]
    draw(results, f"Same 5 questions, {SIZE_LABEL[size]} of taxi trips (one demo run each)")
    return results


def draw(results, title, dark=True):
    import matplotlib.pyplot as plt
    plt.style.use("dark_background" if dark else "default")
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.5))
    names = [LABEL[r["engine"]] for r in results]
    colors = [COLOR[r["engine"]] for r in results]
    times = [r["total_s"] or 0 for r in results]
    a1.barh(names[::-1], times[::-1], color=colors[::-1])
    for k, r in enumerate(results[::-1]):
        a1.text(r["total_s"] or 0, k, "  out of memory" if r["stopped"] else f"  {r['total_s']:.1f} s", va="center")
    a1.set_xlabel("seconds, lower is better")
    a2.barh(names[::-1], [r["peak_gb"] for r in results][::-1], color=colors[::-1])
    for k, r in enumerate(results[::-1]):
        a2.text(r["peak_gb"], k, f"  {r['peak_gb']:.2f} GB", va="center")
    a2.set_xlabel("peak memory, GB")
    for a in (a1, a2):
        a.spines[["top", "right"]].set_visible(False)
    fig.suptitle(title)
    fig.tight_layout()
    plt.show()


def official_chart(which="time_cold", dark=True):
    """Show a chart made from the clean benchmark runs (results/ and charts/, dark copies in charts/dark/)."""
    from IPython.display import Image, display
    path = ROOT / "charts" / ("dark" if dark else "") / f"{which}.png"
    if not path.exists():
        path = ROOT / "charts" / f"{which}.png"
    if path.exists():
        display(Image(filename=str(path)))
    else:
        print("No official chart yet: run bench.py, then summarize.py")


def official_table():
    import pandas as pd
    path = ROOT / "results" / "scorecard.csv"
    if not path.exists():
        print("No official results yet: run bench.py, then summarize.py")
        return None
    df = pd.read_csv(path)
    cols = [c for c in ["size_label", "engine", "status", "cold_total_s_median", "warm_total_s_median",
                        "peak_mem_gb", "job_lines"] if c in df.columns]
    if "job_lines" in df.columns:
        df["job_lines"] = df["job_lines"].astype("Int64")
    return df[cols]
