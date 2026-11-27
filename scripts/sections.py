#!/usr/bin/env python3
"""Render the section header bars and the footer under assets/.

GitHub strips CSS from READMEs, so headings are drawn as SVGs in the same
navy and gold as the banner and the activity card. Edit here, then run:
python3 scripts/sections.py
"""
import html
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
BG, GOLD, INK, MUTED, LINE = "#0d1421", "#b8924a", "#f7f5f0", "#8a93a6", "#26324a"
SERIF = "Georgia,'Times New Roman',serif"
MONO = "'SF Mono',Menlo,Consolas,monospace"

SECTIONS = [
    ("projects", "01", "Selected Projects", "LIVE WORK"),
    ("skills", "02", "Core Skills", "STACK"),
    ("experience", "03", "Experience", "2019 – PRESENT"),
    ("education", "04", "Education & Credentials", "NJIT"),
    ("connect", "05", "Let's Connect", "OPEN TO ROLES"),
]


def header(num, title, tag):
    W, H = 900, 72
    t = html.escape(title)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{t}">
<rect width="{W}" height="{H}" rx="12" fill="{BG}"/>
<rect x="0" y="{H-3}" width="{W}" height="3" fill="{GOLD}" opacity="0.18"/>
<text x="28" y="45" font-family="{MONO}" font-size="14" letter-spacing="2" fill="{GOLD}">{num}</text>
<rect x="62" y="22" width="1" height="28" fill="{LINE}"/>
<text x="80" y="47" font-family="{SERIF}" font-size="27" fill="{INK}">{t}</text>
<text x="{W-28}" y="44" text-anchor="end" font-family="{MONO}" font-size="11" letter-spacing="3" fill="{MUTED}">{html.escape(tag)}</text>
</svg>
'''


def footer():
    W, H = 900, 64
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="bysemaj.com, Newark, NJ">
<rect width="{W}" height="{H}" rx="12" fill="{BG}"/>
<rect x="28" y="31" width="56" height="2" fill="{GOLD}"/>
<text x="{W/2}" y="38" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="4" fill="{MUTED}">BYSEMAJ.COM  ·  NEWARK, NJ</text>
<rect x="{W-84}" y="31" width="56" height="2" fill="{GOLD}"/>
</svg>
'''


if __name__ == "__main__":
    for key, num, title, tag in SECTIONS:
        (OUT / f"h-{key}.svg").write_text(header(num, title, tag))
    (OUT / "footer.svg").write_text(footer())
    print("wrote", len(SECTIONS) + 1, "svgs")
