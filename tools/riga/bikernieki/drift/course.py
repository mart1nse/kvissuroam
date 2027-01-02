"""The Drift Masters course of Riga's round (Biķernieki, July 2026) for the game: src/world/riga/bikernieki-drift.json.

    <venv python> tools/riga/bikernieki/drift/course.py [lines.json]

It lies on tarmac that is there: the circuit from its start gate on (lap metres 3120 to 3440), then straight on over the kart tarmac, round the loop south of it
and up onto the circuit's main straight, against its way. The round's published track map says what is where. Where it leaves the circuit, its borders, kerbs
and walls are the true ones of ../corner.py, which the rallycross and the circuit go by too; this file only says which of them it follows.
lines.json: what came out, to lay over a picture.
"""
import json
import os
import sys

import numpy as np
import shapely
from scipy.optimize import linprog

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import corner as C  # noqa: E402
import frame as F  # noqa: E402

OUT = f'{F.ROOT}/src/world/riga/bikernieki-drift.json'
STEP = 4.0
NONE = 9.0                                     # (no painted edge on that side: a wall, or open tarmac)
M0, M1 = 3120.0, 3430.0                        # the circuit's metres it is on
SCORE, MUST = 3165.0, 3199.0                   # where the slide is to begin (the line across the road), where it must have


def even(l, step):
    l = np.asarray(l, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(l, axis=0).T))]
    n = max(1, int(round(d[-1] / step)))
    s = np.linspace(0, d[-1], n + 1)
    return np.c_[np.interp(s, d, l[:, 0]), np.interp(s, d, l[:, 1])]


def smooth(l, times):
    for _ in range(times):
        l = np.r_[l[:1], l[:-2] * 0.25 + l[1:-1] * 0.5 + l[2:] * 0.25, l[-1:]]
    return l


def hit(a, u, line, far=16.0):
    """How far from a along u the line is met (None: it is not)."""
    best = None
    for b, c in zip(line[:-1], line[1:]):
        e = c - b
        det = u[0] * -e[1] + u[1] * e[0]
        if abs(det) < 1e-9:
            continue
        r = b - a
        t, k = (r[0] * -e[1] + r[1] * e[0]) / det, (u[0] * r[1] - u[1] * r[0]) / det
        if 0 <= k <= 1 and 0 < t < far and (best is None or t < best):
            best = t
    return best


pts = lambda *l: np.array(l, float)
rim = lambda m, side: F.at(m, side * F.W[(m / 2).astype(int) % F.N] / 2)
met = lambda q: F.of(pts(q[0]), pts(q[1]))[0][0]                 # the circuit's metre beside a place
# its borders. Left: the circuit's, the painted curve off the stand side, the grass triangle's kerb, the painted arc round inside the loop, the finish.
# Right: the circuit's, the curved kerb at its end, then one even curve: the white line before the tyre wall, over the access road's mouth, off the kerb and along the loop's wall
edgeL = np.r_[rim(np.arange(M0 - 8, met(C.NORTH[0]) - 3, 2), -1), pts(*C.NORTH), pts(*C.TIP), pts(*C.ARC)[1:], pts([7895.3, -1549.5], [7893.5, -1555.2], [7893.0, -1558.0])]
edgeR = np.r_[rim(np.arange(M0 - 8, met(C.ENTRY[0]) - 1, 2), 1), pts(*C.ENTRY), pts(*C.RIGHT)[1:], pts([7904.2, -1555.8])]
WALL = pts(*C.WALL)
FINISH = pts([7893.5, -1555.2], [7904.2, -1555.8])


def between(a, b):
    """The middle of the road from the right border's nearest places on the left one, where the two go on together."""
    line = shapely.LineString(b)
    out = []
    for q in even(a, 1.0):
        k = line.interpolate(line.project(shapely.Point(q)))
        out.append((q + [k.x, k.y]) / 2)
    return np.array(out)


on = np.arange(M0, M1 + 0.1, 4)
part = between(edgeR[np.nonzero(edgeR[:, 1] > F.at([M1 + 12], [0.0])[0][1])[0][0]:], edgeL)
# (and past the finish some 32 m up the straight, where a car runs out)
mid = np.r_[F.at(on, np.zeros(len(on))), part, pts([7897.9, -1560.5], [7896.0, -1568.0], [7893.3, -1577.0], [7889.6, -1586.5])]
for _ in range(3):
    mid = smooth(even(mid, 1.0), 14)
mid = smooth(even(mid, STEP), 1)
N = len(mid)
S = np.r_[0, np.cumsum(np.hypot(*np.diff(mid, axis=0).T))]
T = np.gradient(mid, axis=0)
T /= np.hypot(*T.T)[:, None]
RIGHTWARD = np.c_[-T[:, 1], T[:, 0]]


