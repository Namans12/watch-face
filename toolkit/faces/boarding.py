"""Boarding: a paper boarding pass lying on dark travel leather, cropped by the round screen. Big departure
time in crisp ink, day and date, an inked travel stamp, a little plane that flies the dotted route once a
minute, and below the perforation a stub with seconds, battery and steps. The barcode is decoration.
Always-on is the same pass in a dark cabin: the band barely lit, solid time and date, the route and plane."""
from faces.lib import *
from faces.guilloche import silhouette_shadow, tinted
from faces.letterpress import _noise

NAME = "Boarding"
CLOCK = "DIGITAL"

# paper, ink, header band, header print, stamp and plane, leather, print on the dark always-on pass
THEMES = [
    ("Sky", ["#f7f5ee", "#14263f", "#1b6aa8", "#ffffff", "#d2462c", "#5a3f30", "#dbe2ec"]),
    ("Coral", ["#fcf2e7", "#3b1e24", "#d9553f", "#fff6ec", "#14706d", "#40383c", "#f0ddd0"]),
    ("Night", ["#1e283a", "#f2ecda", "#c8a04c", "#141b29", "#7fbcee", "#463128", "#e8e0c6"]),
]

K = 3
DAYS = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
# reference geometry at 438
PX0, PY0, PX1, PY1 = 14, 64, 424, 384
BAND_Y = 114
TEAR_Y = 282
ROUTE_Y = 262
ROUTE_X0, ROUTE_X1 = 100, 338
TIME_TOP = 176
DAY_X, DATE_X = 105, 209
STAMP_X, STAMP_Y = 319, 147
FIELD_Y = 152          # centre of the day / date values
LABEL_Y = 129
STUB_X = (111, 219, 327)
STUB_LABEL_Y, STUB_VALUE_Y = 299, 321
CODE_Y0, CODE_Y1 = 343, 363


def _canvas(S):
    return Image.new("L", (S * K, S * K), 0)


def _down(S, m):
    return m.resize((S, S), Image.LANCZOS)


def white(a):
    im = Image.new("RGBA", a.size, (255, 255, 255, 0))
    im.putalpha(a)
    return im


def pass_mask(S):
    u = S / 438 * K
    m = _canvas(S)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([PX0 * u, PY0 * u, PX1 * u, PY1 * u], radius=18 * u, fill=255)
    for x in (PX0, PX1):  # the notches where the stub tears off
        d.ellipse([(x - 12) * u, (TEAR_Y - 12) * u, (x + 12) * u, (TEAR_Y + 12) * u], fill=0)
    return _down(S, m)


