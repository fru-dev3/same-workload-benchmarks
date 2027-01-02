# Kettle Ridge policies (sales, supply chain, support)

## Customers
- Returns: 45 days from delivery, any reason, free return label.
- Warranty: lifetime warranty on Ember stoves; 3 years on tents, packs and sleep.
- Voice: plain, outdoorsy, no hype. Never promise what the files do not support.

## What counts as stock we can ship
- **Shippable** means released stock on the shelf: the `on_hand` column in
  supply-chain/inventory.csv. Nothing else.
- Units on a **quality hold** (`on_hold`) are not shippable until Quality releases the lot in
  quality/inspections.csv (disposition RELEASED).
- Units **in transit** (`in_transit`, supply-chain/shipments.csv) are not shippable until the
  container has arrived at the warehouse, been received (2 days) and passed incoming
  inspection (4 days).
- A delivery date to a customer is given only from shippable stock, or from a container whose
  arrival is confirmed. A container on hold at a port has no confirmed date.

## Allocation
- When an order cannot be filled in full, Sales and Supply Chain agree the split; the VP Sales
  (Elena Sokolova) signs off any split for an account over $250,000.
- Corporate gifting orders need a signed agreement before stock is allocated.

## Messages
- Bots and people draft customer messages; a named person sends them. Nothing goes to a
  customer without a person's yes.
