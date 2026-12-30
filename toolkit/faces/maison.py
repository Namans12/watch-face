"""Maison: a jewelled evening watch. Translucent fumé enamel (Burgundy, Emerald or Sapphire) over
an engine-engraved field of waves radiating from the centre, glowing in the middle and almost black
at the rim, inside a bezel of sixty baguette-cut stones set between gold rails. Slim gold hands,
a few faceted gold markers and a small framed date. A slow glint travels round the stones."""
from faces.lib import *
from faces.guilloche import (smooth, shadow, silhouette_shadow, facet_hand, metal_cap, night_hand, tinted,
                             shadow_part, shadow_second, second_hand)

NAME = "Maison"
CLOCK = "ANALOG"

# enamel colour, its inner glow
THEMES = [
    ("Burgundy", ["#a00c36", "#f06a62"]),
    ("Emerald", ["#07895c", "#74f0b4"]),
    ("Sapphire", ["#1c4cc4", "#7fb8ff"]),
]

K = SS
STONES = 60
STEP = 360 / STONES
GOLD_LIT = [(0, "#fff6d4"), (0.45, "#edcd85"), (1, "#d2a85a")]
GOLD_SHADE = [(0, "#b8914a"), (0.5, "#8f6c2e"), (1, "#6a4c1c")]
GOLD_RAMP = [(0, "#4a3310"), (0.35, "#8d6a2a"), (0.65, "#d8b366"), (0.85, "#f7dfa0"), (1, "#fffbe8")]
LIGHT_DEG = -40  # bearing of the key light: upper left


def radii(S):
    """(enamel edge, stone inner, stone outer, case edge)"""
    return S * 0.4165, S * 0.4330, S * 0.4860, S * 0.5


def date_centre(S):
    return round(S / 2), round(S / 2) + round(S * 0.262)


