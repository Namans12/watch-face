# Brief for one agent building one face

Copy this, fill in the brackets, and give one copy to each agent. For a single face, follow it yourself.
The reasons behind every line are in [LESSONS.md](LESSONS.md).

````text
Repo: [absolute path to this repo]. You build ONE face, toolkit/faces/[name].py, for a round 438 px Galaxy Watch AMOLED.
Other agents may be building other faces in the same checkout.

READ FIRST: AGENTS.md, docs/LESSONS.md, docs/BUILDING.md ("The face module contract"), docs/WFF-NOTES.md, toolkit/faces/lib.py,
and two finished faces of the same kind: [e.g. roadster.py and mariner.py, or rampart.py and skyline.py]. Look at their previews in
collection/. That is the quality bar. Beat it.

THE FACE
Idea in one sentence: [..]
Type: [analog | digital]. Mood: [aesthetic | classy | rugged | luxury | playful]. Default colours: [..]. Two or more other themes.
Shows: time, [date, battery, steps, heart rate]. What moves, and what it means: [..]
[Reference picture: path. Judge yourself on one thing: side by side, a person should say "that is the same watch". Follow LESSONS section 4.]

LOOK
One light from the top left, real materials, deliberate shadows, bezel to the screen edge, art drawn at 3x and shrunk with LANCZOS.
Pillow only, no numpy. build(438) under about 30 s, images under about 300 KB each.
Time large and slightly bold. Dates 20-24 px, values 21-23 px, nothing useful under 19 px, readings end above 0.80 x S.
The visible time and main component are centred. Every part fits the theme. No reading at the left edge (notification dot, 9 o'clock)
or bottom edge (music or call icon, 6 o'clock).
Original artwork only: no film, comic, TV, game or brand emblems or names, also not in code or comments.

LIVE
Real data only, nothing that looks like data baked into an image. Seconds only through SECOND_GLIDE helpers.
Hand shadows are separate images so the light stays put. Always-on group: the same face with the lights turned down,
not an outline sketch. Solid hands and digits in the same place, the main artwork dimmed but shaded, black ground, 6-12% lit, no seconds.

RULES
Only create or edit toolkit/faces/[name].py, its previews, and your own scratch folder [path/work-name]. Do not touch lib.py, the other
tools, docs, collection, designs or another face. No git changes, no adb. Whole-number geometry. Slots directly under Scene.

LOOP (at least three real rounds)
  cd toolkit && python3 -c "
  import mock_face as m
  for amb, suf in ((False, ''), (True, '.aod')):
      m.render('[name]', 438, '10:08:32', amb).save('faces/shots/[name]' + suf + '.mock.png')"
Open the pictures, and 2x crops of the centre, rim and hands. List what looks flat, crude, misaligned or hard to read. Fix it.
Also look at 06:30:00, 12:58:47, every theme, and the always-on view.
Finish with: python3 toolkit/audit_faces.py [name]   (0 errors)
             python3 toolkit/build_face.py [name] --no-install   (must compile)

REPORT, short: what it shows, what moves, themes, audit and compile results, what is still weaker than you would like, and what only
the watch can confirm. Do not claim anything you did not check.
````

## After the agents finish (main agent)

1. Look at every picture yourself at full size and at 150 px. Send back what fails [the checklist](LESSONS.md#6-checklist-a-face-is-done-when).
2. Register: `FACES` in `build_face.py`, `CATEGORIES` in `make_collection.py`, a section in [FACES.md](FACES.md), a line in
   [KNOWN-GAPS.md](KNOWN-GAPS.md) if something is weak.
3. `python3 toolkit/audit_faces.py all`, `export_designs.py <names>`, `make_collection.py <category>`, `make_gallery.py --only <category>`.
4. Show the owner a sheet or the gallery page. Install and push only after a yes.
