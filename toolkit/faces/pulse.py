"""Pulse: three gradient gauges (steps, battery, heart rate) wrap a crisp digital
time. The busy one: every arc is live, every value has an icon, no words."""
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
    # icons at the start of each gauge (bottom-left)
    for rf, grad, _, kind in GAUGES:
        x, y = polar(c, c, S * rf, START - 17)
        ic = icon(kind, S * 0.04, grad[1])
        bg.alpha_composite(ic, (round(x - ic.width / 2), round(y - ic.height / 2)))
    imgs["bg"] = bg.convert("RGB")

    di, dx, size, t, b = digit_font("pt", "SpaceGrotesk", S * 0.19, wght=500, colour="#ffffff", to="#cfe6ff")
    da, dax, sa, _, _ = digit_font("pa", "SpaceGrotesk", S * 0.19, wght=300, colour="#7d8894")
    imgs.update(di)
    imgs.update(da)
    ty = c - (t + b) / 2 - S * 0.05
    arcs = [arc(S, c, c, S * rf, th, START, f"{START} + {SPAN} * {expr}", gradient=grad) for rf, grad, expr, _ in GAUGES]
    vy = ty + b + S * 0.035
    vw, vh, vs = round(S * 0.2), 30, 20  # stat boxes: wide enough for "12,480", 1.5x-size height
    vals = [
        text(c - S * 0.2 - vw / 2, vy, vw, vh, "%s", ["[STEP_COUNT]"], size=vs, color="#b7f36b"),
        text(c - vw / 2, vy, vw, vh, "%s", ["[BATTERY_PERCENT]"], size=vs, color="#7fd8ff"),
        text(c + S * 0.2 - vw / 2, vy, vw, vh, "%s", ["[HEART_RATE]"], size=vs, color="#ff8a9a"),
    ]
    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S), *arcs,
            time_text("h:mm", 0, ty, S, size, "pt", size),
            text(0, ty + t - S * 0.065 - 15, S, 30, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=20, color="#8fa3b8", letter_spacing=0.14),
            *vals,
        ], "active"),
        group("ambient", S, [
            time_text("h:mm", 0, ty, S, sa, "pa", sa),
            arc(S, c, c, S * GAUGES[1][0], 2, START, f"{START} + {SPAN} * [BATTERY_PERCENT] / 100", color="#4a6a80"),
        ], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "bitmap_fonts": dx + "\n    " + dax, "preview": imgs["bg"]}
