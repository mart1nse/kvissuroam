"""What stands beside the Vanamõisa ringrada: src/world/tartu/vanamoisaplan.js, [unit, x, z, the way it faces] a thing (README.md here).

A rule each: which shape (tools/tartu/blender/vanamoisa.py), from which metre of the lap to which, how far apart, which side (1 the left, the infield; -1
the right) and how many metres past the tarmac's edge. What would stand on another road, in a tree, a house, a fence or on something set down before it
is left out, or moved along to the next free metre. The newsreel says which (F below); the rest (G) is how such a day was, guessed.

  python3 tools/tartu/vanamoisa/side.py
"""
import json
import math

import numpy as np
from scipy.spatial import cKDTree

from common import DATA, HN, ROOT, SDFN, SN, Square, lap, squares

P, W, N = lap()
M = len(P)
TREE = cKDTree(P)
SQ = {n: Square(n) for n in squares(P, 60)}
TREES = np.concatenate([q.tr[:, :2] for q in SQ.values() if len(q.tr)])
WOOD = cKDTree(TREES)
RING = [(7800, 7990, 4010, 4100), (8890, 9100, 4005, 4105)]                # the barn's yards open onto Ringraja there: nothing across them


def surface(x, z):
    for q in SQ.values():
        if 0 <= x - q.x0 < 640 and 0 <= z - q.z0 < 640:
            return int(q.su[int(z - q.z0), int(x - q.x0)]), int(np.frombuffer(q.rest, 'u1', SDFN * SDFN)[int((z - q.z0) * 2) * SDFN + int((x - q.x0) * 2)])
    return 9, 0


put, seen = [], []


def free(x, z, r, tree, own):
    if TREE.query((x, z))[0] - W[TREE.query((x, z))[1]] < own - 0.4:
        return 'course'
    if any(a <= x <= b and c <= z <= d for a, b, c, d in RING):
        return 'yard'
    if WOOD.query((x, z))[0] < tree:
        return 'tree'
    for a in range(8):
        for k in (0.5, 1.0):
            if surface(x + r * k * math.cos(a * math.pi / 4), z + r * k * math.sin(a * math.pi / 4))[0] != 0:
                return 'road'
    if any((x - a) ** 2 + (z - b) ** 2 < (r + c) ** 2 for a, b, c in seen):
        return 'thing'


def at(m, side, d):
    i = int(round(m)) % M
    q = P[i] - N[i] * side * (W[i] + d)
    return q[0], q[1], i


def row(unit, lo, hi, gap, side, d, r=0.6, tree=1.2, face='road', slide=0, wob=0.0):
    """one each gap metres; face: the road, or back towards whoever comes"""
    m, n, lost = lo, 0, {}
    while m <= hi:
        why = None
        for s in [0] + [g for k in range(1, slide + 1) for g in (k, -k)]:
            dd = d + wob * math.sin(m * 1.7)
            x, z, i = at(m + s, side, dd)
            why = free(x, z, r, tree, dd)
            if not why:
                break
        if why:
            lost[why] = lost.get(why, 0) + 1
        else:
            t = (-N[i][1], N[i][0])                                          # (against the way one drives: N is to its right)
            t = (N[i][1], -N[i][0]) if (P[(i + 1) % M] - P[i]) @ np.array([N[i][1], -N[i][0]]) < 0 else t
            f = (N[i][0] * side, N[i][1] * side) if face == 'road' else t
            put.append([unit, round(float(x), 2), round(float(z), 2), round(math.atan2(f[0], f[1]), 3)])
            seen.append((x, z, r))
            n += 1
        m += gap
    print(f'{unit:9} {lo:5}-{hi:<5} side {side:2}: {n}', lost or '')


def one(unit, m, side, d, **k):
    row(unit, m, m, 1, side, d, **k)


# ---- the line (the programme of 1959: on the straight after Linna kurv)
x, z, i = at(0, 0, -W[0])
put.append(['cloth', round(float(P[0][0]), 2), round(float(P[0][1]), 2), round(math.atan2(-(P[1] - P[-1])[0], -(P[1] - P[-1])[1]), 3)])
for s in (-1, 1):
    seen.append((*at(0, s, 1.9)[:2], 1.0))
one('stand', 7, 1, 4.2, r=2.2, tree=2.6, slide=14)                            # G
row('plank', 4288, 4330, 4.0, -1, 1.5, r=0.5, tree=0.5)                       # F
one('gate', 4306, -1, 2.0, r=0.5, slide=9)          # F
one('horn', 4322, 1, 2.6, slide=8, r=0.8); one('horn', 52, 1, 2.6, slide=8, r=0.8)   # F
row('pollard', 26, 560, 13, -1, 4.6, r=0.5, tree=3.4, slide=3, wob=0.25)      # F
row('wirepole', 90, 1340, 48, -1, 10.5, r=0.8, tree=2.6, slide=9)             # F
# ---- the names of the bends (the programme's), before each
for unit, m in (('linna', 3925), ('jurioo', 3684), ('povvatu', 3128), ('vana', 1452)):
    one(unit, m, -1, 2.4, face='back', r=1.5, slide=38 if unit == 'linna' else 12)
# ---- straw where a car or a motorcycle would leave the road, edge posts on the way into it
for lo, hi, side, d in ((1566, 1640, -1, 3.2), (3212, 3264, -1, 2.8), (3350, 3400, -1, 2.8), (3792, 3836, -1, 2.8), (3902, 3958, 1, 2.8), (4040, 4080, -1, 3.2)):
    row('bales', lo, hi, 2.9, side, d, r=0.9, tree=1.0)                       # G
for lo, hi, side in ((1500, 1560, -1), (3160, 3206, -1), (3745, 3788, -1), (3850, 3898, 1), (3996, 4034, -1), (2240, 2320, -1), (2764, 2844, -1), (1862, 1950, -1)):
    row('stone', lo, hi, 9, side, 1.4, r=0.3, tree=0.8, slide=3)                       # G
# ---- the Jüriöö S as the film has it
row('horn', 3722, 3860, 46, -1, 3.4, r=0.8, slide=10)                         # F
one('tallpole', 3838, -1, 2.0, slide=6); one('tallpole', 3880, 1, 9.0, slide=8); one('tallpole', 3902, 1, 9.0, slide=8)   # F
one('boxpost', 3800, 1, 0.9, slide=6); one('stone', 3812, 1, 0.9, slide=3)     # F
row('wirepole', 3560, 3700, 46, -1, 9.0, r=0.8, tree=2.4, slide=9)            # F
row('gate', 3652, 3672, 3.3, -1, 2.0, r=0.6)                                  # F
one('horn', 3180, -1, 3.4, slide=10); one('horn', 1530, -1, 3.6, slide=12); one('horn', 4064, 1, 3.0, slide=14)   # G
# ---- poles along the back of the lap
row('pole', 1660, 2660, 52, -1, 7.5, r=0.5, tree=1.8, slide=9)                # G
row('pole', 2860, 3120, 52, -1, 6.5, r=0.5, tree=1.8, slide=9)                # G

out = f'{ROOT}/src/world/tartu/vanamoisaplan.js'
put = [[*e, int(TREE.query(e[1:3])[1])] for e in put]
put.sort(key=lambda e: e[4])
json_rows = ',\n'.join('  ' + json.dumps(e) for e in put)
open(out, 'w').write('// What stands beside the Vanamõisa ringrada, by the metre of the lap: [shape, x, z, the way it faces, metre]. Written by tools/tartu/vanamoisa/side.py.\nexport default [\n' + json_rows + ',\n];\n')
print(len(put), 'things')
