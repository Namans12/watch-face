"""Void: the most minimal watch there is. A deep matte-black dial with no indices and no minute track, a single
hairline chapter ring, a soft matte bezel, two flat rectangular hands (the coloured part starts a little way
out from a short dark stem) and a thin dark seconds needle with a coloured tip and a looped counterweight.

Two colourways (drawn from scratch from owner-supplied product photos, no pixels reused):
  Amber : matte black dial, dark matte bezel, flat amber batons.
  Steel : glossy black dial with a soft diagonal reflection, polished silver bezel, silver hands.
Greyscale artwork is tinted live by the colour option, so switching is instant."""
from faces.lib import *
from faces.lib import _col

NAME = "Void"
CLOCK = "ANALOG"

# Colour slots (cfg(i)):
#  0 hand baton / seconds tip   1 bezel tint   2 reflection tint   3 dial   4 hairline ring
#  5 hand stem                  6 seconds needle + counterweight   7 seconds tip   8 hub cap
THEMES = [
    ("Amber", ["#f6ac22", "#303033", "#000000", "#0e0e0e", "#d2d2ce", "#1d1d1f", "#222225", "#f6ac22", "#26262a"]),
    ("Steel", ["#e8ecf2", "#ffffff", "#ffffff", "#07080a", "#aeb6c2", "#e8ecf2", "#d9dee7", "#d9dee7", "#f1f3f7"]),
]

# Measured from the reference photo, as fractions of the hairline-ring radius R
RING_W = 0.034                       # bezel width, fraction of S
MIN_A, MIN_B = 0.141, 0.865          # minute baton: start (end of stem) .. tip
HR_A, HR_B = 0.135, 0.565            # hour baton
HAND_W = 0.0446                      # width of both batons
SEC_TIP0, SEC_TIP1 = 0.69, 0.91      # coloured segment of the seconds needle
SEC_CW = 0.205                       # counterweight loop centre
K = 4                                # supersampling for sprites


def Rh(S):
    """Radius of the hairline chapter ring in px."""
    return S / 2 - S * RING_W - 1


def dial_grey(S):
    """Flat greyscale dial (tinted to near black). A whisper of falloff toward the rim keeps it from looking dead."""
    c = S / 2
    rnd = random.Random(4)

    def f(x, y):
        r = math.hypot(x - c, y - c) / c
        v = 1.0 - 0.10 * max(0.0, (r - 0.80) / 0.20) ** 1.5
        v += (rnd.random() - 0.5) * 0.012
        g = 255 * max(0.0, min(1.0, v))
        return (g, g, g)
    return field(S, f, dither=0.0)


def case_ring(S):
    """Greyscale bezel, lit from the upper left: a bevelled inner chamfer, a broad matte face with soft shading, a
    rounded outer edge. Tinted dark it reads as matte black; tinted white it is polished steel."""
    c = S / 2
    ro, ri = c - 0.4, c - S * RING_W
    k = 3
    N = S * k
    rnd = random.Random(11)
    im = Image.new("L", (N, N), 0)
    px = im.load()
    a0 = math.radians(-135)
    for y in range(N):
        yy = (y + 0.5) / k - c
        for x in range(N):
            xx = (x + 0.5) / k - c
            r = math.hypot(xx, yy)
            if r > ro or r < ri - 0.2:
                continue
            a = math.atan2(yy, xx)
            t = (r - ri) / (ro - ri)                      # 0 inner .. 1 outer
            facing = math.cos(a - a0)                     # +1 on the lit (upper left) side
            face = 0.52 + 0.30 * max(0.0, facing) ** 1.3 + 0.10 * max(0.0, -facing) ** 2
            if t < 0.30:                                  # inner chamfer faces the light on the far side
                ch = 0.5 - 0.5 * facing
                v = 0.40 + 0.55 * ch + 0.10 * (1 - t / 0.30)
            elif t > 0.88:                                # rounded outer edge falls away
                e = (t - 0.88) / 0.12
                v = face * (1 - 0.55 * e) + 0.16 * max(0.0, facing) * (1 - e)
            else:
                v = face
            v += (rnd.random() - 0.5) * 0.045             # matte grain
            px[x, y] = int(max(0, min(255, 255 * v)))
    out = im.resize((S, S), Image.LANCZOS)
    a = Image.new("L", (N, N), 0)
    ImageDraw.Draw(a).ellipse([(c - ro) * k, (c - ro) * k, (c + ro) * k, (c + ro) * k], fill=255)
    ImageDraw.Draw(a).ellipse([(c - ri) * k, (c - ri) * k, (c + ri) * k, (c + ri) * k], fill=0)
    a = a.resize((S, S), Image.LANCZOS)
    return Image.merge("RGBA", [out, out, out, a])


