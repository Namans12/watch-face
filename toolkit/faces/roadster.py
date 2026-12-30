"""Roadster: a 1960s sports-car instrument worn on the wrist. A dished chrome bezel, a deep
lacquered gauge face (black, cream or racing green) with warm printed numerals under a faint
amber back-light and a domed glass, painted needle hands on a domed black hub and a red seconds
needle. Two inset gauges: fuel E to F (the watch battery) and steps in thousands (0 to 10).
The date turns up on a pair of odometer drums."""
from faces.lib import *
from faces.guilloche import smooth, shadow, silhouette_shadow, tinted, shadow_part, column, mul

NAME = "Roadster"
CLOCK = "ANALOG"

# dial lacquer, printed ink, painted hands, seconds / gauge needles, always-on ink, always-on lacquer sheen
THEMES = [
    ("Black", ["#19191b", "#eadfc0", "#f4ecd6", "#e0301f", "#eadfc0", "#4c4a50"]),
    ("Cream", ["#eee1bf", "#261e15", "#241d17", "#c4261a", "#f2e2b4", "#8a7440"]),
    ("British green", ["#14432e", "#ece1c0", "#f4ecd4", "#ee4326", "#e4e4c4", "#2c9a68"]),
]

K = SS
DIAL = 0.428          # dial radius, fraction of S
G_DX, G_DY = 0.152, 0.014   # gauge centres, from the middle
G_R = 0.099           # gauge face radius
DRUM_W, DRUM_H, DRUM_GAP, DRUM_Y = 25, 36, 3, 0.172   # px at 438 (y as a fraction)


