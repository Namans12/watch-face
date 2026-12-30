"""Chalet: a carved wooden cuckoo clock, close up. Big vine leaves frame a round dial with bone Roman
numerals and pierced bone hands, a leaf pendulum swings below it, and above it a little gabled door
opens for the first minute of every hour to let the bird out."""
from faces.lib import *
from faces.guilloche import shadow, silhouette_shadow, tinted, shadow_part, roman_glyphs, smooth
from faces.letterpress import _noise

NAME = "Chalet"
CLOCK = "ANALOG"

# backboard, leaves, carved frame and door, dial, bone, pendulum
THEMES = [
    ("Walnut", ["#6e4a30", "#c08a58", "#c7925f", "#54341f", "#f4ebd6", "#d29c64"]),
    ("Honey", ["#a8713a", "#f2bd70", "#f0bd76", "#6b3f1c", "#fff6df", "#ffcc7c"]),
    ("Painted green", ["#63442d", "#649a6e", "#c59462", "#24463a", "#f6eed8", "#dca66a"]),
]

K = 3
RD = 0.320          # dial radius
RF = 0.347          # outer radius of the carved frame


def _ramp_l(v):
    return max(0, min(255, int(v)))


def grain(w, h, seed, s, vertical=True, base=176, amp=1.0):
    """Greyscale side grain: long streaks with a slow wander."""
    a, b = (h, w) if vertical else (w, h)
    n = ImageChops.add(_noise(a, b, a / 3, 7 * s, seed), _noise(a, b, a / 8, 2.4 * s, seed + 1), 2)
    n = ImageChops.add(n, _noise(a, b, 5 * s, 1.6 * s, seed + 2), 2)
    n = n.point(lambda v: _ramp_l(base + (v - 128) * 0.95 * amp))
    return n.transpose(Image.TRANSPOSE) if vertical else n


def rgb(l, a=None):
    im = Image.merge("RGBA", (l, l, l, a if a is not None else Image.new("L", l.size, 255)))
    return im


def carve(mask, depth, lift=1.0, tone=170, tex=None):
    """Light a flat mask as a rounded relief lit from the upper left: greyscale RGBA."""
    hgt = ImageChops.multiply(mask.filter(ImageFilter.GaussianBlur(depth)), mask)
    o = max(1, round(depth * 0.9))
    emb = ImageChops.subtract(hgt, ImageChops.offset(hgt, o, o), 1.0 / lift, 128)
    emb = emb.filter(ImageFilter.GaussianBlur(depth * 0.25))
    body = tex if tex is not None else Image.new("L", mask.size, tone)
    out = ImageChops.add(body, emb, 1.0, -128)
    return rgb(out, mask)


# ------------------------------------------------------------------------------------- leaves

# half-width of one side of a vine leaf, from the stalk (t = 0) to the tip (t = 1)
PROFILE = [(0.00, 0.015), (0.04, 0.17), (0.01, 0.31), (0.14, 0.34), (0.20, 0.49), (0.30, 0.36), (0.36, 0.27),
           (0.46, 0.42), (0.58, 0.44), (0.60, 0.29), (0.63, 0.20), (0.73, 0.27), (0.84, 0.22), (0.85, 0.11), (1.00, 0.0)]


def _spline(pts, n=6):
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[q] + (p2[q] - p0[q]) * t + (2 * p0[q] - 5 * p1[q] + 4 * p2[q] - p3[q]) * t2
                                    + (3 * p1[q] - p0[q] - 3 * p2[q] + p3[q]) * t3) for q in (0, 1)))
    return out + [pts[-1]]


