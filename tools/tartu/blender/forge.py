"""Tartu's hand-made places through Blender, all of them alike (Martin, 22 Dec 2026: "review all the elements that have been
created by hand earlier, and use blender to convert these. essentially all of it. start with the toomemägi lap and then
continue over all tartu map").

    node tools/tartu/forge-dump.mjs <dir> ...            (writes each place's pieces down from the game itself)
    /path/to/python-with-bpy tools/tartu/blender/forge.py <dir> [--only key,key] [--samples 32]
    (Pärnu's: the dump with city=parnu, then CITY=parnu here; out to public/data/prn/bake/forge. Tallinn's and Rapla's the same)

Every hand-made place is a list of boxes, tubes and small shapes that src/race/landmarks.js (Parts) puts into one merged
piece. The dump has those lists with the ground and the walls round them. Here each box gets eased edges (a chamfer the
light rolls over, with the flat faces' own normals: no corner more than the plain box had), faces nobody can see are left
out, and Blender bakes the shade where things meet each other, the wall and the ground (0.8 m of ambient occlusion) into the
corners; a big face gets as many cuts as that shade needs and no more. The same colours, the same outlines to the
centimetre, no picture, and less memory than the plain piece took (that one kept 36 corners a box).

Out: public/data/tartu/bake/forge/<key>.bin and index.json. The game knows a piece by the count and the sums of its
corners (`n`, `s`): a place changed in the code no longer finds its file and shows its plain shapes until this runs
again. A file: uint32 length, a line of JSON padded to 4 bytes, corners of 12 bytes (Uint16 x y z in steps from its square's
corner, `squares` [x, y, z, step, corners]; Int8 normal, Uint8 sRGB colour), triangles Uint16 or Uint32. The game's side:
src/world/forge.js.
"""
import json
import math
import os
import struct
import sys
import time

import bpy
import numpy as np

import refine

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
CITY = {'parnu': 'prn', 'tallinn': 'tln', 'rapla': 'rpl'}.get(os.environ.get('CITY'))
PRN = CITY in ('prn', 'rpl')
OUT = os.path.join(ROOT, 'public', 'data', CITY or 'tartu', 'bake', 'forge')
FOOT = ('Rada', 'Kergliiklustee', 'Kõnnitee', 'Trepp')
args = sys.argv[1:]
opt = lambda k, d: args[args.index(k) + 1] if k in args else d
SRC, ONLY, SAMPLES = args[0], opt('--only', None), int(opt('--samples', 32))
REACH, TOL, DARK = 0.8, 0.06, 0.42               # m of shade; how far a cut may be from its neighbours' line; the deepest shade
loose = [1.0]                                    # (more for a piece that would grow too heavy: see main)
PX = 1 / 780                                     # an edge or a shade smaller than this share of its distance is under a pixel

# how near a shape is ever seen: from the middle of the nearest street a car drives (the map's roads, not its foot paths)
_v = json.load(open(os.path.join(ROOT, 'public', 'data', *([CITY] if CITY else []), 'vectors.json')))
ROADS = np.concatenate([np.concatenate([np.linspace(a, b, max(2, int(math.dist(a, b) / 4) + 1)) for a, b in zip(r['pts'], r['pts'][1:])]) for r in _v['roads'] if r['type'] not in FOOT and len(r['pts']) > 1])

enc = np.vectorize(lambda x: x * 12.92 if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055, otypes=[float])


def box_of(P, N):
    """A shape of 36 corners as an oriented box: (centre, axes 3x3, half sizes) or None."""
    if len(P) != 36: return None
    ax = np.array([N[0], N[12], N[24]], float)
    if abs(np.abs(np.linalg.det(ax)) - 1) > 1e-3: return None
    c = (P.min(axis=0) + P.max(axis=0)) / 2 if False else np.unique(np.round(P, 4), axis=0).mean(axis=0)
    L = (P - c) @ ax.T
    h = np.abs(L).max(axis=0)
    if h.min() < 1e-4 or np.abs(np.abs(L) - h).max() > 0.002: return None
    return c, ax, h


def lines(h, c):
    """Where a face is cut along one side, from -h + c to h - c: near the ends where the shade gathers, evenly between."""
    a = h - c
    if h < 0.3: return np.array([-a, a])
    out = [-a, a]
    for d in (0.12, 0.4):
        if h > d * 1.7: out += [-h + d, h - d]
    inner = h - 0.4 if h > 0.68 else h - 0.12
    n = max(1, math.ceil(2 * inner / max(1.4, inner / 7)))
    out += list(np.linspace(-inner, inner, n + 1)[1:-1])
    return np.unique(np.round(out, 5))


