"""Onyx: black-tie. A jet black polished onyx dial with a deep, glassy reflection of a window
sweeping across it, wedge-faceted yellow-gold applied indices that throw a faint warm bounce
onto the stone, gold-leaf (feuille) hands, a hairline gold seconds hand and a tiny gold-framed
date at three. Nothing else."""
from faces.lib import *
from faces.lib import _col
from faces.guilloche import night_hand

NAME = "Onyx"
CLOCK = "ANALOG"

LIGHT = (-0.5, -0.62, 0.6)
GOLD = [(0.0, "#2e1d04"), (0.22, "#6e4a10"), (0.42, "#b0821f"), (0.6, "#dcad3b"), (0.8, "#f6d77c"), (1.0, "#fff7d2")]


def _smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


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


def _bounce(layer, dx, dy, blur, alpha, rgb=(214, 160, 52)):
    """Warm light thrown by polished gold onto the glossy stone, under the part."""
    gl = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    gl.paste(rgb + (alpha,), (dx, dy), layer.getchannel("A"))
    return gl.filter(ImageFilter.GaussianBlur(blur))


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

def dial(S):
    """Jet black polished onyx. Almost black body, a faint deep-field gradient, and the mirror
    reflection of a window: a curved bright sheet in the upper left with a crisp edge and a thin
    second reflection beyond it, so the surface reads as glass-smooth stone under a crystal."""
    c = S / 2
    rnd = random.Random(5)
    # a few barely visible mineral veins (onyx is not perfectly uniform)
    veins = [(rnd.uniform(0, 6.28), rnd.uniform(0.0, 1.0), rnd.uniform(40, 90), rnd.uniform(0.6, 1.4)) for _ in range(5)]

    def f(x, y):
        dx, dy = (x - c) / c, (y - c) / c
        r = math.hypot(dx, dy)
        v = 5.5 + 6.5 * math.exp(-r * r * 1.6)  # deep field, a hair lighter at the centre
        # faint mineral veins
        for ph, off, fr, amp in veins:
            u = dx * math.cos(ph) + dy * math.sin(ph) + 0.12 * math.sin(dy * 5 + ph * 3)
            v += 1.0 * amp * math.exp(-((u - (off - 0.5)) * 9) ** 2) * (0.5 + 0.5 * math.sin(dx * fr * 0.07 + ph))
        # window reflection: sheet bounded by a curved edge, brighter toward the corner
        ax, ay = -0.62, -0.78
        p = dx * ax + dy * ay                  # along the light direction, +1 at upper-left rim
        q = -dx * ay + dy * ax                 # across
        edge = 0.18 - 0.30 * q * q             # curved boundary
        s = (p - edge)
        sheet = _smooth(-0.02, 0.012, s)       # crisp edge
        grow = _smooth(-0.05, 1.0, s) ** 0.85
        v += sheet * (14 + 40 * math.exp(-max(0.0, s) * 6.0) + 30 * grow) * (1 - 0.3 * _smooth(0.55, 1.1, r))
        # thin second reflection: a slim strip just past the sheet
        s2 = p - (edge - 0.17)
        strip = _smooth(-0.015, 0.0, s2) * (1 - _smooth(0.012, 0.03, s2)) * (1 - sheet)
        v += strip * 24
        # faint counter-reflection low right
        s3 = -p - 0.50 - 0.2 * q * q
        v += _smooth(0.0, 0.5, s3) * 5
        # polished bevel at the very edge of the stone: bright lip on the lit side
        lip = _smooth(0.935, 0.985, r) * (1 - _smooth(0.985, 1.0, r))
        v += lip * (10 + 26 * max(0.0, p))
        v *= 1 - 0.5 * _smooth(0.985, 1.0, r)
        return (v * 0.97, v * 0.99, v * 1.06)
    return field(S, f, dither=0.9)


# ---------------------------------------------------------------- applied parts

