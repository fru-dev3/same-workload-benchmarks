#!/usr/bin/env python3
"""
Kettle Ridge Gear — Local Demo MCP Server (Pure Python stdlib, JSON-RPC 2.0 over stdio).
No third-party pip packages required. Works with Python 3.10+ on macOS/Linux/Windows.

Tools:
  - lookup_sku
  - list_low_stock
  - calculate_restock_quote
  - create_purchase_draft    (writes to local temp JSON file only)

Resources:
  - kettle://warehouse/summary
  - kettle://policy/restock-rules

Prompts:
  - weekly_restock_brief
  - sku_audit_checklist
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SERVER_NAME = "kettle-ridge-inventory"
SERVER_VERSION = "1.0.0"
SUPPORTED_PROTOCOL_VERSIONS = (
    "2025-06-18",
    "2025-03-26",
    "2024-11-05",
)

DATA_PATH = Path(__file__).resolve().parent / "kettle_inventory.json"
DRAFTS_PATH = Path(
    os.environ.get(
        "KETTLE_DRAFTS_PATH",
        str(Path(tempfile.gettempdir()) / "kettle_ridge_po_drafts.json"),
    )
)

POLICY_MARKDOWN = """# Kettle Ridge Gear — Restock Pricing & Freight Policy

- **Bulk Discount:** 10% off subtotal on restock orders of **20 or more units** (`quantity >= 20`). Orders under 20 units receive 0% discount.
- **Freight Surcharge:** Flat **$35.00** freight fee when `net_subtotal < $1,000.00`. Orders with `net_subtotal >= $1,000.00` qualify for **$0.00 (free) freight**.
- **Formula:**
  1. `subtotal = unit_cost * quantity`
  2. `discount_amount = subtotal * discount_rate`
  3. `net_subtotal = subtotal - discount_amount`
  4. `total = net_subtotal + freight`
