#!/usr/bin/env python3
"""Measure text, icons-with-text, data and WFF rules on every face, using worst-case values (no watch needed).

    python3 toolkit/audit_faces.py all            # every module in toolkit/faces
    python3 toolkit/audit_faces.py trio stack     # just these

ERROR = will look broken on the watch (cut, off the round screen, overlapping, missing glyph, invalid WFF).
WARN  = worth a look (small text, low text under notification icons, a near-miss on centring, bright always-on).
System text is measured with the Mac's font plus a safety margin, so confirm marginal cases on the watch.
"""
import argparse
import importlib
import itertools
import math
import re
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mock_face  # noqa: E402

S = 438
DATE = {"DAY_OF_WEEK": 4, "DAY_OF_WEEK_S": "Wed", "DAY_OF_WEEK_F": "Wednesday", "DAY": 30, "MONTH": 9, "MONTH_S": "Sep", "MONTH_F": "September"}
CASES = [
    ("typical", "10:08:32", {}),
    ("long", "12:58:47", {**DATE, "BATTERY_PERCENT": 100, "STEP_COUNT": 28450, "HEART_RATE": 188}),
    ("24h", "20:00:00", {"_24H": True, "BATTERY_PERCENT": 100, "STEP_COUNT": 12000, "HEART_RATE": 100}),
    ("low", "01:11:11", {"DAY": 1, "BATTERY_PERCENT": 4, "STEP_COUNT": 0, "HEART_RATE": 0}),
]
SOURCES = {"HOUR_0_23", "HOUR_1_24", "HOUR_0_11", "HOUR_1_12", "HOUR_0_23_MINUTE", "HOUR_0_11_MINUTE", "HOUR_0_11_Z", "HOUR_0_23_Z", "HOUR_1_12_Z", "MINUTE", "MINUTE_Z",
           "MINUTE_SECOND", "SECOND", "SECOND_Z", "SECOND_MILLISECOND", "SECONDS_IN_DAY", "MILLISECOND", "UTC_TIMESTAMP", "DAY", "DAY_Z", "DAY_OF_YEAR", "DAY_OF_WEEK",
           "DAY_OF_WEEK_S", "DAY_OF_WEEK_F", "MONTH", "MONTH_Z", "MONTH_S", "MONTH_F", "YEAR", "YEAR_S", "AMPM_STATE", "AMPM_STRING", "IS_24_HOUR_MODE", "DAYS_IN_MONTH",
           "MOON_PHASE_POSITION", "MOON_PHASE_TYPE", "MOON_PHASE_TYPE_STRING", "ACCELEROMETER_ANGLE_X", "ACCELEROMETER_ANGLE_Y", "ACCELEROMETER_ANGLE_Z",
           "ACCELEROMETER_ANGLE_XY", "STEP_COUNT", "STEP_GOAL", "STEP_PERCENT", "HEART_RATE", "HEART_RATE_Z", "BATTERY_PERCENT", "BATTERY_CHARGING_STATUS",
           "BATTERY_IS_LOW", "BATTERY_TEMPERATURE_CELSIUS", "TIMEZONE", "TIMEZONE_ABB", "TIMEZONE_ID", "UNREAD_NOTIFICATION_COUNT", "WEEK_IN_MONTH", "WEEK_IN_YEAR"}
INT_ATTRS = ("x", "y", "width", "height", "centerX", "centerY", "startX", "startY", "endX", "endY")


