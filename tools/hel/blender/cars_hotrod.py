"""A hot rod club's garage and yard in Tattarisuo's workshop quarter (24 Dec 2026): rod builders have had their garages and swap meets among the breakers here for
years. One long workshop with its yard along the south side: a chopped coupe up on the sign at the gate, the name painted among flames on the wall to the street,
a neon rod over the lit doors, a bare frame on trestles waiting for its engine, a swap meet along the fence, and at the yard's end an open shed with the next
body in primer and a fastback on the lift. The cars up on the sign, on trestles and in the flames are shapes of this file; no real club, make or badge.
    <Blender python> tools/hel/blender/cars_hotrod.py"""
from carlife import AMBER, CYAN, DARK, Face, Kit, LIME, Life, M, PINK, RUBBER, RUST, STEEL, WARM, WHITE, WOOD, dim, hold, math, mixed, noise, outline
from hel import Turn
from parts import soft
from shapely.geometry import LineString, Point, Polygon, box as rect
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles as cut

L = Life('cars_hotrod', (6640.0, 576.0))
W = 12.8; Y = L.T(6620.3, 569.6, W); at = lambda u, v: L.xz(Y, u, v)                       # (the yard's own frame: u along the workshop's south wall from its west corner, v out from it)
CHROME, PLUM, OXIDE, MINT, CREAM, OX = 0xdfe3e8, 0x2c2333, 0x9a5a4a, 0x9fd0c2, 0xf0e4cb, 0x7a2b30


# ================================================================ the rods: made once in a frame of their own (u to the nose, v across, y up), set down anywhere, any way up
class Model:
    def __init__(self): self.a, self.b = Kit(0.0), Kit(0.0); self.T = Turn(self.a, (0, 0), 0.0, self.b); self.F = Turn(self.b, (0, 0), 0.0)

    def put(self, x, z, deg, y, pitch=0.0, roll=0.0):
        """Its nose looking along deg (0 south, 90 west ...), its ground at height y, its nose lifted by `pitch` degrees."""
        a, p, r = (math.radians(q) for q in (deg + 90, pitch, roll)); u0, v0 = L.S.uv((x, z))
        def R(q):
            u, h, v = q; u, h = u * math.cos(p) - h * math.sin(p), u * math.sin(p) + h * math.cos(p); v, h = v * math.cos(r) - h * math.sin(r), v * math.sin(r) + h * math.cos(r)
            return (u * math.cos(a) - v * math.sin(a), h, u * math.sin(a) + v * math.cos(a))
        for K, Q in ((self.a, L.k), (self.b, L.f)):
            for f in K.f: Q.f.append(Face(f.part, [(q[0] + u0, q[1] + y - L.y0, q[2] + v0) for q in map(R, f.p)], list(f.c), R(f.n), f.smooth and [R(m) for m in f.smooth], f.lit, f.uv))


def skin(k, rings, col, part='sheet', leave=lambda i, j: False, axis=0.85):
    """A smooth skin over rings of as many points (u, v, y) each; leave(i, j): the piece between rings i, i + 1 and points j, j + 1 is an opening."""
    n, m = len(rings), len(rings[0]); N = [[[0.0] * 3 for _ in range(m)] for _ in range(n)]
    for i in range(n - 1):
        for j in range(m - 1):
            a, b, c, d = rings[i][j], rings[i + 1][j], rings[i + 1][j + 1], rings[i][j + 1]; p, q = [c[e] - a[e] for e in range(3)], [d[e] - b[e] for e in range(3)]
            w = [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]]; o = [(a[e] + c[e]) / 2 for e in range(3)]
            if w[1] * o[1] + w[2] * (o[2] - axis) < 0: w = [-e for e in w]
            for r, s in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)): N[r][s] = [N[r][s][e] + w[e] for e in range(3)]
    unit = lambda w: tuple(e / (math.sqrt(sum(g * g for g in w)) or 1) for e in w)
    for i in range(n - 1):
        for j in range(m - 1):
            if leave(i, j): continue
            I = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)); P = [rings[a][b] for a, b in I]; k._smooth(part, P, [unit(N[a][b]) for a, b in I], [soft(col(*p) if callable(col) else col) for p in P])


def spin(k, part, at, prof, col, n=10, axis='u', cap=True):
    """A round thing lying: prof [(radius, how far along its axis)...]."""
    k = getattr(k, 'k', k)
    q = (lambda r, e, t: (at[0] + e, at[1] + r * math.cos(t), at[2] + r * math.sin(t))) if axis == 'u' else (lambda r, e, t: (at[0] + r * math.cos(t), at[1] + e, at[2] + r * math.sin(t)))
    d = (lambda a, e, t: (e, a * math.cos(t), a * math.sin(t))) if axis == 'u' else (lambda a, e, t: (a * math.cos(t), e, a * math.sin(t)))
    for (r0, e0), (r1, e1) in zip(prof, prof[1:]):
        l = math.hypot(r1 - r0, e1 - e0) or 1; a, b = abs(e1 - e0) / l, (r0 - r1) / l * (1 if e1 >= e0 else -1)
        for i in range(n):
            t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; P = [q(r0, e0, t0), q(r0, e0, t1), q(r1, e1, t1), q(r1, e1, t0)]; D = [d(a, b, t) for t in (t0, t1, t1, t0)]
            I = [0, 1, 2, 3] if r0 > 1e-4 and r1 > 1e-4 else [0, 1, 2] if r1 <= 1e-4 else [0, 2, 3]; k._smooth(part, [P[i] for i in I], [D[i] for i in I], [soft(col)] * len(I))
    if cap: r, e = prof[-1]; s = 1 if e >= prof[0][1] else -1; k.face(part, [q(r, e, 2 * math.pi * i / n) for i in range(n)], col, d(0, s, 0))


def wheel(k, u, v, r, w, side, rim=0xa33a36, wall=True, n=16):
    """A steel wheel on a fat old tyre with a broad white wall, a trim ring and a little cap; side: which way its face looks (v)."""
    s = side; spin(k, 'paint', (u, v, r), [(r * 0.6, -s * w / 2), (r * 0.94, -s * w / 2), (r, -s * w * 0.3), (r, s * w * 0.3), (r * 0.94, s * w / 2)], RUBBER, n, 'v', False)
    ring = lambda r0, r1, e0, e1, c, p='paint': [k.face(p, [(u + a * math.cos(t), v + s * e, r + a * math.sin(t)) for a, e, t in ((r0, e0, t0), (r0, e0, t1), (r1, e1, t1), (r1, e1, t0))], c, (0, s, 0)) for t0, t1 in ((2 * math.pi * i / n, 2 * math.pi * (i + 1) / n) for i in range(n))]
    hold(0.6); ring(r * 0.94, r * 0.86, w / 2, w * 0.53, RUBBER); ring(r * 0.86, r * 0.64, w * 0.53, w * 0.52, 0xf1ede2 if wall else RUBBER); ring(r * 0.64, r * 0.57, w * 0.52, w * 0.4, CHROME, 'metal'); ring(r * 0.57, r * 0.2, w * 0.4, w * 0.3, rim)
    spin(k, 'metal', (u, v, r), [(r * 0.24, s * w * 0.28), (r * 0.2, s * w * 0.42), (0.0, s * w * 0.48)], CHROME, 8, 'v', False); k.face('paint', [(u + r * 0.6 * math.cos(2 * math.pi * i / 10), v - s * w * 0.4, r + r * 0.6 * math.sin(2 * math.pi * i / 10)) for i in range(10)], 0x26242b, (0, -s, 0)); hold(1.0)


