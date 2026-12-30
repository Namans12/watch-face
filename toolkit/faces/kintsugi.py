"""Kintsugi: a glazed ceramic dial, broken once and mended with gold. One impact point low on the right,
raised burnished seams with a few gold-filled losses, deep crackled glaze under a single window reflection,
small gold hour marks and slim straight gold hands. A soft glint slides along the seams, twice a minute.
Ink blue, Celadon or Bone white."""
from faces.lib import *
from faces.guilloche import smooth, shadow, silhouette_shadow, facet_hand, metal_cap, night_hand, tinted, shadow_part

NAME = "Kintsugi"
CLOCK = "ANALOG"

THEMES = [
    ("Ink blue", ["#2a477e"]),
    ("Celadon", ["#9dbfaa"]),
    ("Bone white", ["#efe8d9"]),
]

GOLD = [(0.0, "#3c2206"), (0.24, "#7c5114"), (0.46, "#b4832a"), (0.66, "#dcae4c"), (0.84, "#f6d888"), (1.0, "#fff8de")]
HAND_LIT = [(0, "#fffbea"), (0.5, "#ffeab0"), (1, "#eac469")]
HAND_SHADE = [(0, "#e0b556"), (0.5, "#b98a2e"), (1, "#94691c")]

IMPACT = (291, 287)  # dial units (438)

# name: control points (438 units) and widths along the path
CRACKS = {
    # impact -> upper right rim (between one and two)
    "a": ([IMPACT, (300, 252), (293, 212), (312, 170), (338, 138), (347, 105), (372, 74), (388, 46)], [8.2, 5.6, 4.4, 3.6, 3.0]),
    # impact -> sweeping under the centre -> lower left rim
    "b": ([IMPACT, (258, 296), (228, 288), (193, 301), (157, 298), (126, 316), (92, 318), (60, 340), (30, 352)], [8.6, 6.0, 5.2, 3.8, 3.0]),
    # impact -> bottom rim
    "c": ([IMPACT, (297, 318), (283, 345), (288, 377), (274, 405), (277, 444)], [7.0, 4.6, 3.0, 2.6]),
    # impact -> right rim
    "d": ([IMPACT, (323, 291), (351, 277), (383, 281), (409, 266), (446, 262)], [6.6, 4.2, 3.0, 2.4]),
    # branch from b climbing to the upper left rim
    "e": ([(157, 298), (138, 268), (141, 236), (118, 207), (108, 173), (80, 149), (68, 118), (38, 92)], [4.8, 3.8, 3.2, 2.6, 2.6]),
    # fine hairlines that die out in the glaze
    "f": ([(312, 170), (282, 147), (270, 118), (246, 98), (240, 78)], [2.8, 2.0, 1.2, 0.5]),
    "g": ([(108, 173), (132, 150), (137, 126), (156, 108)], [2.2, 1.4, 0.5]),
    "h": ([(351, 277), (357, 308), (379, 327), (385, 352)], [2.4, 1.6, 0.6]),
    "i": ([(92, 318), (99, 347), (90, 372)], [2.4, 1.3, 0.5]),
}

# gold-filled losses: (x, y, radius, seed, stretch, angle)
CHIPS = [(IMPACT[0] + 2, IMPACT[1] - 1, 14.5, 5, 1.3, -35), (312, 170, 5.2, 9, 1.5, -55), (157, 298, 6.4, 3, 1.4, 20),
         (40, 347, 10, 12, 1.7, -28), (385, 50, 8.5, 21, 1.5, -52)]


def _catmull(pts, n=10):
    out = []
    p = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t
                                    + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t ** 3) for a in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def _fracture(pts, seed):
    """The smooth course of a break plus the small kinks a real fracture has."""
    rnd = random.Random(seed)
    base = _catmull(pts, 3)
    for level in range(2):
        out = [base[0]]
        for (x0, y0), (x1, y1) in zip(base, base[1:]):
            L = math.hypot(x1 - x0, y1 - y0) or 1
            off = rnd.uniform(-1, 1) * L * (0.11 if level == 0 else 0.065)
            out.append(((x0 + x1) / 2 - (y1 - y0) / L * off, (y0 + y1) / 2 + (x1 - x0) / L * off))
            out.append((x1, y1))
        base = out
    return base


