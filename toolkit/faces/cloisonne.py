"""Cloisonné: a red-crowned crane in enamel, flying over scale-pattern waves and scrolled clouds.
Every glassy cell is fenced by a raised gold wire, inside a gold bezel, with gold-rimmed navy lacquer
leaf hands
and gold bead hour markers. The crane rises and settles very slowly (Lapis, Jade or Dusk)."""
from faces.lib import *
from faces.guilloche import silhouette_shadow, metal_cap, tinted, shadow_part

NAME = "Cloisonné"
CLOCK = "ANALOG"

# sky enamel, wave enamel, cloud enamel, horizon light
THEMES = [
    ("Lapis", ["#1c3c96", "#2a78c4", "#d3e2ff", "#4aa0e0"]),
    ("Jade", ["#0d6450", "#21a08c", "#dcf3dc", "#8cd8a0"]),
    ("Dusk", ["#4a2660", "#8a4a86", "#ffd9c4", "#ff8a58"]),
]

K = 3
WIRE = (236, 204, 124, 255)
WIRE_DARK = (92, 66, 22, 255)
WHITE = ("#f2f5fb", "#b6c2da")
SNOW = ("#eef2fa", "#c0cbe2")
BLACK = ("#2b3350", "#05070f")
RED = ("#ff5a42", "#a80f1c")
HORN = ("#f2d98e", "#9a7a34")


# ------------------------------------------------------------------------------------ geometry

def bez(p0, p1, p2, p3, n=28):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return out


def path(start, *segs):
    """Closed or open outline from cubic segments (c1, c2, end)."""
    pts, p = [start], start
    for c1, c2, end in segs:
        pts += bez(p, c1, c2, end)[1:]
        p = end
    return pts


def feather(base, deg, length, width, bend=0.0):
    """A feather from base towards bearing deg (clockwise from up), rounded at the tip."""
    a = math.radians(deg)
    ux, uy = math.sin(a), -math.cos(a)
    px, py = -uy, ux

    def P(along, side):
        return (base[0] + ux * along * length + px * (side * width + bend * along * along * length),
                base[1] + uy * along * length + py * (side * width + bend * along * along * length))
    return path(P(0, -0.3), (P(0.35, -0.75), P(0.8, -0.62), P(1.0, 0.0)), (P(0.86, 0.66), P(0.4, 0.62), P(0, 0.3)))


class Sheet:
    """A K-times supersampled layer on which enamel cells and wires are painted back to front."""

    def __init__(self, S):
        self.S = S
        self.z = S / 438 * K
        self.fill = Image.new("RGBA", (S * K, S * K), (0, 0, 0, 0))
        self.wire = Image.new("RGBA", (S * K, S * K), (0, 0, 0, 0))

    def pts(self, pts):
        return [(x * self.z, y * self.z) for x, y in pts]

    def cell(self, pts, cols, wire=1.5, axis=(0.45, 0.9), gloss=1.0, target=None):
        """Enamel: a gradient from cols[0] (lit) to cols[1], a glassy highlight along the upper-left
        inner edge, a deeper lower-right, then the raised gold wire round it."""
        q = self.pts(pts)
        xs, ys = [p[0] for p in q], [p[1] for p in q]
        pad = 6 * K
        x0, y0 = int(min(xs)) - pad, int(min(ys)) - pad
        w, h = int(max(xs)) - x0 + pad, int(max(ys)) - y0 + pad
        loc = [(x - x0, y - y0) for x, y in q]
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).polygon(loc, fill=255)
        ax, ay = axis
        proj = [x * ax + y * ay for x, y in loc]
        lo, hi = min(proj), max(proj)
        n = 32
        grid = Image.new("RGB", (n, n))
        a, b = hexrgb(cols[0]), hexrgb(cols[1])
        data = []
        for j in range(n):
            for i in range(n):
                t = max(0.0, min(1.0, (i / (n - 1) * w * ax + j / (n - 1) * h * ay - lo) / max(1e-6, hi - lo)))
                data.append(tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3)))
        grid.putdata(data)
        body = grid.resize((w, h), Image.BILINEAR)
        if gloss:
            d = round(2.6 * self.z)
            blur = ImageFilter.GaussianBlur(1.3 * self.z)
            hl = ImageChops.multiply(ImageChops.subtract(mask, ImageChops.offset(mask, d, d)).filter(blur), mask)
            sh = ImageChops.multiply(ImageChops.subtract(mask, ImageChops.offset(mask, -d, -d)).filter(blur), mask)
            body.paste((255, 255, 255), (0, 0), hl.point(lambda v: int(v * 0.55 * gloss)))
            body.paste((0, 6, 24), (0, 0), sh.point(lambda v: int(v * 0.38 * gloss)))
        self.fill.paste(body, (x0, y0), mask)
        hole = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.wire.paste(hole, (x0, y0), mask)  # this cell hides the wires beneath it
        if wire:
            self.line(pts + pts[:1], wire)

    def line(self, pts, width=1.5):
        d = ImageDraw.Draw(self.wire)
        q = self.pts(pts)
        d.line([(x + 0.7 * self.z, y + 0.9 * self.z) for x, y in q], fill=WIRE_DARK, width=max(1, round(width * self.z)), joint="curve")
        d.line(q, fill=WIRE, width=max(1, round(width * self.z)), joint="curve")
        d.line([(x - 0.25 * self.z, y - 0.35 * self.z) for x, y in q], fill=(255, 244, 200, 255), width=max(1, round(width * 0.36 * self.z)), joint="curve")

    def dot(self, x, y, r, col):
        ImageDraw.Draw(self.wire).ellipse([(x - r) * self.z, (y - r) * self.z, (x + r) * self.z, (y + r) * self.z], fill=col)

    def out(self, layer):
        return layer.resize((self.S, self.S), Image.LANCZOS)


