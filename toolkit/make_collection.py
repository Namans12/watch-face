#!/usr/bin/env python3
"""Sort every face into collection/<category>/ with previews, so faces can be browsed and picked by code.

    python3 toolkit/make_collection.py            # all categories
    python3 toolkit/make_collection.py D E        # just these

Each face gets <code>-<name>.png and <code>-<name>-always-on.png; each category gets a labelled _sheet.png.
collection/README.md is the index. Faces in LOCAL (toolkit/collection_local.json, git-ignored) go to
collection-local/, which is never committed. Install one with: python3 toolkit/build_face.py <name>
"""
import importlib
import json
import os
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
os.environ.setdefault("MOCK_DATE", "2026-12-18")
import mock_face  # noqa: E402

# A code is a position in its list, and the owner refers to faces by code. So a removed face leaves None behind: never close the gap.
CATEGORIES = {
    "A": ("originals", "Originals", ["cascade", "orbit", None, None, None, None, None, None, "pulse", None,
                                     "dune", "dune_digital", "trio", "lumen", "chrono", "aurora", "eclipse", "radar", "bloom", "stack"]),
    "B": ("from-designs", "Built from supplied designs", ["rosewindow", "rosewindow_digital", "sentinel", "sentinel_chrono", "ranger",
                                                          "emerald", "scarlet", "void", None]),
    "C": ("classics", "Dress, sport and material studies", ["salon", "guilloche", None, "petite", "moonphase", None, "tapisserie", "tourbillon",
                                                            "skeleton", "wanderer", None, None, None, "onyx", "malachite", "meteorite",
                                                            None, None, None, None, None]),
    "D": ("aesthetic", "Aesthetic", ["koi", "botanic", "terrazzo", None, "papercut", "cassette"]),
    "E": ("classy", "Classy", ["regent", "pilot", "walnut", "splitflap", None, None]),
    "F": ("atelier", "Atelier (analog)", ["perpetual", "maison", "kintsugi", "zen", "astrolabe", "damascus", "plume", "roadster", "vinyl", "bauhaus"]),
    "G": ("studio", "Studio (digital)", ["rampart", None, "pixel", "skyline", "letterpress", None, None, None, "knit", "blueprint"]),
    "H": ("cabinet", "Cabinet (analog)", ["deco", "cloisonne", "saddle", "mariner", "ammonite", "sundial", "roulette", "citrus", "origami", "chalet"]),
    "J": ("signals", "Signals (digital)", ["quartz", None, None, "neon", "chalkboard", "metro", "boarding", "snowglobe", None, "abyss"]),
    "K": ("workshop", "Workshop (machined)", ["telemetry", "filigree", "gyre", "crucible", "carapace", "ridgeline", None, "fulgur", "bulwark", "dodeca"]),
}
LOCAL = HERE / "collection_local.json"


def coded(code, names):
    """[("A01", "cascade"), ...] without the gaps left by removed faces."""
    return [(f"{code}{i:02d}", n) for i, n in enumerate(names, 1) if n]


def render(job):
    name, path, ambient = job
    mod = importlib.import_module(f"faces.{name}")
    im = mock_face.render(name, 438, "10:08:32", ambient=ambient)
    im.save(path, optimize=True)
    return name, mod.NAME, mod.CLOCK.capitalize()


def build(code, slug, title, names, root):
    d = root / f"{code}-{slug}"
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    ids, names = zip(*coded(code, names))
    jobs = [(n, d / f"{i}-{n}{sfx}.png", amb) for i, n in zip(ids, names) for sfx, amb in (("", False), ("-always-on", True))]
    with ProcessPoolExecutor() as ex:
        info = {n: (nm, ck) for n, nm, ck in ex.map(render, jobs)}
    t, g, cols = 300, 20, min(6, len(names))
    rows = -(-len(names) // cols)
    sh = Image.new("RGB", (cols * (t + g) + g, rows * (t + 52) + g), (22, 23, 27))
    dr = ImageDraw.Draw(sh)
    f = ImageFont.truetype(str(HERE / "faces/fonts/Outfit.ttf"), 22)
    f.set_variation_by_axes([500])
    for k, (i, n) in enumerate(zip(ids, names)):
        x, y = g + (k % cols) * (t + g), g + (k // cols) * (t + 52)
        im = Image.open(d / f"{i}-{n}.png").resize((t, t), Image.LANCZOS)
        sh.paste(im, (x, y), im)
        dr.text((x + t / 2, y + t + 20), f"{i}  {info[n][0]}", font=f, fill=(232, 233, 238), anchor="mm")
    sh.save(d / "_sheet.png", optimize=True)
    out = [f"## {code}. {title}\n", f"![{title}]({d.name}/_sheet.png)\n", "| Code | Face | Type | Module |", "|---|---|---|---|"]
    out += [f"| {i} | [{info[n][0]}]({d.name}/{i}-{n}.png) | {info[n][1]} | `{n}` |" for i, n in zip(ids, names)]
    return "\n".join(out) + "\n"


HEAD = """# Collection

Every face, sorted by category. Previews are computer renders (`toolkit/make_collection.py`), with sample data.
Install one on a paired watch with `python3 toolkit/build_face.py <module>`.

"""


def main():
    want = sys.argv[1:]
    for root, cats in ((REPO / "collection", CATEGORIES), (REPO / "collection-local", json.loads(LOCAL.read_text()) if LOCAL.exists() else {})):
        if not cats:
            continue
        root.mkdir(exist_ok=True)
        parts = root / ".parts.json"
        done = json.loads(parts.read_text()) if parts.exists() else {}
        for code, (slug, title, names) in cats.items():
            if not want or code in want:
                done[code] = build(code, slug, title, names, root)
                print(root.name, code, len(coded(code, names)), "faces")
        parts.write_text(json.dumps(done))
        (root / "README.md").write_text(HEAD + "\n".join(done[c] for c in sorted(done)))


if __name__ == "__main__":
    main()
