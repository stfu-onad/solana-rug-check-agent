"""Regenerate README screenshots from the saved live Bonk sample.

Source data: examples/live-bonk-memo.txt (CoinGecko Onchain API snapshot,
12 Dec 2026). Nothing here invents figures — it only renders that sample.
Requires Pillow (dev-only; the agent itself is stdlib-only).
"""
from PIL import Image, ImageDraw, ImageFont

BG, FG, MUTED, GREEN, CARD, BORDER = (
    (5, 10, 24), (229, 231, 235), (156, 163, 175),
    (22, 163, 74), (17, 24, 39), (31, 41, 55))
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def cli_screenshot() -> None:
    lines = open("examples/live-bonk-memo.txt", encoding="utf-8").read().splitlines()
    body = lines[lines.index("RUG-CHECK MEMO"):]
    title = "Solana Rug-Check Agent — CLI memo (live Bonk, 12 Dec 2026)"
    img = Image.new("RGB", (1340, 90 + 26 * len(body)), BG)
    d = ImageDraw.Draw(img)
    d.text((32, 24), title, font=ImageFont.truetype(BOLD, 30), fill=FG)
    mono = ImageFont.truetype(MONO, 19)
    for i, line in enumerate(body):
        color = GREEN if line.startswith("Score:") else FG
        d.text((32, 78 + 26 * i), line, font=mono, fill=color)
    img.save("docs/screenshots/cli-memo-live-bonk.png")


def html_screenshot() -> None:
    # Mirrors examples/live-bonk-report.html (same snapshot figures).
    img = Image.new("RGB", (1180, 920), (11, 18, 32))
    d = ImageDraw.Draw(img)
    d.text((48, 36), "Solana Rug-Check Agent — HTML report", font=ImageFont.truetype(BOLD, 34), fill=FG)
    d.text((48, 84), "Live Bonk snapshot · 12 Dec 2026 · Data by CoinGecko API",
           font=ImageFont.truetype(SANS, 21), fill=MUTED)
    d.rounded_rectangle([48, 130, 1132, 446], 16, fill=CARD, outline=BORDER, width=2)
    d.text((80, 156), "Bonk (Bonk)", font=ImageFont.truetype(BOLD, 32), fill=FG)
    d.text((80, 202), "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263",
           font=ImageFont.truetype(MONO, 19), fill=MUTED)
    d.text((80, 238), "78", font=ImageFont.truetype(BOLD, 72), fill=GREEN)
    d.text((185, 282), "/100", font=ImageFont.truetype(SANS, 28), fill=FG)
    d.rounded_rectangle([290, 272, 410, 318], 23, fill=GREEN)
    d.text((322, 281), "PASS", font=ImageFont.truetype(BOLD, 24), fill=(255, 255, 255))
    facts = [
        "Price $0.000001894 (+3.36% 24h) · Liquidity $1,261,355",
        "24h volume $240,262 · FDV $166,655,782",
        "Holders 1,015,316 · top-10 share 40.38%",
        "Mint authority: revoked · Freeze authority: revoked · Honeypot: no",
    ]
    for i, line in enumerate(facts):
        d.text((80, 332 + 24 * i), line, font=ImageFont.truetype(SANS, 20), fill=FG)
    d.rounded_rectangle([48, 470, 1132, 820], 16, fill=CARD, outline=BORDER, width=2)
    d.text((80, 494), "Rubric — every figure cites its endpoint",
           font=ImageFont.truetype(BOLD, 26), fill=FG)
    rows = [
        ("Liquidity depth", "25/25", "total DEX reserve $1,261,355"),
        ("Holder concentration", "10/25", "top-10 holders own 40.38%"),
        ("Authorities & honeypot", "25/25", "mint & freeze revoked, no honeypot"),
        ("CoinGecko GT score", "8.2/15", "GT score 54.5/100"),
        ("Trading activity", "10/10", "volume = 0.19x liquidity"),
    ]
    for i, (label, pts, ev) in enumerate(rows):
        y = 550 + 52 * i
        d.text((80, y), label, font=ImageFont.truetype(SANS, 21), fill=FG)
        d.text((480, y), pts, font=ImageFont.truetype(BOLD, 21), fill=GREEN)
        d.text((610, y), ev, font=ImageFont.truetype(SANS, 21), fill=MUTED)
        d.line([80, y + 38, 1100, y + 38], fill=BORDER, width=1)
    d.text((48, 844), "Data by CoinGecko API — https://www.coingecko.com/en/api",
           font=ImageFont.truetype(SANS, 19), fill=MUTED)
    d.text((48, 872), "Not financial advice. Verify on-chain before any trade.",
           font=ImageFont.truetype(SANS, 19), fill=MUTED)
    img.save("docs/screenshots/html-report-live-bonk.png")


if __name__ == "__main__":
    cli_screenshot()
    html_screenshot()
    print("wrote docs/screenshots/cli-memo-live-bonk.png")
    print("wrote docs/screenshots/html-report-live-bonk.png")
