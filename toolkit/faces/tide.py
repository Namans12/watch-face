"""Tide: the time floats above a luminous sea whose level rises through each hour,
emptying at :00 and nearly brimming by :59. A tide-gauge scale marks the quarters."""
from faces.lib import *

NAME = "Tide"
CLOCK = "DIGITAL"


def sea(S, wide=1.0):
    H = S * 2
    k = 2
    W, Hh = int(S * wide) * k, int(H * k)
    im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0))
    body = linear(S, [(0, "#3fe0d0"), (0.18, "#1c9fc0"), (0.55, "#0c4f8a"), (1, "#06183e")], angle_deg=180, dither=1.5)
    body = body.resize((W, Hh), Image.BICUBIC)
    cyc = 4 * wide
    mask = Image.new("L", (W, Hh), 0)
    md = ImageDraw.Draw(mask)
    amp, base = S * 0.018 * k, S * 0.04 * k
    pts = [(x, base + amp * math.sin(x / W * math.pi * cyc) + amp * 0.5 * math.sin(x / W * math.pi * cyc * 2.25 + 1)) for x in range(0, W + 1, 2)]
    md.polygon(pts + [(W, Hh), (0, Hh)], fill=255)
    im = tint(mask, body)
    crest = Image.new("RGBA", (W, Hh), (0, 0, 0, 0))
    ImageDraw.Draw(crest).line(pts, fill=(210, 255, 250, 220), width=int(1.6 * k))
    pts2 = [(x, y + S * 0.03 * k + amp * 0.6 * math.sin(x / W * math.pi * cyc * 1.5 + 2)) for x, y in pts]
    ImageDraw.Draw(crest).line(pts2, fill=(160, 240, 240, 70), width=int(1.2 * k))
    im.alpha_composite(glow(crest, 3, 0.8))
    return im.resize((int(S * wide), int(H)), Image.LANCZOS)


def build(S):
    c = S / 2
    imgs = {"sea": sea(S)}
    bg = radial(S, [(0, "#0a1426"), (0.7, "#020409"), (1, "#000000")], cy=S * 0.25, radius=S * 0.8).convert("RGBA")
    lay, d = canvas(S)
    gx = S * 0.86
    for q in range(0, 61, 5):  # tide gauge on the right
        y = S * 0.92 - q / 60 * S * 0.84
        w = S * (0.035 if q % 15 == 0 else 0.018)
        d.line([(gx - w) * SS, y * SS, gx * SS, y * SS], fill=(150, 220, 230, 140 if q % 15 == 0 else 70), width=int(1.2 * SS))
    bg.alpha_composite(down(lay, S))
    imgs["bg"] = bg.convert("RGB")
    lvl, d = canvas(S)
    d.line([S * 0.12 * SS, 2 * SS, S * 0.88 * SS, 2 * SS], fill=(90, 160, 170, 255), width=int(1.5 * SS))
    imgs["level_aod"] = down(lvl, S)

    di, dx, size, t, b = digit_font("td", "Outfit", S * 0.28, wght=250, colour="#ffffff", to="#e6fbff")
    da, dax, sa, _, _ = digit_font("ta", "Outfit", S * 0.28, wght=200, colour="#8a95a3")
    imgs.update(di)
    imgs.update(da)
    ty = c - (t + b) / 2 - S * 0.03
    lvl_expr = f"{S * 0.92:.0f} - ([MINUTE] + [SECOND] / 60) / 60 * {S * 0.84:.0f} - {S * 0.04:.0f}"
    lvl_aod = f"{S * 0.92:.0f} - [MINUTE] / 60 * {S * 0.84:.0f}"
    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S),
            part_image("sea", 0, S, S, S * 2, inner=f'<Transform target="y" value="{lvl_expr}"/>'),
            time_text("h:mm", 0, ty, S, size, "td", size),
            text(0, S * 0.18 - 17, S, 33, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=22, color="#9fc4d6", letter_spacing=0.16),
            text(0, S * 0.735 - 16, S, 32, "%s%%", ["[BATTERY_PERCENT]"], size=21, color="#d8fbff"),
        ], "active"),
        group("ambient", S, [
            part_image("level_aod", 0, S, S, S, inner=f'<Transform target="y" value="{lvl_aod}"/>'),
            time_text("h:mm", 0, ty, S, sa, "ta", sa),
        ], "ambient"),
    ])
    prev = imgs["bg"].convert("RGBA")
    prev.alpha_composite(imgs["sea"].crop((0, 0, S, S)), (0, int(S * 0.55)))
    return {"images": imgs, "scene": scene, "bitmap_fonts": dx + "\n    " + dax, "preview": prev.convert("RGB")}
