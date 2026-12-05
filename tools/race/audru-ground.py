"""The Audru circuit's ground put right in the baked map squares (Martin 5 Dec 2026: "review the height data of the track
along inner and outer corner kerbs ... it feels as if i could see the car bumping over kerbs, but it is shown as tarmac").

Two things were wrong in public/data/prn/sec, found by laying the game's ground over the 2024 lidar along the lap:

 1. From the bend of the long straight round the north loop to the corner before the spawn (lap points 822 to 1337) the
    map data has the track as an ordinary road, so the bake levelled it from side to side like a street
    (tools/bake/terrain.py grade_roads): the banking was gone and where the levelled band ended, at the track's edges,
    the ground stepped 10 to 36 cm. Here the lidar's own ground is put back on that stretch: each 2 m node within the
    track and 10 m beside it takes the mean of the lidar's ground points within 0.9 m, fading into what is there over
    the next 4 m. Nothing real is smoothed.
 2. The map's surface classes (1 m cells; grass shakes the car and grips like grass) called tarmac inside the white
    lines grass in places (up to 1.5 m in on the inside of the long left hander's exit), and most kerbs too. Now paved:
    the track to the outer side of its white line, the kerbs of src/world/prn/audru-dress.json (run audru-dress.py
    first), and the hard ground the air photo shows on from the edge (tarmac aprons, plain concrete), at most 1.6 m.

Trees in the changed strip are put back on the ground. Run again after any new bake of the circuit's squares:

  python3 tools/race/audru-ground.py <lidar P.npy: x, z, height, class> <mosaic.npy> [check]

(the lidar points and the photo mosaic as the other audru tools take them; `check` only prints what would change)
"""
import gzip
import json
import os
import struct
import sys

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.join(ROOT, 'public/data/prn')
LEVELLED = (822, 1337)            # lap points the bake levelled like a street
PAD, FADE_PTS = 12, 6             # lap points more at each end, the last of them fading in
BESIDE, FADE = 10.0, 4.0          # m beside the track's edge that take the lidar's ground, and the fade beyond
R_MEAN = 0.9                      # m: a node's height is the mean of the lidar's ground points this near
MX0, MZ0, MPX = -352.0, -232.0, 0.125     # the mosaic's corner and metres a pixel

lid_path, mos_path = sys.argv[1], sys.argv[2]
CHECK = len(sys.argv) > 3 and sys.argv[3] == 'check'
meta = json.load(open(f'{OUT}/meta.json'))
HN, Q, OFF = meta['height']['n'], meta['height']['scale'], meta['height']['offset']
SN, SDFN = meta['surface']['n'], meta['sdf']['n']
SIZE, G0 = meta['sector']['size'], meta['sector']['grid0']
lap = json.load(open(os.path.join(ROOT, 'src/race/audru.json')))
dress = json.load(open(os.path.join(ROOT, 'src/world/prn/audru-dress.json')))
P, HW = np.array(lap['pts']), np.array(lap['hw'])
N = len(P)
t = np.roll(P, -1, 0) - np.roll(P, 1, 0)
t /= np.hypot(t[:, 0], t[:, 1])[:, None]
NRM = np.stack([t[:, 1], -t[:, 0]], 1)                # the "L" side (+1), as the other audru tools and audru.js have it

# the squares the lap lies in, as one grid of height nodes and one of surface cells
sxs = range(int(np.floor((P[:, 0].min() - 20 - G0) / SIZE)), int(np.floor((P[:, 0].max() + 20 - G0) / SIZE)) + 1)
szs = range(int(np.floor((P[:, 1].min() - 20 - G0) / SIZE)), int(np.floor((P[:, 1].max() + 20 - G0) / SIZE)) + 1)
X0, Z0 = G0 + sxs[0] * SIZE, G0 + szs[0] * SIZE
raw = {}
Hq = np.zeros((len(szs) * (HN - 1) + 1, len(sxs) * (HN - 1) + 1), '<u2')
S = np.zeros((len(szs) * SN, len(sxs) * SN), 'uint8')
for a, sx in enumerate(sxs):
    for b, sz in enumerate(szs):
        d = raw[sx, sz] = gzip.open(f'{OUT}/sec/{sx}_{sz}.kvs').read()
        Hq[b * (HN - 1):b * (HN - 1) + HN, a * (HN - 1):a * (HN - 1) + HN] = np.frombuffer(d, '<u2', HN * HN, 32).reshape(HN, HN)
        S[b * SN:(b + 1) * SN, a * SN:(a + 1) * SN] = np.frombuffer(d, 'uint8', SN * SN, 32 + HN * HN * 2).reshape(SN, SN)
H = Hq * Q + OFF
HRES = SIZE / (HN - 1)


def centre(i0, i1, step=0.5):
    """the lap's middle line from point i0 to i1 (may run past N), a station every `step` m: x, z, half width, normal, lap index"""
    idx = np.arange(i0, i1, step / 2.0)
    a = np.floor(idx).astype(int)
    f = (idx - a)[:, None]
    a0, a1 = a % N, (a + 1) % N
    nn = NRM[a0] * (1 - f) + NRM[a1] * f
    return P[a0] * (1 - f) + P[a1] * f, (HW[a0] * (1 - f[:, 0]) + HW[a1] * f[:, 0]), nn / np.hypot(nn[:, 0], nn[:, 1])[:, None], idx