def hairline(S):
    """The single thin light chapter ring just inside the bezel (white alpha, a touch brighter on the lit side)."""
    c = S / 2
    r = Rh(S)
    k = 4
    N = S * k
    im = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(im)
    a0 = math.radians(-135)
    seg = 360
    for i in range(seg):
        t0, t1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1.6) / seg
        lit = 0.62 + 0.38 * (0.5 + 0.5 * math.cos(t0 + math.pi / 2 - a0 - math.pi / 2))
        pts = [((c + r * math.cos(t0)) * k, (c + r * math.sin(t0)) * k),
               ((c + r * math.cos(t1)) * k, (c + r * math.sin(t1)) * k)]
        d.line(pts, fill=int(255 * lit), width=int(1.5 * k))
    g = im.resize((S, S), Image.LANCZOS)
    out = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    out.putalpha(g)
    return out


def reflection(S):
    """White alpha window-light on the glossy dial (Steel only): a soft diagonal sheet from the upper left."""
    c = S / 2
    rr = Rh(S)

    def f(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy)
        if r > rr:
            return (0, 0, 0)
        u = (dx * 0.62 + dy * 0.78)
        v = (-dx * 0.78 + dy * 0.62)
        sheet = max(0.0, 1 - abs(u + 0.30 * rr) / (0.62 * rr)) ** 2.2
        fade = max(0.0, 1 - abs(v) / (0.95 * rr)) ** 1.1
        top = max(0.0, 1 - ((dx + 0.35 * rr) ** 2 + (dy + 0.55 * rr) ** 2) ** 0.5 / (0.95 * rr)) ** 1.6
        echo = max(0.0, 1 - abs(u - 0.62 * rr) / (0.12 * rr)) ** 2 * 0.5 * fade
        a = 0.12 * sheet * fade + 0.07 * top + 0.045 * echo
        a *= 1 - 0.7 * max(0.0, (r / rr - 0.85) / 0.15)
        return (255 * a, 255 * a, 255 * a)
    g = field(S, f, dither=0.0).convert("L")
    out = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    out.putalpha(g)
    return out


def _sprite(S, rects, colour=(255, 255, 255)):
    """White (tintable) axis-aligned rectangles on the S x S canvas, pointing at 12 o'clock, drawn at 4x."""
    c = S / 2
    N = S * K
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for (x0, y0, x1, y1) in rects:
        d.rectangle([(c + x0) * K, (c + y0) * K, (c + x1) * K - 1, (c + y1) * K - 1], fill=colour + (255,))
    return im.resize((S, S), Image.LANCZOS)


def baton(S, a, b, w):
    """Flat square-ended baton from radius a to b (px)."""
    return _sprite(S, [(-w / 2, -b, w / 2, -a)])


def stem(S, a, w):
    """Short stem from just behind the hub out to radius a (a little overlap under the baton)."""
    return _sprite(S, [(-w / 2, -a - 0.6, w / 2, 3.0)])


def silhouette(S, b, w):
    return _sprite(S, [(-w / 2, -b, w / 2, 3.0)])


def shadow_of(spr, blur, alpha):
    a = spr.getchannel("A").point(lambda v: v * alpha // 255)
    sh = Image.new("RGBA", spr.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 255), (0, 0), a)
    return sh.filter(ImageFilter.GaussianBlur(blur))


