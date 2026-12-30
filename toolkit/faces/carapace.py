"""Carapace: stealth armour, black on black. A gunmetal bezel of twelve brushed blocks split by milled
notches at the hours, an engraved minute track, a glowing battery ring in a channel, a dial of
interlocking carbon, nylon and blasted plates held by hex bolts, and a sculpted beetle shell in the
middle. Faceted lumed sword hands and a slim brushed seconds hand move over it, and the satin sheen on
the shell shifts with wrist tilt."""
from faces.lib import *
from faces.guilloche import night_hand

NAME = "Carapace"
CLOCK = "ANALOG"

# ring, wide halo, near halo, seconds hand, shell tint, ring hot core, shell sheen  (#aarrggbb)
THEMES = [
    ("Amber", ["#ffffa51f", "#1cff8a00", "#4cff9a10", "#ffd9ab55", "#ffffffff", "#ffffe0a0", "#fffff0e2"]),
    ("Ice", ["#ff52c8ff", "#1c1f9dff", "#4c36b4ff", "#ffb4e4ff", "#ffcfe0ff", "#ffe2f7ff", "#ffc4ecff"]),
    ("Signal green", ["#ff24e86c", "#1c00e060", "#4c14f06c", "#ff2cf07a", "#ff7fe6b4", "#ffd2ffe2", "#ff6fffd8"]),
]

K = 3
R_BEZEL0, R_TRACK0, R_DIAL = 187.0, 171.0, 158.0   # px at 438
R_RING = 164.5

_LL = math.sqrt(0.50 ** 2 + 0.62 ** 2 + 0.60 ** 2)
LX, LY, LZ = -0.50 / _LL, -0.62 / _LL, 0.60 / _LL          # one light, top left
_HL = math.sqrt(LX * LX + LY * LY + (LZ + 1) ** 2)
HX, HY, HZ = LX / _HL, LY / _HL, (LZ + 1) / _HL

_rnd = random.Random(41)
NOISE = [_rnd.random() - 0.5 for _ in range(1 << 16)]


def _n(i, j):
    return NOISE[(i * 257 + j * 7919) & 0xFFFF]


def _smooth(a, b, x):
    t = 0.0 if x <= a else 1.0 if x >= b else (x - a) / (b - a)
    return t * t * (3 - 2 * t)


def _lit(nx, ny, nz):
    d = nx * LX + ny * LY + nz * LZ
    s = nx * HX + ny * HY + nz * HZ
    return (d if d > 0 else 0.0), (s if s > 0 else 0.0)


# ---------------------------------------------------------------- plate layout (right of centre = mirror)

def _mir(p):
    return [(-x, y) for x, y in reversed(p)]


def _flip(p):
    return [(x, -y) for x, y in reversed(p)]


_UP = [(-30, -175), (-30, -116), (-46, -103), (-62, -103), (-96, -60), (-116, -46), (-132, -46), (-146, -32),
       (-185, -32), (-185, -175)]
_MID = [(-185, -32), (-146, -32), (-132, -46), (-116, -46), (-96, -60), (-78, -30), (-78, 30), (-96, 60),
        (-116, 46), (-132, 46), (-146, 32), (-185, 32)]
_TOP = [(-30, -175), (30, -175), (30, -116), (-30, -116)]
_BED_L = [(-30, -116), (-46, -103), (-62, -103), (-96, -60), (-78, -30), (-78, 30), (-96, 60), (-62, 103), (-46, 103), (-30, 116)]
_BED = _BED_L + [(-x, y) for x, y in reversed(_BED_L)]

PLATES = [  # polygon, material
    (_UP, "carbon"), (_mir(_UP), "carbon"), (_flip(_UP), "carbon"), (_mir(_flip(_UP)), "carbon"),
    (_MID, "blast"), (_mir(_MID), "blast"),
    (_TOP, "blast2"), (_flip(_TOP), "blast2"),
    (_BED, "nylon"),
]
BOLTS = [(-100, -96), (100, -96), (-100, 96), (100, 96), (-134, 0), (134, 0), (0, -138), (0, 138)]


def _labels(S):
    N = S * K
    u = N / 438.0
    c = N / 2
    im = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(im)
    for i, (poly, _) in enumerate(PLATES):
        d.polygon([(c + x * u, c + y * u) for x, y in poly], fill=i + 1)
    return im.tobytes()


def _edges(poly):
    out = []
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        dx, dy = x1 - x0, y1 - y0
        out.append((x0, y0, dx, dy, 1.0 / (dx * dx + dy * dy)))
    return out


