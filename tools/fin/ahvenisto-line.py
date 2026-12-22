"""Ahvenisto's worn racing line, tyre marks and where they lead (Martin, 22 Dec 2026: "list the 10 things that would make
the whole track experience more life-like ... tackle any part of the surface (tarmac grass, everything)"; his photos: a
dark rubbered groove against pale tarmac, long curved marks across it, doughnuts on the wide places).

  python3 tools/fin/ahvenisto-line.py            writes public/data/hml/ahvenisto-line.json and ahvenisto-gloss.png

No laps are logged there yet (the city is hidden), so the drives are made up here: the line of least bend between the
road's edges, driven by DRIVES cars that each keep it a little differently, brake as late as their grip allows, sometimes
with the wheels locked, and some of them sliding out of the bends. They go through the other laps' own bake
(tools/race/lap-line-bake.py: the wheels' wear summed, the slides as ribbons), so the game draws them as it draws every
lap's line (src/race/lapline.js). Added to those: from the bends where cars have hit the barriers (tools/fin/
ahvenisto-hits.mjs, the places the page bends the rail at) a pair of marks from the road to the barrier, doughnuts on the
drift loop, the paddock's bare end and the first hairpin's run-off, and long arcs round the drift loop. When real laps have
been driven there, give that bake the city's own drives and leave the made up ones out.
The gloss picture is as Tallinn's (tools/race/toome-gloss.py): red where nothing is worn, so the tarmac's thin mirror and
gloss can be less on the line (DAMP_PIC in src/main.js). Seeded: the same input gives the same files.
"""
import base64, importlib.util, json, math, os, subprocess, sys
import numpy as np
from scipy.optimize import lsq_linear
from scipy.sparse import coo_matrix, vstack
from PIL import Image, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../')
sys.argv = ['lap-line-bake.py', 'ahvenisto']
spec = importlib.util.spec_from_file_location('bake', ROOT + 'tools/race/lap-line-bake.py')
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
RND = np.random.default_rng(1967)
DRIVES = 48
G0 = (-500.0, -110.0, 720.0)             # the gloss picture's corner and width (m), 1024 px wide, its height GH of that
GH = 0.75
MARK_TOP = 0.62                           # (a mark's most, of the bake's 0..1)

S = np.arange(0, B.LEN, 1.0); M = len(S)
cx, cz = B.centre(S); C = np.c_[cx, cz]
T = np.roll(C, -3, 0) - np.roll(C, 3, 0); T /= np.hypot(*T.T)[:, None]; NR = np.c_[-T[:, 1], T[:, 0]]     # (right of the way it is driven)
hw = np.interp(S, B.SS[:-1], B.HW)


def smooth(a, sigma):
    return B.blur1(a, sigma, 1.0, 0, True)


def line(room):
    """the line of least bend with `room` metres kept to each edge: offsets right of the middle"""
    i = np.arange(M); D2 = coo_matrix((np.r_[np.ones(M), -2 * np.ones(M), np.ones(M)], (np.r_[i, i, i], np.r_[(i - 6) % M, i, (i + 6) % M]))).tocsr()
    A = []; b = []
    for k in range(2):
        A.append(D2 @ coo_matrix((NR[:, k], (i, i))).tocsr()); b.append(-(D2 @ C[:, k]))
    A.append(0.02 * coo_matrix((np.ones(M), (i, i))).tocsr()); b.append(np.zeros(M))
    lim = np.maximum(0.3, hw - room)
    return smooth(lsq_linear(vstack(A).tocsr(), np.concatenate(b), (-lim, lim), max_iter=60, lsmr_tol='auto').x, 3.0)


def bend(x, z):
    a = np.unwrap(np.arctan2(np.roll(x, -4) - np.roll(x, 4), -(np.roll(z, -4) - np.roll(z, 4))))
    k = np.gradient(a); k[:2] = k[2]; k[-2:] = k[-3]
    return smooth(k, 3.0)


def speeds(k, ay, ax, ab):
    v = np.minimum(62.0, np.sqrt(ay / np.maximum(np.abs(k), 1e-4)))
    for _ in range(2):
        for i in range(M): v[i] = min(v[i], math.sqrt(v[i - 1] ** 2 + 2 * ax))
        for i in range(M - 1, -1, -1): v[i] = min(v[i], math.sqrt(v[(i + 1) % M] ** 2 + 2 * ab))
    return v