# ---- 1. the lidar's ground back on the levelled stretch
L = np.load(lid_path)
gr = L[L[:, 3] == 2]
i0, i1 = LEVELLED[0] - PAD, LEVELLED[1] + PAD
C, hwc, _, idx = centre(i0, i1)
tree = cKDTree(C)
nz, nx = H.shape
gx, gz = X0 + np.arange(nx) * HRES, Z0 + np.arange(nz) * HRES
box = (gx >= C[:, 0].min() - 30) & (gx <= C[:, 0].max() + 30), (gz >= C[:, 1].min() - 30) & (gz <= C[:, 1].max() + 30)
cx, cz = np.nonzero(box[0])[0], np.nonzero(box[1])[0]
NX_, NZ_ = np.meshgrid(gx[cx], gz[cz])
dist, k = tree.query(np.stack([NX_.ravel(), NZ_.ravel()], 1), distance_upper_bound=30)
ok = np.isfinite(dist)
k = np.where(ok, k, 0)
w = np.clip((hwc[k] + BESIDE + FADE - dist) / FADE, 0, 1) * ok
ends = np.clip(np.minimum(idx[k] - i0, i1 - idx[k]) / FADE_PTS, 0, 1)        # fading in over the first and last lap points
w = (w * ends * ends * (3 - 2 * ends)).reshape(NX_.shape)
# the mean of the lidar's ground points round each node: sums on a 0.25 m grid, then a disc
F = 0.25
fx0, fz0 = gx[cx[0]] - 2, gz[cz[0]] - 2
fw, fh = int((gx[cx[-1]] - fx0 + 2) / F) + 1, int((gz[cz[-1]] - fz0 + 2) / F) + 1
pc, pr = np.round((gr[:, 0] - fx0) / F).astype(int), np.round((gr[:, 1] - fz0) / F).astype(int)
m = (pc >= 0) & (pc < fw) & (pr >= 0) & (pr < fh)
sm, cn = np.zeros((fh, fw)), np.zeros((fh, fw))
np.add.at(sm, (pr[m], pc[m]), gr[m, 2])
np.add.at(cn, (pr[m], pc[m]), 1)
rr = int(R_MEAN / F)
yy, xx = np.mgrid[-rr:rr + 1, -rr:rr + 1]
disc = (xx * xx + yy * yy <= (R_MEAN / F) ** 2).astype(float)
sm, cn = ndimage.convolve(sm, disc, mode='constant'), ndimage.convolve(cn, disc, mode='constant')
nr, nc = np.round((NZ_ - fz0) / F).astype(int), np.round((NX_ - fx0) / F).astype(int)
have = cn[nr, nc] >= 4
lid = np.where(have, sm[nr, nc] / np.maximum(cn[nr, nc], 1), 0)
old = H[np.ix_(cz, cx)]
new = np.where(have, old + w * (lid - old), old)
ch = np.abs(new - old)
print(f'heights: {int((ch > 0.005).sum())} nodes change, {int((ch > 0.05).sum())} by over 5 cm, {int((ch > 0.15).sum())} by over 15 cm, most {ch.max() * 100:.0f} cm; '
      f'nodes in the strip without lidar ground: {int(((w > 0) & ~have).sum())}')
on = (dist.reshape(NX_.shape) <= hwc[k].reshape(NX_.shape)) & (w >= 1)
print(f'  on the track itself: before {np.abs(old - lid)[on & have].mean() * 100:.1f} cm from the lidar on average, most {np.abs(old - lid)[on & have].max() * 100:.0f} cm')
H2 = H.copy()
H2[np.ix_(cz, cx)] = new
Hq2 = np.clip(np.round((H2 - OFF) / Q), 0, 65535).astype('<u2')
Hq2 = np.where(np.abs(H2 - H) > 0.004, Hq2, Hq)              # (a node that does not change keeps its stored value)

# ---- 2. the surface classes: the track, its kerbs and the hard ground the photo shows on from the edge are paved
M = np.load(mos_path, mmap_mode='r')
Ca, hwa, nna, ida = centre(0, N, 1.0)                       # a station every metre of the whole lap
lat = np.arange(-3.0, 3.01, 0.25)
kerb = {1: np.zeros(N), -1: np.zeros(N)}
for kk in dress['kerbs']:
    for j in range(-1, kk['n'] + 2):
        kerb[kk['s']][(kk['a'] + j) % N] = kk['w']
