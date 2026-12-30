"""Emerald: a dress watch with a deep sunburst dial, a gunmetal bezel with a lume minute track,
a raised steel-and-gold cluster at twelve, faceted lume batons, a date window at three and a
battery fuel gauge (E to F) in a sub-dial at six. Colourways: Emerald, Navy, Graphite (dial and seconds hand).

Built from the owner's design: the bezel, cluster, batons, date frame and the two main hands are
cropped from that artwork (toolkit/faces/assets/emerald_*.png, with the baked hands, numbers and
sub-dial removed); the sunburst dial is a clean greyscale re-creation that is tinted live, and
the minute ticks, sub-dial, gauge and seconds hands and date are rebuilt as live elements.
What moves: hour/minute hands, the green seconds hand (SECOND_GLIDE), the battery gauge, the date."""
from pathlib import Path

from PIL import ImageStat

from faces.lib import *
from faces.lib import _col
from faces.guilloche import night_hand, smooth

NAME = "Emerald"
CLOCK = "ANALOG"

ASSETS = Path(__file__).with_name("assets")

GAUGE = "-120 + 240 * clamp([BATTERY_PERCENT] / 100, 0, 1)"

# dial tint (white = this colour), seconds hand
THEMES = [
    ("Emerald", ["#1e4834", "#35915f"]),
    ("Navy", ["#2c4584", "#e2b650"]),
    ("Graphite", ["#3e4147", "#ee5a3c"]),
]

MINT = (186, 232, 198)
KSRC = 1636.0          # source pixels across the case in the design artwork
SUB_C = (1024, 1404)   # sub-dial disc centre in the artwork
SUB_R = 225
SUB_PIV = (1023.5, 1406.0)   # the small-seconds hand's pin
SUB_ANG = 29.8               # where the design's hand points (clockwise from twelve)
SRC = ASSETS / "emerald_subhand.png"   # the small hand, in the design's own 2048 px frame
# the small-seconds hand's outline in its own frame (x right, u along the hand, design px)
SUB_POLY = [(-10.3, -62), (11.3, -62), (11.3, -24), (10, 25), (9.3, 40), (8.3, 180), (0, 196), (-6.3, 183), (-8.3, 40), (-9.8, 25), (-10.3, -24)]
WIN = (1437, 955, 1610, 1095)     # date frame in the artwork
WIN_IN = (1463, 978, 1584, 1074)


def _rb(phi):
    """Radius (artwork px) of the dial's outer edge at an angle phi from twelve (the raised shelf curves in at the top)."""
    tab = [(0, 575), (10, 577), (20, 580), (30, 586), (40, 591), (45, 600), (50, 609), (55, 620), (60, 633),
           (65, 651), (70, 672), (75, 694), (80, 712), (85, 724), (90, 726), (180, 726)]
    phi = abs(((phi + 180) % 360) - 180)
    for (a0, r0), (a1, r1) in zip(tab, tab[1:]):
        if phi <= a1:
            return r0 + (r1 - r0) * (phi - a0) / (a1 - a0)


def _load(name, S):
    im = Image.open(ASSETS / name)
    if im.mode == "RGBA":
        return im.convert("RGBa").resize((S, S), Image.LANCZOS).convert("RGBA")
    return im.resize((S, S), Image.LANCZOS)


CHIP = [(686, 215), (737, 215), (737, 227), (709, 253), (686, 244)]   # asset px, round the leftover at two o'clock


