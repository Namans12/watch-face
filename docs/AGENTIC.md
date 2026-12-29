# Building new faces with an AI coding agent

The toolkit is shaped for agent-driven work: a face is one short Python file, there is a Mac-side renderer that produces an image
the agent can look at, and one command builds, installs and screenshots the real thing. This page describes the loop and gives a
starter prompt for Claude Code or any similar agent that can run shell commands and view images.

## What the agent needs to read

Start with [LESSONS.md](LESSONS.md): the owner's preferences, past faults with their fixes, and the checklist. To run several agents at once, give each one [BRIEF.md](BRIEF.md).

Then point it at these, in this order:

1. [BUILDING.md](BUILDING.md): commands and the face module contract (`NAME`, `CLOCK`, `build(S)`).
2. [WFF-NOTES.md](WFF-NOTES.md): what the Samsung runtime does and does not do. This stops it re-discovering the expensive lessons
   (integer geometry, slot placement, the frame cap).
3. `toolkit/faces/lib.py`: the helper vocabulary (gradients, hands, bitmap fonts, arcs, complication slots, theme configs).
4. One or two existing faces that are close to what you want, for example `toolkit/faces/cascade.py` (analog), `toolkit/faces/telemetry.py`
   (digital with live arcs and gliding seconds), `toolkit/faces/trio.py` (customisable dials and themes) or `toolkit/faces/aurora.py` (tilt).
5. [FACES.md](FACES.md) and the screenshots in `toolkit/faces/shots/`, so it knows the style of the collection and what already exists.

## The loop

1. **Write** `toolkit/faces/<name>.py` (lowercase, underscores) following the module contract.
2. **Preview on the Mac**: `python3 toolkit/mock_face.py <name> --time 10:08:32`.
3. **Look at the result**: open `toolkit/faces/shots/<name>.mock.png` (the agent must actually view the image, not assume). Check
   legibility of the time, the margins against the round edge, contrast, and the AOD version with `--ambient`
   (`<name>.aod.mock.png`). Iterate on steps 1 to 3 until the layout is right; each pass takes seconds.
4. **Register** the face: add its name to `FACES` in `toolkit/build_face.py`.
5. **Build and install on the watch**: `python3 toolkit/build_face.py <name>`. It installs, switches the watch to the face, wakes the
   screen and saves `toolkit/faces/shots/<name>.png`.
6. **Look at the real screenshot**. Fonts, tilt behaviour, frame rate, complication slots and AOD can only be judged on the watch.
   Iterate from step 1 with what you see.
7. **Document** the face in [FACES.md](FACES.md) (type, what moves, customisation) and rerun `mock_face.py all` to refresh the contact sheet.

The mock renderer is approximate (no animation, simplified complication slots, no gyro), so the final check is always the watch.
Without a watch, steps 1 to 4 plus `build_face.py <name> --no-install` still prove the face compiles.

## Rules to give the agent

- Integer geometry in XML; never let a float into `x`, `y`, `width`, `height`.
- Put complication slots directly under `<Scene>`, never in a group.
- Use `SECOND_GLIDE` (via `hands`, `vector_second`) for moving seconds; do not use `Sweep` or `SECOND_MILLISECOND` alone.
- Always provide an ambient group: dark, few lit pixels, no per-second motion.
- Keep dates at 20 to 24 px and values at 21 to 23 px (at 438 px), nothing useful below 19 px, and stay inside the safe circle ([DESIGN-KIT.md](DESIGN-KIT.md)).
- Do not edit `lib.py` helpers that other faces use without rerunning `mock_face.py all` and comparing the sheet.
- Never commit `*.keystore`, `*.apk` or `toolkit/build/`.

## Starter prompt

Paste this into the agent (adjust the bracketed parts):

````text
You are working in a Python toolkit that builds live Watch Face Format (WFF v2) faces for a Galaxy Watch
(Wear OS 5, round 438 px AMOLED). Read these first and follow them exactly:
  docs/LESSONS.md, docs/BUILDING.md, docs/WFF-NOTES.md, docs/FACES.md, toolkit/faces/lib.py,
  and toolkit/faces/cascade.py and toolkit/faces/telemetry.py as examples.

Task: design a new face called "[name]" (file toolkit/faces/[name].py).
Concept: [one clear, nameable idea, e.g. "a night-sky star chart where the hour is a bright star
on the ecliptic"]. Type: [analog | digital | hybrid]. Mood and palette: [..].
Customisation: [none | N swappable complications | colour themes].
It must show: time [+ date, battery, steps, heart rate as appropriate]. It must have an ambient
(always-on) group that is dark and sparse.

Work in this loop and do not skip the looking steps:
 1. Write the module (NAME, CLOCK, build(S) returning images/scene/preview, plus
    bitmap_fonts/configs/strings if needed).
 2. Run: python3 toolkit/mock_face.py [name] --time 10:08:32 and again with --ambient.
 3. View toolkit/faces/shots/[name].mock.png and [name].aod.mock.png. Critique them honestly
    (legibility, margins to the round edge, contrast, hierarchy) and fix problems. Repeat until good.
 4. Add "[name]" to FACES in toolkit/build_face.py.
 5. Run: python3 toolkit/build_face.py [name] --no-install  (must compile cleanly).
 6. If a watch is connected (adb devices shows one), run python3 toolkit/build_face.py [name],
    view toolkit/faces/shots/[name].png, and fix whatever differs from the mock.
 7. Add a section for the face to docs/FACES.md.

Hard rules: integer geometry only in XML; ComplicationSlot directly under Scene; seconds motion
via SECOND_GLIDE helpers; do not modify other faces; do not commit or push; never touch
*.keystore. Report what you built, what you checked, and anything you could not verify.
````

## Tips

- Ask for one face per session so the context stays small, and ask the agent to name the idea in one sentence before drawing anything.
- When a result looks wrong on the watch but right in the mock, the cause is usually in [WFF-NOTES.md](WFF-NOTES.md) (fractional geometry,
  a slot inside a group, a missing string resource for a customisable element).
- Remixing is cheap: "copy `trio.py` to `quartet.py`, swap the dials for a four-dial layout" is a good first task.
- Keep the agent honest about what it saw: ask it to describe the screenshot before declaring a face finished.
