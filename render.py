#!/usr/bin/env python3
"""THE DECEMBER DISPATCH - news-image-20261204.

Renders the 4 December 2026 world-news front page as a 1024x1024 PNG.
Flat code-drawn illustration only, no photos, no network. Deterministic:
fixed seed, fixed fonts, fixed layout; the same input always yields the
same bytes.

Run:  python3 render.py [out-path]   (default: entry.png next to this file)
"""
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
SEED = 20261204

# ---------------------------------------------------------------- palette
PAPER = (247, 240, 225)
PANEL = (238, 228, 204)
PANEL2 = (233, 221, 192)
INK = (24, 33, 54)
NAVY = (27, 43, 77)
NAVY_SOFT = (52, 68, 104)
RED = (178, 34, 34)
RED_DARK = (140, 25, 25)
GOLD = (194, 148, 52)
TEAL = (42, 110, 110)
GREEN = (46, 110, 62)
GREY = (110, 105, 92)
GREY_DARK = (88, 82, 70)
LINE = (180, 168, 140)
LINE_DARK = (150, 136, 108)
CREAM = (252, 247, 235)
ICON_BG = (232, 222, 190)

BADGE_FILL = {
    "OFFICIAL": NAVY,
    "CONFIRMED": TEAL,
    "REPORTED": GOLD,
    "CLAIM": (120, 116, 104),
}
BADGE_TEXT = {
    "OFFICIAL": CREAM,
    "CONFIRMED": CREAM,
    "REPORTED": (30, 28, 20),
    "CLAIM": CREAM,
}

# ---------------------------------------------------------------- fonts
FD = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)

# ---------------------------------------------------------------- helpers


