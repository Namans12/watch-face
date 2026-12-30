"""Koi: a night pond seen from above. Deep teal-ink water with faint caustics, twelve lily pads at the
hours (a pale lotus at twelve), and two koi for hands: the broad orange-and-white one circles close in and
tells the hour, the slim gold one circles further out and tells the minute. A thread of light runs from
the centre to each fish's head (short and thick for the hour), and a firefly glides round the rim once a
minute."""
from faces.lib import *
from faces.guilloche import night_hand

NAME = "Koi"
CLOCK = "ANALOG"

# water tint
THEMES = [
    ("Jade pond", ["#1d5a5c"]),
    ("Indigo", ["#2a3f74"]),
    ("Ink", ["#3a4650"]),
]

HOUR = dict(ring=0.190, length=0.222, width=0.0415, tail=0.092)
MINUTE = dict(ring=0.312, length=0.212, width=0.0260, tail=0.078)
SHADOW = (0.026, 0.038)  # koi shadow offset on the pond floor (light from the upper left)


def _sm(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def water(S):
    """Greyscale water (tinted live): a soft pool of light, sunken stones and faint caustics."""
    n = S // 2
    rnd = random.Random(11)
    pts = {}

    def cell(i, j):
        if (i, j) not in pts:
            pts[i, j] = (i + rnd.random(), j + rnd.random())
        return pts[i, j]
    stones = [(rnd.uniform(0.08, 0.92), rnd.uniform(0.08, 0.92), rnd.uniform(0.03, 0.09), rnd.uniform(-0.09, 0.11)) for _ in range(34)]
    im = Image.new("F", (n, n))
    px = im.load()
    for y in range(n):
        for x in range(n):
            u, v = x / n, y / n
            d = math.hypot(u - 0.42, v - 0.38)
            val = 232 - 205 * _sm(0.0, 0.78, d)
            val += 30 * (vnoise3(u * 5, v * 5, 0.3, 5) - 0.5) + 14 * (vnoise3(u * 13, v * 13, 2.1, 6) - 0.5)
            # caustics: the thin bright seams of a warped cell pattern
            wx = u * 6.2 + 0.9 * vnoise3(u * 7, v * 7, 1.0, 2)
            wy = v * 6.2 + 0.9 * vnoise3(u * 7, v * 7, 4.0, 3)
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
            seam = max(0.0, 1 - (math.sqrt(f2) - math.sqrt(f1)) / 0.16) ** 2
            val += 66 * seam * vnoise3(u * 3.4, v * 3.4, 7.0, 9) * (1 - 0.6 * _sm(0.2, 0.7, d))
            px[x, y] = val
    lay = Image.new("L", (n, n), 128)
    sd = ImageDraw.Draw(lay)
    for sx, sy, r, k in stones:
        sd.ellipse([(sx - r) * n, (sy - r * 0.8) * n, (sx + r) * n, (sy + r * 0.8) * n], fill=int(128 + 160 * k))
    lay = lay.filter(ImageFilter.GaussianBlur(n * 0.018)).load()
    for y in range(n):
        for x in range(n):
            px[x, y] = px[x, y] + (lay[x, y] - 128) * 0.9
    g = im.convert("L").resize((S, S), Image.BICUBIC)
    noise = Image.frombytes("L", (S, S), random.Random(3).randbytes(S * S)).point(lambda v: 125 + v // 42)
    return ImageChops.add(g, noise, 1, -128).convert("RGBA")


def pad_sprite(r, seed):
    """One lily pad with its notch, veins, mottling and a wet rim lit from the upper left."""
    k = 3
    rnd = random.Random(seed)
    R = r * k
    N = int(R * 2.3)
    c = N / 2
    notch = rnd.uniform(-math.pi, math.pi)
    base = rnd.choice([(46, 104, 66), (58, 112, 62), (38, 92, 70), (66, 108, 54), (44, 98, 60)])
    veins = rnd.randint(11, 14)
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    px = im.load()
    for y in range(N):
        for x in range(N):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            d = math.hypot(dx, dy)
            if d > R * 1.06:
                continue
            a = math.atan2(dy, dx)
            edge = R * (0.975 + 0.025 * math.sin(a * 5 + seed) + 0.012 * math.sin(a * 11 + seed * 2))
            da = abs((a - notch + math.pi) % (2 * math.pi) - math.pi)
            if d > edge or (da < 0.23 * min(1.0, d / edge + 0.15) and d > R * 0.04):
                continue
            q = d / edge
            light = 1.0 + 0.30 * (-dx * 0.6 - dy * 0.75) / R
            va = abs((((a - notch) / (2 * math.pi) * veins) % 1) - 0.5) * 2  # 1 on a vein
            vein = max(0.0, (va - 1 + 0.11 / (q * 3 + 0.25)) / (0.11 / (q * 3 + 0.25))) * (1 - q * 0.7)
            m = vnoise3(x / (k * 4.5), y / (k * 4.5), seed * 1.7, 4) - 0.5
            rim = _sm(0.86, 0.98, q)
            lit = max(0.0, (-dx * 0.6 - dy * 0.8) / (d + 1))
            f = light * (1 + 0.22 * m - 0.14 * _sm(0.45, 0.9, q) * (1 - lit))
            col = [base[i] * f for i in range(3)]
            for i, v in enumerate((150, 188, 120)):
                col[i] += (v - col[i]) * 0.38 * vein
                col[i] += ((178, 214, 150)[i] - col[i]) * rim * lit * 0.62
                col[i] *= 1 - rim * (1 - lit) * 0.16
            px[x, y] = tuple(int(max(0, min(255, v))) for v in col) + (255,)
    return im.resize((round(N / k),) * 2, Image.LANCZOS)


def lotus(r):
    k = 4
    N = int(r * 2.4 * k)
    c = N / 2
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))

    def petal(ang, length, width, tip, root):
        nonlocal im
        lay = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for j in range(7):
            t = j / 6
            col = tuple(int(lerp(tip[i], root[i], t)) for i in range(3)) + (255,)
            ln, wd = length * (1 - 0.55 * t), width * (1 - 0.45 * t)
            left = [(c - wd / 2 * math.sin(math.pi * u) ** 0.8 * (1 - 0.25 * u), c - ln * u) for u in [i / 14 for i in range(15)]]
            right = [(2 * c - x, y) for x, y in reversed(left)]
            d.polygon(left + right, fill=col)
        lay = lay.rotate(-ang, resample=Image.BICUBIC, center=(c, c))
        sh = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        sh.paste((30, 20, 30, 90), (int(1.4 * k), int(2 * k)), lay.getchannel("A"))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(1.4 * k)))
        im.alpha_composite(lay)
    R = r * k
    for i in range(9):
        petal(i * 40 + 8, R * 1.08, R * 0.56, (246, 214, 222), (206, 130, 156))
    for i in range(7):
        petal(i * 360 / 7 + 30, R * 0.82, R * 0.46, (255, 238, 238), (224, 162, 178))
    for i in range(5):
        petal(i * 72 + 4, R * 0.55, R * 0.36, (255, 249, 244), (238, 200, 190))
    d = ImageDraw.Draw(im)
    for i in range(11):
        x, y = polar(c, c, R * 0.16 if i else 0, i * 36)
        d.ellipse([x - 1.6 * k, y - 1.6 * k, x + 1.6 * k, y + 1.6 * k], fill=(238, 190, 70, 255))
        d.ellipse([x - 1.0 * k, y - 1.2 * k, x + 0.4 * k, y + 0.2 * k], fill=(255, 232, 150, 255))
    return im.resize((round(N / k),) * 2, Image.LANCZOS)


