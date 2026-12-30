"""Aurora: northern lights over a dark ridge of mountains and pines. Three translucent
curtains hang at different depths; tilt your wrist and they drift at different speeds,
so the sky has parallax. A large, thin time floats in the upper sky."""
import random
from faces.lib import *

NAME = "Aurora"
CLOCK = "DIGITAL"

TILT = "clamp([ACCELEROMETER_ANGLE_X], -40, 40)"
PITCH = "clamp([ACCELEROMETER_ANGLE_Y], -40, 40)"
CURTAIN = [(0, "#5dffb4"), (0.35, "#2fe0c4"), (0.7, "#3a8cff"), (1, "#8a5cff")]


def curtain(S, W, base, amp, height, freq, phase, seed, peak, hue_shift=0.0):
    """One aurora curtain on a W x S canvas: a wavy lower hem, bright vertical streaks
    that fade upward, coloured green at the hem through teal to violet at the top."""
    k = 1
    im = Image.new("RGBA", (W, S), (0, 0, 0, 0))
    px = im.load()
    cols = []
    for x in range(W):
        u = x / W
        hem = base + amp * math.sin(u * math.pi * freq + phase) + amp * 0.4 * math.sin(u * math.pi * freq * 2.7 + phase * 1.9)
        streak = 0.6 * fbm3(u * 55 + seed, 0.3, 0.7, 3, seed=seed) + 0.4 * fbm3(u * 140 + seed, 0.9, 0.1, 2, seed=seed + 3)
        streak = max(0.0, (streak - 0.3) / 0.6) ** 1.8
        body = fbm3(u * 4 + seed * 0.1, 1.7, 0.2, 3, seed=seed + 5)
        h = height * (0.55 + 0.9 * body)
        env = max(0.0, min(1.0, math.sin(u * math.pi) * 1.6))  # fade at the canvas ends
        cols.append((hem, h, min(1.0, (0.18 + 1.1 * streak) * (0.45 + 0.75 * body)) * env))
    for x in range(W):
        hem, h, inten = cols[x]
        if inten <= 0.01:
            continue
        y0 = max(0, int(hem - h - 2))
        y1 = min(S, int(hem + S * 0.03))
        for y in range(y0, y1):
            if y <= hem:
                v = (hem - y) / h  # 0 at hem, 1 at top
                if v > 1:
                    continue
                a = (1 - v) ** 1.15 * (0.6 + 0.4 * max(0.0, 1 - (hem - y) / (S * 0.02)) * 1.6)
            else:
                a = max(0.0, 1 - (y - hem) / (S * 0.03)) ** 2 * 0.5  # soft glow under the hem
                v = 0
            r, g, b = ramp(CURTAIN, min(1.0, v * 1.5 + hue_shift))
            px[x, y] = (int(r), int(g), int(b), int(min(255, peak * a * inten)))
    return glow(im.filter(ImageFilter.GaussianBlur(0.5)), S * 0.012, 0.55)


def ridge_pts(S, base, amp, seed, step=1):
    pts = []
    for x in range(0, S + 1, step):
        u = x / S
        y = base - amp * (fbm3(u * 3.2, 0.5, seed, 5, seed=seed) - 0.3) * 2.2
        pts.append((x, y))
    return pts


