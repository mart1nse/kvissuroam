#!/usr/bin/env python3
"""Merivälja tee and Pirita tee by the Pirita-Kose lap, the side the lap does not use (Martin 2 Dec 2026).

Usage:  python3 tools/tln/piritafar.py TAR_aluskaart_gdb_20261027.gdb.zip lap.json [--write]

Writes public/data/tln/piritafar.json for src/world/tln/piritafar.js: the other carriageway's real outline, the
footway beyond it, its lines, lamps and one crossing, from the Kloostrimetsa lights to the Rummu lights, without the
Pirita bridge. From the city's base map (Tallinna aluskaart, 27 Oct 2026: land cover t02_51_maakate, lamp posts
t02_72_seadeldis); the lines' places across the carriageway were read by eye off the Land Board's 2025 air photo
straightened along the lap (10 cm a pixel) and are the table in lines() below.

lap.json is the running game's own account of the lap, written by tools/tln/piritafar-dump.mjs on a dev server: the
lap road's width at each lap point (pirita.js lay().W), every tyre stack of the Merivälja and Rummu walls, the lap's
props. The zone this file paints is made from it, so that nothing of the lap is painted over:
  - it begins GUARD m past the lap road's edge (the road's half width at that lap point), and TYRE m past any tyre
    stack within 3.5 m along the road, whichever is further out;
  - it ends PAD m past the other carriageway's far kerb;
  - along the road it is the two stretches SECT (metres from lap point I0): from past the Merivälja wall's start,
    where it crosses the outer carriageway, to 12 m before the Pirita bridge, and from 12 m past the bridge to just
    before the Rummu lights' crossing.
A lamp goes in only beside the other carriageway (none on the median's near side), not within 6 m of a lamp or sign
already there, nor within 4 m of a tyre stack. `node tools/pirita-far-test.mjs` checks the result against the game.

Needs pyogrio, shapely 2, numpy, scipy. Frame: s metres along the lap from lap point I0, o metres to its right.
"""
import json, math, os, sys
import numpy as np
import pyogrio
import shapely
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from scipy.spatial import cKDTree

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
I0, I1 = 2190, 2595
GUARD, TYRE, PAD = 2.2, 2.0, 5.5
SECT = [(64, 233), (411, 712)]
ZEBRA, ROADLAMP, SIGNAL = 7, 43, 2

gdb, dump = sys.argv[1], json.load(open(sys.argv[2]))
if gdb.endswith('.zip'): gdb = '/vsizip/' + gdb
P = np.array(json.load(open(os.path.join(ROOT, 'src', 'race', 'pirita.json')))['pts'])[:, :2]

# ---------------------------------------------------------------- the lap's frame, a point every metre
seg = np.hypot(*np.diff(P[I0:I1 + 1], axis=0).T); SL = np.concatenate([[0], np.cumsum(seg)])
def lap_at(s):
    s = min(max(s, 0), SL[-1] - 1e-6); k = min(len(seg) - 1, max(0, np.searchsorted(SL, s, side='right') - 1)); f = (s - SL[k]) / seg[k]
    return P[I0 + k] + (P[I0 + k + 1] - P[I0 + k]) * f, I0 + k + f
ss = np.arange(0, SL[-1], 1.0)
FP, FT, FN, FI = [], [], [], []
for s in ss:
    p, i = lap_at(s); a, _ = lap_at(s - 6); b, _ = lap_at(s + 6); t = (b - a) / np.hypot(*(b - a))
    FP.append(p); FT.append(t); FN.append([-t[1], t[0]]); FI.append(i)
FP, FT, FN, FI = map(np.array, (FP, FT, FN, FI))
tree = cKDTree(FP)
def so(x, z):
    d, k = tree.query([x, z]); v = np.array([x, z]) - FP[k]; return ss[k] + v @ FT[k], v @ FN[k]
def at(s, o):
    k = min(len(ss) - 2, max(0, int(s))); f = s - ss[k]
    p = FP[k] + (FP[k + 1] - FP[k]) * f; n = FN[k] + (FN[k + 1] - FN[k]) * f; n /= np.hypot(*n); t = FT[k] + (FT[k + 1] - FT[k]) * f; t /= np.hypot(*t)
    return p + n * o, t

# ---------------------------------------------------------------- how near the lap the zone may come
W = np.array(dump['W'])
half = np.interp(ss, np.interp(np.arange(I0, I1), FI, ss), W[I0:I1] / 2)
tyres = np.array([q[:2] for q in dump['kurv'] + dump['meri'] + dump['back']])
tso = np.array([so(x, z) for x, z in tyres])
guard = half + GUARD
for k, s in enumerate(ss):
    m = np.abs(tso[:, 0] - s) < 3.5
    if m.any(): guard[k] = max(guard[k], tso[m, 1].max() + TYRE)
