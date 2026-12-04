#!/usr/bin/env python3
"""Build nieuwmathenesse.nl (NL + EN) into ../public.

Usage: python3 src/build.py
All copy lives in CONTENT below. Edit, rebuild, commit, then `git pull` on the VPS.
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
DOMAIN = "https://nieuwmathenesse.nl"
EMAIL = "info@nieuwmathenesse.nl"
UPDATED_ISO = "2026-12-04"  # bump when content changes
# Videos for the "Beelden" section: (YouTube id, NL title, EN title, channel, duration, year, NL note, EN note)
GALLERY = [
    ("DObR6KAZHb8", "Maak kennis met: Merwehaven in M4H", "Meet Merwehaven in M4H", "Wonen in Rotterdam (gemeente Rotterdam)", "2:13", "2023",
     "Hoe de voormalige fruithaven een woonwijk wordt, met horeca, cultuur en maakindustrie.",
     "How the former fruit harbour becomes a residential district, with food and drink, culture and makers (in Dutch)."),
    ("omE6eQwOjJM", "Kennismaking eerste bewoners Glasfabriek", "First residents of the Glasfabriek meet", "Schiedam JW TV", "5:14", "2026",
     "Bijeenkomst van de kopers van de eerste fase; de woningen moeten in september 2027 klaar zijn.",
     "Meeting of the buyers of the first phase (in Dutch); the homes are due to be ready in September 2027."),
    ("LNoQO1YY0uI", "Monumentaal Schiedam: de Glasfabriek", "Monumental Schiedam: the Glasfabriek", "Twee", "11:03", "2022",
     "Rondgang door de fabriek tijdens Open Monumentendag, voor de transformatie begon.",
     "A walk through the factory on Heritage Day, before the transformation started (in Dutch)."),
    ("gH6IDwThUR8", "Vereenigde Glasfabrieken Schiedam", "Vereenigde Glasfabrieken Schiedam (archive film)", "Eye Filmmuseum", "21:25", "archief",
     "Historische film uit de collectie van Eye: glas maken in Schiedam.",
     "Historic film from the Eye collection: glassmaking in Schiedam."),
]

YT_ID = "xnz6cH5Pn8M"  # Glasfabriek Schiedam Entree Animatie, YUCONVR Visual Solutions
OG_V = "20261203c"  # bump when the og images change, so share caches refetch
# Umami website id (stats.nieuwmathenesse.nl > Settings > Websites). Empty = no analytics tag
# and the privacy page keeps saying "no analytics".
UMAMI_ID = "4046e0d2-3294-4a53-8753-105303c2102f"
ASSET_V = "20261204a"  # bump to bust browser cache for css/js
SIGNUP_URL = "https://ai.roffanova.nl/webhook/nieuwmathenesse-signup"

# --------------------------------------------------------------------------- SVG

LOGO = """<svg viewBox="0 0 40 40" aria-hidden="true" focusable="false"><rect width="40" height="40" rx="4" fill="#12202a"/><path d="M6 32V20l7-5v5l7-5v5l7-5v17z" fill="#7fb8a6"/><rect x="29" y="7" width="5" height="25" fill="#b9482a"/><path d="M4 33h32" stroke="#f4f0e7" stroke-width="2"/></svg>"""


def news_items(lang: str, limit: int | None = None) -> str:
    try:
        data = json.loads((PUBLIC / "news.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ""
    items = sorted(data.get("items", []), key=lambda x: x.get("date", ""), reverse=True)
    months = {"nl": ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus", "september", "oktober", "november", "december"],
              "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]}
    out = []
    for n, it in enumerate(items):
        t = it.get(lang) or it.get("nl")
        y, m, d = (int(x) for x in it["date"].split("-"))
        when = f"{d} {months[lang][m-1]} {y}" if lang == "nl" else f"{d} {months[lang][m-1]} {y}"
        extra = ' class="is-old" hidden' if n >= 5 else ""
        out.append(f'<li{extra}><time datetime="{it["date"]}">{when}</time><h3>{html.escape(t["title"])}</h3>'
                   f'<p>{html.escape(t["summary"])}</p><p class="small muted"><a href="{html.escape(it["url"])}">{html.escape(it.get("source", "Bron"))}</a></p></li>')
    return "".join(out)


def _poster() -> str:
    return SKYLINE.replace('class="skyline"', 'class="poster-sky" aria-hidden="true" focusable="false"').replace('role="img" aria-labelledby="sky-t"', '').replace('<title id="sky-t">{title}</title>', '').replace('id="g-water"', 'id="pg-water"').replace('url(#g-water)', 'url(#pg-water)').replace('id="g-glass"', 'id="pg-glass"').replace('url(#g-glass)', 'url(#pg-glass)')


def icon(name: str) -> str:
    paths = {
        "home": '<path d="M4 11 12 4l8 7v9h-5v-6H9v6H4z"/>',
        "shop": '<path d="M3 9h18l-1.5-5h-15zM5 9v11h14V9M9 20v-6h6v6"/>',
        "town": '<path d="M3 20h18M5 20V9l7-5 7 5v11M9 20v-5h6v5M9 11h.01M15 11h.01"/>',
        "train": '<rect x="6" y="3" width="12" height="13" rx="2"/><path d="M6 10h12M9 20l-2 2M15 20l2 2M9 16v4M15 16v4M9 13h.01M15 13h.01"/>',
        "park": '<path d="M12 21v-6M12 15l-3-3M12 13l3-3"/><path d="M12 3c3.5 0 6 2.6 6 6 0 3-2.2 5.5-6 6-3.8-.5-6-3-6-6 0-3.4 2.5-6 6-6z"/><path d="M4 21h16"/>',
        "car": '<path d="M3 16v-3l2-5h14l2 5v3zM5 13h14"/><circle cx="7.5" cy="17.5" r="1.8"/><circle cx="16.5" cy="17.5" r="1.8"/>',
        "bin": '<path d="M5 7h14M10 7V4h4v3M7 7l1 13h8l1-13"/>',
        "mail": '<rect x="3" y="5" width="18" height="14" rx="1"/><path d="m3 7 9 6 9-6"/>',
        "factory": '<path d="M3 20V10l5 3V10l5 3V10l5 3V4h3v16z"/>',
        "tag": '<path d="M3 12V3h9l9 9-9 9zM7.5 7.5h.01"/>',
        "people": '<circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.5"/><path d="M3 20a6 6 0 0 1 12 0M15 20a4.5 4.5 0 0 1 7-3.7"/>',
    }
    return (f'<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{paths[name]}</svg>')

# Hero illustration: chimney, sawtooth sheds, silos, a Schiedam-style mill, cranes, water. Generic, no real logos.
SKYLINE = """<svg class="skyline" viewBox="0 0 1440 300" preserveAspectRatio="xMidYMax meet" overflow="visible" role="img" aria-labelledby="sky-t">
<title id="sky-t">{title}</title>
<defs>
 <linearGradient id="g-water" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#1d3a4a"/><stop offset="1" stop-color="#12202a"/></linearGradient>
 <linearGradient id="g-glass" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#7fb8a6" stop-opacity=".95"/><stop offset="1" stop-color="#2c6e5f" stop-opacity=".9"/></linearGradient>
</defs>
<g fill="#24404f">
 <rect x="-1500" y="190" width="4440" height="60"/>
 <path d="M20 190v-50h40v50zM120 190v-30h60v30z" opacity=".7"/>
 <path d="M1275 190v-85h40v85zM1320 190v-40h120v40z"/>
</g>
<!-- Schiedam: tall tower mills (stellingmolens) and distillery warehouses with stepped gables -->
<path d="M70.0 190L80.0 66.0H104.0L114.0 190z" fill="#2e5161"/>
<rect x="89.0" y="103.2" width="6" height="8" fill="#12202a" opacity=".35"/>
<rect x="54.0" y="137.9" width="76.0" height="4.0" fill="#2e5161"/><rect x="55.0" y="137.9" width="2" height="16.0" fill="#2e5161" transform="rotate(-18 56.0 137.9)"/><rect x="127.0" y="137.9" width="2" height="16.0" fill="#2e5161" transform="rotate(18 128.0 137.9)"/>
<path d="M77.0 68.0q15.0 -16.0 30.0 0z" fill="#2e5161"/>
<g transform="rotate(12 92.0 64.0)"><rect x="90.5" y="10.0" width="3" height="54.0" fill="#3d6c7a"/><rect x="93.5" y="10.0" width="9.0" height="43.2" fill="none" stroke="#3d6c7a" stroke-width="1.5"/><path d="M93.5 16.0h9.0" stroke="#3d6c7a" stroke-width="1"/><path d="M93.5 23.0h9.0" stroke="#3d6c7a" stroke-width="1"/><path d="M93.5 30.0h9.0" stroke="#3d6c7a" stroke-width="1"/><path d="M93.5 37.0h9.0" stroke="#3d6c7a" stroke-width="1"/><path d="M93.5 44.0h9.0" stroke="#3d6c7a" stroke-width="1"/><path d="M93.5 51.0h9.0" stroke="#3d6c7a" stroke-width="1"/></g>
<g transform="rotate(102 92.0 64.0)"><rect x="90.5" y="10.0" width="3" height="54.0" fill="#3d6c7a"/><rect x="93.5" y="10.0" width="9.0" height="43.2" fill="none" stroke="#3d6c7a" stroke-width="1.5"/><path d="M93.5 16.0h9.0" stroke="#3d6c7a" stroke-width="1"/><path d="M93.5 23.0h9.0" stroke="#3d6c7a" stroke-width="1"/><path d="M93.5 30.0h9.0" stroke="#3d6c7a" stroke-width="1"/><path d="M93.5 37.0h9.0" stroke="#3d6c7a" stroke-width="1"/><path d="M93.5 44.0h9.0" stroke="#3d6c7a" stroke-width="1"/><path d="M93.5 51.0h9.0" stroke="#3d6c7a" stroke-width="1"/></g>
<g transform="rotate(192 92.0 64.0)"><rect x="90.5" y="10.0" width="3" height="54.0" fill="#3d6c7a"/><rect x="93.5" y="10.0" width="9.0" height="43.2" fill="none" stroke="#3d6c7a" stroke-width="1.5"/><path d="M93.5 16.0h9.0" stroke="#3d6c7a" stroke-width="1"/><path d="M93.5 23.0h9.0" stroke="#3d6c7a" stroke-width="1"/><path d="M93.5 30.0h9.0" stroke="#3d6c7a" stroke-width="1"/><path d="M93.5 37.0h9.0" stroke="#3d6c7a" stroke-width="1"/><path d="M93.5 44.0h9.0" stroke="#3d6c7a" stroke-width="1"/><path d="M93.5 51.0h9.0" stroke="#3d6c7a" stroke-width="1"/></g>
<g transform="rotate(282 92.0 64.0)"><rect x="90.5" y="10.0" width="3" height="54.0" fill="#3d6c7a"/><rect x="93.5" y="10.0" width="9.0" height="43.2" fill="none" stroke="#3d6c7a" stroke-width="1.5"/><path d="M93.5 16.0h9.0" stroke="#3d6c7a" stroke-width="1"/><path d="M93.5 23.0h9.0" stroke="#3d6c7a" stroke-width="1"/><path d="M93.5 30.0h9.0" stroke="#3d6c7a" stroke-width="1"/><path d="M93.5 37.0h9.0" stroke="#3d6c7a" stroke-width="1"/><path d="M93.5 44.0h9.0" stroke="#3d6c7a" stroke-width="1"/><path d="M93.5 51.0h9.0" stroke="#3d6c7a" stroke-width="1"/></g>
<path d="M177.3 190L185.8 90.0H206.2L214.7 190z" fill="#2a4a5a"/>
<rect x="193.0" y="120.0" width="6" height="8" fill="#12202a" opacity=".35"/>
<rect x="163.7" y="148.0" width="64.6" height="3.4" fill="#2a4a5a"/><rect x="164.4" y="148.0" width="2" height="13.6" fill="#2a4a5a" transform="rotate(-18 165.4 148.0)"/><rect x="225.6" y="148.0" width="2" height="13.6" fill="#2a4a5a" transform="rotate(18 226.6 148.0)"/>
<path d="M182.8 92.0q13.2 -13.6 26.4 0z" fill="#2a4a5a"/>
<g transform="rotate(40 196.0 88.0)"><rect x="194.5" y="42.1" width="3" height="45.9" fill="#38606f"/><rect x="197.5" y="42.1" width="7.6" height="36.7" fill="none" stroke="#38606f" stroke-width="1.5"/><path d="M197.5 48.1h7.6" stroke="#38606f" stroke-width="1"/><path d="M197.5 55.1h7.6" stroke="#38606f" stroke-width="1"/><path d="M197.5 62.1h7.6" stroke="#38606f" stroke-width="1"/><path d="M197.5 69.1h7.6" stroke="#38606f" stroke-width="1"/><path d="M197.5 76.1h7.6" stroke="#38606f" stroke-width="1"/></g>
<g transform="rotate(130 196.0 88.0)"><rect x="194.5" y="42.1" width="3" height="45.9" fill="#38606f"/><rect x="197.5" y="42.1" width="7.6" height="36.7" fill="none" stroke="#38606f" stroke-width="1.5"/><path d="M197.5 48.1h7.6" stroke="#38606f" stroke-width="1"/><path d="M197.5 55.1h7.6" stroke="#38606f" stroke-width="1"/><path d="M197.5 62.1h7.6" stroke="#38606f" stroke-width="1"/><path d="M197.5 69.1h7.6" stroke="#38606f" stroke-width="1"/><path d="M197.5 76.1h7.6" stroke="#38606f" stroke-width="1"/></g>
<g transform="rotate(220 196.0 88.0)"><rect x="194.5" y="42.1" width="3" height="45.9" fill="#38606f"/><rect x="197.5" y="42.1" width="7.6" height="36.7" fill="none" stroke="#38606f" stroke-width="1.5"/><path d="M197.5 48.1h7.6" stroke="#38606f" stroke-width="1"/><path d="M197.5 55.1h7.6" stroke="#38606f" stroke-width="1"/><path d="M197.5 62.1h7.6" stroke="#38606f" stroke-width="1"/><path d="M197.5 69.1h7.6" stroke="#38606f" stroke-width="1"/><path d="M197.5 76.1h7.6" stroke="#38606f" stroke-width="1"/></g>
<g transform="rotate(310 196.0 88.0)"><rect x="194.5" y="42.1" width="3" height="45.9" fill="#38606f"/><rect x="197.5" y="42.1" width="7.6" height="36.7" fill="none" stroke="#38606f" stroke-width="1.5"/><path d="M197.5 48.1h7.6" stroke="#38606f" stroke-width="1"/><path d="M197.5 55.1h7.6" stroke="#38606f" stroke-width="1"/><path d="M197.5 62.1h7.6" stroke="#38606f" stroke-width="1"/><path d="M197.5 69.1h7.6" stroke="#38606f" stroke-width="1"/><path d="M197.5 76.1h7.6" stroke="#38606f" stroke-width="1"/></g>
<path d="M258 190V116h5.4v-6h5.4v-6h5.4v-6h5.4v6h5.4v6h5.4v6h5.4V190z" fill="#2e5161"/>
<path d="M269.4 126h4.6v10h-4.6zM280.0 126h4.6v10h-4.6zM269.4 146h4.6v10h-4.6zM280.0 146h4.6v10h-4.6z" fill="#e07a52" opacity=".35"/>
<path d="M296 190V106h5.4v-6h5.4v-6h5.4v-6h5.4v6h5.4v6h5.4v6h5.4V190z" fill="#2e5161"/>
<path d="M307.4 116h4.6v10h-4.6zM318.0 116h4.6v10h-4.6zM307.4 136h4.6v10h-4.6zM318.0 136h4.6v10h-4.6z" fill="#e07a52" opacity=".35"/>
<path d="M334 190V116h5.4v-6h5.4v-6h5.4v-6h5.4v6h5.4v6h5.4v6h5.4V190z" fill="#2e5161"/>
<path d="M345.4 126h4.6v10h-4.6zM356.0 126h4.6v10h-4.6zM345.4 146h4.6v10h-4.6zM356.0 146h4.6v10h-4.6z" fill="#e07a52" opacity=".35"/>
<!-- sawtooth sheds (loodsen) -->
<g fill="url(#g-glass)">
 <path d="M380 190v-45l40-28v28l40-28v28l40-28v28l40-28v28l40-28v73z"/>
