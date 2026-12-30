"""Botanic: a midnight herbarium. A wreath of pressed ferns, olive sprigs, small white blossoms and a few
dusty-pink buds frames a calm, empty centre, layered as if under glass and fading into the dark. Slim
antique-brass leaf hands, brass pin-heads at the hours, a small serif date, and a single bead of dew that
travels once a minute round the inner edge."""
from faces.lib import *
from faces.lib import _col
from faces.guilloche import night_hand

NAME = "Botanic"
CLOCK = "ANALOG"

# ground tint
THEMES = [
    ("Midnight fern", ["#1b3024"]),
    ("Indigo night", ["#1e2740"]),
    ("Plum dusk", ["#34202f"]),
]

K = 3


def ground(S):
    """Greyscale cloth-like ground with a faint pool of light, tinted live."""
    n = S // 2
    im = Image.new("L", (n, n))
    px = im.load()
    for y in range(n):
        for x in range(n):
            u, v = x / n, y / n
            d = math.hypot(u - 0.44, v - 0.40)
            t = max(0.0, min(1.0, d / 0.66))
            val = 222 - 150 * t * t * (3 - 2 * t)
            val += 26 * (vnoise3(u * 7, v * 7, 0.5, 8) - 0.5) + 12 * (vnoise3(u * 40, v * 40, 1.5, 9) - 0.5)
            px[x, y] = int(max(0, min(255, val)))
    g = im.resize((S, S), Image.BICUBIC)
    noise = Image.frombytes("L", (S, S), random.Random(4).randbytes(S * S)).point(lambda v: 122 + v // 22)
    return ImageChops.add(g, noise, 1, -128).convert("RGBA")


def shade(col, f):
    return tuple(int(max(0, min(255, v * f))) for v in col) + (255,)


class Sheet:
    """One pressed layer of the wreath, drawn supersampled in watch coordinates."""

    def __init__(self, S):
        self.S = S
        self.u = S / 438
        self.im, self.d = canvas(S, K)

    def poly(self, pts, fill):
        self.d.polygon([(x * K, y * K) for x, y in pts], fill=fill)

    def line(self, pts, fill, width):
        self.d.line([(x * K, y * K) for x, y in pts], fill=fill, width=max(1, round(width * self.u * K)), joint="curve")

    def dot(self, x, y, r, fill):
        self.d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=fill)

    def leaf(self, x, y, ang, length, width, col, vein=True, curl=0.0):
        """Lanceolate leaf from (x, y) toward `ang`; the two halves catch the light differently."""
        a = math.radians(ang - 90)
        ux, uy = math.cos(a), math.sin(a)
        nx, ny = -uy, ux
        mid, left, right = [], [], []
        for i in range(17):
            t = i / 16
            bend = curl * length * t * t
            mx, my = x + ux * length * t + nx * bend, y + uy * length * t + ny * bend
            w = width / 2 * math.sin(math.pi * t ** 0.85) ** 0.9
            mid.append((mx, my))
            left.append((mx + nx * w, my + ny * w))
            right.append((mx - nx * w, my - ny * w))
        lit = 0.14 * (nx * -0.6 + ny * -0.8)  # light from the upper left
        self.poly(mid + left[::-1], shade(col, 1.0 + lit))
        self.poly(mid + right[::-1], shade(col, 0.90 - lit))
        if vein:
            self.line(mid[:-2], shade(col, 1.38), 0.7)

    def sprig(self, x, y, ang, length, col, rnd, leaf_len=17, curl=0.25, stem=(96, 92, 58)):
        """Olive twig: narrow paired leaves along a curving stem."""
        u = self.u
        pts, a = [(x, y)], ang
        n = 8
        for i in range(n):
            a += curl * 90 / n
            x, y = polar(x, y, length / n, a)
            pts.append((x, y))
        self.line(pts, shade(stem, 0.9), 1.4)
        for i in range(1, n + 1):
            px, py = pts[i]
            x0, y0 = pts[i - 1]
            h = math.degrees(math.atan2(py - y0, px - x0)) + 90
            size = leaf_len * u * (1.05 - 0.4 * i / n)
            for sg in (-1, 1):
                if rnd.random() < 0.86:
                    self.leaf(px, py, h + sg * rnd.uniform(34, 56), size * rnd.uniform(0.85, 1.15), size * 0.34,
                              tuple(int(v * rnd.uniform(0.88, 1.12)) for v in col), curl=sg * -0.08)
        self.leaf(*pts[-1], a, leaf_len * u * 0.72, leaf_len * u * 0.25, col)

    def frond(self, x, y, ang, length, col, rnd, curl=0.35):
        """Pressed fern: a tapering rachis with rows of pinnae, each scalloped into pinnules."""
        u = self.u
        n = 15
        pts, a = [(x, y)], ang
        for i in range(n):
            a += curl * 100 / n * (0.5 + i / n)
            x, y = polar(x, y, length / n, a)
            pts.append((x, y))
        for i in range(1, n):
            t = i / n
            px, py = pts[i]
            x0, y0 = pts[i - 1]
            h = math.degrees(math.atan2(py - y0, px - x0)) + 90
            size = length * 0.27 * math.sin(math.pi * (0.16 + 0.82 * t)) ** 1.1 * (1 - 0.35 * t)
            c = tuple(int(v * rnd.uniform(0.9, 1.1)) for v in col)
            for sg in (-1, 1):
                pa = h + sg * (68 - 22 * t) + rnd.uniform(-5, 5)
                self.leaf(px, py, pa, size, size * 0.24, c, curl=sg * -0.10)
                for j in range(1, 5):  # pinnules
                    s = j / 5.4
                    qx, qy = polar(px, py, size * s, pa - sg * 3 * s)
                    for sq in (-1, 1):
                        self.leaf(qx, qy, pa + sq * 52, size * 0.21 * (1 - 0.5 * s), size * 0.10 * (1 - 0.4 * s), c, vein=False)
        self.line(pts, shade(col, 1.25), 1.2)

    def blossom(self, x, y, r, rot, rnd):
        u = self.u
        for i in range(5):
            a = rot + i * 72 + rnd.uniform(-6, 6)
            rr = r * rnd.uniform(0.9, 1.08)
            pts = [(x, y)]
            for j in range(13):
                t = j / 12
                da = -40 + 80 * t
                reach = rr * (0.80 + 0.22 * math.sin(math.pi * t) ** 0.6 - 0.05 * math.exp(-((t - 0.5) / 0.08) ** 2))
                pts.append(polar(x, y, reach, a + da))
            lit = math.cos(math.radians(a + 40))  # petals facing the upper left are brighter
            self.poly(pts, shade((226, 226, 214), 1.0 + 0.09 * lit - (0.07 if i % 2 else 0)))
            self.line([polar(x, y, rr * 0.2, a), polar(x, y, rr * 0.68, a)], (182, 186, 168, 255), 0.6)
        self.dot(x, y, r * 0.27, (150, 150, 84, 255))
        for i in range(7):
            px, py = polar(x, y, r * 0.34, rot + i * 51.4)
            self.line([(x, y), (px, py)], (178, 150, 74, 255), 0.5)
            self.dot(px, py, 0.9 * u, (228, 188, 92, 255))

    def bud(self, x, y, ang, length, rnd):
        """Dusty-pink bud on a short stalk, cupped by two sepals."""
        bx, by = polar(x, y, length * 0.95, ang)
        self.line([(x, y), polar(x, y, length * 0.5, ang + 8), (bx, by)], (104, 100, 66, 255), 1.3)
        for da, col, sc in ((-13, (176, 112, 116), 0.95), (13, (192, 126, 128), 0.95), (0, (214, 154, 150), 1.05)):
            self.leaf(bx, by, ang + da, length * 0.72 * sc, length * 0.38 * sc, col, vein=False)
        self.leaf(*polar(bx, by, length * 0.06, ang - 6), ang - 14, length * 0.46, length * 0.20, (100, 112, 68), vein=False, curl=0.2)
        self.leaf(*polar(bx, by, length * 0.06, ang + 6), ang + 16, length * 0.40, length * 0.18, (86, 100, 62), vein=False, curl=-0.2)

    def done(self):
        return down(self.im, self.S)


