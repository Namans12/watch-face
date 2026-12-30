"""Ammonite: a cut and polished fossil shell set in dark slate inside a thin gold bezel. The shell is a
true logarithmic spiral, its eye on the centre of the dial, seen through a round gold-lipped recess; curved septa divide it into chambers filled with crystal, and flecks of colour
play across them as the wrist turns. Slim gold hands and applied markers. Amber, Opal or Slate."""
from faces.lib import *
from faces.guilloche import smooth, shadow, silhouette_shadow, facet_hand, metal_cap, tinted, shadow_part, shadow_second, second_hand, night_hand

NAME = "Ammonite"
CLOCK = "ANALOG"

# stone, chamber crystal, deeper crystal, fire one, fire two, septa and shell wall
THEMES = [
    ("Amber", ["#8d939c", "#f0a43c", "#a9441a", "#ffe27a", "#8dffc4", "#fff0cf"]),
    ("Opal", ["#7f89a0", "#c4e6ee", "#6f78d8", "#6dffc8", "#ff8fd4", "#f6fdff"]),
    ("Slate", ["#a39a8d", "#a3b4c6", "#3f5a78", "#8fd6ff", "#d9b0ff", "#e8edf4"]),
]

GROWTH = 1.95  # whorl expansion per turn
B = math.log(GROWTH) / (2 * math.pi)
TREF = 6 * math.pi  # the spiral wall runs out under the recess lip here
STEP = 2 * math.pi / 15  # one chamber
TURN = math.radians(48)  # where that happens (lower right)
CLIP = 0.388  # radius of the recess / S
RING = 0.400  # outer edge of its gold lip


