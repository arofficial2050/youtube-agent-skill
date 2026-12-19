#!/usr/bin/env python3
"""Write four logo-concept HTML files (1080x1080 SVG) for The Truth Unlocked.

Usage: python3 logo_concepts.py OUT_DIR   then render each with tools/render_html.js
"""
import os
import sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

PAGE = """<!doctype html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0}}html,body{{width:1080px;height:1080px;overflow:hidden;background:{bg0}}}
.bg{{position:absolute;inset:0;background:radial-gradient(circle at 50% 46%,{glow} 0%,rgba(0,0,0,0) 42%),
radial-gradient(circle at 50% 50%,{bg1} 0%,{bg2} 60%,{bg0} 100%)}}svg{{position:absolute;inset:0}}
</style></head><body><div class="bg"></div>
<svg viewBox="0 0 1080 1080" xmlns="http://www.w3.org/2000/svg"><defs>
<linearGradient id="gold" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="{m0}"/><stop offset=".45" stop-color="{m1}"/><stop offset="1" stop-color="{m2}"/></linearGradient>
<linearGradient id="ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{r0}"/><stop offset="1" stop-color="{r1}"/></linearGradient>
<radialGradient id="light" cx="50%" cy="50%" r="50%">
<stop offset="0" stop-color="#ffffff"/><stop offset=".35" stop-color="{l1}"/><stop offset="1" stop-color="{l2}" stop-opacity="0"/></radialGradient>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="12" result="b"/>
<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="kh"><circle cx="540" cy="470" r="150"/><polygon points="455,560 625,560 680,820 400,820"/></clipPath>
</defs>
<circle cx="540" cy="540" r="455" fill="none" stroke="url(#ring)" stroke-width="12" filter="url(#glow)"/>
{art}
</svg></body></html>"""

# 1. Eye inside a keyhole — black + gold
eye = """
<g clip-path="url(#kh)">
  <rect x="380" y="300" width="320" height="540" fill="#0b0b0b"/>
  <circle cx="540" cy="520" r="230" fill="url(#light)" opacity=".35"/>
  <path d="M 395 520 Q 540 400 685 520 Q 540 640 395 520 Z" fill="#f7f2e6"/>
  <circle cx="540" cy="520" r="62" fill="url(#gold)"/>
  <circle cx="540" cy="520" r="30" fill="#0b0b0b"/>
  <circle cx="556" cy="504" r="11" fill="#ffffff"/>
</g>
<g fill="none" stroke="url(#gold)" stroke-width="16" filter="url(#glow)">
  <circle cx="540" cy="470" r="150"/>
</g>
<path d="M 455 560 L 400 820 L 680 820 L 625 560" fill="none" stroke="url(#gold)" stroke-width="16" stroke-linejoin="round" filter="url(#glow)"/>
"""

# 2. Key whose bow is a 'T' — crimson + gold
key = """
<g filter="url(#glow)" fill="url(#gold)">
  <!-- T-shaped bow -->
  <rect x="330" y="230" width="420" height="96" rx="20"/>
  <rect x="492" y="300" width="96" height="140" rx="10"/>
  <!-- ring under the T -->
  <circle cx="540" cy="470" r="62" fill="none" stroke="url(#gold)" stroke-width="30"/>
  <!-- shaft -->
  <rect x="514" y="525" width="52" height="300" rx="12"/>
  <!-- bit (teeth) -->
  <rect x="566" y="700" width="90" height="34" rx="6"/>
  <rect x="566" y="760" width="64" height="34" rx="6"/>
</g>
<circle cx="540" cy="470" r="32" fill="url(#light)"/>
"""

# 3. Glowing keyhole in a globe — teal + gold
globe = """
<g fill="none" stroke="#7fe3d0" stroke-opacity=".45" stroke-width="5">
  <circle cx="540" cy="540" r="330"/>
  <ellipse cx="540" cy="540" rx="330" ry="120"/>
  <ellipse cx="540" cy="540" rx="330" ry="235"/>
  <ellipse cx="540" cy="540" rx="120" ry="330"/>
  <ellipse cx="540" cy="540" rx="235" ry="330"/>
  <line x1="210" y1="540" x2="870" y2="540"/><line x1="540" y1="210" x2="540" y2="870"/>
</g>
<circle cx="540" cy="540" r="260" fill="url(#light)" opacity=".55"/>
<g filter="url(#glow)" fill="#0a1f22" stroke="url(#gold)" stroke-width="14">
  <path d="M 540 360 A 95 95 0 0 1 588 537 L 622 700 L 458 700 L 492 537 A 95 95 0 0 1 540 360 Z"/>
</g>
<g clip-path="url(#none)"><path d="M 540 395 A 60 60 0 0 1 570 507 L 592 660 L 488 660 L 510 507 A 60 60 0 0 1 540 395 Z" fill="url(#light)"/></g>
"""