def leaf(N, base, deg, length, bend=0.06, width=1.0, seed=1, tone=172, outline=None):
    """One carved leaf on an N x N canvas; base in canvas pixels, deg = heading of the tip (0 = up)."""
    a = math.radians(deg - 90)
    u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))

    def P(t, w):
        s = w * width + bend * math.sin(math.pi * t)
        return (base[0] + (u[0] * t + v[0] * s) * length, base[1] + (u[1] * t + v[1] * s) * length)
    right = _spline(PROFILE)
    left = [(t, -w) for t, w in right]
    edge = [P(*p) for p in right] + [P(*p) for p in reversed(left)]
    mid = [P(t / 20, 0) for t in range(21)]
    x0, y0 = min(p[0] for p in edge) - 40, min(p[1] for p in edge) - 40
    w, h = int(max(p[0] for p in edge) - x0 + 40), int(max(p[1] for p in edge) - y0 + 40)

    def L(pts):
        return [(x - x0, y - y0) for x, y in pts]
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon(L(edge), fill=255)
    if outline:
        d = ImageDraw.Draw(outline[0])
        d.polygon(edge, fill=(0, 0, 0, 255), outline=outline[1], width=round(1.1 * K))
        d.line(mid[:-2], fill=outline[1], width=K)
        return
    body = grain(max(w, h), max(w, h), seed, K, base=tone, amp=0.55).rotate(-deg, resample=Image.BICUBIC).crop((0, 0, w, h))
    body = body.point(lambda q: q or tone)
    # the half facing the light stands a little higher than the other
    half = Image.new("L", (w, h), 128)
    lit_right = v[0] * -0.6 + v[1] * -0.8 > 0
    d = ImageDraw.Draw(half)
    d.polygon(L([P(*p) for p in right] + list(reversed(mid))), fill=150 if lit_right else 106)
    d.polygon(L([P(*p) for p in left] + list(reversed(mid))), fill=106 if lit_right else 150)
    body = ImageChops.add(body, half.filter(ImageFilter.GaussianBlur(2 * K)), 1.0, -128)
    out = carve(mask, 0.030 * length, lift=1.5, tex=body)
    # veins: a V-cut, dark on the side towards the light, bright on the far wall
    veins = [(mid[:19], 0.026)]
    for t0, t1, w1 in ((0.06, 0.19, 0.38), (0.25, 0.53, 0.34), (0.50, 0.74, 0.19)):
        for side in (1, -1):
            veins.append(([P(t0, 0), P(t0 + (t1 - t0) * 0.45, side * w1 * 0.52), P(t1, side * w1)], 0.017))
    cut = Image.new("L", (w, h), 0)
    lip = Image.new("L", (w, h), 0)
    dc, dl = ImageDraw.Draw(cut), ImageDraw.Draw(lip)
    for pts, th in veins:
        q = _spline(pts, 8)
        n = len(q) - 1
        for i in range(n):
            wd = max(K, th * length * (1 - 0.75 * i / n))
            dc.line(L([q[i], q[i + 1]]), fill=255, width=round(wd))
            dl.line([(x + wd * 0.7, y + wd * 0.8) for x, y in L([q[i], q[i + 1]])], fill=255, width=round(wd * 0.7))
    cut = ImageChops.multiply(cut.filter(ImageFilter.GaussianBlur(0.5 * K)), mask)
    lip = ImageChops.multiply(lip.filter(ImageFilter.GaussianBlur(0.5 * K)), mask)
    out.paste((248, 248, 248, 255), (0, 0), lip.point(lambda q: q * 150 // 255))
    out.paste((52, 52, 52, 255), (0, 0), cut.point(lambda q: q * 215 // 255))
    out.putalpha(mask)
    # thin dark girdle so overlapping leaves stay crisp
    ImageDraw.Draw(out).polygon(L(edge), outline=(48, 48, 48, 255), width=K)
    full = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    full.paste(out, (int(x0), int(y0)), out)
    return full


def _leaves(S):
    """(angle of the stalk round the dial, radius, heading, length, bend) for the right side; mirrored."""
    s = S / 438
    out = []
    for ang, r, head, ln, bend in ((153, 180, 106, 72, 0.07), (131, 175, 26, 96, -0.07), (101, 175, -4, 100, -0.06),
                                   (68, 178, -32, 92, -0.05)):
        out.append((ang, r * s, head, ln * s, bend))
    return out


def branches(S):
    """The two stems of the low leaves: tapered, curving out from under the rim, exact mirror images."""
    N = S * K
    c = S / 2
    s = S / 438
    ang, r, head, _, _ = _leaves(S)[0]
    p0 = polar(c, c, S * RF - 14 * s, 158)
    base = polar(c, c, r, ang)
    a = math.radians(head - 90)
    u = (math.cos(a), math.sin(a))
    p1 = (base[0] - u[0] * 30 * s, base[1] - u[1] * 30 * s)
    p2 = (base[0] + u[0] * 12 * s, base[1] + u[1] * 12 * s)
    m = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(m)
    for i in range(61):
        t = i / 60
        x, y = (((1 - t) ** 2) * p0[q] + 2 * t * (1 - t) * p1[q] + t * t * p2[q] for q in (0, 1))
        w = (6.2 - 2.4 * t) * s
        for mx in (x, S - x):
            d.ellipse([(mx - w) * K, (y - w) * K, (mx + w) * K, (y + w) * K], fill=255)
    return shadow(carve(m, 2.4 * K, lift=1.7, tone=150), 2 * K, 3 * K, 2 * K, 170)


def foliage(S, outline=None):
    N = S * K
    c = S / 2
    out = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    if not outline:
        out.alpha_composite(branches(S))
    for i, (ang, r, head, ln, bend) in enumerate(_leaves(S)):
        for side in (1, -1):  # 1: right side of the clock
            a = ang if side == 1 else 360 - ang
            bx, by = polar(c, c, r, a)
            args = (N, (bx * K, by * K), head * side, ln * K, bend * side)
            if outline:
                leaf(*args, outline=(out, outline))
                continue
            im = leaf(*args, seed=11 + i * 7 + (side > 0), tone=(166, 182, 188, 172)[i] - (10 if side > 0 else 0))
            out.alpha_composite(shadow(im, round(3 * K), round(5 * K), 3 * K, 175))
    return down(out, S)


# ------------------------------------------------------------------------------------- case

def board(S):
    """The backboard: dark vertical planks, falling away at the rim."""
    s = S / 438
    tex = grain(S, S, 3, s, base=152, amp=0.8)
    d = ImageDraw.Draw(tex)
    for x in (73, 146, 219, 292, 365):
        d.line([(x * s - 1, 0), (x * s - 1, S)], fill=52, width=max(1, round(2 * s)))
        d.line([(x * s + 1, 0), (x * s + 1, S)], fill=196, width=1)
    c = S / 2
    sh = Image.new("L", (S, S))
    sh.putdata([_ramp_l(255 * (1.0 - 0.5 * max(0.0, math.hypot(x - c, y - c) / c - 0.5) / 0.5
                        - 0.10 * (x + y - S) / S)) for y in range(S) for x in range(S)])
    return circle_clip(rgb(ImageChops.multiply(tex, sh)))


def niche(S):
    """The shadowed opening the pendulum swings in (black alpha)."""
    c = S / 2
    s = S / 438
    m = Image.new("L", (S * K, S * K), 0)
    ImageDraw.Draw(m).rounded_rectangle([(c - 52 * s) * K, 300 * s * K, (c + 52 * s) * K, 470 * s * K], radius=30 * s * K, fill=255)
    m = m.resize((S, S), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.5 * s))
    out = Image.new("RGBA", (S, S), (10, 5, 2, 0))
    out.putalpha(m.point(lambda v: v * 170 // 255))
    return circle_clip(out)


def _E(c, r):
    return [(c - r) * K, (c - r) * K, (c + r) * K, (c + r) * K]


def frame(S):
    """The turned and carved ring round the dial: a plain bead, then a rope of chisel cuts."""
    N = S * K
    c = S / 2
    R0, R1 = S * RD, S * RF
    m = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(m)
    d.ellipse(_E(c, R1), fill=255)
    d.ellipse(_E(c, R0), fill=0)
    out = carve(m, 2.6 * K, lift=1.7, tex=grain(N, N, 41, K, base=178, amp=0.6))
    d = ImageDraw.Draw(out)
    n = 72
    for i in range(n):
        a = i * 360 / n
        p = [tuple(v * K for v in polar(c, c, r, a + da)) for r, da in
             ((R0 + (R1 - R0) * 0.34, 0), (R0 + (R1 - R0) * 0.80, 3.6))]
        d.line(p, fill=(70, 70, 70, 255), width=round(1.5 * K))
        d.line([(x + 1.4 * K, y + 1.4 * K) for x, y in p], fill=(236, 236, 236, 255), width=K)
    d.ellipse(_E(c, R0 + (R1 - R0) * 0.22), outline=(66, 66, 66, 255), width=K)
    d.ellipse(_E(c, R1), outline=(46, 46, 46, 255), width=K)
    d.ellipse(_E(c, R0), outline=(36, 36, 36, 255), width=round(1.4 * K))
    return down(shadow(out, 2 * K, 5 * K, 4 * K, 190), S)


def dial(S):
    """A quiet, dark turned disc."""
    c = S / 2
    s = S / 438
    g = grain(S, S, 61, s, vertical=False, base=214, amp=0.45)
    sh = Image.new("L", (S, S))
    R = S * RD
    sh.putdata([_ramp_l(255 * (1.02 - 0.14 * (x + y - S) / S - 0.20 * max(0.0, math.hypot(x - c, y - c) / R - 0.6)))
                for y in range(S) for x in range(S)])
    out = rgb(ImageChops.multiply(g, sh))
    m = Image.new("L", (S * K, S * K), 0)
    ImageDraw.Draw(m).ellipse(_E(c, R + 1), fill=255)
    out.putalpha(m.resize((S, S), Image.LANCZOS))
    return out


def dial_shade(S):
    """The frame's shadow falling into the dial, and two turned grooves."""
    N = S * K
    c = S / 2
    R = S * RD
    M = Image.new("L", (N, N), 0)
    ImageDraw.Draw(M).ellipse(_E(c, R), fill=255)
    M2 = ImageChops.offset(M, 4 * K, 6 * K)
    inner = ImageChops.multiply(ImageChops.subtract(M, M2).filter(ImageFilter.GaussianBlur(3 * K)), M)
    out = Image.new("RGBA", (N, N), (12, 6, 2, 0))
    out.putalpha(inner.point(lambda v: min(255, v * 2) * 165 // 255))
    d = ImageDraw.Draw(out)
    for r in (R - S * 0.100, R - S * 0.008):
        d.ellipse(_E(c, r), outline=(14, 6, 2, 150), width=round(1.2 * K))
        d.ellipse(_E(c, r - 1.3), outline=(255, 232, 200, 45), width=K)
    return down(out, S)


def numerals(S):
    labels = dict(enumerate("XII I II III IV V VI VII VIII IX X XI".split()))
    return roman_glyphs(S, labels, S * (RD - 0.053), S * 0.0475, weight=620)


# ------------------------------------------------------------------------------------- door and bird

def door_geo(S):
    s = S / 438
    return S / 2, round(45 * s), round(39 * s), round(46 * s)  # cx, cy, w, h


def _arch(cx, y0, w, y1):
    pts = [((cx - w / 2) * K, y1 * K)]
    for i in range(19):
        a = math.pi - math.pi * i / 18
        pts.append(((cx + w / 2 * math.cos(a)) * K, (y0 + w / 2 - w / 2 * math.sin(a)) * K))
    pts.append(((cx + w / 2) * K, y1 * K))
    return pts


def house(S):
    """Gable roof and door surround (greyscale, tinted as the frame)."""
    s = S / 438 * 0.85
    N = S * K
    cx, cy, w, h = door_geo(S)
    y0, y1 = cy - h / 2, cy + h / 2

    def P(*pts):
        return [(x * K, y * K) for x, y in pts]
    out = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    wall = Image.new("L", (N, N), 0)
    ImageDraw.Draw(wall).polygon(P((cx - 39 * s, y1 + 7 * s), (cx - 39 * s, y0 + 3 * s), (cx, y0 - 17 * s),
                                   (cx + 39 * s, y0 + 3 * s), (cx + 39 * s, y1 + 7 * s)), fill=255)
    out.alpha_composite(shadow(carve(wall, 2 * K, tex=grain(N, N, 71, K, base=146, amp=0.9)), 2 * K, 4 * K, 3 * K, 180))
    for pts in ([(cx - 52 * s, y0 + 8 * s), (cx + 2 * s, y0 - 25 * s), (cx + 2 * s, y0 - 13 * s), (cx - 47 * s, y0 + 17 * s)],
                [(cx + 52 * s, y0 + 8 * s), (cx - 2 * s, y0 - 25 * s), (cx - 2 * s, y0 - 13 * s), (cx + 47 * s, y0 + 17 * s)],
                [(cx - 43 * s, y1 + 3 * s), (cx + 43 * s, y1 + 3 * s), (cx + 43 * s, y1 + 11 * s), (cx - 43 * s, y1 + 11 * s)]):
        m = Image.new("L", (N, N), 0)
        ImageDraw.Draw(m).polygon(P(*pts), fill=255)
        out.alpha_composite(shadow(carve(m, 2 * K, lift=1.6, tone=196), K, 3 * K, 2 * K, 170))
    m = Image.new("L", (N, N), 0)
    ImageDraw.Draw(m).polygon(_arch(cx, y0 - 4 * s, w + 9 * s, y1 + 3 * s), fill=255)
    out.alpha_composite(shadow(carve(m, 1.8 * K, lift=1.6, tone=186), K, 2 * K, 2 * K, 150))
    return down(out, S)


def door_closed(S):
    N = S * K
    cx, cy, w, h = door_geo(S)
    y0, y1 = cy - h / 2, cy + h / 2
    m = Image.new("L", (N, N), 0)
    ImageDraw.Draw(m).polygon(_arch(cx, y0, w, y1), fill=255)
    out = carve(m, 1.6 * K, lift=1.3, tex=grain(N, N, 83, K, base=170, amp=1.0))
    d = ImageDraw.Draw(out)
    for dx in (-w / 4, 0, w / 4):
        x = (cx + dx) * K
        top = y0 + w / 2 - math.sqrt(max(0, (w / 2) ** 2 - dx * dx))
        d.line([x, (top + 1) * K, x, y1 * K], fill=(66, 66, 66, 255), width=round(1.3 * K))
        d.line([x + 1.3 * K, (top + 1.5) * K, x + 1.3 * K, y1 * K], fill=(225, 225, 225, 255), width=round(0.8 * K))
    d.ellipse([(cx + 3) * K, (cy + 3) * K, (cx + 8) * K, (cy + 8) * K], fill=(250, 250, 250, 255), outline=(50, 50, 50, 255), width=K)
    d.polygon(_arch(cx, y0, w, y1), outline=(40, 40, 40, 255), width=round(1.2 * K))
    return down(out, S)


def door_open(S):
    """The dark loft behind the door, and the two halves swung back."""
    N = S * K
    cx, cy, w, h = door_geo(S)
    y0, y1 = cy - h / 2, cy + h / 2
    s = S / 438 * 0.85
    hole = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(hole)
    d.polygon(_arch(cx, y0, w, y1), fill=(16, 8, 4, 255))
    d.polygon(_arch(cx, y0 + 7, w - 12, y1), fill=(30, 16, 8, 255))
    leaves = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    for side in (-1, 1):
        m = Image.new("L", (N, N), 0)
        x = cx + side * w / 2
        ImageDraw.Draw(m).polygon([(x * K, (y0 + w * 0.33) * K), ((x + side * 13 * s) * K, (y0 + w * 0.16) * K),
                                   ((x + side * 13 * s) * K, (y1 + 3 * s) * K), (x * K, y1 * K)], fill=255)
        leaves.alpha_composite(shadow(carve(m, 1.4 * K, lift=1.5, tone=182), K, 2 * K, 2 * K, 160))
    return down(hole, S), down(leaves, S)


def bird(S):
    """The cuckoo on its perch (painted, not tinted), looking left."""
    s = S / 438 * 0.85
    cx, cy, w, h = door_geo(S)
    N = S * K
    out = Image.new("RGBA", (N, N), (0, 0, 0, 0))

    def P(*pts):
        return [((cx + x * s) * K, (cy + y * s) * K) for x, y in pts]

    def solid(pts, col, depth=1.6):
        m = Image.new("L", (N, N), 0)
        ImageDraw.Draw(m).polygon(P(*pts), fill=255)
        im = carve(m, depth * K, lift=1.7, tone=200)
        ch = im.split()
        out.alpha_composite(Image.merge("RGBA", [q.point(lambda v, m_=m_: min(255, v * m_ // 200))
                                                 for q, m_ in zip(ch[:3], hexrgb(col))] + [ch[3]]))

    def oval(x, y, rx, ry, tilt=0):
        t = math.radians(tilt)
        return [(x + rx * math.cos(a) * math.cos(t) - ry * math.sin(a) * math.sin(t),
                 y + rx * math.cos(a) * math.sin(t) + ry * math.sin(a) * math.cos(t))
                for a in (i * math.tau / 40 for i in range(40))]
    solid([(9, 5), (27, -3), (25, 5), (28, 9), (10, 14)], "#5d6b7c")          # tail
    solid(oval(2, 8, 15, 11.5, -14), "#8494a8", 2.4)                          # body
    solid(oval(-4, 10, 9, 8.5, -10), "#efe2c4", 2.0)                          # breast
    solid(oval(-6, -4, 9.5, 9), "#8fa0b4", 2.2)                               # head
    solid([(-13.5, -7), (-23, -3.5), (-13.5, -1)], "#eda63a", 0.9)            # beak
    solid([(-1, 3), (9, 1), (19, 6), (8, 14), (1, 12)], "#667488", 1.6)       # wing
    d = ImageDraw.Draw(out)
    d.ellipse([*P((-10.5, -8))[0], *P((-5.5, -3))[0]], fill=(250, 196, 60, 255))
    d.ellipse([*P((-9.4, -6.9))[0], *P((-6.4, -3.9))[0]], fill=(20, 12, 6, 255))
    d.ellipse([*P((-8.8, -6.4))[0], *P((-7.6, -5.2))[0]], fill=(255, 255, 255, 255))
    d.rounded_rectangle([*P((-17, 19))[0], *P((17, 23.5))[0]], radius=2 * K, fill=(176, 122, 68, 255), outline=(60, 36, 16, 255), width=K)
    return down(out, S)


# ------------------------------------------------------------------------------------- pendulum

def pendulum_geo(S):
    s = S / 438
    return S / 2, round(330 * s), round(60 * s)  # pivot x, pivot y, rod length to the bob's stalk


def pendulum(S, outline=None):
    """Rod and leaf bob in a tile whose centre is the pivot."""
    s = S / 438
    _, _, L = pendulum_geo(S)
    w, h = round(72 * s / 2) * 2, round(116 * s) * 2
    N = max(w, h) * K
    cx, cy = w / 2 * K, h / 2 * K
    out = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    base = (cx, cy + (L - 8 * s) * K)
    args = (N, base, 180, 47 * s * K, 0.0)
    if outline:
        d = ImageDraw.Draw(out)
        d.line([cx, cy, cx, base[1]], fill=outline, width=round(1.4 * K))
        leaf(*args, width=1.05, outline=(out, outline))
    else:
        rod = Image.new("L", (N, N), 0)
        ImageDraw.Draw(rod).rectangle([cx - 2.6 * s * K, cy, cx + 2.6 * s * K, base[1] + 6 * s * K], fill=255)
        out.alpha_composite(carve(rod, 1.6 * K, lift=1.7, tone=186))
        bob = leaf(*args, width=1.05, seed=97, tone=196)
        out.alpha_composite(shadow(bob, K, 3 * K, 2 * K, 150))
    return out.crop((0, 0, w * K, h * K)).resize((w, h), Image.LANCZOS)


# ------------------------------------------------------------------------------------- hands

def _hand(S, which):
    """Pierced bone hands: a white-alpha silhouette with its own shallow relief."""
    N = S * 4
    c = S / 2
    s = S / 438 * 1.11  # scaled with the dial
    m = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(m)

    def P(x, r):
        return ((c + x * s) * 4, (c - r * s) * 4)

    def poly(pts, fill=255):
        d.polygon([P(*p) for p in pts], fill=fill)

    def disc(x, r, rad, fill=255):
        px, py = P(x, r)
        q = rad * s * 4
        d.ellipse([px - q, py - q, px + q, py + q], fill=fill)

    def heart(r0, k):
        """A spade-shaped finial with three piercings, its point at r0 + 30k."""
        half = [(0, 30), (3.5, 22), (9, 16), (13.5, 9), (13.5, 2), (10, -3), (5, -2.5), (2.5, 1)]
        pts = _spline([(x * k, r0 + y * k) for x, y in half], 6)
        poly(pts + [(-x, y) for x, y in reversed(pts)])
        for x, y, rr in ((-6.4, 5.4, 4.0), (6.4, 5.4, 4.0), (0, 15.5, 3.3)):
            disc(x * k, r0 + y * k, rr * k, 0)
    if which == "hour":
        poly([(-3.6, -4), (3.6, -4), (2.6, 46), (-2.6, 46)])
        heart(47, 1.14)
        for side in (-1, 1):
            disc(side * 6.5, 27, 6.6)
            disc(side * 6.5, 27, 3.4, 0)
        poly([(-2.6, 18), (2.6, 18), (2.6, 36), (-2.6, 36)])
        disc(0, -18, 8.5)
        disc(0, -18, 4.2, 0)
        poly([(-2.6, 0), (2.6, 0), (2.6, -11), (-2.6, -11)])
    else:
        poly([(-3.2, -4), (3.2, -4), (1.6, 96), (-1.6, 96)])
        poly([(0, 116), (4.4, 101), (1.6, 94), (-1.6, 94), (-4.4, 101)])
        for side in (-1, 1):
            disc(side * 4.8, 84, 4.6)
            disc(side * 4.8, 84, 2.2, 0)
            disc(side * 6.4, 35, 6.6)
            disc(side * 6.4, 35, 3.4, 0)
            disc(side * 4.4, 47, 3.6)
        disc(0, 62, 6.0)
        disc(0, 62, 2.8, 0)
        poly([(-1.8, 30), (1.8, 30), (1.6, 55), (-1.6, 55)])
        for x, r in ((0, -24), (-5, -18), (5, -18)):
            disc(x, r, 5.2)
        poly([(-2.6, 0), (2.6, 0), (2.6, -18), (-2.6, -18)])
    mask = m.resize((S * K, S * K), Image.LANCZOS)
    body = carve(mask, 1.3 * K, lift=1.0, tone=236)
    d = ImageDraw.Draw(body)
    edge = ImageChops.subtract(mask, mask.filter(ImageFilter.MinFilter(3)))
    body.paste((120, 120, 120, 255), (0, 0), edge.point(lambda v: v * 3 // 4))
    body.putalpha(mask)
    return down(body, S), mask


def cap(S):
    c = S / 2
    N = S * K
    m = Image.new("L", (N, N), 0)
    ImageDraw.Draw(m).ellipse(_E(c, S * 0.025), fill=255)
    out = carve(m, 2.5 * K, lift=1.6, tone=196)
    d = ImageDraw.Draw(out)
    d.ellipse(_E(c, S * 0.025), outline=(70, 70, 70, 255), width=K)
    d.ellipse(_E(c, S * 0.009), fill=(90, 90, 90, 255))
    return down(shadow(out, 2 * K, 3 * K, 1.5 * K, 150), S)


def night_light(S, fn):
    """A smooth L mask of the light left in the room: fn(dx, dy, r, L) -> 0..1 (438 px units, L = facing the lamp)."""
    n = 146
    m = Image.new("L", (n, n), 0)
    px = m.load()
    for y in range(n):
        for x in range(n):
            dx, dy = ((x + 0.5) / n - 0.5) * 438, ((y + 0.5) / n - 0.5) * 438
            r = math.hypot(dx, dy)
            L = math.cos(math.atan2(dx, -dy) + math.radians(45))
            px[x, y] = round(255 * max(0.0, min(1.0, fn(dx, dy, r, L))))
    return m.resize((S, S), Image.BICUBIC)


def shaded(layer, mask, floor=0):
    """A lit layer under that light; floor is subtracted afterwards so it reaches black without an edge."""
    out = ImageChops.multiply(layer.convert("RGB"), Image.merge("RGB", [mask] * 3))
    out = out.point([max(0, v - floor) for v in range(256)] * 3).convert("RGBA")
    out.putalpha(layer.getchannel("A"))
    return out


def dimmed(layer, level):
    return shaded(layer, Image.new("L", layer.size, round(255 * level)))


def night_window(S):
    """A lamp left on in the loft: the little door has become a warm window, spilling onto the wood round it."""
    N = S * K
    cx, cy, w, h = door_geo(S)
    s = S / 438
    y0, y1 = cy - h / 2, cy + h / 2
    hole = Image.new("L", (N, N), 0)
    ImageDraw.Draw(hole).polygon(_arch(cx, y0 + 5 * s, w - 11 * s, y1 - 3 * s), fill=255)
    hole = down(hole, S)
    glow_ = field(S, lambda x, y: (lambda g: (110 + 138 * g, 48 + 130 * g, 8 + 66 * g))(
        math.exp(-(((x - cx) / (13 * s)) ** 2 + ((y - cy - 7 * s) / (20 * s)) ** 2))), dither=0.6).convert("RGBA")
    glow_.putalpha(hole)
    bars = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(bars)
    dark = (44, 22, 8, 255)
    d.line([cx * K, y0 * K, cx * K, y1 * K], fill=dark, width=round(2.6 * s * K))
    d.line([(cx - w / 2 + 4 * s) * K, (cy + 1 * s) * K, (cx + w / 2 - 4 * s) * K, (cy + 1 * s) * K], fill=dark, width=round(2.6 * s * K))
    bars = down(bars, S)
    bars.putalpha(ImageChops.multiply(bars.getchannel("A"), hole))
    spill = Image.new("RGBA", (S, S), (226, 132, 40, 0))
    spill.putalpha(hole.filter(ImageFilter.GaussianBlur(11 * s)).point(lambda v: max(0, v * 130 // 255 - 8)))
    spill.alpha_composite(glow_)
    spill.alpha_composite(bars)
    return spill


def build(S):
    c = S / 2
    s = S / 438
    opened, flaps = door_open(S)
    nums = numerals(S)
    imgs = {"board": board(S), "niche": niche(S), "foliage": foliage(S), "frame": frame(S), "dial": dial(S),
            "shade": dial_shade(S), "nums": nums, "house": house(S), "door": door_closed(S), "hole": opened,
            "flaps": flaps, "bird": bird(S), "cap": cap(S), "pend": pendulum(S)}
    imgs["nums_sh"] = silhouette_shadow(nums, 1.2, 180)
    imgs["pend_sh"] = silhouette_shadow(imgs["pend"], 3.0, 120)
    for key in ("hour", "minute"):
        imgs[key], _ = _hand(S, key)
        imgs[f"{key}_sh"] = silhouette_shadow(imgs[key], 2.6, 140)
        imgs[f"{key}_aod"] = dimmed(imgs[key], 0.88)

    # always-on: the room is dark, one lamp at the upper left and a light left on in the loft
    loft = lambda dx, dy: math.exp(-(dx * dx + (dy + 172) ** 2) / (2 * 46.0 ** 2))
    planks = night_light(S, lambda dx, dy, r, L: 0.70 * loft(dx, dy) * (1 - smooth(185, 218, r)))
    leaves = night_light(S, lambda dx, dy, r, L: 0.13 + 0.37 * max(0.0, L) ** 4 * smooth(120, 165, r) + 0.20 * loft(dx, dy))
    rope = night_light(S, lambda dx, dy, r, L: 0.02 + 0.50 * max(0.0, L) ** 5 + 0.20 * loft(dx, dy) + 0.10 * max(0.0, -L) ** 8)
    gable = night_light(S, lambda dx, dy, r, L: 0.42 + 0.30 * max(0.0, -dx) / 45)
    imgs["n_board"] = shaded(imgs["board"], planks, 13)
    imgs["n_leaves"] = shaded(imgs["foliage"], leaves, 15)
    imgs["n_pend"] = dimmed(imgs["pend"], 0.28)
    imgs["n_frame"] = shaded(imgs["frame"], rope, 11)
    imgs["n_house"] = shaded(imgs["house"], gable, 6)
    imgs["n_window"] = night_window(S)
    imgs["n_nums"] = dimmed(imgs["nums"], 0.62)
    imgs["cap_aod"] = dimmed(imgs["cap"], 0.78)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    swing = "13 * sin([SECOND_MILLISECOND] * 3.14159)"  # one full swing every two seconds
    px, py, _ = pendulum_geo(S)

    def pend(res, dx=0, dy=0, move=True):
        im = imgs[res]
        inner = (f'<Transform target="angle" value="{xml_escape(swing)}">'
                 f'<Animation duration="0.1" interpolation="LINEAR"/></Transform>') if move else ""
        return part_image(res, round(px - im.width / 2 + dx), round(py - im.height / 2 + dy), im.width, im.height, inner=inner)

    def seen(res, out_):
        cond = "[MINUTE] == 0 ? 255 : 0" if out_ else "[MINUTE] == 0 ? 0 : 255"
        return full_image(res, S, f'<Transform target="alpha" value="{xml_escape(cond)}"/>')

    def turn(res, expr):
        return rotating(res, S, expr)

    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("board", S), 0),
            full_image("niche", S),
            pend("pend_sh", 6, 9),
            tinted(pend("pend"), 5),
            tinted(full_image("foliage", S), 1),
            tinted(full_image("frame", S), 2),
            tinted(full_image("dial", S), 3),
            full_image("shade", S),
            part_image("nums_sh", 2, 3, S, S),
            tinted(full_image("nums", S), 4),
            tinted(full_image("house", S), 2),
            tinted(seen("door", False), 2),
            seen("hole", True),
            tinted(seen("flaps", True), 2),
            seen("bird", True),
            shadow_part("hour_sh", S, hour_expr, 3, 5),
            tinted(turn("hour", hour_expr), 4),
            shadow_part("minute_sh", S, min_expr, 4, 7),
            tinted(turn("minute", min_expr), 4),
            tinted(full_image("cap", S), 4),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("n_board", S), 0),
            tinted(pend("n_pend", move=False), 5),
            tinted(full_image("n_leaves", S), 1),
            tinted(full_image("n_frame", S), 2),
            tinted(full_image("n_house", S), 2),
            full_image("n_window", S),
            tinted(full_image("n_nums", S), 4),
            shadow_part("hour_sh", S, hour_expr, 1, 2),
            tinted(turn("hour_aod", hour_expr), 4),
            shadow_part("minute_sh", S, min_expr, 1, 2),
            tinted(turn("minute_aod", min_expr), 4),
            tinted(full_image("cap_aod", S), 4),
        ], "ambient"),
    ])
    configs, strings = theme_config(THEMES, label="Wood")
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("chalet", S, "10:08:32", spec=spec).convert("RGB")
    return spec
