"""Snow Globe: a winter village under glass. The time stands above the roofs in cranberry numerals
capped with snow, the sky and the windows follow the hour, snow falls in three slow layers that lean
with the wrist, and the date and battery are engraved on the brass base of the globe."""
import math
import random

from faces.lib import *

NAME = "Snow Globe"
CLOCK = "DIGITAL"

K = 4
H = "[HOUR_0_23_MINUTE]"
TILT = "clamp([ACCELEROMETER_ANGLE_X], -40, 40)"

SKIES = {
    "day": dict(sky=[(0, "#3f6fae"), (0.45, "#77a5d4"), (0.8, "#bcd7ec"), (1, "#e6eff6")],
                far="#b4cbe4", mid="#d5e4f2", snow="#f6faff", shade="#b7cde6", pine="#2f5d54", pine2="#48766a",
                wall=["#b5654f", "#d7b177", "#8a6a86", "#6c8a8f"], win="#ffd57e", halo=0.35, roof="#6a3b37", stars=0),
    "dusk": dict(sky=[(0, "#232458"), (0.4, "#5a427c"), (0.72, "#c26d80"), (1, "#f4b886")],
                 far="#80689a", mid="#a997c0", snow="#e4ddef", shade="#998dbb", pine="#24364c", pine2="#374b63",
                 wall=["#8d4a47", "#a9805f", "#634a70", "#4a5f74"], win="#ffca66", halo=0.8, roof="#4b2a36", stars=14),
    "night": dict(sky=[(0, "#050a1e"), (0.45, "#0e1a40"), (0.8, "#22386a"), (1, "#3b5888")],
                  far="#2c4572", mid="#4a699c", snow="#a9c1e6", shade="#5e7bac", pine="#0f2536", pine2="#1b374a",
                  wall=["#55303d", "#66503f", "#3b3055", "#2c4057"], win="#ffc45a", halo=1.0, roof="#2b1c2e", stars=70),
}


def mixc(a, b, t):
    a = hexrgb(a) if isinstance(a, str) else a
    b = hexrgb(b) if isinstance(b, str) else b
    return tuple(int(lerp(a[i], b[i], t)) for i in range(3))


def bez(p0, p1, p2, n=10):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