</g>
<g fill="#f4f0e7" opacity=".18"><path d="M420 145v-20l8-6v26zM460 145v-20l8-6v26zM500 145v-20l8-6v26zM540 145v-20l8-6v26zM580 145v-20l8-6v26z"/></g>
<!-- chimney + factory -->
<g fill="#b9482a"><rect x="640" y="20" width="26" height="170"/><rect x="636" y="20" width="34" height="10"/></g>
<g fill="#e07a52" opacity=".55"><rect x="636" y="60" width="34" height="5"/><rect x="636" y="100" width="34" height="5"/></g>
<!-- De Glasfabriek: conveyor ramp up to the silo headhouse -->
<path d="M727.0 129.0h3V190h-3zM761.5 109.0h3V190h-3zM796.0 89.0h3V190h-3z" fill="#24404f"/>
<path d="M694 138L832 58L837.5 67.5L699.5 147.5z" fill="#2e5161"/>
<rect x="706.3" y="131.1" width="6" height="4" fill="#9cc3cf" opacity=".3" transform="rotate(-30.1 709.3 133.1)"/><rect x="721.7" y="122.2" width="6" height="4" fill="#9cc3cf" opacity=".3" transform="rotate(-30.1 724.7 124.2)"/><rect x="737.0" y="113.3" width="6" height="4" fill="#9cc3cf" opacity=".3" transform="rotate(-30.1 740.0 115.3)"/><rect x="752.3" y="104.4" width="6" height="4" fill="#9cc3cf" opacity=".3" transform="rotate(-30.1 755.3 106.4)"/><rect x="767.7" y="95.6" width="6" height="4" fill="#9cc3cf" opacity=".3" transform="rotate(-30.1 770.7 97.6)"/><rect x="783.0" y="86.7" width="6" height="4" fill="#9cc3cf" opacity=".3" transform="rotate(-30.1 786.0 88.7)"/><rect x="798.3" y="77.8" width="6" height="4" fill="#9cc3cf" opacity=".3" transform="rotate(-30.1 801.3 79.8)"/><rect x="813.7" y="68.9" width="6" height="4" fill="#9cc3cf" opacity=".3" transform="rotate(-30.1 816.7 70.9)"/>
<g fill="#2e5161"><path d="M666 190v-80h134v80zM692 110V95h88v15z"/></g>
<g fill="#7fb8a6" opacity=".6"><rect x="676" y="125" width="12" height="24"/><rect x="695" y="125" width="18" height="24"/><rect x="723" y="125" width="18" height="24"/><rect x="751" y="125" width="18" height="24"/><rect x="779" y="125" width="10" height="24"/></g>
<!-- De Glasfabriek silos -->
<rect x="828" y="78" width="36" height="112" fill="#3a6070"/>
<rect x="850.3" y="78" width="7.9" height="112" fill="#24404f" opacity=".45"/>
<rect x="832.3" y="78" width="3.6" height="112" fill="#9cc3cf" opacity=".18"/>
<rect x="867" y="78" width="36" height="112" fill="#3a6070"/>
<rect x="889.3" y="78" width="7.9" height="112" fill="#24404f" opacity=".45"/>
<rect x="871.3" y="78" width="3.6" height="112" fill="#9cc3cf" opacity=".18"/>
<rect x="906" y="78" width="36" height="112" fill="#3a6070"/>
<rect x="928.3" y="78" width="7.9" height="112" fill="#24404f" opacity=".45"/>
<rect x="910.3" y="78" width="3.6" height="112" fill="#9cc3cf" opacity=".18"/>
<rect x="824" y="70" width="122" height="8" fill="#2e5161"/>
<rect x="834" y="38" width="102" height="32" fill="#3a6070"/>
<rect x="830" y="34" width="110" height="5" fill="#2e5161"/>
<path d="M842 48h8v10h-8zM856 48h8v10h-8zM870 48h8v10h-8zM884 48h8v10h-8zM898 48h8v10h-8zM912 48h8v10h-8zM926 48h8v10h-8z" fill="#9cc3cf" opacity=".35"/>
<!-- Europoint: Lee Towers 1 and 2 and the Rotterdam Science Tower. Three equal 93 m stone towers (SOM, 1970s);
     drawn in a staggered row, so the ones further back look smaller -->
