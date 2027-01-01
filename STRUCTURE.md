# Structure

Every project sits exactly three levels deep: `topic/tool/project/`. Benchmarks are the one exception: `benchmarks/NNN-name/`, because they share one method.

| Topic folder | What goes in it | Tool folders, for example |
|---|---|---|
| `ai-assistants/` | Chat and desktop assistants doing office or research work | `claude-desktop`, `gemini`, `chatgpt` |
| `coding-agents/` | Agents that work on code, and comparisons of them | `claude-code`, `codex`, `opencode`, `comparisons` |
| `agent-building/` | Building agents, MCP servers, plugins and frameworks | `mcp`, `agent-framework` |
| `local-ai/` | Models that run on your own computer | `ollama`, `browsers` |
| `data-engineering/` | Pipelines, orchestration and transformation | `apache-hop`, `airbyte`, `dbt`, `prefect`, `dagster` |
| `data-platforms/` | Databases, warehouses and their tools | `snowflake`, `duckdb`, `postgres` |
| `apps-and-tools/` | App builders, self-hosted apps and developer tools | `baserow`, `appsmith`, `docker` |
| `benchmarks/` | Measured head-to-head tests under one method | none |

A topic or tool folder is created when its first project arrives. No empty folders.

## Rules

- Names are lowercase with hyphens and say what the project does. No video numbers or dates.
- A project belongs to the tool the viewer came to learn. A comparison of several coding agents goes in `coding-agents/comparisons/`.
- Each project has a `README.md` and, when there is something to check, an `answer-key.md`. Optional folders: `data/`, `prompts/`, `code/`, `notebooks/`, `configs/`, `steps/`, `sql/`, `tests/`.
- A project never depends on files in another project.
- Once a video links to a folder, that folder is not moved or renamed.
- No large files: link to the source and give the download command.
- Each new project gets a row in the main `README.md`.
