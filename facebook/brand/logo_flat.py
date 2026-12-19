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

for name, art, rg in (("P1_negative_space", p1, ""), ("P2_two_tone", p2, ""), ("P3_badge_ring", p1, ring)):
    with open(os.path.join(OUT, name + ".html"), "w") as f:
        f.write(PAGE.format(bg=NAVY, art=art, ring=rg))
    print(name)
