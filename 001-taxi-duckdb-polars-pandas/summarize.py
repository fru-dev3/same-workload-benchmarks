"""Turn raw run logs into tables and charts.

Reads  results/raw/runs-*.jsonl and machine-*.json (written by bench.py)
Writes results/summary_steps.csv   median, min, max per size, engine, run kind and step
       results/summary_process.csv  status and peak memory per size and engine
       results/scorecard.csv        one row per size and engine: the numbers the film uses
       results/lines_of_code.csv    job lines per engine (between the job markers)
       results/breaking_point.json  where an engine stopped, if one did
       charts/*.png

Rules:
- a process counts only if bench.py marked it "ok" and did not discard it
  (a render started during the run);
- "cold" is run 1 in a fresh process, "warm" is run 2 in the same process;
- median of the 5 repetitions, spread shown as min and max.
Usage: python summarize.py [--results results] [--charts charts]
"""
import argparse
import glob
import json
import re
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ENGINES = ["duckdb", "polars", "pandas"]
LABEL = {"duckdb": "DuckDB", "polars": "Polars", "pandas": "Pandas"}
COLOR = {"duckdb": "#E8B10C", "polars": "#2F6FDE", "pandas": "#7B3FA0"}
SIZE_ORDER = ["1m", "3m", "6m", "1y", "3y"]
SIZE_LABEL = {"1m": "1 month", "3m": "3 months", "6m": "6 months", "1y": "1 year", "3y": "3 years"}
QUESTIONS = ["q1_busiest_hours", "q2_revenue_by_borough", "q3_tip_patterns", "q4_airport_trips", "q5_month_over_month"]


def lines_of_code():
    rows = []
    for e in ENGINES:
        text = (HERE / "jobs" / f"{e}_job.py").read_text()
        body = text.split("# --- job start ---")[1].split("# --- job end ---")[0]
        code = [ln for ln in body.splitlines() if ln.strip() and not ln.strip().startswith("#")]
        rows.append({"engine": e, "job_lines": len(code)})
    return pd.DataFrame(rows)


def load(res):
    rows = []
    for p in sorted(glob.glob(str(res / "raw" / "runs-*.jsonl"))):
        with open(p) as f:
            rows += [json.loads(line) for line in f if line.strip()]
    df = pd.DataFrame(rows)
    proc = df[df.step == "process"].copy()
    discarded = set(df.loc[df.step == "discard", "child_pid"].dropna().astype(int)) if "discard" in set(df.step) else set()
    proc["discarded"] = proc.child_pid.astype(int).isin(discarded)
    steps = df[~df.step.isin(["process", "discard"])].copy()
    ok_pids = set(proc.loc[(proc.status == "ok") & ~proc.discarded, "child_pid"].astype(int))
    steps["ok"] = steps.pid.astype(int).isin(ok_pids)
    return proc, steps


