"""The homes east of Tartu (Ringraja, Ratsu, Kaariku, Vankri and Hobunurme tee; 2 Jan 2027, Martin: "main focus on the ringraja tee and hobunurme tee where the street pics are
from ... use /kaardista skill"): some 180 houses, each in its own shape, and hardly two alike. So a house here is a few lines of figures, not a program.

    S = Site('ringraja1', (8735, 3585), 0.0); E = East(S)
    E.home(1289, 8748, 3626, wall=0xe9eae2, roof=(0x8a5a4e, 'tile'), W={0: 'w1.8-2.3@.2-1.6', 1: 'w1.6-3.2@1.6-2.5/3x1 d9.8-10.8 t17.3-20'}, chim=[(8747, 3625)])
    E.save()

Shape, heights, the roof's planes and every wall's own top line are the Land Board's 3D house (the map's, public/data/sec); the map's own house is hidden and this one stands exactly
where it stood, so a car meets what it met. What the walls hold (W: by the wall's number in walls.py, metres from its left end seen from outside, then metres over the ground) was
read by eye off the Land Board's slanted air photos, straightened (tools/tartu/slant), where Martin's street pictures do not show it nearer.

  w window  d door  D glass door  g garage door (sections)  b boarded door  t glazing down to the terrace  v louvre  h heat pump  z a strip in another stuff: z0-4@2.6-9/7a5c48:upright
  /2x1 how many panes across and up
"""
import json
import math
import os
import re
import sys

import numpy as np
import shapely
from shapely.geometry import LineString, MultiPoint, Point, Polygon

from tartu import Kit, Leaf, M, Site, Turn, dim, mixed              # noqa: F401
import parts

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import walls as W_                                                  # noqa: E402

parts.hold(0.3)
GUT = 0x55565a
ONE = re.compile(r'([a-zA-Z])(-?[\d.]+)-([\d.]+)(?:@(-?[\d.]+)-([\d.]+))?(?:/(\S+))?')
DEF = dict(w=(0.9, 2.2), d=(0.05, 2.15), D=(0.05, 2.2), g=(0.0, 2.3), b=(0.0, 2.3), t=(0.08, 2.25), v=(0, 0), h=(0.25, 1.0), z=(0, 20))
G = lambda x, z: float(M.ground(x, z))
_sq = {}
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
ROADS = []


def calm(c, t):
    """A colour drawn towards its own grey: under the evening's pink light a brown roof or a black-brown board comes out wine red."""
    r, g, b = c >> 16, c >> 8 & 255, c & 255; m = .3 * r + .59 * g + .11 * b
    return sum(int(v + (m - v) * t) << n for v, n in ((r, 16), (g, 8), (b, 0)))


_st = []


def streets():
    if not _st:
        import json
        V = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'data', 'vectors.json')))
        for r in V['roads']:
            p = np.asarray(r['pts'], float).reshape(-1, 2)
            if len(p) > 1 and p[:, 0].max() > 7300 and 2300 < p[:, 1].mean() < 5000: _st.append((LineString(p), r['w'] / 2))
    return _st


