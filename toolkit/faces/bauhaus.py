"""Bauhaus: a 1920s modernist composition built from layered matte card. A yellow triangle, a blue
circle (carrying the date), a red square and a black half disc sit on the four cardinal points of one
circle; eight small ink bars mark the other hours. The hands are shapes of the same language: a broad
short bar for the hour, a slim long bar for the minute, and a small red disc that rides the rim of the
central card plate once a minute. Colourways Primary, Night and Sage tint the card live."""
from faces.lib import *
from faces.guilloche import column, mul, shadow, silhouette_shadow, shadow_part, tinted

NAME = "Bauhaus"
CLOCK = "ANALOG"

# ground, triangle, circle, square (and seconds), ink (hands, half disc, bars), paper-pale ink for always-on
THEMES = [
    ("Primary", ["#ece5d4", "#f2b718", "#1f4c9c", "#cb331f", "#1c1b19", "#e4dcc8"]),
    ("Night", ["#202228", "#eab21d", "#2d5db5", "#d4432c", "#e8e2d2", "#e8e2d2"]),
    ("Sage", ["#c2c8b1", "#dca63f", "#31536a", "#a8462c", "#20251d", "#d7dcc6"]),
]
DATE_INK = "#f6f1e4"
K = 4


def _geom(S):
    """(ring of the four shapes, shape size unit, plate radius / seconds orbit, hour length, minute length)"""
    return S * 0.388, S * 0.150, S * 0.2736, S * 0.208, S * 0.302


def _mask(S, draw):
    m = Image.new("L", (S * K, S * K), 0)
    draw(ImageDraw.Draw(m))
    return m.resize((S, S), Image.LANCZOS)


