"""Render the SLAY 1200×630 social card from repository-owned artwork.

Run with Playwright Chromium installed:
  python website/scripts/render-social-card.py
Optionally set SLAY_CHROMIUM to a trusted local Chromium executable.
"""
from base64 import b64encode
from pathlib import Path
import os

from playwright.sync_api import sync_playwright

PUBLIC = Path(__file__).resolve().parents[1] / "public"


def data_url(path: str, mime: str) -> str:
    data = b64encode((PUBLIC / path).read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


font = data_url("fonts/zalando.woff2", "font/woff2")
mono = data_url("fonts/ubuntu.woff2", "font/woff2")
logo = data_url("assets/wordmark.svg", "image/svg+xml")
terminal = data_url("assets/terminal.svg", "image/svg+xml")

html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><style>
@font-face{{font-family:Zalando;src:url('{font}') format('woff2');font-weight:200 900}}
@font-face{{font-family:Ubuntu;src:url('{mono}') format('woff2');font-weight:400 700}}
*{{box-sizing:border-box}}body{{margin:0;width:1200px;height:630px;background:#fff;color:#171419;font-family:Zalando,sans-serif}}
.card{{position:relative;width:1200px;height:630px;overflow:hidden;border:1px solid #E3DAD4}}
.ribbon{{height:8px;background:#A51D35}}
.left{{position:absolute;left:54px;top:48px;width:484px}}
.logo{{width:198px;height:auto;display:block}}
.eyebrow{{font:500 17px/1 Zalando;letter-spacing:.07em;text-transform:uppercase;color:#A51D35;margin:55px 0 22px}}
h1{{margin:0;font:600 55px/1.015 Zalando;letter-spacing:-.052em}}
h1 span{{color:#A51D35}}
.lede{{font:400 23px/1.4 Zalando;color:#685F60;margin-top:24px;max-width:420px;letter-spacing:-.015em}}
.right{{position:absolute;right:43px;top:150px;width:566px;}}
.window{{position:relative;padding:9px;border:1px solid #493139;border-radius:17px;background:#171419;box-shadow:0 24px 48px rgba(23,20,25,.14)}}
.terminal{{display:block;width:100%;height:auto;border-radius:9px;}}
.tag{{display:inline-flex;align-items:center;gap:8px;margin-bottom:13px;color:#685F60;font:500 18px/1.2 Zalando}}
.dot{{display:inline-block;width:8px;height:8px;border-radius:50%;background:#A51D35}}
.caption{{margin:14px 0 0;color:#685F60;font:400 16px/1.3 Zalando}}
.grid{{position:absolute;right:0;top:9px;width:665px;height:135px;background-image:radial-gradient(#DEC5CA 1.2px,transparent 1.5px);background-size:16px 16px;mask-image:linear-gradient(90deg,transparent,#000 85%);opacity:.62}}
.footer{{position:absolute;bottom:0;left:0;width:100%;height:74px;display:flex;align-items:center;justify-content:space-between;padding:0 54px;background:#171419;color:#f5e9de;border-top:4px solid #A51D35;font:500 18px/1.2 Zalando}}
.footer strong{{font-weight:600;color:#fff}}
.footer code{{font:400 18px Ubuntu,monospace;color:#fff}}
</style></head><body><div class="card"><div class="ribbon"></div><div class="grid"></div>
<div class="left"><img class="logo" src="{logo}" alt="SLAY"><div class="eyebrow">Native developer cleanup</div>
<h1>Find what takes<br>up space.<br><span>Keep what matters.</span></h1><p class="lede">Scan development folders.<br>Review what you can reclaim.</p></div>
<div class="right"><div class="tag"><span class="dot"></span> Real terminal · dry run</div><div class="window"><img class="terminal" src="{terminal}" alt="Actual SLAY terminal dry-run capture"></div><p class="caption">Built in Blood. Runs locally. Open source.</p></div>
<div class="footer"><code>npx ThunderKhan/slay install</code><strong>slay-cli.vercel.app</strong></div>
</div></body></html>"""

with sync_playwright() as pw:
    chromium = os.environ.get("SLAY_CHROMIUM")
    with pw.chromium.launch(executable_path=chromium, args=["--no-sandbox"]) as browser:
        page = browser.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        page.set_content(html, wait_until="load")
        page.evaluate("document.fonts.ready")
        assert page.evaluate("document.fonts.check('600 55px Zalando')")
        assert page.locator("img").evaluate_all("imgs=>imgs.every(i=>i.complete&&i.naturalWidth>0)")
        page.screenshot(path=str(PUBLIC / "assets/social-card.png"))
