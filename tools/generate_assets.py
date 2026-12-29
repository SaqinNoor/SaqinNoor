#!/usr/bin/env python3
"""Regenerate the custom SVG cards used by the SaqinNoor/SaqinNoor profile README.

Run from the repository root:
    python3 tools/generate_assets.py

All values come from the portfolio (saqin.is-a.dev) and the public GitHub
repositories. Only the language volumes are GitHub Linguist byte counts and
should be refreshed if the public codebase changes significantly.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

BG = "#0A0A0A"
INK = "#E6E6E6"
DIM = "#6E6E6E"
FAINT = "#262626"
LINE = "#1C1C1C"
ACID = "#CCFF00"

MONO = "'JetBrains Mono','SFMono-Regular',Consolas,'DejaVu Sans Mono',monospace"
DISPLAY = "'Syne','Arial Black','Helvetica Neue',Impact,sans-serif"


def esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# --------------------------------------------------------------------------
# 1. Ticker — a thin acid marquee that sits under the hero banner
# --------------------------------------------------------------------------
def build_ticker() -> str:
    items = [
        "OPEN FOR COLLABORATION",
        "WEB DEV CHAMPION — 3RD IAIT NATIONAL IT FEST",
        "INIT 6.0 — WEB DESIGN RUNNERS-UP",
        "METADATA-FIXER · 20★ ON GITHUB",
        "DEV / LEADER / ACHIEVER",
        "DHAKA, BANGLADESH",
    ]
    raw = " ✦ ".join(items) + " ✦ "
    text = esc(raw)
    size, spacing = 22, 2.4
    # advance estimate for the monospace stack, rounded up to a clean period
    natural = len(raw) * (size * 0.602 + spacing)
    period = int(math.ceil(natural / 10.0) * 10)
    duration = round(period / 95.0, 1)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 56" width="1600" height="56" role="img" aria-label="Open for collaboration — Web Dev Champion, 3rd IAIT National IT Fest; INIT 6.0 Web Design Runners-up; Metadata-Fixer; Dev, Leader, Achiever; Dhaka, Bangladesh">
  <rect width="1600" height="56" fill="{ACID}"/>
  <g font-family="{MONO}" font-size="{size}" font-weight="700" letter-spacing="{spacing}" fill="#050505">
    <text x="0" y="36" textLength="{period}" lengthAdjust="spacing">{text}</text>
    <text x="{period}" y="36" textLength="{period}" lengthAdjust="spacing">{text}</text>
    <animateTransform attributeName="transform" type="translate" from="0 0" to="-{period} 0" dur="{duration}s" repeatCount="indefinite"/>
  </g>
</svg>
"""


