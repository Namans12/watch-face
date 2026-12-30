"""Rose Window Digital: the same gothic stained-glass dial, with the time set in big engraved
antique-gold numerals (a bevelled gold rim around a deep emerald glass fill, like leaded letters),
the day / date / month in gold capitals beneath it and battery and heart rate with small icons.
Live: time, date, battery %, heart rate; the glowing mint arcs on the outer band are battery
(left) and steps toward the goal (right). A slow soft shimmer drifts across the glass.
Ambient: the same window by moonlight, dim behind the time, under solid gold numerals, with the date."""
from faces.lib import *
from faces.rosewindow import (bake_track, dial_plain, gems_overlay, lit_arc, night_part, night_window, sheen,
                              _metal)

NAME = "Rose Window Digital"
CLOCK = "DIGITAL"

GOLD_TXT = ((236, 222, 178), (166, 142, 90))      # date / info lettering, top to bottom


def _shadow(layer, dx, dy, blur, alpha):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, alpha), (dx, dy), layer.getchannel("A"))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    sh.alpha_composite(layer)
    return sh


def _diamond(d, cx, cy, hw, hh):
    d.polygon([(cx, cy - hh), (cx + hw, cy), (cx, cy + hh), (cx - hw, cy)], fill=255)


DAYS = ("SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT")
MONTHS = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")


# ---------------------------------------------------------------- engraved gold numerals

