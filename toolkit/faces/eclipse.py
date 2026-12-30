"""Eclipse: totality. A black moon covers the sun and a pearly corona streams out
around it. The minute is the diamond-ring flare on the moon's edge, travelling round with
the minutes; the hour is a single long warm streamer. A small serif time rests inside
the moon."""
import random
from faces.lib import *

NAME = "Eclipse"
CLOCK = "ANALOG"

def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


CORONA = [(0, "#fffaf0"), (0.08, "#ffe9c4"), (0.25, "#f2b880"), (0.55, "#9a4f5a"), (1, "#000000")]


def dim(im, k):
    """The same artwork with the lights turned down, as a whole object (alpha untouched)."""
    r, g, b, a = im.convert("RGBA").split()
    return Image.merge("RGBA", [v.point(lambda x: int(x * k + 0.5)) for v in (r, g, b)] + [a])


def build(S):
    c = S / 2
    R = S * 0.225  # moon radius
    imgs = {}

    rnd = random.Random(21)
    def ring_noise(i, k, z, octaves, seed):  # sampled round a circle, so 0 and 360 degrees meet seamlessly
        a = i / 720 * 2 * math.pi
        return fbm3(math.cos(a) * k + 5, math.sin(a) * k + 5, z, octaves, seed=seed)
    table = [ring_noise(i, 2.6, 0.2, 4, 4) for i in range(721)]  # streamer strength by angle
    fine = [ring_noise(i, 6.5, 0.6, 2, 9) for i in range(721)]

    def corona(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy)
        if r < R - 1:
            g = 4 + 6 * (1 - r / R)  # faint earthshine on the moon
            return g * 0.9, g * 0.95, g * 1.15
        a = (math.degrees(math.atan2(dy, dx)) + 90) % 360
        i = int(a * 2)
        st = table[i]
        streamer = max(0.0, st - 0.42) * 3.2
        # streamers stretch along the solar equator (roughly 3 and 9 o'clock)
        eq = 0.55 + 0.45 * abs(math.sin(math.radians(a)))
        w = S * (0.03 + 0.11 * streamer * eq + 0.025 * fine[i])
        t = (r - R) / w
        v = math.exp(-t) * (0.85 + 0.3 * fine[i])
        inner = math.exp(-(r - R) / (S * 0.012))  # bright inner ring
        v = min(1.0, v * 0.9 + inner * 0.8)
        col = ramp(CORONA, 1 - v)
        return col[0] * v ** 0.6, col[1] * v ** 0.6, col[2] * v ** 0.6
    bg = field(S, corona, dither=1.4).convert("RGBA")

    lay, d = canvas(S)
    for _ in range(90):  # faint stars visible during totality
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        if math.hypot(x - c, y - c) < S * 0.36:
            continue
        rr = rnd.choice([0.45, 0.6, 0.8]) * SS
        d.ellipse([x * SS - rr, y * SS - rr, x * SS + rr, y * SS + rr], fill=(220, 225, 255, rnd.randint(40, 140)))
    for i in range(12):
        x0, y0 = polar(c, c, S * 0.475, i * 30)
        x1, y1 = polar(c, c, S * (0.44 if i % 3 == 0 else 0.455), i * 30)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(255, 226, 190, 150 if i % 3 == 0 else 80), width=int((1.6 if i % 3 == 0 else 1.1) * SS))
    # prominences: small rose flames at the limb
    for a in (38, 112, 205, 300):
        for j in range(3):
            pa = a + rnd.uniform(-3, 3)
            x, y = polar(c, c, R + S * (0.003 + j * 0.004), pa)
            rr = S * (0.007 - j * 0.0018) * SS
            d.ellipse([x * SS - rr, y * SS - rr, x * SS + rr, y * SS + rr], fill=(255, 90, 120, 170 - j * 40))
    bg.alpha_composite(down(lay, S))
    # the moon itself, crisp and dark over everything
    moon, d = canvas(S)
    d.ellipse([(c - R) * SS, (c - R) * SS, (c + R) * SS, (c + R) * SS], fill=(3, 3, 6, 255))
    bg.alpha_composite(down(moon, S))
    imgs["bg"] = bg.convert("RGB")

    # minute: diamond-ring flare on the limb at 12
    fl, d = canvas(S)
    fx, fy = c, c - R
    rr = S * 0.017
    d.ellipse([(fx - rr) * SS, (fy - rr) * SS, (fx + rr) * SS, (fy + rr) * SS], fill=(255, 255, 255, 255))
    for ang, ln, wd in ((0, 0.13, 1.8), (90, 0.1, 1.6), (45, 0.05, 1.1), (135, 0.05, 1.1)):  # starburst spikes
        for sgn in (1, -1):
            x1, y1 = fx + math.cos(math.radians(ang)) * S * ln * sgn, fy + math.sin(math.radians(ang)) * S * ln * sgn
            d.line([fx * SS, fy * SS, x1 * SS, y1 * SS], fill=(255, 250, 235, 210), width=int(wd * SS))
    flare = down(fl, S)
    keep = Image.new("L", (S * SS, S * SS), 255)  # the moon hides most of the inward spike, clear of the time
    ImageDraw.Draw(keep).ellipse([(c - R + S * 0.032) * SS, (c - R + S * 0.032) * SS, (c + R - S * 0.032) * SS, (c + R - S * 0.032) * SS], fill=0)
    flare.putalpha(ImageChops.multiply(flare.getchannel("A"), keep.resize((S, S), Image.LANCZOS)))
    flare = glow(glow(flare, S * 0.006, 1.4), S * 0.02, 1.0)
    halo, d = canvas(S)
    hr = S * 0.06
    d.ellipse([(fx - hr) * SS, (fy - hr) * SS, (fx + hr) * SS, (fy + hr) * SS], fill=(255, 232, 190, 200))
    halo = down(halo, S).filter(ImageFilter.GaussianBlur(S * 0.03))
    # the moon still covers the inner half of the bloom; the bead and spikes sit on top
    m = Image.new("L", (S * SS, S * SS), 255)
    ImageDraw.Draw(m).ellipse([(c - R + 1.5) * SS, (c - R + 1.5) * SS, (c + R - 1.5) * SS, (c + R - 1.5) * SS], fill=0)
    m = m.resize((S, S), Image.LANCZOS)
    halo.putalpha(ImageChops.multiply(halo.getchannel("A"), m))
    imgs["minute"] = over(halo, flare)

    # hour: one long warm streamer from the limb outward
    hl, d = canvas(S)
    steps = 60
    for i in range(steps):
        u0, u1 = i / steps, (i + 1) / steps
        r0, r1 = R + S * 0.01 + u0 * S * 0.2, R + S * 0.01 + u1 * S * 0.2
        wd = (S * 0.018) * (1 - u0 * 0.8)
        a = int(235 * (1 - u0) ** 0.8)
        d.line([c * SS, (c - r0) * SS, c * SS, (c - r1) * SS], fill=(255, 200, 140, a), width=max(1, int(wd * SS)))
    imgs["hour"] = glow(down(hl, S), S * 0.008, 0.8)

    # always-on: the corona itself, turned down: irregular, brighter toward the upper left, fading smoothly to black
    def night(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy)
        if r < R - 1:
            return 0, 0, 0
        a = (math.degrees(math.atan2(dy, dx)) + 90) % 360
        i = int(a * 2)
        streamer = max(0.0, table[i] - 0.42) * 3.2
        eq = 0.55 + 0.45 * abs(math.sin(math.radians(a)))
        lamp = 0.68 + 0.32 * math.cos(math.radians(a - 315))
        out = max(0.0, r - R)
        w = S * (0.028 + 0.11 * streamer * eq + 0.04 * fine[i])
        v = math.exp(-out / w) * (0.45 + 0.8 * fine[i]) + 0.45 * math.exp(-out / (S * 0.02)) * (0.3 + fine[i])
        v = min(1.0, max(0.0, v * lamp - 0.035) / 0.965) * smooth((r - R + 1) / 7)
        col = ramp(CORONA, 1 - v * 0.86)
        k = 0.94 * v ** 0.53
        return col[0] * k, col[1] * k, col[2] * k
    ai = field(S, night, dither=0.8).convert("RGBA")
    lay, d = canvas(S)
    for i in range(0, 12, 3):
        x0, y0 = polar(c, c, S * 0.475, i * 30)
        x1, y1 = polar(c, c, S * 0.44, i * 30)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(150, 130, 108, 255), width=int(1.6 * SS))
    ai.alpha_composite(down(lay, S))
    imgs["bg_aod"] = ai.convert("RGB")
    imgs["minute_aod"] = dim(imgs["minute"], 0.82)
    imgs["hour_aod"] = dim(imgs["hour"], 0.9)

    di, dx, size, t, b = digit_font("ec", "Fraunces", S * 0.14, wght=300, colour="#f6e9d6", to="#d9a878", opsz=72, soft=40)
    da = {k.replace("ec_", "ea_"): dim(v, 0.9) for k, v in di.items()}  # the same digits, a step down
    dax = dx.replace('"ec"', '"ea"').replace('"ec_', '"ea_')
    sa = size
    imgs.update(di)
    imgs.update(da)
    ty = c - (t + b) / 2 - S * 0.03
    date = text(0, ty + b + S * 0.006, S, 30, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=20, color="#a8927a", letter_spacing=0.2)
    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S),
            hands(S, "hour", None),
            rotating("minute", S, "([MINUTE] + [SECOND] / 60) * 6"),
            time_text("h:mm", 0, ty, S, size, "ec", size),
            date,
        ], "active"),
        group("ambient", S, [
            full_image("bg_aod", S),
            hands(S, "hour_aod", None),
            rotating("minute_aod", S, "[MINUTE] * 6"),
            time_text("h:mm", 0, ty, S, sa, "ea", sa), date,
        ], "ambient"),
    ])
    prev = imgs["bg"].convert("RGBA")
    prev.alpha_composite(imgs["hour"].rotate(-304, resample=Image.BICUBIC))
    prev.alpha_composite(imgs["minute"].rotate(-48, resample=Image.BICUBIC))
    return {"images": imgs, "scene": scene, "bitmap_fonts": dx + "\n    " + dax, "preview": prev.convert("RGB")}