def pressed(layer, S, dim, blur, shadow=0.0, off=0.012, soft=0.010):
    """Settle a layer under the glass: dim it, soften it, and cast its shadow downward."""
    a = layer.getchannel("A")
    rgb = layer.convert("RGB").point(lambda v: int(v * dim))
    lay = rgb.convert("RGBA")
    lay.putalpha(a)
    if blur:
        lay = lay.convert("RGBa").filter(ImageFilter.GaussianBlur(blur * S / 438)).convert("RGBA")
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    if shadow:
        out.paste((0, 4, 2, 255), (round(S * off * 0.7), round(S * off)), a)
        sa = out.getchannel("A").point(lambda v: int(v * shadow)).filter(ImageFilter.GaussianBlur(S * soft))
        out.putalpha(sa)
    out.alpha_composite(lay)
    return out


def wreath(S):
    c = S / 2
    u = S / 438
    rnd = random.Random(31)

    def at(deg, r):
        return polar(c, c, r * u, deg)

    # deepest layer: shadowy ferns, nearly lost in the ground
    back = Sheet(S)
    for i in range(16):
        deg = i * 22.5 + rnd.uniform(-7, 7)
        x, y = at(deg, rnd.uniform(196, 212))
        back.frond(x, y, deg + rnd.choice((84, 96, 104)), rnd.uniform(82, 108) * u, (66, 104, 78), rnd, curl=rnd.uniform(0.25, 0.45))
    # middle: the ferns and olive that make the ring, all turning clockwise
    mid = Sheet(S)
    for deg, r, ln in ((212, 196, 118), (252, 204, 96), (292, 200, 84), (30, 198, 116), (72, 204, 92), (140, 202, 100), (335, 207, 76), (108, 205, 86), (6, 206, 80), (176, 208, 72)):
        x, y = at(deg, r)
        mid.frond(x, y, deg + 94, ln * u, rnd.choice(((86, 128, 86), (100, 136, 90), (76, 122, 96))), rnd, curl=0.34)
    for deg, r, ln in ((196, 176, 76), (270, 188, 80), (318, 182, 90), (8, 194, 68), (52, 178, 82), (104, 186, 92), (160, 186, 70), (346, 190, 62), (78, 192, 60), (228, 186, 70)):
        x, y = at(deg, r)
        mid.sprig(x, y, deg + 82, ln * u, rnd.choice(((124, 142, 108), (140, 154, 122), (108, 130, 96))), rnd, curl=0.3)
    # front: smaller sprigs, blossoms and buds, grouped so the ring breathes
    front = Sheet(S)
    for deg, r, ln, turn in ((232, 190, 50, 100), (246, 196, 40, -96), (44, 192, 46, 108), (26, 190, 38, -92),
                             (128, 192, 42, 96), (306, 196, 40, -100), (164, 198, 36, 98),
                             (352, 197, 34, 100), (92, 194, 36, 102), (110, 198, 30, -94)):
        x, y = at(deg, r)
        front.sprig(x, y, deg + turn, ln * u, (150, 164, 126), rnd, leaf_len=14, curl=0.2 if turn > 0 else -0.2)
    for deg, r, ang, ln in ((219, 193, 318, 26), (253, 184, 12, 22), (48, 186, 148, 25), (20, 196, 66, 19),
                            (126, 184, 226, 21), (322, 196, 20, 18), (228, 204, 268, 17)):
        x, y = at(deg, r)
        front.bud(x, y, ang, ln * u, rnd)
    for deg, r, size in ((236, 182, 17), (225, 199, 11), (249, 199, 9), (40, 184, 16), (30, 202, 10), (54, 196, 8.5),
                         (130, 197, 12.5), (116, 196, 7.5), (310, 190, 11), (170, 193, 8)):
        x, y = at(deg, r)
        front.leaf(x, y, deg + 150, size * 2.0 * u, size * 0.8 * u, (92, 118, 78))
        front.leaf(x, y, deg - 130, size * 1.8 * u, size * 0.75 * u, (104, 128, 84))
        front.blossom(x, y, size * u, rnd.uniform(0, 72), rnd)
    for i in range(46):  # tiny white florets and seed heads scattered through the green
        deg = rnd.choice((235, 40, 128, 312)) + rnd.gauss(0, 17)
        x, y = at(deg, rnd.uniform(172, 208))
        if i % 3:
            front.dot(x, y, rnd.uniform(1.1, 2.1) * u, (214, 214, 196, 255))
        else:
            front.dot(x, y, rnd.uniform(1.0, 1.7) * u, (196, 164, 100, 255))

    out = pressed(back.done(), S, 0.42, 1.3)
    out.alpha_composite(pressed(mid.done(), S, 0.76, 0.35, shadow=0.75, off=0.020, soft=0.013))
    out.alpha_composite(pressed(front.done(), S, 0.94, 0, shadow=0.70, off=0.012, soft=0.008))
    # fade into the dark toward the calm centre, and a touch at the very edge
    n = 110
    m = Image.new("L", (n, n))
    px = m.load()
    for y in range(n):
        for x in range(n):
            r = math.hypot(x + 0.5 - n / 2, y + 0.5 - n / 2) / (n / 2)
            t = max(0.0, min(1.0, (r - 0.61) / 0.18))
            v = t * t * (3 - 2 * t)
            v *= 1 - 0.28 * max(0.0, min(1.0, (r - 0.92) / 0.08))
            px[x, y] = int(255 * v)
    out.putalpha(ImageChops.multiply(out.getchannel("A"), m.resize((S, S), Image.BICUBIC)))
    # the glass: one faint diagonal reflection from the upper left
    g, gd = canvas(S, 1)
    gd.arc([S * 0.045, S * 0.045, S * 0.955, S * 0.955], 188, 262, fill=(215, 232, 225, 38), width=round(S * 0.022))
    out.alpha_composite(g.filter(ImageFilter.GaussianBlur(S * 0.012)))
    return out


