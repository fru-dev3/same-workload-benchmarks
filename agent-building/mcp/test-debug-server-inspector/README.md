# MCP Inspector: Test, Debug and Fix an MCP Server

Part of [frudevplus](../../../README.md). Get just this project:

```bash
git clone --depth 1 https://github.com/fru-dev3/frudevplus.git
cd frudevplus/agent-building/mcp/test-debug-server-inspector
```

Companion files for the tutorial "MCP Inspector Tutorial: Test and Debug an MCP Server, Step by Step".

Kettle Ridge Gear is a made-up company, and all data is made up.

Connect MCP Inspector to a small Python MCP server on your own computer, run its tools, find a pricing bug in the raw output, fix it, and repeat the checks from the command line. No LLM, no API key, no sign in.

| File | What it is |
|---|---|
| `demo-data/kettle_inventory_mcp.py` | The MCP server: 4 tools, 2 resources, 2 prompts. It still has the bug from the video |
| `demo-data/kettle_inventory.json` | The made-up stock list |
| `demo-data/test_mcp_stdio.py` | Checks every tool, resource and prompt without Inspector |
| `answer-key.md` | The results you should get, and the fix |

## What you need

- Python 3.10 or newer. The server needs no packages.
- Node.js 22.19 or newer, for `npx`.

## Versions in the film

- MCP Inspector 2.13.0
- Node v22.22.3 and Python 3.14.4 on macOS

## Steps in film order

Run these from this folder.

1. Start Inspector with the server.

   ```bash
   export KETTLE_DRAFTS_PATH=/tmp/kettle_ridge_po_drafts.json
   npx @modelcontextprotocol/inspector@2.13.0 --web -- python3 demo-data/kettle_inventory_mcp.py
   ```

   Open the address it prints. The address holds a one-time token for your session, so do not share it.

2. **Servers:** switch the `python3` card to Connected, then open Connection Info.
3. **Resources:** read Warehouse Summary and Restock Pricing & Freight Policy. The policy is the rule the quote tool must follow.
4. **Tools:** run these and compare with `answer-key.md`.

   | Tool | Input |
   |---|---|
   | `list_low_stock` | `threshold_buffer` 0, then 5 |
   | `lookup_sku` | `KR-STOVE-01`, then the wrong ID `KR-NOPE-99` |
   | `calculate_restock_quote` | `KR-TENT-04`, 10, then `KR-STOVE-01`, 25 |

5. The second quote is wrong. Find the cause in `compute_quote` in `demo-data/kettle_inventory_mcp.py`, fix it and save.
6. On **Servers**, switch the card off and on. Inspector keeps the old Python process until you do. Run the quote again.
7. Run `create_purchase_draft` with `KR-STOVE-01`, 25 and a note. It only writes to the local file from step 1.
8. **Prompts:** open `sku_audit_checklist` and `weekly_restock_brief`.

## The same checks from the command line

```bash
npx @modelcontextprotocol/inspector@2.13.0 --cli python3 demo-data/kettle_inventory_mcp.py --method tools/list
npx @modelcontextprotocol/inspector@2.13.0 --cli python3 demo-data/kettle_inventory_mcp.py --method tools/call --tool-name calculate_restock_quote --tool-arg sku=KR-STOVE-01 --tool-arg quantity=25
npx @modelcontextprotocol/inspector@2.13.0 --cli python3 demo-data/kettle_inventory_mcp.py --method resources/list
npx @modelcontextprotocol/inspector@2.13.0 --cli python3 demo-data/kettle_inventory_mcp.py --method tools/call --tool-name lookup_sku --tool-arg sku=KR-NOPE-99
echo $?
```

The last call fails on purpose and ends with exit code 5, so a CI job would stop there.

## Good to know

- A stdio server must write only JSON to stdout. Send debug text to stderr; Inspector shows it under Console.
- Return tool errors as `isError: true` with a clear message, and keep the server running.

## Not tested

For this folder, the test script (15 of 15 checks passed) and the command line calls above were run on macOS with Python 3.11 and Node 26, before and after the fix. The browser screens were not opened again. Linux and Windows were not tried.
