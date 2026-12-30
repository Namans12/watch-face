"""Perpetual: a calendar dress watch on a grained opaline dial (Salmon, Ivory or Midnight).
Three recessed registers with concentric azurage: the day of the week at nine, the month at three
(both read by their own small hands) and, at six, the real phase of the moon over a framed date.
Faceted applied indices, slim dauphine hands and a hair-fine centre seconds hand."""
from faces.lib import *
from faces.guilloche import (smooth, shadow, silhouette_shadow, facet_hand, metal_cap, hair_track,
                             tinted, shadow_part, shadow_second, second_hand, night_hand)
from faces.moonphase import moon_phases, phase_alpha

NAME = "Perpetual"
CLOCK = "ANALOG"

# dial, register floor, print, polished metal of indices + hands, seconds + register hands, date numeral,
# case rim and applied rings, sheen of the dial, the dial's glow on always-on
THEMES = [
    ("Salmon", ["#eca47e", "#e0956f", "#33201c", "#eeeae6", "#1c3170", "#33201c", "#efe9e3", "#ffd9bd", "#e8936a"]),
    ("Ivory", ["#efe3c6", "#e4d6b5", "#342a1f", "#ffd78e", "#1f3468", "#342a1f", "#f5cd80", "#fffaec", "#d6c6a0"]),
    ("Midnight", ["#1d2f5c", "#152446", "#eadfc4", "#ffd995", "#f3daa0", "#f5e9cc", "#eec77f", "#5f8ce0", "#6b98ee"]),
]

K = SS
DAYS = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]
MONTHS = ["D", "J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N"]  # December at the top
MOON_R = 20
WIN_R = 25


def geometry(S):
    """Integer centres: day register, month register, moon register; their radius."""
    c = round(S / 2)
    d = round(S * 0.232)
    return (c - d, c), (c + d, c), (c, c + round(S * 0.243)), round(S * 0.135)


def moon_centre(S):
    x, y = geometry(S)[2]
    return x, y - round(S * 0.036)


def date_centre(S):
    x, y = geometry(S)[2]
    return x, y + round(S * 0.069)


