"""Skeleton: an openworked dial that shows the movement. Ruthenium bridges with polished bevels
(anglage) and Cotes de Geneve stripes, ruby jewels in gold chatons, heat-blued screws, and gold and steel
wheels with teeth and spokes on a perlage plate. Everything turns, each at its own speed and
direction: the balance once a minute (the seconds), the centre wheel once an hour with the minute
hand, the barrel and third wheel meshing with it, a ratchet wheel and an escape wheel counter-
rotating. Slim skeletonised hands with a pale lume strip float above it all."""
from faces.lib import *
from faces.lib import _col
from faces.guilloche import night_hand

NAME = "Skeleton"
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


PLATE = (13, 14, 18)
GOLD = ((112, 80, 34), (240, 200, 118))
STEEL = ((112, 118, 130), (238, 242, 250))
RUTH = (122, 130, 148)  # bridge colour

# wheels: name -> (teeth, pitch radius, module, centre (dx, dy) from the dial centre, spin deg/s, ccw, style)
M = 2.5
CW_N, CW_R = 48, 60.0
BAR_N, BAR_R = 36, 45.0
TW_N, TW_R = 24, 30.0
PHI_BAR, PHI_TW = 300.0, 70.0
D_BAR, D_TW = CW_R + BAR_R, CW_R + TW_R


def _pos(phi, d):
    a = math.radians(phi)
    return (d * math.sin(a), -d * math.cos(a))


BAR_P, TW_P = _pos(PHI_BAR, D_BAR), _pos(PHI_TW, D_TW)
W_CENTRE = 0.1                 # deg/s: once an hour, with the minute hand
W_BAR = W_CENTRE * CW_N / BAR_N
W_TW = W_CENTRE * CW_N / TW_N
# meshing phases: the centre wheel has a tooth facing each partner
TH_CW = 0.0
TH_BAR = mesh_phase(PHI_BAR, TH_CW, CW_N, BAR_N)
TH_TW = mesh_phase(PHI_TW, TH_CW, CW_N, TW_N)
BAL_P = (0.0, 114.0)
ESC_P = (96.0, 62.0)
TOP_P = (-10.0, -118.0)
RAT_P = (-92.0, 84.0)


def _gear_specs():
    # (res, N, rp, spokes, rim, hub, sw, centre, rate, ccw, theta0, pointed, palette)
    return [
        ("g_centre", CW_N, CW_R, 5, 5.0, 15.0, 4.2, (0, 0), W_CENTRE, False, 0.0, False, GOLD),
        ("g_barrel", BAR_N, BAR_R, 3, 7.5, 17.0, 8.0, BAR_P, W_BAR, True, TH_BAR, False, GOLD),
        ("g_third", TW_N, TW_R, 4, 4.0, 7.0, 3.6, TW_P, W_TW, True, TH_TW, False, GOLD),
        ("g_ratchet", 30, 37.5, 3, 4.0, 9.0, 4.0, RAT_P, 0.5, False, 12.0, True, STEEL),
        ("g_top", 28, 35.0, 4, 4.0, 8.0, 3.6, TOP_P, 0.25, True, 5.0, False, GOLD),
        ("g_escape", 15, 21.0, 5, 2.4, 5.0, 2.2, ESC_P, 3.0, True, 0.0, True, STEEL),
    ]


def balance_sprite(Z):
    """Balance wheel: gold rim with 12 screws, three spokes, blued hairspring. Rotation-safe lighting."""
    R = 46.0 * Z
    n = int(2 * (R + 4 * Z) / 2 + 1) * 2
    c = n * K / 2
    mask = Image.new("L", (n * K, n * K), 0)
    d = ImageDraw.Draw(mask)
    circle(d, c / K, c / K, R, fill=255)
    circle(d, c / K, c / K, R - 4.6 * Z, fill=0)
    for a in (0, 120, 240):
        x, y = polar(c, c, (R - 3) * K, a + 20)
        d.line([c, c, x, y], fill=255, width=round(3.8 * Z * K))
    circle(d, c / K, c / K, 7.0 * Z, fill=255)
    circle(d, c / K, c / K, 2.2 * Z, fill=0)
    spr = metal_sprite(mask, n, *GOLD)
    # hairspring: archimedean spiral in heat-blued steel
    sp = Image.new("RGBA", (n * 4, n * 4), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sp)
    turns, r0, r1 = 8.0, 8.5 * Z, 38.0 * Z
    pts = []
    for i in range(0, 721):
        t = i / 720
        a = t * turns * 2 * math.pi
        r = (r0 + (r1 - r0) * t) * 4
        pts.append((n * 2 + r * math.cos(a), n * 2 + r * math.sin(a)))
    sd.line(pts, fill=(96, 148, 245, 230), width=max(1, round(1.5 * Z * 4)), joint="curve")
    sp = fin_to(sp, (n, n))
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    out.alpha_composite(sp)
    out.alpha_composite(spr)
    # rim weight screws
    for i in range(12):
        x, y = polar(n / 2, n / 2, R - 2.3 * Z, i * 30 + 15)
        paste_c(out, screw(1.9 * Z, ang=i * 30 + 15, blue=False), x, y)
    # collet
    paste_c(out, screw(4.2 * Z, ang=40, blue=False), n / 2, n / 2)
    return out, n


