"""Export faces as layered SVG design files (one named layer per element, active + always-on
groups) plus PNG previews, at 466 px.

    python3 toolkit/export_designs.py all            # every face -> designs/<name>/
    python3 toolkit/export_designs.py orbit bloom    # selected faces

The SVGs open as editable layers in Figma (drag in) and Illustrator (File > Open)."""
import base64, copy, importlib, io, sys, xml.etree.ElementTree as ET
from pathlib import Path
TK = Path(__file__).resolve().parent; sys.path.insert(0, str(TK))
import mock_face
from faces.lib import circle_clip
S, T = 466, "10:08:32"
OUT = TK.parent / "designs"

def b64(im):
    b = io.BytesIO(); im.save(b, "PNG", optimize=True); return base64.b64encode(b.getvalue()).decode()

def layers(spec, mode):
    root = ET.fromstring(f"<r>{spec['scene']}</r>")
    items = []
    for el in root:
        if el.tag == "Group":
            v = [x for x in el if x.tag == "Variant"]
            is_amb = bool(v) and v[0].get("value") != "0"
            if (mode == "ambient") != is_amb:
                continue
            items += [c for c in el if c.tag not in ("Variant", "Transform", "Gyro")]
        elif mode == "active":
            items.append(el)
    return items

def label(el, i):
    tag = el.tag
    img = el.find("Image")
    if img is not None and not img.get("resource", "").startswith("["):
        return f"{i:02d}-{img.get('resource')}"
    if tag == "AnalogClock": return f"{i:02d}-hands"
    if tag == "DigitalClock": return f"{i:02d}-time"
    if tag == "ComplicationSlot": return f"{i:02d}-widget-{el.get('displayName')}"
    return f"{i:02d}-{tag.lower()}"

def export(name, folder):
    mod = importlib.import_module(f"faces.{name}")
    spec = mod.build(S)
    folder.mkdir(parents=True, exist_ok=True)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{S}" height="{S}" viewBox="0 0 {S} {S}">',
           f'<defs><clipPath id="dial"><circle cx="{S/2}" cy="{S/2}" r="{S/2}"/></clipPath></defs>',
           f'<rect id="00-black-base" width="{S}" height="{S}" fill="#000"/>']
    for mode in ("active", "ambient"):
        hidden = ' display="none"' if mode == "ambient" else ""
        svg.append(f'<g id="{"Active" if mode == "active" else "Always-on (AOD)"}" clip-path="url(#dial)"{hidden}>')
        for i, el in enumerate(layers(spec, mode), 1):
            sp = dict(spec); sp["scene"] = ET.tostring(el, encoding="unicode")
            im = mock_face.render(name, S, T, ambient=False, spec=sp, transparent=True)
            bb = im.getbbox()
            if not bb: continue
            crop = im.crop(bb)
            svg.append(f'<image id="{label(el, i)}" x="{bb[0]}" y="{bb[1]}" width="{crop.width}" height="{crop.height}" xlink:href="data:image/png;base64,{b64(crop)}"/>')
        svg.append("</g>")
    svg.append("</svg>")
    (folder / "design-466-layered.svg").write_text("\n".join(svg))
    mock_face.render(name, S, T).save(folder / "preview-466.png")
    mock_face.render(name, S, T, ambient=True).save(folder / "preview-466-aod.png")

if __name__ == "__main__":
    from build_face import FACES
    names = FACES if sys.argv[1:] in (["all"], []) else sys.argv[1:]
    for nm in names:
        export(nm, OUT / nm)
        print("ok", nm)
