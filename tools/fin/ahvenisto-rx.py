#!/usr/bin/env python3
"""Ahvenisto's rallycross course (src/race/ahvrx.json): its middle, both borders and where it is gravel, a metre a point.

Martin, 25 Dec 2026, with a 3D model of the place: "ahevinsto rallycross layout. unfortunately it seems to overlap partly with our
drift part". The model is a drone survey of the paddock from the spring of 2023, "Ahvenisto Race Circuit - Rallycross Track" by Timo
Korkalainen (Sketchfab, CC BY 4.0), the season rallycross came back there. It was fitted to the game's frame on the two open laser scans
(scale, turn, tilt: half the ground returns within 13 cm, the circuit's painted edges within 0.3 m) and the gravel's borders read
off it by hand, from above on a 5 m grid: `..._L`, `..._R` below. Nothing of the model itself is in the game.

The lap runs clockwise, as the circuit (the dust the cars drag out of the gravel lies on the tarmac at the end of each part of it): the main
straight, the gravel arc outside it, back to the straight's end, round the paddock's hairpin on the circuit's tarmac, the long gravel
beside the climb, its S and the left hander where the drift loop is now, across the circuit, the link and the nose of the tyre wall back
to the main straight. On the tarmac its borders are the circuit's own edges (ahvenisto-shape.json).

  python3 tools/fin/ahvenisto-rx.py            (numpy, scipy, shapely; a second)
"""
import json, os
import numpy as np
from scipy.interpolate import PchipInterpolator, splev, splprep
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import LineString, Polygon
from shapely.ops import split

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
S = json.load(open(f'{ROOT}/src/world/hml/ahvenisto-shape.json')); LAPL, LAPR = np.array(S['L'], float), np.array(S['R'], float); LN = len(LAPL)
D = json.load(open(f'{ROOT}/src/world/hml/ahvenisto-drift.json'))
lap = lambda E, a, b: E[np.arange(a, b if b > a else b + LN) % LN]

# ---- the gravel's borders, m in the game's frame, in the way it is driven: the arc outside the main straight ...
ARC_L = [[69, 47.2], [75.6, 49.4], [80, 52], [86.3, 56.4], [92.5, 61.8], [100, 66.8], [108.1, 71.4], [115, 76.2], [121.3, 81.2], [126.9, 86.3], [131.9, 92], [136.2, 98.1], [138.8, 104.4], [140.3, 110.4],
         [140.9, 116.3], [140.9, 122.5], [140.6, 128.8], [140, 135], [139.4, 141.3], [139.2, 147], [140, 152.5]]
ARC_R = [[86.3, 70.8], [93.8, 74.6], [100, 78.7], [106.3, 83], [112.5, 87.5], [118.6, 92.5], [123.2, 97.4], [126.9, 102.6], [129.1, 107.9], [130.3, 113.1], [130.6, 118.8], [130.1, 124.4], [129.4, 130], [128.4, 134.6]]
# ... and the long one from the paddock's hairpin to the link
LONG_L = [[14.4, 250.4], [8.6, 245], [2.1, 237.1], [-1.5, 230.7], [-5, 224.3], [-7.8, 217.1], [-9.7, 209.3], [-11.3, 200.9], [-12.5, 193.6], [-13.4, 186.4], [-14.1, 178.6], [-14.7, 171.6], [-15, 164.3], [-15.2, 155], [-15.5, 145],
          [-15.6, 136], [-15.5, 126.5], [-15, 117.6], [-14.4, 108.8], [-13.9, 102], [-13.4, 95.9], [-13.2, 90], [-13.1, 84.1], [-13.5, 78.4], [-14.8, 73.9], [-17.3, 69.8], [-20.2, 65.9], [-23.4, 62.3], [-27.4, 58.9], [-31.5, 56.3],
          [-35.6, 53.4], [-41.2, 49.2], [-46.5, 45.3], [-51.5, 41.1], [-56.9, 36.3], [-61.9, 31.3], [-65.6, 26.9], [-68.2, 22.8], [-69.6, 18.5], [-70.3, 13.6], [-70.6, 8.1], [-70.3, 2.7], [-69.6, -1.9], [-68.4, -5.8], [-66.2, -9.9], [-63.6, -14], [-61.1, -17.8]]
