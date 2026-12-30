"""Wanderer: a wandering-hours dial. Three enamel satellites, each carrying an hour numeral, ride one
behind the other under a steel disc and cross a slot at the top one minute-degree at a time: the
satellite in the slot points a small gold arrow at a printed 0-60 minute arc (120 degrees wide) and
the next one is already waiting at the start while the last slides out at the end. Under the slot lies a
deep, starry night sky, with a star disc that turns with the hour, a faceted gold compass star with a
ruby, and a tiny running-seconds sub-dial. Satellite angle = hour and minute; numerals swap while the
satellite is out of sight."""
from faces.lib import *
from faces.lib import _col

NAME = "Wanderer"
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


RO = 149.5                   # satellite orbit radius (design px): the middle of the slot
RSAT = 22.0                  # satellite radius
SLOT = (124.0, 175.0)        # slot radii
SPAN = 68.0                  # slot half-angle (deg); the minute arc covers +-60
COVER = (115.0, 183.0)       # steel disc ring radii
SEC_P = (0.0, 72.0)          # seconds sub-dial
SEC_R = 26.0
STAR_P = (0.0, -12.0)        # compass star
GOLD_L = (226, 190, 110)
IVORY = (238, 228, 200)

# hour shown by satellite s in its n-th cycle: active at hour h = (3n - s) mod 12
def _hour(s, n):
    h = (3 * n - s) % 12
    return 12 if h == 0 else h


def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def sky_image(S, Z):
    """Deep blue night: a pool of cobalt at the centre falling to near black, faint nebula and Milky Way,
    a scatter of stars outside the star disc."""
    c = S / 2
    rnd = random.Random(21)
    n = S // 3
    neb = Image.new("L", (n, n))
    nb = neb.load()
    for y in range(n):
        for x in range(n):
            v = fbm3(x / n * 4.2 + 3, y / n * 4.2, 0.7, 4, seed=7)
            nb[x, y] = _c(255 * max(0.0, v - 0.42) * 2.0)
    neb = neb.resize((S, S), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3 * Z))
    npx = neb.load()
    ma, mb = math.radians(-35), 0

    def f(x, y):
        dx, dy = (x - c) / c, (y - c) / c
        r = math.hypot(dx, dy)
        base = ramp([(0, "#14337a"), (0.35, "#0a1f52"), (0.75, "#040d2a"), (1, "#01040f")], r)
        # Milky Way: a soft diagonal band
        band = (dx * math.sin(ma) + dy * math.cos(ma))
        mw = math.exp(-(band / 0.20) ** 2) * (0.5 + 0.5 * math.sin(dx * 5 + dy * 3)) * smooth(1.0, 0.2, r)
        nv = npx[int(x), int(y)] / 255.0
        n_ = nv * 0.9 + mw * 0.55
        rr = base[0] + 38 * n_ + 8 * mw
        gg = base[1] + 30 * n_ + 14 * mw
        bb = base[2] + 62 * n_ + 26 * mw
        d = (rnd.random() - 0.5) * 2.2
        return rr + d, gg + d, bb + d
    return vfield((S, S), f)


