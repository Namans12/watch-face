"""Dune Digital: the same dusk, told in numbers. The time stands in the night sky and
fades into the sunset as it meets the horizon; two customisable dials rest on the sand
(steps and heart rate by default; long-press the face to swap in anything)."""
from faces.lib import *
from faces.dune import landscape

NAME = "Dune Digital"
CLOCK = "DIGITAL"


def build(S):
    c = S / 2
    imgs = {}
    imgs["bg"], imgs["bg_aod"] = landscape(S, sun=(0.5, 0.635), dots=False)
    di, dx, size, t, b = digit_font("dt", "Outfit", S * 0.27, wght=220, colour="#fff7ee", to="#ffb07a", fade=0.12)
    da, dax, sa, _, _ = digit_font("dz", "Outfit", S * 0.27, wght=180, colour="#9a8478", fade=0.35)
    imgs.update(di)
    imgs.update(da)
    ty = S * 0.585 - b  # digits stand on the horizon
    D = S * 0.18
    slots = [
        ring_slot(1, S * 0.33, S * 0.79, D, "STEP_COUNT", "slot_left", "#ffb27a", "#fff3e6", "#4a2236", sub="#ffcf9e"),
        ring_slot(2, S * 0.67, S * 0.79, D, "HEART_RATE", "slot_right", "#ff7a7a", "#fff3e6", "#4a2236", sub="#ffb0a0"),
    ]
    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S),
            text(0, ty + t - S * 0.085, S, 24, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=16, color="#ffd8c2", letter_spacing=0.2),
            time_text("h:mm", 0, ty, S, size, "dt", size),
        ], "active"),
        *slots,
        group("ambient", S, [full_image("bg_aod", S), time_text("h:mm", 0, ty, S, sa, "dz", sa)], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "bitmap_fonts": dx + "\n    " + dax, "preview": imgs["bg"],
            "strings": {"slot_left": "Left dial", "slot_right": "Right dial"}}
