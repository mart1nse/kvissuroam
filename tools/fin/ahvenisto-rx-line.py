"""Ahvenisto's rallycross: its worn line and tyre marks (Martin, 26 Dec 2026: "Ahven rallycross, add ideal worn line").

  python3 tools/fin/ahvenisto-rx-line.py         writes public/data/hml/ahvrx-line.json (src/world/hml/rallycross.js draws it)

As the circuit's (ahvenisto-line.py): 40 drives made up between the course's own borders, which keep to the outside of the tyre rows the rallycross
has on the circuit's road, and the laps driven there so far laid in, each as two of those. When there are some fifty real ones,
`CITY=hameenlinna TRACK=rx node tools/race/lap-lines.mjs fetch` and MADE down to nothing. Taken off it again: what the circuit's own line has worn
already where both lie on one road (or it would be twice as dark), and on the drift loop whatever lies beside the rallycross's gravel.
Seeded: the same input gives the same file. Run ahvenisto-line.py first where both are to be made anew.
"""
import base64, json, os, sys
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../')
sys.path.insert(0, ROOT + 'tools/race')
from made_line import load_bake, make, write
MADE, REAL, DAY = 40, 2, '2026-12-26'

# the laps driven there
R = load_bake('ahvrx')
runs = R.load(R.DIR)
Wr, usedr, marksr, metar, coverr = R.merge(runs)
real = (Wr, REAL * len(usedr)) if usedr else None
print(f'{len(usedr)} real drives of {len(runs)}')

B = load_bake('ahvrx')
t = np.roll(B.P, -1, 0) - np.roll(B.P, 1, 0); t /= np.hypot(*t.T)[:, None]; nr = np.c_[-t[:, 1], t[:, 0]]
side = lambda k: ((np.array(B.LAP[k], float) - B.P) * nr).sum(1)
left, right = -side('L'), side('R')
used, marks, rs, cs, out = make(B, np.random.default_rng(1985), MADE, room=1.7, clear=1.2, day=DAY, sides=(left, right), real=real)

# each point of the band on the ground
cx, cz = B.centre(rs); tx, tz = B.frame(rs)
X = cx[:, None] - tz[:, None] * cs; Z = cz[:, None] + tx[:, None] * cs
A = load_bake('ahvenisto'); J = json.load(open(ROOT + 'public/data/hml/ahvenisto-line.json'))
worn = np.frombuffer(base64.b64decode(J['band']), np.uint8).reshape(J['rows'], J['cols']) / 255
s, d, i = A.to_band(X.ravel(), Z.ravel()); c = np.round((d + J['e']) / J['od']).astype(int); ok = (c >= 0) & (c < J['cols'])
there = np.zeros(len(s)); there[ok] = worn[np.round(s[ok] / J['os']).astype(int) % J['rows'], c[ok]]
out = np.maximum(0, out - there.reshape(out.shape))

def inside(rings, x, z):
    r = np.zeros(x.shape, bool)
    for q in rings:
        q = np.array(q, float)
        for a, b in zip(np.roll(q, 1, 0), q):
            if a[1] != b[1]: r ^= ((a[1] > z) != (b[1] > z)) & (x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0])
    return r
loop = (rs > 640) & (rs < B.LAP['gravel'][1][1] + 6)
out[loop] *= inside(B.LAP['always'] + B.LAP['both'], X[loop], Z[loop])
write(B, ROOT + 'public/data/hml/ahvrx-line.json', used, marks, rs, cs, out, DAY)
if os.environ.get('LOOK'):
    from PIL import Image, ImageDraw
    k = 5; x0, z0 = B.P.min(0) - 14; x1, z1 = B.P.max(0) + 14; w, h = int((x1 - x0) * k), int((z1 - z0) * k)
    im = Image.new('RGB', (w, h), (200, 196, 200)); g = ImageDraw.Draw(im); at = lambda p: ((p[0] - x0) * k, (p[1] - z0) * k)
    for q in range(out.shape[0]):
        for e in range(out.shape[1]):
            if out[q, e] > 0.02: px, pz = at((X[q, e], Z[q, e])); v = int(200 - 150 * out[q, e]); g.ellipse((px - 3, pz - 3, px + 3, pz + 3), fill=(v, v, v))
    for side_ in ('L', 'R'): g.line([at(p) for p in B.LAP[side_]] + [at(B.LAP[side_][0])], fill=(200, 60, 60), width=1)
    for m in marks:
        q = np.array(m[1:], float).reshape(-1, 4); g.line([at((u[0] / 100 + B.P[0, 0], u[1] / 100 + B.P[0, 1])) for u in q], fill=(20, 40, 90), width=1)
    im.save(os.environ['LOOK'])
