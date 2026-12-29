"""Ranger: a field-watch face in dark gunmetal and green canvas. A scored gunmetal bezel with brass
corner screws, a textured olive-green dial with applied faceted batons, a recessed rune-engraved centre
plate, a date window at 3 and a small-seconds sub-dial at 6 with its own lume hand (SECOND_GLIDE).
Brushed-steel baton hands with a pale lume strip and an empty recess sweep over it; the long centre
seconds hand (with its counterweight) glides too. The date window shows the live day number.

The bezel, canvas dial and engraved plate are the owner's own design art (assets/ranger_clean.png: the leftovers of the painted-out hands
repaired from assets/ranger_base.png) with the
hands, sub-dial hand and date digits painted out. The hands, hub, seconds hand and sub-dial hand are lifted
from the same design (rotated upright about their pivots, cut out along their measured outlines) and
turned live, so they match it closely."""
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from faces.lib import *

NAME = "Ranger"
CLOCK = "ANALOG"

ASSET = Path(__file__).with_name("assets") / "ranger_clean.png"
SRC = ASSET.with_name("ranger_hands.png")   # the hands, in the design's own 2048 px frame

# design-art coordinates (2048 frame)
PIV = (1023, 1023)               # the base art is a 1500 px crop centred here
HUB = (1024.0, 1024.1)           # pivot of the centre hands (the pin)
SUB = (1024.1, 1322.9)           # pivot of the small-seconds hand
WIN = (1350, 995, 1455, 1062)    # the date window's white face
ANG = {"hour": 304.13, "minute": 52.8, "second": 204.9, "sub": 23.4}
CAP_R = 32.0                     # the hub boss; the hands tuck under it
SUB_R = 21.7                     # the small-seconds hub disc
SHADOW = (0, 0, 0)
_C = {}


def _design():
    if "d" not in _C:
        _C["d"] = Image.open(SRC).convert("RGB")
    return _C["d"]


def kk(S):
    return S / 1500.0


def pt(S, x, y):
    return S / 2 + (x - PIV[0]) * kk(S), S / 2 + (y - PIV[1]) * kk(S)


# ---------------------------------------------------------------- hands lifted from the design
# Outlines in the hand's own frame: x to the right, u along the hand from the pivot (design px).

MINUTE_POLY = [(-22.5, -96), (0.5, -107.5), (22, -96), (22, 491), (2.5, 518.5), (-16.5, 491)]
HOUR_POLY = [(-27.5, -97), (-2, -107.5), (22.5, -98), (22, 312), (-2, 348), (-24, 312)]
SUB_POLY = [(-7.2, -51), (7.8, -51), (7.8, 120), (3.2, 131), (-5.2, 120), (-7.2, 120)]
TAIL_POLY = [(-6, 18), (-8.6, 150), (-5.5, 160), (10.5, 160), (13.5, 150), (9.5, 18)]   # counterweight, frame pointing up


def _poly_mask(polys, pivot, circles=(), k=2, size=2048):
    m = Image.new("L", (size * k, size * k), 0)
    d = ImageDraw.Draw(m)
    px, py = pivot
    for poly in polys:
        d.polygon([((px + x) * k, (py - u) * k) for x, u in poly], fill=255)
    for cx, cy, r in circles:
        d.ellipse([(px + cx - r) * k, (py - cy - r) * k, (px + cx + r) * k, (py - cy + r) * k], fill=255)
    return m.resize((size, size), Image.LANCZOS)


def _upright(ang, pivot):
    return _design().rotate(ang, resample=Image.BICUBIC, center=pivot)


