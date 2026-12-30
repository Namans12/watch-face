"""Pulse: three gradient gauges (steps, battery, heart rate) wrap a crisp digital
time. The busy one: every arc is live, every value has an icon, no words."""
import random

from faces.lib import *

NAME = "Pulse"
CLOCK = "DIGITAL"

GAUGES = [  # radius factor, gradient, expression (0..1), icon
    (0.455, ["#2bd47d", "#b7f36b", "#f6ff9a"], "clamp([STEP_COUNT] / ([STEP_GOAL] + 1), 0, 1)", "steps"),
    (0.395, ["#2a7fff", "#36c5f0", "#a6f0ff"], "[BATTERY_PERCENT] / 100", "battery"),
    (0.335, ["#ff3d6e", "#ff7a8a", "#ffc2a6"], "clamp(([HEART_RATE] - 40) / 140, 0, 1)", "heart"),
]
START, SPAN = -135, 270


def icon(kind, size, col):
    k = SS * 2
    im, d = Image.new("RGBA", (int(size * k), int(size * k)), (0, 0, 0, 0)), None
    d = ImageDraw.Draw(im)
    s = size * k
    c = hexrgb(col) + (255,)
    if kind == "steps":  # two footprints
        for ox, oy in ((0.18, 0.12), (0.52, 0.42)):
            d.ellipse([s * ox, s * oy, s * (ox + 0.28), s * (oy + 0.38)], fill=c)
            d.ellipse([s * (ox + 0.04), s * (oy + 0.42), s * (ox + 0.24), s * (oy + 0.56)], fill=c)
    elif kind == "battery":
        d.rounded_rectangle([s * 0.12, s * 0.28, s * 0.8, s * 0.72], radius=s * 0.08, outline=c, width=int(s * 0.08))
        d.rectangle([s * 0.8, s * 0.42, s * 0.9, s * 0.58], fill=c)
        d.rectangle([s * 0.22, s * 0.38, s * 0.56, s * 0.62], fill=c)
    else:  # heart
        d.ellipse([s * 0.1, s * 0.18, s * 0.52, s * 0.6], fill=c)
        d.ellipse([s * 0.48, s * 0.18, s * 0.9, s * 0.6], fill=c)
        d.polygon([(s * 0.13, s * 0.48), (s * 0.87, s * 0.48), (s * 0.5, s * 0.88)], fill=c)
    return im.resize((int(size), int(size)), Image.LANCZOS)


def comet(S, R, th, col, length=104, level=0.66):
    """Always-on gauge: the lit end of a gauge arc, a rounded tube whose head sits at 12 o'clock (rotated live)
    and whose tail narrows and dissolves into true black."""
    c = S / 2
    rgb = hexrgb(col)
    rnd = random.Random(int(R))
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    px = im.load()
    for y in range(S):
        for x in range(S):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            r = math.hypot(dx, dy)
            if abs(r - R) > th / 2 + 1:
                continue
            a = math.degrees(math.atan2(dx, -dy))  # 0 at 12, clockwise
            back = -a
            if back >= length or back < -20:
                continue
            u = 1 - max(0.0, back) / length  # 1 at the head
            half = th / 2 * (0.3 + 0.7 * u ** 0.6)
            if back >= 0:
                dist = abs(r - R)
            else:  # round cap
                dist = math.hypot(dx - 0, dy + R)
            cov = max(0.0, min(1.0, half - dist + 0.5))
            if not cov:
                continue
            tube = 1 - 0.45 * min(1.0, (r - (R + th * 0.14)) ** 2 / (th * 0.62) ** 2)
            v = level * u ** 1.5 * tube * cov
            al = v * 255 + rnd.random() - 0.5
            if al >= 1:
                px[x, y] = rgb + (min(255, int(al)),)
    return im


def build(S):
    c = S / 2
    imgs = {}
    th = S * 0.04
    bg = radial(S, [(0, "#101a24"), (0.65, "#040608"), (1, "#000000")], radius=S * 0.6).convert("RGBA")
    trk, d = canvas(S)
    for rf, grad, _, _ in GAUGES:
        r = S * rf
        col = hexrgb(grad[0])
        d.arc([(c - r) * SS, (c - r) * SS, (c + r) * SS, (c + r) * SS], START - 90, START + SPAN - 90,
              fill=col + (45,), width=int(th * SS))
    for i in range(0, 28):  # fine scale on the outer gauge
        a = START + i * SPAN / 27
        x0, y0 = polar(c, c, S * 0.49, a)
        x1, y1 = polar(c, c, S * (0.478 if i % 3 else 0.47), a)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(200, 220, 230, 90 if i % 3 else 160), width=int(1 * SS))
    bg.alpha_composite(down(trk, S))

    di, dx, size, t, b = digit_font("pt", "SpaceGrotesk", S * 0.19, wght=500, colour="#ffffff", to="#cfe6ff")
    da, dax, sa, _, _ = digit_font("pa", "SpaceGrotesk", S * 0.19, wght=500, colour="#b4bcc6", to="#8c9fb3")
    imgs.update(di)
    imgs.update(da)
    ty = c - (t + b) / 2 - S * 0.05
    arcs = [arc(S, c, c, S * rf, th, START, f"{START} + {SPAN} * {expr}", gradient=grad) for rf, grad, expr, _ in GAUGES]
    vy = ty + b + S * 0.035
    vw, vh, vs = round(S * 0.2), 33, 22  # stat boxes: wide enough for "12,480", 1.5x-size height
    # each icon sits under its own value: three columns mirrored about the centre line
    for k, (_, grad, _, kind) in enumerate(GAUGES):
        ic = icon(kind, S * 0.058, grad[1])
        bg.alpha_composite(ic, (round(c + (k - 1) * S * 0.2 - ic.width / 2), round(vy + vh + 1)))
    imgs["bg"] = bg.convert("RGB")
    for k, (rf, grad, _, _) in enumerate(GAUGES):
        imgs[f"tail{k}"] = comet(S, S * rf, th, grad[1])
    vals = [
        text(c - S * 0.2 - vw / 2, vy, vw, vh, "%s", ["[STEP_COUNT]"], size=vs, color="#b7f36b"),
        text(c - vw / 2, vy, vw, vh, "%s", ["[BATTERY_PERCENT]"], size=vs, color="#7fd8ff"),
        text(c + S * 0.2 - vw / 2, vy, vw, vh, "%s", ["[HEART_RATE]"], size=vs, color="#ff8a9a"),
    ]
    tails = [part_image(f"tail{k}", 0, 0, S, S, inner=f'<Transform target="angle" value="{xml_escape(f"{START} + {SPAN} * {expr}")}"/>')
             for k, (_, _, expr, _) in enumerate(GAUGES)]
    date = (0, ty + t - S * 0.065 - 15, S, 30, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"])
    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S), *arcs,
            time_text("h:mm", 0, ty, S, size, "pt", size),
            text(*date, size=20, color="#8fa3b8"),
            *vals,
        ], "active"),
        group("ambient", S, [
            *tails,
            time_text("h:mm", 0, ty, S, sa, "pa", sa),
            text(*date, size=20, color="#6c7c8e"),
        ], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "bitmap_fonts": dx + "\n    " + dax, "preview": imgs["bg"]}
