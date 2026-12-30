"""Moonphase: a night-sky dress watch. A deep midnight (or aventurine) dial strewn with stars,
applied gold faceted indices, gold dauphine hands, a hair-thin gold seconds hand, a quiet date
at three, and a recessed round aperture at six showing the moon. The moon is a real lit sphere:
30 pre-rendered phases, picked from the calendar date by MOON_AGE (days since a known new moon,
modulo the 29.53-day mean month), so it stays within about a day of the real moon through 2099."""
from faces.lib import *
from faces.lib import _col
from faces.guilloche import (smooth, shadow, silhouette_shadow, facet_hand, metal_cap, hair_track,
                             tinted, mul, shadow_part, shadow_second, second_hand, night_hand)

NAME = "Moonphase"
CLOCK = "ANALOG"

THEMES = [
    ("Midnight", ["#1b3478"]),
    ("Aventurine", ["#18694a"]),
    ("Graphite", ["#4a4e62"]),
]

GOLD_LIT = [(0, "#fff2c2"), (0.4, "#ecc977"), (1, "#c49a46")]
GOLD_SHADE = [(0, "#b58c3a"), (0.5, "#8b6624"), (1, "#5a4116")]
GOLD_BAT = [(0, "#6c4f1c"), (0.45, "#d6b05c"), (1, "#fff3c6")]

LIGHT = (-0.5, -0.62, 0.6)

PHASES = 30
# Julian day number from the calendar (Gregorian, 1901-2099) minus the new moon of 6 January 2000, in lunations
_LUN = ("((367 * [YEAR] - floor(7 * ([YEAR] + floor(([MONTH] + 9) / 12)) / 4) + floor(275 * [MONTH] / 9) + [DAY]"
        " - 730536.26) / 29.530588)")
MOON_AGE = f"(({_LUN} - floor({_LUN})) * {PHASES})"


def phase_alpha(i):
    """Opaque while the moon's age rounds to sprite i."""
    if i == 0:
        return f"({MOON_AGE} < 0.5 || {MOON_AGE} >= {PHASES - 0.5}) ? 255 : 0"
    return f"({MOON_AGE} >= {i - 0.5} && {MOON_AGE} < {i + 0.5}) ? 255 : 0"


def win_centre(S):
    return S / 2, S / 2 + S * 0.268


WIN_R = 41
MOON_R = 29
DATE_BOX = (0.385, 38, 30)


# ------------------------------------------------------------------------------------- the dial

def sky(S):
    """Greyscale night sky: a lighter heart falling to near-black at the rim, with a fine grain."""
    c = S / 2
    rnd = random.Random(21)

    def f(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy) / c
        v = 1.0 - 0.80 * smooth(0.0, 1.0, r) ** 1.15
        v += 0.10 * math.exp(-((dx + 0.35 * c) ** 2 + (dy + 0.4 * c) ** 2) / (2 * (0.5 * c) ** 2))  # a faint glow upper left
        v += (rnd.random() - 0.5) * 0.045
        g = 255 * max(0.0, min(1.0, v))
        return (g, g, g)
    return field(S, f, dither=0.0)


def stars(S):
    c = S / 2
    rnd = random.Random(99)
    wx, wy = win_centre(S)
    dbx = c + S * DATE_BOX[0]
    im, d = canvas(S)

    def clear(x, y):
        if math.hypot(x - c, y - c) > 0.955 * c:
            return False
        if math.hypot(x - wx, y - wy) < WIN_R + 8:
            return False
        if abs(x - dbx) < DATE_BOX[1] / 2 + 6 and abs(y - c) < DATE_BOX[2] / 2 + 6:
            return False
        return True
    n = 0
    big = []
    while n < 230:
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        if not clear(x, y):
            continue
        n += 1
        t = rnd.random()
        a = int(70 + 150 * rnd.random() ** 1.7)
        tint_ = (255, 250, 238) if rnd.random() < 0.7 else (214, 228, 255)
        rr = 0.55 + 0.35 * rnd.random() if t < 0.8 else 0.9 + 0.6 * rnd.random()
        if t > 0.975:
            big.append((x, y))
        d.ellipse([(x - rr) * SS, (y - rr) * SS, (x + rr) * SS, (y + rr) * SS], fill=tint_ + (a,))
    out = down(im, S)
    # a handful of four-point sparkles with a halo
    sp, sd = canvas(S)
    for x, y in big[:7] + [(c - 0.55 * c, c - 0.28 * c), (c + 0.3 * c, c - 0.62 * c), (c - 0.28 * c, c + 0.5 * c)]:
        if not clear(x, y):
            continue
        L = 5.5
        for (x0, y0, x1, y1) in ((x - L, y, x + L, y), (x, y - L, x, y + L)):
            sd.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(255, 252, 240, 190), width=int(0.8 * SS))
        sd.ellipse([(x - 1.1) * SS, (y - 1.1) * SS, (x + 1.1) * SS, (y + 1.1) * SS], fill=(255, 255, 255, 255))
    sp = down(sp, S)
    halo = sp.filter(ImageFilter.GaussianBlur(2.2))
    halo.putalpha(halo.getchannel("A").point(lambda v: min(255, v * 2)))
    out.alpha_composite(halo)
    out.alpha_composite(sp)
    return out


