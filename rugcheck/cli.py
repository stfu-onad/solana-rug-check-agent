"""CLI: python3 -m rugcheck <solana-token-address> [--demo] [--json] [--html out.html]"""
from __future__ import annotations

import argparse
import re
import sys

from .coingecko import CoinGeckoClient, CoinGeckoError
from .memo import to_html, to_json, to_text
from .scoring import score_token

BASE58 = re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$")


def run(address: str, demo: bool = False):
    client = CoinGeckoClient(demo=demo)
    return score_token(
        address, client.mode,
        client.token(address), client.token_info(address),
        client.top_holders(address), client.trending_pools(),
    )


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="rugcheck",
                                description="Solana token due-diligence memo from CoinGecko data")
    p.add_argument("address", nargs="?", default="DeMo111111111111111111111111111111111111111",
                   help="Solana token mint address (default: demo token)")
    p.add_argument("--demo", action="store_true",
                   help="use bundled DEMO sample data (default when no COINGECKO_API_KEY)")
    p.add_argument("--json", action="store_true", help="output JSON instead of text memo")
    p.add_argument("--html", metavar="FILE", help="also write a standalone HTML report")
    args = p.parse_args(argv)

    if not BASE58.match(args.address):
        print("error: not a valid Solana base58 address (32-44 chars)", file=sys.stderr)
        return 2
    try:
        report = run(args.address, demo=args.demo)
    except CoinGeckoError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(to_json(report) if args.json else to_text(report))
    if args.html:
        with open(args.html, "w", encoding="utf-8") as fh:
            fh.write(to_html(report))
        print(f"\nHTML report written to {args.html}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
