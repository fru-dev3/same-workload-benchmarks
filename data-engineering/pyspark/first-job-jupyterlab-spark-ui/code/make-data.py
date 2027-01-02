"""Makes the Kettle Ridge demo data (a made-up outdoor gear shop): 35 monthly order CSV files and products.csv.

Run it in the project folder, with the virtual environment active:
    python code/make-data.py            20 million orders, about 1 GB, as in the video
    python code/make-data.py 200000     a small set for a quick try
The seeds are fixed, so every run makes the same rows. It replaces data/orders.
"""
import sys, csv, os, calendar
from pyspark.sql import SparkSession, functions as F
N = int(sys.argv[1]) if len(sys.argv) > 1 else 20_000_000
OUT = "data"
os.makedirs(OUT, exist_ok=True)
spark = SparkSession.builder.master("local[4]").appName("kr-gen").config("spark.driver.memory", "4g").config("spark.ui.enabled", "false").getOrCreate()
cats = {
 "Tents": [("Ridgeline 2P Tent", 289), ("Ridgeline 4P Tent", 449), ("Summit Bivy", 179), ("Basecamp 6P Tent", 649), ("Trail Tarp", 89), ("Kettle Dome 3P", 359)],
 "Sleeping Bags": [("Ember 20F Bag", 219), ("Ember 0F Bag", 299), ("Pinecone Kids Bag", 79), ("Drift Quilt", 189), ("Cloud Pad", 129), ("Featherlite Pillow", 39)],
 "Backpacks": [("Switchback 45L Pack", 199), ("Switchback 65L Pack", 259), ("Daypack 22L", 89), ("Summit Sling", 49), ("Hydro Pack 12L", 109), ("Hauler Duffel 90L", 149)],
 "Footwear": [("Talus Hiking Boot", 179), ("Talus Mid GTX", 219), ("Creek Sandal", 69), ("Scree Trail Runner", 149), ("Camp Slipper", 49), ("Merino Hike Socks", 24)],
 "Jackets": [("Storm Shell Jacket", 249), ("Ember Down Jacket", 279), ("Fleece Midlayer", 99), ("Wind Hoodie", 119), ("Rain Pants", 129), ("Insulated Vest", 149)],
 "Cooking": [("Kettle Stove", 79), ("Titan Pot Set", 59), ("Camp Mug", 19), ("Fuel Canister", 9), ("Spork Set", 12), ("Water Filter", 49)],
 "Climbing": [("Granite Harness", 89), ("Dynamic Rope 60m", 229), ("Locking Carabiner", 15), ("Chalk Bag", 25), ("Belay Device", 35), ("Climbing Helmet", 79)],
 "Accessories": [("Headlamp 400", 45), ("Trekking Poles", 119), ("Map Case", 19), ("First Aid Kit", 39), ("Sun Hat", 34), ("Dry Bag 20L", 29)],
}
rows = []; pid = 100
for c, items in cats.items():
    for name, price in items:
        pid += 1; rows.append((pid, name, c, price))
with open(f"{OUT}/products.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["product_id", "product_name", "category", "list_price"]); w.writerows(rows)
P = len(rows)
# months Jan 2024 .. Nov 2026 with season and growth weights
season = [0.55, 0.55, 0.75, 0.95, 1.15, 1.35, 1.4, 1.3, 1.0, 0.85, 1.1, 1.45]
months = []
for y in (2024, 2025, 2026):
    for m in range(1, 13):
        if y == 2026 and m == 12: break
        g = {2024: 1.0, 2025: 1.18, 2026: 1.31}[y]
        months.append((f"{y}-{m:02d}-01", calendar.monthrange(y, m)[1], season[m-1] * g))
tot = sum(w for _, _, w in months); acc = 0; mrows = []
for d, nd, w in months:
    lo = acc / tot; acc += w; mrows.append((d, nd, lo, acc / tot))
M = spark.createDataFrame(mrows, "month_start string, ndays int, lo double, hi double").withColumn("month_start", F.to_date("month_start"))
regions = [("Pacific Northwest", .22), ("Mountain West", .19), ("Northeast", .17), ("Midwest", .14), ("Southwest", .13), ("Southeast", .15)]
reg = F.lit(None)
acc = 0
expr = "CASE "
for r, w in regions:
    acc += w; expr += f"WHEN r2 < {acc:.4f} THEN '{r}' "
expr += "ELSE 'Southeast' END"
base = (spark.range(N, numPartitions=16)
    .withColumn("r1", F.rand(271)).withColumn("r2", F.rand(272)).withColumn("r3", F.rand(273))
    .withColumn("r4", F.rand(274)).withColumn("r5", F.rand(275)).withColumn("r6", F.rand(276)))
o = (base.join(F.broadcast(M), (F.col("r1") >= M.lo) & (F.col("r1") < M.hi))
    .select(
        (F.col("id") + 1000000).alias("order_id"),
        F.date_add("month_start", (F.col("r3") * F.col("ndays")).cast("int")).alias("order_date"),
        F.expr(expr).alias("region"),
        F.when(F.col("r4") < 0.58, "web").otherwise("store").alias("channel"),
        (F.lit(101) + F.floor(F.pow(F.col("r5"), F.lit(1.35)) * P)).cast("int").alias("product_id"),
        (F.lit(1) + F.floor(F.pow(F.col("r6"), F.lit(2.2)) * 4)).cast("int").alias("quantity"),
        F.when(F.col("r3") * 7 % 1 < 0.18, F.lit(0.15)).when(F.col("r3") * 13 % 1 < 0.07, F.lit(0.30)).otherwise(F.lit(0.0)).alias("discount"),
        (F.col("r2") * 101 % 1 < 0.06).alias("returned"),
    ))
import shutil, glob
tmp = "data/.orders-tmp"
(o.withColumn("ym", F.date_format("order_date", "yyyy-MM")).repartition("ym")
  .write.mode("overwrite").partitionBy("ym").option("header", True).csv(tmp))
dst = f"{OUT}/orders"; shutil.rmtree(dst, ignore_errors=True); os.makedirs(dst)
for d in sorted(glob.glob(f"{tmp}/ym=*")):
    parts = glob.glob(f"{d}/part-*.csv"); assert len(parts) == 1, d
    shutil.move(parts[0], f"{dst}/orders-{d.split('=')[1]}.csv")
shutil.rmtree(tmp)
print("files", len(os.listdir(dst)))
spark.stop()
