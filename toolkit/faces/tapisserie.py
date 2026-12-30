"""Tapisserie: a sport-luxury dress watch. The dial is a fine raised square-grid "waffle":
every square is a tiny four-sided pyramid, lit from the upper left, with a broad sheen
sweeping across it (Blue, Grey or Green, tinted live from one greyscale texture). Applied
white-gold batons with luminous inserts, a recessed flange with a printed minute track and a
polished rim, broad lume-inset baton hands that cast a true (non-rotating) shadow, a hairline
seconds hand and a date window at three. Seconds move with SECOND_GLIDE."""
from faces.lib import *
from faces.lib import _col
from faces.guilloche import night_hand

NAME = "Tapisserie"
CLOCK = "ANALOG"

# per colourway: dial tint, flange tint, printed minute-track ink, always-on waffle tint
THEMES = [
    ("Blue", ["#3f6fc0", "#2a4f90", "#dbe6f7", "#3f6fc0"]),
    ("Grey", ["#9aa0aa", "#6c727c", "#eceef2", "#6e747f"]),
    ("Green", ["#3a8a62", "#276348", "#d9efe3", "#358059"]),
]

LIGHT = (-0.5, -0.62, 0.6)
LUME = (228, 242, 210)
PITCH = 10  # px per waffle square (cell edges land on whole pixels around the centre)


# ------------------------------------------------------------------ small helpers

def _smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def _facet(n2, tilt=0.75):
    n = (n2[0] * tilt, n2[1] * tilt, math.sqrt(1 - tilt * tilt))
    ll = math.sqrt(sum(v * v for v in LIGHT))
    return max(0.0, min(1.0, 0.5 + 0.62 * sum(a * b for a, b in zip(n, LIGHT)) / ll))


def _g(b, lo=112, hi=252):
    v = int(lo + (hi - lo) * b)
    return (v, v, v, 255)


def _shadow(layer, dx, dy, blur, alpha):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, alpha), (dx, dy), layer.getchannel("A"))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    sh.alpha_composite(layer)
    return sh


def _silhouette(layer, blur, alpha):
    """Black, blurred copy of a layer's alpha: a shadow that the scene offsets itself."""
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, alpha), (0, 0), layer.getchannel("A"))
    return sh.filter(ImageFilter.GaussianBlur(blur))


def _ring_mask(S, r0, r1, k=3):
    c = S * k / 2
    m = Image.new("L", (S * k, S * k), 0)
    d = ImageDraw.Draw(m)
    d.ellipse([c - r1 * k, c - r1 * k, c + r1 * k, c + r1 * k], fill=255)
    d.ellipse([c - r0 * k, c - r0 * k, c + r0 * k, c + r0 * k], fill=0)
    return m.resize((S, S), Image.LANCZOS)


def _masked(im, mask):
    out = im.convert("RGBA")
    out.putalpha(mask)
    return out


def _dline(d, pts, fill, w):
    d.line([(x * SS, y * SS) for x, y in pts], fill=fill, width=max(1, int(w * SS)))


# ------------------------------------------------------------------ dial

