"""Scarlet: a red sunburst chronograph with a champagne-gold bezel, a tachymeter scale (60 to 400),
gold-framed lume batons, a recessed date window and three LIVE sub-dials: BATTERY (left, 0 to 100 %),
HEART RATE (right, 40 to 200 bpm) and STEPS (bottom, 0 to 10 K). Skeleton gold hands with lume inlays and
an X-shaped counterweight hub, a steel seconds hand with a lume tip that sweeps smoothly (SECOND_GLIDE).

Built from the owner's design (all measurements below are in design pixels, 1652 px across the dial; K scales them):
- the bezel, tachymeter, gold minute track, screws, batons and the red dial are cropped from the artwork
  (assets/scarlet_base.png: hands, hub, sub-dials and date window painted out, see make_scarlet_assets_base.py;
  the last smears of the old hands at two o'clock repaired into scarlet_clean.png);
- the gold titles / scale labels / BPM of the sub-dials are keyed from the artwork (assets/scarlet_dialtext.png,
  see make_scarlet_assets_text.py) so the lettering is the design's own, at its own small size;
- the sub-dial metalwork (gold rim, gunmetal ring, turned centre, tick scales), the sub-dial hands, the date
  window (rotated, bevelled, inner shadow), its numerals, the hour / minute hands and the hub are drawn here.
Each gauge scale runs along the bottom of its dial: battery and steps 240 -> 120 degrees (0 -> 100 %), heart
rate 270 -> 120 degrees (40 -> 200 bpm), exactly where the design's printed scales put their ends."""
import random
from pathlib import Path

from PIL import ImageEnhance

from faces.lib import *
from faces.lib import _col
from faces.guilloche import night_hand, smooth

NAME = "Scarlet"
CLOCK = "ANALOG"

ASSETS = Path(__file__).with_name("assets")
KSRC = 1652.0
SRC_C = (1023.5, 1027.5)
SUBS = {"battery": (685.2, 1024.9), "heart": (1361.4, 1024.9), "steps": (1023.3, 1361.4)}
SUB_R = 211.5            # outer edge of the gold rim
DATE_C = (1371.9, 1378.9)
DATE_ANG = 42.0          # window rotation (clockwise) = the dial's angle at 4:30 minus 90
NUM_ANG = 38.0           # numerals are rotated a little less, as in the design
# gauge: (angle at minimum, angle at maximum), hand angle = A0 - (A0 - A1) * fraction
SWEEP = {"battery": (240.0, 120.0), "heart": (270.0, 120.0), "steps": (240.0, 120.0)}

GOLD_LIT = (236, 216, 177)
GOLD_MID = (206, 183, 140)
GOLD_DARK = (150, 122, 86)
GROOVE = (102, 89, 72)
LUME = (214, 247, 245)
TICK = (208, 187, 152)


def _k(S):
    return S / KSRC


def _pt(S, x, y):
    k = _k(S)
    return S / 2 + (x - SRC_C[0]) * k, S / 2 + (y - SRC_C[1]) * k


def _mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def _ramp(stops, t):
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if t <= p1:
            return _mix(c0, c1, (t - p0) / (p1 - p0))
    return stops[-1][1]


def _brush(im, amp=14, axis="v"):
    """Fine brushed streaks along the length of a part (adds to RGB, alpha untouched)."""
    w, h = im.size
    n = Image.effect_noise((w, 1), amp).resize((w, h), Image.NEAREST)
    rgb = ImageChops.add(im.convert("RGB"), Image.merge("RGB", (n, n, n)), 1.0, -128)
    out = rgb.convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


# ------------------------------------------------------------------ sub-dials

