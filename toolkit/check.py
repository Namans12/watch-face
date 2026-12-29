#!/usr/bin/env python3
"""Check exported watch-face PNGs against the 466 px round design kit and OLED rules.

    python3 check.py design.png                 # active face
    python3 check.py design_aod.png --aod       # AOD limits become pass/fail
    python3 check.py exports/*.png              # many at once (files with "aod" in the name are treated as AOD)
    python3 check.py --fg "#c8963e" --bg "#000" # quick contrast ratio

Writes <name>.report.png next to each file (zones overlay, lit-pixel map,
glance blur, rough sunlight). Exit code 1 if any hard rule fails.
Pillow only; no numpy needed.
"""
import argparse
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

S = 466
R_DISPLAY = 233
R_ZONE_A = 200
R_SAFE = 190
LIT_THRESHOLD = 4           # max(R,G,B) above this counts as a lit OLED pixel (OLED lights anything non-zero; 4 tolerates export noise)
AOD_LIT_LIMIT = 15.0        # % of display, Google AOD guidance
AOD_LIT_TARGET = 10.0

GREEN, AMBER, RED, DIM, RESET = "\033[32m", "\033[33m", "\033[31m", "\033[2m", "\033[0m"


def rel_lum(rgb):
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb[:3]
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = rel_lum(a), rel_lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def parse_hex(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hexstr(rgb):
    return "#%02x%02x%02x" % tuple(rgb[:3])


def swatch(rgb):
    r, g, b = rgb[:3]
    return f"\033[48;2;{r};{g};{b}m    {RESET}"


def contrast_role(cr):
    if cr >= 7:
        return "text OK", GREEN
    if cr >= 4.5:
        return "large text only", AMBER
    if cr >= 3:
        return "icons/arcs only, not text", AMBER
    return "decoration only", RED


def load(path):
    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (0, 0, 0, 255))
        im = Image.alpha_composite(bg, im)   # the watch draws on black
    return im.convert("RGB")