def _furniture(S):
    """The furniture art with the leftover tip of the painted-out minute hand (beside the two o'clock baton)
    removed: the dial is mirror-symmetric, so that patch is taken from the clean ten o'clock side."""
    im = Image.open(ASSETS / "emerald_furniture.png").convert("RGBA")
    m = Image.new("L", (im.width * 4, im.height * 4), 0)
    ImageDraw.Draw(m).polygon([(x * 4, y * 4) for x, y in CHIP], fill=255)
    m = m.resize(im.size, Image.LANCZOS)
    flip = im.transpose(Image.FLIP_LEFT_RIGHT)
    # the light differs from side to side: match the patch to the dark metal just round it
    ring = ImageChops.subtract(m.filter(ImageFilter.MaxFilter(9)), m.filter(ImageFilter.MaxFilter(3)))
    ring = ImageChops.multiply(ring, im.getchannel("A"))
    ring = ImageChops.multiply(ring, ImageChops.lighter(im.convert("L"), flip.convert("L")).point(lambda v: 255 if v < 70 else 0))
    ring = ring.point(lambda v: 255 if v > 127 else 0)
    bands = []
    for a, b in zip(im.split()[:3], flip.split()[:3]):
        off = round(ImageStat.Stat(a, ring).mean[0] - ImageStat.Stat(b, ring).mean[0])
        bands.append(b.point(lambda v, off=off: max(0, min(255, v + off))))
    flip = Image.merge("RGBA", (*bands, flip.getchannel("A")))
    im = Image.composite(flip, im, m)
    return im.convert("RGBa").resize((S, S), Image.LANCZOS).convert("RGBA")


def _k(S):
    return S / KSRC


def _pt(S, x, y):
    k = _k(S)
    return S / 2 + (x - 1023.5) * k, S / 2 + (y - 1024.5) * k


def minute_ticks(S):
    """Printed lume minute ticks on the open part of the dial (the raised shelf at the top has none)."""
    k = _k(S)
    c = S / 2
    im, d = canvas(S)
    for m in range(60):
        if m % 5 == 0:
            continue
        ang = m * 6
        if _rb(ang) < 706:
            continue
        x0, y0 = polar(c, c, 668 * k, ang)
        x1, y1 = polar(c, c, 702 * k, ang)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=MINT + (225,), width=int(max(1.2, 7.5 * k) * SS))
    out = down(im, S)
    return out


def subdial_dial(S):
    """The sunken disc, greyscale so it takes the dial tint: fine concentric turning on a darker ground."""
    k = _k(S)
    cx, cy = _pt(S, *SUB_C)
    R = SUB_R * k
    N = SS * 2
    lay = Image.new("L", (S * N, S * N), 0)
    d = ImageDraw.Draw(lay)
    d.ellipse([(cx - R) * N, (cy - R) * N, (cx + R) * N, (cy + R) * N], fill=136)
    # concentric turning
    r = R - 1.2
    i = 0
    while r > 2:
        v = 128 + 22 * (0.5 + 0.5 * math.sin(i * 2.3))
        d.ellipse([(cx - r) * N, (cy - r) * N, (cx + r) * N, (cy + r) * N], outline=int(v), width=max(1, int(0.85 * N)))
        r -= 1.7
        i += 1
    lay = lay.resize((S, S), Image.LANCZOS)
    # soft light across the disc
    sh = Image.new("L", (S, S), 0)
    sd = ImageDraw.Draw(sh)
    sd.ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)
    rgba = Image.merge("RGBA", [lay, lay, lay, sh])
    # drop shadow ring just outside (the disc sits below the dial plane)
    ring = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rd.ellipse([cx - R - 1.5, cy - R - 1.5, cx + R + 1.5, cy + R + 1.5], fill=(0, 0, 0, 120))
    ring = ring.filter(ImageFilter.GaussianBlur(1.4))
    ring.alpha_composite(rgba)
    return ring


