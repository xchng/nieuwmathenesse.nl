"""Material 3 style colour tokens for nieuwmathenesse.nl.

Tonal palettes are generated with Google's Material Color Utilities
(pip install materialyoucolor) from a handful of seed colours, then mapped to
M3 system roles (--md-sys-color-*) for a light and a dark scheme. The site's
own short names (--ink, --paper, --bottle, ...) are aliases of those roles, so
the rest of the CSS keeps working.

Output: public/assets/tokens.css. Run via build.py, or on its own.
"""
from __future__ import annotations

from pathlib import Path

from materialyoucolor.hct import Hct
from materialyoucolor.palettes.tonal_palette import TonalPalette
from materialyoucolor.utils.color_utils import argb_from_rgb

# Seeds: the site's original colours.
SEEDS = {
    "primary": "#2c6e5f",   # bottle green
    "tertiary": "#b9482a",  # brick
    "neutral": "#f4f0e7",   # paper (warm)
    "ink": "#12202a",       # harbour navy, used for dark sections and text
}
NEUTRAL_CHROMA = 4   # warm, slightly tinted surfaces
INK_CHROMA = 14


def _hct(hex_: str) -> Hct:
    return Hct.from_int(argb_from_rgb(int(hex_[1:3], 16), int(hex_[3:5], 16), int(hex_[5:7], 16)))


def _pal(hex_: str, chroma: float | None = None) -> TonalPalette:
    c = _hct(hex_)
    return TonalPalette.from_hue_and_chroma(c.hue, chroma if chroma is not None else c.chroma)


P = {
    "p": _pal(SEEDS["primary"]),
    "t": _pal(SEEDS["tertiary"]),
    "n": _pal(SEEDS["neutral"], NEUTRAL_CHROMA),
    "i": _pal(SEEDS["ink"], INK_CHROMA),
    "s": _pal(SEEDS["ink"], 7),
    "g": _pal(SEEDS["primary"], 8),  # soft green tint for the second light/dark section tone  # softer ink, for text and cards on dark sections
    "e": _pal("#b3261e"),  # M3 baseline error
}


def tone(pal: str, t: float) -> str:
    return "#%06x" % (P[pal].tone(t) & 0xFFFFFF)


# role -> (palette, light tone, dark tone)
ROLES = {
    "primary": ("p", 42, 78), "on-primary": ("p", 100, 18),
    "primary-container": ("p", 90, 28), "on-primary-container": ("p", 12, 90),
    "primary-fixed-dim": ("p", 74, 74),
    "tertiary": ("t", 45, 72), "on-tertiary": ("t", 100, 18),
    "tertiary-container": ("t", 90, 30), "on-tertiary-container": ("t", 14, 90),
    "tertiary-fixed-dim": ("t", 66, 70),
    "error": ("e", 40, 80), "on-error": ("e", 100, 20),
    "surface": ("n", 95, None), "on-surface": ("i", 11, None), "on-surface-variant": ("i", 40, None),
    "surface-container-lowest": ("n", 99, None), "surface-container-low": ("n", 97, None),
    "surface-container": ("n", 93, None), "surface-container-high": ("n", 91, None),
    "surface-container-highest": ("n", 88, None),
    "outline": ("i", 50, None), "outline-variant": ("n", 83, None),
    "inverse-surface": ("i", 11, None), "inverse-on-surface": ("n", 95, None),
}
# Dark scheme surfaces come from the navy ink palette, so dark mode stays on-brand.
DARK_SURFACES = {
    "surface": ("i", 8), "on-surface": ("n", 92), "on-surface-variant": ("i", 78),
    "surface-container-lowest": ("i", 5), "surface-container-low": ("i", 10),
    "surface-container": ("i", 12), "surface-container-high": ("i", 16),
    "surface-container-highest": ("i", 20),
    "outline": ("i", 60), "outline-variant": ("i", 28),
    "inverse-surface": ("n", 92), "inverse-on-surface": ("i", 12),
}
# Site-specific roles: dark brand sections (hero, stats, business, footer) and the sale band.
EXTRA_LIGHT = {
    "dark": ("i", 11), "dark-2": ("i", 17), "on-dark": ("n", 95), "on-dark-2": ("s", 88), "on-dark-3": ("s", 72),
    "dark-line": ("i", 26), "dark-card": ("s", 87), "on-dark-card": ("i", 11),
    "sale": ("t", 45), "on-sale": ("t", 100), "sale-eyebrow": ("t", 88),
}
EXTRA_DARK = {
    "dark": ("i", 4), "dark-2": ("i", 10), "on-dark": ("n", 95), "on-dark-2": ("s", 85), "on-dark-3": ("s", 70),
    "dark-line": ("i", 22), "dark-card": ("i", 18), "on-dark-card": ("n", 92),
    "sale": ("t", 30), "on-sale": ("t", 95), "sale-eyebrow": ("t", 82),
}
ALIASES = """  --ink: var(--md-sys-color-on-surface);
  --paper: var(--md-sys-color-surface);
  --paper-2: var(--md-sys-color-surface-container);
  --line: var(--md-sys-color-outline-variant);
  --muted: var(--md-sys-color-on-surface-variant);
  --bottle: var(--md-sys-color-primary);
  --bottle-2: var(--md-sys-color-primary-fixed-dim);
  --brick: var(--md-sys-color-tertiary);
  --brick-2: var(--md-sys-color-tertiary-fixed-dim);
  --card: var(--md-sys-color-surface-container-high);
  --card-alt: var(--md-sys-color-surface-container-low);
  --card-dark: var(--nm-dark-card);
  --input: var(--md-sys-color-surface-container-lowest);"""