def bbox(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def structure(spec, out):
    root = ET.fromstring(f"<r>{spec['scene']}</r>")
    parent = {c: p for p in root.iter() for c in p}
    for el in root.iter():
        for a in INT_ATTRS if el.tag != "Gyro" else ():  # Gyro x/y are expressions
            v = el.get(a)
            if v is not None and not re.fullmatch(r"-?\d+", v):
                out.add(("ERROR", f"non-integer {a}={v} on {el.tag} (the watch reads it as 0)"))
        if el.tag == "ComplicationSlot" and parent[el] is not root:
            out.add(("ERROR", "ComplicationSlot inside a Group (the watch drops it)"))
        if el.tag == "Image":
            r = el.get("resource", "")
            if not r.startswith("[") and r not in spec["images"]:
                out.add(("ERROR", f"missing image {r}"))
        if el.tag == "Sweep" or (el.tag == "Font" and el.get("letterSpacing")):
            out.add(("ERROR", f"{el.tag}: known to misbehave on the Samsung runtime (see WFF-NOTES)"))
        if el.tag == "Transform" and "SECOND_MILLISECOND" in el.get("value", "") and el.get("target") == "angle" and el.find("Animation") is None:
            out.add(("WARN", "seconds rotation without SECOND_GLIDE (steppy)"))
        for v in list(el.attrib.values()) + [el.text or ""]:
            for src in re.findall(r"\[([A-Z][A-Z0-9_]+)\]", v):
                if src not in SOURCES:
                    out.add(("ERROR", f"unknown data source [{src}]"))
    # colours and theme indexes: the build compiles happily with either of these wrong
    cfgs = str(spec.get("configs") or "")
    for c in set(re.findall(r"#[0-9A-Za-z]+", spec["scene"] + cfgs)):
        if not re.fullmatch(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{8})", c):
            out.add(("ERROR", f"malformed colour {c}"))
    for cid, body in re.findall(r'<ColorConfiguration id="(\w+)"(.*?)</ColorConfiguration>', cfgs, re.S):
        have = min((len(c.split()) for c in re.findall(r'colors="([^"]*)"', body)), default=0)
        used = [int(i) for i in re.findall(rf"\[CONFIGURATION\.{cid}\.(\d+)\]", spec["scene"])]
        if used and max(used) >= have:
            out.add(("ERROR", f"theme colour {max(used)} is used but a theme only has {have}"))
    if len(spec["scene"]) > 60_000:
        out.add(("WARN", f"heavy scene ({len(spec['scene']) // 1000} KB of XML): check smoothness on the watch first"))
    # per-second work inside the always-on group
    for g in root.iter("Group"):
        v = g.find("Variant")
        if v is not None and v.get("value") != "0" and re.search(r"\[(SECOND|SECOND_MILLISECOND|MILLISECOND)\]", re.sub(r"MINUTE\] \+ \[SECOND\]", "", ET.tostring(g, encoding="unicode"))):
            out.add(("WARN", "always-on group uses seconds"))


def texts(trace, case, mode, out):
    c = S / 2
    tag = f"{mode}/{case}"
    items = []
    for t in trace:
        if "missing" in t:
            out.add(("ERROR", f"no glyph for {t['missing']!r} in {t['text']!r} [{tag}]"))
            continue
        x0, y0, x1, y1 = t["ink"]
        bx0, by0, bx1, by1 = t["box"]
        w = x1 - x0
        slack = 1.05 if t["kind"] == "system" else 1.0
        if w * slack > bx1 - bx0 + 1:
            out.add(("ERROR", f"{t['text']!r} is {w:.0f}px wide in a {bx1 - bx0:.0f}px box: gets cut [{tag}]"))
        if t["kind"] == "system":
            if by1 - by0 < t["size"] * 1.45:
                out.add(("ERROR", f"{t['text']!r} box only {(by1 - by0) / t['size']:.2f}x its font size: clips [{tag}]"))
            if t["size"] < 18:
                out.add(("WARN", f"small text {t['text']!r} at {t['size']:.0f}px [{mode}]"))
        far = max(math.hypot(px - c, py - c) for px, py in t["pts"])
        if far > c - 3:
            out.add(("ERROR", f"{t['text']!r} reaches {far - c + 3:.0f}px past the round edge [{tag}]"))
        l, tp, r, b = bbox(t["pts"])
        if b > S * 0.86 and mode == "active":
            out.add(("WARN", f"{t['text']!r} sits low (ends {b / S:.2f} of the height): notification dot area [{mode}]"))
        off = (l + r) / 2 - c
        if 1.6 < abs(off) < 7 and t["kind"] != "time" and case == "typical":
            out.add(("WARN", f"{t['text']!r} is {off:+.1f}px off the centre line [{tag}]"))
        items.append((t, (l, tp, r, b)))
    for (a, ba), (b, bb) in itertools.combinations(items, 2):
        if a["text"] == b["text"]:
            continue  # a glow, shadow or outline layer behind its own text
        ox, oy = min(ba[2], bb[2]) - max(ba[0], bb[0]), min(ba[3], bb[3]) - max(ba[1], bb[1])
        if ox > 1 and oy > 1:
            out.add(("ERROR", f"{a['text']!r} overlaps {b['text']!r} by {ox:.0f}x{oy:.0f}px [{tag}]"))
        elif oy > 4 and 0 <= -ox < 3:
            out.add(("WARN", f"{a['text']!r} and {b['text']!r} are {-ox:.0f}px apart [{tag}]"))


def audit(name):
    out = set()
    try:
        spec = importlib.import_module(f"faces.{name}").build(S)
        structure(spec, out)
        for case, t, data in CASES:
            for amb in (False, True):
                tr = []
                im = mock_face.render(name, S, t, ambient=amb, spec=spec, data=data, trace=tr)
                texts(tr, case, "always-on" if amb else "active", out)
                if amb and case == "typical":
                    g = im.convert("RGB").convert("L")
                    lit = sum(g.histogram()[24:]) / (math.pi * S * S / 4)
                    if lit > 0.15:  # Wear OS app quality, WO-P7
                        out.add(("WARN", f"always-on lights {lit * 100:.0f}% of the screen"))
                    if lit < 0.002:
                        out.add(("ERROR", "always-on screen is empty"))
    except Exception as e:  # noqa: BLE001  report and carry on with the other faces
        out.add(("ERROR", f"does not build or render: {type(e).__name__}: {e}"))
    return name, sorted(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("faces", nargs="+")
    a = ap.parse_args()
    names = a.faces
    if names == ["all"]:
        names = sorted(p.stem for p in (HERE / "faces").glob("*.py") if p.stem not in ("lib", "__init__"))
    bad = 0
    with ProcessPoolExecutor() as ex:
        for name, res in ex.map(audit, names):
            e = sum(k == "ERROR" for k, _ in res)
            bad += bool(e)
            print(f"{name}: " + ("clean" if not res else f"{e} errors, {len(res) - e} warnings"))
            for k, m in res:
                print(f"    {k:5} {m}")
    print(f"\n{len(names)} faces, {bad} with errors")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
