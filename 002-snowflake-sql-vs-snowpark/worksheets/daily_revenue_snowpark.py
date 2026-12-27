# Daily revenue report, Snowpark Python version (Snowsight Python worksheet).
# Same report as daily_revenue.sql, three ways to write it in Snowpark:
#   "dataframe"  Snowpark DataFrame API only (Snowpark turns it into SQL)
#   "udf"        the commission rule as a Python function (scalar UDF, row by row)
#   "vudf"       the commission rule as a vectorized UDF (pandas, batches of rows)
# In a Python worksheet: Settings > Handler = main, Packages: add pandas and numpy.
# Data: SNOWFLAKE_SAMPLE_DATA.TPCH_SF10, derived from TPC-H (see README for the TPC note).

from decimal import Decimal

import snowflake.snowpark as snowpark
from snowflake.snowpark import functions as F
from snowflake.snowpark.types import FloatType, PandasSeriesType

SOURCE = "SNOWFLAKE_SAMPLE_DATA.TPCH_SF10"
TARGET = "BENCH_LAB.S002.DAILY_REVENUE_"


# --- report start ---
def commission_py(net: float) -> float:
    """The business rule as a plain Python function."""
    if net < 1000:
        return net * 0.01
    if net < 10000:
        return net * 0.02
    if net < 50000:
        return net * 0.03
    return net * 0.04


def commission_pandas(net):
    """The same rule for a whole batch of rows at once (pandas Series in and out)."""
    import numpy as np
    import pandas as pd

    rate = np.select([net < 1000, net < 10000, net < 50000], [0.01, 0.02, 0.03], default=0.04)
    return pd.Series(net * rate)


def register_udfs(session):
    """Temporary UDFs: they live only for this session."""
    udf = session.udf.register(commission_py, return_type=FloatType(), input_types=[FloatType()])
    vudf = F.pandas_udf(
        commission_pandas,
        session=session,
        return_type=PandasSeriesType(FloatType()),
        input_types=[PandasSeriesType(FloatType())],
        packages=["pandas", "numpy"],
    )
    return {"udf": udf, "vudf": vudf}


def build_report(session, variant="dataframe", source=SOURCE, udfs=None):
    l = session.table(f"{source}.LINEITEM")
    o = session.table(f"{source}.ORDERS")
    c = session.table(f"{source}.CUSTOMER")
    n = session.table(f"{source}.NATION")
    r = session.table(f"{source}.REGION")

    net = F.col("L_EXTENDEDPRICE") * (F.lit(1) - F.col("L_DISCOUNT"))
    lines = (
        l.join(o, l["L_ORDERKEY"] == o["O_ORDERKEY"])
        .join(c, o["O_CUSTKEY"] == c["C_CUSTKEY"])
        .join(n, c["C_NATIONKEY"] == n["N_NATIONKEY"])
        .join(r, n["N_REGIONKEY"] == r["R_REGIONKEY"])
        .select(
            F.col("L_SHIPDATE").alias("SHIP_DAY"),
            F.col("R_NAME").alias("REGION"),
            F.col("C_MKTSEGMENT").alias("SEGMENT"),
            F.col("L_EXTENDEDPRICE").alias("GROSS"),
            net.alias("NET"),
            (net * F.col("L_TAX")).alias("TAX"),
        )
    )

    if variant == "dataframe":
        x = F.col("NET")
        commission = (
            F.when(x < 1000, x * F.lit(Decimal("0.01")))
            .when(x < 10000, x * F.lit(Decimal("0.02")))
            .when(x < 50000, x * F.lit(Decimal("0.03")))
            .otherwise(x * F.lit(Decimal("0.04")))
        )
    else:
        udfs = udfs or register_udfs(session)
        commission = udfs[variant](F.col("NET").cast(FloatType()))

    report = (
        lines.with_column("COMMISSION", commission)
        .group_by("SHIP_DAY", "REGION", "SEGMENT")
        .agg(
            F.count(F.lit(1)).alias("LINE_ITEMS"),
            F.sum("GROSS").alias("GROSS_REVENUE"),
            F.sum("NET").alias("NET_REVENUE"),
            F.sum("TAX").alias("TAX"),
            F.sum("COMMISSION").alias("COMMISSION"),
        )
    )
    report.write.save_as_table(TARGET + variant.upper(), mode="overwrite")
# --- report end ---


def main(session: snowpark.Session):
    session.sql("ALTER SESSION SET USE_CACHED_RESULT = FALSE").collect()
    session.use_warehouse("BENCH_XS_WH")
    build_report(session, "dataframe")
    return session.table(TARGET + "DATAFRAME").sort(F.col("SHIP_DAY").desc()).limit(20)
