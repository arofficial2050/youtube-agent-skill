#!/usr/bin/env python3
"""Make thumbnails B (ADHOORA KHWAB) and C (SIRF EK GALTI) from Aqib's thumbnail A (BINA JANG KE?).

Usage:
    pip install pillow numpy opencv-python-headless
    python3 make_ottoman_thumbs.py THUMB_A.(webp|jpg|png) OUT_DIR [--font /path/to/BoldFont.otf]

The person on the right is never edited: everything outside the left "editable" polygon is copied
back from the original. Coordinates are tuned for the 1280x720 thumbnail A of the Ottoman trade
routes video (text block top-left, map in the middle, presenter on the right). For a different
image, adjust the polygon, ROUTE/crack positions and label positions.
"""
import argparse
import math
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("src")
ap.add_argument("out")
ap.add_argument("--font", default="/usr/share/fonts/opentype/inter/Inter-Black.otf",
                help="a heavy sans font (the original used a Montserrat-like face; Inter Black is close)")
args = ap.parse_args()
os.makedirs(args.out, exist_ok=True)
FONT = args.font

orig = np.array(Image.open(args.src).convert("RGB").resize((1280, 720)))
H, W = orig.shape[:2]

# ---- protect the person: polygon of the editable (left) area ----
edit = np.zeros((H, W), np.uint8)
poly = np.array([(0, 0), (985, 0), (990, 200), (985, 380), (930, 430), (880, 470), (830, 520),
                 (790, 580), (765, 650), (760, 720), (0, 720)], np.int32)
cv2.fillPoly(edit, [poly], 1)

# red "crack" at Suez in thumbnail A
crack = np.zeros((H, W), np.uint8)
cv2.circle(crack, (635, 325), 82, 1, -1)


def texture_fill(img):
    """Hide the old text: copy real map texture from 150px below (yellow box) / above (white word)."""
    out = img.copy()
    box = np.zeros((H, W), np.uint8); box[328:462, 28:610] = 1
    word = np.zeros((H, W), np.uint8); word[212:330, 24:350] = 1
    for m, shift in ((box, -150), (word, 150)):
        src = np.roll(img, shift, axis=0)
        f = cv2.GaussianBlur(m.astype(np.float32), (31, 31), 0)[..., None]
        f = np.where(m[..., None] > 0, np.maximum(f, 0.85), f)
        out = (src * f + out * (1 - f)).astype(np.uint8)
    return out


def soften(img, mask, k=41, feather=25, strength=1.0):
    """Replace the masked area with a median-blurred map (keeps tone, removes lines/glow)."""
    med = cv2.medianBlur(img, k)
    m = cv2.GaussianBlur(mask.astype(np.float32), (feather | 1, feather | 1), 0)[..., None] * strength
    return (med * m + img * (1 - m)).clip(0, 255).astype(np.uint8)


def left_shade(im):
    """Light dark gradient behind the text so it pops."""
    a = np.zeros((H, W), np.float32)
    for x in range(0, 720):
        a[:, x] = 0.30 * max(0.0, 1 - x / 720) ** 1.4
    return (im.astype(np.float32) * (1 - a[..., None])).clip(0, 255).astype(np.uint8)


