"""Tide Day: a 24-hour bucket. The sea is empty at midnight, rises through the day and
is brimming by 23:59; at midnight it drains away in a three-second ebb and starts again.
The gauge on the right marks the hours, with 06, 12 and 18 labelled."""
from faces.lib import *
from faces.tide import sea

NAME = "Tide Day"
CLOCK = "DIGITAL"

TOP, SPAN = 0.92, 0.84  # crest at TOP*S when empty, rises SPAN*S over the day


def level_expr(S, src="[HOUR_0_23_MINUTE] / 24"):
    return f"{S * TOP:.0f} - ({src}) * {S * SPAN:.0f} - {S * 0.04:.0f}"


def gauge(S, d, gx):
    lab = font("Outfit", S * 0.034 * SS, wght=400)
    for h in range(25):
        y = S * TOP - h / 24 * S * SPAN
        major = h % 6 == 0
        w = S * (0.032 if major else 0.014)
        d.line([(gx - w) * SS, y * SS, gx * SS, y * SS], fill=(235, 250, 255, 210 if major else 110), width=int(1.2 * SS))
        if major and 0 < h < 24:
            d.text(((gx - w - S * 0.012) * SS, y * SS), f"{h:02d}", font=lab, fill=(235, 250, 255, 200), anchor="rm")


def build(S):
    c = S / 2
    imgs = {"sea": sea(S)}
    bg = radial(S, [(0, "#0a1426"), (0.7, "#020409"), (1, "#000000")], cy=S * 0.25, radius=S * 0.8).convert("RGBA")
    lay, d = canvas(S)
    gauge(S, d, S * 0.88)
    imgs["gauge"] = down(lay, S)  # drawn above the water so the level reads against it
    imgs["bg"] = bg.convert("RGB")
    lvl, d = canvas(S)
    d.line([S * 0.12 * SS, 2 * SS, S * 0.88 * SS, 2 * SS], fill=(90, 160, 170, 255), width=int(1.5 * SS))
    imgs["level_aod"] = down(lvl, S)

    di, dx, size, t, b = digit_font("dd", "Outfit", S * 0.27, wght=260, colour="#ffffff", to="#dff8ff")
    da, dax, sa, _, _ = digit_font("da", "Outfit", S * 0.27, wght=200, colour="#8a95a3")
    imgs.update(di)
    imgs.update(da)
    ty = c - (t + b) / 2 - S * 0.03
    tw = S - round(S * 0.07)  # time box centred ~0.035S left of centre, clear of the gauge labels on the right
    ebb = '<Animation duration="3" interpolation="EASE_IN_OUT"/>'
    lvl_aod = f"{S * TOP:.0f} - [HOUR_0_23_MINUTE] / 24 * {S * SPAN:.0f}"
    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S),
            part_image("sea", 0, S, S, S * 2, inner=f'<Transform target="y" value="{level_expr(S)}">{ebb}</Transform>'),
            full_image("gauge", S),
            time_text("h:mm", 0, ty, tw, size, "dd", size),
            text(0, S * 0.18 - 17, S, 33, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=22, color="#9fc4d6", letter_spacing=0.16),
            text(0, S * 0.735 - 16, S, 32, "%s%%", ["[BATTERY_PERCENT]"], size=21, color="#d8fbff"),
        ], "active"),
        group("ambient", S, [
            part_image("level_aod", 0, S, S, S, inner=f'<Transform target="y" value="{lvl_aod}"/>'),
            time_text("h:mm", 0, ty, tw, sa, "da", sa),
        ], "ambient"),
    ])
    prev = imgs["bg"].convert("RGBA")
    prev.alpha_composite(imgs["gauge"])
    prev.alpha_composite(imgs["sea"].crop((0, 0, S, S)), (0, int(S * 0.5)))
    return {"images": imgs, "scene": scene, "bitmap_fonts": dx + "\n    " + dax, "preview": prev.convert("RGB")}
