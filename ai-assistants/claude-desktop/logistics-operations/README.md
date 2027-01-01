# Claude Desktop for Operations and Logistics (Made-Up Data)

Part of [frudevplus](../../../README.md). Get just this project:

```bash
git clone --depth 1 https://github.com/fru-dev3/frudevplus.git
cd frudevplus/ai-assistants/claude-desktop/logistics-operations
```

Companion demo files, prompts, and answer key for the tutorial "Claude Desktop for Logistics: A Late Container, a 3PL Scorecard, Dock Capacity and a Runbook".

All data is made up for Kettle Ridge Co., a fictional outdoor gear company. Crossdock Freight and container KR-4471 are invented.

## What is in this folder

- `data/`: 12 plain CSV and Markdown files covering 3PL loads and claims, TSA/SLA excerpts, a renewal proposal, DC-West crew roster and inbound schedule, labor standards, Ember 2 stock, customer commitments, container notice KR-4471, late-container notes, and promise rules.
- `prompts/`: Exact prompts used for the setup checks (`S1`, `S3`), the no-plugin baseline (`B0`), and the four Operations plugin jobs (`J1` vendor review, `J2` capacity plan, `J3a` risk assessment, `J3b` status report, `J4` runbook).
- `answer-key.md`: The 6 planted traps (`T1` to `T6`), expected numbers, and measured results.

## How to run

1. Open Claude Desktop, install the verified Operations plugin (`anthropics/knowledge-work-plugins`), and start a folder chat pointed at `data/`.
2. Run `prompts/B0.txt` in a folder chat with no plugin for the baseline, then run `prompts/J1.txt` through `prompts/J4.txt` with the Operations plugin skills.
3. Check the outputs against `answer-key.md`. No external connectors are required; everything runs on local files only.