def text_w(draw, s, fnt):
    return draw.textlength(s, font=fnt)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap to a pixel width; returns a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def paste_italic(img, xy, text, fnt, fill):
    """Draw sheared italic text onto img at xy; returns width used."""
    x, y = xy
    tmp_d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    w = int(tmp_d.textlength(text, font=fnt)) + 10
    asc, desc = fnt.getmetrics()
    th = asc + desc
    tmp = Image.new("RGBA", (w + 40, th + 10), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.text((6, 2), text, font=fnt, fill=fill + (255,))
    shear = 0.22
    tmp = tmp.transform(
        (tmp.width, tmp.height), Image.AFFINE,
        (1, shear, -shear * th, 0, 1, 0), resample=Image.BILINEAR,
    )
    img.paste(tmp, (x, y), tmp)
    return w


def badge(d, x, y, label):
    """Status badge; returns width used."""
    fnt = SANS_B(8)
    w = int(d.textlength(label, font=fnt)) + 10
    h = 12
    d.rounded_rectangle([x, y, x + w, y + h], radius=2, fill=BADGE_FILL[label])
    d.text((x + 5, y + 2), label, font=fnt, fill=BADGE_TEXT[label])
    return w


def rule(d, x0, y, x1, color=LINE_DARK, width=1):
    d.line([(x0, y), (x1, y)], fill=color, width=width)


def double_rule(d, x0, y, x1):
    rule(d, x0, y, x1, LINE_DARK, 2)
    rule(d, x0, y + 4, x1, LINE_DARK, 1)


def section_head(d, x, y, text, w=968):
    fnt = SANS_B(12)
    d.text((x, y), text, font=fnt, fill=RED)
    rule(d, x + int(d.textlength(text, font=fnt)) + 10, y + 7, x + w, LINE_DARK, 1)
    return y + 20


def grain(img, alpha=0.05, amount=14):
    """Seeded paper grain: a tiled grey-noise layer blended lightly."""
    rng = random.Random(SEED)
    tile = 128
    noise = Image.new("RGB", (tile, tile))
    px = noise.load()
    for yy in range(tile):
        for xx in range(tile):
            v = 128 + rng.randint(-amount, amount)
            px[xx, yy] = (v, v, v)
    big = Image.new("RGB", (W, H))
    for yy in range(0, H, tile):
        for xx in range(0, W, tile):
            big.paste(noise, (xx, yy))
    return Image.blend(img, big, alpha)


# ---------------------------------------------------------------- icons
# Each icon draws into a 40x40 box at (x, y): tinted square + flat art.


def icon_bg(d, x, y, s=40):
    d.rounded_rectangle([x, y, x + s, y + s], radius=4, fill=ICON_BG,
                        outline=LINE_DARK, width=1)


def ic_kyiv(d, x, y):
    icon_bg(d, x, y)
    # mourning candle: flame, body, saucer
    d.polygon([(x + 20, y + 5), (x + 25, y + 13), (x + 20, y + 16),
               (x + 15, y + 13)], fill=GOLD)
    d.polygon([(x + 20, y + 9), (x + 23, y + 14), (x + 20, y + 15),
               (x + 17, y + 14)], fill=RED)
    d.rectangle([x + 16, y + 16, x + 24, y + 33], fill=CREAM,
                outline=NAVY, width=1)
    d.line([(x + 17, y + 22), (x + 23, y + 22)], fill=NAVY, width=1)
    d.line([(x + 17, y + 27), (x + 23, y + 27)], fill=NAVY, width=1)
    d.rectangle([x + 12, y + 33, x + 28, y + 36], fill=NAVY)


def ic_chess(d, x, y):
    icon_bg(d, x, y)
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                d.rectangle([x + 2 + c * 9, y + 2 + r * 9,
                             x + 11 + c * 9, y + 11 + r * 9], fill=NAVY)
            else:
                d.rectangle([x + 2 + c * 9, y + 2 + r * 9,
                             x + 11 + c * 9, y + 11 + r * 9], fill=CREAM)
    d.ellipse([x + 4, y + 4, x + 10, y + 10], fill=CREAM, outline=NAVY)
    d.ellipse([x + 29, y + 29, x + 35, y + 35], fill=NAVY, outline=CREAM)


def ic_kim(d, x, y):
    icon_bg(d, x, y)
    d.ellipse([x + 26, y + 4, x + 31, y + 9], fill=GREY)
    d.ellipse([x + 30, y + 8, x + 35, y + 13], fill=GREY)
    d.rectangle([x + 3, y + 14, x + 37, y + 29], fill=NAVY)
    d.rectangle([x + 3, y + 14, x + 37, y + 17], fill=RED)
    for wx in (7, 16, 25):
        d.rectangle([x + wx, y + 19, x + wx + 6, y + 25], fill=CREAM)
    d.ellipse([x + 8, y + 29, x + 13, y + 34], fill=INK)
    d.ellipse([x + 27, y + 29, x + 32, y + 34], fill=INK)
    d.line([(x + 2, y + 36), (x + 38, y + 36)], fill=GREY_DARK, width=2)


def ic_jet(d, x, y):
    icon_bg(d, x, y)
    # fighter jet seen from above: nose, delta wings, tail
    d.polygon([(x + 20, y + 4), (x + 24, y + 16), (x + 20, y + 30),
               (x + 16, y + 16)], fill=NAVY)
    d.polygon([(x + 16, y + 16), (x + 4, y + 28), (x + 16, y + 24)],
              fill=NAVY_SOFT)
    d.polygon([(x + 24, y + 16), (x + 36, y + 28), (x + 24, y + 24)],
              fill=NAVY_SOFT)
    d.polygon([(x + 17, y + 30), (x + 20, y + 36), (x + 23, y + 30)],
              fill=RED)
    d.ellipse([x + 18, y + 10, x + 22, y + 14], fill=CREAM)


def ic_corum(d, x, y):
    icon_bg(d, x, y)
    d.rectangle([x + 3, y + 11, x + 37, y + 29], fill=CREAM,
                outline=NAVY, width=1)
    d.line([(x + 4, y + 20), (x + 9, y + 20), (x + 12, y + 14),
            (x + 15, y + 26), (x + 18, y + 16), (x + 21, y + 23),
            (x + 24, y + 13), (x + 27, y + 24), (x + 30, y + 20),
            (x + 36, y + 20)], fill=RED, width=2)
    d.line([(x + 6, y + 4), (x + 10, y + 10)], fill=NAVY, width=1)
    d.line([(x + 33, y + 5), (x + 30, y + 10)], fill=NAVY, width=1)


def ic_f1(d, x, y):
    icon_bg(d, x, y)
    # open-wheel race car, side profile
    d.rectangle([x + 28, y + 12, x + 36, y + 15], fill=NAVY)
    d.rectangle([x + 30, y + 15, x + 32, y + 20], fill=NAVY)
    d.polygon([(x + 8, y + 22), (x + 12, y + 16), (x + 22, y + 16),
               (x + 30, y + 20), (x + 34, y + 22)], fill=RED)
    d.rectangle([x + 4, y + 20, x + 36, y + 26], fill=NAVY)
    d.ellipse([x + 8, y + 24, x + 16, y + 32], fill=INK)
    d.ellipse([x + 24, y + 24, x + 32, y + 32], fill=INK)
    d.ellipse([x + 11, y + 27, x + 13, y + 29], fill=GREY)
    d.ellipse([x + 27, y + 27, x + 29, y + 29], fill=GREY)


def ic_jobs(d, x, y):
    icon_bg(d, x, y)
    d.rectangle([x + 6, y + 26, x + 12, y + 35], fill=NAVY)
    d.rectangle([x + 16, y + 20, x + 22, y + 35], fill=TEAL)
    d.rectangle([x + 26, y + 13, x + 32, y + 35], fill=GOLD)
    d.line([(x + 5, y + 12), (x + 14, y + 15), (x + 22, y + 9),
            (x + 34, y + 5)], fill=RED, width=2)
    d.polygon([(x + 34, y + 5), (x + 28, y + 4), (x + 30, y + 10)],
              fill=RED)


def ic_football(d, x, y):
    icon_bg(d, x, y)
    # american football with laces
    d.ellipse([x + 5, y + 13, x + 35, y + 27], fill=(120, 72, 32))
    d.line([(x + 17, y + 20), (x + 23, y + 20)], fill=CREAM, width=2)
    for lx in (18, 20, 22):
        d.line([(x + lx, y + 17), (x + lx, y + 23)], fill=CREAM, width=1)


def ic_hasan(d, x, y):
    icon_bg(d, x, y)
    d.polygon([(x + 5, y + 12), (x + 35, y + 12), (x + 20, y + 5)],
              fill=NAVY)
    for cx in (9, 18, 27):
        d.rectangle([x + cx, y + 14, x + cx + 3, y + 31], fill=CREAM,
                    outline=NAVY, width=1)
    d.rectangle([x + 5, y + 31, x + 35, y + 35], fill=NAVY)
    d.rectangle([x + 3, y + 35, x + 37, y + 38], fill=NAVY_SOFT)


def ic_eisenkot(d, x, y):
    icon_bg(d, x, y)
    d.rectangle([x + 6, y + 14, x + 30, y + 36], fill=CREAM,
                outline=NAVY, width=1)
    d.polygon([(x + 4, y + 14), (x + 32, y + 14), (x + 18, y + 7)],
              fill=NAVY)
    for wy in (18, 24, 30):
        d.rectangle([x + 10, y + wy, x + 14, y + wy + 3], fill=NAVY)
        d.rectangle([x + 22, y + wy, x + 26, y + wy + 3], fill=NAVY)
    d.line([(x + 33, y + 4), (x + 33, y + 14)], fill=NAVY, width=1)
    d.rectangle([x + 33, y + 4, x + 39, y + 9], fill=CREAM,
                outline=(30, 90, 180), width=1)
    d.line([(x + 33, y + 6), (x + 39, y + 6)], fill=(30, 90, 180), width=1)
    d.line([(x + 33, y + 8), (x + 39, y + 8)], fill=(30, 90, 180), width=1)


def ic_nato(d, x, y):
    icon_bg(d, x, y)
    # four-point compass star on a navy disc
    d.ellipse([x + 6, y + 6, x + 34, y + 34], fill=NAVY)
    d.polygon([(x + 20, y + 8), (x + 23, y + 17), (x + 20, y + 20),
               (x + 17, y + 17)], fill=CREAM)
    d.polygon([(x + 20, y + 32), (x + 23, y + 23), (x + 20, y + 20),
               (x + 17, y + 23)], fill=CREAM)
    d.polygon([(x + 8, y + 20), (x + 17, y + 17), (x + 20, y + 20),
               (x + 17, y + 23)], fill=CREAM)
    d.polygon([(x + 32, y + 20), (x + 23, y + 17), (x + 20, y + 20),
               (x + 23, y + 23)], fill=CREAM)


def ic_jbc(d, x, y):
    icon_bg(d, x, y)
    # two flags planted on a dashed boundary line
    for i in range(5):
        d.line([(x + 4 + i * 7, y + 28), (x + 8 + i * 7, y + 28)],
               fill=NAVY, width=2)
    d.line([(x + 12, y + 8), (x + 12, y + 28)], fill=NAVY, width=2)
    d.polygon([(x + 12, y + 8), (x + 22, y + 11), (x + 12, y + 14)],
              fill=RED)
    d.line([(x + 28, y + 8), (x + 28, y + 28)], fill=NAVY, width=2)
    d.polygon([(x + 28, y + 8), (x + 38, y + 11), (x + 28, y + 14)],
              fill=TEAL)


def ic_shopping(d, x, y):
    icon_bg(d, x, y)
    # shopping bag
    d.arc([x + 13, y + 6, x + 27, y + 20], 180, 360, fill=NAVY, width=2)
    d.polygon([(x + 10, y + 14), (x + 30, y + 14), (x + 33, y + 35),
               (x + 7, y + 35)], fill=RED)
    d.line([(x + 14, y + 20), (x + 26, y + 20)], fill=CREAM, width=2)
    d.line([(x + 15, y + 25), (x + 25, y + 25)], fill=CREAM, width=2)


def ic_soccer(d, x, y):
    icon_bg(d, x, y)
    # football: white ball, dark pentagon, seam patches
    d.ellipse([x + 6, y + 6, x + 34, y + 34], fill=CREAM, outline=NAVY,
              width=1)
    d.polygon([(x + 20, y + 14), (x + 26, y + 18), (x + 24, y + 25),
               (x + 16, y + 25), (x + 14, y + 18)], fill=INK)
    for px, py in ((20, 8), (12, 14), (28, 14), (12, 28), (28, 28)):
        d.polygon([(x + px, y + py - 3), (x + px + 3, y + py),
                   (x + px, y + py + 3), (x + px - 3, y + py)], fill=INK)
    d.line([(x + 20, y + 14), (x + 20, y + 8)], fill=INK, width=1)
    d.line([(x + 14, y + 18), (x + 12, y + 14)], fill=INK, width=1)
    d.line([(x + 26, y + 18), (x + 28, y + 14)], fill=INK, width=1)


def ic_gavel(d, x, y):
    icon_bg(d, x, y)
    # judge's gavel: head, handle, sound block
    d.polygon([(x + 8, y + 8), (x + 24, y + 8), (x + 26, y + 14),
               (x + 10, y + 14)], fill=NAVY)
    d.polygon([(x + 10, y + 16), (x + 26, y + 16), (x + 24, y + 22),
               (x + 8, y + 22)], fill=NAVY_SOFT)
    d.line([(x + 18, y + 22), (x + 30, y + 34)], fill=(120, 72, 32),
           width=3)
    d.rectangle([x + 8, y + 32, x + 24, y + 36], fill=GOLD)


def ic_scales(d, x, y):
    icon_bg(d, x, y)
    # scales of justice: post, beam, two pans
    d.line([(x + 20, y + 6), (x + 20, y + 32)], fill=NAVY, width=2)
    d.line([(x + 8, y + 10), (x + 32, y + 10)], fill=NAVY, width=2)
    d.ellipse([x + 18, y + 4, x + 22, y + 8], fill=GOLD)
    d.line([(x + 8, y + 10), (x + 5, y + 20)], fill=NAVY, width=1)
    d.line([(x + 8, y + 10), (x + 11, y + 20)], fill=NAVY, width=1)
    d.polygon([(x + 3, y + 20), (x + 13, y + 20), (x + 8, y + 26)],
              fill=GOLD)
    d.line([(x + 32, y + 10), (x + 29, y + 20)], fill=NAVY, width=1)
    d.line([(x + 32, y + 10), (x + 35, y + 20)], fill=NAVY, width=1)
    d.polygon([(x + 27, y + 20), (x + 37, y + 20), (x + 32, y + 26)],
              fill=GOLD)
    d.rectangle([x + 14, y + 32, x + 26, y + 35], fill=NAVY)


def ic_art(d, x, y):
    icon_bg(d, x, y)
    # painter's palette with a brush
    d.ellipse([x + 6, y + 8, x + 34, y + 32], fill=CREAM, outline=NAVY,
              width=1)
    d.ellipse([x + 11, y + 13, x + 15, y + 17], fill=RED)
    d.ellipse([x + 20, y + 12, x + 24, y + 16], fill=GOLD)
    d.ellipse([x + 25, y + 19, x + 29, y + 23], fill=TEAL)
    d.ellipse([x + 12, y + 22, x + 16, y + 26], fill=NAVY)
    d.line([(x + 28, y + 28), (x + 36, y + 36)], fill=(120, 72, 32),
           width=2)
    d.polygon([(x + 34, y + 34), (x + 38, y + 36), (x + 36, y + 38)],
              fill=RED)

# ---------------------------------------------------------------- hero chart


def hero_chart(d, x, y, w, h):
    """TSMC Arizona pledge bar chart inside a panel."""
    d.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=PANEL,
                        outline=LINE_DARK, width=1)
    tf = SANS_B(11)
    d.text((x + 12, y + 8), "TSMC'S ARIZONA PLEDGE, $ BILLION", font=tf,
           fill=NAVY)
    cf = SANS_B(11)
    d.text((x + 12, y + 24), "21,000 JOBS PROMISED  ·  5TH PHASE",
           font=cf, fill=RED)
    vals = [("2020", 12), ("2024", 65), ("MAR 2025", 165), ("JUL 2026", 265)]
    base = y + h - 30
    top = y + 48
    maxv = 265.0
    bw = 52
    gap = (w - 24 - 4 * bw) // 3
    for i, (yr, v) in enumerate(vals):
        bx = x + 12 + i * (bw + gap)
        bh = int((base - top) * v / maxv)
        col = NAVY if i < 3 else RED
        d.rectangle([bx, base - bh, bx + bw, base], fill=col)
        vf = SANS_B(12)
        vt = "$%dbn" % v
        d.text((bx + bw // 2 - d.textlength(vt, font=vf) // 2,
                base - bh - 16), vt, font=vf, fill=INK)
        yf = SANS(9)
        d.text((bx + bw // 2 - d.textlength(yr, font=yf) // 2, base + 5),
               yr, font=yf, fill=GREY_DARK)
    d.line([(x + 12, base), (x + w - 12, base)], fill=LINE_DARK, width=1)

# ---------------------------------------------------------------- world map

NA = [(-168, 66), (-152, 70), (-140, 70), (-128, 71), (-115, 69),
      (-102, 68), (-92, 67), (-85, 66), (-82, 70), (-76, 71), (-68, 62),
      (-60, 56), (-55, 52), (-59, 47), (-65, 44), (-70, 42), (-74, 39),
      (-76, 35), (-80, 32), (-81, 26), (-85, 29), (-89, 29), (-90, 21),
      (-87, 15), (-92, 15), (-96, 16), (-97, 21), (-102, 23), (-106, 26),
      (-110, 29), (-114, 31), (-117, 33), (-122, 37), (-124, 43),
      (-124, 48), (-128, 52), (-135, 58), (-145, 60), (-152, 58),
      (-158, 58), (-165, 60), (-168, 66)]
SA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
      (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-71, -50),
      (-68, -55), (-66, -55), (-68, -50), (-65, -44), (-62, -39),
      (-58, -35), (-52, -32), (-48, -28), (-42, -23), (-39, -17),
      (-35, -9), (-35, -6), (-40, -3), (-44, -1), (-50, 0), (-55, 5),
      (-60, 8), (-68, 11), (-75, 10), (-79, 9)]
