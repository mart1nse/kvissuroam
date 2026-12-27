"""Rapla's culture centre and railway station made anew in Blender over the map's own walls and roofs (Martin, 22 Dec 2026:
"do the blender look for rapla city aswell"), with Tallinn's toolbox (tools/tln/blender: fronts.py, place.py, parts.py).

    /path/to/python-with-bpy tools/rpl/blender/places.py [kultuur] [jaam]

-> public/data/rpl/bake/<name>.bin and the list src/world/rpl/remaster.json (what src/world/tln/remaster.js sets down on a
page with ?fin=1, the map's own house hidden under each). Every wall is a wall of the map (tools/rpl/town's recipe file of the
square, `walls`), its height the laser flight's; windows and doors read off Mapillary street photographs (CC BY-SA, never in
the repo). What a car meets stays the map's.
"""
import gzip
import math
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'tln', 'blender'))
import mapdata as M                                               # noqa: E402
import parts                                                      # noqa: E402
import place                                                      # noqa: E402
from parts import Kit, dim, mixed                                 # noqa: E402
from shapely.geometry import LineString, Point, Polygon           # noqa: E402
from shapely.ops import unary_union                               # noqa: E402

M.SEC = os.path.join(ROOT, 'public', 'data', 'rpl', 'sec'); parts.OUT = os.path.join(ROOT, 'public', 'data', 'rpl', 'bake')
place.LIST = os.path.join(ROOT, 'src', 'world', 'rpl', 'remaster.json')
RAPLA = os.path.join(HERE, 'rapla.ttf')                           # (the word RAPLA is always in this one: tools/rpl/lettering.py)
WHITE, IRON = 0xf1ece0, 0x3a3740


def walls(key, base, x, z, r=60, up=False):
    """A house's walls on the ground (up: those that begin on a roof, with their foot), from the square's recipe file (tools/tartu/houses.py): [(a, b, [(s, top)...])], a to the left from outside.
    (x, z, r: the house stands there; a square may have two of one base height)"""
    b = open(os.path.join(ROOT, 'public', 'data', 'rpl', 'town', 'houses', key + '.bin'), 'rb').read(); b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
    _, houses, n, pts, eaves, chims = struct.unpack_from('<6I', b, 4); o = [28]
    def take(t, c): a = np.frombuffer(b, t, c, o[0]); o[0] += a.nbytes; return a
    take('<i4', houses * 3); H = take('<i2', houses * 4).reshape(-1, 4).astype(int); W = take('<i2', n * 7).reshape(-1, 7).astype(float)
    P = take('<i2', pts * 2).reshape(-1, 2) / 100; take('<i2', eaves * 13); take('<i2', chims * 8); C = take('u1', n * 5).reshape(-1, 5)
    sx, sz = map(int, key.split('_')); X, Z = -480 + sx * 640, -480 + sz * 640; out, p = [], 0
    for w, c in zip(W, C):
        q = P[p:p + int(c[4])]; p += int(c[4]); h = H[int(w[5])]
        if h[1] == base and (w[6] >= 0) == up and math.hypot(X + w[0] / 80 - x, Z + w[1] / 80 - z) < r: out.append(((X + w[0] / 80, Z + w[1] / 80), (X + w[2] / 80, Z + w[3] / 80), [(float(s), float(t) + h[0] / 100) for s, t in q], *([(w[6] + h[0]) / 100] if up else [])))
    return out


def sheets(k, PL, base, x, z, col, r=60, keep=None, pitch=0.62, over=0.35, gut=0x4c4a50):
    """The map's roof in dark sheet metal: its planes with their eaves (mapdata.roof), a standing seam every 62 cm up the slope."""
    P = M.roof(k, base, x, z, PL.o, col, part='plaster', r=r, over=over, ridge=None, gut=gut, keep=keep)
    for n, d, u in P:
        if n[1] > 0.985: continue
        l = math.hypot(n[0], n[2]); up, al = (-n[0] / l, -n[2] / l), (-n[2] / l, n[0] / l); Y = lambda px, pz: (d - n[0] * px - n[2] * pz) / n[1] + 0.085
        T = [q[0] * al[0] + q[1] * al[1] for q in u.exterior.coords]; c = u.centroid; m0 = c.x * al[0] + c.y * al[1]; t = math.ceil(min(T) / pitch) * pitch
        while t < max(T):
            o = (c.x + al[0] * (t - m0), c.y + al[1] * (t - m0)); I = LineString([(o[0] - up[0] * 40, o[1] - up[1] * 40), (o[0] + up[0] * 40, o[1] + up[1] * 40)]).intersection(u); t += pitch
            for g in getattr(I, 'geoms', [I]):
                if g.is_empty or g.length < 0.4: continue
                p, q = g.coords[0], g.coords[-1]; w = 0.022
                k.face('metal', [(e[0] + al[0] * s * w - PL.o[0], e[1] + al[1] * s * w - PL.o[1], Y(*e)) for e, s in ((p, -1), (p, 1), (q, 1), (q, -1))], dim(col, 1.28), (n[0], n[2], n[1]))


def rows(f, y0, y1, w, ss, **o):
    for s in ss: f.win(s, w, y0, y1, **o)