# ------------------------------------------------------------------------------------ crane

def _wing(s, shoulder, wrist, side, prim, sec_len, lift):
    """side +1: the near wing (tips to the right), -1: the far wing."""
    mid = ((shoulder[0] + wrist[0]) / 2 - side * 12, (shoulder[1] + wrist[1]) / 2)
    bone = bez(shoulder, mid, mid, wrist, 40)
    tone = WHITE if side > 0 else ("#d8dfee", "#98a5c4")
    # long flight feathers at the wrist, outermost last so each overlaps its neighbour
    angles = (-4, 9, 22, 35, 48, 61, 74)
    for i in range(len(prim) - 1, -1, -1):
        ang = side * angles[i]
        L = prim[i]
        base = (wrist[0] - side * 2 + side * i * 0.8, wrist[1] + i * 3.2)
        s.cell(feather(base, ang, L, 10.5, side * 0.12), tone, 1.4, axis=(side * 0.5, -0.85))
    # black secondaries along the trailing edge
    n = 6
    for i in range(n):
        t = 1 - i / (n - 0.2)
        base = bone[int(t * 40)]
        ang = side * (80 + 34 * (1 - t))
        s.cell(feather(base, ang, sec_len[0] + (sec_len[1] - sec_len[0]) * t, 10.5, -side * 0.10), BLACK, 1.3, axis=(side * 0.8, 0.2))
    # white coverts over the roots, with a scalloped lower edge
    for i in range(5):
        t = 0.92 - i * 0.2
        base = bone[int(t * 40)]
        s.cell(feather((base[0] - side * 7, base[1] + lift), side * (78 + 30 * (1 - t)), 36 - i, 9.5, -side * 0.12), tone, 1.2, axis=(side, 0.2))
    # the arm of the wing: a rounded white enamel with rows of small overlapping coverts
    lead = bez((shoulder[0] - side * 12, shoulder[1] + 4), (mid[0] - side * 18, mid[1]), (wrist[0] - side * 17, wrist[1] + 6), (wrist[0] - side * 2, wrist[1] - 6))
    back = bez((wrist[0] - side * 2, wrist[1] - 6), (wrist[0] + side * 11, wrist[1] - 5), (shoulder[0] + side * 12, shoulder[1] - 46), (shoulder[0] + side * 18, shoulder[1] + 2))
    s.cell(lead + back[1:], SNOW if side > 0 else tone, 1.5, axis=(side * 0.7, 0.7))
    for t, dx, L, ang in ((0.86, 4, 30, 40), (0.84, -7, 26, 26), (0.64, 8, 30, 62), (0.62, -4, 27, 46), (0.42, 10, 30, 80), (0.40, -3, 27, 64)):
        base = bone[int(t * 40)]
        s.cell(feather((base[0] + side * (dx - 7), base[1] + 4), side * ang, L, 7.0, -side * 0.10), tone, 1.1, axis=(side, 0.3), gloss=0.7)


