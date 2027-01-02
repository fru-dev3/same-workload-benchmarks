# fru.dev + project files

Code, demo data, prompts and answer keys for the tutorials on the [fru.dev + YouTube channel](https://www.youtube.com/@frudevplus). One folder per video, grouped by topic and then by tool.

## Projects

### AI assistants

| Tool | Project | What you get |
|---|---|---|
| Gemini | [Life sciences: citation check and single-cell QC](ai-assistants/gemini/life-sciences-citations-qc/) | Notebook, scripts, prompts, answer key |
| Claude Desktop | [Operations and logistics: late container, 3PL scorecard, dock capacity, runbook](ai-assistants/claude-desktop/logistics-operations/) | Demo data, prompts, answer key |
| MCP | [Filesystem server: one typo in the read-only switch](ai-assistants/mcp/filesystem-read-only-typo/) | Three configs, test script, demo file, answer key |

### Coding agents

| Tool | Project | What you get |
|---|---|---|
| Claude Code, Codex, OpenCode | [Same local gateway comparison](coding-agents/comparisons/claude-code-codex-opencode-same-gateway/) | Demo code, tests, configs, prompt, answer key |
| Herdr, OpenBot | [Herdr vs OpenBot: the same job](coding-agents/comparisons/herdr-vs-openbot-same-job/) | Demo data, prompts, steps, answer key |
| Herdr | [Claude Code inside Herdr: complete setup](coding-agents/herdr/claude-code-complete-setup/) | Example repo, prompts, tile config, answer key |
| Herdr | [Zero to working](coding-agents/herdr/zero-to-working/) | Example repo, prompts, keys, answer key |

### Agent building

| Tool | Project | What you get |
|---|---|---|
| MCP | [Test, debug and fix a server with MCP Inspector](agent-building/mcp/test-debug-server-inspector/) | Python MCP server, test script, steps, answer key |

### Data engineering

| Tool | Project | What you get |
|---|---|---|
| Apache Hop | [Visual ETL pipeline that catches bad rows](data-engineering/apache-hop/visual-etl-bad-rows/) | Demo data, build steps, SQL checks, answer key |
| PySpark | [First Spark job in JupyterLab, with the Spark UI](data-engineering/pyspark/first-job-jupyterlab-spark-ui/) | Notebook, data script, answer key |
| Apache NiFi | [Build your first data flow](data-engineering/nifi/first-data-flow/) | Compose file, data script, finished flow, answer key |

### Apps and tools

| Tool | Project | What you get |
|---|---|---|
| Portainer | [Run a first container and a stack from the browser](apps-and-tools/portainer/first-container-and-stack/) | Compose file, scripts, steps |
| JMeter | [Load test your first API](apps-and-tools/jmeter/first-load-test/) | Demo API, data file, test plan, answer key |
| Metabase | [A free dashboard on your own data](apps-and-tools/metabase/dashboard-on-your-own-data/) | Compose file, demo data, SQL, answer key |
| ToolJet | [Build an internal stock app](apps-and-tools/tooljet/internal-stock-app/) | Install scripts, demo data, query code, answer key |
| Hasura | [Build a GraphQL API on Postgres](apps-and-tools/hasura/graphql-api-on-postgres/) | Compose file, SQL, queries, answer key |
| Blood | [Build a restock order tool](apps-and-tools/blood/restock-order-tool/) | Every step of the program, data file, answer key |
| marimo and JupyterLab | [Same data, same four tasks](apps-and-tools/marimo/marimo-vs-jupyterlab/) | Both notebooks, data file, answer key |

### Benchmarks

Same workload. Same rules. Real results. See the [list of tests](benchmarks/) and the [method](benchmarks/METHODOLOGY.md).

## Get one project

Each folder works on its own. Clone the repo, go to the folder and follow its README:

```bash
git clone --depth 1 https://github.com/fru-dev3/frudevplus.git
```

How folders are named and where a new project goes: [STRUCTURE.md](STRUCTURE.md).

Demo companies, people and numbers are made up unless a project's README names a public dataset. Public datasets keep their own license. Everything else: [MIT](LICENSE).
