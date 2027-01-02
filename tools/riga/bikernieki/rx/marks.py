"""The tyre marks worn into the rallycross's firm bed (29 Dec 2026): public/data/riga/bikrx-marks.json, drawn by src/world/riga/bikrxmarks.js.

  python3 tools/riga/bikernieki/rx/marks.py       after line.py (it goes along that line); LOOK=x.png a picture of them

Martin: "revamp the tire marks, check the videos how they looked, i think in some cases there was a combination of fain black rubber tire marks + then
some tracks ... perhaps main place where the pieces of blacks lines, were the landing of the jump?" His three recordings, for looking at only, say so:
  - where the cars come down behind the jump, short black slabs in pairs, one to three metres long, scattered over the width that is driven;
  - from there into the hairpin by the pines a fan of thin long streaks, drawing together towards its inside;
  - round it and out of it curved streaks, broken and rough, with loose grit torn up between them; the same, fainter, in the bends before the jump;
  - behind each seam rubber brought along from the tarmac, gone after some metres; the straights nearly clean, a dusty track or two on them.
A mark: [what it is, then x, z, width, strength a point] (cm from the course's first point, strength 0 to 100). 0 rubber, 1 a dusty track, 2 torn up grit.
Its shapes are here, what they are painted with is markpaint.py's.
"""
import base64, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../../../')
sys.path[:0] = [ROOT + 'tools/race', HERE]
from made_line import ease, load_bake
from survey import PALE

RND = np.random.default_rng(672)
B = load_bake('bikrx'); J = json.load(open(ROOT + 'public/data/riga/bikrx-line.json'))
W = np.frombuffer(base64.b64decode(J['band']), np.uint8).reshape(J['rows'], J['cols']) / 255.0
cs = np.arange(-J['e'], J['e'] + 1e-6, J['od']); q0 = (W ** 2 * cs).sum(1) / np.maximum((W ** 2).sum(1), 1e-6); q0 = B.blur1(q0, 5.0, 1.0, 0, True)
t = np.roll(B.P, -1, 0) - np.roll(B.P, 1, 0); t /= np.hypot(*t.T)[:, None]; nr = np.c_[-t[:, 1], t[:, 0]]
LEFT, RIGHT = ((((np.array(B.LAP[k], float) - B.P) * nr).sum(1)) for k in 'LR')
LINE = lambda m: np.interp(m, np.arange(len(q0)), q0)
a = np.unwrap(np.arctan2(t[:, 1], t[:, 0])); K = B.blur1(np.gradient(a)[:, None], 4.0, 1.0, 0, True)[:, 0]      # (its bend, + to the right)
U, R1 = RND.uniform, RND.normal
marks = []


def lay(kind, m, q, width, strong, fin=0.6, fout=1.5, tarmac=False):
    """through these places (m along, q right of the middle), none past the borders nor off the bed (tarmac: over its seam too)"""
    m = np.asarray(m, float); q = np.broadcast_to(q, m.shape); i = np.round(m).astype(int) % B.N
    ok = (q > LEFT[i] + 0.35) & (q < RIGHT[i] - 0.35) & (tarmac | np.any([(m >= a) & (m < b) for a, b in PALE], 0))
    if ok.sum() < 3: return
    j = np.nonzero(ok)[0]; j = np.arange(j[0], j[-1] + 1) if ok[j[0]:j[-1] + 1].all() else max(np.split(j, np.nonzero(np.diff(j) > 1)[0] + 1), key=len)
    if len(j) < 3: return
    m, q = m[j], q[j]; s = np.interp(m, np.arange(B.N + 1), B.SS); x, z = B.centre(s); fx, fz = B.frame(s); x = x - fz * q; z = z + fx * q
    d = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(z)))]; g = np.broadcast_to(strong, len(ok))[j] * ease(d / max(fin, 1e-3) + (fin <= 0)) * ease((d[-1] - d) / max(fout, 1e-3) + (fout <= 0))
    o = [kind]
    for k in range(len(x)): o += [int(round((x[k] - B.P[0, 0]) * 100)), int(round((z[k] - B.P[0, 1]) * 100)), int(round(width * 100)), int(round(float(g[k]) * 100))]
    marks.append(o)