def _material(kind, x, y):
    """(albedo, specular weight, shininess) at a point, px at 438 from centre. Pattern is mirrored."""
    ax = abs(x)
    if kind == "carbon":
        T = 7.0
        u, v = (ax + 200) / T, (y + 200) / T
        i, j = int(u), int(v)
        across_h = (i + j) % 4 < 2
        t = (v - j) if across_h else (u - i)             # across the tow
        k = (i + j) % 2                                  # along the tow: each float spans two cells
        along = (k + ((u - i) if across_h else (v - j))) / 2
        cyl = math.sin(math.pi * t) ** 0.55 * (0.62 + 0.38 * math.sin(math.pi * (0.08 + 0.84 * along)))
        fibre = _n(int(t * 11) + (j if across_h else i) * 13, int((u if across_h else v) * 0.45) + 7)
        a = 0.5 + 0.5 * math.sin((x * 0.9 + y * 1.3) / 46.0)   # thread directions catch different light
        base = (0.125 + 0.135 * a) if across_h else (0.070 + 0.085 * (1 - a))
        return base * (0.25 + 0.85 * cyl) + 0.038 * fibre * cyl + 0.012, 0.18 * cyl, 10
    if kind == "nylon":
        T = 3.3
        u, v = (ax + 200) / T, (y + 200) / T
        i, j = int(u), int(v)
        over_h = (i + j) & 1
        t = (v - j) if over_h else (u - i)
        cyl = math.sin(math.pi * t)
        return 0.085 + (0.085 if over_h else 0.045) * cyl + 0.035 * _n(i, j), 0.05, 6
    g = _n(int((x + 219) * 2.2), int((y + 219) * 2.2))
    m = _n(int((x + 219) * 0.8) + 91, int((y + 219) * 0.8))
    base = 0.215 if kind == "blast" else 0.175
    return base + 0.075 * g + 0.025 * m, 0.14, 14


def _plate_pixel(x, y, r, label, edges):
    """One dial pixel: seam, bevelled plate edge or textured plate face."""
    if not label:
        return 0.015, 0.0
    poly, kind = PLATES[label - 1]
    best, ex, ey = 1e9, 0.0, 0.0
    for x0, y0, dx, dy, il in edges[label - 1]:
        t = ((x - x0) * dx + (y - y0) * dy) * il
        t = 0.0 if t < 0 else 1.0 if t > 1 else t
        qx, qy = x0 + dx * t - x, y0 + dy * t - y
        d2 = qx * qx + qy * qy
        if d2 < best:
            best, ex, ey = d2, qx, qy
    d = math.sqrt(best)
    rim = R_DIAL - r
    if rim < d:
        d, ex, ey = rim, x / r, y / r
        L = 1.0
    else:
        L = d or 1.0
    if d < 1.15:
        return 0.008, 0.0
    alb, sw, sh = _material(kind, x, y)
    fall = 1.10 - 0.0011 * (x + y)              # broad light from top left
    fall += 0.20 * math.exp(-(((x + 70) / 80.0) ** 2 + ((y + 88) / 62.0) ** 2))
    if d < 4.6:  # chamfer
        k = 0.80 if d < 3.6 else 0.80 * (4.6 - d)
        nx, ny = ex / L * k, ey / L * k
        nz = math.sqrt(max(0.05, 1 - nx * nx - ny * ny))
        dif, sp = _lit(nx, ny, nz)
        edge_alb = 0.21 + 0.05 * _n(int(x * 3) + 5, int(y * 3))
        return edge_alb * (0.16 + 1.36 * dif) * fall + 0.34 * sp ** 24, 0.0
    dif, sp = LZ, HZ
    v = alb * (0.16 + 1.36 * dif) * fall + sw * sp ** sh * fall * 0.35
    if d < 9:
        v *= 0.86 + 0.14 * (d - 4.6) / 4.4
    return v, 0.0


def _bolt_pixel(x, y, v):
    """Countersunk hex socket bolt laid over a plate value."""
    for bx, by in BOLTS:
        dx, dy = x - bx, y - by
        if abs(dx) > 11 or abs(dy) > 11:
            continue
        r = math.hypot(dx, dy)
        if r > 10:
            return v
        if r > 7.8:                                      # countersink wall: lit on the far side
            k = 0.70
            dif, sp = _lit(-dx / r * k, -dy / r * k, 0.71)
            return 0.20 * (0.12 + 1.3 * dif) + 0.25 * sp ** 20
        if r > 6.8:
            return 0.015
        # hex: distance in hexagon metric
        h = max(abs(dy), abs(dx) * 0.866 + abs(dy) * 0.5)
        if h < 3.3:                                      # socket
            s = (dx + dy) / 6.6
            return 0.025 + 0.14 * _smooth(0.1, 0.9, s)
        if h < 4.1:
            dif, _ = _lit(-dx / r * 0.7, -dy / r * 0.7, 0.71)
            return 0.05 + 0.34 * dif
        k = 0.75 * _smooth(4.4, 6.8, r)
        dif, sp = _lit(dx / r * k, dy / r * k, math.sqrt(1 - k * k))
        return 0.23 * (0.2 + 1.25 * dif) + 0.40 * sp ** 18 + 0.02 * _n(int(r * 6), 3)
    return v


