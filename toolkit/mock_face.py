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
    return {"HOUR_0_23": hh, "HOUR_0_11": hh % 12, "HOUR_1_12": (hh % 12) or 12, "MINUTE": mm, "SECOND": ss,
            "HOUR_0_23_MINUTE": hh + mm / 60, "ACCELEROMETER_ANGLE_X": 0, "ACCELEROMETER_ANGLE_Y": 0,
            "COMPLICATION.RANGED_VALUE_VALUE": 74, "COMPLICATION.RANGED_VALUE_MIN": 0, "COMPLICATION.RANGED_VALUE_MAX": 100, "SECOND_MILLISECOND": ss + 0.0, "DAY": 6, "DAY_OF_WEEK_S": "Sun", "BATTERY_PERCENT": 74,
            "STEP_COUNT": 6214, "STEP_GOAL": 8000, "HEART_RATE": 72}


def ev(expr, env):
    py = re.sub(r"\[([A-Z0-9_.]+)\]", lambda m: repr(env.get(m.group(1), 0)), expr)
    py = re.sub(r"(.+?)\?(.+?):(.+)", r"(\2) if (\1) else (\3)", py) if "?" in py else py
    return eval(py, {"clamp": lambda v, a, b: max(a, min(b, v)), "max": max, "min": min})


def rgba(c):
    c = c.lstrip("#")
    if len(c) == 8:
        return (int(c[2:4], 16), int(c[4:6], 16), int(c[6:8], 16), int(c[0:2], 16))
    return hexrgb(c) + (255,)


def fnt(size):
    for n in ("/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(n, int(size))
        except OSError:
            pass
    return ImageFont.load_default(size)


def render(name, S, hhmmss, ambient=False, spec=None, transparent=False):
    if spec is None:
        spec = importlib.import_module(f"faces.{name}").build(S)
    imgs = spec["images"]
    hh, mm, ss = (int(v) for v in hhmmss.split(":"))
    env = env_for(hh, mm, ss)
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
            if vis:
                for ch in el:
                    draw(ch, ox + gx, oy + gy)
        elif tag == "PartImage":
            x, y, w, h = (float(el.get(k)) for k in ("x", "y", "width", "height"))
            alpha, angle = float(el.get("alpha", 255)), 0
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
            h12 = (hh % 12) or 12
            s = (fmt.replace("hh", f"{h12:02d}").replace("h", str(h12)).replace("mm", f"{mm:02d}"))
            glyphs = [bf[f.get("family")][ch] for ch in s]
            scale = float(f.get("size")) / glyphs[0].height
            W = sum(g.width for g in glyphs) * scale
            x = float(el.get("x")) + (float(el.get("width")) - W) / 2
            for g in glyphs:
                gi = g.resize((max(1, round(g.width * scale)), max(1, round(g.height * scale))))
                out.alpha_composite(gi, (round(x), round(float(el.get("y")))))
                x += g.width * scale
        elif tag == "PartText":
            fe = el.find("Text")[0]
            tpl = fe.find("Template")
            vals = [ev(p.get("expression"), env) for p in tpl.findall("Parameter")]
            s = (tpl.text or "") % tuple(vals)
            f = fnt(float(fe.get("size")))
            col = fe.get("color", "#ffffffff")
            rgb = colour(el.get("tintColor")) [:3] if el.get("tintColor") else colour(col)[:3]
            x, y, w, h = (float(el.get(k)) for k in ("x", "y", "width", "height"))
            d = ImageDraw.Draw(out)
            anchor = {"CENTER": "mm", "START": "lm", "END": "rm"}[fe.getparent().get("align") if hasattr(fe, "getparent") else el.find("Text").get("align", "CENTER")]
            px = {"mm": x + w / 2, "lm": x, "rm": x + w}[anchor]
            d.text((px, y + h / 2), s, font=f, fill=rgb, anchor=anchor)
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
                        dl.arc([(cx - w / 2) * k, (cy - w / 2) * k, (cx + w / 2) * k, (cy + w / 2) * k],
                               start - 90, end - 90, fill=col, width=max(1, int(th * k)))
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
            sx, sy = ox + float(el.get("x")), oy + float(el.get("y"))
            pol = el.find("DefaultProviderPolicy")
            want = pol.get("defaultSystemProviderType") if pol is not None else "RANGED_VALUE"
            sample = {"STEP_COUNT": "12,480", "HEART_RATE": "99", "WATCH_BATTERY": "74%"}.get(pol.get("defaultSystemProvider") if pol is not None else "", "74")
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
        elif tag in ("Condition",):
            pass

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
