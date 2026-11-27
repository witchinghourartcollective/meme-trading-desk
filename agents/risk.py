"""
RISK / SIZER agent
Enforces 25% max (configurable) and max open positions.
"""

from __future__ import annotations
from typing import Dict, Any, List
import json
from pathlib import Path


LEDGER_PATH = Path(__file__).parent.parent / "ledger" / "equity.json"


def load_equity() -> dict:
    if LEDGER_PATH.exists():
        return json.loads(LEDGER_PATH.read_text())
    return {"equity_usd": 10.0, "open_positions": [], "trades": []}


def save_equity(data: dict):
    LEDGER_PATH.parent.mkdir(parents=True, exist_ok=True)
    LEDGER_PATH.write_text(json.dumps(data, indent=2))


def run_risk(candidates: list, settings: dict) -> list:
    """Size each surviving candidate. Returns list with size attached."""
    equity_data = load_equity()
    equity = float(equity_data.get("equity_usd", 10.0))
    open_pos = equity_data.get("open_positions", [])
    max_pct = settings.get("risk", {}).get("max_position_pct", 0.25)
    max_open = settings.get("risk", {}).get("max_open_positions", 3)

    if len(open_pos) >= max_open:
        print(f"[Risk] Max open positions ({max_open}) reached – no new trades")
        return []

    sized = []
    for c in candidates:
        size_usd = round(equity * max_pct, 2)
        if size_usd < 1.0:
            continue  # too small
        c["size_usd"] = size_usd
        c["size_pct"] = max_pct
        c["equity_at_decision"] = equity
        sized.append(c)
        # Only take top ones while slots remain
        if len(sized) + len(open_pos) >= max_open:
            break

    return sized
