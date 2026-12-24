"""What grows and stands in Riga's gardens (opera.py, bastejkalns.py): beds, carpets of flowers on the ground's own shape, clipped hedges and box balls, park benches, flags on
their masts, bronze on its stones. The bodies go into the far kit, leaves and single flowers into the near one."""
import math

import numpy as np
import shapely
import shapely.prepared
from scipy.spatial import Delaunay
from shapely.geometry import Point, Polygon, box as sbox

from riga import *
from statue import Field

LEAF, LAWN, BR = 0x8aad7b, 0xdcefc4, 0x9a8672


class Green:
    def __init__(self, S, k, f, t, o, seed=7):
        """t: the Turn it all is told in, standing at the world's point o."""
        self.S, self.k, self.f, self.t, self.q, self.o, self.r = S, k, f, t, t.small(), o, np.random.RandomState(seed)

    def W(self, u, v): return self.o[0] + u * self.t.c - v * self.t.s, self.o[1] + u * self.t.s + v * self.t.c

    def gy(self, u, v): return M.ground(*self.W(u, v))

    def back(self, x, z):
        """The kit's own x, z in the turn's u, v."""
        x, z = x - self.t.P(0, 0)[0], z - self.t.P(0, 0)[1]; return x * self.t.c + z * self.t.s, -x * self.t.s + z * self.t.c

    @staticmethod
    def noise(u, v): return 0.5 + 0.25 * math.sin(u * 0.9 + 1.3 * math.sin(v * 0.7)) + 0.25 * math.sin(v * 1.1 + 1.7 * math.sin(u * 0.5 + 2))

    def carpet(self, poly, col, lift=0.06, part='paint', step=2.0, up=None, kk=None):
        """A flat thing on the ground's own shape: lift metres over it, higher by up(u, v); col a colour or one of a place (u, v)."""
        kk = kk or self.t; c_ = (lambda x, z, y: col(*self.back(x, z))) if callable(col) else col
        for P in getattr(poly, 'geoms', [poly]):
            if P.is_empty or P.geom_type != 'Polygon': continue
            for T in shapely.constrained_delaunay_triangles(shapely.segmentize(P, step)).geoms: kk.face(part, [(u, v, self.gy(u, v) + lift + (up(u, v) if up else 0)) for u, v in list(T.exterior.coords)[:3]], c_, (0, 0, 1))

    def bloom(self, poly, cols, lift=0.1, step=0.42, up=None, high=0.13, leaf=0x5e8a54, seed=3, full=0.55):
        """A bed in flower seen from near: the same ground as a carpet, in tufts of about `step` metres, their feet in the shade of the leaves, their tops in petals (cols: a few
        colours, or one of a place (u, v)) on a share `full` of them, with loose petals. Lay a carpet of the mean colour under it for the far kit."""
        q, r = self.q, np.random.RandomState(seed); top = lambda u, v: self.gy(u, v) + lift + (up(u, v) if up else 0); H = {}
        for P in getattr(poly, 'geoms', [poly]):
            if P.is_empty or P.geom_type != 'Polygon': continue
            rim = [c for g in (P.exterior, *P.interiors) for c in list(shapely.segmentize(g, step).coords)[:-1]]; a, b, c, d = P.bounds; core = shapely.prepared.prep(P.buffer(-step * 0.42)); body = shapely.prepared.prep(P.buffer(0.01))
            inn = [p for j in range(int((d - b) / step / 0.87) + 2) for i in range(int((c - a) / step) + 2) for p in [(a + step * (i + 0.5 * (j % 2)) + r.uniform(-0.13, 0.13) * step, b + step * 0.87 * j + r.uniform(-0.13, 0.13) * step)] if core.contains(Point(p))]
            A = np.array(rim + inn); n = len(rim); hi = np.where(np.arange(len(A)) < n, 0.15, np.where(r.rand(len(A)) < full, r.uniform(0.65, 1.0, len(A)), r.uniform(0.0, 0.35, len(A)))); Y = [top(*p) + high * h for p, h in zip(A, hi)]
            C = [mixed(dim(leaf, r.uniform(0.85, 1.15)), dim(cols(*p) if callable(cols) else cols[int(r.rand() * len(cols))], r.uniform(0.92, 1.06)), min(1.0, 0.12 + 0.95 * h)) for p, h in zip(A, hi)]
            for t in Delaunay(A).simplices:
                if not body.contains(Point(A[t].mean(0))): continue
                p = [(*A[i], Y[i]) for i in t]; n_ = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0])); n_ = n_ * (1 if n_[2] > 0 else -1); l = np.linalg.norm(n_); n_ = n_ / l if l > 1e-6 else (0, 0, 1)
                K = {tuple(round(w, 2) for w in q.P(x, y)): C[i] for (x, y, _), i in zip(p, t)}; q.face('grit', p, lambda x, z, y, K=K: min(K.items(), key=lambda e: (e[0][0] - x) ** 2 + (e[0][1] - z) ** 2)[1], (n_[0] * 0.8, n_[1] * 0.8, n_[2]))
            for p, h, y, c in zip(A[n:], hi[n:], Y[n:], C[n:]):
                if h < 0.6 or r.rand() > 0.42: continue
                z, e = r.uniform(0.05, 0.085), r.uniform(0, 1.57); co, si = math.cos(e) * z, math.sin(e) * z; q.face('sheet', [(p[0] + co, p[1] + si, y + 0.03), (p[0] - si, p[1] + co, y + 0.045), (p[0] - co, p[1] - si, y + 0.03), (p[0] + si, p[1] - co, y + 0.02)], mixed(c, 0xffffff, r.uniform(0.25, 0.7)), (0, 0, 1))

    def edge(self, poly, h, col, out=1, part='stone', step=3.0, low=0.1, kk=None):
        """The upright side of a kerb round poly, looking outwards (out 1) or in (-1)."""
        kk = kk or self.t; P = shapely.segmentize(shapely.geometry.polygon.orient(poly, 1), step); c = list(P.exterior.coords)
        for a, b in zip(c, c[1:]): L = math.hypot(b[0] - a[0], b[1] - a[1]); n = ((b[1] - a[1]) / L * out, -(b[0] - a[0]) / L * out); kk.face(part, [(*a, self.gy(*a) - low), (*b, self.gy(*b) - low), (*b, self.gy(*b) + h), (*a, self.gy(*a) + h)], col, (*n, 0))

    def mound(self, u0, u1, v0, v1, h, col, nu, nv, part='paint'):
        """A bed as one soft cushion: h(u, v) over the ground, col(u, v); lit round."""
        U_, V_ = np.linspace(u0, u1, nu + 1), np.linspace(v0, v1, nv + 1); t, k = self.t, self.k; Y = lambda u, v: self.gy(u, v) + h(u, v); e = 0.12
        nor = lambda u, v: (-(Y(u + e, v) - Y(u - e, v)) / (2 * e), -(Y(u, v + e) - Y(u, v - e)) / (2 * e), 1.0); o = t.P(0, 0)
        for i in range(nu):
            for j in range(nv):
                c = [(U_[i], V_[j]), (U_[i + 1], V_[j]), (U_[i + 1], V_[j + 1]), (U_[i], V_[j + 1])]; n0 = len(k.f); t.face(part, [(*p, Y(*p)) for p in c], lambda x, z, y: col(*self.back(x, z)), (0, 0, 1))
                for g in k.f[n0:]:
                    N = []
                    for p in g.p: a = t.D(nor(*self.back(p[0], p[2]))); l = math.sqrt(sum(x * x for x in a)); N.append((a[0] / l, a[2] / l, a[1] / l))
                    g.smooth = N

    def plant(self, u, v, y, h, w, col=LEAF, tip=None, n=3, size=0.07):
        """A small plant: n pointed blades leaning out of one root, a flower on each."""
        e0 = self.r.uniform(0, 6.28)
        for i in range(n):
            e = e0 + 6.283 * i / n + self.r.uniform(-0.4, 0.4); c, s = math.cos(e), math.sin(e); H = h * self.r.uniform(0.75, 1.1); b = w * 0.4; p = (u + c * w, v + s * w, y + H)
            self.q.face('sheet', [(u - s * b, v + c * b, y), (u + s * b, v - c * b, y), p], dim(col, self.r.uniform(0.85, 1.15)), (c * 0.5, s * 0.5, 0.8))
            if tip is not None: z = size * self.r.uniform(0.8, 1.25); self.q.face('sheet', [(p[0] - s * z, p[1] + c * z, p[2]), (p[0] + c * z * 0.8, p[1] + s * z * 0.8, p[2] - z * 0.4), (p[0] + s * z, p[1] - c * z, p[2]), (p[0] - c * z * 0.8, p[1] - s * z * 0.8, p[2] + z * 0.6)], dim(tip, self.r.uniform(0.92, 1.08)), (c * 0.4, s * 0.4, 1))

    def leaves(self, u, v, y, r, n, col, flat_=0.8):
        """Leaves standing off a clipped ball."""
        for i in range(n):
            a, b = self.r.uniform(0, 6.283), self.r.uniform(0.0, 1.4); d = (math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)); p = [u + d[0] * r, v + d[1] * r, y + d[2] * r * flat_]; w = 0.06 + 0.04 * self.r.rand(); s = (-math.sin(a) * w, math.cos(a) * w)
            self.q.face('sheet', [(p[0] - s[0], p[1] - s[1], p[2] - 0.03), (p[0] + s[0], p[1] + s[1], p[2] - 0.03), (p[0] + d[0] * 0.1, p[1] + d[1] * 0.1, p[2] + 0.1)], dim(col, self.r.uniform(0.86, 1.16)), (d[0], d[1], d[2] + 0.5))

    def ball(self, u, v, r, col=0x86a873, n=60, y=None):
        """A clipped ball of box."""
        y = self.gy(u, v) if y is None else y; P = [(r * 0.8, y), (r, y + r * 0.42), (r * 0.93, y + r * 0.72), (r * 0.7, y + r * 1.0), (r * 0.36, y + r * 1.15), (0, y + r * 1.2)]
        for a, b, e in ((0, 3, 0.35), (2, 4, 0.75), (3, 6, 1.0)): self.t.lathe('grit', u, v, P[a:b], mixed(0x5e8a54, col, e), 14, False)
        self.leaves(u, v, y + r * 0.35, r * 0.98, n, dim(col, 1.08), 0.85)

    def hedge(self, u0, u1, v0, v1, h, solid=True):
        """A clipped hedge along u: its body from afar, leaves near by."""
        n = max(1, round((u1 - u0) / 1.6)); t, q, gy, r = self.t, self.q, self.gy, self.r
        for i in range(n):
            a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n; ga, gb = gy(a, v0), gy(b, v0); c = lambda x, z, y, g=min(ga, gb): dim(0x86a873, 0.8 + 0.3 * min(1, max(0, (y - g) / h)) + 0.08 * self.noise(x * 2, z * 2)); e = 0.12
            for v, s, w in ((v0, -1, v0 + e), (v1, 1, v1 - e)): t.face('paint', [(a, v, ga - 0.1), (b, v, gb - 0.1), (b, v, gb + h - e), (a, v, ga + h - e)], c, (0, s, 0)); t.face('paint', [(a, v, ga + h - e), (b, v, gb + h - e), (b, w, gb + h), (a, w, ga + h)], c, (0, s, 1))
            t.face('paint', [(a, v0 + e, ga + h), (b, v0 + e, gb + h), (b, v1 - e, gb + h), (a, v1 - e, ga + h)], c, (0, 0, 1))
            for j in range(30):
                u, s = r.uniform(a, b), r.choice((-1, 0, 1)); w = 0.07; v, y = (r.uniform(v0, v1), ga + h - 0.02) if s == 0 else (v1 if s > 0 else v0, r.uniform(ga + 0.1, ga + h)); q.face('sheet', [(u - w, v, y - 0.05), (u + w, v, y - 0.05), (u + r.uniform(-w, w), v + s * 0.08, y + 0.1)], dim(0x93b67e, r.uniform(0.85, 1.18)), (0, s, 0.6 if s else 1))
        for u, s in ((u0, -1), (u1, 1)): t.face('paint', [(u, v0, gy(u, v0) - 0.1), (u, v1, gy(u, v1) - 0.1), (u, v1, gy(u, v1) + h - 0.06), (u, v0, gy(u, v0) + h - 0.06)], 0x86a873, (s, 0, 0))
        if solid: self.S.wall(self.W(u0, (v0 + v1) / 2), self.W(u1, (v0 + v1) / 2), top=gy((u0 + u1) / 2, v0) + h, half=(v1 - v0) / 2)

    def bench(self, u, v, deg, col=0xc39468, iron=0x4c5a56):
        """A park bench looking to the turn's v turned by deg: a cast iron frame, warm boards."""
        w = self.W(u, v); a = math.degrees(math.atan2(self.t.s, self.t.c)) + deg; b = self.S.turn(self.k, w, a, self.f); y = self.gy(u, v); s = b.small()
        for i in range(3): b.box('wood', -0.95, 0.95, -0.24 + 0.17 * i, -0.1 + 0.17 * i, y + 0.42, y + 0.46, col, '')
        for i in range(2): b.box('wood', -0.95, 0.95, -0.36 - 0.03 * i, -0.32 - 0.03 * i, y + 0.56 + 0.17 * i, y + 0.69 + 0.17 * i, col, '')
        for x in (-0.75, 0.75): s.box('metal', x - 0.025, x + 0.025, -0.3, 0.24, y + 0.36, y + 0.42, iron, ''); s.bar('metal', (x, -0.2, y - 0.05), (x, -0.4, y + 0.88), 0.05, 0.05, iron, 'az'); s.bar('metal', (x, 0.2, y - 0.05), (x, 0.16, y + 0.38), 0.05, 0.05, iron, 'az'); s.bar('metal', (x, -0.33, y + 0.64), (x, 0.2, y + 0.62), 0.04, 0.05, iron, 'az')
        r = math.radians(a); d = (math.cos(r) * 0.95, math.sin(r) * 0.95); self.S.wall((w[0] - d[0], w[1] - d[1]), (w[0] + d[0], w[1] + d[1]), top=y + 0.8, half=0.3)

    def flag(self, u, v, bands, h=9.0, GOLD=0xe8c063):
        """A flag on a white mast: bands (share of its height, colour) from the top."""
        t = self.t; y = self.gy(u, v); t.lathe('stone', u, v, [(0.3, y - 0.1), (0.28, y + 0.14), (0.12, y + 0.18)], 0xd9d4cc, 10); t.lathe('paint', u, v, [(0.075, y), (0.06, y + h * 0.6), (0.04, y + h)], 0xf4f4f2, 8); t.lathe('metal', u, v, [(0.02, y + h), (0.09, y + h + 0.09), (0.0, y + h + 0.18)], GOLD, 8); self.S.post(*self.W(u, v), 0.2, y + 3); y1 = y + h - 0.15; H, L = 1.15, 2.2
        w = lambda s: (u + 0.06 + L * s, v + 0.2 * math.sin(s * 7) * s + 0.1 * s, -0.14 * s * s)
        for i in range(8):
            a, b = w(i / 8), w((i + 1) / 8); z = 0.0
            for share, c in bands: t.face('sheet', [(a[0], a[1], y1 + a[2] - H * (z + share)), (b[0], b[1], y1 + b[2] - H * (z + share)), (b[0], b[1], y1 + b[2] - H * z), (a[0], a[1], y1 + a[2] - H * z)], dim(c, 1 + 0.06 * math.cos(i * 1.6)), (-(b[1] - a[1]), b[0] - a[0], 0)); z += share

    def cast(self, at, h, look, tris, extra=None, y=None, col=BR, post=True, far=False, wide=0.5, tall=1.25, **o):
        """A bronze figure h tall."""
        y = self.gy(*at) if y is None else y; R = Field((at[0] - h * wide, at[1] - h * wide, y - 0.02), (at[0] + h * wide, at[1] + h * wide, y + h * tall), h * 0.021); R.person(at, y, h, look, **o)
        if extra: extra(R, y)
        n = R.cast(self.t if far else self.q, 'plaster', col, tris, 1, 0.4)
        if post: self.S.post(*self.W(*at), 0.35, y + h)
        return n
