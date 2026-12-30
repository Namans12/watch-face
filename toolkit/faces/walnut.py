"""Walnut: a polished walnut-burl dial under deep lacquer. The figure is grown procedurally:
a swirling, folded grain that wraps round clusters of small knot "eyes", with dark mineral veins,
open pores and patches of light that shimmer across it. Thin rose-gold rim, slim applied batons
(doubled at twelve), dauphine hands, a hairline seconds and a small framed date at six.
Natural walnut or near-black ebony."""
from faces.lib import *
from faces.guilloche import (smooth, shadow, silhouette_shadow, facet_hand, metal_cap, tinted, mul,
                             shadow_part)

NAME = "Walnut"
CLOCK = "ANALOG"

THEMES = [
    ("Walnut", ["#ffffff"]),
    ("Ebony", ["#85808e"]),
]

K = SS
ROSE_LIT = [(0, "#fff3ea"), (0.45, "#f3c6ae"), (1, "#d99f85")]
ROSE_SHADE = [(0, "#c18a72"), (0.5, "#96604b"), (1, "#6e4231")]
ROSE_BAT = [(0, "#70402e"), (0.5, "#dca18a"), (1, "#fff0e6")]

# dark coffee -> chocolate -> walnut -> tobacco -> honey
WOOD = [(0.0, "#140803"), (0.22, "#2a1208"), (0.40, "#47210e"), (0.56, "#683516"), (0.72, "#8c4f22"), (0.86, "#ad6e33"), (1.0, "#cf9452")]


def _noise(M, cell, seed):
    """M x M smooth noise in -1..1 as a flat list (Pillow bicubic of a coarse random grid)."""
    rnd = random.Random(seed)
    n = int(M / cell) + 4
    small = Image.new("F", (n, n))
    small.putdata([rnd.uniform(-1, 1) for _ in range(n * n)])
    big = small.resize((int(n * cell) + 1, int(n * cell) + 1), Image.BICUBIC).crop((0, 0, M, M))
    return list(big.get_flattened_data() if hasattr(big, "get_flattened_data") else big.getdata())


def _fibre(M, cx, cy, seed):
    """Stretched noise (cells cx by cy pixels): sampled through the warp it becomes wood fibre."""
    rnd = random.Random(seed)
    nx, ny = int(M / cx) + 4, int(M / cy) + 4
    small = Image.new("F", (nx, ny))
    small.putdata([rnd.uniform(-1, 1) for _ in range(nx * ny)])
    big = small.resize((int(nx * cx) + 1, int(ny * cy) + 1), Image.BICUBIC).crop((0, 0, M, M))
    return list(big.get_flattened_data() if hasattr(big, "get_flattened_data") else big.getdata())


def _eyes(rnd):
    """Knot eyes in dial units (438): mostly in drifting clusters, a few loners."""
    out = []
    for _ in range(40):
        cx, cy = rnd.uniform(0, 438), rnd.uniform(0, 438)
        ang = rnd.uniform(0, math.pi)
        for _ in range(rnd.randint(5, 20)):
            a, b = rnd.gauss(0, 17), rnd.gauss(0, 9)
            out.append((cx + a * math.cos(ang) - b * math.sin(ang), cy + a * math.sin(ang) + b * math.cos(ang),
                        0.8 + rnd.random() ** 2.0 * 2.3))
    out += [(rnd.uniform(0, 438), rnd.uniform(0, 438), rnd.uniform(0.7, 2.0)) for _ in range(230)]
    return out


