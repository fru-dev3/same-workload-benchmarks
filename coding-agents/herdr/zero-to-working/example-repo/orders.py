"""Order page data for the Kettle Ridge app: what we promise the customer."""
import json
from datetime import date
from pathlib import Path

import eta
import inventory

TODAY = date(2026, 12, 8)  # demo clock: Tuesday Dec 8, 2026, 9:00 am Arizona time
OPEN_ORDERS = Path(__file__).parent / "data" / "open_orders.json"


def open_orders(path: Path = OPEN_ORDERS) -> list[dict]:
    return json.loads(Path(path).read_text())


def units_ahead(order: dict, queue: list[dict]) -> int:
    """Units on open orders for the same SKU and warehouse placed before this one."""
    return sum(o["qty"] for o in queue
               if o["sku"] == order["sku"] and o["warehouse"] == order["warehouse"] and o["placed"] < order["placed"])


def order_page(order_id: str, queue: list[dict] | None = None, stock: dict | None = None, today: date = TODAY) -> dict:
    queue = open_orders() if queue is None else queue
    stock = inventory.load() if stock is None else stock
    order = next(o for o in queue if o["order_id"] == order_id)
    s = stock[(order["sku"], order["warehouse"])]
    needed = units_ahead(order, queue) + order["qty"]
    when = eta.ship_date(needed, s, today)
    return {"order_id": order_id, "sku": order["sku"], "ship_date": when.isoformat() if when else None,
            "promise": eta.promise_text(when, today)}
