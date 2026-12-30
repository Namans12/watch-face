"""Plume: a feather-marquetry dial. Seven peacock eye feathers fan from one point below the rim,
each built barb by barb (thousands of tapered filaments coloured by where they cross the eye), laid
over one another with soft shadows. The heart of the dial falls into deep shade where slim faceted
gold hands live. Two faint iridescence layers cross-fade with wrist tilt, so the colour slides from
green-gold to blue-violet the way real feathers do."""
from faces.lib import *
from faces.guilloche import facet_hand, metal_cap, shadow, shadow_part, silhouette_shadow, smooth

NAME = "Plume"
CLOCK = "ANALOG"

K = 3
TILT = "clamp([ACCELEROMETER_ANGLE_X], -40, 40)"
# angle from vertical, distance base -> eye, eye radius (fractions of S); drawn in this order
FAN = [(-46, 0.562, 0.063), (46, 0.562, 0.063), (-31.5, 0.705, 0.074), (31.5, 0.705, 0.074),
       (-16, 0.795, 0.080), (16, 0.795, 0.080), (0, 0.845, 0.084)]


def _base(S):
    return S * 0.5, S * 1.065


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


# eye rings from the outside in: (centre shift along the shaft, half length, half width, colour), in eye radii
RINGS = [(0.02, 1.42, 1.36, (38, 112, 70)), (0.08, 1.18, 1.14, (86, 48, 112)), (0.09, 1.07, 1.03, (196, 168, 74)),
         (0.10, 0.93, 0.91, (176, 102, 40)), (0.02, 0.66, 0.70, (10, 170, 158)), (-0.03, 0.55, 0.58, (38, 214, 196)),
         (-0.10, 0.38, 0.45, (22, 40, 128)), (-0.12, 0.25, 0.31, (30, 10, 70))]


def eye_colour(a, b, R):
    """Colour of a point a along / b across the shaft from the eye centre, or None outside the eye."""
    col = None
    for i, (off, la, wb, c) in enumerate(RINGS):
        da, db = (a - off * R) / (la * R), b / (wb * R)
        d = math.hypot(da, db)
        if i >= 6:  # the dark heart is notched from below
            d += max(0.0, 1 - math.hypot((a - (off - la) * R) / (0.24 * R), b / (0.17 * R))) * 0.9
        t = smooth(1.07, 0.93, d)
        if t > 0:
            col = c if col is None else _mix(col, c, t)
            if i == 0:
                col = _mix((44, 96, 52), c, t)
    return col


class Shaft:
    """Quadratic curve from the base to the eye, then straight on; sampled by arc length."""

    def __init__(self, S, ang, dist, extra):
        bx, by = _base(S)
        a = math.radians(ang)
        ex, ey = bx + math.sin(a) * dist * S, by - math.cos(a) * dist * S
        cx, cy = bx + math.sin(a * 0.45) * dist * S * 0.55, by - math.cos(a * 0.45) * dist * S * 0.55
        pts = []
        for i in range(121):
            t = i / 120
            pts.append(((1 - t) ** 2 * bx + 2 * t * (1 - t) * cx + t * t * ex, (1 - t) ** 2 * by + 2 * t * (1 - t) * cy + t * t * ey))
        tx, ty = ex - cx, ey - cy
        n = math.hypot(tx, ty)
        self.t = (tx / n, ty / n)
        for i in range(1, 31):
            u = extra * i / 30
            pts.append((ex + self.t[0] * u, ey + self.t[1] * u))
        self.pts, self.s = pts, [0.0]
        for p, q in zip(pts, pts[1:]):
            self.s.append(self.s[-1] + math.dist(p, q))
        self.eye = (ex, ey)
        self.eye_s = self.s[120]
        self.length = self.s[-1]

    def at(self, s):
        lo, hi = 0, len(self.s) - 1
        while hi - lo > 1:
            m = (lo + hi) // 2
            lo, hi = (m, hi) if self.s[m] <= s else (lo, m)
        p, q = self.pts[lo], self.pts[hi]
        seg = self.s[hi] - self.s[lo] or 1
        u = (s - self.s[lo]) / seg
        return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u), ((q[0] - p[0]) / seg, (q[1] - p[1]) / seg)


def barb(start, heading, length, curl, n=11):
    """Points of one filament; heading in radians (screen coords), curl bends it over its length."""
    x, y = start
    pts = [(x, y)]
    step = length / n
    for i in range(n):
        h = heading + curl * (i + 0.5) / n
        x += math.cos(h) * step
        y += math.sin(h) * step
        pts.append((x, y))
    return pts