FACES = [(0, 1, 2), (0, -1, 2), (1, 1, 0), (1, -1, 0), (2, 1, 1), (2, -1, 1)]     # (axis, side)


class Box:
    """One box: six faces of cut rectangles, strips over the edges, a triangle at each corner."""
    def __init__(self, c, ax, h, col, far):
        self.c, self.ax, self.h, self.col, self.far, self.kind = c, ax, h, col, far, ''
        self.paint, self.off = {}, set()             # (a face of another colour, a face it never had: shapes()' boxes)
        # eased by an eighth of its thinnest side, 1 to 3 cm, where that is a pixel wide from the street
        m = h.min() * 2
        self.e = min(max(0.12 * m, 0.01), 0.03, 0.2 * m)
        if m < 0.06 or self.e < far * PX: self.e = 0.0
        self.tol = (TOL + far * 0.004) * loose[0]
        self.f = {}
        for a, s, _ in FACES:
            u, v = (a + 1) % 3, (a + 2) % 3
            U, V = lines(h[u], self.e), lines(h[v], self.e)
            L = np.zeros((len(U), len(V), 3)); L[..., a] = s * h[a]; L[..., u] = U[:, None]; L[..., v] = V[None, :]
            self.f[a, s] = [U, V, c + L @ ax, None]

    def points(self):
        return np.concatenate([self.f[k][2].reshape(-1, 3) for k in self.f]), np.concatenate([np.repeat([self.ax[a] * s], self.f[a, s][2].shape[0] * self.f[a, s][2].shape[1], axis=0) for a, s in self.f])

    def shade(self, ao):
        o = 0
        for k, F in self.f.items():
            n = len(F[0]) * len(F[1])
            F[3] = ao[o:o + n].reshape(len(F[0]), len(F[1])); o += n

    def out(self, put):
        """put(points, normal, ao, colour) -> first index; gives the triangles."""
        tri, at, gone = [], {}, set(self.off)
        for (a, s), (U, V, P, A) in self.f.items():
            if A.max() < 0.04: gone.add((a, s))
            tol = self.tol
            while True:                                # (48 pieces a face at most: a building's wall takes its broad shade)
                iu, iv = keep(U, A, tol), keep(V, A.T, tol)
                if (len(iu) - 1) * (len(iv) - 1) <= 48: break
                tol *= 1.3
            Q, B = P[np.ix_(iu, iv)], A[np.ix_(iu, iv)]
            at[a, s] = (iu, iv, U[iu], V[iv], B, Q)
        first = {}
        used = set(at) - gone
        # the strips that touch a face that is gone go too, unless there is light on them
        strips = []
        if self.e:
            for a in range(3):
                b = (a + 1) % 3
                for sa in (1, -1):
                    for sb in (1, -1):
                        fa, fb = (a, sa), (b, sb)
                        if fa in gone and fb in gone: continue
                        lit = max(edge(at[fa], a, b, sb)[1].max(), edge(at[fb], b, a, sa)[1].max())
                        if (fa in gone or fb in gone) and lit < 0.12: continue
                        strips.append((fa, fb, a, b, sa, sb))
        need = used | {f for q in strips for f in q[:2]}
        for k in need:
            iu, iv, U, V, B, Q = at[k]
            first[k] = put(Q.reshape(-1, 3), self.ax[k[0]] * k[1], B.reshape(-1), self.paint.get(k, self.col))
        for k in used:
            iu, iv, U, V, B, Q = at[k]
            nu, nv, f, s = len(U), len(V), first[k], k[1]
            for i in range(nu - 1):
                for j in range(nv - 1):
                    p, q, r, t = f + i * nv + j, f + (i + 1) * nv + j, f + (i + 1) * nv + j + 1, f + i * nv + j + 1
                    # (split along the way the shade runs)
                    d = abs(B[i, j] - B[i + 1, j + 1]) <= abs(B[i + 1, j] - B[i, j + 1])
                    two = [(p, q, r), (p, r, t)] if d else [(p, q, t), (q, r, t)]
                    tri += two if s > 0 else [(x, z, y) for x, y, z in two]
        right = np.linalg.det(self.ax) > 0
        for fa, fb, a, b, sa, sb in strips:
            ia, _, ta = edge(at[fa], a, b, sb)
            ib, _, tb = edge(at[fb], b, a, sa)
            A, B2 = [first[fa] + i for i in ia], [first[fb] + i for i in ib]
            z, i, j = [], 0, 0
            while i < len(A) - 1 or j < len(B2) - 1:
                if j == len(B2) - 1 or (i < len(A) - 1 and ta[i + 1] <= tb[j + 1]): z.append((A[i], A[i + 1], B2[j])); i += 1
                else: z.append((A[i], B2[j + 1], B2[j])); j += 1
            flip = sa * sb < 0
            tri += [(x, w, y) if flip else (x, y, w) for x, y, w in z]
        if self.e:
            for sx in (1, -1):
                for sy in (1, -1):
                    for sz in (1, -1):
                        S = (sx, sy, sz)
                        if any((a, S[a]) in gone for a in range(3)): continue
                        t = [first[a, S[a]] + corner(at[a, S[a]], S[(a + 1) % 3], S[(a + 2) % 3]) for a in range(3)]
                        tri.append(tuple(t) if sx * sy * sz > 0 else (t[0], t[2], t[1]))
        if not right: tri = [(x, z, y) for x, y, z in tri]
        return tri


