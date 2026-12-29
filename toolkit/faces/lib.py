"""Shared drawing + Watch Face Format helpers for the personal face collection.

Visuals (gradients, numerals, rings) are rendered with Pillow at the watch's native
resolution; live parts (hands, rotating discs, text, arcs) are WFF elements.
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageEnhance

FONTS = Path(__file__).with_name("fonts")
SS = 3  # supersampling factor for vector-ish drawing


# ---------------------------------------------------------------- colour

def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lerp(a, b, t):
    return a + (b - a) * t


def ramp(stops, t):
    """stops: [(pos, '#rrggbb'), ...] sorted by pos. Returns float RGB."""
    t = max(0.0, min(1.0, t))
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if t <= p1:
            u = 0 if p1 == p0 else (t - p0) / (p1 - p0)
            u = u * u * (3 - 2 * u)  # smoothstep: softer transitions
            a, b = hexrgb(c0), hexrgb(c1)
            return tuple(lerp(a[i], b[i], u) for i in range(3))
    return tuple(float(v) for v in hexrgb(stops[-1][1]))


def argb(h, a=255):
    h = h.lstrip("#")
    return "#" + h if len(h) == 8 else "#%02x%s" % (a, h)  # already #aarrggbb: leave it


# ---------------------------------------------------------------- fields

def field(S, fn, dither=1.2, seed=7):
    """Render fn(x, y) -> (r, g, b) floats into an RGB image, with light noise
    so gradients don't band on the OLED."""
    rnd = random.Random(seed)
    im = Image.new("RGB", (S, S))
    px = im.load()
    for y in range(S):
        for x in range(S):
            r, g, b = fn(x + 0.5, y + 0.5)
            n = (rnd.random() - 0.5) * dither * 2 if (r + g + b) > 3 else 0
            px[x, y] = (int(max(0, min(255, r + n))), int(max(0, min(255, g + n))), int(max(0, min(255, b + n))))
    return im


def radial(S, stops, cx=None, cy=None, radius=None, **kw):
    cx = S / 2 if cx is None else cx
    cy = S / 2 if cy is None else cy
    radius = radius or S / 2
    return field(S, lambda x, y: ramp(stops, math.hypot(x - cx, y - cy) / radius), **kw)


def conic(S, stops, start_deg=0, **kw):
    c = S / 2

    def f(x, y):
        a = (math.degrees(math.atan2(y - c, x - c)) + 90 - start_deg) % 360
        return ramp(stops, a / 360)
    return field(S, f, **kw)


def linear(S, stops, angle_deg=90, **kw):
    a = math.radians(angle_deg)
    dx, dy = math.sin(a), -math.cos(a)

    def f(x, y):
        t = ((x - S / 2) * dx + (y - S / 2) * dy) / S + 0.5
        return ramp(stops, t)
    return field(S, f, **kw)


# ---------------------------------------------------------------- drawing

def canvas(S, k=SS):
    im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def down(im, S):
    return im.resize((S, S), Image.LANCZOS)


def font(name, px, wght=None, opsz=None, soft=None):
    f = ImageFont.truetype(str(FONTS / f"{name}.ttf"), int(px))
    axes = f.get_variation_axes()
    if axes:
        vals = []
        for ax in axes:
            n = ax["name"].decode() if isinstance(ax["name"], bytes) else ax["name"]
            v = ax.get("default", ax["minimum"])
            if n == "Weight" and wght is not None:
                v = wght
            elif n == "Optical Size":
                v = opsz if opsz is not None else max(ax["minimum"], min(ax["maximum"], px))
            elif n == "Softness" and soft is not None:
                v = soft
            elif n == "Wonky":
                v = 0
            vals.append(v)
        f.set_variation_by_axes(vals)
    return f


def polar(cx, cy, r, deg):
    a = math.radians(deg - 90)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def tint(mask, rgb):
    """Colour an L mask with a flat colour or an RGB image of the same size."""
    if isinstance(rgb, Image.Image):
        out = rgb.convert("RGBA")
    else:
        out = Image.new("RGBA", mask.size, tuple(int(v) for v in rgb[:3]) + (255,))
    out.putalpha(mask)
    return out