def sub_dial(S, kind, frac):
    """One sub-dial (recess ring, rim, gunmetal ring, turned centre, tick scale, keyed lettering).
    frac is the sub-pixel offset of the dial centre inside its pixel so the rim lands exactly on the artwork.
    Returns (image, half) where the image is 2*half square, centred on the dial."""
    k = _k(S)
    N = 4
    kk = k * N
    half = int(math.ceil(226 * k)) + 2
    D = 2 * half
    big = D * N
    fx, fy = frac
    cx, cy = half * N + fx * N, half * N + fy * N
    im = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    R = lambda r: r * kk

    # recess ring around the rim (dark red fading outward)
    r = 225.0
    while r > 210.5:
        t = (r - 211.0) / 14.0
        al = int(235 * max(0.0, 1 - t) ** 1.25)
        d.ellipse([cx - R(r), cy - R(r), cx + R(r), cy + R(r)], fill=(46, 8, 5, al))
        r -= 0.35
    # gold rim, lit from the top
    rim = [(0.0, (254, 240, 214)), (0.3, (234, 208, 166)), (0.65, (184, 152, 108)), (1.0, (150, 120, 84))]
    a = 0.0
    while a < 360:
        t = (1 - math.cos(math.radians(a - 322))) / 2
        d.pieslice([cx - R(SUB_R), cy - R(SUB_R), cx + R(SUB_R), cy + R(SUB_R)], a - 90.8, a - 88.2, fill=_ramp(rim, t) + (255,))
        a += 1.0
    # gunmetal ring with a soft sheen at the upper left
    d.ellipse([cx - R(205), cy - R(205), cx + R(205), cy + R(205)], fill=(34, 35, 30, 255))
    a = 0.0
    while a < 360:
        t = max(0.0, math.cos(math.radians(a - 318))) ** 2
        v = int(32 + 32 * t)
        d.pieslice([cx - R(204), cy - R(204), cx + R(204), cy + R(204)], a - 90.8, a - 88.2, fill=(v, v + 1, v - 3, 255))
        a += 1.0
    # bevel between ring and centre (light upper left, dark lower right)
    a = 0.0
    while a < 360:
        t = (1 + math.cos(math.radians(a - 320))) / 2
        v = int(30 + 62 * t ** 1.6)
        d.pieslice([cx - R(163), cy - R(163), cx + R(163), cy + R(163)], a - 90.8, a - 88.2, fill=(v, v, v - 5, 255))
        a += 1.0
    # turned centre: concentric grooves
    d.ellipse([cx - R(158), cy - R(158), cx + R(158), cy + R(158)], fill=(18, 18, 16, 255))
    r = 157.0
    while r > 3:
        ph = 0.5 + 0.5 * math.sin(2 * math.pi * r / 9.5)
        v = int(25 + 18 * ph ** 1.7)
        d.ellipse([cx - R(r), cy - R(r), cx + R(r), cy + R(r)], fill=(v, v, v - 2, 255))
        r -= 0.5
    sheen = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sheen)
    a = 0.0
    while a < 360:
        t = max(0.0, math.cos(math.radians(a - 320))) ** 3 + 0.6 * max(0.0, math.cos(math.radians(a - 140))) ** 3
        sd.pieslice([cx - R(157), cy - R(157), cx + R(157), cy + R(157)], a - 90.8, a - 88.0, fill=(255, 255, 255, int(20 * t)))
        a += 2.0
    msk = Image.new("L", (big, big), 0)
    ImageDraw.Draw(msk).ellipse([cx - R(157), cy - R(157), cx + R(157), cy + R(157)], fill=255)
    sheen.putalpha(ImageChops.multiply(sheen.getchannel("A"), msk))
    im.alpha_composite(sheen)
    d = ImageDraw.Draw(im)

    def tick(ang, r0, r1, w, col=TICK):
        s, c_ = math.sin(math.radians(ang)), -math.cos(math.radians(ang))
        nx, ny = -c_, s
        pts = []
        for rr, sg in ((r0, 1), (r0, -1), (r1, -1), (r1, 1)):
            pts.append((cx + (s * rr + nx * sg * w / 2) * kk, cy + (c_ * rr + ny * sg * w / 2) * kk))
        d.polygon(pts, fill=col + (255,))

    # outer ring ticks
    if kind == "heart":
        for j in range(24):
            if j % 6 == 0:
                tick(j * 15.0, 166.0, 197.0, 10.5)
            else:
                tick(j * 15.0, 168.0, 192.0, 4.6)
    else:
        for j in range(12):
            ang = j * 30.0
            if ang in (120.0, 150.0, 180.0, 210.0, 240.0):
                continue       # lettering zone (the 150 / 210 ticks come with the keyed lettering)
            if ang in (90.0, 270.0):
                tick(ang, 166.0, 197.0, 10.5)
            else:
                tick(ang, 167.0, 196.0, 6.6)
    # inner scale
    if kind == "battery":
        a0, a1, step, ref = 60.0, 300.0, 7.5, 60.0
    elif kind == "heart":
        a0, a1, step, ref = 120.0, 270.0, 6.0, 120.0
    else:
        a0, a1, step, ref = 42.0, 318.0, 6.0, 60.0
    for i in range(int(round((a1 - a0) / step)) + 1):
        ang = a0 + i * step
        q = (ang - ref) / 30.0
        if abs(q - round(q)) < 1e-6:
            tick(ang, 123.0, 148.5, 7.2)
        else:
            tick(ang, 133.0, 147.0, 3.5)
    # keyed lettering from the design (1 design px = 1 px in the atlas, dial centre at 226)
    atlas = Image.open(ASSETS / "scarlet_dialtext.png").convert("RGBA")
    idx = ("battery", "heart", "steps").index(kind)
    txt = atlas.crop((idx * 452, 0, idx * 452 + 452, 452))
    tw = int(round(452 * kk))
    txt = txt.resize((tw, tw), Image.LANCZOS)
    im.alpha_composite(txt, (int(round(cx - tw / 2)), int(round(cy - tw / 2))))
    return im.resize((D, D), Image.LANCZOS), half


