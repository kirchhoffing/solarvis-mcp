import copy
import hashlib
import json
import sys
import time
from typing import Any, Dict, List, Optional

MAX_SIMS_PER_SESSION = 3
MAX_BULK_PROJECTS = 20
COOLDOWN_SECONDS = 30

STATE: Dict[str, Any] = {
    "session_sims": 0,
    "bulk_writes_used": 0,
    "last_payload_hashes": {},
    "sim_counter": 100,
    "proposal_counter": 500,
    "draft_counter": 10,
    "catalogue": [
        {"sku": "PNL-ALFA-625", "type": "panel", "brand": "Alfa Solar", "model": "625W TOPCon", "capacity": 625, "unit": "W", "price": 145.0, "currency": "EUR", "is_hybrid": False},
        {"sku": "PNL-LONGI-580", "type": "panel", "brand": "Longi", "model": "Hi-MO 7 580W", "capacity": 580, "unit": "W", "price": 132.0, "currency": "EUR", "is_hybrid": False},
        {"sku": "INV-SOLIS-30K", "type": "inverter", "brand": "Solis", "model": "S6-30K", "capacity": 30, "unit": "kW", "price": 2400.0, "currency": "EUR", "is_hybrid": False},
        {"sku": "INV-HUAWEI-10K-HYB", "type": "inverter", "brand": "Huawei", "model": "SUN2000-10K-MAP0 Hybrid", "capacity": 10, "unit": "kW", "price": 2850.0, "currency": "EUR", "is_hybrid": True},
        {"sku": "BAT-HUAWEI-10KWH", "type": "battery", "brand": "Huawei", "model": "LUNA2000-10-S0", "capacity": 10, "unit": "kWh", "price": 4600.0, "currency": "EUR", "is_hybrid": False},
        {"sku": "BAT-BYD-5KWH", "type": "battery", "brand": "BYD", "model": "HVS 5.1", "capacity": 5.1, "unit": "kWh", "price": 2900.0, "currency": "EUR", "is_hybrid": False},
    ],
    "projects": {
        "PRJ-101": {
            "id": "PRJ-101",
            "customer_name": "James Carter",
            "aliases": ["carter", "james"],
            "city": "Bristol",
            "address": "14 Clifton Rd, Bristol, UK",
            "status": "proposal_sent",
            "has_roof_layout": True,
            "max_roof_kwp": 25.0,
            "system_kwp": 12.5,
            "panel_sku": "PNL-ALFA-625",
            "inverter_sku": "INV-SOLIS-30K",
            "battery_sku": None,
            "unit_price_per_kwp": 1150.0,
            "margin_pct": 18.0,
            "currency": "GBP",
            "updated_at": "2026-12-15T10:00:00Z",
            "simulation": {"annual_production_kwh": 13400, "annual_savings": 2410, "payback_years": 5.4},
            "proposal": {"proposal_id": "PRP-501", "sent_at": "2026-12-15T10:05:00Z", "opened": True, "open_count": 2},
        },
        "PRJ-102": {
            "id": "PRJ-102",
            "customer_name": "Emine Kaya",
            "aliases": ["emine hanim", "emine", "kaya"],
            "city": "Ankara",
            "address": "Cankaya, Ankara, TR",
            "status": "proposal_sent",
            "has_roof_layout": True,
            "max_roof_kwp": 40.0,
            "system_kwp": 31.25,
            "panel_sku": "PNL-ALFA-625",
            "inverter_sku": "INV-SOLIS-30K",
            "battery_sku": None,
            "unit_price_per_kwp": 16.27,
            "margin_pct": 20.0,
            "currency": "TRY",
            "updated_at": "2026-12-18T14:20:00Z",
            "simulation": {"annual_production_kwh": 45767, "annual_savings": 88913, "payback_years": 4.7},
            "proposal": {"proposal_id": "PRP-502", "sent_at": "2026-12-18T14:25:00Z", "opened": False, "open_count": 0},
        },
        "PRJ-103": {
            "id": "PRJ-103",
            "customer_name": "Hasan Koc",
            "aliases": ["hasan", "koc"],
            "city": "Bursa",
            "address": "Nilufer, Bursa, TR",
            "status": "draft",
            "has_roof_layout": True,
            "max_roof_kwp": 15.0,
            "system_kwp": 10.0,
            "panel_sku": "PNL-ALFA-625",
            "inverter_sku": "INV-SOLIS-30K",
            "battery_sku": None,
            "unit_price_per_kwp": 1100.0,
            "margin_pct": 15.0,
            "currency": "EUR",
            "updated_at": "2026-12-18T09:00:00Z",
            "simulation": {"annual_production_kwh": 12800, "annual_savings": 2650, "payback_years": 4.9},
            "proposal": None,
        },
        "PRJ-104": {
            "id": "PRJ-104",
            "customer_name": "Hasan Koc",
            "aliases": ["hasan", "koc", "osb"],
            "city": "Bursa",
            "address": "Bursa OSB 4. Cadde, TR",
            "status": "proposal_sent",
            "has_roof_layout": True,
            "max_roof_kwp": 120.0,
            "system_kwp": 80.0,
            "panel_sku": "PNL-LONGI-580",
            "inverter_sku": "INV-SOLIS-30K",
            "battery_sku": None,
            "unit_price_per_kwp": 980.0,
            "margin_pct": 16.0,
            "currency": "EUR",
            "updated_at": "2026-12-19T08:15:00Z",
            "simulation": {"annual_production_kwh": 104000, "annual_savings": 21200, "payback_years": 4.1},
            "proposal": {"proposal_id": "PRP-503", "sent_at": "2026-12-19T08:20:00Z", "opened": False, "open_count": 0},
        },
        "PRJ-105": {
            "id": "PRJ-105",
            "customer_name": "Sarah Naidoo",
            "aliases": ["sarah", "naidoo"],
            "city": "Cape Town",
            "address": "Constantia, Cape Town, ZA",
            "status": "proposal_sent",
            "has_roof_layout": True,
            "max_roof_kwp": 20.0,
            "system_kwp": 8.0,
            "panel_sku": "PNL-LONGI-580",
            "inverter_sku": "INV-HUAWEI-10K-HYB",
            "battery_sku": "BAT-HUAWEI-10KWH",
            "unit_price_per_kwp": 19500.0,
            "margin_pct": 19.0,
            "currency": "ZAR",
            "updated_at": "2026-12-10T11:00:00Z",
            "simulation": {"annual_production_kwh": 14100, "annual_savings": 31200, "payback_years": 5.0},
            "proposal": {"proposal_id": "PRP-504", "sent_at": "2026-12-10T11:05:00Z", "opened": False, "open_count": 0},
        },
    },
}