<g opacity=".72">
<rect x="1096" y="62" width="32" height="128" fill="#c3bcae"/>
<path d="M1128 62h7v128h-7z" fill="#968f81"/>
<rect x="1098" y="57" width="28" height="5" fill="#968f81"/>
<path d="M1100.0 71h1.8V186h-1.8zM1104.8 71h1.8V186h-1.8zM1109.6 71h1.8V186h-1.8zM1114.4 71h1.8V186h-1.8zM1119.2 71h1.8V186h-1.8z" fill="#12202a" opacity=".42"/>
<path d="M1130.5 71h1V186h-1z" fill="#12202a" opacity=".3"/>
</g>
<g opacity=".86">
<rect x="1044" y="48" width="36" height="142" fill="#d3cdc0"/>
<path d="M1080 48h8v142h-8z" fill="#a39c8e"/>
<rect x="1046" y="43" width="32" height="5" fill="#a39c8e"/>
<path d="M1048.0 57h1.8V186h-1.8zM1053.6 57h1.8V186h-1.8zM1059.2 57h1.8V186h-1.8zM1064.8 57h1.8V186h-1.8zM1070.4 57h1.8V186h-1.8z" fill="#12202a" opacity=".42"/>
<path d="M1082.5 57h1V186h-1z" fill="#12202a" opacity=".3"/>
</g>
<g opacity="1">
<rect x="986" y="32" width="42" height="158" fill="#e4dfd3"/>
<path d="M1028 32h10v158h-10z" fill="#b2ab9d"/>
<rect x="988" y="27" width="38" height="5" fill="#b2ab9d"/>
<path d="M990.0 41h1.8V186h-1.8zM995.7 41h1.8V186h-1.8zM1001.3 41h1.8V186h-1.8zM1007.0 41h1.8V186h-1.8zM1012.7 41h1.8V186h-1.8zM1018.3 41h1.8V186h-1.8z" fill="#12202a" opacity=".42"/>
<path d="M1030.5 41h1V186h-1zM1033.5 41h1V186h-1z" fill="#12202a" opacity=".3"/>
</g>
<!-- new homes in front -->
<g fill="#f4f0e7" opacity=".92"><path d="M950 190v-54h40v54zM1120 190v-40h62v40z"/></g>
<g fill="#12202a" opacity=".35"><path d="M957 146h9v9h-9zM974 146h9v9h-9zM957 166h9v9h-9zM974 166h9v9h-9zM1129 160h10v9h-10zM1147 160h10v9h-10zM1165 160h10v9h-10z"/></g>
<!-- M4H: Ferro Dome, the former blue gas holder: a cylinder with a low roof -->
<rect x="1196.0" y="128" width="84" height="62" fill="#2f5d7c"/>
<path d="M1196.0 128Q1238 112 1280.0 128z" fill="#2a5371"/>
<rect x="1253.1" y="128" width="26.9" height="62" fill="#12202a" opacity=".22"/>
<rect x="1207.8" y="128" width="10.1" height="62" fill="#9cc3cf" opacity=".12"/>
<path d="M1196.0 126V190M1210.0 126V190M1224.0 126V190M1238.0 126V190M1252.0 126V190M1266.0 126V190M1280.0 126V190M1196.0 140H1280.0M1196.0 158H1280.0M1196.0 176H1280.0" stroke="#5f8ea8" stroke-width="1.6" opacity=".55" fill="none"/>
<!-- crane -->
<g stroke="#e07a52" stroke-width="4" fill="none"><path d="M1340 190V40M1290 48h130M1340 40l-50 8M1340 40l80 8M1405 48v40"/></g>
<rect x="1398" y="88" width="14" height="10" fill="#e07a52"/>
<!-- water -->
<rect x="-1500" y="190" width="4440" height="110" fill="url(#g-water)"/>
<g transform="translate(150 196)"><path d="M0 0h150l-10 12H8z" fill="#24404f"/><rect x="112" y="-14" width="26" height="14" fill="#2e5161"/><rect x="118" y="-11" width="6" height="5" fill="#9cc3cf" opacity=".4"/><rect x="14" y="-6" width="90" height="6" fill="#b9482a" opacity=".85"/></g>
<g stroke="#7fb8a6" stroke-opacity=".25" stroke-width="2"><path d="M40 222h120M260 240h90M520 215h160M820 236h110M1100 220h140M1300 245h90"/></g>
</svg>"""

# Schematic map, not to scale.
MAP = """<svg viewBox="0 0 800 560" role="img" aria-labelledby="map-t map-d">
<title id="map-t">{title}</title><desc id="map-d">{desc}</desc>
<rect width="800" height="560" fill="#e9e3d6"/>
<!-- river -->
<path d="M0 470C200 440 420 455 800 420V560H0z" fill="#9cc3cf"/>
<text x="560" y="500" font-size="20" font-weight="700" fill="#3d6c7a" font-family="Archivo, sans-serif" letter-spacing="3">NIEUWE MAAS</text>
<!-- Buitenhaven -->
<path d="M140 450 160 250h28l-8 200z" fill="#9cc3cf"/>
<text x="150" y="440" font-size="13" fill="#3d6c7a" font-family="Archivo, sans-serif" transform="rotate(-84 150 440)">Buitenhaven</text>
<!-- Merwehaven piers -->
<path d="M600 440V300h30v130h40V290h30v125h100v20z" fill="#9cc3cf"/>
<!-- Schiedam centrum -->
<rect x="20" y="70" width="150" height="130" rx="6" fill="#d6cdbb"/>
<text x="40" y="140" font-size="16" font-weight="700" fill="#12202a" font-family="Archivo, sans-serif">Schiedam</text>
<text x="40" y="160" font-size="13" fill="#12202a" font-family="Archivo, sans-serif">{centrum}</text>
<!-- Rotterdamsedijk -->
<path d="M150 230C300 205 440 190 560 175" stroke="#12202a" stroke-width="5" fill="none"/>
<text x="250" y="190" font-size="13" fill="#12202a" font-family="Archivo, sans-serif" transform="rotate(-6 250 190)">Rotterdamsedijk</text>
<!-- Glasbuurt-West -->
<path d="M195 255 330 240 350 400 190 420z" fill="#2c6e5f"/>
<text x="210" y="320" font-size="15" font-weight="800" fill="#fff" font-family="Archivo, sans-serif">GLASBUURT</text>
<text x="210" y="340" font-size="15" font-weight="800" fill="#fff" font-family="Archivo, sans-serif">WEST</text>
<text x="210" y="362" font-size="12" fill="#e0f0ea" font-family="Archivo, sans-serif">{west_sub}</text>
<!-- Glasbuurt-Oost -->
<path d="M345 236 470 222 455 330 365 330z" fill="#7fb8a6"/>
<text x="370" y="268" font-size="15" font-weight="800" fill="#12202a" font-family="Archivo, sans-serif">GLASBUURT</text>
<text x="370" y="288" font-size="15" font-weight="800" fill="#12202a" font-family="Archivo, sans-serif">OOST</text>
<text x="370" y="308" font-size="12" fill="#12202a" font-family="Archivo, sans-serif">{oost_sub}</text>
<!-- remaining business park -->
<path d="M355 340 455 340 520 430 360 445z" fill="#cbb79a"/>
<text x="380" y="395" font-size="12" font-weight="700" fill="#12202a" font-family="Archivo, sans-serif">{biz}</text>
<text x="380" y="412" font-size="11" fill="#12202a" font-family="Archivo, sans-serif">{biz_sub}</text>
<!-- municipal border -->
<path d="M540 150 560 470" stroke="#b9482a" stroke-width="2.5" stroke-dasharray="8 6" fill="none"/>
<text x="548" y="140" text-anchor="end" font-size="11" font-weight="700" fill="#b9482a" font-family="Archivo, sans-serif">Schiedam</text><text x="566" y="140" font-size="11" font-weight="700" fill="#b9482a" font-family="Archivo, sans-serif">Rotterdam</text>
<!-- Merwehaven / M4H -->
<path d="M570 190 780 160 790 290 580 300z" fill="#b9482a" opacity=".85"/>
<text x="600" y="235" font-size="15" font-weight="800" fill="#fff" font-family="Archivo, sans-serif">MERWEHAVEN</text>
<text x="600" y="255" font-size="12" fill="#ffe3d6" font-family="Archivo, sans-serif">Nieuw-Mathenesse, Rotterdam</text><text x="600" y="272" font-size="12" fill="#ffe3d6" font-family="Archivo, sans-serif">(M4H)</text>
<!-- Mathenesse (Rotterdam) -->
<rect x="580" y="40" width="200" height="95" rx="6" fill="#d6cdbb"/>
<text x="600" y="80" font-size="15" font-weight="700" fill="#12202a" font-family="Archivo, sans-serif">Oud-Mathenesse /</text>
<text x="600" y="100" font-size="15" font-weight="700" fill="#12202a" font-family="Archivo, sans-serif">Witte Dorp</text>
<text x="600" y="120" font-size="12" fill="#12202a" font-family="Archivo, sans-serif">Rotterdam-Delfshaven</text>
<!-- Marconiplein -->
<circle cx="740" cy="160" r="9" fill="#12202a"/><text x="660" y="185" font-size="12" font-weight="700" fill="#12202a" font-family="Archivo, sans-serif">Marconiplein (M)</text>
<!-- tram -->
<path d="M120 215C300 185 520 160 740 160" stroke="#12202a" stroke-width="1.5" stroke-dasharray="2 4" fill="none"/>
<text x="610" y="152" font-size="11" fill="#12202a" font-family="Archivo, sans-serif">tram 1 / 11</text>
<!-- north arrow -->
<g transform="translate(40 500)"><path d="M0 -24 8 0 0 -6-8 0z" fill="#12202a"/><text x="-4" y="16" font-size="12" font-weight="700" font-family="Archivo, sans-serif">N</text></g>
</svg>"""

# --------------------------------------------------------------------------- CONTENT

CONTENT = {
    "nl": {
        "lang": "nl", "path": "/", "other": "/en/", "other_label": "EN", "this_label": "NL",
        "title": "Nieuw-Mathenesse | Glasbuurt & Merwehaven: wonen, werken en plannen",
        "description": "Onafhankelijke informatie over de nieuwe wijk in Nieuw-Mathenesse (Glasbuurt, Schiedam) en het naastgelegen Merwehaven (M4H, Rotterdam): woningbouw, planning, parkeren, gemeente en ondernemen.",
        "skip": "Naar inhoud",
        "nav": [("#gebied", "Het gebied"), ("#planning", "Planning"), ("#bewoners", "Bewoners"), ("#ondernemers", "Ondernemers"), ("#gemeente", "Gemeente"), ("#contact", "Contact")],
        "menu": "Menu", "nav_label": "Hoofdmenu",
        "sky_title": "Illustratie van Nieuw-Mathenesse: molen, fabrieksloodsen, schoorsteen, silo's, nieuwbouw en een kraan aan het water",
        "hero_eyebrow": "Schiedam & Rotterdam",
        "hero_h1": "Een nieuwe wijk op <em>oude grond</em>",
        "hero_lead": "Nieuw-Mathenesse ligt in twee steden. In Schiedam verrijst de Glasbuurt op het terrein van de oude glasfabriek, in Rotterdam verandert de Merwehaven van fruithaven in stadswijk. Samen goed voor zo'n 3.800 nieuwe woningen. Hier vind je wat er gebouwd wordt, wanneer, en wat het betekent voor bewoners en ondernemers.",
        "cta1": "Bekijk de planning", "cta2": "Blijf op de hoogte",
        "hero_note": "Illustratie, geen echte situatie",
        "stats": [("~3.800", "nieuwe woningen in heel Nieuw-Mathenesse"), ("~1.300", "in de Glasbuurt, Schiedam"), ("~2.500", "in de Merwehaven, Rotterdam"), ("7", "Schiedamse distilleerderijen in het gebied"), ("2035", "streefbeeld voor de Glasbuurt")],
        "area_eyebrow": "Het gebied", "area_h2": "Waar ligt Nieuw-Mathenesse?",
        "area_p": [
            "Nieuw-Mathenesse is het havengebied langs de Nieuwe Maas tussen het centrum van Schiedam en het Marconiplein in Rotterdam. De naam gaat terug op de voormalige gemeente Oud- en Nieuw-Mathenesse, die later verdeeld is tussen beide steden. Daardoor bestaat Nieuw-Mathenesse nog steeds twee keer.",
            "<strong>In Schiedam</strong> is het een bedrijventerrein met een geschiedenis in glas en jenever. Het noordelijke deel wordt de <strong>Glasbuurt</strong>: groen, autoluw en gemengd, onderdeel van het Dutch Distillers District. De rest blijft werkgebied, met zeven distilleerderijen.",
            "<strong>In Rotterdam</strong> is Nieuw-Mathenesse een buurt in Delfshaven, beter bekend als Merwe-Vierhavens (M4H). Ooit een van de grootste fruithavens ter wereld, nu het Rotterdam Makers District. De <strong>Merwehaven</strong> is het eerste deel dat een woonwijk wordt.",
        ],
        "map_title": "Schematische kaart van Nieuw-Mathenesse en omgeving",
        "map_desc": "Glasbuurt-West en Glasbuurt-Oost liggen tussen de Buitenhaven en de gemeentegrens, ten zuiden van de Rotterdamsedijk. Oostelijk ligt de Merwehaven in Rotterdam, noordoostelijk het Marconiplein.",
        "map_caption": "Kaart en luchtfoto: Kadaster / PDOK. Deelgebieden Schiedam naar de gebiedskaart van de gemeente Schiedam, Rotterdam naar CBS 2023. Grenzen en sommige punten zijn bij benadering; officiële grenzen staan op de plankaarten.",
        "map_labels": {"centrum": "centrum", "west_sub": "oude glasfabriek", "oost_sub": "Van Deventer-driehoek", "biz": "Bedrijventerrein", "biz_sub": "o.a. distilleerderijen"},
        "legend": [
            ("#2c6e5f", "Glasbuurt-West", "Het terrein van de voormalige glasfabriek en het oude VROM-terrein, tussen Buitenhavenweg en Nieuw-Mathenesserstraat. Hier bouwt De Glasfabriek (Blauwhoed en Dudok)."),
            ("#7fb8a6", "Glasbuurt-Oost", "Tussen Nieuw-Mathenesserstraat, Van Deventerstraat en de Rotterdamsedijk. 500 tot 580 woningen, waaronder 80 seniorenwoningen met zorg. De gemeente zoekt in 2027 een ontwikkelaar."),
            ("#cbb79a", "Distilleercluster", "Zeven distilleerderijen langs de Schie en Buitenhaven, onderdeel van het Dutch Distillers District. Blijft werkgebied."),
            ("#8aa0b0", "Gusto", "Bedrijventerrein aan de Gustoweg. Blijft werkgebied en wordt gemoderniseerd en verduurzaamd."),
            ("#9bb89a", "Nieuwe Maas", "Bedrijventerrein aan de rivier. Blijft werkgebied en wordt gemoderniseerd en verduurzaamd."),
            ("#b9482a", "Merwehaven (Rotterdam-Nieuw-Mathenesse)", "Eerste deel van M4H dat een woonwijk wordt: zo'n 2.500 woningen in alle prijsklassen, 30.000 m² voor kleine bedrijven, een school, huisarts, park en supermarkt."),
        ],
        "news_eyebrow": "Laatste nieuws", "news_h2": "Nieuws uit Nieuw-Mathenesse",
        "news_lead": "Korte berichten over besluiten, bouw en nieuwe plekken, altijd met een link naar de bron. We houden het wekelijks bij.",
        "news_more": "Toon ouder nieuws", "news_less": "Toon minder", "news_src": "Bron",
        "plan_eyebrow": "Planning", "plan_h2": "Van glasfabriek tot stadswijk",
        "plan_lead": "De belangrijkste besluiten en mijlpalen op een rij. Data in de toekomst zijn verwachtingen van ontwikkelaars of gemeente en kunnen verschuiven.",
        "timeline": [
            ("2017", "De glasfabriek sluit na ruim honderd jaar. Er komt een groot terrein vrij midden in de stad.", False),
            ("2021", "Schiedam en de provincie Zuid-Holland sluiten een woon-werkakkoord: minimaal 1.000 woningen, waarvan 30% sociaal en 40% middensegment. In september stelt de gemeenteraad het Ruimtelijk Raamwerk Nieuw-Mathenesse fase 1 vast.", False),
            ("Januari 2022", "Blauwhoed en Dudok Real Estate tekenen met de gemeente de overeenkomst voor De Glasfabriek.", False),
            ("Juni 2024", "Start verkoop van ENTREE, de eerste fase van De Glasfabriek (84 woningen). Inmiddels uitverkocht.", False),
            ("Juni 2024", "Bestemmingsplan Glasbuurt-West vastgesteld: 738 woningen, circa 23.000 m² voor gemengde bedrijvigheid, een hotel en voorzieningen.", False),
            ("November 2024", "Rotterdam stelt het bestemmingsplan Merwe-Vierhavens vast, met in de Merwehaven ruimte voor maximaal zo'n 2.760 woningen.", False),
            ("December 2024", "Bestemmingsplan Glasbuurt-Oost vastgesteld. Herstelbesluit voor Glasbuurt-West.", False),
            ("2025", "Gemeentelijk voorkeursrecht op Glasbuurt-Oost, zodat de gemeente regie houdt op de herontwikkeling.", False),
            ("November 2025", "Bouwovereenkomst voor de Accenttorens in de Merwehaven: drie woontorens met samen 300 sociale huurwoningen van Havensteder, Woonstad Rotterdam en Woonbron.", False),
            ("December 2025", "Start bouw van ENTREE, de eerste fase van De Glasfabriek.", False),
            ("Januari 2026", "Woonplus tekent voor 137 sociale huurwoningen in De Glasfabriek.", False),
            ("April 2026", "Ondernemers kunnen de bezoekersregeling voor sector F aanvragen.", False),
            ("Mei 2026", "Betaald parkeren in Nieuw-Mathenesse (sector F). Start bouw van de Scheepsloods. Besluit over ondergrondse afvalcontainers in de Glasbuurt.", False),
            ("Juni 2026", "Rotterdam past het bestemmingsplan Merwe-Vierhavens op onderdelen aan met een herstelbesluit.", False),
            ("2026", "Bouw van ENTREE loopt. KAFT (178 woningen, waarvan 42 koop, met de Loodshuizen) is in verkoop, met start bouw gepland in 2026. Rotterdam zoekt via een tender een ontwikkelaar voor Havenhart in de Merwehaven: ongeveer 150 woningen, een kleine supermarkt en werkruimte.", False),
            ("Eind 2026", "Start verkoop van GLOED, fase 3 van De Glasfabriek: Het Havenhuis (28 appartementen) en Het Atelier (43 appartementen) aan de Buitenhaven.", True),
            ("2027", "Bouw van GLOED gepland. De gemeente Schiedam zoekt een ontwikkelaar voor Glasbuurt-Oost. De eerste woningen van ENTREE moeten in september 2027 klaar zijn. In M4H heropent de monumentale Citrusveiling naar verwachting als Citrusclub, een plek voor ondernemers en makers.", True),
            ("2035", "Het streefbeeld uit het raamwerk: een ondernemend, stedelijk stadsdeel dat verbonden is met zijn geschiedenis. De Glasbuurt moet dan grotendeels af zijn.", True),
        ],
        "res_eyebrow": "Voor (nieuwe) bewoners", "res_h2": "Wonen in Nieuw-Mathenesse",
        "res_lead": "Ga je hier wonen, of woon je er al naast? Dit is handig om te weten.",
        "media_eyebrow": "Beelden", "media_h2": "Nieuw-Mathenesse in beeld",
        "media_lead": "Video's van de gemeente, lokale media en archieven. Ze laden pas als je op afspelen klikt.",
        "media_play": "Afspelen", "media_archive": "archief", "media_close": "Video sluiten",
        "video": {"title": "Zo wordt ENTREE, de eerste fase van De Glasfabriek", "sub": "3D-animatie door YUCONVR",
                  "play": "Video afspelen", "note": "Video via YouTube (privacy-modus, youtube-nocookie.com). Start zonder geluid zodra je erbij bent.",
                  "credit": "3D-impressie van ENTREE in De Glasfabriek, Schiedam. Video: YUCONVR Visual Solutions.", "yt": "Bekijk op YouTube"},
        "res_cards": [
            ("home", "Woningen", "Koop en huur", "In de Glasbuurt minimaal 30% sociale huur (o.a. 137 woningen van Woonplus), verder vooral koop in het midden- en hogere segment, plus zo'n 80 seniorenwoningen. De Glasfabriek verkoopt nu KAFT. De Merwehaven krijgt woningen in alle prijsklassen."),
            ("car", "Parkeren", "Autoluw", "Sinds 1 mei 2026 is Schiedam-Nieuw-Mathenesse parkeersector F: €2,39 per uur, maandag tot en met zaterdag van 9.00 tot 23.00 uur. Nieuwe bewoners parkeren straks in buurtgarages, met laadpunten. Ook Rotterdam voert in de Merwehaven betaald parkeren in."),
            ("train", "Bereikbaarheid", "OV en fiets", "Trams 1 en 11 rijden over de Rotterdamsedijk naar het Marconiplein, met metrolijnen A, B en C. Aan de Marconistraat stopt de watertaxi. Rotterdam Centraal ligt op zo'n 14 minuten, Den Haag op zo'n 31. Station Schiedam Centrum is vijf minuten fietsen."),
            ("bin", "Afval", "Ondergronds", "De gemeente plaatst ondergrondse containers in de Glasbuurt. Vragen over afval en de buitenruimte stel je aan Gemeente Schiedam, telefoon 14 010."),
            ("park", "Groen en water", "Glaspark & Dakpark", "In de Glasbuurt komt het Glaspark met wandelroutes naar het centrum en het water. Aan de Rotterdamse kant liggen het Dakpark, de Voedseltuin, het Getijdepark in de Keilehaven en de Floating Farm aan de kop van de Merwehaven."),
            ("people", "Voorzieningen", "Wat er komt", "In de Merwehaven zijn een school, huisarts, park en buurtsupermarkt gepland. In de Glasbuurt komt ruimte voor horeca, cultuur en diensten, en wordt een hotel bij de silo's onderzocht. Het centrum van Schiedam ligt op loopafstand."),
        ],
        "price_h3": "Prijsklassen: wat is sociaal, midden of duur?",
        "price_lead": "Nieuwbouw wordt vaak aangeboden per prijsklasse. Dit zijn de grenzen die Rotterdam in 2026 hanteert op woneninrotterdam.nl. Ze worden jaarlijks aangepast.",
        "price_cols": ("Prijsklasse", "Huur per maand", "Koopprijs"),
        "price_rows": [("Sociaal", "tot €923,93", "tot €236.000"), ("Midden", "€923,93 tot €1.228,07", "€236.000 tot €420.000"), ("Hoog", "€1.228,07 tot €1.600", "€420.000 tot €645.000"), ("Top", "vanaf €1.600", "vanaf €645.000")],
        "price_examples": "Ter vergelijking, vraagprijzen in De Glasfabriek (2026): appartementen in KAFT vanaf circa €330.000 (midden), een maisonnette rond €550.000 en Loodshuizen rond €700.000 (hoog tot top), penthouses in ENTREE tot circa €885.000. In de Glasbuurt is minimaal 30% sociale huur.",
        "price_caption": "Prijsklassen nieuwbouw 2026",
        "biz_eyebrow": "Voor ondernemers", "biz_h2": "Werken in Nieuw-Mathenesse",
        "biz_lead": "Nieuw-Mathenesse blijft een werkgebied. Aan de Schiedamse kant zitten zeven distilleerderijen, die het gebied willen versterken met rondleidingen, workshops en proeverijen. Aan de Rotterdamse kant werken makers als Studio Roosegaarde (Droomfabriek), Lightship Cider en Atelier Van Lieshout.",
        "biz_cards": [
            ("shop", "Ruimte in de plint", "In de Glasbuurt is zo'n 31.000 m² bestemd voor bedrijven, horeca, cultuur en diensten, in de Merwehaven zo'n 30.000 m² voor kleine bedrijven. De Glasfabriek zoekt makers en creatieven voor werkplaatsen en pop-ups."),
            ("car", "Parkeren voor bedrijven", "Bedrijven met een KvK-adres in Nieuw-Mathenesse krijgen vergunningen op basis van het aantal medewerkers. Bezoekers parkeren via de gratis bezoekersregeling voor €1,14 per uur."),
            ("factory", "Makers District", "Aan de Rotterdamse kant groeit M4H uit tot een plek voor maakindustrie en innovatie. Interessant voor toeleveranciers en creatieve bedrijven."),
            ("tag", "Adverteren of samenwerken?", "Ben je ondernemer in of rond de Glasbuurt en wil je zichtbaar zijn voor nieuwe bewoners? Neem contact op."),
        ],
        "gov_eyebrow": "Gemeente & bronnen", "gov_h2": "Officiële informatie",
        "gov_lead": "Nieuw-Mathenesse valt onder twee gemeenten: de Glasbuurt onder Schiedam, de Merwehaven onder Rotterdam (Delfshaven). Voor besluiten, vergunningen en bezwaar gelden altijd de officiële stukken.",
        "gov_links": [
            ("https://www.schiedam.nl", "Gemeente Schiedam", "Stadskantoor, Stadserf 1. Telefoon 14 010"),
            ("https://www.schiedam.nl/a-tot-z/nieuw-mathenesse", "Nieuw-Mathenesse op schiedam.nl", "Plannen, kaarten, parkeren en contact"),
            ("https://www.deglasfabriek.com/", "De Glasfabriek", "Blauwhoed en Dudok: fasen, verkoop en nieuwsbrief"),
            ("https://www.woneninrotterdam.nl/delfshaven/nieuw-mathenesse/", "Wonen in Rotterdam: Nieuw-Mathenesse", "Buurtinfo en nieuwbouw in de Merwehaven"),
            ("https://nieuwsbriefschiedam.nl/aanmelden/", "Nieuwsbrief gemeente Schiedam", "Blijf op de hoogte"),
            ("https://omgevingswet.overheid.nl/regels-op-de-kaart", "Regels op de kaart", "Bestemmingsplannen Glasbuurt-West en -Oost"),
            ("https://zoek.officielebekendmakingen.nl", "Officiële bekendmakingen", "Zoek op 'Nieuw-Mathenesse' of 'Glasbuurt'"),
            ("https://www.rotterdam.nl", "Gemeente Rotterdam", "Merwe-Vierhavens en Merwehaven"),
        ],
        "sale_eyebrow": "Domein te koop", "sale_h2": "Deze domeinnamen zijn beschikbaar",
        "sale_p": "nieuwmathenesse.nl en nieuw-mathenesse.nl zijn de meest voor de hand liggende adressen voor een gebied waar in twee steden zo'n 3.800 woningen bijkomen. We bieden ze aan voor overname of samenwerking.",
        "sale_for": "Interessant voor:",
        "sale_list": ["projectontwikkelaars in de Glasbuurt en de Merwehaven, en de toekomstige ontwikkelaar van Glasbuurt-Oost", "Gemeente Schiedam of Rotterdam, voor een buurt- of projectsite", "VvE's, bewonersverenigingen en wijkplatforms", "makelaars en verkoopteams van nieuwbouwprojecten"],
        "sale_extra": "Desgewenst bouwen en beheren we ook de website of het bewonersplatform.",
        "sale_cta": "Doe een voorstel",
        "sale_subject": "Interesse in nieuwmathenesse.nl",
        "faq_eyebrow": "Veelgestelde vragen", "faq_h2": "Vragen en antwoorden",
        "faq_lead": "De korte antwoorden op wat buurtbewoners, kopers en ondernemers het vaakst willen weten.",
        "faq": [
            ("Waar ligt Nieuw-Mathenesse?", "Nieuw-Mathenesse ligt in twee steden. In Schiedam gaat het om de Glasbuurt (West en Oost) op het terrein van de oude glasfabriek, tussen de Buitenhaven en de gemeentegrens. Aan de Rotterdamse kant ligt de Merwehaven, het eerste deel van M4H dat een woonwijk wordt."),
            ("Hoeveel woningen komen er?", "In totaal zo'n 3.800: ongeveer 1.300 in de Glasbuurt in Schiedam en ongeveer 2.500 in de Merwehaven in Rotterdam."),
            ("Wanneer zijn de eerste woningen klaar?", "De eerste woningen van ENTREE, de eerste fase van De Glasfabriek, moeten in september 2027 klaar zijn. Daarna volgen de volgende fases van De Glasfabriek en de Merwehaven."),
            ("Kan ik er nog een woning kopen of huren?", "ENTREE is uitverkocht; De Glasfabriek verkoopt nu KAFT. In de Glasbuurt is minimaal 30% sociale huur, waaronder 137 woningen van Woonplus. De Merwehaven krijgt woningen in alle prijsklassen. Bekijk de <a href=\"#{res}\">prijsklassen</a> voor wat sociaal, midden en duur betekent."),
            ("Wat kost parkeren?", "Sinds 1 mei 2026 is Schiedam-Nieuw-Mathenesse parkeersector F: €2,39 per uur, maandag tot en met zaterdag van 9.00 tot 23.00 uur. Nieuwe bewoners parkeren straks in buurtgarages. Ook Rotterdam voert in de Merwehaven betaald parkeren in."),
            ("Hoe kom ik er met het OV?", "Trams 1 en 11 rijden over de Rotterdamsedijk naar het Marconiplein, waar metrolijnen A, B en C stoppen. Aan de Marconistraat stopt de watertaxi. Station Schiedam Centrum is vijf minuten fietsen."),
            ("Wat gebeurt er met Glasbuurt-Oost?", "Glasbuurt-Oost krijgt 500 tot 580 woningen, waaronder zo'n 80 seniorenwoningen met zorg. De gemeente heeft er voorkeursrecht en zoekt in 2027 een ontwikkelaar."),
            ("Bij wie kan ik terecht met vragen over afval of de straat?", "Voor de Glasbuurt bij Gemeente Schiedam, telefoon 14 010. Voor de Merwehaven bij Gemeente Rotterdam, ook via 14 010."),
            ("Hoe blijf ik op de hoogte?", "Het <a href=\"#{news}\">nieuws</a> op deze site wordt elke week bijgewerkt met besluiten en berichten over het gebied. Wil je een seintje bij grote stappen, <a href=\"#{signup}\">meld je dan aan</a>."),
            ("Is dit een site van de gemeente of de ontwikkelaar?", "Nee. Dit is een onafhankelijk initiatief van een buurtbewoner. Officiële informatie vind je bij de gemeenten en ontwikkelaars; de links staan bij <a href=\"#{gov}\">Gemeente</a>."),
        ],
        "contact_eyebrow": "Contact", "contact_h2": "Neem contact op",
        "contact_lead": "Deze site is een onafhankelijk initiatief en wordt bijgehouden door een buurtbewoner. Mis je iets, klopt er iets niet, of wil je samenwerken? Mail naar <a href=\"mailto:{email}\">{email}</a>.",
        "contact_cards": [
            ("people", "Bewoners", "Tip, correctie of vraag over de buurt? Laat het weten, dan nemen we het mee.", "Vraag of tip over Nieuw-Mathenesse", "Mail een tip"),
            ("shop", "Ondernemers", "Wil je je bedrijf onder de aandacht brengen bij nieuwe bewoners, of samenwerken?", "Ondernemer in Nieuw-Mathenesse", "Mail ons"),
            ("tag", "Domein en partners", "Interesse in de domeinnamen of in een buurtplatform voor de Glasbuurt?", "Interesse in nieuwmathenesse.nl", "Doe een voorstel"),
        ],
        "footer_about_h": "Over deze site",
        "footer_about": "Een onafhankelijk informatieplatform over Nieuw-Mathenesse. Niet verbonden aan de gemeente Schiedam, de gemeente Rotterdam of een ontwikkelaar.",
        "footer_nav_h": "Navigatie",
        "footer_contact_h": "Contact",
        "footer_legal": "Informatie samengesteld uit openbare bronnen (bestemmingsplannen, gemeenteblad, verkoopinformatie). Aan deze site kunnen geen rechten worden ontleend. Laatst bijgewerkt: 4 december 2026. Deze site zelf plaatst geen cookies en volgt je niet.",
        "footer_by": "Een initiatief van <a href=\"https://rawfootage.nl\">RAW Footage</a>, Rotterdam.",
        "su_eyebrow": "Blijf op de hoogte", "su_h2": "Nieuws over jouw nieuwe buurt",
        "su_lead": "Ontvang een korte update als er iets verandert: verkoopstarts, besluiten van de gemeente, nieuwe voorzieningen en bouwnieuws uit de Glasbuurt en de Merwehaven.",
        "su_points": ["Hooguit een paar keer per kwartaal", "Alleen nieuws dat bij jou past", "Afmelden met één klik"],
        "su_email": "E-mailadres", "su_email_ph": "jij@voorbeeld.nl",
        "su_role": "Ik ben", "su_roles": [("bewoner", "Buurtbewoner"), ("woningzoeker", "Op zoek naar een woning"), ("ondernemer", "Ondernemer"), ("partner", "Ontwikkelaar of partner")],
        "su_area": "Interesse in", "su_areas": [("beide", "Glasbuurt en Merwehaven"), ("glasbuurt", "Glasbuurt (Schiedam)"), ("merwehaven", "Merwehaven (Rotterdam)")],
        "su_consent": "Ja, stuur mij updates over Nieuw-Mathenesse. Ik heb de <a href=\"/privacy/\">privacyverklaring</a> gelezen.",
        "su_submit": "Aanmelden",
        "su_ok": "Bijna klaar! Check je inbox en bevestig je aanmelding via de link in de e-mail.",
        "su_err": "Dat ging mis. Probeer het later nog eens of mail info@nieuwmathenesse.nl.",
        "su_invalid": "Vul een geldig e-mailadres in en vink de toestemming aan.",
        "su_wait": "Even geduld, we controleren nog of je geen robot bent. Probeer het over een paar seconden opnieuw.",
        "su_noscript": "Dit formulier werkt met JavaScript. Je kunt je ook aanmelden door te mailen naar <a href=\"mailto:{email}?subject=Aanmelden%20updates\">{email}</a>.",
        "privacy_path": "/privacy/", "privacy_h1": "Privacyverklaring",
        "nf_title": "Pagina niet gevonden", "nf_text": "Deze pagina bestaat niet (meer).", "nf_back": "Naar de homepage",
    },
    "en": {
        "lang": "en", "path": "/en/", "other": "/", "other_label": "NL", "this_label": "EN",
        "title": "Nieuw-Mathenesse | Glasbuurt & Merwehaven: living, working and plans",
        "description": "Independent information about the new neighbourhood in Nieuw-Mathenesse (Glasbuurt, Schiedam) and neighbouring Merwehaven (M4H, Rotterdam): housing, timeline, parking, municipality and business.",
        "skip": "Skip to content",
        "nav": [("#area", "The area"), ("#timeline", "Timeline"), ("#residents", "Residents"), ("#business", "Business"), ("#municipality", "Municipality"), ("#contact", "Contact")],
        "menu": "Menu", "nav_label": "Main menu",
        "sky_title": "Illustration of Nieuw-Mathenesse: windmill, factory sheds, chimney, silos, new homes and a crane by the water",
        "hero_eyebrow": "Schiedam & Rotterdam",
        "hero_h1": "A new neighbourhood on <em>old ground</em>",
        "hero_lead": "Nieuw-Mathenesse lies in two cities. In Schiedam the Glasbuurt is rising on the old glass factory site; in Rotterdam the Merwehaven is turning from fruit harbour into a city district. Together, around 3,800 new homes. Here you'll find what is being built, when, and what it means for residents and businesses.",
        "cta1": "See the timeline", "cta2": "Get updates",
        "hero_note": "Illustration, not the actual site",
        "stats": [("~3,800", "new homes across Nieuw-Mathenesse"), ("~1,300", "in the Glasbuurt, Schiedam"), ("~2,500", "in Merwehaven, Rotterdam"), ("7", "Schiedam distilleries in the area"), ("2035", "target vision for the Glasbuurt")],
        "area_eyebrow": "The area", "area_h2": "Where is Nieuw-Mathenesse?",
        "area_p": [
            "Nieuw-Mathenesse is the port area along the Nieuwe Maas between Schiedam's historic centre and Marconiplein in Rotterdam. The name comes from the former municipality of Oud- en Nieuw-Mathenesse, later split between the two cities. That's why Nieuw-Mathenesse still exists twice.",
            "<strong>In Schiedam</strong> it is an industrial estate with a history in glass and gin (jenever). The northern part becomes the <strong>Glasbuurt</strong>: green, low-traffic and mixed-use, part of the Dutch Distillers District. The rest stays a work area, home to seven distilleries.",
            "<strong>In Rotterdam</strong> Nieuw-Mathenesse is a neighbourhood in Delfshaven, better known as Merwe-Vierhavens (M4H). Once one of the world's largest fruit harbours, now the Rotterdam Makers District. <strong>Merwehaven</strong> is the first part to become a residential area.",
        ],
        "map_title": "Schematic map of Nieuw-Mathenesse and surroundings",
        "map_desc": "Glasbuurt-West and Glasbuurt-Oost lie between the Buitenhaven and the municipal border, south of the Rotterdamsedijk. To the east is Merwehaven in Rotterdam, to the north-east Marconiplein.",
        "map_caption": "Map and aerial photo: Kadaster / PDOK. Schiedam sub-areas after the Municipality of Schiedam's area map, Rotterdam after CBS 2023. Boundaries and some points are approximate; official boundaries are on the zoning maps.",
        "map_labels": {"centrum": "city centre", "west_sub": "former glass factory", "oost_sub": "Van Deventer triangle", "biz": "Industrial estate", "biz_sub": "incl. distilleries"},
        "legend": [
            ("#2c6e5f", "Glasbuurt-West", "The former glass factory site and the old VROM site, between Buitenhavenweg and Nieuw-Mathenesserstraat. Developed as De Glasfabriek by Blauwhoed and Dudok."),
            ("#7fb8a6", "Glasbuurt-Oost", "Between Nieuw-Mathenesserstraat, Van Deventerstraat and the Rotterdamsedijk. 500 to 580 homes, including 80 senior homes with care. The municipality plans to find a developer in 2027."),
            ("#cbb79a", "Distillery cluster", "Seven distilleries along the Schie and Buitenhaven, part of the Dutch Distillers District. Remains a work area."),
            ("#8aa0b0", "Gusto", "Business park on the Gustoweg. Remains a work area and is being modernised and made more sustainable."),
            ("#9bb89a", "Nieuwe Maas", "Business park on the river. Remains a work area and is being modernised and made more sustainable."),
            ("#b9482a", "Merwehaven (Rotterdam-Nieuw-Mathenesse)", "The first part of M4H to become a residential area: around 2,500 homes in all price ranges, 30,000 m² for small businesses, a school, GP practice, park and supermarket."),
        ],
        "news_eyebrow": "Latest news", "news_h2": "News from Nieuw-Mathenesse",
        "news_lead": "Short updates on decisions, construction and new places, always with a link to the source. Updated weekly.",
        "news_more": "Show older news", "news_less": "Show less", "news_src": "Source",
        "plan_eyebrow": "Timeline", "plan_h2": "From glass factory to city district",
        "plan_lead": "Key decisions and milestones. Future dates are expectations from developers or the municipality and may shift.",
        "timeline": [
            ("2017", "The glass factory closes after more than a hundred years, freeing up a large site in the middle of the city.", False),
            ("2021", "Schiedam and the Province of South Holland sign a live-work agreement: at least 1,000 homes, 30% social housing and 40% mid-market. In September the council adopts the Spatial Framework Nieuw-Mathenesse phase 1.", False),
            ("January 2022", "Blauwhoed and Dudok Real Estate sign the agreement for De Glasfabriek with the municipality.", False),
            ("June 2024", "Sales start for ENTREE, the first phase of De Glasfabriek (84 homes). Now sold out.", False),
            ("June 2024", "Zoning plan Glasbuurt-West adopted: 738 homes, about 23,000 m² for mixed business use, a hotel and amenities.", False),
            ("November 2024", "Rotterdam adopts the Merwe-Vierhavens zoning plan, allowing up to roughly 2,760 homes in Merwehaven.", False),
            ("December 2024", "Zoning plan Glasbuurt-Oost adopted. Corrective decision for Glasbuurt-West.", False),
            ("2025", "Municipal pre-emption right on Glasbuurt-Oost, so the municipality keeps control over the redevelopment.", False),
            ("November 2025", "Building agreement for the Accenttorens in Merwehaven: three residential towers with 300 social rental homes for Havensteder, Woonstad Rotterdam and Woonbron.", False),
            ("December 2025", "Construction starts on ENTREE, the first phase of De Glasfabriek.", False),
            ("January 2026", "Housing association Woonplus signs for 137 social rental homes in De Glasfabriek.", False),
            ("April 2026", "Businesses can apply for the sector F visitor scheme.", False),
            ("May 2026", "Paid parking in Nieuw-Mathenesse (sector F). Construction of the Scheepsloods starts. Decision on underground waste containers in the Glasbuurt.", False),
            ("June 2026", "Rotterdam amends parts of the Merwe-Vierhavens zoning plan with a corrective decision.", False),
            ("2026", "ENTREE is under construction. KAFT (178 homes, 42 of them for sale, including the Loodshuizen) is on sale, with construction planned to start in 2026. Rotterdam is tendering Havenhart in Merwehaven: about 150 homes, a small supermarket and workspace.", False),
            ("Late 2026", "Sales start for GLOED, phase 3 of De Glasfabriek: Het Havenhuis (28 apartments) and Het Atelier (43 apartments) on the Buitenhaven.", True),
            ("2027", "Construction of GLOED planned. Schiedam selects a developer for Glasbuurt-Oost. The first ENTREE homes are due to be ready in September 2027. In M4H, the listed Citrusveiling building is expected to reopen as the Citrusclub, a place for entrepreneurs and makers.", True),
            ("2035", "The vision in the framework: an enterprising, urban district connected to its history, with the Glasbuurt largely complete.", True),
        ],
        "res_eyebrow": "For (new) residents", "res_h2": "Living in Nieuw-Mathenesse",
        "res_lead": "Moving here, or already living next door? Good to know.",
        "media_eyebrow": "Videos", "media_h2": "Nieuw-Mathenesse on video",
        "media_lead": "Videos from the municipality, local media and archives, mostly in Dutch. They only load when you press play.",
        "media_play": "Play", "media_archive": "archive", "media_close": "Close video",
        "video": {"title": "What ENTREE, the first phase of De Glasfabriek, will look like", "sub": "3D animation by YUCONVR",
                  "play": "Play video", "note": "Video via YouTube (privacy-enhanced mode, youtube-nocookie.com). Starts muted when you scroll to it.",
                  "credit": "3D impression of ENTREE at De Glasfabriek, Schiedam. Video: YUCONVR Visual Solutions.", "yt": "Watch on YouTube"},
        "res_cards": [
            ("home", "Homes", "Buy and rent", "In the Glasbuurt at least 30% social rent (including 137 Woonplus homes), otherwise mostly owner-occupied homes in the middle and upper segments, plus about 80 senior homes. De Glasfabriek is currently selling KAFT. Merwehaven gets homes in all price ranges."),
            ("car", "Parking", "Low-traffic", "Since 1 May 2026 Schiedam's Nieuw-Mathenesse is parking sector F: €2.39 per hour, Monday to Saturday, 9:00 to 23:00. New residents will park in neighbourhood garages with EV charging. Rotterdam is also introducing paid parking in Merwehaven."),
            ("train", "Getting around", "Transit and bike", "Trams 1 and 11 run along the Rotterdamsedijk to Marconiplein, served by metro lines A, B and C. The water taxi stops at Marconistraat. Rotterdam Centraal is about 14 minutes away, The Hague about 31. Schiedam Centrum station is five minutes by bike."),
            ("bin", "Waste", "Underground", "The municipality is placing underground containers in the Glasbuurt. Questions about waste and public space go to the Municipality of Schiedam, phone 14 010."),
            ("park", "Green and water", "Glaspark & Dakpark", "The Glasbuurt gets the Glaspark city park with walking routes to the centre and the water. On the Rotterdam side there is the Dakpark, the Voedseltuin food garden, the tidal park in the Keilehaven and the Floating Farm at the head of Merwehaven."),
            ("people", "Amenities", "What's coming", "Merwehaven is planned to get a school, GP practice, park and neighbourhood supermarket. The Glasbuurt gets space for food and drink, culture and services, and a hotel at the silos is being studied. Schiedam's centre is within walking distance."),
        ],
        "price_h3": "Price ranges: what counts as social, mid-range or high-end?",
        "price_lead": "New builds are usually marketed by price range. These are the limits Rotterdam uses in 2026 on woneninrotterdam.nl. They are adjusted every year.",
        "price_cols": ("Range", "Rent per month", "Purchase price"),
        "price_rows": [("Social", "up to €923.93", "up to €236,000"), ("Mid-range", "€923.93 to €1,228.07", "€236,000 to €420,000"), ("High", "€1,228.07 to €1,600", "€420,000 to €645,000"), ("Top", "from €1,600", "from €645,000")],
        "price_examples": "For comparison, asking prices at De Glasfabriek (2026): KAFT apartments from about €330,000 (mid-range), a maisonette around €550,000 and Loodshuizen around €700,000 (high to top), ENTREE penthouses up to about €885,000. At least 30% of the Glasbuurt is social rent.",
        "price_caption": "New-build price ranges 2026",
        "biz_eyebrow": "For businesses", "biz_h2": "Working in Nieuw-Mathenesse",
        "biz_lead": "Nieuw-Mathenesse remains a place to work. On the Schiedam side there are seven distilleries, set to strengthen the area with tours, workshops and tastings. On the Rotterdam side, makers such as Studio Roosegaarde (Droomfabriek), Lightship Cider and Atelier Van Lieshout are based here.",
        "biz_cards": [
            ("shop", "Ground-floor space", "About 31,000 m² in the Glasbuurt is set aside for business, food and drink, culture and services, and about 30,000 m² in Merwehaven for small businesses. De Glasfabriek is looking for makers and creatives for workshops and pop-ups."),
            ("car", "Business parking", "Companies registered at a Nieuw-Mathenesse address get permits based on headcount. Their visitors park through the free visitor scheme at €1.14 per hour."),
            ("factory", "Makers District", "On the Rotterdam side, M4H is growing into a hub for manufacturing and innovation. Relevant for suppliers and creative businesses."),
            ("tag", "Advertise or partner?", "Running a business in or near the Glasbuurt and want to reach new residents? Get in touch."),
        ],
        "gov_eyebrow": "Municipality & sources", "gov_h2": "Official information",
        "gov_lead": "Nieuw-Mathenesse falls under two municipalities: the Glasbuurt under Schiedam, Merwehaven under Rotterdam (Delfshaven). For decisions, permits and objections, the official documents always apply. Most sources are in Dutch.",
        "gov_links": [
            ("https://www.schiedam.nl", "Municipality of Schiedam", "City office, Stadserf 1. Phone 14 010"),
            ("https://www.schiedam.nl/a-tot-z/nieuw-mathenesse", "Nieuw-Mathenesse on schiedam.nl", "Plans, maps, parking and contact (Dutch)"),
            ("https://www.deglasfabriek.com/", "De Glasfabriek", "Blauwhoed and Dudok: phases, sales and newsletter"),
            ("https://www.woneninrotterdam.nl/delfshaven/nieuw-mathenesse/", "Wonen in Rotterdam: Nieuw-Mathenesse", "Neighbourhood info and new builds in Merwehaven"),
            ("https://nieuwsbriefschiedam.nl/aanmelden/", "Municipality of Schiedam newsletter", "Stay informed (Dutch)"),
            ("https://omgevingswet.overheid.nl/regels-op-de-kaart", "Rules on the map", "Zoning plans Glasbuurt-West and -Oost"),
            ("https://zoek.officielebekendmakingen.nl", "Official publications", "Search for 'Nieuw-Mathenesse' or 'Glasbuurt'"),
            ("https://www.rotterdam.nl", "Municipality of Rotterdam", "Merwe-Vierhavens and Merwehaven"),
        ],
        "sale_eyebrow": "Domain for sale", "sale_h2": "These domain names are available",
        "sale_p": "nieuwmathenesse.nl and nieuw-mathenesse.nl are the most obvious addresses for an area where two cities are adding around 3,800 homes. They are available for acquisition or partnership.",
        "sale_for": "A good fit for:",
        "sale_list": ["property developers in the Glasbuurt and Merwehaven, and the future developer of Glasbuurt-Oost", "the Municipality of Schiedam or Rotterdam, for a neighbourhood or project site", "homeowners' associations, residents' groups and community platforms", "estate agents and sales teams of new-build projects"],
        "sale_extra": "We can also build and run the website or residents' platform.",
        "sale_cta": "Make an offer",
        "sale_subject": "Interest in nieuwmathenesse.nl",
        "faq_eyebrow": "FAQ", "faq_h2": "Questions and answers",
        "faq_lead": "Short answers to what neighbours, buyers and businesses ask most often.",
        "faq": [
            ("Where is Nieuw-Mathenesse?", "Nieuw-Mathenesse spans two cities. In Schiedam it is the Glasbuurt (West and East) on the site of the old glass factory, between the Buitenhaven and the municipal border. On the Rotterdam side lies Merwehaven, the first part of M4H to become a residential area."),
            ("How many homes are planned?", "Around 3,800 in total: about 1,300 in the Glasbuurt in Schiedam and about 2,500 in Merwehaven in Rotterdam."),
            ("When will the first homes be ready?", "The first homes of ENTREE, phase one of De Glasfabriek, are due to be ready in September 2027. Further phases of De Glasfabriek and Merwehaven follow after that."),
            ("Can I still buy or rent a home there?", "ENTREE is sold out; De Glasfabriek is currently selling KAFT. At least 30% of the Glasbuurt is social rent, including 137 Woonplus homes. Merwehaven gets homes in all price ranges. See the <a href=\"#{res}\">price ranges</a> for what social, mid and high mean."),
            ("What does parking cost?", "Since 1 May 2026 Schiedam's Nieuw-Mathenesse is parking sector F: €2.39 per hour, Monday to Saturday, 9:00 to 23:00. New residents will park in neighbourhood garages. Rotterdam is also introducing paid parking in Merwehaven."),
            ("How do I get there by public transport?", "Trams 1 and 11 run along the Rotterdamsedijk to Marconiplein, served by metro lines A, B and C. The water taxi stops at the Marconistraat. Schiedam Centrum station is a five-minute bike ride."),
            ("What is happening with Glasbuurt-Oost?", "Glasbuurt-Oost will get 500 to 580 homes, including about 80 senior homes with care. The municipality holds a pre-emption right and plans to select a developer in 2027."),
            ("Who do I contact about waste or the street?", "For the Glasbuurt, the Municipality of Schiedam on 14 010. For Merwehaven, the Municipality of Rotterdam, also on 14 010."),
            ("How do I stay informed?", "The <a href=\"#{news}\">news</a> on this site is updated weekly with decisions and announcements about the area. For a heads-up on major milestones, <a href=\"#{signup}\">sign up</a>."),
            ("Is this a municipal or developer website?", "No. This is an independent initiative by a local resident. Official information is with the municipalities and developers; the links are under <a href=\"#{gov}\">Municipality</a>."),
        ],
        "contact_eyebrow": "Contact", "contact_h2": "Get in touch",
        "contact_lead": "This site is an independent initiative maintained by a local resident. Missing something, spotted a mistake, or want to work together? Email <a href=\"mailto:{email}\">{email}</a>.",
        "contact_cards": [
            ("people", "Residents", "A tip, correction or question about the area? Let us know and we'll look into it.", "Question or tip about Nieuw-Mathenesse", "Send a tip"),
            ("shop", "Businesses", "Want to put your business in front of new residents, or work together?", "Business in Nieuw-Mathenesse", "Email us"),
            ("tag", "Domain and partners", "Interested in the domain names or a community platform for the Glasbuurt?", "Interest in nieuwmathenesse.nl", "Make an offer"),
        ],
        "footer_about_h": "About this site",
        "footer_about": "An independent information platform about Nieuw-Mathenesse. Not affiliated with the Municipality of Schiedam, the Municipality of Rotterdam or any developer.",
        "footer_nav_h": "Navigation",
        "footer_contact_h": "Contact",
        "footer_legal": "Compiled from public sources (zoning plans, municipal gazette, sales information). No rights can be derived from this site. Last updated: 4 December 2026. This site itself sets no cookies and does not track you.",
        "footer_by": "An initiative by <a href=\"https://rawfootage.nl\">RAW Footage</a>, Rotterdam.",
        "su_eyebrow": "Stay informed", "su_h2": "News about your new neighbourhood",
        "su_lead": "Get a short update when something changes: sales launches, council decisions, new amenities and construction news from the Glasbuurt and Merwehaven.",
        "su_points": ["A few times per quarter at most", "Only news that is relevant to you", "Unsubscribe with one click"],
        "su_email": "Email address", "su_email_ph": "you@example.com",
        "su_role": "I am", "su_roles": [("bewoner", "A local resident"), ("woningzoeker", "Looking for a home"), ("ondernemer", "A business owner"), ("partner", "A developer or partner")],
        "su_area": "Interested in", "su_areas": [("beide", "Glasbuurt and Merwehaven"), ("glasbuurt", "Glasbuurt (Schiedam)"), ("merwehaven", "Merwehaven (Rotterdam)")],
        "su_consent": "Yes, send me updates about Nieuw-Mathenesse. I have read the <a href=\"/en/privacy/\">privacy statement</a>.",
        "su_submit": "Sign up",
        "su_ok": "Almost done! Check your inbox and confirm via the link in the email.",
        "su_err": "Something went wrong. Please try again later or email info@nieuwmathenesse.nl.",
        "su_invalid": "Enter a valid email address and tick the consent box.",
        "su_wait": "Hold on, we're still checking that you're not a robot. Please try again in a few seconds.",
        "su_noscript": "This form needs JavaScript. You can also sign up by emailing <a href=\"mailto:{email}?subject=Sign%20up%20updates\">{email}</a>.",
        "privacy_path": "/en/privacy/", "privacy_h1": "Privacy statement",
        "nf_title": "Page not found", "nf_text": "This page doesn't exist (anymore).", "nf_back": "Go to the homepage",
    },
}

# Section ids per language (anchors differ so URLs read naturally).
IDS = {
    "nl": dict(area="gebied", plan="planning", news="nieuws", res="bewoners", media="beelden", biz="ondernemers", gov="gemeente", faq="vragen", sale="domein", contact="contact", signup="op-de-hoogte"),
    "en": dict(area="area", plan="timeline", news="news", res="residents", media="videos", biz="business", gov="municipality", faq="faq", sale="domain", contact="contact", signup="updates"),
}

# --------------------------------------------------------------------------- RENDER

def mailto(subject: str) -> str:
    from urllib.parse import quote
    return f"mailto:{EMAIL}?subject={quote(subject)}"


def head(c: dict, canonical: str, alt_nl: str, alt_en: str, title: str | None = None, noindex: bool = False, extra: str = "") -> str:
    t = html.escape(title or c["title"])
    d = html.escape(c["description"])
    og_locale = "nl_NL" if c["lang"] == "nl" else "en_GB"
    og_locale_alt = "en_GB" if c["lang"] == "nl" else "nl_NL"
    # JPEG on purpose: the one format every share crawler renders (see src/og.py)
    og_img = f"{DOMAIN}/og-{c['lang']}.jpg?v={OG_V}"
    og_alt = html.escape("Illustratie van de skyline van Nieuw-Mathenesse: molen, glasfabriek, schoorsteen, silo's en de Europoint-torens aan het water"
                         if c["lang"] == "nl" else
                         "Illustration of the Nieuw-Mathenesse skyline: windmill, glass factory, chimney, silos and the Europoint towers by the water")
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "@id": f"{DOMAIN}/#website", "url": f"{DOMAIN}/", "name": "Nieuw-Mathenesse",
             "inLanguage": ["nl", "en"], "publisher": {"@id": f"{DOMAIN}/#org"}},
            {"@type": "Organization", "@id": f"{DOMAIN}/#org", "name": "RAW Footage", "url": "https://rawfootage.nl",
             "email": EMAIL, "address": {"@type": "PostalAddress", "addressLocality": "Rotterdam", "addressCountry": "NL"}},
            {"@type": "WebPage", "url": canonical, "name": title or c["title"], "description": c["description"],
             "primaryImageOfPage": {"@type": "ImageObject", "url": f"{DOMAIN}/og-{c['lang']}.jpg", "width": 1200, "height": 630},
             "inLanguage": c["lang"], "dateModified": UPDATED_ISO, "isPartOf": {"@id": f"{DOMAIN}/#website"},
             "about": {"@type": "Place", "name": "Nieuw-Mathenesse",
                       "geo": {"@type": "GeoCoordinates", "latitude": 51.9135, "longitude": 4.4115},
                       "containedInPlace": [{"@type": "City", "name": "Schiedam"}, {"@type": "City", "name": "Rotterdam"}]}},
        ],
    }
    umami = (f'<script defer src="/u.js" data-website-id="{UMAMI_ID}" data-domains="nieuwmathenesse.nl" data-do-not-track="true"></script>\n'
             if UMAMI_ID and not noindex else "")
    robots = '<meta name="robots" content="noindex">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">'
    return f"""<!doctype html>
