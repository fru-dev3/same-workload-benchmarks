from datetime import date

import inventory
from orders import open_orders, order_page, units_ahead


def test_queue_counts_only_earlier_orders_for_same_sku_and_warehouse():
    q = [{"order_id": "a", "sku": "EMBER-2", "warehouse": "DC-West", "qty": 2, "placed": "2026-12-01T10:00"},
         {"order_id": "b", "sku": "LAKE-3", "warehouse": "DC-West", "qty": 1, "placed": "2026-12-01T11:00"},
         {"order_id": "c", "sku": "EMBER-2", "warehouse": "DC-West", "qty": 1, "placed": "2026-12-02T09:00"}]
    assert units_ahead(q[2], q) == 2


def test_in_stock_order_page():
    page = order_page("W-49620", today=date(2026, 12, 8))
    assert page["promise"] == "Ships tomorrow"


def test_data_files_load():
    assert inventory.stock_for("EMBER-2", "DC-East").on_hand == 1240
    assert len(open_orders()) > 100
