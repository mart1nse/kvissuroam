#!/usr/bin/env python3
"""Bare earth, stony cuts, sand and mown lawns round the Ahvenisto lap, in the ground photo and in what the wheels feel.

Martin, 23 Dec 2026, of an in-car recording of a real lap: "it shows quite nicely were bare earth is sees and to mimic this
would add a lot of realism nealry in all parts of the track". STRETCHES says where along the lap (metres driven, L or R of
the driver, metres past the tarmac's edge), what it is and how much of the grass it takes; each was read off the recording
by eye against the lap's own clock and the laser scan's banks, none of its pictures is in the repository. The mown lawn
(LAWN) is what lies between the tarmac and the rail wherever no stretch says otherwise.

What it writes, once: the lap's own tiles (public/data/hml/ortho, half a metre a dot at best: the colour and the shape; the
stones, crumbs and blades are the ground program's, FIN_EARTH in src/world/terrain.js, which knows bare earth by how little
green is in the tile's colour), the far picture with them, and the map squares' surface: bare earth is GRAVEL to the wheels
and to what grows. Then, in this order:

  python3 tools/fin/ahvenisto-earth.py            (after a bake, ahvenisto-aprons.py and ahvenisto-photo.py; refuses a
      second run, meta.json `ortho.earth`: give the lap's eight tiles and overview.jpg as ahvenisto-photo.py left them, and the
      squares 0_1.kvs and 1_1.kvs as the bake did, with --from <folder>)
  BASISU=... node tools/bake/ortho-ktx2.mjs public/data/hml/ortho && python3 tools/bake/overview-small.py public/data/hml/ortho
  python3 tools/fin/ahvenisto-grass.py

  --dry <folder>: before.jpg, after.jpg and nothing written
"""
import gzip, json, os, struct, sys
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
HML = os.path.join(ROOT, 'public/data/hml')
arg = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
dry, SRC = arg('--dry'), arg('--from') or f'{HML}/ortho'
raw_meta = open(f'{HML}/meta.json').read(); meta = json.loads(raw_meta)
if meta['ortho'].get('earth') and not dry and not arg('--from'):
    sys.exit('already done (meta.json ortho.earth): give the tiles without it with --from')

