#!/usr/bin/env python3
"""What the air photo shows of the Audru circuit's surface, for src/world/prn/audru.js to lay on the lap's own edges.

  python3 tools/race/audru-dress.py <mosaic.npy>     -> src/world/prn/audru-dress.json (its "walls" are kept)
                                                        public/data/prn/audru/tarmac-0.jpg ... tarmac-7.jpg

The mosaic is the Land Board's air photo (WMS fotokaart, layer EESTIFOTO) of world x -352..416, z -232..664 at
0.125 m a pixel (Pärnu's frame: x = E - 526300, z = 6473800 - N), as a numpy array of rows from the north.
The lap (src/race/audru.json, built by tools/race/build-audru.py from the same photo) already has smooth edges at
the white lines, the same width either side. The photo is unwrapped along the lap (a strip 0.2 m a pixel: along the
lap down the picture, across it from side -1 to side +1) and read there:
  tarmac  the photo's own tarmac as grey pictures, STRIPS of them end to end round the lap (Martin 5 Dec 2026: "no
          often repeating patterns on the ground ... make it complex and real looking"): the darker new patches, the
          rubbered line, the tyre marks, the grid's boxes and the painted lines inside the track are the real ones.
          Grass, kerbs and the edge lines are taken out of it (the game lays crisp ones), and so are cars and their shadows
  open    per side, 1 where the asphalt goes on past the edge (a link road's mouth, the pit straight): no edge line
  kerbs   runs of blue and white kerb outside an edge: side, first lap point, count, width, and `p`, the kerb's own
          stripes read off the photo every half metre (1 white, 0 blue); the flag's bands
          (blue, black, white) are read by tools/race/audru-kerbflag.py, run after audru-hand.py
  verge   per side how far the grass goes on from the edge (m): where the grass's fine blades are laid
"""
import json, sys, os
import numpy as np
from scipy import ndimage
from PIL import Image

X0, Z0, RES = -352.0, -232.0, 0.125
PX, STEP = 10, 0.2              # pixels of the strip per lap point (2 m), metres a pixel
HALF, FAR = 8.8, 14.0           # m either side in a tarmac picture; m either side read
STRIPS = 8
GREY = 104                      # the tarmac's middle grey in the pictures
WIDER = 0.1                     # m each kerb is laid wider than the paint the photo shows, out into the grass (Martin 6 Dec 2026: 0.3;
                                # 7 Dec 2026: "make the kerb narrower again, lets say by 20cm")
HERE = os.path.dirname(os.path.abspath(__file__))
m = np.load(sys.argv[1])
H, W = m.shape[:2]
lap = json.load(open(os.path.join(HERE, '../../src/race/audru.json')))
P = np.array(lap['pts'], float)[:, :2]; HW = np.array(lap['hw'], float)
N = len(P)
T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
T /= np.linalg.norm(T, axis=1)[:, None]
NL = np.stack([T[:, 1], -T[:, 0]], 1)
mi = m.astype(np.int16)

def px(q):
    return mi[np.clip(((q[..., 1] - Z0) / RES).astype(int), 0, H - 1), np.clip(((q[..., 0] - X0) / RES).astype(int), 0, W - 1)]

# ---- the photo unwrapped: U[along, across, rgb], along = lap point * PX, across d = -FAR .. FAR
ds = np.arange(-FAR, FAR + 1e-6, STEP); C = len(ds); M = N * PX
ai = np.arange(M) / PX
i0 = ai.astype(int) % N; i1 = (i0 + 1) % N; tt = (ai - ai.astype(int))[:, None]
Pc = P[i0] * (1 - tt) + P[i1] * tt; Nc = NL[i0] * (1 - tt) + NL[i1] * tt
hw = HW[i0] * (1 - tt[:, 0]) + HW[i1] * tt[:, 0]
q = Pc[:, None, :] + Nc[:, None, :] * ds[None, :, None]
U = np.stack([ndimage.map_coordinates(m[..., c].astype(np.float32), [(q[..., 1] - Z0) / RES, (q[..., 0] - X0) / RES], order=1, mode='nearest') for c in range(3)], -1)
lum = U.mean(-1); D = np.abs(ds)[None, :]
inside = D < (hw[:, None] - 1.5)
base = np.array([np.median(lum[a][inside[a]]) for a in range(M)])                 # the tarmac's own light at each place along
base = ndimage.median_filter(np.concatenate([base[-200:], base, base[:200]]), 151)[200:-200]
tint = np.array([np.median((U[a, :, 2] - U[a, :, 0])[inside[a]]) for a in range(M)])
tint = ndimage.median_filter(np.concatenate([tint[-200:], tint, tint[:200]]), 151)[200:-200]
r, g, b = U[..., 0], U[..., 1], U[..., 2]
grass = ((r - g) > 7) & ((r - b) > 30)
white = (~grass) & (lum - base[:, None] > 26)
blue = (~grass) & (~white) & (((b - r) - tint[:, None]) > 9) & (lum > base[:, None] - 40)

