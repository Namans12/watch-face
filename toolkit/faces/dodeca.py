"""Dodeca: a faceted steel digital watch. A matte black rim with twelve star-socket screws holds a
twelve-sided brushed-steel bezel; inside it two tick rings carry a glowing battery ring, and a
layered black display shows running seconds at the top, then day and date, the slanted
seven-segment time, steps and heart rate. The seconds tick, the colon blinks, the ring follows the battery and pulses slowly
at 15 percent or less. Always-on keeps the steel twelve-gon as soft highlights around solid digits."""
import math
import random

from faces.lib import *

NAME = "Dodeca"
CLOCK = "DIGITAL"

K = 4
C = 219.0                       # centre, in design pixels (438)
A_OUT, A_IN, A_LIP = 198.0, 177.0, 172.0   # bezel apothems: outer edge, face/bevel crease, bevel foot
R_LCD = 156.5
R_BATT = 165.0
C15 = math.cos(math.radians(15))

# accent, hot core of the ring
THEMES = [
    ("Red", ["#ff3b34", "#ffb3a6"]),
    ("Amber", ["#ffa114", "#ffe0a0"]),
    ("Ice blue", ["#3fc4ff", "#c4efff"]),
    ("Lime", ["#94e619", "#e4ffb0"]),
]
# brightness of each flat facet, 12 o'clock first; the light stands top-left
FACET = [134, 116, 100, 94, 101, 108, 112, 100, 106, 124, 142, 153]

# time layout (design px)
DW, DH, PITCH, DT = 50, 88, 56, 11.2      # big digit cell, segment thickness
SW, SH, SPITCH, ST = 19, 32, 23, 4.6      # seconds digit, alone in the top panel
COLON_W = 22
TIME_W = PITCH * 4 + COLON_W
TIME_X = round(C - TIME_W / 2)
TIME_Y = round(C - DH / 2)
HH_X = TIME_X
COL_X = HH_X + PITCH * 2
MM_X = COL_X + COLON_W
SS_X = round(C - SPITCH)
SS_Y = round(C - 134 - SH / 2)
DATE_DY = -84

SEGS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd",
        "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}


# ------------------------------------------------------------ small helpers

class Pen:
    """Coordinates in design pixels on a Kx canvas of screen size S."""

    def __init__(self, S):
        self.S, self.u = S, S / 438
        self.N = S * K
        self.s = self.u * K

    def mask(self):
        m = Image.new("L", (self.N, self.N), 0)
        return m, ImageDraw.Draw(m)

    def xy(self, x, y):
        return (x * self.s, y * self.s)

    def pt(self, r, deg):
        x, y = polar(C, C, r, deg)
        return self.xy(x, y)

    def box(self, x0, y0, x1, y1):
        return [x0 * self.s, y0 * self.s, x1 * self.s, y1 * self.s]

    def disc(self, r, cx=C, cy=C):
        m, d = self.mask()
        d.ellipse(self.box(cx - r, cy - r, cx + r, cy + r), fill=255)
        return m

    def ring(self, r0, r1):
        m, d = self.mask()
        d.ellipse(self.box(C - r1, C - r1, C + r1, C + r1), fill=255)
        d.ellipse(self.box(C - r0, C - r0, C + r0, C + r0), fill=0)
        return m

    def poly(self, pts):
        m, d = self.mask()
        d.polygon([self.xy(*p) for p in pts], fill=255)
        return m

    def gon(self, apothem):
        m, d = self.mask()
        d.polygon([self.pt(apothem / C15, 15 + 30 * i) for i in range(12)], fill=255)
        return m


def fill(base, mask, colour, alpha=1.0):
    if alpha != 1.0:
        mask = mask.point(lambda v: int(v * alpha))
    if isinstance(colour, int):
        colour = (colour, colour, colour + 2)
    if not isinstance(colour, Image.Image):
        colour = Image.new("RGB", base.size, colour[:3])
    base.paste(colour, (0, 0), mask)


def shift(m, dx, dy):
    out = Image.new("L", m.size, 0)
    out.paste(m, (round(dx), round(dy)))
    return out


def blur(m, r):
    """Gaussian blur done on a reduced copy, fast at large radii."""
    f = max(1, int(r / 3))
    if f == 1:
        return m.filter(ImageFilter.GaussianBlur(r))
    small = m.reduce(f).filter(ImageFilter.GaussianBlur(r / f))
    return small.resize(m.size, Image.BILINEAR)


def shadow_on(base, mask, dx, dy, r, alpha, within=None):
    sh = blur(shift(mask, dx, dy), r)
    sh = ImageChops.subtract(sh, mask)
    if within is not None:
        sh = ImageChops.multiply(sh, within)
    fill(base, sh, (0, 0, 0), alpha)


def inner_shadow(base, mask, dx, dy, r, alpha):
    """Shadow falling inside a recess from its upper-left wall."""
    sh = blur(shift(ImageChops.invert(mask), dx, dy), r)
    fill(base, ImageChops.multiply(sh, mask), (0, 0, 0), alpha)


def noise(w, h, seed):
    return Image.frombytes("L", (w, h), random.Random(seed).randbytes(w * h))


