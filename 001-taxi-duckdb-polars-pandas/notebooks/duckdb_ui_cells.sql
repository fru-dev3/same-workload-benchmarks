-- DuckDB Local UI cells. Paste each block into its own cell. The UI shows the time of each cell.
-- Cell 0: choose the size (trips_1m, trips_1y or trips_3y)
CREATE OR REPLACE VIEW trips AS SELECT * FROM trips_3y;

-- Cell 1: how many trips?
SELECT count(*) AS trips FROM trips;

-- Cell 2: busiest hours
SELECT hour(tpep_pickup_datetime) AS pickup_hour,
       count(*)                   AS trips,
       avg(total_amount)          AS avg_total
FROM trips
GROUP BY pickup_hour
ORDER BY pickup_hour;

-- Cell 3: revenue by borough
SELECT z.Borough           AS borough,
       count(*)            AS trips,
       sum(t.total_amount) AS revenue
FROM trips t
JOIN zones z ON t.PULocationID = z.LocationID
GROUP BY borough
ORDER BY borough;

-- Cell 4: tip patterns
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
ORDER BY distance_band;

-- Cell 5: airport trips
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
ORDER BY airport;

-- Cell 6: month over month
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
ORDER BY month;
