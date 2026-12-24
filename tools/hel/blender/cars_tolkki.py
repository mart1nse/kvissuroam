"""A night garage in the lane between two sheet-metal halls on Tölkkimäenkuja in Hämeenlinna (24 Dec 2026): bays are for hire there by the half hour, round the
clock and cheaper after dark, with a lift that takes a car by its sills, low ramps for lowered ones, tyre tools and foam. Built: a dark lean-to on the east hall
with four bays wide open, each in a light of its own: foam and water, the lift, an engine under its bonnet, a rolling road; the lane before them wet and strung
with bulbs, shut doors further on, a painted retaining wall with two chairs, a drinks machine at the dark end; a blade sign with a moon at the lane's mouth.
    <Blender python> tools/hel/blender/cars_tolkki.py"""
import math

from shapely import constrained_delaunay_triangles as cut
from shapely.geometry import Polygon, box as rect
from tunerlife import AMBER, COOL, CYAN, DARK, LIME, M, PINK, RED, RUBBER, STEEL, VIOLET, WARM, WHITE, Life, dim, hold, mixed, noise
from parts import soft

L = Life('cars_tolkki', (-462.0, -1515.0), 'hml')
DEG = 73.46; F = L.T(-449.49, -1500.0, DEG); k = F.small(); at = lambda u, v: L.xz(F, u, v)          # (the lane's frame: u south along the east hall's wall, v from it across the lane)
INK, PLUM, NIGHT, STRAW = 0x3a3452, 0x4a3a5c, 0x262338, 0xf6dfae
gy = lambda u, v: L.gy(F, u, v)


# ================================================================ tools of this file
def loc(T, f): return lambda p, q, y: f((p - T.o[0]) * T.c + (q - T.o[1]) * T.s, -(p - T.o[0]) * T.s + (q - T.o[1]) * T.c, y)          # (a colour by the frame's own u, v)


def sheet(T, part, a, b, c, d, n, m, col, out, lit=False):
    """A flat piece a b c d cut n by m, so that a light on it can fall off."""
    P = lambda s, t: tuple((a[i] * (1 - s) + b[i] * s) * (1 - t) + (d[i] * (1 - s) + c[i] * s) * t for i in range(3))
    for i in range(n):
        for j in range(m): T.face(part, [P(i / n, j / m), P((i + 1) / n, j / m), P((i + 1) / n, (j + 1) / m), P(i / n, (j + 1) / m)], loc(T, col), out, lit)


def over(T, u, v, h=0.022, r=0.3): return max(L.gy(T, u + a, v + b) for a in (-r, 0, r) for b in (-r, 0, r)) + h


def floor(u, v, h=0.022):
    """The top of what lies before the bays: the slab, its lip, then the lane."""
    if not U0 + 0.3 < u < U1 - 0.3 or v > D + 1.15: return over(F, u, v, h)
    e = min(Y, over(F, u, D + 1.15, 0.005)); return Y + h if v <= D + 0.45 else Y + (e - Y) * (v - D - 0.45) / 0.7 + h


def lay(u0, u1, col, k=0.3, spread=0.16):
    """The light a door lets out over the ground before it: wider and weaker the farther it goes."""
    c = [((col >> s) & 255) / 255 for s in (16, 8, 0)]; c = [q ** 2.2 * k for q in c]; V, W = (D, D + 0.45, D + 1.15, D + 2.2, D + 3.6, D + 5.6), ((0.0, 0.0), (0.12, 0.8), (0.36, 1.0), (0.64, 1.0), (0.88, 0.8), (1.0, 0.0))
    def P(i, j): v = V[j]; e = spread * (v - D); u = u0 - e + (u1 - u0 + 2 * e) * W[i][0]; return (*F.P(u, v), floor(u, v, 0.03)), (1 - (v - D) / 5.6) ** 1.6 * W[i][1]
    for i in range(5):
        for j in range(len(V) - 1): q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]; L.raw('glow', [p for p, _ in q], [tuple(e * w for e in c) for _, w in q])


def pool(x, z, r, col, k=0.35, n=14, oval=1.0, deg=0.0):
    """carlife.py's light on the ground, laid over every swell of this lane instead of from ring to ring."""
    c = [((col >> s) & 255) / 255 for s in (16, 8, 0)]; c = [q ** 2.2 * k * 0.62 for q in c]; a = math.radians(deg); G = L.T(0, 0); R = [(0.0, 1.0), (0.2, 0.72), (0.42, 0.4), (0.68, 0.14), (1.0, 0.0)]
    def P(t, i): q = 2 * math.pi * i / n; e, w = r * t * math.cos(q) * oval, r * t * math.sin(q); X, Z = x + e * math.cos(a) - w * math.sin(a), z + e * math.sin(a) + w * math.cos(a); return (*G.P(X, Z), over(G, X, Z, 0.03, 0.4))
    for (t0, k0), (t1, k1) in zip(R, R[1:]):
        for i in range(n): q = [(P(t0, i), k0), (P(t0, i + 1), k0), (P(t1, i + 1), k1), (P(t1, i), k1)][0 if t0 else 1:]; L.raw('glow', [p for p, _ in q], [tuple(v * w for v in c) for _, w in q])
L.pool = pool


def oil(u, v, r, dark=0.6, n=12):
    """A stain that has soaked in, whole in the middle, gone at its edge."""
    P = lambda t, i: (*F.P(u + r * t * (0.8 + 0.4 * noise(i % n, u)) * math.cos(2 * math.pi * i / n), v + r * t * (0.8 + 0.4 * noise(i % n, u)) * math.sin(2 * math.pi * i / n)), over(F, u + r * t * math.cos(2 * math.pi * i / n), v + r * t * math.sin(2 * math.pi * i / n), 0.024))
    for i in range(n): L.raw('skid', [P(0, 0), P(1, i), P(1, i + 1)], [(dark,) * 3, (0.96,) * 3, (0.96,) * 3], [(0.5, 0.5), (0, 0), (1, 0)])


def water(T, pts, y, col=0x3c4764, seed=0):
    """Standing water: a level mirror with a soft uneven shore through points (u, v)."""
    q = [(a + 0.5 * (noise(i, seed) - 0.5), b + 0.5 * (noise(i, seed + 7) - 0.5)) for i, (a, b) in enumerate(pts)]
    for _ in range(2): q = [e for a, b in zip(q, q[1:] + q[:1]) for e in ((a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25), (a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75))]
    p = Polygon(q).buffer(0); a, b, c, d = p.bounds; e = 0.9
    for i in range(math.ceil((c - a) / e)):
        for j in range(math.ceil((d - b) / e)):              # (in small pieces, so that it lies on the ground wherever that swells)
            g = p.intersection(rect(a + i * e, b + j * e, a + (i + 1) * e, b + (j + 1) * e))
            for h in getattr(g, 'geoms', [g]):
                if h.geom_type == 'Polygon' and h.area > 1e-3: T.face('glass', [(u, v, y if y is not None else floor(u, v)) for u, v in list(h.exterior.coords)[:-1]], col, (0, 0, 1))


