"""Metro: a tiled wall in an old underground station. Glossy bevelled wall tiles carry an inlaid mosaic
panel: the time is set in ivory glass tesserae on a coloured field inside a gold and chequer border.
The date is on an enamel plaque above, the battery on a smaller one below, and one amber tessera goes
round the border once a minute. Fields: cobalt, oxblood, bottle green. Always-on is the same
mosaic with the platform lamps down: solid cream figures, the coloured field a very dark tile texture and a
little light left on the gold border."""
import math
import random

from faces.lib import *
from faces.neon import noise

NAME = "Metro"
CLOCK = "DIGITAL"

# mosaic glass, enamel
THEMES = [
    ("Cobalt", ["#2f64cc", "#2751a6"]),
    ("Oxblood", ["#a52d37", "#85222c"]),
    ("Bottle green", ["#24805a", "#1c6446"]),
]

P = 8                        # tessera pitch (438 units)
COLS, ROWS = 44, 22
X0, Y0 = (438 - COLS * P) // 2, 219 - ROWS * P // 2
DIGIT_COL = [5, 13, 24, 32]
COLON_COL, DIGIT_ROW = 21, 4
H24 = "([IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12])"
IVORY = (243, 234, 210)
GROUT = (44, 40, 38)
GOLD = [(214, 168, 78), (192, 146, 62), (232, 190, 102), (170, 128, 54)]

FIGURES = {
    "0": "..###.. .#####. ###.### ##...## ##...## ##...## ##...## ##...## ##...## ##...## ##...## ###.### .#####. ..###..",
    "1": "...##.. ..###.. .####.. ...##.. ...##.. ...##.. ...##.. ...##.. ...##.. ...##.. ...##.. ...##.. ####### #######",
    "2": "..###.. .#####. ###.### ##...## .....## .....## ....### ...###. ..###.. .###... ###.... ##..... ####### #######",
    "3": "..###.. .#####. ###.### ##...## .....## ....### ..####. ..####. ....### .....## ##...## ###.### .#####. ..###..",
    "4": "....##. ...###. ...###. ..####. ..#.##. .##.##. .##.##. ##..##. ####### ####### ....##. ....##. ....##. ....##.",
    "5": "####### ####### ##..... ##..... ##..... #####.. ######. ....### .....## .....## ##...## ###.### .#####. ..###..",
    "6": "...###. ..####. .###... ##..... ##..... #####.. ######. ###.### ##...## ##...## ##...## ###.### .#####. ..###..",
    "7": "####### ####### .....## .....## ....##. ....##. ....##. ...##.. ...##.. ...##.. ..##... ..##... ..##... ..##...",
    "8": "..###.. .#####. ###.### ##...## ##...## ###.### .#####. .#####. ###.### ##...## ##...## ###.### .#####. ..###..",
}
FIGURES["9"] = FIGURES["6"][::-1]


# ---------------------------------------------------------------- tesserae

def stone(d, x, y, side, colour, rnd, k, gloss=True):
    """One hand-cut piece of glass at (x, y) 438-px-scaled; d draws at k times size."""
    j = lambda: rnd.uniform(-.35, .35)
    pts = [(x + j(), y + j()), (x + side + j(), y + j()), (x + side + j(), y + side + j()), (x + j(), y + side + j())]
    P_ = [(a * k, b * k) for a, b in pts]
    v = rnd.uniform(.88, 1.08)
    col = tuple(max(0, min(255, int(c * v))) for c in colour)
    d.polygon(P_, fill=col + (255,))
    if not gloss:
        return
    w = max(1, int(side * k * .13))
    hi = tuple(min(255, int(c * 1.22 + 26)) for c in col)
    lo = tuple(int(c * .66) for c in col)
    d.line([P_[3], P_[0], P_[1]], fill=hi + (255,), width=w)
    d.line([P_[1], P_[2], P_[3]], fill=lo + (255,), width=w)
    if rnd.random() < .45:  # a glint in the glass
        gx, gy = x + side * rnd.uniform(.2, .45), y + side * rnd.uniform(.2, .4)
        r = side * .11
        d.ellipse([(gx - r) * k, (gy - r) * k, (gx + r) * k, (gy + r) * k], fill=tuple(min(255, c + 70) for c in col) + (255,))


