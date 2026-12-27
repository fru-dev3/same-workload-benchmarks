"""Turn graded replies into the scorecard and charts.

Reads  results/graded/<model>.jsonl (grade.py) and results/runs/<model>.json (run_models.py)
Writes results/scorecard.csv and .md   one row per model
       results/by_question.csv         right tries per model and question
       charts/*.png and charts/dark/*.png

Scorecard columns:
- right_pct: right answers out of all tries (50 questions x tries)
- always_right: questions right in every try
- wrong_pct: the query ran and returned an answer, but the answer is wrong (the "confident wrong" answers)
- error_pct, no_sql_pct, loop_pct: the other ways to fail
- median_s, p90_s: seconds per answer, from the request to the full reply, model already loaded
- tok_s: median generated tokens per second
- model_gb: size of the loaded model as Ollama reports it; peak_used_gb: peak memory in use on the whole Mac
"""
import json
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
CHARTS = HERE / "charts"
STATUS_ORDER = ["right", "wrong", "error", "no_sql", "loop"]
STATUS_LABEL = {"right": "Right", "wrong": "Wrong but sure", "error": "SQL error", "no_sql": "No query", "loop": "Ran out of tokens"}
STATUS_COLOR = {"right": "#2E9E5B", "wrong": "#D64545", "error": "#E8A33D", "no_sql": "#8A8A8A", "loop": "#6B4FBB"}


def load():
    rows = []
    for f in sorted((RES / "graded").glob("*.jsonl")):
        for line in f.read_text().splitlines():
            if line.strip():
                g = json.loads(line)
                g["model_dir"] = f.stem
                rows.append(g)
    df = pd.DataFrame(rows)
    runs = {}
    for f in sorted((RES / "runs").glob("*.json")):
        runs[f.stem] = json.loads(f.read_text())
    return df, runs


def scorecard(df, runs):
    out = []
    for m, g in df.groupby("model_dir"):
        run = runs.get(m, {})
        n = len(g)
        per_q = g.groupby("id").status.apply(lambda s: (s == "right").all())
        row = {"model": run.get("model", m),
               "params": (run.get("details") or {}).get("parameter_size"),
               "quant": (run.get("details") or {}).get("quantization"),
               "answers": n, "tries": g["try"].nunique(),
               "right_pct": round(100 * (g.status == "right").mean(), 1),
               "always_right": int(per_q.sum())}
        for s in STATUS_ORDER[1:]:
            row[f"{s}_pct"] = round(100 * (g.status == s).mean(), 1)
        for tier in ("easy", "medium", "hard"):
            t = g[g.tier == tier]
            row[f"{tier}_right_pct"] = round(100 * (t.status == "right").mean(), 1) if len(t) else None
        for ds in ("TAXI", "SO"):
            t = g[g.dataset == ds]
            row[f"{ds.lower()}_right_pct"] = round(100 * (t.status == "right").mean(), 1) if len(t) else None
        row["median_s"] = round(g.seconds.median(), 2)
        row["p90_s"] = round(g.seconds.quantile(0.9), 2)
        row["tok_s"] = round(g.eval_tok_s.median(), 1) if g.eval_tok_s.notna().any() else None
        row["median_tokens"] = int(g.eval_count.median()) if g.eval_count.notna().any() else None
        row["model_gb"] = round(run["loaded_size_bytes"] / 2**30, 2) if run.get("loaded_size_bytes") else None
        row["peak_used_gb"] = round(run["peak_system_used_bytes"] / 2**30, 2) if run.get("peak_system_used_bytes") else None
        row["machine"] = (run.get("machine") or {}).get("chip")
        out.append(row)
    sc = pd.DataFrame(out).sort_values(["right_pct", "median_s"], ascending=[False, True])
    return sc


def by_question(df):
    t = df.assign(right=(df.status == "right").astype(int)).pivot_table(
        index=["id", "dataset", "tier"], columns="model_dir", values="right", aggfunc="sum").reset_index()
    return t