BRASS_LIT, BRASS, BRASS_DARK = (244, 218, 156), (196, 160, 98), (136, 104, 58)


def pins(S):
    """Brass pin-heads at the twelve hours; the quarters are larger."""
    c = S / 2
    k = 4
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for h in range(12):
        x, y = polar(c, c, S * 0.318, h * 30)
        r = S * (0.0092 if h % 3 == 0 else 0.0058)
        for i in range(10):
            t = i / 9
            rr = r * (1 - 0.72 * t)
            ox, oy = -r * 0.28 * t, -r * 0.34 * t
            col = tuple(int(lerp(a, b, t)) for a, b in zip(BRASS_DARK, (255, 238, 190)))
            d.ellipse([(x + ox - rr) * k, (y + oy - rr) * k, (x + ox + rr) * k, (y + oy + rr) * k], fill=col + (255,))
    out = im.resize((S, S), Image.LANCZOS)
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 150), (1, 2), out.getchannel("A"))
    sh = sh.filter(ImageFilter.GaussianBlur(S * 0.004))
    sh.alpha_composite(out)
    return sh


def leaf_outline(S, length, width, neck):
    """Blade of the hand: a slim leaf from `neck` to the tip."""
    c = S / 2
    left = []
    for i in range(33):
        t = i / 32
        y = c - neck - (length - neck) * t
        w = width / 2 * math.sin(math.pi * min(1.0, t ** 0.78)) ** 0.95 * (1 - 0.18 * t)
        left.append((c - w, y))
    return left, [(2 * c - x, y) for x, y in left]


