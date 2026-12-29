"""Knit: a cosy knitted jumper as the whole face. Every pixel sits on one exact stockinette grid of
twisted V stitches: a ribbed neckline, a yoke of snowflakes, a wide intarsia panel with the time
knitted in big cream stitches, little hearts, a sewn-on leather date label, a knitted battery that
fills stitch by stitch and a ribbed hem. A golden stitch steps along the row above the time once a
second. Colourways (Cranberry, Forest, Oatmeal) re-dye the yarns live."""
from faces.lib import *

NAME = "Knit"
CLOCK = "DIGITAL"

# body, time panel, motif, accent yarns
THEMES = [
    ("Cranberry", ["#a3243a", "#4f0f22", "#f1e4c8", "#3f7d58"]),
    ("Forest", ["#2f6244", "#15301f", "#efe4c6", "#c65a40"]),
    ("Oatmeal", ["#d6c6a6", "#43332b", "#7b4d36", "#a8432f"]),
]
ROLES = ["body", "panel", "motif", "accent"]
CREAM = (246, 237, 214)
GOLD = (255, 205, 84)

SNOW = ["...XX...", ".X.XX.X.", "..X..X..", "XX.XX.XX", "XX.XX.XX", "..X..X..", ".X.XX.X.", "...XX..."]
SMALL_SNOW = ["..XX..", "X.XX.X", ".X..X.", ".X..X.", "X.XX.X", "..XX.."]
HEART = [".X..X.", "XXXXXX", "XXXXXX", ".XXXX.", "..XX.."]
_SIDES = ["XX..XX"] * 8
DIGITS = {
    "0": [".XXXX.", "XXXXXX"] + _SIDES + ["XXXXXX", ".XXXX."],
    "1": ["..XX..", ".XXX..", "XXXX.."] + ["..XX.."] * 7 + ["XXXXXX"] * 2,
    "2": [".XXXX.", "XXXXXX", "XX..XX", "....XX", "....XX", "...XXX", "..XXX.", ".XXX..", "XXX...", "XX....", "XXXXXX", "XXXXXX"],
    "3": ["XXXXX.", "XXXXXX", "....XX", "....XX", "...XXX", ".XXXX.", ".XXXXX", "....XX", "....XX", "....XX", "XXXXXX", "XXXXX."],
    "4": ["...XX.", "..XXX.", "..XXX.", ".XXXX.", ".X.XX.", "XX.XX.", "XX.XX.", "XXXXXX", "XXXXXX", "...XX.", "...XX.", "...XX."],
    "5": ["XXXXXX", "XXXXXX", "XX....", "XX....", "XXXXX.", "XXXXXX", "....XX", "....XX", "....XX", "XX..XX", "XXXXXX", ".XXXX."],
    "6": ["..XXX.", ".XXXX.", "XXX...", "XX....", "XXXXX.", "XXXXXX", "XX..XX", "XX..XX", "XX..XX", "XX..XX", "XXXXXX", ".XXXX."],
    "7": ["XXXXXX", "XXXXXX", "....XX", "....XX", "...XX.", "...XX.", "..XX..", "..XX..", "..XX..", ".XX...", ".XX...", ".XX..."],
    "8": [".XXXX.", "XXXXXX", "XX..XX", "XX..XX", "XXXXXX", ".XXXX.", "XXXXXX", "XX..XX", "XX..XX", "XX..XX", "XXXXXX", ".XXXX."],
    "9": [".XXXX.", "XXXXXX", "XX..XX", "XX..XX", "XX..XX", "XXXXXX", ".XXXXX", "....XX", "....XX", "...XXX", ".XXXX.", ".XXX.."],
}


def grid(S):
    """Stitch width and height. Column and row boundaries pass through the centre of the dial."""
    return round(12 * S / 438), round(10 * S / 438)