# [from m, to m, side (-1 left, 1 right), from and to past the tarmac's edge, kind, how much of it is bare, how it lies]
# how it lies: 'patch' as it comes, 'level' in streaks along the slope at one height, 'fall' in paths and washes down it
STRETCHES = [
    [205, 304, -1, 15, 36, 'soil', 0.62, 'level'],       # the hillside behind the first hairpin: earth under the trunks, in terraces
    [300, 392, -1, 1.0, 21, 'soil', 0.48, 'level'],      # the first climb: thin grass, brown streaks down to the tarmac
    [396, 484, -1, 7.5, 25, 'red', 0.8, 'patch'],        # the bare mound behind the lawn, and the paths trodden up it
    [396, 484, -1, 6.0, 25, 'sand', 0.26, 'fall'],
    [788, 922, -1, 2.2, 14, 'dry', 0.6, 'patch'],        # dry banks
    [788, 922, -1, 3.0, 14, 'soil', 0.16, 'level'],
    [976, 1019, 1, 3.4, 21, 'sand', 0.8, 'level'],       # the sandy cut with roots under the pines
    [1086, 1210, 1, 3.8, 23, 'rubble', 0.9, 'patch'],    # the big stony cut after the bridge
    [1086, 1210, 1, 5.0, 23, 'soil', 0.22, 'fall'],
    [1196, 1264, 1, 0.35, 9, 'brown', 0.88, 'patch'],    # outside the left hairpin
    [1497, 1524, 1, 0.3, 6.5, 'sand', 0.9, 'patch'],     # before the block wall
    [1524, 1616, 1, 5.0, 22, 'rubble', 0.62, 'level'],   # the rocky slope
    [1524, 1616, 1, 5.0, 22, 'soil', 0.3, 'level'],
    [1640, 1766, 1, 4.6, 27, 'red', 0.78, 'level'],      # the long red-brown slope
    [1640, 1766, 1, 6.0, 27, 'sand', 0.18, 'fall'],
    [1896, 1952, 1, 1.2, 10, 'soil', 0.42, 'level'],     # by the bridge
    [1896, 1952, -1, 1.2, 10, 'soil', 0.36, 'level'],
    [1974, 2076, 1, 3.0, 25, 'red', 0.92, 'level'],      # the big bare bank, reddish below and pale above
    [1974, 2076, 1, 9.0, 25, 'sand', 0.55, 'level'],
    [2070, 2140, 1, 0.5, 9.5, 'rubble', 0.8, 'patch'],   # the gravelly shoulder a track leads off from
    [2226, 2270, 1, 3.2, 15, 'soil', 0.72, 'level'],     # the shelves
    [2226, 2270, 1, 6.0, 15, 'rubble', 0.3, 'level'],
    [2348, 2396, 1, 3.2, 15, 'soil', 0.72, 'level'],
    [2348, 2396, 1, 6.0, 15, 'rubble', 0.34, 'level'],
    [2374, 2606, -1, 1.6, 12, 'dry', 0.62, 'patch'],     # dry banks before the board wall
    [2374, 2606, -1, 2.6, 12, 'soil', 0.2, 'level'],
    [2684, 2796, -1, 1.0, 17, 'sand', 0.94, 'patch'],    # the sand behind the last bend's kerb
]
# two colours of each kind it goes between, linear (the evening's light is warm and takes the blue: they are paler and
# greyer here than they look out there), and how uneven it is from half a metre to the next
KINDS = {
    'soil': ((0.205, 0.140, 0.086), (0.142, 0.094, 0.056), 0.26),
    'red': ((0.268, 0.160, 0.098), (0.196, 0.112, 0.066), 0.24),
    'brown': ((0.300, 0.222, 0.142), (0.225, 0.160, 0.098), 0.16),
    'sand': ((0.430, 0.345, 0.232), (0.345, 0.264, 0.168), 0.15),
    'rubble': ((0.350, 0.320, 0.276), (0.215, 0.190, 0.158), 0.36),
    'dry': ((0.300, 0.258, 0.128), (0.236, 0.206, 0.100), 0.24),
}
BARE = {'soil', 'red', 'brown', 'sand', 'rubble'}
LAWN = ((0.098, 0.152, 0.046), 0.78)                     # its colour, and how much of the photo's own goes
R = 0.3125                                               # m a cell: a tile's own dots
G0, SIZE = meta['sector']['grid0'], meta['sector']['size']
PER = {(a, b): n for a, b, n in meta['sector']['list']}
S = json.load(open(f'{ROOT}/src/world/hml/ahvenisto-shape.json')); EDGE = {-1: np.array(S['L'], 'float64'), 1: np.array(S['R'], 'float64')}
N = len(S['L'])
RAILS = json.load(open(f'{ROOT}/src/world/hml/ahvenisto-rails.json'))
every = np.concatenate([EDGE[-1], EDGE[1]])
PAD = 50.0
SQ = [k for k, n in PER.items() if n == 2 and (every[:, 0] >= G0 + k[0] * SIZE).any() and (every[:, 0] < G0 + (k[0] + 1) * SIZE).any()
      and any(((every[:, 0] >= G0 + k[0] * SIZE) & (every[:, 0] < G0 + (k[0] + 1) * SIZE) & (every[:, 1] >= G0 + k[1] * SIZE) & (every[:, 1] < G0 + (k[1] + 1) * SIZE)).tolist())]
X0, Z0 = G0 + min(k[0] for k in SQ) * SIZE, G0 + min(k[1] for k in SQ) * SIZE
W, H = [int((max(k[a] for k in SQ) - min(k[a] for k in SQ) + 1) * SIZE / R) for a in (0, 1)]
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
rng = np.random.default_rng(23)

