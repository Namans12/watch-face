"""Orbit: no hands. The time is the sun at the centre; the hour is a ringed gas giant on
the inner orbit, the minute a blue world with clouds outside it, and the seconds a small
white moon gliding round the rim. Every body is lit from the centre, so the day side
always faces the sun as it travels."""
import random
from faces.lib import *

NAME = "Orbit"
CLOCK = "ANALOG"

GIANT = [(0, "#f7e2bd"), (0.3, "#e0a96b"), (0.5, "#b86a3f"), (0.7, "#efc48e"), (1, "#fbe9cc")]


def giant_surface(nx, ny, nz):
    turb = fbm3(nx * 1.6 + 1, ny * 2.2, nz * 1.6, 3, seed=2)
    t = 0.5 + 0.5 * math.sin((ny * 4.2 + turb * 0.55) * math.pi)
    r, g, b = ramp(GIANT, t)
    spot = math.hypot(nx - 0.32, (ny - 0.28) * 1.7)  # a small storm
    if spot < 0.16:
        u = 1 - spot / 0.16
        r, g, b = lerp(r, 205, u * 0.7), lerp(g, 110, u * 0.7), lerp(b, 70, u * 0.7)
    return r, g, b


def earth_surface(nx, ny, nz):
    n = fbm3(nx * 1.9 + 5, ny * 1.9, nz * 1.9, 5, seed=11)
    if abs(ny) > 0.86 - n * 0.12:
        base = (235, 244, 250)
    elif n > 0.53:
        h = (n - 0.53) / 0.2
        base = (lerp(70, 196, min(1, h)), lerp(140, 170, min(1, h)), lerp(70, 110, min(1, h)))
    else:
        dpt = n / 0.53
        base = (lerp(10, 40, dpt), lerp(40, 120, dpt), lerp(120, 205, dpt))
    cl = fbm3(nx * 3.1, ny * 3.1 + 7, nz * 3.1, 4, seed=23)
    u = max(0.0, min(1.0, (cl - 0.52) * 5))
    return tuple(lerp(base[i], 250, u * 0.85) for i in range(3))


def moon_surface(nx, ny, nz):
    v = 0.78 + 0.3 * fbm3(nx * 4, ny * 4, nz * 4, 3, seed=5)
    return (232 * v, 234 * v, 244 * v)