def _wedge(d, S, ang, r0, r1, w0, w1):
    """Tapered applied baton (narrow inside, wider outside) as two gold facets and a bright edge."""
    c = S / 2
    rad = math.radians(ang)
    ux, uy = math.sin(rad), -math.cos(rad)
    px, py = -uy, ux
    A0, A1 = (c + ux * r0, c + uy * r0), (c + ux * r1, c + uy * r1)
    L0, L1 = (A0[0] + px * w0 / 2, A0[1] + py * w0 / 2), (A1[0] + px * w1 / 2, A1[1] + py * w1 / 2)
    R0, R1 = (A0[0] - px * w0 / 2, A0[1] - py * w0 / 2), (A1[0] - px * w1 / 2, A1[1] - py * w1 / 2)
    P = lambda *pts: [(x * SS, y * SS) for x, y in pts]
    fl, fr = _facet((px, py)), _facet((-px, -py))
    d.polygon(P(L0, L1, A1, A0), fill=_gold(fl))
    d.polygon(P(A0, A1, R1, R0), fill=_gold(fr * 0.8))
    e0, e1 = (L0, L1) if fl > fr else (R0, R1)
    d.line(P(e0, e1), fill=_gold(1.0), width=max(1, int(0.9 * SS)))
    d.line(P(L1, R1), fill=_gold(0.97), width=max(1, int(0.9 * SS)))
    d.line(P(A0, A1), fill=_gold(0.3 + 0.5 * fl), width=max(1, int(0.6 * SS)))


def _window_box(S):
    ww, wh = 36, 28
    cx = S / 2 + S * 0.383
    return round(cx - ww / 2), round(S / 2 - wh / 2), ww, wh


def indices(S, flat=False):
    lay, d = canvas(S)
    for h in range(12):
        if h == 3:
            continue
        long = h % 3 == 0
        _wedge(d, S, h * 30, S * (0.385 if long else 0.405), S * 0.452, S * (0.010 if long else 0.008), S * (0.0185 if long else 0.0145))
    out = down(lay, S)
    # date window frame: a gold bezel with a polished lip, opening punched out
    fr, fd = canvas(S)
    wx, wy, ww, wh = _window_box(S)
    ring = 2.4
    box = [(wx - ring) * SS, (wy - ring) * SS, (wx + ww + ring) * SS, (wy + wh + ring) * SS]
    fd.rounded_rectangle(box, radius=3.6 * SS, fill=_gold(0.55))
    fd.rounded_rectangle([box[0], box[1], box[2], (wy - ring + 1.3) * SS], radius=2 * SS, fill=_gold(0.97))
    fd.rounded_rectangle([box[0], (wy + wh + ring - 1.1) * SS, box[2], box[3]], radius=1.5 * SS, fill=_gold(0.22))
    fd.line([box[0] + 1, box[1] + 3 * SS, box[0] + 1, box[3] - 3 * SS], fill=_gold(0.9), width=max(1, int(0.8 * SS)))
    hole = Image.new("L", fr.size, 0)
    ImageDraw.Draw(hole).rounded_rectangle([wx * SS, wy * SS, (wx + ww) * SS, (wy + wh) * SS], radius=2 * SS, fill=255)
    fr.putalpha(ImageChops.subtract(fr.getchannel("A"), hole))
    out.alpha_composite(down(fr, S))
    if flat:
        return out
    sh = _shadow(out, 1, 3, 1.8, 120)
    b = _bounce(out, 0, 2, 3.2, 70)
    b.alpha_composite(sh)
    return b


def window(S):
    """Recessed date opening: darker than the stone, lit by a sliver of reflection along the top lip."""
    wx, wy, ww, wh = _window_box(S)
    k = SS
    lay = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([wx * k, wy * k, (wx + ww) * k, (wy + wh) * k], radius=2 * k, fill=(3, 3, 4, 255))
    px = lay.load()
    for y in range(wy * k, (wy + wh) * k):
        for x in range(wx * k, (wx + ww) * k):
            if px[x, y][3] == 0:
                continue
            dy = (y - wy * k) / k
            v = int(3 + 20 * max(0.0, 1 - dy / (wh * 0.7)) ** 2)
            px[x, y] = (v, v, v + 2, 255)
    return down(lay, S)


