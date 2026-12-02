#!/usr/bin/env python3
"""Build nieuwmathenesse.nl (NL + EN) into ../public.

Usage: python3 src/build.py
All copy lives in CONTENT below. Edit, rebuild, commit, then `git pull` on the VPS.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
DOMAIN = "https://nieuwmathenesse.nl"
EMAIL = "info@nieuwmathenesse.nl"
UPDATED_ISO = "2026-12-02"

# --------------------------------------------------------------------------- SVG

LOGO = """<svg viewBox="0 0 40 40" aria-hidden="true" focusable="false"><rect width="40" height="40" rx="4" fill="#12202a"/><path d="M6 32V20l7-5v5l7-5v5l7-5v17z" fill="#7fb8a6"/><rect x="29" y="7" width="5" height="25" fill="#b9482a"/><path d="M4 33h32" stroke="#f4f0e7" stroke-width="2"/></svg>"""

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
SKYLINE = """<svg class="skyline" viewBox="0 0 1440 300" preserveAspectRatio="xMidYMax slice" role="img" aria-labelledby="sky-t">
<title id="sky-t">{title}</title>
<defs>
 <linearGradient id="g-water" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#1d3a4a"/><stop offset="1" stop-color="#12202a"/></linearGradient>
 <linearGradient id="g-glass" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#7fb8a6" stop-opacity=".95"/><stop offset="1" stop-color="#2c6e5f" stop-opacity=".9"/></linearGradient>
</defs>
<g fill="#24404f">
 <rect x="0" y="190" width="1440" height="60"/>
 <path d="M60 190v-70h40v-20h30v90zM150 190v-55h70v55z"/>
 <path d="M1180 190v-60l30-20 30 20v60zM1260 190v-85h45v85zM1320 190v-40h120v40z"/>
</g>
<!-- mill -->
<g transform="translate(250 60)" fill="#2e5161">
 <path d="M18 130 26 40h20l8 90z"/><path d="M24 40h24l-12-14z"/>
 <g transform="translate(36 34)" stroke="#2e5161" stroke-width="5"><path d="M0 0-38-38M0 0 38-38M0 0-38 38M0 0 38 38"/></g>
</g>
<!-- sawtooth sheds (loodsen) -->
<g fill="url(#g-glass)">
 <path d="M380 190v-45l40-28v28l40-28v28l40-28v28l40-28v28l40-28v73z"/>
