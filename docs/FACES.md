# The faces

Twenty live Watch Face Format faces. Each is its own app (`com.titanpreview.face.<name>`), so all of them stay installed side by side.
Screenshots are real captures from a Galaxy Watch (438 px round screen). Mac-side approximations from `mock_face.py` sit next to them in
[`toolkit/faces/shots/`](../toolkit/faces/shots/) as `<name>.mock.png` (active) and `<name>.aod.mock.png` (always-on).

All faces show live time and, where relevant, date, battery, steps or heart rate. Implementation details and runtime quirks are in [WFF-NOTES.md](WFF-NOTES.md).

| Face | Type | Customisation |
|---|---|---|
| [Cascade](#cascade) | Analog | None |
| [Orbit](#orbit) | Hybrid | None |
| [Meridian](#meridian) | 24 h analog | None |
| [Aperture](#aperture) | Regulator | None |
| [Mono](#mono) | Digital | None |
| [Tide](#tide) | Digital | None |
| [Tide Day](#tide-day) | Digital | None |
| [Drift](#drift) | Digital | None (tilt-reactive) |
| [Pulse](#pulse) | Widgets | None |
| [Halo](#halo) | Digital | None |
| [Dune](#dune) | Analog | None |
| [Dune Digital](#dune-digital) | Digital | Two swappable dials on the sand (steps and heart rate by default) |
| [Trio](#trio) | Digital | Three swappable dials; four colour themes (Citrus, Lagoon, Rose, Volt) |
| [Lumen](#lumen) | Dress analog | Two swappable sub-dials (battery and steps by default); four dial colours (Midnight, Forest, Bordeaux, Graphite) |
| [Chrono](#chrono) | Chronograph | Three swappable sub-dials (battery, steps, heart rate by default); four accents (Racing, Gulf, Taxi, Lime) |
| [Aurora](#aurora) | Digital | None (tilt-reactive) |
| [Eclipse](#eclipse) | Hybrid | None |
| [Radar](#radar) | Hybrid | None |
| [Bloom](#bloom) | Digital | None |
| [Stack](#stack) | Typographic | Four palettes (Ember, Glacier, Lime, Mono) |

**Customising.** On the watch, long-press the face and tap **Customise**. Swipe to the colour page to change the theme, or to the complications page and tap a dial to choose what it shows (battery, steps, heart rate, weather, calendar, sunrise and so on). Ranged data such as battery fills its ring and eases to each new value; text data such as steps gets a ring with a bead that circles once a minute.

## Cascade

![Cascade](../toolkit/faces/shots/cascade.png)

- **Module:** `toolkit/faces/cascade.py` (`python3 toolkit/build_face.py cascade`)
- **Type:** Analog
- **What moves:** Numerals taper from a large 12 to a small 11 along a spiral; the current hour's numeral lights up. Hour and minute hands, a gliding vector seconds hand.
- **Customisation:** None

## Orbit

![Orbit](../toolkit/faces/shots/orbit.png)

- **Module:** `toolkit/faces/orbit.py` (`python3 toolkit/build_face.py orbit`)
- **Type:** Hybrid
- **What moves:** No hands. A ringed gas giant (hour), a cloudy blue world (minute) and a white moon (seconds) orbit the time at the centre, each lit from the centre.
- **Customisation:** None

## Meridian

![Meridian](../toolkit/faces/shots/meridian.png)

- **Module:** `toolkit/faces/meridian.py` (`python3 toolkit/build_face.py meridian`)
- **Type:** 24 h analog
- **What moves:** A sky disc (night, dawn, noon, dusk) turns once a day under a fixed meridian line, so the colour at 12 o'clock is the sky right now.
- **Customisation:** None

## Aperture

![Aperture](../toolkit/faces/shots/aperture.png)

- **Module:** `toolkit/faces/aperture.py` (`python3 toolkit/build_face.py aperture`)
- **Type:** Regulator
- **What moves:** Hour and minute rings turn under a brass lens at 12, with a centre seconds arc.
- **Customisation:** None

## Mono

![Mono](../toolkit/faces/shots/mono.png)

- **Module:** `toolkit/faces/mono.py` (`python3 toolkit/build_face.py mono`)
- **Type:** Digital
- **What moves:** Heavy warm hour stacked over a hairline cool minute. Contrast of weight, not colour, separates them.
- **Customisation:** None

## Tide

![Tide](../toolkit/faces/shots/tide.png)

- **Module:** `toolkit/faces/tide.py` (`python3 toolkit/build_face.py tide`)
- **Type:** Digital
- **What moves:** A luminous sea rises through each hour: empty at :00, nearly full at :59. Tide-gauge ticks mark the quarters.
- **Customisation:** None

## Tide Day

![Tide Day](../toolkit/faces/shots/tide_day.png)

- **Module:** `toolkit/faces/tide_day.py` (`python3 toolkit/build_face.py tide_day`)
- **Type:** Digital
- **What moves:** A 24-hour bucket: empty at midnight, brimming by 23:59, then a 3-second ebb. Gauge on the right labels 06, 12 and 18.
- **Customisation:** None

## Drift

![Drift](../toolkit/faces/shots/drift.png)

- **Module:** `toolkit/faces/drift.py` (`python3 toolkit/build_face.py drift`)
- **Type:** Digital
- **What moves:** The 24-hour sea, but it stays level with the world as you tilt your wrist, with motes at two depths sliding at different speeds (parallax). Uses the accelerometer (Gyro).
- **Customisation:** None (tilt-reactive)

## Pulse

![Pulse](../toolkit/faces/shots/pulse.png)

- **Module:** `toolkit/faces/pulse.py` (`python3 toolkit/build_face.py pulse`)
- **Type:** Widgets
- **What moves:** Three gradient gauges for steps, battery and heart rate wrap a crisp digital time. Every arc is live, every value has an icon.
- **Customisation:** None

## Halo

![Halo](../toolkit/faces/shots/halo.png)

- **Module:** `toolkit/faces/halo.py` (`python3 toolkit/build_face.py halo`)
- **Type:** Digital
- **What moves:** A comet ring sweeps with the seconds around a serif time; a hairline inner arc fills with the minutes.
- **Customisation:** None

## Dune

![Dune](../toolkit/faces/shots/dune.png)

- **Module:** `toolkit/faces/dune.py` (`python3 toolkit/build_face.py dune`)
- **Type:** Analog
- **What moves:** Dusk over layered sand ridges with a low sun, smooth rim-lit ridges and slender ivory hands.
- **Customisation:** None

## Dune Digital

![Dune Digital](../toolkit/faces/shots/dune_digital.png)

- **Module:** `toolkit/faces/dune_digital.py` (`python3 toolkit/build_face.py dune_digital`)
- **Type:** Digital
- **What moves:** The same dusk told in numbers. The time stands in the sky and fades into the sunset at the horizon.
- **Customisation:** Two swappable dials on the sand (steps and heart rate by default)

## Trio

![Trio](../toolkit/faces/shots/trio.png)

- **Module:** `toolkit/faces/trio.py` (`python3 toolkit/build_face.py trio`)
- **Type:** Digital
- **What moves:** A bold digital time over three dials you choose. Ranged data eases round its ring; a single bead circles the rim with the seconds.
- **Customisation:** Three swappable dials; four colour themes (Citrus, Lagoon, Rose, Volt)

## Lumen

![Lumen](../toolkit/faces/shots/lumen.png)

- **Module:** `toolkit/faces/lumen.py` (`python3 toolkit/build_face.py lumen`)
- **Type:** Dress analog
- **What moves:** Sunburst dial lit from the upper left, faceted silver batons, date window at six.
- **Customisation:** Two swappable sub-dials (battery and steps by default); four dial colours (Midnight, Forest, Bordeaux, Graphite)

## Chrono

![Chrono](../toolkit/faces/shots/chrono.png)

- **Module:** `toolkit/faces/chrono.py` (`python3 toolkit/build_face.py chrono`)
- **Type:** Chronograph
- **What moves:** Matte dial with a tachymeter bezel, tri-compax layout, lume-filled sword hands and an accent seconds hand.
- **Customisation:** Three swappable sub-dials (battery, steps, heart rate by default); four accents (Racing, Gulf, Taxi, Lime)

## Aurora

![Aurora](../toolkit/faces/shots/aurora.png)

- **Module:** `toolkit/faces/aurora.py` (`python3 toolkit/build_face.py aurora`)
- **Type:** Digital
- **What moves:** Three translucent aurora curtains over a mountain skyline drift at different speeds as you tilt your wrist (parallax). A large thin time floats in the sky.
- **Customisation:** None (tilt-reactive)

## Eclipse

![Eclipse](../toolkit/faces/shots/eclipse.png)

- **Module:** `toolkit/faces/eclipse.py` (`python3 toolkit/build_face.py eclipse`)
- **Type:** Hybrid
- **What moves:** A black moon covers the sun; a pearly corona streams around it. The minute is a diamond-ring flare that travels round the moon's edge, the hour a long warm streamer.
- **Customisation:** None

## Radar

![Radar](../toolkit/faces/shots/radar.png)

- **Module:** `toolkit/faces/radar.py` (`python3 toolkit/build_face.py radar`)
- **Type:** Hybrid
- **What moves:** A phosphor sweep with afterglow turns once a minute (60 fps glide). Hour and minute are blips on the range rings; a small readout sits low on the glass.
- **Customisation:** None

## Bloom

![Bloom](../toolkit/faces/shots/bloom.png)

- **Module:** `toolkit/faces/bloom.py` (`python3 toolkit/build_face.py bloom`)
- **Type:** Digital
- **What moves:** Twelve petals open through the hours: petal n is lit once the hour reaches n, and the current hour's petal carries a halo. A hairline minute ring traces the rim.
- **Customisation:** None

## Stack

![Stack](../toolkit/faces/shots/stack.png)

- **Module:** `toolkit/faces/stack.py` (`python3 toolkit/build_face.py stack`)
- **Type:** Typographic
- **What moves:** A giant outlined hour behind solid minutes offset to the lower right, with day and battery in a column at top right.
- **Customisation:** Four palettes (Ember, Glacier, Lime, Mono)