def summarize(res, charts):
    proc, steps = load(res)
    machine = {}
    for p in sorted(glob.glob(str(res / "raw" / "machine-*.json"))):
        machine = json.loads(Path(p).read_text())

    good = steps[steps.ok & steps.kind.isin(["cold", "warm"])]
    st = (good.groupby(["size", "engine", "kind", "step"])["seconds"]
          .agg(n="count", median="median", min="min", max="max").reset_index())
    st["spread_pct"] = ((st["max"] - st["min"]) / st["median"] * 100).round(1)
    st = st.sort_values(["size", "engine", "kind", "step"], key=lambda c: c.map(
        {s: i for i, s in enumerate(SIZE_ORDER)}).fillna(c) if c.name == "size" else c)
    st.to_csv(res / "summary_steps.csv", index=False)

    live = proc[~proc.discarded]
    pr = live.groupby(["size", "engine"]).agg(
        processes=("status", "size"),
        ok=("status", lambda s: int((s == "ok").sum())),
        not_ok=("status", lambda s: int((s != "ok").sum())),
        reason=("reason", lambda s: "; ".join(sorted(set(x for x in s if x)))),
        peak_mem_mb_median=("peak_footprint_mb", "median"),
        peak_mem_mb_max=("peak_footprint_mb", "max"),
        min_sys_mem_avail_pct=("mem_avail_pct_min", "min"),
        swap_growth_mb_max=("swap_used_mb_after", lambda s: None),
    ).reset_index()
    live = live.assign(swap_growth=live.swap_used_mb_after - live.swap_used_mb_before)
    pr["swap_growth_mb_max"] = pr.apply(
        lambda r: live[(live["size"] == r["size"]) & (live.engine == r.engine)].swap_growth.max(), axis=1)
    pr.to_csv(res / "summary_process.csv", index=False)

    loc = lines_of_code()
    loc.to_csv(res / "lines_of_code.csv", index=False)

    # scorecard: one row per size and engine
    sc = []
    for size in [s for s in SIZE_ORDER if s in set(proc["size"])]:
        for e in ENGINES:
            p = pr[(pr["size"] == size) & (pr.engine == e)]
            row = {"size": size, "size_label": SIZE_LABEL[size], "engine": e}
            if p.empty:
                row.update(status="not run (stopped at a smaller size)")
                sc.append(row)
                continue
            p = p.iloc[0]
            finished = p.ok > 0 and p.not_ok == 0
            row.update(status="finished" if finished else ("stopped" if p.ok == 0 else "unstable"),
                       reps_ok=int(p.ok), reason=p.reason,
                       peak_mem_gb=round(p.peak_mem_mb_max / 1024, 2))
            for kind in ("cold", "warm"):
                t = st[(st["size"] == size) & (st.engine == e) & (st.kind == kind) & (st.step == "total")]
                if not t.empty:
                    row[f"{kind}_total_s_median"] = round(float(t["median"].iloc[0]), 2)
                    row[f"{kind}_total_s_min"] = round(float(t["min"].iloc[0]), 2)
                    row[f"{kind}_total_s_max"] = round(float(t["max"].iloc[0]), 2)
            row["job_lines"] = int(loc.loc[loc.engine == e, "job_lines"].iloc[0])
            sc.append(row)
    sc = pd.DataFrame(sc)
    sc.to_csv(res / "scorecard.csv", index=False)
    md = ["| Size | Tool | Status | Cold, median (min to max) | Warm, median (min to max) | Peak memory | Job lines |",
          "|---|---|---|---|---|---|---|"]
    for _, r in sc.iterrows():
        def rng(k):
            if pd.isna(r.get(f"{k}_total_s_median", float("nan"))):
                return "n/a"
            return f"{r[f'{k}_total_s_median']:.2f} s ({r[f'{k}_total_s_min']:.2f} to {r[f'{k}_total_s_max']:.2f})"
        reason = r.get("reason", "")
        status = r["status"] if (r["status"] == "finished" or pd.isna(reason) or not reason) else f"{r['status']}: {reason}"
        mem = f"{r['peak_mem_gb']:.2f} GB" if not pd.isna(r.get("peak_mem_gb", float("nan"))) else "n/a"
        md.append(f"| {r['size_label']} | {LABEL[r['engine']]} | {status} | {rng('cold')} | {rng('warm')} | {mem} | {'' if pd.isna(r.get('job_lines')) else int(r['job_lines'])} |")
    (res / "scorecard.md").write_text("\n".join(md) + "\n")

    # breaking point: what was the last step each stopped process finished?
    bp = []
    for _, p in live[live.status != "ok"].iterrows():
        s = steps[steps.pid.astype(int) == int(p.child_pid)].sort_values("t")
        last = s.iloc[-1].to_dict() if not s.empty else {}
        bp.append({"engine": p.engine, "size": p["size"], "rep": int(p.rep), "status": p.status,
                   "reason": p.reason, "wall_seconds": p.wall_seconds,
                   "peak_footprint_gb": round(p.peak_footprint_mb / 1024, 2),
                   "min_sys_mem_avail_pct": p.mem_avail_pct_min,
                   "swap_used_mb_before": p.swap_used_mb_before, "swap_used_mb_after": p.swap_used_mb_after,
                   "last_finished_step": f"{last.get('step')} (run {last.get('run')})" if last else "none",
                   "stderr_tail": (p.stderr_tail or "")[-400:]})
    (res / "breaking_point.json").write_text(json.dumps({"machine": machine, "stops": bp}, indent=2, default=str))

    make_charts(sc, st, charts, machine)
    return sc, bp


