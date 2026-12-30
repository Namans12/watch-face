"""Fulgur: a jewelled storm. A polished platinum rim, a satin chapter ring with engraved silver
minute ticks and twelve faceted applied markers, a glowing battery ring, and a translucent enamel
dial over wavy radial guilloche. Across the enamel a branching electrical discharge figure (forking
channels, as left in acrylic blocks) burns white-violet across it.

Live: faceted dark-rhodium sword hands with lume and their own shadows, a gliding white-gold
seconds hand, the battery ring, and every 12 seconds a brief double flicker of light through the
discharge. Themes: indigo/violet, black opal/teal, burgundy/rose, ink blue/ice."""
import re

from faces.lib import *
from faces.guilloche import night_hand

NAME = "Fulgur"
CLOCK = "ANALOG"

# enamel tint, chapter-ring tint, discharge and battery light
THEMES = [
    ("Indigo storm", ["#5a48dc", "#4a41a8", "#bfa2ff"]),
    ("Black opal", ["#1b5358", "#2b4a52", "#5cf2de"]),
    ("Burgundy rose", ["#b02250", "#7c2740", "#ff9cc2"]),
    ("Ink and ice", ["#1d68a8", "#2b4c74", "#a6dcff"]),
]

K = 3
# radii at S = 438
R_DIAL = 160.5       # enamel
R_BATT = 172.2       # battery ring
R_CH0, R_CH1 = 181.0, 206.0   # chapter ring
R_OUT = 219.0
SEED = 42
FLASH_PERIOD = 12    # seconds (divides 60, so the rhythm never breaks at the minute)

LX, LY = -0.60, -0.80   # screen direction towards the light


# ------------------------------------------------------------------ small tools

def _u(S):
    return S / 438


def _E(c, r, k=K, dx=0.0, dy=0.0):
    return [(c + dx - r) * k, (c + dy - r) * k, (c + dx + r) * k, (c + dy + r) * k]


def _L(S, k=K):
    return Image.new("L", (S * k, S * k), 0)


def _annulus_mask(S, r0, r1, k=K):
    m = _L(S, k)
    d = ImageDraw.Draw(m)
    d.ellipse(_E(S / 2, r1, k), fill=255)
    if r0 > 0:
        d.ellipse(_E(S / 2, r0, k), fill=0)
    return m


def _solid(S, rgb, alpha_mask):
    im = Image.new("RGBA", alpha_mask.size, tuple(rgb) + (255,))
    im.putalpha(alpha_mask)
    return im


def _scale(mask, f):
    return mask.point(lambda v: min(255, int(v * f)))


def _noise(n, seed, sd):
    rnd = random.Random(seed)
    return Image.frombytes("L", (n, n), bytes(int(max(0, min(255, rnd.gauss(128, sd)))) for _ in range(n * n)))


# ------------------------------------------------------------------ polished metal

PLAT = [(0.0, "#0e0f15"), (0.22, "#3a3d49"), (0.45, "#767b8a"), (0.68, "#b4b9c6"), (0.86, "#e2e5ee"), (1.0, "#ffffff")]


def _env(rx, ry, rz):
    """Brightness seen in a mirror direction: a big soft box upper left, a smaller one lower right,
    bright sky above, a dark horizon."""
    def box(x, y, z, sharp):
        n = math.sqrt(x * x + y * y + z * z)
        return max(0.0, (rx * x + ry * y + rz * z) / n) ** sharp
    v = 0.40 - 0.20 * ry
    v += 0.80 * box(-0.55, -0.72, 0.42, 9)
    v += 0.46 * box(0.62, 0.70, 0.36, 12)
    v += 0.34 * box(0.0, 0.0, 1.0, 14)
    v -= 0.30 * math.exp(-((rz - 0.22) / 0.20) ** 2)
    return v


def _turned_ring(S, r0, r1, t0, t1, steps=18, seg=240):
    """Polished annulus with a rounded cross-section; t0..t1 is the surface tilt (degrees, positive =
    facing outward) from the inner to the outer edge."""
    N = S * K
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lut = [tuple(int(v) for v in ramp(PLAT, i / 255)) + (255,) for i in range(256)]
    for q in range(steps):
        ro = r1 - (r1 - r0) * q / steps
        th = math.radians(lerp(t1, t0, (q + 0.5) / steps))
        nz, nr = math.cos(th), math.sin(th)
        for i in range(seg):
            a0 = 360 * i / seg
            phi = math.radians(a0 + 180 / seg - 90)
            nx, ny = nr * math.cos(phi), nr * math.sin(phi)
            v = _env(2 * nz * nx, 2 * nz * ny, 2 * nz * nz - 1)
            d.pieslice(_E(S / 2, ro), a0 - 90, a0 - 90 + 360 / seg + 0.5, fill=lut[int(max(0, min(1, v)) * 255)])
    im.putalpha(_annulus_mask(S, r0, r1))
    return im


# ------------------------------------------------------------------ the discharge figure