def panel(S):
    """(grey: tinted field, over: ivory and gold border pieces)."""
    s = S / 438
    k = 4
    rnd = random.Random(31)
    pitch = P * s
    grey, dg = canvas(S, k)
    over_, do = canvas(S, k)
    x0, y0 = X0 * s, Y0 * s
    dg.rectangle([x0 * k, y0 * k, (x0 + COLS * pitch) * k, (y0 + ROWS * pitch) * k], fill=(58, 58, 58, 255))
    cloud = noise(COLS, ROWS, 5, 3).load()
    for j in range(ROWS):
        for i in range(COLS):
            x, y = x0 + i * pitch + .5 * s, y0 + j * pitch + .5 * s
            ring = min(i, j, COLS - 1 - i, ROWS - 1 - j)
            side = pitch - 1.1 * s
            if ring == 0:
                stone(do, x, y, side, GOLD[rnd.randrange(4)], rnd, k)
            elif ring == 1 and (i + j) % 2 == 0:
                stone(do, x, y, side, IVORY, rnd, k)
            elif ring == 1:
                v = 112
                stone(dg, x, y, side, (v, v, v), rnd, k)
            else:
                v = 176 + (cloud[i, j] - 128) // 4 + rnd.choice((-22, -9, 0, 0, 8, 17))
                stone(dg, x, y, side, (v, v, v), rnd, k)
    return down(grey, S), down(over_, S)