def leaf(S, L, W, tail, shade_on=True):
    """Gold-leaf (feuille) hand at 12: a slim spear-shaped leaf, split by a centre ridge into a lit
    and a shaded facet, each with reflective banding, a bright bevel and a pierced-leaf outline."""
    c = S / 2
    im, d = canvas(S)
    pts = [(-tail, 0.20 * W), (0.0, 0.34 * W), (0.12 * L, 0.62 * W), (0.30 * L, 0.92 * W), (0.50 * L, W), (0.68 * L, 0.80 * W),
           (0.84 * L, 0.44 * W), (0.95 * L, 0.15 * W), (L, 0.0)]
    # smooth profile by cosine interpolation
    prof = []
    for (t0, w0), (t1, w1) in zip(pts, pts[1:]):
        for i in range(8):
            u = i / 8
            uu = (1 - math.cos(u * math.pi)) / 2
            prof.append((t0 + (t1 - t0) * u, w0 + (w1 - w0) * uu))
    prof.append(pts[-1])
    left = [(c - w, c - t) for t, w in prof]
    right = [(c + w, c - t) for t, w in prof]
    P = lambda seq: [(x * SS, y * SS) for x, y in seq]
    y0, y1 = (c - L) * SS, (c + tail) * SS

    def lit(t):
        return _gold(0.84 + 0.12 * math.sin(t * 9 + 0.4) + 0.2 * math.exp(-((t - 0.34) / 0.06) ** 2) - 0.12 * t)

    def shade(t):
        return _gold(0.28 + 0.12 * math.sin(t * 7 + 1.8) + 0.12 * math.exp(-((t - 0.6) / 0.09) ** 2))
    ridge = [(c, c - t) for t, _ in prof]
    _poly_fill(im, P(left + ridge[::-1]), _grad_fill(im.size, y0, y1, lit))
    _poly_fill(im, P(right + ridge[::-1]), _grad_fill(im.size, y0, y1, shade))
    d.line(P(left), fill=_gold(1.0), width=max(1, int(1.0 * SS)))
    d.line(P(right), fill=_gold(0.2), width=max(1, int(0.8 * SS)))
    d.line(P([(c, c - L * 0.97), (c, c - tail * 0.2)]), fill=_gold(0.97), width=max(1, int(0.6 * SS)))
    out = down(im, S)
    return _shadow(out, 2, 4, 3.0, 150) if shade_on else out


# ---------------------------------------------------------------- always-on: the same stone by moonlight

def night_stone(S):
    """The lit dial's window reflection, with the same curved edge, as a thin sheet of moonlight that
    dies away into true black, with the slim second reflection just beyond it."""
    c = S / 2

    def f(x, y):
        dx, dy = (x - c) / c, (y - c) / c
        r = math.hypot(dx, dy)
        p = dx * -0.62 + dy * -0.78
        q = -dx * -0.78 + dy * -0.62
        edge = 0.18 - 0.30 * q * q
        s = p - edge
        reach = math.exp(-((q + 0.08) / 0.66) ** 2) * (1 - _smooth(0.88, 0.99, r))  # brightest mid-curve, gone at both ends
        sheet = _smooth(-0.02, 0.012, s)
        v = sheet * (62 * math.exp(-max(0.0, s) * 9.0) + 11 * math.exp(-max(0.0, s) * 3.0)) * reach
        s2 = p - (edge - 0.17)
        v += _smooth(-0.015, 0.0, s2) * (1 - _smooth(0.012, 0.03, s2)) * 30 * reach
        return (v * 0.91, v * 0.97, v * 1.12)
    return field(S, f, dither=0.6).point(lambda v: 0 if v < 8 else v)


def night_gold(part, lo=70, hi=196, glow=70):
    """A gold part in the dark: the same facets, dimmed, with a soft warm glow on the stone."""
    out = _bounce(part, 0, 0, 3.0, glow)
    out.alpha_composite(night_hand(part, lo=lo, hi=hi, halo=0))
    return out


