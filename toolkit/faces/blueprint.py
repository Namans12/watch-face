"""Blueprint: an engineer's drawing of the time itself. Cyanotype paper with fold creases, fibres and
an uneven wash carries a fine measured grid; the digits are constructed from stems and arcs, outlined,
cross-hatched, with faint centre lines and construction circles. A dimension line under them reads
the date, two leader notes read battery and steps, and a title block holds pulse and seconds. A
compass arc sweeps the sheet edge once a minute. Always-on is the same drawing with the lamp turned
down: the hatched figures glow in chalk on a black sheet, with the grid and dimension lines in drawing
blue. Sheets: Blueprint, Whiteprint and Graphite."""
from faces.lib import *

NAME = "Blueprint"
CLOCK = "DIGITAL"

# paper, ink, always-on chalk, always-on drawing lines
THEMES = [
    ("Blueprint", ["#21548f", "#eef5ff", "#b4d4ff", "#4f8fe0"]),
    ("Whiteprint", ["#eee7d3", "#1f3359", "#eee5cc", "#7f93c4"]),
    ("Graphite", ["#41454c", "#efede6", "#dddad0", "#8a93a6"]),
]
TINTED_GLYPHS = ("bpd", "bpa", "bpt")
K = 4
# digit construction, in units of a 438 px face
DW, DH, T = 66, 118, 20.0
PX, PY = 5, 11


# ---------------------------------------------------------------- digit geometry

def _paths(ch):
    """Centre-line paths of a digit: ('L', [points]) and ('A', cx, cy, r, a0, a1), clockwise from east."""
    x0, x1, y0, y1 = T / 2, DW - T / 2, T / 2, DH - T / 2
    xm = DW / 2
    R = (x1 - x0) / 2
    L = lambda *p: ("L", list(p))
    A = lambda cx, cy, r, a0, a1: ("A", cx, cy, r, a0, a1)

    def on(cx, cy, r, a):
        return cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))
    if ch == "0":
        return [A(xm, y0 + R, R, 180, 360), L((x1, y0 + R), (x1, y1 - R)), A(xm, y1 - R, R, 0, 180), L((x0, y1 - R), (x0, y0 + R))]
    if ch == "1":
        sx = xm + 5
        return [L((x0 + 3, y0 + 24), (sx, y0 + 1), (sx, y1)), L((x0 + 3, y1), (x1, y1))]
    if ch == "2":
        cy = y0 + R
        return [A(xm, cy, R, 180, 395), L(on(xm, cy, R, 35), (x0, y1), (x1, y1))]
    if ch == "3":
        r = (y1 - y0) / 4
        return [A(xm, y0 + r, r, 202, 450), A(xm, y1 - r, r, 270, 518)]
    if ch == "4":
        v = x1 - 8
        return [L((v, y0), (x0, y1 - 29), (x1 + 2, y1 - 29)), L((v, y0), (v, y1))]
    if ch == "5":
        cy = y1 - R
        return [L((x1 - 1, y0), (x0 + 3, y0), (x0 + 1, cy - R + 1), (xm, cy - R)), A(xm, cy, R, 270, 520)]
    if ch == "6":
        cy = y1 - R
        return [A(xm, cy, R, 0, 360), L((x0, cy), (x0, y0 + R)), A(xm, y0 + R, R, 180, 325)]
    if ch == "7":
        return [L((x0, y0), (x1, y0), (xm - 9, y1 + T / 2))]
    if ch == "8":
        rt = (y1 - y0) * 0.232
        rb = (y1 - y0) / 2 - rt
        return [A(xm, y0 + rt, rt, 0, 360), A(xm, y1 - rb, rb, 0, 360)]
    if ch == "9":
        out = []
        for p in _paths("6"):
            if p[0] == "L":
                out.append(L(*[(DW - x, DH - y) for x, y in p[1]]))
            else:
                out.append(A(DW - p[1], DH - p[2], p[3], p[4] + 180, p[5] + 180))
        return out
    raise ValueError(ch)