# ---- the tiles, the heights and what is paved, over the lap's squares
img = np.zeros((H, W, 3), 'uint8'); hgt = np.zeros((H, W), 'float32'); hard = np.zeros((H, W), 'uint8'); secs = {}
for sx, sz in SQ:
    c, r, n = int((G0 + sx * SIZE - X0) / R), int((G0 + sz * SIZE - Z0) / R), int(SIZE / R)
    for i in range(2):
        for j in range(2):
            a = np.asarray(Image.open(f'{SRC}/{sx}_{sz}_{i}_{j}.jpg').convert('RGB')); m = a.shape[0]
            assert m == n // 2, (m, n)
            img[r + j * m:r + (j + 1) * m, c + i * m:c + (i + 1) * m] = a
    was = f'{SRC}/{sx}_{sz}.kvs'                          # (a second run: the square as the bake left it, kept beside the tiles)
    head = gzip.decompress(open(was if os.path.exists(was) else f'{HML}/sec/{sx}_{sz}.kvs', 'rb').read()); hn, sn, dn, nv, nt = struct.unpack('<5I', head[4:24])
    q = np.frombuffer(head, '<u2', hn * hn, 32).reshape(hn, hn).astype('float32') * meta['height']['scale'] + meta['height']['offset']
    u = ((np.arange(n) + 0.5) * R / SIZE * (hn - 1)).astype('float32')
    hgt[r:r + n, c:c + n] = cv2.remap(q, np.tile(u, (n, 1)), np.tile(u[:, None], (1, n)), cv2.INTER_LINEAR)
    s = np.frombuffer(head, 'uint8', sn * sn, 32 + hn * hn * 2).reshape(sn, sn)
    hard[r:r + n, c:c + n] = cv2.resize(np.isin(s, (1, 4)).astype('uint8'), (n, n), interpolation=cv2.INTER_NEAREST)
    secs[(sx, sz)] = (head, hn, sn)
px = lambda p: np.stack([(np.asarray(p)[:, 0] - X0) / R, (np.asarray(p)[:, 1] - Z0) / R], -1)
fill = lambda ring, im: cv2.fillPoly(im, [np.round(px(ring) * 16).astype('int32')], 1, shift=4)
V = json.load(open(f'{HML}/vectors.json'))
for a in V['areas']:
    o = np.array(a['outer'], float)
    if o[:, 0].min() < X0 + W * R and o[:, 0].max() > X0 and o[:, 1].min() < Z0 + H * R and o[:, 1].max() > Z0:
        t = np.zeros((H, W), 'uint8'); fill(o, t)
        for h in a.get('holes', []):
            k = np.zeros((H, W), 'uint8'); fill(h, k); t[k > 0] = 0
        hard |= t
for i in range(N): fill([EDGE[-1][i], EDGE[-1][(i + 1) % N], EDGE[1][(i + 1) % N], EDGE[1][i]], hard)
hard = hard > 0

