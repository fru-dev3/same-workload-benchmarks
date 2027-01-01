"""Turn the Snowflake run logs into tables and charts.

Reads  results/raw/runs-*.jsonl, query-history-*.csv, metering-*.csv (written by bench_snowflake.py)
Writes results/scorecard.csv, results/per_run.csv, results/lines_of_code.csv, results/checks.csv, charts/*.png

Measures, per scale, variant and run kind (cold = first run after a resume, warm = second run):
  client_s      wall time seen by the Python client (what you wait for)
  server_s      sum of TOTAL_ELAPSED_TIME of every query the run sent (from QUERY_HISTORY)
  exec_s        sum of EXECUTION_TIME (warehouse busy time) of those queries
Credits (X-Small = 1 credit per hour, per-second billing with a 60 s minimum per resume):
  marginal_credits      exec_s / 3600: the run's share if the warehouse is already on for other work
  standalone_credits    (cold client_s + 60 s idle before AUTO_SUSPEND = 60) / 3600, at least 60 s:
                        what a once-a-day job costs on a warehouse that wakes up only for it
Dollars use --price-per-credit, a stated assumption (see README).
Usage: python summarize.py [--results results] [--charts charts] [--price-per-credit 3.0]
"""
import argparse
import ast
import glob
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
VARIANTS = ["sql", "dataframe", "udf", "vudf"]
LABEL = {"sql": "SQL worksheet", "dataframe": "Snowpark DataFrame", "udf": "Snowpark + Python UDF",
         "vudf": "Snowpark + vectorized UDF"}
COLOR = {"sql": "#29B5E8", "dataframe": "#11567F", "udf": "#FF9F36", "vudf": "#D45B07"}
SCALE_LABEL = {"TPCH_SF1": "SF1 (6.0M line items)", "TPCH_SF10": "SF10 (60M line items)",
               "TPCH_SF100": "SF100 (600M line items)"}
AUTO_SUSPEND_S = 60
MIN_BILL_S = 60


def lines_of_code():
    """Lines a person writes for each version (no blank lines, comments or docstrings)."""
    sql = (HERE / "worksheets" / "daily_revenue.sql").read_text()
    body = sql.split("-- report start")[1].split("-- report end")[0]
    n_sql = sum(1 for ln in body.splitlines() if ln.strip() and not ln.strip().startswith("--"))

    src = (HERE / "worksheets" / "daily_revenue_snowpark.py").read_text()
    lines = src.splitlines()
    tree = ast.parse(src)
    fn = {f.name: f for f in tree.body if isinstance(f, ast.FunctionDef)}

    def code_lines(a, b, skip=()):
        out = 0
        for i in range(a, b + 1):
            s = lines[i - 1].strip()
            if not s or s.startswith("#") or any(x <= i <= y for x, y in skip):
                continue
            out += 1
        return out

    def doc_range(f):
        d = f.body[0]
        if isinstance(d, ast.Expr) and isinstance(getattr(d, "value", None), ast.Constant) and isinstance(d.value.value, str):
            return [(d.lineno, d.end_lineno)]
        return []

    br = fn["build_report"]
    branch = next(s for s in br.body if isinstance(s, ast.If))  # if variant == "dataframe": ... else: ...
    df_block = (branch.lineno, branch.body[-1].end_lineno)
    else_block = (branch.body[-1].end_lineno + 1, branch.end_lineno)
    # the variant switch itself is test scaffolding, not part of anyone's report
    switch = [(branch.lineno, branch.lineno)]
    common = code_lines(br.lineno, br.end_lineno, skip=[df_block, else_block] + doc_range(br))
    df_rule = code_lines(branch.body[0].lineno, branch.body[-1].end_lineno)
    udf_call = 1  # commission = udf(F.col("NET").cast(FloatType()))
    reg = fn["register_udfs"]
    reg_udf = 1
    reg_vudf = code_lines(reg.body[2].lineno if len(reg.body) > 2 else reg.lineno, reg.body[-2].end_lineno)
    py = code_lines(fn["commission_py"].lineno, fn["commission_py"].end_lineno, skip=doc_range(fn["commission_py"]))
    pdf = code_lines(fn["commission_pandas"].lineno, fn["commission_pandas"].end_lineno, skip=doc_range(fn["commission_pandas"]))
    imports = 3  # snowpark session, functions, types
    return pd.DataFrame([
        {"variant": "sql", "lines": n_sql},
        {"variant": "dataframe", "lines": imports + common + df_rule},
        {"variant": "udf", "lines": imports + common + udf_call + py + reg_udf},
        {"variant": "vudf", "lines": imports + common + udf_call + pdf + reg_vudf},
    ])


def load(res):
    rows = []
    for p in sorted(glob.glob(str(res / "raw" / "runs-*.jsonl"))):
        with open(p) as f:
            rows += [json.loads(x) for x in f if x.strip()]
    df = pd.DataFrame(rows)
    hist = pd.concat([pd.read_csv(p) for p in sorted(glob.glob(str(res / "raw" / "query-history-*.csv")))],
                     ignore_index=True) if glob.glob(str(res / "raw" / "query-history-*.csv")) else pd.DataFrame()
    met = [pd.read_csv(p) for p in sorted(glob.glob(str(res / "raw" / "metering-*.csv")))]
    met = pd.concat(met, ignore_index=True).drop_duplicates() if met else pd.DataFrame()
    return df, hist, met