def analyse(path, aod):
    im = load(path)
    w, h = im.size
    issues, warns, notes = [], [], []

    if (w, h) != (S, S):
        issues.append(f"canvas is {w}x{h}, expected {S}x{S}")
        im = im.resize((S, S), Image.LANCZOS)

    c = S / 2
    px = im.load()
    n_disp = lit = lit_ring = lit_gap = lit_outside = 0
    near_black = 0
    lum_sum = 0.0
    lit_mask = Image.new("L", (S, S), 0)
    lm = lit_mask.load()
    inside_pixels = []

    for y in range(S):
        dy = y + 0.5 - c
        for x in range(S):
            dx = x + 0.5 - c
            r = math.hypot(dx, dy)
            p = px[x, y]
            m = max(p)
            if r > R_DISPLAY:
                if m > LIT_THRESHOLD:
                    lit_outside += 1
                continue
            n_disp += 1
            inside_pixels.append(p)
            lum_sum += rel_lum(p)
            if m > LIT_THRESHOLD:
                lit += 1
                lm[x, y] = 255
                if r > R_ZONE_A:
                    lit_ring += 1
                elif r > R_SAFE:
                    lit_gap += 1
            elif m > 0:
                near_black += 1

    lit_pct = 100 * lit / n_disp
    apl = 100 * lum_sum / n_disp

    # Background = the most common exact colour on the dial.
    strip = Image.new("RGB", (len(inside_pixels), 1))
    strip.putdata(inside_pixels)
    bg = max(strip.getcolors(maxcolors=n_disp + 1))[1]

    # Palette: quantise only lit pixels that are the brightest in their 3x3 neighbourhood.
    # That keeps solid fills and the spine of thin strokes, and drops anti-aliased edges
    # that would otherwise show up as fake dim colours.
    r_, g_, b_ = im.split()
    bright = ImageChops.lighter(ImageChops.lighter(r_, g_), b_)
    peak = ImageChops.difference(bright, bright.filter(ImageFilter.MaxFilter(3))).load()
    bl = bright.load()
    lmk = lit_mask.load()
    solid = [px[x, y] for y in range(S) for x in range(S)
             if lmk[x, y] and peak[x, y] == 0 and bl[x, y] > LIT_THRESHOLD]
    colours = []
    if solid:
        s2 = Image.new("RGB", (len(solid), 1))
        s2.putdata(solid)
        q = s2.quantize(colors=8, method=Image.Quantize.MEDIANCUT)
        pal = q.getpalette()
        merged = []   # fold near-identical shades into the dominant one
        for cnt, i in sorted(q.getcolors(), reverse=True):
            rgb = tuple(pal[i * 3:i * 3 + 3])
            for m in merged:
                if math.dist(m[1], rgb) < 28:
                    m[0] += cnt
                    break
            else:
                merged.append([cnt, rgb])
        for cnt, rgb in sorted(merged, reverse=True):
            if cnt / len(solid) >= 0.03:
                colours.append((cnt / len(solid) * 100, rgb))

    if max(bg) > 0:
        if max(bg) <= 40:
            warns.append(f"background is {hexstr(bg)}, not true black #000000: it lights every pixel and looks grey on OLED")
        else:
            notes.append(f"background is {hexstr(bg)} (a light/coloured ground; fine for active, never for AOD)")
    if near_black / n_disp > 0.05:
        warns.append(f"{100 * near_black / n_disp:.1f}% of the dial is near-black (1-{LIT_THRESHOLD}): crushed greys band and smear on OLED")
    if lit_outside:
        warns.append(f"{lit_outside} lit pixels outside the round display (R>{R_DISPLAY}) will be clipped")

    if aod:
        if lit_pct > AOD_LIT_LIMIT:
            issues.append(f"AOD lights {lit_pct:.1f}% of pixels (limit {AOD_LIT_LIMIT:.0f}%, aim for {AOD_LIT_TARGET:.0f}%)")
        elif lit_pct > AOD_LIT_TARGET:
            warns.append(f"AOD lights {lit_pct:.1f}%: under the {AOD_LIT_LIMIT:.0f}% limit but above the ~{AOD_LIT_TARGET:.0f}% target")
        if apl > 5:
            warns.append(f"AOD average brightness {apl:.1f}% is high; use thin outlines and dim colours")

    if lit_gap:
        notes.append(f"{lit_gap} lit pixels between R{R_SAFE} and R{R_ZONE_A}: keep numbers and icons inside R{R_SAFE}")
    if lit_ring:
        notes.append(f"{100 * lit_ring / lit:.0f}% of lit pixels are in the Zone B ring: make sure they're decoration only, no time or data")

    pal_rows = []
    for share, rgb in colours:
        cr = contrast(rgb, bg)
        role, _ = contrast_role(cr)
        pal_rows.append({"hex": hexstr(rgb), "share": round(share, 1), "contrast": round(cr, 2), "role": role})

    return {
        "file": str(path), "aod": aod, "size": f"{w}x{h}",
        "lit_pct": round(lit_pct, 2), "avg_brightness_pct": round(apl, 2),
        "background": hexstr(bg), "palette": pal_rows,
        "issues": issues, "warnings": warns, "notes": notes,
        "_im": im, "_lit": lit_mask,
    }


def font(size):
    for name in ("/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/Helvetica.ttc",
                 "/Library/Fonts/Arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


def circle_mask():
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).ellipse((0, 0, S - 1, S - 1), fill=255)
    return m


def zones_overlay(im):
    out = im.copy().convert("RGBA")
    ov = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    c = S / 2
    for i in range(12):
        a = math.radians(i * 30 - 90)
        d.line((c, c, c + R_DISPLAY * math.cos(a), c + R_DISPLAY * math.sin(a)), fill=(54, 197, 240, 70), width=1)
    d.ellipse((c - R_ZONE_A, c - R_ZONE_A, c + R_ZONE_A, c + R_ZONE_A), outline=(200, 150, 62, 230), width=2)
    d.ellipse((c - R_SAFE, c - R_SAFE, c + R_SAFE, c + R_SAFE), outline=(54, 197, 240, 230), width=1)
    d.rectangle((99, 99, 99 + 268, 99 + 268), outline=(160, 170, 185, 120), width=1)
    out = Image.alpha_composite(out, ov)
    return out.convert("RGB")


def lit_map(lit_mask):
    base = Image.new("RGB", (S, S), (0, 0, 0))
    base.paste((255, 255, 255), mask=lit_mask)
    ov = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    c = S / 2
    d.ellipse((c - R_ZONE_A, c - R_ZONE_A, c + R_ZONE_A, c + R_ZONE_A), outline=(200, 150, 62, 255), width=2)
    return Image.alpha_composite(base.convert("RGBA"), ov).convert("RGB")


def glance(im):
    # Roughly how fine detail survives a 1-second glance at arm's length.
    return im.filter(ImageFilter.GaussianBlur(2.2))


