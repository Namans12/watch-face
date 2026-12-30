"""Gyre: a machined turbine seen head-on. A gunmetal chapter ring with engraved silver ticks, an
ice-blue battery ring glowing in a dark channel, a dished disc of twenty spiral brushed vanes
(anodised and polished, alternately) and a stepped turned-steel hub. Broad steel sword hands.

What moves: the hands, the orange seconds hand, the battery ring, and the vane disc, which turns
by one pair of vanes (36 degrees) a minute. The disc is exactly ten-fold symmetric, so the wrap at
:00 is invisible. All the light is in fixed layers above it, so it never turns with the vanes."""
from faces.lib import *
from faces.lib import _col
from faces.guilloche import night_hand

NAME = "Gyre"
CLOCK = "ANALOG"

# anodised vanes, polished vanes, battery glow, seconds hand
THEMES = [
    ("Petrol and steel", ["#1596c2", "#dbe2ea", "#7fd8ff", "#ff8a2b"]),
    ("Burnt copper", ["#f07a34", "#e2d4c6", "#ffb04a", "#8fe0ff"]),
    ("Graphite and green", ["#3a4149", "#d6dee0", "#5dff9e", "#ff9a2e"]),
    ("Violet titanium", ["#9566de", "#dcd8e8", "#c79bff", "#ffc24a"]),
]

# radii in px at S = 438
R_OUT, R_RING, R_CHAN, R_DISC, R_HUB = 219.0, 192.0, 178.0, 175.0, 47.0
R_ARC = 185.0
BLADES = 20
K = 2  # supersampling of the per-pixel layers
LIGHT_DEG = 315.0  # towards the light, clock degrees


def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def noise1(n, cell, seed):
    """Smooth 1D value noise, -1..1."""
    rnd = random.Random(seed)
    pts = [rnd.uniform(-1, 1) for _ in range(int(n / cell) + 3)]
    out = []
    for i in range(n):
        x = i / cell
        j = int(x)
        t = x - j
        out.append(pts[j] + (pts[j + 1] - pts[j]) * t * t * (3 - 2 * t))
    return out


def clamp8(v):
    return 0 if v < 0 else 255 if v > 255 else int(v)


def grain(size, amount, seed):
    """Zero-mean fine noise as an L image around 128."""
    raw = Image.frombytes("L", size, random.Random(seed).randbytes(size[0] * size[1]))
    return raw.point(lambda v: int(128 + (v - 128) * amount / 128))


def add_grain(im, amount, seed):
    g = grain(im.size, amount, seed)
    rgb = ImageChops.add(im.convert("RGB"), Image.merge("RGB", [g] * 3), 1, -128)
    rgb.putalpha(im.getchannel("A"))
    return rgb


def pixels(S, r_max, r_min=0.0):
    """Yield (index, r in 438-px units, clock degrees) for the K-times canvas."""
    N = S * K
    scale = 438.0 / (S * K)
    c = N / 2
    atan2, sqrt, deg = math.atan2, math.sqrt, 180.0 / math.pi
    for y in range(N):
        dy = (y + 0.5 - c) * scale
        if abs(dy) > r_max:
            continue
        half = sqrt(r_max * r_max - dy * dy)
        x0, x1 = max(0, int(c - half / scale) - 1), min(N, int(c + half / scale) + 2)
        for x in range(x0, x1):
            dx = (x + 0.5 - c) * scale
            r = sqrt(dx * dx + dy * dy)
            if r_min <= r <= r_max:
                yield y * N + x, r, (atan2(dx, -dy) * deg) % 360.0


def rgba_from(S, buf):
    N = S * K
    return Image.frombytes("RGBA", (N, N), bytes(buf)).resize((S, S), Image.LANCZOS)


# ---------------------------------------------------------------- vanes

def twist(r):
    """Angular sweep of the spiral vanes at radius r, degrees."""
    t = max(0.0, (r - R_HUB) / (R_DISC - R_HUB))
    return 112.0 * t ** 0.92 - 8.0 * t * t


