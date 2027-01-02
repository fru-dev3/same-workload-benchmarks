# Herdr: zero to working

Part of [frudevplus](../../../README.md). Get just this project:

```bash
git clone --filter=blob:none --sparse https://github.com/fru-dev3/frudevplus.git
cd frudevplus
git sparse-checkout set coding-agents/herdr/zero-to-working
cd coding-agents/herdr/zero-to-working
```

Companion files for the tutorial "Herdr: Zero to Working in About 10 Minutes (Mac)": from the download button to an AI agent fixing a bug, with a clock on screen. Kettle Ridge is a made-up company; every name, order and date in the demo is made up.

## What is in this folder

| File | What it is |
|---|---|
| `example-repo/` | The starting code: Kettle Ridge's small order API with the bug in issue #212 |
| `prompts/` | The two prompts pasted in the film |
| `answer-key.md` | Test results, the final function and the line for support |

## Before you start (not counted on the clock)

- An Apple silicon Mac.
- A coding agent that runs in a terminal, installed and signed in. The film uses Claude Code, which needs a paid plan (Claude Pro is $20 a month). Codex works too.
- git, and Python 3.11 or newer with pytest.

Check them:

```bash
claude --version
git --version
python3 -m pytest --version
```

On a new Mac, `git` first offers to install Apple's command line tools: say yes. If pytest is missing on Homebrew's Python, the film does this:

```bash
python3 -m pip install --user --break-system-packages pytest
```

A virtual environment is the cleaner way, and the one to use on Apple's own Python.

Copy the example out of this folder and make it a git repository:

```bash
cp -R example-repo ~/kettle-ridge-api
cd ~/kettle-ridge-api
git init -b main && git add -A && git commit -m "kettle-ridge-api"
```

## Steps, in film order

### 1. Download and install Herdr

On a Mac, go to https://herdr.dev, choose Download for Mac, open the disk image and drag Herdr to Applications. Eject the disk, then open Herdr from Applications, not from the disk image. macOS asks once if you want to open an app from the internet: click Open.

The other ways, from herdr.dev (not used in the film):

```bash
# Mac and Linux
curl -fsSL https://releases.herdr.dev/app/install.sh | sh
```

```powershell
# Windows
powershell -c "irm https://releases.herdr.dev/app/install.ps1 | iex"
```

### 2. First run

Four screens: agents keep running in `herdr-core` when you close the window; pick a look; add other machines over SSH (the film skips this); choose the side panels. Then open a space.

### 3. Settings

Under Privacy, usage data is on by default; one switch turns it off. Updates shows your version. The film shows Herdr 0.1.20 and herdr-core 0.1.23.

### 4. Your project and the red test

```bash
cd ~/kettle-ridge-api
ls
python3 -m pytest -q
```

Expected: 6 passed, 1 failed. Use `python3`, not `python`.

### 5. Start the agent

Click the plus in the tab bar, then Claude Code. Answer its first questions by hand (theme, trust this folder) and wait for the empty prompt box. A prompt pasted into one of those screens is lost.

### 6. Give the agent Herdr's manual

Paste `prompts/01-manual.txt`.

### 7. The job

Paste `prompts/02-job.txt`, word for word.

While it works: Cmd D splits the tab into a second shell in the same folder. Cmd Q quits Herdr and the agent keeps going; open Herdr again and it is where it was. Watch for permission prompts and answer them: in the film, about three minutes of the clock were lost waiting on three of them.

### 8. Check it yourself

```bash
python3 -m pytest -q
```

Expected: 7 passed.

## Keys, as filmed on Herdr 0.1.20

| Keys | What it does |
|---|---|
| Cmd T | New tab |
| Cmd D | Split right |
| Shift Cmd D | Split down |
| Cmd P | Go to anything |
| Shift Cmd P | All commands |
| Shift Cmd L | Layouts |
| Ctrl Option Shift Esc | Back to the main layout |

## Versions

Herdr 0.1.20, herdr-core 0.1.23 and Claude Code 2.1.156 on an Apple silicon Mac. Checked on December 23, 2026: the download is Herdr 0.1.21 with the same install steps.

## Not tested

The job was not run again on Herdr 0.1.21. Windows and Linux were not tested. For this folder we ran the tests on the starting code and with the final function, with Python 3.11. The example repo has the same files and the same failing test as the film; the film's git history is not included.
