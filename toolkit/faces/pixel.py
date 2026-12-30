"""Pixel Quest: a 16-bit adventure scene on one exact pixel grid (one art pixel = 3 screen pixels).
A castle on its crag, a hamlet under it, layered hills and pines, and a hooded wanderer resting by a
campfire with a dozing fox. The sky and land repaint for dawn, day, sunset and night. Battery is five
hearts (quarter steps), steps are a coin purse on a wooden plaque, the date sits on a banner."""
import math
import random

from faces.lib import *

NAME = "Pixel Quest"
CLOCK = "DIGITAL"

P = 3  # screen pixels per art pixel
H = "[HOUR_0_23_MINUTE]"
OUT = (26, 18, 40)

# ------------------------------------------------------------------ palettes
SKIES = {
    "dawn": [(0, "#4c4a86"), (16, "#6c5b98"), (30, "#96699c"), (44, "#c57c94"), (56, "#e99a88"), (66, "#f8bd8a"), (76, "#ffdc9e")],
    "day": [(0, "#2f6fc4"), (16, "#3f85d2"), (30, "#549bde"), (44, "#6fb4e8"), (56, "#92ccee"), (66, "#b7e2f0"), (76, "#d8f0ee")],
    "dusk": [(0, "#33245e"), (16, "#512f70"), (30, "#7d3b76"), (44, "#b04a6e"), (56, "#dc6560"), (66, "#f28d55"), (76, "#ffbd62")],
    "night": [(0, "#0b0e26"), (16, "#101536"), (30, "#161d46"), (44, "#1d2757"), (56, "#263368"), (66, "#31427a"), (76, "#3d528a")],
}

_KEYS = ("mtn mtn_hi snow crag crag_hi wall wall_sh wall_hi roof roof_hi flag hill hill_hi hill_sh pine pine_hi "
         "field field_hi field_sh ground ground_hi ground_sh path path_sh house house_sh thatch thatch_hi win cloud cloud_sh").split()

LAND = {
    "dawn": ("#8c6f9e #b890a8 #ffd9c4 #6d5378 #94708c #d9b3a8 #a98796 #f4d2bc #9a4a6a #c4687c #ffcf6a "
             "#5f6c80 #8d8f8c #49536c #354a5e #52706a #6f8a62 #a2ac6c #566e5a #526e4c #86a05c #3d5642 "
             "#c29a7c #a07c6c #e8c4a6 #b89090 #a8604e #cc8460 #ffcf74 #ffd9cc #e0a8b0"),
    "day": ("#6f93c0 #9ab8da #f4fbff #6a7590 #929cb2 #d6d8da #a4a8b8 #f6f4ea #b8433f #e0685a #ffd34a "
            "#4f9a5c #86c265 #3a7a55 #245a44 #3f8350 #6cb84c #a2d65c #529a44 #4c9440 #86c64e #357238 "
            "#d8b47a #b48e5e #f2e2bc #cbb08a #b8763c #dc9c4c #5a6a92 #ffffff #cfe4f4"),
    "dusk": ("#70417c #a0587e #ffc59a #4f2e5c #7c4464 #c88a86 #8c5a74 #f0b496 #7c2c52 #a83e58 #ffc24a "
             "#54456a #8a5f66 #3e3258 #2c2a48 #4c3e56 #6e5a52 #a47c50 #56464c #4a4a42 #7c6c46 #343438 "
             "#b07a5c #885a50 #d09a80 #9c6c6e #7c3c40 #a85640 #ffd36a #f4a08a #b8648a"),
    "night": ("#232e5c #34447a #8c9cc8 #1c2448 #2c3862 #56648e #38426a #7684ac #30285a #463a74 #c8a850 "
              "#1c3450 #2e4c66 #142640 #0e1e34 #1c3448 #234048 #355a58 #1a3038 #1e3a3a #32564a #142a30 "
              "#4e5468 #3a3e54 #5c6488 #404668 #33284a #473860 #ffd36a #344478 #273462"),
}
LAND = {k: {n: hexrgb(c) for n, c in zip(_KEYS, v.split())} for k, v in LAND.items()}

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


class Grid:
    """N x N art canvas upscaled by P and cropped to S, so every layer shares one pixel grid."""

    def __init__(self, S):
        self.S = S
        self.N = math.ceil(S / P)
        self.N += self.N % 2
        self.crop = (self.N * P - S) // 2
        self.c = self.N // 2
        self.oy = self.c - 73  # layout is designed on a 146 grid; extra rows are shared evenly
        self.dx = self.c - 73

    def new(self, fill=(0, 0, 0, 0)):
        return Image.new("RGBA", (self.N, self.N), fill)

    def up(self, art):
        big = art.resize((art.width * P, art.height * P), Image.NEAREST)
        return big.crop((self.crop, self.crop, self.crop + self.S, self.crop + self.S))

    def x(self, a):
        return a * P - self.crop


def scale(art):
    return art.resize((art.width * P, art.height * P), Image.NEAREST)


def sprite(rows, pal):
    im = Image.new("RGBA", (len(rows[0]), len(rows)), (0, 0, 0, 0))
    for y, row in enumerate(rows):
        assert len(row) == im.width, row
        for x, ch in enumerate(row):
            if ch != ".":
                im.putpixel((x, y), tuple(pal[ch]) + (255,))
    return im


def outlined(im, col=OUT, diag=False):
    """Grow a 1 art-pixel outline round the opaque pixels (image gets 1 px of margin)."""
    w, h = im.width + 2, im.height + 2
    base = Image.new("L", (w, h), 0)
    base.paste(im.getchannel("A"), (1, 1))
    grown = base.copy()
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) + (((1, 1), (-1, -1), (1, -1), (-1, 1)) if diag else ()):
        sh = Image.new("L", (w, h), 0)
        sh.paste(base, (dx, dy))
        grown = ImageChops.lighter(grown, sh)
    out = tint(grown, col)
    out.alpha_composite(im, (1, 1))
    return out