def vanes(S):
    """Three layers sharing one geometry: anodised grey (tinted, covers the whole disc), the polished
    alternate vanes (tinted) and the white glint along every leading edge."""
    N = S * K
    base, alt, glint = bytearray(N * N * 4), bytearray(N * N * 4), bytearray(N * N * 4)
    steps = 2048
    tw = [twist(i * R_DISC / steps) for i in range(steps + 2)]
    width = []
    for i in range(steps + 2):
        r = i * R_DISC / steps
        slope = math.radians((twist(r + 0.5) - twist(r - 0.5)))
        width.append(max(4.0, 2 * math.pi * r / BLADES / math.sqrt(1 + (r * slope) ** 2)))
    along = [noise1(600, 6.5, 11), noise1(600, 6.5, 12)]  # brush streaks running along a vane
    soft = [noise1(600, 22, 13), noise1(600, 22, 14)]
    rings = [a * 0.6 + b * 0.4 for a, b in zip(noise1(1000, 7, 15), noise1(1000, 24, 16))]  # turned grain
    for i, r, a in pixels(S, R_DISC + 1.0, R_HUB - 8):
        j = min(steps, int(r / R_DISC * steps))
        u = ((a - tw[j]) % 360.0) * BLADES / 360.0
        idx = int(u)
        s = u - idx
        w = width[j]
        d = s * w
        par = idx & 1
        # a curved blade: bright just behind the leading edge, rolling away, a little bounce at the back
        if s < 0.45:
            v = 0.90 - 0.42 * smooth(0.02, 0.45, s)
        else:
            v = 0.48 + 0.24 * smooth(0.45, 0.82, s)
        v += 0.055 * along[par][int(d * 6) % 600] + 0.045 * soft[par][int(d * 6) % 600] + 0.018 * rings[min(999, int(r * 5))]
        v *= 0.86 + 0.14 * math.sin(math.pi * min(1.0, max(0.0, (r - 30) / 160)))
        v *= 1.0 - 0.78 * smooth(w - 10.0, w - 0.6, d)  # shadow cast by the next vane
        if d > w - 1.1:
            v = 0.07  # the gap
        if d < 1.7:
            v = 1.0
        p = i * 4
        g = clamp8(v * 255)
        al = clamp8((R_DISC + 0.8 - r) * 255)
        base[p] = base[p + 1] = base[p + 2] = g
        base[p + 3] = al
        if par:
            alt[p] = alt[p + 1] = alt[p + 2] = clamp8(v * 236 + 12)
            alt[p + 3] = al
        e = math.exp(-((d - 1.0) / 0.95) ** 2) * (0.74 if par else 0.56) + 0.07 * math.exp(-((s - 0.13) / 0.09) ** 2)
        glint[p] = 232
        glint[p + 1] = 246
        glint[p + 2] = 255
        glint[p + 3] = clamp8(e * al)
    return rgba_from(S, base), rgba_from(S, alt), rgba_from(S, glint)


def lobes(a):
    """Anisotropic reflection of spun metal: (bright, dark) strengths at clock angle a."""
    r = math.radians(a - LIGHT_DEG)
    cr = math.cos(r)
    hi = abs(cr) ** 7 * (1.0 if cr > 0 else 0.62)
    hi += 0.28 * abs(cr) ** 60 * (1.0 if cr > 0 else 0.6)
    lo = abs(math.sin(r)) ** 4
    return hi, lo


