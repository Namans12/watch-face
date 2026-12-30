"""Pilot: a generic aviator instrument dial. Fine-grained matte black (or deep olive, or sand)
inside a machined matte ring, large raised aged-cream numerals, a triangle at twelve, sword hands
with cream lume in dark steel frames, a crisp minute track, a small date at three and a thin
seconds hand carrying a lume pip."""
from faces.lib import *
from faces.guilloche import (smooth, shadow, silhouette_shadow, metal_cap, roman_glyphs, night_hand, tinted, mul, shadow_part)
from faces.guilloche import recess_overlay

NAME = "Pilot"
CLOCK = "ANALOG"

# dial, numerals + track, ring, seconds hand, lume at night
THEMES = [
    ("Night", ["#1c1d1f", "#ecdfb9", "#55585e", "#ecdfb9", "#ecdfb9"]),
    ("Field", ["#373f29", "#eee1b8", "#5a5e4c", "#eee1b8", "#eee1b8"]),
    ("Sand", ["#cdb88e", "#1f1a12", "#8d7e62", "#7a2f14", "#efd39b"]),
]

K = SS
RIM_IN = 0.447  # inner edge of the machined ring, fraction of S


def _window(S):
    w, h = 34, 30
    return round(S / 2 + S * 0.215 - w / 2), round(S / 2 - h / 2), w, h


def dial_grain(S):
    """Greyscale matte lacquer: very fine grain and a soft fall of light from the upper left."""
    c = S / 2
    rnd = random.Random(21)
    g = [rnd.gauss(0, 1) for _ in range(S * S)]

    def f(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy) / c
        i = int(y) * S + int(x)
        n = 0.6 * g[i] + 0.2 * (g[i - 1] + g[i - S])
        v = 0.93 - 0.11 * (dx + dy) / S - 0.10 * smooth(0.55, 0.92, r) + 0.038 * n
        v = 255 * max(0.0, min(1.0, v))
        return (v, v, v)
    return field(S, f, dither=0.0)


def machined_ring(S):
    """Greyscale turned ring: concentric tool marks, two broad reflections."""
    c = S / 2
    rnd = random.Random(8)
    tab = [rnd.uniform(-1, 1) for _ in range(S * 2)]
    a0 = math.atan2(-0.62, -0.5)
    r_in, r_out = S * RIM_IN, S * 0.5

    def f(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy)
        if r < r_in - 2:
            return (0, 0, 0)
        a = math.atan2(dy, dx)
        lob = abs(math.cos(a - a0)) ** 4
        t = (r - r_in) / (r_out - r_in)
        i = r * 1.4
        j = int(i)
        u = i - j
        groove = tab[j % len(tab)] * (1 - u) + tab[(j + 1) % len(tab)] * u
        v = 0.64 + 0.55 * lob + 0.17 * groove
        if t < 0.22:  # inner chamfer: catches light where it faces it (lower right)
            face = -math.cos(a - a0) * -1
            v = v * 0.7 + 0.55 * max(0.0, -face) + 0.06
        if t > 0.86:
            v *= 0.55
        v = 255 * max(0.0, min(1.0, v))
        return (v, v, v)
    im = field(S, f, dither=0.8).convert("RGBA")
    m = Image.new("L", (S * K, S * K), 0)
    d = ImageDraw.Draw(m)
    d.ellipse([(c - r_out) * K, (c - r_out) * K, (c + r_out) * K, (c + r_out) * K], fill=255)
    d.ellipse([(c - r_in) * K, (c - r_in) * K, (c + r_in) * K, (c + r_in) * K], fill=0)
    im.putalpha(m.resize((S, S), Image.LANCZOS))
    return im


def ring_shadow(S):
    """Untinted: the ring stands above the dial and throws a soft shadow from the upper left."""
    c = S / 2
    r = S * RIM_IN
    k = K
    out = recess_overlay(S, c, c, r, hi_a=0.0, sh_a=0.8)
    im, d = canvas(S)
    box = [(c - r - 0.6) * k, (c - r - 0.6) * k, (c + r + 0.6) * k, (c + r + 0.6) * k]
    d.ellipse(box, outline=(0, 0, 0, 180), width=round(1.4 * k))
    d.arc(box, -15, 105, fill=(255, 255, 255, 120), width=round(1.1 * k))
    out.alpha_composite(down(im, S))
    return out


def track(S):
    c = S / 2
    im, d = canvas(S)
    ro, ri = S * 0.436, S * 0.404
    d.ellipse([(c - ri) * K, (c - ri) * K, (c + ri) * K, (c + ri) * K], outline=(255, 255, 255, 170), width=round(0.9 * K))
    for m in range(60):
        five = m % 5 == 0
        x0, y0 = polar(c, c, ri if not five else ri - S * 0.004, m * 6)
        x1, y1 = polar(c, c, ro, m * 6)
        d.line([x0 * K, y0 * K, x1 * K, y1 * K], fill=(255, 255, 255, 255 if five else 205), width=round((3.2 if five else 1.2) * K))
    return down(im, S)