def _resample(pts, step):
    out, acc = [pts[0]], 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        while acc + L >= step:
            t = (step - acc) / L
            x0, y0 = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            out.append((x0, y0))
            L = math.hypot(x1 - x0, y1 - y0)
            acc = 0.0
        acc += L
    out.append(pts[-1])
    return out


def _paths():
    return {k: _resample(_fracture(p, 100 + i * 7), 0.5) for i, (k, (p, _)) in enumerate(CRACKS.items())}


def seam_mask(S, k=4):
    """Coverage of the gold: tapered seams with gently uneven width, plus the filled losses."""
    u = S / 438 * k
    m = Image.new("L", (S * k, S * k), 0)
    d = ImageDraw.Draw(m)
    for i, (key, pts) in enumerate(_paths().items()):
        widths = CRACKS[key][1]
        n = len(pts) - 1
        for j, (x, y) in enumerate(pts):
            t = j / n * (len(widths) - 1)
            a = min(int(t), len(widths) - 2)
            w = lerp(widths[a], widths[a + 1], t - a)
            w *= 1 + 0.5 * (vnoise3(j * 0.5 / 13, i * 3.1, 0.5, 4) - 0.5) + 0.1 * (vnoise3(j * 0.5 / 4, i * 5.3, 1.5, 8) - 0.5)
            r = w * u / 2
            d.ellipse([x * u - r, y * u - r, x * u + r, y * u + r], fill=255)
    for x, y, r, seed, stretch, ang in CHIPS:
        rnd = random.Random(seed)
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        n = 11
        poly = []
        for j in range(n):
            a = 2 * math.pi * (j + rnd.uniform(-0.3, 0.3)) / n
            rr = r * rnd.uniform(0.55, 1.2)
            px, py = math.cos(a) * rr * stretch, math.sin(a) * rr / stretch ** 0.4
            poly.append(((x + px * ca - py * sa) * u, (y + px * sa + py * ca) * u))
        d.polygon(poly, fill=255)
    return m


def gold_layer(S, big, rough=1.0):
    """Burnished, slightly domed gold lit from the upper left."""
    M = S * 2
    m = big.resize((M, M), Image.LANCZOS)
    u = S / 438
    h1 = m.filter(ImageFilter.GaussianBlur(3.4 * u))
    h2 = m.filter(ImageFilter.GaussianBlur(1.3 * u))
    height = ImageChops.add(h1, h2, 2)
    hp, mp = height.load(), m.load()
    rnd = random.Random(17)

    def noise(cell, seed):
        r = random.Random(seed)
        n = int(M / cell) + 2
        return Image.frombytes("L", (n, n), r.randbytes(n * n)).resize((M, M), Image.BICUBIC).load()
    broad, fine = noise(30 * u, 2), noise(7 * u, 3)
    lut = [tuple(int(v) for v in ramp(GOLD, i / 255)) for i in range(256)]
    lx, ly, lz = -0.52, -0.64, 0.56
    ll = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / ll, ly / ll, lz / ll
    hx, hy, hz = lx, ly, lz + 1
    hl = math.sqrt(hx * hx + hy * hy + hz * hz)
    hx, hy, hz = hx / hl, hy / hl, hz / hl
    out = Image.new("RGBA", (M, M), (150, 104, 36, 0))
    op = out.load()
    box = m.getbbox()
    for y in range(max(3, box[1]), min(M - 3, box[3])):
        for x in range(max(3, box[0]), min(M - 3, box[2])):
            a = mp[x, y]
            if not a:
                continue
            bumpx = (fine[x + 2, y] - fine[x - 2, y]) * 0.0030 * rough
            bumpy = (fine[x, y + 2] - fine[x, y - 2]) * 0.0030 * rough
            nx = -(hp[x + 2, y] - hp[x - 2, y]) * 0.015 + bumpx
            ny = -(hp[x, y + 2] - hp[x, y - 2]) * 0.015 + bumpy
            nl = math.sqrt(nx * nx + ny * ny + 1)
            nx, ny, nz = nx / nl, ny / nl, 1 / nl
            dif = nx * lx + ny * ly + nz * lz
            spec = max(0.0, nx * hx + ny * hy + nz * hz) ** 30
            v = 0.08 + 0.72 * max(0.0, dif) + 0.42 * spec + (broad[x, y] - 128) / 128 * 0.17 + (rnd.random() - 0.5) * 0.07
            op[x, y] = lut[0 if v < 0 else 255 if v > 1 else int(v * 255)] + (a,)
    return out.resize((S, S), Image.LANCZOS)


