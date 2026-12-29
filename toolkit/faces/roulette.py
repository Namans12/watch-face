"""Roulette: a classic wheel seen from above, read as a clock. A lacquered wooden bowl, sixty red and black
pockets (one green, at twelve) set exactly on the minutes, chrome diamond deflectors on the hours, a brass
turret and brass hands. The ivory ball runs round its track once a minute as the seconds."""
from faces.lib import *
from faces.guilloche import smooth, shadow, silhouette_shadow, facet_hand, metal_cap, outline_hand, tinted, shadow_part

NAME = "Roulette"
CLOCK = "ANALOG"

# lacquered wood of the bowl and cone
THEMES = [
    ("Mahogany", ["#a43a1c"]),
    ("Ebony", ["#4a3c36"]),
    ("Royal blue", ["#234cb8"]),
]

# radii on the 438 px dial
R_LIP = 205      # inner edge of the raised rim
R_BALL = 193     # centre line of the ball track
R_DIA = 174      # deflectors
R_OUT, R_IN = 159, 125  # pocket ring

BRASS = [(0, "#4a300b"), (0.35, "#8f6a24"), (0.62, "#d2a94f"), (0.85, "#f6da8e"), (1, "#fff6d0")]
CHROME = [(0, "#2b2f36"), (0.35, "#6d747e"), (0.62, "#b9c0c9"), (0.85, "#e9edf2"), (1, "#ffffff")]
LIGHT = -45  # clock bearing of the light (upper left)


