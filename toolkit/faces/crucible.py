"""Crucible: the sealed hatch of a deep-space drive. Five bevelled enamel plates, strapped and
bolted over dark machinery with thin light slits between them, around a heavy bolted porthole
with a ball of plasma turning behind thick glass. Twelve faceted lume markers, skeletonised
sword hands and a glowing seconds needle. The ring in the outer channel is the battery.

Live: hands, gliding seconds, three plasma layers turning against each other under a fixed
glass reflection, a six-second breathing glow in the slits and a little tilt parallax in the
porthole."""
import math
import random

from faces.lib import *
from faces.guilloche import night_hand

NAME = "Crucible"
CLOCK = "ANALOG"

# enamel plates, plasma, deep plasma, accent (rim, battery, seconds, slits), filaments
THEMES = [
    ("Teal ember", ["#164c55", "#ff7a12", "#6b1fd0", "#ff9a2c", "#ffd79a"]),
    ("Graphite verdant", ["#363a41", "#27d96c", "#07586e", "#4af08a", "#dcffb4"]),
    ("Bone violet", ["#ece4d0", "#9a4cff", "#2c1cb4", "#a970ff", "#ecd4ff"]),
    ("Cobalt rose", ["#213472", "#ff3f86", "#3a22c4", "#ff6aa4", "#ffd0e0"]),
]

K = 3
# radii in px at S = 438
R_RIM = 219
R_CH1, R_CH0 = 205.0, 193.0          # battery channel
R_PL1, R_PL0 = 190.0, 108.0          # plate band
R_COL1, R_COL0 = 111.0, 85.0         # porthole collar
R_GLASS = 85.5
R_BALL = 72.0
JOG = 8.0                            # degrees the seam steps sideways, mid-plate
GAP = 9.0                            # seam width, px
SEAMS = [36 + 72 * i for i in range(5)]


class Art:
    """Supersampled layers addressed in 438-px units."""

    def __init__(self, S):
        self.S = S
        self.u = S / 438.0
        self.s = self.u * K
        self.N = S * K
        self.c = 219.0

    def layer(self):
        return Image.new("RGBA", (self.N, self.N), (0, 0, 0, 0))

    def mask(self):
        return Image.new("L", (self.N, self.N), 0)

    def pt(self, r, a):
        x, y = polar(self.c, self.c, r, a)
        return x * self.s, y * self.s

    def disc(self, r, cx=None, cy=None, m=None, fill=255):
        m = m or self.mask()
        cx = self.c if cx is None else cx
        cy = self.c if cy is None else cy
        ImageDraw.Draw(m).ellipse([(cx - r) * self.s, (cy - r) * self.s, (cx + r) * self.s, (cy + r) * self.s], fill=fill)
        return m

    def ring(self, r0, r1):
        m = self.disc(r1)
        return self.disc(r0, m=m, fill=0)

    def poly(self, pts, m=None):
        m = m or self.mask()
        ImageDraw.Draw(m).polygon([(x * self.s, y * self.s) for x, y in pts], fill=255)
        return m

    def down(self, im):
        return im.resize((self.S, self.S), Image.LANCZOS)


