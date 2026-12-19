#!/usr/bin/env python3
"""Write the padlock logo (1080x1080) in two versions for The Truth Unlocked.

Usage: python3 padlock.py OUT_DIR
  padlock_round_keyhole.html  - the original open padlock with a classic keyhole
  padlock_T_keyhole.html      - the same padlock with a "T"-shaped keyhole (T for Truth)
  padlock_TA_hub / TB_flared / TC_light - keyholes that read as a keyhole first, then as a "T"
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

def glowing(shape, cx=540, cy=620, s=0.55):
    """Orange keyhole with a lighter core: the same shape scaled down around (cx, cy)."""
    core = shape.replace('fill="#ff8a1f"', 'fill="#ffe2bd"')
    return (f"    <g fill=\"#ff8a1f\">{shape}</g>\n"
            f"    <g transform=\"translate({cx},{cy}) scale({s}) translate({-cx},{-cy})\">{core}</g>")

# A: keyhole circle as the hub of the T crossbar, keyhole-flared stem
A_SHAPE = ('<circle cx="540" cy="560" r="50" fill="#ff8a1f"/>'
           '<rect x="420" y="540" width="240" height="40" rx="20" fill="#ff8a1f"/>'
           '<polygon points="512,590 568,590 594,720 486,720" fill="#ff8a1f"/>')
# B: crossbar with slanted ends, stem flaring like an antique keyhole
B_SHAPE = ('<path d="M 418 528 L 662 528 Q 668 528 664 536 L 646 580 L 434 580 L 416 536 Q 412 528 418 528 Z" fill="#ff8a1f"/>'
           '<path d="M 514 580 L 566 580 L 598 716 Q 600 724 592 724 L 488 724 Q 480 724 482 716 Z" fill="#ff8a1f"/>')
# C: classic round keyhole; the light inside it forms a T
C_RING = ('    <circle cx="540" cy="575" r="62" fill="#ff8a1f"/>\n'
          '    <polygon points="505,600 575,600 598,722 482,722" fill="#ff8a1f"/>\n'
          '    <rect x="492" y="548" width="96" height="26" rx="8" fill="#ffe2bd"/>\n'
          '    <rect x="527" y="560" width="26" height="140" rx="8" fill="#ffe2bd"/>')

# D: the T-key itself, glowing on the lock body (the key that opened it)
D_KEY = ('    <rect x="466" y="498" width="148" height="34" rx="9" fill="#ff8a1f"/>\n'
         '    <rect x="524" y="520" width="32" height="30" fill="#ff8a1f"/>\n'
         '    <circle cx="540" cy="572" r="28" fill="none" stroke="#ff8a1f" stroke-width="16"/>\n'
         '    <rect x="529" y="598" width="22" height="134" rx="6" fill="#ff8a1f"/>\n'
         '    <rect x="549" y="690" width="34" height="15" rx="4" fill="#ff8a1f"/>\n'
         '    <rect x="549" y="714" width="25" height="15" rx="4" fill="#ff8a1f"/>\n'
         '    <circle cx="540" cy="572" r="10" fill="#ffe2bd"/>\n'
         '    <rect x="478" y="508" width="124" height="12" rx="6" fill="#ffe2bd"/>')
# E: C's round keyhole with B's creative T (slanted crossbar, flaring stem) as the light inside
E_MIX = ('    <circle cx="540" cy="575" r="64" fill="#ff8a1f"/>\n'
         '    <polygon points="503,600 577,600 600,724 480,724" fill="#ff8a1f"/>\n'
         '    <path d="M 490 544 L 590 544 Q 595 544 593 550 L 581 576 L 499 576 L 487 550 Q 485 544 490 544 Z" fill="#ffe2bd"/>\n'
         '    <path d="M 525 576 L 555 576 L 572 702 Q 573 708 567 708 L 513 708 Q 507 708 508 702 Z" fill="#ffe2bd"/>')

VERSIONS = (("padlock_round_keyhole", ROUND), ("padlock_T_keyhole", T),
            ("padlock_TA_hub", glowing(A_SHAPE)), ("padlock_TB_flared", glowing(B_SHAPE, cy=615)),
            ("padlock_TC_light", C_RING), ("padlock_TD_key", D_KEY), ("padlock_TE_mix", E_MIX))
for name, kh in VERSIONS:
    with open(os.path.join(OUT, name + ".html"), "w") as f:
        f.write(PAGE.format(keyhole=kh))
    print(name)
