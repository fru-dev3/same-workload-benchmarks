# Claude Code vs Codex vs OpenCode on the Same Local Gateway

Part of [frudevplus](../../../README.md). Get just this project:

```bash
git clone --depth 1 https://github.com/fru-dev3/frudevplus.git
cd frudevplus/coding-agents/comparisons/claude-code-codex-opencode-same-gateway
```

Companion files for the tutorial "Claude Code vs Codex vs OpenCode: Same Local Model, Same Bug".

All three coding agents use one local Ollama server (`http://localhost:11434`) and one open-weights model (`qwen3.5-9b-64k`), each over its own API (`/v1/messages`, `/v1/responses`, `/v1/chat/completions`), and get the same two-bug Python fix. All data is made up (Kettle Ridge is an invented company).

## What is in this folder

| File | What it is |
|---|---|
| `sla_calc.py` | The shipping rules with two planted bugs, as in the film |
| `tests/test_sla_calc.py` | The film's four `unittest` checks: 2 pass and 2 fail before the fix |
| `prompts/task-prompt.txt` | The prompt typed into all three tools |
| `results/` | The change each tool made in the run shown in the film |
| `answer-key.md` | What a correct fix does, and the measured calls, tokens and diff sizes |
| `configs/` | Example settings that point each tool at a local Ollama server. They are not copies of the recording machine's own environment files |

## Versions in the film

Claude Code 2.1.353, Codex 0.166.0, OpenCode 2.7.0, Qwen3.5 9B with a 64k context window on Ollama.

## Steps, in film order

### 1. The model

`qwen3.5-9b-64k` is our own name for Qwen3.5 9B with a 64k context window. The commands that created it were not saved. One way to make it (not from the recording):

```bash
printf 'FROM qwen3.5:9b\nPARAMETER num_ctx 65536\n' > Modelfile
ollama create qwen3.5-9b-64k -f Modelfile
```

### 2. One copy of the project per tool

Each tool gets its own copy, as a git repository with one commit, so nothing from another run is in it. Run this in this folder:

```bash
for t in claude codex opencode; do
  mkdir -p runs/$t
  cp -R sla_calc.py tests runs/$t/
  (cd runs/$t && git init -q && git add sla_calc.py tests && git commit -qm "shipping rules")
done
```

### 3. Claude Code

```bash
cd runs/claude
source ../../configs/claude-env.sh
claude --permission-mode acceptEdits --allowedTools "Read,Edit,Write,Glob,Grep,Bash"
```

In the film: `/help`, the commands tab, `/model` (the local model is already selected) and `/status` (server `localhost:11434`).

### 4. Codex

```bash
cd runs/codex
export CODEX_HOME=$(mktemp -d)
cp ../../configs/codex-config.toml "$CODEX_HOME/config.toml"
export OPENAI_API_KEY="ollama-demo-dummy"
codex --no-daemon -a never -s workspace-write
```

A separate `CODEX_HOME` leaves your own Codex settings alone. In the film: `?` for shortcuts, `/` for commands, `/status`, and the session is named by hand.

### 5. OpenCode

```bash
cd runs/opencode
cp ../../configs/opencode.json .
opencode --standalone --auto
```

In the film: `/` for commands, the model list, and status.

### 6. The same job for each

Before the agent starts, run the tests yourself. Two fail:

```bash
python3 -m unittest discover -s tests -v
```

Give each tool the prompt in `prompts/task-prompt.txt`. When it finishes, look at what changed and run the tests again:

```bash
git diff
python3 -m unittest discover -s tests -v
```

### 7. Compare

See `answer-key.md` and `results/`. Model calls and tokens in the film were counted from the model server's log. Wall-clock times are not compared.

## Notes on the film

- One clean run per tool. Your numbers will differ.
- The first Codex run hit our time limit with nothing changed, because of our setup. The Codex run shown is a later, clean run.

## Not tested

For this folder we ran the tests: 2 fail on the starting code, and all 4 pass after applying each file in `results/`. The three agents were not run again from these steps, and the example settings in `configs/` and the model command above were not tried. Windows and Linux were not tried.