def edge(F, a, b, sb):
    """The border of face a's grid towards face b (axis b, side sb): indices in the face, their shade, where along the edge."""
    iu, iv, U, V, B, Q = F
    nu, nv = len(U), len(V)
    if (a + 1) % 3 == b:
        i = nu - 1 if sb > 0 else 0
        return [i * nv + j for j in range(nv)], B[i], V
    j = nv - 1 if sb > 0 else 0
    return [i * nv + j for i in range(nu)], B[:, j], U


def corner(F, su, sv):
    nu, nv = len(F[2]), len(F[3])
    return (nu - 1 if su > 0 else 0) * nv + (nv - 1 if sv > 0 else 0)


def keep(X, A, tol):
    """The cuts along one side that the shade needs: each other is within `tol` of the straight line over it."""
    ks = list(range(len(X)))
    while len(ks) > 2:
        best, at = tol, None
        for n in range(1, len(ks) - 1):
            l, r = ks[n - 1], ks[n + 1]
            t = (X[l + 1:r] - X[l]) / (X[r] - X[l])
            e = np.abs(A[l + 1:r] - (A[l] + (A[r] - A[l]) * t[:, None])).max()
            if e < best: best, at = e, n
        if at is None: break
        ks.pop(at)
    return ks


class Soup:
    """Anything else (tubes, cones, bent plates): its own triangles and normals, corners that are one made one, a long
    triangle cut in four (its long sides halved) where the shade needs somewhere to stand."""
    def __init__(self, P, N, C, far):
        self.tol, self.far, self.kind = (TOL + far * 0.004) * loose[0], far, ''
        key = np.round(np.concatenate([P * 2000, N * 60, C * 255], axis=1)).astype(np.int64)
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        self.P, self.N, self.C = list(P[first].astype(float)), list(N[first].astype(float)), list(C[first].astype(float))
        mid = {}
        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid:
                n = self.N[a] + self.N[b]; l = np.linalg.norm(n) or 1
                mid[k] = len(self.P); self.P.append((self.P[a] + self.P[b]) / 2); self.N.append(n / l); self.C.append((self.C[a] + self.C[b]) / 2)
            return mid[k]
        def node(a, b, c, deep):
            g = [np.linalg.norm(self.P[x] - self.P[y]) > 1.5 for x, y in ((a, b), (b, c), (c, a))]
            n = sum(g)
            if not n or not deep: return (a, b, c, None)
            while not g[0] or (n == 2 and not g[1]): a, b, c, g = b, c, a, g[1:] + g[:1]
            if n == 1: d = m(a, b); kids = [(a, d, c), (d, b, c)]
            elif n == 2: d, e = m(a, b), m(b, c); kids = [(d, b, e), (a, d, e), (a, e, c)]
            else: d, e, f = m(a, b), m(b, c), m(c, a); kids = [(a, d, f), (d, b, e), (f, e, c), (d, e, f)]
            return (a, b, c, [node(*k, deep - 1) for k in kids])
        self.tree = [node(*(int(i) for i in t), 4) for t in inv.reshape(-1, 3) if len(set(t)) == 3]
        self.T = []
        def leaves(t):
            if t[3] is None: self.T.append(t[:3])
            else:
                for k in t[3]: leaves(k)
        for t in self.tree: leaves(t)
        self.T = np.array(self.T, int).reshape(-1, 3)
        self.P, self.N, self.C = np.array(self.P), np.array(self.N), np.array(self.C)

    def points(self): return (np.concatenate([self.P, self.P]), np.concatenate([self.N, -self.N])) if self.both else (self.P, self.N)
    def shade(self, ao):
        if self.both: ao = ao.reshape(2, -1).max(axis=0)       # (a sheet seen from either side: the lighter one's)
        self.ao = self.lift + (1 - self.lift) * ao
    lift, both = 0.0, False

    def fewest(self, tol):
        """The triangles the shade needs: one is cut only if a corner of its pieces is over `tol` off its own shade there."""
        out = []
        def under(t, into):
            into.update(t[:3])
            for k in t[3] or (): under(k, into)
        def go(t):
            if t[3] is not None:
                a, b, c = (self.P[i] for i in t[:3])
                got = set(); under(t, got); q = np.array(sorted(got))
                e, f = b - a, c - a; d = self.P[q] - a
                ee, ef, ff, de, df = e @ e, e @ f, f @ f, d @ e, d @ f
                w = ee * ff - ef * ef
                if w > 1e-12:
                    v, u = (ff * de - ef * df) / w, (ee * df - ef * de) / w
                    if np.abs(self.ao[t[0]] * (1 - v - u) + self.ao[t[1]] * v + self.ao[t[2]] * u - self.ao[q]).max() > tol:
                        for k in t[3]: go(k)
                        return
            out.append(t[:3])
        for t in self.tree: go(t)
        return np.array(out, int).reshape(-1, 3)

    def out(self, put):
        if not len(self.T): return []
        tol, T = self.tol, self.fewest(self.tol)
        while len(T) > 2 * len(self.tree) + 60 and tol < 0.6: tol *= 1.3; T = self.fewest(tol)
        T = T[self.ao[T].max(axis=1) >= 0.04]
        if not len(T): return []
        used = np.unique(T); at = np.zeros(len(self.P), int); at[used] = np.arange(len(used))
        f = put(self.P[used], self.N[used], self.ao[used], self.C[used])
        return [tuple(t) for t in at[T] + f]


