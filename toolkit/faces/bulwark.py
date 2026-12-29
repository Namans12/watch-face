"""Bulwark: a rugged digital watch moulded in matte black resin. Angular guard blocks with steel
hex screws at the four diagonals, stepped guards at 3 and 9, embossed lettering on the bezel, a black
flange, a 24-segment battery ring and a negative LCD with seven-segment digits over ghost segments.
Live: day, date (MM-DD), 12/24 h time, seconds, a colon that blinks each second, steps, a battery icon
and the ring. Themes: cream and amber, ice blue (positive LCD), red night, signal green.
The main time is centred by its lit ink for every hour (one or two digits, leading 1); always-on keeps the
same figures in the same place over the bezel with the lights turned down."""
import math

from faces.lib import *

NAME = "Bulwark"
CLOCK = "DIGITAL"

# digits, ring, glass, ghost segments, separator lines, always-on figures
THEMES = [
    ("Amber", ["#e7edcb", "#f1bd76", "#0d1512", "#1d2a23", "#56625a", "#e7edcb"]),
    ("Ice", ["#101c25", "#8fd0f0", "#b4d0da", "#a0bdc9", "#4d6976", "#c4e2ee"]),
    ("Red night", ["#ff4b37", "#e8321f", "#120505", "#2b0d0a", "#6a2a22", "#ff4b37"]),
    ("Signal green", ["#8dff9d", "#35e06a", "#06130a", "#11291a", "#3d6a48", "#8dff9d"]),
]

K = 3
R_GLASS, R_RING0, R_RING1, R_FLANGE = 159.0, 162.0, 169.0, 184.0
SLANT = 0.085
GROOVE = (5, 5, 6)


# ---------------------------------------------------------------- small tools

def _mask(S, k=K):
    m = Image.new("L", (S * k, S * k), 0)
    return m, ImageDraw.Draw(m)


def _disc(S, r, k=K):
    m, d = _mask(S, k)
    c = S / 2
    d.ellipse([(c - r) * k, (c - r) * k, (c + r) * k - 1, (c + r) * k - 1], fill=255)
    return m


def _sector(S, s, pts, k=K):
    """Polygon given as (radius at 438, angle) pairs, in canvas pixels."""
    c = S / 2
    return [(x * k, y * k) for x, y in (polar(c, c, r * s, a) for r, a in pts)]


def _blur(m, r):
    return m.filter(ImageFilter.GaussianBlur(r))


def _scale(m, g):
    return m.point(lambda v: min(255, int(v * g)))


def _paint(base, mask, rgb, gain=1.0):
    base.paste(Image.new("RGB", base.size, rgb), (0, 0), mask if gain == 1.0 else _scale(mask, gain))


def _shadow(base, mask, dx, dy, blur, strength, inside=None):
    sh = _blur(ImageChops.offset(mask, round(dx), round(dy)), blur)
    sh = ImageChops.subtract(sh, mask)
    if inside is not None:
        sh = ImageChops.multiply(sh, inside)
    _paint(base, sh, (0, 0, 0), strength)


def _bevel(base, height, d, blur, lit, dark, lit_rgb=(196, 202, 212)):
    """Light from the top left on a height map: edges rising to the lower right catch it."""
    h = _blur(height, blur)
    off = ImageChops.offset(h, round(d), round(d))
    _paint(base, _scale(ImageChops.subtract(h, off), lit), lit_rgb)
    _paint(base, _scale(ImageChops.subtract(off, h), dark), (0, 0, 0))