def _bezel_pixel(x, y, r, th):
    """Twelve brushed blocks with chamfers, milled notches at the hours."""
    rx, ry = x / r, y / r                                # radial
    tx, ty = -ry, rx                                     # tangent (clockwise)
    off = ((th + 15) % 30) - 15                          # degrees from the nearest hour
    s = math.radians(off) * r                            # px along the arc from the notch
    a = abs(s)
    block = int(((th % 360) // 30))
    inner, outer = r - R_BEZEL0, 219.0 - r
    brush = (0.55 * _n(int(r * 2.6), block + int(th * 0.45) * 0) + 0.30 * _n(int(r * 1.1), 90 + block)
             + 0.35 * _n(int(r * 2.6), int(th * 1.7) + 300) * 0.6 + 0.25 * _n(int((x + 219) * 3), int((y + 219) * 3)))
    sweep = math.cos(math.radians(th + 45) * 2)          # anisotropic glints at 10:30 and 4:30
    glint = max(0.0, sweep) ** 5
    if a < 2.3:                                          # notch floor
        v = 0.025 + 0.05 * _smooth(0.4, 2.3, s * (1 if (tx * LX + ty * LY) < 0 else -1))
        return v
    nx = ny = 0.0
    if inner < 5.0:
        k = 0.78 * _smooth(5.2, 2.5, inner)
        nx, ny = -rx * k, -ry * k
    elif outer < 6.5:
        k = 0.80 * _smooth(6.8, 1.0, outer)
        nx, ny = rx * k, ry * k
    if a < 6.0:                                          # notch chamfer faces the gap
        k = 0.80 * _smooth(6.2, 4.6, a)
        sg = -1 if s > 0 else 1
        nx += tx * sg * k
        ny += ty * sg * k
    l2 = nx * nx + ny * ny
    if l2 > 0.85:
        f = math.sqrt(0.85 / l2)
        nx, ny, l2 = nx * f, ny * f, 0.85
    dif, sp = _lit(nx, ny, math.sqrt(1 - l2))
    alb = 0.225 + 0.115 * brush
    v = alb * (0.22 + 1.22 * dif) + 0.55 * sp ** 18 + glint * (0.19 + 0.22 * brush)
    v += 0.055 * (-rx * 0.6 - ry * 0.75)                 # the whole ring is lit from top left
    # a shallow milled slot in each block: dark upper wall, lit lower wall
    half = math.radians(8.5) * r
    sa = (15.0 - abs(off)) * math.pi / 180 * r           # distance from the middle of the block
    along = max(0.0, sa - (half - 3.0) * 0.62)
    dist = math.hypot(along, r - 204.5) - 4.2
    if dist < 1.6:
        px_, py_ = tx * (along if off < 0 else -along) + rx * (r - 204.5), ty * (along if off < 0 else -along) + ry * (r - 204.5)
        pl = math.hypot(px_, py_) or 1.0
        facing = (px_ * LX + py_ * LY) / pl
        if dist > 0:                                     # lit lip around the slot
            v *= 1.0 + 0.55 * max(0.0, -facing) * (1 - dist / 1.6)
        elif dist > -1.7:
            v = v * 0.42 + 0.20 * max(0.0, -facing) - 0.05 * max(0.0, facing)
        else:
            v = v * 0.55 + 0.012
    if inner < 1.0 or outer < 0.8:
        v *= 0.35
    elif 7.5 < outer < 8.6:                              # fine scribe line near the lip
        v *= 0.45
    elif 8.6 <= outer < 9.6:
        v *= 1.25
    return v


def _track_pixel(x, y, r, th):
    """Dark minute track with engraved ticks: each groove has a dark side and a lit side."""
    v = 0.068 + 0.030 * _n(int((x + 219) * 2.4), int((y + 219) * 2.4)) - 0.012 * (x + y) / 219
    if r > R_BEZEL0 - 2.0:
        return 0.012
    m = round(th / 6.0)
    off = math.radians(th - m * 6.0) * r
    hour = m % 5 == 0
    if hour:
        lo, hi, w = 173.0, 183.0, 2.1
        if m % 60 == 0:                                  # twin bars at 12
            off = abs(off) - 3.2
            w = 1.7
    else:
        lo, hi, w = 177.0, 183.0, 0.75
    if lo <= r <= hi:
        if abs(off) <= w:
            if hour:
                return 0.76 - 0.12 * off / w - 0.06 * (r - 178) / 5
            return 0.45
        if w < abs(off) <= w + 1.0:
            return 0.018
    elif r > hi and r < hi + 1 and abs(off) <= w:
        return 0.16
    return v


def _channel_pixel(x, y, r, th):
    rx, ry = x / r, y / r
    if r > R_TRACK0 - 2.6:                               # outer wall
        k = 0.72
        dif, sp = _lit(-rx * k, -ry * k, 0.70)
        return 0.17 * (0.15 + 1.35 * dif) + 0.30 * sp ** 20
    if r < R_DIAL + 2.6:                                 # inner wall
        k = 0.72
        dif, sp = _lit(rx * k, ry * k, 0.70)
        return 0.20 * (0.15 + 1.35 * dif) + 0.30 * sp ** 20
    v = 0.022
    if abs(r - R_RING) < 3.0:                            # unlit track
        v = 0.105 if ((th + 3) % 6) > 0.9 else 0.045
        v *= 1 - 0.3 * abs(r - R_RING) / 3
    return v


def _shade_side(S):
    """0 across the middle and the lit side, rising smoothly to 1 at the lower right."""
    n = 110
    m = Image.new("L", (n, n))
    m.putdata([int(255 * _smooth(-0.05, 0.75, ((i + 0.5) / n + (j + 0.5) / n - 1) * 1.414)) for j in range(n) for i in range(n)])
    return m.resize((S, S), Image.BICUBIC)


def base_art(S):
    N = S * K
    u = N / 438.0
    c = N / 2
    lab = _labels(S)
    edges = [_edges(p) for p, _ in PLATES]
    buf = bytearray(N * N)
    for j in range(N):
        y = (j + 0.5 - c) / u
        row = j * N
        for i in range(N):
            x = (i + 0.5 - c) / u
            r = math.sqrt(x * x + y * y)
            if r > 220:
                continue
            if r < R_DIAL:
                v = _plate_pixel(x, y, r, lab[row + i], edges)[0]
                v = _bolt_pixel(x, y, v)
                d = R_DIAL - r
                if d < 9:                                # shadow cast by the channel wall
                    v *= 1 - 0.55 * (1 - d / 9) * max(0.0, -(x + y) / (1.414 * r))
            else:
                th = math.degrees(math.atan2(x, -y)) % 360
                if r >= R_BEZEL0:
                    v = _bezel_pixel(x, y, r, th)
                elif r >= R_TRACK0:
                    v = _track_pixel(x, y, r, th)
                    d = R_BEZEL0 - r
                    if d < 7:
                        v *= 1 - 0.6 * (1 - d / 7) * max(0.0, -(x + y) / (1.414 * r))
                else:
                    v = _channel_pixel(x, y, r, th)
            buf[row + i] = 255 if v >= 1 else 0 if v <= 0 else int(v * 255)
    g = Image.frombytes("L", (N, N), bytes(buf)).resize((S, S), Image.LANCZOS)
    g = ImageChops.add(g, ImageChops.multiply(g.point(lambda v: min(255, int(v * 0.55) + 12)), _shade_side(S)))
    # cool gunmetal cast, one level of dither
    rnd = random.Random(5)
    dn = Image.frombytes("L", (S, S), bytes(rnd.choice((127, 128, 128, 129)) for _ in range(S * S)))
    g = ImageChops.add(g, dn, 1.0, -128)
    return Image.merge("RGB", (g.point(lambda v: int(v * 0.965)), g.point(lambda v: int(v * 0.99)),
                               g.point(lambda v: min(255, int(v * 1.055)))))


# ---------------------------------------------------------------- the beetle

EY0, EY1, EW = -32.0, 101.0, 62.0


def _elytra_w(y):
    t = (y - EY0) / (EY1 - EY0)
    if t < 0 or t > 1:
        return 0.0, t
    if t < 0.38:
        w = EW * (0.91 + 0.09 * math.sin(t / 0.38 * math.pi / 2))
    else:
        w = EW * max(0.0, 1 - ((t - 0.38) / 0.62) ** 2.15) ** 0.56
    dy = y - EY0
    if dy < 9:
        w -= 9 - math.sqrt(max(0.0, 81 - (9 - dy) ** 2))
    return w, t


LEGS = [  # polyline, radii (right side; mirrored)
    ([(34, -52), (63, -57), (72, -77), (78, -84)], [6.0, 4.6, 3.0, 2.0]),
    ([(46, -2), (73, -2), (81, 17), (86, 25)], [6.0, 4.6, 3.0, 2.0]),
    ([(40, 46), (64, 62), (68, 87), (74, 97)], [6.4, 4.8, 3.0, 2.0]),
    ([(9, -88), (17, -102), (29, -106)], [2.2, 1.7, 1.6]),
    ([(29, -106), (35, -106.5)], [3.4, 3.6]),
]


def _limb(ax, y):
    """Height of the legs and antennae at (|x|, y), or -1."""
    best = -1.0
    for pts, rad in LEGS:
        for k in range(len(pts) - 1):
            x0, y0 = pts[k]
            x1, y1 = pts[k + 1]
            dx, dy = x1 - x0, y1 - y0
            t = ((ax - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)
            t = 0.0 if t < 0 else 1.0 if t > 1 else t
            r = rad[k] + (rad[k + 1] - rad[k]) * t
            q = (ax - x0 - dx * t) ** 2 + (y - y0 - dy * t) ** 2
            if q < r * r:
                z = math.sqrt(r * r - q)
                if t < 0.08 or t > 0.92:                 # joint rings
                    z *= 0.86
                best = max(best, z)
    return best


def _shell(x, y):
    """(height, albedo) of the beetle at (x, y) px from centre, or None."""
    ax = abs(x)
    # elytra (wing cases)
    w, t = _elytra_w(y)
    if w > 0 and ax < w:
        q = ax / w
        z = 34.0 * max(0.0, 1 - q ** 2.3) ** 0.55
        if t > 0.34:
            z *= max(0.0, 1 - ((t - 0.34) / 0.66) ** 2.4) ** 0.5
        z += 3.0
        z *= min(1.0, 0.45 + (y - EY0) / 11.0)
        alb = 0.255 + 0.018 * _n(int((x + 219) * 2), int((y + 219) * 2))
        fade = _smooth(0.02, 0.10, t) * (1 - _smooth(0.86, 0.98, t))
        for q0 in (0.23, 0.43, 0.62, 0.79):              # lengthwise engraved ribs
            dq = (q - q0) * w
            if -5 < dq < 5:
                g = math.exp(-(dq / 1.25) ** 2) * fade
                z -= 2.1 * g
                alb *= 1 - 0.48 * g
                z += 0.7 * math.exp(-((dq - 3.0) / 1.7) ** 2) * fade
        if q > 0.91:                                     # side margin lip
            z = 3.0 + 3.0 * math.sin((q - 0.91) / 0.09 * math.pi)
        elif q > 0.885:
            z = min(z, 4.0)
            alb *= 0.45
        if ax < 3.2:                                     # centre seam
            z -= 4.5 * (1 - ax / 3.2)
            if ax < 0.9:
                alb *= 0.2
        sy = y - EY0                                     # scutellum
        if 0 <= sy < 19:
            half = 11.0 * (1 - (sy / 19.0) ** 1.6)
            if ax < half:
                z += 2.2 + 1.6 * min(1.0, (half - ax) / 4)
                alb = 0.29 if ax > 0.7 else 0.11
            elif ax < half + 1.4:
                alb *= 0.25
        return z, alb
    # front plate (pronotum)
    py0, py1 = -73.0, -33.5 + 0.0022 * ax * ax * -1 + 2.0
    if py0 < y < py1:
        t = (y - py0) / 39.0
        hw = 33.0 + 25.0 * max(0.0, t) ** 0.75
        for edge, rr in ((y - py0, 13.0), (py1 - y, 6.0)):
            if edge < rr:
                hw -= rr - math.sqrt(max(0.0, rr * rr - (rr - edge) ** 2))
        if ax < hw:
            q = ax / hw
            z = 25.0 * max(0.0, 1 - q ** 2.4) ** 0.55 * (0.55 + 0.45 * math.sin(min(1.0, max(0.0, t * 0.8 + 0.14)) * math.pi)) + 3.0
            z *= min(1.0, 0.4 + min(y - py0, py1 - y) / 8.0)
            alb = 0.245 + 0.018 * _n(int((x + 219) * 2), int((y + 219) * 2))
            seg = y - (py0 + 26.0 + 7.0 * (q * q))       # curved segment line
            if abs(seg) < 2.6:
                z -= 2.6 * (1 - abs(seg) / 2.6)
                if abs(seg) < 0.9:
                    alb *= 0.3
            if q > 0.86:
                z = min(z, 5.5 + 2.0 * math.sin((q - 0.86) / 0.14 * math.pi))
                if q < 0.885:
                    alb *= 0.4
            fl = (ax - (17.0 + 0.30 * (y - py0))) if -30 < seg < -4 else 9.0
            if abs(fl) < 1.5 and y - py0 > 8:
                z -= 1.5 * (1 - abs(fl) / 1.5)
                alb *= 0.62
            if ax < 1.6 and seg < -3:
                z -= 1.5 * (1 - ax / 1.6)
                alb *= 0.6
            return z, alb
    # eyes and head
    ex, ey = ax - 20.5, y + 76.0
    q = ex * ex / 49.0 + ey * ey / 64.0
    if q < 1:
        return 10.0 + 6.0 * math.sqrt(1 - q), 0.085
    q = (x / 23.0) ** 2 + ((y + 79.0) / 17.0) ** 2
    if q < 1:
        z = 15.0 * math.sqrt(1 - q) + 2
        alb = 0.23
        if abs(y + 80 - 0.012 * x * x) < 0.9 and ax < 17:
            z -= 1.6
            alb = 0.06
        return z, alb
    z = _limb(ax, y)
    if z >= 0:
        return z * 1.1, 0.215
    return None


def beetle_art(S):
    """Greyscale sculpted shell (tinted live) and its alpha."""
    u = S * K / 438.0
    W, H = int(176 * u) + 4, int(220 * u) + 4
    W += W & 1
    ox, oy = -W / 2 / u, -114.0
    Z = [None] * (W * H)
    for j in range(H):
        y = oy + (j + 0.5) / u
        for i in range(W):
            Z[j * W + i] = _shell(ox + (i + 0.5) / u, y)
    lum = bytearray(W * H)
    alpha = bytearray(W * H)
    for j in range(H):
        y = oy + (j + 0.5) / u
        for i in range(W):
            p = Z[j * W + i]
            if p is None:
                continue
            z, alb = p
            x = ox + (i + 0.5) / u
            k = j * W + i
            zl = Z[k - 1] if i else None
            zr = Z[k + 1] if i < W - 1 else None
            zu = Z[k - W] if j else None
            zd = Z[k + W] if j < H - 1 else None
            gx = ((zr[0] if zr else 0.0) - (zl[0] if zl else 0.0)) * u / 2
            gy = ((zd[0] if zd else 0.0) - (zu[0] if zu else 0.0)) * u / 2
            gx = max(-2.4, min(2.4, gx))
            gy = max(-2.4, min(2.4, gy))
            il = 1.0 / math.sqrt(gx * gx + gy * gy + 1)
            nx, ny, nz = -gx * il, -gy * il, il
            dif, sp = _lit(nx, ny, nz)
            rx, ry = 2 * nz * nx, 2 * nz * ny             # reflection
            box = math.exp(-(((rx + 0.55) / 0.34) ** 2 + ((ry + 0.45) / 0.55) ** 2))     # softbox, top left
            strip = math.exp(-((rx - 0.80) / 0.17) ** 2) * _smooth(-0.9, 0.0, -abs(ry))  # strip light, right
            rim = (1 - nz) ** 2 * max(0.0, 0.7 * nx + 0.7 * ny)
            v = alb * (0.20 + 1.00 * dif) + alb * 3.0 * (0.27 * sp ** 8 + 0.13 * box + 0.17 * strip + 0.34 * rim) + 0.55 * sp ** 60 * alb * 4
            if y > -34 and y < -27:                       # shadow under the front plate
                v *= 0.45 + 0.55 * (y + 34) / 7
            elif -66 > y > -74 and z < 14:
                v *= 0.7
            if zl is None or zr is None or zu is None or zd is None:
                v = v * 0.6
            lum[k] = 255 if v >= 1 else 0 if v <= 0 else int(v * 255)
            alpha[k] = 255
    # place on a full canvas at the working scale, then downsample premultiplied
    N = S * K
    g = Image.frombytes("L", (W, H), bytes(lum))
    a = Image.frombytes("L", (W, H), bytes(alpha))
    full = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    full.paste(Image.merge("RGBA", (g, g, g, a)), (round(N / 2 + ox * u), round(N / 2 + oy * u)))
    return full.convert("RGBa").resize((S, S), Image.LANCZOS).convert("RGBA")


def cast(layer, dx, dy, blur, alpha):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    a = layer.getchannel("A").point(lambda v: v * alpha // 255)
    sh.paste((0, 0, 0, 255), (dx, dy), a)
    return sh.filter(ImageFilter.GaussianBlur(blur))


def sheen_art(S, shell):
    """Soft satin streaks that slide over the wing cases with tilt. Kept well inside the outline."""
    u = S * K / 438.0
    c = S * K / 2
    m = Image.new("L", (S * K, S * K), 0)
    d = ImageDraw.Draw(m)

    def streak(cx, cy, rx, ry, v):
        d.ellipse([c + (cx - rx) * u, c + (cy - ry) * u, c + (cx + rx) * u, c + (cy + ry) * u], fill=v)
    streak(-31, 10, 9, 36, 100)
    streak(-31, -3, 4, 18, 175)
    streak(27, 32, 5, 30, 55)
    streak(-19, -52, 11, 7, 110)
    m = m.resize((S, S), Image.LANCZOS).filter(ImageFilter.GaussianBlur(5.5 * S / 438))
    # break it along the engraved ribs so it looks like it lies on the surface
    lum = shell.getchannel("R").point(lambda v: min(255, 40 + v * 3))
    m = ImageChops.multiply(m, lum)
    out = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    out.putalpha(m)
    return out


def bounce_art(S, shell):
    """Light the glowing ring throws back onto the lower right of the shell (tinted like the ring)."""
    a = shell.getchannel("A").point(lambda v: 255 if v > 200 else 0)
    u = S / 438.0
    k = 2 * round(5 * u) + 1
    a = ImageChops.multiply(a, a.filter(ImageFilter.MinFilter(k)).filter(ImageFilter.MaxFilter(k)))  # body only, no legs
    shifted = Image.new("L", a.size, 0)
    shifted.paste(a, (-round(4 * u), -round(4 * u)))
    edge = ImageChops.subtract(a, shifted).filter(ImageFilter.GaussianBlur(1.3 * u))
    edge = ImageChops.multiply(edge, a)
    edge = ImageChops.multiply(edge, shell.getchannel("R").point(lambda v: min(255, 90 + v * 2)))
    out = Image.new("RGBA", a.size, (255, 255, 255, 0))
    out.putalpha(edge.point(lambda v: v * 85 // 255))
    return out


# ---------------------------------------------------------------- hands and hub

def hand(S, length, width, tail, waist=None):
    """Faceted gunmetal sword with a bright lume blade."""
    k = 5
    u = S / 438.0 * k
    c = S * k / 2
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    h = width / 2.0
    if waist is None:
        side = [(h * 0.55, 0), (h * 0.55, -16), (h, -30), (h * 0.80, -length + 20), (0, -length)]
    else:
        side = [(h * 0.42, 0), (h * 0.42, -16), (h * waist, -34), (h, -length + 27), (0, -length)]
    tl = [(h * 0.42, tail), (h * 0.55, 0)]

    def P(pts, s):
        return [(c + s * x * u, c + y * u) for x, y in pts]
    for s, col in ((-1, (168, 173, 184)), (1, (74, 78, 88))):
        d.polygon(P([(0, tail)] + tl + side[1:] + [(0, -length)], s), fill=col + (255,))
    # thin lit and shaded edges
    d.line(P([(0, tail)] + tl + side[1:], -1), fill=(226, 230, 238, 255), width=round(1.1 * u), joint="curve")
    d.line(P([(0, tail)] + tl + side[1:], 1), fill=(140, 145, 156, 255), width=round(0.9 * u), joint="curve")
    lh = h * 0.56
    if waist is None:
        lume = [(lh * 0.75, -27), (lh, -36), (lh * 0.80, -length + 22), (0, -length + 9)]
        frame = [(lh * 0.75 + 1.3, -25.5), (lh + 1.3, -36), (lh * 0.80 + 1.3, -length + 21), (0, -length + 6)]
    else:  # a short broad lume leaf in the head only; the neck stays dark metal
        lume = [(1.6, -length + 50), (lh * 0.7, -length + 40), (lh, -length + 26), (0, -length + 9)]
        frame = [(2.9, -length + 52), (lh * 0.7 + 1.3, -length + 41), (lh + 1.3, -length + 26), (0, -length + 6)]
    d.polygon(P(frame, 1) + P(frame[::-1], -1), fill=(18, 19, 23, 255))
    for s, col in ((-1, (255, 255, 255)), (1, (221, 230, 233))):
        d.polygon(P([(0, -27 if waist is None else -length + 52)] + lume, s), fill=col + (255,))
    im = im.resize((S, S), Image.LANCZOS)
    # a dark keyline, so one hand stands off the other where they cross
    key = Image.new("RGBA", im.size, (6, 7, 9, 0))
    key.putalpha(im.getchannel("A").filter(ImageFilter.MaxFilter(3)).point(lambda v: v * 235 // 255))
    key.alpha_composite(im)
    return key


def hub(S):
    k = 6
    u = S / 438.0 * k
    c = S * k / 2
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for r, v, o in ((12.5, 24, 0), (11.6, 150, -0.5), (11.0, 62, 0.3), (8.6, 100, -0.6), (6.2, 40, 0.4), (5.2, 88, -0.3)):
        d.ellipse([c + (-r + o) * u, c + (-r + o) * u, c + (r + o) * u, c + (r + o) * u], fill=(v, v + 2, v + 9, 255))
    out = im.resize((S, S), Image.LANCZOS)
    sh = cast(out, 3, 4, 3, 190)
    sh.alpha_composite(out)
    return sh


# ---------------------------------------------------------------- always-on

def _night_light(S, lo, hi):
    """A fixed light map over the face: hi towards the upper left, lo towards the lower right."""
    n = 110
    out = []
    for j in range(n):
        y = (j + 0.5) * 438 / n - 219
        for i in range(n):
            x = (i + 0.5) * 438 / n - 219
            out.append(int(255 * (lo + (hi - lo) * _smooth(-95.0, 85.0, -(x + y) / 1.414))))
    m = Image.new("L", (n, n))
    m.putdata(out)
    return m.resize((S, S), Image.BICUBIC)


def night_shell(S, shell, satin):
    """(the sculpted shell with the lights down, its satin highlight). Both grey, tinted live."""
    u = S / 438.0
    v = shell.getchannel("R").point([min(255, int(255 * (x / 255) ** 1.3 * 0.90) + 7) for x in range(256)])
    v = ImageChops.multiply(v, _night_light(S, 0.42, 1.0))
    out = Image.merge("RGB", [v] * 3).convert("RGBA")
    out.putalpha(shell.getchannel("A"))
    hl = satin.copy()
    hl.putalpha(satin.getchannel("A").filter(ImageFilter.GaussianBlur(1.0 * u)).point(lambda x: x * 100 // 255))
    return out, hl


def night_metal(S, base, shell):
    """The engraved hour ticks, and the upper-left bezel blocks as a faint brushed sheen."""
    g = base.convert("RGB")
    u = S * 4 / 438.0
    c = S * 2
    m = Image.new("L", (S * 4, S * 4), 0)
    d = ImageDraw.Draw(m)
    for h in range(12):
        x0, y0 = polar(0, 0, 172.6, h * 30)
        x1, y1 = polar(0, 0, 183.4, h * 30)
        d.line([c + x0 * u, c + y0 * u, c + x1 * u, c + y1 * u], fill=255, width=round((9.6 if h == 0 else 4.6) * u))
    ticks = m.resize((S, S), Image.LANCZOS)
    ring = Image.new("L", (S * 4, S * 4), 0)
    d = ImageDraw.Draw(ring)
    d.ellipse([0, 0, S * 4, S * 4], fill=255)
    d.ellipse([c - R_BEZEL0 * u] * 2 + [c + R_BEZEL0 * u] * 2, fill=0)
    n = 110
    lamp = Image.new("L", (n, n))
    lamp.putdata([int(255 * 0.28 * max(0.0, -(i + j + 1 - n) / (1.414 * max(1.0, math.hypot(i + 0.5 - n / 2, j + 0.5 - n / 2)))) ** 3)
                  for j in range(n) for i in range(n)])
    weight = ImageChops.multiply(ring.resize((S, S), Image.LANCZOS), lamp.resize((S, S), Image.BICUBIC))
    weight = ImageChops.lighter(weight, ticks.point(lambda v: v * 190 // 255))
    return ImageChops.multiply(g, Image.merge("RGB", [weight] * 3))


# ---------------------------------------------------------------- scene

def _configs():
    strings = {"themeColor_label": "Colour"}
    opts = []
    for i, (nm, cols) in enumerate(THEMES):
        strings[f"themeColor_{i}"] = nm
        opts.append(f'<ColorOption id="{i}" displayName="themeColor_{i}" colors="{" ".join(cols)}"/>')
    return ('<ColorConfiguration id="themeColor" defaultValue="0" displayName="themeColor_label" screenReaderText="themeColor_label">'
            + "".join(opts) + "</ColorConfiguration>"), strings


def _tinted(xml, i):
    return xml.replace("<PartImage ", f'<PartImage tintColor="{cfg(i)}" ', 1)


def battery_ring(S):
    c = round(S / 2)
    d = 2 * round(R_RING * S / 438)
    out = []
    for colour, th in ((cfg(1), 17), (cfg(2), 10), (cfg(0), 6), (cfg(5), 2)):
        out.append(f'<PartDraw x="0" y="0" width="{S}" height="{S}">'
                   f'<Arc centerX="{c}" centerY="{c}" width="{d}" height="{d}" startAngle="0" endAngle="0">'
                   f'<Transform target="endAngle" value="clamp([BATTERY_PERCENT], 0, 100) * 3.6"/>'
                   f'<Stroke color="{colour}" thickness="{th * S / 438:g}" cap="ROUND"/></Arc></PartDraw>')
    return "".join(out)


def seconds_hand(S, shadow_only=False):
    u = S / 438.0
    c = round(S / 2)
    col = "#66000000" if shadow_only else cfg(3)
    tip, tail, wy = round(c - 172 * u), round(c + 46 * u), round(c + 36 * u)
    rr = round(8 * u)
    parts = (f'<Line startX="{c}" startY="{round(c + 28 * u)}" endX="{c}" endY="{tip}"><Stroke color="{col}" thickness="{2.6 * u:g}" cap="ROUND"/></Line>'
             f'<Line startX="{c}" startY="{c}" endX="{c}" endY="{round(c - 56 * u)}"><Stroke color="{col}" thickness="{3.8 * u:g}" cap="ROUND"/></Line>'
             f'<Ellipse x="{c - rr}" y="{wy - rr + 3}" width="{2 * rr}" height="{2 * rr}"><Stroke color="{col}" thickness="{4 * u:g}"/></Ellipse>'
             f'<Line startX="{c}" startY="{c}" endX="{c}" endY="{round(c + 29 * u)}"><Stroke color="{col}" thickness="{3.8 * u:g}" cap="BUTT"/></Line>')
    if not shadow_only:
        parts += (f'<Line startX="{c - 1}" startY="{round(c - 14 * u)}" endX="{c - 1}" endY="{tip + 4}"><Stroke color="#70ffffff" thickness="{0.9 * u:g}" cap="ROUND"/></Line>'
                  f'<Ellipse x="{c - round(6 * u)}" y="{c - round(6 * u)}" width="{2 * round(6 * u)}" height="{2 * round(6 * u)}"><Fill color="{col}"/></Ellipse>'
                  f'<Ellipse x="{c - 2}" y="{c - 2}" width="4" height="4"><Fill color="#ff14151a"/></Ellipse>')
    dx, dy = (round(5 * u), round(8 * u)) if shadow_only else (0, 0)
    return f'<PartDraw x="{dx}" y="{dy}" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}{parts}</PartDraw>'


def build(S):
    u = S / 438.0
    shell = beetle_art(S)
    base = base_art(S).convert("RGBA")
    base.alpha_composite(cast(shell, round(9 * u), round(13 * u), 7 * u, 215))
    base.alpha_composite(cast(shell, round(2 * u), round(3 * u), 2 * u, 210))
    imgs = {"base": base.convert("RGB"), "shell": shell, "sheen": sheen_art(S, shell), "bounce": bounce_art(S, shell), "hub": hub(S),
            }
    imgs["hour"] = hand(S, 112, 25, 24, waist=0.50)
    imgs["minute"] = hand(S, 168, 15, 28)
    imgs["hour_sh"] = cast(imgs["hour"], 0, 0, 3.0 * u, 185)
    imgs["minute_sh"] = cast(imgs["minute"], 0, 0, 3.4 * u, 170)
    imgs["aod"] = night_metal(S, imgs["base"], shell)
    imgs["aod_shell"], imgs["aod_satin"] = night_shell(S, shell, imgs["sheen"])
    imgs["hour_aod"] = night_hand(imgs["hour"], lo=56, hi=228)
    imgs["minute_aod"] = night_hand(imgs["minute"], lo=56, hi=228)
    imgs["hub_aod"] = night_hand(imgs["hub"], lo=30, hi=150, halo=0)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"

    def hand_part(res, expr, dx=0, dy=0):
        return part_image(res, dx, dy, S, S, inner=f'<Transform target="angle" value="{xml_escape(expr)}"/>')

    tilt_x = xml_escape("0.16 * clamp([ACCELEROMETER_ANGLE_X], -40, 40)")
    tilt_y = xml_escape("0.22 * clamp([ACCELEROMETER_ANGLE_Y], -40, 40)")
    sheen = (f'<Group name="sheen" x="0" y="0" width="{S}" height="{S}"><Gyro x="{tilt_x}" y="{tilt_y}"/>'
             f'{_tinted(full_image("sheen", S), 6)}</Group>')

    configs, strings = _configs()
    scene = "\n    ".join([
        group("active", S, [
            full_image("base", S),
            battery_ring(S),
            _tinted(full_image("shell", S), 4),
            _tinted(full_image("bounce", S), 0),
            sheen,
            hand_part("hour_sh", hour_expr, round(5 * u), round(7 * u)),
            hand_part("hour", hour_expr),
            hand_part("minute_sh", min_expr, round(7 * u), round(10 * u)),
            hand_part("minute", min_expr),
            full_image("hub", S),
            seconds_hand(S, True),
            seconds_hand(S),
        ], "active"),
        group("ambient", S, [
            full_image("aod", S),
            _tinted(full_image("aod_shell", S), 4),
            _tinted(full_image("aod_satin", S), 6),
            _tinted(part_image("bounce", 0, 0, S, S, alpha=120), 0),  # the ring colour, faint on the lower right
            hands(S, "hour_aod", "minute_aod"),
            full_image("hub_aod", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("carapace", S, "10:08:32", spec=spec).convert("RGB")
    return spec