def E(cx, cy, r, k):
    return [(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k]


def lam(deg):
    return math.cos(math.radians(deg - LIGHT))


def rgb(stops, t, a=255):
    return tuple(int(v) for v in ramp(stops, t)) + (a,)


def sector(cx, cy, r0, r1, a0, a1, k, n=4):
    pts = [polar(cx, cy, r1, a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    pts += [polar(cx, cy, r0, a1 - (a1 - a0) * i / n) for i in range(n + 1)]
    return [(x * k, y * k) for x, y in pts]


def metal_ring(d, c, r0, r1, stops, k, base=0.56):
    """A turned, rounded metal ring: bright where it faces the light, with a second glint opposite."""
    for i in range(180):
        a = i * 2.0
        L = lam(a + 1)
        tw = math.cos(math.radians(2 * (a + 1 - LIGHT)))
        for q, gain in enumerate((-0.16, 0.06, 0.24, 0.04, -0.24)):
            u0, u1 = r0 + (r1 - r0) * q / 5, r0 + (r1 - r0) * (q + 1) / 5 + 0.25
            d.polygon(sector(c, c, u0, u1, a, a + 2.3, k, 1), fill=rgb(stops, base + 0.17 * L + 0.17 * tw + gain))


def wood(S):
    """Greyscale lacquered wood (tinted): the dished bowl with its ring grain and a veneered cone."""
    c, f = S / 2, S / 438
    rnd = random.Random(5)

    def fn(x, y):
        dx, dy = (x - c) / f, (y - c) / f
        r = math.hypot(dx, dy)
        a = math.atan2(dx, -dy)
        L = math.cos(a - math.radians(LIGHT))
        if r > R_OUT:  # bowl: grain follows the turning
            u, v = math.cos(a) * 2.2, math.sin(a) * 2.2
            w = 9 * fbm3(u, v, r / 40, 3, 3)
            g = fbm3(u * 1.6, v * 1.6, (r + w) / 3.6, 3, 11)
            val = 0.74 + 0.75 * (g - 0.5) + 0.10 * (fbm3(u * 9, v * 9, r / 2.2, 2, 4) - 0.5)
            if r > R_LIP:  # rounded outer lip
                t = (r - R_LIP) / (219 - R_LIP)
                val *= 0.66 + 0.55 * math.sin(math.pi * min(1, t)) + 0.28 * L * (1 - t * 1.6)
            else:  # the dish: its far wall catches the light
                t = (r - R_OUT) / (R_LIP - R_OUT)
                val *= 0.90 - 0.22 * L
                val *= 1 - 0.50 * smooth(0.62, 1.0, t)  # shade under the lip
                q = (r - R_BALL) / 9.5
                if abs(q) < 1:  # the sunk ball track
                    val *= 1 - 0.30 * math.sqrt(1 - q ** 4)
                val += (0.16 + 0.10 * -L) * math.exp(-((r - R_BALL + 10.5) / 1.3) ** 2)  # its polished inner edge
                val *= 1 - 0.30 * smooth(0.22, 0.0, t)
        else:  # cone: eight book-matched leaves of veneer
            b = (math.degrees(a) - 22.5) % 90
            b = b if b < 45 else 90 - b  # mirrored about each joint
            t = math.radians(b)
            px, py = r * math.cos(t), r * math.sin(t)
            w = 14 * fbm3(px / 34, py / 34, 0.3, 3, 9)
            g = fbm3((py + w) / 5.0, px / 46, 1.7, 3, 21)
            val = 0.70 + 0.85 * (g - 0.5) + 0.07 * (rnd.random() - 0.5)
            val *= 0.86 + 0.20 * L * smooth(20, 110, r)
            val *= 1.04 if int((math.degrees(a) - 22.5) % 360 // 45) % 2 else 0.95
            val *= 1 - 0.35 * smooth(R_IN - 24, R_IN, r)
        g = 255 * max(0.0, min(1.0, val + 0.012 * (rnd.random() - 0.5)))
        return (g, g, g)
    return field(S, fn, dither=0.0)


def gloss(S):
    """Untinted reflections in the lacquer: a long window light on the lip and soft patches on the wood."""
    k, c, f = 2, S / 2, S / 438
    im = Image.new("L", (S * k, S * k), 0)

    def streak(r, a0, a1, w, alpha, blur):
        m = Image.new("L", im.size, 0)
        d = ImageDraw.Draw(m)
        n = 40
        for i in range(n):
            u = (i + 0.5) / n
            al = int(alpha * math.sin(math.pi * u) ** 1.4)
            d.polygon(sector(c, c, (r - w / 2) * f, (r + w / 2) * f, a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n + 0.3, k), fill=al)
        im.paste(ImageChops.screen(im, m.filter(ImageFilter.GaussianBlur(blur * f * k))))

    streak(213, -100, 5, 4.0, 190, 1.2)
    streak(213, -80, -22, 1.6, 230, 0.5)
    streak(214, 110, 180, 2.5, 85, 1.2)
    streak(184, 95, 180, 16, 60, 6)
    streak(186, -88, -30, 8, 36, 5)
    streak(92, -92, -2, 34, 40, 14)
    streak(101, 115, 160, 16, 20, 9)
    out = Image.new("RGBA", (S, S), (255, 240, 225, 0))
    out.putalpha(down(im, S))
    return out


def pockets(S):
    """The sixty pockets, the brass frets and rings round them."""
    k, c, f = 4, S / 2, S / 438
    im, d = canvas(S, k)
    r0, r1 = R_IN * f, R_OUT * f
    for i in range(60):
        a = i * 6
        base = "#0f7a43" if i == 0 else "#b3141f" if i % 2 else "#17130f"
        col = hexrgb(base)
        L = lam(a)
        # five bands: the sunk outer wall in shade, the floor lit towards the inner lip
        for q, m in enumerate((1.18, 1.02, 0.86, 0.66, 0.40)):
            u0, u1 = r0 + (r1 - r0) * q / 5, r0 + (r1 - r0) * (q + 1) / 5 + 0.3
            gain = m * (1 - 0.16 * L)
            lift = 16 * max(0, L) ** 6 * (1 if q < 2 else 0)
            d.polygon(sector(c, c, u0, u1, a - 3, a + 3.05, k), fill=tuple(int(min(255, v * gain + lift)) for v in col) + (255,))
    # a soft wet sheen on each lacquered floor
    g = Image.new("L", im.size, 0)
    dg = ImageDraw.Draw(g)
    for i in range(60):
        a = i * 6
        al = int(22 + 62 * max(0, lam(a)) ** 2 + 22 * max(0, -lam(a)) ** 4)
        dg.polygon(sector(c, c, r0 + 4 * f, r0 + 15 * f, a - 1.6, a + 0.1, k), fill=al)
    shine = Image.new("RGBA", im.size, (255, 232, 222, 0))
    shine.putalpha(g.filter(ImageFilter.GaussianBlur(1.3 * f * k)))
    im.alpha_composite(shine)
    d = ImageDraw.Draw(im)
    # frets
    for i in range(60):
        a = i * 6 + 3
        x0, y0 = polar(c, c, r0, a)
        x1, y1 = polar(c, c, r1, a)
        d.line([(x0 + 0.7 * f) * k, (y0 + 1.0 * f) * k, (x1 + 0.7 * f) * k, (y1 + 1.0 * f) * k], fill=(0, 0, 0, 170), width=round(1.8 * f * k))
        d.line([x0 * k, y0 * k, x1 * k, y1 * k], fill=rgb(BRASS, 0.64 + 0.2 * abs(math.sin(math.radians(a - LIGHT)))), width=round(1.7 * f * k))
        d.line([(x0 - 0.35 * f) * k, (y0 - 0.45 * f) * k, (x1 - 0.35 * f) * k, (y1 - 0.45 * f) * k], fill=(255, 242, 196, 150), width=round(0.6 * f * k))
    for ri, ro in ((r1 - 0.5 * f, r1 + 5.5 * f), (r0 - 5.0 * f, r0 + 0.8 * f)):
        d.ellipse(E(c, c, ro + 1.1 * f, k), outline=(20, 8, 0, 190), width=round(1.3 * f * k))
        metal_ring(d, c, ri, ro, BRASS, k)
        d.ellipse(E(c, c, ri, k), outline=(30, 14, 0, 200), width=round(0.9 * f * k))
    # brass stringing on the rim and inlay lines at the veneer joints
    d.ellipse(E(c, c, (R_LIP + 1.6) * f, k), outline=(10, 4, 0, 170), width=round(1.6 * f * k))
    metal_ring(d, c, (R_LIP - 1.4) * f, (R_LIP + 1.4) * f, BRASS, k)
    for i in range(8):
        a = 22.5 + i * 45
        x0, y0 = polar(c, c, 34 * f, a)
        x1, y1 = polar(c, c, r0 - 6 * f, a)
        d.line([x0 * k, y0 * k, x1 * k, y1 * k], fill=rgb(BRASS, 0.55 + 0.14 * lam(a), 210), width=round(1.1 * f * k))
    d.ellipse(E(c, c, 218.4 * f, k), outline=(0, 0, 0, 200), width=round(1.4 * f * k))
    return down(im, S)


def deflectors(S):
    """Twelve faceted chrome diamonds on the hours, a pair at twelve, with their own shadows."""
    k, c, f = 4, S / 2, S / 438
    im, d = canvas(S, k)

    def gem(ang, off, length, width):
        a = math.radians(ang)
        ux, uy = math.sin(a), -math.cos(a)
        px, py = -uy, ux
        cx, cy = c + ux * R_DIA * f + px * off * f, c + uy * R_DIA * f + py * off * f

        def P(u, v):
            return ((cx + (ux * u + px * v) * f) * k, (cy + (uy * u + py * v) * f) * k)
        h, w = length / 2, width / 2
        O, I, A, B, M = P(h, 0), P(-h, 0), P(0, w), P(0, -w), P(0, 0)
        for tri, (nu, nv) in (((O, A, M), (1, 1)), ((O, B, M), (1, -1)), ((I, A, M), (-1, 1)), ((I, B, M), (-1, -1))):
            nx, ny = ux * nu * 0.55 + px * nv, uy * nu * 0.55 + py * nv
            t = (nx * -0.7 + ny * -0.72) / math.hypot(nx, ny)
            d.polygon(tri, fill=rgb(CHROME, 0.56 + 0.44 * t))
        d.line([O, A, I, B, O], fill=(30, 24, 22, 190), width=round(0.7 * f * k), joint="curve")
        d.line([O, I], fill=(255, 255, 255, 170), width=round(0.6 * f * k))

    for h in range(12):
        if h == 0:
            gem(0, -6.5, 27, 11)
            gem(0, 6.5, 27, 11)
        elif h % 3 == 0:
            gem(h * 30, 0, 29, 16)
        else:
            gem(h * 30, 0, 24, 12.5)
    out = im.resize((S, S), Image.LANCZOS)
    return shadow(out, round(2 * f), round(3 * f), 1.8 * f, 165)


def turret(S):
    """The brass turret: a turned boss carrying four short arms with ball ends."""
    k, c, f = 4, S / 2, S / 438
    im, d = canvas(S, k)

    def ball(x, y, r):
        for i in range(14):
            t = i / 13
            rr = r * (1 - 0.9 * t)
            d.ellipse(E(x - 0.34 * r * t, y - 0.38 * r * t, rr, k), fill=rgb(BRASS, 0.22 + 0.78 * t ** 1.3))

    for a in (45, 135, 225, 315):
        x0, y0 = polar(c, c, 18 * f, a)
        x1, y1 = polar(c, c, 48 * f, a)
        for w, t, o in ((7.0, 0.22, 0), (4.6, 0.55, -0.5), (1.6, 0.9, -1.2)):
            d.line([(x0 + o * f) * k, (y0 + o * f) * k, (x1 + o * f) * k, (y1 + o * f) * k], fill=rgb(BRASS, t), width=round(w * f * k))
        ball(x1, y1, 7.2 * f)
    d.ellipse(E(c, c, 31 * f, k), fill=rgb(BRASS, 0.12))
    metal_ring(d, c, 24 * f, 30 * f, BRASS, k)
    for i in range(22):
        t = i / 21
        d.ellipse(E(c - 5 * f * t, c - 6 * f * t, 23.5 * f * (1 - 0.82 * t), k), fill=rgb(BRASS, 0.34 + 0.5 * t ** 1.5))
    for r in (18.5, 14):
        d.ellipse(E(c, c, r * f, k), outline=(90, 62, 14, 150), width=round(0.8 * f * k))
    out = im.resize((S, S), Image.LANCZOS)
    return shadow(out, round(4 * f), round(6 * f), 3.0 * f, 150)


def date_box(S):
    c, f = S / 2, S / 438
    return c, c + 82 * f, 40 * f, 30 * f


def date_window(S):
    """A brass-framed ivory aperture let into the cone."""
    k, f = 4, S / 438
    x, y, w, h = date_box(S)
    im, d = canvas(S, k)

    def rr(g, **kw):
        d.rounded_rectangle([(x - w / 2 - g) * k, (y - h / 2 - g) * k, (x + w / 2 + g) * k, (y + h / 2 + g) * k], radius=(4 + g) * f * k, **kw)

    rr(5 * f, fill=(40, 20, 0, 230))
    for i, t in enumerate((0.95, 0.82, 0.66, 0.5, 0.42, 0.55, 0.75)):
        rr((4.2 - i * 0.6) * f, fill=rgb(BRASS, t))
    rr(0, fill=(58, 34, 4, 255))
    rr(-0.8 * f, fill=(245, 236, 214, 255))
    out = shadow(im.resize((S, S), Image.LANCZOS), round(2 * f), round(3 * f), 2.0 * f, 140)
    # the frame's upper edge shades the paper
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    for i, al in enumerate((110, 68, 34, 14)):
        yy = round(y - h / 2 + 1 + i)
        ds.line([round(x - w / 2) + 2, yy, round(x + w / 2) - 3, yy], fill=(60, 34, 8, al))
    out.alpha_composite(sh)
    return out


def hand(S, L, w, tail):
    """Brass dauphine with a lit and a shaded flank, rimmed in dark so it stands off brass and lacquer."""
    seg = [(L, 0.5), (L * 0.60, w * 0.34), (L * 0.20, w / 2), (L * 0.06, w * 0.34), (-tail, w * 0.27)]
    img = facet_hand(S, [seg], [(0, "#fff4cc"), (0.6, "#ffe49b"), (1, "#f1c870")], [(0, "#c99b42"), (1, "#a87a2a")],
                     edge_lit="#fffbe8", edge_dark="#3a2400", ridge="#fffdf2")
    img = down(img, S)
    a = img.getchannel("A")
    rim = a.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.5))
    out = Image.new("RGBA", (S, S), (28, 12, 0, 0))
    out.putalpha(rim.point(lambda v: v * 235 // 255))
    out.alpha_composite(img)
    return out, [seg]


def ball_sprite(S):
    """Ivory ball with a shadow cast down-right on the track."""
    f, k = S / 438, 6
    n = round(32 * f) // 2 * 2
    m = n / 2
    sh = Image.new("RGBA", (n * k, n * k), (0, 0, 0, 0))
    r = 8.4 * f
    ImageDraw.Draw(sh).ellipse(E(m + 3.6 * f, m + 4.6 * f, r * 1.02, k), fill=(0, 0, 0, 170))
    im = sh.filter(ImageFilter.GaussianBlur(2.0 * f * k))
    d = ImageDraw.Draw(im)
    for i in range(30):
        t = i / 29
        col = rgb([(0, "#8d7856"), (0.3, "#cdbb94"), (0.62, "#f3e8cc"), (1, "#fffdf6")], t ** 0.8)
        d.ellipse(E(m - 0.36 * r * t, m - 0.40 * r * t, r * (1 - 0.86 * t), k), fill=col)
    d.ellipse(E(m - 2.7 * f, m - 3.0 * f, 1.5 * f, k), fill=(255, 255, 255, 255))
    return im.resize((n, n), Image.LANCZOS)


def ambient(S):
    k, c, f = 3, S / 2, S / 438
    im, d = canvas(S, k)
    for ri in (R_OUT, R_IN):
        d.ellipse(E(c, c, ri * f, k), outline=(104, 80, 40, 255), width=round(1.0 * f * k))
    for i in range(12):
        x0, y0 = polar(c, c, (R_IN + 3) * f, i * 30 + 3)
        x1, y1 = polar(c, c, (R_OUT - 3) * f, i * 30 + 3)
        d.line([x0 * k, y0 * k, x1 * k, y1 * k], fill=(92, 72, 38, 255), width=round(1.0 * f * k))
        x0, y0 = polar(c, c, (R_IN + 3) * f, i * 30 - 3)
        x1, y1 = polar(c, c, (R_OUT - 3) * f, i * 30 - 3)
        d.line([x0 * k, y0 * k, x1 * k, y1 * k], fill=(92, 72, 38, 255), width=round(1.0 * f * k))
    d.polygon(sector(c, c, (R_IN + 4) * f, (R_OUT - 4) * f, -2.2, 2.2, k), fill=(20, 116, 66, 255))
    for h in range(12):
        w = 6.0 if h % 3 == 0 else 4.5
        offs = (-6, 6) if h == 0 else (0,)
        for off in offs:
            pts = []
            for u, v in ((12, 0), (0, w), (-12, 0), (0, -w)):
                a = math.radians(h * 30)
                ux, uy = math.sin(a), -math.cos(a)
                pts.append(((c + (ux * (R_DIA + u) - uy * (v + off)) * f) * k, (c + (uy * (R_DIA + u) + ux * (v + off)) * f) * k))
            d.line(pts + pts[:2], fill=(148, 152, 160, 255), width=round(1.1 * f * k), joint="curve")
    x, y, w, h = date_box(S)
    d.rounded_rectangle([(x - w / 2) * k, (y - h / 2) * k, (x + w / 2) * k, (y + h / 2) * k], radius=4 * k, outline=(110, 86, 44, 255), width=round(1.2 * f * k))
    return down(im, S)


def date_text(S, colour, weight):
    x, y, w, h = date_box(S)
    fs = round(21 * S / 438)
    return text(x - w / 2, y - fs * 0.8, w, fs * 1.6, "%s", ["[DAY]"], size=fs, color=colour, weight=weight)


def ball_part(S, sprite):
    """The ball orbits with the seconds; its sprite turns back by as much, so light and shadow stay put."""
    n = sprite.width
    back = SECOND_GLIDE.replace("[SECOND_MILLISECOND] * 6", "360 - [SECOND_MILLISECOND] * 6").replace(
        'angleDirection="CLOCKWISE"', 'angleDirection="COUNTER_CLOCKWISE"')
    ball = part_image("ball", S / 2 - n / 2, S / 2 - R_BALL * S / 438 - n / 2, n, n, inner=back)
    return f'<Group name="ball" x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}{ball}</Group>'


def build(S):
    f = S / 438
    top = pockets(S)
    top.alpha_composite(deflectors(S))
    top.alpha_composite(turret(S))
    top.alpha_composite(date_window(S))
    imgs = {"wood": wood(S), "gloss": gloss(S), "top": top, "ball": ball_sprite(S),
            "cap": metal_cap(S, 10.5 * f, BRASS, rim="#3a2400", sh=(2, 3, 2.0, 140))}
    imgs["hour"], hs = hand(S, 104 * f, 17 * f, 22 * f)
    imgs["minute"], ms = hand(S, 151 * f, 13 * f, 27 * f)
    imgs["hour_sh"] = silhouette_shadow(imgs["hour"], 2.6 * f, 150)
    imgs["minute_sh"] = silhouette_shadow(imgs["minute"], 2.8 * f, 135)
    imgs["aod"] = ambient(S)
    imgs["hour_aod"] = outline_hand(S, hs, col=(214, 176, 100), w=1.6)
    imgs["minute_aod"] = outline_hand(S, ms, col=(214, 176, 100), w=1.5)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    configs, strings = theme_config(THEMES, label="Wood")
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("wood", S), 0),
            full_image("gloss", S),
            full_image("top", S),
            date_text(S, "#2a1606", "BOLD"),
            ball_part(S, imgs["ball"]),
            shadow_part("hour_sh", S, hour_expr, round(4 * f), round(6 * f)),
            rotating("hour", S, hour_expr),
            shadow_part("minute_sh", S, min_expr, round(5 * f), round(8 * f)),
            rotating("minute", S, min_expr),
            full_image("cap", S),
        ], "active"),
        group("ambient", S, [full_image("aod", S), date_text(S, "#b79c68", "NORMAL"), hands(S, "hour_aod", "minute_aod")], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("roulette", S, "10:08:32", spec=spec).convert("RGB")
    return spec