def _stem(pivot):
    """The long seconds hand, rebuilt from its cross-section (the design's line is 8 px of steel with a bright
    edge; the dial and the sub-dial behind it differ along its length, so sample it where it is on the dial)."""
    rot = _upright(ANG["second"], pivot)
    px, py = pivot
    cols = {}
    pix = rot.load()
    for x in range(-4, 6):
        rows = sorted(pix[int(round(px)) + x, int(round(py)) - u] for u in range(405, 500))
        cols[x] = rows[len(rows) // 2]
    im = Image.new("RGBA", (2048, 2048), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    alpha = {-4: 0.0, -3: 1.0, -2: 1.0, -1: 1.0, 0: 1.0, 1: 1.0, 2: 1.0, 3: 1.0, 4: 1.0, 5: 0.0}
    for x, a in alpha.items():
        if a <= 0:
            continue
        c = cols[x]
        d.rectangle([px + x - 0.0, py - 526, px + x + 1 - 0.01, py + 0], fill=c + (255,))
    # blunt, slightly chamfered tip
    tip = Image.new("L", (2048, 2048), 0)
    ImageDraw.Draw(tip).polygon([(px - 3.5 + 0.5, py), (px - 3.5 + 0.5, py - 521), (px + 0.5, py - 527.5), (px + 4.5, py - 521), (px + 4.5, py)], fill=255)
    return im, tip


def _tail(pivot):
    rot = _upright(ANG["second"] + 180, pivot)
    m = _poly_mask([TAIL_POLY], pivot)
    lay = rot.convert("RGBA")
    lay.putalpha(m)
    return lay.rotate(180, resample=Image.BICUBIC, center=pivot)


def _crop_screen(S, im, pivot, half=750.0):
    """Cut a 1500 px window of the 2048 design centred on `pivot` and resample it to S x S (premultiplied)."""
    px, py = pivot
    return im.convert("RGBa").resize((S, S), Image.LANCZOS, box=(px - half, py - half, px + half, py + half)).convert("RGBA")


def _finish(small, shadow=(0.0, 0.0), blur=1.6, alpha=120, sharpen=True):
    """Return (sprite, shadow layer). The shadow is a separate, softly blurred silhouette that the scene offsets."""
    r_, g_, b_, a_ = small.split()
    rgb = Image.merge("RGB", (r_, g_, b_))
    if sharpen:
        rgb = rgb.filter(ImageFilter.UnsharpMask(radius=0.9, percent=55, threshold=2))
    spr = Image.merge("RGBA", (*rgb.split(), a_))
    sh = Image.new("RGBA", small.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, alpha), (0, 0), a_)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    return spr, sh


def _outline(spr, col=(150, 154, 152)):
    a = spr.getchannel("A").point(lambda v: 255 if v > 110 else 0)
    edge = ImageChops.subtract(a, a.filter(ImageFilter.MinFilter(3)))
    o = Image.new("RGBA", spr.size, (0, 0, 0, 0))
    o.paste(col, (0, 0), edge)
    return o


def _hand(S, name, poly):
    pivot = HUB
    rot = _upright(ANG[name], pivot)
    m = _poly_mask([poly], pivot)
    # nothing of the hand under the hub boss
    ImageDraw.Draw(m).ellipse([pivot[0] - CAP_R + 1, pivot[1] - CAP_R + 1, pivot[0] + CAP_R - 1, pivot[1] + CAP_R - 1], fill=0)
    lay = rot.convert("RGBA")
    lay.putalpha(m)
    spr, sh = _finish(_crop_screen(S, lay, pivot), blur=1.5 * S / 438, alpha=125)
    return spr, sh, _outline(spr)


def hour_hand(S):
    return _hand(S, "hour", HOUR_POLY)


def minute_hand(S):
    return _hand(S, "minute", MINUTE_POLY)


def seconds_hand(S):
    pivot = HUB
    stem, tip = _stem(pivot)
    sm = ImageChops.multiply(stem.getchannel("A"), tip)
    ImageDraw.Draw(sm).ellipse([pivot[0] - CAP_R + 1, pivot[1] - CAP_R + 1, pivot[0] + CAP_R - 1, pivot[1] + CAP_R - 1], fill=0)
    stem.putalpha(sm)
    lay = stem.copy()
    lay.alpha_composite(_tail(pivot))
    ImageDraw.Draw(lay).ellipse([0, 0, 0, 0])
    a = lay.getchannel("A")
    ImageDraw.Draw(a).ellipse([pivot[0] - CAP_R + 1, pivot[1] - CAP_R + 1, pivot[0] + CAP_R - 1, pivot[1] + CAP_R - 1], fill=0)
    lay.putalpha(a)
    small = _crop_screen(S, lay, pivot)
    # the line is only ~2 px wide here: keep it from softening
    spr, sh = _finish(small, blur=1.3 * S / 438, alpha=110, sharpen=False)
    return spr, sh


def sub_hand(S):
    """The small-seconds hand with its hub disc, as a small sprite centred on the sub-dial pivot."""
    pivot = SUB
    rot = _upright(ANG["sub"], pivot)
    m = _poly_mask([SUB_POLY], pivot, circles=[(0, 0, SUB_R - 0.4)])
    lay = rot.convert("RGBA")
    lay.putalpha(m)
    R = sub_radius(S)
    half = R / kk(S)
    px, py = pivot
    small = lay.convert("RGBa").resize((2 * R, 2 * R), Image.LANCZOS, box=(px - half, py - half, px + half, py + half)).convert("RGBA")
    spr, sh = _finish(small, blur=1.2 * S / 438, alpha=125)
    return spr, sh


def sub_radius(S):
    return int(math.ceil(140 * kk(S))) + 6


def cap_image(S):
    """The design's hub boss with its pin (round, so no rotation needed), over the hands."""
    px, py = HUB
    m = Image.new("L", (4096, 4096), 0)
    ImageDraw.Draw(m).ellipse([(px - CAP_R) * 2, (py - CAP_R) * 2, (px + CAP_R) * 2, (py + CAP_R) * 2], fill=255)
    m = m.resize((2048, 2048), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.7))
    lay = _design().convert("RGBA")
    lay.putalpha(m)
    small = _crop_screen(S, lay, HUB)
    spr, sh = _finish(small, blur=2.0 * S / 438, alpha=150)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    shs = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    shs.paste(sh, (int(round(1 * S / 438)), int(round(2 * S / 438))))
    out.alpha_composite(shs)
    out.alpha_composite(spr)
    return out


