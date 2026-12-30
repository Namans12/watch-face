"""Meteorite: a Widmanstaetten dial. Procedural crystal grains, each etched with three families
of metallic lamellae (kamacite bands split by dark taenite seams), interleaved in angular
patches; every band carries its own sheen and catches the light according to its direction.
Slim polished dauphine hands, faceted applied batons, no numerals."""
from faces.lib import *
from faces.lib import _col
from faces.guilloche import night_hand, shadow_part, silhouette_shadow

NAME = "Meteorite"
CLOCK = "ANALOG"

# dial tint, metal (batons / hands / cap), seconds hand, printed track
THEMES = [
    ("Steel", ["#e1e7f0", "#f3f5f9", "#e6ebf2", "#b8c0cc"]),
    ("Graphite", ["#a9afb8", "#e9edf3", "#d9dee6", "#9aa2ae"]),
    ("Bronze", ["#ecc79b", "#f6dcaa", "#f2d49a", "#c9a574"]),
]

LIGHT = (-0.5, -0.62, 0.6)


def _smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


class Noise2:
    """Tileless smooth value noise from a random lattice (returns -1..1)."""

    def __init__(self, seed, n=64):
        rnd = random.Random(seed)
        self.n = n
        self.t = [[rnd.uniform(-1, 1) for _ in range(n)] for _ in range(n)]

    def __call__(self, x, y):
        n = self.n
        i, j = math.floor(x), math.floor(y)
        fx, fy = x - i, y - j
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        t = self.t
        a, b = t[j % n][i % n], t[j % n][(i + 1) % n]
        c, d = t[(j + 1) % n][i % n], t[(j + 1) % n][(i + 1) % n]
        return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy


def _hash(i, j, k):
    n = (i * 374761393 + j * 668265263 + k * 2147483647) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def meteorite(S):
    """Greyscale Widmanstaetten texture. Supersampled 1.5x then reduced for clean band edges.
    Per crystal grain three families of lamellae at 60 degrees; each family is present in
    irregular patches (so plates interleave), carries thin dark taenite seams and a per-band
    brightness that also shifts with direction relative to the light."""
    k = 1.5
    N = int(S * k)
    c = N / 2
    rnd = random.Random(11)
    nz_w1, nz_w2 = Noise2(1), Noise2(2)
    nz_p = [Noise2(30 + i) for i in range(3)]
    nz_len, nz_gr = Noise2(4), Noise2(5)
    seeds = []
    for _ in range(10):
        seeds.append((rnd.uniform(-0.05, 1.05) * N, rnd.uniform(-0.05, 1.05) * N, rnd.uniform(0, math.pi),
                      rnd.uniform(3.6, 6.4) * k, rnd.uniform(0.82, 1.15)))
    fam = [0.0, math.radians(60), math.radians(120)]
    LX, LY = 0.30 * N, 0.22 * N
    im = Image.new("L", (N, N))
    px = im.load()
    for y in range(N):
        for x in range(N):
            wx = x + 22 * k * nz_w1(x / (120 * k), y / (120 * k)) + 1.2 * k * nz_w2(x / (40 * k), y / (40 * k))
            wy = y + 22 * k * nz_w1(x / (120 * k) + 9.1, y / (120 * k) + 3.7) + 1.2 * k * nz_w2(x / (40 * k) + 4.4, y / (40 * k) + 8.2)
            bd, best = 1e18, None
            for s_ in seeds:
                dd = (wx - s_[0]) ** 2 + (wy - s_[1]) ** 2
                if dd < bd:
                    bd, best = dd, s_
            sx, sy, ang, per, bias = best
            gid = int(sx) * 7 + int(sy)
            phi = math.atan2(y - LY, x - LX)
            plate = 0.0
            asum = 1e-6
            seam = 1.0
            shn = 0.0
            lip = 0.0
            for kk in range(3):
                n = nz_p[kk](x / (46 * k) + kk * 5.3, y / (46 * k) - kk * 2.9)
                a = _smooth(-0.35, 0.35, n)
                th = ang + fam[kk]
                ct, st = math.cos(th), math.sin(th)
                pk = per * (1.0 + 0.18 * kk)
                u = (wx * ct + wy * st) / pk
                i = math.floor(u)
                f = u - i
                h1, h2 = _hash(i, gid, kk), _hash(i, gid + 5, kk + 3)
                width = 0.70 + 0.22 * h2
                e = 1.0 / pk
                t_along = (-wx * st + wy * ct) / (90 * k)
                lens = nz_len(t_along + gid * 0.37, i * 0.61 + kk * 3.3)
                br = (0.35 + 0.65 * h1) * (0.78 + 0.30 * lens)
                sd = (1 - _smooth(0.0, e * 1.1, f)) + _smooth(width - e * 0.2, width + e * 0.9, f)
                seam *= 1 - min(1.0, sd) * a * 0.9
                lip += math.exp(-((f - 0.07) / 0.08) ** 2) * a * (0.5 + 0.5 * h1)
                plate += br * a
                shn += max(0.0, math.cos(2 * (th - phi))) ** 2 * a
                asum += a
            plate /= asum
            shn /= asum
            v = (0.20 + 0.55 * plate) * (0.55 + 0.85 * shn) * bias
            v += 0.10 * lip / (1 + asum) * (0.5 + shn)
            v = 0.03 + v * (0.12 + 0.88 * seam)
            v *= 0.95 + 0.05 * nz_gr(x / 1.2, y / 1.2)
            r = math.hypot(x - c, y - c) / c
            v *= 0.88 + 0.30 * math.exp(-(((x - LX) ** 2 + (y - LY) ** 2) / (0.6 * N) ** 2))
            v *= 1 - 0.34 * _smooth(0.55, 1.0, r)
            calm = 1 - _smooth(0.50, 0.90, r)  # a quieter field where the hands travel
            v += (0.25 - v) * 0.30 * calm
            px[x, y] = int(max(0, min(215, v * 330)))
    im = im.resize((S, S), Image.LANCZOS)
    return im.convert("RGB")


