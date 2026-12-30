"""Cassette: a mixtape filling the dial. The time is printed large on the label, the date is
hand-lettered on the A side line, both reels turn once a minute and the tape itself is the
battery gauge: wound full on the left at 100%, moving across to the right as it drains."""
import math
import random

from faces.lib import *

NAME = "Cassette"
CLOCK = "DIGITAL"

THEMES = [  # shell, three label stripes (far to near)
    ("Sunset", ["#8e3f30", "#f2b447", "#e5763a", "#b83f3c"]),
    ("Mint", ["#5f9886", "#f0c05a", "#e8735c", "#2f7d78"]),
    ("Smoke", ["#4a4d57", "#b9bec6", "#6f8798", "#b25a50"]),
]
INK, PAPER = "#33211f", "#f3e8cf"
# fractions of S
HUB_X, HUB_Y = (0.335, 0.665), 0.578
WIN = (0.195, 0.487, 0.805, 0.669)
R_MIN, R_MAX = 0.064, 0.128
STEPS = 12


class Art:
    """A supersampled layer with coordinates in fractions of the watch size."""

    def __init__(self, S, k=3):
        self.S, self.k, self.u = S, k, S * k
        self.im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def box(self, b):
        return [v * self.u for v in b]

    def rr(self, b, r, fill=None, outline=None, width=0):
        self.d.rounded_rectangle(self.box(b), radius=r * self.u, fill=fill, outline=outline, width=max(1, round(width * self.u)))

    def el(self, x, y, r, fill=None, outline=None, width=0):
        self.d.ellipse(self.box((x - r, y - r, x + r, y + r)), fill=fill, outline=outline, width=max(1, round(width * self.u)))

    def poly(self, pts, fill):
        self.d.polygon([(x * self.u, y * self.u) for x, y in pts], fill=fill)

    def line(self, pts, fill, width):
        self.d.line([(x * self.u, y * self.u) for x, y in pts], fill=fill, width=max(1, round(width * self.u)), joint="curve")

    def mask(self, b, r):
        m = Image.new("L", self.im.size, 0)
        ImageDraw.Draw(m).rounded_rectangle(self.box(b), radius=r * self.u, fill=255)
        return m

    def out(self):
        return down(self.im, self.S)