HALF = 0.78
# ---- the landing: each car's tyres, the front pair first or the rear, some once more where they bounced
for _ in range(46):
    m0 = np.clip(R1(777, 8), 760, 800); q = 0.5 * LINE(m0) + np.clip(R1(0, 1.8), -3.8, 3.8); turn = R1(0, 0.02); hard = U(0.45, 1.0)
    for axle, k in ((0, U(0.7, 1)), (2.55, U(0.3, 1))):
        for s in (-HALF, HALF):
            if RND.random() < 0.15: continue
            L = U(1.1, 3.2); m = m0 - axle + R1(0, 0.25) + np.arange(0, L + 0.01, 0.4); lay(0, m, q + s + turn * (m - m0), U(0.23, 0.29), hard * k * U(0.75, 1), 0.25, 0.6)
    if RND.random() < 0.4:
        m1 = m0 + U(4, 8)
        for s in (-HALF, HALF): m = m1 + np.arange(0, U(0.9, 1.8), 0.4); lay(0, m, q + s + turn * (m - m0), 0.24, hard * U(0.3, 0.6), 0.25, 0.5)
# ---- braking for the hairpin: from all over the width to the line, a tyre or a pair, thin and long
for _ in range(40):
    m0 = U(782, 812); L = U(12, 38); m = np.arange(m0, m0 + L, 0.9); far = R1(0, 1.9); u = ease((m - 780) / 55)
    q = LINE(m) * (0.5 + 0.5 * u) + far * (1 - 0.6 * u); dark = U(0.22, 0.62)
    for s in ((-HALF, HALF) if RND.random() < 0.6 else (RND.choice([-HALF, HALF]),)): lay(0, m, q + s, U(0.13, 0.24), dark * U(0.7, 1), 2.5, 6)


# ---- sliding through a bend: the tail out, so front and rear tyres each draw their own line
def slides(n, a, b, dark, wide, long, off=1.2, dusty=0.4):
    for _ in range(n):
        m0 = U(a, b); m = np.arange(m0, m0 + U(*long), 0.8); w = np.sin(np.linspace(0, np.pi, len(m))) ** 0.6
        out = -np.sign(K[int(m0 + 5) % B.N]) * w * U(0.2, 1.3)          # (the rear's way out of the bend)
        q = LINE(m) - np.sign(K[int(m0 + 5) % B.N]) * abs(R1(0, off)) * (0.5 + 0.9 * (m - m0) / 20) + 0.25 * np.sin((m - m0) / U(6, 14) + U(0, 6)); k = U(*dark)
        for s in (-HALF, HALF):
            if RND.random() < 0.72: lay(1 if RND.random() < dusty else 0, m, q + s + out, U(*wide), k * w * U(0.6, 1), 1.5, 3)
        if RND.random() < 0.3: lay(0, m, q + out * 0.3 + RND.choice([-HALF, HALF]), 0.2, 0.6 * k * w, 1.5, 3)


slides(54, 818, 896, (0.22, 0.66), (0.24, 0.42), (9, 30), 2.1)
slides(30, 535, 658, (0.25, 0.55), (0.22, 0.34), (10, 30), 1.7, 0.5)
slides(7, 516, 535, (0.2, 0.45), (0.22, 0.3), (8, 18), 1.4)
slides(8, 1058, 1082, (0.2, 0.5), (0.22, 0.32), (8, 14), 1.4)
# (loose grit torn up beside the lines, in rows along the bend)
for a, b, n in ((830, 896, 24), (550, 665, 16), (914, 942, 4), (506, 535, 3), (1065, 1080, 3)):
    for _ in range(n):
        m0 = U(a, b); m = np.arange(m0, m0 + U(5, 17), 0.8); side = RND.choice([-1, 1], p=[0.35, 0.65]) * -np.sign(K[int(m0) % B.N] or 1)
        lay(2, m, LINE(m) + side * U(1.3, 3.4) + 0.2 * np.sin(m / 3 + U(0, 6)), U(0.45, 1.1), U(0.5, 1), 2, 3)
