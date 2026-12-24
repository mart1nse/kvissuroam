"""Statues for Riga's landmarks: a carved mass as a field of distances, its surface taken with surface nets, thinned in Blender and given one smooth normal a corner where
it bends gently. A mass is either a mesh somebody measured (`solid`: the city's own 3D model, CC BY 4.0, whose big flat facets are worked round here) or limbs
melted into one another (tools/tartu/blender/figures.py: `capsule`, `ball`, `melt`, `cut`), or both: the measured body, and heads, arms and shields put on it.

    F = Field((-3, -4, 13), (3, 4, 20), 0.045)               # u, v, y in the frame of the Turn it is cast into
    F.solid(tris, soft=1.4); F.add(lambda P: capsule(P, a, b, 0.2, 0.15), 0.08)
    F.cast(t, 'stone', 0xb9bdc2, 9000)
"""
import math
import os
import sys

import bpy
import numpy as np
from scipy import ndimage

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from figures import ball, capsule, cut, melt, surface  # noqa: E402,F401
from parts import dim, soft  # noqa: E402

v3 = lambda *p: np.array(p, np.float32)


def filled(T, ax, axis):
    """Inside or not, a line of the grid at a time along `axis`: how many of the mesh's faces lie before each point."""
    a, b = [i for i in range(3) if i != axis]; A, B, C = ax[a], ax[b], ax[axis]; N = np.zeros((len(A), len(B), len(C) + 1), np.int16); st = A[1] - A[0]
    for t in T:
        p, z = t[:, (a, b)], t[:, axis]; d = (p[1][1] - p[2][1]) * (p[0][0] - p[2][0]) + (p[2][0] - p[1][0]) * (p[0][1] - p[2][1])
        if abs(d) < 1e-9: continue
        i0, i1 = np.searchsorted(A, p[:, 0].min()), np.searchsorted(A, p[:, 0].max()); j0, j1 = np.searchsorted(B, p[:, 1].min()), np.searchsorted(B, p[:, 1].max())
        if i1 <= i0 or j1 <= j0: continue
        x, y = np.meshgrid(A[i0:i1], B[j0:j1], indexing='ij')
        u = ((p[1][1] - p[2][1]) * (x - p[2][0]) + (p[2][0] - p[1][0]) * (y - p[2][1])) / d; w = ((p[2][1] - p[0][1]) * (x - p[2][0]) + (p[0][0] - p[2][0]) * (y - p[2][1])) / d; m = (u >= 0) & (w >= 0) & (u + w <= 1)
        if not m.any(): continue
        h = np.searchsorted(C, u * z[0] + w * z[1] + (1 - u - w) * z[2]); i, j = np.nonzero(m); np.add.at(N, (i + i0, j + j0, h[m]), 1)
    return np.moveaxis(np.cumsum(N, 2)[:, :, :-1] % 2 == 1, (0, 1, 2), (a, b, axis))


class Field:
    def __init__(self, lo, hi, step):
        self.lo, self.hi, self.step = lo, hi, step; self.ax = [np.arange(lo[i], hi[i] + step, step, dtype=np.float32) + 1.7e-4 for i in range(3)]
        self.P = np.stack(np.meshgrid(*self.ax, indexing='ij'), -1); self.F = np.full(self.P.shape[:3], 9.0, np.float32)

    def solid(self, T, soft=1.2, grow=0.0, k=0.0, votes=2):
        """A measured mesh (triangles, n x 3 x 3) as a body: three ways of counting its faces, two of which agree. soft: how many steps its edges are rounded by."""
        T = np.asarray(T, np.float64); O = sum(filled(T, self.ax, a).astype(np.int8) for a in range(3)) >= votes
        O = ndimage.binary_opening(ndimage.binary_closing(np.pad(O, 2), iterations=1), iterations=1)[2:-2, 2:-2, 2:-2]
        d = (ndimage.distance_transform_edt(~O) - ndimage.distance_transform_edt(O)) * self.step; d = np.clip(d, -0.6, 2.0)
        return self.add(ndimage.gaussian_filter(d, soft).astype(np.float32) - grow, k)

    def add(self, f, k=0.0, box=None):
        """Another body (a function of the points or its own list), melted into what is there over k metres."""
        d = f(self.P) if callable(f) else f; self.F = np.minimum(self.F, d) if not k else melt(self.F, d, k); return self

    def less(self, f, k=0.02): self.F = cut(self.F, f(self.P) if callable(f) else f, k); return self

    def creases(self, k=0.02, f=16.0, slant=0.3, where=None):
        """Cloth: folds that run down, deeper where `where(P)` is 1."""
        P = self.P; w = 1.0 if where is None else where(P)
        self.F = self.F + w * k * np.sin((P[..., 0] + P[..., 1] * 0.8) * f + P[..., 2] * f * slant + 1.7 * np.sin(P[..., 2] * 2.3 + P[..., 0] * 3)); return self

    def mesh(self, triangles, even=2):
        V, Q = surface(lambda P: self.F[tuple(slice(0, n) for n in P.shape[:3])], self.lo, tuple(self.lo[i] + self.step * (len(self.ax[i]) - 1.5) for i in range(3)), self.step)
        me = bpy.data.meshes.new('f'); me.from_pydata(V.tolist(), [], Q.tolist()); me.update(); ob = bpy.data.objects.new('f', me); bpy.context.scene.collection.objects.link(ob)
        m = ob.modifiers.new('s', 'SMOOTH'); m.factor = 0.4; m.iterations = even
        m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1.0, triangles / (len(Q) * 2))
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); em = ev.to_mesh(); em.calc_loop_triangles()
        V = np.array([tuple(p.co) for p in em.vertices]); T = np.array([tuple(t.vertices) for t in em.loop_triangles]); _, once = np.unique(np.sort(T, 1), axis=0, return_index=True); T = T[np.sort(once)]
        ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); return V, T

    def cast(self, t, part, col, triangles, even=2, sharp=0.45, keep=None):
        """Its surface as triangles in the Turn t's kit; col: a colour or a function (u, v, y); keep: which faces ((middles, ways) -> bool) are wanted; `sharp`: the cosine
        under which an edge stays one."""
        V, T = self.mesh(triangles, even); return put(t, part, col, V, T, sharp, keep)


def put(t, part, col, V, T, sharp=0.45, keep=None):
    """A mesh (corners u v y, triangles) into a Turn's kit."""
    N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); A = np.linalg.norm(N, axis=1); ok = A > 1e-9; T, N, A = T[ok], N[ok], A[ok]; U = N / A[:, None]
    if keep is not None: ok = keep(V[T].mean(1), U); T, N, U = T[ok], N[ok], U[ok]
    at = [[] for _ in V]
    for i, f in enumerate(T):
        for j in f: at[j].append(i)
    for i, f in enumerate(T):
        n = []
        for j in f:
            g = [q for q in at[j] if U[q] @ U[i] > sharp]; m = N[g].sum(0); l = np.linalg.norm(m); n.append(tuple(m / l) if l > 1e-9 else tuple(U[i]))
        p = [tuple(map(float, V[j])) for j in f]; c = [soft(col(*q)) if callable(col) else soft(col) for q in p]
        t.k._smooth(part, [(*t.P(q[0], q[1]), q[2]) for q in p], [t.D(tuple(map(float, q))) for q in n], c)
    return len(T)
