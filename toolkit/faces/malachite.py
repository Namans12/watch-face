"""Malachite: a polished stone dial of botryoidal, concentric swirls (procedural nodules, each
a set of elliptical growth bands that collide in dark seams). A greyscale stone is tinted live
into Malachite, Lapis or Tiger's eye, with a light-tone overlay and mineral glints; the gold
chapter ring, faceted applied indices, dauphine hands and seconds hand are baked in yellow gold."""
from faces.lib import *
from faces.lib import _col
from faces.guilloche import night_hand

NAME = "Malachite"
CLOCK = "ANALOG"

# stone (deep tone), light tone of the bands, glints
THEMES = [
    ("Malachite", ["#2fc27d", "#c4ffdc", "#a5f0c6"]),
    ("Lapis", ["#2f55d6", "#a9c2ff", "#f5cf6a"]),
    ("Tigers Eye", ["#c4821f", "#f4d88c", "#fff0b8"]),
]

LIGHT = (-0.5, -0.62, 0.6)
GOLD = [(0.0, "#2e1d04"), (0.22, "#6e4a10"), (0.42, "#b0821f"), (0.6, "#dcad3b"), (0.8, "#f6d77c"), (1.0, "#fff7d2")]


def _smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


class Noise2:
    def __init__(self, seed, n=64):
        rnd = random.Random(seed)
        self.n = n
        self.t = [[rnd.uniform(-1, 1) for _ in range(n)] for _ in range(n)]

    def __call__(self, x, y):
        n = self.n
        i, j = math.floor(x), math.floor(y)
        fx, fy = x - i, y - j
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        t = self.t
        a, b = t[j % n][i % n], t[j % n][(i + 1) % n]
        c, d = t[(j + 1) % n][i % n], t[(j + 1) % n][(i + 1) % n]
        return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy


def _gold(b):
    r, g, bl = ramp(GOLD, b)
    return (int(r), int(g), int(bl), 255)


def _facet(normal_xy, tilt=0.75):
    n = (normal_xy[0] * tilt, normal_xy[1] * tilt, math.sqrt(1 - tilt * tilt))
    ll = math.sqrt(sum(v * v for v in LIGHT))
    dot = sum(a * b for a, b in zip(n, LIGHT)) / ll
    return max(0.0, min(1.0, 0.5 + 0.62 * dot))


def _shadow(layer, dx, dy, blur, alpha):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, alpha), (dx, dy), layer.getchannel("A"))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    sh.alpha_composite(layer)
    return sh


def _grad_fill(size, y0, y1, fn):
    w, h = size
    col = Image.new("RGBA", (1, h))
    for y in range(h):
        col.putpixel((0, y), fn(max(0.0, min(1.0, (y - y0) / max(1, y1 - y0)))))
    return col.resize((w, h))


def _poly_fill(im, pts, fill_img):
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    im.paste(fill_img, (0, 0), mask)


# ---------------------------------------------------------------- the stone