base = line(1.25)
k0 = bend(C[:, 0] + NR[:, 0] * base, C[:, 1] + NR[:, 1] * base)
turny = np.clip(smooth(np.abs(k0), 12) / 0.02, 0, 1)               # (1 in a bend, 0 on a straight)
CARN = [c for c in B.CARS if c not in ('rocket', 'bus')]


def drive(n):
    wob = smooth(RND.normal(0, 1, M), 28); wob /= wob.std()
    near = (RND.normal(0, 0.35) + 0.45 * wob) * (1.9 - 1.35 * turny)
    d = np.clip(base + near, -(hw - 1.0), hw - 1.0); d = smooth(d, 2.0)
    x = C[:, 0] + NR[:, 0] * d; z = C[:, 1] + NR[:, 1] * d
    k = bend(x, z); ay = RND.uniform(7.5, 11); v = speeds(k, ay, RND.uniform(2.5, 4.5), RND.uniform(6.5, 9))
    dv = (np.roll(v, -1) ** 2 - v ** 2) / 2
    brake = dv < -3.5
    yaw = np.unwrap(np.arctan2(np.roll(x, -2) - np.roll(x, 2), -(np.roll(z, -2) - np.roll(z, 2))))
    skid = np.zeros(M); slip = np.zeros(M)
    # the bends: where the road turns most, 30 m apart
    a = np.abs(k); tops = [i for i in range(M) if a[i] > 0.012 and a[i] == a[np.arange(i - 30, i + 31) % M].max()]
    for i in tops:
        if RND.random() < 0.16:                                     # wheels locked into it
            j = i
            while not brake[j % M] and i - j < 70: j -= 1
            if i - j < 70:
                L = int(RND.uniform(10, 34)); at = np.arange(j - L, j) % M
                skid[at] = np.maximum(skid[at], RND.uniform(0.5, 0.85) * np.sin(np.linspace(0, np.pi, L)) ** 0.5)
        if RND.random() < 0.34 * min(1, a[i] / 0.03 + 0.3):         # sliding out of it
            L = int(RND.uniform(16, 46)); at = np.arange(i + int(RND.uniform(-8, 8)), i + 200)[:L] % M
            w = np.sin(np.linspace(0, np.pi, L)) ** 0.7
            skid[at] = np.maximum(skid[at], RND.uniform(0.45, 0.95) * w); slip[at] += np.sign(k[i]) * math.radians(RND.uniform(4, 16)) * w
    # (every STEP metres, closed)
    q = np.arange(0, M, B.STEP); i0 = q.astype(int) % M; f = q - np.floor(q); i1 = (i0 + 1) % M
    at = lambda u: u[i0] * (1 - f) + u[i1] * f
    yw = at(np.where(True, yaw + slip, 0)); yw[i1 == 0] = yaw[-1]
    D = np.c_[at(x), at(z), yw, 0 * q, at(skid), 0 * q + 6, 0 * q + 6, brake[i0] * 1.0, 0 * q + 1, np.maximum(at(v), 10)]
    return {'id': n, 'car': CARN[int(RND.integers(len(CARN)))], 'at': '2026-12-22', 'D': D, 'hint': (q / 1.0)}


# the bake's own steps with these drives: their samples as they are, and each known by how far along the lap it is (the
# lap crosses itself, and the nearest road there is not always the one driven)
HINT = [None]
def redraw(D, _): return D
def frames(r): HINT[0] = r['hint']; return r['D'], 1.0
def to_lap(x, z, hint=None):
    i = np.clip(np.searchsorted(B.SS, np.mod(HINT[0], B.LEN), 'right') - 1, 0, B.N - 1); best = None
    for o in range(-3, 4):
        j = (i + o) % B.N; ex = x - B.P[j, 0]; ez = z - B.P[j, 1]; sx, sz, sl = B.SEG[j, 0], B.SEG[j, 1], B.SL[j]
        t = np.clip((ex * sx + ez * sz) / sl ** 2, 0, 1); ax = ex - t * sx; az = ez - t * sz; e2 = ax * ax + az * az
        got = (e2, B.SS[j] + t * sl, ax * -sz / sl + az * sx / sl, j)
        if best is None: best = [np.array(g) for g in got]
        else:
            m = e2 < best[0]
            for b, g in zip(best, got): b[m] = g[m]
    return best[1], best[2], best[3]
B.redraw, B.frames, B.to_lap = redraw, frames, to_lap
runs = [drive(n) for n in range(DRIVES)]
W, used, marks, meta, cover = B.merge(runs)
print(f'{len(used)} drives, {len(marks)} slides')
marks = B.pick(marks, meta, W.shape[0], cover)

