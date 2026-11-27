"""
LOGGER / JUDGE agent
Produces the final human-readable report every cycle.
"""

from __future__ import annotations
from typing import Dict, Any, List
from datetime import datetime, timezone
from .risk import load_equity


def run_logger(
    scouted: list,
    audited: list,
    scored: list,
    sized: list,
    tickets: list,
    settings: dict,
) -> str:
    equity = load_equity()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    lines = [
        f"=== Autonomous Meme Desk – {now} ===",
        f"Mode: {settings.get('experiment', {}).get('mode', 'paper')}",
        f"Paper equity: ${equity.get('equity_usd', 10):.2f}",
        f"Open positions: {len(equity.get('open_positions', []))}",
        "",
        f"Scout found: {len(scouted)}",
        f"Survived Audit: {len(audited)}",
        f"Passed Analyst (≥{settings.get('risk', {}).get('min_score_to_trade', 6.5)}): {len(scored)}",
        f"Sized by Risk: {len(sized)}",
        f"EXECUTE tickets this cycle: {len(tickets)}",
        "",
    ]

    if tickets:
        lines.append("--- NEW TICKETS ---")
        for t in tickets:
            lines.append(
                f"• {t['symbol']} ({t['chain']}) | ${t['size_usd']} "
                f"({t['size_pct']*100:.0f}%) | score {t['score']} | {t['address']}"
            )
            lines.append(f"  Reason: {t['reason']}")
        lines.append("")

    if scored and not tickets:
        lines.append("No new tickets (risk limits or size too small).")
        lines.append("")

    # Top rejected (for transparency)
    rejected = [c for c in scouted if not c.get("audit_passed") or not c.get("analyst_passed")]
    if rejected:
        lines.append("--- Top rejected this cycle ---")
        for c in rejected[:5]:
            reason = c.get("audit_reason") or f"Score {c.get('score', 0)}"
            lines.append(f"• {c.get('symbol')} – {reason}")

    lines.append("")
    lines.append("=== End of cycle ===")
    return "\n".join(lines)