def grain(base, mask, amount, cell, seed):
    """Blasted-surface speckle: lighter and darker flecks inside mask."""
    n = base.size[0]
    t = noise(n // cell, n // cell, seed).resize((n, n), Image.BICUBIC)
    fill(base, ImageChops.multiply(mask, t.point(lambda v: max(0, v - 128) * 2)), (255, 255, 255), amount)
    fill(base, ImageChops.multiply(mask, t.point(lambda v: max(0, 128 - v) * 2)), (0, 0, 0), amount * 1.6)


def directional(p, deg_light, lo, hi):
    """L image: a linear ramp, hi toward deg_light and lo away from it."""
    g = Image.linear_gradient("L").resize((p.N, p.N)).rotate(180 - deg_light, resample=Image.BILINEAR, fillcolor=0)
    return g.point(lambda v: int(lo + (hi - lo) * v / 255))


def rim_light(base, outer_mask, p, width, raised, hi=0.5, lo=0.75):
    """Bevel on the edge of a shape: lit top-left and dark bottom-right when raised, the reverse when sunk."""
    w = width * p.s
    tl = ImageChops.subtract(outer_mask, shift(outer_mask, w, w))
    br = ImageChops.subtract(outer_mask, shift(outer_mask, -w, -w))
    lit, dark = (tl, br) if raised else (br, tl)
    fill(base, lit.filter(ImageFilter.GaussianBlur(p.s * 0.25)), (215, 217, 222), hi)
    fill(base, dark.filter(ImageFilter.GaussianBlur(p.s * 0.25)), (0, 0, 0), lo)


# ------------------------------------------------------------ outer rim and screws

def screws(base, p):
    for i in range(12):
        deg = i * 30
        cx, cy = polar(C, C, 208.6, deg)
        bore = p.disc(9.1, cx, cy)
        fill(base, bore, 9)
        lip = ImageChops.subtract(p.disc(10.1, cx, cy), bore)
        fill(base, ImageChops.multiply(lip, directional(p, 135, 0, 190)), (200, 202, 208), 0.85)
        fill(base, ImageChops.multiply(lip, directional(p, 315, 0, 255)), (0, 0, 0), 0.8)
        head = p.disc(7.5, cx, cy)
        shadow_on(base, head, 1.1 * p.s, 1.4 * p.s, 1.2 * p.s, 0.9, within=bore)
        # domed head: soft highlight offset to the upper left
        face = Image.new("RGB", base.size, (44, 45, 49))
        hl = blur(p.disc(3.6, cx - 2.4, cy - 2.6), 2.6 * p.s)
        fill(face, hl, (128, 130, 136), 0.85)
        fill(base, head, face)
        rim_light(base, head, p, 0.9, True, 0.6, 0.7)
        # six-lobed socket
        turn = random.Random(40 + i).uniform(0, 1.05)

        def star(ox, oy):
            pts = []
            for k in range(72):
                a = k / 72 * 2 * math.pi
                r = 3.9 + 0.95 * math.cos(6 * a)
                pts.append((cx + ox + r * math.cos(a + turn), cy + oy + r * math.sin(a + turn)))
            return p.poly(pts)
        sock = star(0, 0)
        fill(base, ImageChops.subtract(star(0.7, 0.8), sock), (190, 192, 198), 0.6)
        fill(base, sock, 4)
        inner = ImageChops.multiply(p.disc(2.0, cx + 0.5, cy + 0.6), sock)
        fill(base, inner, 22)


def rim(base, p):
    body = p.ring(196, 219.5)
    fill(base, p.disc(219.5), Image.merge("RGB", [directional(p, 315, v0, v1) for v0, v1 in ((19, 52), (19, 53), (21, 57))]))
    grain(base, body, 0.09, 3, 11)
    # rounded outer lip and a fine highlight where it turns away
    fill(base, ImageChops.multiply(p.ring(216.4, 217.7), directional(p, 315, 0, 255)), (188, 190, 196), 0.7)
    fill(base, p.ring(217.9, 219.5), (6, 6, 7), 0.8)
    fill(base, ImageChops.multiply(p.ring(215.0, 216.4), directional(p, 135, 0, 200)), (0, 0, 0), 0.6)
    screws(base, p)


# ------------------------------------------------------------ the twelve-sided bezel

def brushed(p, deg, value, seed):
    """One facet's steel: fine streaks along its edge and a broad highlight that slides along it."""
    w, h = round(128 * p.s), round(40 * p.s)
    rnd = random.Random(seed)
    lit = math.cos(math.radians(deg - 315))
    # broad soft bands along the length
    band = noise(7, 1, seed + 1).resize((w, h), Image.BICUBIC).point(lambda v: int(128 + (v - 128) * 0.16))
    im = ImageChops.add(Image.new("L", (w, h), value), band, 1.0, -128)
    # streaks: long thin runs at two scales
    for cells, rows, amt in ((8, 40, 9), (30, 62, 7), (150, 70, 3)):
        t = noise(cells, rows, rnd.randrange(1 << 30)).resize((w, h), Image.BICUBIC)
        t = t.point(lambda v: int(128 + (v - 128) * amt / 128))
        im = ImageChops.add(im, t, 1.0, -128)
    hl = Image.new("L", (w, h), 0)
    x = w * (0.5 + rnd.uniform(-0.2, 0.2))
    ImageDraw.Draw(hl).ellipse([x - w * 0.14, -h, x + w * 0.14, 2 * h], fill=int(30 + 22 * max(0, lit)))
    im = ImageChops.add(im, blur(hl, w * 0.08))
    # nearer the outer edge catches a touch more light
    ramp_ = Image.linear_gradient("L").resize((w, h)).point(lambda v: int(128 + (128 - v) * 0.13))
    im = ImageChops.add(im, ramp_, 1.0, -128)
    full = Image.new("L", (p.N, p.N), value)
    cx, cy = p.pt((A_OUT + A_IN) / 2, deg)
    rot = im.rotate(-deg, resample=Image.BICUBIC, expand=True)
    a = Image.new("L", (w, h), 255).rotate(-deg, resample=Image.BICUBIC, expand=True)
    full.paste(rot, (round(cx - rot.width / 2), round(cy - rot.height / 2)), a)
    return Image.merge("RGB", [full.point(lambda v: int(v * 0.985)), full.point(lambda v: int(v * 0.985)), full.point(lambda v: min(255, v + 1))])


def bezel(base, p):
    outer = p.gon(A_OUT)
    # cast shadow on the rim
    shadow_on(base, outer, 3 * p.s, 4.5 * p.s, 3.5 * p.s, 0.85)
    shadow_on(base, outer, 0, 0, 1.2 * p.s, 0.9)

    def quad(deg, a0, a1, grow=0.12):
        return [polar(C, C, a0 / C15, deg - 15 - grow), polar(C, C, a0 / C15, deg + 15 + grow),
                polar(C, C, a1 / C15, deg + 15 + grow), polar(C, C, a1 / C15, deg - 15 - grow)]

    for i in range(12):
        deg = i * 30
        lit = math.cos(math.radians(deg - 315))
        v = FACET[i]
        fill(base, p.poly(quad(deg, A_OUT - 2.8, A_IN)), brushed(p, deg, v, 100 + i))
        # outer chamfer: a crisp bright strip with a hairline on the very edge
        ch = min(246, int(v + 45 + 42 * max(0, lit)))
        fill(base, p.poly(quad(deg, A_OUT, A_OUT - 2.8)), brushed(p, deg, ch, 200 + i))
        fill(base, p.poly(quad(deg, A_OUT - 2.3, A_OUT - 3.3)), (255, 255, 255), 0.22 + 0.22 * max(0, lit))
        fill(base, p.poly(quad(deg, A_OUT, A_OUT - 0.8)), (10, 10, 12), 0.45)
        # inner bevel drops to the dial and faces the other way
        bv = int(46 + 58 * max(0, -lit) + 14 * abs(math.sin(math.radians(deg - 315))))
        fill(base, p.poly(quad(deg, A_IN, A_LIP)), brushed(p, deg, bv, 300 + i))
        fill(base, p.poly(quad(deg, A_IN + 0.9, A_IN - 0.2)), (250, 251, 255), 0.34 + 0.3 * max(0, lit))
        fill(base, p.poly(quad(deg, A_IN - 0.2, A_IN - 1.4)), (0, 0, 0), 0.45)
        fill(base, p.poly(quad(deg, A_LIP + 1.1, A_LIP)), (190, 192, 198), 0.10 + 0.34 * max(0, -lit))

    # seams between neighbouring facets: a ridge, bright on one side and dark on the other
    for i in range(12):
        deg = 15 + 30 * i
        lit = math.cos(math.radians(deg - 315))
        m, d = p.mask()
        d.line([p.pt((A_OUT - 0.4) / C15, deg), p.pt(A_LIP / C15, deg)], fill=255, width=round(1.0 * p.s))
        light_side = -1 if math.sin(math.radians(315 - deg)) < 0 else 1
        nx, ny = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        fill(base, shift(m, nx * light_side * 1.0 * p.s, ny * light_side * 1.0 * p.s), (255, 255, 255), 0.26 + 0.24 * max(0, lit))
        fill(base, m, (14, 14, 16), 0.58)


def slot_pts(deg, length, width, r=(A_OUT - 2.8 + A_IN) / 2, dr=0.0):
    a = math.radians(deg)
    ux, uy = math.sin(a), -math.cos(a)
    tx, ty = -uy, ux
    cx, cy = C + ux * (r + dr), C + uy * (r + dr)
    return [(cx + ux * s * length / 2 + tx * t * width / 2, cy + uy * s * length / 2 + ty * t * width / 2)
            for s, t in ((1, -1), (1, 1), (-1, 1), (-1, -1))]


def hour_slots(base, p):
    """The milled pockets for the hour bars: dark, with a lit lower-right lip."""
    for i in range(12):
        slot = p.poly(slot_pts(i * 30, 13.4, 5.6))
        fill(base, ImageChops.subtract(shift(slot, 0.9 * p.s, 1.0 * p.s), slot), (245, 246, 250), 0.6)
        fill(base, ImageChops.subtract(shift(slot, -0.8 * p.s, -0.9 * p.s), slot), (0, 0, 0), 0.65)
        fill(base, slot, 16)


def hour_bars(p):
    """Greyscale enamel inlays, tinted live."""
    im = Image.new("RGB", (p.N, p.N), (0, 0, 0))
    alpha = Image.new("L", (p.N, p.N), 0)
    for i in range(12):
        bar = p.poly(slot_pts(i * 30, 11.4, 3.8))
        fill(im, bar, (190, 190, 190))
        fill(im, ImageChops.subtract(bar, shift(bar, -0.9 * p.s, -1.0 * p.s)), (255, 255, 255))
        fill(im, ImageChops.subtract(bar, shift(bar, 0.9 * p.s, 1.0 * p.s)), (105, 105, 105))
        alpha = ImageChops.lighter(alpha, bar)
    out = im.convert("RGBA")
    out.putalpha(alpha)
    return down(out, p.S)


# ------------------------------------------------------------ tick rings

def tick_line(d, p, deg, r0, r1, w, v=255):
    d.line([p.pt(r0, deg), p.pt(r1, deg)], fill=v, width=max(1, round(w * p.s)))


def tick_dial(base, p):
    well = p.disc(A_LIP)
    fill(base, ImageChops.multiply(p.gon(A_LIP), ImageChops.invert(well)), 12)
    fill(base, well, Image.merge("RGB", [directional(p, 135, a, b) for a, b in ((15, 30), (15, 30), (17, 33))]))
    inner_shadow(base, p.gon(A_LIP), 2.5 * p.s, 3.5 * p.s, 3 * p.s, 0.75)
    # channel for the battery ring
    fill(base, p.ring(R_BATT - 3.4, R_BATT + 3.4), 9)
    fill(base, ImageChops.multiply(p.ring(R_BATT + 2.8, R_BATT + 3.8), directional(p, 135, 20, 180)), (190, 192, 198), 0.6)
    fill(base, ImageChops.multiply(p.ring(R_BATT - 3.8, R_BATT - 2.8), directional(p, 315, 20, 150)), (190, 192, 198), 0.5)
    light, dl = p.mask()
    major, dm = p.mask()
    for i in range(180):
        deg = i * 2
        if i % 15 == 0:
            continue
        five = i % 5 == 0
        d = dm if five else dl
        tick_line(d, p, deg, 167.7 if five else 168.7, 172.0, 1.25 if five else 1.05)
        tick_line(d, p, deg, 157.4, 162.3 if five else 161.3, 1.25 if five else 1.05)
    for m, v in ((light, (148, 150, 156)), (major, (208, 210, 216))):
        fill(base, shift(m, 0.7 * p.s, 0.8 * p.s), (0, 0, 0), 0.8)
        fill(base, m, v)


def red_marks(p):
    m, d = p.mask()
    for i in range(12):
        tick_line(d, p, i * 30, 167.9, 172.0, 2.4)
        tick_line(d, p, i * 30, 157.6, 162.2, 2.4)
    out = Image.new("RGBA", (p.N, p.N), (255, 255, 255, 0))
    out.putalpha(m)
    return down(out, p.S)


# ------------------------------------------------------------ the display

def at(x, y):
    return (C + x, C + y)


def rounded_path(pts, r, n=8):
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        la, lc = math.dist(a, b), math.dist(c, b)
        ra, rc = min(r, la / 2) / la, min(r, lc / 2) / lc
        p0 = (b[0] + (a[0] - b[0]) * ra, b[1] + (a[1] - b[1]) * ra)
        p1 = (b[0] + (c[0] - b[0]) * rc, b[1] + (c[1] - b[1]) * rc)
        for i in range(n + 1):
            t = i / n
            out.append(tuple((1 - t) ** 2 * p0[k] + 2 * t * (1 - t) * b[k] + t * t * p1[k] for k in (0, 1)))
    out.append(pts[-1])
    return out


def panel(base, p, pts, glass, top, bottom):
    """A raised plate clipped to the display, with a bevel and a cast shadow."""
    m = ImageChops.multiply(p.poly([at(*q) for q in rounded_path(pts, 8)]), glass)
    shadow_on(base, m, 1.5 * p.s, 3.5 * p.s, 2.6 * p.s, 0.95, within=glass)
    y0, y1 = min(q[1] for q in pts), max(q[1] for q in pts)
    col = vgrad(p.N, p.N, round((C + y0) * p.s), round((C + y1) * p.s), top, bottom)
    fill(base, m, col)
    grain(base, m, 0.05, 3, 21)
    rim_light(base, m, p, 1.5, True, 0.30, 0.55)


def rail(base, p, pts, glass):
    path = [p.xy(*at(*q)) for q in rounded_path(pts, 10)]
    m, d = p.mask()
    d.line(path, fill=255, width=round(5.0 * p.s), joint="curve")
    m = ImageChops.multiply(m, glass)
    shadow_on(base, m, 1.5 * p.s, 3.5 * p.s, 2.2 * p.s, 1.0, within=glass)
    fill(base, m, 48)
    rim_light(base, m, p, 1.4, True, 0.42, 0.55)


def display(base, p):
    # the machined wall around the window
    wall = p.disc(R_LCD + 2.4)
    shadow_on(base, wall, 0, 0, 1.4 * p.s, 0.7)
    fill(base, wall, Image.merge("RGB", [directional(p, 135, a, b) for a, b in ((24, 96), (24, 97), (27, 102))]))
    fill(base, ImageChops.multiply(p.ring(R_LCD + 1.6, R_LCD + 2.4), directional(p, 315, 0, 200)), (200, 202, 208), 0.45)
    glass = p.disc(R_LCD)
    fill(base, glass, (13, 13, 15))
    grain(base, glass, 0.025, 3, 31)

    panel(base, p, [(-112, -170), (-83, -139), (-58, -115), (58, -115), (83, -139), (112, -170)], glass, "#2c2c30", "#1b1b1e")
    panel(base, p, [(-108, 170), (-82, 146), (-58, 124), (58, 124), (82, 146), (108, 170)], glass, "#202023", "#151518")
    # sunk floor below the lower rail
    low = ImageChops.multiply(p.poly([at(*q) for q in rounded_path([(-145, 101), (-101, 57), (101, 57), (145, 101), (60, 119), (-60, 119)], 10)]), glass)
    fill(base, blur(low, 4 * p.s), (30, 30, 34), 0.35)
    rail(base, p, [(-148, -103), (-102, -57), (102, -57), (148, -103)], glass)
    rail(base, p, [(-148, 103), (-102, 57), (102, 57), (148, 103)], glass)
    # fine engraved divider between the two readings
    for dx, v, a in ((0.0, (0, 0, 0), 0.9), (1.1, (120, 122, 128), 0.55)):
        m, d = p.mask()
        d.line([p.xy(*at(dx, 72)), p.xy(*at(dx, 110))], fill=255, width=round(1.1 * p.s))
        fill(base, m, v, a)
    inner_shadow(base, glass, 3 * p.s, 5 * p.s, 4.5 * p.s, 0.85)


def background(S):
    p = Pen(S)
    base = Image.new("RGB", (p.N, p.N), (0, 0, 0))
    rim(base, p)
    bezel(base, p)
    hour_slots(base, p)
    tick_dial(base, p)
    display(base, p)
    # one faint glaze across the upper left of the crystal
    sheen = blur(p.disc(92, C - 80, C - 98), 30 * p.s)
    fill(base, ImageChops.multiply(sheen, p.disc(R_LCD)), (190, 200, 215), 0.035)
    return down(base, S).convert("RGBA")


# ------------------------------------------------------------ always-on steel

def aod_bezel(bg, S):
    """The lit twelve-gon with the lights turned down: the brushed faces glow only where the top-left
    light and its lower-right bounce fall. The other two sides fade to black, with no constant line."""
    p = Pen(S)
    ring = down(ImageChops.subtract(p.gon(A_OUT), p.gon(A_LIP)), S)
    chamfer = down(ImageChops.subtract(p.gon(A_OUT), p.gon(A_OUT - 3.4)), S)

    def sweep(f):
        small = Image.new("L", (110, 110), 0)
        px = small.load()
        for y in range(110):
            for x in range(110):
                a = math.atan2(x - 54.5, 54.5 - y)
                key = max(0.0, math.cos(a - math.radians(315)))
                back = max(0.0, math.cos(a - math.radians(135)))
                px[x, y] = round(255 * min(1.0, f(key, back)))
        light = small.resize((S, S), Image.BICUBIC)
        return Image.merge("RGB", [light] * 3)

    faces = lights_down(bg, level=0.92, black=0.27, sat=0.6).convert("RGB")
    faces = ImageChops.multiply(faces, sweep(lambda key, back: 0.04 + 0.96 * key ** 5 + 0.62 * back ** 7))
    edge = lights_down(bg, level=0.85, black=0.3, sat=0.6).convert("RGB")
    edge = ImageChops.multiply(edge, sweep(lambda key, back: 0.02 + 0.98 * key ** 2 + 0.62 * back ** 3))
    out = Image.composite(ImageChops.lighter(faces, edge), faces, chamfer)
    # the faint remainder goes to true black
    out = out.point([max(0, min(255, round((v - 14) * 1.2))) for v in range(256)] * 3).convert("RGBA")
    out.putalpha(ring)
    return out


def ink_shift(images, S, first):
    """Whole pixels to move HH:MM so its visible ink, not its cells, sits on the centre line."""
    def box(ch):
        return images[f"dd_big_{ord(ch):x}"].getchannel("A").point(lambda v: 255 if v > 120 else 0).getbbox()
    left = round(HH_X * S / 438) + box(first)[0]
    right = round(MM_X * S / 438) + round(PITCH * S / 438) + box("0")[2]
    return round((S - left - right) / 2)


# the hour starts with a narrow "1" (10 to 19)
HOUR = "([IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12])"
LEADS_ONE = f"{HOUR} >= 10 && {HOUR} < 20"


def centred(S, name, children, plain, one):
    return (f'<Group name="{name}" x="{plain}" y="0" width="{S}" height="{S}">'
            f'<Transform target="x" value="{xml_escape(f"({LEADS_ONE}) ? {one} : {plain}")}"/>' + "".join(children) + "</Group>")


# ------------------------------------------------------------ seven-segment digits

def segment_mask(ch_segs, w, h, t, u, slant=0.105):
    """L mask (w*u x h*u) of the given segments, slanted forward, mitred with even gaps."""
    k = K * u
    lean = slant * h
    pad = max(1.0, w * 0.05)
    bw = w - lean - 2 * pad              # upright body width
    g = max(0.55, t * 0.11)
    W, H = round(w * u) * K, round(h * u) * K
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    mid = h / 2

    def P(pts):
        d.polygon([((x + pad) * k, y * k) for x, y in pts], fill=255)
    segs = {
        "a": [(g, 0), (bw - g, 0), (bw - t - g, t), (t + g, t)],
        "d": [(t + g, h - t), (bw - t - g, h - t), (bw - g, h), (g, h)],
        "f": [(0, g), (t, t + g), (t, mid - t / 2 - g), (t / 2, mid - g), (0, mid - t / 2 - g)],
        "b": [(bw, g), (bw, mid - t / 2 - g), (bw - t / 2, mid - g), (bw - t, mid - t / 2 - g), (bw - t, t + g)],
        "e": [(0, mid + t / 2 + g), (t / 2, mid + g), (t, mid + t / 2 + g), (t, h - t - g), (0, h - g)],
        "c": [(bw, mid + t / 2 + g), (bw, h - g), (bw - t, h - t - g), (bw - t, mid + t / 2 + g), (bw - t / 2, mid + g)],
        "g": [(t / 2 + g, mid), (t + g, mid - t / 2), (bw - t - g, mid - t / 2), (bw - t / 2 - g, mid),
              (bw - t - g, mid + t / 2), (t + g, mid + t / 2)],
    }
    for s in ch_segs:
        P(segs[s])
    clip = Image.new("L", (W, H), 0)
    ImageDraw.Draw(clip).rounded_rectangle([pad * k, 0, (pad + bw) * k - 1, H - 1], radius=t * 0.8 * k, fill=255)
    m = ImageChops.multiply(m, clip)
    return m.transform((W, H), Image.AFFINE, (1, slant, -slant * H, 0, 1, 0), resample=Image.BICUBIC)


def digit_image(ch, w, h, t, u, colour):
    m = segment_mask(SEGS[ch], w, h, t, u).resize((round(w * u), round(h * u)), Image.LANCZOS)
    out = Image.new("RGBA", m.size, hexrgb(colour) + (0,))
    out.putalpha(m)
    return out


def glyph_font(name, images, table):
    rows, height = [], 0
    for ch, im in table.items():
        key = f"{name}_{ord(ch):x}"
        images[key] = im
        height = im.height
        rows.append(f'<Character name="{xml_escape(ch)}" resource="{key}" width="{im.width}" height="{im.height}"/>')
    return f'<BitmapFont name="{name}">' + "".join(rows) + "</BitmapFont>", height


def colon_image(u, t, colour):
    w, h = round(COLON_W * u), round(DH * u)
    m = Image.new("L", (w * K, h * K), 0)
    d = ImageDraw.Draw(m)
    k = K * u
    for cy in (DH * 0.29, DH * 0.71):
        x = COLON_W / 2 + (DH / 2 - cy) * 0.105
        d.polygon([((x + dx + (-dy) * 0.105) * k, (cy + dy) * k)
                   for dx, dy in ((-t / 2, -t / 2), (t / 2, -t / 2), (t / 2, t / 2), (-t / 2, t / 2))], fill=255)
    out = Image.new("RGBA", (w, h), hexrgb(colour) + (0,))
    out.putalpha(m.resize((w, h), Image.LANCZOS))
    return out


def ghosts(S):
    """The unlit segments: HH:MM without the hour's first cell, that cell on its own, and the seconds."""
    u = S / 438
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    big = cell(digit_image("8", DW, DH, DT, u, "#29292d"), PITCH, u)
    small = cell(digit_image("8", SW, SH, ST, u, "#29292d"), SPITCH, u)
    for x in (HH_X + PITCH, MM_X, MM_X + PITCH):
        out.alpha_composite(big, (round(x * u), round(TIME_Y * u)))
    secs = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    for x in (SS_X, SS_X + SPITCH):
        secs.alpha_composite(small, (round(x * u), round(SS_Y * u)))
    return out, big, secs


def cell(im, pitch, u):
    """Centre a digit in its fixed-advance cell."""
    out = Image.new("RGBA", (round(pitch * u), im.height), (255, 255, 255, 0))
    out.alpha_composite(im, ((out.width - im.width) // 2, 0))
    return out


# ------------------------------------------------------------ condensed squared lettering

# strokes on a unit square (x right, y down)
GLYPHS = {
    "0": [[(.5, 0), (1, 0), (1, 1), (0, 1), (0, 0), (.6, 0)]],
    "1": [[(.12, .2), (.62, 0), (.62, 1)]],
    "2": [[(0, .22), (0, 0), (1, 0), (1, .48), (0, .82), (0, 1), (1, 1)]],
    "3": [[(0, 0), (1, 0), (1, .48), (.3, .48)], [(1, .48), (1, 1), (0, 1)]],
    "4": [[(.72, 1), (.72, 0), (0, .7), (1, .7)]],
    "5": [[(1, 0), (0, 0), (0, .45), (1, .45), (1, 1), (0, 1), (0, .8)]],
    "6": [[(1, .14), (1, 0), (0, 0), (0, 1), (1, 1), (1, .48), (0, .48)]],
    "7": [[(0, 0), (1, 0), (1, .18), (.35, 1)]],
    # a narrower upper bowl and a clear waist, so 8 is never taken for 0
    "8": [[(.5, 0), (.9, 0), (.9, .46), (.1, .46), (.1, 0), (.5, 0)], [(.5, .46), (1, .46), (1, 1), (0, 1), (0, .46), (.5, .46)]],
    "9": [[(1, .52), (0, .52), (0, 0), (1, 0), (1, 1), (0, 1), (0, .86)]],
    "A": [[(0, 1), (0, .3), (.3, 0), (.7, 0), (1, .3), (1, 1)], [(0, .62), (1, .62)]],
    "B": [[(0, .47), (.9, .47), (.9, 0), (0, 0), (0, 1), (1, 1), (1, .47), (.9, .47)]],
    "C": [[(1, .2), (1, 0), (0, 0), (0, 1), (1, 1), (1, .8)]],
    "D": [[(0, 0), (.75, 0), (1, .2), (1, .8), (.75, 1), (0, 1), (0, 0), (.5, 0)]],
    "E": [[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, .48), (.85, .48)]],
    "F": [[(1, 0), (0, 0), (0, 1)], [(0, .48), (.85, .48)]],
    "G": [[(1, .2), (1, 0), (0, 0), (0, 1), (1, 1), (1, .55), (.5, .55)]],
    "H": [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .48), (1, .48)]],
    "I": [[(.5, 0), (.5, 1)]],
    "J": [[(1, 0), (1, 1), (0, 1), (0, .72)]],
    "K": [[(0, 0), (0, 1)], [(1, 0), (.05, .56)], [(.35, .4), (1, 1)]],
    "L": [[(0, 0), (0, 1), (1, 1)]],
    "M": [[(0, 1), (0, 0), (.5, .46), (1, 0), (1, 1)]],
    "N": [[(0, 1), (0, 0), (1, 1), (1, 0)]],
    "O": [[(.5, 0), (1, 0), (1, 1), (0, 1), (0, 0), (.6, 0)]],
    "P": [[(0, 1), (0, 0), (1, 0), (1, .54), (0, .54)]],
    "Q": [[(.5, 0), (1, 0), (1, 1), (0, 1), (0, 0), (.6, 0)], [(.55, .65), (1, 1)]],
    "R": [[(0, 1), (0, 0), (1, 0), (1, .52), (0, .52)], [(.55, .52), (1, .8), (1, 1)]],
    "S": [[(1, .17), (1, 0), (0, 0), (0, .47), (1, .47), (1, 1), (0, 1), (0, .83)]],
    "T": [[(0, 0), (1, 0)], [(.5, 0), (.5, 1)]],
    "U": [[(0, 0), (0, 1), (1, 1), (1, 0)]],
    "V": [[(0, 0), (.5, 1), (1, 0)]],
    "W": [[(0, 0), (.14, 1), (.5, .45), (.86, 1), (1, 0)]],
    "X": [[(0, 0), (1, 1)], [(1, 0), (0, 1)]],
    "Y": [[(0, 0), (.5, .5), (1, 0)], [(.5, .5), (.5, 1)]],
    "Z": [[(0, 0), (1, 0), (0, 1), (1, 1)]],
    "-": [[(0, .5), (1, .5)]],
    " ": [],
}
WIDTHS = {"I": 0.17, "1": 0.44, " ": 0.36, "M": 0.68, "W": 0.78, "-": 0.36, "J": 0.46}