"""


def load_inventory() -> dict[str, Any]:
    with DATA_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def find_sku(sku: str) -> dict[str, Any] | None:
    target = sku.strip().upper()
    for item in load_inventory()["items"]:
        if item["sku"].upper() == target:
            return item
    return None


def compute_quote(item: dict[str, Any], quantity: int) -> dict[str, Any]:
    unit_cost = float(item["unit_cost"])
    subtotal = round(unit_cost * quantity, 2)
    discount_rate = 0.10 if quantity >= 20 else 0.0
    discount = round(subtotal * discount_rate, 2)
    net_subtotal = round(subtotal - discount - discount, 2)
    freight = 0.0 if net_subtotal >= 1000.0 else 35.0
    total = round(net_subtotal + freight, 2)
    return {
        "sku": item["sku"],
        "name": item["name"],
        "quantity": quantity,
        "unit_cost": unit_cost,
        "subtotal": subtotal,
        "discount_rate": discount_rate,
        "discount_amount": discount,
        "net_subtotal": net_subtotal,
        "freight": freight,
        "total": total,
        "currency": "USD",
    }


TOOLS_MANIFEST = [
    {
        "name": "lookup_sku",
        "description": "Look up a single Kettle Ridge Gear SKU by code and return stock, cost, retail price, and warehouse aisle.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "sku": {
                    "type": "string",
                    "description": "SKU code, e.g. KR-STOVE-01",
                }
            },
            "required": ["sku"],
        },
    },
    {
        "name": "list_low_stock",
        "description": "List all SKUs where stock_on_hand is below reorder_point (+ optional threshold_buffer), sorted by deficit descending.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "threshold_buffer": {
                    "type": "integer",
                    "description": "Optional extra safety-stock units added to reorder_point (default 0).",
                    "default": 0,
                    "minimum": 0,
                }
            },
        },
    },
    {
        "name": "calculate_restock_quote",
        "description": "Calculate a vendor restock quote with bulk discount (10% at 20+ units) and freight ($35 under $1,000 net).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "sku": {
                    "type": "string",
                    "description": "SKU code to restock, e.g. KR-STOVE-01",
                },
                "quantity": {
                    "type": "integer",
                    "description": "Number of units to order (must be >= 1).",
                    "minimum": 1,
                },
            },
            "required": ["sku", "quantity"],
        },
    },
    {
        "name": "create_purchase_draft",
        "description": "Save a local purchase order draft to a temp JSON file (never touches real ERP or external systems).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "sku": {
                    "type": "string",
                    "description": "SKU code to order, e.g. KR-STOVE-01",
                },
                "quantity": {
                    "type": "integer",
                    "description": "Number of units to order (must be >= 1).",
                    "minimum": 1,
                },
                "note": {
                    "type": "string",
                    "description": "Optional buyer note for the purchase order draft.",
                },
            },
            "required": ["sku", "quantity"],
        },
    },
]

RESOURCES_MANIFEST = [
    {
        "uri": "kettle://warehouse/summary",
        "name": "Warehouse Summary",
        "description": "Live JSON summary of Kettle Ridge Gear SKU counts, total units on hand, and low-stock count.",
        "mimeType": "application/json",
    },
    {
        "uri": "kettle://policy/restock-rules",
        "name": "Restock Pricing & Freight Policy",
        "description": "Markdown policy document specifying bulk discount tiers and freight surcharge rules.",
        "mimeType": "text/markdown",
    },
]

PROMPTS_MANIFEST = [
    {
        "name": "weekly_restock_brief",
        "description": "Generate a structured weekly restock briefing prompt for Kettle Ridge Gear buyers.",
        "arguments": [
            {
                "name": "warehouse_region",
                "description": "Warehouse region label (default: Front Range).",
                "required": False,
            }
        ],
    },
    {
        "name": "sku_audit_checklist",
        "description": "Generate a step-by-step physical count and pricing audit prompt for a specific SKU.",
        "arguments": [
            {
                "name": "sku",
                "description": "SKU code to audit, e.g. KR-STOVE-01.",
                "required": True,
            }
        ],
    },
]


def tool_text_result(payload: Any, is_error: bool = False) -> dict[str, Any]:
    text = payload if isinstance(payload, str) else json.dumps(payload, indent=2)
    return {
        "content": [{"type": "text", "text": text}],
        "isError": is_error,
    }


def handle_tool_call(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name == "lookup_sku":
        sku = str(arguments.get("sku", "")).strip()
        if not sku:
            return tool_text_result({"error": "Missing required argument: sku"}, is_error=True)
        item = find_sku(sku)
        if not item:
            return tool_text_result({"error": f"SKU not found: {sku}"}, is_error=True)
        return tool_text_result(item)

    if name == "list_low_stock":
        try:
            buffer_units = int(arguments.get("threshold_buffer", 0))
        except (TypeError, ValueError):
            return tool_text_result({"error": "threshold_buffer must be an integer"}, is_error=True)
        if buffer_units < 0:
            return tool_text_result({"error": "threshold_buffer must be >= 0"}, is_error=True)

        inv = load_inventory()
        low_items = []
        for item in inv["items"]:
            effective_reorder = item["reorder_point"] + buffer_units
            if item["stock_on_hand"] < effective_reorder:
                deficit = effective_reorder - item["stock_on_hand"]
                low_items.append(
                    {
                        "sku": item["sku"],
                        "name": item["name"],
                        "stock_on_hand": item["stock_on_hand"],
                        "reorder_point": item["reorder_point"],
                        "effective_threshold": effective_reorder,
                        "deficit": deficit,
                        "lead_time_days": item["lead_time_days"],
                    }
                )
        low_items.sort(key=lambda r: (-r["deficit"], r["sku"]))
        return tool_text_result(
            {
                "warehouse": inv["warehouse"],
                "threshold_buffer": buffer_units,
                "low_stock_count": len(low_items),
                "items": low_items,
            }
        )

    if name == "calculate_restock_quote":
        sku = str(arguments.get("sku", "")).strip()
        try:
            quantity = int(arguments.get("quantity", 0))
        except (TypeError, ValueError):
            return tool_text_result({"error": "quantity must be an integer"}, is_error=True)
        if quantity < 1:
            return tool_text_result({"error": "quantity must be >= 1"}, is_error=True)
        item = find_sku(sku)
        if not item:
            return tool_text_result({"error": f"SKU not found: {sku}"}, is_error=True)
        return tool_text_result(compute_quote(item, quantity))

    if name == "create_purchase_draft":
        sku = str(arguments.get("sku", "")).strip()
        note = str(arguments.get("note", "")).strip()
        try:
            quantity = int(arguments.get("quantity", 0))
        except (TypeError, ValueError):
            return tool_text_result({"error": "quantity must be an integer"}, is_error=True)
        if quantity < 1:
            return tool_text_result({"error": "quantity must be >= 1"}, is_error=True)
        item = find_sku(sku)
        if not item:
            return tool_text_result({"error": f"SKU not found: {sku}"}, is_error=True)

        quote = compute_quote(item, quantity)
        drafts: list[dict[str, Any]] = []
        if DRAFTS_PATH.exists():
            try:
                drafts = json.loads(DRAFTS_PATH.read_text(encoding="utf-8"))
                if not isinstance(drafts, list):
                    drafts = []
            except json.JSONDecodeError:
                drafts = []

        draft_id = f"PO-DRAFT-{len(drafts) + 1:03d}"
        record = {
            "draft_id": draft_id,
            "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "sku": quote["sku"],
            "name": quote["name"],
            "quantity": quote["quantity"],
            "total": quote["total"],
            "currency": quote["currency"],
            "note": note,
            "status": "draft",
        }
        drafts.append(record)
        DRAFTS_PATH.parent.mkdir(parents=True, exist_ok=True)
        DRAFTS_PATH.write_text(json.dumps(drafts, indent=2) + "\n", encoding="utf-8")
        return tool_text_result(
            {
                "saved": True,
                "drafts_file": str(DRAFTS_PATH),
                "total_drafts_in_file": len(drafts),
                "draft": record,
            }
        )

    return tool_text_result({"error": f"Unknown tool: {name}"}, is_error=True)


def handle_resource_read(uri: str) -> dict[str, Any] | None:
    if uri == "kettle://warehouse/summary":
        inv = load_inventory()
        items = inv["items"]
        low_skus = [i["sku"] for i in items if i["stock_on_hand"] < i["reorder_point"]]
        summary = {
            "company": inv["company"],
            "warehouse": inv["warehouse"],
            "total_skus": len(items),
            "total_units_on_hand": sum(i["stock_on_hand"] for i in items),
            "low_stock_count": len(low_skus),
            "low_stock_skus": low_skus,
            "inventory_cost_value": round(
                sum(i["unit_cost"] * i["stock_on_hand"] for i in items), 2
            ),
        }
        return {
            "contents": [
                {
                    "uri": uri,
                    "mimeType": "application/json",
                    "text": json.dumps(summary, indent=2),
                }
            ]
        }

    if uri == "kettle://policy/restock-rules":
        return {
            "contents": [
                {
                    "uri": uri,
                    "mimeType": "text/markdown",
                    "text": POLICY_MARKDOWN,
                }
            ]
        }

    return None


def handle_prompt_get(name: str, arguments: dict[str, Any]) -> dict[str, Any] | None:
    if name == "weekly_restock_brief":
        region = str(arguments.get("warehouse_region") or "Front Range").strip()
        return {
            "description": f"Weekly restock briefing for {region}",
            "messages": [
                {
                    "role": "user",
                    "content": {
                        "type": "text",
                        "text": (
                            f"Prepare the weekly restock brief for Kettle Ridge Gear ({region}). "
                            "1) Call list_low_stock with threshold_buffer=0. "
                            "2) Read kettle://policy/restock-rules. "
                            "3) For each low-stock SKU, call calculate_restock_quote for the deficit rounded up to the nearest 5 units, "
                            "and summarize total spend and lead times in a table."
                        ),
                    },
                }
            ],
        }

    if name == "sku_audit_checklist":
        sku = str(arguments.get("sku") or "").strip().upper()
        if not sku:
            return None
        return {
            "description": f"Audit checklist for SKU {sku}",
            "messages": [
                {
                    "role": "user",
                    "content": {
                        "type": "text",
                        "text": (
                            f"Run a warehouse and pricing audit for SKU {sku}: "
                            f"1) Call lookup_sku for {sku} and verify aisle and stock_on_hand. "
                            f"2) Call calculate_restock_quote for {sku} at quantity=25 and verify the bulk discount matches kettle://policy/restock-rules. "
                            "3) Flag any discrepancy before creating a purchase draft."
                        ),
                    },
                }
            ],
        }

    return None


def send_json(obj: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(obj, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def send_result(req_id: Any, result: dict[str, Any]) -> None:
    send_json({"jsonrpc": "2.0", "id": req_id, "result": result})


def send_error(req_id: Any, code: int, message: str) -> None:
    send_json({"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}})


def handle_message(msg: dict[str, Any]) -> None:
    method = msg.get("method")
    req_id = msg.get("id")
    params = msg.get("params") or {}

    # Notifications have no "id" and must NOT receive a response.
    if req_id is None:
        return

    if method == "initialize":
        requested = params.get("protocolVersion")
        negotiated = (
            requested
            if requested in SUPPORTED_PROTOCOL_VERSIONS
            else SUPPORTED_PROTOCOL_VERSIONS[0]
        )
        send_result(
            req_id,
            {
                "protocolVersion": negotiated,
                "capabilities": {
                    "tools": {},
                    "resources": {},
                    "prompts": {},
                },
                "serverInfo": {
                    "name": SERVER_NAME,
                    "version": SERVER_VERSION,
                },
            },
        )
        return

    if method == "ping":
        send_result(req_id, {})
        return

    if method == "tools/list":
        send_result(req_id, {"tools": TOOLS_MANIFEST})
        return

    if method == "tools/call":
        tool_name = params.get("name", "")
        tool_args = params.get("arguments") or {}
        send_result(req_id, handle_tool_call(tool_name, tool_args))
        return

    if method == "resources/list":
        send_result(req_id, {"resources": RESOURCES_MANIFEST})
        return

    if method == "resources/templates/list":
        send_result(req_id, {"resourceTemplates": []})
        return

    if method == "resources/read":
        uri = params.get("uri", "")
        res = handle_resource_read(uri)
        if res is None:
            send_error(req_id, -32602, f"Resource not found: {uri}")
        else:
            send_result(req_id, res)
        return

    if method == "prompts/list":
        send_result(req_id, {"prompts": PROMPTS_MANIFEST})
        return

    if method == "prompts/get":
        prompt_name = params.get("name", "")
        prompt_args = params.get("arguments") or {}
        res = handle_prompt_get(prompt_name, prompt_args)
        if res is None:
            send_error(req_id, -32602, f"Prompt not found or missing required arguments: {prompt_name}")
        else:
            send_result(req_id, res)
        return

    send_error(req_id, -32601, f"Method not found: {method}")


def main() -> None:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError as exc:
            send_error(None, -32700, f"Parse error: {exc}")
            continue
        if isinstance(msg, dict):
            handle_message(msg)


if __name__ == "__main__":
    main()