def plate_image(S, Z):
    c = S / 2
    bg = perlage(S, PLATE, (96, 100, 112), spacing=4.4 * Z, rad=3.3 * Z, alpha=34).convert("RGB")
    vg = Image.new("L", (S, S), 0)
    # vignette + gentle light pool upper left
    def f(x, y):
        r = math.hypot(x - c, y - c) / c
        glow = max(0.0, 1 - math.hypot(x - c * 0.8, y - c * 0.7) / (c * 1.1))
        return (0, 0, 0)
    px = bg.load()
    for y in range(S):
        for x in range(S):
            r = math.hypot(x - c, y - c) / c
            glow = max(0.0, 1 - math.hypot(x - c * 0.85, y - c * 0.75) / (c * 1.0))
            t = 0.62 + 0.55 * glow - 0.55 * max(0.0, r - 0.55) ** 1.4
            R, G, B = px[x, y]
            px[x, y] = (_c(R * t), _c(G * t), _c(B * t))
    return bg


def ring_image(S, Z):
    """Chapter flange: satin ring with bevelled edges, printed minute track and applied batons."""
    c = S / 2
    ro, ri = S * 0.499, S * 0.405
    m = Image.new("L", (S * K, S * K), 0)
    d = ImageDraw.Draw(m)
    circle(d, c, c, ro, fill=255)
    circle(d, c, c, ri, fill=0)
    base = vfield((S, S), lambda x, y: mix((27, 29, 36), (40, 43, 53), 0.5 + 0.5 * math.sin(math.atan2(y - c, x - c) * 520))).resize((S * K, S * K), Image.BICUBIC)
    rel = relief(m, 1.5 * Z * K, 2.6)
    ring = with_alpha(shade(base, rel, 1.0, 0.9), m)
    out = fin(ring, S)
    # printed track
    tk, td = canvas(S)
    for i in range(60):
        five = i % 5 == 0
        r0 = S * (0.462 if five else 0.472)
        r1 = S * 0.491
        x0, y0 = polar(c, c, r0, i * 6)
        x1, y1 = polar(c, c, r1, i * 6)
        td.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(236, 238, 244, 235 if five else 130), width=round((1.7 if five else 0.9) * Z * SS))
    out.alpha_composite(down(tk, S))
    out.alpha_composite(baton_layer(S, Z))
    return out


def baton_layer(S, Z, shadow=150):
    """The applied batons with their bevel."""
    c = S / 2
    bm = Image.new("L", (S * K, S * K), 0)
    bd = ImageDraw.Draw(bm)
    for h in range(12):
        w = 5.4 * Z if h % 3 else 7.2 * Z
        L0, L1 = S * 0.417, S * 0.454
        a = math.radians(h * 30)
        ux, uy = math.sin(a), -math.cos(a)
        px_, py_ = -uy, ux
        offs = (-1.0, 1.0) if h == 0 else (0.0,)
        for o in offs:
            ww = w * (0.55 if h == 0 else 1)
            sx, sy = px_ * o * ww * 0.85, py_ * o * ww * 0.85
            pts = [(c + ux * L0 + px_ * ww / 2 + sx, c + uy * L0 + py_ * ww / 2 + sy), (c + ux * L1 + px_ * ww / 2 + sx, c + uy * L1 + py_ * ww / 2 + sy),
                   (c + ux * L1 - px_ * ww / 2 + sx, c + uy * L1 - py_ * ww / 2 + sy), (c + ux * L0 - px_ * ww / 2 + sx, c + uy * L0 - py_ * ww / 2 + sy)]
            bd.polygon(P(pts), fill=255)
    brel = relief(bm, 1.0 * Z * K, 3.4)
    bat = with_alpha(shade(flat((S * K, S * K), (206, 210, 220)), brel, 1.0, 0.75), bm)
    bat = fin(bat, S)
    return drop(bat, 1, 2, 1.6, shadow) if shadow else bat


