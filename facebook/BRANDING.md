# Facebook page branding — The Truth Unlocked

Page: **The Truth Unlocked** (Community, ~18K followers). Tagline on the page: "The Truth Unlocked is your
gateway to hidden realities, untold histories, …"

Taken from screenshots of the page (profile picture, cover photo), Dec 2026. Use this for every post
graphic so posts read as one brand.

## Logo

- The page's profile picture (masked figure in a hat pointing at the viewer, "YOU"), cropped to a
  circle, white 3px ring, soft blue glow.
- Not stored in this repository (third-party image). Keep `logo.png` next to the post template when
  rendering.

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

Template: `2026-12-19-nigel-pajakowski/post_template.html`; render with `tools/render_post.js`
(Playwright, 1080×1350, scale 1).

## Captions

Urdu script. A faithful translation of the source post when one is used, ending with
"ماخذ: <outlet>، <date>". Leave out another page's promotional links and party hashtags. Verify
the story with at least one major outlet before posting.
