"""Sentinel Chrono: the analog sibling of Sentinel. A weathered steel bezel with brass studs and green
lume wedges frames a green canvas dial with a luminous minute track. Three recessed steel-ringed
sub-dials carry live data: battery (top), heart rate (lower left) and steps (lower right), each a
glowing mint gauge with an icon and its value. Open-frame steel hands with green lume blades sweep over
it, and the centre seconds hand glides (SECOND_GLIDE).

The bezel, track, markers and canvas dial are the owner's own design art (assets/sentinel_chrono_base.png,
with the hands and the sub-dial gauges painted out); hands, gauges, icons and values are rebuilt live."""
import math
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from faces.lib import *
from faces.guilloche import night_hand

NAME = "Sentinel Chrono"
CLOCK = "ANALOG"

ASSET = Path(__file__).with_name("assets") / "sentinel_chrono_base.png"
MINT = "#7fe9ac"
MINT_RGB = (127, 233, 172)
LUME = (150, 246, 188)
STEEL_LIT = (212, 216, 214)
STEEL_SHD = (112, 118, 116)

# design-art coordinates (2048 frame, centre 1024)
SUBS = {"batt": (1025, 675), "heart": (692, 1215), "steps": (1351, 1215)}
SUB_R = 167          # dark disc radius
ARC_R = 122          # gauge radius
ARC_SPAN = (-115, 115)


def kk(S):
    return S / 1786.0


def pt(S, x, y):
    return S / 2 + (x - 1024) * kk(S), S / 2 + (y - 1024) * kk(S)


def _P(*pts, k=SS):
    return [(x * k, y * k) for x, y in pts]


# ---------------------------------------------------------------- base dial and hands (from the design)
# Both are taken from the owner's design image: the dial is the design with the hands painted out (by copying
# the dial from the other three quarter-turns, which keeps the weave, rings and ticks aligned), the sub-dial
# faces are taken from the prepared asset (gauges removed), and the hands and hub are lifted from the design
# (isolated by colour and connectivity, straightened, and rotated live).

SRC = ASSET.with_name("sentinel_chrono_hands.png")   # the hands, in the design's own 2048 px frame
PIV = (1024, 1025)                       # pivot (hub pin) in the 2048 design
ANG = {"hour": 303.05, "minute": 52.6, "second": 203.7}
WEIGHT_TIP = [(1077.5, 865.8), (1093.3, 860.8), (1102.5, 875.8), (1092.4, 900), (1064.5, 900)]
HUB_CUT = 66                             # hands are separated from each other by cutting the hub disc out
_C = {}


def _design():
    if "d" not in _C:
        _C["d"] = Image.open(SRC).convert("RGB")
    return _C["d"]


def _classify(im):
    """Hard mask of steel (neutral grey) and lume (bright green) pixels."""
    r, g, b = im.split()
    gr = ImageChops.subtract(g, r)
    lum = im.convert("L")
    steel = ImageChops.multiply(gr.point(lambda v: 255 if v <= 16 else 0), lum.point(lambda v: 255 if v > 48 else 0))
    lume = ImageChops.multiply(gr.point(lambda v: 255 if v > 45 else 0), lum.point(lambda v: 255 if v > 150 else 0))
    return ImageChops.lighter(steel, lume).filter(ImageFilter.MedianFilter(3))