def over(k, PL, key, base, x, z, col, r=60, keep=lambda x, z: True, part='brick'):
    """The plain walls that stand on its own roofs."""
    for a, b, T, foot in walls(key, base, x, z, r, up=True):
        if len(T) < 2 or not keep((a[0] + b[0]) / 2, (a[1] + b[1]) / 2): continue
        c, p = col((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) if callable(col) else (col, part)
        f = PL.front(k, a, b, T, c, part=p, cut=False, proud=0.0); f.y0 = foot - 0.25; f.yg = lambda s: foot - 1.5; f.done(ends='', cap=False)


def spread(a, b, n): return [a + (b - a) * (i + 0.5) / n for i in range(n)]


def verge(f, out, col, t=0.16, only=lambda i: True, soff=None):
    """The roof carried out over a gable: a slab along each slope, its edge board, its underside."""
    T = f.top
    for i, ((s0, y0), (s1, y1)) in enumerate(zip(T, T[1:])):
        if s1 - s0 < 0.3 or abs(y1 - y0) < 0.1 or not only(i): continue
        f.slope('plaster', s0, y0 - 0.02, s1, y1 - 0.02, t * 0.55, out, col, -0.1); f.slope('wood', s0, y0 - 0.2, s1, y1 - 0.2, t, out + 0.03, soff or col, out - 0.04)


# ------------------------------------------------------------------ the culture centre (Rapla kultuurikeskus), Tallinna mnt 17
# An old brick house built out over a century: the portal of 1930s brick to the street, the post office's gable beside it, and
# round the corner on the square the cinema: black plaster with red windows, the white block with its screen of pictures.
BR, BRD, BRL = 0xb56a4c, 0x96523c, 0xc98a6a
TIN, ALU, BLACK, REDW, MILK = 0x4a4e55, 0x9aa0a6, 0x45454c, 0xa8423f, 0xe9e8e4


def brickwork(f, y, s0=0.0, s1=None, h=0.16, p=0.05, col=BRD): f.band(s0, f.L if s1 is None else s1, y, h, p, col)


def flat_arch(f, s, w, y, h=0.3, col=BRL):
    """The soldier course over a brick wall's opening."""
    n = max(3, round((w + 0.3) / 0.26)); a = s - w / 2 - 0.15; d = (w + 0.3) / n
    for i in range(n): f.box(f.part, a + d * i + 0.012, a + d * (i + 1) - 0.012, 0, 0.035, y, y + h * (1.0 if i % 2 else 0.88), dim(col, 0.96 + 0.07 * (i * 5 % 3) / 2), 'b')


def bwin(f, s, w, y0, y1, **o):
    f.win(s, w, y0, y1, **{**dict(panes=(2, 2), frame=0xd8d8d4, depth=0.2, sill=0x8b8d92, trans=0.68), **o}); flat_arch(f, s, w, y1)


def porthole(f, s, y, r=0.42):
    o = f.cut(s, 2 * r, y - r, y + r, 'round', r - 0.01, 0.2); f.glaze(o, 0.2, curtain=False, lit=False)
    f.bars(o, 0.2, 0.15, 0x6d7076, [(s, 0.05)], [(y, 0.05)], 0.05)
    N = 16
    for i in range(N):
        a, b = 2 * math.pi * i / N, 2 * math.pi * (i + 0.86) / N; c = dim(BRL, 0.94 + 0.08 * (i % 3) / 2)
        q = [(s + g * math.cos(t), 0.05, y + g * math.sin(t)) for g, t in ((r, a), (r + 0.24, a), (r + 0.24, b), (r, b))]; f.quad(f.part, q, c, f.dirs()[0])
    # (the lower half of the round: the arched cut leaves square corners)
    for i in range(6):
        a, b = math.pi + math.pi * i / 6, math.pi + math.pi * (i + 1) / 6
        f.quad(f.part, [(s + r * math.cos(a), 0.004, y - r), (s + r * math.cos(b), 0.004, y - r), (s + r * math.cos(b), 0.004, y + r * math.sin(b)), (s + r * math.cos(a), 0.004, y + r * math.sin(a))], BR, f.dirs()[0])


def portal(PL, k):
    """The front of the 1930s: two wings a storey lower, four brick piers between them that stand out past the parapet, a tall
    window in each of the three bays, the doors under one long canopy, a round window in each wing."""
    A, t, G = (-2774.95, 2086.2), (-0.14015, 0.99013), 62.55; at = lambda s, d=0: (A[0] + t[0] * s - t[1] * d, A[1] + t[1] * s + t[0] * d)
    f = PL.front(k, at(1.9), at(14.1), [(0, G + 8.0), (3.0, G + 8.0), (3.0, G + 9.33), (9.9, G + 9.33), (9.9, G + 8.0), (12.2, G + 8.0)], BR, part='brick', seed=4, proud=0.02, lit=0.3)
    X = [3.25, 5.2, 7.05, 8.95]                                   # the piers' middles
    for i, x in enumerate(X):
        f.box('brick', x - 0.27, x + 0.27, 0, 0.3, G + 3.0, G + 9.62, BR, 'b'); f.box('brick', x - 0.31, x + 0.31, -0.3, 0.34, G + 9.62, G + 9.74, BRL, '')
        for y in (4.4, 5.8, 7.2, 8.6): f.box('brick', x - 0.285, x + 0.285, 0, 0.32, G + y, G + y + 0.08, BRD, 'b')
        f.box('brick', x - 0.27, x + 0.27, 0, 0.16, G - 0.3, G + 2.75, BR, 'b')
    for i, (a, b) in enumerate(zip(X, X[1:])):
        c = (a + b) / 2
        f.win(c, 1.12, G + 3.75, G + 6.75, panes=(3, 5), frame=0xe6e6e2, depth=0.3, sill=0x8b8d92, bar=0.04, lit=i == 1); flat_arch(f, c, 1.12, G + 6.75)
        o = f.cut(c, 1.0, G + 7.45, G + 8.55, None, 0, 0.18)
        for j in range(9): f.box('metal', o['s0'], o['s1'], -0.17, -0.05, G + 7.47 + j * 0.12, G + 7.53 + j * 0.12, 0x55575c, 'lr')
        f.pane(o, o['s0'], o['s1'], o['y0'], o['y1'], 0.17, 0x2c2b30, 'plaster'); f.band(a + 0.27, b - 0.27, G + 8.72, 0.12, 0.05, BRD)
        f.door(c, 1.34, G + 0.02, G + 2.62, col=0x7a7d80, leaves=2, frame=0x8b8e92, kind='glass', light=0.2, depth=0.35)
    for s0, s1 in ((0, 2.98), (9.2, 12.2)):
        m = (s0 + s1) / 2; porthole(f, m, G + 5.35); f.band(s0, s1, G + 7.3, 0.14, 0.06, BRD); f.band(s0, s1, G + 7.62, 0.38, 0.05, BRL)
        for y in (6.5, 4.25): f.band(s0, s1, G + y, 0.08, 0.035, BRD)
    f.copings(BRD, t=0.1, p=0.08, back=-0.35, part='brick')
    # the canopy: a dark sheet as long as the doors and past them, its edge pale, three lamps under it
    f.box('concrete', 1.7, 10.5, 0, 1.25, G + 2.78, G + 3.0, 0x5a5c62, ''); f.box('metal', 1.66, 10.54, 1.25, 1.3, G + 2.74, G + 3.04, 0x8b8e92, '')
    for i, (a, b) in enumerate(zip(X, X[1:])): f.box('lamp', (a + b) / 2 - 0.16, (a + b) / 2 + 0.16, 0.5, 0.82, G + 2.75, G + 2.785, 0xffe3b4, 't', lit=True)
    # the poster case, the name's slab, the steps and the benches
    f.box('metal', 0.95, 2.35, 0, 0.09, G + 1.0, G + 2.75, 0x2f2f34, 'b'); f.box('glass', 1.03, 2.27, 0.09, 0.1, G + 1.08, G + 2.67, 0x6a7a90, 'lrtb')
    for i, c in enumerate((0xc98f7a, 0x7d93b0, 0xd9c48a, 0x8fae96)): f.box('plaster', 1.1 + 0.58 * (i % 2), 1.6 + 0.58 * (i % 2), 0.1, 0.107, G + 1.15 + 0.76 * (i // 2), G + 1.82 + 0.76 * (i // 2), c, 'lrtb')
    f.box('stone', 10.35, 11.75, 0, 0.04, G + 1.35, G + 2.2, 0x4e4f55, ''); f.sign(11.05, G + 1.83, 'RAPLA', 0.24, 0xe8e2d2, 0.012, 'plaster', 0.04, font=RAPLA); f.sign(11.05, G + 1.58, 'KULTUURIKESKUS', 0.105, 0xe8e2d2, 0.012, 'plaster', 0.04)
    f.box('concrete', 2.4, 9.8, 0, 1.5, G - 0.4, G + 0.02, 0xb4b0a8, ''); f.box('concrete', 2.1, 10.1, 1.5, 1.86, G - 0.4, G - 0.13, 0xaaa69e, '')
    f.plinth(0.35, 0x8c7a70); f.done()
    # the wings' sides, the raised middle's own sides and back over the roof
    for a, b, h, s in ((at(1.9, -6.5), at(1.9), 8.0, 5), (at(14.1), at(14.1, -2.4), 8.0, 6)):
        g = PL.front(k, a, b, G + h if s == 6 else [(0, G + 6.0), (4.9, G + 6.05), (4.9, G + h), (6.5, G + h)], BR, part='brick', seed=s, cut=False, proud=0.0)
        if s == 6: g.band(0, g.L, G + 7.62, 0.38, 0.05, BRL)
        g.done()
    for a, b, h in ((at(5.0, -1.6), at(5.0), 9.33), (at(11.7), at(11.7, -1.6), 9.33), (at(14.1, -1.6), at(1.9, -1.6), 8.0)):
        g = PL.front(k, a, b, G + h, dim(BR, 0.94), part='brick', seed=9, cut=False, proud=0.0); g.y0 = G + 5.6; g.yg = lambda s: G; g.done()
    B = lambda s, d, y: (*PL.uv(at(s, d)), y)
    for a, b, h in ((1.9, 5.0, 7.7), (5.0, 11.7, 8.9), (11.7, 14.1, 7.7)): k.face('plaster', [B(a, -0.3, G + h), B(b, -0.3, G + h), B(b, -1.6, G + h), B(a, -1.6, G + h)], 0x5a5c62, (0, 0, 1))
    # the hall's roof behind it: its ridge runs straight back from the portal into the long roof
    for e in (-1, 1):
        s = 8.0 + e * 6.95; q = [B(8.0, -1.5, G + 8.95), B(8.0, -10.0, G + 8.95), B(s, -10.0, G + 5.82), B(s, -1.5, G + 5.82)]
        k.face('plaster', q, TIN, (t[0] * e * 0.41, t[1] * e * 0.41, 0.91))
        for i in range(1, 14):
            d = -1.5 - 8.5 * i / 14; L = B(8.0, d, G + 8.985), B(s, d, G + 5.855); w = 0.022
            k.face('metal', [(p[0] + t[1] * w * j, p[1] - t[0] * w * j, p[2]) for p, j in ((L[0], -1), (L[0], 1), (L[1], 1), (L[1], -1))], dim(TIN, 1.28), (t[0] * e * 0.41, t[1] * e * 0.41, 0.91))
    return lambda x, y, z: not (0.6 < (x - A[0]) * t[0] + (z - A[1]) * t[1] < 15.0 and -7.4 < -(x - A[0]) * t[1] + (z - A[1]) * t[0] < 1)


def screen(f, s0, s1, y0, y1, seed):
    """The cinema's screen to the square: sheets of fine mesh with a landscape printed over all of them, sand and brown, a hand off the wall."""
    n, m = round((s1 - s0) / 1.45), 3; R = f.rnd
    waves = [(R.uniform(0.1, 0.5), R.uniform(0, 6), R.uniform(0.2, 0.9)) for _ in range(5)]
    def tone(s, y):
        h = (y - y0) / (y1 - y0) + sum(0.07 * math.sin(a * s + b + c * y) for a, b, c in waves); return mixed(0xa98f78, 0xd9cbb4, min(1, max(0, h * 1.2 - 0.1))) if h > 0.28 else mixed(0x7d6a5c, 0xb49a80, min(1, max(0, h * 3)))
    def col(u, v, y): s = (u - f.a[0]) * f.d[0] + (v - f.a[1]) * f.d[1]; return tone(s, y)
    for i in range(n):
        for j in range(m):
            a, b, p, q = s0 + (s1 - s0) * i / n + 0.012, s0 + (s1 - s0) * (i + 1) / n - 0.012, y0 + (y1 - y0) * j / m + 0.012, y0 + (y1 - y0) * (j + 1) / m - 0.012
            for x0, x1 in ((a, (a + b) / 2), ((a + b) / 2, b)):
                for h0, h1 in ((p, (p + q) / 2), ((p + q) / 2, q)): f.quad('plaster', [(x0, 0.36, h0), (x1, 0.36, h0), (x1, 0.36, h1), (x0, 0.36, h1)], col, f.dirs()[0])
    f.box('metal', s0, s1, 0.28, 0.33, y0, y1, 0x6a5e54, ''); f.box('metal', s0 - 0.04, s1 + 0.04, 0.0, 0.4, y1, y1 + 0.07, 0x8b8e92, '')
    for i in range(0, n + 1, 3): s = s0 + (s1 - s0) * i / n; f.box('metal', max(s0, s - 0.04), min(s1, s + 0.04), 0, 0.3, y0 - 0.05, y0 + 0.05, 0x6a5e54, '')


def redwin(f, s, w, y0, y1, panes=(2, 1), **o): f.win(s, w, y0, y1, **{**dict(panes=panes, frame=REDW, fw=0.09, mull=0.08, bar=0.06, depth=0.16, sill=REDW, case=0.05, cc=REDW, cp=0.05), **o})


def kultuur():
    # (its two red doors stand open: the rooms behind them are kultuurin.py's)
    PL = place.Place('kultuur', (-2750.0, 2112.0), 62.6); k = Kit(PL.y0, 31); G = 62.62
    keep = portal(PL, k); skip = [(2088.5, 2099.2)]
    for i, (a, b, T) in enumerate(walls('-4_4', 6028, -2744, 2113)):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); n = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L); hi = max(y for _, y in T)
        near = lambda x, z: math.hypot(m[0] - x, m[1] - z) < 1.2
        if m[0] < -2774.8 and 2088.0 < m[1] < 2099.4 or near(-2775.6, 2099.3): continue                       # (the portal's)
        o = dict(part='brick', seed=40 + i, proud=0.02, cut=False)
        if near(-2776.5, 2113.6):                                        # the post office's gable
            f = PL.front(k, a, b, T, BR, **o); g = f.yg(6); c = 6.5
            for s in (4.9, 8.1): bwin(f, s, 1.05, G + 4.55, G + 6.35)
            for s in (1.75, 4.55, 7.4, 10.2): bwin(f, s, 1.1, g + 1.05, g + 2.95)
            porthole(f, c, G + 7.65, 0.3)
            for s in (2.35, 10.55): f.box('brick', s - 0.2, s + 0.2, 0, 0.05, G + 4.75, G + 5.15, BRL, '')
            for sg in (-1, 1):                                             # (the courses that step up along the slopes)
                for j in range(9): s = c + sg * (0.75 + j * 0.6); y = f.topat(s) - 0.62; f.box('brick', *sorted((s, s + sg * 0.42)), 0, 0.06, y - 0.14, y + 0.1, BRL if j % 2 else BRD, '')
            f.band(0, f.L, G + 3.85, 0.14, 0.05, BRD); f.plinth(0.45, 0x8c7a70); f.done(); verge(f, 0.4, TIN, soff=0x6a5a50)
        elif near(-2779.98, 2121.8):                                      # its porch
            f = PL.front(k, a, b, T, BR, **o); g = f.yg(2.5); f.door(2.45, 1.7, g + 0.12, g + 2.45, col=0x6d7076, frame=0x7d8084, kind='glass', light=0.22); flat_arch(f, 2.45, 1.7, g + 2.45)
            for s in (0.75, 4.2): f.win(s, 0.7, g + 0.95, g + 2.1, panes=(1, 2), frame=0xd8d8d4)
            f.plinth(0.3, 0x8c7a70); f.done(); verge(f, 0.35, TIN, soff=0x6a5a50); f.box('concrete', 1.2, 3.7, 0, 1.2, g - 0.4, g + 0.11, 0xaaa69e, '')
        elif near(-2775.1, 2104.1):                                       # the low house between the two
            f = PL.front(k, a, b, G + 3.62, BR, **o); g = f.yg(3); f.door(5.2, 1.05, g + 0.1, g + 2.3, col=0x6b4a3a, leaves=1, frame=0xd8d8d4, light=0.18); bwin(f, 1.6, 1.15, g + 1.0, g + 2.6); bwin(f, 3.5, 1.15, g + 1.0, g + 2.6)
            f.box('metal', 4.35, 6.05, 0, 0.8, g + 2.62, g + 2.72, TIN, ''); f.plinth(0.4, 0x8c7a70); f.pipe(6.85, g + 0.1, G + 3.4, 0x55565c); f.done()
        elif near(-2778.5, 2127.7):                                       # and south of the porch
            f = PL.front(k, a, b, T, BR, **o); g = f.yg(3); bwin(f, 1.7, 1.1, g + 0.95, g + 2.6); bwin(f, 4.4, 1.1, g + 0.95, g + 2.6); f.plinth(0.4, 0x8c7a70); f.done()
        elif near(-2766.2, 2132.6):                                       # to the square: the brick gable, the cinema's black front past it
            f = PL.front(k, a, (a[0] + (b[0] - a[0]) * 14.1 / L, a[1] + (b[1] - a[1]) * 14.1 / L), [(0, G + 3.48), (7.33, G + 8.77), (14.1, G + 3.9)], BR, **{**o, 'proud': 0.16}); g = f.yg(7)
            for s in (5.75, 8.9): bwin(f, s, 1.05, G + 4.35, G + 6.15)
            for s in (2.6, 6.3, 9.1, 11.9): bwin(f, s, 1.1, g + 0.95, g + 2.75)
            porthole(f, 7.33, G + 7.5, 0.3); f.box('brick', 10.5, 10.9, 0, 0.05, G + 4.55, G + 4.95, BRL, ''); f.band(0, f.L, G + 3.55, 0.12, 0.05, BRD); f.plinth(0.45, 0x8c7a70); f.done(); verge(f, 0.4, TIN, soff=0xd8d4cc)
            f = PL.front(k, (a[0] + (b[0] - a[0]) * 7.5 / L, a[1] + (b[1] - a[1]) * 7.5 / L), b, G + 7.5, BLACK, **{**o, 'part': 'plaster', 'proud': 0.0}); g = f.yg(12)
            for s in (7.9, 10.6, 13.3, 16.2): redwin(f, s, 1.35, G + 4.55, G + 6.25)
            redwin(f, 8.1, 1.3, g + 0.35, g + 2.75, (1, 2)); f.door(10.7, 1.3, g + 0.05, g + 2.35, col=REDW, frame=REDW, leaves=1, kind='glass'); redwin(f, 13.2, 1.6, g + 0.35, g + 2.75); redwin(f, 16.1, 1.6, g + 0.35, g + 2.75)
            f.box('metal', 9.8, 11.6, 0, 0.95, g + 2.55, g + 2.63, REDW, ''); f.sign(14.6, G + 3.75, 'KINO', 0.42, 0xc2504a, 0.05, 'plaster'); f.sign(14.6, G + 3.3, 'BLACK BOX', 0.24, 0xe6e4e0, 0.04, 'plaster')
            f.box('metal', 0, f.L, 0, 0.12, G + 7.42, G + 7.55, 0x2f3036, ''); f.gutter(6.3, f.L, G + 7.4, 0x2f3036, o=0.2); f.pipe(17.7, g + 0.1, G + 7.3, 0x3a3b41); f.done()
            # the terrace before it: a bed with grasses in a raised edge, closed parasols
            f.box('concrete', 7.0, 17.6, 1.4, 1.75, g - 0.4, g + 0.42, 0x8b8884, '')
            for j in range(26): s = 7.2 + j * 0.4; f.quad('sheet', [(s, 1.6, g + 0.4), (s + 0.34, 1.58, g + 0.4), (s + 0.4, 1.6, g + 0.8 + 0.12 * (j * 7 % 3)), (s - 0.05, 1.62, g + 0.74 + 0.1 * (j * 5 % 3))], mixed(0x6f8a5e, 0xa39a6c, (j * 3 % 5) / 5), f.dirs()[0])
            for s in (7.6, 10.4, 13.2, 16.0):
                c = f.P(s, 3.3, g)
                k.lathe('metal', c[0], c[1], [(0.28, g + 0.02), (0.26, g + 0.08), (0.035, g + 0.1), (0.035, g + 2.9)], 0x8b8e92, 7); k.lathe('sheet', c[0], c[1], [(0.05, g + 1.0), (0.17, g + 1.15), (0.14, g + 1.9), (0.19, g + 2.2), (0.09, g + 2.75), (0.02, g + 2.95)], 0xd9d2c2, 8)
        elif near(-2749.4, 2135.0):                                       # the white block over its open entrance
            f = PL.front(k, a, b, G + 10.95, MILK, **{**o, 'part': 'plaster'}); g = f.yg(4)
            for s, w in ((1.72, 1.6), (7.05, 1.7)): f.shop(s, w, g + 0.05, g + 3.0, 2, REDW, 0.9, 0.25, trans=0.75)
            f.cut(4.35, 3.4, 61.8, 65.07, depth=0.3, reveal=REDW, floor=False); f.zone(G + 3.0, G + 3.35, 0x6a6c72)
            for s in (0.45, 8.0): f.box('concrete', s - 0.22, s + 0.22, 0, 0.5, g - 0.4, G + 3.2, 0xb9b7b2, 'b')
            screen(f, 0.02, 8.3, G + 3.3, G + 10.9, 1); f.done()
        elif near(-2734.2, 2138.4):
            f = PL.front(k, a, b, G + 10.95, MILK, **{**o, 'part': 'plaster'}); g = f.yg(8)
            screen(f, 0.02, 16.3, G + 3.3, G + 10.9, 2)
            for s in spread(1.0, 16.0, 6): f.win(s, 1.5, g + 1.5, g + 2.3, panes=(2, 1), frame=0x6d7076, sill=0xb9bbbd); f.win(s, 1.2, g + 0.1, g + 0.55, panes=(1, 1), frame=REDW, sill=None)
            for y0, y1 in ((1.4, 3.0), (5.0, 7.6)): f.win(20.2, 1.15, G + y0, G + y1, panes=(1, 2), frame=REDW, case=0.05, cc=REDW, sill=0xb9bbbd)
            f.box('metal', 0, f.L, 0, 0.08, G + 10.9, G + 11.02, 0x8b8e92, ''); f.plinth(0.5, 0x9a9a9c, part='concrete'); f.done()
        elif near(-2735.1, 2124.4):                                       # the white block to the yard
            f = PL.front(k, a, b, G + 10.95, MILK, **{**o, 'part': 'plaster'}); g = f.yg(10)
            for y in (1.2, 4.4, 7.6):
                for s in spread(1.0, 20.5, 6): redwin(f, s, 1.3, G + y, G + y + 1.25, frame=0x6d7076, cc=0xcfd0d0, sill=0xb9bbbd)
            f.cut(24.6, 3.3, 61.0, 65.02, depth=0.3, reveal=REDW, floor=False); f.shop(24.6, 3.6, G + 3.5, G + 9.6, 3, REDW, 0.2, 0.0, trans=0.5); f.box('metal', 22.5, 26.7, 0, 1.3, 65.2, 65.32, REDW, ''); f.plinth(0.45, 0x9a9a9c, part='concrete'); f.done()
        elif near(-2755.9, 2121.3):                                       # the black wing to the yard
            f = PL.front(k, a, b, T, BLACK, **{**o, 'part': 'plaster'}); g = f.yg(7)
            for s in (2.4, 7.0, 11.4): redwin(f, s, 1.5, G + 4.4, G + 5.9); redwin(f, s, 1.5, g + 1.2, g + 2.7)
            f.plinth(0.7, 0xb9bbbd, part='concrete'); f.gutter(0, f.L, max(t for _, t in T) - 0.05, 0x2f3036, 0.15); f.done()
        elif m[0] > -2723.5:                                              # the black end, the art school's
            f = PL.front(k, a, b, T, BLACK, **{**o, 'part': 'plaster'}); g = f.yg(L / 2)
            if L > 7.5:
                q = spread(0.6, L - 0.6, max(2, round(L / 3.6)))
                for s in q: redwin(f, s, 1.25, G + 4.3, G + 5.9)
                if n[1] > 0.5: redwin(f, 2.6, 0.55, g + 0.9, g + 2.6, (1, 2)); f.sign(L - 1.9, G + 3.0, 'RAPLA', 0.42, 0xe6e4e0, 0.04, 'plaster', font=RAPLA); f.sign(L - 1.9, G + 2.6, 'HUVIKOOL', 0.26, 0xe6e4e0, 0.04, 'plaster')
                else:
                    for s in q: redwin(f, s, 1.25, g + 1.0, g + 2.4)
            elif L > 3.9 and n[1] > 0.5: f.door(L / 2, 1.5, g + 0.05, g + 2.4, col=REDW, frame=REDW, kind='glass'); f.box('metal', L / 2 - 1.1, L / 2 + 1.1, 0, 1.0, g + 2.6, g + 2.7, REDW, '')
            f.box('metal', 0, f.L, 0, 0.08, hi - 0.1, hi + 0.04, 0x2f3036, ''); f.plinth(0.3, 0x5c5d63, part='concrete'); f.done()
        elif m[0] > -2752 and m[1] < 2110:                                # the new block in the yard: upright boards over a stone foot
            f = PL.front(k, a, b, T, 0xb08a5c, **{**o, 'part': 'boards'}); g = f.yg(L / 2); f.zone(f.y0, g + 1.15, 0xb0aaa0, 'rubble')
            if L > 8:
                for s in spread(1, L - 1, 3): f.win(s, 1.0, g + 0.35, g + 0.95, panes=(2, 1), frame=0x6d7076, sill=None)
                if n[1] < 0: f.win(L * 0.36, 2.2, g + 2.4, g + 4.6, panes=(1, 1), frame=0x7f8488, sill=0x7f8488)
                else: rows(f, g + 2.6, g + 4.3, 1.2, spread(1, L - 1, 4), panes=(1, 2), frame=0x6d7076, sill=0x7f8488)
            f.box('metal', 0, L, 0, 0.1, hi - 0.1, hi + 0.04, TIN, '') if len(T) < 3 and abs(T[0][1] - T[-1][1]) < 0.2 else None; f.done(rows=(g + 1.15,))
        else:                                                              # the rest is the old brick house's
            f = PL.front(k, a, b, T, BR, **o); g = f.yg(L / 2); low = min(t for _, t in T) - g
            if L > 5.5 and hi - g > 5.8 and low > 5: rows_ = spread(0.8, L - 0.8, max(2, round(L / 2.9))); [bwin(f, s, 1.25, g + 1.4, g + 4.3, panes=(2, 4)) for s in rows_]
            elif L > 5.5: [bwin(f, s, 1.05, g + 1.0, g + 2.4) for s in spread(0.8, L - 0.8, max(2, round(L / 3.4)))]; [bwin(f, s, 1.0, G + 4.5, G + 6.0) for s in ((L * 0.35, L * 0.7) if hi - g > 8 else ())]
            elif 2.2 < L < 5: bwin(f, L / 2, 0.9, g + 1.0, g + 2.4)
            if L > 2: f.plinth(0.4, 0x8c7a70)
            f.done()
    PL.house(6028, -2744, 2113, BR, hide=True)
    flat = lambda x, z: x > -2751.5 and z > 2119
    over(k, PL, '-4_4', 6028, -2744, 2113, lambda x, z: (BLACK, 'plaster') if x > -2723.5 else (MILK, 'plaster') if x > -2751 and z > 2119 else (0xb08a5c, 'boards') if x > -2752 and z < 2110 else (BLACK, 'plaster') if z > 2119 and x > -2763 else (BR, 'brick'), keep=lambda x, z: keep(x, 0, z))
    sheets(k, PL, 6028, -2744, 2113, TIN, keep=lambda x, y, z: keep(x, y, z) and not flat(x, z)); M.roof(k, 6028, -2744, 2113, PL.o, 0xc9c9c6, part='concrete', r=60, over=0, ridge=None, gut=None, keep=lambda x, y, z: flat(x, z))
    for x, z, y, h, w in ((-2771.6, 2123.0, 70.2, 1.5, 0.75), (-2766.0, 2126.4, 70.4, 1.3, 0.8), (-2760.5, 2126.6, 69.9, 1.2, 1.0), (-2755.5, 2125.5, 69.6, 1.2, 0.8)):
        u, v = PL.uv((x, z)); k.box('brick' if w < 0.78 else 'plaster', u - w / 2, u + w / 2, v - 0.35, v + 0.35, y - 1.0, y + h, BR if w < 0.78 else 0xbab7b0); k.box('metal', u - w / 2 - 0.06, u + w / 2 + 0.06, v - 0.41, v + 0.41, y + h, y + h + 0.08, 0x55575c)
    k.shade(1.4, 28, 0.72); PL.save({'maja': k})


# ------------------------------------------------------------------ the central square before the culture centre, off the air photo and the
# street photos: pale concrete slabs in rows with dark stones and moss between them, laid over the ground's own warped shape, a
# border of red pavers, a pool level with the slabs, a raised bed, low platforms with big flower pots, light masts, flagpoles
SLAB, DARK, REDP = (0xd3cdc4, 0xcac5be, 0xdad3c8, 0xc6c2bd), 0x6f6d70, 0xb48474
EAST = ((-2745.4, 2143.3), (-2750.6, 2172.9))                            # the square's east edge, where it stands over the car park


def valjak():
    PL = place.Place('valjak', (-2780.0, 2150.0), 62.0); k = Kit(PL.y0, 33); R = k.rnd; g = M.ground
    house = unary_union([Polygon([(q[0], q[2]) for q in t]).buffer(0.02) for t, n in zip(*M.house(6028, -2744, 2113, 60)[:2]) if abs(n[1]) > 0.2]).buffer(0.15)
    hat = lambda x, z, up=0.05: g(x, z) + up

    def lay(part, region, col, x, z, w, d, yaw, up=0.05):
        """One stone of w x d m with its middle at (x, z), cut to the region, on the ground."""
        c, s = math.cos(yaw), math.sin(yaw); q = Polygon([(x + a * c - b * s, z + a * s + b * c) for a, b in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))])
        if region.contains(q): bits = [q]
        else:
            q = q.intersection(region); bits = [q] if q.geom_type == 'Polygon' else [b for b in getattr(q, 'geoms', ()) if b.geom_type == 'Polygon']
        for b in bits:
            if b.area < 0.02: continue
            P = list(b.simplify(0.01).exterior.coords)[:-1]; uv = [((px - x) * c + (pz - z) * s + x, -(px - x) * s + (pz - z) * c + z) for px, pz in P]; P = [(*PL.uv(q_), hat(*q_, up)) for q_ in P]
            for i in range(1, len(P) - 1, 2): j = [0, i, i + 1] + ([i + 2] if i + 2 < len(P) else []); k.face(part, [P[t] for t in j], col, (0, 0, 1), uv=[uv[t] for t in j])

    def rows(region, yaw, w=2.12, d=1.3, gap=0.15):
        x0, z0, x1, z1 = region.bounds; c, s = math.cos(yaw), math.sin(yaw); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; r = math.hypot(x1 - x0, z1 - z0) / 2; W, D = w + gap, d + gap
        for j in range(-int(r / D) - 1, int(r / D) + 2):
            wide = 0.3 if j % 7 == 3 else 0.0                                 # (every seventh row a broader band of the dark stones)
            for i in range(-int(r / W) - 1, int(r / W) + 2):
                a, b = i * W + (0.5 * W if j % 7 > 3 else 0), j * D; at = lambda u, v: (cx + u * c - v * s, cz + u * s + v * c)
                if not region.intersects(LineString([at(a - W, b), at(a + W, b)]).buffer(D)): continue
                lay('concrete', region, R.choice(SLAB), *at(a, b + wide / 2), w, d - wide, yaw)
                m = mixed(DARK, 0x7f8a5c, R.random() * 0.55); lay('setts', region, m, *at(a + W / 2, b + wide / 2), gap, d - wide, yaw)
                lay('setts', region, mixed(DARK, 0x7f8a5c, R.random() * 0.4), *at(a + gap / 2, b - d / 2 - gap / 2 + wide / 2), W, gap + wide, yaw)

    def paved(region, yaw, col):
        x0, z0, x1, z1 = region.bounds; c, s = math.cos(yaw), math.sin(yaw); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; n = int(math.hypot(x1 - x0, z1 - z0) / 4) + 1
        for i in range(-n, n + 1):
            for j in range(-n, n + 1): u, v = i * 2.0, j * 2.0; lay('pavers', region, mixed(col, 0xc79a86, R.random() * 0.25), cx + u * c - v * s, cz + u * s + v * c, 2.0, 2.0, yaw)

    yaw = math.atan2(6.6, 45.9); pool = Point(-2770.8, 2158.7); bed = Polygon([(-2785.3, 2133.5), (-2778.0, 2134.4), (-2779.6, 2143.9), (-2786.3, 2143.0)])
    east = Polygon([(-2791.4, 2132.4), (-2785.2, 2133.1), (-2765.2, 2135.8), (-2745.0, 2138.9), EAST[0], EAST[1], (-2796.9, 2166.7), (-2796.4, 2163.6), (-2794.9, 2153.7), (-2794.0, 2147.8), (-2793.1, 2142.9), (-2791.7, 2134.6)])
    west = Polygon([(-2833.5, 2125.7), (-2807.5, 2129.0), (-2808.4, 2133.7), (-2809.7, 2142.6), (-2810.8, 2149.5), (-2812.3, 2160.5), (-2813.6, 2163.0), (-2819.0, 2157.6), (-2826.0, 2156.4), (-2833.0, 2142.0)])
    rows(east.difference(house).difference(pool.buffer(6.35, 16)).difference(bed.buffer(0.02)), yaw); rows(west, yaw)
    for q in ([(-2790.6, 2129.9), (-2778.8, 2130.5), (-2765.0, 2134.6), (-2765.2, 2135.8), (-2785.2, 2133.1), (-2791.4, 2132.4)], [(-2796.9, 2166.7), EAST[1], (-2747.6, 2178.2), (-2760.8, 2176.7), (-2797.9, 2171.2)],
              [EAST[0], (-2743.0, 2145.4), (-2747.6, 2178.2), EAST[1]], [(-2834.5, 2121.6), (-2806.8, 2124.4), (-2807.5, 2129.0), (-2834.5, 2125.6)]): paved(Polygon(q).difference(house), yaw, REDP)
    # the pool: a ring of long slabs round it, its thin steel edge, the floor a hand under the water (the water itself is the game's)
    top = max(g(-2770.8 + 5.6 * math.cos(a), 2158.7 + 5.6 * math.sin(a)) for a in (i * 0.3 for i in range(21))) * 0.4 + g(-2770.8, 2158.7) * 0.6 + 0.12; n = 40; print('the pool lies at', round(top, 2))
    ring = lambda r, i: (*PL.uv((-2770.8 + r * math.cos(i * 2 * math.pi / n), 2158.7 + r * math.sin(i * 2 * math.pi / n))),)
    for i in range(n):
        a, b, a2, b2 = ring(5.4, i), ring(5.4, i + 1), ring(6.4, i), ring(6.4, i + 1); y = lambda q: hat(q[0] - 2780, q[1] + 2150); out = (a[0] - ring(0, 0)[0], a[1] - ring(0, 0)[1], 0)
        k.face('concrete', [(*a, top + 0.02), (*b, top + 0.02), (*b2, max(y(b2), top - 0.12)), (*a2, max(y(a2), top - 0.12))], SLAB[(i // 2) % 4], (0, 0, 1))
        k.face('concrete', [(*a, top + 0.05), (*b, top + 0.05), (*b, top - 0.25), (*a, top - 0.25)], 0x8f9296, (-out[0], -out[1], 0)); c = ring(5.3, i), ring(5.3, i + 1)
        k.face('concrete', [(*a, top + 0.05), (*b, top + 0.05), (*c[1], top + 0.05), (*c[0], top + 0.05)], 0x55575e, (0, 0, 1))
        k.face('concrete', [(*a, top + 0.05), (*b, top + 0.05), (*b, top + 0.0), (*a, top + 0.0)], 0x55575e, out)
    # leaves: a mound of them over a spot
    def leaves(x, z, y, r, h, n_, cols):
        for j in range(n_):
            q, a = r * math.sqrt((j + 0.5) / n_), j * 2.399963; b = R.random() * 6.28; e = 0.09 + 0.07 * R.random(); u, v = PL.uv((x + q * math.cos(a), z + q * math.sin(a))); t = y + h * (1 - (q / r) ** 2) * (0.6 + 0.4 * R.random()); lean = 0.06 + 0.1 * R.random()
            k.face('sheet', [(u + e * math.cos(b), v + e * math.sin(b), t), (u - e * math.sin(b), v + e * math.cos(b), t + lean), (u - e * math.cos(b), v - e * math.sin(b), t + 0.02), (u + e * math.sin(b), v - e * math.cos(b), t - lean * 0.5)], R.choice(cols), (0.2 * math.cos(b), 0.2 * math.sin(b), 1))
    # the raised bed: a broad concrete edge, earth, low plants turning colour
    B = list(bed.exterior.coords)[:-1]; I = list(bed.buffer(-0.38, join_style=2).exterior.coords)[:-1]; I = [min(I, key=lambda q: math.dist(q, p)) for p in B]; ty = max(g(*p) for p in B) + 0.32
    for i in range(4):
        a, b, a1, b1 = B[i], B[(i + 1) % 4], I[i], I[(i + 1) % 4]; m = ((a[0] + b[0]) / 2 + 2782.3, (a[1] + b[1]) / 2 - 2138.7, 0)
        k.face('concrete', [(*PL.uv(a), ty), (*PL.uv(b), ty), (*PL.uv(b1), ty), (*PL.uv(a1), ty)], 0xc9c4bb, (0, 0, 1)); k.face('concrete', [(*PL.uv(a), ty), (*PL.uv(b), ty), (*PL.uv(b), ty - 0.75), (*PL.uv(a), ty - 0.75)], 0xb9b5ad, m)
        k.face('concrete', [(*PL.uv(a1), ty), (*PL.uv(b1), ty), (*PL.uv(b1), ty - 0.15), (*PL.uv(a1), ty - 0.15)], 0xa5a19a, tuple(-q for q in m))
    k.face('stone', [(*PL.uv(p), ty - 0.1) for p in I], 0x6e5c50, (0, 0, 1)); inner = bed.buffer(-0.5)
    for j in range(20):
        x, z = R.uniform(-2785.6, -2778.6), R.uniform(2134.4, 2143)
        if inner.contains(Point(x, z)): leaves(x, z, ty - 0.08, 1.05, 0.34, 34, R.choice(((0x6f8f56, 0x87a368, 0x9db577), (0x7e9a60, 0xc58a5c, 0xd9a86a), (0x6f8f56, 0x8f7fc0, 0xa895d4), (0xb9705e, 0x8fa565, 0xd39a78))))
    # low platforms of two steps each along the folds of the ground, the big pots on them
    def platform(a, b, side, w, tops, pots, col, cols):
        L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); o = (-d[1] * side, d[0] * side)
        for s, (o0, o1, drop) in enumerate(((0.0, w, 0.0), (w, w + 0.5, 0.17))):
            P = lambda e, f, y: (*PL.uv((a[0] + d[0] * e + o[0] * f, a[1] + d[1] * e + o[1] * f)), y); y0, y1 = tops[0] - drop, tops[1] - drop; ends = (0.5 * s, L - 0.4 * s); Y = [y0 + (y1 - y0) * e / L for e in ends]
            k.face('concrete', [P(ends[0], o0, Y[0]), P(ends[1], o0, Y[1]), P(ends[1], o1, Y[1]), P(ends[0], o1, Y[0])], 0xcfc9c0, (0, 0, 1)); k.face('concrete', [P(ends[0], o1, Y[0]), P(ends[1], o1, Y[1]), P(ends[1], o1, Y[1] - 0.8), P(ends[0], o1, Y[0] - 0.8)], 0xb5b0a8, (o[0], o[1], 0))
            for e, sg in ((ends[0], -1), (ends[1], 1)): t = Y[0] if sg < 0 else Y[1]; k.face('concrete', [P(e, o0, t), P(e, o1, t), P(e, o1, t - 0.8), P(e, o0, t - 0.8)], 0xb5b0a8, (d[0] * sg, d[1] * sg, 0))
            if not s: k.face('concrete', [P(0, 0, Y[0]), P(L, 0, Y[1]), P(L, 0, Y[1] - 0.8), P(0, 0, Y[0] - 0.8)], 0xb5b0a8, (-o[0], -o[1], 0))
        for e, h in pots:
            x, z = a[0] + d[0] * e + o[0] * w * 0.5, a[1] + d[1] * e + o[1] * w * 0.5; y = tops[0] + (tops[1] - tops[0]) * e / L; u, v = PL.uv((x, z)); r = h * 0.42
            k.lathe('concrete', u, v, [(r * 0.62, y), (r * 0.66, y + 0.04), (r, y + h), (r * 0.88, y + h), (r * 0.86, y + h - 0.08)], col, 14); leaves(x, z, y + h - 0.06, r * 1.25, h * 0.5, 44, cols)
    platform((-2760.6, 2158.6), (-2751.4, 2170.6), 1, 1.0, (g(-2759.6, 2158.4) + 0.12, g(-2752.0, 2168.0) + 0.55), ((12.4, 1.15), (14.2, 0.85)), 0xc4524c, (0x7e9a60, 0x9db577, 0xd98a9a, 0xf0d9d2))
    platform((-2768.6, 2171.0), (-2778.6, 2161.6), 1, 0.9, (g(-2769.0, 2170.6) + 0.45, g(-2778.0, 2161.8) + 0.2), ((1.0, 0.95), (2.6, 0.75)), 0x4d4650, (0x7e9a60, 0xa895d4, 0xc9b8e6, 0x9db577))
    # light masts: slim poles leaning a little, spots in twos up them
    for j, (x, z) in enumerate(((-2824.6, 2141.3), (-2813.0, 2142.9), (-2789.6, 2146.7), (-2778.3, 2148.6), (-2767.0, 2150.2), (-2755.4, 2152.4))):
        u, v = PL.uv((x, z)); y = g(x, z); k.lathe('metal', u, v, [(0.13, y - 0.1), (0.11, y + 1.6), (0.09, y + 5), (0.06, y + 10.4)], 0x4a4a52, 8)
        for h, sg in ((9.9, 1), (9.2, -1), (8.4, 1), (7.0, -1)):
            a = 0.6 + j * 0.9 + (0 if sg > 0 else 2.6); c, s = math.cos(a), math.sin(a); k.bar('metal', (u, v, y + h), (u + 0.3 * c, v + 0.3 * s, y + h - 0.02), 0.04, 0.04, 0x4a4a52)
            k.bar('metal', (u + 0.24 * c, v + 0.24 * s, y + h + 0.08), (u + 0.42 * c, v + 0.42 * s, y + h - 0.2), 0.15, 0.15, 0x4a4a52); k.face('lamp', [(u + 0.42 * c + e * -s * 0.06 + 0.012 * c, v + 0.42 * s + e * c * 0.06 + 0.012 * s, y + h - 0.2 + f * 0.05) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0xffe9b8, (c, s, -0.6), lit=True)
    # flagpoles inside the east edge, the hoops for bicycles outside it, its low edge stone, a bin
    L = math.dist(*EAST); d = ((EAST[1][0] - EAST[0][0]) / L, (EAST[1][1] - EAST[0][1]) / L); o = (-d[1], d[0]); E = lambda s, f: (EAST[0][0] + d[0] * s - o[0] * f, EAST[0][1] + d[1] * s - o[1] * f)
    for i in range(12):
        a, b = L * i / 12, L * (i + 1) / 12
        P = [(E(s, f), h) for s, f, h in ((a, 0, 0.17), (b, 0, 0.17), (b, 0.42, 0.17), (a, 0.42, 0.17))]; q = [(*PL.uv(p), max(g(*p), g(*E(s, 0)), g(*E(s, -0.4))) + h) for (p, h), s in zip(P, (a, b, b, a))]
        k.face('concrete', q, 0xcfc9c0, (0, 0, 1)); k.face('concrete', [q[2], q[3], (*q[3][:2], q[3][2] - 0.7), (*q[2][:2], q[2][2] - 0.7)], 0xb5b0a8, (-o[0], -o[1], 0)); k.face('concrete', [q[0], q[1], (*q[1][:2], q[1][2] - 0.4), (*q[0][:2], q[0][2] - 0.4)], 0xb5b0a8, (o[0], o[1], 0))
    FLAGS = ((0x4f7fd0, 0x2f2f36, 0xf2f0ec), (0xf0efe9, 0x7fa86a, 0xf0efe9), (0x5b86c9, 0xf0cf62, 0x5b86c9), (0xb9605e, 0xf0efe9, 0xb9605e), (0x4f7fd0, 0x2f2f36, 0xf2f0ec))
    for j in range(5):
        x, z = E(9.5 + j * 3.6, -1.1); u, v = PL.uv((x, z)); y = g(x, z); k.lathe('metal', u, v, [(0.16, y), (0.14, y + 0.25), (0.06, y + 0.35), (0.05, y + 4.5), (0.035, y + 9.0), (0.05, y + 9.03), (0.0, y + 9.1)], 0x6a6b72, 8)
        W = lambda s, t: (u + 0.05 + 1.9 * s * 0.94, v + 1.9 * s * 0.25 + 0.14 * math.sin(s * 5.2 + j) * s, y + 8.85 - 1.2 * t - 0.16 * s * s + 0.03 * math.sin(s * 7 + j * 2))
        for t in range(3):
            for s in range(5): k.face('sheet', [W(s / 5, t / 3), W((s + 1) / 5, t / 3), W((s + 1) / 5, (t + 1) / 3), W(s / 5, (t + 1) / 3)], FLAGS[j][t], (0.2, -1, 0))
    for j in range(9):
        p, q = E(6.0 + j * 1.9, 1.15), E(6.0 + j * 1.9, 2.0); (u, v), (u1, v1) = PL.uv(p), PL.uv(q); y = max(g(*p), g(*q)); h = y + 0.82
        k.tube('metal', [(u, v, y - 0.4), (u, v, h - 0.12), (u + (u1 - u) * 0.06, v + (v1 - v) * 0.06, h - 0.03), (u + (u1 - u) * 0.16, v + (v1 - v) * 0.16, h), (u + (u1 - u) * 0.84, v + (v1 - v) * 0.84, h), (u + (u1 - u) * 0.94, v + (v1 - v) * 0.94, h - 0.03), (u1, v1, h - 0.12), (u1, v1, y - 0.4)], 0.032, 0x55575e, 6)
    # benches of dark boards, their backs to the bed and to the border
    for x, z, a in ((-2776.2, 2137.5, 1.72), (-2775.7, 2141.2, 1.72), (-2790.0, 2165.9, -3.0), (-2784.2, 2166.7, -3.0), (-2829.0, 2131.0, 0.14), (-2822.6, 2132.0, 0.14)):
        u, v = PL.uv((x, z)); y = g(x, z) + 0.04; c, s = math.cos(a), math.sin(a); P = lambda e, f, h: (u + e * c - f * s, v + e * s + f * c, y + h)
        for f in (-0.16, 0.0, 0.16): k.bar('wood', P(-0.95, f, 0.44), P(0.95, f, 0.44), 0.13, 0.045, 0x5e5450)
        for h, f in ((0.62, -0.25), (0.78, -0.29)): k.bar('wood', P(-0.95, f, h), P(0.95, f, h), 0.05, 0.12, 0x5e5450)
        for e in (-0.75, 0.75): k.bar('metal', P(e, 0.2, 0.0), P(e, 0.2, 0.42), 0.05, 0.05, IRON); k.bar('metal', P(e, -0.2, 0.0), P(e, -0.31, 0.84), 0.05, 0.05, IRON); k.bar('metal', P(e, -0.22, 0.4), P(e, 0.22, 0.4), 0.05, 0.04, IRON)
    # bollards along the kerbs of the street
    KE = [(-2794.6, 2133.4), (-2796.1, 2141.0), (-2797.3, 2148.3), (-2798.4, 2155.5), (-2799.6, 2162.6)]
    for (a, b) in zip(KE, KE[1:]):
        for t in (0.15, 0.65): x, z = a[0] + (b[0] - a[0]) * t + 0.62, a[1] + (b[1] - a[1]) * t; u, v = PL.uv((x, z)); y = g(x, z) + 0.06; k.lathe('metal', u, v, [(0.1, y), (0.1, y + 0.74), (0.105, y + 0.75), (0.105, y + 0.82), (0.1, y + 0.83), (0.1, y + 0.9), (0.08, y + 0.92)], 0x5a5b63, 10)
    # the open book one sits on: a bench with a tall board of cut-out steel
    x, z = -2786.8, 2150.6; u, v = PL.uv((x, z)); y = g(x, z) + 0.04; a = -0.55; c, s = math.cos(a), math.sin(a); P = lambda e, f, h: (u + e * c - f * s, v + e * s + f * c, y + h)
    k.bar('wood', P(-0.8, 0.2, 0.42), P(0.8, 0.2, 0.42), 0.55, 0.08, 0x3f3b40); k.bar('metal', P(0.0, -0.25, 0.3), P(0.0, -0.55, 1.45), 1.7, 0.1, 0x4a464c); k.bar('sheet', P(0.0, -0.17, 0.36), P(0.0, -0.46, 1.44), 1.6, 0.04, 0xe9e4da)
    for e in (-0.6, 0.6): k.bar('metal', P(e, 0.35, 0.0), P(e, 0.35, 0.4), 0.09, 0.3, 0x3f3b40); k.bar('metal', P(e, -0.3, 0.0), P(e, -0.3, 0.4), 0.09, 0.3, 0x3f3b40)
    k.shade(1.0, 24, 0.7, others=()); PL.save({'plats': k})


# ------------------------------------------------------------------ the stone bridge (kivisild) over the Vigala: rough limestone parapets with
# a smooth concrete foot to the road, broad flat stones on top; and the steel arches of the two footbridges beside it
LIME = (0xcdc3b2, 0xc2b8a8, 0xd6cdbd, 0xb9b0a2, 0xc9bba6)


def sild():
    PL = place.Place('sild', (-2747.0, 1872.0), 60.0); k = Kit(PL.y0, 41); R = k.rnd
    top = lambda t: 60.24 - 0.72 * (t - 0.5) ** 2                                # the deck's top along a parapet (asked of the game)
    for a, b, side in (((-2753.8, 1859.1), (-2751.75, 1884.9), 1), ((-2745.65, 1858.7), (-2743.7, 1884.9), -1)):          # (side: which way the road lies)
        L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); o = (d[1] * side, -d[0] * side); A = PL.uv(a)
        P = lambda s, f, y: (A[0] + d[0] * s + o[0] * f, A[1] + d[1] * s + o[1] * f, y)
        def stone(s0, s1, f, sg, y0, y1, col, part='stone', e=0.022, out=0.0):
            """One stone's rough face at f, its edges eased back into the joint."""
            q = f + sg * (0.02 + out); r = f - sg * 0.035; j = lambda: (R.random() - 0.5) * 0.05
            F = [(s0 + e + j() * 0.4, y0 + e), (s1 - e + j() * 0.4, y0 + e), (s1 - e + j() * 0.4, y1 - e + j() * 0.3), (s0 + e + j() * 0.4, y1 - e + j() * 0.3)]; B = [(s0, y0), (s1, y0), (s1, y1), (s0, y1)]; w = [q + sg * j() * 0.7 for _ in F]
            k.face(part, [P(x, g_, y) for (x, y), g_ in zip(F, w)], col, (o[0] * sg, o[1] * sg, 0))
            for i, n in enumerate(((0, 0, -1), (d[0], d[1], 0), (0, 0, 1), (-d[0], -d[1], 0))): i2 = (i + 1) % 4; k.face(part, [P(F[i][0], w[i], F[i][1]), P(F[i2][0], w[i2], F[i2][1]), P(B[i2][0], r, B[i2][1]), P(B[i][0], r, B[i][1])], dim(col, 0.8), (n[0] + o[0] * sg * 0.3, n[1] + o[1] * sg * 0.3, n[2]))
        n = 13
        for i in range(n):                                                  # the mortar behind the stones; the concrete foot to the road
            s0, s1 = L * i / n, L * (i + 1) / n; y0, y1 = top(i / n), top((i + 1) / n)
            for f, sg in ((0.27, 1), (-0.27, -1)): k.face('plaster', [P(s0, f, y0 - 0.2), P(s1, f, y1 - 0.2), P(s1, f, y1 + 0.86), P(s0, f, y0 + 0.86)], 0x8d857a, (o[0] * sg, o[1] * sg, 0))
            if 0 < i < n - 1:
                c = R.choice((0xb9b5ad, 0xc0bbb3, 0xb3afa8)); k.face('concrete', [P(s0, 0.4, y0 - 0.1), P(s1, 0.4, y1 - 0.1), P(s1, 0.36, y1 + 0.42), P(s0, 0.36, y0 + 0.42)], c, (o[0], o[1], 0.1)); k.face('concrete', [P(s0, 0.36, y0 + 0.42), P(s1, 0.36, y1 + 0.42), P(s1, 0.28, y1 + 0.46), P(s0, 0.28, y0 + 0.46)], c, (0, 0, 1))
                k.face('concrete', [P(s0, 0.4, y0 + 0.07), P(s1, 0.4, y1 + 0.07), P(s1, 0.62, y1 + 0.05), P(s0, 0.62, y0 + 0.05)], 0xa9a59d, (0, 0, 1)); k.face('concrete', [P(s0, 0.62, y0 + 0.05), P(s1, 0.62, y1 + 0.05), P(s1, 0.62, y1 - 0.1), P(s0, 0.62, y0 - 0.1)], 0xa09c95, (o[0], o[1], 0))
        for f, sg, rows_ in ((0.27, 1, (0.0, 0.22, 0.42, 0.63, 0.86)), (-0.27, -1, (-0.2, 0.04, 0.24, 0.44, 0.63, 0.86))):
            for c, (lo, hi) in enumerate(zip(rows_, rows_[1:])):
                s = 0.0
                while s < L - 0.05:
                    w = R.uniform(0.34, 0.95); e = L if L - s - w < 0.3 else s + w; m = (s + e) / 2
                    if sg < 0 or hi > 0.46 or m < L / n or m > L - L / n: t = top(m / L); stone(s, e, f, sg, t + lo + R.uniform(-0.012, 0.012), t + hi - 0.018, R.choice(LIME), out=R.uniform(0, 0.045))
                    s = e + 0.02
        for e, sg in ((0.0, -1), (L, 1)):                                    # the ends
            t = top(0 if sg < 0 else 1)
            for lo, hi in zip((0.0, 0.22, 0.42, 0.63), (0.2, 0.4, 0.61, 0.85)):
                m = R.uniform(-0.1, 0.1)
                for f0, f1 in ((-0.29, m - 0.01), (m + 0.01, 0.29)): c = R.choice(LIME); x = e + sg * R.uniform(0.0, 0.05); k.face('stone', [P(x, f0, t + lo), P(x, f1, t + lo), P(x, f1, t + hi), P(x, f0, t + hi)], c, (d[0] * sg, d[1] * sg, 0))
        s = -0.06
        while s < L:                                                         # the stones on top
            w = R.uniform(0.6, 1.25); e = L + 0.06 if L - s - w < 0.45 else s + w; t = [top(min(max(q / L, 0), 1)) + 0.86 + R.uniform(-0.008, 0.012) for q in (s, e)]; c = R.choice(LIME); h = R.uniform(0.09, 0.12); f0, f1 = -0.35 - R.uniform(0, 0.03), 0.35 + R.uniform(0, 0.03); e1 = e - 0.012
            Q = [(s, f0), (e1, f0), (e1, f1), (s, f1)]; I = [(s + 0.02, f0 + 0.03), (e1 - 0.02, f0 + 0.03), (e1 - 0.02, f1 - 0.03), (s + 0.02, f1 - 0.03)]; y = (t[0], t[1], t[1], t[0]); k.face('stone', [P(*q, y_ + h) for q, y_ in zip(I, y)], mixed(c, 0xd9d3c8, 0.4), (0, 0, 1))
            for i, nn in enumerate(((-o[0], -o[1], 0), (d[0], d[1], 0), (o[0], o[1], 0), (-d[0], -d[1], 0))):
                j = (i + 1) % 4; k.face('stone', [P(*Q[i], y[i]), P(*Q[j], y[j]), P(*Q[j], y[j] + h - 0.03), P(*Q[i], y[i] + h - 0.03)], dim(c, 0.92), nn); k.face('stone', [P(*Q[i], y[i] + h - 0.03), P(*Q[j], y[j] + h - 0.03), P(*I[j], y[j] + h), P(*I[i], y[i] + h)], c, (nn[0], nn[1], 1))
            s = e
        m = P(-0.35 if side > 0 else L + 0.35, 0.1, 0); t = top(0 if side > 0 else 1) - 0.1        # the red and white plate before the end one meets
        for i in range(6): y = t + 0.12 + i * 0.14; k.box('metal', m[0] - 0.13, m[0] + 0.13, m[1] - 0.02, m[1] + 0.02, y, y + 0.14, 0xc0504c if i % 2 else 0xf0eeea)
    # the footbridges: a steel arch each side, its hangers, the timber beam under the walk
    STEEL, TIMB = 0xa9b8ae, 0x8a5f48
    for a, b, hw, y in (((-2768.0, 1858.6), (-2766.2, 1887.4), 1.8, 59.76), ((-2727.0, 1858.8), (-2724.2, 1885.4), 2.3, 59.83)):
        L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); o = (-d[1], d[0]); A = PL.uv(a); s0, s1 = 2.4, L - 2.4
        for sg in (-1, 1):
            P = lambda s, f, h: (A[0] + d[0] * s + o[0] * f * sg, A[1] + d[1] * s + o[1] * f * sg, y + h); H = lambda s: -1.1 + 2.5 * (1 - (2 * (s - s0) / (s1 - s0) - 1) ** 2); f = hw + 0.32; n = 20
            for i in range(n):
                p, q = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n; h0, h1 = H(p), H(q)
                for (f0, a0), (f1, a1), nn in (((f, 0.14), (f + 0.22, 0.14), (0, 0, 1)), ((f, -0.14), (f + 0.22, -0.14), (0, 0, -1)), ((f, -0.14), (f, 0.14), (-o[0] * sg, -o[1] * sg, 0)), ((f + 0.22, -0.14), (f + 0.22, 0.14), (o[0] * sg, o[1] * sg, 0))):
                    k.face('metal', [P(p, f0, h0 + a0), P(q, f0, h1 + a0), P(q, f1, h1 + a1), P(p, f1, h0 + a1)], STEEL, nn)
            for i in range(1, 12):
                s = s0 + (s1 - s0) * i / 12; h = H(s)
                if abs(h) > 0.25: k.tube('metal', [P(s, f + 0.1, min(h, -0.2)), P(s, f + 0.1, max(h, -0.2))], 0.022, STEEL, 5)
            k.bar('wood', P(0.4, f - 0.1, -0.24), P(L - 0.4, f - 0.1, -0.24), 0.14, 0.42, TIMB)
    k.shade(0.7, 24, 0.75); PL.save({'sild': k})


# ------------------------------------------------------------------ the railway station, Jaama 1: red brick with pale yellow brick round every
# opening and up every corner, dark tiles, brackets under the gables, the platform's roof on its timber posts
RB, YB, ROOF, WOODR = 0xa94f3c, 0xf0e0b0, 0x4f4a4c, 0x8a4636


def toothed(f, s, side, y0, y1, w=0.2, h=0.15, p=0.03):
    """Pale bricks up an edge, long and short in turn."""
    n = max(2, round((y1 - y0) / h)); h = (y1 - y0) / n
    for i in range(n): a = w if i % 2 else w * 0.62; f.box('plaster', *sorted((s, s + side * a)), 0, p, y0 + h * i + 0.006, y0 + h * (i + 1) - 0.006, dim(YB, 0.95 + 0.06 * (i * 5 % 4) / 3), 'b')


def swin(f, s, w, y0, y1, door=False, **o):
    """A tall window under a low brick arch, pale bricks round it."""
    rise = 0.14
    if door: o_ = f.door(s, w, y0, y1, 'seg', rise, col=0x9a9da0, frame=0x9a9da0, kind='glass', light=0.27, depth=0.2)
    else: o_ = f.win(s, w, y0, y1, panes=(2, 3), head='seg', rise=rise, frame=0xf4f3f0, trans=0.7, depth=0.18, sill=0x8a4a40, **o)
    for e in (-1, 1): toothed(f, s + e * w / 2, e, y0 + (0.95 if door else 0.0), y1 - rise + 0.04)
    n = max(6, round(w / 0.115))
    for i in range(n):
        a, b = (i + 0.06) / n, (i + 0.94) / n; X = lambda t: s + (t - 0.5) * (w + 0.34); Y = lambda t: y1 - rise * 4 * (t - 0.5) ** 2 + 0.01
        c = dim(YB, 0.94 + 0.07 * (i * 3 % 4) / 3)
        f.quad('plaster', [(X(a), 0.035, Y(a)), (X(b), 0.035, Y(b)), (X(b), 0.035, Y(b) + 0.3), (X(a), 0.035, Y(a) + 0.3)], c, f.dirs()[0]); f.quad('plaster', [(X(a), 0, Y(a) + 0.3), (X(b), 0, Y(b) + 0.3), (X(b), 0.035, Y(b) + 0.3), (X(a), 0.035, Y(a) + 0.3)], c, (0, 0, 1))
    return o_


def bracket(f, s, y, out, col=WOODR):
    """A carved timber bracket under a gable's roof."""
    k = f.k; k.bar('wood', f.P(s, 0.0, y), f.P(s, out, y), 0.09, 0.13, col); k.bar('wood', f.P(s, 0.02, y - 0.62), f.P(s, out * 0.72, y - 0.05), 0.08, 0.1, dim(col, 0.92))


def jaam():
    PL = place.Place('jaam', (-546.0, 3318.0), 61.95); k = Kit(PL.y0, 33); G = 61.95; k.metal = 1
    W = walls('0_6', 6176, -546, 3319); keep = None
    for i, (a, b, T) in enumerate(W):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); n = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L); hi = max(y for _, y in T)
        near = lambda x, z, r=0.8: math.hypot(m[0] - x, m[1] - z) < r
        if near(-552.77, 3308.15, 0.3): continue                          # (a hand's step in the laser's gable)
        if near(-549.7, 3306.7): b, T, L = (a[0] - 0.8443 * 13.2, a[1] + 0.5359 * 13.2), [(0, T[0][1]), (6.75, hi), (13.2, G + 3.95)], 13.2      # (the gable whole: its half over the low end's roof too)
        f = PL.front(k, a, b, T, RB, part='brick', seed=60 + i, proud=0.02, cut=False, lit=0.35); g = min(f.yg(0.2), f.yg(L - 0.2)); gable = hi - G > 6 and L > 6; porch = near(-553.25, 3324.05)
        y0, y1 = G + 0.98, G + 2.95; q = []
        if near(-555.9, 3315.4): q = [6.2, 8.05, 9.9, 11.75]                 # the street's side, south of the porch
        elif near(-547.4, 3328.8): q = [1.5, 3.8, 6.1, 8.5]
        elif near(-556.7, 3308.1): q = [1.7, ('d', 4.6)]                     # the low south end with a door
        elif near(-549.7, 3306.7): q = []                                    # the gable over it
        elif near(-539.05, 3329.5): q = [3.3, 9.6]
        elif near(-540.1, 3315.4, 2): q = [1.7, ('d', 4.6), 7.4, 10.2, ('d', 13.0), 15.8, 18.6, ('d', 21.4), 23.6]
        elif porch: q = [('d', 1.95)]
        elif L > 2.2: q = [L / 2]
        for s in q:
            if isinstance(s, tuple) and (porch or s[1] in (4.6, 13.0) and L > 20): f.cut(s[1], 2.8 if porch else 2.9, 61.7, 62.12 + 2.75, depth=0.25, reveal=RB, floor=False)     # (open: the rooms behind are jaamin.py's)
            elif isinstance(s, tuple): swin(f, s[1], 1.15 if not porch else 1.35, g + 0.16, G + 2.75, door=True); f.box('concrete', s[1] - 0.95, s[1] + 0.95, 0, 1.0, g - 0.3, g + 0.15, 0xaaa69e, '')
            else: swin(f, s, 1.0, y0, y1)
        f.band(0, L, G + 0.84, 0.14, 0.05, YB, 'plaster')
        if gable:
            s = L * 0.5 if not near(-549.7, 3306.7) else 6.1
            f.win(s, 1.35, G + 4.35, G + 5.45, panes=(3, 2), frame=0xf4f3f0, sill=0x8a4a40, depth=0.16)
            for j in range(9): f.box('plaster', s - 0.85 + j * 0.19, s - 0.85 + j * 0.19 + 0.175, 0, 0.03, G + 5.47, G + 5.7, dim(YB, 0.95 + 0.05 * (j % 3) / 2), 'b')
        # the corners, up to the eaves; the walls' foot
        for s, e in ((0, 1), (L, -1)):
            if L > 1.5 and not (near(-549.7, 3306.7)): toothed(f, s, e, G + 0.98, f.topat(min(L - 0.05, max(0.05, s))) - 0.12, 0.26)
        f.plinth(0.2, 0xa59c90, part='concrete'); f.done()
        if L > 9: f.pipe(0.5, g + 0.1, min(T[0][1], T[-1][1]) - 0.05, 0x4a4648); f.pipe(L - 0.5, g + 0.1, min(T[0][1], T[-1][1]) - 0.05, 0x4a4648)
        if gable or porch:
            verge(f, 0.75 if gable else 0.62, ROOF, 0.18, soff=WOODR)
            for s in ((1.0, L * 0.3, L * 0.7, L - 1.0) if gable else (0.35, L - 0.4)): bracket(f, s, f.topat(s) - 0.3, 0.68 if gable else 0.55)
            if porch: f.lantern(1.95, G + 3.25, 0x3a3437)
    PL.house(6176, -546, 3319, RB, hide=True)
    M.roof(k, 6176, -546, 3319, PL.o, ROOF, r=30, over=0.5, ridge=0x5a5557, gut=0x4a4648, lift=0.06)
    # the vent on the ridge, the chimney
    c = PL.uv((-550.35, 3314.9)); k.box('brick', c[0] - 0.4, c[0] + 0.4, c[1] - 0.4, c[1] + 0.4, G + 6.0, G + 8.0, RB); k.box('concrete', c[0] - 0.47, c[0] + 0.47, c[1] - 0.47, c[1] + 0.47, G + 8.0, G + 8.12, 0x9a948c)
    # the platform's roof along the track side: sheets on timber frames, open to the rails
    A, t = (-533.45, 3326.0), (-0.53381, -0.84560); o = (-t[1], t[0]); P = lambda s, d, y: (*PL.uv((A[0] + t[0] * s + o[0] * d, A[1] + t[1] * s + o[1] * d)), G + y)
    R = lambda d: 3.72 + d * 0.145
    for i in range(20):
        s0, s1 = 25.0 * i / 20, 25.0 * (i + 1) / 20; c = dim(ROOF, 0.96 + 0.09 * (i * 7 % 5) / 4)
        k.face('plaster', [P(s0, 0.35, R(0.35)), P(s1, 0.35, R(0.35)), P(s1, 4.3, R(4.3)), P(s0, 4.3, R(4.3))], c, (0, 0, 1)); k.face('boards', [P(s0, 0.35, R(0.35) - 0.12), P(s1, 0.35, R(0.35) - 0.12), P(s1, 4.3, R(4.3) - 0.12), P(s0, 4.3, R(4.3) - 0.12)], 0x9a5a48, (0, 0, -1))
    for d, w in ((4.3, 1), (0.35, -1)): k.face('wood', [P(0, d, R(d) - 0.2), P(25, d, R(d) - 0.2), P(25, d, R(d) + 0.04), P(0, d, R(d) + 0.04)], WOODR, (o[0] * w, o[1] * w, 0))
    for s, w in ((0, -1), (25, 1)): k.face('wood', [P(s, 0.35, R(0.35) - 0.2), P(s, 4.3, R(4.3) - 0.2), P(s, 4.3, R(4.3) + 0.04), P(s, 0.35, R(0.35) + 0.04)], WOODR, (t[0] * w, t[1] * w, 0))
    for i in range(6):
        s = 1.2 + 4.52 * i
        k.bar('wood', P(s, 3.1, -0.3), P(s, 3.1, R(3.1) - 0.15), 0.16, 0.16, WOODR); k.bar('wood', P(s, 0.05, R(0) - 0.2), P(s, 4.25, R(4.25) - 0.2), 0.1, 0.16, WOODR)
        for e in (-1, 1): k.bar('wood', P(s, 3.1 + e * 0.05, 2.75), P(s, 3.1 + e * 0.95, R(3.1 + e * 0.95) - 0.22), 0.09, 0.1, WOODR); k.bar('wood', P(s + e * 0.05, 3.1, 2.9), P(s + e * 0.9, 3.1, R(3.1) - 0.2), 0.09, 0.1, WOODR)
        k.box('concrete', *(lambda q: (q[0] - 0.17, q[0] + 0.17, q[1] - 0.17, q[1] + 0.17))(P(s, 3.1, 0)), G - 0.4, G + 0.22, 0xaaa69e)
    k.bar('wood', P(0.1, 3.1, R(3.1) - 0.2), P(24.9, 3.1, R(3.1) - 0.2), 0.1, 0.18, WOODR)
    for s in (3.4, 12.6, 21.8):                                       # benches under it
        for d, y in ((0.55, 0.45), (0.75, 0.45), (0.95, 0.45)): k.bar('wood', P(s, d, y), P(s + 1.9, d, y), 0.15, 0.05, 0xb08a5c)
        for e in (0.2, 1.7): k.bar('metal', P(s + e, 0.75, 0.0), P(s + e, 0.75, 0.43), 0.4, 0.05, IRON)
    # the flower tubs by the porch
    for x, z in ((-556.1, 3322.6), (-554.2, 3326.1)):
        u, v = PL.uv((x, z)); g = M.ground(x, z); k.lathe('concrete', u, v, [(0.42, g - 0.05), (0.47, g + 0.5), (0.4, g + 0.5), (0.38, g + 0.42)], 0xa9a59c, 12)
        for j in range(46):
            r, a = 0.42 * math.sqrt((j + 0.5) / 46), j * 2.4; h = g + 0.5 + 0.24 * (1 - (r / 0.45) ** 2) + 0.05 * math.sin(j * 5.0); c = 0xf2b84a if j % 3 else 0x6f8f56
            q = [(u + r * math.cos(a) + 0.065 * math.cos(b), v + r * math.sin(a) + 0.065 * math.sin(b), h + 0.02 * math.cos(b + j)) for b in (0, 1.57, 3.14, 4.71)]; k.face('sheet', q, c, (0.1 * math.cos(a), 0.1 * math.sin(a), 1))
    k.shade(1.3, 28, 0.72); PL.save({'maja': k})


if __name__ == '__main__':
    for name in sys.argv[1:] or ('kultuur', 'valjak', 'sild', 'jaam'): globals()[name]()