def cap(S):
    c = S / 2
    R = S * 0.0195
    k = 6
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([(c - R) * k, (c - R) * k, (c + R) * k, (c + R) * k], fill=_gold(0.22))
    for i in range(14):
        t = i / 13
        r = R * (0.94 - 0.8 * t)
        ox, oy = -0.2 * R * t, -0.24 * R * t
        d.ellipse([(c + ox - r) * k, (c + oy - r) * k, (c + ox + r) * k, (c + oy + r) * k], fill=_gold(0.4 + 0.6 * t ** 0.9))
    return _shadow(im.resize((S, S), Image.LANCZOS), 1, 3, 2.2, 160)


def seconds_hand(S):
    c = round(S / 2)
    col = argb("#e6bd55")
    tip, tail = round(c - S * 0.452), round(c + S * 0.11)
    cw = round(c + S * 0.08)
    r = 3
    return (f'<PartDraw x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}'
            f'<Line startX="{c}" startY="{tail}" endX="{c}" endY="{tip}"><Stroke color="{col}" thickness="1.1" cap="BUTT"/></Line>'
            f'<Ellipse x="{c - r}" y="{cw - r}" width="{2 * r}" height="{2 * r}"><Fill color="{col}"/></Ellipse>'
            f'</PartDraw>')


def _preview(S, imgs, hh=10, mm=8, ss=32):
    out = imgs["dial"].convert("RGBA")
    out.alpha_composite(imgs["window"])
    out.alpha_composite(imgs["indices"])
    f = ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", 19) if Path("/System/Library/Fonts/SFNS.ttf").exists() else ImageFont.load_default(19)
    wx, wy, ww, wh = _window_box(S)
    ImageDraw.Draw(out).text((wx + ww / 2, wy + wh / 2), "6", font=f, fill=(236, 196, 92), anchor="mm")
    for key, ang in (("hour", (hh % 12 + mm / 60) * 30), ("minute", (mm + ss / 60) * 6)):
        out.alpha_composite(imgs[key].rotate(-ang, resample=Image.BICUBIC, center=(S / 2, S / 2)))
    out.alpha_composite(imgs["cap"])
    return out.convert("RGB")


def build(S):
    c = S / 2
    imgs = {"dial": dial(S), "window": window(S), "indices": indices(S), "cap": cap(S)}
    imgs["hour"] = leaf(S, S * 0.265, S * 0.026, S * 0.05)
    imgs["minute"] = leaf(S, S * 0.415, S * 0.021, S * 0.06)

    # always-on: the same stone by moonlight, solid gold hands, markers and date
    imgs["aod_dial"] = night_stone(S)
    imgs["aod_marks"] = night_gold(indices(S, flat=True), lo=62, hi=176, glow=55)
    imgs["hour_aod"] = night_gold(leaf(S, S * 0.265, S * 0.026, S * 0.05, shade_on=False), lo=86, hi=214)
    imgs["minute_aod"] = night_gold(leaf(S, S * 0.415, S * 0.021, S * 0.06, shade_on=False), lo=86, hi=214)
    imgs["cap_aod"] = night_hand(cap(S), lo=70, hi=190, halo=0)

    wx, wy, ww, wh = _window_box(S)
    date = text(wx, wy, ww, wh, "%s", ["[DAY]"], size=19, color="#e9c25e", weight="MEDIUM")
    night_date = text(wx, wy, ww, wh, "%s", ["[DAY]"], size=19, color="#a98c45", weight="MEDIUM")
    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    scene = "\n    ".join([
        group("active", S, [
            full_image("dial", S),
            full_image("window", S),
            full_image("indices", S),
            date,
            rotating("hour", S, hour_expr),
            rotating("minute", S, min_expr),
            seconds_hand(S),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            full_image("aod_dial", S),
            full_image("aod_marks", S),
            night_date,
            hands(S, "hour_aod", "minute_aod"),
            full_image("cap_aod", S),
        ], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "preview": _preview(S, imgs)}