# 4. Open book with light from a keyhole — maroon + gold
book = """
<path d="M 540 390 L 540 760" stroke="#ffe7a3" stroke-width="4"/>
<circle cx="540" cy="470" r="250" fill="url(#light)" opacity=".5"/>
<g filter="url(#glow)" fill="url(#gold)">
  <path d="M 540 420 C 450 380 330 380 230 420 L 230 760 C 330 720 450 720 540 760 Z"/>
  <path d="M 540 420 C 630 380 750 380 850 420 L 850 760 C 750 720 630 720 540 760 Z"/>
</g>
<g fill="none" stroke="#6b1324" stroke-opacity=".55" stroke-width="6">
  <path d="M 280 480 C 350 460 430 460 500 480"/><path d="M 280 540 C 350 520 430 520 500 540"/>
  <path d="M 280 600 C 350 580 430 580 500 600"/><path d="M 280 660 C 350 640 430 640 500 660"/>
  <path d="M 580 480 C 650 460 730 460 800 480"/><path d="M 580 540 C 650 520 730 520 800 540"/>
  <path d="M 580 600 C 650 580 730 580 800 600"/><path d="M 580 660 C 650 640 730 640 800 660"/>
</g>
<g filter="url(#glow)">
  <circle cx="540" cy="275" r="52" fill="#fff6dc"/>
  <polygon points="512,305 568,305 590,400 490,400" fill="#fff6dc"/>
</g>
"""

concepts = {
    "1_eye_keyhole_black_gold": dict(art=eye, bg0="#050505", bg1="#2a2416", bg2="#0d0b08", glow="rgba(242,193,78,.30)", m0="#fff1c1", m1="#f2c14e", m2="#b8862b", r0="#fff1c1", r1="#b8862b", l1="#ffe7a3", l2="#f2c14e"),
    "2_T_key_crimson_gold": dict(art=key, bg0="#1a0306", bg1="#7a0f1c", bg2="#3a060d", glow="rgba(242,193,78,.25)", m0="#fff1c1", m1="#f2c14e", m2="#b8862b", r0="#fff1c1", r1="#b8862b", l1="#ffe7a3", l2="#f2c14e"),
    "3_globe_keyhole_teal_gold": dict(art=globe, bg0="#03110f", bg1="#0f4a44", bg2="#072521", glow="rgba(127,227,208,.25)", m0="#fff1c1", m1="#f2c14e", m2="#b8862b", r0="#fff1c1", r1="#b8862b", l1="#ffe7a3", l2="#f2c14e"),
    "4_book_keyhole_maroon_gold": dict(art=book, bg0="#14040a", bg1="#5c1023", bg2="#2a0610", glow="rgba(242,193,78,.25)", m0="#fff1c1", m1="#f2c14e", m2="#b8862b", r0="#fff1c1", r1="#b8862b", l1="#ffe7a3", l2="#f2c14e"),
    # the first post's palette: navy/black, blue->orange glow, amber
    "5_T_key_navy_amber": dict(art=key, bg0="#05070d", bg1="#10233f", bg2="#080c18", glow="rgba(58,160,255,.32)", m0="#ffffff", m1="#ffc46b", m2="#ff8a1f", r0="#3aa0ff", r1="#ff8a1f", l1="#ffd08a", l2="#ff8a1f"),
    "6_globe_keyhole_navy_amber": dict(art=globe.replace('#7fe3d0', '#3aa0ff').replace('#0a1f22', '#05070d'),
                                     bg0="#05070d", bg1="#10233f", bg2="#080c18", glow="rgba(58,160,255,.32)", m0="#ffffff", m1="#ffc46b", m2="#ff8a1f", r0="#3aa0ff", r1="#ff8a1f", l1="#ffd08a", l2="#ff8a1f"),
}
for name, c in concepts.items():
    with open(os.path.join(OUT, name + ".html"), "w") as f:
        f.write(PAGE.format(**c))
    print(name)