def subdial_marks(S):
    """The gauge: rim, ticks over the top half, the E and F brackets with their letters, in pale lume."""
    k = _k(S)
    cx, cy = _pt(S, *SUB_PIV)
    dcx, dcy = _pt(S, *SUB_C)
    R = SUB_R * k
    im, d = canvas(S)
    P = lambda x, y: (x * SS, y * SS)
    # polished rim, brighter on the lower right, with a faint shadow line inside
    d.ellipse([P(dcx - R, dcy - R), P(dcx + R, dcy + R)], outline=(120, 176, 140, 120), width=max(1, int(1.0 * SS)))
    d.arc([P(dcx - R, dcy - R), P(dcx + R, dcy + R)], 10, 130, fill=(170, 222, 188, 170), width=max(1, int(1.5 * SS)))
    r2 = R - 1.6
    d.ellipse([P(dcx - r2, dcy - r2), P(dcx + r2, dcy + r2)], outline=(0, 0, 0, 90), width=max(1, int(0.8 * SS)))
    for m in range(-14, 15):
        a = m * 6
        big = m % 5 == 0
        long_ = m == 0
        r0, r1, w, al = ((169, 206, 4.6, 235) if long_ else (177, 206, 4.0, 215) if big else (188, 206, 2.4, 150))
        x0, y0 = polar(cx, cy, r0 * k, a)
        x1, y1 = polar(cx, cy, r1 * k, a)
        d.line([P(x0, y0), P(x1, y1)], fill=MINT + (al,), width=int(max(0.8, w * k) * SS))
    # E and F brackets: a short inward stroke at nine / three, an arc down the side, and a hook
    ra = 201 * k
    box = [P(cx - ra, cy - ra), P(cx + ra, cy + ra)]
    col = (160, 214, 178, 205)
    wd = int(max(1.0, 3.6 * k) * SS)
    for s in (-1, 1):
        # arc between nine (270) and 240 compass, or three (90) and 120
        if s < 0:
            d.arc(box, 240 - 90, 270 - 90, fill=col, width=wd)
        else:
            d.arc(box, 90 - 90, 120 - 90, fill=col, width=wd)
        x0, y0 = cx + s * ra, cy - 3 * k
        d.line([P(x0, y0), P(cx + s * 168 * k, y0)], fill=col, width=wd)
        hx0, hy0 = polar(cx, cy, ra, 240 if s < 0 else 120)
        d.line([P(hx0, hy0), P(cx + s * 148.5 * k, cy + 85 * k)], fill=col, width=wd)
    # letters
    lw = int(max(1.0, 3.4 * k) * SS)
    lc = (160, 214, 178, 215)
    hh, ww = 15.5 * k, 9 * k
    for ch, lx in (("E", -138.5), ("F", 141.5)):
        x0, y0 = cx + lx * k - ww, cy + 119.5 * k - hh
        d.line([P(x0, y0), P(x0, y0 + 2 * hh)], fill=lc, width=lw)
        d.line([P(x0, y0), P(x0 + 2 * ww, y0)], fill=lc, width=lw)
        d.line([P(x0, y0 + hh), P(x0 + 1.7 * ww, y0 + hh)], fill=lc, width=lw)
        if ch == "E":
            d.line([P(x0, y0 + 2 * hh), P(x0 + 2 * ww, y0 + 2 * hh)], fill=lc, width=lw)
    return down(im, S)


def sub_hand(S):
    """Small-seconds hand with its hub and pin, lifted from the design: rotated upright about the pin and cut out
    along its outline. Returns (sprite of 2R x 2R pointing at 12, pivot at the centre; R)."""
    k = _k(S)
    R = round(SUB_R * k)
    px, py = SUB_PIV
    rot = Image.open(SRC).convert("RGB").rotate(SUB_ANG, resample=Image.BICUBIC, center=SUB_PIV)
    m = Image.new("L", (2048 * 2, 2048 * 2), 0)
    md = ImageDraw.Draw(m)
    md.polygon([((px + x) * 2, (py - u) * 2) for x, u in SUB_POLY], fill=255)
    md.ellipse([(px + 0.5 - 27.2) * 2, (py - 27.2) * 2, (px + 0.5 + 27.2) * 2, (py + 27.2) * 2], fill=255)
    m = m.resize((2048, 2048), Image.LANCZOS)
    lay = rot.convert("RGBA")
    lay.putalpha(m)
    half = R / k
    spr = lay.convert("RGBa").resize((2 * R, 2 * R), Image.LANCZOS, box=(px - half, py - half, px + half, py + half)).convert("RGBA")
    r_, g_, b_, a_ = spr.split()
    rgb = Image.merge("RGB", (r_, g_, b_)).filter(ImageFilter.UnsharpMask(radius=0.9, percent=45, threshold=2))
    return Image.merge("RGBA", (*rgb.split(), a_)), R


