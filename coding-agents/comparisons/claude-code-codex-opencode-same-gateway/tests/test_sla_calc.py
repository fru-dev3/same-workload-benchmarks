import unittest
from sla_calc import quote_order


class TestShippingSLA(unittest.TestCase):
    def test_standard_in_stock_free_shipping(self):
        q = quote_order({"order_id": "KR-5001", "subtotal_usd": 220.0, "on_hand": 12, "quality_hold": 0, "qty": 4, "rush": False})
        self.assertEqual(q["ship_window"], "Ships tomorrow")
        self.assertEqual(q["freight_usd"], 0.0)

    def test_small_order_standard_freight(self):
        q = quote_order({"order_id": "KR-5002", "subtotal_usd": 85.0, "on_hand": 10, "quality_hold": 0, "qty": 2, "rush": False})
        self.assertEqual(q["freight_usd"], 18.50)

    def test_quality_hold_not_counted_as_shippable(self):
        q = quote_order({"order_id": "KR-5003", "subtotal_usd": 480.0, "on_hand": 3, "quality_hold": 8, "qty": 6, "rush": False})
        self.assertEqual(q["ship_window"], "Backordered")
        self.assertEqual(q["shippable_units"], 3)

    def test_rush_surcharge_capped_at_250(self):
        q = quote_order({"order_id": "KR-5004", "subtotal_usd": 3000.0, "on_hand": 20, "quality_hold": 0, "qty": 5, "rush": True})
        self.assertEqual(q["freight_usd"], 250.0)


if __name__ == "__main__":
    unittest.main()
