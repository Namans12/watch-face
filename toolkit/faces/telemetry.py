"""Telemetry: a navy instrument HUD. A 0-350 degree compass scale and layered hairline rings surround
a glowing central time and date. Four live rim gauges (battery, step goal, heart rate, steps) follow
the bezel. A comet orbits the central ring once a minute, and two layers of bracket segments rock
slowly against each other."""
from faces.lib import *

NAME = "Telemetry"
CLOCK = "DIGITAL"

K = 3
# name: line, accent, text, ground, line halo, accent halo
THEMES = [
    ("Cyan and amber", ["#3fd2f5", "#ffb52e", "#8ceeff", "#0c2136", "#0b3d55", "#4a3208"]),
    ("Green and lime", ["#35e08a", "#d4f23a", "#aaffd2", "#0b2418", "#0c4329", "#3b470a"]),
    ("Ice and red", ["#b4d4f2", "#ff4a45", "#e8f5ff", "#141b2a", "#2b3d55", "#4d1412"]),
    ("Violet and coral", ["#a68cff", "#ff8a6b", "#ddd2ff", "#17122e", "#2c2160", "#4f2417"]),
]

# gauges: centre angle, start/end of the arc (all fill clockwise)
SPAN = 37


class Layer:
    """A greyscale alpha mask drawn at Kx in watch pixels; becomes a white image that the watch tints."""

    def __init__(self, S):
        self.S, self.u = S, S / 438
        self.m = Image.new("L", (S * K, S * K), 0)
        self.d = ImageDraw.Draw(self.m)
        self.c = S * K / 2

    def p(self, r, deg):
        return polar(self.c, self.c, r * self.u * K, deg)

    def w(self, v):
        return max(1, round(v * self.u * K))

    def ring(self, r, width, a):
        R = (r + width / 2) * self.u * K
        self.d.ellipse((self.c - R, self.c - R, self.c + R, self.c + R), outline=a, width=self.w(width))

    def arc(self, r, a0, a1, width, a):
        R = (r + width / 2) * self.u * K
        self.d.arc((self.c - R, self.c - R, self.c + R, self.c + R), a0 - 90, a1 - 90, fill=a, width=self.w(width))

    def radial(self, deg, r0, r1, width, a):
        self.d.line([self.p(r0, deg), self.p(r1, deg)], fill=a, width=self.w(width))

    def poly(self, pts, width, a):
        self.d.line([self.p(r, t) for r, t in pts], fill=a, width=self.w(width), joint="curve")

    def trace(self, pts, width, a):
        """Circuit trace: segments that follow the circle when the radius holds, with end nodes."""
        for (r0, t0), (r1, t1) in zip(pts, pts[1:]):
            if r0 == r1:
                self.arc(r0, min(t0, t1), max(t0, t1), width, a)
            else:
                self.d.line([self.p(r0, t0), self.p(r1, t1)], fill=a, width=self.w(width))
        x, y = self.p(*pts[0])
        s = self.w(2.6)
        self.d.ellipse((x - s, y - s, x + s, y + s), fill=0, outline=min(255, a + 50), width=self.w(1.1))
        x, y = self.p(*pts[-1])
        s = self.w(1.9)
        self.d.ellipse((x - s, y - s, x + s, y + s), fill=min(255, a + 50))

    def label(self, s, r, deg, fnt, a):
        l, t, r_, b = fnt.getbbox(s)
        tile = Image.new("L", (r_ - l + 8, b - t + 8), 0)
        ImageDraw.Draw(tile).text((4 - l, 4 - t), s, font=fnt, fill=a)
        rot = deg if (deg <= 90 or deg >= 270) else deg - 180
        tile = tile.rotate(-rot, resample=Image.BICUBIC, expand=True)
        x, y = self.p(r, deg)
        box = (round(x - tile.width / 2), round(y - tile.height / 2))
        region = self.m.crop(box + (box[0] + tile.width, box[1] + tile.height))
        self.m.paste(ImageChops.lighter(region, tile), box)

    def image(self, halo=0.0, radius=3.0):
        m = self.m
        if halo:
            b = m.filter(ImageFilter.GaussianBlur(radius * self.u * K)).point(lambda v: min(255, int(v * halo)))
            m = ImageChops.screen(m, b)
        out = Image.new("RGBA", (self.S, self.S), (255, 255, 255, 0))
        out.putalpha(m.resize((self.S, self.S), Image.LANCZOS))
        return out


