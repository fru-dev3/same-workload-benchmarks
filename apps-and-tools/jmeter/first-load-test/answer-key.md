# Answer key

## Checks with 1 user

| Check | What you should see |
|---|---|
| `GET /products/EMBER-2` | 200, `{"id":"EMBER-2","name":"Ember 2 Stove","price":129.00,"in_stock":true}` |
| CSV with Ignore first line `False` | Row one requests `/products/product_id`: 404, `{"error":"no such product"}` |
| CSV with Ignore first line `True` | Six 200s, one for each product |
| `POST /orders` with the JSON header | 201, order ids start at `W-60001` and count up |
| `GET /orders/${order_id}` | 200, the same order |
| Assertion with the extra `x` | Status 200, sample marked as an error |

## Load runs measured in the film

Total row of the HTML report, 60 seconds each. Your numbers will differ with your machine.

| | 10 users | 50 users |
|---|---|---|
| Samples | 3,996 | 8,928 |
| Errors | 0 | 0 |
| Average (ms) | 27.03 | 201.91 |
| 90th percentile (ms) | 28 | 229 |
| 95th percentile (ms) | 29 | 232 |
| 99th percentile (ms) | 37 | 237 |
| Requests per second | 66.90 | 149.13 |

Five times the users gave about 2.2 times the throughput. APDEX shows 1.00 on both because its default limit is 500 ms, so read the percentiles too.