def found(base, x, z, r=14):
    """The house of the map with this foot (cm) whose middle is nearest to x, z: its square, its run of corners."""
    best = None
    for k in {(int((x + a - M.G) // M.S), int((z + b - M.G) // M.S)) for a in (-r, r) for b in (-r, r)}:
        s = _sq.get(k) or _sq.setdefault(k, W_.load(k))
        for a, e in W_.houses(s):
            if s['B'][a] != base: continue
            m = s['P'][a:e].mean(0); d = math.hypot(m[0] - x, m[2] - z)
            if d < r and (best is None or d < best[0]): best = (d, s, a, e)
    assert best, f'no house {base} at {x}, {z}'
    return best[1:]


class Roof:
    """The planes of a house's roof, each grown past the walls: out and down at the eaves, out along the slope at a gable, nothing where two meet."""

    def __init__(self, P, N, K, eaves, verge, lift, made=None):
        self.P = made or [p for p in M.planes(P, N, K) if p[2].area > 0.6]; self.lift = lift; self.out = []
        self.Y = lambda p, x, z: (p[1] - p[0][0] * x - p[0][2] * z) / p[0][1]
        for i, p in enumerate(self.P):
            c = list(shapely.geometry.polygon.orient(p[2], 1.0).exterior.coords)[:-1]; n = len(c); E = []
            for j in range(n):
                a, b = c[j], c[(j + 1) % n]; l = math.dist(a, b); o = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                E.append([a, b, l, o, *self.kind(i, p, a, b, l, o, m, eaves, verge)])
            ring = []
            for j in range(n):
                a0, b0, l0, o0, d0, _ = E[j - 1]; a1, b1, l1, o1, d1, _ = E[j]
                p0, p1 = (a1[0] + o0[0] * d0, a1[1] + o0[1] * d0), (a1[0] + o1[0] * d1, a1[1] + o1[1] * d1)
                u0, u1 = ((b0[0] - a0[0]) / l0, (b0[1] - a0[1]) / l0), ((b1[0] - a1[0]) / l1, (b1[1] - a1[1]) / l1); w = u0[0] * u1[1] - u0[1] * u1[0]
                if abs(w) < 0.25: ring.append([p0, p1]); continue
                e = ((p1[0] - p0[0]) * u1[1] - (p1[1] - p0[1]) * u1[0]) / w; q = (p0[0] + u0[0] * e, p0[1] + u0[1] * e)
                ring.append([q, q] if math.dist(q, a1) < 1.6 else [p0, p1])
            self.out.append((E, ring))

    def kind(self, i, p, a, b, l, o, m, eaves, verge):
        """How far an edge goes out, and what it is: 'ridge' (the neighbour falls away), 'join', 'wall' (a higher part stands there), 'eaves', 'verge', 'flat'."""
        L = LineString([a, b]); y = self.Y(p, *m)
        for j, q in enumerate(self.P):
            if j == i: continue
            I = L.intersection(q[2].buffer(0.12))
            if not I.is_empty and I.length > 0.5 * l:
                t = I.interpolate(0.5, normalized=True)
                if abs(self.Y(q, t.x, t.y) - self.Y(p, t.x, t.y)) < 0.25:
                    r = q[2].representative_point(); return 0.0, 'ridge' if self.Y(p, r.x, r.y) - self.Y(q, r.x, r.y) > 0.05 else 'join'
        t = Point(m[0] + o[0] * 0.3, m[1] + o[1] * 0.3)
        if any(q[2].contains(t) and self.Y(q, t.x, t.y) > y + 0.1 for j, q in enumerate(self.P) if j != i): return 0.0, 'wall'
        if p[0][1] > 0.985: return 0.08, 'flat'
        ya, yb = self.Y(p, *a), self.Y(p, *b)
        return (eaves, 'eaves') if abs(ya - yb) < 0.15 * l and p[0][0] * o[0] + p[0][2] * o[1] > 0.02 else (verge, 'verge')

    def at(self, x, z):
        """The roof's height over a point, and its plane."""
        q = [(self.Y(p, x, z), p) for p in self.P if p[2].buffer(0.05).contains(Point(x, z))]
        return max(q, key=lambda v: v[0]) if q else (None, None)

    def near(self, x, z):
        """The spot itself if there is roof over it, else the nearest one within 7 m that has."""
        for r in range(0, 15):
            for a in range(0, 360, 30):
                u, v = x + r * .5 * math.cos(math.radians(a)), z + r * .5 * math.sin(math.radians(a))
                if self.at(u, v)[1] is not None: return u, v
        return x, z


def shaped(rects):
    """A house the survey does not have, or not yet with its roof: blocks (x, z, deg, l, w, wall, rise, kind) set into one another, kind 'gable' (ridge along l), 'hip', 'mono' (high on the left
    of deg) or 'flat'. -> walls as walls_of() gives them, roof planes, upright faces over a lower roof, its walls' foot"""
    B = []
    for x, z, deg, l, w, h, rise, kind in rects:
        t = math.radians(deg); d, n = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t)); g = G(x, z); q = lambda a, b, x=x, z=z, d=d, n=n: (x + d[0] * a + n[0] * b, z + d[1] * a + n[1] * b)
        c = [q(-l / 2, -w / 2), q(l / 2, -w / 2), q(l / 2, w / 2), q(-l / 2, w / 2)]; F = []                                       # planes as (gx, gz, e): y = gx x + gz z + e
        def side(o, r, e0, x=x, z=z, top=g + h): s = rise / e0; F.append((-s * o[0], -s * o[1], top + s * r + s * (o[0] * x + o[1] * z)))   # (rises inwards from its eaves, r off the middle, by `rise` over e0)
        if kind == 'flat': F.append((0, 0, g + h))
        elif kind == 'mono': side(n, w / 2, w)
        else:
            side(n, w / 2, w / 2); side((-n[0], -n[1]), w / 2, w / 2)
            if kind == 'hip': side(d, l / 2, w / 2); side((-d[0], -d[1]), l / 2, w / 2)
        B.append((Polygon(c), F, c))
    half = lambda a, b: (lambda A, C, D: Polygon([q for q in _half(A, C, D)]))(a[0] - b[0], a[1] - b[1], a[2] - b[2])              # where plane a lies under plane b
    cell = []
    for p, F, c in B:
        L = []
        for i, f in enumerate(F):
            u = p
            for j, e in enumerate(F):
                if j != i and u.area > 0: u = u.intersection(half(f, e))
            L.append((f, u))
        cell.append(L)
    out = []
    for i, L in enumerate(cell):
        for f, u in L:
            for j, Q in enumerate(cell):
                if j == i: continue
                for e, v in Q:
                    o = u.intersection(v)
                    if o.area > 1e-3: u = u.difference(o.intersection(half(f, e)) if abs(f[0] - e[0]) + abs(f[1] - e[1]) > 1e-6 else o if (f[2], -i) < (e[2], -j) else Polygon())
            for g in getattr(u, 'geoms', [u]):
                g = g.buffer(-.01).buffer(.01, join_style=2).simplify(.02)
                for g in getattr(g, 'geoms', [g]):
                    if g.area > .15: m = math.sqrt(f[0] ** 2 + f[1] ** 2 + 1); out.append(((-f[0] / m, 1 / m, -f[1] / m), f[2] / m, g))
    Y = lambda p, x, z: (p[1] - p[0][0] * x - p[0][2] * z) / p[0][1]; top = lambda x, z: max((Y(p, x, z) for p in out if p[2].buffer(.06).contains(Point(x, z))), default=None)
    U = shapely.unary_union([b[0].buffer(.005, join_style=2) for b in B]).simplify(.02); ring = list(shapely.geometry.polygon.orient(U, -1.0).exterior.coords); foot = min(G(*q) for q in ring); ws = []
    def line(a, b, s0=0.0):
        l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); n = (-d[1], d[0]); I = []
        for q in np.linspace(0.02, l - .02, max(3, int(l / .1))): I.append((q, top(a[0] + d[0] * q - n[0] * .03, a[1] + d[1] * q - n[1] * .03)))
        I = [v for v in I if v[1] is not None]; I = list(LineString(I).simplify(.03).coords); I[0], I[-1] = (0.0, I[0][1]), (l, I[-1][1]); return l, d, n, I
    for a, b in zip(ring, ring[1:]):
        if math.dist(a, b) < .25: continue
        l, d, n, I = line(a, b); ws.append(dict(x=a[0], z=a[1], ux=d[0], uz=d[1], nx=n[0], nz=n[1], L=l, foot=foot, pts=I, j=len(ws)))
    rest = []
    for i, (p, F, c) in enumerate(B):                                                                                             # (a higher block's wall over a lower one's roof)
        for a, b in zip(c, c[1:] + c[:1]):
            l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); o = (d[1], -d[0]); n = max(1, round(l / .4)); H = lambda e: top(a[0] + d[0] * e - o[0] * .05, a[1] + d[1] * e - o[1] * .05)
            E_ = lambda e: top(a[0] + d[0] * e + o[0] * .05, a[1] + d[1] * e + o[1] * .05); at = lambda e: (a[0] + d[0] * e, a[1] + d[1] * e)
            for m in range(n):
                e0, e1 = l * m / n + .01, l * (m + 1) / n - .01; v = (H(e0), H(e1), E_(e0), E_(e1))
                if None in v or min(v[0] - v[2], v[1] - v[3]) < .12 or not any(q[0].buffer(-.1).contains(Point(a[0] + d[0] * (e0 + e1) / 2 + o[0] * .2, a[1] + d[1] * (e0 + e1) / 2 + o[1] * .2)) for j, q in enumerate(B) if j != i): continue
                e0 -= .01; e1 += .01; rest.append(([(*at(e0), v[2]), (*at(e1), v[3]), (*at(e1), v[1]), (*at(e0), v[0])], o))
    return ws, out, rest, foot