LONG_R = [[6.6, 222.8], [4.3, 217.9], [2.1, 212.1], [0, 206], [-1.9, 198.5], [-3.5, 191.4], [-4.4, 184.8], [-5, 177.3], [-5.4, 170], [-5.7, 162.5], [-5.9, 153.6], [-6.2, 145], [-6.3, 136], [-6.2, 126.5], [-5.6, 117.6], [-5, 108.8],
          [-4.3, 100], [-3.8, 91.8], [-3.4, 85.3], [-3.5, 79.8], [-4.5, 75.4], [-6.5, 70.6], [-9.1, 65.9], [-12, 61.2], [-15.2, 57.3], [-19.1, 53.4], [-23.2, 49.7], [-27.3, 46], [-31.5, 43.1], [-37.2, 40], [-42.5, 36.7], [-47.5, 33],
          [-51.9, 29.2], [-55.5, 25], [-58.1, 21.3], [-59.6, 17.3], [-60.3, 12.5], [-60.4, 6.3], [-59.7, 0.2], [-58.2, -4.3], [-56.3, -7.1], [-53.6, -9.9]]
# the link: over the circuit, past the painted kerb and up to the main straight on the left; the wall's end, the way into the paddock and the tyre wall round
# the nose on the right (Martin, 26 Dec 2026: "review the last corner. it makes an outside bump and not followng the barrier. this was in the videos too?" In
# both recordings the cars go close round a curved wall of black tyres there. It stood until 2023 and was gone when the drift course was built, so in
# the game the border went round nothing: the wall is back for whoever is on the rallycross, `NOSE` of rxside.js, 0.7 m and more inside this
# border). The outside goes round with it, some 12 m from it in one even bend, and comes down to the straight's painted edge
LINK_L = [[-58.5, -21.8], [-55.3, -26.2], [-51.8, -31], [-47.8, -36.6], [-43.3, -42.2], [-38.1, -46.8], [-32.3, -49.7], [-26, -50.8], [-19.4, -49.9], [-12, -46.9], [-4, -42.3], [4, -36.9]]
LINK_R = [[-49, -14.6], [-45.2, -18.4], [-41.9, -22.6], [-39.1, -27], [-36.9, -31.3], [-34.2, -35.4], [-31, -38.1], [-27.4, -39.1], [-23.9, -38.7], [-20.6, -36.6], [-14.6, -31.7], [-8, -26.1]]

# where it goes from the circuit's edge to the gravel's and back, on the tarmac
OUT_R, IN_R = [[70.5, 74.5], [77.5, 73.2], [82.5, 71]], [[127.4, 139], [126.8, 145], [127.4, 152]]
HAIR_R = [[16.2, 236.4], [10.6, 229]]
# the way it is driven, roughly: only to begin from
WAY = [[-20, -45], [5, -25], [28, 5], [50, 38], [68, 58], [90, 65], [110, 78], [127, 93], [134, 108], [136, 122], [134.5, 138], [135, 152], [148, 175], [160, 200], [169, 225], [165, 247], [148, 265], [120, 279], [92, 284],
       [62, 281], [38, 270], [22, 251], [8, 234], [-3, 212], [-9, 188], [-10.5, 160], [-11, 130], [-9.5, 105], [-8.5, 83], [-13, 68], [-24, 55], [-40, 45], [-55, 32], [-64, 17], [-65.5, 3], [-61, -11], [-53, -21], [-44, -31], [-34, -43]]
STEP, NARROW = 1.0, 6.0
# round the paddock's hairpin the insides are shut (he, the same day: "in rallycross videos it did not use the inside / ideall line and had some things to make the cars
# follow a more outside line? review videos"; so it was, in 1995 and in 1999): a row of tyre stacks and orange posts comes out from the inner rail at the
# first right hander and keeps the cars out by the painted edge, and a second slants over the circuit's road to where its kerb begins and sends them out onto
# the gravel. The rows are rxside.js's, only there for a car on the rallycross; here is the border they stand along: how wide the
# way is at a course point, from the left border, nothing said from the first to the second and past the last
ROWS = [[(214, 0), (226, 8.9), (238, 7.7), (252, 7.0), (284, 7.0), (297, 8.4), (311, 0)], [(446, 0), (454, 7.9), (460, 6.7), (466, 7.0), (470, 7.3), (474, 7.9), (478, 8.9), (482, 10.0), (486, 10.7), (490, 11.0), (494, 11.1), (499, 0)]]
GRAVEL = [[74, 190], [484, 765]]          # course points
CHECKS = [200, 480]                      # the end of the first gravel, the start of the second

