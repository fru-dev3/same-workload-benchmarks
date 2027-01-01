# Claude Code vs Codex vs OpenCode on the Same Local Gateway

Part of [frudevplus](../../../README.md). Get just this project:

```bash
git clone --depth 1 https://github.com/fru-dev3/frudevplus.git
cd frudevplus/coding-agents/comparisons/claude-code-codex-opencode-same-gateway
```

Companion code, unit tests, client configs, prompt, and measured results for the tutorial "Claude Code vs Codex vs OpenCode: Same Gateway".

All three coding agents are pointed at the same local Ollama server (`http://localhost:11434`) running the same open-weights model (`qwen3.5-9b-64k`), each using its own API protocol (`/v1/messages`, `/v1/responses`, `/v1/chat/completions`), and given the same two-bug Python fix.

## What is in this folder

- `sla_calc.py`: Baseline Kettle Ridge shipping SLA and freight calculator with two planted bugs (made-up data).
- `tests/test_sla_calc.py`: Four `unittest` checks (2 pass, 2 fail at baseline).
- `configs/claude-env.sh`: Environment variables pointing Claude Code at local Ollama.
- `configs/codex-config.toml`: Codex provider config pointing at `http://localhost:11434/v1`.
- `configs/opencode.json`: OpenCode JSON config pointing at `http://localhost:11434/v1` with `includeUsage: true`.
- `prompts/task-prompt.txt`: Verbatim prompt sent to all three tools.
- `answer-key.md`: Rubric and measured token, call, and diff results.

## Quick start

Verify the baseline failures (2 passing, 2 failing):

```bash
python3 -m unittest discover -s tests -v
```

Reset between agent runs with `git checkout -- sla_calc.py`, load one of the configs in `configs/`, and send `prompts/task-prompt.txt`.
