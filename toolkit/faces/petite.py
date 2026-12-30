"""Petite Seconde: a minimalist two-hand dress watch. A warm, matte opaline dial (or Charcoal, or
Navy) with a whisper-thin railway, twelve-less-one slim applied rose-gold batons, slim rose-gold
hands, and a small recessed seconds sub-dial at six. Nothing else: no numerals, no date."""
from faces.lib import *
from faces.lib import _col
from faces.guilloche import (smooth, shadow, silhouette_shadow, facet_hand, metal_cap, hair_track, night_hand,
                             tinted, mul, shadow_part)
from faces.guilloche import recess_overlay

NAME = "Petite Seconde"
CLOCK = "ANALOG"

# dial, printed railway + sub-dial track
THEMES = [
    ("Opaline", ["#f3ece0", "#6b6459"]),
    ("Charcoal", ["#34353a", "#9a9aa4"]),
    ("Navy", ["#1f2d52", "#8e9ac0"]),
]

ROSE_LIT = [(0, "#fff0e8"), (0.4, "#efbfa8"), (1, "#c88f78")]
ROSE_SHADE = [(0, "#b27c66"), (0.5, "#85523f"), (1, "#5a3426")]
ROSE_BAT = [(0, "#6c3f2e"), (0.45, "#d99d86"), (1, "#ffe9de")]

LIGHT = (-0.5, -0.62, 0.6)
SUB_R = 44


def sub_centre(S):
    return S / 2, S / 2 + S * 0.282


def opaline(S):
    """Greyscale opaline: a soft satin sheen in two broad lobes, fine grain, a gentle vignette."""
    c = S / 2
    scx, scy = sub_centre(S)
    rnd = random.Random(17)
    a0 = math.atan2(-0.62, -0.5)

    def f(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy) / c
        a = math.atan2(dy, dx)
        lob = (0.5 + 0.5 * math.cos(2 * (a - a0))) ** 1.6
        v = 0.94 + 0.045 * lob * smooth(0.05, 0.5, r) + 0.02 * (1 - smooth(0.0, 0.55, r))
        v -= 0.085 * smooth(0.6, 1.0, r) ** 1.5
        ds = math.hypot(x - scx, y - scy)
        if ds < SUB_R:
            v *= 0.96 - 0.035 * smooth(0.0, SUB_R, ds)
        v += (rnd.random() - 0.5) * 0.028  # opaline grain
        g = 255 * max(0.0, min(1.0, v))
        return (g, g, g)
    return field(S, f, dither=0.0)


def _rose(b):
    return tuple(int(v) for v in ramp(ROSE_BAT, b)) + (255,)


def _facet(normal_xy, tilt=0.75):
    n = (normal_xy[0] * tilt, normal_xy[1] * tilt, math.sqrt(1 - tilt * tilt))
    ll = math.sqrt(sum(v * v for v in LIGHT))
    dot = sum(a * b for a, b in zip(n, LIGHT)) / ll
    return max(0.0, min(1.0, 0.5 + 0.62 * dot))


def _baton(d, S, ang, r0, r1, w):
    c = S / 2
    rad = math.radians(ang)
    ux, uy = math.sin(rad), -math.cos(rad)
    px, py = -uy, ux
    A0, A1 = (c + ux * r0, c + uy * r0), (c + ux * r1, c + uy * r1)
    L0 = (A0[0] + px * w / 2, A0[1] + py * w / 2)
    L1 = (A1[0] + px * w / 2, A1[1] + py * w / 2)
    R0 = (A0[0] - px * w / 2, A0[1] - py * w / 2)
    R1 = (A1[0] - px * w / 2, A1[1] - py * w / 2)

    def P(*pts):
        return [(x * SS, y * SS) for x, y in pts]
    d.polygon(P(L0, L1, A1, A0), fill=_rose(_facet((px, py))))
    d.polygon(P(A0, A1, R1, R0), fill=_rose(_facet((-px, -py))))
    lit_left = _facet((px, py)) > _facet((-px, -py))
    e0, e1 = (L0, L1) if lit_left else (R0, R1)
    d.line(P(e0, e1), fill=(255, 236, 226, 255), width=max(1, int(0.8 * SS)))
    d.line(P(L1, R1), fill=(255, 226, 212, 235), width=max(1, int(0.7 * SS)))


def indices(S):
    lay, d = canvas(S)
    for h in range(12):
        if h == 6:
            continue
        if h % 3 == 0:
            _baton(d, S, h * 30, S * 0.372, S * 0.455, S * 0.0115)
        else:
            _baton(d, S, h * 30, S * 0.395, S * 0.455, S * 0.0085)
    return shadow(down(lay, S), 1, 2, 1.7, 120)


