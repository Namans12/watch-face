"""Astrolabe: an antique planispheric astrolabe. A recessed plate engraved with a true
stereographic projection (tropics, equator, horizon, almucantars, azimuths, unequal hours),
a pierced rete (off-centre ecliptic ring and curved star pointers) that turns once per sidereal
day, and a polished limb with Roman hour numerals. Blued-steel hands. Brass, Silver or Verdigris."""
from faces.lib import *
from faces.guilloche import (shadow, silhouette_shadow, shadow_part, tinted, metal_cap, roman_glyphs, shadow_second, second_hand,
                             night_hand)

NAME = "Astrolabe"
CLOCK = "ANALOG"

# plate, patina in the recesses, rete, limb
THEMES = [
    ("Brass", ["#b99153", "#33250f", "#f3cd80", "#e4c082"]),
    ("Silver", ["#a0a5ab", "#1f252d", "#eef0f2", "#d9dcdf"]),
    ("Verdigris", ["#5f9886", "#0b302b", "#e6b96b", "#c8a76a"]),
]

LAT = 40.0       # latitude the plate is cut for
EPS = 23.44      # obliquity of the ecliptic
PLATE = 0.388    # plate radius (the tropic of Capricorn), fraction of S
# right ascension, declination of the rete's pointer stars, and the bow of each pointer
STARS = [(279.2, 38.8, 1), (297.7, 8.9, -1), (213.9, 19.2, 1), (201.3, -11.2, -1), (152.1, 12.0, 1),
         (101.3, -16.7, 1), (78.6, -8.2, -1), (79.2, 46.0, 1), (344.4, -29.6 + 9, -1), (37.9, 24.0, 1)]
ROT = "([DAY_OF_YEAR] * 0.98565 + ([HOUR_0_23] + [MINUTE] / 60 + [SECOND] / 3600) * 15.04107) % 360"
ROT_AOD = ROT.replace(" + [SECOND] / 3600", "")  # the same turn, stepped once a minute by night


def _req(S):
    return S * PLATE / math.tan(math.radians((90 + EPS) / 2))


def _proj(S, dec):
    return _req(S) * math.tan(math.radians((90 - dec) / 2))


