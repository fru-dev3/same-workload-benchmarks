"""Pandas version: load once, then answer the five questions in memory.

Idiomatic pandas per its "Scaling to large datasets" guide: read Parquet with
the pyarrow engine and only the needed columns, aggregate before joining to
the small zone table, use vectorised NumPy expressions instead of apply.
Pandas runs these operations on one core.
"""
import numpy as np
import pandas as pd

from common import COLUMNS

ENGINE = "pandas"
VERSION = pd.__version__

# --- job start ---
def setup(files, zones_csv, start, end):
    df = pd.concat(
        (pd.read_parquet(f, columns=COLUMNS, engine="pyarrow") for f in files),
        ignore_index=True,
    )
    ts = df["tpep_pickup_datetime"]
    df = df[(ts >= start) & (ts < end)]
    zones = pd.read_csv(zones_csv, keep_default_na=False)  # keep the literal "N/A" borough
    return df, zones


def q1_busiest_hours(ctx):
    df, _ = ctx
    return (
        df.groupby(df["tpep_pickup_datetime"].dt.hour.rename("pickup_hour"))
        .agg(trips=("total_amount", "size"), avg_total=("total_amount", "mean"))
        .reset_index()
    )


def q2_revenue_by_borough(ctx):
    df, zones = ctx
    by_zone = df.groupby("PULocationID").agg(
        trips=("total_amount", "size"), revenue=("total_amount", "sum")
    )
    merged = by_zone.join(zones.set_index("LocationID")["Borough"], how="inner")
    return (
        merged.groupby("Borough").agg(trips=("trips", "sum"), revenue=("revenue", "sum"))
        .rename_axis("borough").reset_index()
    )


def q3_tip_patterns(ctx):
    df, _ = ctx
    card = df[(df["payment_type"] == 1) & (df["fare_amount"] > 0)]
    d = card["trip_distance"]
    band = np.select(
        [d < 1, d < 2, d < 5, d < 10], ["0-1", "1-2", "2-5", "5-10"], default="10+"
    )
    tmp = pd.DataFrame({
        "distance_band": band,
        "tip_pct": card["tip_amount"].to_numpy() / card["fare_amount"].to_numpy(),
        "tipped": (card["tip_amount"] > 0).to_numpy(),
    })
    out = tmp.groupby("distance_band").agg(
        trips=("tip_pct", "size"), avg_tip_pct=("tip_pct", "mean"), share_tipped=("tipped", "mean")
    ).reset_index()
    out["avg_tip_pct"] *= 100
    return out


def q4_airport_trips(ctx):
    df, zones = ctx
    airports = [1, 132, 138]
    pu, do = df["PULocationID"], df["DOLocationID"]
    airport_id = np.where(pu.isin(airports), pu, np.where(do.isin(airports), do, -1))
    keep = airport_id != -1
    tmp = pd.DataFrame({
        "airport_id": airport_id[keep],
        "total_amount": df["total_amount"].to_numpy()[keep],
        "trip_distance": df["trip_distance"].to_numpy()[keep],
    })
    out = tmp.groupby("airport_id").agg(
        trips=("total_amount", "size"),
        avg_total=("total_amount", "mean"),
        avg_distance=("trip_distance", "mean"),
    )
    out = out.join(zones.set_index("LocationID")["Zone"].rename("airport"))
    return out.reset_index(drop=True)[["airport", "trips", "avg_total", "avg_distance"]]


def q5_month_over_month(ctx):
    df, _ = ctx
    out = (
        df.groupby(pd.Grouper(key="tpep_pickup_datetime", freq="MS"))
        .agg(trips=("total_amount", "size"), revenue=("total_amount", "sum"))
        .rename_axis("month").reset_index()
    )
    out["revenue_growth_pct"] = out["revenue"].pct_change() * 100
    return out
# --- job end ---


def to_pandas(result):
    return result


def teardown(ctx):
    pass
