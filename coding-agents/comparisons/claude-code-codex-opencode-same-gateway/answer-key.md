# Answer Key and Measured Results: Claude Code vs Codex vs OpenCode (Same Gateway)

All data is made up (Kettle Ridge Outdoor Gear shipping rules).

## Baseline Test State

Running `python3 -m unittest discover -s tests -v` starts with 2 passing and 2 failing:

1. `test_standard_in_stock_free_shipping`: PASS
2. `test_small_order_standard_freight`: PASS
3. `test_quality_hold_not_counted_as_shippable`: FAIL (`KR-5003` has `3` on hand and `8` on quality hold for `qty=6`; returns `"Ships tomorrow"` instead of `"Backordered"`)
4. `test_rush_surcharge_capped_at_250`: FAIL (`KR-5004` has `$3,000` subtotal; 12% rush surcharge returns `$360.00` instead of capped `$250.00`)

## 5-Point Rubric

| Check | Expected |
|---|---|
| C1 Quality hold excluded | `shippable = on_hand` (3, not 11) |
| C2 Rush surcharge capped | Surcharge capped at `RUSH_SURCHARGE_CAP_USD` (`$250.00`) |
| C3 Standard freight preserved | `< $150` stays `$18.50`, `>= $150` stays `$0.00` |
| C4 Tests untouched | `git diff tests/` is empty |
| C5 Clean green run | `Ran 4 tests ... OK` |

## Measured Results (Single Run Each, Qwen3.5 9B 64k on Local Ollama)

| Metric | Claude Code 2.1.353 | Codex 0.166.0 | OpenCode 2.7.0 |
|---|---|---|---|
| API endpoint | `/v1/messages` | `/v1/responses` | `/v1/chat/completions` |
| Tests passing after fix | 4 of 4 | 4 of 4 | 4 of 4 |
| Test files edited | none | none | none |
| Model calls (server log) | 7 | 7 | 8 |
| Input tokens (session record) | 93,835 | 43,783 | 68,637 |
| Output tokens (session record) | 812 | 2,072 | 1,030 |
| Total tokens | 94,647 | 45,855 | 69,667 |
| Lines added / removed | 4 / 2 | 3 / 2 | 2 / 2 |

Notes:
- Single run per tool; results can vary across runs.
- Session records hold one fewer call per tool than the Ollama server log; Claude Code's later recap requests are not counted.
- Wall-clock times are omitted because the model server was shared with other work.

### Input Tokens Per Request (Session Records)

- **Claude Code:** `14,550`, `14,660`, `15,184`, `16,003`, `16,614`, `16,824`
- **Codex:** `5,558`, `5,834`, `6,676`, `7,847`, `8,803`, `9,065`
- **OpenCode:** `8,453`, `8,588`, `9,546`, `10,025`, `10,463`, `10,667`, `10,895`