def ringf(v, fn, pad):
    return fn(np.concatenate([v[-pad:], v, v[:pad]]))[pad:-pad]

def runs(mask, least):
    n = len(mask)
    if mask.all(): return [(0, n)]
    k = int(np.argmin(mask)); res = []; j = 0
    while j < n:
        if mask[(k + j) % n]:
            a = j
            while j < n and mask[(k + j) % n]: j += 1
            if j - a >= least: res.append(((k + a) % n, j - a))
        else: j += 1
    return res

# ---- past each edge: more asphalt (a mouth), grass, or a kerb
Dd = np.arange(-0.3, 4.0, 0.125)
ALONG = np.array([-0.5, -0.25, 0, 0.25, 0.5])
open_ = {}
for s in (1, -1):
    op = np.zeros(N, int)
    for i in range(N):
        qq = P[i][None, None, :] + (s * NL[i])[None, None, :] * (HW[i] + Dd)[:, None, None] + T[i][None, None, :] * ALONG[None, :, None]
        c = np.median(px(qq), axis=1)
        rr, gg, bb = c[:, 0], c[:, 1], c[:, 2]
        l = (rr + gg + bb) / 3
        inner = px(P[i][None, :] + (s * NL[i])[None, :] * (HW[i] - np.arange(1.0, 3.0, 0.125))[:, None]).astype(float)
        tn = np.median(inner[:, 2] - inner[:, 0]); b0 = np.median(inner.mean(1))
        gr = ((rr - gg) > 7) & ((rr - bb) > 30)
        wh = (~gr) & (l - b0 > 28)
        bl = (~gr) & (~wh) & ((bb - rr) - tn > 9) & (l > b0 - 25)
        pt = wh | bl
        wall = (l < b0 - 55)[8:].sum() >= 3                           # (a black band within 4 m: the pit wall and its shadow, 2 m past the line)
        op[i] = int(gr[8:].mean() < 0.3 and pt[8:].mean() < 0.3 and not wall)      # asphalt on from 0.7 m past the edge
    op = ndimage.binary_opening(np.concatenate([op[-4:], op, op[:4]]).astype(bool), np.ones(3))[4:-4]
    open_[s] = op.astype(int)

