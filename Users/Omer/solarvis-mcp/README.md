# solarVis Mock MCP Server (Scenario A: Installer's Assistant)

This repository contains a working local Model Context Protocol (MCP) mock server for the solarVis Product Manager Case Study. It implements 7 guarded tools over the solarVis mock API contract for post-roof proposal revisions, bulk price updates, catalogue search, and proposal tracking.

## Prerequisites

- Python 3.10+ (tested on Python 3.13.2)
- No external packages required to run `server.py` (uses Python standard library only)
- Optional (for Bonus 1 automated evaluation): `google-genai` and `mcp`

## Exposed MCP Tools (7)

1. `search_projects` (read-only): Fuzzy search projects in EN/TR by customer name, nickname, city, address, or status.
2. `get_project_details` (read-only): Fetch BOM, simulation metrics, proposal open status, and Web UI link.
3. `search_catalogue` (read-only): Search panels, hybrid inverters, and batteries by type, keyword, or capacity range.
4. `revise_project_and_quote` (write, confirmation required): Update equipment, kWp, or margin and run one locked simulation. Blocks assumption overrides, enforces a 3-simulation session cap, and applies a 30-second cooldown.
5. `get_proposal_pipeline` (read-only): List sent proposals and open status with 0 simulations.
6. `bulk_update_open_projects` (write, 2-step dry-run + confirmation): Uniform price change or panel swap across open projects. Enforces a 20-project batch cap and 1 bulk write per session.
7. `create_project_draft_for_ui` (write, draft only): Create a draft project and return a Web UI deep-link for 3D roof drawing.

## Quick Verification (< 2 Minutes)

Verify the JSON-RPC `tools/list` output directly from Windows CMD:

```cmd
cd /d C:\Users\Omer\solarvis-mcp
echo {"jsonrpc":"2.0","id":1,"method":"tools/list"} | python server.py
```

## Connect to Claude Desktop (< 5 Minutes)

Add the following entry to your `claude_desktop_config.json` file and restart Claude Desktop:

```json
{
  "mcpServers": {
    "solarvis-mock": {
      "command": "python",
      "args": ["C:\\Users\\Omer\\solarvis-mcp\\server.py"]
    }
  }
}
```

## Interactive Prototype

Live 3-flow chat prototype (hosted on Netlify): https://html-file-dfe389.netlify.app/

## Automated Evaluation (Bonus 1)

`eval_runner.py` runs all 21 evaluation cases from Step 5 against `server.py` using `gemini-3.5-flash-lite` (`temperature=0.0`).

Install dependencies and run:

```cmd
python -m pip install google-genai mcp
set "GEMINI_API_KEY=YOUR_API_KEY"
python eval_runner.py
```

Saved run outputs included in this repository:

- `eval_results_run1.json`: Baseline tool descriptions (14/21 passed, 66.7%)
- `eval_results_run2.json`: Tightened tool descriptions (17/21 passed, 81.0%)