def _tree(S):
    """Forking discharge channels, fixed seed: straight jittery runs, acute forks. Returns segments
    (p0, p1, width); the width falls quickly from 3 px at the root to a hairline."""
    u, c = _u(S), S / 2
    rnd = random.Random(SEED)
    lim = (R_DIAL - 4.0) * u
    segs = []   # [p0, p1, parent index]

    def run(a, b, parent, rough):
        """One straight-ish run, kinked by midpoint displacement."""
        pts = [a, b]
        for amp in (rough, rough * 0.55):
            nxt = [pts[0]]
            for p, q in zip(pts, pts[1:]):
                d = math.dist(p, q)
                off = rnd.uniform(-amp, amp) * d
                nx, ny = -(q[1] - p[1]) / (d or 1), (q[0] - p[0]) / (d or 1)
                nxt += [((p[0] + q[0]) / 2 + nx * off, (p[1] + q[1]) / 2 + ny * off), q]
            pts = nxt
        for p, q in zip(pts, pts[1:]):
            segs.append([p, q, parent])
            parent = len(segs) - 1
        return parent

    def channel(p, base, length, depth, parent):
        done, side = 0.0, rnd.choice((-1, 1))
        while done < length:
            step = rnd.uniform(11, 19) * u * (1.0, 0.75, 0.55, 0.42)[depth]
            step = min(step, length - done + 2 * u)
            head = base + rnd.gauss(0, 17 + depth * 3)
            a = math.radians(head - 90)
            q = (p[0] + step * math.cos(a), p[1] + step * math.sin(a))
            if math.hypot(q[0] - c, q[1] - c) >= lim:
                break
            parent = run(p, q, parent, 0.17)
            p, done = q, done + step
            rest = length - done
            # calmer round the pivot, and no thicket where the channels leave the root
            chance = (0.86, 0.58, 0.36, 0.0)[depth]
            if math.hypot(p[0] - c, p[1] - c) < 62 * u:
                chance *= 0.45
            if depth == 0 and done < 46 * u:
                chance = 0.0
            if rest > 8 * u and rnd.random() < chance:
                off = side * rnd.uniform(24, 42)
                sub = min(rest * rnd.uniform(0.35, 0.65), (86, 38, 16)[depth] * u)
                channel(p, base + off, sub, depth + 1, parent)
                side = -side
            base += rnd.gauss(0, 2.0)

    # the root sits under the lip at the very edge of the enamel
    root = polar(c, c, (R_DIAL + 1.0) * u, 232)
    a = math.radians(48 - 90)
    start = (root[0] + 9 * u * math.cos(a), root[1] + 9 * u * math.sin(a))
    stem = run(root, start, -1, 0.10)
    for head, length in ((6, 262), (29, 292), (62, 290), (93, 232)):
        channel(start, head, length * u, 0, stem)

    weight = [math.dist(s[0], s[1]) for s in segs]
    for i in range(len(segs) - 1, -1, -1):
        if segs[i][2] >= 0:
            weight[segs[i][2]] += weight[i]
    first = min(i for i, s in enumerate(segs) if s[2] == stem)
    top = weight[first] * 1.15
    return [(s[0], s[1], (0.45 + 2.55 * min(1.0, weight[i] / top) ** 0.72) * u) for i, s in enumerate(segs)]


def _tree_mask(S, segs, grow_w=0.0, min_w=0.0):
    m = _L(S)
    d = ImageDraw.Draw(m)
    for p, q, w in segs:
        if w < min_w:
            continue
        W = max(2, round((w + grow_w) * K))
        a = 255 if w > 1.1 else 215
        d.line([p[0] * K, p[1] * K, q[0] * K, q[1] * K], fill=a, width=W)
        for x, y in (p, q):
            d.ellipse([x * K - W / 2, y * K - W / 2, x * K + W / 2, y * K + W / 2], fill=a)
    return m


def _calm(S):
    """Dimming mask (at K) that quietens the figure around the hand pivot."""
    u, c, N = _u(S), S / 2, S * K
    m = Image.new("L", (N, N), 255)
    ImageDraw.Draw(m).ellipse(_E(c, 66 * u), fill=150)
    return m.filter(ImageFilter.GaussianBlur(20 * u * K))


def _lit_mask(S, segs):
    """The channels with brightness by width: full on the main channels, faint in the twigs."""
    u = _u(S)
    m = _L(S)
    d = ImageDraw.Draw(m)
    for p, q, w in sorted(segs, key=lambda s: s[2]):
        W = max(3, round(max(w, 0.95 * u) * K))         # no hairlines: they shimmer on the wrist
        a = int(92 + 163 * max(0.0, min(1.0, (w / u - 0.55) / 0.95)))
        d.line([p[0] * K, p[1] * K, q[0] * K, q[1] * K], fill=a, width=W)
        if W > 3:
            for x, y in (p, q):
                d.ellipse([x * K - W / 2, y * K - W / 2, x * K + W / 2, y * K + W / 2], fill=a)
    return ImageChops.multiply(m, _calm(S)).filter(ImageFilter.GaussianBlur(0.3 * u * K))