def crane(S):
    s = Sheet(S)
    # far wing
    _wing(s, (184, 214), (152, 140), -1, (58, 68, 76, 78, 74, 64, 50), (46, 62), 4)
    # trailing legs
    for a, b, c, e in (((236, 240), (268, 262), (300, 268), (334, 289)), ((226, 244), (256, 270), (284, 281), (312, 301))):
        leg = bez(a, b, c, e)
        s.line(leg, 3.0)
        for tx, ty in ((15, 3), (12, 10), (6, 13)):
            s.line(bez(e, (e[0] + tx * 0.5, e[1] + ty * 0.2), (e[0] + tx * 0.8, e[1] + ty * 0.6), (e[0] + tx, e[1] + ty), 8), 1.6)
    # tail plumes
    for base, ang, L, bend in (((250, 236), 128, 52, 0.16), ((256, 232), 114, 66, 0.20), ((258, 227), 100, 58, 0.18)):
        s.cell(feather(base, ang, L, 9.5, bend), BLACK, 1.4, axis=(0.9, 0.3))
    # body
    body = path((168, 219), ((180, 197), (214, 200), (240, 214)), ((256, 223), (268, 226), (282, 232)),
                ((262, 247), (232, 256), (206, 253)), ((188, 250), (172, 238), (168, 219)))
    s.cell(body, WHITE, 1.6)
    s.line(bez((196, 232), (214, 246), (240, 244), (266, 233)), 1.2)
    # neck: a black ribbon with a white nape
    spine = bez((188, 228), (138, 240), (146, 166), (100, 166), 40)
    top, bot = [], []
    for i, (x, y) in enumerate(spine):
        x2, y2 = spine[min(i + 1, 40)]
        x1, y1 = spine[max(i - 1, 0)]
        dx, dy = x2 - x1, y2 - y1
        m = math.hypot(dx, dy) or 1
        w = 5.0 + 9.5 * (1 - i / 40) ** 1.7
        top.append((x - dy / m * w, y + dx / m * w))
        bot.append((x + dy / m * w, y - dx / m * w))
    # bot is the upper (nape) side when travelling leftwards
    s.cell(top + bot[::-1], BLACK, 1.5, axis=(0.3, 0.95))
    nape = [((a[0] * 0.30 + b[0] * 0.70), (a[1] * 0.30 + b[1] * 0.70)) for a, b in zip(top, bot)]
    s.cell(nape[:31] + bot[:31][::-1], WHITE, 1.1, gloss=0.5)
    # beak, head, crown and eye
    s.cell(path((92, 163), ((78, 165), (64, 170), (50, 178)), ((66, 177), (80, 174), (94, 172))), HORN, 1.2)
    s.cell(path((88, 168), ((88, 156), (104, 154), (110, 164)), ((110, 174), (92, 178), (88, 168))), WHITE, 1.4)
    s.cell(path((92, 160), ((95, 153), (107, 154), (108, 162)), ((102, 160), (97, 160), (92, 160))), RED, 1.0)
    s.dot(96.5, 166, 2.6, WIRE)
    s.dot(96.5, 166, 1.5, (10, 12, 22, 255))
    # near wing over the body
    _wing(s, (212, 220), (236, 134), 1, (64, 80, 92, 98, 96, 86, 68), (56, 80), 4)
    calm_centre(s)
    return s


def calm_centre(s):
    """Shade the enamel towards a pale blue-grey near the body, so the hands' centre stays quiet."""
    n = 64
    side = s.fill.width
    m = Image.new("L", (n, n))
    m.putdata([int(255 * max(0.0, 1 - math.hypot((i + 0.5) / n * 438 - 219, (j + 0.5) / n * 438 - 206) / 150) ** 0.8)
               for j in range(n) for i in range(n)])
    m = m.resize((side, side), Image.BICUBIC)
    r, g, b, a = s.fill.split()
    shade = [ch.point(lambda v, f=f: int(v * f)) for ch, f in zip((r, g, b), (0.73, 0.79, 0.91))]
    s.fill = Image.composite(Image.merge("RGBA", shade + [a]), s.fill, m)


