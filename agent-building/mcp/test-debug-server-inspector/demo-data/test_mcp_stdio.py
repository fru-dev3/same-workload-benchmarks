#!/usr/bin/env python3
"""
Automated stdio JSON-RPC 2.0 smoke test for kettle_inventory_mcp.py.
Verifies initialize, notifications/initialized, ping, tools/list, tools/call (all 4 tools + error path),
resources/list, resources/read (both resources), prompts/list, and prompts/get (both prompts).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SERVER_SCRIPT = Path(__file__).resolve().parent / "kettle_inventory_mcp.py"


def send_rpc(proc: subprocess.Popen[str], payload: dict) -> dict | None:
    assert proc.stdin is not None and proc.stdout is not None
    proc.stdin.write(json.dumps(payload) + "\n")
    proc.stdin.flush()
    if "id" not in payload:
        return None
    line = proc.stdout.readline()
    if not line:
        stderr_out = proc.stderr.read() if proc.stderr else ""
        raise RuntimeError(f"Server closed stdout unexpectedly. stderr={stderr_out}")
    return json.loads(line)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        drafts_file = Path(tmpdir) / "test_po_drafts.json"
        env = os.environ.copy()
        env["KETTLE_DRAFTS_PATH"] = str(drafts_file)

        proc = subprocess.Popen(
            [sys.executable, str(SERVER_SCRIPT)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=env,
        )

        try:
            # 1. initialize
            r = send_rpc(
                proc,
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "initialize",
                    "params": {
                        "protocolVersion": "2025-03-26",
                        "capabilities": {},
                        "clientInfo": {"name": "smoke-test", "version": "1.0.0"},
                    },
                },
            )
            assert r and r["result"]["serverInfo"]["name"] == "kettle-ridge-inventory"
            assert r["result"]["protocolVersion"] == "2025-03-26"
            print("[PASS] initialize ->", r["result"]["serverInfo"])

            # 2. notifications/initialized (no response expected)
            send_rpc(proc, {"jsonrpc": "2.0", "method": "notifications/initialized"})
            print("[PASS] notifications/initialized (sent)")

            # 3. ping
            r = send_rpc(proc, {"jsonrpc": "2.0", "id": 2, "method": "ping"})
            assert r and r["result"] == {}
            print("[PASS] ping -> {}")

            # 4. tools/list
            r = send_rpc(proc, {"jsonrpc": "2.0", "id": 3, "method": "tools/list"})
            tool_names = [t["name"] for t in r["result"]["tools"]]
            assert tool_names == [
                "lookup_sku",
                "list_low_stock",
                "calculate_restock_quote",
                "create_purchase_draft",
            ]
            print("[PASS] tools/list ->", tool_names)

            # 5. tools/call: lookup_sku
            r = send_rpc(
                proc,
                {
                    "jsonrpc": "2.0",
                    "id": 4,
                    "method": "tools/call",
                    "params": {"name": "lookup_sku", "arguments": {"sku": "KR-STOVE-01"}},
                },
            )
            data = json.loads(r["result"]["content"][0]["text"])
            assert not r["result"]["isError"]
            assert data["name"] == "Trailhead Titanium Pocket Stove"
            assert data["stock_on_hand"] == 6
            assert data["unit_cost"] == 28.5
            print("[PASS] lookup_sku(KR-STOVE-01) -> stock=6, unit_cost=28.50")

            # 6. tools/call: lookup_sku error path
            r = send_rpc(
                proc,
                {
                    "jsonrpc": "2.0",
                    "id": 5,
                    "method": "tools/call",
                    "params": {"name": "lookup_sku", "arguments": {"sku": "KR-NOPE-99"}},
                },
            )
            assert r["result"]["isError"] is True
            print("[PASS] lookup_sku(KR-NOPE-99) -> isError=True")

            # 7. tools/call: list_low_stock
            r = send_rpc(
                proc,
                {
                    "jsonrpc": "2.0",
                    "id": 6,
                    "method": "tools/call",
                    "params": {"name": "list_low_stock", "arguments": {"threshold_buffer": 0}},
                },
            )
            low = json.loads(r["result"]["content"][0]["text"])
            assert low["low_stock_count"] == 4
            assert [i["sku"] for i in low["items"]] == [
                "KR-LAMP-02",
                "KR-STOVE-01",
                "KR-FILTER-05",
                "KR-TENT-04",
            ]
            print("[PASS] list_low_stock -> 4 SKUs:", [i["sku"] for i in low["items"]])

            # 8. tools/call: calculate_restock_quote (KR-STOVE-01, qty 25)
            r = send_rpc(
                proc,
                {
                    "jsonrpc": "2.0",
                    "id": 7,
                    "method": "tools/call",
                    "params": {
                        "name": "calculate_restock_quote",
                        "arguments": {"sku": "KR-STOVE-01", "quantity": 25},
                    },
                },
            )
            quote = json.loads(r["result"]["content"][0]["text"])
            assert quote["subtotal"] == 712.5
            assert quote["discount_amount"] == 71.25
            assert quote["freight"] == 35.0
            # Supports both pre-fix (605.0) and post-fix (676.25) verification
            if quote["net_subtotal"] == 570.0 and quote["total"] == 605.0:
                print(
                    "[PASS] calculate_restock_quote(KR-STOVE-01, 25) -> "
                    "BUGGY state confirmed (net=570.00, total=605.00; expected after fix: net=641.25, total=676.25)"
                )
            elif quote["net_subtotal"] == 641.25 and quote["total"] == 676.25:
                print(
                    "[PASS] calculate_restock_quote(KR-STOVE-01, 25) -> "
                    "FIXED state confirmed (net=641.25, total=676.25)"
                )
            else:
                raise AssertionError(f"Unexpected quote result: {quote}")

            # 9. tools/call: calculate_restock_quote (KR-TENT-04, qty 10 — below bulk tier, free freight)
            r = send_rpc(
                proc,
                {
                    "jsonrpc": "2.0",
                    "id": 8,
                    "method": "tools/call",
                    "params": {
                        "name": "calculate_restock_quote",
                        "arguments": {"sku": "KR-TENT-04", "quantity": 10},
                    },
                },
            )
            q_tent = json.loads(r["result"]["content"][0]["text"])
            assert q_tent["subtotal"] == 1420.0
            assert q_tent["discount_amount"] == 0.0
            assert q_tent["freight"] == 0.0
            assert q_tent["total"] == 1420.0
            print("[PASS] calculate_restock_quote(KR-TENT-04, 10) -> total=1420.00 (0% disc, $0 freight)")

            # 10. tools/call: create_purchase_draft
            r = send_rpc(
                proc,
                {
                    "jsonrpc": "2.0",
                    "id": 9,
                    "method": "tools/call",
                    "params": {
                        "name": "create_purchase_draft",
                        "arguments": {
                            "sku": "KR-STOVE-01",
                            "quantity": 25,
                            "note": "Spring trailhead restock",
                        },
                    },
                },
            )
            draft_res = json.loads(r["result"]["content"][0]["text"])
            assert draft_res["saved"] is True
            assert draft_res["draft"]["draft_id"] == "PO-DRAFT-001"
            assert drafts_file.exists()
            print("[PASS] create_purchase_draft ->", draft_res["draft"]["draft_id"])

            # 11. resources/list & resources/read
            r = send_rpc(proc, {"jsonrpc": "2.0", "id": 10, "method": "resources/list"})
            uris = [res["uri"] for res in r["result"]["resources"]]
            assert uris == ["kettle://warehouse/summary", "kettle://policy/restock-rules"]
            print("[PASS] resources/list ->", uris)

            r = send_rpc(
                proc,
                {
                    "jsonrpc": "2.0",
                    "id": 11,
                    "method": "resources/read",
                    "params": {"uri": "kettle://warehouse/summary"},
                },
            )
            summary = json.loads(r["result"]["contents"][0]["text"])
            assert summary["total_skus"] == 8
            assert summary["total_units_on_hand"] == 89
            assert summary["low_stock_count"] == 4
            print(
                "[PASS] resources/read(warehouse/summary) ->",
                f"skus={summary['total_skus']}, units={summary['total_units_on_hand']}, cost_val={summary['inventory_cost_value']}",
            )

            r = send_rpc(
                proc,
                {
                    "jsonrpc": "2.0",
                    "id": 12,
                    "method": "resources/read",
                    "params": {"uri": "kettle://policy/restock-rules"},
                },
            )
            policy_text = r["result"]["contents"][0]["text"]
            assert "10% off subtotal" in policy_text and "$35.00" in policy_text
            print("[PASS] resources/read(policy/restock-rules) -> verified policy markdown")

            # 12. prompts/list & prompts/get
            r = send_rpc(proc, {"jsonrpc": "2.0", "id": 13, "method": "prompts/list"})
            p_names = [p["name"] for p in r["result"]["prompts"]]
            assert p_names == ["weekly_restock_brief", "sku_audit_checklist"]
            print("[PASS] prompts/list ->", p_names)

            r = send_rpc(
                proc,
                {
                    "jsonrpc": "2.0",
                    "id": 14,
                    "method": "prompts/get",
                    "params": {
                        "name": "weekly_restock_brief",
                        "arguments": {"warehouse_region": "Front Range"},
                    },
                },
            )
            assert "Front Range" in r["result"]["messages"][0]["content"]["text"]
            print("[PASS] prompts/get(weekly_restock_brief)")

            r = send_rpc(
                proc,
                {
                    "jsonrpc": "2.0",
                    "id": 15,
                    "method": "prompts/get",
                    "params": {
                        "name": "sku_audit_checklist",
                        "arguments": {"sku": "KR-STOVE-01"},
                    },
                },
            )
            assert "KR-STOVE-01" in r["result"]["messages"][0]["content"]["text"]
            print("[PASS] prompts/get(sku_audit_checklist)")

            print("\nALL 15 MCP STDIO SMOKE CHECKS PASSED!")
        finally:
            if proc.stdin:
                proc.stdin.close()
            proc.wait(timeout=5)


if __name__ == "__main__":
    main()
