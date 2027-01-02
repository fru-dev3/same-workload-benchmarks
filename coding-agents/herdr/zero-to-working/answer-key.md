# Answer key

## Starting code

`python3 -m pytest -q`: 6 passed, 1 failed (`test_backorder_waits_for_container_and_skips_quality_hold`: it expects Dec 19 and gets Dec 9).

## Where the film ended

7 passed. The clock stopped at 10:31.6.

The function in `eta.py` as the film's last screen shows it (copied from the screen, not saved from the recording machine):

```python
def ship_date(units_needed: int, stock, today: date) -> date | None:
    if units_needed <= stock.on_hand:
        return today + timedelta(days=1)
    if stock.in_transit and stock.transit_eta and stock.transit_eta >= today and units_needed <= stock.on_hand + stock.in_transit:
        return stock.transit_eta + timedelta(days=RECEIVING_DAYS + INSPECTION_DAYS)
    return None
```

- Stock on quality hold never counts.
- Stock in transit counts only after it arrives, plus 2 days receiving and 4 days inspection: Dec 19.
- A container that is already overdue gives no date, not a date in the past. The second agent found this one.

The line for support:

> Your Ember 2 is reserved and will ship by Dec 19. The next container arrives Dec 13 and clears our receiving and inspection process by then; we'll send a shipping confirmation that day.

Your run will not be word for word the same.
