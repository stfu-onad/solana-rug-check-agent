"""CoinGecko Onchain API client (Solana network).

Live mode:  https://pro-api.coingecko.com/api/v3  + header x-cg-pro-api-key
            (key read from env COINGECKO_API_KEY, never hardcoded/committed)
Demo mode:  bundled sample data, clearly labelled DEMO — not live data.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from . import mock_data

BASE_URL = "https://pro-api.coingecko.com/api/v3"
NETWORK = "solana"


class CoinGeckoError(RuntimeError):
    pass


def _key_from_dotenv(path: str = ".env") -> str:
    """Read COINGECKO_API_KEY from a local .env (setup step in the README).

    Only that one variable is read; placeholders from .env.example are
    ignored so a copied-but-unedited file still runs in demo mode.
    """
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line.startswith("COINGECKO_API_KEY="):
                    value = line.split("=", 1)[1].strip().strip("'\"")
                    if value and "your" not in value.lower() and "<" not in value:
                        return value
    except OSError:
        pass
    return ""


class CoinGeckoClient:
    def __init__(self, api_key: str | None = None, demo: bool = False):
        key = api_key or os.environ.get("COINGECKO_API_KEY") or _key_from_dotenv()
        self.demo = demo or not key
        self.api_key = key

    @property
    def mode(self) -> str:
        return "demo" if self.demo else "live"

    def _get(self, path: str) -> dict:
        req = urllib.request.Request(
            f"{BASE_URL}{path}",
            headers={"x-cg-pro-api-key": self.api_key, "accept": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            raise CoinGeckoError(f"CoinGecko HTTP {e.code} on {path}") from e
        except urllib.error.URLError as e:
            raise CoinGeckoError(f"CoinGecko request failed on {path}: {e.reason}") from e

    # --- endpoints (docs.coingecko.com, Onchain API, network id: solana) ---
    def token(self, address: str) -> dict:
        """GET /onchain/networks/solana/tokens/{address}?include=top_pools"""
        if self.demo:
            return mock_data.token(address)
        return self._get(f"/onchain/networks/{NETWORK}/tokens/{address}?include=top_pools")

    def token_info(self, address: str) -> dict:
        """GET /onchain/networks/solana/tokens/{address}/info
        GT score, holders, mint/freeze authority, honeypot flag."""
        if self.demo:
            return mock_data.token_info(address)
        return self._get(f"/onchain/networks/{NETWORK}/tokens/{address}/info")

    def top_holders(self, address: str, holders: int = 10) -> dict:
        """GET /onchain/networks/solana/tokens/{address}/top_holders (Analyst+)"""
        if self.demo:
            return mock_data.top_holders(address)
        return self._get(
            f"/onchain/networks/{NETWORK}/tokens/{address}/top_holders?holders={holders}"
        )

    def trending_pools(self) -> dict:
        """GET /onchain/networks/solana/trending_pools — market comparables."""
        if self.demo:
            return mock_data.trending_pools()
        return self._get(f"/onchain/networks/{NETWORK}/trending_pools")
