"""Damascus: an etched pattern-welded steel dial (folded layers flowing in watery bands, a few
raindrop eyes, the etch in slight relief) inside a file-brushed forged bezel, with chunky
heat-coloured bronze markers, broad sword hands, a bevelled date window at three and a slow
sheen crossing the steel. Steel and bronze, Black and gold, or Heat blue."""
from faces.lib import *
from faces.guilloche import shadow, silhouette_shadow, shadow_part, tinted, metal_cap, shadow_second, second_hand, night_hand

NAME = "Damascus"
CLOCK = "ANALOG"

# etched layer, bright layer, bezel, marker metal, heat colour on the marker ends, seconds + date ink
THEMES = [
    ("Steel and bronze", ["#292c31", "#6b717a", "#7d8087", "#e3ac6c", "#6a3f8f", "#e0954a"]),
    ("Black and gold", ["#100e0c", "#3f3322", "#3c3935", "#f0cd7c", "#a4661f", "#f0c568"]),
    ("Heat blue", ["#111b37", "#455a83", "#4a5266", "#d9a466", "#2450b8", "#e8a552"]),
]

DIAL = 0.446  # dial radius inside the bezel, fraction of S
LAYERS = 11.5  # etched layers across the dial
# raindrop eyes: centre (fraction of S), radius, strength in layers
EYES = [(0.300, 0.655, 0.085, 2.3), (0.690, 0.285, 0.070, 2.0), (0.645, 0.760, 0.052, 1.6), (0.295, 0.300, 0.048, 1.5)]


def _noise_f(S, seed, n):
    """Smooth field in -1..1 sampled from a small random lattice, as a list of rows."""
    rnd = random.Random(seed)
    g = Image.new("F", (n, n))
    g.putdata([rnd.uniform(-1, 1) for _ in range(n * n)])
    return list(g.resize((S, S), Image.BICUBIC).getdata())


def etch(S):
    """(bright-layer mask, relief height) of the folded steel, L images."""
    k = 2
    N = S * k
    M = N // 2  # the folding field is smooth: compute at S, enlarge, then threshold at 2x
    warp = _noise_f(M, 41, 5)
    warp2 = _noise_f(M, 77, 9)
    fine = _noise_f(M, 13, 17)
    vals = []
    ca, sa = math.cos(math.radians(-32)), math.sin(math.radians(-32))
    for j in range(M):
        y = (j + 0.5) / M
        for i in range(M):
            x = (i + 0.5) / M
            n = j * M + i
            dx, dy = x - 0.5, y - 0.5
            u = dx * ca - dy * sa
            v = dx * sa + dy * ca
            f = v * LAYERS + 1.25 * math.sin(u * 7.4 + 1.1) + 1.15 * warp[n] + 0.34 * warp2[n] + 0.09 * fine[n]
            for ex, ey, er, amp in EYES:
                d2 = ((x - ex) ** 2 + (y - ey) ** 2) / (er * er)
                if d2 < 6:
                    f += amp * math.exp(-d2 * 1.15)
            vals.append(f)
    fim = Image.new("F", (M, M))
    fim.putdata(vals)
    fim = fim.resize((N, N), Image.BICUBIC)
    lut_m, lut_h = [], []
    steps = 512
    for t in range(steps):
        p = t / steps
        # one period: a broad bright layer with a hair-fine dark line in it, then the etched valley
        def band(a, b, soft=0.035):
            def ss(e0, e1, x):
                q = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
                return q * q * (3 - 2 * q)
            return ss(a - soft, a + soft, p) * (1 - ss(b - soft, b + soft, p))
        m = band(0.07, 0.52) - 0.75 * band(0.27, 0.34, 0.025) + 0.62 * band(0.72, 0.82, 0.03)
        lut_m.append(int(255 * max(0.0, min(1.0, m))))
    data = list(fim.getdata())
    mask = Image.new("L", (N, N))
    mask.putdata([lut_m[int((f % 1.0) * steps)] for f in data])
    mask = mask.resize((S, S), Image.LANCZOS)
    return mask


