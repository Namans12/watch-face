"""Ridgeline: a battered expedition field watch. A worn gunmetal bezel milled into twelve blocks with
four recessed hex bolts, a glowing battery ring in its channel, a minute rehaut carrying twelve faceted
lume blocks, and a ballistic-canvas dial with a stitched centre seam. A forged-iron mountain range is
mounted across the lower dial, its base following the curve of the case. Skeletonised sword hands, a slim seconds hand with a lozenge tip, a stamped date plate.
Warm white, Rescue orange, Glacier blue or Aurora green."""
from faces.lib import *
from faces.guilloche import night_hand

NAME = "Ridgeline"
CLOCK = "ANALOG"

# ring core, ring halo wide, ring halo near, lume, seconds tip, date ink
THEMES = [
    ("Warm white", ["#fff3d6", "#20ffc56a", "#66ffcf82", "#fff4da", "#ffd58c", "#f6ead0"]),
    ("Rescue orange", ["#ffa04d", "#24ff5a00", "#70ff6a10", "#ffd9b8", "#ff8128", "#ffb27a"]),
    ("Glacier blue", ["#d4f3ff", "#222fb4ff", "#6a52c4ff", "#d9f5ff", "#8fd8ff", "#cdeeff"]),
    ("Aurora green", ["#dcffe4", "#2030e07a", "#6648e68a", "#dcffe2", "#8ff0a8", "#d2f7da"]),
]

C = 219.0            # all geometry is in 438-px design units about this centre
R_BEZEL_IN = 191.0
R_RING = 186.0       # battery arc radius
R_REHAUT = 180.5
R_DIAL = 167.0
DATE_Y = -82

LIGHT = (-0.60, -0.62, 0.50)


# ====================================================================== drawing toolkit

class Art:
    """A 3x supersampled canvas addressed in design units relative to the watch centre."""

    def __init__(self, S):
        self.S = S
        self.N = S * 3
        self.k = self.N / 438.0

    def P(self, x, y):
        return ((C + x) * self.k, (C + y) * self.k)

    def pts(self, pts):
        return [self.P(x, y) for x, y in pts]

    def w(self, v):
        return max(1, round(v * self.k))

    def mask(self):
        m = Image.new("L", (self.N, self.N), 0)
        return m, ImageDraw.Draw(m)

    def layer(self):
        im = Image.new("RGBA", (self.N, self.N), (0, 0, 0, 0))
        return im, ImageDraw.Draw(im)

    def box(self, x, y, r):
        return [*self.P(x - r, y - r), *self.P(x + r, y + r)]

    def poly_mask(self, pts):
        m, d = self.mask()
        d.polygon(self.pts(pts), fill=255)
        return m

    def disc(self, r, x=0, y=0):
        m, d = self.mask()
        d.ellipse(self.box(x, y, r), fill=255)
        return m

    def annulus(self, r0, r1):
        m = self.disc(r1)
        ImageDraw.Draw(m).ellipse(self.box(0, 0, r0), fill=0)
        return m

    def blur(self, im, r):
        return im.filter(ImageFilter.GaussianBlur(r * self.k))

    def shift(self, m, dx, dy):
        out = Image.new("L", m.size, 0)
        out.paste(m, (round(dx * self.k), round(dy * self.k)))
        return out

    def paint(self, base, mask, colour, alpha=1.0):
        """Composite a flat colour through mask * alpha."""
        a = mask if alpha == 1.0 else mask.point(lambda v: int(min(255, v * alpha)))
        lay = Image.new("RGBA", base.size, colour + (0,))
        lay.putalpha(a)
        base.alpha_composite(lay)

    def cast(self, base, mask, dx, dy, blur, alpha):
        self.paint(base, self.blur(self.shift(mask, dx, dy), blur), (0, 0, 0), alpha)

    def bevel(self, base, mask, width, soft, lit=0.7, dark=0.7, lit_col=(255, 250, 238)):
        """Light the top-left edges of a raised shape and darken its bottom-right ones."""
        hi = ImageChops.subtract(mask, self.shift(mask, width, width))
        lo = ImageChops.subtract(mask, self.shift(mask, -width, -width))
        if soft:
            hi = ImageChops.multiply(self.blur(hi, soft), mask)
            lo = ImageChops.multiply(self.blur(lo, soft), mask)
        self.paint(base, lo, (0, 0, 0), dark)
        self.paint(base, hi, lit_col, lit)

    def inset(self, base, mask, dx, dy, blur, alpha):
        """Inner shadow of a recess: the upper-left wall shades the floor."""
        sh = ImageChops.subtract(mask, self.shift(mask, dx, dy))
        self.paint(base, ImageChops.multiply(self.blur(sh, blur), mask), (0, 0, 0), alpha)


def noise(N, cell_x, cell_y, seed):
    nx, ny = max(2, int(N / cell_x) + 3), max(2, int(N / cell_y) + 3)
    small = Image.frombytes("L", (nx, ny), random.Random(seed).randbytes(nx * ny))
    return small.resize((round(nx * cell_x), round(ny * cell_y)), Image.BICUBIC).crop((0, 0, N, N))


def grain(im, tex, amount):
    """Add zero-mean texture (grey L image) to an RGBA image."""
    a = im.getchannel("A")
    t = tex.point(lambda v: int(128 + (v - 128) * amount))
    rgb = ImageChops.add(im.convert("RGB"), Image.merge("RGB", [t] * 3), 1, -128)
    rgb.putalpha(a)
    return rgb


def conic_fill(A, fn, step=0.75):
    """Full-canvas RGBA whose colour depends only on the clock angle."""
    im, d = A.layer()
    n = int(360 / step)
    for i in range(n):
        a = i * step
        col = fn(a + step / 2)
        d.pieslice([-40, -40, A.N + 40, A.N + 40], a - 90, a - 90 + step + 0.5, fill=tuple(int(v) for v in col) + (255,))
    return im


def brush_rings(A, r0, r1, seed, amount=34):
    """Circular brushing: hundreds of fine concentric streaks, as a zero-mean grey image."""
    rnd = random.Random(seed)
    m = Image.new("L", (A.N, A.N), 128)
    d = ImageDraw.Draw(m)
    r = r0
    while r < r1:
        d.ellipse(A.box(0, 0, r), outline=128 + rnd.randint(-amount, amount), width=2)
        r += 0.42
    for _ in range(900):
        r = rnd.uniform(r0, r1)
        a = rnd.uniform(0, 360)
        d.arc(A.box(0, 0, r), a, a + rnd.uniform(3, 22), fill=128 + rnd.randint(-amount * 2, amount * 2), width=rnd.choice((1, 2)))
    return m


