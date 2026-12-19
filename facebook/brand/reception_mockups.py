#!/usr/bin/env python3
"""Reception-wall mockups of the logo (padlock with the T keyhole) in three materials.

Usage: python3 reception_mockups.py OUT_DIR   then render each with
       node tools/render_html.js OUT_DIR/<name>.html OUT.jpg 1600 1000
Illustrations made with SVG gradients and noise filters, not photographs.
"""
import os
import sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

PAGE = """<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Brand; src: url("file:///usr/share/fonts/opentype/inter/Inter-Black.otf"); }}
*{{margin:0;padding:0}} html,body{{width:1600px;height:1000px;overflow:hidden;background:{wall_base}}}
svg{{position:absolute;inset:0}}
</style></head><body>
<svg viewBox="0 0 1600 1000" xmlns="http://www.w3.org/2000/svg">
<defs>
  <filter id="wall" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="{wall_freq}" numOctaves="4" seed="7" result="n"/>
    <feColorMatrix in="n" type="matrix" values="{wall_matrix}" result="c"/>
    <feComposite in="c" in2="SourceGraphic" operator="in"/>
  </filter>
  <linearGradient id="mat" x1="0" y1="0" x2="1" y2="1">{mat_stops}</linearGradient>
  <filter id="grain" x="-5%" y="-5%" width="110%" height="110%">
    <feTurbulence type="fractalNoise" baseFrequency="{grain_freq}" numOctaves="2" seed="3" result="n"/>
    <feColorMatrix in="n" type="saturate" values="0" result="g"/>
    <feComposite in="g" in2="SourceGraphic" operator="in" result="gin"/>
    <feBlend in="SourceGraphic" in2="gin" mode="{grain_mode}" result="blend"/>
    <feComposite in="blend" in2="SourceAlpha" operator="in"/>
  </filter>
  <filter id="bevel" x="-10%" y="-10%" width="120%" height="120%">
    <feGaussianBlur in="SourceAlpha" stdDeviation="5" result="blur"/>
    <feSpecularLighting in="blur" surfaceScale="5" specularConstant="{spec}" specularExponent="24"
                        lighting-color="#ffffff" result="spec"><fePointLight x="300" y="-600" z="900"/></feSpecularLighting>
    <feComposite in="spec" in2="SourceAlpha" operator="in" result="specIn"/>
    <feComposite in="SourceGraphic" in2="specIn" operator="arithmetic" k1="0" k2="1" k3="1" k4="0"/>
  </filter>
  <filter id="standoff" x="-20%" y="-20%" width="140%" height="140%">
    <feDropShadow dx="10" dy="22" stdDeviation="14" flood-color="#000" flood-opacity="{shadow}"/>
  </filter>
  <filter id="halo" x="-40%" y="-40%" width="180%" height="180%">
    <feGaussianBlur stdDeviation="26"/>
  </filter>
  <filter id="glow" x="-60%" y="-60%" width="220%" height="220%">
    <feGaussianBlur stdDeviation="16" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <radialGradient id="spot" cx="50%" cy="0%" r="75%">
    <stop offset="0" stop-color="#fff6e6" stop-opacity="{spot}"/><stop offset="1" stop-color="#fff6e6" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="amberwash" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#ff9a3c" stop-opacity=".55"/><stop offset="1" stop-color="#ff9a3c" stop-opacity="0"/>
  </radialGradient>

  <g id="lockshape">
    <path d="M 420 480 L 420 300 A 120 120 0 0 1 660 300 L 660 355" fill="none" stroke-width="56" stroke-linecap="round"/>
    <rect x="330" y="440" width="420" height="340" rx="56" stroke="none"/>
  </g>
  <g id="keyhole">
    <circle cx="540" cy="575" r="64"/><polygon points="503,600 577,600 600,724 480,724"/>
  </g>
  <mask id="cut">
    <rect x="0" y="0" width="1080" height="1080" fill="#fff"/>
    <use href="#keyhole" fill="#000"/>
  </mask>
</defs>

<!-- wall -->
<rect width="1600" height="1000" fill="{wall_base}"/>
<rect width="1600" height="1000" fill="#fff" filter="url(#wall)" opacity="{wall_opacity}"/>
{wall_extra}
<rect width="1600" height="1000" fill="url(#spot)"/>

<!-- sign: lock, centred, scaled -->
<g transform="translate(800,410) scale(.62) translate(-540,-540)">
  {behind_light}
  <!-- amber light on the wall behind the keyhole -->
  <ellipse cx="540" cy="660" rx="260" ry="200" fill="url(#amberwash)" opacity="{amber_wash}"/>
  <g filter="url(#standoff)">
    <g mask="url(#cut)" filter="url(#bevel)">
      <use href="#lockshape" fill="url(#mat)" stroke="url(#mat)"/>
    </g>
  </g>
  <!-- the keyhole: light coming through, the T formed by the brighter core -->
  <g filter="url(#glow)">
    <use href="#keyhole" fill="#ff8a1f"/>
    <path d="M 490 544 L 590 544 Q 595 544 593 550 L 581 576 L 499 576 L 487 550 Q 485 544 490 544 Z" fill="#fff0d9"/>
    <path d="M 525 576 L 555 576 L 572 702 Q 573 708 567 708 L 513 708 Q 507 708 508 702 Z" fill="#fff0d9"/>
  </g>
</g>

<!-- wordmark in the same material -->
<g filter="url(#standoff)">
  <g filter="url(#bevel)">
    <text x="800" y="712" text-anchor="middle" font-family="Brand" font-size="44" letter-spacing="22" fill="url(#mat)">THE TRUTH</text>
    <text x="800" y="800" text-anchor="middle" font-family="Brand" font-size="92" letter-spacing="8" fill="url(#mat)">UNLOCKED</text>
  </g>
</g>
{floor}
</svg></body></html>"""

