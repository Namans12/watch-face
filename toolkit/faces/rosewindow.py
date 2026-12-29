"""Rose Window: a gothic stained-glass dial in emerald and teal glass with black leading, from the
owner's design. The dial texture is the design's own artwork (cropped, resampled to the screen);
everything that has to move is rebuilt live: ornate openwork gold hands with cream lume panels
(drawn here with bevel and shadow), a gold centre boss, a thin gold seconds hand with emerald gems
(SECOND_GLIDE), and a glowing mint ring in the outer band that fills with the battery level.
A slow soft shimmer drifts across the glass. Ambient: the same window at night, moonlight behind
the inner panes, black leading, falling to black at the rim, under the solid gold hands."""
from faces.lib import *

NAME = "Rose Window"
CLOCK = "ANALOG"

SRC = Path(__file__).with_name("assets")
SRC_DIAL = SRC / "rosewindow_dial.png"   # the dial with no hands
CX, CY, RO = 1023.5, 1024.5, 826.0                  # dial centre / radius in the 2048 px design
RING_R0, RING_W0 = 775.5, 17.0                      # glow ring in the design (radius, width)
MINT, MINT_CORE = "#7fd0a5", "#bff7d9"
TRACK = (46, 64, 56)                                # unlit ring track

_CACHE = {}


# ---------------------------------------------------------------- dial artwork

def _scale(S):
    return (S / 2) / RO


def dial_plain(S):
    """The design's dial, cropped to the circle and resampled to S x S (RGB, black outside)."""
    if ("plain", S) in _CACHE:
        return _CACHE[("plain", S)].copy()
    src = Image.open(SRC_DIAL).convert("RGB")
    box = (CX - RO, CY - RO, CX + RO, CY + RO)
    im = src.resize((S, S), Image.LANCZOS, box=box)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.0, percent=55, threshold=2))
    # a touch more life for an OLED panel, and crush the near-black grain so the field stays off
    from PIL import ImageEnhance
    im = ImageEnhance.Brightness(im).enhance(1.04)
    im = ImageEnhance.Contrast(im).enhance(1.08)
    im = im.point(lambda v: 0 if v < 7 else v)
    m = Image.new("L", (S * 4, S * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, S * 4 - 1, S * 4 - 1), fill=255)
    m = m.resize((S, S), Image.LANCZOS)
    out = Image.new("RGB", (S, S), (0, 0, 0))
    out.paste(im, (0, 0), m)
    _CACHE[("plain", S)] = out
    return out.copy()


def ring_geom(S):
    f = _scale(S)
    return round(RING_R0 * f), RING_W0 * f


def bake_track(img, S, spans=((0, 360),), gap=2.6):
    """Paint the unlit ring track into the band (12 segments, gaps at the diamonds)."""
    rr, w = ring_geom(S)
    k = 5
    lay = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    c = S * k / 2
    for seg in range(12):
        a0, a1 = seg * 30 + gap, seg * 30 + 30 - gap
        box = [c - rr * k, c - rr * k, c + rr * k, c + rr * k]
        d.arc(box, a0 - 90, a1 - 90, fill=(7, 10, 9, 255), width=int((w + 1.6) * k))
        d.arc(box, a0 - 90 + 0.25, a1 - 90 - 0.25, fill=TRACK + (255,), width=int(w * k))
        d.arc([c - (rr - w / 2 + 0.5) * k, c - (rr - w / 2 + 0.5) * k, c + (rr - w / 2 + 0.5) * k, c + (rr - w / 2 + 0.5) * k],
              a0 - 90 + 0.25, a1 - 90 - 0.25, fill=(70, 94, 82, 255), width=max(1, int(0.7 * k)))
    lay = lay.convert("RGBa").resize((S, S), Image.LANCZOS).convert("RGBA")
    out = img.convert("RGBA")
    out.alpha_composite(lay)
    return out.convert("RGB")


def gems_overlay(S, plain, gap=3.0, half=12.0):
    """The diamonds on the band, cut from the plain dial. Drawn over the lit ring so the glow
    breaks at each diamond exactly as in the design."""
    rr, w = ring_geom(S)
    k = 4
    c = S * k / 2
    m = Image.new("L", (S * k, S * k), 0)
    d = ImageDraw.Draw(m)
    ro, ri = (rr + half) * k, (rr - half) * k
    for seg in range(12):
        a = seg * 30
        d.pieslice([c - ro, c - ro, c + ro, c + ro], a - 90 - gap, a - 90 + gap, fill=255)
    hole = Image.new("L", (S * k, S * k), 255)
    ImageDraw.Draw(hole).ellipse([c - ri, c - ri, c + ri, c + ri], fill=0)
    m = ImageChops.multiply(m, hole).resize((S, S), Image.LANCZOS)
    out = plain.convert("RGBA")
    out.putalpha(m)
    return out


