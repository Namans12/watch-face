"""Rampart: a rugged shock-proof digital. A thick moulded resin case with bumper pads, grip cuts and
four hex screws surrounds a recessed octagonal LCD: chamfered seven-segment time with ghost segments and
a faint cast shadow, dot-matrix day and date, a 60-segment seconds counter, and battery, step and
heart-rate cells. Running seconds sit in their own small window above the LCD, so HH:MM is centred by its
lit ink for every hour. Always-on is the same watch with the lights turned down: the case catches a soft light
from the upper left and the same digits glow on a dark LCD. Colourways: Black, Stealth (negative LCD),
Safety Orange and Sand.

Every live element is a tinted bitmap switched by an expression (no fonts), so the segments sit exactly
where their ghosts are on the watch."""
import math

from faces.lib import *

NAME = "Rampart"
CLOCK = "DIGITAL"

# resin, LCD panel, LCD ink, dial plate, accent, moulded paint, always-on digits, always-on case light
THEMES = [
    ("Black", ["#36383c", "#bac5a7", "#10160f", "#17181b", "#e0582c", "#d8d8d2", "#b9d9b0", "#8d98a6"]),
    ("Stealth", ["#2b2d30", "#1d2224", "#d3e8dd", "#111213", "#5e696d", "#868f93", "#cfeee2", "#7c8b92"]),
    ("Safety Orange", ["#f26a18", "#bfc8ac", "#12170f", "#1a1a1c", "#f57b22", "#231005", "#ffc27a", "#e0691a"]),
    ("Sand", ["#bfa985", "#bdc2a8", "#17170f", "#2b271f", "#cdb387", "#2e2517", "#e8d6a8", "#b39a6c"]),
]
BEZEL, PANEL, INK, PLATE, ACCENT, PAINT, NIGHT, NCASE = range(8)

LCD = (67, 87, 371, 351)  # in 438 px units
CHAMFER = 40
SLANT = 0.065
WINDOW = (189, 41, 249, 73)  # seconds window above the LCD

GLYPHS = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110",
    "J": "00111 00010 00010 00010 00010 10010 01100", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
    "R": "11110 10001 10001 11110 10100 10010 10001", "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100", "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100", "W": "10001 10001 10001 10101 10101 11011 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100", "%": "11001 11010 00010 00100 01000 01011 10011",
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}
DAYS = ("SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT")
MONTHS = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")


# ---------------------------------------------------------------- shapes

def _oct(box, ch, e=0):
    x0, y0, x1, y1 = box[0] - e, box[1] - e, box[2] + e, box[3] + e
    c = ch + e * 0.586
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]


def _poly_mask(S, pts, k=4):
    m = Image.new("L", (S * k, S * k), 0)
    ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in pts], fill=255)
    return m.resize((S, S), Image.LANCZOS)


def _scale_a(mask, f):
    return mask.point(lambda v: min(255, int(v * f)))


def _sprite(s, polys, shadow=(1.7, 2.0, 62), ink=(255, 255, 255), alpha=255):
    """White polygons (438 units, any origin) plus their cast shadow on the reflector.
    Returns (image, dx, dy): paste at origin + (dx, dy) in device pixels."""
    k = 4
    pts = [[(x * s, y * s) for x, y in p] for p in polys]
    xs = [x for p in pts for x, _ in p]
    ys = [y for p in pts for _, y in p]
    x0, y0 = math.floor(min(xs)) - 2, math.floor(min(ys)) - 2
    w, h = math.ceil(max(xs)) + 5 - x0, math.ceil(max(ys)) + 5 - y0

    def mask(ox, oy):
        m = Image.new("L", (w * k, h * k), 0)
        d = ImageDraw.Draw(m)
        for p in pts:
            d.polygon([((x - x0 + ox) * k, (y - y0 + oy) * k) for x, y in p], fill=255)
        return m.resize((w, h), Image.LANCZOS)
    face = mask(0, 0)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        sh = mask(shadow[0] * s, shadow[1] * s).filter(ImageFilter.GaussianBlur(0.6 * s))
        out.alpha_composite(tint(_scale_a(sh, shadow[2] / 255), (0, 0, 0)))
    out.alpha_composite(tint(_scale_a(face, alpha / 255), ink))
    return out, x0, y0