def pads(S):
    """Twelve pads at the true hour angles, each casting its shadow down to the pond floor."""
    c = S / 2
    radii = [29, 19, 22, 25, 17, 21, 26, 20, 18, 24.5, 21, 18.5]
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    for h in range(12):
        r = radii[h] * S / 438
        x, y = polar(c, c, S * 0.427, h * 30)
        place(S, pad_sprite(r, 20 + h * 7), x, y, base=lay)
    # two tiny floating companions, away from the hour positions' reading
    for ang, rr, r, seed in ((17, 0.452, 6, 3), (224, 0.404, 7, 5)):
        x, y = polar(c, c, S * rr, ang)
        place(S, pad_sprite(r * S / 438, seed), x, y, base=lay)
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh.paste((0, 8, 12, 150), (round(S * 0.016), round(S * 0.023)), lay.getchannel("A"))
    out = sh.filter(ImageFilter.GaussianBlur(S * 0.011))
    out.alpha_composite(lay)
    x, y = polar(c, c, S * 0.427, 0)
    place(S, lotus(S * 0.044), x, y + 1, base=out)
    return out


def smooth(pts, n=7):
    """Closed Catmull-Rom curve through the control points, so fins have no facets."""
    out, m = [], len(pts)
    for i in range(m):
        p0, p1, p2, p3 = (pts[(i + j - 1) % m] for j in range(4))
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t
                                    + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t ** 3) for a in (0, 1)))
    return out