def gauge_hand(S):
    """Sub-dial hand from the design: a steel lollipop hub with a short square tail and a pointer with a lume
    inlay. Pointing at 12 with the pivot at the image centre."""
    k = _k(S)
    N = 6
    kk = k * N
    half = int(math.ceil(156 * k))
    D = 2 * half
    big = D * N
    im = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = big / 2

    def P(*pts):
        return [(c + x * kk, c - y * kk) for x, y in pts]
    light, dark, edge = (200, 203, 199, 255), (142, 145, 141, 255), (240, 242, 238, 255)
    d.polygon(P((-11.5, 0), (11.5, 0), (11.5, -61), (-11.5, -61)), fill=light)
    d.polygon(P((0, 0), (11.5, 0), (11.5, -61), (0, -61)), fill=dark)
    d.polygon(P((-12.3, 0), (-7.6, 137), (-1.6, 148), (1.6, 148), (7.6, 137), (12.3, 0)), fill=light)
    d.polygon(P((0, 0), (0, 148), (1.6, 148), (7.6, 137), (12.3, 0)), fill=dark)
    d.line(P((-12.3, 0), (-7.6, 137), (-1.6, 148), (1.6, 148), (7.6, 137), (12.3, 0)), fill=edge, width=int(1.2 * kk))
    d.line(P((-11.5, 0), (-11.5, -61), (11.5, -61), (11.5, 0)), fill=edge, width=int(1.0 * kk))
    d.polygon(P((-6.3, 28), (-6.3, 125), (0, 136), (6.3, 125), (6.3, 28)), fill=(120, 136, 136, 255))
    d.polygon(P((-5.2, 29.5), (-5.2, 124.5), (0, 133.5), (5.2, 124.5), (5.2, 29.5)), fill=LUME + (255,))
    for r_, col in ((28.0, (96, 98, 96)), (27.0, (206, 208, 205)), (25.6, (154, 156, 152)), (22.0, (146, 148, 144)),
                    (10.8, (112, 94, 66)), (10.0, (226, 208, 172)), (8.0, (150, 128, 92)), (5.4, (48, 42, 34)),
                    (3.0, (170, 168, 160)), (1.4, (232, 230, 224))):
        d.ellipse([c - r_ * kk, c - r_ * kk, c + r_ * kk, c + r_ * kk], fill=col + (255,))
    return _brush(im.resize((D, D), Image.LANCZOS), 10)


def _shadow_of(spr, blur, alpha):
    a = spr.getchannel("A").point(lambda v: v * alpha // 255)
    sh = Image.new("RGBA", spr.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 255), (0, 0), a)
    return sh.filter(ImageFilter.GaussianBlur(blur))


# ------------------------------------------------------------------ hands

