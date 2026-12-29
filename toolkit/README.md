# Toolkit

The Python tooling for the watch-face collection. Run everything from this folder
(`cd toolkit`) or from the repo root as `python3 toolkit/<script>.py`; every script
finds its own files.

Full documentation lives in [`../docs/`](../docs/):

| Doc | Contents |
|---|---|
| [SETUP.md](../docs/SETUP.md) | Installing Python, Java, the Android SDK, and preparing the watch |
| [BUILDING.md](../docs/BUILDING.md) | Commands, what each script does, the face module contract |
| [FACES.md](../docs/FACES.md) | The 20 faces: screenshots, what moves, customisation |
| [WFF-NOTES.md](../docs/WFF-NOTES.md) | Watch Face Format behaviour measured on a Samsung watch |
| [DESIGN-KIT.md](../docs/DESIGN-KIT.md) | The 466 px template and the design checker |
| [AGENTIC.md](../docs/AGENTIC.md) | Building new faces with an AI coding agent |

## Files

| File | What it does |
|---|---|
| `build_face.py` | Builds `faces/<name>.py` into a signed Watch Face Format APK (aapt2, zipalign, apksigner; no Gradle), installs it over adb and takes a screenshot |
| `mock_face.py` | Mac-side approximate renderer: previews a face without a watch |
| `preview.py` | SDK discovery, signing, adb helpers; also turns a flat 466 px PNG design into a preview face |
| `check.py` | Design checker for exported PNGs: AOD lit pixels, contrast, true black, safe zones |
| `make_template.py` | Regenerates `titan-466-template.svg`, the layered 466 px master canvas |
| `make_samples.py` | Regenerates the throwaway demo design in `samples/` |
| `backup.py` | Zips sources, screenshots, built APKs and the debug keystore into `backups/` (git-ignored) |
| `faces/` | The 20 face modules, `lib.py` (shared drawing and WFF helpers), `fonts/`, `shots/` |

## Quick reference

```bash
python3 mock_face.py cascade --time 10:08:32     # preview one face on the Mac
python3 mock_face.py all                         # contact sheet of every face
python3 build_face.py all                        # build, install and screenshot all twenty
python3 build_face.py cascade --no-install       # build only
python3 check.py exports/*.png                   # check exported designs
```

## Notes

- Each face is its own app, `com.titanpreview.face.<name>`, so all twenty stay installed side by side.
  (The `titanpreview` prefix is historical; it is only a package-name prefix.)
- Fonts are Fraunces, Outfit and Space Grotesk, all SIL OFL; licences are in `faces/fonts/`.
- `.preview-debug.keystore` is generated on the first build and is git-ignored. Keep your copy:
  the same key lets new builds install over the old ones without uninstalling.
- Customise a face on the watch: long-press the face, then **Customise**. Which faces offer
  options is listed in [FACES.md](../docs/FACES.md).