# ------------------------------------------------------------------ type
SMALL = {
    "0": ".###. #...# #..## #.#.# ##..# #...# .###.", "1": "..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.",
    "2": ".###. #...# ....# ...#. ..#.. .#... #####", "3": "####. ....# ....# .###. ....# ....# ####.",
    "4": "...#. ..##. .#.#. #..#. ##### ...#. ...#.", "5": "##### #.... ####. ....# ....# #...# .###.",
    "6": ".###. #.... #.... ####. #...# #...# .###.", "7": "##### ....# ...#. ..#.. .#... .#... .#...",
    "8": ".###. #...# #...# .###. #...# #...# .###.", "9": ".###. #...# #...# .#### ....# ....# .###.",
    "A": ".###. #...# #...# ##### #...# #...# #...#", "B": "####. #...# #...# ####. #...# #...# ####.",
    "C": ".###. #...# #.... #.... #.... #...# .###.", "D": "####. #...# #...# #...# #...# #...# ####.",
    "E": "##### #.... #.... ####. #.... #.... #####", "F": "##### #.... #.... ####. #.... #.... #....",
    "G": ".###. #...# #.... #.### #...# #...# .###.", "H": "#...# #...# #...# ##### #...# #...# #...#",
    "I": ".###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.", "J": "..### ...#. ...#. ...#. ...#. #..#. .##..",
    "L": "#.... #.... #.... #.... #.... #.... #####", "M": "#...# ##.## #.#.# #.#.# #...# #...# #...#",
    "N": "#...# ##..# ##..# #.#.# #..## #..## #...#", "O": ".###. #...# #...# #...# #...# #...# .###.",
    "P": "####. #...# #...# ####. #.... #.... #....", "R": "####. #...# #...# ####. #.#.. #..#. #...#",
    "S": ".#### #.... #.... .###. ....# ....# ####.", "T": "##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..",
    "U": "#...# #...# #...# #...# #...# #...# .###.", "V": "#...# #...# #...# #...# #...# .#.#. ..#..",
    "W": "#...# #...# #...# #.#.# #.#.# ##.## #...#", "Y": "#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..",
}
BIG = {
    "0": ".#####. ##...## ##...## ##...## ##...## ##...## ##...## ##...## ##...## ##...## .#####.",
    "1": "...##.. ..###.. .####.. ...##.. ...##.. ...##.. ...##.. ...##.. ...##.. ...##.. .######",
    "2": ".#####. ##...## ##...## .....## .....## ....##. ...##.. ..##... .##.... ##..... #######",
    "3": ".#####. ##...## .....## .....## .....## ..####. .....## .....## .....## ##...## .#####.",
    "4": "....##. ...###. ..####. .##.##. ##..##. ##..##. ##..##. ####### ....##. ....##. ....##.",
    "5": "####### ##..... ##..... ##..... ######. .....## .....## .....## .....## ##...## .#####.",
    "6": "..####. .##.... ##..... ##..... ######. ##...## ##...## ##...## ##...## ##...## .#####.",
    "7": "####### .....## .....## ....##. ....##. ...##.. ...##.. ..##... ..##... ..##... ..##...",
    "8": ".#####. ##...## ##...## ##...## ##...## .#####. ##...## ##...## ##...## ##...## .#####.",
    "9": ".#####. ##...## ##...## ##...## ##...## .###### .....## .....## .....## ....##. .####..",
}


def mask_of(spec_):
    rows = spec_.split()
    m = Image.new("L", (len(rows[0]), len(rows)), 0)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == "#":
                m.putpixel((x, y), 255)
    return m


def epx(m):
    """Scale2x: doubles a mask while turning stair corners into one-pixel curves."""
    w, h = m.size
    out = Image.new("L", (w * 2, h * 2), 0)

    def g(x, y):
        return m.getpixel((x, y)) if 0 <= x < w and 0 <= y < h else 0
    for y in range(h):
        for x in range(w):
            p, a, b, c, d = g(x, y), g(x, y - 1), g(x + 1, y), g(x - 1, y), g(x, y + 1)
            q = [p] * 4
            if c == a and c != d and a != b:
                q[0] = a
            if a == b and a != c and b != d:
                q[1] = b
            if d == c and d != b and c != a:
                q[2] = c
            if b == d and b != a and d != c:
                q[3] = d
            for i, (ox, oy) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
                out.putpixel((x * 2 + ox, y * 2 + oy), q[i])
    return out


def big_glyph(ch, cell_w, style):
    """One large numeral: cream-to-gold bands, lit top edge, dark outline and drop shadow."""
    cell = Image.new("RGBA", (cell_w, 26), (0, 0, 0, 0))
    if ch == ":":
        m = Image.new("L", (4, 22), 0)
        for y0 in (5, 13):
            ImageDraw.Draw(m).rectangle([0, y0, 3, y0 + 3], fill=255)
    else:
        m = epx(mask_of(BIG[ch]))
    w, h = m.size
    body = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(h):
        for x in range(w):
            if not m.getpixel((x, y)):
                continue
            up = y == 0 or not m.getpixel((x, y - 1))
            low = y == h - 1 or not m.getpixel((x, y + 1))
            col = (255, 250, 222) if y < 10 else (255, 226, 130) if y < 16 else (250, 188, 74)
            if y in (9, 15) and (x + y) % 2:
                col = (255, 226, 130) if y == 9 else (250, 188, 74)
            if up:
                col = (255, 255, 255)
            elif low:
                col = (206, 118, 52)
            body.putpixel((x, y), col + (255,))
    o = outlined(body, diag=True)
    # the leading flag of "1" leaves its ink a pixel right of the other numerals
    x0 = (cell_w - o.width) // 2 - (ch == "1")
    shadow = tint(o.getchannel("A").point(lambda v: 200 if v else 0), OUT)
    cell.alpha_composite(shadow, (x0 + 1, 2))
    cell.alpha_composite(o, (x0, 0))
    return cell