def outline_baton(S, a, b, w):
    """Ambient: just the outline of the baton, hairline."""
    c = S / 2
    N = S * K
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([(c - w / 2) * K, (c - b) * K, (c + w / 2) * K - 1, (c - a) * K - 1], outline=(255, 255, 255, 255), width=int(1.3 * K))
    return im.resize((S, S), Image.LANCZOS)


def hub_img(S):
    """Small matte cap: an outer disc with a soft top-left rim light and a slightly raised inner disc (greyscale)."""
    c = S / 2
    N = 10
    im = Image.new("RGBA", (S * N, S * N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    R = S * 0.0332                                  # cap radius (0.073 R)
    for i in range(24):                              # outer disc: darker toward the lower right
        t = i / 23
        r = R * (1 - 0.05 * t)
        ox, oy = -0.06 * R * t, -0.08 * R * t
        g = int(150 - 40 * t)
        d.ellipse([(c + ox - r) * N, (c + oy - r) * N, (c + ox + r) * N, (c + oy + r) * N], fill=(g, g, g, 255))
    d.ellipse([(c - R * 0.80) * N, (c - R * 0.80) * N, (c + R * 0.80) * N, (c + R * 0.80) * N], fill=(95, 95, 95, 255))
    ri = R * 0.66
    for i in range(18):                              # inner raised disc
        t = i / 17
        r = ri * (1 - 0.6 * t)
        ox, oy = -0.18 * ri * t, -0.22 * ri * t
        g = int(150 + 105 * t ** 0.9)
        d.ellipse([(c + ox - r) * N, (c + oy - r) * N, (c + ox + r) * N, (c + oy + r) * N], fill=(g, g, g, 255))
    return im.resize((S, S), Image.LANCZOS)


def pin_img(S):
    c = S / 2
    N = 10
    im = Image.new("RGBA", (S * N, S * N), (0, 0, 0, 0))
    r = S * 0.0056
    ImageDraw.Draw(im).ellipse([(c - r) * N, (c - r) * N, (c + r) * N, (c + r) * N], fill=(6, 6, 7, 255))
    return im.resize((S, S), Image.LANCZOS)


def second_hand(S, shadow=False):
    """Thin dark needle with a coloured tip and a short looped counterweight, rotated every frame (SECOND_GLIDE)."""
    c = round(S / 2)
    R = Rh(S)
    tip0, tip1 = round(c - R * SEC_TIP0), round(c - R * SEC_TIP1)
    cw = round(c + R * SEC_CW)
    lr = max(4, round(S * 0.0165))
    dx, dy = (1, 3) if shadow else (0, 0)
    if shadow:
        needle = tipc = loop = hole = argb("#000000", 70)
    else:
        needle, tipc, loop, hole = _col(cfg(6)), _col(cfg(7)), _col(cfg(6)), _col(cfg(3))
    parts = [
        f'<Line startX="{c}" startY="{cw - lr}" endX="{c}" endY="{c}"><Stroke color="{needle}" thickness="3.6" cap="BUTT"/></Line>',
        f'<Line startX="{c}" startY="{c}" endX="{c}" endY="{tip0}"><Stroke color="{needle}" thickness="2.2" cap="BUTT"/></Line>',
        f'<Line startX="{c}" startY="{tip0}" endX="{c}" endY="{tip1}"><Stroke color="{tipc}" thickness="2.4" cap="BUTT"/></Line>',
        f'<Ellipse x="{c - lr}" y="{cw - lr}" width="{2 * lr}" height="{2 * lr}"><Fill color="{loop}"/></Ellipse>',
    ]
    if not shadow:
        h = max(2, round(lr * 0.38))
        parts.append(f'<Ellipse x="{c - h}" y="{cw - h}" width="{2 * h}" height="{2 * h}"><Fill color="{hole}"/></Ellipse>')
    return (f'<PartDraw x="{dx}" y="{dy}" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}'
            + "".join(parts) + '</PartDraw>')


def build(S):
    c = S / 2
    R = Rh(S)
    HW = S * 0 + round(R * HAND_W * 2) / 2            # baton width in px (whole pixels)
    imgs = {"dial": dial_grey(S), "ring": case_ring(S), "refl": reflection(S), "hair": hairline(S),
            "hub": hub_img(S), "pin": pin_img(S)}
    imgs["hour_stem"] = stem(S, R * HR_A, HW)
    imgs["hour_baton"] = baton(S, R * HR_A, R * HR_B, HW)
    imgs["minute_stem"] = stem(S, R * MIN_A, HW)
    imgs["minute_baton"] = baton(S, R * MIN_A, R * MIN_B, HW)
    imgs["hour_sh"] = shadow_of(silhouette(S, R * HR_B, HW), 2.6, 120)
    imgs["minute_sh"] = shadow_of(silhouette(S, R * MIN_B, HW), 2.6, 120)
    imgs["hour_aod"] = outline_baton(S, R * HR_A, R * HR_B, HW)
    imgs["minute_aod"] = outline_baton(S, R * MIN_A, R * MIN_B, HW)

    hour_expr = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_expr = "([MINUTE] + [SECOND] / 60) * 6"
    hour_amb = "([HOUR_0_11] + [MINUTE] / 60) * 30"
    min_amb = "[MINUTE] * 6"
    configs, strings = theme_config(THEMES, label="Case & hands")

    def tinted_(xml, i):
        return xml.replace("<PartImage ", f'<PartImage tintColor="{cfg(i)}" ', 1)

    ang = lambda e: f'<Transform target="angle" value="{xml_escape(e)}"/>'
    scene = "\n    ".join([
        group("active", S, [
            tinted_(full_image("dial", S), 3),
            tinted_(full_image("refl", S), 2),
            tinted_(full_image("hair", S), 4),
            tinted_(full_image("ring", S), 1),
            part_image("hour_sh", 2, 3, S, S, inner=ang(hour_expr)),
            part_image("minute_sh", 2, 3, S, S, inner=ang(min_expr)),
            tinted_(rotating("hour_stem", S, hour_expr), 5),
            tinted_(rotating("hour_baton", S, hour_expr), 0),
            tinted_(rotating("minute_stem", S, min_expr), 5),
            tinted_(rotating("minute_baton", S, min_expr), 0),
            second_hand(S, shadow=True),
            second_hand(S),
            tinted_(full_image("hub", S), 8),
            full_image("pin", S),
        ], "active"),
        group("ambient", S, [
            part_image("hair", 0, 0, S, S, alpha=110),
            tinted_(rotating("hour_aod", S, hour_amb), 0),
            tinted_(rotating("minute_aod", S, min_amb), 0),
        ], "ambient"),
    ])

    # picker preview (Amber, 10:10:35)
    def mul(im, rgb):
        ch = im.convert("RGBA").split()
        return Image.merge("RGBA", [ch[i].point(lambda v, m=rgb[i]: v * m // 255) for i in range(3)] + [ch[3]])
    cols = [hexrgb(h) for h in THEMES[0][1]]
    prev = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    prev.alpha_composite(mul(imgs["dial"], cols[3]))
    prev.alpha_composite(mul(imgs["hair"], cols[4]))
    prev.alpha_composite(mul(imgs["ring"], cols[1]))
    for key, a in (("hour", (10 + 10 / 60) * 30), ("minute", (10 + 35 / 60) * 6)):
        prev.alpha_composite(imgs[key + "_sh"].rotate(-a, resample=Image.BICUBIC, center=(c, c)), (2, 3))
        prev.alpha_composite(mul(imgs[key + "_stem"], cols[5]).rotate(-a, resample=Image.BICUBIC, center=(c, c)))
        prev.alpha_composite(mul(imgs[key + "_baton"], cols[0]).rotate(-a, resample=Image.BICUBIC, center=(c, c)))
    prev.alpha_composite(mul(imgs["hub"], cols[8]))
    prev.alpha_composite(imgs["pin"])
    prev = circle_clip(prev)
    return {"images": imgs, "scene": scene, "preview": prev.convert("RGB"), "configs": configs, "strings": strings}