# ------------------------------------------------------------ artwork

def ground(S):
    """Greyscale dial (tinted live): lifted annuli, sunk centre, hex-fine grain, dark rim."""
    stops = [(0, "#202020"), (0.40, "#4a4a4a"), (0.47, "#151515"), (0.50, "#9a9a9a"), (0.66, "#d8d8d8"),
             (0.69, "#8a8a8a"), (0.715, "#e8e8e8"), (0.80, "#c4c4c4"), (0.815, "#707070"), (0.97, "#a8a8a8"), (1, "#303030")]
    im = radial(S, stops, dither=3.5)
    # one light from the top left
    light = linear(S, [(0, "#ffffff"), (1, "#8c8c8c")], angle_deg=135, dither=1.0, seed=3)
    im = ImageChops.multiply(im, light)
    return circle_clip(im)


def static_layers(S):
    ln, am = Layer(S), Layer(S)
    u = S / 438

    # outer bezel hairlines and sector dividers
    ln.ring(217, 1.4, 120)
    for t in (0, 90, 180, 270):
        ln.radial(t, 180, 217, 2.2, 170)
        ln.arc(216, t - 6, t + 6, 2.4, 210)
        for off in (-4, -2, 2, 4):
            ln.radial(t + off, 208, 214, 1.1, 110)
    # fine traces tucked in the gaps beside the dividers
    for t in (0, 90, 180, 270):
        for side in (-1, 1):
            ln.trace([(184, t + side * 3), (184, t + side * 6), (190, t + side * 8)], 1.0, 105)

    # compass scale
    ln.ring(178, 1.2, 105)
    f = font("SpaceGrotesk", 11.6 * u * K, wght=500)
    for t in range(0, 360, 10):
        if t in (170, 180, 190):  # 6 o'clock stays clear for the music or call icon
            ln.radial(t, 165, 172, 1.8, 150)
        else:
            ln.label(f"{t}\u00b0", 168.5, t, f, 178)
    for t in range(0, 360, 2):
        if t % 10 == 0:
            ln.radial(t, 154, 162, 1.5, 190)
        else:
            ln.radial(t, 156.5, 160.5, 0.9, 85)
    ln.ring(153.5, 1.1, 115)

    # trace band between brackets and scale
    for base in (0, 180):
        ln.trace([(149, base + 12), (149, base + 24), (145, base + 28), (145, base + 52)], 1.0, 100)
        ln.trace([(148, base + 80), (148, base + 68), (144.5, base + 64)], 1.0, 100)
        for t in range(base + 98, base + 134, 3):
            ln.radial(t, 145, 150 if (t - base) % 4 else 151.5, 1.0, 90)
        ln.trace([(146, base + 168), (146, base + 150), (150, base + 146), (150, base + 140)], 1.0, 100)
    for t in (90, 270):
        am.arc(146.5, t - 15, t - 4, 2.2, 215)
        am.arc(146.5, t + 4, t + 15, 2.2, 215)

    # cardinal gaps: stacked dashes and sector spokes
    for t in (0, 90, 180, 270):
        ln.radial(t, 112, 143, 1.8, 140)
        for i, off in enumerate((4, 7, 10, 13)):
            (am if t == 90 and i < 3 else ln).radial(t + off, 129, 140 - (i % 2) * 3, 2.0, 150 if i else 210)
            ln.radial(t - off, 132, 138, 1.3, 90)
    for t in (45, 135, 225, 315):
        for off in (-12, 0, 12):
            ln.radial(t + off, 109, 123, 0.9, 60)
    ln.ring(123, 0.9, 55)
    ln.ring(134, 0.9, 40)

    # central ring with minute ticks
    ln.ring(106.5, 1.8, 215)
    ln.ring(103.5, 0.8, 70)
    for i in range(60):
        big = i % 5 == 0
        ln.radial(i * 6, 95 if big else 98.5, 102, 1.6 if big else 0.9, 205 if big else 105)
    for t in (0, 90, 180, 270):
        ln.radial(t, 101, 115, 2.0, 220)
    return ln.image(halo=0.55, radius=2.6), am.image(halo=0.8, radius=3.0)


