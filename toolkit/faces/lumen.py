"""Lumen: a dress watch. A sunburst dial (its colour is a theme: Midnight, Forest,
Bordeaux, Graphite) catches light from the upper left; faceted silver batons, a date
window at six, and two customisable sub-dials at nine and three."""
from faces.lib import *

NAME = "Lumen"
CLOCK = "ANALOG"

THEMES = [("Midnight", ["#3d64c8", "#ffb35c", "#28345a"]), ("Forest", ["#3f9a6c", "#f2d27a", "#1f3d2e"]),
          ("Bordeaux", ["#b03a5c", "#ffd0a0", "#4a1a2a"]), ("Graphite", ["#8a929e", "#ff6a3d", "#33373e"])]


def sunburst(S):
    """Greyscale sunburst: fine radial brushing, brighter toward the light. Tinted live."""
    c = S / 2

    def f(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy) / (S / 2)
        a = math.atan2(dy, dx)
        brush = 0.5 + 0.5 * math.sin(a * 180) * 0.35 + 0.5 * math.sin(a * 97 + 1.3) * 0.2
        light = 0.55 + 0.45 * math.cos(a - math.radians(-135))  # light from the upper left
        v = (0.32 + 0.5 * light * (0.85 + 0.15 * brush)) * (1 - 0.45 * r ** 2.2)
        v *= 0.92 + 0.08 * brush
        return (255 * v,) * 3
    return field(S, f, dither=1.4)


def baton(S, d, ang, r0, r1, w):
    c = S / 2
    ux, uy = math.sin(math.radians(ang)), -math.cos(math.radians(ang))
    px, py = -uy, ux
    pts = [(c + ux * r0 + px * w / 2, c + uy * r0 + py * w / 2), (c + ux * r1 + px * w / 2, c + uy * r1 + py * w / 2),
           (c + ux * r1 - px * w / 2, c + uy * r1 - py * w / 2), (c + ux * r0 - px * w / 2, c + uy * r0 - py * w / 2)]
    lit = 0.6 + 0.4 * math.cos(math.radians(ang + 135))
    d.polygon([(x * SS, y * SS) for x, y in pts], fill=(int(150 + 105 * lit), int(155 + 100 * lit), int(165 + 90 * lit), 255))
    # facet highlight along one edge
    d.line([(pts[0][0] * SS, pts[0][1] * SS), (pts[1][0] * SS, pts[1][1] * SS)], fill=(255, 255, 255, 200), width=int(0.8 * SS))


