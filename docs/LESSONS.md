# Lessons: what the owner wants, what broke, and how it was fixed

Collected from every design round of this project (November to December 2026). **Read this before drawing or fixing a face.**
It has the owner's feedback turned into rules, every fault met so far with its cause and fix, and the checklist a face must pass.
Runtime facts are explained in full in [WFF-NOTES.md](WFF-NOTES.md); weak spots of individual faces are in [KNOWN-GAPS.md](KNOWN-GAPS.md).

Tags: **[audit]** = `audit_faces.py` catches it, **[lib]** = the helpers already do it, **[eye]** = only looking catches it,
**[watch]** = only the watch can show it.

## 1. What the owner wants

These come from feedback on real faces (quotes lightly shortened). A face that breaks one of them gets sent back.

### Text and size
| Rule | The feedback behind it |
|---|---|
| Time big, a little bold, readable at a glance. When unsure, go bigger. | "Time and text can be bigger and better to fit in properly." Asked for on Aurora, Orbit, Dune Digital and then on all faces. |
| Dates 20 to 24 px, battery and other values 21 to 23 px, nothing useful below 19 px (at S = 438). | The first faces had 11 to 17 px labels, and nearly every one had to be redone. |
| Air between date, time and values. | "The spacing between the date and the time should be a little increased." |
| Values and icons in small round dials are centred as a pair, and scenery never runs through them. | "See if the bottom text in those circles is aligning properly." The cause was a low number and dune lines crossing it. |
| Keep readings clear of the bottom: labels end above 0.80 x S. | "Battery a little up so it does not collapse when Samsung Music or any other notification icon comes at the bottom." |
| Nothing is ever cut, on any date or value. | "Text is being cut", "the M in Mon is cut from the start". |
| Exception: when a supplied design has small sub-dial text, keep it small. | "The smaller circles have small manageable text, but in our live one it is comparatively very bigger." |

### Look
| Rule | The feedback behind it |
|---|---|
| The typeface and colours of the time belong to the scene. | "Make the font a little matching with the theme of this whole celestial environment." |
| To blend a time into a scene, lower its opacity evenly. Do not fade it out. | Two fade versions of Dune Digital were rejected ("not a proper fade and blend"). An even 45% opacity was approved. |
| Leave the best part of the picture uncovered. | "Shift it upwards so I get a good view of the scenery below." |
| Premium means depth: real shadows, bevels, materials, layered parts. | "I really want a premium looking face ... depth and shadows and components." |
| Shapes must be complete and properly rendered. | "These planets are partial, not properly built and rendered." |
| Lines and gradients are smooth. | Asked for on Dune's ridge lines. |
| A range of moods: aesthetic, classy or formal, rugged digital, luxury analog, a subtle everyday one. | Asked for across several rounds, always split between analog and digital. |