def parasol(x, y0, y1, z, r, n, c, far, Soup):
    """A sunshade: panels that sag a little between their ribs, a hem hanging from the rim in shallow waves, a knob on top."""
    P, N = [], []
    def tri(a, b, d, up=True):
        a, b, d = (np.array(v, float) for v in (a, b, d)); k = np.cross(b - a, d - a); l = np.linalg.norm(k)
        if l < 1e-9: return
        k /= l
        if up and k[1] < 0: b, d, k = d, b, -k
        P.extend((a, b, d)); N.extend((k, k, k))
    at = lambda g, R, y: [x + math.cos(g) * R, y, z + math.sin(g) * R]
    n = 8 if n > 4 else 4; H = y1 - y0
    for j in range(n):
        a, b = j / n * 2 * math.pi, (j + 1) / n * 2 * math.pi; m = (a + b) / 2; k = math.cos((b - a) / 2)
        A, B, M = at(a, r, y0), at(b, r, y0), at(m, r * k * 0.985, y0 + 0.03); a2, b2, m2 = at(a, r * 0.5, y0 + H * 0.56), at(b, r * 0.5, y0 + H * 0.56), at(m, r * 0.5 * k, y0 + H * 0.5); top = [x, y1, z]
        for t in ((A, M, m2), (A, m2, a2), (M, B, b2), (M, b2, m2), (a2, m2, top), (m2, b2, top)): tri(*t)
        # the hem, its lower edge in two waves a panel
        steps = 6; rim = [[A[i] + (M[i] - A[i]) * f * 2 if f < 0.5 else M[i] + (B[i] - M[i]) * (f * 2 - 1) for i in range(3)] for f in [q / steps for q in range(steps + 1)]]
        low = [[p[0], p[1] - 0.13 - 0.035 * abs(math.sin(q / steps * 2 * math.pi)), p[2]] for q, p in enumerate(rim)]
        for q in range(steps): tri(rim[q], low[q], low[q + 1], False); tri(rim[q], low[q + 1], rim[q + 1], False)
    s = Soup(np.array(P), np.array(N), np.tile(c, (len(P), 1)), far); s.both, s.lift = True, 0.3
    k = Soup(*refine.solid([[x + dx * 0.05, y1 - 0.02 + dy, z + dz * 0.05] for dy in (0, 0.09) for dx, dz in ((1, 0), (0, 1), (-1, 0), (0, -1))], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]), np.tile(c * 0.8, (30, 1)), far)
    return [s, k]


