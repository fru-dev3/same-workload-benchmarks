"""Build data/bench.duckdb: the two real datasets the models are asked about.

TAXI: NYC TLC yellow taxi trips, all of 2025 (pickup time in 2025), plus the zone table
      and the code tables from the TLC data dictionary.
SO:   Stack Overflow questions, answers and question tags, from the official data dump
      (posts before 2023-06-14, CC BY-SA, via the Hugging Face mirror mikex86/stackoverflow-posts).
"""
import duckdb, time
from pathlib import Path

HERE = Path(__file__).parent
DB = HERE / "data" / "bench.duckdb"

def main():
    if DB.exists():
        DB.unlink()
    con = duckdb.connect(str(DB))
    t = time.time()
    taxi = HERE / "data" / "taxi"
    con.sql(f"""CREATE TABLE taxi_trips AS
        SELECT * FROM read_parquet('{taxi}/yellow_tripdata_2025-*.parquet', union_by_name = true)
        WHERE year(tpep_pickup_datetime) = 2025""")
    con.sql(f"""CREATE TABLE taxi_zones AS
        SELECT LocationID, Borough, Zone, service_zone FROM read_csv('{taxi}/taxi_zone_lookup.csv')""")
    con.sql("""CREATE TABLE taxi_payment_types AS SELECT * FROM (VALUES
        (0, 'Flex Fare trip'), (1, 'Credit card'), (2, 'Cash'), (3, 'No charge'),
        (4, 'Dispute'), (5, 'Unknown'), (6, 'Voided trip')) t(payment_type, payment_name)""")
    con.sql("""CREATE TABLE taxi_rate_codes AS SELECT * FROM (VALUES
        (1, 'Standard rate'), (2, 'JFK'), (3, 'Newark'), (4, 'Nassau or Westchester'),
        (5, 'Negotiated fare'), (6, 'Group ride'), (99, 'Unknown')) t(RatecodeID, rate_name)""")
    con.sql("""CREATE TABLE taxi_vendors AS SELECT * FROM (VALUES
        (1, 'Creative Mobile Technologies'), (2, 'Curb Mobility'), (6, 'Myle Technologies'),
        (7, 'Helix')) t(VendorID, vendor_name)""")
    print(f"taxi tables in {time.time()-t:.0f} s", flush=True)

    t = time.time()
    raw = HERE / "data" / "so" / "raw"
    con.sql(f"""CREATE TEMP VIEW p AS SELECT * FROM read_parquet('{raw}/posts-*.parquet')""")
    con.sql("""CREATE TABLE so_answers AS
        SELECT Id AS answer_id, ParentId AS question_id, CAST(CreationDate AS TIMESTAMP) AS creation_date,
               Score AS score, OwnerUserId AS owner_user_id
        FROM p WHERE PostTypeId = 2 ORDER BY answer_id""")
    con.sql("""CREATE TABLE so_questions AS
        SELECT q.Id AS question_id, CAST(q.CreationDate AS TIMESTAMP) AS creation_date, q.Title AS title,
               q.Score AS score, q.ViewCount AS view_count, coalesce(a.n, 0) AS answer_count,
               q.AcceptedAnswerId AS accepted_answer_id, q.OwnerUserId AS owner_user_id
        FROM p q LEFT JOIN (SELECT question_id, count(*) AS n FROM so_answers GROUP BY 1) a ON a.question_id = q.Id
        WHERE q.PostTypeId = 1 ORDER BY q.Id""")
    con.sql("""CREATE TABLE so_question_tags AS
        SELECT DISTINCT Id AS question_id, unnest(Tags) AS tag FROM p WHERE PostTypeId = 1 ORDER BY 1, 2""")
    print(f"so tables in {time.time()-t:.0f} s", flush=True)
    for (name,) in con.execute("SELECT table_name FROM duckdb_tables() ORDER BY 1").fetchall():
        print(name, con.execute(f"SELECT count(*) FROM {name}").fetchone()[0])
    con.close()

if __name__ == "__main__":
    main()