def sof(q):
    """Metres along the course of a place, and metres to its right."""
    best = (9e9, 0, 0)
    for i in range(N - 1):
        d = mid[i + 1] - mid[i]
        k = np.clip(((q - mid[i]) @ d) / (d @ d), 0, 1)
        e = q - mid[i] - d * k
        if e @ e < best[0]:
            best = (e @ e, S[i] + (S[i + 1] - S[i]) * k, (d[0] * e[1] - d[1] * e[0]) / np.hypot(*d))
    return best[1], best[2]


def spot(s, q):
    i = min(N - 2, max(0, int(np.searchsorted(S, s, 'right')) - 1))
    k = (s - S[i]) / (S[i + 1] - S[i])
    u = RIGHTWARD[i] * (1 - k) + RIGHTWARD[i + 1] * k
    return mid[i] * (1 - k) + mid[i + 1] * k + u / np.hypot(*u) * q


edge = []
for i in range(N):
    l, r = hit(mid[i], -RIGHTWARD[i], edgeL), hit(mid[i], RIGHTWARD[i], edgeR)
    edge.append([l if l is not None and l < 12 else NONE, r if r is not None and r < 12 else NONE])
edge = np.array(edge)
fin, _ = sof(FINISH.mean(0))
start, _ = sof(F.at([SCORE], [0.0])[0])
must, _ = sof(F.at([MUST], [0.0])[0])


def strip(line, a, b, wide, side, n=1.5, gap=0.15):
    """A zone's outline along a border from s a to s b, `wide` m into the road."""
    k = np.linspace(a, b, max(3, int((b - a) / n)))
    rim, inner = [], []
    for s in k:
        u = (spot(s, 1) - spot(s, 0)) * side
        d = hit(spot(s, 0), u, line)
        if d is None:
            sys.exit(f'no border at {s:.1f}')
        rim.append(spot(s, side * (d - gap)))
        inner.append(spot(s, side * (d - gap - wide)))
    w = np.array(inner)
    for _ in range(3):
        w[1:-1] = (w[:-2] + 2 * w[1:-1] + w[2:]) / 4           # (its own side runs even where the border has a corner: a wall's sections)
    return [[round(float(v), 2) for v in q] for q in rim + [list(q) for q in w][::-1]]


def even_strip(line, a, b, wide, side, gap=0.15, n=1.0):
    """The same with both sides one even curve, for a long zone beside a border that has a corner in it, where the circuit's edge ends and the next line begins
    (Martin, 2 Jan 2027, of zone 4: "odd shape of the right hand side longer clip zone on the main straight. make it look nice"): the cubic nearest the border
    that stays `gap` m and more inside the border all the way, `wide` m across everywhere, its ends square to it."""
    k = np.linspace(a, b, 4 * int(b - a))
    rim = np.array([spot(s, side * hit(spot(s, 0), (spot(s, 1) - spot(s, 0)) * side, line)) for s in k])
    o, u = rim[0], rim[-1] - rim[0]
    long = np.hypot(*u); u = u / long; v = np.array([-u[1], u[0]]) * side                  # (v: out over the border)
    x, y = (rim - o) @ u, (rim - o) @ v
    c = linprog(-np.array([np.mean((x / long) ** i) for i in range(4)]), A_ub=np.array([(x / long) ** i for i in range(4)]).T, b_ub=y - gap, bounds=[(None, None)] * 4).x
    t = np.linspace(0, 1, int(long / n) + 1)
    p = o + np.outer(t * long, u) + np.outer(sum(c[i] * t ** i for i in range(4)), v)
    d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None]
    q = p - np.c_[-d[:, 1], d[:, 0]] * side * wide
    print('even zone: from the border', (y - sum(c[i] * (x / long) ** i for i in range(4))).min().round(2), 'to', (y - sum(c[i] * (x / long) ** i for i in range(4))).max().round(2), 'm')
    return [[round(float(w), 2) for w in e] for e in [*p, *q[::-1]]]


