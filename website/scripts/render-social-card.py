"""Render the SLAY 1200×630 social card from repository-owned artwork.

Run with Playwright Chromium installed:
  python website/scripts/render-social-card.py
Optionally set SLAY_CHROMIUM to a trusted local Chromium executable.
"""
from base64 import b64encode
from pathlib import Path
import os

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / "website/public"


def data_url(path: Path, mime: str) -> str:
    data = b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


font = data_url(PUBLIC / "fonts/zalando.woff2", "font/woff2")
logo = data_url(ROOT / "docs/assets/slay-wordmark-dark.svg", "image/svg+xml")

html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><style>
@font-face{{font-family:Zalando;src:url('{font}') format('woff2');font-weight:200 900}}
*{{box-sizing:border-box}}
body{{margin:0;width:1200px;height:630px;background:#100e11;color:#F5E9DE;font-family:Zalando,sans-serif}}
.card{{position:relative;width:1200px;height:630px;overflow:hidden;background:radial-gradient(ellipse at 72% 4%,#40202b 0%,transparent 57%),radial-gradient(ellipse at 20% 100%,#2a151b 0%,transparent 54%),#100e11}}
.slash{{position:absolute;inset:-400px -200px;transform:rotate(-30deg);background:linear-gradient(180deg,transparent 46.5%,rgba(240,74,85,.035) 47%,rgba(240,74,85,.17) 49.4%,#a51d35 49.85%,#ec5563 50%,rgba(165,29,53,.36) 50.15%,rgba(165,29,53,.04) 50.6%,transparent 52%);mask-image:radial-gradient(ellipse at center,transparent 10%,rgba(0,0,0,.3) 22%,#000 69%);opacity:.85}}
.grain{{position:absolute;inset:0;opacity:.15;mix-blend-mode:soft-light;pointer-events:none}}
.vignette{{position:absolute;inset:0;background:radial-gradient(ellipse 60% 55% at center,rgba(16,14,17,.65) 0%,rgba(16,14,17,.44) 45%,transparent 75%),linear-gradient(90deg,rgba(10,9,11,.35),transparent 30%,transparent 70%,rgba(10,9,11,.35))}}
.identity{{position:absolute;left:0;right:0;top:212px;display:flex;flex-direction:column;align-items:center}}
.logo{{display:block;width:596px;height:auto;filter:drop-shadow(0 12px 24px rgba(0,0,0,.45))}}
.tagline{{margin:36px 0 0;font:400 27px/1.3 Zalando;letter-spacing:.005em;color:#C7B6B2}}
</style></head><body><div class="card"><div class="slash"></div>
<svg class="grain" viewBox="0 0 1200 630" aria-hidden="true"><filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".74" numOctaves="3" stitchTiles="stitch"/></filter><rect width="1200" height="630" filter="url(#grain)"/></svg>
<div class="vignette"></div>
<div class="identity"><img src="{logo}" class="logo" alt="SLAY"><p class="tagline">Reclaim space on your terms.</p></div>
</div></body></html>"""

with sync_playwright() as pw:
    chromium = os.environ.get("SLAY_CHROMIUM")
    with pw.chromium.launch(executable_path=chromium, args=["--no-sandbox"]) as browser:
        page = browser.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        page.set_content(html, wait_until="load")
        page.evaluate("document.fonts.ready")
        assert page.evaluate("document.fonts.check('400 27px Zalando')")
        assert page.locator("img").evaluate_all("imgs=>imgs.every(i=>i.complete&&i.naturalWidth>0)")
        page.screenshot(path=str(PUBLIC / "assets/social-card.jpg"), type="jpeg", quality=96)