def foam(T, u0, u1, v0, v1, step, base, thick):
    """Foam lying on something (base: its height at u, v) as deep as thick(u, v) says, nothing where that is under 0: one soft white skin."""
    G = T.small().k; n, m = round((u1 - u0) / step), round((v1 - v0) / step); hold(0.12); e = step * 0.6
    H = lambda u, v: base(u, v) + max(-0.012, thick(u, v)); N = lambda u, v: T.D((-(H(u + e, v) - H(u - e, v)), -(H(u, v + e) - H(u, v - e)), 2 * e)); A = [[(u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * j / m) for j in range(m + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(m):
            q = [A[i][j], A[i + 1][j], A[i + 1][j + 1], A[i][j + 1]]
            if max(thick(*p) for p in q) > 0.004: G._smooth('paint', [(*T.P(*p), H(*p)) for p in q], [N(*p) for p in q], [soft(mixed(0xffffff, 0x9fd4dc, min(1, max(0, 0.75 - thick(*p) * 12)))) for p in q])
    hold(1.0)


def blobs(B, a=0.13): return lambda u, v: sum(a * k * max(0.0, 1 - ((u - p) ** 2 + (v - q) ** 2) / (r * r)) ** 2 for p, q, r, k in B) + 0.03 * (noise(round(u * 9), round(v * 9)) - 0.5) - 0.012


# a car's bonnet over its shut one: the shape's own heights by metres from its middle (z, on the middle line, 0.55 m to the side)
BONNET = dict(e36=[(1.8, .70, .665), (1.4, .78, .76), (1.06, .84, .83), (0.8, .885, .87)], golf2=[(1.8, .76, .75), (1.4, .82, .81), (1.0, .87, .86), (0.78, .89, .88)])


def bonnet(x, z, deg, id, col, lift=0.0, angle=58, w=0.62, lamp=True, floor=None):
    """An open bonnet and what is under it, drawn over the shut one of a parked car that stands there (deg: where its nose points)."""
    T = L.T(x, z, deg); G = T.small(); y = L.gy(T) + lift; P = BONNET[id]; hold(0.7)
    for (a, p, q), (b, r, s) in zip(P, P[1:]):
        for e in (-1, 1): G.face('paint', [(0, a, y + p + 0.012), (e * w, a, y + q + 0.012), (e * w, b, y + s + 0.012), (0, b, y + r + 0.012)], 0x17171d, (0, 0.05, 1))
    H = lambda v: y + next(p + (r - p) * (a - v) / (a - b) for (a, p, _), (b, r, _) in zip(P, P[1:]) if b - 1e-6 <= v <= a + 1e-6); f, h = P[0][0], P[-1][0]; hold(0.45)
    c = (f + h) / 2; G.box('metal', -0.16, 0.16, c - 0.3, c + 0.28, H(c) - 0.02, H(c) + 0.085, 0x9aa1a8, 'b'); G.box('paint', -0.11, 0.11, c - 0.27, c + 0.25, H(c) + 0.085, H(c) + 0.12, 0xc8453e, 'b'); [G.lathe('metal', 0, c - 0.2 + i * 0.13, [(0.025, H(c) + 0.12), (0.02, H(c) + 0.135)], STEEL, 6) for i in range(4)]
    G.box('paint', 0.3, 0.52, h + 0.08, h + 0.3, H(h + 0.1) - 0.02, H(h + 0.1) + 0.07, 0x2f3f6a, 'b'); G.lathe('metal', -0.4, h + 0.2, [(0.11, H(h + 0.2) - 0.03), (0.11, H(h + 0.2) + 0.04), (0.05, H(h + 0.2) + 0.06)], 0xd9dce0, 9); G.lathe('metal', 0.42, f - 0.42, [(0.1, H(f - 0.42) - 0.02), (0.1, H(f - 0.42) + 0.08), (0.03, H(f - 0.42) + 0.1)], 0x6f8f9a, 9)
    G.tube('metal', [(-0.16, c, H(c) + 0.03), (-0.34, c + 0.12, H(c) + 0.08), (-0.46, f - 0.12, H(f - 0.12) + 0.05), (0.2, f - 0.08, H(f - 0.08) + 0.05)], 0.035, 0xb9bdc3, 6); G.box('metal', -0.5, 0.5, f - 0.07, f - 0.01, H(f - 0.04) - 0.03, H(f - 0.04) + 0.03, 0x2c2c33, 'b')
    a = math.radians(angle); l = f - h + 0.12; Q = lambda u, s, o=0.0: (u, h + s * math.cos(a) - o * math.sin(a), H(h) + 0.03 + s * math.sin(a) + o * math.cos(a)); up = (0, -math.sin(a), math.cos(a)); hold(0.2)
    R = [(-w - 0.04, 0), (w + 0.04, 0), (w + 0.02, l * 0.75), (w - 0.1, l), (-w + 0.1, l), (-w - 0.02, l * 0.75)]
    G.face('paint', [Q(u, s, 0.02) for u, s in R], col, up); G.face('paint', [Q(u, s) for u, s in R], dim(col, 0.5), tuple(-e for e in up)); [G.bar('paint', Q(u0, s0, -0.012), Q(u1, s1, -0.012), 0.05, 0.02, dim(col, 0.38), skip='az') for u0, s0, u1, s1 in ((-w + 0.08, 0.06, 0.0, l - 0.1), (w - 0.08, 0.06, 0.0, l - 0.1), (-w + 0.1, l - 0.08, w - 0.1, l - 0.08))]
    for p, q in zip(R, R[1:] + R[:1]): G.face('paint', [Q(*p), Q(*q), Q(*q, 0.02), Q(*p, 0.02)], dim(col, 0.8), (0, 0, 1))
    G.bar('metal', (w - 0.12, f - 0.1, H(f - 0.1)), Q(w - 0.16, l * 0.8), 0.014, 0.014, STEEL); hold(1.0)
    if lamp:                                                     # (a work lamp hung under it, and its light on the engine)
        s = Q(0.1, l * 0.62, -0.05); hold(0.1); G.tube('lamp', [(s[0] - 0.18, s[1], s[2]), (s[0] + 0.18, s[1], s[2])], 0.022, 0xfff4da, 5); hold(1.0); L.pool3(T, 0, c, H(c) + 0.14, 0.75, 0.55, 0xffe0a0, 0.5)


# ================================================================ the lean-to: four bays on the east hall's wall, their floor a hand over the lane
U0, U1, D, Y, HF, HB = -30.4, -12.0, 6.4, -13.55, 3.95, 4.45; BW = (U1 - U0) / 4; DW, DH = 3.5, 3.15; Z0 = 0.08
L.S.clear(at(U0 - 2, -1), at(U1 + 3, -1), at(U1 + 3, 14), at(U0 - 2, 14))
BAY = [(-14.3, 0xb9f4ea, 0x2b7480), (-18.9, 0xfff0c4, 0xa8693c), (-23.5, 0xffca82, 0x8f4636), (-28.1, 0xecc0ff, 0x4c2f80)]          # (its middle, the light near its tubes, the light in its corners)
roof = lambda v: Y + HB + (HF - HB) * v / D
low = min(gy(u, v) for u in (U0, -21, U1) for v in (0.2, D)) - 0.4
hold(0.8); F.box('concrete', U0, U1, Z0, D, low, Y, 0x8f8a88, 'bt'); L.S.slab([at(*p) for p in ((U0, Z0), (U1, Z0), (U1, D), (U0, D))], Y)
F.box('concrete', U0 + 0.3, U1 - 0.3, D, D + 0.45, low, Y, 0x837e80, 'bn')
for i in range(12): a, b = (U0 + 0.3 + (U1 - U0 - 0.6) * q / 12 for q in (i, i + 1)); F.face('concrete', [(a, D + 0.45, Y), (b, D + 0.45, Y), (b, D + 1.15, min(Y, over(F, b, D + 1.15, 0.005))), (a, D + 1.15, min(Y, over(F, a, D + 1.15, 0.005)))], dim(0x7a7578, 0.95 + 0.1 * noise(i, 3)), (0, 0, 1))
for i, (c, hi, lo) in enumerate(BAY):
    a, b = c - BW / 2 + 0.07, c + BW / 2 - 0.07; top = lambda v: roof(v) - 0.24
    def glow(u, v, y, c=c, hi=hi, lo=lo):                        # (two tubes along the ceiling: bright by them, going down and away into the bay's own colour)
        d = min(math.dist((u, v, y), (c + s * 1.25, min(5.4, max(1.0, v)), Y + 3.7)) for s in (-1, 1)); t = min(1, max(0, (d - 0.3) / 3.6)) ** 0.75; return mixed(hi, lo, t)
    hold(0.12); sheet(F, 'lamp', (a, Z0 + 0.12, Y), (b, Z0 + 0.12, Y), (b, Z0 + 0.12, top(0)), (a, Z0 + 0.12, top(0)), 5, 4, glow, (0, 1, 0), True)
    for u, o in ((a, 1), (b, -1)): sheet(F, 'lamp', (u, Z0 + 0.12, Y), (u, D - 0.14, Y), (u, D - 0.14, top(D)), (u, Z0 + 0.12, top(0)), 4, 4, glow, (o, 0, 0), True)
    sheet(F, 'lamp', (a, Z0, top(0)), (b, Z0, top(0)), (b, D, top(D)), (a, D, top(D)), 4, 3, lambda u, v, y, g=glow: mixed(g(u, v, y), 0x2a2434, 0.25), (0, 0, -1), True)
    sheet(F, 'lamp', (a, Z0, Y + 0.004), (b, Z0, Y + 0.004), (b, D, Y + 0.004), (a, D, Y + 0.004), 5, 5, lambda u, v, y, g=glow, i=i: mixed(mixed(g(u, v, Y + 1.0), 0x3a3540, 0.52), 0x17161c, 0.3 * noise(u * 1.7 + i, v * 1.3)), (0, 0, 1), True)
    hold(0.1); [k.box('lamp', c + s * 1.25 - 0.05, c + s * 1.25 + 0.05, 1.0, 5.4, top(3) - 0.12, top(3) - 0.06, mixed(hi, 0xffffff, 0.75), 't', True) for s in (-1, 1)]; hold(0.6)
    k.box('paint', a, b, Z0 + 0.12, Z0 + 0.135, Y, Y + 1.05, mixed(lo, 0x1c1a26, 0.45), 'bn'); [k.box('paint', *sorted((u, u + o * 0.015)), Z0 + 0.2, D - 0.14, Y, Y + 1.05, mixed(lo, 0x1c1a26, 0.45), 'bns') for u, o in ((a, 1), (b, -1))]
    lay(c - DW / 2, c + DW / 2, mixed(hi, lo, 0.25), 0.3)
# its own walls: dark sheet, the piers between the doors, a head over them with the shutters' boxes, a flat roof with two skylights
hold(0.62); F.box('panels', U0 - 0.14, U0, Z0, D, low, Y + HF, INK, 'be'); F.box('panels', U1, U1 + 0.14, Z0, D, low, Y + HF, INK, 'bw')
for u, o in ((U0 - 0.14, -1), (U1 + 0.14, 1)): F.face('panels', [(u, Z0, Y + HF), (u, D, Y + HF), (u, Z0, Y + HB)], INK, (o, 0, 0))
E = [U0 - 0.14, *[e for c, *_ in reversed(BAY) for e in (c - DW / 2, c + DW / 2)], U1 + 0.14]
for a, b in zip(E[::2], E[1::2]):
    F.box('panels', a, b, D - 0.14, D, low, Y + HF, PLUM, 'b'); L.S.wall(at(a, D), at(b, D), top=Y + HF, both=True)
F.box('panels', U0 - 0.14, U1 + 0.14, D - 0.14, D, Y + DH, Y + HF, PLUM, 'we'); F.box('metal', U0 - 0.26, U1 + 0.26, D - 0.2, D + 0.16, Y + HF, Y + HF + 0.16, NIGHT, '')
F.face('concrete', [(U0 - 0.2, Z0, Y + HB + 0.02), (U1 + 0.2, Z0, Y + HB + 0.02), (U1 + 0.2, D, Y + HF + 0.03), (U0 - 0.2, D, Y + HF + 0.03)], 0x5c5a66, (0, 0, 1)); L.S.wall(at(U0 - 0.1, D), at(U0 - 0.1, 0), top=Y + HF, both=True); L.S.wall(at(U1 + 0.1, 0), at(U1 + 0.1, D), top=Y + HF, both=True)
for i, (c, hi, lo) in enumerate(BAY):
    hold(0.6); [F.box('metal', *sorted((c + s * DW / 2, c + s * (DW / 2 + 0.1))), D, D + 0.05, Y, Y + DH + 0.1, 0xd9a24a, 'bn') for s in (-1, 1)]
    F.box('metal', c - DW / 2, c + DW / 2, D - 0.62, D - 0.16, Y + DH - 0.08, Y + DH + 0.34, 0xb9b3c4, ''); [k.box('metal', c - DW / 2, c + DW / 2, D - 0.13, D - 0.1, Y + DH - 0.1 - j * 0.09, Y + DH - 0.03 - j * 0.09, dim(0xcfc9d6, 1 - 0.06 * (j % 2)), '') for j in range(3)]
    if i in (1, 3): hold(0.15); F.box('lamp', c - 0.8, c + 0.8, 2.2, 3.6, roof(2.2) + 0.03, roof(2.2) + 0.16, mixed(hi, lo, 0.2), 'b', True); hold(0.6); [k.bar('metal', (c + e, 2.18, roof(2.2) + 0.18), (c + e, 3.62, roof(3.6) + 0.2), 0.05, 0.05, 0xd9d5cb) for e in (-0.8, 0, 0.8)]
hold(1.0); F.lathe('metal', -26.2, 1.4, [(0.17, roof(1.4)), (0.17, roof(1.4) + 1.1), (0.3, roof(1.4) + 1.15), (0.3, roof(1.4) + 1.3), (0.05, roof(1.4) + 1.5)], 0xb9bdc3, 9)

# ---- the words over the bays, a tube along the head
for (c, *_), w, col in zip(BAY, ('PESU', 'NOSTURI', 'REMPPA', 'DYNO'), (CYAN, AMBER, 0xff8a6a, 0xc79aff)): L.neon(F, c, D + 0.01, Y + DH + 0.24, w, 0.36, col, halo=0.2)
L.tube(F, [(U0 - 0.1, D + 0.2, Y + HF + 0.08), (U1 + 0.2, D + 0.2, Y + HF + 0.08), (U1 + 0.2, Z0 + 0.1, Y + HF + 0.08)], PINK, 0.022)

# (from here on what stands in the lean-to stands on its floor)
G0 = M.ground
def ground(x, z): p, q = x - F.o[0] - L.o[0], z - F.o[1] - L.o[1]; return Y if U0 < p * F.c + q * F.s < U1 and Z0 < q * F.c - p * F.s < D else G0(x, z)
M.ground = ground
def inside(u, v, deg, what, up=0.0): x, z = at(u, v); L.car(x, z, DEG + deg, what, lift=round(Y + up - G0(x, z), 2))


for i, (c, *_) in enumerate(BAY): u = c - DW / 2 - 0.55; hold(0.2); F.box('metal', u - 0.25, u + 0.25, D, D + 0.06, Y + 1.75, Y + 2.4, NIGHT, 'n'); L.word(k, u, D + 0.07, Y + 1.88, str(i + 1), 0.4, STRAW, 'lamp', lit=True, keep=0.2)
hold(0.5); u = -16.6; k.lathe('paint', u + 0.32, D + 0.12, [(0.0, Y + 0.5), (0.085, Y + 0.52), (0.085, Y + 0.95), (0.03, Y + 1.03), (0.03, Y + 1.1)], 0xd8473f, 9); k.tube('paint', [(u + 0.32, D + 0.14, Y + 1.06), (u + 0.22, D + 0.2, Y + 0.95), (u + 0.2, D + 0.2, Y + 0.62)], 0.012, DARK, 4); hold(1.0)

# ---- bay 1: a yellow one under foam, the water on its way to the drain in the lane
c = BAY[0][0]; V = 3.75; inside(c, V, 0, 'civic #f2b90f')
SHELL = [(-2.0, .55), (-1.7, .7), (-1.3, .78), (-0.9, .85), (-0.5, 1.0), (-0.1, 1.18), (0.3, 1.26), (0.9, 1.26), (1.3, 1.2), (1.5, 1.05), (1.9, .55)]          # (its own outline along the middle)
def shell(u, v): z = V - v; h = next((p + (q - p) * (z - a) / (b - a) for (a, p), (b, q) in zip(SHELL, SHELL[1:]) if a <= z <= b), 0.5); return Y + h - 0.1 * abs(u - c) ** 2 - 0.03
r = L.r; foam(F, c - 0.66, c + 0.66, V - 1.36, V + 1.84, 0.12, shell, lambda u, v: 0.075 * (1.25 * noise(round((u + 3) * 5), round(v * 4)) + 0.45 * math.sin(u * 7 + v * 5) + (0.35 if V - v < -0.95 or V - v > 0.05 else -0.45)) - 0.14 * max(0.0, abs(u - c) - 0.5) - 0.012)
foam(F, c - 1.95, c + 1.75, 1.3, 6.3, 0.15, lambda u, v: Y, blobs([(c + s * r.uniform(0.95, 1.35), r.uniform(1.8, 5.9), r.uniform(0.4, 0.75), r.uniform(0.7, 1.7)) for s in (-1, 1) for _ in range(7)] + [(c + r.uniform(-1.0, 1.0), 5.95, r.uniform(0.4, 0.6), 1.0) for _ in range(4)]))
foam(F, c - 1.6, c + 2.2, 6.5, 8.4, 0.15, lambda u, v: floor(u, v, 0.0), blobs([(c + 0.3 + r.gauss(0, 0.7), 6.75 + q * 0.13, r.uniform(0.25, 0.5) * (1 - q * 0.03), 0.75) for q in range(11)]))
water(F, [(c - 1.5, 5.9), (c + 1.6, 5.8), (c + 1.7, 6.35), (c - 1.6, 6.35)], Y + 0.012, 0x6f97a4, 2)
hold(0.5); x = c + BW / 2 - 0.12          # (its hose on a reel, the lance, the pump, two buckets)
F.tube('metal', [(x - 0.1, 5.1 + 0.34 * math.cos(2 * math.pi * i / 12), Y + 1.7 + 0.34 * math.sin(2 * math.pi * i / 12)) for i in range(13)], 0.09, 0x2f6f9a, 6); k.box('metal', x - 0.2, x, 5.0, 5.2, Y + 1.5, Y + 1.9, 0xc8453e, '')
k.tube('paint', [(x - 0.12, 5.1, Y + 1.36), (x - 0.2, 5.3, Y + 0.5), (x - 0.4, 5.5, Y + 0.04), (x - 0.8, 5.9, Y + 0.03), (x - 0.35, 6.1, Y + 0.03), (x - 0.14, 5.75, Y + 0.5), (x - 0.08, 5.7, Y + 1.25)], 0.018, 0x26262c, 5); k.bar('metal', (x - 0.07, 5.7, Y + 0.95), (x - 0.12, 5.82, Y + 1.95), 0.03, 0.03, 0xd9dce0)
F.box('paint', x - 0.5, x - 0.02, 0.4, 1.0, Y + 0.1, Y + 0.95, 0xe0b23a, ''); k.box('metal', x - 0.42, x - 0.1, 1.0, 1.02, Y + 0.6, Y + 0.85, DARK, 'n'); hold(1.0)
hold(0.4); w = Z0 + 0.13; k.box('metal', c - 1.7, c + 0.7, w, w + 0.24, Y + 1.72, Y + 1.75, 0xdfe3e8, ''); [k.lathe('paint', c - 1.55 + i * 0.3, w + 0.12, [(0.07, Y + 1.75), (0.07, Y + 1.97), (0.025, Y + 2.03), (0.025, Y + 2.09)], (0xe58fae, 0xf0c23e, 0x5f9fc0, 0xf4efe6, 0x6fae7a)[i % 5], 7) for i in range(8)]; hold(1.0)
for i, (u, q) in enumerate(((-1.75, 0xd9584f), (-1.5, 0x5f9fc0))): k.lathe('paint', c + u, 5.75 + 0.2 * i, [(0.13, Y), (0.16, Y + 0.3), (0.13, Y + 0.3)], q, 9, cap=False); k.lathe('paint', c + u, 5.75 + 0.2 * i, [(0.14, Y + 0.2), (0.14, Y + 0.24)], 0xf4fbfb, 9)

# ---- bay 2: one up on the lift, the drain for its oil under it, a lamp on the floor
c = BAY[1][0]; L.lift(F, c, 3.35, Y, 1.62, col=0x3f7f9a, tall=2.95); inside(c, 3.4, 0, 'golf2 #0f4d38', 1.5)
k.lathe('paint', c + 0.25, 4.1, [(0.2, Y), (0.2, Y + 0.5), (0.05, Y + 0.52), (0.04, Y + 1.0), (0.3, Y + 1.12), (0.27, Y + 1.12), (0.05, Y + 1.03)], 0x5a86a8, 10); L.cabinet(F, c - 1.5, 0.55, Y, 0xc8453e); L.cabinet(F, c - 0.7, 0.55, Y, 0x33343b, h=1.05); hold(0.6); k.box('metal', c + 0.0, c + 2.0, 0.2, 0.75, Y + 0.86, Y + 0.92, 0x8a7360, '')
[k.box('metal', c + e, c + e + 0.05, 0.25, 0.7, Y, Y + 0.86, 0x55565e, 'bt') for e in (0.05, 1.9)]; hold(1.0); L.shelf(F, c + 1.0, 0.34, Y + 1.25, 1.9, 1.7, 'boxes')
hold(0.15); k.box('lamp', c - 0.95, c - 0.55, 4.6, 4.66, Y + 0.12, Y + 0.34, 0xfff2cc, '', True); hold(1.0); k.bar('metal', (c - 0.9, 4.55, Y), (c - 0.9, 4.63, Y + 0.4), 0.03, 0.03, DARK); L.pool3(F, c, 4.0, Y + 0.02, 1.3, 1.5, 0xffe2a0, 0.4)
for i, u in enumerate((-1.95, -1.62)): L.wheel(k, c + u, 6.05 + 0.12 * i, Y + 0.3, 0.29, 0.19, 0xd9dce0, 5)

# ---- bay 3: low on two long ramps, its bonnet up over a lamp, an engine waiting on its stand
c = BAY[2][0]; x, z = at(c, 3.55); inside(c, 3.55, 0, 'e36 #5a2f94', 0.21); hold(0.5)
for s in (-1, 1):
    F.box('paint', c + s * 0.74 - 0.19, c + s * 0.74 + 0.19, 1.3, 5.3, Y, Y + 0.2, 0x2b2b33, 'b'); [k.box('paint', c + s * 0.74 + e - 0.012, c + s * 0.74 + e + 0.012, 1.3, 5.3, Y + 0.2, Y + 0.206, 0xf0c23e, 'b') for e in (-0.17, 0.17)]
    F.face('paint', [(c + s * 0.74 - 0.19, 5.3, Y + 0.2), (c + s * 0.74 + 0.19, 5.3, Y + 0.2), (c + s * 0.74 + 0.19, 6.15, Y + 0.01), (c + s * 0.74 - 0.19, 6.15, Y + 0.01)], 0xf0c23e, (0, 0.2, 1))
hold(1.0); bonnet(x, z, DEG, 'e36', 0x5a2f94, 0.21); L.engine(*at(c - 1.55, 1.35), DEG + 20, 0x9aa1a8); L.shelf(F, c + 1.2, 0.36, Y, 1.7, 2.1, 'boxes'); L.cabinet(F, c + 1.75, 4.9, Y, 0x3f7f9a)
w = Z0 + 0.13; hold(0.5); k.box('wood', c - 1.95, c + 0.2, w, w + 0.02, Y + 1.5, Y + 2.7, 0xc9a27a, 'n')
for i in range(11): e = c - 1.82 + i * 0.185; h = 0.2 + 0.3 * noise(i, 5); k.bar('metal', (e, w + 0.035, Y + 2.58), (e, w + 0.035, Y + 2.58 - h), 0.03, 0.02, (0xe4e6ea, 0xc05a4c, 0x3f7f9a)[i % 3], skip='az'); k.lathe('metal', e, w + 0.035, [(0.03, Y + 2.58 - h), (0.03, Y + 2.6 - h)], 0xe4e6ea, 5)
for i in range(6): e = c - 1.7 + i * 0.32; k.face('metal', [(e + 0.1 * math.cos(2 * math.pi * j / 10), w + 0.03, Y + 1.76 + 0.1 * math.sin(2 * math.pi * j / 10)) for j in range(10)], (0x33343b, 0xe7c25a, 0x9aa1a8)[i % 3], (0, 1, 0))
u, y = c + 1.25, Y + 3.0; k.face('metal', [(u + 0.31 * math.cos(2 * math.pi * j / 18), w + 0.03, y + 0.31 * math.sin(2 * math.pi * j / 18)) for j in range(18)], DARK, (0, 1, 0)); hold(0.1); k.face('lamp', [(u + 0.27 * math.cos(2 * math.pi * j / 18), w + 0.035, y + 0.27 * math.sin(2 * math.pi * j / 18)) for j in range(18)], 0xfff6df, (0, 1, 0), True); hold(0.5)
[k.bar('paint', (u, w + 0.045, y), (u + a * math.sin(t), w + 0.045, y + a * math.cos(t)), 0.02, 0.006, 0x23222b, skip='az') for a, t in ((0.22, math.radians(60)), (0.15, math.radians(95)))]          # (ten past three)
k.box('paint', c - 1.95, c - 1.45, 4.3, 5.4, Y + 0.09, Y + 0.14, 0xc8453e, ''); [k.lathe('metal', c + u, v, [(0.05, Y), (0.05, Y + 0.08)], DARK, 6) for u in (-1.88, -1.52) for v in (4.4, 5.3)]; k.box('paint', c - 1.88, c - 1.52, 4.32, 4.55, Y + 0.14, Y + 0.2, DARK, 'b'); hold(1.0)          # (the board one lies on under a car)

# ---- bay 4: the rolling road, its fan in the doorway, the curve on the wall behind
c = BAY[3][0]; B = L.T(*at(c, 3.42), DEG + 180); L.dyno(B, 0, 0, Y, screen=False); inside(c, 3.42, 180, 's14 ~2b4f8a', 0.12); q = Z0 + 0.16; y0, y1 = Y + 1.72, Y + 3.08
F.box('metal', c - 1.62, c + 1.62, q, q + 0.08, y0 - 0.06, y1 + 0.06, 0x15161c, 'n'); hold(0.1); F.face('lamp', [(c - 1.56, q + 0.084, y0), (c + 1.56, q + 0.084, y0), (c + 1.56, q + 0.084, y1), (c - 1.56, q + 0.084, y1)], 0x101a2a, (0, 1, 0), True)
[k.box('lamp', c - 1.46, c + 1.46, q + 0.085, q + 0.088, y0 + 0.14 + i * 0.27, y0 + 0.146 + i * 0.27, 0x2b4a66, 'n', True) for i in range(5)]
for col, h, a in ((LIME, 1.08, 0.62), (PINK, 0.78, 0.82)): k.tube('lamp', [(c - 1.42 + 2.75 * i / 16, q + 0.1, y0 + 0.12 + h * math.sin(min(1.0, i / 16 + 0.06) * math.pi * a) ** 1.5) for i in range(17)], 0.02, col, 4)
hold(1.0); L.word(k, c - 1.0, q + 0.1, y1 - 0.42, '312', 0.3, WHITE, 'lamp', lit=True, keep=0.15); L.word(k, c - 0.42, q + 0.1, y1 - 0.42, 'KW', 0.15, LIME, 'lamp', lit=True, keep=0.15)

# ================================================================ its two ends: the hour and a moon to the yard, a wall of wheels to the dark side
T = L.T(*at(U1 + 0.14, D / 2), DEG - 90); f = T.small(); a = D / 2 - 0.12; hold(0.5)
sheet(T, 'paint', (-a, 0.03, Y + 0.35), (a, 0.03, Y + 0.35), (a, 0.03, Y + HF - 0.25), (-a, 0.03, Y + HF - 0.25), 6, 4, lambda u, v, y: mixed(0x8a4a7c, 0x1f1d3a, min(1, max(0, (y - Y - 0.3) / 3.0)) ** 0.7), (0, 1, 0)); hold(1.0)
disc = lambda u, y, r: Polygon([(u + r * math.cos(2 * math.pi * i / 40), y + r * math.sin(2 * math.pi * i / 40)) for i in range(40)]); moon = disc(0, 0, 0.78).difference(disc(0.36, 0.2, 0.7))
def crescent(T, u, v, y, s, col=STRAW):
    hold(0.1)
    for t in cut(moon).geoms: T.face('lamp', [(u + p[0] * s, v, y + p[1] * s) for p in list(t.exterior.coords)[:3]], col, (0, 1, 0), True)
    hold(1.0); L.tube(T, [(u + p[0] * s, v + 0.04, y + p[1] * s) for p in moon.simplify(0.02).exterior.coords], AMBER, 0.02); L.halo(T, u - 0.2 * s, v - 0.01, y, 1.7 * s, 1.7 * s, AMBER, 0.12)
crescent(T, -1.85, 0.06, Y + 2.3, 1.12); L.word(T, 1.05, 0.06, Y + 1.42, '24 H', 1.55, 0xe04f9a, 'lamp', 'slim', True, 0.1); L.neon(T, 1.05, 0.05, Y + 1.42, '24 H', 1.55, 0xffb3dc, r=0.026, halo=0.13); hold(0.1)
for u, y, s in ((-2.7, 3.2, 0.09), (-0.5, 3.35, 0.06), (2.7, 1.2, 0.05), (-2.55, 1.25, 0.06), (0.3, 1.1, 0.045), (1.9, 3.38, 0.05), (-0.75, 2.5, 0.05)):          # (stars)
    for p, q in ((1, 0), (0, 1), (-1, 0), (0, -1)): f.face('lamp', [(u + s * p, 0.045, Y + y + s * q), (u + 0.22 * s * q, 0.045, Y + y - 0.22 * s * p), (u - 0.22 * s * q, 0.045, Y + y + 0.22 * s * p)], 0xfff4d8, (0, 1, 0), True)
hold(1.0); T = L.T(*at(U0 - 0.14, D / 2), DEG + 90); f = T.small(); y = gy(U0 - 0.8, 2.0); L.rimwall(T, 1.35, 0.0, Y + 1.25, 4, 2, r=0.31); L.tyrer(T, -1.55, 0.62, y); L.neon(T, 0, 0.01, Y + 2.72, 'KUMIPISTE', 0.42, LIME, halo=0.12, solid=0x2c4028)
hold(0.6); T.box('metal', -a, a, 0.0, 1.5, Y + 3.42, Y + 3.5, INK, ''); [T.bar('metal', (e, 0.0, Y + 2.75), (e, 1.4, Y + 3.42), 0.05, 0.05, 0x9aa1ac, skip='az') for e in (-a + 0.1, a - 0.1)]; hold(0.1); f.box('lamp', -1.9, 1.9, 0.9, 0.98, Y + 3.36, Y + 3.42, 0xf2f7ff, 't', True); hold(1.0); L.pool(*at(U0 - 1.6, 3.2), 3.4, COOL, 0.26)

# ================================================================ the lane: a drain, wet tracks, oil, bulbs strung over it
hold(0.7); n = 12
for i in range(n):
    a, b = U0 + (U1 - U0) * i / n, U0 + (U1 - U0) * (i + 1) / n; ya, yb = over(F, a, 7.84, 0.034), over(F, b, 7.84, 0.034); F.face('metal', [(a, 7.7, ya), (b, 7.7, yb), (b, 7.98, yb), (a, 7.98, ya)], 0x5d5f68, (0, 0, 1))
    for v, o in ((7.7, -1), (7.98, 1)): F.face('metal', [(a, v, ya), (b, v, yb), (b, v + o * 0.12, yb - 0.05), (a, v + o * 0.12, ya - 0.05)], 0x5d5f68, (0, o * 0.4, 1))
    for e in (0.12, 0.38, 0.64, 0.9, 1.16, 1.42): t = e / (b - a); y = ya + (yb - ya) * t + 0.004; k.face('paint', [(a + e, 7.73, y), (a + e + 0.05, 7.73, y), (a + e + 0.05, 7.95, y), (a + e, 7.95, y)], 0x1c1c22, (0, 0, 1))
hold(1.0); water(F, [(-15.6, 6.7), (-13.2, 6.5), (-12.6, 7.3), (-13.5, 8.6), (-15.0, 9.4), (-16.4, 8.6), (-16.2, 7.3)], None, 0x47566e, 4); water(F, [(-20.4, 8.3), (-18.0, 8.1), (-17.3, 8.9), (-19.0, 9.6), (-20.8, 9.2)], None, 0x4a4f6a, 6)
for u, v, q in ((-19.6, 7.0, 0.5), (-23.3, 7.2, 0.7), (-24.4, 9.3, 0.45), (-36, 3, 0.6), (-45.2, 2.6, 0.5), (-28.3, 8.7, 0.55), (-6, 6.2, 0.7), (-40.3, 8.6, 0.5)): oil(u, v, q)
for a, b, e in (((-28.9, 7.2), (-46, 7.4), 0.9), ((-23.5, 6.9), (-9, 9.6), -1.0), ((-1.0, 9.0), (-11.5, 8.3), 0.6)): L.burn(at(*a), at(*b), e, dark=0.5)
Z = [(U1 + 0.1, D + 0.12, 4.35), (-17.2, 14.25, 4.4), (-23.0, D + 0.12, 4.35), (-29.0, 14.25, 4.4), (U0 - 0.1, D + 0.12, 4.35)]; L.lights([(*at(u, v), h) for u, v, h in Z], sag=0.6, posts=False, step=0.7, cols=(WARM, WARM, 0xffd0a0))

# ---- shut doors along the hall beyond, a number by each, two with somebody behind them
dh, y = 3.2, -13.62
for i, (a, b, col, lit) in enumerate(((-33.4, -44.6, 0x9d8fb4, ()), (-46.0, -57.2, 0x7fa0a4, (0,)), (-58.6, -69.8, 0xb89aa4, ()), (-71.2, -82.4, 0x9d8fb4, (0,)))):
    L.doors(at(b, 0.0), at(a, 0.0), y, 2, dh, col, 0x51496a, gap=1.5, proud=0.1, lit=lit); hold(0.2)
    for j in (0, 1): u = b + (a - b) * (j + 0.5) / 2; F.box('metal', u - 2.75, u - 2.29, 0.02, 0.12, y + 2.1, y + 2.66, NIGHT, 'n'); L.word(k, u - 2.52, 0.13, y + 2.24, str(12 - 2 * i - (1 - j)), 0.28, STRAW, 'lamp', lit=True, keep=0.2)

hold(0.4); F.box('metal', -55.5, -53.3, 0.02, 0.12, y + dh + 0.62, y + dh + 1.3, NIGHT, 'n'); hold(1.0); L.neon(F, -54.4, 0.12, y + dh + 0.76, 'VAPAA', 0.42, LIME, halo=0.12)

# ---- cars that wait before them, and what lies about between
for u, v, d, w in ((-36.6, 2.75, 3, 'r32 ~3a3e44'), (-39.9, 2.85, 176, 'v940 #14233f'), (-47.6, 2.7, -4, 's2 #c4c8cc'), (-51.0, 2.65, 7, 'golf2 #1b1c20'), (-62.0, 2.75, 181, 'e36 #e9e9e6'), (-66.9, 1.35, 91, 'v940 #5a1418')): L.car(*at(u, v), DEG + d, w)
L.tyres(*at(-33.9, 0.7), 5); L.tyres(*at(-43.4, 0.75), 3); L.rims(*at(-44.0, 1.7), 0, 4, 0xe7c25a); L.jack(*at(-42.2, 4.2), DEG + 60); L.drums(*at(-54.3, 0.7), DEG, 3); L.rims(*at(-49.3, 3.9), 0, 3, 0xe9e9ee, 8); L.tyres(*at(-70.6, 0.8), 4)
L.vending(*at(-57.9, 0.62), DEG, 0x6f5fa8, CYAN); L.rubbish(*at(-59.0, 0.6)); L.vending(*at(-56.8, 0.62), DEG, 0xe9e6ef, PINK, 'KAHVIA')

# ================================================================ over the lane: the bank held by a painted wall, two chairs under a lamp and its moths
hold(0.75); A, B, C = (-31.5, 11.9), (-43.4, 11.6), (-57.0, 11.5); W1 = G0(*at(-43, 12.3)) + 1.15
for a, b in ((A, B), (B, C)): l = math.dist(a, b); T = L.T(*at(*b), DEG + math.degrees(math.atan2(a[1] - b[1], a[0] - b[0]))); T.box('concrete', 0, l, -0.16, 0.16, min(gy(*a), gy(*b)) - 0.6, W1, 0xb5b0a7, 'b'); T.box('concrete', -0.03, l + 0.03, -0.22, 0.22, W1, W1 + 0.09, 0xc9c3b8, ''); L.S.wall(at(*a), at(*b), top=W1, both=True)
hold(1.0); L.mural(at(-31.7, 11.72), at(-43.3, 11.43), W1 - gy(-34, 11.6) - 0.12, 'yotalli', y=gy(-34, 11.6), proud=0.02, low=0.05)
L.S.clear(*[at(u, v) for u, v in ((-31, 8), (-31, 14), (-58, 14), (-58, 8))])
def nightdrive():
    """The far half of the wall, painted by a slower hand: a low coupe going home under the moon, its lamps drawn out behind it."""
    l = math.dist(B, C); T = L.T(*at(*B), DEG + math.degrees(math.atan2(C[1] - B[1], C[0] - B[0]))); f = T.small(); y = max(gy(*B), gy(-50, 11.5), gy(*C)) - 0.05; H = W1 - y - 0.06; hold(0.6); o = [0.175]
    n = 8
    for i in range(n):
        for a, b, p, q in ((0.0, 0.45, 0xf0a08c, 0xb9659a), (0.45, 1.0, 0xb9659a, 0x3a3566)): f.face('paint', [(l * (i + s) / n, o[0], y + H * (a + (b - a) * t)) for s, t in ((0, 0), (1, 0), (1, 1), (0, 1))], loc(T, lambda u, v, e, a=a, b=b, p=p, q=q: mixed(p, q, min(1, max(0, ((e - y) / H - a) / (b - a))))), (0, 1, 0))
    def put(P, col, lift=1):
        o[0] += 0.004
        for t in cut(Polygon(P).buffer(0)).geoms if Polygon(P).buffer(0).geom_type == 'Polygon' else (): f.face('paint', [(p[0], o[0], y + p[1]) for p in list(t.exterior.coords)[:3]], col, (0, 1, 0))
    put([(9.9 + 0.52 * math.cos(2 * math.pi * i / 22), H - 0.6 + 0.52 * math.sin(2 * math.pi * i / 22)) for i in range(22)], 0xffe9b8); x = 0.0; P = [(0.0, 0.0)]
    while x < l - 0.6: w = 0.35 + 0.4 * noise(x, 4); h = 0.28 + 0.36 * noise(x, 9); P += [(x + 0.02, 0.2), (x + w / 2, h + 0.1), (x + w, 0.2)]; x += w          # (spruces along the horizon)
    put(P + [(l, 0.2), (l, 0.0)], 0x2c2a4c); put([(0, 0), (l, 0), (l, 0.14), (0, 0.14)], 0x1d1b30)
    for e, w, c in ((0.62, 0.035, 0xff6a5a), (0.55, 0.05, 0xffb0a0), (0.47, 0.03, 0xe8486a), (0.35, 0.02, 0xffd9a0)): put([(0.2 + e, e), (5.5, e - w), (5.5, e + w * 0.4)], c)
    car = [(5.4, 0.3), (5.38, 0.62), (5.3, 0.86), (5.32, 0.98), (5.72, 0.98), (5.76, 0.8), (6.2, 0.86), (6.75, 1.14), (7.5, 1.17), (8.2, 0.84), (9.15, 0.72), (9.45, 0.52), (9.5, 0.26), (9.1, 0.24), (8.95, 0.46), (8.55, 0.5), (8.25, 0.24), (6.75, 0.24), (6.55, 0.48), (6.1, 0.48), (5.85, 0.26)]; put(car, 0x191726)
    put([(6.35, 0.86), (6.82, 1.08), (7.3, 1.1), (7.32, 0.84)], 0x7a5f9c); put([(7.42, 0.84), (7.42, 1.1), (7.52, 1.1), (7.98, 0.84)], 0x7a5f9c); put([(5.4, 0.66), (8.3, 0.72), (9.3, 0.62), (9.3, 0.58), (8.3, 0.67), (5.4, 0.6)], 0xff8fc0); put([(9.4, 0.5), (9.44, 0.6), (13.2, 0.95), (13.2, 0.2)], 0xf8d8a8)
    for u in (6.3, 8.75): put([(u + 0.29 * math.cos(2 * math.pi * i / 16), 0.29 + 0.29 * math.sin(2 * math.pi * i / 16)) for i in range(16)], 0x100f18); put([(u + 0.17 * math.cos(2 * math.pi * i / 10), 0.29 + 0.17 * math.sin(2 * math.pi * i / 10)) for i in range(10)], 0xe7c25a)
    hold(1.0)
nightdrive()
def moths(T, u, v, y, n=9, r=0.45):
    G = T.small(); hold(0.1)
    for i in range(n): t = 2.4 * i; e = r * (0.4 + 0.6 * noise(i, u)); p = (u + e * math.cos(t), v + e * math.sin(t), y + 0.5 * (noise(i, v) - 0.6)); s = 0.022; [G.face('lamp', [p, (p[0] + s * a, p[1], p[2] + s * 1.3), (p[0] + s * a, p[1] + s, p[2] - s * 0.4)], 0xfff0cc, (0, 1, 0), True) for a in (-1, 1)]
    hold(1.0)
def lamp(T, u, v, h, reach=1.0, col=WARM, k=0.34, r=3.0):
    """A bent street lamp of a yard: a post, an arm along +v, a tin hat with its bulb, moths round it."""
    y = L.gy(T, u, v); G = T.small(); hold(0.6); T.tube('metal', [(u, v, y - 0.3), (u, v, y + h - 0.35), (u, v + 0.18, y + h - 0.08), (u, v + reach, y + h)], 0.045, 0x4a4b55, 7); G.lathe('metal', u, v + reach, [(0.27, y + h - 0.2), (0.12, y + h - 0.06), (0.04, y + h + 0.02)], 0x3f7f7a, 10); hold(0.1)
    G.lathe('lamp', u, v + reach, [(0.0, y + h - 0.27), (0.08, y + h - 0.23), (0.08, y + h - 0.15)], mixed(col, 0xffffff, 0.4), 8, cap=False); hold(1.0); L.post(T, u, v, 0.1, h); L.pool(*L.xz(T, u, v + reach), r, col, k); moths(T, u, v + reach, y + h - 0.35)
lamp(L.T(*at(-38.4, 11.55), DEG + 180), 0, 0, 3.6, 1.2)
L.pallets(*at(-37.1, 11.1), DEG + 180, 3, 2.2, 0.8, cushion=0x8d6fb8); L.reel(*at(-39.1, 10.95), 0.42, 0.55); L.chair(*at(-40.4, 11.0), DEG + 205, 0xd97a5c); L.chair(*at(-41.5, 10.5), DEG + 250, 0x5f9ea8); x, z = at(-39.1, 10.95); L.boombox(x, z, DEG + 200, M.ground(x, z) + 0.57, 0xc9a86a); L.cooler(*at(-35.4, 11.1), DEG + 170, 0x5f9fc0)
L.tyres(*at(-34.2, 11.2), 4); L.tyres(*at(-33.5, 10.9), 2); L.barrel(*at(-43.6, 10.75)); L.mural(at(-8.5, 14.5), at(-30.0, 14.5), 3.4, 'tolkki', y=-12.3, proud=0.12)

# ================================================================ the lane's mouth: the blade with its letters one under another and the moon on top, the board of who has which bay
mx, mz = -448.9, -1488.6; T = L.T(mx, mz, -4.0); y = L.gy(T); word = 'YÖTALLI'; p = 0.84; B0 = y + 3.1; B1 = B0 + len(word) * p + 0.35; hold(0.7); T.box('concrete', -0.55, 0.55, -0.5, 0.5, y - 0.5, y + 0.35, 0xaaa69e, 'b'); L.truss(T, (0, 0, y + 0.3), (0, 0, B0 + 0.02), 0.42, 0x9aa1ac, 0.55)
hold(0.55); T.box('metal', -0.56, 0.56, -0.17, 0.17, B0, B1, NIGHT, ''); k2 = T.small(); [k2.box('metal', s * 0.58 - 0.03, s * 0.58 + 0.03, -0.2, 0.2, B0 - 0.03, B1 + 0.03, 0xc79a4a, '') for s in (-1, 1)]; hold(1.0); L.solid(T, -0.55, 0.55, -0.5, 0.5, y + 4)
for s in (0, 180):
    t = L.T(mx, mz, -4.0 + s); L.tube(t, [(-0.5, 0.2, B0 + 0.07), (0.5, 0.2, B0 + 0.07), (0.5, 0.2, B1 - 0.07), (-0.5, 0.2, B1 - 0.07), (-0.5, 0.2, B0 + 0.07)], VIOLET, 0.02)
    for i, q in enumerate(word): L.word(t, 0, 0.185, B1 - 0.2 - (i + 1) * p + 0.12, q, 0.66, 0xe04f9a, 'lamp', 'slim', True, 0.1); L.neon(t, 0, 0.17, B1 - 0.2 - (i + 1) * p + 0.12, q, 0.66, 0xffb3dc, halo=0, r=0.017)
    L.halo(t, 0, 0.19, (B0 + B1) / 2, 1.5, 3.6, PINK, 0.16); crescent(t, 0.05 if s else 0.05, 0.1, B1 + 0.95, 1.05)
T.small().tube('metal', [(-0.2, 0, B1), (-0.5, 0, B1 + 0.4)], 0.04, 0x9aa1ac, 6); T.small().tube('metal', [(0.2, 0, B1), (0.25, 0, B1 + 0.3)], 0.04, 0x9aa1ac, 6); L.pool(mx, mz + 1.5, 4.0, PINK, 0.24)
L.lights([(mx, mz, 5.0), (*at(2.7, 14.35), 5.4)], sag=0.9, posts=False, step=0.7, cols=(WARM, PINK, WARM, CYAN))
L.board(*at(-6.6, 0.12), DEG, [('1', 'VARATTU', RED), ('2', 'VARATTU', RED), ('3', 'VARATTU', RED), ('4', 'VARATTU', RED), ('9', 'VAPAA', LIME)], 2.6, 2.1, 1.5, head='YÖ 22 - 07', neon=STRAW, legs=False)
hold(1.0); L.doors((-446.6, -1492.45), (-436.9, -1495.35), -13.55, 2, 3.2, 0x7fa0a4, 0x51496a, gap=1.4, proud=0.1, lit=(0,))

# ---- the yard: a tow van and a drift car on its trailer, two that wait for their half hour
L.carrier(-441.0, -1479.6, 180, col=0x2f3340); L.car(-441.1, -1479.6, 90, 's14d #f3f1ec', lift=0.55); L.car(-447.6, -1479.6, 91, 'hiace #9a6a3c'); L.S.clear((-452, -1484), (-436, -1484), (-436, -1475), (-452, -1475))
L.car(-465.6, -1489.2, 352, 'civic #22252a'); L.car(-468.7, -1488.0, 10, 's2 #0b4a36'); L.cones([(-450.6, -1489.9), (-447.3, -1489.6)]); L.tyres(-444.9, -1490.6, 4); L.tyres(-444.2, -1490.9, 2)
L.done()