def charts(sc, df, dark=False):
    folder = CHARTS / "dark" if dark else CHARTS
    folder.mkdir(parents=True, exist_ok=True)
    plt.style.use("dark_background" if dark else "default")
    fg = "white" if dark else "black"
    names = sc.model.tolist()

    # 1. right answers
    fig, ax = plt.subplots(figsize=(10, 0.55 * len(names) + 1.5))
    ax.barh(names[::-1], sc.right_pct[::-1], color=STATUS_COLOR["right"])
    for i, v in enumerate(sc.right_pct[::-1]):
        ax.text(v + 1, i, f"{v:.0f}%", va="center", color=fg)
    ax.set_xlim(0, 105)
    ax.set_xlabel("Right answers, % of all tries")
    ax.set_title("50 data questions in plain English: right answers")
    fig.tight_layout()
    fig.savefig(folder / "right_answers.png", dpi=160)
    plt.close(fig)

    # 2. what every answer turned into
    fig, ax = plt.subplots(figsize=(10, 0.55 * len(names) + 1.8))
    left = pd.Series(0.0, index=range(len(names)))
    for s in STATUS_ORDER:
        vals = (sc.right_pct if s == "right" else sc[f"{s}_pct"]).reset_index(drop=True)[::-1].reset_index(drop=True)
        ax.barh(names[::-1], vals, left=left, color=STATUS_COLOR[s], label=STATUS_LABEL[s])
        left += vals
    ax.set_xlim(0, 100)
    ax.set_xlabel("% of all tries")
    ax.legend(ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.35), frameon=False, fontsize=8)
    ax.set_title("Where the answers went")
    fig.tight_layout()
    fig.savefig(folder / "answer_outcomes.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 3. speed vs right
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.scatter(sc.median_s, sc.right_pct, s=80, color=STATUS_COLOR["right"])
    for _, r in sc.iterrows():
        ax.annotate(r.model, (r.median_s, r.right_pct), textcoords="offset points", xytext=(6, 4), fontsize=8, color=fg)
    ax.set_xlabel("Median seconds per answer")
    ax.set_ylabel("Right answers, %")
    ax.set_title("Faster is left, better is up")
    fig.tight_layout()
    fig.savefig(folder / "speed_vs_right.png", dpi=160)
    plt.close(fig)

    # 4. by tier
    fig, ax = plt.subplots(figsize=(10, 5))
    w = 0.8 / 3
    x = range(len(names))
    for k, (tier, color) in enumerate([("easy", "#7FC8A9"), ("medium", "#3A9D6E"), ("hard", "#1E5E40")]):
        ax.bar([i + (k - 1) * w for i in x], sc[f"{tier}_right_pct"], width=w, label=tier, color=color)
    ax.set_xticks(list(x))
    ax.set_xticklabels(names, rotation=30, ha="right", fontsize=8)
    ax.set_ylabel("Right answers, %")
    ax.set_ylim(0, 100)
    ax.legend(frameon=False)
    ax.set_title("Right answers by question difficulty")
    fig.tight_layout()
    fig.savefig(folder / "by_difficulty.png", dpi=160)
    plt.close(fig)


def main():
    df, runs = load()
    if df.empty:
        print("no graded replies yet, run grade.py first")
        return
    sc = scorecard(df, runs)
    sc.to_csv(RES / "scorecard.csv", index=False)
    cols = ["model", "params", "right_pct", "always_right", "wrong_pct", "error_pct", "loop_pct",
            "easy_right_pct", "medium_right_pct", "hard_right_pct", "median_s", "tok_s", "model_gb"]
    (RES / "scorecard.md").write_text(sc[cols].to_markdown(index=False) + "\n")
    by_question(df).to_csv(RES / "by_question.csv", index=False)
    charts(sc, df)
    charts(sc, df, dark=True)
    print(sc[cols].to_string(index=False))


if __name__ == "__main__":
    main()