def stitch(cw, ch, seed, k=8, rib=1.0):
    """One knit V as greyscale + alpha, cw x 1.5ch: two plied loops of yarn leaning into each other."""
    W, H = cw * k, int(ch * 1.5 * k)
    im = Image.new("LA", (W, H), (0, 0))
    px = im.load()
    rnd = random.Random(seed)
    phase, gain = rnd.random(), rnd.uniform(0.95, 1.04) * rib
    legs = []
    for side in (-1, 1):
        x0, y0 = (0.5 + side * 0.27) * W, 0.22 * ch * k
        x1, y1 = (0.5 + side * 0.09) * W, 1.19 * ch * k
        dx, dy = x1 - x0, y1 - y0
        n = math.hypot(dx, dy)
        legs.append(((x0 + x1) / 2, (y0 + y1) / 2, dx / n, dy / n, n / 2 + 0.17 * ch * k, 0.245 * W, side))
    for y in range(H):
        for x in range(W):
            for cx, cy, ux, uy, hl, hw, side in legs:
                t = ((x - cx) * ux + (y - cy) * uy) / hl
                u = ((x - cx) * -uy + (y - cy) * ux) / hw
                e = u * u + abs(t) ** 2.6
                if e >= 1:
                    continue
                round_ = math.sqrt(max(0.0, 1 - u * u / max(1e-3, 1 - abs(t) ** 2.6)))
                lit = 0.62 + 0.36 * round_ - 0.07 * u * (-1 if uy > 0 else 1) - 0.14 * max(0.0, t) ** 3 - 0.06 * max(0.0, -t) ** 3
                ply = math.sin((t * 1.9 + u * side * 0.75 + phase) * math.tau)
                lit += 0.085 * ply * (0.4 + 0.6 * round_) + (0.035 if side < 0 else -0.025)
                v = int(max(0, min(255, 250 * lit * gain)))
                a = int(255 * min(1.0, (1 - e) * 5))
                old = px[x, y]
                if a >= old[1]:
                    px[x, y] = (v, a)
    return im.resize((cw, round(ch * 1.5)), Image.LANCZOS)


def fuzz(layer, S, seed, n, alpha):
    """Stray fibres lifted off the yarn, only where there already is yarn."""
    rnd = random.Random(seed)
    src = layer.load()
    lay, d = canvas(S)
    for _ in range(n):
        x, y = rnd.uniform(1, S - 2), rnd.uniform(1, S - 2)
        r, g, b, a = src[int(x), int(y)]
        if a < 200:
            continue
        ang, L = rnd.uniform(0, math.tau), rnd.uniform(1.5, 4.5) * S / 438
        col = tuple(min(255, int(v * 1.25) + 18) for v in (r, g, b))
        mx, my = x + math.cos(ang) * L * 0.55, y + math.sin(ang) * L * 0.55
        ex, ey = mx + math.cos(ang + 0.9) * L * 0.45, my + math.sin(ang + 0.9) * L * 0.45
        d.line([x * SS, y * SS, mx * SS, my * SS, ex * SS, ey * SS], fill=col + (alpha,), width=2)
    layer.alpha_composite(down(lay, S))
    return layer


