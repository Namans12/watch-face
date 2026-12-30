"""Neon: a bent-glass sign on an old painted brick wall at night. The time is four glass tubes with a
white-hot core, coloured gas glow, electrode caps, lead wires and standoff clips; the date is a smaller
tube sign under a crescent, the battery five short tubes. The light that falls on the wall breathes
slowly. Always-on is the same sign turned low:
solid tubes of coloured gas with a short glow, and a faint spill of colour on the nearest bricks."""
import math

from faces.lib import *

NAME = "Neon"
CLOCK = "DIGITAL"

# gas of the time, gas of the trimmings
THEMES = [
    ("Pink and blue", ["#ff2590", "#1fa8ff"]),
    ("Amber", ["#ff7a0a", "#ffb325"]),
    ("Green", ["#14e86a", "#12d6c4"]),
]

K = 4
DW, DH = 66, 130            # tube centre-line box of a time digit (438 px units)
PAD = 30
GAP = 19
TIME_Y = 154
PITCH = DW + GAP
X0 = (438 - (4 * DW + 2 * GAP + 2 * 17 + 14)) // 2
DIGIT_X = [X0, X0 + PITCH, X0 + 2 * DW + GAP + 48, X0 + 3 * DW + 2 * GAP + 48]
COLON_X = X0 + 2 * DW + GAP + 24
H12 = "[HOUR_1_12]"
ONE_IN = 7                  # how far the "1" stands to the right in its cell
H24 = "([IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12])"


# ---------------------------------------------------------------- tube paths (unit box, y down)

