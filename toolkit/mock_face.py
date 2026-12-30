#!/usr/bin/env python3
"""Approximate a built face on the Mac (no watch): renders the active group at a given time.

    python3 mock_face.py cascade orbit ... [--time 10:08:32] [--size 438] [--ambient]
Writes faces/shots/<name>.mock.png and a contact sheet faces/shots/_sheet.png.
Covers the subset of WFF this collection uses; it's a design preview, not an emulator.
"""
import argparse
import importlib
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from faces.lib import circle_clip, hexrgb  # noqa: E402

SHOTS = HERE / "faces" / "shots"


def env_for(hh, mm, ss):
    # Sample date: Sun 6 Dec by default; MOCK_DATE=YYYY-MM-DD renders another (e.g. 2026-12-18 = Fri 18 Dec).
    import datetime
    import os
    dt = datetime.date.fromisoformat(os.environ.get("MOCK_DATE", "2026-12-06"))
    dow = dt.isoweekday() % 7 + 1  # WFF [DAY_OF_WEEK]: 1 = Sunday ... 7 = Saturday
    return {"HOUR_0_23": hh, "HOUR_0_11": hh % 12, "HOUR_1_12": (hh % 12) or 12, "MINUTE": mm, "SECOND": ss,
            "HOUR_0_23_MINUTE": hh + mm / 60, "ACCELEROMETER_ANGLE_X": 0, "ACCELEROMETER_ANGLE_Y": 0,
            "COMPLICATION.RANGED_VALUE_VALUE": 74, "COMPLICATION.RANGED_VALUE_MIN": 0, "COMPLICATION.RANGED_VALUE_MAX": 100, "SECOND_MILLISECOND": ss + 0.0,
            "DAY": dt.day, "DAY_OF_WEEK": dow, "DAY_OF_WEEK_S": dt.strftime("%a"), "DAY_OF_WEEK_F": dt.strftime("%A"),
            "MONTH": dt.month, "MONTH_S": dt.strftime("%b"), "MONTH_F": dt.strftime("%B"), "YEAR": dt.year,
            "BATTERY_PERCENT": 74, "STEP_COUNT": 6214, "STEP_GOAL": 8000, "HEART_RATE": 72}


def _ternary(e):
    """C-style `a ? b : c` (nested on the right) to Python."""
    depth = 0
    for i, ch in enumerate(e):
        depth += (ch == "(") - (ch == ")")
        if ch == "?" and depth == 0:
            d = n = 0
            for j in range(i + 1, len(e)):
                d += (e[j] == "(") - (e[j] == ")")
                if d == 0 and e[j] == "?":
                    n += 1
                elif d == 0 and e[j] == ":":
                    if n == 0:
                        return f"(({_ternary(e[i + 1:j])}) if ({_ternary(e[:i])}) else ({_ternary(e[j + 1:])}))"
                    n -= 1
    out, i = "", 0
    while i < len(e):  # recurse into parentheses
        if e[i] == "(":
            d, j = 1, i + 1
            while d:
                d += (e[j] == "(") - (e[j] == ")")
                j += 1
            out += "(" + ",".join(_ternary(x) for x in _args(e[i + 1:j - 1])) + ")"
            i = j
        else:
            out += e[i]
            i += 1
    return out


def _args(e):
    parts, d, cur = [], 0, ""
    for ch in e:
        d += (ch == "(") - (ch == ")")
        if ch == "," and d == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    return parts + [cur]


