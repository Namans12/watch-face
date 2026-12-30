"""Terrazzo: a honed stone dial set with angular chips of sage, terracotta, ochre, charcoal and blush.
A fine brass inlay ring and twelve inlaid brass bars mark the time, two chunky matte hands sit on top,
a brass pip rides the ring once a minute, and the date is a small round inlay at six.
Three stones: Clay, Sage and Night."""
from faces.lib import *
from faces.guilloche import mul

NAME = "Terrazzo"
CLOCK = "ANALOG"

#          stone     sage-chip  clay-chip  ochre-chip  dark-chip  blush-chip  hour hand  minute hand  | always-on hour, minute
THEMES = [
    ("Clay", ["#f2eadd", "#98a98a", "#c6704e", "#d4a24b", "#4a4540", "#e3ae9d", "#35302e", "#b4573a", "#cdc1b3", "#d2704a"]),
    ("Sage", ["#e8e9dd", "#748e70", "#a9bb9c", "#c7ae66", "#46524a", "#dcc5ac", "#2b382f", "#56735a", "#c3d2bf", "#7da383"]),
    ("Night", ["#2b2926", "#627663", "#a25a42", "#ab8540", "#bdb5a8", "#8e675f", "#ece4d6", "#d5774e", "#d9d1c2", "#d5774e"]),
]
ODDS = [0.24, 0.22, 0.17, 0.14, 0.23]  # share of chips per colour

K = 3
RING, BAR0, BAR1 = 0.447, 0.366, 0.420
NIGHT = 0.53  # brightness of a centre stone on always-on
DATE_Y, DATE_R = 0.232, 0.053  # offset below centre and radius of the date inlay


