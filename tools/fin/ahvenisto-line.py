"""Ahvenisto's worn racing line, tyre marks and where they lead (Martin, 22 Dec 2026: "list the 10 things that would make
the whole track experience more life-like ... tackle any part of the surface (tarmac grass, everything)"; his photos: a
dark rubbered groove against pale tarmac, long curved marks across it, doughnuts on the wide places).

  python3 tools/fin/ahvenisto-line.py            writes public/data/hml/ahvenisto-line.json and ahvenisto-gloss.png

No laps are logged there yet (the city is hidden), so the drives are made up (tools/race/made_line.py): the line of least bend between the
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
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../')
sys.path.insert(0, ROOT + 'tools/race')
from made_line import load_bake, make, ribbons, write
B = load_bake('ahvenisto')
RND = np.random.default_rng(1967)
DAY = '2026-12-22'
G0 = (-500.0, -110.0, 720.0)             # the gloss picture's corner and width (m), 1024 px wide, its height GH of that
GH = 0.75
MARK_TOP = 0.62                           # (a mark's most, of the bake's 0..1)
used, marks, rs, cs, out = make(B, RND, 48, room=1.25, clear=1.0, day=DAY)

# ---- the marks put in by hand
ribbon = ribbons(B, marks)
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
write(B, ROOT + 'public/data/hml/ahvenisto-line.json', used, marks, rs, cs, out, DAY)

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
