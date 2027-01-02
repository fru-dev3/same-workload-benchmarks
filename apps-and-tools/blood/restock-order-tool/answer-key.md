# What each step should show (Blood 0.0.30)

| Step | Result |
|---|---|
| New project, `blood run` | `hello from restock` |
| New project, `blood test` | 1 test passes |
| Step 1 | 1 test passes |
| Step 2 | The second test fails; the smallest number that breaks the rule is 1 |
| Step 3 | 2 tests pass |
| Step 4a | `integer_overflow`, with the line in `main.blood` |
| Step 4b | 3 tests pass |
| Step 5a, `blood check` | `unhandled_failure` |
| Step 5b | 4 tests pass |
| Step 6a | Camp Stove 1, Sleeping Pad 3, Rain Shell 3, Trek Poles 1, `Boxes to order: 8` |
| Step 6b | `service_wiring` |
| Step 6a with the line `Mug,x,3` in `stock.csv` | `blood failure: std.Malformed` |
| Step 7 with the same line | `stock.csv has a line I can't read` |