def night(S, pad, land, pines):
    """Always-on: one soft curtain hanging just below the time and a fainter one behind it, built from smooth
    fields, then the mountains as a pure black silhouette against a low green glow."""
    k = S / 438
    W, c = S + 2 * pad, S / 2
    far = [y for _, y in ridge_pts(S, S * 0.74, S * 0.07, 2)]
    cols = []
    for x in range(S):
        u = (x + pad) / W
        hems = []
        # hem height, sway, waves, phase, ray length, strength, noise seed
        for base, amp, freq, phase, length, peak, seed in ((0.61, 0.045, 1.6, 2.4, 50, 1.0, 9), (0.53, 0.035, 2.2, 0.6, 46, 0.42, 3)):
            hem = S * base + S * amp * math.sin(u * math.pi * freq + phase)
            ray = fbm3(u * 26 + seed, 0.3, 0.7, 2, seed=seed)
            ray = max(0.0, min(1.0, (ray - 0.28) * 2.2))
            body = fbm3(u * 4 + seed * 0.1, 1.7, 0.2, 2, seed=seed + 5)
            hems.append((hem, length * k * (0.5 + 1.1 * ray), peak * (0.42 + 0.62 * ray) * (0.6 + 0.8 * body)))
        cols.append(hems)
    rnd = random.Random(5)
    out = Image.new("RGB", (S, S))
    px = out.load()
    for x in range(S):
        calm_x = ((x - c) / (S * 0.37)) ** 4
        # curtain and glow die away together towards the round edge
        side = max(0.0, min(1.0, min(x - 28 * k, S - 28 * k - x) / (125 * k)))
        side = side * side * (3 - 2 * side)
        for y in range(S):
            v = 0.0
            for hem, length, peak in cols[x]:
                d = hem - y  # above the hem: long soft rays; below it: a short soft skirt
                v += peak * (math.exp(-(d / length) ** 1.4) if d > 0 else math.exp(-(d / (24 * k)) ** 2))
            v = min(1.0, v) ** 1.75 * (1 - 0.6 * math.exp(-calm_x - ((y - S * 0.43) / (58 * k)) ** 4))
            d = far[x] - y
            glow_v = math.exp(-(max(0.0, d) / (36 * k)) ** 1.6)  # lies on the ridge line, no upper edge
            r = 17 * v + 8 * glow_v
            g = 87 * v + 50 * glow_v
            b = 63 * v + 41 * glow_v
            t = max(0.0, min(1.0, (math.hypot(x + 0.5 - c, y + 0.5 - c) - 150 * k) / (66 * k)))
            f = (1 - t * t * (3 - 2 * t)) * side
            # a pedestal subtracted from the smooth field, not a cut: the light reaches zero with no outline
            lum = g * f
            if lum > 10:
                q = f * (lum - 10) * 255 / 245 / lum
                n = rnd.random() - 0.5
                px[x, y] = (max(0, round(r * q + n)), max(0, round(g * q + n)), max(0, round(b * q + n)))
    out = out.filter(ImageFilter.GaussianBlur(4))  # no step in the glow is left for the eye to find
    # the black skyline: the ranges, with the tips of the pines standing just proud of the far ridge
    spikes = Image.new("L", (S, S))
    spikes.paste(pines, (0, -round(30 * k)))
    out.paste((0, 0, 0), (0, 0), ImageChops.lighter(land.getchannel("A"), spikes))
    return out