def fabric(S):
    """Role and shading of every stitch: {(col, row): (role, rib factor)}, indices counted from the centre."""
    cw, ch = grid(S)
    c = S // 2
    nx, ny = c // cw + 1, c // ch + 1
    cells = {(i, j): ["body", 1.0] for i in range(-nx, nx) for j in range(-ny, ny)}

    def put(i, j, role):
        if (i, j) in cells:
            cells[i, j][0] = role

    def motif(pat, i0, j0, role="motif"):
        for dj, line in enumerate(pat):
            for di, v in enumerate(line):
                if v == "X":
                    put(i0 + di, j0 + dj, role)

    for i in range(-nx, nx):
        for j in range(-7, 7):
            put(i, j, "panel")
        if i % 2 == 0:
            put(i, -9, "accent")
            put(i, 17, "accent")
        put(i, 7, "accent")
    # one large flake with a half-size one either side, and a small heart beside each end of the battery
    motif(SNOW, -4, -17)
    for i0 in (-13, 7):
        motif(SMALL_SNOW, i0, -16)
    for i0 in (-14, 8):
        motif(HEART, i0, 10)
    # ribbed neckline and hem: paired knit and purl columns
    for (i, j), cell in cells.items():
        x, y = (i + 0.5) * cw, (j + 0.5) * ch
        neck = y < -S * 0.405 + (x / S) ** 2 * S * 0.34
        hem = y > S * 0.416 - (x / S) ** 2 * S * 0.10
        if neck or hem:
            cell[0] = "body"
            cell[1] = 1.02 if (i // 2) % 2 == 0 else 0.62
    return cells


def yarns(S):
    """One greyscale layer per yarn role, plus the seam shading (all static)."""
    cw, ch = grid(S)
    c = S // 2
    sprites = {rib: [stitch(cw, ch, 31 + v, rib=rib) for v in range(6)] for rib in (1.0, 1.02, 0.62)}
    cells = fabric(S)
    layers = {r: Image.new("RGBA", (S, S), (0, 0, 0, 0)) for r in ROLES}
    rnd = random.Random(4)
    # the dark hollow between stitches, in each cell's own yarn
    for (i, j), (role, rib) in cells.items():
        v = int(118 * min(1.0, rib))
        ImageDraw.Draw(layers[role]).rectangle([c + i * cw, c + j * ch, c + (i + 1) * cw - 1, c + (j + 1) * ch - 1], fill=(v, v, v, 255))
    for (i, j), (role, rib) in sorted(cells.items(), key=lambda kv: -kv[0][1]):
        sp = sprites[rib][rnd.randrange(6)].convert("RGBA")
        x, y = c + i * cw, c + j * ch - round(ch * 0.2)
        for r in ROLES:  # yarn laid over a neighbour of another colour must hide it
            if r != role:
                lay = layers[r]
                box = (max(0, x), max(0, y), min(S, x + sp.width), min(S, y + sp.height))
                if box[2] > box[0] and box[3] > box[1]:
                    part = lay.crop(box)
                    cover = sp.getchannel("A").crop((box[0] - x, box[1] - y, box[2] - x, box[3] - y))
                    part.putalpha(ImageChops.multiply(part.getchannel("A"), ImageChops.invert(cover)))
                    lay.paste(part, box[:2])
        layers[role].alpha_composite(sp, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
    for n, r in enumerate(ROLES):
        fuzz(layers[r], S, 70 + n, 5200 if r in ("body", "panel") else 1200, 105)

    # soft light from the upper left, a rounded body and the two seams
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    px = sh.load()
    for y in range(S):
        for x in range(S):
            dx, dy = (x + 0.5 - S / 2) / (S / 2), (y + 0.5 - S / 2) / (S / 2)
            r = math.hypot(dx, dy)
            dark = 0.55 * max(0.0, r - 0.66) ** 1.6 * 2.2 + 0.10 * max(0.0, (dx + dy) * 0.7)
            light = 0.10 * max(0.0, 1 - math.hypot(dx + 0.45, dy + 0.55) / 0.9) ** 1.5
            v = light - dark
            px[x, y] = (255, 244, 225, int(255 * v)) if v > 0 else (0, 0, 0, int(255 * min(0.8, -v)))
    seam = Image.new("L", (S * 2, S * 2), 0)
    sd = ImageDraw.Draw(seam)
    for fn in (lambda x: -S * 0.405 + (x / S) ** 2 * S * 0.34, lambda x: S * 0.416 - (x / S) ** 2 * S * 0.10):
        sd.line([(x * 2, (S / 2 + fn(x - S / 2)) * 2) for x in range(0, S + 1, 4)], fill=150, width=7)
    out = tint(seam.resize((S, S), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.4)), (0, 0, 0))
    out.alpha_composite(sh)
    return layers, out


def knitted(pattern, cw, ch, colour, sprites, pad_w, seed=0, shadow_=True):
    """A block of contrast stitches on the grid; returns an RGBA image pad_w stitches wide."""
    rows = len(pattern)
    lift = round(ch * 0.2)
    W, H = pad_w * cw, rows * ch + 2 * lift + round(ch * 0.5)
    body = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rnd = random.Random(seed)
    # packed yarn behind neighbouring stitches, so a stroke reads as one solid shape
    hollow = tuple(int(m * 0.66) for m in colour)
    bd = ImageDraw.Draw(body)
    for j, line in enumerate(pattern):
        for i, v in enumerate(line):
            if v != "X":
                continue
            right = i + 1 < len(line) and line[i + 1] == "X"
            below = j + 1 < rows and pattern[j + 1][i] == "X"
            x, y = i * cw, j * ch + lift
            bd.rectangle([x + (0 if i and line[i - 1] == "X" else 2), y, x + cw - (1 if right else 3), y + ch - (1 if below else 2)], fill=hollow + (255,))
    for j in range(rows - 1, -1, -1):
        for i, v in enumerate(pattern[j]):
            if v != "X":
                continue
            sp = sprites[rnd.randrange(len(sprites))]
            l, a = sp.split()
            col = tint(a, Image.merge("RGB", [l.point(lambda q, m=m: min(255, int((q * 0.8 + 52) * m / 255))) for m in colour]))
            body.alpha_composite(col, (i * cw, j * ch))
    if not shadow_:
        return body
    al = body.getchannel("A")
    moved = Image.new("L", (W, H), 0)
    moved.paste(al, (1, 3))
    out = tint(moved.filter(ImageFilter.GaussianBlur(1.6)).point(lambda v: v * 3 // 5), (0, 0, 0))
    out.alpha_composite(body)
    return out


def digit_glyphs(name, cw, ch, sprites):
    """Bitmap font of stitched digits: 6 stitches wide in a 7 stitch advance, 12 rows high."""
    imgs, rows = {}, []
    for n, (c, pat) in enumerate(DIGITS.items()):
        im = knitted(pat, cw, ch, CREAM, sprites, 7, seed=n)
        key = f"{name}_{ord(c):x}"
        imgs[key] = im
        rows.append(f'<Character name="{c}" resource="{key}" width="{im.width}" height="{im.height}"/>')
    xml = f'<BitmapFont name="{name}">\n      ' + "\n      ".join(rows) + "\n    </BitmapFont>"
    return imgs, xml, im.height


def ambient_glyphs(name, cw, ch):
    """Always-on digits: each stitch only a thin dim V."""
    imgs, rows = {}, []
    lift = round(ch * 0.2)
    k = 4
    for c, pat in DIGITS.items():
        W, H = 7 * cw, 12 * ch + 2 * lift + round(ch * 0.5)
        im = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for j, line in enumerate(pat):
            for i, v in enumerate(line):
                if v == "X":
                    x, y = i * cw, j * ch + lift
                    d.line([(x + cw * 0.22) * k, (y + ch * 0.2) * k, (x + cw * 0.5) * k, (y + ch * 0.85) * k,
                            (x + cw * 0.78) * k, (y + ch * 0.2) * k], fill=(168, 158, 138, 255), width=int(1.6 * k), joint="curve")
        key = f"{name}_{ord(c):x}"
        imgs[key] = im.resize((W, H), Image.LANCZOS)
        rows.append(f'<Character name="{c}" resource="{key}" width="{W}" height="{H}"/>')
    xml = f'<BitmapFont name="{name}">\n      ' + "\n      ".join(rows) + "\n    </BitmapFont>"
    return imgs, xml


def leather(S, w, h):
    """A sewn-on leather label with a saddle stitch."""
    k = 4
    pad = 8
    W, H = w + 2 * pad, h + 2 * pad
    m = Image.new("L", (W * k, H * k), 0)
    ImageDraw.Draw(m).rounded_rectangle([pad * k, pad * k, (pad + w) * k, (pad + h) * k], radius=7 * k, fill=255)
    m = m.resize((W, H), Image.LANCZOS)
    rnd = random.Random(8)
    grain = Image.new("L", (W // 2, H // 2))
    grain.putdata([rnd.randint(105, 150) for _ in range(grain.width * grain.height)])
    grain = grain.resize((W, H), Image.BICUBIC)
    body = vgrad(W, H, pad, pad + h, "#c58a52", "#94602f")
    body = ImageChops.add(body, Image.merge("RGB", (grain,) * 3), 1, -128)
    moved = Image.new("L", (W, H), 0)
    moved.paste(m, (2, 4))
    out = tint(moved.filter(ImageFilter.GaussianBlur(2.6)).point(lambda v: v * 3 // 4), (0, 0, 0))
    out.alpha_composite(tint(m, body))
    rim = ImageChops.subtract(m, ImageChops.offset(m, 0, 2))
    out.alpha_composite(tint(rim.point(lambda v: v // 2), (255, 224, 180)))
    st = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(st)
    x0, y0, x1, y1 = pad + 4.5, pad + 4.5, pad + w - 4.5, pad + h - 4.5

    def dash(ax, ay, bx, by):
        L = math.dist((ax, ay), (bx, by))
        n = max(1, round((L + 3) / 8))
        step = (L + 3) / n
        ux, uy = (bx - ax) / L, (by - ay) / L
        for i in range(n):
            a, b = i * step, i * step + step - 3
            p = [(ax + ux * a) * k, (ay + uy * a) * k, (ax + ux * b) * k, (ay + uy * b) * k]
            d.line([p[0] + k, p[1] + k, p[2] + k, p[3] + k], fill=(70, 40, 16, 200), width=int(1.8 * k))
            d.line(p, fill=(248, 232, 198, 255), width=int(1.7 * k))
    dash(x0 + 3, y0, x1 - 3, y0)
    dash(x0 + 3, y1, x1 - 3, y1)
    dash(x0, y0 + 3, x0, y1 - 3)
    dash(x1, y0 + 3, x1, y1 - 3)
    out.alpha_composite(st.resize((W, H), Image.LANCZOS))
    return out, pad


def label_font(name, S):
    """Letters and figures burnt into the leather (lower-case names resolve to capitals)."""
    k = 3
    px = round(S * 0.05)
    f = font("Outfit", px * k, wght=700)
    h = round(px * 1.4)
    l, t, r, b = f.getbbox("H0")
    y = (h * k - (b - t)) / 2 - t
    imgs, rows = {}, []
    for ch in "SunMonTueWedThuFriSat0123456789 ":
        if f"{name}_{ord(ch):x}" in imgs:
            continue
        src = ch.upper()
        W = max(1, round(f.getlength(src) / k)) + 2
        m = Image.new("L", (W * k, h * k), 0)
        ImageDraw.Draw(m).text((k, y), src, font=f, fill=255)
        lip = Image.new("L", m.size, 0)
        lip.paste(m, (0, int(1.3 * k)))
        im = tint(lip.point(lambda v: v * 2 // 5), (255, 222, 176))
        im.alpha_composite(tint(m, (48, 24, 8)))
        key = f"{name}_{ord(ch):x}"
        imgs[key] = im.resize((W, h), Image.LANCZOS)
        rows.append(f'<Character name="{ch}" resource="{key}" width="{W}" height="{h}"/>')
    xml = f'<BitmapFont name="{name}">\n      ' + "\n      ".join(rows) + "\n    </BitmapFont>"
    return imgs, xml, h


def build(S):
    cw, ch = grid(S)
    c = S // 2
    lift = round(ch * 0.2)
    sprites = [stitch(cw, ch, 200 + v, rib=1.04) for v in range(5)]
    layers, shade = yarns(S)
    imgs = {f"y_{r}": layers[r] for r in ROLES}
    imgs["shade"] = shade

    # colon, two stitches square each, knitted over the panel
    colon = knitted(["XX", "XX", "..", "..", "XX", "XX"], cw, ch, CREAM, sprites, 2, seed=3)
    imgs["colon"] = colon
    # battery: a knitted frame with ten stitches that fill
    frame = ["XXXXXXXXXXXX.", "X..........XX", "XXXXXXXXXXXX."]
    bx, by = c - 6 * cw, c + 13 * ch
    imgs["bframe"] = knitted(frame, cw, ch, CREAM, sprites, 13, seed=5)
    imgs["bwell"] = knitted(["X" * 10], cw, ch, (74, 58, 52), sprites, 10, seed=6, shadow_=False)
    imgs["bfill"] = knitted(["X"], cw, ch, GOLD, sprites, 1, seed=7, shadow_=False)
    # seconds: one golden stitch with a soft halo
    bead = knitted(["X"], cw, ch, GOLD, sprites, 1, seed=9)
    halo = Image.new("RGBA", (cw * 3, bead.height + 2 * ch), (0, 0, 0, 0))
    halo.alpha_composite(bead, (cw, ch))
    imgs["sec"] = glow(halo, S * 0.008, 1.2)
    # leather date label
    lw, lh = 12 * cw, round(3.4 * ch)
    lab, pad = leather(S, lw, lh)
    imgs["label"] = lab
    lx, ly = c - lw // 2, c + 8 * ch + round(0.4 * ch)

    di, dx, dh = digit_glyphs("kn", cw, ch, sprites)
    ai, ax = ambient_glyphs("ka", cw, ch)
    wi, wx, wh = label_font("kl", S)
    # the colon again for always-on, as the same thin Vs
    dots = Image.new("RGBA", (2 * cw * 4, 6 * ch * 4), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dots)
    for j in (0, 1, 4, 5):
        for i in (0, 1):
            x, y = i * cw, j * ch
            dd.line([(x + cw * 0.22) * 4, (y + ch * 0.2) * 4, (x + cw * 0.5) * 4, (y + ch * 0.85) * 4,
                     (x + cw * 0.78) * 4, (y + ch * 0.2) * 4], fill=(168, 158, 138, 255), width=int(1.6 * 4), joint="curve")
    imgs["colon_aod"] = dots.resize((2 * cw, 6 * ch), Image.LANCZOS)
    for d_ in (di, ai, wi):
        imgs.update(d_)

    # 30 stitches: hh (cols -15..-2), colon (-1..0), mm (2..15); the colon straddles the centre
    ty = c - 6 * ch - lift
    hx, mx = c - 15 * cw, c + 2 * cw

    def clock(fam):
        return (time_text("hh", hx, ty, 14 * cw, dh, fam, dh, align="START")
                + time_text("mm", mx, ty, 14 * cw, dh, fam, dh, align="START"))

    def tinted(res, i, inner=""):
        return f'<PartImage x="0" y="0" width="{S}" height="{S}" tintColor="{cfg(i)}">{inner}<Image resource="{res}"/></PartImage>'

    def img(res, x, y):
        return part_image(res, x, y, imgs[res].width, imgs[res].height)

    fill = []
    for n in range(10):
        im = imgs["bfill"]
        fill.append(part_image("bfill", bx + (1 + n) * cw, by + ch - lift, im.width, im.height,
                               inner=f'<Transform target="alpha" value="{xml_escape(f"[BATTERY_PERCENT] >= {n * 10 + 1} ? 255 : 0")}"/>'))

    # one stitch a second: out along the row for thirty, back for thirty
    step = f"{c - 15 * cw - cw} + {cw} * ([SECOND] < 30 ? [SECOND] : 59 - [SECOND])"
    sy = c - 9 * ch - ch - lift
    sec = (f'<Group name="seconds" x="{c - 16 * cw}" y="{sy}" width="{imgs["sec"].width}" height="{imgs["sec"].height}">'
           f'<Transform target="x" value="{xml_escape(step)}"/>{img("sec", 0, 0)}</Group>')

    configs, strings = theme_config(THEMES, label="Yarn")
    date = text(lx, ly + (lh - wh) / 2, lw, wh, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=wh, family="kl", bitmap=True)
    scene = "\n    ".join([
        group("active", S, [
            *[tinted(f"y_{r}", i) for i, r in enumerate(ROLES)],
            full_image("shade", S),
            img("colon", c - cw, c - 4 * ch - lift), clock("kn"),
            sec,
            img("label", lx - pad, ly - pad), date,
            img("bframe", bx, by - lift), img("bwell", bx + cw, by + ch - lift), *fill,
        ], "active"),
        group("ambient", S, [clock("ka"), img("colon_aod", c - cw, c - 4 * ch)], "ambient"),
    ])

    def mul(im, col):
        return Image.merge("RGBA", [q.point(lambda v, m=m: v * m // 255) for q, m in zip(im.split(), hexrgb(col) + (255,))])
    spec = {"images": imgs, "scene": scene, "bitmap_fonts": "\n    ".join([dx, ax, wx]), "configs": configs, "strings": strings}
    import mock_face
    spec["preview"] = mock_face.render("knit", S, "10:08:32", spec=spec).convert("RGB")
    return spec
