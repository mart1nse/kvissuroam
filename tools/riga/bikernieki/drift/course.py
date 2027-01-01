"""The Drift Masters course of Riga's round (Biķernieki, July 2026) for the game: src/world/riga/bikernieki-drift.json.

    <venv python> tools/riga/bikernieki/drift/course.py [lines.json]

It lies on tarmac that is there: the circuit from its start gate on (lap metres 3120 to 3440), then straight on over the kart tarmac, round the loop south of it
and up onto the circuit's main straight, against its way. The round's published track map says what is where; where each thing lies was measured on three
recordings of 2026 and street photographs laid flat on the ground (half a metre or so), for looking at only. lines.json: what came out, to lay over a picture.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import frame as F  # noqa: E402

OUT = f'{F.ROOT}/src/world/riga/bikernieki-drift.json'
STEP = 4.0
NONE = 9.0                                     # (no painted edge on that side: a wall, or open tarmac)
# ---- by eye, on the ground laid flat (map metres): the way driven through the loop, its left edge, its right one, the loop's wall
p = lambda *l: np.array([[7820 + a / 9, -1700 + b / 9] for a, b in l])
MID = p((302, 470), (340, 560), (363, 700), (371, 850), (371, 925), (368, 1000), (359, 1100), (343, 1200), (325, 1300), (318, 1360), (325, 1430), (355, 1490), (410, 1535), (490, 1553), (580, 1545), (650, 1510), (695, 1455), (710, 1390), (710, 1323), (705, 1230), (692, 1130), (668, 1010))
LEFT = p((372, 470), (440, 590), (458, 680), (455, 850), (445, 925), (428, 1060), (412, 1130), (388, 1300), (380, 1350), (385, 1395), (480, 1412), (660, 1412), (660, 1323), (628, 1200), (590, 1100))
RIGHT = p((232, 470), (268, 560), (300, 700), (325, 850), (322, 1000), (305, 1080), (302, 1150), (285, 1220), (258, 1330))
WALL = p((255, 1340), (258, 1390), (268, 1440), (292, 1495), (330, 1540), (368, 1570), (410, 1595), (455, 1607), (500, 1612), (550, 1610), (600, 1600), (652, 1570), (700, 1530), (730, 1482), (750, 1430), (758, 1400), (761, 1350))
M0, M1 = 3120.0, 3440.0                        # the circuit's metres it is on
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


on = np.arange(M0, M1 + 0.1, 4)
mid = smooth(even(smooth(even(np.r_[F.at(on, np.zeros(len(on))), MID], 1.0), 10), STEP), 1)
N = len(mid)
S = np.r_[0, np.cumsum(np.hypot(*np.diff(mid, axis=0).T))]
T = np.gradient(mid, axis=0)
T /= np.hypot(*T.T)[:, None]
RIGHTWARD = np.c_[-T[:, 1], T[:, 0]]
edgeL = np.r_[F.at(np.arange(M0 - 8, M1 + 6, 2), -F.W[(np.arange(M0 - 8, M1 + 6, 2) / 2).astype(int) % F.N] / 2), LEFT]
edgeR = np.r_[F.at(np.arange(M0 - 8, M1 + 6, 2), F.W[(np.arange(M0 - 8, M1 + 6, 2) / 2).astype(int) % F.N] / 2), RIGHT]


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
# the rallycross's corner stands in the road on the left at the fork, a red and white kerb with grass behind it (the event of 2026 had tarmac there and a
# white block at its tip). The rallycross keeps it, so the drift course's left border is that track's own there: along the kerb's road side, and on into the
# loop where the kerb turns away (it went round the kerb's back at first, with a kink; Martin, 2 Jan 2027: "what's this kink here")
CORNER = np.array(json.load(open(f'{F.ROOT}/src/race/bikrx.json'))['R'])
CORNER = CORNER[(CORNER[:, 0] > 7845) & (CORNER[:, 0] < 7885) & (CORNER[:, 1] > -1700) & (CORNER[:, 1] < -1588)]
for i in np.nonzero((S > 340) & (S < 412))[0]:
    k = hit(mid[i], -RIGHTWARD[i], CORNER)
    if k is not None:
        w = np.clip((S[i] - 345) / 42, 0, 1)
        edge[i, 0] = min(edge[i, 0], k + 3.5 * (1 - w * w * (3 - 2 * w)))            # (from the circuit's border in to it, evenly)
for i in np.nonzero((S > 395) & (S < 428))[0]:                # (and off that kerb straight on, not round its corner)
    edge[i, 0] = min(edge[i, 0], 2.5 + 0.17 * (S[i] - 397))
fin, _ = sof(np.array([7898.8, -1553.0]))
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


sm = lambda m: sof(F.at([float(m)], [0.0])[0])[0]
loop = np.r_[WALL]
zones = {
    1: strip(edgeL, sm(3172), sm(3255), 1.7, -1),
    2: strip(edgeR, sm(3300), sm(3322), 1.3, 1),
    4: strip(edgeR, sm(3415), sof(F.at([3465.0], [F.W[1732] / 2])[0])[0], 1.4, 1),
    5: strip(CORNER, 393.0, 401.0, 2.3, -1, 1.0, 0.1),       # along that kerb
    6: strip(loop, sof(np.array([7850.0, -1548.0]))[0], sof(np.array([7898.8, -1547.0]))[0], 1.9, 1, 1.0, 0.35),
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
# the tarmac of the event's square and loop: the map's photo is ten years older, with a strip of lawn between the loop and the start straight that the course
# ran over. From the rallycross's road round inside the loop's wall to the circuit's border; its inner side goes where old concrete lies already
PAD = [(7860, -1612), (7864, -1602), (7865, -1592), (7866.5, -1582), (7864, -1574), (7862.6, -1562), (7865.5, -1560), (7871, -1556), (7875, -1546), (7891.7, -1545.5), (7891.7, -1552), (7896, -1552), (7903, -1549)]
PAD = np.r_[PAD, [WALL[-1] + [0.6, 0]], WALL[::-1] + 0.9 * (WALL[::-1] - [7876, -1550]) / np.hypot(*(WALL[::-1] - [7876, -1550]).T)[:, None], p((244, 1220), (262, 1080), (275, 1000), (285, 850), (285, 790))]
d = {'pad': r2(PAD), 'mid': r2(mid), 'edge': r2(edge), 'marks': [round(float(v), 1) for v in (start, must, fin, fin)], 'fork': round(float(S[off]), 1), 'zones': [[n, zones[n]] if n in zones else [n, inner] for n in range(1, 7)],
     'loop': r2(smooth(even(loop, 1.0), 4)), 'finish': r2(p((660, 1323), (760, 1323))), 'line': r2(F.at([SCORE, SCORE], [-F.W[1582] / 2, F.W[1582] / 2])), 'left': r2(even(LEFT, 2)), 'right': r2(even(RIGHT, 2)), 'lane': r2(lane)}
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
