"""DuckDB version: plain SQL straight on the Parquet files.

Idiomatic DuckDB per its docs: query Parquet in place with read_parquet,
let the engine push filters and column selection into the scan, default
settings (all cores, default memory limit).
"""
import duckdb

ENGINE = "duckdb"
VERSION = duckdb.__version__

# --- job start ---
def setup(files, zones_csv, start, end):
    con = duckdb.connect()
    file_list = ", ".join(f"'{f}'" for f in files)
    con.execute(f"""
        CREATE VIEW trips AS
        SELECT * FROM read_parquet([{file_list}], union_by_name = true)
        WHERE tpep_pickup_datetime >= TIMESTAMP '{start}'
          AND tpep_pickup_datetime <  TIMESTAMP '{end}'
    """)
    con.execute(f"CREATE VIEW zones AS SELECT * FROM read_csv('{zones_csv}')")
    return con


Q1 = """
SELECT hour(tpep_pickup_datetime) AS pickup_hour,
       count(*)                   AS trips,
       avg(total_amount)          AS avg_total
FROM trips
GROUP BY pickup_hour
ORDER BY pickup_hour
"""

Q2 = """
SELECT z.Borough           AS borough,
       count(*)            AS trips,
       sum(t.total_amount) AS revenue
FROM trips t
JOIN zones z ON t.PULocationID = z.LocationID
GROUP BY borough
ORDER BY borough
"""

Q3 = """
SELECT CASE WHEN trip_distance < 1  THEN '0-1'
            WHEN trip_distance < 2  THEN '1-2'
            WHEN trip_distance < 5  THEN '2-5'
            WHEN trip_distance < 10 THEN '5-10'
            ELSE '10+' END                       AS distance_band,
       count(*)                                  AS trips,
       avg(tip_amount / fare_amount) * 100       AS avg_tip_pct,
       avg(CASE WHEN tip_amount > 0 THEN 1.0 ELSE 0.0 END) AS share_tipped
FROM trips
WHERE payment_type = 1 AND fare_amount > 0
GROUP BY distance_band
ORDER BY distance_band
"""

Q4 = """
WITH a AS (
    SELECT CASE WHEN PULocationID IN (1, 132, 138) THEN PULocationID
                WHEN DOLocationID IN (1, 132, 138) THEN DOLocationID END AS airport_id,
           total_amount, trip_distance
    FROM trips
)
SELECT z.Zone              AS airport,
       count(*)            AS trips,
       avg(a.total_amount) AS avg_total,
       avg(a.trip_distance) AS avg_distance
FROM a JOIN zones z ON a.airport_id = z.LocationID
GROUP BY airport
ORDER BY airport
"""

Q5 = """
WITH m AS (
    SELECT date_trunc('month', tpep_pickup_datetime) AS month,
           count(*)          AS trips,
           sum(total_amount) AS revenue
    FROM trips
    GROUP BY month
)
SELECT month, trips, revenue,
       (revenue - lag(revenue) OVER (ORDER BY month))
         / lag(revenue) OVER (ORDER BY month) * 100 AS revenue_growth_pct
FROM m
ORDER BY month
"""


def q1_busiest_hours(con):
    return con.sql(Q1).df()


def q2_revenue_by_borough(con):
    return con.sql(Q2).df()


def q3_tip_patterns(con):
    return con.sql(Q3).df()


def q4_airport_trips(con):
    return con.sql(Q4).df()


def q5_month_over_month(con):
    return con.sql(Q5).df()
# --- job end ---


def to_pandas(result):
    return result


def teardown(con):
    con.close()