<html lang="{c['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
{robots}
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="nl" href="{alt_nl}">
<link rel="alternate" hreflang="en" href="{alt_en}">
<link rel="alternate" hreflang="x-default" href="{alt_nl}">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#f4f0e7">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/archivo-var.woff2" as="font" type="font/woff2" crossorigin>
<script src="/assets/theme.js?v={ASSET_V}"></script>
<link rel="stylesheet" href="/assets/tokens.css?v={ASSET_V}">
<link rel="stylesheet" href="/assets/site.css?v={ASSET_V}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Nieuw-Mathenesse">
<meta property="og:locale" content="{og_locale}">
<meta property="og:locale:alternate" content="{og_locale_alt}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:secure_url" content="{og_img}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{og_alt}">
<meta property="og:updated_time" content="{UPDATED_ISO}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{og_img}">
<meta name="twitter:image:alt" content="{og_alt}">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(',', ':'))}</script>
<script src="/assets/site.js?v={ASSET_V}" defer></script>
{umami}{extra}</head>
<body>
"""


def header(c: dict, lang_href_this: str, lang_href_other: str) -> str:
    nav = "".join(f'<li><a href="{h}">{html.escape(l)}</a></li>' for h, l in c["nav"])
    home = c["path"]
    other_lang = "en" if c["lang"] == "nl" else "nl"
    return f"""<a class="skip" href="#main">{c['skip']}</a>