def E(cx, cy, r, k=K):
    return [(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k]


# ------------------------------------------------------------------------------------- enamel

def enamel(S):
    """Greyscale flinqué: wavy engraved rays seen through fumé enamel (tinted to the colour)."""
    k = 2
    N = S * k
    c = N / 2
    re = radii(S)[0] * k + 2 * k
    im = Image.new("L", (N, N), 0)
    px = im.load()
    rnd = random.Random(5)
    rays = 72
    lx, ly = math.sin(math.radians(LIGHT_DEG)), -math.cos(math.radians(LIGHT_DEG))
    for y in range(N):
        dy = y + 0.5 - c
        for x in range(N):
            dx = x + 0.5 - c
            r = math.hypot(dx, dy)
            if r > re:
                continue
            th = math.atan2(dy, dx)
            rr = r / k
            wave = 0.55 * math.sin(2 * math.pi * rr / 27.0)
            phase = th * rays + wave * smooth(10, 60, rr) * 2.6
            s = math.sin(phase)
            slope = math.cos(phase)  # which flank of the groove this is
            ux, uy = (dx / r, dy / r) if r > 1e-6 else (1.0, 0.0)
            side = -uy * lx + ux * ly  # light across the groove
            along = abs(ux * lx + uy * ly)
            fade = smooth(8, 70, rr)  # grooves merge at the centre
            relief = fade * (0.17 * slope * side * 1.5 + 0.075 * s + 0.11 * max(0.0, slope * side) ** 3 * 2)
            relief += fade * 0.028 * math.sin(phase * 2 + 1.2)
            t = r / (re - 2 * k)
            depth = 1.0 - 0.90 * smooth(0.10, 1.02, t) ** 1.05  # fumé: clear centre, near black rim
            flash = 1 + 0.30 * along ** 6 * smooth(0.1, 0.5, t)  # the bow-tie of light on turned work
            v = depth * flash * (0.80 + relief * 1.25)
            v += (rnd.random() - 0.5) * 0.018
            px[x, y] = int(max(0, min(255, 255 * v)))
    return im.resize((S, S), Image.LANCZOS).convert("RGBA")


def glow_layer(S):
    """White alpha bloom in the middle of the enamel (tinted with the glow colour)."""
    c = S / 2
    n = 110
    m = Image.new("L", (n, n))
    m.putdata([int(92 * math.exp(-(math.hypot(x + 0.5 - n / 2 + 3, y + 0.5 - n / 2 + 4) / (n * 0.20)) ** 2))
               for y in range(n) for x in range(n)])
    out = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    out.putalpha(m.resize((S, S), Image.BICUBIC))
    return out


def gloss(S):
    """The polished glass surface of the enamel: a broad soft reflection and the shadow of the setting."""
    c = S / 2
    re = radii(S)[0]
    N = S * 2
    M = Image.new("L", (N, N), 0)
    ImageDraw.Draw(M).ellipse(E(c, c, re - 3, 2), fill=255)
    M2 = Image.new("L", (N, N), 0)
    ImageDraw.Draw(M2).ellipse(E(c + re * 0.16, c + re * 0.22, re * 1.02, 2), fill=255)
    cres = ImageChops.subtract(M, M2).filter(ImageFilter.GaussianBlur(9 * 2))
    cres = ImageChops.multiply(cres, M).resize((S, S), Image.LANCZOS)
    out = Image.new("RGBA", (S, S), (255, 214, 200, 0))
    out.putalpha(cres.point(lambda v: v * 15 // 255))
    M3 = Image.new("L", (N, N), 0)
    ImageDraw.Draw(M3).ellipse(E(c, c, re, 2), fill=255)
    M4 = Image.new("L", (N, N), 0)
    ImageDraw.Draw(M4).ellipse(E(c + 4, c + 6, re, 2), fill=255)
    edge = ImageChops.multiply(ImageChops.subtract(M3, M4).filter(ImageFilter.GaussianBlur(4 * 2)), M3)
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh.putalpha(edge.resize((S, S), Image.LANCZOS).point(lambda v: min(255, v * 2) * 190 // 255))
    out.alpha_composite(sh)
    return out


# ------------------------------------------------------------------------------------- stones

def _stone_polys(S):
    """Step cut of the stone standing at 12, as (u across, r radius) points: rings of a trapezoid."""
    _, ri, ro, _ = radii(S)
    gap = 0.75  # half the metal left between stones
    wi = math.pi * ri / STONES - gap
    wo = math.pi * ro / STONES - gap

    def ring(du, dr):
        r0, r1 = ri + dr, ro - dr
        a, b = max(0.6, wi - du), max(0.6, wo - du)
        cut = max(0.5, 1.8 - du * 0.3)  # clipped corners
        return [(-b + cut, r1), (b - cut, r1), (b, r1 - cut), (a, r0 + cut), (a - cut, r0),
                (-a + cut, r0), (-a, r0 + cut), (-b, r1 - cut)]
    return ring(0, 0), ring(2.3, 3.4), ring(4.2, 7.0)


# outward bearing of each of the eight facets of a ring, relative to the stone's axis
FACET_DIRS = [0, 45, 90, 135, 180, 225, 270, 315]


def _diamond(v):
    return tuple(int(x) for x in ramp([(0, "#10141f"), (0.28, "#3d475c"), (0.52, "#8793a8"), (0.76, "#cfd9ea"),
                                       (1, "#ffffff")], v)) + (255,)


def _place(S, a, pts, k):
    c = S / 2
    t = math.radians(a)
    ux, uy = math.sin(t), -math.cos(t)
    return [((c + ux * r - uy * u) * k, (c + uy * r + ux * u) * k) for u, r in pts]


def _draw_stone(d, S, a, k, rnd, boost=0.0):
    """One baguette at bearing a. Each facet is lit by its own direction, plus the stone's own fire."""
    outer, mid, table = _stone_polys(S)
    own = rnd.uniform(-0.15, 0.16)
    for ring_i, (p0, p1) in enumerate(((outer, mid), (mid, table))):
        for i in range(8):
            j = (i + 1) % 8
            bearing = a + FACET_DIRS[i]
            lam = math.cos(math.radians(bearing - LIGHT_DEG))
            if ring_i == 0:
                v = 0.52 + 0.30 * lam
            else:  # the inner steps mirror the light from the far side: the life of a cut stone
                v = 0.48 - 0.34 * lam
            v += own + rnd.uniform(-0.22, 0.22) + boost
            d.polygon(_place(S, a, [p0[i], p0[j], p1[j], p1[i]], k), fill=_diamond(v))
    face = 0.55 + 0.25 * math.cos(math.radians(a - LIGHT_DEG - 30)) + own + boost
    d.polygon(_place(S, a, table, k), fill=_diamond(face))
    # half of the table flashes, cut on the diagonal
    half = [table[0], table[1], table[2], table[6], table[7]]
    d.polygon(_place(S, a, half, k), fill=_diamond(face + rnd.choice((-0.30, -0.18, 0.22, 0.34))))
    d.line(_place(S, a, mid + mid[:1], k), fill=(255, 255, 255, 70), width=max(1, int(0.5 * k)))
    d.line(_place(S, a, [outer[7], outer[0], outer[1], outer[2]], k), fill=(255, 255, 255, 150), width=max(1, int(0.6 * k)))


def _rail(d, S, r0, r1, k):
    """A polished gold ring between radii r0 and r1, lit from the upper left, with a rounded profile."""
    c = S / 2
    for i in range(180):
        mid = i * 2 + 1
        lam = math.cos(math.radians(mid - LIGHT_DEG))
        twin = math.cos(math.radians(2 * (mid - LIGHT_DEG)))
        n = max(3, int((r1 - r0) * 2))
        for q in range(n):
            f = (q + 0.5) / n  # 0 inner edge .. 1 outer
            prof = math.cos((f - 0.5) * math.pi)
            v = 0.34 + 0.30 * prof + 0.30 * lam * (f - 0.5) * 2 + 0.12 * twin
            a = r0 + (r1 - r0) * q / n
            b = r0 + (r1 - r0) * (q + 1) / n + 0.25
            pts = [polar(c, c, a, i * 2), polar(c, c, b, i * 2), polar(c, c, b, i * 2 + 2.2), polar(c, c, a, i * 2 + 2.2)]
            d.polygon([(x * k, y * k) for x, y in pts], fill=_gold_at(v))


def bezel(S):
    """Gold setting with the sixty stones and their prongs."""
    c = S / 2
    re, ri, ro, rc = radii(S)
    k = 4
    N = S * k
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse(E(c, c, ro + 2, k), fill=(52, 36, 10, 255))
    d.ellipse(E(c, c, ri - 2, k), fill=(0, 0, 0, 0))
    rnd = random.Random(12)
    for i in range(STONES):
        _draw_stone(d, S, i * STEP, k, rnd)
    for i in range(STONES):  # a shared prong between neighbouring stones, at each rail
        for r in (ri + 0.6, ro - 0.6):
            x, y = polar(c, c, r, (i + 0.5) * STEP)
            d.ellipse(E(x, y, 1.9, k), fill=(86, 62, 20, 255))
            d.ellipse(E(x - 0.3, y - 0.3, 1.45, k), fill=(226, 190, 112, 255))
            d.ellipse(E(x - 0.6, y - 0.6, 0.6, k), fill=(255, 250, 225, 255))
    _rail(d, S, re - 0.5, ri - 0.9, k)
    _rail(d, S, ro + 0.9, rc - 0.3, k)
    out = im.resize((S, S), Image.LANCZOS)
    # a few stones catching the light on their own
    st, d = canvas(S, k)
    for i, du, dr, size, al in ((52, -2.0, 7.0, 16, 255), (7, 2.5, -6.0, 11, 255), (23, -1.5, 5.0, 13, 255), (43, 1.5, -5.0, 10, 255)):
        x, y = _place(S, i * STEP, [(du, (ri + ro) / 2 + dr)], 1)[0]
        w = 1.5  # a tapered four-point star with a hot core
        for L, wd, a_ in ((size, w, al), (size * 0.45, w * 0.7, al * 3 // 4)):
            diag = 1 if L == size else 0.7071
            arms = ((1, 0), (0, 1)) if L == size else ((1, 1), (1, -1))
            for ux, uy in arms:
                ux, uy = ux * diag, uy * diag
                d.polygon([((x + ux * L) * k, (y + uy * L) * k), ((x - uy * wd) * k, (y + ux * wd) * k),
                           ((x - ux * L) * k, (y - uy * L) * k), ((x + uy * wd) * k, (y - ux * wd) * k)], fill=(255, 255, 255, a_))
        d.ellipse(E(x, y, 2.6, k), fill=(255, 255, 255, al))
    out.alpha_composite(glow(down(st, S), 2.0, 1.6))
    return out


def _star(d, x, y, L, k, al):
    for i in range(10):
        f = 1 - i / 10
        ll = L * (i + 1) / 10
        a = int(al * f * 0.55)
        d.line([(x - ll) * k, y * k, (x + ll) * k, y * k], fill=(255, 255, 255, a), width=max(1, int(0.7 * k)))
        d.line([x * k, (y - ll) * k, x * k, (y + ll) * k], fill=(255, 255, 255, a), width=max(1, int(0.7 * k)))
    d.ellipse(E(x, y, 1.6, k), fill=(255, 255, 255, al))


def glint(S):
    """The travelling light: a few stones flaring around 12 (and faintly around 6). Rotated by whole
    stones only, so its facets always sit exactly on the stones beneath."""
    c = S / 2
    _, ri, ro, _ = radii(S)
    k = 4
    N = S * k
    out = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    for base, gain in ((0, 1.0), (180, 0.55)):
        for off, w in ((-3, 0.12), (-2, 0.32), (-1, 0.68), (0, 1.0), (1, 0.68), (2, 0.32), (3, 0.12)):
            lay = Image.new("RGBA", (N, N), (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            rnd = random.Random(40 + off)
            _draw_stone(d, S, base + off * STEP, k, rnd, boost=0.44)
            lay.putalpha(lay.getchannel("A").point(lambda v: int(v * w * gain)))
            out.alpha_composite(lay)
    out = out.resize((S, S), Image.LANCZOS)
    halo = out.filter(ImageFilter.GaussianBlur(3.0))
    halo.putalpha(halo.getchannel("A").point(lambda v: v * 3 // 5))
    out.alpha_composite(halo)
    st, d = canvas(S, k)
    _star(d, *polar(c, c, ro - 6, -1.2), 13, k, 255)
    _star(d, *polar(c, c, ri + 6, 6 + 1.0), 7, k, 190)
    _star(d, *polar(c, c, ro - 7, 180 + 6), 7, k, 150)
    st = down(st, S)
    out.alpha_composite(glow(st, 1.6, 1.3))
    return out


# ------------------------------------------------------------------------------- gold furniture

def _gold_at(v):
    return tuple(int(x) for x in ramp(GOLD_RAMP, v)) + (255,)


def markers(S):
    """Faceted gold: a twin baton at twelve, single at three and nine, a small bead at the other hours."""
    c = S / 2
    re = radii(S)[0]
    im, d = canvas(S)

    def baton(ang, r0, r1, w, off=0.0):
        a = math.radians(ang)
        ux, uy = math.sin(a), -math.cos(a)
        px, py = -uy, ux

        def P(r, s):
            return ((c + ux * r + px * (off + s)) * K, (c + uy * r + py * (off + s)) * K)
        for side in (1, -1):
            lam = math.cos(math.radians(ang + 90 * side - LIGHT_DEG))
            d.polygon([P(r0 + w / 2, side * w / 2), P(r1, side * w / 2), P(r1, 0), P(r0, 0)], fill=_gold_at(0.66 + 0.26 * lam))
        d.line([P(r0, 0), P(r1, 0)], fill=(255, 251, 232, 255), width=round(0.8 * K))
        d.line([P(r1, -w / 2), P(r1, w / 2)], fill=(255, 244, 205, 255), width=round(0.9 * K))

    r1 = re - S * 0.022
    for off in (-S * 0.0110, S * 0.0110):
        baton(0, r1 - S * 0.080, r1, S * 0.0140, off)
    for h in (3, 9):
        baton(h * 30, r1 - S * 0.066, r1, S * 0.0150)
    for h in (1, 2, 4, 5, 6, 7, 8, 10, 11):
        x, y = polar(c, c, r1 - S * 0.009, h * 30)
        for r, v, o in ((3.9, 0.30, 0), (3.2, 0.62, -0.2), (2.2, 0.80, -0.6), (1.0, 1.0, -1.0)):
            d.ellipse(E(x + o, y + o, r), fill=_gold_at(v))
    return shadow(down(im, S), 2, 3, 1.6, 170)


def date_frame(S):
    """A small applied gold frame with a recessed black-lacquer window."""
    x, y = date_centre(S)
    w, h = S * 0.082, S * 0.062
    k = 4
    im, d = canvas(S, k)

    def box(g, dx=0.0, dy=0.0):
        return [(x - w / 2 - g + dx) * k, (y - h / 2 - g + dy) * k, (x + w / 2 + g + dx) * k, (y + h / 2 + g + dy) * k]
    d.rounded_rectangle(box(3.0), radius=6 * k, fill=_gold_at(0.30))
    d.rounded_rectangle(box(2.4, -0.4, -0.5), radius=5.5 * k, fill=_gold_at(0.95))
    d.rounded_rectangle(box(1.7, 0.3, 0.4), radius=5 * k, fill=_gold_at(0.62))
    d.rounded_rectangle(box(0.3), radius=4 * k, fill=_gold_at(0.25))
    d.rounded_rectangle(box(-0.3), radius=3.5 * k, fill=(12, 5, 8, 255))
    d.line([(x - w / 2 + 3) * k, (y + h / 2 - 0.6) * k, (x + w / 2 - 3) * k, (y + h / 2 - 0.6) * k], fill=(255, 225, 170, 55), width=k)
    return shadow(im.resize((S, S), Image.LANCZOS), 2, 3, 1.6, 150)


def dauphine(S, L, w, tail, shoulder):
    seg = [(L, 0.45), (L * 0.62, w * 0.30), (L * shoulder, w / 2), (L * 0.06, w * 0.24), (-tail, w * 0.30)]
    img = facet_hand(S, [seg], GOLD_LIT, GOLD_SHADE, edge_lit="#fffbe6", edge_dark="#4a3410", ridge="#fff6d2")
    return down(img, S), [seg]


def cap(S):
    return metal_cap(S, S * 0.020, [(0, "#8a6620"), (0.5, "#e8c473"), (1, "#fff6d2")], rim="#3c2a0c")


# ------------------------------------------------------------------------------------- always-on

def _field(S, fn):
    """A smooth greyscale field: fn(radius as a share of half the screen, bearing in degrees) -> 0..1."""
    n = 146
    m = Image.new("L", (n, n))
    m.putdata([round(255 * min(1.0, fn(math.hypot((x + 0.5) / n * 2 - 1, (y + 0.5) / n * 2 - 1),
                                       math.degrees(math.atan2((x + 0.5) / n * 2 - 1, 1 - (y + 0.5) / n * 2)))))
               for y in range(n) for x in range(n)])
    return m.resize((S, S), Image.BICUBIC)


def _dim(img, mask, level, floor=0):
    """Turn the lights down on a layer: scale by level and mask, take a small floor off so it ends in true black."""
    rgb = img.convert("RGB")
    rgb = ImageChops.multiply(rgb, Image.merge("RGB", [mask] * 3))
    rnd = random.Random(9)
    noise = Image.new("L", img.size)
    noise.putdata([rnd.randrange(2) for _ in range(img.width * img.height)])
    rgb = rgb.point([max(0, round(v * level) - floor) for v in range(256)] * 3)
    rgb = ImageChops.add(rgb, Image.merge("RGB", [ImageChops.multiply(noise, rgb.convert("L").point(lambda v: 255 if v else 0))] * 3))
    out = rgb.convert("RGBA")
    out.putalpha(img.getchannel("A"))
    return out


def night_enamel(S, plate):
    """The engine turning, seen only in its two wings of light (upper left and lower right)."""
    re = radii(S)[0] / (S / 2)

    def fn(r, a):
        along = abs(math.cos(math.radians(a - LIGHT_DEG)))
        return (1 - smooth(0.30, 0.90, r / re)) * (0.10 + 0.90 * along ** 7)
    cut = plate.convert("RGB").filter(ImageFilter.UnsharpMask(radius=3, percent=260, threshold=0)).convert("RGBA")
    return _dim(cut, _field(S, fn), 0.86, floor=7)


def night_bezel(S, ring):
    """The jewels under a low lamp: a run of stones upper left, a fainter answer lower right, black between."""
    def fn(r, a):
        lam = math.cos(math.radians(a - LIGHT_DEG))
        return max(0.0, lam) ** 18 + 0.66 * max(0.0, -lam) ** 22
    return _dim(ring, _field(S, fn), 0.62, floor=4)


def night_gold(S, layer, level):
    return _dim(layer, Image.new("L", layer.size, 255), level)


def build(S):
    re = radii(S)[0]
    dx_, dy_ = date_centre(S)
    imgs = {"enamel": enamel(S), "glow": glow_layer(S), "gloss": gloss(S), "bezel": bezel(S), "glint": glint(S),
            "markers": markers(S), "dframe": date_frame(S), "cap": cap(S)}
    imgs["hour"], _ = dauphine(S, S * 0.245, S * 0.036, S * 0.052, 0.20)
    imgs["minute"], _ = dauphine(S, S * 0.375, S * 0.027, S * 0.066, 0.15)
    imgs["hour_sh"] = silhouette_shadow(imgs["hour"], 2.6, 150)
    imgs["minute_sh"] = silhouette_shadow(imgs["minute"], 2.6, 135)
    imgs["enamel_aod"] = night_enamel(S, imgs["enamel"])
    imgs["bezel_aod"] = night_bezel(S, imgs["bezel"])
    imgs["markers_aod"] = night_gold(S, imgs["markers"], 0.66)
    imgs["dframe_aod"] = night_gold(S, imgs["dframe"], 0.55)
    imgs["hour_aod"] = night_hand(imgs["hour"], lo=92, hi=214, halo=150)
    imgs["minute_aod"] = night_hand(imgs["minute"], lo=92, hi=214, halo=150)
    imgs["cap_aod"] = night_hand(imgs["cap"], lo=70, hi=200, halo=0)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    # the glint moves one stone a second: two copies, on the stone it leaves and the one it reaches,
    # cross-faded, so the light slides and never jumps
    frac = "([SECOND_MILLISECOND] - floor([SECOND_MILLISECOND]))"
    glints = [part_image("glint", 0, 0, S, S,
                         inner=(f'<Transform target="angle" value="{xml_escape(f"(floor([SECOND_MILLISECOND]) + {n}) * {STEP:g}")}"/>'
                                f'<Transform target="alpha" value="{xml_escape(alpha)}"/>'))
              for n, alpha in ((0, f"255 * (1 - {frac})"), (1, f"255 * {frac}"))]
    configs, strings = theme_config(THEMES, label="Enamel")
    sec_len, sec_tail = S * 0.398, S * 0.100
    date = text(dx_ - 20, dy_ - 15, 40, 30, "%s", ["[DAY]"], size=20, color="#f2d79a", weight="MEDIUM")
    night_date = text(dx_ - 20, dy_ - 15, 40, 30, "%s", ["[DAY]"], size=20, color="#a89260", weight="MEDIUM")
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("enamel", S), 0),
            tinted(full_image("glow", S), 1),
            full_image("gloss", S),
            full_image("bezel", S),
        ] + glints + [
            full_image("markers", S),
            full_image("dframe", S),
            date,
            shadow_part("hour_sh", S, hour_expr, 3, 5),
            rotating("hour", S, hour_expr),
            shadow_part("minute_sh", S, min_expr, 4, 7),
            rotating("minute", S, min_expr),
            shadow_second(S, sec_len, sec_tail, width=1.6, a=80, dx=5, dy=8),
            second_hand(S, sec_len, sec_tail, "#f6dca0", width=1.3, cw=(S * 0.0100, S * 0.074)),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("enamel_aod", S), 0),
            full_image("bezel_aod", S),
            full_image("markers_aod", S),
            full_image("dframe_aod", S),
            night_date,
            hands(S, "hour_aod", "minute_aod"),
            full_image("cap_aod", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("maison", S, "10:08:32", spec=spec).convert("RGB")
    return spec