def _wire(S, segs):
    """The discharge itself: white-hot along the channels, fading out into the twigs."""
    u = _u(S)
    m = _lit_mask(S, segs)
    mains = ImageChops.multiply(_tree_mask(S, segs, min_w=1.25 * u), _calm(S))
    a = ImageChops.add(m, _scale(mains.filter(ImageFilter.GaussianBlur(1.0 * u * K)), 0.6))
    return _solid(S, (250, 247, 255), a.resize((S, S), Image.LANCZOS))


def _white(S, mask_k):
    return _solid(S, (255, 255, 255), mask_k.resize((S, S), Image.LANCZOS))


def _glow_layers(S, segs):
    """flash: the coloured corona (tinted; shown all the time and doubled when it flickers).
    spark: a white bloom along the channels for the flicker."""
    u = _u(S)
    calm = _calm(S)
    mains = _tree_mask(S, segs, grow_w=2.6 * u, min_w=1.2 * u)
    wide = _tree_mask(S, segs, grow_w=1.8 * u)
    fa = ImageChops.add(_scale(mains.filter(ImageFilter.GaussianBlur(3.0 * u * K)), 1.05),
                        _scale(mains.filter(ImageFilter.GaussianBlur(9.0 * u * K)), 0.95))
    fa = ImageChops.add(fa, _scale(wide.filter(ImageFilter.GaussianBlur(1.8 * u * K)), 0.42))
    fa = ImageChops.multiply(fa, calm).resize((S, S), Image.LANCZOS)
    flash = _white(S, fa.resize((S * K, S * K)))
    limbs = _tree_mask(S, segs, grow_w=1.0 * u, min_w=1.2 * u)
    hot = ImageChops.add(_scale(_tree_mask(S, segs), 0.55), limbs)
    hot = ImageChops.add(hot, _scale(limbs.filter(ImageFilter.GaussianBlur(2.0 * u * K)), 1.2))
    hot = ImageChops.add(hot, _scale(limbs.filter(ImageFilter.GaussianBlur(9.0 * u * K)), 1.5))
    return flash, _white(S, ImageChops.multiply(hot, calm))


# ------------------------------------------------------------------ enamel over guilloche

def _enamel(S):
    """Greyscale (tinted live): depth gradient, sunray sheen and two-sided wavy radial cuts."""
    u, c, N = _u(S), S / 2, S * K
    R = (R_DIAL + 1) * u
    base = _L(S)
    d = ImageDraw.Draw(base)
    for i in range(360):
        a = math.radians(i + 0.5)
        # hot lobe towards the upper left and a weaker one opposite
        lobe = max(0.0, math.cos(a - math.radians(322))) ** 6 + 0.7 * max(0.0, math.cos(a - math.radians(142))) ** 6
        d.pieslice(_E(c, R), i - 90, i - 88.6, fill=int(128 + 92 * lobe))
    base = base.filter(ImageFilter.GaussianBlur(5 * u * K))
    # radial depth: luminous towards the middle, midnight at the rim
    fall = Image.new("L", (N, N), 0)
    fd = ImageDraw.Draw(fall)
    for i in range(90, 0, -1):
        t = i / 90
        fd.ellipse(_E(c, R * t * 1.01, K, -10 * u * (1 - t), -14 * u * (1 - t)), fill=int(255 - 190 * t ** 2.2))
    fall = fall.filter(ImageFilter.GaussianBlur(2 * K))
    g = ImageChops.multiply(base, fall)
    # guilloche: each ray is a wavy cut with one lit flank and one dark flank
    lit, dk = _L(S), _L(S)
    ld, dd = ImageDraw.Draw(lit), ImageDraw.Draw(dk)
    rays = 144
    for i in range(rays):
        a0 = 360 * i / rays
        pl, pd = [], []
        r = 14 * u
        while r <= R:
            wob = 0.95 * math.sin(r / u / 6.4) * u          # sideways amplitude in px
            a = a0 + math.degrees(wob / max(r, 30 * u))
            x, y = polar(c, c, r, a)
            tx, ty = math.cos(math.radians(a)), math.sin(math.radians(a))
            pl.append(((x - tx * 0.5 * u) * K, (y - ty * 0.5 * u) * K))
            pd.append(((x + tx * 0.5 * u) * K, (y + ty * 0.5 * u) * K))
            r += 2.4 * u
        ld.line(pl, fill=255, width=max(1, round(0.9 * u * K)))
        dd.line(pd, fill=255, width=max(1, round(1.0 * u * K)))
    # cuts catch the light where the sheen is
    g = ImageChops.add(g, ImageChops.multiply(lit, g.point(lambda v: min(255, int(20 + v * 0.55)))))
    g = ImageChops.subtract(g, ImageChops.multiply(dk, g.point(lambda v: int(v * 0.36))))
    g = down(g, S)
    g = ImageChops.add(g, _noise(S, 5, 2.2), 1, -128)
    a = down(_annulus_mask(S, 0, R), S)
    return Image.merge("RGBA", [g, g, g, a])


# ------------------------------------------------------------------ chapter ring (tinted satin)