# ------------------------------------------------------------------------------------ moon window

def _moon_surface(R, k):
    """Per-pixel unit-sphere data for the moon (computed once, lit per phase)."""
    N = int(2 * (R + 2) * k)
    cc = N / 2
    Rk = R * k
    cells = []
    for y in range(N):
        for x in range(N):
            dx, dy = (x + 0.5 - cc) / Rk, (y + 0.5 - cc) / Rk
            dd = dx * dx + dy * dy
            if dd >= 1.0 + 2.2 / Rk:
                continue
            a = max(0.0, min(1.0, (1 - math.sqrt(dd)) * Rk + 0.5))
            z = math.sqrt(max(0.0, 1 - min(1.0, dd)))
            # albedo: maria (dark patches) and a few craters
            m = fbm3(dx * 1.7 + 4.1, dy * 1.7 + 1.3, z * 1.7 + 7.7, 4, 3)
            mare = smooth(0.46, 0.58, m)
            fine = fbm3(dx * 7 + 2, dy * 7 + 9, z * 7 + 5, 3, 8)
            alb = 0.98 - 0.42 * mare - 0.10 * (fine - 0.5)
            for cx_, cy_, cr_, dk in ((-0.30, -0.42, 0.16, 0.16), (0.40, 0.28, 0.12, 0.14), (-0.45, 0.30, 0.10, 0.12), (0.12, -0.12, 0.09, 0.1)):
                dc = math.hypot(dx - cx_, dy - cy_) / cr_
                if dc < 1.25:
                    alb -= dk * smooth(1.05, 0.2, dc) * 0.8
                    alb += 0.09 * math.exp(-((dc - 1.0) / 0.16) ** 2)
            cells.append((x, y, dx, dy, z, max(0.15, alb), a))
    return N, cells


