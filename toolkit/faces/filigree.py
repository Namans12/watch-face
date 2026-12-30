"""Filigree: a bronze dive watch with a ring of fine branching wirework between its applied markers.
A brushed, coin-edged bezel with engraved minute ticks runs to the edge of the screen; inside it a
glossy black step, a matte black dial, a lume battery arc over a segmented track, twelve faceted
markers, skeleton sword hands and a lozenge-tipped seconds hand. The filigree is one motif computed
twelve times round the centre; its lume nodes breathe slowly. The middle stays empty but for the date.
Bronze and mint, steel and ice, or rose gold and amber."""
from faces.lib import *
from faces.guilloche import silhouette_shadow, tinted, shadow_part, night_hand

NAME = "Filigree"
CLOCK = "ANALOG"

# metal tint, lume (lines, arc), pale lume (fills, date), arc halo near, arc halo far, dim track, arc core
THEMES = [
    ("Bronze and mint", ["#ffe6c79a", "#ff7fe2ab", "#ffdafbe4", "#507fe2ab", "#207fe2ab", "#a04f9a73", "#90dafbe4"]),
    ("Steel and ice", ["#ffe0e6ee", "#ff6ec6ff", "#ffdcf1ff", "#506ec6ff", "#206ec6ff", "#a0427a9e", "#90dcf1ff"]),
    ("Rose gold and amber", ["#fff5bda6", "#ffffac45", "#ffffe9c4", "#50ffac45", "#20ffac45", "#a0a06c30", "#90ffe9c4"]),
]

K = 4
LIGHT = (-0.62, -0.78)          # towards the light, screen coordinates (upper left)

# radii as fractions of S / 2
BEZEL_IN = 0.853                # inner edge of the bronze
ARC_R = 0.778                   # battery arc
MARK_OUT = 0.732
NODE_R = 0.624                  # where the filigree strands cross
ARC_START, ARC_SPAN = 212, 296  # the gap is centred on six o'clock


def _rot(S, a, u, r):
    """(tangential u, radial r) at dial angle a degrees -> screen point."""
    t = math.radians(a)
    return (S / 2 + r * math.sin(t) + u * math.cos(t), S / 2 - r * math.cos(t) + u * math.sin(t))


def _k(pts, k=K):
    return [(x * k, y * k) for x, y in pts]