near = lambda E, p: int(np.argmin(((E - np.array(p)) ** 2).sum(1)))


def border(parts, even=0.06):
    p = np.concatenate([np.array(q, float) for q in parts]); p = p[np.r_[True, np.hypot(*np.diff(p, axis=0).T) > 0.4]]
    if np.hypot(*(p[0] - p[-1])) < 0.4: p = p[:-1]
    p = np.vstack([p, p[:1]]); t, _ = splprep(p.T, s=len(p) * even ** 2 * 2, per=1, k=3)
    return np.array(splev(np.linspace(0, 1, 5000, endpoint=False), t)).T


a0, a1, b0, b1 = near(LAPL, [11.8, -31]), near(LAPL, [62.5, 43.5]), near(LAPL, [143.2, 161.7]), near(LAPL, [19, 256.3])
c0, c1, d0, d1 = near(LAPR, [0.2, -20.6]), near(LAPR, [60.3, 63.3]), near(LAPR, [132.4, 163.7]), near(LAPR, [23.3, 246])
left = border([lap(LAPL, a0, a1), ARC_L, lap(LAPL, b0, b1), LONG_L, LINK_L])
right = border([lap(LAPR, c0, c1), OUT_R, ARC_R, IN_R, lap(LAPR, d0, d1), HAIR_R, LONG_R, LINK_R])
rl, rr = LineString(np.vstack([left, left[:1]])), LineString(np.vstack([right, right[:1]]))


def ring(p, s):
    q = np.vstack([p, p[:1]]); t, _ = splprep(q.T, s=len(q) * s ** 2, per=1, k=3); d = np.array(splev(np.linspace(0, 1, 8000), t)).T
    l = np.r_[0, np.cumsum(np.hypot(*np.diff(d, axis=0).T))]; n = int(round(l[-1] / STEP)); u = np.arange(n) * l[-1] / n
    return np.c_[np.interp(u, l, d[:, 0]), np.interp(u, l, d[:, 1])], l[-1]


def sides(p):
    """each point's way to the left and how far the borders are that way and the other"""
    t = np.roll(p, -2, 0) - np.roll(p, 2, 0); t /= np.hypot(*t.T)[:, None]; nl = np.c_[t[:, 1], -t[:, 0]]; out = []
    for E, s in ((rl, 1), (rr, -1)):
        w = []
        for q, n in zip(p, nl):
            hit = E.intersection(LineString([q - n * s * 3, q + n * s * 40])); pts = [np.array(g.coords[0]) for g in getattr(hit, 'geoms', [hit])] if not hit.is_empty else []
            w.append(min([(h - q) @ n * s for h in pts], key=abs, default=np.nan))
        w = np.array(w); bad = np.isnan(w); w[bad] = np.interp(np.flatnonzero(bad), np.flatnonzero(~bad), w[~bad]); out.append(w)
    return nl, *out


P, _ = ring(np.array(WAY, float), 0.5)
for k in range(30):
    n, wl, wr = sides(P); P, length = ring(P + n * ((wl - wr) / 2 * 0.6)[:, None], 0.35 if k < 25 else 0.25)
# point 0 at the double white line by the control tower, the circuit's own painted finish
LINE = [29.3, 6]; P = np.roll(P, -near(P, LINE), 0)
n, wl, wr = sides(P)
# (beside the drift course's west wall the left border keeps clear of its concrete)
WEST = np.array(max((r['pts'] for r in D['runs']), key=lambda q: -min(p[0] for p in q)), float)
for i in range(700, 790):
    hit = LineString([P[i], P[i] + n[i] * 12]).intersection(LineString(WEST))
    if not hit.is_empty: wl[i] = min(wl[i], P[i % len(P)].dot(n[i]) * -1 + np.array(hit.coords[0]).dot(n[i]) - 0.9)
wl = gaussian_filter1d(np.minimum(wl, np.roll(wl, 2)), 1.5, mode='wrap')
for row in ROWS:
    q = np.array(row, float); i = np.arange(int(q[0, 0]), int(q[-1, 0]) + 1); q[[0, -1], 1] = (wl + wr)[[i[0], i[-1]]]
    wr[i] = np.minimum(wr[i], PchipInterpolator(*q.T)(i) - wl[i])
