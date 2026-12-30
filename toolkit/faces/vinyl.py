"""Vinyl: a record on a turntable, seen from above. Fine grooves and track gaps under a bow-tie
reflection that stays put, a printed paper label that turns once a minute (its wedge mark is the
seconds hand) and a tonearm whose reach across the record is the watch battery: at the outer edge
when full, up by the label when empty. Slim bright clock hands ride above it all. The date is
printed on the still centre of the label. Tangerine, Cobalt or Cream labels."""
from faces.lib import *
from faces.guilloche import smooth, shadow, silhouette_shadow, shadow_part, column

NAME = "Vinyl"
CLOCK = "ANALOG"

# label paper, label ink, light print, date ink, hand accent
THEMES = [
    ("Tangerine", ["#ee7a2b", "#2b1a10", "#fbefd6", "#2b1a10", "#ff8a35"]),
    ("Cobalt", ["#2752ae", "#0d1838", "#eef1f8", "#ffffff", "#5b92ff"]),
    ("Cream", ["#ebdcb2", "#86301f", "#fffaea", "#4a2015", "#d64a2e"]),
]

K = SS
RECORD = 0.452                 # radius of the record, fraction of S
LABEL = 0.188                  # radius of the paper label
STILL = 0.130                  # inside this the label is plain (date lives here)
PIVOT = (0.329, -0.256)        # tonearm pivot from the centre, fraction of S
ARM = 0.393                    # pivot to stylus
ARM_EMPTY, ARM_FULL = 204.5, 169.2   # clock angle of the arm at 0 % and 100 %


