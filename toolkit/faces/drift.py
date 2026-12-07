"""Drift: the 24-hour sea, but alive. Tilt your wrist and the water stays level with the
world, rolling across the glass; drifting motes sit at two depths and slide at different
speeds, so the sea has parallax. Fills over the day, ebbs at midnight."""
import random
from faces.lib import *
from faces.tide import sea
from faces.tide_day import TOP, SPAN, gauge

NAME = "Drift"
CLOCK = "DIGITAL"

TILT = "clamp([ACCELEROMETER_ANGLE_X], -40, 40)"
PITCH = "clamp([ACCELEROMETER_ANGLE_Y], -40, 40)"


def motes(W, H, S, n, rmin, rmax, alpha, seed, depth0):
    """Glowing specks under the crest (image coords: crest sits ~0.04S from the top)."""
    k = SS
    im = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    for _ in range(n):
        x = rnd.uniform(0, W)
        y = rnd.uniform(S * depth0, H * 0.75)
        r = rnd.uniform(rmin, rmax) * k
        a = int(alpha * rnd.uniform(0.5, 1))
        d.ellipse([x * k - r, y * k - r, x * k + r, y * k + r], fill=(200, 255, 248, a))
    out = im.resize((W, H), Image.LANCZOS)
    return glow(out, 1.5, 0.7)


def build(S):
    c = S / 2
    wide = 1.9
    W, H = int(S * wide), S * 2
    pad = (W - S) // 2  # the water layer overhangs both sides so tilting never shows an edge
    imgs = {"sea": sea(S, wide), "motes_far": motes(W, H, S, 70, 0.5, 1.0, 110, 3, 0.16),
            "motes_near": motes(W, H, S, 26, 1.0, 1.9, 190, 8, 0.2)}
    bg = radial(S, [(0, "#0a1426"), (0.7, "#020409"), (1, "#000000")], cy=S * 0.25, radius=S * 0.8).convert("RGBA")
    lay, d = canvas(S)
    gauge(S, d, S * 0.88)
    imgs["gauge"] = down(lay, S)  # drawn above the water so the level reads against it
    imgs["bg"] = bg.convert("RGB")
    lvl, d = canvas(S)
    d.line([S * 0.12 * SS, 2 * SS, S * 0.88 * SS, 2 * SS], fill=(90, 160, 170, 255), width=int(1.5 * SS))
    imgs["level_aod"] = down(lvl, S)

    di, dx, size, t, b = digit_font("wd", "Outfit", S * 0.27, wght=260, colour="#ffffff", to="#dff8ff")
    da, dax, sa, _, _ = digit_font("wa", "Outfit", S * 0.27, wght=200, colour="#8a95a3")
    imgs.update(di)
    imgs.update(da)
    ty = c - (t + b) / 2 - S * 0.03
    tw = S - round(S * 0.07)  # time box centred ~0.035S left of centre, clear of the gauge labels on the right

    G = W  # square water layer centred on the screen, so it pivots about the centre
    gx, gy = -pad, -(G - S) // 2
    top = (G - S) // 2  # screen top inside the layer
    lvl_y = f"{top} + {S * TOP:.0f} - [HOUR_0_23_MINUTE] / 24 * {S * SPAN:.0f} - {S * 0.04:.0f}"
    ebb = '<Animation duration="3" interpolation="EASE_IN_OUT"/>'
    water = (
        f'<Group name="water" x="{gx}" y="{gy}" width="{G}" height="{G}" pivotX="0.5" pivotY="0.5">'
        f'<Gyro angle="{xml_escape("-0.9 * " + TILT)}" y="{xml_escape("0.35 * " + PITCH)}"/>'
        f'<Group name="level" x="0" y="0" width="{G}" height="{H}"><Transform target="y" value="{xml_escape(lvl_y)}">{ebb}</Transform>'
        f'{part_image("sea", 0, 0, W, H)}'
        f'<Group name="far" x="0" y="0" width="{W}" height="{H}"><Gyro x="{xml_escape("0.25 * " + TILT)}" y="{xml_escape("0.15 * " + PITCH)}"/>{part_image("motes_far", 0, 0, W, H)}</Group>'
        f'<Group name="near" x="0" y="0" width="{W}" height="{H}"><Gyro x="{xml_escape("0.6 * " + TILT)}" y="{xml_escape("0.35 * " + PITCH)}"/>{part_image("motes_near", 0, 0, W, H)}</Group>'
        f'</Group></Group>')
    lvl_aod = f"{S * TOP:.0f} - [HOUR_0_23_MINUTE] / 24 * {S * SPAN:.0f}"
    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S), water, full_image("gauge", S),
            time_text("h:mm", 0, ty, tw, size, "wd", size),
            text(0, S * 0.18 - 17, S, 33, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=22, color="#9fc4d6", letter_spacing=0.16),
            text(0, S * 0.735 - 16, S, 32, "%s%%", ["[BATTERY_PERCENT]"], size=21, color="#d8fbff"),
        ], "active"),
        group("ambient", S, [
            part_image("level_aod", 0, S, S, S, inner=f'<Transform target="y" value="{lvl_aod}"/>'),
            time_text("h:mm", 0, ty, tw, sa, "wa", sa),
        ], "ambient"),
    ])
    prev = imgs["bg"].convert("RGBA")
    prev.alpha_composite(imgs["gauge"])
    s2 = imgs["sea"].crop((pad, 0, pad + S, S))
    s2.alpha_composite(imgs["motes_near"].crop((pad, 0, pad + S, S)))
    prev.alpha_composite(s2.rotate(-8, resample=Image.BICUBIC), (0, int(S * 0.5)))
    return {"images": imgs, "scene": scene, "bitmap_fonts": dx + "\n    " + dax, "preview": prev.convert("RGB")}
