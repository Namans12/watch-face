# The faces

Eighty-three live Watch Face Format faces, sorted by category in [`collection/`](../collection/README.md). Each is its own app (`com.titanpreview.face.<name>`), so all of them stay installed side by side.
Screenshots in category A are real captures from a Galaxy Watch (438 px round screen); the rest are computer previews. Mac-side approximations from `mock_face.py` sit next to them in
[`toolkit/faces/shots/`](../toolkit/faces/shots/) as `<name>.mock.png` (active) and `<name>.aod.mock.png` (always-on).

All faces show live time and, where relevant, date, battery, steps or heart rate. Implementation details and runtime quirks are in [WFF-NOTES.md](WFF-NOTES.md).

| Face | Type | Customisation |
|---|---|---|
| [Cascade](#cascade) | Analog | None |
| [Orbit](#orbit) | Hybrid | None |
| [Pulse](#pulse) | Widgets | None |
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
| [Rose Window](#rose-window) | Analog | None |
| [Rose Window Digital](#rose-window-digital) | Digital | None |
| [Sentinel](#sentinel) | Digital | None |
| [Sentinel Chrono](#sentinel-chrono) | Analog | None |
| [Ranger](#ranger) | Analog | None |
| [Emerald](#emerald) | Analog | Three dials (Emerald, Navy, Graphite) |
| [Scarlet](#scarlet) | Analog | None |
| [Void](#void) | Analog | Two finishes (Amber, Steel) |
| [Salon](#salon) | Analog | Three dials (Midnight, Ivory, Slate) |
| [Guilloché](#guilloché) | Analog | Three dials (Silver, Salmon, Slate blue) |
| [Petite Seconde](#petite-seconde) | Analog | Three dials (Opaline, Charcoal, Navy) |
| [Moonphase](#moonphase) | Analog | Three dials (Midnight, Aventurine, Graphite) |
| [Tapisserie](#tapisserie) | Analog | Three dials (Blue, Grey, Green) |
| [Tourbillon](#tourbillon) | Analog | Three dials (Onyx, Silver, Midnight) |
| [Skeleton](#skeleton) | Analog | None |
| [Wanderer](#wanderer) | Analog | None |
| [Onyx](#onyx) | Analog | None |
| [Malachite](#malachite) | Analog | Three stones (Malachite, Lapis, Tiger's Eye) |
| [Meteorite](#meteorite) | Analog | Three dials (Steel, Graphite, Bronze) |
| [Koi](#koi) | Analog | Three waters (Jade pond, Indigo, Ink) |
| [Botanic](#botanic) | Analog | Three grounds (Midnight fern, Indigo night, Plum dusk) |
| [Terrazzo](#terrazzo) | Analog | Three stones (Clay, Sage, Night) |
| [Papercut](#papercut) | Digital | None |
| [Cassette](#cassette) | Digital | Three colours (Sunset, Mint, Smoke) |
| [Regent](#regent) | Analog | Three dials (Slate, Silver, Navy) |
| [Pilot](#pilot) | Analog | Three dials (Night, Field, Sand) |
| [Walnut](#walnut) | Analog | Two woods (Walnut, Ebony) |
| [Splitflap](#splitflap) | Digital | Three finishes (Black, Graphite, Bone) |
| [Perpetual](#perpetual) | Analog | Three dials (Salmon, Ivory, Midnight) |
| [Maison](#maison) | Analog | Three enamels (Burgundy, Emerald, Sapphire) |
| [Kintsugi](#kintsugi) | Analog | Three glazes (Ink blue, Celadon, Bone white) |
| [Zen Garden](#zen-garden) | Analog | Three lights (Day, Dusk, Moonlight) |
| [Astrolabe](#astrolabe) | Analog | Three metals (Brass, Silver, Verdigris) |
| [Damascus](#damascus) | Analog | Three steels (Steel and bronze, Black and gold, Heat blue) |
| [Plume](#plume) | Analog | None |
| [Roadster](#roadster) | Analog | Three dials (Black, Cream, British green) |
| [Vinyl](#vinyl) | Analog | Three labels (Tangerine, Cobalt, Cream) |
| [Bauhaus](#bauhaus) | Analog | Three palettes (Primary, Night, Sage) |
| [Rampart](#rampart) | Digital | Four finishes (Black, Stealth, Safety orange, Sand) |
| [Pixel Quest](#pixel-quest) | Digital | None |
| [Skyline](#skyline) | Digital | None |
| [Letterpress](#letterpress) | Digital | Three inks (Vermilion, Prussian blue, Black) |
| [Knit](#knit) | Digital | Three yarns (Cranberry, Forest, Oatmeal) |
| [Blueprint](#blueprint) | Digital | Three papers (Blueprint, Whiteprint, Graphite) |
| [Deco](#deco) | Analog | Three dials (Black lacquer, Emerald lacquer, Ivory) |
| [Cloisonné](#cloisonné) | Analog | Three enamels (Lapis, Jade, Dusk) |
| [Saddle](#saddle) | Analog | Three leathers (Cognac, Black, Racing green) |
| [Mariner](#mariner) | Analog | Three cards (Parchment, Night, Sea green) |
| [Ammonite](#ammonite) | Analog | Three stones (Amber, Opal, Slate) |
| [Sundial](#sundial) | Analog | Three materials (Limestone, Bronze, Slate) |
| [Roulette](#roulette) | Analog | Three finishes (Mahogany, Ebony, Royal blue) |
| [Citrus](#citrus) | Analog | Four fruits (Orange, Lime, Grapefruit, Lemon) |
| [Origami](#origami) | Analog | Three papers (Snow, Indigo, Sakura) |
| [Chalet](#chalet) | Analog | Three woods (Walnut, Honey, Painted green) |
| [Quartz](#quartz) | Digital | Three metals (Gold, Steel, Black gold) |
| [Neon](#neon) | Digital | Three signs (Pink and blue, Amber, Green) |
| [Chalkboard](#chalkboard) | Digital | Three boards (Slate, Green board, Navy) |
| [Metro](#metro) | Digital | Three mosaics (Cobalt, Oxblood, Bottle green) |
| [Boarding](#boarding) | Digital | Three passes (Sky, Coral, Night) |
| [Snow Globe](#snow-globe) | Digital | None |
| [Abyss](#abyss) | Digital | Three waters (Blue, Violet, Emerald) |
| [Telemetry](#telemetry) | Digital | Four palettes (Cyan and amber, Green and lime, Ice and red, Violet and coral) |
| [Filigree](#filigree) | Analog | Three finishes (Bronze and mint, Steel and ice, Rose gold and amber) |
| [Gyre](#gyre) | Analog | Four finishes (Petrol and steel, Burnt copper, Graphite and green, Violet titanium) |
| [Crucible](#crucible) | Analog | Four finishes (Teal ember, Graphite verdant, Bone violet, Cobalt rose) |
| [Carapace](#carapace) | Analog | Three glows (Amber, Ice, Signal green) |
| [Ridgeline](#ridgeline) | Analog | Four glows (Warm white, Rescue orange, Glacier blue, Aurora green) |
| [Fulgur](#fulgur) | Analog | Four enamels (Indigo storm, Black opal, Burgundy rose, Ink and ice) |
| [Bulwark](#bulwark) | Digital | Four displays (Amber, Ice, Red night, Signal green) |
| [Dodeca](#dodeca) | Digital | Four displays (Red, Amber, Ice blue, Lime) |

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

## Pulse

![Pulse](../toolkit/faces/shots/pulse.png)

- **Module:** `toolkit/faces/pulse.py` (`python3 toolkit/build_face.py pulse`)
- **Type:** Widgets
- **What moves:** Three gradient gauges for steps, battery and heart rate wrap a crisp digital time. Every arc is live, every value has an icon.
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

## Rose Window

![Rose Window](../collection/B-from-designs/B01-rosewindow.png)

- **Module:** `toolkit/faces/rosewindow.py` (`python3 toolkit/build_face.py rosewindow`)
- **Collection:** B01, Built from supplied designs
- **Type:** Analog
- **What moves:** A gothic stained-glass dial with openwork gold hands. Twelve light segments round the rim show battery.
- **Customisation:** None

## Rose Window Digital

![Rose Window Digital](../collection/B-from-designs/B02-rosewindow_digital.png)

- **Module:** `toolkit/faces/rosewindow_digital.py` (`python3 toolkit/build_face.py rosewindow_digital`)
- **Collection:** B02, Built from supplied designs
- **Type:** Digital
- **What moves:** The same stained glass with engraved antique-gold numerals, full date, battery and heart rate.
- **Customisation:** None

## Sentinel

![Sentinel](../collection/B-from-designs/B03-sentinel.png)

- **Module:** `toolkit/faces/sentinel.py` (`python3 toolkit/build_face.py sentinel`)
- **Collection:** B03, Built from supplied designs
- **Type:** Digital
- **What moves:** Riveted steel and green plate with chrome digits. Battery, steps and heart rate each have a glowing gauge.
- **Customisation:** None

## Sentinel Chrono

![Sentinel Chrono](../collection/B-from-designs/B04-sentinel_chrono.png)

- **Module:** `toolkit/faces/sentinel_chrono.py` (`python3 toolkit/build_face.py sentinel_chrono`)
- **Collection:** B04, Built from supplied designs
- **Type:** Analog
- **What moves:** Weathered steel over green canvas. Three sub-dials show live battery, heart rate and steps.
- **Customisation:** None

## Ranger

![Ranger](../collection/B-from-designs/B05-ranger.png)

- **Module:** `toolkit/faces/ranger.py` (`python3 toolkit/build_face.py ranger`)
- **Collection:** B05, Built from supplied designs
- **Type:** Analog
- **What moves:** Gunmetal field watch on green canvas, with a rune-engraved centre, date and a small-seconds dial.
- **Customisation:** None

## Emerald

![Emerald](../collection/B-from-designs/B06-emerald.png)

- **Module:** `toolkit/faces/emerald.py` (`python3 toolkit/build_face.py emerald`)
- **Collection:** B06, Built from supplied designs
- **Type:** Analog
- **What moves:** Sunburst dress dial with a raised cluster at 12, date, and an E to F gauge at 6 that shows battery.
- **Customisation:** Three dials (Emerald, Navy, Graphite)

## Scarlet

![Scarlet](../collection/B-from-designs/B07-scarlet.png)

- **Module:** `toolkit/faces/scarlet.py` (`python3 toolkit/build_face.py scarlet`)
- **Collection:** B07, Built from supplied designs
- **Type:** Analog
- **What moves:** Red and champagne-gold chronograph. The sub-dials show live battery, heart rate and steps.
- **Customisation:** None

## Void

![Void](../collection/B-from-designs/B08-void.png)

- **Module:** `toolkit/faces/void.py` (`python3 toolkit/build_face.py void`)
- **Collection:** B08, Built from supplied designs
- **Type:** Analog
- **What moves:** A matte black disc, one hairline ring and two flat hands.
- **Customisation:** Two finishes (Amber, Steel)

## Salon

![Salon](../collection/C-classics/C01-salon.png)

- **Module:** `toolkit/faces/salon.py` (`python3 toolkit/build_face.py salon`)
- **Collection:** C01, Dress, sport and material studies
- **Type:** Analog
- **What moves:** Radial-brushed dress dial, slim batons, dauphine hands and a recessed date.
- **Customisation:** Three dials (Midnight, Ivory, Slate)

## Guilloché

![Guilloché](../collection/C-classics/C02-guilloche.png)

- **Module:** `toolkit/faces/guilloche.py` (`python3 toolkit/build_face.py guilloche`)
- **Collection:** C02, Dress, sport and material studies
- **Type:** Analog
- **What moves:** Engine-turned centre, printed Roman numerals and blued Breguet-style hands.
- **Customisation:** Three dials (Silver, Salmon, Slate blue)

## Petite Seconde

![Petite Seconde](../collection/C-classics/C04-petite.png)

- **Module:** `toolkit/faces/petite.py` (`python3 toolkit/build_face.py petite`)
- **Collection:** C04, Dress, sport and material studies
- **Type:** Analog
- **What moves:** Two slim rose-gold hands and a small-seconds dial on matte opaline.
- **Customisation:** Three dials (Opaline, Charcoal, Navy)

## Moonphase

![Moonphase](../collection/C-classics/C05-moonphase.png)

- **Module:** `toolkit/faces/moonphase.py` (`python3 toolkit/build_face.py moonphase`)
- **Collection:** C05, Dress, sport and material studies
- **Type:** Analog
- **What moves:** Starry night dial with a lit moon in an aperture at 6 that follows the lunar phase, plus date.
- **Customisation:** Three dials (Midnight, Aventurine, Graphite)

## Tapisserie

![Tapisserie](../collection/C-classics/C07-tapisserie.png)

- **Module:** `toolkit/faces/tapisserie.py` (`python3 toolkit/build_face.py tapisserie`)
- **Collection:** C07, Dress, sport and material studies
- **Type:** Analog
- **What moves:** Raised square-grid dial with lumed batons and date.
- **Customisation:** Three dials (Blue, Grey, Green)

## Tourbillon

![Tourbillon](../collection/C-classics/C08-tourbillon.png)

- **Module:** `toolkit/faces/tourbillon.py` (`python3 toolkit/build_face.py tourbillon`)
- **Collection:** C08, Dress, sport and material studies
- **Type:** Analog
- **What moves:** An open aperture at 6 shows a cage turning once a minute with a counter-spinning balance.
- **Customisation:** Three dials (Onyx, Silver, Midnight)

## Skeleton

![Skeleton](../collection/C-classics/C09-skeleton.png)

- **Module:** `toolkit/faces/skeleton.py` (`python3 toolkit/build_face.py skeleton`)
- **Collection:** C09, Dress, sport and material studies
- **Type:** Analog
- **What moves:** Openworked bridges, jewels and gears that turn at their own speeds.
- **Customisation:** None

## Wanderer

![Wanderer](../collection/C-classics/C10-wanderer.png)

- **Module:** `toolkit/faces/wanderer.py` (`python3 toolkit/build_face.py wanderer`)
- **Collection:** C10, Dress, sport and material studies
- **Type:** Analog
- **What moves:** Wandering hours: the current hour numeral travels along a 0 to 60 minute arc.
- **Customisation:** None

## Onyx

![Onyx](../collection/C-classics/C14-onyx.png)

- **Module:** `toolkit/faces/onyx.py` (`python3 toolkit/build_face.py onyx`)
- **Collection:** C14, Dress, sport and material studies
- **Type:** Analog
- **What moves:** Polished black stone with a window reflection, gold leaf hands and a small gold date.
- **Customisation:** None

## Malachite

![Malachite](../collection/C-classics/C15-malachite.png)

- **Module:** `toolkit/faces/malachite.py` (`python3 toolkit/build_face.py malachite`)
- **Collection:** C15, Dress, sport and material studies
- **Type:** Analog
- **What moves:** Banded stone dial in a gold ring.
- **Customisation:** Three stones (Malachite, Lapis, Tiger's Eye)

## Meteorite

![Meteorite](../collection/C-classics/C16-meteorite.png)

- **Module:** `toolkit/faces/meteorite.py` (`python3 toolkit/build_face.py meteorite`)
- **Collection:** C16, Dress, sport and material studies
- **Type:** Analog
- **What moves:** Etched crystalline metal dial with polished hands.
- **Customisation:** Three dials (Steel, Graphite, Bronze)

## Koi

![Koi](../collection/D-aesthetic/D01-koi.png)

- **Module:** `toolkit/faces/koi.py` (`python3 toolkit/build_face.py koi`)
- **Collection:** D01, Aesthetic
- **Type:** Analog
- **What moves:** A night pond with lily pads at the hours. The orange koi is the hour, the gold koi the minute, and a firefly circles with the seconds.
- **Customisation:** Three waters (Jade pond, Indigo, Ink)

## Botanic

![Botanic](../collection/D-aesthetic/D02-botanic.png)

- **Module:** `toolkit/faces/botanic.py` (`python3 toolkit/build_face.py botanic`)
- **Collection:** D02, Aesthetic
- **Type:** Analog
- **What moves:** A wreath of pressed ferns and blossoms, brass leaf hands, and a bead of dew that circles once a minute.
- **Customisation:** Three grounds (Midnight fern, Indigo night, Plum dusk)

## Terrazzo

![Terrazzo](../collection/D-aesthetic/D03-terrazzo.png)

- **Module:** `toolkit/faces/terrazzo.py` (`python3 toolkit/build_face.py terrazzo`)
- **Collection:** D03, Aesthetic
- **Type:** Analog
- **What moves:** Honed stone chips, chunky matte hands, and a brass pip that rides the inlaid ring with the seconds.
- **Customisation:** Three stones (Clay, Sage, Night)

## Papercut

![Papercut](../collection/D-aesthetic/D05-papercut.png)

- **Module:** `toolkit/faces/papercut.py` (`python3 toolkit/build_face.py papercut`)
- **Collection:** D05, Aesthetic
- **Type:** Digital
- **What moves:** A layered paper valley that changes through dawn, day, dusk and night while a paper sun or moon crosses the sky.
- **Customisation:** None

## Cassette

![Cassette](../collection/D-aesthetic/D06-cassette.png)

- **Module:** `toolkit/faces/cassette.py` (`python3 toolkit/build_face.py cassette`)
- **Collection:** D06, Aesthetic
- **Type:** Digital
- **What moves:** Both reels turn once a minute, and the tape moves from left to right as the battery drains.
- **Customisation:** Three colours (Sunset, Mint, Smoke)

## Regent

![Regent](../collection/E-classy/E01-regent.png)

- **Module:** `toolkit/faces/regent.py` (`python3 toolkit/build_face.py regent`)
- **Collection:** E01, Classy
- **Type:** Analog
- **What moves:** Two-tone brushed sector dial with a recessed centre and small seconds.
- **Customisation:** Three dials (Slate, Silver, Navy)

## Pilot

![Pilot](../collection/E-classy/E02-pilot.png)

- **Module:** `toolkit/faces/pilot.py` (`python3 toolkit/build_face.py pilot`)
- **Collection:** E02, Classy
- **Type:** Analog
- **What moves:** Matte instrument dial with raised cream numerals, sword hands and date.
- **Customisation:** Three dials (Night, Field, Sand)

## Walnut

![Walnut](../collection/E-classy/E03-walnut.png)

- **Module:** `toolkit/faces/walnut.py` (`python3 toolkit/build_face.py walnut`)
- **Collection:** E03, Classy
- **Type:** Analog
- **What moves:** Lacquered walnut burl with rose-gold batons, dauphine hands and a framed date.
- **Customisation:** Two woods (Walnut, Ebony)

## Splitflap

![Splitflap](../collection/E-classy/E04-splitflap.png)

- **Module:** `toolkit/faces/splitflap.py` (`python3 toolkit/build_face.py splitflap`)
- **Collection:** E04, Classy
- **Type:** Digital
- **What moves:** Four mechanical flaps in a machined case; a fold shadow passes over the minutes as they change.
- **Customisation:** Three finishes (Black, Graphite, Bone)

## Perpetual

![Perpetual](../collection/F-atelier/F01-perpetual.png)

- **Module:** `toolkit/faces/perpetual.py` (`python3 toolkit/build_face.py perpetual`)
- **Collection:** F01, Atelier (analog)
- **Type:** Analog
- **What moves:** A calendar dress watch: day at 9, month at 3, and the date under a real moon phase at 6, with a fine central seconds hand.
- **Customisation:** Three dials (Salmon, Ivory, Midnight)

## Maison

![Maison](../collection/F-atelier/F02-maison.png)

- **Module:** `toolkit/faces/maison.py` (`python3 toolkit/build_face.py maison`)
- **Collection:** F02, Atelier (analog)
- **Type:** Analog
- **What moves:** Translucent enamel over engraved waves, ringed by sixty baguette-cut stones. A glint crosses one stone each second.
- **Customisation:** Three enamels (Burgundy, Emerald, Sapphire)

## Kintsugi

![Kintsugi](../collection/F-atelier/F03-kintsugi.png)

- **Module:** `toolkit/faces/kintsugi.py` (`python3 toolkit/build_face.py kintsugi`)
- **Collection:** F03, Atelier (analog)
- **Type:** Analog
- **What moves:** A glazed dial mended with raised gold seams. A glint slides slowly along the gold; there is no seconds hand.
- **Customisation:** Three glazes (Ink blue, Celadon, Bone white)

## Zen Garden

![Zen Garden](../collection/F-atelier/F04-zen.png)

- **Module:** `toolkit/faces/zen.py` (`python3 toolkit/build_face.py zen`)
- **Collection:** F04, Atelier (analog)
- **Type:** Analog
- **What moves:** Raked sand, stones and moss with pebble hour marks and a date tile. A maple leaf circles the rim once a minute.
- **Customisation:** Three lights (Day, Dusk, Moonlight)

## Astrolabe

![Astrolabe](../collection/F-atelier/F05-astrolabe.png)

- **Module:** `toolkit/faces/astrolabe.py` (`python3 toolkit/build_face.py astrolabe`)
- **Collection:** F05, Atelier (analog)
- **Type:** Analog
- **What moves:** An engraved plate under a pierced star map that turns once per sidereal day, with blued hands.
- **Customisation:** Three metals (Brass, Silver, Verdigris)

## Damascus

![Damascus](../collection/F-atelier/F06-damascus.png)

- **Module:** `toolkit/faces/damascus.py` (`python3 toolkit/build_face.py damascus`)
- **Collection:** F06, Atelier (analog)
- **Type:** Analog
- **What moves:** Etched folded-steel dial with bronze markers, sword hands, a framed date and a slow sheen.
- **Customisation:** Three steels (Steel and bronze, Black and gold, Heat blue)

## Plume

![Plume](../collection/F-atelier/F07-plume.png)

- **Module:** `toolkit/faces/plume.py` (`python3 toolkit/build_face.py plume`)
- **Collection:** F07, Atelier (analog)
- **Type:** Analog
- **What moves:** Peacock feathers under slim gold hands. The colours shift between green-gold and blue-violet as the wrist tilts.
- **Customisation:** None

## Roadster

![Roadster](../collection/F-atelier/F08-roadster.png)

- **Module:** `toolkit/faces/roadster.py` (`python3 toolkit/build_face.py roadster`)
- **Collection:** F08, Atelier (analog)
- **Type:** Analog
- **What moves:** A 1960s car instrument in a chrome bezel. The fuel gauge shows battery, the second gauge steps (0 to 10,000), and the date sits on odometer drums.
- **Customisation:** Three dials (Black, Cream, British green)

## Vinyl

![Vinyl](../collection/F-atelier/F09-vinyl.png)

- **Module:** `toolkit/faces/vinyl.py` (`python3 toolkit/build_face.py vinyl`)
- **Collection:** F09, Atelier (analog)
- **Type:** Analog
- **What moves:** The record label turns once a minute, and the tonearm moves inwards as the battery drains.
- **Customisation:** Three labels (Tangerine, Cobalt, Cream)

## Bauhaus

![Bauhaus](../collection/F-atelier/F10-bauhaus.png)

- **Module:** `toolkit/faces/bauhaus.py` (`python3 toolkit/build_face.py bauhaus`)
- **Collection:** F10, Atelier (analog)
- **Type:** Analog
- **What moves:** Plain card shapes at the quarters, with the date in the circle. A red disc rides the centre plate with the seconds.
- **Customisation:** Three palettes (Primary, Night, Sage)

## Rampart

![Rampart](../collection/G-studio/G01-rampart.png)

- **Module:** `toolkit/faces/rampart.py` (`python3 toolkit/build_face.py rampart`)
- **Collection:** G01, Studio (digital)
- **Type:** Digital
- **What moves:** A rugged resin case around a segmented LCD: time, live seconds, day and date, battery, steps and heart rate, with a 60-segment seconds row.
- **Customisation:** Four finishes (Black, Stealth, Safety orange, Sand)

## Pixel Quest

![Pixel Quest](../collection/G-studio/G03-pixel.png)

- **Module:** `toolkit/faces/pixel.py` (`python3 toolkit/build_face.py pixel`)
- **Collection:** G03, Studio (digital)
- **Type:** Digital
- **What moves:** A pixel-art camp below a castle that changes from dawn to night. Hearts show battery, coins show steps, and the fire flickers.
- **Customisation:** None

## Skyline

![Skyline](../collection/G-studio/G04-skyline.png)

- **Module:** `toolkit/faces/skyline.py` (`python3 toolkit/build_face.py skyline`)
- **Collection:** G04, Studio (digital)
- **Type:** Digital
- **What moves:** The time is lit windows on two riverside towers, with date and battery on rooftop signs. A ferry crosses once a minute and the sky follows the hour.
- **Customisation:** None

## Letterpress

![Letterpress](../collection/G-studio/G05-letterpress.png)

- **Module:** `toolkit/faces/letterpress.py` (`python3 toolkit/build_face.py letterpress`)
- **Collection:** G05, Studio (digital)
- **Type:** Digital
- **What moves:** Inked wooden type blocks in a printer's frame. A slide on the brass rule marks the seconds, and ten ornaments show battery.
- **Customisation:** Three inks (Vermilion, Prussian blue, Black)

## Knit

![Knit](../collection/G-studio/G09-knit.png)

- **Module:** `toolkit/faces/knit.py` (`python3 toolkit/build_face.py knit`)
- **Collection:** G09, Studio (digital)
- **Type:** Digital
- **What moves:** The time knitted into a Nordic jumper. A gold stitch steps along the row each second, and ten stitches show battery.
- **Customisation:** Three yarns (Cranberry, Forest, Oatmeal)

## Blueprint

![Blueprint](../collection/G-studio/G10-blueprint.png)

- **Module:** `toolkit/faces/blueprint.py` (`python3 toolkit/build_face.py blueprint`)
- **Collection:** G10, Studio (digital)
- **Type:** Digital
- **What moves:** The time as an engineer's drawing, with date, battery, steps and heart rate as annotations. A compass arc sweeps the seconds.
- **Customisation:** Three papers (Blueprint, Whiteprint, Graphite)

## Deco

![Deco](../collection/H-cabinet/H01-deco.png)

- **Module:** `toolkit/faces/deco.py` (`python3 toolkit/build_face.py deco`)
- **Collection:** H01, Cabinet (analog)
- **Type:** Analog
- **What moves:** Black lacquer inlaid with stepped gold sunbursts, hand-drawn numerals at the quarters, a fluted bezel, openwork hands and a framed date.
- **Customisation:** Three dials (Black lacquer, Emerald lacquer, Ivory)

## Cloisonné

![Cloisonné](../collection/H-cabinet/H02-cloisonne.png)

- **Module:** `toolkit/faces/cloisonne.py` (`python3 toolkit/build_face.py cloisonne`)
- **Collection:** H02, Cabinet (analog)
- **Type:** Analog
- **What moves:** A crane over patterned waves in enamel cells with raised gold wires, under navy lacquer hands with gold rims. The crane slowly rises and settles; there is no seconds hand.
- **Customisation:** Three enamels (Lapis, Jade, Dusk)

## Saddle

![Saddle](../collection/H-cabinet/H03-saddle.png)

- **Module:** `toolkit/faces/saddle.py` (`python3 toolkit/build_face.py saddle`)
- **Collection:** H03, Cabinet (analog)
- **Type:** Analog
- **What moves:** Fine-grain leather with contrast stitching, pressed numerals, brass rivets and a framed date. The seconds hand is a saddler's needle.
- **Customisation:** Three leathers (Cognac, Black, Racing green)

## Mariner

![Mariner](../collection/H-cabinet/H04-mariner.png)

- **Module:** `toolkit/faces/mariner.py` (`python3 toolkit/build_face.py mariner`)
- **Collection:** H04, Cabinet (analog)
- **Type:** Analog
- **What moves:** A brass ship's compass with a paper card that sways gently and leans with the wrist. The card is decorative and does not point north.
- **Customisation:** Three cards (Parchment, Night, Sea green)

## Ammonite

![Ammonite](../collection/H-cabinet/H05-ammonite.png)

- **Module:** `toolkit/faces/ammonite.py` (`python3 toolkit/build_face.py ammonite`)
- **Collection:** H05, Cabinet (analog)
- **Type:** Analog
- **What moves:** A cut and polished fossil spiral set in slate, with a shimmer that shifts slowly and with the wrist.
- **Customisation:** Three stones (Amber, Opal, Slate)

## Sundial

![Sundial](../collection/H-cabinet/H06-sundial.png)

- **Module:** `toolkit/faces/sundial.py` (`python3 toolkit/build_face.py sundial`)
- **Collection:** H06, Cabinet (analog)
- **Type:** Analog
- **What moves:** A carved stone dial where the hour hand is the gnomon's shadow and the minute hand a bronze pointer. A sun bead circles the rim with the seconds.
- **Customisation:** Three materials (Limestone, Bronze, Slate)

## Roulette

![Roulette](../collection/H-cabinet/H07-roulette.png)

- **Module:** `toolkit/faces/roulette.py` (`python3 toolkit/build_face.py roulette`)
- **Collection:** H07, Cabinet (analog)
- **Type:** Analog
- **What moves:** A lacquered wheel with 60 pockets, one per minute, and chrome diamonds at the hours. The ivory ball runs round once a minute; the date sits below the turret.
- **Customisation:** Three finishes (Mahogany, Ebony, Royal blue)

## Citrus

![Citrus](../collection/H-cabinet/H08-citrus.png)

- **Module:** `toolkit/faces/citrus.py` (`python3 toolkit/build_face.py citrus`)
- **Collection:** H08, Cabinet (analog)
- **Type:** Analog
- **What moves:** A fresh-cut slice whose twelve segment walls mark the hours, with leaf hands and a small date. A pip circles with the seconds.
- **Customisation:** Four fruits (Orange, Lime, Grapefruit, Lemon)

## Origami

![Origami](../collection/H-cabinet/H09-origami.png)

- **Module:** `toolkit/faces/origami.py` (`python3 toolkit/build_face.py origami`)
- **Collection:** H09, Cabinet (analog)
- **Type:** Analog
- **What moves:** A folded-paper dial with creased paper hands and a date tag. A paper crane flies round the rim once a minute.
- **Customisation:** Three papers (Snow, Indigo, Sakura)

## Chalet

![Chalet](../collection/H-cabinet/H10-chalet.png)

- **Module:** `toolkit/faces/chalet.py` (`python3 toolkit/build_face.py chalet`)
- **Collection:** H10, Cabinet (analog)
- **Type:** Analog
- **What moves:** A carved cuckoo clock with a swinging leaf pendulum. The door opens and the bird comes out for the first minute of every hour.
- **Customisation:** Three woods (Walnut, Honey, Painted green)

## Quartz

![Quartz](../collection/J-signals/J01-quartz.png)

- **Module:** `toolkit/faces/quartz.py` (`python3 toolkit/build_face.py quartz`)
- **Collection:** J01, Signals (digital)
- **Type:** Digital
- **What moves:** An early-1980s metal digital with slim slanted segments: time, seconds, day, date and battery. Glints on the bezel turn with the wrist.
- **Customisation:** Three metals (Gold, Steel, Black gold)

## Neon

![Neon](../collection/J-signals/J04-neon.png)

- **Module:** `toolkit/faces/neon.py` (`python3 toolkit/build_face.py neon`)
- **Collection:** J04, Signals (digital)
- **Type:** Digital
- **What moves:** Bent glass tubes on a painted brick wall, with date and a five-tube battery sign. The glow breathes slowly.
- **Customisation:** Three signs (Pink and blue, Amber, Green)

## Chalkboard

![Chalkboard](../collection/J-signals/J05-chalkboard.png)

- **Module:** `toolkit/faces/chalkboard.py` (`python3 toolkit/build_face.py chalkboard`)
- **Collection:** J05, Signals (digital)
- **Type:** Digital
- **What moves:** A cafe menu board with the time in chalk and date, battery and steps written as menu lines. A chalk stub circles with the seconds and the cup steams.
- **Customisation:** Three boards (Slate, Green board, Navy)

## Metro

![Metro](../collection/J-signals/J06-metro.png)

- **Module:** `toolkit/faces/metro.py` (`python3 toolkit/build_face.py metro`)
- **Collection:** J06, Signals (digital)
- **Type:** Digital
- **What moves:** The time in glass mosaic on a tiled station wall, with date and battery on enamel plaques. One lit tile circles the border each minute.
- **Customisation:** Three mosaics (Cobalt, Oxblood, Bottle green)

## Boarding

![Boarding](../collection/J-signals/J07-boarding.png)

- **Module:** `toolkit/faces/boarding.py` (`python3 toolkit/build_face.py boarding`)
- **Collection:** J07, Signals (digital)
- **Type:** Digital
- **What moves:** The time printed on a boarding pass, with day, date, seconds, battery and steps as its fields. A small plane flies the dotted route once a minute.
- **Customisation:** Three passes (Sky, Coral, Night)

## Snow Globe

![Snow Globe](../collection/J-signals/J08-snowglobe.png)

- **Module:** `toolkit/faces/snowglobe.py` (`python3 toolkit/build_face.py snowglobe`)
- **Collection:** J08, Signals (digital)
- **Type:** Digital
- **What moves:** Snow-capped numerals over a village under glass, with date and battery on the brass base. Snow falls slowly, and the sky and windows change from day to dusk to night.
- **Customisation:** None

## Abyss

![Abyss](../collection/J-signals/J10-abyss.png)

- **Module:** `toolkit/faces/abyss.py` (`python3 toolkit/build_face.py abyss`)
- **Collection:** J10, Signals (digital)
- **Type:** Digital
- **What moves:** Glowing glass digits among drifting jellyfish, with date and a battery gauge down the left edge.
- **Customisation:** Three waters (Blue, Violet, Emerald)

## Telemetry

![Telemetry](../collection/K-workshop/K01-telemetry.png)

- **Module:** `toolkit/faces/telemetry.py` (`python3 toolkit/build_face.py telemetry`)
- **Collection:** K01, Workshop (machined)
- **Type:** Digital
- **What moves:** A navy instrument display: compass scale, hairline rings and four live rim gauges (battery, step goal, heart rate, steps) around a glowing time and date. A comet circles once a minute and two layers of brackets rock slowly against each other.
- **Customisation:** Four palettes (Cyan and amber, Green and lime, Ice and red, Violet and coral)

## Filigree

![Filigree](../collection/K-workshop/K02-filigree.png)

- **Module:** `toolkit/faces/filigree.py` (`python3 toolkit/build_face.py filigree`)
- **Collection:** K02, Workshop (machined)
- **Type:** Analog
- **What moves:** A bronze dive watch with fine branching wirework between its markers, a coin-edged bezel and a glowing battery arc. The small lights in the wirework breathe slowly. The centre stays empty but for the date.
- **Customisation:** Three finishes (Bronze and mint, Steel and ice, Rose gold and amber)

## Gyre

![Gyre](../collection/K-workshop/K03-gyre.png)

- **Module:** `toolkit/faces/gyre.py` (`python3 toolkit/build_face.py gyre`)
- **Collection:** K03, Workshop (machined)
- **Type:** Analog
- **What moves:** A machined turbine seen head-on. The spiral vanes turn slowly, one pair a minute, under light that stays still, inside an ice-blue battery ring.
- **Customisation:** Four finishes (Petrol and steel, Burnt copper, Graphite and green, Violet titanium)

## Crucible

![Crucible](../collection/K-workshop/K04-crucible.png)

- **Module:** `toolkit/faces/crucible.py` (`python3 toolkit/build_face.py crucible`)
- **Collection:** K04, Workshop (machined)
- **Type:** Analog
- **What moves:** The hatch of a deep-space drive: bolted enamel plates around a porthole with plasma turning behind thick glass. The light slits breathe, and the porthole shifts slightly with wrist tilt.
- **Customisation:** Four finishes (Teal ember, Graphite verdant, Bone violet, Cobalt rose)

## Carapace

![Carapace](../collection/K-workshop/K05-carapace.png)

- **Module:** `toolkit/faces/carapace.py` (`python3 toolkit/build_face.py carapace`)
- **Collection:** K05, Workshop (machined)
- **Type:** Analog
- **What moves:** Black-on-black armour: carbon, woven and blasted plates under a sculpted beetle shell whose satin sheen moves with wrist tilt, with a glowing battery ring.
- **Customisation:** Three glows (Amber, Ice, Signal green)

## Ridgeline

![Ridgeline](../collection/K-workshop/K06-ridgeline.png)

- **Module:** `toolkit/faces/ridgeline.py` (`python3 toolkit/build_face.py ridgeline`)
- **Collection:** K06, Workshop (machined)
- **Type:** Analog
- **What moves:** A worn expedition watch: gunmetal bezel, stitched canvas, a stamped date plate and a forged-iron mountain range. The hands and battery ring move over it.
- **Customisation:** Four glows (Warm white, Rescue orange, Glacier blue, Aurora green)

## Fulgur

![Fulgur](../collection/K-workshop/K08-fulgur.png)

- **Module:** `toolkit/faces/fulgur.py` (`python3 toolkit/build_face.py fulgur`)
- **Collection:** K08, Workshop (machined)
- **Type:** Analog
- **What moves:** A jewelled storm: a branching discharge burns across translucent enamel in a polished rim, and flickers twice every 12 seconds.
- **Customisation:** Four enamels (Indigo storm, Black opal, Burgundy rose, Ink and ice)

## Bulwark

![Bulwark](../collection/K-workshop/K09-bulwark.png)

- **Module:** `toolkit/faces/bulwark.py` (`python3 toolkit/build_face.py bulwark`)
- **Collection:** K09, Workshop (machined)
- **Type:** Digital
- **What moves:** A rugged black resin watch with guard blocks, steel screws and a negative LCD: day, date, time, running seconds, steps and a 24-segment battery ring. The colon blinks every second.
- **Customisation:** Four displays (Amber, Ice, Red night, Signal green)

## Dodeca

![Dodeca](../collection/K-workshop/K10-dodeca.png)

- **Module:** `toolkit/faces/dodeca.py` (`python3 toolkit/build_face.py dodeca`)
- **Collection:** K10, Workshop (machined)
- **Type:** Digital
- **What moves:** A twelve-sided brushed-steel digital watch with day and date, slanted time with running seconds, steps and heart rate. The battery ring pulses at 15% or less.
- **Customisation:** Four displays (Red, Amber, Ice blue, Lime)
