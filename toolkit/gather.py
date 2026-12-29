#!/usr/bin/env python3
"""Put every face in one folder: previews, installable app files and the review page.

    python3 toolkit/gather.py                    # all-faces/<code>-<collection>/<code>-<name>.png, -always-on.png, .apk
    python3 toolkit/gather.py --zip              # also writes all-faces.zip next to it, for a drive or a backup
    python3 toolkit/gather.py --only A01 K07     # just these codes

all-faces/ is git-ignored and rebuilt from scratch each time: it only holds copies. Run make_collection.py, make_gallery.py --local
and build_face.py first if something changed. Local faces (collection-local/) are included when present.
"""
import argparse
import json
import shutil
from pathlib import Path

import make_collection as mc

OUT = mc.REPO / "all-faces"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=[])
    ap.add_argument("--zip", action="store_true")
    a = ap.parse_args()
    shutil.rmtree(OUT, ignore_errors=True)
    n, missing, rows = 0, [], []
    local = json.loads(mc.LOCAL.read_text()) if mc.LOCAL.exists() else {}
    for root, cats in ((mc.REPO / "collection", mc.CATEGORIES), (mc.REPO / "collection-local", local)):
        for c, (slug, title, names) in cats.items():
            for code, name in mc.coded(c, names):
                if a.only and code not in a.only:
                    continue
                to = OUT / f"{c}-{slug}"
                to.mkdir(parents=True, exist_ok=True)
                src = root / f"{c}-{slug}"
                for f, g in ((src / f"{code}-{name}.png", f"{code}-{name}.png"), (src / f"{code}-{name}-always-on.png", f"{code}-{name}-always-on.png"),
                             (mc.HERE / f"build/face-{name}/face-{name}.apk", f"{code}-{name}.apk")):
                    shutil.copy2(f, to / g) if f.exists() else missing.append(g)
                rows.append(f"| {code} | {name} | {title} | {'this Mac only' if root.name.endswith('local') else 'can be public'} |")
                n += 1
    page = next((p for p in (mc.REPO / "collection-local/gallery.html", mc.REPO / "collection/gallery.html") if p.exists()), None)
    if page:
        shutil.copy2(page, OUT / "gallery.html")
    (OUT / "README.md").write_text(
        f"# All {n} faces\n\nOpen `gallery.html` to filter and mark faces. Each folder has a preview, the always-on view and the app file (`.apk`) of every face.\n"
        "Install one on a paired watch with `adb install -r <file>.apk`. The source of each face is `toolkit/faces/<module>.py` in the repo.\n\n"
        "| Code | Module | Collection | Where it may go |\n|---|---|---|---|\n" + "\n".join(rows) + "\n")
    print(OUT, n, "faces", f"{sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file()) / 1e6:.0f} MB", "missing:", missing or "nothing")
    if a.zip:
        print(shutil.make_archive(str(OUT), "zip", OUT.parent, OUT.name))


if __name__ == "__main__":
    main()