def _satin(S):
    u, c, N = _u(S), S / 2, S * K
    r0, r1 = R_CH0 * u, R_CH1 * u
    g = _L(S)
    d = ImageDraw.Draw(g)
    for i in range(360):
        a = math.radians(i + 0.5)
        v = (0.50 + 0.42 * max(0.0, math.cos(a - math.radians(318))) ** 3
             + 0.30 * max(0.0, math.cos(a - math.radians(138))) ** 4)
        d.pieslice(_E(c, r1 + 1), i - 90, i - 88.6, fill=int(255 * v))
    g = g.filter(ImageFilter.GaussianBlur(5 * u * K))
    # circular brushing: many fine arcs of random strength
    br = Image.new("L", (N, N), 128)
    bd = ImageDraw.Draw(br)
    rnd = random.Random(11)
    r = r0
    while r < r1:
        bd.ellipse(_E(c, r), outline=128 + int(rnd.gauss(0, 13)), width=2)
        for _ in range(6):
            a = rnd.uniform(0, 360)
            bd.arc(_E(c, r), a, a + rnd.uniform(8, 40), fill=128 + int(rnd.gauss(0, 24)), width=2)
        r += 0.55 * u
    g = ImageChops.add(g, br, 1, -128)
    g = down(g, S)
    a = down(_annulus_mask(S, r0 - 1, r1 + 1), S)
    return Image.merge("RGBA", [g, g, g, a])


# ------------------------------------------------------------------ fixed metalwork

def _facet_fill(nx, ny, extra=0.0):
    lam = nx * LX + ny * LY
    v = 0.52 + 0.44 * lam + extra
    return tuple(int(x) for x in ramp(PLAT, v)) + (255,)


def _marker(S, d, ang, off, r_out, r_in, w_out, w_in):
    """Applied trapezoid marker: four bevels round a polished table, shaded by their facing."""
    c = S / 2
    a = math.radians(ang)
    ux, uy = math.sin(a), -math.cos(a)     # outwards
    tx, ty = math.cos(a), math.sin(a)      # clockwise

    def P(r, s):
        s += off
        return ((c + ux * r + tx * s) * K, (c + uy * r + ty * s) * K)
    u = _u(S)
    b = 2.6 * u
    o = [P(r_out, -w_out), P(r_out, w_out), P(r_in, w_in), P(r_in, -w_in)]
    i = [P(r_out - b, -w_out + b), P(r_out - b, w_out - b), P(r_in + b, w_in - b * 0.8), P(r_in + b, -w_in + b * 0.8)]
    for (p, q), n, ex in (((0, 1), (ux, uy), 0.0), ((1, 2), (tx, ty), -0.04), ((2, 3), (-ux, -uy), 0.0), ((3, 0), (-tx, -ty), 0.04)):
        d.polygon([o[p], o[q], i[q], i[p]], fill=_facet_fill(n[0], n[1], ex))
    # table: split along the spine so it flashes like a cut stone
    mo = P(r_out - b, 0)
    mi = P(r_in + b, 0)
    lit_left = (-tx) * LX + (-ty) * LY
    hi, lo = (238, 241, 248, 255), (158, 164, 180, 255)
    d.polygon([i[0], mo, mi, i[3]], fill=hi if lit_left >= 0 else lo)
    d.polygon([mo, i[1], i[2], mi], fill=lo if lit_left >= 0 else hi)
    d.line([mo, mi], fill=(255, 255, 255, 255), width=max(1, round(0.6 * u * K)))
    d.line(o + [o[0]], fill=(24, 24, 36, 235), width=max(1, round(0.7 * u * K)))


