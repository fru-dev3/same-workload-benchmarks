# kettle-ridge-api

The order API behind the Kettle Ridge app (iPhone, Android, web): stock, order status and the
"ships by" date on the order page. Fictional demo repo (Kettle Ridge Co., Flagstaff, Arizona).

- `inventory.py` reads stock per SKU and warehouse from `data/stock.json`.
- `orders.py` builds the order page: it counts the units queued ahead of an order and asks
  `eta.py` for the ship date.
- `eta.py` decides the date and the words ("Ships tomorrow", "Ships by Dec 19").
- Run the tests: `python3 -m pytest -q`
- Issues: `.github/issues.json` and `issues/`. Open PRs: `.github/pulls.json`. Last CI run:
  `ci/last-run.log`. Release 3.8 is due Friday December 11
  (`docs/release-checklist.md`).

Team: Ana Duarte (lead), Chidi Obi (backend), Dee Walsh (QA).
