#!/usr/bin/env python3
"""Build and install a live face from faces/<name>.py onto the watch.

    python3 build_face.py cascade            # build, install, switch, screenshot
    python3 build_face.py all                # every face, each in its own slot
    python3 build_face.py cascade --no-install --size 454

Each face module defines (see docs/BUILDING.md):
    NAME = "Cascade"                 # label shown on the watch
    CLOCK = "ANALOG" | "DIGITAL"     # WFF CLOCK_TYPE metadata
    def build(S) -> dict(
        images={name: PIL.Image},    # every bitmap the scene references
        scene="<xml>",               # children of <Scene>
        preview=PIL.Image,           # picker thumbnail
        bitmap_fonts="<xml>",        # optional: <BitmapFont> definitions
        configs="<xml>",             # optional: user configuration (colour themes)
        strings={id: text},          # optional: string resources
    )
"""
import argparse
import importlib
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import preview  # noqa: E402  (reuse SDK discovery, signing, adb helpers)
from faces.lib import xml_escape  # noqa: E402

FACES = ["cascade", "orbit", "pulse", "dune", "dune_digital", "trio", "lumen", "chrono", "aurora", "eclipse",
         "radar", "bloom", "stack", "rosewindow", "rosewindow_digital", "sentinel", "sentinel_chrono", "ranger",
         "emerald", "scarlet", "void", "salon", "guilloche", "petite", "moonphase", "tapisserie", "tourbillon",
         "skeleton", "wanderer", "onyx", "malachite", "meteorite", "koi", "botanic", "terrazzo", "papercut",
         "cassette", "regent", "pilot", "walnut", "splitflap", "perpetual", "maison", "kintsugi", "zen",
         "astrolabe", "damascus", "plume", "roadster", "vinyl", "bauhaus", "rampart", "pixel", "skyline",
         "letterpress", "knit", "blueprint", "deco", "cloisonne", "saddle", "mariner", "ammonite", "sundial",
         "roulette", "citrus", "origami", "chalet", "quartz", "neon", "chalkboard", "metro", "boarding",
         "snowglobe", "abyss", "telemetry", "filigree", "gyre", "crucible", "carapace", "ridgeline", "fulgur",
         "bulwark", "dodeca"]
OUT = HERE / "faces" / "shots"


