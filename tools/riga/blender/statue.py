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
from figures import ball, capsule, cut, disc, melt, surface  # noqa: E402,F401
from figures import head as _head  # noqa: E402
from parts import GRAIN, dim, soft  # noqa: E402,F401

v3 = lambda *p: np.array(p, np.float32); WIDE = 2.4                                       # (m of a statue to a tile of its grain)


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


def HEAD(q, beard, hair, cap):
    """tools/tartu/blender/figures.py's head in its own frame (x right, y the face's way, z up; 25 cm from chin to crown), and what is worn on it."""
    face, more = _head(q, (0, 0, 0), 0.0, beard, hair or cap == 'hood')
    if cap == 'helmet':
        more = np.minimum(more, np.maximum(ball(q, (0, -0.01, 0.045), (0.105, 0.125, 0.112)), -(q[..., 2] - 0.035)))
        more = np.minimum(more, disc(q, (0, -0.005, 0.04), 0.142, 0.007, 0.012))
    elif cap == 'round': more = np.minimum(more, np.maximum(ball(q, (0, -0.012, 0.04), (0.094, 0.112, 0.112)), -(q[..., 2] - 0.045)))
    elif cap == 'hood': more = np.minimum(more, np.maximum(ball(q, (0, -0.035, 0.0), (0.112, 0.115, 0.16)), q[..., 1] - 0.035 - 0.2 * np.abs(q[..., 0])))
    return face, more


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

    def near(self, lo, hi, f, k=0.0, less=False):
        """The same worked out in a box alone: a head, a hand."""
        q = tuple(slice(max(0, int((lo[i] - self.lo[i]) / self.step)), max(0, int((hi[i] - self.lo[i]) / self.step) + 2)) for i in range(3)); F = self.F[q]
        if F.size: d = f(self.P[q]); self.F[q] = cut(F, d, k or 0.01) if less else np.minimum(F, d) if not k else melt(F, d, k)
        return self

    def limb(self, pts, r, k=0.05, less=False):
        """Rounded limbs along points (u, v, y), r a radius each (or one)."""
        r = r if isinstance(r, (list, tuple)) else [r] * len(pts)
        for a, b, ra, rb in zip(pts, pts[1:], r, r[1:]):
            g = max(ra, rb) + k + 0.05; self.near([min(a[i], b[i]) - g for i in range(3)], [max(a[i], b[i]) + g for i in range(3)], lambda P: capsule(P, a, b, ra, rb), k, less)
        return self

    def egg(self, c, r, k=0.05, turn=0.0, lean=0.0, less=False):
        g = max(r) + k + 0.05; return self.near([q - g for q in c], [q + g for q in c], lambda P: ball(P, c, r, math.radians(turn), lean), k, less)

    def block(self, c, h, deg=0.0, k=0.03, round_=0.02, less=False):
        """A box of half sizes h round c, turned about the upright."""
        a = math.radians(deg); ca, sa = math.cos(a), math.sin(a); g = max(math.hypot(h[0], h[1]), h[2]) + k + 0.05
        def f(P):
            q = P - v3(*c); q = np.abs(np.stack([q[..., 0] * ca + q[..., 1] * sa, -q[..., 0] * sa + q[..., 1] * ca, q[..., 2]], -1)) - (v3(*h) - round_)
            return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - round_
        return self.near([q - g for q in c], [q + g for q in c], f, k, less)

    def head(self, c, h, look, nod=0.0, hair=False, beard=False, cap=None, k=0.05, neck=True):
        """A head `h` high from chin to crown round c, its face to `look` (degrees in the Turn's frame: 0 along u, 90 along v), nodding `nod` (radians, down over 0).
        cap: 'helmet' (a steel one with its brim), 'round' (a close cap), 'hood'."""
        z = h / 0.25; a = math.radians(look); f, r = (math.cos(a), math.sin(a)), (math.sin(a), -math.cos(a)); cn, sn = math.cos(nod), math.sin(nod); g = h * 0.85
        def body(P):
            q = (P - v3(*c)) / z; x, y, w = q[..., 0] * r[0] + q[..., 1] * r[1], q[..., 0] * f[0] + q[..., 1] * f[1], q[..., 2]
            q = np.stack([x, y * cn - w * sn, y * sn + w * cn + 0.012], -1).astype(np.float32); one, more = HEAD(q, beard, hair, cap)
            return np.minimum(one, more) * z
        return self.near([c[0] - g, c[1] - g, c[2] - h * (0.95 if neck else 0.62)], [c[0] + g, c[1] + g, c[2] + g], body, k)

    def person(self, at, y, h, look, arms=((), ()), robe=0.0, feet=((0.055, 0.02), (0.055, 0.02)), knees=((0, 0), (0, 0)), lean=0.0, nod=0.05, broad=1.0, k=0.045, folds=9, cape=0.0, turn=0.0, drop=0.0, legs=None, **o):
        """Somebody standing at (u, v), feet at y, h high to the crown, the body facing `look` (degrees). Lengths are shares of h, seen from behind: arms, the left and the
        right one, each ((out, ahead, up) of the elbow, of the hand); feet ((out, ahead) each); knees (ahead, up more, each); robe: how wide its hem stands (0: legs);
        lean: how far the breast is ahead of the hips; cape: how far a cloak stands off the back; turn: the head's own turn from the body's way;
        drop: how far the hips are let down (sitting, kneeling), and then legs, the left and the right, each ((out, ahead, up) of the knee, of the foot)."""
        a = math.radians(look); f, r = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); tn = look - 90
        def P(x, z, e, low=0): d = z + (0 if low else lean * max(0.0, min(1.0, (e - 0.5) / 0.4))); return (at[0] + (r[0] * x + f[0] * d) * h, at[1] + (r[1] * x + f[1] * d) * h, y + (e - (0 if low else drop)) * h)
        if legs:
            for s, (n, t) in zip((-1, 1), legs): self.limb([P(s * 0.055, 0, 0.5), P(s * n[0], n[1], n[2], 1), P(s * t[0], t[1], t[2], 1)], [0.064 * h * broad, 0.05 * h, 0.032 * h], k * h * 0.3); self.limb([P(s * t[0], t[1] - 0.01, t[2], 1), P(s * t[0], t[1] + 0.08, max(0.015, t[2] - 0.02), 1)], [0.03 * h, 0.022 * h], k * h * 0.2)
        elif robe:
            c = P(0, 0, 0); w0, w1 = 0.085 * broad, robe
            def cloth(q):
                e = np.clip((q[..., 2] - y) / h, 0, 0.62); X, Z = (q[..., 0] - c[0]) * r[0] + (q[..., 1] - c[1]) * r[1], (q[..., 0] - c[0]) * f[0] + (q[..., 1] - c[1]) * f[1]
                t = 1 - e / 0.62; w = (w0 + (w1 - w0) * t ** 0.8) * h; b = np.arctan2(X, Z); w = w * (1 + 0.09 * t ** 0.5 * np.cos(folds * b) + 0.035 * np.cos(folds * 2.3 * b + 1.0))
                return np.maximum((np.sqrt((X / 1.12) ** 2 + (Z / 0.86) ** 2) - w) * 0.8, np.maximum(q[..., 2] - (y + 0.6 * h), y - 0.02 - q[..., 2]))
            g = robe * h * 1.4 + 0.05; self.near((c[0] - g, c[1] - g, y - 0.05), (c[0] + g, c[1] + g, y + 0.64 * h), cloth, k * h * 0.3)
        else:
            for s, (x, z), (kz, ky) in zip((-1, 1), feet, knees):
                self.limb([P(s * 0.05, 0, 0.5), P(s * (0.052 + x) / 2 * 1.05, z * 0.5 + 0.035 + kz, 0.275 + ky), P(s * x, z - 0.01, 0.045)], [0.062 * h * broad, 0.045 * h, 0.03 * h], k * h * 0.3); self.limb([P(s * x, z - 0.02, 0.025), P(s * x * 1.15, z + 0.075, 0.018)], [0.028 * h, 0.022 * h], k * h * 0.2)
        self.egg(P(0, 0, 0.53), (0.092 * h * broad, 0.07 * h, 0.085 * h), k * h * 0.6, tn); self.egg(P(0, 0.012, 0.715), (0.112 * h * broad, 0.076 * h, 0.115 * h), k * h * 0.8, tn)
        self.limb([P(-0.105 * broad, 0, 0.805), P(0.105 * broad, 0, 0.805)], 0.046 * h, k * h * 0.7)
        for s, q in zip((-1, 1), arms):
            if len(q): e, w = q; m = P(s * e[0], e[1], e[2]); n = P(s * w[0], w[1], w[2]); self.limb([P(s * 0.125 * broad, 0, 0.8), m, n], [0.042 * h, 0.036 * h, 0.026 * h], k * h * 0.22); self.egg(n, (0.03 * h, 0.03 * h, 0.034 * h), k * h * 0.15)
        if cape:
            c = P(0, -0.02, 0)
            def cloak(q):
                e = np.clip((q[..., 2] - y) / h, 0, 0.82); X, Z = (q[..., 0] - c[0]) * r[0] + (q[..., 1] - c[1]) * r[1], (q[..., 0] - c[0]) * f[0] + (q[..., 1] - c[1]) * f[1]
                w = (0.12 + cape * (0.82 - e)) * h; b = np.arctan2(X, -Z); R = np.sqrt((X / 1.15) ** 2 + (Z / 0.8) ** 2); w = w * (1 + 0.07 * np.cos(11 * b)); return np.maximum(np.maximum(np.abs(R - w) - 0.017 * h, Z - 0.02 * h), np.maximum(q[..., 2] - (y + 0.83 * h), y - 0.02 - q[..., 2])) * 0.8
            g = (0.14 + cape) * h * 1.4; self.near((c[0] - g, c[1] - g, y - 0.05), (c[0] + g, c[1] + g, y + 0.9 * h), cloak, k * h * 0.3)
        return self.head(P(0, 0.022, 0.925), 0.142 * h, look + turn, nod, k=0.012 * h, **o)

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

    def cast(self, t, part, col, triangles, even=2, sharp=0.45, keep=None, warp=None):
        """Its surface as triangles in the Turn t's kit; col: a colour or a function (u, v, y); keep: which faces ((middles, ways) -> bool) are wanted; `sharp`: the cosine
        under which an edge stays one; warp: a function of all its corners, before they are laid (a relief bent round a wall)."""
        V, T = self.mesh(triangles, even)
        if warp:
            m = V.mean(0); e = warp(np.array([m, m + (0.01, 0, 0), m + (0, 0.01, 0), m + (0, 0, 0.01)])); V = warp(V)
            if np.linalg.det(e[1:] - e[0]) < 0: T = T[:, ::-1]                       # (bent into its own mirror picture: its faces go the other way round)
        return put(t, part, col, V, T, sharp, keep)


