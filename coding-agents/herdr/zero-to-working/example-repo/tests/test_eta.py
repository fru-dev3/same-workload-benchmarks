from datetime import date

from eta import promise_text, ship_date
from inventory import Stock

TODAY = date(2026, 12, 8)
DC_WEST = Stock("EMBER-2", "DC-West", on_hand=90, on_hold=1800, in_transit=6000, transit_eta=date(2026, 12, 13))


def test_in_stock_ships_tomorrow():
    assert ship_date(1, DC_WEST, TODAY) == date(2026, 12, 9)


def test_nothing_coming_is_backordered():
    east = Stock("EMBER-2", "DC-East", on_hand=1240)
    assert ship_date(1300, east, TODAY) is None


def test_promise_text():
    assert promise_text(date(2026, 12, 9), TODAY) == "Ships tomorrow"
    assert promise_text(date(2026, 12, 19), TODAY) == "Ships by Dec 19"
    assert promise_text(None, TODAY).startswith("Backordered")


def test_backorder_waits_for_container_and_skips_quality_hold():
    """Issue #212: the app says "ships tomorrow" for a backordered Ember 2.

    90 units are on the shelf and already promised to earlier orders; this is unit 91.
    The 1,800 on quality hold (lot E2-2611) can never ship. The next stove comes off
    KR-4471, due Dec 13, after receiving and inspection: Dec 19.
    """
    assert ship_date(91, DC_WEST, TODAY) == date(2026, 12, 19)
