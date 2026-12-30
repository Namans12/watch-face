"""Zen Garden: a dry sand garden seen from above, in a round wooden tray. Raked ridges run as calm
parallel lines and bend into rings round two groups of stones; moss gathers at their feet, pebbles mark
the hours (a pair at twelve), a small wooden tile carries the date and the hands are dark lacquered wood.
A single maple leaf circles the garden once a minute. Day, Dusk or Moonlight."""
from faces.lib import *
from faces.guilloche import smooth, shadow, silhouette_shadow, facet_hand, metal_cap, night_hand, tinted, shadow_part

NAME = "Zen Garden"
CLOCK = "ANALOG"

# sand, objects (stones, pebbles, tray), light falling across the garden
THEMES = [
    ("Day", ["#f4e8cc", "#ffffff", "#fff2d0"]),
    ("Dusk", ["#efb796", "#f4cdbb", "#ff8a48"]),
    ("Moonlight", ["#9fb2d8", "#aabde4", "#d4e4ff"]),
]

# x, y, rx, ry, seed (dial units of 438); stones sharing a group share their rake rings
GROUPS = [
    dict(stones=[(132, 290, 39, 31, 4), (178, 320, 15, 12, 11)], reach=45),
    dict(stones=[(301, 134, 27, 22, 23)], reach=40),
]
MOSS = [(104, 314, 18, 1), (119, 325, 12, 2), (96, 298, 9, 3), (190, 309, 7, 4), (323, 148, 13, 5), (331, 136, 7, 6)]
PITCH = 13.6
LIGHT = (-0.55, -0.62, 0.56)


def _norm(v):
    L = math.sqrt(sum(a * a for a in v))
    return tuple(a / L for a in v)