def _disc(S, r, cx=None, cy=None, k=4):
    cx = S / 2 if cx is None else cx
    cy = S / 2 if cy is None else cy
    m = Image.new("L", (S * k, S * k), 0)
    ImageDraw.Draw(m).ellipse([(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k], fill=255)
    return m.resize((S, S), Image.LANCZOS)


# ---------------------------------------------------------------- deck and record

def deck(S):
    """The platter's brushed rim, showing round the record."""
    c = S / 2
    rnd = random.Random(12)
    tab = [rnd.uniform(-1, 1) for _ in range(S * 2)]
    a0 = math.atan2(-0.62, -0.5)
    r_in = S * RECORD - 3

    def f(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy)
        if r < r_in:
            return (0, 0, 0)
        a = math.atan2(dy, dx)
        lob = abs(math.cos(a - a0)) ** 3
        i = r * 1.7
        j = int(i)
        g = tab[j % len(tab)] * (1 - (i - j)) + tab[(j + 1) % len(tab)] * (i - j)
        v = 34 + 38 * lob + 9 * g - 8 * (dx + dy) / S
        t = (r - S * RECORD) / (S * (0.5 - RECORD))
        if t > 0.86:                       # outer chamfer
            v = v * 0.55 + 90 * max(0.0, -(dx + dy) / (1.414 * r))
        return (v, v, v * 1.04)
    out = field(S, f, dither=0.8).convert("RGBA")
    out.putalpha(_disc(S, S * 0.5))
    # the record's shadow on the rim
    sh = Image.new("RGBA", (S, S))
    sh.putalpha(_disc(S, S * RECORD + 1, c + 3, c + 4).point(lambda v: v * 210 // 255))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)))
    return out


def record(S):
    """Black vinyl: groove texture with track gaps, raised lead-in bead, smooth dead wax, and the
    two-winged reflection that does not move."""
    c = S / 2
    R = S * RECORD
    rl = S * LABEL
    rnd = random.Random(77)
    n = int(R * 4) + 8
    raw = [rnd.uniform(-1, 1) for _ in range(n)]
    fine = [(raw[i] + 0.5 * raw[i - 1]) / 1.5 for i in range(n)]
    broad = [rnd.uniform(-1, 1) for _ in range(int(R / 5) + 3)]
    gaps = [R * 0.575, R * 0.722, R * 0.858]
    dead = rl + S * 0.028
    axis = math.radians(-52)        # reflection runs towards half past ten / half past four

    def f(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy)
        if r > R + 1.5:
            return (0, 0, 0)
        a = math.atan2(dy, dx) - math.atan2(-0.78, -0.62)
        cs = math.cos(a)
        wing = (cs * cs) ** 4 * (1.0 if cs > 0 else 0.85)
        soft = (cs * cs) ** 2
        i = r * 2.3
        j = int(i)
        g = fine[j] * (1 - (i - j)) + fine[j + 1] * (i - j)
        b = broad[int(r / 5)] * (1 - (r / 5 - int(r / 5))) + broad[int(r / 5) + 1] * (r / 5 - int(r / 5))
        smoothv = 0.0
        for gp in gaps:
            smoothv = max(smoothv, max(0.0, 1 - abs(r - gp) / 2.6))
        smoothv = max(smoothv, 1 - smooth(dead - 2, dead + 1, r))
        tex = 0.55 + 0.75 * g + 0.30 * b
        v = 11 + 5.5 * g + 2.5 * b
        v += wing * 118 * max(0.0, tex) + soft * 17
        v = v * (1 - smoothv) + (9 + wing * 74 + soft * 9) * smoothv
        # run-out spiral and the two edges of each gap
        for gp in gaps:
            v += (7 + 70 * wing) * max(0.0, 1 - abs(r - gp - 2.6) / 0.9)
        v += (6 + 34 * wing) * max(0.0, 1 - abs(r - (rl + S * 0.015)) / 0.8)
        # raised lead-in bead and bevel at the edge
        if r > R - 6:
            lit = -(dx + dy) / (1.414 * r)
            v = 16 + wing * 46 + 70 * max(0.0, lit) * smooth(R - 3, R, r) + 26 * max(0.0, -lit) * smooth(R - 2.2, R, r)
            v += 24 * max(0.0, 1 - abs(r - (R - 5.5)) / 1.0) * (0.3 + wing)
        warm = wing * 0.05
        return (v * (1 + warm), v, v * (1.07 - warm))
    out = field(S, f, dither=1.0).convert("RGBA")
    out.putalpha(_disc(S, R))
    return out


def hour_marks(S):
    """Twelve small applied marks on the platter rim; twelve o'clock is doubled."""
    c = S / 2
    k = 4
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r0, r1 = S * 0.461, S * 0.491
    for h in range(12):
        a = math.radians(h * 30)
        ux, uy = math.sin(a), -math.cos(a)
        px, py = -uy, ux
        w = 3.2 if h % 3 == 0 else 2.2
        for off in ((-3.6, 3.6) if h == 0 else (0,)):
            pts = [(c + ux * r + px * (off + s * w / 2), c + uy * r + py * (off + s * w / 2)) for r, s in ((r0, -1), (r1, -1), (r1, 1), (r0, 1))]
            d.polygon([(x * k, y * k) for x, y in pts], fill=(236, 236, 232, 255))
    return shadow(down(im, S), 1, 2, 1.2, 190)


# ---------------------------------------------------------------- label

def _box(S):
    return 2 * round(S * LABEL + 2)


def _label_layers(S):
    """Three white layers for the turning label (paper, ink, light print), each a square of _box(S)."""
    D = _box(S)
    k = 5
    c = D * k / 2
    R = S * LABEL * k
    Ri = S * STILL * k

    def layer():
        im = Image.new("L", (D * k, D * k), 0)
        return im, ImageDraw.Draw(im)

    def circ(d, r, **kw):
        d.ellipse([c - r, c - r, c + r, c + r], **kw)

    paper, dp = layer()
    circ(dp, R, fill=255)

    ink, di = layer()
    lite, dl = layer()
    mid = (R + Ri) / 2
    # a broad ink band across the lower third of the ring, with a light pinstripe either side
    di.pieslice([c - R + 3 * k, c - R + 3 * k, c + R - 3 * k, c + R - 3 * k], 25, 155, fill=255)
    circ(di, Ri, fill=0)
    for a0, a1 in ((17, 22), (158, 163)):
        dl.pieslice([c - R + 3 * k, c - R + 3 * k, c + R - 3 * k, c + R - 3 * k], a0, a1, fill=255)
    circ(dl, Ri, fill=0)
    # sun rays fanning over the right shoulder
    for i in range(6):
        a0 = -62 + i * 11
        di.pieslice([c - R + 3 * k, c - R + 3 * k, c + R - 3 * k, c + R - 3 * k], a0, a0 + 5.5 - i * 0.4, fill=255)
    circ(di, Ri, fill=0)
    # three dots over the left shoulder
    for i, a in enumerate((252, 262, 272)):
        x, y = polar(c, c, mid, a)
        rr = (4.6 - i * 1.1) * k * S / 438
        di.ellipse([x - rr, y - rr, x + rr, y + rr], fill=255)
    # fine rules
    circ(di, R - 2.2 * k, outline=255, width=round(1.1 * k))
    circ(dl, Ri + 2.4 * k, outline=255, width=round(1.0 * k))
    circ(di, Ri, outline=255, width=round(0.9 * k))

    # lettering round the ring
    f = font("Outfit", S * 0.025 * k, wght=700)

    def arc_text(mask, s, centre_deg, flip):
        widths = [f.getlength(ch) + 1.2 * k for ch in s]
        total = sum(widths)
        pos = -total / 2
        for ch, w in zip(s, widths):
            a = centre_deg + math.degrees((pos + w / 2) / mid) * (-1 if flip else 1)
            pos += w
            tile = Image.new("L", (int(w) + 30 * k, 30 * k), 0)
            ImageDraw.Draw(tile).text((tile.width / 2, tile.height / 2), ch, font=f, fill=255, anchor="mm")
            tile = tile.rotate(-(a + (180 if flip else 0)), resample=Image.BICUBIC, expand=True)
            x, y = polar(c, c, mid, a)
            mask.paste(255, (round(x - tile.width / 2), round(y - tile.height / 2)), tile)

    arc_text(lite, "LONG PLAY", 180, True)
    arc_text(ink, "SIDE A", 312, False)
    arc_text(ink, "33 RPM", 92, False)
    # the seconds mark: a wedge at the top edge, pointing out
    tip, base = R - 0.5 * k, R - S * 0.046 * k
    dl.polygon([(c, c - tip), (c - 7.4 * k, c - base), (c + 7.4 * k, c - base)], fill=255)
    di.line([(c, c - tip), (c - 7.4 * k, c - base), (c + 7.4 * k, c - base), (c, c - tip)], fill=255, width=round(2.4 * k), joint="curve")

    disc_mask = paper
    out = []
    for i, m in enumerate((paper, ink, lite)):
        m = ImageChops.multiply(m, disc_mask) if i else m
        a = m.resize((D, D), Image.LANCZOS)
        im = Image.new("RGBA", (D, D), (255, 255, 255, 0))
        im.putalpha(a)
        out.append(im)
    return out


def paper_shade(S):
    """Untinted and still: paper tooth, the light on the label and the lip where it meets the wax."""
    c = S / 2
    R = S * LABEL
    rnd = random.Random(9)
    out = Image.new("RGBA", (S, S))
    px = out.load()
    for y in range(int(c - R - 3), int(c + R + 4)):
        for x in range(int(c - R - 3), int(c + R + 4)):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            r = math.hypot(dx, dy)
            if r > R + 2:
                continue
            if r > R - 0.5:
                px[x, y] = (0, 0, 0, int(170 * max(0.0, 1 - abs(r - R - 0.5) / 1.5)))
                continue
            t = -(dx + dy) / (2 * R) + rnd.uniform(-0.09, 0.09) - 0.25 * (r / R) ** 6
            if t > 0:
                px[x, y] = (255, 250, 235, int(min(1.0, t) * 40))
            else:
                px[x, y] = (20, 10, 0, int(min(1.0, -t) * 62))
    return out


def spindle(S):
    """Chrome spindle and the cap over the hands' pivot."""
    c = S / 2
    k = 6
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for r, v, o in ((9.0, 40, 0), (7.8, 118, 0), (6.4, 176, -0.5), (4.6, 214, -1.1), (2.2, 252, -1.9)):
        d.ellipse([(c - r + o) * k, (c - r + o) * k, (c + r + o) * k, (c + r + o) * k], fill=(v, v, v + 3, 255))
    return shadow(im.resize((S, S), Image.LANCZOS), 2, 3, 2.2, 160)


# ---------------------------------------------------------------- tonearm

def _pivot(S):
    return round(S / 2 + S * PIVOT[0]), round(S / 2 + S * PIVOT[1])


def _rod(im, box, stops, k, radius, horizontal=False):
    """A turned metal cylinder: rounded rectangle filled with a cross-section gradient."""
    x0, y0, x1, y1 = [round(v * k) for v in box]
    w, h = x1 - x0, y1 - y0
    if horizontal:
        g = column(h, stops).resize((w, h))
    else:
        g = column(w, stops).rotate(90, expand=True).resize((w, h))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius * k, fill=255)
    im.paste(g, (x0, y0), m)


ALU = [(0, "#5d6066"), (0.28, "#f4f5f7"), (0.5, "#b9bcc2"), (0.8, "#6b6e74"), (1, "#9a9da3")]
DARK = [(0, "#3a3c41"), (0.3, "#8c8f95"), (0.55, "#3d3f44"), (1, "#202125")]


def tonearm(S):
    """The arm pointing straight down from its pivot, in a square whose centre is the pivot."""
    L = S * ARM
    half = round(L + 14)
    D = 2 * half
    k = 4
    im = Image.new("RGBA", (D * k, D * k), (0, 0, 0, 0))
    c = D / 2
    s = S / 438
    # counterweight behind the pivot
    _rod(im, (c - 3 * s, c - 22 * s, c + 3 * s, c), ALU, k, 1.5)
    _rod(im, (c - 10.5 * s, c - 33 * s, c + 10.5 * s, c - 15 * s), DARK, k, 3.5)
    _rod(im, (c - 11 * s, c - 27 * s, c + 11 * s, c - 24 * s), ALU, k, 0.5)
    # tube, then a slight crank into the headshell
    _rod(im, (c - 3.4 * s, c - 4 * s, c + 3.4 * s, c + L - 24 * s), ALU, k, 2.5)
    head = Image.new("RGBA", im.size, (0, 0, 0, 0))
    hy = c + L - 26 * s
    _rod(head, (c - 4.4 * s, hy, c + 4.4 * s, hy + 6 * s), ALU, k, 1.5)
    _rod(head, (c - 7.2 * s, hy + 5 * s, c + 7.2 * s, hy + 31 * s), DARK, k, 3)
    d = ImageDraw.Draw(head)
    d.line([(c + 7 * s) * k, (hy + 11 * s) * k, (c + 13 * s) * k, (hy + 8 * s) * k], fill=(205, 208, 214, 255), width=round(1.8 * k * s))
    for yy in (12, 22):
        d.ellipse([(c - 2 * s) * k, (hy + yy * s) * k, (c + 2 * s) * k, (hy + (yy + 4) * s) * k], fill=(196, 199, 205, 255))
    # the stylus sits at (c, c + L): a tiny red tip line marks where the arm reads
    d.line([(c - 4 * s) * k, (c + L) * k, (c + 4 * s) * k, (c + L) * k], fill=(232, 62, 40, 255), width=round(2.2 * k * s))
    head = head.rotate(-11, resample=Image.BICUBIC, center=(c * k, hy * k))
    im.alpha_composite(head)
    return im.resize((D, D), Image.LANCZOS)


def arm_base(S):
    """Still parts of the arm: its turned base plate and the bearing housing."""
    cx, cy = _pivot(S)
    s = S / 438
    k = 4
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for r, v, o in ((21, 16, 0), (19.5, 112, 0.7), (18.4, 62, -0.3), (13, 24, 0.6), (11.6, 138, -0.4), (10, 82, 0)):
        r *= s
        d.ellipse([(cx - r - o) * k, (cy - r - o) * k, (cx + r - o) * k, (cy + r - o) * k], fill=(v, v, v + 4, 255))
    return shadow(im.resize((S, S), Image.LANCZOS), 3, 5, 3.5, 165)


def arm_cap(S):
    cx, cy = _pivot(S)
    s = S / 438
    k = 6
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for r, v, o in ((7.2, 60, 0), (6.0, 170, -0.3), (4.2, 218, -0.9), (1.8, 252, -1.6)):
        r *= s
        d.ellipse([(cx - r + o) * k, (cy - r + o) * k, (cx + r + o) * k, (cy + r + o) * k], fill=(v, v, v + 4, 255))
    return shadow(im.resize((S, S), Image.LANCZOS), 1, 2, 1.2, 140)


# ---------------------------------------------------------------- hands

def hand(S, L, w, tail):
    """Slim white baton with a dark keyline, so it holds against grooves, label and tonearm."""
    c = S / 2
    k = 5
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def bar(grow, fill):
        d.rounded_rectangle([(c - w / 2 - grow) * k, (c - L - grow) * k, (c + w / 2 + grow) * k, (c + tail + grow) * k],
                            radius=(w / 2 + grow) * k, fill=fill)
    bar(1.4, (10, 10, 12, 235))
    bar(0, (255, 255, 255, 255))
    d.rectangle([(c + 0.3) * k, (c - L + w * 0.6) * k, (c + w / 2) * k, (c + tail - w * 0.5) * k], fill=(214, 216, 222, 255))
    return im.resize((S, S), Image.LANCZOS)


def hand_accent(S, L, w):
    """The coloured stripe down the outer part of a hand (white layer, tinted)."""
    c = S / 2
    k = 5
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([(c - w * 0.17) * k, (c - L + w * 0.75) * k, (c + w * 0.17) * k, (c - L * 0.56) * k],
                                         radius=w * 0.17 * k, fill=(255, 255, 255, 255))
    return im.resize((S, S), Image.LANCZOS)


# ---------------------------------------------------------------- always-on

def night_record(S, disc):
    """The record in a dark room: only the two wings of the lamp's reflection survive, the same
    grooves as lit, the upper left one stronger. They fade to black on every side."""
    c = S / 2
    R, rl = S * RECORD, S * LABEL
    a0 = math.atan2(-0.78, -0.62)

    def f(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy)
        cs = math.cos(math.atan2(dy, dx) - a0)
        wing = abs(cs) ** 14 * (1.0 if cs > 0 else 0.7)
        v = 148 * wing * smooth(rl - 4, rl + S * 0.09, r) * (1 - smooth(R - S * 0.11, R + 1, r))
        return (v, v, v)
    env = field(S, f, dither=1.0, seed=31).convert("RGB")
    im = ImageChops.multiply(disc.convert("RGB"), env)
    # a small floor off the smooth field: the far grooves go to true black
    return im.point([max(0, round((v - 3) * 0.92)) for v in range(256)] * 3).convert("RGBA")


def label_veil(S):
    """Black laid over the label: the lamp still reaches its upper left, the rest sinks into the dark."""
    D = _box(S)
    c = D / 2
    R = S * LABEL
    rnd = random.Random(33)
    im = Image.new("RGBA", (D, D))
    px = im.load()
    for y in range(D):
        for x in range(D):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            if math.hypot(dx, dy) > R + 2:
                continue
            d = math.hypot(dx + 0.55 * R, dy + 0.62 * R) / R
            keep = 0.035 + 0.215 * math.exp(-(d / 1.08) ** 2)
            px[x, y] = (0, 0, 0, min(255, max(0, round(255 * (1 - keep) + rnd.uniform(-0.8, 0.8)))))
    return im


def build(S):
    s = S / 438
    paper, ink, lite = _label_layers(S)
    imgs = {"deck": deck(S), "record": record(S), "marks": hour_marks(S), "l_paper": paper, "l_ink": ink, "l_lite": lite,
            "shade": paper_shade(S), "spindle": spindle(S), "base": arm_base(S), "arm": tonearm(S), "armcap": arm_cap(S)}
    HL, HW, ML, MW = S * 0.262, 11 * s, S * 0.418, 7.6 * s
    imgs["hour"] = hand(S, HL, HW, 20 * s)
    imgs["minute"] = hand(S, ML, MW, 24 * s)
    imgs["hour_ac"] = hand_accent(S, HL, HW)
    imgs["minute_ac"] = hand_accent(S, ML, MW)
    imgs["hour_sh"] = silhouette_shadow(imgs["hour"], 3.0, 165)
    imgs["minute_sh"] = silhouette_shadow(imgs["minute"], 2.8, 150)
    imgs["nrecord"] = night_record(S, imgs["record"])
    imgs["nveil"] = label_veil(S)
    # the same hands and spindle with the light turned down: white metal stays white metal, the keyline stays black
    for key, res, k in (("hour_aod", "hour", 0.80), ("minute_aod", "minute", 0.82), ("ncap", "spindle", 0.66)):
        im = imgs[res]
        imgs[key] = Image.merge("RGBA", [ch.point([round(v * k) for v in range(256)]) for ch in im.split()[:3]] + [im.getchannel("A")])

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    arm_expr = f"{ARM_EMPTY} - {(ARM_EMPTY - ARM_FULL) / 100:.3f} * clamp([BATTERY_PERCENT], 0, 100)"

    D = imgs["l_paper"].width
    lx = round(S / 2 - D / 2)
    layers = "".join(f'<PartImage x="0" y="0" width="{D}" height="{D}" tintColor="{cfg(i)}"><Image resource="{r}"/></PartImage>'
                     for i, r in enumerate(("l_paper", "l_ink", "l_lite")))
    label = (f'<Group name="label" x="{lx}" y="{lx}" width="{D}" height="{D}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}{layers}</Group>')

    AD = imgs["arm"].width
    px, py = _pivot(S)
    tr = f'<Transform target="angle" value="{xml_escape(arm_expr.replace(str(ARM_EMPTY), str(ARM_EMPTY - 180), 1))}"/>'
    arm = part_image("arm", px - AD / 2, py - AD / 2, AD, AD, inner=tr)
    arm_sh = part_image("arm", px - AD / 2 + round(6 * s), py - AD / 2 + round(9 * s), AD, AD, inner=tr, alpha=120)
    arm_sh = arm_sh.replace("<PartImage ", '<PartImage tintColor="#ff000000" ', 1)

    def accent(res, expr):
        return rotating(res, S, expr).replace("<PartImage ", f'<PartImage tintColor="{cfg(4)}" ', 1)

    date = text(S / 2 - 50 * s, S / 2 + 18 * s, 100 * s, 30 * s, "%s %d", ["[DAY_OF_WEEK_S]", "[DAY]"],
                size=round(19 * s), color="#ffffff", weight="SEMI_BOLD")
    date = date.replace('color="#ffffffff"', f'color="{cfg(3)}"')

    # always-on label: the same three print layers, not turning, under the veil
    still = f'<Group name="nlabel" x="{lx}" y="{lx}" width="{D}" height="{D}">{layers}{part_image("nveil", 0, 0, D, D)}</Group>'
    night_date = date.replace(f'color="{cfg(3)}"', 'color="#ffcfc6b4"')
    night_marks = full_image("marks", S).replace("<PartImage ", '<PartImage tintColor="#ff86867f" ', 1)

    def night_accent(res, expr):
        return accent(res, expr).replace('alpha="255"', 'alpha="190"', 1)

    configs, strings = theme_config(THEMES, label="Label")
    scene = "\n    ".join([
        group("active", S, [
            full_image("deck", S),
            full_image("record", S),
            full_image("marks", S),
            label,
            full_image("shade", S),
            date,
            full_image("base", S),
            arm_sh,
            arm,
            full_image("armcap", S),
            shadow_part("hour_sh", S, hour_expr, 3, 5),
            rotating("hour", S, hour_expr),
            accent("hour_ac", hour_expr),
            shadow_part("minute_sh", S, min_expr, 5, 8),
            rotating("minute", S, min_expr),
            accent("minute_ac", min_expr),
            full_image("spindle", S),
        ], "active"),
        group("ambient", S, [
            full_image("nrecord", S),
            night_marks,
            still,
            night_date,
            rotating("hour_aod", S, hour_expr),
            night_accent("hour_ac", hour_expr),
            rotating("minute_aod", S, min_expr),
            night_accent("minute_ac", min_expr),
            full_image("ncap", S),
        ], "ambient"),
    ])
    spec = {"images": imgs, "scene": scene, "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("vinyl", S, "10:08:32", spec=spec).convert("RGB")
    return spec
