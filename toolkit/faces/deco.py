"""Deco: a 1920s lacquer dress watch (Black lacquer, Emerald lacquer or Ivory). Four stepped
sunburst towers in fine inlaid gold, tall geometric numerals at the quarters, a stepped and fluted
gold bezel, open-worked hands and a small date in a stepped frame."""
from faces.lib import *
from faces.guilloche import smooth, silhouette_shadow, metal_cap, night_hand, tinted, shadow_part, shadow_second, second_hand

NAME = "Deco"
CLOCK = "ANALOG"

# lacquer, inlaid metal, tint of the hands, seconds hand
THEMES = [
    ("Black lacquer", ["#1b1a1f", "#f4d28a", "#ffffff", "#f6dca0"]),
    ("Emerald lacquer", ["#0c5c43", "#ffdc94", "#ffffff", "#f6dca0"]),
    ("Ivory", ["#f3e8cf", "#a9782a", "#8a7156", "#5c4016"]),
]

K = 4
GOLD = [(0, "#3f2b0b"), (0.3, "#7d5c22"), (0.55, "#c39a4d"), (0.78, "#efd08a"), (1, "#fff6d8")]
NUM_R = 0.337          # numeral centre radius / S
FAN_STEPS = [(4.6, 0.420), (13.6, 0.385), (22.6, 0.340), (27.1, 0.290)]  # (half angle, radius/S)
FAN_IN = 0.150


def date_centre(S):
    return round(S / 2), round(S / 2) + round(S * 0.192)


def _gold(v):
    return tuple(int(x) for x in ramp(GOLD, v)) + (255,)


def _P(S, x, y):
    return (x * K, y * K)


def _mask(S):
    m = Image.new("L", (S * K, S * K), 0)
    return m, ImageDraw.Draw(m)


def _line(d, pts, w):
    """Polyline at K scale with round joints."""
    q = [(x * K, y * K) for x, y in pts]
    d.line(q, fill=255, width=max(1, round(w * K)), joint="curve")
    r = w * K / 2
    for x, y in (q[0], q[-1]):
        d.ellipse((x - r, y - r, x + r, y + r), fill=255)


def arc_pts(cx, cy, r, a0, a1, n=48):
    return [polar(cx, cy, r, a0 + (a1 - a0) * i / n) for i in range(n + 1)]


def metal(S, mask, grey=True, depth=1.1):
    """Raised inlay from a K-scale mask: diagonal sheen, a lit upper-left edge and a shaded
    lower-right edge. grey=True gives a light greyscale layer to be tinted to the theme's metal."""
    N = S * K
    d = max(1, round(depth * K))
    base = Image.linear_gradient("L").rotate(45, resample=Image.BILINEAR).crop((53, 53, 203, 203)).resize((N, N), Image.BILINEAR)
    lo, hi = (196, 238) if grey else (130, 215)
    base = base.point(lambda v: int(hi - (hi - lo) * v / 255))
    light = ImageChops.subtract(mask, ImageChops.offset(mask, d, d))
    dark = ImageChops.subtract(mask, ImageChops.offset(mask, -d, -d))
    base.paste(255, (0, 0), light)
    base.paste(140 if grey else 84, (0, 0), dark)
    if grey:
        out = base.convert("RGBA")
    else:
        lut = [ramp(GOLD, v / 255) for v in range(256)]
        out = Image.merge("RGB", [base.point([int(c[i]) for c in lut]) for i in range(3)]).convert("RGBA")
    out.putalpha(mask)
    return out.resize((S, S), Image.LANCZOS)


# ------------------------------------------------------------------------------------ numerals

