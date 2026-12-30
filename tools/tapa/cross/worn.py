"""What a season has made of Tapa's clay (Martin, 30 Dec 2026, of the drafts of new looks for the unpaved tracks: "implement for rapla autocorss, (just check the
tread marks the tyres leave behind, screenshot has more tractor-y ones)"): a dark, damp groove polished by everybody's line, the cars' own wheel tracks round it, clods
thrown out beside it and banked along the borders, and dry clay cracked in plates where nobody drives. The whole lap is one field of heights on the course itself, 4.4 cm by
4.3 cm a point, lit from where the game's sun stands. For the eye alone: no height, grip or border of the track is touched.

  python3 tools/tapa/cross/worn.py          (numpy, scipy, Pillow; three minutes; again after course.py)
      -> public/data/tln/bake/tapa-clay.webp      4096 x 1024: the lap in four rows, each a quarter of it and MARGIN more at both ends, by 22 m across the middle, its left on
                                                  top. Red the light on the relief (0.5 flat ground), green how packed and damp, blue how much lies loose there
         public/data/tln/bake/tapa-clay-fine.bin  8192 x 2048 of the first two (tools/sky/pack.py's way), for computers
         public/data/tln/bake/tapa-clay-near.webp 1024 x 1024, 3 m of ground, tiling: red clods, green the plain clay's crumbs, blue its cracks
         src/world/tln/tapagroove.json            where the groove runs
"""
import json, math, os, struct, sys, time
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt, zoom
from scipy.optimize import minimize
T0 = time.time(); ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')); BAKE = os.path.join(ROOT, 'public', 'data', 'tln', 'bake')
J = json.load(open(os.path.join(ROOT, 'src', 'race', 'tapacross.json'))); P, L, R = (np.array(J[k], float) for k in ('pts', 'L', 'R')); N = len(P)
ROWS, WIDE, HIGH, MARGIN = 4, 8192, 512, 64                 # src/world/tln/tapaclay.js knows these
ACROSS, SUN_AZ, SUN_UP = 22., 310, 24                       # (m; src/world/sky.js)
S, Q = ROWS * (WIDE - 2 * MARGIN), HIGH; ds, dq = N * 1.0 / S * float(J['length']) / N, ACROSS / Q
rng = np.random.default_rng(1415); stp = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
u = np.arange(S) * N / S; i0 = u.astype(int); i1 = (i0 + 1) % N; f = u - i0; at = lambda a: (a[i0].T * (1 - f) + a[i1].T * f).T
left = lambda p: (lambda t: np.c_[t[:, 1], -t[:, 0]] / np.hypot(*t.T)[:, None])(np.roll(p, -1, 0) - np.roll(p, 1, 0))
Nn = left(P); WLn, WRn = np.hypot(*(L - P).T), np.hypot(*(R - P).T); C, O = at(P), -at(Nn); WL, WR = at(WLn), at(WRn)      # (O: out to the right)
q = ((np.arange(Q) + .5) * dq - ACROSS / 2).astype('f4'); QQ = np.broadcast_to(q[:, None], (Q, S))      # m right of the middle