def _paint(dst, mask, rgb, alpha=255, off=(0, 0)):
    """Composite colour (or an RGB image) through a mask onto dst, at an offset, on the mask's box only."""
    bb = mask.getbbox()
    if not bb:
        return
    m = mask.crop(bb)
    if alpha < 255:
        m = m.point(lambda v: v * alpha // 255)
    if isinstance(rgb, Image.Image):
        t = rgb.crop(bb).convert("RGBA")
    else:
        t = Image.new("RGBA", m.size, tuple(rgb) + (255,))
    t.putalpha(m)
    x, y = bb[0] + off[0], bb[1] + off[1]
    cut = (max(0, -x), max(0, -y))
    dst.alpha_composite(t, (max(0, x), max(0, y)), cut)


def _soft(dst, mask, rgb, alpha, blur, off=(0, 0), clip=None):
    """A blurred (shadow or glow) copy of mask."""
    bb = mask.getbbox()
    if not bb:
        return
    p = int(blur * 3) + 2
    W, H = bb[2] - bb[0] + 2 * p, bb[3] - bb[1] + 2 * p
    m = Image.new("L", (W, H), 0)
    m.paste(mask.crop(bb), (p, p))
    # blur at quarter size: much faster and just as soft
    q = 4 if blur >= 6 else 1
    if q > 1:
        m = m.resize((max(1, W // q), max(1, H // q)), Image.BILINEAR)
    m = m.filter(ImageFilter.GaussianBlur(blur / q))
    if q > 1:
        m = m.resize((W, H), Image.BILINEAR)
    x, y = bb[0] - p + off[0], bb[1] - p + off[1]
    if clip is not None:
        full = Image.new("L", clip.size, 0)
        full.paste(m, (x, y))
        _paint(dst, ImageChops.multiply(full, clip), rgb, alpha)
        return
    if alpha < 255:
        m = m.point(lambda v: v * alpha // 255)
    t = Image.new("RGBA", m.size, tuple(rgb) + (255,))
    t.putalpha(m)
    dst.alpha_composite(t, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))


def _bevel(dst, mask, b, hi=190, lo=200, hic=(255, 255, 255)):
    """Light the edges that face the top-left and darken the ones that face away."""
    bb = mask.getbbox()
    if not bb:
        return
    b = max(1, int(round(b)))
    bb = (bb[0] - b - 2, bb[1] - b - 2, bb[2] + b + 2, bb[3] + b + 2)
    m = mask.crop(bb)
    for sign, col, a in ((1, hic, hi), (-1, (0, 0, 0), lo)):
        sh = Image.new("L", m.size, 0)
        sh.paste(m, (sign * b, sign * b))
        e = ImageChops.subtract(m, sh).filter(ImageFilter.GaussianBlur(b * 0.35))
        e = ImageChops.multiply(e, m).point(lambda v: min(255, v * a // 255))
        t = Image.new("RGBA", m.size, col + (255,))
        t.putalpha(e)
        dst.alpha_composite(t, (max(0, bb[0]), max(0, bb[1])), (max(0, -bb[0]), max(0, -bb[1])))


def _noise(w, h, seed):
    return Image.frombytes("L", (w, h), random.Random(seed).randbytes(w * h))


def _grain(N, base, amp, seed, cell=2):
    n = _noise(N // cell, N // cell, seed).resize((N, N), Image.BILINEAR)
    return n.point(lambda v: max(0, min(255, int(base + (v - 128) / 128 * amp))))


def _field(N, fn, res=146):
    """A smooth fn(x, y) of -1..1 coordinates, computed small and scaled up."""
    m = Image.new("L", (res, res))
    m.putdata([max(0, min(255, int(fn((x + 0.5) / res * 2 - 1, (y + 0.5) / res * 2 - 1)))) for y in range(res) for x in range(res)])
    return m.resize((N, N), Image.BICUBIC)


def _rgb(L, lo=(0, 0, 0), hi=(255, 255, 255)):
    return Image.merge("RGB", [L.point(lambda v, a=a, b=b: int(a + (b - a) * v / 255)) for a, b in zip(lo, hi)])


def _turned(A, seed, base=150, streak=26, sheen=80):
    """Circular-brushed titanium: fine concentric streaks under two soft fan-shaped highlights."""
    def f(x, y):
        a = math.atan2(y, x)
        fan = max(0.0, math.cos(a + 2.25)) ** 6 + 0.6 * max(0.0, math.cos(a - 0.9)) ** 8 + 0.25 * max(0.0, math.cos(a - 2.6)) ** 14
        return base + sheen * fan - 30 * (x + y) * 0.7 - 16
    L = _field(A.N, f)
    lines = Image.new("L", (A.N, A.N), 128)
    d = ImageDraw.Draw(lines)
    rnd = random.Random(seed)
    c = A.N / 2
    r = 0.0
    while r < A.N * 0.5:
        v = int(128 + rnd.uniform(-streak, streak))
        d.ellipse([c - r, c - r, c + r, c + r], outline=v, width=2)
        r += 1.4
    L = ImageChops.add(L, lines, 1.0, -128)
    return _rgb(L, (8, 11, 16), (232, 236, 240))


def _bolt(A, dst, x, y, r, turn=0.0):
    """Countersunk hex-socket screw."""
    seat = A.disc(r + 1.4, x, y)
    _paint(dst, seat, (6, 9, 12), 235)
    head = A.disc(r, x, y)
    _soft(dst, head, (0, 0, 0), 190, 1.3 * A.s, (int(1.2 * A.s), int(1.6 * A.s)))
    S_ = A.s
    bb = [int((x - r) * S_), int((y - r) * S_), int((x + r) * S_) + 1, int((y + r) * S_) + 1]
    w = bb[2] - bb[0]
    g = Image.new("L", (16, 16))
    g.putdata([max(0, min(255, int(150 - 5.6 * (i + j - 15) * 1.6 + 70 * math.exp(-((i - 4.5) ** 2 + (j - 4.5) ** 2) / 7)))) for j in range(16) for i in range(16)])
    col = _rgb(g.resize((w, bb[3] - bb[1]), Image.BICUBIC), (10, 14, 18), (236, 240, 244)).convert("RGBA")
    col.putalpha(head.crop(tuple(bb)))
    dst.alpha_composite(col, (bb[0], bb[1]))
    _bevel(dst, head, 0.9 * A.s, 200, 190)
    hexm = A.poly([(x + r * 0.56 * math.cos(math.radians(turn + 60 * i)), y + r * 0.56 * math.sin(math.radians(turn + 60 * i))) for i in range(6)])
    _paint(dst, hexm, (12, 16, 20))
    _bevel(dst, hexm, 0.8 * A.s, 0, 230)
    b = max(1, int(0.8 * A.s))
    sh = Image.new("L", hexm.size, 0)
    sh.paste(hexm, (-b, -b))
    _paint(dst, ImageChops.subtract(hexm, sh), (190, 198, 206), 170)


def _jog(r):
    t = max(0.0, min(1.0, (r - 141) / 14))
    return JOG * (0.5 - t)


def plate_outline(i, r0, r1, gap):
    """Plate between seam i-1 and seam i, its sides stepping sideways half way out."""
    a0, a1 = SEAMS[i] - 72, SEAMS[i]
    radii = [r0 + (r1 - r0) * j / 60 for j in range(61)]

    def side(a, r, sgn):
        return a + _jog(r) + sgn * math.degrees(gap / 2 / r)
    pts = [polar(219, 219, r, side(a1, r, -1)) for r in radii]
    lo, hi = side(a0, r1, 1), side(a1, r1, -1)
    pts += [polar(219, 219, r1, hi + (lo - hi) * j / 40) for j in range(1, 40)]
    pts += [polar(219, 219, r, side(a0, r, 1)) for r in reversed(radii)]
    lo, hi = side(a0, r0, 1), side(a1, r0, -1)
    pts += [polar(219, 219, r0, lo + (hi - lo) * j / 30) for j in range(1, 30)]
    return pts


# ---------------------------------------------------------------- the hatch

def base_art(A):
    """Bottom layer: outer ring, battery channel and the dark machinery seen through the seams."""
    im = A.layer()
    N = A.N
    _paint(im, A.disc(219), (5, 7, 10))
    # machinery under the plates
    mech = A.ring(R_COL0, R_CH0)
    _paint(im, mech, _rgb(_grain(N, 26, 14, 3), (0, 0, 0), (200, 215, 235)))
    d = ImageDraw.Draw(im)
    for a in range(0, 360, 4):
        d.line([A.pt(R_PL0, a), A.pt(R_PL1, a)], fill=(2, 3, 5, 255), width=int(2.4 * A.s))
    for r, w in ((118, 5), (134, 3), (163, 6), (178, 3)):
        m = A.ring(r, r + w)
        _soft(im, m, (0, 0, 0), 220, 2 * A.s, (int(2 * A.s), int(3 * A.s)))
        _paint(im, m, _turned(A, int(r), 74, 30, 40))
        _bevel(im, m, 1.0 * A.s, 130, 210)
    # blasted black outer ring
    ring = A.ring(R_CH1, R_RIM)
    lum = _field(N, lambda x, y: 34 - 17 * (x + y))
    _paint(im, ring, _rgb(ImageChops.add(lum, _grain(N, 128, 20, 9, 2), 1.0, -128), (0, 0, 0), (214, 226, 240)))
    _bevel(im, ring, 2.0 * A.s, 150, 230)
    # engraved ticks: a dark cut with a lit lower-right wall
    d = ImageDraw.Draw(im)
    for m in range(60):
        five = m % 5 == 0
        r0, r1 = (207.5, 214.5) if five else (209.5, 213.5)
        w = 2.2 if five else 1.1
        for off, col in ((1.0, (150, 164, 180, 255)), (0.0, (196, 208, 220, 255) if five else (112, 124, 138, 255))):
            p0, p1 = A.pt(r0, m * 6), A.pt(r1, m * 6)
            o = off * A.s
            d.line([(p0[0] + o, p0[1] + o), (p1[0] + o, p1[1] + o)], fill=col if off == 0 else (60, 70, 82, 255), width=max(1, int(w * A.s)))
    # recessed channel
    ch = A.ring(R_CH0, R_CH1)
    _paint(im, ch, (4, 5, 8))
    _bevel(im, ch, 2.6 * A.s, 0, 255)
    lip = A.ring(R_CH1 - 0.6, R_CH1 + 1.4)
    _paint(im, lip, _turned(A, 41, 130, 14, 110))
    lip = A.ring(R_PL1 + 0.5, R_CH0 + 0.3)
    _paint(im, lip, _turned(A, 42, 128, 14, 110))
    _bevel(im, lip, 0.9 * A.s, 160, 200)
    return im


def plates(A):
    """(shadow layer, greyscale enamel to be tinted, lighting that sits over the tint)."""
    N = A.N
    shade, enamel, light = A.layer(), A.layer(), A.layer()
    lum = _field(N, lambda x, y: 240 - 34 * (x + y) * 0.75 - 18 * (x * x + y * y))
    lum = ImageChops.add(lum, _grain(N, 128, 17, 11, 2), 1.0, -128)
    lum = ImageChops.add(lum, _grain(N, 128, 9, 12, 9), 1.0, -128)
    body = _rgb(lum)
    sheen = _field(N, lambda x, y: 70 * math.exp(-((x + 0.52) ** 2 + (y + 0.56) ** 2) / 0.16))
    everything = A.mask()
    for i in range(5):
        m = A.poly(plate_outline(i, R_PL0, R_PL1 - 0.5, GAP))
        everything = ImageChops.lighter(everything, m)
        _soft(shade, m, (0, 0, 0), 235, 3.2 * A.s, (int(3.2 * A.s), int(4.4 * A.s)))
        _paint(enamel, m, body)
        # machined chamfer: bare titanium edge, lit or in shade
        _bevel(light, m, 3.0 * A.s, 140, 215, (226, 240, 250))
        _bevel(light, m, 1.1 * A.s, 235, 150)
        # raised central field with an engraved groove round it
        inner = A.poly(plate_outline(i, R_PL0 + 9, R_PL1 - 9, GAP + 18))
        _soft(light, inner, (0, 0, 0), 120, 1.8 * A.s, (int(1.6 * A.s), int(2.2 * A.s)), clip=ImageChops.subtract(m, inner))
        _bevel(light, inner, 1.8 * A.s, 150, 170)
    _paint(light, ImageChops.multiply(sheen, everything), (235, 246, 255))
    # three machined vent slots in every plate
    for i in range(5):
        for r_, half in VENTS:
            slot = _arc_mask(A, r_, i * 72 - half, i * 72 + half, 4.2)
            lip = slot.filter(ImageFilter.MaxFilter(2 * int(1.1 * A.s) + 1))
            _bevel(light, lip, 1.1 * A.s, 190, 120)
            _paint(light, slot, (5, 9, 13))
            _bevel(light, slot, 1.2 * A.s, 0, 255)
    # light slits spill a little onto the enamel edges (drawn separately, this is their occlusion)
    return shade, enamel, light


VENTS = ((134, 8.5), (143, 10.0), (152, 8.0))


def _arc_mask(A, r, a0, a1, w):
    m = A.mask()
    d = ImageDraw.Draw(m)
    pts = [A.pt(r, a0 + (a1 - a0) * j / 24) for j in range(25)]
    d.line(pts, fill=255, width=int(w * A.s), joint="curve")
    for x, y in (pts[0], pts[-1]):
        h = w * A.s / 2
        d.ellipse([x - h, y - h, x + h, y + h], fill=255)
    return m


def seam_points(a, r0, r1, n=60):
    return [polar(219, 219, r0 + (r1 - r0) * j / n, a + _jog(r0 + (r1 - r0) * j / n)) for j in range(n + 1)]


def slits(A):
    """(bright slit in the bottom of each seam, its soft spill) as white masks, tinted live."""
    core, spill = A.mask(), A.mask()
    d = ImageDraw.Draw(core)
    for a in SEAMS:
        for r0, r1 in ((114, 134), (164, 186)):
            pts = [(x * A.s, y * A.s) for x, y in seam_points(a, r0, r1)]
            d.line(pts, fill=255, width=int(2.0 * A.s), joint="curve")
    glow_ = core.filter(ImageFilter.GaussianBlur(3.2 * A.s)).point(lambda v: min(255, int(v * 2.3)))
    bright = A.layer()
    _paint(bright, ImageChops.lighter(glow_.point(lambda v: v * 3 // 4), core), (255, 255, 255))
    wide = core.filter(ImageFilter.GaussianBlur(6.5 * A.s)).point(lambda v: min(255, int(v * 1.5)))
    s = A.layer()
    _paint(s, wide, (255, 255, 255))
    hot = A.layer()
    _paint(hot, core.filter(ImageFilter.GaussianBlur(0.5 * A.s)).point(lambda v: v * 3 // 5), (255, 252, 244))
    return bright, s, hot


def _marker(A, dst, h):
    a = h * 30
    major = h % 3 == 0
    r1 = 188.0
    r0 = 156.0 if major else 164.0
    half = 6.2 if major else 4.8
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))

    def at(r, side):
        x, y = polar(219, 219, r, a)
        return x + side * ca, y + side * sa

    offs = (-6.0, 6.0) if h == 0 else (0.0,)
    if h == 0:
        half = 4.6
    for o in offs:
        out = [at(r1, o - half), at(r1, o + half), at(r0 + 6, o + half * 0.95), at(r0, o), at(r0 + 6, o - half * 0.95)]
        m = A.poly(out)
        seat = m.filter(ImageFilter.MaxFilter(2 * int(2.3 * A.s) + 1))
        _soft(dst, seat, (0, 0, 0), 215, 2.2 * A.s, (int(2.2 * A.s), int(3 * A.s)))
        _paint(dst, seat, (8, 11, 15))
        _bevel(dst, seat, 0.9 * A.s, 90, 200)
        # two facets split down the spine; the one turned to the light is brighter
        lit_left = (-ca * -0.7 + -sa * -0.7) > 0
        for side, is_left in ((-1, True), (1, False)):
            pts = [at(r1, o), at(r1, o + side * half), at(r0 + 6, o + side * half * 0.95), at(r0, o)]
            v = 1.0 if (is_left == lit_left) else 0.0
            _paint(dst, A.poly(pts), (int(120 + 120 * v), int(130 + 116 * v), int(142 + 110 * v)))
        _bevel(dst, m, 0.9 * A.s, 240, 170)
        lw = half - 2.3
        lume = A.poly([at(r1 - 2.6, o - lw), at(r1 - 2.6, o + lw), at(r0 + 7, o + lw), at(r0 + 5, o), at(r0 + 7, o - lw)])
        _soft(dst, lume, (120, 255, 220), 120, 2.0 * A.s)
        _paint(dst, lume, (232, 255, 244))
        _bevel(dst, lume, 0.8 * A.s, 0, 70)


def hardware(A):
    """Straps across the seams, screws, markers and the porthole collar."""
    im = A.layer()
    N = A.N
    ti = _turned(A, 77, 108, 22, 62)
    # straps bolted across each seam at the step
    for a in SEAMS:
        def p(r, da, a=a):
            return polar(219, 219, r, a + da)
        pts = [p(139, -11), p(139, -5), p(135, -3), p(135, 8), p(143, 11), p(157, 11), p(157, 5), p(161, 3),
               p(161, -8), p(153, -11)]
        m = A.poly(pts)
        _soft(im, m, (0, 0, 0), 220, 2.6 * A.s, (int(2.6 * A.s), int(3.6 * A.s)))
        _paint(im, m, ti)
        _bevel(im, m, 1.8 * A.s, 135, 220)
        d = ImageDraw.Draw(im)
        for r in (144.5, 151.5):
            d.line([A.pt(r, a - 4), A.pt(r, a + 4)], fill=(20, 26, 32, 255), width=int(2.0 * A.s))
            d.line([A.pt(r - 1.6, a - 4), A.pt(r - 1.6, a + 4)], fill=(220, 228, 236, 90), width=int(0.8 * A.s))
        for da in (-7.6, 7.6):
            _bolt(A, im, *polar(219, 219, 148, a + da), 4.0, a + da * 3)
    # two screws in each plate
    for i in range(5):
        for da in (-17, 17):
            _bolt(A, im, *polar(219, 219, 124, i * 72 + da), 4.8, i * 41 + da)
        for da in (-23.5, 23.5):
            _bolt(A, im, *polar(219, 219, 178, i * 72 + da), 3.6, i * 29 - da)
    for h in range(12):
        _marker(A, im, h)
    # porthole collar: flange, raised bolt land, inner lip
    col = A.ring(R_COL0, R_COL1)
    _soft(im, col, (0, 0, 0), 245, 4.5 * A.s, (int(4 * A.s), int(6 * A.s)))
    _paint(im, col, _turned(A, 5, 104, 28, 96))
    _bevel(im, col, 2.6 * A.s, 230, 235)
    land = A.ring(90.5, 106.5)
    _paint(im, A.ring(89.0, 108.0), (10, 13, 17), 230)
    _paint(im, land, _turned(A, 6, 86, 32, 112))
    _bevel(im, land, 2.0 * A.s, 210, 225)
    for i in range(10):
        _bolt(A, im, *polar(219, 219, 98.5, 18 + 36 * i), 5.4, 36 * i + 11)
    d = ImageDraw.Draw(im)
    for i in range(10):     # small index notches between the screws
        d.line([A.pt(95, 36 * i), A.pt(102, 36 * i)], fill=(14, 18, 24, 255), width=int(2 * A.s))
        d.line([A.pt(95, 36 * i + 0.8), A.pt(102, 36 * i + 0.8)], fill=(220, 228, 238, 130), width=int(0.8 * A.s))
    gasket = A.ring(R_COL0 - 3.0, R_COL0 + 0.6)
    _paint(im, gasket, (6, 7, 10))
    _bevel(im, gasket, 1.6 * A.s, 0, 200)
    b = max(1, int(1.3 * A.s))
    sh = Image.new("L", gasket.size, 0)
    sh.paste(gasket, (-b, -b))
    _paint(im, ImageChops.subtract(gasket, sh), (190, 200, 212), 110)
    return im


def rim(A):
    """Thin coloured rim (white, tinted)."""
    im = A.layer()
    _paint(im, A.ring(216.6, 218.2), (255, 255, 255), 220)
    return A.down(im)


# ---------------------------------------------------------------- the core

def _lattice(seed):
    rnd = random.Random(seed)
    return [rnd.random() for _ in range(64 * 64)]


def _vn(L, x, y):
    i, j = math.floor(x), math.floor(y)
    fx, fy = x - i, y - j
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    i0, j0, i1, j1 = i & 63, (j & 63) * 64, (i + 1) & 63, ((j + 1) & 63) * 64
    a = L[j0 + i0] + (L[j0 + i1] - L[j0 + i0]) * fx
    b = L[j1 + i0] + (L[j1 + i1] - L[j1 + i0]) * fx
    return a + (b - a) * fy


def _fbm(L, x, y):
    return 0.53 * _vn(L, x, y) + 0.27 * _vn(L, x * 2.1 + 17, y * 2.1 + 5) + 0.13 * _vn(L, x * 4.3 + 3, y * 4.3 + 29) + 0.07 * _vn(L, x * 8.7, y * 8.7)


def _sprite(S, radius, fn, k=2):
    """White RGBA disc of half-size `radius` (438 units) with alpha = fn(r in units, theta)."""
    D = 2 * round(radius * S / 438)
    n = D * k
    c = n / 2
    a = []
    for y in range(n):
        dy = y + 0.5 - c
        for x in range(n):
            dx = x + 0.5 - c
            r = math.hypot(dx, dy) / c * radius
            v = fn(r, math.atan2(dy, dx)) if r <= radius else 0.0
            a.append(0 if v <= 0 else 255 if v >= 1 else int(v * 255))
    m = Image.new("L", (n, n))
    m.putdata(a)
    out = Image.new("RGBA", (D, D), (255, 255, 255, 255))
    out.putalpha(m.resize((D, D), Image.LANCZOS))
    return out


def _sm(a, b, v):
    t = max(0.0, min(1.0, (v - a) / (b - a)))
    return t * t * (3 - 2 * t)


def plasma(S):
    LA, LB, LC = _lattice(1), _lattice(2), _lattice(3)

    def deep(r, th):      # the body of the ball and loose outer wisps
        q = r / R_BALL
        t = th + 2.6 * q
        x, y = q * math.cos(t) * 3.1 + 9, q * math.sin(t) * 3.1 + 9
        n = _fbm(LA, x + 1.3 * _vn(LA, x * 1.7, y * 1.7), y)
        body = (1 - _sm(0.86, 1.02, q)) * (0.50 + 1.5 * max(0, n - 0.36))
        wisp = max(0.0, n - 0.50) * 2.4 * math.exp(-((q - 1.03) / 0.11) ** 2)
        return body + wisp

    def hot(r, th):       # spiral arms of hot gas
        q = r / R_BALL
        if q > 1.04:
            return 0.0
        t = th - 4.2 * q ** 0.8
        x, y = q * math.cos(t) * 2.8 + 21, q * math.sin(t) * 2.8 + 21
        n = _fbm(LB, x + 1.6 * _vn(LB, x * 2, y * 2), y + 1.6 * _vn(LB, y * 2 + 7, x * 2))
        arm = 0.5 + 0.5 * math.cos(3 * t + 5.0 * (n - 0.5))
        v = arm ** 1.6 * (0.35 + 2.3 * max(0, n - 0.36))
        return (v * (1.25 - 0.66 * _sm(0.40, 0.98, q)) + 1.0 * (1 - _sm(0.20, 0.72, q))) * (1 - _sm(0.90, 1.02, q))

    def filament(r, th):  # thin bright strands
        q = r / R_BALL
        if q > 1.0:
            return 0.0
        t = th - 3.0 * q
        x, y = q * math.cos(t) * 3.6 + 40, q * math.sin(t) * 3.6 + 40
        n = _fbm(LC, x + 2.2 * _vn(LC, x * 1.4, y * 1.4), y + 2.2 * _vn(LC, y * 1.4 + 3, x * 1.4))
        ridge = max(0.0, 1 - abs(n - 0.5) * 17)
        return ridge ** 1.6 * (1 - _sm(0.55, 0.98, q)) * (0.45 + 0.8 * (1 - q))

    def shade(r, th):     # limb darkening that keeps the ball round (fixed, painted black)
        q = r / R_BALL
        if q > 1.0:
            return 0.0
        x, y = q * math.cos(th), q * math.sin(th)
        lit = math.hypot(x + 0.22, y + 0.26)
        return _sm(0.66, 1.0, q) * 0.45 + _sm(0.62, 1.32, lit) * 0.55

    def heart(r, th):     # white-hot centre
        return math.exp(-(r / 27.0) ** 2) * 1.35

    def bloom(r, th):
        return 0.95 * math.exp(-(r / 42.0) ** 2)

    ball_r = R_BALL * 1.15
    out = {"deep": _sprite(S, ball_r, deep), "hot": _sprite(S, ball_r, hot),
           "fil": _sprite(S, R_BALL, filament), "heart": _sprite(S, 50, heart, 2), "bloom": _sprite(S, R_BALL, bloom)}
    sh = _sprite(S, R_BALL, shade)
    black = Image.new("RGBA", sh.size, (6, 0, 16, 255))
    black.putalpha(sh.getchannel("A"))
    out["limb"] = black
    return out


def chamber(S):
    """(back wall of the reactor chamber, the plasma glow on that wall to be tinted)."""
    A = Art(S)
    im = A.layer()
    _paint(im, A.disc(R_GLASS), (7, 4, 14))
    d = ImageDraw.Draw(im)
    for i in range(10):     # containment vanes receding behind the ball
        a = 36 * i + 8
        d.polygon([A.pt(84, a - 6), A.pt(84, a + 6), A.pt(58, a + 3), A.pt(58, a - 3)], fill=(34, 34, 46, 255))
        d.line([A.pt(84, a - 6), A.pt(58, a - 3)], fill=(112, 112, 132, 255), width=int(1.2 * A.s))
    for r in (72, 60):
        _paint(im, A.ring(r, r + 3), (26, 26, 38))
        _bevel(im, A.ring(r, r + 3), 1.0 * A.s, 90, 200)
    full = A.down(im)
    R = round(R_GLASS * A.u)
    box = (round(S / 2) - R, round(S / 2) - R, round(S / 2) + R, round(S / 2) + R)

    def refl(r, th):
        return 0.62 * math.exp(-((r - 77) / 12.0) ** 2) * (0.75 + 0.25 * math.cos(th - 0.8))
    return full.crop(box), _sprite(S, R_GLASS, refl)


def glass(S):
    """Fixed over everything in the porthole: the thickness of the pane and its reflections."""
    def dark(r, th):
        q = r / R_GLASS
        x, y = q * math.cos(th), q * math.sin(th)
        top_left = max(0.0, -(x + y) / 1.414)
        return _sm(0.80, 1.0, q) * (0.55 + 0.40 * top_left)

    def light(r, th):
        q = r / R_GLASS
        x, y = q * math.cos(th), q * math.sin(th)
        # crescent: inside the pane, outside an offset circle
        cres = _sm(0.80, 0.90, math.hypot(x - 0.13, y - 0.19)) * (1 - _sm(0.86, 0.91, q))
        cres *= max(0.0, math.cos(th + 2.25)) ** 2.5
        ret = math.exp(-((q - 0.905) / 0.022) ** 2) * max(0.0, math.cos(th - 0.8)) ** 5
        edge = math.exp(-((q - 0.975) / 0.014) ** 2) * (0.25 + 0.55 * max(0.0, math.cos(th - 0.8)) ** 2)
        dot = math.exp(-(((x + 0.46) / 0.055) ** 2 + ((y + 0.50) / 0.055) ** 2))
        return 0.50 * cres + 0.50 * ret + 0.55 * edge + 0.8 * dot
    g = _sprite(S, R_GLASS, dark)
    base = Image.new("RGBA", g.size, (2, 0, 8, 255))
    base.putalpha(g.getchannel("A"))
    hl = _sprite(S, R_GLASS, light)
    hl2 = Image.new("RGBA", g.size, (226, 240, 255, 255))
    hl2.putalpha(hl.getchannel("A"))
    base.alpha_composite(hl2)
    return base


def spill(S):
    """Plasma light falling on the inner lip of the collar (white, tinted)."""
    A = Art(S)

    def f(r, th):
        return 0.55 * math.exp(-((r - 87.5) / 4.2) ** 2) * (0.7 + 0.3 * math.cos(th - 0.8))
    R = 99
    return _sprite(S, R, f)


# ---------------------------------------------------------------- hands

def _sword(L, w, neck, tail):
    """Right-hand outline of a sword hand, pivot at the origin, pointing up."""
    return [(0, -L), (w * 0.52, -L + 17), (w / 2, -L * 0.60), (neck / 2, -L * 0.16), (neck / 2 + 1.6, tail - 6), (neck / 2 - 0.6, tail), (0, tail)]


def hand(A, L, w, neck, tail, slot, lume):
    c = 219.0
    half = _sword(L, w, neck, tail)
    left = [(c - x, c + y) for x, y in half]
    right = [(c + x, c + y) for x, y in half]
    whole = A.poly(right + left[::-1])
    cut = A.mask()
    s0, s1 = slot
    o = neck / 2 - 2.0  # open shaft, so the core shows through
    A.poly([(c - o, c - 15), (c - o, c - s0), (c - w * 0.23, c - s1 + 5), (c, c - s1), (c + w * 0.23, c - s1 + 5), (c + o, c - s0),
            (c + o, c - 15)], cut)
    im = A.layer()
    body = ImageChops.subtract(whole, cut)
    # dark keyline so the hand stands off both the plasma and the plates
    key = body.filter(ImageFilter.MaxFilter(2 * int(1.2 * A.s) + 1))
    _paint(im, key, (8, 10, 16), 235)
    for side, pts, stops in ((-1, left, ((250, 252, 255), (196, 208, 220))), (1, right, ((142, 154, 170), (92, 102, 118)))):
        m = ImageChops.multiply(A.poly(pts + [(c, c + tail), (c, c - L)]), body)
        g = Image.new("L", (1, 64))
        g.putdata([int(255 * j / 63) for j in range(64)])
        g = g.resize((A.N, A.N))
        _paint(im, m, _rgb(g, stops[0], stops[1]))
    _bevel(im, body, 1.0 * A.s, 210, 150)
    l0, l1 = lume
    lw = w * 0.25
    lm = A.poly([(c - lw, c - l0), (c + lw, c - l0), (c + lw * 0.9, c - l1 + 5), (c, c - l1), (c - lw * 0.9, c - l1 + 5)])
    ring_ = lm.filter(ImageFilter.MaxFilter(2 * int(1.0 * A.s) + 1))
    _paint(im, ring_, (26, 34, 44))
    _soft(im, lm, (130, 255, 220), 130, 2.2 * A.s)
    _paint(im, lm, (226, 255, 242))
    return A.down(im)


def hand_shadow(im, blur, alpha):
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * alpha // 255)
    out = Image.new("RGBA", im.size, (0, 0, 0, 255))
    out.putalpha(a)
    return out


def second_art(A):
    """(soft glow, solid needle) of the seconds hand, white, tinted with the accent."""
    c = 219.0
    core = A.mask()
    A.poly([(c - 0.8, c - 190), (c + 0.8, c - 190), (c + 1.6, c), (c + 1.3, c + 24), (c - 1.3, c + 24), (c - 1.6, c)], core)
    pent = lambda r, cy: [(c + r * math.sin(math.radians(72 * i)), cy - r * math.cos(math.radians(72 * i))) for i in range(5)]
    A.poly(pent(9.5, c + 31), core)
    ImageDraw.Draw(core).polygon([(x * A.s, y * A.s) for x, y in pent(4.6, c + 31)], fill=0)
    g = core.filter(ImageFilter.GaussianBlur(3.0 * A.s)).point(lambda v: min(255, int(v * 2.0)))
    glow_, solid = A.layer(), A.layer()
    _paint(glow_, g, (255, 255, 255))
    _paint(solid, core, (255, 255, 255))
    return A.down(glow_), A.down(solid)


def hub(A):
    im = A.layer()
    c = 219.0
    cap = A.disc(10.0)
    _soft(im, cap, (0, 0, 0), 200, 2.6 * A.s, (int(2.6 * A.s), int(3.6 * A.s)))
    _paint(im, cap, _turned(A, 8, 150, 24, 110))
    _bevel(im, cap, 2.0 * A.s, 240, 230)
    _bolt(A, im, c, c, 5.6, 0)
    return A.down(im)


# ---------------------------------------------------------------- always-on

def _weight(S, fn):
    """A fixed light map: fn(r in 438-px units, clock degrees) -> 0..1."""
    n = S // 2
    out = []
    for y in range(n):
        dy = (y + 0.5) * 438 / n - 219
        for x in range(n):
            dx = (x + 0.5) * 438 / n - 219
            out.append(max(0, min(255, int(255 * fn(math.hypot(dx, dy), math.degrees(math.atan2(dx, -dy)) % 360)))))
    m = Image.new("L", (n, n))
    m.putdata(out)
    return m.resize((S, S), Image.BICUBIC)


def _lamp(a):
    """1 towards the upper left, 0 towards the lower right."""
    return 0.5 + 0.5 * math.cos(math.radians(a - 315))


def _fade(L, floor):
    """A smooth field less a small floor, lightly dithered, so it reaches black with no visible rim."""
    v = L.point([max(0, x - floor) for x in range(256)])
    speckle = _noise(L.width, L.height, 91).point([126 + x % 5 for x in range(256)])
    return ImageChops.multiply(ImageChops.add(v, speckle, 1.0, -128), v.point(lambda x: 255 if x > 2 else x * 85))


def night_plates(S, enamel, light):
    """(enamel sheen to be tinted, lit chamfers of the five plates), dying away from the porthole."""
    w = _weight(S, lambda r, a: (1 - _sm(102, 140, r)) * (0.45 + 0.55 * _lamp(a)))
    a = enamel.getchannel("A")
    grey = _fade(ImageChops.multiply(enamel.convert("L"), w).point([round(v * 0.44) for v in range(256)]), 13)
    sheen = Image.merge("RGB", [grey] * 3).convert("RGBA")
    sheen.putalpha(a)
    # only what the light adds: the bright side of each machined edge
    lit = Image.new("L", light.size, 0)
    lit.paste(light.convert("L"), (0, 0), light.getchannel("A"))
    we = _weight(S, lambda r, a: (1 - _sm(112, 170, r)) * _sm(106, 114, r) * (0.25 + 0.75 * _lamp(a)))
    lit = _fade(ImageChops.multiply(lit, we).point([round(v * 0.50) for v in range(256)]), 9)
    edge = Image.merge("RGB", [lit] * 3).convert("RGBA")
    edge.putalpha(lit.point(lambda v: min(255, v * 9)))
    return sheen, edge


def night_hardware(S, hw, markers):
    """The bolted collar, straps and screws barely lit, then the lume markers, each dimmed as a whole object."""
    def f(r, a):
        if r < 111:      # porthole collar: only the side under the lamp
            return 0.07 + 0.37 * _lamp(a) ** 2
        return (0.07 + 0.19 * _lamp(a)) * (1 - _sm(162, 171, r))   # the outer plate screws stay dark
    w = _weight(S, f)
    rgb = ImageChops.multiply(ImageEnhance.Color(hw.convert("RGB")).enhance(0.8), Image.merge("RGB", [w] * 3))
    out = rgb.convert("RGBA")
    out.putalpha(hw.getchannel("A"))
    lume = ImageEnhance.Color(markers.convert("RGB")).enhance(0.8).point([round(v * 0.56) for v in range(256)] * 3).convert("RGBA")
    lume.putalpha(markers.getchannel("A"))
    out.alpha_composite(lume)
    return out


def night_plasma(im, S, level, r0, r1):
    """A plasma layer with the lights down: the same swirl, only its warm middle left."""
    D = im.width
    w = _weight(S, lambda r, a: 1 - _sm(r0, r1, r)).crop(((S - D) // 2, (S - D) // 2, (S + D) // 2, (S + D) // 2))
    out = im.copy()
    alpha = ImageChops.multiply(im.getchannel("A"), w).point([round(v * level) for v in range(256)])
    out.putalpha(_fade(alpha, 8))
    return out


# ---------------------------------------------------------------- scene

def build(S):
    A = Art(S)
    u = S / 438.0
    c = round(S / 2)

    base = base_art(A)
    shade, enamel, light = plates(A)
    base.alpha_composite(shade)
    bright, wide, hot_line = slits(A)
    rim_ = rim(A)
    hw = hardware(A)
    vent = A.mask()
    for i in range(5):
        for r_, half in VENTS:
            vent = ImageChops.lighter(vent, _arc_mask(A, r_ + 0.4, i * 72 - half + 1, i * 72 + half - 1, 1.5))
    vents = A.layer()
    _soft(vents, vent, (255, 255, 255), 170, 1.8 * A.s)
    _paint(vents, vent, (255, 255, 255))
    night_sheen, night_edge = night_plates(S, A.down(enamel), A.down(light))
    marks = A.layer()
    for h in range(12):
        _marker(A, marks, h)
    night_hw = night_hardware(S, A.down(hw), A.down(marks))
    light_hw = light
    light_hw.alpha_composite(hw)

    imgs = {"cr_base": A.down(base), "cr_slit": A.down(bright), "cr_slithot": A.down(hot_line), "cr_enamel": A.down(enamel),
            "cr_spillplate": A.down(wide), "cr_hw": A.down(light_hw), "cr_rim": rim_, "cr_vent": A.down(vents)}
    ch, refl = chamber(S)
    imgs.update({"cr_chamber": ch, "cr_refl": refl, "cr_glass": glass(S), "cr_spill": spill(S)})
    for k_, v in plasma(S).items():
        imgs["cr_" + k_] = v

    hm = hand(A, 124, 21, 9, 24, (20, 58), (64, 108))
    mm = hand(A, 183, 16, 7.5, 30, (20, 84), (98, 165))
    imgs["cr_hour"], imgs["cr_min"] = hm, mm
    imgs["cr_hour_sh"] = hand_shadow(hm, 2.6 * u, 165)
    imgs["cr_min_sh"] = hand_shadow(mm, 2.8 * u, 150)
    imgs["cr_secglow"], imgs["cr_sec"] = second_art(A)
    imgs["cr_hub"] = hub(A)
    imgs.update({"cr_aod_sheen": night_sheen, "cr_aod_edge": night_edge, "cr_aod_hw": night_hw})
    imgs["cr_aod_deep"] = night_plasma(imgs["cr_deep"], S, 0.58, 20, 70)
    imgs["cr_aod_hot"] = night_plasma(imgs["cr_hot"], S, 0.66, 16, 60)
    imgs["cr_aod_heart"] = night_plasma(imgs["cr_heart"], S, 0.55, 8, 40)
    imgs["cr_hour_aod"] = night_hand(hm, lo=62, hi=230)
    imgs["cr_min_aod"] = night_hand(mm, lo=62, hi=230)
    imgs["cr_hub_aod"] = night_hand(imgs["cr_hub"], lo=50, hi=190, halo=0)

    def centred(res, inner="", tint=None, alpha=255, dx=0, dy=0):
        D = imgs[res].width
        x = part_image(res, c - D / 2 + dx, c - D / 2 + dy, D, D, inner=inner, alpha=alpha)
        return tinted(x, tint) if tint is not None else x

    def tinted(xml, i):
        return xml.replace("<PartImage ", f'<PartImage tintColor="{cfg(i)}" ', 1)

    def turn(rev, offset=0):
        """Seamless slow spin: `rev` whole turns a minute, negative runs backwards."""
        if rev > 0:
            v, d = f"({offset} + [SECOND_MILLISECOND] * {6 * rev}) % 360", "CLOCKWISE"
        else:
            v, d = f"({offset + 3600} - [SECOND_MILLISECOND] * {-6 * rev}) % 360", "COUNTER_CLOCKWISE"
        return (f'<Transform target="angle" value="{v}"><Animation duration="0.1" interpolation="LINEAR" '
                f'angleDirection="{d}" fps="15"/></Transform>')

    def breathe(lo, amp, phase=0.0):
        return f'<Transform target="alpha" value="{lo} + {amp} * sin([SECOND_MILLISECOND] * 1.0472 + {phase})"/>'

    def gyro(name, k, body):
        return (f'<Group name="{name}" x="0" y="0" width="{S}" height="{S}">'
                f'<Gyro x="clamp([ACCELEROMETER_ANGLE_X], -40, 40) * {k * u:.3f}" y="clamp([ACCELEROMETER_ANGLE_Y], -40, 40) * {k * u:.3f}"/>'
                + "".join(body) + '</Group>')

    def ring(colour, thick, alpha, cap="ROUND", end="360 * clamp([BATTERY_PERCENT], 0, 100) / 100", r=199.0, mix=""):
        d = round(2 * r * u)
        return (f'<PartDraw x="0" y="0" width="{S}" height="{S}" alpha="{alpha}">'
                f'<Arc centerX="{c}" centerY="{c}" width="{d}" height="{d}" startAngle="0" endAngle="0">'
                f'<Transform target="endAngle" value="{end}"/>'
                f'<Stroke color="{colour}" thickness="{thick * u:g}" cap="{cap}"/></Arc></PartDraw>')

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"

    def hand_pair(res, expr, dx, dy):
        tr = f'<Transform target="angle" value="{expr}"/>'
        return [part_image(res + "_sh", round(dx * u), round(dy * u), S, S, inner=tr), rotating(res, S, expr)]

    core = [
        centred("cr_chamber"),
        centred("cr_refl", tint=2, inner=breathe(225, 30, 1.2)),
        gyro("ball", 0.07, [
            centred("cr_bloom", tint=2),
            centred("cr_deep", turn(-1), tint=2),
            centred("cr_hot", turn(1), tint=1),
            centred("cr_fil", turn(2, 40), tint=4),
            centred("cr_limb"),
            centred("cr_bloom", tint=1, inner=breathe(120, 45)),
            centred("cr_heart", tint=4),
            centred("cr_heart", alpha=220),
        ]),
        centred("cr_glass"),
    ]

    scene_active = [
        full_image("cr_base", S),
        tinted(full_image("cr_slit", S, breathe(215, 40)), 3),
        full_image("cr_slithot", S, breathe(190, 55)),
        tinted(full_image("cr_enamel", S), 0),
        tinted(full_image("cr_spillplate", S, breathe(70, 30)), 3),
        full_image("cr_hw", S),
        tinted(full_image("cr_vent", S, breathe(200, 55, 2.0)), 3),
        *core,
        centred("cr_spill", tint=1, inner=breathe(215, 40)),
        # battery: dim unlit track, halo, lit core
        ring("#24ffffff", 4.6, 255, "BUTT", end="360"),
        ring(cfg(5), 10.0, 255),
        ring(cfg(3), 4.6, 255),
        ring("#80ffffff", 1.4, 255),
        tinted(full_image("cr_rim", S), 3),
        *hand_pair("cr_hour", hour_expr, 4, 6),
        *hand_pair("cr_min", min_expr, 5, 8),
        part_image("cr_sec", round(4 * u), round(7 * u), S, S, inner=SECOND_GLIDE, alpha=80)
        .replace("<PartImage ", '<PartImage tintColor="#ff000000" ', 1),
        tinted(part_image("cr_secglow", 0, 0, S, S, inner=SECOND_GLIDE, alpha=160), 3),
        tinted(full_image("cr_sec", S, SECOND_GLIDE), 4),
        full_image("cr_hub", S),
    ]
    configs, strings = theme_config(THEMES, label="Core")
    # a sixth colour per theme: the accent at a quarter strength, for the battery ring's halo
    for _, cols in THEMES:
        full = " ".join(argb(x) for x in cols)
        configs = configs.replace(f'colors="{full}"', f'colors="{full} {argb(cols[3], 70)}"')
    scene = "\n    ".join([
        group("active", S, scene_active, "active"),
        group("ambient", S, [
            tinted(full_image("cr_aod_sheen", S), 0),
            full_image("cr_aod_edge", S),
            centred("cr_aod_deep", tint=2),
            centred("cr_aod_hot", tint=1),
            centred("cr_aod_heart", tint=4),
            full_image("cr_aod_hw", S),
            hands(S, "cr_hour_aod", "cr_min_aod"),
            full_image("cr_hub_aod", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("crucible", S, "10:08:32", spec=spec).convert("RGB")
    return spec
