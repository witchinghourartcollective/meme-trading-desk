"""
ANALYST / SCORER agent
Scores 0-10. Min threshold from config (default 6.5)
"""

from __future__ import annotations
from typing import Dict, Any


def score_candidate(c: Dict[str, Any]) -> float:
    """Simple transparent scoring. Replace with richer logic later."""
    score = 5.0  # baseline

    liq = c.get("liquidity_usd", 0)
    vol1h = c.get("volume_1h", 0)
    vol24 = c.get("volume_24h", 0)

    # Liquidity component
    if liq > 50_000:
        score += 1.5
    elif liq > 15_000:
        score += 1.0
    elif liq > 5_000:
        score += 0.5

    # Volume component
    if vol1h > 20_000:
        score += 1.5
    elif vol1h > 8_000:
        score += 1.0
    elif vol1h > 3_000:
        score += 0.5

    # Volume / liquidity health
    if liq > 0 and vol1h / liq > 0.8:
        score += 0.8
    elif liq > 0 and vol1h / liq > 0.3:
        score += 0.4

    # Cap
    return min(10.0, max(0.0, round(score, 2)))


def run_analyst(candidates: list, settings: dict) -> list:
    min_score = settings.get("risk", {}).get("min_score_to_trade", 6.5)
    scored = []
    for c in candidates:
        s = score_candidate(c)
        c["score"] = s
        c["analyst_passed"] = s >= min_score
        if c["analyst_passed"]:
            scored.append(c)
    # Sort highest score first
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored
