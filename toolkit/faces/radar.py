"""Radar: a phosphor scope. A beam sweeps round once a minute, gliding at 60 fps, with an
afterglow trailing behind it. Two contacts mark the time: the hour on the inner range ring,
the minute on the outer. A small readout sits low on the glass."""
import random
from faces.lib import *

NAME = "Radar"
CLOCK = "ANALOG"

PHOS = (110, 255, 160)


def dim(im, k):
    """The same artwork with the lights turned down, as a whole object (alpha untouched)."""
    r, g, b, a = im.convert("RGBA").split()
    return Image.merge("RGBA", [v.point(lambda x: int(x * k + 0.5)) for v in (r, g, b)] + [a])


def soft_arc(d, c, r, mid, half, rgba, w):
    """A short piece of a range ring that is brightest in the middle and fades out at both ends."""
    box = [(c - r - w / 2) * SS, (c - r - w / 2) * SS, (c + r + w / 2) * SS, (c + r + w / 2) * SS]
    n = int(half * 2)
    for i in range(n):
        u = math.sin(math.pi * (i + 0.5) / n)
        a0 = mid - half + i - 90
        d.arc(box, a0, a0 + 1.3, fill=rgba[:3] + (int(rgba[3] * u ** 1.3),), width=max(1, round(w * SS)))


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
        if h % 3 == 0:
            continue  # no figures on the cross-hairs: 9 and 6 o'clock stay free for the watch's own marks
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

    # always-on: the beam resting on the minute contact with a low afterglow, the two echoes, short pieces of the range rings
    rnd = random.Random(12)
    night = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    px = night.load()
    for y in range(S):
        for x in range(S):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            r = math.hypot(dx, dy)
            behind = (360 - (math.degrees(math.atan2(dy, dx)) + 90)) % 360
            if r >= Rmax or behind >= 90:
                continue
            u = min(1.0, max(0.0, (r - S * 0.10) / (S * 0.16)))
            v = (1 - behind / 90) ** 1.5 * u * u * (3 - 2 * u) * min(1.0, (Rmax - r) / (S * 0.05))
            al = int(max(0.0, 94 * v - 5) + rnd.random() * 0.9)
            if al:
                px[x, y] = PHOS + (al,)
    beam, d = canvas(S)
    for i in range(40):  # the leading edge, thinning into the centre
        u0, u1 = i / 40, (i + 1) / 40
        r0, r1 = S * 0.2 + u0 * (Rmax - S * 0.2), S * 0.2 + u1 * (Rmax - S * 0.2)
        d.line([c * SS, (c - r0) * SS, c * SS, (c - r1) * SS], fill=(150, 255, 190, int(135 * math.sin(math.pi * (0.08 + 0.84 * u0)))), width=int(1.6 * SS))
    imgs["sweep_aod"] = over(night, glow(down(beam, S), 2, 0.8))

    ai = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    lay, d = canvas(S)
    for rf, mid, half, a in ((0.22, 315, 55, 150), (0.22, 135, 38, 85), (0.37, 290, 46, 135), (0.37, 62, 34, 100),
                             (0.37, 185, 28, 80), (0.47, 325, 34, 120), (0.47, 128, 30, 90), (0.295, 228, 30, 70)):
        soft_arc(d, c, S * rf, mid, half, PHOS + (a,), 1.8)
    for deg in range(0, 360, 30):
        x0, y0 = polar(c, c, Rmax, deg)
        x1, y1 = polar(c, c, Rmax - S * (0.028 if deg % 90 == 0 else 0.018), deg)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=PHOS + (130 if deg % 90 == 0 else 80,), width=int(1.5 * SS))
    ai.alpha_composite(down(lay, S))
    for a, rf, al in ((52, 0.285, 105), (146, 0.33, 80), (244, 0.41, 90)):  # old echoes
        x, y = polar(c, c, S * rf, a)
        e, d = canvas(S)
        d.ellipse([(x - 3) * SS, (y - 3) * SS, (x + 3) * SS, (y + 3) * SS], fill=PHOS + (al,))
        ai.alpha_composite(glow(down(e, S), 5, 1.2))
    imgs["bg_aod"] = ai.convert("RGB")

    def contact(r, size, core):
        im, d = canvas(S)
        d.ellipse([(c - size) * SS, (c - r - size) * SS, (c + size) * SS, (c - r + size) * SS], fill=core + (255,))
        return glow(glow(down(im, S), size * 1.2, 1.2), size * 2.6, 0.7)
    imgs["hour_aod"] = dim(contact(rh, S * 0.016, (190, 255, 205)), 0.82)
    imgs["minute_aod"] = dim(contact(rm, S * 0.011, (230, 255, 235)), 0.82)

    di, dx, size, t, b = digit_font("rd", "SpaceGrotesk", S * 0.115, wght=400, colour="#d8ffe4", to="#7dffb0")
    da = {k.replace("rd_", "ra_"): dim(v, 0.9) for k, v in di.items()}  # the same digits, a step down
    dax = dx.replace('"rd"', '"ra"').replace('"rd_', '"ra_')
    sa = size
    imgs.update(di)
    imgs.update(da)
    ty = c - S * 0.028 - (t + b) / 2
    ry = c - S * 0.1  # readout plate, centred inside the hour ring
    plate, d = canvas(S)
    d.rounded_rectangle([(c - S * 0.185) * SS, ry * SS, (c + S * 0.185) * SS, (ry + S * 0.2) * SS], radius=S * 0.03 * SS,
                        fill=(2, 14, 7, 210), outline=PHOS + (70,), width=SS)
    imgs["plate"] = down(plate, S)
    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S),
            full_image("sweep", S, SECOND_GLIDE),
            full_image("plate", S),
            hands(S, "hour", "minute"),
            time_text("h:mm", 0, ty, S, size, "rd", size),
            text(0, ty + b + S * 0.012, S, 30, "%s %s  %s%%", ["[DAY_OF_WEEK_S]", "[DAY]", "[BATTERY_PERCENT]"], size=20, color="#5fcf88", letter_spacing=0.1),
        ], "active"),
        group("ambient", S, [
            full_image("bg_aod", S),
            rotating("sweep_aod", S, "[MINUTE] * 6"),
            hands(S, "hour_aod", "minute_aod"),
            time_text("h:mm", 0, ty, S, sa, "ra", sa),
            text(0, ty + b + S * 0.012, S, 30, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=20, color="#5fcf88", letter_spacing=0.1),
        ], "ambient"),
    ])
    prev = imgs["bg"].convert("RGBA")
    prev.alpha_composite(imgs["hour"].rotate(-304, resample=Image.BICUBIC))
    prev.alpha_composite(imgs["minute"].rotate(-48, resample=Image.BICUBIC))
    prev.alpha_composite(imgs["sweep"].rotate(-192, resample=Image.BICUBIC))
    return {"images": imgs, "scene": scene, "bitmap_fonts": dx + "\n    " + dax, "preview": prev.convert("RGB")}
