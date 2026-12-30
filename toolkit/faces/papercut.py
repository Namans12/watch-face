"""Papercut: a layered cut-paper valley in a deep shadow box. Sky, far peaks, hills, a lake
and two ranks of pines, each with paper grain, a bright cut edge and a soft shadow on the sheet
behind. The paper changes colour through the day (dawn, day, dusk, night, cross-faded by the
hour) while a paper sun or moon crosses the sky on an arc."""
import math
import random

from faces.lib import *

NAME = "Papercut"
CLOCK = "DIGITAL"

# sky (top, horizon), then paper sheets from far to near: far peaks, mid hills, lake, near hills, front pines
PALETTES = {
    "dawn": ["#8f86b8", "#ffd2ac", "#d9a1ab", "#bc7a93", "#f3c0a6", "#8c5780", "#47294f"],
    "day": ["#5ea9c4", "#d8eee2", "#9ac6c2", "#63a39b", "#a6d9d8", "#468a78", "#1f4a44"],
    "dusk": ["#453a7a", "#f29a8e", "#b9688f", "#84497f", "#d9849a", "#613776", "#281640"],
    "night": ["#0c1233", "#35447a", "#3a4679", "#2b3562", "#4a5a94", "#222c58", "#0e1229"],
}
H = "[HOUR_0_23_MINUTE]"


