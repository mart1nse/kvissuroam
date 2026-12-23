"""Tapa's houses that Martin sent street pictures of, made in Blender over the map's own (23 Dec 2026: "Üleviste 10 housmore
detailed perhaps ... The apt buildings to the north of thre railway station and every other house in finer detail that you see
in pics"), with Tallinn's toolbox (tools/tln/blender: fronts.py, place.py, parts.py).

    /path/to/python-with-bpy tools/tapa/blender/houses.py [uleviste] [valve] ...

-> public/data/tln/bake/tapa-<name>.bin and its line in src/world/tln/remaster.json (set down by src/world/tln/remaster.js on a
page with ?fin=1, the map's own house hidden under it). Every wall is a wall of the map's house, its heights the laser flight's;
what is on it read off his pictures and the Land Board's slanted air photographs (neither ever in the repo). What a car meets
stays the map's. SEC=<folder>: the map squares to read, when they are not in the map yet.
"""
import math
import os
import sys
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'tln', 'blender'))
import mapdata as M                                               # noqa: E402
import place                                                      # noqa: E402
from parts import Kit, dim, mixed                                 # noqa: E402,F401
from shapely.geometry import LineString, Polygon                  # noqa: E402
from shapely.ops import unary_union                               # noqa: E402

M.SEC = os.environ.get('SEC', M.SEC)
WHITE, PVC, IRON, ZINC = 0xf1ece0, 0xf4f4f1, 0x35333a, 0xb4b8b8


def walls(base, x, z, r=60):
    """A house's walls on the ground, longest first: [(a, b, length)...], a to the left from outside."""
    Q, N, K = M.house(base, x, z, r); g = defaultdict(list); out = []
    for q, n in zip(Q[K != 1], N[K != 1]):
        l = math.hypot(n[0], n[2])
        if l < 0.9: continue
        n0, n1 = n[0] / l, n[2] / l; d = float((q[:, 0] * n0 + q[:, 2] * n1).mean())
        for k in g:
            if k[0] * n0 + k[1] * n1 > 0.998 and abs(k[2] - d) < 0.12: g[k].append(q); break
        else: g[(n0, n1, d)].append(q)
    lo = Q[..., 1].min() + 2.5
    for (n0, n1, d), T in g.items():
        t = (n1, -n0); U = unary_union([Polygon([(p[0] * t[0] + p[2] * t[1], p[1]) for p in q]).buffer(0.01) for q in T])
        for u in getattr(U, 'geoms', [U]):
            a, y0, b, _ = u.bounds
            if b - a > 0.3 and y0 < lo: out.append(((n0 * d + t[0] * a, n1 * d + t[1] * a), (n0 * d + t[0] * b, n1 * d + t[1] * b), b - a))
    return sorted(out, key=lambda w: -w[2])


def corner(W, z):
    """The two corners of a house's four long walls that lie furthest to the south (z 1) or the north (-1)."""
    c = []
    for w in W[:4]:
        for p in w[:2]:
            if not any(math.hypot(p[0] - q[0], p[1] - q[1]) < 0.6 for q in c): c.append(p)
    return sorted(c, key=lambda p: -z * p[1])[:2]


def facing(W, x, z, k=0.5):
    """The longest of the walls that look towards (x, z), a way over the ground (east 1, 0; south 0, 1)."""
    l = math.hypot(x, z); f = lambda w: (-(w[1][1] - w[0][1]) * x + (w[1][0] - w[0][0]) * z) / (w[2] * l)
    return next(w for w in W if f(w) > 1 - k)


def sheets(k, PL, base, x, z, col, r=60, keep=None, pitch=0.62, over=0.35, gut=0x4c4a50, ridge=None):
    """The map's roof in sheet metal: its planes with their eaves (mapdata.roof), a rib every `pitch` m up the slope, a flat strip on its ridges and hips."""
    P = M.roof(k, base, x, z, PL.o, col, part='plaster', r=r, over=over, ridge=None, gut=gut, keep=keep)
    for n, d, u in P:
        if n[1] > 0.985: continue
        l = math.hypot(n[0], n[2]); up, al = (-n[0] / l, -n[2] / l), (-n[2] / l, n[0] / l); Y = lambda px, pz: (d - n[0] * px - n[2] * pz) / n[1] + 0.085
        T = [q[0] * al[0] + q[1] * al[1] for q in u.exterior.coords]; c = u.centroid; m0 = c.x * al[0] + c.y * al[1]; t = math.ceil(min(T) / pitch) * pitch
        while t < max(T):
            o = (c.x + al[0] * (t - m0), c.y + al[1] * (t - m0)); I = LineString([(o[0] - up[0] * 40, o[1] - up[1] * 40), (o[0] + up[0] * 40, o[1] + up[1] * 40)]).intersection(u); t += pitch
            for g in getattr(I, 'geoms', [I]):
                if g.is_empty or g.length < 0.4: continue
                p, q = g.coords[0], g.coords[-1]; w = 0.03
                k.face('metal', [(e[0] + al[0] * s * w - PL.o[0], e[1] + al[1] * s * w - PL.o[1], Y(*e)) for e, s in ((p, -1), (p, 1), (q, 1), (q, -1))], dim(col, 1.16), (n[0], n[2], n[1]))
    return P


def hips(k, PL, lines, col, w=0.2, lift=0.13):
    """The bent strips over a roof's ridge and hips: lines [((x, z, y), (x, z, y))...]."""
    for a, b in lines:
        l = math.dist(a[:2], b[:2]); s = (-(b[1] - a[1]) / l * w, (b[0] - a[0]) / l * w); A, B = PL.uv(a), PL.uv(b)
        for e in (-1, 1): k.face('metal', [(*A, a[2] + lift), (*B, b[2] + lift), (B[0] + s[0] * e, B[1] + s[1] * e, b[2] + lift - 0.08), (A[0] + s[0] * e, A[1] + s[1] * e, a[2] + lift - 0.08)], col, (s[0] * e, s[1] * e, 1))


def ribs(k, PL, T, al, Y, col, pitch, w=0.03, lift=0.0):
    """Standing seams up a roof plane: T its outline on the map (shapely), al the way along its eaves, Y(x, z) its height."""
    up = (-al[1], al[0]); ts = [q[0] * al[0] + q[1] * al[1] for q in T.exterior.coords]; c = T.centroid; m0 = c.x * al[0] + c.y * al[1]
    n = max(1, round((max(ts) - min(ts)) / pitch)); step = (max(ts) - min(ts)) / n
    e = 0.5; gx, gz = (Y(c.x + e, c.y) - Y(c.x - e, c.y)), (Y(c.x, c.y + e) - Y(c.x, c.y - e))
    for i in range(1, n):
        t = min(ts) + step * i; o = (c.x + al[0] * (t - m0), c.y + al[1] * (t - m0))
        I = LineString([(o[0] - up[0] * 60, o[1] - up[1] * 60), (o[0] + up[0] * 60, o[1] + up[1] * 60)]).intersection(T)
        for g in getattr(I, 'geoms', [I]):
            if g.is_empty or g.length < 0.4: continue
            a, b = g.coords[0], g.coords[-1]
            k.face('metal', [(q[0] + al[0] * s * w - PL.o[0], q[1] + al[1] * s * w - PL.o[1], Y(*q) + lift + 0.035) for q, s in ((a, -1), (a, 1), (b, 1), (b, -1))], col, (-gx, -gz, 1))


def sheetroof(k, PL, C, ridge, y, col, over=0.6, pitch=0.5, gut=0xa9adac, soffit=0xd8d2c6, seam=None, part='metal', strip=None, thick=0.14):
    """A plain roof over four corners C [(x, z)...] at the wall's top y: ridge ((x, z, y), (x, z, y)), the first end over the side C0-C1, the second over
    C2-C3; an end over the wall's middle gives a gable there (its triangle is the wall's), further in a hip. Sheets with seams, soffit, fascia, gutters."""
    C = [np.array(c, float) for c in C]; a, b = (np.array(r, float) for r in ridge); mid = sum(C) / 4
    out = []
    for i in range(4):
        d = C[(i + 1) % 4] - C[i]; d /= np.hypot(*d); n = np.array([d[1], -d[0]]); out.append(n if n @ (C[i] - mid) > 0 else -n)
    R = {0: a, 2: b}; slope = {}
    for i in range(4):
        q = (a[:2] + b[:2]) / 2 if i % 2 else R[i][:2]; h = abs((C[i] - q) @ out[i]); slope[i] = (a[2] - y) / h if h > 0.6 else None        # (none: a gable)
    lines = [(C[i] + out[i] * over, out[i]) for i in range(4)]
    def cross(p, n, q, m): return np.linalg.solve(np.array([n, m]), np.array([n @ p, m @ q]))
    E = [cross(*lines[i - 1], *lines[i]) for i in range(4)]
    g = {i: slope[i] is None for i in range(4)}; drop = min(s for s in slope.values() if s) * over; ye = y - drop
    A = a.copy(); B = b.copy()
    if g[0]: A[:2] += out[0] * over
    if g[2]: B[:2] += out[2] * over
    P3 = lambda p, h=None: (*PL.uv(p[:2]), p[2] if h is None else h)
    faces = {1: [E[1], E[2], B, A], 3: [E[3], E[0], A, B]}
    if not g[0]: faces[0] = [E[0], E[1], A]
    if not g[2]: faces[2] = [E[2], E[3], B]
    for i, f in faces.items():
        s = (a[2] - ye) / abs((lines[i][0] - (A if i in (0, 1, 3) else B)[:2]) @ out[i]); Y = lambda x, z, i=i, s=s: ye + thick + s * ((lines[i][0] - np.array([x, z])) @ out[i])
        k.face(part, [(*PL.uv(p[:2]), Y(p[0], p[1])) for p in f], col, (out[i][0] * s, out[i][1] * s, 1), lit=True)
        d = C[(i + 1) % 4] - C[i]; d /= np.hypot(*d); ribs(k, PL, Polygon([p[:2] for p in f]).buffer(-0.02), d, Y, dim(col, 1.14) if seam is None else seam, pitch)
        p, q = E[i], E[(i + 1) % 4]; o = out[i]
        k.face('metal', [P3(p, ye + thick), P3(q, ye + thick), P3(q, ye - 0.06), P3(p, ye - 0.06)], dim(gut, 0.95), (*o, 0))
        if gut is not None: k.tube('metal', [P3(p + o * 0.07, ye + thick - 0.05), P3(q + o * 0.07, ye + thick - 0.05)], 0.07, gut, 6)
    for i in range(4):
        j = (i + 1) % 4
        k.face('plaster', [P3(E[i], ye - 0.06), P3(E[j], ye - 0.06), P3(C[j], ye - 0.06), P3(C[i], ye - 0.06)], soffit, (0, 0, -1))
        if g[i]:                                                          # (a gable's barge board and the sheet's underside)
            t = A if i == 0 else B; o = out[i]
            for p in (E[i], E[j]): k.face('metal', [P3(p, ye + thick), P3(t, t[2] + thick), P3(t, t[2] - 0.12), P3(p, ye - 0.12)], dim(col, 0.9), (*o, 0))
            for p, c in ((E[i], C[i]), (E[j], C[j])): k.face('plaster', [P3(p, ye - 0.02), P3(t, t[2] - 0.02), P3(t[:2] - o * over, t[2] - 0.02), P3(cross(p, out[(i + 1) % 4], c, o), ye - 0.02)], soffit, (0, 0, -1))
    st = strip or dim(col, 1.1); up = thick + 0.03
    hips(k, PL, [((*A[:2], a[2]), (*B[:2], b[2]))] + [((*A[:2], a[2]), (*e, ye)) for e in ([] if g[0] else (E[0], E[1]))] + [((*B[:2], b[2]), (*e, ye)) for e in ([] if g[2] else (E[2], E[3]))], st, lift=up)
    return ye