def summarize(res, charts, price):
    df, hist, met = load(res)
    meta = df[df.step == "meta"].iloc[-1].to_dict() if (df.step == "meta").any() else {}
    runs = df[df.step == "run"].copy()
    if not hist.empty:
        h = hist[hist.QUERY_TAG.notna()].groupby("QUERY_TAG").agg(
            server_ms=("TOTAL_ELAPSED_TIME", "sum"), exec_ms=("EXECUTION_TIME", "sum"),
            compile_ms=("COMPILATION_TIME", "sum"), queued_ms=("QUEUED_PROVISIONING_TIME", "sum"),
            bytes_scanned=("BYTES_SCANNED", "sum"), queries=("QUERY_ID", "count"),
            failed=("EXECUTION_STATUS", lambda s: int((s != "SUCCESS").sum()))).reset_index()
        runs = runs.merge(h, left_on="tag", right_on="QUERY_TAG", how="left")
    else:
        for c in ("server_ms", "exec_ms", "compile_ms", "queued_ms", "bytes_scanned", "queries", "failed"):
            runs[c] = float("nan")
    runs["server_s"] = runs.server_ms / 1000
    runs["exec_s"] = runs.exec_ms / 1000
    keep = ["scale", "variant", "rep", "kind", "status", "error", "client_seconds", "server_s", "exec_s",
            "compile_ms", "queued_ms", "bytes_scanned", "queries", "failed", "tag"]
    runs[[c for c in keep if c in runs.columns]].to_csv(res / "per_run.csv", index=False)

    ok = runs[runs.status == "ok"]
    loc = lines_of_code()
    loc.to_csv(res / "lines_of_code.csv", index=False)

    sc = []
    scales = [s for s in ["TPCH_SF1", "TPCH_SF10", "TPCH_SF100"] if s in set(runs.scale)]
    for scale in scales:
        for v in VARIANTS:
            sub = runs[(runs.scale == scale) & (runs.variant == v)]
            if sub.empty:
                continue
            good = ok[(ok.scale == scale) & (ok.variant == v)]
            row = {"scale": scale, "variant": v, "label": LABEL[v], "runs": len(sub), "runs_ok": len(good),
                   "lines_of_code": int(loc.loc[loc.variant == v, "lines"].iloc[0])}
            for kind in ("cold", "warm"):
                g = good[good.kind == kind]
                if g.empty:
                    continue
                for m in ("client_seconds", "server_s", "exec_s"):
                    row[f"{kind}_{m}_median"] = round(float(g[m].median()), 3)
                    row[f"{kind}_{m}_min"] = round(float(g[m].min()), 3)
                    row[f"{kind}_{m}_max"] = round(float(g[m].max()), 3)
            if "cold_client_seconds_median" in row:
                cold = row["cold_client_seconds_median"]
                standalone = max(MIN_BILL_S, cold + AUTO_SUSPEND_S) / 3600
                marginal = row.get("warm_exec_s_median", float("nan")) / 3600
                row.update(standalone_credits_per_run=round(standalone, 5),
                           standalone_credits_per_month=round(standalone * 30, 4),
                           marginal_credits_per_run=round(marginal, 6),
                           price_per_credit_assumed=price,
                           standalone_usd_per_month=round(standalone * 30 * price, 2),
                           marginal_usd_per_month=round(marginal * 30 * price, 4))
            sc.append(row)
    sc = pd.DataFrame(sc)
    sc.to_csv(res / "scorecard.csv", index=False)
    md = ["| Scale | Version | Cold wait, median (min to max) | Warm wait | Warehouse busy (warm) | Credits per daily run | $ per month at $%.2f | Lines |" % price,
          "|---|---|---|---|---|---|---|---|"]
    for _, r in sc.iterrows():
        if pd.isna(r.get("cold_client_seconds_median", float("nan"))):
            md.append(f"| {r['scale']} | {r['label']} | did not finish | | | | | {r['lines_of_code']} |")
            continue
        md.append(f"| {r['scale']} | {r['label']} | {r['cold_client_seconds_median']:.1f} s ({r['cold_client_seconds_min']:.1f} to {r['cold_client_seconds_max']:.1f})"
                  f" | {r.get('warm_client_seconds_median', float('nan')):.1f} s | {r.get('warm_exec_s_median', float('nan')):.1f} s"
                  f" | {r['standalone_credits_per_run']:.4f} | ${r['standalone_usd_per_month']:.2f} | {r['lines_of_code']} |")
    (res / "scorecard.md").write_text("\n".join(md) + "\n")

    checks = []
    for _, c in df[df.step == "check"].iterrows():
        for t in c["tables"]:
            checks.append({"scale": c["scale"], **t})
    checks = pd.DataFrame(checks)
    checks.to_csv(res / "checks.csv", index=False)

    cycles = df[df.step.isin(["cycle", "check"])]
    est_credits = cycles.billed_s_estimate.sum() / 3600
    used = {"estimated_billed_credits_from_cycles": round(float(est_credits), 4)}
    if not met.empty and "CREDITS_USED" in met:
        used["metered_credits_warehouse"] = round(float(met.CREDITS_USED.sum()), 4)
        used["metered_credits_compute"] = round(float(met.CREDITS_USED_COMPUTE.sum()), 4)
        used["metered_credits_cloud_services"] = round(float(met.CREDITS_USED_CLOUD_SERVICES.sum()), 4)
    used["meta"] = {k: meta.get(k) for k in ("snowflake_version", "region", "snowpark", "python")}
    (res / "credits_used.json").write_text(json.dumps(used, indent=2, default=str))

    make_charts(sc, charts, price)
    return sc, checks, used


