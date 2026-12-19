# Facebook page branding — The Truth Unlocked

Page: **The Truth Unlocked** (Community, ~18K followers). Tagline on the page: "The Truth Unlocked is your
gateway to hidden realities, untold histories, …"

Taken from screenshots of the page (profile picture, cover photo), Dec 2026. Use this for every post
graphic so posts read as one brand.

## Logo (final, Dec 2026): the "T key"

- A key whose bow is a **"T"** (Truth) with a glowing ring at the neck — the key that *unlocks*.
  Amber metal (white → `#ffc46b` → `#ff8a1f`) on the near-black navy disc, thin blue→orange ring.
- Our own design: `brand/profile_picture.html` → `brand/exports/profile_picture_1080.png`
  (1080×1080, safe for Facebook's circle crop; checked at 120 and 48 px).
- Chosen over the open padlock and three other concepts (`brand/logo_concepts.py`). Use it as the
  logo on every post graphic.

## Cover photo

- `brand/cover_photo.html` → `brand/exports/cover_photo_1640x624.jpg` (Facebook's recommended size).
- Title "THE TRUTH / UNLOCKED" and the Urdu tagline **چھپی تاریخ، اَن کہا سچ** sit in the top
  centre, because on phones the sides are cut off and the profile picture covers the lower middle.
- YouTube label bottom-right ("FULL VIDEOS ON YOUTUBE · Aqib Ramzan Official"), right of where the
  profile picture sits on phones.
- Render: `node tools/render_html.js facebook/brand/cover_photo.html out.jpg 1640 624`.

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

Template: `2026-12-19-nigel-pajakowski/post_template.html` (swap its `logo.png` for `brand/exports/profile_picture_1080.png`); render with `tools/render_post.js`
(Playwright, 1080×1350, scale 1).

## Captions

Urdu script. A faithful translation of the source post when one is used, ending with
"ماخذ: <outlet>، <date>". Leave out another page's promotional links and party hashtags. Verify
the story with at least one major outlet before posting.