# ------------------------------------------------------------------ what hangs on a wall
def balcony(f, s0, s1, y, out=0.95, col=0xe2dfd6, iron=IRON, h=1.02, swag=True, roof=None):
    """A slab with an iron railing: upright bars, a top and a foot rail, a swag of flat iron along its front; roof: a lean-to over it on two posts."""
    k = f.k; f.box('concrete', s0, s1, 0, out, y - 0.2, y, col, '')
    P = lambda s, o, u: f.P(s, o, y + u); a, b, o = s0 + 0.06, s1 - 0.06, out - 0.06
    for p, q in ((P(a, 0, h), P(a, o, h)), (P(a, o, h), P(b, o, h)), (P(b, o, h), P(b, 0, h))): k.bar('metal', p, q, 0.05, 0.035, iron)
    for p, q in ((P(a, 0, 0.1), P(a, o, 0.1)), (P(a, o, 0.1), P(b, o, 0.1)), (P(b, o, 0.1), P(b, 0, 0.1))): k.bar('metal', p, q, 0.03, 0.02, iron, 'az')
    n = round((b - a) / 0.135); m = round(o / 0.15)
    for i in range(n + 1): k.bar('metal', P(a + (b - a) * i / n, o, 0.02 if i % n == 0 else 0.1), P(a + (b - a) * i / n, o, h), 0.035 if i % n == 0 else 0.018, 0.018, iron, 'az')
    for e in (a, b):
        for i in range(1, m): k.bar('metal', P(e, o * i / m, 0.1), P(e, o * i / m, h), 0.018, 0.018, iron, 'az')
    if swag:
        c = 3
        for i in range(c): k.tube('metal', [P(a + (b - a) * (i + t / 6) / c, o + 0.02, h - 0.1 - 0.34 * (1 - (t / 3 - 1) ** 2)) for t in range(7)], 0.014, iron, 4)
    if roof is not None:
        for e in (a, b): k.bar('metal', P(e, o, 0), P(e, o, 2.2), 0.05, 0.05, iron); k.bar('metal', P(e, 0, 2.62), P(e, o + 0.1, 2.22), 0.05, 0.05, iron)
        q = [(s0 - 0.12, 0.0, y + 2.72), (s1 + 0.12, 0.0, y + 2.72), (s1 + 0.12, out + 0.18, y + 2.24), (s0 - 0.12, out + 0.18, y + 2.24)]
        f.quad('sheet', q, roof, (*f.n, 2.0)); f.box('metal', s0 - 0.12, s1 + 0.12, out + 0.15, out + 0.19, y + 2.17, y + 2.27, dim(roof, 0.85), '')


def canopy(f, s, w, y, out=1.15, drop=0.4, col=0x7b6f66, iron=0x4a4648):
    """A sheet metal lean-to over a door on two iron brackets."""
    a, b = s - w / 2, s + w / 2; n = max(4, round(w / 0.28))
    for i in range(n):
        p, q = a + w * i / n, a + w * (i + 1) / n; f.quad('sheet', [(p, 0, y), (q, 0, y), (q, out, y - drop), (p, out, y - drop)], dim(col, 1.06 if i % 2 else 0.94), (*f.n, 2.0))
    f.box('metal', a, b, out - 0.03, out + 0.02, y - drop - 0.1, y - drop + 0.02, dim(col, 0.8), '')
    for e in (a + 0.12, b - 0.12): f.k.bar('metal', f.P(e, 0, y - 0.85), f.P(e, out - 0.1, y - drop - 0.06), 0.035, 0.035, iron); f.k.bar('metal', f.P(e, 0, y - 0.07), f.P(e, out - 0.05, y - drop - 0.05), 0.035, 0.035, iron)


def ladder(f, s, y0, y1, w=0.42, o=0.28, col=0x3a373c):
    """An iron ladder up to the roof, its rails bent over the eaves."""
    k = f.k
    for e in (-w / 2, w / 2): k.tube('metal', [f.P(s + e, o, y0), f.P(s + e, o, y1 - 0.9), f.P(s + e, o + 0.35, y1 - 0.45), f.P(s + e, o + 0.35, y1 + 0.5), f.P(s + e, o + 0.1, y1 + 0.75)], 0.025, col, 5)
    n = int((y1 - y0 - 1.0) / 0.32)
    for i in range(n): k.bar('metal', f.P(s - w / 2, o, y0 + 0.15 + 0.32 * i), f.P(s + w / 2, o, y0 + 0.15 + 0.32 * i), 0.024, 0.024, col, 'az')
    y = y0 + 0.25
    while y < y1 - 1:
        for e in (-w / 2, w / 2): k.bar('metal', f.P(s + e, 0, y), f.P(s + e, o, y), 0.03, 0.03, col, 'az')
        y += 2.9


def hood(f, s, y, col=0xeceae4):
    """A white cowl over a vent in the wall."""
    f.quad('plaster', [(s - 0.13, 0, y + 0.3), (s + 0.13, 0, y + 0.3), (s + 0.16, 0.16, y), (s - 0.16, 0.16, y)], col, (*f.n, 0.6))
    for e, g in ((s - 0.13, -1), (s + 0.13, 1)): f.quad('plaster', [(e, 0, y + 0.3), (e, 0, y), (e + g * 0.03, 0.16, y)], dim(col, 0.9), (f.d[0] * g, f.d[1] * g, 0))


def plate(f, s, y, text, col=0x2c3c66, w=0.95, h=0.26):
    """The house's own number plate."""
    f.box('metal', s - w / 2, s + w / 2, 0, 0.025, y, y + h, col, ''); f.sign(s, y + h * 0.28, text, h * 0.44, 0xf4f3ee, 0.006, 'plaster', 0.026)


def chimney(k, PL, x, z, y0, y1, a, b, col=0xb7a893, part='brick', cap=0x8f8378, turn=(1.0, 0.0), pots=0):
    """A chimney a by b (a along `turn`, a way over the ground) with a brick head that stands out and a slab on it."""
    u, v = PL.uv((x, z)); t, o = turn, (-turn[1], turn[0])
    def ring(e, y): return [(u + t[0] * p * (a / 2 + e) + o[0] * q * (b / 2 + e), v + t[1] * p * (a / 2 + e) + o[1] * q * (b / 2 + e), y) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    def wall(e, y0, y1, c, part):
        A, B = ring(e, y0), ring(e, y1)
        for i, n in enumerate(((-o[0], -o[1], 0), (t[0], t[1], 0), (o[0], o[1], 0), (-t[0], -t[1], 0))): j = (i + 1) % 4; k.face(part, [A[i], A[j], B[j], B[i]], c, n)
    wall(0, y0, y1 - 0.3, col, part); k.face(part, ring(0.05, y1 - 0.3), dim(col, 0.8), (0, 0, -1)); wall(0.05, y1 - 0.3, y1 - 0.08, dim(col, 0.94), part); wall(0.09, y1 - 0.08, y1, cap, 'concrete')
    k.face('concrete', ring(0.09, y1 - 0.08), dim(cap, 0.8), (0, 0, -1)); k.face('concrete', ring(0.09, y1), cap, (0, 0, 1))
    n = max(2, round(a / 0.4))
    for i in range(n): p = (i + 0.5) / n * 2 - 1; c = (u + t[0] * p * a / 2, v + t[1] * p * a / 2); k.box('concrete', c[0] - 0.09, c[0] + 0.09, c[1] - 0.09, c[1] + 0.09, y1, y1 + 0.012, 0x3a3634)


# ------------------------------------------------------------------ Üleviste 10: three storeys of rough grey plaster on a smooth plinth,
# a hipped roof of sheets on a pale cornice; four stairs to the yard, iron balconies on the top floor
def uleviste():
    X, Z, B = 15097.0, 3818.3, 5250; W = walls(B, X, Z); G = 52.5
    PL = place.Place('tapa-uleviste', (X, Z), G); k = Kit(PL.y0, 11)
    COL, FOOT, LEDGE, CORN = 0xbab6aa, 0xaeaba2, 0x77726c, 0xe2dcc8
    F = (1.7, 5.05, 8.35); TOP = 63.72                                    # (the sills over the ground, a floor each; the wall's top)
    def front(way, seed):
        a, b, _ = facing(W, *way); f = PL.front(k, a, b, TOP, COL, cut=False, proud=0.02, seed=seed, lit=0.14); g = lambda s: f.yg(s); return f, G
    def w(f, s, i, kind='w', **o):
        y = G + F[i]
        if kind == 'w': f.win(s, 1.6, y, y + 1.72, panes=(2, 2), trans=0.68, frame=PVC, depth=0.2, sill=0xd2d2cc, **o)
        elif kind == 'n': f.win(s, 0.86, y, y + 1.72, panes=(1, 2), trans=0.68, frame=PVC, depth=0.2, sill=0xd2d2cc, **o)
        elif kind == 'm': f.win(s, 0.86, y, y + 1.72, panes=(2, 2), trans=0.68, frame=f.rnd.choice((PVC, PVC, 0x7a4a38)), depth=0.2, sill=0xd2d2cc, bar=0.04, mull=0.06, **o)
        elif kind == 's': f.win(s, 1.55, y + 0.06, y + 1.72, panes=(1, 2), trans=0.5, frame=PVC, depth=0.2, sill=0xd2d2cc, curtain=False, **o)
        elif kind == 'd': f.door(s, 0.86, y - 0.85, y + 1.72, kind='glass', leaves=1, light=0.26, frame=PVC, depth=0.2)
    def finish(f, pipes):
        L = f.L; f.plinth(0.92, FOOT, p=0.07, part='concrete')
        gaps = sorted((o['s0'], o['s1']) for o in f.o if o['y0'] < G + 0.8); a = -0.09
        for g0, g1 in [*gaps, (L + 0.09, 0)]: f.box('metal', a, g0, 0, 0.12, G + 0.93, G + 0.98, LEDGE, ''); a = g1
        f.cornice(0, L, TOP - 0.56, CORN, 0.56, 0.5); f.done()
        for s in pipes: f.pipe(s, G + 0.15, TOP - 0.1, ZINC, 0.06)
    P2 = 0.0
    # the yard's side (east): from the south end
    f, _ = front((1, 0), 3); L = f.L; sym = lambda s: (s, L - s)
    for s in (*sym(2.1), *sym(5.8), *sym(24.6)):
        for i in range(3): w(f, s, i)
    for s in (9.55, 20.75, L - 20.75, L - 9.55):
        for i in (1, 2): w(f, s, i, 's')
        f.door(s, 1.24, f.yg(s) + 0.14, G + 3.45, col=0x3f3a3b, leaves=1, light=0.24, frame=0x54474a, depth=0.32, kind='panel')
        canopy(f, s, 2.1, G + 2.92); f.box('concrete', s - 0.85, s + 0.85, 0, 1.1, f.yg(s) - 0.4, f.yg(s) + 0.1, 0xb3aea4, ''); f.lantern(s + 1.0, G + 3.0, 0x4a4648)
    for c, d in ((13.1, 1), (17.1, -1), (28.1, 1), (L - 28.1, -1), (L - 17.1, 1), (L - 13.1, -1)):        # a flat's door and window over its balcony, the pair under them
        for i in (0, 1): w(f, c - 0.95, i, 'n' if (i + d) % 2 else 'm'); w(f, c + 0.95, i, 'n')
        w(f, c - 0.95 * d, 2, 'd'); w(f, c + 0.95 * d, 2, 'm'); balcony(f, c - 1.72, c + 1.72, G + 7.45, iron=0x4d4440 if d > 0 else IRON)
    f.box('metal', 0.4, L - 0.4, 0, 0.02, G + 4.42, G + 4.445, 0x4d4a4c, '')                              # (a cable)
    finish(f, (0.35, 22.65, L - 22.65, L - 0.35))
    # the street's end (north): two windows a floor, two balconies on the top, one with a roof; the iron ladder
    f, _ = front((0, -1), 4); L = f.L
    for s in (5.35, 9.45):
        for i in (0, 1): w(f, s, i)
    w(f, 5.0, 2, 'n'); w(f, 6.0, 2, 'd'); w(f, 9.1, 2, 'n'); w(f, 10.05, 2, 'd')
    balcony(f, 3.75, 7.15, G + 7.45, roof=0x8f9498); balcony(f, 7.95, 11.25, G + 7.45)
    ladder(f, 13.45, G + 2.0, TOP + 0.15); plate(f, 0.75, G + 3.1, 'Üleviste 10'); f.box('metal', 0.2, 0.62, 0, 0.03, G + 4.0, G + 4.42, 0xe8cf5a, '')
    for s, y in ((1.35, 6.4), (1.35, 3.45), (11.6, 6.3), (11.6, 3.2)): hood(f, s, G + y)
    f.box('metal', 2.62, 2.66, 0, 0.03, G + 0.9, TOP - 0.7, 0x3a373c, ''); finish(f, ())
    # the wood's side (west): balconies on two floors
    f, _ = front((-1, 0), 5); L = f.L
    for s in (*sym(2.1), *sym(5.75), *sym(9.35), *sym(20.5), *sym(24.4)):
        for i in range(3): w(f, s, i)
    for c, up in ((14.9, (2,)), (30.06, (2,)), (L - 14.9, (1, 2))):
        for i in range(3):
            for e in (-2.95, 2.95): w(f, c + e, i, 'n')
            for d in (-1.1, 1.1):
                w(f, c + d, i, 'd' if i in up else 'n')
        for i in up:
            for d in (-1, 1): balcony(f, *sorted((c + d * 0.35, c + d * 3.55)), G + F[i] - 0.9)
    finish(f, (0.35, 22.4, L - 22.4, L - 0.35))
    # the south end
    f, _ = front((0, 1), 6); L = f.L
    for s in (5.35, 9.45): w(f, s, 0)
    for i in (1, 2):
        w(f, 5.0, i, 'n'); w(f, 6.0, i, 'd'); w(f, 9.1, i, 'n'); w(f, 10.05, i, 'd')
        balcony(f, 3.75, 7.15, G + F[i] - 0.9, roof=0xa3a09a if i == 2 else None); balcony(f, 7.95, 11.25, G + F[i] - 0.9)
    finish(f, ())
    PL.house(B, X, Z, COL, hide=True)
    C = [*sorted(corner(W, 1)), *sorted(corner(W, -1), reverse=True)]
    y = 67.96; sheetroof(k, PL, C, ((15096.85, 3842.0, y), (15097.5, 3794.65, y)), TOP, 0xb6bcba, over=0.62)
    for i, s in enumerate((9.0, 23.4, 37.6, 51.8)):                       # the chimneys: a pair over each stair
        z = 3848.4 - s; r = 15097.0 + s * 0.008
        chimney(k, PL, r - 0.95, z, 66.6, 68.95, 0.95, 0.55, 0xc0b29c, cap=0x9b8474); chimney(k, PL, r - 3.0, z + 0.1, 65.4, 69.25, 1.1, 0.55, 0xb9ab97, cap=0x9b8474)
    # benches by the doors
    f, _ = front((1, 0), 9)
    for s in (12.4, 41.7):
        for o in (1.3, 1.45, 1.6): f.box('wood', s, s + 1.8, o, o + 0.12, f.yg(s) + 0.42, f.yg(s) + 0.46, 0xb08a5c, '')
        for e in (0.25, 1.5): f.box('concrete', s + e, s + e + 0.1, 1.32, 1.7, f.yg(s) - 0.1, f.yg(s) + 0.42, 0x9d988f, '')
    k.shade(1.3, 28, 0.75); PL.save({'maja': k})


# ------------------------------------------------------------------ blocks of flats: what their fronts share
def near(W, x, z):
    """The wall whose middle is nearest to (x, z)."""
    return min(W, key=lambda w: math.hypot((w[0][0] + w[1][0]) / 2 - x, (w[0][1] + w[1][1]) / 2 - z))


def outline(base, x, z, r=60):
    """A house's own outline on the ground from its roof, without what stands on it."""
    Q, N, K = M.house(base, x, z, r); U = unary_union([Polygon([(p[0], p[2]) for p in q]).buffer(0.03) for q in Q[K == 1]]).buffer(-0.03)
    U = max(getattr(U, 'geoms', [U]), key=lambda g: g.area); return Polygon(U.exterior).simplify(0.12)


def flat(k, PL, poly, y, col=0x6f6d72, cop=0xe4e2dc, w=0.34, lip=0.38, vents=(), out=0.04, vc=0xb9b6ae):
    """A flat roof of felt behind a low parapet with a metal coping; vents: (x, z, length, width, height, turn) boxes on it."""
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
    A = poly.buffer(out, join_style=2); B = poly.buffer(-w, join_style=2); a, b = (list(shapely_ccw(p).exterior.coords)[:-1] for p in (A, B)); yr = y - lip
    if len(a) == len(b):
        i0 = min(range(len(b)), key=lambda i: math.dist(b[i], a[0])); b = b[i0:] + b[:i0]
        for i in range(len(a)):
            j = (i + 1) % len(a); q = [PL.uv(p) for p in (a[i], a[j], b[j], b[i])]; k.face('metal', [(*q[0], y), (*q[1], y), (*q[2], y), (*q[3], y)], cop, (0, 0, 1), lit=True)
            d = (a[j][0] - a[i][0], a[j][1] - a[i][1]); k.face('metal', [(*q[0], y - 0.12), (*q[1], y - 0.12), (*q[1], y), (*q[0], y)], dim(cop, 0.9), (d[1], -d[0], 0), lit=True)
            k.face('plaster', [(*q[3], yr), (*q[2], yr), (*q[2], y), (*q[3], y)], dim(cop, 0.72), (-d[1], d[0], 0), lit=True)
    for t in tessellate_polygon([[Vector((p[0], p[1], 0)) for p in b]]): k.face('concrete', [(*PL.uv(b[i]), yr) for i in t], col, (0, 0, 1), lit=True)
    for x, z, l, wd, h, t in vents:
        c, s = math.cos(t), math.sin(t); P = lambda p, q, yy: (*PL.uv((x + c * p * l / 2 - s * q * wd / 2, z + s * p * l / 2 + c * q * wd / 2)), yy)
        for (p0, q0), (p1, q1) in zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), ((1, -1), (1, 1), (-1, 1), (-1, -1))):
            k.face('concrete', [P(p0, q0, yr), P(p1, q1, yr), P(p1, q1, yr + h), P(p0, q0, yr + h)], vc, ((q0 + q1) * -s + (p0 + p1) * c, (p0 + p1) * s + (q0 + q1) * c, 0))
        k.face('metal', [P(-1.06, -1.1, yr + h), P(1.06, -1.1, yr + h), P(1.06, 1.1, yr + h), P(-1.06, 1.1, yr + h)], dim(vc, 1.08), (0, 0, 1))