def feather(S, ang, dist, rad, seed):
    """One eye feather as (rgba, sheen_a, sheen_b), all S x S."""
    rnd = random.Random(seed)
    R = rad * S
    sh = Shaft(S, ang, dist, R * 0.9)
    ex, ey = sh.eye
    tx, ty = sh.t
    nx, ny = -ty, tx
    N = S * K
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ga = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    gb = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    da, db_ = ImageDraw.Draw(ga), ImageDraw.Draw(gb)
    ux = S / 438

    def stroke(dr, p, q, col, alpha, w):
        dr.line([p[0] * K, p[1] * K, q[0] * K, q[1] * K], fill=(int(min(255, col[0])), int(min(255, col[1])), int(min(255, col[2])), int(alpha)),
                width=max(1, round(w * K * ux)))

    def local(x, y):
        return (x - ex) * tx + (y - ey) * ty, (x - ex) * nx + (y - ey) * ny

    # loose herl below the eye: sparse, long, green-bronze
    s = sh.length * 0.16
    herl_top = sh.eye_s - 1.25 * R
    while s < herl_top:
        p, t = sh.at(s)
        base = math.atan2(t[1], t[0])
        for side in (-1, 1):
            u = s / herl_top
            L = R * (0.55 + 0.85 * u) * rnd.uniform(0.6, 1.25)
            pts = barb(p, base + side * math.radians(rnd.uniform(34, 52)), L, -side * rnd.uniform(0.15, 0.6))
            c = _mix((34, 92, 56), (128, 98, 40), rnd.random() ** 1.6)
            if rnd.random() < 0.18:
                c = (30, 118, 104)
            br = rnd.uniform(0.55, 1.15) * (0.55 + 0.55 * u) * (1.12 if side * nx < 0 else 0.86)
            for i, (a_, b_) in enumerate(zip(pts, pts[1:])):
                f = i / 10
                stroke(d, a_, b_, [v * br * (0.75 + 0.5 * f) for v in c], 235 * (1 - f * 0.55), 1.15 * (1 - f * 0.6))
                if rnd.random() < 0.05:
                    stroke(da, a_, b_, (176, 226, 104), 150, 0.9)
                elif rnd.random() < 0.05:
                    stroke(db_, a_, b_, (62, 190, 205), 150, 0.9)
        s += rnd.uniform(1.7, 2.7) * ux

    # a dark velvet bed under the eye so it reads solid
    for off, la, wb, c in RINGS:
        poly = []
        for i in range(48):
            q = i / 48 * math.tau
            a_, b_ = off * R + math.cos(q) * la * R * 0.93, math.sin(q) * wb * R * 0.93
            poly.append(((ex + tx * a_ + nx * b_) * K, (ey + ty * a_ + ny * b_) * K))
        d.polygon(poly, fill=tuple(int(v * 0.55) for v in c) + (240,))

    # dense barbs of the eye: each ends on a rounded outline
    OA, OB, OO = 1.78 * R, 1.56 * R, 0.0
    s = sh.eye_s - 2.05 * R
    while s < sh.eye_s + OA - 0.5:
        p, t = sh.at(s)
        base = math.atan2(t[1], t[0])
        along = s - sh.eye_s
        rise = max(0.0, min(1.0, (along + 2.05 * R) / (3.6 * R)))
        for side in (-1, 1):
            th = math.radians(54 - 34 * rise ** 2 + rnd.uniform(-3, 3))
            ct, st = math.cos(th), math.sin(th)
            A = (ct / OA) ** 2 + (st / OB) ** 2
            B = 2 * (along - OO) * ct / OA ** 2
            C = ((along - OO) / OA) ** 2 - 1
            disc = B * B - 4 * A * C
            L = (-B + math.sqrt(disc)) / (2 * A) if disc > 0 else 0
            if L <= 0 or along < -1.5 * R:
                L = max(L, R * (0.9 + 0.5 * rise))
            L *= rnd.uniform(0.9, 1.08) if rnd.random() > 0.07 else rnd.uniform(1.12, 1.35)
            curl = -side * rnd.uniform(0.05, 0.2)
            pts = barb(p, base + side * th, L, curl, 16)
            br = rnd.uniform(0.74, 1.22) * (1.08 if side * nx < 0 else 0.92)
            glint = rnd.random()
            for i, (a_, b_) in enumerate(zip(pts, pts[1:])):
                f = i / 16
                la_, lb_ = local((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2)
                c = eye_colour(la_, lb_, R)
                if c is None:
                    c = _mix((44, 98, 52), (132, 100, 38), max(0.0, min(1.0, f * 1.4 - 0.35 + (glint - 0.5))))
                    alpha, w = 240 * (1 - max(0.0, f - 0.6) * 1.5), 1.25 * (1 - f * 0.55)
                else:
                    alpha, w = 248, 1.2
                v = br * (1 + 0.1 * rnd.uniform(-1, 1))
                stroke(d, a_, b_, [q * v for q in c], alpha, w)
                if glint < 0.3:
                    near = math.hypot(la_ / (1.3 * R), lb_ / (1.3 * R))
                    if near < 1:
                        left = max(0.0, min(1.0, 0.5 - lb_ / R))
                        stroke(da, a_, b_, _mix(c, (214, 255, 130), 0.55), 90 + 150 * left, 1.0)
                elif glint < 0.6:
                    near = math.hypot(la_ / (1.3 * R), lb_ / (1.3 * R))
                    if near < 1:
                        right = max(0.0, min(1.0, 0.5 + lb_ / R))
                        stroke(db_, a_, b_, _mix(c, (120, 110, 255), 0.55), 90 + 150 * right, 1.0)
        s += 0.92 * ux

    # the shaft, tapering away into the eye
    s, end = 0.0, sh.eye_s - 0.95 * R
    prev = sh.at(0)[0]
    while s < end:
        s = min(end, s + 4 * ux)
        p = sh.at(s)[0]
        u = s / end
        w = 3.4 * (1 - u) + 0.8
        stroke(d, prev, p, (104, 82, 40), 255, w)
        stroke(d, (prev[0] - w * 0.2, prev[1]), (p[0] - w * 0.2, p[1]), (206, 178, 108), 230 * (1 - u * 0.6), w * 0.36)
        prev = p
    return tuple(i.resize((S, S), Image.LANCZOS) for i in (im, ga, gb))


def coverts(S):
    """Short bronze-green body feathers that gather the shafts at the foot of the fan."""
    bx, by = _base(S)
    N = S * K
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ux = S / 438
    for j, (ang, dist) in enumerate([(-58, 0.27), (58, 0.27), (-39, 0.29), (39, 0.29), (-20, 0.27), (20, 0.27), (0, 0.255)]):
        rnd = random.Random(90 + j)
        im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        a = math.radians(ang)
        tx, ty = math.sin(a), -math.cos(a)
        head = math.atan2(ty, tx)
        L0 = dist * S
        s = L0 * 0.2
        while s < L0:
            p = (bx + tx * s, by + ty * s)
            u = s / L0
            for side in (-1, 1):
                L = S * 0.078 * math.sin(min(1.0, u * 0.92) * math.pi) ** 0.6 * rnd.uniform(0.85, 1.12) + S * 0.012
                pts = barb(p, head + side * math.radians(46 - 28 * u), L, -side * 0.35, 8)
                c = _mix((26, 84, 66), (150, 108, 46), smooth(0.55, 0.98, u) * rnd.uniform(0.6, 1.0))
                br = rnd.uniform(0.6, 1.2) * (1.12 if side * -ty < 0 else 0.88)
                for i, (q, r) in enumerate(zip(pts, pts[1:])):
                    col = tuple(int(min(255, v * br * (0.7 + 0.09 * i))) for v in c)
                    d.line([q[0] * K, q[1] * K, r[0] * K, r[1] * K], fill=col + (250,), width=max(1, round(1.35 * K * ux * (1 - i / 16))))
            s += 1.25 * ux
        d.line([bx * K, by * K, (bx + tx * L0) * K, (by + ty * L0) * K], fill=(150, 122, 66, 255), width=round(1.3 * K * ux))
        lay = im.resize((S, S), Image.LANCZOS)
        out.alpha_composite(_drop(lay, S, 150))
        out.alpha_composite(lay)
    return out


def _drop(layer, S, alpha):
    a = layer.getchannel("A").point(lambda v: v * alpha // 255)
    moved = Image.new("L", (S, S), 0)
    moved.paste(a, (round(S * 0.012), round(S * 0.018)))
    return tint(moved.filter(ImageFilter.GaussianBlur(S * 0.011)), (0, 0, 0))


def _calm(S):
    """Brightness mask: deep shade around the hands, a gentle fall-off at the rim."""
    c = S / 2
    m = Image.new("L", (S, S))
    px = m.load()
    for y in range(S):
        for x in range(S):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            r = math.hypot(dx, dy * 0.96) / S
            v = 0.34 + 0.66 * smooth(0.13, 0.33, r)
            v *= 1 - 0.38 * smooth(0.43, 0.5, math.hypot(dx, dy) / S)
            px[x, y] = int(255 * v)
    return m


def dial(S, keep_feathers=None):
    base = radial(S, [(0, "#05100e"), (0.6, "#081a17"), (1, "#030807")], cy=S * 0.62, radius=S * 0.66, dither=1.4).convert("RGBA")
    gl_a = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gl_b = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    for i, (ang, dist, rad) in enumerate(FAN):
        f, a, b = feather(S, ang, dist, rad, 11 + i * 7)
        if keep_feathers is not None:
            keep_feathers.append(f)
        base.alpha_composite(_drop(f, S, 190))
        base.alpha_composite(f)
        keep = f.getchannel("A").point(lambda v: 255 - v)
        for glaze, new in ((gl_a, a), (gl_b, b)):  # this feather hides the glints underneath it
            glaze.putalpha(ImageChops.multiply(glaze.getchannel("A"), keep))
            glaze.alpha_composite(new)
    cov = coverts(S)
    base.alpha_composite(cov)
    calm = _calm(S)
    rgb = ImageChops.multiply(base.convert("RGB"), Image.merge("RGB", (calm,) * 3))
    keep = cov.getchannel("A").point(lambda v: 255 - v)
    for glaze in (gl_a, gl_b):
        al = ImageChops.multiply(ImageChops.multiply(glaze.getchannel("A"), keep), calm)
        glaze.putalpha(al)
    return rgb, gl_a, gl_b


GOLD = [(0, "#fff6d4"), (0.5, "#f0d285"), (1, "#ffe9ad")]


def marks(S):
    c = S / 2
    im, d = canvas(S)
    for h in range(12):
        ang = h * 30
        offs = (-S * 0.0095, S * 0.0095) if h == 0 else (0,)
        if h % 3 == 0:
            for o in offs:
                x0, y0 = polar(c + o, c, S * 0.433, ang)
                x1, y1 = polar(c + o, c, S * 0.481, ang)
                d.line([x0 * K, y0 * K, x1 * K, y1 * K], fill=(232, 199, 118, 255), width=round(S * 0.0095 * K))
                ox = -0.9
                d.line([(x0 + ox) * K, (y0 + ox) * K, (x1 + ox) * K, (y1 + ox) * K], fill=(255, 243, 200, 255), width=round(S * 0.0035 * K))
        else:
            x, y = polar(c, c, S * 0.466, ang)
            r = S * 0.0082
            d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=(226, 190, 106, 255))
            d.ellipse([(x - r * 0.75) * K, (y - r * 0.75) * K, (x + r * 0.1) * K, (y + r * 0.1) * K], fill=(255, 241, 196, 255))
    return shadow(down(im, S), 2, 3, 1.6, 230)


def hand(S, L, w, tail):
    """Slim dauphine hand, one polished and one satin flank."""
    seg = [(L, 0.35), (L * 0.2, w * 0.5), (S * 0.035, w * 0.42), (0, w * 0.3), (-tail, w * 0.24)]
    img = facet_hand(S, [seg], GOLD, [(0, "#c59a4a"), (0.6, "#a87d34"), (1, "#bd9246")], edge_lit="#fffbea", edge_dark="#5a4016")
    out = down(img, S)
    # a fine dark keyline so gold never melts into the gold of an eye
    a = out.getchannel("A").filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.6))
    keyed = tint(a.point(lambda v: v * 220 // 255), (14, 9, 2))
    keyed.alpha_composite(out)
    return keyed, seg


# how much of each feather's light stays on the always-on view, in FAN order: the crown brightest
NIGHT = (0.56, 0.56, 0.68, 0.68, 0.84, 0.84, 1.0)


def _night_weight(S, ang, dist, rad):
    """Where the lamp still falls on one feather: the eye, a soft fringe of barbs round it, a breath down the shaft."""
    n = S // 2
    R = rad * S
    sh = Shaft(S, ang, dist, 0)
    (ex, ey), (tx, ty) = sh.eye, sh.t
    bx, by = _base(S)
    m = Image.new("L", (n, n), 0)
    px = m.load()
    for j in range(n):
        for i in range(n):
            x, y = (i + 0.5) * S / n - ex, (j + 0.5) * S / n - ey
            d = math.hypot((x * tx + y * ty) / (1.12 * R), (y * tx - x * ty) / (1.04 * R))
            eye = smooth(1.02, 0.36, d)
            fringe = 0.24 * smooth(1.9, 0.8, d)
            u = math.hypot(x + ex - bx, y + ey - by) / (dist * S)
            stem = 0.34 * smooth(0.3, 0.9, u) * smooth(2.6, 1.0, d)
            px[i, j] = int(255 * min(1.0, max(eye, fringe, stem)))
    m = m.resize((S, S), Image.BICUBIC)
    # the quill and the barbs that hug it, dying away towards the root, so each eye stays a feather
    quill = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(quill)
    steps = 40
    for i in range(steps):
        u = i / steps
        d.line([sh.at(sh.eye_s * u)[0], sh.at(sh.eye_s * (u + 1 / steps))[0]], fill=int(255 * smooth(0.2, 0.75, u)),
               width=round(S * 0.016))
    return ImageChops.lighter(m, quill.filter(ImageFilter.GaussianBlur(S * 0.006)))


def ambient(S, feathers):
    """The same seven feathers, barb for barb, with the lights turned down, and the gold markers."""
    out = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    for (ang, dist, rad), k, f in zip(FAN, NIGHT, feathers):
        w = _night_weight(S, ang, dist, rad).point(lambda v: int(v * k * 0.64))
        lay = ImageChops.multiply(f.convert("RGB"), Image.merge("RGB", (w,) * 3)).convert("RGBA")
        lay.putalpha(f.getchannel("A"))
        out.alpha_composite(lay)
    rgb = out.convert("RGB").point([0 if v < 11 else v for v in range(256)] * 3).convert("RGBA")
    rgb.alpha_composite(_dim(marks(S), 0.68))
    return rgb


def _dim(im, k):
    """The same layer, turned down."""
    out = im.point(lambda v: int(v * k))
    out.putalpha(im.getchannel("A"))
    return out


def build(S):
    feathers = []
    rgb, gl_a, gl_b = dial(S, feathers)
    imgs = {"dial": rgb, "glint_a": gl_a, "glint_b": gl_b, "marks": marks(S)}
    imgs["hour"], _ = hand(S, S * 0.265, S * 0.043, S * 0.055)
    imgs["minute"], _ = hand(S, S * 0.425, S * 0.033, S * 0.07)
    imgs["hour_sh"] = silhouette_shadow(imgs["hour"], 2.8, 190)
    imgs["minute_sh"] = silhouette_shadow(imgs["minute"], 3.0, 175)
    imgs["cap"] = metal_cap(S, S * 0.022, [(0, "#7a5a22"), (0.5, "#dcb868"), (1, "#fff4cc")], rim="#3a2a0e")
    imgs["aod"] = ambient(S, feathers)
    imgs["hour_aod"] = _dim(imgs["hour"], 0.84)
    imgs["minute_aod"] = _dim(imgs["minute"], 0.84)
    imgs["cap_aod"] = _dim(imgs["cap"], 0.72)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"

    def glint(res, sign):
        expr = f"clamp(105 {sign} {TILT} * 7, 0, 255)"
        ease = '<Animation duration="0.2" interpolation="LINEAR"/>'
        return full_image(res, S, f'<Transform target="alpha" value="{xml_escape(expr)}">{ease}</Transform>')

    scene = "\n    ".join([
        group("active", S, [
            full_image("dial", S), glint("glint_a", "-"), glint("glint_b", "+"), full_image("marks", S),
            shadow_part("hour_sh", S, hour_expr, 4, 6), shadow_part("minute_sh", S, min_expr, 6, 9),
            rotating("hour", S, hour_expr), rotating("minute", S, min_expr), full_image("cap", S),
        ], "active"),
        group("ambient", S, [full_image("aod", S), hands(S, "hour_aod", "minute_aod"), full_image("cap_aod", S)], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene}
    import mock_face
    spec["preview"] = mock_face.render("plume", S, "10:08:32", spec=spec).convert("RGB")
    return spec
