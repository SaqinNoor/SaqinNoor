#!/usr/bin/env python3
"""Build assets/banner.svg: name lockup on the left, portrait on the right.
Fonts are subset (see tools/fonts) and embedded so the SVG looks the same
everywhere. Regenerate with: python3 tools/build_banner.py
"""

from __future__ import annotations

import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONTS = ROOT / "tools" / "fonts"

W, H = 1600, 560
PANEL_X = 1160
PANEL_W = W - PANEL_X

BG = "#050505"
INK = "#E6E6E6"
ACID = "#CCFF00"


def data_uri(path: Path, mime: str) -> str:
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


def build() -> str:
    syne = data_uri(FONTS / "syne-800-subset.ttf", "font/ttf")
    mono500 = data_uri(FONTS / "jetbrains-mono-500-subset.ttf", "font/ttf")
    mono700 = data_uri(FONTS / "jetbrains-mono-700-subset.ttf", "font/ttf")
    portrait = data_uri(ASSETS / "portrait.jpg", "image/jpeg")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="bannerTitle bannerDesc">
  <title id="bannerTitle">Saqin Noor, student, developer and leader in Dhaka, Bangladesh</title>
  <desc id="bannerDesc">Saqin Noor, ISC-27 at Ideal School and College, Dhaka. Student, developer, leader. Portrait on the right.</desc>
  <defs>
    <pattern id="grid" width="80" height="80" patternUnits="userSpaceOnUse">
      <path d="M80 0H0V80" fill="none" stroke="#0D0D0D" stroke-width="1"/>
    </pattern>
    <linearGradient id="shade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#050505" stop-opacity="0"/>
      <stop offset="1" stop-color="#050505" stop-opacity="0.82"/>
    </linearGradient>
    <style>
      @font-face {{
        font-family: 'Syne';
        font-style: normal;
        font-weight: 800;
        src: url({syne}) format('truetype');
      }}
      @font-face {{
        font-family: 'JetBrains Mono';
        font-style: normal;
        font-weight: 500;
        src: url({mono500}) format('truetype');
      }}
      @font-face {{
        font-family: 'JetBrains Mono';
        font-style: normal;
        font-weight: 700;
        src: url({mono700}) format('truetype');
      }}
      .name {{ font-family: 'Syne', 'Arial Black', 'Helvetica Neue', Impact, sans-serif; font-weight: 800; }}
      .mono {{ font-family: 'JetBrains Mono', 'SFMono-Regular', Consolas, 'DejaVu Sans Mono', monospace; }}
    </style>
  </defs>

  <!-- left: name lockup -->
  <rect width="{W}" height="{H}" fill="{BG}"/>
  <rect width="{PANEL_X}" height="{H}" fill="url(#grid)"/>

  <rect x="72" y="45" width="8" height="8" fill="{ACID}"/>
  <text x="92" y="56" class="mono" font-size="21" font-weight="700" letter-spacing="3" fill="#8E8E8E">SAQIN.IS-A.DEV</text>

  <text x="62" y="262" class="name" font-size="192" letter-spacing="-4" fill="{INK}">SAQIN</text>
  <text x="62" y="436" class="name" font-size="192" letter-spacing="-4" fill="{ACID}">NOOR</text>

  <text x="72" y="482" class="mono" font-size="21" font-weight="500" letter-spacing="3.2" fill="#B8B8B8">STUDENT · DEVELOPER · LEADER</text>
  <text x="72" y="512" class="mono" font-size="17" font-weight="500" letter-spacing="2.8" fill="#6E6E6E">DHAKA, BANGLADESH</text>
  <rect x="72" y="530" width="180" height="2" fill="{ACID}"/>

  <!-- right: portrait -->
  <image x="{PANEL_X}" y="0" width="{PANEL_W}" height="{H}" preserveAspectRatio="xMidYMid slice" href="{portrait}"/>
  <rect x="{PANEL_X}" y="440" width="{PANEL_W}" height="120" fill="url(#shade)"/>
  <text x="1564" y="534" text-anchor="end" class="mono" font-size="15" font-weight="700" letter-spacing="2" fill="{INK}">DHAKA · 2026</text>
</svg>
"""


def main() -> None:
    out = ASSETS / "banner.svg"
    svg = build()
    out.write_text(svg, encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)} ({len(svg):,} bytes)")


if __name__ == "__main__":
    main()
