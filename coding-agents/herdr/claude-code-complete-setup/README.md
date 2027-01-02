# Herdr + Claude Code: complete setup

Part of [frudevplus](../../../README.md). Get just this project:

```bash
git clone --filter=blob:none --sparse https://github.com/fru-dev3/frudevplus.git
cd frudevplus
git sparse-checkout set coding-agents/herdr/claude-code-complete-setup
cd coding-agents/herdr/claude-code-complete-setup
```

Companion files for the tutorial "Herdr + Claude Code: Complete Setup". Claude Code runs inside Herdr, a task gets its own git worktree, and a second Claude reviews a fix whose tests were already green. Kettle Ridge is a made-up company; all data is made up.

## What is in this folder

| File | What it is |
|---|---|
| `example-repo/` | The starting code: Kettle Ridge's small order API with the bug in issue #212 |
| `example-repo/AGENTS.md` | The project rules Claude Code reads |
| `example-repo/.claude/settings.json` | The allow rule for the tests |
| `configs/programs.json` | The "Claude (plan)" tile, for `~/.config/herdr-app/programs.json` |
| `prompts/` | The three prompts typed in the film |
| `answer-key.md` | What you should get |

## What you need

A Mac with Apple silicon (filmed on a 16 GB Mac), git, Python 3.11 or newer with pytest, Herdr installed and opened once, and a Claude plan that includes Claude Code, or a Claude Console API key. The free Claude plan does not include Claude Code.

Filmed with Claude Code 2.1.337, Herdr app 0.1.20, herdr-core 0.1.23 and Claude Sonnet 5.5. Newer versions may look a little different.

## Steps, in film order

### 1. Install and sign in

```bash
git --version
curl -fsSL https://claude.ai/install.sh | bash
claude --version
claude auth status
```

The first time you run `claude`, sign in with your Claude account in the browser. `claude auth status` tells you whether you are on a subscription or an API key, and that decides your bill. If an old API key is exported in your shell, answer no when Claude Code asks to use it, then:

```bash
unset ANTHROPIC_API_KEY
```

Also remove it from your shell file.

### 2. Open the example repo

Copy it out of this folder and make it a git repository:

```bash
cp -R example-repo ~/kettle-ridge-api
cd ~/kettle-ridge-api
git init -b main && git add -A && git commit -m "kettle-ridge-api"
claude
```

Trust the folder, then try `/memory` (AGENTS.md is loaded) and `/status`.

### 3. Move into Herdr

Open a space on the same folder, click the plus in the tab bar and pick Claude Code. Then give it the two prompts in `prompts/01-herdr-manual.txt` and `prompts/02-helpers.txt`.

### 4. Named tabs and your own tile

```bash
herdr-app do tab.new --name "Bug Fixer" --argv '["claude","--permission-mode","acceptEdits"]'
```

Then ask Claude to add a "Claude (plan)" tile to `~/.config/herdr-app/programs.json`. The result is in `configs/programs.json`. If you already have that file, add the entry to it instead of replacing it.

### 5. Permissions

Shift+Tab cycles the modes: plan, auto, manual, accept edits. The allow rule in `.claude/settings.json` lets the tests run without a prompt; commit it and your team gets it. The film's pick for this job is accept edits, inside a worktree, plus that rule.

### 6. One worktree per task

In Herdr, use New worktree on the space. Claude's own way, for one quick job:

```bash
claude -w quick-fix
```

Git will not check out one branch twice. Give the worktree a new branch with `-b`:

```bash
git worktree add -b second ~/.herdr/worktrees/kettle-ridge-api/second main
git worktree list
```

### 7. The real job

In the film, a first try at issue #212 was already committed on the branch `chidi/212-first-try`. That commit is not in this folder. To follow along, make the branch yourself as a Herdr worktree, have Claude write a quick fix for `issues/212.md`, check that the tests pass, and commit it.

Then open a tab called Lead in that worktree, in accept edits, and give it `prompts/03-lead.txt`. The lead starts the reviewer with a command like this one from the film (the commit id will be yours):

```bash
hc run --bg --name review --cwd ~/.herdr/worktrees/kettle-ridge-api/chidi-212-first-try claude --permission-mode plan "You are a code reviewer. Read-only; do not edit files or start agents. Read issues/212.md, AGENTS.md, then review HEAD commit 26b8af1 (eta.py) against the issue: does it implement every Expected rule? Also check inventory.py/orders.py callers and tests/test_eta.py for gaps and edge cases. Report concrete findings (file:line, failing scenario) with: hc send $HC_TERMINAL_ID \"your findings\" when done or stuck."
hc ls
hc wait review
hc read --lines 80 review
```

A follow-up goes with `hc send`. Run `hc ls` first: a name can still point at a terminal that has finished.

```bash
hc send review "also check the tests cover stock on hold"
```

### 8. Close, restart, resume

Quit the Herdr window and open it again: the sessions are still there, because they live in Herdr's core. After a restart of the Mac, panes come back with a shell, and you resume each conversation in its folder (from Herdr's docs, not filmed):

```bash
claude -c
```

### 9. Merge and clean up

Commit the fix in the worktree. Then, in the main checkout:

```bash
git merge --no-edit chidi/212-first-try
python3 -m pytest -q
git worktree remove ~/.herdr/worktrees/kettle-ridge-api/chidi-212-first-try && git branch -d chidi/212-first-try
git worktree list
```

## Links

- Herdr: https://herdr.dev
- Claude Code permission modes: https://code.claude.com/docs/en/permission-modes
- Claude Code CLI reference: https://code.claude.com/docs/en/cli-reference

## Not tested

For this folder we ran the tests on the starting code with Python 3.11 (6 pass, 1 fails). Claude Code, Herdr and the worktree steps were not run again. `AGENTS.md`, the two JSON files and the reviewer command are as given in the film's description.