def burl(S):
    """The wood itself, painted at 2x and reduced."""
    M = S * 2
    u = M / 438.0  # pixels per dial unit
    rnd = random.Random(41)
    wxa, wya = _noise(M, 70 * u, 1), _noise(M, 70 * u, 2)
    wxb, wyb = _noise(M, 24 * u, 3), _noise(M, 24 * u, 4)
    wxc, wyc = _noise(M, 8 * u, 5), _noise(M, 8 * u, 6)
    big, mid, small = _noise(M, 92 * u, 7), _noise(M, 34 * u, 8), _noise(M, 13 * u, 9)
    fine, micro = _noise(M, 5 * u, 10), _noise(M, 1.6 * u, 11)
    veins, gate = _noise(M, 46 * u, 12), _noise(M, 60 * u, 13)
    shimmer = _noise(M, 30 * u, 14)
    fib = _fibre(M, 17 * u, 1.3 * u, 15)

    # every eye raises the growth-ring field around itself (so grain lines wrap it) and leaves a dark core
    bump = [0.0] * (M * M)
    core = [0.0] * (M * M)
    for ex, ey, er in _eyes(rnd):
        ex, ey, er = ex * u, ey * u, er * u
        R = int(er * 5) + 2
        sq = rnd.uniform(0.82, 1.2)  # eyes are a little oval
        for y in range(max(0, int(ey) - R), min(M, int(ey) + R)):
            for x in range(max(0, int(ex) - R), min(M, int(ex) + R)):
                d = math.hypot((x - ex) * sq, (y - ey) / sq) / er
                if d < 5:
                    i = y * M + x
                    bump[i] = max(bump[i], math.exp(-(d / 2.3) ** 2))
                    if d < 3.1:
                        v = 0.92 if d < 0.55 else 0.92 * max(0.0, 1 - (d - 0.55) / 0.75)
                        halo = -0.38 * math.exp(-((d - 1.5) / 0.42) ** 2) + 0.36 * math.exp(-((d - 2.3) / 0.36) ** 2)
                        val = v if v > 0 else halo
                        if abs(val) > abs(core[i]):
                            core[i] = val

    lut = [tuple(int(c) for c in ramp(WOOD, i / 511)) for i in range(512)]
    data = bytearray(M * M * 3)
    top = M - 1
    sin, pi = math.sin, math.pi
    i = 0
    for y in range(M):
        for x in range(M):
            X = int(x + (wxa[i] * 44 + wxb[i] * 17 + wxc[i] * 4.5) * u)
            Y = int(y + (wya[i] * 44 + wyb[i] * 17 + wyc[i] * 4.5) * u)
            X = 0 if X < 0 else top if X > top else X
            Y = 0 if Y < 0 else top if Y > top else Y
            j = Y * M + X
            # the eyes sit on the broad folds only, so they stay round
            X = int(x + (wxa[i] * 30 + wxb[i] * 6 + wxc[i] * 1.5) * u)
            Y = int(y + (wya[i] * 30 + wyb[i] * 6 + wyc[i] * 1.5) * u)
            X = 0 if X < 0 else top if X > top else X
            Y = 0 if Y < 0 else top if Y > top else Y
            e = Y * M + X
            b = bump[e]
            # growth rings: contour lines of the folded field, crowded round the eyes
            field_ = mid[j] * 1.7 + small[j] * 0.75 + big[j] * 2.2 + b * 1.25 + fine[j] * 0.16
            s = sin(field_ * pi * 3.1)
            line = 1 - (s if s > 0 else -s)
            line *= line
            line *= line * (0.35 + 0.65 * line)
            strength = 0.55 + 0.6 * small[i]
            strength = 0 if strength < 0 else strength
            # cloudy figure
            tone = 0.53 + 0.34 * big[j] + 0.17 * mid[i] + 0.07 * s + 0.09 * fine[j] + 0.05 * micro[i]
            tone += 0.20 * shimmer[j] * (0.5 + 0.5 * mid[j])
            tone -= 0.21 * line * strength
            tone += 0.13 * fib[j] * (0.7 + 0.5 * big[i])
            tone += 0.06 * b
            # dark mineral veins, only here and there
            v = veins[j] + 0.16 * fine[j]
            v = 1 - (v if v > 0 else -v) * 5.5
            if v > 0:
                g = gate[i] * 2.4 + 0.25
                if g > 0:
                    tone -= 0.42 * v * v * (g if g < 1 else 1)
            c = core[e]
            if c > 0:
                tone = tone * (1 - 0.95 * c) + 0.01 * c
            elif c < 0:
                tone -= 0.30 * c
            k = int(tone * 511)
            r, g_, bl = lut[0 if k < 0 else 511 if k > 511 else k]
            q = i * 3
            data[q] = r
            data[q + 1] = g_
            data[q + 2] = bl
            i += 1
    im = Image.frombytes("RGB", (M, M), bytes(data))
    # open pores: tiny dark flecks following no particular line
    d = ImageDraw.Draw(im, "RGBA")
    for _ in range(2600):
        x, y = rnd.uniform(0, M), rnd.uniform(0, M)
        a = rnd.uniform(-0.5, 0.5) + 0.7
        L = rnd.uniform(0.3, 1.5) * u
        d.line([x, y, x + L * math.cos(a), y + L * math.sin(a)], fill=(16, 6, 2, rnd.randint(70, 170)), width=max(1, round(0.55 * u)))
    return im.resize((S, S), Image.LANCZOS)