STEEL = ('<stop offset="0" stop-color="#f4f6f8"/><stop offset=".35" stop-color="#aeb6bf"/>'
         '<stop offset=".55" stop-color="#e3e7eb"/><stop offset=".8" stop-color="#8e979f"/><stop offset="1" stop-color="#cfd5da"/>')
BRASS = ('<stop offset="0" stop-color="#fff0b8"/><stop offset=".35" stop-color="#c9952f"/>'
         '<stop offset=".55" stop-color="#f3cf6e"/><stop offset=".8" stop-color="#9a6b1c"/><stop offset="1" stop-color="#e2b04f"/>')
BLACK = ('<stop offset="0" stop-color="#3a3d42"/><stop offset=".5" stop-color="#16181b"/><stop offset="1" stop-color="#2a2d31"/>')

WOOD_SLATS = "".join(
    f'<rect x="{x}" y="0" width="58" height="1000" fill="#000" opacity="{0.10 + 0.08 * ((x // 64) % 3)}"/>'
    f'<rect x="{x + 58}" y="0" width="6" height="1000" fill="#000" opacity=".55"/>'
    for x in range(0, 1600, 64))

variants = {
    "A_steel_on_concrete": dict(
        wall_base="#3b3d40", wall_freq="0.9", wall_opacity=".55",
        wall_matrix="0 0 0 0 .32  0 0 0 0 .33  0 0 0 0 .35  0 0 0 1.6 -0.4", wall_extra="",
        mat_stops=STEEL, grain_freq="0.004 0.9", grain_mode="overlay", spec="1.1", shadow=".75",
        spot=".28", amber_wash=".9", behind_light="", floor=""),
    "B_brass_on_walnut": dict(
        wall_base="#4a2c18", wall_freq="0.004 0.35", wall_opacity=".6",
        wall_matrix="0 0 0 0 .45  0 0 0 0 .26  0 0 0 0 .13  0 0 0 1.4 -0.2", wall_extra=WOOD_SLATS,
        mat_stops=BRASS, grain_freq="0.004 0.9", grain_mode="overlay", spec="1.0", shadow=".8",
        spot=".30", amber_wash=".8", behind_light="", floor=""),
    "C_matte_black_halo_on_plaster": dict(
        wall_base="#cfcac2", wall_freq="0.6", wall_opacity=".25",
        wall_matrix="0 0 0 0 .85  0 0 0 0 .83  0 0 0 0 .80  0 0 0 1 -0.2", wall_extra="",
        mat_stops=BLACK, grain_freq="0.8", grain_mode="multiply", spec=".35", shadow=".25",
        spot=".15", amber_wash=".55",
        behind_light='<g filter="url(#halo)" opacity="1"><use href="#lockshape" fill="#ffe2b8" stroke="#ffe2b8" transform="translate(540,600) scale(1.08) translate(-540,-600)"/></g>',
        floor=""),
}

for name, v in variants.items():
    with open(os.path.join(OUT, name + ".html"), "w") as f:
        f.write(PAGE.format(**v))
    print(name)
