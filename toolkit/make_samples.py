#!/usr/bin/env python3
"""Make a throwaway test face (not a real design) to exercise the toolkit.

samples/demo.png       active dial: ring ornament in Zone B, indices, date + battery inside R190
samples/demo_aod.png   AOD outline version
samples/hour.png, minute.png, second.png   full-frame hands pointing at 12, pivot at centre
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

S, C = 466, 233
OUT = Path(__file__).with_name("samples")
OUT.mkdir(exist_ok=True)
SS = 4  # supersample for smooth edges


def font(size):
    for name in ("/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(name, size * SS)
        except OSError:
            pass
    return ImageFont.load_default(size * SS)


def canvas():
    im = Image.new("RGBA", (S * SS, S * SS), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def P(*v):
    return [x * SS for x in v]


def polar(r, deg):
    a = math.radians(deg - 90)
    return C + r * math.cos(a), C + r * math.sin(a)


def finish(im, name, bg=True):
    im = im.resize((S, S), Image.LANCZOS)
    if bg:
        base = Image.new("RGBA", (S, S), (0, 0, 0, 255))
        im = Image.alpha_composite(base, im).convert("RGB")
    im.save(OUT / name)


BRASS = (200, 150, 62)
IVORY = (236, 230, 216)
TEAL = (78, 196, 196)

# Active
im, d = canvas()
for i in range(60):                                       # Zone B ornament
    r0, r1 = (204, 228) if i % 5 == 0 else (214, 224)
    d.line(P(*polar(r0, i * 6), *polar(r1, i * 6)), fill=BRASS + (255,), width=(3 if i % 5 == 0 else 1) * SS)
for i in range(12):                                       # indices inside Zone A
    if i in (0, 3, 6, 9):
        continue
    d.line(P(*polar(168, i * 30), *polar(188, i * 30)), fill=IVORY + (255,), width=5 * SS)
for deg in (0, 90, 180, 270):
    x, y = polar(178, deg)
    d.rounded_rectangle(P(x - 5, y - 12, x + 5, y + 12) if deg in (0, 180) else P(x - 12, y - 5, x + 12, y + 5),
                        radius=3 * SS, fill=BRASS + (255,))
d.text(P(C, C + 74), "SAT 05", font=font(24), fill=IVORY + (255,), anchor="mm")
d.arc(P(C - 26, C - 104, C + 26, C - 52), start=-90, end=-90 + 0.72 * 360, fill=TEAL + (255,), width=6 * SS)
d.arc(P(C - 26, C - 104, C + 26, C - 52), start=-90 + 0.72 * 360, end=270, fill=(40, 70, 70, 255), width=6 * SS)
d.text(P(C, C - 78), "72", font=font(21), fill=IVORY + (255,), anchor="mm")
finish(im, "demo.png")

# AOD: outlines only, dim
im, d = canvas()
for i in range(12):
    w = 3 if i % 3 == 0 else 2
    d.line(P(*polar(170, i * 30), *polar(188, i * 30)), fill=(150, 150, 150, 255), width=w * SS)
d.text(P(C, C + 74), "SAT 05", font=font(22), fill=(140, 140, 140, 255), anchor="mm")
finish(im, "demo_aod.png")


# Hands: full 466 frames, transparent, pointing at 12
def hand(name, length, tail, width, colour, tip=None):
    im, d = canvas()
    d.rounded_rectangle(P(C - width / 2, C - length, C + width / 2, C + tail), radius=width / 2 * SS, fill=colour + (255,))
    if tip:
        d.rounded_rectangle(P(C - width / 2 + 1.5, C - length + 4, C + width / 2 - 1.5, C - length * 0.55),
                            radius=(width / 2 - 1.5) * SS, fill=tip + (255,))
    d.ellipse(P(C - width, C - width, C + width, C + width), fill=colour + (255,))
    finish(im, name, bg=False)


hand("hour.png", 112, 18, 10, IVORY, tip=BRASS)
hand("minute.png", 172, 22, 8, IVORY, tip=BRASS)
hand("second.png", 186, 40, 3, TEAL)
print("samples written to", OUT)