def _noise(S, seed, cell, lo=0, hi=255):
    """Smooth value noise as an L image."""
    rnd = random.Random(seed)
    n = max(2, S // cell + 2)
    g = Image.new("L", (n, n))
    g.putdata([rnd.randint(lo, hi) for _ in range(n * n)])
    return g.resize((S, S), Image.BICUBIC)


def _disc_mask(S, r_out, r_in=0, k=4):
    c = S / 2
    m = Image.new("L", (S * k, S * k), 0)
    d = ImageDraw.Draw(m)
    d.ellipse([(c - r_out) * k, (c - r_out) * k, (c + r_out) * k, (c + r_out) * k], fill=255)
    if r_in:
        d.ellipse([(c - r_in) * k, (c - r_in) * k, (c + r_in) * k, (c + r_in) * k], fill=0)
    return m.resize((S, S), Image.LANCZOS)


def _grey(S, fn, grain_seed, grain=10):
    """Greyscale metal from fn(x, y) in 0..1, with fine grain."""
    rnd = random.Random(grain_seed)
    im = Image.new("L", (S, S))
    im.putdata([max(0, min(255, int(255 * fn(x + 0.5, y + 0.5) + (rnd.random() - 0.5) * grain)))
                for y in range(S) for x in range(S)])
    return im


def plate_lines(S):
    """Mask of every engraved line on the plate (stereographic construction)."""
    k = 4
    c = S / 2
    R = S * PLATE
    N = S * k
    req = _req(S)
    phi = math.radians(LAT)

    def layer():
        m = Image.new("L", (N, N), 0)
        return m, ImageDraw.Draw(m)

    def circ(d, cx, cy, r, w):
        d.ellipse([(cx - r - w / 2) * k, (cy - r - w / 2) * k, (cx + r + w / 2) * k, (cy + r + w / 2) * k],
                  outline=255, width=max(1, round(w * k)))

    def alm(a):  # altitude circle: centre above the middle (zenith towards 12)
        den = math.sin(phi) + math.sin(math.radians(a))
        return c, c - req * math.cos(phi) / den, req * math.cos(math.radians(a)) / den

    def inside(cir):
        m, d = layer()
        x, y, r = cir
        d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=255)
        return m

    base, d = layer()
    for dec, w in ((EPS, 1.5), (0, 1.3)):
        circ(d, c, c, _proj(S, dec), w)
    d.line([c * k, (c - R) * k, c * k, (c + R) * k], fill=255, width=round(1.1 * k))
    d.line([(c - R) * k, c * k, (c + R) * k, c * k], fill=255, width=round(1.1 * k))

    sky, d = layer()
    for a in range(10, 90, 10):
        circ(d, *alm(a), 0.9)
    yz = c - req * math.tan(math.radians((90 - LAT) / 2))
    yn = c + req * math.tan(math.radians((90 + LAT) / 2))
    ym, h = (yz + yn) / 2, (yn - yz) / 2
    for A in (-60, -40, -20, 0, 20, 40, 60):
        if A:
            circ(d, c + h * math.tan(math.radians(A)), ym, h / math.cos(math.radians(A)), 0.8)
    horizon = alm(0)
    sky = ImageChops.multiply(sky, inside(horizon))
    base = ImageChops.lighter(base, sky)
    m, d = layer()
    circ(d, *horizon, 1.9)
    base = ImageChops.lighter(base, m)

    # unequal hours below the horizon: the night arc of three day circles cut in twelve
    night, d = layer()
    for n in range(1, 12):
        pts = []
        for dec in (EPS, 0, -EPS):
            r = _proj(S, dec)
            H0 = math.degrees(math.acos(max(-1, min(1, -math.tan(phi) * math.tan(math.radians(dec))))))
            H = H0 + (360 - 2 * H0) * n / 12  # hour angle from the meridian (12 o'clock side)
            pts.append(polar(c, c, r, H))
        (ax, ay), (bx, by), (cx_, cy_) = pts
        D = 2 * (ax * (by - cy_) + bx * (cy_ - ay) + cx_ * (ay - by))
        if abs(D) < 1e-3 * S:
            d.line([v * k for p in pts for v in p], fill=255, width=round(0.9 * k))
            continue
        sa, sb, sc = ax * ax + ay * ay, bx * bx + by * by, cx_ * cx_ + cy_ * cy_
        ux = (sa * (by - cy_) + sb * (cy_ - ay) + sc * (ay - by)) / D
        uy = (sa * (cx_ - bx) + sb * (ax - cx_) + sc * (bx - ax)) / D
        rr = math.hypot(ax - ux, ay - uy)
        an = [math.degrees(math.atan2(p[1] - uy, p[0] - ux)) for p in pts]
        span = ((an[2] - an[0] + 180) % 360) - 180
        a0, a1 = sorted((an[0], an[0] + span))
        d.arc([(ux - rr) * k, (uy - rr) * k, (ux + rr) * k, (uy + rr) * k], a0, a1, fill=255, width=round(0.9 * k))
    night = ImageChops.subtract(night, inside(horizon))
    ring, d = layer()
    circ(d, c, c, _proj(S, EPS), 1.0)
    night = ImageChops.subtract(night, inside((c, c, _proj(S, EPS))))
    base = ImageChops.lighter(base, night)

    base = ImageChops.multiply(base, inside((c, c, R - 2)))
    return base.resize((S, S), Image.LANCZOS)