def seam_bed(S, mask):
    """What the gold sits in: a shaded groove round it and its thin cast shadow."""
    u = S / 438
    out = Image.new("RGBA", (S, S), (4, 6, 14, 0))
    groove = mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.9 * u)).point(lambda v: v * 120 // 255)
    out.putalpha(groove)
    sh = Image.new("RGBA", (S, S), (4, 5, 12, 0))
    a = Image.new("L", (S, S), 0)
    a.paste(mask, (round(2 * u), round(3 * u)))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(1.8 * u)).point(lambda v: v * 165 // 255))
    out.alpha_composite(sh)
    return out


def glaze(S, mask):
    """Greyscale glaze (tinted live): pooled depth, iron flecks and a fine crackle."""
    u = S / 438
    rnd = random.Random(23)
    pts = {}

    def cell(i, j):
        if (i, j) not in pts:
            pts[i, j] = (i + rnd.uniform(0.08, 0.92), j + rnd.uniform(0.08, 0.92))
        return pts[i, j]

    def noise(cell_px, seed):
        r = random.Random(seed)
        n = int(S / cell_px) + 3
        return Image.frombytes("L", (n, n), r.randbytes(n * n)).resize((round(n * cell_px), round(n * cell_px)), Image.BICUBIC).load()
    pool, pool2, cloud = noise(88 * u, 5), noise(34 * u, 6), noise(9 * u, 7)
    wx_, wy_ = noise(16 * u, 8), noise(16 * u, 9)
    near = mask.filter(ImageFilter.GaussianBlur(9 * u)).load()
    im = Image.new("L", (S, S))
    px = im.load()
    c = S / 2
    size = 37 * u
    for y in range(S):
        for x in range(S):
            dx, dy = (x + 0.5 - c) / c, (y + 0.5 - c) / c
            r = math.hypot(dx, dy)
            val = 226 - 40 * r ** 2.2 - 34 * smooth(0.80, 1.0, r)
            val += 30 * math.exp(-((dx + 0.30) ** 2 + (dy + 0.34) ** 2) / 0.55)
            val += (pool[x, y] - 128) * 0.26 + (pool2[x, y] - 128) * 0.11 + (cloud[x, y] - 128) * 0.035
            val -= near[x, y] * 0.14  # glaze gathers darker along the mend
            wx = (x + (wx_[x, y] - 128) * 0.07 * u) / size
            wy = (y + (wy_[x, y] - 128) * 0.07 * u) / size
            i, j = int(wx), int(wy)
            f1 = f2 = 9.0
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    p = cell(i + di, j + dj)
                    q = (p[0] - wx) ** 2 + (p[1] - wy) ** 2
                    if q < f1:
                        f1, f2 = q, f1
                    elif q < f2:
                        f2 = q
            gap = (math.sqrt(f2) - math.sqrt(f1)) * size / u
            line = max(0.0, 1 - gap / 1.5)
            strength = 0.35 + max(0.0, pool2[x, y] - 70) / 150
            val -= 36 * line * strength
            val += 9 * max(0.0, 1 - abs(gap - 2.6) / 1.4) * strength
            val += (rnd.random() - 0.5) * 4
            px[x, y] = int(max(0, min(255, val)))
    d = ImageDraw.Draw(im, "L")
    for _ in range(230):  # iron flecks under the glaze
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        r = rnd.choice((0.45, 0.6, 0.6, 0.9, 1.2)) * u
        d.ellipse([x - r, y - r, x + r, y + r], fill=max(0, px[min(S - 1, int(x)), min(S - 1, int(y))] - rnd.randint(30, 85)))
    return im.convert("RGBA")


def gloss(S):
    """One soft window reflection in the upper left and a lit lip round the dish."""
    k = 3
    c = S / 2
    win = Image.new("L", (S * k, S * k), 0)
    d = ImageDraw.Draw(win)

    def band(a0, a1, r0, r1, v):
        pts = [polar(c, c, S * r1, a0 + (a1 - a0) * i / 24) for i in range(25)]
        pts += [polar(c, c, S * r0, a1 - (a1 - a0) * i / 24) for i in range(25)]
        d.polygon([(x * k, y * k) for x, y in pts], fill=v)
    band(289, 308, 0.352, 0.438, 46)
    band(312, 340, 0.352, 0.438, 46)
    band(290, 307, 0.320, 0.338, 26)
    band(313, 337, 0.320, 0.338, 26)
    win = win.resize((S, S), Image.LANCZOS).filter(ImageFilter.GaussianBlur(S * 0.009))
    sheen = Image.new("L", (S, S), 0)
    sp = sheen.load()
    rnd = random.Random(4)
    for y in range(S):
        for x in range(S):
            dx, dy = (x + 0.5 - c) / c, (y + 0.5 - c) / c
            v = 24 * math.exp(-((dx + 0.42) ** 2 + (dy + 0.50) ** 2) / 0.22)
            r = math.hypot(dx, dy)
            lam = -(dx * 0.6 + dy * 0.8) / (r + 1e-6)
            v += 95 * math.exp(-((r - 0.975) / 0.012) ** 2) * max(0.0, lam) ** 1.6
            v += 45 * math.exp(-((r - 0.955) / 0.018) ** 2) * max(0.0, -lam) ** 2
            if v > 0.3:
                sp[x, y] = int(min(255, v + rnd.random()))
    out = Image.new("RGBA", (S, S), (236, 244, 255, 0))
    out.putalpha(ImageChops.add(win, sheen))
    return out


def marks(S, big_gold=None):
    """Small applied gold hour marks, two at twelve."""
    c = S / 2
    k = 4
    m = Image.new("L", (S * k, S * k), 0)
    d = ImageDraw.Draw(m)

    def bar(ang, r0, r1, w, off=0.0):
        a = math.radians(ang)
        ux, uy = math.sin(a), -math.cos(a)
        pts = [(c + ux * r - uy * (o + off), c + uy * r + ux * (o + off)) for r, o in
               ((r0, -w / 2), (r1, -w / 2), (r1, w / 2), (r0, w / 2))]
        d.polygon([(x * k, y * k) for x, y in pts], fill=255)
    for h in range(12):
        if h == 0:
            for off in (-S * 0.0125, S * 0.0125):
                bar(0, S * 0.408, S * 0.466, S * 0.0125, off)
        elif h % 3 == 0:
            bar(h * 30, S * 0.420, S * 0.466, S * 0.0125)
        else:
            x, y = polar(c, c, S * 0.450, h * 30)
            r = S * 0.0095
            d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=255)
    gold = gold_layer(S, m, 0.2)
    out = silhouette_shadow(gold, 1.6, 190)
    base = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    base.alpha_composite(out, (round(S * 0.005), round(S * 0.008)))
    base.alpha_composite(gold)
    return base