def write(root: Path, mod, size, spec):
    if root.exists():
        shutil.rmtree(root)
    dr = root / "res/drawable-nodpi"
    for d in ("res/raw", "res/xml", "res/values"):
        (root / d).mkdir(parents=True)
    dr.mkdir(parents=True)
    for name, im in spec["images"].items():
        im.save(dr / f"{name}.png", optimize=True)
    spec["preview"].resize((min(size, 320),) * 2).save(dr / "preview.png")
    pkg = f"com.titanpreview.face.{mod.__name__.split('.')[-1]}"
    (root / "AndroidManifest.xml").write_text(f'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="{pkg}">
    <uses-feature android:name="android.hardware.type.watch" />
    <application android:hasCode="false" android:label="@string/app_name">
        <property android:name="com.google.wear.watchface.format.version" android:value="2" />
    </application>
</manifest>
''')
    strings = {"app_name": mod.NAME, **spec.get("strings", {})}
    body = "".join(f'<string name="{k}">{xml_escape(v)}</string>' for k, v in strings.items())
    (root / "res/values/strings.xml").write_text(f'<?xml version="1.0" encoding="utf-8"?>\n<resources>{body}</resources>\n')
    editable = "true" if (spec.get("configs") or "ComplicationSlot" in spec["scene"]) else "false"
    (root / "res/xml/watch_face_info.xml").write_text(f'''<?xml version="1.0" encoding="utf-8"?>
<WatchFaceInfo>
    <Preview value="@drawable/preview" />
    <MultipleInstancesAllowed value="false" />
    <Editable value="{editable}" />
</WatchFaceInfo>
''')
    bf = spec.get("bitmap_fonts")
    bf_xml = f"\n  <BitmapFonts>\n    {bf}\n  </BitmapFonts>" if bf else ""
    if spec.get("configs"):
        bf_xml = f"\n  <UserConfigurations>\n    {spec['configs']}\n  </UserConfigurations>" + bf_xml
    (root / "res/raw/watchface.xml").write_text(f'''<?xml version="1.0" encoding="utf-8"?>
<WatchFace width="{size}" height="{size}" clipShape="CIRCLE">
  <Metadata key="CLOCK_TYPE" value="{mod.CLOCK}"/>
  <Metadata key="PREVIEW_TIME" value="10:08:32"/>{bf_xml}
  <Scene backgroundColor="#ff000000">
    {spec["scene"]}
  </Scene>
</WatchFace>
''')
    return pkg


def build_one(name, t, size, install, shot):
    mod = importlib.import_module(f"faces.{name}")
    t0 = time.time()
    spec = mod.build(size)
    root = HERE / "build" / f"face-{name}"
    pkg = write(root, mod, size, spec)
    # minSdk 34 for WFF v2
    apk = build_apk(t, root)
    print(f"{mod.NAME:<10} built in {time.time() - t0:.1f}s → {apk.relative_to(HERE)}")
    if not install:
        return
    preview.run([t["adb"], "install", "-r", str(apk)])
    preview.run([t["adb"], "shell", "am", "broadcast", "-a", "com.google.android.wearable.app.DEBUG_SURFACE",
                 "--es", "operation", "set-watchface", "--es", "watchFaceId", pkg], check=False)
    if shot:
        time.sleep(3.5)
        wake(t)
        time.sleep(0.5)
        OUT.mkdir(parents=True, exist_ok=True)
        p = OUT / f"{name}.png"
        p.write_bytes(subprocess.run([t["adb"], "exec-out", "screencap", "-p"], capture_output=True).stdout)
        print(f"           screenshot → {p.relative_to(HERE)}")


def wake(t):
    """Bring the watch out of AOD so the screenshot shows the active face."""
    for _ in range(3):
        st = preview.run([t["adb"], "shell", "dumpsys", "power"], check=False, capture=True)
        if "mWakefulness=Awake" in st and "Dozing" not in st.split("mWakefulness=")[1][:10]:
            pass
        preview.run([t["adb"], "shell", "input", "keyevent", "KEYCODE_WAKEUP"], check=False)
        time.sleep(0.8)
        st = preview.run([t["adb"], "shell", "dumpsys", "power"], check=False, capture=True)
        if "mWakefulness=Awake" in st:
            return


def build_apk(t, root):
    out = root / "out"
    out.mkdir()
    preview.run([t["aapt2"], "compile", "--dir", str(root / "res"), "-o", str(out / "res.zip")])
    preview.run([t["aapt2"], "link", "-o", str(out / "unsigned.apk"), "-I", t["android_jar"],
                 "--manifest", str(root / "AndroidManifest.xml"), "--min-sdk-version", "34",
                 "--target-sdk-version", "35", "--version-code", str(int(time.time()) // 10),
                 "--version-name", "1", str(out / "res.zip")])
    preview.run([t["zipalign"], "-p", "-f", "4", str(out / "unsigned.apk"), str(out / "aligned.apk")])
    preview.ensure_keystore(t)
    apk = root / f"{root.name}.apk"
    preview.run([t["apksigner"], "sign", "--ks", str(preview.KEYSTORE), "--ks-pass", "pass:android",
                 "--key-pass", "pass:android", "--out", str(apk), str(out / "aligned.apk")], env=t["env"])
    return apk


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("faces", nargs="+")
    ap.add_argument("--size", type=int)
    ap.add_argument("--no-install", action="store_true")
    ap.add_argument("--no-shot", action="store_true")
    a = ap.parse_args()
    t = preview.tools()
    device = None if a.no_install else preview.adb_device(t)
    size = a.size or (device and preview.screen_size(t)) or 438
    names = FACES if a.faces == ["all"] else a.faces
    for n in names:
        build_one(n, t, size, bool(device), not a.no_shot)
    if not a.no_install and not device:
        print("No watch connected: built only.")


if __name__ == "__main__":
    main()
