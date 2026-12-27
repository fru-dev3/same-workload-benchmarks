"""Download the Stack Overflow posts we need (questions and answers, no body text)
from the Hugging Face mirror of the official Stack Exchange data dump
(mikex86/stackoverflow-posts, posts before 2023-06-14, CC BY-SA).
DuckDB reads only the needed columns over HTTP, so about 3 GB is fetched instead of 34 GB."""
import sys, time, duckdb
from pathlib import Path

OUT = Path(__file__).parent / "data" / "so" / "raw"
OUT.mkdir(parents=True, exist_ok=True)
BASE = "https://huggingface.co/datasets/mikex86/stackoverflow-posts/resolve/main/stackoverflow-posts-{:05d}-of-00058.parquet"

con = duckdb.connect()
con.sql("INSTALL httpfs; LOAD httpfs; SET threads=4")
for i in range(58):
    dst = OUT / f"posts-{i:05d}.parquet"
    if dst.exists() and dst.stat().st_size > 0:
        continue
    t = time.time()
    for attempt in range(4):
        try:
            con.sql(f"""COPY (
                SELECT Id, PostTypeId, AcceptedAnswerId, ParentId, Score, ViewCount,
                       CASE WHEN PostTypeId = 1 THEN Title END AS Title,
                       FavoriteCount, CreationDate, OwnerUserId, Tags
                FROM read_parquet('{BASE.format(i)}')
                WHERE PostTypeId IN (1, 2)
            ) TO '{dst}.part' (FORMAT parquet, COMPRESSION zstd)""")
            Path(f"{dst}.part").rename(dst)
            break
        except Exception as e:
            print(f"file {i} try {attempt}: {e}", flush=True)
            time.sleep(10 * (attempt + 1))
    else:
        sys.exit(f"file {i} failed")
    print(f"file {i}: {dst.stat().st_size/1e6:.0f} MB in {time.time()-t:.0f} s", flush=True)
print("done")