def moon_phases(R=MOON_R, k=3):
    """PHASES RGBA moon sprites: 0 is new, PHASES / 2 is full, lit as a sphere by a sun that circles it."""
    N, cells = _moon_surface(R, k)
    sprites = {}
    for day in range(PHASES):
        f = day / PHASES
        lx, lz = math.sin(2 * math.pi * f), -math.cos(2 * math.pi * f)
        im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        px = im.load()
        for x, y, nx, ny, nz, alb, a in cells:
            ndl = nx * lx + nz * lz
            lit = smooth(-0.04, 0.22, ndl)
            limb = 0.55 + 0.45 * nz ** 0.6
            v = (0.045 + 0.955 * lit) * limb * alb
            r = 247 * v + 17 * (1 - lit)
            g = 236 * v + 28 * (1 - lit)
            b = 208 * v + 60 * (1 - lit)
            # warm highlight on the lit limb
            px[x, y] = (int(min(255, r)), int(min(255, g)), int(min(255, b)), int(255 * a))
        out = im.convert("RGBa").resize((N // k, N // k), Image.LANCZOS).convert("RGBA")
        sprites[day] = out
    return sprites


def window_sky(S):
    """The night inside the aperture: deep blue, a few stars, a halo where the moon sits."""
    wx, wy = win_centre(S)
    k = SS
    N = S * k
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    R = WIN_R
    px = im.load()
    for y in range(int((wy - R - 2) * k), int((wy + R + 2) * k)):
        for x in range(int((wx - R - 2) * k), int((wx + R + 2) * k)):
            dx, dy = (x + 0.5) / k - wx, (y + 0.5) / k - wy
            r = math.hypot(dx, dy)
            if r > R + 0.5:
                continue
            t = r / R
            col = ramp([(0, "#16275f"), (0.55, "#0c1a45"), (1, "#050b25")], t)
            halo = math.exp(-((r / 30.0) ** 2) * 1.6) * 0.5
            col = tuple(v + (e - v) * halo for v, e in zip(col, (84, 110, 190)))
            px[x, y] = tuple(int(v) for v in col) + (255,)
    rnd = random.Random(4)
    for _ in range(26):
        a_ = rnd.uniform(0, 2 * math.pi)
        rr = math.sqrt(rnd.uniform(0.28, 0.9)) * (R - 3)
        if rr < MOON_R + 4:
            continue
        x, y = wx + rr * math.cos(a_), wy + rr * math.sin(a_)
        s = 0.5 + 0.5 * rnd.random()
        al = int(130 + 120 * rnd.random())
        d.ellipse([(x - s) * k, (y - s) * k, (x + s) * k, (y + s) * k], fill=(255, 250, 238, al))
    return down(im, S)


def window_overlay(S):
    """Aperture furniture above the moon: inner shadow from the upper-left lip, a hairline glass
    reflection, and a polished gold ring with a drop shadow."""
    wx, wy = win_centre(S)
    k = SS
    N = S * k
    R = WIN_R
    M = Image.new("L", (N, N), 0)
    ImageDraw.Draw(M).ellipse([(wx - R) * k, (wy - R) * k, (wx + R) * k, (wy + R) * k], fill=255)
    M2 = Image.new("L", (N, N), 0)
    ImageDraw.Draw(M2).ellipse([(wx - R + 4) * k, (wy - R + 5.2) * k, (wx + R + 4) * k, (wy + R + 5.2) * k], fill=255)
    inner = ImageChops.subtract(M, M2).filter(ImageFilter.GaussianBlur(3.0 * k))
    inner = ImageChops.multiply(inner, M).point(lambda v: min(255, v * 2))
    out = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    sh = Image.new("RGBA", (N, N), (0, 0, 8, 0))
    sh.putalpha(inner.point(lambda v: int(v * 0.72)))
    out.alpha_composite(sh)
    # glass: a soft crescent of reflected light in the upper-left of the aperture
    g = Image.new("L", (N, N), 0)
    ImageDraw.Draw(g).ellipse([(wx - R + 3) * k, (wy - R + 3) * k, (wx + R - 3) * k, (wy + R - 3) * k], fill=255)
    g2 = Image.new("L", (N, N), 0)
    ImageDraw.Draw(g2).ellipse([(wx - R + 8) * k, (wy - R + 9) * k, (wx + R + 6) * k, (wy + R + 7) * k], fill=255)
    gl = ImageChops.subtract(g, g2).filter(ImageFilter.GaussianBlur(1.6 * k))
    glass = Image.new("RGBA", (N, N), (255, 255, 255, 0))
    glass.putalpha(gl.point(lambda v: int(v * 0.30)))
    out.alpha_composite(glass)
    # gold ring: lit upper-left, dark lower-right
    ring = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    rs = [(0, "#6c4f1c"), (0.5, "#d6b05c"), (1, "#fff3c6")]
    steps = 90
    rd = ImageDraw.Draw(ring)
    Ro, Ri = R + 4.2, R - 0.2
    for i in range(steps):
        a0, a1 = 360 * i / steps, 360 * (i + 1) / steps + 0.7
        mid = math.radians((a0 + a1) / 2 - 90)
        lam = 0.5 + 0.5 * math.cos(mid - math.radians(-135))  # 1 towards the upper-left
        col = tuple(int(v) for v in ramp(rs, lam ** 1.1))
        rd.pieslice([(wx - Ro) * k, (wy - Ro) * k, (wx + Ro) * k, (wy + Ro) * k], a0 - 90, a1 - 90, fill=col + (255,))
    rd.ellipse([(wx - Ri) * k, (wy - Ri) * k, (wx + Ri) * k, (wy + Ri) * k], fill=(0, 0, 0, 0))
    # a polished chamfer: a bright hairline on the outer edge and a dark one inside
    rd.ellipse([(wx - Ro + 0.5) * k, (wy - Ro + 0.5) * k, (wx + Ro - 0.5) * k, (wy + Ro - 0.5) * k], outline=(255, 244, 205, 150), width=int(0.7 * k))
    rd.ellipse([(wx - Ri - 0.4) * k, (wy - Ri - 0.4) * k, (wx + Ri + 0.4) * k, (wy + Ri + 0.4) * k], outline=(40, 26, 6, 200), width=int(0.8 * k))
    ring = down(ring, S)
    out = down(out, S)
    out.alpha_composite(shadow(ring, 1, 2, 2.0, 150))
    return out


# ------------------------------------------------------------------------------------- indices

def _facet(normal_xy, tilt=0.75):
    n = (normal_xy[0] * tilt, normal_xy[1] * tilt, math.sqrt(1 - tilt * tilt))
    ll = math.sqrt(sum(v * v for v in LIGHT))
    dot = sum(a * b for a, b in zip(n, LIGHT)) / ll
    return max(0.0, min(1.0, 0.5 + 0.62 * dot))


def _gold(b):
    return tuple(int(v) for v in ramp(GOLD_BAT, b)) + (255,)


def _baton(d, S, ang, r0, r1, w, off=0.0):
    c = S / 2
    rad = math.radians(ang)
    ux, uy = math.sin(rad), -math.cos(rad)
    px, py = -uy, ux
    cx, cy = c + px * off, c + py * off
    A0 = (cx + ux * r0, cy + uy * r0)
    A1 = (cx + ux * r1, cy + uy * r1)
    L0 = (A0[0] + px * w / 2, A0[1] + py * w / 2)
    L1 = (A1[0] + px * w / 2, A1[1] + py * w / 2)
    R0 = (A0[0] - px * w / 2, A0[1] - py * w / 2)
    R1 = (A1[0] - px * w / 2, A1[1] - py * w / 2)

    def P(*pts):
        return [(x * SS, y * SS) for x, y in pts]
    d.polygon(P(L0, L1, A1, A0), fill=_gold(_facet((px, py))))
    d.polygon(P(A0, A1, R1, R0), fill=_gold(_facet((-px, -py))))
    lit_left = _facet((px, py)) > _facet((-px, -py))
    e0, e1 = (L0, L1) if lit_left else (R0, R1)
    d.line(P(e0, e1), fill=(255, 250, 225, 255), width=max(1, int(0.9 * SS)))
    d.line(P(L1, R1), fill=(255, 244, 205, 235), width=max(1, int(0.8 * SS)))


def indices(S):
    c = S / 2
    lay, d = canvas(S)
    for h in range(12):
        if h == 3:
            continue  # the date
        if h == 0:
            for off in (-0.0165 * S, 0.0165 * S):
                _baton(d, S, 0, S * 0.385, S * 0.452, S * 0.0105, off)
        elif h % 3 == 0:
            _baton(d, S, h * 30, S * 0.375, S * 0.452, S * 0.0135)
        else:
            _baton(d, S, h * 30, S * 0.395, S * 0.452, S * 0.0105)
    out = shadow(down(lay, S), 1, 2, 1.8, 150)
    return out


def date_frame(S):
    c = S / 2
    cx = c + S * DATE_BOX[0]
    w, h = DATE_BOX[1], DATE_BOX[2]
    im, d = canvas(S)
    x0, y0, x1, y1 = cx - w / 2 + 3, c - h / 2 + 3, cx + w / 2 - 3, c + h / 2 - 3
    d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], radius=3 * SS, outline=(214, 180, 104, 150), width=int(0.9 * SS))
    d.line([(x0 + 3) * SS, (y1 + 0.7) * SS, (x1 - 3) * SS, (y1 + 0.7) * SS], fill=(255, 240, 190, 70), width=int(0.8 * SS))
    return down(im, S)