def gold_hand(S, tip, shoulder, hw, tail, tail_hw, lume, window, groove_hw, groove_top, lit="R", dark_col=GOLD_DARK):
    """Skeleton sword hand from the design with its counterweight tail: gold frame, pointed lume inlay, an open
    window (the dial shows through) and a dark groove along the centre. All sizes in design px, y up from the pivot,
    pointing at 12. lume = (top apex, shoulder, bottom, half width); window = (top, bottom)."""
    k = _k(S)
    M = 4
    kk = k * M
    img = Image.new("RGBA", (S * M, S * M), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = S * M / 2

    def P(*pts):
        return [(c + x * kk, c - y * kk) for x, y in pts]
    left_c, right_c = (dark_col, GOLD_LIT) if lit == "R" else (GOLD_LIT, dark_col)
    d.polygon(P((0, tip), (-hw, shoulder), (-hw, 0), (-tail_hw, 0), (-tail_hw, -tail), (0, -tail)), fill=left_c + (255,))
    d.polygon(P((0, tip), (hw, shoulder), (hw, 0), (tail_hw, 0), (tail_hw, -tail), (0, -tail)), fill=right_c + (255,))
    # outer frame bevel: a band along each edge, brighter on the lit side, darker on the shaded side
    e = 7.5
    shade = lambda col, is_lit: _mix(col, GOLD_LIT, 0.35) if is_lit else _mix(col, (96, 72, 44), 0.25)
    d.polygon(P((-hw, shoulder), (-hw, 0), (-hw + e, 0), (-hw + e, shoulder - 6)), fill=shade(left_c, lit == "L") + (255,))
    d.polygon(P((hw, shoulder), (hw, 0), (hw - e, 0), (hw - e, shoulder - 6)), fill=shade(right_c, lit == "R") + (255,))
    d.polygon(P((0, tip), (-hw, shoulder), (-hw + e, shoulder - 6), (0, tip - 14)), fill=_mix(left_c, (255, 245, 220), 0.25 if lit == "L" else 0.0) + (255,))
    d.polygon(P((0, tip), (hw, shoulder), (hw - e, shoulder - 6), (0, tip - 14)), fill=_mix(right_c, (255, 245, 220), 0.25 if lit == "R" else 0.0) + (255,))
    lw = int(1.3 * kk)
    d.line(P((0, tip), (-hw, shoulder), (-hw, -tail + 2)), fill=(_mix(left_c, (255, 248, 226), 0.6) if lit == "L" else (112, 86, 54)) + (255,), width=lw)
    d.line(P((0, tip), (hw, shoulder), (hw, -tail + 2)), fill=(_mix(right_c, (255, 248, 226), 0.6) if lit == "R" else (112, 86, 54)) + (255,), width=lw)
    # groove along the centre (dark inlay), down to the end of the counterweight
    d.rectangle([c - groove_hw * kk, c - groove_top * kk, c + groove_hw * kk, c + (tail - 1.5) * kk], fill=GROOVE + (255,))
    d.line([(c - groove_hw * kk, c - groove_top * kk), (c - groove_hw * kk, c + (tail - 1.5) * kk)], fill=(124, 108, 88, 255), width=max(1, int(0.8 * kk)))
    # lume pocket + lume (pointed top)
    t0, t1, b, lw_ = lume
    pad = 2.0
    d.polygon(P((-lw_ - pad, b - pad), (-lw_ - pad, t1 + 0.5), (0, t0 + pad), (lw_ + pad, t1 + 0.5), (lw_ + pad, b - pad)), fill=(118, 95, 62, 255))
    d.polygon(P((-lw_, b), (-lw_, t1), (0, t0), (lw_, t1), (lw_, b)), fill=LUME + (255,))
    d.line(P((-lw_, t1 - 1), (0, t0 - 1.2), (lw_, t1 - 1)), fill=(236, 253, 251, 255), width=max(1, int(0.9 * kk)))
    # open window: the dial shows through
    w0, w1 = window
    d.line([(c - lw_ * kk, c - w0 * kk), (c + lw_ * kk, c - w0 * kk)], fill=(92, 70, 44, 255), width=int(1.6 * kk))
    wm = Image.new("L", img.size, 255)
    ImageDraw.Draw(wm).rectangle([c - lw_ * kk, c - w0 * kk, c + lw_ * kk, c - w1 * kk], fill=0)
    img.putalpha(ImageChops.multiply(img.getchannel("A"), wm))
    return _brush(img.resize((S, S), Image.LANCZOS), 12)


def hub_gold(S):
    """The stepped gold hub under the seconds hand (two discs lit from the upper left, with a soft shadow)."""
    k = _k(S)
    M = 4
    kk = k * M
    img = Image.new("RGBA", (S * M, S * M), (0, 0, 0, 0))
    c = S * M / 2
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([c - 70 * kk + 3 * kk, c - 70 * kk + 5 * kk, c + 70 * kk + 3 * kk, c + 70 * kk + 5 * kk], fill=(0, 0, 0, 150))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4.5 * kk)))
    for r, c0, c1 in ((60.0, (212, 186, 142), (112, 88, 58)), (47.0, (232, 208, 168), (166, 136, 98))):
        n = int(2 * r * kk) + 2
        g = Image.new("RGBA", (n, n))
        gp = g.load()
        for y in range(n):
            for x in range(n):
                t = (x + y) / (2.0 * n)
                gp[x, y] = _mix(c0, c1, min(1.0, max(0.0, (t - 0.18) / 0.64))) + (255,)
        m = Image.new("L", (n, n), 0)
        ImageDraw.Draw(m).ellipse([0, 0, n - 1, n - 1], fill=255)
        g.putalpha(m)
        img.alpha_composite(g, (int(round(c - n / 2)), int(round(c - n / 2))))
        ImageDraw.Draw(img).ellipse([c - r * kk, c - r * kk, c + r * kk, c + r * kk], outline=(94, 72, 46, 255), width=max(1, int(0.9 * kk)))
    return _brush(img.resize((S, S), Image.LANCZOS), 8)