def _raise(mask_layer):
    """Make a white numeral layer stand proud: lit top-left edge, soft contact shadow."""
    a = mask_layer.getchannel("A")
    W = a.size[0]
    body = Image.new("L", a.size, 232)
    moved = Image.new("L", a.size, 0)
    moved.paste(a, (1, 1))
    body.paste(255, (0, 0), ImageChops.subtract(a, moved))
    moved = Image.new("L", a.size, 0)
    moved.paste(a, (-1, -1))
    body.paste(176, (0, 0), ImageChops.subtract(a, moved))
    lay = Image.merge("RGBA", (body, body, body, a))
    return shadow(lay, 2, 3, 1.4, 170)


def numerals(S, ink=(255, 255, 255), raised=True):
    c = S / 2
    labels = {h: str(h) for h in range(1, 12) if h != 3}
    lay = roman_glyphs(S, labels, S * 0.321, S * 0.076, ink=ink, weight=500, radial=False, fnt_name="Outfit")
    # triangle at twelve
    im, d = canvas(S)
    top, hw, h = c - S * 0.375, S * 0.042, S * 0.082
    pts = [((c - hw) * K, top * K), ((c + hw) * K, top * K), (c * K, (top + h) * K)]
    d.polygon(pts, fill=tuple(ink) + (255,))
    lay.alpha_composite(down(im, S))
    return _raise(lay) if raised else lay


def window_frame(S):
    x, y, w, h = _window(S)
    k = K
    im, d = canvas(S)
    d.rounded_rectangle([(x - 2) * k, (y - 2) * k, (x + w + 2) * k, (y + h + 2) * k], radius=6 * k, fill=(92, 95, 101, 255))
    d.rounded_rectangle([(x - 2) * k, (y - 2) * k, (x + w + 1) * k, (y + h + 1) * k], radius=6 * k, fill=(176, 179, 186, 255))
    d.rounded_rectangle([(x - 1) * k, (y - 1) * k, (x + w + 2) * k, (y + h + 2) * k], radius=5 * k, fill=(70, 72, 78, 255))
    d.rounded_rectangle([x * k, y * k, (x + w) * k, (y + h) * k], radius=4 * k, fill=(11, 11, 12, 255))
    return shadow(down(im, S), 1, 2, 1.4, 130)


def sword(S, L, w, tail, lume="#efe3bc"):
    """Sword hand: dark steel frame with bevels, a two-tone cream lume insert."""
    c = S / 2
    k = 4
    N = S * k
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def P(pts):
        return [((c + x) * k, (c - y) * k) for x, y in pts]
    neck, stem = S * 0.052, w * 0.22
    left = [(0, L), (-w * 0.5, L - w * 1.7), (-w * 0.34, neck), (-stem, neck - 4), (-stem, -tail)]
    right = [(-x, y) for x, y in reversed(left[1:])]
    body = left + right
    d.polygon(P(body), fill=(86, 89, 96, 255))
    d.polygon(P([(0, L), (0, -tail), (stem, -tail), (stem, neck - 4), (w * 0.34, neck), (w * 0.5, L - w * 1.7)]), fill=(52, 54, 60, 255))
    d.line(P([(-stem, -tail), (-stem, neck - 4), (-w * 0.34, neck), (-w * 0.5, L - w * 1.7), (0, L)]), fill=(214, 218, 226, 255), width=round(1.0 * k))
    d.line(P([(0, L), (w * 0.5, L - w * 1.7), (w * 0.34, neck), (stem, neck - 4), (stem, -tail), (-stem, -tail)]), fill=(132, 136, 145, 255), width=round(0.8 * k))
    m = 2.3
    y0, y1 = neck + 5, L - w * 1.75
    li = [(0, L - m * 2.6), (-(w * 0.5 - m), y1), (-(w * 0.34 - m), y0)]
    d.polygon(P(li + [(0, y0)]), fill=hexrgb(lume) + (255,))
    shade = tuple(int(v * 0.88) for v in hexrgb(lume))
    d.polygon(P([(x * -1, y) for x, y in li] + [(0, y0)]), fill=shade + (255,))
    return im.resize((S, S), Image.LANCZOS), body


def cap(S):
    return metal_cap(S, S * 0.024, [(0, "#3b3d43"), (0.55, "#7d8189"), (1, "#e4e7ee")], rim="#141518")


def seconds(S, col, dx=0, dy=0, shade=False):
    c = round(S / 2)
    length, tail = S * 0.428, S * 0.105
    pip_y, r = round(c - S * 0.355), 5
    w = 2.2 if shade else 1.4
    parts = (f'<Line startX="{c}" startY="{round(c + tail)}" endX="{c}" endY="{round(c - length)}"><Stroke color="{col}" thickness="{w:g}" cap="ROUND"/></Line>'
             f'<Line startX="{c}" startY="{round(c + tail)}" endX="{c}" endY="{round(c + tail * 0.48)}"><Stroke color="{col}" thickness="4" cap="ROUND"/></Line>'
             f'<Ellipse x="{c - r}" y="{pip_y - r}" width="{2 * r}" height="{2 * r}"><Fill color="{col}"/></Ellipse>'
             f'<Ellipse x="{c - 3}" y="{c - 3}" width="6" height="6"><Fill color="{col}"/></Ellipse>')
    if not shade:
        parts += f'<Ellipse x="{c - 2}" y="{pip_y - 2}" width="4" height="4"><Fill color="#fffff9e8"/></Ellipse>'
    return f'<PartDraw x="{dx}" y="{dy}" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}{parts}</PartDraw>'