def build(S):
    c = S / 2
    imgs = {}
    pad = int(S * 0.16)
    W = S + 2 * pad
    sky = linear(S, [(0, "#01020a"), (0.45, "#040c1e"), (0.72, "#082a32"), (1, "#0b3a3a")], angle_deg=180, dither=1.6).convert("RGBA")
    st, d = canvas(S)
    rnd = random.Random(12)
    for _ in range(150):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S * 0.7)
        r = rnd.choice([0.45, 0.6, 0.8, 1.05]) * SS
        d.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=(220, 235, 255, rnd.randint(40, 170)))
    sky.alpha_composite(down(st, S))
    imgs["bg"] = sky.convert("RGB")

    imgs["far"] = curtain(S, W, S * 0.48, S * 0.05, S * 0.3, 2.2, 0.6, 3, 200, hue_shift=0.15)
    imgs["mid"] = curtain(S, W, S * 0.58, S * 0.07, S * 0.4, 1.6, 2.4, 9, 255)
    imgs["near"] = curtain(S, W, S * 0.67, S * 0.05, S * 0.28, 2.8, 4.1, 17, 190, hue_shift=0.05)

    # land: far blue range, near black ridge with pines; transparent above
    land = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    for base, amp, seed, top, bot, tree in ((0.74, 0.07, 2, "#0b1a26", "#060d14", False), (0.82, 0.05, 7, "#03070b", "#010204", True)):
        pts = ridge_pts(S, S * base, S * amp, seed)
        k = 4
        m = Image.new("L", (S * k, S * k), 0)
        md = ImageDraw.Draw(m)
        md.polygon([(x * k, y * k) for x, y in pts] + [(S * k, S * k), (0, S * k)], fill=255)
        if tree:
            rt = random.Random(seed)
            x = 0.0
            while x < S:
                y = pts[min(len(pts) - 1, int(x))][1]
                h = rt.uniform(0.025, 0.06) * S
                w = h * rt.uniform(0.32, 0.42)
                for tier in range(3):  # three-tier pine
                    ty_ = y - h * tier * 0.28
                    md.polygon([((x - w * (1 - tier * 0.25)) * k, (ty_ + 1) * k), ((x + w * (1 - tier * 0.25)) * k, (ty_ + 1) * k),
                                (x * k, (ty_ - h * 0.5) * k)], fill=255)
                x += rt.uniform(w * 1.3, w * 4.5)
        m = m.resize((S, S), Image.LANCZOS)
        if tree:
            pines = m
        shade = linear(S, [(0, top), (1, bot)], angle_deg=180, dither=0.8)
        land.alpha_composite(tint(m, shade))
    # thin rim light where the aurora catches the far range
    rim, d = canvas(S)
    d.line([(x * SS, y * SS) for x, y in ridge_pts(S, S * 0.74, S * 0.07, 2)], fill=(90, 230, 190, 70), width=SS)
    land.alpha_composite(down(rim, S))
    imgs["land"] = land

    imgs["bg_aod"] = night(S, pad, land, pines)

    di, dx, size, t, b = digit_font("au", "Outfit", S * 0.31, wght=300, colour="#f4fffb", to="#9fe6ff")
    # always-on: the same glyphs and weight, only dimmer
    da, dax, sa, _, _ = digit_font("aa", "Outfit", S * 0.31, wght=300, colour="#aebfbb", to="#718f9c")
    imgs.update(di)
    imgs.update(da)
    ty = S * 0.43 - (t + b) / 2       # low enough that 20:00 stays inside the round edge

    def layer(name, res, kx, ky):
        return (f'<Group name="{name}" x="{-pad}" y="0" width="{W}" height="{S}">'
                f'<Gyro x="{xml_escape(f"{kx} * {TILT}")}" y="{xml_escape(f"{ky} * {PITCH}")}"/>'
                f'{part_image(res, 0, 0, W, S)}</Group>')

    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S),
            layer("far", "far", 0.3, 0.1), layer("mid", "mid", 0.6, 0.2), layer("near", "near", 1.0, 0.3),
            full_image("land", S),
            text(0, ty + t - S * 0.12, S, 36, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=24, color="#a8e8dc", letter_spacing=0.2),
            time_text("h:mm", 0, ty, S, size, "au", size),
            text(0, S * 0.765, S, 34, "%s%%", ["[BATTERY_PERCENT]"], size=23, color="#8fd3c4", weight="MEDIUM"),
        ], "active"),
        group("ambient", S, [
            full_image("bg_aod", S),
            text(0, ty + t - S * 0.12, S, 36, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=24, color="#5f8a82", letter_spacing=0.2),
            time_text("h:mm", 0, ty, S, sa, "aa", sa),
        ], "ambient"),
    ])
    prev = imgs["bg"].convert("RGBA")
    for k in ("far", "mid", "near"):
        prev.alpha_composite(imgs[k].crop((pad, 0, pad + S, S)))
    prev.alpha_composite(land)
    return {"images": imgs, "scene": scene, "bitmap_fonts": dx + "\n    " + dax, "preview": prev.convert("RGB")}