def bracket_layers(S):
    """Outer brackets (amber on one diagonal, line colour on the other) and inner bars."""
    ln, am, bars = Layer(S), Layer(S), Layer(S)
    for t, main, other in ((315, am, ln), (45, ln, am), (225, ln, am), (135, am, ln)):
        a0, a1 = t - 27, t + 27
        main.arc(139, a0, a1, 2.6, 245)
        for e in (a0 + 0.5, a1 - 0.5):
            main.radial(e, 126, 140, 2.4, 245)
        other.arc(131, a0 + 4, a1 - 4, 1.4, 150)
    for t, l in ((315, bars), (45, bars), (225, bars), (135, bars)):
        a0 = t - 24 if t in (315, 135) else t - 4
        l.arc(113.5, a0, a0 + 28, 6.0, 120)
        l.arc(119, a0, a0 + 28, 1.2, 230)
    return ln.image(halo=0.75, radius=3.2), am.image(halo=0.75, radius=3.2), bars.image(halo=0.5, radius=2.5)


def gauge_tracks(S):
    """Unlit gauge channels: a dim track with a thin casing line either side."""
    ln, am = Layer(S), Layer(S)
    for t, l in ((315, ln), (45, am), (135, ln), (225, ln)):
        a0, a1 = t - SPAN, t + SPAN
        l.arc(211, a0, a1, 5.2, 55)
        for r in (206.6, 215.4):
            l.arc(r, a0, a1, 0.9, 105)
        for e in (a0, a1):
            x, y = l.p(211, e)
            s = l.w(4.6)
            l.d.arc((x - s, y - s, x + s, y + s), (e - 180) if e == a0 else e, e if e == a0 else e + 180, fill=105, width=l.w(0.9))
    return ln.image(), am.image()


def envelope(layer, segments):
    """Fade a layer to black around the ring except near the given (centre, half width) angles."""
    n = layer.m.width // 3
    m = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(m)
    for a in range(360):
        v = 0.0
        for centre, half in segments:
            off = abs((a + 0.5 - centre + 180) % 360 - 180)
            if off < half:
                v = max(v, math.cos(off / half * math.pi / 2) ** 0.8)
        d.pieslice((-n, -n, 2 * n, 2 * n), a - 90, a - 88.8, fill=round(255 * v))
    layer.m = ImageChops.multiply(layer.m, m.resize(layer.m.size, Image.BILINEAR))
    layer.d = ImageDraw.Draw(layer.m)
    return layer


def aod_layers(S):
    """Always-on: the compass ring and brackets as a display at low power, a few glowing segments
    that fade out around the ring. Returns (line colour image, accent image)."""
    out = []
    for compass, corners in (((0, 180), (45, 225)), ((90, 270), (315, 135))):
        ring, br, bars = Layer(S), Layer(S), Layer(S)
        for t in range(0, 360, 5):
            big = t % 10 == 0
            ring.radial(t, 153.5, 164 if big else 161, 2.4 if big else 1.7, 215 if big else 150)
        ring.arc(172, 0, 360, 4.0, 150)
        envelope(ring, [(t, 34) for t in compass])
        for t in corners:
            br.arc(139, t - 27, t + 27, 4.6, 215)
            a0 = t - 24 if t in (315, 135) else t - 4
            bars.arc(113.5, a0, a0 + 28, 6.0, 95)
            bars.arc(119, a0, a0 + 28, 1.6, 150)
        envelope(br, [(t, 40) for t in corners])
        for t in corners:
            for e in (t - 26.5, t + 26.5):
                br.radial(e, 128, 140, 3.0, 130)
        m = ImageChops.lighter(ImageChops.lighter(ring.m, br.m), bars.m)
        if compass[0] == 0:  # the four sector dividers, as markers
            mk = Layer(S)
            for t in (0, 90, 180, 270):
                mk.radial(t, 199, 215, 3.4, 170)
            m = ImageChops.lighter(m, mk.m)
        lay = Layer(S)
        lay.m = m.point(lambda v: round(v * 0.74))  # the time stays the brightest thing
        im = lay.image(halo=0.8, radius=3.4)
        im.putalpha(im.getchannel("A").point(lambda v: 0 if v < 12 else v))  # faint halo falls to true black
        out.append(im)
    return out