def _noise(size, sigma, cell=1):
    n = Image.effect_noise((max(1, size // cell), max(1, size // cell)), sigma)
    return n.resize((size, size), Image.BICUBIC) if cell > 1 else n


def _grain(base, sigma, cell=1, amount=1.0):
    n = _noise(base.size[0], sigma, cell)
    if amount != 1.0:
        n = n.point(lambda v: int(128 + (v - 128) * amount))
    return ImageChops.add(base, Image.merge("RGB", [n] * 3), 1.0, -128)


def _rim_text(S, s, text_, centre_deg, radius, px, track, top, k=K):
    """Mask of lettering set on a circle; `top` letters read clockwise, otherwise counter-clockwise."""
    f = font("SpaceGrotesk", px * s * k, wght=700)
    widths = [f.getlength(ch) for ch in text_]
    gap = track * s * k
    total = sum(widths) + gap * (len(text_) - 1)
    r = radius * s * k
    out = Image.new("L", (S * k, S * k), 0)
    cap = f.getbbox("H")
    x = -total / 2
    c = S * k / 2
    for ch, w in zip(text_, widths):
        ang = math.degrees((x + w / 2) / r)
        a = centre_deg + ang if top else centre_deg - ang
        x += w + gap
        if ch == " ":
            continue
        side = int(px * s * k * 2)
        tile = Image.new("L", (side, side), 0)
        ImageDraw.Draw(tile).text((side / 2 - w / 2, side / 2 - (cap[1] + cap[3]) / 2), ch, font=f, fill=255,
                                  stroke_width=max(1, round(0.12 * s * k)), stroke_fill=255)
        rot = a if top else a - 180
        tile = tile.rotate(-rot, resample=Image.BICUBIC)
        gx, gy = polar(c, c, r, a)
        box = (round(gx - side / 2), round(gy - side / 2))
        region = out.crop((box[0], box[1], box[0] + side, box[1] + side))
        out.paste(ImageChops.lighter(region, tile), box)
    return out


# ---------------------------------------------------------------- bezel

def _blocks(S, s):
    """Masks: diagonal guard blocks, their raised plateaus, side guards and their ridges."""
    blocks, bd = _mask(S)
    plate, pd = _mask(S)
    side, sd = _mask(S)
    ridge, rd = _mask(S)
    for a in (45, 135, 225, 315):
        bd.polygon(_sector(S, s, [(177, a - 8.5), (182, a - 10.5), (197, a - 12.5), (232, a - 11),
                                  (232, a + 11), (197, a + 12.5), (182, a + 10.5), (177, a + 8.5)]), fill=255)
        pd.polygon(_sector(S, s, [(181.5, a - 6.5), (186, a - 8.5), (213, a - 9.0), (232, a - 7),
                                  (232, a + 7), (213, a + 9.0), (186, a + 8.5), (181.5, a + 6.5)]), fill=255)
    for a in (90, 270):
        sd.polygon(_sector(S, s, [(186, a - 17), (190, a - 19), (232, a - 17.5), (232, a + 17.5), (190, a + 19), (186, a + 17)]), fill=255)
        for sg in (-1, 1):
            rd.polygon(_sector(S, s, [(189, a + sg * 6), (189, a + sg * 14), (195, a + sg * 16), (232, a + sg * 13.5),
                                      (232, a + sg * 5.0), (197, a + sg * 4.5)]), fill=255)
        rd.polygon(_sector(S, s, [(202, a - 6), (202, a + 6), (211, a + 6), (211, a - 6)]), fill=255)
    return blocks, plate, side, ridge


def _screw(base, cx, cy, r, turn, k=K):
    """Polished hex-socket screw seated in a countersink (base is at k scale)."""
    cx, cy, r = cx * k, cy * k, r * k
    n = round(r * 3.2)
    ox, oy = round(cx - n / 2), round(cy - n / 2)
    tile = base.crop((ox, oy, ox + n, oy + n))
    c = n / 2

    def disc(rad, dx=0.0, dy=0.0):
        m = Image.new("L", (n, n), 0)
        ImageDraw.Draw(m).ellipse([c - rad + dx, c - rad + dy, c + rad + dx, c + rad + dy], fill=255)
        return m
    # countersink: dark well, lit on its lower right lip
    _paint(tile, _blur(disc(r * 1.3, r * 0.12, r * 0.12), r * 0.06), (105, 110, 118), 0.8)
    _paint(tile, _blur(disc(r * 1.27, -r * 0.05, -r * 0.05), r * 0.03), (4, 4, 5))
    # head: polished steel, a sweep of highlights
    head = Image.new("L", (n, n), 0)
    hd = ImageDraw.Draw(head)
    for i in range(180):
        a = i * 2
        th = math.radians(a + 90 + 45)
        v = 128 + 62 * math.cos(2 * th) + 48 * math.cos(th + math.pi)
        hd.pieslice([0, 0, n, n], a - 90, a - 87, fill=int(max(40, min(235, v))))
    head = _blur(head, r * 0.05)
    tile.paste(Image.merge("RGB", [head, head, _scale(head, 1.04)]), (0, 0), disc(r))
    # flat crown with a diagonal polish
    grad = Image.linear_gradient("L").resize((n * 2, n * 2)).rotate(-45).crop((n // 2, n // 2, n // 2 + n, n // 2 + n))
    crown = grad.point(lambda v: int(max(60, min(225, 148 - (v - 128) * 1.1))))
    tile.paste(Image.merge("RGB", [crown, crown, _scale(crown, 1.04)]), (0, 0), disc(r * 0.76))
    ring = ImageDraw.Draw(tile)
    ring.arc([c - r * 0.76, c - r * 0.76, c + r * 0.76, c + r * 0.76], 150, 300, fill=(238, 240, 244), width=max(1, round(r * 0.08)))
    ring.arc([c - r * 0.76, c - r * 0.76, c + r * 0.76, c + r * 0.76], -30, 120, fill=(62, 64, 70), width=max(1, round(r * 0.08)))

    def hexagon(rad, dx=0.0, dy=0.0):
        m = Image.new("L", (n, n), 0)
        ImageDraw.Draw(m).polygon([(c + dx + rad * math.cos(math.radians(turn + i * 60)),
                                    c + dy + rad * math.sin(math.radians(turn + i * 60))) for i in range(6)], fill=255)
        return m
    _paint(tile, hexagon(r * 0.55, r * 0.07, r * 0.07), (240, 242, 246))
    _paint(tile, hexagon(r * 0.55, -r * 0.03, -r * 0.03), (22, 23, 26))
    inner = ImageChops.multiply(hexagon(r * 0.55, -r * 0.03, -r * 0.03), hexagon(r * 0.55, r * 0.2, r * 0.22))
    _paint(tile, _blur(inner, r * 0.05), (66, 68, 74))
    base.paste(tile, (ox, oy))


def bezel_art(S, lettering=True):
    """Opaque background: resin bezel, flange, ring groove with the unlit segments."""
    s = S / 438
    N = S * K
    c = S / 2
    p = s * K           # one design pixel
    # ---- albedo: resin with a soft light from the upper left
    grad = Image.linear_gradient("L").resize((N * 2, N * 2)).rotate(-45).crop((N // 2, N // 2, N // 2 + N, N // 2 + N))
    lum = grad.point(lambda v: int(max(24, min(76, 46 - (v - 128) * 0.30))))
    base = Image.merge("RGB", [lum, _scale(lum, 1.015), _scale(lum, 1.07)])

    blocks, plate, side, ridge = _blocks(S, s)
    outer, body = _disc(S, 219 * s), _disc(S, R_FLANGE * s)

    # ---- height map of the moulding
    height = Image.new("L", (N, N), 0)
    height.paste(70, (0, 0), _disc(S, 217 * s))
    height.paste(100, (0, 0), _disc(S, 213 * s))
    for a0 in (0, 180):
        m, d = _mask(S)
        d.polygon(_sector(S, s, [(188.5, a0 + t) for t in range(-32, 33, 4)] + [(212, a0 + t) for t in range(32, -33, -4)]), fill=255)
        height.paste(132, (0, 0), m)
        _paint(base, m, (50, 51, 55), 0.55)
        _shadow(base, m, 2 * p, 3 * p, 2.5 * p, 0.5, outer)
    # knurled pusher ribs and seams between the guards
    ribs, rd = _mask(S)
    for a in (65, 115, 245, 295):
        for j in range(-2, 3):
            t = a + j * 2.3
            rd.polygon(_sector(S, s, [(208, t - 0.65), (232, t - 0.65), (232, t + 0.65), (208, t + 0.65)]), fill=255)
    height.paste(170, (0, 0), ribs)
    _shadow(base, ribs, 1.4 * p, 1.8 * p, 1.2 * p, 0.7, outer)
    for m, lvl, lift in ((side, 150, 0.035), (ridge, 200, 0.05), (blocks, 180, 0.035), (plate, 230, 0.06)):
        _shadow(base, m, 3.2 * p, 4.4 * p, 2.2 * p, 1.5, outer)
        # a dark seam where the guard meets the case
        seam = ImageChops.subtract(m.filter(ImageFilter.MaxFilter(2 * round(0.9 * p) + 1)), m)
        _paint(base, ImageChops.multiply(seam, outer), (0, 0, 0), 0.8)
        height.paste(lvl, (0, 0), m)
        _paint(base, m, (255, 255, 255), lift)
        # each face has its own fall of light: a soft catch along its upper left
        catch = ImageChops.subtract(m, _blur(ImageChops.offset(m, round(6 * p), round(7 * p)), 4 * p))
        _paint(base, ImageChops.multiply(catch, m), (186, 194, 208), 0.20)
        under = ImageChops.subtract(m, _blur(ImageChops.offset(m, round(-5 * p), round(-6 * p)), 4 * p))
        _paint(base, ImageChops.multiply(under, m), (0, 0, 0), 0.30)
    height.paste(0, (0, 0), body)

    _bevel(base, height, 3.4 * p, 2.4 * p, 0.75, 1.1, (150, 158, 172))   # rounded shoulders
    _bevel(base, height, 1.2 * p, 0.5 * p, 1.5, 1.6)                 # crisp edges
    # ---- embossed lettering
    for text_, ang, rad, px, top in (("SHOCK RESIST", 0, 200.4, 19.5, True), ("WR 20BAR", 180, 200.4, 19.5, False)) if lettering else ():
        m = _rim_text(S, s, text_, ang, rad, px, 1.9, top)
        _shadow(base, m, 1.5 * p, 2.0 * p, 0.9 * p, 0.95)
        _paint(base, m, (132, 136, 144))
        _bevel(base, m, 0.75 * p, 0.3 * p, 0.85, 0.75, (238, 242, 248))

    # ---- grain and the fall of the edge
    base = _grain(base, 14, 1, 0.55)
    base = _grain(base, 22, 3, 0.20)
    edge = ImageChops.subtract(outer, _blur(_disc(S, 215 * s), 3 * p))
    _paint(base, edge, (0, 0, 0), 0.55)

    for i, a in enumerate((45, 135, 225, 315)):
        x, y = polar(c, c, 199.5 * s, a)
        _screw(base, x, y, 12.4 * s, (12, 41, 3, 27)[i])

    # ---- the flange: matte black, stepped down inside the bezel
    lip = ImageChops.subtract(_disc(S, (R_FLANGE + 1.8) * s), body)
    lip = ImageChops.subtract(lip, blocks)
    shine = ImageChops.multiply(lip, ImageChops.invert(grad).point(lambda v: max(0, min(255, (v - 96) * 4))))
    _paint(base, lip, (3, 3, 4), 0.8)
    _paint(base, ImageChops.offset(shine, 0, 0), (120, 126, 136), 0.0)
    far = ImageChops.multiply(lip, grad.point(lambda v: max(0, min(255, (v - 120) * 4))))
    _paint(base, far, (118, 124, 134), 0.8)
    face = _grain(Image.new("RGB", (N, N), (17, 17, 19)), 12, 1, 0.45)
    base.paste(face, (0, 0), body)
    cast = ImageChops.subtract(body, _blur(ImageChops.offset(body, round(4 * p), round(5 * p)), 3 * p))
    _paint(base, ImageChops.multiply(cast, body), (0, 0, 0), 0.9)

    d = ImageDraw.Draw(base)

    def poly(pts, fill):
        d.polygon(_sector(S, s, pts), fill=fill)
    for a in (30, 90, 150, 180, 210, 270, 330):
        w = 1.0 if a % 90 else 1.5
        poly([(172.5, a - w), (180.5, a - w), (180.5, a + w), (172.5, a + w)], (148, 150, 156))
    for sg in (-1, 1):                       # the double triangle at 12
        poly([(181.5, sg * 0.5), (181.5, sg * 3.9), (172.0, sg * 1.7)], (188, 190, 196))
    for text_, ang, top in (("LIGHT", 60, True), ("MODE", 300, True), ("SET", 120, False), ("ADJUST", 240, False)) if lettering else ():
        m = _rim_text(S, s, text_, ang, 176.6, 11.6, 0.7, top)
        _paint(base, m, (158, 161, 168))

    # ---- ring groove and unlit segments
    groove = ImageChops.subtract(_disc(S, (R_RING1 + 1.6) * s), _disc(S, (R_RING0 - 1.6) * s))
    base.paste(Image.new("RGB", (N, N), GROOVE), (0, 0), groove)
    band = ImageChops.subtract(_disc(S, R_RING1 * s), _disc(S, R_RING0 * s))
    _paint(base, band, (44, 44, 47))
    _paint(base, ring_gaps_mask(S), GROOVE)
    base.paste((0, 0, 0), (0, 0), _disc(S, (R_GLASS + 1.5) * s))
    return base.resize((S, S), Image.LANCZOS).convert("RGBA")


def ring_gaps_mask(S, k=K):
    s = S / 438
    c = S / 2 * k
    m, d = _mask(S, k)
    for i in range(24):
        a = math.radians(i * 15)
        ux, uy = math.sin(a), -math.cos(a)
        r0, r1, w = (R_RING0 - 2.6) * s * k, (R_RING1 + 2.6) * s * k, 1.35 * s * k
        d.polygon([(c + ux * r0 - uy * w, c + uy * r0 + ux * w), (c + ux * r1 - uy * w, c + uy * r1 + ux * w),
                   (c + ux * r1 + uy * w, c + uy * r1 - ux * w), (c + ux * r0 + uy * w, c + uy * r0 - ux * w)], fill=255)
    return m


def ring_top(S):
    """Gaps over the live arc, plus the bevel that seats the segments in their groove."""
    s = S / 438
    out = Image.new("RGBA", (S * K, S * K), (0, 0, 0, 0))
    gaps = ring_gaps_mask(S)
    out.paste(GROOVE + (255,), (0, 0), gaps)
    for r0, r1, col in ((R_RING0 - 0.2, R_RING0 + 1.3, (0, 0, 0, 90)), (R_RING1 - 1.0, R_RING1 + 0.2, (255, 255, 255, 55))):
        band = ImageChops.subtract(_disc(S, r1 * s), _disc(S, r0 * s))
        band = ImageChops.subtract(band, gaps)
        lay = Image.new("RGBA", out.size, col[:3] + (0,))
        lay.putalpha(_scale(band, col[3] / 255))
        out.alpha_composite(lay)
    return out.resize((S, S), Image.LANCZOS)


def ring_smoke(S):
    """Always-on battery ring: black over the segment gaps, and half black over the lit amber between them."""
    s = S / 438
    band = ImageChops.subtract(_disc(S, (R_RING1 + 0.5) * s), _disc(S, (R_RING0 - 0.5) * s))
    m = ImageChops.lighter(_scale(band, 0.6), ring_gaps_mask(S))
    return tint(m.resize((S, S), Image.LANCZOS), (0, 0, 0))


# ---------------------------------------------------------------- LCD

def glass_art(S):
    """Greyscale LCD pane (tinted live): grain, a soft pool of light and darker towards the rim."""
    s = S / 438
    lum = Image.radial_gradient("L").resize((S, S)).point(lambda v: int(255 - 60 * min(1.0, v / 190) ** 2.2))
    n = Image.effect_noise((S, S), 9).point(lambda v: int(128 + (v - 128) * 0.7))
    lum = ImageChops.add(lum, n, 1.0, -130)
    a = _disc(S, R_GLASS * s).resize((S, S), Image.LANCZOS)
    return Image.merge("RGBA", [lum, lum, lum, a])


def _panel_pts(S, s, top):
    """The dark trapezoid at the top (or bottom) of the pane, with rounded shoulders."""
    c = S / 2
    pts = [(-84, -150), (84, -150), (83, -140), (58, -108), (52, -103), (44, -101), (-44, -101), (-52, -103), (-58, -108), (-83, -140)]
    if not top:
        pts = [(-86, 150), (86, 150), (85, 140), (60, 108), (54, 104), (46, 102), (-46, 102), (-54, 104), (-60, 108), (-85, 140)]
    return [((c + x * s) * K, (c + y * s) * K) for x, y in pts]


def panels_art(S):
    """Untinted shading on the pane: trapezoid panels, the recess shadow and a thin metal lip."""
    s = S / 438
    N = S * K
    p = s * K
    out = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    inside = _disc(S, R_GLASS * s)
    for top in (True, False):
        m, d = _mask(S)
        d.polygon(_panel_pts(S, s, top), fill=255)
        m = ImageChops.multiply(m, _disc(S, (R_GLASS - 5) * s))
        for mask, col, a in ((m, (130, 138, 146), 0.20), (ImageChops.subtract(m, ImageChops.offset(m, 0, round(1.4 * p))), (210, 218, 226), 0.30),
                             (ImageChops.subtract(m, ImageChops.offset(m, 0, -round(1.4 * p))), (0, 0, 0), 0.55)):
            lay = Image.new("RGBA", (N, N), col + (0,))
            lay.putalpha(_scale(mask, a))
            out.alpha_composite(lay)
    shade = ImageChops.subtract(inside, _blur(ImageChops.offset(inside, round(5 * p), round(7 * p)), 4 * p))
    lay = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    lay.putalpha(_scale(ImageChops.multiply(shade, inside), 0.6))
    out.alpha_composite(lay)
    d = ImageDraw.Draw(out)
    c, r = N / 2, (R_GLASS + 1.2) * p
    box = [c - r, c - r, c + r, c + r]
    d.arc(box, 0, 360, fill=(34, 36, 40, 255), width=round(2.0 * p))
    d.arc(box, -20, 110, fill=(108, 114, 124, 255), width=round(1.3 * p))
    d.arc(box, 15, 75, fill=(168, 176, 188, 255), width=round(1.3 * p))
    return out.resize((S, S), Image.LANCZOS)


def lines_art(S):
    s = S / 438
    im, d = canvas(S, K)
    c = S / 2

    def P(x, y):
        return ((c + x * s) * K, (c + y * s) * K)
    w = round(2.0 * s * K)
    d.line([P(-142, -58), P(-130, -49), P(130, -49), P(142, -58)], fill=(255, 255, 255, 255), width=w, joint="curve")
    d.line([P(-142, 61), P(-130, 52), P(130, 52), P(142, 61)], fill=(255, 255, 255, 255), width=w, joint="curve")
    return down(im, S)


def reflection_art(S):
    """A faint diagonal glint across the upper left of the crystal."""
    s = S / 438
    N = S * 2
    m = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(m)

    def P(*pts):
        return [((S / 2 + x * s) * 2, (S / 2 + y * s) * 2) for x, y in pts]
    d.polygon(P((-170, -12), (10, -172), (58, -172), (-170, 34)), fill=30)
    d.polygon(P((-170, 46), (74, -172), (84, -172), (-170, 56)), fill=10)
    m = _blur(m, 1.2 * s * 2)
    fall = Image.linear_gradient("L").resize((N * 2, N * 2)).rotate(-45).crop((N // 2, N // 2, N // 2 + N, N // 2 + N))
    m = ImageChops.multiply(m, fall.point(lambda v: max(0, min(255, int(255 - (v - 40) * 1.6)))))
    top = _blur(ImageChops.subtract(_disc(S, (R_GLASS - 3) * s, 2), ImageChops.offset(_disc(S, (R_GLASS - 3) * s, 2), round(5 * s), round(9 * s))), 3 * s)
    m = ImageChops.add(m, _scale(top, 0.09))
    m = ImageChops.multiply(m, _disc(S, (R_GLASS - 1) * s, 2)).resize((S, S), Image.LANCZOS)
    return tint(m, (214, 230, 255))


# ---------------------------------------------------------------- seven segments

SEGS = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abfgcd"}


def segment_polys(w, h, t, gap):
    """The seven segments of a w x h figure, stroke t, with mitred gaps."""
    m = h / 2
    ht = t / 2

    def horiz(y, x0, x1):
        return [(x0, y), (x0 + ht, y - ht), (x1 - ht, y - ht), (x1, y), (x1 - ht, y + ht), (x0 + ht, y + ht)]

    def vert(x, y0, y1):
        return [(x, y0), (x + ht, y0 + ht), (x + ht, y1 - ht), (x, y1), (x - ht, y1 - ht), (x - ht, y0 + ht)]

    def outer_h(top):
        y0, y1 = (0, t) if top else (h, h - t)
        return [(gap, y0), (w - gap, y0), (w - t - gap * 0.4, y1), (t + gap * 0.4, y1)]

    def outer_v(left, y0, y1):
        x0, x1 = (0, t) if left else (w, w - t)
        if y0 == 0:
            return [(x0, gap), (x1, t + gap * 0.4), (x1, y1 - ht - gap * 0.3), (x0 + (x1 - x0) / 2, y1 - gap * 0.3), (x0, y1 - ht * 0.7 - gap * 0.3)]
        return [(x0, y0 + ht * 0.7 + gap * 0.3), (x0 + (x1 - x0) / 2, y0 + gap * 0.3), (x1, y0 + ht + gap * 0.3), (x1, h - t - gap * 0.4), (x0, h - gap)]
    return {"a": outer_h(True), "d": outer_h(False), "g": horiz(m, ht + gap, w - ht - gap),
            "f": outer_v(True, 0, m), "b": outer_v(False, 0, m), "e": outer_v(True, m, h), "c": outer_v(False, m, h)}


def seg_glyph(which, adv, w, h, t, gap, k=8):
    """One slanted figure as a white RGBA image adv x h."""
    m = Image.new("L", (adv * k, h * k), 0)
    d = ImageDraw.Draw(m)
    polys = segment_polys(w, h, t, gap)
    for name in which:
        d.polygon([((x + SLANT * (h - y)) * k, y * k) for x, y in polys[name]], fill=255)
    return tint(m.resize((adv, h), Image.LANCZOS), (255, 255, 255))


def seg_font(name, adv, w, h, t, gap, extra=()):
    """BitmapFont of figures with one shared advance. '!' is a blank of the same advance."""
    imgs, rows = {}, []
    glyphs = [(str(n), seg_glyph(SEGS[n], adv, w, h, t, gap)) for n in range(10)]
    glyphs.append(("!", Image.new("RGBA", (adv, h), (0, 0, 0, 0))))
    glyphs += list(extra)
    for ch, im in glyphs:
        key = f"{name}_{ord(ch):x}"
        imgs[key] = im
        rows.append(f'<Character name="{ch}" resource="{key}" width="{im.width}" height="{h}"/>')
    return imgs, f'<BitmapFont name="{name}">' + "".join(rows) + "</BitmapFont>"


def dash_glyph(adv, w, h, t, k=8):
    m = Image.new("L", (adv * k, h * k), 0)
    y = h / 2
    x = SLANT * y
    ImageDraw.Draw(m).polygon([(v * k, u * k) for v, u in ((x, y), (x + t / 2, y - t / 2), (x + w - t / 2, y - t / 2), (x + w, y),
                                                        (x + w - t / 2, y + t / 2), (x + t / 2, y + t / 2))], fill=255)
    return tint(m.resize((adv, h), Image.LANCZOS), (255, 255, 255))


# ---------------------------------------------------------------- dot-matrix letters (5 x 7)

DOTS = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "11111 00100 00100 00100 00100 00100 11111", "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 11001 10101 10011 10011 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001", "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100", "Z": "11111 00001 00010 00100 01000 10000 11111",
    # Cyrillic shapes that differ from the Latin ones (Russian, Ukrainian, Bulgarian day names)
    "Б": "11111 10000 10000 11110 10001 10001 11110", "Д": "00110 01010 01010 01010 01010 11111 10001",
    "Н": "10001 10001 10001 11111 10001 10001 10001", "П": "11111 10001 10001 10001 10001 10001 10001",
    "Ч": "10001 10001 10001 01111 00001 00001 00001",
    ".": "00000 00000 00000 00000 00000 01100 01100",
}
ALIASES = {"В": "B", "Р": "P", "С": "C", "Т": "T"}
ACCENTS = {"A": "ÀÁÂÄÃÅĄ", "C": "ÇĆČ", "D": "ĎĐ", "E": "ÈÉÊËĘĚ", "I": "ÌÍÎÏİ", "L": "ŁĽ", "N": "ÑŃŇ", "O": "ÒÓÔÖÕØŐ",
           "R": "Ř", "S": "ŚŠŞȘ", "T": "ŤŢȚ", "U": "ÙÚÛÜŮŰ", "Y": "Ý", "Z": "ŹŻŽ"}


def dot_glyph(rows, adv, h, pitch, k=8):
    """Square LCD dots on a 5 x 7 grid, centred vertically in an adv x h image."""
    m = Image.new("L", (adv * k, h * k), 0)
    d = ImageDraw.Draw(m)
    y0 = (h - 7 * pitch) / 2
    for j, line in enumerate(rows.split()):
        for i, v in enumerate(line):
            if v == "1":
                x, y = i * pitch, y0 + j * pitch
                d.rectangle([x * k, y * k, (x + pitch * 0.88) * k - 1, (y + pitch * 0.88) * k - 1], fill=255)
    return tint(m.resize((adv, h), Image.LANCZOS), (255, 255, 255))


def day_font(name, adv, h, pitch):
    """Capitals only: lower case, accented and Cyrillic characters all point at a capital's bitmap."""
    imgs, rows = {}, []
    table = {}
    for ch, pat in DOTS.items():
        key = f"{name}_{ord(ch):x}"
        imgs[key] = dot_glyph(pat, adv, h, pitch)
        table[ch] = key
    for ch, base in ALIASES.items():
        table[ch] = table[base]
    for base, group_ in ACCENTS.items():
        for ch in group_:
            table[ch] = table[base]
    for ch, key in list(table.items()):
        low = ch.lower()
        if len(low) == 1 and low not in table:
            table[low] = key
    for ch, key in table.items():
        rows.append(f'<Character name="{ch}" resource="{key}" width="{adv}" height="{h}"/>')
    return imgs, f'<BitmapFont name="{name}">' + "".join(rows) + "</BitmapFont>"


# ---------------------------------------------------------------- layout

def layout(S):
    s = S / 438
    R = lambda v: max(1, round(v * s))
    L = {}
    # big time: advance, figure width, height, stroke, gap
    L["big"] = (R(56), R(46), R(88), R(11.2), 1.5 * s)
    L["sec"] = (R(24), R(19), R(34), R(5.0), 0.9 * s)
    L["sm"] = (R(22), R(16), R(31), R(4.4), 0.8 * s)
    L["colon_w"] = R(20)
    L["ty"] = round(S / 2 - L["big"][2] / 2 + 1 * s)
    # seconds sit alone under the time, in the lower panel, so the time itself can take the centre line
    L["sx"] = round(S / 2 - (L["sec"][0] + L["sec"][1] + SLANT * L["sec"][2]) / 2)
    L["sy"] = round(S / 2 + 109 * s)
    # top row: weekday right-aligned, then the date
    L["pitch"] = 4 * s
    L["day_adv"] = R(23)
    L["dash"] = R(15)
    datew = 4 * L["sm"][0] + L["dash"]
    total = 3 * L["day_adv"] + R(9) + datew
    x = round(S / 2 - total / 2 + 2 * s)
    L["day_end"] = x + 3 * L["day_adv"]
    L["datex"], L["datew"] = L["day_end"] + R(9), datew
    L["topy"] = round(S / 2 - 90 * s)
    # bottom row: step cells (four, or five from 10 000) and the battery, centred as one group
    L["ic_w"], L["ic_h"] = R(46), R(24)
    L["rows"] = {}
    for n in (4, 5):
        stw = n * L["sm"][0]
        x = round(S / 2 - (stw + R(16) + L["ic_w"]) / 2)
        L["rows"][n] = (x, stw, x + stw + R(16))
    L["boty"] = round(S / 2 + 62 * s)
    L["icy"] = L["boty"] + (L["sm"][2] - L["ic_h"]) // 2
    return L


def time_cells(S, L, digits, lead1):
    """x of the hour, colon and minutes so that what is lit sits on the centre line. A leading 1 only lights
    the right side of its cell, so the group moves left by half of the dark part."""
    adv, fig, h, stroke, _ = L["big"]
    ink = (digits - 1) * adv + L["colon_w"] + fig + SLANT * h
    x = S / 2 - ink / 2 - ((fig - stroke) / 2 if lead1 else 0)
    hx = round(x)
    cx = hx + (digits - 2) * adv
    return hx, cx, cx + L["colon_w"]


def time_ghost(S, L, digits, lead1):
    """Unlit segments under the big time. The hour tens of a 1 is a two-segment cell, as on a real LCD."""
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    hx, cx, mx = time_cells(S, L, digits, lead1)
    eight = seg_glyph(SEGS[8], *L["big"])
    one = seg_glyph(SEGS[1], *L["big"])
    adv = L["big"][0]
    for i in range(digits - 2):
        out.alpha_composite(one if (lead1 and i == 0) else eight, (hx + i * adv, L["ty"]))
    for i in range(2):
        out.alpha_composite(eight, (mx + i * adv, L["ty"]))
    out.alpha_composite(colon_art(S, L), (cx, L["ty"]))
    return out


def row_ghost(S, L, n):
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sm = seg_glyph(SEGS[8], *L["sm"])
    for i in range(n):
        out.alpha_composite(sm, (L["rows"][n][0] + i * L["sm"][0], L["boty"]))
    return out


def ghost_art(S, L):
    """Every segment and dot unlit, exactly where the live glyphs land (white, tinted live)."""
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sec = seg_glyph(SEGS[8], *L["sec"])
    sm = seg_glyph(SEGS[8], *L["sm"])
    for i in range(2):
        out.alpha_composite(sec, (L["sx"] + i * L["sec"][0], L["sy"]))
    dx = L["datex"]
    adv = L["sm"][0]
    for off in (0, adv, 2 * adv + L["dash"], 3 * adv + L["dash"]):
        out.alpha_composite(sm, (dx + off, L["topy"]))
    cell = dot_glyph(" ".join(["11111"] * 7), L["day_adv"], L["sm"][2], L["pitch"])
    for i in range(3):
        out.alpha_composite(cell, (L["day_end"] - (3 - i) * L["day_adv"], L["topy"]))
    return out


def colon_art(S, L):
    w, h = L["colon_w"], L["big"][2]
    k = 8
    s = S / 438
    m = Image.new("L", (w * k, h * k), 0)
    d = ImageDraw.Draw(m)
    r = 5.2 * s
    for fy in (0.30, 0.70):
        y = h * fy
        x = w / 2 - 1 * s + SLANT * (h - y) - 1.5 * s
        cut = r * 0.45
        d.polygon([(v * k, u * k) for v, u in ((x - cut, y - r), (x + cut, y - r), (x + r, y - cut), (x + r, y + cut),
                                               (x + cut, y + r), (x - cut, y + r), (x - r, y + cut), (x - r, y - cut))], fill=255)
    return tint(m.resize((w, h), Image.LANCZOS), (255, 255, 255))


def icon_art(S, L):
    """Battery outline, and one slice of its fill."""
    s = S / 438
    w, h = L["ic_w"], L["ic_h"]
    k = 8
    m = Image.new("L", (w * k, h * k), 0)
    d = ImageDraw.Draw(m)
    nub = 4 * s
    d.rounded_rectangle([0, 0, (w - nub) * k - 1, h * k - 1], radius=4.5 * s * k, outline=255, width=round(3 * s * k))
    d.rounded_rectangle([(w - nub - 0.5) * k, h * 0.30 * k, w * k - 1, h * 0.70 * k], radius=1.5 * s * k, fill=255)
    outline = tint(m.resize((w, h), Image.LANCZOS), (255, 255, 255))
    inset = round(5 * s)
    inner_w = w - round(nub) - 2 * inset
    return outline, inset, inner_w, h - 2 * inset


def pm_art(S):
    s = S / 438
    pitch = 2.6 * s
    adv, h = round(16 * s), round(20 * s)
    out = Image.new("RGBA", (2 * adv, h), (0, 0, 0, 0))
    out.alpha_composite(dot_glyph(DOTS["P"], adv, h, pitch), (0, 0))
    out.alpha_composite(dot_glyph(DOTS["M"], adv, h, pitch), (adv, 0))
    return out


def aod_art(S):
    """Always-on: the lit case (without lettering) in a dark room. A lamp at the upper left leaves a soft catch
    on the shoulders of the guards and the bezel and on the four steel screws; everything else is black."""
    s = S / 438
    c = S / 2
    case = bezel_art(S, lettering=False).convert("RGB")
    blocks, plate, side, _ = _blocks(S, s)
    outer = _disc(S, 217 * s)

    def shoulder(m, depth):
        """Soft crescent inside the upper left edges of a moulding, of no constant width."""
        m = m.resize((S, S), Image.LANCZOS)
        away = _blur(ImageChops.offset(m, round(depth * s), round(depth * 1.2 * s)), depth * 0.6 * s)
        return ImageChops.multiply(ImageChops.subtract(m, away), m)

    light = shoulder(ImageChops.multiply(blocks, outer), 9)
    light = ImageChops.lighter(light, shoulder(ImageChops.multiply(plate, outer), 6))
    light = ImageChops.lighter(light, _scale(shoulder(ImageChops.multiply(side, outer), 8), 0.48))
    light = ImageChops.lighter(light, _scale(shoulder(outer, 6), 0.7))
    # the lamp: full at the upper left, almost nothing at the lower right
    fall = Image.linear_gradient("L").resize((S * 2, S * 2)).rotate(-45).crop((S // 2, S // 2, S // 2 + S, S // 2 + S))
    fall = fall.point(lambda v: max(0, min(255, round(255 - (v - 62) * 1.75))))
    resin = _blur(case, 0.6 * s).point(lambda v: min(255, max(0, round((v - 8) * 1.25))))
    out = Image.new("RGB", (S, S), (0, 0, 0))
    out.paste(resin, (0, 0), ImageChops.multiply(_scale(light, 1.3), fall))
    out = out.point(lambda v: min(255, max(0, round((v - 38) * 1.25))))     # the faint tail falls to true black
    nw, nd = _mask(S)                       # the guard right under the lamp also shows its face
    nd.polygon(_sector(S, s, [(150, 292), (240, 292), (240, 338), (150, 338)]), fill=255)
    face = ImageChops.multiply(shoulder(ImageChops.multiply(blocks, outer), 19), _blur(nw.resize((S, S), Image.LANCZOS), 3 * s))
    lift = Image.new("RGB", (S, S), (0, 0, 0))
    lift.paste(_blur(case, 0.6 * s).point(lambda v: min(255, round(v * 1.15))), (0, 0), face)
    out = ImageChops.lighter(out, lift)

    steel, d = _mask(S)
    for a in (45, 135, 225, 315):
        x, y = polar(c, c, 199.5 * s, a)
        d.ellipse([(x - 13 * s) * K, (y - 13 * s) * K, (x + 13 * s) * K, (y + 13 * s) * K], fill=255)
    marks, d = _mask(S)
    for a in (0, 30, 90, 150, 180, 210, 270, 330):
        d.polygon(_sector(S, s, [(171, a - 4), (182, a - 3), (182, a + 3), (171, a + 4)]), fill=255)
    art = lights_down(case.convert("RGBA"), level=0.76, black=0.2, sat=0.8).convert("RGB")
    lamp = fall.point(lambda v: 110 + v * 145 // 255)
    out.paste(art, (0, 0), ImageChops.multiply(steel.resize((S, S), Image.LANCZOS), lamp))
    out.paste(art, (0, 0), ImageChops.multiply(marks.resize((S, S), Image.LANCZOS), lamp))
    return out.convert("RGBA")


def _tinted(im, colour):
    rgb = hexrgb(colour)
    return Image.merge("RGBA", [c.point(lambda v, m=m: v * m // 255) for c, m in zip(im.split(), rgb + (255,))])


# ---------------------------------------------------------------- build

def build(S):
    s = S / 438
    c = S / 2
    L = layout(S)
    big, sec, sm = L["big"], L["sec"], L["sm"]

    imgs = {
        "bw_case": bezel_art(S),
        "bw_glass": glass_art(S),
        "bw_panels": panels_art(S),
        "bw_lines": lines_art(S),
        "bw_ghost": ghost_art(S, L),
        "bw_ringtop": ring_top(S),
        "bw_ringcut": ring_smoke(S),
        "bw_glint": reflection_art(S),
        "bw_dim": aod_art(S),
        "bw_colon": colon_art(S, L),
        "bw_pm": pm_art(S),
    }
    for digits in (3, 4):
        for lead1 in (False, True):
            imgs[f"bw_tg{digits}{int(lead1)}"] = time_ghost(S, L, digits, lead1)
    for n in (4, 5):
        imgs[f"bw_rg{n}"] = row_ghost(S, L, n)
    fonts = []
    for name, spec_, extra in (("bwbig", big, ()), ("bwsec", sec, ()),
                                        ("bwsm", sm, (("-", dash_glyph(L["dash"], L["dash"] - round(6 * s), sm[2], sm[3])),))):
        im_, xml = seg_font(name, *spec_, extra=extra)
        imgs.update(im_)
        fonts.append(xml)
    im_, xml = day_font("bwday", L["day_adv"], sm[2], L["pitch"])
    imgs.update(im_)
    fonts.append(xml)
    outline, inset, inner_w, inner_h = icon_art(S, L)
    imgs["bw_batt"] = outline
    slices = 15
    edges = [round(i * inner_w / slices) for i in range(slices + 1)]
    for i in range(slices):
        imgs[f"bw_cell{i}"] = Image.new("RGBA", (edges[i + 1] - edges[i], inner_h), (255, 255, 255, 255))

    # ---- XML helpers
    def pic(res, x, y, tintc=None, alpha_expr=None):
        im = imgs[res]
        t = f' tintColor="{tintc}"' if tintc else ""
        e = f'<Transform target="alpha" value="{xml_escape(alpha_expr)}"/>' if alpha_expr else ""
        return f'<PartImage x="{x}" y="{y}" width="{im.width}" height="{im.height}"{t}>{e}<Image resource="{res}"/></PartImage>'

    def lcd(x, y, w, h, template, params, fam, tintc, align="START"):
        p = "".join(f'<Parameter expression="{xml_escape(e)}"/>' for e in params)
        return (f'<PartText x="{x}" y="{y}" width="{w}" height="{h}" tintColor="{tintc}"><Text align="{align}">'
                f'<BitmapFont family="{fam}" size="{h}" color="#ffffffff"><Template>{template}{p}</Template></BitmapFont></Text></PartText>')

    hour = "([IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12])"
    mins = ["floor([MINUTE] / 10)", "[MINUTE] % 10"]

    def time_(digits, lead1, tintc, ghost, colon_alpha):
        hx, cx, mx = time_cells(S, L, digits, lead1)
        out = []
        if ghost:
            out.append(pic(f"bw_tg{digits}{int(lead1)}", 0, 0, ghost))
        if digits == 4:
            out.append(lcd(hx, L["ty"], 2 * big[0], big[2], "%d%d", [f"floor({hour} / 10)", f"{hour} % 10"], "bwbig", tintc))
        else:
            out.append(lcd(hx, L["ty"], big[0], big[2], "%d", [f"{hour} % 10"], "bwbig", tintc))
        out.append(lcd(mx, L["ty"], 2 * big[0], big[2], "%d%d", mins, "bwbig", tintc))
        out.append(pic("bw_colon", cx, L["ty"], tintc, colon_alpha))
        return out

    def by_hour(tintc, ghost=None, colon_alpha=None):
        """One layout per kind of hour: 1, 2 to 9, 10 to 19, and the rest."""
        real = "([IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12])"
        cases = [("one1", f"{real} == 1", 3, True), ("one", f"{real} < 10", 3, False), ("teen", f"{real} < 20", 4, True)]
        ex = "".join(f'<Expression name="{n}">{xml_escape(e)}</Expression>' for n, e, _, _ in cases)
        body = "".join(f'<Compare expression="{n}">{"".join(time_(d, one, tintc, ghost, colon_alpha))}</Compare>' for n, _, d, one in cases)
        return f'<Condition><Expressions>{ex}</Expressions>{body}<Default>{"".join(time_(4, False, tintc, ghost, colon_alpha))}</Default></Condition>'

    date_params = ["floor([MONTH] / 10)", "[MONTH] % 10", "floor([DAY] / 10)", "[DAY] % 10"]

    def date_(x, y, fam, tintc):
        return lcd(x, y, L["datew"], sm[2], "%d%d-%d%d", date_params, fam, tintc)

    ink, ring, glass_c, ghost_c, line_c, night = (cfg(i) for i in range(6))

    def day_(tintc):
        return lcd(L["day_end"] - 4 * L["day_adv"], L["topy"], 4 * L["day_adv"], sm[2], "%s", ["[DAY_OF_WEEK_S]"], "bwday", tintc, "END")
    seconds = lcd(L["sx"], L["sy"], 2 * sec[0], sec[2], "%d%d", ["floor([SECOND] / 10)", "[SECOND] % 10"], "bwsec", ink)
    def bottom(n):
        stx, stw, icx = L["rows"][n]
        out = [pic(f"bw_rg{n}", 0, 0, ghost_c),
               lcd(stx, L["boty"], stw, sm[2], "%d", ["clamp([STEP_COUNT], 0, 99999)"], "bwsm", ink, "END"),
               pic("bw_batt", icx, L["icy"], ink)]
        for i in range(slices):
            out.append(pic(f"bw_cell{i}", icx + inset + edges[i], L["icy"] + inset, ink,
                           f"[BATTERY_PERCENT] * {slices} > {i * 100} ? 255 : 0"))
        return "".join(out)
    bottom_row = (f'<Condition><Expressions><Expression name="five">{xml_escape("[STEP_COUNT] >= 10000")}</Expression></Expressions>'
                  f'<Compare expression="five">{bottom(5)}</Compare><Default>{bottom(4)}</Default></Condition>')
    pmx, pmy = round(c - imgs["bw_pm"].width / 2 + s), round(c - 134 * s)
    pm = pic("bw_pm", pmx, pmy, ink, "[IS_24_HOUR_MODE] ? 0 : ([HOUR_0_23] >= 12 ? 255 : 0)")

    def ring_arc(thick, alpha, mid=(R_RING0 + R_RING1) / 2):
        r = mid * s
        return (f'<PartDraw x="0" y="0" width="{S}" height="{S}" alpha="{alpha}">'
                f'<Transform target="alpha" value="{xml_escape(f"[BATTERY_PERCENT] > 0 ? {alpha} : 0")}"/>'
                f'<Arc centerX="{round(c)}" centerY="{round(c)}" width="{round(2 * r)}" height="{round(2 * r)}" startAngle="0" endAngle="0">'
                f'<Transform target="endAngle" value="clamp([BATTERY_PERCENT], 0, 100) * 3.6"/>'
                f'<Stroke color="{ring}" thickness="{thick * s:g}" cap="BUTT"/></Arc></PartDraw>')

    active = [
        pic("bw_case", 0, 0),
        ring_arc(R_RING1 - R_RING0, 255),
        pic("bw_ringtop", 0, 0),
        pic("bw_glass", 0, 0, glass_c),
        pic("bw_panels", 0, 0),
        pic("bw_lines", 0, 0, line_c),
        pic("bw_ghost", 0, 0, ghost_c),
        day_(ink),
        date_(L["datex"], L["topy"], "bwsm", ink),
        by_hour(ink, ghost_c, "[SECOND_MILLISECOND] - [SECOND] < 0.5 ? 255 : 40"),
        seconds,
        bottom_row,
        pm,
        pic("bw_glint", 0, 0),
    ]
    def dim(xml, alpha):
        return xml.replace("<PartText ", f'<PartText alpha="{alpha}" ').replace("<PartImage ", f'<PartImage alpha="{alpha}" ')

    ambient = [
        pic("bw_dim", 0, 0),
        ring_arc(2, 255, 167),
        pic("bw_ringcut", 0, 0),          # segment gaps, and a smoked glass that dims the amber
        dim(pic("bw_lines", 0, 0, line_c), 75),
        dim(by_hour(night), 215),
        dim(day_(night), 175),
        dim(date_(L["datex"], L["topy"], "bwsm", night), 175),
    ]
    scene = "\n    ".join([group("active", S, active, "active"), group("ambient", S, ambient, "ambient")])
    configs, strings = theme_config(THEMES, label="Colour")

    # ---- picker thumbnail (10:08:32, default theme)
    dg, rc, gc, hc, lc, _ = THEMES[0][1]
    prev = imgs["bw_case"].copy()
    arc_, d = canvas(S, K)
    r = R_RING1 * s
    d.arc([(c - r) * K, (c - r) * K, (c + r) * K, (c + r) * K], -90, -90 + 270, fill=hexrgb(rc) + (255,), width=round((R_RING1 - R_RING0) * s * K))
    prev.alpha_composite(down(arc_, S))
    prev.alpha_composite(imgs["bw_ringtop"])
    for key, col in (("bw_glass", gc), ("bw_panels", None), ("bw_lines", lc), ("bw_ghost", hc)):
        prev.alpha_composite(_tinted(imgs[key], col) if col else imgs[key])

    def run(fam, text_, x, y, col):
        for ch in text_:
            g = imgs[f"{fam}_{ord(ch):x}"]
            prev.alpha_composite(_tinted(g, col), (x, y))
            x += g.width
    run("bwday", "FRI", L["day_end"] - 3 * L["day_adv"], L["topy"], dg)
    run("bwsm", "12-25", L["datex"], L["topy"], dg)
    hx, cx, mx = time_cells(S, L, 4, True)
    prev.alpha_composite(_tinted(imgs["bw_tg41"], hc))
    run("bwbig", "10", hx, L["ty"], dg)
    run("bwbig", "08", mx, L["ty"], dg)
    run("bwsec", "32", L["sx"], L["sy"], dg)
    stx, _, icx = L["rows"][4]
    prev.alpha_composite(_tinted(imgs["bw_rg4"], hc))
    run("bwsm", "8426", stx, L["boty"], dg)
    for key, xy in (("bw_colon", (cx, L["ty"])), ("bw_batt", (icx, L["icy"]))):
        prev.alpha_composite(_tinted(imgs[key], dg), xy)
    for i in range(11):
        prev.alpha_composite(_tinted(imgs[f"bw_cell{i}"], dg), (icx + inset + edges[i], L["icy"] + inset))
    prev.alpha_composite(imgs["bw_glint"])

    return {"images": imgs, "scene": scene, "bitmap_fonts": "\n    ".join(fonts), "configs": configs,
            "strings": strings, "preview": circle_clip(prev).convert("RGB")}