def lit_arc(S, start, end_expr, name=None):
    """Glowing mint tube that follows an expression: soft bloom, tube body, bright core."""
    rr, w = ring_geom(S)
    c = round(S / 2)
    parts = []
    for th, col, al in ((w * 3.0, "#3fe39a", 26), (w * 2.1, "#4fe3a0", 52), (w, MINT, 255), (w * 0.5, MINT_CORE, 235)):
        parts.append(f'<Arc centerX="{c}" centerY="{c}" width="{2 * rr}" height="{2 * rr}" startAngle="{start:g}" endAngle="{start:g}">'
                     f'<Transform target="endAngle" value="{xml_escape(end_expr)}"/>'
                     f'<Stroke color="{argb(col, al)}" thickness="{th:.2f}" cap="BUTT"/></Arc>')
    nm = f' name="{name}"' if name else ""
    return f'<PartDraw{nm} x="0" y="0" width="{S}" height="{S}">' + "".join(parts) + '</PartDraw>'


def tracery_aod(S, plain, lum=120, scale=0.5):
    """Ambient: a dim outline of the tracery (the edges of the leading, thinned to a stipple so
    well under 9% of the pixels are lit) plus the metal edges of the rim, dimmed. Returns RGBA."""
    c = S / 2
    lumi = plain.convert("L")
    dark = lumi.point(lambda v: 255 if v < 60 else 0)
    edge = ImageChops.subtract(dark.filter(ImageFilter.MaxFilter(3)), dark)
    inner = Image.new("L", (S, S), 0)
    ImageDraw.Draw(inner).ellipse([c - S * 0.437, c - S * 0.437, c + S * 0.437, c + S * 0.437], fill=255)
    edge = ImageChops.multiply(edge.point(lambda v: 255 if v > 100 else 0), inner)
    chk = Image.new("L", (S, S), 0)
    cp = chk.load()
    for y in range(S):
        for x in range(S):
            if (x + y) % 4 == 0:
                cp[x, y] = 255
    edge = ImageChops.multiply(edge, chk)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste((38, 60, 48, 255), (0, 0), edge)
    # the rim: bright metal edges outside the glass (ticks, diamonds, rings), in dim gold
    g = plain.filter(ImageFilter.GaussianBlur(0.4))
    r_, g_, b_ = g.split()
    keep = g.convert("L").point(lambda v: 255 if v > lum else 0)
    warm = ImageChops.subtract(g_, r_).point(lambda v: 255 if v < 26 else 0)
    m = ImageChops.multiply(keep, warm)
    outer = Image.new("L", (S, S), 255)
    ImageDraw.Draw(outer).ellipse([c - S * 0.437, c - S * 0.437, c + S * 0.437, c + S * 0.437], fill=0)
    m = ImageChops.multiply(m, outer)
    out.paste((96, 86, 58, 255), (0, 0), m)
    return out


# ---------------------------------------------------------------- shared metal helpers

def _gold(tt):
    return ramp([(0.0, "#1a1308"), (0.3, "#4f4023"), (0.5, "#8a7646"), (0.7, "#b9a46e"), (0.88, "#dccd9e"), (1.0, "#f7edcc")], tt)


_LUT = None


def _lut():
    global _LUT
    if _LUT is None:
        cols = [_gold(i / 255) for i in range(256)]
        _LUT = [[int(c[i]) for c in cols] for i in range(3)]
    return _LUT


def _emboss(mask, sigma, gain=2.6):
    hm = mask.filter(ImageFilter.GaussianBlur(sigma))
    e = hm.filter(ImageFilter.Kernel((3, 3), [-2, -1, 0, -1, 0, 1, 0, 1, 2], scale=1, offset=128))
    return e.point(lambda v: max(0, min(255, int(128 + (v - 128) * gain))))


def _metal(mask, K, base=0.47, sigma=0.85, gain=2.6):
    e = _emboss(mask, sigma * K, gain)
    lut = _lut()
    t = e.point(lambda v: int(max(0, min(255, base * 255 + (v - 128) * 0.9))))
    rgb = Image.merge("RGB", [t.point(lut[i]) for i in range(3)])
    return rgb


