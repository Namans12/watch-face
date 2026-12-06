# Watch Face Format toolkit

Twenty live **Watch Face Format** faces for Galaxy Watch and other Wear OS 5+ watches, written in
Python. No Android Studio, no Gradle: the toolkit draws the artwork with Pillow, emits Watch Face
Format XML, packages it with `aapt2`, `zipalign` and `apksigner`, and installs it on your watch over
Wi-Fi in a couple of seconds.

![All twenty faces on a Galaxy Watch](toolkit/faces/shots/_watch_sheet.png)

*Left to right, top to bottom: cascade, orbit, meridian, aperture, mono, tide, tide_day, drift, pulse, halo, dune, dune_digital, trio, lumen, chrono, aurora, eclipse, radar, bloom, stack.
Per-face screenshots and notes are in [docs/FACES.md](docs/FACES.md).*

What you get:

- 20 finished faces: analog, digital, hybrid, chronograph, 24-hour, widget and typographic designs, several with
  customisable complications and colour themes, and two that react to wrist tilt.
- Smooth seconds hands (about 26 fps on the watch) using a measured workaround for the Samsung runtime's frame cap.
- `mock_face.py`, a Mac-side renderer that previews a face without a watch.
- `check.py` and a 466 px SVG template for designing round OLED faces with proper safe zones and always-on limits.
- Notes on the Watch Face Format behaviour that is not in the documentation ([docs/WFF-NOTES.md](docs/WFF-NOTES.md)).
- A workflow for building new faces with an AI coding agent ([docs/AGENTIC.md](docs/AGENTIC.md)); agents start at [AGENTS.md](AGENTS.md).
- Layered SVG design files for every face in [designs/](designs/), editable in Figma or Illustrator.

## Quick start

1. Install the prerequisites (Python 3.10+, Pillow, Java 17, Android SDK build-tools): see [docs/SETUP.md](docs/SETUP.md).
2. Preview a face on your computer, no watch needed:

   ```bash
   pip install pillow
   python3 toolkit/mock_face.py cascade --time 10:08:32    # writes toolkit/faces/shots/cascade.mock.png
   ```

3. Pair your watch over wireless debugging (see [docs/SETUP.md](docs/SETUP.md)), then build and install:

   ```bash
   python3 toolkit/build_face.py cascade      # one face
   python3 toolkit/build_face.py all          # all twenty, with a screenshot of each
   python3 toolkit/build_face.py cascade --no-install    # just build the APK
   ```

4. On the watch, long-press the current face and swipe to the new face's name.

## Repo map

```
README.md              this file
AGENTS.md              entry point for AI coding agents (CLAUDE.md imports it)
LICENSE                MIT (code); fonts keep their own SIL OFL licences
docs/
  SETUP.md             install everything, prepare and pair the watch, troubleshooting
  BUILDING.md          commands, what each script does, the face module contract
  FACES.md             the 20 faces with screenshots and customisation options
  WFF-NOTES.md         Watch Face Format facts measured on a Samsung watch
  AGENTIC.md           building new faces with an AI coding agent, with a starter prompt
  DESIGN-KIT.md        the 466 px template and the design checker
  contest-playbook.html  research write-up from the design contest that started this project
designs/<name>/        layered 466 px SVG (editable in Figma/Illustrator) + previews for every face
toolkit/
  build_face.py        build, sign, install and screenshot faces
  mock_face.py         Mac-side approximate renderer
  export_designs.py    regenerates designs/ (layered SVG + previews)
  preview.py           SDK discovery, signing, adb helpers; PNG design to preview face
  check.py             design checker for exported PNGs
  make_template.py     regenerates titan-466-template.svg
  make_samples.py      regenerates samples/
  backup.py            zips sources, APKs and the keystore
  faces/               20 face modules, lib.py (shared helpers), fonts/, shots/ (gallery)
  samples/             throwaway demo design for exercising the toolkit
```

## Credits and licences

- Code: MIT, see [LICENSE](LICENSE).
- Fonts in `toolkit/faces/fonts/`: Fraunces, Outfit and Space Grotesk, each under the SIL Open Font License 1.1.
  The licence texts (`OFL-*.txt`) sit next to the fonts. The fonts are not covered by the MIT licence.
- The faces are original designs generated with the help of AI tooling, made for personal use on one's own watch.
- Watch Face Format is a Google and Samsung specification; this project is not affiliated with or endorsed by either.