def cap(S):
    """Gold ring and pin in the middle of the steel hub (static, above the seconds hand)."""
    k = _k(S)
    M = 8
    kk = k * M
    img = Image.new("RGBA", (S * M, S * M), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = S * M / 2
    for r_, col in ((13.6, (92, 76, 52)), (12.6, (238, 222, 188)), (10.6, (158, 134, 96)), (7.4, (62, 54, 40)), (4.8, (186, 162, 120)), (3.0, (236, 226, 198)), (1.4, (130, 112, 84))):
        d.ellipse([c - r_ * kk, c - r_ * kk, c + r_ * kk, c + r_ * kk], fill=col + (255,))
    return img.resize((S, S), Image.LANCZOS)


# ------------------------------------------------------------------ date window

def date_window(S):
    """Recessed, bevelled window rotated to follow the dial at about four-thirty: flat rim, four bevel facets
    sloping in, an off-white date wheel with an inner shadow, and a soft shadow on the dial.
    Returns (image, centre x, centre y, half size)."""
    k = _k(S)
    cx, cy = _pt(S, *DATE_C)
    N = 6
    kk = k * N
    Wd, Hd, f = 156.0, 128.0, 24.0
    half = int(math.ceil(0.5 * math.hypot(Wd, Hd) * k)) + 8
    D = 2 * half
    big = D * N
    up = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(up)
    c = big / 2
    x0, x1, y0, y1 = c - Wd / 2 * kk, c + Wd / 2 * kk, c - Hd / 2 * kk, c + Hd / 2 * kk
    d.rectangle([x0, y0, x1, y1], fill=(168, 171, 170, 255))
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], outline=(214, 216, 214, 255), width=int(1.4 * kk))
    rim = 5.0 * kk
    fx0, fx1, fy0, fy1 = x0 + f * kk, x1 - f * kk, y0 + f * kk, y1 - f * kk
    rx0, rx1, ry0, ry1 = x0 + rim, x1 - rim, y0 + rim, y1 - rim
    # facets between the rim and the aperture: top and left in shade, right and bottom lit
    d.polygon([(rx0, ry0), (rx1, ry0), (fx1, fy0), (fx0, fy0)], fill=(98, 100, 97, 255))
    d.polygon([(rx0, ry0), (fx0, fy0), (fx0, fy1), (rx0, ry1)], fill=(112, 114, 110, 255))
    d.polygon([(rx1, ry0), (rx1, ry1), (fx1, fy1), (fx1, fy0)], fill=(208, 209, 206, 255))
    d.polygon([(rx0, ry1), (fx0, fy1), (fx1, fy1), (rx1, ry1)], fill=(198, 199, 197, 255))
    for a_, b_ in (((rx0, ry0), (fx0, fy0)), ((rx1, ry1), (fx1, fy1))):
        d.line([a_, b_], fill=(100, 102, 98, 255), width=int(0.9 * kk))
    d.line([(rx1, ry0), (fx1, fy0)], fill=(176, 178, 176, 255), width=int(0.9 * kk))
    d.line([(rx0, ry1), (fx0, fy1)], fill=(222, 224, 222, 255), width=int(0.9 * kk))
    # off-white date wheel with an inner shadow under the top and left facets
    fw, fh = int(round(fx1 - fx0)), int(round(fy1 - fy0))
    face = Image.new("RGB", (fw, fh), (232, 233, 231))
    shade = Image.new("L", (fw, fh), 0)
    sp = shade.load()
    dep = 15.0 * kk
    for yy in range(fh):
        for xx in range(fw):
            tt = max(0.0, 1 - yy / dep) ** 1.6 * 0.36 + max(0.0, 1 - xx / dep) ** 1.6 * 0.24 + max(0.0, 1 - (fw - xx) / (dep * 0.5)) ** 2 * 0.06
            sp[xx, yy] = int(min(1.0, tt) * 255)
    face = Image.composite(Image.new("RGB", (fw, fh), (60, 60, 58)), face, shade)
    up.paste(face, (int(round(fx0)), int(round(fy0))))
    d.rectangle([fx0, fy0, fx1, fy1], outline=(88, 90, 86, 255), width=max(1, int(0.8 * kk)))
    rot = up.rotate(-DATE_ANG, resample=Image.BICUBIC)
    sil = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    ImageDraw.Draw(sil).rectangle([x0, y0, x1, y1], fill=(0, 0, 0, 255))
    sh = _shadow_of(sil.rotate(-DATE_ANG, resample=Image.BICUBIC), 3.4 * kk, 170)
    full = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    full.alpha_composite(sh, (int(3.0 * kk), int(5.0 * kk)))
    full.alpha_composite(rot)
    return full.resize((D, D), Image.LANCZOS), cx, cy, half


def date_digits(S):
    """Numerals 1..31, rotated with the window, as small images (selected live by [DAY])."""
    k = _k(S)
    N = 6
    kk = k * N
    cap_h = 53.0 * kk            # cap height of the design's numerals
    f = font("Outfit", 100, wght=650)
    bb = f.getbbox("8")
    f = font("Outfit", int(100 * cap_h / (bb[3] - bb[1])), wght=650)
    half = int(math.ceil(60 * k)) + 3
    D = 2 * half
    out = {}
    for n in range(1, 32):
        s = str(n)
        w = int(f.getlength(s)) + 8
        t = Image.new("RGBA", (w + 40, int(cap_h * 1.6) + 40), (0, 0, 0, 0))
        ImageDraw.Draw(t).text((20 + w / 2, 20 + cap_h * 0.8), s, font=f, fill=(14, 14, 15, 255), anchor="mm")
        b = t.getbbox()
        ink_cx = (b[0] + b[2]) / 2
        cv = Image.new("RGBA", (D * N, D * N), (0, 0, 0, 0))
        cv.alpha_composite(t, (int(D * N / 2 - ink_cx), int(D * N / 2 - (20 + cap_h * 0.8))))
        cv = cv.rotate(-NUM_ANG, resample=Image.BICUBIC)
        out[n] = cv.resize((D, D), Image.LANCZOS)
    return out, half