guard = np.array([guard[max(0, k - 3):k + 4].max() for k in range(len(ss))])

# ---------------------------------------------------------------- the base map's ground
bb = (P[I0:I1, 0].min() - 80 + 548000, 6592000 - P[I0:I1, 1].max() - 80, P[I0:I1, 0].max() + 80 + 548000, 6592000 - P[I0:I1, 1].min() + 80)
def read(layer):
    meta, _, geom, fields = pyogrio.raw.read(gdb, layer=layer, bbox=bb)
    g = shapely.force_2d(shapely.from_wkb(geom))
    g = shapely.transform(g, lambda c: np.stack([c[:, 0] - 548000, 6592000 - c[:, 1]], 1))
    return g, dict(zip(meta['fields'], fields))
g, f = read('t02_51_maakate')
g = [shapely.make_valid(q) for q in g]; ty = np.array([int(t) for t in f['tyyp_id']])
drive = unary_union([q for q, t in zip(g, ty) if t in (100, 110, 310)]).buffer(0.05).buffer(-0.05)      # carriageways and drivable areas
walk = unary_union([q for q, t in zip(g, ty) if t == 410])                                                # footways and cycle tracks
shapely.prepare(drive)

# the other carriageway's kerbs at each metre: the first run of tarmac past the median (or at the guard where the
# median is all tyre wall), a side street's mouth bridged from its neighbours
OG = np.arange(0, 60, 0.25)
inner = np.full(len(ss), np.nan); outer = np.full(len(ss), np.nan)
for k in range(len(ss)):
    pts = FP[k][None, :] + FN[k][None, :] * OG[:, None]
    m = shapely.contains_xy(drive, pts[:, 0], pts[:, 1])
    j = a = np.searchsorted(OG, guard[k])
    while a < len(OG) and m[a]: a += 1
    if a - j > 8 / 0.25 or a == len(OG): a = j
    else:
        while a < len(OG) and not m[a]: a += 1
    b = a
    while b < len(OG) and m[b]: b += 1
    if a < len(OG): inner[k] = OG[a]; outer[k] = OG[min(b, len(OG) - 1)]
bad = np.isnan(outer) | np.isnan(inner) | ((outer - inner) > 15)
outer[bad] = np.interp(ss[bad], ss[~bad], outer[~bad]); inner[bad] = np.interp(ss[bad], ss[~bad], inner[~bad])
outer = np.array([np.median(outer[max(0, k - 4):k + 5]) for k in range(len(ss))])
inner = np.array([np.median(inner[max(0, k - 3):k + 4]) for k in range(len(ss))])
INN = lambda s: float(np.interp(s, ss, inner)); OUT = lambda s: float(np.interp(s, ss, outer)); GU = lambda s: float(np.interp(s, ss, guard))

def zone(a, b):
    ks = [k for k in range(len(ss)) if a <= ss[k] <= b]
    return Polygon([FP[k] + FN[k] * guard[k] for k in ks] + [FP[k] + FN[k] * (outer[k] + PAD) for k in reversed(ks)]).buffer(0)
R = [zone(a, b) for a, b in SECT]; RU = unary_union(R)
car = drive.intersection(RU).buffer(-0.15).buffer(0.15)
foot = walk.intersection(RU).difference(drive).buffer(-0.15).buffer(0.15)
def band(s0, s1, f0, f1, step=2.0):
    S = list(np.arange(s0, s1, step)) + [s1]
    return Polygon([at(s, f0(s))[0] for s in S] + [at(s, f1(s))[0] for s in reversed(S)]).buffer(0)
# the paved pad on the median side of Merivälja tee's other carriageway (s 152-206): paving, not carriageway
pad = band(152, 206, lambda s: GU(s) - 0.2, lambda s: 10.15).intersection(car)
car = car.difference(pad).buffer(0); foot = unary_union([foot, pad]).buffer(0)

# ---------------------------------------------------------------- the lines (traffic runs up the metres, as the lap)
bars = []
def line(s0, s1, o, pattern=None, w=0.13):
    on, gap = pattern or (4, 0)
    s = s0
    near = car.buffer(0.3)
    while s + on <= s1 + 0.01:
        a, _ = at(s, o(s)); b, _ = at(s + on, o(s + on))
        if RU.contains(Point(a)) and RU.contains(Point(b)) and near.contains(Point((a + b) / 2)): bars.append([a[0], a[1], b[0], b[1], w])
        s += on + gap
