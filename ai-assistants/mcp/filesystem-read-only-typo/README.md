# MCP filesystem server: one missing hyphen in the read-only switch

The read-only switch is `--read-only`. This test starts the MCP filesystem server with the typo `--readonly`, before and after version 3.0.0, and then tries a second typo, `dry_run` instead of `dryRun`.

All files here are made-up demo data. Tested on Windows on 2027-01-02 with Claude Code 2.1.358, MCP Inspector 2.22.0 and `@modelcontextprotocol/server-filesystem` 2.6.0 and 3.0.0.

| File | What it is |
|---|---|
| `old.json` | Version 2.6.0, with the typo `--readonly` |
| `new.json` | Version 3.0.0, same typo |
| `good.json` | Version 3.0.0, spelled `--read-only` |
| `prices.txt` | The sample price file |
| `prompt.txt` | The one request used in Claude Code |
| `dry.sh` | The preview call with `dry_run=true` |
| `answer-key.md` | What each step showed |

## Run it

1. Make the folder `C:/demo/shop` and copy `prices.txt` into it. Keep a second copy to restore between runs.
2. Put the three config files and `dry.sh` in `C:/demo`.
3. In `C:/demo/shop`, start Claude Code with one config. Its own editing and shell tools are turned off, so only this server can write:

       claude --strict-mcp-config --mcp-config ../old.json --disallowedTools "Edit,Write,NotebookEdit,Bash,PowerShell"

4. Type `/mcp` and look at the `files` server and its tools.
5. Paste the request from `prompt.txt`.
6. Restore `prices.txt`, then repeat with `new.json` and `good.json`.
7. In Git Bash, from `C:/demo`, run `./dry.sh 2.6.0`, check `prices.txt`, restore it, and run `./dry.sh 3.0.0`.

The configs use `cmd /c npx`, which is for Windows. On macOS or Linux, set `command` to `npx`, drop `/c` and `npx` from `args`, and use your own folder path. Only Windows was tested.

## What to do

- Pin version 3.0.0 in your config and check the spelling of `--read-only`.
- 3.0.0 is a breaking change: calls with extra arguments are now refused, so test before you rely on it.
- If you use the git or fetch servers, update to 2027.1.1. Each got one low severity security fix.

Server docs: https://github.com/modelcontextprotocol/servers/tree/main/src/filesystem