def gold_track(S):
    t = hair_track(S, S * 0.4895, S * 0.4745, five_in=S * 0.4615, five_w=1.2, minute_w=0.65, ring=True)
    return mul(t, (214, 182, 112)).point(lambda v: v) if False else _gold_tint(t)


def _gold_tint(im):
    out = mul(im, (222, 188, 118))
    a = out.getchannel("A").point(lambda v: v * 150 // 255)
    out.putalpha(a)
    return out


def cap(S):
    return metal_cap(S, S * 0.0215, [(0, "#8a6620"), (0.5, "#e8c473"), (1, "#fff6d2")], rim="#4a3410")


# ---------------------------------------------------------------------------------------- hands

def dauphine(S, L, w, tail, shoulder=0.2):
    seg = [(L, 0.35), (L * 0.6, w * 0.30), (L * shoulder, w / 2), (L * 0.06, w * 0.34), (-tail, w * 0.2)]
    img = facet_hand(S, [seg], GOLD_LIT, GOLD_SHADE, edge_lit="#fff8dc", edge_dark="#4a3410", ridge="#fff2c0")
    return down(img, S), [seg]


# ------------------------------------------------------------------------------------- always-on

def night_sky(S):
    """A breath of the dial by night (greyscale, tinted live with the dial colour): a soft glow round the moon
    and a weaker, slanting band above the hands, falling to true black."""
    c = S / 2
    wx, wy = win_centre(S)
    rnd = random.Random(12)

    def f(x, y):
        near = 215 * math.exp(-(((x - wx) ** 2 + (y - wy) ** 2) / 62.0 ** 2) ** 1.5)
        u, v = (x - 0.86 * c) + (y - 0.80 * c), (x - 0.86 * c) - (y - 0.80 * c)  # a slanting river of sky
        far = 108 * math.exp(-(u / (0.82 * c)) ** 2 - (v / (0.42 * c)) ** 2)
        g = max(near, far) + (rnd.random() - 0.5) * 7
        g = max(0.0, g - 42) * 1.4
        return (g, g, g)
    return field(S, f, dither=0.0)


def night_stars(S):
    """A few of the stars: small warm and cool points, two of them four-point sparkles."""
    c = S / 2
    im, d = canvas(S)

    def dot(x, y, r, col):
        d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=col)
    for i, (fx, fy) in enumerate(((-0.62, -0.30), (-0.34, -0.55), (0.28, -0.62), (0.58, -0.22), (-0.50, 0.34), (0.55, 0.30),
                                  (-0.22, -0.24), (0.20, -0.36), (-0.72, 0.12), (0.34, 0.66), (-0.36, 0.68), (0.66, -0.46))):
        dot(c + fx * c, c + fy * c, 1.3 if i % 3 else 1.6, (150, 146, 136, 255) if i % 2 else (124, 140, 176, 255))
    for fx, fy in ((-0.46, -0.36), (0.44, 0.19)):
        x, y = c + fx * c, c + fy * c
        for x0, y0, x1, y1 in ((x - 6, y, x + 6, y), (x, y - 6, x, y + 6)):
            d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(160, 154, 140, 255), width=SS)
        dot(x, y, 1.6, (214, 208, 192, 255))
    return down(im, S)