def noise(along, across, g=rng):
    ka, kq = max(1, int(along / ds / 3)), max(1, int(across / dq / 3)); ka = next(k for k in range(ka, 0, -1) if S % k == 0)
    a = gf(g.normal(size=(Q // kq + 3, S // ka)).astype('f4'), (across / dq / kq, along / ds / ka), mode=('reflect', 'wrap'))
    if ka > 1:
        x = (np.arange(S) + .5) / ka - .5; j = np.floor(x).astype(int); t = (x - j).astype('f4'); a = a[:, j % a.shape[1]] * (1 - t) + a[:, (j + 1) % a.shape[1]] * t
    if kq > 1:
        y = np.arange(Q) / kq; j = y.astype(int); t = (y - j).astype('f4')[:, None]; a = a[j] * (1 - t) + a[j + 1] * t
    a = a[:Q]; return ((a - a.mean()) / a.std()).astype('f4')


def sway(m):
    a = gf(rng.normal(size=S // 8), m / ds / 8, mode='wrap'); return np.interp(np.arange(S), np.arange(S // 8 + 1) * 8, np.r_[a, a[0]] / a.std())


# ---- the least bent way round, a car's width off each border
even = lambda c, k: gf(c, k, mode='wrap'); D = lambda c: np.roll(c, -1, 0) - 2 * c + np.roll(c, 1, 0); K = np.arange(0, N, 5)
def cost(c):
    p = P[K] - Nn[K] * c[:, None]; d = D(p); return (d ** 2).sum() * 10, 20 * (D(d) * -Nn[K]).sum(1)
line = minimize(cost, np.zeros(len(K)), jac=True, method='L-BFGS-B', bounds=[(-max(.2, a - 1.6), max(.2, b - 1.6)) for a, b in zip(WLn[K], WRn[K])], options=dict(maxiter=20000, maxfun=20000)).x
line = even(np.interp(np.arange(N), np.r_[K, N], np.r_[line, line[0]]), 4); way = at(line)
# (where the groove runs, for what lies loose beside it: m right of the course's middle, a figure a course point)
json.dump(dict(about='tools/tapa/cross/worn.py: the driven groove, metres right of the middle of src/race/tapacross.json at each of its points', right=[round(float(v), 2) for v in line]), open(os.path.join(ROOT, 'src', 'world', 'tln', 'tapagroove.json'), 'w'), separators=(',', ':'))
m = P - Nn * line[:, None]; a_ = np.roll(m, -4, 0) - m; b_ = m - np.roll(m, 4, 0); turn = np.arctan2(b_[:, 0] * a_[:, 1] - b_[:, 1] * a_[:, 0], (a_ * b_).sum(1)) / 4      # (+ to the right)
turn = at(even(turn, 3)); bend = np.clip(np.abs(turn) / .035, 0, 1); OUTW = -np.tanh(turn / .006)       # (the outer side of a bend: + is right)
print('%.0f s' % (time.time() - T0), 'the line lies %.1f to %.1f m right of the middle; track %.1f to %.1f m wide' % (line.min(), line.max(), (WLn + WRn).min(), (WLn + WRn).max()))
high = np.zeros((Q, S), 'f4'); pack, loose = high.copy(), high.copy()
crumb, lumps, comb, mid, big = noise(.09, .06), noise(.16, .08), noise(1.1, .05), noise(.7, .35), noise(3.2, 1.4)


def tyre(c, w, deep, throw, much, sd=None, edge=.06):
    """One tyre's way: its middle c (m right of the track's, a value along), w wide; sd: the side it throws to, -1..1 (None: both)."""
    c = np.clip(c, -WL + .4, WR - .4); lo, hi = max(0, int((c.min() - 1.2 + ACROSS / 2) / dq)), min(Q, int((c.max() + 1.2 + ACROSS / 2) / dq) + 1)
    on = np.flatnonzero(much > .01)
    if not len(on): return
    d = QQ[lo:hi] - c[None]; e = np.abs(d) - w / 2 + .012 * crumb[lo:hi] + .01 * lumps[lo:hi]; inn = stp(edge, -edge, e) * much; rw = .05 + .05 * throw / .02
    bias = 1 if sd is None else np.clip(1 + np.sign(d) * sd, 0, 2); rim = np.exp(-((e - rw) / rw) ** 2) * (e > -.02) * much * bias * np.clip(.75 + .2 * lumps[lo:hi] + .25 * comb[lo:hi], 0, 1.6)
    high[lo:hi] = high[lo:hi] * (1 - .55 * inn) - deep * inn + throw * rim + .002 * inn * comb[lo:hi]
    pack[lo:hi] = np.maximum(pack[lo:hi], inn); loose[lo:hi] = np.maximum(loose[lo:hi] * (1 - .9 * inn), np.clip(rim * throw / .018, 0, 1))


# ---- the groove, what is thrown past its outer side, and the bank of it along both borders
d = QQ - (way + .15 * sway(14))[None]; g = np.clip(np.exp(-(np.abs(d) / 2.0) ** 3) * 1.05 * (.84 + .11 * noise(9, .16) + .05 * noise(2.5, .06)), 0, 1)
o = (QQ - way[None]) * OUTW[None] - 1.7
thrown = sum(k * np.exp(-((o - m - .2 * sway(7)[None]) / w) ** 2) * np.clip(.6 + .55 * sway(8), 0, 1.4)[None] for m, w, k in ((.2, .25, 1), (1.1, .35, .8), (2.4, .5, .6))) * (.35 + .8 * bend[None]) * 1.1 * np.clip(.9 + .3 * noise(.5, .1), .1, 1.7)
edge = np.minimum(QQ + WL[None], WR[None] - QQ); berm = stp(2.2, 0, edge) * np.clip(.7 + .35 * sway(9), .2, 1.2)[None]
pack[:] = g; loose[:] = np.clip(thrown + .9 * berm + .10 * (1 - g), 0, 1); high[:] = -.03 * g + .05 * thrown + .11 * berm
# ---- the cars: near the line, wider now and then, four tyres where the tail hangs out of a bend
for k in range(30):
    c = way + rng.normal(0, .33) + .6 * sway(16) + (rng.random() < .4) * OUTW * bend * rng.uniform(.3, 1.8)
    there = stp(-.3, .8, sway(11) + rng.uniform(-.1, .6)) * (rng.uniform(.5, .75) if rng.random() < .25 else rng.uniform(.12, .38)); sl = np.clip(sway(10) * .4 + 1.2 * bend - .25, 0, 1) * rng.uniform(.3, 1); deep, throw = .016 * rng.uniform(.5, 1.2), .022 * rng.uniform(.5, 1.2)
    for e in (-.76, .76):
        tyre(c + e, .22, deep, throw, there)
        tyre(c + e + OUTW * sl, .28, deep * 1.5, throw * 2, there * stp(.1, .4, sl), OUTW)
# ---- the ground itself, and the light on it
streak = noise(2.2, .06); loose = np.clip(loose * (1 - .62 * g * (1 + .35 * streak)), 0, 1); pack = np.clip(pack * (1 + .06 * streak), 0, 1)       # (in the groove what lies loose is swept into lines)
high += (.0035 * loose + .0012) * lumps + .0011 * crumb * (1 - .6 * pack) + .012 * loose * np.clip(lumps - 1.1, 0, 1.6); high *= .42
T = np.gradient(np.r_[C[-8:], C, C[:8]], ds, axis=0)[8:-8]; T = gf(T, (1 / ds, 0), mode='wrap'); T /= np.hypot(*T.T)[:, None]; az, up = math.radians(SUN_AZ), math.radians(SUN_UP); sun = np.array([math.sin(az), -math.cos(az)])
gq, gs = np.gradient(high, dq, ds); lit = np.clip(math.sin(up) - math.cos(up) * (gq * (O @ sun)[None] + gs * (T @ sun)[None]), 0, None) / np.sqrt(1 + gq ** 2 + gs ** 2) / math.sin(up)
near = np.clip(1 + (high - gf(high, (.08 / dq, .08 / ds), mode=('nearest', 'wrap'))) * 9, .62, 1.22) * np.clip(1 + (high - gf(high, (.3 / dq, .3 / ds), mode=('nearest', 'wrap'))) * 3.5, .7, 1.15)
light = np.clip(.62 + .38 * lit, .45, 1.32) * near ** .7 * (1 + .05 * big + .04 * mid) * (1 + .05 * comb * pack); print('%.0f s' % (time.time() - T0), 'light', light.mean().round(3), light.std().round(3), light.min().round(2), light.max().round(2))
rows = lambda a: np.concatenate([a[:, (np.arange(WIDE) + k * (WIDE - 2 * MARGIN) - MARGIN) % S] for k in range(ROWS)])
pics = [np.clip(rows(a), 0, 1) for a in (light * .5, pack, loose)]; half = lambda a: a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2).mean((1, 3)); b8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype('u1')
Image.fromarray(np.stack([b8(half(p)) for p in pics], -1)).save(f'{BAKE}/tapa-clay.webp', quality=88, method=6)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'sky')); import pack as skypack
v = [skypack.webp(b8(p), 74) for p in pics[:2]]; head = json.dumps(dict(pics=[['light', len(v[0])], ['packed', len(v[1])]], pairs=[['clay', 'light', 'packed']], info=None), separators=(',', ':')).encode()
open(f'{BAKE}/tapa-clay-fine.bin', 'wb').write(struct.pack('<I', len(head)) + head + b''.join(v))

# ---- near by: 3 m of clay, its edges meeting
Z = 1024; px = 3 / Z; r2 = np.random.default_rng(5); n2 = lambda m: (lambda a: a / a.std())(gf(r2.normal(size=(Z, Z)), m / px, mode='wrap'))
def spots(n, a, b):            # n a square metre, a to b m round
    w = np.pad(r2.random((Z, Z)) < n * px * px, 0); big_ = np.tile(w, (3, 3)); d_, (iy, ix) = edt(~big_, sampling=px, return_indices=True); c = slice(Z, 2 * Z)
    r_ = (a + (b - a) * r2.random((Z, Z)) ** 2.2); rad = r_[iy[c, c] % Z, ix[c, c] % Z]; return np.sqrt(np.clip(1 - (d_[c, c] / (rad * (1 + .16 * n2(.015)))) ** 2, 0, 1)) * rad, big_
def shine(h): gy, gx = (lambda t: (np.gradient(t, px, axis=0)[Z:2 * Z, Z:2 * Z], np.gradient(t, px, axis=1)[Z:2 * Z, Z:2 * Z]))(np.tile(h, (3, 3))); return np.clip(1 + .45 * (gx + gy) / np.sqrt(1 + gx ** 2 + gy ** 2), .4, 1.6) * np.clip(1 + (h - gf(h, .02 / px, mode='wrap')) * 22, .55, 1.3)
clod = np.maximum(np.maximum(spots(260, .006, .022)[0] * .7, spots(28, .015, .045)[0] * .6), spots(900, .004, .009)[0] * .7) + .0022 * n2(.02) + .0012 * n2(.007)
plain = np.maximum(spots(90, .004, .010)[0] * .5, spots(5, .010, .022)[0] * .45) + .0011 * n2(.03) + .0006 * n2(.007)
cell = np.tile(r2.random((Z, Z)) < px * px * 95, (3, 3)); _, (iy, ix) = edt(~cell, return_indices=True);
lab = (iy % Z * Z + ix % Z)[Z:2 * Z, Z:2 * Z]; e = ((lab != np.roll(lab, 1, 0)) | (lab != np.roll(lab, 1, 1))).astype(float)
wy, wx = (np.rint(n2(.03) * 2.2).astype(int) for _ in 'ab'); yy, xx = np.mgrid[:Z, :Z]; e = e[(yy + wy) % Z, (xx + wx) % Z]; crack = np.clip(gf(e, .0045 / px, mode='wrap') * 2.6 * np.clip(.9 + .3 * n2(.12), .3, 1.2), 0, 1)
grey = lambda a: np.clip(.5 * a / a.mean(), 0, 1)
Image.fromarray(np.stack([b8(grey(shine(clod))), b8(grey(shine(plain))), b8(crack)], -1)).save(f'{BAKE}/tapa-clay-near.webp', quality=84, method=6)
for n_ in ('tapa-clay.webp', 'tapa-clay-fine.bin', 'tapa-clay-near.webp'): print(n_, os.path.getsize(f'{BAKE}/{n_}') // 1024, 'KB')