def build(S):
    c = S / 2
    imgs = {"dial": sunburst(S)}
    lay, d = canvas(S)
    for m in range(60):  # minute track
        if m % 5:
            x0, y0 = polar(c, c, S * 0.47, m * 6)
            x1, y1 = polar(c, c, S * 0.445, m * 6)
            d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(235, 238, 245, 150), width=int(1.0 * SS))
    for h in range(12):
        if h in (3, 6, 9):
            continue
        w = S * (0.03 if h == 0 else 0.018)
        if h == 0:  # double baton at 12
            for off in (-2.2, 2.2):
                baton(S, d, off, S * 0.33, S * 0.45, S * 0.016)
        else:
            baton(S, d, h * 30, S * 0.35, S * 0.45, w)
    imgs["indices"] = glow(down(lay, S), 1.5, 0.5)
    # date window at six
    win, wd = canvas(S)
    bw, bh = S * 0.115, S * 0.095
    wx, wy = c - bw / 2, S * 0.83 - bh / 2
    wd.rounded_rectangle([wx * SS, wy * SS, (wx + bw) * SS, (wy + bh) * SS], radius=3 * SS, fill=(245, 242, 236, 255), outline=(200, 204, 212, 255), width=int(1.4 * SS))
    imgs["window"] = down(win, S)

    def sword(length, tail, width, lume):
        im, dd = canvas(S)
        k = SS
        pts = [(c, c - length), (c + width / 2, c - length * 0.82), (c + width * 0.36, c + tail), (c - width * 0.36, c + tail), (c - width / 2, c - length * 0.82)]
        dd.polygon([(x * k, y * k) for x, y in pts], fill=(214, 218, 226, 255))
        dd.polygon([(c * k, (c - length) * k), (c * k, (c + tail) * k), ((c + width * 0.36) * k, (c + tail) * k), ((c + width / 2) * k, (c - length * 0.82) * k)], fill=(250, 251, 255, 255))
        if lume:
            dd.polygon([(c * k, (c - length * 0.93) * k), ((c + width * 0.3) * k, (c - length * 0.78) * k), ((c + width * 0.22) * k, (c - length * 0.25) * k),
                        ((c - width * 0.22) * k, (c - length * 0.25) * k), ((c - width * 0.3) * k, (c - length * 0.78) * k)], fill=(232, 246, 226, 255))
        dd.ellipse([(c - S * 0.022) * k, (c - S * 0.022) * k, (c + S * 0.022) * k, (c + S * 0.022) * k], fill=(230, 232, 238, 255))
        out = down(im, S)
        sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        sh.paste((0, 0, 0, 120), (3, 4), out.getchannel("A"))
        sh = sh.filter(ImageFilter.GaussianBlur(3))
        sh.alpha_composite(out)
        return sh
    imgs["hour"] = sword(S * 0.27, S * 0.05, S * 0.05, True)
    imgs["minute"] = sword(S * 0.43, S * 0.06, S * 0.04, True)
    imgs["hour_aod"] = hand_image(S, S * 0.27, S * 0.03, S * 0.02, "#9a9ea8")
    imgs["minute_aod"] = hand_image(S, S * 0.43, S * 0.03, S * 0.014, "#9a9ea8")
    ai, ad = canvas(S)
    for h in range(12):
        x0, y0 = polar(c, c, S * 0.45, h * 30)
        x1, y1 = polar(c, c, S * 0.41, h * 30)
        ad.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(120, 124, 135, 255), width=int(1.5 * SS))
    imgs["aod"] = down(ai, S)

    D = S * 0.245
    slots = [ring_slot(1, S * 0.275, c, D, "WATCH_BATTERY", "slot_left", cfg(1), "#ffffff", cfg(2), sub="#e6e8ee", thick=round(S * 0.011)),
             ring_slot(2, S * 0.725, c, D, "STEP_COUNT", "slot_right", cfg(1), "#ffffff", cfg(2), sub="#e6e8ee", thick=round(S * 0.011))]
    date = text(c - S * 0.0575, S * 0.83 - S * 0.0475, S * 0.115, S * 0.095, "%s", ["[DAY]"], size=23, color="#1d2230", weight="BOLD")
    configs, strings = theme_config(THEMES, label="Dial")
    strings.update({"slot_left": "Left sub-dial", "slot_right": "Right sub-dial"})
    dial = part_image("dial", 0, 0, S, S).replace("<PartImage ", f'<PartImage tintColor="{cfg(0)}" ', 1)
    scene = "\n    ".join([
        group("active", S, [
            dial, full_image("indices", S), full_image("window", S), date,
        ], "active"),
        *slots,
        group("active_top", S, [
            hands(S, "hour", "minute"),
            vector_second(S, S * 0.45, S * 0.11, 1.6, cfg(1), pin=S * 0.012),
        ], "active"),
        group("ambient", S, [full_image("aod", S), hands(S, "hour_aod", "minute_aod")], "ambient"),
    ])
    prev = Image.merge("RGB", [ch.point(lambda v, m=m: v * m // 255) for ch, m in zip(imgs["dial"].split(), hexrgb(THEMES[0][1][0]))]).convert("RGBA")
    prev.alpha_composite(imgs["indices"])
    return {"images": imgs, "scene": scene, "preview": prev.convert("RGB"), "configs": configs, "strings": strings}