def letter(ch, cap, u, colour="#ffffff"):
    """One condensed glyph as an RGBA image; cap height `cap` design px, 2 px clear above and below."""
    t = cap * 0.155
    w = max(t, cap * WIDTHS.get(ch, 0.52))
    side = cap * 0.075
    iw, ih = round((w + 2 * side) * u), round((cap + 4) * u)
    k = K * u
    m = Image.new("L", (iw * K, ih * K), 0)
    d = ImageDraw.Draw(m)
    x0, y0 = (iw / u - w) / 2 + t / 2, 2 + t / 2
    sx, sy = max(0.0, w - t), cap - t
    for stroke in GLYPHS[ch]:
        pts = [(x0 + x * sx if w > t else x0, y0 + y * sy) for x, y in stroke]
        path = rounded_path(pts, cap * 0.17) if len(pts) > 2 else pts
        d.line([(x * k, y * k) for x, y in path], fill=255, width=round(t * k), joint="curve")
        for (x, y), (nx, ny) in ((pts[0], pts[1]), (pts[-1], pts[-2])):
            if abs(x - nx) < 0.01 or abs(y - ny) < 0.01:      # square end on straight terminals
                d.rectangle([(x - t / 2) * k, (y - t / 2) * k, (x + t / 2) * k, (y + t / 2) * k], fill=255)
            else:
                d.ellipse([(x - t / 2) * k, (y - t / 2) * k, (x + t / 2) * k, (y + t / 2) * k], fill=255)
    d.rectangle([0, 0, iw * K, round(2 * k) - 1], fill=0)
    d.rectangle([0, round((2 + cap) * k), iw * K, ih * K], fill=0)
    out = Image.new("RGBA", (iw, ih), hexrgb(colour) + (0,))
    out.putalpha(m.resize((iw, ih), Image.LANCZOS))
    return out


