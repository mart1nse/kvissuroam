"""The worn line and tyre marks of Biķernieki's rallycross track (27 Dec 2026): made up as the circuit's (../line.py), for no laps are logged there yet.

  python3 tools/riga/bikernieki/rx/line.py       writes public/data/riga/bikrx-line.json; LOOK=x.png a picture of it

After a change of the course (rx/course.py). Rallycross cars slide through every bend, so there are more and wider marks than on the circuit: in
Martin's recordings the pale part has a darker band some 4 m wide along the line, with loose dust outside it, and every hairpin is black with arcs. By hand on
top: the launches from the start's boxes (survey.py GRID). Taken off it again: what the circuit's own line has worn where both lie on one road.
When real laps have been driven: `CITY=riga TRACK=rx node tools/race/lap-lines.mjs fetch`, tools/race/lap-line-bake.py with them, and this file goes.
"""
import base64, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../../../')
sys.path[:0] = [ROOT + 'tools/race', HERE]
import importlib.util
import made_line
from made_line import ease, load_bake, make, ribbons, write
from survey import GRID, PALE

# (the circuit's quick way to the line of least bend, read out of its file: the rest of that one writes the circuit's own line)
src = open(os.path.join(HERE, '../line.py')).read(); at0 = src.index('def quick('); there = {'np': np}
exec('from scipy.sparse.linalg import splu\n' + src[at0:src.index('made_line.lsq_linear')], there)
made_line.lsq_linear = there['quick']
DAY = '2026-12-27'
B = load_bake('bikrx'); RND = np.random.default_rng(1995)
t = np.roll(B.P, -1, 0) - np.roll(B.P, 1, 0); t /= np.hypot(*t.T)[:, None]; nr = np.c_[-t[:, 1], t[:, 0]]
side = lambda k: ((np.array(B.LAP[k], float) - B.P) * nr).sum(1)
used, marks, rs, cs, out = make(B, RND, 46, room=1.5, clear=1.0, day=DAY, sides=(-side('L'), side('R')), near=0.7)
ribbon = ribbons(B, marks)
pale = np.zeros(len(rs)); share = rs / B.LEN * B.N
for a, b in PALE: pale[(share >= a) & (share < b)] = 1
pale = B.blur1(pale, 2.0, B.OS, 0, True)[:, None]
top = np.maximum(out.max(1, keepdims=True), 0.05)
firm = lambda a, b, x: ease((x - a) / (b - a))
band = B.blur1(firm(0.28, 0.75, out / top), 0.4, B.OD, 1, False)
out = np.clip(np.maximum(0.4 * out, (0.75 - 0.33 * pale) * band), 0, 1)

# where the wet streets have dried under the cars, a point every 8 m (as ../dryline.py; src/world/riga/dry.js reads both)
q = (out ** 2 * cs).sum(1) / np.maximum((out ** 2).sum(1), 1e-6); n = 9; h = np.hanning(n + 2)[1:-1]
q = np.convolve(np.concatenate([q[-n:], q, q[:n]]), h / h.sum(), 'same')[n:-n]
i = np.searchsorted(rs, np.arange(0, B.LEN - 4, 8.0)); x, z = B.centre(rs[i]); tx, tz = B.frame(rs[i])
json.dump({'line': [[round(float(a), 1), round(float(b), 1)] for a, b in zip(x - tz * q[i], z + tx * q[i])]}, open(ROOT + 'src/world/riga/bikrxdry.json', 'w'), separators=(',', ':'))

# off it again: the circuit's line, or their shared straight would be twice as dark
cx, cz = B.centre(rs); tx, tz = B.frame(rs)
X = cx[:, None] - tz[:, None] * cs; Z = cz[:, None] + tx[:, None] * cs
A = load_bake('bikernieki'); J = json.load(open(ROOT + 'public/data/riga/bikernieki-line.json'))
worn = np.frombuffer(base64.b64decode(J['band']), np.uint8).reshape(J['rows'], J['cols']) / 255
s, d, _ = A.to_band(X.ravel(), Z.ravel()); c = np.round((d + J['e']) / J['od']).astype(int); ok = (c >= 0) & (c < J['cols'])
had = np.zeros(len(s)); had[ok] = worn[np.round(s[ok] / J['os']).astype(int) % J['rows'], c[ok]]
out = np.maximum(0, out - had.reshape(out.shape))


def at(m, q):
    """a place m metres along the course, q right of its middle"""
    s = np.array([float(np.interp(m % B.N, np.arange(B.N + 1), B.SS))]); x, z = B.centre(s); fx, fz = B.frame(s)
    return float(x[0] - fz[0] * q), float(z[0] + fx[0] * q)


# the launches: two streaks a box, long ones, for four wheels spin there
for m0, q0 in GRID:
    for _ in range(3):
        L_ = RND.uniform(9, 24); dark = RND.uniform(0.3, 0.6); o = RND.normal(0, 0.12); drift = RND.normal(0, 0.35)
        for w in (-0.76, 0.76):
            u = np.linspace(0, 1, max(8, int(L_ / 0.7))); p = np.array([at(m0 - 1 + v * L_, q0 + o + w + drift * v * v) for v in u])
            ribbon(p[:, 0], p[:, 1], 0.24, dark * RND.uniform(0.8, 1), 0.6, 5)


# (none of these soft ones on the pale bed: what tyres leave there is marks.py's, 29 Dec 2026)
def off_bed(m):
    q = np.array(m[1:], float).reshape(-1, 4); d = ((B.P[None] - (q[:, None, :2] / 100 + B.P[0])) ** 2).sum(2).argmin(1)
    ok = ~np.any([(d >= a) & (d < b) for a, b in PALE], 0); runs = np.split(np.arange(len(q)), np.nonzero(np.diff(ok.astype(int)))[0] + 1)
    return [[int(d[r[0]])] + q[r].astype(int).ravel().tolist() for r in runs if ok[r[0]] and len(r) > 4]


marks = [k for m in marks for k in off_bed(m)]
write(B, ROOT + 'public/data/riga/bikrx-line.json', used, marks, rs, cs, out, DAY)
if os.environ.get('LOOK'):
    from PIL import Image, ImageDraw
    k = 3; x0, z0 = B.P.min(0) - 14; w, h = ((B.P.max(0) + 14 - [x0, z0]) * k).astype(int)
    im = np.full((h, w), 200, np.uint8); i, j = np.nonzero(out > 0.02); px = ((X[i, j] - x0) * k).astype(int); pz = ((Z[i, j] - z0) * k).astype(int)
    for a in range(-2, 3):
        for b in range(-2, 3): im[np.clip(pz + a, 0, h - 1), np.clip(px + b, 0, w - 1)] = (200 - 150 * out[i, j]).astype(np.uint8)
    im = Image.fromarray(im).convert('RGB'); g = ImageDraw.Draw(im)
    for e in ('L', 'R'): g.line([((p[0] - x0) * k, (p[1] - z0) * k) for p in B.LAP[e]], fill=(200, 60, 60))
    for m in marks:
        q = np.array(m[1:], float).reshape(-1, 4); g.line([((u[0] / 100 + B.P[0, 0] - x0) * k, (u[1] / 100 + B.P[0, 1] - z0) * k) for u in q], fill=(20, 40, 90))
    im.save(os.environ['LOOK'])
