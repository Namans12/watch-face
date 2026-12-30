"""Stack: typography as the dial. The hour fills the face as a giant hollow numeral with
a faint gradient wash inside it; the minutes sit on top, heavy and solid, offset to the
lower right. A tidy column at top-right carries the day and battery. Four palettes
(Ember, Glacier, Lime, Mono) can be picked from the watch's customise screen."""
import random

from PIL import ImageFilter

from faces.lib import *

NAME = "Stack"
CLOCK = "DIGITAL"

THEMES = [  # minutes, hour outline, small text
    ("Ember", ["#ff7a45", "#ffc7a6", "#ffb08a"]),
    ("Glacier", ["#5fd4ff", "#cfeeff", "#9fd8f0"]),
    ("Lime", ["#c6ff3d", "#eaffc0", "#d2f58a"]),
    ("Mono", ["#ffffff", "#bfc3c9", "#9aa0a8"]),
]


def tinted_image(res, x, y, w, h, tint_expr, alpha_expr, mode_alpha=255):
    return (f'<PartImage x="{round(x)}" y="{round(y)}" width="{round(w)}" height="{round(h)}" alpha="{mode_alpha}" tintColor="{tint_expr}">'
            f'<Transform target="alpha" value="{xml_escape(alpha_expr)}"/><Image resource="{res}"/></PartImage>')


def tinted_time(fmt, x, y, w, h, family, size, tint_expr, align="END"):
    return (f'<DigitalClock x="{round(x)}" y="{round(y)}" width="{round(w)}" height="{round(h)}" tintColor="{tint_expr}">'
            f'<TimeText format="{fmt}" align="{align}" x="0" y="0" width="{round(w)}" height="{round(h)}">'
            f'<BitmapFont family="{family}" size="{size:g}" color="#ffffffff"/></TimeText></DigitalClock>')


