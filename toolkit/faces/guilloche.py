"""Guilloche: an engine-turned dress watch. A hand-turned barleycorn centre with fine concentric
grooves that catch the light in two glints (greyscale texture, tinted live: Silver, Salmon or
Slate), a plain polished chapter ring with printed Roman numerals and a hair-fine minute track,
heat-blued Breguet hands with hollow moons and a thin blued seconds hand.

This module also holds the small dress-watch toolkit (facet hands, metal caps, soft shadows,
Roman numerals) that enamel.py, moonphase.py and petite.py import."""
from faces.lib import *
from faces.lib import _col

NAME = "Guilloché"
CLOCK = "ANALOG"

# dial tint, printed numerals / track, seconds hand tip. (Hands are blued steel in every colourway.)
THEMES = [
    ("Silver", ["#f3f4f6", "#1d2230", "#1d3f8f"]),
    ("Salmon", ["#f8c6ac", "#3b2a2e", "#1d3f8f"]),
    ("Slate blue", ["#a9bbd6", "#101a30", "#17327a"]),
]

LIGHT = (-0.50, -0.62, 0.60)  # towards the light: upper left, above the dial


# ======================================================================== shared dress toolkit

def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def shadow(layer, dx, dy, blur, alpha, keep=True):
    """Soft black drop shadow under an RGBA layer (keep=False returns the shadow alone)."""
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    a = layer.getchannel("A").point(lambda v: v * alpha // 255)
    sh.paste((0, 0, 0, 255), (dx, dy), a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    if keep:
        sh.alpha_composite(layer)
    return sh


def silhouette_shadow(layer, blur, alpha):
    """Alpha-only blurred silhouette of a layer (for a hand's separately offset shadow)."""
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    a = layer.getchannel("A").point(lambda v: v * alpha // 255)
    sh.paste((0, 0, 0, 255), (0, 0), a)
    return sh.filter(ImageFilter.GaussianBlur(blur))


def column(h, stops, lo=0, hi=None):
    """1 x h RGB column image: ramp(stops) over rows lo..hi (0 at lo)."""
    hi = h if hi is None else hi
    col = Image.new("RGB", (1, h))
    for y in range(h):
        t = (y - lo) / max(1, hi - lo)
        col.putpixel((0, y), tuple(int(v) for v in ramp(stops, t)))
    return col


def _poly(pts):
    return [(x * SS, y * SS) for x, y in pts]


def facet_hand(S, segs, lit, shade, edge_lit="#ffffff", edge_dark=None, ridge=None, L0=None, L1=None):
    """Faceted hand pointing at 12, pivot at the centre.
    segs: list of profiles, each a list of (r, half_width) from the tip towards the tail (r = distance
    above the pivot, negative below).  Every segment is split down the middle: the left half is lit,
    the right in shade. lit / shade are colour ramps [(pos, '#rrggbb')] along the hand (0 = tip)."""
    c = S / 2
    N = S * SS
    out = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    rs = [p[0] for seg in segs for p in seg]
    top, bot = max(rs), min(rs)
    y0, y1 = int((c - top) * SS), int((c - bot) * SS)
    lit_col = column(N, lit, y0, y1)
    sh_col = column(N, shade, y0, y1)
    litimg, shimg = lit_col.resize((N, N)), sh_col.resize((N, N))
    for seg in segs:
        left = [(c - hw, c - r) for r, hw in seg]
        right = [(c + hw, c - r) for r, hw in seg]
        mid_t, mid_b = (c, c - seg[0][0]), (c, c - seg[-1][0])
        for pts, img in ((left + [mid_b, mid_t], litimg), (right + [mid_b, mid_t], shimg)):
            m = Image.new("L", (N, N), 0)
            ImageDraw.Draw(m).polygon(_poly(pts), fill=255)
            out.paste(img, (0, 0), m)
        d = ImageDraw.Draw(out)
        d.line(_poly(left), fill=edge_lit, width=max(1, int(0.9 * SS)), joint="curve")
        if edge_dark:
            d.line(_poly(right), fill=edge_dark, width=max(1, int(0.8 * SS)), joint="curve")
        if ridge:
            d.line(_poly([mid_t, mid_b]), fill=ridge, width=max(1, int(0.7 * SS)))
    return out


def ring_shaded(draw_img, cx, cy, r_out, r_in, ramp_lit, ramp_dark, steps=72, lightang=-48):
    """Annulus (hollow moon / ring) shaded around its circumference: bright on the lit side."""
    d = ImageDraw.Draw(draw_img)
    for i in range(steps):
        a0, a1 = 360 * i / steps, 360 * (i + 1) / steps + 0.6
        mid = math.radians((a0 + a1) / 2 - 90)
        lam = 0.5 + 0.5 * math.cos(mid - math.radians(lightang - 90 + 90))
        col = tuple(int(v) for v in ramp([(0, ramp_dark), (1, ramp_lit)], lam))
        d.pieslice([(cx - r_out) * SS, (cy - r_out) * SS, (cx + r_out) * SS, (cy + r_out) * SS], a0 - 90, a1 - 90, fill=col)
    d.ellipse([(cx - r_in) * SS, (cy - r_in) * SS, (cx + r_in) * SS, (cy + r_in) * SS], fill=(0, 0, 0, 0))
    return draw_img


def punch(img, cx, cy, r):
    """Make a round hole (transparent) in an RGBA SS-scale image."""
    hole = Image.new("L", img.size, 0)
    ImageDraw.Draw(hole).ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], fill=255)
    img.putalpha(ImageChops.subtract(img.getchannel("A"), hole))


def metal_cap(S, R, stops, rim="#000000", sh=(1, 2, 2.0, 130)):
    """Domed round cap at the centre, lit from the upper left."""
    c = S / 2
    k = 6
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([(c - R) * k, (c - R) * k, (c + R) * k, (c + R) * k], fill=hexrgb(rim) + (255,))
    n = 22
    for i in range(n):
        t = i / (n - 1)
        r = R * (0.95 - 0.86 * t)
        ox, oy = -0.22 * R * t, -0.26 * R * t
        col = tuple(int(v) for v in ramp(stops, t))
        d.ellipse([(c + ox - r) * k, (c + oy - r) * k, (c + ox + r) * k, (c + oy + r) * k], fill=col + (255,))
    out = im.resize((S, S), Image.LANCZOS)
    return shadow(out, sh[0], sh[1], sh[2], sh[3])


def roman_glyphs(S, labels, r_mid, cap_h, ink=(255, 255, 255), weight=330, radial=True, fnt_name="Fraunces"):
    """Numerals placed round the dial as a white-alpha mask image (ink colour is applied by tint).
    labels: {hour: text}. radial=True stands each numeral on a radius (XII upright, VI inverted)."""
    c = S / 2
    f = font(fnt_name, cap_h * 1.42, wght=weight, opsz=144)
    out = Image.new("RGBA", (S * SS, S * SS), (0, 0, 0, 0))
    for h, s in labels.items():
        l, t, r, b = f.getbbox(s)
        pad = 4
        tile = Image.new("L", ((r - l + 2 * pad) * 3, (b - t + 2 * pad) * 3), 0)
        # draw big then shrink for clean edges
        f3 = font(fnt_name, cap_h * 1.42 * 3, wght=weight, opsz=144)
        l3, t3, r3, b3 = f3.getbbox(s)
        tile = Image.new("L", (r3 - l3 + 24, b3 - t3 + 24), 0)
        ImageDraw.Draw(tile).text((12 - l3, 12 - t3), s, font=f3, fill=255)
        sc = SS / 3
        tile = tile.resize((max(1, round(tile.width * sc)), max(1, round(tile.height * sc))), Image.LANCZOS)
        ang = h * 30
        if radial:
            tile = tile.rotate(-ang, resample=Image.BICUBIC, expand=True)
        x, y = polar(c, c, r_mid, ang)
        col = Image.new("RGBA", tile.size, tuple(ink) + (255,))
        col.putalpha(tile)
        out.alpha_composite(col, (round(x * SS - tile.width / 2), round(y * SS - tile.height / 2)))
    return down(out, S)


def hair_track(S, r_out, r_in, five_in=None, five_w=1.4, minute_w=0.8, ring=True, dots=False):
    """White-alpha minute railway: thin rings and 60 radial ticks, fives longer/bolder."""
    c = S / 2
    im, d = canvas(S)
    if ring:
        for r in (r_out, r_in):
            d.ellipse([(c - r) * SS, (c - r) * SS, (c + r) * SS, (c + r) * SS], outline=(255, 255, 255, 235), width=max(1, int(0.8 * SS)))
    for m in range(60):
        five = m % 5 == 0
        x0, y0 = polar(c, c, (five_in if (five and five_in) else r_in), m * 6)
        x1, y1 = polar(c, c, r_out, m * 6)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(255, 255, 255, 255 if five else 200), width=int((five_w if five else minute_w) * SS))
    return down(im, S)


