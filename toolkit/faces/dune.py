"""Dune: dusk over layered sand ridges, a low sun on the horizon, and slender
ivory hands. Warm, painterly, quiet."""
import random
from faces.lib import *
from faces.guilloche import night_hand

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


def night_landscape(S, sun=(0.62, 0.6), dots=True, level=1.0):
    """Always-on: the same four ridges under a low moon from the upper left. Only a crest is crisp: each slope fades
    softly to black before it reaches the next dune, the light rests on the two middle ridges, and the whole
    land dissolves into black well inside the screen edge."""
    k = S / 438
    bands = [  # as in landscape(), then: moonlight colour on the slope
        (0.6, 0.03, 0.4, 2.2, (112, 76, 86)),
        (0.68, 0.035, 2.1, 1.7, (156, 112, 124)),
        (0.77, 0.04, 4.0, 1.4, (132, 102, 130)),
        (0.87, 0.045, 1.2, 1.1, (40, 32, 48)),
    ]
    lines = [[y for _, y in ridge(S, S * base, S * amp, ph, fr, k=1)] for base, amp, ph, fr, _ in bands]
    crests = []
    for n, (ys, (*_, col)) in enumerate(zip(lines, bands)):
        slope = [ys[min(S, x + 6)] - ys[max(0, x - 6)] for x in range(S + 1)]
        top = max(map(abs, slope)) or 1
        light = [0.12 + 0.88 / (1 + math.exp(max(-30.0, min(30.0, 5 * v / top + 0.2)))) for v in slope]  # rising slopes face the moon
        # the light has died out by the time the next crest is reached
        reach = [max(16 * k, lines[n + 1][x] - ys[x]) if n < 3 else 30 * k for x in range(S + 1)]
        crests.append((ys, light, col, reach))
    rnd = random.Random(8)
    out = Image.new("RGB", (S, S))
    px = out.load()
    c = S / 2
    sx = S * sun[0]
    for x in range(S):
        horizon = lines[0][x]
        warm = math.exp(-((x - sx) / (100 * k)) ** 2)
        for y in range(S):
            r = g = b = 0.0
            if y < horizon + 1:
                a = warm * math.exp(-max(0.0, horizon - y) / (12 * k))
                r, g, b = 104 * a, 48 * a, 38 * a
            for ys, light, col, reach in crests:
                d = y - ys[x]
                if d <= -0.5:
                    continue
                cov = min(1.0, d + 0.5)
                d = max(0.0, d)
                # the spine leaves the crest and curves away as it runs down the slip face
                u = max(0.0, min(float(S), x - d * 1.6))
                i = min(S - 1, int(u))
                lt = light[i] + (light[i + 1] - light[i]) * (u - i)
                v = lt * max(0.0, 1 - d / reach[x]) ** 1.5
                r, g, b = (r + (col[0] * v - r) * cov, g + (col[1] * v - g) * cov, b + (col[2] * v - b) * cov)
            t = max(0.0, min(1.0, (math.hypot(x + 0.5 - c, y + 0.5 - c) - 134 * k) / (80 * k)))
            f = level * (1 - t * t * (3 - 2 * t))
            n = rnd.random() - 0.5
            r, g, b = r * f + n, g * f + n, b * f + n
            if max(r, g, b) >= 8:
                px[x, y] = (max(0, round(r)), max(0, round(g)), max(0, round(b)))
    if dots:  # the four quarters only, all equally bright
        out = out.convert("RGBA")
        dl, d = canvas(S)
        for i in range(0, 12, 3):
            x, y = polar(c, c, S * 0.455, i * 30)
            r = 3.2 * SS
            d.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=(150, 126, 112, 255))
        out.alpha_composite(down(dl, S))
    return out.convert("RGB")


def metal(S, hand):
    """Warm champagne facets on a solid hand: lit left of the spine, shaded right of it, same silhouette."""
    a = hand.getchannel("A")
    face = Image.new("RGB", (S, S), (236, 208, 176))
    ImageDraw.Draw(face).rectangle([S // 2, 0, S, S], fill=(178, 146, 120))
    face = face.convert("RGBA")
    face.putalpha(a)
    return face


def build(S):
    imgs = {}
    imgs["bg"], _ = landscape(S)
    imgs["bg_aod"] = night_landscape(S)

    sh = lambda img: glow(img, 3, 0.9)  # soft shadowless lift: hands read over bright sky and dark sand
    imgs["hour"] = sh(hand_image(S, S * 0.25, S * 0.04, S * 0.03, "#fff3e6", tip="#ffb27a", tip_len=0.4))
    imgs["minute"] = sh(hand_image(S, S * 0.4, S * 0.05, S * 0.02, "#fff3e6", tip="#ffb27a", tip_len=0.35))
    # always-on: the lit hands' own shapes in warm metal, dimmed
    hour = hand_image(S, S * 0.25, S * 0.04, S * 0.03, "#ffffff")
    minute = hand_image(S, S * 0.4, S * 0.05, S * 0.02, "#ffffff")
    imgs["hour_aod"] = night_hand(metal(S, hour), lo=130, hi=196, halo=170)
    imgs["minute_aod"] = night_hand(metal(S, minute), lo=130, hi=196, halo=170)
    cap = hand_image(S, 0, 0, 0.1, "#000000", pin=(S * 0.016, "#c89470"))
    imgs["minute_aod"].alpha_composite(cap)

    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S),
            text(0, S * 0.2 - 6, S, 36, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=24, color="#ffd8c2", letter_spacing=0.18),
            hands(S, "hour", "minute"), vector_second(S, S * 0.42, S * 0.1, 2.4, "#ff9a5c", pin=S * 0.016),
        ], "active"),
        group("ambient", S, [
            full_image("bg_aod", S),
            text(0, S * 0.2 - 6, S, 36, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=24, color="#8c7268", letter_spacing=0.18),
            hands(S, "hour_aod", "minute_aod"),
        ], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "preview": imgs["bg"]}