RAIL = [(-1.78, 0.42, 0.55), (-1.25, 0.46, 0.62), (-0.85, 0.48, 0.44), (0.6, 0.42, 0.44), (1.52, 0.29, 0.47)]


def frame(m, col=0x2b2a30, axles=True):
    """The frame: two rails kicked up over the back axle, cross members, a dropped tube axle on its spring in front."""
    for s in (-1, 1):
        for a, b in zip(RAIL, RAIL[1:]): m.T.bar('metal', (a[0], s * a[1], a[2]), (b[0], s * b[1], b[2]), 0.05, 0.12, col, skip='az')
        m.F.bar('metal', (1.42, s * 0.6, 0.27), (0.3, s * 0.44, 0.4), 0.03, 0.04, CHROME, skip='az'); m.F.bar('metal', (-1.3, s * 0.58, 0.36), (-0.35, s * 0.4, 0.4), 0.03, 0.05, col, skip='az')
    for u, w, y in ((-1.74, 0.42, 0.55), (-0.8, 0.48, 0.44), (0.25, 0.44, 0.42), (1.46, 0.3, 0.47)): m.F.bar('metal', (u, -w, y), (u, w, y), 0.07, 0.09, col, skip='az')
    if axles:
        m.T.tube('metal', [(1.42, -0.7, 0.32), (1.42, -0.52, 0.31), (1.42, -0.42, 0.24), (1.42, 0.42, 0.24), (1.42, 0.52, 0.31), (1.42, 0.7, 0.32)], 0.03, CHROME, 6); m.F.bar('metal', (1.42, -0.5, 0.33), (1.42, 0.5, 0.33), 0.05, 0.035, col)
        m.T.tube('metal', [(-1.3, -0.74, 0.385), (-1.3, 0.74, 0.385)], 0.045, col, 6); spin(m.b, 'metal', (-1.3, 0.0, 0.385), [(0.0, -0.17), (0.13, -0.1), (0.15, 0.0), (0.08, 0.16)], 0xa9aeb5, 8)


def motor(k, u=0.86, y=0.46, col=0x6fa39a, pipes=True):
    """A V8 with three carburettors in a row under little chrome hats, ribbed covers, pipes swept back under the doors."""
    hold(0.5); k.box('metal', u - 0.32, u + 0.32, -0.17, 0.17, y, y + 0.33, col, 't'); hold(1.0)
    for s in (-1, 1):
        k.bar('metal', (u - 0.3, s * 0.2, y + 0.36), (u + 0.3, s * 0.2, y + 0.36), 0.2, 0.13, 0xc9ced4); [k.bar('metal', (u - 0.29, s * (0.15 + 0.045 * i), y + 0.435), (u + 0.29, s * (0.15 + 0.045 * i), y + 0.435), 0.014, 0.03, CHROME, skip='az') for i in range(3)]
        for i in range(4) if pipes else (): e = u + 0.24 - i * 0.16; k.tube('metal', [(e, s * 0.29, y + 0.34), (e - 0.05, s * 0.42, y + 0.3), (e - 0.12, s * 0.5, y + 0.12), (0.24, s * 0.56, y + 0.0)], 0.024, CREAM, 5)
        if pipes: k.tube('metal', [(0.34, s * 0.55, y), (0.1, s * 0.6, y - 0.02), (-0.72, s * 0.7, y - 0.05)], 0.042, CHROME, 7)
    k.box('metal', u - 0.27, u + 0.27, -0.1, 0.1, y + 0.33, y + 0.42, 0xb9bec5, 'b')
    for i in (-1, 0, 1): k.lathe('metal', u + i * 0.18, 0, [(0.035, y + 0.42), (0.04, y + 0.5), (0.075, y + 0.51), (0.08, y + 0.56), (0.03, y + 0.6)], CHROME, 8)
    spin(k, 'metal', (u + 0.33, 0, y + 0.1), [(0.1, 0.0), (0.1, 0.05)], 0x3b3c44, 8); spin(k, 'metal', (u + 0.33, 0, y + 0.3), [(0.17, 0.02), (0.16, 0.04)], 0xc05a4c, 8)


SHELL = [(-0.17, 0.42), (-0.235, 0.62), (-0.265, 0.9), (-0.235, 1.03), (-0.13, 1.1), (0.0, 1.125), (0.13, 1.1), (0.235, 1.03), (0.265, 0.9), (0.235, 0.62), (0.17, 0.42)]


def grille(m, col, u=1.24, y=0.0):
    """The radiator's shell, narrow at its foot and round at its head, upright bars in it."""
    R = lambda e, k: [(u + e, a * k, y + 0.76 + (b - 0.76) * k) for a, b in SHELL]; skin(m.a, [R(-0.1, 1.05), R(0.02, 1.0), R(0.05, 0.93)], col, axis=0.78); r, q = R(0.05, 0.93), R(0.035, 0.8)
    for i in range(10): m.b.face('metal', [r[i], r[i + 1], q[i + 1], q[i]], CHROME, (1, 0, 0))
    m.b.face('metal', [(p[0] - 0.02, p[1], p[2]) for p in q], 0x1f1e25, (1, 0, 0)); [m.b.bar('metal', (u + 0.03, v, y + 0.5), (u + 0.03, v, y + 1.02 - 1.6 * v * v), 0.012, 0.02, CHROME, skip='az') for v in (-0.15, -0.1, -0.05, 0.0, 0.05, 0.1, 0.15)]


TUB = [(0.55, 0.50, 0.98, .36, .40, .05), (0.25, 0.48, 1.02, .45, .50, .045), (-0.1, 0.46, 1.04, .54, .60, .035), (-0.52, 0.46, 1.05, .58, .655, .03), (-0.95, 0.47, 1.05, .57, .67, .04), (-1.35, 0.52, 1.02, .53, .65, .06), (-1.62, 0.59, 0.93, .46, .58, .07), (-1.82, 0.65, 0.81, .37, .47, .05), (-1.93, 0.68, 0.72, .28, .36, .02)]
ROOF = [(0.2, 0.05, 1.355, .55, .50), (0.13, -0.01, 1.4, .56, .515), (-0.36, -0.38, 1.44, .62, .565), (-0.45, -0.46, 1.443, .63, .57), (-0.8, -0.8, 1.435, .64, .57), (-0.92, -0.9, 1.42, .63, .56), (-1.14, -1.08, 1.35, .59, .51), (-1.27, -1.2, 1.2, .54, .45), (-1.36, -1.32, 1.08, .5, .4)]


def side(u, y):
    """How far out the tub's side stands at (u, y)."""
    for a, b in zip(TUB, TUB[1:]):
        if b[0] <= u <= a[0]: t = (u - a[0]) / (b[0] - a[0]); w0, w1, yb = (a[i] + (b[i] - a[i]) * t for i in (3, 4, 1)); return w1 if y >= 0.74 else w0 + (w1 - w0) * max(0.0, (y - yb) / (0.74 - yb))
    return 0.4


