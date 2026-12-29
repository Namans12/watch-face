"""Writes toolkit/faces/assets/scarlet_dialtext.png: the gold text of the three Scarlet sub-dials (titles, labels, dots,
BPM) keyed from the owner's design on transparency, 452 px per dial, centred on each dial (1 design px = 1 px)."""
import sys, math
import cv2, numpy as np
SRC, OUT = sys.argv[1], sys.argv[2]
im = cv2.imread(SRC).astype(np.float32)
H, W = im.shape[:2]
SUBS = {"battery": (685.2, 1024.9), "heart": (1361.4, 1024.9), "steps": (1023.3, 1361.4)}
N = 452; HC = N / 2
BG = np.array([30, 31, 34], np.float32)  # BGR gunmetal

def crop(cx, cy):
    M = np.float32([[1, 0, HC - cx], [0, 1, HC - cy]])
    return cv2.warpAffine(im, M, (N, N), flags=cv2.INTER_CUBIC)
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
dx, dy = xx - HC + 0.5, yy - HC + 0.5
rr = np.hypot(dx, dy)
ang = (np.degrees(np.arctan2(dx, -dy)) + 360) % 360

def sector(r0, r1, a0, a1):
    a0 %= 360; a1 %= 360
    m = (rr >= r0) & (rr <= r1)
    return m & ((ang >= a0) & (ang <= a1) if a0 <= a1 else (ang >= a0) | (ang <= a1))

def key(c, mask):
    lum = c.mean(axis=2)
    a = np.clip((lum - 100) / 62.0, 0, 1) * np.clip((c[..., 2] - c[..., 0] - 8) / 18.0, 0, 1)
    a = cv2.GaussianBlur(a, (0, 0), 0.6) * 0 + a
    col = np.where(a[..., None] > 0.04, (c - (1 - a[..., None]) * BG) / np.maximum(a[..., None], 0.04), 200)
    col = np.clip(col, 0, 255)
    out = np.dstack([col[..., 2], col[..., 1], col[..., 0], a * 255]).astype(np.float32)
    out[~mask] = 0
    return out

crops = {k: crop(*v) for k, v in SUBS.items()}
masks = {}
masks["battery"] = sector(98, 146, -50, 50) | sector(165, 202, 100, 260)
masks["heart"] = sector(98, 146, -71, 71) | ((np.abs(dx - 114) < 36) & (np.abs(dy) < 20))
steps_m = sector(98, 146, -34.5, 34.5) | sector(165, 202, 100, 232)
masks["steps"] = steps_m
res = {k: key(crops[k], masks[k]) for k in SUBS}
# the seconds hand hides the '0' of STEPS in the design: take the '0' of '0%' from the battery dial (same place, same type)
z = sector(165, 202, 240.5, 259)
bz = key(crops["battery"], z)
res["steps"][z] = bz[z]
res['steps'][:125, :158] = 0
atlas = np.concatenate([res[k] for k in ("battery", "heart", "steps")], axis=1)
cv2.imwrite(OUT, atlas[..., [2, 1, 0, 3]].astype(np.uint8))
