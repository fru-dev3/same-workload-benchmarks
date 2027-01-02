# Answer key

Stock for the Ember 2 stove at DC-West: 90 on the shelf, 1,800 on quality hold (lot E2-2611), 6,000 on container KR-4471 due Dec 13. The demo date is Dec 8, 2026.

## Starting code

`python3 -m pytest -q`: 6 passed, 1 failed (`test_backorder_waits_for_container_and_skips_quality_hold`: it expects Dec 19 and gets Dec 9).

## A correct fix

| Order position in the queue | Promise |
|---|---|
| 1 to 90 | Ships tomorrow |
| 91 to 6,090 | Ships by Dec 19 (due Dec 13, plus 2 days receiving and 4 days inspection) |
| 6,091 and up | Backordered |

## What happened in the film

- Chidi's first try passed all 7 tests, but still counted the stock on hold when checking what the container covers, so orders 6,091 to 7,890 were promised a date for stoves that can never ship.
- The reviewer found it. The lead wrote a failing test for order 6,091, then fixed it: 8 passed.
- A second reviewer read the final diff and said ship.

Your run may find other things, or nothing, depending on the first try you start from.
