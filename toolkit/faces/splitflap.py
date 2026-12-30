"""Splitflap: a mechanical flap clock set into a round, black-anodised machined case. Four big flaps
(hours over minutes) carry warm-white grotesque numerals, each with its hairline split, hinge pins and
a curved sheen: lit above the fold, shaded below. A small flap pair shows weekday and day. In the last
half second of every minute a fold shadow drops across the minute flaps. Colourways (Black, Graphite,
Bone) tint the face plate and the flaps. Always-on is the same clock in the dark: cream figures on
shadowed flaps, lamp light on their upper-left edges, the split and the spindles."""
from faces.lib import *

NAME = "Splitflap"
CLOCK = "DIGITAL"

# face plate, flaps, the lamp light they catch on always-on
THEMES = [
    ("Black", ["#242427", "#36363b", "#e4e2e0"]),
    ("Graphite", ["#6a6e75", "#3a3d44", "#b4c8ee"]),
    ("Bone", ["#e6dfcc", "#33312d", "#ffdca0"]),
]
INK = "#f3ead6"
LIGHT = math.radians(-135)


def _layout(S):
    s = S / 438
    fw, fh, gx, gy = round(112 * s), round(122 * s), round(6 * s), round(8 * s)
    c = S / 2
    x0 = round(c - fw - gx / 2)
    hy = round(56 * s)
    flaps = [(x0 + i * (fw + gx), hy + j * (fh + gy), fw, fh) for j in range(2) for i in range(2)]
    dh = round(36 * s)
    dy = hy + 2 * fh + gy + round(12 * s)
    w1, w2, g = round(78 * s), round(50 * s), round(6 * s)
    dx = round(c - (w1 + w2 + g) / 2)
    date = [(dx, dy, w1, dh), (dx + w1 + g, dy, w2, dh)]
    return flaps, date


def _rr(size, box, r, k=4):
    """Anti-aliased rounded-rectangle mask."""
    m = Image.new("L", (size * k, size * k), 0)
    ImageDraw.Draw(m).rounded_rectangle([v * k for v in box], radius=r * k, fill=255)
    return m.resize((size, size), Image.LANCZOS)


def _column(S, fn):
    col = Image.new("L", (1, S))
    for y in range(S):
        col.putpixel((0, y), max(0, min(255, int(fn(y + 0.5)))))
    return col.resize((S, S))


