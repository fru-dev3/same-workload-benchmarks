# Answer key

All data is made up. These are the results with the full data set of 20,000,000 order lines. The seeds are fixed, so you should get the same rows. With a smaller set the numbers are different.

| Check | Result |
|---|---|
| `orders.count()` | 20,000,000 |
| Order files | 35, January 2024 to November 2026 |
| Order lines after returns are dropped (`sales.count()`) | 18,798,348 |
| Revenue by channel | web 3,116,587,387; store 2,258,843,804 |

## Revenue by region and category, top 5

| Region | Category | Revenue | Order lines |
|---|---|---|---|
| Pacific Northwest | Tents | 525,369,549 | 884,557 |
| Mountain West | Tents | 454,435,992 | 764,566 |
| Northeast | Tents | 407,389,573 | 684,979 |
| Southeast | Tents | 359,304,445 | 605,287 |
| Midwest | Tents | 335,815,189 | 565,562 |

## Top 5 products, Pacific Northwest

| Product | Category | Revenue |
|---|---|---|
| Basecamp 6P Tent | Tents | 145,575,405 |
| Ridgeline 4P Tent | Tents | 125,714,837 |
| Ridgeline 2P Tent | Tents | 119,975,316 |
| Kettle Dome 3P | Tents | 71,739,616 |
| Ember 0F Bag | Sleeping Bags | 54,632,428 |

## Times in the video

One run on a virtual machine with 4 cores. Yours will differ.

| Query | Time |
|---|---|
| Revenue by channel, no cache | 5.32 s |
| The same, first time from the cache | 2.2 s |
| The same, second time from the cache | 0.78 s |
