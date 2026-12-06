"""Radar: a phosphor scope. A beam sweeps round once a minute, gliding at 60 fps, with an
afterglow trailing behind it. Two contacts mark the time: the hour on the inner range ring,
the minute on the outer. A small readout sits low on the glass."""
import random
from faces.lib import *

NAME = "Radar"
CLOCK = "ANALOG"

PHOS = (110, 255, 160)


def build(S):
    c = S / 2
    Rmax = S * 0.47
    rh, rm = S * 0.22, S * 0.37
    imgs = {}

    def scope(x, y):
        d = math.hypot(x - c, y - c) / (S / 2)
        g = ramp([(0, "#0a2a16"), (0.6, "#04140a"), (0.95, "#010603"), (1, "#000000")], d)
        return g
    bg = field(S, scope, dither=1.8).convert("RGBA")
    lay, d = canvas(S)
    col = PHOS
    for i, rf in enumerate((0.11, 0.22, 0.295, 0.37, 0.47)):  # range rings
        r = S * rf
        a = 95 if rf in (0.22, 0.37) else 50
        d.ellipse([(c - r) * SS, (c - r) * SS, (c + r) * SS, (c + r) * SS], outline=col + (a,), width=int((1.3 if a > 60 else 1.0) * SS))
    for ang in (0, 90):  # cross-hairs
        x0, y0 = polar(c, c, Rmax, ang)
        x1, y1 = polar(c, c, Rmax, ang + 180)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=col + (45,), width=SS)
    for deg in range(0, 360, 5):  # bearing scale round the rim
        major = deg % 30 == 0
        x0, y0 = polar(c, c, Rmax, deg)
        x1, y1 = polar(c, c, Rmax - S * (0.025 if major else 0.012), deg)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=col + (150 if major else 60,), width=int((1.3 if major else 0.9) * SS))
    lab = font("SpaceGrotesk", S * 0.028 * SS, wght=500)
    for h in range(12):
        x, y = polar(c, c, Rmax - S * 0.05, h * 30)
        d.text((x * SS, y * SS), f"{h * 30:03d}", font=lab, fill=col + (110,), anchor="mm")
    rnd = random.Random(5)
    for _ in range(14):  # faint stray echoes
        a, r = rnd.uniform(0, 360), rnd.uniform(S * 0.08, S * 0.42)
        x, y = polar(c, c, r, a)
        rr = rnd.uniform(0.6, 1.4) * SS
        d.ellipse([x * SS - rr, y * SS - rr, x * SS + rr, y * SS + rr], fill=col + (rnd.randint(30, 80),))
    bg.alpha_composite(down(lay, S))
    imgs["bg"] = bg.convert("RGB")

    # sweep: bright leading edge at 12, afterglow fading counter-clockwise over 80 degrees
    k = 2
    N = S * k
    wedge = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    px = wedge.load()
    cc = N / 2
    R2 = Rmax * k
    for y in range(N):
        for x in range(N):
            dx, dy = x + 0.5 - cc, y + 0.5 - cc
            r = math.hypot(dx, dy)
            if r > R2:
                continue
            a = (math.degrees(math.atan2(dy, dx)) + 90) % 360  # 0 at 12, clockwise
            behind = (360 - a) % 360  # degrees behind the leading edge
            if behind > 80:
                continue
            v = (1 - behind / 80) ** 1.6
            edge = max(0.0, 1 - (R2 - r) / (2 * k))
            v *= 1 - edge
            px[x, y] = PHOS + (int(165 * v),)
    wedge = wedge.resize((S, S), Image.LANCZOS)
    beam, d = canvas(S)
    d.line([c * SS, c * SS, c * SS, (c - Rmax) * SS], fill=(200, 255, 215, 230), width=int(1.6 * SS))
    imgs["sweep"] = over(wedge, glow(down(beam, S), 2, 1.0))

    def blip(r, size, core):
        im, d = canvas(S)
        rr = size
        d.ellipse([(c - rr) * SS, (c - r - rr) * SS, (c + rr) * SS, (c - r + rr) * SS], fill=core + (255,))
        ring = S * 0.022 + size
        d.ellipse([(c - ring) * SS, (c - r - ring) * SS, (c + ring) * SS, (c - r + ring) * SS], outline=core + (110,), width=int(1.0 * SS))
        return glow(glow(down(im, S), size * 1.2, 1.3), size * 3, 0.8)
    imgs["hour"] = blip(rh, S * 0.016, (190, 255, 205))
    imgs["minute"] = blip(rm, S * 0.011, (230, 255, 235))

    ai = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    lay, d = canvas(S)
    for r in (rh, rm):
        d.ellipse([(c - r) * SS, (c - r) * SS, (c + r) * SS, (c + r) * SS], outline=(40, 90, 55, 255), width=SS)
    ai.alpha_composite(down(lay, S))
    imgs["bg_aod"] = ai.convert("RGB")

    def dot(r, size, colr):
        im, d = canvas(S)
        d.ellipse([(c - size) * SS, (c - r - size) * SS, (c + size) * SS, (c - r + size) * SS], fill=colr + (255,))
        return down(im, S)
    imgs["hour_aod"] = dot(rh, S * 0.013, (90, 170, 110))
    imgs["minute_aod"] = dot(rm, S * 0.009, (90, 170, 110))

    di, dx, size, t, b = digit_font("rd", "SpaceGrotesk", S * 0.085, wght=400, colour="#d8ffe4", to="#7dffb0")
    da, dax, sa, _, _ = digit_font("ra", "SpaceGrotesk", S * 0.085, wght=300, colour="#4f7f5e")
    imgs.update(di)
    imgs.update(da)
    ty = S * 0.665 - (t + b) / 2
    ry = S * 0.6  # readout plate
    plate, d = canvas(S)
    d.rounded_rectangle([(c - S * 0.155) * SS, ry * SS, (c + S * 0.155) * SS, (ry + S * 0.135) * SS], radius=S * 0.02 * SS,
                        fill=(2, 14, 7, 210), outline=PHOS + (70,), width=SS)
    imgs["plate"] = down(plate, S)
    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S),
            hands(S, "hour", "minute"),
            full_image("sweep", S, SECOND_GLIDE),
            full_image("plate", S),
            time_text("h:mm", 0, ty, S, size, "rd", size),
            text(0, ty + b + S * 0.0, S, 18, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=11, color="#5fcf88", letter_spacing=0.25),
            text(0, S * 0.29, S, 18, "%s%%", ["[BATTERY_PERCENT]"], size=11, color="#4faa70", letter_spacing=0.15),
        ], "active"),
        group("ambient", S, [
            full_image("bg_aod", S),
            hands(S, "hour_aod", "minute_aod"),
            time_text("h:mm", 0, ty, S, sa, "ra", sa),
        ], "ambient"),
    ])
    prev = imgs["bg"].convert("RGBA")
    prev.alpha_composite(imgs["hour"].rotate(-304, resample=Image.BICUBIC))
    prev.alpha_composite(imgs["minute"].rotate(-48, resample=Image.BICUBIC))
    prev.alpha_composite(imgs["sweep"].rotate(-192, resample=Image.BICUBIC))
    return {"images": imgs, "scene": scene, "bitmap_fonts": dx + "\n    " + dax, "preview": prev.convert("RGB")}