EU = [(-10, 36), (-9, 43), (-2, 48), (-1, 50), (3, 51), (7, 54), (8, 57),
      (10, 59), (6, 62), (12, 66), (18, 69), (24, 71), (30, 70), (35, 68),
      (42, 68), (48, 68), (50, 65), (46, 60), (42, 56), (38, 52),
      (34, 50), (30, 46), (28, 44), (24, 40), (22, 38), (20, 40),
      (16, 42), (12, 44), (8, 44), (4, 43), (0, 40), (-2, 37), (-6, 36),
      (-10, 36)]
AF = [(-17, 15), (-16, 21), (-11, 28), (-6, 34), (0, 36), (9, 37),
      (11, 34), (19, 32), (25, 32), (30, 31), (32, 31), (35, 28),
      (38, 22), (40, 16), (43, 12), (48, 11), (51, 10), (46, 5), (42, 0),
      (40, -6), (38, -11), (36, -18), (33, -26), (28, -33), (22, -35),
      (18, -32), (15, -27), (13, -20), (12, -14), (13, -9), (9, -1),
      (9, 4), (4, 6), (-3, 5), (-8, 5), (-13, 8), (-17, 12), (-17, 15)]
AS = [(30, 70), (38, 68), (46, 68), (54, 69), (62, 70), (70, 72),
      (78, 73), (86, 74), (94, 75), (102, 76), (110, 76), (118, 73),
      (126, 72), (134, 71), (142, 72), (150, 70), (158, 66), (162, 60),
      (158, 56), (152, 59), (146, 59), (141, 54), (140, 48), (136, 44),
      (131, 42), (127, 39), (122, 38), (120, 33), (122, 28), (118, 25),
      (112, 21), (108, 16), (105, 10), (101, 7), (98, 10), (96, 15),
      (93, 19), (91, 22), (88, 22), (85, 19), (82, 16), (80, 13),
      (77, 8), (75, 12), (72, 20), (68, 23), (64, 25), (61, 25),
      (58, 26), (55, 26), (52, 28), (50, 29), (48, 30), (45, 29),
      (42, 28), (39, 24), (38, 20), (35, 28), (33, 31), (30, 36),
      (28, 40), (28, 44), (30, 46), (32, 50), (34, 55), (36, 60),
      (38, 65), (34, 68), (30, 70)]