# ------------------------------------------------------------------ seconds

SEC_TIP, SEC_LUME0, SEC_TAIL = 595.0, 432.0, 187.0


def second_hand(S, shadow=False):
    """Steel seconds hand from the design: round steel hub, thin blade to a rounded lume tip, a long square counterweight."""
    c = round(S / 2)
    k = _k(S)
    dx, dy = (1, 2) if shadow else (0, 0)
    steel = argb("#000000", 70) if shadow else argb("#b6b9b8")
    steel_hi = argb("#e2e4e2")
    steel_lo = argb("#8d9090")
    lume = argb("#000000", 70) if shadow else argb("#d6f7f5")
    glow_ = argb("#8ef0e8", 44)
    tail = round(c + SEC_TAIL * k)
    lume0 = round(c - SEC_LUME0 * k)
    tip = round(c - (SEC_TIP - 5.0) * k)
    rr = round(34 * k)
    parts = [f'<Line startX="{c}" startY="{c}" endX="{c}" endY="{tail}"><Stroke color="{steel}" thickness="{27 * k:g}" cap="BUTT"/></Line>']
    if not shadow:
        parts.append(f'<Line startX="{c - round(7 * k)}" startY="{c}" endX="{c - round(7 * k)}" endY="{tail}"><Stroke color="{steel_hi}" thickness="{max(1.0, 5 * k):g}" cap="BUTT"/></Line>')
        parts.append(f'<Line startX="{c + round(8 * k)}" startY="{c}" endX="{c + round(8 * k)}" endY="{tail}"><Stroke color="{steel_lo}" thickness="{max(1.0, 8 * k):g}" cap="BUTT"/></Line>')
    parts.append(f'<Line startX="{c}" startY="{c}" endX="{c}" endY="{lume0}"><Stroke color="{steel}" thickness="{14 * k:g}" cap="BUTT"/></Line>')
    if not shadow:
        parts.append(f'<Line startX="{c - 1}" startY="{c}" endX="{c - 1}" endY="{lume0}"><Stroke color="{steel_hi}" thickness="{max(1.0, 4.4 * k):g}" cap="BUTT"/></Line>')
        parts.append(f'<Line startX="{c}" startY="{lume0}" endX="{c}" endY="{tip}"><Stroke color="{glow_}" thickness="{22 * k:g}" cap="ROUND"/></Line>')
    parts.append(f'<Line startX="{c}" startY="{lume0}" endX="{c}" endY="{tip}"><Stroke color="{lume}" thickness="{11.5 * k:g}" cap="ROUND"/></Line>')
    parts.append(f'<Ellipse x="{c - rr}" y="{c - rr}" width="{2 * rr}" height="{2 * rr}"><Fill color="{steel}"/></Ellipse>')
    if not shadow:
        parts.append(f'<Ellipse x="{c - rr}" y="{c - rr}" width="{2 * rr}" height="{2 * rr}"><Stroke color="{argb("#dcdedd")}" thickness="{max(0.9, 2.4 * k):g}"/></Ellipse>')
        r2 = round(24 * k)
        parts.append(f'<Ellipse x="{c - r2}" y="{c - r2}" width="{2 * r2}" height="{2 * r2}"><Fill color="{argb("#9a9c9a")}"/></Ellipse>')
    return f'<PartDraw x="{dx}" y="{dy}" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}{"".join(parts)}</PartDraw>'


def gauge(shadow_res, res, half, expr, pos):
    cx, cy = pos
    x, y = round(cx - half), round(cy - half)
    rot = f'<Transform target="angle" value="{xml_escape(expr)}"/>'
    return [part_image(shadow_res, x + 1, y + 2, 2 * half, 2 * half, inner=rot), part_image(res, x, y, 2 * half, 2 * half, inner=rot)]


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