def plate(S, lines):
    """Tinted plate: aged, faintly turned metal with dark grooves and a lit lower lip."""
    c = S / 2
    tab = [random.Random(4).uniform(-1, 1)]
    rnd = random.Random(4)
    tab = [rnd.uniform(-1, 1) for _ in range(S * 2)]

    def f(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy)
        return 0.79 - 0.19 * (dx + dy) / S + 0.035 * tab[int(r * 1.3) % len(tab)] - 0.10 * (r / c) ** 3

    g = _grey(S, f, 12)
    g = ImageChops.multiply(g, _noise(S, 3, 34, 205, 255))
    g = ImageChops.add(g, ImageChops.offset(lines, 1, 1).point(lambda v: v * 70 // 255))
    g = ImageChops.subtract(g, lines.point(lambda v: v * 112 // 255))
    out = g.convert("RGBA")
    out.putalpha(_disc_mask(S, S * PLATE + 3))
    return out


def patina(S, lines):
    """Alpha mask (tinted dark) of the grime that collects in grooves, under the limb and in blotches."""
    R = S * PLATE
    spots = _noise(S, 8, 26).point(lambda v: max(0, v - 150))
    spots = ImageChops.multiply(spots, _noise(S, 9, 3, 90, 255))
    edge = _disc_mask(S, S * 0.6, R - 9).filter(ImageFilter.GaussianBlur(7)).point(lambda v: v * 150 // 255)
    a = ImageChops.add(spots, edge)
    a = ImageChops.add(a, lines.filter(ImageFilter.GaussianBlur(1.6)).point(lambda v: v * 120 // 255))
    a = ImageChops.multiply(a, _disc_mask(S, R + 1))
    out = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    out.putalpha(a)
    return out


def limb(S):
    """Tinted outer ring: brushed polished metal carrying the scale."""
    c = S / 2
    r0 = S * PLATE
    a0 = math.radians(-135)
    rnd = random.Random(15)
    tab = [rnd.uniform(-1, 1) for _ in range(S * 2)]

    def f(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy)
        if r < r0 - 3:
            return 0
        a = math.atan2(dy, dx)
        lob = math.cos(a - a0)
        return 0.83 + 0.11 * lob + 0.07 * math.cos(2 * (a - a0)) + 0.040 * tab[int(r * 1.5) % len(tab)]

    g = _grey(S, f, 16)
    g = ImageChops.multiply(g, _noise(S, 6, 26, 218, 255))
    out = g.convert("RGBA")
    out.putalpha(_disc_mask(S, S * 0.5, r0))
    return out


def limb_engraving(S):
    """Untinted: bevels, the raised limb's shadow, degree scale and filled Roman numerals."""
    k = 4
    c = S / 2
    r0 = S * PLATE

    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def box(r):
        return [(c - r) * k, (c - r) * k, (c + r) * k, (c + r) * k]

    def circ(r, col, w):
        d.ellipse(box(r), outline=col, width=round(w * k))
    ink = (38, 24, 8, 225)
    for deg in range(0, 360, 3):
        long = deg % 30 == 0
        x0, y0 = polar(c, c, S * (0.468 if long else 0.477 if deg % 15 == 0 else 0.481), deg)
        x1, y1 = polar(c, c, S * 0.492, deg)
        d.line([x0 * k + k, y0 * k + k, x1 * k + k, y1 * k + k], fill=(255, 244, 214, 120), width=round(1.0 * k))
        d.line([x0 * k, y0 * k, x1 * k, y1 * k], fill=ink, width=round((1.8 if long else 1.0) * k))
    circ(S * 0.4925 + 0.5, ink, 1.0)
    circ(S * 0.474, (38, 24, 8, 110), 0.8)
    # outer rim and inner bevel, lit from the upper left
    circ(S * 0.5, (30, 20, 8, 255), 2.4)
    d.arc(box(S * 0.4965), 165, 290, fill=(255, 246, 220, 210), width=round(1.3 * k))
    d.arc(box(S * 0.4965), -15, 110, fill=(0, 0, 0, 150), width=round(1.3 * k))
    circ(r0 + 1.6, (60, 40, 14, 190), 1.6)
    circ(r0 + 4.4, (255, 240, 205, 90), 1.0)
    d.arc(box(r0 + 1.0), 0, 90, fill=(255, 250, 230, 235), width=round(1.6 * k))
    d.arc(box(r0 + 1.0), -30, 0, fill=(255, 250, 230, 140), width=round(1.4 * k))
    d.arc(box(r0 + 1.0), 90, 120, fill=(255, 250, 230, 140), width=round(1.4 * k))
    d.arc(box(r0 + 1.0), 165, 285, fill=(20, 12, 4, 230), width=round(2.0 * k))
    out = im.resize((S, S), Image.LANCZOS)

    # cast shadow of the raised limb on the plate (upper left)
    hole = _disc_mask(S, r0)
    moved = ImageChops.offset(hole, 5, 6)
    sh = ImageChops.multiply(ImageChops.subtract(hole, moved).filter(ImageFilter.GaussianBlur(3)), hole)
    dark = Image.new("RGBA", (S, S), (15, 8, 0, 0))
    dark.putalpha(sh.point(lambda v: v * 170 // 255))
    dark.alpha_composite(out)

    nums = roman_glyphs(S, {0: "XII", 1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII",
                            8: "VIII", 9: "IX", 10: "X", 11: "XI"}, S * 0.4335, S * 0.057, weight=640)
    mask = nums.getchannel("A")
    lip = Image.new("RGBA", (S, S), (255, 245, 215, 0))
    lip.putalpha(ImageChops.offset(mask, 1, 1).point(lambda v: v * 190 // 255))
    fill = Image.new("RGBA", (S, S), (24, 15, 6, 0))
    fill.putalpha(mask)
    dark.alpha_composite(lip)
    dark.alpha_composite(fill)
    return dark


def _bez(p0, p1, p2, n=30):
    return [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


def rete_parts(S):
    """(mask, engraving mask) of the rete at rest."""
    k = 4
    c = S / 2
    R = S * PLATE - 1
    u = S / 438
    m = Image.new("L", (S * k, S * k), 0)
    d = ImageDraw.Draw(m)
    cut = Image.new("L", m.size, 0)
    e = ImageDraw.Draw(cut)

    def disc(dr, x, y, r, fill=255):
        dr.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=fill)

    def line(dr, a, b, w, fill=255):
        dr.line([a[0] * k, a[1] * k, b[0] * k, b[1] * k], fill=fill, width=round(w * k))

    def ann(x, y, r_out, r_in):
        t = Image.new("L", m.size, 0)
        td = ImageDraw.Draw(t)
        disc(td, x, y, r_out)
        disc(td, x, y, r_in, 0)
        m.paste(255, (0, 0), t)

    rcan = _proj(S, EPS)
    er = (R + rcan) / 2
    ey = c - (R - rcan) / 2
    ann(c, c, R - 1 * u, R - 7 * u)                 # tropic of Capricorn rim
    ann(c, ey, er, er - 13 * u)                     # ecliptic ring
    # equinoctial bar, waisted, with a short strut down to the rim and up to the ecliptic
    half = R - 4 * u
    for sgn in (-1, 1):
        d.polygon([(v * k) for p in ((c, c - 4.5 * u), (c + sgn * 60 * u, c - 2.6 * u), (c + sgn * half, c - 4 * u),
                                     (c + sgn * half, c + 4 * u), (c + sgn * 60 * u, c + 2.6 * u), (c, c + 4.5 * u)) for v in p], fill=255)
    line(d, (c, c), (c, ey - er + 6 * u), 5.5 * u)
    line(d, (c, c + 12 * u), (c, c + R - 4 * u), 5.5 * u)
    for x, y, r in ((c, c, 19 * u), (c - 60 * u, c, 6 * u), (c + 60 * u, c, 6 * u), (c, c + 92 * u, 8 * u)):
        disc(d, x, y, r)
    for x, y, r in ((c - 60 * u, c, 2.2 * u), (c + 60 * u, c, 2.2 * u), (c, c + 92 * u, 3.4 * u)):
        disc(d, x, y, r, 0)

    # star pointers: curved flame tongues rooted on the nearest member
    anchors = [polar(c, ey, er - 7 * u, a) for a in range(0, 360, 3)]
    anchors += [polar(c, c, R - 5 * u, a) for a in range(0, 360, 3)]
    anchors += [(c + i, c) for i in range(-int(half), int(half), 6)]
    anchors += [(c, c + i) for i in range(20, int(R), 6)]
    for ra, dec, bow in STARS:
        r = _proj(S, dec)
        tip = (c + r * math.cos(math.radians(ra)), c + r * math.sin(math.radians(ra)))
        root = min(anchors, key=lambda p: abs(math.dist(p, tip) - 42 * u))
        dx, dy = tip[0] - root[0], tip[1] - root[1]
        L = math.hypot(dx, dy)
        ctl = ((root[0] + tip[0]) / 2 - dy * 0.30 * bow, (root[1] + tip[1]) / 2 + dx * 0.30 * bow)
        pts = _bez(root, ctl, tip)
        left, right = [], []
        for i, (x, y) in enumerate(pts):
            t = i / (len(pts) - 1)
            a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
            tx, ty = b[0] - a[0], b[1] - a[1]
            tl = math.hypot(tx, ty) or 1
            w = u * (8.0 * (1 - t) ** 0.75 * (0.82 + 0.18 * math.cos(t * 9)) + 0.5)
            left.append((x - ty / tl * w, y + tx / tl * w))
            right.append((x + ty / tl * w, y - tx / tl * w))
        d.polygon([(v * k) for p in left + right[::-1] for v in p], fill=255)
        disc(d, root[0], root[1], 6.0 * u)
        disc(d, root[0], root[1], 2.2 * u, 0)
        line(e, pts[2], pts[20], 0.9 * u)

    # zodiac divisions engraved along the ecliptic ring (true longitudes)
    eps = math.radians(EPS)
    for lon in range(0, 360, 6):
        lam = math.radians(lon)
        ra = math.atan2(math.sin(lam) * math.cos(eps), math.cos(lam))
        r = _proj(S, math.degrees(math.asin(math.sin(eps) * math.sin(lam))))
        p = (c + r * math.cos(ra), c + r * math.sin(ra))
        ux, uy = p[0] - c, p[1] - ey
        n = math.hypot(ux, uy)
        depth = 11.0 if lon % 30 == 0 else 5.0
        line(e, (c + ux / n * (er - 1.5 * u), ey + uy / n * (er - 1.5 * u)),
             (c + ux / n * (er - depth * u), ey + uy / n * (er - depth * u)), (1.6 if lon % 30 == 0 else 0.9) * u)
    for r, w in ((er - 1.6 * u, 0.7), (er - 11.4 * u, 0.7)):
        e.ellipse([(c - r) * k, (ey - r) * k, (c + r) * k, (ey + r) * k], outline=150, width=round(w * u * k))
    e.ellipse([(c - 13 * u) * k, (c - 13 * u) * k, (c + 13 * u) * k, (c + 13 * u) * k], outline=255, width=round(1.2 * u * k))

    small = m.resize((S, S), Image.LANCZOS)
    return small, ImageChops.multiply(cut.resize((S, S), Image.LANCZOS), small)


def rete_images(S):
    mask, eng = rete_parts(S)
    # rounded profile, independent of the light direction so it can rotate
    inner = mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    body = inner.point(lambda v: 168 + v * 82 // 255)
    body = ImageChops.multiply(body, _noise(S, 21, 13, 212, 255))
    body = ImageChops.multiply(body, _noise(S, 22, 2, 236, 255))
    body = ImageChops.subtract(body, eng.point(lambda v: v * 130 // 255))
    # rims that read the same at every angle: a polished arris inside a fine dark edge
    core = mask.filter(ImageFilter.MinFilter(5))
    arris = ImageChops.subtract(mask.filter(ImageFilter.MinFilter(3)), core).filter(ImageFilter.GaussianBlur(0.5))
    body = ImageChops.add(body, arris.point(lambda v: v * 46 // 255))
    edge = ImageChops.subtract(mask, mask.filter(ImageFilter.MinFilter(3)))
    body = ImageChops.subtract(body, edge.point(lambda v: v * 92 // 255))
    rete = body.convert("RGBA")
    rete.putalpha(mask)
    shade = Image.new("RGBA", (S, S), (10, 5, 0, 0))
    shade.putalpha(mask.point(lambda v: v * 190 // 255).filter(ImageFilter.GaussianBlur(3.6)))
    return rete, shade


def _outline(S, L, half_pts, tail_pts, hole=None, k=6):
    """Closed hand polygon from a right-hand profile [(up, half_width)] tip to tail."""
    c = S / 2
    prof = half_pts + tail_pts
    right = [((c + w) * k, (c - r) * k) for r, w in prof]
    left = [((c - w) * k, (c - r) * k) for r, w in prof]
    return right, left


def hand(S, prof, hole=None):
    """Blued-steel hand: pale polished rim, two blue-black flanks, bright ridge."""
    k = 6
    c = S / 2
    right, left = _outline(S, 0, prof, [], k=k)
    poly = right + left[::-1]
    mask = Image.new("L", (S * k, S * k), 0)
    d = ImageDraw.Draw(mask)
    d.polygon(poly, fill=255)
    if hole:
        r, rad = hole
        d.ellipse([(c - rad) * k, (c - r - rad) * k, (c + rad) * k, (c - r + rad) * k], fill=0)
    im = Image.new("RGBA", mask.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon(left + [(c * k, right[-1][1]), (c * k, right[0][1])], fill=(33, 52, 96, 255))
    d.polygon(right + [(c * k, right[-1][1]), (c * k, right[0][1])], fill=(12, 17, 36, 255))
    d.line([(c * k, right[0][1] + 6 * k), (c * k, right[-1][1] - 3 * k)], fill=(110, 140, 205, 255), width=round(0.9 * k))
    d.line(left, fill=(244, 247, 255, 255), width=round(2.4 * k), joint="curve")
    d.line(right, fill=(150, 170, 215, 255), width=round(1.8 * k), joint="curve")
    if hole:
        r, rad = hole
        box = [(c - rad - 1.2) * k, (c - r - rad - 1.2) * k, (c + rad + 1.2) * k, (c - r + rad + 1.2) * k]
        d.ellipse(box, outline=(196, 210, 245, 255), width=round(1.3 * k))
    im.putalpha(ImageChops.multiply(im.getchannel("A"), mask))
    return im.resize((S, S), Image.LANCZOS)


def _profiles(S):
    u = S / 438
    P = lambda pts: [(r * u, w * u) for r, w in pts]
    hour = P([(122, 0.4), (109, 4.5), (101, 11), (92, 13), (83, 10.5), (74, 5), (64, 4.6), (20, 6.6), (0, 6.6), (-20, 4.6), (-30, 6.5), (-36, 0.6)])
    minute = P([(176, 0.4), (156, 3.6), (60, 6.0), (16, 4.6), (0, 4.8), (-26, 3.6), (-38, 6.0), (-44, 0.6)])
    return hour, minute


def cap(S):
    return metal_cap(S, S * 0.024, [(0, "#4a3512"), (0.5, "#b9904a"), (1, "#fff0c2")], rim="#1d1406")


def _smooth01(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def _night_light(S):
    """Fixed black veil over the plate and the turning rete: the lamp stands at the upper left, and the brass
    fades from there into true black, whatever angle the rete is at."""
    n = S // 3
    m = Image.new("L", (n, n))
    m.putdata([round(255 * _smooth01((math.hypot((x + 0.5) / n - 0.27, (y + 0.5) / n - 0.25) - 0.07) / 0.55))
               for y in range(n) for x in range(n)])
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.putalpha(m.resize((S, S), Image.BICUBIC))
    return out


def night_plate(S, lines):
    """The engraved plate by lamplight: a faint sheen at the upper left, the grooves cut dark with a lit lip."""
    rnd = random.Random(31)
    lip = ImageChops.offset(lines, 1, 1).load()
    cut = lines.load()
    R = S * PLATE

    def f(x, y):
        r = math.hypot(x + 0.5 - S / 2, y + 0.5 - S / 2)
        if r > R:
            return 0
        d = math.hypot((x - 0.32 * S) / S, (y - 0.30 * S) / S)
        pool = _smooth01(1 - d / 0.33)
        v = pool * (22 + 44 * lip[x, y] / 255 - 24 * cut[x, y] / 255) - 5
        return max(0, min(255, int(v + rnd.random())))

    g = Image.new("L", (S, S))
    g.putdata([f(x, y) for y in range(S) for x in range(S)])
    return g.convert("RGB")


def night_limb(S, scale):
    """The limb by night: its brass and degree scale catch the light at the upper left only, and the Roman
    numerals are filled with lit brass all the way round."""
    c = S / 2
    r0 = S * PLATE
    lamp = math.radians(-135)
    rnd = random.Random(32)
    tab = [rnd.uniform(-1, 1) for _ in range(S * 2)]
    ink = scale.convert("RGB").convert("L").load()
    alpha = scale.getchannel("A").load()

    def f(x, y):
        dx, dy = x + 0.5 - c, y + 0.5 - c
        r = math.hypot(dx, dy)
        if r < r0 or r > c:
            return 0
        glint = max(0.0, math.cos(math.atan2(dy, dx) - lamp)) ** 4
        # brightest on the two bevels, soft across the face of the ring
        bevel = math.exp(-((r - r0 - 3) / 3.5) ** 2) + 0.6 * math.exp(-((r - c + 3) / 4.0) ** 2)
        v = glint * (18 + 84 * bevel + 5 * tab[int(r * 1.5) % len(tab)])
        a = alpha[x, y] / 255
        v *= 1 - a * (1 - min(1.0, ink[x, y] / 190))
        return max(0, min(255, int(v - 5 + rnd.random())))

    g = Image.new("L", (S, S))
    g.putdata([f(x, y) for y in range(S) for x in range(S)])
    out = g.convert("RGBA")
    out.putalpha(_disc_mask(S, S * 0.5, r0))
    nums = roman_glyphs(S, {0: "XII", 1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII",
                            8: "VIII", 9: "IX", 10: "X", 11: "XI"}, S * 0.4335, S * 0.057, weight=640)
    lit = Image.new("RGBA", (S, S), (172, 172, 172, 0))
    lit.putalpha(nums.getchannel("A"))
    out.alpha_composite(lit)
    return out


def night_rete(rete):
    out = rete.convert("RGB").point([round(255 * max(0.0, v / 255 - 0.25) / 0.75 * 0.52) for v in range(256)] * 3).convert("RGBA")
    out.putalpha(rete.getchannel("A"))
    return out


def build(S):
    u = S / 438
    lines = plate_lines(S)
    imgs = {"plate": plate(S, lines), "patina": patina(S, lines), "limb": limb(S), "scale": limb_engraving(S)}
    imgs["rete"], imgs["rete_sh"] = rete_images(S)
    hp, mp = _profiles(S)
    hole = (93 * u, 5.6 * u)
    imgs["hour"], imgs["minute"] = hand(S, hp, hole), hand(S, mp)
    imgs["hour_sh"] = silhouette_shadow(imgs["hour"], 2.6, 150)
    imgs["minute_sh"] = silhouette_shadow(imgs["minute"], 2.8, 140)
    imgs["cap"] = cap(S)
    imgs["aod_plate"] = night_plate(S, lines)
    imgs["aod_rete"] = night_rete(imgs["rete"])
    imgs["aod_veil"] = _night_light(S)
    imgs["aod_limb"] = night_limb(S, imgs["scale"])
    imgs["hour_aod"] = night_hand(imgs["hour"], lo=80, hi=222)
    imgs["minute_aod"] = night_hand(imgs["minute"], lo=80, hi=222)
    imgs["cap_aod"] = night_hand(imgs["cap"], lo=40, hi=170, halo=0)

    def turning(res, dx=0, dy=0):
        return shadow_part(res, S, ROT, dx, dy)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    configs, strings = theme_config(THEMES, label="Metal")
    sec_len, sec_tail = S * 0.385, S * 0.1
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("plate", S), 0),
            tinted(full_image("patina", S), 1),
            turning("rete_sh", 7, 9),
            tinted(turning("rete"), 2),
            tinted(full_image("limb", S), 3),
            full_image("scale", S),
            shadow_part("hour_sh", S, hour_expr, 4, 5),
            rotating("hour", S, hour_expr),
            shadow_part("minute_sh", S, min_expr, 5, 7),
            rotating("minute", S, min_expr),
            shadow_second(S, sec_len, sec_tail, width=2.0, a=80, dx=5, dy=8),
            # blued steel inside a pale polished edge, so it reads on any of the metals
            second_hand(S, sec_len, sec_tail, "#f4f7ff", width=3.8, cw=(6.4 * u, sec_tail - 6 * u)),
            second_hand(S, sec_len - 1, sec_tail - 1, "#1f3f94", width=2.0, cw=(5 * u, sec_tail - 6 * u)),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("aod_plate", S), 0),
            tinted(shadow_part("aod_rete", S, ROT_AOD, 0, 0), 2),
            full_image("aod_veil", S),
            tinted(full_image("aod_limb", S), 3),
            hands(S, "hour_aod", "minute_aod"),
            full_image("cap_aod", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("astrolabe", S, "10:08:32", spec=spec).convert("RGB")
    return spec