<header class="site-header">
 <div class="wrap">
  <a class="brand" href="{home}" aria-label="Nieuw-Mathenesse home">{LOGO}<span>Nieuw-Mathenesse</span></a>
  <nav class="nav" aria-label="{c['nav_label']}">
   <button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu" title="{c['menu']}"><svg class="i-menu" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg><svg class="i-close" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg><span class="visually-hidden">{c['menu']}</span></button>
   <ul id="menu">{nav}</ul>
   <span class="lang"><span aria-current="true" lang="{c['lang']}">{c['this_label']}</span><a href="{lang_href_other}" hreflang="{other_lang}" lang="{other_lang}">{c['other_label']}</a></span><button class="theme-btn" type="button" hidden aria-pressed="false" aria-label="{'Donkere modus' if c['lang']=='nl' else 'Dark mode'}" title="{'Donkere modus' if c['lang']=='nl' else 'Dark mode'}"><svg class="i-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4 8 8 0 1 0 20 14.5z"/></svg><svg class="i-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>
  </nav>
 </div>
</header>
"""


def footer(c: dict) -> str:
    nav = "".join(f'<li><a href="{h}">{html.escape(l)}</a></li>' for h, l in c["nav"])
    other_lang_name = "English" if c["lang"] == "nl" else "Nederlands"
    return f"""<footer class="site-footer">
 <div class="wrap">
  <div><h2>{c['footer_about_h']}</h2><p>{c['footer_about']}</p><p>{c['footer_by']}</p></div>
  <div><h2>{c['footer_nav_h']}</h2><ul>{nav}<li><a href="{c['other']}">{other_lang_name}</a></li></ul></div>
  <div><h2>{c['footer_contact_h']}</h2><ul><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="{c['privacy_path']}">{c['privacy_h1']}</a></li><li>nieuwmathenesse.nl</li><li>nieuw-mathenesse.nl</li></ul></div>
  <p class="legal">{c['footer_legal']}</p>
 </div>