def _disc_mask(S, r_out, r_in=0, k=4):
    c = S / 2
    m = Image.new("L", (S * k, S * k), 0)
    d = ImageDraw.Draw(m)
    d.ellipse([(c - r_out) * k, (c - r_out) * k, (c + r_out) * k, (c + r_out) * k], fill=255)
    if r_in:
        d.ellipse([(c - r_in) * k, (c - r_in) * k, (c + r_in) * k, (c + r_in) * k], fill=0)
    return m.resize((S, S), Image.LANCZOS)


def _flat(S, col, alpha_mask):
    im = Image.new("RGBA", (S, S), col + (0,))
    im.putalpha(alpha_mask)
    return im


def dial_layers(S):
    """Dark ground, bright layers and an untinted relief / lighting overlay."""
    c = S / 2
    R = S * DIAL + 2
    mask = etch(S)
    disc = _disc_mask(S, R)
    rnd = random.Random(5)
    grain = Image.new("L", (S, S))
    grain.putdata([232 + rnd.randint(-22, 23) for _ in range(S * S)])
    light = Image.new("L", (S, S))
    light.putdata([int(255 * max(0.0, min(1.0, 0.91 - 0.24 * ((x - c) + (y - c)) / S - 0.16 * (math.hypot(x - c, y - c) / c) ** 4)))
                   for y in range(S) for x in range(S)])
    lit = ImageChops.multiply(light, grain)
    ground = lit.convert("RGBA")
    ground.putalpha(disc)
    bright = lit.convert("RGBA")
    bright.putalpha(ImageChops.multiply(mask, disc))
    # relief: the hard layers stand proud of the etched ones; light from the upper left
    h = mask.filter(ImageFilter.GaussianBlur(0.7))
    moved = ImageChops.offset(h, 1, 1)
    hi = ImageChops.subtract(h, moved).point(lambda v: v * 11 // 20)
    lo = ImageChops.subtract(moved, h).point(lambda v: v * 7 // 10)
    relief = _flat(S, (255, 252, 244), ImageChops.multiply(hi, disc))
    relief.alpha_composite(_flat(S, (0, 0, 0), ImageChops.multiply(lo, disc)))
    return ground, bright, relief


def bezel(S):
    """Tinted forged ring: hammered tone, fine file strokes, a domed profile."""
    c = S / 2
    r0, r1 = S * DIAL, S * 0.5
    a0 = math.radians(-135)
    rnd = random.Random(31)
    hammer = _noise_f(S, 9, 30)
    grain = [rnd.uniform(-1, 1) for _ in range(S * S)]

    def profile(t):
        return ramp_([(0, 1.0), (0.14, 0.92), (0.2, 0.52), (0.5, 0.80), (0.78, 0.66), (1, 0.30)], t)

    def ramp_(stops, t):
        for (p0, v0), (p1, v1) in zip(stops, stops[1:]):
            if t <= p1:
                return v0 + (v1 - v0) * max(0.0, (t - p0) / (p1 - p0))
        return stops[-1][1]
    vals = []
    for y in range(S):
        for x in range(S):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            r = math.hypot(dx, dy)
            if r < r0 - 2:
                vals.append(0)
                continue
            t = (r - r0) / (r1 - r0)
            a = math.atan2(dy, dx)
            face = math.cos(a - a0)
            lob = 0.64 + 0.55 * face * face * face * face + 0.22 * face
            if t < 0.17:  # inner chamfer faces the centre, so it catches light on the far side
                lob = 0.66 - 0.55 * face
            i = y * S + x
            v = profile(t) * lob * (1 + 0.16 * hammer[i] + 0.07 * grain[i]) * 1.12
            vals.append(int(255 * max(0.0, min(1.0, v))))
    g = Image.new("L", (S, S))
    g.putdata(vals)
    # file brushing: short strokes all leaning the same way across the ring
    k = 3
    over_ = Image.new("L", (S * k, S * k), 128)
    d = ImageDraw.Draw(over_)
    for _ in range(2600):
        a = rnd.uniform(0, 360)
        r = rnd.uniform(r0 + 6, r1 - 3)
        x, y = polar(c, c, r, a)
        lx, ly = polar(0, 0, rnd.uniform(3, 7), a + 62)
        d.line([(x - lx) * k, (y - ly) * k, (x + lx) * k, (y + ly) * k], fill=128 + rnd.choice((-1, 1)) * rnd.randint(18, 52), width=2)
    over_ = over_.resize((S, S), Image.LANCZOS)
    g = ImageChops.add(g, over_, 1.0, -128)
    out = g.convert("RGBA")
    out.putalpha(_disc_mask(S, r1, r0))
    return out


def bezel_edges(S):
    """Untinted: polished chamfer lines and the bezel's shadow on the dial."""
    c = S / 2
    r0 = S * DIAL
    k = 4
    im, d = canvas(S, k)

    def box(r):
        return [(c - r) * k, (c - r) * k, (c + r) * k, (c + r) * k]
    d.ellipse(box(r0 + 0.8), outline=(0, 0, 0, 230), width=round(1.6 * k))
    d.arc(box(r0 + 2.0), -5, 95, fill=(255, 255, 255, 215), width=round(1.2 * k))
    d.arc(box(r0 + 7.5), 180, 270, fill=(255, 255, 255, 105), width=round(1.0 * k))
    d.ellipse(box(r0 + 8.6), outline=(0, 0, 0, 120), width=round(1.0 * k))
    d.ellipse(box(S * 0.5), outline=(0, 0, 0, 230), width=round(2.2 * k))
    d.arc(box(S * 0.4955), 188, 265, fill=(255, 255, 255, 170), width=round(1.0 * k))
    out = down(im, S)
    hole = _disc_mask(S, r0)
    sh = ImageChops.multiply(ImageChops.subtract(hole, ImageChops.offset(hole, 7, 8)).filter(ImageFilter.GaussianBlur(4)), hole)
    res = _flat(S, (0, 0, 0), sh.point(lambda v: v * 200 // 255))
    res.alpha_composite(out)
    return res


# hour -> (count of bars, outer radius, length, width), fractions of S
def _markers():
    m = {}
    for h in (1, 2, 4, 5, 7, 8, 10, 11):
        m[h] = (1, 0.425, 0.068, 0.034)
    for h in (6, 9):
        m[h] = (1, 0.425, 0.100, 0.044)
    m[0] = (2, 0.425, 0.100, 0.034)
    return m


def markers(S):
    """(greyscale faceted bars, heat-colour alpha) sharing one outline."""
    k = 4
    c = S / 2
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    heat = Image.new("L", im.size, 0)
    hd = ImageDraw.Draw(heat)
    for h, (count, ro, ln, w) in _markers().items():
        a = math.radians(h * 30)
        ux, uy = math.sin(a), -math.cos(a)
        px, py = -uy, ux
        ra, rb, hw = (ro - ln) * S, ro * S, w * S / 2
        for i in range(count):
            off = (i - (count - 1) / 2) * (w * S + 0.012 * S)

            def P(r, o, taper=True):
                t = max(0.0, min(1.0, (r - ra) / (rb - ra)))
                o2 = o * (0.72 + 0.28 * t) if taper else o
                return ((c + ux * r + px * (o2 + off)) * k, (c + uy * r + py * (o2 + off)) * k)
            bev = 2.6 * S / 438
            outer = [P(ra, -hw), P(rb, -hw), P(rb, hw), P(ra, hw)]
            inner = [P(ra + bev, -hw + bev), P(rb - bev, -hw + bev), P(rb - bev, hw - bev), P(ra + bev, hw - bev)]
            normals = [(-px, -py), (ux, uy), (px, py), (-ux, -uy)]
            d.polygon(outer, fill=(24, 24, 24, 255))
            for j, (nx, ny) in enumerate(normals):
                lam = -0.62 * nx - 0.78 * ny
                v = int(160 + 95 * lam)
                d.polygon([outer[j], outer[(j + 1) % 4], inner[(j + 1) % 4], inner[j]], fill=(v, v, v, 255))
            d.polygon(inner, fill=(214, 214, 214, 255))
            # a satin flat with a ridge of light down one side
            d.line([P(ra + bev * 1.5, -hw * 0.25), P(rb - bev * 1.5, -hw * 0.25)], fill=(250, 250, 250, 255), width=round(1.6 * k))
            d.line(outer + outer[:1], fill=(16, 12, 8, 255), width=round(1.0 * k))
            # heat tint creeping in from the inner end
            for s in range(14):
                r_a, r_b = ra + (rb - ra) * s / 24, ra + (rb - ra) * (s + 1) / 24
                hd.polygon([P(r_a, -hw), P(r_b, -hw), P(r_b, hw), P(r_a, hw)], fill=int(235 * (1 - s / 14) ** 1.1))
    bars = im.resize((S, S), Image.LANCZOS)
    heat = ImageChops.multiply(heat.resize((S, S), Image.LANCZOS), bars.getchannel("A"))
    hl = _flat(S, (255, 255, 255), heat)
    under = silhouette_shadow(bars, 2.2, 215)
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh.alpha_composite(under, (3, 4))
    return bars, hl, sh


def _window(S):
    w, h = round(S * 0.098), round(S * 0.076)
    return round(S / 2 + S * 0.328 - w / 2), round((S - h) / 2), w, h


def window(S):
    """Recessed date aperture: polished bevelled frame, inner shadow from the upper left."""
    x, y, w, h = _window(S)
    k = 4
    im, d = canvas(S, k)

    def rr(g, fill, rad):
        d.rounded_rectangle([(x - g) * k, (y - g) * k, (x + w + g) * k, (y + h + g) * k], radius=rad * k, fill=fill)
    rr(6, (14, 12, 10, 255), 8)

    def bevel(g, top, left, right, bottom):
        o = [((x - g) * k, (y - g) * k), ((x + w + g) * k, (y - g) * k), ((x + w + g) * k, (y + h + g) * k), ((x - g) * k, (y + h + g) * k)]
        i = [(x * k, y * k), ((x + w) * k, y * k), ((x + w) * k, (y + h) * k), (x * k, (y + h) * k)]
        for j, v in enumerate((top, right, bottom, left)):
            d.polygon([o[j], o[(j + 1) % 4], i[(j + 1) % 4], i[j]], fill=v + (255,))
    bevel(5, (222, 205, 176), (188, 170, 142), (96, 82, 64), (68, 58, 46))
    d.rectangle([x * k, y * k, (x + w) * k, (y + h) * k], fill=(12, 12, 14, 255))
    out = down(im, S)
    out = shadow(out, 2, 3, 2.0, 170)
    ap = Image.new("L", (S, S), 0)
    ImageDraw.Draw(ap).rectangle([x, y, x + w - 1, y + h - 1], fill=255)
    inner = ImageChops.subtract(ap, ImageChops.offset(ap, 3, 4)).filter(ImageFilter.GaussianBlur(1.2))
    lift = _flat(S, (70, 72, 80), ImageChops.multiply(ImageChops.subtract(ap, inner), ap).point(lambda v: v * 70 // 255))
    out.alpha_composite(lift)
    return out


def sheen(S):
    """Two soft opposite glints, rotating slowly over the steel."""
    c = S / 2
    n = 110
    g = Image.new("L", (n, n))
    px = []
    for j in range(n):
        for i in range(n):
            a = math.atan2(j + 0.5 - n / 2, i + 0.5 - n / 2)
            r = math.hypot(i + 0.5 - n / 2, j + 0.5 - n / 2) / (n / 2)
            px.append(int(46 * abs(math.cos(a)) ** 14 * min(1.0, r * 2.2)))
    g.putdata(px)
    a = ImageChops.multiply(g.resize((S, S), Image.BICUBIC), _disc_mask(S, S * DIAL))
    return _flat(S, (255, 246, 228), a)


def _hand_pts(S, L, w, tail):
    """Right-hand profile (up, half width) of a broad sword: clipped point, waisted neck, weighted tail."""
    u = S / 438
    return [(L, 0.3), (L - w * 1.35, w / 2), (L * 0.27, w * 0.30), (18 * u, w * 0.19), (12 * u, w * 0.30),
            (-6 * u, w * 0.30), (-tail * 0.55, w * 0.20), (-tail, w * 0.37), (-tail - 3 * u, w * 0.1)]


def sword(S, L, w, tail):
    """Forged sword: a black edge, polished left bevel, satin right bevel, a pale lume fuller."""
    k = 6
    c = S / 2
    prof = _hand_pts(S, L, w, tail)
    right = [((c + hw) * k, (c - r) * k) for r, hw in prof]
    left = [((c - hw) * k, (c - r) * k) for r, hw in prof]
    spine_t, spine_b = (c * k, right[0][1]), (c * k, right[-1][1])
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon(left + [spine_b, spine_t], fill=(250, 250, 252, 255))
    d.polygon(right + [spine_b, spine_t], fill=(160, 164, 172, 255))
    # polish: each bevel darkens towards the hub and carries one crisp glint
    shade = Image.new("L", (1, S * k), 255)
    for yy in range(S * k):
        t = max(0.0, min(1.0, (c - yy / k) / L))
        shade.putpixel((0, yy), int(255 * (0.70 + 0.30 * t ** 0.6)))
    body = ImageChops.multiply(im.convert("RGB"), shade.resize(im.size).convert("RGB")).convert("RGBA")
    body.putalpha(im.getchannel("A"))
    im = body
    d = ImageDraw.Draw(im)
    d.line([spine_t, (c * k, (c + tail * 0.5) * k)], fill=(96, 98, 108, 255), width=round(0.9 * k))
    lw = w * 0.14
    y0, y1 = L * 0.34, L - w * 1.7
    d.polygon([((c + x) * k, (c - y) * k) for x, y in ((-lw * 0.75, y0), (-lw * 1.3, y1), (0, y1 + w * 0.55), (lw * 1.3, y1), (lw * 0.75, y0))],
              fill=(255, 240, 200, 255), outline=(40, 34, 26, 255), width=round(0.9 * k))
    a = im.getchannel("A")
    edge = Image.new("L", im.size, 0)
    ed = ImageDraw.Draw(edge)
    ring = left + right[::-1] + left[:1]
    ed.line(ring, fill=255, width=round(4.4 * k), joint="curve")
    ed.polygon(ring, fill=255)
    out = _flat_big(im.size, (10, 8, 7), edge)
    out.alpha_composite(im)
    return out.resize((S, S), Image.LANCZOS)


def _flat_big(size, col, a):
    im = Image.new("RGBA", size, col + (0,))
    im.putalpha(a)
    return im


def cap(S):
    return metal_cap(S, S * 0.029, [(0, "#3a2a18"), (0.5, "#a9814f"), (1, "#fbe6bd")], rim="#0c0906")


def _smooth01(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def night_steel(S, bright, relief):
    """The folded steel under the moon (greyscale, tinted live like the lit layers): a soft pool of light a
    little above and left of the centre, the hard layers catching it, their upper-left edges brightest,
    the etched valleys black. Falls continuously to true black."""
    rnd = random.Random(61)
    mask = bright.getchannel("A").load()
    edge = relief.load()

    def f(x, y):
        d = math.hypot(x + 0.5 - 0.45 * S, y + 0.5 - 0.43 * S) / S
        pool = _smooth01(1 - d / 0.39) ** 1.4
        r, _, _, al = edge[x, y]
        glint = al / 255 if r > 128 else 0.0
        m = mask[x, y] / 255
        v = pool * (100 * m ** 1.8 + 125 * glint) - 5
        return max(0, min(255, int(v + rnd.random())))

    g = Image.new("L", (S, S))
    g.putdata([f(x, y) for y in range(S) for x in range(S)])
    return g.convert("RGB")


def night_bezel(S, ring):
    """A crescent of moonlight on the forged ring at the upper left, gone by the half-way round."""
    c = S / 2
    lamp = math.radians(-135)
    n = S // 3
    m = Image.new("L", (n, n))
    m.putdata([round(72 * max(0.0, math.cos(math.atan2(y + 0.5 - n / 2, x + 0.5 - n / 2) - lamp)) ** 4)
               for y in range(n) for x in range(n)])
    out = ImageChops.multiply(ring.convert("RGB"), m.resize((S, S), Image.BICUBIC).convert("RGB")).convert("RGBA")
    out.putalpha(ring.getchannel("A"))
    return out


def night_metal(layer, level):
    """A part with its lights turned down as a whole: same pixels, same shape."""
    out = layer.convert("RGB").point([round(v * level) for v in range(256)] * 3).convert("RGBA")
    out.putalpha(layer.getchannel("A"))
    return out


def build(S):
    u = S / 438
    ground, bright, relief = dial_layers(S)
    bars, heat, bars_sh = markers(S)
    imgs = {"ground": ground, "bright": bright, "relief": relief, "bezel": bezel(S), "edges": bezel_edges(S),
            "bars": bars, "heat": heat, "bars_sh": bars_sh, "win": window(S), "sheen": sheen(S), "cap": cap(S)}
    hl, hw, ht = 132 * u, 30 * u, 30 * u
    ml, mw, mt = 186 * u, 22 * u, 36 * u
    imgs["hour"], imgs["minute"] = sword(S, hl, hw, ht), sword(S, ml, mw, mt)
    imgs["hour_sh"] = silhouette_shadow(imgs["hour"], 3.0, 180)
    imgs["minute_sh"] = silhouette_shadow(imgs["minute"], 3.2, 165)
    imgs["aod_steel"] = night_steel(S, bright, relief)
    imgs["aod_bezel"] = night_bezel(S, imgs["bezel"])
    imgs["aod_bars"] = night_metal(bars, 0.63)
    imgs["aod_win"] = night_metal(imgs["win"], 0.45)
    imgs["hour_aod"] = night_metal(imgs["hour"], 0.86)
    imgs["minute_aod"] = night_metal(imgs["minute"], 0.86)
    imgs["cap_aod"] = night_hand(imgs["cap"], lo=40, hi=165, halo=0)

    wx, wy, ww, wh = _window(S)
    date = text(wx, wy, ww, wh, "%s", ["[DAY]"], size=23 * u, color="#ffffff", weight="SEMI_BOLD")
    date = date.replace('color="#ffffffff"', f'color="{cfg(5)}"')
    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    # one turn in two minutes; the two glints are opposite, so the light crosses once a minute
    sheen_expr = "([MINUTE] * 60 + [SECOND_MILLISECOND]) * 3 % 360"
    glide = (f'<Transform target="angle" value="{sheen_expr}"><Animation duration="0.1" interpolation="LINEAR" '
             'angleDirection="CLOCKWISE" fps="15"/></Transform>')
    configs, strings = theme_config(THEMES, label="Steel")
    sec_len, sec_tail = S * 0.415, S * 0.11
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("ground", S), 0),
            tinted(full_image("bright", S), 1),
            full_image("relief", S),
            full_image("sheen", S, glide),
            full_image("edges", S),
            tinted(full_image("bezel", S), 2),
            full_image("bars_sh", S),
            tinted(full_image("bars", S), 3),
            tinted(full_image("heat", S), 4).replace('alpha="255"', 'alpha="190"'),
            full_image("win", S),
            date,
            shadow_part("hour_sh", S, hour_expr, 4, 6),
            rotating("hour", S, hour_expr),
            shadow_part("minute_sh", S, min_expr, 6, 8),
            rotating("minute", S, min_expr),
            shadow_second(S, sec_len, sec_tail, width=2.6, a=110, dx=6, dy=9),
            second_hand(S, sec_len, sec_tail, cfg(5), width=2.0, cw=(6 * u, sec_tail - 8 * u)),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("aod_steel", S), 1),
            tinted(full_image("aod_bezel", S), 2),
            tinted(full_image("aod_bars", S), 3),
            tinted(full_image("heat", S), 4).replace('alpha="255"', 'alpha="120"'),
            full_image("aod_win", S),
            date.replace('alpha="255"', 'alpha="190"', 1),
            hands(S, "hour_aod", "minute_aod"),
            full_image("cap_aod", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("damascus", S, "10:08:32", spec=spec).convert("RGB")
    return spec
