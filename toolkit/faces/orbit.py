"""Orbit: no hands. The time is the sun at the centre; the hour is a ringed gas giant on
the inner orbit, the minute a blue world with clouds outside it, and the seconds a small
white moon gliding round the rim. Every body is lit mostly by the viewer with a soft
bias toward the centre sun (so the gentle terminator always faces the sun as it travels)
and drawn as a complete, crisp sphere with a thin atmospheric rim."""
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


MOON_CRATERS = [(-0.35, -0.3, 0.2, 0.34), (0.38, 0.12, 0.26, 0.3), (-0.1, 0.5, 0.15, 0.26), (0.1, -0.55, 0.14, 0.22), (-0.55, 0.2, 0.12, 0.2)]


def moon_surface(nx, ny, nz):
    v = 0.84 + 0.24 * fbm3(nx * 4, ny * 4, nz * 4, 3, seed=5)
    for cx, cy, cr, dark in MOON_CRATERS:  # a few soft maria and craters, bright rims
        q = math.hypot(nx - cx, ny - cy) / cr
        if q < 1:
            v *= 1 - dark * (1 - q * q)
        elif q < 1.25:
            v *= 1 + 0.08 * (1 - (q - 1) / 0.25)
    return (236 * v, 236 * v, 244 * v)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def orb(radius, surface, atmo, rim=0.5, amb=0.4, halo=0.5, halo_w=0.16, light=(0.0, 0.5, 0.86), k=6):
    """A complete, crisp sphere as an RGBA sprite (sprite frame: y down = toward the watch centre).
    Light is mostly from the viewer with a soft bias toward the centre, so only a gentle
    terminator remains on the far limb; a thin atmosphere hugs the whole limb."""
    R = radius * k
    pad = R * halo_w + 2 * k
    N = int(2 * (R + pad)) + 1
    c = N / 2
    ll = math.sqrt(sum(v * v for v in light))
    L = tuple(v / ll for v in light)
    ac = hexrgb(atmo)
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    px = im.load()
    for y in range(N):
        dy = (y + 0.5 - c) / R
        for x in range(N):
            dx = (x + 0.5 - c) / R
            dd = dx * dx + dy * dy
            d = math.sqrt(dd)
            if d <= 1.0 + 1.0 / R:
                z = math.sqrt(max(0.0, 1 - min(1.0, dd)))
                lam = dx * L[0] + dy * L[1] + z * L[2]
                lit = amb + (1 - amb) * smooth((lam + 0.25) / 1.25) ** 0.7
                r, g, b = surface(dx, dy, z)
                r, g, b = r * lit, g * lit, b * lit
                fr = (1 - z) ** 2.6 * rim * (0.55 + 0.45 * smooth(lam + 0.6))
                r, g, b = r + (ac[0] - r) * fr, g + (ac[1] - g) * fr, b + (ac[2] - b) * fr
                a = max(0.0, min(1.0, (1 - d) * R + 0.5))
                px[x, y] = (int(min(255, r)), int(min(255, g)), int(min(255, b)), int(255 * a))
            elif d < 1 + halo_w:
                t = (1 - (d - 1) / halo_w) ** 2.4 * (0.45 + 0.55 * smooth((dx * L[0] + dy * L[1]) / d + 0.5))
                px[x, y] = ac + (int(255 * halo * t),)
    return im.convert("RGBa").resize((max(1, round(N / k)),) * 2, Image.LANCZOS).convert("RGBA")