</g>
<g fill="#f4f0e7" opacity=".18"><path d="M420 145v-20l8-6v26zM460 145v-20l8-6v26zM500 145v-20l8-6v26zM540 145v-20l8-6v26zM580 145v-20l8-6v26z"/></g>
<!-- chimney + factory -->
<g fill="#b9482a"><rect x="640" y="20" width="26" height="170"/><rect x="636" y="20" width="34" height="10"/></g>
<g fill="#e07a52" opacity=".55"><rect x="636" y="60" width="34" height="5"/><rect x="636" y="100" width="34" height="5"/></g>
<g fill="#2e5161"><path d="M680 190v-80h120v80zM700 110V95h80v15z"/></g>
<g fill="#7fb8a6" opacity=".6"><rect x="695" y="125" width="18" height="24"/><rect x="723" y="125" width="18" height="24"/><rect x="751" y="125" width="18" height="24"/><rect x="779" y="125" width="10" height="24"/></g>
<!-- silos -->
<g fill="#3a6070"><rect x="830" y="70" width="34" height="120" rx="17"/><rect x="868" y="70" width="34" height="120" rx="17"/><rect x="906" y="70" width="34" height="120" rx="17"/><rect x="826" y="60" width="118" height="14"/></g>
<!-- new homes (stepped blocks) -->
<g fill="#f4f0e7" opacity=".92"><path d="M960 190v-95h60v95zM1025 190v-130h48v130zM1078 190v-70h70v70z"/></g>
<g fill="#12202a" opacity=".35"><path d="M970 105h10v10h-10zM990 105h10v10h-10zM970 130h10v10h-10zM990 130h10v10h-10zM1035 75h8v10h-8zM1052 75h8v10h-8zM1035 100h8v10h-8zM1052 100h8v10h-8zM1035 125h8v10h-8zM1052 125h8v10h-8zM1090 135h12v10h-12zM1115 135h12v10h-12z"/></g>
<!-- crane -->
<g stroke="#e07a52" stroke-width="4" fill="none"><path d="M1340 190V40M1290 48h130M1340 40l-50 8M1340 40l80 8M1405 48v40"/></g>
<rect x="1398" y="88" width="14" height="10" fill="#e07a52"/>
<!-- water -->
<rect x="0" y="190" width="1440" height="110" fill="url(#g-water)"/>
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
<text x="600" y="255" font-size="12" fill="#ffe3d6" font-family="Archivo, sans-serif">M4H, Rotterdam</text>
<!-- Mathenesse (Rotterdam) -->
<rect x="580" y="40" width="200" height="95" rx="6" fill="#d6cdbb"/>
<text x="600" y="80" font-size="15" font-weight="700" fill="#12202a" font-family="Archivo, sans-serif">Oud-Mathenesse /</text>
<text x="600" y="100" font-size="15" font-weight="700" fill="#12202a" font-family="Archivo, sans-serif">Witte Dorp</text>
<text x="600" y="120" font-size="12" fill="#12202a" font-family="Archivo, sans-serif">Rotterdam-Delfshaven</text>
<!-- Marconiplein -->
<circle cx="740" cy="160" r="9" fill="#12202a"/><text x="660" y="185" font-size="12" font-weight="700" fill="#12202a" font-family="Archivo, sans-serif">Marconiplein (M)</text>
<!-- tram -->
<path d="M120 215C300 185 520 160 740 160" stroke="#12202a" stroke-width="1.5" stroke-dasharray="2 4" fill="none"/>
<text x="610" y="152" font-size="11" fill="#12202a" font-family="Archivo, sans-serif">tram 21 / 24</text>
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
        "hero_lead": "Waar ruim honderd jaar glas werd gemaakt, verrijst de Glasbuurt: zo'n 1.300 woningen, werkruimte en voorzieningen op de grens van Schiedam en Rotterdam. Hier vind je wat er gebouwd wordt, wanneer, en wat het betekent voor bewoners en ondernemers.",
        "cta1": "Bekijk de planning", "cta2": "Tips of vragen? Mail ons",
        "hero_note": "Illustratie, geen echte situatie",
        "stats": [("~1.300", "nieuwe woningen in de Glasbuurt"), ("738", "woningen in Glasbuurt-West (bestemmingsplan 2024)"), ("~500", "woningen in Glasbuurt-Oost"), ("~2.800", "woningen mogelijk in Merwehaven, Rotterdam"), ("2035", "streefbeeld voor heel Nieuw-Mathenesse")],
        "area_eyebrow": "Het gebied", "area_h2": "Waar ligt Nieuw-Mathenesse?",
        "area_p": [
            "Nieuw-Mathenesse is van oudsher een bedrijventerrein langs de Nieuwe Maas, tussen het centrum van Schiedam en de Rotterdamse havens. De naam gaat terug op de voormalige gemeente Oud- en Nieuw-Mathenesse, die later verdeeld is tussen Schiedam en Rotterdam.",
            "Het noordelijke deel, rond de voormalige glasfabriek, verandert in een gemengde woon-werkwijk: de <strong>Glasbuurt</strong>. Die hoort bij de Schiedamse wijk Oost. Het zuidelijke deel blijft grotendeels bedrijventerrein, met onder meer de distilleerderijen. Direct over de gemeentegrens transformeert Rotterdam de <strong>Merwehaven</strong>, onderdeel van Merwe-Vierhavens (M4H).",
        ],
        "map_title": "Schematische kaart van Nieuw-Mathenesse en omgeving",
        "map_desc": "Glasbuurt-West en Glasbuurt-Oost liggen tussen de Buitenhaven en de gemeentegrens, ten zuiden van de Rotterdamsedijk. Oostelijk ligt de Merwehaven in Rotterdam, noordoostelijk het Marconiplein.",
        "map_caption": "Schematisch, niet op schaal. Kijk voor exacte grenzen op de officiële plankaarten.",
        "map_labels": {"centrum": "centrum", "west_sub": "oude glasfabriek", "oost_sub": "Van Deventer-driehoek", "biz": "Bedrijventerrein", "biz_sub": "o.a. distilleerderijen"},
        "legend": [
            ("#2c6e5f", "Glasbuurt-West", "Het terrein van de voormalige glasfabriek en het oude VROM-terrein, tussen Buitenhavenweg en Nieuw-Mathenesserstraat. Hier bouwt De Glasfabriek (Blauwhoed en Dudok)."),
            ("#7fb8a6", "Glasbuurt-Oost", "Tussen Nieuw-Mathenesserstraat, Van Deventerstraat en de woningen aan de Rotterdamsedijk. De gemeente zoekt hier via een tender een ontwikkelaar."),
            ("#cbb79a", "Bedrijventerrein", "Het zuidelijke deel blijft werkgebied en wordt verder vernieuwd."),
            ("#b9482a", "Merwehaven (Rotterdam)", "Eerste deelgebied van M4H dat grootschalig verandert in een woon-werkwijk met makers, woningen, een basisschool en zorg."),
        ],
        "plan_eyebrow": "Planning", "plan_h2": "Van glasfabriek tot stadswijk",
        "plan_lead": "De belangrijkste besluiten en mijlpalen op een rij. Data in de toekomst zijn verwachtingen van ontwikkelaars of gemeente en kunnen verschuiven.",
        "timeline": [
            ("2017", "De glasfabriek sluit na ruim honderd jaar. Er komt een groot terrein vrij midden in de stad.", False),
            ("2021", "Schiedam en de provincie Zuid-Holland sluiten een woon-werkakkoord: minimaal 1.000 woningen, waarvan 30% sociaal en 40% middensegment. In september stelt de gemeenteraad het Ruimtelijk Raamwerk Nieuw-Mathenesse fase 1 vast.", False),
            ("Juni 2024", "Bestemmingsplan Glasbuurt-West vastgesteld: 738 woningen, circa 23.000 m² voor gemengde bedrijvigheid, een hotel en voorzieningen.", False),
            ("November 2024", "Rotterdam stelt het bestemmingsplan Merwe-Vierhavens vast, met in de Merwehaven ruimte voor maximaal zo'n 2.760 woningen.", False),
            ("December 2024", "Bestemmingsplan Glasbuurt-Oost vastgesteld (circa 500 woningen en 12.000 m² werkruimte). Herstelbesluit voor Glasbuurt-West.", False),
            ("2025", "Gemeentelijk voorkeursrecht op Glasbuurt-Oost, zodat de gemeente regie houdt op de herontwikkeling.", False),
            ("April 2026", "Betaald parkeren in Nieuw-Mathenesse (sector F). Bewoners van de Glasbuurt parkeren straks in twee buurtgarages.", False),
            ("Mei 2026", "Besluit over ondergrondse afvalcontainers in de Glasbuurt.", False),
            ("2026", "Verkoop van De Glasfabriek (o.a. KAFT en de Loodshuizen) loopt. De bouw van de eerste fase, Entree (84 woningen), is gestart.", False),
            ("Zomer 2027", "Verwachte oplevering van de eerste woningen in Entree, volgens de verkoopinformatie.", True),
            ("2035", "Het streefbeeld uit het raamwerk: een ondernemend, stedelijk stadsdeel dat verbonden is met zijn geschiedenis.", True),
        ],
        "res_eyebrow": "Voor (nieuwe) bewoners", "res_h2": "Wonen in de Glasbuurt",
        "res_lead": "Ga je hier wonen, of woon je er al naast? Dit is handig om te weten.",
        "res_cards": [
            ("home", "Woningen", "Koop en huur", "De Glasfabriek bouwt appartementen, penthouses en eengezinswoningen, zoals de Loodshuizen met fabrieksdaken. Starters krijgen bij een deel van de woningen voorrang. Het aanbod staat op de projectwebsite en op Funda."),
            ("car", "Parkeren", "Autoluw", "Sinds 2 april 2026 is Nieuw-Mathenesse parkeersector F: €2,39 per uur, maandag tot en met zaterdag van 9.00 tot 23.00 uur. Nieuwe bewoners parkeren met een abonnement in twee nog te bouwen garages."),
            ("train", "Bereikbaarheid", "OV en fiets", "Trams 21 en 24 rijden over de Rotterdamsedijk tussen Schiedam en het Marconiplein (metro). Station Schiedam Centrum ligt op zo'n vijf minuten fietsen."),
            ("bin", "Afval", "Ondergronds", "De gemeente plaatst ondergrondse containers in de Glasbuurt. Vragen over afval en de buitenruimte stel je aan Gemeente Schiedam, telefoon 14 010."),
            ("park", "Groen en water", "Aan de Buitenhaven", "Het plan zet in op meer beleving van het water, groene binnenhoven en het behoud van industrieel erfgoed als herkenbaar karakter van de buurt."),
            ("people", "Buren", "Rotterdam naast de deur", "Aan de oostkant grenzen Oud-Mathenesse, het Witte Dorp en de nieuwe Merwehaven. Veel voorzieningen liggen net over de gemeentegrens."),
        ],
        "biz_eyebrow": "Voor ondernemers", "biz_h2": "Werken in Nieuw-Mathenesse",
        "biz_lead": "Nieuw-Mathenesse blijft een werkgebied. In de Glasbuurt komt ruimte voor kleinschalige, gemengde bedrijvigheid in de plinten. Op het zuidelijke bedrijventerrein zitten gevestigde bedrijven, zoals distilleerderijen met een lange Schiedamse traditie.",
        "biz_cards": [
            ("shop", "Ruimte in de plint", "Circa 23.000 m² (West) en 12.000 m² (Oost) is bestemd voor gemengde bedrijvigheid en voorzieningen. Denk aan horeca, ateliers, dienstverlening en buurtwinkels."),
            ("car", "Parkeervergunningen", "Bedrijven in Nieuw-Mathenesse kunnen vergunningen aanvragen voor personeel en bedrijfsvoertuigen. Het aantal hangt af van het aantal medewerkers."),
            ("factory", "Makers District", "Aan de Rotterdamse kant groeit M4H uit tot een plek voor maakindustrie en innovatie. Interessant voor toeleveranciers en creatieve bedrijven."),
            ("tag", "Adverteren of samenwerken?", "Ben je ondernemer in of rond de Glasbuurt en wil je zichtbaar zijn voor nieuwe bewoners? Neem contact op."),
        ],
        "gov_eyebrow": "Gemeente & bronnen", "gov_h2": "Officiële informatie",
        "gov_lead": "Nieuw-Mathenesse ligt grotendeels in de gemeente Schiedam. De Merwehaven valt onder Rotterdam. Voor besluiten, vergunningen en bezwaar gelden altijd de officiële stukken.",
        "gov_links": [
            ("https://www.schiedam.nl", "Gemeente Schiedam", "Stadskantoor, Stadserf 1. Telefoon 14 010"),
            ("https://www.schiedam.nl/betaald-parkeren-nieuw-mathenesse", "Betaald parkeren Nieuw-Mathenesse", "Tarieven, tijden en vergunningen"),
            ("https://omgevingswet.overheid.nl/regels-op-de-kaart", "Regels op de kaart", "Bestemmingsplannen Glasbuurt-West en -Oost"),
            ("https://zoek.officielebekendmakingen.nl", "Officiële bekendmakingen", "Zoek op 'Nieuw-Mathenesse' of 'Glasbuurt'"),
            ("https://www.rotterdam.nl", "Gemeente Rotterdam", "Merwe-Vierhavens en Merwehaven"),
            ("https://www.funda.nl", "Funda", "Nieuwbouwaanbod in de Glasbuurt"),
        ],
        "sale_eyebrow": "Domein te koop", "sale_h2": "Deze domeinnamen zijn beschikbaar",
        "sale_p": "nieuwmathenesse.nl en nieuw-mathenesse.nl zijn de meest voor de hand liggende adressen voor alles wat met de nieuwe wijk te maken heeft. We bieden ze aan voor overname of samenwerking.",
        "sale_for": "Interessant voor:",
        "sale_list": ["projectontwikkelaars en de toekomstige ontwikkelaar van Glasbuurt-Oost", "Gemeente Schiedam of Rotterdam, voor een buurt- of projectsite", "VvE's, bewonersverenigingen en wijkplatforms", "makelaars en verkoopteams van nieuwbouwprojecten"],
        "sale_extra": "Desgewenst bouwen en beheren we ook de website of het bewonersplatform.",
        "sale_cta": "Doe een voorstel",
        "sale_subject": "Interesse in nieuwmathenesse.nl",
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
        "footer_legal": "Informatie samengesteld uit openbare bronnen (bestemmingsplannen, gemeenteblad, verkoopinformatie). Aan deze site kunnen geen rechten worden ontleend. Laatst bijgewerkt: 2 december 2026. Geen cookies, geen tracking.",
        "footer_by": "Een initiatief van <a href=\"https://rawfootage.nl\">RAW Footage</a>, Rotterdam.",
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
        "hero_lead": "Where glass was made for over a century, the Glasbuurt is rising: around 1,300 homes plus workspace and amenities on the border of Schiedam and Rotterdam. Here you'll find what is being built, when, and what it means for residents and businesses.",
        "cta1": "See the timeline", "cta2": "Tips or questions? Email us",
        "hero_note": "Illustration, not the actual site",
        "stats": [("~1,300", "new homes in the Glasbuurt"), ("738", "homes in Glasbuurt-West (zoning plan 2024)"), ("~500", "homes in Glasbuurt-Oost"), ("~2,800", "homes possible in Merwehaven, Rotterdam"), ("2035", "target vision for all of Nieuw-Mathenesse")],
        "area_eyebrow": "The area", "area_h2": "Where is Nieuw-Mathenesse?",
        "area_p": [
            "Nieuw-Mathenesse has long been an industrial estate along the Nieuwe Maas river, between Schiedam's historic centre and Rotterdam's port areas. The name comes from the former municipality of Oud- en Nieuw-Mathenesse, later split between Schiedam and Rotterdam.",
            "The northern part, around the former glass factory, is turning into a mixed residential and work district: the <strong>Glasbuurt</strong>, part of Schiedam's Oost district. The southern part largely stays an industrial estate, home to the distilleries among others. Right across the municipal border, Rotterdam is transforming <strong>Merwehaven</strong>, part of Merwe-Vierhavens (M4H).",
        ],
        "map_title": "Schematic map of Nieuw-Mathenesse and surroundings",
        "map_desc": "Glasbuurt-West and Glasbuurt-Oost lie between the Buitenhaven and the municipal border, south of the Rotterdamsedijk. To the east is Merwehaven in Rotterdam, to the north-east Marconiplein.",
        "map_caption": "Schematic, not to scale. See the official zoning maps for exact boundaries.",
        "map_labels": {"centrum": "city centre", "west_sub": "former glass factory", "oost_sub": "Van Deventer triangle", "biz": "Industrial estate", "biz_sub": "incl. distilleries"},
        "legend": [
            ("#2c6e5f", "Glasbuurt-West", "The former glass factory site and the old VROM site, between Buitenhavenweg and Nieuw-Mathenesserstraat. Developed as De Glasfabriek by Blauwhoed and Dudok."),
            ("#7fb8a6", "Glasbuurt-Oost", "Between Nieuw-Mathenesserstraat, Van Deventerstraat and the homes on the Rotterdamsedijk. The municipality is selecting a developer through a tender."),
            ("#cbb79a", "Industrial estate", "The southern part remains a work area and will be further renewed."),
            ("#b9482a", "Merwehaven (Rotterdam)", "The first part of M4H to be transformed at scale into a live-work district with makers, homes, a primary school and healthcare."),
        ],
        "plan_eyebrow": "Timeline", "plan_h2": "From glass factory to city district",
        "plan_lead": "Key decisions and milestones. Future dates are expectations from developers or the municipality and may shift.",
        "timeline": [
            ("2017", "The glass factory closes after more than a hundred years, freeing up a large site in the middle of the city.", False),
            ("2021", "Schiedam and the Province of South Holland sign a live-work agreement: at least 1,000 homes, 30% social housing and 40% mid-market. In September the council adopts the Spatial Framework Nieuw-Mathenesse phase 1.", False),
            ("June 2024", "Zoning plan Glasbuurt-West adopted: 738 homes, about 23,000 m² for mixed business use, a hotel and amenities.", False),
            ("November 2024", "Rotterdam adopts the Merwe-Vierhavens zoning plan, allowing up to roughly 2,760 homes in Merwehaven.", False),
            ("December 2024", "Zoning plan Glasbuurt-Oost adopted (about 500 homes and 12,000 m² of workspace). Corrective decision for Glasbuurt-West.", False),
            ("2025", "Municipal pre-emption right on Glasbuurt-Oost, so the municipality keeps control over the redevelopment.", False),
            ("April 2026", "Paid parking in Nieuw-Mathenesse (sector F). Glasbuurt residents will park in two neighbourhood garages.", False),
            ("May 2026", "Decision on underground waste containers in the Glasbuurt.", False),
            ("2026", "Sales of De Glasfabriek (including KAFT and the Loodshuizen) are under way. Construction of the first phase, Entree (84 homes), has started.", False),
            ("Summer 2027", "Expected completion of the first homes in Entree, according to sales information.", True),
            ("2035", "The vision in the framework: an enterprising, urban district connected to its history.", True),
        ],
        "res_eyebrow": "For (new) residents", "res_h2": "Living in the Glasbuurt",
        "res_lead": "Moving here, or already living next door? Good to know.",
        "res_cards": [
            ("home", "Homes", "Buy and rent", "De Glasfabriek is building apartments, penthouses and family homes, such as the Loodshuizen with factory-style roofs. First-time buyers get priority on part of the homes. Listings are on the project website and Funda."),
            ("car", "Parking", "Low-traffic", "Since 2 April 2026 Nieuw-Mathenesse is parking sector F: €2.39 per hour, Monday to Saturday, 9:00 to 23:00. New residents park with a subscription in two garages yet to be built."),
            ("train", "Getting around", "Transit and bike", "Trams 21 and 24 run along the Rotterdamsedijk between Schiedam and Marconiplein (metro). Schiedam Centrum station is about five minutes by bike."),
            ("bin", "Waste", "Underground", "The municipality is placing underground containers in the Glasbuurt. Questions about waste and public space go to the Municipality of Schiedam, phone 14 010."),
            ("park", "Green and water", "On the Buitenhaven", "The plan focuses on more contact with the water, green courtyards and keeping industrial heritage as the area's recognisable character."),
            ("people", "Neighbours", "Rotterdam next door", "To the east are Oud-Mathenesse, the Witte Dorp and the new Merwehaven. Many amenities are just across the municipal border."),
        ],
        "biz_eyebrow": "For businesses", "biz_h2": "Working in Nieuw-Mathenesse",
        "biz_lead": "Nieuw-Mathenesse remains a place to work. The Glasbuurt gets space for small-scale mixed business on the ground floors. The southern estate houses established companies, including distilleries with a long Schiedam tradition.",
        "biz_cards": [
            ("shop", "Ground-floor space", "About 23,000 m² (West) and 12,000 m² (Oost) is zoned for mixed business and amenities: think food and drink, studios, services and local shops."),
            ("car", "Parking permits", "Businesses in Nieuw-Mathenesse can apply for permits for staff and company vehicles. The number depends on headcount."),
            ("factory", "Makers District", "On the Rotterdam side, M4H is growing into a hub for manufacturing and innovation. Relevant for suppliers and creative businesses."),
            ("tag", "Advertise or partner?", "Running a business in or near the Glasbuurt and want to reach new residents? Get in touch."),
        ],
        "gov_eyebrow": "Municipality & sources", "gov_h2": "Official information",
        "gov_lead": "Most of Nieuw-Mathenesse lies in the municipality of Schiedam. Merwehaven falls under Rotterdam. For decisions, permits and objections, the official documents always apply. Most sources are in Dutch.",
        "gov_links": [
            ("https://www.schiedam.nl", "Municipality of Schiedam", "City office, Stadserf 1. Phone 14 010"),
            ("https://www.schiedam.nl/betaald-parkeren-nieuw-mathenesse", "Paid parking Nieuw-Mathenesse", "Rates, hours and permits (Dutch)"),
            ("https://omgevingswet.overheid.nl/regels-op-de-kaart", "Rules on the map", "Zoning plans Glasbuurt-West and -Oost"),
            ("https://zoek.officielebekendmakingen.nl", "Official publications", "Search for 'Nieuw-Mathenesse' or 'Glasbuurt'"),
            ("https://www.rotterdam.nl", "Municipality of Rotterdam", "Merwe-Vierhavens and Merwehaven"),
            ("https://www.funda.nl", "Funda", "New-build listings in the Glasbuurt"),
        ],
        "sale_eyebrow": "Domain for sale", "sale_h2": "These domain names are available",
        "sale_p": "nieuwmathenesse.nl and nieuw-mathenesse.nl are the most obvious addresses for anything related to the new neighbourhood. They are available for acquisition or partnership.",
        "sale_for": "A good fit for:",
        "sale_list": ["property developers, including the future developer of Glasbuurt-Oost", "the Municipality of Schiedam or Rotterdam, for a neighbourhood or project site", "homeowners' associations, residents' groups and community platforms", "estate agents and sales teams of new-build projects"],
        "sale_extra": "We can also build and run the website or residents' platform.",
        "sale_cta": "Make an offer",
        "sale_subject": "Interest in nieuwmathenesse.nl",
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
        "footer_legal": "Compiled from public sources (zoning plans, municipal gazette, sales information). No rights can be derived from this site. Last updated: 2 December 2026. No cookies, no tracking.",
        "footer_by": "An initiative by <a href=\"https://rawfootage.nl\">RAW Footage</a>, Rotterdam.",
        "nf_title": "Page not found", "nf_text": "This page doesn't exist (anymore).", "nf_back": "Go to the homepage",
    },
}

