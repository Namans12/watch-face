#!/usr/bin/env python3
"""Zip everything needed to rebuild or reinstall the face collection.

    python3 backup.py            # → backups/titan-faces-<date>.zip

Contains: face sources, fonts + licences, build/mock/check/preview scripts, the template,
README, screenshots, every built APK (apks/<name>.apk) and the debug signing keystore
(needed to reinstall over the existing faces without uninstalling them first).
"""
import time
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKIP_DIRS = {"build", "backups", "__pycache__", ".gradle"}


def main():
    out = HERE / "backups" / f"titan-faces-{time.strftime('%Y-%m-%d-%H%M')}.zip"
    out.parent.mkdir(exist_ok=True)
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(HERE.rglob("*")):
            rel = p.relative_to(HERE)
            if p.is_dir() or any(part in SKIP_DIRS for part in rel.parts) or p.suffix == ".pyc":
                continue
            z.write(p, f"toolkit/{rel}")
            n += 1
        for apk in sorted((HERE / "build").glob("face-*/face-*.apk")):
            z.write(apk, f"apks/{apk.name.removeprefix('face-')}")
            n += 1
        z.writestr("RESTORE.txt", (
            "Restore\n=======\n"
            "1. Unzip anywhere. Faces only: pair the watch (adb), then for each APK:\n"
            "     adb install -r apks/<name>.apk\n"
            "2. To rebuild or edit: cd toolkit && python3 build_face.py all\n"
            "   (needs Python 3 + Pillow, and the Android SDK build-tools that preview.py finds).\n"
            "   Keep toolkit/.preview-debug.keystore: the same key lets new builds install over old ones.\n"))
    print(f"{out}  ({n} files, {out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
