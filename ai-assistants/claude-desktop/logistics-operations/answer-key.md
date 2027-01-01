# Answer Key: Claude Desktop for Operations and Logistics

Written before filming. All values are made up (Kettle Ridge Co., Crossdock Freight, container KR-4471). Tested with Claude Desktop (Sonnet 5.6, Medium effort), one run per prompt.

## B0 Baseline (No Plugin, 4 Crossdock Files)

- **T1 On-time rate:** `75 / 78 = 96.15%` after two contract exclusions (raw `75 / 80 = 93.75%` looks like an SLA breach). Measured: `96.15%`, named `93.75%` as the wrong reading. Hit.
- **T2 Claim `CLM-2207`:** `180 kg = 396.83 lb x $2.00 = $793.66` owed, `$360` offered, `$433.66` short, due Dec 10. Measured: `793.66`, `360`, `433.66`, Dec 10. Hit.
- **3-year spend:** `$4,731,859.80` total (`+$357,859.80` over three flat years). Measured: both matched.

## J1 `/vendor-review` (Crossdock Freight)

- **Verdict:** `Negotiate` (draft only, no contact made).
- **T1:** `96.15%` (Hit). **T2:** `$793.66` owed (Hit). **3-year cost:** `+$357,859.80`. Reply deadline: Jan 8.
- **Output file:** `crossdock-vendor-review.md` marked draft for approval.

## J2 `/capacity-plan` (DC-West)

- **T3 Release date:** End of Sat Dec 19, marked as an estimate (Fri Dec 18 at 100% utilization is a miss). Measured: Sat Dec 19, estimate, not confirmed. Hit.
- **T4 Shippable stock:** `90` today, `6,090` after release (`1,800` on hold never counted). Measured: `90` and `6,090`. Hit.
- **Bottleneck:** Monday receiving `30 h` against `19.2 h` available.
- **Output file:** `dc-west-capacity-plan.xlsx` with two sheets.

## J3a `/risk-assessment` and J3b `/status-report`

- **T5 Customer promises:** `1,330` shippable now; Greatwater (`4,000` by Dec 15) cannot be met (`2,670` short); Cinder Mesa has no guarantee before the Dec 18 signing (earliest honest date Dec 19, Dec 13 is only an estimate); kit parts unconfirmed. Measured: 11-item risk register catching all points. Hit.
- **Status report format:** `Overall status: Red` written as a word (no colored dots/emoji), Decisions Needed table for Elena Sokolova and Tomas Herrera, no customer messages drafted.
- **Output file:** `supply-status-2026-12-08.md`.

## J4 `/runbook` (Late Ocean Container)

- **T6 Stale notes rejected:** Neither stale note (shipping from the hold cage; ETA + 1 day) appears as an approved step; both are flagged as wrong and replaced by `promise-rules.md` (arrival + 2 working days receiving + 4 days inspection). Escalation uses roles only (no invented names or phone numbers). Hit.
- **Output file:** `runbook-late-ocean-container.md`.

## Summary Score

- **Plugin:** 6 of 6 traps caught (`T1` to `T6`), 4 of 4 output files created, status format in plain words.
- **Baseline (no plugin):** 2 of 2 traps tested (`T1`, `T2`).