def ringed(radius, k=4):
    """Gas giant with a tilted ring: back half of the ring, planet, front half."""
    planet = sphere(radius, giant_surface, atmo="#ffd9a0", atmo_w=0.12)
    W = int(radius * 5.2)
    ring = Image.new("RGBA", (W * k, W * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(ring)
    cx = cy = W * k / 2
    bands = [(2.35, 2.2, 90), (2.18, 1.98, 170), (1.96, 1.9, 40), (1.88, 1.62, 140), (1.6, 1.45, 70)]
    for ro, ri, a in bands:
        for rr, col in ((ro, (236, 214, 176, a)), (ri, (0, 0, 0, 0))):
            ax, by = rr * radius * k, rr * radius * k * 0.26
            d.ellipse([cx - ax, cy - by, cx + ax, cy + by], fill=col)
    back = ring.copy()
    ImageDraw.Draw(back).rectangle([0, cy, W * k, W * k], fill=(0, 0, 0, 0))
    front = ring.copy()
    ImageDraw.Draw(front).rectangle([0, 0, W * k, cy], fill=(0, 0, 0, 0))
    # planet's shadow falls on the far side of the ring (light comes from below)
    sh = ImageDraw.Draw(back)
    sh.rectangle([cx - radius * k * 0.95, 0, cx + radius * k * 0.95, cy], fill=(0, 0, 0, 0))
    tilt = -16
    back = back.rotate(tilt, resample=Image.BICUBIC).convert("RGBa").resize((W, W), Image.LANCZOS).convert("RGBA")
    front = front.rotate(tilt, resample=Image.BICUBIC).convert("RGBa").resize((W, W), Image.LANCZOS).convert("RGBA")
    out = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    out.alpha_composite(back)
    out.alpha_composite(planet, ((W - planet.width) // 2, (W - planet.height) // 2))
    out.alpha_composite(front)
    return out


def trail(S, r_orbit, tail_deg, tail_w, col, peak=150):
    """Fading orbit trail behind a body sitting at 12 (counter-clockwise behind it)."""
    k = SS
    im, d = canvas(S, k)
    c = S / 2
    steps = 90
    box = [(c - r_orbit) * k, (c - r_orbit) * k, (c + r_orbit) * k, (c + r_orbit) * k]
    for i in range(steps):
        a0, a1 = -tail_deg * (i + 1) / steps, -tail_deg * i / steps
        alpha = int(peak * (1 - i / steps) ** 2.2)
        d.arc(box, a0 - 90, a1 - 90, fill=hexrgb(col) + (alpha,), width=max(1, int(tail_w * k * (1 - i / steps * 0.6))))
    return down(im, S)


def body_hand(S, r_orbit, sprite, tail_deg, tail_w, tail_col, halo=0.0):
    c = S / 2
    out = trail(S, r_orbit, tail_deg, tail_w, tail_col)
    lay = place(S, sprite, c, c - r_orbit)
    if halo:
        lay = glow(lay, halo, 0.9)
    out.alpha_composite(lay)
    return out


def build(S):
    c = S / 2
    rh, rm, rs = S * 0.29, S * 0.405, S * 0.468
    imgs = {}

    def space(x, y):
        dx, dy = (x - c) / S, (y - c) / S
        d = math.hypot(dx, dy)
        neb = fbm3(dx * 5 + 3, dy * 5, 0.5, 4, seed=31)
        n = max(0.0, neb - 0.45) * 1.8
        base = ramp([(0, "#0d1330"), (0.5, "#05071a"), (1, "#000000")], d / 0.62)
        r, g, b = base[0] + 60 * n, base[1] + 18 * n, base[2] + 70 * n
        sun = max(0.0, 1 - d / 0.26) ** 2.4  # the centre glows like a sun behind the time
        return r + 120 * sun, g + 62 * sun, b + 18 * sun
    bg = field(S, space, dither=1.6).convert("RGBA")
    st, d = canvas(S)
    rnd = random.Random(4)
    for _ in range(170):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        dist = math.hypot(x - c, y - c)
        if dist < S * 0.21 or dist > S * 0.5:
            continue
        r = rnd.choice([0.5, 0.6, 0.8, 1.1]) * SS
        d.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=(205, 215, 255, rnd.randint(40, 160)))
    for r, w, a in ((rh, 1.1, 55), (rm, 1.0, 42), (rs, 0.8, 26)):
        d.ellipse([(c - r) * SS, (c - r) * SS, (c + r) * SS, (c + r) * SS], outline=(170, 180, 255, a), width=int(w * SS))
    for i in range(12):
        x, y = polar(c, c, rh, i * 30)
        rr = (2.0 if i % 3 == 0 else 1.2) * SS
        d.ellipse([x * SS - rr, y * SS - rr, x * SS + rr, y * SS + rr], fill=(255, 205, 150, 160))
    for m in range(60):
        x, y = polar(c, c, rm, m * 6)
        rr = (1.5 if m % 5 == 0 else 0.6) * SS
        d.ellipse([x * SS - rr, y * SS - rr, x * SS + rr, y * SS + rr], fill=(140, 205, 255, 140 if m % 5 == 0 else 60))
    bg.alpha_composite(down(st, S))
    imgs["bg"] = bg.convert("RGB")

    imgs["hour"] = body_hand(S, rh, ringed(S * 0.038), 60, S * 0.01, "#ffab6b")
    imgs["minute"] = body_hand(S, rm, sphere(S * 0.03, earth_surface, atmo="#7cc8ff", atmo_w=0.3), 75, S * 0.007, "#6fc8ff")
    imgs["second"] = body_hand(S, rs, sphere(S * 0.015, moon_surface, atmo="#ffffff", atmo_w=0.5), 90, S * 0.004, "#ffffff", halo=S * 0.01)

    ai = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    ad = ImageDraw.Draw(ai)
    for r in (rh, rm):
        ad.ellipse([c - r, c - r, c + r, c + r], outline=(55, 60, 80, 255), width=1)
    imgs["bg_aod"] = ai.convert("RGB")

    def ring_dot(r, rad, col):
        im, dd = canvas(S)
        x, y = c, c - r
        dd.ellipse([(x - rad) * SS, (y - rad) * SS, (x + rad) * SS, (y + rad) * SS], outline=hexrgb(col) + (255,), width=int(1.6 * SS))
        return down(im, S)
    imgs["hour_aod"] = ring_dot(rh, S * 0.03, "#c08a6a")
    imgs["minute_aod"] = ring_dot(rm, S * 0.02, "#7a9ac8")

    di, dx, size, t, b = digit_font("ot", "Outfit", S * 0.17, wght=280, colour="#fffaf0", to="#ffbf7a")
    da, dax, sa, _, _ = digit_font("oa", "Outfit", S * 0.17, wght=200, colour="#8a8070")
    imgs.update(di)
    imgs.update(da)
    ty = c - (t + b) / 2
    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S),
            time_text("h:mm", 0, ty, S, size, "ot", size),
            text(0, ty + b + S * 0.012, S, 26, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=16, color="#e3c79c", letter_spacing=0.16),
            text(0, ty + t - S * 0.07, S, 24, "%s%%", ["[BATTERY_PERCENT]"], size=14, color="#a08a6a"),
            hands(S, "hour", "minute"), full_image("second", S, SECOND_GLIDE),
        ], "active"),
        group("ambient", S, [
            full_image("bg_aod", S),
            time_text("h:mm", 0, ty, S, sa, "oa", sa),
            hands(S, "hour_aod", "minute_aod"),
        ], "ambient"),
    ])
    prev = imgs["bg"].convert("RGBA")
    for k, a in (("hour", 304), ("minute", 48), ("second", 192)):
        prev.alpha_composite(imgs[k].rotate(-a, resample=Image.BICUBIC))
    return {"images": imgs, "scene": scene, "bitmap_fonts": dx + "\n    " + dax, "preview": prev.convert("RGB")}