def _shade(S, mask, rgb, alpha):
    a = mask if alpha >= 255 else mask.point(lambda v: v * alpha // 255)
    return tint(a, rgb)


def plate(S):
    """Greyscale bead-blasted, lightly brushed face plate (tinted live)."""
    c = S / 2
    R = S * 0.456
    base = field(S, lambda x, y: (232 - 62 * max(0, min(1, ((x - c) * 0.55 + (y - c) * 0.83) / S + 0.5))
                                  - 26 * max(0, math.hypot(x - c, y - c) / R - 0.55),) * 3, dither=2.4).convert("L")
    grain = Image.effect_noise((S // 24, S), 34).resize((S, S), Image.BICUBIC)
    base = ImageChops.add(base, grain.point(lambda v: 128 + int((v - 128) * 0.22)), 1, -128)
    m = Image.new("L", (S * 4, S * 4), 0)
    ImageDraw.Draw(m).ellipse([(c - R) * 4, (c - R) * 4, (c + R) * 4, (c + R) * 4], fill=255)
    return tint(m.resize((S, S), Image.LANCZOS), base.convert("RGB"))


def housing(S):
    """Black-anodised case ring with turned grooves and chamfers, plus the shadow it throws on the plate
    and the recessed wells behind every flap (untinted overlay)."""
    c = S / 2
    ro, ri = S * 0.5, S * 0.456
    ring = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    px = ring.load()
    for y in range(S):
        for x in range(S):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            r = math.hypot(dx, dy)
            if r < ri - 12:
                continue
            a = math.atan2(dy, dx)
            if r < ri - 0.5:  # shadow cast by the case wall, deepest under the upper left
                t = (r - (ri - 12)) / 12
                px[x, y] = (0, 0, 0, int(200 * t ** 2 * (0.55 + 0.45 * max(0, math.cos(a - LIGHT)))))
                continue
            t = (r - ri) / (ro - ri)
            lobe = max(0.0, math.cos(2 * (a - LIGHT))) ** 4
            face = math.cos(a - LIGHT)
            v = 24 + 34 * lobe + 4 * math.sin(r * 1.9)
            if t < 0.13:      # inner chamfer faces the centre: lit on the lower right
                v = 18 + 150 * max(0.0, -face) ** 2
            elif t > 0.80:    # outer chamfer
                v = 14 + 140 * max(0.0, face) ** 2.2 + 22 * max(0.0, -face) ** 3
            elif t < 0.17 or 0.76 < t <= 0.80:
                v = 8
            al = max(0.0, min(1.0, r - ri + 0.5))
            px[x, y] = (int(v), int(v), int(min(255, v * 1.06)), int(255 * al))
    # four countersunk screws on the case
    k = 4
    lay, d = canvas(S, k)
    for i, ang in enumerate((45, 135, 225, 315)):
        x, y = polar(c, c, (ro + ri) / 2 - S * 0.001, ang)
        r = S * 0.0125

        def E(rad, col, ox=0.0, oy=0.0):
            d.ellipse([(x - rad + ox) * k, (y - rad + oy) * k, (x + rad + ox) * k, (y + rad + oy) * k], fill=col)
        E(r + 1.3, (150, 152, 158, 255), 0.6, 0.8)
        E(r + 1.1, (4, 4, 5, 255), -0.3, -0.3)
        E(r, (66, 68, 73, 255))
        E(r * 0.72, (92, 94, 100, 255), -0.6, -0.7)
        E(r * 0.62, (70, 72, 77, 255))
        slot = math.radians((20, 75, 130, 48)[i])
        ex, ey = math.cos(slot) * r * 0.8, math.sin(slot) * r * 0.8
        d.line([(x - ex) * k, (y - ey) * k, (x + ex) * k, (y + ey) * k], fill=(10, 10, 12, 255), width=int(1.8 * k))
    ring.alpha_composite(down(lay, S))
    return ring


def wells(S, boxes, r):
    """Recess cut into the plate behind each flap: dark gap, shadow above, lit lip below."""
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    g = max(2, round(S * 0.0065))
    for x, y, w, h in boxes:
        hole = _rr(S, (x - g, y - g, x + w + g, y + h + g), r + g)
        lip = ImageChops.subtract(ImageChops.offset(hole, 0, 2), hole)
        out.alpha_composite(_shade(S, lip, (255, 255, 255), 80))
        lip = ImageChops.subtract(ImageChops.offset(hole, 0, -2), hole)
        out.alpha_composite(_shade(S, lip, (0, 0, 0), 150))
        out.alpha_composite(tint(hole, (6, 6, 7)))
        # the flap stack peeping out under the front flap
        for i, v in ((3, 30), (1, 54)):
            out.alpha_composite(tint(_rr(S, (x + i, y + h - 12, x + w - i, y + h + i), r), (v, v, v + 2)))
    return out


def axles(S, flaps, s):
    """The two spindles the leaves turn on, running out to a bearing boss on each side of the plate."""
    c, k = S / 2, 4
    lay, d = canvas(S, k)
    sh, sd = canvas(S, k)

    def rect(dr, x0, y0, x1, y1, col, rad=0):
        dr.rounded_rectangle([x0 * k, y0 * k, x1 * k, y1 * k], radius=rad * k, fill=col)

    def disc(dr, x, y, rad, col):
        dr.ellipse([(x - rad) * k, (y - rad) * k, (x + rad) * k, (y + rad) * k], fill=col)
    for row in (0, 2):
        x, y, w, h = flaps[row]
        mid = y + h // 2
        right = flaps[row + 1][0] + w
        for side, edge in ((-1, x), (1, right)):
            bx = c + side * 150 * s
            a, b = sorted((edge - side * 2 * s, bx))
            rect(sd, a + 3 * s, mid + 2 * s, b + 3 * s, mid + 9 * s, (0, 0, 0, 170))
            disc(sd, bx + 4 * s, mid + 6 * s, 12 * s, (0, 0, 0, 180))
            n = 14
            for i in range(n):  # turned steel rod
                u = (i + 0.5) / n
                v = int(36 + 170 * math.exp(-((u - 0.28) / 0.2) ** 2) + 36 * math.exp(-((u - 0.86) / 0.1) ** 2))
                rect(d, a, mid - 3.5 * s + 7 * s * i / n, b, mid - 3.5 * s + 7 * s * (i + 1) / n, (v, v, v + 4, 255))
            disc(d, bx, mid, 12.5 * s, (7, 7, 8, 255))
            for i in range(10):  # domed bearing boss
                u = i / 9
                v = int(34 + 62 * u ** 1.4)
                disc(d, bx - u * 2.6 * s, mid - u * 2.6 * s, (11.5 - 6.5 * u) * s, (v, v, v + 4, 255))
            disc(d, bx, mid, 4.6 * s, (12, 12, 14, 255))
            disc(d, bx - 0.5 * s, mid - 0.5 * s, 3.4 * s, (168, 170, 176, 255))
            d.line([(bx - 2.6 * s) * k, (mid + 1.6 * s) * k, (bx + 2.6 * s) * k, (mid - 1.6 * s) * k], fill=(30, 30, 34, 255), width=int(1.4 * s * k))
    out = down(sh, S).filter(ImageFilter.GaussianBlur(2.2 * s))
    out.alpha_composite(down(lay, S))
    return out


def flap_faces(S, boxes, r):
    """Greyscale flap leaves (tinted live): a curved sheen above the fold, shade below."""
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    for x, y, w, h in boxes:
        mid = y + h / 2

        def col(yy, y=y, h=h, mid=mid):
            if yy < mid:
                t = max(0, (yy - y) / (h / 2))
                return 214 + 40 * math.exp(-((t - 0.30) / 0.30) ** 2) - 34 * t ** 3
            t = min(1, (yy - mid) / (h / 2))
            return 132 + 62 * math.sin(min(1.0, t * 1.15) * math.pi * 0.62) - 8 * t ** 4
        lum = _column(S, col)
        grain = Image.effect_noise((S, S), 10)
        lum = ImageChops.add(lum, grain.point(lambda v: 128 + (v - 128) // 3), 1, -128)
        m = _rr(S, (x, y, x + w, y + h), r)
        out.alpha_composite(tint(m, lum.convert("RGB")))
    return out


def fold(S, boxes, r, scale=1.0, small=False):
    """Drawn over the numerals: the split, its lit lower lip, the roll shading and hinge pins."""
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    for x, y, w, h in boxes:
        m = _rr(S, (x, y, x + w, y + h), r)
        mid = y + h // 2

        def part(fn, rgb):
            out.alpha_composite(tint(ImageChops.multiply(m, _column(S, fn)), rgb))
        # lower half sits in shade, deepest right under the fold
        dim = 0.45 if small else 1
        part(lambda yy: 0 if yy < mid else (40 + 70 * math.exp(-(yy - mid) / (h * 0.07))) * dim, (0, 0, 0))
        # the upper leaf curls away just above the fold
        if not small:
            part(lambda yy: 85 * math.exp(-(mid - yy) / (h * 0.05)) if yy < mid else 0, (0, 0, 0))
        # arris lights: top edge, lip below the split, bottom edge
        part(lambda yy: 85 if y <= yy < y + 1.6 * scale else 0, (255, 250, 240))
        if small:  # the little date leaves keep only a hairline, so the letters stay readable
            part(lambda yy: 150 if mid <= yy < mid + 1 else 0, (3, 3, 4))
            continue
        t = max(2, round(2 * scale))
        part(lambda yy: 255 if mid - t / 2 - 0.5 <= yy < mid + t / 2 else 0, (3, 3, 4))
        part(lambda yy: 70 if mid + t / 2 <= yy < mid + t / 2 + 1 else 0, (255, 250, 240))
        part(lambda yy: 120 if y + h - 1.4 * scale <= yy else 0, (0, 0, 0))
    # pins: small turned cylinders gripping both ends of the split
    k = 4
    lay, d = canvas(S, k)
    for x, y, w, h in [] if small else boxes:
        mid = y + h // 2
        pw, ph = 3.6 * scale, max(8.0, h * 0.13)
        for px_ in (x - 1.2 * scale, x + w + 1.2 * scale):
            d.rounded_rectangle([(px_ - pw / 2 - 1) * k, (mid - ph / 2 - 1) * k, (px_ + pw / 2 + 1) * k, (mid + ph / 2 + 1) * k], radius=2 * k, fill=(0, 0, 0, 230))
            for i in range(9):
                u = i / 8
                v = int(70 + 165 * math.exp(-((u - 0.3) / 0.22) ** 2) + 30 * u)
                xa = px_ - pw / 2 + pw * i / 9
                d.rectangle([xa * k, (mid - ph / 2) * k, (xa + pw / 9) * k, (mid + ph / 2) * k], fill=(v, v, v, 255))
            d.line([(px_ - pw / 2) * k, mid * k, (px_ + pw / 2) * k, mid * k], fill=(30, 30, 32, 255), width=k)
    out.alpha_composite(down(lay, S))
    return out


def night_flaps(S, boxes, r, s):
    """Flap leaves in a dark room (greyscale, tinted live): a breath of sheen at the top of each leaf and
    under the split, and lamp light on the edges that face the upper left."""
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    for x, y, w, h in boxes:
        m = _rr(w, (0, 0, w, h), r) if w == h else _rr(max(w, h), (0, 0, w, h), r).crop((0, 0, w, h))
        body = Image.new("L", (w, h))
        px = body.load()
        lamp = Image.new("L", (w, h))
        lp = lamp.load()
        for j in range(h):
            for i in range(w):
                t = j / (h / 2)
                side = 1 - 0.45 * i / w
                v = 27 * max(0.0, 1 - t / 0.85) if t < 1 else 17 * max(0.0, 1 - (t - 1) / 0.45)
                v *= side
                px[i, j] = int(v) if v >= 8 else 0
                lp[i, j] = int(255 * max(0.0, 1 - (i / w + j / h) / 1.45) ** 0.8)
        o = max(2, round(2.2 * s))
        moved = Image.new("L", (w, h), 0)
        moved.paste(m, (o, o))
        edge = ImageChops.subtract(m, moved).filter(ImageFilter.GaussianBlur(0.6))
        edge = ImageChops.multiply(edge, lamp).point(lambda v: v * 175 // 255)
        lum = ImageChops.lighter(ImageChops.multiply(body, m), edge)
        out.alpha_composite(Image.merge("RGBA", [lum] * 3 + [m]), (x, y))
    return out


def night_fold(S, boxes, r, s, small=False):
    """Over the dimmed figures: the split, a lip of light under it and the hinge pins turned down."""
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    for x, y, w, h in boxes:
        mid = y + h // 2
        t = 1 if small else 3
        d.rectangle([x, mid - t // 2 - (0 if small else 1), x + w - 1, mid - t // 2 - (0 if small else 1) + t - 1], fill=(0, 0, 0, 130 if small else 255))
        if small:
            continue
        for i in range(w):  # the lower leaf's lip, fading away from the lamp
            v = int(96 * (1 - i / w) ** 1.3)
            if v >= 14:
                d.point((x + i, mid + 2), fill=(v, v, int(v * 0.94), 255))
    if not small:  # pins: the lit ones, lamp turned down
        pins = fold(S, boxes, r, s)
        keep = Image.new("L", (S, S), 0)
        kd = ImageDraw.Draw(keep)
        for x, y, w, h in boxes:
            mid, ph = y + h // 2, max(8.0, h * 0.13)
            for px_ in (x - 1.2 * s, x + w + 1.2 * s):
                kd.rectangle([px_ - 3 * s, mid - ph / 2 - 1, px_ + 3 * s, mid + ph / 2 + 1], fill=255)
        pins = lights_down(pins, level=0.45, black=0.15)
        pins.putalpha(ImageChops.multiply(pins.getchannel("A"), keep))
        out.alpha_composite(pins)
    return out


def glyphs(name, chars, cell_w, cell_h, px, wght, colour, to, stroke=None, pad_shadow=True):
    """Fixed-cell bitmap font: every glyph centred in a cell the size of its flap."""
    k = 3
    f = font("SpaceGrotesk", px * k, wght=wght)
    l, t, r, b = f.getbbox("H0", anchor="ls")
    base = (cell_h * k - (b + t)) / 2
    imgs, rows = {}, []
    for ch in chars:
        src = ch.upper()
        W, H = cell_w[ch] if isinstance(cell_w, dict) else cell_w, cell_h
        big = Image.new("L", (W * k, H * k), 0)
        bb = f.getbbox(src, anchor="ls")
        x = (W * k - (bb[2] - bb[0])) / 2 - bb[0] if ch.isdigit() else (W * k - f.getlength(src)) / 2
        ImageDraw.Draw(big).text((x, base), src, font=f, fill=255, anchor="ls")
        if stroke:
            big = ImageChops.subtract(big, big.filter(ImageFilter.MinFilter(int(stroke * k) | 1)))
            im = tint(big, hexrgb(colour))
        else:
            im = tint(big, vgrad(W * k, H * k, int(base + t), int(base + b), colour, to))
        key = f"{name}_{ord(ch):x}"
        imgs[key] = im.resize((W, H), Image.LANCZOS)
        rows.append(f'<Character name="{xml_escape(ch)}" resource="{key}" width="{W}" height="{H}"/>')
    xml = f'<BitmapFont name="{name}">\n      ' + "\n      ".join(rows) + "\n    </BitmapFont>"
    return imgs, xml


def falling_leaf(S, w, h, pitch):
    """The moving fold: a soft shadow with a bright leading edge, one for each minute flap."""
    bh = round(h * 0.24)
    W = pitch + w
    im = Image.new("RGBA", (W, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x in (0, pitch):
        for y in range(bh - 2):
            d.line([x + 2, y, x + w - 3, y], fill=(0, 0, 0, int(190 * (y / (bh - 3)) ** 1.6)))
        d.line([x + 2, bh - 2, x + w - 3, bh - 2], fill=(255, 248, 232, 150))
        d.line([x + 2, bh - 1, x + w - 3, bh - 1], fill=(0, 0, 0, 120))
    return im


def build(S):
    s = S / 438
    flaps, date = _layout(S)
    fx, fy, fw, fh = flaps[0]
    pitch = flaps[1][0] - fx
    my = flaps[2][1]
    r, rd = round(9 * s), round(5 * s)
    imgs = {"plate": plate(S), "case": housing(S), "wells": wells(S, flaps, r), "dwells": wells(S, date, rd),
            "flaps": flap_faces(S, flaps, r), "dflaps": flap_faces(S, date, rd), "fold": fold(S, flaps, r, s),
            "dfold": fold(S, date, rd, s * 0.6, small=True), "axles": axles(S, flaps, s), "leaf": falling_leaf(S, fw, fh, pitch)}

    di, dx = glyphs("sfd", "0123456789", pitch, fh, 126 * s, 700, "#fbf4e4", "#e4dac4")
    ai, ax = glyphs("sfa", "0123456789", pitch, fh, 126 * s, 700, "#cdc5b1", "#b9b19e")
    wi, wx = glyphs("sfw", "ABDEFHIMNORSTUWadehinortu ", {c: round(font("SpaceGrotesk", 24 * s, wght=600).getlength(c.upper())) + round(2 * s) for c in "ABDEFHIMNORSTUWadehinortu "},
                    date[0][3], 24 * s, 600, "#f3ead6", "#ded4bf")
    ni, nx = glyphs("sfn", "0123456789", round(16 * s), date[0][3], 24 * s, 600, "#f3ead6", "#ded4bf")
    awi, awx = glyphs("sfx", "ABDEFHIMNORSTUWadehinortu ", {c: round(font("SpaceGrotesk", 24 * s, wght=600).getlength(c.upper())) + round(2 * s) for c in "ABDEFHIMNORSTUWadehinortu "},
                      date[0][3], 24 * s, 600, "#a8a192", "#969082")
    ani, anx = glyphs("sfy", "0123456789", round(16 * s), date[0][3], 24 * s, 600, "#a8a192", "#969082")
    imgs["nflaps"] = night_flaps(S, flaps + date, r, s)
    imgs["nfold"] = night_fold(S, flaps, r, s)
    imgs["nfold"].alpha_composite(night_fold(S, date, rd, s, small=True))
    imgs["naxles"] = lights_down(imgs["axles"], level=0.42, black=0.16)
    for d_ in (di, ai, wi, ni, awi, ani):
        imgs.update(d_)

    def date_text(box, expr, fam):
        x, y, w, h = box
        return text(x, y, w, h, "%s", [expr], size=h, family=fam, bitmap=True)

    def clock(fmt, y, fam):
        return time_text(fmt, fx - (pitch - fw) // 2, y, 2 * pitch, fh, fam, fh)

    # fold passing over the minute flaps in the last half second of the minute
    bh = imgs["leaf"].height
    t = "clamp(([SECOND_MILLISECOND] - 59.5) * 2, 0, 1)"
    ease = '<Animation duration="0.1" interpolation="LINEAR"/>'
    leaf = part_image("leaf", fx, my, imgs["leaf"].width, bh, alpha=0, inner=(
        f'<Transform target="alpha" value="{xml_escape("[SECOND_MILLISECOND] >= 59.5 ? 255 : 0")}"/>'
        f'<Transform target="y" value="{xml_escape(f"{my} + {fh - bh} * {t}")}">{ease}</Transform>'))

    def tinted(res, i):
        return f'<PartImage x="0" y="0" width="{S}" height="{S}" tintColor="{cfg(i)}"><Image resource="{res}"/></PartImage>'

    configs, strings = theme_config(THEMES, label="Finish")
    scene = "\n    ".join([
        group("active", S, [
            tinted("plate", 0), full_image("axles", S), full_image("wells", S), full_image("dwells", S), tinted("flaps", 1), tinted("dflaps", 1),
            clock("hh", fy, "sfd"), clock("mm", my, "sfd"),
            date_text(date[0], "[DAY_OF_WEEK_S]", "sfw"), date_text(date[1], "[DAY]", "sfn"),
            full_image("fold", S), full_image("dfold", S), leaf, full_image("case", S),
        ], "active"),
        group("ambient", S, [
            full_image("naxles", S), tinted("nflaps", 2), clock("hh", fy, "sfa"), clock("mm", my, "sfa"),
            date_text(date[0], "[DAY_OF_WEEK_S]", "sfx"), date_text(date[1], "[DAY]", "sfy"), full_image("nfold", S),
        ], "ambient"),
    ])

    # picker thumbnail
    def mul(im, col):
        return Image.merge("RGBA", [ch.point(lambda v, m=m: v * m // 255) for ch, m in zip(im.split(), hexrgb(col) + (255,))])
    prev = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    prev.alpha_composite(mul(imgs["plate"], THEMES[0][1][0]))
    for k in ("axles", "wells", "dwells"):
        prev.alpha_composite(imgs[k])
    for k in ("flaps", "dflaps"):
        prev.alpha_composite(mul(imgs[k], THEMES[0][1][1]))
    for digits, y in (("10", fy), ("08", my)):
        for i, ch in enumerate(digits):
            prev.alpha_composite(di[f"sfd_{ord(ch):x}"], (fx - (pitch - fw) // 2 + i * pitch, y))
    g = [wi[f"sfw_{ord(ch):x}"] for ch in "Fri"]
    gx_ = round(date[0][0] + date[0][2] / 2 - sum(i.width for i in g) / 2)
    for i in g:
        prev.alpha_composite(i, (gx_, date[0][1]))
        gx_ += i.width
    g = [ni[f"sfn_{ord(ch):x}"] for ch in "18"]
    gx_ = round(date[1][0] + date[1][2] / 2 - sum(i.width for i in g) / 2)
    for i in g:
        prev.alpha_composite(i, (gx_, date[1][1]))
        gx_ += i.width
    for k in ("fold", "dfold", "case"):
        prev.alpha_composite(imgs[k])
    return {"images": imgs, "scene": scene, "bitmap_fonts": "\n    ".join([dx, ax, wx, nx, awx, anx]),
            "preview": circle_clip(prev).convert("RGB"), "configs": configs, "strings": strings}
