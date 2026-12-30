"""Sentinel: an armoured green digital face. A brushed-steel bezel with engraved segments and celtic
gold clasps at 3 and 9 frames a deep green plated dial with crackling green circuit lines. Big chrome
bevelled digits (a chamfered bitmap font, drawn here with a bevel, a chrome band, a mint rim glow and a
drop shadow) carry the time. Three glowing mint channels follow the dial ring: battery (top left),
steps (top right) and heart rate (bottom), each with a live fill, a bead and a value.

The bezel and plated dial are the owner's own design art (assets/sentinel_base.png: the baked-in time,
values, icons and arcs painted out); the digits, channels, icons, fills and text are rebuilt live."""
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from faces.lib import *

NAME = "Sentinel"
CLOCK = "DIGITAL"

ASSET = Path(__file__).with_name("assets") / "sentinel_base.png"
MINT = "#7fe9ac"
MINT_RGB = (127, 233, 172)
HEART_Y = 0.718      # heart icon centre, fraction of the face
BATT_W, STEP_W = 11, 15
R_ARC = 587          # channel radius, in design px (bezel outer radius = 875)
ARCS = {             # clockwise degrees from 12 o'clock: channel, fill
    "batt": ((-69, -19), (-65, -23)),
    "steps": ((17, 66), (21, 62)),
    "heart": ((146, 214), (151, 209)),
}


def kk(S):
    return S / 1750.0


def pt(S, x, y):
    """Design px (2048 frame, centre 1024) to face px."""
    return S / 2 + (x - 1024) * kk(S), S / 2 + (y - 1024) * kk(S)


# ---------------------------------------------------------------- chrome digits

GW, GH, T = 100, 140, 27
GLYPHS = {
    "0": ([[(0, 0), (100, 0), (100, 140), (0, 140)]], [[(T, T), (100 - T, T), (100 - T, 140 - T), (T, 140 - T)]]),
    "1": ([[(40, 0), (86, 0), (86, 140), (58, 140), (58, 40), (14, 40), (14, 30)]], []),   # ink centred in its cell
    "2": ([[(0, 0), (100, 0), (100, 74), (27, 74), (27, 113), (100, 113), (100, 140), (0, 140), (0, 47), (73, 47), (73, 27), (0, 27)]], []),
    "3": ([[(0, 0), (100, 0), (100, 140), (0, 140), (0, 113), (73, 113), (73, 83), (14, 83), (14, 57), (73, 57), (73, 27), (0, 27)]], []),
    "4": ([[(66, 0), (100, 0), (100, 140), (72, 140), (72, 113), (0, 113), (0, 88)]], [[(72, 40), (72, 88), (32, 88)]]),
    "5": ([[(0, 0), (100, 0), (100, 27), (27, 27), (27, 52), (100, 52), (100, 140), (0, 140), (0, 113), (73, 113), (73, 80), (0, 80)]], []),
    "6": ([[(0, 0), (100, 0), (100, 27), (27, 27), (27, 52), (100, 52), (100, 140), (0, 140)]], [[(27, 80), (73, 80), (73, 113), (27, 113)]]),
    "7": ([[(0, 0), (100, 0), (100, 140), (72, 140), (72, 27), (0, 27)]], []),
    "8": ([[(0, 0), (100, 0), (100, 140), (0, 140)]], [[(27, 27), (73, 27), (73, 56), (27, 56)], [(27, 84), (73, 84), (73, 113), (27, 113)]]),
    "9": ([[(0, 0), (100, 0), (100, 140), (0, 140), (0, 113), (73, 113), (73, 88), (0, 88)]], [[(27, 27), (73, 27), (73, 61), (27, 61)]]),
}