def _pieces():
    """Per-hand masks (2048 canvas): the steel and lume pieces of each hand, found by flood fill."""
    if "pieces" in _C:
        return _C["pieces"]
    px, py = PIV
    m = _classify(_design())
    full = m.copy()
    d = ImageDraw.Draw(m)
    for cx, cy in ((1025, 675), (692, 1215), (1351, 1215)):
        d.ellipse([cx - 222, cy - 222, cx + 222, cy + 222], fill=0)
    far = Image.new("L", m.size, 255)
    ImageDraw.Draw(far).ellipse([px - 690, py - 690, px + 690, py + 690], fill=0)
    m = ImageChops.subtract(m, far)
    ImageDraw.Draw(m).ellipse([px - HUB_CUT, py - HUB_CUT, px + HUB_CUT, py + HUB_CUT], fill=0)
    x0, y0, x1, y1 = 400, 400, 1700, 1750
    work = m.crop((x0, y0, x1, y1))
    W, H = work.size
    sel = {k: Image.new("L", (2048, 2048), 0) for k in ("hour", "minute", "second")}
    rules = [("hour", 300, 306, 0, 400), ("hour", 300, 306, 0, 400), ("minute", 50, 55, 250, 480),
             ("hour", 121, 126, 0, 150), ("minute", 231, 236, 0, 150), ("second", 202, 205, 300, 520),
             ("second", 21, 26, 0, 150)]
    for y in range(0, H, 3):
        for x in range(0, W, 3):
            if work.getpixel((x, y)) != 255:
                continue
            ImageDraw.floodfill(work, (x, y), 200, thresh=0)
            mk = work.point(lambda v: 255 if v == 200 else 0)
            work.paste(0, (0, 0), mk)
            bb = mk.getbbox()
            sx, sy = mk.resize((W, 1), Image.BOX), mk.resize((1, H), Image.BOX)
            xs = [sx.getpixel((i, 0)) for i in range(W)]
            ys = [sy.getpixel((0, j)) for j in range(H)]
            tx, ty = sum(xs), sum(ys)
            if tx < 300 * 255 / H:          # tiny speck
                continue
            cx_ = sum(i * v for i, v in enumerate(xs)) / tx + x0 - px
            cy_ = sum(j * v for j, v in enumerate(ys)) / ty + y0 - py
            rr, aa = math.hypot(cx_, cy_), math.degrees(math.atan2(cx_, -cy_)) % 360
            for name, a0, a1, r0, r1 in rules:
                if a0 <= aa <= a1 and r0 <= rr <= r1:
                    layer = Image.new("L", (2048, 2048), 0)
                    layer.paste(mk, (x0, y0))
                    sel[name] = ImageChops.lighter(sel[name], layer)
                    break
    # the counterweight's tip lies over the battery sub-dial's bezel (cut out above): add it back by outline
    tip = Image.new("L", (2048, 2048), 0)
    ImageDraw.Draw(tip).polygon(WEIGHT_TIP, fill=255)
    sel["second"] = ImageChops.lighter(sel["second"], ImageChops.multiply(tip, full))
    # the seconds stem runs close along the heart sub-dial's bezel (which was cut out above): take it by band
    rot = full.rotate(ANG["second"], resample=Image.BILINEAR, center=PIV)
    bandm = Image.new("L", (2048, 2048), 0)
    ImageDraw.Draw(bandm).rectangle([px - 13, py - 690, px + 13, py - 60], fill=255)
    stem = ImageChops.multiply(rot, bandm).rotate(-ANG["second"], resample=Image.BILINEAR, center=PIV)
    sel["second"] = ImageChops.lighter(sel["second"], stem.point(lambda v: 255 if v > 128 else 0))
    # take back the steel next to the hub that the cut removed (the boss covers it), then keep to each hand
    out = {}
    for name, mk in sel.items():
        near = mk.filter(ImageFilter.MaxFilter(15))
        out[name] = (mk, ImageChops.multiply(near, full))
    _C["pieces"] = out
    return out


def _hand_sprite(S, name, shadow=(1.4, 3.0, 2.2, 150)):
    px, py = PIV
    piece, grown = _pieces()[name]
    rgb = _design().rotate(ANG[name], resample=Image.BICUBIC, center=PIV)
    comp = grown.rotate(ANG[name], resample=Image.BILINEAR, center=PIV)
    hard = comp.point(lambda v: 255 if v > 128 else 0)
    # fill the pinholes of the lume and the steel (not the open frame window)
    core = hard.filter(ImageFilter.MinFilter(3))
    alpha = ImageChops.lighter(hard.filter(ImageFilter.GaussianBlur(0.7)), core)
    # keep to a band around the hand's axis (the thin ring lines that touch the tips are not part of the hand)
    band = Image.new("L", alpha.size, 0)
    bd = ImageDraw.Draw(band)
    bd.rectangle([px - 62, 0, px + 62, 2047], fill=255)
    if name == "minute":
        bd.rectangle([0, 0, 2047, py - 560], fill=0)
        bd.rectangle([px - 44, py - 636, px + 44, py - 560], fill=255)
    alpha = ImageChops.multiply(alpha, band)
    cut = 30 if name == "second" else 58
    ImageDraw.Draw(alpha).ellipse([px - cut, py - cut, px + cut, py + cut], fill=0)
    inner = rgb.filter(ImageFilter.GaussianBlur(0.8))
    layer = Image.composite(rgb, inner, core).convert("RGBA")
    layer.putalpha(alpha)
    small = _to_screen(S, layer.convert("RGBa")).convert("RGBA")
    r_, g_, b_, a_ = small.split()
    crisp = Image.merge("RGB", (r_, g_, b_)).filter(ImageFilter.UnsharpMask(radius=0.9, percent=60, threshold=2))
    small = Image.merge("RGBA", (*crisp.split(), a_))
    k = S / 438
    dx, dy, blur, al = shadow
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh.paste((0, 0, 0, al), (int(round(dx * k)), int(round(dy * k))), small.getchannel("A"))
    sh = sh.filter(ImageFilter.GaussianBlur(blur * k))
    sh.alpha_composite(small)
    # ambient: the same hand, solid, in its own steel and lume, dimmed
    return sh, night_hand(small, lo=88, hi=215, halo=150)


