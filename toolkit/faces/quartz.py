"""Quartz: an early-1980s all-metal digital dress watch. A polished bezel and horizontally brushed
case plate hold a dark mineral-glass panel, framed by two coloured pinstripes, around a slim LCD with
fine slanted segments, ghost segments, day and date, seconds and battery. The polished bezel's
highlights turn gently as the wrist tilts. HH:MM sits on the centre line; the running seconds have their
own spot at the top right of the LCD, opposite AM/PM. Always-on is the same watch with the lights turned
down: brushed case catching light from the upper left and solid digits glowing on a dark LCD.
Colourways: Gold, Steel, Black gold (amber backlight).

Every live element is a tinted bitmap switched by an expression (no fonts)."""
import math

import mock_face
from faces.lib import *
from faces.rampart import DAYS, _glow, _sprite, seg_polys, seg_rule

NAME = "Quartz"
CLOCK = "DIGITAL"

# metal, LCD, ink, glass, outer pinstripe, inner pinstripe, engraving, always-on digits, always-on metal
THEMES = [
    ("Gold", ["#e3c27a", "#c0c4a4", "#1b2016", "#17130e", "#d8b466", "#b4492f", "#4c370e", "#e9e2b6", "#e3c27a"]),
    ("Steel", ["#c9ced4", "#b7c2b1", "#131a17", "#0f141b", "#c3cbd4", "#3a7fc0", "#262b32", "#d3ece2", "#c9ced4"]),
    ("Black gold", ["#45423e", "#f0a23a", "#2c1503", "#0c0a08", "#d2a94f", "#8c6524", "#e0bd6c", "#f2a83e", "#a08c5c"]),
]
METAL, LCD_C, INK, GLASS, STRIPE1, STRIPE2, ENGRAVE, NIGHT, NCASE = range(9)

PANEL = (50, 106, 388, 332)  # dark glass, 438 units
LCD = (66, 142, 372, 298)
SLANT = 0.095

# 14-segment capitals for the day names
ALPHA = {
    "S": "a f g1 g2 c d", "U": "f e d c b", "N": "e f h m c b", "M": "e f h j b c", "O": "a b c d e f",
    "T": "a i l", "E": "a f e d g1 g2", "W": "f e k m c b", "D": "a b c d i l", "H": "f e g1 g2 b c",
    "F": "a f e g1", "R": "a b f e g1 g2 m", "I": "a i l d", "A": "a b c e f g1 g2", "P": "a b f e g1 g2",
    "2": "a b g1 g2 e d", "4": "f g1 g2 b c", "B": "a b c d i l g2", "Y": "h j l",
}


def alpha_polys(text, x, y, w, h, t, pitch, slant=SLANT):
    """Slanted 14-segment capitals (438 units)."""
    ht = t / 2

    def stroke(x0, y0, x1, y1, inset=0.7):
        a = math.atan2(y1 - y0, x1 - x0)
        cx, cy = math.cos(a), math.sin(a)
        x0, y0, x1, y1 = x0 + cx * inset, y0 + cy * inset, x1 - cx * inset, y1 - cy * inset
        nx, ny = -cy * ht, cx * ht
        return [(x0, y0), (x0 + cx * ht + nx, y0 + cy * ht + ny), (x1 - cx * ht + nx, y1 - cy * ht + ny),
                (x1, y1), (x1 - cx * ht - nx, y1 - cy * ht - ny), (x0 + cx * ht - nx, y0 + cy * ht - ny)]
    L, R, C, T, M, B = ht, w - ht, w / 2, ht, h / 2, h - ht
    seg = {"a": (L, T, R, T), "b": (R, T, R, M), "c": (R, M, R, B), "d": (L, B, R, B), "e": (L, M, L, B),
           "f": (L, T, L, M), "g1": (L, M, C, M), "g2": (C, M, R, M), "h": (L + 1, T + 1, C, M), "i": (C, T, C, M),
           "j": (R - 1, T + 1, C, M), "k": (L + 1, B - 1, C, M), "l": (C, M, C, B), "m": (R - 1, B - 1, C, M)}
    out = []
    for n, ch in enumerate(text):
        for name in ALPHA[ch].split():
            p = stroke(*seg[name])
            out.append([(x + n * pitch + px + (h / 2 - py) * slant, y + py) for px, py in p])
    return out