def _chamfer(poly, d, corners_only=False):
    out = []
    n = len(poly)
    for i in range(n):
        p0, p1, p2 = poly[i - 1], poly[i], poly[(i + 1) % n]
        dd = d
        if corners_only and not (p1[0] in (0, GW) and p1[1] in (0, GH)):
            dd = 0
        if dd <= 0:
            out.append(p1)
            continue
        for q in (p0, p2):
            dx, dy = q[0] - p1[0], q[1] - p1[1]
            L = math.hypot(dx, dy)
            t = min(dd, L * 0.4) / L
            out.append((p1[0] + dx * t, p1[1] + dy * t))
    return out


def _glyph_mask(ch, w, h, k):
    m = Image.new("L", (round(w * k), round(h * k)), 0)
    dr = ImageDraw.Draw(m)
    sx, sy = w * k / GW, h * k / GH
    if ch == ":":
        s = 27
        x0 = (GW - s) / 2
        for y0 in (30, 83):
            dr.polygon([(x0 * sx, y0 * sy), ((x0 + s) * sx, y0 * sy), ((x0 + s) * sx, (y0 + s) * sy), (x0 * sx, (y0 + s) * sy)], fill=255)
        return m
    outer, holes = GLYPHS[ch]
    for poly in outer:
        dr.polygon([(x * sx, y * sy) for x, y in _chamfer(poly, 21, True)], fill=255)
    for poly in holes:
        dr.polygon([(x * sx, y * sy) for x, y in _chamfer(poly, 7)], fill=0)
    return m


def _vramp(h, stops):
    col = Image.new("RGB", (1, h))
    for y in range(h):
        col.putpixel((0, y), tuple(int(v) for v in ramp(stops, y / max(1, h - 1))))
    return col


def chrome_font(name, S, hpx, chars="0123456789:", mode="chrome"):
    """Bitmap font of bevelled chrome digits (mode 'chrome') or the same digits with the lights low (mode 'aod').
    Returns (images, xml, height, digit_top, digit_bottom)."""
    k = 4
    m = max(5, round(hpx * 0.1))          # margin for glow and shadow
    wd = round(hpx * 0.74)
    pad = round(hpx * 0.07)
    H = hpx + 2 * m
    imgs, rows = {}, []
    for ch in chars:
        gw = round(hpx * 0.26) if ch == ":" else wd
        adv = gw + 2 * m + (0 if ch == ":" else pad)
        mask_g = _glyph_mask(ch, gw if ch != ":" else hpx * 0.74, hpx, k)
        W = adv * k
        mask = Image.new("L", (W, H * k), 0)
        ox = (W - mask_g.width) // 2 if ch == ":" else m * k
        if ch == ":":
            ox = (W - round(hpx * 0.74 * k * 0.27)) // 2 - round(hpx * 0.74 * k * 0.365)
        mask.paste(mask_g, (ox, m * k))
        if mode == "aod":      # less glow, lower light
            out = _chrome_render(mask, k, hpx, m, 0.04).point([round(v * 0.82) for v in range(256)] * 3 + list(range(256)))
        else:
            out = _chrome_render(mask, k, hpx, m)
        out = out.convert("RGBa").resize((adv, H), Image.LANCZOS).convert("RGBA")
        key = f"{name}_{ord(ch):x}"
        imgs[key] = out
        rows.append(f'<Character name="{xml_escape(ch)}" resource="{key}" width="{adv}" height="{H}"/>')
    xml = f'<BitmapFont name="{name}">\n      ' + "\n      ".join(rows) + "\n    </BitmapFont>"
    return imgs, xml, H, m, m + hpx


