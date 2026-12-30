"""Origami: a dial folded from one sheet of washi. Twelve mountain folds point at the hours and twelve
valley folds sit between them, every facet shaded by its angle to one light from the upper left. Hour
markers are small folded kites (the accent one at twelve), the hands are creased paper strips, and a
faceted paper crane flies once round the rim every minute. A dog-eared paper tag carries the date."""
from faces.lib import *
from faces.guilloche import smooth, silhouette_shadow, tinted, shadow_part

NAME = "Origami"
CLOCK = "ANALOG"

# dial paper, crease highlight, hour kites, accent (12, crane, pin), hands, date tag, tag ink
THEMES = [
    ("Snow", ["#f3f1ec", "#ffffff", "#4a4a52", "#d2342b", "#34343b", "#fbfaf7", "#2b2b31"]),
    ("Indigo", ["#2b4176", "#93a9e4", "#e9e2d0", "#e8603f", "#f3ecda", "#ece5d2", "#1f2c55"]),
    ("Sakura", ["#f4ccd3", "#fff2f4", "#94405a", "#c62a50", "#66213b", "#fff6f4", "#5c1e35"]),
]

K = 4
LIGHT = (-0.56, -0.68, 0.47)


def _xy(c, r, deg, k=K):
    x, y = polar(c, c, r, deg)
    return (x * k, y * k)


def _lambert(n):
    ln = math.sqrt(sum(v * v for v in n))
    lz = math.sqrt(sum(v * v for v in LIGHT))
    return sum(a * b for a, b in zip(n, LIGHT)) / (ln * lz), LIGHT[2] / lz


def _facet(deg, tang, rad):
    """Grey level of a paper facet at angle `deg`, tilted `tang` along the circle and `rad` outwards."""
    a = math.radians(deg - 90)
    r = (math.cos(a), math.sin(a))
    t = (-r[1], r[0])
    n = (tang * t[0] + rad * r[0], tang * t[1] + rad * r[1], 1.0)
    lit, flat = _lambert(n)
    return int(max(0, min(255, 238 + (lit - flat) * 86)))


def _star(S):
    return S * 0.335, S * 0.262, S * 0.452  # ridge point, valley point, rim fold


