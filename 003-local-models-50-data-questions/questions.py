"""The 50 questions, in plain English, with the hand-written answer SQL (the gold answer).

Each question: id, dataset (TAXI or SO), tier (easy, medium, hard), the question as a
manager would ask it, the gold SQL, and order_matters (True when the question asks for
a ranked or ordered list). Grading compares query RESULTS, not SQL text (see grade.py).
"""

QUESTIONS = [
    # ---------------- TAXI: NYC yellow taxi trips, 2025 ----------------
    # easy
    dict(id="T01", dataset="TAXI", tier="easy",
         q="How many taxi trips were there in 2025?",
         sql="SELECT count(*) AS trips FROM taxi_trips"),
    dict(id="T02", dataset="TAXI", tier="easy",
         q="How many trips were paid in cash?",
         sql="SELECT count(*) AS trips FROM taxi_trips WHERE payment_type = 2"),
    dict(id="T03", dataset="TAXI", tier="easy",
         q="What was the total revenue of all trips?",
         sql="SELECT sum(total_amount) AS revenue FROM taxi_trips"),
    dict(id="T04", dataset="TAXI", tier="easy",
         q="What was the average trip distance in miles?",
         sql="SELECT avg(trip_distance) AS avg_miles FROM taxi_trips"),
    dict(id="T05", dataset="TAXI", tier="easy",
         q="How many trips started in Manhattan?",
         sql="""SELECT count(*) AS trips FROM taxi_trips t JOIN taxi_zones z ON t.PULocationID = z.LocationID
                WHERE z.Borough = 'Manhattan'"""),
    dict(id="T06", dataset="TAXI", tier="easy",
         q="Which month had the most trips? Give the month number (1 to 12) and its number of trips.",
         sql="""SELECT month(tpep_pickup_datetime) AS month, count(*) AS trips FROM taxi_trips
                GROUP BY 1 ORDER BY trips DESC LIMIT 1"""),
    dict(id="T07", dataset="TAXI", tier="easy",
         q="How many trips had more than 4 passengers?",
         sql="SELECT count(*) AS trips FROM taxi_trips WHERE passenger_count > 4"),
    dict(id="T08", dataset="TAXI", tier="easy",
         q="What was the largest single tip?",
         sql="SELECT max(tip_amount) AS largest_tip FROM taxi_trips"),
    dict(id="T09", dataset="TAXI", tier="easy",
         q="How many trips did each vendor have? Show the vendor name and its number of trips.",
         sql="""SELECT v.vendor_name, count(*) AS trips FROM taxi_trips t JOIN taxi_vendors v USING (VendorID)
                GROUP BY 1"""),
    dict(id="T10", dataset="TAXI", tier="easy",
         q="How many trips paid the CBD congestion fee (a fee greater than zero)?",
         sql="SELECT count(*) AS trips FROM taxi_trips WHERE cbd_congestion_fee > 0"),
    # medium
    dict(id="T11", dataset="TAXI", tier="medium",
         q="For each pickup borough, show the number of trips and the total revenue, from the highest revenue to the lowest.",
         sql="""SELECT z.Borough, count(*) AS trips, sum(t.total_amount) AS revenue
                FROM taxi_trips t JOIN taxi_zones z ON t.PULocationID = z.LocationID
                GROUP BY 1 ORDER BY revenue DESC""", order_matters=True, rank_col="revenue"),
    dict(id="T12", dataset="TAXI", tier="medium",
         q="What are the 5 pickup zones with the most trips? Show the zone name and the number of trips, busiest first.",
         sql="""SELECT z.Zone, count(*) AS trips FROM taxi_trips t JOIN taxi_zones z ON t.PULocationID = z.LocationID
                GROUP BY 1 ORDER BY trips DESC LIMIT 5""", order_matters=True, rank_col="trips"),
    dict(id="T13", dataset="TAXI", tier="medium",
         q="For credit card trips, what were total tips as a percentage of total fares in each month? Show the month number and the percentage.",
         sql="""SELECT month(tpep_pickup_datetime) AS month, 100.0 * sum(tip_amount) / sum(fare_amount) AS tip_pct
                FROM taxi_trips WHERE payment_type = 1 GROUP BY 1 ORDER BY 1"""),
    dict(id="T14", dataset="TAXI", tier="medium",
         q="Which hour of the day (0 to 23) has the highest average total amount per trip? Show the hour and that average.",
         sql="""SELECT hour(tpep_pickup_datetime) AS hour, avg(total_amount) AS avg_total FROM taxi_trips
                GROUP BY 1 ORDER BY avg_total DESC LIMIT 1"""),
    dict(id="T15", dataset="TAXI", tier="medium",
         q="What percentage of all trips were paid by credit card?",
         sql="SELECT 100.0 * count(*) FILTER (WHERE payment_type = 1) / count(*) AS pct FROM taxi_trips"),
    dict(id="T16", dataset="TAXI", tier="medium",
         q="What is the average trip time in minutes for trips from any Manhattan zone to JFK Airport?",
         sql="""SELECT avg(date_diff('second', t.tpep_pickup_datetime, t.tpep_dropoff_datetime)) / 60.0 AS avg_minutes
                FROM taxi_trips t JOIN taxi_zones pu ON t.PULocationID = pu.LocationID
                JOIN taxi_zones dz ON t.DOLocationID = dz.LocationID
                WHERE pu.Borough = 'Manhattan' AND dz.Zone = 'JFK Airport'"""),
    dict(id="T17", dataset="TAXI", tier="medium",
         q="How many trips started or ended at LaGuardia Airport in each month? Show the month number and the number of trips.",
         sql="""SELECT month(t.tpep_pickup_datetime) AS month, count(*) AS trips
                FROM taxi_trips t JOIN taxi_zones pu ON t.PULocationID = pu.LocationID
                JOIN taxi_zones dz ON t.DOLocationID = dz.LocationID
                WHERE pu.Zone = 'LaGuardia Airport' OR dz.Zone = 'LaGuardia Airport' GROUP BY 1 ORDER BY 1"""),
    dict(id="T18", dataset="TAXI", tier="medium",
         q="Which day of the week had the most trips? Give the day name in English and the number of trips.",
         sql="""SELECT dayname(tpep_pickup_datetime) AS day, count(*) AS trips FROM taxi_trips
                GROUP BY 1 ORDER BY trips DESC LIMIT 1"""),
    dict(id="T19", dataset="TAXI", tier="medium",
         q="What is the average fare amount of trips charged the JFK rate code?",
         sql="""SELECT avg(t.fare_amount) AS avg_fare FROM taxi_trips t JOIN taxi_rate_codes r USING (RatecodeID)
                WHERE r.rate_name = 'JFK'"""),
    dict(id="T20", dataset="TAXI", tier="medium",
         q="For trips that started at JFK Airport, which 3 dropoff boroughs had the most trips? Show the borough and the number of trips, most first.",
         sql="""SELECT dz.Borough, count(*) AS trips FROM taxi_trips t
                JOIN taxi_zones pu ON t.PULocationID = pu.LocationID JOIN taxi_zones dz ON t.DOLocationID = dz.LocationID
                WHERE pu.Zone = 'JFK Airport' GROUP BY 1 ORDER BY trips DESC LIMIT 3""", order_matters=True, rank_col="trips"),
    # hard
    dict(id="T21", dataset="TAXI", tier="hard",
         q="For February to December, show each month's number of trips and the percentage change in trips compared with the month before.",
         sql="""WITH m AS (SELECT month(tpep_pickup_datetime) AS month, count(*) AS trips FROM taxi_trips GROUP BY 1)
                SELECT month, trips, 100.0 * (trips - lag(trips) OVER (ORDER BY month)) / lag(trips) OVER (ORDER BY month) AS pct_change
                FROM m QUALIFY month >= 2 ORDER BY month"""),
    dict(id="T22", dataset="TAXI", tier="hard",
         q="For trips starting in each of Manhattan, Brooklyn, Queens and the Bronx, what was the most common dropoff zone? Show the pickup borough, the dropoff zone and the number of trips.",
         sql="""WITH c AS (SELECT pu.Borough, dz.Zone, count(*) AS trips FROM taxi_trips t
                  JOIN taxi_zones pu ON t.PULocationID = pu.LocationID JOIN taxi_zones dz ON t.DOLocationID = dz.LocationID
                  WHERE pu.Borough IN ('Manhattan', 'Brooklyn', 'Queens', 'Bronx') GROUP BY 1, 2)
                SELECT Borough, Zone, trips FROM c QUALIFY row_number() OVER (PARTITION BY Borough ORDER BY trips DESC) = 1"""),
    dict(id="T23", dataset="TAXI", tier="hard",
         q="What was the busiest pickup zone in each month? Show the month number, the zone name and its number of trips.",
         sql="""WITH c AS (SELECT month(t.tpep_pickup_datetime) AS month, z.Zone, count(*) AS trips
                  FROM taxi_trips t JOIN taxi_zones z ON t.PULocationID = z.LocationID GROUP BY 1, 2)
                SELECT month, Zone, trips FROM c QUALIFY row_number() OVER (PARTITION BY month ORDER BY trips DESC) = 1
                ORDER BY month"""),
    dict(id="T24", dataset="TAXI", tier="hard",
         q="What percentage of trips had a total amount above the average total amount of all trips?",
         sql="""SELECT 100.0 * count(*) FILTER (WHERE total_amount > (SELECT avg(total_amount) FROM taxi_trips)) / count(*) AS pct
                FROM taxi_trips"""),
    dict(id="T25", dataset="TAXI", tier="hard",
         q="What is the median trip distance for each payment type? Show the payment type name and the median distance.",
         sql="""SELECT p.payment_name, median(t.trip_distance) AS median_miles
                FROM taxi_trips t JOIN taxi_payment_types p USING (payment_type) GROUP BY 1"""),

    # ---------------- SO: Stack Overflow questions and answers, 2008 to Jan 2023 ----------------
    # easy
    dict(id="S01", dataset="SO", tier="easy",
         q="How many questions were asked on Stack Overflow in 2020?",
         sql="SELECT count(*) AS questions FROM so_questions WHERE year(creation_date) = 2020"),
    dict(id="S02", dataset="SO", tier="easy",
         q="How many answers are there in total?",
         sql="SELECT count(*) AS answers FROM so_answers"),
    dict(id="S03", dataset="SO", tier="easy",
         q="Which question has the most views? Show its question id, title and view count.",
         sql="SELECT question_id, title, view_count FROM so_questions ORDER BY view_count DESC LIMIT 1"),
    dict(id="S04", dataset="SO", tier="easy",
         q="How many questions are tagged python?",
         sql="SELECT count(*) AS questions FROM so_question_tags WHERE tag = 'python'"),
    dict(id="S05", dataset="SO", tier="easy",
         q="What is the average score of questions asked in 2015?",
         sql="SELECT avg(score) AS avg_score FROM so_questions WHERE year(creation_date) = 2015"),
    dict(id="S06", dataset="SO", tier="easy",
         q="How many questions have no answers at all?",
         sql="SELECT count(*) AS questions FROM so_questions WHERE answer_count = 0"),
    dict(id="S07", dataset="SO", tier="easy",
         q="How many questions have an accepted answer?",
         sql="SELECT count(*) AS questions FROM so_questions WHERE accepted_answer_id IS NOT NULL"),
    dict(id="S08", dataset="SO", tier="easy",
         q="What is the highest score any answer has received?",
         sql="SELECT max(score) AS top_score FROM so_answers"),
    dict(id="S09", dataset="SO", tier="easy",
         q="How many questions were asked in January 2022?",
         sql="""SELECT count(*) AS questions FROM so_questions
                WHERE creation_date >= TIMESTAMP '2022-01-01' AND creation_date < TIMESTAMP '2022-02-01'"""),
    dict(id="S10", dataset="SO", tier="easy",
         q="How many different tags are used on questions?",
         sql="SELECT count(DISTINCT tag) AS tags FROM so_question_tags"),
    # medium
    dict(id="S11", dataset="SO", tier="medium",
         q="What were the 10 most used tags on questions asked in 2022? Show the tag and the number of questions, most first.",
         sql="""SELECT t.tag, count(*) AS questions FROM so_question_tags t JOIN so_questions q USING (question_id)
                WHERE year(q.creation_date) = 2022 GROUP BY 1 ORDER BY questions DESC LIMIT 10""", order_matters=True, rank_col="questions"),
    dict(id="S12", dataset="SO", tier="medium",
         q="How many questions were asked each year from 2009 to 2022? Show the year and the number of questions.",
         sql="""SELECT year(creation_date) AS year, count(*) AS questions FROM so_questions
                WHERE year(creation_date) BETWEEN 2009 AND 2022 GROUP BY 1 ORDER BY 1"""),
    dict(id="S13", dataset="SO", tier="medium",
         q="What percentage of questions asked in 2022 have an accepted answer?",
         sql="""SELECT 100.0 * count(*) FILTER (WHERE accepted_answer_id IS NOT NULL) / count(*) AS pct
                FROM so_questions WHERE year(creation_date) = 2022"""),
    dict(id="S14", dataset="SO", tier="medium",
         q="What percentage of questions tagged pandas have no answer?",
         sql="""SELECT 100.0 * count(*) FILTER (WHERE q.answer_count = 0) / count(*) AS pct
                FROM so_questions q JOIN so_question_tags t USING (question_id) WHERE t.tag = 'pandas'"""),
    dict(id="S15", dataset="SO", tier="medium",
         q="Which user asked the most questions? Show the user id and the number of questions (ignore questions with no known user).",
         sql="""SELECT owner_user_id, count(*) AS questions FROM so_questions WHERE owner_user_id IS NOT NULL
                GROUP BY 1 ORDER BY questions DESC LIMIT 1"""),
    dict(id="S16", dataset="SO", tier="medium",
         q="How many questions are tagged both python and pandas?",
         sql="""SELECT count(*) AS questions FROM so_question_tags a JOIN so_question_tags b USING (question_id)
                WHERE a.tag = 'python' AND b.tag = 'pandas'"""),
    dict(id="S17", dataset="SO", tier="medium",
         q="What is the average score of accepted answers, and the average score of all other answers? Show both numbers in one row.",
         # EXISTS, not a join: 5 answers are the accepted answer of 2 questions each (merged questions).
         sql="""WITH acc AS (SELECT DISTINCT accepted_answer_id AS answer_id FROM so_questions WHERE accepted_answer_id IS NOT NULL)
                SELECT avg(score) FILTER (WHERE answer_id IN (SELECT answer_id FROM acc)) AS accepted_avg,
                       avg(score) FILTER (WHERE answer_id NOT IN (SELECT answer_id FROM acc)) AS other_avg
                FROM so_answers"""),
    dict(id="S18", dataset="SO", tier="medium",
         q="In which year were the most questions tagged docker asked? Show the year and the number of questions.",
         sql="""SELECT year(q.creation_date) AS year, count(*) AS questions FROM so_questions q
                JOIN so_question_tags t USING (question_id) WHERE t.tag = 'docker' GROUP BY 1 ORDER BY questions DESC LIMIT 1"""),
    dict(id="S19", dataset="SO", tier="medium",
         q="What is the median number of views for questions asked in 2021?",
         sql="SELECT median(view_count) AS median_views FROM so_questions WHERE year(creation_date) = 2021"),
    dict(id="S20", dataset="SO", tier="medium",
         q="How many questions tagged javascript were asked in each year from 2019 to 2022? Show the year and the number of questions.",
         sql="""SELECT year(q.creation_date) AS year, count(*) AS questions FROM so_questions q
                JOIN so_question_tags t USING (question_id)
                WHERE t.tag = 'javascript' AND year(q.creation_date) BETWEEN 2019 AND 2022 GROUP BY 1 ORDER BY 1"""),
    # hard
    dict(id="S21", dataset="SO", tier="hard",
         q="For questions asked in 2022 that got at least one answer, what is the median time in hours from the question to its first answer?",
         sql="""WITH f AS (SELECT question_id, min(creation_date) AS first_answer FROM so_answers GROUP BY 1)
                SELECT median(date_diff('second', q.creation_date, f.first_answer) / 3600.0) AS median_hours
                FROM so_questions q JOIN f USING (question_id) WHERE year(q.creation_date) = 2022"""),
    dict(id="S22", dataset="SO", tier="hard",
         q="Among tags used on at least 10,000 questions, which 5 have the highest percentage of questions with an accepted answer? Show the tag and the percentage, highest first.",
         sql="""SELECT t.tag, 100.0 * count(*) FILTER (WHERE q.accepted_answer_id IS NOT NULL) / count(*) AS pct
                FROM so_question_tags t JOIN so_questions q USING (question_id)
                GROUP BY 1 HAVING count(*) >= 10000 ORDER BY pct DESC LIMIT 5""", order_matters=True, rank_col="pct"),
    dict(id="S23", dataset="SO", tier="hard",
         q="For each year from 2015 to 2022, how many questions were tagged python, and what was the percentage change compared with the year before?",
         sql="""WITH y AS (SELECT year(q.creation_date) AS year, count(*) AS questions FROM so_questions q
                  JOIN so_question_tags t USING (question_id) WHERE t.tag = 'python' GROUP BY 1)
                SELECT year, questions, 100.0 * (questions - lag(questions) OVER (ORDER BY year)) / lag(questions) OVER (ORDER BY year) AS pct_change
                FROM y QUALIFY year BETWEEN 2015 AND 2022 ORDER BY year"""),
    dict(id="S24", dataset="SO", tier="hard",
         q="What percentage of questions asked in 2022 got their first answer within one hour?",
         sql="""WITH f AS (SELECT question_id, min(creation_date) AS first_answer FROM so_answers GROUP BY 1)
                SELECT 100.0 * count(*) FILTER (WHERE f.first_answer <= q.creation_date + INTERVAL 1 HOUR) / count(*) AS pct
                FROM so_questions q LEFT JOIN f USING (question_id) WHERE year(q.creation_date) = 2022"""),
    dict(id="S25", dataset="SO", tier="hard",
         q="Which 5 users had the highest total score on answers they posted in 2022? Show the user id and the total score, highest first (ignore answers with no known user).",
         sql="""SELECT owner_user_id, sum(score) AS total_score FROM so_answers
                WHERE year(creation_date) = 2022 AND owner_user_id IS NOT NULL
                GROUP BY 1 ORDER BY total_score DESC LIMIT 5""", order_matters=True, rank_col="total_score"),
]

assert len(QUESTIONS) == 50 and len({x["id"] for x in QUESTIONS}) == 50