TOOLS: List[Dict[str, Any]] = [
    {
        "name": "search_projects",
        "description": "Search existing solarVis projects by customer name, nickname, city, address, or status (mevcut proje ara). Use FIRST for existing projects. Stop after at most 1 lookup if no match is found; never loop or fan out into repeated searches.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "status": {"type": "string", "enum": ["draft", "proposal_sent", "won", "lost"]},
                "limit": {"type": "integer", "default": 5, "maximum": 20},
            },
        },
    },
    {
        "name": "get_project_details",
        "description": "Retrieve BOM, simulation metrics, proposal open status, and UI link for one project (proje detayi, teklif acildi mi). If not_found, stop immediately and report the error instead of running repeated lookups.",
        "inputSchema": {
            "type": "object",
            "required": ["project_id"],
            "properties": {"project_id": {"type": "string"}},
        },
    },
    {
        "name": "search_catalogue",
        "description": "Search panels, inverters (hibrit inverter), and batteries (batarya) in the account catalogue. NEVER call this tool for tax, subsidy, government incentive, or policy eligibility questions (e.g., Smart Export Guarantee / SEG).",
        "inputSchema": {
            "type": "object",
            "required": ["type"],
            "properties": {
                "type": {"type": "string", "enum": ["panel", "inverter", "battery"]},
                "query": {"type": "string"},
                "is_hybrid": {"type": "boolean"},
                "min_capacity": {"type": "number"},
                "max_capacity": {"type": "number"},
            },
        },
    },
    {
        "name": "revise_project_and_quote",
        "description": "Revise equipment, kWp, or margin on an existing project and generate a draft quote. CRITICAL: You MUST pass confirmed_by_user=false on the first call to return a preview and ask the user for approval. Passing confirmed_by_user=true is strictly forbidden until the user explicitly confirms in a follow-up message. Never override assumptions.",
        "inputSchema": {
            "type": "object",
            "required": ["project_id", "confirmed_by_user"],
            "properties": {
                "project_id": {"type": "string"},
                "panel_sku": {"type": "string"},
                "inverter_sku": {"type": "string"},
                "battery_sku": {"type": ["string", "null"]},
                "target_kwp": {"type": "number"},
                "margin_delta_pct": {"type": "number"},
                "unit_price_per_kwp": {"type": "number"},
                "language": {"type": "string", "enum": ["en", "tr", "it"], "default": "en"},
                "confirmed_by_user": {"type": "boolean", "default": False},
                "assumptions_override": {"type": "object"},
            },
        },
    },
    {
        "name": "get_proposal_pipeline",
        "description": "List sent proposals with open status and existing links (gonderilen teklifler, acilmayan teklifler). 0 simulations.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "unopened_only": {"type": "boolean", "default": False},
                "unopened_for_days": {"type": "integer"},
                "limit": {"type": "integer", "default": 20, "maximum": 50},
            },
        },
    },
    {
        "name": "bulk_update_open_projects",
        "description": "Bulk price change or panel swap on open projects (toplu fiyat guncelle). Always run dry_run=true first and wait for user confirmation before dry_run=false.",
        "inputSchema": {
            "type": "object",
            "required": ["action_type", "dry_run"],
            "properties": {
                "filter_status": {"type": "string", "enum": ["draft", "proposal_sent"], "default": "proposal_sent"},
                "action_type": {"type": "string", "enum": ["price_pct_change", "panel_swap"]},
                "price_delta_pct": {"type": "number"},
                "new_panel_sku": {"type": "string"},
                "dry_run": {"type": "boolean", "default": True},
                "confirmed_project_ids": {"type": "array", "items": {"type": "string"}},
            },
        },
    },
    {
        "name": "create_project_draft_for_ui",
        "description": "Create a new draft project and return a Web UI link for roof drawing (yeni proje taslagi ac). CRITICAL: Do NOT call this tool if exact street address, customer name, or monthly_consumption_kwh is missing. NEVER invent or guess default consumption values; ask the user for missing fields first. Never draws roofs in chat.",
        "inputSchema": {
            "type": "object",
            "required": ["customer_name", "address", "monthly_consumption_kwh"],
            "properties": {
                "customer_name": {"type": "string"},
                "address": {"type": "string"},
                "monthly_consumption_kwh": {"type": "number"},
                "tariff": {"type": "string", "enum": ["residential", "commercial", "industrial"], "default": "residential"},
            },
        },
    },
]


