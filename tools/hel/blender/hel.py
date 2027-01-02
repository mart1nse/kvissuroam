"""What Helsinki's landmarks are made with (24 Dec 2026): Tallinn's toolbox (tools/tln/blender: fronts.py, place.py, parts.py) pointed at Helsinki's map, and the
shapes a town of Engel's needs: columns with their capitals, entablatures that turn corners, gables, domes, granite walls and flights of steps.

A `Site` is a place: its models (public/data/hel/bake/<name>.bin), the map's houses they take the place of (src/world/hel/remaster.json) and what a car
drives on and meets there that the map does not have (src/world/hel/plan.json, read by src/world/hel/marks.js): terraces and steps as slabs with a way
under them, walls that stop a car below their top.

    S = Site('senate', (375, 9880), 9.0)
    t = S.turn(k, (377.1, 9852.3), -1.27)          # a frame of its own: u along the building, v to its right, metres
    t.column(4.2, 27, 19.3, 32.0, 0.62)
"""
import gzip
import fcntl
import json
import math
import os
import struct
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'tln', 'blender'))
import mapdata as M                                               # noqa: E402
import parts                                                      # noqa: E402
import place                                                      # noqa: E402
from fronts import Front                                          # noqa: E402
from parts import Kit, dim, mixed                                 # noqa: E402,F401

def city(name='hel'):
    """Whose map and folders: 'hel', 'riga' (tools/riga/blender/riga.py), 'tartu' (tools/tartu/blender/tartu.py), or 'hml' for Hämeenlinna's places (src/world/hml/places.js; no house of that map can be hidden or cut)."""
    global PLAN, MEETS, TOWN
    TOWN = name
    M.SEC = os.path.join(ROOT, 'public', 'data', *([] if name == 'tartu' else [name]), 'sec'); M._sec.clear(); parts.OUT = os.path.join(ROOT, 'public', 'data', name, 'bake')
    place.LIST = os.path.join(ROOT, 'src', 'world', name, 'remaster.json'); PLAN = os.path.join(ROOT, 'src', 'world', name, 'plan.json'); MEETS = os.path.join(ROOT, 'src', 'world', name, 'meets.json')


city(os.environ.get('MARKS', 'hel'))                      # (`riga` by tools/riga/blender/riga.py, `tartu` by tools/tartu/blender/tartu.py)


def note(path, name, value):
    """A recipe's own line in a list all recipes write (nothing: its line goes)."""
    if not value and not os.path.exists(path): return
    D = json.load(open(path)) if os.path.exists(path) else {}
    if value: D[name] = value
    else: D.pop(name, None)
    text = '{\n' + ',\n'.join(f' {json.dumps(n)}: {json.dumps(v, separators=(",", ":"))}' for n, v in sorted(D.items())) + '\n}\n'
    if os.path.exists(path) and open(path).read() == text: return          # (written for nothing it would reload every page of the dev server)
    with open(path, 'w') as fh: fh.write(text)
R2 = lambda a: [round(float(v), 2) for v in a]
# colours as they are in daylight (parts.soft takes them to the game's pastels)
WHITE, STONE, GRANITE, RED_GRANITE, COPPER, GOLD, IRON, TIN = 0xf4f1e9, 0xd9d2c4, 0xa9a29a, 0xb39c8c, 0x9cc4b4, 0xe9bd55, 0x35343a, 0x6d7076