def make_charts(sc, st, charts, machine):
    """Light charts in charts/, dark-mode copies in charts/dark/ for dark-mode films."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    _draw(sc, st, charts, machine, plt)
    with plt.style.context("dark_background"):
        _draw(sc, st, charts / "dark", machine, plt)


def _draw(sc, st, charts, machine, plt):
    charts.mkdir(parents=True, exist_ok=True)
    sizes = [s for s in SIZE_ORDER if s in set(sc["size"])]
    ram = machine.get("ram_gb")
    if isinstance(ram, float) and ram.is_integer():
        ram = int(ram)
    model = {"MacBookPro15,2": "MacBook Pro 13-inch 2018, Intel i5"}.get(machine.get("model"), machine.get("model", ""))
    sub = f"{model}, {ram} GB RAM. Median of 5 runs, thin lines show min to max."

    def bars(metric, fname, title, ylabel, log=False, lines=(), subtitle=None):
        fig, ax = plt.subplots(figsize=(12, 6.75), dpi=160)
        w = 0.26
        for i, e in enumerate(ENGINES):
            for j, size in enumerate(sizes):
                r = sc[(sc["size"] == size) & (sc.engine == e)]
                x = j + (i - 1) * w
                if r.empty or r.iloc[0].get("status") != "finished":
                    reason = "" if r.empty else str(r.iloc[0].get("reason"))
                    status = "" if r.empty else str(r.iloc[0].get("status"))
                    if "memory" in reason:
                        why = "hit 5 GB wall"
                    elif status.startswith("not run"):
                        why = "out after\nmemory wall"
                    else:
                        why = "did not finish"
                    if metric == "peak_mem_gb" and not r.empty and not pd.isna(r.iloc[0].get("peak_mem_gb")):
                        pv = float(r.iloc[0]["peak_mem_gb"])
                        ax.bar(x, pv, w, color="none", edgecolor="#C0392B", hatch="//", lw=1.5)
                        ax.text(x, pv, f"{pv:.1f}\n{why}", ha="center", va="bottom", fontsize=8, color="#C0392B", fontweight="bold")
                        continue
                    ax.text(x, 0.02, f"{LABEL[e]}\n{why}", transform=ax.get_xaxis_transform(), ha="center",
                            va="bottom", rotation=90, fontsize=9, color=COLOR[e], fontweight="bold")
                    continue
                r = r.iloc[0]
                v = r[metric]
                err = None
                if metric.endswith("_median"):
                    base = metric[: -len("_median")]
                    err = [[v - r[base + "_min"]], [r[base + "_max"] - v]]
                ax.bar(x, v, w, color=COLOR[e], label=LABEL[e] if j == 0 or not ax.get_legend_handles_labels()[1].count(LABEL[e]) else None,
                       yerr=err, capsize=3, ecolor="#777777")
                ax.text(x, v, f"{v:.1f}" if v < 100 else f"{v:.0f}", ha="center", va="bottom", fontsize=8)
        for y, lab in lines:
            ax.axhline(y, color="#C0392B", ls="--", lw=1)
            ax.text(len(sizes) - 0.5, y, lab, color="#C0392B", ha="right", va="bottom", fontsize=9)
        ax.set_xticks(range(len(sizes)), [SIZE_LABEL[s] for s in sizes])
        if log:
            ax.set_yscale("log")
        ax.set_ylabel(ylabel)
        ax.set_title(title + "\n" + (subtitle or sub), fontsize=12)
        handles, labels = ax.get_legend_handles_labels()
        uniq = dict(zip(labels, handles))
        ax.legend(uniq.values(), uniq.keys(), loc="upper left")
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        fig.savefig(charts / fname)
        plt.close(fig)

    bars("cold_total_s_median", "time_cold.png", "All 5 questions, first run in a fresh process (cold)", "seconds (log scale)", log=True)
    bars("warm_total_s_median", "time_warm.png", "All 5 questions, second run in the same process (warm)", "seconds (log scale)", log=True)
    lines = [(5, "5 GB stop line (test rule)")]
    if ram:
        lines.append((ram, f"{ram} GB installed RAM"))
    bars("peak_mem_gb", "peak_memory.png", "Peak memory (physical footprint) during the job", "GB", lines=lines,
         subtitle=f"{model}, {ram} GB RAM. Highest of 5 runs.")

    # per question at the largest size every engine finished, and at the largest size overall
    for size in sizes:
        fig, ax = plt.subplots(figsize=(12, 6.75), dpi=160)
        w = 0.26
        steps_ = ["load"] + QUESTIONS
        any_bar = False
        for i, e in enumerate(ENGINES):
            vals = []
            for s in steps_:
                t = st[(st["size"] == size) & (st.engine == e) & (st.kind == "warm") & (st.step == s)]
                vals.append(float(t["median"].iloc[0]) if not t.empty else float("nan"))
            if all(pd.isna(vals)):
                continue
            any_bar = True
            ax.bar([k + (i - 1) * w for k in range(len(steps_))], vals, w, color=COLOR[e], label=LABEL[e])
        if not any_bar:
            plt.close(fig)
            continue
        ax.set_xticks(range(len(steps_)), ["load / scan setup", "Q1 busiest hours", "Q2 revenue by borough",
                                           "Q3 tip patterns", "Q4 airport trips", "Q5 month over month"], rotation=15)
        ax.set_yscale("log")
        ax.set_ylabel("seconds, warm median (log scale)")
        ax.set_title(f"Time per step at {SIZE_LABEL[size]}\n{sub}", fontsize=12)
        ax.legend(loc="upper left")
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        fig.savefig(charts / f"steps_{size}.png")
        plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=str(HERE / "results"))
    ap.add_argument("--charts", default=str(HERE / "charts"))
    a = ap.parse_args()
    sc, bp = summarize(Path(a.results), Path(a.charts))
    pd.set_option("display.width", 200)
    print(sc.to_string(index=False))
    for b in bp:
        print("STOP:", b["engine"], b["size"], "rep", b["rep"], b["reason"], "peak", b["peak_footprint_gb"], "GB, last step", b["last_finished_step"])
