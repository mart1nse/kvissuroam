"""Lepakonaukio, the bat's square (24 Dec 2026). A warehouse stood here, across Porkkalankatu from the fuel station where the first Friday cruises gathered: young people
moved into it in 1979, and for twenty years it was the city's house of rock bands, with a free radio's studio in its cellar, whose DJs played for the cruisers. It was pulled
down in 1999 and offices took its place; the name stayed on the square. What is built is a piece of it come back for a night: a broken gable of brick and old plaster,
painted by whoever had paint, a bat of neon over it, a stage with the band's things left standing, the radio in a container under its mast, sofas, and cars with their noses to the stage.
    <Blender python> tools/hel/blender/cars_lepakko.py"""
import math
from contextlib import contextmanager
from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from blocks import mural
from carlife import AMBER, COOL, CYAN, DARK, Life, M, PINK, RED, RUBBER, STEEL, VIOLET, WARM, WHITE, WOOD, dim, hold, mixed, outline

L = Life('cars_lepakko', (-1757.0, 10405.0)); R = L.r


@contextmanager
def on(y):
    """What is set down meanwhile stands at height y (the stage), not on the ground."""
    g = M.ground; M.ground = lambda x, z: y
    try: yield
    finally: M.ground = g


def tris(g): return [list(t.exterior.coords)[:3] for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' for t in constrained_delaunay_triangles(p).geoms]
def plate(T, part, g, v, y, col, s=1, lit=False):
    """A flat shape (u, height) standing in the plane v, seen from +v (s 1) or from behind (s -1)."""
    for t in tris(g): T.face(part, [(p[0], v, y + p[1]) for p in t], col, (0, s, 0), lit)
def rim(T, part, g, v0, v1, y, col):
    """The edge of such a shape, and of the holes in it, from v0 to v1."""
    for p in getattr(g, 'geoms', [g]):
        for i, ring in enumerate((p.exterior, *p.interiors)):
            c = list(ring.coords); k = 1 if (sum(q[0] * r[1] - r[0] * q[1] for q, r in zip(c, c[1:])) > 0) == (i == 0) else -1
            for q, r in zip(c, c[1:]): T.face(part, [(q[0], v0, y + q[1]), (r[0], v0, y + r[1]), (r[0], v1, y + r[1]), (q[0], v1, y + q[1])], col, (k * (r[1] - q[1]), 0, k * (q[0] - r[0])))



# ---- what is left of the warehouse: its gable, brick where the plaster fell, a door for lorries, windows with the light of a gig in them
WX, WZ, WD = -1759.5, 10394.4, -2.1; T = L.T(WX, WZ, WD); F = T.small(); lo, y = L.foot(T, -9, 9, -0.3, 0.3)
out = Polygon([(-9, -0.6), (9, -0.6), (9.0, 2.2), (8.6, 2.5), (8.5, 3.3), (7.7, 3.5), (7.5, 4.4), (6.6, 4.55), (6.45, 5.5), (5.2, 5.7), (5.05, 6.4), (3.3, 6.45), (3.25, 7.05), (-3.25, 7.05), (-3.3, 6.45), (-5.4, 6.45), (-5.5, 5.75), (-6.9, 5.7), (-7.0, 5.0), (-8.1, 4.8), (-8.3, 3.7), (-9, 3.5)])
door = Polygon([(-1.9, 0), (1.9, 0), (1.9, 3.5), (1.3, 3.85), (0.5, 4.02), (-0.5, 4.02), (-1.3, 3.85), (-1.9, 3.5)]); wins = [box(u, 4.45, u + 1.05, 5.45) for u in (-5.05, -3.2, 2.15, 4.0)] + [box(-0.55, 5.35, 0.55, 6.35)]
body = out.difference(unary_union([door, *wins])); dirt = lambda c: (lambda u, v, q: mixed(c, 0x6d5a58, max(0, 0.45 - (q - y) * 0.35) + 0.12 * math.sin(u * 1.7) ** 2)); hold(0.7)
for s in (1, -1): plate(T, 'brick', body, s * 0.22, y, dirt(0xb98778), s)
rim(T, 'brick', body, -0.22, 0.22, y, 0xa87a6c); chip = lambda u, q, r: Polygon([(u + r * math.cos(e) * k * 1.25, q + r * math.sin(e) * k) for e, k in ((2 * math.pi * (i + R.uniform(-0.3, 0.3)) / 11, R.uniform(0.6, 1.15)) for i in range(11))]).buffer(0)
fallen = [chip(u, q, r) for u, q, r in ((-7.6, 4.0, 0.7), (-6.3, 5.3, 0.45), (-2.2, 6.2, 0.8), (-1.5, 4.75, 0.42), (1.5, 6.5, 0.5), (3.2, 5.9, 0.5), (5.6, 5.0, 0.55), (6.9, 3.6, 0.8), (-5.8, 3.35, 0.4), (0.2, 4.6, 0.3), (8.2, 1.5, 0.7), (-8.4, 1.3, 0.6))]; ragged = LineString([(u / 3, 0.28 + 0.2 * math.sin(u * 1.9) + 0.12 * math.sin(u * 4.1)) for u in range(-28, 29)]).buffer(0.25, 1)
skin = body.buffer(-0.24, join_style=2).difference(unary_union([*fallen, ragged, *[w.buffer(0.14, join_style=2) for w in wins], door.buffer(0.22, join_style=2)])).simplify(0.06); skin = unary_union([p for p in getattr(skin, 'geoms', [skin]) if p.area > 0.3])
plate(T, 'plaster', skin, 0.255, y, dirt(0xead7b6), 1); rim(T, 'plaster', skin, 0.22, 0.255, y, 0xd9c5a4)
for w in wins:                                                          # (lintel, sill, the glow behind old panes)
    a, b, c, d = w.bounds; T.box('concrete', a - 0.12, c + 0.12, 0.2, 0.32, y + d, y + d + 0.16, 0xc9c0b2, 'n'); T.box('concrete', a - 0.08, c + 0.08, 0.2, 0.38, y + b - 0.09, y + b, 0xc9c0b2, 'n'); hold(0.2)
    T.face('lamp', [(a, 0.02, y + b), (c, 0.02, y + b), (c, 0.02, y + d), (a, 0.02, y + d)], lambda u, v, q, b=b, d=d: mixed(0xff7ab8, 0x8a5ad0, (q - y - b) / (d - b)), (0, 1, 0), True); hold(0.6)
    for e in (1, 2): F.box('metal', a + (c - a) * e / 3 - 0.02, a + (c - a) * e / 3 + 0.02, 0.04, 0.09, y + b, y + d, 0x3b3440, 'nbt'); F.box('metal', a, c, 0.04, 0.085, y + b + (d - b) * e / 3 - 0.02, y + b + (d - b) * e / 3 + 0.02, 0x3b3440, 'nwe')
hold(0.6); plate(T, 'wood', door, -0.02, y, lambda u, v, q: mixed(0x4a5f78, 0x37304a, min(1, (q - y) / 4)), 1); plate(T, 'wood', door, -0.1, y, 0x4a5f78, -1)
for e in (-1.25, -0.63, 0.63, 1.25): F.box('wood', e - 0.015, e + 0.015, -0.02, 0.0, y, y + 3.8, 0x2f3346, 'nbt')
F.box('metal', -0.02, 0.02, -0.02, 0.02, y, y + 4.0, 0x24222c, 'n'); [F.box('metal', *sorted((s * 0.05, s * 1.85)), -0.02, 0.015, y + e, y + e + 0.1, 0x6d7280, 'n') for s in (-1, 1) for e in (0.5, 2.9)]
hold(0.55)
for a, b, s in ((-8.5, -2.25, 5), (2.25, 8.35, 'bassot')): mural(L.k, (lambda e, o, q, a=a: (*T.P(a + e, 0.26 + o), q)), T.D((0, 1, 0)), 0.0, b - a, y + 0.35, y + 3.05, seed=s, near=L.f)
hold(1.0)
for s, a, b in ((1, (-9, 0), (9, 0)),): L.S.wall(L.xz(T, *a), L.xz(T, *b), top=y + 3, both=True)
for e in (-6.2, 6.2): L.halo(T, e, 0.3, y + 3.9, 2.6, 2.2, VIOLET, 0.16)
# (rubble at its broken end, a board propped against it)
for i in range(15): a = R.uniform(6.6, 9.7); b = R.uniform(-0.7, 1.0); q = R.uniform(0.09, 0.2); t = L.T(*L.xz(T, a, b), R.uniform(0, 90)).small(); g = L.gy(t); hold(0.7); t.box('brick' if i % 3 else 'plaster', -q, q, -q * 0.6, q * 0.6, g - 0.02, g + q * 0.9, (0xb98778, 0xa87a6c, 0xdccaa8)[i % 3]); hold(1.0)

# ---- the sheet somebody hung over the door
n = 10; hold(0.4); c = lambda t: y + 4.17 - 0.1 * (1 - (2 * t - 1) ** 2)
for i in range(n): t0, t1 = i / n, (i + 1) / n; T.face('sheet', [((t0 - 0.5) * 4.6, 0.33 + 0.04 * math.sin(t0 * 14), c(t0)), ((t1 - 0.5) * 4.6, 0.33 + 0.04 * math.sin(t1 * 14), c(t1)), ((t1 - 0.5) * 4.6, 0.33, c(t1) + 0.86), ((t0 - 0.5) * 4.6, 0.33, c(t0) + 0.86)], lambda u, v, q: dim(0xf4ecd8, 0.95 + 0.05 * math.sin(u * 5)), (0, 1, 0))
G, _ = outline('TALO ELÄÄ!', 0.5, 'slant')
for P, _ in G: F.face('paint', [(p[0], 0.4, c(p[0] / 4.6 + 0.5) + 0.17 + p[1]) for p in P], 0xa03458, (0, 1, 0))
hold(1.0)

# ---- the bat: a dark shape on two struts over the gable, bent tube round it, the bones of its wings, two eyes
S, BY = 4.1, y + 8.75; half = [(0.0, 0.2), (0.05, 0.24), (0.1, 0.42), (0.155, 0.24), (0.2, 0.17), (0.3, 0.2), (0.44, 0.38), (0.62, 0.42), (0.82, 0.36), (1.0, 0.17), (0.92, 0.11), (0.83, 0.06), (0.76, -0.08), (0.7, -0.0), (0.62, 0.0), (0.54, -0.18), (0.46, -0.08), (0.37, -0.09), (0.28, -0.29), (0.2, -0.2), (0.1, -0.23), (0.0, -0.42)]
bat = [(p * S, q * S) for p, q in half] + [(-p * S, q * S) for p, q in half[-2:0:-1]]; B = Polygon(bat); hold(0.35)
plate(T, 'paint', B, 0.05, BY, 0x3a2f5c, 1); plate(T, 'paint', B, -0.09, BY, 0x2f2a44, -1); rim(T, 'paint', B, -0.09, 0.05, BY, 0x5a4a86); hold(1.0)
L.tube(T, [(p, 0.12, BY + q) for p, q in bat + bat[:1]], PINK, 0.045, 5)
for s in (-1, 1):
    k = (s * 0.44 * S, BY + 0.38 * S)
    for a, b in ((0.76, -0.08), (0.54, -0.18), (0.28, -0.29)): m = ((0.44 + a) / 2 + 0.05, (0.38 + b) / 2 + 0.05); L.tube(T, [(k[0], 0.11, k[1] - 0.05), (s * m[0] * S, 0.11, BY + m[1] * S), (s * a * S * 0.985, 0.11, BY + b * S + 0.12)], VIOLET, 0.026, 4)
    hold(0.15); T.face('lamp', [(s * S * 0.05 + s * 0.13 * math.cos(q) * (1 + 0.4 * math.sin(q)), 0.09, BY + 0.12 * S + 0.075 * math.sin(q)) for q in (2 * math.pi * i / 8 for i in range(8))], 0xffd76a, (0, 1, 0), True); hold(1.0)
    T.bar('metal', (s * 1.3, -0.3, y + 5.2), (s * 1.3, -0.12, BY + 0.6), 0.1, 0.1, 0x4a4b54); T.bar('metal', (s * 1.3, -0.3, y + 6.2), (s * 2.6, -0.12, BY + 0.9), 0.06, 0.06, 0x4a4b54)
L.halo(T, 0, 0.0, BY + 0.2, S * 1.3, S * 0.75, 0xc070ff, 0.42, 18); L.pool(*L.xz(T, 0, 3.5), 8.0, 0xd070ff, 0.2, 18, oval=1.3, deg=WD)

# ---- the stage: boards on a frame of pipe, bulbs along its edge, the band gone for a sausage
D0, D1, DW, DH = 0.55, 5.4, 4.7, 0.95; hold(0.7); sy = y + DH
for i in range(12): T.box('wood', -DW, DW, D0 + (D1 - D0) * i / 12, D0 + (D1 - D0) * (i + 1) / 12 - 0.02, sy - 0.05, sy, dim(0x7a6a62, 0.86 + 0.2 * ((i * 5) % 4) / 3), 'b' if 0 < i < 11 else '')
for e in [-DW + 0.05 + (2 * DW - 0.1) * i / 6 for i in range(7)]: T.box('metal', e - 0.03, e + 0.03, D1 - 0.08, D1 - 0.02, lo - 0.2, sy - 0.05, 0x9aa1a8, 'bt')
for i in range(6): a = -DW + 0.05 + (2 * DW - 0.1) * i / 6; F.bar('metal', (a, D1 - 0.05, y + 0.02), (a + 1.55, D1 - 0.05, sy - 0.08), 0.035, 0.035, 0x9aa1a8)
for i in range(48):                                                     # (a curtain round its foot, in folds)
    e = -DW + 0.1 + (2 * DW - 0.2) * i / 48; o = (2 * DW - 0.2) / 48; T.face('paint', [(e, D1 - 0.42 - 0.07 * (i % 2), lo - 0.05), (e + o, D1 - 0.49 + 0.07 * (i % 2), lo - 0.05), (e + o, D1 - 0.49 + 0.07 * (i % 2), sy - 0.05), (e, D1 - 0.42 - 0.07 * (i % 2), sy - 0.05)], (0x6d4a78, 0x4f3863)[i % 2], (0.4 * (1 - 2 * (i % 2)), 1, 0))
for s in (-1, 1): T.face('paint', [(s * (DW - 0.04), D0, lo - 0.1), (s * (DW - 0.04), D1 - 0.05, lo - 0.1), (s * (DW - 0.04), D1 - 0.05, sy - 0.05), (s * (DW - 0.04), D0, sy - 0.05)], 0x5d4170, (s, 0, 0))
for i in range(3): T.box('wood', DW + 0.32 * i, DW + 0.32 * (i + 1), 1.4, 2.5, lo - 0.1, y + 0.72 - 0.24 * i, dim(WOOD, 0.9 + 0.05 * i), 'b')
hold(0.2)
for i in range(15): e = -DW + 0.35 + (2 * DW - 0.7) * i / 14; F.lathe('lamp', e, D1 + 0.05, [(0.0, sy - 0.12), (0.045, sy - 0.07), (0.0, sy - 0.02)], (0xffe2b0, 0xffb0cc, 0xb8f0f0)[i % 3], 5, cap=False)
hold(1.0); L.solid(T, -DW, DW, D0, D1, sy); L.solid(T, DW, DW + 0.95, 1.4, 2.5, y + 0.5)
def shell(t, u, v, q, r, l, col, head=0xf4f0e6, n=12):
    """A drum lying with its head towards +v."""
    p = [(math.cos(2 * math.pi * i / n) * r, math.sin(2 * math.pi * i / n) * r) for i in range(n)]
    for (a, b), (c, d) in zip(p, p[1:] + p[:1]): t.face('paint', [(u + a, v, q + b), (u + c, v, q + d), (u + c, v + l, q + d), (u + a, v + l, q + b)], col, (a + c, 0, b + d))
    t.face('paint', [(u + a, v + l, q + b) for a, b in p], head, (0, 1, 0)); t.face('paint', [(u + a, v, q + b) for a, b in p], head, (0, -1, 0)); t.tube('metal', [(u + a * 1.02, v + l, q + b * 1.02) for a, b in p + p[:1]], 0.018, 0xd9dcdf, 4)
hold(0.4); F.box('sheet', -1.35, 1.35, 1.0, 3.0, sy, sy + 0.012, 0xa8475f, 'b'); F.box('sheet', -1.2, 1.2, 1.15, 2.85, sy + 0.012, sy + 0.016, 0xd9b27a, 'b'); F.box('sheet', -1.05, 1.05, 1.3, 2.7, sy + 0.016, sy + 0.02, 0x7d3550, 'b')
shell(F, 0, 1.75, sy + 0.3, 0.28, 0.42, 0x8f2f4c); plate(F, 'paint', Polygon([(p * 0.052, q * 0.06) for p, q in bat]), 2.176, sy + 0.3, 0x5d3f8a, 1)
for u, v, q, r, h in ((-0.23, 1.9, 0.6, 0.16, 0.2), (0.21, 1.9, 0.6, 0.17, 0.21), (0.66, 1.62, 0.28, 0.2, 0.38), (-0.6, 1.5, 0.52, 0.18, 0.13)): F.lathe('paint', u, v, [(r, sy + q), (r, sy + q + h)], 0x8f2f4c if h > 0.15 else 0xd9dcdf, 11, cap=False); F.lathe('paint', u, v, [(r, sy + q + h), (0.0, sy + q + h + 0.004)], 0xf4f0e6, 11, cap=False); F.lathe('metal', u, v, [(r * 1.04, sy + q + h - 0.03), (r * 1.04, sy + q + h + 0.01)], 0xd9dcdf, 11, cap=False)
for u, v, q, r in ((-0.95, 1.6, 0.86, 0.18), (-0.78, 1.95, 1.18, 0.23), (0.82, 1.9, 1.22, 0.25)): F.tube('metal', [(u, v, sy), (u, v, sy + q)], 0.012, 0xc9ccd2, 4); F.lathe('metal', u, v, [(r, sy + q), (0.05, sy + q + 0.03), (0.0, sy + q + 0.06)], 0xe3c46a, 12, cap=False); F.lathe('metal', u, v, [(0.0, sy + q - 0.005), (r, sy + q)], 0xb89a4a, 12, cap=False); [F.bar('metal', (u, v, sy + 0.22), (u + 0.2 * math.cos(2.1 * i), v + 0.2 * math.sin(2.1 * i), sy), 0.012, 0.012, 0xc9ccd2, skip='az') for i in range(3)]
F.lathe('paint', 0.0, 1.2, [(0.03, sy), (0.03, sy + 0.45), (0.17, sy + 0.47), (0.17, sy + 0.53)], 0x2f2a34, 9); hold(1.0)
def amp(u, v, w=0.72, cabs=2, col=0x2b2a31, cloth=0x6d6470):
    for i in range(cabs):
        e = sy + 0.02 + i * 0.7; F.box('paint', u - w / 2, u + w / 2, v - 0.18, v + 0.18, e, e + 0.68, col, 'b'); F.box('paint', u - w / 2 + 0.05, u + w / 2 - 0.05, v + 0.18, v + 0.19, e + 0.05, e + 0.63, cloth, 'n')
    e = sy + 0.03 + cabs * 0.7; F.box('paint', u - w / 2, u + w / 2, v - 0.14, v + 0.14, e, e + 0.25, col, 'b'); F.box('metal', u - w / 2 + 0.05, u + w / 2 - 0.05, v + 0.14, v + 0.15, e + 0.05, e + 0.17, 0xd9b86a, 'n'); hold(0.1); F.box('lamp', u + w / 2 - 0.12, u + w / 2 - 0.09, v + 0.15, v + 0.16, e + 0.09, e + 0.12, RED, 'n', True); hold(1.0)
amp(-2.7, 1.3); amp(2.6, 1.35, cabs=2, cloth=0x8a7a5e); amp(3.6, 1.3, 0.62, 1, 0x6a4a3a, 0xc9b48a)
def guitar(u, v, col, lean=0.16, l=1.0):
    """An electric guitar on its stand, seen from the front."""
    g = Polygon([(-0.13, 0.0), (0.13, 0.0), (0.18, 0.1), (0.14, 0.22), (0.17, 0.36), (0.12, 0.42), (0.05, 0.34), (-0.05, 0.34), (-0.1, 0.44), (-0.17, 0.38), (-0.14, 0.22), (-0.18, 0.1)]); P = lambda p, o: (u + p[0], v - (p[1]) * lean + o, sy + 0.16 + p[1]); hold(0.35)
    for o, s in ((0.0, 1), (-0.045, -1)): [F.face('paint', [P(p, o) for p in t], col, (0, s, 0.1)) for t in tris(g)]
    c = list(g.exterior.coords); [F.face('paint', [P(a, 0), P(b, 0), P(b, -0.045), P(a, -0.045)], dim(col, 0.7), (a[0] + b[0], 0, a[1] + b[1] - 0.4)) for a, b in zip(c, c[1:])]
    F.bar('wood', P((0, 0.12), 0.012), P((0, l), 0.012), 0.05, 0.022, 0x5a4034); F.bar('wood', P((0, l), 0.01), P((-0.03, l + 0.16), 0.0), 0.085, 0.02, 0x8a5f42); F.box('metal', u - 0.05, u + 0.05, P((0, 0.12), 0)[1], P((0, 0.12), 0)[1] + 0.02, sy + 0.24, sy + 0.27, 0xd9dcdf)
    for a in (-0.16, 0.16): F.bar('metal', (u + a, v + 0.13, sy), (u + a * 0.3, v - 0.12, sy + 0.62), 0.016, 0.016, DARK, skip='az')
    hold(1.0)
guitar(-1.75, 1.75, 0xc8453e); guitar(-3.55, 1.6, 0xe9d9a8); guitar(1.75, 1.8, 0x3f6f9a, l=1.18)
for u, v, a, h in ((-2.3, 3.5, 0.3, 1.5), (0.1, 4.0, -0.25, 1.6), (2.3, 3.6, 0.2, 1.55)):
    F.lathe('metal', u, v, [(0.14, sy), (0.13, sy + 0.025), (0.012, sy + 0.04), (0.012, sy + h)], 0x3b3c44, 8); F.bar('metal', (u - a * 0.5, v - 0.12, sy + h - 0.12), (u + a * 0.5, v + 0.08, sy + h + 0.12), 0.014, 0.014, 0x9aa1a8); F.lathe('metal', u + a * 0.5, v + 0.09, [(0.012, sy + h + 0.03), (0.022, sy + h + 0.12), (0.03, sy + h + 0.16), (0.0, sy + h + 0.2)], 0x55565e, 7, cap=False)
for u in (-2.6, 0.0, 2.6): F.face('paint', [(u - 0.3, 5.15, sy), (u + 0.3, 5.15, sy), (u + 0.3, 5.0, sy + 0.32), (u - 0.3, 5.0, sy + 0.32)], 0x2b2a31, (0, 1, 0.3)); F.face('paint', [(u - 0.3, 4.75, sy + 0.05), (u + 0.3, 4.75, sy + 0.05), (u + 0.3, 5.0, sy + 0.32), (u - 0.3, 5.0, sy + 0.32)], 0x55505c, (0, -1, 0.8)); [F.face('paint', [(u + s * 0.3, 5.15, sy), (u + s * 0.3, 4.75, sy), (u + s * 0.3, 4.75, sy + 0.05), (u + s * 0.3, 5.0, sy + 0.32)], 0x2b2a31, (s, 0, 0)) for s in (-1, 1)]
for p in ([(-2.4, 1.6), (-1.9, 2.5), (-2.6, 3.2), (-2.3, 3.5)], [(2.5, 1.6), (1.6, 2.6), (0.6, 3.1), (0.1, 4.0)], [(-0.6, 3.4), (0.4, 3.0), (1.9, 3.1), (2.3, 3.6)]): F.tube('paint', [(*q, sy + 0.01) for q in p], 0.012, 0x1f1e25, 3)
# (lamps on two stands, each its own colour, their light on the boards)
for s in (-1, 1):
    u = s * (DW + 0.75); b = 4.2; T.lathe('metal', u, b, [(0.04, y), (0.03, y + 3.9)], 0x4a4b54, 6); [F.bar('metal', (u, b, y + 0.9), (u + 0.6 * math.cos(2.1 * i + 0.5), b + 0.6 * math.sin(2.1 * i + 0.5), y), 0.03, 0.03, 0x4a4b54, skip='az') for i in range(3)]; T.box('metal', u - 0.95, u + 0.95, b - 0.03, b + 0.03, y + 3.86, y + 3.92, 0x4a4b54, ''); L.post(T, u, b, 0.3, 3.8)
    for i, c in enumerate((PINK, CYAN, AMBER, VIOLET)):
        e = u + (i - 1.5) * 0.52; d = (-(e) * 0.55, -2.6, -2.4); l = math.sqrt(sum(q * q for q in d)); d = tuple(q / l for q in d); a = (e, b, y + 3.62); z = tuple(p + 0.32 * q for p, q in zip(a, d)); F.bar('metal', a, z, 0.2, 0.2, 0x2f3038); hold(0.15); m = tuple(p + 0.005 * q for p, q in zip(z, d)); F.face('lamp', [(m[0] - 0.085, m[1], m[2] - 0.085), (m[0] + 0.085, m[1], m[2] - 0.085), (m[0] + 0.085, m[1], m[2] + 0.085), (m[0] - 0.085, m[1], m[2] + 0.085)], mixed(c, 0xffffff, 0.35), d, True); hold(1.0)
for u, v, c in ((-2.6, 2.6, PINK), (-0.6, 2.2, 0xff9ad0), (1.2, 2.5, CYAN), (2.9, 2.9, VIOLET), (0, 4.2, AMBER)): L.pool3(T, u, v, sy + 0.035, 1.75, 1.35, c, 0.5)
for s in (-1, 1): L.speakers(*L.xz(T, s * 6.75, 3.4), WD - s * -8, 3)

# ---- the free radio: a container with a window on its desk, its lamp lit, its mast
T = L.T(-1772.3, 10403.0, 270 + 2); F = T.small(); lo, y = L.foot(T, -3, 3, -1.22, 1.22); a, b, t, col = 3.03, 1.22, y + 2.62, 0x6f9fa6; U0, U1, H0, H1 = -2.45, 0.55, y + 1.0, y + 2.1; hold(0.55)
T.box('metal', -a, a, -b, b, lo - 0.2, t, col, 'bs'); T.box('metal', -a, a, b - 0.05, b, lo - 0.2, H0, col, 'b'); T.box('metal', -a, a, b - 0.05, b, H1, t, col, ''); T.box('metal', -a, U0, b - 0.05, b, H0, H1, col, 'bt'); T.box('metal', U1, a, b - 0.05, b, H0, H1, col, 'bt')
for i in range(11):
    e = -a + 0.18 + i * 0.55
    if e < 0.9 or e > 2.1: F.box('metal', e, e + 0.27, b, b + 0.03, y + 0.15, H0 - 0.08 if U0 - 0.3 < e < U1 else t - 0.12, dim(col, 1.06), 'bn')
    F.box('metal', e, e + 0.27, -b - 0.03, -b, y + 0.15, t - 0.12, dim(col, 1.06), 'bs')
for q in (y + 0.06, t - 0.05): T.box('metal', -a, a, b, b + 0.04, q - 0.06, q + 0.06, dim(col, 0.85), 'n')
T.box('wood', 1.05, 1.95, b, b + 0.04, y + 0.1, y + 2.15, 0xd98a7a, 'n'); F.box('metal', 1.15, 1.2, b + 0.04, b + 0.1, y + 1.05, y + 1.15, STEEL); T.box('wood', 0.95, 2.05, b, b + 0.55, lo - 0.05, y + 0.12, WOOD, 'b')
for e0, e1, q0, q1 in ((U0 - 0.06, U0, H0 - 0.06, H1 + 0.06), (U1, U1 + 0.06, H0 - 0.06, H1 + 0.06), (U0, U1, H1, H1 + 0.06), (U0, U1, H0 - 0.06, H0)): T.box('metal', e0, e1, b - 0.02, b + 0.05, q0, q1, WHITE, 'n')
hold(0.3); T.face('lamp', [(U0, b - 1.3, H0 - 0.3), (U1, b - 1.3, H0 - 0.3), (U1, b - 1.3, H1), (U0, b - 1.3, H1)], lambda u, v, q: mixed(0xf0b070, 0xffdca8, (q - H0) / 1.1 if q > H0 else 0), (0, 1, 0), True); T.face('lamp', [(U0, b - 1.3, H1), (U1, b - 1.3, H1), (U1, b, H1), (U0, b, H1)], 0xffecc8, (0, 0, -1), True); hold(0.6)
for e, o in ((U0, 1), (U1, -1)): T.face('plaster', [(e, b - 1.3, H0 - 0.3), (e, b, H0 - 0.3), (e, b, H1), (e, b - 1.3, H1)], 0xc99a72, (o, 0, 0))
e = U0 + 0.1; hold(0.35)                                                  # (records on three shelves behind the desk, a poster, the clock)
for j in range(3):
    q = H0 + 0.02 + j * 0.34; F.box('wood', U0 + 0.05, U0 + 1.7, b - 1.28, b - 1.02, q - 0.02, q, 0x8a6a50, '')
    for i in range(17): e = U0 + 0.1 + i * 0.093; F.box('paint', e, e + 0.08, b - 1.27, b - 1.04 + 0.02 * (i % 3), q, q + 0.27 + 0.02 * ((i * 7 + j) % 3), (0xc8453e, 0xe0b24a, 0x3f6f9a, 0xf1e6cf, 0x5c8f6a, 0x8f4f86, 0x2f2a34)[(i * 5 + j * 3) % 7], 'bn')
F.box('paint', -0.45, 0.05, b - 1.29, b - 1.28, H0 + 0.2, H0 + 0.9, 0xd9608a, 'n'); L.word(F, -0.2, b - 1.27, H0 + 0.62, 'ROCK', 0.13, 0xfff2dc); F.face('milk', [(0.33 + 0.12 * math.cos(2 * math.pi * i / 10), b - 1.27, H0 + 0.8 + 0.12 * math.sin(2 * math.pi * i / 10)) for i in range(10)], 0xf6f1e2, (0, 1, 0))
F.box('wood', U0 + 0.05, U1 - 0.05, b - 0.72, b - 0.12, H0 - 0.18, H0 - 0.12, 0x9a7a5c, ''); F.box('metal', -1.55, -0.55, b - 0.62, b - 0.18, H0 - 0.12, H0 - 0.02, 0x3f424c, 'b')
for i in range(7): F.box('paint', -1.48 + i * 0.13, -1.45 + i * 0.13, b - 0.38 + 0.05 * (i % 3), b - 0.33 + 0.05 * (i % 3), H0 - 0.02, H0 + 0.012, (0xf1e6cf, 0xc8453e)[i % 2], 'b')
for e in (-2.05, 0.0): F.box('metal', e - 0.24, e + 0.24, b - 0.62, b - 0.2, H0 - 0.12, H0 - 0.03, 0xb9bcc6, 'b'); F.lathe('paint', e - 0.03, b - 0.41, [(0.16, H0 - 0.03), (0.16, H0 - 0.012)], 0x1d1c22, 12); F.lathe('paint', e - 0.03, b - 0.41, [(0.05, H0 - 0.012), (0.05, H0 - 0.008)], 0xd97a5a, 8); F.bar('metal', (e + 0.18, b - 0.55, H0 + 0.01), (e + 0.07, b - 0.34, H0 + 0.0), 0.014, 0.014, 0xe7e8e6)
F.tube('metal', [(-0.45, b - 0.6, H0 - 0.1), (-0.5, b - 0.66, H0 + 0.35), (-0.95, b - 0.5, H0 + 0.5), (-1.05, b - 0.45, H0 + 0.38)], 0.013, 0x55565e, 4); F.lathe('metal', -1.05, b - 0.45, [(0.0, H0 + 0.24), (0.035, H0 + 0.27), (0.035, H0 + 0.36), (0.02, H0 + 0.4)], 0x2b2a31, 7); hold(1.0)
T.box('metal', -1.75, 0.35, b - 0.05, b + 0.16, t + 0.14, t + 0.52, 0x3b2f3a, ''); hold(0.15); T.box('lamp', -1.7, 0.3, b + 0.16, b + 0.17, t + 0.18, t + 0.48, 0xff5348, 'nwebt', True); hold(1.0); L.word(F, -0.7, b + 0.18, t + 0.235, 'LÄHETYS', 0.19, 0xfff4e6, 'lamp', lit=True); L.halo(T, -0.7, b + 0.1, t + 0.33, 1.9, 0.8, RED, 0.35)
L.neon(T, -0.4, b - 0.1, t + 0.78, 'VAPAA RADIO', 0.46, CYAN, 'slim', solid=0x24485a); [F.box('metal', e - 0.02, e + 0.02, b - 0.14, b - 0.1, t, t + 0.9, DARK) for e in (-2.2, 1.4)]
L.solid(T, -a, a, -b, b, t); L.pool(*L.xz(T, -0.9, b + 1.6), 2.6, WARM, 0.36, oval=1.35, deg=272); L.pool(*L.xz(T, -0.7, b + 1.0), 2.4, RED, 0.16, oval=1.3, deg=272)
# (the mast: three legs laced together, two aerials, a red lamp, its stays)
mx, mz = L.xz(T, 4.1, -0.35); m = L.T(mx, mz, 0); f = m.small(); g = L.gy(m); MH = 14.0; P = [(0.24 * math.cos(2.094 * i + 0.5), 0.24 * math.sin(2.094 * i + 0.5)) for i in range(3)]; q = lambda i, h: (P[i][0] * (1 - 0.4 * h / MH), P[i][1] * (1 - 0.4 * h / MH), g + h); m.box('concrete', -0.45, 0.45, -0.45, 0.45, g - 0.2, g + 0.14, 0xaaa69e)
for i in range(3):
    m.tube('metal', [q(i, 0), q(i, MH)], 0.03, 0xd9d5cc, 5)
    for j in range(14): f.bar('metal', q(i, j), q((i + 1) % 3, j + 1), 0.02, 0.02, (0xd9d5cc, 0xc85a4c)[(j // 3) % 2], skip='az')
m.tube('metal', [(0, 0, g + MH - 0.3), (0, 0, g + MH + 2.2)], 0.025, 0xd9d5cc, 5); hold(0.1); m.lathe('lamp', 0, 0, [(0.0, g + MH + 2.15), (0.09, g + MH + 2.25), (0.09, g + MH + 2.38), (0.0, g + MH + 2.48)], 0xff4a3c, 8); hold(1.0)
for h in (12.2, 13.4):
    for s in (-1, 1): f.tube('metal', [(0, 0, g + h), (0.8 * s, 0.5 * s, g + h)], 0.018, 0xb9bcc6, 4); f.tube('metal', [(0.8 * s, 0.5 * s, g + h - 0.75), (0.8 * s, 0.5 * s, g + h + 0.75)], 0.022, 0xb9bcc6, 4)
L.S.post(mx, mz, 0.4, g + 3)
W = L.T(WX, WZ, WD)
for (x, z), h in (((-1775.0, 10396.0), 0.0), (L.xz(W, -7.8, 0.25), 3.7)): (u, v), w = L.S.uv((x, z)), L.S.uv((mx, mz)); L.f.bar('metal', (w[0], w[1], g + 10.5), (u, v, M.ground(x, z) + h), 0.012, 0.012, 0x8b8f98, skip='az')

# ---- a column for posters, the way the city had them
T = L.T(-1748.2, 10397.6, 0); F = T.small(); y = L.gy(T); hold(0.6); T.lathe('concrete', 0, 0, [(0.72, y - 0.1), (0.72, y + 0.35), (0.62, y + 0.4), (0.62, y + 3.0)], 0xc9c0ae, 16, cap=False); T.lathe('metal', 0, 0, [(0.62, y + 2.98), (0.8, y + 3.02), (0.8, y + 3.1), (0.5, y + 3.34), (0.12, y + 3.5), (0.0, y + 3.72)], 0x5f8a80, 16, cap=False); hold(1.0)
bills = (('KEIKKA', 0xe0668a, 0xfff2dc), ('PUNK', 0xf0d25a, 0x2b2733), ('LA 20', 0x6fc4c2, 0x2b2733), ('ROCK', 0x2f2a44, 0xff9ac0), ('KLO 20', 0xf1e6cf, 0xa8475f), ('BÄNDI', 0xe08a4a, 0x2b2733), ('TANSSIT', 0x8f7ab8, 0xfff2dc), ('KEIKKA', 0xb9d85e, 0x2b2733))
def bill(put, w, h, word, col, ink, n=2):
    """A poster: a word, a block of colour and lines of small print, on whatever `put(along, up, out)` says it lies."""
    for i in range(n): u0, u1 = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n; put([(u0, 0), (u1, 0), (u1, h), (u0, h)], 0.0, col)
    e = min(h * 0.2, w * 1.1 / max(3, len(word))); G, _ = outline(word, e, 'slant'); [put(list(P), 0.008, ink, (0, h * 0.68)) for P, _ in G]
    c = [(w * 0.27 * math.cos(2 * math.pi * i / 7 + 0.3 * len(word)), h * 0.42 + w * 0.25 * math.sin(2 * math.pi * i / 7 + 0.3 * len(word))) for i in range(7)]; [put([c[0], c[i], c[i + 1]], 0.006, mixed(ink, col, 0.35)) for i in range(1, 6)]
    for i in range(3): put([(-w * 0.36, h * (0.07 + 0.05 * i)), (w * (0.36 - 0.12 * (i % 2)), h * (0.07 + 0.05 * i)), (w * (0.36 - 0.12 * (i % 2)), h * (0.095 + 0.05 * i)), (-w * 0.36, h * (0.095 + 0.05 * i))], 0.006, ink)
def round_(t, a, y0, r):
    def put(pts, o, col, by=(0, 0)): F.face('paint', [((r + o) * math.sin(a + (p[0] + by[0]) / r), (r + o) * math.cos(a + (p[0] + by[0]) / r), y0 + p[1] + by[1]) for p in pts], col, (math.sin(a), math.cos(a), 0))
    return put
hold(0.4)
for i, (w, c, k) in enumerate(bills): a = 2 * math.pi * (i % 5) / 5 + (0.6 if i > 4 else 0.0); bill(round_(T, a, y + (0.55 if i % 2 else 0.75) + (1.15 if i > 4 else 0), 0.635), 0.62, 0.92, w, c, k, 3)
hold(1.0); L.S.post(-1748.2, 10397.6, 0.75, y + 3)
T = L.T(WX, WZ, WD); F = T.small(); y = L.foot(T, -9, 9, -0.3, 0.3)[1]; hold(0.4)          # (and some on the big door)
def flat(u, y0): return lambda pts, o, col, by=(0, 0): F.face('paint', [(u + p[0] + by[0], 0.02 + o, y0 + p[1] + by[1]) for p in pts], col, (0, 1, 0))
for u, e, i in ((-1.35, 2.0, 0), (-0.62, 2.15, 3), (1.3, 2.05, 5), (0.62, 2.2, 6)): bill(flat(u, y + e), 0.56, 0.8, *bills[i], 1)
hold(1.0)

# ---- where people stood: two sofas carried out of the house, a fire in a drum, tables of cable drum, crates, a guitar case open for coins
def sofa(x, z, deg, col, w=1.9):
    t = L.T(x, z, deg); f = t.small(); g = L.gy(t); hold(0.45); t.box('paint', -w / 2, w / 2, -0.42, 0.4, g + 0.1, g + 0.32, dim(col, 0.8), 'b'); t.box('paint', -w / 2, w / 2, -0.45, -0.2, g + 0.3, g + 0.86, col, 'b')
    for s in (-1, 1): t.box('paint', *sorted((s * w / 2, s * (w / 2 - 0.2))), -0.42, 0.42, g + 0.1, g + 0.6, dim(col, 0.92), 'b')
    for i in range(2 if w < 2 else 3): n = 2 if w < 2 else 3; e = (w - 0.4) / n; u = -w / 2 + 0.2 + e * i; f.box('paint', u + 0.01, u + e - 0.01, -0.2, 0.42, g + 0.32, g + 0.47 - 0.02 * (i % 2), dim(col, 1.08), 'b'); f.box('paint', u + 0.02, u + e - 0.02, -0.24, -0.1, g + 0.47, g + 0.84, dim(col, 1.04), 'bn')
    f.box('paint', w * 0.12, w * 0.12 + 0.36, -0.12, -0.02, g + 0.48, g + 0.78, 0xe0b24a, 'b'); [f.box('wood', u - 0.03, u + 0.03, v - 0.03, v + 0.03, g, g + 0.1, 0x5a4034, 'bt') for u in (-w / 2 + 0.08, w / 2 - 0.08) for v in (-0.36, 0.34)]; hold(1.0); L.solid(t, -w / 2, w / 2, -0.45, 0.42, g + 0.8)
sofa(-1762.4, 10404.3, 188, 0x8f4f5c); sofa(-1757.6, 10404.0, 170, 0x5f7f6c, 2.3); L.barrel(-1766.6, 10405.0); L.reel(-1760.0, 10403.4); L.boombox(-1760.1, 10403.3, 15, M.ground(-1760, 10403.4) + 0.72); L.chair(-1767.9, 10404.3, 255, 0xc97a8a); L.chair(-1767.0, 10406.4, 195, 0x5f9ea8); L.chair(-1765.3, 10405.9, 120, 0xd9a24a)
for i, (x, z) in enumerate(((-1754.6, 10403.6), (-1754.5, 10403.55), (-1755.2, 10402.9), (-1764.5, 10403.4))): t = L.T(x, z, 14 * i).small(); g = M.ground(x, z) + (0.26 if i == 1 else 0); hold(0.4); t.box('paint', -0.21, 0.21, -0.16, 0.16, g, g + 0.25, (0xc8453e, 0xe0b24a, 0x5c8f6a, 0xc8453e)[i], 'b'); [t.lathe('glass', -0.12 + 0.08 * j, 0.0, [(0.03, g + 0.2), (0.03, g + 0.3), (0.012, g + 0.35)], 0x4a5a3a, 5) for j in range(4) if i]; hold(1.0)
# (flight cases behind the van)
for i, (x, z, a, w, h, o) in enumerate(((-1751.3, 10401.6, 8, 1.1, 0.62, 0), (-1751.2, 10401.6, 4, 0.9, 0.42, 0.63), (-1751.5, 10403.0, -14, 0.8, 0.8, 0))):
    t = L.T(x, z, a); f = t.small(); g = M.ground(x, z) + 0.08 + o; hold(0.5); t.box('paint', -w / 2, w / 2, -0.33, 0.33, g, g + h, (0x3a3f4e, 0x7d3550, 0x3a3f4e)[i], 'b'); [f.box('metal', u - 0.025, u + 0.025, v - 0.025, v + 0.025, g - 0.01, g + h + 0.01, 0xc9ccd2, '') for u in (-w / 2, w / 2) for v in (-0.33, 0.33)]; [f.box('metal', -w / 2, w / 2, v - 0.02, v + 0.02, e - 0.02, e + 0.02, 0xc9ccd2, '') for v in (-0.335, 0.335) for e in (g, g + h)]; f.box('metal', -0.1, 0.1, 0.33, 0.36, g + h * 0.55, g + h * 0.7, 0xc9ccd2, 'n'); hold(1.0)
    if not o: [f.lathe('paint', u, v, [(0.04, g - 0.08), (0.04, g)], RUBBER, 6) for u in (-w / 2 + 0.08, w / 2 - 0.08) for v in (-0.25, 0.25)]; L.solid(t, -w / 2, w / 2, -0.35, 0.35, g + h)
L.lights([(*L.xz(T, -8.0, 0.4), 4.6), (-1769.2, 10407.7, 4.5), (-1748.7, 10406.9, 4.5), (*L.xz(T, 8.2, 0.4), 3.2)], h=4.5, posts=(1, 2), sag=0.95)
L.bike(-1770.6, 10408.8, 62, 0x3f4350, long=0.25); L.bike(-1769.4, 10409.6, 58, 0x8f3f46); [L.moped(-1746.4 + 0.75 * i, 10396.6 - 0.05 * i, 96 + 4 * i, c) for i, c in enumerate((0x6f8f72, 0xd9a24a))]
L.rubbish(-1753.0, 10397.8, 0x6f7f8c); L.burn((-1752.0, 10417.6), (-1777.0, 10420.5), -0.8, dark=0.48)

# ---- the cars: a fan of them with their noses to the stage as at a drive-in, the band's van backed up to it, one by the radio
for x, z, c in ((-1767.7, 10412.6, 'saab96 #4f6b3a'), (-1764.3, 10413.3, 'kupla #8a1c1c'), (-1760.9, 10413.0, 'volvo240 ~9aa2aa'), (-1754.2, 10413.5, 'datsun100a #d8a13a'), (-1750.8, 10412.9, 'amazon #1c2433'), (-1747.4, 10411.9, 'lada #6f93ad')):
    d = math.degrees(math.atan2(-(WX + 0.0 - x) * 0.75, 10397 - z)); L.car(x, z, d + R.uniform(-2.5, 2.5), c)
L.car(-1746.9, 10402.4, 277, 'hiace #2f5f95'); L.car(-1772.9, 10410.2, 3, 'w123 #23392c'); L.car(-1770.4, 10417.1, 79, 'belair #7fa9c4')
L.done()
