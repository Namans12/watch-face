"""Trio: a bold digital face built around three dials you choose yourself (battery, steps
and heart rate by default; long-press the face and tap Customise to swap any of them for
weather, calendar, sunrise...). Ranged data eases round its ring when it changes; a
single bead circles the rim with the seconds. Four colour themes."""
import random

from faces.lib import *

NAME = "Trio"
CLOCK = "DIGITAL"

THEMES = [("Citrus", ["#ffb547", "#ffe2b0", "#3a2a12"]), ("Lagoon", ["#3fd6c6", "#c6fff7", "#0f3633"]),
          ("Rose", ["#ff6f91", "#ffd3de", "#3a1422"]), ("Volt", ["#c6ff3d", "#ecffc4", "#25320c"])]


def soft_glow(S, cx, cy, rx, ry, peak):
    """White light that reaches black continuously (dithered), tinted live by the theme."""
    rnd = random.Random(11)
    a = Image.new("L", (S, S), 0)
    p = a.load()
    for y in range(S):
        for x in range(S):
            dd = math.hypot((x - cx) / rx, (y - cy) / ry)
            if dd < 1:
                p[x, y] = max(0, int(peak * (1 - dd * dd) ** 2 + rnd.random() - 0.5))
    return tint(a, (255, 255, 255))


def build(S):
    c = S / 2
    imgs = {}
    bg = radial(S, [(0, "#14161c"), (0.7, "#050608"), (1, "#000000")], cy=S * 0.42, radius=S * 0.6).convert("RGBA")
    lay, d = canvas(S)
    for i in range(60):  # quiet seconds track
        x, y = polar(c, c, S * 0.475, i * 6)
        r = (1.6 if i % 5 == 0 else 0.8) * SS
        d.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=(200, 205, 215, 120 if i % 5 == 0 else 55))
    bg.alpha_composite(down(lay, S))
    imgs["bg"] = bg.convert("RGB")
    # white glow, tinted live by the theme colour
    gl = Image.new("L", (S, S), 0)
    gp = gl.load()
    for y in range(S):
        for x in range(S):
            dd = math.hypot((x - c) / (S * 0.42), (y - S * 0.35) / (S * 0.2))
            gp[x, y] = int(70 * max(0.0, 1 - dd) ** 2)
    imgs["glow"] = tint(gl, (255, 255, 255))

    di, dx, size, t, b = digit_font("tr", "SpaceGrotesk", S * 0.25, wght=600, colour="#ffffff", to="#e9ecf2")
    da, dax, sa, _, _ = digit_font("ta", "SpaceGrotesk", S * 0.25, wght=600, colour="#b9bcc4", to="#9a9ea8")
    imgs.update(di)
    imgs.update(da)
    ty = S * 0.385 - (t + b) / 2
    imgs["glow_low"] = soft_glow(S, c, S * 0.385, S * 0.42, S * 0.22, 36)
    marks, md = canvas(S)
    for i in (1, 2, 4, 5, 7, 8, 10, 11):  # beads of the seconds track as markers, clear of the watch's own dot and icon
        x, y = polar(c, c, S * 0.475, i * 30)
        r = 2.4 * SS
        md.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=(255, 255, 255, 150))
    imgs["marks"] = down(marks, S)
    D, yy = S * 0.235, S * 0.72
    slots = [ring_slot(i + 1, S * x, yy, D, prov, f"slot_{i}", cfg(0), "#ffffff", cfg(2), sub=cfg(1))
             for i, (x, prov) in enumerate(((0.25, "WATCH_BATTERY"), (0.5, "STEP_COUNT"), (0.75, "HEART_RATE")))]
    bead = round(S * 0.008)
    sec = (f'<PartDraw x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}'
           f'<Ellipse x="{round(c - bead)}" y="{round(c - S * 0.475 - bead)}" width="{2 * bead}" height="{2 * bead}"><Fill color="{cfg(0)}"/></Ellipse></PartDraw>')
    date = (f'<PartText x="0" y="{round(ty + t - S * 0.115)}" width="{S}" height="36" tintColor="{cfg(1)}">'
            f'<Text align="CENTER"><Font family="SYNC_TO_DEVICE" size="22" color="#ffffffff" weight="MEDIUM">'
            f'<Template>%s %s<Parameter expression="[DAY_OF_WEEK_S]"/><Parameter expression="[DAY]"/></Template></Font></Text></PartText>')
    configs, strings = theme_config(THEMES)
    strings.update({"slot_0": "Left", "slot_1": "Centre", "slot_2": "Right"})
    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S),
            part_image("glow", 0, 0, S, S).replace("<PartImage ", f'<PartImage tintColor="{cfg(0)}" ', 1),
            date,
            time_text("hh:mm", 0, ty, S, size, "tr", size), sec,
        ], "active"),
        *slots,
        group("ambient", S, [
            part_image("glow_low", 0, 0, S, S).replace("<PartImage ", f'<PartImage tintColor="{cfg(0)}" ', 1),
            part_image("marks", 0, 0, S, S).replace("<PartImage ", f'<PartImage tintColor="{cfg(0)}" ', 1),
            date.replace(f'tintColor="{cfg(1)}"', f'tintColor="{cfg(1)}" alpha="160"'),
            time_text("hh:mm", 0, ty, S, sa, "ta", sa),
        ], "ambient"),
    ])
    prev = imgs["bg"].convert("RGBA")
    return {"images": imgs, "scene": scene, "bitmap_fonts": dx + "\n    " + dax, "preview": prev.convert("RGB"),
            "configs": configs, "strings": strings}
