#!/usr/bin/env python3
"""Build assets/banner.svg for SaqinNoor/SaqinNoor profile README.

Full-bleed sterile monochrome Vercel x ctOS banner (no portrait):
  - Full-width procedural 8x8 ordered Bayer dither field (matching heroShader.js 1.7x)
  - Hairline architectural frame, vertical guide rail, corner + registration marks
  - Concentric optical aperture framing the glowing Dither Prism emblem on the right
  - White status orb, crisp display title, halftone-stippled subtitle, quiet metadata

Run from repo root:
    python3 tools/build_banner.py
"""

from __future__ import annotations

import base64
import io
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

W, H = 1600, 560
RAIL_X = 1040
PRISM_CX = 1296
PRISM_CY = 280


def bayer2(x: int, y: int) -> float:
    return (((x & 1) * 0.5) + ((y & 1) * (y & 1) * 0.75)) % 1.0


def bayer4(x: int, y: int) -> float:
    return bayer2(x >> 1, y >> 1) * 0.25 + bayer2(x, y)


def bayer8(x: int, y: int) -> float:
    return bayer4(x >> 1, y >> 1) * 0.25 + bayer2(x, y)


BAYER = [[bayer8(x, y) for x in range(8)] for y in range(8)]


def hash21(ix: int, iy: int) -> float:
    n = math.sin(ix * 127.1 + iy * 311.7) * 43758.5453123
    return n - math.floor(n)


def vnoise(x: float, y: float) -> float:
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    ux = fx * fx * (3.0 - 2.0 * fx)
    uy = fy * fy * (3.0 - 2.0 * fy)
    a = hash21(ix, iy)
    b = hash21(ix + 1, iy)
    c = hash21(ix, iy + 1)
    d = hash21(ix + 1, iy + 1)
    return (a + (b - a) * ux) + (c - a) * uy + (a - b - c + d) * ux * uy


def fbm(x: float, y: float) -> float:
    v = 0.0
    a = 0.5
    for _ in range(4):
        v += a * vnoise(x, y)
        nx = (0.8 * x + 0.6 * y) * 2.02 + 11.3
        ny = (-0.6 * x + 0.8 * y) * 2.02 + 6.7
        x, y = nx, ny
        a *= 0.5
    return v


def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if x < lo else (hi if x > hi else x)


def smoothstep(e0: float, e1: float, x: float) -> float:
    t = clamp((x - e0) / (e1 - e0))
    return t * t * (3.0 - 2.0 * t)