def shapely_ccw(p):
    from shapely.geometry.polygon import orient
    return orient(p, 1.0)


def floors(f, s, w, Y, h=1.45, frame=PVC, sill=0xd8d6d0, lintel=None, loggia=0.0, rail=None, panes=None, depth=0.14, skip=(), **o):
    """The same opening on every floor (Y: its sills): a window, or a flat's open loggia for `loggia` of them; lintel: the colour of the concrete beam over it."""
    for i, y in enumerate(Y):
        if i in skip: continue
        if f.rnd.random() < loggia:                                      # (the flat's own wall a metre in, its door and window, a brick rail as the map's wall)
            q = f.cut(s, w, y, y + h + 0.02, None, 0, 1.0, reveal=rail or 0xd9cfae); f.pane(q, q['s0'], q['s1'], y, y + h, 1.0, rail or 0xd9cfae, 'plaster'); f.pane(q, s - w * 0.3, s + w * 0.22, y, y + h - 0.12, 0.985, 0x4a5a6c); f.pane(q, s - w * 0.06, s - w * 0.02, y, y + h - 0.12, 0.97, PVC, 'metal')
            f.k.bar('metal', f.P(q['s0'], -0.1, y + 0.32), f.P(q['s1'], -0.1, y + 0.32), 0.04, 0.04, 0x57504f)
        else: f.win(s, w, y, y + h, panes=panes or (2 if w < 1.9 else 3 if w < 2.5 else 4, 1), frame=frame, depth=depth, sill=sill, mull=0.08, bar=0.08, **o)
        if lintel is not None: f.box('concrete', s - w / 2 - 0.16, s + w / 2 + 0.16, 0, 0.025, y + h, y + h + 0.2, lintel, '')


def well(f, s0, s1, top, Y, h, p, glass, col, part, side=1, deep=0.45, frame=PVC, lintel=None, door=None, band=None, pane=1.95):
    """A stair set back in the front from s0 to s1: beams across it at each floor, a tall strip of glass `glass` m wide at its right (side 1) or left end,
    a pair of doors at its foot under a slab. band: the colour of the panels between the glass (none: glass, a rail and glass)."""
    w = s1 - s0; f.cut((s0 + s1) / 2, w, f.y0, top, None, 0, deep, floor=False); a, b = f.P(s0, -deep, 0)[:2], f.P(s1, -deep, 0)[:2]
    from fronts import Front
    g = Front(f.k, a, b, top, f.y0, col, part, proud=0.0, yg=lambda s: f.yg(s0 + s), foot=f.foot, seed=f.rnd.randrange(999), lit=0.3); c = w - glass / 2 - 0.06 if side > 0 else glass / 2 + 0.06
    y0 = f.yg((s0 + s1) / 2) + 0.12
    for i, y in enumerate(Y[:-1]):
        m = y + h + 0.24; g.win(c, glass, m, m + pane, panes=(1, 3 if pane > 1.7 else 2), frame=frame, depth=0.1, sill=None, bar=0.09, curtain=False)
        if lintel is not None: g.box('concrete', 0, w, 0, 0.03, y + h, y + h + 0.2, lintel, '')
        if band is not None: g.box('metal', c - glass / 2, c + glass / 2, 0, 0.03, m + pane, Y[i + 1] + h + 0.24, band, '')
    d = min(w - 0.3, 2.0); g.door(w / 2, d, y0, y0 + 2.15, col=door or 0x4e3433, leaves=2, frame=0x3d3032, depth=0.1, kind='plank'); g.done(ends='')
    f.box('concrete', s0 - 0.12, s1 + 0.12, -deep, 0.75, y0 + 2.5, y0 + 2.64, 0xc4c0b6, ''); f.box('concrete', s0, s1, -deep, 0.7, f.y0, y0, 0xaaa69c, 'b')
    return g


def bands(f, y0, y1, col, part='metal', p=0.06, step=0.35, s0=None, s1=None):
    """A band of ribbed sheet along the wall's top."""
    s0, s1 = -p if s0 is None else s0, f.L + p if s1 is None else s1; f.box(part, s0, s1, 0, p, y0, y1, col, '')
    n = round((s1 - s0) / step)
    for i in range(1, n): s = s0 + (s1 - s0) * i / n; f.box(part, s - 0.025, s + 0.025, p, p + 0.025, y0 + 0.02, y1 - 0.02, dim(col, 1.04), 'tb')