band, top = B.band(W)
rs = np.arange(0, B.LEN, B.OS); cs = np.arange(-B.E, B.E + 1e-6, B.OD); gj = (cs + B.E) / B.DD
out = np.stack([np.interp(np.clip(rs / B.DS, 0, band.shape[0] - 1), np.arange(band.shape[0]), band[:, int(round(j))]) for j in gj], 1)
t = np.clip((B.E - np.abs(cs)) / B.EDGE_M, 0, 1); out *= (t * t * (3 - 2 * t))[None]

# ---- the marks put in by hand
ease = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1))
def ribbon(x, z, width, strong, fin=8.0, fout=5.0):
    """a mark through these points (every 0.5 to 1 m), its ends fading over fin and fout metres"""
    x = np.asarray(x); z = np.asarray(z); s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(z)))]
    a = np.broadcast_to(strong, x.shape) * ease(s / fin) * ease((s[-1] - s) / fout + 0.25)
    i = int(np.argmin((B.P[:, 0] - x[0]) ** 2 + (B.P[:, 1] - z[0]) ** 2)); m = [i]
    for q in range(len(x)): m += [int(round((x[q] - B.P[0, 0]) * 100)), int(round((z[q] - B.P[0, 1]) * 100)), int(round(width * 100)), int(round(float(a[q]) * 100))]
    marks.append(m)
def pair(x, z, strong, track=1.5, width=0.2, slide=None, **k):
    """both wheels' marks of a car whose middle goes through these points, turned `slide` (rad a point) out of its way"""
    x = np.asarray(x, float); z = np.asarray(z, float); h = np.arctan2(np.gradient(x), -np.gradient(z)) + (0 if slide is None else slide)
    for sd in (-1, 1): ribbon(x + np.cos(h) * track / 2 * sd, z + np.sin(h) * track / 2 * sd, width, strong * RND.uniform(0.8, 1), **k)

# from the road to the barrier: the car's way as it left the road, then straight on, turning sideways as it goes
hits = json.loads(subprocess.check_output(['node', ROOT + 'tools/fin/ahvenisto-hits.mjs']))
for h in hits:
    j = int(np.searchsorted(B.SS, B.SS[h['from']]))
    x0, z0 = B.centre(B.SS[j]); tx, tz = B.frame(B.SS[j]); L = math.hypot(h['x'] - x0, h['z'] - z0)
    if L < 6: continue
    u = np.linspace(0, 1, max(8, int((L + 14) / 0.8)))
    ax, az = x0 - tx * 14, z0 - tz * 14                              # (a curve: along the road, then to the barrier)
    mx, mz = x0 + tx * L * 0.35, z0 + tz * L * 0.35
    x = (1 - u) ** 2 * ax + 2 * u * (1 - u) * mx + u ** 2 * h['x']; z = (1 - u) ** 2 * az + 2 * u * (1 - u) * mz + u ** 2 * h['z']
    keep = np.hypot(x - h['x'], z - h['z']) > 1.4                    # (the wheels stop a bonnet short of it)
    side = RND.choice([-1, 1]) * RND.uniform(0.3, 1.0) * u ** 1.5
    pair(x[keep], z[keep], MARK_TOP * h['hard'], slide=side[keep], width=0.24, fout=1.5)
# doughnuts
for px, pz, n in ((-52, 2, 3), (-31, 46, 2), (-6, 8, 3), (-20, -16, 2), (76, 226, 3), (101, 236, 2), (120, 222, 2), (176, 226, 2)):
    for _ in range(n):
        r = RND.uniform(3.4, 6.2); turns = RND.uniform(0.8, 2.1); a = RND.uniform(0, 6.28) + np.linspace(0, turns * 2 * np.pi, int(turns * 34)) * RND.choice([-1, 1])
        u = np.linspace(0, 1, len(a)); g = RND.uniform(0, 6.28); dr = RND.uniform(1, 5); rr = r * (1 + 0.12 * np.sin(a * 0.7))
        qx = px + RND.normal(0, 3) + np.cos(a) * rr + np.cos(g) * dr * u; qz = pz + RND.normal(0, 3) + np.sin(a) * rr + np.sin(g) * dr * u
        ribbon(qx, qz, 0.24, RND.uniform(0.3, 0.55), 3, 3); ribbon(px + (qx - px) * 0.72, pz + (qz - pz) * 0.72, 0.2, RND.uniform(0.15, 0.35), 3, 3)