def leaf_hand(S, length, width, neck, stem, tail):
    c = S / 2
    k = 4
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def P(pts):
        return [(x * k, y * k) for x, y in pts]
    left, right = leaf_outline(S, length, width, neck)
    axis = [(c, y) for _, y in left]
    d.polygon(P([(c - stem / 2, c + tail), (c - stem * 0.38, c - neck - 3), (c + stem * 0.38, c - neck - 3), (c + stem / 2, c + tail)]),
              fill=BRASS + (255,))
    d.line(P([(c - stem * 0.2, c + tail - 2), (c - stem * 0.16, c - neck)]), fill=BRASS_LIT + (255,), width=int(1.0 * k))
    r = stem * 0.95
    d.ellipse([(c - r) * k, (c + tail - r) * k, (c + r) * k, (c + tail + r) * k], outline=BRASS + (255,), width=int(1.6 * k))
    d.polygon(P(axis + left[::-1]), fill=BRASS_LIT + (255,))
    d.polygon(P(axis + right[::-1]), fill=BRASS + (255,))
    for i in range(5, 27, 5):  # engraved side veins
        y = left[i][1]
        for side, sg, col in ((left, -1, BRASS), (right, 1, BRASS_DARK)):
            ex, ey = side[i + 4]
            d.line(P([(c, y), (c + (ex - c) * 0.72, ey + (y - ey) * 0.3)]), fill=col + (255,), width=int(0.7 * k))
    d.line(P(axis[:-1]), fill=BRASS_DARK + (255,), width=int(0.9 * k))
    d.line(P(right), fill=BRASS_DARK + (255,), width=int(0.8 * k))
    d.line(P(left), fill=(255, 240, 204, 255), width=int(0.9 * k))
    return im.resize((S, S), Image.LANCZOS)


