"""Cascade: numerals flow from a large 12 down to a whisper-small 11.

Size, weight and colour all taper along the sequence, so the dial reads like a
single gesture spiralling inward. The current hour's numeral lights up live.
"""
from faces.lib import *

NAME = "Cascade"
CLOCK = "ANALOG"

# colour flows along the cascade: champagne → apricot → rose → violet → deep indigo
FLOW = [(0, "#f6e7c8"), (0.25, "#f4b183"), (0.5, "#e3708f"), (0.78, "#8e5bd6"), (1, "#3f4fb8")]
LIT = "#ffffff"


def sizes(S, k=1.0):
    big, small = S * 0.215 * k, S * 0.05
    return [big * (small / big) ** (i / 11) for i in range(12)]  # geometric taper


def numeral(S, n, px, colour, wght, alpha=255, pad=None):
    f = font("Fraunces", px * SS, wght=wght, opsz=min(144, max(9, px)), soft=60)
    txt = str(n)
    l, t, r, b = f.getbbox(txt)
    w, h = r - l, b - t
    p = int((pad if pad is not None else 4) * SS)
    im = Image.new("L", (w + 2 * p, h + 2 * p), 0)
    ImageDraw.Draw(im).text((p - l, p - t), txt, font=f, fill=alpha)
    im = im.resize((max(1, im.width // SS), max(1, im.height // SS)), Image.LANCZOS)
    return tint(im, colour)


def layout(S):
    """Each numeral's outer corner sits on the same circle, so big ones sit deeper:
    that offset is what makes the spiral. If neighbours crowd, the whole taper
    shrinks a little and we try again (angles never move: it must read as a clock)."""
    c, edge = S / 2, S / 2 - S * 0.04
    k = 1.0
    while True:
        items = []
        for i, px in enumerate(sizes(S, k)):
            n = 12 if i == 0 else i
            f = font("Fraunces", px, wght=640 - 340 * i / 11, opsz=min(144, max(9, px)))
            l, t, r_, b = f.getbbox(str(n))
            w, h = r_ - l, b - t
            r = edge - 0.5 * math.hypot(w, h) * 0.92
            x, y = polar(c, c, r, i * 30)
            items.append((n, px, x, y, w, h))
        ok = True
        for a, b in zip(items, items[1:] + items[:1]):
            gap = S * 0.02 + 0.4 * min(a[1], b[1])
            if (abs(a[2] - b[2]) < (a[4] + b[4]) / 2 + gap) and (abs(a[3] - b[3]) < (a[5] + b[5]) / 2 + gap):
                ok = False
        if ok or k < 0.5:
            return [(n, px, x, y, i / 11) for i, (n, px, x, y, w, h) in enumerate(items)]
        k *= 0.97


def build(S):
    c = S / 2
    imgs = {}
    bg = radial(S, [(0, "#14122a"), (0.55, "#07060f"), (1, "#000000")], cy=S * 0.42, radius=S * 0.62)
    dial = bg.convert("RGBA")

    # minute track: 60 dots whose colour follows the same flow
    trk, d = canvas(S)
    for m in range(60):
        x, y = polar(c, c, S / 2 - S * 0.018, m * 6)
        r = (1.6 if m % 5 else 0) * SS
        if r:
            col = ramp(FLOW, ((m / 60) * 12 % 12) / 11)
            d.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=tuple(int(v) for v in col) + (150,))
    dial.alpha_composite(down(trk, S))

    aod = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    lit_parts = []
    for n, px, x, y, t in layout(S):
        col = ramp(FLOW, t)
        wght = 640 - 340 * t
        g = numeral(S, n, px, col, wght, alpha=int(255 - 70 * t), pad=px * 0.25)
        dial.alpha_composite(glow(g, px * 0.06, 0.5) if t < 0.3 else g, (round(x - g.width / 2), round(y - g.height / 2)))
        a = numeral(S, n, px, (150, 140, 170), wght, alpha=int(150 - 60 * t))
        aod.alpha_composite(a, (round(x - a.width / 2), round(y - a.height / 2)))
        # live highlight for the current hour: same glyph in white with a halo
        hl = glow(numeral(S, n, px, hexrgb(LIT), wght, pad=max(8, px * 0.4)), max(3, px * 0.12), 1.4)
        key = f"lit{n}"
        imgs[key] = hl
        idx = 0 if n == 12 else n
        lit_parts.append(part_image(key, x - hl.width / 2, y - hl.height / 2, hl.width, hl.height, inner=
                                    f'<Transform target="alpha" value="[HOUR_0_11] == {idx} ? 255 : 0"/>'))

    imgs["dial"] = dial.convert("RGB")
    imgs["dial_aod"] = aod.convert("RGB")
    imgs["hour"] = hand_image(S, S * 0.25, S * 0.05, S * 0.026, "#f3ead8", tip="#f4b183", tip_len=0.5)
    imgs["minute"] = hand_image(S, S * 0.39, S * 0.06, S * 0.018, "#f3ead8", tip="#e3708f", tip_len=0.55)
    imgs["second"] = hand_image(S, S * 0.42, S * 0.11, S * 0.0075, "#ff8a7a", shape="needle", pin=(S * 0.016, "#ff8a7a"))
    imgs["hour_aod"] = hand_image(S, S * 0.25, S * 0.05, S * 0.02, "#8f8aa0")
    imgs["minute_aod"] = hand_image(S, S * 0.39, S * 0.06, S * 0.014, "#8f8aa0")
    cap, d = canvas(S)
    d.ellipse([(c - 5) * SS, (c - 5) * SS, (c + 5) * SS, (c + 5) * SS], fill=(20, 18, 30, 255))
    imgs["cap"] = down(cap, S)

    # 23 px label, 34 px line box centred on the old position; 170 px wide fits "WED 25" with tracking
    date = text(c - 85, c + S * 0.13 - 4, 170, 34, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=23, color="#b9a9c9",
                letter_spacing=0.12)

    scene = "\n    ".join([
        group("active", S, [full_image("dial", S), *lit_parts, date,
                            hands(S, "hour", "minute"), vector_second(S, S * 0.42, S * 0.11, 2.2, "#ff8a7a", pin=S * 0.016), full_image("cap", S)], "active"),
        group("ambient", S, [full_image("dial_aod", S), hands(S, "hour_aod", "minute_aod")], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "preview": imgs["dial"]}
