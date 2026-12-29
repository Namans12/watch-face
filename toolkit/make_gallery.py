#!/usr/bin/env python3
"""Put every face on one self-contained HTML page: filter, sort, mark keep / refine / drop, copy the picks.

    python3 toolkit/make_gallery.py                  # collection/gallery.html, the public faces
    python3 toolkit/make_gallery.py --local          # collection-local/gallery.html, plus the faces in collection_local.json
    python3 toolkit/make_gallery.py --local --only H J   # re-render just these categories, reuse the rest

Everything the page shows is read from the face itself: data fields and seconds from its XML, colourways from its
configuration, colour family and brightness from the render. Descriptions come from docs/FACES.md.
"""
import argparse
import base64
import colorsys
import importlib
import io
import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
os.environ.setdefault("MOCK_DATE", "2026-12-18")
import make_collection as mc  # noqa: E402
import mock_face  # noqa: E402

S, TIME = 438, "10:08:32"
NEW = "KL"  # categories added since the owner last marked faces: they get a "New" filter
CACHE = HERE / "build" / "gallery"
FIELDS = [("Date", r"\[DAY\]|\[DAY_0_31\]|\[DAY_1_31\]"), ("Seconds", r"\[SECOND"), ("Battery", r"\[BATTERY_PERCENT\]|WATCH_BATTERY"),
          ("Steps", r"\[STEP_(COUNT|PERCENT)\]|\"STEP_COUNT\""), ("Heart rate", r"\[HEART_RATE\]|\"HEART_RATE\""),
          ("Moon phase", r"\bmoon_phases\b"), ("Wrist tilt", r"\[ACCELEROMETER")]


def uri(im, size, q):
    if size != im.width:
        im = im.resize((size, size), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=q, method=6)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def lit(im):
    h = im.convert("L").histogram()
    return round(100 * sum(h[40:]) / (S * S * 0.785), 1)


def family(im):
    """Name the colour a person would call the face, plus a hue (for sorting) and mean brightness 0-100."""
    m = Image.new("L", (80, 80), 0)
    ImageDraw.Draw(m).ellipse((3, 3, 76, 76), fill=255)
    px = [p[:3] for p, a in zip(im.convert("RGB").resize((80, 80), Image.LANCZOS).getdata(), m.getdata()) if a]
    bins, sat, val = [0.0] * 36, 0.0, 0.0
    for r, g, b in px:
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        w = s * v
        bins[int(h * 36) % 36] += w
        sat += w
        val += (0.3 * r + 0.59 * g + 0.11 * b) / 255
    n = len(px)
    sat, val = sat / n, val / n
    hue = max(range(36), key=lambda i: bins[i - 1] + 2 * bins[i] + bins[(i + 1) % 36]) * 10 + 5
    if sat < 0.075:
        name = "Black" if val < 0.24 else "White" if val > 0.62 else "Grey"
    elif sat < 0.13 and val > 0.62:
        name = "White"
    elif hue < 15 or hue >= 345:
        name = "Red"
    elif hue < 70:
        name = "Brown and gold" if sat < 0.55 else "Orange"
    elif hue < 170:
        name = "Green"
    elif hue < 255:
        name = "Blue"
    else:
        name = "Purple and pink"
    return name, hue, round(val * 100)


def one(name):
    mod = importlib.import_module(f"faces.{name}")
    spec = mod.build(S)
    im = mock_face.render(name, S, TIME, spec=spec)
    aod = mock_face.render(name, S, TIME, ambient=True, spec=spec)
    cfg, strings = spec.get("configs") or "", spec.get("strings") or {}
    ways = []
    for c in re.findall(r"<ColorConfiguration.*?</ColorConfiguration>", cfg, re.S)[:1]:
        for o in re.findall(r"<ColorOption .*?/>", c, re.S):
            sp = dict(spec, configs=cfg.replace(c, re.sub(r"(<ColorConfiguration[^>]*>).*(</ColorConfiguration>)", lambda g: g[1] + o + g[2], c, flags=re.S)))
            key = re.search(r'displayName="([^"]+)"', o)[1]
            ways.append([strings.get(key, key), uri(mock_face.render(name, S, TIME, spec=sp), 330, 78)])
    xml = str(spec["scene"]) + cfg + " ".join(re.findall(r"\bmoon_phases\b", Path(mod.__file__).read_text()))  # drawn from date maths
    fam, hue, val = family(im)
    apks = sorted((HERE / "build" / f"face-{name}").glob("*.apk"), key=lambda p: p.stat().st_mtime)
    return {"id": name, "name": mod.NAME, "kind": mod.CLOCK.capitalize(), "img": uri(im, S, 84), "aod": uri(aod, 330, 78),
            "ways": ways if len(ways) > 1 else [], "shows": [f for f, rx in FIELDS if re.search(rx, xml)], "colour": fam, "hue": hue,
            "bright": val, "lit": lit(aod), "kb": round(apks[-1].stat().st_size / 1024) if apks else None}


def read(name):
    """The public file in docs/ plus its local counterpart, when there is one."""
    return "\n".join(p.read_text() for p in (REPO / "docs" / name, REPO / "collection-local" / name) if p.exists())


def notes():
    out = {}
    for sec in read("FACES.md").split("\n## ")[1:]:
        m, w = re.search(r"toolkit/faces/(\w+)\.py", sec), re.search(r"\*\*What moves:\*\* (.*)", sec)
        if m and w:
            out[m[1]] = w[1].replace("`", "")
    return out


def gaps():
    return dict(re.findall(r"^\| \w+ \| `(\w+)` \| (.*) \|$", read("KNOWN-GAPS.md"), re.M))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--local", action="store_true")
    ap.add_argument("--only", nargs="*", default=[])
    ap.add_argument("--jobs", type=int, default=max(2, (os.cpu_count() or 4) - 2))
    a = ap.parse_args()
    cats = [(c, t, n, False) for c, (_, t, n) in mc.CATEGORIES.items()]
    if a.local and mc.LOCAL.exists():
        cats += [(c, t, n, True) for c, (_, t, n) in json.loads(mc.LOCAL.read_text()).items()]
    CACHE.mkdir(parents=True, exist_ok=True)
    todo = [n for c, _, names, _ in cats for _, n in mc.coded(c, names) if not (CACHE / f"{n}.json").exists() or not a.only or c in a.only]
    with ProcessPoolExecutor(a.jobs) as ex:
        for d in ex.map(one, todo):
            (CACHE / f"{d['id']}.json").write_text(json.dumps(d))
    text, weak, faces = notes(), gaps(), []
    for c, title, names, local in cats:
        for code, n in mc.coded(c, names):
            d = json.loads((CACHE / f"{n}.json").read_text())
            faces.append({**d, "code": code, "cat": c, "local": local, "about": text.get(n, ""), "gap": weak.get(n, ""), "fresh": c in NEW})
    font = base64.b64encode((HERE / "faces/fonts/Outfit.ttf").read_bytes()).decode()
    page = (HERE / "gallery_template.html").read_text()
    data = json.dumps({"cats": [[c, t, l] for c, t, _, l in cats], "faces": faces}, ensure_ascii=False).replace("</", "<\\/")
    out = REPO / ("collection-local" if a.local else "collection") / "gallery.html"
    out.write_text(page.replace("/*FONT*/", font).replace("/*DATA*/", data))
    print(out, len(faces), "faces", round(out.stat().st_size / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