# ---- noise: a sheet that repeats, read at any size and along any two directions
sheet = cv2.GaussianBlur(np.tile(rng.standard_normal((512, 512)).astype('float32'), (3, 3)), (0, 0), 2.2)[512:1024, 512:1024]; sheet /= sheet.std()
def nz(u, v, seed=0):                                    # (u, v in the noise's own spans: about one wave a unit)
    return cv2.remap(sheet, ((u * 8 + seed * 37.7) % 512).astype('float32'), ((v * 8 + seed * 91.3) % 512).astype('float32'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
srt = np.sort(sheet.ravel()); level = lambda c: float(srt[int((1 - min(max(c, 0.0), 0.999)) * (srt.size - 1))])        # (over it lies that share)


# every cell within d1 of a stretch's edge line: its box, metres along the lap and metres past the edge
def along(m0, m1, side, far):
    k = np.arange(m0 // 2 - 2, m1 // 2 + 3); a, b = EDGE[side][k % N], EDGE[-side][k % N]
    lo, hi = a.min(0) - far - 2, a.max(0) + far + 2
    c0, r0 = max(0, int((lo[0] - X0) / R)), max(0, int((lo[1] - Z0) / R)); c1, r1 = min(W, int((hi[0] - X0) / R) + 1), min(H, int((hi[1] - Z0) / R) + 1)
    x = X0 + (np.arange(c0, c1) + 0.5) * R; z = Z0 + (np.arange(r0, r1) + 0.5) * R; gx, gz = np.meshgrid(x, z)
    best = np.full(gx.shape, 1e9); m = np.zeros(gx.shape); d = np.full(gx.shape, -1e3)
    for q in range(len(k) - 1):
        p, e = a[q], a[q + 1] - a[q]; L2 = max(1e-6, e @ e); n = p - b[q]; n = n - e * (n @ e) / L2; n /= np.hypot(*n)
        t = np.clip(((gx - p[0]) * e[0] + (gz - p[1]) * e[1]) / L2, 0, 1); ox, oz = gx - p[0] - e[0] * t, gz - p[1] - e[1] * t; o = np.hypot(ox, oz)
        w = o < best; best[w] = o[w]; m[w] = ((k[q] + t) * 2)[w]; d[w] = (o * np.sign(ox * n[0] + oz * n[1]))[w]
    return (slice(r0, r1), slice(c0, c1)), m, d, gx, gz


lin = (img.astype('float32') / 255) ** 2.2
new = lin.copy(); bare = np.zeros((H, W), 'float32'); done = np.zeros((H, W), 'float32')
# ---- the lawn: to a metre short of the rail, or 6.5 m where none stands near, ragged at its far side
rail = {-1: np.full(N, 99.0), 1: np.full(N, 99.0)}
for run in RAILS['runs']:
    for x, z in np.array([p[:2] for p in run['pts']], float):
        for side in (-1, 1):
            o = np.hypot(*(EDGE[side] - (x, z)).T); i = int(o.argmin()); n = EDGE[side][i] - EDGE[-side][i]; n /= np.hypot(*n)
            if o[i] < 16 and (np.array([x, z]) - EDGE[side][i]) @ n > 0:
                for q in range(-3, 4): rail[side][(i + q) % N] = min(rail[side][(i + q) % N], o[i])
turn = np.zeros(N)                                       # (over 0 where the lap bends right: the inside is the right then)
mid = (EDGE[-1] + EDGE[1]) / 2; way = np.unwrap(np.arctan2(*(np.roll(mid, -4, 0) - np.roll(mid, 4, 0)).T[::-1])); turn = ndi.uniform_filter1d(np.roll(way, -5) - np.roll(way, 5), 15, mode='wrap'); turn[:12] = turn[12]; turn[-12:] = turn[-13]
for side in (-1, 1):
    out = np.where(rail[side] < 90, np.clip(rail[side] - 0.8, 1.5, 11), 6.5)
    inside = ss(0.12, 0.3, turn * side); out = np.where(rail[side] < 90, out, out + 7.5 * inside); out = ndi.gaussian_filter1d(out, 3, mode='wrap')
    for m0 in range(0, N * 2, 100):
        box, m, d, gx, gz = along(m0, m0 + 100, side, 20)
        o = np.interp(m, np.arange(N) * 2, out, period=N * 2)
        w = ss(-0.3, 0.2, d) * (1 - ss(o - 1.0, o + 1.0, d + 0.8 * nz(gx / 5, gz / 5))) * (m >= m0) * (m < m0 + 100)
        fresh = np.maximum(w * (1 - done[box]), 0); done[box] = np.maximum(done[box], w)
        own = lin[box] @ np.array([0.2126, 0.7152, 0.0722], 'float32'); green = ss(0.05, 0.2, (lin[box][..., 1] - (lin[box][..., 0] + lin[box][..., 2]) / 2) / np.maximum(own, 0.01))
        # (a sandy place the photo shows itself stays half sand)
        c = np.array(LAWN[0], 'float32') * (1 + 0.10 * nz(gx / 1.1, gz / 1.1, 3) + 0.10 * nz(gx / 13, gz / 13, 4))[..., None].clip(0.6, 1.5)
        k = (fresh * LAWN[1] * (0.45 + 0.55 * green))[..., None].astype('float32'); new[box] = new[box] * (1 - k) + c * k
# ---- the stretches, one over the other
area = {}
for q, (m0, m1, side, d0, d1, kind, cover, lie) in enumerate(STRETCHES):
    box, m, d, gx, gz = along(m0, m1, side, d1 + 4); y = hgt[box]
    big = nz(gx / 6, gz / 6, q); fine = nz(gx / 1.3, gz / 1.3, q + 40)
    w = ss(m0 - 5, m0 + 6, m + 4 * big) * (1 - ss(m1 - 6, m1 + 5, m + 4 * big))
    near = 0.35 + 0.18 * d0                              # (hard by the tarmac the edge is sharper than up on a bank)
    w *= ss(d0 - near, d0 + near, d + min(1.4, 0.3 * d0) * big + 0.25 * fine * min(1, d0)) * (1 - ss(d1 - 3, d1 + 3, d + 2.2 * big))
    if lie == 'level': n = 0.75 * nz(m / 9, y / 0.75, q + 7) + 0.45 * big + 0.42 * fine
    elif lie == 'fall': n = 0.8 * nz(m / 1.9 + 0.25 * big, d / 11, q + 7) + 0.3 * big + 0.4 * fine
    else: n = 0.75 * big + 0.3 * nz(gx / 2.6, gz / 2.6, q + 9) + 0.42 * fine
    t = level(cover); w *= ss(t - 0.4, t + 0.4, n / 0.97)
    a, b, rough = KINDS[kind]; a, b = np.array(a), np.array(b)
    tone = np.clip(0.5 + 0.34 * nz(gx / 4.2, gz / 4.2, q + 19) + (0.3 * nz(m / 12, y / 0.5, q + 23) if lie == 'level' else 0.2 * fine), 0, 1)[..., None]
    c = (a * (1 - tone) + b * tone) * np.exp(rough * (0.6 * fine + 0.6 * nz(gx / 0.7, gz / 0.7, q + 61)))[..., None]
    if kind == 'dry': w = w * 0.85
    k = w[..., None].astype('float32'); new[box] = new[box] * (1 - k) + c.astype('float32') * k
    bare[box] = np.maximum(bare[box], w) if kind in BARE else bare[box]
    area[q] = float((w * ~hard[box]).sum() * R * R)
keep = cv2.GaussianBlur(hard.astype('float32'), (0, 0), 0.9)[..., None]          # (tarmac stays as it is)
new = new * (1 - keep) + lin * keep; bare *= 1 - keep[..., 0]
out = (np.clip(new, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype('uint8')
for q, v in area.items(): print(f'  {STRETCHES[q][0]:5} to {STRETCHES[q][1]:4} m {"R" if STRETCHES[q][2] > 0 else "L"}  {STRETCHES[q][5]:7}{v:6.0f} m2')
print(f'bare ground {(bare > 0.55).sum() * R * R:.0f} m2, lawn {(done > 0.5).sum() * R * R:.0f} m2')
if dry:
    os.makedirs(dry, exist_ok=True); cv2.imwrite(f'{dry}/before.jpg', img[..., ::-1]); cv2.imwrite(f'{dry}/after.jpg', out[..., ::-1]); np.save(f'{dry}/bare.npy', (bare * 255).astype('uint8'))
    json.dump({'x0': X0, 'z0': Z0, 'r': R}, open(f'{dry}/frame.json', 'w'))
    sys.exit()

# ---- into the tiles, the far picture and the squares' surface
for sx, sz in SQ:
    c, r, m = int((G0 + sx * SIZE - X0) / R), int((G0 + sz * SIZE - Z0) / R), int(SIZE / R / 2)
    for i in range(2):
        for j in range(2):
            Image.fromarray(out[r + j * m:r + (j + 1) * m, c + i * m:c + (i + 1) * m]).save(f'{HML}/ortho/{sx}_{sz}_{i}_{j}.jpg', quality=88)
    head, hn, sn = secs[(sx, sz)]; o = 32 + hn * hn * 2; k = int(SIZE / R)
    s = np.frombuffer(head, 'uint8', sn * sn, o).reshape(sn, sn).copy()
    b = cv2.resize(bare[r:r + k, c:c + k], (sn, sn), interpolation=cv2.INTER_AREA)
    s[(b > 0.55) & (s == 0)] = 2
    with open(f'{HML}/sec/{sx}_{sz}.kvs', 'wb') as f: f.write(gzip.compress(head[:o] + s.tobytes() + head[o + sn * sn:], 9, mtime=0))
C = meta['coarse']; far = f'{arg("--from") or HML + "/ortho"}/overview.jpg'; a = np.asarray(Image.open(far if os.path.exists(far) else f'{HML}/ortho/overview.jpg').convert('RGB')).copy()
s = (C['x1'] - C['x0']) / a.shape[1]; d = np.abs(out.astype('float32') - img).max(-1)
small = lambda v: cv2.GaussianBlur(v, (0, 0), s / R / 2.5)
mx, mz = np.meshgrid((((np.arange(a.shape[1]) + 0.5) * s + C['x0'] - X0) / R - 0.5).astype('float32'), (((np.arange(a.shape[0]) + 0.5) * s + C['z0'] - Z0) / R - 0.5).astype('float32'))
q = cv2.remap(small(out), mx, mz, cv2.INTER_LINEAR); w = cv2.remap(small(np.clip(d / 6, 0, 1)), mx, mz, cv2.INTER_LINEAR, borderValue=0)[..., None]
Image.fromarray((a * (1 - w) + q * w + 0.5).clip(0, 255).astype('uint8')).save(f'{HML}/ortho/overview.jpg', quality=85)
if not meta['ortho'].get('earth'):
    open(f'{HML}/meta.json', 'w').write(raw_meta.replace('"ortho": {', '"ortho": {"earth": 1, ', 1).replace('"ortho":{', '"ortho":{"earth":1,', 1))