def _stroke_mask(size, paths, ox, oy, k):
    """Union of the thick strokes (k px per unit)."""
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    w = T * k

    def P(x, y):
        return ((ox + x) * k, (oy + y) * k)
    for p in paths:
        if p[0] == "A":
            _, cx, cy, r, a0, a1 = p
            R = r + T / 2
            x, y = P(cx, cy)
            d.arc([x - R * k, y - R * k, x + R * k, y + R * k], a0, a1, fill=255, width=round(w))
        else:
            pts = [P(*q) for q in p[1]]
            for a, b in zip(pts, pts[1:]):
                d.line([a, b], fill=255, width=round(w))
            for x, y in pts[1:-1]:
                d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=255)
    # round the joins where one path continues another (2, 4, 5, 6)
    ends = []
    for p in paths:
        if p[0] == "L":
            ends += [p[1][0], p[1][-1]]
        else:
            _, cx, cy, r, a0, a1 = p
            if a1 - a0 < 360:
                ends += [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (a0, a1)]
    for i, a in enumerate(ends):
        if any(i != j and math.dist(a, b) < 1.5 for j, b in enumerate(ends)):
            x, y = P(*a)
            d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=255)
    # a slanted stem (7) is trimmed flat on the base line
    m.paste(0, (0, round((oy + DH) * k), size[0], size[1]))
    return m


def _dashed(d, a, b, k, dash=(9, 3, 2, 3), fill=255, width=1.0):
    ln = math.dist(a, b)
    if ln < 1:
        return
    ux, uy = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
    t, i = 0.0, 0
    while t < ln:
        e = min(ln, t + dash[i % len(dash)])
        if i % 2 == 0:
            d.line([(a[0] + ux * t) * k, (a[1] + uy * t) * k, (a[0] + ux * e) * k, (a[1] + uy * e) * k], fill=fill, width=round(width * k))
        t, i = e, i + 1


def _outline(mask, k, w):
    """A w-unit line just inside the edge of a mask."""
    inner = mask.filter(ImageFilter.MinFilter(int(w * k) * 2 + 1))
    return ImageChops.subtract(mask, inner)


def _hatch(size, k, step=6.2, width=1.1):
    h = Image.new("L", size, 0)
    d = ImageDraw.Draw(h)
    W, H = size
    x = -H
    while x < W:
        d.line([x, H, x + H, 0], fill=255, width=round(width * k))
        x += step * k
    return h


def _chalk(a, seed):
    """Break up solid ink a little, like a soft white pencil."""
    rnd = random.Random(seed)
    n = Image.new("L", a.size)
    n.putdata([rnd.choice((255, 255, 255, 236, 214, 186)) for _ in range(a.width * a.height)])
    return ImageChops.multiply(a, n)