def night_window(S):
    """The aperture by night: its own blue sky and stars round the moon."""
    return lights_down(window_sky(S), level=0.85, black=0.02)


def night_moon(sprite):
    """The same lit sphere, a step under the hands; the unlit side stays a faint earthshine."""
    return lights_down(sprite, level=0.94, black=0.01, sat=1.0)


def preview_img(S, imgs, theme, hh=10, mm=8, ss=32):
    out = mul(imgs["sky"], hexrgb(theme[1][0]))
    out.alpha_composite(imgs["stars"])
    out.alpha_composite(imgs["wsky"])
    out.alpha_composite(imgs["moon_6"])
    out.alpha_composite(imgs["wover"])
    out.alpha_composite(imgs["track"])
    out.alpha_composite(imgs["indices"])
    out.alpha_composite(imgs["dframe"])
    f = ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", 20) if Path("/System/Library/Fonts/SFNS.ttf").exists() else ImageFont.load_default(20)
    ImageDraw.Draw(out).text((S / 2 + S * DATE_BOX[0], S / 2), "6", font=f, fill=(222, 196, 130), anchor="mm")
    for key, ang in (("hour_sh", (hh % 12 + mm / 60) * 30), ("minute_sh", (mm + ss / 60) * 6)):
        out.alpha_composite(imgs[key].rotate(-ang, resample=Image.BICUBIC, center=(S / 2, S / 2)), (2, 3))
    for key, ang in (("hour", (hh % 12 + mm / 60) * 30), ("minute", (mm + ss / 60) * 6)):
        out.alpha_composite(imgs[key].rotate(-ang, resample=Image.BICUBIC, center=(S / 2, S / 2)))
    out.alpha_composite(imgs["cap"])
    return out.convert("RGB")


