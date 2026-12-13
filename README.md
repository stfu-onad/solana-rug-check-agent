# 🛡 Solana Rug-Check Agent

**Token due-diligence agent for Solana.** Give it a token mint address; it pulls
live CoinGecko onchain data, scores rug risk 0–100 with a transparent rubric,
and writes a short memo where **every figure cites the exact CoinGecko endpoint
it came from** — no invented numbers.

> Built during the **CoinGecko × Superteam "Long Tail" hackathon, AI Agents
> track** (build window 1–15 Dec 2026). New project, built from scratch.

![CLI memo (live Bonk snapshot, 12 Dec 2026)](docs/screenshots/cli-memo-live-bonk.png)

![HTML report (live Bonk snapshot, 12 Dec 2026)](docs/screenshots/html-report-live-bonk.png)

![CLI memo (demo data, no key needed)](docs/screenshots/cli-memo-demo.png)

## What it checks

| Check | Weight | Signal |
|---|---|---|
| Liquidity depth | 25 | total DEX reserve (USD) |
| Holder concentration | 25 | top-10 holder share of supply |
| Authorities & honeypot | 25 | mint authority, freeze authority, honeypot flag |
| CoinGecko GT score | 15 | GeckoTerminal trust score |
| Trading activity | 10 | 24h volume vs liquidity (wash-trading sanity) |

Score → verdict: **≥70 pass · 40–69 review · <40 avoid**. Hard caps: a honeypot
flag caps the score at 10; thin liquidity (<$5k) plus insider-controlled supply
(top-10 >50%) caps it at 39. The memo also lists trending Solana pools as
market comparables and explicit red flags.

## Setup

Requirements: Python 3.10+ (standard library only, no dependencies).

```bash
git clone https://github.com/stfu-onad/solana-rug-check-agent.git
cd solana-rug-check-agent
cp .env.example .env   # add your COINGECKO_API_KEY (never commit it)
python3 -m rugcheck --demo   # works immediately, no key needed
```

The key is read from the `COINGECKO_API_KEY` environment variable or from a
local `.env` file (see `.env.example`). No key yet? It still runs: without a
key (or with `--demo`) the agent uses bundled sample data that mirrors the API
response shapes, and every output is clearly labelled **DEMO DATA — not live**.

A live sample run against Bonk (12 Dec 2026 snapshot, score 78/100 PASS) is in
[`examples/live-bonk-memo.txt`](examples/live-bonk-memo.txt) with its HTML
report in [`examples/live-bonk-report.html`](examples/live-bonk-report.html).
Demo video script: [`docs/demo-video-script.md`](docs/demo-video-script.md).

## Usage

```bash
# Demo mode (no key needed)
python3 -m rugcheck --demo

# Live: any Solana token mint address
python3 -m rugcheck <MINT_ADDRESS>

# Machine-readable output for other agents
python3 -m rugcheck <MINT_ADDRESS> --json

# Standalone HTML report (open in any browser; demo/index.html is a sample)
python3 -m rugcheck <MINT_ADDRESS> --html report.html

# Tests
python3 -m unittest discover -s tests
```

Example memo (demo data):

```
RUG-CHECK MEMO [DEMO DATA — sample figures, not live]
Demo Token (DEMO) — DeMo111111111111111111111111111111111111111
Score: 97/100   Verdict: PASS
...
Rubric (every figure cites its CoinGecko endpoint):
  [25/25] Liquidity depth: total DEX reserve $612,451
        source: GET /onchain/networks/solana/tokens/{address}?include=top_pools
```

## How CoinGecko API is used

CoinGecko onchain data is the core of the product — the score, the memo and the
HTML report are computed entirely from these calls
(base `https://pro-api.coingecko.com/api/v3`, header `x-cg-pro-api-key`):

| Endpoint | What it provides | Used for |
|---|---|---|
| `GET /onchain/networks/solana/tokens/{address}?include=top_pools` | price, FDV, market cap, total reserve, 24h volume/change, top pools | liquidity + trading-activity checks |
| `GET /onchain/networks/solana/tokens/{address}/info` | GT score, holder count, mint/freeze authority, honeypot flag | authority + GT-score checks |
| `GET /onchain/networks/solana/tokens/{address}/top_holders` | largest holders and their % (Analyst plan+) | holder-concentration check |
| `GET /onchain/networks/solana/trending_pools` | trending Solana pools | market comparables in the memo |

The API key is read only from the `COINGECKO_API_KEY` environment variable or a local `.env`
(see `.env.example`); it is never hardcoded or committed.

**Attribution:** Data by [CoinGecko API](https://www.coingecko.com/en/api) —
shown in the CLI memo, JSON output and HTML report, per CoinGecko's
attribution guide.

## How Solana is used

Every check targets a **Solana SPL / Token-2022 mint address** (validated as
base58, 32–44 chars) on Solana mainnet via CoinGecko's `solana` network:
DEX pool liquidity (Raydium/Orca/Meteora pools aggregated by CoinGecko),
holder distribution, and the Solana-specific mint/freeze authority flags that
decide whether supply can be inflated or balances frozen after launch. The
agent is read-only — it never signs transactions or moves funds.

## Project layout

```
rugcheck/
  coingecko.py   # CoinGecko Onchain API client (live + demo modes)
  mock_data.py   # bundled DEMO sample data (API-shaped, clearly labelled)
  scoring.py     # transparent 0-100 rubric with per-figure sources
  memo.py        # text / JSON / HTML report rendering + attribution
  cli.py         # command-line interface
demo/index.html  # generated sample HTML report (demo data)
examples/        # live sample output (Bonk, 12 Dec 2026 snapshot)
tests/           # unit tests for the rubric
docs/screenshots/  # README screenshots (scripts/make_screenshots.py)
```

## Disclaimer

Not financial advice. Scores are a screening aid from public market data;
always verify on-chain before any trade.

## License

MIT — see [LICENSE](LICENSE).