# ------------------------------------------------------------------ Valve 20: pale blocks over again in white and graphite (2024)
def valve20():
    B, X, Z = 5015, 15606.3, 2371.8; W = [w for w in walls(B, X, Z, 40) if w[2] > 8]; PL = place.Place('tapa-valve20', (X, Z), 50.2); k = Kit(PL.y0, 21)
    WHITE_, GREY, DARK, TOP = 0xe9e8e4, 0x8b8b8c, 0x3d3c42, 67.2; G = 50.25; Y = [G + 1.85 + 2.92 * i for i in range(5)]; o = dict(frame=DARK, sill=0x55545a, h=1.42)
    def front(x, z, seed): a, b, _ = near(W, x, z); return PL.front(k, a, b, TOP, WHITE_, proud=0.02, seed=seed, lit=0.14, foot=0.94)
    def fin(f, s, w=0.42, p=0.42): f.box('plaster', s - w / 2, s + w / 2, 0, p, f.y0, TOP, WHITE_, 'b')
    def bay(f, s0, s1, wins):
        f.zone(f.y0, TOP, GREY, s0=s0, s1=s1); fin(f, s0); fin(f, s1)
        for s, w in wins: floors(f, s, w, Y, panes=(2, 1) if w < 2.3 else (3, 1), **o)
    # the street's side (south): three grey bays between fins
    f = front(15607.2, 2377.4, 1); L = f.L
    for s, w in ((5.9, 2.0), (8.85, 1.4), (11.4, 1.4), (21.9, 2.0), (24.8, 1.4), (27.2, 1.4), (38.0, 2.0), (40.9, 1.4), (43.3, 1.4), (53.9, 1.4), (56.4, 1.4), (59.0, 1.4)): floors(f, s, w, Y, **o)
    for a, b in ((12.9, 20.1), (29.0, 36.2), (45.0, 52.2)): bay(f, a, b, ((a + 1.95, 2.4), (b - 1.95, 2.4)))
    fin(f, 0.2, 0.5, 0.3); fin(f, L - 0.2, 0.5, 0.3); f.plinth(0.7, 0x77767a, 0.03, 'concrete'); f.done()
    for s in (13.6, 28.3, 36.9, 52.9): f.lantern and f.box('metal', s - 0.05, s + 0.05, 0, 0.1, G + 0.2, TOP - 0.4, 0xd5d4d0, '')
    # the ends: a grey bay with one window a floor
    for x, z, s0, s1, seed in ((15638.4, 2366.6, 3.2, 6.1, 2), (15574.3, 2376.9, 5.16, 8.06, 3)):
        f = front(x, z, seed); bay(f, s0, s1, (((s0 + s1) / 2, 2.05),)); s = 1.9 if s0 < 4 else f.L - 1.9; fin(f, s, 0.9, 0.3); f.plinth(0.7, 0x77767a, 0.03, 'concrete'); f.done()
    # the yard's side (north): four stairs
    f = front(15605.5, 2366.3, 4); L = f.L
    for i in range(4):
        c = 8.15 + 16.2 * i
        well(f, c - 1.35, c + 1.35, TOP - 0.9, Y, 1.42, 2.92, 2.3, GREY, 'plaster', deep=0.35, frame=DARK, door=0x5a5a60, band=0xdedcd6)
        for d, w in ((-6.6, 1.5), (-3.6, 1.2), (3.2, 1.4), (6.2, 2.0)):
            if 0.9 < c + d < L - 0.9: floors(f, c + d, w, Y, **o)
    f.plinth(0.7, 0x77767a, 0.03, 'concrete'); f.done()
    PL.house(B, X, Z, WHITE_, hide=True)
    t = math.atan2(-10.26, 64.1); u = (math.cos(t), math.sin(t)); v = (-u[1], u[0]); C = (15606.35, 2371.8)
    P = lambda s, q: (C[0] + u[0] * (s - 32.5) + v[0] * q, C[1] + u[1] * (s - 32.5) + v[1] * q)
    flat(k, PL, outline(B, X, Z), TOP, 0x6a696e, DARK, vents=[(*P(s, q), 0.7, l, 0.8, t) for c in (8.3, 24.5, 40.7, 56.9) for s, q, l in ((c - 1.9, -3.3, 2.6), (c + 1.9, -3.3, 2.6), (c, 2.2, 3.0))])
    k.shade(1.2, 24, 0.7); PL.save({'maja': k})


# ------------------------------------------------------------------ Valve 22 and 24: twins of two halves set off from each other, a stair in each
def twin(name, base, x, z, G, TOP, brick, end, seed, fascia, cop, lintel):
    W = walls(base, x, z, 40); PL = place.Place(name, (x, z), G); k = Kit(PL.y0, seed); Y = [G + 2.0 + 2.95 * i for i in range(5)]; F = 0.95; col, part = brick
    o = dict(lintel=lintel, sill=0xd8d6d0); used = []
    def front(px, pz, c=col, p=part):
        w = near(W, px, pz); used.append(w); f = PL.front(k, w[0], w[1], TOP, c, proud=0.02, seed=seed + len(used), lit=0.14, part=p); return f
    def close(f, end_=False):
        f.plinth(0.95, 0xa19d95, 0.04, 'concrete')
        if fascia is not None and not end_: f.box('concrete', 0, f.L, 0, 0.06, TOP - F, TOP, fascia, '')
        f.done()
    st = dict(col=col, part=part, lintel=lintel, frame=PVC, deep=0.5)
    A = {k_: ((x0 + x1) / 2, (z0 + z1) / 2) for k_, (x0, z0, x1, z1) in END[name].items()}
    f = front(*A['w1'])                                                   # the west side's north half
    for s, w in ((1.65, 2.2), (4.9, 2.7), (8.45, 2.7), (15.5, 2.7), (18.55, 2.0)): floors(f, s * f.L / 20.07, w, Y, **o)
    well(f, 10.45 * f.L / 20.07, 13.35 * f.L / 20.07, TOP - F, Y, 1.45, 2.95, 1.15, **st); close(f)
    f = front(*A['w2'])                                                   # its south half
    for s, w in ((1.05, 1.4), (4.15, 2.7), (11.9, 2.7), (14.9, 1.4)): floors(f, s, w, Y, **o)
    well(f, 6.7, 9.65, TOP - F, Y, 1.45, 2.95, 1.25, **st); close(f)
    f = front(*A['e1'])                                                   # the yard's side, from the south end
    for s, w in ((1.6, 1.5), (4.55, 2.3), (12.0, 2.3), (15.1, 2.4)): floors(f, s, w, Y, **o)
    well(f, 7.45, 9.85, TOP - F, Y, 1.45, 2.95, 1.0, side=-1, **st); close(f)
    f = front(*A['e2'])
    for s, w in ((1.75, 1.7), (4.7, 2.3)): floors(f, s, w, Y, **o)
    close(f)
    f = front(*A['e3']); L = f.L
    well(f, 0.35, 2.75, TOP - F, Y, 1.45, 2.95, 1.0, side=1, **st)
    floors(f, 4.4, 1.7, Y, **o); close(f)
    f = front(*A['e4'])
    for s, w in ((1.8, 2.2), (5.1, 2.0)): floors(f, s, w, Y, **o)
    close(f)
    for w in W:                                                           # the ends and the steps between the halves: plain plaster
        if any(w is u for u in used): continue
        f = PL.front(k, w[0], w[1], TOP, end[0], proud=0.02, seed=seed + 40); L = f.L
        if L > 8:
            if end[1] is not None and f.n[1] > 0: f.zone(f.y0, TOP, end[1], s0=L * end[2], s1=L * end[3])
            elif end[1] is not None:                                      # (the yard's end the other way round, dark laths laid over it)
                f.zone(f.y0, TOP, end[1], s0=0, s1=L * 0.19); f.zone(f.y0, TOP, end[1], s0=L * 0.83, s1=L)
                for q, y0, y1 in ((0.46, 6.6, 13.4), (0.6, 4.2, 15.2)): f.box('wood', L * q, L * q + 0.12, 0, 0.05, G + y0, G + y1, 0x6b4a48, '')
                for q0, q1, y in ((0.3, 0.74, 12.2), (0.36, 0.7, 10.6)): f.box('wood', L * q0, L * q1, 0, 0.05, G + y, G + y + 0.12, 0x6b4a48, '')
            f.plinth(0.6, 0xa19d95, 0.03, 'concrete'); f.box('metal', L * 0.36, L * 0.36 + 0.03, 0, 0.015, G + 0.6, TOP - 0.2, dim(end[0], 0.8), '')
            for i in range(9): f.box('metal', L * 0.36 + 0.5 + i * 0.75 + (0.35 if i % 3 == 0 else 0), L * 0.36 + 0.75 + i * 0.75 + (0.35 if i % 3 == 0 else 0), 0, 0.02, TOP - 0.75, TOP - 0.62, dim(end[0], 0.62), '')
        elif L < 2.2 or end[1] is None: pass
        else: f.zone(f.y0, TOP, end[1])
        f.done()
    PL.house(base, x, z, col, hide=True); poly = outline(base, x, z); C = poly.centroid
    e = near(W, *A['w1']); t = math.atan2(e[1][1] - e[0][1], e[1][0] - e[0][0]); V = []
    for q, s in ((-12.6, -4.0), (-12.6, -0.5), (-6.4, -4.4), (-3.8, -4.2), (-5.0, -1.4), (-5.9, 1.6), (-3.4, 1.9), (1.7, -1.2), (1.8, 2.4), (8.3, 0.2), (10.8, 0.4), (9.7, 2.6), (8.2, 6.2), (10.9, 6.3), (16.2, 3.0)):
        p = (C.x + math.cos(t) * q - math.sin(t) * -s, C.y + math.sin(t) * q + math.cos(t) * -s)
        if poly.buffer(-0.9).contains(__import__('shapely').geometry.Point(p)): V.append((*p, 0.7, 0.6, 0.7, t))
    flat(k, PL, poly, TOP, 0x77757a, cop, vents=V); k.shade(1.2, 24, 0.75); PL.save({'maja': k})


END = {                                                                    # (each front by its wall's two corners in the laser model)
    'tapa-valve22': dict(w1=(15537.44, 2352.84, 15540.5, 2371.92), w2=(15544.22, 2371.29, 15546.8, 2387.42), e1=(15558.82, 2385.45, 15556.13, 2369.45), e2=(15553.73, 2369.81, 15552.76, 2363.74), e3=(15551.04, 2364.0, 15549.98, 2357.64), e4=(15551.57, 2357.41, 15550.44, 2350.69)),
    'tapa-valve24': dict(w1=(15489.61, 2360.04, 15492.78, 2379.86), w2=(15496.23, 2379.29, 15498.83, 2395.51), e1=(15511.45, 2393.46, 15508.78, 2376.74), e2=(15505.87, 2377.25, 15504.82, 2370.73), e3=(15503.16, 2371.01, 15502.24, 2365.29), e4=(15503.91, 2365.01, 15502.77, 2357.89))}


def valve22(): twin('tapa-valve22', 5026, 15548.1, 2369.1, 50.3, 66.75, (0xd98f87, 'plaster'), (0xe39d93, None), 31, None, 0xd8d3cf, None)
def valve24(): twin('tapa-valve24', 5031, 15500.5, 2376.7, 50.3, 66.75, (0xad6349, 'brick'), (0xe8e8e4, 0xe9cf93, 0.3, 0.72), 32, 0xe6e4de, 0xe6e4de, 0xbdb8ae)