# ------------------------------------------------------------------------------------ waves and clouds

def waves(s):
    """Rows of scale waves (seigaiha), each scale three nested enamels; grey, to be tinted."""
    R = 34
    for row in range(8):
        y = 340 + row * 17
        off = 0 if row % 2 == 0 else R
        for i in range(-1, 8):
            x = 15 + i * 2 * R + off
            if abs(x - 219) > 240:
                continue
            for r, cols in ((R, ("#f4f4f4", "#b0b0b0")), (R * 0.69, ("#a8a8a8", "#707070")), (R * 0.38, ("#e4e4e4", "#969696"))):
                half = [(x + r * math.cos(math.radians(a)), y - r * math.sin(math.radians(a))) for a in range(0, 181, 6)]
                s.cell(half + [(x - r, y + 1), (x + r, y + 1)], cols, 0, gloss=0.8)
                s.line(half, 1.4)


def cloud(s, x, y, w, flip=1):
    """A ruyi cloud: three rounded heads over a long tapering tail, with a curl inside each head."""
    def P(u, v):
        return (x + flip * u * w, y + v * w)
    pts = path(P(-0.62, 0.13), (P(-0.40, 0.11), P(-0.36, 0.08), P(-0.30, 0.04)),
               (P(-0.42, -0.06), P(-0.32, -0.20), P(-0.17, -0.13)),
               (P(-0.18, -0.33), P(0.17, -0.34), P(0.18, -0.13)),
               (P(0.34, -0.23), P(0.52, -0.06), P(0.38, 0.05)),
               (P(0.52, 0.09), P(0.44, 0.20), P(0.28, 0.16)),
               (P(0.05, 0.12), P(-0.32, 0.19), P(-0.62, 0.13)))
    s.cell(pts, ("#ffffff", "#a6a6a6"), 1.6, axis=(0.1, 1))
    for cu, cv, r, turn in ((0.01, -0.09, 0.115, 1), (-0.21, -0.02, 0.068, -1), (0.28, 0.01, 0.072, 1)):
        spiral = []
        for i in range(40):
            t = i / 39
            a = math.radians(90 + turn * t * 430)
            rr = r * w * (1 - 0.72 * t)
            spiral.append((x + flip * cu * w + flip * math.cos(a) * rr, y + cv * w + math.sin(a) * rr))
        s.line(spiral, 1.3)


def scenery(S):
    """Returns (wave enamel, cloud enamel, their wires) as separate layers."""
    a, b = Sheet(S), Sheet(S)
    waves(a)
    cloud(b, 92, 280, 108)
    cloud(b, 350, 263, 90, -1)
    cloud(b, 372, 164, 50)
    cm = b.fill.getchannel("A")
    a.wire.paste((0, 0, 0, 0), (0, 0), cm)
    a.fill.paste((0, 0, 0, 0), (0, 0), cm)
    a.wire.alpha_composite(b.wire)
    return circle_clip(a.out(a.fill)), circle_clip(b.out(b.fill)), circle_clip(a.out(a.wire))


# ------------------------------------------------------------------------------------ sky and case

def sky(S):
    """Grey enamel sky (tinted): three broad wind cells, deeper towards the top."""
    n = S
    g = Image.new("L", (64, 64))
    g.putdata([int(112 + 120 * max(0.0, min(1.0, j / 56)) ** 1.1 - 34 * (math.hypot(i - 31.5, j - 31.5) / 45) ** 3)
               for j in range(64) for i in range(64)])
    g = g.resize((n, n), Image.BICUBIC)
    z = S / 438
    bands = Image.new("L", (S * 2, S * 2), 0)
    d = ImageDraw.Draw(bands)
    for i, (p0, p1, p2, p3) in enumerate(WIND):
        edge = bez(p0, p1, p2, p3, 60)
        below = edge + [(460, 460), (-20, 460)]
        d.polygon([(x * z * 2, y * z * 2) for x, y in below], fill=(14, 3, 20)[i])
    g = ImageChops.add(g, bands.resize((S, S), Image.LANCZOS))
    rnd = random.Random(8)
    mott = Image.new("L", (73, 73))
    mott.putdata([rnd.randrange(118, 139) for _ in range(73 * 73)])
    g = ImageChops.add(g, mott.resize((S, S), Image.BICUBIC), 1.0, -128)
    return g.convert("RGBA")