def grain(size, seed, amp=8):
    """Paper fibre: fine noise plus a few short fibres, centred on 128."""
    w, h = size
    rnd = random.Random(seed)
    fine = Image.frombytes("L", size, rnd.randbytes(w * h)).point(lambda v: 128 + (v - 128) * amp // 128)
    cl = Image.frombytes("L", (w // 5, h // 5), rnd.randbytes((w // 5) * (h // 5))).resize(size, Image.BICUBIC)
    fine = ImageChops.add(fine, cl.point(lambda v: 128 + (v - 128) * amp // 300), 1, -128)
    d = ImageDraw.Draw(fine)
    for _ in range(w * h // 500):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        a = rnd.uniform(0, math.pi)
        ln = rnd.uniform(2, 6)
        d.line([x, y, x + ln * math.cos(a), y + ln * math.sin(a)], fill=128 + rnd.choice([-7, 8]))
    return fine


def papered(rgb_img, g):
    """Apply grain (128 = neutral) to an RGB image."""
    return ImageChops.add(rgb_img.convert("RGB"), Image.merge("RGB", [g] * 3), 1, -128)


def sheet(S, mask, top_col, bottom_col, y0, y1, g, shadow=0.72, edge=0.55):
    """One cut-paper layer from an S-sized mask: returns (shadow RGBA, paper RGBA)."""
    k = S / 438
    body = vgrad(S, S, int(y0), int(y1), top_col, bottom_col)
    body = papered(body, g).convert("RGBA")
    # cut edge: lit on the faces turned to the upper-left light
    rim = ImageChops.subtract(mask, ImageChops.offset(mask, 1, 2))
    light = Image.new("RGBA", (S, S), (255, 248, 236, 0))
    light.putalpha(rim.point(lambda v: int(v * edge)))
    body.alpha_composite(light)
    body.putalpha(mask)
    sm = ImageChops.offset(mask, round(5 * k), round(8 * k)).filter(ImageFilter.GaussianBlur(6 * k))
    near = ImageChops.offset(mask, round(2 * k), round(2 * k)).filter(ImageFilter.GaussianBlur(1.6 * k))
    sm = ImageChops.lighter(sm.point(lambda v: int(v * shadow)), near.point(lambda v: int(v * shadow * 0.7)))
    # offset wraps around: clear what came in from the other side
    ImageDraw.Draw(sm).rectangle([0, 0, S, 8], fill=0)
    return tint(sm, (12, 8, 30)), body


def hill_points(S, pts):
    """Smooth curve through control points given in fractions (Catmull-Rom)."""
    p = [(x * S, y * S) for x, y in pts]
    p = [p[0]] + p + [p[-1]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        for s in range(16):
            t = s / 16
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                    + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    out.append(p[-2])
    return out


def pine(d, x, base, h, w, k):
    """A tiered paper pine."""
    tiers = 4
    left, right = [], []
    top = base - h
    for i in range(1, tiers + 1):
        y = top + h * 0.92 * i / tiers
        half = w / 2 * (0.36 + 0.72 * i / tiers)
        left += [(x - half, y), (x - half * 0.5, y - h * 0.075)]
        right += [(x + half, y), (x + half * 0.5, y - h * 0.075)]
    pts = [(x, top)] + right[:-1] + [(x + w * 0.07, base - h * 0.08), (x + w * 0.07, base + 4), (x - w * 0.07, base + 4),
                                     (x - w * 0.07, base - h * 0.08)] + left[:-1][::-1]
    d.polygon([(px * k, py * k) for px, py in pts], fill=255)


def masks(S):
    """The cut shapes, far to near."""
    k = 3

    def make(curve=None, pines=(), extra=None):
        m = Image.new("L", (S * k, S * k), 0)
        d = ImageDraw.Draw(m)
        if curve:
            d.polygon([(x * k, y * k) for x, y in curve] + [(S * k, S * k), (0, S * k)], fill=255)
        for x, b, h, w in pines:
            pine(d, x * S, b * S, h * S, w * S, k)
        if extra:
            extra(d, S * k)
        return m.resize((S, S), Image.LANCZOS)

    def peaks(pts):
        return [(x * S, y * S) for x, y in pts]

    far = make(peaks([(0, 0.6), (0.1, 0.555), (0.2, 0.585), (0.33, 0.505), (0.4, 0.545), (0.47, 0.53), (0.56, 0.575),
                      (0.68, 0.49), (0.76, 0.545), (0.84, 0.53), (0.93, 0.585), (1, 0.56)]))
    mid = make(hill_points(S, [(0, 0.585), (0.14, 0.6), (0.28, 0.64), (0.45, 0.625), (0.6, 0.645), (0.76, 0.605), (0.9, 0.59), (1, 0.6)]))
    lake = make(hill_points(S, [(0, 0.66), (0.25, 0.665), (0.5, 0.66), (0.75, 0.665), (1, 0.66)]))
    near_curve = hill_points(S, [(0, 0.67), (0.15, 0.685), (0.3, 0.74), (0.46, 0.785), (0.62, 0.765), (0.76, 0.72), (0.9, 0.685), (1, 0.675)])
    near = make(near_curve, pines=[(0.09, 0.69, 0.11, 0.07), (0.17, 0.7, 0.155, 0.09), (0.25, 0.73, 0.09, 0.06),
                                   (0.8, 0.715, 0.1, 0.065), (0.87, 0.7, 0.145, 0.085), (0.945, 0.69, 0.095, 0.06)])
    front = make(hill_points(S, [(0, 0.775), (0.2, 0.82), (0.4, 0.865), (0.6, 0.87), (0.8, 0.83), (1, 0.79)]),
                 pines=[(0.155, 0.84, 0.17, 0.11), (0.24, 0.86, 0.11, 0.075), (0.07, 0.82, 0.12, 0.08),
                        (0.84, 0.845, 0.16, 0.105), (0.755, 0.865, 0.1, 0.07), (0.93, 0.82, 0.115, 0.075)])
    return [far, mid, lake, near, front]


def scene_art(S, key, ms, g):
    """(sky RGB, land RGBA) for one time of day."""
    top, hor, *cols = PALETTES[key]
    sky = vgrad(S, S, int(S * 0.08), int(S * 0.56), top, hor)
    sky = papered(sky, g).convert("RGBA")
    # two soft paper clouds and, at night, pricked-out stars
    k = 3
    rnd = random.Random(4)
    if key == "night":
        st = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
        d = ImageDraw.Draw(st)
        for _ in range(55):
            x, y, r = rnd.uniform(0, S), rnd.uniform(0, S * 0.5), rnd.choice([0.7, 0.9, 1.1, 1.7])
            d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=(246, 238, 214, rnd.randint(110, 235)))
        sky.alpha_composite(down(st, S))
    # concentric paper sky bands around the horizon give the box its depth
    for rad, a in ((0.64, 26), (0.5, 30), (0.37, 34)):
        m = Image.new("L", (S, S), 0)
        ImageDraw.Draw(m).ellipse([S * (0.5 - rad), S * (0.66 - rad * 0.86), S * (0.5 + rad), S * (0.66 + rad * 0.86)], fill=255)
        ring = ImageChops.invert(m)
        sm = ImageChops.multiply(ring.filter(ImageFilter.GaussianBlur(S * 0.013)), m).point(lambda v: int(v * 0.36))
        sky.alpha_composite(tint(sm, (30, 14, 54)))
        sky.alpha_composite(tint(m.point(lambda v, a=a: v * a // 255), hexrgb(hor)))
    land = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    spans = [(0.49, 0.62), (0.59, 0.67), (0.66, 0.79), (0.56, 0.8), (0.68, 1.0)]
    for i, (m, col, (y0, y1)) in enumerate(zip(ms, cols, spans)):
        dark = "#%02x%02x%02x" % tuple(int(v * 0.8) for v in hexrgb(col))
        sh, body = sheet(S, m, col, dark, S * y0, S * y1, g)
        land.alpha_composite(sh)
        land.alpha_composite(body)
        if i == 2:  # the lake: paper slivers of reflected light
            sl = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
            d = ImageDraw.Draw(sl)
            glint = tuple((a + 255 * 2) // 3 for a in hexrgb(hor))
            for x, y, w in ((0.36, 0.69, 0.11), (0.52, 0.708, 0.17), (0.45, 0.73, 0.09), (0.62, 0.732, 0.07),
                            (0.53, 0.752, 0.11), (0.6, 0.684, 0.06)):
                d.rounded_rectangle([(x - w / 2) * S * k, y * S * k, (x + w / 2) * S * k, (y * S + 3) * k], radius=2 * k, fill=glint + (225,))
            sl = down(sl, S)
            sl.putalpha(ImageChops.multiply(sl.getchannel("A"), m))
            land.alpha_composite(sl)
    return sky.convert("RGB"), land


def disc(S, r, col, col2, g, crescent=False, craters=False, halo_a=0.55):
    """A paper sun or moon with its own drop shadow, on a square sprite."""
    n = int(r * 2 + 30 * S / 438)
    n += n % 2
    k = 4
    m = Image.new("L", (n * k, n * k), 0)
    d = ImageDraw.Draw(m)
    c = n / 2
    d.ellipse([(c - r) * k, (c - r) * k, (c + r) * k, (c + r) * k], fill=255)
    if crescent:
        d.ellipse([(c - r * 0.28) * k, (c - r * 1.18) * k, (c + r * 1.52) * k, (c + r * 0.62) * k], fill=0)
    m = m.resize((n, n), Image.LANCZOS)
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    halo = m.filter(ImageFilter.GaussianBlur(r * 0.45))
    out.alpha_composite(tint(halo.point(lambda v: int(v * halo_a)), hexrgb(col)))
    sm = ImageChops.offset(m, 4, 6).filter(ImageFilter.GaussianBlur(4)).point(lambda v: int(v * 0.5))
    out.alpha_composite(tint(sm, (20, 10, 40)))
    body = papered(vgrad(n, n, int(c - r), int(c + r), col, col2), g.crop((0, 0, n, n))).convert("RGBA")
    rim = ImageChops.subtract(m, ImageChops.offset(m, 1, 2))
    body.alpha_composite(tint(rim.point(lambda v: int(v * 0.8)), (255, 255, 244)))
    if craters:
        cr = Image.new("L", (n * k, n * k), 0)
        d = ImageDraw.Draw(cr)
        for dx, dy, rr in ((-0.55, 0.05, 0.13), (-0.3, 0.55, 0.17), (0.28, 0.66, 0.09)):
            d.ellipse([(c + (dx - rr) * r) * k, (c + (dy - rr) * r) * k, (c + (dx + rr) * r) * k, (c + (dy + rr) * r) * k], fill=60)
        body.alpha_composite(tint(cr.resize((n, n), Image.LANCZOS), (150, 140, 180)))
    body.putalpha(m)
    out.alpha_composite(body)
    return out


def frame(S, g):
    """The shadow box: a dark card rim whose inner edge shades the scene from the upper left."""
    k = 3
    w = S * 0.038
    m = Image.new("L", (S * k, S * k), 255)
    ImageDraw.Draw(m).ellipse([w * k, w * k, (S - w) * k, (S - w) * k], fill=0)
    m = m.resize((S, S), Image.LANCZOS)
    hole = Image.new("L", (S * k, S * k), 255)
    off = S * 0.016
    ImageDraw.Draw(hole).ellipse([(w + off) * k, (w + off * 1.4) * k, (S - w + off) * k, (S - w + off * 1.4) * k], fill=0)
    hole = hole.resize((S, S), Image.LANCZOS).filter(ImageFilter.GaussianBlur(S * 0.018))
    out = tint(hole.point(lambda v: int(v * 0.75)), (10, 6, 24))
    card = papered(vgrad(S, S, 0, S, "#4a4258", "#1b1726"), g).convert("RGBA")
    rim = ImageChops.subtract(m, ImageChops.offset(m, -1, -2))
    card.alpha_composite(tint(rim.point(lambda v: int(v * 0.6)), (255, 236, 220)))
    card.putalpha(m)
    out.alpha_composite(card)
    return out


def cream_glyphs(S, name, px, chars, g):
    """Numerals cut from cream card, each with its cut edge and its own drop shadow."""
    f = font("Fraunces", px * 3, wght=700, soft=100, opsz=72)
    _, t, _, b = f.getbbox("0123456789")
    cap = (b - t) / 3
    pad, top = round(S * 0.016), round(S * 0.02)
    Hh = int(cap + top * 2 + S * 0.035)
    imgs, rows = {}, []
    for n, ch in enumerate(chars):
        W = round(f.getlength(ch) / 3) + pad * 2
        big = Image.new("L", (W * 3, Hh * 3), 0)
        ImageDraw.Draw(big).text((pad * 3, top * 3 - t), ch, font=f, fill=255)
        m = big.resize((W, Hh), Image.LANCZOS)
        out = Image.new("RGBA", (W, Hh), (0, 0, 0, 0))
        sm = ImageChops.offset(m, 4, 6).filter(ImageFilter.GaussianBlur(3.5 * S / 438)).point(lambda v: int(v * 0.68))
        near = ImageChops.offset(m, 2, 2).filter(ImageFilter.GaussianBlur(1)).point(lambda v: int(v * 0.45))
        out.alpha_composite(tint(ImageChops.lighter(sm, near), (28, 12, 44)))
        body = papered(vgrad(W, Hh, top, int(top + cap), "#fffaec", "#f6e4c6"), g.crop((n * 17, 40, n * 17 + W, 40 + Hh))).convert("RGBA")
        low = ImageChops.subtract(m, ImageChops.offset(m, -1, -2))
        body.alpha_composite(tint(low.point(lambda v: int(v * 0.7)), (176, 136, 110)))
        hi = ImageChops.subtract(m, ImageChops.offset(m, 1, 2))
        body.alpha_composite(tint(hi, (255, 255, 255)))
        body.putalpha(m)
        out.alpha_composite(body)
        key = f"{name}_{ord(ch):x}"
        imgs[key] = out
        rows.append(f'<Character name="{ch}" resource="{key}" width="{W}" height="{Hh}"/>')
    return imgs, f'<BitmapFont name="{name}">' + "".join(rows) + "</BitmapFont>", Hh, top, cap


def alpha_t(res, S, expr):
    return full_image(res, S, f'<Transform target="alpha" value="{xml_escape(expr)}"/>')


def date_glyphs(S, name, px, g):
    """The date in the same cream card and face as the time, on one short shadow."""
    f = font("Fraunces", px * 3, wght=700, soft=100, opsz=24)
    _, t, _, b = f.getbbox("H")
    cap = (b - t) / 3
    top, Hh = 6, int(cap + 17)
    imgs, rows = {}, []
    for ch in sorted(set("MonTueWedThuFriSatSun0123456789 ")):
        W = max(1, round(f.getlength(ch) / 3))
        big = Image.new("L", ((W + 4) * 3, Hh * 3), 0)
        ImageDraw.Draw(big).text((6, top * 3 - t), ch, font=f, fill=255)
        m = big.resize((W + 4, Hh), Image.LANCZOS).crop((1, 0, W + 3, Hh))
        W = m.width
        out = Image.new("RGBA", (W, Hh), (0, 0, 0, 0))
        sm = ImageChops.offset(m, 1, 2).filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: int(v * 0.8))
        out.alpha_composite(tint(sm, (20, 10, 34)))
        body = vgrad(W, Hh, top, int(top + cap), "#fffaec", "#f6e4c6").convert("RGBA")
        body.putalpha(m)
        out.alpha_composite(body)
        key = f"{name}_{ord(ch):x}"
        imgs[key] = out
        rows.append(f'<Character name="{ch}" resource="{key}" width="{W}" height="{Hh}"/>')
    return imgs, f'<BitmapFont name="{name}">' + "".join(rows) + "</BitmapFont>", Hh, top, cap


def lowered(im, level, floor=0):
    """A whole cut-out with the light turned down; its shape (alpha) is untouched.
    `floor` is taken off every value, so the card's own soft shadow goes to black."""
    out = im.convert("RGB").point([max(0, round(v * level) - floor) for v in range(256)] * 3).convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


def lamp(S, cx, cy, rx, ry):
    """A smooth pool of light (L) that reaches zero at its ellipse."""
    n = S // 3
    m = Image.new("L", (n, n), 0)
    px = m.load()
    for y in range(n):
        for x in range(n):
            r = math.hypot(((x + 0.5) / n - cx) / rx, ((y + 0.5) / n - cy) / ry)
            if r < 1:
                px[x, y] = round(255 * (1 - r * r) ** 2)
    return m.resize((S, S), Image.BICUBIC)


def night_box(S, key, ms, g):
    """Always-on: the same paper sheets in their own colours, lit by a low lamp between them; the outer ones sink to black."""
    top, hor, far, mid, lake, near, front = [hexrgb(c) for c in PALETTES[key]]
    warm = tuple(int(a * 0.45 + b * 0.55) for a, b in zip(hor, (255, 178, 104)))
    black = Image.new("RGB", (S, S), (0, 0, 0))

    def dim(c, f):
        return tuple(int(v * f) for v in c)

    def lit(colour, field, amount):
        return Image.composite(Image.new("RGB", (S, S), colour), black, field.point(lambda v: int(v * amount)))

    # the light behind the far peaks, low in the box
    out = lit(warm, lamp(S, 0.5, 0.585, 0.45, 0.155), 0.25)
    layers = [(ms[0], far, 0.09, 0.27, 0.0), (ms[1], mid, 0.09, 0.23, 0.0), (ms[2], lake, 0.04, 0.14, 0.19),
              (ms[3], near, 0.18, 0.36, 0.0), (ms[4], front, 0.16, 0.20, 0.0)]
    pool = lamp(S, 0.5, 0.66, 0.66, 0.34)
    glow = lamp(S, 0.5, 0.71, 0.30, 0.10)
    for i, (m, col, base, edge, shine) in enumerate(layers):
        # its shadow on whatever lies behind
        cast = ImageChops.offset(m, 3, 7).filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.8))
        out.paste(black, (0, 0), cast)
        body = lit(dim(col, 1.0), pool, base)
        # light catching the sheet's upper edge and soaking down into the paper
        spill = ImageChops.subtract(m, ImageChops.offset(m, 2, 13).filter(ImageFilter.GaussianBlur(6)))
        body = ImageChops.add(body, lit(col, ImageChops.multiply(spill, pool), edge))
        if i > 2:  # the pines turn their inner faces to the lamp
            side = Image.new("L", (S, S), 0)
            for half, dx in ((0, -9), (1, 9)):
                flank = ImageChops.subtract(m, ImageChops.offset(m, dx, 3).filter(ImageFilter.GaussianBlur(3)))
                box = (half * S // 2, 0, (half + 1) * S // 2, S)
                side.paste(flank.crop(box), box)
            body = ImageChops.add(body, lit(col, ImageChops.multiply(side, pool), edge * 1.3))
        if shine:  # the second light: the lake between the hills
            body = ImageChops.add(body, lit(warm, glow, shine))
        out.paste(body, (0, 0), m)
        if shine:
            sl = Image.new("L", (S * 3, S * 3), 0)
            d = ImageDraw.Draw(sl)
            for x, y, w in ((0.36, 0.69, 0.11), (0.52, 0.708, 0.17), (0.45, 0.73, 0.09), (0.62, 0.732, 0.07),
                            (0.53, 0.752, 0.11), (0.6, 0.684, 0.06)):
                d.rounded_rectangle([(x - w / 2) * S * 3, y * S * 3, (x + w / 2) * S * 3, (y * S + 3) * 3], radius=6, fill=110)
            out.paste(Image.new("RGB", (S, S), warm), (0, 0), ImageChops.multiply(sl.resize((S, S), Image.LANCZOS), m))
    out = papered(out, g.point(lambda v: 128 + (v - 128) // 3))
    # take a small floor off the smooth light and dither, so it ends in true black without an edge
    rnd = random.Random(7)
    noise = Image.frombytes("L", (S, S), rnd.randbytes(S * S)).point(lambda v: v * 4 // 256)
    fall = lamp(S, 0.5, 0.64, 0.68, 0.52).point(lambda v: min(255, int(v * 1.5)))
    out = ImageChops.multiply(out, Image.merge("RGB", [fall] * 3))
    out = ImageChops.add(out, Image.merge("RGB", [noise] * 3))
    gain = {"dawn": 0.64, "day": 0.64, "dusk": 0.78, "night": 1.12}[key]
    return out.point([max(0, round(v * gain) - 10) for v in range(256)] * 3)


def build(S):
    k = S / 438
    g = grain((S, S), 12)
    ms = masks(S)
    imgs = {}
    for key in PALETTES:
        sky, land = scene_art(S, key, ms, g)
        imgs[f"sky_{key}"], imgs[f"land_{key}"] = sky, land
    imgs["sun"] = disc(S, 24 * k, "#ffe9a8", "#ffb865", g)
    imgs["moon"] = disc(S, 23 * k, "#fbf6e4", "#d9d3e8", g, crescent=True, craters=True)
    imgs["frame"] = frame(S, g)

    # stacking order night-last: each new sheet fades in over (or night fades off) the one below
    fades = {
        "dawn": f"({H} >= 5 && {H} < 9) ? 255 : 0",
        "day": f"({H} >= 8 && {H} < 18) ? clamp(({H} - 8) * 255, 0, 255) : 0",
        "dusk": f"({H} >= 17 && {H} < 20) ? clamp(({H} - 17) * 255, 0, 255) : 0",
        "night": f"{H} < 5 ? 255 : ({H} < 6 ? clamp((6 - {H}) * 255, 0, 255) : clamp(({H} - 19) * 255, 0, 255))",
    }

    def layers(prefix):
        return [alpha_t(f"{prefix}_{key}", S, fades[key]) for key in ("dawn", "day", "dusk", "night")]

    def traveller(res, u, visible):
        im = imgs[res]
        x0, y0 = round(S / 2 - im.width / 2), round(S * 0.222 - im.height / 2)
        x = f"0 - {round(S * 0.29)} * cos(3.14159 * {u})"
        y = f"0 - {round(S * 0.095)} * sin(3.14159 * {u})"
        return (f'<Group name="{res}_path" x="0" y="0" width="{S}" height="{S}">'
                f'<Transform target="x" value="{xml_escape(x)}"/><Transform target="y" value="{xml_escape(y)}"/>'
                + part_image(res, x0, y0, im.width, im.height, inner=f'<Transform target="alpha" value="{xml_escape(visible)}"/>')
                + '</Group>')

    sun_u = f"clamp(({H} - 6) / 13, 0, 1)"
    moon_u = f"((({H} + 5) % 24) / 11)"  # 0 at 19:00, 1 at 06:00
    sun_a = f"({H} >= 6 && {H} < 19) ? clamp(min(({H} - 6) * 510, (19 - {H}) * 510), 0, 255) : 0"
    moon_a = f"{H} >= 19 ? clamp(({H} - 19) * 510, 0, 255) : ({H} < 6 ? clamp((6 - {H}) * 510, 0, 255) : 0)"

    px = round(S * 0.248)
    glyphs, gx, gh, top, cap = cream_glyphs(S, "pc", px, "0123456789:", g)
    imgs.update(glyphs)
    ty = round(S * 0.385 - cap / 2 - top)

    # always-on: the same box by lamplight, the same numerals turned down
    for key in PALETTES:
        imgs[f"aod_{key}"] = night_box(S, key, ms, g)
    imgs["sun_low"] = lowered(disc(S, 24 * k, "#ffe9a8", "#ffb865", g, halo_a=0.16), 0.55, 14)
    imgs["moon_low"] = lowered(disc(S, 23 * k, "#fbf6e4", "#d9d3e8", g, crescent=True, craters=True, halo_a=0.16), 0.6, 14)
    arows = []
    for ch in "0123456789:":
        lit_glyph = imgs[f"pc_{ord(ch):x}"]
        imgs[f"pa_{ord(ch):x}"] = lowered(lit_glyph, 0.82, 30)
        arows.append(f'<Character name="{ch}" resource="pa_{ord(ch):x}" width="{lit_glyph.width}" height="{gh}"/>')
    ax = '<BitmapFont name="pa">' + "".join(arows) + "</BitmapFont>"
    dglyphs, dx, dh, dtop, dcap = date_glyphs(S, "pd", round(S * 0.058), g)
    imgs.update(dglyphs)
    arows = []
    for key in [k_ for k_ in list(imgs) if k_.startswith("pd_")]:
        ch = chr(int(key[3:], 16))
        imgs["pe_" + key[3:]] = lowered(imgs[key], 0.68, 22)
        arows.append(f'<Character name="{ch}" resource="pe_{key[3:]}" width="{imgs[key].width}" height="{dh}"/>')
    dax = '<BitmapFont name="pe">' + "".join(arows) + "</BitmapFont>"

    date = ("%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"])
    dy = round(S * 0.816 - dtop - dcap / 2)
    scene = "\n    ".join([
        group("active", S, [
            *layers("sky"),
            traveller("sun", sun_u, sun_a),
            traveller("moon", moon_u, moon_a),
            *layers("land"),
            full_image("frame", S),
            time_text("h:mm", 0, ty, S, gh, "pc", gh),
            text(0, dy, S, dh, *date, size=dh, family="pd", bitmap=True),
        ], "active"),
        group("ambient", S, [
            *layers("aod"),
            traveller("sun_low", sun_u, sun_a),
            traveller("moon_low", moon_u, moon_a),
            time_text("h:mm", 0, ty, S, gh, "pa", gh),
            text(0, dy, S, dh, *date, size=dh, family="pe", bitmap=True),
        ], "ambient"),
    ])

    pre = imgs["sky_dusk"].convert("RGBA")
    sun = imgs["sun"]
    pre.alpha_composite(sun, (round(S * 0.76 - sun.width / 2), round(S * 0.19 - sun.height / 2)))
    pre.alpha_composite(imgs["land_dusk"])
    pre.alpha_composite(imgs["frame"])
    s = "10:08"
    x = (S - sum(imgs[f"pc_{ord(ch):x}"].width for ch in s)) // 2
    for ch in s:
        gl = imgs[f"pc_{ord(ch):x}"]
        pre.alpha_composite(gl, (x, ty))
        x += gl.width
    s = "Fri 18"
    x = (S - sum(imgs[f"pd_{ord(ch):x}"].width for ch in s)) // 2
    for ch in s:
        gl = imgs[f"pd_{ord(ch):x}"]
        pre.alpha_composite(gl, (x, dy))
        x += gl.width
    return {"images": imgs, "scene": scene, "bitmap_fonts": "\n    ".join([gx, ax, dx, dax]), "preview": pre.convert("RGB")}