class Fish:
    """A koi bent along its ring. Body space: s runs from nose (0) to tail, t is outward from the ring.
    The middle of the head sits exactly at 12 o'clock, so rotating the image by the time angle aims it."""

    def __init__(self, S, spec, k=4):
        self.S, self.k = S, k
        self.r = spec["ring"] * S
        self.L = spec["length"] * S
        self.W = spec["width"] * S
        self.T = spec["tail"] * S
        self.head = 0.15 * self.L

    def wig(self, s):
        u = s / self.L
        return self.W * 0.34 * math.sin(math.pi * 2.0 * max(0.0, u - 0.2)) * min(1.2, u)

    def pt(self, s, t):
        a = (self.head - s) / self.r
        rr = self.r + t + self.wig(s)
        c = self.S / 2
        return ((c + rr * math.sin(a)) * self.k, (c - rr * math.cos(a)) * self.k)

    def half(self, s):
        u = s / self.L
        stops = [(0.15, 0.86), (0.30, 1.0), (0.45, 0.96), (0.62, 0.74), (0.80, 0.44), (0.92, 0.24), (1.0, 0.17)]
        if u < 0 or u > 1:
            return 0.0
        if u < 0.15:
            return self.W * 0.86 * math.sqrt(max(0.0, 1 - ((0.15 - u) / 0.15) ** 2))
        for (a, va), (b, vb) in zip(stops, stops[1:]):
            if u <= b:
                return self.W * lerp(va, vb, (u - a) / (b - a))
        return 0.0

    def fin(self, img, outline, rays, colour, alpha, ray_col):
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.polygon([self.pt(s, t) for s, t in smooth(outline)], fill=colour + (alpha,))
        for (s0, t0), (s1, t1) in rays:
            d.line([self.pt(lerp(s0, s1, i / 8), lerp(t0, t1, i / 8)) for i in range(9)], fill=ray_col, width=max(1, int(0.8 * self.k)))
        img.alpha_composite(lay)

    def draw(self, base, patch, fin_col, seed, th, flecks=False, pcol2=None):
        S, k = self.S, self.k
        L, W, T = self.L, self.W, self.T
        im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
        ray = (255, 255, 255, 80)
        # pectoral and pelvic fins (under the body)
        for sg in (-1, 1):
            for s0, size, al in ((0.29 * L, 1.0, 185), (0.60 * L, 0.55, 160)):
                w0 = self.half(s0) * 0.75 * sg
                e = W * 1.25 * size
                out = [(s0 - 0.04 * L, w0), (s0 + 0.03 * L, w0 + sg * e * 0.72), (s0 + 0.13 * L, w0 + sg * e),
                       (s0 + 0.20 * L, w0 + sg * e * 0.86), (s0 + 0.16 * L, w0 + sg * e * 0.42), (s0 + 0.10 * L, w0)]
                rays = [((s0, w0), p) for p in ((s0 + 0.08 * L, w0 + sg * e * 0.88), (s0 + 0.15 * L, w0 + sg * e * 0.86),
                                                (s0 + 0.18 * L, w0 + sg * e * 0.68))]
                self.fin(im, out, rays, fin_col, al, ray)
        # flowing forked tail
        s0 = 0.95 * L
        a = W * 0.16
        tail = [(s0, a), (s0 + T * 0.35, W * 0.55), (s0 + T * 0.72, W * 1.00), (s0 + T * 1.15, W * 1.20),
                (s0 + T * 0.98, W * 0.62), (s0 + T * 0.66, W * 0.08), (s0 + T * 0.84, -W * 0.34),
                (s0 + T * 1.02, -W * 0.90), (s0 + T * 0.66, -W * 0.80), (s0 + T * 0.30, -W * 0.45), (s0, -a)]
        rays = [((s0, 0), p) for p in ((s0 + T * 1.02, W * 0.98), (s0 + T * 0.82, W * 0.68), (s0 + T * 0.6, W * 0.34),
                                       (s0 + T * 0.58, -W * 0.14), (s0 + T * 0.7, -W * 0.5), (s0 + T * 0.9, -W * 0.82))]
        self.fin(im, tail, rays, fin_col, 172, ray)

        # body, shaded per pixel by inverting the bend
        px = im.load()
        c = S / 2
        pts = [self.pt(L * i / 24, sg * W * 1.5) for i in range(25) for sg in (-1, 1)]
        x0, y0 = max(0, int(min(p[0] for p in pts))), max(0, int(min(p[1] for p in pts)))
        x1, y1 = min(S * k, int(max(p[0] for p in pts)) + 2), min(S * k, int(max(p[1] for p in pts)) + 2)
        unit = S / 438
        for y in range(y0, y1):
            for x in range(x0, x1):
                dx, dy = (x + 0.5) / k - c, (y + 0.5) / k - c
                s = self.head - math.atan2(dx, -dy) * self.r
                if s < 0 or s > L:
                    continue
                t = math.hypot(dx, dy) - self.r - self.wig(s)
                w = self.half(s)
                if w <= 0 or abs(t) > w:
                    continue
                q = t / w
                u = s / L
                n = fbm3(s / (13 * unit), t / (11 * unit), seed * 0.37, 3, seed)
                m = _sm(th - 0.018, th + 0.018, n)
                if u < 0.07:
                    m *= _sm(0.04, 0.07, u)
                col = [lerp(base[i], patch[i], m) for i in range(3)]
                if flecks:
                    f = _sm(0.69, 0.72, fbm3(s / (6 * unit), t / (6 * unit), 9.1, 2, seed + 5)) * _sm(0.25, 0.35, u)
                    col = [lerp(col[i], pcol2[i], f) for i in range(3)]
                if 0.24 < u < 0.86:  # overlapping scales
                    cs = 4.6 * unit
                    row = math.floor(t / cs)
                    ss = (s + (cs / 2 if row % 2 else 0)) / cs % 1
                    tt = t / cs % 1 - 0.5
                    edge = math.hypot(ss - 0.25, tt)
                    sc = _sm(0.40, 0.55, edge) - _sm(0.55, 0.72, edge)
                    col = [v * (1 - 0.13 * sc * (1 - abs(q))) + 10 * (1 - _sm(0.1, 0.45, edge)) for v in col]
                z = math.sqrt(max(0.0, 1 - q * q))
                shade = 0.50 + 0.52 * z ** 0.8
                spec = 46 * max(0.0, 1 - ((q + 0.22) / 0.34) ** 2) * _sm(0.08, 0.25, u) * (1 - _sm(0.7, 0.95, u))
                col = [v * shade + spec for v in col]
                px[x, y] = tuple(int(max(0, min(255, v))) for v in col) + (255,)

        d = ImageDraw.Draw(im)
        # dorsal fin along the spine
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        top = [(L * (0.37 + 0.34 * i / 12), W * 0.05 + W * 0.02 * i / 12) for i in range(13)]
        bot = [(L * (0.37 + 0.34 * i / 12), W * 0.05 - W * 0.34 * math.sin(math.pi * (i / 12) ** 0.7)) for i in range(12, -1, -1)]
        dl.polygon([self.pt(*p) for p in top + bot], fill=fin_col + (120,))
        dl.line([self.pt(*p) for p in top], fill=(255, 244, 222, 170), width=int(1.1 * k))
        im.alpha_composite(lay)
        # gill line, eyes, barbels
        for sg in (-1, 1):
            d.line([self.pt(L * (0.245 + 0.03 * i / 8), sg * self.half(L * 0.26) * (0.58 + 0.36 * i / 8)) for i in range(9)],
                   fill=(110, 62, 36, 62), width=int(0.9 * k))
            ex, ey = self.pt(L * 0.095, sg * self.half(L * 0.095) * 0.70)
            er = W * 0.125 * k
            d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(22, 18, 22, 255))
            d.ellipse([ex - er * 0.55, ey - er * 0.6, ex - er * 0.05, ey - er * 0.1], fill=(255, 255, 255, 220))
            d.line([self.pt(L * 0.02, sg * W * 0.3), self.pt(-L * 0.035, sg * W * 0.52), self.pt(-L * 0.04, sg * W * 0.72)],
                   fill=fin_col + (210,), width=int(1.0 * k))
        out = im.resize((S, S), Image.LANCZOS)
        # the thread of light ends in a bead on the forehead: this is the exact time
        hx, hy = c, c - self.r - self.wig(self.head)
        bead = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
        br = max(1.8, W * 0.12)
        ImageDraw.Draw(bead).ellipse([(hx - br) * k, (hy - br) * k, (hx + br) * k, (hy + br) * k], fill=(255, 250, 222, 255))
        out.alpha_composite(glow(bead.resize((S, S), Image.LANCZOS), S * 0.007, 1.1))
        return out