# long arcs round the drift loop, one car after another
LOOP = np.array([(9, 97), (4, 76), (-12, 60), (-34, 52), (-55, 38), (-67, 18), (-66, -4), (-54, -20), (-36, -31), (-14, -33), (4, -27)], float)
for _ in range(14):
    n = len(LOOP); o = np.interp(np.arange(n), [0, n / 3, 2 * n / 3, n], RND.normal(0, 2.2, 4)); g = np.gradient(LOOP, axis=0); g /= np.hypot(*g.T)[:, None]
    K = LOOP + np.c_[-g[:, 1], g[:, 0]] * o[:, None]; u = np.linspace(0, n - 1, 170)
    from scipy.interpolate import CubicSpline
    X = CubicSpline(np.arange(n), K)(u); a, b = sorted(RND.uniform(0, 170, 2).astype(int)); 
    if b - a < 25: b = min(170, a + 40)
    pair(X[a:b, 0], X[a:b, 1], RND.uniform(0.25, 0.5), slide=0.5 * np.sin(np.linspace(0, np.pi, b - a)))
o = {'v': 1, 'runs': len(used), 'until': '2026-12-22', 'os': B.OS, 'od': B.OD, 'e': B.E, 'rows': len(rs), 'cols': len(cs),
     'band': base64.b64encode(np.round(np.clip(out, 0, 1) * 255).astype(np.uint8).tobytes()).decode(), 'marks': marks}
p = ROOT + 'public/data/hml/ahvenisto-line.json'
json.dump(o, open(p, 'w'), separators=(',', ':'))
print(f'{len(marks)} marks of {sum((len(m) - 1) // 4 for m in marks)} points, band on {(out > 0.015).mean() * 100:.0f} % of its grid, {os.path.getsize(p) // 1024} KB')

# ---- the gloss picture
X0, Z0, SIZE = G0; NX, NZ = 1024, int(1024 * GH); PX = NX / SIZE
wear = np.zeros((NZ, NX), np.float32)
fs = np.arange(0, B.LEN, 0.5); fd = np.arange(-B.E, B.E + 1e-6, 0.25)
fx, fz = B.centre(fs); tx, tz = B.frame(fs)
val = np.stack([np.interp(fs, rs, out[:, min(len(cs) - 1, int(round((d + B.E) / B.OD)))]) for d in fd], 1)
ix = ((fx[:, None] - tz[:, None] * fd - X0) * PX).astype(int); iz = ((fz[:, None] + tx[:, None] * fd - Z0) * PX).astype(int)
ok = (ix >= 0) & (iz >= 0) & (ix < NX) & (iz < NZ)
np.maximum.at(wear, (iz[ok], ix[ok]), val[ok])
im = Image.fromarray(np.uint8(np.clip(wear, 0, 1) * 255)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
w = np.asarray(im, np.float32) / 255; w = np.clip(w / np.percentile(w[w > 0.05], 95), 0, 1)
rgb = np.zeros((NZ, NX, 3), np.uint8); rgb[..., 0] = np.uint8(np.round((1 - w) * 255))
g = ROOT + 'public/data/hml/ahvenisto-gloss.png'
Image.fromarray(rgb, 'RGB').save(g, optimize=True)
print(f'gloss {NX}x{NZ}, {os.path.getsize(g) // 1024} KB')
if os.environ.get('LOOK'):
    from PIL import ImageDraw
    k = 2.4; I = Image.new('RGB', (int(SIZE * k), int(SIZE * GH * k)), (190, 186, 196)); d = ImageDraw.Draw(I, 'RGBA')
    a = np.asarray(Image.fromarray(np.uint8(wear * 255)).resize(I.size, Image.BILINEAR), np.float32) / 255
    I = Image.fromarray(np.uint8(np.asarray(I) * (1 - 0.42 * a[..., None] ** 1.4))); d = ImageDraw.Draw(I, 'RGBA')
    for m in marks:
        q = np.array(m[1:], float).reshape(-1, 4)
        for u, v in zip(q[:-1], q[1:]): d.line([((u[0] / 100 + B.P[0, 0] - X0) * k, (u[1] / 100 + B.P[0, 1] - Z0) * k), ((v[0] / 100 + B.P[0, 0] - X0) * k, (v[1] / 100 + B.P[0, 1] - Z0) * k)], fill=(30, 28, 34, int(2.2 * v[3])), width=1)
    I.save(os.environ['LOOK'])