def _metal(S):
    u, c, N = _u(S), S / 2, S * K
    out = Image.new("RGBA", (N, N), (0, 0, 0, 0))

    def ring(r0, r1, fill):
        out.alpha_composite(_solid(S, fill[:3], _scale(_annulus_mask(S, r0 * u, r1 * u), fill[3] / 255)))

    def cast(r_edge, width, alpha, inward=True):
        """Shadow thrown onto a lower level by the raised ring that starts at r_edge."""
        hole = _L(S)
        ImageDraw.Draw(hole).ellipse(_E(c, r_edge * u, K, 3.0 * u, 4.2 * u), fill=255)
        sh = ImageChops.subtract(_annulus_mask(S, 0, r_edge * u), hole).filter(ImageFilter.GaussianBlur(width * u * K))
        sh = ImageChops.multiply(sh, _annulus_mask(S, 0, r_edge * u))
        out.alpha_composite(_solid(S, (2, 1, 10), _scale(sh, alpha)))

    # battery channel: a recessed, near-black trough with a dim unlit track
    cast(R_DIAL, 3.0, 0.9)
    ring(R_DIAL, R_CH0, (9, 8, 18, 255))
    cast(R_CH0, 2.2, 0.8)
    ring(R_BATT - 4.0, R_BATT + 4.0, (31, 29, 50, 255))
    ring(R_BATT + 3.2, R_BATT + 4.0, (64, 60, 92, 255))
    ring(R_BATT - 4.0, R_BATT - 3.2, (4, 3, 10, 255))

    # polished lips
    out.alpha_composite(_turned_ring(S, (R_DIAL - 0.8) * u, (R_DIAL + 3.6) * u, -62, 62, 8))
    out.alpha_composite(_turned_ring(S, (R_CH0 - 1.4) * u, (R_CH0 + 1.6) * u, -60, 55, 5))

    # engraved minute ticks, each a dark cut with a bright silver far wall
    cut, cd = canvas(S, K)
    for r, w in ((R_CH0 + 5.0, 0.7), (R_CH1 - 3.0, 0.7)):
        cd.ellipse(_E(c, r * u), outline=(12, 10, 30, 190), width=max(1, round(w * u * K)))
        cd.ellipse(_E(c, (r - 0.8) * u), outline=(214, 218, 236, 120), width=max(1, round(0.6 * u * K)))
    for m in range(60):
        if m % 5 == 0:
            continue
        a = math.radians(m * 6 - 90)
        for dx, dy, col, w in ((-0.9, -1.1, (8, 6, 22, 220), 1.5), (0.0, 0.0, (226, 229, 242, 255), 1.3)):
            pts = [((c + r * u * math.cos(a) + dx * u) * K, (c + r * u * math.sin(a) + dy * u) * K)
                   for r in (R_CH1 - 12.5, R_CH1 - 4.5)]
            cd.line(pts, fill=col, width=round(w * u * K))
    out.alpha_composite(cut)

    # the rim: a shadow onto the chapter ring, a dark seat, then platinum out to the edge
    cast(R_CH1, 2.4, 0.85)
    ring(R_CH1 - 0.6, R_CH1 + 1.6, (10, 9, 18, 255))
    out.alpha_composite(_turned_ring(S, (R_CH1 + 1.2) * u, (R_OUT - 8.4) * u, -58, -8, 8))
    out.alpha_composite(_turned_ring(S, (R_OUT - 8.4) * u, R_OUT * u, -16, 76, 20))
    ring(R_OUT - 8.9, R_OUT - 8.0, (30, 31, 42, 200))
    ring(R_OUT - 8.0, R_OUT - 7.3, (255, 255, 255, 110))

    # hard glints where the two soft boxes strike the polished rim
    for mid, span, al in ((318, 42, 0.95), (138, 30, 0.60)):
        for r, w, f in ((R_OUT - 4.2, 1.6, 1.0), (R_OUT - 12.0, 0.9, 0.7)):
            g = _L(S)
            gd = ImageDraw.Draw(g)
            for i in range(24):
                a0 = mid - 90 - span / 2 + span * i / 24
                gd.arc(_E(c, r * u), a0, a0 + span / 24 + 0.6, fill=int(255 * al * f * math.sin(math.pi * (i + 0.5) / 24) ** 1.5),
                       width=max(1, round(w * u * K)))
            out.alpha_composite(_solid(S, (255, 255, 255), g.filter(ImageFilter.GaussianBlur(0.5 * u * K))))

    # applied markers with their shadows
    mk, md = canvas(S, K)
    for h in range(12):
        ang = h * 30
        ro, ri = (R_CH1 - 1.5) * u, (R_CH0 - 1.5) * u
        if h == 0:
            for off in (-6.4 * u, 6.4 * u):
                _marker(S, md, ang, off, ro, ri, 5.6 * u, 4.2 * u)
        else:
            wide = 1.12 if h % 3 == 0 else 1.0
            _marker(S, md, ang, 0, ro, ri, 7.4 * u * wide, 4.8 * u * wide)
    sh = ImageChops.offset(mk.getchannel("A"), round(2.6 * u * K), round(3.8 * u * K)).filter(ImageFilter.GaussianBlur(2.0 * u * K))
    out.alpha_composite(_solid(S, (2, 1, 10), _scale(sh, 0.82)))
    out.alpha_composite(mk)

    # domed crystal over the enamel: a soft sky reflection upper left and a faint bounce opposite
    def crescent(r, ox, oy, blur, alpha):
        a, b = _L(S), _L(S)
        ImageDraw.Draw(a).ellipse(_E(c, r), fill=255)
        ImageDraw.Draw(b).ellipse(_E(c, r, K, ox, oy), fill=255)
        return _scale(ImageChops.subtract(a, b).filter(ImageFilter.GaussianBlur(blur * u * K)), alpha)
    gl = ImageChops.add(crescent((R_DIAL - 4) * u, 16 * u, 24 * u, 6, 0.12),
                        crescent((R_DIAL - 3) * u, -8 * u, -11 * u, 4, 0.08))
    out.alpha_composite(_solid(S, (214, 222, 255), gl))
    return down(out, S)


# ------------------------------------------------------------------ hands

