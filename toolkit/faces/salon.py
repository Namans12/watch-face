"""Salon: a dress watch in the Swiss manner. A fine radial-brushed sunburst dial (Midnight,
Ivory or Slate, tinted live from a greyscale texture), a printed minute track, slim applied
silver batons with a doubled one at twelve, faceted dauphine hands, a hair-thin seconds hand
with a counterweight, and a recessed date window at three. Restraint is the point."""
from faces.lib import *
from faces.lib import _col

NAME = "Salon"
CLOCK = "ANALOG"

# per theme: dial tint, metal (batons / hands / cap), seconds hand, printed track
THEMES = [
    ("Midnight", ["#1f3465", "#eef0f4", "#e4e8ef", "#aab4ca"]),
    ("Ivory", ["#fff2d9", "#383b43", "#383b43", "#80786a"]),
    ("Slate", ["#5d646f", "#f0f1f4", "#e8eaee", "#c0c4cc"]),
]

LIGHT = (-0.5, -0.62, 0.6)  # towards the light: upper left, above the dial


def _smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def _table(n, seed):
    rnd = random.Random(seed)
    return [rnd.uniform(-1, 1) for _ in range(n)]


def _samp(tab, t):
    n = len(tab)
    i = math.floor(t)
    f = t - i
    f = f * f * (3 - 2 * f)
    return tab[i % n] * (1 - f) + tab[(i + 1) % n] * f


def sunburst(S):
    """Greyscale sunburst: hairline radial brushing and a broad fan of light across the dial,
    with a gentle vignette. The theme colour multiplies it, so it stays neutral here."""
    c = S / 2
    t1, t2, t3 = _table(1440, 3), _table(360, 5), _table(96, 9)
    a0 = math.atan2(-1, -1)

    def f(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy) / c
        a = math.atan2(dy, dx)
        u = (a / (2 * math.pi) + 0.5)
        g = 0.5 * _samp(t1, u * 1440) + 0.32 * _samp(t2, u * 360) + 0.18 * _samp(t3, u * 96)
        lob = (0.5 + 0.5 * math.cos(2 * (a - a0))) ** 1.4
        fade = _smooth(0.02, 0.3, r)
        v = 0.84 + 0.11 * lob * (0.35 + 0.65 * fade) + 0.06 * g * (0.5 + 0.5 * lob) * fade
        v += 0.025 * (1 - _smooth(0.0, 0.55, r))
        v *= 1 - 0.16 * _smooth(0.5, 1.0, r)
        return (255 * min(1.0, v),) * 3
    return field(S, f, dither=1.1)


def _facet(normal_xy, tilt=0.75):
    """Brightness (0..1) of a bevel facet whose outward normal in the dial plane is normal_xy."""
    n = (normal_xy[0] * tilt, normal_xy[1] * tilt, math.sqrt(1 - tilt * tilt))
    ll = math.sqrt(sum(v * v for v in LIGHT))
    dot = sum(a * b for a, b in zip(n, LIGHT)) / ll
    return max(0.0, min(1.0, 0.5 + 0.62 * dot))


def _g(b, lo=118, hi=250):
    v = int(lo + (hi - lo) * b)
    return (v, v, v, 255)


def _shadow(layer, dx, dy, blur, alpha):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, alpha), (dx, dy), layer.getchannel("A"))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    sh.alpha_composite(layer)
    return sh


def dial_track(S):
    """Printed minute track: a railway ring with fine ticks, white alpha (tinted live)."""
    c = S / 2
    im, d = canvas(S)
    ro, ri = S * 0.4905, S * 0.4715
    for r, a in ((ro, 120), (ri, 120)):
        d.ellipse([(c - r) * SS, (c - r) * SS, (c + r) * SS, (c + r) * SS], outline=(255, 255, 255, a), width=max(1, int(0.8 * SS)))
    for m in range(60):
        five = m % 5 == 0
        x0, y0 = polar(c, c, ri, m * 6)
        x1, y1 = polar(c, c, ro, m * 6)
        if five:
            x1, y1 = polar(c, c, ro, m * 6)
            x0, y0 = polar(c, c, ri - S * 0.012, m * 6)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(255, 255, 255, 235 if five else 150), width=int((1.5 if five else 0.8) * SS))
    return down(im, S)


