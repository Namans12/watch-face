# Watch Face Format notes (Samsung runtime)

Facts learned by building and measuring these faces on a Galaxy Watch (Wear OS 5, Watch Face Format version 2). They are
observations of this runtime, not guarantees from the specification, and the Samsung runtime may differ from other Wear OS
watches. Code references are to `toolkit/faces/lib.py` unless stated.

## Geometry

- **Use integer geometry only.** Non-integer `x`, `y`, `width`, `height`, `centerX` and similar attributes are parsed as 0.
  Round everything when emitting XML; every helper in `lib.py` wraps coordinates in `round()`.
  Stroke `thickness` and font `size` are written with fractional values by `lib.py` and render correctly.
- Centre pivots are expressed as fractions: `pivotX="0.5" pivotY="0.5"`. A rotating image should be the full canvas size with its
  content centred, so rotating it about its centre is rotating about the watch centre (`rotating()`).

- **Arc strokes are centred on their radius** (half inside, half outside). Pillow draws an arc's width inward from the box, so a channel drawn with Pillow needs its box grown by half the
  stroke to line up with a live arc. `mock_face.py` draws arcs the way the watch does.

## Text and fonts

- Digits and text in custom typefaces are rendered as **bitmap fonts**: draw each glyph with Pillow, declare a `<BitmapFont name=...>`
  with one `<Character name resource width height/>` per glyph under `<BitmapFonts>`, and reference it from a `<BitmapFont family=... size=... color=.../>`
  tag placed **inside** `<Text>` (for `PartText`) or `<TimeText>` (for `DigitalClock`) instead of `<Font>`.
  `digit_font()` and `bitmap_font()` produce these, and `time_text(..., bitmap=True)` and `text(..., bitmap=True)` use them.
- Render the bitmap font at the size it will be displayed (pass the `size` that `digit_font` returns) so it is drawn 1:1.
- Bitmap fonts allow gradients, fades and glow inside the digits, which system fonts cannot do. The `text()` helper omits letter spacing and weight for bitmap fonts.
- System-font text uses `family="SYNC_TO_DEVICE"` with `weight`. Do not use `letterSpacing` on it: the Samsung runtime clips the left
  edge of the first glyph (a wide capital such as the M in "Mon" shows cut). `text()` drops it. Give system text a box at least 1.5x the
  font size tall; SamsungOne clips in anything tighter (`text()` grows short boxes about their centre).
- Template text takes printf-style placeholders with `<Parameter expression="..."/>`, for example `"%s %s"` with `[DAY_OF_WEEK_S]` and `[DAY]`.

## Frame rate and smooth seconds

- The Samsung runtime caps faces at **15 fps of expression updates**. `SECOND_MILLISECOND` alone redraws at an even **10 fps**, which makes a
  seconds hand visibly steppy. `<Sweep frequency="15"/>` on a `SecondHand` stutters for the same reason.
- Measured alternatives for a rotating seconds hand:
  - `Sweep` or `SECOND_MILLISECOND` alone: 10 fps, even, steppy.
  - `[SECOND]` tweened over 1 s: about 26 fps, but each tween starts 0 to 100 ms late (the value only refreshes on the 10 Hz tick), so the
    hand surges and stalls every second.
  - **The SECOND_GLIDE technique**: aim at the millisecond-exact angle and tween across every 0.1 s gap:

    ```xml
    <Transform target="angle" value="[SECOND_MILLISECOND] * 6">
      <Animation duration="0.1" interpolation="LINEAR" angleDirection="CLOCKWISE" fps="60"/>
    </Transform>
    ```

    About 26 fps measured on the watch, evenly paced, no per-second hitch. This is the `SECOND_GLIDE` constant in `lib.py`; it is used by `hands()`,
    `vector_second()` and `vector_spark()`, and by the orbiting bead in `ring_slot()`.