# ---------------------------------------------------------------- metal

def _met(b):
    """Polished steel: brightness 0..1 -> RGBA."""
    b = max(0.0, min(1.0, b))
    v = 70 + 185 * b ** 0.9
    return (int(v * 0.97), int(v * 0.99), int(min(255, v * 1.03)), 255)


def _facet(normal_xy, tilt=0.75):
    n = (normal_xy[0] * tilt, normal_xy[1] * tilt, math.sqrt(1 - tilt * tilt))
    ll = math.sqrt(sum(v * v for v in LIGHT))
    dot = sum(a * b for a, b in zip(n, LIGHT)) / ll
    return max(0.0, min(1.0, 0.5 + 0.62 * dot))


def _shadow(layer, dx, dy, blur, alpha):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, alpha), (dx, dy), layer.getchannel("A"))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    sh.alpha_composite(layer)
    return sh


def _grad_fill(size, y0, y1, fn):
    """Image of size filled with colour fn(t) varying down y0..y1 (t = 0..1)."""
    w, h = size
    col = Image.new("RGBA", (1, h))
    for y in range(h):
        col.putpixel((0, y), fn(max(0.0, min(1.0, (y - y0) / max(1, y1 - y0)))))
    return col.resize((w, h))


def _poly_fill(im, pts, fill_img):
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    im.paste(fill_img, (0, 0), mask)


