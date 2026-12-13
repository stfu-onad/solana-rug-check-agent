"""Render a Report as a text memo or a standalone HTML page."""
from __future__ import annotations

import html
import json

from .scoring import Report

ATTRIBUTION = "Data by CoinGecko API — https://www.coingecko.com/en/api"


def fmt_price(price: float) -> str:
    """Human price: never scientific notation (memecoins trade at 1e-6)."""
    if not price:
        return "0"
    if price >= 1:
        return f"{price:,.4f}".rstrip("0").rstrip(".")
    if price >= 0.01:
        return f"{price:.4f}".rstrip("0").rstrip(".")
    # Small prices: enough decimals to show ~4 significant figures.
    import math
    decimals = min(12, max(6, -math.floor(math.log10(price)) + 3))
    return f"{price:.{decimals}f}".rstrip("0").rstrip(".")


def _demo_banner(r: Report) -> str:
    return " [DEMO DATA — sample figures, not live]" if r.mode == "demo" else ""


def to_text(r: Report) -> str:
    f = r.facts
    lines = [
        f"RUG-CHECK MEMO{_demo_banner(r)}",
        f"{r.name} ({r.symbol}) — {r.address}",
        f"Score: {r.score:.0f}/100   Verdict: {r.verdict.upper()}",
        "",
        f"Price ${fmt_price(f['price_usd'])} ({f['price_change_24h_pct']:+.2f}% 24h) · "
        f"Liquidity ${f['liquidity_usd']:,.0f} · 24h volume ${f['volume_24h_usd']:,.0f} · "
        f"FDV ${f['fdv_usd']:,.0f}",
        f"Top pool: {f['top_pool']} (created {f['pool_created_at']})",
        f"Holders: {f['holder_count']:,} · top-10 share {f['top10_holder_pct']:.2f}%",
        f"Mint authority: {f['mint_authority'] or 'revoked'} · "
        f"Freeze authority: {f['freeze_authority'] or 'revoked'} · "
        f"Honeypot: {'YES' if f['is_honeypot'] else 'no'}",
        "",
        "Rubric (every figure cites its CoinGecko endpoint):",
    ]
    for c in r.checks:
        lines.append(f"  [{c.points:g}/{c.max_points:g}] {c.label}: {c.evidence}")
        lines.append(f"        source: {c.source}")
    if r.flags:
        lines += ["", "Red flags:"] + [f"  ! {x}" for x in r.flags]
    if r.comparables:
        lines += ["", "Trending Solana comparables (context, not endorsement):"]
        for c in r.comparables:
            lines.append(f"  {c['pool']}: reserve ${c['reserve_usd']:,.0f}, "
                         f"24h volume ${c['volume_24h_usd']:,.0f}  [{c['source']}]")
    lines += ["", ATTRIBUTION,
              "Not financial advice. Verify on-chain before any trade."]
    return "\n".join(lines)


def to_json(r: Report) -> str:
    return json.dumps({
        "address": r.address, "mode": r.mode, "name": r.name, "symbol": r.symbol,
        "score": r.score, "verdict": r.verdict, "facts": r.facts,
        "checks": [vars(c) for c in r.checks], "flags": r.flags,
        "comparables": r.comparables, "attribution": ATTRIBUTION,
    }, indent=2)


def to_html(r: Report) -> str:
    f = r.facts
    color = {"pass": "#16a34a", "review": "#d97706", "avoid": "#dc2626"}[r.verdict]
    checks = "".join(
        f"<tr><td>{html.escape(c.label)}</td><td>{c.points:g}/{c.max_points:g}</td>"
        f"<td>{html.escape(c.evidence)}<br><small>{html.escape(c.source)}</small></td></tr>"
        for c in r.checks)
    flags = "".join(f"<li>⚠ {html.escape(x)}</li>" for x in r.flags) or "<li>None</li>"
    comps = "".join(
        f"<tr><td>{html.escape(str(c['pool']))}</td><td>${c['reserve_usd']:,.0f}</td>"
        f"<td>${c['volume_24h_usd']:,.0f}</td></tr>" for c in r.comparables)
    demo = ('<p class="demo">DEMO DATA — sample figures, not live market data. '
            'Set COINGECKO_API_KEY for live CoinGecko data.</p>') if r.mode == "demo" else ""
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rug-Check — {html.escape(r.symbol)}</title>
<style>
body{{font-family:system-ui,sans-serif;max-width:820px;margin:2rem auto;padding:0 1rem;
background:#0b1220;color:#e5e7eb}} .card{{background:#111827;border:1px solid #1f2937;
border-radius:14px;padding:1.25rem;margin:1rem 0}} .score{{font-size:3rem;font-weight:800;
color:{color}}} .verdict{{display:inline-block;padding:.2rem .8rem;border-radius:999px;
background:{color};color:#fff;font-weight:700;text-transform:uppercase}}
table{{width:100%;border-collapse:collapse}} td,th{{padding:.45rem;border-bottom:1px solid #1f2937;
text-align:left;vertical-align:top}} small{{color:#9ca3af}} .demo{{background:#78350f;color:#fde68a;
padding:.6rem .9rem;border-radius:8px;font-weight:600}} code{{word-break:break-all}}
</style></head><body>
<h1>🛡 Solana Rug-Check Agent</h1>{demo}
<div class="card"><h2>{html.escape(r.name)} ({html.escape(r.symbol)})</h2>
<code>{html.escape(r.address)}</code>
<p><span class="score">{r.score:.0f}</span>/100 &nbsp;<span class="verdict">{r.verdict}</span></p>
<p>Price ${fmt_price(f['price_usd'])} ({f['price_change_24h_pct']:+.2f}% 24h) ·
Liquidity ${f['liquidity_usd']:,.0f} · 24h volume ${f['volume_24h_usd']:,.0f} ·
FDV ${f['fdv_usd']:,.0f}<br>
Top pool {html.escape(str(f['top_pool']))} (created {html.escape(str(f['pool_created_at']))}) ·
Holders {f['holder_count']:,} · top-10 share {f['top10_holder_pct']:.2f}%<br>
Mint authority: {html.escape(str(f['mint_authority'] or 'revoked'))} ·
Freeze authority: {html.escape(str(f['freeze_authority'] or 'revoked'))} ·
Honeypot: {'YES' if f['is_honeypot'] else 'no'}</p></div>
<div class="card"><h3>Rubric — every figure cites its endpoint</h3>
<table><tr><th>Check</th><th>Points</th><th>Evidence</th></tr>{checks}</table></div>
<div class="card"><h3>Red flags</h3><ul>{flags}</ul></div>
<div class="card"><h3>Trending Solana comparables</h3>
<table><tr><th>Pool</th><th>Reserve</th><th>24h volume</th></tr>{comps}</table>
<small>Source: GET /onchain/networks/solana/trending_pools</small></div>
<p><small>{ATTRIBUTION}<br>Not financial advice. Verify on-chain before any trade.</small></p>
</body></html>"""
