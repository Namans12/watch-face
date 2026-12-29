"""Regenerates toolkit/faces/assets/scarlet_base.png: the owner's Scarlet design with the hands, hub, the three sub-dials
and the date window painted out (cv2 inpaint), cropped to the dial and resized to 876 px."""
import sys, math
import cv2, numpy as np
SRC = sys.argv[1]; OUT = sys.argv[2]; OLD = sys.argv[3]
im = cv2.imread(SRC)
H, W = im.shape[:2]
mask = np.zeros((H, W), np.uint8)
C = (1022.5, 1026.0)
SUBC = ((685.2, 1024.9), (1361.4, 1024.9), (1023.3, 1361.4))

def strip(m, theta, t0, t1, hw, off=(0, 0), hw0=None):
    s, c = math.sin(math.radians(theta)), -math.cos(math.radians(theta))
    nx, ny = -c, s
    hw0 = hw if hw0 is None else hw0
    pts = []
    for t, w in ((t0, hw0), (t1, hw)):
        pts.append((C[0] + off[0] + s * t + nx * w, C[1] + off[1] + c * t + ny * w))
    for t, w in ((t1, hw), (t0, hw0)):
        pts.append((C[0] + off[0] + s * t - nx * w, C[1] + off[1] + c * t - ny * w))
    cv2.fillPoly(m, [np.array(pts, np.int32)], 255)

# pass A: the three sub-dial discs are hidden under the rebuilt sub-dials: replace them with the red dial colour sampled
# on a ring just outside each one (red-valid samples only, interpolated round the circle), so nothing dark/gold leaks later
imB = im.copy()
b_, g_, r_ = [im[:, :, i].astype(np.float32) for i in range(3)]
redok = (r_ > 1.7 * np.maximum(g_, b_)) & (r_ > 70)
yy, xx = np.mgrid[0:H, 0:W]
for cx, cy in SUBC:
    n = 720
    ang = np.arange(n) * 2 * np.pi / n
    cols = np.zeros((n, 3), np.float32); ok = np.zeros(n, bool)
    for rr in (236, 240, 244):
        px = (cx + rr * np.sin(ang)).round().astype(int); py = (cy - rr * np.cos(ang)).round().astype(int)
        v = redok[py, px]
        for i in range(n):
            if v[i] and not ok[i]:
                cols[i] = im[py[i], px[i]]; ok[i] = True
    idx = np.arange(n)
    for ch in range(3):
        cols[:, ch] = np.interp(idx, np.r_[idx[ok] - n, idx[ok], idx[ok] + n], np.r_[cols[ok, ch], cols[ok, ch], cols[ok, ch]])
    k_ = 31
    ext = np.r_[cols[-k_:], cols, cols[:k_]]
    sm = np.stack([np.convolve(ext[:, c], np.ones(k_) / k_, mode="same")[k_:-k_] for c in range(3)], 1)
    disc = (xx - cx) ** 2 + (yy - cy) ** 2 < 225 ** 2
    th = (np.arctan2(xx - cx, -(yy - cy)) % (2 * np.pi)) / (2 * np.pi) * n
    ti = np.clip(th.astype(int), 0, n - 1)
    fill = sm[ti]
    imB[disc] = fill[disc]
# pass B: hands, hub, shadows
mask = np.zeros((H, W), np.uint8)
for off in ((0, 0), (12, 16), (6, 8)):
    strip(mask, 305.0, -130, 432, 46, off)
    strip(mask, 51.5, -130, 615, 42, off)
    strip(mask, 199.7, -200, 40, 36, off)
    strip(mask, 199.7, 0, 612, 22, off)
    cv2.circle(mask, (int(C[0] + off[0]), int(C[1] + off[1])), 80, 255, -1)
for off in ((0, 0), (8, 10)):
    cv2.fillPoly(mask, [cv2.boxPoints(((1373.0 + off[0], 1383.0 + off[1]), (176, 150), 42.0)).astype(np.int32)], 255)
mask = cv2.dilate(mask, np.ones((5, 5), np.uint8))
# polar fill: the dial is lit conically and brushed in circles, so fill each masked pixel by interpolating along the
# circle (constant radius) between the nearest unmasked pixels on each side
NR, NT = 900, 1440
centre = (C[0], C[1])
flags = cv2.WARP_POLAR_LINEAR + cv2.INTER_LINEAR
# warpPolar output: rows = angle (0..2pi over NT rows), cols = radius (0..maxR over NR cols)
P = cv2.warpPolar(imB, (NR, NT), centre, 900, flags)
Pm = cv2.warpPolar(mask, (NR, NT), centre, 900, cv2.WARP_POLAR_LINEAR + cv2.INTER_NEAREST) > 127
Pf = P.astype(np.float32).copy()
idx = np.arange(NT)
for ci in range(NR):
    col = Pm[:, ci]
    if not col.any():
        continue
    valid = ~col
    if valid.sum() < 8:
        continue
    for ch in range(3):
        v = P[valid, ci, ch].astype(np.float32)
        t = idx[valid]
        Pf[:, ci, ch] = np.interp(idx, np.r_[t - NT, t, t + NT], np.r_[v, v, v])
ci0 = next(ci for ci in range(NR) if (~Pm[:, ci]).sum() >= 8)
colc = Pf[:, ci0, :]
colc = np.concatenate([colc[-200:], colc, colc[:200]])
colc = cv2.GaussianBlur(colc.reshape(-1, 1, 3), (1, 0), 0, sigmaY=45).reshape(-1, 3)[200:-200]
Pf[:, :ci0] = colc[:, None, :]
# the columns near the centre have only a few unmasked samples: smooth them round the circle so no ring/streak shows
for ci in range(0, 170):
    colx = Pf[:, ci, :]
    ext = np.concatenate([colx[-150:], colx, colx[:150]])
    sg = 40 if ci < 100 else 22
    Pf[:, ci, :] = cv2.GaussianBlur(ext.reshape(-1, 1, 3), (1, 0), 0, sigmaY=sg).reshape(-1, 3)[150:-150]
Pf[:, :112] = Pf[:, 112:113]
Pf = cv2.GaussianBlur(Pf, (0, 0), sigmaX=6.0, sigmaY=0)
back = cv2.warpPolar(Pf, (W, H), centre, 900, cv2.WARP_POLAR_LINEAR + cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP)
back = back.astype(np.uint8)
soft = cv2.GaussianBlur(mask, (0, 0), 3).astype(np.float32)[:, :, None] / 255.0
out = (imB.astype(np.float32) * (1 - soft) + back.astype(np.float32) * soft).clip(0, 255).astype(np.uint8)
cm = np.zeros((H, W), np.uint8)
cv2.circle(cm, (int(C[0]), int(C[1])), 72, 255, -1)
k = 876 / 1652.0
cx, cy = 1023.5, 1027.5
M = np.float32([[k, 0, 438 - cx * k], [0, k, 438 - cy * k]])
res = cv2.warpAffine(out, M, (876, 876), flags=cv2.INTER_LANCZOS4)
# the minute hand's tip overlapped the two o'clock baton in the design: restore that baton from the previous clean asset
old = cv2.imread(OLD)
bm = np.zeros((876, 876), np.uint8)
cv2.rectangle(bm, (622, 236), (748, 338), 255, -1)
bm = cv2.GaussianBlur(bm, (0, 0), 3).astype(np.float32)[:, :, None] / 255.0
res = (res.astype(np.float32) * (1 - bm) + old.astype(np.float32) * bm).astype(np.uint8)
cv2.imwrite(OUT, res)