def dauphine(S, L, w, tail, shoulder=0.2, edge=True):
    """Polished dauphine hand pointing at 12: two facets with reflective banding along the length."""
    c = S / 2
    im, d = canvas(S)
    P = lambda *pts: [(x * SS, y * SS) for x, y in pts]
    tip = (c, c - L)
    ls, rs = (c - w / 2, c - L * shoulder), (c + w / 2, c - L * shoulder)
    lt, rt, ct = (c - w * 0.2, c + tail), (c + w * 0.2, c + tail), (c, c + tail)
    y0, y1 = (c - L) * SS, (c + tail) * SS

    def lit(t):
        return _met(0.80 + 0.16 * math.sin(t * 8 + 0.6) + 0.2 * math.exp(-((t - 0.3) / 0.07) ** 2) - 0.12 * t)

    def shade(t):
        return _met(0.40 + 0.1 * math.sin(t * 7 + 2.0) + 0.06 * math.exp(-((t - 0.62) / 0.1) ** 2))
    _poly_fill(im, P(tip, ls, lt, ct), _grad_fill(im.size, y0, y1, lit))
    _poly_fill(im, P(tip, rs, rt, ct), _grad_fill(im.size, y0, y1, shade))
    d.line(P(ct, tip, ls, lt), fill=(255, 255, 255, 255), width=max(1, int(0.9 * SS)))
    d.line(P(tip, rs, rt), fill=(70, 74, 82, 255), width=max(1, int(0.8 * SS)))
    d.line(P((c, c - L * 0.97), (c, c - L * 0.45)), fill=(255, 255, 255, 255), width=max(1, int(0.8 * SS)))
    out = down(im, S)
    if not edge:
        return out
    a = out.getchannel("A")
    ol = Image.new("RGBA", out.size, (0, 0, 0, 0))  # soft dark surround, then a firm dark edge
    ol.paste((4, 5, 8, 140), (0, 0), a.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(2.0)))
    firm = Image.new("RGBA", out.size, (0, 0, 0, 0))
    firm.paste((6, 8, 12, 215), (0, 0), a.filter(ImageFilter.MaxFilter(5)))
    ol.alpha_composite(firm)
    ol.alpha_composite(out)
    return ol


# ---------------------------------------------------------------- always-on: the same crystal by moonlight

def night_crystal(S, dial):
    """The same lamellae (grey, tinted live), catching a cold light facet by facet: straight-edged crystal
    faces that meet each other, a few bright, some faint, the rest and everything further out black."""
    c = S / 2
    # facet centre (share of the radius), strength, direction of its sheen
    facets = [(-0.34, -0.36, 1.0, 0.9), (0.10, -0.48, 0.34, 2.6), (-0.60, 0.06, 0.20, 2.0), (-0.06, -0.04, 0.62, 0.3),
              (0.42, -0.24, 0.0, 0.0), (0.34, 0.24, 0.80, 1.7), (-0.30, 0.34, 0.0, 0.0), (0.04, 0.50, 0.42, 0.7),
              (0.64, 0.10, 0.22, 2.4), (-0.70, -0.52, 0.0, 0.0), (0.52, -0.62, 0.0, 0.0), (0.62, 0.62, 0.0, 0.0),
              (-0.56, 0.62, 0.0, 0.0)]

    def f(x, y):
        dx, dy = (x - c) / c, (y - c) / c
        near = sorted(((dx - fx) ** 2 + (dy - fy) ** 2, i) for i, (fx, fy, _, _) in enumerate(facets))[:2]
        fx, fy, amp, a = facets[near[0][1]]
        sheen = 0.72 + 0.28 * max(-1.0, min(1.0, ((dx - fx) * math.cos(a) + (dy - fy) * math.sin(a)) / 0.22))
        reach = 1 - _smooth(0.26, 0.74, math.hypot(dx + 0.08, dy + 0.08))
        edge = _smooth(0.0, 0.02, math.sqrt(near[1][0]) - math.sqrt(near[0][0]))
        v = 214 * amp * sheen * reach * (0.55 + 0.45 * edge)
        return (v, v, v)
    light = field(S, f, dither=0).getchannel("R")
    bands = dial.convert("L").point(lambda v: round(250 * max(0.0, min(1.0, (v - 64) / 96))))
    return ImageChops.multiply(bands, light).point(lambda v: 0 if v < 11 else v).convert("RGB")