def night_plate(S, base, centres):
    art = base.convert("RGB")
    k = _k(S)
    # red sunburst: a deep glow round the hub, black before the gold track
    glow = _weight(S, lambda r, a: max(0.0, 1 - (r / 0.62) ** 2) ** 1.25)
    out = _lit_by(ImageEnhance.Color(art).enhance(1.25), glow, 0.42)
    # gold-framed lume batons
    spec = {h: (127, 172, 7, 12) for h in range(12)}
    spec.update({h: (150, 171, 8, 9) for h in (3, 6, 9)})
    mk = _markers(S, spec)
    bright = lights_down(art, 1.0, 0.12, sat=1.0).convert("RGB")
    out = Image.composite(_lit_by(bright, mk, 0.55), out,
                          ImageChops.multiply(mk, art.convert("L").point(lambda v: 255 if v > 90 else 0).filter(ImageFilter.MaxFilter(3))))
    # gold: the outer edge of the bezel and the inner track ring, lit from the upper left
    gold = lights_down(art, 1.0, 0.30, sat=1.05).convert("RGB")
    rim = _weight(S, lambda r, a: max(_upper_left(r, a, 0.965, 0.99, 4), 0.55 * _upper_left(r, a, 0.775, 0.815, 6),
                                      0.35 * smooth(0.95, 0.965, r) * max(0.0, math.cos(a - math.radians(135))) ** 4))
    out = ImageChops.lighter(out, _lit_by(gold, rim, 0.72))
    # the three sub-dials: dark wells with a gold lip, nothing in them
    N = 4
    wells = Image.new("L", (S * N, S * N), 0)
    lips = Image.new("L", (S * N, S * N), 0)
    wd, ld = ImageDraw.Draw(wells), ImageDraw.Draw(lips)
    for cx, cy in centres.values():
        R = SUB_R * k
        box = [(cx - R) * N, (cy - R) * N, (cx + R) * N, (cy + R) * N]
        wd.ellipse(box, fill=255)
        ld.ellipse(box, outline=70, width=round(1.4 * N))
        ld.arc(box, -20, 110, fill=215, width=round(1.8 * N))
    out.paste((0, 0, 0), (0, 0), wells.resize((S, S), Image.LANCZOS))
    lips = lips.resize((S, S), Image.LANCZOS)
    out = ImageChops.lighter(out, _lit_by(Image.new("RGB", (S, S), (150, 120, 80)), lips, 0.85))
    return circle_clip(_black_below(out, 9))


def night_date_window(win):
    """The date window by night: the same frame dimmed, its white wheel turned dark."""
    rgb = win.convert("RGB")
    wheel = rgb.convert("L").point(lambda v: 255 if v > 222 else 0).filter(ImageFilter.MaxFilter(3))
    out = lights_down(win, 0.42, 0.1)
    face = Image.new("RGB", win.size, (10, 10, 10))
    dark = Image.composite(face, out.convert("RGB"), wheel).convert("RGBA")
    dark.putalpha(win.getchannel("A"))
    return dark


