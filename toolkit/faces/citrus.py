"""Citrus: a fresh-cut slice filling the dial. Twelve juicy segments are the hour sectors (their pith walls
point exactly at the hours), leaf-green hands, a pip that travels round once a minute as the seconds and a
small date set into the wall at six. Orange, lime, grapefruit or lemon."""
from faces.lib import *
from faces.guilloche import smooth, silhouette_shadow, night_hand, mul, tinted, shadow_part

NAME = "Citrus"
CLOCK = "ANALOG"

# pulp, light glowing through the flesh, peel, pith
THEMES = [
    ("Orange", ["#ff8d05", "#ffd04a", "#f77d00", "#fff0d4"]),
    ("Lime", ["#a9cc2a", "#f0ff9e", "#4f8c14", "#f1f7d6"]),
    ("Grapefruit", ["#f04a55", "#ffa985", "#f6a436", "#ffe8da"]),
    ("Lemon", ["#f7cd12", "#fff7a0", "#ffd408", "#fff9e2"]),
]

K = 3
R_PEEL = 204     # inner edge of the coloured peel
R_SEG = 188      # outer edge of the flesh
R_CORE = 19      # where the walls meet
R_PIP = 176
DATE_R = 112     # date, on the wall at six
LIGHT = -45


def lam(deg):
    return math.cos(math.radians(deg - LIGHT))


