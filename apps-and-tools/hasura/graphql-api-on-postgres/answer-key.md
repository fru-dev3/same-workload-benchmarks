# Answer key

All data is made up.

| Check | What you should see |
|---|---|
| Suppliers | 1 Pine Hollow Outfitters (Bend, added by form), 2 Granite Peak Supply, 3 Lakeshore Textiles |
| Products | 12 rows |
| `LowStock` before the restock | 6 products: KR-103 and KR-303 (stock 0), KR-202 (2), KR-301 (3), KR-102 (4), KR-501 (9) |
| `Restock` | 1 row, `stock` 40, `needs_restock` false |
| `RestockCount` after it | 5 |
| `SupplierCounts` | Pine Hollow 5, Granite Peak 4, Lakeshore 3 |
| Role `public`, asking for `reorder_level` | error: field `reorder_level` not found |
| Role `public`, `InStock` | 11 products. Camp Pillow is missing because its stock is 0 |
| `GET http://localhost:8080/api/rest/in-stock` with no headers | the same 11 products as JSON |
