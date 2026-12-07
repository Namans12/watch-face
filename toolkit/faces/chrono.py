"""Chrono: a racing chronograph. Matte black dial, tachymeter bezel, three customisable
sub-dials (battery, steps, heart rate by default) in a tri-compax layout, lume-filled
sword hands and a seconds hand in the accent colour (Racing, Gulf, Taxi, Lime)."""
from faces.lib import *

NAME = "Chrono"
CLOCK = "ANALOG"

THEMES = [("Racing", ["#ff3b30", "#ffffff", "#2a2d33"]), ("Gulf", ["#ff8a1f", "#9fd8ff", "#1f3140"]),
          ("Taxi", ["#ffcc00", "#ffffff", "#2e2c22"]), ("Lime", ["#b6ff3b", "#ffffff", "#25301a"])]
TACHY = [500, 400, 300, 250, 200, 180, 160, 150, 140, 130, 120, 110, 100, 90, 80, 75, 70, 65, 60]


def build(S):
    c = S / 2
    imgs = {}
    bg = radial(S, [(0, "#1a1c20"), (0.62, "#0d0e10"), (0.8, "#060607"), (1, "#000000")], radius=S * 0.5, dither=1.6).convert("RGBA")
    lay, d = canvas(S)
    rb = S * 0.39  # bezel inner edge
    d.ellipse([(c - rb) * SS, (c - rb) * SS, (c + rb) * SS, (c + rb) * SS], outline=(80, 84, 92, 255), width=int(1.0 * SS))
    lab = font("SpaceGrotesk", S * 0.03 * SS, wght=500)
    for v in TACHY:  # tachymeter: speed over a 1-unit distance timed in seconds
        sec = 3600 / v
        a = sec * 6
        x0, y0 = polar(c, c, S * 0.395, a)
        x1, y1 = polar(c, c, S * 0.415, a)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(220, 222, 228, 220), width=int(1.2 * SS))
        if v in (500, 300, 200, 150, 120, 100, 90, 80, 70, 60):
            g = Image.new("L", (int(S * 0.12 * SS), int(S * 0.06 * SS)), 0)
            ImageDraw.Draw(g).text((g.width / 2, g.height / 2), str(v), font=lab, fill=235, anchor="mm")
            g = g.rotate(-a, resample=Image.BICUBIC, expand=True)
            x, y = polar(c, c, S * 0.452, a)
            lay.alpha_composite(tint(g, (230, 232, 238)), (round(x * SS - g.width / 2), round(y * SS - g.height / 2)))
    for m in range(300):  # fifth-second track
        a = m * 1.2
        long_ = m % 25 == 0
        x0, y0 = polar(c, c, S * 0.385, a)
        x1, y1 = polar(c, c, S * (0.355 if long_ else 0.372 if m % 5 == 0 else 0.378), a)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(210, 214, 222, 220 if long_ else 120), width=int((1.6 if long_ else 0.7) * SS))
    for h in range(12):  # lume plots
        if h in (3, 6, 9):
            continue
        x, y = polar(c, c, S * 0.33, h * 30)
        r = S * (0.02 if h == 0 else 0.014) * SS
        d.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=(232, 244, 222, 255), outline=(150, 154, 160, 255), width=int(0.8 * SS))
    bg.alpha_composite(down(lay, S))
    imgs["bg"] = bg.convert("RGB")

    def sword(length, width):
        im, dd = canvas(S)
        k = SS
        pts = [(c, c - length), (c + width / 2, c - length * 0.86), (c + width * 0.3, c + S * 0.04), (c - width * 0.3, c + S * 0.04), (c - width / 2, c - length * 0.86)]
        dd.polygon([(x * k, y * k) for x, y in pts], fill=(225, 228, 234, 255))
        inner = [(c, c - length * 0.95), (c + width * 0.32, c - length * 0.84), (c + width * 0.16, c - length * 0.18), (c - width * 0.16, c - length * 0.18), (c - width * 0.32, c - length * 0.84)]
        dd.polygon([(x * k, y * k) for x, y in inner], fill=(232, 246, 222, 255))
        dd.ellipse([(c - S * 0.024) * k, (c - S * 0.024) * k, (c + S * 0.024) * k, (c + S * 0.024) * k], fill=(205, 208, 214, 255))
        out = down(im, S)
        sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        sh.paste((0, 0, 0, 150), (3, 4), out.getchannel("A"))
        sh = sh.filter(ImageFilter.GaussianBlur(3))
        sh.alpha_composite(out)
        return sh
    imgs["hour"] = sword(S * 0.24, S * 0.055)
    imgs["minute"] = sword(S * 0.37, S * 0.045)
    imgs["hour_aod"] = hand_image(S, S * 0.24, S * 0.03, S * 0.024, "#8fa08a")
    imgs["minute_aod"] = hand_image(S, S * 0.37, S * 0.03, S * 0.018, "#8fa08a")
    ai, ad = canvas(S)
    for h in range(12):
        x, y = polar(c, c, S * 0.33, h * 30)
        r = S * 0.008 * SS
        ad.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=(110, 125, 105, 255))
    imgs["aod"] = down(ai, S)

    D = S * 0.245
    th = round(S * 0.012)
    slots = [ring_slot(1, S * 0.285, c, D, "WATCH_BATTERY", "slot_left", cfg(0), cfg(1), cfg(2), thick=th),
             ring_slot(2, S * 0.715, c, D, "STEP_COUNT", "slot_right", cfg(0), cfg(1), cfg(2), thick=th),
             ring_slot(3, c, S * 0.715, D, "HEART_RATE", "slot_bottom", cfg(0), cfg(1), cfg(2), thick=th)]
    pin = round(S * 0.01)
    configs, strings = theme_config(THEMES, label="Accent")
    strings.update({"slot_left": "Left", "slot_right": "Right", "slot_bottom": "Bottom"})
    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S),
            text(0, S * 0.235, S, 30, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=20, color="#c9ccd4", letter_spacing=0.2),
        ], "active"),
        *slots,
        group("active_top", S, [
            hands(S, "hour", "minute"),
            vector_second(S, S * 0.4, S * 0.1, 1.8, cfg(0), pin=pin, tip=(S * 0.05, cfg(0))),
        ], "active"),
        group("ambient", S, [full_image("aod", S), hands(S, "hour_aod", "minute_aod")], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "preview": imgs["bg"], "configs": configs, "strings": strings}