</footer>
</body>
</html>
"""


def page(c: dict) -> str:
    ids = IDS[c["lang"]]
    canonical = DOMAIN + c["path"]
    extra = (f'<link rel="stylesheet" href="/assets/leaflet/leaflet.css?v={ASSET_V}">\n'
             f'<script src="/assets/leaflet/leaflet.js?v={ASSET_V}" defer></script>\n'
             f'<script src="/assets/map-data.js?v={ASSET_V}" defer></script>\n'
             f'<script src="/assets/map.js?v={ASSET_V}" defer></script>\n'
             f'<script src="/assets/signup.js?v={ASSET_V}" defer></script>\n')
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": c["lang"],
              "mainEntity": [{"@type": "Question", "name": q,
                              "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a.format(**ids))}}
                             for q, a in c["faq"]]}
    extra += f'<script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False, separators=(",", ":"))}</script>\n'
    out = [head(c, canonical, DOMAIN + "/", DOMAIN + "/en/", extra=extra), header(c, c["path"], c["other"])]

    stats = "".join(f"<li><strong>{n}</strong><span>{html.escape(l)}</span></li>" for n, l in c["stats"])
    out.append(f"""<main id="main">
<section class="hero" aria-labelledby="h1" style="padding:0">
 <div class="wrap">
  <p class="eyebrow">{c['hero_eyebrow']}</p>
  <h1 id="h1">{c['hero_h1']}</h1>
  <p class="lead">{c['hero_lead']}</p>
  <div class="hero-ctas">
   <a class="btn btn-primary" href="#{ids['plan']}">{c['cta1']}</a>
   <a class="btn btn-ghost" href="#{ids['signup']}">{c['cta2']}</a>
  </div>
 </div>
 {SKYLINE.format(title=html.escape(c['sky_title']))}
 <span class="hero-note">{c['hero_note']}</span>
</section>
<div class="stats"><div class="wrap"><ul>{stats}</ul></div></div>
""")

    legend = "".join(f'<li><i style="background:{col}"></i><div><strong>{html.escape(n)}</strong><br><span class="muted small">{html.escape(t)}</span></div></li>'
                     for col, n, t in c["legend"])
    ml = {k: html.escape(v) for k, v in c["map_labels"].items()}
    area_p = "".join(f"<p>{p}</p>" for p in c["area_p"])
    out.append(f"""<section id="{ids['area']}" class="tone-l1" aria-labelledby="h-area">
 <div class="wrap">
  <div class="grid-2">
   <div>
    <p class="eyebrow">{c['area_eyebrow']}</p>
    <h2 id="h-area">{c['area_h2']}</h2>
    {area_p}
   </div>
   <ul class="legend">{legend}</ul>
  </div>
  <figure class="map-figure">
   <div id="nm-map" class="nm-map" data-email="{EMAIL}">{MAP.format(title=html.escape(c['map_title']), desc=html.escape(c['map_desc']), **ml)}</div>
   <figcaption>{c['map_caption']}</figcaption>
  </figure>
 </div>
</section>
""")

    tl = "".join(f'<li class="{"future" if fut else ""}"><time>{html.escape(d)}</time><p>{html.escape(t)}</p></li>' for d, t, fut in c["timeline"])
    out.append(f"""<section id="{ids['plan']}" class="tone-l2" aria-labelledby="h-plan">
 <div class="wrap">
  <p class="eyebrow">{c['plan_eyebrow']}</p>
  <h2 id="h-plan">{c['plan_h2']}</h2>
  <p class="lead">{c['plan_lead']}</p>
  <ol class="timeline">{tl}</ol>
 </div>