def track(S):
    """Whisper-thin railway: two hairline rings, minute ticks at hair width, fives a touch longer."""
    c = S / 2
    im, d = canvas(S)
    for r in (S * 0.4905, S * 0.4745):
        d.ellipse([(c - r) * SS, (c - r) * SS, (c + r) * SS, (c + r) * SS], outline=(255, 255, 255, 190), width=max(1, int(0.6 * SS)))
    for m in range(60):
        five = m % 5 == 0
        x0, y0 = polar(c, c, S * (0.4615 if five else 0.4745), m * 6)
        x1, y1 = polar(c, c, S * 0.4905, m * 6)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(255, 255, 255, 235 if five else 150), width=int((1.0 if five else 0.55) * SS))
    out = down(im, S)
    scx, scy = sub_centre(S)
    im, d = canvas(S)
    R = SUB_R
    d.ellipse([(scx - R + 3.2) * SS, (scy - R + 3.2) * SS, (scx + R - 3.2) * SS, (scy + R - 3.2) * SS], outline=(255, 255, 255, 190), width=int(0.6 * SS))
    for m in range(60):
        five = m % 5 == 0
        x0, y0 = polar(scx, scy, R - (8.8 if five else 6.2), m * 6)
        x1, y1 = polar(scx, scy, R - 3.2, m * 6)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(255, 255, 255, 235 if five else 150), width=int((1.1 if five else 0.55) * SS))
    out.alpha_composite(down(im, S))
    return out


def night_satin(S, peak=90):
    """Always-on dial (greyscale, tinted live with the railway colour): the opaline by night. Two soft
    satin lobes along the light, fading to black, and the sub-dial as a faint real recess (dark floor,
    light caught on the lower-right wall)."""
    c = S / 2
    scx, scy = sub_centre(S)
    rnd = random.Random(17)
    a0 = math.atan2(-0.62, -0.5)

    def f(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy) / c
        u = (dx * math.cos(a0) + dy * math.sin(a0)) / c
        w = (dy * math.cos(a0) - dx * math.sin(a0)) / c
        v = 0.0
        for at, amp in ((0.55, 1.0), (-0.55, 0.8)):
            v += amp * peak * math.exp(-((u - at) / 0.27) ** 2 - (w / 0.42) ** 2)
        v *= 1 + (rnd.random() - 0.5) * 0.14  # the same opaline grain
        sx, sy = x - scx, y - scy
        ds = math.hypot(sx, sy)
        if ds < SUB_R + 2:
            towards = max(0.0, math.cos(math.atan2(sy, sx) - a0 - math.pi))
            wall = smooth(SUB_R - 12, SUB_R - 1, ds) * (1 - smooth(SUB_R - 1, SUB_R + 2, ds))
            v = (v * 0.3 if ds < SUB_R else v) + wall * (26 + 74 * towards ** 1.5)
        v = min(255, max(0.0, v - 20) * 1.2)  # the faintest sheen goes to true black
        return (v, v, v)
    return field(S, f, dither=0.0)


def night_minutes(S, track_img):
    """The minute ticks of the railway, caught only where the satin light falls (greyscale alpha art)."""
    c = S / 2
    scx, scy = sub_centre(S)
    a0 = math.atan2(-0.62, -0.5)

    def f(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy) / c
        k = math.cos(math.atan2(dy, dx) - a0)
        v = 255 * min(1.0, 1.3 * abs(k) ** 2) * (1.0 if k > 0 else 0.75) if 0.93 < r < 0.977 and math.hypot(x - scx, y - scy) > SUB_R else 0
        return (v, v, v)
    out = Image.new("RGBA", (S, S), (255, 255, 255, 255))
    out.putalpha(ImageChops.multiply(track_img.getchannel("A"), field(S, f, dither=0.0).convert("L")))
    return out


def slim_hand(S, L, w, tail, taper=0.9):
    seg = [(L, 0.3), (L * 0.985, w * 0.3), (L * taper, w * 0.45), (L * 0.35, w * 0.5), (0, w * 0.5), (-tail * 0.8, w * 0.46), (-tail, w * 0.36)]
    img = facet_hand(S, [seg], ROSE_LIT, ROSE_SHADE, edge_lit="#fff1e8", edge_dark="#4a2a1e", ridge="#ffe3d4")
    return down(img, S), [seg]


def cap(S):
    return metal_cap(S, S * 0.0195, [(0, "#a8705a"), (0.5, "#efbfa8"), (1, "#fff2ea")], rim="#4a2a1e")