def sand(S):
    """Greyscale raked sand (tinted live)."""
    M = round(S * 1.5)
    u = M / 438
    f = []
    for y in range(M):
        Y = (y + 0.5) / u
        for x in range(M):
            X = (x + 0.5) / u
            best, reach = 1e9, 0
            for g in GROUPS:
                d = 1e9
                for sx, sy, rx, ry, _ in g["stones"]:
                    q = (math.hypot((X - sx) / rx, (Y - sy) / ry) - 1) * (rx + ry) / 2
                    if q < d:  # soft union, so neighbouring rings merge without a corner
                        d, q = q, d
                    h = max(0.0, 9 - abs(d - q)) / 9
                    d -= h * h * 9 / 4
                if d - g["reach"] < best - reach:
                    best, reach = d, g["reach"]
            wav = Y + 0.11 * X + 3.4 * math.sin(X / 61 + 0.6) + 1.6 * math.sin(X / 23 + Y / 90)
            blend = smooth(reach - 1.4, reach + 1.4, best)
            h = 0.0
            if blend < 1:
                h += (1 - blend) * (1 - abs(math.sin(math.pi * (best - 1.5) / PITCH)) ** 0.9)
            if blend > 0:
                h += blend * (1 - abs(math.sin(math.pi * wav / PITCH)) ** 0.9)
            f.append(h)
    lx, ly, lz = _norm(LIGHT)
    amp = 3.7 * u  # ridge height in pixels
    rnd = random.Random(5)
    out = bytearray(M * M)
    c = M / 2
    for y in range(M):
        for x in range(M):
            i = y * M + x
            nx = -(f[i + 1 if x < M - 1 else i] - f[i - 1 if x else i]) * amp / 2
            ny = -(f[i + M if y < M - 1 else i] - f[i - M if y else i]) * amp / 2
            lam = (nx * lx + ny * ly + lz) / math.sqrt(nx * nx + ny * ny + 1)
            v = 221 + (lam - lz) * 104 + (f[i] - 0.3) * 14
            dx, dy = (x - c) / c, (y - c) / c
            v += -7 * (dx + dy) - 16 * (dx * dx + dy * dy) ** 2
            out[i] = int(max(0, min(255, v)))
    im = Image.frombytes("L", (M, M), bytes(out)).resize((S, S), Image.LANCZOS)
    noise = Image.frombytes("L", (S, S), rnd.randbytes(S * S)).point(lambda v: 128 + (v - 128) // 13)
    im = ImageChops.add(im, noise, 1, -128)
    d = ImageDraw.Draw(im)
    px = im.load()
    for _ in range(S * S // 70):  # single coarse grains, dark and glinting
        x, y = rnd.randrange(S - 1), rnd.randrange(S - 1)
        k = rnd.choice((-46, -30, -20, 24))
        d.point((x, y), fill=max(0, min(255, px[x, y] + k)))
    return im.convert("RGBA")


def _grain(N, cell, seed):
    """N x N smooth noise (bytes) with features about `cell` pixels wide."""
    n = int(N / cell) + 3
    small = Image.frombytes("L", (n, n), random.Random(seed).randbytes(n * n))
    return small.resize((round(n * cell), round(n * cell)), Image.BICUBIC).crop((0, 0, N, N)).tobytes()


def rock(rx, ry, seed, u, colour, facets=9, rough=1.0, turn=0.0):
    """One stone as an RGBA sprite: a faceted dome with grain, lit from the upper left."""
    k = 3
    Rx, Ry = rx * u * k, ry * u * k
    R = max(Rx, Ry)
    N = int(R * 2.5)
    c = N / 2
    rnd = random.Random(seed)
    planes = []
    for i in range(facets):
        a = 2 * math.pi * (i + rnd.random() * 0.7) / facets
        slope = rnd.uniform(0.55, 1.15)
        planes.append((-math.cos(a) * slope, -math.sin(a) * slope, rnd.uniform(0.78, 1.08)))
    planes.append((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), rnd.uniform(0.66, 0.76)))  # the flat crown
    edges = []
    for i in range(720):
        a = math.radians(i / 2 - 180)
        edges.append(1 + 0.20 * rough * (vnoise3(math.cos(a) * 2.1 + seed, math.sin(a) * 2.1, 0.5, seed) - 0.5)
                     + 0.06 * rough * (vnoise3(math.cos(a) * 6 + seed, math.sin(a) * 6, 1.5, seed) - 0.5))
    lump, grit, patch = _grain(N, 6 * u * k, seed), _grain(N, 2.4 * u * k, seed + 1), _grain(N, 11 * u * k, seed + 7)
    H = [0.0] * (N * N)
    A = bytearray(N * N)
    ca, sa = math.cos(turn), math.sin(turn)
    for y in range(N):
        for x in range(N):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            X, Y = (dx * ca + dy * sa) / Rx, (-dx * sa + dy * ca) / Ry
            q = math.hypot(X, Y)
            if q > 1.3:
                continue
            edge = edges[int((math.degrees(math.atan2(Y, X)) + 180) * 2) % 720]
            q /= edge
            if q >= 1:
                continue
            X, Y = X / edge, Y / edge
            h = math.sqrt(1 - q * q) * 0.95
            for pa, pb, pc in planes:
                h = min(h, pc + pa * X + pb * Y)
            n = (lump[y * N + x] - 128) / 440 + (grit[y * N + x] - 128) / 1100
            H[y * N + x] = max(0.0, h) + n * 0.22 * rough
            A[y * N + x] = 255
    lx, ly, lz = _norm(LIGHT)
    amp = min(Rx, Ry) * 0.85
    data = bytearray(N * N * 4)
    for y in range(2, N - 2):
        for x in range(2, N - 2):
            i = y * N + x
            if not A[i]:
                continue
            gx = (H[i + 2] if A[i + 2] else 0) - (H[i - 2] if A[i - 2] else 0)
            gy = (H[i + 2 * N] if A[i + 2 * N] else 0) - (H[i - 2 * N] if A[i - 2 * N] else 0)
            nx, ny = -gx * amp / 4, -gy * amp / 4
            lam = max(0.0, (nx * lx + ny * ly + lz) / math.sqrt(nx * nx + ny * ny + 1))
            m = (patch[i] - 128) / 300
            v = 0.40 + 0.86 * lam + 0.30 * m + (rnd.random() - 0.5) * 0.16 * rough
            j = i * 4
            for t in range(3):
                data[j + t] = int(max(0, min(255, colour[t] * v + 10 * max(0.0, lam - 0.6))))
            data[j + 3] = 255
    im = Image.frombytes("RGBA", (N, N), bytes(data))
    return im.convert("RGBa").resize((round(N / k),) * 2, Image.LANCZOS).convert("RGBA")


def moss(r, seed, u):
    """A cushion of moss: hundreds of tiny tufts, lighter on the upper-left shoulder."""
    k = 4
    R = r * u * k
    N = int(R * 2.8)
    c = N / 2
    rnd = random.Random(seed)
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lobes = [(0, 0, 1.0)] + [(rnd.uniform(-0.7, 0.7), rnd.uniform(-0.6, 0.6), rnd.uniform(0.35, 0.65)) for _ in range(4)]
    for lx, ly, lr in lobes:
        d.ellipse([c + (lx - lr * 0.9) * R, c + (ly - lr * 0.8) * R, c + (lx + lr * 0.9) * R, c + (ly + lr * 0.8) * R], fill=(72, 88, 48, 235))
    for _ in range(int(r * r * 5.5)):
        lx, ly, lr = rnd.choice(lobes)
        a, q = rnd.uniform(0, 2 * math.pi), rnd.random() ** 0.5 * rnd.choice((1.0, 1.0, 1.0, 1.18))
        x, y = lx + math.cos(a) * q * lr, ly + math.sin(a) * q * lr * 0.9
        light = max(0.0, min(1.0, 0.5 - (x - lx + y - ly) / (lr * 2.2) + rnd.uniform(-0.25, 0.25)))
        col = tuple(int(lerp(p, q_, light)) for p, q_ in zip((60, 76, 40), (146, 156, 88)))
        s = rnd.uniform(0.45, 0.95) * u * k
        X, Y = c + x * R, c + y * R
        d.ellipse([X - s + k, Y - s + k, X + s + k, Y + s + k], fill=(52, 66, 36, 170))
        d.ellipse([X - s, Y - s, X + s, Y + s], fill=col + (255,))
    return im.resize((round(N / k),) * 2, Image.LANCZOS)


def _cast(lay, u, dist, blur, alpha):
    """Warm cast shadow of a layer, thrown to the lower right."""
    a = Image.new("L", lay.size, 0)
    a.paste(lay.getchannel("A"), (round(dist * u * 0.66), round(dist * u * 0.76)))
    sh = Image.new("RGBA", lay.size, (48, 30, 18, 0))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(blur * u)).point(lambda v: v * alpha // 255))
    return sh


def stones(S):
    """Stones, moss and hour pebbles with their shadows on one layer."""
    u = S / 438
    c = S / 2
    big = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    for g in GROUPS:
        for x, y, rx, ry, seed in g["stones"]:
            place(S, rock(rx * 1.02, ry * 1.02, seed, u, (122, 120, 112), turn=-0.25), x * u, y * u, base=big)
    green = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    for x, y, r, seed in MOSS:
        place(S, moss(r, seed, u), x * u, y * u, base=green)
    peb = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    rnd = random.Random(31)

    def pebble(x, y, r, seed):
        place(S, rock(r * 1.08, r * 0.92, seed, u, (104, 98, 92), facets=5, rough=0.35, turn=rnd.uniform(0, 3.1)), x, y, base=peb)
    for h in range(12):
        x, y = polar(c, c, S * 0.397, h * 30)
        if h == 0:
            pebble(x - 8.6 * u, y, 7.6, 41)
            pebble(x + 8.6 * u, y, 7.6, 57)
        else:
            pebble(x, y, 8.2 if h % 3 == 0 else 5.2, 60 + h)
    out = _cast(big, u, 15, 5, 150)
    out.alpha_composite(_cast(big, u, 3, 2, 120))
    out.alpha_composite(big)
    out.alpha_composite(_cast(green, u, 4, 2.2, 110))
    out.alpha_composite(green)
    out.alpha_composite(_cast(peb, u, 5, 2, 140))
    out.alpha_composite(peb)
    return out, big


def tray(S):
    """The round wooden frame of the tray and the shade its lip throws on the sand."""
    u = S / 438
    c = S / 2
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    px = out.load()
    rnd = random.Random(8)
    r_in = 209 * u
    lx, ly = -0.66, -0.75
    for y in range(S):
        for x in range(S):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            r = math.hypot(dx, dy)
            if r < r_in - 16 * u:
                continue
            a = math.atan2(dy, dx)
            face = (dx * lx + dy * ly) / (r or 1)
            if r >= r_in:
                t = (r - r_in) / (c - r_in)
                grain = vnoise3(r / (1.7 * u), a * 5, 0.2, 3) - 0.5 + 0.5 * (vnoise3(r / (5 * u), a * 9, 1.0, 4) - 0.5)
                tilt = math.cos(math.pi * t)  # rounded lip: inner flank faces the centre, outer faces out
                v = 0.82 - 0.50 * tilt * face + 0.20 * math.sin(math.pi * t) + 0.46 * grain + (rnd.random() - 0.5) * 0.05
                col = tuple(int(max(0, min(255, k * v))) for k in (132, 86, 50))
                cover = max(0.0, min(1.0, r - r_in + 0.5))
                px[x, y] = col + (int(255 * cover),)
                if cover < 1:
                    px[x, y] = col + (int(255 * max(cover, 0.6)),)
            else:
                depth = (r_in - r) / u
                k = max(0.0, face)  # the upper-left wall shades the sand below it
                al = (40 + 120 * k) * math.exp(-depth / (2.2 + 5 * k))
                if al >= 1:
                    px[x, y] = (46, 28, 14, int(al))
    return out


def light(S):
    """Soft light across the garden from the upper left (tinted by the colourway)."""
    n = 110
    m = Image.new("L", (n, n))
    m.putdata([int(92 * max(0.0, 1 - math.hypot(x / n - 0.14, y / n - 0.10) / 0.92) ** 1.5) for y in range(n) for x in range(n)])
    out = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    noise = Image.frombytes("L", (S, S), random.Random(2).randbytes(S * S)).point(lambda v: 127 + v // 128)
    out.putalpha(ImageChops.add(m.resize((S, S), Image.BICUBIC), noise, 1, -128))
    return out


def _window(S):
    u = S / 438
    w, h = round(36 * u), round(30 * u)
    return round(S / 2 + 135 * u - w / 2), round(S / 2 - h / 2), w, h


def date_tile(S):
    """A small wooden tile let into the sand: bevelled frame, recessed face."""
    k = 4
    u = S / 438 * k
    x, y, w, h = (v * k for v in _window(S))
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def rr(grow, fill, dx=0.0, dy=0.0):
        g = grow * u
        d.rounded_rectangle([x - g + dx * u, y - g + dy * u, x + w + g + dx * u, y + h + g + dy * u], radius=max(2, (5 + grow) * u), fill=fill)
    rr(4, (206, 152, 100, 255))
    rr(3.2, (98, 60, 34, 255), 0.8, 0.8)
    rr(3.0, (146, 98, 60, 255))
    rr(0.8, (50, 28, 14, 255), -0.6, -0.6)
    rr(0.4, (196, 144, 96, 255), 0.6, 0.6)
    rr(0, (72, 44, 26, 255))
    face = im.resize((S, S), Image.LANCZOS)
    x, y, w, h = _window(S)
    lip = Image.new("L", (S, S), 0)
    ImageDraw.Draw(lip).rounded_rectangle([x, y, x + w - 1, y + h - 1], radius=5 * S / 438, fill=255)
    moved = Image.new("L", (S, S), 0)
    moved.paste(lip, (2, 3))
    inner = ImageChops.subtract(lip, moved.filter(ImageFilter.GaussianBlur(1.6))).point(lambda v: v * 190 // 255)
    sh = Image.new("RGBA", (S, S), (10, 4, 0, 0))
    sh.putalpha(inner)
    face.alpha_composite(sh)
    out = _cast(face, S / 438, 4, 2, 130)
    out.alpha_composite(face)
    return out


def hand(S, length, w, tail):
    """Tapered hand in dark lacquered wood: a warm lit flank, a near-black one and a fine highlight."""
    seg = [(length, 0.8), (length - S * 0.022, w * 0.20), (S * 0.05, w / 2), (0, w * 0.47), (-tail * 0.55, w * 0.36),
           (-tail * 0.8, w * 0.48), (-tail, w * 0.34)]
    img = facet_hand(S, [seg], [(0, "#7a3c28"), (0.5, "#572a1c"), (1, "#4a2418")], [(0, "#2e140e"), (0.5, "#1c0c09"), (1, "#160907")],
                     edge_lit="#d59a78", edge_dark="#0d0403", ridge="#8c4e36")
    return down(img, S), [seg]


def leaf(S):
    """A maple leaf lying at twelve o'clock on the rim, stem trailing behind it."""
    k = 6
    u = S / 438
    cx, cy = S / 2, S / 2 - 190 * u
    R = 15.5 * u
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def P(ang, r):
        x, y = polar(cx, cy, r * R, ang + 90)  # the middle lobe points the way it travels (clockwise)
        return (x * k, y * k)
    outline = [(180, 0.14), (-148, 0.50), (-122, 0.44), (-126, 0.80), (-102, 0.62), (-82, 0.96), (-68, 0.70), (-50, 0.66),
               (-44, 0.34), (-32, 0.90), (-18, 0.72), (-12, 0.94), (0, 1.22), (12, 0.94), (18, 0.72), (32, 0.90), (44, 0.34),
               (50, 0.66), (68, 0.70), (82, 0.96), (102, 0.62), (126, 0.80), (122, 0.44), (148, 0.50)]
    d.line([P(180, 0.05), P(174, 0.62), P(166, 1.08)], fill=(118, 52, 24, 255), width=round(1.7 * u * k), joint="curve")
    d.polygon([P(a, r) for a, r in outline], fill=(196, 58, 30, 255))
    d.polygon([P(a, r) for a, r in outline if a <= 0 and a > -150] + [P(0, 0.0)], fill=(222, 84, 34, 255))
    for a, r in ((0, 1.02), (-82, 0.74), (82, 0.74), (-32, 0.68), (32, 0.68), (-126, 0.55), (126, 0.55)):
        d.line([P(0, 0.02), P(a, r)], fill=(246, 164, 86, 230), width=max(1, round(0.75 * u * k)))
    return im.resize((S, S), Image.LANCZOS)


def soft_floor(img, floor=6, seed=12):
    """Bring a dim layer down to true black continuously: subtract a small floor and dither, never a cut."""
    rgb = img.convert("RGB").point(lambda v: max(0, round((v - floor) * 255 / (255 - floor))))
    lit = rgb.convert("L").point(lambda v: 255 if v else 0)
    noise = Image.frombytes("L", img.size, random.Random(seed).randbytes(img.width * img.height)).point(lambda v: 127 + v % 3)
    grain = ImageChops.add(rgb, Image.merge("RGB", [noise] * 3), 1, -128)
    out = Image.new("RGBA", img.size, (0, 0, 0, 255))
    out.paste(grain, (0, 0), lit)
    return out


def night_sand(S, sand_img):
    """Always-on: dark sand where only the raked ripples near the stones catch the light (tinted live)."""
    u = S / 438
    ridges = sand_img.convert("L").filter(ImageFilter.GaussianBlur(0.7 * u)).point(lambda v: max(0, min(255, (v - 228) * 7)))
    n = 110
    m = Image.new("L", (n, n))
    px = m.load()
    for y in range(n):
        for x in range(n):
            X, Y = (x + 0.5) * 438 / n, (y + 0.5) * 438 / n
            best = 0.0
            for g in GROUPS:
                for sx, sy, rx, ry, _ in g["stones"]:
                    d = (math.hypot((X - sx) / rx, (Y - sy) / ry) - 1) * (rx + ry) / 2
                    t = max(0.0, min(1.0, (d - 6) / (g["reach"] + 22)))
                    face = 0.74 - 0.26 * ((X - sx) + (Y - sy)) / (math.hypot(X - sx, Y - sy) * 1.414 + 1)
                    best = max(best, (1 - t * t * (3 - 2 * t)) * face)
            px[x, y] = int(255 * min(1.0, best))
    glow_ = ImageChops.multiply(ridges, m.resize((S, S), Image.BICUBIC)).point(lambda v: round(v * 0.55))
    return soft_floor(Image.merge("RGB", [glow_] * 3))


def night_garden(S, garden):
    """Always-on: the same shaded stones, moss and hour pebbles, dimmed, on a clear layer (tinted live)."""
    base = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    base.alpha_composite(garden)
    out = lights_down(base, level=0.70, black=0.0, sat=0.85)
    # the hour pebbles are the markers: dim each one as a whole, a little lighter than the stones
    c, u = S / 2, S / 438
    ring = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(ring)
    for h in range(12):
        x, y = polar(c, c, S * 0.397, h * 30)
        r = (18 if h == 0 else 11) * u
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    out.paste(base.convert("RGB").point(lambda v: round(v * 0.62)).convert("RGBA"), (0, 0), ring)
    out.putalpha(garden.getchannel("A"))  # stones stay solid; their cast shadows darken the ripples
    return out


def night_tray(S, tray_img):
    """Always-on: only the upper-left shoulder of the wooden tray still catches the light (tinted live)."""
    base = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    base.alpha_composite(tray_img)
    n = 110
    m = Image.new("L", (n, n))
    m.putdata([int(255 * max(0.0, -((x + 0.5) * 0.66 + (y + 0.5) * 0.75 - 0.705 * n) / math.hypot(x + 0.5 - n / 2, y + 0.5 - n / 2) - 0.5) / 0.5)
               if math.hypot(x + 0.5 - n / 2, y + 0.5 - n / 2) > n * 0.4 else 0 for y in range(n) for x in range(n)])
    out = ImageChops.multiply(base.convert("RGB"), Image.merge("RGB", [m.resize((S, S), Image.BICUBIC)] * 3))
    out = soft_floor(out.point(lambda v: round(v * 0.6)), 8)
    out.putalpha(out.convert("L").point(lambda v: min(255, v * 24)))
    return out


def night_wood(S, hand_img, lo, hi):
    """Always-on hand: the same solid wood, lifted, with a warm light along its left edge."""
    out = night_hand(hand_img, lo=lo, hi=hi, halo=0)
    out = ImageEnhance.Color(out).enhance(0.62)
    a = hand_img.getchannel("A")
    moved = Image.new("L", a.size, 0)
    moved.paste(a, (max(3, round(S / 146)), 0))
    edge = ImageChops.subtract(a, moved)
    warm = Image.new("RGBA", a.size, (232, 198, 154, 255))
    out.paste(warm, (0, 0), edge.point(lambda v: v * 9 // 10))
    out.putalpha(a)
    under = silhouette_shadow(hand_img.filter(ImageFilter.MaxFilter(5)), 1.6, 215)
    under.alpha_composite(out)
    return under


def build(S):
    u = S / 438
    garden, big = stones(S)
    imgs = {"sand": sand(S), "stones": garden, "tray": tray(S), "light": light(S), "tile": date_tile(S), "leaf": leaf(S)}
    lay = _cast(imgs["leaf"], 1, 0, 1.6 * u, 120)
    imgs["leaf_sh"] = lay
    imgs["hour"], _ = hand(S, S * 0.255, S * 0.046, S * 0.062)
    imgs["minute"], _ = hand(S, S * 0.385, S * 0.033, S * 0.076)
    imgs["hour_sh"] = silhouette_shadow(imgs["hour"], 2.6 * u, 120)
    imgs["minute_sh"] = silhouette_shadow(imgs["minute"], 3.4 * u, 105)
    # always-on: dark sand, the same stones, and the same wooden hands lifted out of the dark
    imgs["hour_aod"] = night_wood(S, imgs["hour"], 60, 112)
    imgs["minute_aod"] = night_wood(S, imgs["minute"], 66, 120)
    imgs["cap"] = metal_cap(S, S * 0.025, [(0, "#1c0c08"), (0.6, "#54291b"), (1, "#c98e6c")], rim="#0d0403")
    imgs["cap_aod"] = ImageEnhance.Color(night_hand(imgs["cap"], lo=44, hi=178, halo=0)).enhance(0.62)
    imgs["sand_aod"] = night_sand(S, imgs["sand"])
    imgs["stones_aod"] = night_garden(S, garden)
    imgs["tray_aod"] = night_tray(S, imgs["tray"])
    imgs["tile_aod"] = lights_down(imgs["tile"], level=0.55, black=0.04)

    wx, wy, ww, wh = _window(S)
    date = text(wx, wy, ww, wh, "%s", ["[DAY]"], size=round(20 * u), color="#fbe9c8", weight="MEDIUM")
    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    night_date = date.replace('alpha="255"', 'alpha="180"', 1)
    configs, strings = theme_config(THEMES, label="Light")

    def glide(res, dx=0, dy=0):
        return part_image(res, dx, dy, S, S, inner=SECOND_GLIDE)
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("sand", S), 0),
            tinted(full_image("stones", S), 1),
            tinted(full_image("light", S), 2),
            tinted(full_image("tray", S), 1),
            tinted(full_image("tile", S), 1),
            date,
            glide("leaf_sh", round(4 * u), round(6 * u)),
            tinted(glide("leaf"), 1),
            shadow_part("hour_sh", S, hour_expr, round(5 * u), round(7 * u)),
            rotating("hour", S, hour_expr),
            shadow_part("minute_sh", S, min_expr, round(7 * u), round(10 * u)),
            rotating("minute", S, min_expr),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("sand_aod", S), 0),
            tinted(full_image("tray_aod", S), 1),
            tinted(full_image("stones_aod", S), 1),
            tinted(full_image("tile_aod", S), 1),
            night_date,
            rotating("hour_aod", S, hour_expr),
            rotating("minute_aod", S, min_expr),
            full_image("cap_aod", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    from mock_face import render
    spec["preview"] = render("zen", S, "10:08:32", spec=spec).convert("RGB")
    return spec