def _quatrefoil(d, x, y, r, fill=0):
    lobe = r * 0.52
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d.ellipse([x + dx * lobe - lobe, y + dy * lobe - lobe, x + dx * lobe + lobe, y + dy * lobe + lobe], fill=fill)
    d.ellipse([x - lobe * 0.9, y - lobe * 0.9, x + lobe * 0.9, y + lobe * 0.9], fill=fill)


# ---------------------------------------------------------------- brass hands
# The hands are lifted from the owner's design (assets/rosewindow_hands.png) so that they match it exactly:
# each hand is isolated by colour (brass and cream are warm, the leading and glass are not) and by connectivity,
# straightened to point at 12, rebuilt with clean anti-aliased edges, and rotated live. Openwork stays see-through,
# so the real glass shows through it. The boss is split into a base ring (under the seconds hand) and a cap (above it);
# the seconds hand that is painted across the ring in the design is painted out.

SRC_HANDS = SRC / "rosewindow_hands.png"
PIV = (1023.8, 1024.3)                       # pivot (boss pin) in the design
ANG = {"hour": 302.9, "minute": 56.15, "second": 209.7}      # compass angles of the hands in the design
SEEDS = {                                    # (u, x) points on each piece of each hand, hand pointing up
    "hour": [(300, 0)],
    "minute": [(300, 0), (-150, 0)],
    "second": [(300, 0), (-170, 0), (560, 0)],
}
HUB_R = 57                                   # the boss covers r < 54.5; pieces are cut at this radius to separate hands
_HCACHE = {}


def _design_hands():
    if "rgb" not in _HCACHE:
        _HCACHE["rgb"] = Image.open(SRC_HANDS).convert("RGB")
    return _HCACHE["rgb"]


