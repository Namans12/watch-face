"""Regent: a 1930s sector dial in two-tone metal. A satin-brushed hour sector (crisp printed
circles and hour divisions, fine applied batons, slim Arabic 12 - 3 - 9) surrounds a recessed,
circular-brushed centre with a small-seconds register at six. Railroad minute track outside,
slim hands with one polished and one brushed flank. Slate, Silver or Navy."""
from faces.lib import *
from faces.guilloche import (smooth, shadow, silhouette_shadow, facet_hand, metal_cap, roman_glyphs,
                             night_hand, tinted, mul, shadow_part)
from faces.guilloche import recess_overlay

NAME = "Regent"
CLOCK = "ANALOG"

# sector ring, centre + outer track, print on ring, print on centre / track, applied metal + hands, seconds, metal at night
THEMES = [
    ("Slate", ["#8c919a", "#363a42", "#14161a", "#d5d9df", "#f6f7f9", "#e9ebef", "#f6f7f9"]),
    ("Silver", ["#f1eee7", "#cfccc4", "#25282f", "#25282f", "#3a4a70", "#23345e", "#a9bcf0"]),
    ("Navy", ["#98a3b3", "#1d2c50", "#0f1a33", "#cdd6e8", "#f6f7f9", "#e9ebef", "#f6f7f9"]),
]

K = SS


def _radii(S):
    """(centre disc, sector ring outer, track inner, track outer)"""
    return S * 0.305, S * 0.436, S * 0.449, S * 0.481


def _sub(S):
    return S / 2, S / 2 + S * 0.178, round(S * 0.108)


def _tab(n, seed):
    rnd = random.Random(seed)
    return [rnd.uniform(-1, 1) for _ in range(n)]


def _disc(S, r, cx=None, cy=None):
    cx = S / 2 if cx is None else cx
    cy = S / 2 if cy is None else cy
    m = Image.new("L", (S * K, S * K), 0)
    ImageDraw.Draw(m).ellipse([(cx - r) * K, (cy - r) * K, (cx + r) * K, (cy + r) * K], fill=255)
    return m.resize((S, S), Image.LANCZOS)


def ring_metal(S):
    """Sector ring: fine vertical satin brushing under one soft light from the upper left."""
    c = S / 2
    r0, r1, _, _ = _radii(S)
    cols = [(a * 0.6 + b * 0.4) for a, b in zip(_tab(S, 2), _tab(S, 8))]
    run = _tab(4096, 4)

    def f(x, y):
        dx, dy = x - c, y - c
        t = (dx + dy) / S
        v = 0.90 - 0.13 * t + 0.07 * math.exp(-((t + 0.34) / 0.2) ** 2)
        xi = int(x)
        v += 0.042 * cols[xi % S] + 0.020 * run[(xi * 37 + int(y / 9 + cols[xi % S] * 5)) % 4096]
        v = 255 * max(0.0, min(1.0, v))
        return (v, v, v)
    im = field(S, f, dither=1.0).convert("RGBA")
    im.putalpha(ImageChops.subtract(_disc(S, r1 + 1), _disc(S, r0 - 1)))
    return im