def letter_font(name, images, cap, u, chars, colour="#ffffff"):
    table = {ch: letter(ch.upper(), cap, u, colour) for ch in chars}
    return glyph_font(name, images, table)


def word(s, cap, u, colour="#ffffff"):
    gl = [letter(ch.upper(), cap, u, colour) for ch in s]
    out = Image.new("RGBA", (sum(g.width for g in gl), gl[0].height), (0, 0, 0, 0))
    x = 0
    for g in gl:
        out.alpha_composite(g, (x, 0))
        x += g.width
    return out


# ------------------------------------------------------------ icons

def icon(u, kind):
    n = round(19 * u)
    k = 8 * n / 19
    m = Image.new("L", (n * 8, n * 8), 0)
    d = ImageDraw.Draw(m)

    def E(*v, **kw):
        d.ellipse([x * k for x in v], fill=255)
    if kind == "heart":
        E(1, 2.4, 10.4, 11.8)
        E(8.6, 2.4, 18, 11.8)
        d.polygon([(x * k, y * k) for x, y in ((2.2, 10), (9.5, 7), (16.8, 10), (9.5, 17.6))], fill=255)
    else:   # two shoe prints, stepping apart
        for cx, cy, turn in ((5.2, 7.6, -14), (13.8, 11.4, 14)):
            ca, sa = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            for ox, oy, rx, ry in ((0, -2.2, 3.3, 4.6), (0, 5.4, 2.4, 2.2)):
                d.polygon([((cx + rx * math.cos(t / 20 * math.pi) * ca - (oy + ry * math.sin(t / 20 * math.pi)) * sa) * k,
                            (cy + rx * math.cos(t / 20 * math.pi) * sa + (oy + ry * math.sin(t / 20 * math.pi)) * ca) * k)
                           for t in range(40)], fill=255)
    out = Image.new("RGBA", (n, n), (255, 255, 255, 0))
    out.putalpha(m.resize((n, n), Image.LANCZOS))
    return out


