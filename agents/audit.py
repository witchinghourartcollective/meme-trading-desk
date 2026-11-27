"""
AUDIT / RUG GATE agent
Hard technical filters. One fail = kill.
"""

from __future__ import annotations
from typing import Dict, Any, Tuple


def audit_candidate(candidate: Dict[str, Any], settings: dict) -> Tuple[bool, str]:
    """
    Returns (passed: bool, reason: str)
    """
    cfg = settings.get("audit", {})
    max_top10 = cfg.get("max_top10_holder_pct", 0.30)

    # Placeholder for real on-chain checks.
    # In production you would call RugCheck, GoPlus, Solana RPC, etc.
    # For this autonomous starter we use available public fields + conservative heuristics.

    liq = candidate.get("liquidity_usd", 0)
    vol = candidate.get("volume_1h", 0)

    if liq < 3000:
        return False, f"Low liquidity ${liq:,.0f}"

    if vol < 1500:
        return False, f"Low 1h volume ${vol:,.0f}"

    # Very rough heuristic – real version needs holder distribution API
    # For now we pass if basic liquidity/volume look ok
    # TODO: integrate free RugCheck / GoPlus endpoints

    return True, "Passed basic public filters (upgrade with RugCheck/GoPlus for production)"


def run_audit(candidates: list, settings: dict) -> list:
    """Filter list of candidates. Returns only survivors with reason."""
    survivors = []
    for c in candidates:
        passed, reason = audit_candidate(c, settings)
        c["audit_passed"] = passed
        c["audit_reason"] = reason
        if passed:
            survivors.append(c)
    return survivors