# ---------------------------------------------------------------- live pieces

def sub_seconds(S, img, shadow=False):
    sx, sy = pt(S, *SUB)
    R = sub_radius(S)
    x, y = round(sx - R), round(sy - R)
    if shadow:
        x, y = x + 1, y + 2
    return part_image(img, x, y, 2 * R, 2 * R, inner=SECOND_GLIDE)


def date_text(S):
    x0, y0, x1, y1 = WIN
    ax, ay = pt(S, x0, y0)
    bx, by = pt(S, x1, y1)
    size = 22
    h = size * 1.5
    return text(ax - 4, (ay + by) / 2 - h / 2 + 0.5, (bx - ax) + 8, h, "%s", ["[DAY]"], size=size, color="#1c1d1f", weight="NORMAL")


# ---------------------------------------------------------------- assembly

def _rot(im, ang, S, off=(0, 0)):
    return im.rotate(-ang, resample=Image.BICUBIC, center=(S / 2 + off[0], S / 2 + off[1]))


def _preview(S, imgs, hh=10, mm=8, ss=32):
    out = imgs["base"].convert("RGBA")
    k = S / 438
    for key, ang in (("hour", (hh % 12 + mm / 60) * 30), ("minute", (mm + ss / 60) * 6)):
        sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        sh.paste(_rot(imgs[key + "_sh"], ang, S), (int(round(2 * k)), int(round(5 * k))))
        out.alpha_composite(sh)
        out.alpha_composite(_rot(imgs[key], ang, S))
    out.alpha_composite(imgs["cap"])
    return circle_clip(out).convert("RGB")


def build(S):
    c = S / 2
    imgs = {"base": circle_clip(Image.open(ASSET).convert("RGB").resize((S, S), Image.LANCZOS))}
    imgs["hour"], imgs["hour_sh"], imgs["hour_aod"] = hour_hand(S)
    imgs["minute"], imgs["minute_sh"], imgs["minute_aod"] = minute_hand(S)
    imgs["second"], imgs["second_sh"] = seconds_hand(S)
    imgs["sub"], imgs["sub_sh"] = sub_hand(S)
    imgs["cap"] = cap_image(S)

    # ambient: hairline bezel ring, twelve ticks, outlined hands, sub-dial ring
    am, ad = canvas(S)
    for r_ in (S * 0.4985, S * 0.378):
        ad.ellipse([(c - r_) * SS, (c - r_) * SS, (c + r_) * SS, (c + r_) * SS], outline=(84, 86, 88, 255), width=int(1.1 * SS))
    for h in range(12):
        x0, y0 = polar(c, c, S * 0.395, h * 30)
        x1, y1 = polar(c, c, S * 0.432, h * 30)
        ad.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(150, 154, 152, 255), width=int((2.6 if h % 3 == 0 else 1.6) * SS))
    sx, sy = pt(S, *SUB)
    rs = S * 0.0985
    ad.ellipse([(sx - rs) * SS, (sy - rs) * SS, (sx + rs) * SS, (sy + rs) * SS], outline=(70, 72, 74, 255), width=int(1.0 * SS))
    imgs["aod"] = down(am, S)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    k = S / 438
    off = lambda x: x.replace('x="0" y="0"', f'x="{round(2 * k)}" y="{round(5 * k)}"', 1)
    scene = "\n    ".join([
        group("active", S, [
            full_image("base", S),
            date_text(S),
            sub_seconds(S, "sub_sh", shadow=True),
            sub_seconds(S, "sub"),
            off(rotating("hour_sh", S, hour_expr)),
            off(rotating("minute_sh", S, min_expr)),
            rotating("hour", S, hour_expr),
            rotating("minute", S, min_expr),
            off(full_image("second_sh", S, SECOND_GLIDE)),
            full_image("second", S, SECOND_GLIDE),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [full_image("aod", S), hands(S, "hour_aod", "minute_aod")], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "preview": _preview(S, imgs)}
