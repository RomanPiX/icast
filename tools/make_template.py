"""Rebuild the blank blue and red wizards from a captioned "I CAST" meme.

Usage: python make_template.py captioned.png template.jpg template-red.jpg

The old captions hide parts of the drawing, so those areas are redrawn by hand:
every shape below continues a line that is visible just above or below the text.
Coordinates are in the 460x460 source image.
"""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

SCALE = 2      # output is 920x920
SS = 4         # supersampling for smooth edges
K = SCALE * SS

SKY = (67, 165, 214)
ROBE = (58, 143, 190)
DARK = (4, 8, 26)
LINE = (8, 32, 66)
CREAM = (233, 217, 148)
BEARD_LINE = (74, 62, 40)
RAY = (214, 224, 170)
RED_SKY = (218, 58, 46)


def curve(points, steps=16):
    """Catmull-Rom spline through the points."""
    if len(points) < 3:
        return points
    p = [points[0], *points, points[-1]]
    out = []
    for i in range(1, len(p) - 2):
        for s in range(steps):
            t = s / steps
            out.append(tuple(
                0.5 * (2 * p[i][a] + (p[i + 1][a] - p[i - 1][a]) * t
                       + (2 * p[i - 1][a] - 5 * p[i][a] + 4 * p[i + 1][a] - p[i + 2][a]) * t * t
                       + (3 * p[i][a] - p[i - 1][a] - 3 * p[i + 1][a] + p[i + 2][a]) * t ** 3)
                for a in (0, 1)))
    out.append(points[-1])
    return out


src = Image.open(sys.argv[1]).convert("RGB")
big = src.resize((460 * SCALE, 460 * SCALE), Image.LANCZOS)
paint = Image.new("RGB", (460 * K, 460 * K), SKY)
d = ImageDraw.Draw(paint)


def shape(left, right, fill):
    """Fill the area between two curves that both run top to bottom."""
    pts = curve(left) + curve(right)[::-1]
    d.polygon([(x * K, y * K) for x, y in pts], fill=fill)


def line(points, w0, w1, fill=LINE):
    """Stroke whose width goes from w0 to w1, like a brush line."""
    c = curve(points)
    n = len(c) - 1
    for i, (x, y) in enumerate(c):
        r = (w0 + (w1 - w0) * i / n) / 2
        d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=fill)
        if i:
            px, py = c[i - 1]
            d.line([(px * K, py * K), (x * K, y * K)], fill=fill, width=max(1, int(2 * r * K)))


T, B = 352, 456   # drawn a little past the caption band, then blended in

# robe silhouette
shape([(75, T), (73, 366), (68, 395), (64, 425), (61, B)],
      [(401, T), (408, 364), (417, 395), (424, 430), (429, B)], ROBE)
line([(75, T), (73, 366), (68, 395), (64, 425), (61.5, B)], 1.6, 1.8)

# left sleeve: dark opening and the folds beside it
shape([(96, T), (95, 375), (89, 405), (79, 430), (74, 442), (74, B)],
      [(166, T), (166, 380), (165, 415), (161, 446), (160, B)], DARK)
shape([(87, 424), (90, 442), (97, B)], [(87, 424), (96, 440), (104, B)], ROBE)
line([(87, 424), (93, 443), (97.5, B)], 1, 2.4)
line([(84, T), (83, 372), (77, 405), (71, 430), (70, B)], 5, 4)
line([(91, T), (90, 372), (83, 405), (75, 432)], 1.6, 1)
line([(168, T), (168.5, 390), (167, 425), (163, B)], 1.4, 1.4)

# folds down the chest
line([(178.5, T), (180, 375), (181, 405)], 1.6, 0.6)
shape([(182, T), (184, 375), (184, 400), (181, 425), (180, B)],
      [(187, T), (189, 375), (190, 400), (190, 425), (189, B)], DARK)
shape([(195, T), (197, 370), (200, 400), (201, 430), (202, B)],
      [(201, T), (207, 370), (209, 385), (207, 400), (206, B)], DARK)
shape([(209, T), (212, 370), (210, 395), (205, 420), (204, B)],
      [(215, T), (219, 370), (222, 400), (222, 430), (222, B)], DARK)
line([(220, T), (224, 380), (227, 415), (227.5, B)], 1.6, 2)
line([(226, T), (229, 385), (231, 420), (231, B)], 1.4, 1.2)
line([(234, T), (238, 380), (241, 415), (242, B)], 6, 1.8)
line([(242, T), (246, 385), (247, 410)], 1.6, 0.8)
shape([(248, T), (251, 375), (254, 405), (254, 430), (255, B)],
      [(252, T), (256, 375), (260, 405), (260, 430), (260, B)], DARK)
shape([(256, T), (258, 372), (264, 400), (267, 430), (266, B)],
      [(269, T), (272, 380), (274, 400), (271, 430), (271, B)], DARK)

# folds under the beard and to the right
line([(281, 404), (282, 425), (280.5, B)], 1.2, 2.6)
line([(291, 405), (295, 425), (293.5, B)], 1.4, 3.2)
line([(299, 394), (302, 420), (299, B)], 2.2, 1.4)
shape([(300, 380), (303, 402), (308, 425), (316, B)],
      [(308, 380), (312, 405), (317, 430), (322, B)], DARK)