def stone(S):
    """Returns (greyscale stone, light-band overlay alpha, glint layer alpha), all S x S.
    Nodules: ~20 centres, each with an elliptical growth metric and its own band period; the
    nearest nodule owns a pixel, bands run as slow-rise / abrupt-drop sawtooth rings (the
    banding of real malachite), and where two nodules meet a dark seam forms."""
    c = S / 2
    rnd = random.Random(21)
    nz_a, nz_b, nz_c, nz_g = Noise2(1), Noise2(2), Noise2(3), Noise2(4)
    cen = []
    tries = 0
    while len(cen) < 20 and tries < 4000:
        tries += 1
        x, y = rnd.uniform(-0.1, 1.1) * S, rnd.uniform(-0.1, 1.1) * S
        if all(math.hypot(x - a[0], y - a[1]) > S * 0.13 for a in cen):
            th = rnd.uniform(0, math.pi)
            cen.append((x, y, math.cos(th), math.sin(th), rnd.uniform(0.7, 1.45), rnd.uniform(10.0, 16.0), rnd.uniform(0.82, 1.0),
                        rnd.uniform(0.0, 1.0), rnd.uniform(0.8, 1.2)))
    LX, LY = 0.30 * S, 0.22 * S
    base = Image.new("L", (S, S))
    lite = Image.new("L", (S, S))
    glint = Image.new("L", (S, S))
    bp, lp, gp = base.load(), lite.load(), glint.load()
    for y in range(S):
        for x in range(S):
            wx = x + 11 * nz_a(x / 55, y / 55) + 3 * nz_b(x / 18, y / 18)
            wy = y + 11 * nz_a(x / 55 + 5.5, y / 55 + 1.7) + 3 * nz_b(x / 18 + 3.1, y / 18 + 7.7)
            m1 = m2 = 1e18
            bi = None
            for cc in cen:
                dx, dy = wx - cc[0], wy - cc[1]
                d = math.hypot(dx, dy) / cc[8]
                if d < m1:
                    m2 = m1
                    m1, bi = d, cc
                elif d < m2:
                    m2 = d
            cx_, cy_, ca, sa, asp, per, bright, off, _ = bi
            dx, dy = wx - cx_, wy - cy_
            u = (dx * ca + dy * sa) * asp
            v = (-dx * sa + dy * ca) / asp
            d = math.hypot(u, v) + 4 * nz_c(x / 24, y / 24)
            ph = d / per + off + 0.35 * nz_b(x / 40 + 9, y / 40 + 2)
            fr = ph - math.floor(ph)
            saw = fr ** 1.7
            drop = _smooth(0.0, 0.07, fr) * (1 - 0.0)
            band = 0.26 + 0.74 * saw
            band *= 0.5 + 0.5 * drop
            # a fine second ring set inside each band
            band *= 0.93 + 0.07 * math.sin(ph * 6.28 * 3)
            seam = _smooth(0.0, 6.5, m2 - m1)
            val = band * bright * (0.28 + 0.72 * seam)
            # polish: soft vignette, brighter toward the light
            r = math.hypot(x - c, y - c) / c
            val *= 0.94 + 0.2 * math.exp(-(((x - LX) ** 2 + (y - LY) ** 2) / (0.7 * S) ** 2))
            val *= 1 - 0.42 * _smooth(0.6, 1.0, r)
            bp[x, y] = int(max(0, min(255, val * 275)))
            lp[x, y] = int(255 * _smooth(0.52, 0.95, val * 1.05) * 0.78)
            gl = nz_g(x / 2.2, y / 2.2)
            gp[x, y] = int(255 * _smooth(0.86, 0.97, gl) * (0.5 + 0.5 * val)) if val > 0.18 else 0
    base = base.filter(ImageFilter.GaussianBlur(0.7))
    lite = lite.filter(ImageFilter.GaussianBlur(0.8))
    return base.convert("RGB"), lite, glint


def stone_layers(S):
    base, lite, glint = stone(S)
    white = Image.new("RGBA", (S, S), (255, 255, 255, 255))
    lights = white.copy()
    lights.putalpha(lite)
    flecks = white.copy()
    flecks.putalpha(glint)
    return base, lights, flecks


def gloss(S):
    """Fixed crystal reflection: a soft curved sheet of white from the upper left plus a rim lip,
    never tinted, so every colourway keeps the same glassy surface."""
    c = S / 2

    def f(x, y):
        dx, dy = (x - c) / c, (y - c) / c
        p = dx * -0.62 + dy * -0.78
        q = -dx * -0.78 + dy * -0.62
        s = p - (0.30 - 0.34 * q * q)
        a = 0.17 * _smooth(-0.015, 0.02, s) * (0.55 + 0.45 * math.exp(-max(0, s) * 3))
        r = math.hypot(dx, dy)
        a += 0.22 * _smooth(0.93, 0.985, r) * (1 - _smooth(0.985, 1.0, r)) * max(0.0, p)
        return (255 * a,) * 3
    g = field(S, f, dither=0.0)
    out = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    out.putalpha(g.getchannel("R"))
    return out