def _warm_alpha(rgb):
    """0..255: how brass/cream a pixel is (R above B, R not below G, and not near black)."""
    r, g, b = rgb.split()
    a1 = ImageChops.subtract(r, b).point(lambda v: max(0, min(255, (v - 8) * 255 // 18)))
    a2 = ImageChops.subtract(r.point(lambda v: min(255, v + 6)), g).point(lambda v: min(255, v * 255 // 6))
    lum = rgb.convert("L").point(lambda v: max(0, min(255, (v - 30) * 255 // 15)))
    return ImageChops.multiply(ImageChops.multiply(a1, a2), lum)


def _isolate(name):
    """Hand pointing up (pivot at the image centre of a 2048 canvas), as (rgb, hard mask, gem mask) at design size."""
    rgb = _design_hands().rotate(ANG[name], resample=Image.BICUBIC, center=PIV)
    al = _warm_alpha(rgb)
    px, py = PIV
    hard = al.point(lambda v: 255 if v > 128 else 0)
    # remove the boss disc so that the hands separate from each other
    ImageDraw.Draw(hard).ellipse([px - HUB_R, py - HUB_R, px + HUB_R, py + HUB_R], fill=0)
    comp = Image.new("L", hard.size, 0)
    work = hard.copy()
    for u, x in SEEDS[name]:
        sx, sy = int(round(px + x)), int(round(py - u))
        if work.getpixel((sx, sy)) == 255:
            ImageDraw.floodfill(work, (sx, sy), 128, thresh=0)
    comp = work.point(lambda v: 255 if v == 128 else 0)
    return rgb, comp, al


def _gems_mask(rgb, name):
    if name != "second":
        return None
    px, py = PIV
    r, g, b = rgb.split()
    green = ImageChops.subtract(g, r).point(lambda v: 255 if v > 30 else 0)
    lay = Image.new("L", rgb.size, 0)
    d = ImageDraw.Draw(lay)
    for gem in ([(-200, 0), (-174, 20), (-146, 0)], [(506, 0), (537, 19), (590, 0)]):
        d.polygon([(px + (hw if i == 0 else -hw), py - u) for i in (0, 1) for u, hw in (gem if i == 0 else gem[::-1])], fill=255)
    return ImageChops.multiply(green, lay)


def _to_screen(S, im, mode="RGBA"):
    px, py = PIV
    return im.resize((S, S), Image.LANCZOS, box=(px - RO, py - RO, px + RO, py + RO))


def _hand_sprite(S, name, shadow=(1.0, 2.0, 1.8, 140)):
    rgb, comp, al = _isolate(name)
    gem = _gems_mask(rgb, name)
    if gem is not None:
        comp = ImageChops.lighter(comp, gem)
        comp = comp.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    # take the soft edge of the warm classification just outside the component, then pull in a hair so
    # that no glass colour survives on the rim
    grown = comp
    soft = ImageChops.multiply(grown, ImageChops.lighter(al, comp))
    core = comp.filter(ImageFilter.MinFilter(3))
    alpha = ImageChops.lighter(soft.filter(ImageFilter.GaussianBlur(0.6)), core)
    if name == "second":
        # nothing of the seconds hand under the cap (r < 30)
        px, py = PIV
        ImageDraw.Draw(alpha).ellipse([px - 30, py - 30, px + 30, py + 30], fill=0)
    else:
        px, py = PIV
        ImageDraw.Draw(alpha).ellipse([px - 53, py - 53, px + 53, py + 53], fill=0)
    # colour: keep the design's pixels; hold the colour of the rim steady by pulling it from just inside
    inner = rgb.filter(ImageFilter.GaussianBlur(0.7))
    rgbm = Image.composite(rgb, inner, core)
    layer = rgbm.convert("RGBA")
    layer.putalpha(alpha)
    big = layer.convert("RGBa")
    small = _to_screen(S, big).convert("RGBA")
    r_, g_, b_, a_ = small.split()
    crisp = Image.merge("RGB", (r_, g_, b_)).filter(ImageFilter.UnsharpMask(radius=0.9, percent=70, threshold=2))
    small = Image.merge("RGBA", (*crisp.split(), a_))
    # shadow: soft, offset down-right in the hand frame
    dx, dy, blur, al_ = shadow
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh.paste((0, 0, 0, al_), (int(round(dx)), int(round(dy))), small.getchannel("A"))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    sh.alpha_composite(small)
    # ambient: a dim outline of the hand
    m = small.getchannel("A").point(lambda v: 255 if v > 110 else 0)
    edge = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(3)))
    ao = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ao.paste((118, 100, 58), (0, 0), edge)
    return sh, ao


def minute_hand(S):
    return _hand_sprite(S, "minute")


def hour_hand(S):
    return _hand_sprite(S, "hour")


def seconds_hand(S):
    return _hand_sprite(S, "second", shadow=(1.0, 1.9, 1.5, 120))


def _polar_patch(rgb, angles, half=14.0, rmin=29, rmax=58):
    """Paint the seconds stem out of the boss ring: pixels within `half` degrees of each compass angle
    are replaced by a blend of the ring colour just beyond the wedge on either side (same radius)."""
    px, py = PIV
    out = rgb.copy()
    pix = out.load()
    src = rgb.load()

    def samp(r, a):
        x, y = px + r * math.sin(math.radians(a)), py - r * math.cos(math.radians(a))
        x0, y0 = int(math.floor(x)), int(math.floor(y))
        fx, fy = x - x0, y - y0
        cs = [src[x0 + i, y0 + j] for j in (0, 1) for i in (0, 1)]
        w = [(1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy]
        return [sum(c[k] * wi for c, wi in zip(cs, w)) for k in range(3)]
    for a0 in angles:
        for y in range(int(py - rmax - 1), int(py + rmax + 2)):
            for x in range(int(px - rmax - 1), int(px + rmax + 2)):
                dx, dy = x - px, y - py
                r = math.hypot(dx, dy)
                if not (rmin < r < rmax):
                    continue
                a = math.degrees(math.atan2(dx, -dy))
                d = (a - a0 + 540) % 360 - 180
                if abs(d) > half:
                    continue
                t = (d + half) / (2 * half)
                c0, c1 = samp(r, a0 - half - 2.0), samp(r, a0 + half + 2.0)
                pix[x, y] = tuple(int(c0[k] + (c1[k] - c0[k]) * t) for k in range(3))
    return out


def boss(S):
    """The design's boss: base ring (drawn under the seconds hand) and cap (over it). Returns (ring, cap, ring_aod)."""
    px, py = PIV
    rgb = _polar_patch(_design_hands(), (ANG["second"], ANG["second"] + 180))
    ring_r, cap_r = 55.0, 32.0

    def disc(r0, r1):
        m = Image.new("L", (2048 * 2, 2048 * 2), 0)
        d = ImageDraw.Draw(m)
        d.ellipse([(px - r1) * 2, (py - r1) * 2, (px + r1) * 2, (py + r1) * 2], fill=255)
        if r0:
            d.ellipse([(px - r0) * 2, (py - r0) * 2, (px + r0) * 2, (py + r0) * 2], fill=0)
        return m.resize((2048, 2048), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
    out = []
    for r0, r1 in ((0, ring_r), (0, cap_r)):
        layer = rgb.convert("RGBA")
        layer.putalpha(disc(r0, r1))
        small = _to_screen(S, layer.convert("RGBa")).convert("RGBA")
        sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        sh.paste((0, 0, 0, 150), (1, 2), small.getchannel("A"))
        sh = sh.filter(ImageFilter.GaussianBlur(2.0))
        sh.alpha_composite(small)
        out.append(sh)
    s = (S / 2) / RO
    K = 8
    c = S / 2
    ao = Image.new("RGBA", (S * K, S * K), (0, 0, 0, 0))
    R_ = ring_r * s
    ImageDraw.Draw(ao).ellipse([(c - R_) * K, (c - R_) * K, (c + R_) * K, (c + R_) * K], outline=(118, 100, 58, 255), width=int(1.0 * K))
    ao = ao.convert("RGBa").resize((S, S), Image.LANCZOS).convert("RGBA")
    return out[0], out[1], ao


def sheen(S):
    """Two broad, soft bands of light for the slow shimmer (rotated live), limited to the glass."""
    c = S / 2
    R = S / 2
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    px = im.load()
    for y in range(S):
        for x in range(S):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            r = math.hypot(dx, dy) / R
            if r > 0.87:
                continue
            a = math.atan2(dx, -dy)
            band = max(0.0, math.cos(2 * a)) ** 6 * 0.75 + max(0.0, math.cos(2 * (a - 0.9))) ** 14 * 0.25
            fade = min(1.0, r / 0.12) * min(1.0, (0.87 - r) / 0.1) * (0.55 + 0.45 * r)
            al = band * fade * 40
            if al > 0.5:
                px[x, y] = (190, 255, 215, int(al))
    return im


def preview_img(S, imgs, hh=10, mm=8, ss=32):
    out = imgs["dial"].convert("RGBA")
    out.alpha_composite(imgs["ring_lit"])
    out.alpha_composite(imgs["gems"])
    for key, ang in (("hour", (hh % 12 + mm / 60) * 30), ("minute", (mm + ss / 60) * 6), ("second", ss * 6)):
        if key == "second":
            out.alpha_composite(imgs["boss"])
        out.alpha_composite(imgs[key].rotate(-ang, resample=Image.BICUBIC, center=(S / 2, S / 2)))
    out.alpha_composite(imgs["cap"])
    return out.convert("RGB")


def lit_ring_still(S, frac=0.84):
    """Static stand-in for the live arc, for the picker preview."""
    rr, w = ring_geom(S)
    k = 4
    lay = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    c = S * k / 2
    box = [c - rr * k, c - rr * k, c + rr * k, c + rr * k]
    d.arc(box, -90, -90 + 360 * frac, fill=(127, 208, 165, 255), width=int(w * k))
    d.arc(box, -90, -90 + 360 * frac, fill=(191, 247, 217, 235), width=int(w * 0.5 * k))
    return lay.convert("RGBa").resize((S, S), Image.LANCZOS).convert("RGBA")


# ---------------------------------------------------------------- always-on: the window at night

# Moonlight behind the glass: (radius at S = 438, share of the lit brightness).
GHOST = 0.12                                         # the rest of the window: barely there, gone before the rim
MOON = ((0, 0.86), (30, 0.80), (58, 0.53), (70, 0.40), (78, GHOST), (150, GHOST), (198, GHOST * 0.6), (206, 0.0), (219, 0.0))
PETALS = 0.40                                        # six pairs of tall lancets, at 12, 2, 4, 6, 8 and 10
PETAL_R0, PETAL_R1 = 94, 140
JEWEL_R, JEWEL_SIZE, JEWEL_GLOW = 172, 15, 0.21      # the twelve outer quatrefoils, one at each hour


def night_window(S):
    """The lit glass with the lights turned down: the rosette, six pairs of lancets and twelve quatrefoils glow,
    the rest of the window is barely there, leading and stone are true black. Also keeps the twelve gold
    diamonds of the rim, faint, as hour markers. RGB."""
    k = 3
    u = S * k / 438
    c = S * k / 2
    big = dial_plain(S * k)
    r, g, _ = big.split()
    glass = ImageChops.multiply(ImageChops.subtract(g, r).point(lambda v: 255 if v > 18 else 0),
                                g.point(lambda v: 255 if v > 42 else 0))
    glass = glass.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MinFilter(7))

    def disc(rad):
        return [c - rad * u, c - rad * u, c + rad * u, c + rad * u]

    def moon(rad):
        for (r0, a), (r1, b) in zip(MOON, MOON[1:]):
            if rad <= r1:
                return a + (b - a) * (rad - r0) / (r1 - r0)
        return 0.0
    light = Image.new("L", (S * k, S * k), 0)
    d = ImageDraw.Draw(light)
    for i in range(219, 0, -1):
        d.ellipse(disc(i), fill=round(255 * moon(i - 0.5)))
    petals = Image.new("L", light.size, 0)
    pd = ImageDraw.Draw(petals)
    for i in range(PETAL_R1, PETAL_R0 - 1, -2):
        w = PETALS * (1 - 0.6 * (i - PETAL_R0) / (PETAL_R1 - PETAL_R0))
        for a in range(0, 360, 60):
            pd.pieslice(disc(i), a - 90 - 15, a - 90 + 15, fill=round(255 * w))
    pd.ellipse(disc(PETAL_R0), fill=0)
    light = ImageChops.lighter(light, petals)
    d = ImageDraw.Draw(light)
    for h in range(12):
        x = c + JEWEL_R * u * math.sin(math.radians(h * 30))
        y = c - JEWEL_R * u * math.cos(math.radians(h * 30))
        j = JEWEL_SIZE * u
        d.ellipse([x - j, y - j, x + j, y + j], fill=round(255 * JEWEL_GLOW))
    light = ImageChops.multiply(light, glass)
    out = ImageChops.multiply(big, Image.merge("RGB", [light] * 3))
    # the rim diamonds: pale metal only, inside a small disc at each hour
    marks = Image.new("L", (S * k, S * k), 0)
    md = ImageDraw.Draw(marks)
    for h in range(12):
        x = c + 209.5 * u * math.sin(math.radians(h * 30))
        y = c - 209.5 * u * math.cos(math.radians(h * 30))
        md.ellipse([x - 8 * u, y - 8 * u, x + 8 * u, y + 8 * u], fill=255)
    metal = ImageChops.multiply(marks, big.convert("L").point(lambda v: 255 if v > 80 else 0))
    out.paste(big.point(lambda v: v * 55 // 100), (0, 0), metal)
    return out.resize((S, S), Image.LANCZOS)


def night_part(im, level):
    """A lit sprite (hand with its shadow, or the boss) dimmed, same pixels and shape."""
    out = im.point([round(v * level) for v in range(256)] * 3 + list(range(256)))
    return out


def build(S):
    c = S / 2
    f = S / 438
    plain = dial_plain(S)
    imgs = {"dial": bake_track(plain, S), "gems": gems_overlay(S, plain), "sheen": sheen(S)}
    imgs["hour"], imgs["hour_aod"] = hour_hand(S)
    imgs["minute"], imgs["minute_aod"] = minute_hand(S)
    imgs["second"], imgs["second_aod"] = seconds_hand(S)
    imgs["boss"], imgs["cap"], imgs["boss_aod"] = boss(S)
    imgs["aod"] = night_window(S)
    for key in ("hour", "minute"):
        imgs[key + "_aod"] = night_part(imgs[key], 0.9)
    hub = imgs["boss"].copy()
    hub.alpha_composite(imgs["cap"])
    imgs["boss_aod"] = night_part(hub, 0.75)
    del imgs["second_aod"]
    imgs["ring_lit"] = lit_ring_still(S)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    shimmer = "([MINUTE] * 60 + [SECOND]) * 0.3"
    scene = "\n    ".join([
        group("active", S, [
            full_image("dial", S),
            full_image("sheen", S, f'<Transform target="angle" value="{shimmer}"/>'),
            lit_arc(S, 0, "clamp(3.6 * [BATTERY_PERCENT], 0, 359.4)", name="battery"),
            full_image("gems", S),
            rotating("hour", S, hour_expr),
            rotating("minute", S, min_expr),
            full_image("boss", S),
            full_image("second", S, SECOND_GLIDE),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            full_image("aod", S),
            hands(S, "hour_aod", "minute_aod"),
            full_image("boss_aod", S),
        ], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "preview": preview_img(S, imgs)}