def stars(S, Z, r_in, r_out, count, seed, alpha=1.0, with_lines=False):
    """Star layer (RGBA, transparent): points with soft glow, a few with a four-point glint."""
    c = S / 2
    rnd = random.Random(seed)
    k = SS
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cols = [(255, 255, 255), (200, 220, 255), (255, 236, 200), (170, 200, 255)]
    pts = []
    for _ in range(count):
        a = rnd.uniform(0, 2 * math.pi)
        r = math.sqrt(rnd.uniform((r_in / r_out) ** 2, 1.0)) * r_out
        x, y = c + r * math.cos(a), c + r * math.sin(a)
        sz = rnd.choice([0.45, 0.55, 0.7, 0.9, 1.2])
        col = rnd.choice(cols)
        al = int(rnd.randint(110, 255) * alpha)
        d.ellipse([(x - sz * Z) * k, (y - sz * Z) * k, (x + sz * Z) * k, (y + sz * Z) * k], fill=col + (al,))
        if sz >= 1.2:
            pts.append((x, y))
    gl = im.filter(ImageFilter.GaussianBlur(1.6 * Z * k))
    gl.putalpha(gl.getchannel("A").point(lambda v: min(255, int(v * 0.9))))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(gl)
    out.alpha_composite(im)
    d = ImageDraw.Draw(out)
    for x, y in pts[:7]:  # glints
        L = rnd.uniform(3.5, 6.5) * Z
        for dx, dy in ((1, 0), (0, 1)):
            d.line([(x - dx * L) * k, (y - dy * L) * k, (x + dx * L) * k, (y + dy * L) * k], fill=(255, 250, 235, int(120 * alpha)), width=max(1, round(0.5 * Z * k)))
    if with_lines:  # two faint constellations
        for chain in ([(-62, -34), (-40, -52), (-20, -40), (-4, -58), (18, -46)], [(46, 18), (66, 30), (58, 52), (82, 62)]):
            pp = [(c + a * Z, c + b * Z) for a, b in chain]
            d.line([(x * k, y * k) for x, y in pp], fill=GOLD_L + (70,), width=max(1, round(0.7 * Z * k)))
            for x, y in pp:
                d.ellipse([(x - 1.6 * Z) * k, (y - 1.6 * Z) * k, (x + 1.6 * Z) * k, (y + 1.6 * Z) * k], fill=(255, 244, 214, 235))
                d.ellipse([(x - 3.4 * Z) * k, (y - 3.4 * Z) * k, (x + 3.4 * Z) * k, (y + 3.4 * Z) * k], outline=GOLD_L + (80,), width=max(1, round(0.6 * Z * k)))
    return fin(out, S)


def slot_mask(S, Z, k=K, grow=0.0):
    c = S / 2
    m = Image.new("L", (S * k, S * k), 0)
    d = ImageDraw.Draw(m)
    r0, r1 = (SLOT[0] - grow) * Z, (SLOT[1] + grow) * Z
    n = 40
    outer = [polar(c * k, c * k, r1 * k, -SPAN + 2 * SPAN * i / n) for i in range(n + 1)]
    inner = [polar(c * k, c * k, r0 * k, SPAN - 2 * SPAN * i / n) for i in range(n + 1)]
    d.polygon(outer + inner, fill=255)
    rm = (r0 + r1) / 2
    for a in (-SPAN, SPAN):
        x, y = polar(c, c, rm, a)
        circle(d, x, y, (r1 - r0) / 2, k, fill=255)
    return m


def cover_layer(S, Z):
    """Steel disc over the satellites' orbit: concentric snailing, bevelled edges, a slot cut across the top."""
    c = S / 2
    k = K
    ring = Image.new("L", (S * k, S * k), 0)
    rd = ImageDraw.Draw(ring)
    circle(rd, c, c, COVER[1] * Z, k, fill=255)
    circle(rd, c, c, COVER[0] * Z, k, fill=0)
    m = ImageChops.subtract(ring, slot_mask(S, Z, k))
    groove = Image.new("L", (S * k, S * k), 0)
    gd = ImageDraw.Draw(groove)
    circle(gd, c, c, 150.6 * Z, k, fill=255)
    circle(gd, c, c, 149.0 * Z, k, fill=0)
    m_rel = ImageChops.subtract(m, ImageChops.multiply(groove, m))

    def f(x, y):
        r = math.hypot(x - c, y - c) / Z
        t = 0.5 + 0.5 * math.sin(r * 2.6)
        a = math.atan2(y - c, x - c)
        lit = 0.5 + 0.5 * math.cos(a + math.radians(135))
        v = 0.62 + 0.07 * t + 0.20 * lit
        return (92 * v + 8, 108 * v + 10, 148 * v + 14)
    base = vfield((S, S), f).resize((S * k, S * k), Image.BICUBIC)
    rel = relief(m_rel, 1.3 * Z * k, 4.2)
    lay = fin(with_alpha(shade(base, rel, 1.2, 1.0), m), S)
    return drop(lay, 2, 4, 3.6, 215)