# ---------------------------------------------------------------- gold parts

def chapter_ring(S):
    """Thin gold chapter ring: a bevelled band (bright outer lip, dark inner shade) with engraved
    minute ticks and five-minute dashes cut into it."""
    c = S / 2
    k = 4
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ro, ri = S * 0.4975, S * 0.4655
    # concentric gradient: bright rim on the outside, deep gold in the groove, bright inner lip
    n = 40
    for i in range(n):
        t = i / (n - 1)
        r = ro - (ro - ri) * t
        b = 0.98 - 0.5 * _smooth(0.0, 0.25, t) + 0.32 * math.exp(-((t - 0.45) / 0.2) ** 2) - 0.34 * _smooth(0.75, 1.0, t)
        d.ellipse([(c - r) * k, (c - r) * k, (c + r) * k, (c + r) * k], fill=_gold(b))
    d.ellipse([(c - ri) * k, (c - ri) * k, (c + ri) * k, (c + ri) * k], fill=(0, 0, 0, 0))
    # engraved ticks (dark cut + thin light edge)
    for m in range(60):
        five = m % 5 == 0
        a0 = ro - (ro - ri) * 0.16
        a1 = ri + (ro - ri) * (0.12 if five else 0.42)
        x0, y0 = polar(c, c, a0, m * 6)
        x1, y1 = polar(c, c, a1, m * 6)
        d.line([x0 * k, y0 * k, x1 * k, y1 * k], fill=(58, 38, 8, 255), width=int((1.5 if five else 0.9) * k))
    out = im.resize((S, S), Image.LANCZOS)
    # light from upper left: modulate brightness around the ring
    px, o = out.load(), out.load()
    for y in range(S):
        for x in range(S):
            r_, g_, b_, a_ = px[x, y]
            if a_:
                ang = math.atan2(y - c, x - c)
                g = 0.78 + 0.34 * math.cos(ang + 2.3)
                px[x, y] = (min(255, int(r_ * g)), min(255, int(g_ * g)), min(255, int(b_ * g)), a_)
    return _shadow(out, 0, 2, 2.0, 120)


def _lozenge(d, S, ang, r0, r1, w):
    """Applied faceted index: an elongated hexagon split along its axis into a lit and a shaded half."""
    c = S / 2
    rad = math.radians(ang)
    ux, uy = math.sin(rad), -math.cos(rad)
    px, py = -uy, ux
    rm = r0 + (r1 - r0) * 0.5

    def pt(r, off):
        return (c + ux * r + px * off, c + uy * r + py * off)
    tip0, tip1 = pt(r0, 0), pt(r1, 0)
    l_m, r_m = pt(rm, w / 2), pt(rm, -w / 2)
    P = lambda *pts: [(x * SS, y * SS) for x, y in pts]
    fl, fr = _facet((px, py)), _facet((-px, -py))
    d.polygon(P(tip0, l_m, tip1), fill=_gold(fl))
    d.polygon(P(tip0, r_m, tip1), fill=_gold(fr * 0.78))
    e = (tip0, l_m, tip1) if fl > fr else (tip0, r_m, tip1)
    d.line(P(*e), fill=_gold(1.0), width=max(1, int(0.9 * SS)))
    d.line(P(tip0, tip1), fill=_gold(0.18 + 0.5 * fl), width=max(1, int(0.6 * SS)))


def indices(S, shade_on=True):
    lay, d = canvas(S)
    for h in range(12):
        long = h % 3 == 0
        _lozenge(d, S, h * 30, S * (0.355 if long else 0.385), S * 0.448, S * (0.028 if long else 0.02))
    out = down(lay, S)
    return _shadow(out, 1, 3, 2.2, 150) if shade_on else out


