"""Sundial: a carved garden dial seen from above. A weathered plate with incised Roman hours and hour
lines, lichen in the sheltered places and a raised bronze gnomon at the centre. The hour is the
gnomon's long soft shadow, the minute a slim bronze pointer and the seconds a small sun that travels
a groove in the rim. Limestone, Bronze or Slate."""
from faces.lib import *
from faces.guilloche import smooth, shadow, silhouette_shadow, facet_hand, tinted, shadow_part, night_hand

NAME = "Sundial"
CLOCK = "ANALOG"

# plate, pointer, cast shadow, first growth, second growth, pointer by moonlight, shadow blade by moonlight
THEMES = [
    ("Limestone", ["#f3e6c6", "#c08c46", "#201a26", "#a7b07c", "#d9a441", "#f2b866", "#dbe4ff"]),
    ("Bronze", ["#c4996a", "#ffe6ac", "#1c0f08", "#6fb59c", "#a7d3bc", "#ffdc8c", "#e2f4ee"]),
    ("Slate", ["#a3aebb", "#f2d596", "#080c14", "#a9b7a2", "#d3cfa4", "#f6d488", "#d2e2ff"]),
]

LABELS = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
NUM_R = 0.372
TRACK_R = 0.4625  # the sun's groove
SHADOW_L = 0.285
MINUTE_L = 0.425


