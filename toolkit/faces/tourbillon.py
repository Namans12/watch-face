"""Tourbillon: a formal dial (Onyx, Silver or Midnight, tinted live from one satin texture) with a
large open aperture at six. Through it you watch the tourbillon: a gold cage that turns once a
minute (glided like a seconds hand) carrying a balance wheel that spins the other way against a
blued hairspring, with a ruby marker on the cage pointing round a seconds track. The aperture is
recessed (bevelled bezel, shadow cast by the dial edge, a glint on the crystal), a ruthenium bridge
with a ruby jewel crosses it, a gold wheel turns slowly beneath. Applied faceted batons, leaf hands."""
from faces.lib import *
from faces.lib import _col
from faces.guilloche import night_hand

NAME = "Tourbillon"
CLOCK = "ANALOG"

# ---------------------------------------------------------------- shared horology drawing helpers
K = SS  # supersampling for bevelled parts
LIGHT_DIR = (-1, -1)  # towards the light: upper left


def _c(v):
    return max(0, min(255, int(v)))


def lmask(S, k=K):
    return Image.new("L", (S * k, S * k), 0)


def P(pts, k=K):
    return [(x * k, y * k) for x, y in pts]


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def relief(mask, rad, gain=3.0, light=LIGHT_DIR, step=1):
    """Directional bevel map (128 = flat) from an L mask: bright where the edge faces the light."""
    h = mask.filter(ImageFilter.GaussianBlur(rad))
    sx, sy = -light[0] * step, -light[1] * step
    d = ImageChops.subtract(ImageChops.offset(h, -sx, -sy), ImageChops.offset(h, sx, sy), 1, 128)
    return d.point(lambda v: _c(128 + (v - 128) * gain))


def shade(base, rel, up=1.0, dn=0.9):
    """Apply a relief map to an RGB image: lighten lit facets, darken shaded ones."""
    hi = rel.point(lambda v: _c(max(0, v - 128) * 2 * up))
    lo = rel.point(lambda v: _c(max(0, 128 - v) * 2 * dn))
    out = Image.composite(Image.new("RGB", base.size, (255, 255, 255)), base.convert("RGB"), hi)
    return Image.composite(Image.new("RGB", base.size, (0, 0, 0)), out, lo)


def with_alpha(rgb, mask):
    out = rgb.convert("RGBA")
    out.putalpha(mask)
    return out


def flat(size, col):
    return Image.new("RGB", size, tuple(int(v) for v in col))


def vfield(size, fn):
    """RGB image from fn(x, y) -> (r, g, b); size in pixels (use at final resolution, then upscale)."""
    im = Image.new("RGB", size)
    px = im.load()
    for y in range(size[1]):
        for x in range(size[0]):
            px[x, y] = tuple(_c(v) for v in fn(x, y))
    return im


def fin(im, S, k=K):
    """Downsample a k-times supersampled RGBA layer to S x S without dark fringes."""
    return im.convert("RGBa").resize((S, S), Image.LANCZOS).convert("RGBA")


def fin_to(im, size):
    return im.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")


def drop(layer, dx, dy, blur, alpha, col=(0, 0, 0)):
    """Layer with a soft drop shadow composited underneath."""
    sh = Image.new("RGBA", layer.size, col + (0,))
    sh.paste(col + (alpha,), (round(dx), round(dy)), layer.getchannel("A"))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    sh.alpha_composite(layer)
    return sh