line([(318, 404), (321, 425), (326, B)], 1.4, 2)
shape([(322, 396), (326, 420), (335, B)], [(328, 396), (332, 420), (338, B)], DARK)
shape([(331, 388), (337, 420), (347, B)], [(338, 388), (347, 420), (355, B)], DARK)
line([(345, 398), (350, 420), (359, B)], 2, 1.4)
line([(352, 401), (358, 425), (365, B)], 1.4, 2)
line([(362, 404), (370, 428), (375, B)], 1.2, 1.2)
shape([(370, 406), (374, 425), (378, B)], [(378, 406), (390, 432), (402, B)], DARK)
shape([(388, 418), (400, 437), (412, B)], [(388, 418), (404, 435), (418, B)], DARK)
line([(334, 361), (342, 375), (356, 392), (380, 401), (416, 405)], 7, 1.4, DARK)
line([(340, 361), (352, 374), (372, 386), (400, 392)], 6, 1, DARK)
line([(356, 361), (372, 369), (392, 373)], 5, 1, DARK)
line([(334, 370), (337, 385), (346, 397), (362, 404)], 5, 1.2, DARK)
line([(401, T), (408, 364), (417, 395), (424, 430), (429, B)], 1.8, 1.8)

# beard: a full mass that breaks up into tapering strands
shape([(266, T), (267, 372), (270, 386)], [(332, T), (333, 372), (329, 386)], CREAM)
STRANDS = [  # (left edge, right edge, tip) of each strand, starting at y=378
    (268, 277, (272, 399)), (273, 285, (281, 411)), (281, 293, (290, 405)),
    (289, 300, (293, 414)), (297, 306, (303, 396)), (302, 313, (311, 405)),
    (309, 321, (317, 413)), (317, 327, (320, 402)), (322, 331.5, (327, 396)),
]
for x0, x1, (tx, ty) in STRANDS:
    mid = (378 + ty) / 2 + 2
    left = [(x0, 374), ((x0 * .55 + tx * .45) - .6, mid), (tx, ty)]
    right = [(x1, 374), ((x1 * .55 + tx * .45) + .6, mid), (tx, ty)]
    shape(left, right, CREAM)
    line(right, .3, 1.3, BEARD_LINE)
line([(332, T), (333, 372), (331, 386), (327, 396)], 2, 1)
line([(267, T), (267, 372), (268.5, 386), (272, 399)], 1.4, 1)
line([(296, T), (297, 372), (299, 386)], 4, .6, BEARD_LINE)
line([(290, T), (288, 374), (285, 390)], 2, .6, BEARD_LINE)
line([(277, T), (277, 372), (279, 392)], 1, .5, BEARD_LINE)
line([(306, T), (307, 374), (311, 392)], 1.6, .5, BEARD_LINE)
line([(318, T), (319, 374), (318, 396)], 1.6, .5, BEARD_LINE)
line([(326, T), (326, 372), (324, 388)], 1.2, .5, BEARD_LINE)
line([(283, 364), (283, 380)], .5, 1.2, BEARD_LINE)
line([(312, 366), (314, 384)], .5, 1.2, BEARD_LINE)

# sky behind the top caption: one light ray and a few sparks
d.polygon([(x * K, y * K) for x, y in [(272.5, 0), (278, 0), (257.5, 60), (249, 60)]], fill=RAY)
for x, y, r in [(205, 14, 2.2), (222, 31, 1.4), (238, 12, 1.2), (243, 40, 2.2), (228, 47, 1),
                (289, 34, 2.4), (296, 12, 1.4), (212, 44, 1.2), (283, 47, 1.2), (306, 24, 2)]:
    pts = []
    for i in range(10):   # little five-pointed spark, slightly turned
        ang = i * math.pi / 5 + x
        rr = r if i % 2 == 0 else r * .45
        pts.append(((x + rr * math.cos(ang)) * K, (y + rr * math.sin(ang)) * K))
    d.polygon(pts, fill=RAY)

paint = paint.resize(big.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.9))

mask = Image.new("L", big.size, 0)
m = ImageDraw.Draw(mask)
for x0, y0, x1, y1 in [(8, 359.5, 452, 447.5), (57, 440, 452, 450.5), (182, 0, 314, 54)]:
    m.rectangle([x0 * SCALE, y0 * SCALE, x1 * SCALE, y1 * SCALE], fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(1.6))

out = Image.composite(paint, big, mask)
out.save(sys.argv[2], quality=90, optimize=True, progressive=True)

# Red wizard: work out how much sky blue each pixel contains and swap that share
# for red. Soft edges come out right, and cream and black have no blue to swap.
normal = np.cross(CREAM, SKY) / np.linalg.norm(np.cross(CREAM, SKY)) * 255
pixels = np.asarray(out, float)
blue = (pixels @ np.linalg.inv(np.array([CREAM, SKY, normal], float)))[..., 1:2].clip(0)
red = pixels + blue * (np.array(RED_SKY, float) - SKY)
red = red.clip(0, 255).round().astype("uint8")
red = Image.fromarray(red)

# Mirror it so the two wizards face each other. The corner mark is flipped on its
# own first, so it still reads the right way round afterwards.
corner = (0, 888, 114, 920)
red.paste(ImageOps.mirror(red.crop(corner)), corner)
ImageOps.mirror(red).save(sys.argv[3], quality=90, optimize=True, progressive=True)