def _sword(S, length, tail, half, neck, lume0, lume1):
    """Faceted sword hand in dark rhodium, pointing at 12, with a white lume inlay."""
    u, c, N = _u(S), S / 2, S * K
    out, d = canvas(S, K)
    prof = [(length, 0.0), (length - half * 2.1, half), (length * 0.20, neck), (0, neck * 0.9), (-tail + 5 * u, neck * 0.95),
            (-tail, neck * 0.55)]

    def P(x, r):
        return ((c + x) * K, (c - r) * K)
    left = [P(-w, r) for r, w in prof]
    right = [P(w, r) for r, w in prof]
    spine = [P(0, prof[-1][0]), P(0, length)]
    d.polygon(left + spine, fill=(150, 156, 174, 255))
    d.polygon(right + spine, fill=(50, 52, 68, 255))
    d.line(left, fill=(242, 244, 252, 255), width=round(1.1 * u * K), joint="curve")
    d.line(right, fill=(150, 154, 176, 255), width=round(0.8 * u * K), joint="curve")

    def width_at(r):
        for (r1, w1), (r2, w2) in zip(prof, prof[1:]):
            if r2 <= r <= r1:
                return w2 + (w1 - w2) * (r - r2) / (r1 - r2)
        return neck
    inset = 2.3 * u

    def lume(extra):
        rs = [lume0 + (lume1 - lume0) * i / 20 for i in range(21)]
        lw = [(r, max(0.8, min(width_at(r) - inset, half - inset)) + extra) for r in rs]
        return [P(-w, r) for r, w in lw] + [P(w, r) for r, w in reversed(lw)]
    d.polygon(lume(1.0 * u), fill=(16, 16, 28, 255))
    d.polygon(lume(0.0), fill=(246, 249, 255, 255))
    # the lume is a raised fill: shade its right flank
    rs = [lume0 + (lume1 - lume0) * i / 20 for i in range(21)]
    d.polygon([P(0.6 * u, r) for r in rs] + [P(max(0.8, width_at(r) - inset), r) for r in reversed(rs)], fill=(206, 214, 236, 255))
    hand = down(out, S)
    a = hand.getchannel("A")
    sh = _solid(S, (0, 0, 8), _scale(a.filter(ImageFilter.GaussianBlur(2.6 * u)), 0.72))
    # a thin dark keyline keeps the hand clear of the bright wire underneath
    key = _solid(S, (6, 5, 18), _scale(a.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.6 * u)), 0.9))
    key.alpha_composite(hand)
    return key, sh


def _second(S, shadow_pass=False):
    """Vector seconds: hairline white-gold needle with a tapered counterweight."""
    u, c = _u(S), round(S / 2)
    col = "#73000008" if shadow_pass else "#fff6e2c2"
    edge = None if shadow_pass else "#ffa98d5c"

    def line(r0, r1, w, colour=col, x=0.0):
        return (f'<Line startX="{round(c + x)}" startY="{round(c - r0 * u)}" endX="{round(c + x)}" endY="{round(c - r1 * u)}">'
                f'<Stroke color="{colour}" thickness="{w * u:.1f}" cap="ROUND"/></Line>')
    parts = [line(-14, 164, 1.8), line(2, 62, 2.6)]
    # counterweight: swells towards the end
    for r0, r1, w in ((-14, -23, 3.4), (-23, -31, 4.8), (-31, -39, 6.4), (-39, -46, 8.0)):
        parts.append(line(r0, r1, w))
    if edge:
        parts.append(line(-33, -45, 1.6, edge))
    r = round(4.6 * u)
    parts.append(f'<Ellipse x="{c - r}" y="{c - r}" width="{2 * r}" height="{2 * r}"><Fill color="{col}"/></Ellipse>')
    dx, dy = (round(3 * u), round(5 * u)) if shadow_pass else (0, 0)
    return (f'<PartDraw x="{dx}" y="{dy}" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">'
            + SECOND_GLIDE + "".join(parts) + "</PartDraw>")


def _hub(S):
    """Domed centre boss built from offset discs."""
    u, c = _u(S), S / 2
    out = []
    for r, dx, dy, col in ((11.5, 2.0, 3.0, "#8c000008"), (10.5, 0, 0, "#ff1c1c2a"), (9.6, -0.4, -0.5, "#ffc9cdd9"),
                           (8.4, 0.5, 0.6, "#ff555a6e"), (7.0, 0, 0, "#ff8b91a5"), (5.2, -0.8, -1.0, "#ffc4c9d8"),
                           (3.0, 0, 0, "#ff6e603f"), (2.3, -0.4, -0.5, "#fffff0c8"), (1.0, -0.9, -1.1, "#ffffffff")):
        d = max(2, round(2 * r * u))
        out.append(f'<Ellipse x="{round(c + dx * u - d / 2)}" y="{round(c + dy * u - d / 2)}" width="{d}" height="{d}"><Fill color="{col}"/></Ellipse>')
    return f'<PartDraw x="0" y="0" width="{S}" height="{S}">' + "".join(out) + "</PartDraw>"


# ------------------------------------------------------------------ live battery ring

def _battery(S):
    u, c = _u(S), round(S / 2)
    d = round(2 * R_BATT * u)

    def arc_(thick, colour):
        return (f'<PartDraw x="0" y="0" width="{S}" height="{S}">'
                f'<Arc centerX="{c}" centerY="{c}" width="{d}" height="{d}" startAngle="0" endAngle="0">'
                f'<Transform target="endAngle" value="3.6 * clamp([BATTERY_PERCENT], 0, 100)"/>'
                f'<Stroke color="{colour}" thickness="{thick * u:.1f}" cap="ROUND"/></Arc></PartDraw>')
    return arc_(17, cfg(3)) + arc_(11.5, cfg(4)) + arc_(7.0, cfg(2)) + arc_(2.4, "#e0ffffff")


