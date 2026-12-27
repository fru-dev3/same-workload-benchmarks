"""Grade saved model replies by running their SQL and comparing the RESULT with the gold result.

Run after run_models.py, when no model is loaded, so the SQL does not compete with the model.

  python grade.py                      # grade every model under results/raw
  python grade.py --model qwen2.5-coder:7b

Rules (also in METHODOLOGY.md):
- The SQL is the last ```sql block in the reply (else the last ``` block, else a reply that starts with SELECT/WITH).
- It runs read-only in DuckDB with a 60 second limit.
- Right: same number of rows, and every gold column matches a different returned column so the rows match
  as a multiset. Extra returned columns are allowed. Column names do not matter.
- Whole numbers in the gold must match exactly. Decimals match within 0.05 or 0.1 percent, whichever is larger.
  Text matches ignoring case and outer spaces.
- When the question asks for a ranked list, the returned rows must also be in the gold order of the ranking column
  (ties may come in any order).
Statuses: right, wrong (ran, wrong answer), error (SQL failed or took over 60 s), no_sql (no query found),
loop (the model hit its token limit before it finished).
"""
import argparse
import datetime as dt
import decimal
import itertools
import json
import re
import threading
from pathlib import Path

import duckdb

from questions import QUESTIONS

HERE = Path(__file__).parent
DB = HERE / "data" / "bench.duckdb"
RAW = HERE / "results" / "raw"
GOLD_CACHE = HERE / "results" / "gold.json"
TIMEOUT_S = 60
ABS_TOL, REL_TOL = 0.05, 1e-3


def extract_sql(text: str) -> str | None:
    if not text:
        return None
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    blocks = re.findall(r"```sql\s*\n?(.*?)```", text, flags=re.S | re.I)
    if not blocks:
        blocks = re.findall(r"```[a-zA-Z]*\s*\n?(.*?)```", text, flags=re.S)
    if blocks:
        sql = blocks[-1].strip()
    else:
        m = re.search(r"^\s*((?:WITH|SELECT)\b.*)", text, flags=re.S | re.I | re.M)
        sql = m.group(1).strip() if m else None
    if not sql:
        return None
    return sql.rstrip().rstrip(";").strip() or None


def norm(v):
    if v is None:
        return None
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, int):
        return v
    if isinstance(v, decimal.Decimal):
        return int(v) if v == v.to_integral_value() and abs(v) < 2**53 else float(v)
    if isinstance(v, float):
        return v
    if isinstance(v, (dt.datetime, dt.date, dt.time)):
        return v.isoformat()
    if isinstance(v, dt.timedelta):
        return v.total_seconds()
    return str(v).strip().lower()


def same_value(gold, pred) -> bool:
    if gold is None or pred is None:
        return gold is None and pred is None
    gnum = isinstance(gold, (int, float))
    pnum = isinstance(pred, (int, float))
    if gnum and pnum:
        if isinstance(gold, int) and (isinstance(pred, int) or float(pred).is_integer()):
            return gold == int(pred)
        if isinstance(gold, int):
            return False
        return abs(gold - pred) <= max(ABS_TOL, REL_TOL * abs(gold))
    if gnum or pnum:
        return False
    return gold == pred


def sort_key(v):
    if v is None:
        return (0, 0)
    if isinstance(v, (int, float)):
        return (1, round(float(v), 1))
    return (2, v)


def rows_match(gold_rows, pred_rows) -> bool:
    """Multiset match with tolerance. Sort both, then compare; fall back to greedy matching."""
    if len(gold_rows) != len(pred_rows):
        return False
    g = sorted(gold_rows, key=lambda r: tuple(sort_key(x) for x in r))
    p = sorted(pred_rows, key=lambda r: tuple(sort_key(x) for x in r))
    if all(all(same_value(a, b) for a, b in zip(gr, pr)) for gr, pr in zip(g, p)):
        return True
    left = list(pred_rows)
    for gr in gold_rows:
        for i, pr in enumerate(left):
            if all(same_value(a, b) for a, b in zip(gr, pr)):
                del left[i]
                break
        else:
            return False
    return True


