"""Dune: dusk over layered sand ridges, a low sun on the horizon, and slender
ivory hands. Warm, painterly, quiet."""
import random
from faces.lib import *

NAME = "Dune"
CLOCK = "ANALOG"


def ridge(S, base, amp, phase, freq, k=4):
    W = S * k
    return [(x / k, base + amp * math.sin(x / W * math.pi * freq + phase) + amp * 0.35 * math.sin(x / W * math.pi * freq * 2.3 + phase * 1.7))
            for x in range(0, W + 1)]


def landscape(S, sun=(0.62, 0.6), dots=True):
    """Dusk sky, low sun, four ridge bands with anti-aliased rim light. Returns (bg RGB, aod RGB)."""
    c = S / 2
    sky = linear(S, [(0, "#07061a"), (0.38, "#241040"), (0.52, "#6a2a55"), (0.6, "#c45a5a"), (0.66, "#e88a5e")], angle_deg=180, dither=1.8)
    im = sky.convert("RGBA")
    sl, sd = canvas(S)
    sr = S * 0.075
    sx, sy = S * sun[0], S * sun[1]
    sd.ellipse([(sx - sr) * SS, (sy - sr) * SS, (sx + sr) * SS, (sy + sr) * SS], fill=(255, 196, 130, 255))
    im.alpha_composite(glow(down(sl, S), S * 0.08, 1.3))
    rnd = random.Random(3)
    st, d = canvas(S)
    for _ in range(60):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S * 0.32)
        r = rnd.choice([0.5, 0.7, 0.9]) * SS
        d.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=(255, 230, 240, rnd.randint(40, 140)))
    im.alpha_composite(down(st, S))
    bands = [  # base y, amplitude, phase, freq, lit colour, shadow colour
        (0.6, 0.03, 0.4, 2.2, "#b8574e", "#4a1d33"),
        (0.68, 0.035, 2.1, 1.7, "#93424a", "#33142a"),
        (0.77, 0.04, 4.0, 1.4, "#6e2f45", "#220c1f"),
        (0.87, 0.045, 1.2, 1.1, "#4a1f38", "#140712"),
    ]
    for base, amp, ph, fr, lit, shd in bands:
        pts = ridge(S, S * base, S * amp, ph, fr)
        m = Image.new("L", (S * 4, S * 4), 0)
        ImageDraw.Draw(m).polygon([(x * 4, y * 4) for x, y in pts] + [(S * 4, S * 4), (0, S * 4)], fill=255)
        m = m.resize((S, S), Image.LANCZOS)
        shade = linear(S, [(0, lit), (0.55, shd), (1, shd)], angle_deg=150, dither=1.4)
        im.alpha_composite(tint(m, shade))
        for j in range(3):  # faint wind ripples down each slope
            off = S * amp * (0.75 + j * 0.8)
            rp = [(x, y + off + S * 0.005 * math.sin(x / S * math.pi * (6 + 2 * j) + ph * (j + 1))) for x, y in pts]
            im.alpha_composite(rim_line(S, rp, (255, 190, 150, 26 - j * 6), 0.8))
        im.alpha_composite(glow(rim_line(S, pts, (255, 190, 150, 130), 1.1), 1.2, 0.6))
    if dots:
        dl, d = canvas(S)
        for i in range(12):
            x, y = polar(c, c, S * 0.455, i * 30)
            r = (3.2 if i % 3 == 0 else 1.8) * SS
            d.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=(255, 236, 214, 230))
        im.alpha_composite(down(dl, S))
    aod = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    for base, amp, ph, fr, *_ in bands:
        aod.alpha_composite(rim_line(S, ridge(S, S * base, S * amp, ph, fr), (120, 70, 80, 255), 1.0))
    return im.convert("RGB"), aod.convert("RGB")


def rim_line(S, pts, col, width):
    """Supersampled polyline: smooth, no stair-steps on the gentle dune curves."""
    lay, d = canvas(S)
    d.line([(x * SS, y * SS) for x, y in pts], fill=col, width=max(1, round(width * SS)), joint="curve")
    return down(lay, S)


def build(S):
    imgs = {}
    imgs["bg"], imgs["bg_aod"] = landscape(S)

    sh = lambda img: glow(img, 3, 0.9)  # soft shadowless lift: hands read over bright sky and dark sand
    imgs["hour"] = sh(hand_image(S, S * 0.25, S * 0.04, S * 0.03, "#fff3e6", tip="#ffb27a", tip_len=0.4))
    imgs["minute"] = sh(hand_image(S, S * 0.4, S * 0.05, S * 0.02, "#fff3e6", tip="#ffb27a", tip_len=0.35))
    imgs["hour_aod"] = hand_image(S, S * 0.25, S * 0.04, S * 0.022, "#9a8478")
    imgs["minute_aod"] = hand_image(S, S * 0.4, S * 0.05, S * 0.015, "#9a8478")

    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S),
            text(0, S * 0.2 - 6, S, 36, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=24, color="#ffd8c2", letter_spacing=0.18),
            hands(S, "hour", "minute"), vector_second(S, S * 0.42, S * 0.1, 2.4, "#ff9a5c", pin=S * 0.016),
        ], "active"),
        group("ambient", S, [full_image("bg_aod", S), hands(S, "hour_aod", "minute_aod")], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "preview": imgs["bg"]}