def A(cx, cy, rx, ry, a0, a1, n=28):
    """Elliptic arc, degrees clockwise from 12 o'clock."""
    return [(cx + rx * math.sin(math.radians(a0 + (a1 - a0) * i / n)),
             cy - ry * math.cos(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


DIGITS = {
    "0": [A(.5, .27, .5, .27, -62, 90) + A(.5, .73, .5, .27, 90, 270) + [(0, .36)]],
    "1": [[(.2, .19), (.6, 0), (.6, 1)]],
    "2": [A(.5, .27, .49, .27, -82, 112) + [(.02, 1), (1, 1)]],
    "3": [A(.48, .245, .46, .245, -74, 180) + [(.34, .49)], [(.34, .49)] + A(.48, .745, .5, .255, 0, 254)],
    "4": [[(.66, 0), (0, .69), (1, .69)], [(.72, .42), (.72, 1)]],
    "5": [[(.93, 0), (.13, 0), (.08, .47)] + A(.48, .69, .51, .31, -46, 232)],
    "6": [[(.82, .02), (.6, .0), (.34, .1), (.12, .33), (.01, .68)] + A(.5, .71, .49, .29, 270, -48)],
    "7": [[(.0, .0), (.98, .0), (.34, 1)]],
    "8": [A(.5, .745, .5, .255, 198, 318) + [(.5, .49)] + A(.5, .245, .43, .245, 134, -134)
          + [(.5, .49)] + A(.5, .745, .5, .255, 42, 162)],
    "9": [[(.18, .98), (.4, 1), (.66, .9), (.88, .67), (.99, .32)] + A(.5, .29, .49, .29, 90, -228)],
}

# letters on a 1 x 1.0 box (drawn narrow)
LETTERS = {
    "A": [[(0, 1), (.5, 0), (1, 1)], [(.2, .64), (.8, .64)]],
    "B": [[(0, 0), (0, 1), (.55, 1)] + A(.55, .75, .45, .25, 180, 0, 14) + [(0, .5)], [(0, 0), (.52, 0)] + A(.52, .25, .4, .25, 0, 180, 14)],
    "C": [A(.55, .5, .55, .5, 48, -0) + A(.55, .5, .55, .5, 0, -228)],
    "D": [[(0, 1), (0, 0), (.4, 0)] + A(.4, .5, .6, .5, 0, 180, 20) + [(.16, 1)]],
    "E": [[(1, 0), (0, 0), (0, 1), (1, 1)], [(.12, .5), (.78, .5)]],
    "F": [[(1, 0), (0, 0), (0, 1)], [(.12, .5), (.78, .5)]],
    "G": [A(.53, .5, .53, .5, 50, -270) + [(.6, .5)]],
    "H": [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(.16, .5), (.84, .5)]],
    "I": [[(.5, 0), (.5, 1)]],
    "J": [[(.9, 0)] + A(.48, .7, .42, .3, 90, 262, 16)],
    "L": [[(0, 0), (0, 1), (.95, 1)]],
    "M": [[(0, 1), (.04, 0), (.5, .58), (.96, 0), (1, 1)]],
    "N": [[(0, 1), (0, 0), (1, 1), (1, 0)]],
    "O": [A(.5, .5, .5, .5, -35, 305)],
    "P": [[(0, 1), (0, 0), (.55, 0)] + A(.55, .27, .45, .27, 0, 180, 14) + [(.14, .54)]],
    "R": [[(0, 1), (0, 0), (.55, 0)] + A(.55, .27, .45, .27, 0, 180, 14) + [(.14, .54)], [(.48, .54), (1, 1)]],
    "S": [A(.5, .25, .48, .25, 62, -180, 20) + A(.5, .75, .5, .25, 0, 242, 20)],
    "T": [[(0, 0), (1, 0)], [(.5, .14), (.5, 1)]],
    "U": [[(0, 0)] + A(.5, .66, .5, .34, 270, 90, 18) + [(1, 0)]],
    "V": [[(0, 0), (.5, 1), (1, 0)]],
    "W": [[(0, 0), (.2, 1), (.5, .36), (.8, 1), (1, 0)]],
    "Y": [[(0, 0), (.5, .5), (1, 0)], [(.5, .5), (.5, 1)]],
}


def fillet(pts, r):
    """Round the corners of a polyline: a glass bender cannot make a sharp one."""
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        la, lc = math.dist(a, b), math.dist(b, c)
        if la < 1e-6 or lc < 1e-6:
            continue
        t = min(r, la * .48)
        u = min(r, lc * .48)
        p = (b[0] + (a[0] - b[0]) * t / la, b[1] + (a[1] - b[1]) * t / la)
        q = (b[0] + (c[0] - b[0]) * u / lc, b[1] + (c[1] - b[1]) * u / lc)
        for i in range(9):
            v = i / 8
            out.append(tuple((1 - v) ** 2 * p[j] + 2 * v * (1 - v) * b[j] + v * v * q[j] for j in (0, 1)))
    out.append(pts[-1])
    return out


def stroke(mask, pts, width, fill=255):
    """Polyline with round joins and ends, pts already in mask pixels."""
    d = ImageDraw.Draw(mask)
    r = width / 2
    d.line(pts, fill=fill, width=max(1, int(round(width))), joint="curve")
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def place(paths, x, y, w, h, radius):
    return [fillet([(x + px * w, y + py * h) for px, py in p], radius) for p in paths]


def closed_end(paths, p):
    """True where an end butts onto another tube (no electrode there)."""
    n = 0
    for q in paths:
        n += sum(1 for v in q if math.dist(v, p) < 1.0)
    return n > 1


def along(pts, t):
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    left = sum(seg) * t
    for (a, b), l in zip(zip(pts, pts[1:]), seg):
        if left <= l and l > 0:
            u = left / l
            d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
            return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u), d
        left -= l
    return pts[-1], (1, 0)


def tube(size, paths, width, s, halo=1.0, caps=True, clips=(), spread=1.0):
    """(gas, glass) images of one bent tube. paths are in 438 units on a canvas of `size` 438-units.
    gas is greyscale and tinted with the chosen colour; glass (core, highlight, hardware) is not."""
    W, H = round(size[0] * s), round(size[1] * s)
    k = K * s
    P = [[(x * k, y * k) for x, y in p] for p in paths]
    big = (W * K, H * K)

    def mask(wd):
        m = Image.new("L", big, 0)
        for p in P:
            stroke(m, p, wd * k)
        return m

    small = lambda m: m.resize((W, H), Image.LANCZOS)
    body = small(mask(width))
    hot = small(mask(width * .56))
    core = small(mask(width * .34))
    # gas: tight bloom hugging the glass, then the wider haze
    a1 = body.filter(ImageFilter.GaussianBlur(3.2 * spread * s)).point(lambda v: min(255, int(v * 1.15 * halo)))
    a2 = body.filter(ImageFilter.GaussianBlur(10 * spread * s)).point(lambda v: min(255, int(v * 1.15 * halo)))
    ga = ImageChops.screen(ImageChops.screen(a2, a1), body)
    if size[0] >= 48 and size[1] >= 60:  # fade to nothing before the canvas edge
        fade = Image.new("L", (W, H), 0)
        ImageDraw.Draw(fade).rounded_rectangle([7 * s, 7 * s, W - 7 * s, H - 7 * s], radius=22 * s, fill=255)
        ga = ImageChops.multiply(ga, fade.filter(ImageFilter.GaussianBlur(3 * s)))
    else:  # a letter: the haze must die before the glyph cell does, or the cell shows
        fade = Image.new("L", (W, H), 0)
        ImageDraw.Draw(fade).rounded_rectangle([2.5 * s, 3 * s, W - 2.5 * s, H - 3 * s], radius=6 * s, fill=255)
        ga = ImageChops.screen(ImageChops.multiply(ga, fade.filter(ImageFilter.GaussianBlur(2 * s))), body)
    gas = tint(ga, (255, 255, 255))

    glass = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glass.alpha_composite(tint(hot.filter(ImageFilter.GaussianBlur(1.1 * s)).point(lambda v: v * 150 // 255), (255, 240, 232)))
    glass.alpha_composite(tint(core.filter(ImageFilter.GaussianBlur(.5 * s)), (255, 252, 247)))
    edge = ImageChops.subtract(body, ImageChops.offset(body, -max(1, round(1.5 * s)), -max(1, round(1.5 * s))))
    glass.alpha_composite(tint(edge.point(lambda v: v * 70 // 255), (30, 0, 20)))
    lit = ImageChops.subtract(body, ImageChops.offset(body, max(1, round(1.4 * s)), max(1, round(1.4 * s))))
    glass.alpha_composite(tint(lit.point(lambda v: v * 165 // 255), (255, 255, 255)))

    hw = Image.new("RGBA", big, (0, 0, 0, 0))
    d = ImageDraw.Draw(hw)

    def seg(a, b, wd, col):
        d.line([a, b], fill=col, width=max(1, int(wd * k)))

    def off(p, dr, t, n=0.0):
        return (p[0] + dr[0] * t * k - dr[1] * n * k, p[1] + dr[1] * t * k + dr[0] * n * k)

    if caps:
        for p in P:
            for end, prev_i, step in ((p[0], 1, 1), (p[-1], -2, -1)):
                if closed_end(P, end):
                    continue
                i = prev_i
                q = p[i]
                while math.dist(q, end) < 3 * k and -len(p) <= i + step < len(p):
                    i += step
                    q = p[i]
                l = math.dist(q, end) or 1
                dr = ((end[0] - q[0]) / l, (end[1] - q[1]) / l)
                # lead wire, then the dark ceramic electrode cap over the glass end
                w0 = off(end, dr, 6)
                w1 = (w0[0] + dr[0] * 3 * k + 2 * k, w0[1] + dr[1] * 3 * k + 5 * k)
                d.line([off(end, dr, 2), w0, w1], fill=(14, 12, 16, 255), width=int(2.6 * k), joint="curve")
                seg(off(end, dr, -3), off(end, dr, 7), width + 1.2, (34, 30, 38, 255))
                seg(off(end, dr, -3, -(width / 2 - 1.3)), off(end, dr, 7, -(width / 2 - 1.3)), 1.5, (128, 120, 138, 255))
                seg(off(end, dr, -3, 0), off(end, dr, -1, 0), width + 2.2, (150, 142, 152, 255))
    for path_i, t in clips:
        p, dr = along(P[path_i], t)
        seg(off(p, dr, 0, -(width / 2 + 3.2)), off(p, dr, 0, width / 2 + 3.2), 3.4, (30, 28, 34, 255))
        seg(off(p, dr, -.9, -(width / 2 + 3)), off(p, dr, -.9, width / 2 + 3), 1.1, (168, 166, 180, 255))
        for side in (-1, 1):
            e = off(p, dr, 0, side * (width / 2 + 3.6))
            r = 2.1 * k
            d.ellipse([e[0] - r, e[1] - r, e[0] + r, e[1] + r], fill=(104, 100, 112, 255))
            d.ellipse([e[0] - r * .5, e[1] - r * .7, e[0] + r * .2, e[1]], fill=(222, 220, 232, 255))
    glass.alpha_composite(hw.resize((W, H), Image.LANCZOS))
    return gas, glass


def night_tube(size, paths, width, s, level=1.0, halo=.26, edge=2.5):
    """One tube turned low for always-on: solid glass full of coloured gas, a brighter thread down the middle and a
    short glow. Greyscale in the alpha, to be tinted. `edge`: where the glow must have died inside the canvas."""
    W, H = round(size[0] * s), round(size[1] * s)
    k = K * s

    def mask(wd):
        m = Image.new("L", (W * K, H * K), 0)
        for p in paths:
            stroke(m, [(x * k, y * k) for x, y in p], wd * k)
        return m.resize((W, H), Image.LANCZOS)

    body = mask(width)
    core = mask(width * .42).filter(ImageFilter.GaussianBlur(.8 * s))
    gas = ImageChops.add(body.point(lambda v: v * 178 // 255), core.point(lambda v: v * 77 // 255))
    glow = body.filter(ImageFilter.GaussianBlur(3.6 * s)).point(lambda v: int(v * halo * 2) if v * halo * 2 >= 16 else 0)
    fade = Image.new("L", (W, H), 0)
    ImageDraw.Draw(fade).rounded_rectangle([edge * s, edge * s, W - edge * s, H - edge * s], radius=6 * s, fill=255)
    glow = ImageChops.multiply(glow, fade.filter(ImageFilter.GaussianBlur(1.5 * s)))
    return tint(ImageChops.screen(glow, gas).point(lambda v: int(v * level)), (255, 255, 255))


# ---------------------------------------------------------------- the wall

def noise(w, h, cell, seed, cell_y=None):
    rnd = random.Random(seed)
    nx, ny = max(2, int(w / cell) + 2), max(2, int(h / (cell_y or cell)) + 2)
    im = Image.new("L", (nx, ny))
    im.putdata([rnd.randrange(256) for _ in range(nx * ny)])
    return im.resize((w, h), Image.BICUBIC)


def wall(S):
    """Painted brickwork: returns (RGB image in cool night light, L map of how much each pixel catches light)."""
    s = S / 438
    k = 2
    W = S * k
    rnd = random.Random(11)
    tone = Image.new("L", (W, W), 46)          # mortar
    relief_ = ImageDraw.Draw(tone)
    paint = Image.new("L", (W, W), 0)          # where the old paint has worn off
    bh, bw, g = 27 * s * k, 66 * s * k, 3.6 * s * k
    y, row = -10 * s * k, 0
    while y < W:
        x = -(bw / 2 if row % 2 else 0) - 8 * s * k
        while x < W:
            v = rnd.randint(112, 158)
            j = lambda: rnd.uniform(-.9, .9) * s * k
            box = [x + g / 2 + j(), y + g / 2 + j(), x + bw - g / 2 + j(), y + bh - g / 2 + j()]
            relief_.rounded_rectangle(box, radius=2.5 * s * k, fill=v)
            relief_.line([box[0] + 2, box[1] + 1, box[2] - 2, box[1] + 1], fill=v + 46, width=max(1, int(1.4 * s * k)))
            relief_.line([box[0] + 1, box[1] + 2, box[0] + 1, box[3] - 2], fill=v + 24, width=max(1, int(s * k)))
            relief_.line([box[0] + 2, box[3] - 1, box[2] - 2, box[3] - 1], fill=v - 52, width=max(1, int(1.8 * s * k)))
            relief_.line([box[2] - 1, box[1] + 2, box[2] - 1, box[3] - 2], fill=v - 34, width=max(1, int(1.2 * s * k)))
            for _ in range(rnd.choice((0, 0, 1, 2))):      # chips
                cx, cy = rnd.uniform(box[0], box[2]), rnd.choice((box[1], box[3]))
                r = rnd.uniform(1, 3.4) * s * k
                relief_.ellipse([cx - r, cy - r * .7, cx + r, cy + r * .7], fill=70)
            x += bw
        y += bh
        row += 1
    tone = tone.resize((S, S), Image.LANCZOS)
    grain = ImageChops.add(noise(S, S, 2.2 * s, 2), noise(S, S, 7 * s, 3), 2)
    blotch = ImageChops.add(noise(S, S, 60 * s, 4), noise(S, S, 22 * s, 5), 2)
    tone = ImageChops.add(tone, grain.point(lambda v: 128 + int((v - 128) * .55)), 1, -128)
    tone = ImageChops.add(tone, blotch.point(lambda v: 128 + int((v - 128) * .5)), 1, -128)
    # pits
    d = ImageDraw.Draw(tone)
    for _ in range(260):
        px, py = rnd.uniform(0, S), rnd.uniform(0, S)
        r = rnd.uniform(.4, 1.3) * s
        d.ellipse([px - r, py - r, px + r, py + r], fill=rnd.randint(70, 95))
    worn = ImageChops.add(noise(S, S, 44 * s, 8), noise(S, S, 9 * s, 9), 2).point(lambda v: max(0, min(255, (v - 150) * 9)))

    def ramp_img(dark, light):
        a, b = hexrgb(dark), hexrgb(light)
        return Image.merge("RGB", [tone.point(lambda v, a=a[i], b=b[i]: int(max(0, min(255, a + (b - a) * v / 200)))) for i in range(3)])

    out = Image.composite(ramp_img("#0b0708", "#4c2c26"), ramp_img("#05070c", "#313a4c"), worn)
    # night falls off from the upper left and toward the rim
    vig = Image.new("L", (S, S), 0)
    vp = vig.load()
    c = S / 2
    for yy in range(S):
        for xx in range(S):
            r = math.hypot(xx - c, yy - c) / c
            tl = ((xx - c) + (yy - c)) / S
            vp[xx, yy] = int(max(0, min(255, 255 * (1.0 - .62 * max(0, r - .35) ** 1.5 - .16 * tl))))
    out = ImageChops.multiply(out, Image.merge("RGB", [vig] * 3))
    return out, ImageChops.multiply(tone, vig)


def spill(tone, S, blobs):
    """Coloured light on the brickwork: falloff x the wall's own relief, so mortar and edges show in it."""
    s = S / 438
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    for cx, cy, rx, ry, v in blobs:
        lay = Image.new("L", (S, S), 0)
        ImageDraw.Draw(lay).ellipse([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], fill=v)
        m = ImageChops.screen(m, lay.filter(ImageFilter.GaussianBlur(min(rx, ry) * .55 * s)))
    lit = tone.point(lambda v: min(255, int(255 * (v / 170) ** 1.7)))
    return tint(ImageChops.multiply(m, lit), (255, 255, 255))


def cables(S):
    """Old black flex stapled to the wall, linking the pieces of the sign."""
    s = S / 438
    k = 4
    lay, d = canvas(S, k)

    def bez(p0, p1, p2, p3):
        return [tuple(((1 - t) ** 3 * p0[j] + 3 * (1 - t) ** 2 * t * p1[j] + 3 * (1 - t) * t * t * p2[j] + t ** 3 * p3[j]) * s * k
                      for j in (0, 1)) for t in (i / 60 for i in range(61))]

    runs = [bez((-10, 150), (30, 154), (44, 250), (40, 292)), bez((40, 292), (36, 322), (90, 302), (140, 300)),
            bez((140, 300), (205, 297), (240, 312), (298, 300)), bez((298, 300), (360, 288), (384, 332), (450, 318)),
            bez((262, 56), (330, 50), (330, 108), (450, 96))]
    sh = Image.new("L", lay.size, 0)
    for p in runs:
        stroke(sh, [(x + 3 * s * k, y + 5 * s * k) for x, y in p], 4 * s * k, 180)
    lay.alpha_composite(tint(sh.filter(ImageFilter.GaussianBlur(2.5 * s * k)), (0, 0, 0)))
    for p in runs:
        d.line(p, fill=(8, 7, 12, 255), width=int(4.2 * s * k), joint="curve")
        d.line([(x - .7 * s * k, y - .9 * s * k) for x, y in p], fill=(112, 116, 148, 255), width=int(1.2 * s * k), joint="curve")
    for x, y in ((40, 292), (140, 300), (298, 300), (366, 303)):
        d.rounded_rectangle([(x - 2.5) * s * k, (y - 5.5) * s * k, (x + 2.5) * s * k, (y + 5.5) * s * k], radius=2 * s * k, fill=(64, 62, 76, 255))
        d.ellipse([(x - 1.4) * s * k, (y - 4) * s * k, (x + .4) * s * k, (y - 2.2) * s * k], fill=(150, 152, 170, 255))
    return down(lay, S)


# ---------------------------------------------------------------- tube lettering

DATE_CHARS = "".join(sorted(set("SunMonTueWedThuFriSatJanFebMarAprMayJunJulAugSepOctNovDec0123456789% ")))


def letter_font(name, chars, cap, lw, adv_extra, tw, s):
    """Bitmap fonts of little tubes: gas, glass and the always-on tube. Lower case shares the capitals."""
    pad = 9
    h = cap + 2 * pad
    imgs = {"g": {}, "c": {}, "a": {}}
    rows = {"g": [], "c": [], "a": []}
    for ch in chars:
        u = ch.upper()
        if u == " ":
            wid, paths = lw * .55, []
        elif u == "%":
            wid = lw * 1.25
            paths = [A(.18, .2, .18, .2, -40, 320, 16), A(.82, .8, .18, .2, -40, 320, 16), [(.86, 0), (.14, 1)]]
        elif u.isdigit():
            wid, paths = (lw * .5 if u == "1" else lw), DIGITS[u]
            if u == "1":
                paths = [[(0, .22), (.8, 0), (.8, 1)]]
        else:
            wid = 1 if u == "I" else lw * (1.25 if u in "MW" else 1)
            paths = LETTERS[u]
        adv = round(wid + adv_extra)
        cw = adv
        x = (cw - wid) / 2
        placed = place(paths, x, pad, wid, cap, cap * .14)
        for kind in imgs:
            key = f"{name}{kind}_{ord(ch):x}"
            if not placed:
                im = Image.new("RGBA", (round(adv * s), round(h * s)), (0, 0, 0, 0))
            elif kind == "a":
                im = night_tube((cw, h), placed, tw + .5, s, level=.74, halo=.16)
            else:
                g, c = tube((cw, h), placed, tw, s, halo=.8, caps=False, spread=.42)
                im = g if kind == "g" else c
            imgs[kind][key] = im
            rows[kind].append(f'<Character name="{ch}" resource="{key}" width="{im.width}" height="{im.height}"/>')
    all_imgs = {k: v for d_ in imgs.values() for k, v in d_.items()}
    xml = "\n    ".join(f'<BitmapFont name="{name}{k}">\n      ' + "\n      ".join(rows[k]) + "\n    </BitmapFont>" for k in imgs)
    return all_imgs, xml, round(h * s)


def moon_paths():
    outer = A(0, 0, 26, 26, 28, -208, 60)
    t0, t1 = outer[0], outer[-1]
    inner = [tuple((1 - t) ** 2 * t1[j] + 2 * t * (1 - t) * (-27, 0)[j] + t * t * t0[j] for j in (0, 1))
             for t in (i / 32 for i in range(33))]
    ca, sa = math.cos(math.radians(-24)), math.sin(math.radians(-24))
    return [[(x * ca - y * sa + 42, x * sa + y * ca + 40) for x, y in outer + inner[1:]]]


# ---------------------------------------------------------------- face

def build(S):
    s = S / 438
    R = lambda v: round(v * s)
    base, tone = wall(S)
    base = base.convert("RGBA")
    base.alpha_composite(cables(S))
    imgs = {"neon_wall": circle_clip(base),
            "neon_spill": spill(tone, S, [(219, 219, 205, 118, 150), (130, 224, 90, 90, 70), (312, 214, 90, 90, 70)]),
            "neon_spill2": spill(tone, S, [(219, 100, 150, 44, 105), (219, 40, 60, 46, 110), (219, 336, 96, 40, 105)])}

    # time digits
    cw, ch = DW + 2 * PAD, DH + 2 * PAD
    clip_at = {"0": [(0, .42)], "1": [(0, .72)], "2": [(0, .74)], "3": [(0, .3), (1, .75)], "4": [(0, .3), (1, .7)],
               "5": [(0, .72)], "6": [(0, .24)], "7": [(0, .72)], "8": [(0, .16), (0, .66)], "9": [(0, .76)]}
    for n, paths in DIGITS.items():
        # a lone stroke sits in the middle of its cell, so that the time can be centred on what is seen
        pl = place(paths, PAD + (ONE_IN if n == "1" else 0), PAD, DW, DH, 13)
        imgs[f"neon_g{n}"], imgs[f"neon_t{n}"] = tube((cw, ch), pl, 10.5, s, clips=clip_at[n])
        imgs[f"neon_o{n}"] = night_tube((cw, ch), pl, 8.6, s, halo=.21, edge=8)
    # colon: two small rings
    colw, colh = 2 * PAD + 14, ch
    cpaths = [A(PAD + 7, PAD + DH * f, 6, 6, -50, 265, 24) for f in (.31, .69)]
    imgs["neon_gc"], imgs["neon_tc"] = tube((colw, colh), cpaths, 7.5, s, caps=False)
    imgs["neon_oc"] = night_tube((colw, colh), cpaths, 6.5, s, halo=.21, edge=8)

    cv_w, cv_h = R(cw), R(ch)
    pos = [(R(x - PAD), R(TIME_Y - PAD)) for x in DIGIT_X]
    cpos = (R(COLON_X - PAD), R(TIME_Y - PAD))
    shift = R((DW + GAP) / 2)

    # moon
    mpaths = moon_paths()
    imgs["neon_gm"], imgs["neon_tm"] = tube((80, 80), mpaths, 6.5, s, halo=.85, caps=False)
    mx, my, mw = R(219 - 40), R(42 - 40), R(80)

    # battery tubes
    bpaths = [[(24, 21), (24, 39)]]
    imgs["neon_gb"], imgs["neon_tb"] = tube((48, 60), bpaths, 7, s, halo=.85, caps=False)
    bcap = Image.new("RGBA", (48 * 4, 60 * 4), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bcap)
    for yy in (15.5, 39.5):
        bd.rounded_rectangle([19.5 * 4, yy * 4, 28.5 * 4, (yy + 5) * 4], radius=6, fill=(38, 34, 44, 255))
        bd.line([21 * 4, (yy + 1) * 4, 21 * 4, (yy + 4) * 4], fill=(140, 132, 150, 255), width=5)
    bcap = bcap.resize((R(48), R(60)), Image.LANCZOS)
    imgs["neon_tb"].alpha_composite(bcap)
    off = Image.new("L", (48 * 4, 60 * 4), 0)
    stroke(off, [(96, 84), (96, 156)], 28)
    off = off.resize((R(48), R(60)), Image.LANCZOS)
    unlit = tint(off.point(lambda v: v * 210 // 255), (58, 62, 80))
    hi = ImageChops.subtract(off, ImageChops.offset(off, max(1, R(1.5)), 0))
    unlit.alpha_composite(tint(hi.point(lambda v: v * 160 // 255), (170, 176, 205)))
    unlit.alpha_composite(bcap)
    imgs["neon_ub"] = unlit
    bpos = [(R(219 - 24 + (i - 2) * 19), R(284)) for i in range(5)]

    di, dx, dh = letter_font("nd", DATE_CHARS, 26, 14, 8, 4.2, s)
    bi, bx, bh = letter_font("nb", "0123456789%", 17, 10.5, 7, 3.2, s)
    imgs.update(di)
    imgs.update(bi)
    date_y = round(100 * s - dh / 2)
    bat_y = round(352 * s - bh / 2)

    def img(res, x, y, w, h, tintc=None, expr=None):
        t = f' tintColor="{tintc}"' if tintc else ""
        a = ' alpha="0"' if expr else ""
        e = f'<Transform target="alpha" value="{xml_escape(expr)}"/>' if expr else ""
        return f'<PartImage x="{x}" y="{y}" width="{w}" height="{h}"{a}{t}>{e}<Image resource="{res}"/></PartImage>'

    # which figure each position shows
    slots = [(0, (0, 1, 2), f"floor({H24} / 10)"), (1, range(10), f"{H24} % 10"),
             (2, range(6), "floor([MINUTE] / 10)"), (3, range(10), "[MINUTE] % 10")]

    def digits(prefix, tintc=None):
        """One bitmap-font figure per position; the glyph cell carries the whole halo, so cells overlap."""
        out = []
        for p, expr in enumerate((f"floor({H24} / 10)", f"{H24} % 10", "floor([MINUTE] / 10)", "[MINUTE] % 10")):
            x, y = pos[p]
            t = text(x, y, cv_w, cv_h, "%d", [expr], size=cv_h, family=f"nn{prefix}", bitmap=True)
            if tintc:
                t = t.replace("<PartText ", f'<PartText tintColor="{tintc}" ', 1)
            if p == 0:  # no leading zero on a 12 h watch
                e = f"[IS_24_HOUR_MODE] ? 255 : ([HOUR_1_12] < 10 ? 0 : 255)"
                t = t.replace("<Text ", f'<Transform target="alpha" value="{xml_escape(e)}"/><Text ', 1)
            out.append(t)
        out.append(img(f"neon_{prefix}c", cpos[0], cpos[1], R(colw), R(colh), tintc))
        return out

    # a "1" leaves its cell half empty: move the time by half of that when it leads or ends the row
    half = R(ONE_IN / 2 + DW * .2 / 2)
    lead = (f"([IS_24_HOUR_MODE] ? (floor([HOUR_0_23] / 10) == 1 ? {-half} : 0) : "
            f"([HOUR_1_12] >= 10 ? {-half} : ([HOUR_1_12] < 2 ? {-half} : 0)))")
    nudge = f"{lead} + ([MINUTE] % 10 == 1 ? {half} : 0)"

    def shifted(name, children):
        """Centres a three-figure time (12 h, before ten o'clock)."""
        e = f"([IS_24_HOUR_MODE] ? 0 : ([HOUR_1_12] < 10 ? {-shift} : 0)) + {nudge}"
        return (f'<Group name="{name}" x="0" y="0" width="{S}" height="{S}">'
                f'<Transform target="x" value="{xml_escape(e)}"/>\n      ' + "\n      ".join(children) + "</Group>")

    def date_text(kind, tintc=None):
        x = text(0, date_y, S, dh, "%s %s %s", ["[DAY_OF_WEEK_S]", "[DAY]", "[MONTH_S]"], size=dh, family=f"nd{kind}", bitmap=True)
        return x.replace("<PartText ", f'<PartText tintColor="{tintc}" ', 1) if tintc else x

    def bat_text(kind, tintc=None):
        x = text(R(150), bat_y, S - 2 * R(150), bh, "%s%%", ["[BATTERY_PERCENT]"], size=bh, family=f"nb{kind}", bitmap=True)
        return x.replace("<PartText ", f'<PartText tintColor="{tintc}" ', 1) if tintc else x

    def bat(res, tintc=None):
        return [img(res, x, y, R(48), R(60), tintc, f"[BATTERY_PERCENT] > {i * 20} ? 255 : 0") for i, (x, y) in enumerate(bpos)]

    gas, gas2 = cfg(0), cfg(1)
    breath = (f'<Group name="breath" x="0" y="0" width="{S}" height="{S}">'
              '<Transform target="alpha" value="232 + 23 * sin([SECOND_MILLISECOND] * 1.047198)">'
              '<Animation duration="0.1" interpolation="LINEAR"/></Transform>\n      '
              + "\n      ".join([img("neon_spill", 0, 0, S, S, gas), img("neon_spill2", 0, 0, S, S, gas2),
                                  shifted("gas", digits("g", gas)), img("neon_gm", mx, my, mw, mw, gas2),
                                  date_text("g", gas2), *bat("neon_gb", gas2), bat_text("g", gas2)]) + "</Group>")
    active = [full_image("neon_wall", S), breath, shifted("glass", digits("t")), img("neon_tm", mx, my, mw, mw),
              date_text("c"), *[img("neon_ub", x, y, R(48), R(60), None) for x, y in bpos], *bat("neon_gb", gas2), *bat("neon_tb"), bat_text("c")]
    imgs["neon_am"] = night_tube((80, 80), mpaths, 6.5, s, level=.74, halo=.2, edge=4)
    # what the dimmed sign still throws on the nearest bricks; the faintest of it is cut to true black
    def low(blobs):
        im = spill(tone, S, blobs)
        im.putalpha(im.getchannel("A").point(lambda v: max(0, v - 21) * 5 // 4))
        return im

    imgs["neon_as"] = low([(219, 219, 196, 98, 74)])
    imgs["neon_as2"] = low([(219, 70, 92, 66, 52)])
    ambient = [img("neon_as", 0, 0, S, S, gas), img("neon_as2", 0, 0, S, S, gas2), shifted("aod", digits("o", gas)), img("neon_am", mx, my, mw, mw, gas2), date_text("a", gas2)]
    dfx = []
    for kind in "gto":
        rows = "\n      ".join(f'<Character name="{n}" resource="neon_{kind}{n}" width="{cv_w}" height="{cv_h}"/>' for n in range(10))
        dfx.append(f'<BitmapFont name="nn{kind}">\n      {rows}\n    </BitmapFont>')
    scene = "\n    ".join([group("active", S, active, "active"), group("ambient", S, ambient, "ambient")])

    # picker thumbnail
    def mul(im, col):
        return Image.merge("RGBA", [c.point(lambda v, m=m: v * m // 255) for c, m in zip(im.split(), hexrgb(col) + (255,))])

    prev = imgs["neon_wall"].copy()
    main, trim = THEMES[0][1]

    def put(im, x, y):
        prev.alpha_composite(im, (x, y))

    put(mul(imgs["neon_spill"], main), 0, 0)
    put(mul(imgs["neon_spill2"], trim), 0, 0)
    at = [(x - half, y) for x, y in pos]          # 10:08 leads with a "1"
    for p, n in enumerate("1008"):
        put(mul(imgs[f"neon_g{n}"], main), *at[p])
    put(mul(imgs["neon_gc"], main), cpos[0] - half, cpos[1])
    for p, n in enumerate("1008"):
        put(imgs[f"neon_t{n}"], *at[p])
    put(imgs["neon_tc"], cpos[0] - half, cpos[1])
    put(mul(imgs["neon_gm"], trim), mx, my)
    put(imgs["neon_tm"], mx, my)

    def run(table, prefix, txt, y, col=None):
        gl = [table[f"{prefix}_{ord(c):x}"] for c in txt]
        x = round(S / 2 - sum(g.width for g in gl) / 2)
        for g in gl:
            put(mul(g, col) if col else g, x, y)
            x += g.width

    run(di, "ndg", "Fri 18 Dec", date_y, trim)
    run(di, "ndc", "Fri 18 Dec", date_y)
    for i, (x, y) in enumerate(bpos):
        put(imgs["neon_ub"], x, y)
        if i < 4:
            put(mul(imgs["neon_gb"], trim), x, y)
            put(imgs["neon_tb"], x, y)
    run(bi, "nbg", "74%", bat_y, trim)
    run(bi, "nbc", "74%", bat_y)

    configs, strings = theme_config(THEMES, label="Gas")
    return {"images": imgs, "scene": scene, "bitmap_fonts": "\n    ".join(dfx + [dx, bx]),
            "preview": circle_clip(prev).convert("RGB"), "configs": configs, "strings": strings}
