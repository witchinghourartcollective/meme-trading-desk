"""
SCOUT agent – finds new / high-momentum meme pairs
Solana primary, Base secondary. Uses public data only.
"""

from __future__ import annotations
import requests
from typing import List, Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential

DEXSCREENER_SEARCH = "https://api.dexscreener.com/latest/dex/search"
DEXSCREENER_TOKENS = "https://api.dexscreener.com/token-profiles/latest/v1"

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def fetch_new_pairs(query: str = "solana", limit: int = 20) -> List[Dict[str, Any]]:
    """Lightweight public scan. Returns normalized candidates."""
    try:
        # Simple search endpoint – public, no key
        r = requests.get(f"{DEXSCREENER_SEARCH}?q={query}", timeout=12)
        r.raise_for_status()
        data = r.json()
        pairs = data.get("pairs") or []
        return pairs[:limit]
    except Exception as e:
        print(f"[Scout] fetch error: {e}")
        return []


def normalize_candidate(pair: Dict[str, Any], chain_hint: str) -> Dict[str, Any] | None:
    try:
        base = pair.get("baseToken") or {}
        return {
            "chain": (pair.get("chainId") or chain_hint).lower(),
            "name": base.get("name") or "Unknown",
            "symbol": base.get("symbol") or "???",
            "address": base.get("address"),
            "price_usd": float(pair.get("priceUsd") or 0),
            "liquidity_usd": float((pair.get("liquidity") or {}).get("usd") or 0),
            "volume_1h": float((pair.get("volume") or {}).get("h1") or 0),
            "volume_24h": float((pair.get("volume") or {}).get("h24") or 0),
            "txns_1h": (pair.get("txns") or {}).get("h1") or {},
            "pair_address": pair.get("pairAddress"),
            "url": pair.get("url"),
            "age_hours": None,  # filled later if available
        }
    except Exception:
        return None


def run_scout(settings: dict) -> List[Dict[str, Any]]:
    """Main entry for Scout agent."""
    candidates = []
    # Solana first
    sol_pairs = fetch_new_pairs("solana meme")
    for p in sol_pairs:
        c = normalize_candidate(p, "solana")
        if c and c["address"]:
            candidates.append(c)

    # Base second
    base_pairs = fetch_new_pairs("base meme")
    for p in base_pairs:
        c = normalize_candidate(p, "base")
        if c and c["address"]:
            candidates.append(c)

    # Basic liquidity / volume filter
    min_liq = settings.get("scout", {}).get("min_liquidity_usd", 5000)
    min_vol = settings.get("scout", {}).get("min_volume_1h_usd", 3000)
    filtered = [
        c for c in candidates
        if c["liquidity_usd"] >= min_liq and c["volume_1h"] >= min_vol
    ]

    # Deduplicate by address
    seen = set()
    unique = []
    for c in filtered:
        if c["address"] not in seen:
            seen.add(c["address"])
            unique.append(c)

    top_n = settings.get("scout", {}).get("top_n_candidates", 15)
    return unique[:top_n]
