# Building

All commands run from the repo root as `python3 toolkit/<script>.py ...`, or from `toolkit/` as `python3 <script>.py ...`.
Install the prerequisites first ([SETUP.md](SETUP.md)).

## Commands

### build_face.py: build, sign, install, screenshot

```bash
python3 toolkit/build_face.py cascade              # build, install, switch the watch to it, save a screenshot
python3 toolkit/build_face.py cascade orbit dune   # several faces
python3 toolkit/build_face.py all                  # every face in FACES, each its own app
python3 toolkit/build_face.py cascade --no-install # build only (no watch needed)
python3 toolkit/build_face.py cascade --no-shot    # install but skip the screenshot
python3 toolkit/build_face.py cascade --size 438   # screen size in px
```

- `--size`: defaults to the connected watch's screen width (`adb shell wm size`), else 438 when no watch is connected.
  Faces are drawn at whatever `S` they are given, so build at the size of the watch you will wear them on.
- Output: `toolkit/build/face-<name>/face-<name>.apk` (git-ignored) and, with a watch, `toolkit/faces/shots/<name>.png`.
- If no watch is connected it builds the APKs and says so; it does not fail.
- If several adb devices are connected it uses the first one `adb devices` lists as `device`.
- Installing sends `am broadcast ... DEBUG_SURFACE set-watchface` to switch the watch to the new face, then waits, wakes the
  screen (`KEYCODE_WAKEUP`) and runs `screencap`. If the watch does not switch on its own, pick the face by hand (long-press the
  face and swipe to it).

What a build does, per face:

1. Imports `faces/<name>.py` and calls `build(S)`.
2. Writes a Watch Face Format project: `AndroidManifest.xml` (WFF version 2, package `com.titanpreview.face.<name>`),
   `res/raw/watchface.xml` (metadata, optional `UserConfigurations`, optional `BitmapFonts`, then `<Scene>` with the face's
   scene XML), `res/xml/watch_face_info.xml` (preview, `Editable` is true when the face has configurations or a complication
   slot), `res/values/strings.xml`, and the images as PNGs in `res/drawable-nodpi/`.
3. `aapt2 compile`, `aapt2 link` (minSdk 34, targetSdk 35), `zipalign -p -f 4`, `apksigner sign` with the local debug keystore.
4. `adb install -r`.

The `hasCode="false"` manifest means there is no Java or Kotlin: the whole face is declarative XML plus images.

### mock_face.py: preview without a watch

```bash
python3 toolkit/mock_face.py cascade                         # toolkit/faces/shots/cascade.mock.png
python3 toolkit/mock_face.py cascade orbit --time 10:08:32   # several faces, at a chosen time
python3 toolkit/mock_face.py all                             # every face plus a contact sheet
python3 toolkit/mock_face.py all --ambient                   # always-on versions: <name>.aod.mock.png, _sheet_aod.png
python3 toolkit/mock_face.py cascade --size 480              # render at another screen size (default 438)
```

It builds the face with `build(S)` and re-renders the scene XML with Pillow at the given time. It covers only the subset of
Watch Face Format this collection uses (groups, images, analog and digital clocks, text, arcs, lines, ellipses, transforms,
a simplified complication slot), so treat it as a layout and colour preview, not an emulator. Animations, gyro
parallax and tweens are not simulated. Every run also rewrites the contact sheet `_sheet.png` (or `_sheet_aod.png`) with only the
faces you named; run `mock_face.py all` to regenerate the full sheet.

### Review and hand-over

```bash
python3 toolkit/audit_faces.py all          # text, alignment, colours, data, always-on: must report 0 errors
python3 toolkit/make_collection.py K        # refresh one category in collection/
python3 toolkit/make_gallery.py             # collection/gallery.html: mark every face Keep, Refine or Drop, then copy the picks
python3 toolkit/gather.py --zip             # all-faces/: previews, app files and the page in one folder, plus a zip
```

### check.py: design checker

```bash
python3 toolkit/check.py exports/*.png
```

See [DESIGN-KIT.md](DESIGN-KIT.md).

### preview.py: flat PNG design to preview face

```bash
python3 toolkit/preview.py design.png                  # needs design_aod.png and hour/minute/second.png next to it, optionally
python3 toolkit/preview.py design.png --slot 2         # keep several previews installed side by side
python3 toolkit/preview.py design.png --fit            # scale to the screen instead of 1:1 pixels
python3 toolkit/preview.py design.png --mock out.png --time 10:08:32 --no-install
python3 toolkit/preview.py --screenshot shot.png       # save what the watch is showing
```

