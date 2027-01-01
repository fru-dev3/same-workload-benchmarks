"""The exact prompt every model gets. Same text for every model, no examples, no retries with hints.

The model sees the tables for one dataset (TAXI or SO) plus a short glossary that fixes the
business words, so a right answer depends on SQL skill, not on guessing what "revenue" means.
"""

SYSTEM = (
    "You are a data analyst. You write one DuckDB SQL query that answers the question. "
    "Use only the tables and columns given. Reply with the query in a ```sql code block."
)

TAXI_SCHEMA = """\
-- NYC yellow taxi trips with a pickup in 2025 (48.7 million rows)
CREATE TABLE taxi_trips (
  VendorID INTEGER,                 -- see taxi_vendors
  tpep_pickup_datetime TIMESTAMP,
  tpep_dropoff_datetime TIMESTAMP,
  passenger_count BIGINT,           -- NULL for some trips
  trip_distance DOUBLE,             -- miles
  RatecodeID BIGINT,                -- see taxi_rate_codes, NULL for some trips
  store_and_fwd_flag VARCHAR,
  PULocationID INTEGER,             -- pickup zone, see taxi_zones
  DOLocationID INTEGER,             -- dropoff zone, see taxi_zones
  payment_type BIGINT,              -- see taxi_payment_types
  fare_amount DOUBLE,
  extra DOUBLE,
  mta_tax DOUBLE,
  tip_amount DOUBLE,
  tolls_amount DOUBLE,
  improvement_surcharge DOUBLE,
  total_amount DOUBLE,              -- what the rider paid, all fees and tips included
  congestion_surcharge DOUBLE,
  Airport_fee DOUBLE,
  cbd_congestion_fee DOUBLE         -- Manhattan congestion relief zone fee
);
CREATE TABLE taxi_zones (LocationID BIGINT, Borough VARCHAR, Zone VARCHAR, service_zone VARCHAR);
  -- Borough values: Manhattan, Brooklyn, Queens, Bronx, Staten Island, EWR, Unknown, N/A
  -- Zone examples: 'JFK Airport', 'LaGuardia Airport', 'Newark Airport', 'Midtown Center'
CREATE TABLE taxi_payment_types (payment_type INTEGER, payment_name VARCHAR);
  -- 0 Flex Fare trip, 1 Credit card, 2 Cash, 3 No charge, 4 Dispute, 5 Unknown, 6 Voided trip
CREATE TABLE taxi_rate_codes (RatecodeID INTEGER, rate_name VARCHAR);
  -- 1 Standard rate, 2 JFK, 3 Newark, 4 Nassau or Westchester, 5 Negotiated fare, 6 Group ride, 99 Unknown
CREATE TABLE taxi_vendors (VendorID INTEGER, vendor_name VARCHAR);
  -- 1 Creative Mobile Technologies, 2 Curb Mobility, 6 Myle Technologies, 7 Helix
"""

TAXI_GLOSSARY = """\
- A trip belongs to the month, day and hour of its pickup time.
- Revenue means total_amount. Fare means fare_amount. Tip means tip_amount.
- Borough and zone questions use the pickup zone unless the question says dropoff.
- Use every trip in the table. Do not remove outliers or odd values unless the question says so.
"""

SO_SCHEMA = """\
-- Stack Overflow questions and answers from July 2008 to 25 January 2023
CREATE TABLE so_questions (
  question_id BIGINT,
  creation_date TIMESTAMP,
  title VARCHAR,
  score BIGINT,
  view_count BIGINT,
  answer_count BIGINT,              -- number of answers in so_answers
  accepted_answer_id BIGINT,        -- NULL when no answer was accepted
  owner_user_id BIGINT              -- NULL when the user is unknown or deleted
);
CREATE TABLE so_answers (
  answer_id BIGINT,
  question_id BIGINT,               -- the question it answers
  creation_date TIMESTAMP,
  score BIGINT,
  owner_user_id BIGINT              -- NULL when the user is unknown or deleted
);
CREATE TABLE so_question_tags (question_id BIGINT, tag VARCHAR);
  -- one row per tag on a question, tags are lower case like 'python', 'c#', 'node.js'
"""

SO_GLOSSARY = """\
- A question belongs to the year and month of its creation_date.
- Answered means the question has at least one answer. Accepted means accepted_answer_id is not NULL.
- The data ends on 25 January 2023, so 2022 is the last full year.
"""

COMMON_RULES = """\
- Give percentages from 0 to 100, not 0 to 1.
- Give months as numbers 1 to 12 and years as numbers.
- Return only the columns the question asks for.
"""


def build_messages(question: dict) -> list[dict]:
    if question["dataset"] == "TAXI":
        schema, glossary = TAXI_SCHEMA, TAXI_GLOSSARY
    else:
        schema, glossary = SO_SCHEMA, SO_GLOSSARY
    user = (
        f"Database: DuckDB.\n\nTables:\n{schema}\nMeaning of words:\n{glossary}{COMMON_RULES}\n"
        f"Question: {question['q']}\n\nReply with one SQL query in a ```sql code block."
    )
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]