def _chrome_render(mask, k, hpx, m, glow_k=0.55):
    W, H = mask.size
    bev = max(1.7, hpx * 0.05) * k
    A = mask.filter(ImageFilter.GaussianBlur(bev * 0.5))
    d = max(1, round(bev * 0.55))
    ahead = ImageChops.offset(A, -d, -d)      # height one step towards the lower right
    behind = ImageChops.offset(A, d, d)       # height one step towards the upper left
    lit = ImageChops.subtract(ahead, behind).point(lambda v: min(255, v * 3))      # slope facing the light
    dark = ImageChops.subtract(behind, ahead).point(lambda v: min(255, v * 3))     # slope facing away
    body = _vramp(H, [(0, "#a5abb0"), (0.14, "#c0c6cb"), (0.38, "#9ba3a9"), (0.50, "#6e767d"), (0.56, "#8d959c"),
                      (0.84, "#a2a9af"), (1, "#767e85")]).resize((W, H))
    body = ImageChops.add(body, Image.merge("RGB", [lit.point(lambda v: v * 2 // 5)] * 3))
    body = ImageChops.subtract(body, Image.merge("RGB", [dark.point(lambda v: v * 3 // 5)] * 3))
    face = body.convert("RGBA")
    face.putalpha(mask.filter(ImageFilter.GaussianBlur(k * 0.3)))
    glow_ = Image.new("RGBA", (W, H), MINT_RGB + (0,))
    glow_.putalpha(mask.filter(ImageFilter.GaussianBlur(k * 2.4)).point(lambda v: int(min(255, v * glow_k))))
    under = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    under.paste((0, 8, 4, 210), (int(k * 1.0), int(k * 2.2)), mask.filter(ImageFilter.GaussianBlur(k * 1.0)))
    res = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    res.alpha_composite(glow_)
    res.alpha_composite(under)
    res.alpha_composite(face)
    return res


# ---------------------------------------------------------------- art layers

def base_art(S):
    im = Image.open(ASSET).convert("RGB").resize((S, S), Image.LANCZOS)
    return circle_clip(im)


def _pill(mask, S, k, a0, a1, r, w, fill=255):
    """Round-capped arc channel on an L mask (supersampled by k)."""
    d = ImageDraw.Draw(mask)
    c = S / 2
    rr = w / 2 * k
    n = max(2, int((a1 - a0) * 4))
    for i in range(n + 1):
        x, y = polar(c, c, r, a0 + (a1 - a0) * i / n)
        x, y = x * k, y * k
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=fill)


def channels(S):
    """The three recessed channels: a mint hairline outline, a dark well and a dim track."""
    k = 4
    s = kk(S)
    r = R_ARC * s
    lay = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    for key, ((a0, a1), (f0, f1)) in ARCS.items():
        wo = Image.new("L", (S * k, S * k), 0)
        wi = Image.new("L", (S * k, S * k), 0)
        wt = Image.new("L", (S * k, S * k), 0)
        _pill(wo, S, k, a0, a1, r, 46 * s)
        _pill(wi, S, k, a0, a1, r, 46 * s - 2.6)
        _pill(wt, S, k, f0, f1, r, 24 * s)
        halo = Image.new("RGBA", lay.size, MINT_RGB + (0,))
        halo.putalpha(wo.filter(ImageFilter.GaussianBlur(k * 3.4)).point(lambda v: int(v * 0.30)))
        lay.alpha_composite(halo)
        edge = Image.new("RGBA", lay.size, (96, 196, 138, 0))
        edge.putalpha(wo.point(lambda v: int(v * 0.8)))
        lay.alpha_composite(edge)
        well = Image.new("RGBA", lay.size, (8, 34, 22, 0))
        well.putalpha(wi.point(lambda v: int(v * 0.93)))
        lay.alpha_composite(well)
        trk = Image.new("RGBA", lay.size, (36, 104, 70, 0))
        trk.putalpha(wt.point(lambda v: int(v * 0.85)))
        lay.alpha_composite(trk)
    return down(lay, S)


def icons(S):
    """Mint glyphs: ECG trace and heart (battery and footprints move with their values, see pair_icons)."""
    k = 6
    s = kk(S)
    lay = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    col = MINT_RGB + (255,)

    def P(x, y):
        return x * k, y * k
    # ECG trace at the left end of the heart channel
    ex, ey = pt(S, 684, 1500)
    pts = [(-8, 0), (-3.5, 0), (-2, -3.6), (0.6, 5.2), (2.6, -6.4), (4.4, 2.2), (5.4, 0), (8, 0)]
    d.line([P(ex + x, ey + y) for x, y in pts], fill=col, width=int(1.5 * k), joint="curve")
    # heart above the BPM value
    hx, hy = S / 2, S * HEART_Y
    hs = 8.0
    hp = []
    for i in range(0, 361, 6):
        t = math.radians(i)
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        hp.append(P(hx + x * hs / 16, hy - y * hs / 16))
    d.polygon(hp, fill=col)
    return down(lay, S)


def pair_icons(S):
    """Small battery and footprints glyphs, each on its own tight canvas so it can sit beside its value."""
    k = 6
    s = S / 438
    col = MINT_RGB + (255,)
    out = {}
    w, h = BATT_W, 17
    lay = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([0, 2 * k, w * k - 1, h * k - 1], radius=2 * k, outline=col, width=int(1.6 * k))
    d.rectangle([3 * k, 0, (w - 3) * k, 2 * k], fill=col)
    d.rectangle([3 * k, 7 * k, (w - 3) * k, (h - 3) * k], fill=col)
    out["ic_batt"] = lay.resize((round(w * s), round(h * s)), Image.LANCZOS)
    w, h = STEP_W, 18
    lay = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    for cx, cy in ((3.8, 11.0), (11.2, 6.8)):
        sole = Image.new("L", (24 * k, 24 * k), 0)
        sd = ImageDraw.Draw(sole)
        sd.ellipse([9 * k, 5 * k, 15 * k, 14.6 * k], fill=255)
        sd.ellipse([9.6 * k, 16 * k, 14.4 * k, 20 * k], fill=255)
        sole = sole.rotate(-12, resample=Image.BICUBIC)
        lay.paste(col, (round((cx - 12) * k), round((cy - 12) * k)), sole)
    out["ic_steps"] = lay.resize((round(w * s), round(h * s)), Image.LANCZOS)
    return out


def energy_ring(S):
    """A soft mint glow hugging the circuit ring, brightest in three lobes. Rotated once a minute
    (SECOND_GLIDE) it reads as energy running along the crackling lines."""
    c = S / 2
    s = kk(S)
    N = S
    band = Image.new("L", (N * 2, N * 2), 0)
    bd = ImageDraw.Draw(band)
    r0, r1 = 612 * s * 2, 548 * s * 2
    bd.ellipse([N - r0, N - r0, N + r0, N + r0], fill=255)
    bd.ellipse([N - r1, N - r1, N + r1, N + r1], fill=0)
    band = band.filter(ImageFilter.GaussianBlur(9 * s * 2)).resize((S, S), Image.LANCZOS)
    lobes = Image.new("L", (S, S), 0)
    px = lobes.load()
    for y in range(S):
        for x in range(S):
            a = math.atan2(x + 0.5 - c, -(y + 0.5 - c))
            v = max(max(0.0, math.cos(a - i * 2.0944)) ** 5 for i in range(3))
            px[x, y] = int(255 * (0.10 + 0.90 * v))
    alpha = ImageChops.multiply(band, lobes).point(lambda v: int(v * 0.34))
    out = Image.new("RGBA", (S, S), (150, 255, 190, 0))
    out.putalpha(alpha)
    return out


def night_art(S):
    """Ambient: the same armoured case with its lights low. Soft light from the upper left on the steel bezel
    and the gold clasps, the green wedges and circuit lines glowing faintly, the dial falling to black."""
    base = base_art(S).convert("RGB")
    low = lights_down(base, level=0.46, black=0.58).convert("RGB")
    c = S / 2
    weight = Image.new("L", (S, S), 0)
    px = weight.load()
    for y in range(S):
        for x in range(S):
            dx, dy = (x + 0.5 - c) / c, (y + 0.5 - c) / c
            r = math.hypot(dx, dy)
            if r > 1:
                continue
            light = max(0.0, -(dx + dy) / (1.414 * max(r, 1e-6)))     # 1 towards the upper left
            if abs(dy) < 0.26 and abs(dx) > 0.70:
                w = 0.55                                               # around the two clasps
            elif r > 0.81:
                w = 0.06 + 0.94 * light ** 2.2
            else:
                w = 0.26
            px[x, y] = round(255 * w)
    weight = weight.filter(ImageFilter.GaussianBlur(2))
    out = ImageChops.multiply(low, Image.merge("RGB", [weight] * 3))
    r_, g_, _ = base.split()
    green = ImageChops.multiply(ImageChops.subtract(g_, r_).point(lambda v: 255 if v > 42 else 0),
                                g_.point(lambda v: 255 if v > 105 else 0)).filter(ImageFilter.GaussianBlur(0.6))
    out = ImageChops.lighter(out, ImageChops.multiply(base.point([round(v * 0.58) for v in range(256)] * 3),
                                                      Image.merge("RGB", [green] * 3)))
    out = Image.composite(out, Image.new("RGB", (S, S)), out.convert("L").point(lambda v: 0 if v < 14 else 255))
    # the gold clasps keep their engraving, the left one (nearer the light) a little brighter
    gold = lights_down(base, level=0.52, black=0.28, sat=1.0).convert("RGB")
    r_, _, b_ = base.split()
    warm = ImageChops.subtract(r_, b_).point(lambda v: 255 if v > 22 else 0).filter(ImageFilter.MedianFilter(5))
    side = Image.new("L", (S, S), 0)
    sd = ImageDraw.Draw(side)
    sd.rectangle([0, round(S * 0.36), round(S * 0.17), round(S * 0.64)], fill=255)
    sd.rectangle([round(S * 0.83), round(S * 0.36), S, round(S * 0.64)], fill=255)
    out = ImageChops.lighter(out, ImageChops.multiply(gold, Image.merge("RGB", [ImageChops.multiply(warm, side)] * 3)))
    # a smooth, faint green sheen on the upper plates of the dial
    sheen_ = Image.new("L", (S, S), 0)
    ImageDraw.Draw(sheen_).ellipse([S * 0.24, S * 0.14, S * 0.62, S * 0.42], fill=46)
    sheen_ = sheen_.filter(ImageFilter.GaussianBlur(S * 0.075))
    return ImageChops.lighter(out, ImageChops.multiply(base, Image.merge("RGB", [sheen_] * 3))).convert("RGBA")


# ---------------------------------------------------------------- live bits

def live_arcs(S):
    s = kk(S)
    c = S / 2
    r = R_ARC * s
    out = []

    def one(f0, f1, frac, reverse=False):
        span = f1 - f0
        end = f"{f0:g} + {span:g} * {frac}"
        for th, a, col in ((30 * s, 40, MINT), (24 * s, 70, MINT), (19 * s, 255, "#6fdc9c")):
            out.append(arc(S, c, c, r, th, f0, end, color=col, cap="ROUND").replace(f'"{argb(col)}"', f'"{argb(col, a)}"'))
        out.append(arc(S, c, c, r, 13 * s, f0, end, color="#a8f7c8", cap="ROUND"))
        br = max(3, round(10 * s))
        out.append(f'<PartDraw x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5"><Transform target="angle" value="{xml_escape(end)}"/>'
                   f'<Ellipse x="{round(c - br * 1.7)}" y="{round(c - r - br * 1.7)}" width="{round(br * 3.4)}" height="{round(br * 3.4)}"><Fill color="{argb("#9bf5c0", 70)}"/></Ellipse>'
                   f'<Ellipse x="{round(c - br)}" y="{round(c - r - br)}" width="{2 * br}" height="{2 * br}"><Fill color="{argb("#e8fff1")}"/></Ellipse></PartDraw>')
    (b0, b1) = ARCS["batt"][1]
    (s0, s1) = ARCS["steps"][1]
    (h0, h1) = ARCS["heart"][1]
    one(b0, b1, "clamp([BATTERY_PERCENT] / 100, 0, 1)")
    one(s0, s1, "clamp([STEP_COUNT] / ([STEP_GOAL] + 1), 0, 1)")
    one(h0, h1, "clamp([HEART_RATE] / 110, 0, 1)")
    return out


def labels(S):
    """Battery (left) and steps (right) as mirrored icon+value pairs on one line under their arcs, and the
    heart rate under its heart. A Condition picks the icon position by digit count so each pair stays centred."""
    u = S / 438
    c = S / 2
    size = 20 * u
    col = "#9af2bf"
    dig, pct, gap = 11.8, 17.0, 5      # system-font advances at 20 px

    def lab(cx, cy, w, tmpl, params):
        return text(cx - w / 2, cy - 15 * u, w, 30 * u, tmpl, params, size=size, color=col, weight="MEDIUM")

    def pair(cx, cy, icon, iw, ih, tmpl, src, suffix_w, max_digits):
        def body(n):
            tw = n * dig + suffix_w
            left = cx - (iw + gap + tw) * u / 2
            return (part_image(icon, left, cy - ih * u / 2, iw * u, ih * u)
                    + lab(left + (iw + gap) * u + tw * u / 2, cy, (tw + 16) * u, tmpl, [src]))
        ns = range(1, max_digits)
        ex = "".join(f'<Expression name="d{n}">{xml_escape(f"{src} < {10 ** n}")}</Expression>' for n in ns)
        cmps = "".join(f'<Compare expression="d{n}">{body(n)}</Compare>' for n in ns)
        return f'<Condition><Expressions>{ex}</Expressions>{cmps}<Default>{body(max_digits)}</Default></Condition>'

    y = 166 * u
    off = 72 * u
    hy = (S * HEART_Y) + 20 * u
    heart = (f'<Condition><Expressions><Expression name="none">{xml_escape("[HEART_RATE] <= 0")}</Expression></Expressions>'
             f'<Compare expression="none">{lab(c, hy, 120 * u, "-- BPM", [])}</Compare>'
             f'<Default>{lab(c, hy, 120 * u, "%s BPM", ["[HEART_RATE]"])}</Default></Condition>')
    return [pair(c - off, y, "ic_batt", BATT_W, 17, "%s%%", "[BATTERY_PERCENT]", pct, 3),
            pair(c + off, y, "ic_steps", STEP_W, 18, "%s", "[STEP_COUNT]", 0, 5),
            heart]


def build(S):
    c = S / 2
    imgs = {"base": base_art(S), "chan": channels(S), "icons": icons(S), "energy": energy_ring(S)}
    imgs.update(pair_icons(S))
    hpx = round(S * 0.1486)
    fi, fx, size, dtop, dbot = chrome_font("sn", S, hpx)
    ai, ax, asz, adt, adb = chrome_font("sa", S, hpx, mode="aod")
    imgs.update(fi)
    imgs.update(ai)
    ty = c - (dtop + dbot) / 2 - 1
    tya = c - (adt + adb) / 2 - 1

    imgs["aod"] = night_art(S)

    scene = "\n    ".join([
        group("active", S, [
            full_image("base", S),
            full_image("energy", S, SECOND_GLIDE),
            full_image("chan", S),
            *live_arcs(S),
            full_image("icons", S),
            time_text("hh:mm", 0, ty, S, size, "sn", size),
            *labels(S),
        ], "active"),
        group("ambient", S, [
            full_image("aod", S),
            time_text("hh:mm", 0, tya, S, asz, "sa", asz),
        ], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "bitmap_fonts": fx + "\n    " + ax, "preview": imgs["base"].convert("RGB")}