# Section tones: two light and two dark section styles, each with matching cards.
# key -> (palette, tone). Light scheme first, then the dark (toggle) scheme.
SEC_KEYS = ["bg", "fg", "muted", "eyebrow", "link", "line", "card", "card-fg", "card-muted", "card-accent", "card-link"]
SECTIONS_LIGHT = {
    "l1": [("n", 95), ("i", 11), ("i", 40), ("t", 45), ("p", 42), ("n", 85), ("n", 91), ("i", 11), ("i", 40), ("t", 45), ("p", 40)],
    "l2": [("g", 93), ("i", 11), ("i", 38), ("t", 45), ("p", 38), ("g", 84), ("g", 98), ("i", 11), ("i", 40), ("t", 45), ("p", 40)],
    "d1": [("i", 11), ("n", 95), ("s", 74), ("t", 70), ("p", 76), ("i", 24), ("s", 87), ("i", 11), ("i", 38), ("t", 45), ("p", 38)],
    "d2": [("p", 20), ("n", 95), ("g", 78), ("t", 74), ("p", 82), ("p", 30), ("g", 88), ("p", 10), ("g", 36), ("t", 45), ("p", 36)],
}
SECTIONS_DARK = {
    "l1": [("i", 9), ("n", 92), ("i", 76), ("t", 72), ("p", 78), ("i", 20), ("i", 16), ("n", 92), ("i", 76), ("t", 72), ("p", 78)],
    "l2": [("i", 13), ("n", 92), ("i", 76), ("t", 72), ("p", 78), ("i", 24), ("i", 20), ("n", 92), ("i", 76), ("t", 72), ("p", 78)],
    "d1": [("i", 4), ("n", 95), ("s", 72), ("t", 70), ("p", 76), ("i", 16), ("i", 13), ("n", 92), ("s", 74), ("t", 72), ("p", 78)],
    "d2": [("p", 10), ("n", 95), ("g", 76), ("t", 72), ("p", 80), ("p", 20), ("p", 17), ("n", 92), ("g", 78), ("t", 72), ("p", 82)],
}


def _sections(spec: dict, scope: str) -> str:
    out = []
    for name, vals in spec.items():
        decl = " ".join(f"--sec-{k}: {tone(p, t)};" for k, (p, t) in zip(SEC_KEYS, vals))
        out.append(f"{scope}.tone-{name} {{ {decl} }}")
    return "\n".join(out) + "\n"


def css() -> str:
    light, dark = [], []
    for role, (pal, lt, dt) in ROLES.items():
        light.append(f"  --md-sys-color-{role}: {tone(pal, lt)};")
        if role in DARK_SURFACES:
            dp, dtn = DARK_SURFACES[role]
            dark.append(f"  --md-sys-color-{role}: {tone(dp, dtn)};")
        else:
            dark.append(f"  --md-sys-color-{role}: {tone(pal, dt)};")
    for k, (pal, t) in EXTRA_LIGHT.items():
        light.append(f"  --nm-{k}: {tone(pal, t)};")
    for k, (pal, t) in EXTRA_DARK.items():
        dark.append(f"  --nm-{k}: {tone(pal, t)};")
    head = ("/* Generated by src/tokens.py from seeds "
            + ", ".join(f"{k} {v}" for k, v in SEEDS.items())
            + ". Do not edit by hand. */\n")
    return (head
            + ":root {\n  color-scheme: light;\n" + "\n".join(light) + "\n" + ALIASES + "\n}\n"
            + _sections(SECTIONS_LIGHT, "")
            + "/* dark scheme: set by the header toggle (assets/theme.js) */\n"
            + 'html[data-theme="dark"] {\n  color-scheme: dark;\n' + "\n".join(dark) + "\n}\n"
            + _sections(SECTIONS_DARK, 'html[data-theme="dark"] '))


def write(path: Path) -> None:
    path.write_text(css(), encoding="utf-8")


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "public" / "assets" / "tokens.css"
    write(out)
    print(out.read_text())
