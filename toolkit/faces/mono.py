"""Mono: the hour in a heavy warm weight stacked over the minutes in a hairline
cool weight. Contrast of mass, not colour, tells them apart."""
from faces.lib import *

NAME = "Mono"
CLOCK = "DIGITAL"


def build(S):
    c = S / 2
    imgs = {}
    px = S * 0.39
    hi, hx, hs, ht, hb = digit_font("mh", "Outfit", px, wght=820, colour="#fff4e6", to="#ff9f7a")
    mi, mx, ms, mt, mb = digit_font("mm", "Outfit", px, wght=110, colour="#cfeaff", to="#7f8cff")
    ai, ax, as_, _, _ = digit_font("ah", "Outfit", px, wght=300, colour="#8b8378")
    bi, bx, bs, _, _ = digit_font("am", "Outfit", px, wght=100, colour="#6f7892")
    for d in (hi, mi, ai, bi):
        imgs.update(d)
    gap = S * 0.03
    block = (hb - ht) + gap + (mb - mt)
    top = c - block / 2 - S * 0.01
    hy = top - ht
    my = top + (hb - ht) + gap - mt
    bg = radial(S, [(0, "#2a1408"), (0.5, "#0c0604"), (1, "#000000")], cx=S * 0.28, cy=S * 0.3, radius=S * 0.75).convert("RGBA")
    glow2 = radial(S, [(0, "#0b1430"), (0.6, "#000000"), (1, "#000000")], cx=S * 0.75, cy=S * 0.78, radius=S * 0.55)
    bg = ImageChops.add(bg.convert("RGB"), glow2).convert("RGBA")
    lay, d = canvas(S)
    lx = S * 0.17
    d.line([lx * SS, (top + S * 0.02) * SS, lx * SS, (top + block - S * 0.02) * SS], fill=(255, 170, 130, 90), width=int(1.2 * SS))
    bg.alpha_composite(down(lay, S))
    imgs["bg"] = bg.convert("RGB")
    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S),
            time_text("hh", 0, hy, S, hs, "mh", hs),
            time_text("mm", 0, my, S, ms, "mm", ms),
            text(S * 0.58, top - S * 0.065 - 17, S * 0.34, 33, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=22, color="#ffb08f",
                 align="START", letter_spacing=0.16),
            text(S * 0.78, top + block - S * 0.05 - 16, S * 0.2, 32, "%s%%", ["[BATTERY_PERCENT]"], size=21, color="#8f9bd6",
                 align="START"),
        ], "active"),
        group("ambient", S, [
            time_text("hh", 0, hy, S, as_, "ah", as_),
            time_text("mm", 0, my, S, bs, "am", bs),
        ], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "bitmap_fonts": "\n    ".join([hx, mx, ax, bx]), "preview": imgs["bg"]}