def night_ring(S, ring):
    """Always-on: a trace of the machined ring, only its two reflections along the light, falling to black."""
    c = S / 2
    a0 = math.atan2(-0.62, -0.5)

    def f(x, y):
        k = math.cos(math.atan2(y - c, x - c) - a0)
        v = 255 * abs(k) ** 5 * (1.0 if k > 0 else 0.7)
        return (v, v, v)
    out = lights_down(ring, level=0.48, black=0.3)
    a = out.getchannel("A")
    out = ImageChops.multiply(out.convert("RGB"), field(S, f, dither=0.0)).point(lambda v: 0 if v < 10 else v).convert("RGBA")
    out.putalpha(a)
    return out


def night_lume(S):
    """Always-on: the lume itself (greyscale, tinted live). The same numerals and triangle, solid,
    a little stronger towards the upper left with a soft glow, plus the minute track, dimmer."""
    nums = numerals(S, raised=False).getchannel("A")
    ticks = track(S).getchannel("A")
    c = S / 2
    ticks_mask = Image.new("L", (S * K, S * K), 0)
    d = ImageDraw.Draw(ticks_mask)
    for h in range(12):  # only the hour ticks stay lit
        x0, y0 = polar(c, c, S * 0.397, h * 30)
        x1, y1 = polar(c, c, S * 0.439, h * 30)
        d.line([x0 * K, y0 * K, x1 * K, y1 * K], fill=255, width=7 * K)
    fives = ImageChops.multiply(ticks, ticks_mask.resize((S, S), Image.LANCZOS))
    glow = nums.filter(ImageFilter.GaussianBlur(3.2)).point(lambda v: v * 22 // 100)
    a = ImageChops.lighter(ImageChops.lighter(nums.point(lambda v: v * 176 // 255), fives.point(lambda v: v * 130 // 255)), glow)
    fall = field(S, lambda x, y: (255 * (0.9 - 0.14 * (x + y - S) / S),) * 3, dither=0.0).convert("L")
    out = Image.new("RGBA", (S, S), (255, 255, 255, 255))
    out.putalpha(ImageChops.multiply(a, fall))
    return out


def build(S):
    imgs = {"dial": dial_grain(S), "ring": machined_ring(S), "rsh": ring_shadow(S), "track": track(S),
            "nums": numerals(S), "win": window_frame(S), "cap": cap(S)}
    imgs["hour"], hp = sword(S, S * 0.265, S * 0.062, S * 0.052)
    imgs["minute"], mp = sword(S, S * 0.418, S * 0.048, S * 0.062)
    imgs["hour_sh"] = silhouette_shadow(imgs["hour"], 2.6, 150)
    imgs["minute_sh"] = silhouette_shadow(imgs["minute"], 2.6, 140)
    # always-on: the same dial with the lights down: glowing lume, a trace of the ring, solid hands
    imgs["aod_ring"] = night_ring(S, imgs["ring"])
    imgs["aod_lume"] = night_lume(S)
    imgs["aod_win"] = lights_down(imgs["win"], level=0.55, black=0.2)
    imgs["hour_aod"] = night_hand(imgs["hour"], lo=62, hi=232)
    imgs["minute_aod"] = night_hand(imgs["minute"], lo=62, hi=232)
    imgs["cap_aod"] = night_hand(imgs["cap"], lo=40, hi=190, halo=0)

    wx, wy, ww, wh = _window(S)
    date = text(wx, wy, ww, wh, "%s", ["[DAY]"], size=20, color="#ecdfb9", weight="MEDIUM")
    night_date = text(wx, wy, ww, wh, "%s", ["[DAY]"], size=20, color="#b0a580", weight="MEDIUM")
    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    configs, strings = theme_config(THEMES, label="Dial")
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("dial", S), 0),
            tinted(full_image("ring", S), 2),
            full_image("rsh", S),
            tinted(full_image("track", S), 1),
            tinted(full_image("nums", S), 1),
            full_image("win", S),
            date,
            shadow_part("hour_sh", S, hour_expr, 3, 4),
            rotating("hour", S, hour_expr),
            shadow_part("minute_sh", S, min_expr, 4, 6),
            rotating("minute", S, min_expr),
            seconds(S, argb("#000000", 80), 4, 7, shade=True),
            full_image("cap", S),
            seconds(S, cfg(3)),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("aod_ring", S), 2),
            tinted(full_image("aod_lume", S), 4),
            full_image("aod_win", S),
            night_date,
            rotating("hour_aod", S, hour_expr),
            rotating("minute_aod", S, "[MINUTE] * 6"),
            full_image("cap_aod", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("pilot", S, "10:08:32", spec=spec).convert("RGB")
    return spec