AU = [(113, -22), (114, -30), (115, -35), (119, -35), (124, -33),
      (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
      (145, -38), (150, -37), (153, -32), (153, -27), (150, -22),
      (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
      (132, -12), (130, -13), (126, -14), (122, -17), (118, -20),
      (113, -22)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (0, 51), (-3, 50),
      (-5, 50)]
JP = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (141, 39),
      (142, 42), (144, 44), (142, 42), (140, 38), (138, 36), (135, 34),
      (132, 33), (130, 31)]
CONTINENTS = [NA, SA, EU, AF, AS, AU, UK, JP]

# (number, name, lon, lat, pin dx, pin dy)
PINS = [
    (1, "Phoenix", -112, 33, 0, 0),
    (2, "Kyiv", 30, 50, -8, -6),
    (3, "Geneva", 6, 46, 0, 0),
    (4, "Dandong", 124, 40, 0, 0),
    (5, "Munich", 12, 48, 0, 0),
    (6, "Abu Dhabi", 54, 24, 0, 0),
    (7, "Washington", -77, 39, 0, 0),
    (8, "Arlington", -97, 33, 0, 0),
    (9, "Manila", 121, 15, 0, 0),
    (10, "New Delhi", 77, 28, -2, 12),
]


def draw_map(d, x0, y0, x1, y1):
    """Schematic world map with numbered pins."""
    d.rectangle([x0, y0, x1, y1], fill=(226, 233, 236),
                outline=LINE_DARK, width=1)

    def px(lon, lat):
        mx = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
        my = y0 + (78.0 - lat) / 134.0 * (y1 - y0)
        return (mx, my)

    for poly in CONTINENTS:
        pts = [px(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(196, 178, 138), outline=NAVY_SOFT)
    # graticule hint
    for lon in (-120, -60, 0, 60, 120):
        gx = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
        d.line([(gx, y0), (gx, y1)], fill=(210, 218, 222), width=1)
    for n, name, lon, lat, dx, dy in PINS:
        tx, ty = px(lon, lat)
        cx, cy = tx + dx, ty + dy
        if dx or dy:
            d.line([(tx, ty), (cx, cy)], fill=RED, width=1)
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED,
                  outline=CREAM, width=1)
        nf = SANS_B(8)
        ns = str(n)
        d.text((cx - d.textlength(ns, font=nf) / 2, cy - 5), ns,
               font=nf, fill=CREAM)


# ---------------------------------------------------------------- the day's news
# 40 stories: 1 hero + 14 pictured + 25 briefs. Every event dated
# Friday 4 December 2026; see VERIFICATION.md in the tools directory.

HERO = {
    "kicker": "HERO  ·  PHOENIX, ARIZONA",
    "lines": ["TRUMP BREAKS GROUND", "ON A $265 BILLION CHIP BET"],
    "deck": ("The fifth TSMC phase in Phoenix lifts the Arizona pledge "
             "from a $12bn plan in 2020 to $265bn today, with 21,000 jobs "
             "promised. Later, the president becomes the first sitting "
             "president to address the Reagan defense forum."),
    "why": ("WHY IT MATTERS: Washington's bet that the chips America "
            "needs can be built at home."),
    "badge": "OFFICIAL",
    "source": "AP  ·  White House",
}

# region, headline, body, badge, source, icon
PICTURED = [
    ("KYIV", "A day of mourning in the capital",
     "The capital mourns its dead: 13 in Kyiv, 33 across Ukraine in three days.",
     "OFFICIAL", "Kyiv City  ·  AP", ic_kyiv),
    ("SWITZERLAND", "Game 9: Sindarov leads Gukesh 5-3",
     "The challenger has White in Geneva; first to 7.5 points takes the crown.",
     "OFFICIAL", "FIDE  ·  ChessBase", ic_chess),
    ("CHINA", "Kim crosses home at dawn",
     "First state visit to China in 44 years ends; ties at a 'new higher stage'.",
     "CONFIRMED", "KCNA  ·  Reuters", ic_kim),
    ("USA", "Big 12 title game kicks off tonight",
     "Utah vs Texas Tech in the final Big 12 title game; kickoff 7 p.m. CT.",
     "OFFICIAL", "Big 12  ·  Fox Sports", ic_football),
    ("GERMANY", "Bayern host Paderborn in Bundesliga Friday night",
     "The champions sit second on 23 points; Paderborn are 11th on 13.",
     "OFFICIAL", "Bundesliga  ·  Kicker", ic_soccer),
    ("UAE", "Abu Dhabi GP practice roars off",
     "FP1 at 13:30, FP2 at 17:00 GST; Antonelli already champion.",
     "OFFICIAL", "F1", ic_f1),
    ("USA", "Jobs report lands today",
     "November payrolls due 08:30 ET; consensus +90,000, jobless rate 4.1%.",
     "OFFICIAL", "BLS  ·  FactSet", ic_jobs),
    ("PHILIPPINES", "Sara Duterte takes the stand in Manila",
     "The vice president testifies in her impeachment trial, 10 a.m. to 3 p.m.",
     "CONFIRMED", "Reuters  ·  AP", ic_gavel),
    ("USA", "Fort Hood gunman's last appeal",
     "Nidal Hasan asks the Supreme Court to halt Saturday's execution.",
     "CONFIRMED", "AP", ic_hasan),
    ("ISRAEL", "Eisenkot bloc meets, no deal yet",
     "Leaders met Friday; no government announced, deadline is Sunday.",
     "REPORTED", "ANI", ic_eisenkot),
    ("INDIA", "India-Bangladesh border talks end",
     "Three-day boundary conference closes in New Delhi; 4,096-km border.",
     "CONFIRMED", "TBS  ·  IANS", ic_jbc),
    ("NETHERLANDS", "ICC hears its second Duterte witness",
     "A former UN rapporteur testifies in The Hague from 10 a.m.",
     "CONFIRMED", "ICC  ·  Reuters", ic_scales),
    ("UAE", "Dubai Shopping Festival opens",
     "The 32nd edition runs 45 days; Rashed Al Majed opens the show.",
     "OFFICIAL", "DFRE  ·  Visit Dubai", ic_shopping),
    ("USA", "Art Basel Miami Beach opens",
     "The art world's biggest US fair opens its doors in Miami.",
     "OFFICIAL", "Art Basel", ic_art),
]

ALSO = [
    "Canada jobs report out 08:30 ET — StatsCan",
    "Rocket joins the S&P 500 today — S&P DJI",
    "VIVANT film opens across Japan — Toho",
    "'The 14th' streams on Netflix — Netflix",
    "Global Tech Summit closes in Delhi — ORF",
    "Clockenflap opens in Hong Kong — Clockenflap",
    "Liberia chairs the UN DRC sanctions committee — UN",
    "KIIS Jingle Ball rocks Inglewood — iHeart",
    "French industrial output out today — INSEE",
    "UK construction PMI out today — S&P Global",
    "Eurozone retail sales out today — Eurostat",
    "Bundesbank chief Nagel speaks — Bundesbank",
    "F2 practice, qualifying in Abu Dhabi — F2",
    "TCG Con Arabia opens in Riyadh, Saudi Arabia — TCG",
    "Ohio state canvass deadline today — Ohio SoS",
    "WWE SmackDown live in Grand Rapids — WWE",
    "Unhinged 004 boxing in Malta — Kick",
    "Vrushakarma opens in cinemas — Filmibeat",
    "RBI announces its rate decision at 10 AM — RBI",
    "IMD warns of heavy rain in Tamil Nadu, Kerala — IMD",
    "Delhi wakes to another foggy morning — India Today",
    "Flipkart chief's last day; Bhagat to take over — Walmart",
    "O Saathi Re premieres on Netflix — Netflix",
    "The Bend in the River premieres on Netflix — Netflix",
    "One Night Only premieres on Peacock — Peacock",
]

TIMELINE = [
    ("10:00 CET", "ICC's second Duterte witness"),
    ("10:00 PHT", "Sara Duterte takes the stand"),
    ("DAWN KST", "Kim crosses home"),
    ("08:30 ET", "US jobs report"),
    ("14:00 GMT", "Chess Game 9, Geneva"),
    ("MORNING MST", "TSMC groundbreaking"),
    ("ALL DAY", "Kyiv mourns"),
    ("EVENING ET", "Big 12 title game"),
]

DATE_CHECK = [
    "Nepal toll (3 Dec)  ·  Tree lit (3 Dec)  ·  Louis pardon (2 Dec)  ·  "
    "Narang (3 Dec)  ·  Eisenkot deals (1-2 Dec)  ·  Haiti base (3 Dec)",
    "Sri Lanka arrests (3 Dec)  ·  Drones left Creech (3 Dec)  ·  Quad "
    "(1 Dec)  ·  CAT key (3 Dec)  ·  NATO ministers (2 Dec)  ·  "
    "Zamfara strikes (1 Dec)  ·  Çorum quake (3 Dec)",
]

MAP_KEY = ("1 Phoenix  ·  2 Kyiv  ·  3 Geneva  ·  4 Dandong  ·  5 Munich  ·  "
           "6 Abu Dhabi  ·  7 Washington  ·  8 Arlington  ·  "
           "9 Manila  ·  10 New Delhi")

LEGEND = ("OFFICIAL = an authority's own word   ·   CONFIRMED = two or more "
          "outlets   ·   REPORTED = one outlet   ·   CLAIM = one side's word")


# ---------------------------------------------------------------- layout
MX = 28          # left margin
RX = 996         # right edge
CW = RX - MX     # 968 content width


def draw_masthead(d):
    d.text((MX, 10), "THE DECEMBER DISPATCH", font=SERIF_B(30), fill=NAVY)
    counts = "40 STORIES  ·  15 PICTURED  ·  20 COUNTRIES"
    cf = SANS_B(12)
    d.text((RX - d.textlength(counts, font=cf), 20), counts, font=cf,
           fill=RED)
    double_rule(d, MX, 50, RX)


def draw_date_head(d, img):
    d.text((MX, 58), "FRIDAY, 4 DECEMBER 2026", font=SERIF_B(54), fill=INK)
    paste_italic(
        img, (MX, 126),
        "Trump breaks ground on a $265bn chip bet  ·  Kyiv mourns its dead  ·  "
        "Game 9 in Geneva, Sindarov leads 5-3",
        SERIF(17), RED)


def draw_timeline(d):
    y = 156
    d.text((MX, y), "THE DAY IN LOCAL TIME", font=SANS_B(10), fill=RED)
    rule(d, MX + 150, y + 6, RX, LINE, 1)
    tf, xf = SANS_B(10), SANS(10)
    for row in range(2):
        yy = y + 16 + row * 16
        for col in range(4):
            t, txt = TIMELINE[row * 4 + col]
            cx = MX + col * 242
            d.text((cx, yy), t, font=tf, fill=NAVY)
            tw = d.textlength(t, font=tf)
            d.text((cx + tw + 5, yy), txt, font=xf, fill=INK)


def draw_hero(d):
    y = 204
    d.text((MX, y), HERO["kicker"], font=SANS_B(11), fill=RED)
    hy = y + 18
    for i, line in enumerate(HERO["lines"]):
        d.text((MX, hy + i * 34), line, font=SERIF_B(30), fill=INK)
    dy = hy + 72
    for i, line in enumerate(wrap(d, HERO["deck"], SANS(12), 592)):
        d.text((MX, dy + i * 16), line, font=SANS(12), fill=INK)
    wy = dy + 3 * 16 + 6
    wf = SANS_B(11)
    d.text((MX, wy), "WHY IT MATTERS: ", font=wf, fill=RED)
    ww = d.textlength("WHY IT MATTERS: ", font=wf)
    d.text((MX + ww, wy), HERO["why"][len("WHY IT MATTERS: "):],
           font=SANS(11), fill=GREY_DARK)
    by = wy + 20
    bw = badge(d, MX, by, HERO["badge"])
    d.text((MX + bw + 8, by + 1), "Sources: " + HERO["source"],
           font=SANS(10), fill=GREY_DARK)
    hero_chart(d, 640, y, RX - 640, 188)


def draw_grid(d):
    y = section_head(d, MX, 398, "THE DAY IN PICTURES  —  14 STORIES, EACH FROM 4 DECEMBER")
    row_h, col_w = 46, 476
    for i, (region, head, body, bdg, src, icon) in enumerate(PICTURED):
        r, c = divmod(i, 2)
        cx, cy = MX + c * (col_w + 16), y + r * row_h
        icon(d, cx + 2, cy + 3)
        tx = cx + 48
        rf = SANS_B(11)
        d.text((tx, cy + 2), region, font=rf, fill=RED)
        rw = d.textlength(region, font=rf)
        d.text((tx + rw + 6, cy + 1), head, font=SANS_B(12), fill=INK)
        d.text((tx, cy + 18), body, font=SANS(10), fill=INK)
        bw = badge(d, tx, cy + 32, bdg)
        d.text((tx + bw + 6, cy + 33), src, font=SANS(9), fill=GREY_DARK)
    return y + 7 * row_h


def draw_band(d):
    y = 750
    d.text((MX, y), "ALSO ON 4 DECEMBER", font=SANS_B(12), fill=RED)
    rule(d, MX + 158, y + 7, 668, LINE_DARK, 1)
    d.text((680, y), "WHERE IT HAPPENED", font=SANS_B(12), fill=RED)
    rule(d, 680 + 140, y + 7, RX, LINE_DARK, 1)
    # ALSO list: 2 columns x 13 rows
    af = SANS(10)
    for i, item in enumerate(ALSO):
        col, row = divmod(i, 13)
        cx = MX + col * 324
        cy = 776 + row * 13
        d.text((cx, cy), "•  " + item, font=af, fill=INK)
    # map
    draw_map(d, 680, 776, RX, 906)
    kf = SANS(8)
    for i, line in enumerate(wrap(d, MAP_KEY, kf, 316)):
        d.text((680, 912 + i * 11), line, font=kf, fill=GREY_DARK)


def draw_date_check(d):
    y = 948
    d.rectangle([MX, y, RX, y + 46], outline=RED, width=2)
    d.text((MX + 12, y + 5), "DATE CHECK  —  NOT 4 DECEMBER NEWS",
           font=SANS_B(11), fill=RED)
    for i, line in enumerate(DATE_CHECK):
        d.text((MX + 12, y + 21 + i * 12), line, font=SANS(10), fill=INK)


def draw_footer(d):
    y = 1000
    rule(d, MX, y, RX, LINE_DARK, 1)
    d.text((MX, y + 6), LEGEND, font=SANS(9), fill=GREY_DARK)
    right = "DRAWN IN CODE  ·  NO PHOTOGRAPHS"
    rf = SANS_B(9)
    d.text((RX - d.textlength(right, font=rf), y + 6), right, font=rf,
           fill=NAVY)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_date_head(d, img)
    draw_timeline(d)
    draw_hero(d)
    draw_grid(d)
    draw_band(d)
    draw_date_check(d)
    draw_footer(d)
    img = grain(img)
    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img = render()
    img.save(out, format="PNG", optimize=True)
    import hashlib
    data = open(out, "rb").read()
    print("wrote %s  %d bytes  %s  sha256=%s" % (
        out, len(data), img.size, hashlib.sha256(data).hexdigest()))
    assert len(data) <= 1048576, "entry.png exceeds 1 MiB"
    assert img.size == (1024, 1024), "wrong dimensions"


if __name__ == "__main__":
    main()
