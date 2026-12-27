"""Polars version: lazy API with the streaming engine.

Idiomatic Polars per its docs: scan_parquet (lazy), select only the needed
columns, filter early, collect with engine="streaming" so data larger than
memory is processed in batches. Default thread pool (all cores).
"""
import polars as pl

from common import COLUMNS

ENGINE = "polars"
VERSION = pl.__version__
COLLECT = {"engine": "streaming"}

# --- job start ---
def setup(files, zones_csv, start, end):
    trips = (
        # The TLC files store zone ids as int32 in some months and int64 in others;
        # Polars asks for an explicit upcast rule when one scan mixes them.
        pl.scan_parquet(files, extra_columns="ignore",
                        cast_options=pl.ScanCastOptions(integer_cast="upcast"))
        .select(COLUMNS)
        .filter(pl.col("tpep_pickup_datetime").is_between(start, end, closed="left"))
    )
    zones = pl.read_csv(zones_csv).lazy().with_columns(pl.col("LocationID").cast(pl.Int64))
    return trips, zones


def q1_busiest_hours(ctx):
    trips, _ = ctx
    return (
        trips.group_by(pl.col("tpep_pickup_datetime").dt.hour().alias("pickup_hour"))
        .agg(pl.len().alias("trips"), pl.col("total_amount").mean().alias("avg_total"))
        .sort("pickup_hour")
        .collect(**COLLECT)
    )


def q2_revenue_by_borough(ctx):
    trips, zones = ctx
    return (
        trips.with_columns(pl.col("PULocationID").cast(pl.Int64))
        .join(zones, left_on="PULocationID", right_on="LocationID")
        .group_by(pl.col("Borough").alias("borough"))
        .agg(pl.len().alias("trips"), pl.col("total_amount").sum().alias("revenue"))
        .sort("borough")
        .collect(**COLLECT)
    )


def q3_tip_patterns(ctx):
    trips, _ = ctx
    d = pl.col("trip_distance")
    band = (
        pl.when(d < 1).then(pl.lit("0-1"))
        .when(d < 2).then(pl.lit("1-2"))
        .when(d < 5).then(pl.lit("2-5"))
        .when(d < 10).then(pl.lit("5-10"))
        .otherwise(pl.lit("10+"))
        .alias("distance_band")
    )
    return (
        trips.filter((pl.col("payment_type") == 1) & (pl.col("fare_amount") > 0))
        .group_by(band)
        .agg(
            pl.len().alias("trips"),
            ((pl.col("tip_amount") / pl.col("fare_amount")).mean() * 100).alias("avg_tip_pct"),
            (pl.col("tip_amount") > 0).mean().alias("share_tipped"),
        )
        .sort("distance_band")
        .collect(**COLLECT)
    )


def q4_airport_trips(ctx):
    trips, zones = ctx
    airports = [1, 132, 138]
    airport_id = (
        pl.when(pl.col("PULocationID").is_in(airports)).then(pl.col("PULocationID"))
        .when(pl.col("DOLocationID").is_in(airports)).then(pl.col("DOLocationID"))
        .cast(pl.Int64)
        .alias("airport_id")
    )
    return (
        trips.select(airport_id, "total_amount", "trip_distance")
        .join(zones, left_on="airport_id", right_on="LocationID")
        .group_by(pl.col("Zone").alias("airport"))
        .agg(
            pl.len().alias("trips"),
            pl.col("total_amount").mean().alias("avg_total"),
            pl.col("trip_distance").mean().alias("avg_distance"),
        )
        .sort("airport")
        .collect(**COLLECT)
    )


def q5_month_over_month(ctx):
    trips, _ = ctx
    return (
        trips.group_by(pl.col("tpep_pickup_datetime").dt.truncate("1mo").alias("month"))
        .agg(pl.len().alias("trips"), pl.col("total_amount").sum().alias("revenue"))
        .sort("month")
        .with_columns(
            ((pl.col("revenue") - pl.col("revenue").shift(1)) / pl.col("revenue").shift(1) * 100)
            .alias("revenue_growth_pct")
        )
        .collect(**COLLECT)
    )
# --- job end ---


def to_pandas(result):
    return result.to_pandas()


def teardown(ctx):
    pass
