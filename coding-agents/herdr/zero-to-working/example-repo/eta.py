"""When can an order ship? This is the date the app shows on the order page."""
from datetime import date, timedelta

RECEIVING_DAYS = 2   # unload a container and put it away at the warehouse
INSPECTION_DAYS = 4  # incoming quality inspection before stock is released


def ship_date(units_needed: int, stock, today: date) -> date | None:
    """First day an order can ship, or None when we cannot promise a date.

    units_needed is this order plus every open order ahead of it in the queue.
    """
    available = stock.on_hand + stock.on_hold + stock.in_transit
    if units_needed <= available:
        return today + timedelta(days=1)
    return None


def promise_text(when: date | None, today: date) -> str:
    """The words on the order page."""
    if when is None:
        return "Backordered: we will email you a date"
    if when == today + timedelta(days=1):
        return "Ships tomorrow"
    return f"Ships by {when:%b} {when.day}"
