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


class Track:
    """A course by its two borders, a station every 2 m: the circuit's own is this module's (`of`, `at`, L, R ...), the rallycross track's rx/rxframe.py."""

    def __init__(self, shape):
        s = json.load(open(shape))
        self.SHAPE = shape
        self.L, self.R = np.array(s['L'], float), np.array(s['R'], float)
        self.N, self.STEP = len(self.L), 2.0
        self.LEN = self.N * self.STEP
        self.M, self.W = (self.L + self.R) / 2, np.hypot(*(self.R - self.L).T)
        self.U = (self.R - self.L) / self.W[:, None]            # (to the right)
        self.T = np.roll(self.M, -1, 0) - np.roll(self.M, 1, 0)
        self.T /= np.hypot(*self.T.T)[:, None]
        self.TREE = cKDTree(self.M)
        self.ROOT, self.RIGA = ROOT, RIGA

    def of(self, x, z, reach=60.0):
        """Lap metres, metres to the right of the middle, metres past the nearer border (inf where the track is over `reach` m away)."""
        p = np.c_[np.ravel(x), np.ravel(z)].astype(float)
        d, k = self.TREE.query(p, distance_upper_bound=reach)
        ok = np.isfinite(d)
        k = np.where(ok, k, 0)
        f = k + np.clip(((p - self.M[k]) * self.T[k]).sum(1) / self.STEP, -1, 1)
        a = np.floor(f).astype(int)
        e = (f - a)[:, None]
        to = lambda v: v[a % self.N] * (1 - e) + v[(a + 1) % self.N] * e
        q = ((p - to(self.M)) * to(self.U)).sum(1)
        out = np.abs(q) - to(self.W[:, None])[:, 0] / 2
        s = np.shape(x)
        return ((f * self.STEP) % self.LEN).reshape(s), q.reshape(s), np.where(ok, out, np.inf).reshape(s)

    def at(self, m, q):
        """The place at m metres of the lap and q metres to the right of its middle."""
        f = np.asarray(m, float) / self.STEP
        a = np.floor(f).astype(int)
        e = (f - a)[..., None]
        to = lambda v: v[a % self.N] * (1 - e) + v[(a + 1) % self.N] * e
        u = to(self.U)
        return to(self.M) + u / np.hypot(u[..., 0], u[..., 1])[..., None] * np.asarray(q, float)[..., None]


CIRCUIT = Track(SHAPE)
L, R, N, STEP, LEN, M, W, U, T, TREE = (getattr(CIRCUIT, k) for k in ('L', 'R', 'N', 'STEP', 'LEN', 'M', 'W', 'U', 'T', 'TREE'))
of, at = CIRCUIT.of, CIRCUIT.at


def outline():
    """What is this tool's of the map: the track, all inside it and some 70 m round it."""
    return np.array(json.load(open(f'{HERE}/box.json'))['poly'], float)


def laser(path):
    g = np.load(path)
    x0, z0, st = float(g['x0']), float(g['z0']), float(g['step'])
    read = lambda a, x, z: map_coordinates(a, [(np.asarray(z) - z0) / st, (np.asarray(x) - x0) / st], order=1, mode='nearest')
    return g, x0, z0, st, read