</section>
""")

    cards = "".join(f'<article class="card">{icon(i)}<span class="tag">{html.escape(tag)}</span><h3>{html.escape(h)}</h3><p>{html.escape(p)}</p></article>'
                    for i, h, tag, p in c["res_cards"])
    news_html = news_items(c["lang"])
    if news_html:
        more = (f'<button type="button" class="btn btn-ghost news-more" data-more="{html.escape(c["news_more"])}" data-less="{html.escape(c["news_less"])}">{html.escape(c["news_more"])}</button>'
                if news_html.count("<li") > 5 else "")
        out.append(f"""<section id="{ids['news']}" class="tone-l1" aria-labelledby="h-news">
 <div class="wrap">
  <p class="eyebrow">{c['news_eyebrow']}</p>
  <h2 id="h-news">{c['news_h2']}</h2>
  <p class="lead">{html.escape(c['news_lead'])}</p>
  <ol class="news" reversed data-src="{html.escape(c['news_src'])}">{news_html}</ol>
  {more}
 </div>
</section>
""")
    out.append(f"""<section id="{ids['res']}" class="tone-l2" aria-labelledby="h-res">
 <div class="wrap">
  <p class="eyebrow">{c['res_eyebrow']}</p>
  <h2 id="h-res">{c['res_h2']}</h2>
  <p class="lead">{c['res_lead']}</p>
  <figure class="video">
   <div class="video-frame" data-auto="1" data-yt="{YT_ID}" data-title="{html.escape(c['video']['title'])}">
    <button type="button" class="video-play" aria-label="{html.escape(c['video']['play'])}: {html.escape(c['video']['title'])}">
     <span class="video-poster" aria-hidden="true">{_poster()}</span>
     <span class="video-text"><strong>{html.escape(c['video']['title'])}</strong><span>{html.escape(c['video']['sub'])}</span></span>
     <span class="video-btn" aria-hidden="true"><svg viewBox="0 0 24 24" width="24" height="24"><path d="M8 6.82v10.36c0 .79.87 1.27 1.54.84l8.14-5.18a1 1 0 0 0 0-1.69L9.54 5.98A1 1 0 0 0 8 6.82z" fill="currentColor"/></svg></span>
     <span class="video-note">{html.escape(c['video']['note'])}</span>
    </button>
    <noscript><a class="btn btn-dark" href="https://www.youtube.com/watch?v={YT_ID}">{html.escape(c['video']['yt'])}</a></noscript>
   </div>
   <figcaption class="small muted">{html.escape(c['video']['credit'])} <a href="https://www.youtube.com/watch?v={YT_ID}">{html.escape(c['video']['yt'])}</a></figcaption>
  </figure>
  <div class="cards">{cards}</div>
  <div class="prices">
   <h3>{html.escape(c['price_h3'])}</h3>
   <p>{html.escape(c['price_lead'])}</p>
   <div class="table-wrap"><table>
    <caption class="visually-hidden">{html.escape(c['price_caption'])}</caption>
    <thead><tr>{"".join(f'<th scope="col">{html.escape(x)}</th>' for x in c['price_cols'])}</tr></thead>
    <tbody>{"".join(f'<tr><th scope="row">{html.escape(a)}</th><td>{html.escape(b)}</td><td>{html.escape(d)}</td></tr>' for a, b, d in c['price_rows'])}</tbody>
   </table></div>
   <p class="small muted">{html.escape(c['price_examples'])}</p>
  </div>
 </div>
</section>
""")

    gal = "".join(
        f'''<article class="card vcard">
   <div class="video-frame" data-yt="{vid}" data-title="{html.escape(nl if c['lang']=='nl' else en)}">
    <button type="button" class="video-play vthumb" aria-label="{html.escape(c['media_play'])}: {html.escape(nl if c['lang']=='nl' else en)}">
     <span class="video-btn" aria-hidden="true"><svg viewBox="0 0 24 24" width="24" height="24"><path d="M8 6.82v10.36c0 .79.87 1.27 1.54.84l8.14-5.18a1 1 0 0 0 0-1.69L9.54 5.98A1 1 0 0 0 8 6.82z" fill="currentColor"/></svg></span>
     <span class="vdur">{dur}</span>
    </button>
   </div>
   <h3>{html.escape(nl if c['lang']=='nl' else en)}</h3>
   <p>{html.escape(nnl if c['lang']=='nl' else nen)}</p>
   <p class="small muted">{html.escape(ch)} · {html.escape(c['media_archive'] if yr=='archief' else yr)} · <a href="https://www.youtube.com/watch?v={vid}">YouTube</a></p>
  </article>''' for vid, nl, en, ch, dur, yr, nnl, nen in GALLERY)
    out.append(f"""<section id="{ids['media']}" class="tone-l1" aria-labelledby="h-media">
 <div class="wrap">
  <p class="eyebrow">{c['media_eyebrow']}</p>
  <h2 id="h-media">{c['media_h2']}</h2>
  <p class="lead">{html.escape(c['media_lead'])}</p>
  <div class="cards vgrid">{gal}</div>
 </div>
</section>
""")
    bcards = "".join(f'<article class="card">{icon(i)}<h3>{html.escape(h)}</h3><p>{html.escape(p)}</p></article>' for i, h, p in c["biz_cards"])
    out.append(f"""<section id="{ids['biz']}" class="tone-d2" aria-labelledby="h-biz">
 <div class="wrap">
  <p class="eyebrow">{c['biz_eyebrow']}</p>
  <h2 id="h-biz">{c['biz_h2']}</h2>
  <p class="lead">{c['biz_lead']}</p>
  <div class="cards cards-tight">{bcards}</div>
 </div>
</section>
""")

    links = "".join(f'<li><a href="{u}" rel="noopener"><span>{html.escape(t)}<small>{html.escape(s)}</small></span></a></li>' for u, t, s in c["gov_links"])
    out.append(f"""<section id="{ids['gov']}" class="tone-l2" aria-labelledby="h-gov">
 <div class="wrap">
  <p class="eyebrow">{c['gov_eyebrow']}</p>
  <h2 id="h-gov">{c['gov_h2']}</h2>
  <p class="lead">{c['gov_lead']}</p>
  <ul class="links">{links}</ul>
 </div>
</section>
""")

    faq_items = "".join(
        f'<details class="faq-item"><summary>{html.escape(q)}</summary><p>{a.format(**ids)}</p></details>'
        for q, a in c["faq"])
    out.append(f"""<section id="{ids['faq']}" class="tone-l1" aria-labelledby="h-faq">
 <div class="wrap">
  <p class="eyebrow">{c['faq_eyebrow']}</p>
  <h2 id="h-faq">{c['faq_h2']}</h2>
  <p class="lead">{c['faq_lead']}</p>
  <div class="faq">{faq_items}</div>
 </div>
</section>
""")

    sale_list = "".join(f"<li>{html.escape(x)}</li>" for x in c["sale_list"])
    out.append(f"""<section id="{ids['sale']}" class="sale" aria-labelledby="h-sale">
 <div class="wrap grid-2">
  <div>
   <p class="eyebrow">{c['sale_eyebrow']}</p>
   <h2 id="h-sale">{c['sale_h2']}</h2>
   <div class="domains"><code>nieuwmathenesse.nl</code><code>nieuw-mathenesse.nl</code></div>
   <p>{c['sale_p']}</p>
   <a class="btn btn-dark" href="{mailto(c['sale_subject'])}">{c['sale_cta']}</a>
  </div>
  <div>
   <p><strong>{c['sale_for']}</strong></p>
   <ul>{sale_list}</ul>
   <p>{c['sale_extra']}</p>
  </div>
 </div>
</section>
""")

    roles = "".join(f'<label class="chip"><input type="radio" name="role" value="{v}" required{" checked" if i == 0 else ""}><span>{html.escape(l)}</span></label>' for i, (v, l) in enumerate(c["su_roles"]))
    areas = "".join(f'<option value="{v}">{html.escape(l)}</option>' for v, l in c["su_areas"])
    out.append(f"""<section id="{ids['signup']}" class="signup tone-d1" aria-labelledby="h-signup">
 <div class="wrap grid-2">
  <div>
   <p class="eyebrow">{c['su_eyebrow']}</p>
   <h2 id="h-signup">{c['su_h2']}</h2>
   <p class="lead">{c['su_lead']}</p>
   <ul class="ticks">{"".join(f"<li>{html.escape(x)}</li>" for x in c['su_points'])}</ul>
  </div>
  <form class="su-form" action="{SIGNUP_URL}" method="post" novalidate data-lang="{c['lang']}" data-ok="{html.escape(c['su_ok'])}" data-err="{html.escape(c['su_err'])}" data-invalid="{html.escape(c['su_invalid'])}" data-wait="{html.escape(c['su_wait'])}">
   <label for="su-email">{c['su_email']}</label>
   <input id="su-email" name="email" type="email" autocomplete="email" inputmode="email" required placeholder="{c['su_email_ph']}">
   <fieldset><legend>{c['su_role']}</legend><div class="chips">{roles}</div></fieldset>
   <label for="su-area">{c['su_area']}</label>
   <select id="su-area" name="area">{areas}</select>
   <div class="hp" aria-hidden="true"><label for="su-web">Website</label><input id="su-web" name="website" type="text" tabindex="-1" autocomplete="off"></div>
   <label class="consent"><input type="checkbox" name="consent" value="yes" required> <span>{c['su_consent']}</span></label>
   <input type="hidden" name="lang" value="{c['lang']}">
   <div class="ts-slot"></div>
   <button class="btn btn-primary" type="submit">{c['su_submit']}</button>
   <p class="su-msg" role="status" aria-live="polite"></p>
   <noscript><p class="small">{c['su_noscript'].format(email=EMAIL)}</p></noscript>
  </form>
 </div>
</section>
""")

    ccards = "".join(f'<article class="card">{icon(i)}<h3>{html.escape(h)}</h3><p>{html.escape(p)}</p><a class="btn btn-dark" href="{mailto(subj)}">{html.escape(btn)}</a></article>'
                     for i, h, p, subj, btn in c["contact_cards"])
    out.append(f"""<section id="{ids['contact']}" class="tone-l1" aria-labelledby="h-contact">
 <div class="wrap">
  <p class="eyebrow">{c['contact_eyebrow']}</p>
  <h2 id="h-contact">{c['contact_h2']}</h2>
  <p class="lead">{c['contact_lead'].format(email=EMAIL)}</p>
  <div class="cards contact-cards">{ccards}</div>
 </div>
</section>
</main>
<dialog class="vmodal" aria-label="Video">
 <div class="vmodal-box">
  <div class="vmodal-head"><p class="vmodal-title"></p><button type="button" class="vmodal-close" aria-label="{html.escape(c['media_close'])}"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg></button></div>
  <div class="vmodal-frame"></div>
 </div>
