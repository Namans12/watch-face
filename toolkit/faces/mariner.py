"""Mariner: an antique ship's compass seen from above. A brass gimbal bowl on two pivot pins, a fixed
brass chapter ring with engraved Roman hours, and inside it an aged paper card printed with a
32-point rose, a degree ring and a fleur-de-lis, under a slightly domed glass. The card only sways,
like a real one settling (wrist tilt plus a slow swing); it is ornament and reads no heading.
Parchment, Night or Sea green."""
from faces.lib import *
from faces.guilloche import smooth, shadow, silhouette_shadow, facet_hand, metal_cap, tinted, shadow_part, shadow_second, second_hand, night_hand

NAME = "Mariner"
CLOCK = "ANALOG"

# card paper, main ink, second ink, line ink, hand body, hand edge, seconds, night hand body, night hand edge
THEMES = [
    ("Parchment", ["#ecd9ac", "#3d6391", "#bd8327", "#4a3420", "#0f1c3d", "#f6ead0", "#9a2f1d", "#6690e8", "#fff0c8"]),
    ("Night", ["#1c2738", "#6488bd", "#c9973f", "#cdbd96", "#f6dc9a", "#1a120a", "#e0603a", "#e8c97e", "#fff4d0"]),
    ("Sea green", ["#bfd6c4", "#1f6468", "#b98a35", "#243d36", "#0c2b33", "#eef4e2", "#a5391f", "#2f8ea4", "#eef8e8"]),
]

K = 4
CARD = 0.388  # card radius / S
RING = 0.455  # outer edge of the fixed chapter ring / S
DATE_Y = 0.700