def _half(A, C, D, r=1e4):
    """The half plane A x + C z + D < 0 as a big square."""
    m = math.hypot(A, C)
    if m < 1e-9: return [(-r, -r), (3 * r, -r), (3 * r, 3 * r), (-r, 3 * r)] if D < 0 else [(0, 0), (1e-9, 0), (0, 1e-9)]
    n = (A / m, C / m); f = (7000.0, 3500.0); e = (n[0] * f[0] + n[1] * f[1]) + D / m; p = (f[0] - n[0] * e, f[1] - n[1] * e); t = (-n[1], n[0])
    return [(p[0] + t[0] * r, p[1] + t[1] * r), (p[0] - t[0] * r, p[1] - t[1] * r), (p[0] - t[0] * r - n[0] * r, p[1] - t[1] * r - n[1] * r), (p[0] + t[0] * r - n[0] * r, p[1] + t[1] * r - n[1] * r)]


class East:
    def __init__(self, S): self.S, self.k, self.f = S, Kit(S.y0), Kit(S.y0); self.n = 0; self.said = []; self.laid = []
    def save(self, **o): self.S.save(dict(main=self.k, fine=self.f)); print(self.S.name, self.n, 'homes', *self.said, sep='\n  ')

    def home(self, base, x, z, wall=0xe8e4da, part='plaster', roof=(0x5a5657, 'tile'), W=None, frame=0xf1efea, sill=0xc2beb6, plinth=(0.3, 0xa8a49c), eaves=0.45, verge=0.3, fascia=None,
             door=0x5d4a40, garage=0xd9d8d4, chim=(), solar=(), gable=None, lit=0.1, pipes=True, case=None, gut=GUT, trim=None, yard=True, up=0, made=None, on=()):
        """gable: (colour, part, metres over the ground) what the walls are of from there up; chim: (x, z[, over the roof, colour, w]); solar: (x, z, across, up) a field of panels on the roof there;
        case: (width, colour) boards round the windows; trim: the corner boards' colour; up: metres the survey has the house too low;
        made: its blocks as shaped() takes them, where the survey is older than the house (base 0: it has none there at all); on: what opens where, (x, z, letter, width[, y0, y1, /...]) set into the nearest wall."""
        part = 'render' if part == 'plaster' else part; wall = calm(wall, .3) if part in ('boards', 'upright') and wall >> 8 & 255 < 0x78 else wall; roof = (calm(roof[0], .5 if roof[1] == 'tile' else .2), *roof[1:])
        S, k, f = self.S, self.k, self.f
        if base: s, a, e = found(base, x, z)
        if up: s = {**s, 'P': s['P'].copy()}; q = s['P'][a:e]; q[q[:, 1] > q[:, 1].min() + 1.2, 1] += up
        rest = []; planes = None
        if made:
            ws, planes, rest, foot = shaped(made); P = N = K = used = (); on = list(on)
            if base:                                                                                                              # (W is by the survey's walls: each opening goes where it was)
                for j, t in (W or {}).items():
                    q = W_.walls_of(s, a, e)[0][j]
                    for o in t.split():
                        m = re.match(r'([a-z])([\d.]+)-([\d.]+)(?:@([\d.]+)-([\d.]+))?(?:/(.+))?$', o); c = (float(m[2]) + float(m[3])) / 2
                        on.append((q['x'] + q['ux'] * c, q['z'] + q['uz'] * c, m[1], float(m[3]) - float(m[2]), *([float(m[4]), float(m[5])] if m[4] else []), *([m[6]] if m[6] else [])))
                W = {}
            W = self.onto(ws, W or {}, on)
            for q in made: S.solid(*q[:3], q[3] / 2, q[4] / 2, G(q[0], q[1]) + q[5])
        else: ws, used = W_.walls_of(s, a, e); P = s['P'][a:e].reshape(-1, 3, 3); N, K = s['N'][a:e][::3], s['K'][a:e][::3]
        if base: S.house(base, x, z, wall, hide=True)
        self.n += 1; W = self.guess(ws, W or {}, base or int(x)); U = S.uv; seed = base * 7 + int(x)
        for j in W: assert j < len(ws), f'{base} at {x}, {z}: no wall {j}'
        gs = [G(w['x'] + w['ux'] * w['L'] * t + w['nx'] * .5, w['z'] + w['uz'] * w['L'] * t + w['nz'] * .5) for w in ws for t in (.1, .5, .9)]; low = min(gs) - 0.5
        for j, w in enumerate(ws):
            A, d, L = (w['x'], w['z']), (w['ux'], w['uz']), w['L']; yg = lambda q, A=A, d=d, w=w: G(A[0] + d[0] * q + w['nx'] * .3, A[1] + d[1] * q + w['nz'] * .3); g = yg(L / 2)
            F = Leaf(k, U(A), U((A[0] + d[0] * L, A[1] + d[1] * L)), [(float(q), float(y)) for q, y in w['pts']], low, wall, part=part.replace('upright', 'boards'), proud=0.0, yg=yg, seed=seed + j, lit=lit, foot=.9); F.kf = f; zs = []
            if gable: zs.append((0, L, g + gable[2], 99, gable[0], gable[1]))
            todo = []
            for m in ONE.finditer(W.get(j, '')):
                t, s0, s1 = m[1], max(0.06, float(m[2])), min(L - 0.06, float(m[3])); y0, y1 = DEF[t] if m[4] is None else (float(m[4]), float(m[5])); y0 += g; y1 += g; o = m[6] or ''
                if t == 'z': c, q = o.split(':'); zs.append((float(m[2]), float(m[3]), y0, y1, int(c, 16), q)); continue
                if t != 'h': y1 = min(y1, F.topat(s0) - 0.12, F.topat(s1) - 0.12)
                if y1 - y0 < 0.25 or s1 - s0 < 0.2: self.said.append(f'{base} wall {j}: no room for {m[0]}'); continue
                todo.append((t, (s0 + s1) / 2, s1 - s0, y0, y1, o))
            for q in zs: F.zone(q[2], q[3], q[4], q[5].replace('upright', 'boards'), q[0], q[1])
            for t, c, w_, y0, y1, o in sorted(todo, key=lambda q: q[1]): self.hole(F, t, c, w_, y0, y1, o, frame, sill, door, garage, case)
            if plinth:
                F.plinth(plinth[0], plinth[1], 0.03)
            n0 = len(k.f); F.done()
            if 'upright' in (part, *[q[5] for q in zs]): self.stand(k.f[n0:])
            if trim is not None:
                for q in (0.0, L): F.box('wood', max(0, q - .11), min(L, q + .11), 0, .03, g + .1, F.topat(q) - .1, trim, 'b')
        for q, n, t, u in zip(P, N, K, used):                           # (what stands on a roof: a dormer's cheeks, the wall over a lower part)
            if t == 1 or u or n[1] < -0.5: continue
            k.face(part.replace('upright', 'boards'), [(*U((p[0], p[2])), p[1]) for p in q], dim(wall, 0.97), (n[0], n[2], n[1]))
        for q, o in rest: k.face(part.replace('upright', 'boards'), [(*U((p[0], p[1])), p[2]) for p in q], dim(wall, 0.97), (o[0], o[1], 0))
        R = Roof(P, N, K, eaves, verge, 0.06, planes); self.cover(R, roof, fascia if fascia is not None else dim(roof[0], 0.82), gut, pipes, x, z)
        for c in chim: self.chimney(R, *c)
        for c in solar: self.solar(R, *c)
        if yard:
            for j, w in enumerate(ws):
                q = [m for m in ONE.finditer(W.get(j, '')) if m[1] in 'tg' and (m[4] is None or float(m[4]) < .5)]
                for t in 'tg':
                    a = [(float(m[2]), float(m[3])) for m in q if m[1] == t]
                    if a and t == 't': self.deck(w, max(.1, min(a)[0] - .6), min(w['L'] - .1, max(a)[1] + .8), 2.8 + .1 * (base % 9), col=(0x9a8470, 0x8d7f72, 0xa8a198)[base % 3], part=('boards', 'boards', 'slabs')[base % 3])
                    elif a: self.drive(w, min(a)[0] - .3, max(a)[1] + .3)
        return R, ws

    @staticmethod
    def onto(ws, W, on):
        """Openings given by where they are on the map, set into the nearest wall; a wall that got one gets plain windows in what it has left."""
        W = dict(W); got = {}
        for x, z, t, w, *o in on:
            d = [abs((x - q['x']) * q['nx'] + (z - q['z']) * q['nz']) + 9 * max(0, -(e := (x - q['x']) * q['ux'] + (z - q['z']) * q['uz']), e - q['L']) for q in ws]; j = int(np.argmin(d)); q = ws[j]
            s = min(q['L'] - w / 2 - .25, max(w / 2 + .25, (x - q['x']) * q['ux'] + (z - q['z']) * q['uz'])); got.setdefault(j, []).append((s - w / 2, s + w / 2, t, o))
        for j, L in got.items():
            T = [f'{t}{a:.2f}-{b:.2f}' + (f'@{o[0]}-{o[1]}' if len(o) > 1 else '') + (f'/{o[-1]}' if len(o) in (1, 3) else '') for a, b, t, o in L]; n = max(1, round(ws[j]['L'] / 4.2))
            for i in range(n):
                c = ws[j]['L'] * (i + .5) / n
                if all(c + .7 < a - .4 or c - .7 > b + .4 for a, b, _, _ in L): T.append(f'w{c - .65:.2f}-{c + .65:.2f}@.9-2.25')
            W[j] = ' '.join(T)
        return W

    @staticmethod
    def guess(ws, W, seed):
        """A wall no photo shows gets windows as such a wall has them: one every five metres, one in a gable. What is left blank on purpose is given as ''."""
        W = dict(W)
        for j, w in enumerate(ws):
            L = w['L']
            if j in W or L < 3.2: continue
            n = max(1, round(L / 5.2)); q = []
            for i in range(n):
                c, b = L * (i + .5) / n, (.55, .8, .65)[(seed + i + j) % 3]; q.append(f'w{c - b:.2f}-{c + b:.2f}@1-2.3')
            top = max(w['pts'], key=lambda p: p[1]); ends = max(w['pts'][0][1], w['pts'][-1][1])
            if top[1] > ends + 1.8 and top[1] - w['foot'] > 5.6: q.append(f'w{top[0] - .55:.2f}-{top[0] + .55:.2f}@3.4-4.6')
            W[j] = ' '.join(q)
        return W

    def drive(self, w, s0, s1, far=22.0, kind='pavers'):
        """Paving from a garage's door straight out to the street, if one lies there."""
        a, b = self.xz(w, s0), self.xz(w, s1); c = self.xz(w, (s0 + s1) / 2); d = (w['nx'], w['nz']); best = 7.0
        for r, h in streets():
            q = LineString([c, (c[0] + d[0] * far, c[1] + d[1] * far)]).intersection(r)
            if not q.is_empty: best = Point(c).distance(q) - h + .3; break
        if best > 2: self.S.ground(kind, a, b, (b[0] + d[0] * best, b[1] + d[1] * best), (a[0] + d[0] * best, a[1] + d[1] * best))

    @staticmethod
    def stand(faces):
        """The boards' picture has them level: set upright."""
        for q in faces:
            if q.part == 'boards' and not q.uv and abs(q.n[1]) < 0.5:
                h = math.hypot(q.n[0], q.n[2]); hx, hz = q.n[2] / h, -q.n[0] / h; q.uv = [(p[1], p[0] * hx + p[2] * hz) for p in q.p]

    def hole(self, F, t, s, w, y0, y1, o, frame, sill, door, garage, case):
        P = tuple(int(v) for v in re.match(r'(\d)x(\d)', o).groups()) if re.match(r'\dx\d', o) else None; kw = dict(case=case[0], cc=case[1], cp=.025) if case else {}
        if t == 'w': F.win(s, w, y0, y1, panes=P or (max(1, round(w / 0.85)), 1), frame=frame, fw=.06, mull=.06, bar=.06, depth=.13, sill=sill, **kw)
        elif t == 't': F.win(s, w, y0, y1, panes=P or (max(1, round(w / 1.1)), 1), frame=frame, fw=.07, mull=.07, bar=.07, depth=.12, sill=None, **kw)
        elif t == 'D': F.door(s, w, y0, y1, leaves=max(1, round(w / 1.0)), kind='glass', frame=frame, depth=.14, **kw)
        elif t == 'd': F.door(s, w, y0, y1, leaves=1 if w < 1.35 else 2, col=int(o, 16) if len(o) == 6 else door, frame=frame, depth=.12, steps=1, sc=0xb4b0a8, **kw)
        elif t == 'b': F.door(s, w, y0, y1, leaves=max(1, round(w / 1.3)), col=int(o, 16) if len(o) == 6 else door, kind='plank', depth=.1, **kw)
        elif t == 'g':
            q = F.cut(s, w, y0, y1, None, 0, .16); c = int(o, 16) if len(o) == 6 else garage; n = max(3, round((y1 - y0) / .5))
            for i in range(n): F.pane(q, q['s0'], q['s1'], y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n - .012, .12, dim(c, .97 + .04 * (i % 2)), 'paint')
            F.pane(q, q['s0'], q['s1'], y0, y1, .13, dim(c, .6), 'paint')
        elif t == 'v':
            for i in range(max(3, round((y1 - y0) / .11))): F.box('metal', s - w / 2, s + w / 2, 0.01, .05, y0 + i * .11, y0 + i * .11 + .07, 0xb9b6ae, '')
        elif t == 'h':
            F.box('metal', s - w / 2, s + w / 2, .18, .5, y0, y1, 0xe4e3de, ''); m = F.k; F.k = F.kf or F.k
            F.box('metal', s - w * .42, s + w * .12, .5, .512, y0 + .1, y1 - .08, 0x4a4a4d, 'b'); F.k = m

    def cover(self, R, roof, fascia, gut, pipes, x, z):
        k, f, U = self.k, self.f, self.S.uv; col, kind = roof; t = .17; done = []
        for (n, d, u), (E, ring) in zip(R.P, R.out):
            Y = lambda q, up=R.lift, p=(n, d, u): R.Y(p, *q) + up; at = lambda q, up=R.lift: (*U(q), Y(q, up)); out = (n[0], n[2], n[1]); flat = n[1] > .985
            part = 'metal' if flat or kind == 'sheet' else {'tile': 'pantiles', 'seam': 'boards', 'felt': 'stone'}[kind]; c = dim(col, .96) if not flat else mixed(col, 0x5c5c60, .5)
            pts = [q for r in ring for q in (r if math.dist(*r) > .01 else r[:1])]; G_ = Polygon(pts); G_ = G_ if G_.is_valid else G_.buffer(0)
            h = math.hypot(n[0], n[2]) or 1; al = (n[2] / h, -n[0] / h)
            for g in getattr(G_, 'geoms', [G_]):
                if g.is_empty or g.geom_type != 'Polygon': continue
                for tri in shapely.constrained_delaunay_triangles(g).geoms:
                    q = list(tri.exterior.coords)[:3]; uv = None
                    if kind == 'seam' and not flat: uv = [((-p[0] * n[0] - p[1] * n[2]) / h / n[1] % 1e6, p[0] * al[0] + p[1] * al[1]) for p in q]; m = [math.floor(min(v[i] for v in uv) / 2.24) * 2.24 for i in (0, 1)]; uv = [(v[0] - m[0], v[1] - m[1]) for v in uv]
                    k.face(part, [at(p) for p in q], c, out, uv=uv)
            m = len(E)
            for j, (a, b, l, o, off, what) in enumerate(E):
                p, q = ring[j][1], ring[(j + 1) % m][0]
                if what in ('eaves', 'verge', 'flat'):
                    top, bot = (R.lift, R.lift - t) if what != 'flat' else (R.lift + .12, R.lift - .2)
                    k.face('wood' if what != 'flat' else 'metal', [at(p, bot), at(q, bot), at(q, top), at(p, top)], fascia, (o[0], o[1], 0)); k.face('wood', [at(a, bot), at(b, bot), at(q, bot), at(p, bot)], dim(fascia, .9), (0, 0, -1))
                    if what == 'eaves' and l > 1.4 and gut is not None:
                        g0, g1 = [(w[0] + o[0] * .06, w[1] + o[1] * .06) for w in (p, q)]; k.tube('metal', [(*U(g0), Y(p) - .07), (*U(g1), Y(q) - .07)], .062, gut, 5)
                        if pipes and l > 3:
                            for e0, w0 in (((a, p), 1),) if l < 9 else (((a, p), 1), ((b, q), -1)):
                                i = .25 * w0; r = ((b[0] - a[0]) / l * i, (b[1] - a[1]) / l * i); e, g = e0; g = (g[0] + r[0] + o[0] * .05, g[1] + r[1] + o[1] * .05); w1 = (e[0] + r[0] + o[0] * .07, e[1] + r[1] + o[1] * .07); y = Y(e0[1]) - .1
                                if any(math.dist(w1, v) < 1.2 for v in done) or not W_ or self.inside(R, w1, y - .6): continue
                                done.append(w1); k.tube('metal', [(*U(g), y), (*U(w1), y - .35), (*U(w1), G(*w1) + .12)], .042, gut, 4)
                elif what == 'ridge' and (a, b) > (b, a) and not flat: k.tube('pantiles' if kind == 'tile' else 'metal', [at(p, R.lift + .01), at(q, R.lift + .01)], .1, dim(col, .92), 5)

    @staticmethod
    def inside(R, q, y): return any(p[2].contains(Point(q)) for p in R.P)

    def chimney(self, R, x, z, up=.9, col=0x8d5f50, w=.6, l=None):
        x, z = R.near(x, z); y, p = R.at(x, z); assert p, f'no roof at {x}, {z}'; h = math.hypot(p[0][0], p[0][2]); T = self.S.turn(self.k, (x, z), math.degrees(math.atan2(-p[0][0], p[0][2])) if h > .05 else 0, self.f); l = l or w
        top = max(self.top(R, x, z) + .35, y + up); part = 'metal' if w < .4 else 'brick' if col in (0x8d5f50, 0xa9654f) else 'plaster'
        if w < .4: T.lathe('metal', 0, 0, [(w / 2, y - .3), (w / 2, top), (w * .75, top), (w * .75, top + .08), (.02, top + .14)], col, 9); return
        T.box(part, -l / 2, l / 2, -w / 2, w / 2, y - .5, top, col, 'bt'); T.box('concrete', -l / 2 - .06, l / 2 + .06, -w / 2 - .06, w / 2 + .06, top, top + .07, 0xa5a099, ''); T.small().box('metal', -l / 4, l / 4, -w / 4, w / 4, top + .07, top + .2, 0x3a3a3d, 'b')

    def top(self, R, x, z): return max([R.Y(p, *c) for p in R.P for c in p[2].exterior.coords if math.dist(c, (x, z)) < 4] or [-99])

    def solar(self, R, x, z, nx, ny, w=1.04, h=1.72):
        x, z = R.near(x, z); y, p = R.at(x, z)
        if p is None: self.said.append(f'solar {x} {z}: no roof'); return
        n = p[0]; q = math.hypot(n[0], n[2]); al = (n[2] / q, -n[0] / q); up = (-n[0] / q * n[1], -n[2] / q * n[1]); U = self.S.uv; Y = lambda c, e: (*U(c), R.Y(p, *c) + R.lift + e)
        at = lambda i, j: (x + al[0] * i + up[0] * j, z + al[1] * i + up[1] * j); W, H = nx * w / 2, ny * h / 2; out = (n[0], n[2], n[1])
        self.k.face('metal', [Y(at(*c), .07) for c in ((-W, -H), (W, -H), (W, H), (-W, H))], 0x8a8d92, out)
        for i in range(nx):
            for j in range(ny): a, b = -W + i * w, -H + j * h; self.k.face('paint', [Y(at(*c), .1) for c in ((a + .02, b + .02), (a + w - .02, b + .02), (a + w - .02, b + h - .02), (a + .02, b + h - .02))], 0x26272c, out)
        for c, d in (((-W, -H), (W, -H)), ((W, -H), (W, H)), ((-W, H), (-W, -H)), ((W, H), (-W, H))): self.k.face('metal', [Y(at(*c), -.02), Y(at(*d), -.02), Y(at(*d), .1), Y(at(*c), .1)], 0x6a6c70, ((c[0] + d[0]) * al[0] + (c[1] + d[1]) * up[0], (c[0] + d[0]) * al[1] + (c[1] + d[1]) * up[1], .1))

    # ---- what stands round a home. `w` a wall as home() hands them back, s0, s1 metres along it, out metres away from it
    def of(self, w): return self.S.turn(self.k, (w['x'], w['z']), math.degrees(math.atan2(w['uz'], w['ux'])), self.f)
    def xz(self, w, s, out=0.0): return w['x'] + w['ux'] * s + w['nx'] * out, w['z'] + w['uz'] * s + w['nz'] * out
    def off(self, x, z, r):
        """A garden thing's own spot, or the nearest one beside it where it stands on no street (nor the walk of one of the estates'), in no house and on no other thing."""
        ROADS[:] = ROADS or [(LineString([q[:2] for q in y['pts']]), y['w'] / 2, 2.6 if (y.get('name') or '').split(' ')[0] in ('Ratsu', 'Kaariku', 'Vankri', 'Hobunurme') else .3)
                             for y in json.load(open(os.path.join(ROOT, 'public/data/vectors.json')))['roads'] if len(y['pts']) > 1 and any(7000 < q[0] < 9400 and 2900 < q[1] < 4900 for q in y['pts'])]
        L = [(l, w + e + r) for l, w, e in ROADS if l.distance(Point(x, z)) < w + e + r + 12]; H = []
        ok = lambda u, v: all(l.distance(Point(u, v)) > d for l, d in L)
        if not L or ok(x, z): self.laid.append((x, z, r)); return x, z
        for k in {(int((x + a - M.G) // M.S), int((z + b - M.G) // M.S)) for a in (-30, 30) for b in (-30, 30)}:
            s = W_.load(k)
            for a, e in W_.houses(s):
                h = MultiPoint(s['P'][a:e][:, [0, 2]]).convex_hull
                if h.distance(Point(x, z)) < 25: H.append(h)
        for d in np.arange(.5, 14, .5):
            for a in range(0, 360, 15):
                u, v = x + d * math.cos(math.radians(a)), z + d * math.sin(math.radians(a)); p = Point(u, v)
                if ok(u, v) and all(h.distance(p) > r + .7 for h in H) and all(math.hypot(u - q[0], v - q[1]) > r + q[2] + .5 for q in self.laid):
                    print(f'  {x:.0f},{z:.0f} stood on a street: {d:.1f} m aside'); self.laid.append((u, v, r)); return u, v
        raise SystemExit(f'nowhere to put the thing at {x}, {z}')

    def put(self, x, z, deg=0.0): return self.S.turn(self.k, (x, z), deg, self.f), G(x, z)

    def canopy(self, w, s0, s1, out, h=2.5, col=0x5a5657, post=0xe9e6df, fall=.3, posts=2, sheet='metal'):
        """A roof on posts before a door or a terrace."""
        T = self.of(w); g = G(*self.xz(w, (s0 + s1) / 2, out / 2)); y = g + h; a, b = (s0 - .15, s1 + .15); t = .12
        T.face(sheet, [(a, 0, y + fall), (b, 0, y + fall), (b, out + .2, y), (a, out + .2, y)], col, (0, fall, out)); T.face('wood', [(a, 0, y + fall - t), (b, 0, y + fall - t), (b, out + .2, y - t), (a, out + .2, y - t)], dim(post, .92), (0, 0, -1))
        T.face('wood', [(a, out + .2, y - t), (b, out + .2, y - t), (b, out + .2, y), (a, out + .2, y)], post, (0, 1, 0))
        for u, o in ((a, -1), (b, 1)): T.face('wood', [(u, 0, y + fall - t), (u, out + .2, y - t), (u, out + .2, y), (u, 0, y + fall)], post, (o, 0, 0))
        for i in range(posts):
            u = s0 + (s1 - s0) * i / max(1, posts - 1); q = self.xz(w, u, out); T.box('wood', u - .06, u + .06, out - .06, out + .06, G(*q) - .2, y, post, 'bt'); self.S.post(*q, .12, y)

    def deck(self, w, s0, s1, out, h=.18, col=0x9a8470, part='boards'):
        """A terrace along a wall: boards or slabs, a low step a car climbs."""
        T = self.of(w); c = [self.xz(w, s, o) for s, o in ((s0, 0), (s1, 0), (s1, out), (s0, out))]; y = max(G(*q) for q in c) + h; lo = min(G(*q) for q in c) - .2
        T.box(part, s0, s1, 0, out, y - .05, y, col, 'b'); T.box('wood' if part == 'boards' else 'concrete', s0 + .04, s1 - .04, 0, out - .04, lo, y - .05, dim(col, .8), 'bt'); self.S.slab(c, y)

    def shed(self, x, z, deg, l, w, h=2.1, col=0x8c7a68, part='upright', roof=0x55524f, rise=.5, door=0xe9e6df, doors=1, mono=False):
        """A garden shed, l along deg; its door in the long side to the right."""
        x, z = self.off(x, z, math.hypot(l, w) / 2); T, g = self.put(x, z, deg); L, B = l / 2, w / 2; y = g + h; n0 = len(self.k.f); p = part.replace('upright', 'boards'); lo = min(G(x + a, z + b) for a in (-B, B) for b in (-B, B)) - .3
        hn, hs = (rise, 0) if mono else (0, 0); rt = 0 if mono else rise
        T.face(p, [(-L, B, lo), (L, B, lo), (L, B, y + hs), (-L, B, y + hs)], col, (0, 1, 0)); T.face(p, [(-L, -B, lo), (L, -B, lo), (L, -B, y + hn), (-L, -B, y + hn)], col, (0, -1, 0))
        for u in (-1, 1): T.face(p, [(u * L, -B, lo), (u * L, B, lo), (u * L, B, y + hs), *([] if mono else [(u * L, 0, y + rt)]), (u * L, -B, y + hn)], dim(col, .96), (u, 0, 0))
        if part == 'upright': self.stand(self.k.f[n0:])
        o = .22; L += .18
        for a, ya, b, yb in ([(-B - o, y + rise * (1 + o / w), B + o, y - rise * o / w)] if mono else [(0, y + rt, B + o, y - rt * o / B), (0, y + rt, -B - o, y - rt * o / B)]):
            T.face('metal', [(-L, a, ya + .06), (L, a, ya + .06), (L, b, yb + .06), (-L, b, yb + .06)], roof, (0, (ya - yb) * (1 if b > a else -1), abs(b - a))); T.face('wood', [(-L, a, ya), (L, a, ya), (L, b, yb), (-L, b, yb)], dim(col, .7), (0, 0, -1))
            T.face('wood', [(-L, b, yb - .08), (L, b, yb - .08), (L, b, yb + .06), (-L, b, yb + .06)], dim(roof, .85), (0, 1 if b > a else -1, 0))
            for u in (-1, 1): T.face('wood', [(u * L, a, ya - .1), (u * L, b, yb - .1), (u * L, b, yb + .06), (u * L, a, ya + .06)], dim(roof, .85), (u, 0, 0))
        L = l / 2; W_d = .85 * doors
        if door is not None: T.box('boards', -W_d / 2, W_d / 2, B, B + .04, g + .05, g + 1.95, door, 'nb'); F = T.small(); F.box('metal', W_d / 2 - .16, W_d / 2 - .1, B + .04, B + .1, g + 1, g + 1.14, 0x4a4845, 'n')
        self.S.solid(x, z, deg, l / 2, w / 2, y)

    def glasshouse(self, x, z, deg, l=4, w=2.5, h=1.7):
        x, z = self.off(x, z, math.hypot(l, w) / 2); T, g = self.put(x, z, deg); L, B = l / 2, w / 2; y = g + h; t = y + .7; c = 0xd9dad6
        for v in (-1, 1): T.face('clear', [(-L, v * B, g), (L, v * B, g), (L, v * B, y), (-L, v * B, y)], 0xdfe6e0, (0, v, 0)); T.face('clear', [(-L, v * B, y), (L, v * B, y), (L, 0, t), (-L, 0, t)], 0xdfe6e0, (0, v * .7, B))
        for u in (-1, 1): T.face('clear', [(u * L, -B, g), (u * L, B, g), (u * L, B, y), (u * L, 0, t), (u * L, -B, y)], 0xdfe6e0, (u, 0, 0))
        for u in np.linspace(-L, L, max(2, round(l / 1.0) + 1)): T.tube('metal', [(u, -B, g), (u, -B, y), (u, 0, t), (u, B, y), (u, B, g)], .025, c, 4)
        for v, q in ((-B, y), (B, y), (0, t), (-B, g + .05), (B, g + .05)): T.tube('metal', [(-L, v, q), (L, v, q)], .025, c, 4)
        self.S.solid(x, z, deg, L, B, y)

    def trampoline(self, x, z, r=1.8):
        x, z = self.off(x, z, r); T, g = self.put(x, z); n = 16; R = lambda q, y: [(q * math.cos(i * math.tau / n), q * math.sin(i * math.tau / n), y) for i in range(n + 1)]
        T.face('wood', R(r * .84, g + .8)[:-1], 0x3b3a3c, (0, 0, 1)); a, b = R(r, g + .82), R(r * .82, g + .84)
        for i in range(n): T.face('paint', [a[i], a[i + 1], b[i + 1], b[i]], 0x7f9a78, (0, 0, 1))
        T.tube('metal', a, .03, 0x9a9b9c, 4)
        for i in range(0, n, 2): q = a[i]; T.tube('metal', [(q[0], q[1], g), (q[0], q[1], g + 2.5)], .024, 0x4c4d50, 4)
        c, d = R(r, g + .9), R(r, g + 2.5)
        for i in range(n): T.small().face('net', [c[i], c[i + 1], d[i + 1], d[i]], 0x3c3d40, (c[i][0], c[i][1], 0))
        self.S.post(x, z, r, g + 2.4)

    def pool(self, x, z, r=2.2, h=1.1, col=0xb9c4c0):
        x, z = self.off(x, z, r); T, g = self.put(x, z); T.lathe('sheet', 0, 0, [(r, g - .1), (r, g + h), (r - .12, g + h), (r - .12, g + h - .15)], col, 20, cap=False); n = 20
        T.face('pool', [((r - .1) * math.cos(i * math.tau / n), (r - .1) * math.sin(i * math.tau / n), g + h - .15) for i in range(n)], 0x9fc4c4, (0, 0, 1)); self.S.post(x, z, r, g + h)

    def table(self, x, z, deg=0, col=0x8c7358):
        x, z = self.off(x, z, 1.1); T, g = self.put(x, z, deg); F = T.small(); F.box('wood', -.9, .9, -.38, .38, g + .7, g + .75, col, '')
        for v in (-.72, .72): F.box('wood', -.9, .9, v - .14, v + .14, g + .42, g + .46, col, '')
        for u in (-.65, .65): F.bar('wood', (u, -.72, g + .05), (u, .2, g + .7), .07, .07, dim(col, .85)); F.bar('wood', (u, .72, g + .05), (u, -.2, g + .7), .07, .07, dim(col, .85)); F.box('wood', u - .035, u + .035, -.8, .8, g + .36, g + .43, dim(col, .85), '')

    def bins(self, x, z, deg=0, cols=(0x3d4a40, 0x6b5a3c)):
        T, g = self.put(x, z, deg); F = T.small()
        for i, c in enumerate(cols): u = i * .72; F.box('paint', u - .28, u + .28, -.32, .3, g + .08, g + .95, c); F.box('paint', u - .3, u + .3, -.36, .34, g + .95, g + 1.03, dim(c, .9), ''); F.box('paint', u - .24, u + .24, -.42, -.34, g + .02, g + .22, 0x2b2b2d, '')

    def post_box(self, x, z, deg=0, col=0x4d5a50, n=1):
        T, g = self.put(x, z, deg); F = T.small(); F.box('wood', -.04, .04, -.04, .04, g - .1, g + 1.0, 0x7c7468, 'b')
        for i in range(n): F.box('metal', -.2 + .42 * i, .2 + .42 * i, -.12, .14, g + 1.0, g + 1.34, col, ''); F.box('metal', -.15 + .42 * i, .15 + .42 * i, .14, .15, g + 1.24, g + 1.27, 0x2c2c2e, '')

    def logs(self, x, z, deg, l=3, h=1.3, d=.5):
        """Split firewood under a strip of roof."""
        x, z = self.off(x, z, l / 2); T, g = self.put(x, z, deg); T.box('wood', -l / 2, l / 2, -d / 2, d / 2, g, g + h, 0xa98f6d, 'b'); F = T.small(); rr = np.random.RandomState(int(abs(x) * 7 + abs(z)))
        for i in range(int(l / .19)):
            for j in range(int(h / .17)):
                u, y, q, c = -l / 2 + .1 + i * .19 + (.05 if j % 2 else 0), g + .09 + j * .17, .07 + .018 * rr.rand(), mixed(0xc9ac84, 0x93795c, rr.rand()); F.face('wood', [(u + q * math.cos(a), d / 2 + .015, y + q * math.sin(a)) for a in (.3, 1.5, 2.7, 3.9, 5.1)], c, (0, 1, 0))
        T.face('metal', [(-l / 2 - .1, -d / 2 - .1, g + h + .3), (l / 2 + .1, -d / 2 - .1, g + h + .3), (l / 2 + .1, d / 2 + .2, g + h + .12), (-l / 2 - .1, d / 2 + .2, g + h + .12)], 0x6c6a66, (0, .2, 1)); self.S.solid(x, z, deg, l / 2, d / 2, g + h)

    def flagpole(self, x, z, h=8.0):
        T, g = self.put(x, z); T.tube('metal', [(0, 0, g), (0, 0, g + h)], .045, 0xeceae4, 7); T.lathe('metal', 0, 0, [(.02, g + h), (.08, g + h + .07), (.02, g + h + .15)], 0xd8c48a, 7); self.S.post(x, z, .08, g + h)
        for i, c in enumerate((0x5d86a8, 0x3a3a3c, 0xeeece6)): a, b = .42 - .12 * i, .42 - .12 * (i + 1); T.face('sheet', [(.05, 0, g + h - .1 - .12 * i * 1.0), (.05, 0, g + h - .22 - .12 * i), (2.3 - .6 * i, .05, g + h - .5 - .05 * i), (2.3, .05, g + h - .42)], c, (0, 1, 0))

    def near(self, x, z, r=60):
        """To look: the houses round a place, their walls."""
        for k in {(int((x + a - M.G) // M.S), int((z + b - M.G) // M.S)) for a in (-r, r) for b in (-r, r)}:
            s = W_.load(k)
            for a, e in W_.houses(s):
                m = s['P'][a:e].mean(0)
                if math.hypot(m[0] - x, m[2] - z) < r: print(int(s['B'][a]), m.round(1), [(j, round(float(w['x']), 1), round(float(w['z']), 1), round(float(w['L']), 1), 'NS'[int(w['nz'] > 0)] + 'WE'[int(w['nx'] > 0)], round(float(max(p[1] for p in w['pts'])), 1)) for j, w in enumerate(W_.walls_of(s, a, e)[0])])
