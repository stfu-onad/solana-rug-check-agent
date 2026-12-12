"""Bundled DEMO data. Shape mirrors the CoinGecko Onchain API responses so the
agent runs end-to-end without an API key. Every figure here is illustrative
sample data — the memo and UI label it DEMO, never as live market data.
"""

DEMO_ADDRESS = "DeMo111111111111111111111111111111111111111"


def token(address: str) -> dict:
    return {
        "data": {
            "id": f"solana_{address}",
            "type": "token",
            "attributes": {
                "address": address,
                "name": "Demo Token",
                "symbol": "DEMO",
                "decimals": 6,
                "price_usd": "0.004213",
                "fdv_usd": "4213000",
                "market_cap_usd": "3980000",
                "total_reserve_in_usd": "612450.75",
                "volume_usd": {"h24": "184230.10"},
                "price_change_percentage": {"h24": "6.42"},
            },
            "relationships": {"top_pools": {"data": [{"id": "solana_demopool1", "type": "pool"}]}},
        },
        "included": [
            {
                "id": "solana_demopool1",
                "type": "pool",
                "attributes": {
                    "name": "DEMO / SOL",
                    "address": "demopool1",
                    "reserve_in_usd": "612450.75",
                    "pool_created_at": "2026-08-14T09:30:00Z",
                    "volume_usd": {"h24": "184230.10"},
                    "price_change_percentage": {"h24": "6.42"},
                    "transactions": {"h24": {"buys": 812, "sells": 764}},
                },
            }
        ],
    }


def token_info(address: str) -> dict:
    return {
        "data": {
            "id": f"solana_{address}",
            "type": "token_info",
            "attributes": {
                "address": address,
                "name": "Demo Token",
                "symbol": "DEMO",
                "gt_score": 78.4,
                "holders": {"count": 12480, "distribution_percentage": {"top_10": "18.62"}},
                "mint_authority": None,
                "freeze_authority": None,
                "is_honeypot": False,
            },
        }
    }


def top_holders(address: str) -> dict:
    pcts = [4.81, 3.12, 2.47, 1.98, 1.64, 1.31, 1.08, 0.92, 0.74, 0.55]
    return {
        "data": {
            "id": f"solana_{address}",
            "type": "top_holders",
            "attributes": {
                "holders": [
                    {"rank": i + 1, "address": f"DemoHolder{i+1:02d}111111111111111111111111",
                     "percentage": str(p)}
                    for i, p in enumerate(pcts)
                ]
            },
        }
    }


def trending_pools() -> dict:
    rows = [
        ("ALPHA / SOL", "1284000", "93210"),
        ("BETA / USDC", "764300", "51240"),
        ("GAMMA / SOL", "291800", "22075"),
    ]
    return {
        "data": [
            {"id": f"solana_trend{i}", "type": "pool",
             "attributes": {"name": n, "reserve_in_usd": r, "volume_usd": {"h24": v}}}
            for i, (n, r, v) in enumerate(rows)
        ]
    }