def leather(S):
    """Pebbled hide (greyscale, tinted): cells raised by a soft light from the upper left."""
    s = S / 438
    cells = ImageChops.add(_noise(S, S, 5.2 * s, 5.2 * s, 5), _noise(S, S, 2.4 * s, 2.4 * s, 6), 2)
    cells = cells.point(lambda v: max(0, min(255, int((v - 128) * 2.6 + 128))))
    emb = ImageChops.subtract(cells, ImageChops.offset(cells, 2, 2), 1.7, 128)
    body = ImageChops.add(_noise(S, S, 90 * s, 90 * s, 8).point(lambda v: 150 + (v - 128) // 5), emb, 1.0, -128)
    c = S / 2
    fall = Image.new("L", (S, S))
    fall.putdata([int(255 * max(0.0, min(1.0, 1.0 - 0.45 * max(0.0, math.hypot(x - c, y - c) / c - 0.55) / 0.45
                                          - 0.12 * (x + y - S) / S))) for y in range(S) for x in range(S)])
    g = ImageChops.multiply(body, fall)
    return circle_clip(Image.merge("RGB", (g, g, g)))


def stitches(S):
    """Saddle stitching round the leather, and a small plane pressed blind into the hide."""
    u = S / 438 * K
    c = S / 2 * K
    N = S * K
    out = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    r = 206 * u
    box = [c - r, c - r, c + r, c + r]
    d.arc(box, 0, 360, fill=(0, 0, 0, 90), width=round(3.4 * u))
    for i in range(84):
        a = i * 360 / 84
        d.arc([box[0] + u, box[1] + 1.6 * u, box[2] + u, box[3] + 1.6 * u], a, a + 2.5, fill=(0, 0, 0, 150), width=round(2.6 * u))
        d.arc(box, a, a + 2.5, fill=(214, 184, 140, 225), width=round(2.2 * u))
    for off, col in ((1.3, (255, 226, 190, 80)), (-1.0, (0, 0, 0, 220)), (0, (26, 14, 8, 200))):
        _plane(d, c + off * u, (39 + off) * u, 1.35 * u, col, up=True)
    return out.resize((S, S), Image.LANCZOS)


def _plane(d, cx, cy, u, col, up=False):
    """A plain airliner silhouette seen from above; nose to the right (or up)."""
    half = [(13, 0), (11.4, 1.7), (3.4, 2.1), (-3.6, 11.6), (-6.4, 11.6), (-2.8, 2.1), (-8.4, 1.8),
            (-11.6, 5.4), (-13.4, 5.4), (-12, 1.0), (-12.6, 0)]
    pts = half + [(x, -y) for x, y in reversed(half)]
    if up:
        pts = [(y, -x) for x, y in pts]
    d.polygon([(cx + x * u, cy + y * u) for x, y in pts], fill=col)


def paper(S):
    """Card stock (greyscale, tinted): faint fibre and light falling from the upper left."""
    tooth = ImageChops.add(_noise(S, S, 3, 3, 21), _noise(S, S, 1.5, 1.5, 22), 2).point(lambda v: 255 - max(0, 140 - v) // 13)
    g = Image.new("L", (S, S))
    g.putdata([int(255 - 20 * max(0.0, min(1.0, (x + 1.4 * y) / (2.4 * S) - 0.22) / 0.78)) for y in range(S) for x in range(S)])
    g = ImageChops.multiply(g, tooth)
    return Image.merge("RGBA", (g, g, g, pass_mask(S)))


def band(S):
    """The coloured header strip, with fine security waves."""
    u = S / 438 * K
    N = S * K
    g = Image.new("L", (N, N), 255)
    d = ImageDraw.Draw(g)
    for i in range(12):
        pts = [(x, (BAND_Y - 50 + i * 4.6) * u + 3 * u * math.sin(x / (15 * u) + i * 0.5)) for x in range(0, N + 9, 9)]
        d.line(pts, fill=228, width=round(0.9 * u))
    m = _canvas(S)
    ImageDraw.Draw(m).rectangle([0, 0, N, BAND_Y * u], fill=255)
    g = _down(S, g)
    return Image.merge("RGBA", (g, g, g, ImageChops.multiply(_down(S, m), pass_mask(S))))


def _spaced(d, s, f, cx, cy, gap, fill=255):
    """Letter-spaced capitals centred on (cx, cy), in canvas pixels."""
    widths = [f.getlength(ch) for ch in s]
    x = cx - (sum(widths) + gap * (len(s) - 1)) / 2
    for ch, w in zip(s, widths):
        d.text((x, cy), ch, font=f, fill=fill, anchor="lm")
        x += w + gap


def label(d, u, s, cx, cy, size=13, fill=255, gap=1.6):
    _spaced(d, s, font("Outfit", size * u, wght=700), cx * u, cy * u, gap * u, fill)


def header(S):
    u = S / 438 * K
    m = _canvas(S)
    d = ImageDraw.Draw(m)
    label(d, u, "BOARDING PASS", 219, 91, 19, gap=2.2)
    _plane(d, 94 * u, 90 * u, 1.05 * u, 255)
    return white(_down(S, m))


def meridiem(S, word):
    u = S / 438 * K
    m = _canvas(S)
    label(ImageDraw.Draw(m), u, word, 341, 91, 17, gap=1.2)
    return white(_down(S, m))


def _barcode(d, u, fill):
    rnd = random.Random(12)
    x = 137.0
    while x < 299:
        w = rnd.choice((1.2, 1.2, 2.4, 3.6))
        d.rectangle([x * u, CODE_Y0 * u, (x + w) * u - 1, CODE_Y1 * u], fill=fill)
        x += w + rnd.choice((1.4, 2.2, 3.0))


def printing(S):
    """Everything printed in ink: field names, rules, the route, the tear line and the barcode."""
    u = S / 438 * K
    N = S * K
    m = _canvas(S)
    d = ImageDraw.Draw(m)
    soft = 186
    label(d, u, "DAY", DAY_X, LABEL_Y, fill=soft)
    label(d, u, "DATE", DATE_X, LABEL_Y, fill=soft)
    for x, name in zip(STUB_X, ("SEC", "BATTERY", "STEPS")):
        label(d, u, name, x, STUB_LABEL_Y, fill=soft)
    for x in (DAY_X + 49,):
        d.line([x * u, 124 * u, x * u, 165 * u], fill=60, width=round(1.2 * u))
    for x in (165, 273):
        d.line([x * u, 294 * u, x * u, 332 * u], fill=70, width=round(1.2 * u))
    # perforation
    x = PX0 + 17
    while x < PX1 - 18:
        d.line([x * u, TEAR_Y * u, (x + 6) * u, TEAR_Y * u], fill=120, width=round(1.6 * u))
        x += 11
    # the dotted route with its two ends
    x = ROUTE_X0
    while x <= ROUTE_X1:
        d.ellipse([(x - 1.5) * u, (ROUTE_Y - 1.5) * u, (x + 1.5) * u, (ROUTE_Y + 1.5) * u], fill=150)
        x += 8.5
    for x, fill in ((ROUTE_X0 - 18, False), (ROUTE_X1 + 18, True)):
        box = [(x - 5) * u, (ROUTE_Y - 5) * u, (x + 5) * u, (ROUTE_Y + 5) * u]
        d.ellipse(box, outline=255, width=round(2 * u), fill=255 if fill else 0)
    _barcode(d, u, 235)
    # fine waves across the stub
    for i in range(10):
        y = TEAR_Y + 12 + i * 8.4
        pts = [(x, y * u + 3.4 * u * math.sin(x / (17 * u) + i * 0.6)) for x in range(int((PX0 + 22) * u), int((PX1 - 22) * u), 9)]
        d.line(pts, fill=16, width=round(0.9 * u))
    return white(_down(S, m))


def stamp(S):
    """A round travel stamp, unevenly inked and set down a little askew."""
    u = S / 438 * 4
    R = 32
    n = int((R * 2 + 16) * u)
    m = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(m)
    c = n / 2
    for r, w in ((R, 2.4), (R - 4, 1.0), (R - 15, 1.0)):
        d.ellipse([c - r * u, c - r * u, c + r * u, c + r * u], outline=255, width=round(w * u))
    f = font("Outfit", 9.4 * u, wght=800)
    for word, mid, flip in (("BON", 0, False), ("VOYAGE", 180, True)):
        step = 20 if len(word) == 3 else 15.5
        for i, ch in enumerate(word):
            a = mid + (i - (len(word) - 1) / 2) * step * (-1 if flip else 1)
            tile = Image.new("L", (int(20 * u), int(20 * u)), 0)
            ImageDraw.Draw(tile).text((10 * u, 10 * u), ch, font=f, fill=255, anchor="mm")
            tile = tile.rotate(-(a - 180 if flip else a), resample=Image.BICUBIC)
            x, y = polar(c, c, (R - 9.6) * u, a)
            m.paste(255, (int(x - 10 * u), int(y - 10 * u)), tile)
    for a in (90, 270):
        x, y = polar(c, c, (R - 9.5) * u, a)
        d.ellipse([x - 2 * u, y - 2 * u, x + 2 * u, y + 2 * u], fill=255)
    _plane(d, c, c, 1.0 * u, 255)
    m = m.rotate(13, resample=Image.BICUBIC)
    ink = _noise(n, n, 3 * u, 3 * u, 33).point(lambda v: max(120, min(255, 120 + (v - 70) * 2)))
    m = ImageChops.multiply(m, ink)
    size = round(n / 4)
    return white(m.resize((size, size), Image.LANCZOS))


def plane_sprite(S):
    u = S / 438 * 6
    w, h = round(36 * S / 438), round(30 * S / 438)
    m = Image.new("L", (w * 6, h * 6), 0)
    _plane(ImageDraw.Draw(m), w * 3, h * 3, 1.15 * u, 255)
    return white(m.resize((w, h), Image.LANCZOS))


def word(S, s, size):
    """A field value (day or month) in the departure face, centred in its own image."""
    f = font("SpaceGrotesk", size * S / 438 * K, wght=700)
    w, h = round(64 * S / 438), round(36 * S / 438)
    m = Image.new("L", (w * K, h * K), 0)
    ImageDraw.Draw(m).text((w * K / 2, h * K / 2), s, font=f, fill=255, anchor="mm")
    return white(m.resize((w, h), Image.LANCZOS))


def _fall(S, hi, lo):
    """Lamp light from the upper left across the pass (L image)."""
    m = Image.new("L", (64, 64))
    m.putdata([round(hi + (lo - hi) * max(0.0, min(1.0, ((x + 1.6 * y) / 64 * S - PX0 * S / 438) / (1.55 * S)))) for y in range(64) for x in range(64)])
    return m.resize((S, S), Image.BILINEAR)


def night_band(S):
    """The header strip in a dark cabin: the same waves, barely lit (tinted with the band colour)."""
    r, _, _, a = band(S).split()
    g = ImageChops.multiply(r, _fall(S, 74, 34))
    return Image.merge("RGBA", (g, g, g, a))


def night_route(S):
    """The dotted route, the perforation and the barcode, turned down."""
    u = S / 438 * K
    m = _canvas(S)
    d = ImageDraw.Draw(m)
    x = ROUTE_X0
    while x <= ROUTE_X1:
        d.ellipse([(x - 2) * u, (ROUTE_Y - 2) * u, (x + 2) * u, (ROUTE_Y + 2) * u], fill=125)
        x += 8.5
    for x, fill in ((ROUTE_X0 - 18, False), (ROUTE_X1 + 18, True)):
        box = [(x - 6) * u, (ROUTE_Y - 6) * u, (x + 6) * u, (ROUTE_Y + 6) * u]
        d.ellipse(box, fill=150)
        if not fill:
            d.ellipse([(x - 2.6) * u, (ROUTE_Y - 2.6) * u, (x + 2.6) * u, (ROUTE_Y + 2.6) * u], fill=0)
    _barcode(d, u, 62)
    x = PX0 + 62  # the perforation, gone before it reaches either edge
    while x < PX1 - 66:
        d.line([x * u, TEAR_Y * u, (x + 6) * u, TEAR_Y * u], fill=int(84 - 34 * abs(x - 216) / 160), width=round(1.6 * u))
        x += 11
    return white(_down(S, m))


def build(S):
    s = S / 438

    def px(v):
        return round(v * s)

    tfont = digit_font("bt", "SpaceGrotesk", round(92 * s), wght=700, chars="0123456789:")
    vfont = digit_font("bv", "SpaceGrotesk", round(27 * s), wght=700, chars="0123456789%")
    timgs, txml, th, tt, tb = tfont
    vimgs, vxml, vh, vt, vb = vfont

    pm = pass_mask(S)
    shadow_img = silhouette_shadow(white(pm), 7 * s, 190)
    imgs = {"leather": leather(S), "stitch": stitches(S), "pshadow": shadow_img, "paper": paper(S), "band": band(S),
            "header": header(S), "am": meridiem(S, "AM"), "pm": meridiem(S, "PM"), "print": printing(S),
            "stamp": stamp(S), "plane": plane_sprite(S), "nband": night_band(S), "nroute": night_route(S)}
    for i, n in enumerate(DAYS):
        imgs[f"day{i}"] = word(S, n, 27)
    for i, n in enumerate(MONTHS):
        imgs[f"mon{i}"] = word(S, n, 27)
    for group_ in (timgs, vimgs):
        imgs.update(group_)

    def at(key, cx, cy, idx=None, cond=None):
        im = imgs[key]
        inner = f'<Transform target="alpha" value="{xml_escape(cond)}"/>' if cond else ""
        x = part_image(key, round(cx - im.width / 2), round(cy - im.height / 2), im.width, im.height, inner=inner)
        return tinted(x, idx) if idx is not None else x

    def tint_el(xml, idx):
        for tag in ("<PartText ", "<DigitalClock "):
            if xml.startswith(tag):
                return xml.replace(tag, f'{tag}tintColor="{cfg(idx)}" ', 1)
        return xml

    def clock(family, idx=None):
        w = px(340)
        x = time_text("h:mm", round((S - w) / 2), px(TIME_TOP) - tt, w, th, family, th)
        return tint_el(x, idx) if idx is not None else x

    def value(cx, template, params, idx=1):
        x = text(px(cx) - px(52), px(STUB_VALUE_Y) - (vt + vb) // 2, px(104), vh, template, params,
                 size=vh, family="bv", bitmap=True)
        return tint_el(x, idx)

    def day_and_date(idx, dim=255):
        cy = px(FIELD_Y)
        out = [at(f"day{i}", px(DAY_X), cy, idx, f"[DAY_OF_WEEK] == {i + 1} ? {dim} : 0") for i in range(7)]
        # "18 DEC": the number ends and the month begins either side of one space; the pair stays centred
        num = tint_el(text(px(DATE_X) - px(56), cy - (vt + vb) // 2, px(48), vh, "%s", ["[DAY]"], size=vh,
                           family="bv", bitmap=True, align="END", alpha=dim), idx)
        mons = [at(f"mon{i}", px(DATE_X) + px(23), cy, idx, f"[MONTH] == {i + 1} ? {dim} : 0") for i in range(12)]
        shift = f"[DAY] < 10 ? {-px(9)} : 0"
        out.append(f'<Group name="date{idx}_{dim}" x="0" y="0" width="{S}" height="{S}">'
                   f'<Transform target="x" value="{xml_escape(shift)}"/>{num}{"".join(mons)}</Group>')
        return out

    am = "[IS_24_HOUR_MODE] ? 0 : ([HOUR_0_23] < 12 ? 255 : 0)"
    pm_ = "[IS_24_HOUR_MODE] ? 0 : ([HOUR_0_23] < 12 ? 0 : 255)"
    travel = f"{px(ROUTE_X1 - ROUTE_X0)} * [SECOND_MILLISECOND] / 60"
    plane = (f'<Group name="flight" x="0" y="0" width="{S}" height="{S}"><Transform target="x" value="{xml_escape(travel)}">'
             f'<Animation duration="0.1" interpolation="LINEAR"/></Transform>'
             f'{at("plane", px(ROUTE_X0), px(ROUTE_Y), 4)}</Group>')
    stamp_w = imgs["stamp"].width

    stub = [(STUB_X[0], "%s%s", ["floor([SECOND] / 10)", "[SECOND] - floor([SECOND] / 10) * 10"]),
            (STUB_X[1], "%s%%", ["[BATTERY_PERCENT]"]),
            (STUB_X[2], "%s", ["[STEP_COUNT]"])]
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("leather", S), 5),
            full_image("stitch", S),
            part_image("pshadow", px(4), px(8), S, S),
            tinted(full_image("paper", S), 0),
            tinted(full_image("band", S), 2),
            tinted(full_image("header", S), 3),
            tinted(full_image("am", S, f'<Transform target="alpha" value="{xml_escape(am)}"/>'), 3),
            tinted(full_image("pm", S, f'<Transform target="alpha" value="{xml_escape(pm_)}"/>'), 3),
            tinted(full_image("print", S), 1),
            tinted(part_image("stamp", px(STAMP_X) - stamp_w // 2, px(STAMP_Y) - stamp_w // 2, stamp_w, stamp_w, alpha=215), 4),
        ] + day_and_date(1) + [
            clock("bt", 1),
            plane,
        ] + [value(*v) for v in stub], "active"),
        group("ambient", S, [
            tinted(full_image("nband", S), 2),
            tinted(part_image("header", 0, 0, S, S, alpha=150), 6),
            tinted(full_image("am", S, f'<Transform target="alpha" value="{xml_escape(am.replace("255", "150"))}"/>'), 6),
            tinted(full_image("pm", S, f'<Transform target="alpha" value="{xml_escape(pm_.replace("255", "150"))}"/>'), 6),
            tinted(part_image("stamp", px(STAMP_X) - stamp_w // 2, px(STAMP_Y) - stamp_w // 2, stamp_w, stamp_w, alpha=105), 4),
            tinted(part_image("nroute", 0, 0, S, S), 6),
            tinted(part_image("plane", px(219) - imgs["plane"].width // 2, px(ROUTE_Y) - imgs["plane"].height // 2,
                              imgs["plane"].width, imgs["plane"].height, alpha=200), 4),
        ] + day_and_date(6, 175) + [
            clock("bt", 6),
        ], "ambient"),
    ])
    configs, strings = theme_config(THEMES, label="Ticket")
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings,
            "bitmap_fonts": txml + vxml}
    import mock_face
    spec["preview"] = mock_face.render("boarding", S, "10:08:32", spec=spec).convert("RGB")
    return spec