# the kerbs: paint outside the edge that changes colour along the track (white, blue, white ...), not grass
kerbs = []
rows = np.arange(M)
for s in (1, -1):
    band = [np.clip(np.round((s * (hw + o) + FAR) / STEP).astype(int), 0, C - 1) for o in (0.3, 0.5, 0.7, 0.9)]
    pw = np.mean([white[rows, c] for c in band], 0); pb = np.mean([blue[rows, c] for c in band], 0); pg = np.mean([grass[rows, c] for c in band], 0)
    bl = np.mean([lum[rows, c] for c in band], 0)
    paint = ((pw + pb) >= 0.5) & (pg < 0.5)
    k = 25                                                         # 5 m either way
    frac = ringf(paint.astype(float), lambda v: ndimage.uniform_filter1d(v, 2 * k + 1), k)
    mean = ringf(bl, lambda v: ndimage.uniform_filter1d(v, 2 * k + 1), k)
    sd = np.sqrt(np.maximum(0, ringf(bl * bl, lambda v: ndimage.uniform_filter1d(v, 2 * k + 1), k) - mean * mean))
    anyb = ringf(pb, lambda v: ndimage.maximum_filter1d(v, 2 * k + 1), k) > 0.4
    kb = (frac >= 0.45) & (((sd >= 12) & anyb) | (sd >= 20))
    # (and where the squares are too worn or too dark to read as white or blue: no grass in the band and light and dark
    # taking turns along it within 3 m either way. Half of each kerb's length was left to the photo alone, and to the
    # map's grass under it: Martin 5 Dec 2026, "it might be the kerbs but they are not painted as such perhaps")
    k3 = 15
    hardf = ringf((pg < 0.5).astype(float), lambda v: ndimage.uniform_filter1d(v, 2 * k3 + 1), k3)
    m3 = ringf(bl, lambda v: ndimage.uniform_filter1d(v, 2 * k3 + 1), k3)
    sd3 = np.sqrt(np.maximum(0, ringf(bl * bl, lambda v: ndimage.uniform_filter1d(v, 2 * k3 + 1), k3) - m3 * m3))
    kb |= (hardf >= 0.7) & (sd3 >= 18)
    kb = ringf(kb, lambda v: ndimage.binary_opening(ndimage.binary_closing(v, np.ones(30)), np.ones(30)), 60)      # gaps under 6 m closed
    # (how far out the paint goes)
    ext = np.zeros(M)
    for o in np.arange(0.3, 2.01, 0.2):
        c = np.clip(np.round((s * (hw + o) + FAR) / STEP).astype(int), 0, C - 1)
        ext = np.where((white[rows, c] | blue[rows, c]) & (ext >= o - 0.45), o + 0.1, ext)
    for a, n in runs(kb, 40):
        a2 = int(np.ceil(a / PX)) % N; n2 = int((a + n) // PX - np.ceil(a / PX))
        if n2 < 4: continue
        if open_[s][[(a2 + d) % N for d in range(n2)]].mean() > 0.5: continue        # (paint round a link road's corner)
        idx = [(a2 * PX + d) % M for d in range(n2 * PX)]
        e = ext[idx]; wd = float(np.clip(np.median(e[e > 0.3]) if (e > 0.3).any() else 0.9, 0.7, 1.5))
        # the stripes: white or not every half metre (the middle of five readings 0.1 m apart ... 0.2 m)
        w = (bl[idx] - base[idx] > 22).astype(float)
        w = ndimage.median_filter(w, 5, mode='nearest')
        pat = ''.join('1' if w[j:j + 3].mean() >= 0.5 else '0' for j in range(0, len(w), 3))     # every 0.6 m
        kerbs.append({'s': s, 'a': a2, 'n': n2, 'w': round(wd + WIDER, 2), 'p': pat})

# ---- the verge: how far the grass goes on from each edge (m, at most VERGE)
VERGE = 16.0
D2 = np.arange(0.2, VERGE + 1.0, 0.25)
verge = {}
for s in (1, -1):
    v = np.zeros(N)
    for i in range(N):
        c = px(P[i][None, :] + (s * NL[i])[None, :] * (HW[i] + D2)[:, None]).astype(int)
        rr, gg, bb = c[:, 0], c[:, 1], c[:, 2]
        gr = ((rr - gg) > 4) & ((rr - bb) > 24) & ((rr + gg + bb) > 240)       # (not tarmac, not a shadowed ditch or a tyre wall)
        k = 6                                                               # (the first metre and a half may be paint or dirt)
        while k + 4 <= len(D2) and gr[k:k + 4].mean() >= 0.5: k += 1
        v[i] = 0.0 if k <= 8 else min(VERGE, D2[k - 1])
    ringv = np.concatenate([v[-6:], v, v[:6]])
    v = ndimage.uniform_filter(ndimage.minimum_filter(ringv, 7), 5)[6:-6]
    verge[s] = np.where(v < 2.0, 0, v).round(1)

# ---- the tarmac's pictures
c0 = int(round((FAR - HALF) / STEP)); cols = int(round(2 * HALF / STEP))
dt = (np.arange(cols) + 0.5) * STEP - HALF                                 # the middle of each column
ci = (dt + FAR) / STEP
tone = np.stack([np.interp(ci, np.arange(C), lum[a]) for a in range(M)]) / base[:, None]
grs = np.stack([np.interp(ci, np.arange(C), grass[a].astype(float)) for a in range(M)]) > 0.3
Dt = np.abs(dt)[None, :]
# what is not the tarmac itself: past the edge line's inner side, grass anywhere; filled across from the tarmac beside it
out = (Dt > (hw[:, None] - 0.5)) | grs
# cars and their shadows (not the long new patches, not the lines): small spots much darker or lighter than the tarmac,
# outside the starting grid (its boxes and numbers are paint)
spot = ((tone < 0.62) | (tone > 1.3)) & ~out
lab, n = ndimage.label(spot)
sl = ndimage.find_objects(lab)
gridz = lambda a: (a / PX > N - 60) or (a / PX < 8)
for k, o in enumerate(sl):
    if o[0].stop - o[0].start < 35 and o[1].stop - o[1].start > 3 and not gridz(o[0].start):
        out[o][lab[o] == k + 1] = True
# the Land Board's watermark, small black letters printed over the photo every so often: many thin black strokes close
# together (a tyre mark is one faint stroke); the strokes are taken out, what is round them stays
hp = ndimage.median_filter(tone, 9, mode='wrap') - tone
stroke = (hp > 0.2) & ~out
dense = ndimage.uniform_filter(stroke.astype(np.float32), 21, mode='wrap') > 0.06
text = ndimage.binary_dilation(stroke & dense, iterations=2) & ~np.array([[gridz(a)] for a in range(M)])
out |= text
# the gantry over the track 10 m past the line is in the photo as a white beam and its shadow: the tarmac of the next
# 6 m is laid there turned round
g0, g1 = 38, 66
tone[g0:g1] = tone[g1:g1 + (g1 - g0)][::-1]; out[g0:g1] = out[g1:g1 + (g1 - g0)][::-1]
tone[out] = np.nan
idxn = ndimage.distance_transform_edt(np.isnan(tone), return_distances=False, return_indices=True, sampling=(3.0, 1.0))   # (across first)
tone = tone[tuple(idxn)]
tone = ndimage.gaussian_filter(tone, (0.9, 0.6), mode='wrap')        # (the photo's own pixel noise, not the tarmac's)
tone = np.clip(1 + (tone - 1) * 1.2, 0.4, 2.2)
img = np.clip(GREY * tone, 0, 255).astype(np.uint8)
dstd = os.path.join(HERE, '../../public/data/prn/audru')
if os.environ.get('TARMAC'): os.makedirs(dstd, exist_ok=True)
per = N // STRIPS
if os.environ.get('TARMAC'): assert per * STRIPS == N, 'the lap\'s points do not divide into the strips: change STRIPS'
ring = np.concatenate([img, img[:1]])
size = 0
# (not laid in the game: Martin 5 Dec 2026 "remove the tarmac layer ... just leave the initial tarmac". Written only
# when asked for with TARMAC=1, to look at)
for k in range(STRIPS if os.environ.get('TARMAC') else 0):
    f = os.path.join(dstd, f'tarmac-{k}.jpg')
    Image.fromarray(ring[k * per * PX:(k + 1) * per * PX + 1]).save(f, quality=90)
    size += os.path.getsize(f)

dst = os.path.join(HERE, '../../src/world/prn/audru-dress.json')
old = json.load(open(dst)) if os.path.exists(dst) else {}
res = {'openL': open_[1].tolist(), 'openR': open_[-1].tolist(), 'vergeL': verge[1].tolist(), 'vergeR': verge[-1].tolist(), 'kerbs': kerbs, 'walls': old.get('walls', [])}
json.dump(res, open(dst, 'w'), separators=(',', ':'))
print('verge m2', int((verge[1].sum() + verge[-1].sum()) * 2), 'kerbs', len(kerbs), 'm', sum(k['n'] for k in kerbs) * 2, '· open', int(open_[1].sum() * 2), int(open_[-1].sum() * 2), 'm · pictures', STRIPS, 'x', cols, 'x', per * PX + 1, size // 1024, 'KB ·', os.path.getsize(dst) // 1024, 'KB')
if len(sys.argv) > 2:                                # a look: the unwrapped photo with the edges and kerbs found, the pictures beside it
    V = U.astype(np.uint8).copy()
    for s in (1, -1):
        V[rows, np.clip(np.round((s * hw + FAR) / STEP).astype(int), 0, C - 1)] = (255, 0, 255)
    for k in kerbs:
        for j in range(k['n'] * PX):
            a = (k['a'] * PX + j) % M; c = int(round((k['s'] * (hw[a] + 2.4) + FAR) / STEP)); V[a, c:c + 2] = (0, 255, 0) if k['p'][min(len(k['p']) - 1, j // 3)] == '1' else (0, 90, 255)
    G = np.zeros((M, C, 3), np.uint8); G[:, c0:c0 + cols] = img[:, :, None]
    both = np.concatenate([V, G], 1).transpose(1, 0, 2)
    CH = 200 * PX; parts = [both[:, a:a + CH] for a in range(0, M, CH)]
    for n in range(0, len(parts), 2):
        pp = parts[n:n + 2]; cv = np.zeros((len(pp) * (2 * C + 8), CH, 3), np.uint8)
        for j, p_ in enumerate(pp): cv[j * (2 * C + 8):j * (2 * C + 8) + 2 * C, :p_.shape[1]] = p_
        Image.fromarray(cv).save(f'{sys.argv[2]}-{n // 2}.jpg', quality=88)