def circle(d, cx, cy, r, k=K, **kw):
    d.ellipse([(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k], **kw)


def capsule(d, p0, p1, w, k=K, fill=255):
    d.line(P([p0, p1], k), fill=fill, width=round(w * k))
    for p in (p0, p1):
        circle(d, p[0], p[1], w / 2, k, fill=fill)


def round_corners(mask, r):
    """Round convex corners of an L mask: blur then threshold."""
    return mask.filter(ImageFilter.GaussianBlur(r)).point(lambda v: 255 if v > 127 else 0)


def erode(mask, px_k):
    n = max(3, int(px_k) // 2 * 2 + 1)
    return mask.filter(ImageFilter.MinFilter(n))


def dilate(mask, px_k):
    n = max(3, int(px_k) // 2 * 2 + 1)
    return mask.filter(ImageFilter.MaxFilter(n))


def stripes(size, ang, period, lo, hi, base=(0, 0, 0)):
    """Cotes de Geneve: soft parallel stripes (size in px), returns RGB greys scaled lo..hi."""
    a = math.radians(ang)
    dx, dy = math.cos(a), math.sin(a)

    def f(x, y):
        t = 0.5 + 0.5 * math.sin((x * dx + y * dy) / period * 2 * math.pi)
        v = 255 * (lo + (hi - lo) * t)
        return (v, v, v)
    return vfield(size, f)


def perlage(S, base, line, spacing=5.0, rad=3.6, alpha=22):
    """Overlapping-circle perlage on a plate colour. Returns an RGB image S x S."""
    k = 3
    im = Image.new("RGBA", (S * k, S * k), tuple(base) + (255,))
    d = ImageDraw.Draw(im)
    rows = int(S / (spacing * 0.86)) + 2
    cols = int(S / spacing) + 2
    for j in range(rows):
        for i in range(cols):
            x = i * spacing + (spacing / 2 if j % 2 else 0)
            y = j * spacing * 0.86
            d.ellipse([(x - rad) * k, (y - rad) * k, (x + rad) * k, (y + rad) * k], outline=tuple(line) + (alpha,), width=k)
    return im.resize((S, S), Image.LANCZOS).convert("RGB")


def ruby(r, k=8):
    """A jewel: red ruby in a polished gold chaton, highlight upper left. Sprite (2r+6)^2 px."""
    n = int((2 * r + 6) * k) // 2 * 2
    c = n / 2
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    R = r * k
    d.ellipse([c - R, c - R, c + R, c + R], fill=(40, 30, 14, 255))
    steps = 22
    for i in range(steps):  # gold chaton, lit upper left
        t = i / (steps - 1)
        rr = R * (0.98 - 0.30 * t)
        ox, oy = -0.06 * R * t, -0.08 * R * t
        g = mix((120, 88, 36), (255, 226, 150), t ** 0.8)
        d.ellipse([c + ox - rr, c + oy - rr, c + ox + rr, c + oy + rr], fill=tuple(int(v) for v in g) + (255,))
    ri = R * 0.62
    d.ellipse([c - ri, c - ri, c + ri, c + ri], fill=(44, 6, 12, 255))
    for i in range(26):  # ruby body: dark wine edge to bright red core
        t = i / 25
        rr = ri * (0.96 - 0.82 * t)
        ox, oy = -0.18 * ri * t, -0.22 * ri * t
        g = mix((96, 4, 20), (255, 70, 84), t ** 1.1)
        d.ellipse([c + ox - rr, c + oy - rr, c + ox + rr, c + oy + rr], fill=tuple(int(v) for v in g) + (255,))
    hx, hy, hr = c - ri * 0.38, c - ri * 0.42, ri * 0.2
    d.ellipse([hx - hr, hy - hr * 0.8, hx + hr, hy + hr * 0.8], fill=(255, 235, 235, 235))
    d.ellipse([c + ri * 0.2, c + ri * 0.28, c + ri * 0.45, c + ri * 0.5], fill=(255, 120, 130, 110))
    return fin_to(im, (n // k, n // k))


def screw(r, ang=35, k=8, blue=True):
    """Polished screw head with a slot (heat-blued steel or plain steel)."""
    n = int((2 * r + 4) * k) // 2 * 2
    c = n / 2
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    R = r * k
    d.ellipse([c - R, c - R, c + R, c + R], fill=(14, 14, 18, 255))
    lo, hi = ((24, 52, 128), (110, 150, 232)) if blue else ((110, 114, 122), (246, 248, 252))
    for i in range(18):
        t = i / 17
        rr = R * (0.94 - 0.1 * t)
        g = mix(lo, hi, 0.2 + 0.8 * t ** 0.9)
        d.ellipse([c - 0.1 * R * t - rr, c - 0.14 * R * t - rr, c - 0.1 * R * t + rr, c - 0.14 * R * t + rr], fill=tuple(int(v) for v in g) + (255,))
    a = math.radians(ang)
    dx, dy = math.cos(a) * R * 0.74, math.sin(a) * R * 0.74
    d.line([c - dx, c - dy, c + dx, c + dy], fill=(8, 8, 14, 255), width=max(2, int(R * 0.2)))
    off = R * 0.1
    d.line([c - dx + off, c - dy + off, c + dx + off, c + dy + off], fill=(190, 205, 240, 150), width=max(1, int(R * 0.06)))
    return fin_to(im, (n // k, n // k))


def paste_c(layer, sprite, cx, cy):
    layer.alpha_composite(sprite, (round(cx - sprite.width / 2), round(cy - sprite.height / 2)))


def gear_mask(N, rp, m, rim=3.0, hub=7.0, spokes=0, sw=3.4, phase=0.0, pointed=False, k=K, root=1.25, pad=3):
    """A toothed wheel as an L mask at k x scale, teeth centred on angle 0 (12 o'clock) and every 360/N deg.
    Returns (mask, size_px_at_1x). Spokes leave rounded windows; hub keeps an arbor hole."""
    ro, rr = rp + m, rp - root * m
    n = int(2 * (ro + pad) / 2 + 1) * 2
    c = n * k / 2
    mask = Image.new("L", (n * k, n * k), 0)
    d = ImageDraw.Draw(mask)
    p = 360.0 / N
    pts = []
    for i in range(N):
        a = i * p
        if pointed:
            seq = [(rr, a - 0.5 * p), (ro, a + 0.04 * p), (ro, a + 0.11 * p), (rr + 0.2 * (ro - rr), a + 0.36 * p)]
        else:
            seq = [(rr, a - 0.32 * p), (ro, a - 0.16 * p), (ro, a + 0.16 * p), (rr, a + 0.32 * p)]
        pts += [polar(c, c, r * k, ang) for r, ang in seq]
    d.polygon(pts, fill=255)
    if spokes:
        ri = rr - rim
        win = Image.new("L", mask.size, 0)
        wd = ImageDraw.Draw(win)
        for j in range(spokes):
            a0 = phase + j * 360.0 / spokes
            a1 = a0 + 360.0 / spokes
            do = math.degrees(math.asin(min(0.9, sw / 2 / ri)))
            di = math.degrees(math.asin(min(0.9, sw / 2 / hub)))
            outer = [polar(c, c, ri * k, a0 + do + (a1 - a0 - 2 * do) * t / 14) for t in range(15)]
            inner = [polar(c, c, hub * k, a1 - di - (a1 - a0 - 2 * di) * t / 14) for t in range(15)]
            wd.polygon(outer + inner, fill=255)
        win = round_corners(win, 1.6 * k)
        mask = ImageChops.subtract(mask, win)
    d = ImageDraw.Draw(mask)
    circle(d, c / k, c / k, 2.0, k, fill=0)  # arbor hole
    return mask, n


def metal_sprite(mask, n, lo, hi, k=K, band=1.0, ripple=0.9):
    """Rotation-safe polished metal for a spinning part: circular graining, a bright chamfer on every
    edge and a faint dark line just inside it. Returns an n x n RGBA sprite (1x)."""
    c = n * k / 2
    # circular graining baked at 1x then enlarged
    def f(x, y):
        r = math.hypot(x - n / 2, y - n / 2)
        t = 0.5 + 0.28 * math.sin(r * ripple) + 0.22 * math.sin(r * 2.3 + 1.0)
        v = mix(lo, hi, t)
        return v
    base = vfield((n, n), f).resize((n * k, n * k), Image.BICUBIC)
    e1 = erode(mask, 2.4 * band * k)
    e2 = erode(mask, 4.6 * band * k)
    rim = ImageChops.subtract(mask, e1)
    inner = ImageChops.subtract(e1, e2)
    out = Image.composite(Image.new("RGB", base.size, (255, 252, 240)), base, rim.point(lambda v: int(v * 0.85)))
    out = Image.composite(Image.new("RGB", base.size, (0, 0, 0)), out, inner.point(lambda v: int(v * 0.18)))
    return fin_to(with_alpha(out, mask), (n, n))


def disc_shadow(layer, cx, cy, r, dx=2, dy=4, blur=4, alpha=150):
    """Static soft shadow of a spinning part (a disc: rotation-safe)."""
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx - r + dx, cy - r + dy, cx + r + dx, cy + r + dy], fill=(0, 0, 0, alpha))
    return sh.filter(ImageFilter.GaussianBlur(blur))


def place_rot(res, cx, cy, n, expr, extra=""):
    """A square sprite of n px centred at (cx, cy), rotating about its own centre."""
    return (f'<PartImage x="{round(cx - n / 2)}" y="{round(cy - n / 2)}" width="{n}" height="{n}" pivotX="0.5" pivotY="0.5">'
            f'<Transform target="angle" value="{xml_escape(expr)}">{extra}</Transform><Image resource="{res}"/></PartImage>')


GLIDE_ATTR = 'interpolation="LINEAR" angleDirection="{d}" fps="{f}"'


def spin(rate, theta0=0.0, ccw=False, fps=30):
    """Rotation expression + 0.1 s glide for a part turning at `rate` deg/s on the 12 h clock
    (rate must be a multiple of 1/120 so the angle wraps cleanly every 12 hours)."""
    t = "(([HOUR_0_11] * 60 + [MINUTE]) * 60 + [SECOND_MILLISECOND])"
    expr = f"{theta0:g} - {t} * {rate:.8g}" if ccw else f"{theta0:g} + {t} * {rate:.8g}"
    d = "COUNTER_CLOCKWISE" if ccw else "CLOCKWISE"
    return expr, f'<Animation duration="0.1" {GLIDE_ATTR.format(d=d, f=fps)}/>'


def sec_spin(mult=1, theta0=0.0, ccw=False, fps=60):
    """Rotation locked to the seconds: mult x 6 deg/s (integer mult keeps the 360 wrap exact)."""
    sgn = "-" if ccw else "+"
    expr = f"{theta0:g} {sgn} [SECOND_MILLISECOND] * {6 * mult:g}"
    d = "COUNTER_CLOCKWISE" if ccw else "CLOCKWISE"
    return expr, f'<Animation duration="0.1" {GLIDE_ATTR.format(d=d, f=fps)}/>'


def hand_polys(S, L, w, tail, shoulder=0.25, kind="dauphine"):
    c = S / 2
    if kind == "baton":
        return [(c - w / 2, c - L), (c + w / 2, c - L), (c + w / 2, c + tail), (c - w / 2, c + tail)]
    return [(c, c - L), (c + w / 2, c - L * shoulder), (c + w * 0.22, c + tail), (c - w * 0.22, c + tail), (c - w / 2, c - L * shoulder)]


def mesh_phase(phi, th_a, na, nb):
    """Initial angle of wheel B (nb teeth) so it meshes with wheel A (na teeth, initial angle th_a) along the
    line of centres at angle phi (A to B): a tooth of A and a gap of B meet there, and stay in step when
    B turns -na/nb as fast as A."""
    xa = ((phi - th_a) / (360.0 / na)) % 1.0
    xb = (0.5 - xa) % 1.0
    return phi + 180 - xb * 360.0 / nb


# per theme: dial tint, metal (indices, hands, cap), printed ink, metal by night, sheen of the dial by night
THEMES = [
    ("Onyx", ["#2b2d33", "#eceff4", "#c9ced8", "#eceff4", "#9aa0b2"]),
    ("Silver", ["#dcdfe4", "#2d3342", "#545a68", "#dfe4ee", "#d0d4de"]),
    ("Midnight", ["#1f3466", "#eef0f4", "#a9b4cc", "#eef0f4", "#648ae0"]),
]
GOLD = ((112, 80, 34), (242, 202, 120))
STEEL = ((112, 118, 130), (238, 242, 250))
AP = (0.0, 102.0)  # aperture centre, design px from the dial centre
RA = 76.0          # aperture radius


def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def sunray(S, Z):
    """Greyscale satin dial: fine radial brushing and a soft fan of light, with a circular hole for the aperture."""
    c = S / 2
    rnd = random.Random(11)
    tab = [rnd.uniform(-1, 1) for _ in range(720)]
    a0 = math.atan2(-1, -1)
    ax, ay = c + AP[0] * Z, c + AP[1] * Z

    def f(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy) / c
        a = math.atan2(dy, dx)
        u = (a / (2 * math.pi) + 0.5) * 720
        i = int(u) % 720
        g = tab[i] * (1 - (u - int(u))) + tab[(i + 1) % 720] * (u - int(u))
        lob = (0.5 + 0.5 * math.cos(2 * (a - a0))) ** 1.5
        v = 0.80 + 0.13 * lob + 0.05 * g * (0.4 + 0.6 * lob)
        v *= 1 - 0.14 * smooth(0.55, 1.0, r)
        return (255 * v,) * 3
    im = vfield((S, S), f)
    hole = Image.new("L", (S * 3, S * 3), 255)
    circle(ImageDraw.Draw(hole), ax, ay, (RA + 1.5) * Z, 3, fill=0)
    out = im.convert("RGBA")
    out.putalpha(hole.resize((S, S), Image.LANCZOS))
    return out


def leaf_hand(S, Z, L, W, tail):
    c = S / 2
    n = 48
    ys = [c + tail - (L + tail) * i / n for i in range(n + 1)]
    hw = [W / 2 * math.sin(math.pi * (i / n) ** 0.72) ** 0.85 for i in range(n + 1)]
    left = [(c - h, y) for h, y in zip(hw, ys)]
    right = [(c + h, y) for h, y in zip(hw, ys)]
    im = Image.new("RGBA", (S * K, S * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon(P(left + [(c, c - L)] + right[::-1]), fill=(150, 150, 150, 255))
    d.polygon(P([(c, c - L)] + left + [(c, c + tail)]), fill=(250, 250, 250, 255))
    d.polygon(P([(c, c - L)] + right + [(c, c + tail)]), fill=(118, 118, 118, 255))
    m = im.getchannel("A")
    # thin polished edge on the lit side, and a ridge down the middle
    d.line(P(left[::-1][1:-1]), fill=(255, 255, 255, 255), width=round(1.1 * Z * K), joint="curve")
    d.line(P(right[::-1][1:-1]), fill=(86, 86, 86, 255), width=round(0.9 * Z * K), joint="curve")
    d.line(P([(c, c - L + 2), (c, c - L * 0.05)]), fill=(255, 255, 255, 230), width=round(0.9 * Z * K))
    out = fin(im, S)
    return drop(out, 1.5, 3, 2.4, 150)


def indices(S, Z):
    """Applied faceted batons (greyscale; tinted live), a pair at twelve, none at six (aperture)."""
    c = S / 2
    bm = Image.new("L", (S * K, S * K), 0)
    bd = ImageDraw.Draw(bm)
    for h in range(12):
        if h == 6:
            continue
        a = math.radians(h * 30)
        ux, uy = math.sin(a), -math.cos(a)
        qx, qy = -uy, ux
        L0, L1 = S * 0.385, S * 0.452
        w = S * 0.0225
        offs = (-1, 1) if h == 0 else (0,)
        for o in offs:
            ww = w * (0.55 if h == 0 else 1.0)
            sx, sy = qx * o * w * 0.72, qy * o * w * 0.72
            pts = [(c + ux * L0 + qx * ww / 2 + sx, c + uy * L0 + qy * ww / 2 + sy), (c + ux * L1 + qx * ww / 2 + sx, c + uy * L1 + qy * ww / 2 + sy),
                   (c + ux * L1 - qx * ww / 2 + sx, c + uy * L1 - qy * ww / 2 + sy), (c + ux * L0 - qx * ww / 2 + sx, c + uy * L0 - qy * ww / 2 + sy)]
            bd.polygon(P(pts), fill=255)
    rel = relief(bm, 1.25 * Z * K, 3.6)
    # centre ridge facet: a second, tighter relief on the narrower core
    core = erode(bm, 5.0 * Z * K)
    rel2 = relief(core, 1.0 * Z * K, 2.6)
    rel = ImageChops.add(rel, rel2, 1, -128)
    lay = fin(with_alpha(shade(flat((S * K, S * K), (232, 234, 240)), rel, 1.0, 0.85), bm), S)
    return drop(lay, 1, 2.5, 1.8, 140)


def track(S, Z):
    """Printed railway minute track, the aperture's seconds track and a tiny legend (white; tinted by ink)."""
    c = S / 2
    im, d = canvas(S)
    ro, ri = S * 0.4915, S * 0.4725
    for r in (ro, ri):
        circle(d, c, c, r, outline=(255, 255, 255, 150), width=max(1, round(0.8 * SS)))
    for m in range(60):
        five = m % 5 == 0
        x0, y0 = polar(c, c, ri - (S * 0.011 if five else 0), m * 6)
        x1, y1 = polar(c, c, ro, m * 6)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(255, 255, 255, 235 if five else 150), width=round((1.5 if five else 0.8) * SS))
    ax, ay = c + AP[0] * Z, c + AP[1] * Z
    for m in range(60):
        five = m % 5 == 0
        x0, y0 = polar(ax, ay, (RA + 10) * Z, m * 6)
        x1, y1 = polar(ax, ay, (RA + (19 if five else 15)) * Z, m * 6)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(255, 255, 255, 230 if five else 140), width=round((1.5 if five else 0.8) * SS))
    circle(d, ax, ay, (RA + 10) * Z, SS, outline=(255, 255, 255, 120), width=round(0.8 * SS))
    out = down(im, S)
    f = font("Outfit", 12.5 * Z, wght=500)
    t = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    td = ImageDraw.Draw(t)
    td.text((c, c - 64 * Z), "T O U R B I L L O N", font=f, fill=(255, 255, 255, 200), anchor="mm")
    out.alpha_composite(t)
    return out


def movement_plate(S, Z):
    """Dark perlage under the dial (only the aperture shows)."""
    return perlage(S, (14, 16, 22), (110, 116, 132), spacing=4.2 * Z, rad=3.1 * Z, alpha=40)


def cage_sprite(Z):
    R = 58.0 * Z
    n = int(2 * (R + 4 * Z) / 2 + 1) * 2
    c = n * K / 2
    m = Image.new("L", (n * K, n * K), 0)
    d = ImageDraw.Draw(m)
    circle(d, c / K, c / K, R, fill=255)
    circle(d, c / K, c / K, R - 5.0 * Z, fill=0)
    for a in (0, 120, 240):  # three arms: tapering struts
        for t in range(8):
            r0, r1 = (6 + t * 6.9) * Z, (6 + (t + 1) * 6.9) * Z
            w0 = (8.5 - 0.5 * t) * Z
            p0, p1 = polar(c, c, r0 * K, a + 30), polar(c, c, r1 * K, a + 30)
            d.line([p0, p1], fill=255, width=round(w0 * K))
        x, y = polar(c, c, (R - 2.5 * Z) * K, a + 30)
        circle(d, x / K, y / K, 5.6 * Z, fill=255)  # post
    circle(d, c / K, c / K, 9 * Z, fill=255)
    circle(d, c / K, c / K, 3.0 * Z, fill=0)
    # arrow-shaped marker on the cage rim at the top
    d.polygon(P([(c / K, c / K - R - 3.2 * Z), (c / K - 4.6 * Z, c / K - R + 3.2 * Z), (c / K + 4.6 * Z, c / K - R + 3.2 * Z)]), fill=255)
    m = round_corners(m, 0.9 * K)
    spr = metal_sprite(m, n, *GOLD)
    # escape wheel and pallet fork carried by the cage
    ew, en = gear_mask(15, 15 * Z, 2.6 * Z, 2.0 * Z, 4.0 * Z, 4, 2.0 * Z, pointed=True)
    ewspr = metal_sprite(ew, en, *STEEL)
    ex, ey = polar(n / 2, n / 2, 35 * Z, 70)
    spr.alpha_composite(drop(ewspr, 1, 2, 1.6, 150), (round(ex - ewspr.width / 2), round(ey - ewspr.height / 2)))
    # ruby on the marker
    rx, ry = polar(n / 2, n / 2, R - 0.3 * Z, 0)
    paste_c(spr, ruby(3.4 * Z), rx, ry + 0.5 * Z)
    for a in (30, 150, 270):  # steel screws on the posts
        px, py = polar(n / 2, n / 2, R - 2.5 * Z, a)
        paste_c(spr, screw(2.6 * Z, ang=a, blue=True), px, py)
    return spr, n


def balance_sprite(Z):
    R = 28.0 * Z
    n = int(2 * (R + 3 * Z) / 2 + 1) * 2
    c = n * K / 2
    m = Image.new("L", (n * K, n * K), 0)
    d = ImageDraw.Draw(m)
    circle(d, c / K, c / K, R, fill=255)
    circle(d, c / K, c / K, R - 3.4 * Z, fill=0)
    for a in (0, 120, 240):
        x, y = polar(c, c, (R - 2) * K, a + 60)
        d.line([c, c, x, y], fill=255, width=round(2.8 * Z * K))
    circle(d, c / K, c / K, 5.0 * Z, fill=255)
    spr = metal_sprite(m, n, *GOLD)
    sp = Image.new("RGBA", (n * 4, n * 4), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sp)
    pts = []
    for i in range(0, 481):
        t = i / 480
        r = (5.5 + 18.0 * t) * Z * 4
        a = t * 6.0 * 2 * math.pi
        pts.append((n * 2 + r * math.cos(a), n * 2 + r * math.sin(a)))
    sd.line(pts, fill=(104, 156, 250, 235), width=max(1, round(1.2 * Z * 4)), joint="curve")
    out = fin_to(sp, (n, n))
    out.alpha_composite(spr)
    for i in range(8):
        x, y = polar(n / 2, n / 2, R - 1.7 * Z, i * 45 + 22)
        paste_c(out, screw(1.5 * Z, ang=i * 45, blue=False), x, y)
    paste_c(out, screw(3.0 * Z, ang=50, blue=False), n / 2, n / 2)
    return out, n


def wheel_under(Z):
    """The large gold driving wheel that turns slowly under the cage (only part of it is seen)."""
    N, rp, m = 56, 70.0, 2.5
    mk, n = gear_mask(N, rp * Z, m * Z, 5.5 * Z, 16 * Z, 5, 5.0 * Z)
    return metal_sprite(mk, n, *GOLD), n


def aperture_fg(S, Z):
    """Everything in front of the movement: bevelled bezel, shadow from the dial edge, bridge, jewel, glint."""
    c = S / 2
    ax, ay = c + AP[0] * Z, c + AP[1] * Z
    k = K
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    hole = Image.new("L", (S * k, S * k), 0)
    circle(ImageDraw.Draw(hole), ax, ay, RA * Z, k, fill=255)
    outside = ImageChops.invert(hole)
    # shadow thrown by the dial edge across the movement (light from upper left)
    sh = ImageChops.offset(outside.filter(ImageFilter.GaussianBlur(6 * Z * k)), round(5 * Z * k), round(7 * Z * k))
    inner = ImageChops.multiply(sh, hole).point(lambda v: int(v * 0.95))
    shl = Image.new("RGBA", hole.size, (0, 0, 0, 0))
    shl.putalpha(inner)
    # brighter lip on the lower right inside edge: reflected light
    # bridge: ruthenium plate across the upper half, jewel over the cage axis
    bm = Image.new("L", (S * k, S * k), 0)
    bd = ImageDraw.Draw(bm)
    p0 = polar(ax, ay, (RA - 1.0) * Z, 300)
    capsule(bd, p0, (ax, ay), 15 * Z)
    circle(bd, p0[0], p0[1], 11 * Z, k, fill=255)
    circle(bd, ax, ay, 14 * Z, fill=255)
    bm = ImageChops.multiply(bm, Image.new("L", bm.size, 255))
    st = stripes((S, S), 55, 5.0 * Z, 0.76, 1.08).resize((S * k, S * k), Image.BICUBIC)
    base = ImageChops.multiply(flat(hole.size, (128, 136, 154)), st)
    br = fin(with_alpha(shade(base, relief(bm, 1.3 * Z * k, 4.6), 1.25, 1.0), bm), S)
    brs = drop(br, 2, 4, 3.4, 200)
    # clip the bridge to the aperture
    hm = hole.resize((S, S), Image.LANCZOS)
    clip = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    clip.paste(brs, (0, 0), hm)
    out.alpha_composite(shl.resize((S, S), Image.LANCZOS))
    out.alpha_composite(clip)
    x, y = polar(ax, ay, (RA - 9.0) * Z, 300)
    paste_c(out, screw(4.6 * Z, ang=40), x, y)
    paste_c(out, ruby(6.4 * Z), ax, ay)
    # polished bezel ring
    ring = Image.new("L", (S * k, S * k), 0)
    rd = ImageDraw.Draw(ring)
    circle(rd, ax, ay, (RA + 7.0) * Z, k, fill=255)
    circle(rd, ax, ay, (RA - 0.5) * Z, k, fill=0)
    rl = relief(ring, 1.2 * Z * k, 3.4)
    base = vfield((S, S), lambda x, y: mix((150, 156, 168), (240, 244, 250), 0.5 + 0.5 * math.cos(math.atan2(y - ay, x - ax) - math.radians(-135)))).resize((S * k, S * k), Image.BICUBIC)
    bz = drop(fin(with_alpha(shade(base, rl, 1.2, 1.0), ring), S), 1.5, 3, 2.6, 190)
    out.alpha_composite(bz)
    # crystal glint on the upper-left of the glass
    gl = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gl)
    r = (RA - 4.5) * Z
    gd.arc([(ax - r) * k, (ay - r) * k, (ax + r) * k, (ay + r) * k], 200, 262, fill=(255, 255, 255, 70), width=round(2.0 * Z * k))
    gl = gl.filter(ImageFilter.GaussianBlur(1.2 * Z * k))
    out.alpha_composite(fin(gl, S))
    return out


def cap_image(S, Z):
    c = S / 2
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    paste_c(lay, screw(8.6 * Z, ang=0, blue=False), c, c)
    paste_c(lay, ruby(3.6 * Z), c, c)
    return drop(lay, 1, 2, 2.0, 170)


# ------------------------------------------------------------------------------------- always-on

def night_sheen(S, Z):
    """The satin dial by night (greyscale, tinted live): the brushed fan of light, faint, on true black."""
    c = S / 2
    rnd = random.Random(11)
    tab = [rnd.uniform(-1, 1) for _ in range(720)]
    a0 = math.atan2(-1, -1)
    ax, ay = c + AP[0] * Z, c + AP[1] * Z

    def f(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy) / c
        a = math.atan2(dy, dx)
        u = (a / (2 * math.pi) + 0.5) * 720
        i = int(u) % 720
        g = tab[i] * (1 - (u - int(u))) + tab[(i + 1) % 720] * (u - int(u))
        axis = math.cos(a - a0)
        lob = axis * axis * (1.0 if axis > 0 else 0.55)
        v = 24 * lob * smooth(0.04, 0.45, r) * (1 - smooth(0.55, 0.84, r)) * (1 + 0.14 * g)
        v *= smooth(RA + 9, RA + 30, math.hypot(x - ax, y - ay) / Z)
        v = max(0.0, v - 4) * 1.05
        return (v, v, v)
    return vfield((S, S), f)


def night_movement(S, Z, sprites, under):
    """The open aperture by night, at rest: the gold cage and balance as real dimmed metal over the driving wheel,
    under the bridge and inside the polished bezel. `sprites` are (image, x, y, angle)."""
    c = S / 2
    ax, ay = c + AP[0] * Z, c + AP[1] * Z

    def turned(layer, img, x, y, ang):
        layer.alpha_composite(img.rotate(-ang, resample=Image.BICUBIC), (round(x - img.width / 2), round(y - img.height / 2)))
    hole = Image.new("L", (S * 3, S * 3), 0)
    circle(ImageDraw.Draw(hole), ax, ay, RA * Z, 3, fill=255)
    hole = hole.resize((S, S), Image.LANCZOS)
    deep = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    turned(deep, *under)
    out = lights_down(deep, level=0.42, black=0.32)
    out.alpha_composite(disc_shadow(out, ax, ay, 59 * Z, 3, 6, 5, 190))
    cage = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    for spr in sprites:
        turned(cage, *spr)
    out.alpha_composite(lights_down(cage, level=0.86, black=0.16, sat=1.0))
    clipped = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    clipped.paste(out, (0, 0), hole)
    front = aperture_fg(S, Z)
    bezel = lights_down(front, level=0.54, black=0.60, sat=1.0)
    bezel.paste(lights_down(front, level=0.68, black=0.20, sat=1.0), (0, 0), hole)  # the bridge and its jewel
    clipped.alpha_composite(bezel)
    return clipped


def _mul(im, rgb):
    ch = im.convert("RGBA").split()
    return Image.merge("RGBA", [x.point(lambda v, m=m: v * m // 255) for x, m in zip(ch[:3], rgb)] + [ch[3]])


def build(S):
    Z = S / 438
    c = S / 2
    ax, ay = round(c + AP[0] * Z), round(c + AP[1] * Z)
    imgs = {"plate": movement_plate(S, Z), "dial": sunray(S, Z), "track": track(S, Z), "indices": indices(S, Z),
            "ap_fg": aperture_fg(S, Z), "cap": cap_image(S, Z)}
    cage, cn = cage_sprite(Z)
    bal, bn = balance_sprite(Z)
    wh, wn = wheel_under(Z)
    imgs["cage"], imgs["balance"], imgs["wheel"] = cage, bal, wh
    # gold wheel under the cage, off to the lower right so only an arc of teeth shows
    wx, wy = ax + round(76 * Z), ay + round(56 * Z)
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh.alpha_composite(disc_shadow(sh, wx, wy, 72 * Z, 2, 4, 5, 170))
    sh.alpha_composite(disc_shadow(sh, ax, ay, 59 * Z, 3, 6, 5, 190))
    imgs["shadows"] = sh
    imgs["hour"] = leaf_hand(S, Z, S * 0.27, S * 0.064, S * 0.07)
    imgs["minute"] = leaf_hand(S, Z, S * 0.415, S * 0.052, S * 0.08)
    # always-on: the same dial with the lights down: the movement at rest, the applied batons, solid hands
    imgs["aod_sheen"] = night_sheen(S, Z)
    imgs["aod_movement"] = night_movement(S, Z, [(cage, ax, ay, 32 * 6), (bal, ax, ay, -32 * 12)], (wh, wx, wy, 0))
    imgs["aod_indices"] = lights_down(imgs["indices"], level=0.66, black=0.2)
    imgs["hour_aod"] = night_hand(imgs["hour"], lo=96, hi=232)
    imgs["minute_aod"] = night_hand(imgs["minute"], lo=96, hi=232)
    imgs["cap_aod"] = night_hand(imgs["cap"], halo=0)

    wexpr, wanim = spin(0.25, 0.0, ccw=True)
    cexpr, canim = sec_spin(1)
    bexpr, banim = sec_spin(2, 0.0, ccw=True)
    configs, strings = theme_config(THEMES, label="Dial")

    def tinted(xml, idx):
        return xml.replace("<PartImage ", f'<PartImage tintColor="{cfg(idx)}" ', 1)
    scene = "\n    ".join([
        group("active", S, [
            full_image("plate", S),
            full_image("shadows", S),
            place_rot("wheel", wx, wy, wn, wexpr, wanim),
            place_rot("cage", ax, ay, cn, cexpr, canim),
            place_rot("balance", ax, ay, bn, bexpr, banim),
            tinted(full_image("dial", S), 0),
            tinted(full_image("track", S), 2),
            full_image("ap_fg", S),
            tinted(full_image("indices", S), 1),
            tinted(rotating("hour", S, "([HOUR_0_11] + [MINUTE] / 60) * 30"), 1),
            tinted(rotating("minute", S, "([MINUTE] + [SECOND] / 60) * 6"), 1),
            tinted(full_image("cap", S), 1),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("aod_sheen", S), 4),
            full_image("aod_movement", S),
            tinted(full_image("aod_indices", S), 3),
            tinted(rotating("hour_aod", S, "([HOUR_0_11] + [MINUTE] / 60) * 30"), 3),
            tinted(rotating("minute_aod", S, "([MINUTE] + [SECOND] / 60) * 6"), 3),
            tinted(full_image("cap_aod", S), 3),
        ], "ambient"),
    ])
    th = THEMES[0][1]
    cols = [hexrgb(h) for h in th]
    pv = imgs["plate"].convert("RGBA")
    pv.alpha_composite(imgs["shadows"])
    for res, cx, cy, n_, ang in (("wheel", wx, wy, wn, 0), ("cage", ax, ay, cn, 32 * 6), ("balance", ax, ay, bn, -32 * 12)):
        g = imgs[res]
        pv.alpha_composite(g.rotate(-ang, resample=Image.BICUBIC), (round(cx - g.width / 2), round(cy - g.height / 2)))
    pv.alpha_composite(_mul(imgs["dial"], cols[0]))
    pv.alpha_composite(_mul(imgs["track"], cols[2]))
    pv.alpha_composite(imgs["ap_fg"])
    pv.alpha_composite(_mul(imgs["indices"], cols[1]))
    for key, ang in (("hour", (10 + 8 / 60) * 30), ("minute", (8 + 32 / 60) * 6)):
        pv.alpha_composite(_mul(imgs[key], cols[1]).rotate(-ang, resample=Image.BICUBIC, center=(c, c)))
    pv.alpha_composite(_mul(imgs["cap"], cols[1]))
    return {"images": imgs, "scene": scene, "preview": circle_clip(pv).convert("RGB"), "configs": configs, "strings": strings}