def sheen(S):
    """The fixed light over the vane disc: spun-metal lobes, the dish and the shadows falling on it."""
    N = S * K
    buf = bytearray(N * N * 4)
    rings = [a * 0.55 + b * 0.45 for a, b in zip(noise1(1800, 14, 21), noise1(1800, 45, 22))]
    lut = [lobes(i / 4) for i in range(1441)]
    scale = 438.0 / N
    c = N / 2
    hx, hy = 6.0, 8.0  # hub shadow offset
    for i, r, a in pixels(S, R_DISC + 1.0):
        hi, lo = lut[int(a * 4)]
        n = rings[min(1799, int(r * 9))]
        fall = smooth(R_HUB - 6, R_HUB + 34, r)
        white = hi * max(0.0, 0.40 + 0.15 * n) * (0.45 + 0.55 * fall) + max(0.0, n - 0.45) * 0.03
        black = lo * (0.40 - 0.10 * n)
        # dish: the floor falls away under the rim, deepest under the top-left wall
        k = math.cos(math.radians(a - LIGHT_DEG))
        black += (1 - black) * smooth(R_DISC - 30, R_DISC, r) ** 1.6 * (0.52 + 0.40 * k)
        x, y = (i % N + 0.5 - c) * scale, (i // N + 0.5 - c) * scale
        hd = math.hypot(x - hx, y - hy)
        black += (1 - black) * 0.72 * (1 - smooth(R_HUB - 4, R_HUB + 13, hd))
        al = white + black * (1 - white)
        if al <= 0.004:
            continue
        lum = white / al
        p = i * 4
        buf[p], buf[p + 1], buf[p + 2] = clamp8(236 * lum), clamp8(248 * lum), clamp8(255 * lum + 6 * (1 - lum))
        buf[p + 3] = clamp8(al * 255 * min(1.0, R_DISC + 0.8 - r))
    return rgba_from(S, buf)


# ---------------------------------------------------------------- fixed metal: ring, channel, hub

def indices(S):
    """The twelve applied steel bars (doubled at 12)."""
    k3 = 4
    u = S / 438.0 * k3
    c = 219.0
    bars = Image.new("RGBA", (S * k3, S * k3), (0, 0, 0, 0))
    d = ImageDraw.Draw(bars)
    for h in range(12):
        a = h * 30
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))

        def Q(r, side):
            return ((c + sa * r + ca * side) * u, (c - ca * r + sa * side) * u)

        for off in ((-4.6, 4.6) if h == 0 else (0.0,)):
            hw = 3.6
            r0, r1 = 196.0, 212.5
            # which flank faces the light
            lit_left = math.cos(math.radians(a - 90 - LIGHT_DEG)) > 0
            lc, rc = ((246, 249, 253), (128, 138, 152)) if lit_left else ((134, 144, 158), (240, 244, 250))
            d.polygon([Q(r0, off - hw), Q(r1, off - hw), Q(r1, off), Q(r0, off)], fill=lc + (255,))
            d.polygon([Q(r0, off), Q(r1, off), Q(r1, off + hw), Q(r0, off + hw)], fill=rc + (255,))
    return bars.resize((S, S), Image.LANCZOS)


def chapter(S):
    """Gunmetal chapter ring, the battery channel and the polished lip round the vane disc."""
    N = S * K
    buf = bytearray(N * N * 4)
    rings = [a * 0.65 + b * 0.35 for a, b in zip(noise1(2400, 11, 31), noise1(2400, 34, 32))]
    for i, r, a in pixels(S, R_OUT + 3, R_DISC - 2.0):
        k = math.cos(math.radians(a - LIGHT_DEG))  # +1 on the lit side
        hi, lo = lobes(a)
        n = rings[min(2399, int(r * 9))]
        tint_ = (0.93, 0.99, 1.07)
        if r >= R_OUT - 6:  # outer chamfer
            t = (r - (R_OUT - 6)) / 6
            v = 74 + 100 * k * (0.4 + 0.6 * t) + 70 * hi + 22 * n
            if t < 0.17:
                v = 120 + 110 * max(0.0, -k) + 70 * max(0.0, k)
        elif r >= R_RING + 3:  # flat brushed face
            v = 47 + 62 * hi - 17 * lo + (13 + 16 * hi) * n + 7 * k
        elif r >= R_RING:  # inner chamfer, dropping into the channel (lit on the far side)
            v = 62 - 112 * k * (1.0 if k < 0 else 0.45) + 18 * n
        elif r >= R_CHAN:  # the channel
            t = (r - R_CHAN) / (R_RING - R_CHAN)
            v = 10 + 3 * n
            v *= 1 - 0.7 * smooth(0.55, 1.0, t) * max(0.0, k)
            v *= 1 - 0.7 * smooth(0.45, 0.0, t) * max(0.0, -k)
        else:  # raised lip between channel and disc
            t = (r - (R_DISC - 2)) / (R_CHAN - R_DISC + 2)
            roll = math.cos(math.pi * t)  # +1 inner flank, -1 outer flank
            v = 88 - 92 * roll * k + 70 * hi * math.sin(math.pi * t) + 24 * n
        p = i * 4
        buf[p], buf[p + 1], buf[p + 2] = clamp8(v * tint_[0]), clamp8(v * tint_[1]), clamp8(v * tint_[2])
        buf[p + 3] = 255
    im = add_grain(rgba_from(S, buf), 5, 41)

    k3 = 4
    u = S / 438.0 * k3
    c = 219.0

    def P(r, a):
        x, y = polar(c, c, r, a)
        return (x * u, y * u)

    cut = Image.new("RGBA", (S * k3, S * k3), (0, 0, 0, 0))
    d = ImageDraw.Draw(cut)
    for m in range(60):
        if m % 5 == 0:
            continue
        a = m * 6
        d.line([P(199.5, a), P(209.5, a)], fill=(8, 10, 13, 255), width=round(3.0 * u))
        for off, col in ((0.8, (232, 238, 246)), ):
            x0, y0 = polar(c, c, 200.2, a)
            x1, y1 = polar(c, c, 208.8, a)
            f = 0.72 + 0.28 * lobes(a)[0]
            d.line([((x0 + off * 0.5) * u, (y0 + off * 0.5) * u), ((x1 + off * 0.5) * u, (y1 + off * 0.5) * u)],
                   fill=tuple(int(v * f) for v in col) + (255,), width=round(1.5 * u))
    im.alpha_composite(cut.resize((S, S), Image.LANCZOS))

    bars = indices(S)
    sh = silhouette_blur(bars, 1.6, 215)
    im.alpha_composite(sh, (round(S / 438 * 2.5), round(S / 438 * 3)))
    im.alpha_composite(bars)
    return im