def glow(layer, radius, strength=1.0):
    """Soft bloom under an RGBA layer."""
    blur = layer.filter(ImageFilter.GaussianBlur(radius))
    if strength != 1.0:
        a = blur.getchannel("A").point(lambda v: min(255, int(v * strength)))
        blur.putalpha(a)
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    out.alpha_composite(blur)
    out.alpha_composite(layer)
    return out


def over(base, layer):
    b = base.convert("RGBA")
    b.alpha_composite(layer)
    return b


def circle_clip(im):
    S = im.size[0]
    m = Image.new("L", (S * 2, S * 2), 0)
    ImageDraw.Draw(m).ellipse((0, 0, S * 2 - 1, S * 2 - 1), fill=255)
    m = m.resize((S, S), Image.LANCZOS)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im.convert("RGBA"), mask=m)
    return out


def hand_image(S, length, tail, width, colour, tip=None, tip_len=0.45, k=SS, pin=None, shape="round"):
    """Full-canvas hand pointing at 12, pivot at centre."""
    im, d = canvas(S, k)
    c = S / 2

    def P(*v):
        return [x * k for x in v]
    if shape == "needle":
        d.polygon(P(c - width / 2, c + tail, c + width / 2, c + tail, c + width * 0.18, c - length, c - width * 0.18, c - length),
                  fill=hexrgb(colour) + (255,))
    else:
        d.rounded_rectangle(P(c - width / 2, c - length, c + width / 2, c + tail), radius=width / 2 * k, fill=hexrgb(colour) + (255,))
    if tip:
        inset = max(1.2, width * 0.22)
        d.rounded_rectangle(P(c - width / 2 + inset, c - length + inset * 1.6, c + width / 2 - inset, c - length * (1 - tip_len)),
                            radius=max(1, (width / 2 - inset)) * k, fill=hexrgb(tip) + (255,))
    if pin:
        r, col = pin
        d.ellipse(P(c - r, c - r, c + r, c + r), fill=hexrgb(col) + (255,))
    return down(im, S)


# ---------------------------------------------------------------- bitmap fonts

def bitmap_font(name, chars, fnt, fill, height=None, pad=2, fill_fn=None):
    """Render glyphs as images for a WFF BitmapFont.

    Returns (images dict, xml string, glyph height). All glyphs share one height
    (font ascent+descent); widths follow the glyph advance so spacing stays natural.
    """
    asc, desc = fnt.getmetrics()
    h = height or (asc + desc)
    images, rows = {}, []
    for ch in chars:
        adv = max(1, int(round(fnt.getlength(ch)))) + pad * 2
        im = Image.new("RGBA", (adv, h), (0, 0, 0, 0))
        mask = Image.new("L", (adv, h), 0)
        ImageDraw.Draw(mask).text((pad, 0), ch, font=fnt, fill=255)
        colour = fill_fn(adv, h) if fill_fn else fill
        im = tint(mask, colour)
        key = f"{name}_{ord(ch):x}"
        images[key] = im
        rows.append(f'<Character name="{xml_escape(ch)}" resource="{key}" width="{adv}" height="{h}"/>')
    xml = f'<BitmapFont name="{name}">\n      ' + "\n      ".join(rows) + "\n    </BitmapFont>"
    return images, xml, h