WIND = [((-10, 118), (90, 70), (170, 160), (460, 92)),
        ((-10, 196), (130, 290), (300, 120), (460, 196)),
        ((-10, 262), (100, 236), (260, 330), (460, 232))]


def wind_wires(S):
    s = Sheet(S)
    for p0, p1, p2, p3 in WIND:
        s.line(bez(p0, p1, p2, p3, 60), 1.0)
    w = s.out(s.wire)
    w.putalpha(w.getchannel("A").point(lambda v: v * 120 // 255))
    return circle_clip(w)


def horizon_light(S):
    m = Image.new("L", (1, S))
    m.putdata([int(235 * math.exp(-((y / S - 0.76) / 0.17) ** 2)) for y in range(S)])
    out = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    out.putalpha(m.resize((S, S)))
    return circle_clip(out)


def gloss(S):
    """The glaze as a whole: one soft reflection, and the bezel's shadow on the enamel."""
    c = S / 2
    R = S * 0.455
    M = Image.new("L", (S, S), 0)
    ImageDraw.Draw(M).ellipse((c - R, c - R, c + R, c + R), fill=255)
    M2 = Image.new("L", (S, S), 0)
    ImageDraw.Draw(M2).ellipse((c - R + 34, c - R + 56, c + R + 34, c + R + 56), fill=255)
    cres = ImageChops.multiply(ImageChops.subtract(M, M2).filter(ImageFilter.GaussianBlur(12)), M)
    out = Image.new("RGBA", (S, S), (240, 248, 255, 0))
    out.putalpha(cres.point(lambda v: v * 30 // 255))
    edge = ImageChops.multiply(ImageChops.subtract(M, ImageChops.offset(M, 4, 7)).filter(ImageFilter.GaussianBlur(4)), M)
    sh = Image.new("RGBA", (S, S), (0, 0, 8, 0))
    sh.putalpha(edge.point(lambda v: min(255, v * 2) * 165 // 255))
    out.alpha_composite(sh)
    return out


GOLD = [(0, "#3f2b0b"), (0.3, "#80601f"), (0.55, "#c59c4c"), (0.78, "#efd28c"), (1, "#fff7da")]


def _gold(v):
    return tuple(int(x) for x in ramp(GOLD, v)) + (255,)


def bezel(S):
    c = S / 2
    k = 4
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def ring(r0, r1, base, amp):
        bands = max(4, int((r1 - r0) * 2))
        for i in range(240):
            a = i * 1.5
            lam = math.cos(math.radians(a + 40))
            two = math.cos(math.radians(2 * (a + 40)))
            for q in range(bands):
                f = (q + 0.5) / bands
                v = base + 0.22 * math.sin(f * math.pi) + amp * lam * (f - 0.5) * 2 + 0.14 * two + 0.07 * lam
                ra, rb = r0 + (r1 - r0) * q / bands, r0 + (r1 - r0) * (q + 1) / bands + 0.3
                pts = [polar(c, c, ra, a), polar(c, c, rb, a), polar(c, c, rb, a + 1.9), polar(c, c, ra, a + 1.9)]
                d.polygon([(x * k, y * k) for x, y in pts], fill=_gold(v))

    ring(S * 0.4540, S * 0.4700, 0.40, -0.30)
    ring(S * 0.4700, S * 0.5000, 0.52, 0.26)
    for r, w in ((0.4540, 1.2), (0.4712, 1.4)):
        d.ellipse([(c - S * r) * k, (c - S * r) * k, (c + S * r) * k, (c + S * r) * k], outline=(50, 34, 8, 255), width=round(w * k))
    n = 120  # a beaded wire seated against the enamel
    for i in range(n):
        x, y = polar(c, c, S * 0.4610, i * 360 / n)
        for r, v, o in ((3.4, 0.22, 0.4), (2.9, 0.62, 0), (1.7, 0.86, -0.6), (0.7, 1.0, -0.9)):
            d.ellipse([(x + o - r) * k, (y + o - r) * k, (x + o + r) * k, (y + o + r) * k], fill=_gold(v))
    return im.resize((S, S), Image.LANCZOS)


def markers(S):
    c = S / 2
    k = 4
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for h in range(12):
        x, y = polar(c, c, S * 0.424, h * 30)
        R = 7.0 if h % 3 == 0 else 4.2

        def E(o, r):
            return [(x + o - r) * k, (y + o - r) * k, (x + o + r) * k, (y + o + r) * k]
        d.ellipse(E(1.8, R + 1.2), fill=(0, 4, 20, 120))
        d.ellipse(E(0, R + 1.1), fill=(40, 26, 4, 255))
        for f, v, o in ((1.0, 0.45, 0), (0.82, 0.70, -0.05), (0.56, 0.86, -0.16), (0.24, 1.0, -0.30)):
            d.ellipse(E(o * R, R * f), fill=_gold(v))
    return im.resize((S, S), Image.LANCZOS)


# ------------------------------------------------------------------------------------ hands

def leaf_outline(S, L, w, tail):
    """A willow leaf on a slim stem: (points) for a hand pointing at 12, pivot at the centre."""
    c = S / 2

    def P(x, r):
        return (c + x, c - r)
    right = path(P(0, L), (P(w * 0.45, L * 0.86), P(w * 1.04, L * 0.72), P(w, L * 0.55)),
                 (P(w * 0.92, L * 0.40), P(3.0, L * 0.34), P(2.8, L * 0.24)),
                 (P(2.6, L * 0.14), P(2.8, L * 0.05), P(3.2, 0)),
                 (P(3.4, -tail * 0.3), P(1.8, -tail * 0.5), P(3.0, -tail * 0.62)),
                 (P(6.6, -tail * 0.78), P(3.0, -tail * 0.96), P(0, -tail)))
    left = [(2 * c - x, y) for x, y in right[::-1]]
    return right + left[1:]


def _leaf_masks(S, L, w, tail, rim, k=4):
    """The navy core and, grown evenly from it on every side, the outline of the gold rim."""
    N = S * k
    pts = [(x * k, y * k) for x, y in leaf_outline(S, L, w, tail)]
    core = Image.new("L", (N, N), 0)
    ImageDraw.Draw(core).polygon(pts, fill=255)
    r = max(1, round(rim * k))
    disc = core.copy()
    for i in range(32):  # round dilation: the core stamped all round a circle of the rim's width
        a = i * math.pi / 16
        disc = ImageChops.lighter(disc, ImageChops.offset(core, round(r * math.cos(a)), round(r * math.sin(a))))
    return core, disc


def leaf_hand(S, L, w, tail):
    """Deep navy lacquer leaf with an even bright gold rim of 3 px (at 438)."""
    core, outer = _leaf_masks(S, L, w, tail, S * 3.0 / 438)
    N = outer.width
    out = Image.new("RGBA", (N, N), (4, 6, 18, 0))
    key = ImageChops.lighter(outer.filter(ImageFilter.MaxFilter(7)), outer)  # hairline that parts gold from white
    out.putalpha(key.point(lambda v: v * 150 // 255))
    gold = Image.new("RGBA", (N, N), (250, 214, 122, 255))
    gold.putalpha(outer)
    out.alpha_composite(gold)
    lacquer = Image.new("RGBA", (N, N), (9, 14, 40, 255))
    c = N // 2
    ImageDraw.Draw(lacquer).line([c, c - int(L * 0.80 * 4), c, c - int(L * 0.40 * 4)], fill=(52, 72, 128, 255), width=6)  # the lacquer's gleam
    lacquer.putalpha(core)
    out.alpha_composite(lacquer)
    return out.resize((S, S), Image.LANCZOS)


# ------------------------------------------------------------------------------------ always-on

def _field(S, fn, n=73):
    """A smooth brightness field: fn(x, y) in 438 px units, 0-1."""
    m = Image.new("L", (n, n))
    m.putdata([round(255 * max(0.0, min(1.0, fn((i + 0.5) / n * 438, (j + 0.5) / n * 438)))) for j in range(n) for i in range(n)])
    return m.resize((S, S), Image.BICUBIC)


def _smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _dim(im, level, field=None, floor=4):
    """Lights turned down: RGB over black times level and a smooth field, dithered, with a small floor
    taken off so that every fade reaches true black without an edge. Returns an opaque-on-black cut-out."""
    im = im.convert("RGBA")
    rgb = Image.new("RGB", im.size, (0, 0, 0))
    rgb.paste(im, (0, 0), im)
    rgb = rgb.point([round(v * level) for v in range(256)] * 3)
    if field is not None:
        rgb = ImageChops.multiply(rgb, Image.merge("RGB", [field] * 3))
    rnd = random.Random(5)
    noise = Image.frombytes("L", im.size, bytes(rnd.choice((0, 1, 1, 2)) for _ in range(im.width * im.height)))
    rgb = ImageChops.add(rgb, Image.merge("RGB", [noise] * 3), 1.0, -1)
    rgb = ImageChops.subtract(rgb, Image.new("RGB", im.size, (floor,) * 3))
    out = rgb.convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


def night_leaf(S, L, w, tail):
    """Always-on: the same leaf hand, solid: navy enamel inside the same gold rim, lit from the upper left."""
    core, outer = _leaf_masks(S, L, w, tail, S * 3.0 / 438)
    N = outer.width
    halo = Image.new("RGBA", (N, N), (0, 0, 0, 255))
    halo.putalpha(outer)
    out = silhouette_shadow(halo, 7, 235)
    ramp_y = Image.linear_gradient("L").resize((N, N))
    gold = Image.composite(Image.new("RGBA", (N, N), (186, 148, 76, 255)), Image.new("RGBA", (N, N), (244, 214, 136, 255)), ramp_y)
    gold.putalpha(outer)
    out.alpha_composite(gold)
    navy = Image.composite(Image.new("RGBA", (N, N), (20, 30, 70, 255)), Image.new("RGBA", (N, N), (40, 58, 112, 255)), ramp_y)
    c = N // 2
    ImageDraw.Draw(navy).line([c, c - int(L * 0.80 * 4), c, c - int(L * 0.40 * 4)], fill=(76, 100, 164, 255), width=6)
    navy.putalpha(core)
    out.alpha_composite(navy)
    return out.resize((S, S), Image.LANCZOS)


# each cell keeps its lit end and lets its shaded end sink (alpha untouched)
_deepen = [round(255 * (v / 255) ** 1.7) for v in range(256)] * 3 + list(range(256))


def night(S, fill, wire, wave, clouds, wires):
    """The enamel glowing low between gold wires that catch the light unevenly."""
    def lamp(x, y):  # one light from the upper left, over the crane
        return 1.12 - 0.95 * _smooth((math.hypot(x - 145, y - 115) - 30) / 170)

    def sea(x, y):  # only the upper waves and the clouds, gone before the sides and the bottom
        side = _smooth((206 - abs(x - 219)) / 110)
        return side * (1.0 - _smooth((y - 312) / 62))

    def cloud_fade(x, y):
        return _smooth((212 - math.hypot(x - 219, y - 219)) / 70)

    enamel = fill.copy()
    a = enamel.getchannel("A")
    lift = Image.new("RGB", enamel.size, (3, 7, 24))  # the black enamel still holds a deep blue
    enamel = ImageChops.add(enamel.convert("RGB"), lift).convert("RGBA")
    enamel.putalpha(a)
    bird = _dim(enamel.point(_deepen), 0.37, _field(S, lamp))
    bird.alpha_composite(_dim(wire, 0.52, _field(S, lamp)))
    shade = silhouette_shadow(bird, 0.6, 255)
    shade.alpha_composite(bird)

    cm = clouds.getchannel("A")
    is_cloud = cm.point(lambda v: 255 if v > 8 else 0).filter(ImageFilter.MaxFilter(5))
    sea_field = _field(S, sea)
    cloud_field = _field(S, cloud_fade)
    both = Image.composite(cloud_field, sea_field, is_cloud)
    return {"aod_wave": _dim(wave, 0.12, sea_field), "aod_cloud": _dim(clouds, 0.085, cloud_field),
            "aod_wires": _dim_wires(wires, both), "aod_bird": shade}


def _dim_wires(wires, field):
    """Gold wire whose brightness follows the field; where it dies away it turns clear, not black."""
    out = _dim(wires, 0.17, field)
    out.putalpha(ImageChops.multiply(wires.getchannel("A"), field.point(lambda v: min(255, v * 3))))
    return out


def night_bezel(S):
    """The gold bezel where the lamp still reaches it: a soft crescent at the upper left."""
    def f(x, y):
        a = math.degrees(math.atan2(x - 219, 219 - y))  # -45 is the upper left
        return _smooth(1 - abs((a + 38 + 180) % 360 - 180) / 62)
    return _dim(bezel(S), 0.13, _field(S, f, 147), floor=5)


def build(S):
    bird = crane(S)
    wave, clouds, wires = scenery(S)
    # the crane is moved right so that beak to toes sits on the centre line
    move = lambda im: im.transform(im.size, Image.AFFINE, (1, 0, -round(S * 14 / 438), 0, 1, 0))
    fill, wire = move(bird.out(bird.fill)), move(bird.out(bird.wire))
    art = fill.copy()
    art.alpha_composite(wire)
    sh = Image.new("RGBA", art.size, (0, 4, 30, 0))
    sh.putalpha(ImageChops.offset(art.getchannel("A"), 6, 10).filter(ImageFilter.GaussianBlur(5)).point(lambda v: v * 120 // 255))
    sh.alpha_composite(art)
    imgs = {"sky": sky(S), "horizon": horizon_light(S), "wind": wind_wires(S), "wave": wave, "cloud": clouds,
            "wires": wires, "crane": sh, "gloss": gloss(S), "bezel": bezel(S), "markers": markers(S),
            "cap": metal_cap(S, S * 0.023, [(0, "#7a581a"), (0.5, "#e2bc68"), (1, "#fff6d2")], rim="#14102a")}
    imgs.update(night(S, fill, wire, wave, clouds, wires))
    imgs["aod_bezel"] = night_bezel(S)
    imgs["aod_marks"] = _dim(markers(S), 0.74, floor=0)
    imgs["aod_cap"] = _dim(imgs["cap"], 0.85, floor=0)
    H = (S * 0.258, S * 0.0205, S * 0.064)
    M = (S * 0.398, S * 0.0148, S * 0.080)
    imgs["hour"] = leaf_hand(S, *H)
    imgs["minute"] = leaf_hand(S, *M)
    imgs["hour_sh"] = silhouette_shadow(imgs["hour"], 3.4, 145)
    imgs["minute_sh"] = silhouette_shadow(imgs["minute"], 3.6, 135)
    imgs["hour_aod"] = night_leaf(S, *H)
    imgs["minute_aod"] = night_leaf(S, *M)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    # one slow breath every twelve seconds: the crane rides up and down by a few pixels
    bob = f'<Transform target="y" value="{round(S * 0.009)} * sin([SECOND_MILLISECOND] * 0.5235988)"/>'
    configs, strings = theme_config(THEMES, label="Enamel")
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("sky", S), 0),
            tinted(full_image("horizon", S), 3),
            full_image("wind", S),
            tinted(full_image("wave", S), 1),
            tinted(full_image("cloud", S), 2),
            full_image("wires", S),
            full_image("crane", S, bob),
            full_image("gloss", S),
            full_image("bezel", S),
            full_image("markers", S),
            shadow_part("hour_sh", S, hour_expr, 4, 6),
            rotating("hour", S, hour_expr),
            shadow_part("minute_sh", S, min_expr, 5, 8),
            rotating("minute", S, min_expr),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("aod_wave", S), 1),
            tinted(full_image("aod_cloud", S), 2),
            full_image("aod_wires", S),
            full_image("aod_bird", S),
            full_image("aod_bezel", S),
            full_image("aod_marks", S),
            hands(S, "hour_aod", "minute_aod"),
            full_image("aod_cap", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("cloisonne", S, "10:08:32", spec=spec).convert("RGB")
    return spec