def glow_line(base, pts, color, width, dash=None, glow=18):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    segs = []
    if dash:
        on, off = dash
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            L = math.hypot(x2 - x1, y2 - y1); t = 0
            while t < L:
                t2 = min(L, t + on)
                segs.append(((x1 + (x2 - x1) * t / L, y1 + (y2 - y1) * t / L),
                             (x1 + (x2 - x1) * t2 / L, y1 + (y2 - y1) * t2 / L)))
                t += on + off
    else:
        segs = list(zip(pts, pts[1:]))
    for s in segs:
        d.line(s, fill=color + (255,), width=width + 10)
    halo = layer.filter(ImageFilter.GaussianBlur(glow))
    base = Image.alpha_composite(Image.alpha_composite(base, halo), halo)
    core = Image.new("RGBA", base.size, (0, 0, 0, 0))
    dc = ImageDraw.Draw(core)
    for s in segs:
        dc.line(s, fill=color + (255,), width=width)
        dc.line(s, fill=(255, 250, 225, 255), width=max(2, width // 3))
    return Image.alpha_composite(base, core)


def dot(base, xy, color, rad=10):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    x, y = xy
    ImageDraw.Draw(layer).ellipse((x - rad * 2.2, y - rad * 2.2, x + rad * 2.2, y + rad * 2.2), fill=color + (255,))
    base = Image.alpha_composite(base, layer.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(base).ellipse((x - rad, y - rad, x + rad, y + rad), fill=(255, 250, 230, 255),
                                 outline=color + (255,), width=4)
    return base


def headline(base, white_word, box_word):
    """Same layout as thumbnail A: white word on top, black word in a yellow box below."""
    f = ImageFont.truetype(FONT, 118)
    d = ImageDraw.Draw(base)
    bx = d.textbbox((0, 0), white_word, font=f)
    x0, y0 = 42 - bx[0], 232 - bx[1]
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x0 + 4, y0 + 6), white_word, font=f, fill=(0, 0, 0, 200))
    base = Image.alpha_composite(base, sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(base)
    d.text((x0, y0), white_word, font=f, fill=(255, 255, 255, 255))
    bb = d.textbbox((0, 0), box_word, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad_x, top = 22, 340
    box = (40, top, 40 + tw + 2 * pad_x, top + 104)
    shb = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(shb).rectangle((box[0] + 6, box[1] + 8, box[2] + 6, box[3] + 8), fill=(0, 0, 0, 170))
    base = Image.alpha_composite(base, shb.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(base)
    d.rectangle(box, fill=(255, 210, 0, 255))
    d.text((box[0] + pad_x - bb[0], top + (104 - th) // 2 - bb[1]), box_word, font=f, fill=(12, 12, 12, 255))
    return base


def label(base, xy, txt, color):
    d = ImageDraw.Draw(base)
    f = ImageFont.truetype(FONT, 26)
    bb = d.textbbox(xy, txt, font=f)
    d.rectangle((bb[0] - 8, bb[1] - 5, bb[2] + 8, bb[3] + 5), fill=(15, 15, 15, 230), outline=color + (255,), width=2)
    d.text(xy, txt, font=f, fill=(255, 255, 255, 255))
    return base


def finish(img_np, name):
    soft = cv2.GaussianBlur(edit.astype(np.float32), (31, 31), 0)[..., None]
    out = (img_np * soft + orig * (1 - soft)).astype(np.uint8)  # person = original pixels
    Image.fromarray(out).save(os.path.join(args.out, f"{name}.jpg"), quality=93)
    print("wrote", os.path.join(args.out, f"{name}.jpg"))


# ===== B: ADHOORA KHWAB — crack removed; Suez becomes an unfinished, dotted canal =====
B = left_shade(soften(texture_fill(orig), crack, 51, 41))
pil = Image.fromarray(B).convert("RGBA")
ring = Image.new("RGBA", pil.size, (0, 0, 0, 0))
ImageDraw.Draw(ring).ellipse((632 - 66, 326 - 66, 632 + 66, 326 + 66), outline=(255, 200, 60, 255), width=6)
pil = Image.alpha_composite(Image.alpha_composite(pil, ring.filter(ImageFilter.GaussianBlur(3))), ring)
pil = glow_line(pil, [(612, 276), (618, 300)], (255, 185, 40), 12)
pil = glow_line(pil, [(618, 300), (628, 334), (638, 372)], (255, 185, 40), 12, dash=(12, 11))
pil = label(pil, (600, 405), "SUEZ", (255, 200, 60))
pil = headline(pil, "ADHOORA", "KHWAB")
finish(np.array(pil.convert("RGB")), "Ottoman_B_ADHOORA_KHWAB")

# ===== C: SIRF EK GALTI — original route + crack kept; one red line from the crescent to Gwadar =====
C = left_shade(texture_fill(orig))
pil = Image.fromarray(C).convert("RGBA")
pil = glow_line(pil, [(770, 268), (800, 330), (828, 385), (846, 418)], (235, 30, 30), 14)
pil = dot(pil, (770, 268), (235, 30, 30), 9)
pil = dot(pil, (846, 418), (235, 30, 30), 10)
pil = label(pil, (688, 372), "GWADAR", (235, 30, 30))
pil = headline(pil, "SIRF", "EK GALTI")
finish(np.array(pil.convert("RGB")), "Ottoman_C_SIRF_EK_GALTI")