# --------------------------------------------------------------------------
# 2. Stats strip — four fixed facts from the portfolio
# --------------------------------------------------------------------------
def build_strip() -> str:
    stats = [
        ("08", "FIRST-PLACE TITLES", "national fests & olympiads"),
        ("15", "TOTAL RECOGNITIONS", "titles · podiums · mentions"),
        ("200+", "SCOUTS LED", "as Senior Patrol Leader"),
        ("03", "IDENTITIES", "DEV / LEADER / ACHIEVER"),
    ]
    cells = []
    for i, (number, label, sub) in enumerate(stats):
        cx = 200 + i * 400
        cells.append(
            f"""  <g>
    <text x="{cx}" y="76" text-anchor="middle" font-family="{DISPLAY}" font-weight="900" font-size="56" fill="{ACID}">{esc(number)}</text>
    <text x="{cx}" y="106" text-anchor="middle" font-family="{MONO}" font-weight="700" font-size="12.5" letter-spacing="2.2" fill="{INK}">{esc(label)}</text>
    <text x="{cx}" y="130" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="0.5" fill="{DIM}">{esc(sub)}</text>
  </g>"""
        )
    dividers = "\n".join(
        f'  <line x1="{x}" y1="30" x2="{x}" y2="122" stroke="{LINE}"/>' for x in (400, 800, 1200)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 150" width="1600" height="150" role="img" aria-label="At a glance: 8 first-place titles, 15 total recognitions, 200+ scouts led, 3 identities">
  <rect x="0.5" y="0.5" width="1599" height="149" fill="{BG}" stroke="{FAINT}"/>
{dividers}
{chr(10).join(cells)}
</svg>
"""


# --------------------------------------------------------------------------
# 3. Skill radar — the six axes and scores from saqin.is-a.dev
# --------------------------------------------------------------------------
RADAR = [
    ("FRONTEND", 85, "JS / HTML / CSS", -90),
    ("3D & VISUAL", 75, "Three.js / WebGL / GSAP", -30),
    ("BACKEND", 60, "Python", 30),
    ("DEPLOY", 70, "Vercel", 90),
    ("TOOLS", 80, "Git / Vite / Lenis", 150),
    ("DESIGN", 65, "UI/UX / Lucide", 210),
]


def polar(cx: float, cy: float, r: float, angle: float) -> tuple[float, float]:
    rad = math.radians(angle)
    return cx + r * math.cos(rad), cy + r * math.sin(rad)


def build_radar() -> str:
    w, h = 900, 580
    cx, cy, radius = 250, 324, 160
    label_r = 188

    rings = []
    for level in (0.2, 0.4, 0.6, 0.8, 1.0):
        pts = [polar(cx, cy, radius * level, a) for _, _, _, a in RADAR]
        points = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        stroke = "#2E2E2E" if level == 1.0 else "#1D1D1D"
        rings.append(f'  <polygon points="{points}" fill="none" stroke="{stroke}" stroke-width="1"/>')

    spokes = []
    for _, _, _, angle in RADAR:
        x, y = polar(cx, cy, radius, angle)
        spokes.append(f'  <line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="#1A1A1A"/>')

    data_pts = [polar(cx, cy, radius * value / 100.0, angle) for _, value, _, angle in RADAR]
    data_points = " ".join(f"{x:.1f},{y:.1f}" for x, y in data_pts)

    dots = "\n".join(
        f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="4.6" fill="#050505" stroke="{ACID}" stroke-width="2.2"/>'
        for x, y in data_pts
    )

    labels = []
    for name, _, _, angle in RADAR:
        x, y = polar(cx, cy, label_r, angle)
        if angle == -90:
            x, y, anchor, dy = cx, y, "middle", -6
        elif angle == 90:
            x, y, anchor, dy = cx, y, "middle", 15
        elif angle in (-30, 30):
            anchor, dy = "start", 6
        else:
            anchor, dy = "end", 6
        labels.append(
            f'  <text x="{x:.1f}" y="{y + dy:.1f}" text-anchor="{anchor}" font-family="{MONO}" font-weight="700" font-size="13.5" letter-spacing="1.6" fill="{INK}">{esc(name)}</text>'
        )

    rows = []
    panel_x, panel_r = 548, 864
    panel_w = panel_r - panel_x
    for i, (name, value, sub, _) in enumerate(RADAR):
        base = 104 + i * 74
        bar_y = base + 10
        bar_w = panel_w * value / 100.0
        rows.append(
            f"""  <g>
    <text x="{panel_x}" y="{base}" font-family="{MONO}" font-weight="700" font-size="13" letter-spacing="1.6" fill="{INK}">{esc(name)}</text>
    <text x="{panel_r}" y="{base}" text-anchor="end" font-family="{MONO}" font-weight="700" font-size="20" fill="{ACID}">{value}</text>
    <rect x="{panel_x}" y="{bar_y}" width="{panel_w}" height="7" fill="#1B1B1B"/>
    <rect x="{panel_x}" y="{bar_y}" width="{bar_w:.1f}" height="7" fill="{ACID}"/>
    <text x="{panel_x}" y="{base + 30}" font-family="{MONO}" font-size="11" letter-spacing="0.6" fill="{DIM}">{esc(sub)}</text>
  </g>"""
        )

    desc = "; ".join(f"{name} {value} ({sub})" for name, value, sub, _ in RADAR)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Skill radar — {esc(desc)}">
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" fill="{BG}" stroke="{FAINT}"/>
  <text x="36" y="48" font-family="{MONO}" font-size="15" font-weight="700" letter-spacing="2.4" fill="{ACID}">SKILL RADAR<tspan dx="8" fill="{DIM}" font-weight="400" font-size="12" letter-spacing="1.4">/ SELF-ASSESSED · 0—100</tspan></text>
  <line x1="36" y1="66" x2="864" y2="66" stroke="#1F1F1F"/>

  <!-- radar grid -->
{chr(10).join(spokes)}
{chr(10).join(rings)}
  <polygon points="{data_points}" fill="{ACID}" fill-opacity="0.12" stroke="{ACID}" stroke-width="2.5" stroke-linejoin="round"/>
{dots}
{chr(10).join(labels)}

  <!-- score bars -->
{chr(10).join(rows)}

  <text x="36" y="558" font-family="{MONO}" font-size="10.5" letter-spacing="1.2" fill="#575757">SOURCE: SAQIN.IS-A.DEV · SKILL RADAR</text>
</svg>
"""


# --------------------------------------------------------------------------
# 4. Language volume card — GitHub Linguist bytes, grouped public repos
# --------------------------------------------------------------------------
LANGUAGES = [
    ("HTML", 65.1, "#CCFF00"),
    ("JavaScript", 15.7, "#EBFF99"),
    ("CSS", 13.4, "#E6E6E6"),
    ("Python", 2.6, "#9A9A9A"),
    ("Rust", 2.4, "#7F9F00"),
    ("PLpgSQL", 0.7, "#5E5E5E"),
    ("TypeScript", 0.2, "#3D3D3D"),
]


def build_languages() -> str:
    w, h = 600, 240
    x0, bar_y, bar_h, bar_w_total = 28, 56, 14, 544
    gap = 2
    usable = bar_w_total - gap * (len(LANGUAGES) - 1)
    segments = []
    cursor = float(x0)
    for name, pct, color in LANGUAGES:
        seg_w = usable * pct / 100.0
        segments.append(
            f'  <rect x="{cursor:.1f}" y="{bar_y}" width="{seg_w:.1f}" height="{bar_h}" fill="{color}"/>'
        )
        cursor += seg_w + gap

    legend = []
    columns = [(28, 292, LANGUAGES[:4]), (306, 570, LANGUAGES[4:])]
    for left, right, items in columns:
        for i, (name, pct, color) in enumerate(items):
            base = 104 + i * 30
            legend.append(
                f"""  <g>
    <rect x="{left}" y="{base - 11}" width="11" height="11" fill="{color}" stroke="#3A3A3A" stroke-width="0.8"/>
    <text x="{left + 19}" y="{base}" font-family="{MONO}" font-size="14.5" font-weight="500" fill="{INK}">{esc(name)}</text>
    <text x="{right}" y="{base}" text-anchor="end" font-family="{MONO}" font-size="14.5" font-weight="700" fill="{ACID}">{pct:.1f}%</text>
  </g>"""
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Language distribution by code volume: HTML 65.1%, JavaScript 15.7%, CSS 13.4%, Python 2.6%, Rust 2.4%, PLpgSQL 0.7%, TypeScript 0.2%">
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" fill="{BG}" stroke="{FAINT}"/>
  <text x="28" y="38" font-family="{MONO}" font-size="18" font-weight="700" letter-spacing="2" fill="{ACID}">LANGUAGES</text>
  <text x="572" y="38" text-anchor="end" font-family="{MONO}" font-size="12.5" letter-spacing="1.2" fill="{DIM}">BY CODE VOLUME</text>
{chr(10).join(segments)}
{chr(10).join(legend)}
  <text x="28" y="224" font-family="{MONO}" font-size="11" letter-spacing="1" fill="#5F5F5F">GITHUB LINGUIST · PUBLIC REPOS · SNAPSHOT 2026.12</text>
  <text x="572" y="224" text-anchor="end" font-family="{MONO}" font-size="11" letter-spacing="1" fill="#5F5F5F">07 LANGUAGES</text>
</svg>
"""


# --------------------------------------------------------------------------
# 5. Open-source snapshot card — pairs with the language card
# --------------------------------------------------------------------------
def build_stats() -> str:
    blocks = [
        (28, 96, "14", "PUBLIC REPOS"),
        (306, 96, "30", "STARS EARNED"),
        (28, 170, "351", "CONTRIBUTIONS · 12 MO"),
        (306, 170, "2021", "ON GITHUB SINCE"),
    ]
    cells = []
    for x, y, number, label in blocks:
        cells.append(
            f"""  <g>
    <text x="{x}" y="{y}" font-family="{DISPLAY}" font-weight="900" font-size="42" fill="{ACID}">{esc(number)}</text>
    <text x="{x}" y="{y + 21}" font-family="{MONO}" font-weight="700" font-size="11.5" letter-spacing="1.8" fill="#B8B8B8">{esc(label)}</text>
  </g>"""
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 240" width="600" height="240" role="img" aria-label="GitHub snapshot, December 2026: 14 public repos, 30 stars, 351 contributions in the last 12 months, on GitHub since 2021">
  <rect x="0.5" y="0.5" width="599" height="239" fill="{BG}" stroke="{FAINT}"/>
  <text x="28" y="38" font-family="{MONO}" font-size="18" font-weight="700" letter-spacing="2" fill="{ACID}">OPEN SOURCE</text>
  <text x="572" y="38" text-anchor="end" font-family="{MONO}" font-size="12.5" letter-spacing="1.2" fill="{DIM}">GITHUB SNAPSHOT</text>
  <line x1="28" y1="54" x2="572" y2="54" stroke="{LINE}"/>
  <line x1="290" y1="68" x2="290" y2="196" stroke="{LINE}"/>
{chr(10).join(cells)}
  <text x="28" y="224" font-family="{MONO}" font-size="11" letter-spacing="1" fill="#5F5F5F">SOURCE: GITHUB · 2026.12.30</text>
  <text x="572" y="224" text-anchor="end" font-family="{MONO}" font-size="11" letter-spacing="1" fill="#5F5F5F">GITHUB.COM/SAQINNOOR</text>
</svg>
"""


# --------------------------------------------------------------------------
# 6. Contribution heatmap — real data from tools/contributions.json
# --------------------------------------------------------------------------
def build_contributions() -> str:
    data = json.loads((ROOT / "tools" / "contributions.json").read_text())
    weeks = data["weeks"]
    total = data["total"]
    active_days = sum(1 for week in weeks for _, count in week if count > 0)

    w, h = 900, 232
    grid_x, grid_y, step, cell = 28, 84, 15, 12
    empty = "#141414"
    levels = [(1, 3, "#2B3D00"), (4, 7, "#567700"), (8, 13, "#8FB300"), (14, 10**9, "#CCFF00")]

    def colour(count: int) -> str:
        if count <= 0:
            return empty
        for low, high, fill in levels:
            if low <= count <= high:
                return fill
        return levels[-1][2]

    cells = []
    for col, week in enumerate(weeks):
        for row, (_, count) in enumerate(week):
            x = grid_x + col * step
            y = grid_y + row * step
            cells.append(f'  <rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{colour(count)}"/>')

    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    labels = []
    last_month = None
    last_col = -10
    for col, week in enumerate(weeks):
        for date, _ in week:
            ym = date[:7]
            if ym != last_month:
                last_month = ym
                if date.startswith("2026-") and col > last_col + 1:
                    month_idx = int(date[5:7]) - 1
                    labels.append(f'  <text x="{grid_x + col * step}" y="74" font-family="{MONO}" font-size="10.5" letter-spacing="0.8" fill="{DIM}">{months[month_idx]}</text>')
                    last_col = col

    swatches = [empty] + [fill for _, _, fill in levels]
    legend_squares = "\n".join(
        f'  <rect x="{769 + i * 13}" y="200" width="10" height="10" fill="{fill}"/>'
        for i, fill in enumerate(swatches)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Contribution heatmap for the last 12 months: {total} contributions across {active_days} active days">
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" fill="{BG}" stroke="{FAINT}"/>
  <text x="28" y="36" font-family="{MONO}" font-size="15" font-weight="700" letter-spacing="2.4" fill="{ACID}">CONTRIBUTION GRID<tspan dx="8" fill="{DIM}" font-weight="400" font-size="12" letter-spacing="1.4">/ LAST 12 MONTHS</tspan></text>
  <text x="872" y="36" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="1.2" fill="{DIM}">2025.12 — 2026.12</text>
  <line x1="28" y1="50" x2="872" y2="50" stroke="{LINE}"/>

{chr(10).join(labels)}
{chr(10).join(cells)}

  <text x="28" y="210" font-family="{MONO}" font-size="11" letter-spacing="1" fill="#5F5F5F">SNAPSHOT 2026.12.30 · {total} CONTRIBUTIONS · {active_days} ACTIVE DAYS</text>
  <text x="761" y="210" text-anchor="end" font-family="{MONO}" font-size="10.5" letter-spacing="0.8" fill="{DIM}">LESS</text>
{legend_squares}
  <text x="839" y="210" font-family="{MONO}" font-size="10.5" letter-spacing="0.8" fill="{DIM}">MORE</text>
</svg>
"""


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    outputs = {
        "ticker.svg": build_ticker(),
        "strip.svg": build_strip(),
        "radar.svg": build_radar(),
        "languages.svg": build_languages(),
        "stats.svg": build_stats(),
        "contributions.svg": build_contributions(),
    }
    for name, content in outputs.items():
        path = ASSETS / name
        path.write_text(content, encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)} ({len(content):,} bytes)")


if __name__ == "__main__":
    main()