def ambient_ticks(S, r0, r1, col=(104, 106, 114), w=1.6, skip=(), double_top=False):
    c = S / 2
    im, d = canvas(S)
    for h in range(12):
        if h in skip:
            continue
        x0, y0 = polar(c, c, r0, h * 30)
        x1, y1 = polar(c, c, r1, h * 30)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=col + (255,), width=int(w * SS))
    return down(im, S)


def outline_hand(S, segs, col=(150, 152, 160), w=1.4):
    c = S / 2
    im, d = canvas(S)
    for seg in segs:
        pts = [(c - hw, c - r) for r, hw in seg] + [(c + hw, c - r) for r, hw in reversed(seg)]
        d.polygon(_poly(pts), outline=col + (255,), width=int(w * SS))
    return down(im, S)


def tinted(xml, idx):
    return xml.replace("<PartImage ", f'<PartImage tintColor="{cfg(idx)}" ', 1)


def mul(im, rgb):
    ch = im.convert("RGBA").split()
    return Image.merge("RGBA", [c.point(lambda v, m=m: v * m // 255) for c, m in zip(ch[:3], rgb)] + [ch[3]])


def shadow_part(res, S, expr, dx=2, dy=3):
    """The same rotation as a hand, offset down-right: a physically fixed-direction drop shadow."""
    return part_image(res, dx, dy, S, S, inner=f'<Transform target="angle" value="{xml_escape(expr)}"/>')


def shadow_second(S, length, tail, width=2.2, a=84, dx=2, dy=3, pin=None):
    c = round(S / 2)
    col = argb("#000000", a)
    parts = (f'<Line startX="{c}" startY="{round(c + tail)}" endX="{c}" endY="{round(c - length)}"><Stroke color="{col}" thickness="{width:g}" cap="ROUND"/></Line>')
    if pin:
        r = round(pin[0])
        cy = round(c + pin[1])
        parts += f'<Ellipse x="{c - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}"><Fill color="{col}"/></Ellipse>'
    return (f'<PartDraw x="{dx}" y="{dy}" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}{parts}</PartDraw>')


def second_hand(S, length, tail, col, width=1.2, cw=None, cw_col=None, tip=None):
    """Hair-thin vector seconds hand with an optional counterweight disc (cw = (radius, offset))."""
    c = round(S / 2)
    parts = (f'<Line startX="{c}" startY="{round(c + tail)}" endX="{c}" endY="{round(c - length)}">'
             f'<Stroke color="{_col(col)}" thickness="{width:g}" cap="BUTT"/></Line>')
    if cw:
        r, off = round(cw[0]), cw[1]
        cy = round(c + off)
        parts += f'<Ellipse x="{c - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}"><Fill color="{_col(cw_col or col)}"/></Ellipse>'
    return (f'<PartDraw x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}{parts}</PartDraw>')


def night_hand(hand, lo=78, hi=212, halo=170):
    """Always-on version of a solid lit hand (RGBA, full canvas): same pixels and shape, dimmed, facets kept.

    The hand's own tonal range (5th to 88th percentile of its opaque pixels) is moved to the brightness
    range lo..hi (0-255), so a dark metal (blued, black, bronze) comes out as readable as a pale one.
    Hue is kept: a colour that cannot get that bright (blue) is eased towards white only as far as needed.
    halo: alpha of a soft dark surround that parts the hand from a lit dial or numeral (0 = none)."""
    hand = hand.convert("RGBA")
    a = hand.getchannel("A")
    hist = hand.convert("L").histogram(a.point(lambda v: 255 if v > 200 else 0))
    total, run, p5, top = sum(hist), 0, None, 255
    for v, count in enumerate(hist):
        run += count
        if p5 is None and run > 0.05 * total:
            p5 = v
        if run >= 0.88 * total:
            top = v
            break
    out = hand.copy()
    px = out.load()
    x0, y0, x1, y1 = a.getbbox()
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b, al = px[x, y]
            if not al:
                continue
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            want = lo + (hi - lo) * max(0.0, min(1.0, (lum - p5) / max(1, top - p5)))
            k = min(want / max(1.0, lum), 255 / max(1, r, g, b))
            r, g, b, lum = r * k, g * k, b * k, lum * k
            w = max(0.0, (want - lum) / max(1.0, 255 - lum))
            px[x, y] = (round(r + (255 - r) * w), round(g + (255 - g) * w), round(b + (255 - b) * w), al)
    if not halo:
        return out
    under = silhouette_shadow(hand.filter(ImageFilter.MaxFilter(5)), 1.6, halo)
    under.alpha_composite(out)
    return under


# ---------------------------------------------------------------------------- blued Breguet hands

BLUE_LIT = [(0, "#6e98e8"), (0.35, "#2f5cc0"), (1, "#1f4396")]
BLUE_SHADE = [(0, "#274d9f"), (0.4, "#153377"), (1, "#0c2354")]


def breguet_segs(L, w, pomme_at, pomme_r, tail=18, hole=0.62):
    """Profiles for a Breguet hand: shaft, a hollow moon at `pomme_at` * L, needle to the tip."""
    hr = pomme_r
    p_c = L * pomme_at
    shaft = w / 2
    s1 = [(p_c - hr * 0.96, shaft * 0.85), (p_c - hr * 1.6, shaft * 1.0), (p_c - hr * 3.0, shaft * 1.25), (L * 0.2, shaft * 1.55),
          (0, shaft * 1.7), (-tail * 0.7, shaft * 1.55), (-tail, shaft * 1.1)]
    s2 = [(L, 0.35), (L - 3, shaft * 0.5), (p_c + hr * 1.7, shaft * 0.72), (p_c + hr * 0.96, shaft * 0.8)]
    return [s1, s2], p_c, hr


def breguet_hand(S, L, w, pomme_at, pomme_r, tail=18):
    c = S / 2
    segs, p_c, hr = breguet_segs(L, w, pomme_at, pomme_r, tail)
    img = facet_hand(S, segs, BLUE_LIT, BLUE_SHADE, edge_lit="#a4c2f5", edge_dark="#0a1c46", ridge="#4b78d4")
    ring_shaded(img, c, c - p_c, hr, hr * 0.62, "#7aa4ee", "#0f2a66")
    d = ImageDraw.Draw(img)
    d.arc([(c - hr * 0.88) * SS, (c - p_c - hr * 0.88) * SS, (c + hr * 0.88) * SS, (c - p_c + hr * 0.88) * SS], 190, 280, fill="#cfe0ff", width=int(0.8 * SS))
    return down(img, S), segs


def blue_second(S):
    return None


# ================================================================================ the dial

def _unit(v):
    n = math.sqrt(sum(a * a for a in v))
    return tuple(a / n for a in v)


def dial_texture(S):
    """Greyscale engine-turned dial: a barleycorn guilloche centre, plain polished ring.
    Brightness comes from a groove normal lit by two lights (a bright key and a soft fill), so the
    pattern glints along the light axis and goes quiet across it, like the real thing."""
    k = 2
    N = S * k
    c = N / 2
    R = N / 2
    r_ring_in = 0.752 * R
    r_ring_out = 0.995 * R
    key = _unit((-0.52, -0.60, 0.62))
    fill = _unit((0.50, 0.58, 0.55))
    hk = _unit((key[0], key[1], key[2] + 1))
    hf = _unit((fill[0], fill[1], fill[2] + 1))
    lx, ly = key[0], key[1]
    ln = math.hypot(lx, ly)
    lx, ly = lx / ln, ly / ln
    pitch = 3.0 * k
    n_wave = 104
    amp = 0.19
    tilt = 0.80
    im = Image.new("L", (N, N))
    px = im.load()
    rnd = random.Random(11)
    twopi = 2 * math.pi
    for y in range(N):
        dy = y + 0.5 - c
        for x in range(N):
            dx = x + 0.5 - c
            r = math.hypot(dx, dy)
            if r > R:
                px[x, y] = 0
                continue
            ux, uy = (dx / r, dy / r) if r > 1e-6 else (1.0, 0.0)
            th = math.atan2(dy, dx)
            if r < r_ring_in:
                # engine-turned: barleycorn waves that alternate ring by ring
                u = r / pitch
                fade = smooth(10 * k, 52 * k, r) * (1 - 0.0 * smooth(0.6 * R, r_ring_in, r))
                wv = th * n_wave + math.pi * u
                phi = u + amp * fade * math.sin(wv)
                s = -twopi * math.sin(twopi * phi)
                gr = (1 + amp * fade * math.pi * math.cos(wv)) / pitch  # d phi / dr
                gt = amp * fade * n_wave * math.cos(wv) / max(r, 1.0)  # d phi / (r dtheta)
                hx = s * (gr * ux - gt * uy)
                hy = s * (gr * uy + gt * ux)
                nx, ny = -tilt * hx * pitch / twopi * 0.9, -tilt * hy * pitch / twopi * 0.9
                inv = 1 / math.sqrt(nx * nx + ny * ny + 1)
                nx, ny, nz = nx * inv, ny * inv, inv
                dk = max(0.0, nx * key[0] + ny * key[1] + nz * key[2])
                df = max(0.0, nx * fill[0] + ny * fill[1] + nz * fill[2])
                sk = max(0.0, nx * hk[0] + ny * hk[1] + nz * hk[2]) ** 26
                sf = max(0.0, nx * hf[0] + ny * hf[1] + nz * hf[2]) ** 18
                cv = (ux * lx + uy * ly) ** 2  # concentric grooves glint where the radius lines up with the light
                conic = cv ** 1.6
                v = 0.40 + 0.24 * dk + 0.10 * df + 0.42 * sk + 0.22 * sf + 0.34 * conic
                v *= 1.08 + 0.14 * (0.5 + 0.5 * (ux * lx + uy * ly))
                # shadow of the raised chapter ring on the engine-turned field
                e = (r_ring_in - r) / k
                v *= 1 - 0.40 * max(0.0, ux * lx + uy * ly + 0.15) * math.exp(-e / 2.6)
                v *= 1 - 0.08 * smooth(0.55 * R, r_ring_in, r)
            elif r <= r_ring_out:
                # polished chapter ring: smooth conic light, plus a bevelled step at both edges
                a = th
                lob = 0.5 + 0.5 * math.cos(2 * (a - math.atan2(ly, lx)))
                v = 0.62 + 0.42 * lob ** 1.3
                v += 0.012 * math.sin(th * 3 + r / 9)
                e0 = (r - r_ring_in) / k
                if e0 < 2.4:  # inner bevel: a light edge where it faces the light
                    face = -(ux * lx + uy * ly)
                    v = v * 0.9 + (0.16 + 0.35 * max(0.0, face)) * (1 - e0 / 2.4) + 0.0
                e1 = (r_ring_out - r) / k
                if e1 < 3.0:  # outer chamfer, darker rim
                    v *= 0.62 + 0.38 * smooth(0.0, 3.0, e1)
                    v += 0.12 * max(0.0, ux * lx + uy * ly) * (1 - e1 / 3.0)
            else:
                v = 0.0
            v *= 1 - 0.10 * smooth(0.82 * R, R, r)  # vignette
            v += (rnd.random() - 0.5) * 0.010
            px[x, y] = int(max(0, min(255, 255 * v)))
    return im.resize((S, S), Image.LANCZOS).convert("RGB")


def numerals(S):
    labels = {0: "XII", 1: "I", 2: "II", 3: "III", 4: "IIII", 5: "V", 6: "VI", 7: "VII", 8: "VIII", 9: "IX", 10: "X", 11: "XI"}
    c = S / 2
    out = roman_glyphs(S, labels, S * 0.4025, S * 0.062, weight=340)
    tr = hair_track(S, S * 0.4895, S * 0.4745, five_in=S * 0.4615, five_w=1.3, minute_w=0.7, ring=False)
    out.alpha_composite(tr)
    return out


def ring_edge_shadow(S):
    """Cast shadow of the chapter ring's inner step onto the dial centre is in the texture; this adds
    a hair of contact shadow under the numerals so they sit printed-on, not floating (none needed)."""
    return None


def cap(S):
    return metal_cap(S, S * 0.0215, [(0, "#1f3f8d"), (0.5, "#5f8be0"), (1, "#c7dcff")], rim="#0a1c46")


def preview_img(S, imgs, theme, hh=10, mm=8, ss=32):
    cols = [hexrgb(h) for h in theme[1]]
    out = mul(imgs["dial"], (255, 255, 255))
    out = mul(imgs["dial"], hexrgb(theme[1][0]))
    out.alpha_composite(mul(imgs["numerals"], cols[1]))
    for key, ang in (("hour_sh", (hh % 12 + mm / 60) * 30), ("minute_sh", (mm + ss / 60) * 6)):
        out.alpha_composite(imgs[key].rotate(-ang, resample=Image.BICUBIC, center=(S / 2, S / 2)), (2, 3))
    for key, ang in (("hour", (hh % 12 + mm / 60) * 30), ("minute", (mm + ss / 60) * 6)):
        out.alpha_composite(imgs[key].rotate(-ang, resample=Image.BICUBIC, center=(S / 2, S / 2)))
    out.alpha_composite(imgs["cap"])
    return out.convert("RGB")


def recess_overlay(S, scx, scy, R, hi_a=0.5, sh_a=0.56):
    """Untinted shading for a recessed round sub-dial: inner shadow top-left, bright lip bottom-right."""
    k = SS
    N = S * k
    out = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    M = Image.new("L", (N, N), 0)
    ImageDraw.Draw(M).ellipse([(scx - R) * k, (scy - R) * k, (scx + R) * k, (scy + R) * k], fill=255)
    M2 = Image.new("L", (N, N), 0)
    ImageDraw.Draw(M2).ellipse([(scx - R + 3.6) * k, (scy - R + 4.6) * k, (scx + R + 3.6) * k, (scy + R + 4.6) * k], fill=255)
    inner = ImageChops.subtract(M, M2).filter(ImageFilter.GaussianBlur(2.6 * k))
    inner = ImageChops.multiply(inner, M).point(lambda v: min(255, v * 2))
    sh = Image.new("RGBA", (N, N), (20, 14, 8, 0))
    sh.putalpha(inner.point(lambda v: int(v * sh_a)))
    out.alpha_composite(sh)
    # lip highlight just outside the lower-right edge, dark hairline just outside the upper-left
    ring = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(ring)
    d.ellipse([(scx - R - 1.8) * k, (scy - R - 1.8) * k, (scx + R + 1.8) * k, (scy + R + 1.8) * k], fill=255)
    d.ellipse([(scx - R) * k, (scy - R) * k, (scx + R) * k, (scy + R) * k], fill=0)
    lit = Image.new("L", (N, N), 0)
    ImageDraw.Draw(lit).ellipse([(scx - R - 1.8 - 1.8) * k, (scy - R - 1.8 - 2.4) * k, (scx + R + 1.8 - 1.8) * k, (scy + R + 1.8 - 2.4) * k], fill=255)
    hi_mask = ImageChops.subtract(ring, lit)  # the lower-right sliver
    hi = Image.new("RGBA", (N, N), (255, 255, 255, 0))
    hi.putalpha(hi_mask.filter(ImageFilter.GaussianBlur(0.9 * k)).point(lambda v: int(v * hi_a)))
    out.alpha_composite(hi)
    lo_mask = ImageChops.subtract(ring, ImageChops.invert(lit)) if False else ImageChops.multiply(ring, lit)
    lo = Image.new("RGBA", (N, N), (30, 20, 10, 0))
    lo.putalpha(ImageChops.subtract(ring, hi_mask).filter(ImageFilter.GaussianBlur(0.5 * k)).point(lambda v: int(v * 0.42)))
    out.alpha_composite(lo)
    return down(out, S)


def night_dial(S, floor=15, sheen=38):
    """The engine-turned dial by night (greyscale, tinted live like the lit dial). The same barleycorn
    waves as dial_texture, drawn as fine crests of light on black, brighter in two wedges along the
    light (upper left and lower right). The chapter ring stays nearly dark inside a hair of bevel."""
    k = 2
    N = S * k
    c = N / 2
    r_in = 0.752 * c
    pitch = 3.0 * k
    n_wave, amp = 104, 0.19  # as in dial_texture, so the pattern does not move on wake
    axis = math.atan2(LIGHT[1], LIGHT[0])
    im = Image.new("L", (N, N), 0)
    px = im.load()
    for y in range(N):
        dy = y + 0.5 - c
        for x in range(N):
            dx = x + 0.5 - c
            r = math.hypot(dx, dy)
            if r > c - k:
                continue
            th = math.atan2(dy, dx)
            glint = math.cos(th - axis) ** 6
            if r < r_in:
                u = r / pitch
                fade = smooth(10 * k, 52 * k, r)
                crest = 0.5 + 0.5 * math.cos(2 * math.pi * (u + amp * fade * math.sin(th * n_wave + math.pi * u)))
                v = (floor + sheen * glint * smooth(0.04 * N, 0.2 * N, r)) * (0.25 + 0.75 * crest ** 2)
            elif r < r_in + 1.2 * k:
                v = 20 + 26 * glint
            else:
                v = 5 + 13 * glint
            px[x, y] = round(v)
    return im.resize((S, S), Image.LANCZOS).convert("RGB")


def night_marks(marks, ink=164):
    """The printed numerals and minute track, softly lit (grey ink, tinted live with the dial colour)."""
    out = Image.new("RGBA", marks.size, (ink, ink, ink, 255))
    out.putalpha(marks.getchannel("A"))
    return out


def build(S):
    imgs = {"dial": dial_texture(S), "numerals": numerals(S), "cap": cap(S)}
    hour, hsegs = breguet_hand(S, S * 0.262, S * 0.012, 0.76, S * 0.0245, tail=S * 0.045)
    minute, msegs = breguet_hand(S, S * 0.372, S * 0.0098, 0.80, S * 0.0215, tail=S * 0.055)
    imgs["hour"], imgs["minute"] = hour, minute
    imgs["hour_sh"] = silhouette_shadow(hour, 2.4, 120)
    imgs["minute_sh"] = silhouette_shadow(minute, 2.2, 120)

    # always-on: the same dial with the lights down: sheen, softly lit numerals, solid blued hands
    imgs["aod_dial"] = night_dial(S)
    imgs["aod_marks"] = night_marks(imgs["numerals"])
    imgs["hour_aod"] = night_hand(hour)
    imgs["minute_aod"] = night_hand(minute)
    imgs["cap_aod"] = night_hand(imgs["cap"], halo=0)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    configs, strings = theme_config(THEMES, label="Dial")
    sec_len, sec_tail = S * 0.452, S * 0.105
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("dial", S), 0),
            tinted(full_image("numerals", S), 1),
            shadow_part("hour_sh", S, hour_expr),
            shadow_part("minute_sh", S, min_expr),
            rotating("hour", S, hour_expr),
            rotating("minute", S, min_expr),
            shadow_second(S, sec_len, sec_tail, pin=(S * 0.011, S * 0.078)),
            second_hand(S, sec_len, sec_tail, cfg(2), width=1.2, cw=(S * 0.0095, S * 0.078)),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("aod_dial", S), 0),
            tinted(full_image("aod_marks", S), 0),
            hands(S, "hour_aod", "minute_aod"),
            full_image("cap_aod", S),
        ], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "preview": preview_img(S, imgs, THEMES[0]), "configs": configs, "strings": strings}
