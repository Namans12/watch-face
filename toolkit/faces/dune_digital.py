"""Dune Digital: the same dusk, told in numbers. The time stands in the night sky and
fades into the sunset as it meets the horizon; two customisable dials rest on the sand
(steps and heart rate by default; long-press the face to swap in anything)."""
from faces.lib import *
from faces.dune import landscape, night_landscape

NAME = "Dune Digital"
CLOCK = "DIGITAL"


def melt(imgs, t, b, keep=0.38, floor=0.0, opacity=1.0):
    """Eased fade: digits stay solid through the top `keep` of their height, then dissolve
    with a smoothstep to `floor` at the baseline, so the time melts into the dusk."""
    for k, im in imgs.items():
        a = im.getchannel("A")
        ramp_ = Image.new("L", (1, im.height))
        for y in range(im.height):
            u = (y - t) / max(1, b - t)
            u = max(0.0, min(1.0, (u - keep) / max(1e-6, 1 - keep)))  # keep>=1: no fade, flat opacity
            u = u * u * (3 - 2 * u)
            ramp_.putpixel((0, y), int(255 * opacity * (1 - u * (1 - floor))))
        im.putalpha(ImageChops.multiply(a, ramp_.resize(im.size)))
    return imgs


def build(S):
    c = S / 2
    imgs = {}
    imgs["bg"], _ = landscape(S, sun=(0.5, 0.635), dots=False)
    imgs["bg_aod"] = night_landscape(S, sun=(0.5, 0.635), dots=False, level=0.62)
    # bolder, sky-tinted and translucent: the dusk shows through the digits
    di, dx, size, t, b = digit_font("dt", "Outfit", S * 0.31, wght=380, colour="#fff0f2", to="#f6a8c2")
    melt(di, t, b, keep=1.0, floor=1.0, opacity=0.45)
    # always-on: the very same glyphs, solid and softly lit, so nothing moves on wake
    da, dax, sa, _, _ = digit_font("dz", "Outfit", S * 0.31, wght=380, colour="#b4a4a2", to="#94707e")
    imgs.update(di)
    imgs.update(da)
    ty = S * 0.49 - b  # digits sit high in the sky; their foot melts into the purple/pink blend
    D = S * 0.245
    slots = [
        ring_slot(1, S * 0.32, S * 0.775, D, "STEP_COUNT", "slot_left", "#ffb27a", "#fff3e6", "#4a2236", sub="#ffcf9e", backdrop="#a6160a16"),
        ring_slot(2, S * 0.68, S * 0.775, D, "HEART_RATE", "slot_right", "#ff7a7a", "#fff3e6", "#4a2236", sub="#ffb0a0", backdrop="#a6160a16"),
    ]
    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S),
            text(0, ty + t - S * 0.115, S, 36, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=24, color="#f3d3e6", letter_spacing=0.3),
            time_text("h:mm", 0, ty, S, size, "dt", size),
        ], "active"),
        *slots,
        group("ambient", S, [
            full_image("bg_aod", S),
            text(0, ty + t - S * 0.115, S, 36, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=24, color="#877078", letter_spacing=0.3),
            time_text("h:mm", 0, ty, S, sa, "dz", sa),
        ], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "bitmap_fonts": dx + "\n    " + dax, "preview": imgs["bg"],
            "strings": {"slot_left": "Left dial", "slot_right": "Right dial"}}