def icon(S, kind):
    u = S / 438
    n = round(22 * u)
    m = Image.new("L", (n * 4, n * 4), 0)
    d = ImageDraw.Draw(m)
    s = n * 4 / 22

    def B(*v):
        return [x * s for x in v]
    if kind == "battery":
        d.rounded_rectangle(B(5, 4, 17, 21), radius=2 * s, outline=255, width=round(1.8 * s))
        d.rectangle(B(8.5, 1, 13.5, 4), fill=255)
        d.rectangle(B(8, 9, 14, 18), fill=255)
    elif kind == "heart":
        d.ellipse(B(2, 3.5, 12, 13.5), fill=255)
        d.ellipse(B(10, 3.5, 20, 13.5), fill=255)
        d.polygon(B(2.9, 11.6, 19.1, 11.6, 11, 20.5), fill=255)
    elif kind == "steps":
        d.ellipse(B(3, 2, 10, 13), fill=255)
        d.ellipse(B(4, 14.5, 9, 19), fill=255)
        d.ellipse(B(12, 6, 19, 17), fill=255)
        d.ellipse(B(13, 18.5, 18, 22), fill=255)
    else:  # target
        d.ellipse(B(2, 2, 20, 20), outline=255, width=round(1.8 * s))
        d.ellipse(B(6.5, 6.5, 15.5, 15.5), outline=255, width=round(1.6 * s))
        d.ellipse(B(9.3, 9.3, 12.7, 12.7), fill=255)
    out = Image.new("RGBA", (n, n), (255, 255, 255, 0))
    out.putalpha(m.resize((n, n), Image.LANCZOS))
    return out


def comet(S):
    ln = Layer(S)
    for i in range(30):
        ln.arc(106.5, -60 + i * 2, -58 + i * 2 + 0.6, 2.8, round(8 + 235 * (i / 29) ** 1.8))
    x, y = ln.p(106.5, 0)
    s = ln.w(4.2)
    ln.d.ellipse((x - s, y - s, x + s, y + s), fill=255)
    return ln.image(halo=1.1, radius=4)


# ------------------------------------------------------------ bitmap fonts

