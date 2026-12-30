"""Chrono: a racing chronograph. Matte black dial, tachymeter bezel, three customisable
sub-dials (battery, steps, heart rate by default) in a tri-compax layout, lume-filled
sword hands and a seconds hand in the accent colour (Racing, Gulf, Taxi, Lime)."""
from faces.lib import *
from faces.guilloche import night_hand

NAME = "Chrono"
CLOCK = "ANALOG"

THEMES = [("Racing", ["#ff3b30", "#ffffff", "#2a2d33"]), ("Gulf", ["#ff8a1f", "#9fd8ff", "#1f3140"]),
          ("Taxi", ["#ffcc00", "#ffffff", "#2e2c22"]), ("Lime", ["#b6ff3b", "#ffffff", "#25301a"])]
TACHY = [500, 400, 300, 250, 200, 180, 160, 150, 140, 130, 120, 110, 100, 90, 85, 80, 75, 70, 65, 60]


# sub-dial centres, shared by the live slots and their always-on recesses
DIALS = ((0.285, 0.5), (0.715, 0.5), (0.5, 0.715))


def night_dial(S):
    """Always-on dial: lume plots, the tachymeter scale caught by light from the upper left, and the three sub-dials
    switched off."""
    c = S / 2
    out = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    # switched-off sub-dials: black inside, a thin soft rim on the live ring's radius that catches the light at the upper
    # left and fades to nothing, and four faint ticks
    rr = round(S * 0.245) / 2 - round(S * 0.012) / 2 - 1
    for fx, fy in DIALS:
        cx, cy = S * fx, S * fy
        ring, rd = canvas(S)
        for a in range(0, 360, 2):
            v = max(0.0, math.cos(math.radians(a - 315))) ** 1.4
            if v:
                rd.arc([(cx - rr - 1) * SS, (cy - rr - 1) * SS, (cx + rr + 1) * SS, (cy + rr + 1) * SS], a - 90, a - 87,
                       fill=(112, 118, 130, round(255 * v)), width=int(2.0 * SS))
        for a in (0, 90, 180, 270):
            x0, y0 = polar(cx, cy, rr - 5, a)
            x1, y1 = polar(cx, cy, rr - 10, a)
            rd.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(62, 66, 74, 255), width=int(1.2 * SS))
        out.alpha_composite(down(ring, S).filter(ImageFilter.GaussianBlur(0.5)))
    lay, d = canvas(S)

    def lamp(a):  # 1 at the upper left, 0 at the lower right
        return 0.5 + 0.5 * math.cos(math.radians(a + 45))
    for m in range(60):  # seconds scale: a tick each second, longer on the fives
        a = m * 6
        long_ = m % 5 == 0
        v = round((82 if long_ else 56) + 70 * lamp(a))
        x0, y0 = polar(c, c, S * 0.385, a)
        x1, y1 = polar(c, c, S * (0.357 if long_ else 0.374), a)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(v, v + 2, v + 8, 255), width=int((2.6 if long_ else 1.6) * SS))
    for val in TACHY:
        a = 3600 / val * 6
        v = round(56 + 90 * lamp(a))
        x0, y0 = polar(c, c, S * 0.397, a)
        x1, y1 = polar(c, c, S * 0.418, a)
        d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(v, v + 2, v + 6, 255), width=int(2.0 * SS))
    for h in range(12):  # lume plots, the same size and place as lit
        if h in (3, 6, 9):
            continue
        x, y = polar(c, c, S * 0.33, h * 30)
        r = S * (0.02 if h == 0 else 0.014) * SS
        d.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=(150, 172, 142, 255), outline=(92, 98, 100, 255), width=int(1.0 * SS))
    out.alpha_composite(down(lay, S))
    return out.convert("RGB")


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
        if v in (500, 300, 200, 160, 140, 110, 100, 90, 85, 75, 60):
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

    def sword(length, width, shadow=True):
        im, dd = canvas(S)
        k = SS
        pts = [(c, c - length), (c + width / 2, c - length * 0.86), (c + width * 0.3, c + S * 0.04), (c - width * 0.3, c + S * 0.04), (c - width / 2, c - length * 0.86)]
        dd.polygon([(x * k, y * k) for x, y in pts], fill=(225, 228, 234, 255))
        inner = [(c, c - length * 0.95), (c + width * 0.32, c - length * 0.84), (c + width * 0.16, c - length * 0.18), (c - width * 0.16, c - length * 0.18), (c - width * 0.32, c - length * 0.84)]
        dd.polygon([(x * k, y * k) for x, y in inner], fill=(232, 246, 222, 255))
        dd.ellipse([(c - S * 0.024) * k, (c - S * 0.024) * k, (c + S * 0.024) * k, (c + S * 0.024) * k], fill=(205, 208, 214, 255))
        out = down(im, S)
        if not shadow:
            return out
        sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        sh.paste((0, 0, 0, 150), (3, 4), out.getchannel("A"))
        sh = sh.filter(ImageFilter.GaussianBlur(3))
        sh.alpha_composite(out)
        return sh
    imgs["hour"] = sword(S * 0.24, S * 0.055)
    imgs["minute"] = sword(S * 0.37, S * 0.045)
    # always-on: the same hands, lume plots and dial, with the lights off
    imgs["hour_aod"] = night_hand(sword(S * 0.24, S * 0.055, shadow=False), lo=130, hi=214)
    imgs["minute_aod"] = night_hand(sword(S * 0.37, S * 0.045, shadow=False), lo=130, hi=214)
    imgs["aod"] = night_dial(S)
    hub, hd = canvas(S)
    hd.ellipse([(c - 10) * SS, (c - 10) * SS, (c + 10) * SS, (c + 10) * SS], fill=(255, 255, 255, 255))
    hd.ellipse([(c - 4) * SS, (c - 4) * SS, (c + 4) * SS, (c + 4) * SS], fill=(40, 40, 44, 255))
    imgs["hub_aod"] = down(hub, S)
    mark, md = canvas(S)  # accent index at 12, outside the big lume plot
    md.polygon([(x * SS, y * SS) for x, y in ((c - 8, c - S * 0.385), (c + 8, c - S * 0.385), (c, c - S * 0.385 + 13))], fill=(255, 255, 255, 255))
    imgs["mark_aod"] = down(mark, S)

    D = S * 0.245
    th = round(S * 0.012)
    slots = [ring_slot(1, S * DIALS[0][0], c, D, "WATCH_BATTERY", "slot_left", cfg(0), cfg(1), cfg(2), thick=th),
             ring_slot(2, S * DIALS[1][0], c, D, "STEP_COUNT", "slot_right", cfg(0), cfg(1), cfg(2), thick=th),
             ring_slot(3, c, S * DIALS[2][1], D, "HEART_RATE", "slot_bottom", cfg(0), cfg(1), cfg(2), thick=th)]
    pin = round(S * 0.01)
    configs, strings = theme_config(THEMES, label="Accent")
    strings.update({"slot_left": "Left", "slot_right": "Right", "slot_bottom": "Bottom"})
    date, date_aod = (text(0, S * 0.235, S, 30, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY]"], size=20, color=col, letter_spacing=0.2)
                      for col in ("#c9ccd4", "#868a94"))
    accent = [part_image(res, 0, 0, S, S, alpha=170).replace("<PartImage ", f'<PartImage tintColor="{cfg(0)}" ', 1)
              for res in ("mark_aod", "hub_aod")]
    scene = "\n    ".join([
        group("active", S, [
            full_image("bg", S),
            date,
        ], "active"),
        *slots,
        group("active_top", S, [
            hands(S, "hour", "minute"),
            vector_second(S, S * 0.4, S * 0.1, 1.8, cfg(0), pin=pin, tip=(S * 0.05, cfg(0))),
        ], "active"),
        group("ambient", S, [full_image("aod", S), date_aod, accent[0], hands(S, "hour_aod", "minute_aod"), accent[1]], "ambient"),
    ])
    return {"images": imgs, "scene": scene, "preview": imgs["bg"], "configs": configs, "strings": strings}
