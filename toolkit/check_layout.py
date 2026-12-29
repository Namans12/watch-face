#!/usr/bin/env python3
"""Measure what the eye complains about: is the visible content centred, is the always-on view neither a sketch nor too bright,
and are the notification dot (left) and activity icon (bottom) zones free of readings?

    python3 toolkit/check_layout.py bulwark dodeca        # or: all

Numbers for judging, not a verdict: hands and scenery move the balance of an analog face. S = 438.
"""
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.environ.setdefault("MOCK_DATE", "2026-12-18")
import mock_face  # noqa: E402

S = 438
LEFT, BOTTOM = (0, 190, 36, 248), (175, 380, 263, 438)  # working sizes, see docs/LESSONS.md section 1


def lit(im, box=None):
    im = im.convert("L")
    n = S * S * 0.7854
    if box:
        im = im.crop(box)
        n = im.width * im.height
    return 100 * sum(im.histogram()[24:]) / n


def middle(im, inner=165):
    """Horizontal middle of everything visible inside `inner` px of the centre, relative to the centre line."""
    im = im.convert("L")
    px, c = im.load(), S // 2
    xs = [x for y in range(c - inner, c + inner) for x in range(c - inner, c + inner) if px[x, y] > 40 and (x - c) ** 2 + (y - c) ** 2 < inner ** 2]
    return round((min(xs) + max(xs)) / 2 - c, 1) if xs else None


def main():
    from build_face import FACES
    names = FACES if sys.argv[1:] == ["all"] else sys.argv[1:]
    for n in names:
        kind = "DIGITAL" if re.search(r'CLOCK = "DIGITAL"', (HERE / f"faces/{n}.py").read_text()) else "ANALOG"
        mids, light = [], []
        for t in ("10:08:32", "12:58:47", "06:30:00", "11:11:11"):
            im = mock_face.render(n, S, t, True)
            mids.append(middle(im))
            light.append(lit(im))
        flags = []
        if kind == "DIGITAL" and any(m is not None and abs(m) > 5 for m in mids):
            flags.append("off-centre")
        if max(light) > 13:
            flags.append("too bright (limit 15%)")
        if max(light) < 5:
            flags.append("sparse: is it still the same face?")
        if lit(im, LEFT) > 12 or lit(im, BOTTOM) > 25:
            flags.append("look at the left/bottom zones")
        print(f"{n:20} {kind:8} always-on lit {min(light):.1f}-{max(light):.1f}%  middle {mids}  dot zone {lit(im, LEFT):.0f}%  icon zone {lit(im, BOTTOM):.0f}%  {'; '.join(flags) or 'ok'}")


if __name__ == "__main__":
    main()