- Prefer vector seconds hands (`vector_second`: `<Line>` and `<Ellipse>` inside a `PartDraw` that is rotated by the renderer) over a bitmap
  hand: no bitmap resampling, so no edge shimmer as it sweeps.
- A `PartImage` needs `pivotX="0.5" pivotY="0.5"` to rotate about its centre.

## Complications and customisation

- **`ComplicationSlot` must be a direct child of `Scene`.** Inside a `Group` it is silently ignored: no error, the slot simply never appears
  in the customise screen. `ring_slot()` documents this; so the slots in `trio`, `lumen`, `chrono` and `dune_digital` are siblings of the active and ambient groups.
- Because a slot cannot live inside the `active` group, it carries its own ambient variant: `<Variant mode="AMBIENT" target="alpha" value="0"/>` hides it in ambient mode.
- A customisable slot declares `isCustomizable="TRUE"`, `supportedTypes`, a `DefaultProviderPolicy` (for example `STEP_COUNT` with type `SHORT_TEXT`), and a `BoundingOval` for the tap target.
  It contains one `<Complication type=...>` block per supported type, each drawing what that type should look like. `ring_slot()` provides blocks for
  `RANGED_VALUE`, `GOAL_PROGRESS`, `SHORT_TEXT`, `MONOCHROMATIC_IMAGE` and `SMALL_IMAGE`.
- Ranged and goal data fill a ring that eases (`<Animation duration="0.9" interpolation="EASE_OUT"/>`) to each new value. Text-only data gets a ring with a bead that orbits once a minute.
- Complication expressions: `[COMPLICATION.TEXT]`, `[COMPLICATION.MONOCHROMATIC_IMAGE]`, `[COMPLICATION.SMALL_IMAGE]`, `[COMPLICATION.RANGED_VALUE_VALUE/MIN/MAX]`,
  `[COMPLICATION.GOAL_PROGRESS_VALUE]` and `[COMPLICATION.GOAL_PROGRESS_TARGET_VALUE]`. A `<Condition>` with `<Compare>` branches picks the layout depending on whether the
  provider supplied an icon, text or both.
- **`Editable=true` and string resources.** `watch_face_info.xml` must say `<Editable value="true"/>` for the Customise button to appear (`build_face.py` sets it automatically when the face has
  configurations or a slot). `ColorConfiguration` and slot `displayName` values must be **string resource names**, not literal text, so the names go in `strings.xml`
  (`theme_config()` returns them in its `strings` dict; faces return them as `spec["strings"]`).
- **Translucent theme colours.** A `ColorOption` takes `#aarrggbb`, so a halo can be a see-through colour from the theme. The build does not check colours at all: a
  malformed one compiles. `audit_faces.py` checks them, and checks that no `[CONFIGURATION.<id>.<n>]` index is beyond the theme's list. Translucent ones are not yet confirmed on the watch.
