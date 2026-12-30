"""Bloom: a twelve-petal flower that opens through the day. Petal n (12 at the top, then
1, 2 ... clockwise) is open and lit once the hour reaches n, so at 1 o'clock one petal is
open and at 12 the whole flower is in bloom; the petal for the current hour carries a soft
halo. Petals shade from coral through magenta to violet around the dial. A hairline
minute ring traces the rim; the time sits in the heart in soft Fraunces."""
import random

from PIL import ImageFilter

from faces.lib import *

NAME = "Bloom"
CLOCK = "DIGITAL"

DAY = [(0, "#ff8a6b"), (0.45, "#ec4f9b"), (1, "#7d5cff")]
R0, R1, WID = 0.205, 0.43, 0.135  # petal base radius, tip radius, max width (x S)


def petal_points(S, n, r0, r1, wid, steps=60):
    """Almond petal for hour n, in canvas coords (x SS), base at r0, tip at r1."""
    c = S / 2
    a = math.radians(n * 30 - 90)
    ux, uy = math.cos(a), math.sin(a)
    px_, py_ = -uy, ux
    L = (r1 - r0) * S
    left, right = [], []
    for i in range(steps + 1):
        u = i / steps
        w = wid * S / 2 * (math.sin(math.pi * u) ** 0.75) * (1 - 0.25 * u)
        d = r0 * S + L * u
        bx, by = c + ux * d, c + uy * d
        left.append(((bx + px_ * w) * SS, (by + py_ * w) * SS))
        right.append(((bx - px_ * w) * SS, (by - py_ * w) * SS))
    return left + right[::-1]


def crop(im):
    bb = im.getchannel("A").getbbox()
    return im.crop(bb), bb


def low_petal(S, n, colour, peak, power):
    """Always-on petal: soft light toward the tip, folded along the midrib, lit from the upper left,
    falling continuously to black at the base. Returns a full-canvas RGBA."""
    c = S / 2
    m = Image.new("L", (S * SS, S * SS), 0)
    ImageDraw.Draw(m).polygon(petal_points(S, n % 12, R0, R1, WID), fill=255)
    m = m.resize((S, S), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.1))
    a = math.radians(n * 30 - 90)
    ux, uy = math.cos(a), math.sin(a)
    lum = 0.299 * colour[0] + 0.587 * colour[1] + 0.114 * colour[2]
    rnd = random.Random(n)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    px, mp = im.load(), m.load()
    x0, y0, x1, y1 = m.getbbox()
    for y in range(y0, y1):
        for x in range(x0, x1):
            if not mp[x, y]:
                continue
            dx, dy = x + 0.5 - c, y + 0.5 - c
            u = max(0.0, min(1.0, ((dx * ux + dy * uy) / S - R0) / (R1 - R0)))
            across = (-dx * uy + dy * ux) / (WID * S / 2)
            side = max(-1.0, min(1.0, across * (uy - ux) * 0.707))  # > 0 on the half facing the upper left
            fold = 1 - 0.14 * math.exp(-(across / 0.16) ** 2)
            v = peak * u ** power * (0.78 + 0.34 * side) * fold * mp[x, y] / 255 - 3
            al = v * 255 / lum + rnd.random() - 0.5
            if v > 0 and al >= 1:
                px[x, y] = colour + (min(255, int(al)),)
    return im