# ------------------------------------------------------------------ Põllu 6: five storeys of red brick under a ribbed parapet, grey ends
def pollu6():
    B, X, Z = 5042, 15613.9, 2316.4; W = [w for w in walls(B, X, Z, 40) if w[2] > 8]; PL = place.Place('tapa-pollu6', (X, Z), 50.3); k = Kit(PL.y0, 41)
    BR, LINT, PAR, END_, TOP = 0xb0644a, 0xc3bfb4, 0xd3ccb8, 0xc3c4c6, 67.3; G = 50.3; Y = [G + 1.95 + 2.93 * i for i in range(5)]; o = dict(lintel=LINT, sill=0xd4d2cc); F = 1.05
    def front(x, z, seed, c=BR, p='brick'): a, b, _ = near(W, x, z); return PL.front(k, a, b, TOP, c, proud=0.02, seed=seed, lit=0.14, part=p)
    # Põllu street's side (north), from the east end
    f = front(15613.0, 2310.5, 1); L = f.L
    floors(f, 1.75, 2.5, Y, loggia=0.25, **o); floors(f, 5.2, 2.1, Y, **o); floors(f, L - 4.35, 2.2, Y, **o); floors(f, L - 1.55, 2.4, Y, loggia=0.1, **o)
    for i in range(4):
        r = 7.6 + 16.0 * i; well(f, r, r + 2.6, TOP - F, Y, 1.45, 2.93, 1.05, BR, 'brick', lintel=LINT, door=0x4e3034, deep=0.55)
        if i < 3:
            for d, w, lg in ((2.6 + 2.6, 1.7, 0), (5.2 + 2.3, 1.7, 0.35), (7.5 + 2.35, 1.7, 0.15), (10.4 + 2.45, 2.3, 0)): floors(f, r + d, w, Y, loggia=lg, rail=0xc9785f, **o)
    f.plinth(0.95, 0x9b9992, 0.05, 'concrete'); bands(f, TOP - F, TOP, PAR); f.done()
    # the yard's side (south), from the west end
    f = front(15614.9, 2322.4, 2); L = f.L
    big = ((1.1, 1.7), (3.9, 2.2), (14.1, 2.4), (17.0, 2.1), (19.9, 2.4), (30.2, 2.4), (32.9, 2.2), (35.9, 2.4), (45.9, 2.4), (48.6, 2.2), (51.7, 2.4), (61.9, 2.1))
    for s, w in big: floors(f, s, w, Y, loggia=0.08, **o)
    for i in range(4):
        c = 7.45 + 15.9 * i; floors(f, c, 1.2, Y, skip=(0,), **o); floors(f, c + 2.85, 1.2, Y, **o); y = f.yg(c) + 0.12
        f.door(c, 1.7, y, y + 2.15, col=0x55403e, leaves=2, frame=0x46383a, depth=0.4, kind='plank'); f.box('concrete', c - 1.5, c + 1.5, 0, 1.5, y + 2.4, y + 2.54, 0xdcd9d0, ''); f.box('concrete', c - 1.3, c + 1.3, 0, 1.4, f.y0, y, 0xaaa69c, 'b')
    f.plinth(0.95, 0x9b9992, 0.05, 'concrete'); f.box('concrete', -0.05, L + 0.05, 0, 0.08, TOP - F, TOP, 0xe3dfd4, ''); f.done()
    for x, z, seed in ((15645.5, 2311.2, 3), (15582.2, 2321.7, 4)):        # the ends: rough grey plaster in three fields
        f = front(x, z, seed, END_, 'plaster'); L = f.L
        for s in (L * 0.36, L * 0.77): f.box('plaster', s - 0.06, s + 0.06, 0, 0.05, f.y0, TOP - F, dim(END_, 0.9), '')
        for s in (0.2, L - 0.2): f.box('concrete', s - 0.22, s + 0.22, 0, 0.12, f.y0, TOP - F, 0xd2d0c9, 'b')
        bands(f, TOP - F, TOP, PAR); f.done()
    PL.house(B, X, Z, BR, hide=True)
    t = math.atan2(-10.63, 63.27); u = (math.cos(t), math.sin(t)); v = (-u[1], u[0]); P = lambda s, q: (X + u[0] * (s - 32.1) + v[0] * q, Z + u[1] * (s - 32.1) + v[1] * q)
    V = []
    for i in range(4):
        c = 8.0 + 16.0 * i; V += [(*P(c - 1.2, -2.4), 1.6, 1.3, 0.9, t), (*P(c + 1.9, -1.6), 0.7, 0.7, 0.6, t), (*P(c + 0.5, 1.4), 0.7, 0.7, 0.6, t), (*P(c - 4.2, 3.6), 0.45, 3.4, 0.45, t), (*P(c + 5.0, -3.2), 0.6, 0.6, 0.6, t)]
        if i: V.append((*P(c - 8.0, 0), 0.4, 11.0, 0.5, t))
    flat(k, PL, outline(B, X, Z), TOP, 0x6f6e73, 0xc9c5ba, vents=V, vc=0x8f8c88); k.shade(1.2, 24, 0.75); PL.save({'maja': k})


# ------------------------------------------------------------------ Lai street: houses under a gabled roof, each after its own picture
def tops(base, x, z, w, r=60):
    """The top line of a wall (a, b, length) as the laser model has it: [(s, y)...], a gable's peak in it."""
    Q, N, K = M.house(base, x, z, r); a, b, l = w; d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); n = (-d[1], d[0]); T = []
    for q, m in zip(Q[K != 1], N[K != 1]):
        e = math.hypot(m[0], m[2])
        if e < 0.9 or abs((m[0] * n[0] + m[2] * n[1]) / e) < 0.998 or max(abs((p[0] - a[0]) * n[0] + (p[2] - a[1]) * n[1]) for p in q) > 0.15: continue
        T.append(Polygon([((p[0] - a[0]) * d[0] + (p[2] - a[1]) * d[1], p[1]) for p in q]).buffer(0.01))
    U = unary_union(T); y0 = U.bounds[1]; out = []
    for s in sorted({0.03, l - 0.03, *[round(c[0], 2) for g in getattr(U, 'geoms', [U]) for c in g.simplify(0.1).exterior.coords if 0.05 < c[0] < l - 0.05]}):
        I = U.intersection(LineString([(s, y0), (s, y0 + 60)])); out.append((s, I.bounds[3] if not I.is_empty else out[-1][1] if out else y0 + 6))
    out[0] = (0.0, out[0][1]); out[-1] = (l, out[-1][1]); return out


def gable(L, eave, ridge, at=0.5): return [(0.0, eave), (L * at, ridge), (L, eave)]


def crossgable(f, s, w, h, ye, slope, proj=0.0, over=0.35, roof=0x8b8782, board=0xa34a3a, thick=0.12, pitch=0.9):
    """A small gable's roof across the eaves of a long one: w wide round s, h high over the eaves' height ye, `proj` out from the wall, running back
    into the main roof (its slope)."""
    k = f.k; e = 1 + over / (w / 2); back = h / slope; o = proj + over; Y = lambda t: ye + h * (1 - abs(t)) + thick
    for g in (-1, 1):
        n = (f.d[0] * g * h, f.d[1] * g * h, w / 2); q = lambda t, d: (s + g * t * w / 2, d, Y(t))
        f.quad('metal', [q(e, o), q(0, o), q(0, -back), q(1, -0.05), q(e, 0.0)], roof, n, True) if False else (f.quad('metal', [q(e, o), q(0, o), q(0, -back), q(e, -0.0)], roof, n, True))
        for i in range(1, max(2, round(o / pitch) + 2)): d = o - i * pitch; f.quad('metal', [(s + g * t * w / 2, d + c, Y(t) + 0.02) for t, c in ((e, -0.02), (e, 0.02), (0, 0.02), (0, -0.02))], dim(roof, 0.86), n) if d > 0 else None
        a, b = s + g * e * w / 2, s
        f.quad('wood', [(a, o, Y(e) - 0.22), (b, o, Y(0) - 0.22), (b, o, Y(0) + 0.01), (a, o, Y(e) + 0.01)], board, (*f.n, 0))
        f.quad('wood', [(a, 0, Y(e) - 0.1), (a, o, Y(e) - 0.1), (b, o, Y(0) - 0.1), (b, 0, Y(0) - 0.1)], dim(board, 0.7), (0, 0, -1))


def corners(f, y0, y1, col, w=0.2, p=0.03, part='wood', both=True):
    """The painted boards at a timber house's corners."""
    for s0, s1 in ((-p, w), (f.L - w, f.L + p)): f.box(part, s0, s1, 0, p, y0, y1, col, 'b')


def stoop(f, s, w=1.5, out=1.2, h=0.16, col=0xaaa59b):
    """The concrete step before a door."""
    y = f.yg(s); f.box('concrete', s - w / 2, s + w / 2, 0, out, y - 0.4, y + h, col, '')


def grey_roof(k, PL, C, ridge, y, col=0x918d88, over=0.55, moss=0x7e8068, **o):
    """Corrugated grey sheets (the old fibre cement kind), a joint every metre or so, moss on their feet."""
    return sheetroof(k, PL, C, ridge, y, col, over=over, pitch=1.05, seam=dim(col, 0.84), part='concrete', gut=o.pop('gut', 0x8d8a88), soffit=o.pop('soffit', 0xb9ac98), thick=0.1, **o)


def mid(p, q, t=0.5): return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


# Lai 1: the railway's own long house, two storeys of dark green boards, red corners and casings, small gables at both ends of its south side
def lai1():
    B, X, Z = 5027, 15646.9, 2344.8; G = 50.7; EAVE, RIDGE = 58.0, 62.45; PL = place.Place('tapa-lai1', (X, Z), G); k = Kit(PL.y0, 51)
    NE, SE, SW, NW = (15656.76, 2336.0), (15659.24, 2349.4), (15636.95, 2353.5), (15634.48, 2340.12)
    GREEN, RED, LOW = 0x6f9a70, 0xa8493c, 0xb9a288; o = dict(frame=0xf4f3ee, sill=None, cp=0.035, depth=0.07)
    def front(a, b, top, seed, col=GREEN): return PL.front(k, a, b, top, col, cut=False, proud=0.02, seed=seed, lit=0.14, part='boards', foot=0.9)
    def w(f, s, y, wd=1.15, h=1.45, red=True, **q): f.win(s, wd, y, y + h, panes=(2, 2), trans=0.66, case=0.13 if red else 0.09, cc=RED if red else 0xe9e6dc, **{**o, **q})
    U, D = G + 4.25, G + 0.95                                             # (the sills of the two floors)
    # the street's gable (east), from the south
    f = front(SE, NE, gable(13.63, EAVE, RIDGE), 1); L = f.L
    w(f, 2.95, U); w(f, 7.0, U - 0.5, 1.05, 1.95); w(f, 11.15, U); f.win(6.85, 1.15, G + 8.5, G + 9.25, panes=(3, 1), case=0.08, cc=0xe9e6dc, **o)
    w(f, 2.95, D, red=False); w(f, 9.1, D + 0.3, 1.3, 1.0, red=False); y = f.yg(7.2) + 0.2; f.door(7.1, 1.15, y, y + 2.15, col=0x7a4038, leaves=1, light=0.0, case=0.1, cc=RED, depth=0.08); canopy(f, 7.1, 2.3, G + 2.85, out=1.3, col=0x8d8880); stoop(f, 7.1, 1.9)
    f.box('wood', 0, L, 0, 0.03, G + 3.45, G + 3.58, dim(GREEN, 0.85), ''); corners(f, G - 0.1, EAVE, RED); f.plinth(0.45, LOW, 0.04, 'rubble'); f.done()
    # the north side, from the east
    f = front(NE, NW, EAVE, 2); L = f.L
    for s in (2.1, 5.4, 7.75, 11.7, 14.1, 16.6, 19.8): w(f, s, U, red=s in (2.1, 19.8))
    for s in (9.8, 14.1, 16.7, 19.8): w(f, s, D, red=False)
    y = f.yg(5.6) + 0.2; f.door(5.6, 1.1, y, y + 2.1, col=0x6d4b3f, leaves=1, case=0.1, cc=0xe9e6dc, depth=0.08); canopy(f, 5.6, 2.2, G + 2.85, out=1.3, col=0x8d8880); stoop(f, 5.6, 1.8)
    f.box('wood', 0, L, 0, 0.03, G + 3.45, G + 3.58, dim(GREEN, 0.85), ''); corners(f, G - 0.1, EAVE, RED); f.plinth(0.45, LOW, 0.04, 'rubble'); f.done()
    # the garden's side (south), from the west: a small gable over each end, the ground floor there of brick and stone
    f = front(SW, SE, EAVE, 3); L = f.L; sl = (RIDGE - EAVE) / 6.82
    for s, g in ((2.6, 1), (6.2, 0), (9.1, 0), (12.2, 0), (15.2, 0), (18.2, 0), (20.4, 1)): w(f, s, U, 1.15 if not g else 1.3)
    for s in (2.6, 6.2, 9.1, 15.2, 18.2): w(f, s, D, red=False)
    y = f.yg(12.2) + 0.2; f.door(12.2, 1.1, y, y + 2.1, col=0x7a4038, leaves=1, case=0.1, cc=RED, depth=0.08); canopy(f, 12.2, 2.2, G + 2.85, out=1.3, col=0x8d8880); stoop(f, 12.2, 1.8)
    f.zone(f.y0, G + 3.45, LOW, 'brick', s0=0, s1=4.7); f.box('wood', 0, L, 0, 0.03, G + 3.45, G + 3.6, RED, ''); corners(f, G + 3.6, EAVE, RED); f.plinth(0.45, 0xa8a195, 0.05, 'rubble'); f.done()
    for s in (2.6, 20.1):
        a, b, h = s - 2.15, s + 2.15, 1.75
        f.quad('boards', [(a, 0.34, EAVE - 0.35), (b, 0.34, EAVE - 0.35), (s, 0.34, EAVE - 0.35 + h + 0.28)], GREEN, (*f.n, 0)); f.box('wood', a, b, 0, 0.36, EAVE - 0.47, EAVE - 0.33, RED, ''); crossgable(f, s, 4.3, h, EAVE - 0.05, sl, proj=0.34, roof=0x918d88, board=RED)
    # the west gable
    f = front(NW, SW, gable(13.6, EAVE, RIDGE), 4)
    for s in (2.6, 6.8, 11.0): w(f, s, U)
    for s in (3.4, 10.2): w(f, s, D, red=False)
    f.win(6.8, 1.15, G + 8.5, G + 9.25, panes=(3, 1), case=0.08, cc=0xe9e6dc, **o); f.box('wood', 0, f.L, 0, 0.03, G + 3.45, G + 3.58, dim(GREEN, 0.85), ''); corners(f, G - 0.1, EAVE, RED); f.plinth(0.45, LOW, 0.04, 'rubble'); f.done()
    PL.house(B, X, Z, GREEN, hide=True)
    grey_roof(k, PL, [SE, NE, NW, SW], ((*mid(SE, NE), RIDGE), (*mid(NW, SW), RIDGE)), EAVE, 0x918b84, over=0.7, soffit=0x6f8a6c)
    e, n = (NE[0] - NW[0], NE[1] - NW[1]), (NE[0] - SE[0], NE[1] - SE[1]); le, ln = math.hypot(*e), math.hypot(*n); e, n = (e[0] / le, e[1] / le), (n[0] / ln, n[1] / ln); c = mid(mid(NE, SE), mid(NW, SW))
    for a, b, top, wd in ((8.2, 1.4, 63.7, 0.9), (8.6, -1.9, 63.2, 0.7), (1.2, 1.0, 63.8, 1.1), (-6.6, 1.5, 63.7, 0.9), (-7.6, -1.6, 63.3, 0.8)):
        x, z = c[0] + e[0] * a + n[0] * b, c[1] + e[1] * a + n[1] * b; chimney(k, PL, x, z, 60.9, top, wd, 0.5, 0xc9bda8 if wd > 0.85 else 0xb98a72, turn=n, cap=0xb8b0a4)
    k.shade(1.2, 24, 0.75); PL.save({'maja': k})