def sides(base, x, z, r=60, long=2.0):
    """The walls of a house of the map on the ground, from its square's recipe file (tools/tartu/houses.py): [(a, b, foot, top)...] as (x, z), a to the
    left from outside; print them to place a front."""
    out = []
    for sx in sorted({int((x + d - M.G) // M.S) for d in (-r, r)}):
        for sz in sorted({int((z + d - M.G) // M.S) for d in (-r, r)}):
            f = os.path.join(ROOT, 'public', 'data', TOWN, *([] if TOWN == 'tartu' else ['town']), 'houses', f'{sx}_{sz}.bin')
            if not os.path.exists(f): continue
            b = open(f, 'rb').read(); b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
            _, houses, n, pts, eaves, chims = struct.unpack_from('<6I', b, 4); o = [28]
            def take(t, c): a = np.frombuffer(b, t, c, o[0]); o[0] += a.nbytes; return a
            take('<i4', houses * 3); H = take('<i2', houses * 4).reshape(-1, 4).astype(int); W = take('<i2', n * 7).reshape(-1, 7).astype(float)
            P = take('<i2', pts * 2).reshape(-1, 2) / 100; take('<i2', eaves * 13); take('<i2', chims * 8); C = take('u1', n * 5).reshape(-1, 5)
            X, Z, p = M.G + (sx + 0.5) * M.S, M.G + (sz + 0.5) * M.S, 0
            for w, c in zip(W, C):
                q = P[p:p + int(c[4])]; p += int(c[4]); h = H[int(w[5])]; a, e = (X + w[0] / 80, Z + w[1] / 80), (X + w[2] / 80, Z + w[3] / 80)
                if h[1] == base and math.hypot(a[0] - x, a[1] - z) < r + 40 and math.hypot(e[0] - a[0], e[1] - a[1]) >= long and w[6] < 0: out.append((a, e, h[0] / 100, h[0] / 100 + max(t for _, t in q)))
    return out


class Site(place.Place):
    def __init__(self, name, origin, y0):
        super().__init__(name, origin, y0); self.plan = dict(slabs=[], walls=[], posts=[], free=[], drop=[], clear=[], bare=[], boxes=[], trees=[], ground=[]); self.cars = []

    def turn(self, k, at, deg=0.0, fine=None): return Turn(k, self.uv(at), math.radians(deg), fine)

    def house(self, base, x, z, col=None, hide=False, roof=False, r=60, reach=0):
        super().house(base, x, z, col, hide, roof, r, reach); h = self.houses[-1]; key = lambda q: (int((q[0] - M.G) // M.S), int((q[1] - M.G) // M.S))
        for d in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r)):                      # (a long house may stand with its middle in the square next to the one that holds it)
            sx, sz = key((x + d[0], z + d[1])); s = M.square(sx, sz); m = s['X'].mean(1)
            if ((s['B'] == base) & (abs(m[:, 0] - h['x']) + abs(m[:, 2] - h['z']) < r)).any():
                if (sx, sz) != key((h['x'], h['z'])): h['sq'] = f'{sx}_{sz}'
                return

    # ---- what a car meets (all in the game's own metres)
    def slab(self, poly, y, top=None):
        """A floor over a polygon [(x, z)...] (any outline without holes), y its height, or three (x, z, y) points it goes through; top: a slope that comes
        up to that height and goes on level, its crest rounded."""
        if not isinstance(y, (int, float)):
            (x0, z0, a), (x1, z1, b), (x2, z2, c) = y; d = (x1 - x0) * (z2 - z0) - (x2 - x0) * (z1 - z0)
            gx = ((b - a) * (z2 - z0) - (c - a) * (z1 - z0)) / d; gz = ((c - a) * (x1 - x0) - (b - a) * (x2 - x0)) / d
            y = [round(a + gx * (poly[0][0] - x0) + gz * (poly[0][1] - z0), 3), round(gx, 5), round(gz, 5)]          # (at the outline's first point, and how it rises towards x and z)
        else: y = [round(y, 3), 0, 0]
        self.plan['slabs'].append([y if top is None else [*y, round(top, 3)], *[round(float(q), 2) for p in poly for q in p]])

    def wall(self, *pts, top, low=None, half=0.15, both=False):
        """A wall along a line of points that stops a car below `top` (and above `low`), whoever comes from outside: to the left of the way it goes seen
        from above with z down (as Turn.mould and granite_wall); both: from its two sides."""
        for a, b in zip(pts, pts[1:]):
            q = [*R2((*a, *b)), round(top, 2)]
            if low is not None or half != 0.15: q.append(None if low is None else round(low, 2))
            if half != 0.15: q.append(round(half, 2))
            self.plan['walls'].append(q)
            if both: self.plan['walls'].append([*q[2:4], *q[:2], *q[4:]])

    def solid(self, x, z, deg, hx, hz, top, low=None): self.plan['boxes'].append([*R2((x, z)), round(deg, 1), *R2((hx, hz, top)), *([] if low is None else [round(low, 2)])])       # (stops a car from all four sides)
    def post(self, x, z, r, top): self.plan['posts'].append(R2((x, z, r, top)))
    def free(self, x, z, deg, hx, hz): self.plan['free'].append(R2((x, z, deg, hx, hz)))
    def drop(self, base, x0, z0, x1, z1): self.plan['drop'].append([base, *R2((x0, z0, x1, z1))])
    def off(self, a, b, y): self.plan['bare'].append([*R2((*a, *b)), round(y, 2)])       # (the map's own wall from a to b, a on the left from the street, is not drawn up to y: src/world/tartu/bare.js)
    def clear(self, *poly): self.plan['clear'].append(R2([q for p in poly for q in p]))       # (no tree, bush or lamp of the map's inside)
    def ground(self, kind, *poly): assert kind in ('gravel', 'grass', 'setts', 'pavers', 'tarmac'), kind; self.plan['ground'].append([kind, *R2([q for p in poly for q in p])])       # ('gravel', 'grass', 'setts', 'pavers', 'tarmac': the map's own ground there, for the eye and for the wheels)
    def plant(self, x, z, h, crown, kind): self.plan['trees'].append([*R2((x, z)), round(h, 1), round(crown, 1), 16 + kind])       # (a tree of the map's kinds, its stem met as any: src/trees/kinds.js)

    def save(self, kits, name=None, **o):
        with open(os.path.join(tempfile.gettempdir(), 'linnaring-recipes.lock'), 'w') as lock:              # (two recipes run side by side write the same lists)
            fcntl.flock(lock, fcntl.LOCK_EX); super().save(kits, name)
            if not name: note(PLAN, self.name, {k: v for k, v in self.plan.items() if v}); note(MEETS, self.name, self.cars)


class Leaf(Front):
    """A front whose thin glazing bars, sills' edges and curtains go to the kit drawn from near only."""
    kf = None

    def bars(self, o, d, face, col, uprights=(), rails=(), fw=0.06, part='metal'):
        thin = lambda q: self.kf is not None and q[1] < 0.06
        super().bars(o, d, face, col, [q for q in uprights if not thin(q)], [q for q in rails if not thin(q)], fw, part); k, self.k = self.k, self.kf or self.k
        for s, w in uprights:
            if thin((s, w)): self.box(part, s - w / 2, s + w / 2, -d, -face - 0.012, o['y0'] + fw, min(o['y1'] - fw, self.headat(o, s) - 0.02), col, 'tb')
        for y, h in rails:
            if thin((y, h)) and y < o['sp']: self.box(part, o['s0'] + fw, o['s1'] - fw, -d, -face - 0.012, y - h / 2, y + h / 2, col, 'lrb')
            elif thin((y, h)):
                m = [a for a, q in (o['arc'] or []) if q >= y]
                if m: self.box(part, min(m), max(m), -d, -face - 0.012, y - h / 2, y + h / 2, col, 'lrb')
        self.k = k


class Turn:
    """A kit in a frame of its own: u along it, v across (to the right of u, seen from above), y the map's height."""

    def __init__(self, k, o=(0, 0), a=0.0, fine=None): self.k, self.o, self.c, self.s, self.a = k, o, math.cos(a), math.sin(a), a; self.fine = fine or k       # (fine: the kit that takes what is seen from near only)
    def P(self, u, v): return (self.o[0] + u * self.c - v * self.s, self.o[1] + u * self.s + v * self.c)
    def D(self, d): return (d[0] * self.c - d[1] * self.s, d[0] * self.s + d[1] * self.c, d[2])
    def turn(self, at=(0, 0), deg=0.0): return Turn(self.k, self.P(*at), self.a + math.radians(deg), self.fine)
    def small(self): return Turn(self.fine, self.o, self.a)

    def face(self, part, pts, col, out, lit=False, uv=None): self.k.face(part, [(*self.P(p[0], p[1]), p[2]) for p in pts], col, self.D(out), lit, uv)

    def box(self, part, u0, u1, v0, v1, y0, y1, col, skip='b', lit=False):
        u0, u1 = min(u0, u1), max(u0, u1); v0, v1 = min(v0, v1), max(v0, v1)
        Q = {'w': ([(u0, v0, y0), (u0, v1, y0), (u0, v1, y1), (u0, v0, y1)], (-1, 0, 0)), 'e': ([(u1, v0, y0), (u1, v1, y0), (u1, v1, y1), (u1, v0, y1)], (1, 0, 0)),
             'n': ([(u0, v0, y0), (u1, v0, y0), (u1, v0, y1), (u0, v0, y1)], (0, -1, 0)), 's': ([(u0, v1, y0), (u1, v1, y0), (u1, v1, y1), (u0, v1, y1)], (0, 1, 0)),
             'b': ([(u0, v0, y0), (u1, v0, y0), (u1, v1, y0), (u0, v1, y0)], (0, 0, -1)), 't': ([(u0, v0, y1), (u1, v0, y1), (u1, v1, y1), (u0, v1, y1)], (0, 0, 1))}
        for q, (pts, out) in Q.items():
            if q not in skip: self.face(part, pts, col, out, lit)

    def lathe(self, part, u, v, prof, col, n=8, cap=True): self.k.lathe(part, *self.P(u, v), prof, col, n, cap)
    def tube(self, part, path, r, col, n=6): self.k.tube(part, [(*self.P(p[0], p[1]), p[2]) for p in path], r, col, n)
    def bar(self, part, a, b, w, h, col, skip=''): self.k.bar(part, (*self.P(a[0], a[1]), a[2]), (*self.P(b[0], b[1]), b[2]), w, h, col, skip)
    def front(self, a, b, top, y0, col, **o): F = Leaf(self.k, self.P(*a), self.P(*b), top, y0, col, **o); F.kf = self.fine if self.fine is not self.k else None; return F

    # ---- the orders
    def column(self, u, v, y0, y1, r, col=WHITE, order='corinthian', n=14, part='plaster', flutes=False):
        """A column on its square foot, r its radius low down; it swells a little and draws in under its capital."""
        self.box(part, u - r * 1.38, u + r * 1.38, v - r * 1.38, v + r * 1.38, y0, y0 + r * 0.42, col)
        cap = {'corinthian': 2.3, 'ionic': 1.0, 'doric': 0.9}[order] * r; b = y0 + r * 0.42; t = y1 - cap
        prof = [(r * 1.3, b), (r * 1.36, b + r * 0.16), (r * 1.26, b + r * 0.3), (r * 1.08, b + r * 0.36), (r * 1.18, b + r * 0.5), (r * 1.02, b + r * 0.6), (r, b + (t - b) * 0.33), (r * 0.95, b + (t - b) * 0.68), (r * 0.85, t - r * 0.1), (r * 0.95, t - r * 0.06), (r * 0.95, t)]
        self.lathe(part, u, v, prof, col, n, cap=False); c = dim(col, 0.98)
        if order == 'corinthian':
            self.lathe(part, u, v, [(r * 0.82, t), (r * 0.86, t + cap * 0.5), (r * 1.12, t + cap * 0.86)], dim(col, 0.9), n, cap=False)
            F = self.small()
            for ring, (h0, h1, out, m) in enumerate(((0.0, 0.42, 0.34, 8), (0.18, 0.7, 0.42, 8))):                  # (its leaves, two rings, their tips bent out)
                for i in range(m):
                    a = 2 * math.pi * (i + 0.5 * ring) / m + 0.2; ca, sa = math.cos(a), math.sin(a); w = r * 0.27
                    q = lambda d, s, h: (u + ca * d - sa * s, v + sa * d + ca * s, t + cap * h)
                    F.face(part, [q(r * 0.88, -w, h0), q(r * 0.88, w, h0), q(r * 1.0, w * 0.9, h1 - 0.08), q(r * 1.0, -w * 0.9, h1 - 0.08)], c, (ca, sa, 0.1))
                    F.face(part, [q(r * 1.0, -w * 0.9, h1 - 0.08), q(r * 1.0, w * 0.9, h1 - 0.08), q(r * (0.88 + out), 0, h1)], col, (ca * 0.4, sa * 0.4, 1))
            for i in range(4):                                                                                       # (the four scrolls under the corners)
                a = math.pi / 4 + i * math.pi / 2; ca, sa = math.cos(a), math.sin(a); g = r * 0.16
                self.box(part, u + ca * r * 1.28 - g, u + ca * r * 1.28 + g, v + sa * r * 1.28 - g, v + sa * r * 1.28 + g, t + cap * 0.66, t + cap * 0.88, col, '')
            self.box(part, u - r * 1.22, u + r * 1.22, v - r * 1.22, v + r * 1.22, t + cap * 0.88, y1, col, '')
        elif order == 'ionic':
            self.lathe(part, u, v, [(r * 0.85, t), (r * 1.1, t + cap * 0.3)], col, n, cap=False)
            for s in (-1, 1):                                                                                         # (the scrolls, seen from u's sides as rolls)
                self.k.tube(part, [(*self.P(u + s * r * 1.02, v - r * 0.95), t + cap * 0.28), (*self.P(u + s * r * 1.02, v + r * 0.95), t + cap * 0.28)], r * 0.34, col, 8)
                for e in (-1, 1):
                    w = [(u + s * r * 1.02 + r * 0.34 * math.cos(2 * math.pi * i / 8), v + e * r * 0.95, t + cap * 0.28 + r * 0.34 * math.sin(2 * math.pi * i / 8)) for i in range(8)]
                    for i in range(1, 7): self.face(part, [w[0], w[i], w[i + 1]], dim(col, 0.94), (0, e, 0))
            self.box(part, u - r * 1.05, u + r * 1.05, v - r * 0.95, v + r * 0.95, t + cap * 0.3, t + cap * 0.7, col, ''); self.box(part, u - r * 1.25, u + r * 1.25, v - r * 1.1, v + r * 1.1, t + cap * 0.7, y1, col, '')
        else:
            self.lathe(part, u, v, [(r * 0.86, t), (r * 0.92, t + cap * 0.2), (r * 1.22, t + cap * 0.55)], col, n); self.box(part, u - r * 1.28, u + r * 1.28, v - r * 1.28, v + r * 1.28, t + cap * 0.55, y1, col, '')

    def mould(self, path, prof, col, closed=True, part='plaster', long=6.0):
        """A moulding along a path [(u, v)...] with its corners mitred; outside is to the left of the way it goes seen from above with v down
        (a square: (-w, w), (w, w), (w, -w), (-w, -w)). prof: [(out, y)...] from its foot up, y the map's height."""
        n = len(path); N = n if closed else n - 1; nor = []
        for i in range(N):
            a, b = path[i], path[(i + 1) % n]; l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; nor.append((-(b[1] - a[1]) / l, (b[0] - a[0]) / l))
        off = []
        for i in range(n):
            p, q = (nor[i - 1], nor[i % N]) if closed else (nor[max(0, i - 1)], nor[min(N - 1, i)]); d = 1 + p[0] * q[0] + p[1] * q[1]
            off.append(((p[0] + q[0]) / d, (p[1] + q[1]) / d) if d > 0.2 else q)
        W = lambda i, o: (path[i][0] + off[i][0] * o, path[i][1] + off[i][1] * o)
        for i in range(N):
            j = (i + 1) % n; m = max(1, round(math.hypot(path[j][0] - path[i][0], path[j][1] - path[i][1]) / long))
            for (o0, y0), (o1, y1) in zip(prof, prof[1:]):
                a0, b0, a1, b1 = W(i, o0), W(j, o0), W(i, o1), W(j, o1); out = (nor[i][0] * (y1 - y0), nor[i][1] * (y1 - y0), o0 - o1)
                L = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                for e in range(m):
                    s, t = e / m, (e + 1) / m; self.face(part, [(*L(a0, b0, s), y0), (*L(a0, b0, t), y0), (*L(a1, b1, t), y1), (*L(a1, b1, s), y1)], col, out)
        if not closed:                                                                                               # (its two ends)
            for i, e in ((0, -1), (n - 1, 1)):
                d = (path[1][0] - path[0][0], path[1][1] - path[0][1]) if i == 0 else (path[-1][0] - path[-2][0], path[-1][1] - path[-2][1])
                Q = [(*W(i, o), y) for o, y in prof]
                for t in range(1, len(Q) - 1): self.face(part, [Q[0], Q[t], Q[t + 1]], col, (d[0] * e, d[1] * e, 0))

    def entablature(self, path, y0, y1, col=WHITE, p=0.55, closed=True, blocks=True, part='plaster', frieze=None):
        """Architrave, frieze and cornice over columns or along a wall's top, y0 to y1; p how far the cornice stands out."""
        h = y1 - y0; Y = lambda f: y0 + h * f
        self.mould(path, [(0, y0), (0.0, Y(0.13)), (0.03, Y(0.13)), (0.03, Y(0.27)), (0.07, Y(0.3)), (0.0, Y(0.33)), (0.0, Y(0.62)), (0.08, Y(0.65))], frieze or col, closed, part)
        self.mould(path, [(0.08, Y(0.65)), (0.12, Y(0.74)), (p * 0.8, Y(0.78)), (p * 0.82, Y(0.88)), (p, Y(0.96)), (p, y1), (0, y1 + p * 0.12)], col, closed, part)
        if blocks: self.blocks(path, Y(0.68), h * 0.09, h * 0.12, h * 0.16, p * 0.62, col, closed, part)

    def blocks(self, path, y, h, w, gap, p, col, closed=True, part='plaster'):
        """The small blocks in a row under a cornice."""
        n = len(path); self = self.small()
        for i in range(n if closed else n - 1):
            a, b = path[i], path[(i + 1) % n]; l = math.hypot(b[0] - a[0], b[1] - a[1])
            if l < 0.6: continue
            d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); o = (-d[1], d[0]); m = max(1, int(l / (w + gap)))
            for e in range(m):
                s = l * (e + 0.5) / m - w / 2; q = lambda s, k: (a[0] + d[0] * s + o[0] * k, a[1] + d[1] * s + o[1] * k)
                self.face(part, [(*q(s, p), y), (*q(s + w, p), y), (*q(s + w, p), y + h), (*q(s, p), y + h)], col, (o[0], o[1], 0))
                self.face(part, [(*q(s, 0), y), (*q(s + w, 0), y), (*q(s + w, p), y), (*q(s, p), y)], dim(col, 0.9), (0, 0, -1))
                for x, g in ((s, -1), (s + w, 1)): self.face(part, [(*q(x, 0), y), (*q(x, p), y), (*q(x, p), y + h), (*q(x, 0), y + h)], col, (d[0] * g, d[1] * g, 0))

    def gable(self, u0, u1, v, y0, y1, col=WHITE, p=0.55, t=0.55, back=1.2, part='plaster', field=None, blocks=True, roof=None):
        """A temple's gable looking to +v: its field at v, from u0 to u1 at y0 up to y1 in the middle, and its two sloping cornices, p before the field."""
        m = (u0 + u1) / 2; self.face(part, [(u0, v, y0), (u1, v, y0), (m, v, y1)], field or dim(col, 0.97), (0, 1, 0))
        for s, e in ((-1, u0), (1, u1)):
            l = math.hypot(e - m, y1 - y0); up = (s * (y1 - y0) / l, 0, abs(e - m) / l); q = lambda f, h, o: (m + (e - m) * f + up[0] * h, v + o, y1 + (y0 - y1) * f + up[2] * h)
            K = [(0, 0.0, -0.36 * t), (0, 0.18 * p, -0.36 * t), (0, 0.24 * p, -0.05 * t), (0, 0.85 * p, 0.05 * t), (0, 0.88 * p, 0.5 * t), (0, p, 0.75 * t), (0, p, t), (0, -back, t)]
            n = 4
            for i in range(n):
                f0, f1 = -0.0 if i == 0 else i / n, (i + 1) / n + (p * 0.9 / l if i == n - 1 else 0)
                for (_, o0, h0), (_, o1, h1) in zip(K, K[1:]):
                    out = (up[0] * (o0 - o1) * -1, (h1 - h0), up[2] * (o0 - o1) * -1) if h1 > h0 + 1e-6 else ((-up[0], 0, -up[2]) if o1 > o0 else (up[0], 0, up[2]))
                    if h1 > h0 + 1e-6: out = (-up[0] * (o1 - o0), h1 - h0, -up[2] * (o1 - o0))
                    self.face(part, [q(f0, h0, o0), q(f1, h0, o0), q(f1, h1, o1), q(f0, h1, o1)], col if roof is None or h0 < t * 0.99 else roof, out)
            f = 1 + p * 0.9 / l; E = [q(f, h, o) for _, o, h in K[:-1]]
            for i in range(1, len(E) - 1): self.face(part, [E[0], E[i], E[i + 1]], col, (s, 0, 0))
            if blocks:
                c = max(3, round(l / 0.75)); w = 0.2 * t / 0.55; F = self.small()
                for i in range(c):
                    f = (i + 0.6) / c; g = w / l
                    F.face(part, [q(f - g, -0.24 * t, 0.66 * p), q(f + g, -0.24 * t, 0.66 * p), q(f + g, 0.0, 0.66 * p), q(f - g, 0.0, 0.66 * p)], col, (0, 1, 0))
                    F.face(part, [q(f - g, -0.24 * t, 0.05), q(f + g, -0.24 * t, 0.05), q(f + g, -0.24 * t, 0.66 * p), q(f - g, -0.24 * t, 0.66 * p)], dim(col, 0.9), (-up[0], 0, -up[2]))

    def dome(self, u, v, y0, r, h, col, n=24, rings=7, part='plaster', ribs=0, rib=None, top=0.0):
        """A dome r wide and h high over y0, `top` its radius where a lantern stands on it; ribs: raised seams."""
        a1 = math.acos(top / r) if top else math.pi / 2; prof = [(r * math.cos(a1 * i / rings), y0 + h * math.sin(a1 * i / rings) / math.sin(a1)) for i in range(rings + 1)]
        self.lathe(part, u, v, prof, col, n, cap=bool(top))
        for i in range(ribs):
            a = 2 * math.pi * i / ribs; self.tube(part, [(u + (q + 0.02) * math.cos(a), v + (q + 0.02) * math.sin(a), y) for q, y in prof if q > 0.05 * r], 0.05 * r ** 0.5, rib or dim(col, 1.08), 4)

    def cross(self, u, v, y, h, col=GOLD, ball=0.0, part='paint', w=None):
        """A cross with a ball under it, its arms along u."""
        w = w or h * 0.055
        if ball: self.lathe(part, u, v, [(0.02, y), (ball * 0.72, y + ball * 0.3), (ball, y + ball), (ball * 0.72, y + ball * 1.7), (w, y + ball * 2)], col, 10); y += ball * 1.9
        self.box(part, u - w, u + w, v - w, v + w, y, y + h, col, ''); self.box(part, u - h * 0.3, u + h * 0.3, v - w, v + w, y + h * 0.62, y + h * 0.62 + 2 * w, col, '')

    def figure(self, u, v, y, h, col, turn=0.0, seed=0, part='plaster', holds=0.0):
        """A robed figure seen from the ground: robe, shoulders, a bent arm, the head; `holds`: a staff or a cross that long beside it."""
        a = math.radians(turn); ca, sa = math.cos(a), math.sin(a); q = lambda x, o, t: (u + ca * x - sa * o, v + sa * x + ca * o, y + h * t); n = 8
        R = [(0.0, 0.17, 0.15, 0), (0.12, 0.15, 0.14, 0), (0.42, 0.125, 0.115, 0.01), (0.6, 0.12, 0.1, 0), (0.76, 0.15, 0.095, 0), (0.82, 0.12, 0.08, 0), (0.85, 0.045, 0.045, 0.01), (0.88, 0.055, 0.06, 0.015), (0.94, 0.065, 0.075, 0.015), (0.99, 0.045, 0.05, 0.01), (1.0, 0.0, 0.0, 0.01)]
        for i, ((t0, w0, d0, s0), (t1, w1, d1, s1)) in enumerate(zip(R, R[1:])):
            for j in range(n):
                f0, f1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n; fold = (1.0 + 0.09 * math.sin(5 * f0 + seed)) if t0 < 0.7 else 1.0; fold1 = (1.0 + 0.09 * math.sin(5 * f1 + seed)) if t0 < 0.7 else 1.0
                p = [q(h * w0 * math.cos(f0) * fold, h * (d0 * math.sin(f0) * fold + s0), t0), q(h * w0 * math.cos(f1) * fold1, h * (d0 * math.sin(f1) * fold1 + s0), t0), q(h * w1 * math.cos(f1) * fold1, h * (d1 * math.sin(f1) * fold1 + s1), t1), q(h * w1 * math.cos(f0) * fold, h * (d1 * math.sin(f0) * fold + s1), t1)]
                m = (f0 + f1) / 2; out = (ca * math.cos(m) - sa * math.sin(m), sa * math.cos(m) + ca * math.sin(m), 0.25 if t0 > 0.7 else 0.05)
                self.face(part, p if w1 > 0 else p[:3], dim(col, 0.88 + 0.12 * (j % 2)), out)
        s = 1 if seed % 2 else -1
        self.bar(part, q(s * h * 0.13, 0, 0.77), q(s * h * 0.17, h * 0.06, 0.6), h * 0.055, h * 0.06, col); self.bar(part, q(s * h * 0.17, h * 0.05, 0.61), q(s * h * 0.05, h * 0.16, 0.66), h * 0.05, h * 0.05, col)
        if holds: self.bar(part, q(s * h * 0.2, h * 0.13, 0.05), q(s * h * 0.2, h * 0.13, 0.05 + holds), h * 0.022, h * 0.022, col); self.bar(part, q(s * h * 0.2 - h * 0.09, h * 0.13, holds * 0.86), q(s * h * 0.2 + h * 0.09, h * 0.13, holds * 0.86), h * 0.022, h * 0.022, col)


# ---------------------------------------------------------------- granite: walls that hold a terrace, flights of steps
def granite_wall(S, k, pts, top, col=RED_GRANITE, foot=None, part='ashlar', t=0.5, coping=0.28, over=0.08, inner=None, solid=True, deep=0.6, cc=None, low=None, behind=True):
    """A wall of cut stone along points (x, z), outside to the left of the way it goes seen from above with z down (as Turn.mould): its face from the ground
    up to `top` (a height, or one a point), a coping `t` wide on it; its back goes down into the ground behind it, or to `inner`, the
    floor laid there, whichever is lower (`behind=False`: nobody ever gets to see it, a floor lies against its top); without one its top hung in the air, seen from there."""
    T = top if isinstance(top, (list, tuple)) else [top] * len(pts); foot = foot or (lambda x, z: M.ground(x, z)); cc = cc or dim(col, 1.08)
    for (a, ta), (b, tb) in zip(zip(pts, T), zip(pts[1:], T[1:])):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); o = (-d[1], d[0]); n = max(1, round(L / 4.0)); A = S.uv(a)
        q = lambda s, w, y: (A[0] + d[0] * s + o[0] * w, A[1] + d[1] * s + o[1] * w, y); tp = lambda s: ta + (tb - ta) * s / L
        gy = lambda s: foot(a[0] + d[0] * s + o[0] * 0.8, a[1] + d[1] * s + o[1] * 0.8)
        for i in range(n):
            s0, s1 = L * i / n, L * (i + 1) / n; g0, g1 = gy(s0) - deep, gy(s1) - deep; h0, h1 = tp(s0) - coping, tp(s1) - coping
            m0, m1 = min(h0, gy(s0) + 0.7), min(h1, gy(s1) + 0.7); tone = 1.0 + 0.018 * math.sin(i * 2.1 + a[0])
            k.face(part, [q(s0, 0, g0), q(s1, 0, g1), q(s1, 0, m1), q(s0, 0, m0)], dim(col, 0.82 * tone), (*o, 0)); k.face(part, [q(s0, 0, m0), q(s1, 0, m1), q(s1, 0, h1), q(s0, 0, h0)], dim(col, tone), (*o, 0))
            for w, sg in ((over, 1), (-t - over, -1)): k.face('stone', [q(s0, w, h0), q(s1, w, h1), q(s1, w, h1 + coping), q(s0, w, h0 + coping)], cc, (o[0] * sg, o[1] * sg, 0))
            k.face('stone', [q(s0, over, h0 + coping), q(s1, over, h1 + coping), q(s1, -t - over, h1 + coping), q(s0, -t - over, h0 + coping)], cc, (0, 0, 1)); k.face('stone', [q(s0, 0, h0), q(s1, 0, h1), q(s1, over, h1), q(s0, over, h0)], dim(cc, 0.8), (0, 0, -1))
            b0, b1 = (min(M.ground(a[0] + d[0] * s - o[0] * (t + e), a[1] + d[1] * s - o[1] * (t + e)) for e in (0.05, 0.8)) - 0.3 for s in (s0, s1))
            if inner is not None: b0, b1 = min(b0, inner - 0.2), min(b1, inner - 0.2)
            if behind and (b0 < h0 or b1 < h1): k.face(part, [q(s0, -t, min(b0, h0)), q(s1, -t, min(b1, h1)), q(s1, -t, h1), q(s0, -t, h0)], dim(col, 0.94), (-o[0], -o[1], 0)); k.face('stone', [q(s0, -t, h0), q(s1, -t, h1), q(s1, -t - over, h1), q(s0, -t - over, h0)], dim(cc, 0.8), (0, 0, -1))
        for s, sg in ((0, -1), (L, 1)): k.face('stone', [q(s, over, tp(s) - coping), q(s, -t - over, tp(s) - coping), q(s, -t - over, tp(s)), q(s, over, tp(s))], cc, (d[0] * sg, d[1] * sg, 0))
        for s, sg, end in ((0, -1, a is pts[0]), (L, 1, b is pts[-1])):              # (where it ends one looks at its end: closed down into the ground, or its coping hung there by itself)
            if not end or tuple(pts[0]) == tuple(pts[-1]): continue
            g = min(gy(s), *(M.ground(a[0] + d[0] * (s + sg * e) - o[0] * w, a[1] + d[1] * (s + sg * e) - o[1] * w) for e in (0, 0.6) for w in (0, t))) - deep
            if g < tp(s) - coping: k.face(part, [q(s, 0, g), q(s, -t, g), q(s, -t, tp(s) - coping), q(s, 0, tp(s) - coping)], dim(col, 0.94), (d[0] * sg, d[1] * sg, 0))
        if solid: S.wall((a[0] - o[0] * t / 2, a[1] - o[1] * t / 2), (b[0] - o[0] * t / 2, b[1] - o[1] * t / 2), top=max(ta, tb), low=low, half=t / 2)


def steps(S, k, a, b, run, y0, y1, col=RED_GRANITE, rise=0.165, part='stone', drive=True, nose=0.03, crest=1.4):
    """A flight of steps: its top edge from a to b (x, z) at y1, going down `run` metres to the left of that way (as granite_wall's outside) to y0."""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); o = (-d[1], d[0]); A = S.uv(a); n = max(1, round((y1 - y0) / rise)); first = len(k.f); h, w = (y1 - y0) / n, run / n; m = max(1, round(L / 3.2))
    q = lambda s, e, y: (A[0] + d[0] * s + o[0] * e, A[1] + d[1] * s + o[1] * e, y)
    for i in range(n):
        yt = y1 - h * i; e0, e1 = w * i, w * (i + 1)
        for j in range(m):
            off = 0.35 * ((i * 5) % 7) / 7 * (L / m); s0, s1 = max(0, L * j / m - (off if j else 0)), L if j == m - 1 else L * (j + 1) / m - off; c = dim(col, 0.94 + 0.12 * (((i * 7 + j * 13) % 11) / 11))
            k.face(part, [q(s0, e0, yt), q(s1, e0, yt), q(s1, e1 + nose, yt), q(s0, e1 + nose, yt)], c, (0, 0, 1)); k.face(part, [q(s0, e1, yt - h), q(s1, e1, yt - h), q(s1, e1, yt), q(s0, e1, yt)], dim(c, 0.9), (*o, 0))
    for g in k.f[first:]: g.lift = 0.22                                          # (or every riser stands in the dark of its own corner)
    if drive:                                                                    # (its slope and `crest` metres of the floor above, which its caller leaves out of its own)
        p = lambda s, e: (a[0] + d[0] * s + o[0] * e, a[1] + d[1] * s + o[1] * e)
        S.slab([p(0, -crest), p(L, -crest), p(L, run + 0.4), p(0, run + 0.4)], [(*p(0, 0), y1), (*p(L, 0), y1), (*p(0, run), y0)], y1)


def paved(S, k, poly, y, col, part='slabs', cell=6.0, drive=True):
    """A floor of stone over a polygon (x, z) at height y, in squares so its shade can vary; it is driven on."""
    from shapely.geometry import Polygon, box as sbox
    P = Polygon(poly); x0, z0, x1, z1 = P.bounds; nx, nz = max(1, round((x1 - x0) / cell)), max(1, round((z1 - z0) / cell))
    for i in range(nx):
        for j in range(nz):
            g = P.intersection(sbox(x0 + (x1 - x0) * i / nx, z0 + (z1 - z0) * j / nz, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * (j + 1) / nz))
            for u in getattr(g, 'geoms', [g]):
                if u.is_empty or u.geom_type != 'Polygon' or u.area < 0.02: continue
                c = [S.uv(p) for p in list(u.exterior.coords)[:-1]]; tone = dim(col, 0.985 + 0.03 * (((i * 7 + j * 5) % 9) / 9))
                if len(c) <= 4: k.face(part, [(*p, y) for p in c], tone, (0, 0, 1))
                else:
                    for t in range(1, len(c) - 1): k.face(part, [(*c[0], y), (*c[t], y), (*c[t + 1], y)], tone, (0, 0, 1))
    if drive: S.slab(poly, y)


def rail_posts(S, k, a, b, y, h=0.95, every=2.6, col=RED_GRANITE, w=0.42, iron=IRON, part='stone'):
    """Granite posts on a wall's top with two iron rails between them, a to b (x, z)."""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / every)); A, B = S.uv(a), S.uv(b); g = lambda t: (A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t)
    for i in range(n + 1):
        u, v = g(i / n); k.box(part, u - w / 2, u + w / 2, v - w / 2, v + w / 2, y, y + h, dim(col, 0.95 + 0.08 * (i % 3) / 2))
    for f in (0.45, 0.85): k.bar('metal', (*g(0), y + h * f), (*g(1), y + h * f), 0.045, 0.045, iron)