def taper(d, p0, p1, w0, w1):
    a = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    nx, ny = -math.sin(a), math.cos(a)
    pts = [(p0[0] + nx * w0 / 2, p0[1] + ny * w0 / 2), (p1[0] + nx * w1 / 2, p1[1] + ny * w1 / 2),
           (p1[0] - nx * w1 / 2, p1[1] - ny * w1 / 2), (p0[0] - nx * w0 / 2, p0[1] - ny * w0 / 2)]
    d.polygon(P(pts), fill=255)
    circle(d, p0[0], p0[1], w0 / 2, fill=255)
    circle(d, p1[0], p1[1], w1 / 2, fill=255)


def _rp(r, a):
    t = math.radians(a)
    return (r * math.sin(t), -r * math.cos(t))


def _arc(r, a0, a1, n=18):
    return [_rp(r, a0 + (a1 - a0) * i / n) for i in range(n + 1)]


GEAR_LEVEL = 0.52        # always-on brightness of the wheels
NIGHT_GAMMA = 2.6
BRIDGE_LEVEL = 0.52      # and of the bridges over them

RA = 160.0  # radius of the bridge frame
# each bridge: paths (polylines with a width), bosses (centre, radius), screws, jewels, stripe angle
BRIDGES = [
    dict(paths=[(_arc(RA, 238, 320), 16), ([_rp(RA, 300), BAR_P], 17), ([_rp(RA, 228), RAT_P], 14)],
         bosses=[(BAR_P, 22), (RAT_P, 14), (_rp(RA, 238), 11), (_rp(RA, 320), 11)], screws=[_rp(RA, 238), _rp(RA, 320)], jewels=[BAR_P, RAT_P], ang=36),
    dict(paths=[(_arc(RA, 38, 128), 16), ([_rp(RA, 70), TW_P], 14), ([_rp(RA, 123), ESC_P], 12)],
         bosses=[(TW_P, 15), (ESC_P, 14), (_rp(RA, 38), 11), (_rp(RA, 128), 11)], screws=[_rp(RA, 38), _rp(RA, 128)], jewels=[TW_P, ESC_P], ang=112),
    dict(paths=[(_arc(RA, 154, 206), 16), ([_rp(RA, 164), BAL_P], 14), ([_rp(RA, 196), BAL_P], 14)],
         bosses=[(BAL_P, 20), (_rp(RA, 154), 11), (_rp(RA, 206), 11)], screws=[_rp(RA, 154), _rp(RA, 206)], jewels=[BAL_P], ang=150),
    dict(paths=[(_arc(RA, 348, 374), 15), ([_rp(RA, 352), TOP_P], 13)],
         bosses=[(TOP_P, 14), (_rp(RA, 348), 10), (_rp(RA, 14), 10)], screws=[_rp(RA, 348), _rp(RA, 14)], jewels=[TOP_P], ang=8),
]


def bridges(S, Z):
    """All bridges: ruthenium with Cotes de Geneve, chamfered (anglage), blued screws and ruby jewels."""
    c = S / 2

    def Q(p):
        return (c + p[0] * Z, c + p[1] * Z)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ruby_sp = ruby(7.4 * Z)
    jewels = []
    for br in BRIDGES:
        m = Image.new("L", (S * K, S * K), 0)
        d = ImageDraw.Draw(m)
        for pts, w in br["paths"]:
            for p0, p1 in zip(pts, pts[1:]):
                capsule(d, Q(p0), Q(p1), w * Z)
        for p, r in br["bosses"]:
            circle(d, Q(p)[0], Q(p)[1], r * Z, fill=255)
        m = round_corners(m, 2.0 * Z * K)
        stripes_img = stripes((S, S), br["ang"], 5.0 * Z, 0.76, 1.08).resize((S * K, S * K), Image.BICUBIC)
        base = ImageChops.multiply(flat((S * K, S * K), RUTH), stripes_img)
        rel = relief(m, 1.3 * Z * K, 4.6)
        lay = fin(with_alpha(shade(base, rel, 1.25, 1.0), m), S)
        out.alpha_composite(drop(lay, 2, 4, 3.4, 190))
        for sp in br["screws"]:
            x, y = Q(sp)
            sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
            ImageDraw.Draw(sh).ellipse([x - 4 * Z + 1, y - 4 * Z + 2, x + 4 * Z + 1, y + 4 * Z + 2], fill=(0, 0, 0, 160))
            out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(1.2)))
            paste_c(out, screw(4.3 * Z, ang=(x * 7 + y * 3) % 180), x, y)
        jewels += br["jewels"]
    for p in jewels:
        x, y = Q(p)
        sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([x - 7.4 * Z + 1, y - 7.4 * Z + 2, x + 7.4 * Z + 1, y + 7.4 * Z + 2], fill=(0, 0, 0, 170))
        out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(1.6)))
        paste_c(out, ruby_sp, x, y)
    return out