LANE, BAY, LONG, POCKET = (1.3, 2.7), (1, 3), (3, 3), (1, 1)
rel = lambda d: (lambda s: INN(s) + d)          # metres from the carriageway's kerb by the median
ab = lambda o: (lambda s: o)                    # metres from the lap line
def lines():
    # Merivälja tee, s 64-150: two lanes and the bus bay's line
    line(64, 150, rel(3.5), LANE)
    line(86, 120, rel(6.9), BAY); line(120, 132, rel(6.9))
    # ... s 160-218: three lanes up to the crossing before the bridge, solid for the last 30 m
    for o in (11.1, 14.4): line(160, 186, ab(o), LANE); line(186, 218, ab(o))
    # Pirita tee, s 411-590: a metre of shoulder by the median (short dashes past the paved gap in it), two lanes
    line(411, 432, rel(1.0)); line(432, 446, rel(1.0), POCKET); line(446, 590, rel(1.0))
    line(411, 590, rel(4.2), LANE); line(411, 590, rel(6.9))
    # ... s 624-716: four lanes to the Rummu lights
    line(624, 700, rel(3.0), BAY); line(700, 716, rel(3.0)); line(624, 700, rel(5.9), LANE); line(700, 716, rel(5.9))
    line(640, 700, rel(8.9), LONG); line(700, 716, rel(8.9))
    # stop lines before the two crossings
    for s, o0, o1 in [(219.5, 10.0, 18.3), (591.5, INN(591.5) + 0.4, INN(591.5) + 7.0)]:
        a, _ = at(s, o0); b, _ = at(s, o1); bars.append([a[0], a[1], b[0], b[1], 0.4])
lines()

# ---------------------------------------------------------------- props: [kind, x, z, bearing, extra] (src/world/props.js)
bear = lambda t: math.degrees(math.atan2(t[0], -t[1]))
props = []
p, t = at(596.5, INN(596.5) + 3.7); props.append([ZEBRA, p[0], p[1], bear(t), 7])            # the crossing by Supluse puiestee
for o in (INN(591.9) - 0.7, OUT(591.9) + 0.7):
    p, t = at(591.9, o); props.append([SIGNAL, p[0], p[1], bear(t) + 180, 0])
old = [(x, z) for _, x, z, _, _ in dump['props']]
pj = json.load(open(os.path.join(ROOT, 'public', 'data', 'tln', 'props.json')))
for a in pj['sectors'].values():
    for i in range(0, len(a), pj['stride']):
        if a[i] in (0, 9, 41, 43, 44, 45, 57) and bb[0] - 548000 < a[i + 1] < bb[2] - 548000 and 6592000 - bb[3] < a[i + 2] < 6592000 - bb[1]: old.append((a[i + 1], a[i + 2]))
ot, tt = cKDTree(np.array(old)), cKDTree(tyres)
g, f = read('t02_72_seadeldis')
Rl, near = RU.buffer(1.0), car.buffer(0.3)
for q, h in zip(g, f['k6rgus']):
    x, z = q.x, q.y
    if int(h) < 8 or not Rl.contains(Point(x, z)) or near.contains(Point(x, z)): continue
    s, o = so(x, z)
    if 588 < s < 604: continue                                    # the crossing's own posts: its lights stand there
    if o < INN(s) - 2.5: continue                                 # none on the median's near side
    if ot.query([x, z])[0] < 6 or tt.query([x, z])[0] < 4: continue
    props.append([ROADLAMP, x, z, bear(FT[min(len(ss) - 1, int(s))]) + (-90 if o > (INN(s) + OUT(s)) / 2 else 90), 0])

# ---------------------------------------------------------------- out, in decimetres
def rings(geom, simp=0.12):
    out = []
    geom = geom.simplify(simp)
    for pg in (geom.geoms if hasattr(geom, 'geoms') else [geom]):
        if pg.geom_type != 'Polygon' or pg.area < 1.5: continue
        r = lambda c: [int(round(v * 10)) for xy in list(c.coords)[:-1] for v in xy]
        out.append([r(pg.exterior)] + [r(h) for h in pg.interiors if Polygon(h).area > 0.5])
    return out
data = {
    'note': 'tools/tln/piritafar.py: the other carriageway, median side and footway of Merivälja tee and Pirita tee by the Pirita-Kose lap (shapes in dm)',
    'zone': [rings(r, 0.05)[0][0] for r in R], 'car': rings(car.intersection(R[1])), 'carM': rings(car.intersection(R[0])), 'walk': rings(foot),
    'bars': [[round(v, 2) for v in b] for b in bars],
    'props': [[q[0], round(q[1], 1), round(q[2], 1), round(q[3]) % 360, q[4]] for q in props],
}
txt = json.dumps(data, separators=(',', ':'))
print(f"zone {[round(r.area) for r in R]} m2, carriageway {round(car.area)} m2, footway {round(foot.area)} m2, {len(bars)} line bars, {sum(1 for q in props if q[0] == ROADLAMP)} lamps, {len(txt)} bytes")
print('nearest the lap road edge:', round(float((guard - half).min()), 2), 'm')
if '--write' in sys.argv: open(os.path.join(ROOT, 'public', 'data', 'tln', 'piritafar.json'), 'w').write(txt)