def build(S):
    c = S / 2
    wx, wy = win_centre(S)
    imgs = {"sky": sky(S), "stars": stars(S), "wsky": window_sky(S), "wover": window_overlay(S),
            "track": gold_track(S), "indices": indices(S), "dframe": date_frame(S), "cap": cap(S)}
    sprites = moon_phases()
    sw = sprites[1].width
    for day, sp in sprites.items():
        imgs[f"moon_{day}"] = sp
    # preview helper wants a full-canvas moon; place day 6 once
    full = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    full.alpha_composite(sprites[6], (round(wx - sw / 2), round(wy - sw / 2)))
    imgs_for_preview = dict(imgs)
    imgs_for_preview["moon_6"] = full
    hour, hsegs = dauphine(S, S * 0.27, S * 0.040, S * 0.05, shoulder=0.2)
    minute, msegs = dauphine(S, S * 0.415, S * 0.029, S * 0.06, shoulder=0.16)
    imgs["hour"], imgs["minute"] = hour, minute
    imgs["hour_sh"] = silhouette_shadow(hour, 2.4, 130)
    imgs["minute_sh"] = silhouette_shadow(minute, 2.2, 130)
    imgs_for_preview.update({k: imgs[k] for k in ("hour", "minute", "hour_sh", "minute_sh")})

    # always-on: the same dial with the lights down: the real moon glowing in its gold ring, a breath of sky,
    # the gold indices and solid gold hands
    imgs["aod_sky"], imgs["aod_stars"] = night_sky(S), night_stars(S)
    imgs["aod_wsky"] = night_window(S)
    imgs["aod_wring"] = lights_down(imgs["wover"], level=0.86, black=0.2)
    imgs["aod_indices"] = lights_down(imgs["indices"], level=0.84, black=0.12)
    imgs["hour_aod"] = night_hand(hour, lo=82, hi=222)
    imgs["minute_aod"] = night_hand(minute, lo=82, hi=222)
    imgs["cap_aod"] = night_hand(imgs["cap"], halo=0)
    for day, sp in sprites.items():
        imgs[f"moon_dim_{day}"] = night_moon(sp)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    configs, strings = theme_config(THEMES, label="Dial")
    dbx, dby = c + S * DATE_BOX[0], c
    date = text(dbx - DATE_BOX[1] / 2, dby - DATE_BOX[2] / 2, DATE_BOX[1], DATE_BOX[2], "%s", ["[DAY]"], size=20, color="#e0c47e", weight="MEDIUM")
    moons = [part_image(f"moon_{i}", wx - sw / 2, wy - sw / 2, sw, sw,
                        inner=f'<Transform target="alpha" value="{xml_escape(phase_alpha(i))}"/>')
             for i in range(PHASES)]
    sec_len, sec_tail = S * 0.452, S * 0.105
    dim_moons = [m_.replace(f'"moon_{i}"', f'"moon_dim_{i}"') for i, m_ in enumerate(moons)]
    dim_date = text(dbx - DATE_BOX[1] / 2, dby - DATE_BOX[2] / 2, DATE_BOX[1], DATE_BOX[2], "%s", ["[DAY]"], size=20, color="#96815a", weight="MEDIUM")
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("sky", S), 0),
            full_image("stars", S),
            full_image("wsky", S),
        ] + moons + [
            full_image("wover", S),
            full_image("track", S),
            full_image("indices", S),
            full_image("dframe", S),
            date,
            shadow_part("hour_sh", S, hour_expr),
            shadow_part("minute_sh", S, min_expr),
            rotating("hour", S, hour_expr),
            rotating("minute", S, min_expr),
            shadow_second(S, sec_len, sec_tail, pin=(S * 0.0095, S * 0.075)),
            second_hand(S, sec_len, sec_tail, "#e6c273", width=1.1, cw=(S * 0.0085, S * 0.075)),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("aod_sky", S), 0),
            full_image("aod_stars", S),
            full_image("aod_wsky", S),
        ] + dim_moons + [
            full_image("aod_wring", S),
            full_image("aod_indices", S),
            dim_date,
            hands(S, "hour_aod", "minute_aod"),
            full_image("cap_aod", S),
        ], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "preview": preview_img(S, imgs_for_preview, THEMES[0]), "configs": configs, "strings": strings}