def E(cx, cy, r, k=4):
    return [(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k]


def noise(N, cell, seed):
    n = max(2, int(N / cell) + 3)
    small = Image.frombytes("L", (n, n), random.Random(seed).randbytes(n * n))
    return small.resize((round(n * cell), round(n * cell)), Image.BICUBIC).crop((0, 0, N, N))


def add(g, im, w):
    """g + w * (im - 128)"""
    return ImageChops.add(g, im.point(lambda v: int(128 + (v - 128) * w)), 1, -128)


def white(mask, colour=(255, 255, 255)):
    im = Image.new("RGBA", mask.size, colour + (0,))
    im.putalpha(mask)
    return im


def emboss(height, dx, dy, gain):
    """Signed relief lighting of an L height map, as a 128-centred L image (light from the upper left)."""
    moved = ImageChops.offset(height, dx, dy)
    return ImageChops.subtract(height, moved, 1, 128).point(lambda v: int(max(0, min(255, 128 + (v - 128) * gain))))


# ------------------------------------------------------------------------------------- the plate

def plate(S):
    """Greyscale weathered stone with a moulded rim and the groove the sun runs in."""
    k = 2
    N = S * k
    c = N / 2
    g = Image.new("L", (N, N), 214)
    for im, w in ((noise(N, N * 0.22, 61), 0.20), (noise(N, N * 0.07, 62), 0.14), (noise(N, 14, 63), 0.09), (noise(N, 4, 64), 0.08)):
        g = add(g, im, w)
    # tooled surface: fine grain lit from the upper left
    grain = add(noise(N, 5, 65).point(lambda v: v), noise(N, 2.4, 66), 0.6)
    g = add(g, emboss(grain, 2, 2, 0.55), 0.44)
    d = ImageDraw.Draw(g)
    rnd = random.Random(14)
    px = g.load()
    for _ in range(620):  # pits, each with a lit far wall
        x, y = polar(c, c, c * 0.97 * rnd.random() ** 0.5, rnd.uniform(0, 360))
        r = rnd.choice((0.8, 1.0, 1.0, 1.4, 1.8, 2.6))
        base = px[int(x), int(y)]
        d.ellipse([x - r + 1, y - r + 1, x + r + 1, y + r + 1], fill=min(255, base + 22))
        d.ellipse([x - r, y - r, x + r, y + r], fill=max(0, base - rnd.randint(36, 70)))
    for start, ang, n in ((24, 208, 40), (300, 20, 30), (150, 330, 26)):  # hair cracks running in from the rim
        x, y = polar(c, c, c * 0.93, start)
        pts = [(x, y)]
        a = ang
        for i in range(n):
            a += rnd.uniform(-32, 32) - (a - ang) * 0.3
            x, y = polar(x, y, 4.2, a)
            pts.append((x, y))
        for i in range(len(pts) - 1):
            wid = 2 if i < len(pts) * 0.45 else 1
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            d.line([(x0 + 1.5, y0 + 1.5), (x1 + 1.5, y1 + 1.5)], fill=232, width=wid)
            d.line([(x0, y0), (x1, y1)], fill=112, width=wid)
    g = g.resize((S, S), Image.LANCZOS)

    # relief: moulded rim, sun groove, bevel of the inner step
    def profile(t):
        """height (0..1) across the radius t = r / (S / 2)"""
        h = 0.45
        if t > 0.950:
            h = 0.45 + 0.55 * math.sin(math.pi * min(1.0, (t - 0.950) / 0.052)) ** 0.7
        groove = abs(t - TRACK_R * 2) / 0.022
        if groove < 1:
            h = 0.45 - 0.30 * math.sqrt(1 - groove * groove)
        return h
    u = S / 2
    lx, ly = -0.64, -0.77
    lit = Image.new("L", (S, S), 128)
    lp = lit.load()
    for y in range(S):
        for x in range(S):
            dx, dy = x + 0.5 - u, y + 0.5 - u
            r = math.hypot(dx, dy)
            if r < u * 0.88:
                continue
            slope = (profile((r + 0.7) / u) - profile((r - 0.7) / u)) / 1.4
            face = -slope * (dx * lx + dy * ly) / r
            lp[x, y] = int(max(0, min(255, 128 + face * 620 - (26 if profile(r / u) < 0.3 else 0))))
    g = add(g, lit, 1.0)
    vig = Image.new("L", (S, S), 255)
    v = ImageDraw.Draw(vig)
    for i in range(30):
        t = i / 29
        v.ellipse(E(u - S * 0.05 * t, u - S * 0.07 * t, S * (0.60 - 0.42 * t), 1), fill=int(255 * (0.83 + 0.17 * smooth(0, 1, t))))
    g = ImageChops.multiply(g, vig.filter(ImageFilter.GaussianBlur(14)))
    mask = Image.new("L", (S * 4, S * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, S * 4 - 1, S * 4 - 1), fill=255)
    return Image.merge("RGBA", (g, g, g, down(mask, S)))


def numeral_mask(S, k, size=0.064):
    c = S / 2
    m = Image.new("L", (S * k, S * k), 0)
    f = font("Fraunces", S * size * k, wght=680, opsz=36)
    for h, s in enumerate(LABELS):
        l, t, r, b = f.getbbox(s)
        tile = Image.new("L", (r - l + 12, b - t + 12), 0)
        ImageDraw.Draw(tile).text((6 - l, 6 - t), s, font=f, fill=255)
        ang = h * 30
        turn = ang if not 95 < ang < 265 else ang - 180
        tile = tile.rotate(-turn, resample=Image.BICUBIC, expand=True)
        x, y = polar(c, c, S * NUM_R, ang)
        m.paste(255, (round(x * k - tile.width / 2), round(y * k - tile.height / 2)), tile)
    return m


def engraving(S):
    """Everything cut into the plate: a dark incision with a lit lower lip, ready for any plate colour."""
    k = 4
    c = S / 2
    cut = numeral_mask(S, k)
    d = ImageDraw.Draw(cut)
    fine = Image.new("L", cut.size, 0)
    f = ImageDraw.Draw(fine)

    def P(r, a):
        x, y = polar(c, c, r, a)
        return (x * k, y * k)
    for r, w in ((S * 0.437, 1.3), (S * 0.421, 0.7), (S * 0.318, 1.3), (S * 0.305, 0.7)):
        d.ellipse(E(c, c, r), outline=255, width=round(w * k))
    for h in range(12):  # hour lines
        f.line([P(S * 0.105, h * 30), P(S * 0.305, h * 30)], fill=255, width=round(1.3 * k))
    for h in range(12):  # half hours: a short line and a lozenge between the numerals
        a = h * 30 + 15
        f.line([P(S * 0.215, a), P(S * 0.305, a)], fill=255, width=round(0.9 * k))
        d.polygon([P(S * 0.392, a), P(S * 0.372, a + 1.25), P(S * 0.352, a), P(S * 0.372, a - 1.25)], fill=255)
    for m in range(60):
        five = m % 5 == 0
        d.line([P(S * 0.421, m * 6), P(S * 0.437, m * 6)], fill=255, width=round((2.2 if five else 0.9) * k))
    cut = ImageChops.lighter(cut, fine.point(lambda v: v * 150 // 255))

    off = lambda m, dx, dy: ImageChops.offset(m, round(dx * k), round(dy * k))
    lip = ImageChops.subtract(off(cut, 1.0, 1.3), cut)
    wall = ImageChops.subtract(cut, off(cut, 1.1, 1.4))  # the upper-left wall is in its own shade
    out = white(down(lip, S).point(lambda v: v * 190 // 255), (255, 252, 240))
    out.alpha_composite(white(down(cut, S).point(lambda v: v * 222 // 255), (40, 28, 20)))
    out.alpha_composite(white(down(wall, S).point(lambda v: v * 120 // 255), (10, 6, 4)))
    return out


def growths(S):
    """Lichen rosettes in the sheltered places (two greyscale layers, tinted)."""
    k = 4
    c = S / 2
    layers = []
    patches = (
        [(232, 0.445, 19, 1), (241, 0.475, 13, 2), (222, 0.480, 9, 3), (112, 0.478, 11, 4), (47, 0.482, 8, 5)],
        [(226, 0.425, 8, 6), (128, 0.474, 9, 7), (118, 0.455, 5, 8), (318, 0.484, 7, 9)],
    )
    for group_ in patches:
        im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for ang, rr, size, seed in group_:
            rnd = random.Random(seed)
            cx, cy = polar(c, c, S * rr, ang)
            R = size * S / 438
            # a frilled, irregular crust: many small overlapping lobes, thinning into stray specks
            lobes = [(cx, cy, R * 0.46)]
            for i in range(26):
                a = i * 360 / 26 + rnd.uniform(-9, 9)
                reach = R * (0.62 + 0.20 * math.sin(math.radians(a * 2 + seed * 70)) + rnd.uniform(-0.08, 0.10))
                x, y = polar(cx, cy, reach, a)
                lobes.append((x, y, R * rnd.uniform(0.13, 0.25)))
                x, y = polar(cx, cy, reach * 0.62, a + 7)
                lobes.append((x, y, R * 0.30))
            for _ in range(9):
                x, y = polar(cx, cy, R * rnd.uniform(1.05, 1.55), rnd.uniform(0, 360))
                lobes.append((x, y, rnd.uniform(0.7, 1.5)))
            for x, y, r in lobes:  # thin shadow, then the pale frilled edge
                d.ellipse(E(x + 0.7, y + 0.9, r + 0.2, k), fill=(30, 24, 16, 80))
            for x, y, r in lobes:
                d.ellipse(E(x, y, r, k), fill=(238, 238, 238, 222))
            for x, y, r in lobes:
                if r > 1.6:
                    d.ellipse(E(x, y, r * 0.66, k), fill=(192, 192, 192, 232))
            for _ in range(int(R * R * 0.75)):
                x, y = polar(cx, cy, R * 0.70 * rnd.random() ** 0.6, rnd.uniform(0, 360))
                r = rnd.uniform(0.45, 1.15)
                d.ellipse(E(x + 0.4, y + 0.5, r, k), fill=(96, 96, 96, 170))
                d.ellipse(E(x, y, r * 0.85, k), fill=(rnd.choice((156, 214, 255)),) * 3 + (240,))
        layers.append(im.resize((S, S), Image.LANCZOS))
    return layers


# ------------------------------------------------------------------------------------- hands

def shadow_profile(S):
    """(r, half width) of the gnomon's shadow from the tip to the root."""
    return [(S * SHADOW_L, 0.3), (S * 0.235, S * 0.0105), (S * 0.150, S * 0.0235), (S * 0.075, S * 0.0345), (0, S * 0.0400)]


def cast(S, seg):
    """The hour hand: a shadow lying on the plate, crisp enough to read, soft at its edge."""
    c = S / 2
    k = 4
    im = Image.new("L", (S * k, S * k), 0)
    d = ImageDraw.Draw(im)
    pts = [(c - hw, c - r) for r, hw in seg] + [(c + hw, c - r) for r, hw in reversed(seg)]
    d.polygon([(x * k, y * k) for x, y in pts], fill=255)
    m = down(im, S)
    core = m.filter(ImageFilter.GaussianBlur(0.9)).point(lambda v: v * 226 // 255)
    out = white(m.filter(ImageFilter.GaussianBlur(5)).point(lambda v: v * 80 // 255))
    out.alpha_composite(white(core))
    return out


def pointer(S):
    L, tail, w = S * MINUTE_L, S * 0.128, S * 0.028
    seg = [(L, 0.4), (L - S * 0.030, w * 0.30), (S * 0.070, w * 0.46), (0, w / 2), (-tail * 0.45, w * 0.30),
           (-tail * 0.62, w * 0.62), (-tail * 0.85, w * 0.66), (-tail, w * 0.12)]
    img = facet_hand(S, [seg], [(0, "#ffffff"), (1, "#f4f4f4")], [(0, "#a6a6a6"), (1, "#8c8c8c")],
                     edge_lit="#ffffff", edge_dark="#646464", ridge="#ffffff")
    edge = white(down(img.getchannel("A").filter(ImageFilter.MaxFilter(9)), S), (30, 18, 8))
    return down(img, S), edge, seg


BRONZE = [(0, "#24140a"), (0.3, "#5c3a1a"), (0.55, "#96672f"), (0.78, "#cf9c56"), (1, "#f8dca0")]


def gnomon(S):
    """The raised bronze boss seen from above: a turned collar and an eight-sided point."""
    c = S / 2
    k = 6
    R = S * 0.072
    size = int(R * 2 + 30)
    m = size / 2
    im = Image.new("RGBA", (size * k, size * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def disc(r, col, ox=0.0, oy=0.0):
        d.ellipse([(m + ox - r) * k, (m + oy - r) * k, (m + ox + r) * k, (m + oy + r) * k], fill=col)
    disc(R, (34, 18, 8, 255))
    for i in range(90):  # turned collar
        a = i * 4
        lam = math.cos(math.radians(a + 2 + 45))
        col = tuple(int(v) for v in ramp(BRONZE, 0.52 + 0.42 * lam))
        d.pieslice([(m - R + 0.8) * k, (m - R + 0.8) * k, (m + R - 0.8) * k, (m + R - 0.8) * k], a - 90, a - 85.6, fill=col + (255,))
    for i in range(90):
        a = i * 4
        lam = -math.cos(math.radians(a + 2 + 45))
        col = tuple(int(v) for v in ramp(BRONZE, 0.48 + 0.36 * lam))
        r = R * 0.74
        d.pieslice([(m - r) * k, (m - r) * k, (m + r) * k, (m + r) * k], a - 90, a - 85.6, fill=col + (255,))
    disc(R * 0.62, (40, 22, 10, 255))
    r = R * 0.60
    for i in range(8):  # pyramid facets
        a0, a1 = i * 45 - 22.5, i * 45 + 22.5
        lam = math.cos(math.radians(i * 45 + 45))
        col = tuple(int(v) for v in ramp(BRONZE, 0.55 + 0.45 * lam))
        pts = [(m, m), polar(m, m, r, a0), polar(m, m, r, a1)]
        d.polygon([(x * k, y * k) for x, y in pts], fill=col + (255,))
        d.line([(m * k, m * k), tuple(v * k for v in polar(m, m, r, a0))], fill=(255, 230, 176, 150), width=k // 2)
    disc(R * 0.17, (90, 56, 22, 255))
    disc(R * 0.13, (246, 214, 148, 255), -0.5, -0.6)
    disc(R * 0.06, (255, 248, 224, 255), -1.0, -1.1)
    spr = im.resize((size, size), Image.LANCZOS)
    body = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    body.alpha_composite(spr, (round(c - size / 2), round(c - size / 2)))
    out = shadow(body, 7, 10, 4, 150, keep=False)
    out.alpha_composite(shadow(body, 2, 3, 1.4, 150, keep=False))
    out.alpha_composite(body)
    return out


def sun(S):
    """A little sun sitting in the rim groove at twelve."""
    c = S / 2
    k = 6
    y = c - S * TRACK_R
    R = S * 0.0165
    size = 44
    m = size / 2
    halo = Image.new("L", (size, size), 0)
    ImageDraw.Draw(halo).ellipse([m - R - 3, m - R - 3, m + R + 3, m + R + 3], fill=170)
    halo = halo.filter(ImageFilter.GaussianBlur(4))
    spr = white(halo, (255, 196, 70))
    ball = Image.new("RGBA", (size * k, size * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(ball)
    d.ellipse([(m - R - 0.9) * k, (m - R - 0.9) * k, (m + R + 0.9) * k, (m + R + 0.9) * k], fill=(92, 46, 4, 255))
    for i in range(14):
        t = i / 13
        r = R * (1 - 0.82 * t)
        o = -0.28 * R * t
        col = tuple(int(v) for v in ramp([(0, "#c9690b"), (0.45, "#f6a81e"), (0.8, "#ffdc5c"), (1, "#fff8d8")], t))
        d.ellipse([(m + o - r) * k, (m + o - r) * k, (m + o + r) * k, (m + o + r) * k], fill=col + (255,))
    spr.alpha_composite(ball.resize((size, size), Image.LANCZOS))
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.alpha_composite(spr, (round(c - m), round(y - m)))
    return out


def moon(S, cx, cy, reach, peak, power=1.4):
    """A pool of moonlight as an L map, dithered so that it dies into black without an edge."""
    c = S / 2
    n = 219
    z = S / n
    rnd = random.Random(9)
    v = []
    for y in range(n):
        for x in range(n):
            q = math.hypot((x + 0.5) * z - c - cx * S, (y + 0.5) * z - c - cy * S) / (reach * S)
            v.append(int(max(0.0, peak * max(0.0, 1 - q * q) ** power + rnd.random() * 1.6 - 1.2)))
    m = Image.new("L", (n, n))
    m.putdata(v)
    return m.resize((S, S), Image.BICUBIC)


def night_stone(S, stone):
    """The plate itself by moonlight (grey, tinted with the plate): a soft patch of its own weathered
    grain towards the upper left, and the moulded rim catching the light along the same side."""
    c = S / 2
    g = stone.convert("L").point([max(0, min(255, round(160 + (v - 190) * 2.4))) for v in range(256)])
    face = ImageChops.multiply(g, moon(S, -0.07, -0.09, 0.27, 38))
    cuts = engraving(S)  # the hour lines and chapter cuts stay incised, seen only where the light falls
    groove = ImageChops.multiply(cuts.getchannel("A"), cuts.convert("L").point(lambda v: 255 if v < 128 else 0))
    face = ImageChops.multiply(face, groove.point(lambda v: 255 - v * 3 // 4))
    n = 219
    z = S / n
    v = []
    for y in range(n):
        for x in range(n):
            dx, dy = (x + 0.5) * z - c, (y + 0.5) * z - c
            r = math.hypot(dx, dy)
            along = max(0.0, min(1.0, (-0.64 * dx - 0.77 * dy) / max(r, 1)))
            v.append(int(255 * 0.40 * along ** 6 * smooth(S * 0.462, S * 0.488, r)))
    w = Image.new("L", (n, n))
    w.putdata(v)
    rim = ImageChops.multiply(stone.convert("L"), w.resize((S, S), Image.BICUBIC))
    out = ImageChops.lighter(face, rim)
    return Image.merge("RGBA", (out, out, out, stone.getchannel("A")))


def night_numerals(S):
    """The incised hours, same size and place, their floors filled with moonlight."""
    g = Image.new("RGB", (64, 64))
    g.putdata([tuple(int(a + (b - a) * smooth(30, 96, x + y)) for a, b in zip((144, 144, 140), (96, 96, 98)))
               for y in range(64) for x in range(64)])
    out = g.resize((S, S), Image.BICUBIC).convert("RGBA")
    m = numeral_mask(S, 4)
    d = ImageDraw.Draw(m)
    c = S / 2
    for h in range(12):  # the half-hour lozenges
        a = h * 30 + 15
        d.polygon([tuple(v * 4 for v in polar(c, c, S * r, a + da)) for r, da in ((0.392, 0), (0.372, 1.25), (0.352, 0), (0.372, -1.25))], fill=120)
    out.putalpha(down(m, S))
    return out


def dimmed(im, k):
    """A part turned down as a whole, alpha kept."""
    out = im.convert("RGB").point([round(v * k) for v in range(256)] * 3).convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


def blade(S, seg):
    """The gnomon's shadow, same outline, turned to moonlight for the dark: a solid ridged wedge
    (grey, tinted), so the hour stays unmistakable on black."""
    c = S / 2
    k = 4
    a = Image.new("L", (S * k, S * k), 0)
    ImageDraw.Draw(a).polygon([(x * k, y * k) for x, y in
                               [(c - hw, c - r) for r, hw in seg] + [(c + hw, c - r) for r, hw in reversed(seg)]], fill=255)
    g = Image.new("L", a.size, 255)
    ImageDraw.Draw(g).rectangle([c * k, 0, S * k, S * k], fill=198)
    ImageDraw.Draw(g).line([(c * k, (c - seg[0][0]) * k), (c * k, c * k)], fill=255, width=round(1.4 * k))
    return down(Image.merge("RGBA", (g, g, g, a)), S)


def build(S):
    u = S / 438
    a, b = growths(S)
    imgs = {"plate": plate(S), "cuts": engraving(S), "lichen": a, "lichen2": b, "gnomon": gnomon(S), "sun": sun(S)}
    seg = shadow_profile(S)
    imgs["hour"] = cast(S, seg)
    imgs["minute"], imgs["minute_edge"], _ = pointer(S)
    imgs["minute_sh"] = silhouette_shadow(imgs["minute_edge"], 3.0 * u, 115)
    # always-on: the same dial by moonlight
    imgs["aod_stone"] = night_stone(S, imgs["plate"])
    imgs["aod_lichen"] = dimmed(a, 0.16)
    imgs["aod_numerals"] = night_numerals(S)
    imgs["aod_gnomon"] = dimmed(gnomon(S), 0.40)
    imgs["hour_aod"] = blade(S, seg)
    imgs["minute_aod"] = night_hand(imgs["minute"], lo=170, hi=255, halo=0)
    imgs["minute_aod_edge"] = imgs["minute_edge"]
    imgs["hour_aod_sh"] = silhouette_shadow(imgs["hour_aod"], 2.6 * u, 220)
    imgs["minute_aod_sh"] = silhouette_shadow(imgs["minute_edge"], 2.6 * u, 220)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    configs, strings = theme_config(THEMES, label="Plate")
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("plate", S), 0),
            tinted(full_image("lichen", S), 3),
            tinted(full_image("lichen2", S), 4),
            full_image("cuts", S),
            tinted(rotating("hour", S, hour_expr), 2),
            shadow_part("minute_sh", S, min_expr, round(6 * u), round(9 * u)),
            tinted(rotating("minute", S, min_expr).replace('resource="minute"', 'resource="minute_edge"'), 2),
            tinted(rotating("minute", S, min_expr), 1),
            full_image("gnomon", S),
            part_image("sun", 0, 0, S, S, inner=SECOND_GLIDE),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("aod_stone", S), 0),
            tinted(full_image("aod_lichen", S), 3),
            full_image("aod_numerals", S),
            rotating("hour_aod_sh", S, hour_expr),
            tinted(rotating("hour_aod", S, hour_expr), 6),
            rotating("minute_aod_sh", S, min_expr),
            tinted(rotating("minute_aod_edge", S, min_expr), 2),
            tinted(rotating("minute_aod", S, min_expr), 5),
            full_image("aod_gnomon", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("sundial", S, "10:08:32", spec=spec).convert("RGB")
    return spec

