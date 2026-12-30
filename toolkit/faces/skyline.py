"""Skyline: a city across a river at night. The time is written in the lit windows of two glass
towers (hours on the left, minutes on the right), with the date and battery on their rooftop signs.
The sky follows the real time of day (dawn, day, dusk, night). Offices switch their lights with the
minutes, a roof beacon breathes, the water glitters and a ferry crosses the river once a minute."""
import math
import random

from faces.lib import *

NAME = "Skyline"
CLOCK = "DIGITAL"

H = "[HOUR_0_23_MINUTE]"
# sky stops (top to waterline), haze, far city, near city, tower face, water deep
TIMES = {
    "dawn": dict(sky=[(0, "#232b55"), (0.35, "#52507f"), (0.68, "#b9788c"), (0.86, "#eea98c"), (1, "#f7cda2")],
                 haze="#d99c97", far="#8a6f92", near="#453f66", face=("#282c4a", "#141830"), water="#161a36", stars=12),
    "day": dict(sky=[(0, "#2b5488"), (0.35, "#4a7fae"), (0.68, "#86b0cb"), (0.86, "#b9d2da"), (1, "#d8e3df")],
                haze="#bdd2da", far="#7c9ab5", near="#47678a", face=("#22344f", "#122036"), water="#17334f", stars=0),
    "dusk": dict(sky=[(0, "#101637"), (0.35, "#2e2a5a"), (0.66, "#7a426e"), (0.84, "#cd6a62"), (1, "#f2a66c")],
                 haze="#b4626c", far="#64406a", near="#312854", face=("#1d2040", "#0f1128"), water="#0f1128", stars=34),
    "night": dict(sky=[(0, "#04060f"), (0.35, "#0a1027"), (0.68, "#162248"), (0.86, "#263866"), (1, "#374c7a")],
                  haze="#2c3e6a", far="#1b2750", near="#111936", face=("#121832", "#090d1f"), water="#060a18", stars=80),
}


