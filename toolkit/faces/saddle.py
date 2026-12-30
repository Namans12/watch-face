"""Saddle: a full-grain leather dial (Cognac, Black or Racing green) worked like good harness:
a padded centre patch, rows of slanted contrast stitching, numerals pressed into the hide, domed
brass rivets for the other hours, a brass-framed date and brass hands inlaid with leather."""
from faces.lib import *
from faces.guilloche import silhouette_shadow, metal_cap, tinted, shadow_part, shadow_second, night_hand

NAME = "Saddle"
CLOCK = "ANALOG"

# leather, thread, pressed numerals, hand inlay
THEMES = [
    ("Cognac", ["#b4652d", "#f6e6c0", "#341503", "#5a2a10"]),
    ("Black", ["#37332f", "#d98f48", "#dfc084", "#b8692f"]),
    ("Racing green", ["#1e5a43", "#eaddb6", "#e2c686", "#bd7a40"]),
]

K = 4
BRASS = [(0, "#3a2809"), (0.3, "#76581f"), (0.55, "#b99245"), (0.78, "#e6c77f"), (1, "#fff3cc")]
PATCH_R = 0.212
NUM_R = 0.322


def _brass(v):
    return tuple(int(x) for x in ramp(BRASS, v)) + (255,)


def date_centre(S):
    return round(S / 2) + round(S * 0.308), round(S / 2)