def baton(d, S, ang, r0, r1, w):
    """One raised baton as two bevel facets plus a bright edge, in greyscale."""
    c = S / 2
    rad = math.radians(ang)
    ux, uy = math.sin(rad), -math.cos(rad)
    px, py = -uy, ux  # perpendicular, "left" of the baton direction
    A0 = (c + ux * r0, c + uy * r0)
    A1 = (c + ux * r1, c + uy * r1)
    L0 = (A0[0] + px * w / 2, A0[1] + py * w / 2)
    L1 = (A1[0] + px * w / 2, A1[1] + py * w / 2)
    R0 = (A0[0] - px * w / 2, A0[1] - py * w / 2)
    R1 = (A1[0] - px * w / 2, A1[1] - py * w / 2)

    def P(*pts):
        return [(x * SS, y * SS) for x, y in pts]
    M0, M1 = A0, A1
    d.polygon(P(L0, L1, M1, M0), fill=_g(_facet((px, py))))
    d.polygon(P(M0, M1, R1, R0), fill=_g(_facet((-px, -py))))
    # polished edge: a 1px highlight along the lit outer edge and the lit end
    lit_left = _facet((px, py)) > _facet((-px, -py))
    e0, e1 = (L0, L1) if lit_left else (R0, R1)
    d.line(P(e0, e1), fill=(255, 255, 255, 255), width=max(1, int(0.9 * SS)))
    out_end = (L1, R1)
    d.line(P(*out_end), fill=(255, 255, 255, 235), width=max(1, int(0.8 * SS)))


def indices(S):
    c = S / 2
    lay, d = canvas(S)
    for h in range(12):
        if h == 3:
            continue  # the date window sits here
        if h == 0:
            for off in (-0.0155 * S, 0.0155 * S):  # two slim parallel batons
                _draw_parallel(d, S, off, S * 0.375, S * 0.452, S * 0.0095)
        else:
            baton(d, S, h * 30, S * 0.375, S * 0.452, S * 0.0115)
    out = _shadow(down(lay, S), 1, 2, 1.6, 120)
    # date window frame
    fr, fd = canvas(S)
    wx, wy, ww, wh = _window_box(S)
    ring = 1.8
    fd.rounded_rectangle([(wx - ring) * SS, (wy - ring) * SS, (wx + ww + ring) * SS, (wy + wh + ring) * SS], radius=3.6 * SS, fill=(205, 205, 205, 255))
    fd.rounded_rectangle([(wx - ring) * SS, (wy - ring) * SS, (wx + ww + ring) * SS, (wy - ring + 1.2) * SS], radius=2 * SS, fill=(255, 255, 255, 255))
    fd.rounded_rectangle([(wx - ring) * SS, (wy + wh + ring - 1.0) * SS, (wx + ww + ring) * SS, (wy + wh + ring) * SS], radius=1.5 * SS, fill=(130, 130, 130, 255))
    # punch the opening so the recessed window shows through
    hole = Image.new("L", fr.size, 0)
    ImageDraw.Draw(hole).rounded_rectangle([wx * SS, wy * SS, (wx + ww) * SS, (wy + wh) * SS], radius=2 * SS, fill=255)
    fr.putalpha(ImageChops.subtract(fr.getchannel("A"), hole))
    fr = down(fr, S)
    out.alpha_composite(_shadow(fr, 1, 1, 1.2, 90))
    return out


def _draw_parallel(d, S, off_px, r0, r1, w):
    """A baton at 12 shifted sideways by off_px (pixels), parallel to the vertical axis."""
    c = S / 2
    x = c + off_px
    xs = lambda v: v * SS
    lb = _facet((-1, 0))
    rb = _facet((1, 0))
    d.rectangle([xs(x - w / 2), xs(c - r1), xs(x), xs(c - r0)], fill=_g(lb))
    d.rectangle([xs(x), xs(c - r1), xs(x + w / 2), xs(c - r0)], fill=_g(rb))
    d.line([xs(x - w / 2 + 0.5), xs(c - r1), xs(x - w / 2 + 0.5), xs(c - r0)], fill=(255, 255, 255, 255), width=max(1, int(0.9 * SS)))
    d.line([xs(x - w / 2), xs(c - r1 + 0.5), xs(x + w / 2), xs(c - r1 + 0.5)], fill=(255, 255, 255, 235), width=max(1, int(0.8 * SS)))


def _window_box(S):
    ww, wh = 38, 30
    cx = S / 2 + S * 0.386
    return round(cx - ww / 2), round(S / 2 - wh / 2), ww, wh


def window(S):
    """The recessed date opening: warm white, shaded by the lip above and to the left."""
    wx, wy, ww, wh = _window_box(S)
    k = SS
    lay = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([wx * k, wy * k, (wx + ww) * k, (wy + wh) * k], radius=2 * k, fill=(247, 244, 236, 255))
    px = lay.load()
    for y in range(wy * k, (wy + wh) * k):
        for x in range(wx * k, (wx + ww) * k):
            if px[x, y][3] == 0:
                continue
            dy = (y - wy * k) / k
            dx = (x - wx * k) / k
            sh = 0.30 * max(0.0, 1 - dy / 5.0) ** 1.6 + 0.12 * max(0.0, 1 - dx / 3.5) ** 1.6
            r, g, b, a = px[x, y]
            px[x, y] = (int(r * (1 - sh)), int(g * (1 - sh)), int(b * (1 - sh)), a)
    return down(lay, S)