def sub_cap(S):
    scx, scy = sub_centre(S)
    k = 6
    N = S * k
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    R = 3.0
    d.ellipse([(scx - R) * k, (scy - R) * k, (scx + R) * k, (scy + R) * k], fill=(110, 66, 50, 255))
    d.ellipse([(scx - R + 0.8) * k, (scy - R + 0.8) * k, (scx + R - 1.5) * k, (scy + R - 1.5) * k], fill=(244, 200, 180, 255))
    return shadow(im.resize((S, S), Image.LANCZOS), 1, 1, 1.0, 110)


def seconds_sub(S, shadow_only=False):
    scx, scy = sub_centre(S)
    D = SUB_R * 2
    x, y = round(scx - SUB_R), round(scy - SUB_R)
    c = SUB_R
    length, tail, cw = SUB_R * 0.84, SUB_R * 0.2, SUB_R * 0.2
    if shadow_only:
        colr, w = argb("#000000", 85), 2.0
        x, y = x + 1, y + 2
    else:
        colr, w = argb("#e3a58d"), 1.0
    parts = (f'<Line startX="{c}" startY="{round(c + tail)}" endX="{c}" endY="{round(c - length)}"><Stroke color="{colr}" thickness="{w:g}" cap="BUTT"/></Line>'
             f'<Ellipse x="{c - 3}" y="{round(c + cw) - 3}" width="6" height="6"><Fill color="{colr}"/></Ellipse>')
    return (f'<PartDraw x="{x}" y="{y}" width="{D}" height="{D}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}{parts}</PartDraw>')


def preview_img(S, imgs, theme, hh=10, mm=8, ss=32):
    cols = [hexrgb(h) for h in theme[1]]
    out = mul(imgs["dial"], cols[0])
    out.alpha_composite(imgs["sub"])
    out.alpha_composite(mul(imgs["track"], cols[1]))
    out.alpha_composite(imgs["indices"])
    for key, ang in (("hour_sh", (hh % 12 + mm / 60) * 30), ("minute_sh", (mm + ss / 60) * 6)):
        out.alpha_composite(imgs[key].rotate(-ang, resample=Image.BICUBIC, center=(S / 2, S / 2)), (2, 3))
    for key, ang in (("hour", (hh % 12 + mm / 60) * 30), ("minute", (mm + ss / 60) * 6)):
        out.alpha_composite(imgs[key].rotate(-ang, resample=Image.BICUBIC, center=(S / 2, S / 2)))
    out.alpha_composite(imgs["cap"])
    return out.convert("RGB")


def build(S):
    imgs = {"dial": opaline(S), "sub": recess_overlay(S, *sub_centre(S), SUB_R, hi_a=0.4, sh_a=0.5), "track": track(S),
            "indices": indices(S), "cap": cap(S), "subcap": sub_cap(S)}
    hour, hsegs = slim_hand(S, S * 0.262, S * 0.0245, S * 0.05)
    minute, msegs = slim_hand(S, S * 0.412, S * 0.0175, S * 0.06, taper=0.93)
    imgs["hour"], imgs["minute"] = hour, minute
    imgs["hour_sh"] = silhouette_shadow(hour, 2.4, 120)
    imgs["minute_sh"] = silhouette_shadow(minute, 2.2, 120)

    # always-on: the same dial with the lights down: satin sheen, rose batons and solid rose hands
    imgs["aod_dial"] = night_satin(S)
    imgs["aod_marks"] = night_hand(imgs["indices"], lo=92, hi=196, halo=0)
    imgs["aod_track"] = night_minutes(S, imgs["track"])
    imgs["hour_aod"] = night_hand(hour, lo=96, hi=226)
    imgs["minute_aod"] = night_hand(minute, lo=96, hi=226)
    imgs["cap_aod"] = night_hand(imgs["cap"], lo=90, hi=220, halo=0)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    configs, strings = theme_config(THEMES, label="Dial")
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("dial", S), 0),
            full_image("sub", S),
            tinted(full_image("track", S), 1),
            full_image("indices", S),
            shadow_part("hour_sh", S, hour_expr),
            shadow_part("minute_sh", S, min_expr),
            seconds_sub(S, shadow_only=True),
            seconds_sub(S),
            full_image("subcap", S),
            rotating("hour", S, hour_expr),
            rotating("minute", S, min_expr),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("aod_dial", S), 1),
            tinted(full_image("aod_track", S), 1),
            full_image("aod_marks", S),
            hands(S, "hour_aod", "minute_aod"),
            full_image("cap_aod", S),
        ], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "preview": preview_img(S, imgs, THEMES[0]), "configs": configs, "strings": strings}