def _new(S, mode="RGBA"):
    im = Image.new(mode, (S * K, S * K), 0 if mode == "L" else (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def _E(x, y, r):
    return [(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K]


# ------------------------------------------------------------------------------------ hide

def grain(S, cell=5.3, seed=3):
    """Greyscale full-grain hide: small soft pebbles of uneven size, shallow creases and fine pores,
    lit from the upper left."""
    rnd = random.Random(seed)
    cell *= S / 438
    n = int(S / cell) + 8
    pts = [[((i - 3 + rnd.uniform(0.05, 0.95)) * cell, (j - 3 + rnd.uniform(0.05, 0.95)) * cell, rnd.uniform(-1, 1)) for i in range(n)]
           for j in range(n)]

    def noise(res, lo=0, hi=255):
        m = Image.new("L", (res, res))
        m.putdata([rnd.randrange(lo, hi + 1) for _ in range(res * res)])
        return m.resize((S, S), Image.BICUBIC)
    # a slow warp stretches the grain here and squeezes it there; a quick one roughens each pebble
    wx, wy = noise(int(S / 24)).tobytes(), noise(int(S / 24)).tobytes()
    ux, uy = noise(int(S / 5)).tobytes(), noise(int(S / 5)).tobytes()
    height, tone = bytearray(S * S), bytearray(S * S)
    for y in range(S):
        row = y * S
        for x in range(S):
            i = row + x
            px = x + (wx[i] - 128) * 0.040 + (ux[i] - 128) * 0.010
            py = y + (wy[i] - 128) * 0.040 + (uy[i] - 128) * 0.010
            gx, gy = int(px / cell) + 3, int(py / cell) + 3
            f1 = f2 = 1e9
            t = 0.0
            for j in (gy - 1, gy, gy + 1):
                line = pts[j]
                for qx, qy, qt in (line[gx - 1], line[gx], line[gx + 1]):
                    d = (px - qx) * (px - qx) + (py - qy) * (py - qy)
                    if d < f1:
                        f1, f2, t = d, f1, qt
                    elif d < f2:
                        f2 = d
            v = (f2 ** 0.5 - f1 ** 0.5) / (cell * 0.62)
            v = 1.0 if v > 1 else v
            dome = 1.0 - f1 / (cell * cell)
            height[i] = int(255 * (0.55 * v * (2 - v) + 0.45 * (dome if dome > 0 else 0)))
            tone[i] = int(128 + 5 * t)
    h = Image.frombytes("L", (S, S), bytes(height)).filter(ImageFilter.GaussianBlur(0.8))
    lit = ImageChops.subtract(h, ImageChops.offset(h, 1, 1))
    dim = ImageChops.subtract(ImageChops.offset(h, 1, 1), h)
    g = h.point(lambda v: 199 + v * 18 // 255)
    g = ImageChops.add(g, lit.point(lambda v: v * 30 // 100))
    g = ImageChops.subtract(g, dim.point(lambda v: v * 30 // 100))
    g = ImageChops.add(g, Image.frombytes("L", (S, S), bytes(tone)).filter(ImageFilter.GaussianBlur(0.7)), 1.0, -128)
    g = ImageChops.add(g, noise(14, 114, 142), 1.0, -128)      # the hide's slow colour mottling
    g = ImageChops.add(g, noise(S // 2, 123, 133), 1.0, -128)  # tooth
    pores = Image.new("L", (S * 2, S * 2), 0)
    d = ImageDraw.Draw(pores)
    for _ in range(900):
        x, y = rnd.uniform(0, S * 2), rnd.uniform(0, S * 2)
        r = rnd.uniform(0.7, 1.4)
        d.ellipse((x - r, y - r, x + r, y + r), fill=rnd.randrange(16, 34))
    return ImageChops.subtract(g, pores.resize((S, S), Image.LANCZOS))


def burnish(S):
    """Multiplier: the hide darkened by handling towards the case and along both seams."""
    c = S / 2
    n = 219
    z = S / n

    def v(x, y):
        r = math.hypot((x + 0.5) * z - c, (y + 0.5) * z - c) / S
        k = 1.0 - 0.45 * max(0.0, min(1.0, (r - 0.24) / 0.23)) ** 1.8
        for seam, depth in ((0.428, 0.17), (0.176, 0.13)):
            k *= 1.0 - depth * math.exp(-((r - seam) / 0.022) ** 2)
        return int(255 * k)
    m = Image.new("L", (n, n))
    m.putdata([v(x, y) for y in range(n) for x in range(n)])
    return m.resize((S, S), Image.BICUBIC)


def hide(S):
    """The whole dial: grain, burnished (darker) edges and the calmer padded patch in the middle."""
    c = S / 2
    g = grain(S)
    calm = Image.blend(g, Image.new("L", g.size, 209), 0.30)
    pm, d = _new(S, "L")
    d.ellipse(_E(c, c, S * PATCH_R), fill=255)
    g.paste(calm, (0, 0), pm.resize((S, S), Image.LANCZOS))
    g = ImageChops.multiply(g, burnish(S))
    return g.convert("RGBA")


def relief(S):
    """Fixed light and shade over the hide: the soft sheen, the padded patch and the channels the
    stitching sits in."""
    c = S / 2
    out = Image.new("RGBA", (S, S), (255, 238, 214, 0))
    sheen = Image.new("L", (110, 110))
    sheen.putdata([int(34 * math.exp(-((x - 36) ** 2 + (y - 30) ** 2) / 620)) for y in range(110) for x in range(110)])
    out.putalpha(sheen.resize((S, S), Image.BICUBIC))
    R = S * PATCH_R
    disc, d = _new(S, "L")
    d.ellipse(_E(c, c, R), fill=255)

    def shade(mask, col, amt):
        lay = Image.new("RGBA", (S, S), col + (0,))
        lay.putalpha(mask.resize((S, S), Image.LANCZOS).point(lambda v: v * amt // 255))
        out.alpha_composite(lay)
    cast = ImageChops.subtract(ImageChops.offset(disc, 4 * K, 6 * K).filter(ImageFilter.GaussianBlur(4 * K)), disc)
    shade(cast, (0, 0, 0), 185)
    lip = ImageChops.multiply(ImageChops.subtract(disc, ImageChops.offset(disc, 4 * K, 4 * K)).filter(ImageFilter.GaussianBlur(2 * K)), disc)
    shade(lip, (255, 228, 190), 105)
    under = ImageChops.multiply(ImageChops.subtract(disc, ImageChops.offset(disc, -4 * K, -4 * K)).filter(ImageFilter.GaussianBlur(2 * K)), disc)
    shade(under, (0, 0, 0), 130)
    edge, d = _new(S, "L")
    d.ellipse(_E(c, c, R + 1.0), outline=255, width=round(1.4 * K))
    shade(edge, (10, 4, 0), 170)
    for r in (S * 0.176, S * 0.428):  # creased stitch channels
        for dr, col, amt, w in ((0.0, (0, 0, 0), 80, 7.0), (4.6, (255, 232, 200), 52, 1.2), (-4.6, (0, 0, 0), 90, 1.2)):
            m, d = _new(S, "L")
            d.ellipse(_E(c, c, r + dr), outline=255, width=round(w * K))
            shade(m.filter(ImageFilter.GaussianBlur((1.4 if w > 3 else 0.3) * K)), col, amt)
    return circle_clip(out)


# ------------------------------------------------------------------------------------ stitching

def stitches(S):
    """(shadow and needle holes, greyscale thread to be tinted)."""
    c = S / 2
    low, dl = _new(S)
    th, dt = _new(S)

    def capsule(d, a, b, w, fill):
        d.line([a[0] * K, a[1] * K, b[0] * K, b[1] * K], fill=fill, width=round(w * K))
        for x, y in (a, b):
            d.ellipse(_E(x, y, w / 2), fill=fill)
    for r, n, w in ((S * 0.428, 64, 3.4), (S * 0.176, 30, 3.0)):
        step = 360 / n
        for i in range(n):
            a = polar(c, c, r - 1.7, i * step + step * 0.14)
            b = polar(c, c, r + 1.7, i * step + step * 0.72)
            for p in (a, b):
                dl.ellipse(_E(p[0], p[1], w * 0.66), fill=(16, 7, 2, 210))
            capsule(dl, (a[0] + 1.3, a[1] + 1.9), (b[0] + 1.3, b[1] + 1.9), w, (0, 0, 0, 125))
            capsule(dt, a, b, w, (178, 178, 178, 255))
            capsule(dt, (a[0] - 0.35, a[1] - 0.45), (b[0] - 0.35, b[1] - 0.45), w * 0.66, (240, 240, 240, 255))
            capsule(dt, (lerp(a[0], b[0], 0.2) - 0.55, lerp(a[1], b[1], 0.2) - 0.7), (lerp(a[0], b[0], 0.8) - 0.55, lerp(a[1], b[1], 0.8) - 0.7), w * 0.26, (255, 255, 255, 255))
    return low.resize((S, S), Image.LANCZOS), th.resize((S, S), Image.LANCZOS)


# ------------------------------------------------------------------------------------ numerals

def numeral_mask(S):
    m, d = _new(S, "L")
    c = S / 2
    f = font("Fraunces", S * 0.142 * K, wght=680, opsz=72, soft=40)
    for t, ang in (("12", 0), ("6", 180), ("9", 270)):
        x, y = polar(c, c, S * NUM_R, ang)
        l, tp, r, b = d.textbbox((0, 0), t, font=f)
        d.text((x * K - (l + r) / 2, y * K - (tp + b) / 2), t, font=f, fill=255)
    return m


def pressed(S, mask):
    """(greyscale floor to be tinted, fixed bevel light) for figures stamped into the hide."""
    floor = Image.new("RGBA", mask.size, (255, 255, 255, 0))
    floor.putalpha(mask)

    def layer(a, col, amt):
        im = Image.new("RGBA", mask.size, col + (0,))
        im.putalpha(a.point(lambda v: v * amt // 255))
        return im
    soft = ImageFilter.GaussianBlur(0.7 * K)
    bev = Image.new("RGBA", mask.size, (0, 0, 0, 0))
    # the hide rolls down into the letter: shade along its upper-left wall
    inner = ImageChops.multiply(ImageChops.subtract(mask, ImageChops.offset(mask, round(2.2 * K), round(2.2 * K))).filter(soft), mask)
    bev.alpha_composite(layer(inner, (0, 0, 0), 190))
    foot = ImageChops.multiply(ImageChops.subtract(mask, ImageChops.offset(mask, -K, -K)).filter(soft), mask)
    bev.alpha_composite(layer(foot, (255, 236, 205), 90))
    # outside: the lower-right lip catches the light, the upper-left one falls away
    lip = ImageChops.subtract(ImageChops.offset(mask, round(1.8 * K), round(2.0 * K)), mask)
    bev.alpha_composite(layer(lip.filter(ImageFilter.GaussianBlur(0.4 * K)), (255, 226, 190), 150))
    brow = ImageChops.subtract(ImageChops.offset(mask, -round(1.6 * K), -round(1.8 * K)), mask)
    bev.alpha_composite(layer(brow.filter(soft), (0, 0, 0), 170))
    return floor.resize((S, S), Image.LANCZOS), bev.resize((S, S), Image.LANCZOS)


# ------------------------------------------------------------------------------------ brass

def rivets(S):
    c = S / 2
    im, d = _new(S)
    for h in (1, 2, 4, 5, 7, 8, 10, 11):
        x, y = polar(c, c, S * 0.356, h * 30)
        d.ellipse(_E(x + 1.8, y + 2.8, 8.0), fill=(0, 0, 0, 90))
        d.ellipse(_E(x + 0.8, y + 1.2, 8.2), fill=(20, 9, 2, 150))
        for r, v, o in ((7.4, 0.30, 0), (6.8, 0.66, -0.25), (5.4, 0.36, 0.2)):
            d.ellipse(_E(x + o, y + o, r), fill=_brass(v))
        for i in range(10):
            t = i / 9
            d.ellipse(_E(x - 1.5 * t, y - 1.7 * t, 4.8 * (1 - 0.82 * t)), fill=_brass(0.42 + 0.58 * t ** 1.3))
    return im.resize((S, S), Image.LANCZOS)


def bezel(S):
    """A turned brass case: a brushed flat between two polished chamfers."""
    c = S / 2
    im, d = _new(S)
    rnd = random.Random(21)

    def ring(r0, r1, base, amp, brushed=0.0):
        bands = max(4, int((r1 - r0) * 2))
        streak = [rnd.uniform(-brushed, brushed) for _ in range(bands)]
        for i in range(240):
            a = i * 1.5
            lam = math.cos(math.radians(a + 40))
            two = math.cos(math.radians(2 * (a + 40)))
            for q in range(bands):
                f = (q + 0.5) / bands
                v = base + 0.18 * math.sin(f * math.pi) + amp * lam * (f - 0.5) * 2 + 0.13 * two + 0.09 * lam + streak[q]
                ra, rb = r0 + (r1 - r0) * q / bands, r0 + (r1 - r0) * (q + 1) / bands + 0.3
                pts = [polar(c, c, ra, a), polar(c, c, rb, a), polar(c, c, rb, a + 1.9), polar(c, c, ra, a + 1.9)]
                d.polygon([(x * K, y * K) for x, y in pts], fill=_brass(v))
    ring(S * 0.4550, S * 0.4660, 0.46, -0.36)
    ring(S * 0.4660, S * 0.4880, 0.48, 0.0, 0.11)
    ring(S * 0.4880, S * 0.5000, 0.56, 0.32)
    for r, w in ((0.4550, 1.6), (0.4662, 0.9), (0.4880, 0.9)):
        d.ellipse(_E(c, c, S * r), outline=(44, 28, 6, 255), width=round(w * K))
    out = im.resize((S, S), Image.LANCZOS)
    M, d2 = _new(S, "L")
    d2.ellipse(_E(c, c, S * 0.4555), fill=255)
    cast = ImageChops.multiply(ImageChops.subtract(M, ImageChops.offset(M, 5 * K, 8 * K)).filter(ImageFilter.GaussianBlur(4 * K)), M)
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh.putalpha(cast.resize((S, S), Image.LANCZOS).point(lambda v: min(255, v * 2) * 190 // 255))
    sh.alpha_composite(out)
    return sh


def date_frame(S):
    x, y = date_centre(S)
    im, d = _new(S)
    w, h = 42, 33

    def box(g, dx=0.0, dy=0.0):
        return [(x - w / 2 - g + dx) * K, (y - h / 2 - g + dy) * K, (x + w / 2 + g + dx) * K, (y + h / 2 + g + dy) * K]
    d.rounded_rectangle(box(6, 2, 3), radius=10 * K, fill=(0, 0, 0, 105))
    d.rounded_rectangle(box(6), radius=10 * K, fill=_brass(0.30))
    d.rounded_rectangle(box(5.3, -0.5, -0.6), radius=9.4 * K, fill=_brass(0.92))
    d.rounded_rectangle(box(4.4, 0.3, 0.3), radius=8.5 * K, fill=_brass(0.63))
    d.rounded_rectangle(box(1.4), radius=6 * K, fill=_brass(0.92))
    d.rounded_rectangle(box(0.8, -0.6, -0.7), radius=5.5 * K, fill=_brass(0.18))
    d.rounded_rectangle(box(0), radius=5 * K, fill=(244, 232, 205, 255))
    d.line([(x - w / 2 + 3) * K, (y - h / 2 + 1.0) * K, (x + w / 2 - 3) * K, (y - h / 2 + 1.0) * K], fill=(120, 92, 56, 190), width=round(2 * K))
    return im.resize((S, S), Image.LANCZOS)


# ------------------------------------------------------------------------------------ hands

HANDS = {  # (r / S, half width) from tip to tail; inlay: the leather let into it
    "hour": ([(0.262, 0), (0.228, 8.6), (0.040, 6.2), (-0.030, 4.0), (-0.064, 6.4), (-0.080, 0)],
             [(0.232, 0), (0.214, 4.6), (0.066, 3.1), (0.054, 0)]),
    "minute": ([(0.402, 0), (0.368, 6.6), (0.040, 4.8), (-0.030, 3.4), (-0.076, 5.6), (-0.094, 0)],
               [(0.372, 0), (0.352, 3.3), (0.070, 2.2), (0.058, 0)]),
}


def _profile(S, pts):
    c = S / 2
    return [(c + hw, c - r * S) for r, hw in pts] + [(c - hw, c - r * S) for r, hw in pts[::-1]]


def hand(S, key):
    """(brass body, greyscale leather inlay to be tinted)."""
    out_, in_ = HANDS[key]
    c = S / 2
    q = lambda pts: [(x * K, y * K) for x, y in _profile(S, pts)]
    m, d = _new(S, "L")
    d.polygon(q(out_), fill=255)
    body = Image.new("RGBA", m.size, (34, 20, 4, 0))
    body.putalpha(m.filter(ImageFilter.MaxFilter(2 * round(0.9 * K) + 1)).point(lambda v: v * 230 // 255))
    face = Image.new("RGBA", m.size, _brass(0.84))
    ImageDraw.Draw(face).rectangle([c * K, 0, S * K, S * K], fill=_brass(0.63))
    face.paste(_brass(1.0), (0, 0), ImageChops.subtract(m, ImageChops.offset(m, K, K)))
    face.paste(_brass(0.36), (0, 0), ImageChops.subtract(m, ImageChops.offset(m, -K, -K)))
    face.putalpha(m)
    body.alpha_composite(face)
    ImageDraw.Draw(body).line(q(in_) + q(in_)[:1], fill=_brass(0.22), width=round(1.6 * K), joint="curve")
    mi, d = _new(S, "L")
    d.polygon(q(in_), fill=255)
    inlay = Image.new("L", m.size, 238)
    ImageDraw.Draw(inlay).rectangle([c * K, 0, S * K, S * K], fill=196)
    inlay.paste(130, (0, 0), ImageChops.subtract(mi, ImageChops.offset(mi, round(1.2 * K), round(1.2 * K))))
    inlay = Image.merge("RGBA", (inlay, inlay, inlay, mi))
    return body.resize((S, S), Image.LANCZOS), inlay.resize((S, S), Image.LANCZOS)


def needle(S, col, eye_col):
    """Seconds: a saddler's needle, its eye at the tail."""
    c = round(S / 2)
    tip, tail = round(c - S * 0.415), round(c + S * 0.070)
    ey = round(c + S * 0.098)
    return (f'<PartDraw x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}'
            f'<Line startX="{c}" startY="{tail}" endX="{c}" endY="{tip}"><Stroke color="{col}" thickness="1.8" cap="ROUND"/></Line>'
            f'<Ellipse x="{c - 4}" y="{tail}" width="8" height="{2 * (ey - tail)}"><Stroke color="{col}" thickness="1.8"/></Ellipse>'
            f'<Line startX="{c}" startY="{tip}" endX="{c}" endY="{tip + round(S * 0.055)}"><Stroke color="{eye_col}" thickness="2.4" cap="ROUND"/></Line>'
            f'</PartDraw>')


# ------------------------------------------------------------------------------------ ambient

def _night_fields(S):
    """(lamp, rim) light maps for always-on: a small pool of light on the middle of the hide, and the
    weight the stitches get round the circle (full at the upper left, gone at the lower right)."""
    c = S / 2
    n = 219
    z = S / n
    lamp, rim = [], []
    for y in range(n):
        for x in range(n):
            dx, dy = (x + 0.5) * z - c, (y + 0.5) * z - c
            r = math.hypot(dx, dy)
            q = math.hypot(dx + S * 0.035, dy + S * 0.045) / (S * 0.272)
            lamp.append(int(255 * max(0.0, 1 - q * q) ** 1.15))
            w = max(0.0, min(1.0, 0.5 + 0.5 * ((-dx - dy) / (max(r, 1) * 1.4142))))
            rim.append(int(255 * (0.04 + 0.96 * w ** 2.2)))

    def up(v):
        m = Image.new("L", (n, n))
        m.putdata(v)
        return m.resize((S, S), Image.BICUBIC)
    return up(lamp), up(rim)


def night_leather(S, leather):
    """The hide by night (greyscale, tinted with the leather): grain and the padded patch in a soft
    pool of light that reaches true black well inside the rim."""
    c = S / 2
    lamp, _ = _night_fields(S)
    g = leather.convert("L").point([max(0, min(255, round(42 + (v - 190) * 1.4))) for v in range(256)])
    disc, d = _new(S, "L")
    d.ellipse(_E(c, c, S * PATCH_R), fill=255)
    cast = ImageChops.subtract(ImageChops.offset(disc, 5 * K, 7 * K).filter(ImageFilter.GaussianBlur(5 * K)), disc)
    g = ImageChops.multiply(g, cast.resize((S, S), Image.LANCZOS).point(lambda v: 255 - v * 200 // 255))
    lip = ImageChops.multiply(ImageChops.subtract(disc, ImageChops.offset(disc, 4 * K, 4 * K)).filter(ImageFilter.GaussianBlur(2 * K)), disc)
    g = ImageChops.add(g, lip.resize((S, S), Image.LANCZOS).point(lambda v: v * 75 // 255))
    g = ImageChops.multiply(g, lamp)
    # a small floor taken off the smooth result, and a light dither, so it dies away without an edge
    rnd = random.Random(8)
    nz = Image.new("L", (S, S))
    nz.putdata([rnd.randrange(0, 3) for _ in range(S * S)])
    g = ImageChops.subtract(ImageChops.add(g, nz), Image.new("L", (S, S), 4))
    return circle_clip(Image.merge("RGB", (g, g, g)).convert("RGBA"))


def night_lip(S):
    """A warm glint on the upper-left edge of the padded patch, so black hide keeps its shape too."""
    c = S / 2
    disc, d = _new(S, "L")
    d.ellipse(_E(c, c, S * PATCH_R), fill=255)
    lip = ImageChops.multiply(ImageChops.subtract(disc, ImageChops.offset(disc, 3 * K, 4 * K)).filter(ImageFilter.GaussianBlur(1.6 * K)), disc)
    out = Image.new("RGBA", (S, S), (255, 222, 180, 0))
    out.putalpha(lip.resize((S, S), Image.LANCZOS).point(lambda v: v * 46 // 255))
    return out


def night_thread(S, thread, peak=0.62):
    """The same stitches, catching the light along the upper left and fading away round the rim."""
    _, rim = _night_fields(S)
    out = thread.copy()
    out.putalpha(ImageChops.multiply(thread.getchannel("A"), rim.point(lambda v: round(v * peak))))
    return out


def night_numerals(S, mask, bevel):
    """The stamped figures, solid, with a warm light falling across each from the upper left."""
    m = mask.resize((S, S), Image.LANCZOS)
    g = Image.new("RGB", (64, 64))
    g.putdata([tuple(int(a + (b - a) * min(1, (x + y) / 110)) for a, b in zip((182, 154, 108), (116, 92, 58)))
               for y in range(64) for x in range(64)])
    out = g.resize((S, S), Image.BICUBIC).convert("RGBA")
    out.putalpha(m)
    shade = bevel.copy()
    shade.putalpha(ImageChops.multiply(shade.getchannel("A"), m).point(lambda v: v * 6 // 10))
    out.alpha_composite(shade)
    return out


def dimmed(im, k):
    """A small solid part turned down as a whole: every pixel by the same factor, alpha kept."""
    out = im.convert("RGB").point([round(v * k) for v in range(256)] * 3).convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


def build(S):
    dx_, dy_ = date_centre(S)
    nm = numeral_mask(S)
    floor, bevel = pressed(S, nm)
    low, thread = stitches(S)
    imgs = {"hide": circle_clip(hide(S)), "relief": relief(S), "holes": low, "thread": thread, "numfloor": floor,
            "numbevel": bevel, "rivets": rivets(S), "bezel": bezel(S), "dframe": date_frame(S),
            "cap": metal_cap(S, S * 0.025, [(0, "#765618"), (0.5, "#dcb766"), (1, "#fff3cc")], rim="#2a1903"),
            "aod_numerals": night_numerals(S, nm, bevel)}
    for key in ("hour", "minute"):
        imgs[key], imgs[key + "_in"] = hand(S, key)
        imgs[key + "_sh"] = silhouette_shadow(imgs[key], 2.8, 165 if key == "hour" else 145)
        imgs[key + "_aod"] = night_hand(imgs[key], lo=70, hi=228, halo=200)
        imgs[key + "_in_aod"] = dimmed(imgs[key + "_in"], 0.5)
    imgs["aod_hide"] = night_leather(S, imgs["hide"])
    imgs["aod_lip"] = night_lip(S)
    imgs["aod_thread"] = night_thread(S, thread)
    imgs["aod_holes"] = night_thread(S, low, 1.0)
    imgs["aod_rivets"] = dimmed(imgs["rivets"], 0.55)
    imgs["aod_dframe"] = dimmed(imgs["dframe"], 0.42)
    imgs["cap_aod"] = night_hand(imgs["cap"], halo=0)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    configs, strings = theme_config(THEMES, label="Leather")
    date = text(dx_ - 21, dy_ - 17, 42, 34, "%s", ["[DAY]"], size=22, color="#35200c", weight="BOLD")
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("hide", S), 0),
            full_image("relief", S),
            full_image("holes", S),
            tinted(full_image("thread", S), 1),
            tinted(full_image("numfloor", S), 2),
            full_image("numbevel", S),
            full_image("rivets", S),
            full_image("bezel", S),
            full_image("dframe", S),
            date,
            shadow_part("hour_sh", S, hour_expr, 4, 6),
            rotating("hour", S, hour_expr),
            tinted(rotating("hour_in", S, hour_expr), 3),
            shadow_part("minute_sh", S, min_expr, 5, 8),
            rotating("minute", S, min_expr),
            tinted(rotating("minute_in", S, min_expr), 3),
            shadow_second(S, S * 0.415, S * 0.095, width=1.8, a=80, dx=5, dy=9),
            needle(S, "#fff0d8a0", cfg(1)),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("aod_hide", S), 0),
            full_image("aod_lip", S),
            full_image("aod_holes", S),
            tinted(full_image("aod_thread", S), 1),
            full_image("aod_numerals", S),
            full_image("aod_rivets", S),
            full_image("aod_dframe", S),
            text(dx_ - 21, dy_ - 17, 42, 34, "%s", ["[DAY]"], size=22, color="#160c03", weight="BOLD"),
            rotating("hour_aod", S, hour_expr),
            tinted(rotating("hour_in_aod", S, hour_expr), 3),
            rotating("minute_aod", S, min_expr),
            tinted(rotating("minute_in_aod", S, min_expr), 3),
            full_image("cap_aod", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("saddle", S, "10:08:32", spec=spec).convert("RGB")
    return spec
