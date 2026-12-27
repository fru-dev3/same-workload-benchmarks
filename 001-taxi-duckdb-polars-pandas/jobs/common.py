"""Shared settings for the NYC taxi job: sizes, columns, airport zones.

Every engine answers the same five questions on the same files with the same
filters. Only the way each tool expresses the job differs (idiomatic code).
"""
from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

DATA_DIR = Path(os.environ.get("TAXI_DATA_DIR", Path(__file__).resolve().parents[1] / "data"))
YELLOW_DIR = DATA_DIR / "yellow"
ZONES_CSV = DATA_DIR / "taxi_zone_lookup.csv"

# Only the columns the five questions need.
COLUMNS = [
    "tpep_pickup_datetime",
    "PULocationID",
    "DOLocationID",
    "trip_distance",
    "fare_amount",
    "tip_amount",
    "total_amount",
    "payment_type",
]

# Zone ids from taxi_zone_lookup.csv: 1 Newark Airport, 132 JFK Airport, 138 LaGuardia Airport.
AIRPORT_IDS = (1, 132, 138)

# Size ladder. Each size is a list of monthly files and a pickup-time window.
# Trips whose pickup time falls outside the window (bad clocks in the raw data)
# are dropped by every engine in the same way.
SIZES = {
    "1m": ("2025-01", "2025-01"),
    "3m": ("2025-01", "2025-03"),
    "6m": ("2025-01", "2025-06"),
    "1y": ("2025-01", "2025-12"),
    "3y": ("2023-01", "2025-12"),
}
SIZE_ORDER = list(SIZES)


def _months(first: str, last: str) -> list[str]:
    y, m = map(int, first.split("-"))
    ly, lm = map(int, last.split("-"))
    out = []
    while (y, m) <= (ly, lm):
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def files_for(size: str) -> list[str]:
    first, last = SIZES[size]
    return [str(YELLOW_DIR / f"yellow_tripdata_{ym}.parquet") for ym in _months(first, last)]


def window_for(size: str) -> tuple[datetime, datetime]:
    first, last = SIZES[size]
    y, m = map(int, last.split("-"))
    end = datetime(y + (m == 12), 1 if m == 12 else m + 1, 1)
    fy, fm = map(int, first.split("-"))
    return datetime(fy, fm, 1), end


QUESTIONS = {
    "q1_busiest_hours": "Trips and average total fare by pickup hour",
    "q2_revenue_by_borough": "Trips and revenue by pickup borough (zone lookup join)",
    "q3_tip_patterns": "Card trips: average tip percent and share tipped by distance band",
    "q4_airport_trips": "Trips to or from JFK, LaGuardia and Newark: count, average total, average distance",
    "q5_month_over_month": "Trips and revenue per month with month-over-month revenue growth",
}