sm = lambda m: sof(F.at([float(m)], [0.0])[0])[0]
TIP = even(np.r_[pts(*C.NORTH)[-1:], pts(*C.TIP)], 0.5)
at_z = lambda l, z: l[int(np.argmin(np.abs(l[:, 1] - z)))]
loop = WALL[np.nonzero(WALL[:, 1] > -1554)[0][0] - 1:]         # (from where the worn strip at its foot ends)
loop = loop[:np.nonzero(loop[:, 1] < -1550.4)[0][-1] + 1]
ALONG = np.linspace(C.ZONE_OFF[0][0], C.ZONE_OFF[-1][0], 81)
zones = {
    1: strip(edgeL, sm(3172), sm(3255), 1.7, -1),
    2: strip(edgeR, sm(3300), sm(3322), 1.3, 1),
    4: even_strip(edgeR, sm(3415), sof(at_z(edgeR, -1645.5))[0], 1.4, 1),
    5: strip(TIP, sof(at_z(TIP, -1609.0))[0], sof(at_z(TIP, -1601.2))[0], 2.2, -1, 1.0, 0.1),        # the white box painted beside the triangle's kerb
    6: np.round(np.r_[C.along(C.LOOP, ALONG, 0.35), C.along(C.LOOP, ALONG, C.zone_off(ALONG))[::-1]], 2).tolist(),      # between the wall and the white line sprayed along it (../corner.py)
}
a = F.at([3368.0], [-F.W[1684] / 2 + 1.3])[0]
t = F.T[1684]
inner = [round(float(a[0]), 2), round(float(a[1]), 2), round(float(np.arctan2(t[0], -t[1])), 3), 3]
# where the road parts from the circuit's: its middle over the circuit's left border and out
m, q, out = F.of(mid[:, 0], mid[:, 1])
off = next(i for i in range(N) if S[i] > sm(3400) and out[i] > 0.5)
r2 = lambda l: [[round(float(v), 2) for v in e] for e in l]
# the ground a car on a run is on: its road and some metres, the loop out to its wall
lane = [spot(S[i], -min(edge[i][0], 7) - 1) for i in range(0, N, 2)] + [spot(S[i], min(edge[i][1], 9.5) + 1) for i in range(N - 1, -1, -2)]
# the tarmac of the corner, from the grass triangle's kerb over the mouth and round the lower green to the loop's wall and the tyre wall in the west: the map's
# photo is ten years older, with lawn between the loop and the start straight
behind = lambda l, d: l + d * (l - [7875, -1540]) / np.hypot(*(l - [7875, -1540]).T)[:, None]
PAD = np.r_[pts(*C.TIP)[:1] + [0.1, -3.3], pts(*C.TIP), pts([7866.1, -1587.0], [7867.0, -1586.1], [7868.6, -1585.7], [7881.5, -1584.5], [7884.0, -1579.5]), pts(*C.LOWER_NE)[:1], pts(*C.LOWER),
            pts([7863.2, -1557.9], [7866.2, -1558.6], [7868.3, -1557.6], [7870.2, -1555.0], [7876.0, -1552.8], [7882.5, -1555.7], [7888.6, -1559.0], [7891.6, -1558.3], [7894.6, -1556.5], [7904.6, -1531.0], [7903.3, -1529.6]),
            behind(WALL[WALL[:, 0] < 7897.9][::-1][:30], 0.6), pts([7850.9, -1588.0], [7848.6, -1595.0], [7852.6, -1595.9]), pts(*C.BLOCK)[::-1] - [0.3, 0], pts(*C.TYRES)[::-1][:5] - [0.3, 0], pts([7846.2, -1641.5], [7850.5, -1643.5], [7862.5, -1621.5])]
if not shapely.Polygon(PAD).is_valid:
    sys.exit('the pad crosses itself: ' + shapely.is_valid_reason(shapely.Polygon(PAD)))
d = {'pad': r2(PAD), 'gone': r2(C.GONE), 'mid': r2(mid), 'edge': r2(edge), 'marks': [round(float(v), 1) for v in (start, must, fin, fin)], 'fork': round(float(S[off]), 1), 'zones': [[n, zones[n]] if n in zones else [n, inner] for n in range(1, 7)],
     'loop': r2(smooth(even(loop, 1.0), 4)), 'finish': r2(FINISH), 'line': r2(F.at([SCORE, SCORE], [-F.W[1582] / 2, F.W[1582] / 2])), 'left': r2(even(edgeL[np.nonzero(edgeL[:, 1] > -1640)[0][0]:], 2)), 'right': r2(even(edgeR[np.nonzero(edgeR[:, 1] > -1662.5)[0][0]:], 2)), 'lane': r2(lane)}
json.dump(d, open(OUT, 'w'), separators=(',', ':'))
print('long', round(S[-1], 1), 'marks', d['marks'], 'fork', d['fork'], 'points', N, 'bytes', os.path.getsize(OUT))
for n, z in d['zones']:
    if len(z) > 4:
        s = [sof(np.array(c))[0] for c in z]
        print('zone', n, round(min(s), 1), round(max(s), 1))
    else:
        print('zone', n, round(sof(np.array(z[:2]))[0], 1))
if len(sys.argv) > 1:
    el = [spot(S[i], -edge[i][0]).tolist() for i in range(N) if edge[i][0] != NONE]
    er = [spot(S[i], edge[i][1]).tolist() for i in range(N) if edge[i][1] != NONE]
    json.dump([[[255, 255, 255], 1, d['mid']], [[60, 110, 255], 2, el], [[70, 210, 255], 2, er], [[0, 0, 255], 3, d['loop']], [[0, 255, 0], 2, d['finish']], [[0, 255, 0], 2, d['line']]] + [[[255, 120, 0], 2, z + z[:1]] for n, z in d['zones'] if len(z) > 4], open(sys.argv[1], 'w'))