def compare(gold_cols, gold_rows, pred_cols, pred_rows, rank_col=None):
    """Return (is_right, reason)."""
    if len(pred_rows) != len(gold_rows):
        return False, f"rows {len(pred_rows)} vs gold {len(gold_rows)}"
    k, m = len(gold_cols), len(pred_cols)
    if m < k:
        return False, f"columns {m} vs gold {k}"
    gold_rows = [tuple(norm(x) for x in r) for r in gold_rows]
    pred_rows = [tuple(norm(x) for x in r) for r in pred_rows]

    # candidate returned columns for each gold column: same sorted values
    def col(rows, j):
        return [r[j] for r in rows]

    cands = []
    for j in range(k):
        gc = col(gold_rows, j)
        cj = [c for c in range(m) if rows_match([(x,) for x in gc], [(x,) for x in col(pred_rows, c)])]
        if not cj:
            return False, f"no returned column matches gold column {gold_cols[j]}"
        cands.append(cj)
    for combo in itertools.product(*cands):
        if len(set(combo)) < k:
            continue
        proj = [tuple(r[c] for c in combo) for r in pred_rows]
        if not rows_match(gold_rows, proj):
            continue
        if rank_col is not None:
            rj = gold_cols.index(rank_col)
            gseq = [r[rj] for r in gold_rows]
            pseq = [r[combo[rj]] for r in pred_rows]
            if not all(same_value(a, b) for a, b in zip(gseq, pseq)):
                return False, "right rows, wrong order"
        return True, "match"
    return False, "values match per column but not per row"


def run_sql(con, sql):
    timer = threading.Timer(TIMEOUT_S, con.interrupt)
    timer.start()
    try:
        cur = con.execute(sql)
        cols = [d[0] for d in cur.description] if cur.description else []
        rows = cur.fetchmany(10001)
        return cols, rows, None
    except Exception as e:  # noqa: BLE001 - any SQL failure is an "error" status
        msg = str(e).splitlines()[0][:300]
        if "INTERRUPT" in msg.upper():
            msg = f"timeout over {TIMEOUT_S} s"
        return None, None, msg
    finally:
        timer.cancel()


def connect():
    con = duckdb.connect(str(DB), read_only=True)
    con.execute("SET enable_external_access = false")
    return con


def gold_results(con):
    if GOLD_CACHE.exists():
        cached = json.loads(GOLD_CACHE.read_text())
        if cached.get("db_mtime") == DB.stat().st_mtime:
            return cached["gold"]
    gold = {}
    for q in QUESTIONS:
        cols, rows, err = run_sql(con, q["sql"])
        assert err is None, (q["id"], err)
        gold[q["id"]] = {"cols": cols, "rows": [[norm(x) for x in r] for r in rows]}
    GOLD_CACHE.parent.mkdir(parents=True, exist_ok=True)
    GOLD_CACHE.write_text(json.dumps({"db_mtime": DB.stat().st_mtime, "gold": gold}, indent=1))
    return gold


def grade_reply(con, q, gold, reply: dict) -> dict:
    out = {"id": q["id"], "dataset": q["dataset"], "tier": q["tier"], "try": reply["try"]}
    text = reply.get("content") or ""
    sql = extract_sql(text)
    out["sql"] = sql
    if reply.get("done_reason") == "length":
        out.update(status="loop", reason="hit the token limit before it finished")
        return out
    if reply.get("error"):
        out.update(status="error", reason="model call failed: " + reply["error"][:200])
        return out
    if not sql:
        out.update(status="no_sql", reason="no query in reply")
        return out
    cols, rows, err = run_sql(con, sql)
    if err:
        out.update(status="error", reason=err)
        return out
    ok, reason = compare(gold["cols"], [tuple(r) for r in gold["rows"]], cols, rows, q.get("rank_col"))
    out.update(status="right" if ok else "wrong", reason=reason)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", help="grade one model folder name or tag")
    args = ap.parse_args()
    con = connect()
    gold = gold_results(con)
    qs = {q["id"]: q for q in QUESTIONS}
    models = sorted(p for p in RAW.iterdir() if p.is_dir()) if RAW.exists() else []
    if args.model:
        models = [p for p in models if p.name == safe_name(args.model)]
    for mdir in models:
        graded = []
        for f in sorted(mdir.glob("*.json")):
            reply = json.loads(f.read_text())
            q = qs[reply["id"]]
            g = grade_reply(con, q, gold[q["id"]], reply)
            for key in ("seconds", "eval_count", "eval_tok_s", "prompt_eval_count", "done_reason"):
                g[key] = reply.get(key)
            graded.append(g)
        out = HERE / "results" / "graded" / f"{mdir.name}.jsonl"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("".join(json.dumps(g) + "\n" for g in graded))
        right = sum(g["status"] == "right" for g in graded)
        print(f"{mdir.name}: {right}/{len(graded)} right  -> {out.relative_to(HERE)}")


def safe_name(tag: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", tag)


if __name__ == "__main__":
    main()
