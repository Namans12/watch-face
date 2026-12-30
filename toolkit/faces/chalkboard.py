"""Chalkboard: a cafe menu board in a worn round wooden frame. The time is hand-lettered in chalk; the
date, battery and steps are written up as menu items with dotted leaders that run to meet each value.
A steaming cup and a sprig are drawn in coloured chalk and a stub of chalk travels round the edge once a
minute. Boards: slate, green, navy. Always-on is the same board with the lamp out: the chalk figures, cup and
rule dimmed where they stand, and a little warm light left on the frame at the upper left."""
import math

from faces.lib import *
from faces.neon import A, LETTERS, fillet, noise

NAME = "Chalkboard"
CLOCK = "DIGITAL"

# board, coloured chalk
THEMES = [
    ("Slate", ["#596069", "#f2cf72"]),
    ("Green board", ["#41745a", "#f7d27e"]),
    ("Navy", ["#3b5590", "#f4ad8c"]),
]

K = 3
CHALK = (240, 238, 230)
DW, DH, PAD, GAP = 56, 98, 13, 17
COLON_W = 16
TIME_Y = 104
TOTAL = 4 * DW + 2 * GAP + 2 * 17 + COLON_W
X0 = (438 - TOTAL) // 2
DIGIT_X = [X0, X0 + DW + GAP, X0 + 2 * DW + GAP + 34 + COLON_W, X0 + 3 * DW + 2 * GAP + 34 + COLON_W]
COLON_X = X0 + 2 * DW + GAP + 17 + COLON_W // 2
H24 = "([IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12])"

LEFT, RIGHT = 90, 348
ROWS = [245, 278, 311]
CAP, ADV = 19, 14

DIGITS = {
    "0": [A(.5, .5, .5, .5, -28, 344)],
    "1": [[(.16, .22), (.58, 0), (.55, 1)], [(.2, 1), (.92, .985)]],
    "2": [A(.5, .27, .48, .27, -82, 112) + [(.03, 1), (1, .975)]],
    "3": [A(.46, .25, .46, .25, -72, 176) + A(.47, .745, .52, .255, -2, 256)],
    "4": [[(.72, 1), (.7, 0), (0, .69), (1.02, .665)]],
    "5": [[(.92, .0), (.16, .02), (.09, .45)] + A(.47, .69, .5, .31, -48, 236)],
    "6": [[(.83, .03), (.6, .0), (.34, .11), (.12, .34), (.01, .67)] + A(.5, .71, .49, .29, 270, -76)],
    "7": [[(.01, .03), (.98, .0), (.38, 1)]],
    "8": [A(.5, .745, .5, .255, 180, 315) + [(.5, .49)] + A(.5, .245, .43, .245, 134, -134)
          + [(.5, .49)] + A(.5, .745, .5, .255, 45, 194)],
    "9": [A(.49, .3, .48, .3, 82, -268) + [(.97, .34), (.93, .6), (.78, .84), (.5, 1)]],
}


# ---------------------------------------------------------------- chalk

def grain(w, h, seed, s):
    """Where the slate's tooth takes the chalk: mostly solid, broken by fine pits and dry streaks."""
    a = noise(w, h, 1.35 * s, seed).point(lambda v: 115 if v < 56 else (195 if v < 94 else 255))
    b = noise(w, h, 6 * s, seed + 1).point(lambda v: max(180, min(255, 122 + v)))
    return ImageChops.multiply(a, b)


def chalk_mask(W, H, paths, width, s, seed, wobble=1.0):
    """L mask of hand strokes. paths and width are in final pixels; pressure and line both wander a little."""
    m = Image.new("L", (W * K, H * K), 0)
    d = ImageDraw.Draw(m)
    rnd = random.Random(seed)
    for p in paths:
        p1, p2 = rnd.uniform(0, 6.3), rnd.uniform(0, 6.3)
        run = 0.0
        for (ax, ay), (bx, by) in zip(p, p[1:]):
            l = math.hypot(bx - ax, by - ay)
            if l <= 0:
                continue
            n = max(1, int(l / (0.6 * s)))
            nx, ny = -(by - ay) / l, (bx - ax) / l
            for i in range(n):
                t = i / n
                at = run + l * t
                off = wobble * s * (0.55 * math.sin(at / (17 * s) + p1) + 0.25 * math.sin(at / (6.5 * s) + p2))
                r = width / 2 * (1 + 0.11 * math.sin(at / (23 * s) + p2) + 0.06 * math.sin(at / (5 * s) + p1))
                x, y = (ax + (bx - ax) * t + nx * off) * K, (ay + (by - ay) * t + ny * off) * K
                d.ellipse([x - r * K, y - r * K, x + r * K, y + r * K], fill=255)
            run += l
    return m.resize((W, H), Image.LANCZOS)