def body(m, col, roof=True, glass=True, seat=OX, top=None):
    """The coupe's body, chopped: cowl, doors, a round tail; the windows are open holes, with panes in them when `glass`; without its roof a roadster."""
    H = lambda q: [(-q[3], q[1]), (-q[4], 0.74 if q[1] < 0.68 else (q[1] + q[2]) / 2), (-q[4], q[2] - 0.09), (-q[4] * 0.955, q[2] - 0.015), (-q[4] * 0.6, q[2] + q[5] * 0.7), (0.0, q[2] + q[5])]
    rings = [[(q[0], v, y) for v, y in (h + [(-v, y) for v, y in h[-2::-1]])] for q in TUB for h in (H(q),)]
    skin(m.a, rings, col, leave=lambda i, j: (i in (1, 2) if not roof else i in (1, 2, 3)) and 3 <= j <= 6, axis=0.72)
    m.a.face('sheet', rings[0], dim(col, 0.7) if not callable(col) else 0x7d5046, (1, 0, 0)); m.a.face('sheet', rings[-1], col if not callable(col) else 0x2c2b31, (-1, 0, 0)); m.b.face('metal', [(0.5, -0.4, 0.5), (0.5, 0.4, 0.5), (-1.6, 0.5, 0.56), (-1.6, -0.5, 0.56)], 0x2a2930, (0, 0, 1)); m.b.face('metal', [(0.5, -0.4, 0.47), (0.5, 0.4, 0.47), (-0.9, 0.56, 0.46), (-0.9, -0.56, 0.46)], 0x24232a, (0, 0, -1)); m.b.face('metal', [(-0.9, -0.56, 0.46), (-0.9, 0.56, 0.46), (-1.9, 0.3, 0.68), (-1.9, -0.3, 0.68)], 0x24232a, (0, 0, -1))
    for s in (-1, 1):                                            # (a door's gap, its hinges, the belt's bright line)
        for u in (0.13, -0.6): m.b.bar('metal', (u, s * (side(u, 0.55) + 0.004), 0.55), (u, s * (side(u, 0.9) + 0.004), 0.96), 0.012, 0.012, 0x1f1e25, skip='az')
        m.b.box('metal', -0.54, -0.44, s * 0.655, s * 0.69, 0.9, 0.925, CHROME, ''); spin(m.b, 'lamp' if glass else 'metal', (-1.8, s * 0.3, 0.76), [(0.045, 0.0), (0.03, -0.1), (0.0, -0.14)], 0xff5a48, 7)
    if seat is not None:
        hold(0.6); [m.b.box('paint', -0.72 + 0.0 * i, -0.24, -0.5 + i * 0.25, -0.26 + i * 0.25, 0.52, 0.72, dim(seat, 1.0 + 0.1 * (i % 2)), 'b') for i in range(4)]; [m.b.box('paint', -0.9, -0.7, -0.5 + i * 0.25, -0.26 + i * 0.25, 0.6, 1.1 if roof else 1.13, dim(seat, 1.0 + 0.1 * (i % 2)), 'b') for i in range(4)]; hold(1.0)
        m.F.tube('paint', [(0.0 + 0.09 * math.sin(t), -0.24 + 0.17 * math.cos(t), 0.99 + 0.15 * math.sin(t)) for t in (2 * math.pi * i / 12 for i in range(13))], 0.012, CREAM, 4); m.F.bar('metal', (0.0, -0.24, 0.99), (0.4, -0.24, 0.8), 0.03, 0.03, STEEL)
    if not roof:                                                 # (a low screen in a chrome frame, raked)
        F = [(0.2, -0.47, 1.05), (0.07, -0.44, 1.31), (0.07, 0.44, 1.31), (0.2, 0.47, 1.05)]; m.F.tube('metal', F, 0.016, CHROME, 5); m.b.face('glass', F, 0x8fa9b5, (1, 0, 0.4)); m.b.face('glass', F, 0x8fa9b5, (-1, 0, -0.4)); return
    G = lambda q: [(q[0], -q[3], 1.04), (q[1], -q[4], q[2] - 0.11), (q[1], -q[4] * 0.88, q[2] - 0.025), (q[1], -q[4] * 0.45, q[2] + 0.012), (q[1], 0.0, q[2] + 0.02)]
    rings = [h + [(u, -v, y) for u, v, y in h[-2::-1]] for q in ROOF for h in (G(q),)]; c = top or col
    skin(m.a, rings, c, leave=lambda i, j: (j in (0, 7) and i in (1, 3)) or (i == 6 and j in (2, 3, 4, 5)), axis=1.1); f = rings[0]
    m.a.face('sheet', [f[1], f[2], f[3], f[4], f[5], f[6], f[7], (0.075, 0.5, 1.29), (0.075, -0.5, 1.29)], c, (1, 0, 0.3)); [m.T.bar('sheet', (0.2, s * 0.54, 1.04), (0.06, s * 0.49, 1.3), 0.05, 0.05, c if not callable(c) else OXIDE) for s in (-1, 1)]
    if glass:
        g = 0x39444f; m.b.face('glass', [(0.18, -0.52, 1.05), (0.18, 0.52, 1.05), (0.065, 0.48, 1.29), (0.065, -0.48, 1.29)], g, (1, 0, 0.3)); a, b = rings[6], rings[7]; m.b.face('glass', [a[2], a[6], b[6], b[2]], g, (-1, 0, 0.5))
        for i in (1, 3):
            for j, s in ((0, -1), (7, 1)): p = [rings[i][j], rings[i + 1][j], rings[i + 1][j + 1], rings[i][j + 1]]; m.b.face('glass', [(e[0], e[1] - s * 0.015, e[2]) for e in p], g, (0, s, 0.1))


def lick(u0, u1, y0, y1, w, dip=0.0, n=9):
    """One tongue of flame from (u0, y0) to its point at (u1, y1), w wide at its root, swinging by `dip` on the way."""
    C = [(u0 + (u1 - u0) * t, y0 + (y1 - y0) * (t * t * (3 - 2 * t)) + dip * math.sin(math.pi * t * 1.6)) for t in (i / n for i in range(n + 1))]; up, dn = [], []
    for i, (x, y) in enumerate(C): a, b = C[max(0, i - 1)], C[min(n, i + 1)]; l = math.hypot(b[0] - a[0], b[1] - a[1]); e = w / 2 * (1 - (i / n)) ** 0.8 * (1 + 0.25 * math.sin(i * 0.9)); up.append((x - (b[1] - a[1]) / l * e, y + (b[0] - a[0]) / l * e)); dn.append((x + (b[1] - a[1]) / l * e, y - (b[0] - a[0]) / l * e))
    return Polygon(up + dn[::-1]).buffer(0)


def flames(root, tongues, r=0.05):
    """Tongues grown together at their root, the bays between them round, as they are laid out with tape before the paint."""
    return unary_union([root] + [lick(*t) for t in tongues]).buffer(r).buffer(-2 * r).buffer(r, quad_segs=3).simplify(r * 0.12)