def lacquer(S):
    """Untinted gloss over the wood: a deep soft reflection from the upper left, a crisp window
    streak following the dome, and darkening toward the rim."""
    c = S / 2
    out = Image.new("RGBA", (S, S))
    px = out.load()
    rnd = random.Random(9)
    for y in range(S):
        for x in range(S):
            dx, dy = (x + 0.5 - c) / c, (y + 0.5 - c) / c
            r = math.hypot(dx, dy)
            sheen = 0.17 * math.exp(-((dx + 0.46) ** 2 + (dy + 0.52) ** 2) / 0.20)
            d2 = math.hypot(dx - 0.13, dy - 0.15)
            streak = 0.15 * smooth(0.95, 1.03, d2) * (1 - smooth(1.05, 1.085, d2)) * max(0.0, -(dx + dy) / 1.42) * (1 - smooth(0.92, 0.95, r))
            light = min(1.0, sheen + streak)
            dark = 0.56 * smooth(0.55, 1.02, r) ** 1.6 + 0.10 * max(0.0, (dx + dy) / 1.6)
            a = light + dark * (1 - light)
            if a <= 0:
                continue
            f = light / a
            n = rnd.random() - 0.5
            px[x, y] = (int(255 * f + 6 * (1 - f)), int(232 * f + 2 * (1 - f)), int(206 * f), max(0, min(255, int(255 * a + n * 1.6))))
    return out


def rim(S):
    """Thin rose-gold bezel lip."""
    c = S / 2
    k = K
    im, d = canvas(S)
    r = S * 0.4995
    n = 180
    a0 = math.radians(-135)
    for i in range(n):
        a = math.radians((i + 0.5) * 360 / n - 90)
        lam = abs(math.cos(a - a0)) ** 2.2
        side = 1.0 if math.cos(a - a0) > 0 else 0.72
        col = tuple(int(v) for v in ramp(ROSE_BAT, 0.14 + 0.86 * lam * side))
        d.arc([(c - r) * k, (c - r) * k, (c + r) * k, (c + r) * k], i * 360 / n - 90, (i + 1) * 360 / n - 89.4, fill=col + (255,), width=round(4.6 * k))
    ri = r - 4.6
    d.ellipse([(c - ri) * k, (c - ri) * k, (c + ri) * k, (c + ri) * k], outline=(12, 4, 2, 210), width=round(1.6 * k))
    return down(im, S)


def _window(S):
    w, h = 34, 29
    return round(S / 2 - w / 2), round(S / 2 + S * 0.328 - h / 2), w, h


def _rose(b):
    return tuple(int(v) for v in ramp(ROSE_BAT, b)) + (255,)


def _baton(d, S, ang, r0, r1, w, off=0.0):
    c = S / 2
    a = math.radians(ang)
    ux, uy = math.sin(a), -math.cos(a)
    px, py = -uy, ux

    def P(r, o):
        return ((c + ux * r + px * (o + off)) * K, (c + uy * r + py * (o + off)) * K)
    lit = (px * -0.62 + py * -0.78) > 0.01
    for side, hi in ((1, lit), (-1, not lit)):
        d.polygon([P(r0, side * w / 2), P(r1, side * w / 2), P(r1, 0), P(r0, 0)], fill=_rose(0.93 if hi else 0.42))
    d.line([P(r0, 0), P(r1, 0)], fill=_rose(1.0), width=round(0.6 * K))


def indices(S):
    lay, d = canvas(S)
    r0, r1 = S * 0.368, S * 0.450
    for h in range(12):
        if h == 6:
            continue
        if h == 0:
            for off in (-S * 0.0135, S * 0.0135):
                _baton(d, S, 0, r0, r1, S * 0.0155, off)
        elif h % 3 == 0:
            _baton(d, S, h * 30, r0, r1, S * 0.0155)
        else:
            _baton(d, S, h * 30, S * 0.388, r1, S * 0.0115)
    x, y, w, h = _window(S)
    k = K
    d.rounded_rectangle([(x - 2.6) * k, (y - 2.6) * k, (x + w + 2.6) * k, (y + h + 2.6) * k], radius=5.5 * k, fill=_rose(0.55))
    d.rounded_rectangle([(x - 2.6) * k, (y - 2.6) * k, (x + w + 1.6) * k, (y + h + 1.6) * k], radius=5.5 * k, fill=_rose(0.92))
    d.rounded_rectangle([(x - 1) * k, (y - 1) * k, (x + w + 1) * k, (y + h + 1) * k], radius=4 * k, fill=_rose(0.28))
    d.rounded_rectangle([x * k, y * k, (x + w) * k, (y + h) * k], radius=3 * k, fill=(20, 10, 6, 255))
    return shadow(down(lay, S), 2, 3, 1.8, 180)


def dauphine(S, L, w, tail):
    seg = [(L, 0.3), (L * 0.2, w / 2), (0, w * 0.34), (-tail, w * 0.22)]
    img = facet_hand(S, [seg], ROSE_LIT, ROSE_SHADE, edge_lit="#fff5ee", edge_dark="#4a2619", ridge="#ffe6d8")
    return down(img, S), [seg]


def cap(S):
    return metal_cap(S, S * 0.0215, [(0, "#96604b"), (0.5, "#efbfa8"), (1, "#fff3ec")], rim="#3a1c10")


