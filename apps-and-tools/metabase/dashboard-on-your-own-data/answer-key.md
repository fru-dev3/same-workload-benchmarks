# Answer key

Written down before the film was recorded. The film found all eight in Metabase. Data: the made-up Kettle Ridge seed in `configs/initdb/`.

| # | Question | Where in Metabase | Answer |
|---|---|---|---|
| 1 | How many returns are in the data? | Returns, count of rows | 360 |
| 2 | Most common return reason and its count | Count by Reason | defective, 118 |
| 3 | Ember 2 return rate (returned units / sold units) | Order items left joined to Returns and Products, custom expression | 9.0% (135 of 1,500) |
| 4 | Returns in November 2026 | Count by month of return date | 104 |
| 5 | November, Ember 2, defective, shipped from DC-West | Drill through from the November point | 44 |
| 6 | Customers with two or more returns | The one SQL question, `sql/repeat-returners.sql` | 9 |
| 7 | Returns with the dashboard filter September 1 to November 30, on return date | Dashboard number card | 213 |
| 8 | Refunds in the same filter | Dashboard number card, sum of refund | $42,737.00 |

## The mistake shown on purpose

The same date filter wired to the order date instead of the return date gives 186 returns and $36,614.00. A stove bought in August and returned in September drops out.

All time: 360 returns, $75,470.00 in refunds.

## Check the data without Metabase

With the stack running, from the `configs` folder:

```bash
docker compose exec -T db psql -U postgres < ../sql/check.sql
```

Each answer is printed under a line that names the expected value.
