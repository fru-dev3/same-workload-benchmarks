-- Daily revenue report, plain SQL version (Snowsight SQL worksheet).
-- Data: SNOWFLAKE_SAMPLE_DATA.TPCH_SF10, derived from TPC-H (see README for the TPC note).
-- One row per ship day, region and customer segment.
-- Commission rule: 1% of the line's net value under 1,000; 2% under 10,000;
-- 3% under 50,000; 4% from 50,000.

USE WAREHOUSE BENCH_XS_WH;                     -- X-Small, our own warehouse
ALTER SESSION SET USE_CACHED_RESULT = FALSE;   -- no result cache: every run does the work

-- report start
CREATE OR REPLACE TABLE BENCH_LAB.S002.DAILY_REVENUE_SQL AS
WITH lines AS (
    SELECT l.l_shipdate                          AS ship_day,
           r.r_name                              AS region,
           c.c_mktsegment                        AS segment,
           l.l_extendedprice                     AS gross,
           l.l_extendedprice * (1 - l.l_discount) AS net,
           l.l_extendedprice * (1 - l.l_discount) * l.l_tax AS tax
    FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF10.LINEITEM l
    JOIN SNOWFLAKE_SAMPLE_DATA.TPCH_SF10.ORDERS   o ON l.l_orderkey  = o.o_orderkey
    JOIN SNOWFLAKE_SAMPLE_DATA.TPCH_SF10.CUSTOMER c ON o.o_custkey   = c.c_custkey
    JOIN SNOWFLAKE_SAMPLE_DATA.TPCH_SF10.NATION   n ON c.c_nationkey = n.n_nationkey
    JOIN SNOWFLAKE_SAMPLE_DATA.TPCH_SF10.REGION   r ON n.n_regionkey = r.r_regionkey
)
SELECT ship_day, region, segment,
       COUNT(*)   AS line_items,
       SUM(gross) AS gross_revenue,
       SUM(net)   AS net_revenue,
       SUM(tax)   AS tax,
       SUM(CASE WHEN net < 1000  THEN net * 0.01
                WHEN net < 10000 THEN net * 0.02
                WHEN net < 50000 THEN net * 0.03
                ELSE net * 0.04 END) AS commission
FROM lines
GROUP BY ship_day, region, segment;
-- report end

SELECT * FROM BENCH_LAB.S002.DAILY_REVENUE_SQL ORDER BY ship_day DESC, region, segment LIMIT 20;
