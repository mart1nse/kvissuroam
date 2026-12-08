#!/usr/bin/env python3
"""Grass right behind the Audru kerbs in the map's air photo (Martin 8 Dec 2026, with a screenshot of a kerb with pale
strips behind it: "review all the kerbs. in many places the kerb to grass transition is not that good as from the
aerophoto it has not shown grass for some reason, fill the area right after the kerbs with grass where it seems grass
is missing. go around the track").

  python3 tools/race/audru-kerbfill.py [check] [ends] [look dir]     -> public/data/prn/ortho/*.jpg (the tiles it touches)

`ends` (run once after the first pass): the same along the edge for 8 m past each end of a kerb, from 0.15 m past the
edge (Martin's grey square past the end of the kerb at 476). RUN ONCE on the photo as it is in git (a second run would copy over its own copy: harmless, but it re-encodes the
tiles again), then tools/race/audru-kerbgrass.py, which reads this photo to decide what is grass.

In the photo the first metre or two behind a kerb is often pale: the kerb's own paint spread a little past where the game
lays the kerb, worn bare ground, gravel thrown off the kerb (lap points 539, 1062 and 1465 have it two metres out). In the
game that reads as a grey strip between the kerb and the grass, without the ground's grass blades (they grow only where
the photo is green). Here each kerb's band, from 0.3 m under its grass side to FILL m past it, gets the grass a few
metres further out from the track copied in, along the same normal (so the mowing lines and the field's own unevenness
carry on, nothing tiles): always in the first NEAR m behind the kerb, past that only where the photo is pale or grey
(a soft mask, so grass that is there stays). The copy comes from whichever of SHIFTS is greenest there, free of walls,
the track and the rallycross gravel, the choice eased along the kerb. Not at link roads' mouths, not on the rallycross
gravel or its blends, eased out over TAPER m past a kerb's ends.
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.join(ROOT, 'public/data/prn')
args = sys.argv[1:]
CHECK = 'check' in args
ENDS = 'ends' in args               # only the edge past each kerb's ends (the second pass, 8 Dec: the kerbs were done)
LOOK = next((a for a in args if a not in ('check', 'ends')), None)
UNDER, NEAR, NEAR_END, FILL, FILL_END = 0.3, 0.45, 1.1, 2.6, 3.6   # m from a kerb's grass side
SHIFTS = [4.2, 5.2, 6.4, 7.8]       # m further out the grass is copied from
TAPER = 1.6                         # m past each end of a kerb
END, END_W = 8.0, 0.45              # `ends`: m past each end, laid as a kerb this wide (from 0.15 m past the edge: the
                                    # game's white edge line covers 0.18 m)
lap = json.load(open(os.path.join(ROOT, 'src/race/audru.json')))
D = json.load(open(os.path.join(ROOT, 'src/world/prn/audru-dress.json')))
RX = json.load(open(os.path.join(ROOT, 'src/race/audrurx.json')))
P, HW = np.array(lap['pts'], float)[:, :2], np.array(lap['hw'], float)
N = len(P)
T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.hypot(T[:, 0], T[:, 1])[:, None]
NL = np.stack([T[:, 1], -T[:, 0]], 1)
meta = json.load(open(f'{OUT}/meta.json'))
SIZE, G0 = meta['sector']['size'], meta['sector']['grid0']
lists = {(a, b): n for a, b, n in meta['sector']['list']}

# the lap every 10 cm of a point (20 cm), each station with its kerb on either side (width, and how far in from its ends)
STEP = 0.1
I = np.arange(0, N, STEP)
a0 = np.floor(I).astype(int) % N; a1 = (a0 + 1) % N; f = (I - np.floor(I))[:, None]
C = P[a0] * (1 - f) + P[a1] * f
NN = NL[a0] * (1 - f) + NL[a1] * f; NN /= np.hypot(NN[:, 0], NN[:, 1])[:, None]
H = HW[a0] * (1 - f[:, 0]) + HW[a1] * f[:, 0]
M = len(I)
KW = {1: np.zeros(M), -1: np.zeros(M)}          # kerb width, eased past the ends
KT = {1: np.zeros(M), -1: np.zeros(M)}          # 1 along the kerb, easing to 0 TAPER m past its ends
KID = {1: np.full(M, -1), -1: np.full(M, -1)}
seg = np.hypot(*(P[(np.arange(N) + 1) % N] - P).T).mean()
tp = int(round(TAPER / seg / STEP))
for n_, k in enumerate(D['kerbs']):
    j0, j1 = k['a'] * 10, (k['a'] + k['n']) * 10
    for j in range(j0 - tp, j1 + tp + 1):
        t = 1.0 if j0 <= j <= j1 else 1 - min(abs(j - j0), abs(j - j1)) / tp
        jj = j % M
        if t > KT[k['s']][jj]: KT[k['s']][jj], KW[k['s']][jj], KID[k['s']][jj] = t, k['w'], n_
if ENDS:
    # (Martin 8 Dec 2026, on a grey square just past the end of the kerb at 476: "fill this square w grass too")
    te = int(round(END / seg / STEP))
    on = {s: KT[s] >= 1 for s in (1, -1)}
    for s_ in (1, -1): KT[s_][:] = 0; KW[s_][:] = 0
    for n_, k in enumerate(D['kerbs']):
        j0, j1 = k['a'] * 10, (k['a'] + k['n']) * 10
        for j in list(range(j0 - te, j0)) + list(range(j1 + 1, j1 + te + 1)):
            d = min(abs(j - j0), abs(j - j1))
            t = min(1.0, (te - d) / tp)
            jj = j % M
            if on[k['s']][jj] or t <= KT[k['s']][jj]: continue
            KT[k['s']][jj], KW[k['s']][jj], KID[k['s']][jj] = t, END_W, n_
OPEN = {s: np.repeat(np.array(D['openL' if s == 1 else 'openR']) > 0, 10)[:M] for s in (1, -1)}
if ENDS:
    # (not within 6 m of a link road's mouth: its tarmac curves out of the edge there)
    from scipy.ndimage import binary_dilation
    for s_ in (1, -1): KT[s_][binary_dilation(OPEN[s_], iterations=int(round(6 / seg / STEP)))] = 0
tree = cKDTree(C)

# what the grass may not be copied from, nor laid on: the rallycross gravel and its blends, walls and barriers
RXP, RL, RR = np.array(RX['pts'], float)[:, :2], np.array(RX['L'], float), np.array(RX['R'], float)
g0, g1 = RX['gravel']; bl = RX['blend']
sel = np.flatnonzero((np.arange(len(RXP)) >= g0 - bl - 2) & (np.arange(len(RXP)) <= g1 + bl + 2))
gx = np.concatenate([RL[sel] * (1 - u) + RR[sel] * u for u in np.linspace(0, 1, 41)])
rx_tree = cKDTree(gx)
wall_pts = []
for w in (D.get('walls') or []) + RX.get('walls', []):
    q = np.array(w['pts'], float)[:, :2]
    for i in range(len(q) - 1):
        n = max(1, int(np.hypot(*(q[i + 1] - q[i])) / 0.25))
        wall_pts.append(q[i] + (q[i + 1] - q[i]) * np.linspace(0, 1, n, endpoint=False)[:, None])
    wall_pts.append(q[-1:])
wall_tree = cKDTree(np.concatenate(wall_pts))

# the photo: every tile of the circuit's map squares, read as it is (copies come from this, never from a filled tile)
tiles = {}
def tile_of(key):
    if key not in tiles:
        fn = f'{OUT}/ortho/{key[0]}_{key[1]}_{key[2]}_{key[3]}.jpg'
        tiles[key] = np.asarray(Image.open(fn).convert('RGB')).astype(np.float32) if os.path.exists(fn) else None
    return tiles[key]

def tile_key(x, z):
    sx = np.floor((x - G0) / SIZE).astype(int); sz = np.floor((z - G0) / SIZE).astype(int)
    n = np.array([lists.get((a, b), 1) for a, b in zip(sx.tolist(), sz.tolist())])
    tl = SIZE / n
    tx = np.floor((x - G0 - sx * SIZE) / tl).astype(int); tz = np.floor((z - G0 - sz * SIZE) / tl).astype(int)
    return sx, sz, tx, tz, tl

def sample(x, z):
    """the original photo at world points, bilinear (a point on a tile's last pixel row reads that row)"""
    out = np.zeros((len(x), 3), np.float32)
    sx, sz, tx, tz, tl = tile_key(x, z)
    for key in set(zip(sx.tolist(), sz.tolist(), tx.tolist(), tz.tolist())):
        m = (sx == key[0]) & (sz == key[1]) & (tx == key[2]) & (tz == key[3])
        im = tile_of(key)
        if im is None: continue
        t = tl[m][0]; px = im.shape[0] / t
        u = (x[m] - G0 - key[0] * SIZE - key[2] * t) * px - 0.5
        v = (z[m] - G0 - key[1] * SIZE - key[3] * t) * px - 0.5
        for c in range(3): out[m, c] = map_coordinates(im[..., c], [v, u], order=1, mode='nearest')
    return out

def greenness(rgb):
    return rgb[..., 1] - 0.5 * (rgb[..., 0] + rgb[..., 2])

# ---- which shift to copy from, station by station along each kerb (scored on the photo, eased along)
kst = {s: np.flatnonzero(KT[s] > 0) for s in (1, -1)}
W = {}
for s in (1, -1):
    j = kst[s]
    sc = np.zeros((len(j), len(SHIFTS)))
    for c, sh in enumerate(SHIFTS):
        acc, bad = np.zeros(len(j)), np.zeros(len(j))
        for e in np.linspace(-UNDER, FILL_END, 9):
            d = H[j] + KW[s][j] + e + sh
            x, z = C[j, 0] + NN[j, 0] * s * d, C[j, 1] + NN[j, 1] * s * d
            rgb = sample(x, z)
            acc += np.minimum(greenness(rgb), 24) - 0.4 * np.maximum(rgb.mean(1) - 110, 0)
            dd, kk = tree.query(np.stack([x, z], 1))
            ea = np.abs(((np.stack([x, z], 1) - C[kk]) * NN[kk]).sum(1)) - H[kk]
            bad += (ea < KW[1][kk] + KW[-1][kk] + 1.0)                       # (on the lap, or on a kerb)
            bad += wall_tree.query(np.stack([x, z], 1))[0] < 1.2
            bad += rx_tree.query(np.stack([x, z], 1))[0] < 2.0
        sc[:, c] = acc / 9 - 40 * bad
    # ease the scores along (1.5 m), then soft weights: the best mostly, its neighbours where close
    kid = KID[s][j]
    for c in range(len(SHIFTS)):
        for n_ in set(kid.tolist()):
            m = kid == n_
            sc[m, c] = gaussian_filter(sc[m, c], 1.5 / seg / STEP, mode='nearest')
    w = np.exp((sc - sc.max(1, keepdims=True)) * 0.6)
    W[s] = np.zeros((M, len(SHIFTS))); W[s][j] = w / w.sum(1, keepdims=True)

# ---- the tiles a kerb band touches
band = []
for s in (1, -1):
    j = kst[s]
    for e in (-UNDER, FILL_END):
        d = H[j] + KW[s][j] + e
        band.append(np.stack([C[j, 0] + NN[j, 0] * s * d, C[j, 1] + NN[j, 1] * s * d], 1))
band = np.concatenate(band)
sx, sz, tx, tz, _ = tile_key(band[:, 0], band[:, 1])
touched = sorted(set(zip(sx.tolist(), sz.tolist(), tx.tolist(), tz.tolist())))

filled = 0
looks = []
for key in touched:
    im = tile_of(key)
    if im is None: continue
    n = lists.get((key[0], key[1]), 1); tl = SIZE / n; px = im.shape[0] / tl
    gx0, gz0 = G0 + key[0] * SIZE + key[2] * tl, G0 + key[1] * SIZE + key[3] * tl
    Hh, Ww = im.shape[:2]
    # pale or grey in the photo: low green over red and blue, or light; eased over ~0.3 m
    lum, gr = im.mean(2), greenness(im)
    pale = np.maximum(np.clip((17 - gr) / 8, 0, 1), np.clip((lum - 108) / 28, 0, 1))
    pale = gaussian_filter(pale, 0.3 * px)
    uu, vv = np.meshgrid(np.arange(Ww), np.arange(Hh))
    X = gx0 + (uu.ravel() + 0.5) / px; Z = gz0 + (vv.ravel() + 0.5) / px
    dist, k = tree.query(np.stack([X, Z], 1), distance_upper_bound=40)
    ok = k < M
    q = np.flatnonzero(ok); k = k[ok]
    acr = ((np.stack([X[q], Z[q]], 1) - C[k]) * NN[k]).sum(1)
    s = np.where(acr > 0, 1, -1)
    kw = np.where(s == 1, KW[1][k], KW[-1][k]); kt = np.where(s == 1, KT[1][k], KT[-1][k])
    mouth = np.where(s == 1, OPEN[1][k], OPEN[-1][k])
    e = np.abs(acr) - H[k] - kw                                  # m past the kerb's grass side
    hit = (kw > 0) & ~mouth & (e > -UNDER) & (e < FILL_END)
    q, k, s, e, kt = q[hit], k[hit], s[hit], e[hit], kt[hit]
    if not len(q): continue
    xq, zq = X[q], Z[q]
    # (eased off within a metre of the rallycross gravel's blends, and round a wall's foot, which stays as the photo has it)
    kt = kt * np.clip((rx_tree.query(np.stack([xq, zq], 1))[0] - 1.5) / 1.0, 0, 1) * np.clip((wall_tree.query(np.stack([xq, zq], 1))[0] - 0.3) / 0.5, 0, 1)
    near = np.clip((NEAR_END - e) / (NEAR_END - NEAR), 0, 1)
    far = np.clip((FILL_END - e) / (FILL_END - FILL), 0, 1)
    pv = pale.ravel()[q]
    a = np.maximum(near, np.clip(pv * 1.6 - 0.15, 0, 1) * far) * kt
    a = a * a * (3 - 2 * a)
    src = np.zeros((len(q), 3), np.float32)
    wsum = np.zeros(len(q))
    for c, sh in enumerate(SHIFTS):
        wc = np.where(s == 1, W[1][k, c], W[-1][k, c])
        m = wc > 0.02
        if not m.any(): continue
        d = sh
        src[m] += wc[m, None] * sample(xq[m] + NN[k[m], 0] * s[m] * d, zq[m] + NN[k[m], 1] * s[m] * d)
        wsum[m] += wc[m]
    src /= np.maximum(wsum, 1e-6)[:, None]
    # (only grass is copied: where what lies further out is pale too (a concrete pad, a path), the photo stays)
    a *= np.clip((greenness(src) - 8) / 6, 0, 1) * np.clip((132 - src.mean(1)) / 20, 0, 1)
    flat = im.reshape(-1, 3).copy()
    flat[q] = flat[q] * (1 - a[:, None]) + src * a[:, None]
    filled += int((a > 0.5).sum())
    new = flat.reshape(im.shape)
    if LOOK: looks.append((key, im, new))
    if not CHECK:
        fn = f'{OUT}/ortho/{key[0]}_{key[1]}_{key[2]}_{key[3]}.jpg'
        Image.fromarray(np.clip(new + 0.5, 0, 255).astype(np.uint8)).save(fn, quality=86)
print(f'{len(touched)} photo tiles, {filled / px / px:.0f} m2 behind the kerbs laid with the grass beside them')
if LOOK:
    os.makedirs(LOOK, exist_ok=True)
    for key, a_, b_ in looks:
        Image.fromarray(np.concatenate([a_, b_], 1).astype(np.uint8)).save(f'{LOOK}/{"_".join(map(str, key))}.jpg', quality=90)
