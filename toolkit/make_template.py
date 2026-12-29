#!/usr/bin/env python3
"""Generate the 466x466 master template as a layered SVG.

Open the SVG in Figma (drag in) or Illustrator (File > Open). Lock the
"GUIDES" group, draw inside "ACTIVE" and "AOD", hide guides before export.

Numbers come from a public 466 px design kit and the research notes (docs/contest-playbook.html):
  display circle  R 233  (466 px round, ~326 ppi)
  Zone B ring     R 200-233  decoration only
  data safe       R 190      every number/icon inside this
  safe square     268x268    inset 99 px (largest square inside R190)
  30 deg grid     12 radial lines from centre
  min text 21 px, min icon 25 px
"""
import math
from pathlib import Path

S = 466
C = S / 2          # 233
R_DISPLAY = 233
R_ZONE_A = 200     # inner edge of the decorative ring
R_SAFE = 190
SQ = 268
SQ0 = (S - SQ) / 2  # 68

GUIDE = "#36c5f0"
RING = "#c8963e"
MUTED = "#8a93a3"


def radial_lines():
    out = []
    for i in range(12):
        a = math.radians(i * 30 - 90)
        x2 = C + R_DISPLAY * math.cos(a)
        y2 = C + R_DISPLAY * math.sin(a)
        major = i % 3 == 0
        out.append(
            f'<line x1="{C}" y1="{C}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{GUIDE}" stroke-width="{1 if major else 0.6}" '
            f'stroke-opacity="{0.7 if major else 0.35}"/>'
        )
    return "\n      ".join(out)


def hour_labels():
    out = []
    for i in range(12):
        h = 12 if i == 0 else i
        a = math.radians(i * 30 - 90)
        r = R_ZONE_A - 22
        x = C + r * math.cos(a)
        y = C + r * math.sin(a) + 4
        out.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="11" fill="{GUIDE}" '
            f'fill-opacity=".55" text-anchor="middle">{h}</text>'
        )
    return "\n      ".join(out)


svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"
     width="{S}" height="{S}" viewBox="0 0 {S} {S}" font-family="Inter, Roboto, Helvetica, Arial, sans-serif">
  <title>Watch face master template, 466 round</title>

  <g id="BACKGROUND" inkscape:groupmode="layer" inkscape:label="BACKGROUND">
    <rect width="{S}" height="{S}" fill="#000000"/>
  </g>

  <g id="AOD" inkscape:groupmode="layer" inkscape:label="AOD (export separately, keep lit pixels at or below 15%)" style="display:none"></g>

  <g id="ACTIVE" inkscape:groupmode="layer" inkscape:label="ACTIVE (your design goes here)"></g>

  <g id="HANDS" inkscape:groupmode="layer" inkscape:label="HANDS (one frame each, pointing at 12, pivot at centre)">
    <!-- name hand layers hour / minute / second; export each as its own full 466 PNG -->
  </g>

  <g id="GUIDES" inkscape:groupmode="layer" inkscape:label="GUIDES (lock, hide before export)">
    <g id="zone-b-ring">
      <path fill="{RING}" fill-opacity=".14" fill-rule="evenodd"
            d="M {C - R_DISPLAY} {C} a {R_DISPLAY} {R_DISPLAY} 0 1 0 {2 * R_DISPLAY} 0 a {R_DISPLAY} {R_DISPLAY} 0 1 0 {-2 * R_DISPLAY} 0 Z
               M {C - R_ZONE_A} {C} a {R_ZONE_A} {R_ZONE_A} 0 1 0 {2 * R_ZONE_A} 0 a {R_ZONE_A} {R_ZONE_A} 0 1 0 {-2 * R_ZONE_A} 0 Z"/>
      <path id="ringpath" fill="none" d="M {C - 216} {C} a 216 216 0 1 1 432 0"/>
      <text font-size="10" letter-spacing="2" fill="{RING}" fill-opacity=".8">
        <textPath href="#ringpath" startOffset="50%" text-anchor="middle">ZONE B · DECORATION ONLY · NO TIME OR DATA</textPath>
      </text>
    </g>
    <circle id="display-edge-r233" cx="{C}" cy="{C}" r="{R_DISPLAY - 0.5}" fill="none" stroke="{MUTED}" stroke-width="1"/>
    <circle id="zone-a-edge-r200" cx="{C}" cy="{C}" r="{R_ZONE_A}" fill="none" stroke="{RING}" stroke-width="1"/>
    <circle id="data-safe-r190" cx="{C}" cy="{C}" r="{R_SAFE}" fill="none" stroke="{GUIDE}" stroke-width="1" stroke-dasharray="5 4"/>
    <rect id="safe-square-268" x="{SQ0}" y="{SQ0}" width="{SQ}" height="{SQ}" fill="none" stroke="{MUTED}" stroke-width="1" stroke-dasharray="2 4"/>
    <g id="grid-30deg">
      {radial_lines()}
    </g>
    <g id="hour-positions">
      {hour_labels()}
    </g>
    <g id="centre">
      <circle cx="{C}" cy="{C}" r="3" fill="none" stroke="{GUIDE}"/>
      <line x1="{C - 10}" y1="{C}" x2="{C + 10}" y2="{C}" stroke="{GUIDE}" stroke-width=".8"/>
      <line x1="{C}" y1="{C - 10}" x2="{C}" y2="{C + 10}" stroke="{GUIDE}" stroke-width=".8"/>
    </g>
  </g>

  <g id="SIZE-REFERENCES" inkscape:groupmode="layer" inkscape:label="SIZE REFERENCES (hide when designing)" style="display:none">
    <text x="{C}" y="{C - 40}" font-size="21" fill="#ffffff" text-anchor="middle">12:25 · 21 px minimum text</text>
    <rect x="{C - 12.5}" y="{C + 10}" width="25" height="25" fill="none" stroke="#ffffff" stroke-width="1"/>
    <text x="{C}" y="{C + 56}" font-size="11" fill="{MUTED}" text-anchor="middle">25 px minimum icon</text>
  </g>
</svg>
'''

out = Path(__file__).with_name("titan-466-template.svg")
out.write_text(svg)
print(f"wrote {out}")