def koi_shadow(S, fish):
    a = fish.getchannel("A").filter(ImageFilter.GaussianBlur(S * 0.013))
    out = Image.new("RGBA", (S, S), (0, 9, 14, 0))
    out.putalpha(a.point(lambda v: v * 175 // 255))
    return out


def thread(S, spec, width, k=4):
    """The thread of light from the centre to the head."""
    c = S / 2
    f = Fish(S, spec)
    end = f.r + f.wig(f.head)
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    n = 40
    for i in range(n):
        u = i / n
        y0, y1 = c - end * u, c - end * (i + 1) / n
        w = width * (1.0 - 0.25 * u)
        d.line([(c * k, y0 * k), (c * k, y1 * k - 1)], fill=(255, 238, 190, int(165 + 90 * u)), width=max(1, round(w * k)))
    return glow(im.resize((S, S), Image.LANCZOS), S * 0.008, 0.9)


def centre(S):
    """A pearl of air where the two threads begin."""
    k = 6
    c = S / 2
    R = S * 0.021
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(20):
        t = i / 19
        r = R * (1 - 0.82 * t)
        ox, oy = -R * 0.30 * t, -R * 0.34 * t
        col = tuple(int(lerp(a, b, t ** 0.9)) for a, b in zip((150, 122, 80), (255, 250, 232)))
        d.ellipse([(c + ox - r) * k, (c + oy - r) * k, (c + ox + r) * k, (c + oy + r) * k], fill=col + (255,))
    out = im.resize((S, S), Image.LANCZOS)
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh.paste((0, 8, 12, 160), (round(S * 0.008), round(S * 0.012)), out.getchannel("A"))
    sh = sh.filter(ImageFilter.GaussianBlur(S * 0.007))
    sh.alpha_composite(out)
    return sh


def firefly(S):
    """A firefly (with two fading ripples behind it) at 12 o'clock on the rim."""
    k = 4
    c = S / 2
    r = S * 0.478
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(34, 0, -1):
        u = i / 34
        x, y = polar(c, c, r, -u * 22)
        rr = S * 0.0042 * (1 - u * 0.75)
        d.ellipse([(x - rr) * k, (y - rr) * k, (x + rr) * k, (y + rr) * k], fill=(214, 240, 150, int(120 * (1 - u) ** 1.3)))
    rr = S * 0.0082
    d.ellipse([(c - rr) * k, (c - r - rr) * k, (c + rr) * k, (c - r + rr) * k], fill=(240, 255, 180, 255))
    rr *= 0.5
    d.ellipse([(c - rr) * k, (c - r - rr) * k, (c + rr) * k, (c - r + rr) * k], fill=(255, 255, 240, 255))
    return glow(im.resize((S, S), Image.LANCZOS), S * 0.012, 1.8)


def dimmed(img, k):
    """The same pixels with the lights turned down (colour only, the shape keeps its alpha)."""
    out = img.convert("RGB").point(lambda v: round(v * k)).convert("RGBA")
    out.putalpha(img.getchannel("A"))
    return out


def night_pads(S, lit):
    """Always-on: the lily pads and lotus as faint real shapes, their wet upper-left rims catching light."""
    c = S / 2
    flat = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    flat.alpha_composite(lit)  # the shadows are black on black, so only the pads themselves remain
    out = dimmed(flat, 0.25)
    # the wet rim of each pad still catches the light from the upper left
    a = lit.getchannel("A").point(lambda v: max(0, v - 200) * 255 // 55)
    moved = Image.new("L", (S, S), 0)
    off = max(1, round(S / 146))
    moved.paste(a, (off, off))
    rim = ImageChops.subtract(a, moved).filter(ImageFilter.GaussianBlur(S / 438))
    out.paste(dimmed(flat, 0.46), (0, 0), rim)
    # the twelve-o'clock lotus stays a touch clearer: it says which way is up
    m = Image.new("L", (S, S), 0)
    x, y = polar(c, c, S * 0.427, 0)
    r = S * 0.052
    ImageDraw.Draw(m).ellipse([x - r, y - r, x + r, y + r], fill=255)
    out.paste(dimmed(flat, 0.50), (0, 0), m.filter(ImageFilter.GaussianBlur(S * 0.012)))
    # the pads at six and nine sit under the system's icon and unread dot: hold them back
    soft = Image.new("L", (S, S), 255)
    d = ImageDraw.Draw(soft)
    for ang in (180, 270):
        x, y = polar(c, c, S * 0.427, ang)
        d.ellipse([x - r * 1.3, y - r * 1.3, x + r * 1.3, y + r * 1.3], fill=190)
    out = ImageChops.multiply(out.convert("RGB"), Image.merge("RGB", [soft] * 3))
    return out.convert("RGBA")


def build(S):
    c = S / 2
    u = S / 438
    imgs = {"water": water(S), "pads": pads(S), "centre": centre(S), "fly": firefly(S)}
    imgs["hour"] = Fish(S, HOUR).draw((244, 236, 222), (226, 82, 34), (246, 196, 160), 8, 0.50,
                                      flecks=True, pcol2=(44, 36, 40))
    imgs["minute"] = Fish(S, MINUTE).draw((240, 208, 128), (252, 232, 172), (246, 222, 156), 21, 0.52)
    imgs["hour_sh"] = koi_shadow(S, imgs["hour"])
    imgs["minute_sh"] = koi_shadow(S, imgs["minute"])
    imgs["hour_line"] = thread(S, HOUR, 6.4 * u)
    imgs["minute_line"] = thread(S, MINUTE, 2.6 * u)
    # always-on: the same two painted fish and their threads, softly lit, on black water
    imgs["hour_aod"] = night_hand(imgs["hour"], lo=44, hi=200, halo=150)
    imgs["minute_aod"] = night_hand(imgs["minute"], lo=70, hi=212, halo=150)
    imgs["hour_line_aod"] = dimmed(imgs["hour_line"], 0.66)
    imgs["minute_line_aod"] = dimmed(imgs["minute_line"], 0.76)
    imgs["centre_aod"] = dimmed(imgs["centre"], 0.66)
    imgs["aod"] = night_pads(S, imgs["pads"])

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"

    def turn(res, expr, dx=0, dy=0):
        return part_image(res, dx, dy, S, S, inner=f'<Transform target="angle" value="{xml_escape(expr)}"/>')
    sx, sy = round(SHADOW[0] * S), round(SHADOW[1] * S)
    configs, strings = theme_config(THEMES, label="Water")
    scene = "\n    ".join([
        group("active", S, [
            full_image("water", S).replace("<PartImage ", f'<PartImage tintColor="{cfg(0)}" ', 1),
            full_image("pads", S),
            turn("hour_sh", hour_expr, sx, sy),
            turn("minute_sh", min_expr, sx, sy),
            turn("hour_line", hour_expr),
            turn("minute_line", min_expr),
            turn("hour", hour_expr),
            turn("minute", min_expr),
            full_image("centre", S),
            full_image("fly", S, SECOND_GLIDE),
        ], "active"),
        group("ambient", S, [
            full_image("aod", S),
            turn("hour_line_aod", hour_expr),
            turn("minute_line_aod", min_expr),
            turn("hour_aod", hour_expr),
            turn("minute_aod", min_expr),
            full_image("centre_aod", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    from mock_face import render
    spec["preview"] = render("koi", S, "10:08:32", spec=spec).convert("RGB")
    return spec
