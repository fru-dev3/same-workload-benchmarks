"""Runner: the same daily revenue report, built four ways, on one X-Small warehouse.

Variants: sql (plain SQL), dataframe (Snowpark DataFrame API),
udf (Snowpark + Python scalar UDF), vudf (Snowpark + vectorized pandas UDF).

For every scale, repetition and variant (order rotates each repetition):
  1. suspend the warehouse and wait until it is SUSPENDED (this drops its local cache),
  2. resume it,
  3. run 1 = cold, run 2 = warm (same session, result cache OFF),
  4. suspend it again. The resume-to-suspend time is the billed time of that cycle
     (X-Small = 1 credit per hour, per second, 60 second minimum per resume).
At the end it reads QUERY_HISTORY_BY_SESSION for exact server times and checks
that all four report tables hold the same numbers.

Connection: a named connection from ~/.snowflake/connections.toml (default "default", or set SNOWFLAKE_CONNECTION).
Usage: python bench_snowflake.py --scales TPCH_SF1 TPCH_SF10 --reps 5
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

from snowflake.snowpark import Session

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "worksheets"))
import daily_revenue_snowpark as sp  # noqa: E402
import cloudpickle  # noqa: E402

# The UDF functions live in the worksheet module, which the server cannot import.
# Pickle them by value, the same way a Snowsight Python worksheet ships them.
cloudpickle.register_pickle_by_value(sp)

WH = "BENCH_XS_WH"
VARIANTS = ["sql", "dataframe", "udf", "vudf"]
SQL_TEXT = (HERE / "worksheets" / "daily_revenue.sql").read_text()
SQL_REPORT = SQL_TEXT.split("-- report start")[1].split("-- report end")[0].strip().rstrip(";")


def wh_state(s):
    rows = s.sql(f"SHOW WAREHOUSES LIKE '{WH}'").collect()
    return rows[0]["state"] if rows else "MISSING"


def suspend(s):
    try:
        s.sql(f"ALTER WAREHOUSE {WH} SUSPEND").collect()
    except Exception as e:
        if "cannot be suspended" not in str(e) and "not running" not in str(e).lower():
            raise
    for _ in range(90):
        if wh_state(s) == "SUSPENDED":
            return time.time()
        time.sleep(2)
    raise RuntimeError("warehouse did not suspend")


def resume(s):
    s.sql(f"ALTER WAREHOUSE {WH} RESUME IF SUSPENDED").collect()
    for _ in range(90):
        if wh_state(s) == "STARTED":
            return time.time()
        time.sleep(1)
    raise RuntimeError("warehouse did not start")


def run_variant(s, variant, scale, udfs):
    if variant == "sql":
        s.sql(SQL_REPORT.replace("TPCH_SF10", scale)).collect()
    else:
        sp.build_report(s, variant, source=f"SNOWFLAKE_SAMPLE_DATA.{scale}", udfs=udfs)


def check_tables(s, variants):
    """Same numbers in every report table? (run right after a scale finishes)"""
    checks = []
    for variant in variants:
        name = "SQL" if variant == "sql" else variant.upper()
        try:
            row = s.sql(f"SELECT COUNT(*) n, SUM(LINE_ITEMS) li, SUM(NET_REVENUE) net, SUM(COMMISSION) com, "
                    f"SUM(GROSS_REVENUE) gross, SUM(TAX) tax FROM BENCH_LAB.S002.DAILY_REVENUE_{name}").collect()[0]
        except Exception as e:
            checks.append({"variant": variant, "error": str(e)[:300]})
            continue
        checks.append({"variant": variant, "rows": row["N"], "line_items": int(row["LI"]),
                       "gross_revenue": float(row["GROSS"]), "net_revenue": float(row["NET"]),
                       "tax": float(row["TAX"]), "commission": float(row["COM"])})
    return checks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--connection", default=os.environ.get("SNOWFLAKE_CONNECTION", "default"))
    ap.add_argument("--scales", nargs="+", default=["TPCH_SF1", "TPCH_SF10"])
    ap.add_argument("--variants", nargs="+", default=VARIANTS)
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--budget-credits", type=float, default=4.0)
    ap.add_argument("--results", default=str(HERE / "results"))
    ap.add_argument("--setup-only", action="store_true")
    a = ap.parse_args()

    out_dir = Path(a.results) / "raw"
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    out = open(out_dir / f"runs-{stamp}.jsonl", "a", buffering=1)

    def log(msg):
        print(f"{time.strftime('%H:%M:%S')} {msg}", flush=True)

    s = Session.builder.config("connection_name", a.connection).create()
    s.sql(f"CREATE WAREHOUSE IF NOT EXISTS {WH} WAREHOUSE_SIZE = XSMALL AUTO_SUSPEND = 60 "
          "AUTO_RESUME = TRUE INITIALLY_SUSPENDED = TRUE STATEMENT_TIMEOUT_IN_SECONDS = 900 "
          "COMMENT = 'same-workload-benchmarks 002'").collect()
    s.sql("CREATE DATABASE IF NOT EXISTS BENCH_LAB COMMENT = 'same-workload-benchmarks'").collect()
    s.sql("CREATE SCHEMA IF NOT EXISTS BENCH_LAB.S002").collect()
    s.use_warehouse(WH)
    s.use_schema("BENCH_LAB.S002")
    s.sql("ALTER SESSION SET USE_CACHED_RESULT = FALSE").collect()
    env = s.sql("SELECT CURRENT_VERSION() v, CURRENT_REGION() r, CURRENT_SESSION() sid").collect()[0]
    meta = {"step": "meta", "snowflake_version": env["V"], "region": env["R"],
            "snowpark": __import__("snowflake.snowpark").snowpark.__version__,
            "python": sys.version.split()[0], "warehouse": WH, "size": "X-Small",
            "scales": a.scales, "variants": a.variants, "reps": a.reps, "t": time.time()}
    out.write(json.dumps(meta) + "\n")
    session_id = env["SID"]
    log(f"Snowflake {env['V']} in {env['R']}")
    if a.setup_only:
        suspend(s)
        return

    t = time.time()
    udfs = sp.register_udfs(s)
    out.write(json.dumps({"step": "register_udfs", "seconds": round(time.time() - t, 3), "t": time.time()}) + "\n")

    billed_s = 0.0
    for scale in a.scales:
        for rep in range(1, a.reps + 1):
            k = (rep - 1) % len(a.variants)
            for variant in a.variants[k:] + a.variants[:k]:
                if billed_s / 3600 > a.budget_credits:
                    log("credit budget reached, stopping")
                    break
                suspend(s)
                t_resume = resume(s)
                for run, kind in ((1, "cold"), (2, "warm")):
                    tag = f"swb002|{scale}|{variant}|rep{rep}|{kind}"
                    s.query_tag = tag
                    t0 = time.time()
                    status, err = "ok", ""
                    with s.query_history() as qh:
                        try:
                            run_variant(s, variant, scale, udfs)
                        except Exception as e:
                            status, err = "error", str(e)[:500]
                    wall = time.time() - t0
                    out.write(json.dumps({
                        "step": "run", "scale": scale, "variant": variant, "rep": rep, "kind": kind,
                        "status": status, "error": err, "client_seconds": round(wall, 3), "tag": tag,
                        "query_ids": [q.query_id for q in qh.queries], "t": time.time()}) + "\n")
                    log(f"{scale} rep{rep} {variant} {kind}: {status} {wall:.1f}s {err[:120]}")
                s.query_tag = None
                t_susp = suspend(s)
                cycle = t_susp - t_resume
                billed = max(60.0, cycle)
                billed_s += billed
                out.write(json.dumps({"step": "cycle", "scale": scale, "variant": variant, "rep": rep,
                                      "resume_to_suspended_s": round(cycle, 2), "billed_s_estimate": round(billed, 2),
                                      "t": time.time()}) + "\n")
        s.query_tag = f"swb002|{scale}|check"
        t_r = resume(s)
        checks = check_tables(s, a.variants)
        t_s = suspend(s)
        s.query_tag = None
        billed_s += max(60.0, t_s - t_r)
        out.write(json.dumps({"step": "check", "scale": scale, "tables": checks,
                              "billed_s_estimate": round(max(60.0, t_s - t_r), 2), "t": time.time()}) + "\n")
        log(f"{scale} check: " + "; ".join(f"{c['variant']} rows={c.get('rows')} com={c.get('commission')}" for c in checks))

    # Exact server-side numbers for every query of this session.
    resume(s)
    keep = ["QUERY_ID", "QUERY_TAG", "QUERY_TYPE", "EXECUTION_STATUS", "ERROR_MESSAGE", "START_TIME", "END_TIME",
            "TOTAL_ELAPSED_TIME", "COMPILATION_TIME", "EXECUTION_TIME", "QUEUED_PROVISIONING_TIME",
            "QUEUED_OVERLOAD_TIME", "BYTES_SCANNED", "PERCENTAGE_SCANNED_FROM_CACHE", "BYTES_SPILLED_TO_LOCAL_STORAGE",
            "BYTES_SPILLED_TO_REMOTE_STORAGE", "PARTITIONS_SCANNED", "PARTITIONS_TOTAL", "ROWS_PRODUCED",
            "WAREHOUSE_SIZE", "CREDITS_USED_CLOUD_SERVICES", "QUERY_TEXT"]
    hist = s.sql(
        "SELECT * FROM TABLE(BENCH_LAB.INFORMATION_SCHEMA.QUERY_HISTORY_BY_SESSION("
        f"SESSION_ID => {session_id}, RESULT_LIMIT => 10000)) ORDER BY start_time"
    ).to_pandas()
    hist = hist[[c for c in keep if c in hist.columns]]
    hist.to_csv(out_dir / f"query-history-{stamp}.csv", index=False)

    try:
        met = s.sql(f"SELECT * FROM TABLE(BENCH_LAB.INFORMATION_SCHEMA.WAREHOUSE_METERING_HISTORY("
                    f"DATEADD('hour', -12, CURRENT_TIMESTAMP()), CURRENT_TIMESTAMP(), '{WH}'))").to_pandas()
        met.to_csv(out_dir / f"metering-{stamp}.csv", index=False)
    except Exception as e:
        out.write(json.dumps({"step": "metering_unavailable", "error": str(e)[:300]}) + "\n")
    suspend(s)
    log(f"done; estimated billed warehouse time {billed_s:.0f} s = {billed_s / 3600:.3f} credits")


if __name__ == "__main__":
    main()