def painted_flames(m):
    """Yellow at the cowl, orange, then red to the points, on both sides of the tub, a thin line round them."""
    f = flames(rect(0.4, 0.5, 0.55, 0.93), [(0.5, -1.45, 0.875, 0.88, 0.12, 0.025), (0.5, -0.75, 0.765, 0.8, 0.105, -0.03), (0.5, -1.15, 0.655, 0.69, 0.115, 0.03), (0.5, -0.5, 0.545, 0.56, 0.09, 0.0)], 0.012)
    fire = lambda u, v, y: mixed(0xffd873, 0xff8a3f, min(1, max(0, (0.5 - u) / 0.7))) if u > -0.2 else mixed(0xff8a3f, 0xd9434a, min(1, (-0.2 - u) / 0.9))
    for g, c, o, h in ((f.buffer(0.016), 0x9adfe0, 0.004, 0.6), (f, fire, 0.008, 0.25)):
        hold(h)
        for a, b in zip(TUB, TUB[1:]):
            for y0, y1 in ((0.4, 0.74), (0.74, 0.955)):
                for q in getattr(g.intersection(rect(b[0], y0, a[0], y1)), 'geoms', [g.intersection(rect(b[0], y0, a[0], y1))]):
                    if q.geom_type != 'Polygon' or q.area < 1e-5: continue
                    for t in cut(q).geoms:
                        for s in (-1, 1): m.b.face('paint', [(u, s * (side(u, y) + o), y) for u, y in list(t.exterior.coords)[:3]], c, (0, s, 0))
    hold(1.0)


def rod(col, roof=True, rim=0xa33a36, seat=OX, fire=False, top=None, lit=True):
    """A whole one, standing on its wheels."""
    m = Model(); frame(m); motor(m.F); body(m, col, roof, True, seat, top); grille(m, top or col)
    for s in (-1, 1):
        wheel(m.b, -1.3, s * 0.84, 0.385, 0.24, s, rim); wheel(m.b, 1.42, s * 0.78, 0.32, 0.15, s, rim); m.F.bar('metal', (1.2, 0, 0.72), (1.2, s * 0.42, 0.78), 0.03, 0.03, CHROME)
        spin(m.b, 'metal', (1.2, s * 0.42, 0.82), [(0.0, -0.15), (0.07, -0.12), (0.105, -0.03), (0.112, 0.03)], CHROME, 10, cap=False); m.b.face('lamp' if lit else 'milk', [(1.225, s * 0.42 + 0.104 * math.cos(2 * math.pi * i / 10), 0.82 + 0.104 * math.sin(2 * math.pi * i / 10)) for i in range(10)], 0xffefc8, (1, 0, 0), lit)
    if fire: painted_flames(m)
    return m


def trestle(x, z, deg, h=0.62, w=1.3, col=WOOD):
    T = L.T(x, z, deg); y = L.gy(T); T.bar('wood', (-w / 2, 0, y + h - 0.05), (w / 2, 0, y + h - 0.05), 0.09, 0.1, col); [T.small().bar('wood', (s * (w / 2 - 0.12), e * 0.26, y), (s * (w / 2 - 0.16), 0, y + h - 0.08), 0.05, 0.08, dim(col, 0.85), skip='az') for s in (-1, 1) for e in (-1, 1)]


# ================================================================ the gate: a flamed coupe up on the sign, its nose to the street
L.S.clear(at(-9.5, -15), at(0, -15), at(0, 0), at(-9.5, 0)); L.S.clear(at(-9.5, 7.5), at(46, 7.5), at(46, 15.8), at(-9.5, 15.8))
gx, gz = at(-6.3, 11.2); g = M.ground(gx, gz)
L.pylon(gx, gz, 0, 4.3, 3.3, 0x3a2f45, rows=[('ROMU & RAUTA', 0.36, PINK, 'neon'), ('OSIA . SWAP . KAHVIA', 0.17, 0xfff2dc, True)], edge=AMBER)
flamed = rod(0x34303c, fire=True, rim=0xd9584f, seat=CREAM); flamed.put(gx - 0.1, gz, 90, g + 4.62, pitch=9)
P = L.T(gx, gz, 0)
for u in (-1.0, 0.9): P.bar('metal', (u, 0, g + 4.25), (u * 1.05, 0, g + 5.0 - 0.17 * u), 0.12, 0.12, 0x5a5b64)
for s in (-1, 1): L.f.lathe('metal', gx - 6640 + s * 1.9, gz - 576 + 1.5 * s, [(0.12, g), (0.12, g + 0.12), (0.05, g + 0.14), (0.09, g + 0.34)], DARK, 7)