</dialog>
""")
    out.append(footer(c))
    return "".join(out)


PRIVACY = {
    "nl": {
        "title": "Privacyverklaring | Nieuw-Mathenesse",
        "intro": "nieuwmathenesse.nl is een onafhankelijk initiatief van RAW Footage (eenmanszaak), Franselaan 236c, 3028 AP Rotterdam, KvK 53329546. Wij zijn verantwoordelijk voor de verwerking van je gegevens. Vragen? Mail naar <a href=\"mailto:{email}\">{email}</a>.",
        "sections": [
            (("Geen cookies, alleen anonieme tellingen", "Deze site plaatst geen cookies en gebruikt geen advertentiepixels of social media-plugins. We tellen bezoeken met Umami, open-source statistieksoftware die op onze eigen server draait. Umami gebruikt geen cookies, bewaart geen IP-adressen en maakt geen profielen: we zien alleen totalen, zoals het aantal bezoeken, welke pagina's bekeken worden en via welke site bezoekers binnenkomen. Staat Do Not Track aan in je browser, dan tel je niet mee. Lettertypes en scripts komen van onze eigen server, met uitzondering van de kaart, de video en de spambeveiliging hieronder.")
             if UMAMI_ID else
             ("Geen eigen cookies, geen tracking", "Deze site plaatst zelf geen cookies en gebruikt geen analytics, advertentiepixels of social media-plugins. Lettertypes en scripts komen van onze eigen server, met uitzondering van de kaart, de video en de spambeveiliging hieronder.")),
            ("Kaart", "De interactieve kaart laadt kaarttegels en luchtfoto's van PDOK, de kaartendienst van het Kadaster (Nederlandse overheid). Daarbij ziet PDOK, zoals elke webserver, het IP-adres van je browser. PDOK plaatst geen cookies."),
            ("Video", "De video's op deze site staan op YouTube en laden in de privacymodus (youtube-nocookie.com). De video over De Glasfabriek bij Wonen laadt als je ernaar scrollt (of op afspelen klikt) en speelt dan zonder geluid af; de video's onder Beelden laden pas als je op afspelen klikt. Vanaf dat moment verwerkt Google (YouTube) gegevens zoals je IP-adres en kan het gegevens op je apparaat opslaan, volgens het privacybeleid van Google. Scroll je niet tot die video en klik je nergens op afspelen, dan maakt de pagina geen verbinding met YouTube."),
            ("Spambeveiliging", "Het aanmeldformulier gebruikt Cloudflare Turnstile om robots tegen te houden. Turnstile wordt pas geladen als je het formulier gebruikt. Cloudflare verwerkt daarbij technische gegevens zoals je IP-adres en browserkenmerken, alleen om te controleren of je een mens bent. Turnstile plaatst geen advertentie- of trackingcookies."),
            ("Aanmelden voor updates", "Als je je aanmeldt, verwerken we je e-mailadres, je antwoord op 'ik ben' en 'interesse in', je taal en het moment van aanmelden en bevestigen. Grondslag: jouw toestemming. Je aanmelding is pas actief nadat je de bevestigingsmail hebt bevestigd (double opt-in)."),
            ("Waarvoor", "Alleen om je updates over Nieuw-Mathenesse te sturen, afgestemd op je interesse. We verkopen of delen je gegevens niet. In gesprekken met partners, bijvoorbeeld over de domeinnamen, noemen we hooguit geanonimiseerde totalen, zoals het aantal aanmeldingen."),
            ("Wie verwerkt je gegevens", "Het formulier gaat naar onze eigen automatiseringsserver (n8n, gehost bij Netcup in Duitsland). Je contactgegevens en de mails lopen via Brevo (Sendinblue SAS, Frankrijk). Met beide partijen gelden verwerkersafspraken; de gegevens blijven in de EU."),
            ("Hoe lang", "Zolang je aangemeld bent. Na afmelden verwijderen we je gegevens, met uitzondering van een afmeldregistratie zodat je niet opnieuw mail krijgt. Bevestig je niet, dan word je niet toegevoegd en sturen we je niets. De webserver bewaart technische logbestanden (waaronder IP-adressen) kort, voor beveiliging en het oplossen van storingen."),
            ("Jouw rechten", "Je kunt je altijd afmelden via de link onderaan elke mail. Je hebt recht op inzage, correctie, verwijdering, beperking en overdracht van je gegevens, en je kunt je toestemming intrekken. Mail daarvoor naar <a href=\"mailto:{email}\">{email}</a>. Ben je het niet eens met hoe we met je gegevens omgaan, dan kun je een klacht indienen bij de Autoriteit Persoonsgegevens."),
        ],
        "updated": "Laatst bijgewerkt: 4 december 2026.",
        "back": "Terug naar de homepage",
    },
    "en": {
        "title": "Privacy statement | Nieuw-Mathenesse",
        "intro": "nieuwmathenesse.nl is an independent initiative by RAW Footage (sole proprietorship), Franselaan 236c, 3028 AP Rotterdam, Netherlands, Chamber of Commerce 53329546. We are responsible for processing your data. Questions? Email <a href=\"mailto:{email}\">{email}</a>.",
        "sections": [
            (("No cookies, only anonymous counts", "This site sets no cookies and uses no ad pixels or social media plugins. We count visits with Umami, open-source analytics software running on our own server. Umami uses no cookies, stores no IP addresses and builds no profiles: we only see totals, such as the number of visits, which pages are viewed and which site visitors came from. If Do Not Track is on in your browser, you are not counted. Fonts and scripts are served from our own server, except for the map, the video and spam protection described below.")
             if UMAMI_ID else
             ("No cookies of our own, no tracking", "This site sets no cookies of its own and uses no analytics, ad pixels or social media plugins. Fonts and scripts are served from our own server, except for the map, the video and spam protection described below.")),
            ("Map", "The interactive map loads map tiles and aerial photos from PDOK, the map service of the Dutch Land Registry (Kadaster, Dutch government). Like any web server, PDOK sees your browser's IP address. PDOK sets no cookies."),
            ("Video", "The videos on this site are hosted on YouTube and load in privacy-enhanced mode (youtube-nocookie.com). The De Glasfabriek video in the residents section loads when you scroll to it (or click play) and plays muted; the videos under Videos only load when you press play. From that moment Google (YouTube) processes data such as your IP address and may store data on your device, under Google's privacy policy. If you never scroll to that video and press no play button, the page makes no connection to YouTube."),
            ("Spam protection", "The sign-up form uses Cloudflare Turnstile to keep robots out. Turnstile is only loaded once you use the form. Cloudflare processes technical data such as your IP address and browser characteristics, only to check that you are human. Turnstile sets no advertising or tracking cookies."),
            ("Signing up for updates", "When you sign up we process your email address, your answers to 'I am' and 'interested in', your language and the time of sign-up and confirmation. Legal basis: your consent. Your sign-up only becomes active after you confirm via the confirmation email (double opt-in)."),
            ("What for", "Only to send you updates about Nieuw-Mathenesse, matched to your interest. We do not sell or share your data. In conversations with partners, for example about the domain names, we mention anonymised totals at most, such as the number of subscribers."),
            ("Who processes your data", "The form is sent to our own automation server (n8n, hosted by Netcup in Germany). Your contact details and the emails go through Brevo (Sendinblue SAS, France). Data processing agreements are in place with both; the data stays in the EU."),
            ("How long", "For as long as you are subscribed. After unsubscribing we delete your data, except for an unsubscribe record so you don't receive mail again. If you don't confirm, you are not added and we send you nothing. The web server keeps technical log files (including IP addresses) briefly, for security and troubleshooting."),
            ("Your rights", "You can unsubscribe at any time via the link at the bottom of every email. You have the right to access, correct, delete, restrict and port your data, and to withdraw your consent. Email <a href=\"mailto:{email}\">{email}</a>. If you disagree with how we handle your data, you can file a complaint with the Dutch Data Protection Authority (Autoriteit Persoonsgegevens)."),
        ],
        "updated": "Last updated: 4 December 2026.",
        "back": "Back to the homepage",
    },
}


def privacy_page(lang: str) -> str:
    c, pv = CONTENT[lang], PRIVACY[lang]
    url = DOMAIN + c["privacy_path"]
    secs = "".join(f"<h2>{html.escape(h)}</h2><p>{t.format(email=EMAIL)}</p>" for h, t in pv["sections"])
    other = CONTENT["en" if lang == "nl" else "nl"]
    return (head(c, url, DOMAIN + "/privacy/", DOMAIN + "/en/privacy/", title=pv["title"])
            + header(c, c["privacy_path"], other["privacy_path"])
            + f"""<main id="main"><section><div class="wrap prose">
<p class="eyebrow">nieuwmathenesse.nl</p><h1>{c['privacy_h1']}</h1>
<p class="lead">{pv['intro'].format(email=EMAIL)}</p>
{secs}
<p class="small muted">{pv['updated']}</p>
<p><a class="btn btn-dark" href="{c['path']}">{pv['back']}</a></p>
</div></section></main>
""" + footer(c))


CONFIRMED = {
    "nl": {"path": "/bevestigd/", "title": "Aanmelding bevestigd | Nieuw-Mathenesse", "h1": "Je bent aangemeld",
           "text": "Bedankt voor het bevestigen. Je ontvangt voortaan updates over Nieuw-Mathenesse. Afmelden kan altijd via de link onderaan elke mail.",
           "back": "Terug naar de site"},
    "en": {"path": "/en/confirmed/", "title": "Subscription confirmed | Nieuw-Mathenesse", "h1": "You're subscribed",
           "text": "Thanks for confirming. You'll now receive updates about Nieuw-Mathenesse. You can unsubscribe at any time via the link at the bottom of every email.",
           "back": "Back to the site"},
}


def confirmed_page(lang: str) -> str:
    c, cf = CONTENT[lang], CONFIRMED[lang]
    other = CONFIRMED["en" if lang == "nl" else "nl"]
    return (head(c, DOMAIN + cf["path"], DOMAIN + CONFIRMED["nl"]["path"], DOMAIN + CONFIRMED["en"]["path"], title=cf["title"], noindex=True)
            + header(c, cf["path"], other["path"])
            + f"""<main id="main"><section><div class="wrap prose">
<p class="eyebrow">nieuwmathenesse.nl</p><h1>{cf['h1']}</h1>
<p class="lead">{cf['text']}</p>
<p><a class="btn btn-dark" href="{c['path']}">{cf['back']}</a></p>
</div></section></main>
""" + footer(c))


def not_found() -> str:
    nl, en = CONTENT["nl"], CONTENT["en"]
    return (head(nl, DOMAIN + "/404.html", DOMAIN + "/", DOMAIN + "/en/", title=f"404 | {nl['nf_title']}", noindex=True)
            + header(nl, "/", "/en/")
            + f"""<main id="main"><section><div class="wrap">
<p class="eyebrow">404</p><h1>{nl['nf_title']}</h1><p class="lead">{nl['nf_text']} <span lang="en" class="muted">{en['nf_text']}</span></p>
<p><a class="btn btn-dark" href="/">{nl['nf_back']}</a> <a class="btn btn-ghost" href="/en/" lang="en">{en['nf_back']}</a></p>
</div></section></main>
""" + footer(nl))


def external_new_tab(doc: str) -> str:
    """Open every link to another site in a new tab (mailto and own-domain links untouched)."""
    import re
    def fix(m):
        tag = m.group(0)
        if "target=" in tag:
            return tag
        tag = re.sub(r'\srel="[^"]*"', "", tag)
        return tag[:-1] + ' target="_blank" rel="noopener noreferrer">'
    return re.sub(r'<a\s[^>]*href="https?://(?!nieuwmathenesse\.nl)[^"]*"[^>]*>', fix, doc)


def write(path: Path, doc: str) -> None:
    path.write_text(external_new_tab(doc), encoding="utf-8")


def _plain(t: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", t)).strip()


def llms_txt() -> str:
    """llms.txt (llmstxt.org): a plain-markdown summary for AI assistants, generated from CONTENT."""
    c, n = CONTENT["en"], CONTENT["nl"]
    ie, inl = IDS["en"], IDS["nl"]
    L = [f"# Nieuw-Mathenesse", "", f"> {_plain(c['hero_lead'])}", "",
         "Independent, non-commercial information site about the new neighbourhood in Nieuw-Mathenesse: "
         "the Glasbuurt in Schiedam and Merwehaven (M4H) in Rotterdam. Available in Dutch (default) and English. "
         f"Last updated {UPDATED_ISO}. Official plans and decisions are published by the municipalities; "
         "this site summarises them and links to the sources.", "",
         "## Key facts", ""]
    L += [f"- {v}: {_plain(k)}" for v, k in ((s[0], s[1]) for s in c["stats"])]
    L += [f"- {_plain(x[1])}: {_plain(x[2])}" for x in c["legend"]]
    L += ["", "## Area", ""] + [_plain(x) for x in c["area_p"]]
    L += ["", "## Timeline", ""] + [f"- {d}: {_plain(t)}" for d, t, *_ in c["timeline"]]
    L += ["", "## For residents", ""] + [f"- {_plain(x[1])}: {_plain(x[-1])}" for x in c["res_cards"]]
    L += ["", "Price ranges (Rotterdam definitions, 2026):", ""]
    L += [f"- {r[0]}: rent {r[1]}, purchase {r[2]}" for r in c["price_rows"]]
    L += ["", _plain(c["price_examples"]), "", "## For businesses", ""]
    L += [f"- {_plain(x[1])}: {_plain(x[-1])}" for x in c["biz_cards"]]
    L += ["", "## Pages", "",
          f"- [Nieuw-Mathenesse (Nederlands)]({DOMAIN}/): main page in Dutch",
          f"- [Nieuw-Mathenesse (English)]({DOMAIN}/en/): main page in English",
          f"- [Area and interactive map]({DOMAIN}/en/#{ie['area']}): Glasbuurt, Merwehaven, points of interest, transit",
          f"- [Timeline]({DOMAIN}/en/#{ie['plan']}): construction and planning milestones",
          f"- [Residents]({DOMAIN}/en/#{ie['res']}): housing, prices, parking, transit, waste, green space",
          f"- [Business]({DOMAIN}/en/#{ie['biz']}): commercial space and opportunities",
          f"- [Updates sign-up]({DOMAIN}/en/#{ie['signup']}): email updates (double opt-in)",
          f"- [Privacy]({DOMAIN}{c['privacy_path']}): privacy statement",
          "", "## Official sources", ""]
    L += [f"- [{_plain(t)}]({u}): {_plain(d)}" for u, t, d in c["gov_links"]]
    L += ["", "## Domain for sale", "", _plain(c["sale_p"]), "",
          "Of interest to:", ""] + [f"- {_plain(x)}" for x in c["sale_list"]]
    L += ["", _plain(c["sale_extra"]), "", "## Contact", "", f"- Email: {EMAIL}",
          f"- [Contact section]({DOMAIN}/en/#{ie['contact']})", "",
          "## Optional", "",
          f"- [Map data (JS)]({DOMAIN}/assets/map-data.js): area outlines and points of interest with bilingual descriptions",
          f"- [Sitemap]({DOMAIN}/sitemap.xml)", ""]
    return "\n".join(L)


def main() -> None:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    try:
        import tokens  # needs: pip install materialyoucolor
        tokens.write(PUBLIC / "assets" / "tokens.css")
    except ImportError:
        print("note: materialyoucolor not installed, keeping the existing assets/tokens.css")
    write(PUBLIC / "index.html", page(CONTENT["nl"]))
    (PUBLIC / "en").mkdir(exist_ok=True)
    write(PUBLIC / "en" / "index.html", page(CONTENT["en"]))
    write(PUBLIC / "404.html", not_found())
    for lg in ("nl", "en"):
        d = PUBLIC / CONTENT[lg]["privacy_path"].strip("/")
        d.mkdir(parents=True, exist_ok=True)
        write(d / "index.html", privacy_page(lg))
        d2 = PUBLIC / CONFIRMED[lg]["path"].strip("/")
        d2.mkdir(parents=True, exist_ok=True)
        write(d2 / "index.html", confirmed_page(lg))
    (PUBLIC / "favicon.svg").write_text(LOGO.replace('aria-hidden="true" focusable="false"', 'xmlns="http://www.w3.org/2000/svg"'), encoding="utf-8")
    (PUBLIC / "site.webmanifest").write_text(json.dumps({
        "name": "Nieuw-Mathenesse", "short_name": "Nieuw-Mathenesse", "start_url": "/", "display": "browser",
        "background_color": "#f4f0e7", "theme_color": "#12202a",
        "icons": [{"src": "/favicon.svg", "sizes": "any", "type": "image/svg+xml"}],
    }, indent=1), encoding="utf-8")
    (PUBLIC / "llms.txt").write_text(llms_txt(), encoding="utf-8")
    (PUBLIC / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8")
    alts = (f'<xhtml:link rel="alternate" hreflang="nl" href="{DOMAIN}/"/>'
            f'<xhtml:link rel="alternate" hreflang="en" href="{DOMAIN}/en/"/>')
    (PUBLIC / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        f'<url><loc>{DOMAIN}/</loc><lastmod>{UPDATED_ISO}</lastmod>{alts}</url>\n'
        f'<url><loc>{DOMAIN}/en/</loc><lastmod>{UPDATED_ISO}</lastmod>{alts}</url>\n'
        f'<url><loc>{DOMAIN}/privacy/</loc><lastmod>{UPDATED_ISO}</lastmod></url>\n'
        f'<url><loc>{DOMAIN}/en/privacy/</loc><lastmod>{UPDATED_ISO}</lastmod></url>\n'
        '</urlset>\n', encoding="utf-8")
    wk = PUBLIC / ".well-known"
    wk.mkdir(exist_ok=True)
    (wk / "security.txt").write_text(f"Contact: mailto:{EMAIL}\nExpires: 2027-12-31T23:00:00.000Z\nPreferred-Languages: nl, en\n", encoding="utf-8")
    print("built:", ", ".join(str(p.relative_to(ROOT)) for p in sorted(PUBLIC.rglob("*")) if p.is_file()))


if __name__ == "__main__":
    main()