def engraved_font(name, px, chars="0123456789:", xs=0.84, k=3, rim=3.0):
    """Bitmap font of leaded-letter numerals: a bevelled antique-gold rim around translucent emerald
    glass, with a dark halo and drop shadow. The colon is two gold diamonds.
    Returns (images, xml, glyph height, digit_top, digit_bottom)."""
    fnt = font("Fraunces", px * k, wght=760, opsz=30, soft=0)
    asc, desc = fnt.getmetrics()
    h = int(math.ceil((asc + desc) / k))
    t, b = fnt.getbbox("0123456789")[1], fnt.getbbox("0123456789")[3]
    pad = 4
    imgs, rows = {}, []
    for ch in chars:
        if ch == ":":
            adv = 20 + pad * 2
        else:
            adv = int(round(fnt.getlength(ch) * xs / k)) + pad * 2
        W, H = adv * k, h * k
        m = Image.new("L", (W, H), 0)
        if ch == ":":
            md = ImageDraw.Draw(m)
            mid = (t + b) / 2
            hh_ = (b - t) * 0.1
            _diamond(md, W / 2, mid - (b - t) * 0.17, hh_ * 0.78, hh_)
            _diamond(md, W / 2, mid + (b - t) * 0.17, hh_ * 0.78, hh_)
        else:
            raw = Image.new("L", (int(fnt.getlength(ch)) + 8, H), 0)
            ImageDraw.Draw(raw).text((4, 0), ch, font=fnt, fill=255)
            raw = raw.resize((max(1, int(raw.width * xs)), H), Image.LANCZOS)
            m.paste(raw, ((W - raw.width) // 2, 0))
        er = int(rim * k)
        inner = m.filter(ImageFilter.MinFilter(2 * er + 1))
        if ch == ":":
            inner = m.filter(ImageFilter.MinFilter(2 * int(1.2 * k) + 1))
        ring = ImageChops.subtract(m, inner)
        body = _metal(ring, k, base=0.5, sigma=0.7)
        glyph = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        # emerald glass inside, slightly lighter toward the top, with an inner shade under the rim
        glass = vgrad(W, H, t, b, "#2f9474", "#0c3a2c")
        shade = inner.filter(ImageFilter.GaussianBlur(1.6 * k))
        glass = Image.composite(glass, Image.new("RGB", (W, H), (4, 22, 16)), ImageChops.multiply(shade, Image.new("L", (W, H), 255)).point(lambda v: min(255, v * 2)))
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gl.paste(glass, (0, 0), inner.point(lambda v: v * 175 // 255))
        glyph.alpha_composite(gl)
        # dark seam between rim and glass
        seam = ImageChops.subtract(inner.filter(ImageFilter.MaxFilter(2 * int(0.7 * k) + 1)), inner)
        glyph.paste((14, 10, 4), (0, 0), seam.point(lambda v: v * 200 // 255))
        glyph.paste(body, (0, 0), ring)
        # thin bright edge along the top of the rim
        topl = ImageChops.subtract(m, ImageChops.offset(m, 0, k))
        glyph.paste((255, 244, 206), (0, 0), ImageChops.multiply(topl, ring).point(lambda v: v * 150 // 255))
        halo = m.filter(ImageFilter.MaxFilter(2 * k + 1)).filter(ImageFilter.GaussianBlur(2.0 * k))
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        out.paste((0, 0, 0, 255), (0, 0), halo.point(lambda v: v * 150 // 255))
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sh.paste((0, 0, 0, 255), (int(1.2 * k), int(2.4 * k)), m.filter(ImageFilter.GaussianBlur(1.6 * k)).point(lambda v: v * 200 // 255))
        out.alpha_composite(sh)
        out.alpha_composite(glyph)
        out = out.convert("RGBa").resize((adv, h), Image.LANCZOS).convert("RGBA")
        key = f"{name}_{ord(ch):x}"
        imgs[key] = out
        rows.append(f'<Character name="{xml_escape(ch)}" resource="{key}" width="{adv}" height="{h}"/>')
    xml = f'<BitmapFont name="{name}">\n      ' + "\n      ".join(rows) + "\n    </BitmapFont>"
    return imgs, xml, h, t // k, b // k


def gold_digits(name, px, chars="0123456789:", xs=0.84, k=3):
    """Ambient digits: the same shapes, size and advances as engraved_font, filled with solid antique gold
    lit from the upper left. Returns (images, xml, glyph height, digit_top, digit_bottom)."""
    fnt = font("Fraunces", px * k, wght=760, opsz=30, soft=0)
    asc, desc = fnt.getmetrics()
    h = int(math.ceil((asc + desc) / k))
    t, b = fnt.getbbox("0123456789")[1], fnt.getbbox("0123456789")[3]
    pad = 4
    imgs, rows = {}, []
    for ch in chars:
        adv = (20 if ch == ":" else int(round(fnt.getlength(ch) * xs / k))) + pad * 2
        W, H = adv * k, h * k
        m = Image.new("L", (W, H), 0)
        if ch == ":":
            md = ImageDraw.Draw(m)
            mid = (t + b) / 2
            hh_ = (b - t) * 0.1
            _diamond(md, W / 2, mid - (b - t) * 0.17, hh_ * 0.78, hh_)
            _diamond(md, W / 2, mid + (b - t) * 0.17, hh_ * 0.78, hh_)
        else:
            raw = Image.new("L", (int(fnt.getlength(ch)) + 8, H), 0)
            ImageDraw.Draw(raw).text((4, 0), ch, font=fnt, fill=255)
            raw = raw.resize((max(1, int(raw.width * xs)), H), Image.LANCZOS)
            m.paste(raw, ((W - raw.width) // 2, 0))
        fill = vgrad(W, H, t, b, "#e8d296", "#b39a5c").convert("RGBA")
        fill = Image.blend(fill, _metal(m, k, base=0.72, sigma=0.8).convert("RGBA"), 0.35)
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        out.paste((0, 0, 0, 255), (0, 0), m.filter(ImageFilter.MaxFilter(2 * k + 1)).filter(ImageFilter.GaussianBlur(2.0 * k)))
        out.paste(fill, (0, 0), m)
        out = out.convert("RGBa").resize((adv, h), Image.LANCZOS).convert("RGBA")
        key = f"{name}_{ord(ch):x}"
        imgs[key] = out
        rows.append(f'<Character name="{xml_escape(ch)}" resource="{key}" width="{adv}" height="{h}"/>')
    xml = f'<BitmapFont name="{name}">\n      ' + "\n      ".join(rows) + "\n    </BitmapFont>"
    return imgs, xml, h, t // k, b // k


def night_dial(S, time_cy, date_cy, spark_x):
    """The moonlit window with its centre shaded so the numerals stay the brightest thing."""
    win = night_window(S)
    shade = Image.new("L", (S, S), 255)
    d = ImageDraw.Draw(shade)
    d.ellipse([S * 0.17, time_cy - S * 0.115, S * 0.83, time_cy + S * 0.115], fill=70)
    d.ellipse([S * 0.24, date_cy - S * 0.055, S * 0.76, date_cy + S * 0.055], fill=60)
    shade = shade.filter(ImageFilter.GaussianBlur(S * 0.04))
    win = ImageChops.multiply(win, Image.merge("RGB", [shade] * 3))
    lum = win.convert("L").point(lambda v: 0 if v < 9 else 255)
    out = Image.composite(win, Image.new("RGB", (S, S)), lum).convert("RGBA")
    k = 4
    lay = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for sx in (-spark_x, spark_x):
        sparkle(d, (S / 2 + sx) * k, date_cy * k, S * 0.016 * k, (150, 136, 98, 255))
    out.alpha_composite(lay.convert("RGBa").resize((S, S), Image.LANCZOS).convert("RGBA"))
    return out


# ---------------------------------------------------------------- small-caps lettering

def caps_font(name, px, k=4, wght=560, extra=""):
    """Gold capitals for the date and readouts. Lower-case letters map to the capital glyph, so the
    watch's "Fri 18 Dec" reads FRI 18 DEC. Returns (images, xml, glyph height, cap_top, cap_bottom)."""
    fnt = font("Fraunces", px * k, wght=wght, opsz=72, soft=0)
    asc, desc = fnt.getmetrics()
    h = int(math.ceil((asc + desc) / k))
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 %.:-" + extra
    cb = fnt.getbbox("H")
    ct, cbm = cb[1], cb[3]
    pad = 1
    imgs, rows = {}, []
    for ch in chars:
        src = ch.upper()
        if ch == " ":
            adv = int(px * 0.26)
        else:
            adv = int(round(fnt.getlength(src) / k)) + pad * 2
        W, H = adv * k, h * k
        m = Image.new("L", (W, H), 0)
        if ch != " ":
            ImageDraw.Draw(m).text((pad * k, 0), src, font=fnt, fill=255)
        glyph = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if ch != " ":
            col = vgrad(W, H, ct, cbm, "#%02x%02x%02x" % GOLD_TXT[0], "#%02x%02x%02x" % GOLD_TXT[1])
            e = m.filter(ImageFilter.GaussianBlur(0.55 * k)).filter(ImageFilter.Kernel((3, 3), [-2, -1, 0, -1, 0, 1, 0, 1, 2], scale=1, offset=128))
            lit = e.point(lambda v: max(0, min(255, (v - 128) * 3)))
            drk = e.point(lambda v: max(0, min(255, (128 - v) * 3)))
            col = Image.composite(Image.new("RGB", (W, H), (255, 250, 226)), col, lit.point(lambda v: v * 3 // 5))
            col = Image.composite(Image.new("RGB", (W, H), (60, 46, 20)), col, drk.point(lambda v: v * 3 // 5))
            glyph.paste(col, (0, 0), m)
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if ch != " ":
            halo = m.filter(ImageFilter.MaxFilter(2 * k + 1)).filter(ImageFilter.GaussianBlur(1.6 * k))
            out.paste((0, 0, 0, 255), (0, 0), halo.point(lambda v: v * 190 // 255))
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            sh.paste((0, 0, 0, 255), (int(0.8 * k), int(1.4 * k)), m.filter(ImageFilter.GaussianBlur(0.9 * k)).point(lambda v: v * 230 // 255))
            out.alpha_composite(sh)
        out.alpha_composite(glyph)
        out = out.convert("RGBa").resize((adv, h), Image.LANCZOS).convert("RGBA")
        key = f"{name}_{ord(ch):x}"
        imgs[key] = out
        rows.append(f'<Character name="{xml_escape(ch)}" resource="{key}" width="{adv}" height="{h}"/>')
    xml = f'<BitmapFont name="{name}">\n      ' + "\n      ".join(rows) + "\n    </BitmapFont>"
    return imgs, xml, h, ct // k, cbm // k


# ---------------------------------------------------------------- baked dial furniture

def _soft_ellipse(S, cx, cy, rx, ry, alpha, blur):
    k = 2
    m = Image.new("L", (S * k, S * k), 0)
    ImageDraw.Draw(m).ellipse([(cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k], fill=alpha)
    m = m.resize((S, S), Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur))
    return m


def sparkle(d, cx, cy, r, fill):
    pts = []
    for i in range(8):
        a = math.radians(i * 45 - 90)
        rr = r if i % 2 == 0 else r * 0.28
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)


def battery_icon(d, x, cy, w, h, col, fill_frac=0.84):
    """Outline cell with a nub and a gold fill (drawn on a supersampled draw context, coordinates already scaled)."""
    top, bot = cy - h / 2, cy + h / 2
    d.rounded_rectangle([x, top, x + w, bot], radius=h * 0.22, outline=col, width=max(1, round(h * 0.13)))
    d.rectangle([x + w + h * 0.1, cy - h * 0.2, x + w + h * 0.28, cy + h * 0.2], fill=col)
    pad = h * 0.22
    d.rounded_rectangle([x + pad, top + pad, x + pad + (w - 2 * pad) * fill_frac, bot - pad], radius=h * 0.08, fill=col)


def heart_icon(d, cx, cy, s, col, dark):
    """Heart with a pulse line through it."""
    pts = []
    for i in range(60):
        t = i / 60 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * s / 34, cy + (y + 1) * s / 34))
    d.polygon(pts, fill=col)
    lw = max(1, round(s * 0.07))
    zz = [(-0.26, 0.02), (-0.11, 0.02), (-0.03, -0.20), (0.06, 0.20), (0.14, 0.0), (0.27, 0.0)]
    d.line([(cx + a * s, cy + b * s) for a, b in zz], fill=dark, width=lw, joint="curve")


def furniture(S, c, y_date, y_row, spark_x):
    """Soft dark plates under the lettering and the sparkles beside the date."""
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    plates = [(c, S * 0.492, S * 0.33, S * 0.125, 105, 16),     # under the time
              (c, y_date, S * 0.29, S * 0.043, 80, 8),          # under the date
              (c, y_row, S * 0.3, S * 0.05, 140, 8)]           # under the readouts
    for cx, cy, rx, ry, al, bl in plates:
        m = _soft_ellipse(S, cx, cy, rx, ry, al, bl)
        out.paste((0, 6, 4, 255), (0, 0), m)
    k = 4
    lay = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for sx in (-spark_x, spark_x):
        sparkle(d, (c + sx) * k, y_date * k, S * 0.016 * k, (214, 196, 146, 255))
    lay = lay.convert("RGBa").resize((S, S), Image.LANCZOS).convert("RGBA")
    out.alpha_composite(_shadow(lay, 1, 1, 1.0, 150))
    return out


def row_icons(icon_h):
    """The battery and heart icons, each centred on its own small canvas so they can move with their values."""
    k = 4
    gold = (214, 196, 146, 255)
    out = {}
    for key, w in (("ic_batt", round(icon_h * 1.85) + 2), ("ic_heart", round(icon_h * 1.1) + 2)):
        h = icon_h + 4
        lay = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        if key == "ic_batt":
            battery_icon(d, 1 * k, h / 2 * k, icon_h * 1.55 * k, icon_h * 0.9 * k, gold)
        else:
            heart_icon(d, w / 2 * k, h / 2 * k, icon_h * 1.05 * k, gold, (22, 40, 30, 255))
        lay = lay.convert("RGBa").resize((w, h), Image.LANCZOS).convert("RGBA")
        out[key] = _shadow(lay, 1, 1, 1.0, 150)
    return out


def info_row(S, c, row_cy, cap_mid, isize, icons, adv):
    """Battery and heart rate as two icon+value pairs, the whole row centred. A Condition picks the layout by
    the number of digits of each value."""
    u = S / 438
    gap, between = 6 * u, 18 * u
    digit = sum(adv[ch] for ch in "0123456789") / 10

    def run(t):
        return sum(digit if ch == "0" else adv[ch] for ch in t)

    def val(x, w, tmpl, params):
        bw = w + 12 * u
        return text(x + w / 2 - bw / 2, row_cy - cap_mid, bw, isize, tmpl, params, size=isize, color="#ddd0aa",
                    family="rwi", bitmap=True)

    def icon(key, x):
        im = icons[key]
        return part_image(key, x, row_cy - im.height / 2, im.width, im.height)

    def row(nb, nh):
        wb, wh = run("0" * nb + "%"), run("0" * (nh or 2) + " BPM") if nh else run("-- BPM")
        ib, ih = icons["ic_batt"].width, icons["ic_heart"].width
        x = c - (ib + gap + wb + between + ih + gap + wh) / 2
        xv = x + ib + gap
        xh = xv + wb + between
        hr = val(xh + ih + gap, wh, "%s BPM", ["[HEART_RATE]"]) if nh else val(xh + ih + gap, wh, "-- BPM", [])
        return icon("ic_batt", x) + val(xv, wb, "%s%%", ["[BATTERY_PERCENT]"]) + icon("ic_heart", xh) + hr

    batt = [(1, "[BATTERY_PERCENT] < 10"), (2, "[BATTERY_PERCENT] < 100"), (3, "[BATTERY_PERCENT] >= 100")]
    heart = [(0, "[HEART_RATE] <= 0"), (2, "[HEART_RATE] > 0 && [HEART_RATE] < 100"), (3, "[HEART_RATE] >= 100")]
    ex, cmps = [], []
    for nb, eb in batt:
        for nh, eh in heart:
            ex.append(f'<Expression name="b{nb}h{nh}">{xml_escape(f"{eb} && {eh}")}</Expression>')
            cmps.append(f'<Compare expression="b{nb}h{nh}">{row(nb, nh)}</Compare>')
    return (f'<Condition><Expressions>{"".join(ex)}</Expressions>{"".join(cmps)}'
            f'<Default>{row(2, 2)}</Default></Condition>')


def preview_img(S, imgs, fonts, time_s="06:14"):
    out = imgs["dial"].convert("RGBA")
    out.alpha_composite(imgs["furniture"])
    return out.convert("RGB")


def build(S):
    c = S / 2
    plain = dial_plain(S)
    base = bake_track(plain, S)
    imgs = {"dial": base, "gems": gems_overlay(S, plain), "sheen": sheen(S)}

    tpx = round(S * 0.205)
    ti, tx, tsize, tt, tb = engraved_font("rwt", tpx)
    imgs.update(ti)
    dpx = round(S * 0.057)
    di, dx, dsize, dct, dcb = caps_font("rwd", dpx)
    imgs.update(di)
    ipx = round(S * 0.047)
    ii, ix, isize, ict, icb = caps_font("rwi", ipx, wght=520)
    imgs.update(ii)
    ai, ax, asize, at, ab = gold_digits("rwa", tpx)
    imgs.update(ai)
    for ch in "".join(sorted(set("".join(DAYS + MONTHS)))) + "0123456789 ":
        imgs[f"rwn_{ord(ch):x}"] = night_part(imgs[f"rwd_{ord(ch):x}"], 0.66)
    for ch in "".join(sorted(set("".join(DAYS + MONTHS).lower()))):
        imgs[f"rwn_{ord(ch):x}"] = night_part(imgs[f"rwd_{ord(ch):x}"], 0.66)

    time_cy = c - S * 0.008
    ty = time_cy - (tt + tb) / 2
    tya = time_cy - (at + ab) / 2
    nx = dx.replace('"rwd"', '"rwn"').replace('"rwd_', '"rwn_')
    # only the glyphs the date uses have a night copy
    nx = "\n".join(line for line in nx.split("\n") if "resource=" not in line or line.split('resource="')[1].split('"')[0] in imgs)
    date_cy = S * 0.634
    row_cy = S * 0.755                       # clear of the bottom notification icon
    icon_h = round(S * 0.046)
    # sparkles just clear of the widest date the watch can show
    dadv = {ch: im.width for ch, im in ((ch, di[f"rwd_{ord(ch):x}"]) for ch in set("".join(DAYS + MONTHS) + "0123456789 "))}
    widest = (max(sum(dadv[ch] for ch in d) for d in DAYS) + max(sum(dadv[ch] for ch in m) for m in MONTHS)
              + max(sum(dadv[ch] for ch in str(n)) for n in range(1, 32)) + 2 * dadv[" "])
    imgs["furniture"] = furniture(S, c, date_cy, row_cy, widest / 2 + S * 0.026)
    icons = row_icons(icon_h)
    imgs.update(icons)
    iadv = {ch: ii[f"rwi_{ord(ch):x}"].width for ch in "0123456789 %-BPM"}
    # pre-compose furniture into the dial (it is static); keep one image for the draw order
    dial = imgs["dial"].convert("RGBA")
    dial.alpha_composite(imgs.pop("furniture"))
    imgs["dial"] = dial.convert("RGB")

    imgs["aod"] = night_dial(S, time_cy, date_cy, widest / 2 + S * 0.026)

    date = text(c - S * 0.3, date_cy - dsize / 2 + (dsize * 0.0), S * 0.6, dsize, "%s %s %s",
                ["[DAY_OF_WEEK_S]", "[DAY]", "[MONTH_S]"], size=dsize, color="#ddd0aa", family="rwd", bitmap=True)
    date_aod = date.replace('family="rwd"', 'family="rwn"')
    row = info_row(S, c, row_cy, (ict + icb) / 2, isize, icons, iadv)
    shimmer = "([MINUTE] * 60 + [SECOND]) * 0.3"
    scene = "\n    ".join([
        group("active", S, [
            full_image("dial", S),
            full_image("sheen", S, f'<Transform target="angle" value="{shimmer}"/>'),
            lit_arc(S, 210, "210 + 90 * clamp([BATTERY_PERCENT] / 100, 0, 0.995)", name="battery"),
            lit_arc(S, 60, "60 + 90 * clamp([STEP_COUNT] / ([STEP_GOAL] + 1), 0, 0.995)", name="steps"),
            full_image("gems", S),
            time_text("hh:mm", 0, ty, S, tsize, "rwt", tsize),
            date, row,
        ], "active"),
        group("ambient", S, [
            full_image("aod", S),
            time_text("hh:mm", 0, tya, S, asize, "rwa", asize),
            date_aod,
        ], "ambient"),
    ])
    prev = imgs["dial"].convert("RGBA")
    # picker thumbnail: dial plus the time drawn from the same glyphs
    glyphs = [imgs[f"rwt_{ord(ch):x}"] for ch in "06:14"]
    x = c - sum(g.width for g in glyphs) / 2
    for g in glyphs:
        prev.alpha_composite(g, (round(x), round(ty)))
        x += g.width
    return {"images": imgs, "scene": scene, "bitmap_fonts": "\n    ".join([tx, dx, ix, ax, nx]), "preview": prev.convert("RGB")}