def sunlight(im):
    # Crude: ambient reflection lifts blacks and flattens mid-tones.
    return Image.eval(im, lambda v: int(70 + v * 0.72))


def report_sheet(res, out_path):
    im, mask = res["_im"], circle_mask()
    panels = [
        ("Design + zones", zones_overlay(im)),
        (f"Lit pixels {res['lit_pct']:.1f}%", lit_map(res["_lit"])),
        ("Glance (blur)", glance(im)),
        ("Sunlight (rough)", sunlight(im)),
    ]
    pad, head, lab = 20, 70, 28
    W = pad + 2 * (S + pad)
    H = head + 2 * (S + lab + pad)
    sheet = Image.new("RGB", (W, H), (18, 20, 24))
    d = ImageDraw.Draw(sheet)
    status = "FAIL" if res["issues"] else ("CHECK" if res["warnings"] else "PASS")
    col = {"FAIL": (235, 87, 87), "CHECK": (230, 170, 60), "PASS": (90, 200, 120)}[status]
    d.text((pad, 18), f"{Path(res['file']).name}{'  (AOD)' if res['aod'] else ''}", font=font(22), fill=(235, 238, 243))
    d.text((W - pad, 18), status, font=font(22), fill=col, anchor="ra")
    d.text((pad, 46), f"bg {res['background']}  ·  lit {res['lit_pct']}%  ·  avg brightness {res['avg_brightness_pct']}%",
           font=font(14), fill=(150, 158, 170))
    for i, (title, p) in enumerate(panels):
        x = pad + (i % 2) * (S + pad)
        y = head + (i // 2) * (S + lab + pad)
        d.text((x, y + 4), title, font=font(15), fill=(200, 205, 215))
        disc = Image.new("RGB", (S, S), (18, 20, 24))
        disc.paste(p, mask=mask)
        sheet.paste(disc, (x, y + lab))
    sheet.save(out_path)


def print_result(res):
    status = f"{RED}FAIL{RESET}" if res["issues"] else (f"{AMBER}CHECK{RESET}" if res["warnings"] else f"{GREEN}PASS{RESET}")
    print(f"\n{status}  {res['file']}{'  [AOD]' if res['aod'] else ''}")
    print(f"  size {res['size']} · background {res['background']} · lit {res['lit_pct']}% · avg brightness {res['avg_brightness_pct']}%")
    for m in res["issues"]:
        print(f"  {RED}✗ {m}{RESET}")
    for m in res["warnings"]:
        print(f"  {AMBER}! {m}{RESET}")
    for m in res["notes"]:
        print(f"  {DIM}· {m}{RESET}")
    if res["palette"]:
        print(f"  lit colours vs background (share of lit area):")
        for row in res["palette"]:
            role, col = contrast_role(row["contrast"])
            print(f"    {swatch(parse_hex(row['hex']))} {row['hex']}  {row['share']:>5.1f}%  {col}{row['contrast']:>5.2f}:1  {role}{RESET}")
    print(f"  {DIM}Can't be checked from pixels: text ≥21 px, icons ≥25 px, no words beyond day/date/time, no logos.{RESET}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", type=Path)
    ap.add_argument("--aod", action="store_true", help="treat every file as an AOD frame")
    ap.add_argument("--no-report", action="store_true", help="skip writing .report.png sheets")
    ap.add_argument("--json", action="store_true", help="print machine-readable results")
    ap.add_argument("--fg", help="foreground hex for a quick contrast check")
    ap.add_argument("--bg", default="#000000", help="background hex (default black)")
    a = ap.parse_args()

    if a.fg:
        cr = contrast(parse_hex(a.fg), parse_hex(a.bg))
        role, col = contrast_role(cr)
        print(f"{swatch(parse_hex(a.fg))} on {swatch(parse_hex(a.bg))}  {col}{cr:.2f}:1  {role}{RESET}")
        if not a.files:
            return 0
    if not a.files:
        ap.print_help()
        return 2

    results, failed = [], False
    for f in a.files:
        if f.name.endswith(".report.png"):
            continue
        res = analyse(f, a.aod or "aod" in f.stem.lower())
        failed |= bool(res["issues"])
        if not a.no_report:
            out = f.with_name(f.stem + ".report.png")
            report_sheet(res, out)
            res["report"] = str(out)
        results.append(res)
        if not a.json:
            print_result(res)
            if "report" in res:
                print(f"  {DIM}report → {res['report']}{RESET}")

    if a.json:
        print(json.dumps([{k: v for k, v in r.items() if not k.startswith("_")} for r in results], indent=2))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
