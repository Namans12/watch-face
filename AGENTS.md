# AGENTS.md: start here if you are an AI coding agent

This repo builds live **Watch Face Format v2** faces for a Galaxy Watch (Wear OS 5, round 438 px AMOLED;
designs are also exported at 466 px) from plain Python. One face = one file in `toolkit/faces/`.

## Read first (in this order)
1. `docs/LESSONS.md`: what the owner wants, every fault met so far with its fix, and the checklist a face must pass.
2. `docs/BUILDING.md`: commands and the face module contract.
3. `docs/WFF-NOTES.md`: runtime behaviour measured on the watch. Skipping this costs hours.
4. `toolkit/faces/lib.py`: the helper vocabulary (gradients, planets, hands, bitmap fonts, arcs, complication slots, themes).
5. `docs/FACES.md` + `collection/`: what exists already and the house style. `docs/KNOWN-GAPS.md`: what is still weak, face by face.
6. `docs/AGENTIC.md`: the build loop. `docs/BRIEF.md`: a ready brief to hand to one agent per face.

## If you are asked to
- **Make a new face:** follow `docs/BRIEF.md`, then the checklist in `docs/LESSONS.md` section 6.
- **Refine a face:** read its line in `docs/KNOWN-GAPS.md` and the owner's note, change only that, and compare before and after.
- **Match a picture:** `docs/LESSONS.md` section 4.
- **Remove a face:** ask before deleting. Then put `None` in its place in `CATEGORIES`, never close the gap: the owner refers to faces by code. Check first that no other face imports from it.

## Repo map
| Path | What it is |
|---|---|
| `toolkit/faces/<name>.py` | the face modules (`NAME`, `CLOCK`, `build(S)`) |
| `toolkit/faces/lib.py` | shared drawing + WFF XML helpers |
| `toolkit/faces/fonts/` | Fraunces, Outfit, Space Grotesk (SIL OFL) + licences |
| `toolkit/faces/shots/` | real watch screenshots (`<name>.png`), mocks (`*.mock.png`), sheets (`_watch_sheet.png`, `_sheet.png`) |
| `toolkit/build_face.py` | build + sign + install + screenshot; `FACES` list is the registry |
| `toolkit/mock_face.py` | approximate renderer on the computer, no watch needed |
| `toolkit/audit_faces.py` | checks text fit, alignment, data sources and always-on brightness; run it on every face you touch |
| `toolkit/check_layout.py` | measures centring, how much of the always-on view is lit, and the notification dot and icon zones |
| `toolkit/make_collection.py` | writes `collection/<category>/` (previews, codes such as D01, index) |
| `toolkit/make_gallery.py`, `gallery_template.html` | one HTML page of every face with filters, sorting and keep/refine/drop marks (`--local` adds the git-ignored faces, `--only H J` re-renders just those categories) |
| `toolkit/gather.py` | copies every face (previews, app file, review page) into the git-ignored `all-faces/`, and zips it with `--zip` |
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
- Every face needs an ambient (always-on) group: the same face with the lights turned down (solid hands and digits, dimmed artwork, 6 to 12% lit, Google's limit is 15%), never a thin outline sketch, no per-second motion.
- Centre the visible time and main component, and keep readings away from the left edge (notification dot) and bottom edge (music or call icon). See `docs/LESSONS.md` section 1.
- Customisable faces return `configs` + `strings` from `build()`; `build_face.py` sets `Editable` automatically.
- New face: add its name to `FACES` in `toolkit/build_face.py` and to `CATEGORIES` in `toolkit/make_collection.py`, document it in `docs/FACES.md`, run `export_designs.py <name>`.
- When something breaks or the owner corrects you, add it to `docs/LESSONS.md` in the same change, so it is only learned once.
- Show the owner pictures first. Install, commit and push only when they say so.
- Changing `lib.py`: rerun `python3 toolkit/mock_face.py all` and compare `_sheet.png` before and after.
- Look at the images you render (mock and watch screenshot) before calling a face done; the mock has no animation or gyro.
- Never commit `*.keystore`, `*.apk`, `toolkit/build/` or `toolkit/backups/` (already in `.gitignore`).
- Package names stay `com.titanpreview.face.<name>` so rebuilds install over existing faces.

## Status
The faces in collection category A are installed and verified on the owner's watch (screenshots in `toolkit/faces/shots/`).
The wrist-tilt direction used in `aurora.py` is confirmed on the device.