def chalk(mask, seed, s, colour=(255, 255, 255), dust=0.28, strength=1.0):
    g = grain(mask.width, mask.height, seed, s)
    body = ImageChops.multiply(mask, g)
    if strength != 1.0:
        body = body.point(lambda v: int(v * strength))
    halo = mask.filter(ImageFilter.GaussianBlur(2.2 * s)).point(lambda v: int(v * dust * strength))
    halo = ImageChops.multiply(halo, noise(mask.width, mask.height, 2 * s, seed + 7).point(lambda v: min(255, v + 60)))
    return tint(ImageChops.screen(body, halo), colour)


def place(paths, x, y, w, h, radius, s):
    return [[(a * s, b * s) for a, b in fillet([(x + px * w, y + py * h) for px, py in p], radius)] for p in paths]


def digit_image(n, s, seed, width=12.5, strength=1.0, colour=CHALK, dust=0.28):
    W, H = round((DW + 2 * PAD) * s), round((DH + 2 * PAD) * s)
    paths = place(DIGITS[n], PAD, PAD, DW, DH, 11, s)
    m = chalk_mask(W, H, paths, width * s, s, seed)
    if width > 8:  # the figure was gone over twice: a lighter pass slightly off the first
        second = [[(x + 2.2 * s, y - 1.4 * s) for x, y in p] for p in paths]
        m = ImageChops.lighter(m, chalk_mask(W, H, second, width * .42 * s, s, seed + 50, 1.6).point(lambda v: v * 170 // 255))
    return chalk(m, seed, s, colour, dust, strength)


def letter_paths(ch, x, y, w, h):
    u = ch.upper()
    if u == " ":
        return []
    if u == "%":
        return [A(x + w * .2, y + h * .2, w * .2, h * .18, -40, 320, 16), A(x + w * .8, y + h * .8, w * .2, h * .18, -40, 320, 16),
                [(x + w * .92, y), (x + w * .08, y + h)]]
    if u.isdigit():
        src = DIGITS[u]
        if u == "1":
            src = [[(.15, .2), (.62, 0), (.6, 1)]]
    else:
        src = LETTERS[u]
    if u == "I":
        x, w = x + w * .0, w
    return [fillet([(x + a * w, y + b * h) for a, b in p], h * .13) for p in src]


def chalk_font(name, chars, s, width=2.9, strength=1.0):
    """Monospaced hand capitals (lower case shares them), so dotted leaders can meet them exactly."""
    cw, ch = round(ADV * s), round((CAP + 10) * s)
    imgs, rows = {}, []
    for c in chars:
        paths = letter_paths(c, 2.3, 5, ADV - 4.6, CAP)
        key = f"{name}_{ord(c):x}"
        if paths:
            px = [[(a * s, b * s) for a, b in p] for p in paths]
            seed = 300 + ord(c.upper())
            im = chalk(chalk_mask(cw, ch, px, width * s, s, seed, 0.5), seed, s, (255, 255, 255), 0.2, strength)
        else:
            im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        imgs[key] = im
        rows.append(f'<Character name="{c}" resource="{key}" width="{cw}" height="{ch}"/>')
    return imgs, f'<BitmapFont name="{name}">\n      ' + "\n      ".join(rows) + "\n    </BitmapFont>", ch


# ---------------------------------------------------------------- board and frame

def board(S):
    """Greyscale slate (tinted to the board colour): mottling, the sweeps of an old wipe, pale dust."""
    s = S / 438
    c = S / 2
    base = ImageChops.add(noise(S, S, 70 * s, 1), noise(S, S, 16 * s, 2), 2).point(lambda v: 150 + (v - 128) // 4)
    base = ImageChops.add(base, noise(S, S, 2 * s, 3).point(lambda v: 128 + (v - 128) // 9), 1, -128)
    # wiped haze: broad arcs of smeared chalk, streaked along the direction of the duster
    haze = Image.new("L", (S, S), 0)
    rnd = random.Random(5)
    for cx, cy, rx, ry, a, v, rot in ((150, 120, 150, 52, 0, 40, -16), (290, 280, 150, 60, 0, 32, -22),
                                       (140, 340, 110, 40, 0, 28, 12), (320, 110, 90, 44, 0, 24, 24)):
        W = round(2 * rx * s)
        H = round(2 * ry * s)
        streak = noise(W, H, 46 * s, rnd.randrange(999), 4.5 * s).point(lambda q, v=v: max(0, min(255, int((q - 70) * v / 90))))
        oval = Image.new("L", (W, H), 0)
        ImageDraw.Draw(oval).ellipse([W * .08, H * .12, W * .92, H * .88], fill=255)
        piece = ImageChops.multiply(streak.filter(ImageFilter.GaussianBlur(1.6 * s)), oval.filter(ImageFilter.GaussianBlur(H * .12)))
        lay = Image.new("L", (S, S), 0)
        lay.paste(piece.rotate(-rot, resample=Image.BICUBIC, expand=True), (round((cx - rx) * s), round((cy - ry) * s)))
        haze = ImageChops.screen(haze, lay)
    base = ImageChops.add(base, haze)
    d = ImageDraw.Draw(base)
    for _ in range(420):  # specks of dust
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        d.point((x, y), fill=rnd.randint(185, 250))
    # the frame shades the board's edge
    sh = Image.new("L", (S, S), 0)
    ImageDraw.Draw(sh).ellipse([c - 201 * s + 3 * s, c - 201 * s + 5 * s, c + 201 * s + 3 * s, c + 201 * s + 5 * s], fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(7 * s)).point(lambda v: 95 + v * 160 // 255)
    base = ImageChops.multiply(base, sh)
    return Image.merge("RGB", [base] * 3)


def frame(S):
    """Turned oak ring: grain running round the circle, four mitred joints, rubbed-pale high spots."""
    s = S / 438
    c = S / 2
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    px = out.load()
    rnd = random.Random(8)
    TW, TH = 1400, 64
    tex = ImageChops.add(noise(TW, TH, 70, 21, 2.0), noise(TW, TH, 22, 22, 1.1), 2)
    tex = ImageChops.add(tex, noise(TW, TH, 3, 23, 1.3).point(lambda v: 128 + (v - 128) // 3), 1, -128).load()
    wear = noise(TW, TH, 38, 24, 9).load()
    ri, ro = 200 * s, c
    light = math.radians(-135)
    cols = [(46, 26, 13), (104, 64, 33), (168, 116, 66), (214, 170, 112)]
    for y in range(S):
        for x in range(S):
            dx, dy = x + .5 - c, y + .5 - c
            r = math.hypot(dx, dy)
            if r < ri - 1:
                continue
            a = math.atan2(dy, dx)
            seg = int(((a + math.pi) / (math.pi / 2) + 0.5) % 4)
            tx = int((a / (2 * math.pi) * TW + seg * 377) % TW)
            u = min(1.0, max(0.0, (r - ri) / (ro - ri)))
            g = (tex[tx, min(TH - 1, max(0, int(u * TH * .9 + seg * 3)))] - 128) * 1.7
            face = math.cos(a - light)
            v = 1.0 + g / 118
            # rounded profile: lip, flat, outer roll
            if u < .16:
                v *= 0.55 + 0.9 * max(0, -face)
            elif u < .3:
                v *= 1.05 + .45 * max(0, -face)
            elif u > .72:
                v *= 0.62 + .5 * max(0, face)
            else:
                v *= 0.94 + .2 * face
            v += max(0, wear[tx, int(u * (TH - 1))] - 168) / 90 * (1 if .18 < u < .5 else .35)
            v = max(0, min(2.99, v))
            i = int(v)
            f = v - i
            col = [cols[i][j] + (cols[min(3, i + 1)][j] - cols[i][j]) * f for j in range(3)]
            joint = abs(((a - math.pi / 4) % (math.pi / 2)) - math.pi / 4)
            joint = (math.pi / 4 - joint) * r
            if joint < 1.1 * s:
                col = [q * .38 for q in col]
            elif joint < 2.2 * s:
                col = [min(255, q * 1.18) for q in col]
            alpha = int(255 * max(0, min(1, r - ri + 1)))
            px[x, y] = (int(col[0]), int(col[1]), int(col[2]), alpha)
    k = 4
    lay, d = canvas(S, k)
    for deg in (45, 135, 225, 315):  # a brass pin beside each joint
        x, y = polar(c, c, 209.5 * s, deg + 3.6)
        for rr, col in ((3.4, (60, 36, 14, 255)), (2.6, (190, 146, 74, 255))):
            d.ellipse([(x - rr * s) * k, (y - rr * s) * k, (x + rr * s) * k, (y + rr * s) * k], fill=col)
        d.ellipse([(x - 1.8 * s) * k, (y - 1.8 * s) * k, (x - .2 * s) * k, (y - .2 * s) * k], fill=(255, 232, 176, 255))
    out.alpha_composite(down(lay, S))
    return out


# ---------------------------------------------------------------- drawings

def bez(p0, p1, p2, p3, n=30):
    return [tuple((1 - t) ** 3 * p0[j] + 3 * (1 - t) ** 2 * t * p1[j] + 3 * (1 - t) * t * t * p2[j] + t ** 3 * p3[j]
                  for j in (0, 1)) for t in (i / n for i in range(n + 1))]


def drawing(S, paths, width, seed, fills=(), wobble=0.35, strength=1.0):
    """Chalk line art (438 units), with optional hatched fills [(polygon, strength)]."""
    s = S / 438
    px = [[(a * s, b * s) for a, b in p] for p in paths]
    m = chalk_mask(S, S, px, width * s, s, seed, wobble)
    for poly, v in fills:
        area = Image.new("L", (S * K, S * K), 0)
        ImageDraw.Draw(area).polygon([(a * s * K, b * s * K) for a, b in poly], fill=255)
        hatch = Image.new("L", (S * K, S * K), 0)
        hd = ImageDraw.Draw(hatch)
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        x = min(xs) - (max(ys) - min(ys))
        while x < max(xs):
            hd.line([(x * s * K, max(ys) * s * K), ((x + max(ys) - min(ys)) * s * K, min(ys) * s * K)], fill=v, width=int(1.7 * s * K))
            x += 3.6
        m = ImageChops.lighter(m, ImageChops.multiply(hatch, area).resize((S, S), Image.LANCZOS))
    return chalk(m, seed, s, (255, 255, 255), 0.2, strength)


def cup_art(S):
    """Cup and saucer with a swirl each side."""
    cx = 219
    body = [(cx - 22, 62)] + bez((cx - 22, 62), (cx - 21, 79), (cx - 12, 86), (cx - 3, 86)) + bez((cx - 3, 86), (cx + 10, 87), (cx + 19, 77), (cx + 20, 62))
    rim = A(cx - 1, 62, 21, 3.6, 0, 372, 40)
    handle = bez((cx + 19, 66), (cx + 33, 62), (cx + 33, 80), (cx + 15, 79))
    saucer = bez((cx - 33, 88), (cx - 18, 97), (cx + 17, 97), (cx + 32, 88))
    foot = [(cx - 14, 87), (cx + 12, 87)]
    paths = [body, rim, handle, saucer, foot]
    for sg in (-1, 1):
        m = lambda p: [(cx + sg * a, b) for a, b in p]
        paths.append(m(bez((44, 77), (64, 63), (88, 87), (106, 74)) + bez((106, 74), (117, 65), (103, 55), (98, 65)) + bez((98, 65), (96, 70), (102, 74), (105, 69))))
        paths.append(m([(52, 87), (86, 87)]))
    fill = [(cx - 19, 68), (cx + 17, 68), (cx + 12, 79), (cx, 84), (cx - 13, 80)]
    return drawing(S, paths, 2.6, 41, fills=[(fill, 190)])


def steam_art(S):
    cx = 219
    wisps = [bez((cx - 9 + dx, 55 - dy), (cx - 18 + dx, 48 - dy), (cx + dx, 44 - dy), (cx - 8 + dx, 34 - dy)) for dx, dy in ((0, 0), (10, 4), (20, 0))]
    return drawing(S, wisps, 2.3, 43, strength=.9)


def leaf(x, y, ang, ln, wd):
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    P = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)
    top = bez(P(0, 0), P(ln * .25, -wd), P(ln * .7, -wd * .8), P(ln, 0), 16)
    bot = bez(P(ln, 0), P(ln * .7, wd * .8), P(ln * .25, wd), P(0, 0), 16)
    return top + bot[1:], [P(1, 0), P(ln * .66, 0)]


def sprig_art(S):
    stem = bez((166, 372), (192, 354), (232, 376), (274, 356))
    paths, fills = [stem], []
    for t, side, ln in ((4, -1, 18), (7, 1, 17), (12, -1, 19), (16, 1, 18), (21, -1, 17), (25, 1, 15), (29, -1, 13)):
        x, y = stem[t]
        x2, y2 = stem[min(30, t + 1)] if t < 30 else (x * 2 - stem[t - 1][0], y * 2 - stem[t - 1][1])
        if t >= 30 or (x2, y2) == (x, y):
            x2, y2 = x + 10, y - 5
        a = math.degrees(math.atan2(y2 - y, x2 - x))
        outline, rib = leaf(x, y, a + side * (38 if t < 29 else 4), ln, ln * .36)
        paths += [outline, rib]
        fills.append((outline, 120))
    art = drawing(S, paths, 1.9, 47, fills=fills, wobble=.2)
    box = art.getchannel("A").point(lambda v: 255 if v > 90 else 0).getbbox()
    out = Image.new("RGBA", art.size, (0, 0, 0, 0))
    out.paste(art, (round((S - box[0] - box[2]) / 2), 0))
    return out


def rules_art(S):
    """The divider under the time: two hand-ruled lines meeting a diamond."""
    paths = [bez((98, 225), (130, 223.5), (170, 226), (204, 224.5)), bez((234, 224.5), (270, 226), (308, 223.5), (340, 225)),
             [(219, 219), (225, 225), (219, 231), (213, 225), (219, 219)]]
    return drawing(S, paths, 2.3, 53, fills=[([(219, 221), (223, 225), (219, 229), (215, 225)], 230)])


def dots(S, xs, y, seed):
    """Leader dots at the given x positions (438 units)."""
    s = S / 438
    k = 4
    lay, d = canvas(S, k)
    rnd = random.Random(seed)
    for x in xs:
        jx, jy, r = rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), rnd.uniform(1.25, 1.65)
        d.ellipse([(x + jx - r) * s * k, (y + jy - r) * s * k, (x + jx + r) * s * k, (y + jy + r) * s * k], fill=(255, 255, 255, 215))
    a = down(lay, S).getchannel("A")
    return tint(ImageChops.multiply(a, grain(S, S, seed, s)), CHALK)


def stick(S):
    """The stub of chalk that marks the seconds, pointing in from the frame at 12."""
    s = S / 438
    c = S / 2
    k = 5
    lay, d = canvas(S, k)

    def rr(x0, y0, x1, y1, r, col):
        d.rounded_rectangle([(c + x0 * s) * k, y0 * s * k, (c + x1 * s) * k, y1 * s * k], radius=r * s * k, fill=col)
    rr(-2, 25, 6.5, 41, 2, (0, 0, 0, 105))
    rr(-4, 21, 4, 38, 1.8, (233, 228, 214, 255))
    rr(1.2, 21.6, 3.4, 37.4, .8, (184, 176, 160, 255))
    rr(-3, 22, -1.4, 37, .7, (255, 253, 246, 255))
    rr(-4, 21, 4, 24.5, 1.6, (214, 207, 190, 255))
    im = down(lay, S)
    im.putalpha(ImageChops.multiply(im.getchannel("A"), noise(S, S, 1.4 * s, 61).point(lambda v: min(255, 185 + v // 2))))
    return im


# ---------------------------------------------------------------- always-on

NIGHT = (182, 179, 170)     # the big figures with the lamp out


def dimmed(im, level):
    """The same chalk, only fainter; what would be all but black is left black."""
    out = im.copy()
    out.putalpha(im.getchannel("A").point(lambda v: int(v * level) if v * level >= 10 else 0))
    return out


def frame_night(oak):
    """Lamp light still caught by the upper left of the frame, gone before it reaches the other side."""
    S = oak.width
    c = S / 2
    n = S // 3
    m = Image.new("L", (n, n), 0)
    px = m.load()
    for y in range(n):
        for x in range(n):
            a = math.atan2((y + .5) * S / n - c, (x + .5) * S / n - c)
            px[x, y] = int(255 * max(0.0, math.cos(a + math.radians(135))) ** 5)
    low = lights_down(oak, level=.36, black=.17, sat=1.0)
    out = Image.new("RGB", oak.size)
    out.paste(low.convert("RGB"), (0, 0), oak.getchannel("A"))
    out = ImageChops.multiply(out, Image.merge("RGB", [m.resize((S, S), Image.BICUBIC)] * 3))
    keep = out.convert("L").point(lambda v: 255 if v >= 9 else 0)
    out = out.convert("RGBA")
    out.putalpha(keep)
    return out


# ---------------------------------------------------------------- face

def build(S):
    s = S / 438
    R = lambda v: round(v * s)
    imgs = {"chalk_board": board(S), "chalk_frame": frame(S), "chalk_cup": cup_art(S), "chalk_steam": steam_art(S),
            "chalk_sprig": sprig_art(S), "chalk_rules": rules_art(S), "chalk_stick": stick(S)}

    # big figures
    cv_w, cv_h = R(DW + 2 * PAD), R(DH + 2 * PAD)
    dfx = []
    for kind, args in (("d", {}), ("a", {"dust": 0.0, "colour": NIGHT})):
        rows = []
        for n in DIGITS:
            imgs[f"chalk_{kind}{n}"] = digit_image(n, s, 100 + int(n), **args)
            rows.append(f'<Character name="{n}" resource="chalk_{kind}{n}" width="{cv_w}" height="{cv_h}"/>')
        dfx.append(f'<BitmapFont name="chalk{kind}">\n      ' + "\n      ".join(rows) + "\n    </BitmapFont>")
    for key, colour, dust in (("chalk_colon", CHALK, .2), ("chalk_colon_a", NIGHT, 0.0)):
        W, H = R(COLON_W + 2 * PAD), cv_h
        paths = []
        for f in (.3, .7):
            cx, cy = PAD + COLON_W / 2, PAD + DH * f
            r0 = 5.5
            spiral = [(cx + math.cos(i / 4) * r0 * (1 - i / 70), cy + math.sin(i / 4) * r0 * (1 - i / 70)) for i in range(60)]
            paths.append([(a * s, b * s) for a, b in spiral])
        imgs[key] = chalk(chalk_mask(W, H, paths, 4.8 * s, s, 77, .2), 77, s, colour, dust)
    pos = [(R(x - PAD), R(TIME_Y - PAD)) for x in DIGIT_X]
    colon_xy = (R(COLON_X - COLON_W / 2 - PAD), R(TIME_Y - PAD))
    shift = R((DW + GAP) / 2)

    # menu lines
    chars = "".join(sorted(set("SunMonTueWedThuFriSatJanFebMarAprMayJunJulAugSepOctNovDecDATEBATTERYSTEPS0123456789% ")))
    fi, fx, fh = chalk_font("chm", chars, s)
    ai, ax, _ = chalk_font("chx", chars, s, strength=.66)
    imgs.update(fi)
    imgs.update(ai)
    adv = round(ADV * s)
    right = R(RIGHT)

    labels = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    def run(dst, table, prefix, txt, x, y, col=None):
        for ch in txt:
            g = table[f"{prefix}_{ord(ch):x}"]
            if col:
                g = mul(g, col)
            dst.alpha_composite(g, (x, y))
            x += g.width

    def mul(im, col):
        return Image.merge("RGBA", [c.point(lambda v, m=m: v * m // 255) for c, m in zip(im.convert("RGBA").split(), hexrgb(col) + (255,))])

    leaders, extra = Image.new("RGBA", (S, S), (0, 0, 0, 0)), []
    # (label, fewest and most characters in the value, expression for "value has at most n characters")
    spec = [("DATE", 9, 10, lambda n: "[DAY] < 10"),
            ("BATTERY", 2, 4, lambda n: f"[BATTERY_PERCENT] < {10 ** (n - 1)}"),
            ("STEPS", 1, 5, lambda n: f"[STEP_COUNT] < {10 ** n}")]
    row_y = [R(y) - fh // 2 for y in ROWS]
    for i, (name, lo, hi, cond) in enumerate(spec):
        run(labels, fi, "chm", name, R(LEFT), row_y[i])
        start = LEFT + len(name) * ADV + 6
        grid = [x for x in range(int(start), RIGHT, 8)]
        end = lambda n: RIGHT - n * ADV - 4
        leaders.alpha_composite(dots(S, [x for x in grid if x <= end(hi)], ROWS[i] + CAP / 2 - 3.5, 80 + i))
        for n in range(hi - 1, lo - 1, -1):
            xs = [x for x in grid if end(n + 1) < x <= end(n)]
            if xs:
                key = f"chalk_lead{i}_{n}"
                full = dots(S, xs, ROWS[i] + CAP / 2 - 3.5, 90 + i * 7 + n)
                box = full.getbbox()
                imgs[key] = full.crop(box)
                extra.append((key, box, cond(n)))
    imgs["chalk_labels"] = labels
    imgs["chalk_leaders"] = leaders

    def value(i, template, params, n, font_="chm"):
        return text(right - n * adv, row_y[i], n * adv, fh, template, params, size=fh, family=font_, bitmap=True, align="END")

    def values():
        return [value(0, "%s %s %s", ["[DAY_OF_WEEK_S]", "[DAY]", "[MONTH_S]"], 10), value(1, "%s%%", ["[BATTERY_PERCENT]"], 4),
                value(2, "%s", ["[STEP_COUNT]"], 5)]

    def img(res, x, y, w, h, tintc=None, expr=None, alpha=255):
        t = f' tintColor="{tintc}"' if tintc else ""
        a = f' alpha="{alpha}"'
        e = f'<Transform target="alpha" value="{xml_escape(expr)}"/>' if expr else ""
        return f'<PartImage x="{x}" y="{y}" width="{w}" height="{h}"{a}{t}>{e}<Image resource="{res}"/></PartImage>'

    def full(res, tintc=None):
        return img(res, 0, 0, S, S, tintc)

    lead = (f"([IS_24_HOUR_MODE] ? (floor([HOUR_0_23] / 10) == 1 ? {-R(5)} : 0) : "
            f"([HOUR_1_12] >= 10 ? {-R(5)} : ([HOUR_1_12] < 2 ? {-R(5)} : 0)))")
    nudge = f"{lead} + ([MINUTE] % 10 == 1 ? {R(3)} : 0)"

    def time_parts(kind, colon):
        out = []
        for p, expr in enumerate((f"floor({H24} / 10)", f"{H24} % 10", "floor([MINUTE] / 10)", "[MINUTE] % 10")):
            x, y = pos[p]
            t = text(x, y, cv_w, cv_h, "%d", [expr], size=cv_h, family=f"chalk{kind}", bitmap=True)
            if p == 0:  # no leading zero on a 12 h watch
                e = "[IS_24_HOUR_MODE] ? 255 : ([HOUR_1_12] < 10 ? 0 : 255)"
                t = t.replace("<Text ", f'<Transform target="alpha" value="{xml_escape(e)}"/><Text ', 1)
            out.append(t)
        out.append(img(colon, colon_xy[0], colon_xy[1], R(COLON_W + 2 * PAD), cv_h))
        e = f"([IS_24_HOUR_MODE] ? 0 : ([HOUR_1_12] < 10 ? {-shift} : 0)) + {nudge}"
        return (f'<Group name="time_{kind}" x="0" y="0" width="{S}" height="{S}"><Transform target="x" value="{xml_escape(e)}"/>\n      '
                + "\n      ".join(out) + "</Group>")

    steam = (f'<PartImage x="0" y="0" width="{S}" height="{S}" tintColor="#fff0eee6">'
             '<Transform target="alpha" value="185 + 70 * sin([SECOND_MILLISECOND] * 1.047198)">'
             '<Animation duration="0.1" interpolation="LINEAR"/></Transform><Image resource="chalk_steam"/></PartImage>')
    extras = [img(k_, b[0], b[1], b[2] - b[0], b[3] - b[1], None, f"{c_} ? 255 : 0", 0) for k_, b, c_ in extra]
    active = [full("chalk_board", cfg(0)), full("chalk_cup", cfg(1)), steam, time_parts("d", "chalk_colon"),
              full("chalk_rules", cfg(1)), full("chalk_labels", cfg(1)), full("chalk_leaders"), *extras, *values(),
              full("chalk_sprig", cfg(1)), full("chalk_frame"), part_image("chalk_stick", 0, 0, S, S, inner=SECOND_GLIDE)]
    imgs["chalk_cup_a"] = dimmed(imgs["chalk_cup"], .62)
    imgs["chalk_steam_a"] = dimmed(imgs["chalk_steam"], .45)
    imgs["chalk_rules_a"] = dimmed(imgs["chalk_rules"], .42)
    imgs["chalk_frame_a"] = frame_night(imgs["chalk_frame"])
    imgs["chalk_sprig_a"] = dimmed(imgs["chalk_sprig"], .36)
    ambient = [full("chalk_frame_a"), full("chalk_cup_a", cfg(1)), full("chalk_steam_a", "#fff0eee6"),
               full("chalk_rules_a", cfg(1)), full("chalk_sprig_a", cfg(1)), time_parts("a", "chalk_colon_a"), value(0, "%s %s %s", ["[DAY_OF_WEEK_S]", "[DAY]", "[MONTH_S]"], 10, "chx")
               .replace(f'x="{right - 10 * adv}"', f'x="{(S - 10 * adv) // 2}"').replace('align="END"', 'align="CENTER"')]
    scene = "\n    ".join([group("active", S, active, "active"), group("ambient", S, ambient, "ambient")])

    # picker thumbnail
    col_board, accent = THEMES[0][1]
    prev = mul(imgs["chalk_board"], col_board)

    def put(name, col=None):
        prev.alpha_composite(mul(imgs[name], col) if col else imgs[name])
    put("chalk_cup", accent)
    put("chalk_steam", "#f0eee6")
    for p, n in enumerate("1008"):
        prev.alpha_composite(imgs[f"chalk_d{n}"], (pos[p][0] - R(5), pos[p][1]))
    prev.alpha_composite(imgs["chalk_colon"], (colon_xy[0] - R(5), colon_xy[1]))
    put("chalk_rules", accent)
    put("chalk_labels", accent)
    put("chalk_leaders")
    for k_, b, _ in extra:
        if k_ in ("chalk_lead1_3", "chalk_lead2_4"):
            prev.alpha_composite(imgs[k_], (b[0], b[1]))
    for i, txt in enumerate(("Fri 18 Dec", "74%", "6214")):
        run(prev, fi, "chm", txt, right - len(txt) * adv, row_y[i])
    put("chalk_sprig", accent)
    put("chalk_frame")
    prev.alpha_composite(imgs["chalk_stick"].rotate(-192, resample=Image.BICUBIC))

    configs, strings = theme_config(THEMES, label="Board")
    return {"images": imgs, "scene": scene, "bitmap_fonts": "\n    ".join(dfx + [fx, ax]),
            "preview": circle_clip(prev).convert("RGB"), "configs": configs, "strings": strings}