def baton(d, S, ang, r0, r1, w):
    """Raised baton: two bevel facets with a bright polished edge."""
    c = S / 2
    rad = math.radians(ang)
    ux, uy = math.sin(rad), -math.cos(rad)
    px, py = -uy, ux
    A0, A1 = (c + ux * r0, c + uy * r0), (c + ux * r1, c + uy * r1)
    L0, L1 = (A0[0] + px * w / 2, A0[1] + py * w / 2), (A1[0] + px * w / 2, A1[1] + py * w / 2)
    R0, R1 = (A0[0] - px * w / 2, A0[1] - py * w / 2), (A1[0] - px * w / 2, A1[1] - py * w / 2)
    P = lambda *pts: [(x * SS, y * SS) for x, y in pts]
    fl, fr = _facet((px, py)), _facet((-px, -py))
    d.polygon(P(L0, L1, A1, A0), fill=_met(fl))
    d.polygon(P(A0, A1, R1, R0), fill=_met(fr))
    e0, e1 = (L0, L1) if fl > fr else (R0, R1)
    d.line(P(e0, e1), fill=(255, 255, 255, 255), width=max(1, int(0.9 * SS)))
    d.line(P(L1, R1), fill=(255, 255, 255, 235), width=max(1, int(0.8 * SS)))


def down_batons(S):
    lay, d = canvas(S)
    for h in range(12):
        long = h % 3 == 0
        baton(d, S, h * 30, S * (0.372 if long else 0.392), S * 0.452, S * (0.0125 if long else 0.0095))
    return down(lay, S)


def indices(S):
    out = down_batons(S)
    ol = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ol.paste((8, 10, 14, 190), (0, 0), out.getchannel("A").filter(ImageFilter.MaxFilter(3)))
    ol.alpha_composite(out)
    return _shadow(ol, 1, 3, 2.0, 160)


def dial_track(S):
    """Fine printed minute track on the rehaut: two hairlines and 60 ticks (tinted live)."""
    c = S / 2
    im, d = canvas(S)
    ro, ri = S * 0.4925, S * 0.4755
    d.ellipse([(c - ro) * SS, (c - ro) * SS, (c + ro) * SS, (c + ro) * SS], outline=(255, 255, 255, 110), width=max(1, int(0.8 * SS)))
    for m in range(60):
        five = m % 5 == 0
        x0, y0 = polar(c, c, ri - (S * 0.006 if five else 0), m * 6)
        x1, y1 = polar(c, c, ro, m * 6)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(255, 255, 255, 230 if five else 130), width=int((1.4 if five else 0.8) * SS))
    return down(im, S)


def rehaut(S):
    """Polished flange: a dark conical ring with a rim highlight, over the dial edge."""
    c = S / 2
    k = 3
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ro, ri = c, c * 0.955
    d.ellipse([(c - ro) * k, (c - ro) * k, (c + ro) * k, (c + ro) * k], fill=(20, 22, 26, 255))
    d.ellipse([(c - ri) * k, (c - ri) * k, (c + ri) * k, (c + ri) * k], fill=(0, 0, 0, 0))
    out = down(im, S)
    # slope sheen across the flange (light from upper left)
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    px = sh.load()
    o = out.load()
    for y in range(S):
        for x in range(S):
            if o[x, y][3]:
                a = math.atan2(y - c, x - c)
                g = 0.5 + 0.5 * math.cos(a + 2.3)
                v = int(20 + 70 * g ** 2)
                px[x, y] = (v, v + 1, v + 4, o[x, y][3])
    return sh


def cap(S):
    c = S / 2
    R = S * 0.0205
    k = 6
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([(c - R) * k, (c - R) * k, (c + R) * k, (c + R) * k], fill=(90, 90, 90, 255))
    for i in range(14):
        t = i / 13
        r = R * (0.94 - 0.8 * t)
        ox, oy = -0.2 * R * t, -0.24 * R * t
        g = int(135 + 120 * t ** 0.9)
        d.ellipse([(c + ox - r) * k, (c + oy - r) * k, (c + ox + r) * k, (c + oy + r) * k], fill=(g, g, g, 255))
    return _shadow(im.resize((S, S), Image.LANCZOS), 1, 2, 2.0, 140)


