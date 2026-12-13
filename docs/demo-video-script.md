# Demo video script (≤3 minutes)

Target runtime ~1:45. Record the terminal + HTML report, or use the rendered
MP4 prepared from these slides. Upload to YouTube/Loom/X (public link) and
paste the link into the Superteam submission.

| Time | On screen | Narration |
|---|---|---|
| 0:00 | Title: Solana Rug-Check Agent | "Every week, new Solana tokens launch, and most people check them by vibes. This agent checks them with data." |
| 0:10 | Problem bullets | "Give it any Solana token mint address. It pulls live CoinGecko onchain data and writes a due-diligence memo where every number cites the exact endpoint it came from." |
| 0:25 | Terminal: `python3 -m rugcheck --demo` | "No key? It still runs in a clearly labelled demo mode, so a judge can try it in ten seconds." |
| 0:40 | Live Bonk memo (78/100 PASS) | "Here is a live run on Bonk. Score 78 out of 100, verdict pass. Liquidity is deep and both authorities are revoked, but the top ten holders own about forty percent, so holder concentration only earns ten of twenty-five points." |
| 1:05 | Rubric table | "Five checks: liquidity depth, holder concentration, mint and freeze authority plus honeypot, the CoinGecko GT score, and trading activity sanity. A honeypot flag caps the score at ten, no matter what." |
| 1:25 | HTML report + JSON | "The same report renders as a standalone HTML page, or JSON for other agents. Trending Solana pools are included as market comparables." |
| 1:40 | Closing: repo + attribution | "Built for the CoinGecko by Superteam Long Tail hackathon, AI Agents track. Data by CoinGecko API. Not financial advice — verify on-chain before any trade." |

Commands shown on screen:

```bash
python3 -m rugcheck --demo
python3 -m rugcheck DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263 --html report.html
python3 -m rugcheck <MINT_ADDRESS> --json
```
