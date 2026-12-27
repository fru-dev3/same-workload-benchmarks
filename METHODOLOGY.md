# Methodology and rules for every test

**Same workload. Same rules. Real results.** Each folder in this repo is one test. Every test follows these rules.

## The rules

1. **Same job for everyone.** Every tool answers the same questions on the same input. The answers are checked against each other, and a test only counts if they match.
2. **Idiomatic code.** Each tool is written the way its own docs recommend. We do not tune one tool and leave the others on defaults. If you know a better idiomatic way, open an issue or a pull request and we will rerun.
3. **Cold and warm.** "Cold" is the first run in a fresh process (or right after a cloud warehouse wakes up). "Warm" is the second run in the same process or session. Both are reported.
4. **At least 5 repetitions.** We report the median and the spread (min to max). Order of the tools rotates each repetition.
5. **Everything is published.** Code, raw run logs, the summary script and the charts. Anyone can rerun and check.
6. **Exact setup is stated.** Machine or warehouse, region, versions, data sizes, prices used and date.
7. **Measured facts only.** We say "on this job, at this size, on this machine, X took N seconds". We do not say a tool is "slow" or "bad" in general.
8. **No preview features** in cloud tests, and vendor benchmark terms are followed.
9. **No secrets in the repo.** Keys, account ids and connection files stay out.

## Limits that apply to all tests

- One machine or one warehouse size is one data point. Your hardware, data and settings can change the result.
- Free or trial accounts can differ from paid ones (edition, region, price per credit).
- Versions move fast. Each test pins the exact versions it used.

## Disclaimer

These are independent tests. They are not sponsored, reviewed or endorsed by any vendor named here. Product names belong to their owners. Results are provided as is, under the MIT license, with no warranty.

### TPC note

Tests marked "TPC-H-derived" use data or queries derived from the TPC-H benchmark. They are **not** TPC-H benchmark results and are not comparable to published TPC-H results. TPC-H is a trademark of the Transaction Processing Performance Council (TPC).