def _glyph(d, ch, x, y, w, h):
    """One tall deco figure in the box (x, y, w, h): a heavy stroke, hairline partners."""
    T, t = w * 0.27, max(1.5, w * 0.115)
    cx = x + w / 2
    if ch == "1":
        sx = x + w * 0.66
        d.rectangle([(sx - T / 2) * K, y * K, (sx + T / 2) * K, (y + h) * K], fill=255)
        d.polygon([((sx - T / 2) * K, y * K), ((x - w * 0.02) * K, (y + h * 0.25) * K), ((x + w * 0.14) * K, (y + h * 0.27) * K),
                   ((sx - T / 2) * K, (y + h * 0.12) * K)], fill=255)
        _line(d, [(sx - T / 2 - 3.2, y + h * 0.22), (sx - T / 2 - 3.2, y + h - t / 2)], t)
    elif ch == "2":
        r = w / 2 - t / 2
        oy = y + r + t / 2
        outer = arc_pts(cx, oy, r, 270, 480)
        _line(d, outer, t)
        for k in range(1, int(T - t) + 1):  # swell the right shoulder
            _line(d, arc_pts(cx - k * 0.8, oy + k * 0.12, r, 372, 474), t)
        ex, ey = outer[-1]
        by = y + h - T * 0.42
        d.polygon([((ex - T * 0.95) * K, (ey - 1.5) * K), ((ex + t * 0.4) * K, (ey + 0.6) * K),
                   ((x + T * 1.05) * K, by * K), (x * K, by * K)], fill=255)
        d.rectangle([x * K, (by - 0.3) * K, (x + w) * K, (y + h) * K], fill=255)
    elif ch == "3":
        r = w / 2 - t / 2
        oy = y + h - r - t / 2
        d.rectangle([x * K, y * K, (x + w) * K, (y + T * 0.52) * K], fill=255)
        mx, my = cx - 1, oy - r
        d.polygon([((x + w - T * 1.05) * K, y * K), ((x + w) * K, y * K), ((mx + T * 0.25) * K, (my + t) * K), ((mx - T * 0.45) * K, (my + t * 0.2) * K)], fill=255)
        bowl = arc_pts(cx, oy, r, 358, 610)
        _line(d, bowl, t)
        for k in range(1, int(T - t) + 1):
            _line(d, arc_pts(cx - k, oy, r, 385, 525), t)
    elif ch in "69":
        r = w / 2 - t / 2
        flip = ch == "9"
        oy = y + h - r - t / 2
        gm, gd = Image.new("L", d.im.size, 0), None
        gd = ImageDraw.Draw(gm)
        _line(gd, arc_pts(cx, oy, r, 0, 360, 90), t)
        R = h * 0.90
        sweep = arc_pts(x + t / 2 + R, oy, R, 270, 270 + math.degrees(math.asin(min(1.0, (oy - y - t / 2) / R))))
        _line(gd, sweep, t)
        for k in range(1, int(T - t) + 1):
            _line(gd, arc_pts(cx + k, oy, r, 205, 335), t)
            _line(gd, [(px + k * (0.35 + 0.65 * max(0, 1 - i / 34)), py) for i, (px, py) in enumerate(sweep)], t)
        if flip:
            box = (round(x - 8) * K, round(y - 2) * K, round(x + w + 8) * K, round(y + h + 2) * K)
            bx, by = (x + w / 2) * K, (y + h / 2) * K
            gm = gm.rotate(180, center=(bx, by), resample=Image.BICUBIC)
        d.bitmap((0, 0), gm, fill=255)


def numeral_mask(S):
    m, d = _mask(S)
    c = S / 2
    h = S * 0.128
    w = h * 0.46
    R = S * NUM_R
    for text_, ang in (("12", 0), ("3", 90), ("6", 180), ("9", 270)):
        px, py = polar(c, c, R, ang)
        if text_ == "12":
            w1, gap = w * 0.72, w * 0.30
            x0 = px - (w1 + gap + w) / 2
            _glyph(d, "1", x0 + 1, py - h / 2, w1, h)
            _glyph(d, "2", x0 + w1 + gap, py - h / 2, w, h)
        else:
            _glyph(d, text_, px - w / 2 - (0 if text_ == "3" else 0), py - h / 2, w, h)
    return m


# ------------------------------------------------------------------------------------ dial