# ---------------------------------------------------------------- art helpers

def rrect(S, box, r, k=4):
    """Anti-aliased rounded-rectangle mask; box and r in 438 units."""
    s = S / 438
    m = Image.new("L", (S * k, S * k), 0)
    ImageDraw.Draw(m).rounded_rectangle([v * s * k for v in box], radius=r * s * k, fill=255)
    return m.resize((S, S), Image.LANCZOS)


def grow(box, e):
    return (box[0] - e, box[1] - e, box[2] + e, box[3] + e)


def fade(mask, f):
    return mask.point(lambda v: min(255, int(v * f)))


def edge(mask, dx, dy, soft=0.0):
    """The part of `mask` not covered by itself shifted by (dx, dy): one lit or shaded rim."""
    moved = Image.new("L", mask.size, 0)
    moved.paste(mask, (dx, dy))
    m = ImageChops.subtract(mask, moved)
    return m.filter(ImageFilter.GaussianBlur(soft)) if soft else m


def streaks(S, sigma, length, seed_blur=0.0):
    """Horizontal brushing: noise stretched sideways."""
    n = Image.effect_noise((max(2, S // length), S), sigma).resize((S, S), Image.BICUBIC)
    return n.filter(ImageFilter.GaussianBlur(seed_blur)) if seed_blur else n


def spaced(d, text, cx, cy, size, sp, s, k, fill=255, wght=500, face="Outfit"):
    f = font(face, size * s * k, wght=wght)
    ws = [f.getlength(ch) for ch in text]
    x = cx * s * k - (sum(ws) + sp * s * k * (len(text) - 1)) / 2
    for ch, w in zip(text, ws):
        d.text((x, cy * s * k), ch, font=f, fill=fill, anchor="lm")
        x += w + sp * s * k


def case_art(S):
    s = S / 438
    c = S / 2
    u = lambda v: max(1, round(v * s))

    def ring(r0, r1, k=4):
        m = Image.new("L", (S * k, S * k), 0)
        d = ImageDraw.Draw(m)
        d.ellipse([(c - r1 * s) * k, (c - r1 * s) * k, (c + r1 * s) * k, (c + r1 * s) * k], fill=255)
        if r0:
            d.ellipse([(c - r0 * s) * k, (c - r0 * s) * k, (c + r0 * s) * k, (c + r0 * s) * k], fill=0)
        return m.resize((S, S), Image.LANCZOS)

    # brushed case plate (greyscale, tinted live)
    g = linear(S, [(0, "#c4c4c4"), (0.22, "#f4f4f4"), (0.4, "#b4b4b4"), (0.68, "#dadada"), (0.86, "#f0f0f0"), (1, "#a0a0a0")],
               168).convert("L")
    g = ImageChops.add(g, streaks(S, 17, 38), 1.0, -128)
    g = ImageChops.add(g, streaks(S, 8, 9), 1.0, -128)
    plate = tint(ring(0, 204), g.convert("RGB"))

    # polished bezel
    gb = conic(S, [(0, "#d8d8d8"), (0.08, "#6a6a6a"), (0.2, "#c8c8c8"), (0.3, "#7a7a7a"), (0.42, "#eeeeee"), (0.55, "#666666"),
                   (0.68, "#d2d2d2"), (0.8, "#8a8a8a"), (0.875, "#ffffff"), (0.95, "#a8a8a8"), (1, "#d8d8d8")], dither=1.0).convert("L")
    bez = tint(ring(203, 219.5), gb.convert("RGB"))

    # its glints: rotate with wrist tilt
    k = 3
    lay = Image.new("L", (S * k, S * k), 0)
    d = ImageDraw.Draw(lay)
    for a, span, al, r in ((315, 26, 225, 213.5), (135, 20, 120, 213.5), (315, 44, 90, 207), (52, 9, 130, 214)):
        rr = r * s * k
        d.arc([c * k - rr, c * k - rr, c * k + rr, c * k + rr], a - 90 - span / 2, a - 90 + span / 2, fill=al, width=round(2.6 * s * k))
    glint = tint(lay.resize((S, S), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.1 * s)), (255, 255, 255))

    # hardware shading: bezel step, bevels, grooves (untinted black and white)
    hw = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    inner = ring(0, 204)
    hw.alpha_composite(tint(fade(edge(inner, u(2), u(3), 1.6 * s), 0.8), (0, 0, 0)))
    hw.alpha_composite(tint(fade(edge(inner, -u(2), -u(2), 0.6 * s), 0.55), (255, 255, 255)))
    hw.alpha_composite(tint(fade(ring(203, 205.2), 0.6), (0, 0, 0)))
    hw.alpha_composite(tint(fade(ring(217.6, 219.5), 0.55), (0, 0, 0)))
    hw.alpha_composite(tint(fade(ring(196.2, 197.4), 0.32), (0, 0, 0)))
    hw.alpha_composite(tint(fade(ring(197.4, 198.4), 0.42), (255, 255, 255)))
    dark, light = Image.new("L", (S * 4, S * 4), 0), Image.new("L", (S * 4, S * 4), 0)
    dd, dl = ImageDraw.Draw(dark), ImageDraw.Draw(light)
    q = s * 4
    for y, half, n in ((66, 1, 0), (370, 1, 0)):
        for i in (-1, 0, 1):  # three fine milled lines each side of the engraved words
            yy = y + i * 6
            for x0, x1 in ((110, 141), (297, 328)) if y < 219 else ((100, 148), (290, 338)):
                dd.rectangle([x0 * q, yy * q, x1 * q, (yy + 1.4) * q], fill=150)
                dl.rectangle([x0 * q, (yy + 1.4) * q, x1 * q, (yy + 2.6) * q], fill=150)
    hw.alpha_composite(tint(dark.resize((S, S), Image.LANCZOS), (0, 0, 0)))
    hw.alpha_composite(tint(light.resize((S, S), Image.LANCZOS), (255, 255, 255)))
    # the glass panel sits in a milled, polished well
    well = rrect(S, grow(PANEL, 7), 36)
    cast = Image.new("L", (S, S), 0)
    cast.paste(well, (u(2), u(4)))
    hw.alpha_composite(tint(fade(ImageChops.subtract(cast.filter(ImageFilter.GaussianBlur(3 * s)), well), 0.55), (0, 0, 0)))
    lip = ImageChops.subtract(well, rrect(S, PANEL, 30))
    hw.alpha_composite(tint(fade(edge(well, u(2), u(2)), 0.85), (255, 255, 255)))
    hw.alpha_composite(tint(fade(edge(well, -u(2), -u(2)), 0.6), (0, 0, 0)))
    hw.alpha_composite(tint(fade(ImageChops.multiply(lip, rrect(S, grow(PANEL, 3), 33).point(lambda v: v)), 0.22), (0, 0, 0)))
    hw.alpha_composite(tint(fade(edge(rrect(S, grow(PANEL, 2), 32), -u(2), -u(2)), 0.55), (255, 255, 255)))
    hw.alpha_composite(tint(fade(edge(rrect(S, grow(PANEL, 2), 32), u(2), u(2)), 0.75), (0, 0, 0)))

    # engraved words on the metal
    lay = Image.new("L", (S * 4, S * 4), 0)
    d = ImageDraw.Draw(lay)
    spaced(d, "QUARTZ", 219, 66.5, 21, 5.0, s, 4, wght=600)
    spaced(d, "DIGITAL", 219, 370.5, 18, 4.4, s, 4, wght=600)
    words = lay.resize((S, S), Image.LANCZOS)
    hi = Image.new("L", (S, S), 0)
    hi.paste(words, (u(1), u(1)))
    hw.alpha_composite(tint(fade(ImageChops.subtract(hi, words), 0.55), (255, 255, 255)))
    return plate, bez, glint, hw, tint(words, (255, 255, 255))


def panel_art(S):
    """Dark glass (tinted), its shading, the two pinstripes and the printing on the glass."""
    s = S / 438
    u = lambda v: max(1, round(v * s))
    pm = rrect(S, PANEL, 30)
    g = linear(S, [(0, "#ffffff"), (0.45, "#d0d0d0"), (1, "#a8a8a8")], 160).convert("L")
    glass = tint(pm, g.convert("RGB"))

    shade = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    shade.alpha_composite(tint(fade(edge(pm, u(3), u(4), 2 * s), 0.85), (0, 0, 0)))
    shade.alpha_composite(tint(fade(edge(pm, -u(1), -u(1)), 0.34), (255, 255, 255)))
    band = Image.new("L", (S * 2, S * 2), 0)
    d = ImageDraw.Draw(band)
    for pts, a in ((((50, 210), (190, 100), (232, 100), (50, 244)), 22), (((300, 334), (388, 262), (388, 278), (320, 334)), 15)):
        d.polygon([(x * s * 2, y * s * 2) for x, y in pts], fill=a)
    band = band.resize((S, S), Image.LANCZOS)
    shade.alpha_composite(tint(ImageChops.multiply(band, pm), (255, 255, 255)))

    def line(box, r, w):
        return ImageChops.subtract(rrect(S, box, r), rrect(S, grow(box, -w), r - w))
    outer = tint(line(grow(PANEL, -5), 25, 1.8), (255, 255, 255))
    inner = tint(line(grow(LCD, 8), 19, 2.6), (255, 255, 255))

    lay = Image.new("L", (S * 4, S * 4), 0)
    d = ImageDraw.Draw(lay)
    spaced(d, "LIQUID CRYSTAL", 219, 123, 13, 3.4, s, 4)
    spaced(d, "DAY  DATE  SECONDS", 219, 317, 11.5, 2.2, s, 4)
    q = s * 4
    for y in (123, 317):
        for x0, x1 in ((80, 122), (316, 358)):
            d.rectangle([x0 * q, (y - 0.6) * q, x1 * q, (y + 0.8) * q], fill=200)
    printed = tint(lay.resize((S, S), Image.LANCZOS), (255, 255, 255))
    outer.alpha_composite(printed)  # same tint: one layer
    return glass, shade, outer, inner


def lcd_art(S):
    s = S / 438
    u = lambda v: max(1, round(v * s))
    frame = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    lip = rrect(S, grow(LCD, 3.4), 14)
    frame.alpha_composite(tint(lip, (6, 6, 5)))
    frame.alpha_composite(tint(fade(edge(lip, -u(1.4), -u(1.4)), 0.55), (255, 255, 255)))
    pm = rrect(S, LCD, 11)
    cx, cy = 158 * s, 190 * s
    g = field(S, lambda x, y: (252 - 62 * min(1.0, math.hypot((x - cx) * 0.62, y - cy) / (170 * s)) ** 1.5,) * 3,
              dither=1.4).convert("L")
    g = ImageChops.add(g, Image.effect_noise((S, S), 7), 1.0, -128)
    panel = tint(pm, g.convert("RGB"))
    top = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    wall = Image.new("L", (S, S), 0)
    wall.paste(pm, (u(3), u(5)))
    wall = ImageChops.invert(wall).filter(ImageFilter.GaussianBlur(2.6 * s))
    top.alpha_composite(tint(fade(ImageChops.multiply(wall, pm), 0.55), (0, 0, 0)))
    band = Image.new("L", (S * 2, S * 2), 0)
    ImageDraw.Draw(band).polygon([(x * s * 2, y * s * 2) for x, y in ((66, 232), (188, 142), (222, 142), (66, 258))], fill=18)
    top.alpha_composite(tint(ImageChops.multiply(band.resize((S, S), Image.LANCZOS), pm), (255, 255, 255)))
    return frame, panel, top


def night_art(S, plate, bez, glint, hw, stripe1, stripe2):
    """Always-on case: the brushed metal (greyscale, tinted live) lit from the upper left and falling to
    black, the milled edges, and the two pinstripes turned down."""
    s = S / 438

    def ramp(f):
        return field(S, lambda x, y: (round(255 * max(0.0, min(1.0, f(x / S, y / S)))),) * 3, dither=0).convert("L")
    def arc(mid, half, r, width):
        """Light lying along a stretch of the bezel: brightest at angle `mid` (clock degrees) and radius `r`."""
        def at(x, y):
            dx, dy = x - 0.5, y - 0.5
            a = abs((math.degrees(math.atan2(dx, -dy)) - mid + 180) % 360 - 180)
            return min(1.0, 1.7 * max(0.0, 1 - (a / half) ** 2)) * max(0.0, 1 - abs(math.hypot(dx, dy) * 438 - r) / width)
        return ramp(at)
    # polished bezel: the whole band, bright gold where the light lands, black where it turns away
    def sweep(mid, half):
        def at(x, y):
            a = abs((math.degrees(math.atan2(x - 0.5, 0.5 - y)) - mid + 180) % 360 - 180)
            return max(0.0, 1 - (a / half) ** 2)
        return ramp(at)
    rim = bez.convert("L").point(lambda v: max(0, min(200, round(34 + v * 0.62))))
    rim = ImageChops.multiply(rim, ImageChops.lighter(sweep(328, 53), sweep(140, 26).point(lambda v: v * 2 // 3)))
    rim = ImageChops.multiply(rim, bez.getchannel("A"))
    # brushed plate: only a faint sheen of the grain, following the bezel
    face = plate.convert("L").point(lambda v: max(0, min(23, round(15 + (v - 205) * 0.45))))
    face = ImageChops.multiply(face, ImageChops.multiply(sweep(330, 70), arc(330, 120, 188, 42)))
    lum = ImageChops.lighter(rim, ImageChops.multiply(face, plate.getchannel("A")))
    shine = ImageChops.multiply(glint.getchannel("A"), arc(326, 34, 213, 9))
    lum = ImageChops.lighter(lum, shine)
    metal = Image.alpha_composite(plate, bez)
    lum = ImageChops.multiply(lum, ImageChops.invert(rrect(S, grow(PANEL, 7), 36)))  # the glass stays black
    case = tint(metal.getchannel("A"), Image.merge("RGB", [lum.point(lambda v: 0 if v < 9 else v)] * 3))
    shade = lights_down(hw, level=0.24, black=0.35, sat=0)
    a = ImageChops.multiply(shade.getchannel("A"), shade.convert("L").point(lambda v: 255 if v > 11 else 0))
    shade.putalpha(ImageChops.multiply(a, arc(328, 40, 204, 7)))

    def dim(im, f):
        out = im.copy()
        out.putalpha(ImageChops.multiply(im.getchannel("A"), ramp(lambda x, y: f * (1.2 - 0.3 * x - 0.3 * y))))
        return out
    printed = stripe1.copy()  # keep the stripe itself, drop the printed captions
    printed.putalpha(ImageChops.multiply(stripe1.getchannel("A"), ImageChops.invert(rrect(S, grow(LCD, 8), 19))))
    a = printed.getchannel("A")
    d = ImageDraw.Draw(a)
    for y in (123, 317):
        d.rectangle([70 * s, (y - 8) * s, 368 * s, (y + 8) * s], fill=0)
    printed.putalpha(a)
    lcd = rrect(S, LCD, 11)
    edge_ = ImageChops.subtract(lcd, rrect(S, grow(LCD, -1.5), 10))
    return {"ncase": case, "nshade": shade, "nstripe1": dim(printed, 0.42), "nstripe2": dim(stripe2, 0.5),
            "nframe": dim(tint(edge_, (110, 110, 100)), 0.6)}


def part(key, x, y, w, h, idx=None, cond=None):
    t = f' tintColor="{cfg(idx)}"' if idx is not None else ""
    inner = f'<Transform target="alpha" value="{xml_escape(f"({cond}) ? 255 : 0")}"/>' if cond else ""
    return (f'<PartImage x="{x}" y="{y}" width="{w}" height="{h}" pivotX="0.5" pivotY="0.5"{t}>'
            f'{inner}<Image resource="{key}"/></PartImage>')


def seg_font(name, table, pitch, imgs):
    """A bitmap font cut from segment sprites: every glyph is one digit cell (`pitch` device px wide)
    with its segments and cast shadow exactly where the ghosts are. Returns (xml, glyph height, pad)."""
    pad = 3
    h = max(dy + im.height for im, _, dy in table.values()) + 2 * pad
    rows = []
    for n in range(10):
        g = Image.new("RGBA", (pitch + 2 * pad, h), (255, 255, 255, 0))
        for seg, (im, dx, dy) in table.items():
            if eval(seg_rule(seg, str(n)).replace("&&", "and").replace("||", "or")):
                g.alpha_composite(im, (pad + dx, pad + dy))
        key = f"{name}_{n}"
        # glyphs advance by their width: trim the padding back off so cells stay on the pitch
        imgs[key] = g.crop((pad, 0, pad + pitch, h))
        rows.append(f'<Character name="{n}" resource="{key}" width="{pitch}" height="{h}"/>')
    return f'<BitmapFont name="{name}">' + "".join(rows) + "</BitmapFont>", h, pad


def number(font_, x, y, pitch, template, params, color, digits=2):
    """Live figures whose first cell has its origin at (x, y), device px."""
    name, h, pad = font_
    p = "".join(f'<Parameter expression="{xml_escape(e)}"/>' for e in params)
    return (f'<PartText x="{x}" y="{y - pad}" width="{digits * pitch + 6}" height="{h}" tintColor="{color}">'
            f'<Text align="START"><BitmapFont family="{name}" size="{h}" color="#ffffffff">'
            f'<Template>{template}{p}</Template></BitmapFont></Text></PartText>')


def sliding(name, S, shift, body):
    return (f'<Group name="{name}" x="0" y="0" width="{S}" height="{S}">'
            f'<Transform target="x" value="{xml_escape(shift)}"/>{"".join(body)}</Group>')


# ---------------------------------------------------------------- build

# time cell: digit 42 x 84, pitch 50, colon between; seconds at the top right
BIG_W, BIG_H, BIG_T = 42, 84, 6.6
TIME_Y = 186
TX = (114, 164, 232, 282)  # ink of 88:88 spans 110..328, centred on 219
COLON_X = 215.3
SEC_X = (325, 343)


def build(S):
    s = S / 438

    def px(v):
        return round(v * s)

    imgs, live, amb = {}, [], []

    def add(out, key, sprite, ox, oy, idx=INK, cond=None):
        im, dx, dy = sprite
        imgs.setdefault(key, im)
        out.append(part(key, ox + dx, oy + dy, im.width, im.height, idx, cond))

    def segs(w, h, t, gap, **kw):
        return {n: _sprite(s, [p], **kw) for n, p in seg_polys(w, h, t, gap, SLANT).items()}

    def digit(out, kind, table, x, y, d, visible=None, idx=INK, extra=None):
        for n, sp in table.items():
            rule = seg_rule(n, d)
            if extra and extra[0] == n:
                rule = f"({rule}) && {extra[1]}"
            add(out, f"{kind}_{n}", sp, px(x), px(y), idx, f"({visible}) && ({rule})" if visible else rule)

    def whole(key, polys, idx=None, cond=None, out=live, **kw):
        add(out, key, _sprite(s, polys, **kw), 0, 0, idx, cond)

    def offs(polys, x, y):
        return [[(x + a, y + b) for a, b in p] for p in polys]

    ghost = {"shadow": None, "alpha": 20}
    ink = {"shadow": (1.3, 1.6, 52)}
    all7 = lambda w, h, t, gap: list(seg_polys(w, h, t, gap, SLANT).values())
    big = segs(BIG_W, BIG_H, BIG_T, 0.8, **ink)
    dat = segs(13, 24, 2.9, 0.4, shadow=(0.8, 1.0, 45))
    mini = segs(9, 15, 2.0, 0.3, shadow=(0.6, 0.8, 40))

    fonts = []

    def make_font(name, table, pitch):
        xml, h, pad = seg_font(name, table, px(pitch), imgs)
        fonts.append(xml)
        return name, h, pad

    f_dat = make_font("qdat", dat, 18)
    f_mini = make_font("qmini", mini, 13)
    hour = "([IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12])"
    tens_h, ones_h = f"floor({hour} / 10)", f"({hour} % 10)"
    tens_m, ones_m = "floor([MINUTE] / 10)", "([MINUTE] % 10)"

    # time: ghosts and figures travel together so a blank tens cell stays centred
    time = []
    colon = [[(x + (BIG_H / 2 - y) * SLANT, y + TIME_Y) for x, y in
              ((COLON_X, cy - 4), (COLON_X + 7.4, cy - 4), (COLON_X + 7.4, cy + 4), (COLON_X, cy + 4))] for cy in (26, 58)]
    g3 = [p for x in TX[1:] for p in offs(all7(BIG_W, BIG_H, BIG_T, 0.8), x, TIME_Y)]
    g3 += colon
    whole("ghost_time", g3, INK, out=time, **ghost)
    whole("ghost_tens", offs(all7(BIG_W, BIG_H, BIG_T, 0.8), TX[0], TIME_Y), INK, f"{hour} >= 10", out=time, **ghost)
    digit(time, "big", big, TX[0], TIME_Y, tens_h, f"{hour} >= 10")
    for x, d in zip(TX[1:], (ones_h, tens_m, ones_m)):
        digit(time, "big", big, x, TIME_Y, d)
    whole("colon", colon, INK, "([SECOND] % 2) == 0", out=time, **ink)
    pitch = TX[1] - TX[0]
    # centre the lit figures (a 1 only lights the right side of its cell)
    slide = (f"({hour} < 10) ? (({hour} == 1) ? {-px(pitch / 2 + 18)} : {-px(pitch / 2)}) : "
             f"((floor({hour} / 10) == 1) ? {-px(18)} : 0)")

    # top row: day in 14 segments and date, centred; AM/PM or 24H at the left
    TOP = 151
    day_x, num_x = 160, 241
    day_ghost = [p for i in range(3) for p in
                 alpha_polys("O", day_x + i * 18, TOP, 13, 24, 2.9, 18) + offs(all7(13, 24, 2.9, 0.4), day_x + i * 18, TOP)]
    num_ghost = [p for i in range(2) for p in offs(all7(13, 24, 2.9, 0.4), num_x + i * 18, TOP)]
    top_row, days = [], []
    whole("ghost_top", day_ghost + num_ghost, INK, out=top_row, shadow=None, alpha=12)
    for i, name in enumerate(DAYS):
        cond = f"[DAY_OF_WEEK] == {i + 1}"
        whole(f"day{i}", alpha_polys(name, day_x, TOP, 13, 24, 2.9, 18), INK, cond, out=top_row, shadow=(0.8, 1.0, 45))
    top_row.append(number(f_dat, px(num_x), px(TOP), px(18), "%d", ["[DAY]"], cfg(INK)))
    top_slide = f"([DAY] >= 10) ? {px(3)} : {px(12)}"
    sec_ghost = [p for x in SEC_X for p in offs(all7(13, 24, 2.9, 0.4), x, TOP)]
    whole("ghost_sec", sec_ghost, INK, shadow=None, alpha=14)
    live.append(number(f_dat, px(SEC_X[0]), px(TOP), px(18), "%d%d", ["floor([SECOND] / 10)", "[SECOND] % 10"], cfg(INK)))
    am = alpha_polys("AM", 82, 155.5, 11.25, 16, 2.4, 14.5)
    whole("am", am, INK, "[IS_24_HOUR_MODE] ? 0 : ([HOUR_0_23] < 12)", shadow=None)
    whole("pm", alpha_polys("PM", 82, 155.5, 11.25, 16, 2.4, 14.5), INK, "[IS_24_HOUR_MODE] ? 0 : ([HOUR_0_23] >= 12)", shadow=None)
    whole("h24", alpha_polys("24H", 82, 155.5, 11.25, 16, 2.4, 14.5), INK, "[IS_24_HOUR_MODE]", shadow=None)

    # fine rules on the reflector
    rules = [[(84, y), (354, y), (354, y + 1.3), (84, y + 1.3)] for y in (180.5, 275.5)]
    whole("rules", rules, INK, shadow=None, alpha=110)

    # battery: cell icon, ten slim bars and the figure; the row re-centres for short values
    BY = 279
    batt = []
    r = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    # icon 22 + 8 + bars 88 + 9 + three digits 37 = 164, centred on 219
    X0 = 137
    icon = [r(X0, BY + 2, X0 + 20, BY + 3.6), r(X0, BY + 11.4, X0 + 20, BY + 13), r(X0, BY + 3.6, X0 + 1.6, BY + 11.4),
            r(X0 + 18.4, BY + 3.6, X0 + 20, BY + 11.4), r(X0 + 20, BY + 5, X0 + 22.4, BY + 10), r(X0 + 3.2, BY + 5.2, X0 + 16.8, BY + 9.8)]
    whole("baticon", icon, INK, out=batt, shadow=(0.6, 0.8, 40))
    bar = _sprite(s, [r(0, 0, 6, 13)], shadow=(0.6, 0.8, 40))
    bx = X0 + 30
    whole("ghost_bars", [p for i in range(10) for p in offs([r(0, 0, 6, 13)], bx + i * 9, BY)], INK, out=batt, **ghost)
    for i in range(10):
        add(batt, "bar", bar, px(bx + i * 9), px(BY), INK, f"[BATTERY_PERCENT] > {i * 10}")
    nx = bx + 96
    b = "[BATTERY_PERCENT]"
    batt.append(number(f_mini, px(nx), px(BY - 1), px(13), "%d", [b], cfg(INK), digits=3))
    bslide = f"({b} >= 100) ? 0 : (({b} >= 10) ? {px(6.5)} : {px(13)})"

    # ---- always-on: the same figures in the same places, glowing on the dark LCD
    night = {n: _glow(s, [p]) for n, p in seg_polys(BIG_W, BIG_H, BIG_T, 0.8, SLANT).items()}
    atime = []
    for i, (x, d) in enumerate(zip(TX, (tens_h, ones_h, tens_m, ones_m))):
        digit(atime, "night", night, x, TIME_Y, d, f"{hour} >= 10" if i == 0 else None, NIGHT)
    add(atime, "colon_night", _glow(s, colon), 0, 0, NIGHT)
    atop = [number(f_dat, px(num_x), px(TOP), px(18), "%d", ["[DAY]"], cfg(NIGHT))]
    for i, name in enumerate(DAYS):
        atop.insert(0, next(p for p in top_row if f'resource="day{i}"' in p).replace(f' tintColor="{cfg(INK)}"', f' tintColor="{cfg(NIGHT)}"'))
    amb.append(f'<Group name="adate" x="0" y="0" width="{S}" height="{S}" alpha="165">{sliding("atop", S, top_slide, atop)}</Group>')

    # ---- static art
    plate, bez, glint, hw, words = case_art(S)
    gl, shade, stripe1, stripe2 = panel_art(S)
    frame, panel, top = lcd_art(S)
    imgs.update(plate=plate, bezel=bez, glint=glint, hw=hw, words=words, glass=gl, shade=shade, stripe1=stripe1,
                stripe2=stripe2, frame=frame, panel=panel, top=top)
    imgs.update(night_art(S, plate, bez, glint, hw, stripe1, stripe2))

    def layer(key, idx=None, inner=None):
        x0, y0, x1, y1 = imgs[key].getbbox()
        imgs[key] = imgs[key].crop((x0, y0, x1, y1))
        return part(key, x0, y0, x1 - x0, y1 - y0, idx)

    tilt = "clamp([ACCELEROMETER_ANGLE_X], -40, 40) * 0.8"
    under = [layer("plate", METAL), layer("bezel", METAL),
             full_image("glint", S, f'<Transform target="angle" value="{xml_escape(tilt)}"/>'),
             layer("hw"), layer("words", ENGRAVE), layer("glass", GLASS), layer("shade"), layer("stripe1", STRIPE1),
             layer("stripe2", STRIPE2), layer("frame"), layer("panel", LCD_C)]
    active = under + live + [sliding("top", S, top_slide, top_row), sliding("time", S, slide, time), sliding("battery", S, bslide, batt), layer("top")]
    ambient = [layer("ncase", NCASE), layer("nshade"), layer("nstripe1", STRIPE1), layer("nstripe2", STRIPE2),
               layer("nframe")] + amb + [sliding("atime", S, slide, atime)]
    scene = "\n    ".join([group("active", S, active, "active"), group("ambient", S, ambient, "ambient")])
    configs, strings = theme_config(THEMES, label="Colour")
    used = scene + "".join(fonts)
    imgs = {k: v for k, v in imgs.items() if f'resource="{k}"' in used}
    spec = {"images": imgs, "scene": scene, "bitmap_fonts": "\n    ".join(fonts), "configs": configs, "strings": strings}
    spec["preview"] = mock_face.render("quartz", S, "10:08:32", spec=spec,
                                       data={"BATTERY_PERCENT": 74}).convert("RGB")
    return spec
