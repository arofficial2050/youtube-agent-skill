#!/usr/bin/env python3
"""Designer-grade flat versions of the logo (open padlock, T keyhole), same colour scheme.

No glows, blurs or soft gradients: flat shapes on a consistent geometry.
Usage: python3 logo_flat.py OUT_DIR   (then render: node tools/render_html.js X.html X.png 1080 1080)

Geometry (1080 grid, centred at 540,540; the lock is then scaled x1.5 about the centre):
  body      300 x 248, corner radius 48, top-left (390, 512)
  shackle   stroke 52 (= body corner radius + 4), inner width 168, left leg into the body,
            right leg ends 66 above the body
  keyhole   circle r 46 at (540, 610) + foot to y 704 (width 56 at top -> 84 at bottom)
  T         crossbar 76 x 18, stem 20 -> 28, inside the keyhole
"""
import os
import sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

NAVY = "#0b1426"
WHITE = "#f5f7fa"
GREY = "#d4dbe6"
AMBER = "#ff8a1f"
BLUE = "#3aa0ff"

BODY = '<rect x="390" y="512" width="300" height="248" rx="48"/>'
# shackle: centre line from left leg (inside body) up, over, down to a lifted right end
SHACKLE = ('<path d="M 466 540 L 466 420 A 74 74 0 0 1 614 420 L 614 446" fill="none" '
           'stroke-width="52" stroke-linecap="round"/>')


def keyhole_d():
    # circle r46 at (540,610), foot from the circle down to (498,704)-(582,704)
    return ("M 516.6 649.6 A 46 46 0 1 1 563.4 649.6 L 582 704 L 498 704 Z")


T_D = ("M 503 592 L 577 592 L 571 610 L 509 610 Z "      # crossbar, slightly tapered (from version B)
       "M 530 610 L 550 610 L 555 682 L 525 682 Z")       # stem flaring down

PAGE = """<!doctype html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0}}html,body{{width:1080px;height:1080px;overflow:hidden;background:{bg}}}svg{{position:absolute;inset:0}}
</style></head><body><svg viewBox="0 0 1080 1080" xmlns="http://www.w3.org/2000/svg">
<rect width="1080" height="1080" fill="{bg}"/>
<g transform="translate(540,540) scale(1.5) translate(-540,-540)">{art}</g>
{ring}
</svg></body></html>"""

# P1: negative-space keyhole (shows the navy background), amber T inside
p1 = f"""
<mask id="m"><rect width="1080" height="1080" fill="#fff"/><path d="{keyhole_d()}" fill="#000"/></mask>
<g fill="{WHITE}" stroke="{WHITE}" mask="url(#m)">{SHACKLE}{BODY}</g>
<path d="{T_D}" fill="{AMBER}"/>
"""

# P2: two-tone body for depth (right half light grey), amber keyhole with the T cut out in navy
p2 = f"""
<clipPath id="right"><rect x="540" y="0" width="540" height="1080"/></clipPath>
<g fill="{WHITE}" stroke="{WHITE}">{SHACKLE}{BODY}</g>
<g fill="{GREY}" stroke="{GREY}" clip-path="url(#right)">{SHACKLE}{BODY}</g>
<path d="{keyhole_d()}" fill="{AMBER}"/>
<path d="{T_D}" fill="{NAVY}"/>
"""

# P3: P1 inside a thin split ring (blue / amber), echoing the cover's blue->orange line
ring = f"""
<path d="M 540 120 A 420 420 0 0 0 540 960" fill="none" stroke="{BLUE}" stroke-width="14"/>
<path d="M 540 120 A 420 420 0 0 1 540 960" fill="none" stroke="{AMBER}" stroke-width="14"/>
"""

# Emboss / deboss of P3: soft bevel from a distant light, no gloss.
# feDiffuseLighting on the blurred alpha gives edge shading; arithmetic k1=1.41 keeps flat areas at their
# own colour (flat normal . light(45deg) = 0.707 -> x1.41 = 1.0).
def bevel_filter(fid, azimuth, drop):
    shadow = ('<feDropShadow dx="0" dy="10" stdDeviation="9" flood-color="#000" flood-opacity=".55"/>'
              if drop else '')
    return f"""<filter id="{fid}" x="-15%" y="-15%" width="130%" height="130%">
  <feGaussianBlur in="SourceAlpha" stdDeviation="5" result="b"/>
  <feDiffuseLighting in="b" surfaceScale="5" diffuseConstant="1" lighting-color="#fff" result="d">
    <feDistantLight azimuth="{azimuth}" elevation="45"/></feDiffuseLighting>
  <feComposite in="d" in2="SourceAlpha" operator="in" result="di"/>
  <feComposite in="SourceGraphic" in2="di" operator="arithmetic" k1="1.41" k2="0" k3="0" k4="0" result="lit"/>
  {shadow}
</filter>"""

EMB = bevel_filter("emb", 225, True)      # light from top-left -> raised
DEB = bevel_filter("deb", 45, False)      # light from bottom-right -> pressed in
# inner shadow for the debossed version: a dark offset copy clipped to the shape
INNER = """<filter id="inner" x="-10%" y="-10%" width="120%" height="120%">
  <feOffset dx="4" dy="6"/><feGaussianBlur stdDeviation="4" result="o"/>
  <feComposite in="SourceAlpha" in2="o" operator="out" result="edge"/>
  <feFlood flood-color="#000" flood-opacity=".45"/><feComposite in2="edge" operator="in" result="sh"/>
  <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="sh"/></feMerge>
</filter>"""

def p3_with(filt_id, extra_defs, inner=False):
    lock = f'<g filter="url(#{filt_id})">' + (f'<g filter="url(#inner)">{p1}</g>' if inner else p1) + '</g>'
    rg = f'<g filter="url(#{filt_id})">{ring}</g>'
    return f"<defs>{extra_defs}</defs>" + lock, rg

emb_art, emb_ring = p3_with("emb", EMB)
deb_art, deb_ring = p3_with("deb", DEB + INNER, inner=True)

for name, art, rg in (("P1_negative_space", p1, ""), ("P2_two_tone", p2, ""), ("P3_badge_ring", p1, ring),
                      ("P3_emboss", emb_art, emb_ring), ("P3_deboss", deb_art, deb_ring)):
    with open(os.path.join(OUT, name + ".html"), "w") as f:
        f.write(PAGE.format(bg=NAVY, art=art, ring=rg))
    print(name)