def put(base, fill, mask):
    lay = fill.copy()
    lay.putalpha(mask)
    base.alpha_composite(lay)


GUN = [(0, "#0d0e10"), (0.3, "#24262a"), (0.55, "#474a50"), (0.78, "#7b7f86"), (1, "#c3c6ca")]


def gun_tone(a, base=0.42, amp=0.24):
    v = base + amp * math.cos(math.radians(a + 45)) ** 2 + 0.10 * math.cos(math.radians(a + 45)) + 0.05 * math.sin(math.radians(a * 5 + 40))
    return ramp(GUN, v)


# ====================================================================== bezel

def hexagon(x, y, r, rot):
    return [polar(x, y, r, rot + 60 * i) for i in range(6)]


def bolt(A, base, x, y, rot):
    hole = A.disc(11.4, x, y)
    # counterbore: lit lip below right, shade above left
    A.bevel(base, A.disc(13.0, x, y), 1.6, 0.3, lit=0.55, dark=0.0)
    lip = ImageChops.subtract(A.disc(13.2, x, y), hole)
    A.paint(base, ImageChops.multiply(lip, A.shift(lip, -1.2, -1.2)), (0, 0, 0), 0.55)
    A.paint(base, hole, (13, 14, 16))
    far = ImageChops.subtract(hole, A.shift(hole, -1.6, -1.6))
    A.paint(base, A.blur(far, 0.4), (220, 222, 226), 0.8)
    head = A.poly_mask(hexagon(x, y, 9.4, rot))
    A.cast(base, head, 1.6, 2.2, 1.0, 0.9)
    d = ImageDraw.Draw(base)
    pts = hexagon(x, y, 9.4, rot)
    top = hexagon(x, y, 7.0, rot)
    for i in range(6):
        j = (i + 1) % 6
        mx, my = (pts[i][0] + pts[j][0]) / 2 - x, (pts[i][1] + pts[j][1]) / 2 - y
        lam = -(mx + my) / (math.hypot(mx, my) * 1.414)
        col = tuple(int(v) for v in ramp(GUN, 0.56 + 0.44 * lam))
        d.polygon(A.pts([pts[i], pts[j], top[j], top[i]]), fill=col + (255,))
    face = A.poly_mask(top)
    grad = linear(64, [(0, "#8d9198"), (0.5, "#565a60"), (1, "#303338")], 135, dither=2).resize((A.w(19), A.w(19)))
    fill = Image.new("RGBA", base.size, (0, 0, 0, 0))
    fill.paste(grad, (round(A.P(x - 9.5, y - 9.5)[0]), round(A.P(x - 9.5, y - 9.5)[1])))
    put(base, fill, face)
    sock = A.poly_mask(hexagon(x, y, 4.0, rot + 8))
    A.paint(base, sock, (10, 10, 12))
    A.paint(base, ImageChops.subtract(sock, A.shift(sock, -0.9, -0.9)), (205, 208, 212), 0.8)


def bezel(A, base):
    k = A.k
    ring = A.annulus(R_BEZEL_IN, 220)
    body = conic_fill(A, lambda a: gun_tone(a))
    body = grain(body, brush_rings(A, R_BEZEL_IN, 219.5, 5), 0.75)
    put(base, body, ring)
    base.alpha_composite(grain_mottle(A, ring, 41, 0.22))

    # two chamfers: a wide outer one and a narrow inner one, lit according to where they face
    def cham(a, inner):
        lam = math.cos(math.radians(a + 45)) * (-1 if inner else 1)
        return ramp(GUN, 0.47 + 0.50 * lam + 0.04 * math.sin(math.radians(a * 7)))
    for r0, r1, inner in ((213.0, 220.0, False), (R_BEZEL_IN, 195.5, True)):
        fl = grain(conic_fill(A, lambda a, i=inner: cham(a, i)), brush_rings(A, r0 - 1, r1, 9 + inner), 0.6)
        put(base, fl, A.annulus(r0, r1))
    d = ImageDraw.Draw(base)
    for r, col in ((213.0, (12, 12, 14, 200)), (195.6, (12, 12, 14, 200))):
        d.ellipse(A.box(0, 0, r), outline=col, width=A.w(0.8))

    # worn bright edges on the chamfers
    rnd = random.Random(23)
    wear, wd = A.mask()
    for r, spread in ((213.0, 1.0), (195.6, 0.8), (219.0, 0.8), (R_BEZEL_IN + 0.4, 0.6)):
        for _ in range(65):
            a = rnd.gauss(-45, 75) if rnd.random() < 0.7 else rnd.uniform(0, 360)
            for _ in range(rnd.randint(1, 5)):
                x, y = polar(0, 0, r + rnd.uniform(-spread, spread), a + rnd.uniform(-2.2, 2.2))
                s = rnd.uniform(0.3, 1.1)
                wd.ellipse(A.box(x, y, s), fill=rnd.randint(110, 255))
    A.paint(base, ImageChops.multiply(wear, ring), (206, 206, 202), 0.62)

    # twelve milled notches between the hour blocks
    for h in range(12):
        a = h * 30
        ux, uy = polar(0, 0, 1, a)
        vx, vy = -uy, ux

        def P(r, t):
            return (ux * r + vx * t, uy * r + vy * t)
        slot = A.poly_mask([P(194.5, -3.0), P(222, -5.2), P(222, 5.2), P(194.5, 3.0)])
        slot = ImageChops.multiply(slot, A.disc(220))
        # lips round the cut
        lit = ImageChops.subtract(A.shift(slot, 1.5, 1.5), slot)
        A.paint(base, ImageChops.multiply(lit, ring), (228, 230, 232), 0.62)
        dk = ImageChops.subtract(A.shift(slot, -1.2, -1.2), slot)
        A.paint(base, ImageChops.multiply(dk, ring), (0, 0, 0), 0.6)
        A.paint(base, slot, (17, 18, 21))
        floor = A.poly_mask([P(197, -1.2), P(222, -2.6), P(222, 2.6), P(197, 1.2)])
        A.paint(base, ImageChops.multiply(floor, A.disc(218)), (52, 55, 60), 0.9)
        A.inset(base, slot, 3.0, 3.0, 1.0, 0.85)

    # scratches: a bright hair with its dark side just below
    sc, sd = A.mask()
    rnd = random.Random(61)
    for i in range(95):
        a = rnd.uniform(0, 360)
        r = rnd.uniform(197, 217)
        x, y = polar(0, 0, r, a)
        ang = math.radians(a + rnd.uniform(-35, 35))
        ln = rnd.uniform(2, 9) if i > 7 else rnd.uniform(12, 24)
        sd.line([A.P(x, y), A.P(x + math.cos(ang) * ln, y + math.sin(ang) * ln)], fill=rnd.randint(70, 210), width=rnd.choice((1, 2, 2)))
    sc = ImageChops.multiply(sc, ring)
    A.paint(base, A.shift(sc, 0.6, 0.7), (0, 0, 0), 0.7)
    A.paint(base, sc, (226, 226, 222), 0.75)
    # dings
    for _ in range(16):
        x, y = polar(0, 0, rnd.uniform(198, 214), rnd.uniform(0, 360))
        s = rnd.uniform(0.6, 1.5)
        dent = A.disc(s, x, y)
        A.paint(base, dent, (8, 8, 10), 0.7)
        A.paint(base, ImageChops.subtract(A.shift(dent, 0.7, 0.7), dent), (230, 230, 228), 0.6)

    for i, a in enumerate((45, 135, 225, 315)):
        x, y = polar(0, 0, 204.2, a)
        bolt(A, base, x, y, (11, 37, 52, 23)[i])

    # battery channel
    ch = A.annulus(R_REHAUT, R_BEZEL_IN)
    A.paint(base, ch, (7, 8, 9))
    tr = A.annulus(R_RING - 2.6, R_RING + 2.6)
    A.paint(base, tr, (38, 37, 36))
    A.inset(base, ch, 3.0, 3.0, 1.2, 0.85)
    far = ImageChops.subtract(ch, A.shift(ch, -1.4, -1.4))
    A.paint(base, A.blur(far, 0.3), (140, 142, 146), 0.38)
    d.ellipse(A.box(0, 0, R_BEZEL_IN), outline=(5, 5, 6, 255), width=A.w(1.0))


