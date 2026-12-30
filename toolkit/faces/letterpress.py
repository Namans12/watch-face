"""Letterpress: a printer's forme locked up in an iron chase. Four end-grain type blocks carry the time
as raised, inked wooden numerals (hours over minutes), framed by brass rule and wooden furniture.
Lead sorts spell the day and date; ten small ornaments show the battery; a brass slide creeps along a
pica rule once a minute to mark the seconds. Inks: vermilion, Prussian blue, black. Before ten o'clock
(12 h mode) the spare hour block carries a printer's flower. Always-on is the same
forme by lamplight: solid inked figures, a trace of end grain and the lit upper-left arrises."""
from PIL import ImageOps

from faces.lib import *

NAME = "Letterpress"
CLOCK = "DIGITAL"

THEMES = [
    # (ink by day, the same ink as it reads on always-on: black ink would vanish there)
    ("Vermilion", ["#c9361c", "#ff5634"]),
    ("Prussian blue", ["#1d4676", "#5a9ce8"]),
    ("Black ink", ["#2a2522", "#d0c3b4"]),
]
H24 = "([IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12])"
K = 3


def _layout(S):
    s = S / 438
    bw, g = round(114 * s), round(4 * s)
    x0 = round(S / 2 - bw - g / 2 + 3 * s)  # the inked top faces, not the block sides, sit on the centre
    y0 = round(98 * s)
    return bw, g, [(x0 + i * (bw + g), y0 + j * (bw + g)) for j in range(2) for i in range(2)]


def _noise(w, h, cw, ch, seed):
    rnd = random.Random(seed)
    nx, ny = max(2, int(w / cw) + 2), max(2, int(h / ch) + 2)
    im = Image.new("L", (nx, ny))
    im.putdata([rnd.randrange(256) for _ in range(nx * ny)])
    return im.resize((w, h), Image.BICUBIC)