def hour_glyph(S, n, box_w, box_h, stroke, fill_top, fill_bot, outline_a, silhouette=False):
    """Hollow numeral: outline ring (dilate - erode) plus a soft vertical alpha wash inside.
    Rendered in white/grey so tintColor can colour it."""
    k = 2
    txt = str(n)
    px = int(box_h * k)
    f = font("Outfit", px, wght=760)
    while True:
        l, t, r, b = f.getbbox(txt)
        if r - l <= box_w * k or px < 40:
            break
        px = int(px * 0.95)
        f = font("Outfit", px, wght=760)
    pad = int(stroke * k * 2 + 4)
    W, H = r - l + pad * 2, b - t + pad * 2
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).text((pad - l, pad - t), txt, font=f, fill=255)
    sw = max(3, int(stroke * k) | 1)
    outer = m.filter(ImageFilter.MaxFilter(sw))
    if silhouette:
        return outer.resize((W // k, H // k), Image.LANCZOS)
    inner = m.filter(ImageFilter.MinFilter(sw))
    ring = ImageChops.subtract(outer, inner).point(lambda v: int(v * outline_a / 255))
    wash = Image.new("L", (1, H))
    for y in range(H):
        u = y / max(1, H - 1)
        wash.putpixel((0, y), int(lerp(fill_top, fill_bot, u)))
    wash = ImageChops.multiply(inner, wash.resize((W, H)))
    alpha = ImageChops.lighter(ring, wash)
    im = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    im.putalpha(alpha)
    return im.resize((W // k, H // k), Image.LANCZOS)


def hour_low(mask):
    """Always-on hour: the lit numeral's own silhouette as a dark filled digit (warmer at the top, about 40%
    of that further down) with a soft edge light all round it, strongest where it faces the upper left."""
    W, H = mask.size
    core = mask.filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(0.7))
    edge = ImageChops.subtract(mask, core)
    blur = mask.filter(ImageFilter.GaussianBlur(3))
    rnd = random.Random(5)
    al = Image.new("L", (W, H), 0)
    ap, mp, ep, bp = al.load(), mask.load(), edge.load(), blur.load()
    for y in range(H):
        u = y / (H - 1)
        fill = 28 + 40 * max(0.0, 1 - u / 0.07) ** 1.2
        for x in range(W):
            if not mp[x, y]:
                continue
            gx = bp[min(W - 1, x + 2), y] - bp[max(0, x - 2), y]
            gy = bp[x, min(H - 1, y + 2)] - bp[x, max(0, y - 2)]
            facing = max(0.0, (gx + gy) / (math.hypot(gx, gy) * 1.414 or 1))  # 1: the edge looks up and left
            rim = (128 + 62 * facing ** 1.5) * (1 - 0.18 * u)
            k = ep[x, y] / mp[x, y]
            v = (fill * (1 - k) + max(fill, rim) * k) * mp[x, y] / 255
            ap[x, y] = max(0, min(255, int(v + rnd.random() - 0.5)))
    im = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    im.putalpha(al)
    return im


def build(S):
    c = S / 2
    imgs = {}
    configs, strings = theme_config(THEMES, label="Palette")
    bg = radial(S, [(0, "#16181d"), (0.6, "#07080a"), (1, "#000000")], cx=S * 0.4, cy=S * 0.4, radius=S * 0.7).convert("RGBA")
    gr, d = canvas(S)
    for i in range(1, 12):  # faint baseline grid, like a type specimen
        y = S * i / 12
        d.line([0, y * SS, S * SS, y * SS], fill=(255, 255, 255, 9), width=int(1 * SS))
    bg.alpha_composite(down(gr, S))
    imgs["bg"] = bg.convert("RGB")

    hours, hours_aod = [], []
    hx, hy = S * 0.48, S * 0.45  # centre of the hour numeral
    for n in range(1, 13):
        g = hour_glyph(S, n, S * 0.74, S * 0.6, S * 0.008, 70, 6, 235)
        imgs[f"hr{n}"] = g
        x, y = hx - g.width / 2, hy - g.height / 2
        hours.append(tinted_image(f"hr{n}", x, y, g.width, g.height, cfg(1), f"[HOUR_1_12] == {n} ? 255 : 0"))
        ga = hour_low(hour_glyph(S, n, S * 0.74, S * 0.6, S * 0.008, 0, 0, 0, silhouette=True))
        imgs[f"ha{n}"] = ga
        hours_aod.append(tinted_image(f"ha{n}", x, y, ga.width, ga.height, cfg(1), f"[HOUR_1_12] == {n} ? 255 : 0"))

    di, dx, size, t, b = digit_font("sm", "Outfit", S * 0.3, wght=800, colour="#ffffff", chars="0123456789")
    da, dax, sa, _, _ = digit_font("sa", "Outfit", S * 0.3, wght=800, colour="#f6f6f6", chars="0123456789")
    imgs.update(di)
    imgs.update(da)
    mw = S * 0.5
    mx = S * 0.84 - mw  # right edge of the minutes at 0.84 S
    my = S * 0.79 - b  # digit baseline at 0.79 S
    # date shares the minutes' baseline and ends just before them; battery crowns the hour
    date_end = round(mx + mw - 2 * max(di[k].width for k in di) - 4)
    date = (date_end - 110, S * 0.79 - 11 - 24, 110, 48, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"])
    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S), *hours,
            tinted_time("mm", mx, my, mw, size, "sm", size, cfg(0)),
            text(*date, size=28, color="#ffffff", align="END", weight="BOLD"),
            text(c - 50, S * 0.165 - 17, 100, 33, "%s%%", ["[BATTERY_PERCENT]"], size=22, color="#ffffff"),
        ], "active"),
        group("ambient", S, [
            *hours_aod,
            tinted_time("mm", mx, my, mw, sa, "sa", sa, cfg(0)),
            text(*date, size=28, color="#ffffff", align="END", weight="BOLD", alpha=135),
        ], "ambient"),
    ])
    # small text takes the palette's third colour
    scene = scene.replace('color="#ffffffff" weight', 'color="' + cfg(2) + '" weight')
    scene = scene.replace('color="#ff808080" weight', 'color="' + cfg(2) + '" weight').replace('name="ambient_date"', '')
    prev = imgs["bg"].convert("RGBA")
    g = imgs["hr10"]
    gc = Image.new("RGBA", g.size, hexrgb(THEMES[0][1][1]) + (255,))
    gc.putalpha(g.getchannel("A"))
    prev.alpha_composite(gc, (round(hx - g.width / 2), round(hy - g.height / 2)))
    return {"images": imgs, "scene": scene, "bitmap_fonts": dx + "\n    " + dax, "preview": prev.convert("RGB"),
            "configs": configs, "strings": strings}
