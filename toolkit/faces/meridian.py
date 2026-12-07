"""Meridian: a 24-hour sky disc (night, dawn, noon, dusk) turns once a day under a
fixed meridian line, so the colour at 12 o'clock is the sky right now."""
from faces.lib import *

NAME = "Meridian"
CLOCK = "ANALOG"

SKY = [(0 / 24, "#060a22"), (4 / 24, "#141a46"), (5.4 / 24, "#55306f"), (6.3 / 24, "#e0745a"),
       (7.4 / 24, "#f3b36f"), (9.5 / 24, "#9fd0e8"), (12 / 24, "#7cc4f0"), (14.5 / 24, "#9fd0e8"),
       (16.8 / 24, "#f3b36f"), (18 / 24, "#e46a52"), (19 / 24, "#6a3478"), (20.5 / 24, "#191c4a"), (1, "#060a22")]


def build(S):
    c = S / 2
    r_in, r_out = S * 0.305, S * 0.5
    imgs = {}
    sky = conic(S, SKY, start_deg=0, dither=1.5).convert("RGBA")
    ring = Image.new("L", (S * SS, S * SS), 0)
    rd = ImageDraw.Draw(ring)
    rd.ellipse([0, 0, S * SS - 1, S * SS - 1], fill=255)
    rd.ellipse([(c - r_in) * SS, (c - r_in) * SS, (c + r_in) * SS, (c + r_in) * SS], fill=0)
    ring = ring.resize((S, S), Image.LANCZOS)
    # darken toward the inner edge so the disc reads as a bezel with depth
    shade = radial(S, [(0, "#000000"), (r_in / (S / 2), "#000000"), (r_in / (S / 2) + 0.04, "#5a5a5a"), (0.8, "#d8d8d8"), (1, "#ffffff")], dither=0)
    sky_rgb = ImageChops.multiply(sky.convert("RGB"), shade)
    disc = tint(ring, sky_rgb)

    marks, d = canvas(S)
    lab = font("Outfit", S * 0.05 * SS, wght=500)
    for h in range(24):
        a = h * 15
        x0, y0 = polar(c, c, r_out - S * 0.012, a)
        x1, y1 = polar(c, c, r_out - S * (0.04 if h % 3 == 0 else 0.026), a)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(255, 255, 255, 150 if h % 3 == 0 else 80), width=int((1.6 if h % 3 == 0 else 1) * SS))
    disc.alpha_composite(down(marks, S))
    for h in range(0, 24, 3):  # numerals read upright when they reach the meridian
        g = Image.new("L", (int(S * 0.2 * SS), int(S * 0.1 * SS)), 0)
        ImageDraw.Draw(g).text((g.width / 2, g.height / 2), f"{h:02d}", font=lab, fill=230, anchor="mm")
        g = g.rotate(-h * 15, resample=Image.BICUBIC, expand=True)
        g = g.resize((g.width // SS, g.height // SS), Image.LANCZOS)
        x, y = polar(c, c, (r_in + r_out) / 2 + S * 0.005, h * 15)
        disc.alpha_composite(tint(g, (255, 255, 255)), (round(x - g.width / 2), round(y - g.height / 2)))
    imgs["disc"] = disc

    ov, d = canvas(S)  # fixed meridian: hairline across the disc + a sun bead
    d.line([c * SS, 0, c * SS, (S / 2 - r_in + S * 0.01) * SS], fill=(255, 255, 255, 200), width=int(1.4 * SS))
    sun, sd = canvas(S)
    sr = S * 0.016
    sd.ellipse([(c - sr) * SS, (c - r_in + S * 0.03 - sr) * SS, (c + sr) * SS, (c - r_in + S * 0.03 + sr) * SS], fill=(255, 214, 140, 255))
    imgs["meridian"] = over(down(ov, S), glow(down(sun, S), S * 0.02, 1.2))

    ai = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ad, = (ImageDraw.Draw(ai),)
    for h in range(0, 24, 3):
        x0, y0 = polar(c, c, r_out - S * 0.012, h * 15)
        x1, y1 = polar(c, c, r_out - S * 0.04, h * 15)
        ad.line([x0, y0, x1, y1], fill=(120, 130, 170, 255), width=1)
    imgs["disc_aod"] = ai
    imgs["bg"] = Image.new("RGB", (S, S), (0, 0, 0))

    di, dx, size, t, b = digit_font("md", "Outfit", S * 0.19, wght=200, colour="#ffffff", to="#cfd8ff")
    da, dax, sa, _, _ = digit_font("ma", "Outfit", S * 0.19, wght=150, colour="#8c90a6")
    imgs.update(di)
    imgs.update(da)
    ty = c - (t + b) / 2 - S * 0.035
    angle = "0 - [HOUR_0_23_MINUTE] * 15"
    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S),
            rotating("disc", S, angle),
            full_image("meridian", S),
            time_text("hh:mm", 0, ty, S, size, "md", size, hour_format="24"),
            text(0, ty + b + S * 0.01, S, 33, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=22, color="#9aa6cf", letter_spacing=0.12),
        ], "active"),
        group("ambient", S, [
            rotating("disc_aod", S, angle),
            time_text("hh:mm", 0, ty, S, sa, "ma", sa, hour_format="24"),
        ], "ambient"),
    ])
    prev = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    prev.alpha_composite(disc.rotate(10 * 15, resample=Image.BICUBIC))
    prev.alpha_composite(imgs["meridian"])
    return {"images": imgs, "scene": scene, "bitmap_fonts": dx + "\n    " + dax, "preview": prev.convert("RGB")}