def make_charts(sc, charts, price):
    """Light charts in charts/, dark-mode copies in charts/dark/ for dark-mode films."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    _draw(sc, charts, price, plt)
    with plt.style.context("dark_background"):
        _draw(sc, charts / "dark", price, plt)


def _draw(sc, charts, price, plt):
    charts.mkdir(parents=True, exist_ok=True)
    scales = [s for s in ["TPCH_SF1", "TPCH_SF10", "TPCH_SF100"] if s in set(sc.scale)]
    sub = "X-Small warehouse, result cache off. Median of 5 runs, thin lines show min to max."

    def bars(metric, fname, title, ylabel, log=False, fmt="{:.1f}", note=None):
        fig, ax = plt.subplots(figsize=(12, 6.75), dpi=160)
        w = 0.2
        seen = set()
        for i, v in enumerate(VARIANTS):
            for j, scale in enumerate(scales):
                r = sc[(sc.scale == scale) & (sc.variant == v)]
                if r.empty or pd.isna(r.iloc[0].get(metric)):
                    continue
                r = r.iloc[0]
                val = r[metric]
                err = None
                if metric.endswith("_median"):
                    b = metric[: -len("_median")]
                    err = [[val - r[b + "_min"]], [r[b + "_max"] - val]]
                x = j + (i - 1.5) * w
                ax.bar(x, val, w, color=COLOR[v], yerr=err, capsize=3, ecolor="#777777", label=None if v in seen else LABEL[v])
                seen.add(v)
                ax.text(x, val, fmt.format(val), ha="center", va="bottom", fontsize=8)
        ax.set_xticks(range(len(scales)), [SCALE_LABEL[s] for s in scales])
        if log:
            ax.set_yscale("log")
        ax.set_ylabel(ylabel)
        ax.set_title(f"{title}\n{note or sub}", fontsize=12)
        ax.legend(loc="upper left")
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        fig.savefig(charts / fname)
        plt.close(fig)

    bars("cold_client_seconds_median", "time_cold.png", "Daily revenue report, first run after the warehouse wakes up (cold)",
         "seconds (log scale)", log=True)
    bars("warm_client_seconds_median", "time_warm.png", "Daily revenue report, second run (warm)", "seconds (log scale)", log=True)
    bars("warm_exec_s_median", "warehouse_busy.png", "Warehouse busy time per run (EXECUTION_TIME, warm)",
         "seconds (log scale)", log=True)
    bars("standalone_usd_per_month", "dollars_per_month.png", "Once a day for 30 days, warehouse wakes up only for this report",
         "US dollars per month", fmt="${:.2f}",
         note=f"Run time + 60 s idle before auto-suspend, 60 s minimum. At an assumed ${price:.2f} per credit (check your contract).")

    loc = sc.drop_duplicates("variant")
    fig, ax = plt.subplots(figsize=(12, 6.75), dpi=160)
    ax.barh([LABEL[v] for v in loc.variant][::-1], list(loc.lines_of_code)[::-1],
            color=[COLOR[v] for v in loc.variant][::-1])
    for k, v in enumerate(list(loc.lines_of_code)[::-1]):
        ax.text(v, k, f" {v}", va="center")
    ax.set_xlabel("lines of code (no blank lines or comments)")
    ax.set_title("Lines of code for the same report")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(charts / "lines_of_code.png")
    plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=str(HERE / "results"))
    ap.add_argument("--charts", default=str(HERE / "charts"))
    ap.add_argument("--price-per-credit", type=float, default=2.0)
    a = ap.parse_args()
    sc, checks, used = summarize(Path(a.results), Path(a.charts), a.price_per_credit)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 40)
    cols = ["scale", "variant", "runs_ok", "lines_of_code", "cold_client_seconds_median", "warm_client_seconds_median",
            "warm_server_s_median", "warm_exec_s_median", "standalone_credits_per_run", "standalone_usd_per_month",
            "marginal_credits_per_run"]
    print(sc[[c for c in cols if c in sc.columns]].to_string(index=False))
    print(checks.to_string(index=False))
    print(json.dumps(used, indent=2, default=str))
