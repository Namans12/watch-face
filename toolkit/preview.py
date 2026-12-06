#!/usr/bin/env python3
"""Put a 466 design on your Galaxy Watch 9 at true size, as a private watch face.

    python3 preview.py exports/prahar.png
        uses prahar_aod.png and hour/minute/second(.png) or prahar_hour.png... next to it if present
    python3 preview.py design.png --aod design_aod.png --hands exports/hands/
    python3 preview.py design.png --slot 2          # keep several previews installed side by side
    python3 preview.py design.png --fit             # scale to the screen instead of 1:1 pixels
    python3 preview.py design.png --no-install      # just build the APK
    python3 preview.py --screenshot shot.png        # grab what's on the watch now

Builds a Watch Face Format (v1) APK with aapt2 (no Gradle, ~2 s), signs it with a
local debug key and installs it over adb. Nothing leaves your Mac and the watch.

Hands: full-frame PNGs (same size as the design), transparent, pointing at 12,
pivot at the canvas centre. That is the simplest way to drive hands from flat images.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"
KEYSTORE = HERE / ".preview-debug.keystore"
DESIGN = 466
PKG = "com.titanpreview.slot{}"


# ---------- tools ----------

def sdk_root():
    for p in (os.environ.get("ANDROID_HOME"), os.environ.get("ANDROID_SDK_ROOT"),
              str(Path.home() / "Library/Android/sdk")):
        if p and Path(p).is_dir():
            return Path(p)
    sys.exit("Android SDK not found. Set ANDROID_HOME (see docs/SETUP.md).")


def newest(d: Path):
    items = sorted((p for p in d.iterdir() if p.is_dir()),
                   key=lambda p: [int(x) if x.isdigit() else 0 for x in re.split(r"[.-]", p.name.replace("android-", ""))])
    if not items:
        sys.exit(f"nothing installed in {d}")
    return items[-1]


def tools():
    sdk = sdk_root()
    bt = newest(sdk / "build-tools")
    plat = newest(sdk / "platforms")
    env = dict(os.environ)
    if "JAVA_HOME" not in env:
        # apksigner/keytool need a JDK (17+). Look in the usual Homebrew locations.
        for jh in (Path("/opt/homebrew/opt/openjdk@21"), Path("/opt/homebrew/opt/openjdk@17"),
                   Path("/opt/homebrew/opt/openjdk"), Path("/usr/local/opt/openjdk@21"),
                   Path("/usr/local/opt/openjdk@17"), Path("/usr/local/opt/openjdk")):
            if jh.is_dir():
                env["JAVA_HOME"] = str(jh)
                env["PATH"] = f"{jh}/bin:{env['PATH']}"
                break
    adb = shutil.which("adb") or str(sdk / "platform-tools/adb")
    return {"aapt2": str(bt / "aapt2"), "zipalign": str(bt / "zipalign"), "apksigner": str(bt / "apksigner"),
            "android_jar": str(plat / "android.jar"), "adb": adb, "env": env}


def run(cmd, env=None, check=True, capture=False):
    r = subprocess.run(cmd, env=env, text=True, capture_output=True)
    if check and r.returncode != 0:
        sys.exit(f"\n$ {' '.join(map(str, cmd))}\n{r.stdout}{r.stderr}")
    return r.stdout if capture else r


def adb_device(t):
    out = run([t["adb"], "devices"], check=False, capture=True)
    devs = [l.split()[0] for l in out.splitlines()[1:] if l.strip().endswith("device")]
    return devs[0] if devs else None


def screen_size(t):
    out = run([t["adb"], "shell", "wm", "size"], check=False, capture=True)
    m = re.findall(r"(\d+)x(\d+)", out)
    return int(m[-1][0]) if m else None


# ---------- images ----------

def place(src: Path, size: int, fit: bool, opaque: bool) -> Image.Image:
    im = Image.open(src).convert("RGBA")
    if im.size != (DESIGN, DESIGN):
        print(f"  note: {src.name} is {im.size[0]}x{im.size[1]}, design canvas is {DESIGN}x{DESIGN}")
    if fit:
        im = im.resize((size, size), Image.LANCZOS)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 255 if opaque else 0))
    off = ((size - im.size[0]) // 2, (size - im.size[1]) // 2)
    canvas.alpha_composite(im, dest=(max(off[0], 0), max(off[1], 0)),
                           source=(max(-off[0], 0), max(-off[1], 0)))
    return canvas.convert("RGB") if opaque else canvas


def find_sibling(design: Path, *names):
    for n in names:
        p = design.with_name(n)
        if p.exists():
            return p
    return None


# ---------- watch face ----------

def hands_xml(size, hands):
    """hands: {"hour": resource, "minute": resource, "second": resource} (any subset)."""
    if not hands:
        return ""
    box = f'x="0" y="0" width="{size}" height="{size}" pivotX="0.5" pivotY="0.5"'
    tags = {"hour": "HourHand", "minute": "MinuteHand", "second": "SecondHand"}
    lines = [f'<AnalogClock x="0" y="0" width="{size}" height="{size}">']
    for h in ("hour", "minute", "second"):
        if h in hands:
            lines.append(f'  <{tags[h]} resource="{hands[h]}" {box}/>')
    lines.append("</AnalogClock>")
    return "\n      ".join(lines)


def watchface_xml(size, hands, aod_hands):
    return f'''<?xml version="1.0" encoding="utf-8"?>
<WatchFace width="{size}" height="{size}" clipShape="CIRCLE">
  <Metadata key="CLOCK_TYPE" value="ANALOG"/>
  <Metadata key="PREVIEW_TIME" value="10:08:32"/>
  <Scene backgroundColor="#ff000000">
    <Group name="active" x="0" y="0" width="{size}" height="{size}" alpha="255">
      <Variant mode="AMBIENT" target="alpha" value="0"/>
      <PartImage name="design" x="0" y="0" width="{size}" height="{size}">
        <Image resource="design"/>
      </PartImage>
      {hands_xml(size, hands)}
    </Group>
    <Group name="ambient" x="0" y="0" width="{size}" height="{size}" alpha="0">
      <Variant mode="AMBIENT" target="alpha" value="255"/>
      <PartImage name="design_aod" x="0" y="0" width="{size}" height="{size}">
        <Image resource="design_aod"/>
      </PartImage>
      {hands_xml(size, aod_hands)}
    </Group>
  </Scene>
</WatchFace>
'''


def write_project(root: Path, slot, size, images, hands, aod_hands, label):
    if root.exists():
        shutil.rmtree(root)
    (root / "res/raw").mkdir(parents=True)
    (root / "res/xml").mkdir(parents=True)
    (root / "res/values").mkdir(parents=True)
    dr = root / "res/drawable-nodpi"
    dr.mkdir(parents=True)
    for name, im in images.items():
        im.save(dr / f"{name}.png")
    images["design"].resize((300, 300), Image.LANCZOS).save(dr / "preview.png")

    (root / "AndroidManifest.xml").write_text(f'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="{PKG.format(slot)}">
    <uses-feature android:name="android.hardware.type.watch" />
    <application android:hasCode="false" android:label="@string/app_name">
        <property android:name="com.google.wear.watchface.format.version" android:value="1" />
    </application>
</manifest>
''')
    (root / "res/values/strings.xml").write_text(
        f'<?xml version="1.0" encoding="utf-8"?>\n<resources><string name="app_name">{label}</string></resources>\n')
    (root / "res/xml/watch_face_info.xml").write_text('''<?xml version="1.0" encoding="utf-8"?>
<WatchFaceInfo>
    <Preview value="@drawable/preview" />
    <MultipleInstancesAllowed value="false" />
    <Editable value="false" />
</WatchFaceInfo>
''')
    (root / "res/raw/watchface.xml").write_text(watchface_xml(size, hands, aod_hands))


def ensure_keystore(t):
    if KEYSTORE.exists():
        return
    keytool = Path(t["env"].get("JAVA_HOME", "")) / "bin/keytool"
    run([str(keytool) if keytool.exists() else "keytool", "-genkeypair", "-keystore", str(KEYSTORE),
         "-storepass", "android", "-keypass", "android", "-alias", "preview", "-keyalg", "RSA",
         "-keysize", "2048", "-validity", "10000", "-dname", "CN=Local Preview"], env=t["env"])


def build_apk(t, root: Path, version_code: int) -> Path:
    out = root / "out"
    out.mkdir()
    run([t["aapt2"], "compile", "--dir", str(root / "res"), "-o", str(out / "res.zip")])
    run([t["aapt2"], "link", "-o", str(out / "unsigned.apk"), "-I", t["android_jar"],
         "--manifest", str(root / "AndroidManifest.xml"), "--min-sdk-version", "33",
         "--target-sdk-version", "35", "--version-code", str(version_code), "--version-name", "preview",
         str(out / "res.zip")])
    run([t["zipalign"], "-p", "-f", "4", str(out / "unsigned.apk"), str(out / "aligned.apk")])
    ensure_keystore(t)
    apk = root / f"{root.name}.apk"
    run([t["apksigner"], "sign", "--ks", str(KEYSTORE), "--ks-pass", "pass:android",
         "--key-pass", "pass:android", "--out", str(apk), str(out / "aligned.apk")], env=t["env"])
    return apk


def mock(images, hands, aod_hands, out: Path, hhmmss: str):
    """Render what the watch shows (active | AOD) at a given time, using the same layers."""
    h, m, s = (int(x) for x in (hhmmss.split(":") + ["0", "0"])[:3])
    angle = {"hour": (h % 12 + m / 60) * 30, "minute": (m + s / 60) * 6, "second": s * 6}

    def frame(base_key, hmap):
        f = images[base_key].convert("RGBA")
        for hand, res in hmap.items():
            f.alpha_composite(images[res].rotate(-angle[hand], resample=Image.BICUBIC, center=(f.width / 2, f.height / 2)))
        mask = Image.new("L", f.size, 0)
        from PIL import ImageDraw
        ImageDraw.Draw(mask).ellipse((0, 0, f.width - 1, f.height - 1), fill=255)
        disc = Image.new("RGB", f.size, (24, 26, 30))
        disc.paste(f.convert("RGB"), mask=mask)
        return disc

    a, b = frame("design", hands), frame("design_aod", aod_hands)
    sheet = Image.new("RGB", (a.width * 2 + 60, a.height + 40), (24, 26, 30))
    sheet.paste(a, (20, 20))
    sheet.paste(b, (a.width + 40, 20))
    sheet.save(out)
    print(f"mock ({hhmmss}, active | AOD) → {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("design", nargs="?", type=Path)
    ap.add_argument("--aod", type=Path, help="AOD image (default: <name>_aod.png next to the design)")
    ap.add_argument("--hands", type=Path, help="folder with hour.png, minute.png, second.png (+ optional hour_aod.png, minute_aod.png)")
    ap.add_argument("--slot", type=int, default=1, help="install as a separate face (1-9) to compare designs")
    ap.add_argument("--size", type=int, help="watch screen px (default: ask the watch, else 480)")
    ap.add_argument("--fit", action="store_true", help="scale to fill the screen instead of 1:1 pixels")
    ap.add_argument("--no-install", action="store_true")
    ap.add_argument("--screenshot", type=Path, help="save a screenshot from the watch to this path")
    ap.add_argument("--mock", type=Path, help="also render active + AOD with live hands to this PNG (no watch needed)")
    ap.add_argument("--time", default="10:08:32", help="time for --mock, HH:MM:SS (default 10:08:32)")
    a = ap.parse_args()
    t = tools()

    if a.screenshot and not a.design:
        if not adb_device(t):
            sys.exit("no watch connected (see docs/SETUP.md: adb pair / adb connect)")
        a.screenshot.write_bytes(subprocess.run([t["adb"], "exec-out", "screencap", "-p"], capture_output=True).stdout)
        print(f"saved {a.screenshot}")
        return
    if not a.design:
        ap.print_help()
        return

    design = a.design.resolve()
    device = None if a.no_install else adb_device(t)
    size = a.size or (device and screen_size(t)) or 480
    print(f"screen {size}x{size} ({'from watch' if device and not a.size else 'assumed' if not a.size else 'given'}), "
          f"{'fit to screen' if a.fit else '1:1 pixels (true physical size)'}")

    stem = design.stem
    aod = a.aod or find_sibling(design, f"{stem}_aod.png", f"{stem}-aod.png")
    hand_dir = a.hands.resolve() if a.hands else design.parent
    images = {"design": place(design, size, a.fit, True)}
    if aod:
        images["design_aod"] = place(aod, size, a.fit, True)
    else:
        print("  note: no AOD image found; AOD will show a 35% dimmed copy of the design (design a real one!)")
        images["design_aod"] = images["design"].point(lambda v: int(v * 0.35))

    hands, aod_hands = {}, {}   # hand -> resource name
    for h in ("hour", "minute", "second"):
        p = find_sibling(hand_dir / "x", f"{stem}_{h}.png", f"{h}.png")
        if p:
            images[h] = place(p, size, a.fit, False)
            hands[h] = h
        if h != "second":   # no second hand in AOD (it would update every second)
            pa = find_sibling(hand_dir / "x", f"{stem}_{h}_aod.png", f"{h}_aod.png")
            if pa:
                images[f"aod_{h}"] = place(pa, size, a.fit, False)
                aod_hands[h] = f"aod_{h}"
            elif p:
                aod_hands[h] = h   # reuse the active hand image
    print(f"  design: {design.name} · aod: {aod.name if aod else 'auto-dimmed'} · hands: {', '.join(hands) or 'none (static)'}")

    if a.mock:
        mock(images, hands, aod_hands, a.mock, a.time)
        if a.no_install and not a.screenshot:
            return

    slot = max(1, min(9, a.slot))
    root = BUILD / f"titan-preview-{slot}"
    write_project(root, slot, size, images, hands, aod_hands, f"Titan Preview {slot}")
    t0 = time.time()
    apk = build_apk(t, root, int(time.time()) // 10)
    print(f"built {apk.relative_to(HERE)} in {time.time() - t0:.1f}s")

    if a.no_install:
        return
    if not device:
        print("\nNo watch connected, so I only built the APK. Connect it (docs/SETUP.md), then rerun.")
        return
    run([t["adb"], "install", "-r", str(apk)])
    pkg = PKG.format(slot)
    print(f"installed {pkg}")
    r = run([t["adb"], "shell", "am", "broadcast", "-a", "com.google.android.wearable.app.DEBUG_SURFACE",
             "--es", "operation", "set-watchface", "--es", "watchFaceId", pkg], check=False)
    print("If the watch didn't switch on its own: long-press the watch face, swipe to "
          f"'Titan Preview {slot}' (or + Add), tap it. Updates to the same slot reload in place.")
    if a.screenshot:
        time.sleep(2)
        a.screenshot.write_bytes(subprocess.run([t["adb"], "exec-out", "screencap", "-p"], capture_output=True).stdout)
        print(f"saved {a.screenshot}")


if __name__ == "__main__":
    main()
