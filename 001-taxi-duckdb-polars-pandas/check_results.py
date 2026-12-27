"""Check that every engine gave the same answers.

Compares results/answers/<size>/<engine>/<question>.csv across engines.
Text and integer columns must match exactly; decimal columns must match to a
relative tolerance of 1e-9 (sums run in a different order on each engine).
Usage: python check_results.py [answers_dir]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "results" / "answers"
bad = 0
for size_dir in sorted(p for p in root.iterdir() if p.is_dir()):
    engines = sorted(p.name for p in size_dir.iterdir() if p.is_dir())
    if len(engines) < 2:
        print(f"{size_dir.name}: only {engines}, nothing to compare")
        continue
    ref = engines[0]
    for q in sorted(f.name for f in (size_dir / ref).glob("*.csv")):
        a = pd.read_csv(size_dir / ref / q, keep_default_na=False, na_values=[""])
        for other in engines[1:]:
            f = size_dir / other / q
            if not f.exists():
                print(f"{size_dir.name} {q}: missing for {other}")
                bad += 1
                continue
            b = pd.read_csv(f, keep_default_na=False, na_values=[""])
            msg = ""
            if a.shape != b.shape or list(a.columns) != list(b.columns):
                msg = f"shape/columns differ {a.shape} {list(a.columns)} vs {b.shape} {list(b.columns)}"
            else:
                a2 = a.sort_values(list(a.columns[:1])).reset_index(drop=True)
                b2 = b.sort_values(list(b.columns[:1])).reset_index(drop=True)
                for c in a.columns:
                    x, y = a2[c], b2[c]
                    if pd.api.types.is_float_dtype(x) or pd.api.types.is_float_dtype(y):
                        if not np.allclose(x.astype(float), y.astype(float), rtol=1e-9, atol=1e-9, equal_nan=True):
                            msg += f" {c} values differ;"
                    elif c == "month":
                        if not (pd.to_datetime(x) == pd.to_datetime(y)).all():
                            msg += f" {c} differs;"
                    elif not (x.astype(str) == y.astype(str)).all():
                        msg += f" {c} differs;"
            status = "OK" if not msg else "DIFF" + msg
            bad += bool(msg)
            print(f"{size_dir.name:>3} {q:<28} {ref} vs {other}: {status}")
print("ALL ANSWERS MATCH" if bad == 0 else f"{bad} MISMATCHES")
sys.exit(1 if bad else 0)