def seconds_hand(S, colour):
    c = round(S / 2)
    col = _col(colour)
    tip, tail = round(c - S * 0.455), round(c + S * 0.115)
    cw = round(c + S * 0.082)
    r = 3
    return (f'<PartDraw x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}'
            f'<Line startX="{c}" startY="{tail}" endX="{c}" endY="{tip}"><Stroke color="{col}" thickness="1.1" cap="BUTT"/></Line>'
            f'<Ellipse x="{c - r}" y="{cw - r}" width="{2 * r}" height="{2 * r}"><Fill color="{col}"/></Ellipse>'
            f'</PartDraw>')


def _tinted(xml, idx):
    return xml.replace("<PartImage ", f'<PartImage tintColor="{cfg(idx)}" ', 1)


def _mul(im, rgb):
    ch = im.convert("RGBA").split()
    return Image.merge("RGBA", [c.point(lambda v, m=m: v * m // 255) for c, m in zip(ch[:3], rgb)] + [ch[3]])


def _preview(S, imgs, theme, hh=10, mm=8, ss=32):
    cols = [hexrgb(h) for h in theme[1]]
    out = _mul(imgs["dial"], cols[0])
    out.alpha_composite(imgs["rehaut"])
    out.alpha_composite(_mul(imgs["track"], cols[3]))
    out.alpha_composite(_mul(imgs["indices"], cols[1]))
    for key, ang in (("hour", (hh % 12 + mm / 60) * 30), ("minute", (mm + ss / 60) * 6)):
        sh = imgs[key + "_sh"].rotate(-ang, resample=Image.BICUBIC, center=(S / 2, S / 2))
        out.alpha_composite(ImageChops.offset(sh, 2, 4))
        out.alpha_composite(_mul(imgs[key], cols[1]).rotate(-ang, resample=Image.BICUBIC, center=(S / 2, S / 2)))
    out.alpha_composite(_mul(imgs["cap"], cols[1]))
    return out.convert("RGB")


def build(S):
    c = S / 2
    imgs = {"dial": meteorite(S), "rehaut": rehaut(S), "track": dial_track(S), "indices": indices(S), "cap": cap(S)}
    imgs["hour"] = dauphine(S, S * 0.265, S * 0.038, S * 0.05)
    imgs["minute"] = dauphine(S, S * 0.42, S * 0.030, S * 0.06, shoulder=0.16)

    imgs["hour_sh"] = silhouette_shadow(imgs["hour"], 3.0, 165)
    imgs["minute_sh"] = silhouette_shadow(imgs["minute"], 3.0, 165)

    # always-on: a few facets in cold light, solid silver hands and batons
    imgs["aod_dial"] = night_crystal(S, imgs["dial"])
    imgs["aod_marks"] = night_hand(down_batons(S), lo=80, hi=178, halo=0)
    imgs["hour_aod"] = night_hand(dauphine(S, S * 0.265, S * 0.038, S * 0.05, edge=False), lo=140, hi=240, halo=225)
    imgs["minute_aod"] = night_hand(dauphine(S, S * 0.42, S * 0.030, S * 0.06, shoulder=0.16, edge=False), lo=140, hi=240, halo=225)
    imgs["cap_aod"] = night_hand(imgs["cap"], lo=90, hi=210, halo=0)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    configs, strings = theme_config(THEMES, label="Dial")
    scene = "\n    ".join([
        group("active", S, [
            _tinted(full_image("dial", S), 0),
            full_image("rehaut", S),
            _tinted(full_image("track", S), 3),
            _tinted(full_image("indices", S), 1),
            shadow_part("hour_sh", S, hour_expr),
            shadow_part("minute_sh", S, min_expr),
            _tinted(rotating("hour", S, hour_expr), 1),
            _tinted(rotating("minute", S, min_expr), 1),
            seconds_hand(S, cfg(2)),
            _tinted(full_image("cap", S), 1),
        ], "active"),
        group("ambient", S, [
            _tinted(full_image("aod_dial", S), 0),
            _tinted(full_image("aod_marks", S), 1),
            _tinted(rotating("hour_aod", S, hour_expr), 1),
            _tinted(rotating("minute_aod", S, "[MINUTE] * 6"), 1),
            _tinted(full_image("cap_aod", S), 1),
        ], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "preview": _preview(S, imgs, THEMES[0]), "configs": configs, "strings": strings}