def dauphine(S, L, w, tail, shoulder=0.2, shade_on=True):
    c = S / 2
    im, d = canvas(S)
    P = lambda *pts: [(x * SS, y * SS) for x, y in pts]
    tip = (c, c - L)
    ls, rs = (c - w / 2, c - L * shoulder), (c + w / 2, c - L * shoulder)
    lt, rt, ct = (c - w * 0.2, c + tail), (c + w * 0.2, c + tail), (c, c + tail)
    y0, y1 = (c - L) * SS, (c + tail) * SS

    def lit(t):
        return _gold(0.84 + 0.12 * math.sin(t * 8 + 0.6) + 0.2 * math.exp(-((t - 0.3) / 0.07) ** 2) - 0.12 * t)

    def shade(t):
        return _gold(0.26 + 0.1 * math.sin(t * 7 + 2.0) + 0.1 * math.exp(-((t - 0.62) / 0.1) ** 2))
    _poly_fill(im, P(tip, ls, lt, ct), _grad_fill(im.size, y0, y1, lit))
    _poly_fill(im, P(tip, rs, rt, ct), _grad_fill(im.size, y0, y1, shade))
    d.line(P(ct, tip, ls, lt), fill=_gold(1.0), width=max(1, int(0.9 * SS)))
    d.line(P(tip, rs, rt), fill=_gold(0.12), width=max(1, int(0.8 * SS)))
    d.line(P((c, c - L * 0.97), (c, c - L * 0.45)), fill=_gold(1.0), width=max(1, int(0.8 * SS)))
    out = down(im, S)
    if not shade_on:
        return out
    ol = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ol.paste((4, 8, 6, 190), (0, 0), out.getchannel("A").filter(ImageFilter.MaxFilter(3)))
    ol.alpha_composite(out)
    return _shadow(ol, 2, 4, 3.0, 165)


# ---------------------------------------------------------------- always-on: the same stone by moonlight

def night_stone(S, dial):
    """The same banded stone in a pool of light just off centre (grey, tinted live like the lit dial):
    only the crests of the bands catch it, the grooves and seams and everything further out are black."""
    c = S / 2
    src = dial.convert("L").load()
    out = Image.new("L", (S, S), 0)
    px = out.load()
    for y in range(S):
        for x in range(S):
            dx, dy = (x - 0.92 * c) / c, (y - 0.90 * c) / c
            along, across = (dx - dy) * 0.7071, (dx + dy) * 0.7071  # the glint lies along the onward sweep of a reflection
            pool = 1 - _smooth(0.08, 1.0, math.hypot(along / 0.72, across / 0.50))
            if pool <= 0:
                continue
            v = src[x, y] / 255
            crest = max(0.0, (v - 0.43) / 0.40)
            n = max(255 * min(1.0, crest) ** 1.2 * pool ** 0.9, 44 * v * pool)  # crests lit, the stone between barely there
            px[x, y] = 0 if n < 14 else round(n)
    return out.convert("RGB")


def night_rim(ring):
    """A hint of the gold chapter ring where the moon strikes it, upper left."""
    S = ring.width
    c = S / 2
    out = ring.copy()
    px = out.load()
    for y in range(S):
        for x in range(S):
            r, g, b, a = px[x, y]
            if a:
                k = 0.66 * max(0.0, math.cos(math.atan2(y - c, x - c) + 2.25)) ** 7
                px[x, y] = (round(r * k), round(g * k), round(b * k), a) if r * k >= 8 else (0, 0, 0, a)
    return out


def cap(S):
    c = S / 2
    R = S * 0.0205
    k = 6
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([(c - R) * k, (c - R) * k, (c + R) * k, (c + R) * k], fill=_gold(0.2))
    for i in range(14):
        t = i / 13
        r = R * (0.94 - 0.8 * t)
        ox, oy = -0.2 * R * t, -0.24 * R * t
        d.ellipse([(c + ox - r) * k, (c + oy - r) * k, (c + ox + r) * k, (c + oy + r) * k], fill=_gold(0.4 + 0.6 * t ** 0.9))
    return _shadow(im.resize((S, S), Image.LANCZOS), 1, 3, 2.2, 165)