def render_dither_bg_uri() -> str:
    """Render full-bleed 8x8 ordered Bayer dither field + soft prism glow as PNG data URI."""
    px = 2
    bw, bh = W // px, H // px
    img = Image.new("RGB", (bw, bh), (0, 0, 0))
    pix = img.load()
    aspect = W / H
    ox, oy = (PRISM_CX / W) * aspect, PRISM_CY / H
    rng = random.Random(2027)

    for by in range(bh):
        v = by / bh
        scan = 0.94 + 0.06 * math.sin(by * px * 1.45)
        for bx in range(bw):
            u = bx / bw
            ax = u * aspect
            p_x = (u - 0.5) * aspect * 2.1
            p_y = (v - 0.5) * 2.1
            n1 = fbm(p_x * 1.35 + 1.4, p_y * 1.35 - 0.7)
            n2 = fbm(p_x * 2.45 + n1 * 1.55 - 0.4, p_y * 2.45 + n1 * 1.15)
            topo = smoothstep(0.18, 0.86, n2)

            d = math.hypot(ax - ox, v - oy)
            ring = math.sin(d * 18.0 - 0.5) * 0.5 + 0.5
            radial = math.exp(-d * 1.05)
            diag = ax * 0.62 + v * 0.38
            sweep = math.exp(-((diag - 1.72) * 4.4) ** 2) * 0.36

            # Quiet under left headline, rich organic field sweeping around right Dither Prism
            comp = smoothstep(0.16, 0.82, u)
            field = (topo * 0.58 + ring * radial * 0.46 + sweep) * (0.14 + comp * 1.06)
            signal = clamp(field * 0.92 + math.sin(field * 15.5) * 0.09)

            on = 1.0 if signal * 0.80 > BAYER[by & 7][bx & 7] else 0.0
            lum = on * (0.17 + 0.46 * signal) * scan
            vig = smoothstep(1.45, 0.30, math.hypot((u - 0.62) * 1.1, (v - 0.5) * 1.3))
            lum *= 0.42 + 0.58 * vig
            recess = smoothstep(0.06, 0.25, d)
            lum *= 0.30 + 0.70 * recess
            c = int(clamp(lum * 0.88 + (rng.random() - 0.5) * 0.01) * 255)
            pix[bx, by] = (c, c, c)

    full = img.resize((W, H), Image.NEAREST).convert("RGBA")

    # Subtle ambient optical bloom behind Dither Prism
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((PRISM_CX - 190, PRISM_CY - 190, PRISM_CX + 190, PRISM_CY + 190), fill=(255, 255, 255, 42))
    glow = glow.filter(ImageFilter.GaussianBlur(78))
    full = Image.alpha_composite(full, glow)

    # Soft dark scrim behind left headline for razor contrast
    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for x in range(0, 920):
        t = 1.0 - smoothstep(180, 920, x)
        sd.line((x, 0, x, H), fill=(0, 0, 0, int(t * 212)))
    full = Image.alpha_composite(full, scrim).convert("RGB")

    buf = io.BytesIO()
    full.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def build() -> str:
    dither_uri = render_dither_bg_uri()

    scale = 0.72
    tx = PRISM_CX - 256 * scale
    ty = PRISM_CY - 256 * scale

    squares = [
        (256.5, 102, 26, 1.00), (256.5, 149, 26, 1.00), (256.5, 196, 26, 1.00),
        (256.5, 243, 26, 1.00), (256.5, 290, 26, 1.00), (256.5, 337, 26, 1.00),
        (256.5, 384, 26, 1.00),
        (303.5, 126, 24, 0.94), (303.5, 173, 24, 0.62), (303.5, 220, 24, 0.98),
        (303.5, 268, 24, 0.98), (303.5, 315, 24, 0.62), (303.5, 362, 24, 0.94),
        (350.5, 174.5, 21, 0.88), (350.5, 221.5, 21, 0.52),
        (350.5, 269.5, 21, 0.52), (350.5, 316.5, 21, 0.88),
        (395.5, 222.5, 18, 0.92), (395.5, 271.5, 18, 0.60),
        (428.5, 248.5, 15, 0.80),
    ]
    prism_rects = "\n      ".join(
        f'<rect x="{x}" y="{y}" width="{sz}" height="{sz}" rx="1.5" opacity="{op:.2f}"/>'
        for x, y, sz, op in squares
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="bannerTitle bannerDesc">
  <title id="bannerTitle">Saqin Noor — Frontend &amp; WebGL</title>
  <desc id="bannerDesc">Saqin Noor, ISC-27 at Ideal School &amp; College, Dhaka. Frontend developer, WebGL creator, leader, and achiever.</desc>
  <defs>
    <linearGradient id="wing-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#D4D4D4"/>
      <stop offset="100%" stop-color="#FFFFFF"/>
    </linearGradient>
    <pattern id="sub-dots" width="5" height="5" patternUnits="userSpaceOnUse">
      <circle cx="1.8" cy="1.8" r="1.25" fill="#FFFFFF" fill-opacity="0.95"/>
    </pattern>
    <linearGradient id="sub-base" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#9A9A9A"/>
      <stop offset="55%" stop-color="#D2D2D2"/>
      <stop offset="100%" stop-color="#767676"/>
    </linearGradient>
    <filter id="prism-glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="20" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <rect width="{W}" height="{H}" fill="#000000"/>
  <image x="0" y="0" width="{W}" height="{H}" href="{dither_uri}"/>

  <!-- Architectural hairline frame & dashed guide rail -->
  <rect x="28" y="28" width="{W - 56}" height="{H - 56}" fill="none" stroke="#FFFFFF" stroke-opacity="0.15" stroke-width="1"/>
  <line x1="{RAIL_X}" y1="28" x2="{RAIL_X}" y2="{H - 28}" stroke="#FFFFFF" stroke-opacity="0.09" stroke-width="1" stroke-dasharray="3 7"/>

  <!-- Corner & rail + registration marks -->
  <g stroke="#FFFFFF" stroke-opacity="0.62" stroke-width="1.35">
    <path d="M 19 28 H 37 M 28 19 V 37"/>
    <path d="M {W - 37} 28 H {W - 19} M {W - 28} 19 V 37"/>
    <path d="M 19 {H - 28} H 37 M 28 {H - 37} V {H - 19}"/>
    <path d="M {W - 37} {H - 28} H {W - 19} M {W - 28} {H - 37} V {H - 19}"/>
    <path d="M {RAIL_X - 7} 28 H {RAIL_X + 7} M {RAIL_X} 21 V 35" stroke-opacity="0.42"/>
    <path d="M {RAIL_X - 7} {H - 28} H {RAIL_X + 7} M {RAIL_X} {H - 35} V {H - 21}" stroke-opacity="0.42"/>
  </g>

  <!-- Right optical aperture framing Dither Prism -->
  <g fill="none" stroke="#FFFFFF" transform="translate({PRISM_CX}, {PRISM_CY})">
    <circle r="196" stroke-opacity="0.11" stroke-width="1"/>
    <circle r="168" stroke-opacity="0.18" stroke-width="1" stroke-dasharray="2 7"/>
    <circle r="142" stroke-opacity="0.08" stroke-width="1"/>
    <g stroke-opacity="0.34" stroke-width="1.2">
      <line x1="-212" y1="0" x2="-182" y2="0"/>
      <line x1="182" y1="0" x2="212" y2="0"/>
      <line x1="0" y1="-212" x2="0" y2="-182"/>
      <line x1="0" y1="182" x2="0" y2="212"/>
    </g>
    <path d="M -138 -138 A 196 196 0 0 1 -68 -184" stroke-opacity="0.45" stroke-width="1.6"/>
    <path d="M 138 138 A 196 196 0 0 1 68 184" stroke-opacity="0.45" stroke-width="1.6"/>
  </g>

  <!-- Top & bottom telemetry pills on right column -->
  <rect x="{PRISM_CX - 134}" y="54" width="268" height="26" rx="13" fill="#000000" fill-opacity="0.78" stroke="#FFFFFF" stroke-opacity="0.16" stroke-width="1"/>
  <text x="{PRISM_CX}" y="71" fill="#CCCCCC" font-family="'JetBrains Mono','SFMono-Regular',Consolas,monospace" font-size="10.5" letter-spacing="1.4" text-anchor="middle">OPTICAL FIELD · BAYER 8×8</text>

  <rect x="{PRISM_CX - 114}" y="{H - 80}" width="228" height="26" rx="13" fill="#000000" fill-opacity="0.78" stroke="#FFFFFF" stroke-opacity="0.16" stroke-width="1"/>
  <text x="{PRISM_CX}" y="{H - 63}" fill="#CCCCCC" font-family="'JetBrains Mono','SFMono-Regular',Consolas,monospace" font-size="10.5" letter-spacing="1.2" text-anchor="middle">23.7465° N · 90.4152° E</text>

  <!-- Perfected Dither Prism emblem -->
  <g transform="translate({tx:.2f}, {ty:.2f}) scale({scale})" filter="url(#prism-glow)">
    <polygon points="240.5,84 240.5,428 68.5,256" fill="url(#wing-grad)"/>
    <g fill="#FFFFFF">
      {prism_rects}
    </g>
  </g>

  <!-- Status pill (white orb matching live site) -->
  <rect x="76" y="76" width="380" height="32" rx="16" fill="#000000" fill-opacity="0.72" stroke="#FFFFFF" stroke-opacity="0.20" stroke-width="1"/>
  <circle cx="96" cy="92" r="3.6" fill="#FFFFFF"/>
  <text x="110" y="96.5" font-family="'JetBrains Mono','SFMono-Regular',Consolas,'DejaVu Sans Mono',monospace" font-size="12.5" letter-spacing="1.3" fill="#D4D4D4">DHAKA, BANGLADESH · ISC—27</text>

  <!-- Display title -->
  <text x="72" y="272" font-family="'Inter Display','Inter','Helvetica Neue',Arial,sans-serif" font-weight="600" font-size="128" letter-spacing="-5.2" fill="#FFFFFF">Saqin Noor</text>

  <!-- Halftone-stippled subtitle -->
  <text x="74" y="368" font-family="'Inter Display','Inter','Helvetica Neue',Arial,sans-serif" font-weight="500" font-size="76" letter-spacing="-3" fill="url(#sub-base)" fill-opacity="0.72">Frontend &amp; WebGL</text>
  <text x="74" y="368" font-family="'Inter Display','Inter','Helvetica Neue',Arial,sans-serif" font-weight="500" font-size="76" letter-spacing="-3" fill="url(#sub-dots)" fill-opacity="0.68">Frontend &amp; WebGL</text>

  <!-- Quiet descriptor -->
  <text x="76" y="428" font-family="'Inter','Helvetica Neue',Arial,sans-serif" font-size="22" fill="#A3A3A3">Interfaces, real-time GLSL shaders &amp; interactive web systems.</text>

  <!-- Footer metadata row -->
  <line x1="76" y1="468" x2="780" y2="468" stroke="#FFFFFF" stroke-opacity="0.16" stroke-width="1"/>
  <text x="76" y="504" font-family="'JetBrains Mono','SFMono-Regular',Consolas,'DejaVu Sans Mono',monospace" font-size="16" font-weight="500" letter-spacing="0.5" fill="#FFFFFF">saqin.is-a.dev</text>
  <text x="248" y="504" font-family="'JetBrains Mono','SFMono-Regular',Consolas,'DejaVu Sans Mono',monospace" font-size="14.5" letter-spacing="0.6" fill="#8C8C8C">·   Ideal School &amp; College   ·   2026</text>
</svg>
"""


def main() -> None:
    out = ASSETS / "banner.svg"
    svg = build()
    out.write_text(svg, encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)} ({len(svg):,} bytes)")


if __name__ == "__main__":
    main()
