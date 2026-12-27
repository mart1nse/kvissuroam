"""The Biķernieki speedway as its tools ask for it (tools/riga/speedway/README.md): the course of src/race/speedway.json, s = metres along
it from point 0, q = metres to the right of its middle (towards the fence), and the piece of the map that is its own."""
import json
import os
import sys

import numpy as np
import shapely

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.append(os.path.join(ROOT, 'tools', 'riga', 'bikernieki'))
C = json.load(open(f'{ROOT}/src/race/speedway.json'))
P, L, R = (np.array(C[k], float) for k in ('pts', 'L', 'R'))
N = len(P)
WL, WR = np.hypot(*(L - P).T), np.hypot(*(R - P).T)
U = (R - L) / np.hypot(*(R - L).T)[:, None]                     # (to the right, square to the way)
INNER, FENCE = shapely.Polygon(L).buffer(0), shapely.Polygon(R).buffer(0)
# the piece of the map this track's tools may touch: east of the walls and fences of the circuit's start straight, round the stands
OUTLINE = [[7938, -1538], [7946, -1563], [7966, -1592], [7990, -1606], [8022, -1606], [8034, -1612], [8052, -1604], [8086, -1562], [8106, -1522], [8113, -1490], [8112, -1462],
           [8100, -1440], [8070, -1420], [8040, -1416], [8003, -1420], [7986, -1441], [7967, -1479]]
EDGE = shapely.Polygon(OUTLINE)
SQUARES = ['13_-2', '13_-1']
# the stands behind the fence: their front edge from the north, (x, z) to (x, z), and how deep they are (off the air photograph)
STANDS = [((8034.6, -1597.2), (8047.0, -1591.0)), ((8047.8, -1589.3), (8063.7, -1568.3)), ((8063.8, -1566.0), (8076.3, -1541.7)), ((8076.3, -1539.3), (8088.5, -1515.3)),
          ((8089.0, -1512.5), (8095.7, -1489.6)), ((8096.1, -1485.4), (8096.1, -1461.8)), ((8097.8, -1463.2), (8082.8, -1441.7)), ((8081.8, -1439.6), (8060.0, -1429.2))]
DEEP = 13.0
GATE = (7976.5, -1541.0)                                       # where a car comes in through the fence: the riders' own gate at the north end of the far straight


def stand(k):
    """(corner, way along its front, way back from the track, length) of stand k, seen from the track its left end first"""
    a, b = (np.array(p) for p in STANDS[k])
    l = float(np.hypot(*(b - a))); t = (b - a) / l; back = np.array([t[1], -t[0]])
    if (((a + b) / 2 + back) - P.mean(0)) @ back < 0 or np.hypot(*((a + b) / 2 + back - P.mean(0))) < np.hypot(*((a + b) / 2 - P.mean(0))): back = -back
    return a, t, back, l


def stand_ring(k, out=0.0):
    a, t, v, l = stand(k)
    return [tuple(a - t * out - v * out), tuple(a + t * (l + out) - v * out), tuple(a + t * (l + out) + v * (DEEP + out)), tuple(a - t * out + v * (DEEP + out))]


def of(x, z):
    """metres along, metres right of the middle, at places (nearest course point)"""
    from scipy.spatial import cKDTree
    p = np.c_[np.ravel(x), np.ravel(z)].astype(float); _, k = cKDTree(P).query(p)
    T = np.stack([U[:, 1], -U[:, 0]], 1)
    f = k + np.clip(((p - P[k]) * T[k]).sum(1), -1, 1); a = np.floor(f).astype(int); e = (f - a)[:, None]
    to = lambda v: v[a % N] * (1 - e) + v[(a + 1) % N] * e
    return (f % N).reshape(np.shape(x)), ((p - to(P)) * to(U)).sum(1).reshape(np.shape(x))


def at(s, q):
    s = np.asarray(s, float); a = np.floor(s).astype(int); e = (s - a)[..., None]
    to = lambda v: v[a % N] * (1 - e) + v[(a + 1) % N] * e
    return to(P) + to(U) * np.asarray(q, float)[..., None]