def _E(cx, cy, r, k=K):
    return [(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k]


def _noise(N, cell, seed):
    n = max(2, int(N / cell) + 3)
    small = Image.frombytes("L", (n, n), random.Random(seed).randbytes(n * n))
    return small.resize((round(n * cell), round(n * cell)), Image.BICUBIC).crop((0, 0, N, N))


def _grain(im, amount, cell, seed):
    """Add zero-mean noise of +-amount levels to the colour channels of an RGBA image."""
    lay = _noise(im.width, cell, seed).point(lambda v: int(128 + (v - 128) * amount / 128))
    out = ImageChops.add(im.convert("RGB"), Image.merge("RGB", [lay] * 3), 1, -128)
    out.putalpha(im.getchannel("A"))
    return out


def _grey(v, a=255):
    g = max(0, min(255, int(v)))
    return (g, g, g, a)


def _black(mask):
    im = Image.new("RGBA", mask.size, (0, 0, 0, 0))
    im.putalpha(mask)
    return im


def _white(mask):
    im = Image.new("RGBA", mask.size, (255, 255, 255, 0))
    im.putalpha(mask)
    return im


def _annulus(N, r0, r1, k):
    m = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(m)
    c = N / 2
    d.ellipse([c - r1 * k, c - r1 * k, c + r1 * k, c + r1 * k], fill=255)
    if r0:
        d.ellipse([c - r0 * k, c - r0 * k, c + r0 * k, c + r0 * k], fill=0)
    return m


# ---------------------------------------------------------------- bezel

def bezel(S):
    """Greyscale brushed bezel with a knurled coin edge and engraved minute ticks (tinted live)."""
    k = 3
    N = S * k
    R = S / 2
    c = R
    r_in = R * BEZEL_IN
    r_face = R - 3.4

    # broad circular-brush reflections
    base = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(base)
    for i in range(720):
        a = i / 2
        t = math.radians(a + 40)  # 0 at about 10:40, the key light
        v = 172 + 22 * math.cos(t) + 34 * math.cos(2 * t) + 7 * math.cos(5 * t + 1.3) + 5 * math.cos(11 * t)
        d.pieslice(_E(c, c, R + 1, k), a - 90, a - 89.2, fill=int(v))
    base = base.filter(ImageFilter.GaussianBlur(2))
    # fine streaks running round the ring
    streak = Image.new("L", (N, N), 128)
    d = ImageDraw.Draw(streak)
    rnd = random.Random(41)
    for _ in range(5200):
        r = rnd.uniform(r_in - 1, R)
        a = rnd.uniform(0, 360)
        d.arc(_E(c, c, r, k), a, a + rnd.uniform(6, 45), fill=128 + rnd.randint(-30, 30), width=rnd.choice((1, 1, 2, 3)))
    g = ImageChops.add(base, streak, 1, -128)
    g = ImageChops.add(g, _noise(N, 2.4, 42).point(lambda v: int(128 + (v - 128) * 0.11)), 1, -128)
    img = Image.merge("RGBA", [g, g, g, _annulus(N, r_in, r_face, k)])

    # coin edge: separate rounded teeth, each lit on the side that faces the light
    d = ImageDraw.Draw(img)
    teeth = 132
    d.ellipse(_E(c, c, r_face, k), outline=_grey(52), width=2 * k)
    for i in range(teeth):
        a = i * 360 / teeth
        h = 360 / teeth * 0.40
        lam = math.cos(math.radians(a + 40))
        for a0, a1, dv in ((a - h, a, 34), (a, a + h, -38)):
            side = dv if math.sin(math.radians(a + 40)) < 0 else -dv
            pts = [polar(c, c, r_face - 0.6, a0), polar(c, c, R + 0.3, a0 * 0.8 + a1 * 0.2),
                   polar(c, c, R + 0.3, a0 * 0.2 + a1 * 0.8), polar(c, c, r_face - 0.6, a1)]
            d.polygon(_k(pts, k), fill=_grey(150 + 62 * lam + side))

    # chamfers: the outer one faces out, the inner one faces in
    def chamfer(r, w, inward, gain):
        for i in range(360):
            lam = math.cos(math.radians(i + 40)) * (-1 if inward else 1)
            v = 158 + gain * lam
            d.arc(_E(c, c, r, k), i - 90, i - 88.6, fill=_grey(v), width=round(w * k))
    chamfer(r_face, 2.0, False, 88)
    chamfer(r_face - 2.2, 0.8, True, 70)
    chamfer(r_in + 2.8, 2.8, True, 90)
    chamfer(r_in + 3.6, 0.8, False, 55)

    # engraved ticks: a lit far wall below right, then the dark cut
    cut = Image.new("L", (N, N), 0)
    cd = ImageDraw.Draw(cut)
    top = r_face - 4.4
    for i in range(240):
        a = i * 1.5
        if i % 20 == 0:
            length, w = 16.0, 4.6
        elif i % 4 == 0:
            length, w = 11.5, 1.8
        else:
            length, w = 6.0, 1.3
        s = S / 438
        pts = [_rot(S, a, -w * s / 2, top), _rot(S, a, w * s / 2, top),
               _rot(S, a, w * s / 2, top - length * s), _rot(S, a, -w * s / 2, top - length * s)]
        cd.polygon(_k(pts, k), fill=255)
    lit = ImageChops.offset(cut, 2, 3)
    img.paste(_grey(248), (0, 0), lit.point(lambda v: v * 200 // 255))
    img.paste(_grey(62), (0, 0), cut)
    deep = ImageChops.subtract(cut, ImageChops.offset(cut, 2, 2))
    img.paste(_grey(34), (0, 0), deep)
    return img.resize((S, S), Image.LANCZOS)


# ---------------------------------------------------------------- step and dial

def dial(S):
    """Glossy black inner step and the matte black dial (not tinted)."""
    k = 3
    N = S * k
    R = S / 2
    c = R
    r_step_out = R * BEZEL_IN + 1.5
    r_dial = R * 0.806
    img = Image.new("RGBA", (N, N), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    d.ellipse(_E(c, c, r_step_out, k), fill=(9, 10, 11, 255))

    def sheen(r, w, peak, spread, at, blur):
        lay = Image.new("L", (N, N), 0)
        ld = ImageDraw.Draw(lay)
        for i in range(0, 360, 2):
            dist = abs((i - at + 180) % 360 - 180)
            v = peak * math.exp(-(dist / spread) ** 2)
            ld.arc(_E(c, c, r, k), i - 90, i - 87.5, fill=int(v), width=max(1, round(w * k)))
        lay = lay.filter(ImageFilter.GaussianBlur(blur * k))
        img.paste((222, 232, 232, 255), (0, 0), lay)

    sheen(r_step_out - 4.5, 3.2, 74, 55, 320, 1.0)
    sheen(r_step_out - 4.5, 3.2, 52, 45, 140, 1.0)
    sheen(r_step_out - 2.0, 1.0, 34, 120, 140, 0.3)
    sheen(r_dial + 3.0, 1.3, 108, 75, 145, 0.35)
    sheen(r_dial + 3.0, 1.3, 46, 60, 320, 0.35)

    # dial: matte, a whisper of light from the upper left
    face = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    grad = Image.linear_gradient("L").resize((N * 2, N * 2)).rotate(-38, resample=Image.BICUBIC).crop(
        (N // 2, N // 2, N // 2 + N, N // 2 + N))
    face.paste(Image.composite(Image.new("RGBA", (N, N), (17, 18, 19, 255)), Image.new("RGBA", (N, N), (33, 34, 34, 255)), grad),
               (0, 0), _annulus(N, 0, r_dial, k))
    img.alpha_composite(face)
    d.ellipse(_E(c, c, r_dial + 1.2, k), outline=(3, 3, 3, 255), width=round(1.6 * k))
    # the step's shadow on the dial
    hole = _annulus(N, 0, r_dial, k)
    sh = ImageChops.subtract(hole, ImageChops.offset(hole, 4 * k, 5 * k)).filter(ImageFilter.GaussianBlur(3.5 * k))
    sh = ImageChops.multiply(sh, hole).point(lambda v: v * 190 // 255)
    img.alpha_composite(_black(sh))
    img = _grain(img, 5, 1.6, 5)
    out = img.resize((S, S), Image.LANCZOS)
    out.putalpha(_annulus(S * 2, 0, r_step_out, 2).resize((S, S), Image.LANCZOS))
    return out


# ---------------------------------------------------------------- filigree

def _bez(p0, p1, p2, p3, n=28):
    return [tuple((1 - t) ** 3 * p0[i] + 3 * (1 - t) ** 2 * t * p1[i] + 3 * (1 - t) * t * t * p2[i] + t ** 3 * p3[i]
                  for i in range(2)) for t in (j / n for j in range(n + 1))]


def filigree(S):
    """One motif, twelve times. Returns (metal wire, lume wire, wire shadow, node glow)."""
    s = S / 438
    r0 = NODE_R * S / 2
    N = S * K
    metal = Image.new("L", (N, N), 0)
    lume = Image.new("L", (N, N), 0)
    node = Image.new("L", (N, N), 0)
    md, ld, nd = ImageDraw.Draw(metal), ImageDraw.Draw(lume), ImageDraw.Draw(node)

    def wire(d, pts, w):
        P = _k(pts)
        d.line(P, fill=255, width=max(1, round(w * s * K)), joint="curve")
        r = w * s * K / 2 - 0.6
        for x, y in (P[0], P[-1]):
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)

    def local(a0, pts):
        """(u, dr) design pixels about a node at dial angle a0, wrapped round the dial."""
        return [polar(S / 2, S / 2, r0 + dr * s, a0 + math.degrees(u * s / r0)) for u, dr in pts]

    # the woven strands: two bronze and two lume sine waves crossing at every node
    for d, amp, w in ((md, 10.5, 1.45), (md, -10.5, 1.45), (ld, 5.0, 1.65), (ld, -5.0, 1.65)):
        pts = [polar(S / 2, S / 2, r0 + amp * s * math.sin(math.pi * (a / 4 - 15) / 30), a / 4) for a in range(1441)]
        d.line(_k(pts), fill=255, width=round(w * s * K), joint="curve")

    for i in range(12):
        a0 = 15 + 30 * i
        for side in (-1, 1):
            def L(pts):
                return local(a0, [(side * u, v) for u, v in pts])
            long_is_lume = (side < 0) == (i % 2 == 0)
            a_, b_ = (ld, md) if long_is_lume else (md, ld)
            # sweeping outer tendril and the twig it throws off
            wire(a_, L(_bez((0, 0), (7.5, 11), (16, 11), (24.5, 22.5))), 1.65)
            wire(b_, L(_bez((12.6, 10.6), (16, 13), (17.5, 17), (17.8, 23))), 1.25)
            # inner fork with a detached dash above it
            wire(ld, L(_bez((0, 0), (4.6, 4), (7.2, 9), (7.8, 16))), 1.5)
        dot_lume = i % 2 == 1
        stem = local(a0, [(0, 0), (0, -10)])
        wire(ld if dot_lume else md, stem, 1.2)
        x, y = local(a0, [(0, -13)])[0]
        md.ellipse(_E(x, y, 3.6 * s), fill=255)
        (ld if dot_lume else md).ellipse(_E(x, y, 2.3 * s), fill=255)
        if dot_lume:
            md.ellipse(_E(x, y, 3.6 * s), fill=0)
            ld.ellipse(_E(x, y, 3.5 * s), fill=255)
            nd.ellipse(_E(x, y, 4.6 * s), fill=255)
        nx, ny = local(a0, [(0, 0)])[0]
        ld.ellipse(_E(nx, ny, 1.7 * s), fill=255)
        nd.ellipse(_E(nx, ny, 2.6 * s), fill=150)

    metal, lume, node = (down(m, S) for m in (metal, lume, node))
    # thin wire has a bright upper-left side and a dim lower-right side
    hi = ImageChops.subtract(metal, ImageChops.offset(metal, 1, 1))
    mimg = Image.new("RGBA", (S, S), (156, 156, 156, 0))
    mimg.paste((236, 236, 236, 0), (0, 0), hi)
    mimg.putalpha(metal)
    halo = lume.filter(ImageFilter.GaussianBlur(2.2 * s)).point(lambda v: min(255, int(v * 0.9)))
    limg = _white(ImageChops.lighter(lume.point(lambda v: v * 228 // 255), halo.point(lambda v: v * 150 // 255)))
    both = ImageChops.lighter(metal, lume)
    shimg = _black(ImageChops.offset(both, 2, 2).filter(ImageFilter.GaussianBlur(1.0)).point(lambda v: v * 210 // 255))
    bloom = node.filter(ImageFilter.GaussianBlur(4.5 * s)).point(lambda v: min(255, int(v * 3.0)))
    core = node.filter(ImageFilter.GaussianBlur(1.0 * s)).point(lambda v: v * 120 // 255)
    nimg = _white(ImageChops.lighter(bloom.point(lambda v: v * 190 // 255), core))
    return mimg, limg, shimg, nimg


# ---------------------------------------------------------------- applied metal

def _inset(poly, d):
    """Offset a convex clockwise (on screen) polygon inwards by d."""
    n = len(poly)
    lines = []
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        ex, ey = x1 - x0, y1 - y0
        ln = math.hypot(ex, ey)
        nx, ny = -ey / ln, ex / ln
        lines.append((x0 + nx * d, y0 + ny * d, ex, ey))
    out = []
    for i in range(n):
        px, py, ax, ay = lines[i - 1]
        qx, qy, bx, by = lines[i]
        den = ax * by - ay * bx
        t = ((qx - px) * by - (qy - py) * bx) / den
        out.append((px + ax * t, py + ay * t))
    return out


def _lambert(p0, p1):
    ex, ey = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(ex, ey) or 1
    return (ey * LIGHT[0] - ex * LIGHT[1]) / ln  # outward normal of a clockwise polygon . light


def applied(metal, lume, S, outline, bevel, frame):
    """A faceted bezel-set marker: sloped outer facets, a flat rim and a recessed lume plot."""
    md, ld = ImageDraw.Draw(metal), ImageDraw.Draw(lume)
    inner = _inset(outline, bevel)
    md.polygon(_k(outline), fill=_grey(168))
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        lam = _lambert(outline[i], outline[j])
        md.polygon(_k([outline[i], outline[j], inner[j], inner[i]]), fill=_grey(166 + 92 * lam))
    md.polygon(_k(inner), fill=_grey(216))
    for i in range(n):
        md.line(_k([outline[i], inner[i]]), fill=_grey(232, 200), width=2)
    plot = _inset(outline, frame)
    md.polygon(_k(plot), fill=_grey(70))
    # wall of the recess: the side nearest the light is in shade, the far side catches it
    for i in range(n):
        j = (i + 1) % n
        lam = _lambert(plot[i], plot[j])
        md.line(_k([plot[i], plot[j]]), fill=_grey(150 - 100 * lam), width=round(1.1 * K))
    fill = _inset(plot, 0.7 * S / 438)
    ld.polygon(_k(fill), fill=(226, 226, 226, 255))
    ld.polygon(_k(_inset(fill, 0.8 * S / 438)), fill=(250, 250, 250, 255))


def markers(S):
    """Returns (metal, lume, lume spill, shadow)."""
    s = S / 438
    R1 = MARK_OUT * S / 2
    N = S * K
    metal = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    lume = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    for h in range(12):
        a = h * 30

        def shape(pts):
            return [_rot(S, a, u * s, R1 + v * s) for u, v in pts]
        if h == 0:
            for side in (-1, 1):
                pts = [(side * 15.5, 3), (side * 0.3, 3), (side * 0.3, -52), (side * 10.6, -41)]
                if side > 0:
                    pts = pts[::-1]
                applied(metal, lume, S, shape(pts), 2.0 * s, 3.1 * s)
        elif h % 3 == 0:
            applied(metal, lume, S, shape([(-9.8, 2), (9.8, 2), (7.2, -40), (0, -48), (-7.2, -40)]), 2.8 * s, 3.9 * s)
        else:
            applied(metal, lume, S, shape([(-7.6, 1), (7.6, 1), (6.6, -38), (0, -44.5), (-6.6, -38)]), 2.4 * s, 3.3 * s)
    metal = _grain(metal, 9, 2.0, 61).resize((S, S), Image.LANCZOS)
    lume = down(lume, S)
    spill = lume.getchannel("A").filter(ImageFilter.GaussianBlur(4.0 * s)).point(lambda v: min(255, v) * 105 // 255)
    a = metal.getchannel("A")
    sh = ImageChops.offset(a, round(3 * s), round(5 * s)).filter(ImageFilter.GaussianBlur(2.4 * s)).point(lambda v: v * 215 // 255)
    contact = ImageChops.offset(a, 1, 1).filter(ImageFilter.GaussianBlur(0.8)).point(lambda v: v * 200 // 255)
    return metal, lume, _white(spill), _black(ImageChops.lighter(sh, contact))


# ---------------------------------------------------------------- hands

def sword(S, L, w, tail, slot, lume_from):
    """Skeleton sword hand pointing at 12: (metal, lume). slot = radii of the open window."""
    s = S / 438
    c = S / 2
    N = S * K
    metal = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    lume = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(metal)

    def P(pts):
        return _k([(c + u * s, c - r * s) for u, r in pts])
    hw = w / 2
    # half profile from the tip down to the tail: (half width, radius)
    prof = [(hw * 1.04, L - w * 0.85), (hw * 0.82, 10), (hw * 0.82, -10), (hw * 1.22, -tail + 5)]
    left = [(0, L)] + [(-x, r) for x, r in prof] + [(0, -tail)]
    right = [(0, L)] + [(x, r) for x, r in prof] + [(0, -tail)]
    d.polygon(P(left), fill=_grey(238))
    d.polygon(P(right), fill=_grey(170))
    # narrower flat top, leaving a sloped flank each side
    inx = 1.7
    d.polygon(P([(0, L - 2.6)] + [(-x + inx, r) for x, r in prof] + [(0, -tail + 1.8)]), fill=_grey(216))
    d.polygon(P([(0, L - 2.6)] + [(x - inx, r) for x, r in prof] + [(0, -tail + 1.8)]), fill=_grey(194))
    d.line(P(left), fill=_grey(255), width=round(0.8 * s * K), joint="curve")
    d.line(P(right), fill=_grey(104), width=round(0.8 * s * K), joint="curve")

    # open window through the blade
    a, b = slot
    sw = hw * 0.82 - 2.7
    hole = [(-sw, a), (sw, a), (sw + 0.2, b), (-sw - 0.2, b)]
    d.polygon(P(hole), fill=(0, 0, 0, 0))
    d.line(P([hole[0], hole[3], hole[2]]), fill=_grey(96), width=round(0.9 * s * K))
    d.line(P([hole[0], hole[1], hole[2]]), fill=_grey(252), width=round(0.9 * s * K))

    lw = hw - 2.4
    plot = [(0, L - 5.0), (lw, L - w * 0.85 - 1.6), (hw * 0.82 - 2.2, lume_from), (-hw * 0.82 + 2.2, lume_from),
            (-lw, L - w * 0.85 - 1.6)]
    d.polygon(P(plot), fill=_grey(80))
    ld = ImageDraw.Draw(lume)
    pts = [(c + u * s, c - r * s) for u, r in plot]
    fill = _inset(pts, 0.7 * s)
    ld.polygon(_k(fill), fill=(232, 232, 232, 255))
    ld.polygon(_k(_inset(fill, 1.1 * s)), fill=(252, 252, 252, 255))
    metal = _grain(metal, 10, 2.0, 71).resize((S, S), Image.LANCZOS)
    return metal, down(lume, S)


def second(S):
    """Slim seconds hand: counterweight blade behind, lozenge lume plot and lume needle ahead."""
    s = S / 438
    c = S / 2
    N = S * K
    metal = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    lume = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d, ld = ImageDraw.Draw(metal), ImageDraw.Draw(lume)

    def P(pts):
        return _k([(c + u * s, c - r * s) for u, r in pts])
    d.polygon(P([(-3.8, -45), (0, -49), (0, 0), (-1.9, 0)]), fill=_grey(244))
    d.polygon(P([(3.8, -45), (0, -49), (0, 0), (1.9, 0)]), fill=_grey(178))
    d.polygon(P([(-1.7, 0), (0, 0), (0, 102), (-1.1, 102)]), fill=_grey(248))
    d.polygon(P([(1.7, 0), (0, 0), (0, 102), (1.1, 102)]), fill=_grey(180))
    ld.polygon(P([(-1.1, 128), (1.1, 128), (0.55, 163), (-0.55, 163)]), fill=(255, 255, 255, 255))
    d.polygon(P([(0, 98), (-6, 120), (0, 132)]), fill=_grey(240))
    d.polygon(P([(0, 98), (6, 120), (0, 132)]), fill=_grey(172))
    ld.polygon(P([(0, 106), (-3.3, 119.5), (0, 126.5), (3.3, 119.5)]), fill=(255, 255, 255, 255))
    return down(metal, S), down(lume, S)


def hub(S, r, stops):
    """A turned hub disc (greyscale), lit from the upper left."""
    s = S / 438
    c = S / 2
    k = 6
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    R = r * s
    for i in range(360):
        lam = math.cos(math.radians(i + 40))
        d.pieslice(_E(c, c, R, k), i - 90, i - 88, fill=_grey(176 + 72 * lam))
    n = 14
    for i in range(n):
        rr = (R - 1.3 * s) * (1 - 0.35 * i / n)
        o = -0.5 * s * i / n
        d.ellipse(_E(c + o, c + o, rr, k), fill=_grey(stops[0] + (stops[1] - stops[0]) * i / n))
    return im.resize((S, S), Image.LANCZOS)


def pin(S):
    """Small polished steel pin over the seconds hub."""
    s = S / 438
    c = S / 2
    k = 6
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse(_E(c, c, 3.6 * s, k), fill=(62, 52, 40, 255))
    for i in range(10):
        t = i / 9
        v = 100 + 150 * t
        d.ellipse(_E(c - 0.9 * s * t, c - 1.0 * s * t, (2.8 - 2.0 * t) * s, k), fill=(int(v), int(v * 0.97), int(v * 0.92), 255))
    return im.resize((S, S), Image.LANCZOS)


# ---------------------------------------------------------------- battery track and ambient

def track(S):
    """Dim segmented track for the unused part of the battery arc (white, tinted)."""
    s = S / 438
    r = ARC_R * S / 2
    m = Image.new("L", (S * K, S * K), 0)
    d = ImageDraw.Draw(m)
    n = 100
    for i in range(n + 1):
        a = ARC_START + ARC_SPAN * i / n
        long = i % 25 == 0
        w, h = (2.6, 4.2) if long else (1.5, 2.2)
        pts = [_rot(S, a, -w * s / 2, r - h * s), _rot(S, a, w * s / 2, r - h * s),
               _rot(S, a, w * s / 2, r + h * s), _rot(S, a, -w * s / 2, r + h * s)]
        d.polygon(_k(pts), fill=255)
    return _white(down(m, S))


def groove(S):
    """The dark channel the lume arc sits in (not tinted)."""
    s = S / 438
    c = S / 2
    k = 3
    r = ARC_R * S / 2
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    a0, a1 = ARC_START - 90, ARC_START + ARC_SPAN - 90
    d.arc(_E(c, c, r + 5.6 * s, k), a0 - 1, a1 + 1, fill=(2, 3, 3, 235), width=round(11.2 * s * k))
    return im.resize((S, S), Image.LANCZOS)


def _faded(alpha, gain, weight):
    """Alpha mask scaled by `gain` and by a weight mask; what would be nearly black is switched off."""
    a = ImageChops.multiply(alpha.point(lambda v: min(255, int(v * gain))), weight)
    return a.point(lambda v: v if v >= 12 else 0)


def _polar_weight(S, fn):
    """L mask from fn(radius in 438 px, dial angle in degrees)."""
    c, s = S / 2, S / 438
    m = Image.new("L", (S, S))
    m.putdata([int(255 * max(0.0, min(1.0, fn(math.hypot(x + 0.5 - c, y + 0.5 - c) / s,
                                              math.degrees(math.atan2(x + 0.5 - c, c - y - 0.5)) % 360))))
               for y in range(S) for x in range(S)])
    return m


def night_wire(S, mimg, limg, nimg):
    """Always-on wirework: the lit wire softly glowing, brightest at the crossings and fading outwards,
    with a light point on every node. Returns (metal wire, lume wire, light points)."""
    s = S / 438
    r0 = NODE_R * 219
    fade = _polar_weight(S, lambda r, a: 1.0 - max(0.0, r - r0 + 6) / 30)
    lume = limg.getchannel("A")
    core = _faded(lume.point(lambda v: int(228 * min(1.0, v / 228) ** 1.3)), 0.70, fade)
    halo = _faded(lume.filter(ImageFilter.GaussianBlur(3.2 * s)), 0.20, fade)
    wire_l = _white(ImageChops.lighter(core, halo))
    wire_m = mimg.copy()
    wire_m.putalpha(_faded(mimg.getchannel("A"), 0.34, fade))
    pts = Image.new("L", (S * K, S * K), 0)
    d = ImageDraw.Draw(pts)
    for i in range(12):
        x, y = polar(S / 2, S / 2, r0 * s, 15 + 30 * i)
        d.ellipse(_E(x, y, 2.4 * s), fill=255)
    pts = down(pts, S)
    glow_ = ImageChops.lighter(pts, pts.filter(ImageFilter.GaussianBlur(2.8 * s)).point(lambda v: min(255, v * 3) * 125 // 255))
    lamps = nimg.getchannel("A").point(lambda v: v * 110 // 255)
    nodes = _white(ImageChops.lighter(glow_, lamps).point(lambda v: v if v >= 12 else 0))
    return wire_m, wire_l, nodes


def _filled(metal, lume, v):
    """The lume plot filled with the hand's or marker's own metal: one solid bronze piece."""
    out = metal.copy()
    out.paste((v, v, v, 255), (0, 0), lume.getchannel("A"))
    return out


def night_marks(S, mk_m, mk_l):
    """Solid bronze batons: the body of each marker lit, its sloped bevel only just showing, lit from the upper left."""
    bevel = night_hand(mk_m, lo=13, hi=40, halo=0)
    plot = mk_l.getchannel("A")
    ridge = ImageChops.subtract(plot, ImageChops.offset(plot, 1, 1))
    bevel.paste((150, 150, 150, 255), (0, 0), plot)
    bevel.paste((232, 232, 232, 255), (0, 0), ridge)
    shade = _polar_weight(S, lambda r, a: 0.86 + 0.14 * math.cos(math.radians(a - 320)))
    return Image.merge("RGBA", [ImageChops.multiply(ch, shade) for ch in bevel.split()[:3]] + [bevel.getchannel("A")])


def night_rim(S, rim):
    """A hint of the knurled bronze rim where the light falls, upper left, fading to black."""
    def w(r, a):
        d = abs((a - 316 + 180) % 360 - 180)
        return max(0.0, 1 - (d / 42) ** 2) * max(0.0, min(1.0, (r - 209) / 7))
    out = rim.point([v * 66 // 100 for v in range(256)] * 3 + list(range(256)))
    out.putalpha(ImageChops.multiply(rim.getchannel("A"), _polar_weight(S, w)).point(lambda v: v if v >= 12 else 0))
    return out


# ---------------------------------------------------------------- scene

HOUR = dict(L=106, w=16.0, tail=31, slot=(21, 41), lume_from=47)
MINUTE = dict(L=153, w=13.6, tail=33, slot=(27, 57), lume_from=63)


def build(S):
    s = S / 438
    c = S / 2
    wire_m, wire_l, wire_sh, nodes = filigree(S)
    mk_m, mk_l, mk_spill, mk_sh = markers(S)
    imgs = {"dial": dial(S), "groove": groove(S), "bezel": bezel(S), "track": track(S),
            "wire_m": wire_m, "wire_l": wire_l, "wire_sh": wire_sh, "nodes": nodes,
            "mk_m": mk_m, "mk_l": mk_l, "mk_spill": mk_spill, "mk_sh": mk_sh}
    for key, spec_ in (("hour", HOUR), ("minute", MINUTE)):
        m, l = sword(S, **spec_)
        imgs[f"{key}_m"], imgs[f"{key}_l"] = m, l
        imgs[f"{key}_sh"] = silhouette_shadow(m, 2.6 * s, 165)
        imgs[f"{key}_aod"] = night_hand(_filled(m, l, 225), lo=100, hi=240, halo=190)
    sm, sl = second(S)
    imgs["sec_m"], imgs["sec_l"] = sm, sl
    both = sm.copy()
    both.alpha_composite(sl)
    imgs["sec_sh"] = silhouette_shadow(both, 2.0 * s, 130)
    imgs["hub"] = hub(S, 16.5, (200, 214))
    imgs["hub2"] = hub(S, 10.5, (206, 232))
    imgs["pin"] = pin(S)
    imgs["hub_sh"] = silhouette_shadow(imgs["hub"], 2.4 * s, 150)
    imgs["aod_m"], imgs["aod_l"], imgs["aod_n"] = night_wire(S, wire_m, wire_l, nodes)
    imgs["aod_mk"] = night_marks(S, mk_m, mk_l)
    imgs["aod_rim"] = night_rim(S, imgs["bezel"])
    for key, src in (("aod_hub", "hub"), ("aod_hub2", "hub2")):
        imgs[key] = night_hand(imgs[src], lo=80, hi=190, halo=0)

    METAL, LUME, PALE, HALO1, HALO2, TRACK, CORE = range(7)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"

    # battery arc: two soft halos, the lume tube and its bright core, and an end bar
    r = ARC_R * c
    end = f"{ARC_START} + {ARC_SPAN} * clamp([BATTERY_PERCENT], 0, 100) / 100"

    def lit(col, th):
        return (f'<PartDraw x="0" y="0" width="{S}" height="{S}">'
                f'<Arc centerX="{round(c)}" centerY="{round(c)}" width="{round(2 * r)}" height="{round(2 * r)}" '
                f'startAngle="{ARC_START}" endAngle="{ARC_START}"><Transform target="endAngle" value="{xml_escape(end)}"/>'
                f'<Stroke color="{col}" thickness="{th * s:g}" cap="ROUND"/></Arc></PartDraw>')

    def end_bar(col, w, h):
        return (f'<PartDraw x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">'
                f'<Transform target="angle" value="{xml_escape(end)}"/>'
                f'<Line startX="{round(c)}" startY="{round(c - r - h * s)}" endX="{round(c)}" endY="{round(c - r + h * s)}">'
                f'<Stroke color="{col}" thickness="{w * s:g}" cap="ROUND"/></Line></PartDraw>')

    arc_parts = [lit(cfg(HALO2), 13), lit(cfg(HALO1), 8.4), lit(cfg(LUME), 5.0), lit(cfg(CORE), 2.4),
                 end_bar(cfg(HALO1), 7.5, 5.5), end_bar(cfg(PALE), 3.0, 5.0)]

    def pulse(res):
        expr = "165 + 90 * sin([SECOND_MILLISECOND] * 1.0471976)"  # one breath every 6 s
        return tinted(full_image(res, S, f'<Transform target="alpha" value="{xml_escape(expr)}"/>'), LUME)

    date = text(c - 60 * s, c + 66 * s, 120 * s, 30 * s, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"],
                size=round(20 * s), color="#000000", weight="MEDIUM")
    live_date = date.replace('color="#ff000000"', f'color="{cfg(PALE)}"')
    dim_date = date.replace('color="#ff000000"', 'color="#ffa89c84"')

    def hand(key, expr, dx, dy):
        return (shadow_part(f"{key}_sh", S, expr, round(dx * s), round(dy * s))
                + tinted(rotating(f"{key}_m", S, expr), METAL) + tinted(rotating(f"{key}_l", S, expr), PALE))

    def glide(res, x=0, y=0):
        return part_image(res, x, y, S, S, inner=SECOND_GLIDE)

    strings = {"themeColor_label": "Colour"}
    opts = []
    for i, (nm, cols) in enumerate(THEMES):
        strings[f"themeColor_{i}"] = nm
        opts.append(f'<ColorOption id="{i}" displayName="themeColor_{i}" colors="{" ".join(cols)}"/>')
    configs = ('<ColorConfiguration id="themeColor" defaultValue="0" displayName="themeColor_label" '
               'screenReaderText="themeColor_label">' + "".join(opts) + "</ColorConfiguration>")

    scene = "\n    ".join([
        group("active", S, [
            full_image("dial", S),
            full_image("groove", S),
            tinted(full_image("bezel", S), METAL),
            tinted(full_image("track", S), TRACK),
            *arc_parts,
            full_image("wire_sh", S),
            tinted(full_image("wire_m", S), METAL),
            tinted(full_image("wire_l", S), LUME),
            pulse("nodes"),
            full_image("mk_sh", S),
            tinted(full_image("mk_spill", S), LUME),
            tinted(full_image("mk_m", S), METAL),
            tinted(full_image("mk_l", S), PALE),
            live_date,
            hand("hour", hour_expr, 4, 6),
            hand("minute", min_expr, 6, 8),
            part_image("hub_sh", round(3 * s), round(5 * s), S, S),
            tinted(full_image("hub", S), METAL),
            glide("sec_sh", round(7 * s), round(10 * s)),
            tinted(glide("sec_m"), METAL),
            tinted(glide("sec_l"), LUME),
            tinted(full_image("hub2", S), METAL),
            full_image("pin", S),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("aod_rim", S), METAL),
            tinted(full_image("aod_m", S), METAL),
            tinted(full_image("aod_l", S), LUME),
            tinted(full_image("aod_n", S), LUME),
            tinted(full_image("aod_mk", S), METAL),
            dim_date,
            tinted(rotating("hour_aod", S, hour_expr), METAL),
            tinted(rotating("minute_aod", S, min_expr), METAL),
            tinted(full_image("aod_hub", S), METAL),
            tinted(full_image("aod_hub2", S), METAL),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("filigree", S, "10:08:32", spec=spec).convert("RGB")
    return spec