def grain_mottle(A, mask, seed, strength):
    """Blotchy tarnish as a soft dark overlay."""
    n = noise(A.N, 16 * A.k, 16 * A.k, seed)
    n2 = noise(A.N, 4 * A.k, 4 * A.k, seed + 1)
    m = ImageChops.add(n, n2, 2.0)
    m = m.point(lambda v: int(max(0, v - 118) * 3.2 * strength))
    out = Image.new("RGBA", (A.N, A.N), (6, 5, 4, 0))
    out.putalpha(ImageChops.multiply(m, mask))
    return out


# ====================================================================== rehaut and hour blocks

def rehaut(A, base):
    ring = A.annulus(R_DIAL, R_REHAUT)

    def tone(a):
        lam = -math.cos(math.radians(a + 45))  # the inward slope is lit at the lower right
        return ramp([(0, "#0e0f11"), (0.5, "#25272b"), (1, "#5a5e65")], 0.5 + 0.5 * lam)
    fl = grain(conic_fill(A, tone), brush_rings(A, R_DIAL, R_REHAUT, 31), 0.35)
    put(base, fl, ring)
    d = ImageDraw.Draw(base)
    d.ellipse(A.box(0, 0, R_REHAUT), outline=(150, 152, 156, 150), width=A.w(0.8))
    for m in range(60):
        five = m % 5 == 0
        r0, r1 = (171.0, 179.0) if five else (172.5, 178.0)
        p0, p1 = polar(0, 0, r0, m * 6), polar(0, 0, r1, m * 6)
        d.line([A.P(p0[0] + 0.8, p0[1] + 0.9), A.P(p1[0] + 0.8, p1[1] + 0.9)], fill=(0, 0, 0, 255), width=A.w(1.4))
        d.line([A.P(*p0), A.P(*p1)], fill=(196, 196, 190, 255), width=A.w(1.5 if five else 1.1))


def block_shapes(h):
    """(metal frame outline, lume inlay) of each hour block at hour h, as point lists."""
    a = h * 30
    ux, uy = polar(0, 0, 1, a)
    vx, vy = -uy, ux

    def P(r, t):
        return (ux * r + vx * t, uy * r + vy * t)

    def one(t0, half_o, half_i, r_i, r_o):
        frame = [P(r_o, t0 - half_o + 2), P(r_o, t0 + half_o - 2), P(r_o - 2, t0 + half_o),
                 P(r_i + 3, t0 + half_i), P(r_i, t0 + half_i - 2.5), P(r_i, t0 - half_i + 2.5),
                 P(r_i + 3, t0 - half_i), P(r_o - 2, t0 - half_o)]
        lume = [P(r_o - 3.2, t0 - half_o + 3.2), P(r_o - 3.2, t0 + half_o - 3.2), P(r_i + 3.4, t0 + half_i - 2.8), P(r_i + 3.4, t0 - half_i + 2.8)]
        return frame, lume
    if h == 0:
        return [one(-7.2, 6.2, 4.8, 144, 176), one(7.2, 6.2, 4.8, 144, 176)]
    if h % 3 == 0:
        return [one(0, 9.0, 6.6, 144, 176)]
    return [one(0, 7.6, 5.4, 151, 175)]


def blocks(A, base):
    """Draw the metal frames on base; return the lume as a greyscale RGBA layer to be tinted."""
    lume_all, _ = A.layer()
    frames, fd = A.mask()
    for h in range(12):
        for f, _ in block_shapes(h):
            fd.polygon(A.pts(f), fill=255)
    A.cast(base, frames, 4.0, 5.5, 2.0, 0.85)
    A.cast(base, frames, 1.2, 1.6, 0.6, 0.7)
    d = ImageDraw.Draw(base)
    for h in range(12):
        for frame, lume in block_shapes(h):
            cx = sum(p[0] for p in frame) / len(frame)
            cy = sum(p[1] for p in frame) / len(frame)
            top = [(cx + (x - cx) * 0.74 if abs(x - cx) + abs(y - cy) else x, cy + (y - cy) * 0.74) for x, y in frame]
            # sloped sides of the frame, each lit by which way it faces
            for i in range(len(frame)):
                j = (i + 1) % len(frame)
                ex, ey = frame[j][0] - frame[i][0], frame[j][1] - frame[i][1]
                ln = math.hypot(ex, ey) or 1
                nx, ny = ey / ln, -ex / ln
                if nx * ((frame[i][0] + frame[j][0]) / 2 - cx) + ny * ((frame[i][1] + frame[j][1]) / 2 - cy) < 0:
                    nx, ny = -nx, -ny
                lam = -(nx + ny) / 1.414
                col = tuple(int(v) for v in ramp([(0, "#1d1f22"), (0.45, "#63676e"), (0.75, "#b4b8be"), (1, "#f4f5f6")], 0.5 + 0.5 * lam))
                d.polygon(A.pts([frame[i], frame[j], top[j], top[i]]), fill=col + (255,))
            d.polygon(A.pts(top), fill=(120, 124, 130, 255))
            d.line(A.pts(lume + lume[:1]), fill=(18, 19, 22, 255), width=A.w(1.9), joint="curve")
            d.polygon(A.pts(lume), fill=(30, 30, 30, 255))
            # lume: faceted along its spine, the left flank brighter
            mo = ((lume[0][0] + lume[1][0]) / 2, (lume[0][1] + lume[1][1]) / 2)
            mi = ((lume[2][0] + lume[3][0]) / 2, (lume[2][1] + lume[3][1]) / 2)
            ld = ImageDraw.Draw(lume_all)
            f0 = [lume[0], mo, mi, lume[3]]
            f1 = [mo, lume[1], lume[2], mi]
            left_lit = (lume[0][0] + lume[0][1]) < (lume[1][0] + lume[1][1])
            for poly, v in ((f0, 255 if left_lit else 204), (f1, 204 if left_lit else 255)):
                ld.polygon(A.pts(poly), fill=(v, v, v, 255))
    lume_all = grain(lume_all, noise(A.N, 1.4 * A.k, 1.4 * A.k, 77), 0.12)
    return lume_all