def E(cx, cy, r, k=4):
    return [(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k]


def noise(N, cell, seed):
    n = max(2, int(N / cell) + 3)
    small = Image.frombytes("L", (n, n), random.Random(seed).randbytes(n * n))
    return small.resize((round(n * cell), round(n * cell)), Image.BICUBIC).crop((0, 0, N, N))


def white(mask, colour=(255, 255, 255)):
    im = Image.new("RGBA", mask.size, colour + (0,))
    im.putalpha(mask)
    return im


def scale(S):
    """The spiral's scale: its eye is the dial centre."""
    return S * CLIP / math.exp(B * TREF)


def septum(u):
    """Forward bow of a septum across the whorl: one smooth S-curve."""
    return 0.27 * math.sin(math.pi * u) - 0.045 * math.sin(2 * math.pi * u)


def septum_slope(u):
    return 0.27 * math.pi * math.cos(math.pi * u) - 0.09 * math.pi * math.cos(2 * math.pi * u)


def shell(S):
    """All shell layers, computed once per pixel at 2x."""
    k = 2
    N = S * k
    a = scale(S) * k
    c = px0 = py0 = N / 2
    edge = S * CLIP * k + k
    rnd = random.Random(12)
    chambers = [(rnd.uniform(0.80, 1.06), rnd.random(), rnd.random()) for _ in range(400)]
    cell = 9 * k
    G = int(N / cell) + 3
    seeds = [[((i - 1 + rnd.random()) * cell, (j - 1 + rnd.random()) * cell, rnd.random(), rnd.uniform(-1, 1), rnd.uniform(-1, 1))
              for i in range(G + 1)] for j in range(G + 1)]
    patch = noise(N, N * 0.075, 41).tobytes()
    cloud = noise(N, N * 0.028, 42).tobytes()
    fine = noise(N, 2.2 * k, 43).tobytes()
    band = noise(N, 9 * k, 44).tobytes()
    base, deep, fire1, fire2, lines, dark, gloss, inside, relief = (bytearray(N * N) for _ in range(9))
    lx, ly = -0.64, -0.77
    two = 2 * math.pi
    lg = math.log
    for y in range(N):
        Y = y + 0.5 - py0
        for x in range(N):
            X = x + 0.5 - px0
            r = math.hypot(X, Y) or 0.001
            if r > edge:
                continue
            th = math.atan2(Y, X)
            ang = (th - TURN) % two
            T = ang + two * math.ceil((lg(r / a) / B - ang) / two)
            ro = a * math.exp(B * T)
            ri = ro / GROWTH
            u = (r - ri) / (ro - ri)
            u = max(0.0, min(1.0, u))
            i = y * N + x
            inside[i] = 255
            face = (X * lx + Y * ly) / r
            width = ro - ri
            dome = math.sin(math.pi * (0.08 + 0.84 * u)) ** 0.6
            shine = 0.20 * face * (2 * u - 1)
            wall = max(0.7 * k, min(2.2 * k, 0.05 * width))  # half thickness
            d_wall = min(ro - r, r - ri)
            bend = T - septum(u)
            n = int(bend // STEP)
            fr = bend / STEP - n
            # true distance to the nearest septum, so every wire has the same thickness
            slope = septum_slope(u)
            du_dth = -B * (r / ro) / (1 - 1 / GROWTH)
            grad = math.hypot((1 - slope * du_dth) / r, slope / width)
            # voronoi crystal
            gx, gy = int((x + 0.5) / cell) + 1, int((y + 0.5) / cell) + 1
            best = second = 1e12
            hit = None
            for jj in (gy - 1, gy, gy + 1):
                row = seeds[min(G, max(0, jj))]
                for ii in (gx - 1, gx, gx + 1):
                    s = row[min(G, max(0, ii))]
                    d = (s[0] - x) ** 2 + (s[1] - y) ** 2
                    if d < best:
                        best, second, hit = d, best, s
                    elif d < second:
                        second = d
            seam = math.sqrt(second) - math.sqrt(best)
            _, _, h, tx, ty = hit
            glint = max(0.0, tx * lx + ty * ly)
            p, q, f = patch[i] - 128, cloud[i] - 128, fine[i] - 128
            lum, m, _ = chambers[n % 400]
            depth = smooth(0.0, 0.85, fr)  # each chamber brightens away from its older wall
            # agate banding that follows the chamber walls
            agate = math.sin(min(u, 1 - u, fr * 0.8, (1 - fr) * 0.8) * 46 + p / 34)
            v = (0.44 + 0.36 * depth + 0.20 * dome + shine + (h - 0.5) * 0.11 + glint * 0.09 + q / 800 + f / 1600
                 + 0.055 * agate * (1 - depth * 0.5)) * lum
            if seam < 1.1 * k:
                v += 0.035
            mixd = max(0.0, min(1.0, (m - 0.45) * 1.9 + p / 115 + 0.45 * (1 - depth) - 0.15))
            # fire: whole crystal facets flash
            wx = max(0.0, (p + 12) / 62)
            wy = max(0.0, (-q + 10) / 56)
            if h > 0.56:
                fire1[i] = int(min(255, 255 * min(1.0, wx) * (0.45 + 0.55 * glint) * dome))
            elif h < 0.36:
                fire2[i] = int(min(255, 255 * min(1.0, wy) * (0.45 + 0.55 * glint) * dome))
            # septum wire
            dist = min(fr, 1 - fr) * STEP / grad
            sw = min(0.95 * k, 0.04 * width)  # half thickness, finer only in the innermost turns
            cover = max(0.0, min(1.0, sw + 0.5 - dist))
            lines[i] = int(255 * cover)
            behind = fr * STEP / grad - sw
            if not cover and behind < 5.0 * k:
                dark[i] = int(115 * max(0.0, 1 - behind / (5.0 * k)))
            # shell wall with its mother-of-pearl edge
            if d_wall < wall + 0.5:
                cover = min(1.0, wall + 0.5 - d_wall)
                lines[i] = max(lines[i], int(255 * cover))
                fire1[i] = fire2[i] = 0
                if ro - r < wall:
                    fire2[i] = 80 if (T * 2.2) % 2 < 1 else 0
                    fire1[i] = 80 - fire2[i]
                dark[i] = 0
                v = max(v, 0.72 + 0.2 * face)
            elif d_wall < wall + 4.0 * k:
                dark[i] = max(dark[i], int(140 * (1 - (d_wall - wall) / (4.0 * k))))
            # always-on relief in raking light: every chamber rises out of shadow to its next septum,
            # and the coiled wall stands proud as a rounded ridge
            rise = smooth(0.30, 1.0, fr) ** 1.5 * dome * (0.82 + 0.28 * h)
            if d_wall < 2.2 * wall:
                ridge = (1 - d_wall / (2.2 * wall)) * (0.66 + 0.22 * face)
                rise = max(rise, ridge)
            relief[i] = int(255 * max(0.0, min(1.0, rise)))
            # keep the middle of the dial quiet under the hands
            calm = math.exp(-(((x - c) ** 2 + (y - c) ** 2) / (N * 0.12) ** 2))
            v *= 1 - 0.40 * calm
            lines[i] = int(lines[i] * (1 - 0.55 * calm))
            fire1[i] = int(fire1[i] * (1 - 0.7 * calm))
            fire2[i] = int(fire2[i] * (1 - 0.7 * calm))
            base[i] = int(255 * max(0.0, min(1.0, v)))
            deep[i] = int(255 * mixd)
            # domed polish: one broad highlight across the upper left
            g = math.exp(-(((x - N * 0.34) ** 2) + ((y - N * 0.27) ** 2)) / (2 * (N * 0.13) ** 2))
            gloss[i] = int(70 * g)

    def img(buf):
        return Image.frombytes("L", (N, N), bytes(buf)).resize((S, S), Image.LANCZOS)
    cover = img(inside)
    lum = img(base)
    out = {}
    hole = Image.new("L", (S * 4, S * 4), 0)
    ImageDraw.Draw(hole).ellipse(E(S / 2, S / 2, S * CLIP + 0.5), fill=255)
    hole = down(hole, S)
    cover = ImageChops.multiply(cover.point(lambda v: 255 if v else 0), hole)
    out["shell"] = Image.merge("RGBA", (lum, lum, lum, cover))
    out["deep"] = Image.merge("RGBA", (lum, lum, lum, ImageChops.multiply(img(deep), hole)))
    out["fire1"] = white(ImageChops.multiply(img(fire1), hole))
    out["fire2"] = white(ImageChops.multiply(img(fire2), hole))
    out["septa"] = white(ImageChops.multiply(img(lines), hole))
    top = white(img(dark), (22, 8, 2))
    top.alpha_composite(white(img(gloss), (255, 252, 244)))
    top.putalpha(ImageChops.multiply(top.getchannel("A"), hole))
    out["polish"] = top
    out["relief"] = ImageChops.multiply(img(relief), hole)
    return out


def stone(S):
    """Greyscale cleft slate round the recess."""
    g = Image.new("L", (S, S), 106)
    for im, w in ((noise(S, S * 0.20, 2), 0.34), (noise(S, S * 0.055, 3), 0.30), (noise(S, 6, 4), 0.20), (noise(S, 1.6, 5), 0.20)):
        g = ImageChops.add(g, im.point(lambda v, w=w: int(128 + (v - 128) * w)), 1, -128)
    # cleavage ledges: emboss a coarse noise field sampled in flat steps
    h = noise(S, S * 0.11, 9).point(lambda v: (v // 34) * 34).filter(ImageFilter.GaussianBlur(0.8))
    moved = ImageChops.offset(h, 2, 2)
    g = ImageChops.add(g, ImageChops.subtract(h, moved, 1, 128).point(lambda v: int(128 + (v - 128) * 0.8)), 1, -128)
    d = ImageDraw.Draw(g)
    rnd = random.Random(6)
    for _ in range(S * 2):  # mica
        x, y = rnd.randrange(S), rnd.randrange(S)
        d.point((x, y), fill=rnd.choice((190, 165, 60, 215)))
    vig = Image.new("L", (S, S), 255)
    v = ImageDraw.Draw(vig)
    for i in range(30):
        r = S * (0.50 - 0.20 * i / 29)
        v.ellipse(E(S / 2, S / 2, r, 1), fill=int(255 * (0.62 + 0.38 * smooth(0, 1, i / 29))))
    g = ImageChops.multiply(g, vig.filter(ImageFilter.GaussianBlur(4)))
    out = Image.merge("RGBA", (g, g, g, Image.new("L", (S, S), 255)))
    return out


GOLD = [(0, "#4a3008"), (0.35, "#8f6a20"), (0.6, "#d3a84a"), (0.82, "#f6db8c"), (1, "#fff6d2")]


def bezel(S):
    c = S / 2
    k = 3
    N = S * k
    out = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    r0, r1 = S * 0.4775, S * 0.5
    for q in range(8):
        t = (q + 0.5) / 8
        ro = r1 - (r1 - r0) * q / 8
        roll = math.cos(math.pi * t)
        for i in range(180):
            a = i * 2
            lam = math.cos(math.radians(a + 1 + 45))
            v = 0.50 + 0.20 * math.cos(math.radians(2 * (a + 46))) + 0.30 * roll * lam + 0.20 * math.sin(math.pi * t)
            col = tuple(int(x) for x in ramp(GOLD, v))
            d.pieslice(E(c, c, ro, k), a - 90, a - 87.6, fill=col + (255,))
    d.ellipse(E(c, c, r0, k), fill=(0, 0, 0, 0))
    d.ellipse(E(c, c, r0, k), outline=(20, 12, 4, 255), width=2 * k)
    ring = down(out, S)
    return shadow(ring, 2, 3, 3, 150)


def recess(S):
    """The round recess: the lip's shadow on the shell and a thin gold ring with a bright far side."""
    c = S / 2
    k = 3
    N = S * k
    hole = Image.new("L", (N, N), 0)
    ImageDraw.Draw(hole).ellipse(E(c, c, S * CLIP, k), fill=255)
    moved = Image.new("L", (N, N), 0)
    ImageDraw.Draw(moved).ellipse(E(c + 6, c + 8, S * CLIP, k), fill=255)
    inner = ImageChops.multiply(ImageChops.subtract(hole, moved).filter(ImageFilter.GaussianBlur(4.5 * k)), hole)
    out = white(inner.point(lambda v: min(255, int(v * 1.5)) * 200 // 255), (8, 4, 0))
    d = ImageDraw.Draw(out)
    r0, r1 = S * CLIP - 0.5, S * RING
    for q in range(6):
        t = (q + 0.5) / 6
        ro = r1 - (r1 - r0) * q / 6
        for i in range(180):
            a = i * 2
            lam = math.cos(math.radians(a + 1 + 45))
            v = 0.56 + 0.30 * math.cos(math.pi * t) * lam + 0.22 * math.sin(math.pi * t) + 0.10 * math.cos(math.radians(2 * (a + 46)))
            col = tuple(int(x) for x in ramp(GOLD, v))
            d.pieslice(E(c, c, ro, k), a - 90, a - 87.6, fill=col + (255,))
        # keep what is inside the lip
    lip = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    ring = Image.new("L", (N, N), 0)
    rd = ImageDraw.Draw(ring)
    rd.ellipse(E(c, c, r1, k), fill=255)
    rd.ellipse(E(c, c, r0, k), fill=0)
    lip.paste(out, (0, 0), ring)
    ld = ImageDraw.Draw(lip)
    ld.ellipse(E(c, c, r0 + 0.3, k), outline=(30, 18, 4, 255), width=k)
    ld.ellipse(E(c, c, r1 + 0.4, k), outline=(16, 10, 4, 220), width=k)
    shade = white(inner.point(lambda v: min(255, int(v * 1.5)) * 200 // 255), (8, 4, 0))
    shade.alpha_composite(lip)
    return down(shade, S)


def markers(S):
    """Applied gold batons with two facets; longer at the quarters, doubled at twelve."""
    c = S / 2
    k = 4
    im, d = canvas(S, k)

    def baton(ang, r0, r1, w, off=0.0):
        a = math.radians(ang)
        ux, uy = math.sin(a), -math.cos(a)
        qx, qy = -uy, ux

        def P(r, s):
            return ((c + ux * r + qx * (off + s)) * k, (c + uy * r + qy * (off + s)) * k)
        h = w / 2
        lit = qx * -0.64 + qy * -0.77 > 0
        d.polygon([P(r0, h + 0.9), P(r1 + 0.7, h + 0.9), P(r1 + 0.7, -h - 0.9), P(r0, -h - 0.9)], fill=(40, 24, 6, 255))
        for side in (1, -1):
            bright = (side > 0) == lit
            d.polygon([P(r0 + 1, 0), P(r1, 0), P(r1, side * h), P(r0 + 1, side * h)],
                      fill=(255, 232, 162, 255) if bright else (170, 126, 48, 255))
        d.line([P(r0 + 1, 0), P(r1, 0)], fill=(255, 250, 225, 255), width=round(0.7 * k))

    for h in range(12):
        if h == 0:
            for off in (-S * 0.0105, S * 0.0105):
                baton(0, S * 0.404, S * 0.464, S * 0.0125, off)
        elif h % 3 == 0:
            baton(h * 30, S * 0.412, S * 0.464, S * 0.0160)
        else:
            baton(h * 30, S * 0.428, S * 0.464, S * 0.0100)
    out = im.resize((S, S), Image.LANCZOS)
    return shadow(out, 2, 3, 1.6, 170)


def hand(S, L, w, tail):
    seg = [(L, 0.4), (L * 0.62, w * 0.34), (L * 0.20, w / 2), (S * 0.045, w * 0.30), (-tail * 0.5, w * 0.24),
           (-tail * 0.78, w * 0.46), (-tail, w * 0.22)]
    img = facet_hand(S, [seg], [(0, "#fff4cc"), (0.5, "#f9df94"), (1, "#f3d17c")], [(0, "#c3943a"), (0.5, "#9c7024"), (1, "#b08232")],
                     edge_lit="#fffbea", edge_dark="#5a3d0c", ridge="#fff8da")
    edge = white(down(img.getchannel("A").filter(ImageFilter.MaxFilter(13)), S), (24, 12, 4))
    body = down(img, S)
    edge.alpha_composite(body)
    return edge, body


# ------------------------------------------------------------------------------------ always-on

def field(S, fn, n=110):
    """A smooth brightness field: fn(x, y) in 438 px units, 0-1."""
    m = Image.new("L", (n, n))
    m.putdata([round(255 * max(0.0, min(1.0, fn((i + 0.5) / n * 438, (j + 0.5) / n * 438)))) for j in range(n) for i in range(n)])
    return m.resize((S, S), Image.BICUBIC)


def dithered(v, floor=5):
    """Break up banding, then take a small floor off so that every fade reaches true black without an edge."""
    rnd = random.Random(5)
    noise_ = Image.frombytes("L", v.size, bytes(rnd.choice((0, 1, 1, 2)) for _ in range(v.width * v.height)))
    return ImageChops.subtract(ImageChops.add(v, noise_, 1.0, -1), Image.new("L", v.size, floor))


def dimmed(im, level):
    """A whole metal part with the lights down: same pixels, its own colours, no shadow."""
    im = im.convert("RGBA")
    out = im.convert("RGB").point([round(v * level) for v in range(256)] * 3).convert("RGBA")
    out.putalpha(im.getchannel("A").point(lambda v: 0 if v < 40 else v))
    return out


def night(S, shell_layers):
    """The shell lit from the upper left: each chamber rises from shadow to a lit lip, the far side of
    the fossil sinks into black, and a little of the crystal fire stays on the lit side."""
    def lamp(x, y):
        return 1.0 - smooth(0.0, 1.0, (math.hypot(x - 135, y - 140) - 0) / 215)
    lamp_ = field(S, lamp)
    lum = shell_layers.pop("relief")
    cover = shell_layers["shell"].getchannel("A")
    body = dithered(ImageChops.multiply(lum.point([round(240 * (v / 255) ** 3.2) for v in range(256)]), lamp_))
    wire = shell_layers["septa"].getchannel("A")
    out = {"aod_shell": Image.merge("RGBA", (body, body, body, cover)),
           "aod_deep": Image.merge("RGBA", (body, body, body, shell_layers["deep"].getchannel("A").point(lambda v: v * 2 // 5)))}
    out["aod_septa"] = white(dithered(ImageChops.multiply(wire.point(lambda v: v * 150 // 255), lamp_)))
    for n in (1, 2):
        fire = shell_layers[f"fire{n}"].getchannel("A")
        out[f"aod_fire{n}"] = white(ImageChops.multiply(fire.point(lambda v: v * 75 // 255), lamp_))
    lip = recess(S)
    alpha = ImageChops.multiply(lip.getchannel("A"), field(S, lambda x, y: lamp(x + 25, y + 25)))
    out["aod_lip"] = dimmed(lip, 0.55)
    out["aod_lip"].putalpha(alpha)
    return out


def build(S):
    imgs = shell(S)
    imgs["stone"] = stone(S)
    imgs["recess"] = recess(S)
    imgs["bezel"] = bezel(S)
    imgs["markers"] = markers(S)
    imgs["hour"], hb = hand(S, S * 0.265, S * 0.044, S * 0.064)
    imgs["minute"], mb = hand(S, S * 0.405, S * 0.032, S * 0.082)
    imgs["hour_sh"] = silhouette_shadow(imgs["hour"], 3.0, 200)
    imgs["minute_sh"] = silhouette_shadow(imgs["minute"], 3.4, 185)
    imgs["cap"] = metal_cap(S, S * 0.0225, GOLD, rim="#241604")
    imgs.update(night(S, imgs))
    imgs["aod_marks"] = dimmed(markers(S), 0.70)
    imgs["aod_cap"] = dimmed(imgs["cap"], 0.80)
    imgs["hour_aod"] = night_hand(hb, lo=110, hi=212, halo=210)
    imgs["minute_aod"] = night_hand(mb, lo=110, hi=212, halo=210)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    # the fire answers the wrist and breathes slowly (periods divide the minute)
    tilt = "clamp([ACCELEROMETER_ANGLE_X] + [ACCELEROMETER_ANGLE_Y], -60, 60) * 0.0524"
    phase = f"([SECOND_MILLISECOND] * 0.6283185 + {tilt})"
    a1 = f"165 + 90 * sin({phase})"
    a2 = f"165 - 90 * sin({phase})"

    def fire(res, idx, expr):
        inner = (f'<Transform target="alpha" value="{xml_escape(expr)}"><Animation duration="0.1" interpolation="LINEAR"/></Transform>')
        return tinted(part_image(res, 0, 0, S, S, inner=inner, alpha=165), idx)

    sec_len, sec_tail = S * 0.440, S * 0.100
    configs, strings = theme_config(THEMES, label="Stone")
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("stone", S), 0),
            tinted(full_image("shell", S), 1),
            tinted(full_image("deep", S), 2),
            fire("fire1", 3, a1),
            fire("fire2", 4, a2),
            tinted(full_image("septa", S), 5),
            full_image("polish", S),
            full_image("recess", S),
            full_image("markers", S),
            full_image("bezel", S),
            shadow_part("hour_sh", S, hour_expr, 5, 7),
            rotating("hour", S, hour_expr),
            shadow_part("minute_sh", S, min_expr, 7, 10),
            rotating("minute", S, min_expr),
            shadow_second(S, sec_len, sec_tail, width=2.0, a=100, dx=3, dy=5),
            second_hand(S, sec_len, sec_tail, "#fff0c4", width=1.5, cw=(S * 0.010, S * 0.076)),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("aod_shell", S), 1),
            tinted(full_image("aod_deep", S), 2),
            tinted(full_image("aod_fire1", S), 3),
            tinted(full_image("aod_fire2", S), 4),
            tinted(full_image("aod_septa", S), 5),
            full_image("aod_lip", S),
            full_image("aod_marks", S),
            hands(S, "hour_aod", "minute_aod"),
            full_image("aod_cap", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("ammonite", S, "10:08:32", spec=spec).convert("RGB")
    return spec
