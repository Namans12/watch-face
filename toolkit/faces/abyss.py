"""Abyss: the deep sea. Three translucent jellyfish pulse and drift through faint shafts of light,
the time floats among them in glowing glass numerals, plankton rises very slowly, and a depth-style
scale along the top rim shows the battery, repeated in words below the date. Always-on is the same sea
at night: the jellyfish dimmed to their lit edges and threads, the numerals solid and softly glowing."""
import math
import random

from faces.lib import *

NAME = "Abyss"
CLOCK = "DIGITAL"

K = 4
# name: water, jellyfish, glass
THEMES = [
    ("Blue", ["#2f78e0", "#6fd2ff", "#d6f2ff"]),
    ("Violet", ["#7a52d6", "#d59cff", "#f0e2ff"]),
    ("Emerald", ["#1c9c86", "#72f7c6", "#dcfff0"]),
]
# bell centre, bell width, tentacle length, drift cycles per minute (x, y), pulses per minute, phase (438 units)
JELLIES = [
    dict(cx=122, cy=104, w=92, tail=108, dx=1, dy=2, beats=14, ph=0.0, seed=3, ax=7, ay=4, tilt=-9),
    dict(cx=357, cy=294, w=72, tail=96, dx=2, dy=1, beats=17, ph=2.2, seed=8, ax=7, ay=9, tilt=13),
    dict(cx=354, cy=108, w=48, tail=62, dx=1, dy=3, beats=21, ph=4.1, seed=12, ax=8, ay=7, tilt=-17),
]
GAUGE_R, G0, SPAN = 204, -24, 48          # centred on 12 o'clock, clear of the notification dot on the left
TIME_CY = 204


