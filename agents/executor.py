"""
EXECUTOR agent
Outputs clear EXECUTE tickets + records paper fills.
No private keys. Live execution is left for later external wiring.
"""

from __future__ import annotations
from typing import Dict, Any, List
from datetime import datetime, timezone
from .risk import load_equity, save_equity


def run_executor(candidates: list, settings: dict) -> List[Dict[str, Any]]:
    """Create tickets and paper-fill them."""
    mode = settings.get("experiment", {}).get("mode", "paper")
    equity_data = load_equity()
    tickets = []

    for c in candidates:
        ticket = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "mode": mode,
            "chain": c.get("chain"),
            "name": c.get("name"),
            "symbol": c.get("symbol"),
            "address": c.get("address"),
            "size_usd": c.get("size_usd"),
            "size_pct": c.get("size_pct"),
            "score": c.get("score"),
            "price_usd": c.get("price_usd"),
            "liquidity_usd": c.get("liquidity_usd"),
            "volume_1h": c.get("volume_1h"),
            "reason": f"Score {c.get('score')} | Liq ${c.get('liquidity_usd'):,.0f} | Vol1h ${c.get('volume_1h'):,.0f}",
            "status": "PAPER_FILLED" if mode == "paper" else "SIGNAL_ONLY",
        }
        tickets.append(ticket)

        # Paper fill
        if mode == "paper":
            equity_data["open_positions"].append({
                "address": c["address"],
                "symbol": c["symbol"],
                "chain": c["chain"],
                "entry_usd": c["size_usd"],
                "entry_price": c.get("price_usd"),
                "entry_time": ticket["timestamp"],
            })
            # Deduct from equity (simplified)
            equity_data["equity_usd"] = round(
                float(equity_data["equity_usd"]) - float(c["size_usd"]), 2
            )
            equity_data.setdefault("trades", []).append(ticket)

    save_equity(equity_data)
    return tickets