class Pen:
    """Draws in 438-unit coordinates onto a supersampled layer."""

    def __init__(self, S):
        self.S = S
        self.k = S / 438 * K
        self.im = Image.new("RGBA", (S * K, S * K), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def pts(self, p):
        return [(x * self.k, y * self.k) for x, y in p]

    def poly(self, p, col, a=255):
        self.d.polygon(self.pts(p), fill=tuple(col) + (a,))

    def rect(self, x0, y0, x1, y1, col, r=0, a=255):
        k = self.k
        self.d.rounded_rectangle([x0 * k, y0 * k, x1 * k, y1 * k], radius=r * k, fill=tuple(col) + (a,))

    def oval(self, x0, y0, x1, y1, col, a=255):
        k = self.k
        self.d.ellipse([x0 * k, y0 * k, x1 * k, y1 * k], fill=tuple(col) + (a,))

    def line(self, p, col, w, a=255):
        self.d.line(self.pts(p), fill=tuple(col) + (a,), width=max(1, round(w * self.k)), joint="curve")
        for x, y in (p[0], p[-1]):
            self.oval(x - w / 2, y - w / 2, x + w / 2, y + w / 2, col, a)

    def done(self):
        return down(self.im, self.S)


def pine(pen, cx, base, h, w, t, col=None):
    """A pine of four drooping tiers, each with a soft cap of snow on its upper left."""
    body = hexrgb(col or t["pine"])
    pen.rect(cx - w * 0.06, base - h * 0.14, cx + w * 0.06, base, mixc(t["roof"], "#000000", 0.2))
    tiers = 4
    for i in range(tiers):                      # lowest first
        u = i / tiers
        bw = w * (1 - u * 0.62) / 2
        yb = base - h * 0.10 - h * 0.62 * u
        yt = yb - h * (0.40 - 0.04 * i)
        if i == tiers - 1:
            yt = base - h
        left = bez((cx, yt), (cx - bw * 0.35, yb - (yb - yt) * 0.3), (cx - bw, yb))
        under = bez((cx - bw, yb), (cx, yb - h * 0.09), (cx + bw, yb))
        right = bez((cx + bw, yb), (cx + bw * 0.35, yb - (yb - yt) * 0.3), (cx, yt))
        pen.poly(left + under + right, body)
        pen.poly(bez((cx, yt), (cx + bw * 0.3, yb - (yb - yt) * 0.35), (cx + bw, yb)) + [(cx + bw * 0.25, yb - h * 0.045), (cx, yt)],
                 mixc(body, "#000000", 0.2))
        # snow lies on the shoulders of the tier
        hh = yb - yt
        cap = (bez((cx, yt), (cx - bw * 0.35, yb - hh * 0.3), (cx - bw * 0.86, yb - hh * 0.08))
               + bez((cx - bw * 0.86, yb - hh * 0.08), (cx - bw * 0.5, yb - hh * 0.34), (cx - bw * 0.18, yb - hh * 0.3))
               + bez((cx - bw * 0.18, yb - hh * 0.3), (cx + bw * 0.1, yb - hh * 0.52), (cx + bw * 0.42, yb - hh * 0.36))
               + bez((cx + bw * 0.42, yb - hh * 0.36), (cx + bw * 0.2, yb - hh * 0.66), (cx, yt)))
        pen.poly(cap, mixc(t["snow"], body, 0.08))


def window(pen, lights, x, y, w, h, t, arch=False):
    frame = mixc(t["roof"], "#000000", 0.25)
    glass = hexrgb(t["win"])
    r = w / 2 if arch else 1
    pen.rect(x - 1.4, y - 1.4, x + w + 1.4, y + h + 1.4, frame, r + 1)
    pen.rect(x, y, x + w, y + h, glass, r)
    pen.rect(x, y + h * 0.55, x + w, y + h, mixc(glass, "#e8792c", 0.35), 0.8)
    pen.line([(x + w / 2, y), (x + w / 2, y + h)], frame, 1.1)
    pen.line([(x, y + h * 0.52), (x + w, y + h * 0.52)], frame, 1.1)
    pen.rect(x - 2.4, y + h + 0.8, x + w + 2.4, y + h + 3, hexrgb(t["snow"]), 1.1)
    lights.rect(x - 1, y - 1, x + w + 1, y + h + 1, glass, r)


def house(pen, lights, x, base, w, wall_h, roof_h, wall, t, chimney=True, door=True, wins=2):
    wc = hexrgb(wall)
    top = base - wall_h
    mid = x + w / 2
    if chimney:
        cx = x + w * 0.72
        pen.rect(cx, top - roof_h * 0.95, cx + w * 0.11, top - 2, mixc(t["roof"], wc, 0.35))
        pen.rect(cx - 1.5, top - roof_h * 0.95 - 3.5, cx + w * 0.11 + 1.5, top - roof_h * 0.95 + 1.5, hexrgb(t["snow"]), 2)
    pen.rect(x, top, x + w, base, wc)
    pen.rect(x + w * 0.74, top, x + w, base, mixc(wc, "#000000", 0.22))
    pen.poly([(x, top + 1), (mid, top - roof_h + 4), (x + w, top + 1)], wc)
    # roof boards and a thick rounded blanket of snow along both pitches
    o = 6
    apex = (mid, top - roof_h)
    eaves = [(x - o, top + 2.5), (x + w + o, top + 2.5)]
    pen.line([eaves[0], apex, eaves[1]], hexrgb(t["roof"]), 6.5)
    snow, shade = hexrgb(t["snow"]), hexrgb(t["shade"])
    pen.line([(eaves[0][0], eaves[0][1] - 4), (mid, apex[1] - 4)], snow, 6.5)
    pen.line([(mid, apex[1] - 4), (eaves[1][0], eaves[1][1] - 4)], mixc(snow, shade, 0.45), 6.5)
    for fx, ly in ((0.12, 0), (0.3, 1.2), (0.83, 0.4)):     # icicle drips at the eaves
        ex = x - o + (w + 2 * o) * fx
        ey = top + 2.5 - roof_h * (1 - abs(ex - mid) / (w / 2 + o)) + 2.4
        pen.poly([(ex - 1.3, ey), (ex + 1.3, ey), (ex, ey + 6 + ly * 2)], snow)
    ww, wh = w * 0.17, min(15, wall_h * 0.42)
    if door:
        dx = mid - w * 0.09
        pen.rect(dx, base - wall_h * 0.62, dx + w * 0.18, base + 2, mixc(t["roof"], "#000000", 0.1), w * 0.09)
        pen.oval(dx + w * 0.125, base - wall_h * 0.28, dx + w * 0.155, base - wall_h * 0.28 + w * 0.03, hexrgb(t["win"]))
        window(pen, lights, x + w * 0.11, top + wall_h * 0.24, ww, wh, t)
        if wins > 1:
            window(pen, lights, x + w * 0.72, top + wall_h * 0.24, ww, wh, t)
    else:
        window(pen, lights, x + w * 0.18, top + wall_h * 0.25, ww * 1.2, wh, t)
        window(pen, lights, x + w * 0.60, top + wall_h * 0.25, ww * 1.2, wh, t)
    if roof_h > 24:
        window(pen, lights, mid - 4, top - roof_h * 0.42, 8, 9, t, arch=True)


def church(pen, lights, cx, base, t):
    snow, shade = hexrgb(t["snow"]), hexrgb(t["shade"])
    wall = hexrgb(t["wall"][1])
    tw = 25
    top = base - 54
    pen.rect(cx - tw / 2, top, cx + tw / 2, base, wall)
    pen.rect(cx + tw * 0.18, top, cx + tw / 2, base, mixc(wall, "#000000", 0.2))
    tip = top - 36
    pen.poly([(cx - tw / 2 - 4, top + 2), (cx, tip), (cx + tw / 2 + 4, top + 2)], hexrgb(t["roof"]))
    pen.poly([(cx - tw / 2 - 4, top + 2), (cx, tip), (cx + 1.5, top - 12), (cx - 5, top - 7), (cx - 8, top - 1)], snow)
    pen.rect(cx - tw / 2 - 3, top - 1, cx + tw / 2 + 3, top + 4, mixc(snow, shade, 0.3), 2.4)
    pen.line([(cx, tip - 11), (cx, tip + 2)], hexrgb(t["win"]), 1.8)
    pen.line([(cx - 4, tip - 7), (cx + 4, tip - 7)], hexrgb(t["win"]), 1.8)
    window(pen, lights, cx - 4.5, top + 12, 9, 15, t, arch=True)
    window(pen, lights, cx - 4.5, base - 24, 9, 24, t, arch=True)


def hill(pen, curve, col, bottom=438):
    pts = []
    for (p0, p1, p2) in curve:
        pts += bez(p0, p1, p2, 40)
    pen.poly(pts + [(pts[-1][0], bottom), (pts[0][0], bottom)], hexrgb(col))


def village(S, key, parts=False):
    """The scene for one time of day; `parts` gives (houses layer, window shapes) without sky or ridges."""
    t = SKIES[key]
    s = S / 438
    col = Image.new("RGB", (1, S))
    for y in range(S):
        col.putpixel((0, y), tuple(int(v) for v in ramp(t["sky"], min(1.0, y / (300 * s)))))
    rnd = random.Random(21)
    noise = Image.frombytes("L", (S, S), rnd.randbytes(S * S)).point(lambda v: 128 + (v - 128) * 5 // 256)
    im = ImageChops.add(col.resize((S, S)), Image.merge("RGB", [noise] * 3), 1, -128).convert("RGBA")

    if t["stars"]:
        p = Pen(S)
        for _ in range(t["stars"]):
            x, y = rnd.uniform(20, 418), rnd.uniform(14, 230)
            r = rnd.choice([0.5, 0.6, 0.8, 1.1])
            p.oval(x - r, y - r, x + r, y + r, (236, 240, 255), rnd.randint(90, 210))
        im.alpha_composite(p.done())
    # sun or crescent moon low on the right of the sky
    mx, my, r = (383, 210, 11) if key != "day" else (383, 210, 11.5)
    m = Image.new("L", (S * K, S * K), 0)
    d = ImageDraw.Draw(m)
    q = s * K
    d.ellipse([(mx - r) * q, (my - r) * q, (mx + r) * q, (my + r) * q], fill=255)
    if key == "night":
        d.ellipse([(mx - r * 0.45) * q, (my - r * 1.25) * q, (mx + r * 1.55) * q, (my + r * 0.75) * q], fill=0)
    m = m.resize((S, S), Image.LANCZOS)
    body = {"day": (255, 246, 214), "dusk": (255, 214, 160), "night": (250, 241, 214)}[key]
    im.alpha_composite(tint(m.filter(ImageFilter.GaussianBlur(9 * s)).point(lambda v: int(v * 0.8)), body))
    im.alpha_composite(tint(m, body))

    p = Pen(S)
    hill(p, [((-10, 252), (60, 200), (135, 244)), ((135, 244), (200, 275), (262, 232)), ((262, 232), (340, 198), (450, 246))], t["far"])
    # far trees along the back ridge
    for x in (16, 36, 100, 120, 250, 268, 296, 402, 420):
        y = 256 + 9 * math.sin(x * 0.11)
        h = 30 + (x * 7) % 15
        pine(p, x, y, h, h * 0.52, t, col="#%02x%02x%02x" % mixc(t["pine2"], t["far"], 0.45))
    hill(p, [((-10, 270), (70, 238), (160, 278)), ((160, 278), (230, 300), (300, 266)), ((300, 266), (370, 236), (450, 268))], t["mid"])
    im.alpha_composite(p.done())

    p, lights = Pen(S), Pen(S)
    pine(p, 34, 312, 84, 44, t)
    pine(p, 406, 310, 88, 46, t)
    church(p, lights, 219, 298, t)
    pine(p, 183, 299, 48, 27, t, t["pine2"])
    pine(p, 256, 299, 42, 24, t, t["pine2"])
    house(p, lights, 118, 310, 52, 31, 27, t["wall"][2], t, chimney=True)
    house(p, lights, 268, 311, 54, 32, 28, t["wall"][3], t, chimney=False)
    hill(p, [((-10, 310), (60, 298), (150, 312)), ((150, 312), (220, 322), (300, 310)), ((300, 310), (380, 297), (450, 312))], t["snow"])
    house(p, lights, 57, 325, 66, 39, 32, t["wall"][0], t)
    house(p, lights, 316, 325, 66, 38, 33, t["wall"][1], t)
    pine(p, 141, 327, 56, 31, t)
    pine(p, 298, 328, 51, 29, t)
    pine(p, 402, 340, 44, 27, t, t["pine2"])
    pine(p, 36, 339, 40, 25, t, t["pine2"])
    # soft drifts in front of the doors, and a path winding down to the glass
    p.poly(bez((196, 320), (228, 330), (206, 356)) + bez((206, 356), (240, 362), (250, 356)) + bez((250, 356), (248, 330), (222, 320)),
           mixc(t["snow"], t["shade"], 0.6))
    for x, y, w, h in ((48, 320, 84, 13), (308, 320, 86, 13), (112, 327, 60, 10), (270, 327, 58, 10), (170, 330, 30, 8)):
        p.oval(x, y, x + w, y + h, hexrgb(t["snow"]))
    # a street lamp with its pool of light
    p.line([(186, 334), (186, 296)], mixc(t["roof"], "#000000", 0.45), 3)
    p.rect(181, 285, 191, 298, mixc(t["roof"], "#000000", 0.45), 2)
    p.rect(183, 288, 189, 296, hexrgb(t["win"]), 1)
    p.oval(180, 281, 192, 287, hexrgb(t["snow"]))
    lights.oval(181, 286, 191, 298, hexrgb(t["win"]))
    village_im = p.done()
    im.alpha_composite(village_im)
    halo = lights.done()
    if parts:
        return village_im, halo
    for radius, gain in ((9, 1.1), (3, 0.7)):
        a = halo.getchannel("A").filter(ImageFilter.GaussianBlur(radius * s)).point(lambda v: min(255, int(v * gain * t["halo"])))
        im.alpha_composite(tint(a, (255, 170, 72)))
    return glass(S, im, key)


def annulus(S, r0, r1):
    """Soft mask: 0 inside r0, 255 from r1 outwards (in 438 units)."""
    s = S / 438
    n = 16
    m = Image.new("L", (S, S), 255)
    for i in range(n, -1, -1):
        r = (r0 + (r1 - r0) * i / n) * s
        v = int(255 * (i / n) ** 1.6)
        ImageDraw.Draw(m).ellipse([S / 2 - r, S / 2 - r, S / 2 + r, S / 2 + r], fill=v)
    return m.filter(ImageFilter.GaussianBlur(1.2 * s))


def glass(S, scene, key):
    """Refraction near the rim: the scene bends inwards and brightens in a thin band, then darkens at the edge."""
    s = S / 438
    n = round(S * 1.09)
    n += n % 2
    big = scene.resize((n, n), Image.BICUBIC).crop(((n - S) // 2, (n - S) // 2, (n - S) // 2 + S, (n - S) // 2 + S))
    big = big.filter(ImageFilter.GaussianBlur(1.3 * s))
    out = scene.copy()
    out.paste(big, (0, 0), annulus(S, 194, 210))
    out.alpha_composite(tint(annulus(S, 180, 219).point(lambda v: v * 125 // 255), (4, 10, 26)))
    return out.convert("RGB")


def reflections(S):
    """The glass itself: rim line, the bright crescent upper left and a faint bounce lower right."""
    s = S / 438
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    def arc_layer(r, width, a0, a1, colour, alpha, blur, taper=True):
        im = Image.new("L", (S * K, S * K), 0)
        d = ImageDraw.Draw(im)
        c, q = S * K / 2, s * K
        steps = int((a1 - a0) / 0.3)
        for i in range(steps + 1):
            u = i / max(1, steps)
            a = math.radians(a0 + (a1 - a0) * u)
            w = width * (math.sin(math.pi * u) ** 0.7 if taper else 1) * q / 2
            x, y = c + r * q * math.cos(a), c + r * q * math.sin(a)
            if w > 0.4:
                d.ellipse([x - w, y - w, x + w, y + w], fill=alpha)
        im = im.resize((S, S), Image.LANCZOS)
        if blur:
            im = im.filter(ImageFilter.GaussianBlur(blur * s))
        out.alpha_composite(tint(im, colour))

    arc_layer(203, 13, 172, 262, (255, 255, 255), 105, 2.2)
    arc_layer(205, 4, 190, 250, (255, 255, 255), 225, 0.5)
    arc_layer(204, 4, 256, 263, (255, 255, 255), 210, 0.5)
    arc_layer(208, 7, 338, 400, (190, 224, 255), 105, 1.6)
    arc_layer(212, 2.4, 285, 345, (255, 255, 255), 120, 0.4)
    arc_layer(215.5, 3.2, 0, 360, (190, 222, 255), 120, 0.3, taper=False)
    arc_layer(218.4, 2.4, 0, 360, (8, 14, 30), 255, 0, taper=False)
    return out


BASE_TOP = 341          # brass edge at the centre line


def base_top(x):
    return BASE_TOP - 17 * ((x - 219) / 219) ** 2


def plinth(S):
    """The brass foot of the globe: a turned collar, then a brushed face for the engraving."""
    s = S / 438
    stops = [(0, "#4a3113"), (0.14, "#9a7230"), (0.32, "#e3c377"), (0.5, "#c59b4f"), (0.68, "#d9b76a"), (0.86, "#8e6728"), (1, "#3c270f")]
    row = Image.new("RGB", (S, 1))
    for x in range(S):
        row.putpixel((x, 0), tuple(int(v) for v in ramp(stops, x / (S - 1))))
    metal = row.resize((S, S))
    rnd = random.Random(4)
    brush = Image.frombytes("L", (S // 24, S), rnd.randbytes(S // 24 * S)).resize((S, S), Image.BILINEAR)
    brush = brush.point(lambda v: 128 + (v - 128) // 9)
    metal = ImageChops.add(metal, Image.merge("RGB", [brush] * 3), 1, -128)

    def band(off0, off1):
        m = Image.new("L", (S * K, S * K), 0)
        d = ImageDraw.Draw(m)
        top = [(x * s * K, (base_top(x) + off0) * s * K) for x in range(-4, 446, 4)]
        bot = [(x * s * K, (base_top(x) + off1) * s * K) for x in range(444, -6, -4)]
        d.polygon(top + bot, fill=255)
        return m.resize((S, S), Image.LANCZOS)

    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    shadow = band(-6, 8).filter(ImageFilter.GaussianBlur(4 * s)).point(lambda v: v * 150 // 255)
    out.alpha_composite(tint(shadow, (0, 0, 8)))
    out.paste(metal, (0, 0), band(0, 130))
    for off0, off1, colour, a in ((0, 2, (255, 240, 196), 255), (2, 7, (255, 232, 172), 70), (8, 10, (58, 36, 10), 220),
                                  (10, 11.4, (255, 236, 186), 190), (46, 48, (58, 36, 10), 200), (48, 49.4, (255, 232, 180), 160),
                                  (49.4, 130, (30, 18, 4), 140)):
        out.alpha_composite(tint(band(off0, off1).point(lambda v: v * a // 255), colour))
    # two screws flanking the engraving
    big, d = canvas(S, K)
    q = s * K
    for x in (72, 366):
        y = base_top(x) + 26
        d.ellipse([(x - 4.5) * q, (y - 4.5) * q, (x + 4.5) * q, (y + 4.5) * q], fill=(92, 64, 24, 255))
        d.ellipse([(x - 3.6) * q, (y - 3.8) * q, (x + 3.4) * q, (y + 3.2) * q], fill=(232, 204, 134, 255))
        d.line([(x - 2.6) * q, (y + 1.6) * q, (x + 2.6) * q, (y - 2) * q], fill=(92, 64, 24, 255), width=round(1.3 * q))
    out.alpha_composite(down(big, S))
    return out


def digit_images(S):
    """Numerals with a red enamel face, pale bevel and lumpy snow lying on every upward edge."""
    s = S / 438
    f = font("Fraunces", 108 * s * K, wght=900, opsz=72, soft=100)
    l, t, r, b = f.getbbox("0123456789")
    cap_h = b - t
    pad_top, pad_bot = round(12 * s * K), round(9 * s * K)
    Hh = math.ceil((cap_h + pad_top + pad_bot) / K)
    lit, widths = {}, {}
    for ch in "0123456789:":
        adv = f.getlength(ch)
        w = math.ceil((adv + 3.5 * s * K) / K) if ch != ":" else math.ceil((adv - 2 * s * K) / K)
        widths[ch] = w
        W, HH = w * K, Hh * K
        m = Image.new("L", (W, HH), 0)
        d = ImageDraw.Draw(m)
        x = (W - adv) / 2
        if ch == ":":
            for cy in (0.30, 0.74):
                rr = 9.5 * s * K
                yy = pad_top + cap_h * cy
                d.ellipse([W / 2 - rr, yy - rr, W / 2 + rr, yy + rr], fill=255)
        else:
            d.text((x, pad_top - t), ch, font=f, fill=255)
        # up = pixels with nothing just above them: that is where snow settles
        depth = round(8 * s * K)
        above = ImageChops.offset(m, 0, depth)
        ImageDraw.Draw(above).rectangle([0, 0, W, depth - 1], fill=0)
        ledge = ImageChops.subtract(m, above)
        snow = ledge.copy()
        rnd = random.Random(ord(ch) * 7)
        sd = ImageDraw.Draw(snow)
        px = ledge.load()
        step = max(2, round(4.2 * s * K))
        for xx in range(step // 2, W, step):
            run = [yy for yy in range(0, HH, 3) if px[xx, yy] > 128]
            if not run:
                continue
            prev = None
            for yy in run:                      # one soft mound at the head of each ledge
                if prev is None or yy - prev > 6:
                    rr = rnd.uniform(3.0, 4.4) * s * K
                    sd.ellipse([xx - rr, yy - rr * 0.65, xx + rr, yy + rr * 0.85], fill=255)
                prev = yy
        snow = snow.filter(ImageFilter.GaussianBlur(1.3 * s * K)).point(lambda v: 255 if v > 112 else 0)

        face = vgrad(W, HH, pad_top, pad_top + cap_h, "#d0323c", "#86101f").convert("RGBA")
        g = Image.new("RGBA", (W, HH), (0, 0, 0, 0))
        rim = m.filter(ImageFilter.MaxFilter(2 * round(2.3 * s * K) + 1))
        sh = ImageChops.offset(rim, round(3 * s * K), round(4 * s * K)).filter(ImageFilter.GaussianBlur(1.5 * s * K))
        edge = Image.new("L", (W, 1), 255)          # fade the shadow out before the glyph box cuts it
        fade = round(4 * s * K)
        for i in range(fade):
            edge.putpixel((i, 0), 255 * i // fade)
            edge.putpixel((W - 1 - i, 0), 255 * i // fade)
        sh = ImageChops.multiply(sh, edge.resize((W, HH), Image.NEAREST))
        g.alpha_composite(tint(sh.point(lambda v: v * 120 // 255), (6, 8, 30)))
        g.alpha_composite(tint(rim, (255, 236, 205)))
        face.putalpha(m)
        g.alpha_composite(face)
        # inner bevel: light on the upper left edges, shade on the lower right
        off = round(2.6 * s * K)
        soft = lambda im: im.filter(ImageFilter.GaussianBlur(0.9 * s * K))
        hi = ImageChops.multiply(m, soft(ImageChops.invert(ImageChops.offset(m, off, off))))
        lo = ImageChops.multiply(m, soft(ImageChops.invert(ImageChops.offset(m, -off, -off))))
        g.alpha_composite(tint(hi.point(lambda v: v * 150 // 255), (255, 170, 160)))
        g.alpha_composite(tint(lo.point(lambda v: v * 170 // 255), (60, 0, 12)))
        # snow: blue underside, white top, a small shadow on the enamel below
        cast = ImageChops.multiply(ImageChops.offset(snow, 0, round(3 * s * K)).filter(ImageFilter.GaussianBlur(1.5 * s * K)), m)
        g.alpha_composite(tint(cast.point(lambda v: v * 130 // 255), (40, 0, 18)))
        g.alpha_composite(tint(snow, (184, 207, 236)))
        top = ImageChops.multiply(snow, ImageChops.offset(snow, 0, round(2.6 * s * K))).filter(ImageFilter.GaussianBlur(0.8 * s * K))
        g.alpha_composite(tint(ImageChops.multiply(top, snow), (253, 254, 255)))
        lit[ch] = g.resize((w, Hh), Image.LANCZOS)

    top = pad_top / K
    return lit, widths, Hh, top, top + cap_h / K


def bmfont(name, glyphs):
    imgs, rows = {}, []
    for ch, im in glyphs.items():
        key = f"{name}_{ord(ch):x}"
        imgs[key] = im
        rows.append(f'<Character name="{xml_escape(ch)}" resource="{key}" width="{im.width}" height="{im.height}"/>')
    return imgs, f'<BitmapFont name="{name}">' + "".join(rows) + "</BitmapFont>"


def engraved_font(S, name, fill, light):
    """Uppercase engraving for the date and battery ('$' is a small cell icon)."""
    s = S / 438
    f = font("Fraunces", 20 * s * K, wght=700, opsz=24)
    Hh = round(28 * s)
    _, t, _, b = f.getbbox("H0")
    y = (Hh * K - (b - t)) / 2 - t
    imgs, rows, done = {}, [], set()
    for c in "0123456789 %$·ABCDEFGHIJLMNOPRSTUVWYabcdefghijlmnoprstuvwy":
        u = c.upper()
        key = f"{name}_{ord(u):x}"
        if key not in done:
            done.add(key)
            adv = {"$": 24 * s * K, " ": 5.5 * s * K, "·": 9 * s * K}.get(u, f.getlength(u) + 0.6 * s * K)
            W = max(1, math.ceil(adv / K))
            m = Image.new("L", (W * K, Hh * K), 0)
            d = ImageDraw.Draw(m)
            if u == "$":
                q = s * K
                cy = Hh * K / 2
                d.rounded_rectangle([2 * q, cy - 6.5 * q, 19 * q, cy + 6.5 * q], radius=2.5 * q, outline=255, width=round(1.8 * q))
                d.rectangle([19 * q, cy - 2.8 * q, 21.5 * q, cy + 2.8 * q], fill=255)
                d.rectangle([5 * q, cy - 3.6 * q, 14 * q, cy + 3.6 * q], fill=255)
            else:
                d.text(((W * K - f.getlength(u)) / 2, y), u, font=f, fill=255)
            g = Image.new("RGBA", m.size, (0, 0, 0, 0))
            if light:
                g.alpha_composite(tint(ImageChops.offset(m, 0, round(1.3 * s * K)).point(lambda v: v * light[1] // 255), light[0]))
            g.alpha_composite(tint(m, hexrgb(fill)))
            imgs[key] = g.resize((W, Hh), Image.LANCZOS)
        rows.append(f'<Character name="{xml_escape(c)}" resource="{key}" width="{imgs[key].width}" height="{Hh}"/>')
    return imgs, f'<BitmapFont name="{name}">' + "".join(rows) + "</BitmapFont>", Hh


def flakes(S, width, count, r0, r1, alpha, blur, seed):
    """A vertically seamless tile of flakes, stacked twice so the layer can loop."""
    s = S / 438
    big = Image.new("L", (width * K, S * K), 0)
    d = ImageDraw.Draw(big)
    rnd = random.Random(seed)
    cols = max(3, round(math.sqrt(count * width / S)))
    rows = math.ceil(count / cols)
    for j in range(rows):                       # jittered grid: even cover without clumps
        for i in range(cols):
            x = (i + rnd.random()) * width / cols
            y = (j + rnd.random()) * S / rows
            r = rnd.uniform(r0, r1) * s
            for dy in (-S, 0, S):
                d.ellipse([(x - r) * K, (y + dy - r) * K, (x + r) * K, (y + dy + r) * K], fill=int(alpha * rnd.uniform(0.7, 1) if dy == -S else alpha))
    one = big.resize((width, S), Image.BOX)
    tile = Image.new("L", (width, S * 2), 0)
    tile.paste(one, (0, 0))
    tile.paste(one, (0, S))
    if blur:
        tile = tile.filter(ImageFilter.GaussianBlur(blur * s))
    return tint(tile, (250, 252, 255))


def pool(S, cx, cy, rx, ry, gain=1.0):
    """A smooth elliptical field (L, 438 units) that reaches zero at its edge."""
    n = S // 3
    m = Image.new("L", (n, n), 0)
    px = m.load()
    for y in range(n):
        for x in range(n):
            r = math.hypot(((x + 0.5) / n * 438 - cx) / rx, ((y + 0.5) / n * 438 - cy) / ry)
            if r < 1:
                px[x, y] = round(255 * min(1.0, (1 - r * r) * gain))
    return m.resize((S, S), Image.BICUBIC)


def aod_scene(S):
    """The village asleep inside the glass: moonlit roof snow, warm windows, a few flakes, the glint on the globe
    and a faint brass foot, all falling to true black."""
    s = S / 438
    houses, shapes = village(S, "night", parts=True)
    alpha = houses.getchannel("A")
    rgb = Image.composite(houses.convert("RGB"), Image.new("RGB", (S, S), (0, 0, 0)), alpha)
    # moonlight finds the snow first: a steep curve keeps walls and pines deep and the snow readable
    snowlit = rgb.point([round(255 * (v / 255) ** 2.6 * 0.25) for v in range(256)] * 3)
    body = ImageChops.lighter(snowlit, rgb.point([round(v * 0.12) for v in range(256)] * 3))
    # roofs and pines keep the light; the open ground and the sides fade out
    roofs = pool(S, 219, 258, 205, 86, 2.0)
    out = ImageChops.multiply(body, Image.merge("RGB", [roofs] * 3))
    # warm windows, each a whole lit pane with a small glow round it
    core = shapes.getchannel("A")
    warm = Image.composite(rgb.point([round(v * 0.74) for v in range(256)] * 3), out, core)
    bloom = core.filter(ImageFilter.GaussianBlur(5 * s)).point(lambda v: v * 22 // 100)
    out = ImageChops.add(warm, Image.composite(Image.new("RGB", (S, S), (150, 86, 30)), Image.new("RGB", (S, S)), bloom))

    # the brass foot, just catching the light at its collar
    brass = plinth(S)
    face = Image.composite(brass.convert("RGB"), Image.new("RGB", (S, S)), brass.getchannel("A"))
    face = face.point([round(v * 0.085) for v in range(256)] * 3)
    face = ImageChops.multiply(face, Image.merge("RGB", [pool(S, 219, 338, 185, 34, 1.5)] * 3))
    out = ImageChops.lighter(out, face)

    # soft snow in the air, clear of the numerals
    n = Image.new("L", (S * K, S * K), 0)
    d = ImageDraw.Draw(n)
    q = s * K
    for x, y, r, a in ((96, 62, 2.0, 120), (160, 46, 1.4, 90), (236, 66, 2.4, 140), (300, 44, 1.5, 100), (352, 70, 2.1, 110),
                       (196, 30, 1.6, 90), (268, 24, 1.2, 80), (64, 182, 2.2, 100), (112, 210, 1.5, 90), (170, 196, 2.0, 120),
                       (276, 206, 1.7, 100), (338, 188, 2.3, 120), (374, 176, 2.0, 100), (140, 250, 1.3, 80), (318, 244, 1.5, 90),
                       (246, 186, 1.2, 80)):
        d.ellipse([(x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q], fill=a)
    n = n.resize((S, S), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.5 * s))
    out = ImageChops.lighter(out, Image.composite(Image.new("RGB", (S, S), (190, 208, 240)), Image.new("RGB", (S, S)), n))

    # the glass: only the soft crescent upper left, tapering to nothing at both ends
    g = Image.new("L", (S, S), 0)
    for r, width, a0, a1, a, blur in ((204, 11, 178, 258, 32, 2.6), (205, 4.0, 200, 242, 80, 0.9)):
        m = Image.new("L", (S * K, S * K), 0)
        d = ImageDraw.Draw(m)
        for i in range(301):
            u = i / 300
            t = math.radians(a0 + (a1 - a0) * u)
            w = width * math.sin(math.pi * u) ** 0.9 * q / 2
            x, y = S * K / 2 + r * q * math.cos(t), S * K / 2 + r * q * math.sin(t)
            if w > 0.4:
                d.ellipse([x - w, y - w, x + w, y + w], fill=round(a * math.sin(math.pi * u) ** 0.6))
        g = ImageChops.lighter(g, m.resize((S, S), Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur * s)))
    out = ImageChops.lighter(out, Image.composite(Image.new("RGB", (S, S), (176, 206, 250)), Image.new("RGB", (S, S)), g))
    # end the smooth light in true black without an edge
    rnd = random.Random(9)
    noise = Image.frombytes("L", (S, S), rnd.randbytes(S * S)).point(lambda v: v * 3 // 256)
    out = ImageChops.add(out, Image.merge("RGB", [noise] * 3))
    return out.point([max(0, v - 7) for v in range(256)] * 3)


def moonlit(glyph, top, bottom):
    """The lit numeral turned down as a whole: same rim and snow, the cranberry enamel lit from above."""
    rgb = glyph.convert("RGB")
    w, h = rgb.size
    fall = Image.new("L", (1, h))
    for y in range(h):
        t = max(0.0, min(1.0, (y - top) / (bottom - top)))
        fall.putpixel((0, y), round(255 * (0.61 - 0.42 * t)))
    enamel = ImageChops.multiply(rgb, Image.merge("RGB", [fall.resize((w, h))] * 3))
    frost = rgb.point([round(v * 0.66) for v in range(256)] * 3)
    r, g, _ = rgb.split()
    red = ImageChops.subtract(r, g).point(lambda v: min(255, v * 2))
    out = Image.composite(enamel, frost, red).convert("RGBA")
    out.putalpha(glyph.getchannel("A"))
    return out


def build(S):
    s = S / 438
    imgs = {f"bg_{k}": village(S, k) for k in SKIES}
    imgs["glass"] = reflections(S)
    imgs["plinth"] = plinth(S)
    imgs["aod"] = aod_scene(S)

    lit, widths, dh, dtop, dbot = digit_images(S)
    fonts = []
    for nm, glyphs in (("sgt", lit), ("sga", {c: moonlit(g, dtop, dbot) for c, g in lit.items()})):
        g, xml = bmfont(nm, glyphs)
        imgs.update(g)
        fonts.append(xml)
    for nm, fill, light in (("sge", "#3a2408", ((255, 238, 190), 200)), ("sgd", "#a89a80", None)):
        g, xml, eh = engraved_font(S, nm, fill, light)
        imgs.update(g)
        fonts.append(xml)

    # snow: three layers, each looping a whole number of times a minute
    margin = round(30 * s)
    W = S + 2 * margin
    layers = (("sn_far", 90, 0.9, 1.5, 165, 0.4, 2, 0.15, 5), ("sn_mid", 36, 1.6, 2.4, 225, 0.45, 3, 0.3, 9),
              ("sn_near", 10, 3.0, 4.0, 215, 1.0, 4, 0.55, 2))
    snow = {}
    for name, n, r0, r1, a, blur, loops, lean, seed in layers:
        imgs[name] = flakes(S, W, n, r0, r1, a, blur, seed)
        t = f"fract([SECOND_MILLISECOND] * {loops} / 60)"
        sway = f"{-margin} + {round(5 * s)} * sin([SECOND_MILLISECOND] * {(loops + 1) * 2 * math.pi / 60:.6f})"
        snow[name] = (f'<Group name="{name}" x="{-margin}" y="{-S}" width="{W}" height="{2 * S}">'
                      f'<Transform target="x" value="{xml_escape(sway)}"/>'
                      f'<Transform target="y" value="{xml_escape(f"{-S} + {S} * {t}")}"/>'
                      f'<Group name="{name}_lean" x="0" y="0" width="{W}" height="{2 * S}">'
                      f'<Gyro x="{xml_escape(f"{lean} * {TILT}")}" y="0"/>{part_image(name, 0, 0, W, 2 * S)}</Group></Group>')

    fades = {
        "day": f"({H} >= 7 && {H} < 17) ? 255 : ({H} >= 6 && {H} < 7) ? clamp(({H} - 6) * 255, 0, 255) : 0",
        "dusk": f"({H} >= 16 && {H} < 19) ? 255 : ({H} >= 19 && {H} < 20) ? clamp((20 - {H}) * 255, 0, 255) : 0",
        "night": f"({H} < 7 || {H} >= 19) ? 255 : 0",
    }
    # night sits underneath, dusk over it and day on top, so each change is a clean cross-fade
    fades["dusk"] = f"({H} >= 16 && {H} < 19) ? 255 : ({H} >= 19 && {H} < 20) ? clamp((20 - {H}) * 255, 0, 255) : ({H} >= 6 && {H} < 7) ? 255 : 0"
    fades["day"] = f"({H} >= 7 && {H} < 16) ? 255 : ({H} >= 16 && {H} < 17) ? clamp((17 - {H}) * 255, 0, 255) : ({H} >= 6 && {H} < 7) ? clamp(({H} - 6) * 255, 0, 255) : 0"
    fades["night"] = None

    def bg(k):
        inner = f'<Transform target="alpha" value="{xml_escape(fades[k])}"/>' if fades[k] else ""
        return full_image(f"bg_{k}", S, inner)

    time_cy = 143 * s
    ty = round(time_cy - (dtop + dbot) / 2)

    def clock(fam):
        return time_text("h:mm", 0, ty, S, dh, fam, dh)

    ey = round((BASE_TOP + 25) * s - eh / 2)

    def engraving(fam, extra="  ·  $ %s%%", more=("[BATTERY_PERCENT]",)):
        return text(round(90 * s), ey, S - 2 * round(90 * s), eh, "%s %s %s" + extra,
                    ["[DAY_OF_WEEK_S]", "[DAY]", "[MONTH_S]", *more], size=eh, family=fam, bitmap=True)

    scene = "\n    ".join([
        group("active", S, [
            bg("night"), bg("dusk"), bg("day"),
            snow["sn_far"], snow["sn_mid"],
            clock("sgt"),
            snow["sn_near"],
            full_image("glass", S), full_image("plinth", S),
            engraving("sge"),
        ], "active"),
        group("ambient", S, [full_image("aod", S), clock("sga"), engraving("sgd", "", ())], "ambient"),
    ])

    # picker thumbnail
    pre = imgs["bg_dusk"].convert("RGBA")
    pre.alpha_composite(imgs["sn_mid"].crop((margin, 0, margin + S, S)))
    seq = "10:08"
    x = (S - sum(widths[c] for c in seq)) // 2
    for c in seq:
        pre.alpha_composite(lit[c], (x, ty))
        x += widths[c]
    pre.alpha_composite(imgs["glass"])
    pre.alpha_composite(imgs["plinth"])
    return dict(images=imgs, scene=scene, preview=circle_clip(pre), bitmap_fonts="\n    ".join(fonts))