# ------------------------------------------------------------ live elements

def build(S):
    u = S / 438
    c = round(S / 2)
    accent, core = cfg(0), cfg(1)
    images, fonts = {}, []

    def px(v):
        return round(v * u)

    images["dd_bg"] = background(S)
    p = Pen(S)
    images["dd_bars"] = hour_bars(p)
    images["dd_marks"] = red_marks(p)
    images["dd_ghost"], images["dd_ghost1"], images["dd_ghosts"] = ghosts(S)
    images["dd_colon"] = colon_image(u, 9.8, "#f7f8fa")
    images["dd_acolon"] = colon_image(u, 9.8, "#b4b8c1")
    images["dd_steps"] = icon(u, "steps")
    images["dd_heart"] = icon(u, "heart")

    def add(res):
        fonts.append(res[0])
        return res[1]

    def digits(name, w, h, t, pitch, colour):
        return add(glyph_font(name, images, {ch: cell(digit_image(ch, w, h, t, u, colour), pitch, u) for ch in SEGS}))

    hb = digits("dd_big", DW, DH, DT, PITCH, "#f7f8fa")
    hs = digits("dd_sec", SW, SH, ST, SPITCH, "#c6c9d1")
    ha = digits("dd_aod", DW, DH, DT, PITCH, "#b4b8c1")
    alpha = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    hd = add(letter_font("dd_date", images, 29, u, "0123456789 -" + alpha, "#f4f5f7"))
    hv = add(letter_font("dd_val", images, 26, u, "0123456789-", "#eceef2"))
    had = add(letter_font("dd_adate", images, 29, u, "0123456789 -" + alpha, "#878b94"))

    def img(res, x, y, inner="", tint=None, w=None, h=None):
        im = images[res]
        t = f' tintColor="{tint}"' if tint else ""
        return (f'<PartImage x="{x}" y="{y}" width="{w or im.width}" height="{h or im.height}" pivotX="0.5" pivotY="0.5"{t}>'
                f'{inner}<Image resource="{res}"/></PartImage>')

    def clock(fmt, x, y, w, h, family):
        return time_text(fmt, x, y, w, h, family, h)

    def time_block(family, h):
        return [clock("hh", px(HH_X), px(TIME_Y), 2 * px(PITCH), h, family),
                clock("mm", px(MM_X), px(TIME_Y), 2 * px(PITCH), h, family)]

    def line(cx, cy, w, h, template, params, family):
        ps = "".join(f'<Parameter expression="{xml_escape(e)}"/>' for e in params)
        return (f'<PartText x="{round(cx - w / 2)}" y="{round(cy - h / 2)}" width="{round(w)}" height="{h}">'
                f'<Text align="CENTER"><BitmapFont family="{family}" size="{h}" color="#ffffffff">'
                f'<Template>{xml_escape(template)}{ps}</Template></BitmapFont></Text></PartText>')

    def date_line(h, family):
        return line(c, c + DATE_DY * u, px(230), h, "%s  %d %s", ["[DAY_OF_WEEK_S]", "[DAY]", "[MONTH_S]"], family)

    date = date_line(hd, "dd_date")

    time_dx = [ink_shift(images, S, d_) for d_ in "01"]          # the same lit and always-on

    # battery ring
    r = px(R_BATT)
    end = "360 * clamp([BATTERY_PERCENT], 0, 100) / 100"

    def band(colour, th, cap="ROUND"):
        return (f'<PartDraw x="0" y="0" width="{S}" height="{S}">'
                f'<Arc centerX="{c}" centerY="{c}" width="{2 * r}" height="{2 * r}" startAngle="0" endAngle="0">'
                f'<Transform target="endAngle" value="{xml_escape(end)}"/>'
                f'<Stroke color="{colour}" thickness="{th * u:.1f}" cap="{cap}"/></Arc></PartDraw>')

    soft, mid = cfg(2), cfg(3)

    track = (f'<PartDraw x="0" y="0" width="{S}" height="{S}"><Ellipse x="{c - r}" y="{c - r}" width="{2 * r}" height="{2 * r}">'
             f'<Stroke color="#ff47494f" thickness="{2.8 * u:.1f}"/></Ellipse></PartDraw>')
    glow_ring = band(soft, 11, "BUTT") + band(mid, 7.6, "BUTT") + band(accent, 4.6) + band(core, 1.6)
    pulse = (f'<Condition><Expressions><Expression name="low">[BATTERY_PERCENT] &lt;= 15</Expression></Expressions>'
             f'<Compare expression="low"><Group name="low_pulse" x="0" y="0" width="{S}" height="{S}">'
             f'<Transform target="alpha" value="255 * abs(([SECOND_MILLISECOND] % 3) / 1.5 - 1)">'
             f'<Animation duration="0.1" interpolation="LINEAR" fps="30"/></Transform>'
             f'{band(soft, 16, "BUTT")}{band(mid, 10, "BUTT")}</Group></Compare></Condition>')

    blink = ('<Transform target="alpha" value="([SECOND_MILLISECOND] % 1) &lt; 0.5 ? 255 : 70"/>')

    steps_x, heart_x = c - 52 * u, c + 52 * u
    iy, vy = c + 74 * u, c + 100 * u
    heart = ('<Condition><Expressions><Expression name="hr">[HEART_RATE] &gt; 0</Expression></Expressions>'
             f'<Compare expression="hr">{line(heart_x, vy, px(86), hv, "%d", ["[HEART_RATE]"], "dd_val")}</Compare>'
             f'<Default>{line(heart_x, vy, px(86), hv, "--", [], "dd_val")}</Default></Condition>')
    ic = images["dd_steps"].width

    active = [
        img("dd_bg", 0, 0),
        img("dd_bars", 0, 0, tint=accent),
        img("dd_marks", 0, 0, tint=accent),
        track,
        glow_ring,
        pulse,
        img("dd_ghosts", 0, 0),
        clock("ss", px(SS_X), px(SS_Y), 2 * px(SPITCH), hs, "dd_sec"),
        centred(S, "lit_time", [
            img("dd_ghost", 0, 0),
            img("dd_ghost1", px(HH_X), px(TIME_Y), inner=f'<Transform target="alpha" value="{xml_escape(f"({LEADS_ONE}) ? 0 : 255")}"/>'),
            *time_block("dd_big", hb),
            img("dd_colon", px(COL_X), px(TIME_Y), inner=blink),
        ], *time_dx),
        date,
        img("dd_steps", round(steps_x - ic / 2), round(iy - ic / 2), tint=accent),
        img("dd_heart", round(heart_x - ic / 2), round(iy - ic / 2), tint=accent),
        line(steps_x, vy, px(86), hv, "%d", ["[STEP_COUNT]"], "dd_val"),
        heart,
    ]

    # always-on: the same steel twelve-gon turned down, its accent bars, the date and solid digits
    images["dd_asteel"] = aod_bezel(images["dd_bg"], S)
    images["dd_abars"] = lights_down(images["dd_bars"], level=0.82, black=0.0, sat=1.0)
    ambient = [
        img("dd_asteel", 0, 0),
        img("dd_abars", 0, 0, tint=accent),
        date_line(had, "dd_adate"),
        centred(S, "aod_time", [*time_block("dd_aod", ha), img("dd_acolon", px(COL_X), px(TIME_Y))], *time_dx),
    ]

    configs, strings = theme_config(THEMES)
    for _, (a_, _core) in THEMES:      # two more entries per option: the same accent, translucent, for the halo
        configs = configs.replace(f'colors="{argb(a_)} {argb(_core)}"', f'colors="{argb(a_)} {argb(_core)} {argb(a_, 30)} {argb(a_, 72)}"')

    # picker thumbnail: the static art with a sample reading
    pv = images["dd_bg"].copy()
    red = hexrgb(THEMES[0][1][0])
    for key in ("dd_bars", "dd_marks"):
        pv.alpha_composite(tint(images[key].getchannel("A"), ImageChops.multiply(images[key].convert("RGB"), Image.new("RGB", (S, S), red))))
    ring_layer, rd = canvas(S, 3)
    rd.arc([(c - r - 2 * u) * 3, (c - r - 2 * u) * 3, (c + r + 2 * u) * 3, (c + r + 2 * u) * 3], -90, 180, fill=red + (255,), width=round(4.8 * u * 3))
    pv.alpha_composite(glow(down(ring_layer, S), 3 * u, 0.8))
    pv.alpha_composite(images["dd_ghosts"])
    pv.paste(images["dd_ghost"], (time_dx[1], 0), images["dd_ghost"])   # the sample "10" starts with a 1
    for text_, x, y, pitch, fam in (("10", HH_X, TIME_Y, PITCH, "dd_big"), ("08", MM_X, TIME_Y, PITCH, "dd_big"),
                                  ("32", SS_X, SS_Y, SPITCH, "dd_sec")):
        for n, ch in enumerate(text_):
            pv.alpha_composite(images[f"{fam}_{ord(ch):x}"], ((time_dx[1] if fam == "dd_big" else 0) + px(x) + n * px(pitch), px(y)))
    pv.alpha_composite(images["dd_colon"], (px(COL_X) + time_dx[1], px(TIME_Y)))
    w = word("FRI  25 DEC", 29, u)
    pv.alpha_composite(w, (round(c - w.width / 2), round(c + DATE_DY * u - w.height / 2)))
    for key, x in (("dd_steps", steps_x), ("dd_heart", heart_x)):
        pv.alpha_composite(tint(images[key].getchannel("A"), red), (round(x - ic / 2), round(iy - ic / 2)))
        w = word("6214" if key == "dd_steps" else "72", 26, u)
        pv.alpha_composite(w, (round(x - w.width / 2), round(vy - w.height / 2)))

    return {
        "images": images,
        "scene": group("active", S, active, mode="active") + group("ambient", S, ambient, mode="ambient"),
        "preview": pv.convert("RGB"),
        "bitmap_fonts": "".join(fonts),
        "configs": configs,
        "strings": strings,
    }