def base_metal(S):
    """Centre and outer track: circular brushing with the bow-tie glint of a turned surface."""
    c = S / 2
    r0, r1, _, _ = _radii(S)
    scx, scy, sr = _sub(S)
    fine, broad, sfine = _tab(S * 2, 11), _tab(S // 4 + 8, 12), _tab(200, 13)
    a0 = math.atan2(-0.62, -0.5)

    def f(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy)
        a = math.atan2(dy, dx)
        lob = abs(math.cos(a - a0)) ** 5
        i = r * 1.35
        j = int(i)
        u = i - j
        g = fine[j] * (1 - u) + fine[j + 1] * u
        if r < r0:
            ds = math.hypot(x - scx, y - scy)
            if ds < sr:
                ii = ds * 1.4
                jj = int(ii)
                g2 = sfine[jj] * (1 - (ii - jj)) + sfine[jj + 1] * (ii - jj)
                v = 0.80 + 0.075 * g2 + 0.11 * abs(math.cos(math.atan2(y - scy, x - scx) - a0)) ** 4
            else:
                v = 0.84 + 0.17 * lob * smooth(4, 60, r) + (0.055 * g + 0.035 * broad[int(r / 4)]) * (0.6 + 0.6 * lob)
        else:
            v = 0.90 - 0.10 * (dx + dy) / S + 0.025 * g - 0.10 * smooth(S * 0.47, S * 0.5, r)
        v = 255 * max(0.0, min(1.0, v))
        return (v, v, v)
    return field(S, f, dither=1.0)


def print_ring(S):
    """Printed sector lines on the brushed ring: two circles, hour divisions and quarter marks."""
    c = S / 2
    r0, r1, _, _ = _radii(S)
    im, d = canvas(S)
    ri = r0 + S * 0.031

    def circ(r, w, a=255):
        d.ellipse([(c - r) * K, (c - r) * K, (c + r) * K, (c + r) * K], outline=(255, 255, 255, a), width=round(w * K))
    circ(r1 - S * 0.006, 1.4)
    circ(ri, 1.4)
    for h in range(12):
        x0, y0 = polar(c, c, r0 + 1, h * 30)
        x1, y1 = polar(c, c, ri - 0.5, h * 30)
        d.line([x0 * K, y0 * K, x1 * K, y1 * K], fill=(255, 255, 255, 255), width=round(1.4 * K))
    for m in range(60):
        if m % 5:
            x0, y0 = polar(c, c, ri - S * 0.0125, m * 6)
            x1, y1 = polar(c, c, ri - 0.5, m * 6)
            d.line([x0 * K, y0 * K, x1 * K, y1 * K], fill=(255, 255, 255, 165), width=round(0.8 * K))
    return down(im, S)


def print_base(S):
    """Railroad minute track and the small-seconds scale."""
    c = S / 2
    _, _, t0, t1 = _radii(S)
    scx, scy, sr = _sub(S)
    im, d = canvas(S)

    def circ(cx, cy, r, w, a=255):
        d.ellipse([(cx - r) * K, (cy - r) * K, (cx + r) * K, (cy + r) * K], outline=(255, 255, 255, a), width=round(w * K))

    def tick(cx, cy, ra, rb, ang, w, a=255):
        x0, y0 = polar(cx, cy, ra, ang)
        x1, y1 = polar(cx, cy, rb, ang)
        d.line([x0 * K, y0 * K, x1 * K, y1 * K], fill=(255, 255, 255, a), width=round(w * K))
    circ(c, c, t0, 1.0, 230)
    circ(c, c, t1, 1.0, 230)
    for m in range(60):
        if m % 5:
            tick(c, c, t0, t1 - 0.5, m * 6, 1.0, 220)
        else:
            tick(c, c, t0 - 0.5, t1 + S * 0.006, m * 6, 3.0)
    circ(scx, scy, sr - 4, 0.8, 190)
    for m in range(60):
        if m % 15 == 0:
            tick(scx, scy, sr - 12, sr - 4, m * 6, 1.5)
        elif m % 5 == 0:
            tick(scx, scy, sr - 9.5, sr - 4, m * 6, 1.1, 230)
        else:
            tick(scx, scy, sr - 7, sr - 4, m * 6, 0.7, 150)
    return down(im, S)


def furniture(S):
    """Untinted depth: the raised edge of the sector ring, recessed centre and register."""
    r0, r1, _, _ = _radii(S)
    c = S / 2
    out = recess_overlay(S, c, c, r0, hi_a=0.62, sh_a=0.62)
    out.alpha_composite(recess_overlay(S, *_sub(S), hi_a=0.5, sh_a=0.55))
    k = K
    im, d = canvas(S)
    box = [(c - r1) * k, (c - r1) * k, (c + r1) * k, (c + r1) * k]
    d.arc(box, 160, 300, fill=(255, 255, 255, 150), width=round(1.2 * k))
    d.arc(box, -20, 120, fill=(0, 0, 0, 170), width=round(1.6 * k))
    d.arc(box, 120, 160, fill=(0, 0, 0, 70), width=round(1.2 * k))
    d.arc(box, 300, 340, fill=(0, 0, 0, 70), width=round(1.2 * k))
    # thin polished case rim
    for r, col, w in ((S * 0.4995, (20, 21, 24, 255), 2.0), (S * 0.4945, (150, 154, 162, 255), 1.6)):
        d.ellipse([(c - r) * k, (c - r) * k, (c + r) * k, (c + r) * k], outline=col, width=round(w * k))
    d.arc([(c - S * 0.4945) * k, (c - S * 0.4945) * k, (c + S * 0.4945) * k, (c + S * 0.4945) * k], 180, 275, fill=(250, 251, 255, 255), width=round(1.6 * k))
    out.alpha_composite(down(im, S))
    return out


def applied(S):
    """Applied batons and the numerals 12, 3, 9: greyscale metal, tinted with the hands."""
    c = S / 2
    r0, r1, _, _ = _radii(S)
    im, d = canvas(S)
    ra, rb, w = r0 + S * 0.042, r1 - S * 0.018, S * 0.0115
    for h in (1, 2, 4, 5, 6, 7, 8, 10, 11):
        a = math.radians(h * 30)
        ux, uy = math.sin(a), -math.cos(a)
        px, py = -uy, ux

        def P(r, o):
            return ((c + ux * r + px * o) * K, (c + uy * r + py * o) * K)
        lit = (px * -0.62 + py * -0.78) > 0
        for side, v in ((1, 255 if lit else 185), (-1, 185 if lit else 255)):
            d.polygon([P(ra, side * w / 2), P(rb, side * w / 2), P(rb, 0), P(ra, 0)], fill=(v, v, v, 255))
        d.polygon([P(rb, w / 2), P(rb + w * 0.45, 0), P(rb, -w / 2)], fill=(235, 235, 235, 255))
        d.polygon([P(ra, w / 2), P(ra - w * 0.45, 0), P(ra, -w / 2)], fill=(160, 160, 160, 255))
    lay = down(im, S)
    nums = roman_glyphs(S, {0: "12", 3: "3", 9: "9"}, S * 0.372, S * 0.071, weight=300, radial=False, fnt_name="Outfit")
    lay.alpha_composite(nums)
    return shadow(lay, 1, 2, 1.5, 125)


def hand(S, L, w, tail):
    """Slim faceted hand: polished left flank, brushed right flank."""
    seg = [(L, 0.3), (L - w * 2.2, w * 0.27), (L * 0.3, w * 0.5), (S * 0.04, w * 0.42), (0, w * 0.34), (-tail, w * 0.34)]
    img = facet_hand(S, [seg], [(0, "#ffffff"), (0.55, "#e6e6e6"), (1, "#ffffff")], [(0, "#a8a8a8"), (1, "#9a9a9a")],
                     edge_lit="#ffffff", edge_dark="#5c5c5c")
    d = ImageDraw.Draw(img)
    c = S / 2
    # brushing strokes on the shaded flank
    rnd = random.Random(6)
    y = c - L * 0.86
    while y < c - S * 0.03:
        u = (c - y - L * 0.3) / (L - w * 2.2 - L * 0.3)
        hw = w * (0.5 - 0.23 * u) if u > 0 else w * 0.42
        v = rnd.randint(154, 178)
        d.line([(c + 0.4) * K, y * K, (c + hw - 0.7) * K, y * K], fill=(v, v, v, 255), width=1)
        y += 0.67
    return down(img, S), [seg]


def cap(S):
    return metal_cap(S, S * 0.019, [(0, "#8a8a8a"), (0.5, "#dcdcdc"), (1, "#ffffff")], rim="#3c3c3c")


def sub_cap(S):
    scx, scy, _ = _sub(S)
    k = 6
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for r, v, o in ((3.4, 90, 0), (2.7, 215, 0), (1.3, 255, -0.6)):
        d.ellipse([(scx - r + o) * k, (scy - r + o) * k, (scx + r + o) * k, (scy + r + o) * k], fill=(v, v, v, 255))
    return shadow(im.resize((S, S), Image.LANCZOS), 1, 1, 1.0, 110)


def seconds(S, col, dx=0, dy=0, w=1.2):
    scx, scy, sr = _sub(S)
    c = sr
    parts = (f'<Line startX="{c}" startY="{round(c + sr * 0.25)}" endX="{c}" endY="{round(c - sr * 0.84)}">'
             f'<Stroke color="{col}" thickness="{w:g}" cap="BUTT"/></Line>'
             f'<Ellipse x="{c - 3}" y="{round(c + sr * 0.2) - 3}" width="6" height="6"><Fill color="{col}"/></Ellipse>')
    return (f'<PartDraw x="{round(scx - sr) + dx}" y="{round(scy - sr) + dy}" width="{2 * sr}" height="{2 * sr}" pivotX="0.5" pivotY="0.5">'
            f'{SECOND_GLIDE}{parts}</PartDraw>')


def night_sectors(S, ring, pring, pbase, peak=50):
    """Always-on (greyscale, tinted live with the ring colour): the lit sector ring as faint real metal.
    The satin catches the light in two soft wedges, the printed circles and hour divisions stay cut
    into it, the raised edges glint, and the railroad ticks show only where the light falls."""
    c = S / 2
    r0, r1, t0, t1 = _radii(S)
    a0 = math.atan2(-0.62, -0.5)

    def light(x, y):
        k = math.cos(math.atan2(y - c, x - c) - a0)
        return abs(k) ** 4 * (1.0 if k > 0 else 0.72)

    def f(x, y):
        r = math.hypot(x - c, y - c)
        g = light(x, y)
        v = 0.0
        if r0 - 1 < r < r1 + 1:
            metal = ring.getpixel((int(x), int(y)))[0] / 230
            v = peak * g * metal ** 3 * (1 - pring.getpixel((int(x), int(y)))[3] / 255)
        for edge, amp in ((r0, 66), (r1, 80)):  # polished lips of the step
            v += amp * light(x, y) ** 0.6 * math.exp(-((r - edge) / 0.9) ** 2)
        if t0 - 1 < r:
            v += 112 * g ** 0.8 * pbase.getpixel((int(x), int(y)))[3] / 255 * (1 if r < t1 + 4 else 0)
        v = 0 if v < 12 else min(255.0, v)
        return (v, v, v)
    out = field(S, f, dither=0.0).convert("RGBA")
    # the small-seconds register: just its recessed lip, lit on the lower right
    scx, scy, sr = _sub(S)

    def lip(x, y):
        dx, dy = x - scx, y - scy
        towards = max(0.0, math.cos(math.atan2(dy, dx) - a0 - math.pi))
        v = 120 * towards ** 1.2 * math.exp(-((math.hypot(dx, dy) - sr + 0.8) / 1.6) ** 2)
        v = 0 if v < 12 else v
        return (v, v, v)
    return ImageChops.lighter(out, field(S, lip, dither=0.0).convert("RGBA"))


def build(S):
    imgs = {"base": base_metal(S), "ring": ring_metal(S), "pring": print_ring(S), "pbase": print_base(S),
            "furn": furniture(S), "applied": applied(S), "cap": cap(S), "subcap": sub_cap(S)}
    imgs["hour"], hs = hand(S, S * 0.29, S * 0.034, S * 0.05)
    imgs["minute"], ms = hand(S, S * 0.458, S * 0.027, S * 0.065)
    imgs["hour_sh"] = silhouette_shadow(imgs["hour"], 2.4, 125)
    imgs["minute_sh"] = silhouette_shadow(imgs["minute"], 2.2, 125)
    # always-on: the same dial with the lights down: faint sector metal, soft numerals, solid hands
    imgs["aod_dial"] = night_sectors(S, imgs["ring"], imgs["pring"], imgs["pbase"])
    imgs["aod_marks"] = night_hand(imgs["applied"], lo=84, hi=172, halo=0)
    imgs["hour_aod"] = night_hand(imgs["hour"], lo=110, hi=236)
    imgs["minute_aod"] = night_hand(imgs["minute"], lo=110, hi=236)
    imgs["cap_aod"] = night_hand(imgs["cap"], lo=96, hi=220, halo=0)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    configs, strings = theme_config(THEMES, label="Dial")
    scene = "\n    ".join([
        group("active", S, [
            tinted(full_image("base", S), 1),
            tinted(full_image("ring", S), 0),
            tinted(full_image("pring", S), 2),
            tinted(full_image("pbase", S), 3),
            full_image("furn", S),
            tinted(full_image("applied", S), 4),
            seconds(S, argb("#000000", 90), 1, 2, 1.8),
            seconds(S, cfg(5)),
            tinted(full_image("subcap", S), 4),
            shadow_part("hour_sh", S, hour_expr),
            shadow_part("minute_sh", S, min_expr, 3, 4),
            tinted(rotating("hour", S, hour_expr), 4),
            tinted(rotating("minute", S, min_expr), 4),
            tinted(full_image("cap", S), 4),
        ], "active"),
        group("ambient", S, [
            tinted(full_image("aod_dial", S), 0),
            tinted(full_image("aod_marks", S), 6),
            tinted(rotating("hour_aod", S, hour_expr), 6),
            tinted(rotating("minute_aod", S, "[MINUTE] * 6"), 6),
            tinted(full_image("cap_aod", S), 6),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("regent", S, "10:08:32", spec=spec).convert("RGB")
    return spec