- `tintColor` also works on `DigitalClock` and `PartText` (confirmed on the watch by Stack's orange minutes).
- **Theming with `tintColor`**: `tintColor="[CONFIGURATION.themeColor.0]"` on a `PartImage` tints a greyscale image live from the selected colour option. Lumen's sunburst dial is a single greyscale image tinted this way.
  Colour options are defined as `<ColorOption id displayName colors="#aarrggbb ...">` inside a `<ColorConfiguration>` under `<UserConfigurations>`, and addressed by index as `[CONFIGURATION.<id>.<n>]` (`cfg(n)`).

## Motion and sensors

- **Transform and Animation**: any numeric attribute can be driven by a `<Transform target="..." value="expression">`, optionally wrapped around an `<Animation duration interpolation>`.
  Used for rotation (`target="angle"`), arc ends (`target="endAngle"`), vertical position (`target="y"`, for example a water level) and alpha.
  A level that resets at midnight can ease back over three seconds with `<Animation duration="3" interpolation="EASE_IN_OUT"/>`.
- **Gyro**: `<Gyro x=... y=... angle=.../>` inside a `Group` offsets or rotates the group using expressions of `[ACCELEROMETER_ANGLE_X]` and `[ACCELEROMETER_ANGLE_Y]`, clamped with `clamp(v, -40, 40)`.
  This works on the watch. The direction is confirmed on device: a group that counter-rotates (`-0.9 * tilt`) stays level with the world, and layers shifted at 0.25 and 0.6 of the tilt give two depths of parallax.
  `aurora` uses three layers with factors 0.3, 0.6 and 1.0. Layers that shift must overhang the screen so tilting never exposes an edge (a rotating water layer needed 1.9 screens of width).
- **Taps**: version 2 has no tap switch. A tap only wakes the watch from always-on. Version 4 (Wear OS 6) can animate that change with `duration`, `startOffset` and
  `interpolation` on `<Variant mode="AMBIENT">`.
- **Ambient mode**: two groups swapped with `<Variant mode="AMBIENT" target="alpha" value="0|255"/>` (`group(..., mode="active"|"ambient")`). Keep the ambient group dark and sparse (few lit pixels, no per-second updates).

## Data sources used

| Expression | Used for |
|---|---|
| `[HOUR_1_12]`, `[HOUR_0_11]`, `[MINUTE]`, `[SECOND]`, `[SECOND_MILLISECOND]` | Time-driven rotations and highlights (cascade, bloom, stack, the glide) |
| `[HOUR_0_23_MINUTE]` | Fractional hour of the day (24-hour discs, a level that rises over the day, sun and moon paths) |
| `DigitalClock` / `TimeText` | The displayed time itself (formats such as `h:mm`, hour format `SYNC_TO_DEVICE`) |
| `[DAY]`, `[DAY_OF_WEEK_S]` | Date text |
| `[IS_24_HOUR_MODE]` | Switching layouts between 12 and 24-hour time (documented, not yet confirmed on the watch) |
| `[BATTERY_PERCENT]` | Battery readouts and gauges |
| `[STEP_COUNT]`, `[STEP_GOAL]`, `[HEART_RATE]` | Pulse gauges |
| `[ACCELEROMETER_ANGLE_X]`, `[ACCELEROMETER_ANGLE_Y]` | Tilt parallax (aurora) |
| `[COMPLICATION.*]` | Customisable slots |
| `[CONFIGURATION.<id>.<n>]` | User colour themes |

System complication providers requested as defaults: `WATCH_BATTERY`, `STEP_COUNT`, `HEART_RATE`. `lib.py` also knows the default type for `DAY_AND_DATE`, `SUNRISE_SUNSET`, `NEXT_EVENT`, `UNREAD_NOTIFICATION_COUNT` and `WORLD_CLOCK`, so any of them can be set as a slot default.

## Packaging

- Manifest: `<uses-feature android:name="android.hardware.type.watch"/>`, `android:hasCode="false"`, and
  `<property android:name="com.google.wear.watchface.format.version" android:value="2"/>`.
- Version 2 needs `minSdk 34` (Wear OS 5). `build_face.py` links with `--min-sdk-version 34 --target-sdk-version 35`; `preview.py`'s flat-PNG preview faces use version 1 and minSdk 33.
- Metadata: `<Metadata key="CLOCK_TYPE" value="ANALOG|DIGITAL"/>` and `<Metadata key="PREVIEW_TIME" value="10:08:32"/>`.
- Clip the root to the round display: `<WatchFace width height clipShape="CIRCLE">`.
- A face's picker thumbnail is `res/drawable-nodpi/preview.png` (at most 320 px), referenced in `watch_face_info.xml`.
- Images go in `res/drawable-nodpi/` so Android does not rescale them for density.

## Design tips that came out of the measurements

- Dither gradients with a little noise (`field()`) so they do not band on the OLED.
- Supersample vector-style drawing (`canvas()` at 3x, `down()` to resample) for clean edges.
- True black (`#000000`) is off on an OLED: let scenes fall to it at the edges.
- Mock renders are approximate; always confirm timing, tilt and fonts on the watch.
