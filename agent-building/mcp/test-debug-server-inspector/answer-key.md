# Answer key

Checked with MCP Inspector 2.13.0. All data is made up.

## Connection

Name `kettle-ridge-inventory`, version `1.0.0`, transport STDIO, 4 tools, 2 resources, 2 prompts.

## Tools

| Call | Result |
|---|---|
| `list_low_stock`, buffer 0 | 4 items: `KR-LAMP-02` short by 22, `KR-STOVE-01` 14, `KR-FILTER-05` 10, `KR-TENT-04` 8 |
| `list_low_stock`, buffer 5 | 7 items; `KR-LAMP-02` is now short by 27 |
| `lookup_sku`, `KR-STOVE-01` | aisle A-03, 6 on hand, reorder point 20, unit cost 28.50 |
| `lookup_sku`, `KR-NOPE-99` | `isError: true`, `SKU not found: KR-NOPE-99` |

## Quotes

| Item and quantity | Subtotal | Discount | Net | Freight | Total |
|---|---|---|---|---|---|
| `KR-TENT-04`, 10 | 1,420.00 | 0 | 1,420.00 | 0 | 1,420.00 |
| `KR-STOVE-01`, 25, before the fix | 712.50 | 71.25 | 570.00 | 35.00 | 605.00 |
| `KR-STOVE-01`, 25, after the fix | 712.50 | 71.25 | 641.25 | 35.00 | 676.25 |
| `KR-STOVE-01`, 19, after the fix | 541.50 | 0 | 541.50 | 35.00 | 576.50 |
| `KR-STOVE-01`, 20, after the fix | 570.00 | 57.00 | 513.00 | 35.00 | 548.00 |

## The bug

`compute_quote` takes the discount off twice:

```python
net_subtotal = round(subtotal - discount - discount, 2)   # wrong
net_subtotal = round(subtotal - discount, 2)              # right
```

## Resources

- Warehouse Summary: 8 SKUs, 89 units on hand, 4 low-stock SKUs, inventory cost value 5,315.75.
- Policy: 10% off at 20 units or more; freight is 35.00 when the net is under 1,000.00, otherwise free.