# Lai 5: the pharmacy, one long low storey of light green boards, and its shed under a green sheet roof
def lai5():
    B, X, Z = 5061, 15663.0, 2301.6; G = 50.85; PL = place.Place('tapa-lai5', (X, Z), G); k = Kit(PL.y0, 52); EAVE, RIDGE = 54.0, 57.35
    NW, NE, SE, SW = (15658.53, 2292.5), (15668.86, 2292.6), (15667.29, 2304.27), (15657.1, 2303.6); COL, TRIM, DOOR = 0xa9d38c, 0x3f7a55, 0x2f8a55
    def front(a, b, top, seed, col=COL): return PL.front(k, a, b, top, col, cut=False, proud=0.02, seed=seed, lit=0.14, part='boards', foot=0.92)
    def w(f, s, y=G + 0.9, wd=1.5, h=1.45): f.win(s, wd, y, y + h, panes=(4, 3), case=0.12, cc=TRIM, frame=0xf6f5f1, sill=None, depth=0.06, mull=0.1)
    # the street (east), from the south: a window, the sign, the green door under its canopy on two scrolls
    f = front(SE, NE, EAVE, 1); L = f.L
    w(f, 2.35); w(f, 8.9); y = f.yg(5.4) + 0.28; f.door(5.55, 1.3, y, y + 2.15, col=DOOR, leaves=1, case=0.08, cc=TRIM, depth=0.08, kind='plank'); f.box('glass', 5.2, 5.32, -0.07, -0.05, y + 1.2, y + 1.85, 0x26343a, '')
    n = 9; a, b = 4.35, 6.8
    for i in range(n): p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; f.quad('concrete', [(p, 0, G + 3.02), (q, 0, G + 3.02), (q, 1.35, G + 2.58), (p, 1.35, G + 2.58)], dim(0xa7a198, 1.05 if i % 2 else 0.93), (*f.n, 2.5))
    f.box('wood', a, b, 1.3, 1.36, G + 2.46, G + 2.58, TRIM, ''); f.box('wood', a + 0.1, b - 0.1, 0, 0.06, G + 2.8, G + 3.02, TRIM, '')
    for s in (a + 0.14, b - 0.14):
        k.bar('metal', f.P(s, 0, G + 1.85), f.P(s, 1.28, G + 2.5), 0.03, 0.03, IRON); r = [(0.42 - 0.052 * t, t * 0.62) for t in range(9)]
        for cx, cy, sg in ((0.42, 2.34, 1), (0.95, 2.44, -1)): k.tube('metal', [f.P(s, cx + 0.62 * q * math.cos(sg * v + 0.6), G + cy + 0.62 * q * math.sin(sg * v + 0.6)) for q, v in r], 0.012, IRON, 4)
    f.box('plaster', 3.45, 4.25, 0, 0.035, G + 1.35, G + 2.6, 0xf6f4ee, ''); f.sign(3.85, G + 2.3, 'a', 0.22, 0xcf3b3a, 0.01, 'plaster', 0.036); f.sign(3.85, G + 2.05, 'JAAMA', 0.1, 0xcf3b3a, 0.006, 'plaster', 0.036); f.sign(3.85, G + 1.88, 'APTEEK', 0.1, 0xcf3b3a, 0.006, 'plaster', 0.036)
    for i in range(3): f.box('plaster', 3.6, 4.1, 0.035, 0.038, G + 1.5 + 0.1 * i, G + 1.53 + 0.1 * i, 0xd98a86, '')
    f.box('concrete', 4.6, 6.5, 0, 1.0, f.y0, f.yg(5.5) + 0.24, 0xaaa69c, 'b'); corners(f, G - 0.1, EAVE, 0xc3e0a8, 0.16); f.plinth(0.35, 0x4a7358, 0.04, 'concrete'); f.done()
    f = front(NE, NW, gable(10.33, EAVE, RIDGE), 2); w(f, 3.2, wd=1.1); w(f, 7.2, wd=1.1); f.win(5.16, 0.9, G + 4.45, G + 5.35, panes=(2, 2), case=0.1, cc=TRIM, sill=None, depth=0.06); f.box('wood', 0, f.L, 0, 0.03, EAVE - 0.05, EAVE + 0.1, TRIM, ''); corners(f, G - 0.1, EAVE, 0xc3e0a8, 0.16); f.plinth(0.35, 0x4a7358, 0.04, 'concrete'); f.done()
    f = front(NW, SW, EAVE, 3)
    for s in (2.0, 8.9): w(f, s, wd=1.1)
    y = f.yg(5.6) + 0.2; f.door(5.6, 1.0, y, y + 2.05, col=DOOR, leaves=1, case=0.08, cc=TRIM, depth=0.08); canopy(f, 5.6, 1.9, G + 2.7, out=1.1, col=0x6f8a74); corners(f, G - 0.1, EAVE, 0xc3e0a8, 0.16); f.plinth(0.35, 0x4a7358, 0.04, 'concrete'); f.done()
    f = front(SW, SE, gable(10.21, EAVE, RIDGE), 4); f.win(5.1, 0.9, G + 4.45, G + 5.35, panes=(2, 2), case=0.1, cc=TRIM, sill=None, depth=0.06); f.box('wood', 0, f.L, 0, 0.03, EAVE - 0.05, EAVE + 0.1, TRIM, ''); f.done()
    grey_roof(k, PL, [NW, NE, SE, SW], ((*mid(NW, NE), RIDGE), (*mid(SE, SW), RIDGE)), EAVE, 0xa8a199, over=0.5, soffit=0x9cc487, gut=0x5f8a6c)
    # the shed: two pale garage doors to the street, a lower roof of green sheets
    a, b, c, d = (15666.45, 2304.15), (15665.56, 2310.71), (15657.29, 2309.6), (15658.11, 2303.7); E2, R2 = 53.5, 55.1; PALE = 0xb5dcb6
    f = front(b, a, E2, 5, 0xbfe0b4); L = f.L
    for s in (1.9, 4.75): y = f.yg(s) + 0.05; f.door(s, 2.35, y, y + 2.25, col=PALE, leaves=2, case=0.1, cc=0x9fcfa6, depth=0.06, kind='plank')
    f.done(); f = front(c, b, gable(8.34, E2, R2), 6, 0xbfe0b4); f.win(4.2, 1.0, G + 1.3, G + 2.3, panes=(2, 1), case=0.1, cc=TRIM, sill=None, depth=0.06); corners(f, G - 0.1, E2, TRIM, 0.14); f.done(); f = front(d, c, E2, 7, 0xbfe0b4); f.done()
    PL.house(B, X, Z, COL, hide=True); sheetroof(k, PL, [c, b, a, d], ((*mid(c, b), R2), (*mid(a, d), R2)), E2, 0x7ba98d, over=0.35, pitch=0.6, gut=0x5f8a6c, soffit=0x9cc487)
    k.shade(1.2, 24, 0.75); PL.save({'maja': k})


# Lai 10: two storeys of cream plaster with dark green casements in pale surrounds, its ends of bare limestone under a brick edge
def lai10():
    B, X, Z = 5066, 15684.8, 2313.8; G = 50.85; EAVE, RIDGE = 57.7, 60.4; PL = place.Place('tapa-lai10', (X, Z), G); k = Kit(PL.y0, 53)
    NE, NW, SW, SE = (15692.27, 2303.8), (15680.85, 2301.98), (15677.38, 2323.75), (15688.8, 2325.57); COL, SUR, GRN = 0xeed9a2, 0xe6e4da, 0x3f6f5c
    def front(a, b, top, seed, col=COL, part='plaster'): return PL.front(k, a, b, top, col, cut=False, proud=0.02, seed=seed, lit=0.14, part=part)
    def w(f, s, y, wd=1.05, h=1.6): f.win(s, wd, y, y + h, panes=(2, 2), trans=0.68, case=0.17, cc=SUR, cp=0.03, frame=GRN, sill=0xd6d3c8, depth=0.13, mull=0.09)
    Y = (G + 0.8, G + 4.0)
    f = front(NW, SW, EAVE, 1); L = f.L                                   # the street (west), from the north
    for i, s in enumerate((1.95, 4.75, 7.8, 11.0, 14.15, 17.2, 20.0)):
        w(f, s, Y[1])
        if i != 4: w(f, s, Y[0], 1.6 if i == 3 else 1.05)
    y = f.yg(14.15) + 0.2; f.door(14.15, 1.2, y, y + 2.15, col=0x466b5a, leaves=2, light=0.18, case=0.14, cc=SUR, depth=0.16); canopy(f, 14.15, 2.7, G + 2.95, out=1.2, drop=0.35, col=0x5a5a60); stoop(f, 14.15, 1.8)
    f.string(0, L, EAVE - 0.42, 0xf3efe2, 0.4, 0.16); f.plinth(0.4, 0xa9a298, 0.04, 'concrete'); f.done(); f.pipe(0.2, f.yg(0), EAVE - 0.05, ZINC, 0.06); f.pipe(L - 0.2, f.yg(L), EAVE - 0.05, ZINC, 0.06)
    f = front(SE, NE, EAVE, 2); L = f.L                                   # the yard (east)
    for i, s in enumerate((2.0, 4.9, 7.9, 11.0, 14.1, 17.1, 20.0)):
        w(f, s, Y[1])
        if i != 3: w(f, s, Y[0])
    y = f.yg(11) + 0.2; f.door(11.0, 1.2, y, y + 2.3, col=0x466b5a, leaves=1, case=0.14, cc=SUR, depth=0.16); canopy(f, 11.0, 2.2, G + 2.85, out=1.2, col=0x5a5a60); f.string(0, L, EAVE - 0.42, 0xf3efe2, 0.4, 0.16); f.plinth(0.4, 0xa9a298, 0.04, 'concrete'); f.done()
    f = front(SW, SE, gable(11.56, EAVE, RIDGE), 3); L = f.L               # the station's end (south): plaster
    for s in (3.5, 8.0):
        for y in Y: w(f, s, y)
    f.string(0, L, G + 3.3, 0xe9e2cc, 0.12, 0.06); f.plinth(0.4, 0xa9a298, 0.04, 'concrete'); f.done()
    f = front(NE, NW, gable(11.56, EAVE, RIDGE), 4, 0xc4a97c, 'rubble'); L = f.L      # the crossing's end (north): bare limestone over stained plaster, brick up its rakes
    f.zone(f.y0, G + 3.3, 0xbf9a72, 'plaster'); f.box('plaster', -0.03, L + 0.03, 0, 0.1, G + 3.26, G + 3.38, 0xe9e6de, '')
    for s0, y0, s1, y1 in ((0, EAVE, L / 2, RIDGE), (L / 2, RIDGE, L, EAVE)): f.slope('brick', s0, y0 - 0.34, s1, y1 - 0.34, 0.3, 0.07, 0xb5644c)
    for e in (0, L - 0.62): f.box('brick', e, e + 0.62, 0, 0.05, EAVE - 1.3, EAVE - 0.25, 0xb5644c, '')
    for e in (0, L - 1.3): f.box('brick', e, e + 1.3, 0, 0.07, EAVE - 0.75, EAVE - 0.45, 0xb5644c, '')
    f.box('plaster', L - 0.32, L, 0, 0.03, f.y0, EAVE - 1.3, 0xe9d3a0, ''); f.done()
    PL.house(B, X, Z, COL, hide=True); sheetroof(k, PL, [NE, NW, SW, SE], ((*mid(NE, NW), RIDGE), (*mid(SW, SE), RIDGE)), EAVE, 0xa9b1b8, over=0.42, pitch=0.6, gut=0xb4b8b8, soffit=0xe6dfcd)
    for t in (0.27, 0.5, 0.68): p = mid(mid(NE, NW), mid(SW, SE), t); chimney(k, PL, *p, 59.8, 61.2, 1.1, 0.5, 0xb77860, turn=(0.158, 0.987) if False else (-0.158, 0.987), cap=0xa38a7a)
    k.shade(1.2, 24, 0.75); PL.save({'maja': k})