# ---- rubber brought along from the tarmac
seam = []
for a in (500, 996):
    for _ in range(17):
        q = LINE(a) + R1(0, 1.5); L = U(3, 15); m = np.arange(a + 0.05, a + L, 0.7); k = U(0.35, 0.8)
        for s in (-HALF, HALF):
            w = R1(0, 0.01); o = U(0.2, 0.28); lay(0, m, q + s + w * (m - a), o, k * (1 - 0.6 * (m - a) / L), 0, 2.5); seam.append((a, q + s, w, o, k))
# ---- the straights: a dusty track here and there, a single thin streak
for a, b, n in ((664, 720, 7), (902, 945, 9), (1015, 1070, 6), (720, 746, 3)):
    for _ in range(n):
        m0 = U(a - 6, b - 14); m = np.arange(m0, min(b, m0 + U(14, 44)), 1.0); q = LINE(m) + R1(0, 1.3) + R1(0, 0.012) * (m - m0); k = U(0.3, 0.6)
        for s in (-HALF, HALF): lay(1, m, q + s, U(0.24, 0.32), k * U(0.6, 1), 4, 6)
    m0 = U(a, b - 12); m = np.arange(m0, m0 + 11, 0.8); lay(0, m, LINE(m) + R1(0, 1.2), 0.16, 0.35, 2, 3)

# ---- over the seams (Martin, 30 Dec 2026: "add more tire lines to the tarmac in these places to make the amount of tire lines and hence the transition more
# even"): the same tyres' lines on the tarmac before the bed, thinning out backwards, and lines from the bed's last metres out onto the tarmac behind it
RND = np.random.default_rng(3012); U, R1 = RND.uniform, RND.normal
for a, q, w, o, k in seam:
    L = 6 + 30 * U(0, 1) ** 1.3; m = np.r_[np.arange(a - L, a - 0.2, 0.9), a + 0.06]; near = LINE(m) - LINE(a)
    lay(0, m, q + near + w * (m - a), o, min(1, 1.3 * k), 0.65 * L, 0, True)
for a, room in ((950, 40), (1096, 34)):
    for _ in range(20):
        off = R1(0, 1.75); back = 3 + 26 * U(0, 1) ** 1.6; L = 5 + (room - 5) * U(0, 1) ** 1.5; m = np.arange(a - back, a + L, 0.8); k = U(0.4, 0.85); w = R1(0, 0.012)
        for s in (-HALF, HALF): lay(0, m, LINE(m) + off + s + w * (m - a), U(0.2, 0.28), k * U(0.75, 1) * (1 - 0.35 * ease((m - a) / room)), 0.7 * back, 0.7 * L, True)

RND.shuffle(marks)
path = ROOT + 'public/data/riga/bikrx-marks.json'
json.dump({'v': 1, 'from': [round(float(c), 2) for c in B.P[0]], 'marks': marks}, open(path, 'w'), separators=(',', ':'))
print(len(marks), 'marks of', sum((len(m) - 1) // 4 for m in marks), 'points,', os.path.getsize(path) // 1024, 'KB')
if os.environ.get('LOOK'):
    from PIL import Image, ImageDraw
    k = 6; P = B.P[500:955]; x0, z0 = P.min(0) - 14; w, h = ((P.max(0) + 14 - [x0, z0]) * k).astype(int)
    im = Image.new('RGB', (w, h), (190, 182, 165)); g = ImageDraw.Draw(im, 'RGBA')
    for e in 'LR': g.line([((p[0] - x0) * k, (p[1] - z0) * k) for p in B.LAP[e]], fill=(255, 255, 255))
    for m in marks:
        q = np.array(m[1:], float).reshape(-1, 4); p = q[:, :2] / 100 + B.P[0]; p = (p - [x0, z0]) * k; c = [(20, 20, 24), (110, 90, 70), (150, 90, 40)][m[0]]
        for i in range(len(p) - 1): g.line([tuple(p[i]), tuple(p[i + 1])], fill=(*c, int(2.2 * q[i, 3])), width=max(1, round(q[i, 2] / 100 * k)))
    im.save(os.environ['LOOK']); print(im.size)