def facets(S):
    """Greyscale facets of the folded sheet (tinted with the dial paper)."""
    c = S / 2
    r1, r0, rim = _star(S)
    im = Image.new("RGBA", (S * K, S * K), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    for i in range(24):
        a0, a1 = i * 15, (i + 1) * 15
        mid = a0 + 7.5
        s = 1 if i % 2 == 0 else -1  # ridge at a0 on even sectors: the facet falls away clockwise
        ridge, valley = (a0, a1) if i % 2 == 0 else (a1, a0)
        inner = [(c * K, c * K), _xy(c, r1, ridge), _xy(c, r0, valley)]
        outer = [_xy(c, r1, ridge), _xy(c, rim, ridge), _xy(c, rim, valley), _xy(c, r0, valley)]
        lip = [_xy(c, rim, a0), _xy(c, S * 0.52, a0), _xy(c, S * 0.52, a1), _xy(c, rim, a1)]
        for pts, g in ((inner, _facet(mid, -0.13 * s, -0.05)), (outer, _facet(mid, 0.25 * s, 0.10)),
                       (lip, _facet(mid, 0.05 * s, -0.34))):
            d.polygon(pts, fill=(g, g, g, 255))
    return down(im, S)


def _creases(S):
    """(point a, point b, is it a mountain fold) for every crease."""
    c = S / 2
    r1, r0, rim = _star(S)
    out = []
    for h in range(12):
        ridge, valley = h * 30, h * 30 + 15
        out += [(_xy(c, 0, 0), _xy(c, r1, ridge), False), (_xy(c, 0, 0), _xy(c, r0, valley), True),
                (_xy(c, r1, ridge), _xy(c, rim, ridge), True), (_xy(c, r0, valley), _xy(c, rim, valley), False),
                (_xy(c, r1, ridge), _xy(c, r0, valley), True), (_xy(c, r0, valley), _xy(c, r1, ridge + 30), True),
                (_xy(c, rim, ridge), _xy(c, rim, valley), True), (_xy(c, rim, valley), _xy(c, rim, ridge + 30), True)]
    return out


def relief(S):
    """Crease highlights (white alpha, tinted) and the soft shade gathered in the folds (black alpha)."""
    N = S * K
    hi = Image.new("L", (N, N), 0)
    lo = Image.new("L", (N, N), 0)
    wide = Image.new("L", (N, N), 0)
    dh, dl, dw = ImageDraw.Draw(hi), ImageDraw.Draw(lo), ImageDraw.Draw(wide)
    for a, b, mountain in _creases(S):
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln, dx / ln
        if nx * LIGHT[0] + ny * LIGHT[1] < 0:  # normal towards the light
            nx, ny = -nx, -ny
        o = 0.6 * K

        def shifted(s):
            return [(a[0] + nx * s, a[1] + ny * s), (b[0] + nx * s, b[1] + ny * s)]
        if mountain:
            dh.line(shifted(o), fill=190, width=round(1.1 * K))
            dl.line(shifted(-o), fill=42, width=round(1.0 * K))
            dw.line(shifted(-4 * K), fill=50, width=round(5 * K))
        else:
            dl.line(shifted(o), fill=56, width=round(1.0 * K))
            dh.line(shifted(-o), fill=120, width=round(0.9 * K))
            dw.line(shifted(2 * K), fill=40, width=round(5 * K))
    wide = wide.filter(ImageFilter.GaussianBlur(3.5 * K))
    shade = ImageChops.add(lo.filter(ImageFilter.GaussianBlur(0.4 * K)), wide).resize((S, S), Image.LANCZOS)
    light = hi.filter(ImageFilter.GaussianBlur(0.3 * K)).resize((S, S), Image.LANCZOS)
    # the centre stays quiet: hands live there
    fade = Image.new("L", (S, S), 255)
    fp = fade.load()
    c = S / 2
    for y in range(S):
        for x in range(S):
            t = min(1.0, math.hypot(x + .5 - c, y + .5 - c) / (S * 0.3))
            fp[x, y] = int(255 * (0.18 + 0.82 * t * t))
    light = ImageChops.multiply(light, fade)
    shade = ImageChops.multiply(shade, fade)
    return tint(light, (255, 255, 255)), tint(shade, (20, 14, 22))


def fibres(S):
    """Washi: short curved fibres, a few darker flecks and a fine tooth, all very faint."""
    k = 2
    N = S * k
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rnd = random.Random(17)
    for i in range(1500):
        x, y = rnd.uniform(0, N), rnd.uniform(0, N)
        a = rnd.uniform(0, math.tau)
        ln = rnd.uniform(5, 17) * k
        bend = rnd.uniform(-0.8, 0.8)
        pts = [(x, y)]
        for j in range(1, 5):
            a += bend / 4
            x, y = x + math.cos(a) * ln / 4, y + math.sin(a) * ln / 4
            pts.append((x, y))
        col = (255, 255, 255, rnd.randrange(24, 66)) if i % 3 else (60, 45, 35, rnd.randrange(14, 36))
        d.line(pts, fill=col, width=1, joint="curve")
    im = im.resize((S, S), Image.LANCZOS)
    tooth = Image.new("L", (S, S))
    tooth.putdata([rnd.randrange(256) for _ in range(S * S)])
    grain = tint(tooth.point(lambda v: max(0, v - 150) // 6), (40, 30, 30))
    grain.alpha_composite(im)
    return circle_clip(grain)


# ------------------------------------------------------------------------------------- folded pieces

def kite(S, deg, r_out, r_in, w):
    """A folded kite marker pointing inwards, as polygon halves (points at K scale) with their greys."""
    c = S / 2
    a = math.radians(deg - 90)
    u = (math.cos(a), math.sin(a))
    t = (-u[1], u[0])

    def P(r, s):
        return ((c + u[0] * r + t[0] * s) * K, (c + u[1] * r + t[1] * s) * K)
    shoulder = r_out - (r_out - r_in) * 0.27
    halves = []
    for side in (1, -1):
        lit = (side * t[0]) * LIGHT[0] + (side * t[1]) * LIGHT[1] > -0.05
        halves.append(([P(r_out, 0), P(shoulder, side * w / 2), P(r_in, 0)], 255 if lit else 186))
    return halves, (P(r_out, 0), P(r_in, 0))


def markers(S):
    """Ten/eleven kites (greyscale, tinted) and the accent kite at twelve, each as its own layer."""
    out = []
    for hours, big in ((range(1, 12), False), ((0,), True)):
        im, d = canvas(S, K)
        for h in hours:
            if h == 6:
                continue
            main = h % 3 == 0
            r_in = S * (0.372 if big else 0.386 if main else 0.408)
            w = S * (0.060 if big else 0.044 if main else 0.035)
            halves, spine = kite(S, h * 30, S * 0.466, r_in, w)
            for pts, g in halves:
                d.polygon(pts, fill=(g, g, g, 255))
            d.line(spine, fill=(255, 255, 255, 190), width=round(0.8 * K))
        out.append(down(im, S))
    return out


def tag_geo(S):
    return S / 2, round(S * 0.752), round(S * 0.128), round(S * 0.098)  # cx, cy, w, h


def tag(S):
    """The date on a small square of paper with one corner folded over."""
    cx, cy, w, h = tag_geo(S)
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    f = S * 0.030
    im, d = canvas(S, K)

    def P(*pts):
        return [(x * K, y * K) for x, y in pts]
    d.polygon(P((x0, y0), (x1 - f, y0), (x1, y0 + f), (x1, y1), (x0, y1)), fill=(250, 250, 250, 255))
    d.polygon(P((x1 - f, y0), (x1 - f, y0 + f), (x1, y0 + f)), fill=(214, 214, 214, 255))
    d.line(P((x1 - f, y0), (x1 - f, y0 + f), (x1, y0 + f)), fill=(255, 255, 255, 255), width=K)
    d.line(P((x0, y1), (x0, y0), (x1 - f, y0)), fill=(255, 255, 255, 255), width=K)
    d.line(P((x0, y1), (x1, y1), (x1, y0 + f)), fill=(190, 190, 190, 255), width=K)
    return down(im, S)


def strip(S, length, tail, w):
    """A paper hand: a long creased kite. Greyscale body (tinted) and a separate crease glint."""
    c = S / 2
    im, d = canvas(S, K)

    def P(*pts):
        return [((c + x) * K, (c - y) * K) for x, y in pts]
    sh_y = length * 0.30
    tip, end = (0, length), (0, -tail)
    lw, rw = (-w / 2, sh_y), (w / 2, sh_y)
    bl, br = (-w * 0.27, -tail + w * 0.45), (w * 0.27, -tail + w * 0.45)
    d.polygon(P(tip, lw, bl, end), fill=(255, 255, 255, 255))
    d.polygon(P(tip, rw, br, end), fill=(196, 196, 196, 255))
    # a second, shallower fold at the shoulder
    d.polygon(P(tip, lw, (0, sh_y - w * 0.9)), fill=(232, 232, 232, 255))
    d.polygon(P(tip, rw, (0, sh_y - w * 0.9)), fill=(172, 172, 172, 255))
    body = down(im, S)
    gl, g = canvas(S, K)
    g.line(P(tip, end), fill=(255, 255, 255, 140), width=round(1.1 * K))
    g.line(P(tip, lw, bl, end), fill=(255, 255, 255, 110), width=round(0.9 * K))
    g.line(P((0, sh_y - w * 0.9), lw), fill=(255, 255, 255, 60), width=round(0.7 * K))
    pts = [(0, length), (-w / 2, sh_y), bl, end, br, (w / 2, sh_y)]
    return body, down(gl, S), pts


def cap(S):
    """A folded paper pin: a small hexagonal pyramid."""
    c = S / 2
    im, d = canvas(S, 8)
    R = S * 0.026
    pts = [polar(c, c, R, i * 60 + 30) for i in range(6)]
    for i in range(6):
        a, b = pts[i], pts[(i + 1) % 6]
        mid = (i + 1) * 60
        lit = 0.5 + 0.5 * math.cos(math.radians(mid - 315))
        g = int(160 + 95 * lit)
        d.polygon([(x * 8, y * 8) for x, y in ((c, c), a, b)], fill=(g, g, g, 255))
    for p in pts:
        d.line([c * 8, c * 8, p[0] * 8, p[1] * 8], fill=(255, 255, 255, 120), width=4)
    out = im.resize((S, S), Image.LANCZOS)
    sh = silhouette_shadow(out, 1.5, 120)
    base = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    base.alpha_composite(sh, (2, 3))
    base.alpha_composite(out)
    return base


def crane_radius(S):
    return S * 0.398


def crane(S, scale=1.0, facing=1):
    """A folded paper crane seen from the side, wings raised, in its own square tile (centred).
    facing 1 flies right, -1 flies left. Greyscale facets."""
    u = S / 438 * scale
    n = round(S * 0.19 * scale / 2) * 2
    im = Image.new("RGBA", (n * K, n * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def P(*pts):
        return [((n / 2 + x * u * facing) * K, (n / 2 + (y + 3) * u) * K) for x, y in pts]
    front, back, keel, ridge = (9, 8), (-9, 8), (0, 17), (0, 2)
    head, beak, chin = (29, -17), (37, -7), (28, -11)
    tail = (-36, -19)
    far_tip, near_tip = (13, -27), (-7, -31)
    faces = [
        (((-4, 5), far_tip, (13, 7)), 176),                 # far wing, in shade
        ((back, tail, (-2, 3)), 232), ((back, tail, (-9, 8), (-13, 2)), 196),
        ((front, head, (3, 3)), 236), ((front, head, chin), 188),
        ((head, beak, chin), 160),                          # folded head
        ((back, ridge, keel), 214), ((ridge, front, keel), 176),
        (((-12, 7), near_tip, (0, 9)), 255),                # near wing, folded down its middle
        (((0, 9), near_tip, (10, 7)), 214),
    ]
    for pts, g in faces:
        d.polygon(P(*pts), fill=(g, g, g, 255))
    for a, b in (((0, 9), near_tip), (back, tail), (front, head), ((13, 7), far_tip), (back, front)):
        d.line(P(a, b), fill=(255, 255, 255, 200), width=round(0.8 * K))
    return im.resize((n, n), Image.LANCZOS)


# ------------------------------------------------------------------------------------- always-on

def night_facets(S):
    """The folded sheet with the lamp turned low: every plane shades from its ridge into its valley,
    the planes that face the light at the upper left catch it and the others sink into black."""
    c = S / 2
    r1, r0, rim = _star(S)
    z = S / 438
    greys = {}
    for i in range(24):
        s = 1 if i % 2 == 0 else -1
        mid = i * 15 + 7.5
        greys[i] = (_facet(mid, -0.13 * s, -0.05), _facet(mid, 0.25 * s, 0.10))
    lo, hi = min(map(min, greys.values())), max(map(max, greys.values()))
    v = bytearray(S * S)
    rnd = random.Random(5)
    span = math.radians(15)
    for y in range(S):
        for x in range(S):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            r = math.hypot(dx, dy)
            if r >= rim:
                continue
            deg = math.degrees(math.atan2(dx, -dy)) % 360
            i = int(deg // 15) % 24
            frac = deg / 15 - int(deg // 15)
            u = frac if i % 2 == 0 else 1 - frac  # 0 on the ridge, 1 in the valley
            phi = u * span
            edge = r1 * r0 * math.sin(span) / (r1 * math.sin(phi) + r0 * math.sin(span - phi))
            outer = r > edge
            g = (greys[i][outer] - lo) / (hi - lo)
            d = math.hypot(x / z - 118, y / z - 118)
            lamp = 1.0 - smooth(0.0, 1.0, (d - 40) / 265)
            fold = 1.0 - 0.72 * u ** 0.8
            # inner planes rise out of the dark centre, outer planes fall away into the rim
            along = smooth(0.12, 1.0, r / edge) if not outer else 1.0 - 0.75 * smooth(0.0, 1.0, (r - edge) / max(1.0, rim - edge))
            t = (6 + 88 * g ** 1.6) * fold * along * lamp * (1.0 - smooth(rim - 26 * z, rim, r))
            v[y * S + x] = max(0, min(255, int(t + rnd.random() * 1.6) - 5))
    g = Image.frombytes("L", (S, S), bytes(v))
    paper = Image.merge("RGBA", (g, g, g, Image.new("L", (S, S), 255)))
    sheen = paper.copy()
    sheen.putalpha(Image.new("L", (S, S), 112))
    return paper, sheen


def dimmed(im, level):
    """A whole paper piece with the lights down: same folds, same edges."""
    out = im.convert("RGB").point([round(v * level) for v in range(256)] * 3).convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


def night_strip(S, body, glint, level=0.90):
    """A hand: the same folded strip and crease, on a soft dark surround that parts it from the sheet."""
    under = silhouette_shadow(body.filter(ImageFilter.MaxFilter(7)), 2.5, 230)
    under.alpha_composite(dimmed(body, level))
    return under, dimmed(glint, level)


def build(S):
    c = S / 2
    hi, lo = relief(S)
    kites, twelve = markers(S)
    imgs = {"facets": facets(S), "hi": hi, "lo": lo, "fibres": fibres(S), "kites": kites, "twelve": twelve,
            "tag": tag(S), "cap": cap(S)}
    both = kites.copy()
    both.alpha_composite(twelve)
    imgs["kites_sh"] = silhouette_shadow(both, 2.0, 100)
    imgs["tag_sh"] = silhouette_shadow(imgs["tag"], 3.0, 110)
    hours = strip(S, S * 0.272, S * 0.062, S * 0.064)
    mins = strip(S, S * 0.386, S * 0.072, S * 0.050)
    for key, (body, glint, pts) in (("hour", hours), ("minute", mins)):
        imgs[key], imgs[f"{key}_glint"] = body, glint
        imgs[f"{key}_sh"] = silhouette_shadow(body, 3.0 if key == "hour" else 3.6, 105 if key == "hour" else 90)
        imgs[f"{key}_aod"], imgs[f"{key}_aod_glint"] = night_strip(S, body, glint)
    for key, facing in (("crane_r", 1), ("crane_l", -1)):
        imgs[key] = crane(S, 1.0, facing)
        pad = 8
        tile = Image.new("RGBA", (imgs[key].width + 2 * pad,) * 2, (0, 0, 0, 0))
        tile.alpha_composite(imgs[key], (pad, pad))
        imgs[f"{key}_sh"] = silhouette_shadow(tile, 2.6, 105)
    imgs["aod_paper"], imgs["aod_sheen"] = night_facets(S)
    imgs["aod_kites"] = dimmed(kites, 0.56)
    imgs["crane_aod"] = dimmed(imgs["crane_r"], 0.66)
    imgs["aod_tag"] = dimmed(imgs["tag"], 0.40)
    imgs["aod_cap"] = dimmed(imgs["cap"], 0.70)
    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    cx, cy, w, h = tag_geo(S)

    def date(colour, alpha=255):
        return text(cx - 24, cy - 18, 48, 36, "%s", ["[DAY]"], size=round(S * 0.058), color="#ffffff",
                    weight="SEMI_BOLD", alpha=alpha).replace('color="#ffffffff"', f'color="{colour}"')

    def turn(key, expr, idx=None, dx=0, dy=0):
        x = part_image(key, dx, dy, S, S, inner=f'<Transform target="angle" value="{xml_escape(expr)}"/>')
        return tinted(x, idx) if idx is not None else x

    R = crane_radius(S)

    def orbit(suffix, dx=0, dy=0, idx=None):
        """The crane travels the rim but stays upright: a turning group carries it, and the tile
        counter-turns. It faces right over the top half and left under the bottom half."""
        out = []
        for key, seen in (("crane_r", "([SECOND] >= 15 && [SECOND] < 45) ? 0 : 255"),
                          ("crane_l", "([SECOND] >= 15 && [SECOND] < 45) ? 255 : 0")):
            im = imgs[key + suffix]
            n = im.width
            upright = SECOND_GLIDE.replace('"[SECOND_MILLISECOND] * 6"', '"0 - [SECOND_MILLISECOND] * 6"')
            upright = upright.replace('angleDirection="CLOCKWISE"', 'angleDirection="COUNTER_CLOCKWISE"')
            body = part_image(key + suffix, round(c - n / 2), round(c - R - n / 2), n, n,
                              inner=upright + f'<Transform target="alpha" value="{xml_escape(seen)}"/>')
            out.append(tinted(body, idx) if idx is not None else body)
        return (f'<Group name="flight{suffix}" x="{dx}" y="{dy}" width="{S}" height="{S}">'
                f'<Group name="orbit{suffix}" x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}'
                + "".join(out) + '</Group></Group>')

    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("facets", S), 0),
            tinted(full_image("hi", S), 1),
            full_image("lo", S),
            full_image("fibres", S),
            part_image("kites_sh", 3, 4, S, S),
            tinted(full_image("kites", S), 2),
            tinted(full_image("twelve", S), 3),
            part_image("tag_sh", 3, 4, S, S),
            tinted(full_image("tag", S), 5),
            date(cfg(6)),
            shadow_part("hour_sh", S, hour_expr, 4, 5),
            turn("hour", hour_expr, 4),
            turn("hour_glint", hour_expr),
            shadow_part("minute_sh", S, min_expr, 5, 7),
            turn("minute", min_expr, 4),
            turn("minute_glint", min_expr),
            full_image("cap", S).replace("<PartImage ", f'<PartImage tintColor="{cfg(3)}" ', 1),
            orbit("_sh", 6, 10),
            orbit("", idx=3),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("aod_paper", S), 0),
            tinted(full_image("aod_sheen", S), 1),
            tinted(full_image("aod_kites", S), 5),
            tinted(full_image("aod_tag", S), 5),
            date("#ff000000"),
            turn("hour_aod", hour_expr, 5),
            turn("hour_aod_glint", hour_expr),
            turn("minute_aod", min_expr, 5),
            turn("minute_aod_glint", min_expr),
            tinted(full_image("aod_cap", S), 3),
            tinted(part_image("crane_aod", round(c - imgs["crane_aod"].width / 2),
                              round(c - R - imgs["crane_aod"].width / 2), imgs["crane_aod"].width,
                              imgs["crane_aod"].height), 3),
        ], "ambient"),
    ])
    configs, strings = theme_config(THEMES, label="Paper")
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("origami", S, "10:08:32", spec=spec).convert("RGB")
    return spec