reach = {}
for s in (1, -1):
    off = s * (hwa[:, None] + lat[None])
    X, Z = Ca[:, 0, None] + nna[:, 0, None] * off, Ca[:, 1, None] + nna[:, 1, None] * off
    I = np.asarray(M[np.clip(((Z - MZ0) / MPX).astype(int), 0, M.shape[0] - 1), np.clip(((X - MX0) / MPX).astype(int), 0, M.shape[1] - 1)]).astype(float)
    # (hard ground is grey, white or blue; the straw of the grass, sand and soil are warm: red well over blue)
    warm = I[..., 0] - I[..., 2]
    ins = lat < -1.0                                        # the row's own tarmac, a metre and more inside the edge
    hard = warm < np.median(warm[:, ins], 1)[:, None] + 12
    out = hard[:, lat > 0.1]
    run = np.where(out.all(1), out.shape[1], out.argmin(1)) * 0.25         # m of hard ground on from the edge
    run = np.minimum(ndimage.median_filter(run, 5, mode='wrap'), 1.6)
    run[run < 0.5] = 0
    kw = kerb[s][np.floor(ida).astype(int) % N]
    # (a cell is paved when its middle is this near: 0.7 m more than what must be covered, so that no corner of a grass
    # cell reaches in over the white line or a kerb)
    reach[s] = np.maximum(0.2, np.maximum(run, np.where(kw > 0, kw + 0.1, 0))) + 0.7
tra = cKDTree(Ca)
sz_, sx_ = S.shape
box = ((X0 + np.arange(sx_) + 0.5 >= P[:, 0].min() - 15) & (X0 + np.arange(sx_) + 0.5 <= P[:, 0].max() + 15),
       (Z0 + np.arange(sz_) + 0.5 >= P[:, 1].min() - 15) & (Z0 + np.arange(sz_) + 0.5 <= P[:, 1].max() + 15))
ccx, ccz = np.nonzero(box[0])[0], np.nonzero(box[1])[0]
CX, CZ = np.meshgrid(X0 + ccx + 0.5, Z0 + ccz + 0.5)
d2, k2 = tra.query(np.stack([CX.ravel(), CZ.ravel()], 1), distance_upper_bound=14)
ok2 = np.isfinite(d2)
k2 = np.where(ok2, k2, 0)
side = np.sign((CX.ravel() - Ca[k2, 0]) * nna[k2, 0] + (CZ.ravel() - Ca[k2, 1]) * nna[k2, 1])
lim = hwa[k2] + np.where(side >= 0, reach[1][k2], reach[-1][k2])
pave = (ok2 & (d2 <= lim)).reshape(CX.shape)
cur = S[np.ix_(ccz, ccx)]
turn = pave & (cur != 1) & (cur != 4)                    # (water stays water)
print(f'surface: {int(turn.sum())} cells of 1 m2 become paved ({int((turn & (d2.reshape(CX.shape) <= hwa[k2].reshape(CX.shape))).sum())} of them inside the white lines); '
      f'were: {dict(zip(meta["surface"]["classes"], np.bincount(cur[turn], minlength=5).tolist()))}')
S2 = S.copy()
S2[np.ix_(ccz, ccx)] = np.where(turn, 1, cur)

if CHECK:
    sys.exit()
changed = 0
for a, sx in enumerate(sxs):
    for b, sz in enumerate(szs):
        d = raw[sx, sz]
        hq = np.ascontiguousarray(Hq2[b * (HN - 1):b * (HN - 1) + HN, a * (HN - 1):a * (HN - 1) + HN]).tobytes()
        sf = np.ascontiguousarray(S2[b * SN:(b + 1) * SN, a * SN:(a + 1) * SN]).tobytes()
        o = 32 + len(hq)
        new = d[:32] + hq + sf + d[o + len(sf):]
        # trees stand on the ground as it is now (x, height, z first of six values each)
        nv, nt = struct.unpack_from('<2I', d, 16)
        o_t = o + len(sf) + SDFN * SDFN + nv * 15
        tr = np.frombuffer(new, '<f4', nt * 6, o_t).reshape(-1, 6).copy()
        if nt:
            fx, fz = (tr[:, 0] - X0) / HRES, (tr[:, 2] - Z0) / HRES
            inb = (fx >= 0) & (fx < nx - 1) & (fz >= 0) & (fz < nz - 1)
            c, r = np.clip(np.floor(fx).astype(int), 0, nx - 2), np.clip(np.floor(fz).astype(int), 0, nz - 2)
            u, v = fx - c, fz - r
            g0 = (H[r, c] * (1 - u) + H[r, c + 1] * u) * (1 - v) + (H[r + 1, c] * (1 - u) + H[r + 1, c + 1] * u) * v
            g1 = (H2[r, c] * (1 - u) + H2[r, c + 1] * u) * (1 - v) + (H2[r + 1, c] * (1 - u) + H2[r + 1, c + 1] * u) * v
            mv = inb & (np.abs(g1 - g0) > 0.03)
            tr[mv, 1] += (g1 - g0)[mv]
            if mv.any():
                print(f'  {sx},{sz}: {int(mv.sum())} trees follow the ground')
                new = new[:o_t] + tr.astype('<f4').tobytes() + new[o_t + nt * 24:]
        if new != d:
            assert len(new) == len(d)
            open(f'{OUT}/sec/{sx}_{sz}.kvs', 'wb').write(gzip.compress(new, 6))
            changed += 1
print('squares changed', changed)
