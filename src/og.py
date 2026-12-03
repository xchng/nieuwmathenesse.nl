"""Render the social preview images (Open Graph) from the hero skyline.

Writes public/og-nl.jpg, og-nl.webp, og-en.jpg, og-en.webp (1200x630).
JPEG is what the og:image tag points to: it is the one format every share
crawler (LinkedIn, WhatsApp, Facebook, Slack, X) reliably renders. The site
itself still uses no JPG/PNG.

Needs: pip install playwright pillow, plus a Chromium/Chrome. Run after changing
the skyline: python3 src/og.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import build  # noqa: E402
from PIL import Image  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

SUB = {"nl": "Glasbuurt &amp; Merwehaven: wonen, werken, plannen",
       "en": "Glasbuurt &amp; Merwehaven: living, working, plans"}


def page(lang: str) -> str:
    sky = build.SKYLINE.replace("{title}", "Nieuw-Mathenesse").replace('class="skyline"', 'width="1440" height="300"')
    font = (ROOT / "public/assets/fonts/archivo-var.woff2").as_uri()
    return f"""<!doctype html><html><head><style>
@font-face{{font-family:A;src:url({font});font-weight:100 900;font-stretch:62% 125%}}
body{{margin:0;width:1200px;height:630px;background:#12202a;overflow:hidden;position:relative;font-family:A}}
.e{{position:absolute;left:70px;top:92px;color:#e07a52;font-weight:700;letter-spacing:.14em;font-size:26px}}
h1{{position:absolute;left:66px;top:118px;margin:0;color:#f4f0e7;font-weight:800;font-stretch:75%;font-size:104px}}
.s{{position:absolute;left:70px;top:244px;color:#d9dfe3;font-size:31px}}
.u{{position:absolute;right:70px;bottom:26px;color:#7fb8a6;font-weight:700;font-size:24px}}
svg{{position:absolute;left:-120px;top:330px}}
</style></head><body><div class="e">SCHIEDAM &amp; ROTTERDAM</div><h1>NIEUW-MATHENESSE</h1>
<div class="s">{SUB[lang]}</div>{sky}<div class="u">nieuwmathenesse.nl</div></body></html>"""


def main(chrome: str | None = None) -> None:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome, args=["--allow-file-access-from-files"]) if chrome else p.chromium.launch()
        for lang in ("nl", "en"):
            tmp = ROOT / f".og-{lang}.html"
            tmp.write_text(page(lang), encoding="utf-8")
            pg = b.new_page(viewport={"width": 1200, "height": 630})
            pg.goto(tmp.as_uri()); pg.wait_for_timeout(500)
            png = ROOT / f".og-{lang}.png"
            pg.screenshot(path=str(png))
            im = Image.open(png).convert("RGB")
            im.save(ROOT / "public" / f"og-{lang}.jpg", "JPEG", quality=86, optimize=True, progressive=True)
            im.save(ROOT / "public" / f"og-{lang}.webp", "WEBP", quality=88)
            tmp.unlink(); png.unlink()
        b.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