def silhouette_blur(layer, blur, alpha):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.putalpha(layer.getchannel("A").point(lambda v: v * alpha // 255))
    return sh.filter(ImageFilter.GaussianBlur(blur))


HUB_STEPS = [(47.0, 37.0), (37.0, 27.0), (27.0, 17.0), (17.0, 0.0)]  # (outer, inner) of each step


def hub(S):
    N = S * K
    buf = bytearray(N * N * 4)
    rings = [a * 0.7 + b * 0.3 for a, b in zip(noise1(700, 13, 51), noise1(700, 36, 52))]
    for i, r, a in pixels(S, R_HUB + 0.8):
        k = math.cos(math.radians(a - LIGHT_DEG))
        hi, lo = lobes(a)
        n = rings[min(699, int(r * 10))]
        v = 112 + 108 * hi - 46 * lo + (22 + 18 * hi) * n
        for level, (ro, ri) in enumerate(HUB_STEPS):
            if ri <= r <= ro + 0.8:
                v += level * 7
                if r > ro - 2.4:  # lit bevel on the outer edge of each step
                    v = 118 + 132 * k + 30 * hi
                elif ri and r < ri + 3.4:  # the next step up casts its shadow here
                    v *= 1 - 0.62 * max(0.0, -k + 0.35) / 1.35 * (1 - (r - ri) / 3.4)
                if ri and r < ri + 1.6:
                    v *= 0.3
                break
        p = i * 4
        buf[p], buf[p + 1], buf[p + 2] = clamp8(v * 0.96), clamp8(v), clamp8(v * 1.05)
        buf[p + 3] = clamp8((R_HUB + 0.5 - r) * 255)
    return bolts(S, add_grain(rgba_from(S, buf), 5, 53))


def bolts(S, im):
    """Ten socket-head screws sunk into the second step of the hub, one per pair of vanes."""
    k = 6
    u = S / 438.0 * k
    lay = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)

    def E(x, y, r):
        return [(x - r) * u, (y - r) * u, (x + r) * u, (y + r) * u]

    for i in range(10):
        x, y = polar(219.0, 219.0, 32.0, i * 36 + 18)
        d.ellipse(E(x + 0.6, y + 0.7, 4.3), fill=(236, 242, 250, 235))  # lit far wall of the counterbore
        d.ellipse(E(x - 0.4, y - 0.5, 4.2), fill=(22, 27, 35, 255))
        d.ellipse(E(x, y, 3.1), fill=(128, 138, 152, 255))
        d.ellipse(E(x - 0.6, y - 0.7, 2.3), fill=(196, 205, 218, 255))
        d.polygon([(v * u, w * u) for v, w in (polar(x, y, 1.6, i * 36 + 60 * j) for j in range(6))], fill=(20, 24, 32, 255))
    im.alpha_composite(lay.resize((S, S), Image.LANCZOS))
    return im


# ---------------------------------------------------------------- hands

def sword(S, length, tail, half, stem):
    """Broad brushed-steel sword hand with a pale lume inlay."""
    k = 4
    u = S / 438.0
    c = 219.0
    N = S * k

    def P(pts):
        return [((c + x) * u * k, (c - y) * u * k) for x, y in pts]

    widest = length * 0.76
    outline = [(-stem * 0.8, -tail), (-stem, 14), (-half, widest), (0, length), (half, widest), (stem, 14), (stem * 0.8, -tail)]
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon(P(outline), fill=(238, 242, 247, 255))
    right = Image.new("L", (N, N), 0)
    ImageDraw.Draw(right).polygon(P([(0, -tail), (stem * 0.8, -tail), (stem, 14), (half, widest), (0, length)]), fill=255)
    im.paste((150, 159, 172, 255), (0, 0), right)
    # brushed lengthwise: fine streaks across the width
    streak = Image.frombytes("L", (N // 3 + 1, 1), bytes(clamp8(128 + v * 16) for v in noise1(N // 3 + 1, 1.0, 61)))
    streak = streak.resize((N + 3, N), Image.BICUBIC).crop((0, 0, N, N))
    rgb = ImageChops.add(im.convert("RGB"), Image.merge("RGB", [streak] * 3), 1, -128)
    rgb.putalpha(im.getchannel("A"))
    im = rgb
    d = ImageDraw.Draw(im)
    d.line(P(outline + outline[:1]), fill=(16, 20, 27, 255), width=round(1.9 * u * k), joint="curve")
    d.line(P([(0, -tail + 2), (0, length - 2)]), fill=(255, 255, 255, 150), width=round(0.7 * u * k))
    # lume: a slot following the blade, set in a dark seat
    lh = half - 4.3
    lume = [(-stem * 0.36, length * 0.30), (-lh, widest - 2), (0, length - half * 1.9), (lh, widest - 2), (stem * 0.36, length * 0.30)]
    d.polygon(P(lume), fill=(222, 242, 232, 255))
    d.line(P(lume + lume[:1]), fill=(30, 38, 48, 255), width=round(1.5 * u * k), joint="curve")
    d.polygon(P([(0.4, length * 0.30 + 1.5), (0.4, length - half * 1.9 - 2.5), (lh - 1.2, widest - 2), (stem * 0.36 - 1, length * 0.30 + 1.5)]),
              fill=(194, 222, 212, 255))
    return im.resize((S, S), Image.LANCZOS)


def cap(S):
    k = 6
    u = S / 438.0
    size = round(30 * u) | 0
    N = size * k
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    m = N / 2

    def E(r, ox=0.0, oy=0.0):
        r *= u * k
        return [m + ox * u * k - r, m + oy * u * k - r, m + ox * u * k + r, m + oy * u * k + r]

    d.ellipse(E(11.5), fill=(20, 24, 31, 255))
    for i in range(20):
        t = i / 19
        g = int(ramp([(0, "#3c4452"), (0.55, "#aab4c2"), (1, "#ffffff")], t)[1])
        d.ellipse(E(10.2 - 8.6 * t, -3.2 * t, -3.6 * t), fill=(g, g, min(255, g + 8), 255))
    return im.resize((size, size), Image.LANCZOS)


def second(S, col, dx=0, dy=0):
    """Vector seconds hand: needle, open ring near the tip, tapered counterweight."""
    u = S / 438.0
    c = round(S / 2)

    def line(r0, r1, w, cp="ROUND"):
        return (f'<Line startX="{c}" startY="{round(c - r0 * u)}" endX="{c}" endY="{round(c - r1 * u)}">'
                f'<Stroke color="{col}" thickness="{w * u:g}" cap="{cp}"/></Line>')

    rr, ry = round(8 * u), round(c - 154 * u)
    parts = [line(0, 145, 3.0), line(163, 188, 2.4),
             f'<Ellipse x="{c - rr}" y="{ry - rr}" width="{2 * rr}" height="{2 * rr}"><Stroke color="{col}" thickness="{2.6 * u:g}"/></Ellipse>',
             line(0, -24, 2.6), line(-24, -30, 4.2), line(-30, -36, 5.8), line(-36, -41, 7.4)]
    r = round(6 * u)
    parts.append(f'<Ellipse x="{c - r}" y="{c - r}" width="{2 * r}" height="{2 * r}"><Fill color="{col}"/></Ellipse>')
    return (f'<PartDraw x="{dx}" y="{dy}" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">' + SECOND_GLIDE + "".join(parts) + '</PartDraw>')


def night_vanes(S, parts, alt, glint):
    """Always-on: the same turbine with the lights down. Grey plates, tinted live like the lit ones:
    the anodised faces, the polished faces, and the leading edges that catch the light. All of it
    is brightest near the hub, under the light (upper left, a weaker return lower right), and falls
    to true black before the rim."""
    N = S * K
    body, rim = Image.new("L", (N, N), 0), Image.new("L", (N, N), 0)
    bp, ep = body.load(), rim.load()
    lut = [lobes(i)[0] for i in range(361)]
    for i, r, a in pixels(S, R_DISC, R_HUB - 4):
        hi = lut[int(a)]
        near = smooth(R_HUB - 4, R_HUB + 12, r)
        bp[i % N, i // N] = clamp8(255 * near * (1 - smooth(62, 162, r)) * (0.46 + 0.54 * hi))
        ep[i % N, i // N] = clamp8(255 * near * (1 - smooth(92, 173, r)) * (0.26 + 0.74 * min(1.0, hi * 1.2)))
    body = body.resize((S, S), Image.LANCZOS)
    rim = rim.resize((S, S), Image.LANCZOS)

    speckle = Image.frombytes("L", (S, S), random.Random(91).randbytes(S * S)).point([126 + x % 5 for x in range(256)])

    def plate(grey, weight, level):
        """A smooth field less a small floor, lightly dithered, so it reaches black with no visible rim."""
        v = ImageChops.multiply(grey, weight).point([min(255, max(0, round(x * level - 9))) for x in range(256)])
        v = ImageChops.multiply(ImageChops.add(v, speckle, 1.0, -128), v.point(lambda x: 255 if x > 2 else x * 85))
        out = Image.merge("RGB", [v] * 3).convert("RGBA")
        out.putalpha(v.point(lambda x: min(255, x * 40)))
        return out

    shape = parts.convert("L").point([round(255 * (x / 255) ** 1.85) for x in range(256)])  # only the crown of each blade
    polished = alt.getchannel("A")
    ano = ImageChops.multiply(shape, ImageChops.invert(polished))
    pol = ImageChops.multiply(shape, polished)
    edge = glint.getchannel("A").point([round(255 * min(1.0, max(0.0, x / 255 - 0.10) * 1.45)) for x in range(256)])
    return plate(ano, body, 1.30), plate(pol, body, 0.56), plate(edge, rim, 0.56)


# ---------------------------------------------------------------- live ring

def ring_arc(S, color, thick, expr=None, dr=0.0, cap_="ROUND"):
    """A battery arc from 12 o'clock; full circle (the unlit track) when expr is None."""
    u = S / 438.0
    c, d = round(S / 2), round(2 * (R_ARC + dr) * u)
    move = "" if expr is None else f'<Transform target="endAngle" value="{xml_escape(expr)}"/>'
    return (f'<PartDraw x="0" y="0" width="{S}" height="{S}"><Arc centerX="{c}" centerY="{c}" width="{d}" height="{d}" '
            f'startAngle="0" endAngle="{360 if expr is None else 0}">{move}'
            f'<Stroke color="{color}" thickness="{thick * u:g}" cap="{cap_}"/></Arc></PartDraw>')


def colours(options):
    """A colour set with alpha variants of the glow, since a configuration colour cannot be faded in the scene.
    Indices: 0 anodised, 1 polished, 2 seconds, 3..7 glow from faint to solid, 8 hot core."""
    strings = {"themeColor_label": "Metal"}
    opts = []
    for i, (nm, (ano, pol, glow_, sec)) in enumerate(options):
        rgb = hexrgb(glow_)
        core = "#%02x%02x%02x" % tuple(int(lerp(v, 255, 0.72)) for v in rgb)
        cols = [argb(ano), argb(pol), argb(sec)] + [argb(glow_, a) for a in (38, 26, 62, 128, 255)] + [argb(core, 235)]
        strings[f"themeColor_{i}"] = nm
        opts.append(f'<ColorOption id="{i}" displayName="themeColor_{i}" colors="{" ".join(cols)}"/>')
    xml = ('<ColorConfiguration id="themeColor" defaultValue="0" displayName="themeColor_label" screenReaderText="themeColor_label">'
           + "".join(opts) + "</ColorConfiguration>")
    return xml, strings


def tinted(xml, idx):
    return xml.replace("<PartImage ", f'<PartImage tintColor="{cfg(idx)}" ', 1)


def build(S):
    u = S / 438.0
    base, alt, glint = vanes(S)
    imgs = {"chapter": chapter(S), "vane_base": base, "vane_alt": alt, "vane_glint": glint,
            "sheen": sheen(S), "hub": hub(S), "cap": cap(S),
            "hour": sword(S, 119, 26, 13.5, 6.0), "minute": sword(S, 171, 30, 11.0, 5.0),
            }
    imgs["aod_ano"], imgs["aod_pol"], imgs["aod_edge"] = night_vanes(S, base, alt, glint)
    imgs["aod_marks"] = night_hand(indices(S), lo=70, hi=158, halo=0)
    imgs["aod_hub"] = lights_down(imgs["hub"], level=0.46, black=0.06)
    imgs["hour_aod"] = night_hand(imgs["hour"], lo=58, hi=232)
    imgs["minute_aod"] = night_hand(imgs["minute"], lo=58, hi=232)
    imgs["cap_aod"] = night_hand(imgs["cap"], halo=0)
    imgs["hour_sh"] = silhouette_blur(imgs["hour"], 3.2 * u, 195)
    imgs["minute_sh"] = silhouette_blur(imgs["minute"], 4.0 * u, 180)

    spin = "[SECOND_MILLISECOND] * 0.6"  # 36 degrees a minute: one pair of vanes
    disc = (f'<Group name="vanes" x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">'
            f'<Transform target="angle" value="{spin}"/>'
            f'{tinted(full_image("vane_base", S), 0)}{tinted(full_image("vane_alt", S), 1)}{full_image("vane_glint", S)}</Group>')

    lit = "3.6 * clamp([BATTERY_PERCENT], 0, 100)"
    # the glow is built from narrow strokes side by side (spill, halo, core, hot line)
    ring = [ring_arc(S, cfg(3), 6.0),  # unlit track
            ring_arc(S, cfg(4), 3.6, lit, -9.0), ring_arc(S, cfg(4), 3.6, lit, 9.0),
            ring_arc(S, cfg(5), 3.2, lit, -6.4), ring_arc(S, cfg(5), 3.2, lit, 6.4),
            ring_arc(S, cfg(6), 2.8, lit, -4.0), ring_arc(S, cfg(6), 2.8, lit, 4.0),
            ring_arc(S, cfg(7), 5.6, lit), ring_arc(S, cfg(8), 1.8, lit, -0.6)]
    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"

    def hand_pair(key, expr, sx, sy):
        return (part_image(f"{key}_sh", round(sx * u), round(sy * u), S, S,
                           inner=f'<Transform target="angle" value="{xml_escape(expr)}"/>')
                + rotating(key, S, expr))

    cw = imgs["cap"].width
    configs, strings = colours(THEMES)
    shade = second(S, "#6c000000", round(5 * u), round(7 * u))
    scene = "\n    ".join([
        group("active", S, [
            full_image("chapter", S),
            disc,
            full_image("sheen", S),
            full_image("hub", S),
            *ring,
            hand_pair("hour", hour_expr, 4, 6),
            hand_pair("minute", min_expr, 6, 9),
            shade,
            second(S, cfg(2)),
            part_image("cap", round((S - cw) / 2), round((S - cw) / 2), cw, cw),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("aod_ano", S), 0),
            tinted(full_image("aod_pol", S), 1),
            tinted(full_image("aod_edge", S), 7),
            full_image("aod_hub", S),
            full_image("aod_marks", S),
            hands(S, "hour_aod", "minute_aod"),
            part_image("cap_aod", round((S - cw) / 2), round((S - cw) / 2), cw, cw),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("gyre", S, "10:08:32", spec=spec).convert("RGB")
    return spec