def dauphine(S, L, w, tail, shoulder=0.2):
    """Faceted dauphine hand pointing at 12, pivot at the centre: one half lit, one in shade."""
    c = S / 2
    im, d = canvas(S)

    def P(*pts):
        return [(x * SS, y * SS) for x, y in pts]
    tip = (c, c - L)
    ls, rs = (c - w / 2, c - L * shoulder), (c + w / 2, c - L * shoulder)
    lt, rt, ct = (c - w * 0.2, c + tail), (c + w * 0.2, c + tail), (c, c + tail)
    d.polygon(P(tip, ls, lt, ct), fill=_g(0.92, 128, 250))
    d.polygon(P(tip, rs, rt, ct), fill=_g(0.12, 118, 250))
    # polished bevel on the lit edge, fine dark line on the shaded one
    d.line(P(ct, tip, ls, lt), fill=(255, 255, 255, 255), width=max(1, int(0.9 * SS)))
    d.line(P(tip, rs, rt), fill=(84, 84, 84, 255), width=max(1, int(0.8 * SS)))
    # a short ridge highlight toward the tip
    d.line(P((c, c - L * 0.97), (c, c - L * 0.45)), fill=(255, 255, 255, 255), width=max(1, int(0.8 * SS)))
    return _shadow(down(im, S), 1, 2, 2.2, 125)


def hand_outline(S, L, w, tail, shoulder=0.2, col=(128, 130, 138)):
    c = S / 2
    im, d = canvas(S)
    pts = [(c, c - L), (c + w / 2, c - L * shoulder), (c + w * 0.2, c + tail), (c - w * 0.2, c + tail), (c - w / 2, c - L * shoulder)]
    d.polygon([(x * SS, y * SS) for x, y in pts], outline=col + (255,), width=int(1.5 * SS))
    return down(im, S)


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
    out = im.resize((S, S), Image.LANCZOS)
    return _shadow(out, 1, 2, 2.0, 130)


def seconds_hand(S, colour):
    """Hairline seconds hand with a lollipop counterweight, rotated every frame (SECOND_GLIDE)."""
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
    out.alpha_composite(_mul(imgs["track"], cols[3]))
    out.alpha_composite(imgs["window"])
    out.alpha_composite(_mul(imgs["indices"], cols[1]))
    f = ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", 19) if Path("/System/Library/Fonts/SFNS.ttf").exists() else ImageFont.load_default(19)
    wx, wy, ww, wh = _window_box(S)
    ImageDraw.Draw(out).text((wx + ww / 2, wy + wh / 2), "6", font=f, fill=(28, 31, 39), anchor="mm")
    for key, ang in (("hour", (hh % 12 + mm / 60) * 30), ("minute", (mm + ss / 60) * 6)):
        out.alpha_composite(_mul(imgs[key], cols[1]).rotate(-ang, resample=Image.BICUBIC, center=(S / 2, S / 2)))
    out.alpha_composite(_mul(imgs["cap"], cols[1]))
    return out.convert("RGB")


def build(S):
    c = S / 2
    imgs = {"dial": sunburst(S), "track": dial_track(S), "indices": indices(S), "window": window(S), "cap": cap(S)}
    imgs["hour"] = dauphine(S, S * 0.27, S * 0.036, S * 0.052)
    imgs["minute"] = dauphine(S, S * 0.415, S * 0.027, S * 0.062, shoulder=0.16)

    # ambient: dim, sparse. Twelve hairline ticks and outlined hands on black.
    ai, ad = canvas(S)
    for h in range(12):
        r0, r1 = S * 0.415, S * 0.452
        if h == 0:
            for off in (-0.012 * S, 0.012 * S):
                ad.line([(c + off) * SS, (c - r1) * SS, (c + off) * SS, (c - r0) * SS], fill=(104, 106, 114, 255), width=int(1.6 * SS))
        else:
            x0, y0 = polar(c, c, r0, h * 30)
            x1, y1 = polar(c, c, r1, h * 30)
            ad.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(104, 106, 114, 255), width=int(1.6 * SS))
    imgs["aod"] = down(ai, S)
    imgs["hour_aod"] = hand_outline(S, S * 0.27, S * 0.036, S * 0.052)
    imgs["minute_aod"] = hand_outline(S, S * 0.415, S * 0.027, S * 0.062, shoulder=0.16)

    wx, wy, ww, wh = _window_box(S)
    date = text(wx, wy, ww, wh, "%s", ["[DAY]"], size=19, color="#1c1f27", weight="MEDIUM")
    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    configs, strings = theme_config(THEMES, label="Dial")
    scene = "\n    ".join([
        group("active", S, [
            _tinted(full_image("dial", S), 0),
            _tinted(full_image("track", S), 3),
            full_image("window", S),
            _tinted(full_image("indices", S), 1),
            date,
            _tinted(rotating("hour", S, hour_expr), 1),
            _tinted(rotating("minute", S, min_expr), 1),
            seconds_hand(S, cfg(2)),
            _tinted(full_image("cap", S), 1),
        ], "active"),
        group("ambient", S, [full_image("aod", S), hands(S, "hour_aod", "minute_aod")], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "preview": _preview(S, imgs, THEMES[0]), "configs": configs, "strings": strings}