def hand_shadow(S, hand):
    a = hand.getchannel("A").filter(ImageFilter.GaussianBlur(S * 0.007))
    out = Image.new("RGBA", (S, S), (0, 3, 2, 0))
    out.putalpha(a.point(lambda v: v * 165 // 255))
    return out


def soft_floor(img, floor=6, seed=12):
    """Bring a dim layer down to true black continuously: subtract a small floor and dither, never a cut."""
    rgb = img.convert("RGB").point(lambda v: max(0, round((v - floor) * 255 / (255 - floor))))
    lit = rgb.convert("L").point(lambda v: 255 if v else 0)
    noise = Image.frombytes("L", img.size, random.Random(seed).randbytes(img.width * img.height)).point(lambda v: 127 + v % 3)
    grain = ImageChops.add(rgb, Image.merge("RGB", [noise] * 3), 1, -128)
    out = Image.new("RGBA", img.size, (0, 0, 0, 255))
    out.paste(grain, (0, 0), lit)
    return out


def night_wreath(S, lit):
    """Always-on: the same leaves and blossoms in moonlight, brightest at the upper left, falling to black."""
    base = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    base.alpha_composite(lit)
    art = lights_down(base, level=0.96, black=0.115, sat=0.92).convert("RGB")
    n = 110
    m = Image.new("L", (n, n))
    px = m.load()
    for y in range(n):
        for x in range(n):
            u, v = (x + 0.5) / n * 2 - 1, (y + 0.5) / n * 2 - 1
            d = math.hypot(u + 0.62, v + 0.62)  # distance from the moonlit shoulder
            t = max(0.0, min(1.0, (d - 0.45) / 1.75))
            dot = max(0.0, 1 - math.hypot(u + 0.92, v) / 0.34)  # the unread dot sits at nine: ease off there
            px[x, y] = int(255 * (1 - t * t * (3 - 2 * t)) ** 1.15 * (1 - 0.62 * min(1.0, dot * 1.6)))
    fall = m.resize((S, S), Image.BICUBIC)
    out = ImageChops.multiply(art, Image.merge("RGB", [fall.point(lambda v: round(v * 0.90)), fall.point(lambda v: round(v * 0.98)), fall]))
    return soft_floor(out)


def cap(S):
    c = S / 2
    k = 6
    R = S * 0.021
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(18):
        t = i / 17
        r = R * (1 - 0.8 * t)
        ox, oy = -R * 0.26 * t, -R * 0.3 * t
        col = tuple(int(lerp(a, b, t)) for a, b in zip(BRASS_DARK, (255, 240, 196)))
        d.ellipse([(c + ox - r) * k, (c + oy - r) * k, (c + ox + r) * k, (c + oy + r) * k], fill=col + (255,))
    out = im.resize((S, S), Image.LANCZOS)
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 150), (2, 3), out.getchannel("A"))
    sh = sh.filter(ImageFilter.GaussianBlur(S * 0.006))
    sh.alpha_composite(out)
    return sh