def seg_polys(w, h, t, gap=0.9, slant=SLANT):
    """The seven chamfered segments of a w x h digit, slanted about its middle."""
    def sk(p):
        return [(x + (h / 2 - y) * slant, y) for x, y in p]
    ht = t / 2

    def hbar(y, x0, x1):
        return sk([(x0, y), (x0 + ht, y - ht), (x1 - ht, y - ht), (x1, y), (x1 - ht, y + ht), (x0 + ht, y + ht)])

    def vbar(x, y0, y1):
        return sk([(x, y0), (x + ht, y0 + ht), (x + ht, y1 - ht), (x, y1), (x - ht, y1 - ht), (x - ht, y0 + ht)])
    L, R, T, M, B = ht, w - ht, ht, h / 2, h - ht
    g = gap
    return {"a": hbar(T, L + g, R - g), "g": hbar(M, L + g, R - g), "d": hbar(B, L + g, R - g),
            "f": vbar(L, T + g, M - g), "b": vbar(R, T + g, M - g),
            "e": vbar(L, M + g, B - g), "c": vbar(R, M + g, B - g)}


def seg_rule(seg, d):
    """WFF condition: is segment `seg` lit for the digit expression d."""
    def none_of(*v):
        return " && ".join(f"{d} != {n}" for n in v)

    def any_of(*v):
        return " || ".join(f"{d} == {n}" for n in v)
    return {"a": none_of(1, 4), "b": none_of(5, 6), "c": none_of(2), "d": none_of(1, 4, 7),
            "e": any_of(0, 2, 6, 8), "f": none_of(1, 2, 3, 7), "g": none_of(0, 1, 7)}[seg]


def dot_polys(text, pitch, dot):
    """Dot-matrix squares for `text`, origin at the top left (438 units)."""
    out = []
    for i, ch in enumerate(text):
        for r, row in enumerate(GLYPHS[ch].split()):
            for c, v in enumerate(row):
                if v == "1":
                    x, y = i * 6 * pitch + c * pitch, r * pitch
                    out.append([(x, y), (x + dot, y), (x + dot, y + dot), (x, y + dot)])
    return out


def dot_width(n, pitch, dot):
    return (n * 6 - 2) * pitch + dot


def _rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ---------------------------------------------------------------- case art

def _arc_text(layer, s, k, text, size, radius, angle, flip, spacing):
    """Upright-reading capitals set on an arc centred at `angle`; `flip` for the lower half."""
    f = font("SpaceGrotesk", size * s * k, wght=700)
    widths = [f.getlength(ch) + spacing * s * k for ch in text]
    total = sum(widths) - spacing * s * k
    c = layer.width / 2
    R = radius * s * k
    pos = -total / 2
    cap = f.getbbox("H", anchor="ls")[1]
    for ch, w in zip(text, widths):
        mid = pos + (w - spacing * s * k) / 2
        a = angle + math.degrees(mid / R) * (-1 if flip else 1)
        side = int(size * s * k * 2.4)
        g = Image.new("L", (side, side), 0)
        ImageDraw.Draw(g).text((side / 2, side / 2 - cap / 2), ch, font=f, fill=255, anchor="ms")
        g = g.rotate(-(a - 180 if flip else a), resample=Image.BICUBIC)
        x, y = polar(c, c, R, a)
        layer.paste(255, (round(x - side / 2), round(y - side / 2)), g)
        pos += w