# Lai 7: the empty limestone house on Põllu's corner: pale ashlar, hoods with ears over every opening, a gable with scrolls at each end of its front
def ears(f, s, w, y, col, dn=0.85):
    """A stone hood with ears: a moulding over the opening stepped up in its middle, its ends hanging down beside it, a keystone."""
    a, b, p, t = s - w / 2 - 0.3, s + w / 2 + 0.3, 0.08, 0.09; h = y + 0.28
    f.box('ashlar', a, s - 0.16, 0, p, h, h + t, col, ''); f.box('ashlar', s + 0.16, b, 0, p, h, h + t, col, ''); f.box('ashlar', s - 0.13, s + 0.13, 0, p * 1.2, y, h + t + 0.03, col, '')
    for e in (a, b - t): f.box('ashlar', e, e + t, 0, p, h - dn, h, col, ''); f.box('ashlar', e - 0.03, e + t + 0.03, 0, p * 1.5, h - dn - 0.14, h - dn, col, '')
    n = 5
    for i in range(n):                                                    # (the flat arch's stones)
        q = s - w / 2 - 0.12 + (w + 0.24) * i / n
        if abs(i - (n - 1) / 2) > 0.4: f.box('ashlar', q + 0.015, q + (w + 0.24) / n - 0.015, 0, 0.012, y, y + 0.22, dim(col, 1.03), '')


def scroll(f, s, y, r, col, turn=1, t=0.045):
    """A scroll in the stone, its tail running up from it."""
    P = [(r * (1 - 0.085 * i), i * 0.62) for i in range(11)]
    pts = [f.P(s + turn * q * math.cos(v), 0.02, y + q * math.sin(v)) for q, v in P]; f.k.tube('plaster', pts, t, col, 5)
    f.k.tube('plaster', [f.P(s + turn * r, 0.02, y), f.P(s + turn * r * 0.95, 0.02, y + r * 0.9), f.P(s + turn * r * 0.35, 0.02, y + r * 1.7), f.P(s - turn * r * 0.3, 0.02, y + r * 1.9), f.P(s - turn * r * 0.45, 0.02, y + r * 1.55)], t, col, 5)


def lai7():
    B, X, Z = 4972, 15664.8, 2277.6; G = 50.75; EAVE, RIDGE = 58.7, 61.5; PL = place.Place('tapa-lai7', (X, Z), G); k = Kit(PL.y0, 54)
    SE, NE, NW, SW = (15669.46, 2287.11), (15671.42, 2268.04), (15659.15, 2268.04), (15657.19, 2287.1); COL, TR, FR, RED = 0xecdcae, 0xe2cf9f, 0x6f4a42, 0xa5584b; o = dict(tone=0x2b2726, lit=False, curtain=False)
    def front(a, b, top, seed, proud=0.02): return PL.front(k, a, b, top, COL, cut=False, proud=proud, seed=seed, lit=0.0, part='ashlar', foot=0.86)
    D, U = G + 0.75, G + 4.95; Hd, Hu = 2.35, 1.95                           # (the ground floor's openings, the upper floor's)
    def up(f, s, w=1.25, broken=False): f.win(s, w, U, U + Hu, panes=(2, 2) if w > 1.1 else (1, 2), trans=0.64, frame=FR, depth=0.24, sill=TR, mull=0.09, **o); ears(f, s, w, U + Hu, TR)
    def boarded(f, s, w=1.05, y=None, col=0x8f8479): y = D if y is None else y; q = f.cut(s, w, y, D + Hd, None, 0, 0.14); f.pane(q, q['s0'], q['s1'], y, D + Hd, 0.14, col, 'wood'); f.pane(q, q['s0'], q['s1'], y, y + 0.7, 0.12, dim(col, 1.12), 'wood'); ears(f, s, w, D + Hd, TR); f.sill(q['s0'] - 0.05, q['s1'] + 0.05, y, TR)
    def red(f, s, w): y = f.yg(s) + 0.12; q = f.door(s, w, y, D + Hd, col=RED, leaves=2 if w > 1.4 else 1, light=0.24, frame=dim(RED, 0.8), depth=0.22); f.pane(q, q['s0'] + 0.04, q['s1'] - 0.04, y + (D + Hd - y) * 0.76 + 0.05, D + Hd - 0.03, 0.16, 0x9c9388, 'wood'); f.pane(q, q['s0'], q['s1'], y, y + 0.28, 0.17, 0x8e9093, 'metal'); ears(f, s, w, D + Hd, TR)
    def strings(f, a, b):
        f.string(a, b, G + 4.05, TR, 0.18, 0.13, 'ashlar'); f.string(a, b, G + 4.8, TR, 0.13, 0.09, 'ashlar'); f.string(a, b, EAVE - 0.36, TR, 0.3, 0.22, 'ashlar')
    def foot(f): f.plinth(0.65, 0xc0ab82, 0.07, 'ashlar')
    # Lai street's front (east), from Põllu's corner (south): an end, the middle, an end
    LL = math.dist(SE, NE); at = lambda s: mid(SE, NE, s / LL); s1, s2 = 2.95, 15.65
    DE, DR = 60.45, 61.7                                                    # (the end gables' own eaves and ridge)
    for a, b, wins, seed in ((0, s1, (1.47,), 1), (s2, LL, (1.55,), 2)):
        L = b - a; m = wins[0]; h = L / 2 - 0.06; f = front(at(a), at(b), [(0, EAVE), (0.06, EAVE), (0.06, DE), (L / 2, DR), (L - 0.06, DE), (L - 0.06, EAVE), (L, EAVE)], seed, 0.1)
        up(f, m); red(f, m, 1.7 if a == 0 else 1.05); f.win(L / 2, 0.62, EAVE + 0.35, EAVE + 1.5, panes=(1, 1), head='round', rise=0.31, frame=FR, depth=0.2, sill=TR, **o)
        for i in range(9): t = math.pi * i / 8; c, q = math.cos(t), math.sin(t); r0, r1 = 0.36, 0.5 if i % 2 else 0.58; f.quad('ashlar', [(L / 2 + c0 * r, 0.05, EAVE + 1.19 + q0 * r) for c0, q0, r in ((math.cos(t - 0.13), math.sin(t - 0.13), r0), (math.cos(t - 0.13), math.sin(t - 0.13), r1), (math.cos(t + 0.13), math.sin(t + 0.13), r1), (math.cos(t + 0.13), math.sin(t + 0.13), r0))], TR, (*f.n, 0))
        for g in (-1, 1): scroll(f, L / 2 + g * 0.92, EAVE + 0.62, 0.24, TR, g); f.slope('ashlar', *((0.0, DE - 0.02, L / 2, DR) if g < 0 else (L / 2, DR, L, DE - 0.02)), 0.12, 0.14, TR)
        f.box('ashlar', 0.02, L - 0.02, 0, 0.1, DE - 0.12, DE + 0.02, TR, ''); f.box('ashlar', L / 2 - 0.16, L / 2 + 0.16, 0, 0.06, DE + 0.35, DE + 0.72, TR, '')
        strings(f, -0.04, L + 0.04); foot(f); f.done()
        sl = (RIDGE - EAVE) / 6.1; e = 0.28                                # the gable's roof and its two cheeks
        for g in (-1, 1):
            c = L / 2 + g * h; f.quad('ashlar', [(c, 0, EAVE - 0.2), (c, 0, DE), (c, -(DE - EAVE) / sl, DE), (c, -0.02, EAVE - 0.2)], COL, (f.d[0] * g, f.d[1] * g, 0))
            hh = DR - DE; Yy = lambda t: DR + 0.14 - hh * t; w_ = lambda t: L / 2 + g * h * t; n = (f.d[0] * g * hh, f.d[1] * g * hh, h); bk = lambda y: -(y - EAVE) / sl - 0.05
            f.quad('metal', [(w_(1 + e / h), 0.32, Yy(1 + e / h)), (w_(0), 0.32, Yy(0)), (w_(0), bk(DR), Yy(0)), (w_(1 + e / h), bk(DE), Yy(1 + e / h))], 0xa9b8bd, n, True)
            for i in range(9): d = 0.1 - i * 0.6; f.quad('metal', [(w_(t), d + c_, Yy(t) + 0.03) for t, c_ in ((1 + e / h, -0.02), (1 + e / h, 0.02), (0, 0.02), (0, -0.02))], 0xbccacd, n) if d > bk(DE) else None
            f.quad('metal', [(w_(1 + e / h), 0.32, Yy(1 + e / h) - 0.16), (w_(0), 0.32, Yy(0) - 0.16), (w_(0), 0.32, Yy(0)), (w_(1 + e / h), 0.32, Yy(1 + e / h))], 0x9aa8ac, (*f.n, 0))
            f.quad('ashlar', [(w_(1 + e / h), 0, Yy(1 + e / h) - 0.13), (w_(1 + e / h), 0.32, Yy(1 + e / h) - 0.13), (w_(0), 0.32, Yy(0) - 0.13), (w_(0), 0, Yy(0) - 0.13)], TR, (0, 0, -1))
            f.quad('metal', [(w_(1 + e / h), 0.32, Yy(1 + e / h) - 0.16), (w_(1 + e / h), bk(DE), Yy(1 + e / h) - 0.16), (w_(1 + e / h), bk(DE), Yy(1 + e / h)), (w_(1 + e / h), 0.32, Yy(1 + e / h))], 0x9aa8ac, (f.d[0] * g, f.d[1] * g, 0))
        if a == 0: k.lathe('metal', *f.P(0.42, 0.03, 0)[:2], [(0.0, 0), (0.0, 0)], 0x2f55a8) if False else f.box('metal', 0.28, 0.6, 0, 0.03, G + 2.9, G + 3.1, 0x33529a, ''); f.sign(0.44, G + 2.94, '7', 0.13, 0xf4f3ee, 0.006, 'plaster', 0.031) if a == 0 else None
    f = front(at(s1), at(s2), EAVE, 3); L = f.L
    for i, s in enumerate((4.2, 6.75, 9.35, 11.9, 14.35)):
        q = s - s1; up(f, q)
        if i == 0:                                                        # (the window behind its iron rays)
            f.win(q, 1.2, D, D + Hd, panes=(2, 3), trans=0.62, frame=0x9a5548, depth=0.2, sill=TR, tone=0x3a3532, lit=False, curtain=False); ears(f, q, 1.2, D + Hd, TR)
            for j in range(-4, 5): k.bar('metal', f.P(q, -0.05, D + 0.1), f.P(q + 0.14 * j, -0.05, D + 1.4 - abs(j) * 0.13), 0.022, 0.022, 0xcfc6b4)
        elif i == 2: red(f, q, 1.1)
        else: boarded(f, q, 1.05 if i == 1 else 0.95, D, 0x877c74 if i == 1 else 0xa58f78)
    f.lantern(6.9 - s1, G + 3.2, 0x4a4648); f.box('plaster', 8.5 - s1, 8.62 - s1, 0, 0.08, G + 4.4, G + 4.6, 0xeceae2, ''); strings(f, 0, L); foot(f); f.done()
    for s in (0.12, L - 0.12): f.pipe(s, G + 0.3 if s > 1 else G + 3.4, EAVE - 0.05, 0x9a938a, 0.06)
    # Põllu's gable (south), from the west
    f = front(SW, SE, gable(12.27, EAVE, RIDGE), 4); L = f.L
    for s in (3.35, 8.6): up(f, s, 1.0); boarded(f, s, 1.0, D, 0x7d736c)
    f.win(5.95, 0.72, EAVE + 0.1, EAVE + 1.65, panes=(2, 3), head='round', rise=0.36, frame=FR, depth=0.2, sill=TR, **o)
    for i in range(9): t = math.pi * i / 8; r0, r1 = 0.4, 0.55 if i % 2 else 0.64; f.quad('ashlar', [(5.95 + math.cos(t + d) * r, 0.05, EAVE + 1.29 + math.sin(t + d) * r) for d, r in ((-0.13, r0), (-0.13, r1), (0.13, r1), (0.13, r0))], TR, (*f.n, 0))
    for a, ya, b, yb in ((0, EAVE, L / 2, RIDGE), (L / 2, RIDGE, L, EAVE)): f.slope('ashlar', a, ya - 0.26, b, yb - 0.26, 0.2, 0.16, TR)
    for a, b in ((-0.05, 1.5), (L - 1.5, L + 0.05)): f.box('ashlar', a, b, 0, 0.32, EAVE - 0.3, EAVE - 0.1, TR, '')
    f.string(0, L, G + 4.05, TR, 0.18, 0.13, 'ashlar'); f.string(0, L, G + 4.8, TR, 0.13, 0.09, 'ashlar'); f.box('metal', L - 0.75, L - 0.15, 0, 0.03, G + 3.1, G + 3.26, 0x26272c, ''); f.sign(L - 0.45, G + 3.14, 'PÕLLU', 0.08, 0xf4f3ee, 0.006, 'plaster', 0.031); f.box('metal', L - 0.52, L - 0.3, 0, 0.03, G + 2.82, G + 3.0, 0x33529a, '')
    foot(f); f.done()
    # the yard (west), from the north, and the north end
    f = front(NW, SW, EAVE, 5); L = f.L
    for s in (1.95, 4.65, 7.9, 10.1, 13.0, 16.0): up(f, s, 1.15)
    for s in (4.65, 10.1, 13.0): boarded(f, s, 1.1, D, 0x6f6660)
    for s in (7.9, 16.0): red(f, s, 1.1)
    strings(f, 0, L); foot(f); f.done(); f.pipe(6.4, G + 0.3, EAVE - 0.05, 0x9a938a, 0.06); f = front(NE, NW, gable(12.27, EAVE, RIDGE), 6); f.string(0, f.L, G + 4.05, TR, 0.18, 0.13, 'ashlar'); foot(f); f.done()
    PL.house(B, X, Z, COL, hide=True); sheetroof(k, PL, [SW, SE, NE, NW], ((*mid(SW, SE), RIDGE), (*mid(NE, NW), RIDGE)), EAVE, 0xa9b8bd, over=0.45, pitch=0.6, gut=0xdfe3e2, soffit=0xc9b384)
    for t in (0.24, 0.53, 0.79): p = mid(mid(NE, NW), mid(SW, SE), t); chimney(k, PL, p[0] - 0.35, p[1], 60.9, 62.5, 0.95, 0.55, 0xcdbd97, turn=(-0.103, 0.995), cap=0xa99f8c)
    k.shade(1.2, 24, 0.8); PL.save({'maja': k})