def mixed_font(name, chars, big, small, halo=0.0, radius=2.0, upper=False, track=0, pad=2):
    """White glyphs on a shared baseline. Digits and signs use `big`, letters use `small`.
    upper: lowercase names map to capital shapes, so "Fri" prints as "FRI"."""
    asc, desc = big.getmetrics()
    h = asc + desc
    images, rows = {}, []
    for ch in chars:
        shown = ch.upper() if upper else ch
        f = small if (shown.isalpha() or ch == " ") else big
        adv = max(1, round(f.getlength(shown))) + track
        W = adv + pad * 2
        m = Image.new("L", (W, h), 0)
        ImageDraw.Draw(m).text((pad + track // 2, asc), shown, font=f, fill=255, anchor="ls")
        if halo:
            b = m.filter(ImageFilter.GaussianBlur(radius)).point(lambda v: min(255, int(v * halo)))
            # fade the halo out before the cell edge, or neighbouring cells show as dark rectangles
            edge = max(1.0, pad + 3.0)
            ramp_ = Image.new("L", (W, 1))
            ramp_.putdata([round(255 * min(1.0, min(x + 0.5, W - x - 0.5) / edge)) for x in range(W)])
            m = ImageChops.screen(m, ImageChops.multiply(b, ramp_.resize((W, h))))
        im = Image.new("RGBA", (W, h), (255, 255, 255, 0))
        im.putalpha(m)
        key = f"{name}_{ord(ch):x}"
        images[key] = im
        rows.append(f'<Character name="{xml_escape(ch)}" resource="{key}" width="{W}" height="{h}"/>')
    return images, f'<BitmapFont name="{name}">' + "".join(rows) + "</BitmapFont>", h


# ------------------------------------------------------------ live elements

def tinted(res, x, y, w, h, tint, inner="", alpha=255):
    return (f'<PartImage x="{round(x)}" y="{round(y)}" width="{round(w)}" height="{round(h)}" pivotX="0.5" pivotY="0.5" '
            f'alpha="{alpha}" tintColor="{tint}">{inner}<Image resource="{res}"/></PartImage>')


def sway(sign):
    """Slow triangle-wave rock, +-7 degrees over a minute."""
    expr = f"{sign} * (abs([SECOND_MILLISECOND] - 30) - 15) * 0.47"
    return f'<Transform target="angle" value="{expr}"><Animation duration="0.1" interpolation="LINEAR" fps="30"/></Transform>'


def gauge(S, centre, frac, colour, halo, core):
    u = S / 438
    c, r = round(S / 2), 211 * u
    r = round(r)
    a0, sweep = centre - SPAN, 2 * SPAN
    end = xml_escape(f"{a0} + {sweep} * ({frac})")
    ease = '<Animation duration="0.9" interpolation="EASE_OUT"/>'

    def stroke(col, th):
        return (f'<PartDraw x="0" y="0" width="{S}" height="{S}"><Arc centerX="{c}" centerY="{c}" width="{2 * r}" height="{2 * r}" '
                f'startAngle="{a0}" endAngle="{a0}"><Transform target="endAngle" value="{end}">{ease}</Transform>'
                f'<Stroke color="{col}" thickness="{th * u:.1f}" cap="ROUND"/></Arc></PartDraw>')
    br = round(4.5 * u)
    bead = (f'<PartDraw x="0" y="0" width="{S}" height="{S}" pivotX="0.5" pivotY="0.5">'
            f'<Transform target="angle" value="{end}">{ease}</Transform>'
            f'<Ellipse x="{c - br}" y="{c - r - br}" width="{2 * br}" height="{2 * br}"><Fill color="{core}"/></Ellipse></PartDraw>')
    return stroke(halo, 9.5) + stroke(colour, 5.5) + stroke(core, 1.8) + bead


def rim_text(S, centre, template, params, tint, h, radius=187.5):
    u = S / 438
    r = radius * u
    x, y = polar(S / 2, S / 2, r, centre)
    rot = centre if (centre < 90 or centre > 270) else centre - 180
    if rot > 180:
        rot -= 360
    w = 150 * u
    p = "".join(f'<Parameter expression="{xml_escape(e)}"/>' for e in params)
    return (f'<PartText x="{round(x - w / 2)}" y="{round(y - h / 2)}" width="{round(w)}" height="{h}" pivotX="0.5" pivotY="0.5" '
            f'angle="{rot}" tintColor="{tint}"><Text align="CENTER"><BitmapFont family="tm_val" size="{h}" color="#ffffffff">'
            f'<Template>{xml_escape(template)}{p}</Template></BitmapFont></Text></PartText>')


def build(S):
    u = S / 438
    c = S / 2
    line, accent, txt, gnd, lhalo, ahalo = (cfg(i) for i in range(6))
    images, fonts = {}, []

    images["tm_ground"] = ground(S)
    images["tm_lines"], images["tm_amber"] = static_layers(S)
    images["tm_brl"], images["tm_bra"], images["tm_bars"] = bracket_layers(S)
    images["tm_trl"], images["tm_tra"] = gauge_tracks(S)
    images["tm_comet"] = comet(S)
    for k in ("battery", "target", "heart", "steps"):
        images[f"tm_i_{k}"] = icon(S, k)

    # time, date and value fonts
    def sg(px, w):
        return font("SpaceGrotesk", round(px * u), wght=w)

    def add(res):
        images.update(res[0])
        fonts.append(res[1])
        return res[2]
    th = add(mixed_font("tm_time", "0123456789:", sg(61, 600), sg(61, 600), halo=0.62, radius=3.5 * u, pad=round(5 * u), track=-round(6 * u)))
    alpha = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    dh = add(mixed_font("tm_date", "0123456789 " + alpha, sg(22, 600), sg(22, 600), halo=0.3, radius=2.5 * u, upper=True, pad=1))
    vh = add(mixed_font("tm_val", "0123456789 %-ABEGLMOPST", sg(25, 700), sg(15.5, 700), halo=0.4, radius=2 * u, pad=1))
    date_params = ["[DAY_OF_WEEK_S]", "[DAY]", "[MONTH_S]"]

    def date_text(y, h, family, tint):
        p = "".join(f'<Parameter expression="{e}"/>' for e in date_params)
        return (f'<PartText x="{round(c - 90 * u)}" y="{round(y)}" width="{round(180 * u)}" height="{h}" tintColor="{tint}">'
                f'<Text align="CENTER"><BitmapFont family="{family}" size="{h}" color="#ffffffff">'
                f'<Template>%s %d %s{p}</Template></BitmapFont></Text></PartText>')

    def clock(y, h, family, tint):
        return (f'<DigitalClock x="{round(c - 100 * u)}" y="{round(y)}" width="{round(200 * u)}" height="{h}" tintColor="{tint}">'
                f'<TimeText format="hh:mm" hourFormat="SYNC_TO_DEVICE" align="CENTER" x="0" y="0" width="{round(200 * u)}" height="{h}">'
                f'<BitmapFont family="{family}" size="{h}" color="#ffffffff"/></TimeText></DigitalClock>')

    goal_pct = "clamp(floor([STEP_COUNT] * 100 / clamp([STEP_GOAL], 1, 200000)), 0, 999)"
    step_frac = "clamp([STEP_COUNT] / clamp([STEP_GOAL], 1, 200000), 0, 1)"

    def icon_at(kind, deg, tint):
        n = images[f"tm_i_{kind}"].width
        x, y = polar(c, c, 187.5 * u, deg)
        rot = deg if (deg < 90 or deg > 270) else deg - 180
        if rot > 180:
            rot -= 360
        return (f'<PartImage x="{round(x - n / 2)}" y="{round(y - n / 2)}" width="{n}" height="{n}" pivotX="0.5" pivotY="0.5" '
                f'angle="{rot}" tintColor="{tint}"><Image resource="tm_i_{kind}"/></PartImage>')

    heart = ('<Condition><Expressions><Expression name="hr">[HEART_RATE] &gt; 0</Expression></Expressions>'
             f'<Compare expression="hr">{rim_text(S, 135, "%d BPM", ["[HEART_RATE]"], txt, vh)}</Compare>'
             f'<Default>{rim_text(S, 135, "-- BPM", [], txt, vh)}</Default></Condition>')

    # five digits are set a little smaller and further in, so the ends of the straight string clear the arc
    steps = ('<Condition><Expressions><Expression name="big">[STEP_COUNT] &gt;= 10000</Expression></Expressions>'
             f'<Compare expression="big">{rim_text(S, 225, "%d STEPS", ["[STEP_COUNT]"], txt, round(vh * 0.86), 186)}</Compare>'
             f'<Default>{rim_text(S, 225, "%d STEPS", ["[STEP_COUNT]"], txt, vh)}</Default></Condition>')

    full = (0, 0, S, S)
    active = [
        tinted("tm_ground", *full, gnd),
        tinted("tm_lines", *full, line),
        tinted("tm_amber", *full, accent),
        tinted("tm_brl", *full, line, sway(1)),
        tinted("tm_bra", *full, accent, sway(1)),
        tinted("tm_bars", *full, line, sway(-1)),
        tinted("tm_trl", *full, line),
        tinted("tm_tra", *full, accent),
        gauge(S, 315, "[BATTERY_PERCENT] / 100", line, lhalo, txt),
        gauge(S, 45, step_frac, accent, ahalo, "#ffffe9bd"),
        gauge(S, 135, "clamp(([HEART_RATE] - 40) / 140, 0, 1)", line, lhalo, txt),
        gauge(S, 225, step_frac, line, lhalo, txt),
        rim_text(S, 315, "%d%%", ["[BATTERY_PERCENT]"], txt, vh),
        rim_text(S, 45, "GOAL %d%%", [goal_pct], accent, vh),
        heart,
        steps,
        icon_at("battery", 315 - 30, line),
        icon_at("target", 45 + 30, accent),
        icon_at("heart", 135 - 31, line),
        icon_at("steps", 225 + 31, line),
        tinted("tm_comet", *full, accent, SECOND_GLIDE),
        clock(c - th / 2 - 16 * u, th, "tm_time", txt),
        date_text(c + 21 * u, dh, "tm_date", txt),
    ]

    images["tm_aodc"], images["tm_aoda"] = aod_layers(S)
    # the same digits and date in the same places, a step dimmer (line colour instead of the pale text)
    ambient = [
        tinted("tm_aodc", *full, line),
        tinted("tm_aoda", *full, accent),
        clock(c - th / 2 - 16 * u, th, "tm_time", line),
        date_text(c + 21 * u, dh, "tm_date", line),
    ]

    configs, strings = theme_config(THEMES)
    scene = group("active", S, active, mode="active") + group("ambient", S, ambient, mode="ambient")
    spec = {"images": images, "scene": scene, "bitmap_fonts": "".join(fonts), "configs": configs,
            "strings": strings, "preview": Image.new("RGBA", (S, S), (0, 0, 0, 255))}
    import mock_face
    spec["preview"] = mock_face.render("telemetry", S, "10:08:32", spec=spec).convert("RGB")
    return spec