def _disc(S, r, cx=None, cy=None, k=4):
    cx = S / 2 if cx is None else cx
    cy = S / 2 if cy is None else cy
    m = Image.new("L", (S * k, S * k), 0)
    ImageDraw.Draw(m).ellipse([(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k], fill=255)
    return m.resize((S, S), Image.LANCZOS)


# ---------------------------------------------------------------- chrome

def _env(dx, dy, dz):
    """What the chrome sees: studio sky above, a hard dark horizon, warm floor below."""
    u = -dy
    if u >= 0.04:
        v = 0.52 + 0.30 * min(1.0, (u - 0.04) / 0.9)
    elif u >= -0.06:
        v = 0.13 + 0.39 * smooth(-0.06, 0.04, u)
    else:
        v = 0.13 + 0.48 * smooth(0.2, 0.95, -u)
    r = g = b = v
    if u < 0:
        warm = smooth(0.0, 0.7, -u)
        r, g, b = v * (1 + 0.12 * warm), v * (1 + 0.01 * warm), v * (1 - 0.14 * warm)
    else:
        b *= 1.04
    # two soft boxes: a big one upper left, a narrow one at the right
    k1 = max(0.0, -0.55 * dx + 0.68 * u + 0.48 * dz)
    k2 = max(0.0, 0.86 * dx - 0.30 * u + 0.42 * dz)
    add = 0.75 * k1 ** 14 + 0.40 * k2 ** 22
    return r + add, g + add, b + add


def _chrome(S, cx, cy, r0, r1, profile, k=2):
    """A turned chrome ring from r0 to r1. profile(t) -> surface tilt (radians, + leans outward)."""
    N = S * k
    tilts = [profile(i / 255) for i in range(256)]
    trig = [(math.sin(2 * p), math.cos(2 * p)) for p in tilts]
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    px = im.load()
    lo_x, hi_x = max(0, int((cx - r1 - 1) * k)), min(N, int((cx + r1 + 1) * k) + 1)
    lo_y, hi_y = max(0, int((cy - r1 - 1) * k)), min(N, int((cy + r1 + 1) * k) + 1)
    for y in range(lo_y, hi_y):
        dy = (y + 0.5) / k - cy
        for x in range(lo_x, hi_x):
            dx = (x + 0.5) / k - cx
            r = math.hypot(dx, dy)
            if r < r0 - 0.6 or r > r1 + 0.6:
                continue
            t = max(0.0, min(1.0, (r - r0) / (r1 - r0)))
            s, c = trig[int(t * 255)]
            col = _env(s * dx / r, s * dy / r, c)
            a = max(0.0, min(1.0, (r - r0 + 0.3) * k)) * max(0.0, min(1.0, (r1 - r + 0.3) * k))
            px[x, y] = (min(255, int(col[0] * 255)), min(255, int(col[1] * 255)), min(255, int(col[2] * 255)), int(a * 255))
    return im.convert("RGBa").resize((S, S), Image.LANCZOS).convert("RGBA")


def _bezel_profile(t):
    if t < 0.07:      # small polished step against the glass
        return lerp(0.9, -0.2, t / 0.07)
    if t < 0.56:      # the dish: falls away towards the dial
        return lerp(-0.22, -0.72, smooth(0.07, 0.56, t))
    if t < 0.62:      # crease
        return lerp(-0.72, -1.05, (t - 0.56) / 0.06)
    return lerp(-1.05, 1.35, (t - 0.62) / 0.38)   # rolled outer lip


def bezel(S):
    c = S / 2
    r0, r1 = S * DIAL, S * 0.5
    out = _chrome(S, c, c, r0, r1, _bezel_profile)
    im, d = canvas(S)
    for r, col, w in ((r0 + 0.3, (0, 0, 0, 235), 1.6), (r1 - 0.4, (0, 0, 0, 150), 1.0)):
        d.ellipse([(c - r) * K, (c - r) * K, (c + r) * K, (c + r) * K], outline=col, width=round(w * K))
    out.alpha_composite(down(im, S))
    return out


# ---------------------------------------------------------------- dial

def dial(S):
    """Greyscale lacquer, tinted live: fine grain, a gentle fall of light, darker towards the rim."""
    c = S / 2
    rnd = random.Random(31)
    g = [rnd.gauss(0, 1) for _ in range(S * S)]

    def f(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy) / (S * DIAL)
        i = int(y) * S + int(x)
        v = 0.95 - 0.10 * (dx + dy) / S - 0.14 * smooth(0.6, 1.02, r) + 0.020 * (g[i] + 0.5 * g[i - 1])
        v = 255 * max(0.0, min(1.0, v))
        return (v, v, v)
    im = field(S, f, dither=0.0).convert("RGBA")
    im.putalpha(_disc(S, S * DIAL + 1))
    return im


def backlight(S):
    """Untinted: warm lamp light leaking in from under the bezel, and the bezel's shadow on the face."""
    c = S / 2
    R = S * DIAL
    out = Image.new("RGBA", (S, S))
    px = out.load()
    for y in range(S):
        for x in range(S):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            r = math.hypot(dx, dy)
            if r > R + 1 or r < R - 40:
                continue
            u = max(0.0, 1 - (R - r) / 30)
            a = 0.30 * u ** 2.6 * (0.55 + 0.45 * smooth(-0.3, 1.0, dy / max(1, r)))
            # shadow of the bezel along the upper left edge
            lit = max(0.0, (-dx - dy) / (1.414 * max(1, r)))
            sh = 0.62 * lit * max(0.0, 1 - (R - r) / 13) ** 1.6
            if sh > a:
                px[x, y] = (0, 0, 0, int(255 * (sh - a * 0.5)))
            else:
                px[x, y] = (255, 152, 52, int(255 * a))
    out.putalpha(ImageChops.multiply(out.getchannel("A"), _disc(S, R)))
    return out


def _text_at(d, x, y, s, f, fill, k):
    """Draw s with its cap box centred on (x, y) given in px; f is already at k scale."""
    l, t, r, b = f.getbbox(s)
    d.text((x * k - (l + r) / 2, y * k - (t + b) / 2), s, font=f, fill=fill)


def print_dial(S):
    """Numerals 1 to 12, the minute track and fine instrument rings (white, tinted with the ink)."""
    c = S / 2
    k = 4
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = font("Outfit", S * 0.096 * k, wght=520)
    for h in range(1, 13):
        x, y = polar(c, c, S * 0.320, h * 30)
        _text_at(d, x, y, str(h), f, (255, 255, 255, 255), k)
    ro, ri = S * 0.412, S * 0.390
    for r, w, a in ((ro, 1.1, 215), (ri, 0.7, 120)):
        d.ellipse([(c - r) * k, (c - r) * k, (c + r) * k, (c + r) * k], outline=(255, 255, 255, a), width=round(w * k))
    for m in range(60):
        five = m % 5 == 0
        x0, y0 = polar(c, c, ri - (S * 0.008 if five else 0), m * 6)
        x1, y1 = polar(c, c, ro, m * 6)
        d.line([x0 * k, y0 * k, x1 * k, y1 * k], fill=(255, 255, 255, 255 if five else 200), width=round((3.4 if five else 1.2) * k))
    return down(im, S)


# ---------------------------------------------------------------- inset gauges

def _gauge_centres(S):
    return [(round(S / 2 - S * G_DX), round(S / 2 + S * G_DY)), (round(S / 2 + S * G_DX), round(S / 2 + S * G_DY))]


def gauge_bezels(S):
    """Small chrome rings and the shaded well of each gauge."""
    R = S * G_R
    out = Image.new("RGBA", (S, S))
    for cx, cy in _gauge_centres(S):
        sh = Image.new("RGBA", (S, S))
        sh.putalpha(_disc(S, R + 4.6, cx + 2, cy + 3).point(lambda v: v * 150 // 255))
        sh = sh.filter(ImageFilter.GaussianBlur(2.5))
        sh.putalpha(ImageChops.subtract(sh.getchannel("A"), _disc(S, R + 0.5, cx, cy)))
        out.alpha_composite(sh)
        ring = _chrome(S, cx, cy, R, R + 4.6, lambda t: lerp(-0.85, 1.1, t), k=3)
        out.alpha_composite(ring)
        well = Image.new("RGBA", (S, S))
        hole = ImageChops.subtract(_disc(S, R, cx, cy), _disc(S, R, cx + 3, cy + 4))
        well.putalpha(ImageChops.multiply(hole.filter(ImageFilter.GaussianBlur(2.2)), _disc(S, R, cx, cy)).point(lambda v: min(255, v * 2) * 130 // 255))
        out.alpha_composite(well)
    return out


def gauge_face(S):
    """Greyscale floor of the two gauges, a step darker than the dial (tinted with it)."""
    R = S * G_R
    out = Image.new("RGBA", (S, S))
    rnd = random.Random(4)
    px = out.load()
    for cx, cy in _gauge_centres(S):
        for y in range(int(cy - R - 1), int(cy + R + 2)):
            for x in range(int(cx - R - 1), int(cx + R + 2)):
                r = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                v = int(255 * (0.87 + 0.08 * (r / R) + rnd.uniform(-0.012, 0.012)))
                px[x, y] = (v, v, v, 255)
    m = Image.new("L", (S, S), 0)
    for cx, cy in _gauge_centres(S):
        m = ImageChops.lighter(m, _disc(S, R + 0.5, cx, cy))
    out.putalpha(m)
    return out


def _gauge_angle(frac):
    return -62 + 124 * frac


def gauge_print(S):
    """Scales and legends of both gauges (white, tinted with the ink)."""
    k = 4
    R = S * G_R
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    white = (255, 255, 255, 255)
    big = font("Outfit", S * 0.037 * k, wght=650)
    small = font("Outfit", S * 0.030 * k, wght=600)
    tiny = font("Outfit", S * 0.027 * k, wght=600)
    (lx, ly), (rx, ry) = _gauge_centres(S)

    def ticks(cx, cy, n, major):
        for i in range(n + 1):
            a = _gauge_angle(i / n)
            big_ = i % major == 0
            x0, y0 = polar(cx, cy, R * (0.70 if big_ else 0.79), a)
            x1, y1 = polar(cx, cy, R * 0.90, a)
            d.line([x0 * k, y0 * k, x1 * k, y1 * k], fill=white, width=round((2.2 if big_ else 1.0) * k))
        d.arc([(cx - R * 0.90) * k, (cy - R * 0.90) * k, (cx + R * 0.90) * k, (cy + R * 0.90) * k],
              -62 - 90, 62 - 90, fill=(255, 255, 255, 170), width=round(0.8 * k))

    ticks(lx, ly, 8, 4)
    for s, fr in (("E", 0), ("F", 1)):
        x, y = polar(lx, ly, R * 0.50, _gauge_angle(fr) * 1.08)
        _text_at(d, x, y, s, big, white, k)
    # battery glyph under the pivot: says what this tank holds
    w, h = S * 0.052, S * 0.027
    bx, by = lx - w / 2 - 1, ly + R * 0.40
    d.rounded_rectangle([bx * k, by * k, (bx + w) * k, (by + h) * k], radius=2 * k, outline=white, width=round(1.5 * k))
    d.rectangle([(bx + w) * k, (by + h * 0.28) * k, (bx + w + 2.2) * k, (by + h * 0.72) * k], fill=white)
    for i, pol in enumerate((-1, 1)):
        mx = bx + w * (0.28 + 0.44 * i)
        my = by + h / 2
        d.line([(mx - 2.4) * k, my * k, (mx + 2.4) * k, my * k], fill=white, width=round(1.2 * k))
        if pol > 0:
            d.line([mx * k, (my - 2.4) * k, mx * k, (my + 2.4) * k], fill=white, width=round(1.2 * k))

    ticks(rx, ry, 10, 5)
    for s, fr in (("0", 0), ("5", 0.5), ("10", 1)):
        a = _gauge_angle(fr) * (1.06 if fr != 0.5 else 1)
        x, y = polar(rx, ry, R * (0.50 if fr != 0.5 else 0.47), a)
        _text_at(d, x, y, s, small, white, k)
    _text_at(d, rx, ry + R * 0.45, "STEPS", tiny, white, k)
    _text_at(d, rx, ry + R * 0.72, "x1000", tiny, (255, 255, 255, 215), k)
    return down(im, S)


def gauge_redzone(S):
    """The reserve arc just above E."""
    k = 4
    R = S * G_R
    cx, cy = _gauge_centres(S)[0]
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    ImageDraw.Draw(im).arc([(cx - R * 0.90) * k, (cy - R * 0.90) * k, (cx + R * 0.90) * k, (cy + R * 0.90) * k],
                           _gauge_angle(0) - 90, _gauge_angle(0.2) - 90, fill=(255, 255, 255, 255), width=round(3.6 * k))
    return down(im, S)


def gauge_needle(S):
    """Greyscale needle in its own square, pivot at the centre."""
    R = S * G_R
    D = 2 * round(R)
    k = 6
    im = Image.new("RGBA", (D * k, D * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = D / 2
    for side, v in ((-1, 255), (1, 205)):
        d.polygon([((c + side * 2.7) * k, (c + R * 0.14) * k), ((c + side * 0.55) * k, (c - R * 0.82) * k),
                   (c * k, (c - R * 0.82) * k), (c * k, (c + R * 0.14) * k)], fill=(v, v, v, 255))
    return im.resize((D, D), Image.LANCZOS)


def gauge_hub(S):
    k = 6
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for cx, cy in _gauge_centres(S):
        for r, v, o in ((6.2, 8, 0), (4.8, 34, -0.5), (3.0, 62, -1.1), (1.2, 150, -1.6)):
            d.ellipse([(cx - r + o) * k, (cy - r + o) * k, (cx + r + o) * k, (cy + r + o) * k], fill=(v, v, v + 2, 255))
    return shadow(im.resize((S, S), Image.LANCZOS), 1, 2, 1.4, 130)


# ---------------------------------------------------------------- odometer drums

def _drum_geom(S):
    w, h, g = round(DRUM_W * S / 438), round(DRUM_H * S / 438), round(DRUM_GAP * S / 438)
    x0 = round(S / 2 - (2 * w + g) / 2)
    y0 = round(S / 2 + S * DRUM_Y - h / 2)
    return x0, y0, w, h, g


def drum_glyphs(S):
    """One bitmap glyph per digit: the whole drum as seen through its window, neighbours rolling
    away above and below."""
    _, _, w, h, _ = _drum_geom(S)
    k = 4
    f = font("Outfit", h * 0.56 * k, wght=600)
    shade = []
    for y in range(h):
        u = (y + 0.5 - h / 2) / (h / 2)
        light = max(0.0, 1 - abs(u) ** 2.6 * 0.86) + 0.12 * math.exp(-((u + 0.38) / 0.16) ** 2)
        shade.append(light)
    imgs, rows = {}, []
    for n in range(10):
        big = Image.new("L", (w * k, h * k), 0)
        d = ImageDraw.Draw(big)
        for off in (-1, 0, 1):
            _text_at(d, w / 2, h / 2 + off * h * 0.57, str((n + off) % 10), f, 255, k)
        mask = big.resize((w, h), Image.LANCZOS)
        im = Image.new("RGBA", (w, h))
        px, mp = im.load(), mask.load()
        for y in range(h):
            L = shade[y]
            for x in range(w):
                edge = 1.0 - 0.28 * (abs(x + 0.5 - w / 2) / (w / 2)) ** 4
                a = mp[x, y] / 255
                col = (lerp(40, 246, a), lerp(40, 238, a), lerp(43, 214, a))
                px[x, y] = tuple(min(255, int(v * L * edge)) for v in col) + (255,)
        key = f"rdrum_{n}"
        imgs[key] = im
        rows.append(f'<Character name="{n}" resource="{key}" width="{w}" height="{h}"/>')
    return imgs, f'<BitmapFont name="rdrum">{"".join(rows)}</BitmapFont>', h


def drum_frame(S):
    """Bevelled chrome surround of the drum window, with its black throat."""
    x0, y0, w, h, g = _drum_geom(S)
    W = 2 * w + g
    k = 4
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))

    def rr(d, pad, fill, rad):
        d.rounded_rectangle([(x0 - pad) * k, (y0 - pad) * k, (x0 + W + pad) * k, (y0 + h + pad) * k], radius=rad * k, fill=fill)

    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    rr(ImageDraw.Draw(sh), 5, (0, 0, 0, 160), 8)
    im.alpha_composite(sh.transform(sh.size, Image.AFFINE, (1, 0, -2 * k, 0, 1, -3 * k)).filter(ImageFilter.GaussianBlur(2.4 * k)))
    grad = column(im.height, [(0, "#f6f7f9"), (0.3, "#aeb2b8"), (0.52, "#3a3c40"), (0.72, "#8d8880"), (1, "#e9e2d4")],
                  (y0 - 5) * k, (y0 + h + 5) * k).resize(im.size).convert("RGBA")
    m = Image.new("L", im.size, 0)
    rr(ImageDraw.Draw(m), 4.5, 255, 7.5)
    im.paste(grad, (0, 0), m)
    d = ImageDraw.Draw(im)
    rr(d, 2, (22, 22, 24, 255), 5)
    rr(d, 0.5, (4, 4, 5, 255), 3)
    d.rectangle([x0 * k, y0 * k, (x0 + W) * k, (y0 + h) * k], fill=(0, 0, 0, 0))
    d.rectangle([(x0 + w) * k, y0 * k, (x0 + w + g) * k, (y0 + h) * k], fill=(4, 4, 5, 255))
    return down(im, S)


def drum_xml(S, size):
    x0, y0, w, h, g = _drum_geom(S)
    out = []
    for i, expr in enumerate(("floor([DAY] / 10)", "[DAY] % 10")):
        out.append(text(x0 + i * (w + g), y0, w, h, "%d", [expr], size=size, family="rdrum", bitmap=True))
    return "".join(out)


# ---------------------------------------------------------------- hands, hub, glass

def needle_hand(S, L, base_w, tip_w, tail, tail_w):
    """Painted pressed-steel needle: two flanks either side of a raised spine."""
    c = S / 2
    k = 4
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(tip_w / 2, -L + tip_w), (base_w / 2, -L * 0.16), (tail_w / 2, 0), (tail_w / 2, tail)]
    for side, v in ((-1, 255), (1, 214)):
        poly = [(0, -L)] + [(side * x, y) for x, y in pts] + [(0, tail)]
        d.polygon([((c + x) * k, (c + y) * k) for x, y in poly], fill=(v, v, v, 255))
    return down(im, S), pts


def hub(S):
    """Domed black hub with a tiny chrome screw."""
    c = S / 2
    R = S * 0.047
    k = 4
    N = round(S * k)
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    px = im.load()
    lx, ly, lz = -0.5, -0.62, 0.6
    for y in range(int((c - R - 1) * k), int((c + R + 1) * k)):
        for x in range(int((c - R - 1) * k), int((c + R + 1) * k)):
            dx, dy = ((x + 0.5) / k - c) / R, ((y + 0.5) / k - c) / R
            q = dx * dx + dy * dy
            if q > 1:
                continue
            z = math.sqrt(1 - q)
            nz = z * 1.5
            n = math.sqrt(q + nz * nz)
            lam = max(0.0, (dx * lx + dy * ly + nz * lz) / n)
            spec = max(0.0, 2 * lam * nz / n - lz) ** 18
            rim = 0.20 * max(0.0, (dx + dy) / 1.41) * smooth(0.55, 1.0, q)
            v = 9 + 38 * lam ** 2 + 205 * spec + 200 * rim
            px[x, y] = (int(min(255, v)), int(min(255, v)), int(min(255, v * 1.04)), 255)
    d = ImageDraw.Draw(im)
    for r, v, o in ((4.6, 40, 0), (3.6, 150, -0.2), (2.4, 215, -0.6), (1.0, 250, -1.1)):
        d.ellipse([(c - r + o) * k, (c - r + o) * k, (c + r + o) * k, (c + r + o) * k], fill=(v, v, v, 255))
    d.line([(c - 2.2) * k, (c + 1.6) * k, (c + 1.6) * k, (c - 2.2) * k], fill=(50, 52, 56, 255), width=round(1.1 * k))
    return shadow(im.resize((S, S), Image.LANCZOS), 2, 3, 2.6, 165)


def glass(S):
    """Domed crystal: a soft curved window reflection upper left, a faint return lower right."""
    c = S / 2
    R = S * DIAL
    out = Image.new("RGBA", (S, S))
    px = out.load()
    for y in range(S):
        for x in range(S):
            dx, dy = (x + 0.5 - c) / R, (y + 0.5 - c) / R
            r = math.hypot(dx, dy)
            if r > 1:
                continue
            ang = math.atan2(dy, dx)
            d2 = math.hypot(dx - 0.17, dy - 0.21)
            a1 = 0.17 * smooth(0.86, 1.16, d2) * (1 - smooth(0.93, 0.975, r)) * max(0.0, math.cos(ang + 2.25)) ** 2
            a2 = 0.09 * math.exp(-((r - 0.945) / 0.016) ** 2) * max(0.0, math.cos(ang - 0.85)) ** 6
            a = a1 + a2
            if a > 0.003:
                px[x, y] = (255, 250, 238, int(255 * a))
    return out


# ---------------------------------------------------------------- always-on

def night_print(S):
    """The printed numerals and hour marks alone (white, tinted with the always-on ink)."""
    c = S / 2
    k = 4
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = font("Outfit", S * 0.096 * k, wght=520)
    for h in range(1, 13):
        x, y = polar(c, c, S * 0.320, h * 30)
        _text_at(d, x, y, str(h), f, (255, 255, 255, 255), k)
    for h in range(12):
        x0, y0 = polar(c, c, S * 0.382, h * 30)
        x1, y1 = polar(c, c, S * 0.412, h * 30)
        d.line([x0 * k, y0 * k, x1 * k, y1 * k], fill=(255, 255, 255, 255), width=round(3.4 * k))
    return down(im, S)


def _window_light(S, chrome, cx, cy, gain, back):
    """Chrome with the lamp off: only what the upper-left window still catches, with a faint return
    lower right, falling smoothly to black everywhere else."""
    out = chrome.copy()
    px = out.load()
    rnd = random.Random(12)
    x0, y0, x1, y1 = chrome.getchannel("A").getbbox()
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b, a = px[x, y]
            if not a:
                continue
            ang = math.atan2(y + 0.5 - cy(x, y), x + 0.5 - cx(x, y))
            w = max(0.0, math.cos(ang + 2.25)) ** 3.4 + back * max(0.0, math.cos(ang - 0.9)) ** 6
            n = rnd.random()
            col = []
            for v in (r, g, b):
                t = v / 255
                col.append(max(0, int(255 * gain * w * t ** 1.5 - 5 + n)))
            px[x, y] = (col[0], col[1], col[2], a)
    return out


def night_bezel(S, lit):
    c = S / 2
    return _window_light(S, lit, lambda x, y: c, lambda x, y: c, 0.44, 0.24)


def night_gauges(S):
    """The two instruments at rest: the upper-left glint of each chrome ring and its scale marks,
    without needles, figures or legends."""
    cs = _gauge_centres(S)
    near = lambda x: cs[0] if x < S / 2 else cs[1]
    out = _window_light(S, gauge_bezels(S), lambda x, y: near(x)[0], lambda x, y: near(x)[1], 0.85, 0.7)
    k = 4
    R = S * G_R
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for (cx, cy), n in zip(cs, (4, 4)):
        for i in range(n + 1):
            a = _gauge_angle(i / n)
            x0, y0 = polar(cx, cy, R * (0.66 if i % 2 == 0 else 0.74), a)
            x1, y1 = polar(cx, cy, R * 0.90, a)
            col = (170, 48, 34, 255) if cx < S / 2 and i == 0 else (128, 120, 100, 255)
            d.line([x0 * k, y0 * k, x1 * k, y1 * k], fill=col, width=round(2.6 * k))
    out.alpha_composite(down(im, S))
    return out


def night_sheen(S):
    """A breath of lacquer under the lamp, upper left (white, tinted with the dial's colour)."""
    c = S / 2
    R = S * DIAL
    rnd = random.Random(5)

    def f(x, y):
        dx, dy = (x - c) / R, (y - c) / R
        d = math.hypot(dx + 0.45, dy + 0.52)
        v = max(0.0, 1 - d / 0.66) ** 1.5 * 80 * (1 - smooth(0.8, 1.0, math.hypot(dx, dy)))
        v = max(0.0, v - 4 + rnd.random())
        return (v, v, v)
    return field(S, f, dither=0.0).convert("RGBA")


def build(S):
    R = S * G_R
    imgs = {"dial": dial(S), "light": backlight(S), "bezel": bezel(S), "print": print_dial(S),
            "gface": gauge_face(S), "gbez": gauge_bezels(S), "gprint": gauge_print(S), "gred": gauge_redzone(S),
            "gneedle": gauge_needle(S), "ghub": gauge_hub(S), "frame": drum_frame(S), "hub": hub(S), "glass": glass(S)}
    drum_imgs, bf, dh = drum_glyphs(S)
    imgs.update(drum_imgs)
    HL, ML = S * 0.245, S * 0.398
    imgs["hour"], _ = needle_hand(S, HL, S * 0.040, S * 0.012, S * 0.070, S * 0.020)
    imgs["minute"], _ = needle_hand(S, ML, S * 0.029, S * 0.008, S * 0.085, S * 0.017)
    imgs["hour_sh"] = silhouette_shadow(imgs["hour"], 2.6, 135)
    imgs["minute_sh"] = silhouette_shadow(imgs["minute"], 2.4, 125)
    imgs["aod"] = night_print(S)
    imgs["aod_sheen"] = night_sheen(S)
    imgs["aod_bezel"] = night_bezel(S, imgs["bezel"])
    imgs["aod_gauges"] = night_gauges(S)
    imgs["aod_hub"] = mul(imgs["hub"], (210, 210, 210))
    for key in ("hour", "minute"):
        imgs[key + "_cut"] = silhouette_shadow(imgs[key].filter(ImageFilter.MaxFilter(5)), 2.0, 255)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    fuel = "0 - 62 + 1.24 * clamp([BATTERY_PERCENT], 0, 100)"
    steps = "0 - 62 + 124 * clamp([STEP_COUNT] / 10000, 0, 1)"
    nd = imgs["gneedle"].width
    needles = []
    for (cx, cy), expr in zip(_gauge_centres(S), (fuel, steps)):
        tr = f'<Transform target="angle" value="{xml_escape(expr)}"/>'
        sh = part_image("gneedle", cx - nd / 2 + 1, cy - nd / 2 + 2, nd, nd, inner=tr, alpha=120)
        needles.append(sh.replace("<PartImage ", '<PartImage tintColor="#ff000000" ', 1))
        needles.append(tinted(part_image("gneedle", cx - nd / 2, cy - nd / 2, nd, nd, inner=tr), 3))

    c = round(S / 2)

    def second(col, dx=0, dy=0, w=1.8):
        L, tail = S * 0.405, S * 0.105
        parts = (f'<Line startX="{c}" startY="{c}" endX="{c}" endY="{round(c - L)}"><Stroke color="{col}" thickness="{w:g}" cap="ROUND"/></Line>'
                 f'<Line startX="{c}" startY="{c}" endX="{c}" endY="{round(c + tail * 0.55)}"><Stroke color="{col}" thickness="{w + 0.6:g}" cap="ROUND"/></Line>'
                 f'<Line startX="{c}" startY="{round(c + tail * 0.58)}" endX="{c}" endY="{round(c + tail)}"><Stroke color="{col}" thickness="{w + 5:g}" cap="ROUND"/></Line>')
        return f'<PartDraw x="{dx}" y="{dy}" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}{parts}</PartDraw>'

    pin = (f'<PartDraw x="0" y="0" width="{S}" height="{S}"><Ellipse x="{c - 2}" y="{c - 2}" width="4" height="4">'
           f'<Fill color="{cfg(3)}"/></Ellipse></PartDraw>')

    night_date = drum_xml(S, dh).replace('alpha="255"', 'alpha="185"')
    configs, strings = theme_config(THEMES, label="Dial")
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("dial", S), 0),
            full_image("light", S),
            tinted(full_image("print", S), 1),
            tinted(full_image("gface", S), 0),
            full_image("gbez", S),
            tinted(full_image("gprint", S), 1),
            tinted(full_image("gred", S), 3),
            *needles,
            full_image("ghub", S),
            drum_xml(S, dh),
            full_image("frame", S),
            shadow_part("hour_sh", S, hour_expr, 3, 4),
            tinted(rotating("hour", S, hour_expr), 2),
            shadow_part("minute_sh", S, min_expr, 4, 6),
            tinted(rotating("minute", S, min_expr), 2),
            full_image("hub", S),
            second(argb("#000000", 80), 4, 7, 2.2),
            second(cfg(3)),
            pin,
            full_image("bezel", S),
            full_image("glass", S),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("aod_sheen", S), 5),
            full_image("aod_bezel", S),
            full_image("aod_gauges", S),
            tinted(part_image("aod", 0, 0, S, S, alpha=150), 4),
            night_date,
            part_image("frame", 0, 0, S, S, alpha=105),
            rotating("hour_cut", S, hour_expr),
            tinted(rotating("hour", S, hour_expr), 4),
            rotating("minute_cut", S, min_expr),
            tinted(rotating("minute", S, min_expr), 4),
            full_image("aod_hub", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "bitmap_fonts": bf, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("roadster", S, "10:08:32", spec=spec).convert("RGB")
    return spec
