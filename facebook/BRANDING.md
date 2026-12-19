# Facebook page branding — The Truth Unlocked

Page: **The Truth Unlocked** (Community, ~18K followers). Tagline on the page: "The Truth Unlocked is your
gateway to hidden realities, untold histories, …"

Taken from screenshots of the page (profile picture, cover photo), Dec 2026. Use this for every post
graphic so posts read as one brand.

## Logo (final, Dec 2026): flat badge — open padlock, T keyhole, split ring

- **Flat, designer-style** (no glows, blurs or soft gradients): white `#f5f7fa` open padlock on navy
  `#0b1426`; the keyhole is cut out (shows the navy) with an **amber `#ff8a1f` T** inside; a thin
  ring split **blue `#3aa0ff` (left) / amber (right)**, echoing the cover's blue→orange line.
- Consistent geometry: shackle stroke ≈ body corner radius; the lock fills ~55–60% of the circle so it
  reads at 48 px.
- Source: `brand/logo_flat.py` (version `P3_badge_ring`) → `brand/profile_picture.html` →
  `brand/exports/profile_picture_1080.png`.
- Earlier glowing versions (`brand/padlock.py`) are kept for reference only. Applied everywhere:
  the cover's "O" is now a flat white keyhole with the amber T, and the post template's footer uses
  this logo with no extra border or glow.

## Cover photo

- **Final: v2** — `brand/cover_photo_v2.html` → `brand/exports/cover_photo_v2_1640x624.jpg`
  (Facebook's recommended size). The "O" in UNLOCKED is the logo's T-keyhole; soft light rays fall
  from the title; history years sit on the route nodes:
  top line **1453 → 1857 → 1947 → 1971** (1947 and 1971 just right of the profile picture on phones),
  bottom line roots to future **2500 BC → 2030** (2030 with a dashed ring). All six are checked to stay
  visible on phones. v1
  (`brand/cover_photo.html`) is kept for reference.
- Title "THE TRUTH / UNLOCKED" and the Urdu tagline **چھپی تاریخ، اَن کہا سچ** sit in the top
  centre, because on phones the sides are cut off and the profile picture covers the lower middle.
- YouTube label bottom-right ("FULL VIDEOS ON YOUTUBE · Aqib Ramzan Official"), right of where the
  profile picture sits on phones.
- Render: `node tools/render_html.js facebook/brand/cover_photo.html out.jpg 1640 624`.
- **Phone safe area (measured from the live page, Dec 2026)** in 1640×624 cover pixels: only
  **x 350–1287, y 0–560** is visible; Facebook's icons sit at **y 50–103** (x 387–440 left,
  x 985–1228 right); the profile picture covers a circle centred **(819, 493), r ≈ 222**. Title,
  tagline, years and the YouTube label are placed inside this area.
- High quality export: `node tools/render_html.js facebook/brand/cover_photo_v2.html out.png 1640 624 2` (3280×1248 PNG).

## Wordmark

- "THE TRUTH" small, wide letter-spacing, white, on top.
- "UNLOCKED" larger, white, inside a white-outlined box — echoes the cover's "THE TRUTH UNLOCKED" lock-up.
- Font: a heavy sans (Inter Black used here; the cover uses a similar bold sans).
- Placement: bottom centre, logo circle on the left of the wordmark.

## Colours (from the cover)

| Use | Colour |
|---|---|
| Background | near-black navy gradient `#05070d` → `#080c18` → `#10233f` (lighter at the bottom) |
| Glow line under photos | blue `#3aa0ff` → orange `#ff8a1f` |
| Headline quote / highlight | amber-orange `#ffa726` |
| Body headline | white |
| Small labels (source credit) | white at 85% |

## Layout (1080×1350 portrait)

1. Photos across the top ~840px (one or two side by side), fading into the background.
2. Blue→orange glow line.
3. Urdu headline in Noto Nastaliq Urdu Bold: the key quote in amber on the first line, the news in
   white below. Western digits for numbers (24, not ۲۴).
4. "Source: <outlet>" small, bottom-right of the photo area.
5. Logo + wordmark at the bottom.

Template: `2026-12-19-nigel-pajakowski/post_template.html` (put `brand/exports/profile_picture_1080.png` next to it as `logo.png`); render with `tools/render_post.js`
(Playwright, 1080×1350, scale 1).

## Captions

Urdu script. A faithful translation of the source post when one is used, ending with
"ماخذ: <outlet>، <date>". Leave out another page's promotional links and party hashtags. Verify
the story with at least one major outlet before posting.

## Reception sign (office) — chosen: matte black with warm halo

- Mockups: `brand/reception_mockups.py` (A steel on concrete, B brass on walnut, **C matte black on
  plaster — chosen**).
- Build: lock body, shackle and the letters in **matte black**, mounted **20–30 mm off the wall**;
  warm white LED (~3000K) behind them for a halo on the wall; the keyhole in **amber acrylic** lit by
  an orange LED, with the T as a brighter warm-white insert.
- Fabrication file: `brand/fabrication_svg.py` → `reception_sign_matte_black.svg` (1 unit = 1 mm,
  ~900 × 1000 mm, text converted to outlines, layers: lock_body, lock_shackle, keyhole_light,
  keyhole_T, wordmark). Scale uniformly to the wall.