def waffle_tile(P, k=10):
    """One pyramid: four shaded faces and a hairline valley around it, as a P x P greyscale tile."""
    n = P * k
    im = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(im)
    tones = {"top": 250, "left": 214, "right": 128, "bottom": 96}
    ctr = (n / 2, n / 2)
    pts = {"top": [(0, 0), (n, 0), ctr], "bottom": [(0, n), (n, n), ctr],
           "left": [(0, 0), (0, n), ctr], "right": [(n, 0), (n, n), ctr]}
    for key in ("left", "right", "top", "bottom"):
        d.polygon(pts[key], fill=tones[key])
    # ridges catch light: a fine bright line on the two lit edges, a dark valley on the far ones
    w = max(1, int(k * 0.14))
    d.line([(0, 0), ctr], fill=255, width=w)
    d.line([(n, 0), ctr], fill=190, width=w)
    d.line([(0, n), ctr], fill=150, width=w)
    d.line([(n, n), ctr], fill=64, width=w)
    v = max(1, int(k * 0.2))
    d.rectangle([0, 0, n - 1, v], fill=40)           # valley along each cell edge
    d.rectangle([0, 0, v, n - 1], fill=40)
    d.rectangle([0, n - 1 - v // 2, n - 1, n - 1], fill=22)
    d.rectangle([n - 1 - v // 2, 0, n - 1, n - 1], fill=22)
    return im.resize((P, P), Image.LANCZOS)


def dial(S):
    """Greyscale waffle: pyramid grid * a sheen across the dial * a vignette, with the dial
    stepping down into the flange (a soft shadow along the flange wall)."""
    c = S / 2
    tile = waffle_tile(PITCH)
    grid = Image.new("L", (S, S), 0)
    x0 = int(c - PITCH / 2)
    start = x0 - PITCH * (x0 // PITCH + 1)
    for gy in range(start, S, PITCH):
        for gx in range(start, S, PITCH):
            grid.paste(tile, (gx, gy))
    a0 = math.atan2(-1, -1)
    R = S * 0.46
    flange = S * 0.457

    def light(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy) / R
        a = math.atan2(dy, dx)
        lob = (0.5 + 0.5 * math.cos(a - a0)) ** 1.5       # broad fan of light from upper left
        v = 0.66 + 0.40 * lob * (0.45 + 0.55 * _smooth(0.0, 0.5, r))
        v *= 1 - 0.24 * _smooth(0.55, 1.0, r)
        # flange wall: the dial falls into shadow just inside the flange, deepest on the lit side
        wall = _smooth(flange - 20, flange - 1, math.hypot(dx, dy))
        v *= 1 - wall * (0.38 + 0.2 * (0.5 + 0.5 * math.cos(a - a0 - math.pi)))
        return (255 * min(1.3, v),) * 3
    lt = field(S, light, dither=0.0).convert("L")
    out = Image.new("L", (S, S))
    gp, lp, op = grid.load(), lt.load(), out.load()
    for y in range(S):
        for x in range(S):
            op[x, y] = min(255, int(gp[x, y] * lp[x, y] / 255 * 1.12))
    return _masked(out.convert("RGB"), _ring_mask(S, 0, S * 0.462))


def flange(S):
    """Smooth sloped flange ring (greyscale, tinted live) with polished inner and outer chamfers."""
    c = S / 2
    r0, r1 = S * 0.4565, S * 0.4905
    stops = [(0, "#8d8d8d"), (0.12, "#c4c4c4"), (0.25, "#7a7a7a"), (0.42, "#5a5a5a"), (0.58, "#8e8e8e"),
             (0.72, "#d6d6d6"), (0.84, "#f2f2f2"), (0.92, "#cfcfcf"), (1, "#8d8d8d")]
    base = conic(S, stops, start_deg=0, dither=0.8)
    lay, d = canvas(S)
    d.ellipse([(c - r0) * SS, (c - r0) * SS, (c + r0) * SS, (c + r0) * SS], outline=(255, 255, 255, 255), width=int(1.3 * SS))
    d.ellipse([(c - r1 + 1) * SS, (c - r1 + 1) * SS, (c + r1 - 1) * SS, (c + r1 - 1) * SS], outline=(20, 20, 20, 255), width=int(1.0 * SS))
    out = _masked(base, _ring_mask(S, r0, r1))
    out.alpha_composite(down(lay, S))
    return out


def rim(S):
    """Polished white-gold outer rim: a conic metal ring with a hairline dark gap inside."""
    c = S / 2
    r0, r1 = S * 0.4895, S * 0.5
    stops = [(0, "#7c818a"), (0.1, "#d8dce3"), (0.22, "#6a6f78"), (0.4, "#454950"), (0.55, "#8d939c"),
             (0.7, "#eef1f5"), (0.82, "#ffffff"), (0.92, "#cfd4db"), (1, "#7c818a")]
    base = conic(S, stops, start_deg=0, dither=0.8)
    out = _masked(base, _ring_mask(S, r0, r1))
    lay, d = canvas(S)
    d.ellipse([(c - r0) * SS, (c - r0) * SS, (c + r0) * SS, (c + r0) * SS], outline=(10, 10, 12, 255), width=int(0.9 * SS))
    out.alpha_composite(down(lay, S))
    return out


def track(S):
    """Printed minute track on the flange: white ink alpha, tinted live."""
    c = S / 2
    lay, d = canvas(S)
    ro, ri = S * 0.4855, S * 0.4655
    for m in range(60):
        five = m % 5 == 0
        a = m * 6
        x0, y0 = polar(c, c, ro, a)
        x1, y1 = polar(c, c, ri - (S * 0.004 if five else 0), a)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(255, 255, 255, 250 if five else 170), width=int((2.2 if five else 0.9) * SS))
    return down(lay, S)


# ------------------------------------------------------------------ applied indices

def _window_box(S):
    ww, wh = 38, 30
    cx = S / 2 + S * 0.381
    return round(cx - ww / 2), round(S / 2 - wh / 2), ww, wh


def _baton(d, dl, S, ang, r0, r1, w, lume=True):
    """One applied baton: two polished facets, a lit edge, and a luminous insert."""
    c = S / 2
    rad = math.radians(ang)
    ux, uy = math.sin(rad), -math.cos(rad)
    px, py = -uy, ux
    A0, A1 = (c + ux * r0, c + uy * r0), (c + ux * r1, c + uy * r1)

    def edge(p, o, s=1.0):
        return (p[0] + px * o * s, p[1] + py * o * s)
    P = lambda *pts: [(x * SS, y * SS) for x, y in pts]
    L0, L1, R0, R1 = edge(A0, w / 2), edge(A1, w / 2), edge(A0, -w / 2), edge(A1, -w / 2)
    lb, rb = _facet((px, py)), _facet((-px, -py))
    d.polygon(P(L0, L1, A1, A0), fill=_g(lb))
    d.polygon(P(A0, A1, R1, R0), fill=_g(rb))
    lit_left = lb > rb
    e0, e1 = (L0, L1) if lit_left else (R0, R1)
    d.line(P(e0, e1), fill=(255, 255, 255, 255), width=max(1, int(0.9 * SS)))
    d.line(P(L1, R1), fill=(255, 255, 255, 235), width=max(1, int(0.8 * SS)))
    if lume:
        n = r1 - r0
        a0, a1 = r0 + n * 0.14, r1 - n * 0.1
        iw = w * 0.5
        B0, B1 = (c + ux * a0, c + uy * a0), (c + ux * a1, c + uy * a1)
        poly = P(edge(B0, iw / 2), edge(B1, iw / 2), edge(B1, -iw / 2), edge(B0, -iw / 2))
        # a dark recess line, then the lume itself, brighter on the far side
        d.polygon(P(edge(B0, iw / 2 + 0.8), edge(B1, iw / 2 + 0.8), edge(B1, -iw / 2 - 0.8), edge(B0, -iw / 2 - 0.8)), fill=(58, 62, 66, 255))
        d.polygon(poly, fill=LUME + (255,))
        dl.polygon(poly, fill=LUME + (255,))


def indices(S, shadow=True):
    """Returns (indices with shadow, lume glow layer, window frame with shadow)."""
    c = S / 2
    lay, d = canvas(S)
    lm, dl = canvas(S)
    r0, r1, w = S * 0.325, S * 0.425, S * 0.0245
    for h in range(12):
        if h == 3:
            continue  # date window
        if h == 0:
            for off in (-0.0175 * S, 0.0175 * S):
                x, xs = c + off, lambda v: v * SS
                ww = S * 0.0165
                lb, rb = _facet((-1, 0)), _facet((1, 0))
                d.rectangle([xs(x - ww / 2), xs(c - r1), xs(x), xs(c - r0)], fill=_g(lb))
                d.rectangle([xs(x), xs(c - r1), xs(x + ww / 2), xs(c - r0)], fill=_g(rb))
                d.line([xs(x - ww / 2 + 0.5), xs(c - r1), xs(x - ww / 2 + 0.5), xs(c - r0)], fill=(255, 255, 255, 255), width=max(1, int(0.9 * SS)))
                d.line([xs(x - ww / 2), xs(c - r1 + 0.5), xs(x + ww / 2), xs(c - r1 + 0.5)], fill=(255, 255, 255, 235), width=max(1, int(0.8 * SS)))
                n = r1 - r0
                bx0, bx1 = x - ww * 0.18, x + ww * 0.18
                d.rectangle([xs(bx0 - 0.7), xs(c - r1 + n * 0.1 - 0.7), xs(bx1 + 0.7), xs(c - r0 - n * 0.14 + 0.7)], fill=(58, 62, 66, 255))
                for dd in (d, dl):
                    dd.rectangle([xs(bx0), xs(c - r1 + n * 0.1), xs(bx1), xs(c - r0 - n * 0.14)], fill=LUME + (255,))
        else:
            _baton(d, dl, S, h * 30, r0, r1, w)
    ind = _shadow(down(lay, S), 1, 3, 2.0, 135) if shadow else down(lay, S)
    glow_l = down(lm, S).filter(ImageFilter.GaussianBlur(4.5))
    ga = glow_l.getchannel("A").point(lambda v: min(255, int(v * 0.8)))
    gl = Image.new("RGBA", (S, S), (170, 235, 150, 0))
    gl.putalpha(ga)
    # date window frame
    fr, fd = canvas(S)
    wx, wy, ww, wh = _window_box(S)
    ring = 1.9
    fd.rounded_rectangle([(wx - ring) * SS, (wy - ring) * SS, (wx + ww + ring) * SS, (wy + wh + ring) * SS], radius=3.6 * SS, fill=(200, 204, 210, 255))
    fd.rounded_rectangle([(wx - ring) * SS, (wy - ring) * SS, (wx + ww + ring) * SS, (wy - ring + 1.3) * SS], radius=2 * SS, fill=(255, 255, 255, 255))
    fd.rounded_rectangle([(wx - ring) * SS, (wy + wh + ring - 1.0) * SS, (wx + ww + ring) * SS, (wy + wh + ring) * SS], radius=1.5 * SS, fill=(120, 124, 132, 255))
    hole = Image.new("L", fr.size, 0)
    ImageDraw.Draw(hole).rounded_rectangle([wx * SS, wy * SS, (wx + ww) * SS, (wy + wh) * SS], radius=2 * SS, fill=255)
    fr.putalpha(ImageChops.subtract(fr.getchannel("A"), hole))
    frame = _shadow(down(fr, S), 1, 2, 1.8, 120) if shadow else down(fr, S)
    return ind, gl, frame


def window(S):
    wx, wy, ww, wh = _window_box(S)
    k = SS
    lay = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([wx * k, wy * k, (wx + ww) * k, (wy + wh) * k], radius=2 * k, fill=(246, 244, 238, 255))
    px = lay.load()
    for y in range(wy * k, (wy + wh) * k):
        for x in range(wx * k, (wx + ww) * k):
            dy, dx = (y - wy * k) / k, (x - wx * k) / k
            sh = 0.34 * max(0.0, 1 - dy / 5.5) ** 1.6 + 0.14 * max(0.0, 1 - dx / 4.0) ** 1.6
            r, g, b, a = px[x, y]
            if a:
                px[x, y] = (int(r * (1 - sh)), int(g * (1 - sh)), int(b * (1 - sh)), a)
    return down(lay, S)


# ------------------------------------------------------------------ hands

def baton_hand(S, L, w, tail):
    """Broad baton hand, pivot at the centre: polished facets (lit left, shaded right), mitred
    tip, and a lume insert. Returns (hand, silhouette for the shadow)."""
    c = S / 2
    im, d = canvas(S)
    P = lambda *pts: [(x * SS, y * SS) for x, y in pts]
    tipc = w * 0.62
    top = c - L
    d.polygon(P((c - w / 2, c + tail), (c - w / 2, top + tipc), (c, top), (c, c + tail)), fill=_g(0.95, 150, 252))
    d.polygon(P((c, c + tail), (c, top), (c + w / 2, top + tipc), (c + w / 2, c + tail)), fill=_g(0.18, 104, 252))
    _dline(d, [(c, c + tail), (c - w / 2, c + tail), (c - w / 2, top + tipc), (c, top)], (255, 255, 255, 255), 0.9)
    _dline(d, [(c, top), (c + w / 2, top + tipc), (c + w / 2, c + tail)], (70, 74, 80, 255), 0.8)
    # lume insert, a recessed slot with a dark lip
    i = w * 0.24
    iw = w / 2 - i
    y0, y1 = c - L * 0.1, top + tipc * 0.9 + i * 0.5
    slot = [(c - iw - 0.9, y0 + 0.9), (c - iw - 0.9, y1 + 0.9), (c, top + i * 1.35 - 0.5), (c + iw + 0.9, y1 + 0.9), (c + iw + 0.9, y0 + 0.9)]
    d.polygon(P(*slot), fill=(60, 64, 68, 255))
    d.polygon(P((c - iw, y0), (c - iw, y1), (c, top + i * 1.35), (c + iw, y1), (c + iw, y0)), fill=LUME + (255,))
    d.line(P((c - iw, y0), (c - iw, y1), (c, top + i * 1.35)), fill=(255, 255, 255, 200), width=max(1, int(0.6 * SS)))
    hand = down(im, S)
    return hand, _silhouette(hand, 3.4, 220)


def cap(S, shadow=True):
    c = S / 2
    R = S * 0.0235
    k = 6
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([(c - R) * k, (c - R) * k, (c + R) * k, (c + R) * k], fill=(88, 90, 96, 255))
    for i in range(14):
        t = i / 13
        r = R * (0.94 - 0.8 * t)
        ox, oy = -0.2 * R * t, -0.24 * R * t
        g = int(138 + 117 * t ** 0.9)
        d.ellipse([(c + ox - r) * k, (c + oy - r) * k, (c + ox + r) * k, (c + oy + r) * k], fill=(g, g, g + 3, 255))
    out = im.resize((S, S), Image.LANCZOS)
    return _shadow(out, 1, 3, 2.2, 140) if shadow else out


def seconds(S, off=0, shadow=False):
    """Hairline seconds hand with a lume counterweight; the shadow copy is offset and soft."""
    c = round(S / 2)
    tip, tail = round(c - S * 0.44), round(c + S * 0.12)
    cw, r = round(c + S * 0.085), round(S * 0.0105)
    if shadow:
        col, lw = "#66000000", 2.6
        body = (f'<Line startX="{c}" startY="{tail}" endX="{c}" endY="{tip}"><Stroke color="{col}" thickness="{lw}" cap="BUTT"/></Line>'
                f'<Ellipse x="{c - r}" y="{cw - r}" width="{2 * r}" height="{2 * r}"><Fill color="{col}"/></Ellipse>')
        return (f'<PartDraw x="3" y="6" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}{body}</PartDraw>')
    metal = "#ffe9ecf1"
    body = (f'<Line startX="{c}" startY="{tail}" endX="{c}" endY="{tip}"><Stroke color="{metal}" thickness="1.3" cap="BUTT"/></Line>'
            f'<Ellipse x="{c - r}" y="{cw - r}" width="{2 * r}" height="{2 * r}"><Fill color="{metal}"/></Ellipse>'
            f'<Ellipse x="{c - r + 2}" y="{cw - r + 2}" width="{2 * r - 4}" height="{2 * r - 4}"><Fill color="#ff{LUME[0]:02x}{LUME[1]:02x}{LUME[2]:02x}"/></Ellipse>')
    return f'<PartDraw x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}{body}</PartDraw>'


# ------------------------------------------------------------------ always-on

def night_dial(S):
    """The waffle with the lights down (greyscale, tinted live): only the two faces of each raised
    square that meet the light, in a pool left of and above the centre, true black around it."""
    c = S / 2
    k = 8
    n = PITCH * k
    tile = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(tile)
    m, ctr = int(n * 0.1), (n / 2, n / 2)
    d.polygon([(m, m), (n - m, m), (n / 2, n * 0.42)], fill=255)        # the face that meets the light
    d.polygon([(m, m), (m, n - m), (n * 0.36, n / 2)], fill=150)
    d.polygon([(n - m, m), (n - m, n - m), ctr], fill=30)
    d.polygon([(m, n - m), (n - m, n - m), ctr], fill=22)
    tile = tile.resize((PITCH, PITCH), Image.LANCZOS)
    grid = Image.new("L", (S, S), 0)
    x0 = int(c - PITCH / 2)
    start = x0 - PITCH * (x0 // PITCH + 1)
    for gy in range(start, S, PITCH):
        for gx in range(start, S, PITCH):
            grid.paste(tile, (gx, gy))

    def pool(x, y):
        r = math.hypot(x - c * 0.84, y - c * 0.80) / (S * 0.30)
        v = 205 * max(0.0, 1 - r * r) ** 1.5 * _smooth(S * 0.45, S * 0.36, math.hypot(x - c, y - c))
        return (v,) * 3
    out = ImageChops.multiply(grid, field(S, pool, dither=1.2).convert("L"))
    # a small floor taken off the smooth product, so the waffle runs into true black with no edge
    return _masked(out.point(lambda v: max(0, round((v - 12) * 255 / 243))).convert("RGB"), _ring_mask(S, 0, S * 0.462))


def night_window(S, frame):
    """The date aperture by night: dark inside its softly lit metal surround."""
    wx, wy, ww, wh = _window_box(S)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle([wx, wy, wx + ww - 1, wy + wh - 1], radius=2, fill=(0, 0, 0, 255))
    out.alpha_composite(night_hand(frame, lo=44, hi=104, halo=0))
    return out


# ------------------------------------------------------------------ assembly

def _tinted(xml, idx):
    return xml.replace("<PartImage ", f'<PartImage tintColor="{cfg(idx)}" ', 1)


def _mul(im, rgb):
    ch = im.convert("RGBA").split()
    return Image.merge("RGBA", [c.point(lambda v, m=m: v * m // 255) for c, m in zip(ch[:3], rgb)] + [ch[3]])


def _preview(S, imgs, theme, hh=10, mm=8, ss=32):
    cols = [hexrgb(h) for h in theme[1]]
    out = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    out.alpha_composite(_mul(imgs["dial"], cols[0]))
    out.alpha_composite(_mul(imgs["flange"], cols[1]))
    out.alpha_composite(imgs["rim"])
    out.alpha_composite(_mul(imgs["track"], cols[2]))
    out.alpha_composite(imgs["window"])
    out.alpha_composite(imgs["lume_glow"])
    out.alpha_composite(imgs["indices"])
    out.alpha_composite(imgs["frame"])
    f = font("SpaceGrotesk", 19, wght=500)
    wx, wy, ww, wh = _window_box(S)
    ImageDraw.Draw(out).text((wx + ww / 2, wy + wh / 2), "6", font=f, fill=(28, 31, 39), anchor="mm")
    for key, ang in (("hour", (hh % 12 + mm / 60) * 30), ("minute", (mm + ss / 60) * 6)):
        sh = imgs[key + "_sh"].rotate(-ang, resample=Image.BICUBIC)
        sh2 = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        sh2.paste(sh, (3, 6))
        out.alpha_composite(sh2)
        out.alpha_composite(imgs[key].rotate(-ang, resample=Image.BICUBIC))
    out.alpha_composite(imgs["cap"])
    return circle_clip(out)


def build(S):
    c = S / 2
    imgs = {"dial": dial(S), "flange": flange(S), "rim": rim(S), "track": track(S), "window": window(S), "cap": cap(S)}
    imgs["indices"], imgs["lume_glow"], imgs["frame"] = indices(S)
    imgs["hour"], imgs["hour_sh"] = baton_hand(S, S * 0.272, S * 0.064, S * 0.055)
    imgs["minute"], imgs["minute_sh"] = baton_hand(S, S * 0.415, S * 0.05, S * 0.06)

    # always-on: the same watch with the lights down: waffle sheen, applied batons, solid hands
    imgs["aod_dial"] = night_dial(S)
    bare, _, bare_frame = indices(S, shadow=False)
    imgs["aod_marks"] = night_hand(bare, lo=30, hi=150, halo=150)
    imgs["aod_window"] = night_window(S, bare_frame)
    imgs["hour_aod"] = night_hand(imgs["hour"], lo=96, hi=228, halo=200)
    imgs["minute_aod"] = night_hand(imgs["minute"], lo=96, hi=228, halo=200)
    imgs["cap_aod"] = night_hand(cap(S, shadow=False), lo=70, hi=200, halo=0)

    wx, wy, ww, wh = _window_box(S)
    date = text(wx, wy, ww, wh, "%s", ["[DAY]"], size=19, color="#1c1f27", weight="MEDIUM")
    aod_date = text(wx, wy, ww, wh, "%s", ["[DAY]"], size=19, color="#b8bcc4", weight="MEDIUM")
    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    configs, strings = theme_config(THEMES, label="Dial")
    scene = "\n    ".join([
        group("active", S, [
            _tinted(full_image("dial", S), 0),
            _tinted(full_image("flange", S), 1),
            full_image("rim", S),
            _tinted(full_image("track", S), 2),
            full_image("window", S),
            full_image("lume_glow", S),
            full_image("indices", S),
            full_image("frame", S),
            date,
            seconds(S, shadow=True),
            rotating("hour_sh", S, hour_expr).replace('x="0" y="0"', 'x="3" y="6"', 1),
            rotating("minute_sh", S, min_expr).replace('x="0" y="0"', 'x="3" y="6"', 1),
            rotating("hour", S, hour_expr),
            rotating("minute", S, min_expr),
            seconds(S),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            _tinted(full_image("aod_dial", S), 3),
            full_image("aod_marks", S),
            full_image("aod_window", S),
            aod_date,
            hands(S, "hour_aod", "minute_aod"),
            full_image("cap_aod", S),
        ], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "preview": _preview(S, imgs, THEMES[0]), "configs": configs, "strings": strings}
