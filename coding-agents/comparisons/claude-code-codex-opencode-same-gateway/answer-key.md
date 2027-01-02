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

## Measured Results: the run shown in the film (single run each, Qwen3.5 9B 64k on local Ollama)

| Metric | Claude Code 2.1.353 | Codex 0.166.0 | OpenCode 2.7.0 |
|---|---|---|---|
| API endpoint | `/v1/messages` | `/v1/responses` | `/v1/chat/completions` |
| Tests passing after fix | 4 of 4 | 4 of 4 | 4 of 4 |
| Test files edited | none | none | none |
| Model calls (server log) | 6 | 6 | 9 |
| Input tokens, cached included (server log) | 94,938 | 40,286 | 93,561 |
| Output tokens (server log) | 999 | 1,557 | 1,502 |
| Total tokens | 95,937 | 41,843 | 95,063 |
| Lines added / removed | 5 / 2 | 3 / 3 | 3 / 2 |

Notes:
- Single run per tool; results can vary from run to run.
- Wall-clock times are omitted: the runs did not have the same server load or cache.

### Input Tokens Per Request (Server Log)

- **Claude Code:** `14,620`, `15,055`, `15,590`, `16,063`, `16,697`, `16,913`
- **Codex:** `5,558`, `5,811`, `6,000`, `6,890`, `7,874`, `8,153`
- **OpenCode:** `8,453`, `8,931`, `9,516`, `10,032`, `10,583`, `10,971`, `11,341`, `11,745`, `11,989`

## The three changes

The diffs from the run shown in the film are in `results/`: `claude-code.diff` (5 added, 2 removed), `codex.diff` (3 and 3), `opencode.diff` (3 and 2).