### Consistency, alignment and room (refining round, 29 December 2026)
| Rule | The feedback behind it |
|---|---|
| Every part belongs to the face's theme: font, icons, frames, dials, hands and always-on. Nothing may look borrowed from another face. | "Nothing should be felt like it's a very outsider, left out or odd one out component." |
| The time and the main component (a core, an emblem, a dial) sit on the centre line. Centre what is **visible**, not its box: a seven-segment "1" and small running seconds push the digits sideways. | "It should be very much aligned at the center rather than floating towards one side." Bulwark's always-on time was 18 px right, Dodeca's 12 px left. |
| Off-centre is allowed only when it is clearly the design (Stack's staggered digits), and then it must look balanced. | "It's fine to have it in a certain way ... do not make it look absurd or weird." |
| Backgrounds are free: scenery, pixel art, anything. The rules above are for the parts on top. | "The watch face behind that can be however it is." |
| Do not crowd or stack parts at the left, right or bottom. | "Components are not really messing up and congested or stacking up." |
| **Left edge, 9 o'clock:** the unread dot (orange, red when urgent) appears here, also on always-on. No text, icon or value there. Ticks and rings may pass under it. | "Keep enough that it has a bit of breathability for that red dot on the left and the bottom." |
| **Bottom, 6 o'clock:** the icon of music, a call or a timer appears here. No text, icon or value there. | "It would just simply clash with our watch face component." |
| Top and right have no system marks, so a design may use them, but keep the sides visually balanced. | "Even if it's going up or to the right, that is still fine." |
| Leave breathing room, not a hole: the space should look intended. | "Don't really leave too much space." |

Working sizes at S = 438, until they are measured on the watch with a real notification and music playing: left zone x below 36 and y 190 to 248,
bottom zone y above 380 and x 175 to 263. Readings still end above 0.80 x S.

### Always-on
| Rule | The feedback behind it |
|---|---|
| The always-on view is the same face with the lights turned down, not a thin line drawing of it. Someone should know which face it is. | "The lit screen looks nice, but the always-on feels like trash." The cause was an old rule in this repo (under 6% lit), which turned every face into hairline outlines. |
| Hands and digits stay solid, in the same shape, font and position as when lit, only dimmer. Nothing jumps when the screen wakes. | Hollow hands and outlined digits were in nearly every face sent back. |
| Keep the one part that gives the face its character (core, flower, emblem, bezel) as real, dimmed artwork with its shading, fading to black. | Arc's reactor had become a bare triangle, Abyss's jellyfish an outline. |
| Keep it calm: time, that one part, and the date if the face has one. Leave out secondary values, tiny labels and seconds. | |
| Aim for 6 to 12% of pixels lit. Google's limit is 15%, measured across the whole day. | Wear OS app quality, WO-P7. |

What worked in the refining rounds:
- Digital watch with running seconds: give the seconds their own small panel. Then the time can sit on the centre line and does not move when the screen wakes.
- Bezels: keep only the soft light on the upper-left edges of the real artwork and let the rest fall to black. A line of constant width reads as a sketch.
- Patterned dials (stained glass, engine turning): light a few symmetrical parts, brightest near the centre, true black between them.
- Hands: solid, in their own metal, clearly brighter than the art. `night_hand()` in `guilloche.py` turns a lit hand into its dimmed version.
- A glow must reach black without a step. Cutting every value below a threshold to zero leaves a visible outline, so the glow looks like a disc, a band or a slice.
  Subtract a small floor from the smooth picture instead, dither lightly, and keep neighbouring pixels within 3 levels. Fade scenery sideways over 60 px or more.
- Dim small parts (markers, screws, stone chips, stitches) as whole objects. A brightness threshold breaks them into fragments.
- Hide customisable dials completely. Empty dials drawn as grey discs look like small moons.
- Leaving a value out can make the view lopsided. If the battery next to the date goes, centre the date.
- Keep every reading in one fixed place. A date that hops out of the way of a hand looks like a fault.
- What cannot show on black (a shadow, dark hands) becomes a pale version of the same shape.
- Scene faces work best as the same place at night: lit windows, a campfire, moonlit dunes, a dark pond with the same fish.
- Faint sheens (brightness 1 to 24 of 255) are not counted by `check_layout.py`, but a strict reading of Google's 15% counts every pixel that is not black.
  Keep them small, and set anything below about 8 to pure black. This matters for a Play Store release.

`lights_down()` in `lib.py` makes such a view from the lit artwork, and `python3 toolkit/check_layout.py <name>` measures the result. A pale dial becomes a dark one
with lit numerals.

### What the owner kept and dropped, 29 December 2026
Of 141 faces: 3 kept as they are, 100 to refine, 38 dropped. The owner gave no reasons, so this is a reading of the pattern, not a quote.
- **All 3 kept faces are analog** and built around one strong idea. **30 of the 38 dropped are digital**: 30 of 68 digital faces went, but only 8 of 73 analog.
- Dropped digital faces are mostly thin or plain digits on a flat or dark ground, or a panel crowded with small readouts.
- Dropped analog faces are mostly the generic ones (plain diver, GMT, enamel, tachymeter), with little character of their own.
- Of several versions of one idea, the owner keeps the richest and drops the rest. Offer fewer, better variations.

### Life and motion
| Rule | The feedback behind it |
|---|---|
| Something moves with meaning: planets as hands, water that fills over the day. | Orbit's planets came from the owner's own idea. |
| Seconds glide. Any stutter gets reported. | "Seconds hand stutters and is not smooth at all." |
| Dials and colours can be customised where it suits the face. | "If I want to switch the battery with my steps, or have my heart rate." |
| Wrist tilt keeps water level with the world. | Direction confirmed by the owner on the watch ("Stays level"). |

### Working from a picture the owner supplies
| Rule | The feedback behind it |
|---|---|
| Match it closely. Inspired-by is not enough. | "They were not really matching with the ones you created." |
| Hands must match in length, width, tip, tail and hub. | "The watch hands in basically all of the analog designs have some inconsistency compared to the image." |
| Recessed windows keep their depth and angle. | "The 18 section is a bit in depth in the image, but in the live version does not look good." |
| If the background is what they love, use the picture's own pixels for it (section 4). | "Try to replicate the picture that I gave you, their background, with your work." |

### How to work with the owner
- Show pictures first. Install only after a yes, and push only after a clear go-ahead for that push. The repo is public.
- Changing one thing means changing only that thing: "In that one, don't change anything for the time."
- Offer variations side by side with short codes (`B: 45%`), so a choice takes one word.
- Keep going without questions when they step away. Batch the results into one sheet.
- Installing: skip the screenshots (`--no-shot`). The owner checks on the wrist and reports back.
- Say plainly what was only seen in the computer preview. Never call motion or smoothness checked without the watch.

## 2. Faults met, with cause and fix

### Text
| Symptom | Cause | Fix |
|---|---|---|
| First letter cut ("Mon" loses the left of its M) | `letterSpacing` on Samsung's system font clips the first glyph | Never use it. `text()` drops it. [lib] [audit] |
| Tops or bottoms of text cut | Samsung's font draws taller than the box | Box at least 1.5 x the font size. `text()` grows short boxes. [lib] [audit] |
| Long values spill or touch ("Wed 30 Sep", 28450, 100%, 188 BPM) | Designed around short sample values | Test the longest ones. The audit does it. [audit] |
| 24-hour time runs off the round edge ("20:00") | Only 12-hour time was tried | Test 20:00 in 24 h mode. [audit] |
| Wide hours collide with other parts (10, 11, 12) | Only one-digit hours were tried | Check 10:52, 12:08 and 12:58. [audit] [eye] |
| Text or parts appear in the top left corner | Decimal `x`, `y`, `width` or `height` is read as 0 | Whole numbers only. [lib] [audit] |
| Custom digits show in the system font | `<Font>` used for a bitmap font | Use `<BitmapFont>` inside `Text` or `TimeText`. [lib] |
| Glow around digits is cut into a faint rectangle | Glyph images had no padding | Pad glyphs by more than the glow radius. [eye] |
| Date shows in plain text where the design has gold capitals | The mock lacked those glyphs, or the font was never declared | Map lowercase letters to capital glyphs in the bitmap font ("Fri" shows FRI). [audit] |
| Icon and value do not line up | The icon was baked into the image, the value is live | Draw them as one centred pair, for the shortest and longest value. The audit cannot see baked-in icons. [eye] |

### Rings, colours and layers
| Symptom | Cause | Fix |
|---|---|---|
| Live ring sits beside its channel | WFF centres a stroke on its radius, Pillow draws it inward from the box | When drawing a static channel with Pillow, grow the box by half the stroke. The mock now does the same as the watch. [lib] |
| Theme colour ignored or wrong | `theme_config` used to turn `#aarrggbb` into a 10-digit colour. It compiled happily. | Fixed in `lib.argb`. Malformed colours are now an error. [lib] [audit] |
| A theme shows a missing colour | An index beyond the theme's list | Now an error. [audit] |
| Complication never appears | `ComplicationSlot` inside a `Group` | Put it directly under `Scene`, via `ring_slot()`. [lib] [audit] |
| Tilting shows an empty edge | A tilt layer was exactly screen sized | Overhang every layer that shifts. [eye] |
| Colour bands in dark gradients | 8-bit steps on OLED | Dither with `field()`. [lib] |
| `ZeroDivisionError` when a fade is set to "keep all" | `(1 - keep)` in the denominator | Guard with `max(1e-6, 1 - keep)`. |

### Hands and motion
| Symptom | Cause | Fix |
|---|---|---|
| Seconds hand stutters | The runtime updates 10 to 15 times a second. `Sweep` and bare `SECOND_MILLISECOND` are steppy. | `SECOND_GLIDE` (about 26 fps, evenly paced). [lib] [audit] |
| Seconds stutter only just after installing | The watch was busy with repeated installs | Leave it idle for a minute before judging. |
| Seconds hand shimmers | A bitmap is resampled at every angle | Use `vector_second()`. [lib] |
| The light on a part turns with the part | Shine or shadow baked into a rotating image | Keep light in fixed layers above it. Make the hand shadow a separate full-size image, offset down and right, at the same angle. [eye] |
| Hands vanish against the artwork | Centrepiece as bright as the hands | Keep the centrepiece a step darker, with a dark outline and a shadow under the hands. [eye] |
| Hands look like they float, or have no hub | Hub or cap missing | Always draw a stepped hub and a centre pin. [eye] |

### Wrong data
| Symptom | Cause | Fix |
|---|---|---|
| Fuel-style gauge showed seconds | Decoration wired to a handy value | Every gauge shows what its label or icon says. [eye] |
| Moon followed the day of the month | Shortcut formula | Use the real lunar cycle (checked to about a day). |
| Heart-rate gauge full at 120 bpm | Range too narrow | 40 to 180 bpm. |
| Sample numbers frozen into the picture | Baked while tracing a design | Live data only. Nothing that looks like data goes in a bitmap. [eye] |

### Building and installing
| Symptom | Cause | Fix |
|---|---|---|
| Install rejected, signature mismatch | A new checkout made its own signing key | Restore the original keystore (kept privately, never in git). |
| Faces reinstalled again and again | The script waited for the word "Success", which is never printed | Check the exit code. |
| Build says OK but nothing is on the watch | With no watch connected it only builds | Confirm with `adb shell pm list packages`. |
| App files built for the wrong screen | The default without a watch was 480 px | The default is now 438. Pass `--size` for another watch. |
| Screenshots are blank, or show settings or a notice | Screen asleep, or taken mid-switch | Wake the watch, wait about 4 s, look at every capture before keeping it. |
| Watch disappears | It turns its Wi-Fi off while on Bluetooth, or is on another network | Turn Wi-Fi on, same network, on the charger, wireless debugging screen open. |
| "protocol fault" or "no route to host" | adb's background process is stuck | `adb kill-server`, `adb start-server`, pair again. |
| adb finds nothing but the watch is there | adb's own discovery failed | `dns-sd -B _adb-tls-connect._tcp local.` finds it, `dns-sd -L` gives the port. |
| "more than one device" | Listed twice, by address and by name | Set `ANDROID_SERIAL` to one of them. |
| A check passes suspiciously, or fails for all names at once | zsh does not split `$NAMES` in `for n in $NAMES` | Write the names out, or use `bash -c`. |
| Parallel render fails with "No such file <stdin>" | Worker processes need a real file | Save the script to a file first. |
| Contact sheets change after previewing one face | `mock_face.py` rewrites `_sheet.png` | Restore it with git, or call `mock_face.render()` from Python. |

## 3. Making it look premium

- **One light, from the top left.** Raised parts get a bright top-left edge, a dark bottom-right edge and a soft shadow. Recessed
  parts are the reverse. Shadows sell the depth, so draw them deliberately.
- **Real materials.** Brushed metal is fine streaks plus broad soft highlights. Too coarse and it looks like wood grain, too even
  and it looks like plastic. Add slight grain everywhere.
- **Fill the screen.** The bezel reaches the edge. No black margin and no drawn watch case floating in space.
- **Hands** are faceted along the spine, with a pale inlay and a pointed tip. Hour about 0.45 and minute about 0.66 of the radius.
- **Glow** has a bright core, a coloured halo and a faint spill on the metal beside it.
- **Draw at 3x** or more and shrink with LANCZOS. Compute symmetry, never place by eye.
- **Fewer, larger shapes read best on a wrist.** Hairlines and small detail disappear or shimmer.
- **Centrepieces: stern, simple, geometric.** Rounded or detailed animals turn into toys. Rejected on sight: a cartoon owl, a
  parrot-like falcon, a comet with leg-like tails, a lightning burst that looked like a bare tree, mountains like loose rocks.
  Blur the silhouette and ask what it looks like to someone who was not told.
- **Original artwork only.** No film, comic, TV or game emblem, and no brand name or logo, in the art, the code or the notes.

## 4. Matching a supplied picture

1. Crop so the watch rim is the image edge, at 3 x 438 = 1314 px. Divide any position by 3 to get face coordinates.
2. **Measure first.** Radii of every ring, tick lengths, marker sizes, bevel widths, hand length, width, tip and tail, and colours.
   Write them down.
3. Render at the picture's own time and make a sheet: picture, yours, 50% blend, plus 3x crops of rim, marker, ring and hands.
4. List the five biggest differences, fix them, repeat at least four times.
5. If a protected emblem is in the way, remove it completely (also its shadow and outline) and put an original centrepiece there.

**Using the picture itself as the background** gave the best match of all (average difference about 1 of 255 or less):
- Cut out hands, their shadows, the emblem and the lit ring, with masks as tight as possible.
- Fill holes with real pixels of the same material. Rotate along the same radius for rings and rims, mirror for symmetric dials, and
  clone along the weave for cloth. Correct the brightness, feather the seams and continue panel lines by hand.
- Cut the hands from the picture too, turn them upright and continue the shaft to the hub.
- Grade the new centrepiece to the picture's light, black level and grain, and give it a contact shadow.
- Keep the source and the plate-making script beside the face, never in a Downloads folder.
- The face then contains someone's picture. Get the owner's decision before it goes into a public repo.

## 5. Working with several agents

- One face per agent, in parallel, each with the brief in [BRIEF.md](BRIEF.md). Agents touch only their own module and a scratch folder
  of their own. Shared helper files in a common folder have been overwritten before.
- The main agent registers the faces afterwards, reruns every check itself and **looks at every picture**. Agents' reports were
  honest, but close to half the first versions still needed a round back for how it looked.
- Look at before and after side by side, lit and always-on, at the size of the watch. That picture finds faults no number shows: cut edges, broken markers,
  a lopsided date, a value lying across a busy part of the artwork.
- Send back one or two precise points ("tails look like bent legs"), and say what must not change.
- If a usage limit stops agents, resume the same ones. They keep their work. Ask them to save early.

## 6. Checklist: a face is done when

1. The idea fits in one sentence, and something in it moves with meaning.
2. `python3 toolkit/audit_faces.py <name>` reports 0 errors, and every warning is intended.
3. You looked at it at 10:08, 06:30, 12:58 and 20:00 in 24 h mode, with a long date, five-digit steps, 100% and 4% battery.
4. You looked at every colour theme, and at the always-on version **beside the lit one**: recognisably the same face, solid hands and digits, 6 to 12% lit, no seconds.
5. The time reads at arm's length: shrink the preview to 150 px and check.
6. No reading ends below 0.80 x S, unless it copies a supplied design and that is noted in KNOWN-GAPS.
7. The visible time and the main component are centred, every part fits the theme, and the dot (left) and activity icon (bottom) zones are free of readings.
8. Hands stay visible over every part of the artwork.
9. `python3 toolkit/build_face.py <name> --no-install` compiles.
10. It is registered: `FACES`, `CATEGORIES`, [FACES.md](FACES.md), [KNOWN-GAPS.md](KNOWN-GAPS.md), `designs/`, the collection and the gallery.
11. The report says what was not checked on the watch.

## 7. Still to be confirmed on the watch

The category A faces were seen on the watch. A handful of later ones were installed once, in older versions. Everything else has only been
seen in the computer preview, so check these there first:

- Translucent theme colours (`#aarrggbb` in a `ColorOption`), used for ring halos on many category K faces.
- Maths in expressions: `%`, `abs`, `&&` and `||`, used for flickers, and sun and moon paths.
- `IS_24_HOUR_MODE` on Rampart and Letterpress.
- Weight: many rotating full-screen layers (Astrolabe, Crucible), 300 or more parts (Rampart).
- Battery use of any face over a full day.

## 8. Ideas asked for or found, not built yet

- **Tap to reveal the time.** Version 2 of the format has no tap switch: a tap only wakes the watch. Today's workaround is a "closed"
  always-on view and an "open" lit view. Version 4 (Wear OS 6) can animate that change with `duration`, `startOffset` and
  `interpolation` on `<Variant mode="AMBIENT">`. Check the watch with `adb shell getprop ro.build.version.sdk` before relying on it.
- Thousands separators in step counts.
- Different hand shapes per colour theme.