# Section ids per language (anchors differ so URLs read naturally).
IDS = {
    "nl": dict(area="gebied", plan="planning", res="bewoners", biz="ondernemers", gov="gemeente", sale="domein", contact="contact"),
    "en": dict(area="area", plan="timeline", res="residents", biz="business", gov="municipality", sale="domain", contact="contact"),
}

# --------------------------------------------------------------------------- RENDER

def mailto(subject: str) -> str:
    from urllib.parse import quote
    return f"mailto:{EMAIL}?subject={quote(subject)}"


def head(c: dict, canonical: str, alt_nl: str, alt_en: str, title: str | None = None, noindex: bool = False) -> str:
    t = html.escape(title or c["title"])
    d = html.escape(c["description"])
    og_locale = "nl_NL" if c["lang"] == "nl" else "en_GB"
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "@id": f"{DOMAIN}/#website", "url": f"{DOMAIN}/", "name": "Nieuw-Mathenesse",
             "inLanguage": ["nl", "en"], "publisher": {"@id": f"{DOMAIN}/#org"}},
            {"@type": "Organization", "@id": f"{DOMAIN}/#org", "name": "RAW Footage", "url": "https://rawfootage.nl",
             "email": EMAIL, "address": {"@type": "PostalAddress", "addressLocality": "Rotterdam", "addressCountry": "NL"}},
            {"@type": "WebPage", "url": canonical, "name": title or c["title"], "description": c["description"],
             "inLanguage": c["lang"], "dateModified": UPDATED_ISO, "isPartOf": {"@id": f"{DOMAIN}/#website"},
             "about": {"@type": "Place", "name": "Nieuw-Mathenesse",
                       "geo": {"@type": "GeoCoordinates", "latitude": 51.9135, "longitude": 4.4115},
                       "containedInPlace": [{"@type": "City", "name": "Schiedam"}, {"@type": "City", "name": "Rotterdam"}]}},
        ],
    }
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
<meta name="theme-color" content="#12202a">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/archivo-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={UPDATED_ISO}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Nieuw-Mathenesse">
<meta property="og:locale" content="{og_locale}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{DOMAIN}/og.webp">
<meta property="og:image:type" content="image/webp">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(',', ':'))}</script>
<script src="/assets/site.js" defer></script>
</head>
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
   <button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu">{c['menu']}</button>
   <ul id="menu">{nav}</ul>
   <span class="lang"><span aria-current="true" lang="{c['lang']}">{c['this_label']}</span><a href="{lang_href_other}" hreflang="{other_lang}" lang="{other_lang}">{c['other_label']}</a></span>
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
  <div><h2>{c['footer_contact_h']}</h2><ul><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li>nieuwmathenesse.nl</li><li>nieuw-mathenesse.nl</li></ul></div>
  <p class="legal">{c['footer_legal']}</p>
 </div>