def made(call, P, N, C, far):
    """A shape of the other small builder (shapes() of src/world/tln/piritasild.js), by the call that made it: a box a box, a bar
    a box along its line, a post round. The rest (walls, roofs, sheets) as its triangles, seen from both sides."""
    f, a = call[0], call[1:]
    if f == 'box' and (len(a) < 10 or a[9] is not False):
        x, z, y0, y1, w, d, yaw = (float(v) for v in a[:7]); cs, sn = math.cos(yaw), math.sin(yaw)
        if min(w, d, y1 - y0) > 1e-3:
            b = Box(np.array([x, (y0 + y1) / 2, z]), np.array([[cs, 0, -sn], [0, 1.0, 0], [sn, 0, cs]]), np.array([w, y1 - y0, d]) / 2, C[0], far)
            if len(a) > 8 and a[8] is None: b.off.add((1, 1))
            elif np.abs(C[-1] - C[0]).max() > 0.004: b.paint[1, 1] = C[-1]
            return [b]
    if f == 'bar':
        p, q, t = np.array(a[0], float), np.array(a[1], float), float(a[2]); d = q - p; l = np.linalg.norm(d)
        if l > 1e-3 and t > 1e-3:
            d /= l; s = np.array([1.0, 0, 0]) if abs(d[1]) > 0.95 else np.array([d[2], 0, -d[0]]); s /= np.linalg.norm(s)
            if abs(d[1]) > 0.95: s = s - d * (s @ d); s /= np.linalg.norm(s)
            u = np.cross(d, s)
            # (its axes in the order a box standing on the ground has them: along, up, across)
            ax = np.array([s, d, np.cross(s, d)]) if abs(d[1]) > 0.95 else np.array([d, u, np.cross(d, u)])
            return [Box((p + q) / 2, ax, np.array([t, l, t] if abs(d[1]) > 0.95 else [l, t, t]) / 2, C[0], far)]
    if f == 'post' and (len(a) < 7 or a[6] is None or a[6] > 4):
        x, z, y0, y1, r = (float(v) for v in a[:5]); n = int(a[6]) if len(a) > 6 and a[6] is not None else 6; r1 = float(a[7]) if len(a) > 7 and a[7] is not None else r
        c = C[C.sum(axis=1).argmax()]; sat = (c.max() - c.min()) / max(1e-6, c.max())
        if 0.2 < r < 0.9 and r1 > 0.1 and sat > 0.3 and y1 - y0 < 0.8 and (c[1] > max(c[0], c[2]) * 1.12 or c[0] > c[1] * 1.45 and c[2] > c[1] * 1.05) and far < 60:
            # a basket's or a bowl's planting: blossoms (leaves alone where it is green)
            R = max(r, r1) * 1.12; ball = Soup(np.array([[x - R, y0 - 0.06, z - R], [x + R, y1 + 0.1, z + R], [x, y0, z]]), np.tile([0, 1.0, 0], (3, 1)), np.tile(c, (3, 1)), far)
            P2, N2, C2 = refine.flowers(ball, int(abs(x) * 7 + abs(z) * 13), 3)
            s = Soup(P2, N2, C2, far); s.lift = 0.6; return [s]
        if r > 1.2 and r1 < 0.12 and y1 - y0 < 0.75 and far < 60: return parasol(x, y0, y1, z, r, n, c, far, Soup)
        if r >= 0.9:                                        # (a turret, a lantern: as many sides as it was given, flat ones)
            s = Soup(P, N, np.tile(c, (len(P), 1)), far); s.both = True; return [s]
        m = max(n, 6 if r < 0.03 or far > 90 else 8 if r < 0.07 else 10 if r < 0.16 else 14 if r < 0.5 else 20); col = C[C.sum(axis=1).argmax()]
        up = y1 > y0; lo, hi, rl, rh = (y0, y1, r, r1) if up else (y1, y0, r1, r); H = hi - lo; e = min(0.02, rh * 0.3, H * 0.2) if rh > 0.012 else 0
        prof = [(rl, lo), (rh + (rl - rh) * (e / H if H else 0), hi - e)] + ([(rh - e, hi)] if e else [(rh, hi)])
        if H > 3 and 0.035 < rl < 0.13 and far < 60:        # a lamp's or a flag's pole: the wider sleeve at its foot
            k, s = min(1.1, H * 0.2), rl * 1.35; prof = [(s, lo), (s, lo + k - 0.05), (rl * 1.02, lo + k)] + prof[1:]
        P2, N2 = [], []
        for (ra, ya), (rb, yb) in zip(prof, prof[1:]):
            t = np.array([yb - ya, ra - rb]); t = t / (np.linalg.norm(t) or 1)
            for j in range(m):
                A, B = j / m * 2 * math.pi, (j + 1) / m * 2 * math.pi
                v = lambda g, R, y: (np.array([x + math.cos(g) * R, y, z + math.sin(g) * R]), np.array([math.cos(g) * t[0], t[1], math.sin(g) * t[0]]))
                q = [v(A, ra, ya), v(B, ra, ya), v(B, rb, yb), v(A, rb, yb)]
                for i in ((0, 2, 1), (0, 3, 2)):
                    if np.linalg.norm(np.cross(q[i[1]][0] - q[i[0]][0], q[i[2]][0] - q[i[0]][0])) > 1e-9: P2 += [q[g][0] for g in i]; N2 += [q[g][1] for g in i]
        R, y = prof[-1]
        if R > 0.012:                                          # its flat top
            ring = [np.array([x + math.cos(j / m * 2 * math.pi) * R, y, z + math.sin(j / m * 2 * math.pi) * R]) for j in range(m)]
            for j in range(1, m - 1): P2 += [ring[0], ring[j + 1], ring[j]]; N2 += [np.array([0, 1.0, 0])] * 3
        return [Soup(np.array(P2), np.array(N2), np.tile(col, (len(P2), 1)), far)]
    s = Soup(P, N, C, far); s.both = True
    return [s]