def fan_profile(S, mid, shrink=0.0):
    """Outline of one stepped tower, from the inner arc out and back."""
    c = S / 2
    halves = [(a, r * S) for a, r in FAN_STEPS]
    seq = []  # (angle from, angle to, radius) from left edge to right edge
    edges = [-a for a, _ in halves[::-1]] + [a for a, _ in halves]
    radii = [r for _, r in halves[::-1][:-1]] + [halves[0][1]] + [r for _, r in halves[1:]]
    for a0, a1, r in zip(edges, edges[1:], radii):
        seq.append((a0, a1, r))
    pts = []
    n = len(seq)
    for i, (a0, a1, r) in enumerate(seq):
        rr = r - shrink
        da = math.degrees(shrink / rr)
        if i == 0:
            a0 += da
        elif seq[i - 1][2] > r:
            a0 += da
        else:
            a0 -= da
        if i == n - 1:
            a1 -= da
        elif seq[i + 1][2] > r:
            a1 -= da
        else:
            a1 += da
        pts += arc_pts(c, c, rr, mid + a0, mid + a1, 10)
    inner = FAN_IN * S + shrink
    da = math.degrees(shrink / inner)
    end = FAN_STEPS[-1][0]
    pts += arc_pts(c, c, inner, mid + end - da, mid - end + da, 20)
    return pts + pts[:1]


def fan_radius(S, off):
    for a, r in FAN_STEPS:
        if abs(off) <= a:
            return r * S
    return 0


def inlay_mask(S):
    m, d = _mask(S)
    c = S / 2
    for mid in (45, 135, 225, 315):
        _line(d, fan_profile(S, mid), 1.9)
        _line(d, fan_profile(S, mid, 4.2), 0.8)
        for i in range(-5, 6):
            off = i * 4.5
            r1 = fan_radius(S, abs(off) + 1.0) - 7.5
            _line(d, [polar(c, c, FAN_IN * S + 7.5, mid + off), polar(c, c, r1, mid + off)], 1.45 if i % 2 == 0 else 0.8)
        # a small stepped finial above each tower
        for q, (half, r) in enumerate(((3.2, 0.433), (1.4, 0.442))):
            _line(d, arc_pts(c, c, S * r, mid - half, mid + half, 8), 1.5)
    # the inner stepped octagon that the towers stand on
    for r, w in ((S * 0.132, 1.6), (S * 0.120, 0.8)):
        pts = [polar(c, c, r, 22.5 + 45 * i) for i in range(9)]
        _line(d, pts, w)
    # minute railway
    for r, w in ((S * 0.4485, 1.1), (S * 0.4285 + 4, 0.7)):
        _line(d, arc_pts(c, c, r, 0, 360, 240), w) if r > S * 0.44 else None
    for i in range(60):
        big = i % 5 == 0
        r0 = S * (0.4300 if big else 0.4380)
        _line(d, [polar(c, c, r0, i * 6), polar(c, c, S * 0.4470, i * 6)], 1.9 if big else 0.8)
    # three hairlines flanking each numeral, stepping in like a cornice
    for ang in (0, 90, 180, 270):
        half = 13.5 if ang else 14.5
        for side in (-1, 1):
            a = ang + side * half
            for j, (dr0, dr1) in enumerate(((0.300, 0.385), (0.318, 0.367))):
                _line(d, [polar(c, c, S * dr0, a + side * j * 1.5), polar(c, c, S * dr1, a + side * j * 1.5)], 1.1 if j == 0 else 0.8)
    return m


