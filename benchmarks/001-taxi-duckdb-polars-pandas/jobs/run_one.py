"""Run one engine on one size in a fresh process: run 1 (cold) then run 2 (warm).

Writes one JSON line per finished step to --out, so the runner keeps what
finished even if this process is stopped by the memory or time limit.
Usage: python run_one.py --engine duckdb --size 1m --out runs.jsonl [--answers DIR]
"""
import argparse
import gc
import importlib
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from common import QUESTIONS, ZONES_CSV, files_for, window_for  # noqa: E402
from memstat import footprint  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", required=True, choices=["duckdb", "polars", "pandas"])
    ap.add_argument("--size", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--answers", default="")
    ap.add_argument("--rep", type=int, default=0)
    ap.add_argument("--runs", type=int, default=2)
    a = ap.parse_args()

    pid = os.getpid()
    t0 = time.perf_counter()
    mod = importlib.import_module(f"{a.engine}_job")
    import_s = time.perf_counter() - t0

    files = files_for(a.size)
    start, end = window_for(a.size)
    out = open(a.out, "a", buffering=1)

    def emit(**kw):
        cur, peak = footprint(pid)
        kw.update(engine=a.engine, size=a.size, rep=a.rep, pid=pid,
                  footprint_mb=round(cur / 2**20, 1), peak_footprint_mb=round(peak / 2**20, 1),
                  version=mod.VERSION, t=time.time())
        out.write(json.dumps(kw) + "\n")

    emit(step="import", run=0, seconds=round(import_s, 4))
    for run in range(1, a.runs + 1):
        kind = "cold" if run == 1 else "warm"
        total = 0.0
        t = time.perf_counter()
        ctx = mod.setup(files, str(ZONES_CSV), start, end)
        s = time.perf_counter() - t
        total += s
        emit(step="load", run=run, kind=kind, seconds=round(s, 4))
        for q in QUESTIONS:
            t = time.perf_counter()
            res = getattr(mod, q)(ctx)
            s = time.perf_counter() - t
            total += s
            emit(step=q, run=run, kind=kind, seconds=round(s, 4), rows=len(res))
            if a.answers and run == 1:
                os.makedirs(a.answers, exist_ok=True)
                mod.to_pandas(res).to_csv(os.path.join(a.answers, f"{q}.csv"), index=False)
        mod.teardown(ctx)
        del ctx, res
        gc.collect()
        emit(step="total", run=run, kind=kind, seconds=round(total, 4))
    emit(step="done", run=0)


if __name__ == "__main__":
    main()
