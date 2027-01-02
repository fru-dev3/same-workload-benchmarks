# Metabase: a free dashboard on your own data

Part of [frudevplus](../../../README.md). Get just this project:

```bash
git clone --depth 1 https://github.com/fru-dev3/frudevplus.git
cd frudevplus/apps-and-tools/metabase/dashboard-on-your-own-data
```

Companion files for the tutorial "Metabase From Zero: A Free Dashboard on Your Own Data". Kettle Ridge is a made-up company and all data is made up: six months, June to November 2026, 12 products, 2,400 customers, 6,900 orders, 8,900 order items and 360 returns.

## What is in this folder

- `configs/compose.yaml`: Postgres 17 and Metabase, the file used in the film.
- `configs/.env.example`: the three passwords, as placeholders.
- `configs/initdb/02-kettle-ridge-seed.sql`: the demo data used in the film.
- `configs/initdb/01-databases.sh`: creates the databases and users. Written for this folder, because the film's own init script was not kept.
- `sql/repeat-returners.sql`: the one SQL question in the film.
- `sql/check.sql`: recomputes the answers straight from Postgres.
- `answer-key.md`: the eight numbers to find.

## Versions in the film

Ubuntu, 4 CPU cores, 8 GB memory, Docker with the Compose plugin, Metabase open source edition v0.66.3 (AGPL licence), Postgres 17. Metabase is limited to 2 GB of Java memory. The free edition only: no paid features, no cloud.

## Steps, in film order

### 1. Start Postgres and Metabase

Install Docker first. Then set your own passwords and start:

```bash
cd configs
cp .env.example .env
# edit .env before the first start
docker compose up -d
docker compose ps --format "table {{.Service}}\t{{.Image}}\t{{.Status}}"
```

The first start takes about a minute and a half. Then open `http://localhost:3000`. Both ports listen on this computer only.

Anonymous tracking and the update check are switched off in the compose file before the first start.

### 2. Set up Metabase

1. Create the admin account.
2. What will you use Metabase for: Self-service analytics.
3. Add your data: choose to add it later, so the sample data comes first.
4. Usage data: the film's wizard still showed the tracking switch on, so turn it off there too.
5. Leave the newsletter off and skip the AI setup.

### 3. A quick tour

Home page, sidebar, search and the New button. Open Browse databases and the sample database. Try New, Question on the sample data: summarize orders by month, view the SQL, and visualize. Look through Examples and Admin.

### 4. Connect the database

In Admin, add a PostgreSQL database:

| Field | Value |
|---|---|
| Display name | Kettle Ridge |
| Host | `db` |
| Port | `5432` |
| Database name | `kettle_ridge` |
| Username | `metabase_reader` |
| Password | the `READER_PASS` you set in `.env` |

This user can read and cannot write.

Then in Table Metadata, on the returns table: add a one line description; give Refund the description "money paid back in US dollars" and the type Currency, shown in every cell; make Reason a category; set Order ID as a foreign key to Orders.

In the film the foreign key target said "Field access denied", because the read-only user could not see primary keys. The fix was to grant it the REFERENCES right in Postgres and sync the schema again. The seed file here already includes that grant.

### 5. Count and group

1. New question, Kettle Ridge, Returns.
2. Summarize, count of rows.
3. Group by Reason. Sort by the count, descending, and run again.
4. Save as `Returns by reason` in a new collection, `Returns review`.

### 6. A return rate with two joins

1. New question from Order Items.
2. Join Returns on Order Item ID, as a left join, so items never returned stay in.
3. Join Products.
4. Summarize with a custom expression named `Return rate`:

```text
Sum([Returns - Order Item → Quantity]) / Sum([Quantity])
```

5. Group by Product Name and sort by the rate, high to low.
6. Visualize as a bar chart and show the rate as a percent with one decimal place.

The fuel canister and the mug set show no bar: never returned, so the sum is empty, not zero.

### 7. Make a model

New model with the notebook editor: start from Returns; join Products and keep the name and category; join Orders and keep the order date, channel and warehouse. Run it (360 rows), give the joined columns short names, and save it as `Returns, enriched`.

### 8. Drill into the spike

1. New question from the model: count by return date, by month. Save as `Returns by month`.
2. Click the November point and break it out by product name.
3. Switch to bars, click Ember 2 and break it out by reason.
4. Click defective and break it out by warehouse.
5. Save as a new question. Click the bar to see the records behind it.

### 9. X-ray

In the Kettle Ridge tables, hover over Returns and click the lightning bolt. Save it if you want to keep it as a sketch.

### 10. One SQL question

New, SQL query, Kettle Ridge. Paste `sql/repeat-returners.sql`, run it and save it as `Repeat returners`.

### 11. The dashboard

1. Save two number questions: count of returns as `Total returns`, and sum of refund as `Total refunds`.
2. New dashboard, `Kettle Ridge returns`, in `Returns review`.
3. Add six cards: the two totals, returns by month, returns by reason, the return rate and repeat returners.
4. Add a date filter labeled `Return date`.
5. The mistake on purpose: connect both number cards to the order date, save, and set a fixed range from September 1 to November 30, 2026.
6. Edit again and connect both number cards to the return date.

The other four cards are not connected to the filter, so they still show all time.

## Stop and remove

From the `configs` folder, `docker compose down` stops the stack. `docker compose down -v` also deletes the data.

## Not tested in the film

Metabot and the AI features, paid features such as row and column security and single sign on, email alerts and subscriptions, embedding, uploads, caching, many users at once, other databases, and upgrades.