# ---- the wall to the street: the club's rod drawn long, flames streaming off it, the name over them by a sign painter's hand
def wallpaint():
    a, b = (6623.6, 555.2), (6620.3, 569.6); l = math.hypot(b[0] - a[0], b[1] - a[1]); T = L.T(a[0], a[1], math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))); y = max(M.ground(6622.6, 556), M.ground(6619.8, 568)) + 0.12; F = T.small(); H = 4.25; O = 0.14
    hold(0.7); T.box('paint', 0.25, l - 0.25, 0.02, O, y, y + H, lambda u, v, q: mixed(0x4a3350, 0x262034, (q - y) / H), 'ns'); n = 6
    for i in range(n): T.face('paint', [(0.25 + (l - 0.5) * (i + p) / n, O, y + H * q) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))], lambda u, v, q: mixed(0x6a3f5c, 0x262034, min(1, (q - y) / H * 1.15)), (0, 1, 0))
    def lay(g, c, o, h=0.5, near=True):                          # (c: a colour, or one by where it is along the wall)
        hold(h); c0 = c; c = (lambda p, q, r: c0((p - T.o[0]) * T.c + (q - T.o[1]) * T.s, 0, r - y)) if callable(c0) else c0
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type == 'Polygon' and q.area > 1e-4:
                for t in cut(q).geoms: (F if near else T).face('paint', [(p[0], O + o, y + p[1]) for p in list(t.exterior.coords)[:3]], c, (0, 1, 0))
        hold(1.0)
    # the rod's side, 5.6 m long, its nose to the right: to the yard's gate
    c, e = 11.2, 1.45; X = lambda u: c + (u + 0.1) * e; V = lambda q: 0.18 + q * e; poly = lambda P: Polygon([(X(u), V(q)) for u, q in P])
    tub = poly([(0.55, .5), (0.55, 1.03), (0.2, 1.06), (0.05, 1.37), (-0.1, 1.43), (-0.5, 1.46), (-0.9, 1.44), (-1.1, 1.36), (-1.25, 1.2), (-1.36, 1.08), (-1.62, 0.99), (-1.82, 0.86), (-1.94, 0.7), (-1.8, .62), (-1.3, .5), (-0.9, .46)]).buffer(0.04).buffer(-0.04); hood = poly([(1.2, .5), (1.2, 1.1), (0.55, 1.03), (0.55, .5)]); nose = poly([(1.17, .42), (1.33, .5), (1.36, .9), (1.3, 1.08), (1.16, 1.13)])
    win = unary_union([poly([(0.1, 1.09), (-0.0, 1.33), (-0.42, 1.36), (-0.42, 1.09)]), poly([(-0.5, 1.09), (-0.5, 1.36), (-0.82, 1.35), (-0.98, 1.09)])]); wh = lambda u, r: Point(X(u), 0.18 + r * e).buffer(r * e, quad_segs=5)
    f = flames(Polygon([(X(-0.3), 0.25), (X(-1.4), 0.2), (X(-2.0), 0.4), (X(-2.15), 1.2), (X(-1.95), 2.0), (X(-1.2), 2.35), (X(-0.3), 2.1)]), [(X(-1.7), 0.75, 2.05, 2.6, 0.7, 0.25), (X(-1.8), 4.6, 1.75, 2.1, 0.45, -0.12), (X(-1.8), 2.1, 1.35, 1.75, 0.62, -0.3), (X(-1.8), 0.55, 0.95, 1.15, 0.55, 0.28), (X(-1.8), 3.7, 0.6, 0.62, 0.42, -0.1), (X(-1.7), 1.7, 0.36, 0.28, 0.3, 0.1)], 0.07)
    f = f.union(unary_union([lick(1.75, 0.95, 1.42, 1.5, 0.16, 0.02, 6), lick(3.0, 2.2, 0.5, 0.45, 0.14, 0.02, 6)]).buffer(0.02)); K = ((9.0, 0xffe27a), (7.2, 0xffb03a), (4.8, 0xff6f35), (2.4, 0xe8447a), (0.4, 0xa04fb0))
    def fire(u, v=0, q=0):                                       # (yellow behind the wheel, orange, red, violet at the points)
        if u >= K[0][0]: return K[0][1]
        for (a, c1), (b, c0) in zip(K, K[1:]):
            if u >= b: return mixed(c0, c1, (u - b) / (a - b))
        return K[-1][1]
    slices = lambda g: [g.intersection(rect(1.2 * i, 0, 1.2 * i + 1.2, 4.2)) for i in range(9)]
    lay(f.buffer(0.065), 0x8fe0e2, 0.008, 0.5); [lay(q, fire, 0.016, 0.12) for q in slices(f)]; [lay(q, lambda u, v, y1: mixed(fire(u + 1.6), 0xfff0b0, 0.3), 0.024, 0.15) for q in slices(f.buffer(-0.13).simplify(0.01))]
    lay(unary_union([tub, hood, nose]).buffer(0.06), 0x1d1a24, 0.03); lay(tub, MINT, 0.038); lay(hood, dim(MINT, 0.9), 0.038); lay(nose, CHROME, 0.042); lay(win, 0x2c2a3a, 0.046)
    for i in range(5): lay(poly([(0.65 + i * 0.09, .62), (0.69 + i * 0.09, .62), (0.69 + i * 0.09, .92), (0.65 + i * 0.09, .92)]), 0x2c2a3a, 0.046)
    for u, r in ((-1.3, 0.42), (1.42, 0.35)): lay(wh(u, r), 0x1d1a24, 0.05); [lay(Point(X(u), 0.18 + r * e).buffer(r * e * k, quad_segs=5), q, 0.054 + i * 0.006) for i, (k, q) in enumerate(((0.8, 0xf4efe2), (0.55, 0xd9584f), (0.22, CHROME)))]
    lay(poly([(0.12, .56), (0.14, .56), (0.14, 1.02), (0.12, 1.02)]), 0x4d7f78, 0.046); lay(poly([(-0.6, .52), (-0.58, .52), (-0.58, 1.02), (-0.6, 1.02)]), 0x4d7f78, 0.046); lay(rect(0.25, 0.1, l - 0.25, 0.17), 0x8fd9dc, 0.02)
    # the name: a shade first, then the letters
    for d, col, o in ((0.055, 0xe0619a, 0.05), (0.0, 0xfff2d8, 0.06)): L.word(F, 5.0 + d, O + o, y + 3.02 - d, 'Romu & Rauta', 0.86, col, font='diner', keep=0.6)
    L.word(F, 11.9, O + 0.05, y + 3.2, 'AUTOKERHO', 0.36, 0x8fe0e2, font='slant', keep=0.6)
    for u in (3.0, 7.4, 11.6): F.tube('metal', [(u, 0.1, y + H + 0.02), (u, 0.5, y + H + 0.32), (u, 0.95, y + H + 0.22)], 0.02, DARK, 5); F.lathe('metal', u, 1.0, [(0.17, y + H + 0.08), (0.06, y + H + 0.24)], 0x3f6f68, 9); hold(0.2); F.lathe('lamp', u, 1.0, [(0.15, y + H + 0.07), (0.0, y + H + 0.06)], 0xffe0ac, 8, cap=False); hold(1.0); L.pool(*L.xz(T, u, 1.8), 2.4, WARM, 0.22)
wallpaint()

# ---- under it: where they sat a minute ago, a fire, two chairs, the car nobody has moved since June
L.barrel(*at(-4.4, -4.6)); L.chair(*at(-5.6, -5.5), 312, 0xb86f86); L.chair(*at(-3.2, -5.9), 28, 0x5f9ea8); L.chair(*at(-5.8, -3.6), 235, 0xc9a24d); L.reel(*at(-2.6, -3.6)); L.boombox(*at(-2.6, -3.6), 60, y=M.ground(*at(-2.6, -3.6)) + 0.72); L.cooler(*at(-3.4, -2.5), 40, 0xc05a4c); L.pallets(*at(-6.7, -7.4), W + 90, 3, 1.8, cushion=0x5f8f8c)
L.lights([at(-7.8, -13.0), at(-7.6, -7.4), at(-7.4, -1.6), at(-0.3, -0.3)], h=3.9, posts=(0, 1, 2), cols=(WARM, 0xffc9a0))

# ================================================================ the workshop's long side
y0 = L.gy(Y, 14, 0.6)
D = L.doors(at(8, 0), at(26.6, 0), y0, 5, 3.0, col=0xc9d2cf, trim=0x7a3b41, lit=(0, 1, 3), proud=0.07)
# a rod drawn in tube over the doors, and the name behind it
def neonrod(T, u, v, y, l, col=PINK, glass=CYAN, wheels=AMBER):
    e = l / 3.5; P = lambda a, b: (u + (a + 0.25) * e, v, y + (b - 0.1) * e); arc = lambda c, r, h, a0=0, a1=2 * math.pi, n=12: [P(c + r * math.cos(t), h + r * math.sin(t)) for t in (a0 + (a1 - a0) * i / n for i in range(n + 1))]
    L.tube(T, [P(*q) for q in ((1.32, .5), (1.34, 1.0), (1.22, 1.12), (0.5, 1.04), (0.2, 1.06), (0.05, 1.38), (-0.45, 1.46), (-0.95, 1.43), (-1.3, 1.12), (-1.7, .95), (-1.93, .68), (-1.75, .6))], col, 0.024); L.tube(T, [P(-0.85, .46), P(1.05, .46)], col, 0.024); L.tube(T, [P(*q) for q in ((0.08, 1.1), (-0.02, 1.32), (-0.42, 1.38), (-0.42, 1.1), (0.08, 1.1))], glass, 0.018); L.tube(T, [P(*q) for q in ((-0.52, 1.1), (-0.52, 1.38), (-0.86, 1.36), (-1.06, 1.1), (-0.52, 1.1))], glass, 0.018)
    L.tube(T, arc(-1.3, 0.385, 0.385), wheels, 0.024); L.tube(T, arc(1.42, 0.31, 0.31), wheels, 0.024)
    for a, b, h in ((-2.1, -3.1, .86), (-2.15, -2.75, .7), (-2.0, -2.9, .5)): L.tube(T, [P(a, h), P((a + b) / 2, h + 0.05), P(b, h - 0.02)], AMBER, 0.02)