def _grain(S, amp, seed):
    rnd = random.Random(seed)
    n = Image.new("L", (S, S))
    n.putdata([int(128 + rnd.uniform(-amp, amp)) for _ in range(S * S)])
    soft = Image.new("L", (S // 6, S // 6))
    soft.putdata([int(128 + rnd.uniform(-amp, amp)) for _ in range((S // 6) ** 2)])
    return ImageChops.add(n, soft.resize((S, S), Image.BICUBIC), 1, -128)


def _lit(S, base, box, fall, seed, amp=5):
    """Greyscale card surface: a soft upper-left light across `box`, plus paper tooth."""
    x0, y0, x1, y1 = box
    w, h = max(1, int(x1 - x0)), max(1, int(y1 - y0))
    g = Image.new("L", (16, 16))
    g.putdata([int(max(0, min(255, base + fall * (1 - (i + j) / 15)))) for j in range(16) for i in range(16)])
    lum = Image.new("L", (S, S), base)
    lum.paste(g.resize((w, h), Image.BILINEAR), (int(x0), int(y0)))
    return ImageChops.add(lum, _grain(S, amp, seed), 1, -128)


def _card(S, mask, lum, hi=150, lo=80):
    """A cut card plate: tinted surface with a lit upper-left arris and a shaded lower-right one."""
    top = ImageChops.subtract(mask, ImageChops.offset(mask, 1, 1))
    bot = ImageChops.subtract(mask, ImageChops.offset(mask, -1, -1))
    lum = Image.composite(Image.new("L", (S, S), 255), lum, top.point(lambda v: v * hi // 255))
    lum = Image.composite(Image.new("L", (S, S), 0), lum, bot.point(lambda v: v * lo // 255))
    return tint(mask, lum.convert("RGB"))


def _shadow_of(mask, dx, dy, blur, alpha):
    """Untinted drop shadow of a plate (contact line plus a soft cast)."""
    base = tint(mask, (0, 0, 0))
    out = shadow(base, dx, dy, blur, alpha, keep=False)
    out.alpha_composite(shadow(base, 1, 1, 0.8, alpha // 2, keep=False))
    return out


def ground(S):
    lum = _lit(S, 238, (0, 0, S, S), 14, 3, 4)
    fib = Image.new("L", (S * 2, S * 2), 0)
    d = ImageDraw.Draw(fib)
    rnd = random.Random(9)
    for _ in range(int(S * 2.2)):
        x, y, a, ln = rnd.uniform(0, S * 2), rnd.uniform(0, S * 2), rnd.uniform(0, 6.3), rnd.uniform(4, 13)
        d.line([x, y, x + math.cos(a) * ln, y + math.sin(a) * ln], fill=rnd.randint(30, 80), width=1)
    lum = ImageChops.subtract(lum, fib.resize((S, S), Image.LANCZOS).point(lambda v: v // 6))
    return lum.convert("RGBA")


def plate(S):
    c, r = S / 2, _geom(S)[2]
    m = _mask(S, lambda d: d.ellipse([(c - r) * K, (c - r) * K, (c + r) * K, (c + r) * K], fill=255))
    lum = _lit(S, 246, (c - r, c - r, c + r, c + r), 9, 4, 3)
    return m, _card(S, m, lum, 255, 36)


def plate_arris(S, m):
    """A whisper of light on the plate's upper-left cut edge (keeps it readable on the dark card)."""
    top = ImageChops.subtract(m, ImageChops.offset(m, 1, 2))
    return tint(top.point(lambda v: v * 34 // 255), (255, 255, 255))


def shapes(S):
    """{name: (mask, greyscale card)} for the four cardinal shapes."""
    c = S / 2
    rm, u, *_ = _geom(S)
    out = {}

    def add(name, box, draw, base, fall, seed):
        m = _mask(S, draw)
        out[name] = (m, _card(S, m, _lit(S, base, box, fall, seed, 4)))

    # triangle at 12, apex towards the centre; centred on its bounding box
    w, h = u * 1.10, u * 0.93
    y = c - rm
    add("tri", (c - w / 2, y - h / 2, c + w / 2, y + h / 2),
        lambda d: d.polygon([((c - w / 2) * K, (y - h / 2) * K), ((c + w / 2) * K, (y - h / 2) * K), (c * K, (y + h / 2) * K)], fill=255),
        238, 17, 11)
    # circle at 3
    x, r = c + rm, u / 2
    add("circ", (x - r, c - r, x + r, c + r), lambda d: d.ellipse([(x - r) * K, (c - r) * K, (x + r) * K, (c + r) * K], fill=255), 232, 23, 12)
    # square at 6
    a, y6 = u * 0.425, c + rm
    add("sq", (c - a, y6 - a, c + a, y6 + a), lambda d: d.rectangle([(c - a) * K, (y6 - a) * K, (c + a) * K - 1, (y6 + a) * K - 1], fill=255), 236, 19, 13)
    # half disc at 9, flat side towards the centre
    R = u * 0.54
    x9 = c - rm
    xc = x9 + R / 2
    add("half", (x9 - R / 2, c - R, x9 + R / 2, c + R),
        lambda d: d.pieslice([(xc - R) * K, (c - R) * K, (xc + R) * K, (c + R) * K], 90, 270, fill=255), 236, 19, 14)
    return out


def bars(S, col=(255, 255, 255), only=None, w=None):
    """Eight small radial bars for the hours between the shapes."""
    c = S / 2
    rm = _geom(S)[0]
    im, d = canvas(S, K)
    w = w or S * 0.0105
    for h in (1, 2, 4, 5, 7, 8, 10, 11):
        x0, y0 = polar(c, c, rm - S * 0.019, h * 30)
        x1, y1 = polar(c, c, rm + S * 0.019, h * 30)
        d.line([x0 * K, y0 * K, x1 * K, y1 * K], fill=col + (255,), width=round(w * K))
    return down(im, S)


def _bar_mask(S, width, length, tail):
    c = S / 2
    return _mask(S, lambda d: d.rectangle([(c - width / 2) * K, (c - length) * K, (c + width / 2) * K - 1, (c + tail) * K - 1], fill=255))


def hand(S, width, length, tail):
    """(tinted greyscale bar, untinted arris overlay)"""
    m = _bar_mask(S, width, length, tail)
    body = tint(m, (255, 255, 255))
    inner = m.filter(ImageFilter.MinFilter(3))
    edge = ImageChops.subtract(m, inner)
    return body, tint(edge.point(lambda v: v * 46 // 255), (255, 255, 255))


def hub(S):
    c = S / 2
    r = S * 0.026
    m = _mask(S, lambda d: d.ellipse([(c - r) * K, (c - r) * K, (c + r) * K, (c + r) * K], fill=255))
    body = _card(S, m, _lit(S, 225, (c - r, c - r, c + r, c + r), 30, 6, 2), 150, 90)
    r2 = S * 0.0085
    dot = _mask(S, lambda d: d.ellipse([(c - r2) * K, (c - r2) * K, (c + r2) * K, (c + r2) * K], fill=255))
    return body, dot


def orbit_disc(S, colour, ox=0, oy=0, alpha=255):
    """The seconds plate: a small disc riding the plate rim."""
    c = round(S / 2)
    r = round(_geom(S)[2])
    q = round(S * 0.019)
    return (f'<PartDraw x="{ox}" y="{oy}" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5" alpha="{alpha}">{SECOND_GLIDE}'
            f'<Ellipse x="{c - q}" y="{c - r - q}" width="{2 * q}" height="{2 * q}"><Fill color="{colour}"/></Ellipse></PartDraw>')


def night_sheen(S):
    """Always-on: a breath of light on the upper left of the centre card, dying to black before it closes."""
    c, r = S / 2, _geom(S)[2]
    m = _mask(S, lambda d: d.ellipse([(c - r) * K, (c - r) * K, (c + r) * K, (c + r) * K], fill=255))
    rnd = random.Random(21)
    px = []
    for y in range(S):
        for x in range(S):
            u, v = (x + 0.5 - c) / r, (y + 0.5 - c) / r
            side = max(0.0, -(u + v) * 0.707)  # towards the light
            edge = min(1.0, math.hypot(u, v))
            px.append(max(0, int(20 * side ** 1.7 * edge ** 2.0 - 1.5 + rnd.random())))
    lum = Image.new("L", (S, S))
    lum.putdata(px)
    return tint(m, Image.merge("RGB", [lum, lum, lum.point(lambda v: v * 9 // 10)]))


def night_hand_of(body):
    """The same bar with a gentle fall of light along it, so the pale ink reads as card, not a flat fill."""
    S = body.width
    col = column(S, [(0.0, "#eeeeee"), (0.62, "#cecece")])
    out = col.resize((S, S)).convert("RGBA")
    out.putalpha(body.getchannel("A"))
    return out


def build(S):
    c = S / 2
    rm, u, rp, lh, lm = _geom(S)
    hw, mw = S * 0.062, S * 0.024
    pm, pimg = plate(S)
    sh = shapes(S)
    static_sh = _shadow_of(pm, 4, 5, S * 0.012, 62)
    shape_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    for m, _ in sh.values():
        shape_sh.alpha_composite(_shadow_of(m, 4, 6, S * 0.009, 92))
    imgs = {"ground": ground(S), "psh": static_sh, "plate": pimg, "parris": plate_arris(S, pm), "ssh": shape_sh, "bars": bars(S)}
    imgs.update({k: v[1] for k, v in sh.items()})
    for key, (w, ln, tail) in (("hour", (hw, lh, S * 0.052)), ("minute", (mw, lm, S * 0.076))):
        imgs[key], imgs[key + "_edge"] = hand(S, w, ln, tail)
        imgs[key + "_sh"] = silhouette_shadow(imgs[key], S * 0.007, 88 if key == "hour" else 72)
    imgs["hub"], dot = hub(S)
    imgs["hubdot"] = tint(dot, (255, 255, 255))
    imgs["hub_sh"] = _shadow_of(imgs["hub"].getchannel("A"), 2, 3, 2, 100)
    imgs["aod"] = night_sheen(S)
    for key in ("hour", "minute"):
        imgs[key + "_aod"] = night_hand_of(imgs[key])
        imgs[key + "_cut"] = silhouette_shadow(imgs[key], S * 0.006, 255)
    imgs["hub_aod"] = mul(imgs["hub"], (232, 232, 232))

    # date inside the blue circle: figures optically centred on it
    di, dxml, size, top, bot = digit_font("bhd", "Outfit", round(S * 0.078), wght=500, colour=DATE_INK, chars="0123456789")
    imgs.update(di)
    bw = round(u)
    bx, by = round(c + rm - bw / 2), round(c - (top + bot) / 2)
    date = text(bx, by, bw, imgs["bhd_30"].height, "%s", ["[DAY]"], size=size, family="bhd", bitmap=True)
    def dim(alpha, xml):
        """Turned down on the part itself, so every renderer shows it the same way."""
        head, rest = xml.split(">", 1)
        head = head.replace(' alpha="255"', "")
        return head.replace(" ", f' alpha="{alpha}" ', 1) + ">" + rest

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"

    def th(res, i, expr=None):
        x = rotating(res, S, expr) if expr else full_image(res, S)
        return tinted(x, i)

    configs, strings = theme_config(THEMES, label="Card")
    scene = "\n    ".join([
        group("active", S, [
            th("ground", 0), full_image("psh", S), th("plate", 0), full_image("parris", S), full_image("ssh", S),
            th("tri", 1), th("circ", 2), th("sq", 3), th("half", 4), th("bars", 4), date,
            shadow_part("hour_sh", S, hour_expr, 4, 5), th("hour", 4, hour_expr), rotating("hour_edge", S, hour_expr),
            shadow_part("minute_sh", S, min_expr, 6, 9), th("minute", 4, min_expr), rotating("minute_edge", S, min_expr),
            full_image("hub_sh", S), th("hub", 4), th("hubdot", 3),
            orbit_disc(S, argb("#000000", 34), 6, 10), orbit_disc(S, argb("#000000", 40), 4, 7),
            orbit_disc(S, cfg(3)),
        ], "active"),
        group("ambient", S, [
            full_image("aod", S),
            dim(140, th("tri", 1)), dim(170, th("circ", 2)), dim(165, th("sq", 3)),
            dim(105, th("half", 5)), dim(135, th("bars", 5)), dim(215, date),
            rotating("hour_cut", S, hour_expr), th("hour_aod", 5, hour_expr),
            rotating("minute_cut", S, min_expr), th("minute_aod", 5, min_expr),
            th("hub_aod", 5), dim(210, th("hubdot", 3)),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "bitmap_fonts": dxml, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("bauhaus", S, "10:08:32", spec=spec).convert("RGB")
    return spec