def skel_hand(S, Z, L, w, tail, shoulder, night=False):
    """Skeleton hand pointing at 12 about the centre: polished frame, a lume blade filling it and a dark
    seam between, so it reads as one solid hand over the movement. night: the bare hand, to be dimmed."""
    c = S / 2
    pts = [(c, c - L), (c + w / 2, c - L * shoulder), (c + w * 0.24, c + tail), (c - w * 0.24, c + tail), (c - w / 2, c - L * shoulder)]
    m = Image.new("L", (S * K, S * K), 0)
    ImageDraw.Draw(m).polygon(P(pts), fill=255)
    m = round_corners(m, 0.9 * K)
    inner = erode(m, 8.0 * Z * K)
    ol = ImageChops.subtract(m, inner)
    rel = relief(ol, 0.8 * Z * K, 3.2)
    metal = flat((S * K, S * K), (232, 236, 244))
    lay = with_alpha(shade(metal, rel, 1.0, 0.95), ol)
    seam = with_alpha(flat((S * K, S * K), (16, 18, 24)), m)
    fillm = erode(inner, 3.2 * Z * K)
    seam.alpha_composite(with_alpha(flat((S * K, S * K), (228, 242, 204)), fillm))
    lay = Image.alpha_composite(seam, lay)
    if night:
        return fin(lay, S)
    halo = Image.new("RGBA", m.size, (0, 0, 0, 0))
    halo.paste((0, 0, 0, 170), (0, 0), dilate(m, 4.2 * Z * K))
    lay = Image.alpha_composite(halo, lay)
    lay = fin(lay, S)
    return drop(lay, 1.5, 3, 2.6, 200)


# ---------------------------------------------------------------- always-on


def moonlit(im, level, centre=None):
    """The same metal with the lights down: the whole part scaled by one level under a soft light from
    the upper left, with no brightness cut, so every part stays whole.
    centre: (x0, y0, S) of a sprite on the S x S dial."""
    im = im.convert("RGBA")
    if centre is not None:
        x0, y0, S = centre
        light = _night_light(S).crop((x0, y0, x0 + im.width, y0 + im.height))
    else:
        light = _night_light(im.width)
    out = ImageChops.multiply(im.convert("RGB"), Image.merge("RGB", [light] * 3))
    # a smooth curve, not a cut: bright bevels and teeth stay, the flat metal sinks towards black
    out = out.point(lambda v: round(255 * level * (v / 255) ** NIGHT_GAMMA)).convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


_LIGHTS = {}


def _night_light(S):
    if S not in _LIGHTS:
        def f(x, y):
            d = math.hypot(x - S * 0.3, y - S * 0.26) / S
            return (255 * max(0.7, 1.0 - 0.5 * d),) * 3
        _LIGHTS[S] = field(S, f, dither=0.0).convert("L")
    return _LIGHTS[S]


def cap_image(S, Z):
    c = S / 2
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    paste_c(lay, screw(10 * Z, ang=0, blue=False), c, c)
    paste_c(lay, ruby(5.2 * Z), c, c)
    return drop(lay, 1, 2, 2.2, 170)


def _at(rate, th, ccw, t):
    T = t[0] * 3600 + t[1] * 60 + t[2]
    return th + (-1 if ccw else 1) * T * rate