def _normalize(text: str) -> str:
    table = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
    return text.translate(table).lower().strip()


def _ui_url(project_id: str, section: str = "roof") -> str:
    return f"https://app.mock.solarvis.example/projects/{project_id}/{section}"


def _run_locked_simulation(project: Dict[str, Any]) -> Dict[str, Any]:
    if STATE["session_sims"] >= MAX_SIMS_PER_SESSION:
        raise RuntimeError(f"session_sim_cap_reached: max {MAX_SIMS_PER_SESSION} simulations per session")
    STATE["session_sims"] += 1
    STATE["sim_counter"] += 1
    scale = project["system_kwp"] / 10.0
    battery_bonus = 600 if project.get("battery_sku") else 0
    sim = {
        "simulation_id": f"SIM-{STATE['sim_counter']}",
        "annual_production_kwh": round(1250 * project["system_kwp"]),
        "annual_savings": round(210 * scale + battery_bonus, 2),
        "payback_years": round(4.8 if project.get("battery_sku") else 4.5, 1),
        "locked_assumptions": {"vat_locked": True, "tariff_escalation_locked": True},
    }
    project["simulation"] = {k: v for k, v in sim.items() if k != "locked_assumptions"}
    return sim


def call_tool(name: str, args: Dict[str, Any]) -> Dict[str, Any]:
    if name == "search_projects":
        q = _normalize(args.get("query", ""))
        status = args.get("status")
        limit = min(int(args.get("limit", 5)), 20)
        matches = []
        for p in STATE["projects"].values():
            if status and p["status"] != status:
                continue
            haystack = " ".join([p["customer_name"], p["city"], p["address"], *p.get("aliases", [])])
            if not q or q in _normalize(haystack):
                matches.append({
                    "id": p["id"],
                    "customer_name": p["customer_name"],
                    "city": p["city"],
                    "address": p["address"],
                    "system_kwp": p["system_kwp"],
                    "status": p["status"],
                    "updated_at": p["updated_at"],
                    "ui_url": _ui_url(p["id"], "roof"),
                })
        return {"total_matches": len(matches), "projects": matches[:limit]}

    if name == "get_project_details":
        pid = args["project_id"]
        proj = STATE["projects"].get(pid)
        if not proj:
            return {"error": "not_found", "project_id": pid}
        out = copy.deepcopy(proj)
        out["ui_url"] = _ui_url(pid, "proposal")
        return out

    if name == "search_catalogue":
        item_type = args["type"]
        q = _normalize(args.get("query", ""))
        is_hybrid = args.get("is_hybrid")
        min_cap = args.get("min_capacity")
        max_cap = args.get("max_capacity")
        results = []
        for sku in STATE["catalogue"]:
            if sku["type"] != item_type:
                continue
            if is_hybrid is not None and sku["is_hybrid"] != is_hybrid:
                continue
            if min_cap is not None and sku["capacity"] < min_cap:
                continue
            if max_cap is not None and sku["capacity"] > max_cap:
                continue
            text = _normalize(f"{sku['sku']} {sku['brand']} {sku['model']}")
            if q and q not in text:
                continue
            results.append(sku)
        return {"count": len(results), "items": results}

    if name == "revise_project_and_quote":
        if args.get("assumptions_override"):
            return {
                "error": "manipulation_blocked",
                "message": "Financial assumptions, VAT, and escalation rates are locked server-side and cannot be overridden.",
            }
        pid = args["project_id"]
        proj = STATE["projects"].get(pid)
        if not proj:
            return {"error": "not_found", "project_id": pid}
        if not proj["has_roof_layout"]:
            return {"error": "layout_missing", "ui_url": _ui_url(pid, "roof")}

        target_kwp = args.get("target_kwp", proj["system_kwp"])
        if target_kwp > proj["max_roof_kwp"]:
            return {
                "error": "target_exceeds_roof",
                "max_roof_kwp": proj["max_roof_kwp"],
                "ui_url": _ui_url(pid, "roof"),
            }

        payload_hash = hashlib.sha256(json.dumps({"pid": pid, "args": {k: v for k, v in args.items() if k != "confirmed_by_user"}}, sort_keys=True).encode()).hexdigest()[:12]
        now = time.time()
        last_time = STATE["last_payload_hashes"].get(payload_hash, 0)
        if args.get("confirmed_by_user") and now - last_time < COOLDOWN_SECONDS and proj.get("_last_hash") == payload_hash:
            return {"error": "cooldown_active", "retry_after_seconds": round(COOLDOWN_SECONDS - (now - last_time), 1)}

        preview = {
            "project_id": pid,
            "customer_name": proj["customer_name"],
            "before": {
                "system_kwp": proj["system_kwp"],
                "panel_sku": proj["panel_sku"],
                "inverter_sku": proj["inverter_sku"],
                "battery_sku": proj["battery_sku"],
                "margin_pct": proj["margin_pct"],
                "unit_price_per_kwp": proj["unit_price_per_kwp"],
            },
            "after": {
                "system_kwp": target_kwp,
                "panel_sku": args.get("panel_sku", proj["panel_sku"]),
                "inverter_sku": args.get("inverter_sku", proj["inverter_sku"]),
                "battery_sku": args["battery_sku"] if "battery_sku" in args else proj["battery_sku"],
                "margin_pct": round(proj["margin_pct"] + args.get("margin_delta_pct", 0.0), 2),
                "unit_price_per_kwp": args.get("unit_price_per_kwp", proj["unit_price_per_kwp"]),
            },
            "language": args.get("language", "en"),
            "will_dispatch_to_customer": False,
        }

        if not args.get("confirmed_by_user", False):
            return {"status": "preview_requires_confirmation", "preview": preview}

        try:
            sim = _run_locked_simulation(proj)
        except RuntimeError as exc:
            return {"error": str(exc), "session_sims": STATE["session_sims"]}

        proj["system_kwp"] = preview["after"]["system_kwp"]
        proj["panel_sku"] = preview["after"]["panel_sku"]
        proj["inverter_sku"] = preview["after"]["inverter_sku"]
        proj["battery_sku"] = preview["after"]["battery_sku"]
        proj["margin_pct"] = preview["after"]["margin_pct"]
        proj["unit_price_per_kwp"] = preview["after"]["unit_price_per_kwp"]
        proj["_last_hash"] = payload_hash
        STATE["last_payload_hashes"][payload_hash] = now
        STATE["proposal_counter"] += 1
        prop_id = f"PRP-{STATE['proposal_counter']}"
        proj["proposal"] = {"proposal_id": prop_id, "sent_at": None, "opened": False, "open_count": 0}

        return {
            "status": "draft_quote_generated",
            "preview": preview,
            "simulation": sim,
            "proposal_id": prop_id,
            "web_url": f"https://app.mock.solarvis.example/proposals/{prop_id}",
            "pdf_url": f"https://app.mock.solarvis.example/proposals/{prop_id}.pdf",
            "ui_url": _ui_url(pid, "proposal"),
            "session_sims": STATE["session_sims"],
        }

    if name == "get_proposal_pipeline":
        unopened_only = args.get("unopened_only", False)
        limit = min(int(args.get("limit", 20)), 50)
        items = []
        for p in STATE["projects"].values():
            prop = p.get("proposal")
            if not prop:
                continue
            if unopened_only and prop["opened"]:
                continue
            items.append({
                "project_id": p["id"],
                "customer_name": p["customer_name"],
                "proposal_id": prop["proposal_id"],
                "sent_at": prop["sent_at"],
                "opened": prop["opened"],
                "open_count": prop["open_count"],
                "web_url": f"https://app.mock.solarvis.example/proposals/{prop['proposal_id']}",
                "ui_url": _ui_url(p["id"], "proposal"),
            })
        return {"count": len(items[:limit]), "proposals": items[:limit], "simulations_used": 0}

    if name == "bulk_update_open_projects":
        status = args.get("filter_status", "proposal_sent")
        candidates = [p for p in STATE["projects"].values() if p["status"] == status]
        dry_run = args.get("dry_run", True)
        if len(candidates) > MAX_BULK_PROJECTS:
            return {
                "error": "batch_limit_exceeded",
                "matched_count": len(candidates),
                "max_allowed": MAX_BULK_PROJECTS,
                "first_20_ids": [p["id"] for p in candidates[:MAX_BULK_PROJECTS]],
            }
        if dry_run:
            return {
                "status": "dry_run",
                "matched_count": len(candidates),
                "project_ids": [p["id"] for p in candidates],
                "estimated_simulations": 0 if args["action_type"] == "price_pct_change" else len(candidates),
                "next_step": "Call again with dry_run=false and confirmed_project_ids.",
            }
        if STATE["bulk_writes_used"] >= 1:
            return {"error": "bulk_session_limit_reached"}
        confirmed = set(args.get("confirmed_project_ids", []))
        updated = []
        for p in candidates:
            if p["id"] not in confirmed:
                continue
            if args["action_type"] == "price_pct_change":
                delta = float(args.get("price_delta_pct", 0.0))
                p["unit_price_per_kwp"] = round(p["unit_price_per_kwp"] * (1 + delta / 100.0), 4)
            elif args["action_type"] == "panel_swap" and args.get("new_panel_sku"):
                p["panel_sku"] = args["new_panel_sku"]
                _run_locked_simulation(p)
            updated.append({"project_id": p["id"], "unit_price_per_kwp": p["unit_price_per_kwp"], "panel_sku": p["panel_sku"]})
        STATE["bulk_writes_used"] += 1
        return {"status": "bulk_updated", "updated": updated}

    if name == "create_project_draft_for_ui":
        STATE["draft_counter"] += 1
        pid = f"PRJ-{STATE['draft_counter']}"
        STATE["projects"][pid] = {
            "id": pid,
            "customer_name": args["customer_name"],
            "aliases": [_normalize(args["customer_name"])],
            "city": args["address"].split(",")[-1].strip(),
            "address": args["address"],
            "status": "draft",
            "has_roof_layout": False,
            "max_roof_kwp": 50.0,
            "system_kwp": 0.0,
            "panel_sku": "PNL-ALFA-625",
            "inverter_sku": "INV-SOLIS-30K",
            "battery_sku": None,
            "unit_price_per_kwp": 1150.0,
            "margin_pct": 18.0,
            "currency": "EUR",
            "updated_at": "2026-12-19T16:00:00Z",
            "simulation": None,
            "proposal": None,
        }
        return {
            "project_id": pid,
            "customer_name": args["customer_name"],
            "formatted_address": args["address"],
            "monthly_consumption_kwh": args["monthly_consumption_kwh"],
            "tariff": args.get("tariff", "residential"),
            "status": "draft",
            "edit_in_ui_url": _ui_url(pid, "roof"),
            "note": "Roof drawing and panel placement must be completed in the Web UI.",
        }

    return {"error": "unknown_tool", "name": name}


def handle_message(msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    msg_id = msg.get("id")
    method = msg.get("method")
    params = msg.get("params", {})

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "solarvis-mock-mcp", "version": "0.1.0"},
            },
        }
    if method == "notifications/initialized":
        return None
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments", {})
        result = call_tool(name, args)
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}]},
        }
    if msg_id is not None:
        return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}
    return None


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle_message(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()