def digit(ch, s, style="full"):
    """One white-ink digit cell. style: 'full' drawing, or 'aod', the same figure with the lamp turned down."""
    cw, chh = DW + 2 * PX, DH + 2 * PY
    size = (cw * K, chh * K)
    paths = _paths(ch)
    mask = _stroke_mask(size, paths, PX, PY, K)
    if style == "aod":
        return _night_body(mask, size, (round(cw * s), round(chh * s)))
    con = Image.new("L", size, 0)
    d = ImageDraw.Draw(con)

    def P(x, y):
        return (PX + x, PY + y)
    for p in paths:
        if p[0] == "A":
            _, cx, cy, r, a0, a1 = p
            x, y = P(cx, cy)
            d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], outline=62, width=round(0.9 * K))
            _dashed(d, (x - 6, y), (x + 6, y), K, (20,), 150, 0.9)
            _dashed(d, (x, y - 6), (x, y + 6), K, (20,), 150, 0.9)
        else:
            for a, b in zip(p[1], p[1][1:]):
                ln = math.dist(a, b) or 1
                ux, uy = (b[0] - a[0]) / ln * 9, (b[1] - a[1]) / ln * 9
                _dashed(d, P(a[0] - ux, a[1] - uy), P(b[0] + ux, b[1] + uy), K, fill=115, width=0.9)
    # datum lines at the top and base of every figure
    for y in (0, DH):
        d.line([0, (PY + y) * K, cw * K, (PY + y) * K], fill=52, width=round(0.8 * K))
    con = ImageChops.subtract(con, mask.point(lambda v: v * 6 // 10))
    ink = ImageChops.lighter(con, mask.point(lambda v: v * 62 // 255))
    ink = ImageChops.lighter(ink, ImageChops.multiply(mask, _hatch(size, K)).point(lambda v: v * 150 // 255))
    ink = ImageChops.lighter(ink, _outline(mask, K, 2.3))
    a = ink.resize((round(cw * s), round(chh * s)), Image.LANCZOS)
    return tint(_chalk(a, ord(ch)), (255, 255, 255))


def _night_body(mask, size, out):
    """A chalk-filled figure at night: a faint even body, its cross-hatching and its drawn edge."""
    a = mask.point(lambda v: v * 30 // 255)
    a = ImageChops.lighter(a, ImageChops.multiply(mask, _hatch(size, K, 6.2, 1.5)).point(lambda v: v * 135 // 255))
    a = ImageChops.lighter(a, _outline(mask, K, 2.3).point(lambda v: v * 235 // 255))
    return tint(a.resize(out, Image.LANCZOS), (255, 255, 255))


def colon(s, style="full"):
    cw, chh = 26, DH + 2 * PY
    size = (cw * K, chh * K)
    mask = Image.new("L", size, 0)
    md = ImageDraw.Draw(mask)
    r, x = 9.0, cw / 2
    ys = (PY + DH * 0.30, PY + DH * 0.70)
    for y in ys:
        md.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=255)
    if style == "aod":
        return _night_body(mask, size, (round(cw * s), round(chh * s)))
    else:
        con = Image.new("L", size, 0)
        d = ImageDraw.Draw(con)
        _dashed(d, (x, PY - 2), (x, PY + DH + 2), K, fill=105, width=0.9)
        for y in ys:
            _dashed(d, (x - 13, y), (x + 13, y), K, (40,), 120, 0.9)
        a = ImageChops.lighter(con, mask.point(lambda v: v * 62 // 255))
        a = ImageChops.lighter(a, ImageChops.multiply(mask, _hatch(size, K, 5)).point(lambda v: v * 160 // 255))
        a = ImageChops.lighter(a, _outline(mask, K, 2.2))
    a = a.resize((round(cw * s), round(chh * s)), Image.LANCZOS)
    return tint(_chalk(a, 58), (255, 255, 255))


def time_font(name, s, style):
    imgs, rows = {}, []
    for ch in "0123456789:":
        im = colon(s, style) if ch == ":" else digit(ch, s, style)
        key = f"{name}_{ord(ch):x}"
        imgs[key] = im
        rows.append(f'<Character name="{ch}" resource="{key}" width="{im.width}" height="{im.height}"/>')
    return imgs, f'<BitmapFont name="{name}">\n      ' + "\n      ".join(rows) + "\n    </BitmapFont>"


def ink_font(name, px, wght, s):
    """Small lettering: upper-case figures and letters in fixed-height cells."""
    f = font("SpaceGrotesk", px * s * K, wght=wght)
    t, b = f.getbbox("H0", anchor="ls")[1], f.getbbox("H0", anchor="ls")[3]
    h = round(px * s * 1.3)
    base = (h * K - (t + b)) / 2
    imgs, rows = {}, []
    for ch in "0123456789 %-:ADEFHIMNOPRSTUWJBCGLVYadehinortuwpcbglvy":
        src = ch.upper()
        w = max(1, round(f.getlength(src) / K + 0.6 * s))
        big = Image.new("L", (w * K, h * K), 0)
        ImageDraw.Draw(big).text((w * K / 2, base), src, font=f, fill=255, anchor="ms")
        key = f"{name}_{ord(ch):x}"
        imgs[key] = tint(big.resize((w, h), Image.LANCZOS), (255, 255, 255))
        rows.append(f'<Character name="{xml_escape(ch)}" resource="{key}" width="{w}" height="{h}"/>')
    return imgs, f'<BitmapFont name="{name}">\n      ' + "\n      ".join(rows) + "\n    </BitmapFont>", h


# ---------------------------------------------------------------- sheet

def paper(S):
    """Greyscale sheet (tinted live): uneven wash, fibres, two fold creases and a soft falloff."""
    rnd = random.Random(21)

    def noise(n, amp):
        im = Image.new("L", (n, n))
        im.putdata([int(128 + rnd.uniform(-amp, amp)) for _ in range(n * n)])
        return im.resize((S, S), Image.BICUBIC)
    lum = Image.new("L", (S, S), 232)
    for n, amp in ((7, 12), (19, 7), (73, 5), (S, 7)):
        lum = ImageChops.add(lum, noise(n, amp), 1, -128)
    for colour, seed in ((1, 4), (-1, 5)):
        fib = Image.new("L", (S * 2, S * 2), 0)
        d = ImageDraw.Draw(fib)
        r2 = random.Random(seed)
        for _ in range(int(S * 1.6)):
            x, y, a, ln = r2.uniform(0, S * 2), r2.uniform(0, S * 2), r2.uniform(0, 6.3), r2.uniform(5, 18)
            d.line([x, y, x + math.cos(a) * ln, y + math.sin(a) * ln], fill=r2.randint(40, 110), width=1)
        fib = fib.resize((S, S), Image.LANCZOS).point(lambda v: v // 4)
        lum = ImageChops.add(lum, fib) if colour > 0 else ImageChops.subtract(lum, fib)
    # creases: a ridge catching the light with its shaded twin, and the panels either side tilted
    up, dn = Image.new("L", (S, S), 0), Image.new("L", (S, S), 0)
    du, dd = ImageDraw.Draw(up), ImageDraw.Draw(dn)
    xf, yf = round(S * 0.318), round(S * 0.688)
    for i in range(int(S * 0.07)):
        v = int(24 * (1 - i / (S * 0.07)) ** 2)
        du.line([xf - i, 0, xf - i, S], fill=v)
        dd.line([xf + 1 + i, 0, xf + 1 + i, S], fill=v)
        du.line([0, yf + 1 + i, S, yf + 1 + i], fill=v)
        dd.line([0, yf - i, S, yf - i], fill=v)
    du.line([xf, 0, xf, S], fill=48)
    dd.line([xf + 1, 0, xf + 1, S], fill=42)
    du.line([0, yf + 1, S, yf + 1], fill=48)
    dd.line([0, yf, S, yf], fill=42)
    lum = ImageChops.subtract(ImageChops.add(lum, up), dn)
    c = S / 2
    vig = field(64, lambda x, y: (255 - 70 * max(0.0, math.hypot(x - 32, y - 32) / 32 - 0.55) ** 1.3,) * 3, dither=0).convert("L")
    return ImageChops.multiply(lum, vig.resize((S, S), Image.BICUBIC)).convert("RGBA")


def grid(S):
    """Measured grid, centred on the sheet: fine squares, every fifth line heavier."""
    a = Image.new("L", (S * 2, S * 2), 0)
    d = ImageDraw.Draw(a)
    step = S / 40
    for i in range(-20, 21):
        p = round((S / 2 + i * step) * 2)
        v, w = (44, 2) if i % 5 == 0 else (21, 1)
        d.line([p, 0, p, S * 2], fill=v, width=w)
        d.line([0, p, S * 2, p], fill=v, width=w)
    return tint(a.resize((S, S), Image.LANCZOS), (255, 255, 255))


class Ink:
    """White ink on a supersampled layer, coordinates in 438 px units."""

    def __init__(self, S):
        self.S, self.k = S, S / 438 * K
        self.a = Image.new("L", (S * K, S * K), 0)
        self.d = ImageDraw.Draw(self.a)

    def line(self, pts, v=200, w=1.2):
        self.d.line([(x * self.k, y * self.k) for x, y in pts], fill=v, width=max(1, round(w * self.k)))

    def circle(self, x, y, r, v=200, w=1.0, fill=None):
        k = self.k
        self.d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], outline=v, fill=fill, width=max(1, round(w * k)))

    def arrow(self, tip, frm, v=230, ln=9.0, hw=3.0):
        a = math.atan2(tip[1] - frm[1], tip[0] - frm[0])
        bx, by = tip[0] - ln * math.cos(a), tip[1] - ln * math.sin(a)
        px, py = -math.sin(a) * hw, math.cos(a) * hw
        self.d.polygon([(x * self.k, y * self.k) for x, y in (tip, (bx + px, by + py), (bx - px, by - py))], fill=v)

    def text(self, x, y, s, px, v=190, wght=500, anchor="mm"):
        f = font("SpaceGrotesk", px * self.k, wght=wght)
        self.d.text((x * self.k, y * self.k), s, font=f, fill=v, anchor=anchor)

    def image(self, seed=3):
        a = self.a.resize((self.S, self.S), Image.LANCZOS)
        return tint(_chalk(a, seed), (255, 255, 255))


# 438-unit layout
TOTAL = 4 * (DW + 2 * PX) + 26
TX = (438 - TOTAL) / 2
TY = 142
LEFT, RIGHT = TX + PX, TX + TOTAL - PX
DIM_Y = 287
BLOCK = (135, 303, 303, 353)
RIM = 205


def drawing(S):
    ink = Ink(S)
    c = 219
    # compass track on the sheet edge
    for i in range(60):
        r0 = RIM - (7 if i % 5 == 0 else 3.5)
        ink.line([polar(c, c, r0, i * 6), polar(c, c, RIM, i * 6)], 150 if i % 5 == 0 else 95, 1.0)
    ink.circle(c, c, RIM, 70, 0.9)
    # sheet heading
    ink.text(c, 40, "ELEVATION  A", 14, 215, 600)
    ink.line([(172, 50), (266, 50)], 120, 0.9)
    # leader notes: label, underline and a leader down to the figures
    for side, x_out, x_in, tip in ((-1, 88, 152, (170, TY - 3)), (1, 350, 286, (268, TY - 3))):
        ink.text(x_out, 74, "BATTERY" if side < 0 else "STEPS", 14, 200, 600, "lm" if side < 0 else "rm")
        elbow = (x_in, 111)
        ink.line([(x_out, 111), elbow, tip], 215, 1.2)
        ink.arrow(tip, elbow, 240)
        ink.circle(x_out, 111, 2.2, 240, 1, 240)
    # date dimension under the figures
    for x in (LEFT, RIGHT):
        ink.line([(x, TY + DH + 6), (x, DIM_Y + 8)], 140, 1.0)
    for x, s in ((LEFT, 1), (RIGHT, -1)):
        ink.line([(x, DIM_Y), (c + -s * 74, DIM_Y)], 215, 1.2)
        ink.arrow((x, DIM_Y), (x + s * 20, DIM_Y), 240, 11, 3.6)
    # height dimension at the left, with its twin centre mark on the right
    hx = LEFT - 16
    for y in (TY, TY + DH):
        ink.line([(hx - 6, y), (LEFT - 5, y)], 140, 1.0)
    ink.line([(hx, TY), (hx, TY + DH)], 190, 1.1)
    ink.arrow((hx, TY), (hx, TY + 20))
    ink.arrow((hx, TY + DH), (hx, TY + DH - 20))
    mx, my = RIGHT + 16, TY + DH / 2
    ink.circle(mx, my, 8, 150, 1.0)
    ink.line([(mx - 10, my), (mx + 10, my)], 150, 0.9)
    ink.line([(mx, my - 10), (mx, my + 10)], 150, 0.9)
    # title block
    x0, y0, x1, y1 = BLOCK
    ink.d.rectangle([v * ink.k for v in BLOCK], fill=20)
    ink.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], 225, 1.4)
    cw = (x1 - x0) / 2
    ink.line([(x0 + cw, y0), (x0 + cw, y1)], 150, 1.0)
    ink.line([(x0, y0 + 19), (x1, y0 + 19)], 110, 0.9)
    for i, name in enumerate(("PULSE", "SEC")):
        ink.text(x0 + (i + 0.5) * cw, y0 + 10, name, 13, 200, 600)
    return ink.image()


def ambient_sheet(S):
    """The sheet at night (tinted live): the heavy grid lines and the figures' dimension lines."""
    ink = Ink(S)
    step = 438 / 8
    for i in range(-3, 4):
        p = 219 + i * step
        ink.line([(p, 0), (p, 438)], 92, 1.0)
        ink.line([(0, p), (438, p)], 92, 1.0)
    fade = field(S, lambda x, y: (round(255 * max(0.0, min(1.0, 2.1 * (0.93 - math.hypot(x / S - 0.5, y / S - 0.5) * 2)))),) * 3,
                 dither=0).convert("L")
    a = ImageChops.multiply(ink.a.resize((S, S), Image.LANCZOS), fade)
    s = S / 438
    a.paste(0, (round((LEFT - 8) * s), round((TY - 8) * s), round((RIGHT + 8) * s), round((DIM_Y + 14) * s)))  # keep the time clear
    dim = Ink(S)
    for x, sx in ((LEFT, 1), (RIGHT, -1)):
        dim.line([(x, TY + DH + 6), (x, DIM_Y + 8)], 150, 1.1)
        dim.line([(x, DIM_Y), (219 - sx * 74, DIM_Y)], 225, 1.3)
        dim.arrow((x, DIM_Y), (x + sx * 20, DIM_Y), 255, 11, 3.6)
    hx = LEFT - 16
    for y in (TY, TY + DH):
        dim.line([(hx - 6, y), (LEFT - 5, y)], 150, 1.0)
    dim.line([(hx, TY), (hx, TY + DH)], 190, 1.1)
    dim.arrow((hx, TY), (hx, TY + 20))
    dim.arrow((hx, TY + DH), (hx, TY + DH - 20))
    mx, my = RIGHT + 16, TY + DH / 2
    dim.circle(mx, my, 8, 170, 1.0)
    dim.line([(mx - 10, my), (mx + 10, my)], 170, 0.9)
    dim.line([(mx, my - 10), (mx, my + 10)], 170, 0.9)
    for i in range(0, 60, 5):  # the hour ticks of the compass track
        dim.line([polar(219, 219, RIM - 8, i * 6), polar(219, 219, RIM, i * 6)], 170, 1.2)
    return tint(ImageChops.lighter(a, dim.a.resize((S, S), Image.LANCZOS)), (255, 255, 255))


def compass(S, s):
    """The arc the compass has drawn this minute, and its pencil point."""
    c = round(S / 2)
    r = round(RIM * s)
    sweep = ('<Transform target="endAngle" value="[SECOND_MILLISECOND] * 6">'
             '<Animation duration="0.1" interpolation="LINEAR" fps="60"/></Transform>')
    q = round(6 * s)
    return (f'<PartDraw x="0" y="0" width="{S}" height="{S}"><Arc centerX="{c}" centerY="{c}" width="{2 * r}" height="{2 * r}" startAngle="0" endAngle="0">'
            f'{sweep}<Stroke color="{cfg(1)}" thickness="{2 * s:g}" cap="BUTT"/></Arc></PartDraw>'
            f'<PartDraw x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}'
            f'<Ellipse x="{c - q}" y="{c - r - q}" width="{2 * q}" height="{2 * q}"><Stroke color="{cfg(1)}" thickness="{1.8 * s:g}"/></Ellipse>'
            f'<Line startX="{c}" startY="{c - r - round(10 * s)}" endX="{c}" endY="{c - r + round(10 * s)}"><Stroke color="{cfg(1)}" thickness="{1.6 * s:g}" cap="BUTT"/></Line>'
            f'</PartDraw>')


def build(S):
    s = S / 438
    imgs = {"paper": paper(S), "grid": grid(S), "draw": drawing(S), "asheet": ambient_sheet(S)}
    di, dxml = time_font("bpd", s, "full")
    ai, axml = time_font("bpa", s, "aod")
    ti, txml, th = ink_font("bpt", 21, 600, s)
    for d_ in (di, ai, ti):
        imgs.update(d_)
    cell_h = imgs["bpd_30"].height
    ink_c = cfg(1)

    def tinted(res):
        i = {"paper": 0, "asheet": 3}.get(res, 1)
        return f'<PartImage x="0" y="0" width="{S}" height="{S}" tintColor="{cfg(i)}"><Image resource="{res}"/></PartImage>'

    def clock(fam):
        w = round((TOTAL + 8) * s)
        x = round(S / 2 - w / 2)
        return time_text("hh:mm", x, round((TY - PY) * s), w, cell_h, fam, cell_h).replace(
            "<DigitalClock ", f'<DigitalClock tintColor="{ink_c}" ', 1)

    def label(cx, cy, w, template, params, align="CENTER", alpha=255):
        x = {"CENTER": cx - w / 2, "START": cx, "END": cx - w}[align]
        return text(round(x * s), round(cy * s - th / 2), round(w * s), th, template, params, size=th, family="bpt",
                    bitmap=True, align=align).replace("<PartText ", f'<PartText tintColor="{ink_c}" ', 1)

    x0, y0, x1, y1 = BLOCK
    cw = (x1 - x0) / 2
    date = lambda: label(219, DIM_Y, 144, "%s %s %s", ["[DAY_OF_WEEK_S]", "[DAY]", "[MONTH_S]"])
    pulse = ('<Condition><Expressions><Expression name="hr">[HEART_RATE] &gt; 0</Expression></Expressions>'
             f'<Compare expression="hr">{label(x0 + cw / 2, y0 + 36.5, cw, "%s", ["[HEART_RATE]"])}</Compare>'
             f'<Default>{label(x0 + cw / 2, y0 + 36.5, cw, "--", [])}</Default></Condition>')
    secs = time_text("ss", round((x0 + cw) * s), round((y0 + 36.5) * s - th / 2), round(cw * s), th, "bpt", th).replace(
        "<DigitalClock ", f'<DigitalClock tintColor="{ink_c}" ', 1)

    configs, strings = theme_config(THEMES, label="Sheet")
    scene = "\n    ".join([
        group("active", S, [
            tinted("paper"), tinted("grid"), tinted("draw"),
            clock("bpd"),
            label(88, 96, 96, "%s%%", ["[BATTERY_PERCENT]"], "START"),
            label(350, 96, 96, "%s", ["[STEP_COUNT]"], "END"),
            date(), pulse, secs, compass(S, s),
        ], "active"),
        group("ambient", S, [tinted("asheet"), clock("bpa").replace(f'tintColor="{ink_c}"', f'tintColor="{cfg(2)}"', 1),
                             f'<Group name="aoddate" x="0" y="0" width="{S}" height="{S}" alpha="170">'
                             + date().replace(f'tintColor="{ink_c}"', f'tintColor="{cfg(2)}"', 1) + '</Group>'], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "bitmap_fonts": "\n    ".join([dxml, axml, txml]),
            "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("blueprint", S, "10:08:32", spec=spec).convert("RGB")
    return spec