# ------------------------------------------------------------------ always-on

def _night_bolt(S, segs):
    """The discharge for always-on: the same channels, thick at the root and tapering, with a wide soft halo,
    dying away to black towards the tips. Returns (channel glow and enamel-coloured halo, both tinted by the
    theme; white-hot core)."""
    u, c, N = _u(S), S / 2, S * K
    root = segs[0][0]
    body, hot = _L(S), _L(S)
    bd, hd = ImageDraw.Draw(body), ImageDraw.Draw(hot)
    for p, q, w in sorted(segs, key=lambda g: g[2]):
        if w < 0.72 * u:
            continue
        far = math.dist(root, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)) / (300 * u)
        f = max(0.0, 1.0 - 0.60 * far ** 2.0)
        for d, wide, v in ((bd, w * (0.55 + 0.55 * f), 255 * f ** 0.8 * min(1.0, 0.25 + w / (1.7 * u))),
                           (hd, w * 0.55, 255 * f ** 2 * max(0.0, min(1.0, (w / u - 1.0) / 1.2)))):
            W = max(2, round(wide * K))
            d.line([p[0] * K, p[1] * K, q[0] * K, q[1] * K], fill=int(v), width=W)
            if W > 3:
                for x, y in (p, q):
                    d.ellipse([x * K - W / 2, y * K - W / 2, x * K + W / 2, y * K + W / 2], fill=int(v))
    def finish(m):
        return _solid(S, (255, 255, 255), ImageChops.multiply(m, _calm(S)).resize((S, S), Image.LANCZOS)
                      .point(lambda v: v if v >= 12 else 0))
    glow = finish(ImageChops.lighter(_scale(body, 0.95), _scale(body.filter(ImageFilter.GaussianBlur(2.6 * u * K)), 1.0)))
    halo = finish(ImageChops.add(_scale(body.filter(ImageFilter.GaussianBlur(9.0 * u * K)), 1.85),
                                 _scale(body.filter(ImageFilter.GaussianBlur(3.5 * u * K)), 0.62)))
    core = ImageChops.multiply(hot, _calm(S)).resize((S, S), Image.LANCZOS).point(lambda v: v * 190 // 255 if v >= 16 else 0)
    return glow, halo, _solid(S, (246, 240, 255), core)


def _night_marks(S, metal):
    """The twelve faceted platinum markers, solid and dimmed, and a glint of the rim where the light strikes."""
    u, c = _u(S), S / 2
    mk, md = canvas(S, K)
    for h in range(12):
        ro, ri = (R_CH1 - 1.5) * u, (R_CH0 - 1.5) * u
        if h == 0:
            for off in (-6.4 * u, 6.4 * u):
                _marker(S, md, 0, off, ro, ri, 5.6 * u, 4.2 * u)
        else:
            wide = 1.12 if h % 3 == 0 else 1.0
            _marker(S, md, h * 30, 0, ro, ri, 7.4 * u * wide, 4.8 * u * wide)
    out = night_hand(down(mk, S), lo=34, hi=150, halo=0)
    g = _L(S)
    d = ImageDraw.Draw(g)
    for i in range(48):                                  # fades out at both ends
        a0 = 318 - 90 - 36 + 72 * i / 48
        d.arc(_E(c, R_OUT * u), a0, a0 + 2.2, fill=int(255 * math.sin(math.pi * (i + 0.5) / 48) ** 1.4),
              width=round(11 * u * K))
    rim = lights_down(metal, level=0.62, black=0.22)
    rim.putalpha(ImageChops.multiply(metal.getchannel("A"), down(g, S)).point(lambda v: v if v >= 12 else 0))
    out.alpha_composite(rim)
    return out


def _night_hub(S):
    """The stepped centre boss with its colours dimmed."""
    def dim(m):
        return '"#' + m[1] + "".join(f"{int(m[2][i:i + 2], 16) * 7 // 10:02x}" for i in (0, 2, 4)) + '"'
    return re.sub(r'"#([0-9a-f]{2})([0-9a-f]{6})"', dim, _hub(S))


# ------------------------------------------------------------------ assembly

HOUR_A = "([HOUR_0_11] + [MINUTE] / 60) * 30"
MIN_A = "([MINUTE] + [SECOND] / 60) * 6"
_P = f"([SECOND_MILLISECOND] % {FLASH_PERIOD})"
# a quick pre-strike, a dip, then the main flash that rises fast and dies away
FLASH_A = (f"255 * clamp(0.7 * clamp(1 - abs({_P} - 0.2) * 6, 0, 1) + "
           f"clamp(1 - abs({_P} - 0.6) * 1.25, 0, 1) * clamp(({_P} - 0.45) * 7, 0, 1), 0, 1)")


def _tint_img(im, colour):
    rgb = hexrgb(colour) + (255,)
    return Image.merge("RGBA", [ch.point(lambda v, m=m: v * m // 255) for ch, m in zip(im.split(), rgb)])


def _configs():
    """The theme colours plus two translucent copies of the light colour for the battery halo."""
    xml, strings = theme_config(THEMES, label="Storm")
    for _, cols in THEMES:
        solid = " ".join(argb(x) for x in cols)
        xml = xml.replace(f'colors="{solid}"', f'colors="{solid} {argb(cols[2], 48)} {argb(cols[2], 110)}"')
    return xml, strings


def build(S):
    u = _u(S)
    segs = _tree(S)
    enamel, satin, metal, wire = _enamel(S), _satin(S), _metal(S), _wire(S, segs)
    flash, spark = _glow_layers(S, segs)
    hour, hsh = _sword(S, 108 * u, 24 * u, 11.0 * u, 5.4 * u, 34 * u, 91 * u)
    minute, msh = _sword(S, 160 * u, 27 * u, 8.8 * u, 4.6 * u, 40 * u, 147 * u)
    images = {"enamel": enamel, "satin": satin, "metal": metal, "wire": wire, "flash": flash, "spark": spark,
              "hour": hour, "minute": minute, "hour_sh": hsh, "minute_sh": msh, "amb": _night_marks(S, metal),
              "hour_aod": night_hand(hour, lo=58, hi=222, halo=210), "minute_aod": night_hand(minute, lo=58, hi=222, halo=210)}
    images["bolt_glow"], images["bolt_halo"], images["bolt_core"] = _night_bolt(S, segs)

    def turn(res, expr, dx=0, dy=0):
        return part_image(res, round(dx * u), round(dy * u), S, S, inner=f'<Transform target="angle" value="{expr}"/>')

    def tinted(res, idx, alpha=255, inner=""):
        return (f'<PartImage x="0" y="0" width="{S}" height="{S}" alpha="{alpha}" tintColor="{cfg(idx)}">'
                f'{inner}<Image resource="{res}"/></PartImage>')

    pulse = f'<Transform target="alpha" value="{xml_escape(FLASH_A)}"/>'
    active = [
        tinted("enamel", 0),
        tinted("satin", 1),
        tinted("flash", 2, 170),
        full_image("wire", S),
        tinted("flash", 2, 0, pulse),
        full_image("spark", S, inner=pulse).replace('alpha="255"', 'alpha="0"'),
        full_image("metal", S),
        _battery(S),
        turn("hour_sh", HOUR_A, 4, 6), turn("hour", HOUR_A),
        turn("minute_sh", MIN_A, 6, 9), turn("minute", MIN_A),
        _second(S, True), _second(S),
        _hub(S),
    ]
    ambient = [
        tinted("bolt_halo", 0),
        tinted("bolt_glow", 2, 235),
        full_image("bolt_core", S),
        full_image("amb", S),
        turn("hour_aod", HOUR_A),
        turn("minute_aod", MIN_A),
        _night_hub(S),
    ]
    scene = group("active", S, active, "active") + "\n    " + group("ambient", S, ambient, "ambient")
    configs, strings = _configs()

    # picker thumbnail: the same stack at 10:08:32
    t = THEMES[0][1]
    pv = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    pv.alpha_composite(_tint_img(enamel, t[0]))
    pv.alpha_composite(_tint_img(satin, t[1]))
    h2 = _tint_img(flash, t[2])
    h2.putalpha(_scale(h2.getchannel("A"), 170 / 255))
    for layer in (h2, wire, metal):
        pv.alpha_composite(layer)
    bd = ImageDraw.Draw(pv)
    rb = R_BATT * u
    rb += 2.5 * u     # PIL strokes inward from the box; centre it as the watch does
    bd.arc([S / 2 - rb, S / 2 - rb, S / 2 + rb, S / 2 + rb], -90, -90 + 266, fill=hexrgb(t[2]) + (255,), width=round(5 * u))
    for res, sh, ang, off in ((hour, hsh, 304, (4, 6)), (minute, msh, 51.2, (6, 9))):
        pv.alpha_composite(sh.rotate(-ang, resample=Image.BICUBIC), (round(off[0] * u), round(off[1] * u)))
        pv.alpha_composite(res.rotate(-ang, resample=Image.BICUBIC))
    sec, sd = canvas(S)
    c = S / 2
    for r0, r1, w in ((-14, 164, 1.8), (2, 62, 2.6), (-14, -23, 3.4), (-23, -31, 4.8), (-31, -39, 6.4), (-39, -46, 8.0)):
        sd.line([c * K, (c - r0 * u) * K, c * K, (c - r1 * u) * K], fill=(246, 226, 194, 255), width=round(w * u * K))
    sd.ellipse(_E(c, 9 * u), fill=(176, 182, 198, 255))
    sd.ellipse(_E(c, 2.6 * u), fill=(255, 240, 200, 255))
    pv.alpha_composite(down(sec, S).rotate(-192, resample=Image.BICUBIC))

    return {"images": images, "scene": scene, "preview": circle_clip(pv).resize((min(S, 320),) * 2, Image.LANCZOS),
            "configs": configs, "strings": strings}
