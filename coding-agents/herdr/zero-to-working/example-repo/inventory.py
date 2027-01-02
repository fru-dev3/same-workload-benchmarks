"""Stock per SKU and warehouse, from data/stock.json (a nightly export of the warehouse system)."""
import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path

DATA = Path(__file__).parent / "data" / "stock.json"


@dataclass
class Stock:
    sku: str
    warehouse: str
    on_hand: int              # released stock on the shelf
    on_hold: int = 0          # quality hold: not shippable until Quality releases the lot
    in_transit: int = 0       # on a container to this warehouse, not received yet
    transit_eta: date | None = None  # when the in-transit units are due at the warehouse


def load(path: Path = DATA) -> dict[tuple[str, str], Stock]:
    rows = json.loads(Path(path).read_text())
    out = {}
    for r in rows:
        eta = date.fromisoformat(r["transit_eta"]) if r.get("transit_eta") else None
        out[(r["sku"], r["warehouse"])] = Stock(r["sku"], r["warehouse"], r["on_hand"], r.get("on_hold", 0),
                                                r.get("in_transit", 0), eta)
    return out


def stock_for(sku: str, warehouse: str, path: Path = DATA) -> Stock:
    return load(path)[(sku, warehouse)]
