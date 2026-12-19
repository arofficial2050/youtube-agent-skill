#!/usr/bin/env python3
"""Fabrication-ready SVG of the reception sign (matte black version), text converted to outlines.

Usage:
    pip install fonttools
    python3 fabrication_svg.py OUT.svg [--font /path/to/Inter-Black.otf]

Layers (as SVG groups with ids, so a sign maker can separate them):
  lock_body      - padlock body with the keyhole cut out          -> matte black, 20-30 mm standoff
  lock_shackle   - open shackle                                   -> matte black, same depth
  keyhole_light  - keyhole shape                                  -> amber acrylic, lit by warm orange LED
  keyhole_T      - the T inside the keyhole                       -> warm white (brighter LED / diffuser)
  wordmark       - THE TRUTH / UNLOCKED as outlines               -> matte black letters, standoff
  halo_note      - (not cut) behind body, shackle and letters: warm white LED halo onto the wall
Units: 1 SVG unit = 1 mm. Overall size ~ 900 x 1060 mm; scale uniformly for the wall.
"""
import argparse

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--font", default="/usr/share/fonts/opentype/inter/Inter-Black.otf")
a = ap.parse_args()

font = TTFont(a.font)
gs = font.getGlyphSet()
cmap = font.getBestCmap()
upm = font["head"].unitsPerEm


def text_path(text, size, letter_spacing, cx, baseline):
    """Outline a line of text, centred on cx, as one SVG path string (y down)."""
    scale = size / upm
    widths = [gs[cmap[ord(ch)]].width * scale for ch in text]
    total = sum(widths) + letter_spacing * (len(text) - 1)
    x = cx - total / 2
    d = []
    for ch, w in zip(text, widths):
        pen = SVGPathPen(gs)
        tpen = TransformPen(pen, (scale, 0, 0, -scale, x, baseline))
        gs[cmap[ord(ch)]].draw(tpen)
        d.append(pen.getCommands())
        x += w + letter_spacing
    return " ".join(d)


# Logo geometry (same as brand/padlock.py, version TE), shifted so the sign starts near 0,0
dx, dy = -280, -130
body = f"M {330+dx+56} {440+dy} h {420-112} a 56 56 0 0 1 56 56 v {340-112} a 56 56 0 0 1 -56 56 h {-(420-112)} a 56 56 0 0 1 -56 -56 v {-(340-112)} a 56 56 0 0 1 56 -56 Z"
def keyhole_outline():
    """One closed outline: circle (540,575) r=64 joined to the flared foot (503,600)-(480,724) / (577,600)-(600,724)."""
    import math
    cxk, cyk, r = 540.0, 575.0, 64.0
    def hit(x0, y0, x1, y1):            # first point on segment (x0,y0)->(x1,y1) leaving the circle
        lo, hi = 0.0, 1.0
        for _ in range(60):
            m = (lo + hi) / 2
            x, y = x0 + (x1 - x0) * m, y0 + (y1 - y0) * m
            if math.hypot(x - cxk, y - cyk) < r: lo = m
            else: hi = m
        return x0 + (x1 - x0) * hi, y0 + (y1 - y0) * hi
    # extend the foot's sides upward so they meet the circle
    lx, ly = hit(503 + 23 * 30 / 124, 570, 480, 724)
    rx, ry = hit(577 - 23 * 30 / 124, 570, 600, 724)
    return (f"M {lx+dx:.2f} {ly+dy:.2f} A {r} {r} 0 1 1 {rx+dx:.2f} {ry+dy:.2f} "
            f"L {600+dx} {724+dy} L {480+dx} {724+dy} Z")
keyhole = keyhole_outline()
T = (f"M {490+dx} {544+dy} L {590+dx} {544+dy} L {593+dx} {550+dy} L {581+dx} {576+dy} L {499+dx} {576+dy} L {487+dx} {550+dy} Z "
     f"M {525+dx} {576+dy} L {555+dx} {576+dy} L {572+dx} {708+dy} L {508+dx} {708+dy} Z")
shackle = f"M {420+dx} {480+dy} L {420+dx} {300+dy} A 120 120 0 0 1 {660+dx} {300+dy} L {660+dx} {355+dy}"

cx = 540 + dx
w1 = text_path("THE TRUTH", 52, 26, cx, 790)
w2 = text_path("UNLOCKED", 118, 8, cx, 905)

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="900mm" height="1000mm" viewBox="-190 0 900 1000">
  <title>The Truth Unlocked - reception sign, matte black with warm halo (1 unit = 1 mm)</title>
  <g id="lock_shackle" fill="none" stroke="#1a1b1e" stroke-width="56" stroke-linecap="round"><path d="{shackle}"/></g>
  <g id="lock_body" fill="#1a1b1e" fill-rule="evenodd"><path d="{body} {keyhole}"/></g>
  <g id="keyhole_light" fill="#ff8a1f"><path d="{keyhole}"/></g>
  <g id="keyhole_T" fill="#fff0d9"><path d="{T}"/></g>
  <g id="wordmark" fill="#1a1b1e"><path d="{w1}"/><path d="{w2}"/></g>
  <!-- halo_note: warm white LED (approx. 3000K) behind lock_body, lock_shackle and wordmark, shining onto the wall -->
</svg>
"""
with open(a.out, "w") as f:
    f.write(svg)
print("wrote", a.out)