def glints(S, gold_alpha):
    """Small patches of extra shine along two routes across the seams; cross-faded in turn they read as
    one glint sliding. Returns [(image, x, y, peak second, half-width in seconds)]."""
    u = S / 438
    paths = _paths()
    b_cut = [p for p in paths["b"]]
    routes = [(list(reversed(b_cut)) + paths["a"], 0.0),
              (list(reversed(paths["e"])) + _nearest_tail(paths["b"], CRACKS["e"][0][0]) + paths["d"], 30.0)]
    n = 22
    out = []
    R = round(30 * u)
    yy = [math.exp(-((i - R + 0.5) ** 2 + 0) / (12.5 * u) ** 2) for i in range(2 * R)]
    g = Image.new("L", (2 * R, 2 * R))
    g.putdata([int(255 * a * b) for a in yy for b in yy])
    for path, t0 in routes:
        for i in range(n):
            px, py = path[round(i / (n - 1) * (len(path) - 1))]
            x, y = round(px * u) - R, round(py * u) - R
            a = ImageChops.multiply(gold_alpha.crop((x, y, x + 2 * R, y + 2 * R)), g)
            halo = a.filter(ImageFilter.GaussianBlur(3.5 * u))
            tile = Image.new("RGBA", a.size, (255, 226, 150, 0))
            tile.putalpha(halo.point(lambda v: min(255, int(v * 1.1))))
            core = Image.new("RGBA", a.size, (255, 251, 232, 0))
            core.putalpha(a.point(lambda v: v * 235 // 255))
            tile.alpha_composite(core)
            step = 30.0 / (n + 1)
            fade = min(1.0, 0.35 + min(i, n - 1 - i) / 4)  # the glint is born and dies softly
            out.append((tile, x, y, round(t0 + step * (i + 1), 2), round(step, 3), int(255 * fade)))
    return out


def _nearest_tail(path, pt):
    """The part of `path` (which starts at the impact) from the point nearest pt back to the impact."""
    i = min(range(len(path)), key=lambda j: math.hypot(path[j][0] - pt[0], path[j][1] - pt[1]))
    return list(reversed(path[:i + 1]))


def hand(S, length, w, tail, ring):
    """Slim straight gold hand with a dark lacquer edge so it never reads as a seam."""
    seg = [(length, 0.5), (length - S * 0.035, w * 0.36), (S * 0.07, w / 2), (0, w * 0.46), (-tail, w * 0.40)]
    img = facet_hand(S, [seg], HAND_LIT, HAND_SHADE, edge_lit="#fffdf2", edge_dark="#6e4a10", ridge="#fff2c4")
    if ring:
        d = ImageDraw.Draw(img)
        c = S / 2 * SS
        r, cy = ring * SS, c - (length * 0.70) * SS
        d.ellipse([c - r, cy - r, c + r, cy + r], fill=(0, 0, 0, 0))
        d.ellipse([c - r, cy - r, c + r, cy + r], outline=(248, 214, 128, 255), width=round(2.4 * S / 438 * SS))
        rr = r - 2.4 * S / 438 * SS
        d.ellipse([c - rr, cy - rr, c + rr, cy + rr], fill=(0, 0, 0, 0))
    img = down(img, S)
    a = img.getchannel("A").filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.5))
    edge = Image.new("RGBA", (S, S), (28, 17, 4, 0))
    edge.putalpha(a.point(lambda v: v * 235 // 255))
    edge.alpha_composite(img)
    return edge, [seg]


# ------------------------------------------------------------------------------------- always-on

def _lamp(S):
    """Light left on over the middle of the dial: full near the centre, nothing by the rim."""
    n = 110
    m = Image.new("L", (n, n))
    m.putdata([round(255 * (1 - 0.82 * smooth(0.28, 1.0, math.hypot((x + 0.5) / n * 2 - 1, (y + 0.5) / n * 2 - 1))))
               for y in range(n) for x in range(n)])
    return m.resize((S, S), Image.BICUBIC)


def _dither(m, floor, seed):
    """Take a small floor off a smooth field and break its steps, so it reaches black with no edge."""
    rnd = random.Random(seed)
    m = m.point(lambda v: max(0, v - floor))
    noise = Image.new("L", m.size)
    noise.putdata([rnd.randrange(2) for _ in range(m.width * m.height)])
    return ImageChops.add(m, ImageChops.multiply(noise, m.point(lambda v: 255 if v else 0)))


def night_gold(S, gold):
    """The mend itself: the same burnished seams, brightest toward the middle."""
    rgb = ImageChops.multiply(gold.convert("RGB"), Image.merge("RGB", [_lamp(S)] * 3))
    out = rgb.point([round(v * 0.96) for v in range(256)] * 3).convert("RGBA")
    out.putalpha(gold.getchannel("A"))
    return out


def night_glow(S, mask):
    """A soft warm bloom off the gold."""
    u = S / 438
    a = ImageChops.add(mask.filter(ImageFilter.GaussianBlur(3 * u)), mask.filter(ImageFilter.GaussianBlur(9 * u)))
    a = ImageChops.multiply(a.point(lambda v: v * 92 // 255), _lamp(S))
    out = Image.new("RGBA", (S, S), (214, 146, 44, 0))
    out.putalpha(_dither(a, 2, 31))
    return out


def night_glaze(S, plate, mask):
    """The ceramic, barely there: its crackle shows only where the gold throws light on it."""
    u = S / 438
    near = mask.filter(ImageFilter.GaussianBlur(17 * u)).point(lambda v: min(255, v * 5))
    near = ImageChops.multiply(near, _lamp(S))
    cut = plate.convert("L").filter(ImageFilter.UnsharpMask(radius=2, percent=220, threshold=0))
    g = ImageChops.multiply(cut, near).point(lambda v: v * 52 // 255)
    out = Image.merge("RGB", [_dither(g, 3, 32)] * 3).convert("RGBA")
    out.putalpha(plate.getchannel("A"))
    return out


def build(S):
    u = S / 438
    big = seam_mask(S)
    mask = big.resize((S, S), Image.LANCZOS)
    gold = gold_layer(S, big)
    imgs = {"glaze": glaze(S, mask), "bed": seam_bed(S, mask), "gold": gold, "gloss": gloss(S), "marks": marks(S)}
    imgs["hour"], _ = hand(S, S * 0.262, S * 0.036, S * 0.052, 10.5 * u)
    imgs["minute"], _ = hand(S, S * 0.415, S * 0.026, S * 0.070, None)
    imgs["hour_sh"] = silhouette_shadow(imgs["hour"], 3.0 * u, 165)
    imgs["minute_sh"] = silhouette_shadow(imgs["minute"], 3.6 * u, 145)
    imgs["hour_aod"] = night_hand(imgs["hour"], lo=108, hi=232, halo=235)
    imgs["minute_aod"] = night_hand(imgs["minute"], lo=108, hi=232, halo=235)
    imgs["cap"] = metal_cap(S, S * 0.022, [(0, "#8a5f18"), (0.5, "#e6bc5e"), (1, "#fff6d4")], rim="#2a1a04")
    imgs["cap_aod"] = night_hand(imgs["cap"], lo=80, hi=215, halo=0)
    imgs["glaze_aod"] = night_glaze(S, imgs["glaze"], mask)
    imgs["glow_aod"] = night_glow(S, mask)
    imgs["gold_aod"] = night_gold(S, gold)
    mk = imgs["marks"].convert("RGB").point([round(v * 0.72) for v in range(256)] * 3).convert("RGBA")
    mk.putalpha(imgs["marks"].getchannel("A"))
    imgs["marks_aod"] = mk

    shine = []
    for i, (tile, x, y, peak, half, amp) in enumerate(glints(S, gold.getchannel("A"))):
        key = f"glint{i:02d}"
        imgs[key] = tile
        expr = f"clamp(1 - abs([SECOND_MILLISECOND] - {peak}) / {half}, 0, 1) * {amp}"
        shine.append(part_image(key, x, y, tile.width, tile.height, alpha=0,
                                inner=f'<Transform target="alpha" value="{xml_escape(expr)}"/>'))

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    configs, strings = theme_config(THEMES, label="Glaze")
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("glaze", S), 0),
            full_image("bed", S),
            full_image("gold", S),
            full_image("gloss", S),
            *shine,
            full_image("marks", S),
            shadow_part("hour_sh", S, hour_expr, round(4 * u), round(6 * u)),
            rotating("hour", S, hour_expr),
            shadow_part("minute_sh", S, min_expr, round(6 * u), round(9 * u)),
            rotating("minute", S, min_expr),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("glaze_aod", S), 0),
            full_image("glow_aod", S),
            full_image("gold_aod", S),
            full_image("marks_aod", S),
            hands(S, "hour_aod", "minute_aod"),
            full_image("cap_aod", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    from mock_face import render
    spec["preview"] = render("kintsugi", S, "10:08:32", spec=spec).convert("RGB")
    return spec