hold(0.7); Y.box('metal', 9.0, 25.4, 0.02, 0.1, y0 + 3.62, y0 + 4.78, 0x33293c, ''); hold(1.0); neonrod(Y, 11.6, 0.18, y0 + 3.74, 3.0); L.neon(Y, 19.4, 0.12, y0 + 3.9, 'ROMU & RAUTA', 0.62, PINK, font='slant', solid=0x6a3350); L.halo(Y, 11.6, 0.12, y0 + 4.2, 2.6, 1.1, PINK, 0.16)
for u in (12, 19): L.pool(*at(u, 1.8), 2.8, PINK, 0.08, oval=1.5, deg=W)

# a wall of caps and shells: every car they ever took apart
F = Y.small(); caps = Model()
hold(0.6); Y.box('boards', 0.9, 6.9, 0.02, 0.07, y0 + 0.55, y0 + 3.75, 0x5f4a52, 'b'); hold(1.0)
for i in range(22): u, h = 0.66 * (i % 8) + 0.33 * (i // 8 % 2), 0.98 + 0.62 * (i // 8); r = 0.21 + 0.045 * ((i * 7) % 3); spin(caps.b, 'metal', (u, 0.08, h), [(r, 0.0), (r * 0.8, 0.045), (r * 0.45, 0.03), (r * 0.3, 0.07), (0.0, 0.085)], (CHROME, 0xe3c98a, 0xb9c4cc, 0xd98a7a)[i % 4], 10, 'v', False)
caps.put(*at(1.4, 0), W - 90, y0)
for i, (u, c) in enumerate(((1.7, OXIDE), (3.1, 0x7f9aa6), (4.5, 0xb8a06a), (5.9, 0x86a58f))): m = Model(); grille(m, c, 0, 0); m.put(*at(u, 0.17), W, y0 + 2.42)
L.tyres(*at(0.9, 1.0), 5); L.tyres(*at(1.7, 1.2), 3); L.drums(*at(6.4, 0.7), W, 3); L.engine(*at(4.4, 1.3), 40, 0x6fa39a); L.rubbish(*at(27.4, 0.6))

# ---- before the second door: the frame on trestles, an engine hanging over it from the crane, bottles and the welder's curtain
cu, cv = 13.4, 2.75; cy = M.ground(*at(cu, cv)); bare = Model(); frame(bare, 0x8f4a42); wheel(bare.b, -1.3, 0.84, 0.385, 0.24, 1, 0xd9cfb8); bare.put(*at(cu, cv), W + 90, cy + 0.26)
for u in (-1.05, 1.0): trestle(*at(cu - u, cv), W + 90, 0.62, 1.25)
E = Model(); motor(E.T, 0.0, 0.0, 0x6fa39a, False); ex, ez = at(cu - 0.95, cv + 0.05); E.put(ex, ez, W + 90, cy + 1.05, pitch=6)
C = L.T(*at(cu - 0.95, cv + 0.05), W); c = 0xc2503f; hold(0.45)
for s in (-1, 1): C.bar('metal', (s * 0.34, -1.75, cy + 0.12), (s * 0.5, 0.55, cy + 0.1), 0.08, 0.1, c); L.f.lathe('metal', *C.P(s * 0.5, 0.5), [(0.05, cy), (0.05, cy + 0.09)], DARK, 6)
C.bar('metal', (-0.4, -1.7, cy + 0.14), (0.4, -1.7, cy + 0.14), 0.09, 0.1, c); C.bar('metal', (0, -1.65, cy + 0.1), (0, -1.65, cy + 1.75), 0.1, 0.1, c); C.bar('metal', (0, -1.7, cy + 1.7), (0, 0.05, cy + 2.25), 0.09, 0.12, c); C.bar('metal', (0, -1.6, cy + 0.75), (0, -0.85, cy + 1.92), 0.06, 0.06, STEEL); hold(1.0); L.f.tube('metal', [(*C.P(0, 0), cy + 2.2), (*C.P(0, 0), cy + 1.6)], 0.012, 0x33343b, 4)
L.solid(Y, cu - 1.7, cu + 1.9, cv - 0.75, cv + 0.75, cy + 1.0); L.solid(Y, cu - 1.45, cu - 0.4, cv - 1.8, cv - 0.7, cy + 1.8)
for i, (c, h) in enumerate(((0x7b3d40, 1.15), (0x5f7f9a, 1.4))): L.k.lathe('paint', *Y.P(9.5 + i * 0.3, 1.1), [(0.11, y0 + 0.1), (0.115, y0 + h - 0.15), (0.06, y0 + h), (0.035, y0 + h + 0.03), (0.035, y0 + h + 0.14)], c, 9)
F.box('metal', 9.3, 10.0, 0.9, 1.3, y0 + 0.04, y0 + 0.1, 0x55565e, ''); L.post(Y, 9.65, 1.1, 0.35, 1.5); hold(0.35)
for i in range(6): Y.face('sheet', [(10.6 + i * 0.36, 1.0 + 0.05 * (i % 2), y0 + 0.2), (10.96 + i * 0.36, 1.05 - 0.05 * (i % 2), y0 + 0.2), (10.96 + i * 0.36, 1.05 - 0.05 * (i % 2), y0 + 1.85), (10.6 + i * 0.36, 1.0 + 0.05 * (i % 2), y0 + 1.85)], lambda u, v, q: mixed(0xd97a3f, 0xffb45f, (q - y0) / 2), (0, 1, 0))
hold(1.0); F.bar('metal', (10.55, 1.02, y0 + 1.88), (12.8, 1.02, y0 + 1.88), 0.03, 0.03, STEEL); [F.bar('metal', (u, 1.02, y0), (u, 1.02, y0 + 1.88), 0.03, 0.03, STEEL) for u in (10.55, 12.8)]
Y2 = L.T(*at(15.7, 1.2), W); L.cabinet(Y2, 0, 0, y0 + 0.02, OX); L.jack(*at(16.8, 3.4), 110)

# ---- the finished one, out in the light
star = rod(CREAM, roof=False, rim=0x9e3a3a, seat=OX); sx, sz = at(22.2, 3.0); star.put(sx, sz, 58, M.ground(sx, sz)); T = L.T(sx, sz, 58 + 90); L.solid(T, -1.95, 1.75, -0.9, 0.9, M.ground(sx, sz) + 1.1)

# ---- the club room's door, its jukebox playing to nobody
hold(0.5); Y.box('paint', 29.0, 29.95, 0.0, 0.12, y0, y0 + 2.1, 0x3f6f68, 'b'); hold(0.2); F.box('lamp', 29.2, 29.75, 0.12, 0.13, y0 + 1.25, y0 + 1.85, 0xffdca8, 'nwebt', True); hold(1.0); F.box('metal', 28.9, 30.05, 0.0, 0.7, y0 + 2.4, y0 + 2.47, 0x7a3b41, ''); L.word(F, 29.47, 0.72, y0 + 2.5, 'KERHO', 0.3, 0xffe2b0, 'lamp', font='diner', lit=True, keep=0.1)
J = L.T(*at(31.0, 0.45), W); jy = y0 + 0.02; hold(0.4); J.box('wood', -0.42, 0.42, -0.3, 0.26, jy, jy + 1.0, 0x8a5a3f, 'b')
J.face('wood', [(0.42 * math.cos(t), 0.26, jy + 1.0 + 0.42 * math.sin(t)) for t in (math.pi * i / 10 for i in range(11))], 0x8a5a3f, (0, 1, 0)); [J.face('wood', [(0.42 * math.cos(t0), -0.3, jy + 1.0 + 0.42 * math.sin(t0)), (0.42 * math.cos(t1), -0.3, jy + 1.0 + 0.42 * math.sin(t1)), (0.42 * math.cos(t1), 0.26, jy + 1.0 + 0.42 * math.sin(t1)), (0.42 * math.cos(t0), 0.26, jy + 1.0 + 0.42 * math.sin(t0))], 0x6f4632, (math.cos(t0), 0, math.sin(t0))) for t0, t1 in ((math.pi * i / 10, math.pi * (i + 1) / 10) for i in range(10))]; hold(1.0)
for r, c in ((0.38, PINK), (0.31, AMBER)): L.tube(J, [(-r, 0.28, jy + 0.2), *[(r * math.cos(t), 0.28, jy + 1.0 + r * math.sin(t)) for t in (math.pi - math.pi * i / 8 for i in range(9))], (r, 0.28, jy + 0.2)], c, 0.025)
hold(0.2); J.small().face('lamp', [(0.27 * math.cos(t), 0.27, jy + 1.02 + 0.27 * math.sin(t)) for t in (math.pi * i / 8 for i in range(9))], 0xffe6b0, (0, 1, 0), True); hold(1.0); J.small().box('metal', -0.27, 0.27, 0.26, 0.28, jy + 0.3, jy + 0.78, 0xc9a24d, 'n'); L.pool(*at(31.0, 1.4), 1.5, PINK, 0.14); L.solid(J, -0.45, 0.45, -0.32, 0.3, jy + 1.3)

# ================================================================ the swap meet along the fence: tables, tarpaulins, what has lain in a barn since the war
def table(u, v, deg, cloth, goods):
    x, z = at(u, v); T = L.T(x, z, W + 180 + deg); y = L.gy(T); F = T.small(); hold(0.6); T.box('wood', -0.95, 0.95, -0.36, 0.36, y + 0.72, y + 0.76, 0xb08d68, '')
    if cloth: T.face('sheet', [(-0.96, 0.37, y + 0.77), (0.96, 0.37, y + 0.77), (0.96, 0.42, y + 0.22), (-0.96, 0.42, y + 0.22)], cloth, (0, 1, 0)); T.face('sheet', [(-0.96, -0.37, y + 0.77), (0.96, -0.37, y + 0.77), (0.96, 0.37, y + 0.77), (-0.96, 0.37, y + 0.77)], cloth, (0, 0, 1))
    hold(1.0); [F.bar('metal', (s * 0.8, e * 0.3, y), (s * 0.8, -e * 0.3, y + 0.72), 0.03, 0.03, STEEL, skip='az') for s in (-1, 1) for e in (-1, 1)]; L.solid(T, -0.95, 0.95, -0.36, 0.36, y + 0.8); q = y + 0.77
    for i, g in enumerate(goods):
        e = -0.72 + 1.44 * i / max(1, len(goods) - 1); w = 0.05 * (-1) ** i
        if g == 'cap': [L.f.lathe('metal', *T.P(e, w), [(0.17, q + j * 0.05), (0.15, q + 0.04 + j * 0.05), (0.05, q + 0.07 + j * 0.05)], CHROME, 10) for j in range(2)]
        if g == 'lamp': [spin_at(T, (e + s * 0.13, w, q + 0.13)) for s in (-1, 1)]
        if g == 'carb': L.f.lathe('metal', *T.P(e, w), [(0.06, q), (0.05, q + 0.14), (0.12, q + 0.15), (0.12, q + 0.22), (0.03, q + 0.25)], 0xc9ced4, 9)
        if g == 'box': hold(0.6); F.box('paint', e - 0.17, e + 0.17, w - 0.13, w + 0.13, q, q + 0.16, 0xc0956a, 'b'); [F.box('metal', e - 0.13 + j * 0.09, e - 0.07 + j * 0.09, w - 0.08, w + 0.06, q + 0.16, q + 0.2 + 0.03 * (j % 2), (RUST, STEEL, 0x5f7f9a)[j], 'b') for j in range(3)]; hold(1.0)
        if g == 'mugs': [L.f.lathe('paint', *T.P(e + 0.1 * j, w + 0.05 * (j % 2)), [(0.035, q), (0.04, q + 0.09)], (0xf1ede2, 0xe58f9e, 0x9fd0c2)[j], 7) for j in range(3)]; L.f.lathe('metal', *T.P(e - 0.16, w), [(0.09, q), (0.1, q + 0.16), (0.07, q + 0.2), (0.02, q + 0.24)], 0x8fb5c4, 9)
        if g == 'sign': hold(0.5); F.box('paint', e - 0.2, e + 0.2, w - 0.02, w + 0.02, q, q + 0.3, 0xf0c23e, 'b'); hold(1.0); L.word(F, e, w + 0.025, q + 0.09, 'OSIA', 0.12, 0x7a2b30, font='slant', keep=0.6)
def spin_at(T, p):
    k = Model(); spin(k.b, 'metal', (0, 0, 0), [(0.0, -0.17), (0.08, -0.12), (0.115, 0.0)], CHROME, 9, cap=False); k.b.face('milk', [(-0.01, 0.105 * math.cos(2 * math.pi * i / 9), 0.105 * math.sin(2 * math.pi * i / 9)) for i in range(9)], 0xfff3d8, (1, 0, 0)); x, z = L.xz(T, p[0], p[1]); k.put(x, z, math.degrees(T.a), p[2])
table(17.6, 11.4, 4, 0xb86f86, ('lamp', 'carb', 'cap', 'sign')); table(20.6, 11.6, -5, None, ('box', 'carb', 'box', 'cap')); table(30.4, 11.5, 3, 0x5f8f8c, ('cap', 'lamp', 'box', 'carb')); table(38.6, 11.6, -3, 0xe3c98a, ('mugs', 'cap', 'mugs', 'box'))
def tarp(u, v, w, d, col, deg=0):
    x, z = at(u, v); T = L.T(x, z, W + deg); g = lambda a, b: L.gy(T, a, b) + 0.02; hold(0.5); [T.small().face('sheet', [(a, b, g(a, b)), (a + w / 2, b, g(a + w / 2, b)), (a + w / 2, b + d, g(a + w / 2, b + d)), (a, b + d, g(a, b + d))], dim(col, 0.96 + 0.08 * (a < -0.1)), (0, 0, 1)) for a, b in ((-w / 2, -d / 2), (0, -d / 2))]; hold(1.0); return T
def bumper(T, u, v, l=1.5, bend=0.14): y = L.gy(T, u, v) + 0.08; T.small().tube('metal', [(u + l * (t - 0.5), v - bend * (2 * t - 1) ** 2, y) for t in (i / 7 for i in range(8))], 0.05, CHROME, 5)
T = tarp(24.4, 11.8, 3.0, 1.9, 0x6f8fa6, 3); bumper(T, -0.5, 0.55); bumper(T, -0.4, 0.2, 1.35); L.tyres(*L.xz(T, 1.0, -0.3), 1, 0.36, 0.22, False)
for i, c in enumerate((0xa33a36, CREAM, 0x7f9aa6)): m = Model(); wheel(m.b, 0, 0, 0.35, 0.2, 1, c, i != 1, 12); m.put(*L.xz(T, -1.0 + i * 0.74, -0.1), W + 90, L.gy(T, -1.0 + i * 0.74, -0.45) + 0.12, roll=86)
for i, c in enumerate((OXIDE, 0x5c5b63, 0xd9c9a4)): m = Model(); grille(m, c, 0, -0.42); m.put(*at(26.6 + i * 0.75, 12.4 - 0.1 * i), W + 180, M.ground(*at(26.6 + i * 0.75, 12.4)) + 0.02, pitch=14)
T = tarp(34.6, 11.7, 2.6, 1.8, 0xb89a7c, -4); L.engine(*L.xz(T, -0.6, 0), 200, 0xa9764f); bumper(T, 0.5, 0.5, 1.3); [L.tyres(*L.xz(T, 0.6 + 0.02 * i, -0.4), 2, 0.34, 0.2) for i in (0,)]
L.aframe(*at(14.6, 10.6), W + 118, [('SWAP', 0.26, 0xffd2a0), ('VAIHDA', 0.15, 0xf4f0e6), ('TAI OSTA', 0.13, 0xf4f0e6)], col=0x33413f)
L.lights([at(13.4, 13.2), at(19.6, 10.4), at(26.6, 13.3), at(32.4, 10.3), at(37.9, 13.4), at(43.2, 10.6)], h=3.6, cols=(WARM, 0xffd9b0, 0xffb98a))
L.chair(*at(19.2, 12.9), 200, 0x5f9ea8); L.chair(*at(31.8, 13.0), 175, 0xb86f86); L.cooler(*at(21.9, 12.6), 20); L.grill(*at(41.0, 12.2)); L.picnic(*at(43.0, 13.4), W + 12)

# ================================================================ the open shed at the yard's end: the next one
hx, hz = at(51.2, -6.1); Q = L.T(hx, hz, W); top = max(L.gy(Q, u / 2, v / 2) for u in range(-9, 10) for v in range(-12, 13)) + 0.05      # (the ground humps in the middle: a floor over all of it)
H, hy = L.hall(hx, hz, W, 9.0, 12.0, 4.7, 2, (0, 1), col=0xb9b3a6, door=0xc9d2cf, trim=0x7a3b41, part='boards', neon=AMBER, name='SEURAAVA', floor=top)
nx = Model(); body(nx, lambda u, v, y: mixed(OXIDE, 0x8f8a86, min(1, max(0, (noise(int(u * 3), int(y * 5), int(v > 0)) - 0.45) * 4))), True, False, None); bx, bz = L.xz(H, -2.25, 3.9); nx.put(bx, bz, W, hy + 0.3)
for v in (2.6, 4.1):
    for s in (-1, 1): H.small().bar('wood', (-2.25 - 0.75, v + s * 0.24, hy), (-2.25 - 0.7, v, hy + 0.72), 0.05, 0.07, WOOD, skip='az'); H.small().bar('wood', (-2.25 + 0.75, v + s * 0.24, hy), (-2.25 + 0.7, v, hy + 0.72), 0.05, 0.07, WOOD, skip='az')
    H.bar('wood', (-3.05, v, hy + 0.74), (-1.45, v, hy + 0.74), 0.09, 0.1, WOOD)
L.solid(H, -3.0, -1.5, 1.9, 4.5, hy + 1.6); L.tyres(*L.xz(H, 0.0, -4.9), 4)
L.lift(H, 2.25, 2.2, hy, 1.15, col=0xc2503f); x, z = L.xz(H, 2.25, 2.3); L.car(x, z, W, 'mustang #2f8f86', lift=round(hy - M.ground(x, z) + 1.17, 2))

# ---- what is on the ground: oil where they stand, and how somebody left for the street last night
def oil(x, z, r, dark=0.62):
    n = 9; q = [(r * (0.7 + 0.5 * noise(i, x, 1))) for i in range(n)]; P = lambda i, k: (lambda X, Z: (*L.S.uv((X, Z)), M.ground(X, Z) + 0.028))(x + k * q[i % n] * math.cos(2 * math.pi * i / n) * 1.3, z + k * q[i % n] * math.sin(2 * math.pi * i / n))
    for i in range(n): L.raw('skid', [(*L.S.uv((x, z)), M.ground(x, z) + 0.028), P(i, 1), P(i + 1, 1)], [(dark, dark, dark * 1.04), (0.94, 0.94, 0.95), (0.94, 0.94, 0.95)], [(0.5, 0.5), (0.5, 0.6), (0.6, 0.5)])
for u, v, r in ((13.0, 3.9, 0.8), (17.8, 4.4, 0.55), (23.4, 4.6, 0.6), (8.8, 4.0, 0.45), (33.0, 4.9, 0.6), (39.4, 5.2, 0.5), (45.8, 4.0, 0.8)): oil(*at(u, v), r)
for o in (-0.72, 0.72): L.skid([(lambda t: at(3.0 - 15.5 * t + (o * math.sin(1.35 * t * t) if t > 0 else 0), 6.6 - 6.5 * t ** 2.4 + o * math.cos(1.35 * t * t)))(i / 22) for i in range(23)], dark=0.4)
L.burn(at(36, 7.6), at(22, 7.0), 0.4)

# ---- the cars: slanted along the wall as they really stand there, sellers' cars behind the tables, one by the fire
for u, v, d, c in ((34.6, 3.0, 50, 'belair #2f9c9a'), (38.2, 3.1, 54, 'mustang #8f1216'), (41.8, 3.0, 49, 'amazon #1c2433')): L.car(*at(u, v), d, c)
L.car(*at(18.6, 14.2), W + 88, 'hiace #c2ab7e'); L.car(*at(29.7, 14.5), W - 92, 'volvo240 #6b1a1c'); L.car(*at(35.0, 14.5), W + 91, 'saab96 #4f6b3a')
L.car(*at(-3.3, -10.8), W + 96, 'belair #0d0d0f'); L.car(*at(24.0, 14.8), W + 93, 'amazon #9fb6c4'); L.car(*at(6.0, 12.6), 192, 'kupla #e4dfcf'); L.car(*at(9.2, 12.4), 186, 'belair #a3161c')
L.done()