FUNCS = {"clamp": lambda v, a, b: max(a, min(b, v)), "max": max, "min": min, "abs": abs, "floor": math.floor, "ceil": math.ceil,
         "round": round, "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "rad": math.radians, "fract": lambda v: v - math.floor(v)}


def ev(expr, env):
    py = _ternary(expr.replace("&&", " and ").replace("||", " or ").replace("null", "None"))
    py = re.sub(r"\[([A-Z0-9_.]+)\]", lambda m: repr(env.get(m.group(1), 0)), py)
    return eval(py.strip(), dict(FUNCS))


def rgba(c):
    c = c.lstrip("#")
    if len(c) == 8:
        return (int(c[2:4], 16), int(c[4:6], 16), int(c[6:8], 16), int(c[0:2], 16))
    return hexrgb(c) + (255,)


def fnt(size, weight="NORMAL"):
    for n in ("/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        try:
            f = ImageFont.truetype(n, int(size))
            w = {"THIN": 100, "LIGHT": 300, "NORMAL": 400, "MEDIUM": 500, "SEMI_BOLD": 600, "BOLD": 700, "EXTRA_BOLD": 800, "BLACK": 900}.get(weight, 400)
            try:
                f.set_variation_by_axes([w if b"eight" in ax["name"] else ax["default"] for ax in f.get_variation_axes()])
            except (OSError, TypeError):
                pass
            return f
        except OSError:
            pass
    return ImageFont.load_default(size)


def render(name, S, hhmmss, ambient=False, spec=None, transparent=False, data=None, trace=None):
    """data: env overrides (e.g. {"BATTERY_PERCENT": 100}). trace: a list that collects one dict per drawn
    text (string, font size, box, ink corners after rotation), used by audit_faces.py."""
    if spec is None:
        spec = importlib.import_module(f"faces.{name}").build(S)
    imgs = spec["images"]
    hh, mm, ss = (int(v) for v in hhmmss.split(":"))
    env = {**env_for(hh, mm, ss), **(data or {})}
    h24 = env.get('_24H')
    env.setdefault('IS_24_HOUR_MODE', bool(h24))
    rots = []  # enclosing group rotations, outermost first
    bf = {}
    if spec.get("bitmap_fonts"):
        for f in ET.fromstring(f"<r>{spec['bitmap_fonts']}</r>"):
            bf[f.get("name")] = {ch.get("name"): imgs[ch.get("resource")] for ch in f}
    theme = {}
    if spec.get("configs"):
        for cc in ET.fromstring(f"<r>{spec['configs']}</r>"):
            opt = cc.find("ColorOption")
            theme[cc.get("id")] = opt.get("colors").split()

    def colour(cs):
        if cs.startswith("[CONFIGURATION."):
            cid, i = cs.strip("[]").split(".")[1:3]
            return rgba(theme[cid][int(i)])
        return rgba(cs) if not cs.startswith("[") else (255, 255, 255, 255)
    root = ET.fromstring(f"<r>{spec['scene']}</r>")
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0 if transparent else 255))

    def note(s, size, kind, box, ink):
        """Record a drawn string; ink corners follow the enclosing rotations."""
        if trace is None:
            return
        pts = [(ink[0], ink[1]), (ink[2], ink[1]), (ink[2], ink[3]), (ink[0], ink[3])]
        for ang, cx, cy in reversed(rots):
            a = math.radians(ang)
            pts = [(cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a), cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a)) for x, y in pts]
        trace.append({"text": s, "size": size, "kind": kind, "box": box, "ink": ink, "pts": pts})

    def bitmap_run(s, fe, x0, y0, w0, align, kind, bh, tint=None, alpha=255):
        table = bf[fe.get("family")]
        missing = [ch for ch in s if ch not in table]
        if missing and trace is not None:
            trace.append({"text": s, "missing": "".join(missing)})
        gl = [table[ch] for ch in s if ch in table]
        if not gl:
            return
        sc = float(fe.get("size")) / max(g.height for g in gl)
        W = sum(g.width for g in gl) * sc
        x = x0 + {"CENTER": (w0 - W) / 2, "START": 0, "END": w0 - W}[align]
        l = t = 1e9
        r = b = -1e9
        for g in gl:
            gi = g.resize((max(1, round(g.width * sc)), max(1, round(g.height * sc)))) if abs(sc - 1) > 1e-3 else g
            gi = gi.convert("RGBA")
            if tint or alpha < 255:
                m4 = (colour(tint)[:3] if tint else (255, 255, 255)) + (alpha,)
                out.alpha_composite(Image.merge("RGBA", [c.point(lambda v, m=m: int(v * m / 255)) for c, m in zip(gi.split(), m4)]), (max(0, round(x)), max(0, round(y0))))
            else:
                out.alpha_composite(gi, (max(0, round(x)), max(0, round(y0))))
            bb = gi.getchannel("A").point(lambda v: 255 if v > 120 else 0).getbbox()
            if bb:
                l, t, r, b = min(l, x + bb[0]), min(t, y0 + bb[1]), max(r, x + bb[2]), max(b, y0 + bb[3])
            x += g.width * sc
        if r > l:
            note(s, float(fe.get("size")), kind, (x0, y0, x0 + w0, y0 + bh), (l, t, r, b))

    def sysfont(s, fe, bx, align, tint, kind, alpha=255):
        f = fnt(float(fe.get("size")), fe.get("weight", "NORMAL"))
        col = colour(tint or fe.get("color", "#ffffffff"))
        x, y, w, h = bx
        anchor = {"CENTER": "mm", "START": "lm", "END": "rm"}[align]
        px = {"mm": x + w / 2, "lm": x, "rm": x + w}[anchor]
        lay = Image.new("RGBA", out.size, col[:3] + (0,))
        d = ImageDraw.Draw(lay)
        d.text((px, y + h / 2), s, font=f, fill=col[:3] + (int(col[3] * alpha / 255),), anchor=anchor)
        out.alpha_composite(lay)
        if s.strip():
            note(s, float(fe.get("size")), kind, (x, y, x + w, y + h), d.textbbox((px, y + h / 2), s, font=f, anchor=anchor))

    def spin(el, ang, cx, cy, body):
        """Run body() on its own layer, rotated by ang about (cx, cy)."""
        nonlocal out
        if not ang:
            return body()
        saved, out = out, Image.new("RGBA", out.size, (0, 0, 0, 0))
        rots.append((ang, cx, cy))
        body()
        rots.pop()
        saved.alpha_composite(out.rotate(-ang, resample=Image.BICUBIC, center=(cx, cy)))
        out = saved

    def angle_of(el):
        ang = float(el.get("angle", 0))
        for tr in el.findall("Transform"):
            if tr.get("target") == "angle":
                ang = ev(tr.get("value"), env)
        return ang

    def draw(el, ox=0, oy=0):
        tag = el.tag
        if tag == "Group":
            amb = [v for v in el if v.tag == "Variant"]
            vis = int(el.get("alpha", 255)) > 0
            if amb:
                vis = ambient == (amb[0].get("value") != "0")
            gx, gy = float(el.get("x", 0)), float(el.get("y", 0))
            for tr in el.findall("Transform"):
                if tr.get("target") == "y":
                    gy = ev(tr.get("value"), env)
                elif tr.get("target") == "x":
                    gx = ev(tr.get("value"), env)
            for tr in el.findall("Transform"):
                if tr.get("target") == "alpha" and not amb:
                    vis = ev(tr.get("value"), env) > 0
            if vis:
                gw, gh = float(el.get("width", S)), float(el.get("height", S))
                spin(el, angle_of(el), ox + gx + gw * float(el.get("pivotX", 0.5)), oy + gy + gh * float(el.get("pivotY", 0.5)),
                     lambda: [draw(ch, ox + gx, oy + gy) for ch in el])
        elif tag == "Condition":
            ex = {e.get("name"): e.text for e in el.findall("Expressions/Expression")}
            for cmp_ in el.findall("Compare"):
                if ev(ex[cmp_.get("expression")], env):
                    return [draw(ch, ox, oy) for ch in cmp_]
            for df in el.findall("Default"):
                for ch in df:
                    draw(ch, ox, oy)
        elif tag == "PartImage":
            x, y, w, h = (float(el.get(k)) for k in ("x", "y", "width", "height"))
            alpha, angle = float(el.get("alpha", 255)), float(el.get("angle", 0))
            for tr in el.findall("Transform"):
                v = ev(tr.get("value"), env)
                if tr.get("target") == "angle":
                    angle = v
                elif tr.get("target") == "alpha":
                    alpha = v
                elif tr.get("target") == "y":
                    y = v
            if alpha <= 0:
                return
            res = el.find("Image").get("resource")
            if res.startswith("["):
                return
            im = imgs[res].convert("RGBA").resize((round(w), round(h)))
            if alpha < 255:
                im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha / 255)))
            if el.get("tintColor"):
                tc = colour(el.get("tintColor"))
                im = Image.merge("RGBA", [ch.point(lambda v, m=m: v * m // 255) for ch, m in zip(im.split(), tc[:3] + (255,))])
            if angle:
                im = im.rotate(-angle, resample=Image.BICUBIC)
            out.alpha_composite(im, (round(ox + x), round(oy + y)))
        elif tag == "AnalogClock":
            ang = {"HourHand": (hh % 12 + mm / 60) * 30, "MinuteHand": (mm + ss / 60) * 6, "SecondHand": ss * 6}
            for hand in el:
                im = imgs[hand.get("resource")].convert("RGBA")
                out.alpha_composite(im.rotate(-ang[hand.tag], resample=Image.BICUBIC, center=(S / 2, S / 2)))
        elif tag == "DigitalClock":
            tt = el.find("TimeText")
            fmt, f = tt.get("format"), tt.find("BitmapFont")
            h12 = hh if h24 else ((hh % 12) or 12)
            s = (fmt.replace("hh", f"{h12:02d}").replace("h", str(h12)).replace("mm", f"{mm:02d}").replace("ss", f"{ss:02d}"))
            bx = (ox + float(el.get("x")), oy + float(el.get("y")), float(el.get("width")), float(el.get("height")))
            if f is None:
                sysfont(s, tt.find("Font"), bx, tt.get("align", "CENTER"), None, "time")
            else:
                bitmap_run(s, f, bx[0], bx[1], bx[2], tt.get("align", "CENTER"), "time", bx[3], el.get("tintColor"))
        elif tag == "PartText":
            alpha = float(el.get("alpha", 255))
            for tr in el.findall("Transform"):
                if tr.get("target") == "alpha":
                    alpha = ev(tr.get("value"), env)
            if alpha <= 0:
                return
            tx = el.find("Text")
            fe = tx[0]
            tpl = fe.find("Template")
            vals = [ev(p.get("expression"), env) for p in tpl.findall("Parameter")]
            s = ((tpl.text or "") % tuple(vals)) if vals else (tpl.text or "").replace("%%", "%")
            x, y, w, h = (float(el.get(k)) for k in ("x", "y", "width", "height"))
            bx = (ox + x, oy + y, w, h)
            al = tx.get("align", "CENTER")
            spin(el, angle_of(el), bx[0] + w * float(el.get("pivotX", 0.5)), bx[1] + h * float(el.get("pivotY", 0.5)),
                 lambda: bitmap_run(s, fe, bx[0], bx[1], w, al, "bitmap", h, el.get("tintColor"), alpha) if fe.tag == "BitmapFont"
                 else sysfont(s, fe, bx, al, el.get("tintColor"), "system", alpha))
        elif tag == "PartDraw":
            px0, py0 = ox + float(el.get("x", 0)), oy + float(el.get("y", 0))
            pw, ph = float(el.get("width")), float(el.get("height"))
            rot = 0
            for tr in el.findall("Transform"):
                if tr.get("target") == "angle":
                    rot = ev(tr.get("value"), env)
            k = 3
            lay = Image.new("RGBA", (round(pw * k), round(ph * k)), (0, 0, 0, 0))
            dl = ImageDraw.Draw(lay)

            def paint(sh):
                st, fl = sh.find("Stroke"), sh.find("Fill")
                if st is not None:
                    grad = st.find("SweepGradient")
                    cs = st.get("color", "#ffffffff")
                    if grad is not None:
                        cs = grad.get("colors").split()[-1]
                    return None, colour(cs), float(st.get("thickness", 1))
                if fl is not None:
                    cs = fl.get("color", "#ffffffff")
                    return colour(cs), None, 0
                return None, None, 0
            for sh in el:
                if sh.tag == "Arc":
                    cx, cy, w = float(sh.get("centerX")), float(sh.get("centerY")), float(sh.get("width"))
                    start = float(sh.get("startAngle"))
                    end = float(sh.get("endAngle"))
                    for tr in sh.findall("Transform"):
                        if tr.get("target") == "endAngle":
                            end = ev(tr.get("value"), env)
                    _, col, th = paint(sh)
                    if col and end != start:
                        # The watch centres a stroke on its radius; Pillow draws it inward, so grow the box by half a stroke.
                        lw = max(1, int(th * k))
                        r, hw = w / 2 * k, lw / 2
                        dl.arc([cx * k - r - hw, cy * k - r - hw, cx * k + r + hw, cy * k + r + hw],
                               start - 90, end - 90, fill=col, width=lw)
                        st = sh.find("Stroke")
                        if st is not None and st.get("cap") == "ROUND" and abs(end - start) < 360 and col[3] == 255:
                            for a in (start, end):
                                ex, ey = cx * k + r * math.sin(math.radians(a)), cy * k - r * math.cos(math.radians(a))
                                dl.ellipse([ex - hw, ey - hw, ex + hw, ey + hw], fill=col)
                elif sh.tag == "Line":
                    _, col, th = paint(sh)
                    if col:
                        dl.line([float(sh.get(a)) * k for a in ("startX", "startY", "endX", "endY")], fill=col, width=max(1, int(th * k)))
                elif sh.tag == "Ellipse":
                    fill, col, th = paint(sh)
                    x, y, w, h = (float(sh.get(a)) * k for a in ("x", "y", "width", "height"))
                    dl.ellipse([x, y, x + w, y + h], fill=fill, outline=col, width=max(1, int(th * k)) if col else 1)
            lay = lay.resize((round(pw), round(ph)), Image.LANCZOS)
            if rot:
                lay = lay.rotate(-rot, resample=Image.BICUBIC)
            out.alpha_composite(lay, (round(px0), round(py0)))
        elif tag == "ComplicationSlot":
            if ambient and any(v.get("target") == "alpha" and v.get("value") == "0" for v in el.findall("Variant")):
                return  # the watch hides these on always-on
            sx, sy = ox + float(el.get("x")), oy + float(el.get("y"))
            pol = el.find("DefaultProviderPolicy")
            want = pol.get("defaultSystemProviderType") if pol is not None else "RANGED_VALUE"
            sample = {"STEP_COUNT": "12,480", "HEART_RATE": "99", "WATCH_BATTERY": f"{env['BATTERY_PERCENT']}%"}.get(pol.get("defaultSystemProvider") if pol is not None else "", "74")
            for comp in el.findall("Complication"):
                if comp.get("type") != want:
                    continue
                for ch in comp:
                    if ch.tag == "PartDraw":
                        draw(ch, sx, sy)
                both = comp.find("Condition/Compare[@expression='both']")
                if both is None:
                    continue
                dd = ImageDraw.Draw(out)
                for ch in both:
                    x, y, w, h = (float(ch.get(k)) for k in ("x", "y", "width", "height"))
                    if ch.tag == "PartImage":  # icon placeholder: a glyph-like blob inside the icon box
                        m = w * 0.18
                        dd.rounded_rectangle([sx + x + m, sy + y + m * 1.3, sx + x + w - m, sy + y + h - m * 1.3], radius=w * 0.15, fill=colour(ch.get("tintColor", "#ffffffff")))
                    elif ch.tag == "PartText":
                        fs = float(ch.find("Text/Font").get("size"))
                        dd.text((sx + x + w / 2, sy + y + h / 2), sample, font=fnt(fs * 1.15), fill=colour(ch.find("Text/Font").get("color"))[:3], anchor="mm")

    for el in root:
        draw(el)
    return out if transparent else circle_clip(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("faces", nargs="+")
    ap.add_argument("--time", default="10:08:32")
    ap.add_argument("--size", type=int, default=438)
    ap.add_argument("--ambient", action="store_true")
    a = ap.parse_args()
    from build_face import FACES
    names = FACES if a.faces == ["all"] else a.faces
    SHOTS.mkdir(parents=True, exist_ok=True)
    tiles = []
    for n in names:
        im = render(n, a.size, a.time, a.ambient)
        im.save(SHOTS / f"{n}{'.aod' if a.ambient else ''}.mock.png")
        tiles.append(im)
    cols = min(3, len(tiles))
    rows = math.ceil(len(tiles) / cols)
    S = a.size
    sheet = Image.new("RGB", (cols * (S + 16) + 16, rows * (S + 16) + 16), (26, 28, 32))
    for i, t in enumerate(tiles):
        sheet.paste(t, (16 + (i % cols) * (S + 16), 16 + (i // cols) * (S + 16)), t)
    p = SHOTS / f"_sheet{'_aod' if a.ambient else ''}.png"
    sheet.save(p)
    print(p)


if __name__ == "__main__":
    main()