L, R = P + n * wl[:, None], P - n * wr[:, None]
N = len(P); assert (wl + wr).min() > NARROW
print(f'{N} points, {length:.1f} m, {(wl + wr).min():.1f} to {(wl + wr).max():.1f} m wide, median {np.median(wl + wr):.1f}')

# ---- the one line every track here starts over (Martin, the same evening: "start whichever trac you want going over the start line and
# thien yiyu have options where turn by your won"): the timed lap's, where this course comes over it
C = json.load(open(f'{ROOT}/src/race/ahvenisto.json'))['pts']; c0, c1 = np.array(C[0][:2]), np.array(C[1][:2]); way = (c1 - c0) / np.hypot(*(c1 - c0))
near0 = [i for i in range(N) if np.hypot(*(P[i] - c0)) < 14]; FINISH = min(near0, key=lambda i: abs((P[i] - c0) @ way))

# ---- where it is gravel: always outside the drift loop's own tarmac, and on that only for a car that comes along the gravel (`both`)
lapRoad = Polygon(LAPL, [LAPR]) if Polygon(LAPL).area > Polygon(LAPR).area else Polygon(LAPR, [LAPL])
lapRoad = lapRoad.buffer(0).buffer(0.15)
ribbon = lambda a, b, pad=0: Polygon(np.vstack([L[a:b + 1], R[a:b + 1][::-1]])).buffer(0).buffer(pad)
parts = lambda g, least=6: [q for q in getattr(g, 'geoms', [g]) if q.area > least]
soft = lambda g: g.buffer(-0.5).buffer(0.5)
# (the drift course's plastic barrier parts the two: before it the ground is gravel, behind it lies the event's own new tarmac)
F = np.array(D['fence'], float); e0, e1 = F[0] - F[2], F[-1] - F[-3]
BARRIER = LineString(np.vstack([F[0] + e0 / np.hypot(*e0) * 15, F, F[-1] + e1 / np.hypot(*e1) * 40]))
always, both = [], []
for a, b in GRAVEL:
    for g in parts(split(ribbon(a, b).difference(lapRoad), BARRIER)):
        far = near(P, [g.representative_point().x, g.representative_point().y]) > 650
        (both if far else always).extend(parts(soft(g)))
# (a soft hand's width round the gravel that is always there, never on the lap's own road)
faint = [q for g in always for q in parts(g.buffer(0.55).difference(lapRoad))]
line = lambda q: [[round(x, 2), round(z, 2)] for x, z in q.simplify(0.05).exterior.coords[:-1]]
# nothing solid or tall stands in here (`open`, with room beside it): the rail outside the main straight, the drift course's plastic barrier,
# the stand's ends and the event's boards give way for good ("a hole can be make into the drift barrier which can be there permanently")
OPEN = [ribbon(a, b, 0.9).difference(lapRoad.buffer(0.2)) for a, b in ((62, 200), (474, 656))]
fmt = lambda q: [[round(float(x), 2), round(float(z), 2)] for x, z in q]
out = {'name': 'AHVENISTO RALLYCROSS', 'step': 1, 'length': round(float(length), 1), 'finish': FINISH, 'checkpoints': CHECKS, 'spawn': (FINISH - 50) % N, 'gravel': GRAVEL,
       'always': [line(q) for q in always], 'soft': [line(q) for q in faint], 'both': [line(q) for q in both], 'open': [line(q) for o in OPEN for q in parts(o) if any(q.intersection(g).area > 100 for g in always)], 'walls': [], 'pts': fmt(P), 'L': fmt(L), 'R': fmt(R)}
json.dump(out, open(f'{ROOT}/src/race/ahvrx.json', 'w'), separators=(',', ':'))
# (the line alone, from the timing line on, for the small marks in the lists of every ?fin=1 page: src/race/trackpick.js)
MODEL = {'by': 'Timo Korkalainen', 'licence': 'CC BY 4.0', 'url': 'https://sketchfab.com/3d-models/ahvenisto-race-circuit-rallycross-track-20f5d0c0c1e24f4fbea45270f333988c'}
json.dump({'length': round(float(length), 1), 'model': MODEL, 'pts': [[round(float(P[(FINISH + i) % N][0]), 1), round(float(P[(FINISH + i) % N][1]), 1)] for i in range(0, N, 6)]}, open(f'{ROOT}/src/race/ahvrxline.json', 'w'), separators=(',', ':'))
print('the line at point', FINISH, '; always gravel', [round(q.area) for q in always], 'm2; tarmac for the drift', [round(q.area) for q in both], 'm2')
