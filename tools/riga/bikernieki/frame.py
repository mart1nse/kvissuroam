"""The Biķernieki lap as its tools ask for it (tools/riga/bikernieki/README.md): m = metres from the start line along the lap,
q = metres to the right of the middle between its two borders."""
import json
import os

import numpy as np
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
RIGA = f'{ROOT}/public/data/riga'
SHAPE = f'{ROOT}/src/world/riga/bikernieki-shape.json'
SQUARES = ['12_-3', '12_-2', '13_-3', '13_-2', '13_-1']
S, G0 = 640, -800

_s = json.load(open(SHAPE))
L, R = np.array(_s['L'], float), np.array(_s['R'], float)
N, STEP = len(L), 2.0
LEN = N * STEP
M, W = (L + R) / 2, np.hypot(*(R - L).T)
U = (R - L) / W[:, None]                         # (to the right)
T = np.roll(M, -1, 0) - np.roll(M, 1, 0)
T /= np.hypot(*T.T)[:, None]
TREE = cKDTree(M)


def outline():
    """What is this tool's of the map: the track, all inside it and some 70 m round it."""
    return np.array(json.load(open(f'{HERE}/box.json'))['poly'], float)


def of(x, z, reach=60.0):
    """Lap metres, metres to the right of the middle, metres past the nearer border (inf where the track is over `reach` m away)."""
    p = np.c_[np.ravel(x), np.ravel(z)].astype(float)
    d, k = TREE.query(p, distance_upper_bound=reach)
    ok = np.isfinite(d)
    k = np.where(ok, k, 0)
    f = k + np.clip(((p - M[k]) * T[k]).sum(1) / STEP, -1, 1)
    a = np.floor(f).astype(int)
    e = (f - a)[:, None]
    to = lambda v: v[a % N] * (1 - e) + v[(a + 1) % N] * e
    q = ((p - to(M)) * to(U)).sum(1)
    out = np.abs(q) - to(W[:, None])[:, 0] / 2
    s = np.shape(x)
    return ((f * STEP) % LEN).reshape(s), q.reshape(s), np.where(ok, out, np.inf).reshape(s)


def at(m, q):
    """The place at m metres of the lap and q metres to the right of its middle."""
    f = np.asarray(m, float) / STEP
    a = np.floor(f).astype(int)
    e = (f - a)[..., None]
    to = lambda v: v[a % N] * (1 - e) + v[(a + 1) % N] * e
    u = to(U)
    return to(M) + u / np.hypot(u[..., 0], u[..., 1])[..., None] * np.asarray(q, float)[..., None]


def laser(path):
    g = np.load(path)
    x0, z0, st = float(g['x0']), float(g['z0']), float(g['step'])
    read = lambda a, x, z: map_coordinates(a, [(np.asarray(z) - z0) / st, (np.asarray(x) - x0) / st], order=1, mode='nearest')
    return g, x0, z0, st, read
