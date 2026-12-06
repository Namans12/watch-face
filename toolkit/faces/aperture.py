"""Aperture: two engraved rings turn beneath a fixed brass window at 12.
Read the hour on the inner ring and the minutes on the outer ring through the lens."""
from faces.lib import *

NAME = "Aperture"
CLOCK = "ANALOG"


def ring_disc(S, r0, r1, base0, base1, labels, label_px, wght, label_col, ticks=0, tick_col=(255, 255, 255)):
    c = S / 2
    tex = conic(S, [(0, base0), (0.25, base1), (0.5, base0), (0.75, base1), (1, base0)], dither=2.0)  # brushed sheen
    m = Image.new("L", (S * SS, S * SS), 0)
    md = ImageDraw.Draw(m)
    md.ellipse([(c - r1) * SS, (c - r1) * SS, (c + r1) * SS, (c + r1) * SS], fill=255)
    md.ellipse([(c - r0) * SS, (c - r0) * SS, (c + r0) * SS, (c + r0) * SS], fill=0)
    disc = tint(m.resize((S, S), Image.LANCZOS), tex)
    lay, d = canvas(S)
    f = font("Outfit", label_px * SS, wght=wght)
    n = len(labels)
    for i, txt in enumerate(labels):
        g = Image.new("L", (int(label_px * 3 * SS), int(label_px * 1.6 * SS)), 0)
        ImageDraw.Draw(g).text((g.width / 2, g.height / 2), txt, font=f, fill=255, anchor="mm")
        g = g.rotate(-i * 360 / n, resample=Image.BICUBIC, expand=True)
        x, y = polar(c, c, (r0 + r1) / 2, i * 360 / n)
        lay.alpha_composite(tint(g, label_col), (round(x * SS - g.width / 2), round(y * SS - g.height / 2)))
    for k in range(ticks):
        if k % (ticks // n) == 0:
            continue
        x0, y0 = polar(c, c, r1 - S * 0.008, k * 360 / ticks)
        x1, y1 = polar(c, c, r1 - S * 0.022, k * 360 / ticks)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=tick_col + (120,), width=int(1 * SS))
    disc.alpha_composite(down(lay, S))
    return disc


def build(S):
    c = S / 2
    imgs = {}
    rh0, rh1, rm0, rm1 = S * 0.295, S * 0.385, S * 0.392, S * 0.5
    imgs["hours"] = ring_disc(S, rh0, rh1, "#2a2d36", "#40444f", [str(12 if i == 0 else i) for i in range(12)],
                              S * 0.05, 600, (236, 226, 205))
    imgs["minutes"] = ring_disc(S, rm0, rm1, "#1f2229", "#33363f", [f"{m:02d}" for m in range(0, 60, 5)],
                                S * 0.042, 400, (190, 196, 210), ticks=60)
    centre = radial(S, [(0, "#2a2f3a"), (0.55, "#14161c"), (1, "#0a0b0e")], radius=rh0 * 1.0).convert("RGBA")
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse([c - rh0, c - rh0, c + rh0, c + rh0], fill=255)
    base = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    base.paste(centre, mask=mask)
    imgs["bg"] = base.convert("RGB")

    # fixed shade over the rings with a clear lens at 12
    k = SS
    shade = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.ellipse([(c - rm1) * k, (c - rm1) * k, (c + rm1) * k, (c + rm1) * k], fill=(0, 0, 0, 115))
    sd.ellipse([(c - rh0) * k, (c - rh0) * k, (c + rh0) * k, (c + rh0) * k], fill=(0, 0, 0, 0))
    w = S * 0.085
    win = [(c - w) * k, (S / 2 - rm1 + S * 0.004) * k, (c + w) * k, (S / 2 - rh0 - S * 0.004) * k]
    sd.rounded_rectangle(win, radius=w * 0.55 * k, fill=(0, 0, 0, 0))
    edge = Image.new("RGBA", shade.size, (0, 0, 0, 0))
    ImageDraw.Draw(edge).rounded_rectangle(win, radius=w * 0.55 * k, outline=(214, 172, 96, 255), width=int(2.2 * k))
    sep = Image.new("RGBA", shade.size, (0, 0, 0, 0))
    ImageDraw.Draw(sep).line([win[0], (S / 2 - rh1 - S * 0.0035) * k, win[2], (S / 2 - rh1 - S * 0.0035) * k], fill=(214, 172, 96, 140), width=int(1 * k))
    shade.alpha_composite(sep)
    ImageDraw.Draw(shade).line([c * k, (S / 2 - rm1 + S * 0.01) * k, c * k, (S / 2 - rh1 - S * 0.012) * k], fill=(214, 172, 96, 230), width=int(1.4 * k))
    shade.alpha_composite(edge)
    imgs["shade"] = glow(down(shade, S), 1.5, 0.6)

    a_h = "0 - ([HOUR_0_23_MINUTE] % 12) * 30"
    a_m = "0 - ([MINUTE] + [SECOND] / 60) * 6"
    ai = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(ai).rounded_rectangle([v / k for v in win], radius=w * 0.55, outline=(150, 120, 70, 255), width=2)
    imgs["lens_aod"] = ai
    for key in ("hours", "minutes"):
        dim = imgs[key].copy()
        dim.putalpha(dim.getchannel("A").point(lambda v: int(v * 0.0)))
        lab = imgs[key].convert("L").point(lambda v: 255 if v > 120 else 0)
        imgs[key + "_aod"] = tint(lab, (140, 135, 125))

    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S),
            rotating("minutes", S, a_m),
            rotating("hours", S, a_h),
            full_image("shade", S),
            arc(S, c, c, rh0 - S * 0.045, S * 0.012, 0, "[SECOND] * 6", gradient=["#3a3f4a", "#d6ac60", "#fff1d0"]),
            text(0, c - S * 0.04, S, 28, "%s", ["[DAY]"], size=26, color="#ece2cd"),
            text(0, c + S * 0.035, S, 22, "%s", ["[DAY_OF_WEEK_S]"], size=14, color="#8d93a3", letter_spacing=0.2),
        ], "active"),
        group("ambient", S, [
            rotating("minutes_aod", S, a_m),
            rotating("hours_aod", S, a_h),
            full_image("lens_aod", S),
        ], "ambient"),
    ])
    prev = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    prev.alpha_composite(imgs["bg"].convert("RGBA"))
    prev.alpha_composite(imgs["minutes"].rotate(8 * 6, resample=Image.BICUBIC))
    prev.alpha_composite(imgs["hours"].rotate(10 * 30, resample=Image.BICUBIC))
    prev.alpha_composite(imgs["shade"])
    return {"images": imgs, "scene": scene, "preview": prev.convert("RGB")}
