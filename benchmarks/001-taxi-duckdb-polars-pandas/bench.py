"""Benchmark runner: every engine, every size, N fresh processes each.

Same rules for every engine:
- each repetition is a new Python process (run 1 = cold, run 2 = warm);
- engine order rotates every repetition;
- before each process the machine must be quiet: no ffmpeg, 1-minute load
  under --load-max, at least 30% memory available;
- a process is stopped (DNF) if its memory footprint passes --mem-limit-gb,
  if available system memory falls under 8%, or if it runs past --time-limit;
- after a DNF the engine is not tried again at that size or larger sizes.

Usage: python bench.py --sizes 1m 3m 6m 1y 3y --reps 5
"""
import argparse
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

import psutil

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "jobs"))
from common import SIZE_ORDER, files_for  # noqa: E402
from memstat import footprint  # noqa: E402

ENGINES = ["duckdb", "polars", "pandas"]


def sh(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception:
        return ""


def ffmpeg_running():
    return bool(sh("pgrep -x ffmpeg"))


def swap_used_mb():
    s = sh("sysctl -n vm.swapusage")  # total = 2048.00M  used = 512.00M  free = ...
    try:
        return float(s.split("used =")[1].split("M")[0])
    except Exception:
        return -1.0


def machine_info():
    vm = psutil.virtual_memory()
    info = {
        "model": sh("sysctl -n hw.model"),
        "cpu": sh("sysctl -n machdep.cpu.brand_string") or platform.processor(),
        "physical_cores": psutil.cpu_count(logical=False),
        "logical_cores": psutil.cpu_count(logical=True),
        "ram_gb": round(vm.total / 2**30, 1),
        "os": f"macOS {platform.mac_ver()[0]}" if sys.platform == "darwin" else platform.platform(),
        "python": platform.python_version(),
        "disk": "internal SSD",
    }
    for mod in ("duckdb", "polars", "pandas", "pyarrow", "numpy"):
        try:
            info[mod] = __import__(mod).__version__
        except Exception:
            info[mod] = None
    return info


def wait_quiet(load_max, log):
    waited = 0
    while True:
        load1 = os.getloadavg()[0]
        avail = psutil.virtual_memory().available / psutil.virtual_memory().total * 100
        busy = ffmpeg_running()
        if not busy and load1 < load_max and avail >= 30:
            return load1, avail
        if waited % 60 == 0:
            log(f"waiting for a quiet machine: load={load1:.2f} avail={avail:.0f}% ffmpeg={busy}")
        time.sleep(5)
        waited += 5


def run_process(engine, size, rep, args, runs_path, answers_dir, log):
    cmd = [sys.executable, str(HERE / "jobs" / "run_one.py"), "--engine", engine, "--size", size,
           "--rep", str(rep), "--out", str(runs_path)]
    if answers_dir:
        cmd += ["--answers", str(answers_dir)]
    load1, avail = wait_quiet(args.load_max, log)
    swap0 = swap_used_mb()
    t0 = time.perf_counter()
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    status, reason, peak, min_avail = "ok", "", 0, 100.0
    limit = args.mem_limit_gb * 2**30
    while p.poll() is None:
        try:
            cur, pk = footprint(p.pid)
            peak = max(peak, pk, cur)
        except Exception:
            cur = 0
        avail_now = psutil.virtual_memory().available / psutil.virtual_memory().total * 100
        min_avail = min(min_avail, avail_now)
        el = time.perf_counter() - t0
        if cur > limit:
            status, reason = "dnf", f"memory footprint passed {args.mem_limit_gb} GB"
        elif avail_now < 8:
            status, reason = "dnf", "available system memory fell under 8%"
        elif el > args.time_limit:
            status, reason = "dnf", f"ran past {args.time_limit} s"
        if status == "dnf":
            p.kill()
            break
        time.sleep(0.1)
    p.wait()
    wall = time.perf_counter() - t0
    err = p.stderr.read()[-2000:] if p.stderr else ""
    if status == "ok" and p.returncode != 0:
        status, reason = "error", f"exit code {p.returncode}"
    row = {
        "step": "process", "child_pid": p.pid, "engine": engine, "size": size, "rep": rep, "status": status,
        "reason": reason, "wall_seconds": round(wall, 3), "peak_footprint_mb": round(peak / 2**20, 1),
        "load1_before": round(load1, 2), "mem_avail_pct_before": round(avail, 1),
        "mem_avail_pct_min": round(min_avail, 1), "swap_used_mb_before": swap0,
        "swap_used_mb_after": swap_used_mb(), "ffmpeg_after": ffmpeg_running(),
        "stderr_tail": err if status != "ok" else "", "t": time.time(),
    }
    with open(runs_path, "a") as f:
        f.write(json.dumps(row) + "\n")
    log(f"{size} rep{rep} {engine}: {status} {reason} wall={wall:.1f}s peak={peak / 2**30:.2f}GB")
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", nargs="+", default=SIZE_ORDER)
    ap.add_argument("--engines", nargs="+", default=ENGINES)
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--mem-limit-gb", type=float, default=5.0)
    ap.add_argument("--time-limit", type=float, default=600)
    ap.add_argument("--load-max", type=float, default=4.0)
    ap.add_argument("--results", default=str(HERE / "results"))
    a = ap.parse_args()

    res = Path(a.results)
    (res / "raw").mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    runs_path = res / "raw" / f"runs-{stamp}.jsonl"
    log_path = res / "raw" / f"log-{stamp}.txt"

    def log(msg):
        line = f"{time.strftime('%H:%M:%S')} {msg}"
        print(line, flush=True)
        with open(log_path, "a") as f:
            f.write(line + "\n")

    info = machine_info()
    info.update(started=stamp, reps=a.reps, mem_limit_gb=a.mem_limit_gb, time_limit_s=a.time_limit,
                load_max=a.load_max, sizes=a.sizes, engines=a.engines)
    info["data_bytes"] = {s: sum(os.path.getsize(f) for f in files_for(s)) for s in a.sizes}
    (res / "raw" / f"machine-{stamp}.json").write_text(json.dumps(info, indent=2))
    log(f"machine: {info['model']} {info['cpu']} {info['ram_gb']} GB, {info['os']}")

    dead = {}
    for size in a.sizes:
        for rep in range(1, a.reps + 1):
            k = (rep - 1) % len(a.engines)
            order = a.engines[k:] + a.engines[:k]
            for engine in order:
                if engine in dead:
                    continue
                answers = res / "answers" / size / engine if rep == 1 else None
                row = run_process(engine, size, rep, a, runs_path, answers, log)
                if row["ffmpeg_after"] and row["status"] == "ok":
                    log("a render started during the run: discarding and repeating it")
                    with open(runs_path, "a") as f:
                        f.write(json.dumps({"step": "discard", "child_pid": row["child_pid"], "engine": engine, "size": size, "rep": rep}) + "\n")
                    row = run_process(engine, size, rep, a, runs_path, answers, log)
                if row["status"] != "ok":
                    dead[engine] = size
                    log(f"{engine} stopped at {size}: not tried again at this or larger sizes")
                time.sleep(2)
    log(f"finished; raw results in results/raw/{runs_path.name}")


if __name__ == "__main__":
    main()
