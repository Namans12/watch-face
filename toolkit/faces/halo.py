"""Halo: a luminous comet ring sweeps with the seconds around a quiet serif time;
a hairline inner arc fills with the minutes."""
from faces.lib import *

NAME = "Halo"
SMOOTH = True
CLOCK = "DIGITAL"

TAIL = [(0, "#2a0f3d"), (0.45, "#7a3fd0"), (0.8, "#ff7fa8"), (0.96, "#ffd9a0"), (1, "#fff6e6")]


def build(S):
    c = S / 2
    r0, r1 = S * 0.445, S * 0.485
    imgs = {}
    col = conic(S, TAIL, start_deg=0, dither=1.0)

    def alpha_at(x, y):
        a = (math.degrees(math.atan2(y - c, x - c)) + 90) % 360
        return (a / 360) ** 2.4

    m = Image.new("L", (S * SS, S * SS), 0)
    md = ImageDraw.Draw(m)
    md.ellipse([(c - r1) * SS, (c - r1) * SS, (c + r1) * SS, (c + r1) * SS], fill=255)
    md.ellipse([(c - r0) * SS, (c - r0) * SS, (c + r0) * SS, (c + r0) * SS], fill=0)
    m = m.resize((S, S), Image.LANCZOS)
    fade = Image.new("L", (S, S))
    fp = fade.load()
    for y in range(S):
        for x in range(S):
            fp[x, y] = int(255 * alpha_at(x + 0.5, y + 0.5))
    ring = tint(ImageChops.multiply(m, fade), col)
    head, hd = canvas(S)
    hr = (r1 - r0) * 0.75
    hd.ellipse([(c - hr) * SS, (S / 2 - (r0 + r1) / 2 - hr) * SS, (c + hr) * SS, (S / 2 - (r0 + r1) / 2 + hr) * SS], fill=(255, 250, 240, 255))
    imgs["halo"] = glow(over(ring, glow(down(head, S), S * 0.02, 1.5)), S * 0.012, 0.7)

    bg = radial(S, [(0, "#120d22"), (0.6, "#05040a"), (1, "#000000")], radius=S * 0.55).convert("RGBA")
    trk, d = canvas(S)
    rr = (r0 + r1) / 2
    d.ellipse([(c - rr) * SS, (c - rr) * SS, (c + rr) * SS, (c + rr) * SS], outline=(120, 90, 170, 40), width=int((r1 - r0) * 0.5 * SS))
    for i in range(12):
        x0, y0 = polar(c, c, r0 - S * 0.02, i * 30)
        x1, y1 = polar(c, c, r0 - S * (0.045 if i % 3 == 0 else 0.032), i * 30)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(230, 210, 255, 150 if i % 3 == 0 else 70), width=int(1.5 * SS))
    bg.alpha_composite(down(trk, S))
    imgs["bg"] = bg.convert("RGB")

    di, dx, size, t, b = digit_font("hl", "Fraunces", S * 0.26, wght=300, colour="#fff3e3", to="#f2b8c8", opsz=72, soft=50)
    da, dax, sa, _, _ = digit_font("ha", "Fraunces", S * 0.26, wght=250, colour="#8a8296", opsz=72, soft=50)
    imgs.update(di)
    imgs.update(da)
    ty = c - (t + b) / 2 - S * 0.04
    ar = S * 0.385
    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S),
            arc(S, c, c, ar, S * 0.006, 0, "[MINUTE] * 6 + [SECOND] * 0.1", gradient=["#5b3a8f", "#c08cff", "#ffd2e0"]),
            time_text("h:mm", 0, ty, S, size, "hl", size),
            text(0, ty + b + S * 0.012, S, 36, "%s  %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=24, color="#b9a3d6", letter_spacing=0.14),
            hands(S, second="halo", smooth_second=SMOOTH),
        ], "active"),
        group("ambient", S, [
            time_text("h:mm", 0, ty, S, sa, "ha", sa),
        ], "ambient"),
    ])
    prev = imgs["bg"].convert("RGBA")
    prev.alpha_composite(imgs["halo"])
    return {"images": imgs, "scene": scene, "bitmap_fonts": dx + "\n    " + dax, "preview": prev.convert("RGB")}