Builds a minimal Watch Face Format project from a 466 px dial image, an optional AOD image and optional full-frame hand PNGs
(pointing at 12, pivot at the centre). `build_face.py` also imports its SDK discovery, signing and adb helpers.

### backup.py: archive everything

```bash
python3 toolkit/backup.py        # toolkit/backups/titan-faces-<date>.zip  (git-ignored)
```

Zips the sources, fonts, scripts, screenshots, every built APK and the debug keystore, plus a short RESTORE.txt. The
keystore in the archive is what lets a rebuilt face install over the existing one, so keep the archive private.

### make_template.py and make_samples.py

```bash
python3 toolkit/make_template.py     # regenerates toolkit/titan-466-template.svg
python3 toolkit/make_samples.py      # regenerates toolkit/samples/ (a throwaway demo design)
```

## The face module contract

A face is one file, `toolkit/faces/<name>.py`, with this shape:

```python
"""Docstring: what the face is and what moves."""
from faces.lib import *          # drawing and WFF helpers

NAME = "Cascade"                 # label shown in the watch's face picker
CLOCK = "ANALOG"                 # or "DIGITAL": written to the CLOCK_TYPE metadata


def build(S):                    # S = screen width in px (the screen is round, S x S)
    ...
    return {
        "images": {"bg": pil_image, ...},   # every bitmap the scene references by resource name
        "scene": "<Group ...>...</Group>",  # XML placed inside <Scene>
        "preview": pil_image,               # picker thumbnail (resized to at most 320 px)
        "bitmap_fonts": "<BitmapFont ...>", # optional: digit fonts rendered as images (lib.digit_font)
        "configs": "<ColorConfiguration ...>",  # optional: user-selectable themes (lib.theme_config)
        "strings": {"slot_left": "Left dial"},  # optional: string resources for names and labels
    }
```

Key points:

- Everything visual is either a Pillow image in `images` (gradients, numerals, scenery, hands) or a live Watch Face Format
  element in `scene` (hands, rotating discs, time and date text, arcs, complication slots).
- Standard structure: an `active` group (hidden in ambient mode) and an `ambient` group (shown only in ambient mode), built
  with `group(name, S, children, mode)` using `mode="active"` or `mode="ambient"`. The ambient group should be dim and sparse.
- Complication slots (`ring_slot`) go directly under `<Scene>`, not inside a group, and are listed after the active group
  ([WFF-NOTES.md](WFF-NOTES.md)). They hide themselves in ambient mode.
- Add the module name to `FACES` in `toolkit/build_face.py` so `build_face.py all` and `mock_face.py all` pick it up. Building one
  face by name works without it.
- The package id is derived from the file name: `com.titanpreview.face.<name>`. Use lowercase letters, digits and underscores.

### Helpers in faces/lib.py

| Helper | Purpose |
|---|---|
| `radial`, `conic`, `linear`, `field`, `ramp` | Dithered gradient images (the noise stops banding on OLED) |
| `canvas`, `down`, `font`, `polar`, `tint`, `glow`, `over`, `circle_clip` | Supersampled drawing, variable-font loading, polar coordinates, bloom |
| `hand_image` | A full-canvas hand pointing at 12 with its pivot at the centre |
| `digit_font`, `bitmap_font` | Render digits as a WFF `BitmapFont`; pass the returned size to `time_text` |
| `hands`, `rotating`, `vector_second`, `vector_spark` | Hour and minute hands, rotating images, glide-animated seconds |
| `arc` | An arc whose end angle follows an expression (gradient optional) |
| `text`, `time_text` | Template text and digital-clock text (system font or bitmap font) |
| `part_image`, `full_image`, `group` | The common scene elements |
| `theme_config`, `cfg` | A colour option set and the `[CONFIGURATION.id.n]` references to it |
| `ring_slot` | A customisable round complication with a ring, value and icon |
| `sphere`, `vnoise3`, `fbm3`, `place` | Shaded planets and noise (used by Orbit and Eclipse) |

Read the docstrings in `faces/lib.py` for exact arguments; the repeated patterns above are the vocabulary the 20 faces are
written in.

## Repo hygiene

`toolkit/build/`, `toolkit/backups/`, `*.apk`, `*.zip`, `*.keystore` and `__pycache__/` are git-ignored. Never commit the
debug keystore.

## Design exports

```bash
python3 toolkit/export_designs.py all        # or: orbit bloom ...
```

Writes `designs/<name>/design-466-layered.svg` (one named layer per face element, with an `Active` group and a hidden
`Always-on (AOD)` group; it opens as editable layers in Figma and Illustrator) plus `preview-466.png` and
`preview-466-aod.png`. Rerun it after changing a face so the design files stay in step with the code.