def water(S):
    """Grey water column, lighter towards the surface, to be tinted by the theme."""
    s = S / 438
    col = Image.new("L", (1, S))
    for y in range(S):
        col.putpixel((0, y), int(ramp([(0, "#8a8a8a"), (0.22, "#565656"), (0.5, "#2c2c2c"), (0.78, "#141414"), (1, "#090909")], y / S)[0]))
    im = col.resize((S, S))
    vig = Image.new("L", (110, 110))
    px = vig.load()
    for y in range(110):
        for x in range(110):
            r = math.hypot(x / 110 - 0.5, (y / 110 - 0.42) * 0.9) * 2
            t = max(0.0, min(1.0, (r - 0.5) / 0.58))
            px[x, y] = int(255 - 150 * t * t * (3 - 2 * t))
    im = ImageChops.multiply(im, vig.resize((S, S), Image.BICUBIC))
    rnd = random.Random(5)
    noise = Image.frombytes("L", (S, S), rnd.randbytes(S * S)).point(lambda v: 128 + (v - 128) * 6 // 256)
    return ImageChops.add(im, noise, 1, -128).convert("RGBA")


def shafts(S):
    """Faint slanting beams from the surface, on a layer wide enough to sway."""
    s = S / 438
    n = S // 2
    q = n / 438
    out = Image.new("L", (n, n), 0)
    for x, w_top, w_bot, lean, a, reach in ((110, 16, 58, -34, 64, 330), (196, 8, 30, -12, 44, 290),
                                            (262, 22, 76, 20, 58, 360), (340, 9, 40, 52, 40, 270)):
        m = Image.new("L", (n, n), 0)
        ImageDraw.Draw(m).polygon([((x - w_top / 2) * q, -20 * q), ((x + w_top / 2) * q, -20 * q),
                                   ((x + lean + w_bot / 2) * q, reach * q), ((x + lean - w_bot / 2) * q, reach * q)], fill=a)
        fall = Image.new("L", (1, n))
        for y in range(n):
            fall.putpixel((0, y), int(255 * max(0.0, 1 - y / (reach * q)) ** 1.3))
        m = ImageChops.multiply(m.filter(ImageFilter.GaussianBlur(7 * q)), fall.resize((n, n)))
        out = ImageChops.add(out, m)
    out = out.resize((S, S), Image.BICUBIC)
    white = Image.new("L", (S, S), 255)
    return Image.merge("RGBA", [white, white, white, out])


def bell_outline(cx, cy, w, h, lobes=9):
    pts = []
    for i in range(61):                                   # the dome
        a = math.pi * (1 - i / 60)
        c, sn = math.cos(a), math.sin(a)
        pts.append((cx + w / 2 * math.copysign(abs(c) ** 0.86, c), cy + h * 0.34 - h * 0.92 * sn ** 0.82))
    for i in range(1, 90):                                # the scalloped margin, right to left
        t = i / 90
        x = cx + w / 2 - w * t
        y = cy + h * 0.34 + h * 0.13 * math.sin(math.pi * t) + h * 0.075 * abs(math.sin(math.pi * lobes * t))
        pts.append((x, y))
    return pts


def jelly(S, spec):
    """Returns (bell body, bell highlight, tentacles, organs as a mask the size of the bell)."""
    s = S / 438
    w, tail = spec["w"], spec["tail"]
    h = w * 0.74
    rnd = random.Random(spec["seed"])
    q = s * K
    # ---- bell
    pad = w * 0.22
    bw, bh = round((w + 2 * pad) * s), round((h + 2 * pad) * s)
    bw += bw % 2
    bh += bh % 2
    W, H = bw * K, bh * K
    cx, cy = bw / s / 2, bh / s / 2
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(x * q, y * q) for x, y in bell_outline(cx, cy, w, h)], fill=255)
    out_inv = ImageChops.invert(m)
    edge = ImageChops.multiply(m, out_inv.filter(ImageFilter.GaussianBlur(w * 0.055 * q)))
    soft = ImageChops.multiply(m, out_inv.filter(ImageFilter.GaussianBlur(w * 0.16 * q)))
    top = vgrad_l(W, H, (cy - h * 0.6) * q, (cy + h * 0.45) * q, 108, 28)
    alpha = ImageChops.multiply(m, top)
    alpha = ImageChops.add(alpha, soft.point(lambda v: min(255, int(v * 0.75))))
    alpha = ImageChops.add(alpha, edge.point(lambda v: min(255, int(v * 1.25))))
    lines = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(lines)
    apex = (cx, cy - h * 0.46)
    n = 9
    for i in range(n + 1):                                # radial canals
        t = i / n
        ex = cx + w / 2 - w * t
        ey = cy + h * 0.34 + h * 0.13 * math.sin(math.pi * t)
        mid = (cx + (ex - cx) * 0.92, cy - h * 0.28)
        pts = [((1 - u) ** 2 * apex[0] + 2 * (1 - u) * u * mid[0] + u * u * ex,
                (1 - u) ** 2 * apex[1] + 2 * (1 - u) * u * mid[1] + u * u * ey) for u in (j / 30 for j in range(31))]
        d.line([(x * q, y * q) for x, y in pts], fill=60, width=max(1, round(w * 0.011 * q)), joint="curve")
    lines = ImageChops.multiply(lines, m)
    alpha = ImageChops.lighter(alpha, lines)
    gon = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(gon)
    # moon-jelly organs: four separate horseshoes in a clover, each open towards the middle,
    # drawn in the bell's flat plane and then foreshortened
    gx, gy, squash = cx, cy - h * 0.07, 0.62
    for dx, dy, gap in ((0, -1, 90), (1, 0, 180), (0, 1, 270), (-1, 0, 0)):
        x, y, r = gx + w * 0.142 * dx, gy + w * 0.142 * squash * dy, w * 0.076
        box = [(x - r) * q, (y - r * squash) * q, (x + r) * q, (y + r * squash) * q]
        d.ellipse(box, fill=26)
        d.arc(box, gap + 32, gap + 328, fill=150 if dy > 0 else 118, width=max(1, round(w * 0.032 * q)))
    gon = gon.filter(ImageFilter.GaussianBlur(w * 0.012 * q))
    alpha = ImageChops.lighter(alpha, gon)
    halo = m.filter(ImageFilter.GaussianBlur(w * 0.10 * q)).point(lambda v: v * 62 // 255)
    alpha = ImageChops.lighter(alpha, halo)
    lum = ImageChops.lighter(vgrad_l(W, H, (cy - h * 0.6) * q, (cy + h * 0.5) * q, 255, 185), edge)
    bell = Image.merge("RGBA", [lum, lum, lum, alpha]).resize((bw, bh), Image.LANCZOS)
    # highlight: a wet crescent upper left, a fine rim light and the glowing organs
    hi = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(hi)
    d.arc([(cx - w * 0.38) * q, (cy - h * 0.47) * q, (cx + w * 0.38) * q, (cy + h * 0.42) * q], 190, 252, fill=190, width=max(1, round(w * 0.04 * q)))
    d.ellipse([(cx - w * 0.06) * q, (cy - h * 0.50) * q, (cx - w * 0.015) * q, (cy - h * 0.455) * q], fill=200)
    hi = hi.filter(ImageFilter.GaussianBlur(w * 0.012 * q))
    rim = ImageChops.multiply(m, ImageChops.invert(ImageChops.offset(m, 0, round(1.3 * q))))
    hi = ImageChops.lighter(hi, rim.point(lambda v: v * 150 // 255))
    hi = ImageChops.lighter(hi, gon.point(lambda v: v * 50 // 255))
    hi = tint(hi.resize((bw, bh), Image.LANCZOS), (255, 255, 255))

    # ---- tentacles and oral arms, hanging from the margin
    tw = round(w * 1.7 * s)
    tw += tw % 2
    th = round((tail + h * 0.3) * s)
    a = Image.new("L", (tw * K, th * K), 0)
    d = ImageDraw.Draw(a)
    mx = tw / s / 2
    y0 = h * 0.09                                        # just inside the margin
    count = 13 if w > 90 else 9
    for i in range(count):
        t = (i + 0.5) / count
        x0 = mx + w * 0.47 * (1 - 2 * t)
        length = tail * rnd.uniform(0.62, 1.0)
        amp, fr, ph = rnd.uniform(0.04, 0.085) * w, rnd.uniform(1.1, 1.9), rnd.uniform(0, 6.28)
        spread = (x0 - mx) * rnd.uniform(0.25, 0.6)
        pts = []
        for j in range(81):
            u = j / 80
            x = x0 + spread * u + amp * min(1.0, u * 2.5) * math.sin(ph + u * fr * 6.28)
            pts.append((x * q, (y0 + h * 0.13 * math.sin(math.pi * t) + u * length) * q))
        for j in range(80):
            u = j / 80
            d.line([pts[j], pts[j + 1]], fill=int(225 * (1 - u) ** 0.7 + 18), width=max(2, round((1.7 - 0.9 * u) * q)))
    for i, off in enumerate((-0.13, -0.035, 0.06, 0.145)):
        length = tail * (0.52, 0.74, 0.66, 0.46)[i]
        ph = rnd.uniform(0, 6.28)
        left, right, spine = [], [], []
        for j in range(61):
            u = j / 60
            x = mx + w * off + w * 0.07 * u * math.sin(ph + u * 7.5) + w * off * u * 0.5
            half = w * 0.042 * (1 - u) ** 0.7 * (0.75 + 0.45 * math.sin(u * 26 + i * 2)) + 0.4
            y = y0 + h * 0.1 + u * length
            left.append(((x - half) * q, y * q))
            right.append(((x + half) * q, y * q))
            spine.append((x * q, y * q))
        d.polygon(left + right[::-1], fill=84)
        d.line(left, fill=170, width=max(2, round(0.9 * q)), joint="curve")
        d.line(spine, fill=118, width=max(2, round(0.7 * q)), joint="curve")
    a = a.resize((tw, th), Image.LANCZOS)
    a = ImageChops.lighter(a, a.filter(ImageFilter.GaussianBlur(3 * s)).point(lambda v: min(255, v * 9 // 10)))
    white = Image.new("L", a.size, 235)
    tent = Image.merge("RGBA", [white, white, white, a])
    return bell, hi, tent, gon.resize((bw, bh), Image.LANCZOS)


def vgrad_l(w, h, y0, y1, v0, v1):
    col = Image.new("L", (1, h))
    for y in range(h):
        t = max(0.0, min(1.0, (y - y0) / max(1, y1 - y0)))
        col.putpixel((0, y), int(lerp(v0, v1, t)))
    return col.resize((w, h))


def glass_font(S, name):
    """Glass numerals: a clear body, brighter at top and bottom, a lit bevel and a soft glow."""
    s = S / 438
    f = font("Outfit", 126 * s * K, wght=450)
    l, t, r, b = f.getbbox("0123456789")
    cap = b - t
    pad = round(14 * s * K)
    Hh = math.ceil((cap + 2 * pad) / K)
    lit, dim, widths = {}, {}, {}
    for ch in "0123456789:":
        adv = f.getlength(ch)
        probe = Image.new("L", (round(2 * adv), 2 * b))
        ImageDraw.Draw(probe).text((adv / 2, 0), ch, font=f, fill=255)
        il, _, ir, _ = probe.getbbox()
        il, ir = il - adv / 2, ir - adv / 2               # the ink, without the font's uneven side room
        wd = math.ceil((ir - il) / K + 9 * s) if ch != ":" else math.ceil(adv / K + 4 * s)
        widths[ch] = wd
        W, H = wd * K, Hh * K
        m = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(m)
        if ch == ":":
            for cy in (0.30, 0.76):
                rr, y = 7.5 * s * K, pad + cap * cy
                d.ellipse([W / 2 - rr, y - rr, W / 2 + rr, y + rr], fill=255)
        else:
            d.text(((W - (ir - il)) / 2 - il, pad - t), ch, font=f, fill=255)
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fade = Image.new("L", (W, 1), 255)
        edge_px = round(5 * s * K)
        for i in range(edge_px):
            fade.putpixel((i, 0), 255 * i // edge_px)
            fade.putpixel((W - 1 - i, 0), 255 * i // edge_px)
        fade = fade.resize((W, H), Image.NEAREST)
        back = ImageChops.multiply(m.filter(ImageFilter.GaussianBlur(5 * s * K)), fade)
        g.alpha_composite(tint(back.point(lambda v: v * 120 // 255), (0, 6, 22)))
        halo = ImageChops.multiply(m.filter(ImageFilter.GaussianBlur(3.6 * s * K)), fade)
        g.alpha_composite(tint(halo.point(lambda v: v * 105 // 255), (190, 230, 255)))
        body = Image.new("L", (1, H))
        for y in range(H):
            u = max(0.0, min(1.0, (y - pad) / cap))
            body.putpixel((0, y), int(ramp([(0, "#e6e6e6"), (0.3, "#a0a0a0"), (0.55, "#6e6e6e"), (0.8, "#8c8c8c"), (1, "#cdcdcd")], u)[0]))
        fill = tint(ImageChops.multiply(m, body.resize((W, H))), (255, 255, 255))
        g.alpha_composite(fill)
        off = round(3.0 * s * K)
        blur = lambda im: im.filter(ImageFilter.GaussianBlur(1.1 * s * K))
        hi = ImageChops.multiply(m, blur(ImageChops.invert(ImageChops.offset(m, off, off))))
        lo = ImageChops.multiply(m, blur(ImageChops.invert(ImageChops.offset(m, -off, -off))))
        g.alpha_composite(tint(hi, (255, 255, 255)))
        g.alpha_composite(tint(lo.point(lambda v: v * 165 // 255), (255, 255, 255)))
        line = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(2 * round(1.1 * s * K) + 1)))
        g.alpha_composite(tint(line.point(lambda v: v * 230 // 255), (255, 255, 255)))
        lit[ch] = g.resize((wd, Hh), Image.LANCZOS)
        dim[ch] = night_glyph(m, fade, pad, cap, s).resize((wd, Hh), Image.LANCZOS)
    top = pad / K
    return lit, dim, widths, Hh, top, top + cap / K


def night_glyph(m, fade, pad, cap, s):
    """The same numeral with the lights turned down: solid, lit from above, with a faint glow in the water."""
    W, H = m.size
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    back = ImageChops.multiply(m.filter(ImageFilter.GaussianBlur(4 * s * K)), fade)
    g.alpha_composite(tint(back.point(lambda v: min(255, v * 2)), (0, 0, 0)))
    halo = ImageChops.multiply(m.filter(ImageFilter.GaussianBlur(3 * s * K)), fade)
    g.alpha_composite(tint(halo.point(lambda v: v * 22 // 255), (190, 230, 255)))
    col = Image.new("L", (1, H))
    for y in range(H):
        u = max(0.0, min(1.0, (y - pad) / cap))
        col.putpixel((0, y), int(ramp([(0, "#d2d2d2"), (0.45, "#a6a6a6"), (0.75, "#9a9a9a"), (1, "#b4b4b4")], u)[0]))
    lum = col.resize((W, H))
    edge = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(2 * round(1.1 * s * K) + 1)))
    lum = ImageChops.lighter(lum, edge.point(lambda v: v * 222 // 255))
    g.alpha_composite(Image.merge("RGBA", [lum, lum, lum, m]))
    return g


def night_sea(S, parts, motes):
    """Always-on artwork, grey for tinting: the jellyfish where they rest when lit, dimmed so that the thin body
    falls to black while rim, organs and every thread keep their shading."""
    s = S / 438

    def dimmed(im, black, level, gamma=0.9):
        lum = ImageChops.multiply(im.convert("L"), im.getchannel("A"))
        return lum.point([round(255 * level * max(0.0, (v / 255 - black) / (1 - black)) ** gamma) for v in range(256)])

    out = dimmed(motes.crop((0, 0, S, S)), 0.25, 0.4)
    for spec, bell, hi, tent, bxy, txy, organs in parts:
        lay = Image.new("L", (S, S), 0)
        lay.paste(dimmed(tent, 0.32, 0.93, 1.15), txy)
        body = ImageChops.lighter(dimmed(bell, 0.25, 0.95, 1.6), dimmed(hi, 0.07, 0.6, 1.1))
        body = ImageChops.lighter(body, organs.point(lambda v: v * 92 // 255 if v > 60 else 0))   # the clover of organs
        top = Image.new("L", (S, S), 0)
        top.paste(body, bxy)
        lay = ImageChops.lighter(lay, top)
        mid = (round(spec["cx"] * s), round(spec["cy"] * s))
        out = ImageChops.lighter(out, lay.rotate(-spec["tilt"], resample=Image.BICUBIC, center=mid))
    white = Image.new("L", (S, S), 255)
    return Image.merge("RGBA", [white, white, white, out])


def bmfont(name, glyphs):
    imgs, rows = {}, []
    for ch, im in glyphs.items():
        key = f"{name}_{ord(ch):x}"
        imgs[key] = im
        rows.append(f'<Character name="{xml_escape(ch)}" resource="{key}" width="{im.width}" height="{im.height}"/>')
    return imgs, f'<BitmapFont name="{name}">' + "".join(rows) + "</BitmapFont>"


def type_font(S, name, px, wght, track, colour):
    s = S / 438
    f = font("Outfit", px * s * K, wght=wght)
    H = round(px * 1.5 * s)
    _, t, _, b = f.getbbox("H0")
    y = (H * K - (b - t)) / 2 - t
    imgs, rows = {}, []
    for c in "0123456789 %ABCDEFGHIJLMNOPRSTUVWYabcdefghijlmnoprstuvwy":
        u = c.upper()
        key = f"{name}_{ord(u):x}"
        if key not in imgs:
            W = max(1, round(6 * s if u == " " else f.getlength(u) / K + track * s))
            m = Image.new("L", (W * K, H * K), 0)
            ImageDraw.Draw(m).text(((W * K - f.getlength(u)) / 2, y), u, font=f, fill=255)
            imgs[key] = tint(m.resize((W, H), Image.LANCZOS), hexrgb(colour))
        rows.append(f'<Character name="{c}" resource="{key}" width="{imgs[key].width}" height="{H}"/>')
    return imgs, f'<BitmapFont name="{name}">' + "".join(rows) + "</BitmapFont>", H


def scale_marks(S):
    """The battery depth scale: a fine track, ticks every tenth."""
    s = S / 438
    big, d = canvas(S, K)
    q, c = s * K, S * K / 2
    r = GAUGE_R * q
    d.arc([c - r, c - r, c + r, c + r], G0 - 90, G0 + SPAN - 90, fill=(255, 255, 255, 64), width=round(3 * q))
    for i in range(11):
        a = G0 + SPAN * i / 10
        ln = 11 if i % 5 == 0 else 6
        d.line([polar(c, c, r - 5 * q, a), polar(c, c, r - (5 + ln) * q, a)], fill=(255, 255, 255, 190 if i % 5 == 0 else 110), width=round(1.6 * q))
    return down(big, S)


def bead(S):
    s = S / 438
    n = round(26 * s)
    n += n % 2
    big = Image.new("RGBA", (n * K, n * K), (0, 0, 0, 0))
    c, r = n * K / 2, 5.4 * s * K
    ImageDraw.Draw(big).ellipse([c - r, c - r, c + r, c + r], fill=(255, 255, 255, 255))
    return glow(down(big, n), 3.2 * s, 1.5), n


def plankton(S):
    """Very sparse motes on a vertically seamless tile, stacked twice so it can rise for ever."""
    s = S / 438
    big = Image.new("L", (S * K, S * K), 0)
    d = ImageDraw.Draw(big)
    rnd = random.Random(41)
    for j in range(5):
        for i in range(5):
            if rnd.random() < 0.2:
                continue
            x = (i + rnd.random()) * S / 5
            y = (j + rnd.random()) * S / 5
            r = rnd.uniform(0.7, 1.6) * s
            a = rnd.randint(70, 180)
            for dy in (-S, 0, S):
                d.ellipse([(x - r) * K, (y + dy - r) * K, (x + r) * K, (y + dy + r) * K], fill=a)
    one = big.resize((S, S), Image.BOX)
    tile = Image.new("L", (S, 2 * S), 0)
    tile.paste(one, (0, 0))
    tile.paste(one, (0, S))
    return tint(ImageChops.lighter(tile, tile.filter(ImageFilter.GaussianBlur(2.2 * s))), (214, 240, 255))


def build(S):
    s = S / 438
    c = S // 2
    imgs, fonts = {}, []
    imgs["water"] = water(S)
    imgs["shafts"] = shafts(S)
    imgs["motes"] = plankton(S)
    imgs["marks"] = scale_marks(S)
    imgs["bead"], bn = bead(S)
    lit, dim, widths, dh, dtop, dbot = glass_font(S, "abt")
    for nm, glyphs in (("abt", lit), ("aba", dim)):
        g, xml = bmfont(nm, glyphs)
        imgs.update(g)
        fonts.append(xml)
    for nm, px, wght, track, col in (("abd", 23, 500, 2.6, "#ffffff"), ("abb", 19, 500, 2.2, "#ffffff"), ("abx", 23, 500, 2.6, "#c6c6c6")):
        g, xml, th = type_font(S, nm, px, wght, track, col)
        imgs.update(g)
        fonts.append(xml)

    def motion(target, expr):
        return f'<Transform target="{target}" value="{xml_escape(expr)}"><Animation duration="0.1" interpolation="LINEAR"/></Transform>'

    def wave(cycles, amp, base=0.0, ph=0.0):
        return f"{base:g} + {amp:g} * sin([SECOND_MILLISECOND] * {cycles * 2 * math.pi / 60:.6f} + {ph:g})"

    def tinted(res, x, y, w, h, i, inner="", alpha=255):
        return (f'<PartImage x="{x}" y="{y}" width="{w}" height="{h}" pivotX="0.5" pivotY="0.5" alpha="{alpha}" tintColor="{cfg(i)}">'
                f'{inner}<Image resource="{res}"/></PartImage>')

    jellies, stills, gons = [], [], []
    for n, j in enumerate(JELLIES):
        bell, hi, tent, organs = jelly(S, j)
        gons.append(organs)
        imgs.update({f"bell{n}": bell, f"bellhi{n}": hi, f"tent{n}": tent})
        x, y = round(j["cx"] * s), round(j["cy"] * s)
        bw, bh = bell.size
        tw, th = tent.size
        ty = y            # threads start just under the middle of the bell
        bx, by = x - bw // 2, y - bh // 2
        tx = x - tw // 2
        stills.append((n, bx, by, bw, bh, tx, ty, tw, th))
        beat = j["beats"]
        # the bell squeezes (narrower, taller) and relaxes; the trailing threads lag behind it
        pulse = (f'<Group name="pulse{n}" x="{bx}" y="{by}" width="{bw}" height="{bh}" pivotX="0.5" pivotY="0.5">'
                 + motion("scaleX", wave(beat, -0.075, 1.0, j["ph"])) + motion("scaleY", wave(beat, 0.06, 1.0, j["ph"]))
                 + tinted(f"bell{n}", 0, 0, bw, bh, 1) + part_image(f"bellhi{n}", 0, 0, bw, bh) + "</Group>")
        trail = (f'<Group name="trail{n}" x="{tx}" y="{ty}" width="{tw}" height="{th}" pivotX="0.5" pivotY="0">'
                 + motion("angle", wave(j["dx"] * 3, 3.5, 0, j["ph"] + 1.0))
                 + motion("scaleY", wave(beat, -0.045, 1.0, j["ph"] - 1.3))
                 + motion("scaleX", wave(beat, 0.05, 1.0, j["ph"] - 1.3))
                 + tinted(f"tent{n}", 0, 0, tw, th, 1) + "</Group>")
        jellies.append(f'<Group name="jelly{n}" x="0" y="0" width="{S}" height="{S}" pivotX="{x / S:.4f}" pivotY="{y / S:.4f}" angle="{j["tilt"]}">'
                       + motion("x", wave(j["dx"], round(j["ax"] * s), 0, j["ph"]))
                       + motion("y", wave(j["dy"], round(j["ay"] * s), 0, j["ph"] * 1.7))
                       + trail + pulse + "</Group>")

    drift = (f'<Group name="motes" x="0" y="0" width="{S}" height="{2 * S}">'
             f'<Transform target="y" value="{xml_escape(f"0 - {S} * fract([SECOND_MILLISECOND] / 60)")}"/>'
             f'{part_image("motes", 0, 0, S, 2 * S)}</Group>')
    sway = (f'<Group name="shafts" x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0">'
            + motion("angle", wave(2, 3.0)) + tinted("shafts", 0, 0, S, S, 2, alpha=215) + "</Group>")

    r = round(GAUGE_R * s)
    end = f"{G0} + {SPAN} * [BATTERY_PERCENT] / 100"
    fill = (f'<PartDraw x="0" y="0" width="{S}" height="{S}"><Arc centerX="{c}" centerY="{c}" width="{2 * r}" height="{2 * r}" startAngle="{G0}" endAngle="{G0}">'
            f'<Transform target="endAngle" value="{xml_escape(end)}"/>'
            f'<Stroke color="{cfg(1)}" thickness="{round(4 * s)}" cap="ROUND"/></Arc></PartDraw>')
    marker = (f'<Group name="marker" x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">'
              f'<Transform target="angle" value="{xml_escape(end)}"/>'
              f'{part_image("bead", c - bn // 2, c - r - bn // 2, bn, bn)}</Group>')

    def clock(fam, y, tint_i=None):
        x = time_text("h:mm", 0, y, S, dh, fam, dh)
        return x.replace("<DigitalClock ", f'<DigitalClock tintColor="{cfg(tint_i)}" ', 1) if tint_i is not None else x

    ty_time = round(TIME_CY * s - (dtop + dbot) / 2)

    def line(fam, cy, template, params, tint_i=None):
        px = 23 if fam in ("abd", "abx") else 19
        h = round(px * 1.5 * s)
        x = text(c - round(110 * s), round(cy * s) - h // 2, round(220 * s), h, template, params, size=h, family=fam, bitmap=True)
        return x.replace("<PartText ", f'<PartText tintColor="{cfg(tint_i)}" ', 1) if tint_i is not None else x

    DATE = ("%s %s %s", ["[DAY_OF_WEEK_S]", "[DAY]", "[MONTH_S]"])
    BATT = ("BATTERY %s%%", ["[BATTERY_PERCENT]"])
    date_y, batt_y = 286, 320

    # always-on: the same jellyfish in the same places, the same numerals and the date
    parts = []
    for n, bx, by, bw, bh, tx, ty, tw, th in stills:
        parts.append((JELLIES[n], imgs[f"bell{n}"], imgs[f"bellhi{n}"], imgs[f"tent{n}"], (bx, by), (tx, ty), gons[n]))
    imgs["aod"] = night_sea(S, parts, imgs["motes"])

    scene = "\n    ".join([
        group("active", S, [
            tinted("water", 0, 0, S, S, 0), sway, drift,
            *jellies,
            tinted("marks", 0, 0, S, S, 2), fill, marker,
            clock("abt", ty_time, 2),
            line("abd", date_y, *DATE, tint_i=2), line("abb", batt_y, *BATT, tint_i=1),
        ], "active"),
        group("ambient", S, [tinted("aod", 0, 0, S, S, 1), clock("aba", ty_time, 2), line("abx", date_y, *DATE, tint_i=1)], "ambient"),
    ])

    configs, strings = theme_config(THEMES, label="Colour")

    # picker thumbnail: Blue at 10:08
    cols = [hexrgb(x) for x in THEMES[0][1]]

    def mul(im, i):
        return Image.merge("RGBA", [ch.point(lambda v, m=m: v * m // 255) for ch, m in zip(im.split(), cols[i] + (255,))])
    pre = mul(imgs["water"], 0)
    pre.alpha_composite(mul(imgs["shafts"], 2))
    for n, bx, by, bw, bh, tx, ty, tw, th in stills:
        lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        lay.paste(mul(imgs[f"tent{n}"], 1), (tx, ty))
        tilt, mid = -JELLIES[n]["tilt"], (round(JELLIES[n]["cx"] * s), round(JELLIES[n]["cy"] * s))
        pre.alpha_composite(lay.rotate(tilt, resample=Image.BICUBIC, center=mid))
        lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        lay.paste(mul(imgs[f"bell{n}"], 1), (bx, by))
        lay.alpha_composite(imgs[f"bellhi{n}"], (bx, by))
        pre.alpha_composite(lay.rotate(tilt, resample=Image.BICUBIC, center=mid))
    pre.alpha_composite(mul(imgs["marks"], 2))
    x = (S - sum(widths[ch] for ch in "10:08")) // 2
    for ch in "10:08":
        pre.alpha_composite(mul(lit[ch], 2), (x, ty_time))
        x += widths[ch]
    return dict(images=imgs, scene=scene, preview=circle_clip(pre), bitmap_fonts="\n    ".join(fonts),
                configs=configs, strings=strings)