def floor_layer(S, Z):
    """Dark floor of the slot (perlage) that the satellites travel over."""
    m = slot_mask(S, Z, K, grow=3.0).resize((S, S), Image.LANCZOS)
    pl = perlage(S, (4, 8, 22), (60, 76, 128), spacing=4.0 * Z, rad=3.0 * Z, alpha=30)
    out = pl.convert("RGBA")
    out.putalpha(m)
    return out


def numeral_font(Z, size):
    return font("Fraunces", size * Z * 3, wght=640, opsz=36)


def satellite(S, Z):
    """One satellite on a canvas of its own: the bezelled enamel disc."""
    k = 6
    R = RSAT * Z
    n = int((RSAT * 2 + 24) * Z) // 2 * 2 + 2
    cx = cy = n / 2
    im = Image.new("RGBA", (n * k, n * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # steel bezel
    d.ellipse([(cx - R) * k, (cy - R) * k, (cx + R) * k, (cy + R) * k], fill=(120, 124, 134, 255))
    steps = 14
    for i in range(steps):
        t = i / (steps - 1)
        rr = R * (1.0 - 0.11 * t)
        g = mix((110, 116, 130), (250, 252, 255), t ** 0.9)
        ox, oy = -0.02 * R * t, -0.04 * R * t
        d.ellipse([(cx + ox - rr) * k, (cy + oy - rr) * k, (cx + ox + rr) * k, (cy + oy + rr) * k], fill=tuple(int(v) for v in g) + (255,))
    ri = R * 0.85
    d.ellipse([(cx - ri) * k, (cy - ri) * k, (cx + ri) * k, (cy + ri) * k], fill=(150, 144, 128, 255))
    for i in range(16):  # enamel dome, softly lit
        t = i / 15
        rr = ri * (0.99 - 0.55 * t)
        ox, oy = -0.1 * ri * t, -0.12 * ri * t
        g = mix((222, 214, 192), (253, 249, 238), t ** 0.8)
        d.ellipse([(cx + ox - rr) * k, (cy + oy - rr) * k, (cx + ox + rr) * k, (cy + oy + rr) * k], fill=tuple(int(v) for v in g) + (255,))
    return drop(fin_to(im, (n, n)), 1, 3, 2.4, 170)


def arrow(S, Z):
    """The gold minute arrow of the leading satellite, drawn above the steel so it reaches the scale.
    Returns a sprite whose tip is at the top; its foot sits on the satellite's bezel."""
    k = 6
    w, h = round(18 * Z), round((184.0 - RO - RSAT + 2) * Z)
    im = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    tip, left, right, foot = (w / 2, 0), (w / 2 - 6.8 * Z, h), (w / 2 + 6.8 * Z, h), (w / 2, h - 2.5 * Z)
    for pts, col in (([tip, left, foot], (255, 228, 150)), ([tip, right, foot], (178, 134, 62))):
        d.polygon([(x * k, y * k) for x, y in pts], fill=col + (255,))
    return fin_to(im, (w, h))


def numeral(Z, text):
    """The hour figure alone, centred, so it can stay upright while its satellite travels."""
    n = int(RSAT * 2 * Z) // 2 * 2
    t = Image.new("RGBA", (n * 3, n * 3), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((n * 1.5, n * 1.5), text, font=numeral_font(Z, 29 if len(text) < 2 else 27), fill=(12, 20, 52, 255), anchor="mm")
    return fin_to(t, (n, n))


def track_layer(S, Z, night=False):
    """The printed 0-60 minute arc: 120 degrees across the top, outside the steel disc.
    night: the quarter figures only, over the same ticks."""
    c = S / 2
    k = SS
    im, d = canvas(S)
    r0 = 184.0 * Z
    for m in range(61):
        a = -60 + 2 * m
        five = m % 5 == 0
        x0, y0 = polar(c, c, r0, a)
        x1, y1 = polar(c, c, r0 + (10.5 if five else 6.0) * Z, a)
        d.line([x0 * k, y0 * k, x1 * k, y1 * k], fill=IVORY + (255 if five else 170,), width=round((2.2 if five else 1.0) * k))
    pts = [polar(c * k, c * k, r0 * k, -60 + 120 * i / 60) for i in range(61)]
    d.line(pts, fill=IVORY + (170,), width=round(1.1 * k))
    out = down(im, S)
    t = Image.new("RGBA", (S * 3, S * 3), (0, 0, 0, 0))
    td = ImageDraw.Draw(t)
    big = font("Fraunces", 18.5 * Z * 3, wght=660, opsz=18)
    small = font("Fraunces", 13 * Z * 3, wght=560, opsz=14)
    for m in range(0, 61, 5):
        quarter = m % 15 == 0
        if night and not quarter:
            continue
        x, y = polar(c * 3, c * 3, 206.0 * Z * 3, -60 + 2 * m)
        td.text((x, y), str(m), font=big if quarter else small, fill=IVORY + (255 if quarter else 220,), anchor="mm")
    out.alpha_composite(down(t, S))
    return out


def compass_star(S, Z):
    """An applied gold eight-point star with faceted rays and a ruby at its heart."""
    c = S / 2
    cx, cy = c + STAR_P[0] * Z, c + STAR_P[1] * Z
    k = 6
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    light = (-0.5, -0.62, 0.6)
    ll = math.sqrt(sum(v * v for v in light))
    for i in range(8):
        long_ = i % 2 == 0
        a = i * 45
        L = (34 if long_ else 22) * Z
        wd = (9.0 if long_ else 6.5) * Z
        tip = polar(cx, cy, L, a)
        b = math.radians(a)
        ux, uy = math.sin(b), -math.cos(b)
        px, py = -uy, ux
        bl = (cx + px * wd, cy + py * wd)
        br = (cx - px * wd, cy - py * wd)
        for side, base in ((1, bl), (-1, br)):
            nx, ny = px * side, py * side
            n3 = (nx * 0.75, ny * 0.75, 0.66)
            lam = max(0.0, min(1.0, 0.5 + 0.62 * sum(p * q for p, q in zip(n3, light)) / ll))
            g = mix((120, 84, 30), (255, 232, 160), lam)
            d.polygon([(cx * k, cy * k), (tip[0] * k, tip[1] * k), (base[0] * k, base[1] * k)], fill=tuple(int(v) for v in g) + (255,))
        d.line([cx * k, cy * k, tip[0] * k, tip[1] * k], fill=(255, 244, 200, 200), width=max(1, round(0.5 * Z * k)))
    out = fin_to(im, (S, S))
    out = drop(out, 1.5, 3.5, 3.0, 190)
    cap = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    paste_c(cap, ruby(5.2 * Z), cx, cy)
    out.alpha_composite(cap)
    return out


def sec_recess(S, Z):
    c = S / 2
    cx, cy = c + SEC_P[0] * Z, c + SEC_P[1] * Z
    k = K
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    base = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    bd = ImageDraw.Draw(base)
    circle(bd, cx, cy, SEC_R * Z, k, fill=(5, 12, 34, 255))
    out.alpha_composite(fin(base, S))
    hole = Image.new("L", (S * k, S * k), 0)
    circle(ImageDraw.Draw(hole), cx, cy, SEC_R * Z, k, fill=255)
    sh = ImageChops.offset(ImageChops.invert(hole).filter(ImageFilter.GaussianBlur(4 * Z * k)), round(3 * Z * k), round(5 * Z * k))
    shl = Image.new("RGBA", hole.size, (0, 0, 0, 0))
    shl.putalpha(ImageChops.multiply(sh, hole).point(lambda v: int(v * 0.9)))
    out.alpha_composite(fin(shl, S))
    # ticks
    tk, td = canvas(S)
    for m in range(60):
        five = m % 5 == 0
        x0, y0 = polar(cx, cy, (SEC_R - (6.5 if five else 4.0)) * Z, m * 6)
        x1, y1 = polar(cx, cy, (SEC_R - 1.6) * Z, m * 6)
        td.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=IVORY + (235 if five else 130,), width=round((1.3 if five else 0.7) * SS))
    out.alpha_composite(down(tk, S))
    ring = Image.new("L", (S * k, S * k), 0)
    rd = ImageDraw.Draw(ring)
    circle(rd, cx, cy, (SEC_R + 3.4) * Z, k, fill=255)
    circle(rd, cx, cy, (SEC_R - 0.2) * Z, k, fill=0)
    bs = vfield((S, S), lambda x, y: mix((150, 156, 168), (246, 248, 252), 0.5 + 0.5 * math.cos(math.atan2(y - cy, x - cx) + math.radians(135)))).resize((S * k, S * k), Image.BICUBIC)
    out.alpha_composite(drop(fin(with_alpha(shade(bs, relief(ring, 1.0 * Z * k, 3.4), 1.15, 1.0), ring), S), 1, 2.5, 2.2, 170))
    return out


def sec_hand(n, Z):
    c = n / 2
    k = K
    im = Image.new("RGBA", (n * k, n * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    L, tail = 19 * Z, 7 * Z
    d.line(P([(c, c + tail), (c, c - L)]), fill=GOLD_L + (255,), width=round(1.3 * Z * k))
    d.polygon(P([(c - 1.4 * Z, c - L + 1), (c + 1.4 * Z, c - L + 1), (c, c - L - 3 * Z)]), fill=GOLD_L + (255,))
    circle(d, c, c + tail * 0.75, 2.8 * Z, k, fill=GOLD_L + (255,))
    circle(d, c, c, 3.4 * Z, k, fill=(250, 232, 170, 255))
    circle(d, c, c, 1.2 * Z, k, fill=(60, 40, 10, 255))
    return drop(fin_to(im, (n, n)), 1, 2, 1.4, 150)


def outer_ring(S, Z):
    """Thin polished rims at the edge and under the minute arc."""
    c = S / 2
    k = K
    m = Image.new("L", (S * k, S * k), 0)
    d = ImageDraw.Draw(m)
    circle(d, c, c, c - 0.5, k, fill=255)
    circle(d, c, c, c - 4.2 * Z, k, fill=0)
    base = vfield((S, S), lambda x, y: mix((130, 120, 90), (250, 236, 190), 0.5 + 0.5 * math.cos(math.atan2(y - c, x - c) + math.radians(135)))).resize((S * k, S * k), Image.BICUBIC)
    return fin(with_alpha(shade(base, relief(m, 1.0 * Z * k, 3.2), 1.1, 1.0), m), S)


def turned_down(im, level, gamma=1.0, light=None):
    """The same artwork dimmed by a smooth curve (no cut, so nothing breaks into pieces), optionally
    under an L light map."""
    im = im.convert("RGBA")
    rgb = im.convert("RGB")
    if light is not None:
        rgb = ImageChops.multiply(rgb, Image.merge("RGB", [light] * 3))
    out = rgb.point([round(255 * level * (v / 255) ** gamma) for v in range(256)] * 3).convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


def night_sky(S, Z, sky):
    """A faint blue glow in the middle of the night, running into true black with no edge."""
    c = S / 2

    def pool(x, y):
        r = math.hypot(x - c, y - c) / (115.0 * Z)
        return (255 * max(0.0, 1 - r * r) ** 1.3,) * 3
    lit = ImageChops.multiply(sky.convert("RGB"), field(S, pool, dither=1.4))
    return lit.point(lambda v: max(0, round(v * 0.62) - 3)).convert("RGBA")


def top_light(S, Z):
    """Light from above and left for the steel and the rim: strongest over the slot, gone below the middle."""
    c = S / 2

    def f(x, y):
        down_ = smooth(c - 120 * Z, c + 40 * Z, y)
        side = 1.0 - 0.35 * smooth(c - 150 * Z, c + 190 * Z, x)
        return (255 * (1 - down_) * side,) * 3
    return field(S, f, dither=0.8).convert("L")


def active(s):
    """1 while satellite s carries the current hour, else 0."""
    return f"(1 - clamp(([HOUR_0_11] + {s}) % 3, 0, 1))"


def sat_alpha(s, n):
    x = f"([HOUR_0_11] + {s + 1})"
    if n == 0:
        return f"255 * clamp(clamp({x}, 0, 1) * clamp(3 - {x}, 0, 1) + clamp({x} - 11, 0, 1), 0, 1)"
    return f"255 * clamp({x} - {3 * n - 1}, 0, 1) * clamp({3 * n + 3} - {x}, 0, 1)"


def build(S):
    Z = S / 438
    c = S / 2
    imgs = {"sky": sky_image(S, Z)}
    imgs["stars_out"] = stars(S, Z, 184 * Z, c, 150, 3)
    imgs["stars_in"] = stars(S, Z, 0, 111 * Z, 130, 8, with_lines=True)
    imgs["floor"] = floor_layer(S, Z)
    imgs["cover"] = cover_layer(S, Z)
    imgs["rim"] = outer_ring(S, Z)
    imgs["track"] = track_layer(S, Z)
    imgs["star"] = compass_star(S, Z)
    imgs["secdial"] = sec_recess(S, Z)
    ns = int(2 * SEC_R * Z) // 2 * 2
    imgs["sec_h"] = sec_hand(ns, Z)
    imgs["sat"] = satellite(S, Z)
    imgs["arrow"] = arrow(S, Z)
    for h in range(1, 13):
        imgs[f"num_{h}"] = numeral(Z, str(h))

    # always-on: the same dial with the lights down
    light = top_light(S, Z)
    imgs["aod_sky"] = night_sky(S, Z, imgs["sky"])
    imgs["aod_stars"] = turned_down(imgs["stars_in"], 0.55)
    imgs["aod_cover"] = turned_down(imgs["cover"], 0.72, 2.2, light)
    imgs["arrow_aod"] = turned_down(imgs["arrow"], 0.84)
    imgs["aod_track"] = turned_down(track_layer(S, Z, night=True), 0.8)
    imgs["aod_star"] = turned_down(imgs["star"], 0.5, 1.2)
    imgs["sat_aod"] = turned_down(imgs["sat"], 0.84)

    # satellite s sits at -60 + 120 * (hour + s) + 2 * minutes degrees and shows only while in the slot.
    # Its disc turns with it; the figure counter-turns to stay upright. The waiting and leaving
    # satellites are held back, so the one that tells the time is the bright one.
    nb = imgs["sat"].width
    nn = imgs["num_1"].width
    def orbit(s, night):
        ang = f"-60 + 120 * ([HOUR_0_11] + {s}) + 2 * ([MINUTE]" + (")" if night else " + [SECOND] / 60)")
        level = f"255 * {active(s)}" if night else f"(105 + 150 * {active(s)})"
        px, py = round(c - nb / 2), round(c - RO * Z - nb / 2)
        qx, qy = round(c - nn / 2), round(c - RO * Z - nn / 2)
        kids = [f'<PartImage x="{px}" y="{py}" width="{nb}" height="{nb}">'
                f'<Transform target="alpha" value="{xml_escape(level)}"/><Image resource="{"sat_aod" if night else "sat"}"/></PartImage>']
        for n in range(4):
            a = f"({sat_alpha(s, n)}) * {level} / 255"
            h = _hour(s, n)
            kids.append(f'<PartImage x="{qx}" y="{qy}" width="{nn}" height="{nn}" pivotX="0.5" pivotY="0.5">'
                        f'<Transform target="angle" value="{xml_escape(f"0 - ({ang})")}"/>'
                        f'<Transform target="alpha" value="{xml_escape(a)}"/><Image resource="num_{h}{"_a" if night else ""}"/></PartImage>')
        return (f'<Group name="{"night" if night else "day"}_sat{s}" x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">'
                f'<Transform target="angle" value="{xml_escape(ang)}"/>' + "".join(kids) + '</Group>')
    aw, ah = imgs["arrow"].size
    ax, ay = round(c - aw / 2), round(c - 184.0 * Z)

    def pointer(s, night):
        ang = f"-60 + 120 * ([HOUR_0_11] + {s}) + 2 * ([MINUTE]" + (")" if night else " + [SECOND] / 60)")
        return (f'<Group name="{"night" if night else "day"}_arrow{s}" x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">'
                f'<Transform target="angle" value="{xml_escape(ang)}"/>'
                f'<PartImage x="{ax}" y="{ay}" width="{aw}" height="{ah}"><Transform target="alpha" value="{xml_escape(f"255 * {active(s)}")}"/>'
                f'<Image resource="{"arrow_aod" if night else "arrow"}"/></PartImage></Group>')
    for h in range(1, 13):
        imgs[f"num_{h}_a"] = turned_down(imgs[f"num_{h}"], 0.84)
    sats = [orbit(s, False) for s in range(3)]
    sats_aod = [orbit(s, True) for s in range(3)]
    star_expr = "([HOUR_0_11] * 60 + [MINUTE]) * 0.5"
    sexpr, sanim = sec_spin(1)
    scx, scy = round(c + SEC_P[0] * Z), round(c + SEC_P[1] * Z)
    scene = "\n    ".join([
        group("active", S, [
            full_image("sky", S),
            full_image("stars_out", S),
            rotating("stars_in", S, star_expr),
            full_image("floor", S),
            *sats,
            full_image("cover", S),
            full_image("rim", S),
            full_image("track", S),
            *[pointer(s, False) for s in range(3)],
            full_image("star", S),
            full_image("secdial", S),
            place_rot("sec_h", scx, scy, ns, sexpr, sanim),
        ], "active"),
        group("ambient", S, [
            full_image("aod_sky", S),
            rotating("aod_stars", S, star_expr),
            full_image("aod_cover", S),
            *sats_aod,
            full_image("aod_track", S),
            *[pointer(s, True) for s in range(3)],
            full_image("aod_star", S),
        ], "ambient"),
    ])
    # preview at 10:08:32: hour 10 -> satellite s with (h + s) % 3 == 0 is s=2 (angle -60 + 120*12 + 16.5)
    pv = imgs["sky"].convert("RGBA")
    pv.alpha_composite(imgs["stars_out"])
    pv.alpha_composite(imgs["stars_in"].rotate(-(10 * 60 + 8) * 0.5, resample=Image.BICUBIC))
    pv.alpha_composite(imgs["floor"])
    hh, mm = 10, 8 + 32 / 60
    for s in range(3):
        ang = -60 + 120 * (hh + s) + 2 * mm
        a = 255 if (hh + s) % 3 == 0 else 105
        for n in range(4):
            x = hh + s + 1
            if (1 <= x <= 2 or x >= 12) if n == 0 else (3 * n <= x < 3 * n + 3):
                lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
                lay.alpha_composite(imgs["sat"], (round(c - nb / 2), round(c - RO * Z - nb / 2)))
                lay = lay.rotate(-ang, resample=Image.BICUBIC)
                ux, uy = polar(c, c, RO * Z, ang)
                lay.alpha_composite(imgs[f"num_{_hour(s, n)}"], (round(ux - nn / 2), round(uy - nn / 2)))
                lay.putalpha(lay.getchannel("A").point(lambda v: v * a // 255))
                pv.alpha_composite(lay)
    for key in ("cover", "rim", "track", "star", "secdial"):
        pv.alpha_composite(imgs[key])
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    lay.alpha_composite(imgs["arrow"], (ax, ay))
    pv.alpha_composite(lay.rotate(-(-60 + 2 * mm), resample=Image.BICUBIC))
    g = imgs["sec_h"].rotate(-32 * 6, resample=Image.BICUBIC)
    pv.alpha_composite(g, (scx - g.width // 2, scy - g.height // 2))
    return {"images": imgs, "scene": scene, "preview": circle_clip(pv).convert("RGB")}