def seconds_hand(S):
    c = round(S / 2)
    col = argb("#e9c35c")
    tip, tail = round(c - S * 0.455), round(c + S * 0.115)
    cw = round(c + S * 0.082)
    r = 3
    return (f'<PartDraw x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}'
            f'<Line startX="{c}" startY="{tail}" endX="{c}" endY="{tip}"><Stroke color="{col}" thickness="1.1" cap="BUTT"/></Line>'
            f'<Ellipse x="{c - r}" y="{cw - r}" width="{2 * r}" height="{2 * r}"><Fill color="{col}"/></Ellipse>'
            f'</PartDraw>')


def _tinted(xml, idx):
    return xml.replace("<PartImage ", f'<PartImage tintColor="{cfg(idx)}" ', 1)


def _mul(im, rgb):
    ch = im.convert("RGBA").split()
    return Image.merge("RGBA", [c.point(lambda v, m=m: v * m // 255) for c, m in zip(ch[:3], rgb)] + [ch[3]])


def _preview(S, imgs, theme, hh=10, mm=8, ss=32):
    cols = [hexrgb(h) for h in theme[1]]
    out = _mul(imgs["dial"], cols[0])
    out.alpha_composite(_mul(imgs["lights"], cols[1]))
    out.alpha_composite(_mul(imgs["flecks"], cols[2]))
    out.alpha_composite(imgs["gloss"])
    out.alpha_composite(imgs["ring"])
    out.alpha_composite(imgs["indices"])
    for key, ang in (("hour", (hh % 12 + mm / 60) * 30), ("minute", (mm + ss / 60) * 6)):
        out.alpha_composite(imgs[key].rotate(-ang, resample=Image.BICUBIC, center=(S / 2, S / 2)))
    out.alpha_composite(imgs["cap"])
    return out.convert("RGB")


def build(S):
    c = S / 2
    imgs = {}
    imgs["dial"], imgs["lights"], imgs["flecks"] = stone_layers(S)
    imgs.update({"gloss": gloss(S), "ring": chapter_ring(S), "indices": indices(S), "cap": cap(S)})
    imgs["hour"] = dauphine(S, S * 0.255, S * 0.036, S * 0.05)
    imgs["minute"] = dauphine(S, S * 0.405, S * 0.027, S * 0.06, shoulder=0.16)

    # always-on: the same stone by moonlight, solid gold hands and markers, a hint of the rim
    imgs["aod_dial"] = night_stone(S, imgs["dial"])
    imgs["aod_rim"] = night_rim(imgs["ring"])
    imgs["aod_marks"] = night_hand(indices(S, shade_on=False), lo=62, hi=172, halo=0)
    imgs["hour_aod"] = night_hand(dauphine(S, S * 0.255, S * 0.036, S * 0.05, shade_on=False), lo=96, hi=218, halo=215)
    imgs["minute_aod"] = night_hand(dauphine(S, S * 0.405, S * 0.027, S * 0.06, shoulder=0.16, shade_on=False), lo=96, hi=218, halo=215)
    imgs["cap_aod"] = night_hand(imgs["cap"], lo=70, hi=190, halo=0)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    configs, strings = theme_config(THEMES, label="Stone")
    scene = "\n    ".join([
        group("active", S, [
            _tinted(full_image("dial", S), 0),
            _tinted(full_image("lights", S), 1),
            _tinted(full_image("flecks", S), 2),
            full_image("gloss", S),
            full_image("ring", S),
            full_image("indices", S),
            rotating("hour", S, hour_expr),
            rotating("minute", S, min_expr),
            seconds_hand(S),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            _tinted(full_image("aod_dial", S), 0),
            full_image("aod_rim", S),
            full_image("aod_marks", S),
            hands(S, "hour_aod", "minute_aod"),
            full_image("cap_aod", S),
        ], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "preview": _preview(S, imgs, THEMES[0]), "configs": configs, "strings": strings}