def noise(S, seed, amp):
    """Fine grain centred on 128 with about +-amp levels."""
    return Image.frombytes("L", (S, S), random.Random(seed).randbytes(S * S)).point(lambda v: 128 + (v - 128) * amp // 128)


def mottle(S, seed, base, amp, cells):
    n = max(8, cells)
    rnd = random.Random(seed)
    small = Image.frombytes("L", (n, n), rnd.randbytes(n * n)).point(lambda v: base + (v - 128) * amp // 128)
    return small.resize((S, S), Image.BICUBIC)


def stone(S):
    g = ImageChops.add(mottle(S, 2, 246, 9, 40), noise(S, 5, 9), 1, -128)
    d = ImageDraw.Draw(g)
    rnd = random.Random(8)
    for _ in range(2600):  # sand: tiny darker grains in the binder
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        r = rnd.uniform(0.35, 0.95) * S / 438
        d.ellipse([x - r, y - r, x + r, y + r], fill=rnd.randint(206, 234))
    return g.convert("RGBA")


def inlay_mask(S, k):
    """Everything set in brass, grown by a hair: chips are cut back around it."""
    c = S / 2
    m = Image.new("L", (S * k, S * k), 0)
    d = ImageDraw.Draw(m)
    R = S * RING + S * 0.008
    d.ellipse([(c - R) * k, (c - R) * k, (c + R) * k, (c + R) * k], outline=255, width=round(S * 0.016 * k))
    for h in range(12):
        a, b = bar_ends(S, h)
        d.line([a[0] * k, a[1] * k, b[0] * k, b[1] * k], fill=255, width=round((bar_width(S, h) + S * 0.022) * k))
    r = S * (DATE_R + 0.011)
    d.ellipse([(c - r) * k, (c + S * DATE_Y - r) * k, (c + r) * k, (c + S * DATE_Y + r) * k], fill=255)
    return m


def chips(S):
    """Five greyscale chip layers (tinted live), placed together so no two chips overlap."""
    u = S / 438
    c = S / 2
    rnd = random.Random(47)
    layers = [Image.new("L", (S * K, S * K), 0) for _ in ODDS]
    draws = [ImageDraw.Draw(m) for m in layers]
    # always-on: the same stones, each dimmed as a whole, thinning out from the centre to black
    n_layers = [Image.new("L", (S * K, S * K), 0) for _ in ODDS]
    n_glow = [Image.new("L", (S * K, S * K), 0) for _ in ODDS]
    thin = random.Random(12)
    placed = []
    deck = []

    def pick():
        if not deck:
            for i, p in enumerate(ODDS):
                deck.extend([i] * round(p * 50))
            rnd.shuffle(deck)
        return deck.pop()

    for lo, hi, count, gap in ((17, 23, 16, 10), (10.5, 15, 38, 7), (6, 9.5, 88, 5), (3, 5, 180, 3.6), (1.2, 2.2, 430, 2.2)):
        made = tries = 0
        while made < count and tries < count * 60:
            tries += 1
            x, y = rnd.uniform(0, S), rnd.uniform(0, S)
            r = rnd.uniform(lo, hi) * u
            if math.hypot(x - c, y - c) > c + r * 0.3 or (lo > 15 and math.hypot(x - c, y - c) < S * 0.17):
                continue
            if any((x - px) ** 2 + (y - py) ** 2 < (r + pr + gap * u) ** 2 for px, py, pr in placed):
                continue
            placed.append((x, y, r))
            made += 1
            n = rnd.choice((4, 5, 5, 6, 7)) if r > 3 * u else rnd.choice((3, 4, 5))
            rot, squash = rnd.uniform(0, math.pi), rnd.uniform(0.55, 0.95)
            pts = []
            for i in range(n):
                a = 2 * math.pi * (i + rnd.uniform(-0.28, 0.28)) / n
                rr = r * rnd.uniform(0.82, 1.28)
                px, py = rr * math.cos(a), rr * math.sin(a) * squash
                pts.append(((x + px * math.cos(rot) - py * math.sin(rot)) * K, (y + px * math.sin(rot) + py * math.cos(rot)) * K))
            i = pick()
            draws[i].polygon(pts, fill=255)
            far = math.hypot(x - c, y - c) / c
            level = NIGHT * max(0.0, 1 - (far / 0.94) ** 2)
            here = thin.random() < 1 - 0.8 * max(0.0, min(1.0, (far - 0.24) / 0.46))
            if here and level > 0.11 and r > 3.8 * u:
                ImageDraw.Draw(n_layers[i]).polygon(pts, fill=255)
                ImageDraw.Draw(n_glow[i]).polygon(pts, fill=round(255 * level))
    keep = ImageChops.invert(inlay_mask(S, K))
    out, night = [], []
    for i, m in enumerate(layers):
        a = down(ImageChops.multiply(m, keep), S)
        # mineral texture inside each chip
        v = ImageChops.add(mottle(S, 60 + i, 238, 22, 70), noise(S, 70 + i, 14), 1, -128)
        im = v.convert("RGBA")
        im.putalpha(a)
        out.append(im)
        # premultiplied level over coverage, so a dimmed chip keeps clean edges
        na = down(ImageChops.multiply(n_layers[i], keep), S)
        g = down(n_glow[i], S)
        px, pa = g.load(), down(n_layers[i], S).load()
        for y in range(S):
            for x in range(S):
                if pa[x, y]:
                    px[x, y] = min(255, px[x, y] * 255 // pa[x, y])
        dim = ImageChops.multiply(v, g).convert("RGBA")
        dim.putalpha(na)
        night.append(dim)
    return out, night


def sheen(S):
    """The honed finish: a broad soft light from the upper left and a shaded far edge."""
    n = 110
    im = Image.new("RGBA", (n, n))
    px = im.load()
    for y in range(n):
        for x in range(n):
            u, v = x / (n - 1) - 0.5, y / (n - 1) - 0.5
            hl = max(0.0, 1 - math.hypot(u + 0.22, v + 0.26) / 0.62) ** 1.6
            band = math.exp(-(((u + v) * 0.707 + 0.16) / 0.10) ** 2) * 0.35
            dk = max(0.0, (math.hypot(u, v) * 2 - 0.66) / 0.34) ** 1.6 * 0.20 + max(0.0, (u + v) * 0.5) * 0.14
            w = hl * 0.18 + band * 0.09
            if w > dk:
                px[x, y] = (255, 252, 244, int(255 * (w - dk)))
            else:
                px[x, y] = (24, 16, 10, int(255 * (dk - w)))
    return im.resize((S, S), Image.BICUBIC)


def bar_width(S, h):
    return S * (0.0182 if h % 3 == 0 else 0.0128)


def bar_ends(S, h):
    c = S / 2
    r0 = S * (BAR0 if h % 3 == 0 else BAR0 + 0.018)
    return polar(c, c, r0, h * 30), polar(c, c, S * BAR1, h * 30)


def brass(S, k):
    """A brushed-brass fill, bright toward the upper left."""
    g = linear(S // 4, [(0.0, "#f6e0a6"), (0.3, "#c9a35c"), (0.52, "#e9cd8c"), (0.75, "#a98443"), (1.0, "#8a6a34")],
               angle_deg=135, dither=2.0)
    return g.resize((S * k, S * k), Image.BICUBIC).convert("RGBA")


def inlays(S, ring=True):
    c = S / 2
    k = 4
    m = Image.new("L", (S * k, S * k), 0)
    d = ImageDraw.Draw(m)
    R = S * RING + S * 0.0032
    if ring:
        d.ellipse([(c - R) * k, (c - R) * k, (c + R) * k, (c + R) * k], outline=255, width=round(S * 0.0064 * k))
    for h in range(12):
        a, b = bar_ends(S, h)
        offs = (-S * 0.0125, S * 0.0125) if h == 0 else (0,)
        for o in offs:
            w = bar_width(S, h) * (0.8 if h == 0 else 1)
            d.line([(a[0] + o) * k, a[1] * k, (b[0] + o) * k, b[1] * k], fill=255, width=round(w * k))
            for p in (a, b):
                d.ellipse([(p[0] + o - w / 2) * k, (p[1] - w / 2) * k, (p[0] + o + w / 2) * k, (p[1] + w / 2) * k], fill=255)
    lay = brass(S, k)
    lay.putalpha(m)
    lay = lay.resize((S, S), Image.LANCZOS)
    # sunk flush: a fine dark seam on the lit side of the cut
    a = lay.getchannel("A")
    seam = Image.new("RGBA", (S, S), (62, 42, 16, 0))
    seam.putalpha(a.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.6)).point(lambda v: v * 185 // 255))
    seam.alpha_composite(lay)
    return seam


def date_inlay(S):
    c = S / 2
    k = 6
    cy = c + S * DATE_Y
    R = S * DATE_R
    im = brass(S, k)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse([(c - R) * k, (cy - R) * k, (c + R) * k, (cy + R) * k], fill=255)
    im.putalpha(m)
    d = ImageDraw.Draw(im)
    r = R - S * 0.0085
    d.ellipse([(c - r) * k, (cy - r) * k, (c + r) * k, (cy + r) * k], fill=(120, 94, 52, 255))
    # recessed cream face, shaded under the upper left lip
    d.ellipse([(c - r + 1.0) * k, (cy - r + 1.4) * k, (c + r) * k, (cy + r) * k], fill=(251, 246, 235, 255))
    out = im.resize((S, S), Image.LANCZOS)
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh.paste((50, 32, 14, 110), (1, 2), out.getchannel("A"))
    sh = sh.filter(ImageFilter.GaussianBlur(S * 0.004))
    sh.alpha_composite(out)
    return sh


def capsule(S, k, length, tail, w0, w1):
    """Mask of a chunky rounded hand: width w0 at the tail swelling or tapering to w1 at the tip."""
    c = S / 2
    m = Image.new("L", (S * k, S * k), 0)
    d = ImageDraw.Draw(m)
    y0, y1 = c + tail - w0 / 2, c - length + w1 / 2
    d.polygon([((c - w0 / 2) * k, y0 * k), ((c - w1 / 2) * k, y1 * k), ((c + w1 / 2) * k, y1 * k), ((c + w0 / 2) * k, y0 * k)], fill=255)
    for y, w in ((y0, w0), (y1, w1)):
        d.ellipse([(c - w / 2) * k, (y - w / 2) * k, (c + w / 2) * k, (y + w / 2) * k], fill=255)
    return m


def hand(S, length, tail, w0, w1):
    """Matte ceramic-like hand in greyscale (tinted live): softly rounded across, finely grained."""
    k = 4
    c = S / 2
    a = capsule(S, k, length, tail, w0, w1).resize((S, S), Image.LANCZOS)
    wm = max(w0, w1)
    row = Image.new("L", (S, 1))
    for x in range(S):
        t = max(-1.0, min(1.0, (x + 0.5 - c) / (wm / 2)))
        row.putpixel((x, 0), int(232 - 30 * t - 26 * t * t))
    g = ImageChops.add(row.resize((S, S)), noise(S, 90, 11), 1, -128)
    # soft lit rim on the upper left, shaded rim on the lower right
    lit = ImageChops.subtract(a, ImageChops.offset(a, 2, 2)).filter(ImageFilter.GaussianBlur(0.8))
    dark = ImageChops.subtract(a, ImageChops.offset(a, -2, -2)).filter(ImageFilter.GaussianBlur(0.8))
    g = ImageChops.add(g, lit.point(lambda v: v * 30 // 255))
    g = ImageChops.subtract(g, dark.point(lambda v: v * 46 // 255))
    out = g.convert("RGBA")
    out.putalpha(a)
    return out


def shadow(S, im, alpha=105, blur=0.009):
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(S * blur))
    out = Image.new("RGBA", (S, S), (38, 22, 10, 0))
    out.putalpha(a.point(lambda v: v * alpha // 255))
    return out


def dome(S, cx, cy, R):
    """A small polished brass dome."""
    k = 6
    n = int((R * 2 + 4) * k)
    mid = n / 2
    spr = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(spr)
    for i in range(20):
        t = i / 19
        r = R * k * (1 - 0.8 * t)
        ox, oy = -R * k * 0.27 * t, -R * k * 0.31 * t
        col = tuple(int(lerp(a, b, t)) for a, b in zip((124, 92, 42), (255, 240, 196)))
        d.ellipse([mid + ox - r, mid + oy - r, mid + ox + r, mid + oy + r], fill=col + (255,))
    big = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    big.alpha_composite(spr, (round(cx * k - mid), round(cy * k - mid)))
    return big.resize((S, S), Image.LANCZOS)


def night_date(S):
    """The date inlay with the light off: its brass rim caught from the upper left, a dark stone face."""
    c = S / 2
    cy = c + S * DATE_Y
    im = mul(date_inlay(S), (176, 176, 176))
    k = 6
    r = S * (DATE_R - 0.0085)
    m = Image.new("L", (S * k, S * k), 0)
    ImageDraw.Draw(m).ellipse([(c - r) * k, (cy - r) * k, (c + r) * k, (cy + r) * k], fill=255)
    face = Image.new("RGBA", (S, S), (20, 17, 14, 0))
    face.putalpha(m.resize((S, S), Image.LANCZOS))
    im.alpha_composite(face)
    return im


def build(S):
    c = S / 2
    u = S / 438
    imgs = {"stone": stone(S), "sheen": sheen(S), "inlays": inlays(S), "date": date_inlay(S), "cap": dome(S, c, c, S * 0.024)}
    cl, night = chips(S)
    for i, im in enumerate(cl):
        imgs[f"chips{i}"] = im
        imgs[f"night{i}"] = night[i]
    H = (S * 0.245, S * 0.054, S * 0.054, S * 0.060)
    M = (S * 0.385, S * 0.068, S * 0.041, S * 0.038)
    imgs["hour"] = hand(S, *H)
    imgs["minute"] = hand(S, *M)
    imgs["hour_sh"] = shadow(S, imgs["hour"])
    imgs["minute_sh"] = shadow(S, imgs["minute"], 92, 0.012)
    imgs["cap_sh"] = shadow(S, imgs["cap"], 130, 0.006)
    imgs["pip"] = dome(S, c, c - S * RING, S * 0.0145)
    imgs["pip_sh"] = shadow(S, imgs["pip"], 140, 0.006)
    for k in ("hour", "minute"):
        imgs[f"{k}_aod"] = imgs[k]
        imgs[f"{k}_cut"] = shadow(S, imgs[k], 255, 0.008)
    imgs["marks_aod"] = mul(inlays(S, ring=False), (188, 180, 164))
    imgs["date_aod"] = night_date(S)
    imgs["cap_aod"] = mul(imgs["cap"], (205, 200, 190))

    size = round(25 * u)
    f = font("Outfit", size, wght=500)
    bimgs, bxml, bh = bitmap_font("terrazzo_date", "0123456789", f, hexrgb("#38322e"), pad=0)
    imgs.update(bimgs)
    box = f.getbbox("0123456789")
    cy = c + S * DATE_Y + 0.5
    date = text(c - S * 0.07, cy - (box[1] + box[3]) / 2, S * 0.14, bh, "%s", ["[DAY]"], size=bh,
                family="terrazzo_date", bitmap=True)

    nimgs, nxml, _ = bitmap_font("terrazzo_night", "0123456789", f, hexrgb("#cfc6b6"), pad=0)
    imgs.update(nimgs)
    night_day = text(c - S * 0.07, cy - (box[1] + box[3]) / 2, S * 0.14, bh, "%s", ["[DAY]"], size=bh,
                     family="terrazzo_night", bitmap=True)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"

    def turn(res, expr, dx=0, dy=0):
        return part_image(res, dx, dy, S, S, inner=f'<Transform target="angle" value="{xml_escape(expr)}"/>')

    def tinted(xml, i):
        return xml.replace("<PartImage ", f'<PartImage tintColor="{cfg(i)}" ', 1)
    configs, strings = theme_config(THEMES, label="Stone")
    off = lambda x, y: (round(S * x), round(S * y))
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("stone", S), 0),
            *[tinted(full_image(f"chips{i}", S), i + 1) for i in range(len(cl))],
            full_image("inlays", S),
            full_image("date", S),
            date,
            full_image("sheen", S),
            turn("hour_sh", hour_expr, *off(0.012, 0.018)),
            tinted(turn("hour", hour_expr), 6),
            turn("minute_sh", min_expr, *off(0.018, 0.027)),
            tinted(turn("minute", min_expr), 7),
            part_image("cap_sh", *off(0.008, 0.012), S, S),
            full_image("cap", S),
            part_image("pip_sh", *off(0.006, 0.009), S, S, inner=SECOND_GLIDE),
            full_image("pip", S, SECOND_GLIDE),
        ], "active"),
        group("ambient", S, [
            *[tinted(full_image(f"night{i}", S), i + 1) for i in range(len(night))],
            full_image("marks_aod", S), full_image("date_aod", S), night_day,
            turn("hour_cut", hour_expr), tinted(turn("hour_aod", hour_expr), 8),
            turn("minute_cut", min_expr), tinted(turn("minute_aod", min_expr), 9),
            full_image("cap_aod", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings, "bitmap_fonts": bxml + nxml}
    from mock_face import render
    spec["preview"] = render("terrazzo", S, "10:08:32", spec=spec).convert("RGB")
    return spec