# ====================================================================== canvas dial

def weave_tile(n):
    """A 2 x 2 basket-weave repeat, n px square: rounded threads crossing over and under."""
    im = Image.new("L", (n, n))
    px = im.load()
    h = n / 2
    for y in range(n):
        for x in range(n):
            horiz = (int(x // h) + int(y // h)) % 2 == 0
            u, v = (x % h) / h, (y % h) / h  # u along x
            along, across = (u, v) if horiz else (v, u)
            cross = math.sin(math.pi * ((across * 2) % 1))  # two threads per cell
            lift = math.sin(math.pi * along) ** 0.5
            lit = math.cos(math.pi * ((across * 2) % 1))  # one flank catches the light
            val = 62 + 54 * cross ** 0.6 * (0.45 + 0.55 * lift) + 22 * lit * cross
            px[x, y] = int(max(0, min(255, val)))
    return im


def canvas_dial(A, base):
    dial = A.disc(R_DIAL)
    n = A.w(7.4)
    tile = weave_tile(n)
    weave = Image.new("L", (A.N, A.N))
    for y in range(0, A.N, n):
        for x in range(0, A.N, n):
            weave.paste(tile, (x, y))
    # slubs: threads vary along their length
    for tex, amt in ((noise(A.N, 26 * A.k, 2.0 * A.k, 3), 0.22), (noise(A.N, 2.0 * A.k, 26 * A.k, 4), 0.22),
                     (noise(A.N, 1.2 * A.k, 1.2 * A.k, 8), 0.20), (noise(A.N, 40 * A.k, 40 * A.k, 9), 0.18)):
        weave = ImageChops.add(weave, tex.point(lambda v, a=amt: int(128 + (v - 128) * a)), 1, -128)
    cloth = Image.merge("RGB", [weave.point(lambda v, g=g, o=o: int(max(0, o + (v - 80) * g))) for g, o in ((0.45, 34), (0.46, 36), (0.47, 39))]).convert("RGBA")
    put(base, cloth, dial)

    # soft light from the upper left and falloff into the rim
    lt, ld = A.mask()
    ld.ellipse(A.box(-80, -95, 120), fill=255)
    A.paint(base, ImageChops.multiply(A.blur(lt, 55), dial), (205, 208, 215), 0.085)
    dk, dd = A.mask()
    dd.ellipse(A.box(95, 110, 110), fill=255)
    A.paint(base, ImageChops.multiply(A.blur(dk, 50), dial), (0, 0, 0), 0.30)

    seam(A, base, dial)

    # frayed scuffs
    rnd = random.Random(5)
    fz, fd = A.mask()
    for cx, cy, ang, ln, count in ((-92, -46, -28, 34, 80), (78, -70, 40, 22, 45), (108, 14, 75, 18, 30), (-60, 118, 8, 30, 40), (48, 120, -20, 16, 22)):
        a = math.radians(ang)
        for _ in range(count):
            t = rnd.gauss(0, 0.33)
            x = cx + math.cos(a) * ln * t + rnd.gauss(0, 2.4)
            y = cy + math.sin(a) * ln * t + rnd.gauss(0, 2.4)
            b = math.radians(ang + rnd.choice((0, 90)) + rnd.gauss(0, 24))
            s = rnd.uniform(1.0, 4.6)
            mx, my = x + math.cos(b) * s / 2 + rnd.gauss(0, 0.8), y + math.sin(b) * s / 2 + rnd.gauss(0, 0.8)
            fd.line([A.P(x, y), A.P(mx, my), A.P(x + math.cos(b) * s, y + math.sin(b) * s)], fill=rnd.randint(60, 200), width=rnd.choice((1, 2)), joint="curve")
    fz = ImageChops.multiply(fz, dial)
    A.paint(base, A.shift(fz, 0.7, 0.8), (0, 0, 0), 0.6)
    A.paint(base, fz, (182, 178, 168), 0.85)

    for x, y in ((-112, -62), (112, -62)):
        rivet(A, base, x, y, 5.0)

    # the rehaut's step casts onto the cloth
    A.inset(base, dial, 7.0, 8.0, 3.5, 0.82)
    rim = A.annulus(R_DIAL - 1.0, R_DIAL)
    A.paint(base, rim, (0, 0, 0), 0.75)


def seam(A, base, dial):
    x0 = 0.0
    fold, fd = A.mask()
    fd.rectangle([*A.P(x0 - 10, -175), *A.P(x0 + 10, 175)], fill=255)
    fold = ImageChops.multiply(fold, dial)
    A.cast(base, fold, 2.6, 0, 2.0, 0.65)
    A.paint(base, fold, (70, 72, 78), 0.13)
    A.bevel(base, fold, 2.4, 1.0, lit=0.24, dark=0.55)
    d = ImageDraw.Draw(base)
    rnd = random.Random(13)
    for x in (-5.4, 5.4):
        d.line([A.P(x, -170), A.P(x, 170)], fill=(8, 8, 9, 170), width=A.w(2.2))
        y = -166.0
        while y < 166:
            if math.hypot(x, y) < R_DIAL - 3:
                jx = rnd.uniform(-0.3, 0.3)
                p0, p1 = (x - 0.8 + jx, y), (x + 0.8 + jx, y + 7.0)
                for dx, dy, col, w in ((0.9, 1.2, (0, 0, 0, 200), 1.8), (0, 0, (112, 109, 98, 255), 1.6), (-0.3, -0.3, (164, 160, 146, 255), 0.6)):
                    d.line([A.P(p0[0] + dx, p0[1] + dy), A.P(p1[0] + dx, p1[1] + dy)], fill=col, width=A.w(w))
                for px, py in (p0, p1):  # needle holes
                    d.ellipse(A.box(px, py, 0.9), fill=(6, 6, 7, 235))
            y += 10.4


def rivet(A, base, x, y, r):
    m = A.disc(r, x, y)
    A.cast(base, A.disc(r + 1, x, y), 1.8, 2.4, 1.2, 0.9)
    d = ImageDraw.Draw(base)
    for i in range(12):
        t = i / 11
        rr = r * (1 - 0.82 * t)
        col = tuple(int(v) for v in ramp(GUN, 0.22 + 0.74 * t))
        d.ellipse(A.box(x - 0.30 * r * t, y - 0.34 * r * t, rr), fill=col + (255,))
    A.bevel(base, m, 0.9, 0.2, lit=0.45, dark=0.75)


# ====================================================================== the mountain badge

R_RELIEF = 165.5  # the range is cut to the dial: its base follows the lower curve
DEEP = 185.0      # creases run down past the rim and are trimmed by it

# Each range: its skyline, then its creases left to right as (skyline index, way down).
# Creases alternate end, spine, gully, spine ... so faces run lit (left of a summit), shaded, lit, shaded.
BACK = {
    "sky": [(-180, 46), (-140, 24), (-112, 3), (-84, 25), (-60, 22), (-36, 40), (0, 32), (48, 18), (72, 12), (110, -12), (123, -1), (137, 1), (180, 40)],
    "creases": [(0, [(-180, DEEP)]), (2, [(-104, 30), (-118, 60), (-108, DEEP)]), (5, [(-24, 66), (-30, DEEP)]),
                (9, [(102, 16), (114, 48), (104, DEEP)]), (12, [(180, DEEP)])],
    # buttresses: (apex, left foot, ridge foot, right foot)
    "spurs": [((-140, 26), (-166, 88), (-142, 92), (-128, 84)), ((141, 14), (130, 66), (152, 76), (168, 64))],
}
MAIN = {
    "sky": [(-180, 68), (-128, 41), (-112, 38), (-80, 9), (-50, 39), (-34, 37), (-6, 10), (14, 19), (64, -20), (80, -5), (93, -4),
            (132, 15), (148, 11), (180, 44)],
    "creases": [(0, [(-180, DEEP)]), (3, [(-72, 40), (-86, 74), (-74, DEEP)]), (4, [(-40, 62), (-46, 104), (-36, DEEP)]),
                (8, [(54, 10), (71, 36), (52, 72), (62, DEEP)]), (11, [(117, 42), (125, DEEP)]), (12, [(141, 40), (156, 74), (148, DEEP)]),
                (13, [(180, DEEP)])],
    "spurs": [((-112, 40), (-146, 112), (-118, 120), (-102, 110)), ((-6, 12), (-32, 98), (-6, 108), (10, 94)),
              ((38, 6), (16, 84), (38, 96), (50, 74)), ((85, -1), (80, 62), (98, 74), (114, 58))],
}
FRONT = {
    "sky": [(-180, 108), (-134, 74), (-112, 92), (-66, 52), (-48, 70), (-36, 69), (4, 112), (34, 104), (56, 90), (74, 95), (116, 66), (180, 112)],
    "creases": [(0, [(-180, DEEP)]), (1, [(-126, 104), (-138, 126), (-124, DEEP)]), (2, [(-108, 120), (-112, DEEP)]),
                (3, [(-58, 88), (-78, 126), (-56, DEEP)]), (6, [(-4, 136), (4, DEEP)]), (8, [(60, 114), (46, 140), (58, DEEP)]),
                (9, [(80, 122), (74, DEEP)]), (10, [(112, 96), (128, 126), (112, DEEP)]), (11, [(180, DEEP)])],
    "spurs": [((-37, 71), (-46, 146), (-24, 156), (-10, 134)), ((56, 92), (34, 148), (54, 162), (68, 142)), ((-66, 55), (-100, 132), (-82, 142), (-70, 120))],
}


def brushing(A, angle, seed):
    """Light brushing: long fine streaks, turned to run down a face."""
    n = int(A.N * 1.5)
    tex = noise(n, 26 * A.k, 0.8 * A.k, seed).rotate(angle, resample=Image.BICUBIC)
    off = (n - A.N) // 2
    return tex.crop((off, off, off + A.N, off + A.N))


def gradient(A, y0, y1, c0, c1):
    """Full-canvas RGBA running from colour c0 at height y0 to c1 at y1."""
    col = Image.new("RGB", (1, 438))
    for q in range(438):
        t = max(0.0, min(1.0, (q - C - y0) / (y1 - y0)))
        col.putpixel((0, q), mix(c0, c1, t))
    return col.resize((A.N, A.N), Image.BILINEAR).convert("RGBA")


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def relief(A, base, spec, seed, tones, snow=None, halo=0.7):
    """One continuous ridge cut from forged steel: big planar faces, a thick bevelled edge and a shadow on the cloth."""
    sky, creases = spec["sky"], spec["creases"]
    clip = A.disc(R_RELIEF)
    sil = ImageChops.multiply(A.poly_mask(sky + [(180, DEEP), (-180, DEEP)]), clip)
    # contact shade all round, then the cast shadow from the upper left: both fall on the cloth above the ridge
    A.paint(base, ImageChops.multiply(A.blur(sil, 6.0), A.disc(R_DIAL)), (0, 0, 0), halo)
    A.cast(base, sil, 8.0, 7.0, 3.5, 0.75)
    A.cast(base, sil, 2.5, 3.0, 0.8, 0.85)

    top = min(y for _, y in sky)
    lit = gradient(A, top, top + 150, tones[0], tones[1])
    dark = gradient(A, top, top + 150, tones[2], tones[3])
    brush = (brushing(A, 55, seed), brushing(A, -55, seed + 1))  # down the lit faces, down the shaded ones

    faces = []  # (mask, shaded?)
    for n, ((ia, da), (ib, db)) in enumerate(zip(creases, creases[1:])):
        poly = sky[ia:ib + 1] + db + da[::-1]
        faces.append((ImageChops.multiply(A.poly_mask(poly), sil), n % 2))
    body, _ = A.layer()
    litmask, _ = A.mask()
    darkmask, _ = A.mask()
    for m, shaded in faces:
        put(body, dark if shaded else lit, m)
        if shaded:
            darkmask = ImageChops.lighter(darkmask, m)
        else:
            litmask = ImageChops.lighter(litmask, m)
    # buttresses: two more planes each, one catching the light and one turned away
    for apex, lf, mf, rf in spec["spurs"]:
        a = ImageChops.multiply(A.poly_mask([apex, lf, mf]), sil)
        b = ImageChops.multiply(A.poly_mask([apex, mf, rf]), sil)
        A.paint(body, a, (196, 208, 224), 0.20)
        A.paint(body, b, (3, 5, 10), 0.46)
        d = ImageDraw.Draw(body)
        d.line([A.P(*apex), A.P(*mf)], fill=mix(tones[0], (255, 255, 255), 0.22) + (210,), width=A.w(0.9))
    body = grain(body, ImageChops.composite(brush[1], brush[0], darkmask), 0.12)
    body = grain(body, noise(A.N, 30 * A.k, 30 * A.k, seed + 5), 0.10)
    put(base, body, sil)

    if snow:
        cap = ImageChops.multiply(A.poly_mask(snow), sil)
        A.paint(base, ImageChops.multiply(A.shift(cap, 1.2, 2.2), sil), (8, 12, 22), 0.6)
        ice_l = grain(gradient(A, top, top + 50, (250, 253, 255), (206, 223, 244)), brush[0], 0.07)
        ice_d = grain(gradient(A, top, top + 50, (140, 168, 210), (96, 120, 162)), brush[1], 0.07)
        put(base, ice_l, ImageChops.multiply(cap, litmask))
        put(base, ice_d, ImageChops.multiply(cap, darkmask))

    # arrises: spines catch a bright hair, gullies sink into a dark one
    hi, hd = A.mask()
    lo, ld = A.mask()
    for n, (i, down_) in enumerate(creases[1:-1]):
        line = [sky[i]] + down_
        if n % 2 == 0:
            hd.line(A.pts(line), fill=255, width=A.w(1.2), joint="curve")
            ld.line(A.pts([(x + 1.5, y) for x, y in line]), fill=255, width=A.w(1.8), joint="curve")
        else:
            ld.line(A.pts(line), fill=255, width=A.w(1.6), joint="curve")
    A.paint(base, ImageChops.multiply(lo, sil), (3, 4, 7), 0.6)
    A.paint(base, ImageChops.multiply(hi, sil), (220, 230, 242), 0.55)

    # thick forged edge along the skyline
    A.bevel(base, sil, 4.5, 0.8, lit=0.42, dark=0.72, lit_col=(214, 224, 236))
    A.bevel(base, sil, 1.4, 0.0, lit=0.75, dark=0.7, lit_col=(236, 242, 248))
    return sil


BACK_TONES = ((76, 85, 100), (50, 57, 69), (34, 39, 50), (20, 23, 31))
MAIN_TONES = ((136, 145, 158), (78, 85, 97), (52, 59, 72), (27, 31, 40))
FRONT_TONES = ((124, 128, 134), (68, 72, 82), (44, 49, 61), (21, 25, 33))
SNOW = [(6, -46), (124, -46), (124, 22), (103, 5), (94, 29), (82, 9), (74, 38), (63, 17), (51, 37), (43, 18), (30, 35), (20, 20), (10, 25)]


def badge(S):
    A = Art(S)
    im, _ = A.layer()
    relief(A, im, BACK, 1103, BACK_TONES, halo=0.6)
    relief(A, im, MAIN, 2207, MAIN_TONES, snow=SNOW)
    # valley haze: a pale band behind the front hills, so the two ranges part in depth
    haze, hd = A.mask()
    hd.line(A.pts([(x, y - 3) for x, y in FRONT["sky"]]), fill=255, width=A.w(20), joint="curve")
    A.paint(im, ImageChops.multiply(A.blur(haze, 8), im.getchannel("A")), (150, 170, 196), 0.34)
    relief(A, im, FRONT, 3301, FRONT_TONES, halo=0.55)
    for x in (-44, 44):
        rivet(A, im, x, 150, 4.2)
    # the rehaut's step shades the top-left edge of the plate too
    A.inset(im, A.disc(R_DIAL), 7.0, 8.0, 3.0, 0.75)
    im.putalpha(ImageChops.multiply(im.getchannel("A"), A.disc(R_DIAL)))
    return down(im, S)


# ====================================================================== date plate

def plate(S):
    A = Art(S)
    im, d = A.layer()
    y = DATE_Y

    def rr(w, h, rad, grow=0.0):
        m, md = A.mask()
        md.rounded_rectangle([*A.P(-w / 2 - grow, y - h / 2 - grow), *A.P(w / 2 + grow, y + h / 2 + grow)], radius=A.w(rad), fill=255)
        return m
    outer = rr(122, 39, 6)
    A.cast(im, outer, 3.5, 5.0, 2.2, 0.85)
    A.cast(im, outer, 1.0, 1.4, 0.6, 0.8)
    face, _ = A.layer()
    # stretch the gradient over the plate only
    grad = linear(96, [(0, "#90949b"), (0.5, "#555960"), (1, "#303338")], 165, dither=2).resize((A.w(126), A.w(42))).convert("RGBA")
    face.paste(grad, (round(A.P(-63, y - 21)[0]), round(A.P(-63, y - 21)[1])))
    face = grain(face, noise(A.N, 18 * A.k, 0.8 * A.k, 401), 0.28)
    put(im, face, outer)
    A.bevel(im, outer, 1.6, 0.3, lit=0.75, dark=0.8)
    win = rr(86, 29, 4)
    A.paint(im, rr(86, 29, 5, 1.2), (10, 11, 12))
    A.paint(im, ImageChops.subtract(A.shift(rr(86, 29, 5, 1.2), 1.0, 1.0), rr(86, 29, 5, 1.2)), (232, 234, 236), 0.7)
    A.paint(im, win, (17, 18, 20))
    A.inset(im, win, 2.6, 3.0, 1.0, 0.9)
    for x in (-52, 52):
        rivet(A, im, x, y, 4.2)
    return down(im, S)


# ====================================================================== hands

def hand_outline(L, half, tail):
    """Sword profile (right flank), tip to tail, as (r, half_width)."""
    return [(L, 0.0), (L - 20, half * 0.86), (L - 30, half), (30, half * 0.62), (16, half * 0.78), (0, half * 0.78),
            (-tail * 0.45, half * 0.44), (-tail * 0.62, half * 0.78), (-tail, half * 0.62), (-tail - 2, 0.0)]


def sword(S, L, half, tail, lume_from):
    A = Art(S)
    prof = hand_outline(L, half, tail)
    right = [(w, -r) for r, w in prof]
    full = right + [(-x, y) for x, y in right[::-1]]
    sil = A.poly_mask(full)
    # skeleton window between hub and lume
    hole_poly = [(0, -21), (half * 0.28, -27), (half * 0.36, -(lume_from - 9)), (0, -(lume_from - 4)), (-half * 0.36, -(lume_from - 9)), (-half * 0.28, -27)]
    hole = A.poly_mask(hole_poly)
    m = ImageChops.subtract(sil, hole)
    im, d = A.layer()
    # two flanks, each with an outer chamfer
    d.polygon(A.pts(full), fill=(150, 156, 166, 255))
    for side, outer, inner in ((-1, (242, 245, 248), (184, 190, 199)), (1, (84, 90, 100), (130, 137, 148))):
        flank = [(side * w, -r) for r, w in prof]
        d.polygon(A.pts(flank), fill=inner + (255,))
        inside = [(side * w * 0.56, -r) for r, w in prof]
        d.polygon(A.pts(flank + inside[::-1]), fill=outer + (255,))
    im = grain(im, noise(A.N, 0.7 * A.k, 16 * A.k, int(L)), 0.22)
    d = ImageDraw.Draw(im)
    d.line([A.P(0, -L + 4), A.P(0, -(L - 16))], fill=(235, 238, 242, 255), width=A.w(1.0))
    out, _ = A.layer()
    put(out, im, m)
    d = ImageDraw.Draw(out)
    # walls of the window
    A.paint(out, ImageChops.subtract(hole.filter(ImageFilter.MaxFilter(2 * A.w(1.2) + 1)), hole), (40, 44, 52), 0.75)
    lume = [(0, -(L - 9)), (half * 0.58, -(L - 23)), (half * 0.60, -lume_from), (-half * 0.60, -lume_from), (-half * 0.58, -(L - 23))]
    d.line(A.pts(lume + lume[:1]), fill=(34, 37, 44, 255), width=A.w(2.0), joint="curve")
    d.polygon(A.pts(lume), fill=(255, 255, 252, 255))
    d.polygon(A.pts([lume[0], lume[1], lume[2], (0, -lume_from)]), fill=(218, 224, 228, 255))
    # crisp dark outline so the steel separates from steel-coloured art
    edge = ImageChops.subtract(m.filter(ImageFilter.MaxFilter(2 * A.w(1.5) + 1)), m)
    A.paint(out, edge, (6, 7, 9), 0.96)
    body = down(out, S)
    a = body.getchannel("A").filter(ImageFilter.MaxFilter(5)).point(lambda v: v * 205 // 255)
    sh = Image.new("RGBA", body.size, (0, 0, 0, 0))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(3.2 * S / 438)))
    return body, sh


def seconds(S):
    """(steel shaft, lume lozenge, shadow). The lozenge is separate so the theme can tint it."""
    A = Art(S)
    im, d = A.layer()
    d.polygon(A.pts([(-1.2, -164), (1.2, -164), (1.9, 0), (-1.9, 0)]), fill=(226, 230, 236, 255))
    d.polygon(A.pts([(0, -164), (1.2, -164), (1.9, 0), (0, 0)]), fill=(150, 157, 168, 255))
    d.polygon(A.pts([(-1.9, 0), (1.9, 0), (2.4, 26), (-2.4, 26)]), fill=(170, 176, 186, 255))
    d.polygon(A.pts([(0, 22), (5.5, 34), (0, 46), (-5.5, 34)]), fill=(150, 156, 166, 255))
    d.polygon(A.pts([(0, 22), (-5.5, 34), (0, 46)]), fill=(222, 226, 232, 255))
    loz = [(0, -154), (7.0, -136), (0, -118), (-7.0, -136)]
    d.polygon(A.pts(loz), fill=(70, 75, 84, 255))
    d.line(A.pts(loz + loz[:1]), fill=(232, 235, 240, 255), width=A.w(1.6), joint="curve")
    lu, ld = A.layer()
    ld.polygon(A.pts([(0, -149.5), (4.4, -136), (0, -122.5), (-4.4, -136)]), fill=(255, 255, 255, 255))
    ld.polygon(A.pts([(0, -149.5), (4.4, -136), (0, -122.5)]), fill=(214, 214, 214, 255))
    body = down(im, S)
    sh = Image.new("RGBA", body.size, (0, 0, 0, 0))
    sh.putalpha(body.getchannel("A").point(lambda v: v * 130 // 255).filter(ImageFilter.GaussianBlur(1.6 * S / 438)))
    return body, down(lu, S), sh


def cap(S):
    A = Art(S)
    im, d = A.layer()
    A.cast(im, A.disc(12.5), 2.5, 3.5, 2.0, 0.85)
    for i in range(16):
        t = i / 15
        col = tuple(int(v) for v in ramp([(0, "#2a2d33"), (0.45, "#777e89"), (1, "#eef1f5")], t))
        d.ellipse(A.box(-3.0 * t, -3.4 * t, 12.5 * (1 - 0.8 * t)), fill=col + (255,))
    d.ellipse(A.box(0, 0, 12.5), outline=(14, 15, 17, 255), width=A.w(1.1))
    hexm = A.poly_mask(hexagon(0, 0, 4.4, 15))
    A.paint(im, hexm, (30, 32, 37))
    A.paint(im, ImageChops.subtract(hexm, A.shift(hexm, -1.0, -1.0)), (225, 228, 232), 0.85)
    return down(im, S)


# ====================================================================== always-on

def crest_fade(S, sky, depth, floor=150.0):
    """Grey mask: full just under a skyline, falling to black `depth` below it and towards height `floor`."""
    u = S / 438
    m = Image.new("L", (S, S), 0)
    px = m.load()
    for i in range(S):
        x = (i + 0.5) / u - C
        for (x0, y0), (x1, y1) in zip(sky, sky[1:]):
            if x0 <= x <= x1:
                break
        else:
            continue
        top = y0 + (y1 - y0) * (x - x0) / max(1e-6, x1 - x0)
        side = max(0.0, min(1.0, (160 - abs(x)) / 45))
        for j in range(S):
            y = (j + 0.5) / u - C
            v = max(0.0, 1 - max(0.0, y - top) / depth) * max(0.0, min(1.0, (floor - y) / 50))
            px[i, j] = round(255 * v ** 1.2 * side)
    return m


def night_range(S):
    """The same forged range with the lights down: shaded faces under each crest, sinking into black."""
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    for spec, seed, tones, snow, level, depth in ((BACK, 1103, BACK_TONES, None, 0.44, 20),
                                                   (MAIN, 2207, MAIN_TONES, SNOW, 0.80, 42),
                                                   (FRONT, 3301, FRONT_TONES, None, 0.36, 34)):
        A = Art(S)
        im, _ = A.layer()
        relief(A, im, spec, seed, tones, snow=snow, halo=0.6)
        im = lights_down(down(im, S), level=level, black=0.17, sat=0.7)
        fade = crest_fade(S, spec["sky"], depth)
        if snow:  # the snow cap stays whole: it is what says "summit"
            u = S / 438
            cap_m = Image.new("L", (S, S), 0)
            ImageDraw.Draw(cap_m).polygon([((C + x) * u, (C + y) * u) for x, y in snow], fill=190)
            fade = ImageChops.lighter(fade, cap_m.filter(ImageFilter.GaussianBlur(3 * u)))
        rgb = ImageChops.multiply(im.convert("RGB"), Image.merge("RGB", [fade] * 3)).convert("RGBA")
        rgb.putalpha(im.getchannel("A"))
        out.alpha_composite(rgb)
    return out


def night_bezel(S):
    """A hint of the gunmetal bezel where the light falls, at the upper left only."""
    A = Art(S)
    im, _ = A.layer()
    bezel(A, im)
    im = lights_down(down(im, S), level=0.46, black=0.48)
    fade = conic_fill(Art(S), lambda a: (255 * max(0.0, math.cos(math.radians(a + 45))) ** 8,) * 3).convert("L").resize((S, S), Image.LANCZOS)
    rgb = ImageChops.multiply(im.convert("RGB"), Image.merge("RGB", [fade] * 3)).convert("RGBA")
    rgb.putalpha(im.getchannel("A"))
    return rgb


def ambient(S, marks, lume, date_plate):
    """(background, lume of the batons, to be tinted). Everything is the lit artwork, turned down."""
    im = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    im.alpha_composite(night_bezel(S))
    im.alpha_composite(night_range(S))
    im.alpha_composite(lights_down(marks, level=0.52, black=0.24))
    im.alpha_composite(lights_down(date_plate, level=0.36, black=0.22))
    px = im.convert("RGB").point(lambda v: 0 if v < 8 else v)
    dim = lume.copy()
    dim.paste(lume.convert("RGB").point(lambda v: v * 158 // 255), (0, 0))
    dim.putalpha(lume.getchannel("A"))
    return px, dim


# ====================================================================== scene

def themes():
    """Like lib.theme_config, but keeps '#aarrggbb' entries (the ring halo needs alpha)."""
    strings = {"themeColor_label": "Glow"}
    opts = []
    for i, (nm, cols) in enumerate(THEMES):
        strings[f"themeColor_{i}"] = nm
        full = " ".join(c if len(c) == 9 else argb(c) for c in cols)
        opts.append(f'<ColorOption id="{i}" displayName="themeColor_{i}" colors="{full}"/>')
    xml = ('<ColorConfiguration id="themeColor" defaultValue="0" displayName="themeColor_label" screenReaderText="themeColor_label">'
           + "".join(opts) + "</ColorConfiguration>")
    return xml, strings


def tinted(xml, idx):
    return xml.replace("<PartImage ", f'<PartImage tintColor="{cfg(idx)}" ', 1)


def battery(S):
    c = round(S / 2)
    r = round(R_RING * S / 438)
    u = S / 438
    out = []
    for idx, th in ((1, 15.0), (2, 9.0), (0, 4.4)):
        out.append(f'<PartDraw x="0" y="0" width="{S}" height="{S}">'
                   f'<Arc centerX="{c}" centerY="{c}" width="{2 * r}" height="{2 * r}" startAngle="0" endAngle="0">'
                   f'<Transform target="endAngle" value="{xml_escape("clamp([BATTERY_PERCENT], 0, 100) * 3.6")}"/>'
                   f'<Stroke color="{cfg(idx)}" thickness="{th * u:g}" cap="ROUND"/></Arc></PartDraw>')
    return "".join(out)


def build(S):
    u = S / 438
    A = Art(S)
    base, _ = A.layer()
    ImageDraw.Draw(base).ellipse(A.box(0, 0, 219.6), fill=(10, 11, 12, 255))
    canvas_dial(A, base)
    rehaut(A, base)
    bezel(A, base)
    marks, _ = A.layer()
    lume = blocks(A, marks)

    hour, hour_sh = sword(S, 108, 13.0, 30, 50)
    minute, minute_sh = sword(S, 160, 10.4, 34, 76)
    sec, sec_lume, sec_sh = seconds(S)
    imgs = {"bg": down(base, S).convert("RGB"), "marks": down(marks, S), "lume": down(lume, S), "badge": badge(S),
            "plate": plate(S), "hour": hour, "hour_sh": hour_sh, "minute": minute, "minute_sh": minute_sh,
            "sec": sec, "sec_lume": sec_lume, "sec_sh": sec_sh, "cap": cap(S),
            "hour_aod": night_hand(hour), "minute_aod": night_hand(minute)}
    imgs["aod"], imgs["lume_aod"] = ambient(S, imgs["marks"], imgs["lume"], imgs["plate"])
    imgs["cap_aod"] = night_hand(imgs["cap"], halo=0)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"

    def shade(res, expr, dx, dy):
        return part_image(res, round(dx * u), round(dy * u), S, S, inner=f'<Transform target="angle" value="{xml_escape(expr)}"/>')

    def glide(res, dx=0, dy=0):
        return part_image(res, round(dx * u), round(dy * u), S, S, inner=SECOND_GLIDE)

    date_h = 32
    date = text(round(S / 2 - 43 * u), round(S / 2 + DATE_Y * u - date_h * u / 2), round(86 * u), round(date_h * u),
                "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=round(20 * u), color="#f6ead0", weight="BOLD")
    live_date = date.replace('color="#fff6ead0"', f'color="{cfg(5)}"')
    dim_date = live_date.replace('alpha="255"', 'alpha="165"', 1)

    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S),
            battery(S),
            full_image("badge", S),
            full_image("marks", S),
            tinted(full_image("lume", S), 3),
            full_image("plate", S),
            live_date,
            shade("hour_sh", hour_expr, 5, 8),
            rotating("hour", S, hour_expr),
            shade("minute_sh", min_expr, 7, 11),
            rotating("minute", S, min_expr),
            glide("sec_sh", 8, 12),
            glide("sec"),
            tinted(glide("sec_lume"), 4),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [full_image("aod", S), tinted(full_image("lume_aod", S), 3), dim_date,
                              hands(S, "hour_aod", "minute_aod"), full_image("cap_aod", S)], "ambient"),
    ])
    configs, strings = themes()
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("ridgeline", S, "10:08:32", spec=spec).convert("RGB")
    return spec