def dim(im, k):
    """Turn whole art pixels down; the alpha stays, so sprites keep their shape."""
    im = im.convert("RGBA")
    out = im.convert("RGB").point([round(v * k) for v in range(256)] * 3).convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


def night_glyph(ch, cell_w):
    """The lit numeral with its lights turned down: same pixels, same bands, no outline."""
    lit = big_glyph(ch, cell_w, "lit")
    body = Image.new("RGBA", lit.size, (0, 0, 0, 0))
    px, src = body.load(), lit.load()
    dark = OUT + (255,)
    for y in range(lit.height):
        for x in range(lit.width):
            c = src[x, y]
            if c[3] == 255 and c != dark:
                px[x, y] = c
    return dim(body, 0.74)


def night_scene(g, camp, pos):
    """The night scene turned down low on black: moon, stars, snow caps, the castle and the camp.
    Each art pixel is dimmed by a smooth weight, so the scenery reaches black without an edge."""
    N, oy, dx = g.N, g.oy, g.dx
    land = land_art(g, "night").load()
    pal = LAND["night"]
    im = Image.new("RGBA", (N, N), (0, 0, 0, 255))
    px = im.load()

    def fall(x, y, cx, cy, rx, ry):
        u = min(1.0, max(0.0, 1.0 - math.hypot((x - cx) / rx, (y - cy) / ry)))
        return u * u * (3 - 2 * u)

    keep = {pal[n] for n in ("wall", "wall_sh", "wall_hi", "roof", "roof_hi", "flag", "win", "crag", "crag_hi")}
    for y in range(N):
        for x in range(N):
            a, b = x - dx, y - oy
            c = land[x, y]
            if not c[3]:
                continue
            col = c[:3]
            # the far range and hills: a faint sheen that dies away to the sides and below
            k = 0.3 * min(1.0, 1.7 * fall(a, b, 73, 80, 72, 34))
            if col == pal["snow"]:
                k *= 1.3
            # the castle is one whole object; only the foot of its crag sinks into the dark
            if col in keep and 80 <= a <= 142 and 50 <= b <= 104:
                k = max(k, (0.9 if col == pal["win"] else 0.6) * min(1.0, max(0.0, (100 - b) / 14)))
            px[x, y] = tuple(round(v * k) for v in col) + (255,)
    # moon and a few stars
    d = ImageDraw.Draw(im)
    mx, my = 24 + dx, 62 + oy
    d.ellipse([mx - 6, my - 6, mx + 6, my + 6], fill=(132, 128, 112, 255))
    for x, y, w, h in ((-3, -3, 3, 2), (1, 1, 2, 1), (-4, 2, 1, 1)):
        d.rectangle([mx + x, my + y, mx + x + w - 1, my + y + h - 1], fill=(96, 94, 90, 255))
    for x, y in ((13, 52), (133, 52), (122, 27), (24, 28), (132, 70), (42, 68), (66, 66)):
        px[x + dx, y + oy] = (120, 128, 168, 255)
    # a small floor comes off the whole plate, so the fade ends in true black
    out = g.up(im).convert("RGB").point([max(0, v - 5) * 255 // 250 for v in range(256)] * 3).convert("RGBA")
    for key, k in (("hero0", 0.6), ("fire0", 0.8), ("fox0", 0.55)):
        out.alpha_composite(dim(camp[key], k), pos[key])
    return out.convert("RGB")


def font_xml(name, glyphs):
    """glyphs: {char: (resource key, image)}"""
    rows = "".join(f'<Character name="{xml_escape(c)}" resource="{key}" width="{im.width}" height="{im.height}"/>'
                   for c, (key, im) in glyphs.items())
    return f'<BitmapFont name="{name}">{rows}</BitmapFont>'


def small_font(name, colour, shadow, chars, extra=None, height=11):
    """5x7 letters in a 6-wide cell (even widths keep centred strings on the grid)."""
    imgs, table = {}, {}
    pad_y = (height - 7) // 2
    for c in chars:
        u = c.upper()
        key = f"{name}_{ord(u):x}"
        if key not in imgs:
            cell = Image.new("RGBA", (6, height), (0, 0, 0, 0))
            if u != " ":
                m = mask_of(SMALL[u])
                if shadow:
                    cell.alpha_composite(tint(m, shadow), (1, pad_y + 1))
                cell.alpha_composite(tint(m, colour), (0, pad_y))
            imgs[key] = scale(cell)
        table[c] = (key, imgs[key])
    for c, (key, art) in (extra or {}).items():
        imgs[key] = scale(art)
        table[c] = (key, imgs[key])
    return imgs, font_xml(name, table), table


# ------------------------------------------------------------------ scenery
def sky_art(g, key):
    N, oy = g.N, g.oy
    im = g.new()
    px = im.load()
    stops = SKIES[key]
    for y in range(N):
        yy = y - oy
        i = 0
        while i + 1 < len(stops) and stops[i + 1][0] <= yy:
            i += 1
        col = hexrgb(stops[i][1])
        nxt = hexrgb(stops[min(i + 1, len(stops) - 1)][1])
        # ordered dither across the last five rows of each band
        d = stops[i + 1][0] - yy if i + 1 < len(stops) else 99
        for x in range(N):
            t = max(0.0, (6 - d) / 6)
            px[x, y] = (nxt if t * 16 > BAYER[y % 4][x % 4] + 0.5 else col) + (255,)
    d = ImageDraw.Draw(im)
    rnd = random.Random(8)

    def body(cx, cy, r, col, ring=None):
        cx += g.dx
        cy += oy
        if ring:
            for rr, c in ring:
                for y in range(cy - rr, cy + rr + 1):
                    for x in range(cx - rr, cx + rr + 1):
                        if 0 <= x < N and 0 <= y < N and (x - cx) ** 2 + (y - cy) ** 2 <= rr * rr and (x + y) % 2 == 0:
                            px[x, y] = c + (255,)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (255,))

    if key == "night":
        for _ in range(95):
            x, y = rnd.randrange(N), rnd.randrange(0, 66) + oy
            px[x, y] = rnd.choice([(150, 164, 214), (110, 124, 180), (230, 230, 255)]) + (255,)
        for x, y in ((24, 30), (122, 24), (133, 52), (14, 56), (108, 8), (40, 6)):
            x += g.dx
            y += oy
            for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                px[x + i, y + j] = ((255, 250, 220) if (i, j) == (0, 0) else (170, 180, 226)) + (255,)
        body(21, 46, 7, (246, 240, 210), ring=[(11, (52, 66, 126))])
        for x, y, w in ((19, 43, 3), (23, 47, 2), (18, 49, 1)):
            d.rectangle([x + g.dx, y + oy, x + g.dx + w - 1, y + oy + max(0, w - 2)], fill=(206, 200, 184, 255))
    elif key == "day":
        body(21, 45, 6, (255, 244, 170), ring=[(10, (190, 226, 226)), (8, (255, 250, 200))])
        d.point([(19 + g.dx, 42 + oy), (18 + g.dx, 43 + oy)], fill=(255, 255, 240, 255))
    elif key == "dawn":
        body(24, 66, 9, (255, 236, 170), ring=[(15, (255, 208, 146)), (12, (255, 222, 156))])
    else:
        body(123, 65, 10, (255, 214, 110), ring=[(16, (248, 150, 90)), (13, (255, 180, 96))])
        for y, x0, x1 in ((65, 106, 140), (69, 110, 136), (72, 112, 132)):
            d.line([x0 + g.dx, y + oy, x1 + g.dx, y + oy], fill=(236, 120, 88, 255))
    return im


CLOUD_PERIOD = 240


def cloud_art(g, key):
    """Flat-bottomed puffy clouds on a strip one period plus one screen wide."""
    pal = LAND[key]
    W = CLOUD_PERIOD + g.N
    im = Image.new("RGBA", (W, 34), (0, 0, 0, 0))
    base = []
    for x, y, s in ((8, 14, 1.0), (78, 24, 0.62), (128, 11, 0.8), (188, 27, 0.55)):
        w, h = int(34 * s), int(14 * s)
        m = Image.new("L", (w, h + 1), 0)
        d = ImageDraw.Draw(m)
        for cx, cy, r in ((0.22, 0.78, 0.36), (0.45, 0.55, 0.55), (0.66, 0.66, 0.46), (0.83, 0.82, 0.3)):
            d.ellipse([cx * w - r * h, cy * h - r * h, cx * w + r * h, cy * h + r * h], fill=255)
        d.rectangle([int(w * 0.14), int(h * 0.72), int(w * 0.88), h - 1], fill=255)
        d.rectangle([0, h, w, h], fill=0)
        body = tint(m, pal["cloud"])
        under = ImageChops.subtract(m, ImageChops.offset(m, 0, -max(2, int(3 * s))))
        body.alpha_composite(tint(under, pal["cloud_sh"]))
        body.putalpha(m.point(lambda v: 235 if v else 0))
        base.append((body, x, y - h))
    for body, x, y in base:
        im.alpha_composite(body, (x, y))
        if x + CLOUD_PERIOD < W:
            im.alpha_composite(body.crop((0, 0, min(body.width, W - x - CLOUD_PERIOD), body.height)), (x + CLOUD_PERIOD, y))
    return im


def profile(pts, x):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1:
            u = (x - x0) / (x1 - x0)
            return y0 + (y1 - y0) * u
    return pts[-1][1]


def land_art(g, key):
    pal = LAND[key]
    N, oy, dx = g.N, g.oy, g.dx
    im = g.new()
    px = im.load()
    d = ImageDraw.Draw(im)
    rnd = random.Random(21)

    def put(x, y, col):
        if 0 <= x < N and 0 <= y < N:
            px[x, y] = col + (255,)

    def rect(x0, y0, x1, y1, name):
        d.rectangle([x0 + dx, y0 + oy, x1 + dx, y1 + oy], fill=pal[name] + (255,))

    def ridge(pts, fill, hi=None, smooth=True, noise=0):
        tops = []
        for x in range(N):
            a = x - dx
            if smooth:  # cosine easing between control points gives round hills
                for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                    if a <= x1:
                        u = (1 - math.cos(math.pi * max(0, a - x0) / (x1 - x0))) / 2
                        y = y0 + (y1 - y0) * u
                        break
                else:
                    y = pts[-1][1]
            else:
                y = profile(pts, a) + ((a * 7) % 3 == 0) * noise
            t = int(round(y)) + oy
            tops.append(t)
            for yy in range(t, N):
                put(x, yy, pal[fill])
            if hi:
                put(x, t, pal[hi])
        return tops

    # far mountains with snow caps and a shaded right flank
    peaks = [(-6, 84), (12, 66), (22, 73), (36, 61), (52, 77), (66, 70), (78, 80), (96, 72), (116, 62), (130, 74), (138, 68), (154, 82)]
    tops = ridge(peaks, "mtn", "mtn_hi", smooth=False)
    for x in range(N):
        a = x - dx
        rising = profile(peaks, a + 1) < profile(peaks, a)
        for y in range(tops[x], min(N, tops[x] + 20)):
            depth = y - tops[x]
            if rising and depth < 7 - (a % 3) and tops[x] - oy < 71:
                put(x, y, pal["snow"])
            elif rising and depth < 9 and (x + y) % 2 == 0:
                put(x, y, pal["mtn_hi"])

    # castle crag, right of centre
    crag = [(80, 100), (88, 88), (92, 81), (97, 79), (121, 79), (125, 83), (131, 90), (142, 102)]
    for x in range(80, 143):
        t = int(profile(crag, x))
        for y in range(t, 104):
            put(x + dx, y + oy, pal["crag"])
        put(x + dx, t + oy, pal["crag_hi"])
        if x < 98 and (x % 3 == 0):
            for y in range(t + 2, t + 8):
                put(x + dx, y + oy, pal["crag_hi"])

    def tower(x, w, top, base, roof_h, flag=False):
        rect(x, top, x + w - 1, base, "wall")
        rect(x, top, x, base, "wall_hi")
        rect(x + w - 2, top, x + w - 1, base, "wall_sh")
        cx = x + (w - 1) / 2
        for i in range(roof_h):
            half = (i + 1) * (w / 2 + 1) / roof_h
            a, b = int(math.floor(cx - half + 0.5)), int(math.ceil(cx + half - 0.5))
            y = top - roof_h + i
            rect(a, y, b, y, "roof")
            rect(a, y, max(a, int(cx - half / 2)), y, "roof_hi")
        rect(x - 1, top, x + w, top, "wall_hi")
        if flag:
            ax = int(cx)
            rect(ax, top - roof_h - 4, ax, top - roof_h - 1, "wall_sh")
            rect(ax + 1, top - roof_h - 4, ax + 4, top - roof_h - 3, "flag")
            rect(ax + 1, top - roof_h - 2, ax + 2, top - roof_h - 2, "flag")

    def window(x, y, h=2):
        rect(x, y, x, y + h - 1, "win")

    tower(106, 7, 68, 80, 7, flag=True)          # keep
    rect(97, 74, 121, 80, "wall")                # curtain wall
    for x in range(97, 122, 4):
        rect(x, 72, x + 1, 73, "wall")
        rect(x, 72, x, 73, "wall_hi")
    rect(97, 74, 121, 74, "wall_hi")
    tower(94, 6, 72, 82, 6)
    tower(118, 6, 70, 81, 6, flag=True)
    rect(108, 76, 110, 80, "wall_sh")            # gate
    rect(109, 75, 109, 75, "wall_sh")
    for x, y in ((96, 75), (108, 70), (110, 70), (120, 73), (103, 76), (115, 76)):
        window(x, y)

    # middle hills
    hill = [(-6, 88), (14, 82), (34, 90), (56, 85), (76, 94), (98, 96), (122, 92), (136, 86), (154, 90)]
    tops = ridge(hill, "hill", "hill_hi")
    for x in range(N):
        for y in range(tops[x] + 1, min(N, tops[x] + 4)):
            if (x + y) % 2 == 0 and y == tops[x] + 1:
                put(x, y, pal["hill_hi"])
        for y in range(tops[x] + 7, N):
            if (x + y) % 2 == 0 or y > tops[x] + 10:
                put(x, y, pal["hill_sh"])

    def pine(x, base, h):
        half = 1
        top = base - h
        for i in range(h - 1):
            y = top + i
            half = 0 if i == 0 else 1 + (i * 2 // 5) - (i % 3 == 0)
            rect(x - half, y, x + half, y, "pine")
            rect(x - half, y, x - max(0, half - 1), y, "pine_hi")
        rect(x, base - 1, x, base, "crag")

    for x, b, h in ((4, 93, 12), (11, 96, 15), (19, 94, 9), (71, 96, 9), (77, 99, 12), (134, 97, 14), (141, 94, 10), (127, 99, 10)):
        pine(x, b, h)

    def house(x, y, w, wall_h=5):
        roof_h = w // 2
        for i in range(roof_h):
            rect(x + w // 2 - i - 1, y - roof_h + i, x + w // 2 + i, y - roof_h + i, "thatch")
            rect(x + w // 2 - i - 1, y - roof_h + i, x + w // 2 - i, y - roof_h + i, "thatch_hi")
        rect(x + 1, y, x + w - 2, y + wall_h - 1, "house")
        rect(x + w - 4, y, x + w - 2, y + wall_h - 1, "house_sh")
        rect(x, y, x + w - 1, y, "house_sh")
        window(x + 3, y + 2)
        rect(x + w - 6, y + 2, x + w - 5, y + wall_h - 1, "pine")

    rect(27, 80, 28, 84, "house_sh")            # chimney
    house(19, 87, 13)
    house(33, 90, 10, 4)
    house(9, 93, 9, 4)

    # meadow and the path down from the castle
    field = [(-6, 100), (30, 97), (60, 101), (90, 99), (122, 103), (154, 99)]
    tops = ridge(field, "field", "field_hi")
    for x in range(N):
        for y in range(tops[x] + 1, N):
            r = rnd.random()
            if r < 0.05:
                put(x, y, pal["field_hi"])
            elif r < 0.10:
                put(x, y, pal["field_sh"])
    for y in range(100, 110):
        u = (y - 100) / 9
        xc = 109 - 26 * u + 5 * math.sin(u * 5)
        w = 1 + 4 * u
        for x in range(int(xc - w), int(xc + w) + 1):
            put(x + dx, y + oy, pal["path" if x < xc + w - 1 else "path_sh"])

    # foreground bank
    ground = [(-6, 106), (20, 108), (50, 110), (100, 110), (126, 108), (154, 105)]
    tops = ridge(ground, "ground", "ground_hi")
    for x in range(N):
        for y in range(tops[x] + 1, N):
            depth = y - tops[x]
            r = rnd.random()
            if depth > 16 or (depth > 9 and (x + y) % 2 == 0):
                put(x, y, pal["ground_sh"])
            elif r < 0.07:
                put(x, y, pal["ground_hi"])
        if rnd.random() < 0.22:
            put(x, tops[x] - 1, pal["ground_hi"])
    for x, y, c in ((16, 112, (255, 236, 150)), (27, 118, (245, 240, 250)), (122, 113, (240, 130, 140)),
                    (132, 111, (245, 240, 250)), (37, 125, (240, 130, 140)), (108, 126, (255, 236, 150))):
        if key != "night":
            put(x + dx, y + oy, c)
            put(x + dx, y + oy + 1, pal["ground_sh"])
    for x, y in ((24, 126), (46, 124), (64, 130), (86, 127), (102, 122), (118, 129), (52, 134), (94, 136), (34, 116), (116, 118)):
        for i, j in ((0, 0), (0, -1), (-1, -1), (2, 0), (3, -1), (2, -2)):
            put(x + i + dx, y + j + oy, pal["ground_hi"])
        put(x + 1 + dx, y + oy, pal["ground_sh"])
    for x, y in ((40, 121), (98, 131), (72, 123)):
        rect(x, y, x + 3, y + 1, "path_sh")
        rect(x + 1, y - 1, x + 2, y - 1, "path")
        rect(x, y, x + 1, y, "path")
    # big framing pines at the two edges
    for x, b, h in ((5, 110, 26), (15, 113, 17), (141, 109, 28), (131, 112, 16)):
        pine(x, b, h)
    return im


# ------------------------------------------------------------------ the camp
HERO_PAL = {"k": OUT, "h": (38, 132, 128), "H": (86, 184, 160), "s": (26, 88, 96), "f": (246, 190, 148),
            "F": (206, 134, 110), "e": OUT, "b": (122, 72, 52), "B": (170, 108, 66), "g": (232, 184, 76),
            "w": (150, 104, 66), "r": (196, 72, 66), "l": (74, 52, 66)}
HERO = [
    "......hhhh......",
    "....hhHHHHh.....",
    "...hHHHhhhhh....",
    "..shHhhhhhhhh...",
    "..shhhhfffffh...",
    "..shhhffefefh...",
    "..shhhfffffFF...",
    "...shhhFffff....",
    "..rrrrrrrrrr....",
    ".brshhhgrrhhh...",
    "bBbshhhhhhhhff..",
    "bBbsshhhhhhhhfwwwwww",
    "bbbsshhhghhhh...",
    ".bsssshhhhhlll..",
    "...ssssllllllll.",
    "...wwlllllwwbbbb",
    "..wwwwwwwww.bbbb",
]
HERO = [r.ljust(20, ".") for r in HERO]

FOX_PAL = {"o": (232, 124, 52), "O": (255, 164, 80), "d": (164, 76, 44), "w": (252, 236, 214), "k": OUT}
FOX = [
    [".d.......d......",
     ".od.....do......",
     ".oOooooooo.ooo..",
     ".oOOOOOOOooOOOo.",
     ".okkOOOkkoOOOOOo",
     ".wwOOkOOwwooOOOo",
     "..wwwwwwwdoooooo",
     "...wwwwwddddoowo",
     "....dddddddddww."],
]
_f2 = list(FOX[0])
_f2[0] = "................"
_f2[1] = ".dd.....dd......"
FOX.append(_f2)

# campfire flames: k outline is added later
FIRE_PAL = {"r": (214, 70, 48), "o": (248, 136, 46), "y": (255, 206, 74), "w": (255, 244, 186), "l": (112, 68, 46),
            "L": (160, 102, 60), "e": (255, 150, 60), "s": (124, 120, 138), "S": (170, 166, 180)}
FLAMES = [
    ["......r......", "......rr.....", ".....ror.....", "....rooor....", "...rooyor.r..", "..rooyyoorr..",
     "..royyyyyor..", ".rooywwyyoor.", ".royywwwyyor.", "..oyywwwyyo.."],
    ["....r........", ".....r.......", ".....rr..r...", "....roor.....", "...rooyor....", "..royyyoor...",
     ".rooyywyoor..", ".royywwyyyor.", ".royywwwyyor.", "..oyywwwyyo.."],
    [".............", ".......r.....", "......rr.....", "..r..roor....", "....rooyor...", "...rooyyyor..",
     "..rooywwyor..", ".rooyywwyyor.", ".royywwwyyor.", "..oyywwwyyo.."],
    [".........r...", ".............", "......r......", ".....ror.....", "..r.rooor....", "..rrooyoor...",
     "..royyyyoor..", ".rooywwyyyor.", ".royywwwyyor.", "..oyywwwyyo.."],
]
LOGS = [
    "..lLlyywyylLl..",
    ".lLLLLyyyLLLLl.",
    "sS.llLLLLLll.Ss",
    "sSSsllssllsSSSs",
    ".ss.sSSsSSs.ss.",
]


def camp_art(g):
    imgs, meta = {}, {}

    def place(key, art, x, y):
        """art position in the 146 design grid; returns screen x, y"""
        imgs[key] = scale(art)
        meta[key] = (g.x(x + g.dx), g.x(y + g.oy))

    hero = sprite(HERO, HERO_PAL)
    hero = outlined(hero)
    canvas_ = Image.new("RGBA", (hero.width, hero.height), (0, 0, 0, 0))
    canvas_.alpha_composite(hero)
    place("hero0", canvas_, 44, 91)
    # breathing frame: head and shoulders settle by one pixel
    b = canvas_.copy()
    top = canvas_.crop((0, 0, 13, 10))
    b.paste((0, 0, 0, 0), (0, 0, 13, 10))
    b.alpha_composite(top, (0, 1))
    place("hero1", b, 44, 91)
    fox = [outlined(sprite(r, FOX_PAL)) for r in FOX]
    place("fox0", fox[0], 86, 100)
    place("fox1", fox[1], 86, 100)
    for i, rows in enumerate(FLAMES):
        fl = Image.new("RGBA", (17, 17), (0, 0, 0, 0))
        fl.alpha_composite(outlined(sprite(LOGS, FIRE_PAL)), (0, 10))
        fl.alpha_composite(sprite(rows, FIRE_PAL), (2, 2))
        d = ImageDraw.Draw(fl)
        d.point([[(5, 1)], [(11, 0)], [(8, 1), (13, 3)], [(4, 2)]][i], fill=FIRE_PAL["y"] + (255,))
        place(f"fire{i}", fl, 65, 93)
    # warm light pooled on the ground, dithered
    glow_ = Image.new("RGBA", (52, 15), (0, 0, 0, 0))
    for y in range(15):
        for x in range(52):
            r = math.hypot((x - 25.5) / 26, (y - 7) / 7.5)
            if r < 0.55 and (x + y) % 2 == 0:
                glow_.putpixel((x, y), (255, 170, 70, 150))
            elif r < 1 and x % 2 == 0 and y % 2 == 0:
                glow_.putpixel((x, y), (255, 140, 60, 140))
    place("glow", glow_, 47, 100)
    # chimney smoke
    for i in range(4):
        sm = Image.new("RGBA", (10, 12), (0, 0, 0, 0))
        d = ImageDraw.Draw(sm)
        for j, (px_, py_) in enumerate(((1, 9), (2, 5), (5, 2))):
            y = py_ - i
            a = (210, 170, 120)[j] - i * 14
            x = px_ + (i // 2) + j // 2
            size = 1 + j // 1
            d.rectangle([x, y, x + size, y + max(0, size - 1)], fill=(226, 224, 236, a))
        place(f"smoke{i}", sm, 26, 68)
    return imgs, meta


# ------------------------------------------------------------------ HUD
HEART = [".kk...kk.", "kXXk.kXXk", "kXXXkXXXk", "kXXXXXXXk", ".kXXXXXk.", "..kXXXk..", "...kXk...", "....k...."]


def heart(q):
    """q = 0..4 quarters filled, left to right."""
    im = Image.new("RGBA", (9, 8), (0, 0, 0, 0))
    cut = [0, 3, 5, 6, 9][q]
    for y, row in enumerate(HEART):
        for x, ch in enumerate(row):
            if ch == "k":
                im.putpixel((x, y), OUT + (255,))
            elif ch == "X":
                if x < cut:
                    col = (255, 196, 196) if (y == 1 and x in (1, 2)) or (x, y) == (1, 2) else (232, 62, 78) if y < 4 else (184, 36, 70)
                else:
                    col = (74, 54, 86)
                im.putpixel((x, y), col + (255,))
    return im


COIN = ["..kkkk..", ".kyyyyk.", "kywwyyok", "kywyooyk", "kyyyoyok", "kyyyoook", ".koyyok.", "..kkkk.."]


def plaque(w, h, face, lit, dark, stud=None):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([1, 0, w - 2, h - 1], fill=OUT + (255,))
    d.rectangle([0, 1, w - 1, h - 2], fill=OUT + (255,))
    d.rectangle([1, 1, w - 2, h - 2], fill=face + (255,))
    d.line([1, 1, w - 2, 1], fill=lit + (255,))
    d.line([1, 1, 1, h - 2], fill=lit + (255,))
    d.line([2, h - 2, w - 2, h - 2], fill=dark + (255,))
    d.line([w - 2, 2, w - 2, h - 2], fill=dark + (255,))
    if stud:
        for x in (3, w - 4):
            d.point((x, h // 2), fill=stud + (255,))
    return im


def build(S):
    g = Grid(S)
    imgs = {}
    for key in SKIES:
        imgs[f"sky_{key}"] = g.up(sky_art(g, key)).convert("RGB")
        imgs[f"cloud_{key}"] = scale(cloud_art(g, key))
        imgs[f"land_{key}"] = g.up(land_art(g, key))
    camp, pos = camp_art(g)
    imgs.update(camp)

    fades = {
        "dawn": f"({H} >= 5 && {H} < 9) ? 255 : 0",
        "day": f"({H} >= 8 && {H} < 18) ? clamp(({H} - 8) * 255, 0, 255) : 0",
        "dusk": f"({H} >= 17 && {H} < 20) ? clamp(({H} - 17) * 255, 0, 255) : 0",
        "night": f"{H} < 5 ? 255 : ({H} < 6 ? clamp((6 - {H}) * 255, 0, 255) : clamp(({H} - 19) * 255, 0, 255))",
    }

    def alpha(expr):
        return f'<Transform target="alpha" value="{xml_escape(expr)}"/>'

    def sp(res, xy, expr=None, a=255):
        im = imgs[res]
        return part_image(res, xy[0], xy[1], im.width, im.height, inner=alpha(expr) if expr else "", alpha=a)

    def layers(prefix):
        return [full_image(f"{prefix}_{k}", S, alpha(fades[k])) for k in SKIES]

    # clouds drift one art pixel every three seconds (the period divides the hour, so no jump)
    cy = g.x(30 + g.oy)
    cw, ch_ = imgs["cloud_day"].size
    drift = f"0 - (floor(([MINUTE] * 60 + [SECOND]) / 3) % {CLOUD_PERIOD}) * {P}"
    clouds = (f'<Group name="clouds" x="0" y="0" width="{cw}" height="{S}"><Transform target="x" value="{xml_escape(drift)}"/>'
              + "".join(part_image(f"cloud_{k}", -g.crop, cy, cw, ch_, inner=alpha(fades[k])) for k in SKIES) + "</Group>")

    frame = "floor([SECOND_MILLISECOND] * 5) % 4"
    fire = [sp(f"fire{i}", pos[f"fire{i}"], f"{frame} == {i} ? 255 : 0") for i in range(4)]
    smoke = [sp(f"smoke{i}", pos[f"smoke{i}"], f"[SECOND] % 4 == {i} ? 255 : 0") for i in range(4)]
    hero = [sp("hero0", pos["hero0"], "[SECOND] % 4 < 2 ? 255 : 0"), sp("hero1", pos["hero1"], "[SECOND] % 4 >= 2 ? 255 : 0")]
    fox = [sp("fox0", pos["fox0"], "[SECOND] % 9 != 6 ? 255 : 0"), sp("fox1", pos["fox1"], "[SECOND] % 9 == 6 ? 255 : 0")]
    night_glow = f"({H} >= 18 || {H} < 7) ? ({frame} == 1 ? 215 : 255) : 90"
    glow_ = sp("glow", pos["glow"], night_glow)

    # battery hearts: 5 hearts x 4 quarters
    for q in range(5):
        imgs[f"heart{q}"] = scale(heart(q))
    hx = [g.x(g.c - 26 + i * 11 + 0) for i in range(5)]  # 9 wide, 2 apart, 53 overall
    hy = g.x(8 + g.oy)
    hearts = []
    for i, x in enumerate(hx):
        hearts.append(sp("heart0", (x, hy)))
        level = f"clamp(ceil([BATTERY_PERCENT] / 5) - {4 * i}, 0, 4)"
        for q in range(1, 5):
            hearts.append(sp(f"heart{q}", (x, hy), f"{level} == {q} ? 255 : 0"))

    # time
    big = {}
    for style, name in (("lit", "pqt"), ("aod", "pqa")):
        table = {}
        for c in "0123456789:":
            key = f"{name}_{ord(c):x}"
            cw_ = 8 if c == ":" else 18
            imgs[key] = scale(big_glyph(c, cw_, "lit") if style == "lit" else night_glyph(c, cw_))
            table[c] = (key, imgs[key])
        big[name] = table
    th = 26 * P
    ty = g.x(19 + g.oy)
    tx0, tw = g.x(g.c - 60), 120 * P

    chars = "0123456789 ABCDEFGHIJLMNOPRSTUVWY" + "abcdefghijlmnoprstuvwy"
    di, dx_, dtab = small_font("pqd", (255, 232, 170), (60, 30, 40), chars)
    imgs.update(di)
    coin = sprite(COIN, {"k": OUT, "y": (255, 204, 66), "w": (255, 246, 190), "o": (214, 140, 42)})
    coin_cell = Image.new("RGBA", (12, 11), (0, 0, 0, 0))
    coin_cell.alpha_composite(coin, (0, 1))
    si, sx_, stab = small_font("pqs", (255, 246, 222), (46, 22, 30), "0123456789", extra={"$": ("pqs_coin", coin_cell)})
    imgs.update(si)
    ai, ax_, atab = small_font("pqn", (168, 150, 112), (36, 18, 24), chars)
    imgs.update(ai)

    imgs["banner"] = scale(plaque(68, 13, (62, 44, 92), (132, 100, 150), (38, 26, 62)))
    imgs["board"] = scale(plaque(52, 13, (128, 80, 50), (188, 128, 76), (80, 46, 36), stud=(246, 200, 110)))
    banner_xy = (g.x(g.c - 34), g.x(47 + g.oy))
    board_xy = (g.x(g.c - 26), g.x(111 + g.oy))
    date_t = ("%s %s %s", ["[DAY_OF_WEEK_S]", "[DAY]", "[MONTH_S]"])
    bx = (g.x(g.c - 33), g.x(48 + g.oy), 66 * P, 11 * P)
    stx = (g.x(g.c - 30), g.x(112 + g.oy), 60 * P, 11 * P)

    # always-on: the night scene turned down, the same numerals and date
    imgs["night"] = night_scene(g, camp, pos)

    scene = "\n    ".join([
        group("active", S, [
            *layers("sky"), clouds, *layers("land"), *smoke, glow_, *hero, *fire, *fox,
            *hearts,
            time_text("h:mm", tx0, ty, tw, th, "pqt", th),
            sp("banner", banner_xy),
            text(*bx, *date_t, size=11 * P, family="pqd", bitmap=True),
            sp("board", board_xy),
            text(*stx, "$%s", ["[STEP_COUNT]"], size=11 * P, family="pqs", bitmap=True),
        ], "active"),
        group("ambient", S, [
            full_image("night", S),
            time_text("h:mm", tx0, ty, tw, th, "pqa", th),
            text(*bx, *date_t, size=11 * P, family="pqn", bitmap=True),
        ], "ambient"),
    ])

    # picker thumbnail: sunset
    pre = imgs["sky_dusk"].convert("RGBA")
    cl = imgs["cloud_dusk"]
    pre.alpha_composite(cl.crop((g.crop + 30 * P, 0, g.crop + 30 * P + S, cl.height)), (0, cy))
    pre.alpha_composite(imgs["land_dusk"])
    for res in ("glow", "hero0", "fire0", "fox0"):
        pre.alpha_composite(imgs[res], pos[res])
    for i, x in enumerate(hx):
        pre.alpha_composite(imgs[f"heart{4 if i < 3 else 3 if i == 3 else 0}"], (x, hy))

    def run(table, s, cx, y):
        x = cx - sum(table[c][1].width for c in s) // 2
        for c in s:
            pre.alpha_composite(table[c][1], (x, y))
            x += table[c][1].width
    run(big["pqt"], "10:08", g.x(g.c), ty)
    pre.alpha_composite(imgs["banner"], banner_xy)
    run(dtab, "FRI 18 DEC", g.x(g.c), bx[1])
    pre.alpha_composite(imgs["board"], board_xy)
    run(stab, "$6214", g.x(g.c), stx[1])

    fonts = "\n    ".join([font_xml("pqt", big["pqt"]), font_xml("pqa", big["pqa"]), dx_, sx_, ax_])
    return {"images": imgs, "scene": scene, "bitmap_fonts": fonts, "preview": pre.convert("RGB")}