def seconds(S, col, dx=0, dy=0, w=1.1):
    c = round(S / 2)
    length, tail = S * 0.440, S * 0.108
    cy = round(c + S * 0.078)
    parts = (f'<Line startX="{c}" startY="{round(c + tail)}" endX="{c}" endY="{round(c - length)}"><Stroke color="{col}" thickness="{w:g}" cap="BUTT"/></Line>'
             f'<Ellipse x="{c - 3}" y="{cy - 3}" width="6" height="6"><Fill color="{col}"/></Ellipse>'
             f'<Ellipse x="{c - 3}" y="{c - 3}" width="6" height="6"><Fill color="{col}"/></Ellipse>')
    return f'<PartDraw x="{dx}" y="{dy}" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}{parts}</PartDraw>'


def night_wood(S, wood):
    """The burl by one low lamp: its own grain barely lit, warmest a little above and left of the centre,
    falling continuously to true black (a small floor taken off the smooth light, then dithered)."""
    rnd = random.Random(52)
    src = wood.convert("RGB").load()

    def px(x, y):
        d = math.hypot(x + 0.5 - 0.46 * S, y + 0.5 - 0.45 * S) / S
        t = min(1.0, max(0.0, 1 - d / 0.355))
        light = 0.80 * (t * t * (3 - 2 * t)) ** 1.2
        n = rnd.random()
        return tuple(max(0, min(255, int(v * light - 4 + n))) for v in src[x, y])

    out = Image.new("RGB", (S, S))
    out.putdata([px(x, y) for y in range(S) for x in range(S)])
    return out


def night_rim(S, lip):
    """Only the lamp's catch on the rose-gold lip: a crescent at the upper left that tapers into black."""
    lamp = math.radians(-135)
    n = S // 3
    m = Image.new("L", (n, n))
    m.putdata([round(190 * max(0.0, math.cos(math.atan2(y + 0.5 - n / 2, x + 0.5 - n / 2) - lamp)) ** 4)
               for y in range(n) for x in range(n)])
    out = ImageChops.multiply(ImageChops.multiply(lip.convert("RGB"), Image.new("RGB", (S, S), (255, 212, 190))),
                             m.resize((S, S), Image.BICUBIC).convert("RGB")).convert("RGBA")
    out.putalpha(lip.getchannel("A"))
    return out


def night_metal(layer, level):
    """A part with its lights turned down as a whole: same pixels, same shape."""
    out = layer.convert("RGB").point([round(v * level) for v in range(256)] * 3).convert("RGBA")
    out.putalpha(layer.getchannel("A"))
    return out


def build(S):
    imgs = {"wood": burl(S), "gloss": lacquer(S), "rim": rim(S), "indices": indices(S), "cap": cap(S)}
    imgs["hour"], hs = dauphine(S, S * 0.265, S * 0.046, S * 0.056)
    imgs["minute"], ms = dauphine(S, S * 0.418, S * 0.034, S * 0.066)
    imgs["hour_sh"] = silhouette_shadow(imgs["hour"], 2.8, 185)
    imgs["minute_sh"] = silhouette_shadow(imgs["minute"], 2.6, 170)
    imgs["aod_wood"] = night_wood(S, imgs["wood"])
    imgs["aod_rim"] = night_rim(S, imgs["rim"])
    imgs["aod_indices"] = night_metal(imgs["indices"], 0.72)
    imgs["hour_aod"] = night_metal(imgs["hour"], 0.86)
    imgs["minute_aod"] = night_metal(imgs["minute"], 0.86)
    imgs["cap_aod"] = night_metal(imgs["cap"], 0.84)

    wx, wy, ww, wh = _window(S)
    date = text(wx, wy, ww, wh, "%s", ["[DAY]"], size=19, color="#f6dccc", weight="MEDIUM")
    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    configs, strings = theme_config(THEMES, label="Wood")
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("wood", S), 0),
            full_image("gloss", S),
            full_image("rim", S),
            full_image("indices", S),
            date,
            shadow_part("hour_sh", S, hour_expr, 3, 4),
            rotating("hour", S, hour_expr),
            shadow_part("minute_sh", S, min_expr, 4, 6),
            rotating("minute", S, min_expr),
            seconds(S, argb("#000000", 90), 4, 7, 1.8),
            seconds(S, argb("#f4cbb5")),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("aod_wood", S), 0),
            full_image("aod_rim", S),
            full_image("aod_indices", S),
            date.replace('alpha="255"', 'alpha="185"', 1),
            hands(S, "hour_aod", "minute_aod"),
            full_image("cap_aod", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("walnut", S, "10:08:32", spec=spec).convert("RGB")
    return spec