def shade_all(shapes, env, ground, o):
    """Blender's ambient occlusion at every corner of the shapes: they, the walls round them and the ground all count."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.seed = 7
    sc.world = bpy.data.worlds.new('w'); sc.world.light_settings.distance = REACH
    sc.render.bake.target = 'VERTEX_COLORS'
    B = lambda p: np.stack([p[:, 0], -p[:, 2], p[:, 1]], axis=1)
    def mesh(name, V, F):
        me = bpy.data.meshes.new(name); me.from_pydata(B(V).tolist(), [], F); me.update()
        ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
        return ob
    # what throws the shade: the plain boxes and soups themselves, closed
    V, F, n = [], [], 0
    for s in shapes:
        if isinstance(s, Box):
            k = np.array([[i, j, l] for i in (-1, 1) for j in (-1, 1) for l in (-1, 1)], float) * s.h
            V.append(s.c + k @ s.ax - o); F += [tuple(n + i for i in q) for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]; n += 8
        elif len(s.T): V.append(s.P - o); F += [tuple(int(i) + n for i in t) for t in s.T]; n += len(s.P)
    mesh('casts', np.concatenate(V), F)
    if len(env): mesh('walls', env.reshape(-1, 3) - o, [(i, i + 1, i + 2) for i in range(0, len(env) * 3, 3)])
    if ground:
        x0, z0, st, nx, nz, H = ground
        gx, gz = np.meshgrid(x0 + np.arange(nx) * st, z0 + np.arange(nz) * st)
        mesh('ground', np.stack([gx.ravel(), np.array(H, float), gz.ravel()], axis=1) - o, [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1)])
    # where it is asked: a tiny triangle a corner, standing a hair off the face, that itself throws nothing
    pts, nor = zip(*[s.points() for s in shapes])
    P, N = np.concatenate(pts) - o, np.concatenate(nor)
    N = N / np.maximum(1e-9, np.linalg.norm(N, axis=1))[:, None]
    P = P + N * 0.006
    t = np.cross(N, np.where(np.abs(N[:, 1:2]) < 0.9, [[0, 1.0, 0]], [[1.0, 0, 0]])); t /= np.linalg.norm(t, axis=1)[:, None]
    b = np.cross(N, t)
    r = 0.0015
    tri = np.stack([P + t * r, P - t * r * 0.5 + b * r * 0.87, P - t * r * 0.5 - b * r * 0.87], axis=1).reshape(-1, 3)
    ask = mesh('ask', tri, [(i, i + 1, i + 2) for i in range(0, len(tri), 3)])
    ask.visible_diffuse = ask.visible_glossy = ask.visible_shadow = ask.visible_transmission = ask.visible_camera = False
    m = bpy.data.materials.new('m'); m.use_nodes = True; ask.data.materials.append(m)
    at = ask.data.color_attributes.new('ao', 'FLOAT_COLOR', 'CORNER'); ask.data.color_attributes.active_color = at
    bpy.context.view_layer.objects.active = ask; ask.select_set(True)
    bpy.ops.object.bake(type='AO')
    got = np.empty(len(tri) * 4, np.float32); ask.data.color_attributes['ao'].data.foreach_get('color', got)
    return got.reshape(-1, 3, 4)[:, :, 0].mean(axis=1).clip(0, 1)


def how_far(P, near):
    lo, hi = P.min(axis=0), P.max(axis=0)
    if not len(near): return 60.0
    d = np.hypot(np.maximum(0, np.maximum(lo[0] - near[:, 0], near[:, 0] - hi[0])), np.maximum(0, np.maximum(lo[2] - near[:, 1], near[:, 1] - hi[2]))).min()
    return max(4.0, float(d))


def convert(e):
    raw = np.fromfile(os.path.join(SRC, e['key'] + '.f32'), np.float32)
    n = e['n']
    P, N, C = (raw[i * n * 3:(i + 1) * n * 3].reshape(-1, 3).astype(float) for i in range(3))
    # what is turned and set down as a whole is worked on where it stands and written down as it was
    own, R, t0, big = P, np.eye(3), np.zeros(3), 1.0
    if e.get('matrix'):
        M = np.array(e['matrix'], float).reshape(4, 4); big = float(np.linalg.norm(M[0, :3])); R, t0 = M[:3, :3] / big, M[3, :3]      # (rows: where the mesh's own axes point)
        P, N = P @ R * big + t0, N @ R
    env = raw[9 * n:9 * n + 9 * e['env']].reshape(-1, 3, 3).astype(float)
    ground = (*e['ground'], raw[9 * n + 9 * e['env']:]) if e.get('ground') else None
    o = np.floor((P.min(axis=0) + P.max(axis=0)) / 2)
    shapes = []
    near = ROADS[((ROADS > P.min(axis=0)[[0, 2]] - 60) & (ROADS < P.max(axis=0)[[0, 2]] + 60)).all(axis=1)]
    # (a very big piece keeps its fine edges nearer the street: Delta has 7000 boxes)
    heavy, marks = max(1.0, (n / 3 / 25000) ** 0.5) * loose[0] ** 0.5, e['marks'] + [n]
    calls = e.get('calls') or [None] * len(e['marks'])
    for a, b, call in zip(marks, marks[1:], calls):
        if b <= a: continue
        if call: shapes += made(call, P[a:b], N[a:b], C[a:b], how_far(P[a:b], near) * heavy); continue
        got = box_of(P[a:b], N[a:b])
        far = how_far(P[a:b], near) * heavy
        shapes.append(Box(*got, C[a], far) if got else Soup(P[a:b], N[a:b], C[a:b], far))
    shapes = refine.refine(shapes, Box, Soup, e['key'])
    if PRN:                                       # (a boat's hull is smooth paint, and Pärnu's white slabs, posts and walls are render, not concrete)
        for s in shapes:
            if not s.kind or s.kind == 'wood' or (isinstance(s, Soup) and not len(s.C)): continue
            if e['key'].startswith('prn-river'): s.kind = ''
            elif s.kind in ('stone', 'concrete') and min(refine.srgb(s.C[0] if isinstance(s, Soup) else s.col)) > 0.72: s.kind = 'plaster'
    ao = shade_all(shapes, env, ground, o)
    i = 0
    for s in shapes:
        m = len(s.points()[0]); s.shade(ao[i:i + m]); i += m
    pos, nor, col, tris, count = [], [], [], {}, 0
    def put(p, nn, a, c):
        nonlocal count
        f = count; count += len(p)
        pos.append(p); nor.append(np.broadcast_to(nn, p.shape)); col.append(np.asarray(c).reshape(-1, 3) * (DARK + (1 - DARK) * a[:, None]))
        return f
    # by the 32 m square of the ground a shape stands in: a square's corners are kept from its own corner of the map
    cell = {}
    for s in shapes:
        q = s.points()[0]
        if len(q): cell.setdefault(tuple(np.floor((q.min(axis=0) + q.max(axis=0))[[0, 2]] / 64).astype(int)), []).append(s)
    squares, body = [], []
    for k in sorted(cell):
        f = count
        for s in cell[k]:
            t = s.out(put); tris.setdefault(s.kind, []).extend(t)
            if '--big' in args and len(t) > 600: print('   ', type(s).__name__, len(t), np.round(s.points()[0].min(axis=0), 1), np.round(np.ptp(s.points()[0], axis=0), 1))
        if count == f: continue
        P2, N2, C2 = np.concatenate(pos), np.concatenate(nor), np.concatenate(col); pos, nor, col = [], [], []
        if e.get('matrix'): P2, N2 = (P2 - t0) @ R.T / big, N2 @ R.T
        at = np.floor(P2.min(axis=0) * 100) / 100; step = max(1 / 1000, float((P2 - at).max()) / 65000)
        b = np.zeros(len(P2), np.dtype([('p', '<u2', 3), ('n', 'i1', 3), ('c', 'u1', 3)]))
        b['p'] = np.round((P2 - at) / step); b['n'] = np.round(N2 / np.maximum(1e-9, np.linalg.norm(N2, axis=1))[:, None] * 127); b['c'] = np.round(enc(C2.clip(0, 1)) * 255)
        squares.append([*(round(float(x), 2) for x in at), round(step, 7), len(P2)]); body.append(b.tobytes())
    # by grain, one after the other; what is a small share of the piece goes without one
    total = sum(map(len, tris.values()))
    for k in [k for k, t in tris.items() if k and len(t) < 0.02 * total]: tris.setdefault('', []).extend(tris.pop(k))
    groups, i = [], 0
    for k in sorted(tris):
        if tris[k]: groups.append([k, i, len(tris[k]) * 3]); i += len(tris[k]) * 3
    tris = np.array([t for k in sorted(tris) for t in tris[k]], np.uint32)
    wide = count > 65535
    head = json.dumps({'corners': count, 'indices': tris.size, 'wide': wide, 'groups': groups, 'squares': squares}, separators=(',', ':')).encode()
    head += b' ' * (-(len(head) + 4) % 4)
    data = b''.join(body); data += b'\0' * (-len(data) % 4)
    blob = struct.pack('<I', len(head)) + head + data + tris.astype(np.uint32 if wide else np.uint16).tobytes()
    open(os.path.join(OUT, e['key'] + '.bin'), 'wb').write(blob)
    # what the game knows the piece by: how many corners, and its corners and colours added up, a weight for each 36
    w = ((np.arange(n) // 36 * 40503) & 65535) / 65536 - 0.5
    sums = [round(float((own[:, i] * w).sum()), 3) for i in range(3)] + [round(float((C.sum(axis=1) * w).sum()), 3)]
    known = e.get('sums')                         # (as the game adds them up: a softened colour or shared corners are not the dump's)
    if known: sums = [round(float(v), 3) for v in known['s']]
    boxes = sum(isinstance(s, Box) for s in shapes)
    # and six spots of the ground under it, for a piece that was built before the map under it was in (forge.js)
    under = []
    if ground:
        x0, z0, st, nx, nz, H = ground
        for i in np.linspace(0, n - 1, 6).astype(int):
            a, b = int(round((P[i, 0] - x0) / st)), int(round((P[i, 2] - z0) / st))
            under.append([round(float(x0 + a * st), 1), round(float(z0 + b * st), 1), round(float(H[b * nx + a]), 2)])
    return {'n': known['n'] if known else n, 's': sums, 'g': under, 'shapes': len(shapes), 'boxes': boxes, 'triangles': len(tris), 'corners': count, 'bytes': len(blob)}


def main():
    os.makedirs(OUT, exist_ok=True)
    ip = opt('--index', os.path.join(OUT, 'index.json'))      # (several at once: an index each, then one with --join a.json,b.json)
    index = json.load(open(ip)) if os.path.exists(ip) else {}
    for f in filter(None, opt('--join', '').split(',')): index.update(json.load(open(f)))
    todo = [] if '--join' in args else [e for e in json.load(open(os.path.join(SRC, 'index.json'))) if (not ONLY or e['key'] in ONLY.split(',')) and not e['key'].startswith('orident')]      # (Orident's breaking glass keeps its own shapes)
    for e in todo:
        t = time.time()
        # a piece may grow to three and a half times its triangles, and one over 12 thousand no more than that without giving up some shade
        for loose[0] in (1.0, 1.7, 2.6, 4.0):
            got = convert(e)
            if not got or got['triangles'] < max(12000, 3.5 * e['n'] / 3): break
        if got: index[e['key']] = got
        print(f"{e['key']:34s} {got['shapes']:5d} shapes ({got['boxes']} boxes), triangles {got['n'] // 3:6d} -> {got['triangles']:6d}, corners {got['n']:6d} -> {got['corners']:6d}, {got['bytes'] / 1024:.0f} KB, {time.time() - t:.1f} s", flush=True)
    json.dump(dict(sorted(index.items())), open(ip, 'w'), indent=0)


main()