def E(cx, cy, r, k=K):
    return [(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k]


# ------------------------------------------------------------------------------------- dial

def dial(S):
    """Greyscale dial: fine vertical satin, a soft light falling from the upper left, a darker edge and
    a minute-track ring stepped down from the centre field."""
    c = S / 2
    rnd = random.Random(31)
    col = [rnd.uniform(-1, 1) for _ in range(S)]
    col2 = [rnd.uniform(-1, 1) for _ in range(S)]
    run = [rnd.uniform(-1, 1) for _ in range(4096)]
    step = S * 0.4560

    def f(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy)
        t = r / c
        xi = int(x)
        v = 0.905 - 0.115 * (dx + dy) / S
        v += 0.085 * math.exp(-((dx + 0.34 * c) ** 2 + (dy + 0.40 * c) ** 2) / (2 * (0.46 * c) ** 2))
        v -= 0.12 * smooth(0.48, 0.95, t) ** 1.5
        grain = 0.6 * col[xi] + 0.4 * col2[(xi // 3) % S]
        v += 0.024 * grain + 0.011 * run[(xi * 37 + int(y / 11 + col[xi] * 6)) % 4096] + 0.012 * (rnd.random() - 0.5)
        if r > step:  # the stepped ring, lit on its far side
            v += -0.035 + 0.055 * (dx + dy) / (r * 1.414)
        g = 255 * max(0.0, min(1.0, v))
        return (g, g, g)
    return field(S, f, dither=0.0)


def sheen(S):
    """White alpha, tinted per dial: a sunburst brushed from the centre, strongest towards the light."""
    c = S / 2
    rnd = random.Random(8)
    rays = [rnd.uniform(-1, 1) for _ in range(720)]
    m = Image.new("L", (S, S))
    px = m.load()
    for y in range(S):
        dy = y + 0.5 - c
        for x in range(S):
            dx = x + 0.5 - c
            r = math.hypot(dx, dy)
            a = math.atan2(dy, dx)
            u = (a / (2 * math.pi) % 1) * 720
            j = int(u)
            ray = rays[j % 720] * (1 - (u - j)) + rays[(j + 1) % 720] * (u - j)
            lobe = math.cos(a - math.radians(-130)) ** 2
            glow_ = math.exp(-((dx + 0.22 * c) ** 2 + (dy + 0.3 * c) ** 2) / (2 * (0.40 * c) ** 2))
            v = 70 * glow_ + (34 * lobe ** 3 + 13 * ray) * smooth(8, 70, r) * (1 - 0.55 * smooth(0.6 * c, c, r))
            px[x, y] = int(max(0, min(255, v)))
    out = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    out.putalpha(m)
    return out


def registers(S):
    """Greyscale recessed floors with concentric azurage, tinted to the register colour."""
    a, b, m, R = geometry(S)
    k = 3
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    for cx, cy in (a, b, m):
        n = (2 * R + 4) * k
        tile = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        px = tile.load()
        mid = n / 2
        for y in range(n):
            for x in range(n):
                dx, dy = (x + 0.5 - mid) / k, (y + 0.5 - mid) / k
                r = math.hypot(dx, dy)
                if r > R:
                    continue
                ang = math.atan2(dy, dx)
                sheen = abs(math.cos(ang - math.radians(-128))) ** 6  # bow-tie glint of the turned grooves
                groove = math.sin(2 * math.pi * r / 2.7)
                v = 0.935 + (0.040 + 0.040 * sheen) * groove + 0.055 * sheen
                if r > R - 10.5:  # smooth outer flange
                    v = 0.985 + 0.015 * sheen
                g = int(255 * max(0.0, min(1.0, v)))
                px[x, y] = (g, g, g, 255)
        tile = tile.resize((2 * R + 4, 2 * R + 4), Image.LANCZOS)
        out.alpha_composite(tile, (cx - R - 2, cy - R - 2))
    return out


def recess(S):
    """The step down into each register: shadow under the upper-left lip, light on the far lip."""
    a, b, m, R = geometry(S)
    N = S * K
    out = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    for cx, cy in (a, b, m):
        M = Image.new("L", (N, N), 0)
        ImageDraw.Draw(M).ellipse(E(cx, cy, R), fill=255)
        for off, col, alpha, blur in ((3.0, (30, 12, 6), 150, 1.7), (-2.0, (255, 250, 240), 105, 0.9)):
            M2 = Image.new("L", (N, N), 0)
            ImageDraw.Draw(M2).ellipse(E(cx + off, cy + off * 1.25, R), fill=255)
            edge = ImageChops.multiply(ImageChops.subtract(M, M2).filter(ImageFilter.GaussianBlur(blur * K)), M)
            lay = Image.new("RGBA", (N, N), col + (0,))
            lay.putalpha(edge.point(lambda v: min(255, v * 2) * alpha // 255))
            out.alpha_composite(lay)
        d = ImageDraw.Draw(out)
        d.arc(E(cx, cy, R + 0.9), 135, 315, fill=(50, 24, 14, 90), width=round(1.0 * K))
        d.arc(E(cx, cy, R + 0.9), -45, 135, fill=(255, 250, 240, 105), width=round(1.0 * K))
    c = S / 2
    r = S * 0.4560
    d = ImageDraw.Draw(out)
    d.arc(E(c, c, r + 2.6), 130, 320, fill=(40, 14, 4, 70), width=round(1.8 * K))
    d.arc(E(c, c, r + 2.6), -50, 130, fill=(255, 250, 240, 80), width=round(1.4 * K))
    return down(out, S)


def _polished(d, c_x, c_y, r0, r1, k):
    """A polished metal ring (greyscale): two hot reflections opposite each other, dark between."""
    for i in range(240):
        a0 = i * 1.5
        ang = a0 + 0.75
        lam = math.cos(math.radians(ang + 45))
        twin = math.cos(math.radians(2 * (ang + 45)))
        v = 0.64 + 0.22 * twin + 0.16 * lam
        for q, gain in ((0, -0.22), (1, 0.16), (2, -0.02)):
            a, b = r0 + (r1 - r0) * q / 3, r0 + (r1 - r0) * (q + 1) / 3 + 0.2
            g = int(255 * max(0.0, min(1.0, v + gain)))
            pts = [polar(c_x, c_y, a, a0), polar(c_x, c_y, b, a0), polar(c_x, c_y, b, a0 + 1.9), polar(c_x, c_y, a, a0 + 1.9)]
            d.polygon([(x * k, y * k) for x, y in pts], fill=(g, g, g, 255))


def metalwork(S):
    """The thin polished case rim, the edge of the minute-track step and the rings applied round the registers."""
    c = S / 2
    a, b, m, R = geometry(S)
    k = 4
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _polished(d, c, c, S * 0.4865, S * 0.5, k)
    _polished(d, c, c, S * 0.4545, S * 0.4585, k)
    for cx, cy in (a, b, m):
        _polished(d, cx, cy, R - 0.4, R + 2.8, k)
    out = im.resize((S, S), Image.LANCZOS)
    return shadow(out, 1, 2, 1.6, 100)


def _label(layer, s, f, cx, cy, radius, ang):
    """A printed word stood tangentially at (radius, ang); words in the lower half are turned to read upright."""
    l, t, r, b = f.getbbox(s)
    tile = Image.new("L", (r - l + 8, b - t + 8), 0)
    ImageDraw.Draw(tile).text((4 - l, 4 - t), s, font=f, fill=255)
    turn = ang if not 95 < ang < 265 else ang - 180
    tile = tile.rotate(-turn, resample=Image.BICUBIC, expand=True)
    x, y = polar(cx, cy, radius, ang)
    ink = Image.new("RGBA", tile.size, (255, 255, 255, 255))
    ink.putalpha(tile)
    layer.alpha_composite(ink, (round(x * K - tile.width / 2), round(y * K - tile.height / 2)))


def printing(S):
    """All dial print as white alpha (tinted): minute track, register scales and labels."""
    c = S / 2
    a, b, m, R = geometry(S)
    im, d = canvas(S)

    def circ(cx, cy, r, w, al=255):
        d.ellipse(E(cx, cy, r), outline=(255, 255, 255, al), width=round(w * K))

    def tick(cx, cy, r0, r1, ang, w, al=255):
        x0, y0 = polar(cx, cy, r0, ang)
        x1, y1 = polar(cx, cy, r1, ang)
        d.line([x0 * K, y0 * K, x1 * K, y1 * K], fill=(255, 255, 255, al), width=round(w * K))

    for cx, cy in (a, b, m):
        circ(cx, cy, R - 2.4, 0.8, 150)
    # day of the week: seven sectors
    fd = font("Outfit", S * 0.0322 * K, wght=640)
    for i, s in enumerate(DAYS):
        _label(im, s, fd, a[0], a[1], R - S * 0.0285, i * 360 / 7)
        tick(a[0], a[1], R - S * 0.053, R - 2, (i + 0.5) * 360 / 7, 0.9, 170)
    # month: twelve initials, January at one o'clock
    fm = font("Outfit", S * 0.0355 * K, wght=650)
    for i, s in enumerate(MONTHS):
        _label(im, s, fm, b[0], b[1], R - S * 0.0285, i * 30)
        tick(b[0], b[1], R - S * 0.052, R - S * 0.040, i * 30 + 15, 0.9, 190)
    for cx, cy in (a, b):
        circ(cx, cy, R - S * 0.055, 0.8, 130)
    # moon register: a fine scale of the 29 and a half days of the lunation
    for i in range(59):
        big = i % 10 == 0
        tick(m[0], m[1], R - (6.5 if big else 4.5), R - 2, i * 360 / 59, 0.9 if big else 0.7, 200 if big else 120)
    # outer railway minute track
    out = down(im, S)
    out.alpha_composite(hair_track(S, S * 0.4810, S * 0.4650, five_in=S * 0.4620, five_w=1.8, minute_w=0.8, ring=False))
    return out


def _lit(px, py):
    """True when a facet leaning towards (px, py) faces the light at the upper left."""
    return px * -0.62 + py * -0.78 > 0


def markers(S):
    """Applied indices, mirror polished: a bright and a dark facet either side of a crisp ridge, with a
    bevelled inner tip that flashes (greyscale, tinted to the hand metal)."""
    c = S / 2
    im, d = canvas(S, 4)
    k = 4

    def baton(ang, r0, r1, w, off=0.0):
        a = math.radians(ang)
        ux, uy = math.sin(a), -math.cos(a)
        px, py = -uy, ux

        def P(r, s):
            return ((c + ux * r + px * (off + s)) * k, (c + uy * r + py * (off + s)) * k)
        h = w / 2
        tip = r0 + w * 0.8
        d.polygon([P(r0, h), P(r1, h), P(r1, -h), P(r0, -h)], fill=(40, 40, 40, 255))  # dark girdle
        e = h - 0.55
        lit_plus = _lit(px, py)
        for side in (1, -1):
            bright = (side > 0) == lit_plus
            d.polygon([P(tip, 0), P(r1 - 0.6, 0), P(r1 - 0.6, side * e), P(tip, side * e)],
                      fill=(255, 255, 255, 255) if bright else (88, 88, 88, 255))
        d.polygon([P(r0 + 0.6, e), P(tip, 0), P(r0 + 0.6, -e)], fill=(214, 214, 214, 255))
        d.line([P(tip, 0), P(r1 - 0.6, 0)], fill=(255, 255, 255, 255), width=round(0.8 * k))
        d.line([P(r1 - 0.9, e), P(r1 - 0.9, -e)], fill=(255, 255, 255, 255), width=round(1.1 * k))

    r1 = S * 0.446
    for h in range(12):
        if h == 0:
            for off in (-S * 0.0112, S * 0.0112):
                baton(0, S * 0.330, r1, S * 0.0158, off)
        elif h in (3, 9):
            baton(h * 30, S * 0.386, r1, S * 0.0165)
        elif h == 6:
            baton(180, S * 0.402, r1, S * 0.0165)
        else:
            baton(h * 30, S * 0.348, r1, S * 0.0158)
    return im.resize((S, S), Image.LANCZOS)


# ------------------------------------------------------------------------------------- moon and date

def window_sky(S):
    wx, wy = moon_centre(S)
    im, d = canvas(S)
    for i in range(24):
        t = i / 23
        col = tuple(int(v) for v in ramp([(0, "#050b25"), (0.55, "#101f50"), (1, "#24397c")], t))
        d.ellipse(E(wx, wy, WIN_R * (1 - 0.8 * t)), fill=col + (255,))
    for dx, dy, r in ((-19, -7, 0.9), (17, -12, 0.7), (20, 9, 1.0), (-14, 16, 0.7), (-21, 6, 0.55), (8, 21, 0.6)):
        d.ellipse(E(wx + dx, wy + dy, r), fill=(255, 236, 186, 235))
    return down(im, S)


def window_frame(S):
    """Gold bezel of the moon aperture with a soft inner shadow."""
    wx, wy = moon_centre(S)
    N = S * K
    M = Image.new("L", (N, N), 0)
    ImageDraw.Draw(M).ellipse(E(wx, wy, WIN_R), fill=255)
    M2 = Image.new("L", (N, N), 0)
    ImageDraw.Draw(M2).ellipse(E(wx + 3, wy + 4, WIN_R), fill=255)
    inner = ImageChops.multiply(ImageChops.subtract(M, M2).filter(ImageFilter.GaussianBlur(2.2 * K)), M)
    out = Image.new("RGBA", (N, N), (0, 0, 6, 0))
    out.putalpha(inner.point(lambda v: min(255, v * 2) * 180 // 255))
    d = ImageDraw.Draw(out)
    for i in range(96):
        mid = math.radians((i + 0.5) * 3.75 - 90)
        lam = 0.5 + 0.5 * math.cos(mid - math.radians(-135))
        col = tuple(int(v) for v in ramp([(0, "#6c4b17"), (0.5, "#cfa452"), (1, "#fff0bf")], lam))
        d.arc(E(wx, wy, WIN_R + 2.6), i * 3.75 - 90, (i + 1) * 3.75 - 89, fill=col + (255,), width=round(3.0 * K))
    d.ellipse(E(wx, wy, WIN_R - 0.2), outline=(40, 24, 4, 200), width=round(0.8 * K))
    return shadow(down(out, S), 1, 2, 1.6, 120)


def date_frame(S):
    """A bevelled date window: four polished faces sloping down into the dial (greyscale, tinted)."""
    x, y = date_centre(S)
    w, h = S * 0.092, S * 0.066
    k = 4
    im, d = canvas(S, k)
    x0, y0, x1, y1 = x - w / 2, y - h / 2, x + w / 2, y + h / 2
    g = 4.2
    O = [(x0 - g, y0 - g), (x1 + g, y0 - g), (x1 + g, y1 + g), (x0 - g, y1 + g)]
    I = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i, v in enumerate((255, 118, 165, 222)):  # top, right, bottom, left
        j = (i + 1) % 4
        d.polygon([(px * k, py * k) for px, py in (O[i], O[j], I[j], I[i])], fill=(v, v, v, 255))
    for a, b in zip(O, I):
        d.line([a[0] * k, a[1] * k, b[0] * k, b[1] * k], fill=(255, 255, 255, 120), width=k // 2)
    d.rectangle([O[0][0] * k, O[0][1] * k, O[2][0] * k, O[2][1] * k], outline=(60, 60, 60, 255), width=round(0.7 * k))
    d.rectangle([x0 * k, y0 * k, x1 * k, y1 * k], outline=(70, 70, 70, 255), width=round(0.8 * k))
    return shadow(im.resize((S, S), Image.LANCZOS), 1, 2, 1.4, 120)


def date_floor(S):
    """The paper of the date disc, in the dial colour, shaded under the upper-left edge."""
    x, y = date_centre(S)
    w, h = S * 0.092, S * 0.066
    N = S * K
    M = Image.new("L", (N, N), 0)
    ImageDraw.Draw(M).rounded_rectangle([(x - w / 2) * K, (y - h / 2) * K, (x + w / 2) * K, (y + h / 2) * K], radius=K, fill=255)
    paper = Image.new("RGBA", (N, N), (255, 255, 255, 0))
    paper.putalpha(M)
    M2 = ImageChops.offset(M, 3 * K, 4 * K)
    inner = ImageChops.multiply(ImageChops.subtract(M, M2).filter(ImageFilter.GaussianBlur(1.4 * K)), M)
    sh = Image.new("RGBA", (N, N), (20, 8, 4, 0))
    sh.putalpha(inner.point(lambda v: v * 160 // 255))
    return down(paper, S), down(sh, S)


# ------------------------------------------------------------------------------------- hands

def dauphine(S, L, w, tail, shoulder):
    seg = [(L, 0.4), (L * 0.56, w * 0.33), (L * shoulder, w / 2), (L * 0.05, w * 0.30), (-tail, w * 0.24)]
    img = facet_hand(S, [seg], [(0, "#ffffff"), (1, "#ffffff")], [(0, "#646464"), (0.6, "#4e4e4e"), (1, "#707070")],
                     edge_lit="#ffffff", edge_dark="#242424", ridge="#ffffff")
    d = ImageDraw.Draw(img)
    c = S / 2
    # a small specular bevel at the point, and a fine dark girdle so the bright flank holds against the dial
    d.line([(c - w * 0.33) * SS, (c - L * 0.56) * SS, c * SS, (c - L) * SS], fill="#ffffff", width=round(1.3 * SS))
    pts = [(c - hw, c - r) for r, hw in seg]
    d.line([(x * SS - 1, y * SS) for x, y in pts], fill="#5a5a5a", width=round(0.7 * SS), joint="curve")
    return down(img, S), [seg]


def cap(S):
    return metal_cap(S, S * 0.0205, [(0, "#707070"), (0.5, "#d0d0d0"), (1, "#ffffff")], rim="#333333")


def pointer(S, centre, expr, colour, length, dx=0, dy=0, width=2.2):
    """A register hand: a tapered needle with a counterweight, turning about the register centre."""
    cx, cy = centre
    r = length + 8
    tail = round(length * 0.34)
    parts = (f'<Line startX="{r}" startY="{r + tail}" endX="{r}" endY="{r}"><Stroke color="{colour}" thickness="{width + 0.8:g}" cap="ROUND"/></Line>'
             f'<Line startX="{r}" startY="{r}" endX="{r}" endY="{r - round(length * 0.58)}"><Stroke color="{colour}" thickness="{width + 0.5:g}" cap="ROUND"/></Line>'
             f'<Line startX="{r}" startY="{r - round(length * 0.5)}" endX="{r}" endY="{r - length}"><Stroke color="{colour}" thickness="{width - 0.8:g}" cap="ROUND"/></Line>'
             f'<Ellipse x="{r - 5}" y="{r - 5}" width="10" height="10"><Fill color="{colour}"/></Ellipse>')
    return (f'<PartDraw x="{cx - r + dx}" y="{cy - r + dy}" width="{2 * r}" height="{2 * r}" pivotX="0.5" pivotY="0.5">'
            f'<Transform target="angle" value="{xml_escape(expr)}"/>{parts}</PartDraw>')


def pins(S):
    """Tiny polished arbors on the register hands (greyscale, tinted like the hands)."""
    a, b, _, _ = geometry(S)
    im, d = canvas(S)
    for cx, cy in (a, b):
        for r, v, o in ((3.3, 90, 0), (2.5, 215, 0), (1.2, 255, -0.6)):
            d.ellipse(E(cx + o, cy + o, r), fill=(v, v, v, 255))
    return down(im, S)


# ------------------------------------------------------------------------------------- always-on

def night_dial(S):
    """The dial by night (greyscale, tinted with the dial colour): the sunburst catching the light in a soft wedge
    from the upper left and a weaker one opposite, brushed fine; everything else is true black."""
    c = S / 2
    rnd = random.Random(8)
    rays = [rnd.uniform(-1, 1) for _ in range(720)]
    col = [rnd.uniform(-1, 1) for _ in range(S)]

    def f(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy)
        a = math.atan2(dy, dx)
        u = (a / (2 * math.pi) % 1) * 720
        j = int(u)
        ray = rays[j % 720] * (1 - (u - j)) + rays[(j + 1) % 720] * (u - j)
        axis = math.cos(a - math.radians(-128))
        lobe = axis ** 4 if axis > 0 else 0.6 * axis ** 4
        v = 37 * lobe * smooth(6, 0.42 * c, r) * (1 - smooth(0.62 * c, 0.90 * c, r))
        v *= 1 + 0.15 * ray + 0.14 * col[int(x) % S]
        v = max(0.0, v - 9) * 1.2
        return (v, v, v)
    return field(S, f, dither=0.0)


def night_wells(S):
    """The two calendar registers and the moon's as real recesses, without print: a crescent of light on the far lip
    of each turned floor and on its applied ring, the grooves only glinting (greyscale)."""
    a, b, m, R = geometry(S)
    k = 3
    N = S * k
    out = Image.new("L", (N, N), 0)
    px = out.load()
    axis = math.radians(52)  # the far wall of a recess faces the light
    for n, (cx, cy) in enumerate((a, b, m)):
        gain = 1.0 if n < 2 else 0.72
        for y in range((cy - R - 4) * k, (cy + R + 4) * k):
            for x in range((cx - R - 4) * k, (cx + R + 4) * k):
                dx, dy = (x + 0.5) / k - cx, (y + 0.5) / k - cy
                r = math.hypot(dx, dy)
                if r > R + 2.8:
                    continue
                th = math.atan2(dy, dx)
                far = max(0.0, math.cos(th - axis))
                near = max(0.0, -math.cos(th - axis))
                if r >= R - 0.4:  # the applied ring: polished, lit at the upper left, answered at the lower right
                    v = 6 + 120 * near ** 3 + 62 * far ** 4
                else:
                    groove = 0.5 + 0.5 * math.sin(2 * math.pi * r / 4.0)
                    glint = abs(math.cos(th - math.radians(-128))) ** 6
                    v = (34 * glint * groove ** 2) * smooth(3, R * 0.6, r) + 74 * far ** 2 * smooth(R - 9, R - 1, r)
                px[x, y] = int(v * gain)
    return out.resize((S, S), Image.LANCZOS)


def night_plate(S):
    """The sheen with the three recesses cut into it, one image."""
    a, b, m, R = geometry(S)
    holes = Image.new("L", (S * K, S * K), 0)
    for cx, cy in (a, b, m):
        ImageDraw.Draw(holes).ellipse(E(cx, cy, R + 2.8), fill=255)
    out = night_dial(S)
    out.paste(Image.merge("RGB", [night_wells(S)] * 3), (0, 0), holes.resize((S, S), Image.LANCZOS))
    return out


def build(S):
    a, b, m, R = geometry(S)
    wx, wy = moon_centre(S)
    dx_, dy_ = date_centre(S)
    paper, pshade = date_floor(S)
    imgs = {"dial": dial(S), "regs": registers(S), "recess": recess(S), "print": printing(S),
            "markers": markers(S), "wsky": window_sky(S), "wframe": window_frame(S), "dframe": date_frame(S),
            "dpaper": paper, "dshade": pshade, "pins": pins(S), "cap": cap(S), "sheen": sheen(S), "metal": metalwork(S)}
    imgs["markers_sh"] = silhouette_shadow(imgs["markers"], 1.5, 110)
    sprites = moon_phases(MOON_R)
    sw = sprites[0].width
    for day, sp in sprites.items():
        imgs[f"moon_{day}"] = sp
        imgs[f"moon_dim_{day}"] = lights_down(sp, level=0.94, black=0.01, sat=1.0)
    imgs["hour"], hs = dauphine(S, S * 0.265, S * 0.040, S * 0.050, 0.22)
    imgs["minute"], ms = dauphine(S, S * 0.420, S * 0.030, S * 0.062, 0.15)
    imgs["hour_sh"] = silhouette_shadow(imgs["hour"], 2.4, 120)
    imgs["minute_sh"] = silhouette_shadow(imgs["minute"], 2.4, 110)
    # always-on: a dark sheen in the dial colour, the registers as empty recesses, the moon softly lit, solid hands
    imgs["aod_dial"] = night_plate(S)
    imgs["aod_markers"] = lights_down(imgs["markers"], level=0.66, black=0.2)
    imgs["aod_wsky"] = lights_down(imgs["wsky"], level=0.7, black=0.02)
    imgs["aod_wframe"] = lights_down(imgs["wframe"], level=0.66, black=0.3)
    imgs["aod_dframe"] = lights_down(imgs["dframe"], level=0.46, black=0.3)
    imgs["aod_pins"] = lights_down(imgs["pins"], level=0.5, black=0.1)
    imgs["hour_aod"] = night_hand(imgs["hour"], lo=96, hi=232)
    imgs["minute_aod"] = night_hand(imgs["minute"], lo=96, hi=232)
    imgs["cap_aod"] = night_hand(imgs["cap"], halo=0)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    day_expr = "([DAY_OF_WEEK] - 1) * 360 / 7"  # 1 = Sunday
    month_expr = "[MONTH] * 30"
    configs, strings = theme_config(THEMES, label="Dial")
    plen = round(S * 0.088)
    moons = [part_image(f"moon_{i}", wx - sw // 2, wy - sw // 2, sw, sw,
                        inner=f'<Transform target="alpha" value="{xml_escape(phase_alpha(i))}"/>')
             for i in range(len(sprites))]
    dim_moons = [m_.replace(f'resource="moon_{i}"', f'resource="moon_dim_{i}"').replace(f'name="moon_{i}"', '') for i, m_ in enumerate(moons)]
    dim_moons = [m_.replace(f'"moon_{i}"', f'"moon_dim_{i}"') for i, m_ in enumerate(moons)]
    dim_date = text(dx_ - 20, dy_ - 15, 40, 30, "%s", ["[DAY]"], size=21, color="#a99b86", weight="MEDIUM")
    sec_len, sec_tail = S * 0.470, S * 0.110
    date = text(dx_ - 20, dy_ - 15, 40, 30, "%s", ["[DAY]"], size=21, color="#ffffff", weight="MEDIUM")
    date = date.replace('color="#ffffffff"', f'color="{cfg(5)}"')
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("dial", S), 0),
            tinted(full_image("sheen", S), 7),
            tinted(full_image("regs", S), 1),
            full_image("recess", S),
            tinted(full_image("print", S), 2),
            part_image("markers_sh", 2, 3, S, S),
            tinted(full_image("markers", S), 3),
            tinted(full_image("metal", S), 6),
            full_image("wsky", S),
        ] + moons + [
            full_image("wframe", S),
            tinted(full_image("dpaper", S), 0),
            full_image("dshade", S),
            tinted(full_image("dframe", S), 6),
            date,
            pointer(S, a, day_expr, argb("#000000", 60), plen, 1, 2),
            pointer(S, a, day_expr, cfg(4), plen),
            pointer(S, b, month_expr, argb("#000000", 60), plen, 1, 2),
            pointer(S, b, month_expr, cfg(4), plen),
            tinted(full_image("pins", S), 3),
            shadow_part("hour_sh", S, hour_expr, 3, 4),
            tinted(rotating("hour", S, hour_expr), 3),
            shadow_part("minute_sh", S, min_expr, 4, 5),
            tinted(rotating("minute", S, min_expr), 3),
            shadow_second(S, sec_len, sec_tail, width=1.6, a=60, dx=4, dy=6),
            second_hand(S, sec_len, sec_tail, cfg(4), width=1.4, cw=(S * 0.0105, S * 0.082)),
            tinted(full_image("cap", S), 3),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("aod_dial", S), 8),
            tinted(full_image("aod_markers", S), 3),
            full_image("aod_wsky", S),
        ] + dim_moons + [
            full_image("aod_wframe", S),
            tinted(full_image("aod_dframe", S), 6),
            dim_date,
            tinted(full_image("aod_pins", S), 3),
            tinted(rotating("hour_aod", S, hour_expr), 3),
            tinted(rotating("minute_aod", S, min_expr), 3),
            tinted(full_image("cap_aod", S), 3),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("perpetual", S, "10:08:32", spec=spec).convert("RGB")
    return spec