def speckle(size, seed, amp):
    rnd = random.Random(seed)
    return Image.frombytes("L", size, rnd.randbytes(size[0] * size[1])).point(lambda v: 128 + (v - 128) * amp // 128)


def grained(im, seed, amp):
    a = im.getchannel("A")
    g = speckle(im.size, seed, amp)
    out = ImageChops.add(im.convert("RGB"), Image.merge("RGB", [g] * 3), 1, -128).convert("RGBA")
    out.putalpha(a)
    return out


def bevel(mask, off, blur, light=150, dark=150):
    """Lit upper-left edge and shaded lower-right edge inside an L mask."""
    hi = ImageChops.subtract(mask, ImageChops.offset(mask, off, off)).filter(ImageFilter.GaussianBlur(blur))
    lo = ImageChops.subtract(mask, ImageChops.offset(mask, -off, -off)).filter(ImageFilter.GaussianBlur(blur))
    out = tint(ImageChops.multiply(lo, mask).point(lambda v: v * dark // 255), (0, 0, 0))
    out.alpha_composite(tint(ImageChops.multiply(hi, mask).point(lambda v: v * light // 255), (255, 255, 255)))
    return out


def drop_shadow(mask, dx, dy, blur, strength):
    m = ImageChops.offset(mask, dx, dy).filter(ImageFilter.GaussianBlur(blur))
    return tint(m.point(lambda v: int(v * strength)), (0, 0, 0))


SHELL = (0.004, 0.075, 0.996, 0.925)
LABEL = (0.112, 0.155, 0.888, 0.712)


def shell_art(S):
    """The moulded shell in greyscale (tinted live by the colourway)."""
    a = Art(S)
    u = a.u
    m = a.mask(SHELL, 0.075)
    body = vgrad(u, u, int(u * 0.07), int(u * 0.93), "#f4f4f4", "#b4b4b4").convert("RGBA")
    body = grained(body, 2, 10)
    body.putalpha(m)
    a.im.alpha_composite(body)
    a.im.alpha_composite(bevel(m, 8, 3, 210, 170))
    a.d = ImageDraw.Draw(a.im)
    # raised lower deck with the head openings
    deck = [(0.215, 0.925), (0.265, 0.742), (0.735, 0.742), (0.785, 0.925)]
    dm = Image.new("L", a.im.size, 0)
    ImageDraw.Draw(dm).polygon([(x * u, y * u) for x, y in deck], fill=255)
    a.im.alpha_composite(drop_shadow(dm, 7, 9, 8, 0.4))
    top = vgrad(u, u, int(u * 0.74), int(u * 0.93), "#e6e6e6", "#a8a8a8").convert("RGBA")
    top.putalpha(dm)
    a.im.alpha_composite(top)
    a.im.alpha_composite(bevel(dm, 5, 1.5, 190, 140))
    a.d = ImageDraw.Draw(a.im)
    for x, r in ((0.335, 0.021), (0.665, 0.021), (0.415, 0.014), (0.585, 0.014)):
        y = 0.86 if r > 0.02 else 0.875
        a.el(x + 0.002, y + 0.003, r, fill=(255, 255, 255, 150))
        a.el(x, y, r, fill=(34, 34, 34, 255))
    # grip ridges at the sides
    for i in range(7):
        y = 0.38 + i * 0.033
        for x0, x1 in ((0.028, 0.082), (0.918, 0.972)):
            a.rr((x0, y, x1, y + 0.012), 0.006, fill=(70, 70, 70, 150))
            a.rr((x0, y + 0.011, x1, y + 0.017), 0.003, fill=(255, 255, 255, 130))
    # moulded groove around the label
    a.rr((LABEL[0] - 0.014, LABEL[1] - 0.014, LABEL[2] + 0.014, LABEL[3] + 0.014), 0.045, outline=(60, 60, 60, 170), width=0.006)
    return a.out()


def screw(a, x, y, r, turn):
    a.el(x + 0.003, y + 0.005, r * 1.35, fill=(0, 0, 0, 80))
    a.el(x, y, r * 1.35, fill=(28, 20, 20, 150))
    a.el(x, y, r, fill=(148, 144, 140, 255))
    a.el(x - r * 0.12, y - r * 0.14, r * 0.82, fill=(214, 210, 202, 255))
    for ang in (turn, turn + 90):
        dx, dy = math.cos(math.radians(ang)) * r * 0.66, math.sin(math.radians(ang)) * r * 0.66
        a.line([(x - dx, y - dy), (x + dx, y + dy)], (66, 58, 54, 255), r * 0.24)


def stripes_art(S, idx):
    """One of the three label stripes, greyscale."""
    a = Art(S)
    y0, h = 0.470 + idx * 0.066, 0.060 if idx < 2 else 0.078
    a.d.rectangle(a.box((LABEL[0], y0, LABEL[2], y0 + h)), fill=(255, 255, 255, 255))
    im = grained(a.im, 30 + idx, 14)
    im.putalpha(ImageChops.multiply(im.getchannel("A"), a.mask(LABEL, 0.034)))
    return down(im, S)


def label_art(S):
    a = Art(S)
    u = a.u
    m = a.mask(LABEL, 0.034)
    a.im.alpha_composite(drop_shadow(m, 5, 7, 6, 0.45))
    paper = vgrad(u, u, int(u * 0.15), int(u * 0.71), "#f8efd9", "#eadcbc").convert("RGBA")
    paper = grained(paper, 8, 11)
    paper.putalpha(m)
    a.im.alpha_composite(paper)
    a.d = ImageDraw.Draw(a.im)
    ink = hexrgb(INK)
    # the A side badge and ruled writing line
    a.rr((0.224, 0.182, 0.292, 0.25), 0.012, fill=ink + (255,))
    f = font("Outfit", u * 0.052, wght=800)
    a.d.text((0.258 * u, 0.216 * u), "A", font=f, fill=hexrgb(PAPER), anchor="mm")
    a.line([(0.31, 0.249), (0.785, 0.249)], ink + (120,), 0.003)
    # hairlines framing the time
    a.line([(0.15, 0.459), (0.85, 0.459)], ink + (90,), 0.003)
    return a.out()


def window_art(S):
    """Recess behind the reels, its frame and the glass."""
    a = Art(S)
    u = a.u
    x0, y0, x1, y1 = WIN
    outer = (x0 - 0.016, y0 - 0.004, x1 + 0.016, y1 + 0.012)
    om = a.mask(outer, 0.094)
    a.im.alpha_composite(drop_shadow(om, 4, 6, 5, 0.4))
    a.d = ImageDraw.Draw(a.im)
    a.rr(outer, 0.094, fill=(238, 226, 200, 255))
    a.im.alpha_composite(bevel(om, 5, 1.5, 200, 110))
    a.d = ImageDraw.Draw(a.im)
    a.rr(WIN, 0.084, fill=(42, 30, 32, 255))
    frame_im = a.out()

    g = Art(S)
    m = g.mask(WIN, 0.084)
    inner = ImageChops.subtract(m, ImageChops.offset(m, 7, 10)).filter(ImageFilter.GaussianBlur(7))
    g.im.alpha_composite(tint(ImageChops.multiply(inner, m).point(lambda v: v * 190 // 255), (0, 0, 0)))
    gloss = Image.new("L", g.im.size, 0)
    d = ImageDraw.Draw(gloss)
    d.polygon([(x * u, y * u) for x, y in ((0.27, y0), (0.35, y0), (0.25, y1), (0.17, y1))], fill=38)
    d.polygon([(x * u, y * u) for x, y in ((0.375, y0), (0.4, y0), (0.3, y1), (0.275, y1))], fill=26)
    g.im.alpha_composite(tint(ImageChops.multiply(gloss, m), (255, 255, 255)))
    g.d = ImageDraw.Draw(g.im)
    # tape counter ticks between the reels
    for i in range(7):
        x = 0.47 + i * 0.01
        g.line([(x, 0.497), (x, 0.497 + (0.016 if i % 3 == 0 else 0.01))], (240, 228, 200, 190), 0.0028)
    g.rr(WIN, 0.084, outline=(20, 12, 14, 220), width=0.004)
    return frame_im, g.out()


def pack_ring(S, cx, r0, r1, seed):
    """An annulus of wound tape, cropped to the window. Returns (sprite, x, y)."""
    k = 4
    pad = int(r1 * S) + 3
    ox, oy = round(cx * S) - pad, round(HUB_Y * S) - pad
    n = pad * 2
    cxp, cyp = (cx * S - ox) * k, (HUB_Y * S - oy) * k
    im = Image.new("RGBA", (n * k, n * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)

    def circle(r, **kw):
        d.ellipse([cxp - r * k, cyp - r * k, cxp + r * k, cyp + r * k], **kw)
    circle(r1 * S, fill=(104, 62, 46, 255))
    r = r0 * S
    while r < r1 * S:
        s = rnd.randint(-16, 20)
        circle(r, outline=(104 + s, 62 + s * 2 // 3, 46 + s // 2, 255), width=k)
        r += 1.3
    circle(r1 * S, outline=(160, 108, 80, 255), width=k)
    if r0:
        circle(r0 * S, fill=(0, 0, 0, 0))
    m = Image.new("L", im.size, 0)
    x0, y0, x1, y1 = WIN
    ImageDraw.Draw(m).rounded_rectangle([(x0 * S - ox) * k, (y0 * S - oy) * k, (x1 * S - ox) * k, (y1 * S - oy) * k],
                                        radius=0.084 * S * k, fill=255)
    im.putalpha(ImageChops.multiply(im.getchannel("A"), m))
    return im.resize((n, n), Image.LANCZOS), ox, oy


def hub_art(S):
    """The white toothed spindle, turning."""
    n = int(S * 0.13)
    n += n % 2
    k = 5
    im = Image.new("RGBA", (n * k, n * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = n * k / 2
    R = S * 0.058 * k

    def circle(r, fill):
        d.ellipse([c - r, c - r, c + r, c + r], fill=fill)
    circle(R, (236, 230, 216, 255))
    circle(R * 0.94, (250, 246, 234, 255))
    circle(R * 0.64, (40, 28, 30, 255))
    for i in range(6):
        a = i * 60
        pts = [polar(c, c, R * 0.68, a - 11), polar(c, c, R * 0.34, a - 13), polar(c, c, R * 0.34, a + 13), polar(c, c, R * 0.68, a + 11)]
        d.polygon(pts, fill=(240, 234, 220, 255))
    # one red index mark makes the turning easy to see
    x, y = polar(c, c, R * 0.8, 0)
    r = R * 0.09
    d.ellipse([x - r, y - r, x + r, y + r], fill=(184, 63, 60, 255))
    return im.resize((n, n), Image.LANCZOS)


def rr_inside(S, b, r, x, y):
    """Distance from (x, y) in px to the edge of the rounded rectangle b (fractions of S), positive inside."""
    x0, y0, x1, y1 = [v * S for v in b]
    r *= S
    qx = abs(x - (x0 + x1) / 2) - ((x1 - x0) / 2 - r)
    qy = abs(y - (y0 + y1) / 2) - ((y1 - y0) / 2 - r)
    return r - math.hypot(max(qx, 0), max(qy, 0)) - min(max(qx, qy), 0)


def night_art(S):
    """Always-on: the same tape in a dark room. Returns (shell light, grey, tinted live by the colourway;
    label, window frame and badge). One lamp at the upper left; everything else falls to black."""
    lx, ly = 0.40 * S, 0.10 * S

    def lamp(x, y, reach):
        return math.exp(-(math.hypot(x - lx, y - ly) / (reach * S)) ** 2)

    def shell(x, y):
        d = rr_inside(S, SHELL, 0.075, x, y)
        v = 0.0
        if d > 0:
            v = max(0.0, 180 * math.exp(-d / 5.5) * lamp(x, y, 0.64) - 8)
        return (v, v, v)

    win = (WIN[0] - 0.016, WIN[1] - 0.004, WIN[2] + 0.016, WIN[3] + 0.012)

    def label(x, y):
        v = 0.0
        d = rr_inside(S, LABEL, 0.034, x, y)
        if d > 0:        # the paper's edge catching the light, a breath of its tooth inside
            v = 66 * math.exp(-d / 3.2) * lamp(x, y, 0.66) + 17 * math.exp(-d / 18) * lamp(x, y, 0.48)
        col = (v, v * 0.93, v * 0.79)
        o = rr_inside(S, win, 0.094, x, y)
        if o > -1:       # the moulded window frame, a real bevel; the recess behind it is black
            i = rr_inside(S, WIN, 0.084, x, y)
            t = min(1.0, max(0.0, o + 1))
            w = 0.0
            if i <= 1:
                lit = 0.5 - 0.5 * ((x / S - 0.5) / 0.32 * 0.6 + (y / S - HUB_Y) / 0.10 * 0.4)
                w = 8 + 60 * min(1.0, max(0.0, lit)) ** 2
                w *= min(1.0, max(0.0, 1 - i))
            col = tuple(a * (1 - t) + b * t for a, b in zip(col, (w, w * 0.93, w * 0.80)))
        return tuple(max(0.0, c - 4) for c in col)

    base = field(S, label, dither=0.8, seed=21).convert("RGBA")
    cut = Art(S)          # opaque only over the label and the window, so the shell's light stays
    cut.rr(LABEL, 0.034, fill=(0, 0, 0, 255))
    cut.rr(win, 0.094, fill=(0, 0, 0, 255))
    base.putalpha(cut.out().getchannel("A"))
    a = Art(S)
    a.rr((0.224, 0.182, 0.292, 0.25), 0.012, fill=(70, 62, 52, 255))
    a.d.text((0.258 * a.u, 0.216 * a.u), "A", font=font("Outfit", a.u * 0.052, wght=800), fill=(14, 9, 8, 255), anchor="mm")
    base.alpha_composite(a.out())
    return field(S, shell, dither=0.8, seed=22).convert("RGBA"), base


def glyph_font(name, chars, fnt, colour, hand=False, seed=1):
    """Tight bitmap font; `hand` leans and jitters each letter like a felt-tip label."""
    rnd = random.Random(seed)
    asc, desc = fnt.getmetrics()
    h = (asc + desc) // 3 + 4
    imgs, rows = {}, []
    for ch in chars:
        w = max(1, round(fnt.getlength(ch) / 3)) + (1 if hand else 2)
        big = Image.new("L", (w * 3 + 36, h * 3), 0)
        ImageDraw.Draw(big).text((18, 6), ch, font=fnt, fill=255)
        if hand:
            big = big.transform(big.size, Image.AFFINE, (1, 0.17, -0.17 * asc * 0.7, 0, 1, 0), Image.BICUBIC)
            big = big.rotate(rnd.uniform(-3.5, 3.5), Image.BICUBIC, translate=(0, rnd.uniform(-3, 3)))
        # keep the lean from being clipped: the box grows equally on both sides
        extra = 6 if hand else 0
        m = big.crop((18 - extra * 3, 0, 18 + (w + extra) * 3, h * 3)).resize((w + 2 * extra, h), Image.LANCZOS)
        if hand:
            m = m.crop((extra - 1, 0, extra + w + 1, h))
        key = f"{name}_{ord(ch):x}"
        imgs[key] = tint(m, hexrgb(colour))
        rows.append(f'<Character name="{ch}" resource="{key}" width="{m.width}" height="{h}"/>')
    return imgs, f'<BitmapFont name="{name}">' + "".join(rows) + "</BitmapFont>", h


def build(S):
    imgs = {}
    bg = linear(S, [(0, "#2a201d"), (1, "#0d0908")], angle_deg=160, dither=1.4).convert("RGBA")
    sm = Art(S)
    bg.alpha_composite(down(drop_shadow(sm.mask(SHELL, 0.075), 10, 16, 14, 0.8), S))
    imgs["desk"] = bg.convert("RGB")
    imgs["shell"] = shell_art(S)
    for i in range(3):
        imgs[f"stripe{i}"] = stripes_art(S, i)
    lab = label_art(S)
    frame_im, glass = window_art(S)
    imgs["label"], imgs["window"], imgs["glass"] = lab, frame_im, glass
    top = Art(S)
    for x, y, t in ((0.262, 0.11, 20), (0.738, 0.11, 68), (0.162, 0.838, 51), (0.838, 0.838, 8)):
        screw(top, x, y, 0.021, t)
    screw(top, 0.5, 0.897, 0.017, 33)
    imgs["screws"] = top.out()
    imgs["hub"] = hub_art(S)

    # tape packs: a fixed core plus 12 rings on each reel
    packs = []  # (name, x, y, condition or None)
    dr = (R_MAX - R_MIN) / STEPS
    for side, cx in zip("lr", HUB_X):
        im, x, y = pack_ring(S, cx, 0, R_MIN, 3)
        imgs[f"core_{side}"] = im
        packs.append((f"core_{side}", x, y, None))
        for i in range(STEPS):
            r0, r1 = R_MIN + dr * i, R_MIN + dr * (i + 1)
            im, x, y = pack_ring(S, cx, r0 - 1.2 / S, r1, 40 + i)
            imgs[f"ring_{side}{i}"] = im
            level = (i + 0.5) * 100 / STEPS
            cond = f"[BATTERY_PERCENT] > {level:.1f}" if side == "l" else f"(100 - [BATTERY_PERCENT]) > {level:.1f}"
            packs.append((f"ring_{side}{i}", x, y, cond))

    def pack_xml():
        out = []
        for name, x, y, cond in packs:
            im = imgs[name]
            inner = f'<Transform target="alpha" value="{xml_escape(cond + " ? 255 : 0")}"/>' if cond else ""
            out.append(part_image(name, x, y, im.width, im.height, inner=inner))
        return out

    def hub_xml():
        n = imgs["hub"].width
        return [part_image("hub", round(cx * S) - n // 2, round(HUB_Y * S) - n // 2, n, n, inner=SECOND_GLIDE) for cx in HUB_X]

    # lettering
    big = font("Outfit", S * 0.232 * 3, wght=750)
    tg, tx, th = glyph_font("ct", "0123456789:", big, INK)
    hand = font("Fraunces", S * 0.064 * 3, wght=500, soft=100, opsz=20)
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 "
    hg, hx, hh = glyph_font("ch", chars, hand, "#2b3f7a", hand=True)
    imgs.update(tg)
    imgs.update(hg)

    def ink_mid(fnt):
        _, t, _, b = fnt.getbbox("0123456789")
        return 2 + (t + b) / 6  # centre of the numerals inside the glyph box

    ty = round(S * 0.357 - ink_mid(big))
    dy = round(S * 0.215 - ink_mid(hand))
    date = ("%s %s %s", ["[DAY_OF_WEEK_S]", "[DAY]", "[MONTH_S]"])
    date_x, date_w = round(S * 0.3), round(S * 0.49)

    themes, strings = theme_config(THEMES)

    def tinted(res, i):
        return (f'<PartImage x="0" y="0" width="{S}" height="{S}" tintColor="{cfg(i)}">'
                f'<Image resource="{res}"/></PartImage>')

    pct_y = round(S * 0.797 - 16)
    pct = lambda dx, dyy, col, al: text(dx, pct_y + dyy, S, 32, "%s%%", ["[BATTERY_PERCENT]"], size=20, color=col, weight="BOLD", alpha=al)

    # always-on: the same tape with the lights turned down
    imgs["nshell"], imgs["nlabel"] = night_art(S)
    ng = Image.new("L", (S, S), 0)          # stripes: full colour beside the window, fading into the dark at the right
    ng.putdata([round(32 - 20 * min(1.0, max(0.0, (x / S - 0.12) / 0.62))) for y in range(S) for x in range(S)])
    hole = Art(S)
    hole.rr((WIN[0] - 0.016, WIN[1] - 0.004, WIN[2] + 0.016, WIN[3] + 0.012), 0.094, fill=(0, 0, 0, 255))
    keep = hole.out().getchannel("A").point(lambda v: 255 - v)
    for i in range(3):
        st = imgs[f"stripe{i}"]
        n = ImageChops.multiply(st.convert("RGB"), Image.merge("RGB", [ng] * 3)).convert("RGBA")
        n.putalpha(ImageChops.multiply(st.getchannel("A"), keep))
        imgs[f"nstripe{i}"] = n
    top2 = Art(S)
    screw(top2, 0.262, 0.11, 0.021, 20)
    screw(top2, 0.738, 0.11, 0.021, 68)
    imgs["nscrews"] = top2.out()
    ag, ax, _ = glyph_font("ca", "0123456789:", big, "#cdbf9d")
    imgs.update(ag)

    def dimmed(xml, tint_):
        return xml.replace("<PartImage ", f'<PartImage tintColor="{tint_}" ', 1)

    n = imgs["hub"].width
    # the spindles as whole parts under the lamp: bright on the upper left, sinking to the lower right
    fall = linear(n, [(0, "#726e66"), (0.38, "#2a2825"), (1, "#0e0d0c")], angle_deg=135, dither=0.8, seed=23).convert("RGB")
    hub = ImageChops.multiply(imgs["hub"].convert("RGB"), fall).convert("RGBA")
    hub.putalpha(imgs["hub"].getchannel("A"))
    imgs["nhub"] = hub
    night_hubs = [part_image("nhub", round(cx * S) - n // 2, round(HUB_Y * S) - n // 2, n, n) for cx in HUB_X]
    def tinted_grey(res):
        return dimmed(full_image(res, S), "#ff5c5a56")

    night_packs = [dimmed(p, "#ff303030") for p in pack_xml()]
    qg, qx, _ = glyph_font("cg", chars, hand, "#8c9ccc", hand=True)
    imgs.update(qg)

    scene = "\n    ".join([
        group("active", S, [
            full_image("desk", S),
            tinted("shell", 0),
            full_image("label", S),
            tinted("stripe0", 1), tinted("stripe1", 2), tinted("stripe2", 3),
            full_image("window", S),
            *pack_xml(),
            full_image("glass", S),
            *hub_xml(),
            full_image("screws", S),
            time_text("h:mm", 0, ty, S, th, "ct", th),
            text(date_x, dy, date_w, hh, *date, size=hh, color="#ffffff", family="ch", bitmap=True),
            pct(1, 2, "#000000", 150), pct(0, 0, "#fff0d6", 255),
        ], "active"),
        group("ambient", S, [
            tinted("nshell", 0),
            full_image("nlabel", S),
            tinted("nstripe0", 1), tinted("nstripe1", 2), tinted("nstripe2", 3),
            *night_packs,
            *night_hubs,
            tinted_grey("nscrews"),
            time_text("h:mm", 0, ty, S, th, "ca", th),
            text(date_x, dy, date_w, hh, *date, size=hh, color="#ffffff", family="cg", bitmap=True),
        ], "ambient"),
    ])

    # picker thumbnail: the Sunset tape at 10:08
    cols = [hexrgb(c) for c in THEMES[0][1]]

    def colour(res, c):
        im = imgs[res]
        return Image.merge("RGBA", [ch.point(lambda v, m=m: v * m // 255) for ch, m in zip(im.split(), c + (255,))])
    pre = imgs["desk"].convert("RGBA")
    pre.alpha_composite(colour("shell", cols[0]))
    pre.alpha_composite(imgs["label"])
    for i in range(3):
        pre.alpha_composite(colour(f"stripe{i}", cols[i + 1]))
    pre.alpha_composite(imgs["window"])
    for name, x, y, cond in packs:
        i = int(name[6:]) if cond else 0
        if not cond or (i + 0.5) * 100 / STEPS < (74 if name[5] == "l" else 26):
            pre.alpha_composite(imgs[name], (x, y))
    pre.alpha_composite(imgs["glass"])
    n = imgs["hub"].width
    for cx in HUB_X:
        pre.alpha_composite(imgs["hub"], (round(cx * S) - n // 2, round(HUB_Y * S) - n // 2))
    pre.alpha_composite(imgs["screws"])
    s = "10:08"
    x = (S - sum(imgs[f"ct_{ord(c):x}"].width for c in s)) // 2
    for c in s:
        gl = imgs[f"ct_{ord(c):x}"]
        pre.alpha_composite(gl, (x, ty))
        x += gl.width
    return {"images": imgs, "scene": scene, "bitmap_fonts": "\n    ".join([tx, hx, ax, qx]), "configs": themes,
            "strings": strings, "preview": pre.convert("RGB")}