def figure(rows, s, ambient=False, seed=0):
    k = 4
    W, H = round(7 * P * s), round(14 * P * s)
    im = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rnd = random.Random(500 + seed)
    pitch = P * s
    cells = [(i, j) for j, row in enumerate(rows) for i, c in enumerate(row) if c == "#"]
    cut = 1.05 if ambient else .5       # with the lamps down the joints between the tiles read wider
    bed, glass = ((0, 0, 0), tuple(c * 70 // 100 for c in IVORY)) if ambient else (GROUT, IVORY)
    for i, j in cells:  # its own bed of grout, so the field never peeps through
        d.rectangle([(i * pitch - .2 * s) * k, (j * pitch - .2 * s) * k, ((i + 1) * pitch + .2 * s) * k, ((j + 1) * pitch + .2 * s) * k],
                    fill=bed + (255,))
    for i, j in cells:
        stone(d, i * pitch + cut * s, j * pitch + cut * s, pitch - 2 * cut * s, glass, rnd, k)
    return im.resize((W, H), Image.LANCZOS)


def lamp(s):
    """The amber tessera that marks the seconds."""
    W = round(28 * s)
    k = 4
    halo = Image.new("L", (W, W), 0)
    ImageDraw.Draw(halo).ellipse([W / 2 - 8 * s, W / 2 - 8 * s, W / 2 + 8 * s, W / 2 + 8 * s], fill=230)
    out = tint(halo.filter(ImageFilter.GaussianBlur(3.6 * s)), (255, 150, 20))
    im = Image.new("RGBA", (W * k, W * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = W / 2
    d.rectangle([(c - 5.6 * s) * k, (c - 5.6 * s) * k, (c + 5.6 * s) * k, (c + 5.6 * s) * k], fill=(92, 42, 4, 255))
    stone(d, c - 4.7 * s, c - 4.7 * s, 9.4 * s, (255, 172, 36), random.Random(2), k)
    d.ellipse([(c - 2.4 * s) * k, (c - 2.6 * s) * k, (c + 1.4 * s) * k, (c + 1.2 * s) * k], fill=(255, 248, 208, 255))
    out.alpha_composite(im.resize((W, W), Image.LANCZOS))
    return out


# ---------------------------------------------------------------- always-on

def falloff(S, box, start, across, down_):
    """L ramp over a 438-unit box: what the last lamp, up and to the left, still reaches."""
    s = S / 438
    x0, y0, x1, y1 = box
    n = S // 3
    m = Image.new("L", (n, n), 0)
    px = m.load()
    for y in range(n):
        for x in range(n):
            u = ((x + .5) * S / n / s - x0) / (x1 - x0)
            v = ((y + .5) * S / n / s - y0) / (y1 - y0)
            px[x, y] = int(255 * min(1.0, max(0.0, start - across * u - down_ * v)))
    return m.resize((S, S), Image.BICUBIC)


def night(im, level, ramp, black):
    """The lit artwork turned down along `ramp`; what nears `black` fades out."""
    a = im.getchannel("A")
    rgb = Image.new("RGB", im.size)
    rgb.paste(im.convert("RGB"), (0, 0), a)
    rgb = ImageChops.multiply(rgb.point([round(v * level) for v in range(256)] * 3), Image.merge("RGB", [ramp] * 3))
    lo, hi = black * .6, black * 1.7       # a soft edge, so the light dies away instead of breaking off
    keep = rgb.convert("L").point(lambda v: int(255 * min(1.0, max(0.0, (v - lo) / (hi - lo)))))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(rgb, (0, 0), keep)
    out.putalpha(keep)
    return out


# ---------------------------------------------------------------- the wall

def wall(S):
    """Bevelled white glazed tiles laid half-bond, with the sheen of platform lamps."""
    s = S / 438
    k = 3
    rnd = random.Random(14)
    im = Image.new("RGB", (S * k, S * k), (112, 106, 96))
    d = ImageDraw.Draw(im)
    tw, th, g = 62 * s * k, 31 * s * k, 1.8 * s * k
    b = 5 * s * k
    j0 = -1
    y = (Y0 % 31 - 31) * s * k
    while y < S * k:
        j0 += 1
        x = (219 - 31 - 62 * 4 - (31 if j0 % 2 else 0)) * s * k
        while x < S * k:
            v = rnd.uniform(-7, 6)
            col = lambda dv: tuple(int(max(0, min(255, q + v + dv))) for q in (233, 231, 222))
            x0, y0, x1, y1 = x + g / 2, y + g / 2, x + tw - g / 2, y + th - g / 2
            face = [(x0 + b, y0 + b), (x1 - b, y0 + b), (x1 - b, y1 - b), (x0 + b, y1 - b)]
            d.polygon([(x0, y0), (x1, y0), face[1], face[0]], fill=col(30))
            d.polygon([(x0, y0), face[0], face[3], (x0, y1)], fill=col(10))
            d.polygon([(x1, y0), (x1, y1), face[2], face[1]], fill=col(-42))
            d.polygon([(x0, y1), face[3], face[2], (x1, y1)], fill=col(-66))
            d.polygon(face, fill=col(0))
            # glaze: a bright lick along the upper bevel and a soft window in the face
            d.line([(x0 + b * 1.6, y0 + b * .55), (x0 + tw * rnd.uniform(.35, .7), y0 + b * .55)], fill=(255, 255, 252), width=max(1, int(1.6 * s * k)))
            gx = x0 + b * 1.5 + rnd.uniform(0, tw * .45)
            d.polygon([(gx, y0 + b * 1.2), (gx + tw * .16, y0 + b * 1.2), (gx + tw * .08, y1 - b * 1.3), (gx - tw * .08, y1 - b * 1.3)], fill=col(17))
            d.ellipse([x0 + b * .7, y0 + b * .5, x0 + b * 1.35, y0 + b * 1.1], fill=(255, 255, 255))
            x += tw
        y += th
    im = im.resize((S, S), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.35 * s))
    # crazed glaze and age
    age = ImageChops.add(noise(S, S, 40 * s, 3), noise(S, S, 12 * s, 4), 2).point(lambda v: 255 - max(0, 140 - v) // 3)
    im = ImageChops.multiply(im, Image.merge("RGB", [age, age.point(lambda v: v - (255 - v) // 8), age.point(lambda v: v - (255 - v) // 3)]))
    # lamp light from the upper left, falling into shadow toward the rim
    c = S / 2
    light = Image.new("L", (S, S), 0)
    px = light.load()
    for y in range(S):
        for x in range(S):
            r = math.hypot(x - c, y - c) / c
            r2 = math.hypot(x - S * .28, y - S * .18) / S
            v = 263 - 44 * r2 - 185 * max(0, r - .6) ** 1.5
            px[x, y] = int(max(0, min(255, v)))
    return ImageChops.multiply(im, Image.merge("RGB", [light] * 3)).convert("RGBA")


def moulding(base, S):
    """The dark glazed edging tile framing the mosaic, with its shadow on the wall."""
    s = S / 438
    k = 4
    x0, y0, x1, y1 = X0 * s, Y0 * s, (X0 + COLS * P) * s, (Y0 + ROWS * P) * s

    def box(d, e, col, r=3):
        d.rounded_rectangle([(x0 - e * s) * k, (y0 - e * s) * k, (x1 + e * s) * k, (y1 + e * s) * k], radius=r * s * k, fill=col)
    m, dm = canvas(S, k)
    box(dm, 8, (0, 0, 0, 185), 6)
    sh = ImageChops.offset(down(m, S).getchannel("A"), round(3 * s), round(5 * s)).filter(ImageFilter.GaussianBlur(4 * s))
    base.alpha_composite(tint(sh, (10, 6, 2)))
    lay, d = canvas(S, k)
    box(d, 8, (30, 24, 22, 255), 5)
    box(d, 6.6, (86, 70, 62, 255), 4)
    box(d, 4.6, (44, 34, 30, 255), 3)
    box(d, 1.2, (22, 18, 16, 255), 1)
    base.alpha_composite(down(lay, S))
    hl, d = canvas(S, k)
    d.line([(x0 - 2 * s) * k, (y0 - 5.6 * s) * k, (x0 + 180 * s) * k, (y0 - 5.6 * s) * k], fill=(255, 238, 220, 190), width=int(1.3 * s * k))
    d.line([(x0 - 5.6 * s) * k, (y0 - 2 * s) * k, (x0 - 5.6 * s) * k, (y0 + 90 * s) * k], fill=(255, 238, 220, 120), width=int(1.1 * s * k))
    for i in range(1, 6):  # joints between the lengths of edging
        x = x0 + (x1 - x0) * i / 6
        for ya, yb in ((y0 - 8 * s, y0 - 1 * s), (y1 + 1 * s, y1 + 8 * s)):
            d.line([x * k, ya * k, x * k, yb * k], fill=(12, 9, 8, 255), width=int(1.1 * s * k))
    base.alpha_composite(down(hl, S))


# ---------------------------------------------------------------- enamel plaques

def plaque(base, S, box):
    """(tinted enamel face, untinted white line, screws and chips) for a plaque; its shadow goes on base."""
    s = S / 438
    k = 4
    x0, y0, x1, y1 = box

    def rr(d, e, col, r):
        d.rounded_rectangle([(x0 - e) * s * k, (y0 - e) * s * k, (x1 + e) * s * k, (y1 + e) * s * k], radius=r * s * k, fill=col)
    m, d = canvas(S, k)
    rr(d, 0, (0, 0, 0, 190), 9)
    sh = ImageChops.offset(down(m, S).getchannel("A"), round(3 * s), round(5 * s)).filter(ImageFilter.GaussianBlur(3.5 * s))
    base.alpha_composite(tint(sh, (16, 10, 4)))
    face, d = canvas(S, k)
    rr(d, 0, (150, 150, 150, 255), 9)
    rr(d, -1.6, (255, 255, 255, 255), 8)
    rr(d, -3.4, (232, 232, 232, 255), 6)
    face = down(face, S)
    gloss = Image.new("L", (S, S), 0)
    ImageDraw.Draw(gloss).ellipse([(x0 - 40) * s, (y0 - 34) * s, (x1 - 10) * s, (y0 + (y1 - y0) * .5) * s], fill=60)
    gloss = ImageChops.multiply(gloss.filter(ImageFilter.GaussianBlur(3 * s)), face.getchannel("A"))
    top, d = canvas(S, k)
    d.rounded_rectangle([(x0 + 4.5) * s * k, (y0 + 4.5) * s * k, (x1 - 4.5) * s * k, (y1 - 4.5) * s * k], radius=5 * s * k,
                        outline=IVORY + (255,), width=int(2 * s * k))
    cy = (y0 + y1) / 2
    for x in (x0 + 12.5, x1 - 12.5):
        for r, col, o in ((4.4, (30, 22, 18, 255), .9), (3.7, (168, 162, 150, 255), 0), (2.2, (210, 206, 194, 255), -.6)):
            d.ellipse([(x - r + o) * s * k, (cy - r + o) * s * k, (x + r + o) * s * k, (cy + r + o) * s * k], fill=col)
        d.line([(x - 2.4) * s * k, (cy + 1.6) * s * k, (x + 2.4) * s * k, (cy - 1.6) * s * k], fill=(56, 48, 42, 255), width=int(1.3 * s * k))
    rnd = random.Random(int(x0 + y0))
    for _ in range(4):  # chipped enamel on the rim
        x, y = rnd.choice((rnd.uniform(x0 + 7, x0 + 22), rnd.uniform(x1 - 22, x1 - 7))), rnd.choice((y0 + 1.5, y1 - 1.5))
        for r, col, o in ((1.5, (20, 14, 12, 255), 0), (.7, (112, 58, 28, 255), .2)):
            d.ellipse([(x - r * 1.5 + o) * s * k, (y - r * .7 + o) * s * k, (x + r * 1.5 + o) * s * k, (y + r * .7 + o) * s * k], fill=col)
    top = down(top, S)
    shine = tint(gloss, (255, 255, 255))
    shine.alpha_composite(top)
    return face, shine


DATE_BOX = (103, 57, 335, 107)
BAT_BOX = (158, 320, 280, 368)
DATE_CHARS = "".join(sorted(set("SunMonTueWedThuFriSatJanFebMarAprMayJunJulAugSepOctNovDec0123456789 ")))


def enamel_font(name, chars, size, s, colour, pad_h=8):
    f = font("Outfit", size * s * 4, wght=700)
    cap = f.getbbox("H", anchor="ls")
    h = round((size + pad_h) * s)
    imgs, rows = {}, []
    for ch in chars:
        src = ch.upper()
        adv = max(1, round(f.getlength(src) / 4 + 1.2 * s))
        big = Image.new("L", (adv * 4, h * 4), 0)
        ImageDraw.Draw(big).text((adv * 2, h * 2 - (cap[1] + cap[3]) / 2), src, font=f, fill=255, anchor="ms")
        key = f"{name}_{ord(ch):x}"
        imgs[key] = tint(big.resize((adv, h), Image.LANCZOS), colour)
        rows.append(f'<Character name="{ch}" resource="{key}" width="{adv}" height="{h}"/>')
    return imgs, f'<BitmapFont name="{name}">\n      ' + "\n      ".join(rows) + "\n    </BitmapFont>", h


# ---------------------------------------------------------------- face

def build(S):
    s = S / 438
    R = lambda v: round(v * s)
    base = wall(S)
    moulding(base, S)
    grey, border = panel(S)
    date_face, date_top = plaque(base, S, DATE_BOX)
    bat_face, bat_top = plaque(base, S, BAT_BOX)
    enamel_ = date_face.copy()
    enamel_.alpha_composite(bat_face)
    trim = border.copy()
    trim.alpha_composite(date_top)
    trim.alpha_composite(bat_top)
    imgs = {"metro_wall": circle_clip(base), "metro_field": grey, "metro_trim": trim, "metro_enamel": enamel_}

    cv_w, cv_h = R(7 * P), R(14 * P)
    fonts = []
    for kind, amb in (("d", False), ("a", True)):
        rows = []
        for n, fig in FIGURES.items():
            imgs[f"metro_{kind}{n}"] = figure(fig.split(), s, amb, int(n))
            rows.append(f'<Character name="{n}" resource="metro_{kind}{n}" width="{cv_w}" height="{cv_h}"/>')
        fonts.append(f'<BitmapFont name="metro{kind}">\n      ' + "\n      ".join(rows) + "\n    </BitmapFont>")
    colon_rows = ["##" if j in (3, 4, 9, 10) else ".." for j in range(14)]
    for kind, amb in (("d", False), ("a", True)):
        big = figure(colon_rows, s, amb, 11)
        imgs[f"metro_colon_{kind}"] = big.crop((0, 0, R(2 * P), cv_h))

    di, dx, dh = enamel_font("mtd", DATE_CHARS, 27, s, IVORY)
    bi, bx, bh = enamel_font("mtb", "0123456789%", 24, s, IVORY)
    ai, ax, _ = enamel_font("mta", DATE_CHARS, 27, s, (172, 166, 148))
    imgs.update(di)
    imgs.update(bi)
    imgs.update(ai)
    date_y = round((DATE_BOX[1] + DATE_BOX[3]) / 2 * s - dh / 2)
    bat_y = round((BAT_BOX[1] + 20) * s - bh / 2)

    pos = [(R(X0 + c * P), R(Y0 + DIGIT_ROW * P)) for c in DIGIT_COL]
    colon_xy = (R(X0 + COLON_COL * P), R(Y0 + DIGIT_ROW * P))
    shift = R(4 * P)

    # battery: ten little stones under the figure
    seg = []
    for i in range(10):
        x = 219 - 30 + i * 6
        seg.append((R(x + .8), R(BAT_BOX[3] - 14), R(4.6), R(5)))
    for name, col, a in (("metro_seg", IVORY, 255), ("metro_seg0", (12, 10, 8), 120)):
        imgs[name] = Image.new("RGBA", (seg[0][2], seg[0][3]), col + (a,))

    def img(res, x, y, w, h, tintc=None, expr=None, alpha=255):
        t = f' tintColor="{tintc}"' if tintc else ""
        e = f'<Transform target="alpha" value="{xml_escape(expr)}"/>' if expr else ""
        return f'<PartImage x="{x}" y="{y}" width="{w}" height="{h}" alpha="{alpha}"{t}>{e}<Image resource="{res}"/></PartImage>'

    def full(res, tintc=None):
        return img(res, 0, 0, S, S, tintc)

    def time_parts(kind):
        out = []
        for p, expr in enumerate((f"floor({H24} / 10)", f"{H24} % 10", "floor([MINUTE] / 10)", "[MINUTE] % 10")):
            x, y = pos[p]
            t = text(x, y, cv_w, cv_h, "%d", [expr], size=cv_h, family=f"metro{kind}", bitmap=True)
            if p == 0:  # no leading zero on a 12 h watch
                e = "[IS_24_HOUR_MODE] ? 255 : ([HOUR_1_12] < 10 ? 0 : 255)"
                t = t.replace("<Text ", f'<Transform target="alpha" value="{xml_escape(e)}"/><Text ', 1)
            out.append(t)
        out.append(img(f"metro_colon_{kind}", colon_xy[0], colon_xy[1], R(2 * P), cv_h))
        e = f"[IS_24_HOUR_MODE] ? 0 : ([HOUR_1_12] < 10 ? {-shift} : 0)"
        return (f'<Group name="time_{kind}" x="0" y="0" width="{S}" height="{S}"><Transform target="x" value="{xml_escape(e)}"/>\n      '
                + "\n      ".join(out) + "</Group>")

    def date_text(fam):
        return text(0, date_y, S, dh, "%s %s %s", ["[DAY_OF_WEEK_S]", "[DAY]", "[MONTH_S]"], size=dh, family=fam, bitmap=True)

    battery = text(R(BAT_BOX[0]), bat_y, R(BAT_BOX[2]) - R(BAT_BOX[0]), bh, "%s%%", ["[BATTERY_PERCENT]"], size=bh, family="mtb", bitmap=True)
    segs = [img("metro_seg0", *q) for q in seg]
    segs += [img("metro_seg", *q, expr=f"[BATTERY_PERCENT] > {i * 10} ? 255 : 0", alpha=0) for i, q in enumerate(seg)]

    # the lamp runs round the chequer ring: along the top, down, back along the bottom and up
    imgs["metro_lamp"] = lamp(s)
    lw = imgs["metro_lamp"].width
    run_w, run_h = (COLS - 3) * P * s, (ROWS - 3) * P * s
    lx, ly = round((X0 + 1.5 * P) * s - lw / 2), round((Y0 + 1.5 * P) * s - lw / 2)
    total = 2 * (run_w + run_h)
    d_ = f"[SECOND_MILLISECOND] * {total / 60:.4f}"
    ex = f"{lx} + clamp({d_}, 0, {run_w:.1f}) - clamp({d_} - {run_w + run_h:.1f}, 0, {run_w:.1f})"
    ey = f"{ly} + clamp({d_} - {run_w:.1f}, 0, {run_h:.1f}) - clamp({d_} - {2 * run_w + run_h:.1f}, 0, {run_h:.1f})"
    ease = '<Animation duration="0.1" interpolation="LINEAR"/>'
    seconds = (f'<Group name="lamp" x="{lx}" y="{ly}" width="{lw}" height="{lw}">'
               f'<Transform target="x" value="{xml_escape(ex)}">{ease}</Transform>'
               f'<Transform target="y" value="{xml_escape(ey)}">{ease}</Transform>'
               f'{part_image("metro_lamp", 0, 0, lw, lw)}</Group>')

    panel_box = (X0, Y0, X0 + COLS * P, Y0 + ROWS * P)
    imgs["metro_field_a"] = night(grey, .27, falloff(S, panel_box, 1.18, .32, .76), 19)
    imgs["metro_trim_a"] = night(border, .52, falloff(S, panel_box, .9, .12, 1.0), 16)
    imgs["metro_enamel_a"] = night(date_face, .25, falloff(S, DATE_BOX, 1.2, .5, .5), 24)
    active = [full("metro_wall"), full("metro_field", cfg(0)), full("metro_enamel", cfg(1)), full("metro_trim"),
              time_parts("d"), date_text("mtd"), battery, *segs, seconds]
    ambient = [full("metro_field_a", cfg(0)), full("metro_enamel_a", cfg(1)), full("metro_trim_a"), time_parts("a"),
               date_text("mta")]
    scene = "\n    ".join([group("active", S, active, "active"), group("ambient", S, ambient, "ambient")])

    # picker thumbnail
    def mul(im, col):
        return Image.merge("RGBA", [c.point(lambda v, m=m: v * m // 255) for c, m in zip(im.split(), hexrgb(col) + (255,))])
    prev = imgs["metro_wall"].copy()
    glass, enam = THEMES[0][1]
    prev.alpha_composite(mul(grey, glass))
    prev.alpha_composite(mul(enamel_, enam))
    prev.alpha_composite(trim)
    for p, n in enumerate("1008"):
        prev.alpha_composite(imgs[f"metro_d{n}"], pos[p])
    prev.alpha_composite(imgs["metro_colon_d"], colon_xy)

    def run(table, prefix, txt, y):
        gl = [table[f"{prefix}_{ord(c):x}"] for c in txt]
        x = round(S / 2 - sum(g.width for g in gl) / 2)
        for g in gl:
            prev.alpha_composite(g, (x, y))
            x += g.width
    run(di, "mtd", "Fri 18 Dec", date_y)
    run(bi, "mtb", "74%", bat_y)
    for i, q in enumerate(seg):
        prev.alpha_composite(imgs["metro_seg" if i < 8 else "metro_seg0"], q[:2])
    prev.alpha_composite(imgs["metro_lamp"], (round(lx + run_w), round(ly + run_h * .4)))

    configs, strings = theme_config(THEMES, label="Glass")
    return {"images": imgs, "scene": scene, "bitmap_fonts": "\n    ".join(fonts + [dx, bx, ax]),
            "preview": circle_clip(prev).convert("RGB"), "configs": configs, "strings": strings}
