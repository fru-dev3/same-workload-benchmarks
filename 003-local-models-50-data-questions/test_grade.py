"""Checks the grader on known right and known wrong answers. Run: python test_grade.py"""
from grade import compare, connect, extract_sql, gold_results, grade_reply, run_sql
from questions import QUESTIONS

con = connect()
gold = gold_results(con)
qs = {q["id"]: q for q in QUESTIONS}


def check(qid, sql, expect):
    reply = {"id": qid, "try": 1, "content": f"Here you go:\n```sql\n{sql}\n```", "done_reason": "stop"}
    g = grade_reply(con, qs[qid], gold[qid], reply)
    flag = "ok " if g["status"] == expect else "BAD"
    print(f"{flag} {qid} expect {expect:5} got {g['status']:5} ({g['reason']})")
    return g["status"] == expect


ok = True
# every gold query must grade right against itself
for q in QUESTIONS:
    ok &= check(q["id"], q["sql"], "right")

# known right variants
ok &= check("T01", "SELECT 'all' AS label, COUNT(1) AS n FROM taxi_trips", "right")          # extra column
ok &= check("T15", "SELECT ROUND(100.0*AVG(CASE WHEN payment_type=1 THEN 1 ELSE 0 END),2) FROM taxi_trips", "right")  # rounded
ok &= check("T06", "SELECT count(*) c, extract(month FROM tpep_pickup_datetime) m FROM taxi_trips GROUP BY 2 ORDER BY 1 DESC LIMIT 1", "right")  # swapped columns
ok &= check("T12", """SELECT z.Zone, count(*) n FROM taxi_trips t JOIN taxi_zones z ON t.PULocationID=z.LocationID
                     GROUP BY 1 ORDER BY 2 DESC LIMIT 5;""", "right")
ok &= check("S25", """SELECT owner_user_id, sum(score) s FROM so_answers WHERE creation_date >= '2022-01-01' AND creation_date < '2023-01-01'
                     AND owner_user_id IS NOT NULL GROUP BY 1 ORDER BY s DESC, owner_user_id DESC LIMIT 5""", "right")  # tie in other order
# known wrong variants
ok &= check("T15", "SELECT AVG(CASE WHEN payment_type=1 THEN 1 ELSE 0 END) FROM taxi_trips", "wrong")   # 0 to 1, not percent
ok &= check("T12", """SELECT z.Zone, count(*) n FROM taxi_trips t JOIN taxi_zones z ON t.PULocationID=z.LocationID
                     GROUP BY 1 ORDER BY 2 ASC LIMIT 5""", "wrong")
ok &= check("T20", """SELECT dz.Borough, count(*) n FROM taxi_trips t JOIN taxi_zones pu ON t.PULocationID=pu.LocationID
                     JOIN taxi_zones dz ON t.DOLocationID=dz.LocationID WHERE pu.Zone='JFK Airport' GROUP BY 1 ORDER BY 2 LIMIT 3""", "wrong")
ok &= check("T05", "SELECT count(*) FROM taxi_trips WHERE PULocationID IN (SELECT LocationID FROM taxi_zones WHERE Borough='Brooklyn')", "wrong")
ok &= check("S06", "SELECT count(*) FROM so_questions WHERE accepted_answer_id IS NULL", "wrong")
ok &= check("T01", "SELECT count(*) FROM taxi_tripz", "error")
ok &= check("T01", "COPY taxi_trips TO 'x.csv'", "error")       # read-only, no file writes

r = grade_reply(con, qs["T01"], gold["T01"], {"id": "T01", "try": 1, "content": "I am not sure.", "done_reason": "stop"})
ok &= r["status"] == "no_sql"
r = grade_reply(con, qs["T01"], gold["T01"], {"id": "T01", "try": 1, "content": "Let me think. " * 50, "done_reason": "length"})
ok &= r["status"] == "loop"
assert extract_sql("<think>```sql\nSELECT 1\n```</think>\n```sql\nSELECT 2;\n```") == "SELECT 2"
print("ALL OK" if ok else "SOME CHECKS FAILED")