def lacquer(S):
    """Greyscale lacquer (tinted): deep, glossy, the towers very faintly pressed in alternate rays."""
    N = S * 2
    c = N / 2
    g = Image.radial_gradient("L").resize((int(N * 1.5), int(N * 1.5)), Image.BILINEAR)
    g = g.crop((int(N * 0.40), int(N * 0.42), int(N * 0.40) + N, int(N * 0.42) + N))
    g = g.point(lambda v: int(236 - 62 * min(1.0, v / 250) ** 1.3))
    d = ImageDraw.Draw(g)
    shade = Image.new("L", (N, N), 0)
    ds = ImageDraw.Draw(shade)
    for mid in (45, 135, 225, 315):
        for i in range(-6, 6):
            off = i * 4.5
            r = fan_radius(S, max(abs(off), abs(off + 4.5)) - 0.1) * 2 - 8
            if i % 2 == 0:
                ds.polygon([(x, y) for x, y in ([polar(c, c, S * FAN_IN * 2 + 8, mid + off)] +
                            arc_pts(c, c, r, mid + off, mid + off + 4.5, 4) + [polar(c, c, S * FAN_IN * 2 + 8, mid + off + 4.5)])], fill=255)
    g = ImageChops.subtract(g, shade.point(lambda v: v * 26 // 255))
    g = g.resize((S, S), Image.LANCZOS)
    rnd = random.Random(4)
    noise = Image.frombytes("L", (S, S), bytes(rnd.randrange(125, 132) for _ in range(S * S)))
    g = ImageChops.add(g, noise, 1.0, -128)
    return g.convert("RGBA")


def gloss(S):
    """The lacquer's polish: a soft reflection from the upper left and the bezel's cast shadow."""
    c = S / 2
    R = S * 0.452
    M = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(M)
    d.ellipse((c - R, c - R, c + R, c + R), fill=255)
    M2 = Image.new("L", (S, S), 0)
    ImageDraw.Draw(M2).ellipse((c - R + 40, c - R + 62, c + R + 40, c + R + 62), fill=255)
    cres = ImageChops.multiply(ImageChops.subtract(M, M2).filter(ImageFilter.GaussianBlur(14)), M)
    out = Image.new("RGBA", (S, S), (255, 252, 240, 0))
    out.putalpha(cres.point(lambda v: v * 22 // 255))
    M3 = ImageChops.multiply(ImageChops.subtract(M, ImageChops.offset(M, 4, 7)).filter(ImageFilter.GaussianBlur(4)), M)
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh.putalpha(M3.point(lambda v: min(255, v * 2) * 150 // 255))
    out.alpha_composite(sh)
    return out


def bezel(S):
    """Three stepped gold rings, the middle one finely fluted, lit from the upper left."""
    c = S / 2
    N = S * K
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def ring(r0, r1, base, amp, flute=False):
        n = 360
        bands = max(4, int((r1 - r0) * 2))
        for i in range(n):
            a = i * 360 / n
            lam = math.cos(math.radians(a + 40))
            two = math.cos(math.radians(2 * (a + 40)))
            fl = 0.0
            if flute:
                fl = (0.16, 0.05, -0.20)[i % 3]
            for q in range(bands):
                f = (q + 0.5) / bands
                prof = math.sin(f * math.pi)
                v = base + 0.16 * prof + amp * lam * (f - 0.5) * 2 + 0.12 * two + 0.08 * lam + fl
                ra, rb = r0 + (r1 - r0) * q / bands, r0 + (r1 - r0) * (q + 1) / bands + 0.3
                pts = [polar(c, c, ra, a), polar(c, c, rb, a), polar(c, c, rb, a + 1.3), polar(c, c, ra, a + 1.3)]
                d.polygon([(x * K, y * K) for x, y in pts], fill=_gold(v))

    ring(S * 0.4515, S * 0.4660, 0.46, -0.28)   # inner step, sloping to the dial
    ring(S * 0.4680, S * 0.4840, 0.55, 0.10, True)
    ring(S * 0.4860, S * 0.5000, 0.52, 0.30)
    for r, col in ((0.4515, (30, 20, 4, 255)), (0.4670, (36, 24, 6, 255)), (0.4850, (36, 24, 6, 255))):
        d.ellipse([(c - S * r) * K, (c - S * r) * K, (c + S * r) * K, (c + S * r) * K], outline=col, width=round(1.3 * K))
    return im.resize((S, S), Image.LANCZOS)


def date_frame(S):
    x, y = date_centre(S)
    im = Image.new("RGBA", (S * K, S * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w, h = 40, 30

    def stepped(g, dx=0.0, dy=0.0, s=4):
        a, b = w / 2 + g, h / 2 + g
        p = [(-a + s, -b), (a - s, -b), (a - s, -b + s), (a, -b + s), (a, b - s), (a - s, b - s), (a - s, b),
             (-a + s, b), (-a + s, b - s), (-a, b - s), (-a, -b + s), (-a + s, -b + s)]
        return [((x + px + dx) * K, (y + py + dy) * K) for px, py in p]
    d.polygon(stepped(4.6, 1.5, 2.5), fill=(0, 0, 0, 120))
    d.polygon(stepped(4.6), fill=_gold(0.34))
    d.polygon(stepped(3.9, -0.5, -0.5), fill=_gold(0.93))
    d.polygon(stepped(3.0, 0.2, 0.2), fill=_gold(0.66))
    d.polygon(stepped(1.0), fill=_gold(0.22))
    d.polygon(stepped(0.0), fill=(12, 10, 12, 255))
    for side in (-1, 1):  # little side fins
        for j, L in ((0, 7), (1, 4)):
            yy = y + (j * 4 - 2) * 1.0
            x0 = x + side * (w / 2 + 6.5)
            d.line([x0 * K, yy * K, (x0 + side * L) * K, yy * K], fill=_gold(0.8), width=round(1.5 * K))
    return im.resize((S, S), Image.LANCZOS)


# ------------------------------------------------------------------------------------ hands

HANDS = {
    # outline (r, half width) tip to tail, and the open-worked slots
    "hour": {
        "out": [(0.262, 0), (0.232, 5.0), (0.202, 9.4), (0.194, 9.4), (0.188, 6.6), (0.070, 5.6), (0.070, 8.2), (0.046, 8.2),
                (0.046, 4.6), (-0.040, 4.6), (-0.050, 7.0), (-0.066, 7.0), (-0.066, 0)],
        "cut": [[(0.182, 0), (0.174, 2.5), (0.084, 1.9), (0.084, 0)], [(0.234, 0), (0.212, 3.6), (0.198, 0)]],
    },
    "minute": {
        "out": [(0.405, 0), (0.372, 4.2), (0.344, 6.6), (0.336, 6.6), (0.330, 4.8), (0.072, 4.6), (0.072, 6.8), (0.052, 6.8),
                (0.052, 3.8), (-0.050, 3.8), (-0.060, 6.0), (-0.080, 6.0), (-0.080, 0)],
        "cut": [[(0.322, 0), (0.314, 2.0), (0.092, 2.0), (0.084, 0)], [(0.376, 0), (0.357, 2.4), (0.344, 0)]],
    },
}


def _profile(S, pts):
    c = S / 2
    right = [(c + hw, c - r * S) for r, hw in pts]
    left = [(c - hw, c - r * S) for r, hw in pts[::-1]]
    return right + left


def hand(S, key):
    """Open-worked gold hand: lit left flank, shaded right, dark keyline so it lifts off the inlay."""
    spec = HANDS[key]
    N = S * K
    c = S / 2
    m, d = _mask(S)
    d.polygon([(x * K, y * K) for x, y in _profile(S, spec["out"])], fill=255)
    for cut in spec["cut"]:
        d.polygon([(x * K, y * K) for x, y in _profile(S, cut)], fill=0)
    grow = m.filter(ImageFilter.MaxFilter(2 * round(0.9 * K) + 1))
    out = Image.new("RGBA", (N, N), (30, 20, 6, 0))
    out.putalpha(grow.point(lambda v: v * 235 // 255))
    face = Image.new("RGBA", (N, N), _gold(0.86))
    ImageDraw.Draw(face).rectangle([c * K, 0, N, N], fill=_gold(0.62))
    lit = ImageChops.subtract(m, ImageChops.offset(m, K, K))
    dim = ImageChops.subtract(m, ImageChops.offset(m, -K, -K))
    face.paste(_gold(1.0), (0, 0), lit)
    face.paste(_gold(0.40), (0, 0), dim)
    face.putalpha(m)
    out.alpha_composite(face)
    return out.resize((S, S), Image.LANCZOS)


def cap(S):
    return metal_cap(S, S * 0.024, [(0, "#7a581a"), (0.5, "#e2bc68"), (1, "#fff6d2")], rim="#2a1c05")


# ------------------------------------------------------------------------------------- always-on

def _field(S, fn):
    """A smooth greyscale field: fn(radius in screen widths, bearing in degrees) -> 0..1."""
    n = 219
    m = Image.new("L", (n, n))
    m.putdata([round(255 * min(1.0, fn(math.hypot((x + 0.5) / n - 0.5, (y + 0.5) / n - 0.5),
                                       math.degrees(math.atan2((x + 0.5) / n - 0.5, 0.5 - (y + 0.5) / n)))))
               for y in range(n) for x in range(n)])
    return m.resize((S, S), Image.BICUBIC)


def _lamp(a):
    """A low lamp: full on the upper left tower, half on the one opposite, a trace on the other two."""
    lam = math.cos(math.radians(a + 45))
    return 0.12 + 0.88 * max(0.0, lam) ** 3 + 0.46 * max(0.0, -lam) ** 3


def _dim(img, mask, level, floor=0):
    """Scale a layer by level and a light field, take a small floor off and dither: it ends in true black."""
    rgb = ImageChops.multiply(img.convert("RGB"), Image.merge("RGB", [mask] * 3))
    rgb = rgb.point([max(0, round(v * level) - floor) for v in range(256)] * 3)
    rnd = random.Random(9)
    noise = Image.new("L", img.size)
    noise.putdata([rnd.randrange(2) for _ in range(img.width * img.height)])
    on = rgb.convert("L").point(lambda v: 255 if v else 0)
    rgb = ImageChops.add(rgb, Image.merge("RGB", [ImageChops.multiply(noise, on)] * 3))
    out = rgb.convert("RGBA")
    out.putalpha(img.getchannel("A"))
    return out


def night_rays(S):
    """The sunburst towers as solid metal: every other ray a polished leaf, its partner barely lit,
    brightest out at the stepped crown and falling to black toward the hands (greyscale, tinted)."""
    c = S / 2
    leaf, dl = _mask(S)
    half_, dh = _mask(S)
    for mid in (45, 135, 225, 315):
        for i in range(-6, 6):
            off = i * 4.5
            r = fan_radius(S, max(abs(off), abs(off + 4.5)) - 0.1) - 5.5
            r0 = S * FAN_IN + 5
            pts = arc_pts(c, c, r, mid + off + 0.55, mid + off + 3.95, 4) + arc_pts(c, c, r0, mid + off + 3.4, mid + off + 1.1, 4)
            (dl if i % 2 == 0 else dh).polygon([(x * K, y * K) for x, y in pts], fill=255)
    m = ImageChops.lighter(leaf, half_.point(lambda v: v * 24 // 100))
    plate = metal(S, ImageChops.lighter(leaf, half_))
    shade = m.resize((S, S), Image.LANCZOS)
    soft = shade.filter(ImageFilter.MaxFilter(3))
    light = _field(S, lambda r, a: _lamp(a) * (0.06 + 0.94 * smooth(0.14, 0.40, r) ** 1.3))
    return _dim(plate, ImageChops.multiply(light, soft), 0.62, floor=4)


def night_inlay(S, lines):
    """The inlaid frames of the towers, catching the same lamp."""
    c = S / 2
    m, d = _mask(S)
    for mid in (45, 135, 225, 315):
        _line(d, fan_profile(S, mid), 2.4)
    keep = ImageChops.multiply(lines.getchannel("A"), m.resize((S, S), Image.LANCZOS))
    layer = lines.copy()
    layer.putalpha(keep)
    return _dim(layer, _field(S, lambda r, a: _lamp(a) * smooth(0.16, 0.36, r)), 0.62, floor=3)


def night_lacquer(S, plate):
    """The polish left in the lacquer: one broad soft sheen from the upper left."""
    def fn(r, a):
        x, y = r * math.sin(math.radians(a)), -r * math.cos(math.radians(a))
        d2 = (x + 0.17) ** 2 + (y + 0.19) ** 2
        return max(0.0, 1 - d2 / 0.075) ** 2
    return _dim(plate, _field(S, fn), 0.14, floor=3)


def build(S):
    dx_, dy_ = date_centre(S)
    inlay = ImageChops.lighter(inlay_mask(S), numeral_mask(S))
    lines = metal(S, inlay)
    nm = numeral_mask(S)
    under = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    under.putalpha(ImageChops.offset(inlay, 5, 8).filter(ImageFilter.GaussianBlur(3)).resize((S, S), Image.LANCZOS).point(lambda v: v * 150 // 255))
    imgs = {"lacquer": lacquer(S), "gloss": gloss(S), "under": under, "inlay": lines, "bezel": bezel(S),
            "dframe": date_frame(S), "cap": cap(S), "hour": hand(S, "hour"), "minute": hand(S, "minute"),
            }
    imgs["rays_aod"] = night_rays(S)
    imgs["inlay_aod"] = night_inlay(S, lines)
    imgs["lacquer_aod"] = night_lacquer(S, imgs["lacquer"])
    imgs["bezel_aod"] = _dim(imgs["bezel"], _field(S, lambda r, a: max(0.0, math.cos(math.radians(a + 45))) ** 24
                                                  + 0.6 * max(0.0, -math.cos(math.radians(a + 45))) ** 20), 0.55, floor=4)
    imgs["numerals_aod"] = _dim(metal(S, nm, grey=False), Image.new("L", (S, S), 255), 0.80)
    imgs["dframe_aod"] = _dim(imgs["dframe"], Image.new("L", (S, S), 255), 0.55)
    imgs["hour_aod"] = night_hand(imgs["hour"], lo=96, hi=228, halo=200)
    imgs["minute_aod"] = night_hand(imgs["minute"], lo=96, hi=228, halo=200)
    imgs["cap_aod"] = night_hand(imgs["cap"], lo=70, hi=205, halo=0)
    imgs["hour_sh"] = silhouette_shadow(imgs["hour"], 2.6, 160)
    imgs["minute_sh"] = silhouette_shadow(imgs["minute"], 2.6, 145)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    configs, strings = theme_config(THEMES, label="Lacquer")
    sec_len, sec_tail = S * 0.425, S * 0.095
    c = round(S / 2)
    date = text(dx_ - 20, dy_ - 15, 40, 30, "%s", ["[DAY]"], size=20, color="#f6dc9a", weight="MEDIUM")
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("lacquer", S), 0),
            full_image("gloss", S),
            full_image("under", S),
            tinted(full_image("inlay", S), 1),
            full_image("bezel", S),
            full_image("dframe", S),
            date,
            shadow_part("hour_sh", S, hour_expr, 3, 5),
            tinted(rotating("hour", S, hour_expr), 2),
            shadow_part("minute_sh", S, min_expr, 4, 7),
            tinted(rotating("minute", S, min_expr), 2),
            shadow_second(S, sec_len, sec_tail, width=1.6, a=80, dx=5, dy=8),
            second_hand(S, sec_len, sec_tail, cfg(3), width=1.4, cw=(S * 0.0125, S * 0.070)),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("lacquer_aod", S), 0),
            tinted(full_image("rays_aod", S), 1),
            tinted(full_image("inlay_aod", S), 1),
            full_image("bezel_aod", S),
            full_image("numerals_aod", S),
            full_image("dframe_aod", S),
            text(dx_ - 20, dy_ - 15, 40, 30, "%s", ["[DAY]"], size=20, color="#b39a62", weight="MEDIUM"),
            hands(S, "hour_aod", "minute_aod"),
            full_image("cap_aod", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("deco", S, "10:08:32", spec=spec).convert("RGB")
    return spec