def build(S):
    k = _k(S)
    c = S / 2
    imgs = {}
    base = Image.open(ASSETS / "scarlet_clean.png").convert("RGB").resize((S, S), Image.LANCZOS)
    imgs["base"] = base

    subs = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    centres = {}
    for key, (sx, sy) in SUBS.items():
        px_, py_ = _pt(S, sx, sy)
        ix, iy = math.floor(px_), math.floor(py_)
        sd, half = sub_dial(S, key, (px_ - ix, py_ - iy))
        subs.alpha_composite(sd, (ix - half, iy - half))
        centres[key] = (px_, py_)
    imgs["subs"] = subs
    gh = gauge_hand(S)
    half_g = gh.width // 2
    imgs["gh"] = gh
    imgs["gh_sh"] = _shadow_of(gh, 1.3, 150)

    win, wcx, wcy, whalf = date_window(S)
    imgs["win"] = win
    dig, dhalf = date_digits(S)
    for n, im in dig.items():
        imgs[f"d{n}"] = im

    hour = gold_hand(S, 414.0, 380.0, 34.0, 108.0, 31.0, (365.0, 350.0, 195.0, 17.5), (179.0, 103.0), 5.9, 100.0, lit="R", dark_col=(152, 124, 88))
    minute = gold_hand(S, 598.0, 567.0, 31.0, 110.0, 31.0, (547.0, 533.0, 229.0, 15.4), (212.0, 122.0), 4.6, 120.0, lit="L", dark_col=(178, 150, 112))
    imgs["hour"], imgs["minute"] = hour, minute
    imgs["hour_sh"], imgs["minute_sh"] = _shadow_of(hour, 2.6, 125), _shadow_of(minute, 2.4, 125)
    imgs["hub"] = hub_gold(S)
    imgs["cap"] = cap(S)
    # always-on: the same watch with the lights down: red glow, lumed batons, solid gold hands, the date
    imgs["aod"] = night_plate(S, base, centres)
    imgs["hour_aod"] = night_hand(hour, lo=70, hi=212)
    imgs["minute_aod"] = night_hand(minute, lo=70, hi=212)
    boss = Image.new("L", (S * 4, S * 4), 0)
    br = 60.0 * k
    ImageDraw.Draw(boss).ellipse([(c - br) * 4, (c - br) * 4, (c + br) * 4, (c + br) * 4], fill=255)
    top = imgs["hub"].copy()
    top.putalpha(ImageChops.multiply(top.getchannel("A"), boss.resize((S, S), Image.LANCZOS)))
    top.alpha_composite(imgs["cap"])
    imgs["cap_aod"] = night_hand(top, lo=50, hi=170, halo=0)
    imgs["win_aod"] = night_date_window(win)
    for n, im in dig.items():
        grey = Image.new("RGBA", im.size, (188, 184, 172, 255))
        grey.putalpha(im.getchannel("A"))
        imgs[f"n{n}"] = grey

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"

    def gexpr(key, val):
        a0, a1 = SWEEP[key]
        return f"{a0:g} - {a0 - a1:g} * ({val})"
    bat = gexpr("battery", "clamp([BATTERY_PERCENT], 0, 100) / 100")
    hr = gexpr("heart", "(clamp([HEART_RATE], 40, 200) - 40) / 160")
    steps = gexpr("steps", "clamp([STEP_COUNT], 0, 10000) / 10000")

    night_digits = [part_image(f"n{n}", wcx - dhalf, wcy - dhalf, 2 * dhalf, 2 * dhalf, inner=f'<Transform target="alpha" value="[DAY] == {n} ? 255 : 0"/>') for n in range(1, 32)]
    digit_parts = [part_image(f"d{n}", wcx - dhalf, wcy - dhalf, 2 * dhalf, 2 * dhalf, inner=f'<Transform target="alpha" value="[DAY] == {n} ? 255 : 0"/>') for n in range(1, 32)]
    scene = "\n    ".join([
        group("active", S, [
            full_image("base", S),
            full_image("subs", S),
            *gauge("gh_sh", "gh", half_g, bat, centres["battery"]),
            *gauge("gh_sh", "gh", half_g, hr, centres["heart"]),
            *gauge("gh_sh", "gh", half_g, steps, centres["steps"]),
            part_image("win", wcx - whalf, wcy - whalf, 2 * whalf, 2 * whalf),
            *digit_parts,
            part_image("hour_sh", 2, 3, S, S, inner=f'<Transform target="angle" value="{xml_escape(hour_expr)}"/>'),
            part_image("minute_sh", 2, 3, S, S, inner=f'<Transform target="angle" value="{xml_escape(min_expr)}"/>'),
            rotating("hour", S, hour_expr),
            rotating("minute", S, min_expr),
            full_image("hub", S),
            second_hand(S, shadow=True),
            second_hand(S),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [full_image("aod", S), part_image("win_aod", wcx - whalf, wcy - whalf, 2 * whalf, 2 * whalf),
                             *night_digits, hands(S, "hour_aod", "minute_aod"), full_image("cap_aod", S)], "ambient"),
    ])

    # picker preview at 10:08:36 with the sample data (84 %, 72 bpm, 6 420 steps), day 18
    prev = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    prev.alpha_composite(base.convert("RGBA"))
    prev.alpha_composite(subs)
    for key, val in (("battery", 0.84), ("heart", (72 - 40) / 160), ("steps", 0.642)):
        a0, a1 = SWEEP[key]
        ang = a0 - (a0 - a1) * val
        px_, py_ = centres[key]
        tmp = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        x, y = int(round(px_ - half_g)), int(round(py_ - half_g))
        tmp.alpha_composite(imgs["gh_sh"], (x + 1, y + 2))
        tmp.alpha_composite(gh, (x, y))
        prev.alpha_composite(tmp.rotate(-ang, resample=Image.BICUBIC, center=(px_, py_)))
    prev.alpha_composite(win, (int(round(wcx - whalf)), int(round(wcy - whalf))))
    prev.alpha_composite(dig[18], (int(round(wcx - dhalf)), int(round(wcy - dhalf))))
    ha, ma = (10 + 8.6 / 60) * 30, (8 + 36 / 60) * 6
    for key, ang in (("hour", ha), ("minute", ma)):
        prev.alpha_composite(imgs[key + "_sh"].rotate(-ang, resample=Image.BICUBIC, center=(c, c)), (2, 3))
    for key, ang in (("hour", ha), ("minute", ma)):
        prev.alpha_composite(imgs[key].rotate(-ang, resample=Image.BICUBIC, center=(c, c)))
    prev.alpha_composite(imgs["hub"])
    sec = Image.new("RGBA", (S * 4, S * 4), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sec)
    C4, kk = S * 2, k * 4
    sd.line([(C4, C4), (C4, C4 + SEC_TAIL * kk)], fill=(182, 185, 184, 255), width=int(27 * kk))
    sd.line([(C4, C4), (C4, C4 - SEC_LUME0 * kk)], fill=(182, 185, 184, 255), width=int(14 * kk))
    sd.line([(C4, C4 - SEC_LUME0 * kk), (C4, C4 - (SEC_TIP - 5) * kk)], fill=LUME + (255,), width=int(11.5 * kk))
    sd.ellipse([C4 - 34 * kk, C4 - 34 * kk, C4 + 34 * kk, C4 + 34 * kk], fill=(182, 185, 184, 255), outline=(222, 224, 222, 255), width=max(1, int(2.4 * kk)))
    sec = sec.resize((S, S), Image.LANCZOS).rotate(-36 * 6, resample=Image.BICUBIC, center=(c, c))
    prev.alpha_composite(sec)
    prev.alpha_composite(imgs["cap"])
    prev = circle_clip(prev)
    return {"images": imgs, "scene": scene, "preview": prev.convert("RGB")}