def hub(S):
    """Steel boss under the green cap."""
    c = S / 2
    N = 8
    im = Image.new("RGBA", (S * N, S * N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    R = 13.2
    for i in range(14):
        t = i / 13
        r = R * (1 - 0.82 * t)
        ox, oy = -0.22 * R * t, -0.28 * R * t
        g = int(84 + 168 * t ** 0.85)
        d.ellipse([(c + ox - r) * N, (c + oy - r) * N, (c + ox + r) * N, (c + oy + r) * N], fill=(g, g + 2, g + 4, 255))
    out = im.resize((S, S), Image.LANCZOS)
    return out


def shadow_of(spr, blur, alpha):
    a = spr.getchannel("A").point(lambda v: v * alpha // 255)
    sh = Image.new("RGBA", spr.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 255), (0, 0), a)
    return sh.filter(ImageFilter.GaussianBlur(blur))


def sub_gauge_xml(S, res, R, shadow=False):
    """The sub-dial hand as a battery gauge: E (-120 degrees) at 0 %, over the top, to F (+120) at 100 %."""
    cx, cy = _pt(S, *SUB_PIV)
    x, y = round(cx - R), round(cy - R)
    if shadow:
        x, y = x + 1, y + 2
    turn = (f'<Transform target="angle" value="{xml_escape(GAUGE)}">'
            '<Animation duration="0.9" interpolation="EASE_OUT"/></Transform>')
    return part_image(res, x, y, 2 * R, 2 * R, inner=turn)


def second_hand(S, colour, shadow=False):
    """The green seconds hand: a stem that tapers from the hub to the tip, a round counterweight on a short tail,
    and a lume dot in a ring two thirds out (measured on the design: 18 px wide at the hub, 9 at the tip,
    683 long, ball 30 px radius at 203 behind the pivot, dot 16 px inside a 24 px ring at 501)."""
    c = S / 2
    k = _k(S)
    off = 2 if shadow else 0
    col = argb("#000000", 85) if shadow else _col(colour)
    X = lambda u: round(c - u * k)
    segs = [(-190, 0, 19.6), (0, 200, 13.2), (200, 400, 11.6), (400, 560, 10.4), (560, 684, 9.2)]
    parts = ""
    for u0, u1, w in segs:
        parts += (f'<Line startX="{round(c)}" startY="{X(u0)}" endX="{round(c)}" endY="{X(u1)}">'
                  f'<Stroke color="{col}" thickness="{max(1.0, w * k):.2f}" cap="BUTT"/></Line>')
    rb = 23 * k
    parts += f'<Ellipse x="{round(c - rb)}" y="{X(-209) - round(rb)}" width="{2 * round(rb)}" height="{2 * round(rb)}"><Fill color="{col}"/></Ellipse>'
    ro = 23.5 * k
    parts += f'<Ellipse x="{round(c - ro)}" y="{X(501) - round(ro)}" width="{2 * round(ro)}" height="{2 * round(ro)}"><Fill color="{col}"/></Ellipse>'
    if not shadow:
        rl = 16.5 * k
        parts += (f'<Ellipse x="{round(c - rl)}" y="{X(501) - round(rl)}" width="{2 * round(rl)}" height="{2 * round(rl)}"><Fill color="#d6f3d9"/></Ellipse>')
        # the bright edge down the right of the stem
        parts += (f'<Line startX="{round(c) + 1}" startY="{X(20)}" endX="{round(c) + 1}" endY="{X(470)}"><Stroke color="#55ffffff" thickness="0.8" cap="BUTT"/></Line>')
    dx = 1 if shadow else 0
    return (f'<PartDraw x="{dx}" y="{off}" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}{parts}</PartDraw>')


def second_cap(S):
    """The green hub (35 px radius in the design) with its steel pin."""
    c = round(S / 2)
    k = _k(S)
    r = round(35.5 * k)
    rp = max(2, round(10.5 * k))
    return (f'<PartDraw x="0" y="0" width="{S}" height="{S}"><Ellipse x="{c - r}" y="{c - r}" width="{2 * r}" height="{2 * r}">'
            f'<Fill color="{cfg(1)}"/></Ellipse>'
            f'<Ellipse x="{c - r + 1}" y="{c - r + 1}" width="{2 * r - 2}" height="{2 * r - 2}"><Stroke color="#44ffffff" thickness="0.8"/></Ellipse>'
            f'<Ellipse x="{c - rp}" y="{c - rp}" width="{2 * rp}" height="{2 * rp}"><Fill color="#8b908d"/></Ellipse>'
            f'<Ellipse x="{c - rp + 1}" y="{c - rp + 1}" width="{2 * rp - 2}" height="{2 * rp - 2}"><Fill color="#2c302e"/></Ellipse></PartDraw>')


def date_window(S):
    x0, y0, x1, y1 = WIN_IN
    ax, ay = _pt(S, x0, y0)
    bx, by = _pt(S, x1, y1)
    return ax, ay, bx - ax, by - ay


# ---------------------------------------------------------------- always-on: the same watch in a dark room

def _weight(S, fn):
    """L mask from fn(r, angle) -> 0..1, with r as a share of the half size and angle clockwise from twelve."""
    n = S // 2
    m = Image.new("L", (n, n), 0)
    px = m.load()
    for y in range(n):
        dy = (y + 0.5) / n * 2 - 1
        for x in range(n):
            dx = (x + 0.5) / n * 2 - 1
            px[x, y] = round(255 * max(0.0, min(1.0, fn(math.hypot(dx, dy), math.atan2(dx, -dy)))))
    return m.resize((S, S), Image.BICUBIC)


def _lit_by(rgb, mask, level):
    """`rgb` scaled by `level`, kept where `mask` is white."""
    return ImageChops.multiply(rgb.point([min(255, round(v * level)) for v in range(256)] * 3), Image.merge("RGB", [mask] * 3))


def _black_below(rgb, floor=8):
    keep = rgb.convert("L").point(lambda v: 255 if v >= floor else 0)
    return Image.composite(rgb, Image.new("RGB", rgb.size, (0, 0, 0)), keep)


def _upper_left(r, a, r0, r1=1.0, power=3):
    """Weight of the bezel light: a band r0..r1, strongest towards half past ten."""
    band = smooth(r0 - 0.015, r0 + 0.015, r) * (1 - smooth(r1 - 0.012, r1 + 0.004, r))
    return band * max(0.0, math.cos(a - math.radians(315))) ** power


def _markers(S, spec):
    """Mask of the applied hour markers: {hour: (inner r, outer r, inner half width, outer half width)} in px at 438."""
    k = S / 438
    m = Image.new("L", (S * 4, S * 4), 0)
    d = ImageDraw.Draw(m)
    for h, (r0, r1, w0, w1) in spec.items():
        s, c_ = math.sin(math.radians(h * 30)), -math.cos(math.radians(h * 30))
        d.polygon([((219 + s * r - c_ * w) * k * 4, (219 + c_ * r + s * w) * k * 4)
                   for r, w in ((r0, w0), (r0, -w0), (r1, -w1), (r1, w1))], fill=255)
    return m.resize((S, S), Image.LANCZOS)


def night_dial(S):
    """Greyscale (tinted live with the dial colour): the sunburst as a deep glow that falls to black, and the
    sunken gauge disc as a faint real recess."""
    k = _k(S)
    art = _load("emerald_dial.png", S).convert("RGB")
    glow = _weight(S, lambda r, a: max(0.0, 1 - (r / 0.56) ** 2) ** 1.3)
    out = _lit_by(art, glow, 0.68)
    cx, cy = _pt(S, *SUB_C)
    R = SUB_R * k
    N = 4
    disc = Image.new("L", (S * N, S * N), 0)
    ImageDraw.Draw(disc).ellipse([(cx - R) * N, (cy - R) * N, (cx + R) * N, (cy + R) * N], fill=255)
    disc = disc.resize((S, S), Image.LANCZOS)
    out = Image.composite(_lit_by(out, disc, 0.45), out, disc)
    lip = Image.new("L", (S * N, S * N), 0)
    ImageDraw.Draw(lip).arc([(cx - R) * N, (cy - R) * N, (cx + R) * N, (cy + R) * N], -15, 120, fill=255, width=round(2.2 * N))
    lip = lip.filter(ImageFilter.GaussianBlur(2)).resize((S, S), Image.LANCZOS)
    out = ImageChops.lighter(out, lip.point(lambda v: v * 170 // 255).convert("RGB"))
    # ease the last steps into true black, so the glow has no visible edge
    out = out.point([0 if v <= 20 else round((v - 20) * 52 / 32) if v < 52 else v for v in range(256)] * 3)
    return circle_clip(out)


def night_furniture(S, fur):
    """Lume batons, the steel-and-gold lugs, the date frame and the bezel light, on transparency."""
    art = Image.new("RGB", (S, S), (0, 0, 0))
    art.paste(fur, (0, 0), fur.getchannel("A"))
    # lume and polished steel inside the bezel: the dark shelf falls away
    inner = _weight(S, lambda r, a: 1 - smooth(0.806, 0.816, r))
    out = _lit_by(lights_down(art, 1.0, 0.36, sat=0.95).convert("RGB"), inner, 0.60)
    lugs = Image.new("L", (S * 4, S * 4), 0)
    d = ImageDraw.Draw(lugs)
    for box in ((143, 9, 202, 96), (236, 9, 295, 96)):
        d.rectangle([v * S / 438 * 4 for v in box], fill=255)
    lugs = lugs.resize((S, S), Image.LANCZOS)
    gold = lights_down(art, 1.0, 0.34, sat=1.15).convert("RGB")
    out = ImageChops.lighter(out, _lit_by(gold, lugs, 0.62))
    rim = _weight(S, lambda r, a: _upper_left(r, a, 0.935, 0.968, 6))
    out = ImageChops.lighter(out, _lit_by(art, rim, 0.48))
    x0, y0, x1, y1 = WIN
    ax, ay = _pt(S, x0, y0)
    bx, by = _pt(S, x1, y1)
    frame = Image.new("L", (S, S), 0)
    fd = ImageDraw.Draw(frame)
    fd.rectangle([ax, ay, bx, by], fill=255)
    out = ImageChops.lighter(out, _lit_by(art, frame, 0.42))
    wx, wy, ww, wh = date_window(S)
    ImageDraw.Draw(out).rectangle([wx + 1, wy + 1, wx + ww - 1, wy + wh - 1], fill=(0, 0, 0))
    out = circle_clip(_black_below(out))
    res = out.convert("RGBA")
    res.putalpha(out.convert("L").point(lambda v: min(255, v * 9)))
    return res


def night_cap(S):
    """The hub by night: a greyscale boss (tinted with the seconds colour) round a dark pin."""
    c = S / 2
    N = 8
    r = 35.5 * _k(S)
    rp = max(2, 10.5 * _k(S))
    im = Image.new("RGBA", (S * N, S * N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for rr, v in ((r, 190), (r - 1.2, 150), (rp, 90), (rp - 1.1, 30)):
        d.ellipse([(c - rr) * N, (c - rr) * N, (c + rr) * N, (c + rr) * N], fill=(v, v, v, 255))
    return im.resize((S, S), Image.LANCZOS)


def build(S):
    c = S / 2
    imgs = {}
    dial = _load("emerald_dial.png", S).convert("RGB")
    dial = dial.convert("RGBA")
    dial.alpha_composite(subdial_dial(S))
    imgs["dial"] = dial.convert("RGB")
    fur = _furniture(S)
    fur.alpha_composite(minute_ticks(S))
    # window interior (kept empty: the live date sits in it)
    imgs["furn"] = fur
    imgs["subm"] = subdial_marks(S)
    hour = _load("emerald_hour.png", S)
    minute = _load("emerald_minute.png", S)
    imgs["hour"], imgs["minute"] = hour, minute
    imgs["hour_sh"], imgs["minute_sh"] = shadow_of(hour, 2.2, 140), shadow_of(minute, 2.0, 140)
    sub, R = sub_hand(S)
    imgs["subh"] = sub
    imgs["subh_sh"] = shadow_of(sub, 1.2, 150)
    imgs["hub"] = hub(S)
    # always-on: the same watch with the lights down (glow tinted live, lumed hands)
    imgs["aod_dial"] = night_dial(S)
    imgs["aod_furn"] = night_furniture(S, fur)
    imgs["hour_aod"] = night_hand(hour, lo=70, hi=214)
    imgs["minute_aod"] = night_hand(minute, lo=70, hi=214)
    imgs["cap_aod"] = night_cap(S)

    wx, wy, ww, wh = date_window(S)
    date = text(wx - 4, wy + wh / 2 - 21, ww + 8, 42, "%s", ["[DAY]"], size=round(S * 0.0575), color="#e8ece8", weight="MEDIUM")
    night_date = date.replace("#e8ece8", "#aab4ac")
    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    configs, strings = theme_config(THEMES, label="Dial")

    def tinted_(xml, i):
        return xml.replace("<PartImage ", f'<PartImage tintColor="{cfg(i)}" ', 1)

    scene = "\n    ".join([
        group("active", S, [
            tinted_(full_image("dial", S), 0),
            full_image("furn", S),
            full_image("subm", S),
            date,
            sub_gauge_xml(S, "subh_sh", R, shadow=True),
            sub_gauge_xml(S, "subh", R),
            part_image("hour_sh", 2, 3, S, S, inner=f'<Transform target="angle" value="{xml_escape(hour_expr)}"/>'),
            part_image("minute_sh", 2, 3, S, S, inner=f'<Transform target="angle" value="{xml_escape(min_expr)}"/>'),
            rotating("hour", S, hour_expr),
            rotating("minute", S, min_expr),
            second_hand(S, cfg(1), shadow=True),
            full_image("hub", S),
            second_hand(S, cfg(1)),
            second_cap(S),
        ], "active"),
        group("ambient", S, [tinted_(full_image("aod_dial", S), 0), full_image("aod_furn", S), night_date,
                             hands(S, "hour_aod", "minute_aod"), tinted_(full_image("cap_aod", S), 1)], "ambient"),
    ])

    # picker preview: 10:08:32
    prev = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    tintc = hexrgb(THEMES[0][1][0])
    dd = imgs["dial"].convert("RGBA")
    ch = dd.split()
    dd = Image.merge("RGBA", [ch[i].point(lambda v, m=tintc[i]: v * m // 255) for i in range(3)] + [ch[3]])
    prev.alpha_composite(dd)
    prev.alpha_composite(fur)
    prev.alpha_composite(imgs["subm"])
    for key, ang in (("hour", (10 + 8 / 60) * 30), ("minute", (8 + 32 / 60) * 6)):
        prev.alpha_composite(imgs[key + "_sh"].rotate(-ang, resample=Image.BICUBIC, center=(c, c)), (2, 3))
        prev.alpha_composite(imgs[key].rotate(-ang, resample=Image.BICUBIC, center=(c, c)))
    prev = circle_clip(prev).convert("RGBA")
    return {"images": imgs, "scene": scene, "preview": prev.convert("RGB"), "configs": configs, "strings": strings}