def case_art(S):
    """Moulded resin: greyscale body (tinted live), its highlights, the painted words, and the hardware."""
    s = S / 438
    k = 2
    N = S * k
    c = N / 2
    u = s * k

    def blank():
        return Image.new("L", (N, N), 0)

    def disc(d, r, fill, cx=c, cy=c):
        d.ellipse([cx - r * u, cy - r * u, cx + r * u, cy + r * u], fill=fill)

    def sector(d, r, a0, a1, fill):
        d.pieslice([c - r * u, c - r * u, c + r * u, c + r * u], a0 - 90, a1 - 90, fill=fill)

    # silhouette: a ring with thicker bumper pads
    pads = [(0, 17), (180, 12), (72, 12), (108, 12), (252, 12), (288, 12)]
    sil = blank()
    d = ImageDraw.Draw(sil)
    disc(d, 211.5, 255)
    for a, half in pads:
        sector(d, 219, a - half, a + half, 255)
    inner = blank()
    disc(ImageDraw.Draw(inner), 186, 255)
    body = ImageChops.subtract(sil, inner)

    def blur(m, r):
        return m.filter(ImageFilter.GaussianBlur(r * u))

    # height field
    H = ImageChops.multiply(blur(body, 3.4), body).point(lambda v: v * 110 // 255)
    H = ImageChops.add(H, ImageChops.multiply(blur(body, 1.0), body).point(lambda v: v * 30 // 255))

    def raise_(mask, amount, r):
        return ImageChops.add(H, ImageChops.multiply(blur(mask, r), blur(body, 0.4)).point(lambda v: int(v * amount / 255)))

    def cut(mask, amount, r):
        return ImageChops.subtract(H, blur(mask, r).point(lambda v: int(v * amount / 255)))

    pad = blank()
    d = ImageDraw.Draw(pad)
    for a, half in pads:
        sector(d, 215.5 if a in (0, 180) else 216, a - half + 1.6, a + half - 1.6, 255)
    hole = blank()
    disc(ImageDraw.Draw(hole), 191.5, 255)
    pad = ImageChops.subtract(pad, hole)
    H = raise_(pad, 96, 1.2)
    seam = blank()  # moulding parting line just inside the outer wall
    d = ImageDraw.Draw(seam)
    d.ellipse([c - 192 * u, c - 192 * u, c + 192 * u, c + 192 * u], outline=255, width=max(1, round(1.4 * u)))
    seam = ImageChops.subtract(seam, pad)
    H = cut(seam, 34, 0.5)

    grooves = blank()
    d = ImageDraw.Draw(grooves)

    def groove(a, r0, r1, w):
        x0, y0 = polar(c, c, r0 * u, a)
        x1, y1 = polar(c, c, r1 * u, a)
        d.line([x0, y0, x1, y1], fill=255, width=round(w * u))
    for side in (90, 270):  # knurled grips at three and nine
        for i in range(-3, 4):
            groove(side + i * 2.5, 195, 215, 3.4)
    for a in (27, 33, 147, 153, 207, 213, 327, 333):
        groove(a, 202, 215, 3.6)
    H = cut(grooves, 96, 0.55)

    wells = blank()
    d = ImageDraw.Draw(wells)
    screws = []
    for a in (45, 135, 225, 315):
        x, y = polar(c, c, 200.5 * u, a)
        screws.append((x, y))
        disc(d, 10.4, 255, x, y)
    H = cut(wells, 100, 0.7)

    words = blank()
    for text, size, r, a, flip, sp in (("WATER RESIST", 11.5, 203.2, 0, False, 1.6), ("LIGHT", 11.5, 203.5, 72, False, 1.0), ("START", 11.5, 203.5, 108, True, 1.0),
                                       ("MODE", 11.5, 203.5, 252, True, 1.0), ("RESET", 11.5, 203.5, 288, False, 1.0)):
        _arc_text(words, s, k, text, size, r, a, flip, sp)
    H = ImageChops.add(H, blur(words, 0.45).point(lambda v: v * 34 // 255))

    # one light from the upper left
    off = max(1, round(1.3 * u))
    slope = ImageChops.subtract(H, ImageChops.offset(H, off, off), 1.0, 128)
    grain = Image.effect_noise((N, N), 34).filter(ImageFilter.GaussianBlur(0.8))
    # base lightness: gently falls off toward the lower right
    fall = Image.linear_gradient("L").resize((N * 2, N * 2)).rotate(45).crop((N // 2, N // 2, N // 2 + N, N // 2 + N))
    base = fall.point(lambda v: 224 - v * 50 // 255)
    lum = ImageChops.add(base, slope.point(lambda v: max(0, min(255, 128 + int((v - 128) * 2.55)))), 1.0, -128)
    lum = ImageChops.add(lum, grain.point(lambda v: max(0, min(255, 128 + int((v - 128) * 0.9)))), 1.0, -128)
    lum = ImageChops.multiply(lum, ImageChops.invert(blur(wells, 0.5).point(lambda v: v * 60 // 255)))
    # the bumpers stand proud: each throws a short shadow down and to the right
    cast = ImageChops.subtract(ImageChops.offset(pad, round(3 * u), round(3.6 * u)), pad)
    lum = ImageChops.multiply(lum, ImageChops.invert(blur(cast, 1.0).point(lambda v: v * 125 // 255)))
    resin = tint(sil, lum.convert("RGB"))
    hole = ImageChops.invert(inner)
    resin.putalpha(ImageChops.multiply(sil, hole))

    spec = slope.point(lambda v: max(0, min(150, int((v - 132) * 3.9))))
    spec = ImageChops.multiply(spec, resin.getchannel("A"))
    gloss = tint(spec, (255, 255, 255))

    paint = tint(words, (255, 255, 255))

    # hardware: hex screws and the bezel's shadow on the dial plate
    hw = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    ring = blank()
    disc(ImageDraw.Draw(ring), 186, 255)
    lit = ImageChops.subtract(ring, ImageChops.offset(ring, round(4 * u), round(5 * u))).filter(ImageFilter.GaussianBlur(3.2 * u))
    hw.alpha_composite(tint(ImageChops.multiply(lit, ring).point(lambda v: v * 210 // 255), (0, 0, 0)))
    lip = blank()
    ImageDraw.Draw(lip).ellipse([c - 186.6 * u, c - 186.6 * u, c + 186.6 * u, c + 186.6 * u], outline=255, width=max(1, round(1.2 * u)))
    hw.alpha_composite(tint(lip.point(lambda v: v * 170 // 255), (0, 0, 0)))
    d = ImageDraw.Draw(hw)
    for i, (x, y) in enumerate(screws):
        def E(r, col, ox=0.0, oy=0.0):
            d.ellipse([x + (ox - r) * u, y + (oy - r) * u, x + (ox + r) * u, y + (oy + r) * u], fill=col)
        E(9.0, (0, 0, 0, 190), 0.5, 0.9)
        for j in range(12):  # domed stainless head
            t = j / 11
            v = int(84 + 130 * t)
            E(8.4 - 5.2 * t, (v, v + 2, v + 5, 255), -1.6 * t, -1.8 * t)
        rot = (8, 31, 47, 19)[i]
        hexa = [polar(x, y, 4.6 * u, rot + 60 * j) for j in range(6)]
        d.polygon([(px + 0.6 * u, py + 0.7 * u) for px, py in hexa], fill=(235, 238, 242, 255))
        d.polygon(hexa, fill=(20, 21, 24, 255))
        d.polygon([polar(x + 0.5 * u, y + 0.6 * u, 2.7 * u, rot + 60 * j) for j in range(6)], fill=(46, 48, 53, 255))

    return [im.resize((S, S), Image.LANCZOS) for im in (resin, gloss, paint, hw)]


def plate_art(S):
    """The satin dial plate (tinted live), the accent line and printed legends."""
    s = S / 438
    c = S / 2
    lum = Image.new("L", (S, S), 225)
    grain = Image.effect_noise((S, S), 16)
    lum = ImageChops.add(lum, grain, 1.0, -128)
    m = Image.new("L", (S * 4, S * 4), 0)
    ImageDraw.Draw(m).ellipse([(c - 187 * s) * 4, (c - 187 * s) * 4, (c + 187 * s) * 4, (c + 187 * s) * 4], fill=255)
    plate = tint(m.resize((S, S), Image.LANCZOS), lum.convert("RGB"))

    box = [v * s for v in LCD]
    ch = CHAMFER * s
    accent = ImageChops.subtract(_poly_mask(S, _oct(box, ch, 13 * s)), _poly_mask(S, _oct(box, ch, 11 * s)))
    d = ImageDraw.Draw(accent)
    d.rectangle([c - 36 * s, 36 * s, c + 36 * s, 77 * s], fill=0)  # make way for the seconds window
    return plate, tint(accent, (255, 255, 255))


def lcd_art(S):
    """Frame (untinted), reflective panel (tinted), shadows/glass (untinted), printed grid and labels (ink)."""
    s = S / 438
    box = [v * s for v in LCD]
    ch = CHAMFER * s

    frame = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    outer = _poly_mask(S, _oct(box, ch, 9 * s))
    sh = ImageChops.offset(outer, round(3 * s), round(4 * s)).filter(ImageFilter.GaussianBlur(3 * s))
    frame.alpha_composite(tint(_scale_a(sh, 0.7), (0, 0, 0)))
    for e, col in ((9, (74, 77, 82)), (7.6, (30, 31, 34)), (3.2, (8, 9, 10))):
        frame.alpha_composite(tint(_poly_mask(S, _oct(box, ch, e * s)), col))
    # polished chamfer of the glass surround: bright toward the light, dim away from it
    for e, hi, lo in ((9, 150, 0), (3.2, 0, 120)):
        m = _poly_mask(S, _oct(box, ch, e * s))
        t = max(1, round(1.4 * s))
        if hi:
            frame.alpha_composite(tint(_scale_a(ImageChops.subtract(m, ImageChops.offset(m, t, t)), hi / 255), (255, 255, 255)))
            frame.alpha_composite(tint(_scale_a(ImageChops.subtract(m, ImageChops.offset(m, -t, -t)), 0.85), (0, 0, 0)))
        else:
            frame.alpha_composite(tint(_scale_a(ImageChops.subtract(m, ImageChops.offset(m, -t, -t)), lo / 255), (255, 255, 255)))

    wb = [v * s for v in WINDOW]
    for e, col in ((4, (74, 77, 82)), (3, (30, 31, 34)), (1.4, (8, 9, 10))):
        frame.alpha_composite(tint(_poly_mask(S, _oct(wb, 8 * s, e * s)), col))
    pm = ImageChops.lighter(_poly_mask(S, _oct(box, ch)), _poly_mask(S, _oct(wb, 8 * s)))
    g = field(S, lambda x, y: (250 - 50 * max(0.0, min(1.0, ((x - box[0]) * 0.45 + (y - box[1]) * 0.9) / (300 * s))),) * 3,
              dither=1.5).convert("L")
    g = ImageChops.add(g, Image.effect_noise((S, S), 9), 1.0, -128)
    panel = tint(pm, g.convert("RGB"))

    glass = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    wall = ImageChops.invert(ImageChops.offset(pm, round(4 * s), round(6 * s))).filter(ImageFilter.GaussianBlur(3 * s))
    glass.alpha_composite(tint(_scale_a(ImageChops.multiply(wall, pm), 0.6), (0, 0, 0)))
    band = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(band)
    d.polygon([(x * s, y * s) for x, y in ((40, 170), (170, 70), (232, 70), (40, 220))], fill=20)
    d.polygon([(x * s, y * s) for x, y in ((40, 236), (252, 70), (266, 70), (40, 248))], fill=13)
    glass.alpha_composite(tint(ImageChops.multiply(band.filter(ImageFilter.GaussianBlur(1.5 * s)), pm), (255, 255, 255)))

    # printed rules and labels on the panel (drawn white, tinted with the ink)
    k = 4
    lay = Image.new("L", (S * k, S * k), 0)
    d = ImageDraw.Draw(lay)
    q = s * k

    def rule(x0, y0, x1, y1, a=150):
        d.rectangle([x0 * q, y0 * q, x1 * q - 1, y1 * q - 1], fill=a)
    rule(76, 125, 362, 126.6)
    rule(70, 239, 368, 240.6)
    rule(70, 263, 368, 264.6)
    rule(163, 270, 164.6, 336, 110)
    rule(273.4, 270, 275, 336, 110)

    def word(text, cx, y, pitch=2, dot=1.75):
        x = cx - dot_width(len(text), pitch, dot) / 2
        for p in dot_polys(text, pitch, dot):
            d.polygon([((x + px) * q, (y + py) * q) for px, py in p], fill=235)
    word("BATT %", 119, 274)
    word("STEPS", 219, 274)
    word("BPM", 319, 274)
    printed = tint(lay.resize((S, S), Image.LANCZOS), (255, 255, 255))
    return frame, panel, glass, printed


def night_art(S, resin, gloss, frame, hardware):
    """Always-on case: (greyscale light to be tinted, untinted LCD surround and screws)."""
    s = S / 438
    # light from the upper left, falling away to true black well before the lower right
    key = field(S, lambda x, y: (round(255 * max(0.0, min(1.0, 1.2 - (0.55 * x + 1.45 * y) / (0.92 * S)))),) * 3, dither=0).convert("L")
    soft = lights_down(resin, level=0.3, black=0.62, sat=0).convert("L")
    glint = gloss.getchannel("A").point(lambda v: min(255, int(v * 1.35)))
    lum = ImageChops.multiply(ImageChops.lighter(soft, glint), resin.getchannel("A"))
    lum = ImageChops.multiply(lum, key)
    fill = ImageChops.multiply(gloss.getchannel("A"), resin.getchannel("A")).point(lambda v: v * 55 // 255)  # bounce light on the far rim
    lum = ImageChops.lighter(lum, fill).point(lambda v: 0 if v < 12 else v)
    case = tint(lum, (255, 255, 255))
    metal = lights_down(frame, level=0.22, black=0.12)  # the glass surround: barely there
    metal.alpha_composite(lights_down(hardware, level=0.55, black=0.25, sat=0.4))  # screws
    rgb = metal.convert("RGB").point(lambda v: 0 if v < 9 else v)
    out = rgb.convert("RGBA")
    out.putalpha(ImageChops.multiply(metal.getchannel("A"), rgb.convert("L").point(lambda v: 255 if v else 0)))
    return case, out


def _glow(s, polys):
    """A lit segment at night: solid white with a close soft halo (tinted live)."""
    im, dx, dy = _sprite(s, polys, shadow=None)
    pad = round(6 * s)
    big = Image.new("L", (im.width + 2 * pad, im.height + 2 * pad), 0)
    big.paste(im.getchannel("A"), (pad, pad))
    halo = big.filter(ImageFilter.GaussianBlur(1.9 * s)).point(lambda v: v * 55 // 255)
    return tint(ImageChops.lighter(big, halo), (255, 255, 255)), dx - pad, dy - pad


# ---------------------------------------------------------------- live layout

def build(S):
    s = S / 438

    def px(v):
        return round(v * s)

    imgs = {}
    items = []   # (mode, key, x, y, w, h, tint index or None, condition or None)
    ghost = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    def add(key, sprite, ox, oy, idx=INK, cond=None, mode="active"):
        im, dx, dy = sprite
        imgs.setdefault(key, im)
        items.append((mode, key, ox + dx, oy + dy, im.width, im.height, idx, cond))

    def make(w, h, t, gap, **kw):
        return {n: _sprite(s, [p], **kw) for n, p in seg_polys(w, h, t, gap).items()}

    big = make(51, 100, 11.5, 0.9)
    sec = make(21, 42, 5.2, 0.6, shadow=(1.1, 1.4, 55))
    mini = make(15, 28, 3.8, 0.45, shadow=(0.9, 1.1, 50))
    night = {n: _glow(s, [p]) for n, p in seg_polys(51, 100, 11.5, 0.9).items()}
    ghosts = {name: {n: _sprite(s, [p], shadow=None, alpha=a) for n, p in seg_polys(*dim).items()}
              for name, dim, a in (("big", (51, 100, 11.5, 0.9), 22), ("sec", (21, 42, 5.2, 0.6), 24), ("mini", (15, 28, 3.8, 0.45), 26))}

    def digit(kind, segs, x, y, d, visible=None, idx=INK, mode="active", extra=None, shown=None):
        ox, oy = px(x), px(y)
        for n, sp in segs.items():
            rule = seg_rule(n, d)
            cond = f"({visible}) && ({rule})" if visible else rule
            if extra and n == "g":
                cond = f"({cond}) || ({extra})"
            if mode in cells:  # a ghost that travels with its number
                gi, dx, dy = ghosts[kind][n]
                add(f"{kind}_ghost_{n}", (gi, dx, dy), ox, oy, idx, shown, mode)
            elif mode == "active" and kind != "big":
                gi, dx, dy = ghosts[kind][n]
                ghost.alpha_composite(gi, (ox + dx, oy + dy))
            add(f"{kind}_{n}", sp, ox, oy, idx, cond, mode)

    # Lower cells: each number is centred on its cell's axis by sliding it half a digit pitch for
    # every digit it is short of the longest value. (condition, digits short), first match wins.
    bat, steps, bpm = "[BATTERY_PERCENT]", "clamp([STEP_COUNT], 0, 99999)", "[HEART_RATE]"
    cells = {"bat": [(f"{bat} >= 100", 0), (f"{bat} >= 10", 1), (None, 2)],
             "steps": [(f"{steps} >= 10000", 0), (f"{steps} >= 1000", 1), (f"{steps} >= 100", 2), (f"{steps} >= 10", 3), (None, 4)],
             "hr": [(f"{bpm} >= 100", 0), (f"{bpm} >= 10 || {bpm} == 0", 1), (None, 2)]}
    half_pitch = px(9)
    hour = "([IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12])"
    tens_h, ones_h = f"floor({hour} / 10)", f"({hour} % 10)"
    tens_m, ones_m = "floor([MINUTE] / 10)", "([MINUTE] % 10)"
    bx = (101, 159, 228, 286)  # 101..337: centred on 219
    tens_lit = f"{hour} >= 10"
    # big ghosts travel with the figures (the tens cell only exists for two-digit hours)
    all7 = list(seg_polys(51, 100, 11.5, 0.9).values())
    add("ghost_tens", _sprite(s, all7, shadow=None, alpha=22), px(bx[0]), px(132), INK, tens_lit, "time")
    for i, x in enumerate(bx[1:]):
        add("ghost_digit", _sprite(s, all7, shadow=None, alpha=22), px(x), px(132), INK, None, "time")
    for x, d, vis in zip(bx, (tens_h, ones_h, tens_m, ones_m), (tens_lit, None, None, None)):
        digit("big", big, x, 132, d, vis, mode="time")
        digit("night", night, x, 132, d, vis, idx=NIGHT, mode="atime")
    colon_polys = [[(x + (18 - y) * SLANT, y) for x, y in _rect(0, cy, 10, cy + 11)] for cy in (-4, 30)]
    add("colon", _sprite(s, colon_polys), px(214), px(167), mode="time")
    add("colon_night", _glow(s, colon_polys), px(214), px(167), NIGHT, mode="atime")

    # seconds in their own window above the LCD
    for x, d in ((202, "floor([SECOND] / 10)"), (221, "([SECOND] % 10)")):
        digit("mini", mini, x, 43, d)

    def words(key, text, x, y, pitch, dot, idx=INK, cond=None, mode="active", **kw):
        add(key, _sprite(s, dot_polys(text, pitch, dot), **kw), px(x), px(y), idx, cond, mode)

    def ghost_cells(x, y, n, pitch, dot, a=20):
        full = [_rect(i * 6 * pitch + c * pitch, r * pitch, i * 6 * pitch + c * pitch + dot, r * pitch + dot)
                for i in range(n) for r in range(7) for c in range(5)]
        im, dx, dy = _sprite(s, full, shadow=None, alpha=a)
        ghost.alpha_composite(im, (px(x) + dx, px(y) + dy))

    # 12/24 h indicators
    dm = {"shadow": (1.0, 1.2, 50)}
    ghost_cells(75, 136, 3, 1.6, 1.45)
    ghost_cells(75, 156, 3, 1.6, 1.45)
    words("am", "AM", 75, 136, 1.6, 1.45, cond=("[HOUR_0_23] < 12", "12h"), **dm)
    words("pm", "PM", 75, 136, 1.6, 1.45, cond=("[HOUR_0_23] >= 12", "12h"), **dm)
    words("h24", "24H", 75, 156, 1.6, 1.45, cond="[IS_24_HOUR_MODE]", **dm)

    # day and date in dot matrix
    pitch, dot, dy_ = 3, 2.6, 96
    day_x, mon_x = 109, 225
    num_x = mon_x + 4 * 6 * pitch
    ghost_cells(day_x, dy_, 3, pitch, dot)
    ghost_cells(mon_x, dy_, 3, pitch, dot)
    ghost_cells(num_x, dy_, 2, pitch, dot)
    for i, name in enumerate(DAYS):
        for mode, idx in (("active", INK), ("adate", NIGHT)):
            words(f"day{i}", name, day_x, dy_, pitch, dot, idx, f"[DAY_OF_WEEK] == {i + 1}", mode)
    for i, name in enumerate(MONTHS):
        for mode, idx in (("active", INK), ("adate", NIGHT)):
            words(f"mon{i}", name, mon_x, dy_, pitch, dot, idx, f"[MONTH] == {i + 1}", mode)
    for pos, expr in ((0, "floor([DAY] / 10)"), (1, "([DAY] % 10)")):
        for n in range(10):
            if pos == 0 and n > 3:
                continue
            for mode, idx in (("active", INK), ("adate", NIGHT)):
                words(f"num{n}", str(n), num_x + pos * 6 * pitch, dy_, pitch, dot, idx, f"{expr} == {n}", mode)
    # sixty-segment seconds counter: every fifth segment stands taller
    tall = _sprite(s, [_rect(0, 0, 3, 13)], shadow=(1.0, 1.2, 50))
    short = _sprite(s, [_rect(0, 0, 3, 9)], shadow=(1.0, 1.2, 50))
    for i in range(60):
        five = i % 5 == 0
        x, y = 70 + i * 5, 245 if five else 249
        sp = tall if five else short
        add("sectall" if five else "secshort", sp, px(x), px(y), INK, f"[SECOND] >= {i}")
        gi, dx, dy = _sprite(s, [_rect(0, 0, 3, 13 if five else 9)], shadow=None, alpha=30)
        ghost.alpha_composite(gi, (px(x) + dx, px(y) + dy))

    # battery, steps, heart rate: label, value and bar share each cell's axis (119, 219, 319)
    def number(cell_name, axis, digits, value, zero_dash=False):
        right = axis + (digits * 18 - 3) / 2
        for p in range(digits):
            x = right - 15 - p * 18
            d = f"(floor({value} / {10 ** p}) % 10)"
            vis = None if p == 0 else f"{value} >= {10 ** p}"
            shown, extra = vis, None
            if zero_dash:  # no reading: two dashes
                vis = f"{value} > 0" if p == 0 else vis
                if p < 2:
                    extra = f"{value} == 0"
                    if p == 1:
                        shown = f"{value} >= 10 || {value} == 0"
            digit("mini", mini, x, 297, d, vis, extra=extra, mode=cell_name, shown=shown)

    number("bat", 119, 3, bat)
    number("steps", 219, 5, steps)
    number("hr", 319, 3, bpm, zero_dash=True)

    resin, gloss, paint, hardware = case_art(S)
    plate, accent = plate_art(S)
    frame, panel, glass, printed = lcd_art(S)
    printed.alpha_composite(ghost)
    imgs.update(resin=resin, gloss=gloss, paint=paint, hardware=hardware, plate=plate, accent=accent,
                frame=frame, panel=panel, glass=glass, print=printed)
    ncase, nmetal = night_art(S, resin, gloss, frame, hardware)
    rules = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    for y in (125, 239):
        ImageDraw.Draw(rules).rectangle([px(76), px(y), px(362), px(y) + max(0, px(1.6) - 1)], fill=(255, 255, 255, 70))
    imgs.update(ncase=ncase, nmetal=nmetal, nrules=rules)

    def layer(key, idx=None, mode="active"):  # trimmed to its content, so the watch blends fewer pixels
        x0, y0, x1, y1 = imgs[key].getbbox()
        imgs[key] = imgs[key].crop((x0, y0, x1, y1))
        return (mode, key, x0, y0, x1 - x0, y1 - y0, idx, None)

    under = [layer("plate", PLATE), layer("accent", ACCENT), layer("frame"),
             layer("panel", PANEL), layer("print", INK)]
    over_ = [layer("glass"), layer("resin", BEZEL), layer("gloss"), layer("paint", PAINT), layer("hardware")]
    def of(mode):
        return [i for i in items if i[0] == mode]
    night_under = [layer("ncase", NCASE, "anight"), layer("nmetal", None, "anight"), layer("nrules", NIGHT, "anight")]
    stack = under + of("active") + of("time") + [i for m in cells for i in of(m)] + over_

    def xml(item):
        _, key, x, y, w, h, idx, cond = item
        t = f' tintColor="{cfg(idx)}"' if idx is not None else ""
        inner = ""
        if cond:
            if isinstance(cond, tuple):  # only in 12 h mode
                expr = f"[IS_24_HOUR_MODE] ? 0 : (({cond[0]}) ? 255 : 0)"
            else:
                expr = f"({cond}) ? 255 : 0"
            inner = f'<Transform target="alpha" value="{xml_escape(expr)}"/>'
        return (f'<PartImage x="{x}" y="{y}" width="{w}" height="{h}" pivotX="0.5" pivotY="0.5"{t}>'
                f'{inner}<Image resource="{key}"/></PartImage>')

    configs, strings = theme_config(THEMES, label="Colour")
    def sliding(name, shift, body):
        return (f'<Group name="{name}" x="0" y="0" width="{S}" height="{S}">'
                f'<Transform target="x" value="{xml_escape(shift)}"/>{"".join(body)}</Group>')

    def shift_expr(steps_):
        expr = str(-half_pitch * steps_[-1][1])
        for cond, n in reversed(steps_[:-1]):
            expr = f"(({cond}) ? {-half_pitch * n} : {expr})"
        return expr

    active = [xml(i) for i in under + of("active")]
    active += [sliding(f"cell_{m}", shift_expr(v), [xml(i) for i in of(m)]) for m, v in cells.items()]
    active += [xml(i) for i in over_]
    # Keep the lit figures centred, the same way lit and at night (no jump on wake): an empty tens
    # cell costs half a digit pitch, and a leading 1 only lights the right side of its cell.
    slide_t = (f"({hour} < 10) ? (({hour} == 1) ? {-px(49)} : {-px(29)}) : "
               f"((floor({hour} / 10) == 1) ? {-px(20)} : 0)")
    active.insert(len(under) + len(of("active")), sliding("time", slide_t, [xml(i) for i in of("time")]))
    night_xml = [xml(i) for i in night_under]
    night_xml.append(f'<Group name="adate" x="0" y="0" width="{S}" height="{S}" alpha="150">'
                     + "".join(xml(i) for i in of("adate")) + "</Group>")
    night_xml.append(sliding("aod_time", slide_t, [xml(i) for i in of("atime")]))
    scene = "\n    ".join([group("active", S, active, "active"), group("ambient", S, night_xml, "ambient")])

    # picker thumbnail: 10:08:32, Sat 26 Dec, default colourway
    env = {"HOUR_0_23": 10, "HOUR_1_12": 10, "MINUTE": 8, "SECOND": 32, "IS_24_HOUR_MODE": False, "DAY_OF_WEEK": 7,
           "DAY": 26, "MONTH": 12, "BATTERY_PERCENT": 74, "STEP_COUNT": 6214, "STEP_GOAL": 8000, "HEART_RATE": 72}

    def holds(cond):
        if isinstance(cond, tuple):
            cond = cond[0]
        e = cond.replace("[IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12]", "[HOUR_1_12]")
        e = e.replace("&&", " and ").replace("||", " or ")
        for name, v in env.items():
            e = e.replace(f"[{name}]", repr(v))
        return eval(e, {"floor": math.floor, "clamp": lambda v, a, b: max(a, min(b, v))})

    slide = {m: -half_pitch * next(n for c_, n in v if c_ is None or holds(c_)) for m, v in cells.items()}
    hr12 = env["HOUR_1_12"]
    slide["time"] = px((-49 if hr12 == 1 else -29) if hr12 < 10 else (-20 if hr12 // 10 == 1 else 0))
    cols = THEMES[0][1]
    prev = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    for mode, key, x, y, w, h, idx, cond in stack:
        if cond and not holds(cond):
            continue
        im = imgs[key]
        if idx is not None:
            ch = im.split()
            im = Image.merge("RGBA", [q.point(lambda v, m=m: v * m // 255) for q, m in zip(ch[:3], hexrgb(cols[idx]))] + [ch[3]])
        prev.alpha_composite(im, (x + slide.get(mode, 0), y))
    return {"images": imgs, "scene": scene, "preview": circle_clip(prev).convert("RGB"),
            "configs": configs, "strings": strings}