# Lai 9: two storeys of weathered red logs behind boards, white windows, a red foot
def lai9():
    B, X, Z = 5006, 15668.5, 2257.1; G = 50.5; EAVE, RIDGE = 56.1, 58.4; PL = place.Place('tapa-lai9', (X, Z), G); k = Kit(PL.y0, 55)
    SE, NE, NW, SW = (15672.84, 2266.25), (15674.96, 2249.45), (15664.1, 2248.05), (15661.99, 2264.86); COL, RED, W_ = 0xa9705c, 0xc04a45, 0xf6f5f1
    def front(a, b, top, seed): f = PL.front(k, a, b, top, COL, cut=False, proud=0.02, seed=seed, lit=0.14, part='boards'); return f
    def w(f, s, y, wd=0.95, h=1.2, two=False): f.win(s, wd, y, y + h, panes=(2, 2) if wd > 0.8 else (1, 2), trans=0.7, case=0.09, cc=W_ if two else 0xb7a08e, frame=W_, sill=None, depth=0.07)
    def close(f, red=True):
        if red: f.zone(f.y0, G + 1.05, RED)
        f.box('wood', 0, f.L, 0, 0.05, G + 2.85, G + 2.96, dim(COL, 0.8), ''); corners(f, G + (1.05 if red else 0), EAVE, dim(COL, 0.86), 0.18); f.plinth(0.25, 0x9a948a, 0.04, 'rubble'); f.done()
    f = front(SE, NE, EAVE, 1)                                             # the street (east), from the south
    for i, s in enumerate((2.3, 5.2, 8.3, 11.4, 14.4)):
        w(f, s, G + 3.5, two=i % 3 == 0)
        if i != 2: w(f, s, G + 0.75, 1.0, 1.4, True)
    y = f.yg(8.3) + 0.14; f.door(8.3, 1.1, y, y + 2.0, col=0xc6413f, leaves=1, case=0.09, cc=RED, depth=0.1); canopy(f, 8.3, 2.8, G + 2.75, out=1.35, drop=0.55, col=0x8d8880); stoop(f, 8.3, 1.6, 0.8); close(f)
    f = front(NW, SW, EAVE, 2)                                             # the yard
    for s in (1.7, 4.0, 6.6, 9.8, 13.0, 15.3): w(f, s, G + 3.5, 0.8 if s in (6.6, 13.0) else 0.95, two=True)
    for s in (2.6, 9.8, 13.0): w(f, s, G + 0.75, 1.0, 1.4, True)
    y = f.yg(6.2) + 0.2; f.door(6.2, 1.0, y, y + 2.05, col=0x7b4a40, leaves=1, case=0.09, cc=0xb7a08e, depth=0.1); canopy(f, 6.2, 2.0, G + 2.65, out=1.2, col=0x8d8880); close(f, False)
    for a, b, seed in ((SW, SE, 3), (NE, NW, 4)):
        f = front(a, b, gable(10.95, EAVE, RIDGE), seed)
        for s in ((3.0, 7.9) if seed == 4 else (5.4,)): w(f, s, G + 3.5, two=True); w(f, s, G + 0.75, two=True)
        close(f, seed == 4)
    PL.house(B, X, Z, COL, hide=True); grey_roof(k, PL, [SW, SE, NE, NW], ((*mid(SW, SE), RIDGE), (*mid(NE, NW), RIDGE)), EAVE, 0x9c9789, over=0.55, soffit=0x8a6354)
    A, C = mid(SW, SE), mid(NE, NW)
    for t, d in ((0.3, 0.0), (0.72, 0.5)): p = mid(A, C, t); chimney(k, PL, p[0] - d, p[1], 57.9, 59.6, 0.95, 0.6, 0xb27e68, turn=(0.125, -0.992))
    for t, r, h in ((0.03, 0.5, 59.4), (0.1, 0.4, 59.0), (0.9, 0.42, 59.1)):   # dishes on their masts, an aerial
        p = PL.uv(mid(A, C, t)); k.tube('metal', [(*p, 57.8), (*p, h)], 0.03, 0x8a8a8e, 5); n = 10; Cn = (p[0] + 0.25, p[1] + 0.12, h)
        for i in range(n):
            u, v = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; q = lambda t_: (Cn[0] + 0.12, Cn[1] + r * math.cos(t_), Cn[2] + r * math.sin(t_)); k.face('metal', [Cn, q(u), q(v)], 0xb9b7b5, (1, 0, 0.2)); k.face('metal', [Cn, q(u), q(v)], 0x8f8d8c, (-1, 0, -0.2))
    p = PL.uv(mid(A, C, 0.2)); k.tube('metal', [(*p, 57.9), (*p, 61.0)], 0.025, 0x77777c, 4)
    for y in (60.1, 60.45, 60.8): k.bar('metal', (p[0] - 0.7, p[1], y), (p[0] + 0.7, p[1], y), 0.02, 0.02, 0x77777c)
    # the red board gate between it and the stone house
    a, b = (15671.7, 2267.9), (15672.7, 2266.6); f = PL.front(k, a, b, G + 2.3, 0xa4584c, cut=False, proud=0.0, seed=9, part='boards'); f.box('wood', 0, f.L, 0, 0.05, G + 2.22, G + 2.34, 0x8d4c42, ''); f.done()
    k.shade(1.2, 24, 0.75); PL.save({'maja': k})


# Lai 12: the long hall of pale yellow brick, strips of brick lamellae up its walls with a small window in each
def lai12():
    B, X, Z = 5032, 15707.6, 2268.0; G = 50.7; PL = place.Place('tapa-lai12', (X, Z), G); k = Kit(PL.y0, 56); W = walls(B, X, Z); COL, DK = 0xd9c8a6, 0x57545a
    def strip(f, s, top, w=2.1, win=True):
        f.zone(G + 0.95, top - 0.3, dim(COL, 0.6), s0=s - w / 2, s1=s + w / 2); y = G + 1.05; a = G + 3.9
        while y < top - 0.5:
            if win and a - 0.25 < y < a + 1.45:
                for g in (-1, 1): f.box('brick', *sorted((s + g * w / 2, s + g * 0.62)), 0, 0.09, y, y + 0.17, COL, '')
            else: f.box('brick', s - w / 2, s + w / 2, 0, 0.09, y, y + 0.17, COL, '')
            y += 0.34
        if win: f.win(s, 1.1, a, a + 1.3, panes=(2, 1), frame=PVC, sill=0xd8d6d0, depth=0.12, curtain=False)
    for w in W:
        if w[2] < 3.0: continue
        T = tops(B, X, Z, w); top = min(t[1] for t in T); f = PL.front(k, w[0], w[1], T, COL, proud=0.05, seed=round(w[2]), lit=0.05, part='brick', foot=0.92); L = f.L; m = mid(w[0], w[1]); S = ()
        if L > 38 and L < 41 and f.n[0] < -0.9: S = (4.0, 12.0, 19.8, 27.7, 35.7)
        elif 33 < L < 35 and f.n[0] < -0.8: S = (2.9, 10.2, 17.7, 25.2, 31.6)
        elif L > 40: S = tuple(L * (i + 0.5) / 6 for i in range(6)) if L > 45 else ()
        elif f.n[0] < -0.9 and L > 11 and m[1] < 2240:
            for s in (L * 0.28, L * 0.72): f.win(s, 1.5, G + 5.0, G + 6.2, panes=(2, 1), frame=PVC, sill=0xd8d6d0, depth=0.12, curtain=False)
        for s in S: strip(f, s, top)
        f.plinth(0.9, 0xc5c1b7, 0.06, 'concrete')
        for (s0, y0), (s1, y1) in zip(T, T[1:]):
            if s1 - s0 > 0.05: f.slope('metal', s0, y0 - 0.16, s1, y1 - 0.16, 0.24, 0.12, DK)
        f.done()
        for i in range(1, round(L / 16)): f.pipe(L * i / round(L / 16) + 1.9, G + 0.1, f.topat(L * i / round(L / 16)) - 0.05, 0x4d4a4c, 0.06)
    PL.house(B, X, Z, COL); k.shade(1.2, 24, 0.75); PL.save({'maja': k})


ALL = ('uleviste', 'valve20', 'valve22', 'valve24', 'pollu6', 'lai1', 'lai5', 'lai7', 'lai9', 'lai10', 'lai12')
if __name__ == '__main__':
    for name in sys.argv[1:] or ALL: globals()[name]()