def dew(S):
    """A bead of dew at 12 o'clock on the inner edge of the wreath: it travels once a minute."""
    k = 6
    c = S / 2
    y = c - S * 0.352
    r = S * 0.0095
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(14):
        t = i / 13
        rr = r * (1 - 0.6 * t)
        oy = r * 0.30 * t
        col = tuple(int(lerp(a, b, t)) for a, b in zip((92, 128, 118), (214, 238, 228)))
        d.ellipse([(c - rr) * k, (y + oy - rr) * k, (c + rr) * k, (y + oy + rr) * k], fill=col + (235,))
    hr = r * 0.28
    d.ellipse([(c - r * 0.36 - hr) * k, (y - r * 0.40 - hr) * k, (c - r * 0.36 + hr) * k, (y - r * 0.40 + hr) * k], fill=(255, 255, 255, 255))
    return glow(im.resize((S, S), Image.LANCZOS), S * 0.008, 0.9)


def build(S):
    c = S / 2
    u = S / 438
    imgs = {"ground": ground(S), "wreath": wreath(S), "pins": pins(S), "cap": cap(S), "dew": dew(S)}
    H = (S * 0.232, S * 0.066, S * 0.072)
    M = (S * 0.372, S * 0.047, S * 0.165)
    imgs["hour"] = leaf_hand(S, *H, stem=S * 0.017, tail=S * 0.052)
    imgs["minute"] = leaf_hand(S, *M, stem=S * 0.012, tail=S * 0.068)
    imgs["hour_sh"] = hand_shadow(S, imgs["hour"])
    imgs["minute_sh"] = hand_shadow(S, imgs["minute"])
    # always-on: the same wreath in moonlight, the same solid leaf hands, small gold dots
    imgs["hour_aod"] = night_hand(imgs["hour"], lo=92, hi=214, halo=190)
    imgs["minute_aod"] = night_hand(imgs["minute"], lo=92, hi=214, halo=190)
    imgs["cap_aod"] = night_hand(imgs["cap"], lo=70, hi=190, halo=0)
    aod = night_wreath(S, imgs["wreath"])
    ai, ad = canvas(S)
    for h in range(12):
        x, y = polar(c, c, S * 0.318, h * 30)
        r = S * (0.0092 if h % 3 == 0 else 0.0058)
        ad.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=(172, 144, 92, 255))
    aod.alpha_composite(down(ai, S))
    imgs["aod"] = aod

    size = round(25 * u)
    f = font("Fraunces", size, wght=420, opsz=36, soft=50)
    bimgs, bxml, bh = bitmap_font("botanic_date", "".join(sorted(set("0123456789 MonTueWedThuFriSatSun"))), f, hexrgb("#e6cf9c"), pad=0)
    imgs.update(bimgs)
    # Fraunces' word space is very tight at this size: widen it
    sp = bimgs["botanic_date_20"]
    wide = round(sp.width * 1.6)
    imgs["botanic_date_20"] = Image.new("RGBA", (wide, bh), (0, 0, 0, 0))
    bxml = bxml.replace(f'resource="botanic_date_20" width="{sp.width}"', f'resource="botanic_date_20" width="{wide}"')
    # centre the capitals (not the whole line box) on the date line
    box = f.getbbox("H")
    cy = S * 0.668
    date = text(c - S * 0.2, cy - (box[1] + box[3]) / 2, S * 0.4, bh, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"],
                size=bh, color="#ffffff", family="botanic_date", bitmap=True)

    night_date = date.replace('alpha="255"', 'alpha="185"', 1)
    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"

    def turn(res, expr, dx=0, dy=0):
        return part_image(res, dx, dy, S, S, inner=f'<Transform target="angle" value="{xml_escape(expr)}"/>')
    sx, sy = round(S * 0.012), round(S * 0.018)
    configs, strings = theme_config(THEMES, label="Ground")
    scene = "\n    ".join([
        group("active", S, [
            full_image("ground", S).replace("<PartImage ", f'<PartImage tintColor="{cfg(0)}" ', 1),
            full_image("wreath", S),
            full_image("pins", S),
            date,
            full_image("dew", S, SECOND_GLIDE),
            turn("hour_sh", hour_expr, sx, sy),
            turn("hour", hour_expr),
            turn("minute_sh", min_expr, sx, sy),
            turn("minute", min_expr),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            full_image("aod", S),
            night_date,
            turn("hour_aod", hour_expr),
            turn("minute_aod", min_expr),
            full_image("cap_aod", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings, "bitmap_fonts": bxml}
    from mock_face import render
    spec["preview"] = render("botanic", S, "10:08:32", spec=spec).convert("RGB")
    return spec
