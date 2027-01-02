# kettle-ridge-api
Python 3.11. Run the tests with: python3 -m pytest -q
Fix bugs test first: add a failing test, then the fix.
Shippable stock is on_hand only. on_hold never ships; in_transit ships after transit_eta + RECEIVING_DAYS + INSPECTION_DAYS.
Never push or merge; the human merges.