</footer>
</body>
</html>
"""


def page(c: dict) -> str:
    ids = IDS[c["lang"]]
    canonical = DOMAIN + c["path"]
    out = [head(c, canonical, DOMAIN + "/", DOMAIN + "/en/"), header(c, c["path"], c["other"])]

    stats = "".join(f"<li><strong>{n}</strong><span>{html.escape(l)}</span></li>" for n, l in c["stats"])
    out.append(f"""<main id="main">
<section class="hero" aria-labelledby="h1" style="padding:0">
 <div class="wrap">
  <p class="eyebrow">{c['hero_eyebrow']}</p>
  <h1 id="h1">{c['hero_h1']}</h1>
  <p class="lead">{c['hero_lead']}</p>
  <div class="hero-ctas">
   <a class="btn btn-primary" href="#{ids['plan']}">{c['cta1']}</a>
   <a class="btn btn-ghost" href="#{ids['contact']}">{c['cta2']}</a>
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
    out.append(f"""<section id="{ids['area']}" aria-labelledby="h-area">
 <div class="wrap grid-2">
  <div>
   <p class="eyebrow">{c['area_eyebrow']}</p>
   <h2 id="h-area">{c['area_h2']}</h2>
   {area_p}
   <ul class="legend">{legend}</ul>
  </div>
  <figure class="map-figure">
   {MAP.format(title=html.escape(c['map_title']), desc=html.escape(c['map_desc']), **ml)}
   <figcaption>{c['map_caption']}</figcaption>
  </figure>
 </div>
</section>
""")

    tl = "".join(f'<li class="{"future" if fut else ""}"><time>{html.escape(d)}</time><p>{html.escape(t)}</p></li>' for d, t, fut in c["timeline"])
    out.append(f"""<section id="{ids['plan']}" class="section-alt" aria-labelledby="h-plan">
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
    out.append(f"""<section id="{ids['res']}" aria-labelledby="h-res">
 <div class="wrap">
  <p class="eyebrow">{c['res_eyebrow']}</p>
  <h2 id="h-res">{c['res_h2']}</h2>
  <p class="lead">{c['res_lead']}</p>
  <div class="cards">{cards}</div>
 </div>
</section>
""")

    bcards = "".join(f'<article class="card">{icon(i)}<h3>{html.escape(h)}</h3><p>{html.escape(p)}</p></article>' for i, h, p in c["biz_cards"])
    out.append(f"""<section id="{ids['biz']}" class="section-dark" aria-labelledby="h-biz">
 <div class="wrap">
  <p class="eyebrow">{c['biz_eyebrow']}</p>
  <h2 id="h-biz">{c['biz_h2']}</h2>
  <p class="lead">{c['biz_lead']}</p>
  <div class="cards cards-tight" style="color:var(--ink)">{bcards}</div>
 </div>
</section>
""")

    links = "".join(f'<li><a href="{u}" rel="noopener"><span>{html.escape(t)}<small>{html.escape(s)}</small></span></a></li>' for u, t, s in c["gov_links"])
    out.append(f"""<section id="{ids['gov']}" class="section-alt" aria-labelledby="h-gov">
 <div class="wrap">
  <p class="eyebrow">{c['gov_eyebrow']}</p>
  <h2 id="h-gov">{c['gov_h2']}</h2>
  <p class="lead">{c['gov_lead']}</p>
  <ul class="links">{links}</ul>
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

    ccards = "".join(f'<article class="card">{icon(i)}<h3>{html.escape(h)}</h3><p>{html.escape(p)}</p><a class="btn btn-dark" href="{mailto(subj)}">{html.escape(btn)}</a></article>'
                     for i, h, p, subj, btn in c["contact_cards"])
    out.append(f"""<section id="{ids['contact']}" aria-labelledby="h-contact">
 <div class="wrap">
  <p class="eyebrow">{c['contact_eyebrow']}</p>
  <h2 id="h-contact">{c['contact_h2']}</h2>
  <p class="lead">{c['contact_lead'].format(email=EMAIL)}</p>
  <div class="cards contact-cards">{ccards}</div>
 </div>
</section>
</main>
""")
    out.append(footer(c))
    return "".join(out)


def not_found() -> str:
    nl, en = CONTENT["nl"], CONTENT["en"]
    return (head(nl, DOMAIN + "/404.html", DOMAIN + "/", DOMAIN + "/en/", title=f"404 | {nl['nf_title']}", noindex=True)
            + header(nl, "/", "/en/")
            + f"""<main id="main"><section><div class="wrap">
<p class="eyebrow">404</p><h1>{nl['nf_title']}</h1><p class="lead">{nl['nf_text']} <span lang="en" class="muted">{en['nf_text']}</span></p>
<p><a class="btn btn-dark" href="/">{nl['nf_back']}</a> <a class="btn btn-ghost" href="/en/" lang="en">{en['nf_back']}</a></p>
</div></section></main>
""" + footer(nl))


def main() -> None:
    (PUBLIC / "index.html").write_text(page(CONTENT["nl"]), encoding="utf-8")
    (PUBLIC / "en").mkdir(exist_ok=True)
    (PUBLIC / "en" / "index.html").write_text(page(CONTENT["en"]), encoding="utf-8")
    (PUBLIC / "404.html").write_text(not_found(), encoding="utf-8")
    (PUBLIC / "favicon.svg").write_text(LOGO.replace('aria-hidden="true" focusable="false"', 'xmlns="http://www.w3.org/2000/svg"'), encoding="utf-8")
    (PUBLIC / "site.webmanifest").write_text(json.dumps({
        "name": "Nieuw-Mathenesse", "short_name": "Nieuw-Mathenesse", "start_url": "/", "display": "browser",
        "background_color": "#f4f0e7", "theme_color": "#12202a",
        "icons": [{"src": "/favicon.svg", "sizes": "any", "type": "image/svg+xml"}],
    }, indent=1), encoding="utf-8")
    (PUBLIC / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8")
    alts = (f'<xhtml:link rel="alternate" hreflang="nl" href="{DOMAIN}/"/>'
            f'<xhtml:link rel="alternate" hreflang="en" href="{DOMAIN}/en/"/>')
    (PUBLIC / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        f'<url><loc>{DOMAIN}/</loc><lastmod>{UPDATED_ISO}</lastmod>{alts}</url>\n'
        f'<url><loc>{DOMAIN}/en/</loc><lastmod>{UPDATED_ISO}</lastmod>{alts}</url>\n'
        '</urlset>\n', encoding="utf-8")
    wk = PUBLIC / ".well-known"
    wk.mkdir(exist_ok=True)
    (wk / "security.txt").write_text(f"Contact: mailto:{EMAIL}\nExpires: 2027-12-31T23:00:00.000Z\nPreferred-Languages: nl, en\n", encoding="utf-8")
    print("built:", ", ".join(str(p.relative_to(ROOT)) for p in sorted(PUBLIC.rglob("*")) if p.is_file()))


if __name__ == "__main__":
    main()
