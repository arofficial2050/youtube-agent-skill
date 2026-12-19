#!/usr/bin/env python3
"""Write the padlock logo (1080x1080) in two versions for The Truth Unlocked.

Usage: python3 padlock.py OUT_DIR
  padlock_round_keyhole.html  - the original open padlock with a classic keyhole
  padlock_T_keyhole.html      - the same padlock with a "T"-shaped keyhole (T for Truth)
Render with: node tools/render_html.js IN.html OUT.png 1080 1080
"""
import os
import sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

PAGE = """<!doctype html>
<html><head><meta charset="utf-8">
<style>
* {{ margin: 0; padding: 0; }}
html, body {{ width: 1080px; height: 1080px; background: #05070d; overflow: hidden; }}
.bg {{ position: absolute; inset: 0;
  background:
    radial-gradient(circle at 50% 46%, rgba(58,160,255,.35) 0%, rgba(58,160,255,0) 38%),
    radial-gradient(circle at 50% 62%, rgba(255,138,31,.22) 0%, rgba(255,138,31,0) 45%),
    radial-gradient(circle at 50% 50%, #10233f 0%, #080c18 55%, #05070d 100%); }}
svg {{ position: absolute; inset: 0; }}
</style></head>
<body>
<div class="bg"></div>
<svg viewBox="0 0 1080 1080" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="metal" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff"/>
      <stop offset="1" stop-color="#c9d3e3"/>
    </linearGradient>
    <linearGradient id="ring" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#3aa0ff"/>
      <stop offset="1" stop-color="#ff8a1f"/>
    </linearGradient>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="14" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <!-- outer ring, inside the circular crop -->
  <circle cx="540" cy="540" r="455" fill="none" stroke="url(#ring)" stroke-width="10" opacity=".9" filter="url(#glow)"/>

  <g transform="translate(0,55)">
  <!-- open shackle: left leg in the body, right leg lifted out -->
  <path d="M 420 480 L 420 300 A 120 120 0 0 1 660 300 L 660 355"
        fill="none" stroke="url(#metal)" stroke-width="56" stroke-linecap="round" filter="url(#glow)"/>

  <!-- lock body -->
  <rect x="330" y="440" width="420" height="340" rx="56" fill="url(#metal)" filter="url(#glow)"/>
  <rect x="330" y="440" width="420" height="340" rx="56" fill="none" stroke="#ffffff" stroke-opacity=".6" stroke-width="4"/>

  <!-- keyhole, glowing -->
  <g filter="url(#glow)">
{keyhole}
  </g>
  </g>
</svg>
</body></html>
"""

ROUND = """    <circle cx="540" cy="575" r="46" fill="#ff8a1f"/>
    <polygon points="512,600 568,600 584,700 496,700" fill="#ff8a1f"/>
    <circle cx="540" cy="575" r="24" fill="#ffd9a8"/>"""

# "T" keyhole: crossbar + stem, with a lighter core so it reads as light coming through
T = """    <rect x="440" y="525" width="200" height="56" rx="12" fill="#ff8a1f"/>
    <rect x="510" y="560" width="60" height="150" rx="12" fill="#ff8a1f"/>
    <rect x="458" y="540" width="164" height="24" rx="8" fill="#ffd9a8"/>
    <rect x="528" y="560" width="24" height="132" rx="8" fill="#ffd9a8"/>"""

for name, kh in (("padlock_round_keyhole", ROUND), ("padlock_T_keyhole", T)):
    with open(os.path.join(OUT, name + ".html"), "w") as f:
        f.write(PAGE.format(keyhole=kh))
    print(name)
