#!/usr/bin/env python3
"""Regenerate custom monochrome ctOS SVG cards for SaqinNoor/SaqinNoor README.

Pure Python standard library so GitHub Actions refreshes stats daily with zero
extra packages:
    python3 tools/generate_assets.py
"""

from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

BG = "#050505"
CARD_BG = "#0A0A0A"
INK = "#F4F4F4"
SECONDARY = "#A3A3A3"
DIM = "#6E6E6E"
FAINT = "#262626"
LINE = "#1A1A1A"
WHITE = "#FFFFFF"

MONO = "'JetBrains Mono','SFMono-Regular',Consolas,'DejaVu Sans Mono',monospace"
DISPLAY = "'Inter Display','Inter','Helvetica Neue',Arial,sans-serif"


def esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def reg_marks(w: int, h: int, pad: int = 12, size: int = 5) -> str:
    pts = [(pad, pad), (w - pad, pad), (pad, h - pad), (w - pad, h - pad)]
    paths = [
        f'M {x - size} {y} H {x + size} M {x} {y - size} V {y + size}'
        for x, y in pts
    ]
    return f'  <path d="{" ".join(paths)}" stroke="#FFFFFF" stroke-opacity="0.34" stroke-width="1"/>'


# --------------------------------------------------------------------------
# 1. Telemetry strip: four portfolio highlights
# --------------------------------------------------------------------------
def build_strip() -> str:
    w, h = 1600, 152
    stats = [
        ("08", "FIRST PLACES", "national fests & olympiads"),
        ("15", "TOTAL HONORS", "8 wins · 7 podiums & mentions"),
        ("200+", "SCOUTS LED", "Senior Patrol Leader · ISC"),
        ("20", "DHAKA FRAMES", "optical archive · halftone"),
    ]
    cells = []
    for i, (number, label, sub) in enumerate(stats):
        cx = 200 + i * 400
        cells.append(
            f"""  <g>
    <text x="{cx}" y="76" text-anchor="middle" font-family="{DISPLAY}" font-weight="600" font-size="56" letter-spacing="-2.5" fill="{WHITE}">{esc(number)}</text>
    <text x="{cx}" y="106" text-anchor="middle" font-family="{MONO}" font-weight="600" font-size="12" letter-spacing="2.2" fill="{INK}">{esc(label)}</text>
    <text x="{cx}" y="128" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="0.4" fill="{DIM}">{esc(sub)}</text>
  </g>"""
        )
    dividers = "\n".join(
        f'  <line x1="{x}" y1="28" x2="{x}" y2="124" stroke="{LINE}"/>' for x in (400, 800, 1200)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="At a glance: 8 first places, 15 total honors, 200+ scouts led, 20 Dhaka frames">
  <defs>
    <pattern id="strip-dots" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="12" cy="12" r="0.8" fill="#FFFFFF" fill-opacity="0.06"/>
    </pattern>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="{BG}" stroke="{FAINT}"/>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="5" fill="url(#strip-dots)"/>
{reg_marks(w, h, 10, 4)}
{dividers}
{chr(10).join(cells)}
</svg>
"""


# --------------------------------------------------------------------------
# 2. Proficiency matrix (6 axes matching saqin.is-a.dev)
# --------------------------------------------------------------------------
RADAR = [
    ("FRONTEND", 85, "JS / HTML / CSS", -90),
    ("3D & VISUAL", 75, "Three.js / WebGL / GSAP", -30),
    ("BACKEND", 60, "Python / Supabase", 30),
    ("DEPLOY", 70, "Vercel / CI/CD", 90),
    ("TOOLS", 80, "Git / Vite / Lenis", 150),
    ("DESIGN", 65, "UI/UX / Graphics", 210),
]


def polar(cx: float, cy: float, r: float, angle: float) -> tuple[float, float]:
    rad = math.radians(angle)
    return cx + r * math.cos(rad), cy + r * math.sin(rad)


def build_radar() -> str:
    w, h = 920, 560
    cx, cy, radius = 256, 308, 148
    label_r = 174

    rings = []
    for level in (0.25, 0.5, 0.75, 1.0):
        pts = [polar(cx, cy, radius * level, a) for _, _, _, a in RADAR]
        points = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        stroke = "rgba(255,255,255,0.22)" if level == 1.0 else "rgba(255,255,255,0.09)"
        rings.append(f'  <polygon points="{points}" fill="none" stroke="{stroke}" stroke-width="1"/>')

    spokes = []
    for _, _, _, angle in RADAR:
        x, y = polar(cx, cy, radius, angle)
        spokes.append(
            f'  <line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="rgba(255,255,255,0.10)" stroke-dasharray="2 3"/>'
        )

    data_pts = [polar(cx, cy, radius * value / 100.0, angle) for _, value, _, angle in RADAR]
    data_points = " ".join(f"{x:.1f},{y:.1f}" for x, y in data_pts)

    dots = "\n".join(
        f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="4.2" fill="{BG}" stroke="{WHITE}" stroke-width="1.8"/>'
        for x, y in data_pts
    )

    labels = []
    for name, _, _, angle in RADAR:
        x, y = polar(cx, cy, label_r, angle)
        if angle == -90:
            x, y, anchor, dy = cx, y, "middle", -6
        elif angle == 90:
            x, y, anchor, dy = cx, y, "middle", 14
        elif angle in (-30, 30):
            anchor, dy = "start", 4
        else:
            anchor, dy = "end", 4
        labels.append(
            f'  <text x="{x:.1f}" y="{y + dy:.1f}" text-anchor="{anchor}" font-family="{MONO}" font-weight="500" font-size="11.5" letter-spacing="1.4" fill="{SECONDARY}">{esc(name)}</text>'
        )

    rows = []
    panel_x, panel_r = 556, 876
    panel_w = panel_r - panel_x
    for i, (name, value, sub, _) in enumerate(RADAR):
        base = 104 + i * 72
        bar_y = base + 10
        bar_w = panel_w * value / 100.0
        rows.append(
            f"""  <g>
    <text x="{panel_x}" y="{base}" font-family="{MONO}" font-weight="500" font-size="12" letter-spacing="1.2" fill="{INK}">{esc(name)}</text>
    <text x="{panel_r}" y="{base}" text-anchor="end" font-family="{MONO}" font-weight="600" font-size="17" fill="{WHITE}">{value}</text>
    <rect x="{panel_x}" y="{bar_y}" width="{panel_w}" height="3" fill="#1C1C1C"/>
    <rect x="{panel_x}" y="{bar_y}" width="{bar_w:.1f}" height="3" fill="{WHITE}"/>
    <text x="{panel_x}" y="{base + 28}" font-family="{MONO}" font-size="10.5" letter-spacing="0.4" fill="{DIM}">{esc(sub)}</text>
  </g>"""
        )

    desc = "; ".join(f"{name} {value} ({sub})" for name, value, sub, _ in RADAR)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Proficiency matrix: {esc(desc)}">
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="{BG}" stroke="{FAINT}"/>
{reg_marks(w, h, 14, 4)}
  <text x="36" y="42" font-family="{MONO}" font-size="12.5" font-weight="600" letter-spacing="1.8" fill="{WHITE}">PROFICIENCY MATRIX<tspan dx="12" fill="{DIM}" font-weight="400" font-size="11" letter-spacing="1.0">6 AXES · 0 TO 100</tspan></text>
  <line x1="0" y1="60" x2="{w}" y2="60" stroke="{LINE}"/>
  <line x1="{cx - 6}" y1="{cy}" x2="{cx + 6}" y2="{cy}" stroke="rgba(255,255,255,0.28)" stroke-width="1"/>
  <line x1="{cx}" y1="{cy - 6}" x2="{cx}" y2="{cy + 6}" stroke="rgba(255,255,255,0.28)" stroke-width="1"/>

{chr(10).join(spokes)}
{chr(10).join(rings)}
  <polygon points="{data_points}" fill="#FFFFFF" fill-opacity="0.11" stroke="{WHITE}" stroke-width="1.6" stroke-linejoin="round"/>
{dots}
{chr(10).join(labels)}

{chr(10).join(rows)}

  <text x="36" y="536" font-family="{MONO}" font-size="10.5" letter-spacing="1" fill="#525252">SOURCE: SAQIN.IS-A.DEV · SYSTEMS &amp; STACK</text>
</svg>
"""


# --------------------------------------------------------------------------
# 3. Language distribution card (monochrome OKLCH-inspired ramp)
# --------------------------------------------------------------------------
LANGUAGE_COLOURS = ["#FFFFFF", "#D4D4D4", "#A3A3A3", "#737373", "#525252", "#3A3A3A", "#262626"]


def load_snapshot() -> dict:
    return json.loads((ROOT / "tools" / "github_snapshot.json").read_text())


def snapshot_label(captured_on: str) -> str:
    return captured_on[:7].replace("-", ".")


def snapshot_stamp(captured_on: str) -> str:
    return captured_on.replace("-", ".")


def build_languages() -> str:
    snapshot = load_snapshot()
    languages = [
        (name, float(pct), LANGUAGE_COLOURS[i % len(LANGUAGE_COLOURS)])
        for i, (name, pct) in enumerate(snapshot["languages"])
    ]
    w, h = 600, 240
    x0, bar_y, bar_h, bar_w_total = 28, 62, 10, 544
    gap = 2
    usable = bar_w_total - gap * max(len(languages) - 1, 0)
    segments = []
    cursor = float(x0)
    for _, pct, color in languages:
        seg_w = max(2.0, usable * pct / 100.0)
        segments.append(
            f'  <rect x="{cursor:.1f}" y="{bar_y}" width="{seg_w:.1f}" height="{bar_h}" fill="{color}"/>'
        )
        cursor += seg_w + gap

    legend = []
    columns = [(28, 286, languages[:4]), (314, 572, languages[4:])]
    for left, right, items in columns:
        for i, (name, pct, color) in enumerate(items):
            base = 108 + i * 28
            legend.append(
                f"""  <g>
    <rect x="{left}" y="{base - 9}" width="9" height="9" fill="{color}" stroke="#333333" stroke-width="0.6"/>
    <text x="{left + 17}" y="{base}" font-family="{MONO}" font-size="13.5" fill="{INK}">{esc(name)}</text>
    <text x="{right}" y="{base}" text-anchor="end" font-family="{MONO}" font-size="13.5" font-weight="600" fill="{SECONDARY}">{pct:.1f}%</text>
  </g>"""
            )

    aria = "Language distribution by code volume: " + ", ".join(
        f"{name} {pct:.1f}%" for name, pct, _ in languages
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(aria)}">
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="{BG}" stroke="{FAINT}"/>
{reg_marks(w, h, 12, 3.5)}
  <text x="28" y="34" font-family="{MONO}" font-size="13" font-weight="600" letter-spacing="1.8" fill="{WHITE}">LANGUAGES</text>
  <text x="572" y="34" text-anchor="end" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{DIM}">BY CODE VOLUME</text>
  <line x1="0" y1="48" x2="{w}" y2="48" stroke="{LINE}"/>
{chr(10).join(segments)}
{chr(10).join(legend)}
  <text x="28" y="222" font-family="{MONO}" font-size="10.5" letter-spacing="0.8" fill="#525252">GITHUB LINGUIST · SNAPSHOT {snapshot_label(snapshot['captured_on'])}</text>
  <text x="572" y="222" text-anchor="end" font-family="{MONO}" font-size="10.5" letter-spacing="0.8" fill="#525252">{len(languages):02d} LANGUAGES</text>
</svg>
"""


# --------------------------------------------------------------------------
# 4. Open-source telemetry card
# --------------------------------------------------------------------------
def build_stats() -> str:
    snapshot = load_snapshot()
    w, h = 600, 240
    blocks = [
        (28, 102, str(snapshot["public_repos"]), "PUBLIC REPOS"),
        (314, 102, str(snapshot["stars"]), "STARS EARNED"),
        (28, 174, str(snapshot["total_contributions"]), "CONTRIBUTIONS · 12 MO"),
        (314, 174, str(snapshot["since"]), "ON GITHUB SINCE"),
    ]
    cells = []
    for x, y, number, label in blocks:
        cells.append(
            f"""  <g>
    <text x="{x}" y="{y}" font-family="{DISPLAY}" font-weight="600" font-size="40" letter-spacing="-1.8" fill="{WHITE}">{esc(number)}</text>
    <text x="{x}" y="{y + 20}" font-family="{MONO}" font-weight="500" font-size="10.5" letter-spacing="1.4" fill="{DIM}">{esc(label)}</text>
  </g>"""
        )
    aria = (
        f"GitHub snapshot, {snapshot_label(snapshot['captured_on'])}: {snapshot['public_repos']} public repos, "
        f"{snapshot['stars']} stars, {snapshot['total_contributions']} contributions in the last 12 months, "
        f"on GitHub since {snapshot['since']}"
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(aria)}">
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="{BG}" stroke="{FAINT}"/>
{reg_marks(w, h, 12, 3.5)}
  <text x="28" y="34" font-family="{MONO}" font-size="13" font-weight="600" letter-spacing="1.8" fill="{WHITE}">OPEN SOURCE</text>
  <text x="572" y="34" text-anchor="end" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{DIM}">TELEMETRY</text>
  <line x1="0" y1="48" x2="{w}" y2="48" stroke="{LINE}"/>
  <line x1="292" y1="64" x2="292" y2="196" stroke="{LINE}"/>
{chr(10).join(cells)}
  <text x="28" y="222" font-family="{MONO}" font-size="10.5" letter-spacing="0.8" fill="#525252">SOURCE: GITHUB · {snapshot_stamp(snapshot['captured_on'])}</text>
  <text x="572" y="222" text-anchor="end" font-family="{MONO}" font-size="10.5" letter-spacing="0.8" fill="#525252">GITHUB.COM/SAQINNOOR</text>
</svg>
"""


# --------------------------------------------------------------------------
# 5. Monochrome dot-matrix contribution grid
# --------------------------------------------------------------------------
def build_contributions() -> str:
    data = json.loads((ROOT / "tools" / "contributions.json").read_text())
    weeks = data["weeks"]
    total = data["total"]
    active_days = sum(1 for week in weeks for _, count in week if count > 0)
    first_day = weeks[0][0][0]
    last_day = weeks[-1][-1][0]
    current_year = last_day[:4]

    w, h = 900, 232
    grid_x, grid_y, step, radius = 34, 88, 15.6, 5.2
    empty = "#151515"
    levels = [(1, 3, "#404040"), (4, 7, "#737373"), (8, 13, "#B8B8B8"), (14, 10**9, "#FFFFFF")]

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
            cx = grid_x + col * step
            cy = grid_y + row * step
            r = radius if count > 0 else 2.2
            cells.append(f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{colour(count)}"/>')

    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    labels = []
    last_month = None
    last_col = -10
    for col, week in enumerate(weeks):
        for date, _ in week:
            ym = date[:7]
            if ym != last_month:
                last_month = ym
                if date.startswith(current_year) and col > last_col + 1:
                    month_idx = int(date[5:7]) - 1
                    labels.append(
                        f'  <text x="{grid_x + col * step - 4:.1f}" y="72" font-family="{MONO}" font-size="10" letter-spacing="0.8" fill="{DIM}">{months[month_idx]}</text>'
                    )
                    last_col = col

    swatches = [empty] + [fill for _, _, fill in levels]
    legend_dots = "\n".join(
        f'  <circle cx="{772 + i * 13}" cy="206" r="4.0" fill="{fill}"/>'
        for i, fill in enumerate(swatches)
    )
    month_range = f"{snapshot_label(first_day)} — {snapshot_label(last_day)}"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Contribution dot matrix for the last 12 months: {total} contributions across {active_days} active days">
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="{BG}" stroke="{FAINT}"/>
{reg_marks(w, h, 12, 3.5)}
  <text x="28" y="34" font-family="{MONO}" font-size="12.5" font-weight="600" letter-spacing="1.8" fill="{WHITE}">ACTIVITY PULSE MATRIX<tspan dx="12" fill="{DIM}" font-weight="400" font-size="11" letter-spacing="1">LAST 12 MONTHS</tspan></text>
  <text x="872" y="34" text-anchor="end" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{DIM}">{month_range}</text>
  <line x1="0" y1="48" x2="{w}" y2="48" stroke="{LINE}"/>

{chr(10).join(labels)}
{chr(10).join(cells)}

  <text x="28" y="210" font-family="{MONO}" font-size="10.5" letter-spacing="0.8" fill="#525252">SNAPSHOT {snapshot_stamp(last_day)} · {total} CONTRIBUTIONS · {active_days} ACTIVE DAYS</text>
  <text x="758" y="210" text-anchor="end" font-family="{MONO}" font-size="10" letter-spacing="0.8" fill="{DIM}">LESS</text>
{legend_dots}
  <text x="840" y="210" font-family="{MONO}" font-size="10" letter-spacing="0.8" fill="{DIM}">MORE</text>
</svg>
"""


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    outputs = {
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