def E(cx, cy, r, k=K):
    return [(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k]


def noise(N, cell, seed):
    n = max(2, int(N / cell) + 3)
    small = Image.frombytes("L", (n, n), random.Random(seed).randbytes(n * n))
    return small.resize((round(n * cell), round(n * cell)), Image.BICUBIC).crop((0, 0, N, N))


def mix(base, layers):
    """base grey level plus weighted zero-mean noise layers."""
    out = Image.new("L", layers[0][0].size, base)
    for im, w in layers:
        out = ImageChops.add(out, im.point(lambda v, w=w: int(128 + (v - 128) * w)), 1, -128)
    return out


def disc_mask(S, r, k=K):
    m = Image.new("L", (S * k, S * k), 0)
    ImageDraw.Draw(m).ellipse(E(S / 2, S / 2, r, k), fill=255)
    return down(m, S)


def white(mask):
    im = Image.new("RGBA", mask.size, (255, 255, 255, 0))
    im.putalpha(mask)
    return im


# ------------------------------------------------------------------------------------- card

def paper(S):
    """Greyscale aged paper: mottling, foxing and fibre, darker towards the edge."""
    c = S / 2
    R = S * CARD
    g = mix(236, [(noise(S, S * 0.16, 3), 0.17), (noise(S, S * 0.045, 4), 0.10), (noise(S, 2.0, 5), 0.07)])
    d = ImageDraw.Draw(g)
    rnd = random.Random(17)
    px = g.load()
    for _ in range(150):  # foxing
        x, y = polar(c, c, R * rnd.random() ** 0.5, rnd.uniform(0, 360))
        r = rnd.choice((0.5, 0.6, 0.8, 1.1))
        d.ellipse([x - r, y - r, x + r, y + r], fill=max(0, px[int(x), int(y)] - rnd.randint(18, 46)))
    edge = Image.new("L", (S, S), 255)
    e = ImageDraw.Draw(edge)
    for i in range(40):
        t = i / 39
        e.ellipse(E(c, c, R * (1 - 0.30 * t), 1), fill=int(255 * (0.78 + 0.22 * smooth(0, 1, t) ** 0.7)))
    g = ImageChops.multiply(g, edge.filter(ImageFilter.GaussianBlur(3)))
    out = g.convert("RGBA")
    out.putalpha(disc_mask(S, R))
    return out


def fleur(d, cx, cy, h, k, fill):
    """Fleur-de-lis standing upright, h tall, centred on (cx, cy)."""
    u = h / 20

    def bez(p0, p1, p2, p3, n=24):
        return [tuple((1 - t) ** 3 * p0[i] + 3 * (1 - t) ** 2 * t * p1[i] + 3 * (1 - t) * t * t * p2[i] + t ** 3 * p3[i] for i in range(2))
                for t in (j / n for j in range(n + 1))]

    def P(pts, m=1):
        return [((cx + m * x * u) * k, (cy + y * u) * k) for x, y in pts]
    mid = bez((0, -11), (2, -8), (4.6, -5), (3.6, -1)) + bez((3.6, -1), (3, 1.5), (1.6, 2.5), (1.4, 4))
    d.polygon(P(mid) + P(mid, -1)[::-1], fill=fill)
    side = (bez((1.4, 4), (2.5, -2), (6, -6), (8.8, -3.6)) + bez((8.8, -3.6), (11, -1.4), (9.2, 2.4), (6.8, 1.6))
            + bez((6.8, 1.6), (8.4, 0.6), (7.6, -2), (5.6, -1.2)) + bez((5.6, -1.2), (3.8, -0.4), (3.2, 2.2), (2.8, 4)))
    for m in (1, -1):
        d.polygon(P(side, m), fill=fill)
    d.rounded_rectangle([(cx - 4.6 * u) * k, (cy + 3.6 * u) * k, (cx + 4.6 * u) * k, (cy + 6 * u) * k], radius=u * k, fill=fill)
    foot = bez((2.6, 5.5), (3, 8), (4.6, 9), (5.4, 8)) + bez((5.4, 8), (4, 11), (1.2, 10), (0, 7.5))
    d.polygon(P(foot) + P(foot, -1)[::-1], fill=fill)
    d.polygon(P([(1.3, 6), (0, 11), (-1.3, 6)]), fill=fill)


def rose(S, night=False):
    """The printed card as three white-alpha masks: main ink, second ink and line ink.
    night: only the points and the fleur-de-lis (no rings, scales, rules or lettering)."""
    c = S / 2
    R = S * CARD
    masks = [Image.new("L", (S * K, S * K), 0) for _ in range(3)]
    A, B, C = (ImageDraw.Draw(m) for m in masks)

    def P(r, a):
        x, y = polar(c, c, r, a)
        return (x * K, y * K)

    def circle(d, r, w, al=255):
        if not night:
            d.ellipse(E(c, c, r), outline=al, width=max(1, round(w * K)))

    def line(d, a, r0, r1, w, al=255):
        if not night:
            d.line([P(r0, a), P(r1, a)], fill=al, width=max(1, round(w * K)))

    def point(a, tip, half, d_dark, dark, light):
        """One rose point: split down the middle, one flank inked, the other pale."""
        base_r = R * 0.135
        for side, al in ((-1, dark), (1, light)):
            pts = [P(0, 0), P(base_r, a + side * half), P(tip, a)]
            for dd in (A, B, C):  # the point covers whatever was printed under it
                dd.polygon(pts, fill=0)
            d_dark.polygon(pts, fill=al)
        if not night:
            C.line([P(base_r, a - half), P(tip, a), P(base_r, a + half)], fill=235, width=round(0.7 * K), joint="curve")
            C.line([P(0, 0), P(tip, a)], fill=200, width=round(0.5 * K))

    # degree ring
    circle(C, R * 0.975, 1.1)
    circle(C, R * 0.925, 0.6)
    circle(C, R * 0.835, 0.6)
    circle(C, R * 0.815, 1.0)
    for i in range(180):
        line(C, i * 2, R * 0.925, R * (0.975 if i % 5 == 0 else 0.955), 0.9 if i % 5 == 0 else 0.55)
    for i in range(36):  # chequered ten-degree scale
        if i % 2 == 0 and not night:
            A.arc(E(c, c, R * 0.975), i * 10 - 90, i * 10 - 80, fill=215, width=round(R * 0.05 * K))
    f = font("Fraunces", S * 0.0235 * K, wght=560, opsz=14)
    for deg in () if night else range(30, 360, 30):
        if deg % 90 == 0:
            continue
        s = str(deg)
        l, t, r, b = f.getbbox(s)
        tile = Image.new("L", (r - l + 8, b - t + 8), 0)
        ImageDraw.Draw(tile).text((4 - l, 4 - t), s, font=f, fill=255)
        tile = tile.rotate(-deg, resample=Image.BICUBIC, expand=True)
        x, y = P(R * 0.880, deg)
        masks[2].paste(255, (round(x - tile.width / 2), round(y - tile.height / 2)), tile)
    for i in range(72):
        if (i * 5) % 30 not in (0,):
            line(C, i * 5, R * 0.835, R * 0.858, 0.55, 190)

    # fine rhumb lines and rings under the rose
    for i in range(32):
        line(C, i * 11.25, R * 0.14, R * 0.815, 0.4, 85)
    circle(C, R * 0.56, 0.6, 170)
    circle(B, R * 0.535, 1.6, 235)
    circle(C, R * 0.51, 0.6, 170)
    # 32 points, shortest first
    for i in () if night else range(1, 32, 2):
        point(i * 11.25, R * 0.50, 7.5, B, 255, 60)
    for i in range(2, 32, 4):
        point(i * 11.25, R * 0.56, 12, C, 225, 40)
    for i in range(4, 32, 8):
        point(i * 11.25, R * 0.66, 17, B, 255, 70)
    for i in range(0, 32, 8):
        point(i * 11.25, R * 0.775 if i else R * 0.70, 21, A, 255, 80)

    # letters
    big = font("Fraunces", S * 0.050 * K, wght=700, opsz=72)
    small = font("Fraunces", S * 0.026 * K, wght=640, opsz=14)
    for a, s, f_, r in ((90, "E", big, 0.0), (180, "S", big, 0.0), (270, "W", big, 0.0),
                        (45, "NE", small, 0.735), (135, "SE", small, 0.735), (225, "SW", small, 0.735), (315, "NW", small, 0.735))[:0 if night else 8]:
        l, t, rr, b = f_.getbbox(s)
        tile = Image.new("L", (rr - l + 8, b - t + 8), 0)
        ImageDraw.Draw(tile).text((4 - l, 4 - t), s, font=f_, fill=255)
        tile = tile.rotate(-a, resample=Image.BICUBIC, expand=True)
        if r == 0.0:
            # the cardinal letters stand beyond their points, on a clear patch
            x, y = P(R * 0.735, a)
            x, y = P(R * 0.745, a)
            for dd in (A, B, C):
                dd.ellipse([x - S * 0.031 * K, y - S * 0.031 * K, x + S * 0.031 * K, y + S * 0.031 * K], fill=0)
        else:
            x, y = P(R * r, a)
        masks[2].paste(255, (round(x - tile.width / 2), round(y - tile.height / 2)), tile)
    fx, fy = c, c - R * 0.745
    for dd in (A, B, C):
        dd.ellipse([(fx - 11) * K, (fy - 14) * K, (fx + 11) * K, (fy + 14) * K], fill=0)
    fleur(A, fx, fy, S * 0.066, K, 255)
    A.rectangle([(fx - S * 0.0145) * K, (fy + S * 0.0125) * K, (fx + S * 0.0145) * K, (fy + S * 0.0145) * K], fill=255)

    # calm hub
    for dd in (A, B, C):
        dd.ellipse(E(c, c, R * 0.150), fill=0)
    circle(C, R * 0.150, 1.0)
    circle(B, R * 0.118, 2.2)
    circle(C, R * 0.085, 0.6)
    return [white(down(m, S)) for m in masks]


# ------------------------------------------------------------------------------------- bowl and ring

def conic_metal(S, r0, r1, stops, phase=-45, bevel=0.0, k=3):
    """A turned-brass annulus: reflections run round it (two hot lobes), with rounded cross-section."""
    N = S * k
    out = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    c = S / 2
    steps = 5
    for q in range(steps):
        ro = r1 - (r1 - r0) * q / steps
        t = (q + 0.5) / steps  # 0 outer .. 1 inner
        roll = math.cos(math.pi * t)  # +1 outer flank, -1 inner flank
        for i in range(180):
            a = i * 2
            lam = math.cos(math.radians(a + 1 - (phase + 0)))
            lam = math.cos(math.radians(a + 1 + 45))
            v = 0.52 + 0.20 * math.cos(math.radians(2 * (a + 45))) + bevel * roll * lam + 0.18 * math.sin(math.pi * t)
            col = tuple(int(x) for x in ramp(stops, v))
            d.pieslice(E(c, c, ro, k), a - 90, a - 87.6, fill=col + (255,))
    d.ellipse(E(c, c, r0, k), fill=(0, 0, 0, 0))
    return down(out, S)


BRASS = [(0, "#2a1c08"), (0.3, "#6d4e1c"), (0.55, "#ab8338"), (0.8, "#e3c374"), (1, "#fff2c4")]


def brushed(im, seed, w=0.075):
    S = im.width
    g = mix(128, [(noise(S, 1.6, seed), 0.6), (noise(S, 7, seed + 1), 0.4)])
    rgb = im.convert("RGB")
    lay = Image.merge("RGB", [g] * 3)
    rgb = ImageChops.add(rgb, lay.point(lambda v: int(128 + (v - 128) * w * 2)), 1, -128)
    rgb.putalpha(im.getchannel("A"))
    return rgb


def screw(img, S, x, y, r, slot):
    k = 6
    n = int(r * 2 + 6) * k
    t = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    m = n / 2
    R = r * k
    d.ellipse([m - R - k, m - R - k, m + R + k, m + R + k], fill=(36, 24, 8, 235))
    for i in range(12):
        u = i / 11
        rr = R * (1 - 0.8 * u)
        o = -0.24 * R * u
        col = tuple(int(v) for v in ramp(BRASS, 0.3 + 0.65 * u))
        d.ellipse([m + o - rr, m + o - rr, m + o + rr, m + o + rr], fill=col + (255,))
    a = math.radians(slot)
    d.line([m - math.cos(a) * R * 0.75, m - math.sin(a) * R * 0.75, m + math.cos(a) * R * 0.75, m + math.sin(a) * R * 0.75],
           fill=(50, 32, 10, 255), width=round(1.3 * k))
    t = t.resize((n // k, n // k), Image.LANCZOS)
    img.alpha_composite(t, (round(x - t.width / 2), round(y - t.height / 2)))


def bowl(S):
    """Everything fixed round the card: gimbal ring and bowl lip, engraved chapter ring, well shadow."""
    c = S / 2
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    d.ellipse(E(c, c, S * 0.5, 1), fill=(22, 14, 6, 255))  # groove between gimbal ring and bowl
    hole = Image.new("L", (S, S), 255)
    ImageDraw.Draw(hole).ellipse(E(c, c, S * RING, 1), fill=0)
    out.putalpha(ImageChops.multiply(out.getchannel("A"), hole))
    out.alpha_composite(brushed(conic_metal(S, S * 0.480, S * 0.5, BRASS, bevel=0.30), 21))
    out.alpha_composite(brushed(conic_metal(S, S * RING, S * 0.470, BRASS, bevel=-0.26), 22))

    # chapter ring: satin brass, hours cut into it and filled black
    ring = brushed(conic_metal(S, S * (CARD + 0.008), S * RING, [(0, "#60481c"), (0.5, "#bd9a54"), (1, "#e9d18f")], bevel=0.05), 23, 0.05)
    cut, cd = canvas(S, K)
    for r, w in ((RING - 0.004, 0.8), (CARD + 0.0125, 0.8)):
        cd.ellipse(E(c, c, S * r), outline=(46, 28, 8, 210), width=round(w * K))
    labels = ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    f = font("Fraunces", S * 0.0495 * K, wght=700, opsz=72)
    rm = S * (RING + CARD + 0.008) / 2
    for h, s in enumerate(labels):
        l, t, r, b = f.getbbox(s)
        tile = Image.new("RGBA", (r - l + 12, b - t + 12), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.text((6 - l + K, 6 - t + K), s, font=f, fill=(255, 240, 196, 210))  # lit far wall of the cut
        td.text((6 - l, 6 - t), s, font=f, fill=(26, 16, 6, 255))
        ang = h * 30
        turn = ang if not 95 < ang < 265 else ang - 180
        tile = tile.rotate(-turn, resample=Image.BICUBIC, expand=True)
        x, y = polar(c, c, rm, ang)
        cut.alpha_composite(tile, (round(x * K - tile.width / 2), round(y * K - tile.height / 2)))
    for m in range(60):
        if m % 5:
            x, y = polar(c, c, rm, m * 6)
            cd.ellipse(E(x, y, 1.0), fill=(52, 32, 10, 230))
    ring.alpha_composite(down(cut, S))
    out.alpha_composite(ring)

    # gimbal pins at three and nine: short studs bridging the groove, clear of the numerals
    for sx in (-1, 1):
        x = c + sx * S * 0.483
        k = 6
        w, h = 16, 20
        t = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
        td = ImageDraw.Draw(t)
        for i in range(12 * k):
            v = i / (12 * k)
            col = tuple(int(q) for q in ramp([(0, "#7a5a22"), (0.3, "#fbe6a8"), (0.62, "#b08a3e"), (1, "#3c2a0c")], v))
            td.line([2 * k, 4 * k + i, 14 * k, 4 * k + i], fill=col + (255,))
        m = Image.new("L", t.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([2 * k, 4 * k, 14 * k, 16 * k], radius=3 * k, fill=255)
        t.putalpha(ImageChops.multiply(t.getchannel("A"), m))
        ImageDraw.Draw(t).rounded_rectangle([2 * k, 4 * k, 14 * k, 16 * k], radius=3 * k, outline=(40, 26, 8, 255), width=k)
        t = shadow(t.resize((w, h), Image.LANCZOS), 1, 2, 1.2, 130)
        out.alpha_composite(t, (round(x - w / 2), round(c - h / 2)))
        screw(out, S, x, c, 3.2, 40 if sx < 0 else 112)
    for a in (45, 135, 225, 315):
        x, y = polar(c, c, S * 0.490, a)
        screw(out, S, x, y, 3.4, a * 1.7)

    # the card floats in a dark well: shadow of the ring falling on it from the upper left
    N = S * 2
    M = Image.new("L", (N, N), 0)
    ImageDraw.Draw(M).ellipse(E(c, c, S * (CARD + 0.009), 2), fill=255)
    M2 = Image.new("L", (N, N), 0)
    ImageDraw.Draw(M2).ellipse(E(c + 5, c + 7, S * (CARD + 0.009), 2), fill=255)
    sh = ImageChops.multiply(ImageChops.subtract(M, M2).filter(ImageFilter.GaussianBlur(7)), M)
    well = Image.new("RGBA", (N, N), (8, 4, 0, 0))
    ImageDraw.Draw(well).ellipse(E(c, c, S * (CARD + 0.009), 2), outline=(10, 6, 2, 235), width=8)
    base = Image.new("RGBA", (N, N), (8, 4, 0, 0))
    base.putalpha(sh.point(lambda v: min(255, int(v * 1.5)) * 190 // 255))
    base.alpha_composite(well)
    out.alpha_composite(down(base, S))
    return out


def glass(S):
    """A slightly domed glass: a soft crescent of sky at the upper left, a faint bounce opposite."""
    c = S / 2
    k = 2
    N = S * k

    def crescent(r, off, blur, alpha):
        a = Image.new("L", (N, N), 0)
        ImageDraw.Draw(a).ellipse(E(c, c, r, k), fill=255)
        b = Image.new("L", (N, N), 0)
        ImageDraw.Draw(b).ellipse(E(c + off[0], c + off[1], r, k), fill=255)
        return ImageChops.subtract(a, b).filter(ImageFilter.GaussianBlur(blur * k)).point(lambda v: v * alpha // 255)
    m = ImageChops.add(crescent(S * 0.428, (S * 0.045, S * 0.064), 5, 84), crescent(S * 0.428, (-S * 0.022, -S * 0.030), 4, 40))
    spot = Image.new("L", (N, N), 0)
    ImageDraw.Draw(spot).ellipse(E(c - S * 0.215, c - S * 0.245, S * 0.030, k), fill=70)
    m = ImageChops.add(m, spot.filter(ImageFilter.GaussianBlur(9 * k)))
    return white(down(m, S))


# ------------------------------------------------------------------------------------- date

def date_window(S):
    """A small brass window pinned to the glass: bevelled frame, recessed cream drum."""
    c = S / 2
    y = round(S * DATE_Y)
    w, h = 46, 30
    im, d = canvas(S, K)

    def rr(gw, gh, rad, fill, dx=0.0, dy=0.0):
        d.rounded_rectangle([(c - gw / 2 + dx) * K, (y - gh / 2 + dy) * K, (c + gw / 2 + dx) * K, (y + gh / 2 + dy) * K], radius=rad * K, fill=fill)
    rr(w + 12, h + 12, 9, (58, 38, 12, 255))
    rr(w + 10, h + 10, 8, (255, 232, 160, 255), -0.4, -0.5)
    rr(w + 10, h + 10, 8, (150, 112, 46, 255), 0.5, 0.6)
    rr(w + 8, h + 8, 7, (202, 165, 85, 255))
    rr(w + 2, h + 2, 4, (80, 54, 18, 255), -0.5, -0.6)
    rr(w + 2, h + 2, 4, (250, 228, 160, 255), 0.6, 0.7)
    rr(w, h, 3, (243, 233, 206, 255))
    face = down(im, S)
    lip = Image.new("L", (S, S), 0)
    ImageDraw.Draw(lip).rounded_rectangle([c - w / 2, y - h / 2, c + w / 2 - 1, y + h / 2 - 1], radius=3, fill=255)
    moved = Image.new("L", (S, S), 0)
    moved.paste(lip, (2, 3))
    inner = ImageChops.subtract(lip, moved.filter(ImageFilter.GaussianBlur(1.6))).point(lambda v: v * 170 // 255)
    sh = Image.new("RGBA", (S, S), (30, 16, 0, 0))
    sh.putalpha(inner)
    face.alpha_composite(sh)
    return shadow(face, 3, 4, 2.6, 150)


# ------------------------------------------------------------------------------------- hands

def segs_for(S, L, w, tail, kind):
    if kind == "hour":
        return [(L, 0.4), (L - S * 0.055, w / 2), (L * 0.60, w * 0.22), (S * 0.05, w * 0.34), (-tail * 0.45, w * 0.24),
                (-tail * 0.75, w * 0.42), (-tail, w * 0.20)]
    return [(L, 0.3), (L * 0.60, w * 0.34), (S * 0.05, w / 2), (-tail * 0.45, w * 0.34), (-tail * 0.75, w * 0.50), (-tail, w * 0.24)]


def hand(S, seg):
    """Greyscale faceted body (tinted: blued steel or brass) and its contrasting edge."""
    img = facet_hand(S, [seg], [(0, "#ffffff"), (1, "#ffffff")], [(0, "#b4b4b4"), (1, "#a0a0a0")],
                     edge_lit="#ffffff", edge_dark="#808080")
    body = down(img, S)
    a = img.getchannel("A").filter(ImageFilter.MaxFilter(9))
    edge = white(down(a, S))
    return body, edge


def lamp_ramp(S, hi, lo):
    """A colour field lit from the upper left: hi there, lo at the lower right."""
    g = Image.new("RGB", (64, 64))
    g.putdata([tuple(int(a + (b - a) * smooth(30, 96, x + y)) for a, b in zip(hi, lo)) for y in range(64) for x in range(64)])
    return g.resize((S, S), Image.BICUBIC)


def night_ink(S, mask, hi, lo):
    """A printed part of the card (white-alpha mask), in grey that falls away from the lamp; tinted live."""
    out = lamp_ramp(S, (hi,) * 3, (lo,) * 3).convert("RGBA")
    out.putalpha(mask.getchannel("A"))
    return out


def night_sea(S):
    """A breath of light on the card near the lamp (grey, tinted with the card's main ink)."""
    c = S / 2
    n = 219
    z = S / n
    rnd = random.Random(5)
    v = []
    for y in range(n):
        for x in range(n):
            q = math.hypot((x + 0.5) * z - c + S * 0.07, (y + 0.5) * z - c + S * 0.09) / (S * 0.24)
            v.append(int(max(0.0, 40 * max(0.0, 1 - q * q) ** 1.4 + rnd.random() * 1.6 - 1.2)))
    m = Image.new("L", (n, n))
    m.putdata(v)
    m = m.resize((S, S), Image.BICUBIC)
    return Image.merge("RGB", (m, m, m)).convert("RGBA")


def night_brass(S, bowl_im):
    """The gimbal ring and bowl lip themselves, catching the lamp along the upper left (with a weak
    return at the lower right) and black elsewhere."""
    c = S / 2
    n = 219
    z = S / n
    v = []
    for y in range(n):
        for x in range(n):
            dx, dy = (x + 0.5) * z - c, (y + 0.5) * z - c
            r = math.hypot(dx, dy)
            along = max(-1.0, min(1.0, (-dx - dy) / (max(r, 1) * 1.4142)))
            w = 0.43 * max(0.0, along) ** 7 + 0.12 * max(0.0, -along) ** 6
            v.append(int(255 * w * smooth(S * RING - 3, S * RING + 1, r)))
    m = Image.new("L", (n, n))
    m.putdata(v)
    m = m.resize((S, S), Image.BICUBIC)
    rgb = ImageChops.multiply(bowl_im.convert("RGB"), Image.merge("RGB", (m, m, m)))
    out = rgb.convert("RGBA")
    out.putalpha(bowl_im.getchannel("A"))
    return out


def night_hours(S):
    """The chapter ring's Roman hours, same letters and places, lifted out of the dark in old brass."""
    c = S / 2
    m = Image.new("L", (S * K, S * K), 0)
    f = font("Fraunces", S * 0.0495 * K, wght=700, opsz=72)
    rm = S * (RING + CARD + 0.008) / 2
    for h, s in enumerate(["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]):
        l, t, r, b = f.getbbox(s)
        tile = Image.new("L", (r - l + 12, b - t + 12), 0)
        ImageDraw.Draw(tile).text((6 - l, 6 - t), s, font=f, fill=255)
        ang = h * 30
        tile = tile.rotate(-(ang if not 95 < ang < 265 else ang - 180), resample=Image.BICUBIC, expand=True)
        x, y = polar(c, c, rm, ang)
        m.paste(255, (round(x * K - tile.width / 2), round(y * K - tile.height / 2)), tile)
    out = lamp_ramp(S, (184, 152, 94), (132, 105, 66)).convert("RGBA")
    out.putalpha(down(m, S))
    return out


def dimmed(im, k):
    """A small solid part turned down as a whole, alpha kept."""
    out = im.convert("RGB").point([round(v * k) for v in range(256)] * 3).convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


def build(S):
    c = S / 2
    main, second, lines = rose(S)
    imgs = {"paper": paper(S), "ink_a": main, "ink_b": second, "ink_c": lines, "bowl": bowl(S), "glass": glass(S),
            "window": date_window(S)}
    hs = segs_for(S, S * 0.270, S * 0.052, S * 0.075, "hour")
    ms = segs_for(S, S * 0.418, S * 0.036, S * 0.088, "minute")
    for key, seg in (("hour", hs), ("minute", ms)):
        body, edge = hand(S, seg)
        imgs[key], imgs[f"{key}_edge"] = body, edge
        imgs[f"{key}_sh"] = silhouette_shadow(edge, 3.0, 120)
    imgs["cap"] = metal_cap(S, S * 0.027, BRASS, rim="#241604")

    # always-on: the same compass with the lamp turned down
    n_main, n_second, n_line = rose(S, night=True)
    imgs["aod_sea"] = night_sea(S)
    imgs["aod_ink_a"] = night_ink(S, n_main, 195, 66)
    imgs["aod_ink_b"] = night_ink(S, n_second, 76, 30)
    imgs["aod_ink_c"] = night_ink(S, n_line, 130, 55)
    imgs["aod_brass"] = night_brass(S, imgs["bowl"])
    imgs["aod_hours"] = night_hours(S)
    imgs["aod_window"] = dimmed(imgs["window"], 0.36)
    imgs["cap_aod"] = night_hand(imgs["cap"], halo=0)
    for key in ("hour", "minute"):
        imgs[f"{key}_aod_sh"] = silhouette_shadow(imgs[f"{key}_edge"], 3.0, 215)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    # one slow swing every 12 s (a whole number per minute, so no jump at :00)
    sway = "2.6 * sin([SECOND_MILLISECOND] * 0.5235988) + 1.1 * sin([SECOND_MILLISECOND] * 1.2566371)"
    tilt = "clamp([ACCELEROMETER_ANGLE_X], -40, 40) * 0.16"
    card = (f'<Group name="card" x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">'
            f'<Gyro angle="{xml_escape(tilt)}"/>'
            f'<Group name="swing" x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">'
            f'<Transform target="angle" value="{xml_escape(sway)}"><Animation duration="0.1" interpolation="LINEAR"/></Transform>'
            f'{tinted(full_image("paper", S), 0)}{tinted(full_image("ink_a", S), 1)}'
            f'{tinted(full_image("ink_b", S), 2)}{tinted(full_image("ink_c", S), 3)}'
            f'</Group></Group>')
    date = text(c - 23, round(S * DATE_Y) - 16, 46, 32, "%s", ["[DAY]"], size=21, color="#2a1c0a", weight="BOLD")
    dim_date = date.replace('color="#ff2a1c0a"', 'color="#ff140c02"')
    sec_len, sec_tail = S * 0.425, S * 0.105
    configs, strings = theme_config(THEMES, label="Card")

    def one(key, expr, sx, sy):
        return "".join([shadow_part(f"{key}_sh", S, expr, sx, sy),
                        tinted(rotating(f"{key}_edge", S, expr), 5),
                        tinted(rotating(key, S, expr), 4)])
    def night(key, expr):
        return "".join([rotating(f"{key}_aod_sh", S, expr),
                        tinted(rotating(f"{key}_edge", S, expr), 8),
                        tinted(rotating(key, S, expr), 7)])
    scene = "\n    ".join([
        group("active", S, [
            card,
            full_image("bowl", S),
            full_image("window", S),
            date,
            full_image("glass", S),
            one("hour", hour_expr, 4, 6),
            one("minute", min_expr, 6, 9),
            shadow_second(S, sec_len, sec_tail, width=1.8, a=52, dx=4, dy=6),
            second_hand(S, sec_len, sec_tail, cfg(6), width=1.6, cw=(S * 0.011, S * 0.080)),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("aod_sea", S), 1),
            tinted(full_image("aod_ink_c", S), 2),
            tinted(full_image("aod_ink_b", S), 2),
            tinted(full_image("aod_ink_a", S), 1),
            full_image("aod_brass", S),
            full_image("aod_hours", S),
            full_image("aod_window", S),
            dim_date,
            night("hour", hour_expr),
            night("minute", min_expr),
            full_image("cap_aod", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("mariner", S, "10:08:32", spec=spec).convert("RGB")
    return spec