def put(t, part, col, V, T, sharp=0.45, keep=None):
    """A mesh (corners u v y, triangles) into a Turn's kit. Its grain runs on from face to face, so its corners are shared: a face laid by
    itself, as Kit does, gives every corner once a face, three times the weight."""
    gr = GRAIN.get(part, 2.0) * t.k.fine.get(part, 1) / WIDE; lo, hi = V.min(0), V.max(0); mid, wide = (lo + hi) / 2, hi - lo; flat = 0 if wide[1] < 0.45 * wide[0] else 1 if wide[0] < 0.45 * wide[1] else None
    R = max(1, round((wide[0] + wide[1]) * 0.8 * gr)) / (2 * math.pi)                             # (round its middle like a label on a jar; a relief from before)
    lay = lambda q: ((q[flat] - lo[flat]) * gr if flat is not None else math.atan2(q[1] - mid[1], q[0] - mid[0]) * R, (q[2] - lo[2]) * gr)
    def laid(p):
        w = [lay(x) for x in p]; return w if flat is not None or max(x[0] for x in w) - min(x[0] for x in w) < math.pi * R else [(x[0] + (2 * math.pi * R if x[0] < 0 else 0), x[1]) for x in w]
    N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); A = np.linalg.norm(N, axis=1); ok = A > 1e-9; T, N, A = T[ok], N[ok], A[ok]; U = N / A[:, None]
    if keep is not None: ok = keep(V[T].mean(1), U); T, N, U = T[ok], N[ok], U[ok]
    at = [[] for _ in V]; way = {}
    for i, f in enumerate(T):
        for j in f: at[j].append(i)
    for j, fs in enumerate(at):                                          # (the faces round a corner in bundles that bend gently into each other, a way for each)
        B = []
        for i in sorted(fs, key=lambda i: -A[i]):
            g = next((g for g in B if g[0] @ U[i] > sharp * np.linalg.norm(g[0])), None)
            if g: g[0] += N[i]; g[1].append(i)
            else: B.append([N[i].copy(), [i]])
        for m, g in B:
            l = np.linalg.norm(m); m = tuple(map(float, m / l))
            for i in g: way[i, j] = m
    for i, f in enumerate(T):
        p = [tuple(map(float, V[j])) for j in f]; c = [soft(col(*q)) if callable(col) else soft(col) for q in p]
        w = [(*t.P(q[0], q[1]), q[2]) for q in p]; m = len(t.k.f); t.k._smooth(part, w, [t.D(way[i, int(j)]) for j in f], c)
        if len(t.k.f) > m: q = t.k.f[-1]; uv = laid(p); q.uv = uv if q.p[0] == (w[0][0], w[0][2] - t.k.y0, w[0][1]) else uv[::-1]
    return len(T)


def joined(*kits):
    """After Kit.shade, which asks for each corner of each face by itself: a statue's corners take the mean of what their faces were told, and are one corner again."""
    for k in kits:
        D = {}; key = lambda f, i: (f.part, *(round(q * 200) for q in f.p[i]), *(round(q * 60) for q in f.smooth[i]))
        for f in k.f:
            if f.smooth and f.uv:
                for i, c in enumerate(f.c): D.setdefault(key(f, i), []).append(c)
        D = {a: tuple(sum(c[i] for c in b) / len(b) for i in range(3)) for a, b in D.items()}
        for f in k.f:
            if f.smooth and f.uv: f.c = [D[key(f, i)] for i in range(len(f.p))]