def build(S):
    c = S / 2
    imgs = {}
    # radial lightness: dark at the petal base, bright toward the tip
    tmask = Image.new("L", (S, S))
    tp = tmask.load()
    for y in range(S):
        for x in range(S):
            r = math.hypot(x + 0.5 - c, y + 0.5 - c) / S
            u = max(0.0, min(1.0, (r - R0) / (R1 - R0)))
            tp[x, y] = int(255 * u ** 0.8)

    bg = radial(S, [(0, "#1a0d1f"), (0.42, "#0b060f"), (1, "#000000")], radius=S * 0.55).convert("RGBA")
    deco, d = canvas(S)
    for n in range(12):  # inner mandala: small petals between the big ones
        pts = petal_points(S, n + 0.5, R0 - 0.035, R0 + 0.075, 0.05, 30)
        d.polygon(pts, outline=(255, 170, 200, 70), width=int(1 * SS))
    for n in range(12):  # closed petals: fine outlines
        d.polygon(petal_points(S, n, R0, R1, WID), outline=(230, 160, 220, 70), width=int(1.2 * SS))
    for n in range(12):
        x, y = polar(c, c, S * (R1 + 0.018), n * 30)
        r = 1.6 * SS
        d.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=(255, 200, 220, 120))
    d.ellipse([(c - S * 0.19) * SS, (c - S * 0.19) * SS, (c + S * 0.19) * SS, (c + S * 0.19) * SS], outline=(255, 180, 210, 40), width=int(1 * SS))
    rr = S * 0.465  # minute ring track
    d.ellipse([(c - rr) * SS, (c - rr) * SS, (c + rr) * SS, (c + rr) * SS], outline=(200, 140, 220, 38), width=int(S * 0.008 * SS))
    bg.alpha_composite(down(deco, S))
    imgs["bg"] = bg.convert("RGB")

    lit_parts, halo_parts = [], []
    prev = bg.copy()
    for n in range(1, 13):
        base = ramp(DAY, (n - 1) / 11)
        dark = tuple(int(v * 0.5) for v in base)
        light = tuple(int(lerp(v, 255, 0.28)) for v in base)
        m, md = Image.new("L", (S * SS, S * SS), 0), None
        md = ImageDraw.Draw(m)
        md.polygon(petal_points(S, n % 12, R0, R1, WID), fill=255)
        m = m.resize((S, S), Image.LANCZOS)
        col = Image.composite(Image.new("RGB", (S, S), light), Image.new("RGB", (S, S), dark), tmask)
        pet = tint(m, col)
        vein, vd = canvas(S)  # a fine central vein and a bright rim
        x0, y0 = polar(c, c, S * (R0 + 0.03), n * 30)
        x1, y1 = polar(c, c, S * (R1 - 0.04), n * 30)
        vd.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(255, 235, 240, 90), width=int(1 * SS))
        vd.polygon(petal_points(S, n % 12, R0, R1, WID), outline=light + (170,), width=int(1 * SS))
        pet.alpha_composite(down(vein, S))
        spr, bb = crop(pet)
        imgs[f"p{n}"] = spr
        lit_parts.append(part_image(f"p{n}", bb[0], bb[1], spr.width, spr.height,
                                    inner=f'<Transform target="alpha" value="[HOUR_1_12] &gt;= {n} ? 255 : 0"/>'))
        hal = glow(pet, S * 0.025, 1.0)
        hal.alpha_composite(Image.new("RGBA", (S, S), (0, 0, 0, 0)))
        blur = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        blur.alpha_composite(hal)
        a = blur.getchannel("A").point(lambda v: int(v * 0.55))
        blur.putalpha(a)
        hspr, hb = crop(blur)
        imgs[f"h{n}"] = hspr
        halo_parts.append(part_image(f"h{n}", hb[0], hb[1], hspr.width, hspr.height,
                                     inner=f'<Transform target="alpha" value="[HOUR_1_12] == {n} ? 255 : 0"/>'))
        if n <= 10:
            if n == 10:
                prev.alpha_composite(blur)
            prev.alpha_composite(pet)

    closed, low_parts = Image.new("RGBA", (S, S), (0, 0, 0, 0)), []
    for n in range(1, 13):
        base = tuple(int(v) for v in ramp(DAY, (n - 1) / 11))
        closed.alpha_composite(low_petal(S, n, base, 40, 1.4))  # the whole flower stays, barely
        for key, peak, alpha in ((f"a{n}", 90, f"[HOUR_1_12] &gt; {n} ? 255 : 0"), (f"n{n}", 138, f"[HOUR_1_12] == {n} ? 255 : 0")):
            spr, bb = crop(low_petal(S, n, base, peak, 2.4))
            imgs[key] = spr
            low_parts.append(part_image(key, bb[0], bb[1], spr.width, spr.height, inner=f'<Transform target="alpha" value="{alpha}"/>'))
    imgs["aod"] = closed

    di, dx, size, t, b = digit_font("bt", "Fraunces", S * 0.15, wght=320, colour="#fff4ee", to="#ffc2d6", opsz=72, soft=100)
    da, dax, sa, _, _ = digit_font("ba", "Fraunces", S * 0.15, wght=320, colour="#d6ccc9", to="#c59aab", opsz=72, soft=100)
    imgs.update(di)
    imgs.update(da)
    ty = c - (t + b) / 2 - S * 0.03
    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S), *halo_parts, *lit_parts,
            arc(S, c, c, S * 0.465, S * 0.008, 0, "[MINUTE] * 6 + [SECOND] * 0.1", gradient=["#ff8a6b", "#ec4f9b", "#7d5cff", "#ffb3c8"]),
            time_text("h:mm", 0, ty, S, size, "bt", size),
            text(0, ty + b + S * 0.004, S, 30, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=20, color="#e7a9c6", letter_spacing=0.16),
        ], "active"),
        group("ambient", S, [
            full_image("aod", S), *low_parts,
            time_text("h:mm", 0, ty, S, sa, "ba", sa),
            text(0, ty + b + S * 0.004, S, 30, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=20, color="#9a7288"),
        ], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "bitmap_fonts": dx + "\n    " + dax, "preview": prev.convert("RGB")}
