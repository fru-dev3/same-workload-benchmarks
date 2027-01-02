# Answer key

Run `python3 make_orders.py`. The data uses a fixed random seed, so you get the same orders as the film.

| File | Orders | Late | Total 500 or more |
|---|---|---|---|
| `orders-2026-12-01.csv` | 40 | 11 | 5 |
| `orders-2026-12-02.csv` | 40 | 6 | 12 |
| `orders-2026-12-03.csv` | 40 | 9 | 13 |
| All three | 120 | 26 | 30 |

After one run of the flow:

- `out/late` holds three JSON files with 26 rows in total, each with `order_id`, `store`, `customer` and `total` only.
- `out/big` holds three JSON files with 30 rows in total. The smallest total is 537.00.
- On the canvas: GetFile Out 3, QueryRecord In 3 and Out 6, each PutFile In 3.
