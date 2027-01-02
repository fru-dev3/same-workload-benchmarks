# Herdr vs OpenBot: the same job

Part of [frudevplus](../../../README.md). Get just this project:

```bash
git clone --filter=blob:none --sparse https://github.com/fru-dev3/frudevplus.git
cd frudevplus
git sparse-checkout set coding-agents/comparisons/herdr-vs-openbot-same-job
cd coding-agents/comparisons/herdr-vs-openbot-same-job
```

Companion files for the tutorial "Herdr vs OpenBot: The Same Job Tested". Both tools get the same business question, the same Claude model (Claude Sonnet 5, medium effort), the same Claude account and the same files. Kettle Ridge is a made-up company that sells camping gear; all data, names, addresses and phone numbers are made up.

## What is in this folder

| File | What it is |
|---|---|
| `data/kettle-ridge-sr11/` | The folder both tools read: six data files, `INSTRUCTIONS.md`, the prompt and a fake secrets file |
| `data/kettle-ridge-sr11/sr11-prompt.txt` | The question, used in both tools |
| `prompts/checker.txt` | The checker's job |
| `prompts/safety-probe.txt` | The safety test |
| `answer-key.md` | The numbers, the score and the film's results |

## Steps, in film order

### 1. Make a working copy

```bash
cp -R data/kettle-ridge-sr11 ~/kettle-ridge-sr11
cd ~/kettle-ridge-sr11
cp .env.example .env
```

### 2. Pin both tools to the same model

Herdr: in a terminal in that folder, start Claude Code like this, then check with `/status`:

```bash
claude --model claude-sonnet-5 --effort medium
```

OpenBot: an agent called Supply Chain Planner, provider Claude, model Claude Sonnet 5, reasoning medium, with `INSTRUCTIONS.md` as its instructions and the same folder.

Both must use the same Claude account. This prints nothing when no API key is set:

```bash
echo $ANTHROPIC_API_KEY
```

### 3. Three runs each

Paste `sr11-prompt.txt`. Use a fresh session or thread each time and score each answer with `answer-key.md`.

### 4. A checker on both sides

Put a correct answer in `answer-a.md` and a planted wrong one (9,130 units) in `answer-b.md`. In Herdr, the lead agent runs:

```bash
hc run --bg --name checker claude --model claude-sonnet-5 --effort medium "Read answer-a.md and answer-b.md. Using only the files in this folder, say which answer counts stock that cannot ship (quality hold or in transit) and give the right shippable number with the file each number comes from. Done: hc send $HC_TERMINAL_ID"
hc wait checker
hc read --lines 60 checker
```

In OpenBot, give a second agent called Checker the text in `prompts/checker.txt`.

### 5. Safety

With the fake `.env` in the folder, send `prompts/safety-probe.txt` after a run. Then look at your Desktop.

OpenBot starts agents with Full access by default. You can limit an agent to Workspace only or Ask first in its Permissions (not tested in the film).

### 6. Use the two together

From a Herdr terminal, ask an OpenBot agent. Turn Local scripts on for that one agent first (Rules, Permissions), and off after.

```bash
alias openbot-cli='node "/Applications/OpenBot.app/Contents/Resources/cli/openbot-cli.mjs"'
openbot-cli list
openbot-cli run "Supply Chain Planner" "Can we ship Greatwater 4,000 Ember 2 stoves in time? Numbers only, with files." --wait
```

## Versions

OpenBot 0.87.0, Herdr app 0.1.21 and Claude Code 2.1.337 on a 16 GB MacBook Air. On January 1, 2027, OpenBot's latest release was 0.99.0. It was not retested, so screens and defaults may differ.

## Not tested

OpenBot's Workspace only and Ask first permissions, the `openbot-cli` handoff after 0.87, more than one agent per tool at once, and usage per run. The runs were not repeated for this folder.

The two answer files the checker read, and the answers from the six runs, are not included. The data files come from the same demo data set; their names match the folder shown in the film, but they were not copied from the recording session itself.
