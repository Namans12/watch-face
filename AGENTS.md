# AGENTS.md: start here if you are an AI coding agent

This repo builds live **Watch Face Format v2** faces for a Galaxy Watch (Wear OS 5, round 438 px AMOLED;
designs are also exported at 466 px) from plain Python. One face = one file in `toolkit/faces/`.

## Read first (in this order)
1. `docs/BUILDING.md`: commands and the face module contract.
2. `docs/WFF-NOTES.md`: runtime behaviour measured on the watch. Skipping this costs hours.
3. `toolkit/faces/lib.py`: the helper vocabulary (gradients, planets, hands, bitmap fonts, arcs, complication slots, themes).
4. `docs/FACES.md` + `toolkit/faces/shots/`: what exists already and the house style.
5. `docs/AGENTIC.md`: the build loop and a starter prompt for new faces.

## Repo map
| Path | What it is |
|---|---|
| `toolkit/faces/<name>.py` | the 20 face modules (`NAME`, `CLOCK`, `build(S)`) |
| `toolkit/faces/lib.py` | shared drawing + WFF XML helpers |
| `toolkit/faces/fonts/` | Fraunces, Outfit, Space Grotesk (SIL OFL) + licences |
| `toolkit/faces/shots/` | real watch screenshots (`<name>.png`), mocks (`*.mock.png`), sheets (`_watch_sheet.png`, `_sheet.png`) |
| `toolkit/build_face.py` | build + sign + install + screenshot; `FACES` list is the registry |
| `toolkit/mock_face.py` | approximate renderer on the computer, no watch needed |
| `toolkit/export_designs.py` | writes `designs/<name>/` (layered SVG + previews) |
| `toolkit/check.py`, `make_template.py`, `titan-466-template.svg` | design checker and 466 px template (`docs/DESIGN-KIT.md`) |
| `toolkit/preview.py` | SDK discovery, signing, adb helpers (used by build_face) |
| `toolkit/backup.py` | zips sources + APKs + local keystore into `toolkit/backups/` (git-ignored) |
| `designs/<name>/` | per face: `design-466-layered.svg` (editable layers for Figma/Illustrator), `preview-466.png`, `preview-466-aod.png`, sometimes `concept-note.txt` |
| `docs/` | setup, building, faces, WFF notes, agent workflow, design kit, research playbook |

## Commands (run from the repo root)
```bash
python3 toolkit/mock_face.py <name> --time 10:08:32     # preview → toolkit/faces/shots/<name>.mock.png (add --ambient)
python3 toolkit/build_face.py <name> --no-install       # compile the APK only
python3 toolkit/build_face.py <name>                    # install on the paired watch + screenshot
python3 toolkit/build_face.py all                       # every face in FACES
python3 toolkit/export_designs.py <name>|all            # refresh designs/
adb mdns services && adb connect <ip:port>              # reconnect the watch (see docs/SETUP.md)
```

## Rules
- Integer geometry in XML (`x y width height centerX ...`); floats are parsed as 0. Helpers already round.
- `ComplicationSlot` goes directly under `<Scene>`; inside a `Group` the watch silently drops it. Use `ring_slot()`.
- Seconds motion uses `SECOND_GLIDE` (`hands()`, `vector_second()`, `vector_spark()`); never `Sweep` or bare `SECOND_MILLISECOND`.
- Every face needs an ambient (always-on) group: dark, sparse (under ~6% lit), no per-second motion.
- Customisable faces return `configs` + `strings` from `build()`; `build_face.py` sets `Editable` automatically.
- New face: add its name to `FACES` in `toolkit/build_face.py`, document it in `docs/FACES.md`, run `export_designs.py <name>`.
- Changing `lib.py`: rerun `python3 toolkit/mock_face.py all` and compare `_sheet.png` before and after.
- Look at the images you render (mock and watch screenshot) before calling a face done; the mock has no animation or gyro.
- Never commit `*.keystore`, `*.apk`, `toolkit/build/` or `toolkit/backups/` (already in `.gitignore`).
- Package names stay `com.titanpreview.face.<name>` so rebuilds install over existing faces.

## Status
All 20 faces are installed and verified on the owner's watch (screenshots in `toolkit/faces/shots/`).
Wrist-tilt direction in `drift.py` is confirmed on the device; `aurora.py` uses the same pattern.