def _to_screen(S, im):
    px, py = PIV
    h = 893
    return im.resize((S, S), Image.LANCZOS, box=(px - h, py - h, px + h, py + h))


def _polar_patch(rgb, wedges, rmin=36, rmax=70):
    """Paint the seconds hand out of the boss rings: pixels inside each wedge (angle, half-width in degrees)
    become a blend of the ring colour just outside the wedge on either side, at the same radius."""
    px, py = PIV
    out = rgb.copy()
    pix, src = out.load(), rgb.load()

    def samp(r, a):
        x, y = px + r * math.sin(math.radians(a)), py - r * math.cos(math.radians(a))
        x0, y0 = int(math.floor(x)), int(math.floor(y))
        fx, fy = x - x0, y - y0
        cs = [src[x0 + i, y0 + j] for j in (0, 1) for i in (0, 1)]
        w = [(1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy]
        return [sum(c[k] * wi for c, wi in zip(cs, w)) for k in range(3)]
    for a0, half in wedges:
        for y in range(int(py - rmax - 1), int(py + rmax + 2)):
            for x in range(int(px - rmax - 1), int(px + rmax + 2)):
                dx, dy = x - px, y - py
                r = math.hypot(dx, dy)
                if not (rmin < r < rmax):
                    continue
                d = (math.degrees(math.atan2(dx, -dy)) - a0 + 540) % 360 - 180
                if abs(d) > half:
                    continue
                t = (d + half) / (2 * half)
                c0, c1 = samp(r, a0 - half - 2.0), samp(r, a0 + half + 2.0)
                pix[x, y] = tuple(int(c0[k] + (c1[k] - c0[k]) * t) for k in range(3))
    return out


def hub_images(S):
    """Boss rings (drawn under the seconds hand) and cap (over it), from the design. Returns (rings, cap, hub_aod)."""
    px, py = PIV
    rgb = _polar_patch(_design(), ((ANG["second"], 19), (ANG["second"] + 180, 30)))
    out = []
    for r1 in (63.0, 35.0):
        m = Image.new("L", (4096, 4096), 0)
        ImageDraw.Draw(m).ellipse([(px - r1) * 2, (py - r1) * 2, (px + r1) * 2, (py + r1) * 2], fill=255)
        m = m.resize((2048, 2048), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
        layer = rgb.convert("RGBA")
        layer.putalpha(m)
        small = _to_screen(S, layer.convert("RGBa")).convert("RGBA")
        k = S / 438
        sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        sh.paste((0, 0, 0, 150), (int(round(1 * k)), int(round(2 * k))), small.getchannel("A"))
        sh = sh.filter(ImageFilter.GaussianBlur(2.0 * k))
        sh.alpha_composite(small)
        out.append(sh)
    hub = out[0].copy()
    hub.alpha_composite(out[1])
    ao = hub.point([round(v * 0.72) for v in range(256)] * 3 + list(range(256)))
    return out[0], out[1], ao


def _lowfreq(d, valid):
    """Smooth colour field of the dial: the mean colour of the valid pixels in 16 px cells, with the cells that
    have none filled by diffusion, scaled back up. Used to match brightness when copying dial from elsewhere."""
    n = 128
    vs = valid.resize((n, n), Image.BOX)
    vals = list(vs.getdata())
    chans = []
    for ch in d.split():
        pm = ImageChops.multiply(ch, valid.point(lambda v: 255 if v > 128 else 0))
        pc = list(pm.resize((n, n), Image.BOX).getdata())
        chans.append(pc)
    grid = [[None] * n for _ in range(n)]
    have = [[False] * n for _ in range(n)]
    for i in range(n * n):
        if vals[i] > 140:
            y, x = divmod(i, n)
            have[y][x] = True
            grid[y][x] = [chans[k][i] / (vals[i] / 255.0) for k in range(3)]
    for y in range(n):
        for x in range(n):
            if not have[y][x]:
                grid[y][x] = [60.0, 100.0, 70.0]
    for _ in range(120):
        new = [row[:] for row in grid]
        for y in range(1, n - 1):
            for x in range(1, n - 1):
                if not have[y][x]:
                    a, b, c_, e = grid[y - 1][x], grid[y + 1][x], grid[y][x - 1], grid[y][x + 1]
                    new[y][x] = [(a[k] + b[k] + c_[k] + e[k]) / 4 for k in range(3)]
        grid = new
    bands = []
    for k in range(3):
        im = Image.new("L", (n, n))
        im.putdata([max(0, min(255, int(round(grid[y][x][k])))) for y in range(n) for x in range(n)])
        bands.append(im.resize((2048, 2048), Image.BICUBIC).filter(ImageFilter.GaussianBlur(8)))
    return Image.merge("RGB", bands)


def clean_base(S):
    """The design with the hands, hub and seconds tip painted out, and the sub-dial faces from the prepared asset."""
    px, py = PIV
    d = _design()
    full = _classify(d)
    allm = ImageChops.lighter(ImageChops.lighter(_pieces()["hour"][1], _pieces()["minute"][1]), _pieces()["second"][1])
    ImageDraw.Draw(allm).ellipse([px - 72, py - 72, px + 72, py + 72], fill=255)
    # the shadows fall down and to the right
    sh = Image.new("L", allm.size, 0)
    sh.paste(allm, (10, 14))
    reg = ImageChops.lighter(allm, sh).filter(ImageFilter.MaxFilter(25))
    # sources must be free of hands, of the sub-dials, and of the hub
    bad = reg.copy()
    bd = ImageDraw.Draw(bad)
    for cx, cy in SUBS.values():
        bd.ellipse([cx - 245, cy - 245, cx + 245, cy + 245], fill=255)
    # where a hand lies over a sub-dial's bezel, copy the bezel from a clean stretch of the same bezel
    # (turning the dial about its own centre keeps the ring, its notches and its shadow in place)
    out0 = d.copy()
    subd = Image.new("L", allm.size, 0)
    fix = Image.new("L", allm.size, 0)
    for cx, cy in SUBS.values():
        disc = Image.new("L", allm.size, 0)
        ImageDraw.Draw(disc).ellipse([cx - 222, cy - 222, cx + 222, cy + 222], fill=255)
        ImageDraw.Draw(subd).ellipse([cx - 222, cy - 222, cx + 222, cy + 222], fill=255)
        todo_b = ImageChops.multiply(reg, disc)
        fix = ImageChops.lighter(fix, todo_b)
        for delta in (30, -30, 60, -60, 90, -90, 120, -120, 150, -150, 180):
            if not todo_b.getbbox():
                break
            src = d.rotate(delta, resample=Image.BICUBIC, center=(cx, cy))
            okm = ImageChops.invert(reg).rotate(delta, resample=Image.NEAREST, center=(cx, cy)).point(lambda v: 255 if v > 250 else 0)
            use = ImageChops.multiply(todo_b, okm)
            out0.paste(src, (0, 0), use.filter(ImageFilter.GaussianBlur(1.0)))
            todo_b = ImageChops.subtract(todo_b, use)
    d = out0
    valid = ImageChops.invert(bad)
    far2 = Image.new("L", d.size, 255)
    ImageDraw.Draw(far2).ellipse([px - 640, py - 640, px + 640, py + 640], fill=0)
    valid = ImageChops.subtract(valid, far2)
    lf = _lowfreq(d, valid)
    out = d.copy()
    feather = reg.filter(ImageFilter.GaussianBlur(3.0))
    reg = ImageChops.subtract(reg, subd)
    todo = reg.copy()
    for delta in (90, 270, 180, 45, 315, 135, 225, 60, 300, 120, 240, 30, 330, 150, 210, 15, 345, 165, 195, 75, 285):
        src = d.rotate(delta, resample=Image.NEAREST if delta % 90 == 0 else Image.BICUBIC, center=PIV)
        okm = ImageChops.invert(bad).rotate(delta, resample=Image.NEAREST, center=PIV).point(lambda v: 255 if v > 250 else 0)
        if not ImageChops.multiply(todo, okm).getbbox():
            continue
        use = ImageChops.multiply(todo, okm)
        corr = ImageChops.subtract(lf, lf.rotate(delta, resample=Image.BILINEAR, center=PIV), 1.0, 128)
        src = ImageChops.add(src, corr, 1.0, -128)
        out.paste(src, (0, 0), use)
        todo = ImageChops.subtract(todo, use)
    for dx, dy in ((0, 200), (0, 240), (0, 280), (-160, 220), (160, 220), (0, -230), (-250, 0), (250, 0), (0, 320)):
        if not todo.getbbox():
            break
        src = ImageChops.offset(d, dx, dy)
        okm = ImageChops.offset(valid, dx, dy).point(lambda v: 255 if v > 250 else 0)
        use = ImageChops.multiply(todo, okm)
        if not use.getbbox():
            continue
        corr = ImageChops.subtract(lf, ImageChops.offset(lf, dx, dy), 1.0, 128)
        out.paste(ImageChops.add(src, corr, 1.0, -128), (0, 0), use)
        todo = ImageChops.subtract(todo, use)
    if todo.getbbox():
        blur = d.filter(ImageFilter.GaussianBlur(14))
        out.paste(blur, (0, 0), todo)
    # feather the seams of the repaired areas
    base = d.copy()
    out = Image.composite(out, base, feather.point(lambda v: min(255, v * 2)))
    # sub-dial faces: the asset has them with the gauges removed
    asset = Image.open(ASSET).convert("RGB").resize((int(round(876 * 1790 / 876)), int(round(876 * 1790 / 876))), Image.LANCZOS)
    ox, oy = 1023.5 - 895, 1024 - 895
    for cx, cy in SUBS.values():
        m = Image.new("L", (4096, 4096), 0)
        ImageDraw.Draw(m).ellipse([(cx - 172) * 2, (cy - 172) * 2, (cx + 172) * 2, (cy + 172) * 2], fill=255)
        m = m.resize((2048, 2048), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5))
        layer = Image.new("RGB", (2048, 2048), (0, 0, 0))
        layer.paste(asset, (int(round(ox)), int(round(oy))))
        out.paste(layer, (0, 0), m)
    h = 893
    im = out.resize((S, S), Image.LANCZOS, box=(1024 - h, 1024 - h, 1024 + h, 1024 + h))
    return circle_clip(im)


# ---------------------------------------------------------------- sub-dial gauges

def _icons(S):
    """Static mint icons in the three sub-dials."""
    s = kk(S)
    k = 6
    lay = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    col = MINT_RGB + (255,)

    def P(x, y):
        return x * k, y * k
    # battery, top sub-dial
    bx, by = pt(S, *SUBS["batt"])
    by -= 7 * S / 438
    w, h = 24, 12
    d.rounded_rectangle([*P(bx - w / 2, by - h / 2), *P(bx + w / 2 - 2, by + h / 2)], radius=2.4 * k, outline=col, width=int(1.7 * k))
    d.rectangle([*P(bx + w / 2 - 1, by - 2.6), *P(bx + w / 2 + 1.2, by + 2.6)], fill=col)
    d.rectangle([*P(bx - w / 2 + 3.2, by - h / 2 + 3.2), *P(bx + w / 2 - 5.2, by + h / 2 - 3.2)], fill=col)
    # ECG trace and heart, heart-rate sub-dial
    hx, hy = pt(S, *SUBS["heart"])
    pts = [(-18, -6), (-9, -6), (-6, -13), (-1, 3), (3, -17), (7, -5), (9, -6), (18, -6)]
    d.line([P(hx + x * S / 438, hy + (y - 2) * S / 438) for x, y in pts], fill=col, width=int(1.7 * k), joint="curve")
    hp = []
    cx, cy, hs = hx, hy + 5.5 * S / 438, 4.4 * S / 438
    for i in range(0, 361, 6):
        t = math.radians(i)
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        hp.append(P(cx + x * hs / 16, cy - y * hs / 16))
    d.polygon(hp, fill=col)
    # shoe, steps sub-dial
    sx, sy = pt(S, *SUBS["steps"])
    shoe = [(-12, 0), (-12.5, -6), (-9, -9.5), (-4.5, -8), (-1, -11.5), (3, -10), (3, -6.5), (8, -4.5), (12.5, -2), (13.5, 0)]
    d.polygon([P(sx + x, sy - 9 + y) for x, y in shoe], fill=col)
    d.rounded_rectangle([*P(sx - 12.6, sy - 8.4), *P(sx + 14.2, sy - 6.0)], radius=1.2 * k, fill=col)
    d.line([P(sx - 17, sy - 12), P(sx - 14, sy - 12)], fill=col, width=int(1.0 * k))
    d.line([P(sx - 18, sy - 9.4), P(sx - 15, sy - 9.4)], fill=col, width=int(1.0 * k))
    return down(lay, S)


def gauges(S):
    """Live fill arcs for the three sub-dials (static tracks are drawn into 'tracks')."""
    s = kk(S)
    out = []
    ths = {"batt": 20 * s, "heart": 11 * s, "steps": 20 * s}
    fracs = {"batt": "clamp([BATTERY_PERCENT] / 100, 0, 1)",
             "heart": "clamp(([HEART_RATE] - 40) / 140, 0, 1)",
             "steps": "clamp([STEP_COUNT] / ([STEP_GOAL] + 1), 0, 1)"}
    for key, (x, y) in SUBS.items():
        cx, cy = pt(S, x, y)
        r = ARC_R * s
        a0, a1 = ARC_SPAN
        end = f"{a0} + {a1 - a0} * {fracs[key]}"
        th = ths[key]
        out.append(arc(S, cx, cy, r, th * 1.9, a0, end, color=MINT, cap="ROUND").replace(f'"{argb(MINT)}"', f'"{argb(MINT, 34)}"'))
        out.append(arc(S, cx, cy, r, th * 1.35, a0, end, color=MINT, cap="ROUND").replace(f'"{argb(MINT)}"', f'"{argb(MINT, 70)}"'))
        out.append(arc(S, cx, cy, r, th, a0, end, color="#79f0b0", cap="ROUND"))
        if key != "heart":
            out.append(arc(S, cx, cy, r, th * 0.45, a0, end, color="#c8ffe0", cap="ROUND"))
    return out


def tracks(S):
    s = kk(S)
    k = 4
    lay = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for key, (x, y) in SUBS.items():
        cx, cy = pt(S, x, y)
        r = ARC_R * s
        th = (22 if key != "heart" else 9) * s
        a0, a1 = ARC_SPAN
        box = [(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k]
        d.arc(box, a0 - 90, a1 - 90, fill=(40, 108, 74, 255), width=max(1, int(th * k)))
        for ang in (a0, a1):
            px, py = polar(cx, cy, r, ang)
            rr = th / 2 * k
            d.ellipse([px * k - rr, py * k - rr, px * k + rr, py * k + rr], fill=(40, 108, 74, 255))
        if key == "heart":
            for ang in (-62, 0, 62):
                x0, y0 = polar(cx, cy, r - 6 * s, ang)
                x1, y1 = polar(cx, cy, r + 14 * s, ang)
                d.line([x0 * k, y0 * k, x1 * k, y1 * k], fill=(60, 150, 100, 255), width=int(1.4 * k))
            d.line([(cx - r * 0.98) * k, cy * k - 8 * S / 438 * k, (cx - r * 0.5) * k, cy * k - 8 * S / 438 * k], fill=(40, 108, 74, 255), width=int(1.2 * k))
    return down(lay, S)


def value_labels(S):
    """Small values on each sub-dial's vertical axis, all on the same offset below the icon and inside the gauge."""
    u = S / 438
    size = 14 * u
    col = "#a4f5c6"

    def lab(key, tmpl, params):
        cx, cy = pt(S, *SUBS[key])
        half = round(28 * u)
        return text(round(cx) - half, cy + 16.5 * u - 11 * u, 2 * half, 22 * u, tmpl, params, size=size, color=col, weight="MEDIUM")

    heart = (f'<Condition><Expressions><Expression name="none">{xml_escape("[HEART_RATE] <= 0")}</Expression></Expressions>'
             f'<Compare expression="none">{lab("heart", "--", [])}</Compare>'
             f'<Default>{lab("heart", "%s", ["[HEART_RATE]"])}</Default></Condition>')
    return [lab("batt", "%s%%", ["[BATTERY_PERCENT]"]), heart, lab("steps", "%s", ["[STEP_COUNT]"])]


# ---------------------------------------------------------------- always-on

def night_art(S, base):
    """The same weathered case with its lights low: soft light from the upper left on the steel and brass,
    the green lume wedges as hour markers, the three sub-dials as faint recesses with no readings."""
    base = base.convert("RGB")
    low = lights_down(base, level=0.55, black=0.37).convert("RGB")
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
            px[x, y] = round(255 * (0.18 + 0.82 * light ** 1.5 if r > 0.83 else 0.36))
    weight = weight.filter(ImageFilter.GaussianBlur(2))
    out = ImageChops.multiply(low, Image.merge("RGB", [weight] * 3))
    # the lume wedges at the hours
    r_, g_, _ = base.split()
    green = ImageChops.multiply(ImageChops.subtract(g_, r_).point(lambda v: 255 if v > 60 else 0),
                                g_.point(lambda v: 255 if v > 150 else 0)).filter(ImageFilter.GaussianBlur(0.6))
    out = ImageChops.lighter(out, ImageChops.multiply(base.point([round(v * 0.52) for v in range(256)] * 3),
                                                      Image.merge("RGB", [green] * 3)))
    # sub-dials: the steel ring of each recess, lit on its upper left
    rings = Image.new("L", (S, S), 0)
    px = rings.load()
    rr = SUB_R * kk(S)
    for sx, sy in SUBS.values():
        cx, cy = pt(S, sx, sy)
        for y in range(int(cy - rr - 16), int(cy + rr + 17)):
            for x in range(int(cx - rr - 16), int(cx + rr + 17)):
                d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                if rr - 1 <= d <= rr + 13:
                    light = max(0.0, -((x - cx) + (y - cy)) / (1.414 * d))
                    px[x, y] = round(255 * (0.20 + 0.48 * light))
    out = ImageChops.lighter(out, ImageChops.multiply(base, Image.merge("RGB", [rings.filter(ImageFilter.GaussianBlur(0.8))] * 3)))
    keep = out.convert("L").point(lambda v: 0 if v < 8 else 255)
    return Image.composite(out, Image.new("RGB", (S, S)), keep).convert("RGBA")


# ---------------------------------------------------------------- assembly

def _rot(im, ang, S):
    return im.rotate(-ang, resample=Image.BICUBIC, center=(S / 2, S / 2))


def _preview(S, imgs, hh=10, mm=8, ss=32):
    out = imgs["base"].convert("RGBA")
    out.alpha_composite(imgs["tracks"])
    out.alpha_composite(imgs["icons"])
    for key, ang in (("hour", (hh % 12 + mm / 60) * 30), ("minute", (mm + ss / 60) * 6)):
        out.alpha_composite(_rot(imgs[key], ang, S))
    out.alpha_composite(imgs["hub"])
    out.alpha_composite(_rot(imgs["second"], ss * 6, S))
    out.alpha_composite(imgs["cap"])
    return circle_clip(out).convert("RGB")


def build(S):
    imgs = {"base": clean_base(S)}
    imgs["hour"], imgs["hour_aod"] = _hand_sprite(S, "hour")
    imgs["minute"], imgs["minute_aod"] = _hand_sprite(S, "minute")
    imgs["second"], _ = _hand_sprite(S, "second", shadow=(1.2, 2.6, 1.8, 120))
    imgs["hub"], imgs["cap"], imgs["hub_aod"] = hub_images(S)
    imgs["tracks"] = tracks(S)
    imgs["icons"] = _icons(S)

    imgs["aod"] = night_art(S, imgs["base"])

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    scene = "\n    ".join([
        group("active", S, [
            full_image("base", S),
            full_image("tracks", S),
            *gauges(S),
            full_image("icons", S),
            *value_labels(S),
            rotating("hour", S, hour_expr),
            rotating("minute", S, min_expr),
            full_image("hub", S),
            full_image("second", S, SECOND_GLIDE),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [full_image("aod", S), hands(S, "hour_aod", "minute_aod"), full_image("hub_aod", S)], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "preview": _preview(S, imgs)}