class Layout:
    def __init__(self, S):
        s = S / 438
        self.S, self.s = S, s
        self.p = round(11 * s)                      # window column pitch
        self.rp = round(14 * s)                     # floor pitch
        self.ww, self.wh = self.p - 3, self.rp - 4  # window
        self.tw = 2 * round(75 * s)
        gap = 2 * round(8 * s)
        c = S // 2
        self.cx = (c - gap // 2 - self.tw // 2, c + gap // 2 + self.tw // 2)
        self.roof = round(118 * s)
        self.dy = round(132 * s)                    # top of the digit floors
        self.lw, self.lh = self.p - 1, self.rp - 2  # a lit numeral pane: the same grid, fuller glass
        self.water = round(318 * s)


def mixc(a, b, t):
    a, b = hexrgb(a) if isinstance(a, str) else a, hexrgb(b) if isinstance(b, str) else b
    return tuple(int(lerp(a[i], b[i], t)) for i in range(3))


def column(S, stops, y1):
    col = Image.new("RGB", (1, S))
    for y in range(S):
        col.putpixel((0, y), tuple(int(v) for v in ramp(stops, min(1.0, y / y1))))
    return col.resize((S, S))


def dithered(im, seed=3, amp=5):
    w, h = im.size
    rnd = random.Random(seed)
    n = Image.frombytes("L", im.size, rnd.randbytes(w * h)).point(lambda v: 128 + (v - 128) * amp // 256)
    return ImageChops.add(im, Image.merge("RGB", [n] * 3), 1, -128)


def haze_band(im, colour, y0, y1, alpha):
    S = im.width
    col = Image.new("L", (1, S))
    for y in range(S):
        t = max(0.0, min(1.0, (y - y0) / max(1, y1 - y0)))
        col.putpixel((0, y), int(alpha * t * t * (3 - 2 * t)) if y < y1 + 1 else 0)
    im.alpha_composite(tint(col.resize((S, S)), hexrgb(colour)))


def city(L, seed, specs, colour, lit, lit_alpha, density):
    """A rank of slim towers: (centre x, top y, width, crown) with windows on a strict grid."""
    S, s, k = L.S, L.s, 3
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    base = L.water
    body = hexrgb(colour) if isinstance(colour, str) else colour

    def R(x0, y0, x1, y1, col):
        d.rectangle([round(x0 * s * k), round(y0 * s * k), round(x1 * s * k) - 1, round(y1 * s * k) - 1], fill=col)
    bs = base / s
    for x, top, w, crown in specs:
        x0, x1 = x - w / 2, x + w / 2
        col = body + (255,)
        lift = tuple(min(255, v + 14) for v in body) + (255,)
        R(x0, top, x1, bs, col)
        R(x0, top, x0 + 2, bs, lift)
        if crown == "step":
            R(x0 + 4, top - 7, x1 - 4, top, col)
            R(x0 + 9, top - 13, x1 - 9, top - 7, col)
            R(x - 0.5, top - 26, x + 0.7, top - 13, col)
        elif crown == "slant":
            d.polygon([(x0 * s * k, top * s * k), (x1 * s * k, (top - 14) * s * k), (x1 * s * k, top * s * k)], fill=col)
        elif crown == "spire":
            d.polygon([((x0 + 3) * s * k, top * s * k), (x * s * k, (top - 24) * s * k), ((x1 - 3) * s * k, top * s * k)], fill=col)
            R(x - 0.5, top - 36, x + 0.5, top - 20, col)
        elif crown == "round":
            d.pieslice([x0 * s * k, (top - w / 3) * s * k, x1 * s * k, (top + w / 3) * s * k], 180, 360, fill=col)
        cols = int((w - 5) // 5)
        left = x - (cols * 5 - 2) / 2
        for row in range(int((bs - top - 6) // 7)):
            run = rnd.random() < 0.08
            for c in range(cols):
                if rnd.random() < (0.5 if run else density):
                    a = int(lit_alpha * rnd.uniform(0.55, 1.0))
                    R(left + c * 5, top + 5 + row * 7, left + c * 5 + 3, top + 8 + row * 7, hexrgb(lit) + (a,))
    out = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    out.alpha_composite(im)
    return out.resize((S, S), Image.LANCZOS)


FAR = [(24, 232, 24, "flat"), (52, 204, 22, "spire"), (76, 244, 30, "flat"), (108, 190, 24, "step"), (139, 226, 28, "slant"),
       (170, 170, 22, "round"), (219, 158, 26, "spire"), (264, 186, 22, "step"), (296, 222, 30, "flat"), (330, 180, 24, "slant"),
       (362, 236, 28, "flat"), (390, 196, 22, "spire"), (420, 240, 30, "flat")]
NEAR = [(14, 272, 36, "flat"), (46, 246, 28, "slant"), (70, 284, 30, "flat"), (219, 250, 30, "step"),
        (370, 256, 30, "round"), (398, 226, 26, "step"), (428, 278, 32, "flat")]


# (column -6..6, floor) per tower; floor 0 is the top numeral floor, numerals use floors 0..6
OFFICES = (((-6, 9), (-2, 10), (3, 9), (5, 11), (-4, 12), (1, 12)),
           ((-3, 9), (6, 10), (0, 11), (-6, 11), (4, 12), (2, 9)))


def office(L, d, tower, col, floor, t=None):
    x = L.cx[tower] + col * L.p - L.ww // 2
    y = L.dy + floor * L.rp
    face = t["face"][1] if t else "#141830"
    d.rectangle([x + 1, y + 2, x + L.ww - 2, y + L.wh - 2], fill=mixc(face, "#c9823f", 0.46) + (255,))


def towers(L, t):
    """The two hero towers: dark glass, a sunlit left edge, a shaded right return and dim floors."""
    S, s, p, rp, ww, wh = L.S, L.s, L.p, L.rp, L.ww, L.wh
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    top_c, bot_c = t["face"]
    half = L.tw // 2
    face = vgrad(S, S, L.roof, L.water, top_c, bot_c)
    glass = mixc(top_c, t["haze"], 0.13)
    edge = mixc(top_c, t["haze"], 0.75)
    for i, cx in enumerate(L.cx):
        m = Image.new("L", (S, S), 0)
        md = ImageDraw.Draw(m)
        md.rectangle([cx - half, L.roof, cx + half - 1, L.water - 1], fill=255)
        md.rectangle([cx - half + round(9 * s), L.roof - round(7 * s), cx + half - round(9 * s) - 1, L.roof], fill=255)
        im.paste(face.convert("RGBA"), (0, 0), m)
        # unlit windows: reflective near the sky, fading down the facade
        r = 0
        y = L.dy - rp
        while y + wh < L.water - 6 * s:
            fade = max(0.25, 1 - (y - L.roof) / (L.water - L.roof))
            zone = L.dy <= y < L.dy + 7 * rp
            col = mixc(mixc(top_c, bot_c, (y - L.roof) / (L.water - L.roof)), glass, fade * (0.75 if zone else 1.0))
            for c in range(-6, 7):
                x = cx + c * p - ww // 2
                d.rectangle([x, y, x + ww - 1, y + wh - 1], fill=col + (255,))
            y += rp
            r += 1
        d.line([cx - half, L.roof, cx - half, L.water], fill=edge + (255,), width=max(1, round(2 * s)))
        d.rectangle([cx + half - round(4 * s), L.roof, cx + half - 1, L.water], fill=mixc(bot_c, "#000000", 0.35) + (255,))
        d.line([cx - half, L.roof, cx + half - 1, L.roof], fill=edge + (255,))
        d.line([cx - half + round(9 * s), L.roof - round(7 * s), cx + half - round(9 * s) - 1, L.roof - round(7 * s)], fill=edge + (255,))
        # ordinary offices: small dim panes, never within two floors of the numerals
        for col_, floor in OFFICES[i]:
            office(L, d, i, col_, floor, t)
    return im


# front rank of mid-rises along the quay: (left, right, top, roof style); all stay below the time
FRONT = [(0, 30, 286, "flat"), (31, 58, 268, "cap"), (59, 82, 292, "flat"), (83, 104, 279, "tank"), (105, 140, 298, "flat"),
         (141, 160, 284, "cap"), (161, 196, 301, "flat"), (197, 213, 270, "mast"), (214, 241, 290, "cap"), (242, 278, 302, "flat"),
         (279, 298, 282, "tank"), (299, 334, 296, "flat"), (335, 357, 274, "cap"), (358, 388, 291, "flat"), (389, 414, 262, "mast"),
         (415, 438, 288, "flat")]


def front_row(L, t):
    S, s, k = L.S, L.s, 4
    im, d = canvas(S, k)
    body = mixc(t["face"][1], t["near"], 0.3)
    rim = mixc(body, t["haze"], 0.5)
    rnd = random.Random(77)
    base = L.water / s

    def R(x0, y0, x1, y1, col):
        d.rectangle([round(x0 * s * k), round(y0 * s * k), round(x1 * s * k) - 1, round(y1 * s * k) - 1], fill=col + (255,))
    for x0, x1, top, style in FRONT:
        top += 14 if top < 292 else 6
        shade = mixc(body, "#000000", rnd.uniform(0, 0.22))
        R(x0, top, x1, base, shade)
        R(x0, top, x1, top + 1.2, rim)
        R(x0, top, x0 + 1.2, base, mixc(shade, t["haze"], 0.3))
        mid = (x0 + x1) / 2
        if style == "cap":
            R(x0 + 4, top - 4, x1 - 4, top, shade)
            R(x0 + 4, top - 4, x1 - 4, top - 3, rim)
        elif style == "tank":
            R(mid - 5, top - 8, mid + 5, top - 3, shade)
            R(mid - 4, top - 3, mid - 3, top, shade)
            R(mid + 3, top - 3, mid + 4, top, shade)
        elif style == "mast":
            R(mid - 0.6, top - 14, mid + 0.6, top, rim)
        cols = int((x1 - x0 - 6) // 6)
        left = mid - (cols * 6 - 3) / 2
        y = top + 6
        while y + 4 < base - 6:
            for c in range(cols):
                if rnd.random() < 0.2:
                    col = mixc(shade, rnd.choice(["#ffc980", "#ffc980", "#ffe2b0", "#c9d8ff"]), rnd.uniform(0.35, 0.75))
                else:
                    col = mixc(shade, t["haze"], 0.1)
                R(left + c * 6, y, left + c * 6 + 3, y + 4, col)
            y += 8
    # a line of dark trees on the embankment
    x = -4.0
    while x < 442:
        r = rnd.uniform(3.5, 6.5)
        col = mixc(body, "#06140f", 0.6)
        d.ellipse([(x - r) * s * k, (base - 3 - r * 1.5) * s * k, (x + r) * s * k, (base - 3 + r * 0.5) * s * k], fill=col + (255,))
        x += rnd.uniform(6, 13)
    return down(im, S)


def side_faces(L, t):
    """The return walls that give the two towers their depth: lit on the left, shaded on the right."""
    S, s, k = L.S, L.s, 4
    im, d = canvas(S, k)
    half, w = L.tw // 2, 11 * s
    for i, cx in enumerate(L.cx):
        sign = -1 if i == 0 else 1
        x0 = cx + sign * half
        x1 = x0 + sign * w
        col = mixc(t["face"][0], t["haze"], 0.38) if i == 0 else mixc(t["face"][1], "#000000", 0.25)
        pts = [(x0, L.roof), (x1, L.roof + 9 * s), (x1, L.water), (x0, L.water)]
        d.polygon([(x * k, y * k) for x, y in pts], fill=col + (255,))
        y = L.dy - L.rp
        while y < L.water:
            d.line([x0 * k, (y + L.wh) * k, x1 * k, (y + L.wh + 3 * s) * k], fill=mixc(col, "#000000", 0.35) + (255,), width=round(1.6 * s * k))
            y += L.rp
        d.line([x1 * k, (L.roof + 9 * s) * k, x1 * k, L.water * k], fill=mixc(col, t["haze"], 0.35) + (255,), width=round(1.2 * s * k))
    return down(im, S)


def colon(L, colour, halo=True):
    S, s = L.S, L.s
    im, d = canvas(S, 4)
    c = S / 2
    for row in (2, 4):
        y = L.dy + row * L.rp + L.wh / 2
        r = 3.4 * s
        d.rounded_rectangle([(c - r) * 4, (y - r) * 4, (c + r) * 4, (y + r) * 4], radius=1.5 * 4, fill=colour)
    out = down(im, S)
    return glow(out, 4 * s, 0.7) if halo else out


def rooftops(L, t):
    """Sign frames on the two roofs and the mast that carries the beacon."""
    S, s, k = L.S, L.s, 4
    im, d = canvas(S, k)
    steel = mixc(t["face"][1], t["haze"], 0.28)
    lit = mixc(t["face"][0], t["haze"], 0.7)

    def R(x0, y0, x1, y1, col, r=0):
        d.rounded_rectangle([x0 * k, y0 * k, x1 * k, y1 * k], radius=r * k, fill=col + (255,))
    for cx in L.cx:
        R(cx - 52 * s, 106.5 * s, cx + 52 * s, 111 * s, mixc(t["face"][0], t["haze"], 0.22))
        R(cx - 52 * s, 106.5 * s, cx + 52 * s, 107.5 * s, lit)
        for fx in range(-48, 49, 12):
            R(cx + (fx - 0.6) * s, 111 * s, cx + (fx + 0.6) * s, 118 * s, lit)
        for dx in (-44, -15, 15, 44):
            R(cx + (dx - 1) * s, 104 * s, cx + (dx + 1) * s, 112 * s, steel)
        R(cx - 71 * s, 79 * s, cx + 71 * s, 106 * s, lit, 3 * s)
        R(cx - 70 * s, 80 * s, cx + 70 * s, 105 * s, mixc(t["face"][1], "#000000", 0.25), 2 * s)
    x = L.cx[1]
    R(x - 1 * s, 52 * s, x + 1 * s, 79 * s, steel)
    R(x - 5 * s, 66 * s, x + 5 * s, 67.5 * s, steel)
    R(x - 3.5 * s, 58 * s, x + 3.5 * s, 59.5 * s, steel)
    return down(im, S)


def backdrop(L, key):
    S, s = L.S, L.s
    t = TIMES[key]
    im = column(S, t["sky"], L.water).convert("RGBA")
    rnd = random.Random(17)
    k = 3
    if t["stars"]:
        st = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
        d = ImageDraw.Draw(st)
        for _ in range(t["stars"]):
            x, y = rnd.uniform(0, S), rnd.uniform(0, S * 0.45) ** 1.0
            r = rnd.choice([0.5, 0.6, 0.8, 1.1]) * s
            d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=(232, 236, 255, int(rnd.uniform(90, 220) * (1 - y / S * 1.6))))
        im.alpha_composite(down(st, S))
    # a few long thin clouds lit from below
    cl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(cl)
    cloud = mixc(t["haze"], "#ffffff", 0.12)
    for x, y, w, h, a in ((58, 58, 96, 5, 70), (96, 66, 70, 4, 55), (318, 46, 110, 5, 60), (20, 150, 80, 6, 85), (398, 132, 110, 6, 90),
                          (214, 40, 70, 4, 40)):
        d.ellipse([(x - w / 2) * s, (y - h / 2) * s, (x + w / 2) * s, (y + h / 2) * s], fill=cloud + (a,))
    im.alpha_composite(cl.filter(ImageFilter.GaussianBlur(2.6 * s)))
    if key in ("night", "dusk"):  # crescent moon, upper left
        n = 4
        m = Image.new("L", (S * n, S * n), 0)
        d = ImageDraw.Draw(m)
        mx, my, r = 150 * s, 46 * s, 11 * s
        d.ellipse([(mx - r) * n, (my - r) * n, (mx + r) * n, (my + r) * n], fill=255)
        d.ellipse([(mx - r * 0.45) * n, (my - r * 1.3) * n, (mx + r * 1.55) * n, (my + r * 0.7) * n], fill=0)
        m = m.resize((S, S), Image.LANCZOS)
        im.alpha_composite(tint(m.filter(ImageFilter.GaussianBlur(7 * s)).point(lambda v: int(v * 0.7)), (200, 210, 255)))
        im.alpha_composite(tint(m, (250, 240, 214)))
    lit_a = {"night": 190, "dusk": 180, "dawn": 130, "day": 60}[key]
    im.alpha_composite(city(L, 2, FAR, mixc(t["far"], t["haze"], 0.25), "#ffd9a0", int(lit_a * 0.6), 0.09))
    haze_band(im, t["haze"], 210 * s, L.water, 190)
    im.alpha_composite(city(L, 9, NEAR, t["near"], "#ffcf8a", int(lit_a * 0.8), 0.13))
    haze_band(im, t["haze"], 268 * s, L.water, 105)
    im.alpha_composite(side_faces(L, t))
    im.alpha_composite(towers(L, t))
    im.alpha_composite(front_row(L, t))
    im.alpha_composite(rooftops(L, t))
    im.alpha_composite(colon(L, (255, 228, 170, 255)))
    river(L, t, im)
    return dithered(im.convert("RGB"))


def river(L, t, im):
    """Mirror the city into the water, broken into ripples, then the quay and its lamps."""
    S, s, wl = L.S, L.s, L.water
    h = S - wl
    src = im.crop((0, wl - int(h * 1.7), S, wl)).transpose(Image.FLIP_TOP_BOTTOM).resize((S, h), Image.BILINEAR)
    src = src.filter(ImageFilter.GaussianBlur(0.6 * s)).convert("RGB")
    water = Image.new("RGB", (S, h))
    rnd = random.Random(31)
    deep = hexrgb(t["water"])
    y = 0
    while y < h:
        th = max(1, round(rnd.choice([2, 2, 3]) * s))
        off = round(math.sin(y * 0.55) * (2 + y / h * 7) * s + rnd.uniform(-3, 3) * s)
        row = src.crop((0, y, S, min(h, y + th)))
        row = ImageChops.offset(row, off, 0)
        mix = 0.18 + 0.52 * (y / h) + (0.26 if rnd.random() < 0.3 else 0)
        water.paste(Image.blend(row, Image.new("RGB", row.size, deep), min(0.95, mix)), (0, y))
        y += th
    im.paste(water, (0, wl))
    # quay line with small warm lamps and their long reflections
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rectangle([0, wl - round(3 * s), S, wl], fill=mixc(t["water"], "#000000", 0.3) + (255,))
    d.line([0, wl - round(3 * s), S, wl - round(3 * s)], fill=mixc(t["water"], t["haze"], 0.55) + (255,))
    for i in range(-7, 8):
        x = S // 2 + i * round(29 * s)
        d.rectangle([x - 1, wl - round(5 * s), x + 1, wl - round(3 * s)], fill=(255, 214, 140, 255))
        yy, a = wl + 3, 150.0
        while yy < wl + 34 * s:
            w = rnd.choice([0, 1, 2])
            d.line([x - w, yy, x + w, yy], fill=(255, 196, 120, int(a)))
            yy += rnd.choice([2, 3, 4])
            a *= 0.82
    im.alpha_composite(glow(lay, 2 * s, 0.6))


def glints(L, seed):
    S, s = L.S, L.s
    im, d = canvas(S, 3)
    rnd = random.Random(seed)
    for _ in range(60):
        y = L.water + 6 * s + rnd.random() ** 1.2 * (S - L.water - 14 * s)
        x = rnd.uniform(20 * s, S - 20 * s)
        w = rnd.uniform(3, 12) * s
        col = rnd.choice([(255, 204, 138), (255, 236, 200), (170, 190, 240)])
        d.rounded_rectangle([(x - w / 2) * 3, y * 3, (x + w / 2) * 3, (y + 1.3 * s) * 3], radius=2, fill=col + (rnd.randint(70, 150),))
    return down(im, S)


def switching(L, k):
    """A handful of office windows that this group turns on: on the towers, well below the time."""
    im = Image.new("RGBA", (L.S, L.S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    spots = [[(0, -4, 9), (1, 4, 10)], [(0, 1, 11), (1, -4, 10)], [(0, 6, 10), (1, 5, 9)], [(1, -1, 10), (0, -5, 11)]][k]
    for tower, col, floor in spots:
        office(L, d, tower, col, floor)
    return im


def ferry(L):
    """A lit river ferry with its wake and broken reflection, seen side on."""
    s, k = L.s * 1.55, 4
    w, h = round(66 * s), round(29 * s)
    im = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def P(*v):
        return [a * s * k for a in v]
    d.polygon(P(9, 12, 64, 12, 57, 18, 15, 18), fill=(236, 232, 224, 255))
    d.polygon(P(11.5, 15, 60.5, 15, 57, 18, 15, 18), fill=(176, 62, 58, 255))
    d.rounded_rectangle(P(18, 5.5, 52, 12), radius=2 * s * k, fill=(250, 246, 236, 255))
    d.rounded_rectangle(P(26, 2, 42, 6), radius=1.2 * s * k, fill=(214, 214, 222, 255))
    d.rectangle(P(36, 0.3, 39, 2.5), fill=(176, 62, 58, 255))
    for x in range(21, 50, 6):
        d.rectangle(P(x, 7, x + 4, 10.4), fill=(255, 190, 70, 255))
    for x in (29, 34):
        d.rectangle(P(x, 3, x + 3, 5), fill=(70, 80, 120, 255))
    d.ellipse(P(60.5, 8.6, 63.5, 11.6), fill=(120, 255, 170, 255))
    d.ellipse(P(10, 8.6, 13, 11.6), fill=(255, 110, 100, 255))
    for y, x0, x1, a in ((20.3, 20, 52, 220), (22.6, 24, 34, 170), (22.6, 38, 55, 140), (25, 22, 30, 110), (25, 34, 48, 120), (27.4, 29, 41, 80)):
        d.line(P(x0, y, x1, y), fill=(255, 204, 122, a), width=round(1.3 * s * k))
    for y, x0, x1, a in ((18.6, 0, 16, 190), (21, 3, 11, 110)):
        d.line(P(x0, y, x1, y), fill=(214, 228, 255, a), width=round(1.2 * s * k))
    im = im.resize((w, h), Image.LANCZOS)
    halo = im.getchannel("A").filter(ImageFilter.GaussianBlur(3 * L.s)).point(lambda v: int(v * 0.6))
    out = tint(halo, (255, 190, 110))
    out.alpha_composite(im)
    return out


# ------------------------------------------------------------------ always-on
def turned(im, k):
    """The same artwork with its lights turned down; the shape (alpha) is untouched."""
    out = im.convert("RGB").point([round(v * k) for v in range(256)] * 3).convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


def sky_glow(S, s):
    """The city's light on the night sky: strongest behind and between the towers, easing to nothing
    towards the rim, up into the sky and down to the quay."""
    def ease(u):
        u = min(1.0, max(0.0, u))
        return u * u * (3 - 2 * u)
    across = [ease((222 - abs((x + 0.5) / s - 219)) / 124) for x in range(S)]
    m = Image.new("L", (S, S), 0)
    px = m.load()
    for y in range(S):
        Y = (y + 0.5) / s
        up = ease((Y - 56) / 130) if Y < 186 else ease((318 - Y) / 126)
        for x in range(S):
            px[x, y] = round(255 * up * across[x])
    return Image.merge("RGB", [m.point([round(v / 255 * c) for v in range(256)]) for c in (90, 134, 236)])


def night_city(L):
    """The same city after midnight: dark buildings against the sky glow and a few warm windows."""
    S, s = L.S, L.s
    t = TIMES["night"]
    im = sky_glow(S, s).convert("RGBA")
    for seed, specs, colour, strength in ((2, FAR, (13, 19, 40), 120), (9, NEAR, (7, 10, 23), 165)):
        rank = city(L, seed, specs, colour, "#ffc478", strength, 0.035)
        # the rank thins into the dark towards the rim and its foot
        side = Image.new("L", (S, 1))
        for x in range(S):
            side.putpixel((x, 0), round(255 * min(1.0, max(0.0, (min(x, S - 1 - x) - 6) / (80 * s)))))
        rank.putalpha(ImageChops.multiply(rank.getchannel("A"), side.resize((S, S))))
        im.alpha_composite(rank)
    # the two towers: the sunlit left return, dim glass, a handful of offices still at work
    fade = Image.new("L", (1, S))
    for y in range(S):
        fade.putpixel((0, y), round(255 * min(1.0, max(0.0, (L.water - y) / (L.water - L.roof) * 1.5))))
    fade = fade.resize((S, S))
    for layer, k in ((side_faces(L, t), 0.7), (towers(L, t), 0.3)):
        dim_ = turned(layer, k)
        im.alpha_composite(Image.composite(dim_, turned(layer, 0.12), fade))
    d = ImageDraw.Draw(im)
    for i, cx in enumerate(L.cx):
        for col, floor in OFFICES[i]:
            x, y = cx + col * L.p - L.ww // 2, L.dy + floor * L.rp
            if y + L.wh < L.water - 34 * s:
                d.rectangle([x + 1, y + 2, x + L.ww - 2, y + L.wh - 2], fill=(98, 68, 40, 255))
    # the quay buildings in silhouette with their own few lights
    front = front_row(L, t)
    front = Image.merge("RGBA", [Image.new("L", (S, S), v) for v in (3, 4, 10)] + [front.getchannel("A")])
    im.alpha_composite(front)
    d = ImageDraw.Draw(im)
    for x, y in ((12, 306), (67, 312), (91, 298), (121, 316), (172, 318), (205, 292), (262, 320),
                 (286, 302), (343, 294), (370, 312), (401, 284), (425, 308)):
        d.rectangle([round(x * s), round(y * s), round((x + 3) * s) - 1, round((y + 4) * s) - 1], fill=(150, 108, 62, 255))
    # the river: the quay lamps drawn down into it
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rnd = random.Random(31)
    wl = L.water
    for i in range(-5, 6):
        x = S // 2 + i * round(29 * s)
        a = 1.0 - abs(i) / 8
        d.rectangle([x - 1, wl - round(5 * s), x + 1, wl - round(3 * s)], fill=(178, 140, 88, int(255 * a)))
        yy, f = wl + 3, 120.0 * a
        while yy < wl + 34 * s:
            w = rnd.choice([0, 1, 2])
            d.line([x - w, yy, x + w, yy], fill=(232, 168, 100, int(f)))
            yy += rnd.choice([2, 3, 4])
            f *= 0.82
    im.alpha_composite(lay)
    # crescent moon and the roof beacon on its mast
    n = 4
    m = Image.new("L", (S * n, S * n), 0)
    d = ImageDraw.Draw(m)
    mx, my, r = S - L.cx[1], 52 * s, 11 * s  # mirrors the beacon across the centre line
    d.ellipse([(mx - r) * n, (my - r) * n, (mx + r) * n, (my + r) * n], fill=255)
    d.ellipse([(mx - r * 0.45) * n, (my - r * 1.3) * n, (mx + r * 1.55) * n, (my + r * 0.7) * n], fill=0)
    im.alpha_composite(tint(m.resize((S, S), Image.LANCZOS), (130, 126, 112)))
    mast = turned(rooftops(L, t), 0.55)
    mast.paste((0, 0, 0, 0), (0, round(79 * s), S, S))
    im.alpha_composite(mast)
    d = ImageDraw.Draw(im)
    x, y, r = L.cx[1], 52 * s, 3 * s
    d.ellipse([x - r, y - r, x + r, y + r], fill=(150, 54, 44, 255))
    # floor under the whole plate, then dither, so every fade ends in true black
    out = im.convert("RGB").point([max(0, v - 11) * 255 // 244 for v in range(256)] * 3)
    noise = Image.frombytes("L", out.size, random.Random(5).randbytes(S * S)).point(lambda v: v // 128)
    lift = ImageChops.multiply(Image.merge("RGB", [noise] * 3), out.point([255 if v > 1 else 0 for v in range(256)] * 3))
    return ImageChops.add(out, lift)


# ------------------------------------------------------------------ window numerals
DIGITS = {
    "0": ".###. #...# #...# #...# #...# #...# .###.", "1": "..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.",
    "2": ".###. #...# ....# ...#. ..#.. .#... #####", "3": "####. ....# ....# .###. ....# ....# ####.",
    "4": "...#. ..##. .#.#. #..#. ##### ...#. ...#.", "5": "##### #.... ####. ....# ....# #...# .###.",
    "6": ".###. #.... #.... ####. #...# #...# .###.", "7": "##### ....# ...#. ..#.. .#... .#... .#...",
    "8": ".###. #...# #...# .###. #...# #...# .###.", "9": ".###. #...# #...# .#### ....# ....# .###.",
}


def windows_font(L, name, style):
    """Each numeral is the set of windows left on, on the towers' own grid."""
    p, rp, ww, wh, s = L.p, L.rp, L.ww, L.wh, L.s
    pad = round(8 * s)
    W, Hh = 6 * p, 7 * rp + 2 * pad
    imgs, rows = {}, []
    for ch, pattern in DIGITS.items():
        lit = Image.new("RGBA", (W, Hh), (0, 0, 0, 0))
        d = ImageDraw.Draw(lit)
        for r, line in enumerate(pattern.split()):
            for c, on in enumerate(line):
                if on != "#":
                    continue
                x, y = (c + 1) * p - L.lw // 2, pad + r * rp - (L.lh - wh) // 2
                if style == "lit":
                    for j in range(L.lh):
                        col = mixc("#fffdf2", "#ffda8a", j / (L.lh - 1))
                        d.line([x, y + j, x + L.lw - 1, y + j], fill=col + (255,))
                elif style == "aod":  # the same panes, their lamps turned down
                    for j in range(L.lh):
                        col = mixc("#c9c3b0", "#bd9a5c", j / (L.lh - 1))
                        d.line([x, y + j, x + L.lw - 1, y + j], fill=col + (255,))
                else:  # reflection
                    d.rectangle([x, y, x + L.lw - 1, y + L.lh - 1], fill=(255, 212, 134, 255))
        if style == "lit":
            a = lit.getchannel("A").filter(ImageFilter.GaussianBlur(3 * s)).point(lambda v: min(255, int(v * 1.6)))
            out = tint(a, (255, 180, 78))
            out.alpha_composite(lit)
        elif style == "refl":
            out = lit.crop((0, pad, W, pad + 7 * rp)).transpose(Image.FLIP_TOP_BOTTOM).resize((W, round(34 * s)), Image.BILINEAR)
            out = out.filter(ImageFilter.GaussianBlur(0.8 * s))
            rip = Image.new("RGBA", out.size, (0, 0, 0, 0))
            rnd = random.Random(12)
            y, step = 0, max(4, round(5 * s))
            while y < out.height:
                row = out.crop((0, y, W, min(out.height, y + step - 2)))
                row.putalpha(row.getchannel("A").point(lambda v, f=1 - 0.45 * y / out.height: int(v * 0.8 * f)))
                rip.alpha_composite(row, (0, y), (0, 0))
                rip.paste(ImageChops.offset(row, round(rnd.uniform(-5, 5) * s), 0), (0, y))
                y += step
            out = rip
        else:
            out = lit
        key = f"{name}_{ch}"
        imgs[key] = out
        rows.append(f'<Character name="{ch}" resource="{key}" width="{W}" height="{out.height}"/>')
    return imgs, f'<BitmapFont name="{name}">' + "".join(rows) + "</BitmapFont>", Hh, pad


def sign_font(L, name, colour, chars):
    """Outfit for the rooftop signs; '$' is a small power bolt."""
    s, k = L.s, 4
    size = 18 * s
    f = font("Outfit", size * k, wght=600)
    Hh = round(24 * s)
    _, t, _, b = f.getbbox("H0")
    base_y = (Hh * k - (b - t)) / 2 - t
    imgs, table = {}, {}
    for c in chars:
        u = c.upper()
        key = f"{name}_{ord(u):x}"
        if key not in imgs:
            if u == "$":
                W = round(14 * s)
                big = Image.new("L", (W * k, Hh * k), 0)
                y0 = Hh * k / 2 - 7.5 * s * k
                pts = [(7, 0), (1, 8.5), (5, 8.5), (3.5, 15), (10, 6), (6, 6), (8.5, 0)]
                ImageDraw.Draw(big).polygon([((x + 1.5) * s * k, y0 + y * s * k) for x, y in pts], fill=255)
            else:
                adv = f.getlength(u) / k + s * 0.8
                W = max(1, round(adv)) + 2
                big = Image.new("L", (W * k, Hh * k), 0)
                ImageDraw.Draw(big).text(((W * k - f.getlength(u)) / 2, base_y), u, font=f, fill=255)
            imgs[key] = tint(big.resize((W, Hh), Image.LANCZOS), colour)
        table[c] = (key, imgs[key])
    rows = "".join(f'<Character name="{c}" resource="{key}" width="{im.width}" height="{Hh}"/>' for c, (key, im) in table.items())
    return imgs, f'<BitmapFont name="{name}">{rows}</BitmapFont>', table, Hh


def build(S):
    L = Layout(S)
    s = L.s
    imgs = {f"bg_{k}": backdrop(L, k) for k in TIMES}
    for k in range(4):
        imgs[f"sw{k}"] = switching(L, k)
    imgs["gl0"], imgs["gl1"] = glints(L, 40), glints(L, 41)
    imgs["ferry"] = ferry(L)

    fades = {
        "dawn": f"({H} >= 5 && {H} < 9) ? 255 : 0",
        "day": f"({H} >= 8 && {H} < 18) ? clamp(({H} - 8) * 255, 0, 255) : 0",
        "dusk": f"({H} >= 17 && {H} < 21) ? clamp(({H} - 17) * 255, 0, 255) : 0",
        "night": f"{H} < 5 ? 255 : ({H} < 6 ? clamp((6 - {H}) * 255, 0, 255) : clamp(({H} - 20) * 255, 0, 255))",
    }

    def alpha(expr, ease=0):
        anim = f'<Animation duration="{ease:g}" interpolation="LINEAR"/>' if ease else ""
        return f'<Transform target="alpha" value="{xml_escape(expr)}">{anim}</Transform>'

    # numerals on the facades
    fonts = []
    for style, name in (("lit", "skl"), ("aod", "ska"), ("refl", "skr")):
        g, xml, hh_, pad = windows_font(L, name, style)
        imgs.update(g)
        fonts.append(xml)
    lit_h = 7 * L.rp + 2 * round(8 * s)
    pad = round(8 * s)
    refl_h = round(34 * s)
    boxes = [(cx - L.tw // 2, L.tw) for cx in L.cx]

    def clock(fam, y, h):
        return [time_text(fmt, x, y, w, h, fam, h) for fmt, (x, w) in zip(("h", "mm"), boxes)]

    chars = "0123456789 %$ABCDEFGHIJLMNOPRSTUVWYabcdefghijlmnoprstuvwy"
    di, dx_, dtab, sh_ = sign_font(L, "sks", (255, 232, 190), chars)
    ai, ax_, _, _ = sign_font(L, "skn", (166, 151, 122), chars)
    imgs.update(di)
    imgs.update(ai)
    fonts += [dx_, ax_]
    sy = round(92.5 * s - sh_ / 2)

    def signs(fam, left=L.cx[0]):
        return [text(left - round(69 * s), sy, round(138 * s), sh_, "%s %s %s", ["[DAY_OF_WEEK_S]", "[DAY]", "[MONTH_S]"],
                     size=sh_, family=fam, bitmap=True),
                text(L.cx[1] - round(69 * s), sy, round(138 * s), sh_, "$ %s%%", ["[BATTERY_PERCENT]"], size=sh_, family=fam, bitmap=True)]

    # beacon: a slow four-second breath on top of the mast
    n = round(26 * s)
    n += n % 2
    bk = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    big, d = canvas(n, 4)
    d.ellipse([(n / 2 - 3 * s) * 4, (n / 2 - 3 * s) * 4, (n / 2 + 3 * s) * 4, (n / 2 + 3 * s) * 4], fill=(255, 92, 76, 255))
    bk = glow(down(big, n), 3.5 * s, 2.0)
    imgs["beacon"] = bk
    beacon_xy = (L.cx[1] - n // 2, round(52 * s) - n // 2)
    beacon = part_image("beacon", *beacon_xy, n, n,
                        inner=alpha("150 + 105 * sin(([SECOND_MILLISECOND] % 4) * 1.5708)", 0.1))

    # ferry: left to right once a minute
    fw, fh = imgs["ferry"].size
    fy = round(370 * s)
    boat = part_image("ferry", -fw, fy, fw, fh, inner=(
        f'<Transform target="x" value="{xml_escape(f"0 - {fw} + {S + fw} * [SECOND_MILLISECOND] / 60")}">'
        '<Animation duration="0.1" interpolation="LINEAR"/></Transform>'))

    sws = [full_image(f"sw{k}", S, alpha(f"(([MINUTE] + {k * 2}) % 7) < {3 + k % 2} ? 255 : 0", 1.5)) for k in range(4)]
    wave = "sin([SECOND_MILLISECOND] * 1.0472)"  # six-second swell
    water = [full_image("gl0", S, alpha(f"128 + 127 * {wave}", 0.1)), full_image("gl1", S, alpha(f"128 - 127 * {wave}", 0.1))]
    ry = round(342 * s)

    # always-on: the city after midnight behind the same window numerals and date
    aod = night_city(L).convert("RGBA")
    aod.alpha_composite(colon(L, (192, 170, 124, 255), halo=False))
    imgs["aod"] = aod.convert("RGB")

    scene = "\n    ".join([
        group("active", S, [
            *[full_image(f"bg_{k}", S, alpha(fades[k])) for k in TIMES],
            *sws, beacon,
            *clock("skr", ry, refl_h),
            *water, boat,
            *clock("skl", L.dy - pad, lit_h),
            *signs("sks"),
        ], "active"),
        group("ambient", S, [
            full_image("aod", S), *clock("ska", L.dy - pad, lit_h), signs("skn", S // 2)[0],
        ], "ambient"),
    ])

    # picker thumbnail: dusk
    pre = imgs["bg_dusk"].convert("RGBA")
    pre.alpha_composite(imgs["sw0"])
    pre.alpha_composite(imgs["beacon"], beacon_xy)
    pre.alpha_composite(imgs["gl0"])
    pre.alpha_composite(imgs["ferry"], (round(245 * s), fy))
    for (x, w), digits in zip(boxes, ("10", "08")):
        gx = x + (w - len(digits) * 6 * L.p) // 2
        for i, ch in enumerate(digits):
            pre.alpha_composite(imgs[f"skl_{ch}"], (gx + i * 6 * L.p, L.dy - pad))
            pre.alpha_composite(imgs[f"skr_{ch}"], (gx + i * 6 * L.p, ry))
    for cx, word in zip(L.cx, ("FRI 18 DEC", "$ 74%")):
        x = cx - sum(dtab[c][1].width for c in word) // 2
        for c in word:
            pre.alpha_composite(dtab[c][1], (x, sy))
            x += dtab[c][1].width
    return {"images": imgs, "scene": scene, "bitmap_fonts": "\n    ".join(fonts), "preview": circle_clip(pre).convert("RGB")}
