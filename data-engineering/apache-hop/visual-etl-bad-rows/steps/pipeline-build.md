# Pipeline and Workflow Settings (Apache Hop 2.20.0)

Project name: `kettle-ridge-etl`
Project home: `~/kettle-ridge-etl` (containing `data/` and an empty `out/` directory)
Run configuration: `local` (Local pipeline engine)

## Pipeline: `refunds-by-category-week.hpl`

| # | Box name | Transform | Settings |
|---|---|---|---|
| 1 | `orders csv` | CSV file input | `${PROJECT_HOME}/data/orders.csv`, header on, delimiter `,`; Get Fields; `qty` Integer, `unit_price` Number format `#.00` |
| 2 | `dedupe orders` | Unique Rows (HashSet) | Compare field: `order_id` |
| 3 | `products json` | JSON Input | `${PROJECT_HOME}/data/products.json`; Get Fields (`$.*.sku`, `$.*.name`, `$.*.category`, `$.*.list_price`) |
| 4 | `lookup category` | Stream Lookup | Lookup transform: `products json`; key `sku = sku`; retrieve `category`, default `Unknown`, type String |
| 5 | `sort orders` | Sort Rows | `order_id` ascending |
| 6 | `returns csv` | CSV file input | `${PROJECT_HOME}/data/returns.csv`; keep `return_date` as String, `qty_returned` Integer |
| 7 | `is iso date` | Filter Rows | Condition: `return_date REGEXP ^\d{4}-\d{2}-\d{2}$`; True hop (green) to `iso date`, False hop (orange) to `us date` |
| 8 | `iso date` | Select Values | Meta-data tab: `return_date` to Date, format `yyyy-MM-dd`, Date format lenient `N` |
| 9 | `us date` | Select Values | Meta-data tab: `return_date` to Date, format `MM/dd/yyyy`, Date format lenient `N`; Error handling hop (red) to `returns rejects` |
| 10 | `returns rejects` | Text File Output | `${PROJECT_HOME}/out/returns-rejects`, extension `csv`, header on, comma separator; error fields: `error_desc` (Error description fieldname), `error_field` (Error fields fieldname), `error_code` (Error codes fieldname) |
| 11 | `sort returns` | Sort Rows | `order_id` ascending (receives hops from both `iso date` and `us date`) |
| 12 | `join returns to orders` | Merge Join | First: `sort returns`; Second: `sort orders`; Join type: `INNER`; key `order_id` |
| 13 | `refund and week` | Calculator | `refund` = `A * B` (`qty_returned`, `unit_price`), Number precision 2; `iso_week` = ISO8601 Week of year of date A (`return_date`), Integer; `iso_year` = ISO8601 Year of date A (`return_date`), Integer |
| 14 | `totals` | Memory Group By | Group by `category`, `iso_year`, `iso_week`; `returns` = Number of values (N) of `return_id`; `units` = Sum of `qty_returned`; `refund_total` = Sum of `refund` |
| 15 | `refunds table` | Table Output | Metadata connection `kr_sqlite` (SQLite, `${PROJECT_HOME}/out/kettle_ridge.db`); target table `refunds_by_category_week`; Truncate table checked (`Y`); Specify database fields: `category`, `iso_year`, `iso_week`, `returns`, `units`, `refund_total`; create table using the SQL button |

## Workflow: `weekly-refunds.hwf`

1. `Start` (repeat disabled) -> `Pipeline` (`${PROJECT_HOME}/refunds-by-category-week.hpl`)
2. Green success hop: `Pipeline` -> `Success`
3. Orange failure hop: `Pipeline` -> `Abort`

Run twice and verify `COUNT(*)` stays 11 and `SUM(refund_total)` stays `3945.00` (Truncate table prevents double loading).