def xml_escape(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


# ---------------------------------------------------------------- WFF snippets

def part_image(res, x, y, w, h, name=None, inner="", alpha=255):
    n = f' name="{name}"' if name else ""
    return (f'<PartImage{n} x="{round(x)}" y="{round(y)}" width="{round(w)}" height="{round(h)}" pivotX="0.5" pivotY="0.5" alpha="{alpha}">'
            f'{inner}<Image resource="{res}"/></PartImage>')


def full_image(res, S, inner=""):
    return part_image(res, 0, 0, S, S, inner=inner)


def rotating(res, S, angle_expr):
    """Full-canvas image rotating about the centre by an expression (degrees)."""
    return full_image(res, S, f'<Transform target="angle" value="{xml_escape(angle_expr)}"/>')


def hands(S, hour=None, minute=None, second=None, smooth_second=True):
    """Hour/minute via AnalogClock. The second hand, when smooth, is a PartImage driven by
    [SECOND_MILLISECOND] so it redraws every frame (Sweep caps at 15 Hz, which stutters)."""
    box = f'x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5"'
    out = []
    if hour or minute or (second and not smooth_second):
        out.append(f'<AnalogClock x="0" y="0" width="{S}" height="{S}">')
        if hour:
            out.append(f'<HourHand resource="{hour}" {box}/>')
        if minute:
            out.append(f'<MinuteHand resource="{minute}" {box}/>')
        if second and not smooth_second:
            out.append(f'<SecondHand resource="{second}" {box}><Sweep frequency="15"/></SecondHand>')
        out.append("</AnalogClock>")
    if second and smooth_second:
        out.append(full_image(second, S, SECOND_GLIDE))
    return "".join(out)


def arc(S, cx, cy, r, thick, start, end_expr, color="#ffffff", gradient=None, cap="ROUND", name=None):
    """Arc whose end angle follows an expression. gradient: list of '#rrggbb' for a sweep gradient."""
    grad = ""
    if gradient:
        n = len(gradient)
        pos = " ".join(f"{i / (n - 1):.3f}" for i in range(n))
        cols = " ".join(argb(c) for c in gradient)
        grad = f'<SweepGradient centerX="{round(cx)}" centerY="{round(cy)}" startAngle="{start:g}" endAngle="{start + 360:g}" colors="{cols}" positions="{pos}"/>'
    nm = f' name="{name}"' if name else ""
    return (f'<PartDraw{nm} x="0" y="0" width="{S}" height="{S}">'
            f'<Arc centerX="{round(cx)}" centerY="{round(cy)}" width="{round(2 * r)}" height="{round(2 * r)}" startAngle="{start:g}" endAngle="{start:g}">'
            f'<Transform target="endAngle" value="{xml_escape(end_expr)}"/>'
            f'<Stroke color="{argb(color)}" thickness="{thick:g}" cap="{cap}">{grad}</Stroke>'
            f'</Arc></PartDraw>')


def text(x, y, w, h, template, params=(), size=20, color="#ffffff", family="SYNC_TO_DEVICE", align="CENTER",
         weight="NORMAL", letter_spacing=None, alpha=255, name=None, bitmap=False):
    p = "".join(f'<Parameter expression="{xml_escape(e)}"/>' for e in params)
    # letterSpacing is ignored on purpose: Samsung's runtime clips the left edge of the first glyph
    # of a spaced system-font string ("Mon" showed as a cut "M"). The argument stays so faces don't change.
    ls = ""
    wt = f' weight="{weight}"' if family == "SYNC_TO_DEVICE" else ""
    nm = f' name="{name}"' if name else ""
    tag = "BitmapFont" if bitmap else "Font"
    if bitmap:
        wt = ls = ""
    if not bitmap and h < size * 1.5:
        # The watch's system font (SamsungOne) needs ~1.5x its size in line height; a tighter box
        # clips ascenders/descenders on the device even though the mock looks fine. Grow about the centre.
        y, h = y - (size * 1.5 - h) / 2, size * 1.5
    return (f'<PartText{nm} x="{round(x)}" y="{round(y)}" width="{round(w)}" height="{round(h)}" alpha="{alpha}">'
            f'<Text align="{align}"><{tag} family="{family}" size="{size:g}" color="{argb(color)}"{wt}{ls}>'
            f'<Template>{xml_escape(template)}{p}</Template></{tag}></Text></PartText>')


def font_tag(family, size, color, bitmap):
    if bitmap:
        return f'<BitmapFont family="{family}" size="{size:g}" color="{argb(color)}"/>'
    return f'<Font family="{family}" size="{size:g}" color="{argb(color)}"/>'


def time_text(fmt, x, y, w, h, family, size, color="#ffffff", align="CENTER", bitmap=True, hour_format="SYNC_TO_DEVICE"):
    return (f'<DigitalClock x="{round(x)}" y="{round(y)}" width="{round(w)}" height="{round(h)}">'
            f'<TimeText format="{fmt}" hourFormat="{hour_format}" align="{align}" x="0" y="0" width="{round(w)}" height="{round(h)}">'
            f'{font_tag(family, size, color, bitmap)}</TimeText></DigitalClock>')


def group(name, S, children, mode=None):
    """mode: None (always), 'active' (hidden in AOD), 'ambient' (only in AOD)."""
    if mode == "active":
        v, a = '<Variant mode="AMBIENT" target="alpha" value="0"/>', 255
    elif mode == "ambient":
        v, a = '<Variant mode="AMBIENT" target="alpha" value="255"/>', 0
    else:
        v, a = "", 255
    body = "\n      ".join(c for c in children if c)
    return f'<Group name="{name}" x="0" y="0" width="{S}" height="{S}" alpha="{a}">{v}\n      {body}\n    </Group>'


# ---------------------------------------------------------------- digit fonts

def vgrad(w, h, y0, y1, c0, c1):
    """Vertical gradient image (w x h) from c0 at y0 to c1 at y1."""
    a, b = hexrgb(c0), hexrgb(c1)
    col = Image.new("RGB", (1, h))
    for y in range(h):
        t = max(0.0, min(1.0, (y - y0) / max(1, y1 - y0)))
        col.putpixel((0, y), tuple(int(lerp(a[i], b[i], t)) for i in range(3)))
    return col.resize((w, h))


def digit_font(name, family, px, wght=400, colour="#ffffff", to=None, chars="0123456789:", glow_r=0, fade=None, **axes):
    """Bitmap font for live time. Returns (images, xml, size, digit_top, digit_bottom):
    pass `size` to time_text for 1:1 rendering; digits occupy digit_top..digit_bottom in the box."""
    f = font(family, px, wght=wght, **axes)
    l, t, r, b = f.getbbox("0123456789")
    fill_fn = (lambda w, h: vgrad(w, h, t, b, colour, to)) if to else None
    imgs, xml, h = bitmap_font(name, chars, f, hexrgb(colour), fill_fn=fill_fn)
    if fade is not None:  # alpha fades from 1 at the digit top to `fade` at the digit bottom
        def fd(im):
            a = im.getchannel("A")
            ramp_ = Image.new("L", (1, im.height))
            for y in range(im.height):
                u = max(0.0, min(1.0, (y - t) / max(1, b - t)))
                ramp_.putpixel((0, y), int(255 * (1 - u * (1 - fade)) ** 1))
            im.putalpha(ImageChops.multiply(a, ramp_.resize(im.size)))
            return im
        imgs = {k: fd(v) for k, v in imgs.items()}
    if glow_r:
        imgs = {k: glow(v, glow_r, 0.6) for k, v in imgs.items()}
    return imgs, xml, h, t, b


SECOND_GLIDE = '<Transform target="angle" value="[SECOND_MILLISECOND] * 6"><Animation duration="0.1" interpolation="LINEAR" angleDirection="CLOCKWISE" fps="60"/></Transform>'
"""Seconds rotation, measured on the Galaxy Watch (Samsung runtime caps faces at 15 fps of
expression updates; SECOND_MILLISECOND alone redraws at an even 10 fps):
- Sweep / SECOND_MILLISECOND: 10 fps, even, visibly steppy.
- [SECOND] tweened over 1 s: ~26 fps, but each tween starts 0-100 ms late (the value only
  refreshes on the 10 Hz tick), so the hand surges and stalls every second.
- This: aim at the millisecond-exact angle and tween over each 0.1 s gap: ~26 fps and
  always on time, so no per-second hitch."""


def vector_second(S, length, tail, width, colour, pin=None, tip=None):
    """Second hand drawn as vectors and rotated by the renderer every frame:
    no bitmap resampling, so no edge shimmer as it sweeps."""
    c = round(S / 2)
    col = _col(colour)
    parts = [f'<Line startX="{c}" startY="{round(c + tail)}" endX="{c}" endY="{round(c - length)}">'
             f'<Stroke color="{col}" thickness="{width:g}" cap="ROUND"/></Line>']
    if tip:
        tl, tc = tip
        parts.append(f'<Line startX="{c}" startY="{round(c - length + 2)}" endX="{c}" endY="{round(c - length + tl)}">'
                     f'<Stroke color="{_col(tc)}" thickness="{width + 1.5:g}" cap="ROUND"/></Line>')
    if pin:
        r = round(pin)
        parts.append(f'<Ellipse x="{c - r}" y="{c - r}" width="{2 * r}" height="{2 * r}"><Fill color="{col}"/></Ellipse>')
    return (f'<PartDraw x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">'
            + SECOND_GLIDE + "".join(parts) + '</PartDraw>')


def vector_spark(S, radius, dot_r, colour, tail_deg=100, tail_w=2):
    """A dot orbiting at `radius` with a fading vector tail (for Orbit's seconds)."""
    c = round(S / 2)
    r = round(radius)
    dr = round(dot_r)
    tail = (f'<Arc centerX="{c}" centerY="{c}" width="{2 * r}" height="{2 * r}" startAngle="{-tail_deg}" endAngle="0">'
            f'<Stroke color="#ffffffff" thickness="{tail_w:g}" cap="ROUND">'
            f'<SweepGradient centerX="{c}" centerY="{c}" startAngle="{-tail_deg}" endAngle="0" '
            f'colors="#00ffffff {argb(colour, 200)}" positions="0 1"/></Stroke></Arc>')
    dot = f'<Ellipse x="{c - dr}" y="{c - r - dr}" width="{2 * dr}" height="{2 * dr}"><Fill color="{argb(colour)}"/></Ellipse>'
    return (f'<PartDraw x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">'
            f'{SECOND_GLIDE}{tail}{dot}</PartDraw>')


# ---------------------------------------------------------------- customisation

def theme_config(options, cid="themeColor", label="Colour"):
    """User-selectable palette. options: [(display name, ['#accent', '#text', '#track']), ...].
    Reference a colour as cfg(i). Returns (xml, strings)."""
    strings = {f"{cid}_label": label}
    opts = []
    for i, (nm, cols) in enumerate(options):
        strings[f"{cid}_{i}"] = nm
        opts.append(f'<ColorOption id="{i}" displayName="{cid}_{i}" colors="{" ".join(argb(c) for c in cols)}"/>')
    xml = (f'<ColorConfiguration id="{cid}" defaultValue="0" displayName="{cid}_label" screenReaderText="{cid}_label">'
           + "".join(opts) + "</ColorConfiguration>")
    return xml, strings


def cfg(i, cid="themeColor"):
    return f"[CONFIGURATION.{cid}.{i}]"


def _col(c):
    return c if c.startswith("[") else argb(c)


DEFAULT_TYPE = {"WATCH_BATTERY": "RANGED_VALUE", "STEP_COUNT": "SHORT_TEXT", "HEART_RATE": "SHORT_TEXT",
                "DAY_AND_DATE": "SHORT_TEXT", "SUNRISE_SUNSET": "SHORT_TEXT", "NEXT_EVENT": "SHORT_TEXT",
                "UNREAD_NOTIFICATION_COUNT": "SHORT_TEXT", "WORLD_CLOCK": "SHORT_TEXT", "EMPTY": "EMPTY"}


def _slot_text(x, y, w, h, expr, size, col, weight="NORMAL"):
    return (f'<PartText x="{round(x)}" y="{round(y)}" width="{round(w)}" height="{round(h)}">'
            f'<Text align="CENTER" ellipsis="TRUE"><Font family="SYNC_TO_DEVICE" size="{size:g}" color="{_col(col)}" weight="{weight}">'
            f'<Template>%s<Parameter expression="{expr}"/></Template></Font></Text></PartText>')


def _slot_icon(x, y, s, col):
    return (f'<PartImage x="{round(x)}" y="{round(y)}" width="{round(s)}" height="{round(s)}" tintColor="{_col(col)}">'
            f'<Image resource="[COMPLICATION.MONOCHROMATIC_IMAGE]"/></PartImage>')


def _slot_body(D, fg, sub):
    """Icon over value (or whichever of the two the provider sends), centred in a D x D slot."""
    # Text boxes are ~1.55x the font size: SamsungOne clips in anything tighter on the watch.
    ic, ts = D * 0.25, D * 0.23
    has_i = "[COMPLICATION.MONOCHROMATIC_IMAGE] != null"
    has_t = "[COMPLICATION.TEXT] != null"
    both = xml_escape(f"{has_i} && {has_t}")
    return (f'<Condition><Expressions>'
            f'<Expression name="both">{both}</Expression>'
            f'<Expression name="icon">{xml_escape(has_i)}</Expression></Expressions>'
            f'<Compare expression="both">{_slot_icon((D - ic) / 2, D * 0.17, ic, sub)}'
            f'{_slot_text(D * 0.08, D * 0.42, D * 0.84, D * 0.36, "[COMPLICATION.TEXT]", ts, fg, "MEDIUM")}</Compare>'
            f'<Compare expression="icon">{_slot_icon((D - D * 0.42) / 2, D * 0.29, D * 0.42, fg)}</Compare>'
            f'<Default>{_slot_text(D * 0.08, D * 0.29, D * 0.84, D * 0.42, "[COMPLICATION.TEXT]", D * 0.27, fg, "MEDIUM")}</Default>'
            f'</Condition>')


def ring_slot(sid, cx, cy, D, default, label, accent, fg, track, sub=None, thick=None, start=-140, span=280, backdrop=None):
    """Must sit directly under <Scene> (WFF forbids slots inside a Group); hidden in AOD.
    A customisable round complication: the wearer picks any provider (battery, steps,
    heart rate, weather...). Ranged/goal data fills a ring that eases to each new value;
    text-only data gets a ring with a bead that orbits once a minute.
    backdrop: optional '#aarrggbb' disc behind the contents, so busy artwork (e.g. dune ridges)
    doesn't run through the value."""
    D = round(D)
    th = thick or max(3, round(D * 0.07))
    sub = sub or fg
    r = D / 2 - th / 2 - 1
    c = D / 2
    box = f'centerX="{round(c)}" centerY="{round(c)}" width="{round(2 * r)}" height="{round(2 * r)}"'
    rng = "(clamp([COMPLICATION.RANGED_VALUE_VALUE], [COMPLICATION.RANGED_VALUE_MIN], [COMPLICATION.RANGED_VALUE_MAX]) - [COMPLICATION.RANGED_VALUE_MIN]) / ([COMPLICATION.RANGED_VALUE_MAX] - [COMPLICATION.RANGED_VALUE_MIN])"
    goal = "clamp([COMPLICATION.GOAL_PROGRESS_VALUE] / [COMPLICATION.GOAL_PROGRESS_TARGET_VALUE], 0, 1)"

    def track_arc():
        return (f'<PartDraw x="0" y="0" width="{D}" height="{D}"><Arc {box} startAngle="{start}" endAngle="{start + span}">'
                f'<Stroke color="{_col(track)}" thickness="{th}" cap="ROUND"/></Arc></PartDraw>')

    def value_arc(frac):
        end = xml_escape(f"{start} + {span} * {frac}")
        ease = '<Animation duration="0.9" interpolation="EASE_OUT"/>'
        bead_r = max(2, round(th * 0.62))
        return (f'<PartDraw x="0" y="0" width="{D}" height="{D}"><Arc {box} startAngle="{start}" endAngle="{start}">'
                f'<Transform target="endAngle" value="{end}">{ease}</Transform>'
                f'<Stroke color="{_col(accent)}" thickness="{th}" cap="ROUND"/></Arc></PartDraw>'
                f'<PartDraw x="0" y="0" width="{D}" height="{D}" pivotX="0.5" pivotY="0.5">'
                f'<Transform target="angle" value="{end}">{ease}</Transform>'
                f'<Ellipse x="{round(c - bead_r)}" y="{round(c - r - bead_r)}" width="{2 * bead_r}" height="{2 * bead_r}"><Fill color="{_col(fg)}"/></Ellipse>'
                f'</PartDraw>')

    def orbit_bead():
        br = max(2, round(th * 0.5))
        return (f'<PartDraw x="0" y="0" width="{D}" height="{D}"><Ellipse x="{round(c - r)}" y="{round(c - r)}" width="{round(2 * r)}" height="{round(2 * r)}">'
                f'<Stroke color="{_col(track)}" thickness="{max(1, round(th * 0.4))}"/></Ellipse></PartDraw>'
                f'<PartDraw x="0" y="0" width="{D}" height="{D}" pivotX="0.5" pivotY="0.5">{SECOND_GLIDE}'
                f'<Ellipse x="{round(c - br)}" y="{round(c - r - br)}" width="{2 * br}" height="{2 * br}"><Fill color="{_col(accent)}"/></Ellipse></PartDraw>')

    body = _slot_body(D, fg, sub)
    br = round(r - th / 2)
    lens = (f'<PartDraw x="0" y="0" width="{D}" height="{D}"><Ellipse x="{round(c - br)}" y="{round(c - br)}" width="{2 * br}" height="{2 * br}">'
            f'<Fill color="{backdrop}"/></Ellipse></PartDraw>') if backdrop else ""
    comps = [
        f'<Complication type="RANGED_VALUE">{lens}{track_arc()}{value_arc(rng)}{body}</Complication>',
        f'<Complication type="GOAL_PROGRESS">{lens}{track_arc()}{value_arc(goal)}{body}</Complication>',
        f'<Complication type="SHORT_TEXT">{lens}{orbit_bead()}{body}</Complication>',
        f'<Complication type="MONOCHROMATIC_IMAGE">{lens}{orbit_bead()}{_slot_icon(D * 0.28, D * 0.28, D * 0.44, fg)}</Complication>',
        f'<Complication type="SMALL_IMAGE"><PartImage x="{round(D * 0.15)}" y="{round(D * 0.15)}" width="{round(D * 0.7)}" height="{round(D * 0.7)}">'
        f'<Image resource="[COMPLICATION.SMALL_IMAGE]"/></PartImage></Complication>',
    ]
    dtype = DEFAULT_TYPE.get(default, "SHORT_TEXT")
    return (f'<ComplicationSlot x="{round(cx - D / 2)}" y="{round(cy - D / 2)}" width="{D}" height="{D}" slotId="{sid}" '
            f'displayName="{label}" isCustomizable="TRUE" supportedTypes="RANGED_VALUE GOAL_PROGRESS SHORT_TEXT MONOCHROMATIC_IMAGE SMALL_IMAGE EMPTY">'
            f'<DefaultProviderPolicy defaultSystemProvider="{default}" defaultSystemProviderType="{dtype}"/>'
            f'<BoundingOval x="0" y="0" width="{D}" height="{D}" outlinePadding="2"/>'
            '<Variant mode="AMBIENT" target="alpha" value="0"/>'
            + "".join(comps) + '</ComplicationSlot>')


# ---------------------------------------------------------------- planets & noise

def _h3(i, j, k, seed):
    n = (i * 374761393 + j * 668265263 + k * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def vnoise3(x, y, z, seed=0):
    """Smooth value noise in 3D (0..1)."""
    i, j, k = math.floor(x), math.floor(y), math.floor(z)
    fx, fy, fz = x - i, y - j, z - k
    fx, fy, fz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    v = 0.0
    for di in (0, 1):
        wx = fx if di else 1 - fx
        for dj in (0, 1):
            wy = fy if dj else 1 - fy
            for dk in (0, 1):
                wz = fz if dk else 1 - fz
                v += wx * wy * wz * _h3(i + di, j + dj, k + dk, seed)
    return v


def fbm3(x, y, z, octaves=4, seed=0):
    v, a, f, tot = 0.0, 0.5, 1.0, 0.0
    for o in range(octaves):
        v += a * vnoise3(x * f, y * f, z * f, seed + o)
        tot += a
        a *= 0.5
        f *= 2.03
    return v / tot


def sphere(radius, surface, light=(0.0, 1.0, 0.55), atmo=None, atmo_w=0.22, k=4, ambient=0.06):
    """Shaded planet as an RGBA image, centred, size ~2*radius*(1+atmo_w).
    surface(nx, ny, nz) -> (r, g, b) floats for a unit-sphere point (screen coords, y down, z to viewer).
    light: direction toward the light in the same coords (default: from below, i.e. from the
    watch centre when the planet sits at 12 on a rotating hand, so lighting stays true at every angle)."""
    R = radius * k
    pad = R * atmo_w + 2 * k if atmo else 2 * k
    N = int(2 * (R + pad)) + 1
    c = N / 2
    ll = math.sqrt(sum(v * v for v in light))
    L = tuple(v / ll for v in light)
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    px = im.load()
    ac = hexrgb(atmo) if atmo else None
    for y in range(N):
        dy = (y + 0.5 - c) / R
        for x in range(N):
            dx = (x + 0.5 - c) / R
            dd = dx * dx + dy * dy
            d = math.sqrt(dd)
            if d <= 1.0 + 1.0 / R:
                z = math.sqrt(max(0.0, 1 - min(1.0, dd)))
                lam = dx * L[0] + dy * L[1] + z * L[2]
                lit = ambient + (1 - ambient) * max(0.0, lam) ** 0.85
                r, g, b = surface(dx, dy, z)
                if ac:
                    fr = (1 - z) ** 2.5 * max(0.0, lam + 0.25)
                    r, g, b = r + (ac[0] - r) * fr * 0.8, g + (ac[1] - g) * fr * 0.8, b + (ac[2] - b) * fr * 0.8
                a = max(0.0, min(1.0, (1 - d) * R + 0.5))
                px[x, y] = (int(min(255, r * lit)), int(min(255, g * lit)), int(min(255, b * lit)), int(255 * a))
            elif ac and d < 1 + atmo_w:
                ang = (dx * L[0] + dy * L[1]) / d
                t = (1 - (d - 1) / atmo_w) ** 2.2 * max(0.0, 0.3 + 0.7 * ang)
                px[x, y] = ac + (int(200 * t),)
    out = im.convert("RGBa").resize((max(1, round(N / k)),) * 2, Image.LANCZOS).convert("RGBA")
    return out


def place(S, sprite, cx, cy, base=None):
    """Composite a sprite centred at (cx, cy) on a transparent S x S canvas (or on base)."""
    out = base if base is not None else Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.alpha_composite(sprite, (round(cx - sprite.width / 2), round(cy - sprite.height / 2)))
    return out


def lights_down(im, level=0.55, black=0.18, reach=None, soft=0.12, sat=0.85):
    """Always-on version of a lit image: the same artwork with the lights turned down, never an outline.

    `black`: brightness (0-1) that falls to true black, so a dark ground switches its pixels off. `level`: brightness of what is left.
    `reach`: keep only this radius (share of the half size), fading out over `soft`. `sat`: colour kept."""
    im = im.convert("RGBA")
    a = im.getchannel("A")
    rgb = ImageEnhance.Color(im.convert("RGB")).enhance(sat)
    lum = rgb.convert("L").point([round(255 * min(1.0, max(0.0, (v / 255 - black) / max(1e-6, 1 - black)) ** 0.9)) for v in range(256)])
    rgb = ImageChops.multiply(rgb, Image.merge("RGB", [lum.point([min(255, round((v / 255) ** 0.35 * 255)) if v else 0 for v in range(256)])] * 3))
    rgb = rgb.point([round(v * level) for v in range(256)] * 3)
    if reach is not None:
        w, h = im.size
        k = 4
        m = Image.new("L", (w // k, h // k), 0)
        px, r1, r0 = m.load(), reach, reach - soft
        for y in range(m.height):
            for x in range(m.width):
                r = math.hypot((x + 0.5) / m.width * 2 - 1, (y + 0.5) / m.height * 2 - 1)
                px[x, y] = 255 if r <= r0 else 0 if r >= r1 else round(255 * (r1 - r) / (r1 - r0))
        rgb = ImageChops.multiply(rgb, Image.merge("RGB", [m.resize((w, h), Image.BICUBIC)] * 3))
    out = rgb.convert("RGBA")
    out.putalpha(a)
    return out
