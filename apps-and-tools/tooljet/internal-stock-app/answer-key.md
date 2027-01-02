# Check your result

These are the values the film shows with the data in `data/`.

## After the upload

- The table `inventory` has 16 records.

## When the app is built

- Low stock: 4. The four products are Ridge Stove Mini (8, reorder point 15), Basecamp Tent 2P (5, 6), Daypack 28L (7, 10) and Sleeping Pad Lite (4, 8).
- Chart totals of `on_hand` by category:

| Category | Total |
|---|---|
| Cookware | 107 |
| Stoves | 8 |
| Fuel | 120 |
| Apparel | 30 |
| Shelter | 24 |
| Lighting | 44 |
| Hiking | 22 |
| Packs | 47 |
| Sleep | 15 |
| Water | 26 |

## After logging 12 Sleeping Pad Lite

- The message "Restock saved" appears.
- `on_hand` for Sleeping Pad Lite is 16 and no longer red.
- Low stock is 3.
- The Sleep total is 27.
- The Database page shows the 16 as well.