def _grain(w, h, seed, dark, light, vertical=False):
    """Side grain: long streaks of two frequencies."""
    a, b = (w, h) if not vertical else (h, w)
    n = ImageChops.add(_noise(a, b, a / 3, 3.2, seed), _noise(a, b, a / 9, 1.2, seed + 1), 2)
    n = ImageChops.add(n, _noise(a, b, 2, 1.6, seed + 2).point(lambda v: 128 + (v - 128) // 4), 1, -128)
    n = n.point(lambda v: max(0, min(255, int((v - 128) * 1.9 + 128))))
    if vertical:
        n = n.transpose(Image.TRANSPOSE)
    return ImageOps.colorize(n, dark, light).convert("RGBA")


def _mask(S, shape, box, r=0):
    m = Image.new("L", (S * K, S * K), 0)
    d = ImageDraw.Draw(m)
    if shape == "rr":
        d.rounded_rectangle([v * K for v in box], radius=r * K, fill=255)
    else:
        d.ellipse([v * K for v in box], fill=255)
    return m.resize((S, S), Image.LANCZOS)


def _paste(dst, tex, box, r=1.5, shadow=0.0, bevel=True):
    """A solid piece lying on the bed: cast shadow, texture, lit upper-left arris, shaded lower right."""
    S = dst.width
    x0, y0, x1, y1 = box
    m = _mask(S, "rr", box, r)
    if shadow:
        sh = ImageChops.offset(m, round(shadow * 0.7), round(shadow)).filter(ImageFilter.GaussianBlur(shadow * 0.6))
        dst.alpha_composite(tint(sh.point(lambda v: v * 190 // 255), (0, 0, 0)))
    full = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    full.paste(tex.resize((x1 - x0, y1 - y0)), (x0, y0))
    full.putalpha(m)
    dst.alpha_composite(full)
    if bevel:
        for off, col, a in ((1.6, (255, 232, 196), 120), (-1.8, (10, 4, 0), 160)):
            o = max(1, round(abs(off))) * (1 if off > 0 else -1)
            edge = ImageChops.subtract(m, ImageChops.offset(m, o, o))
            dst.alpha_composite(tint(edge.point(lambda v, a=a: v * a // 255), col))


def bed(S):
    """Iron chase, imposing stone, wooden furniture, quoins and the brass rule round the forme."""
    s = S / 438
    c = S / 2
    R = lambda *v: tuple(round(a * s) for a in v)
    base = ImageOps.colorize(ImageChops.add(_noise(S, S, 9 * s, 9 * s, 3), _noise(S, S, 2, 2, 4), 2), (14, 12, 11), (38, 33, 29)).convert("RGBA")
    # furniture: separate strips of reused walnut and beech
    pieces = [
        (R(8, 92, 52, 336), True, 0), (R(386, 92, 430, 336), True, 3),
        (R(74, 92, 92, 336), True, 1), (R(350, 92, 368, 336), True, 4),
        (R(40, 49, 126, 84), False, 5), (R(312, 49, 398, 84), False, 6),
        (R(40, 341, 108, 374), False, 8), (R(330, 341, 398, 374), False, 9),
        (R(96, 12, 342, 40), False, 7),
        (R(72, 382, 366, 424), False, 10),
    ]
    for box, vert, i in pieces:
        tone = ((52, 30, 15), (134, 88, 48)) if i % 3 else ((62, 38, 19), (154, 106, 60))
        tex = _grain(box[2] - box[0], box[3] - box[1], 20 + i * 5, *tone, vertical=vert)
        _paste(base, tex, box, 2 * s, shadow=3 * s)
    k = 4
    lay, d = canvas(S, k)

    # quoins: two steel locking wedges on each side, each with its key socket
    for qx, y0, y1 in ((56, 98, 212), (56, 218, 332), (369, 98, 212), (369, 218, 332)):
        box = R(qx, y0, qx + 15, y1)
        steel = Image.new("RGB", (box[2] - box[0], 1))
        for i in range(steel.width):
            steel.putpixel((i, 0), tuple(int(v) for v in ramp(
                [(0, "#c9ccd2"), (0.25, "#9a9da5"), (0.7, "#62656d"), (1, "#3b3d43")], i / (steel.width - 1))))
        tex = steel.resize((box[2] - box[0], box[3] - box[1]))
        grain = _noise(tex.width, tex.height, 1.5, 9, y0).point(lambda v: 128 + (v - 128) // 6)
        _paste(base, ImageChops.add(tex, Image.merge("RGB", [grain] * 3), 1, -128).convert("RGBA"), box, 3 * s, shadow=3 * s)
        mid = (y0 + y1) / 2
        lay, d = canvas(S, k)

        def disc(y, r, col):
            d.ellipse([(qx + 7.5 - r) * k * s, (y - r) * k * s, (qx + 7.5 + r) * k * s, (y + r) * k * s], fill=col)
        disc(mid + 0.8, 5, (214, 216, 222, 255))
        disc(mid, 4.6, (26, 26, 30, 255))
        disc(mid, 1.8, (110, 112, 120, 255))
        for y in (y0 + 8, y1 - 8):
            disc(y + 0.7, 2.6, (206, 208, 214, 255))
            disc(y, 2.3, (48, 49, 55, 255))
        base.alpha_composite(down(lay, S))
    # brass rule: a frame tight round the four blocks, mitred corners
    bw, g, pos = _layout(S)
    x0, y0 = pos[0]
    x1, y1 = pos[3][0] + bw, pos[3][1] + bw
    t = round(5 * s)
    for box, vert in (((x0 - t, y0 - t, x1 + t, y0), False), ((x0 - t, y1, x1 + t, y1 + t), False),
                      ((x0 - t, y0, x0, y1), True), ((x1, y0, x1 + t, y1), True)):
        _paste(base, brass(box[2] - box[0], box[3] - box[1], vert), box, 1, shadow=2 * s, bevel=False)
    lay, d = canvas(S, k)
    for (ax, ay, bx, by) in ((x0 - t, y0 - t, x0, y0), (x1 + t, y0 - t, x1, y0), (x0 - t, y1 + t, x0, y1), (x1 + t, y1 + t, x1, y1)):
        d.line([ax * k, ay * k, bx * k, by * k], fill=(60, 40, 8, 190), width=int(k * s))
    # the recess the blocks sit in
    d.rectangle([x0 * k, y0 * k, x1 * k, y1 * k], fill=(9, 5, 3, 255))
    base.alpha_composite(down(lay, S))
    # iron chase: the round frame, with a chamfer on both lips
    ri, ro = 204 * s, c
    px = base.load()
    mott = _noise(S, S, 3, 3, 9).load()
    light = math.radians(-135)
    for y in range(S):
        for x in range(S):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            r = math.hypot(dx, dy)
            if r < ri - 9 * s:
                continue
            a = math.atan2(dy, dx)
            face = math.cos(a - light)
            if r < ri:  # shadow the chase throws inward
                u = (r - (ri - 9 * s)) / (9 * s)
                f = 1 - 0.75 * u * u * (0.5 + 0.5 * max(0, face))
                p = px[x, y]
                px[x, y] = (int(p[0] * f), int(p[1] * f), int(p[2] * f), 255)
                continue
            u = (r - ri) / (ro - ri)
            v = 40 + 22 * max(0, math.cos(2 * (a - light))) ** 3 + (mott[x, y] - 128) * 0.08
            if u < 0.18:
                v = 30 + 120 * max(0, -face) ** 1.6
            elif u > 0.74:
                v = 16 + 100 * max(0, face) ** 2
            elif u < 0.23 or u > 0.69:
                v = 18
            px[x, y] = (int(v), int(v), int(v * 1.07), 255)
    return base


def brass(w, h, vertical=False):
    n = h if not vertical else w
    col = Image.new("RGB", (1, n) if not vertical else (n, 1))
    stops = [(0, "#fbe7a8"), (0.3, "#d9b257"), (0.65, "#a47b2c"), (1, "#6e4c14")]
    for i in range(n):
        col.putpixel((0, i) if not vertical else (i, 0), tuple(int(v) for v in ramp(stops, i / max(1, n - 1))))
    out = col.resize((w, h), Image.BILINEAR).convert("RGB")
    sheen = _noise(w, h, 40 if not vertical else 2, 2 if not vertical else 40, w + h).point(lambda v: 128 + (v - 128) // 4)
    return ImageChops.add(out, Image.merge("RGB", [sheen] * 3), 1, -128).convert("RGBA")


def block(bw, seed, s):
    """One end-grain type block, seen from above: growth rings, medullary rays, pores, worn arrises,
    and its side grain showing along the right and bottom edges."""
    rnd = random.Random(seed)
    d_ = round(6 * s)
    cx = rnd.choice((-0.35, 1.3)) * bw
    cy = rnd.uniform(0.9, 1.4) * bw
    warp = _noise(bw, bw, 24 * s, 24 * s, seed + 1).load()
    fine = _noise(bw, bw, 3, 3, seed + 2).load()
    cloud = _noise(bw, bw, 45 * s, 45 * s, seed + 3).load()
    face = Image.new("RGB", (bw, bw))
    px = face.load()
    for y in range(bw):
        for x in range(bw):
            r = math.hypot(x - cx, y - cy) / s + (warp[x, y] - 128) * 0.045
            ring = (0.5 + 0.5 * math.sin(r * 0.95 + 2.2 * math.sin(r * 0.21))) ** 7
            a = math.atan2(y - cy, x - cx)
            ray = max(0.0, math.sin(a * 190 + math.sin(a * 37) * 3)) ** 10
            d = math.hypot(x - bw * 0.42, y - bw * 0.40) / bw
            v = 1.06 - 0.18 * d - 0.20 * ring + 0.09 * ray + (fine[x, y] - 128) / 900 + (cloud[x, y] - 128) / 800
            edge = min(x, y, bw - 1 - x, bw - 1 - y) / s
            if edge < 9:  # grime worked into the edges
                v -= 0.22 * (1 - edge / 9) ** 2 * (0.5 + warp[x, y] / 255)
            px[x, y] = (int(min(255, 214 * v)), int(min(255, 172 * v)), int(min(255, 116 * v ** 1.15)))
    dr = ImageDraw.Draw(face, "RGBA")
    for _ in range(420):  # open pores
        x, y = rnd.uniform(0, bw), rnd.uniform(0, bw)
        dr.point((x, y), fill=(84, 50, 24, rnd.randint(60, 150)))
    for _ in range(9):  # knife scars and dents
        x, y, a = rnd.uniform(0, bw), rnd.uniform(0, bw), rnd.uniform(0, math.pi)
        ln = rnd.uniform(4, 16) * s
        x2, y2 = x + ln * math.cos(a), y + ln * math.sin(a)
        dr.line([x, y, x2, y2], fill=(96, 58, 28, 110), width=1)
        dr.line([x, y + 1, x2, y2 + 1], fill=(255, 232, 190, 90), width=1)
    # outline with chipped corners
    k = 4
    m = Image.new("L", (bw * k, bw * k), 0)
    md = ImageDraw.Draw(m)
    j = lambda a, b: rnd.uniform(a, b) * s * k
    W = bw * k
    pts = [(j(1.5, 5), 0), (W - j(1.5, 5), 0), (W, j(1.5, 5)), (W, W - j(1.5, 5)),
           (W - j(1.5, 5), W), (j(1.5, 5), W), (0, W - j(1.5, 5)), (0, j(1.5, 5))]
    md.polygon(pts, fill=255)
    m = m.resize((bw, bw), Image.LANCZOS)
    out = Image.new("RGBA", (bw, bw), (0, 0, 0, 0))
    # sides (side grain), then the top face inset from the right and bottom
    side = _grain(bw, bw, seed + 9, (58, 32, 14), (150, 100, 56))
    side.putalpha(m)
    out.alpha_composite(side)
    fm = Image.new("L", (bw, bw), 0)
    fm.paste(m.resize((bw - d_, bw - d_), Image.LANCZOS), (0, 0))
    right = Image.new("RGBA", (bw, bw), (0, 0, 0, 0))
    right.paste(_grain(d_, bw, seed + 11, (44, 22, 9), (112, 72, 38), vertical=True), (bw - d_, 0))
    right.putalpha(ImageChops.multiply(m, right.getchannel("A")))
    out.alpha_composite(right)
    top = face.convert("RGBA")
    top.putalpha(fm)
    out.alpha_composite(top)
    for o, col, a in ((2, (255, 238, 205), 190), (-1, (70, 36, 12), 200)):
        e = ImageChops.subtract(fm, ImageChops.offset(fm, o, o))
        e = ImageChops.multiply(e, _noise(bw, bw, 7, 7, seed + 13).point(lambda v: min(255, 90 + v)))
        out.alpha_composite(tint(e.point(lambda v, a=a: v * a // 255), col))
    return out


def stains(S, bw, pos):
    """Old ink caught on the block faces (greyscale, tinted with the chosen ink)."""
    s = S / 438
    a = Image.new("L", (S, S), 0)
    for i, (x, y) in enumerate(pos):
        rnd = random.Random(70 + i)
        w = bw - round(6 * s)
        blot = _noise(w, w, 11 * s, 11 * s, 80 + i).point(lambda v: max(0, v - 168))
        speck = _noise(w, w, 2.2, 2.2, 90 + i).point(lambda v: 255 if v > 185 else 0)
        edge = Image.new("L", (w, w), 30)
        ImageDraw.Draw(edge).rounded_rectangle([9 * s, 9 * s, w - 9 * s, w - 9 * s], radius=14 * s, fill=0)
        edge = edge.filter(ImageFilter.GaussianBlur(5 * s))
        lay = ImageChops.add(ImageChops.multiply(blot, speck), ImageChops.multiply(edge.point(lambda v: v * 4), speck))
        d = ImageDraw.Draw(lay)
        for _ in range(7):
            px, py, r = rnd.uniform(4, w - 4), rnd.uniform(4, w - 4), rnd.uniform(0.6, 1.6) * s
            d.ellipse([px - r, py - r, px + r, py + r], fill=rnd.randint(90, 170))
        a.paste(lay, (x, y))
    return tint(a.point(lambda v: v * 165 // 255), (255, 255, 255))


def _digit_mask(ch, w, k, s):
    """Heavy wood-type figure centred on the block face, at k times size."""
    f = font("Fraunces", 108 * s * k, wght=900, opsz=30, soft=0)
    ref = f.getbbox("0", anchor="ls")
    cap = -ref[1] + ref[3]
    target = 82 * s * k
    f = font("Fraunces", 108 * s * k * target / cap, wght=900, opsz=30, soft=0)
    ref = f.getbbox("0", anchor="ls")
    m = Image.new("L", (w * k, w * k), 0)
    bb = f.getbbox(ch, anchor="ls")
    face_c = (w - 6 * s) / 2 * k
    ImageDraw.Draw(m).text((face_c - (bb[0] + bb[2]) / 2, face_c - (ref[1] + ref[3]) / 2), ch, font=f, fill=255, anchor="ls")
    return m


def _flower_mask(w, k, s):
    """A printer's flower for the empty hour block: four leaves round a bead."""
    W = w * k
    c = (w - 6 * s) / 2 * k
    m = Image.new("L", (W, W), 0)
    leaf = Image.new("L", (W, W), 0)
    ld = ImageDraw.Draw(leaf)
    pts = []
    for i in range(33):
        t = i / 32
        pts.append((c + 13 * s * k * math.sin(math.pi * t) ** 0.9, c - (9 + 31 * t) * s * k))
    pts += [(2 * c - x, y) for x, y in reversed(pts)]
    ld.polygon(pts, fill=255)
    for a in (0, 90, 180, 270):
        m = ImageChops.lighter(m, leaf.rotate(a, resample=Image.BICUBIC, center=(c, c)))
    d = ImageDraw.Draw(m)
    d.ellipse([c - 7 * s * k, c - 7 * s * k, c + 7 * s * k, c + 7 * s * k], fill=255)
    for a in (45, 135, 225, 315):
        x, y = polar(c, c, 22 * s * k, a)
        d.ellipse([x - 4.5 * s * k, y - 4.5 * s * k, x + 4.5 * s * k, y + 4.5 * s * k], fill=255)
    return m


def relief(mask_k, w, s, seed):
    """(ink, relief) for a raised letter: greyscale inked face to be tinted, plus the untinted side
    walls, cast shadow and arris lights drawn over it."""
    k = K
    m = mask_k.resize((w, w), Image.LANCZOS)
    mott = ImageChops.add(_noise(w, w, 9 * s, 9 * s, seed), _noise(w, w, 2, 2, seed + 1), 2)
    lum = mott.point(lambda v: max(0, min(255, int(236 + (v - 128) * 0.55))))
    wear = _noise(w, w, 1.6, 1.6, seed + 2).point(lambda v: 255 if v > 205 else 0)
    ink = tint(m, Image.merge("RGB", [lum] * 3))
    # walls and shadow (outside the face)
    wall = Image.new("L", mask_k.size, 0)
    depth = max(1, round(4.5 * s * k))
    for i in range(1, depth + 1):
        wall = ImageChops.lighter(wall, ImageChops.offset(mask_k, i, i))
    wall = wall.resize((w, w), Image.LANCZOS)
    sh = ImageChops.offset(wall, round(3 * s), round(4 * s)).filter(ImageFilter.GaussianBlur(2.6 * s))
    out = tint(ImageChops.subtract(sh.point(lambda v: v * 150 // 255), m), (38, 16, 4))
    side = ImageChops.subtract(wall, m)
    out.alpha_composite(tint(side, ImageOps.colorize(_noise(w, w, 14 * s, 1.4, seed + 3), (50, 24, 10), (128, 80, 40))))
    # a pale cut line round the upper left, where the router bit left the wood clean
    halo = ImageChops.subtract(ImageChops.offset(m, -max(1, round(1.6 * s)), -max(1, round(1.6 * s))), m)
    out.alpha_composite(tint(ImageChops.subtract(halo, side).point(lambda v: v * 190 // 255), (255, 232, 194)))
    o = max(1, round(1.8 * s))
    lit = ImageChops.subtract(m, ImageChops.offset(m, o, o)).filter(ImageFilter.GaussianBlur(0.5))
    dark = ImageChops.subtract(m, ImageChops.offset(m, -o, -o)).filter(ImageFilter.GaussianBlur(0.5))
    out.alpha_composite(tint(ImageChops.multiply(lit, m).point(lambda v: v * 135 // 255), (255, 240, 220)))
    out.alpha_composite(tint(ImageChops.multiply(dark, m).point(lambda v: v * 110 // 255), (20, 6, 0)))
    # worn spots where the wood shows through the ink
    out.alpha_composite(tint(ImageChops.multiply(wear, m).point(lambda v: v * 105 // 255), (214, 172, 118)))
    # wet-ink gloss falling across the upper left
    gl = Image.new("L", (w, w), 0)
    ImageDraw.Draw(gl).ellipse([-0.3 * w, -0.45 * w, 0.85 * w, 0.42 * w], fill=46)
    out.alpha_composite(tint(ImageChops.multiply(gl.filter(ImageFilter.GaussianBlur(8 * s)), m), (255, 246, 232)))
    return ink, out


def _dim(im, f):
    r, g, b, a = im.split()
    return Image.merge("RGBA", [c.point(lambda v: int(v * f)) for c in (r, g, b)] + [a])


def _fall(w, h, lo):
    """Lamp light from the upper left: 255 there, `lo` at the far corner."""
    m = Image.new("L", (32, 32))
    m.putdata([round(255 - (255 - lo) * min(1.0, (x + y) / 56)) for y in range(32) for x in range(32)])
    return m.resize((w, h), Image.BILINEAR)


def night_block(art, s):
    """A type block by lamplight: only the dark growth rings' pale shoulders and the grain survive,
    warm and very faint, and the arrises facing the lamp catch the light."""
    w = art.width
    lum = art.convert("L")
    # the growth rings are dark bands about 6 px apart: a band-pass keeps them and drops the pores
    hp = ImageChops.subtract(lum.filter(ImageFilter.GaussianBlur(5 * s)), lum.filter(ImageFilter.GaussianBlur(1.1 * s)))
    grain = hp.point(lambda v: 0 if v < 2 else min(30, 6 + v * 2))
    a = art.getchannel("A")
    top = Image.new("L", (w, w), 0)
    ImageDraw.Draw(top).rounded_rectangle([3, 3, w - round(10 * s), w - round(10 * s)], radius=4 * s, fill=255)
    grain = ImageChops.multiply(ImageChops.multiply(grain, _fall(w, w, 110)), top)
    grain = grain.point(lambda v: 0 if v < 8 else v)
    out = Image.merge("RGB", [grain.point(lambda v, m=m: int(v * m)) for m in (1.25, 0.9, 0.58)]).convert("RGBA")
    face = Image.new("L", (w, w), 0)
    ImageDraw.Draw(face).rounded_rectangle([0, 0, w - round(7 * s), w - round(7 * s)], radius=4 * s, fill=255)
    o = max(2, round(2.4 * s))
    moved = Image.new("L", (w, w), 0)
    moved.paste(face, (o, o))
    edge = ImageChops.subtract(face, moved).filter(ImageFilter.GaussianBlur(0.6))
    edge = ImageChops.multiply(edge, _fall(w, w, 0).point(lambda v: max(0, int((v - 40) * 1.18))))
    edge = ImageChops.multiply(edge, _noise(w, w, 9, 9, 5).point(lambda v: min(255, 150 + v // 2)))
    out.alpha_composite(tint(edge.point(lambda v: v * 190 // 255), (226, 180, 122)))
    out.putalpha(a)
    return out


def night_sorts(S):
    """The lead sorts turned down: dark metal, lit on the top and left."""
    w, h, day, date = _sorts(S)
    s = S / 438
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    for x, y in day + date:
        d.rounded_rectangle([x, y, x + w - 1, y + h - 1], radius=2 * s, fill=(17, 16, 15, 255))
        for i in range(w - 4):
            v = int(92 - 62 * i / w)
            d.point((x + 2 + i, y), fill=(v, v - 3, v - 8, 255))
        for i in range(h - 4):
            v = int(80 - 56 * i / h)
            d.point((x, y + 2 + i), fill=(v, v - 3, v - 8, 255))
    return out


# ---------------------------------------------------------------- sorts, rule, ornaments

def _sorts(S):
    s = S / 438
    w, h, g, mid = round(30 * s), round(40 * s), round(1 * s), round(14 * s)
    y = round(47 * s)
    total = 5 * w + 3 * g + mid
    x = round(S / 2 - total / 2)
    day = [(x + i * (w + g), y) for i in range(3)]
    x2 = x + 3 * w + 2 * g + mid
    date = [(x2 + i * (w + g), y) for i in range(2)]
    return w, h, day, date


def sorts_art(S):
    w, h, day, date = _sorts(S)
    s = S / 438
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    for i, (x, y) in enumerate(day + date):
        col = vgrad(w, h, 0, h, "#e4e1da", "#9c9a97")
        tex = ImageChops.add(col, Image.merge("RGB", [_noise(w, h, 2, 2, 40 + i).point(lambda v: 128 + (v - 128) // 7)] * 3), 1, -128)
        _paste(out, tex.convert("RGBA"), (x, y, x + w, y + h), 2 * s, shadow=3 * s)
        d = ImageDraw.Draw(out)
        ny = y + h - round(6 * s)  # the nick cast in every sort
        d.line([x + 3, ny, x + w - 4, ny], fill=(88, 86, 84, 255), width=max(1, round(1.4 * s)))
        d.line([x + 3, ny + 2, x + w - 4, ny + 2], fill=(238, 236, 230, 255), width=1)
    return out


def sort_font(name, chars, w, h, s, color=(26, 20, 17)):
    k = 4
    f = font("Fraunces", 26 * s * k, wght=800, opsz=36, soft=0)
    cap = f.getbbox("H", anchor="ls")
    imgs, rows = {}, []
    for ch in chars:
        src = ch.upper()
        big = Image.new("L", (w * k, h * k), 0)
        bb = f.getbbox(src, anchor="ls")
        ImageDraw.Draw(big).text((w * k / 2 - (bb[0] + bb[2]) / 2, (h - 5 * s) * k / 2 - (cap[1] + cap[3]) / 2),
                                 src, font=f, fill=255, anchor="ls")
        key = f"{name}_{ord(ch):x}"
        imgs[key] = tint(big.resize((w, h), Image.LANCZOS), color)
        rows.append(f'<Character name="{ch}" resource="{key}" width="{w}" height="{h}"/>')
    return imgs, f'<BitmapFont name="{name}">\n      ' + "\n      ".join(rows) + "\n    </BitmapFont>"


def _rule(S):
    s = S / 438
    x0, x1 = round(120 * s), round(318 * s)
    return x0, x1, round(343 * s), round(13 * s)


def rule_art(S):
    """The pica rule the seconds slide runs along."""
    s = S / 438
    x0, x1, y, h = _rule(S)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    pad = round(6 * s)
    _paste(out, brass(x1 - x0 + 2 * pad, h), (x0 - pad, y, x1 + pad, y + h), 2 * s, shadow=3 * s)
    k = 4
    lay, d = canvas(S, k)
    for i in range(61):
        x = x0 + (x1 - x0) * i / 60
        ln = h * (0.62 if i % 15 == 0 else 0.46 if i % 5 == 0 else 0.24)
        d.line([x * k, (y + 1.5) * k, x * k, (y + ln) * k], fill=(66, 42, 6, 230), width=int((1.3 if i % 5 == 0 else 0.9) * s * k))
    out.alpha_composite(down(lay, S))
    return out


def slide_art(S):
    s = S / 438
    w, h = round(14 * s), round(21 * s)
    k = 4
    im = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = s * k
    d.rounded_rectangle([3 * u, 3 * u, 14 * u, 21 * u], radius=2 * u, fill=(0, 0, 0, 120))
    d.rounded_rectangle([1 * u, 1 * u, 12 * u, 18 * u], radius=2 * u, fill=(44, 40, 40, 255))
    d.rounded_rectangle([2 * u, 2 * u, 11 * u, 17 * u], radius=1.5 * u, fill=(120, 116, 116, 255))
    d.rectangle([3 * u, 3 * u, 10 * u, 9 * u], fill=(70, 64, 62, 255))
    d.line([6.5 * u, 2 * u, 6.5 * u, 17 * u], fill=(255, 246, 222, 255), width=int(1.6 * u))
    return im.resize((w, h), Image.LANCZOS)


def _orn(S):
    s = S / 438
    pitch, w = round(14 * s), round(12 * s)
    x0 = round(S / 2 - (10 * pitch - (pitch - w)) / 2)
    return [(x0 + i * pitch, round(362 * s)) for i in range(10)], w


def diamond(w, fill, edge=None):
    k = 4
    W = w * k
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(W / 2, 0), (W, W / 2), (W / 2, W), (0, W / 2)]
    d.polygon(pts, fill=fill)
    if edge:
        d.line([pts[3], pts[0], pts[1]], fill=edge, width=int(1.4 * k))
    return im.resize((w, w), Image.LANCZOS)


# ---------------------------------------------------------------- face

def build(S):
    s = S / 438
    bw, g, pos = _layout(S)
    base = bed(S)
    for i, (x, y) in enumerate(pos):
        base.alpha_composite(block(bw, 100 + i * 17, s), (x, y))
    base.alpha_composite(sorts_art(S))
    base.alpha_composite(rule_art(S))
    orn, ow = _orn(S)
    for x, y in orn:
        base.alpha_composite(diamond(ow, (16, 11, 8, 255), (112, 84, 40, 255)), (x, y))
    imgs = {"bed": circle_clip(base), "stains": stains(S, bw, pos)}

    masks = {str(n): _digit_mask(str(n), bw, K, s) for n in range(10)}
    masks["f"] = _flower_mask(bw, K, s)
    for n, (key, m) in enumerate(masks.items()):
        imgs[f"ink{key}"], imgs[f"rel{key}"] = relief(m, bw, s, 200 + n * 5)
        dim = 0.42 if key == "f" else 1.0  # the flower is ornament: well under the figures
        lamp = Image.merge("RGBA", [_fall(bw, bw, 210)] * 3 + [Image.new("L", (bw, bw), 255)])
        imgs[f"nink{key}"] = _dim(ImageChops.multiply(imgs[f"ink{key}"], lamp), dim)
        # only the relief on the inked face itself: the pale cut line round it would read as an outline
        nrel = lights_down(imgs[f"rel{key}"], level=0.5 * dim, black=0.3)
        nrel.putalpha(ImageChops.multiply(nrel.getchannel("A"), imgs[f"ink{key}"].getchannel("A")))
        imgs[f"nrel{key}"] = nrel

    # which figure each block shows
    slots = [  # (block, figures, expression giving the figure's index, "f" = 0 in the hour tens)
        (0, ["f", "1", "2"], f"floor({H24} / 10)"),
        (1, list("0123456789"), f"{H24} % 10"),
        (2, list("012345"), "floor([MINUTE] / 10)"),
        (3, list("0123456789"), "[MINUTE] % 10"),
    ]

    def cond(e, v):
        return f'<Transform target="alpha" value="{xml_escape(f"({e}) == {v} ? 255 : 0")}"/>'

    live, amb = [], []
    for blk, figs, expr in slots:
        x, y = pos[blk]
        for v, key in enumerate(figs):
            tests = [(expr, v, key)]
            if blk == 0 and key == "f":  # 24 h mode writes 00..09 with a zero, 12 h mode leaves a flower
                tests = [(f"[IS_24_HOUR_MODE] ? 9 : floor({H24} / 10)", 0, "f"),
                         (f"[IS_24_HOUR_MODE] ? floor({H24} / 10) : 9", 0, "0")]
            for e, val, k_ in tests:
                a = cond(e, val)
                live.append(f'<PartImage x="{x}" y="{y}" width="{bw}" height="{bw}" alpha="0" tintColor="{cfg(0)}">{a}<Image resource="ink{k_}"/></PartImage>')
                live.append(part_image(f"rel{k_}", x, y, bw, bw, alpha=0, inner=a))
                amb.append(f'<PartImage x="{x}" y="{y}" width="{bw}" height="{bw}" alpha="0" tintColor="{cfg(1)}">{a}<Image resource="nink{k_}"/></PartImage>')
                amb.append(part_image(f"nrel{k_}", x, y, bw, bw, alpha=0, inner=a))

    # day and date on lead sorts
    sw, sh, day, date = _sorts(S)
    chars = "ADEFHIMNORSTUWadehinortu0123456789"
    fi, fx = sort_font("lps", chars, sw, sh, s)
    imgs.update(fi)

    nfi, nfx = sort_font("lpn", chars, sw, sh, s, color=(118, 108, 94))
    imgs.update(nfi)

    def sorts_text(x, n, template, expr, family="lps"):
        return text(x, day[0][1], n * sw + (n - 1) * (day[1][0] - day[0][0] - sw), sh, template, [expr], size=sh, family=family, bitmap=True)

    dayt = sorts_text(day[0][0], 3, "%s", "[DAY_OF_WEEK_S]")
    dts = [sorts_text(date[0][0], 1, "%d", "floor([DAY] / 10)"), sorts_text(date[1][0], 1, "%d", "[DAY] % 10")]

    ndate = [sorts_text(day[0][0], 3, "%s", "[DAY_OF_WEEK_S]", "lpn"),
             sorts_text(date[0][0], 1, "%d", "floor([DAY] / 10)", "lpn"), sorts_text(date[1][0], 1, "%d", "[DAY] % 10", "lpn")]
    night = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    for i, (x, y) in enumerate(pos):
        night.alpha_composite(night_block(block(bw, 100 + i * 17, s), s), (x, y))
    night.alpha_composite(night_sorts(S))
    imgs["night"] = night

    rx0, rx1, ry, rh = _rule(S)
    imgs["slide"] = slide_art(S)
    w_, h_ = imgs["slide"].size
    sx, sy = rx0 - round(6.5 * s), ry - round(5 * s)
    slide = (f'<Group name="slide" x="{sx}" y="{sy}" width="{w_}" height="{h_}">'
             f'<Transform target="x" value="{xml_escape(f"{sx} + [SECOND_MILLISECOND] * {(rx1 - rx0) / 60:.3f}")}">'
             f'<Animation duration="0.1" interpolation="LINEAR"/></Transform>'
             f'{part_image("slide", 0, 0, w_, h_)}</Group>')

    imgs["lit"] = diamond(ow - 2, (226, 182, 84, 255), (255, 238, 180, 255))
    lit = []
    for i, (x, y) in enumerate(orn):
        e = f'<Transform target="alpha" value="{xml_escape(f"[BATTERY_PERCENT] > {i * 10} ? 255 : 0")}"/>'
        lit.append(part_image("lit", x + 1, y + 1, ow - 2, ow - 2, alpha=0, inner=e))

    def tinted(res):
        return f'<PartImage x="0" y="0" width="{S}" height="{S}" tintColor="{cfg(0)}"><Image resource="{res}"/></PartImage>'

    scene = "\n    ".join([
        group("active", S, [full_image("bed", S), tinted("stains"), *live, dayt, *dts, slide, *lit], "active"),
        group("ambient", S, [full_image("night", S), *amb, *ndate], "ambient"),
    ])

    prev = imgs["bed"].copy()
    ink = hexrgb(THEMES[0][1][0])

    def mul(im):
        return Image.merge("RGBA", [ch.point(lambda v, m=m: v * m // 255) for ch, m in zip(im.split(), ink + (255,))])
    prev.alpha_composite(mul(imgs["stains"]))
    for (x, y), ch in zip(pos, "1008"):
        prev.alpha_composite(mul(imgs[f"ink{ch}"]), (x, y))
        prev.alpha_composite(imgs[f"rel{ch}"], (x, y))
    for (x, y), ch in zip(day + date, "Fri18"):
        prev.alpha_composite(fi[f"lps_{ord(ch):x}"], (x, y))
    prev.alpha_composite(imgs["slide"], (sx + round((rx1 - rx0) * 32 / 60), sy))
    for x, y in orn[:8]:
        prev.alpha_composite(imgs["lit"], (x + 1, y + 1))
    configs, strings = theme_config(THEMES, label="Ink")
    return {"images": imgs, "scene": scene, "bitmap_fonts": fx + "\n    " + nfx,
            "preview": circle_clip(prev).convert("RGB"), "configs": configs, "strings": strings}