def E(cx, cy, r, k=K):
    return [(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k]


def wall_half(r):
    """Half-width of a pith wall: broad at the rim, fine in the middle, flaring into the core."""
    return 1.7 + 1.9 * smooth(60, R_SEG, r) + 3.0 * smooth(R_SEG - 16, R_SEG, r) ** 2 + 0.8 * smooth(52, R_CORE, r)


def segment_masks(S):
    """One L mask (at K x) per segment, with softly rounded, slightly irregular edges."""
    c, f = S / 2, S / 438
    rnd = random.Random(14)
    masks = []
    for s in range(12):
        a0, a1 = s * 30, s * 30 + 30
        p1, p2 = rnd.uniform(0, 6.3), rnd.uniform(0, 6.3)
        rs = [R_CORE + (R_SEG - R_CORE) * i / 40 for i in range(41)]

        def edge(r, ang, sign, ph):
            off = wall_half(r) + 0.55 * math.sin(r / 13 + ph) + 0.3 * math.sin(r / 5.3 + 2 * ph)
            da = math.degrees(math.asin(min(0.9, off / r)))
            return polar(c, c, r * f, ang + sign * min(14.0, da))
        left = [edge(r, a0, 1, p1) for r in rs]
        right = [edge(r, a1, -1, p2) for r in rs]
        outer = [polar(c, c, (R_SEG - 1.5 * abs(i - 10) / 10 + 0.6 * math.sin(i * 1.7 + p1)) * f, a0 + 4 + 22 * i / 20) for i in range(21)]
        pts = left + outer + right[::-1]
        m = Image.new("L", (S * K, S * K), 0)
        ImageDraw.Draw(m).polygon([(x * K, y * K) for x, y in pts], fill=255)
        box = m.getbbox()
        pad = 30
        box = (max(0, box[0] - pad), max(0, box[1] - pad), min(S * K, box[2] + pad), min(S * K, box[3] + pad))
        part = m.crop(box).filter(ImageFilter.GaussianBlur(4.2 * f * K)).point(lambda v: max(0, min(255, (v - 128) * 9 + 128)))
        m.paste(part, box[:2])
        masks.append((m, box))
    return masks


def vesicle(cx, cy, ang, length, width, bend=0.0):
    """A juice sac: a teardrop, round end outwards, tail towards the centre (points at K x)."""
    a = math.radians(ang)
    ux, uy = math.sin(a), -math.cos(a)
    px, py = -uy, ux
    pts = []
    for i in range(20):
        t = i / 20 * 2 * math.pi
        u = math.cos(t) * length / 2
        w = math.sin(t) * width / 2 * (0.62 + 0.38 * math.cos(t / 2) ** 2 if math.cos(t) > 0 else 0.75 + 0.25 * math.cos(t))
        w += bend * (1 - math.cos(t) ** 2)
        pts.append(((cx + ux * u + px * w) * K, (cy + uy * u + py * w) * K))
    return pts


def flesh(S, masks):
    """(greyscale pulp, alpha for the light glowing through, white glints)."""
    c, f = S / 2, S / 438
    N = S * K
    rnd = random.Random(77)
    pulp = Image.new("L", (N, N), 178)
    glow_ = Image.new("L", (N, N), 0)
    glint = Image.new("L", (N, N), 0)
    cover = Image.new("L", (N, N), 0)
    dp, dg, dl = ImageDraw.Draw(pulp), ImageDraw.Draw(glow_), ImageDraw.Draw(glint)
    for s in range(12):
        mid = s * 30 + 15
        r = R_SEG - 7
        row = 0
        while r > R_CORE + 4:
            ln = (13 + 20 * smooth(30, 150, r)) * rnd.uniform(0.85, 1.15)
            wd = 4.6 + 4.0 * smooth(30, 170, r)
            span = math.degrees(r and 2 * math.asin(min(0.99, (2 * math.pi * r / 24) / r)))
            n = max(1, int(math.radians(30) * r / (wd * 0.86)))
            for i in range(n):
                off = (i + 0.5 + (0.45 if row % 2 else -0.05) + rnd.uniform(-0.25, 0.25)) / n - 0.5
                a = mid + off * 30
                rr = r + rnd.uniform(-5, 5)
                x, y = polar(c, c, rr * f, a)
                tilt = a + off * -13 + rnd.uniform(-5, 5)
                w = wd * rnd.uniform(0.85, 1.2)
                body = rnd.randint(186, 232)
                bend = rnd.uniform(-1.2, 1.2) * f
                dp.polygon(vesicle(x, y, tilt, (ln + 1.8) * f, (w + 1.5) * f, bend), fill=rnd.randint(146, 170))
                dp.polygon(vesicle(x, y, tilt, ln * f, w * f, bend), fill=body)
                ox, oy = polar(x, y, ln * 0.10 * f, tilt)
                dp.polygon(vesicle(ox, oy, tilt, ln * 0.62 * f, w * 0.60 * f, bend), fill=min(255, body + 26))
                if rnd.random() < 0.62:
                    dg.polygon(vesicle(ox, oy, tilt, ln * 0.55 * f, w * 0.52 * f, bend), fill=rnd.randint(40, 120))
                if rnd.random() < 0.34:
                    gx, gy = x - 1.3 * f, y - 1.5 * f
                    gx, gy = polar(gx, gy, ln * 0.16 * f, tilt)
                    dl.polygon(vesicle(gx, gy, tilt + rnd.uniform(-4, 4), ln * rnd.uniform(0.16, 0.34) * f, 1.5 * f), fill=rnd.randint(90, 215))
            r -= ln * 0.60
            row += 1
        m, box = masks[s]
        cover.paste(255, mask=m)
    pulp = pulp.filter(ImageFilter.GaussianBlur(0.45 * f * K)).resize((S, S), Image.LANCZOS)
    glow_ = glow_.filter(ImageFilter.GaussianBlur(1.0 * f * K)).resize((S, S), Image.LANCZOS)
    glint = glint.filter(ImageFilter.GaussianBlur(0.35 * f * K)).resize((S, S), Image.LANCZOS)
    cov = cover.resize((S, S), Image.LANCZOS)
    # each segment is a shallow cushion: shaded round its edges, darker on the side away from the light
    inner = cover.filter(ImageFilter.GaussianBlur(5.5 * f * K)).resize((S, S), Image.LANCZOS)
    pp, gp, lp, ip = pulp.load(), glow_.load(), glint.load(), inner.load()
    for y in range(S):
        for x in range(S):
            dx, dy = (x + 0.5 - c) / f, (y + 0.5 - c) / f
            r = math.hypot(dx, dy)
            seg = int((math.degrees(math.atan2(dx, -dy)) % 360) // 30)
            L = lam(seg * 30 + 15)
            depth = ip[x, y] / 255
            through = math.exp(-((r - 128) / 52) ** 2) * (0.62 - 0.30 * (dx + dy) / (r + 1) * 0.707)
            shade = (0.80 + 0.20 * smooth(0.45, 0.98, depth)) * (0.975 + 0.025 * L) * (1.0 - 0.10 * smooth(150, R_SEG, r))
            shade *= 1.0 - 0.045 * (dx + dy) / 219
            pp[x, y] = int(max(0, min(255, pp[x, y] * shade * 1.07)))
            gp[x, y] = int(max(0, min(255, gp[x, y] * (0.45 + 0.95 * through) + 135 * through * smooth(0.5, 1.0, depth))))
            spot = math.exp(-((dx + 78) ** 2 + (dy + 84) ** 2) / (2 * 58 ** 2))
            lp[x, y] = int(max(0, min(255, lp[x, y] * (0.42 + 0.85 * spot + 0.20 * max(0, L)) + 42 * spot)))

    def layer(l, rgb=(255, 255, 255)):
        out = Image.new("RGBA", (S, S), rgb + (0,))
        out.putalpha(ImageChops.multiply(l, cov))
        return out
    body = Image.merge("RGBA", (pulp, pulp, pulp, cov))
    return body, layer(glow_), layer(glint)


def pith(S, masks):
    """Greyscale white: the walls, the ring under the peel, the core. Tinted to the fruit."""
    c, f = S / 2, S / 438
    rnd = random.Random(3)

    def fn(x, y):
        dx, dy = (x - c) / f, (y - c) / f
        r = math.hypot(dx, dy)
        a = math.atan2(dy, dx)
        u, v = math.cos(a), math.sin(a)
        fib = fbm3(u * 26, v * 26, r / 16, 3, 8)
        val = 0.945 + 0.17 * (fib - 0.5) - 0.022 * (dx + dy) / 219 + 0.02 * (rnd.random() - 0.5)
        val -= 0.05 * smooth(120, 20, r)
        val -= 0.10 * smooth(197, R_PEEL, r)  # greener, denser just under the skin
        g = 255 * max(0.0, min(1.0, val))
        return (g, g, g)
    base = field(S, fn, dither=0.0).convert("RGBA")
    N = S * K
    holes = Image.new("L", (N, N), 0)
    for m, _ in masks:
        holes.paste(255, mask=m)
    m = Image.new("L", (N, N), 0)
    ImageDraw.Draw(m).ellipse(E(c, c, (R_PEEL + 1) * f), fill=255)
    m = ImageChops.subtract(m, holes).resize((S, S), Image.LANCZOS)
    base.putalpha(m)
    return base


def pith_detail(S):
    """Untinted: the hairline where two membranes meet, and the woody strands of the core."""
    c, f = S / 2, S / 438
    im, d = canvas(S)
    rnd = random.Random(19)
    for s in range(12):
        a = s * 30
        pts = []
        for i in range(17):
            r = 30 + (R_SEG - 34) * i / 16
            x, y = polar(c, c, r * f, a + math.degrees(math.sin(i * 1.9 + s) * 0.45 / r))
            pts.append((x * K, y * K))
        d.line(pts, fill=(176, 130, 60, 82), width=round(0.8 * f * K), joint="curve")
    for i in range(12):
        a = i * 30 + 15
        x, y = polar(c, c, rnd.uniform(9.5, 12) * f, a)
        d.ellipse(E(x, y, rnd.uniform(1.5, 2.3) * f), fill=(190, 150, 76, 110))
        d.ellipse(E(x - 0.5 * f, y - 0.6 * f, 0.9 * f), fill=(255, 252, 232, 150))
    return down(im, S)


def peel(S):
    """Greyscale zest, rounded at the edge and pitted with oil glands (tinted)."""
    c, f = S / 2, S / 438
    N = S * K
    base = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(base)
    for i in range(180):
        a = i * 2
        L = lam(a + 1)
        for q in range(8):
            t0, t1 = q / 8, (q + 1) / 8
            r0 = R_PEEL + (219 - R_PEEL) * t0
            r1 = R_PEEL + (219 - R_PEEL) * t1 + 0.4
            t = (t0 + t1) / 2
            v = 0.80 + 0.16 * math.sin(math.pi * min(1, t * 1.15)) + 0.17 * L * (1 - 1.6 * t) - 0.34 * t ** 3
            pts = [polar(c, c, r0 * f, a), polar(c, c, r1 * f, a), polar(c, c, r1 * f, a + 2.3), polar(c, c, r0 * f, a + 2.3)]
            d.polygon([(x * K, y * K) for x, y in pts], fill=int(255 * max(0, min(1, v))))
    rnd = random.Random(52)
    pits = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    hi = Image.new("RGBA", (N, N), (255, 255, 255, 0))
    dp, dh = ImageDraw.Draw(pits), ImageDraw.Draw(hi)
    ring = 0
    for rr in (207.3, 210.8, 214.2, 217.0):
        n = int(2 * math.pi * rr / 4.6)
        for i in range(n):
            a = (i + 0.5 * (ring % 2) + rnd.uniform(-0.28, 0.28)) * 360 / n
            x, y = polar(c, c, (rr + rnd.uniform(-1.2, 1.2)) * f, a)
            s = rnd.uniform(0.75, 1.55)
            dp.ellipse(E(x, y, s * f), fill=(90, 40, 0, rnd.randint(55, 120)))
            dh.ellipse(E(x + 0.9 * f, y + 1.0 * f, s * 0.62 * f), fill=(255, 255, 255, int(70 + 70 * max(0, lam(a)))))
        ring += 1
    grey = Image.merge("RGBA", (base, base, base, Image.new("L", (N, N), 255)))
    grey.alpha_composite(pits.filter(ImageFilter.GaussianBlur(0.4 * f * K)))
    grey.alpha_composite(hi.filter(ImageFilter.GaussianBlur(0.35 * f * K)))
    m = Image.new("L", (N, N), 0)
    dm = ImageDraw.Draw(m)
    dm.ellipse(E(c, c, 219 * f), fill=255)
    dm.ellipse(E(c, c, R_PEEL * f), fill=0)
    grey.putalpha(m)
    return down(grey, S)


def droplet(S, out, x, y, rx, ry=None, ang=0):
    """A clear bead of juice on the cut face: its shadow, a bright caustic opposite the light and a sharp glint."""
    f, k = S / 438, 6
    ry = ry or rx
    n = int(max(rx, ry) * 4 + 8)
    N = n * k
    m = n / 2

    def el(dx, dy, a, b, k_=k):
        return [(m + dx - a) * k_, (m + dy - b) * k_, (m + dx + a) * k_, (m + dy + b) * k_]
    M = Image.new("L", (N, N), 0)
    ImageDraw.Draw(M).ellipse(el(0, 0, rx, ry), fill=255)
    tile = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    sh = Image.new("RGBA", (N, N), (45, 28, 0, 0))
    ms = Image.new("L", (N, N), 0)
    ImageDraw.Draw(ms).ellipse(el(rx * 0.34, ry * 0.42, rx, ry), fill=165)
    sh.putalpha(ms.filter(ImageFilter.GaussianBlur(1.4 * f * k)))
    tile.alpha_composite(sh)

    def lay(mask, rgb, alpha, blur):
        l = Image.new("RGBA", (N, N), rgb + (0,))
        l.putalpha(ImageChops.multiply(mask.filter(ImageFilter.GaussianBlur(blur * k)), M).point(lambda v: v * alpha // 255))
        tile.alpha_composite(l)
    lay(M, (255, 250, 225), 34, 0.1)
    M2 = Image.new("L", (N, N), 0)
    ImageDraw.Draw(M2).ellipse(el(rx * 0.20, ry * 0.36, rx, ry), fill=255)
    lay(ImageChops.subtract(M, M2), (60, 36, 0), 135, rx * 0.14)   # dark upper-left lens edge
    M3 = Image.new("L", (N, N), 0)
    ImageDraw.Draw(M3).ellipse(el(-rx * 0.22, -ry * 0.34, rx, ry), fill=255)
    lay(ImageChops.subtract(M, M3), (255, 252, 214), 235, rx * 0.10)  # caustic
    d = ImageDraw.Draw(tile)
    d.ellipse(el(0, 0, rx, ry), outline=(70, 44, 0, 90), width=round(0.7 * f * k))
    d.ellipse(el(-rx * 0.36, -ry * 0.40, rx * 0.24, ry * 0.19), fill=(255, 255, 255, 255))
    d.ellipse(el(-rx * 0.02, -ry * 0.58, rx * 0.08, ry * 0.07), fill=(255, 255, 255, 220))
    tile = tile.resize((n, n), Image.LANCZOS)
    if ang:
        tile = tile.rotate(-ang, resample=Image.BICUBIC)
    out.alpha_composite(tile, (round(x - n / 2), round(y - n / 2)))


def droplets(S):
    c, f = S / 2, S / 438
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    for r, a, rx, ry in ((150, 286, 11, 11), (128, 279, 4.2, 4.2), (170, 300, 2.8, 2.8),
                         (146, 128, 7.5, 7.5), (164, 137, 3.2, 3.2), (158, 43, 5.0, 5.0)):
        x, y = polar(c, c, r * f, a)
        droplet(S, out, x, y, rx * f, ry * f)
    return out


def date_centre(S):
    return S / 2, S / 2 + DATE_R * S / 438


def date_seat(S):
    """The wall at six opens into a small round of pith that carries the date (greyscale, tinted as pith)."""
    f = S / 438
    x, y = date_centre(S)
    im, d = canvas(S)
    d.ellipse(E(x, y, 21 * f), fill=(246, 246, 246, 255))
    body = down(im, S)
    sh = silhouette_shadow(body, 2.2 * f, 130)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.alpha_composite(sh, (round(2 * f), round(3 * f)))
    out.alpha_composite(body)
    return out


def date_bevel(S):
    f = S / 438
    x, y = date_centre(S)
    im, d = canvas(S)
    r = 17.5 * f
    d.ellipse(E(x, y, r), fill=(255, 253, 244, 235))
    d.arc(E(x, y, r), 135, 315, fill=(150, 100, 40, 150), width=round(1.6 * f * K))
    d.arc(E(x, y, r), -45, 135, fill=(255, 255, 255, 230), width=round(1.4 * f * K))
    d.arc(E(x, y, r + 2.6 * f), 150, 300, fill=(255, 255, 255, 190), width=round(1.0 * f * K))
    return down(im, S)


HOUR = (112, 26, 19)    # length, width, tail
MINUTE = (170, 19, 24)


def leaf_outline(L, w, tail):
    """(r, half width) down one side of a leaf-shaped hand, tip first."""
    pts = [(L, 0.0)]
    for i in range(1, 24):
        t = i / 24  # 0 tip .. 1 base of blade
        r = L - (L - 16) * t
        hw = w / 2 * math.sin(math.pi * min(1, t * 0.80)) ** 0.85
        pts.append((r, max(hw, 2.3 * smooth(0.6, 0.9, t))))
    return pts + [(16, 2.9), (-tail + 3, 2.9), (-tail, 1.6)]


def hand(S, L, w, tail):
    """A leaf in deep green with its midrib, edged in cream so it reads on any fruit."""
    k, c, f = 4, S / 2, S / 438
    im, d = canvas(S, k)
    side = leaf_outline(L, w, tail)

    def P(r, s):
        return ((c + s * f) * k, (c - r * f) * k)
    full = [P(r, -h) for r, h in side] + [P(r, h) for r, h in reversed(side)]
    d.line(full + full[:2], fill=(255, 250, 225, 255), width=round(4.2 * f * k), joint="curve")
    d.polygon(full, fill=(255, 250, 225, 255))
    for sg, col in ((-1, (38, 108, 44)), (1, (13, 62, 29))):
        d.polygon([P(r, sg * h) for r, h in side] + [P(side[-1][0], 0), P(L, 0)], fill=col + (255,))
    d.line([P(L - 5, 0), P(14, 0)], fill=(172, 214, 104, 255), width=round(1.2 * f * k))
    for i in range(4):
        r = 18 + (L - 30) * (0.10 + 0.19 * i)
        t = (L - r - 11) / (L - 16)
        hw = w / 2 * math.sin(math.pi * min(1, max(0, t) * 0.80)) ** 0.85 * 0.62
        for sg in (-1, 1):
            d.line([P(r, 0), P(r + 11, sg * hw)], fill=(140, 190, 90, 150), width=round(0.7 * f * k))
    return im.resize((S, S), Image.LANCZOS)


def cap(S):
    k, c, f = 6, S / 2, S / 438
    im, d = canvas(S, k)
    d.ellipse(E(c, c, 9.5 * f, k), fill=(255, 250, 225, 255))
    for i in range(16):
        t = i / 15
        col = tuple(int(v) for v in ramp([(0, "#0b3318"), (0.6, "#24702f"), (1, "#8fc75f")], t))
        d.ellipse(E(c - 2.4 * f * t, c - 2.7 * f * t, 7.6 * f * (1 - 0.82 * t), k), fill=col + (255,))
    out = im.resize((S, S), Image.LANCZOS)
    res = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    res.alpha_composite(silhouette_shadow(out, 1.8 * f, 150), (round(2 * f), round(3 * f)))
    res.alpha_composite(out)
    return res


def pip_sprites(S):
    """The pip (seed), pointed end towards the centre, and its shadow."""
    f, k = S / 438, 6
    n = round(30 * f) // 2 * 2
    m = n / 2
    im = Image.new("RGBA", (n * k, n * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def drop(s, dx, dy):
        pts = []
        for i in range(40):
            t = i / 40 * 2 * math.pi
            y = -math.cos(t) * 11.5 * f * s          # t = 0 outer (round) end
            x = math.sin(t) * 7.3 * f * s * (0.55 + 0.45 * math.cos(t / 2) ** 2)
            pts.append(((m + x + dx) * k, (m + y + dy) * k))
        return pts
    d.polygon(drop(1.12, 0, 0), fill=(92, 66, 16, 255))
    for i in range(20):
        t = i / 19
        col = tuple(int(v) for v in ramp([(0, "#c8a254"), (0.5, "#f1dfa4"), (1, "#fffbe4")], t))
        d.polygon(drop(0.97 - 0.62 * t, -1.0 * f * t, -1.6 * f * t), fill=col + (255,))
    d.ellipse(E(m - 2.0 * f, m - 4.2 * f, 1.5 * f, k), fill=(255, 255, 255, 240))
    d.line([(m * k, (m - 2 * f) * k), ((m + 0.3 * f) * k, (m + 8 * f) * k)], fill=(170, 130, 58, 170), width=round(0.8 * f * k))
    pip = im.resize((n, n), Image.LANCZOS)
    return pip, silhouette_shadow(pip, 1.5 * f, 140)


def orbit(S, res, sprite, dx=0, dy=0):
    n = sprite.width
    part = part_image(res, S / 2 - n / 2, S / 2 - R_PIP * S / 438 - n / 2, n, n)
    return f'<Group name="{res}_orbit" x="{dx}" y="{dy}" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}{part}</Group>'


def night_light(S, fn):
    """A smooth L mask of the light left on the slice: fn(dx, dy, r, L) -> 0..1, L = facing the lamp (-1..1)."""
    n = 146
    m = Image.new("L", (n, n), 0)
    px = m.load()
    for y in range(n):
        for x in range(n):
            dx, dy = ((x + 0.5) / n - 0.5) * 438, ((y + 0.5) / n - 0.5) * 438
            r = math.hypot(dx, dy)
            L = lam(math.degrees(math.atan2(dx, -dy)))
            px[x, y] = round(255 * max(0.0, min(1.0, fn(dx, dy, r, L))))
    return m.resize((S, S), Image.BICUBIC)


def shaded(layer, mask, floor=0, alpha=False):
    """The layer under that light: its colour (or, for a white glow layer, its alpha) multiplied by the mask.
    floor is subtracted afterwards, so the faint end reaches black without an edge."""
    a = layer.getchannel("A")
    if alpha:
        out = layer.copy()
        out.putalpha(ImageChops.multiply(a, mask).point([max(0, v - floor) for v in range(256)]))
        return out
    rgb = ImageChops.multiply(layer.convert("RGB"), Image.merge("RGB", [mask] * 3))
    out = rgb.point([max(0, v - floor) for v in range(256)] * 3).convert("RGBA")
    out.putalpha(a)
    return out


def bell(dx, dy, x, y, w):
    return math.exp(-((dx - x) ** 2 + (dy - y) ** 2) / (2 * w * w))


def near(L, sharp):
    return max(0.0, (L + 0.1) / 1.1) ** sharp


def date_text(S, colour, weight):
    x, y = date_centre(S)
    fs = round(21 * S / 438)
    return text(x - 20, y - fs * 0.8, 40, fs * 1.6, "%s", ["[DAY]"], size=fs, color=colour, weight=weight)


def build(S):
    f = S / 438
    masks = segment_masks(S)
    pulp, glowl, glint = flesh(S, masks)
    pip, pip_sh = pip_sprites(S)
    imgs = {"pulp": pulp, "glow": glowl, "glint": glint, "pith": pith(S, masks), "detail": pith_detail(S),
            "peel": peel(S), "drops": droplets(S), "seat": date_seat(S), "bevel": date_bevel(S), "cap": cap(S),
            "pip": pip, "pip_sh": pip_sh,
            "hour": hand(S, *HOUR), "minute": hand(S, *MINUTE)}
    # always-on: the same slice lit low from within, brightest on the upper left, the rest falling to black
    juice = night_light(S, lambda dx, dy, r, L: 0.40 * bell(dx, dy, -60, -62, 34) + 0.29 * bell(dx, dy, -12, -12, 36)
                        + 0.18 * bell(dx, dy, 48, 52, 36))
    walls = night_light(S, lambda dx, dy, r, L: 0.12 * bell(dx, dy, -80, -84, 60) + 0.14 * bell(dx, dy, 0, 0, 28)
                        + 0.05 * near(L, 5) * smooth(150, 196, r))
    rind = night_light(S, lambda dx, dy, r, L: 0.50 * near(L, 9) + 0.10 * max(0.0, -L) ** 12)
    imgs["n_pulp"] = shaded(imgs["pulp"], juice, 9)
    imgs["n_glow"] = shaded(imgs["glow"], juice.point([min(255, v * 3 // 2) for v in range(256)]), 6, alpha=True)
    imgs["n_glint"] = shaded(imgs["glint"], juice, 3, alpha=True)
    imgs["n_pith"] = mul(shaded(imgs["pith"], walls, 13), (255, 206, 140))
    imgs["n_peel"] = shaded(imgs["peel"], rind, 11)
    imgs["n_drops"] = shaded(imgs["drops"], juice, 0, alpha=True)
    flat = Image.new("L", (S, S), 104)
    imgs["n_seat"] = mul(shaded(imgs["seat"], flat), (255, 232, 196))
    imgs["n_bevel"] = mul(shaded(imgs["bevel"], flat), (255, 232, 196))
    imgs["hour_aod"] = night_hand(imgs["hour"], lo=62, hi=196, halo=190)
    imgs["minute_aod"] = night_hand(imgs["minute"], lo=62, hi=196, halo=190)
    imgs["cap_aod"] = night_hand(imgs["cap"], lo=60, hi=170, halo=0)
    imgs["hour_sh"] = silhouette_shadow(imgs["hour"], 3.0 * f, 130)
    imgs["minute_sh"] = silhouette_shadow(imgs["minute"], 3.4 * f, 115)
    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    configs, strings = theme_config(THEMES, label="Fruit")
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("pulp", S), 0),
            tinted(full_image("glow", S), 1),
            full_image("glint", S),
            tinted(full_image("pith", S), 3),
            full_image("detail", S),
            tinted(full_image("peel", S), 2),
            full_image("drops", S),
            tinted(full_image("seat", S), 3),
            full_image("bevel", S),
            date_text(S, "#14461f", "BOLD"),
            orbit(S, "pip_sh", pip_sh, round(3 * f), round(4 * f)),
            orbit(S, "pip", pip),
            shadow_part("hour_sh", S, hour_expr, round(4 * f), round(6 * f)),
            rotating("hour", S, hour_expr),
            shadow_part("minute_sh", S, min_expr, round(5 * f), round(8 * f)),
            rotating("minute", S, min_expr),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("n_pulp", S), 0),
            tinted(full_image("n_glow", S), 1),
            full_image("n_glint", S),
            tinted(full_image("n_pith", S), 3),
            tinted(full_image("n_peel", S), 2),
            full_image("n_drops", S),
            tinted(full_image("n_seat", S), 3),
            full_image("n_bevel", S),
            date_text(S, "#04170a", "BOLD"),
            rotating("hour_aod", S, hour_expr),
            rotating("minute_aod", S, min_expr),
            full_image("cap_aod", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("citrus", S, "10:08:32", spec=spec).convert("RGB")
    return spec
