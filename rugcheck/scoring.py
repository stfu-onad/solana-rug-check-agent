"""Transparent 0-100 rug-risk rubric. Every sub-score cites the figure and the
CoinGecko endpoint it came from; no number is invented by the agent.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Check:
    label: str
    points: float
    max_points: float
    evidence: str
    source: str


@dataclass
class Report:
    address: str
    mode: str
    name: str = "?"
    symbol: str = "?"
    score: float = 0.0
    verdict: str = "review"
    checks: list[Check] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)
    facts: dict = field(default_factory=dict)
    comparables: list[dict] = field(default_factory=list)


def _f(value, default=0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def score_token(address: str, mode: str, token: dict, info: dict,
                holders: dict, trending: dict) -> Report:
    t = token.get("data", {}).get("attributes", {})
    pools = [p.get("attributes", {}) for p in token.get("included", [])]
    pool = pools[0] if pools else {}
    i = info.get("data", {}).get("attributes", {})
    holder_rows = holders.get("data", {}).get("attributes", {}).get("holders", [])

    r = Report(address=address, mode=mode,
               name=t.get("name") or i.get("name") or "?",
               symbol=t.get("symbol") or i.get("symbol") or "?")

    price = _f(t.get("price_usd"))
    liquidity = _f(t.get("total_reserve_in_usd")) or _f(pool.get("reserve_in_usd"))
    volume24 = _f((t.get("volume_usd") or {}).get("h24"))
    change24 = _f((t.get("price_change_percentage") or {}).get("h24")) or \
        _f((pool.get("price_change_percentage") or {}).get("h24"))
    gt_score = _f(i.get("gt_score"), -1)
    holder_count = int(_f((i.get("holders") or {}).get("count")))
    top10 = sum(_f(h.get("percentage")) for h in holder_rows[:10])
    if not top10:
        top10 = _f(((i.get("holders") or {}).get("distribution_percentage") or {}).get("top_10"))
    # Live API: authority is "no" when revoked, an address when active;
    # is_honeypot may be true/false/"unknown".
    def _authority(v):
        return v if v and str(v).lower() not in ("no", "false", "none") else None
    mint_auth = _authority(i.get("mint_authority"))
    freeze_auth = _authority(i.get("freeze_authority"))
    honeypot = i.get("is_honeypot") is True or str(i.get("is_honeypot")).lower() == "yes"

    r.facts = {
        "price_usd": price, "liquidity_usd": liquidity, "volume_24h_usd": volume24,
        "price_change_24h_pct": change24, "fdv_usd": _f(t.get("fdv_usd")),
        "market_cap_usd": _f(t.get("market_cap_usd")), "gt_score": gt_score,
        "holder_count": holder_count, "top10_holder_pct": round(top10, 2),
        "mint_authority": mint_auth, "freeze_authority": freeze_auth,
        "is_honeypot": honeypot, "top_pool": pool.get("name"),
        "pool_created_at": pool.get("pool_created_at"),
    }

    src_token = "GET /onchain/networks/solana/tokens/{address}?include=top_pools"
    src_info = "GET /onchain/networks/solana/tokens/{address}/info"
    src_holders = "GET /onchain/networks/solana/tokens/{address}/top_holders"

    # 1. Liquidity depth (25)
    pts = 25 if liquidity >= 500_000 else 18 if liquidity >= 100_000 else \
        10 if liquidity >= 25_000 else 4 if liquidity >= 5_000 else 0
    r.checks.append(Check("Liquidity depth", pts, 25,
                          f"total DEX reserve ${liquidity:,.0f}", src_token))
    if liquidity < 25_000:
        r.flags.append(f"Thin liquidity: ${liquidity:,.0f} total reserve")

    # 2. Holder concentration (25)
    pts = 25 if 0 < top10 <= 20 else 18 if top10 <= 35 else 10 if top10 <= 50 else \
        4 if top10 <= 70 else 0
    r.checks.append(Check("Holder concentration", pts, 25,
                          f"top-10 holders own {top10:.2f}% across {holder_count:,} holders",
                          src_holders))
    if top10 > 50:
        r.flags.append(f"Top-10 holders control {top10:.1f}% of supply")

    # 3. Authorities & honeypot (25)
    pts, notes = 25, []
    if mint_auth:
        pts -= 12; notes.append(f"mint authority active ({mint_auth})")
        r.flags.append("Mint authority still active — supply can be inflated")
    if freeze_auth:
        pts -= 8; notes.append(f"freeze authority active ({freeze_auth})")
        r.flags.append("Freeze authority still active — balances can be frozen")
    if honeypot:
        pts = 0; notes.append("flagged as honeypot")
        r.flags.append("Honeypot flag set by CoinGecko")
    r.checks.append(Check("Authorities & honeypot", max(pts, 0), 25,
                          "; ".join(notes) or "mint & freeze authority revoked, no honeypot flag",
                          src_info))

    # 4. GT trust score (15)
    pts = round(gt_score / 100 * 15, 1) if gt_score >= 0 else 0
    r.checks.append(Check("CoinGecko GT score", pts, 15,
                          f"GT score {gt_score:.1f}/100" if gt_score >= 0 else "GT score unavailable",
                          src_info))

    # 5. Trading activity sanity (10): volume vs liquidity
    ratio = volume24 / liquidity if liquidity else 0
    pts = 10 if 0.02 <= ratio <= 2 else 6 if ratio <= 5 else 2 if ratio > 0 else 0
    r.checks.append(Check("Trading activity", pts, 10,
                          f"24h volume ${volume24:,.0f} = {ratio:.2f}x liquidity, "
                          f"price {change24:+.2f}% 24h", src_token))
    if ratio > 5:
        r.flags.append(f"24h volume is {ratio:.1f}x liquidity — possible wash trading")

    r.score = round(sum(c.points for c in r.checks), 1)
    if honeypot:
        r.score = min(r.score, 10)
    if liquidity < 5_000 and top10 > 50:
        r.score = min(r.score, 39)  # thin pool + insider-controlled supply
    r.verdict = "pass" if r.score >= 70 else "review" if r.score >= 40 else "avoid"

    for p in trending.get("data", [])[:3]:
        a = p.get("attributes", {})
        r.comparables.append({
            "pool": a.get("name"),
            "reserve_usd": _f(a.get("reserve_in_usd")),
            "volume_24h_usd": _f((a.get("volume_usd") or {}).get("h24")),
            "source": "GET /onchain/networks/solana/trending_pools",
        })
    return r