def ringed(radius, k=5):
    """Gas giant with a tilted ring: back half of the ring behind the planet, front half over it."""
    planet = orb(radius, giant_surface, "#ffd9a0", rim=0.45, amb=0.36)
    W = int(radius * 5.4) // 2 * 2
    ring = Image.new("RGBA", (W * k, W * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(ring)
    cx = cy = W * k / 2
    sq = 0.3  # ring ellipse squash (viewing angle)
    # (outer, inner, rgba): C ring, B ring, Cassini gap, A ring
    bands = [(2.34, 2.16, (232, 206, 164, 120)), (2.12, 1.78, (246, 226, 188, 235)),
             (1.78, 1.68, (236, 212, 172, 70)), (1.70, 1.42, (222, 190, 144, 190))]
    for ro, ri, col in bands:
        for rr, cc in ((ro, col), (ri, (0, 0, 0, 0))):
            ax, by = rr * radius * k, rr * radius * k * sq
            d.ellipse([cx - ax, cy - by, cx + ax, cy + by], fill=cc)
    back = ring.copy()
    ImageDraw.Draw(back).rectangle([0, cy, W * k, W * k], fill=(0, 0, 0, 0))
    front = ring.copy()
    ImageDraw.Draw(front).rectangle([0, 0, W * k, cy], fill=(0, 0, 0, 0))
    tilt = -18

    def fin(im):
        return im.rotate(tilt, resample=Image.BICUBIC).convert("RGBa").resize((W, W), Image.LANCZOS).convert("RGBA")
    back, front = fin(back), fin(front)
    # the back ring sits in the planet's shadow-side glow; dim it a little so the planet reads in front
    back.putalpha(back.getchannel("A").point(lambda v: int(v * 0.8)))
    out = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    out.alpha_composite(back)
    out.alpha_composite(planet, ((W - planet.width) // 2, (W - planet.height) // 2))
    out.alpha_composite(front)
    return out


def trail(S, r_orbit, gap_px, tail_deg, tail_w, col, peak=150):
    """Fading orbit trail behind a body sitting at 12 (counter-clockwise), starting gap_px behind it."""
    k = SS
    im, d = canvas(S, k)
    c = S / 2
    steps = 60
    off = math.degrees(gap_px / r_orbit)
    box = [(c - r_orbit) * k, (c - r_orbit) * k, (c + r_orbit) * k, (c + r_orbit) * k]
    for i in range(steps):
        a0, a1 = -off - tail_deg * (i + 1) / steps, -off - tail_deg * i / steps
        alpha = int(peak * (1 - i / steps) ** 2.0)
        d.arc(box, a0 - 90, a1 - 90, fill=hexrgb(col) + (alpha,), width=max(1, int(tail_w * k * (1 - i / steps * 0.5))))
    return down(im, S)


def body_hand(S, r_orbit, sprite, gap_px, tail_deg, tail_w, tail_col, peak=150):
    c = S / 2
    out = trail(S, r_orbit, gap_px, tail_deg, tail_w, tail_col, peak)
    out.alpha_composite(place(S, sprite, c, c - r_orbit))
    return out


def dim(im, k):
    """The same artwork with the lights turned down, as a whole object (alpha untouched)."""
    r, g, b, a = im.convert("RGBA").split()
    return Image.merge("RGBA", [v.point(lambda x: int(x * k + 0.5)) for v in (r, g, b)] + [a])


def build(S):
    c = S / 2
    rh, rm, rs = S * 0.32, S * 0.414, S * 0.462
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

    rg, re_, rmn = S * 0.046, S * 0.037, S * 0.02
    imgs["hour"] = body_hand(S, rh, ringed(rg), rg * 2.5, 50, S * 0.009, "#ffab6b", 120)
    imgs["minute"] = body_hand(S, rm, orb(re_, earth_surface, "#8fd2ff", rim=0.6, amb=0.34), re_ + 2, 65, S * 0.007, "#6fc8ff", 110)
    moon = orb(rmn, moon_surface, "#ffffff", rim=0.3, amb=0.45, halo=0.35, halo_w=0.35)
    imgs["second"] = body_hand(S, rs, moon, rmn + 2, 26, S * 0.004, "#ffffff", 90)

    # always-on: the sun's glow and a few stars on black, the two planets as real spheres, each on the soft arc it has travelled
    def night(x, y):
        dx, dy = (x - c) / S, (y - c) / S
        d = math.hypot(dx, dy)
        sun = max(0.0, 1 - d / 0.30) ** 2
        neb = fbm3(dx * 5 + 3, dy * 5, 0.5, 4, seed=31)
        n = max(0.0, neb - 0.47) * max(0.0, 1 - ((d - 0.34) / 0.15) ** 2)
        k = 1 - min(1.0, 9 / max(1e-6, 92 * sun + 40 * n))  # a small floor off the smooth field, so it ends in true black
        k = max(0.0, k) * 1.12
        return ((92 * sun + 46 * n) * k, (47 * sun + 14 * n) * k, (17 * sun + 62 * n) * k)
    ai = field(S, night, dither=0.7).convert("RGBA")
    st, d = canvas(S)
    rnd = random.Random(8)
    for _ in range(26):
        x, y = polar(c, c, rnd.uniform(S * 0.24, S * 0.47), rnd.uniform(0, 360))
        r = rnd.choice([0.7, 0.9, 1.1]) * SS
        d.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=(205, 215, 255, rnd.randint(70, 150)))
    ai.alpha_composite(down(st, S))
    imgs["bg_aod"] = ai.convert("RGB")
    imgs["hour_aod"] = body_hand(S, rh, dim(ringed(rg), 0.78), rg * 2.3, 120, S * 0.012, "#e8955c", 190)
    imgs["minute_aod"] = body_hand(S, rm, dim(orb(re_, earth_surface, "#8fd2ff", rim=0.75, amb=0.4, halo=0.75, halo_w=0.3), 0.85),
                                   re_ + 3, 130, S * 0.01, "#5fb4f0", 185)

    TF, TW, PAD = "SpaceGrotesk", 400, 5  # a touch of extra tracking via glyph padding
    f = font(TF, S * 0.17, wght=TW)
    _, t, _, b = f.getbbox("0123456789")
    di, dx, h = bitmap_font("ot", "0123456789:", f, hexrgb("#fff3dc"), pad=PAD,
                            fill_fn=lambda w, hh: vgrad(w, hh, t, b, "#fff1d2", "#c9c3ff"))
    di = {k: glow(v, S * 0.008, 0.45) for k, v in di.items()}
    da = {k.replace("ot_", "oa_"): dim(v, 0.9) for k, v in di.items()}  # the same digits, a step down
    dax = dx.replace('"ot"', '"oa"').replace('"ot_', '"oa_')
    size = sa = h
    imgs.update(di)
    imgs.update(da)
    ty = c - (t + b) / 2
    date = text(0, ty + b + S * 0.03 - 4, S, 36, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=24, color="#e3c79c", letter_spacing=0.16)
    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S),
            hands(S, "hour", "minute"), full_image("second", S, SECOND_GLIDE),
            time_text("h:mm", 0, ty, S, size, "ot", size),
            date,
            text(0, ty + t - S * 0.105 - 3, S, 33, "%s%%", ["[BATTERY_PERCENT]"], size=22, color="#a08a6a"),
        ], "active"),
        group("ambient", S, [
            full_image("bg_aod", S),
            hands(S, "hour_aod", "minute_aod"),
            time_text("h:mm", 0, ty, S, sa, "oa", sa), date,
        ], "ambient"),
    ])
    prev = imgs["bg"].convert("RGBA")
    for k, a in (("hour", 304), ("minute", 48), ("second", 192)):
        prev.alpha_composite(imgs[k].rotate(-a, resample=Image.BICUBIC))
    return {"images": imgs, "scene": scene, "bitmap_fonts": dx + "\n    " + dax, "preview": prev.convert("RGB")}