def build(S):
    Z = S / 438
    c = S / 2
    imgs = {}
    imgs["plate"] = plate_image(S, Z)
    imgs["ring"] = ring_image(S, Z)
    imgs["bridges"] = bridges(S, Z)
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    scene_gears = []
    prev_items = []
    for res, N, rp, spokes, rim, hub, sw, cen, rate, ccw, th0, pointed, pal in _gear_specs():
        mk, n = gear_mask(N, rp * Z, M * Z if not pointed or N > 20 else 3.0 * Z, rim * Z, hub * Z, spokes, sw * Z, pointed=pointed)
        imgs[res] = metal_sprite(mk, n, *pal)
        cx, cy = round(c + cen[0] * Z), round(c + cen[1] * Z)
        sh.alpha_composite(disc_shadow(sh, cx, cy, (rp + 2) * Z))
        expr, anim = spin(rate, th0, ccw)
        scene_gears.append(place_rot(res, cx, cy, n, expr, anim))
        prev_items.append((res, cx, cy, _at(rate, th0, ccw, (10, 8, 32))))
    spr, n = balance_sprite(Z)
    imgs["balance"] = spr
    n_bal = n
    bx, by = round(c + BAL_P[0] * Z), round(c + BAL_P[1] * Z)
    sh.alpha_composite(disc_shadow(sh, bx, by, 47 * Z))
    expr, anim = sec_spin(1)
    scene_gears.append(place_rot("balance", bx, by, n, expr, anim))
    prev_items.append(("balance", bx, by, 32 * 6))
    imgs["shadows"] = sh
    imgs["hour"] = skel_hand(S, Z, S * 0.27, S * 0.092, S * 0.075, 0.34)
    imgs["minute"] = skel_hand(S, Z, S * 0.405, S * 0.07, S * 0.085, 0.32)
    imgs["cap"] = cap_image(S, Z)

    # always-on: the same movement with the lights down, the batons and solid lumed hands
    night_gears = []
    for (res, N, rp, spokes, rim, hub, sw, cen, rate, ccw, th0, pointed, pal), (_, cx, cy, _ang) in zip(_gear_specs(), prev_items):
        n = imgs[res].width
        imgs[res + "_aod"] = moonlit(imgs[res], GEAR_LEVEL, (round(cx - n / 2), round(cy - n / 2), S))
        # turns by the minute only: nothing moves every second while the screen is dim
        t = "(([HOUR_0_11] * 60 + [MINUTE]) * 60)"
        night_gears.append(place_rot(res + "_aod", cx, cy, n, f"{th0:g} {'-' if ccw else '+'} {t} * {rate:.8g}"))
    imgs["balance_aod"] = moonlit(imgs["balance"], GEAR_LEVEL, (round(bx - n_bal / 2), round(by - n_bal / 2), S))
    night_gears.append(f'<PartImage x="{round(bx - n_bal / 2)}" y="{round(by - n_bal / 2)}" width="{n_bal}" height="{n_bal}"><Image resource="balance_aod"/></PartImage>')
    imgs["bridges_aod"] = moonlit(imgs["bridges"], BRIDGE_LEVEL)
    imgs["marks_aod"] = moonlit(baton_layer(S, Z, shadow=0), 0.95)
    for key, (L, w, tail, sh_) in (("hour", (0.27, 0.092, 0.075, 0.34)), ("minute", (0.405, 0.07, 0.085, 0.32))):
        imgs[key + "_aod"] = night_hand(skel_hand(S, Z, S * L, S * w, S * tail, sh_, night=True), lo=34, hi=214, halo=230)
    imgs["cap_aod"] = moonlit(cap_image(S, Z), 0.8)

    scene = "\n    ".join([
        group("active", S, [
            full_image("plate", S),
            full_image("shadows", S),
            *scene_gears,
            full_image("ring", S),
            full_image("bridges", S),
            hands(S, "hour", "minute"),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            *night_gears,
            full_image("bridges_aod", S),
            full_image("marks_aod", S),
            hands(S, "hour_aod", "minute_aod"),
            full_image("cap_aod", S),
        ], "ambient"),
    ])

    pv = imgs["plate"].convert("RGBA")
    pv.alpha_composite(imgs["shadows"])
    for res, cx, cy, ang in prev_items:
        g = imgs[res]
        pv.alpha_composite(g.rotate(-ang, resample=Image.BICUBIC), (round(cx - g.width / 2), round(cy - g.height / 2)))
    pv.alpha_composite(imgs["ring"])
    pv.alpha_composite(imgs["bridges"])
    for key, ang in (("hour", (10 % 12 + 8 / 60) * 30), ("minute", (8 + 32 / 60) * 6)):
        pv.alpha_composite(imgs[key].rotate(-ang, resample=Image.BICUBIC, center=(c, c)))
    pv.alpha_composite(imgs["cap"])
    return {"images": imgs, "scene": scene, "preview": circle_clip(pv).convert("RGB")}
