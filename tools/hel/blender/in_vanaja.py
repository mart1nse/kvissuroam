"""Inside Vanaja Church (about 1500), open to drive through (27 Dec 2026; in_station.py has Martin's words): halls.py and naves.py; its outside is vanaja.py, whose west and south
doorways stand open at the same places.

What is known: one nave without pillars or aisles under brick vaults drawn as stars, walls more than a metre thick, whitewashed; a gallery with the organ in the west, a pulpit in the new
Gothic taste of the 1830s, a floor of boards, benches; before the great east window the carved altar cabinet from Antwerp of the early 1500s, brown and gold, in three
curved fields; an altar picture by R. W. Ekman on the wall. The porch is the old armoury, where weapons were left before one went in.
What is guessed: the vaults' own pattern (three bays of it), the gallery's depth, how many benches there are, the windows' places, the opening between the porch and the nave
(3.6 m for a car).
u: along the nave to the east, v: to the south, 0 0 at (4532.53, 2936.29).
Run: /tmp/bv/bin/python tools/hel/blender/in_vanaja.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from naves import *                                                       # noqa: E402
from hmlart import R as ART                                                 # noqa: E402

LIME, VAULT, RIB, OAK_, PEW, BOARD, GILT, CARVE = 0xe6d2ab, 0xe4d1ac, 0xdcc69d, 0x6b4634, 0x9c7a56, 0xa98a68, 0xb8842c, 0x7a4c2c
RED, SLAB = 0xbf8a6a, 0xb9ad99                                             # (the painted crosses, the floor's slabs)
FL, U0, U1, V, PV, PF = -11.7, -12.35, 12.95, 4.95, 12.8, -12.2                         # (the floor, the nave's inside, the porch's front and its floor there)
SPR, RISE, BAY, PM = FL + 4.1, 5.1, (U1 - U0) / 3, -1.5                                 # (where the vaults spring, how high they go, a bay's length, the porch's middle)
a = math.radians(9.5); O_ = (4532.53, 2936.29)
out = [(-13.7, 6.3), (-5.2, 6.3), (-5.2, PV), (2.2, PV), (2.2, 6.3), (14.3, 6.3), (14.3, -6.3), (-13.7, -6.3)]
begin('vanaja', O_, (O_[0] + math.cos(a), O_[1] + math.sin(a)), out, FL, SPR + RISE, FL + 2.95, 5.0, city='hml')
H.cut.append(([(-13.1, 5.7), (13.7, 5.7), (13.7, -5.7), (-13.1, -5.7)], FL - 0.45))                 # (the knoll it stands on ends at its walls)
k = kit('in'); W0 = Line((-13.7, 6.3), (-13.7, -6.3), (-1, 0))
west = door('the west door', (-13.7, 0), 3.0, 2.4, FL + 3.2); south = door('the porch door', (PM, PV), 3.0, 2.4, PF + 3.2, g=-12.36); south['floor'] = PF
gate(west, arch(west['s'], 3.0, FL, FL + 2.25, 1.0), OAK_, 1.35, LIME, leaves='flat'); gate(south, arch(south['s'], 3.0, PF, PF + 2.2, 1.15, pointed=True), OAK_, 1.0, LIME, leaves='flat')

# ---------------------------------------------------------------- the floors: boards along the nave, stone slabs in the porch, sloping down to its door
board_ = lambda i, j: (BOARD, dim(BOARD, 1.05), dim(BOARD, 0.95))[(i * 5 + j * 3) % 3]; slope_ = lambda u, v: FL + (PF - FL) * min(1, max(0, (v - 6.6) / (PV - 0.6 - 6.6)))
hall(unary_union([box(U0, -V, U1, V), box(-13.7, -1.5, U0 + 0.01, 1.5), box(PM - 1.8, V - 0.01, PM + 1.8, 6.6)]), part='lit slabs', col=lambda i, j: (SLAB, dim(SLAB, 1.04), dim(SLAB, 0.96))[(i * 5 + j * 3) % 3], ceil=None, size=1.2, cy=SPR + 2); shine((U0, -V, U1, V), SPR + 2, k=0.22, blur=7)
for v0, v1 in ((-4.75, -1.65), (1.65, 4.75)): tiles(k, 'lit wood', box(2.35, v0, 7.35, v1), FL + 0.02, 1.1, BOARD, 1)
halls.parts.hold(0.2); tiles(k, 'lit render', box(-7.6, -0.8, 9.2, 0.8), FL + 0.015, 1.2, 0x8f4320, 1); halls.parts.hold(1.0)
hall(unary_union([box(-4.25, 6.6, 1.25, 11.8), box(PM - 1.5, 11.7, PM + 1.5, PV)]), col=0xb0a79c, ceil=None, size=1.1, plane=slope_, cy=-8.5)

# ---------------------------------------------------------------- the vaults: three bays, pointed, with ribs of brick that make a star of each
def leaded(l, g, o, w=0.3, h=0.42, col=0x3a3633):
    """The leads of a window's small slanting panes."""
    a0, b0, a1, b1 = g.bounds; n = int((a1 - a0) / w + (b1 - b0) / h) + 2
    for e in (-1, 1):
        for i in range(n):
            c = b0 + h * (i + 0.5) - (a1 - a0) / w * h * (e > 0); q = g.intersection(LineString([(a0, c if e > 0 else c), (a1, c + e * (a1 - a0) / w * h)]))
            for z in getattr(q, 'geoms', [q]):
                if z.length > 0.15: (s0, y0), (s1, y1) = z.coords[0], z.coords[-1]; k.bar('lit metal', l.P(s0, o, y0), l.P(s1, o, y1), 0.022, 0.02, col)
def cross(l, s, y, R=0.3):
    """One of the crosses painted on the walls when the church was hallowed: a ring and four arms, red and half gone."""
    band(k, l, disc(s, y, R, 20), 0.06, RED, 0.0, 0.008); band(k, l, disc(s, y, 0.09, 10), 0.04, RED, 0.0, 0.008)
    for d_ in (0, 1): [l.block(k, 'lit render', s - (0.035 if d_ else b_), s + (0.035 if d_ else -a_), 0, 0.008, y + (a_ if d_ else -0.035), y + (b_ if d_ else 0.035), RED, '') for a_, b_ in ((-R, -0.1), (0.1, R))]
    l.block(k, 'lit render', s - 0.03, s + 0.03, 0, 0.008, y + R + 0.05, y + R + 0.32, RED, ''); l.block(k, 'lit render', s - 0.11, s + 0.11, 0, 0.008, y + R + 0.18, y + R + 0.23, RED, '')
def p_(t):
    """How high a pointed arch stands at t (-1 to 1) of its width: two arcs, 0 at its feet, 1 in the middle."""
    return math.sqrt(max(0.0, 1 - ((abs(t) + 1) / 2) ** 2)) / math.sqrt(0.75)
N = 12; g_ = [math.sin(math.pi / 2 * i / (N / 2)) if i <= N / 2 else 0 for i in range(N // 2 + 1)]; TT = [-q for q in reversed(g_[1:])] + g_          # (closer together at the walls, where it is steep)
high = lambda s, t: SPR + RISE * max(p_(s), p_(t)) * (1.0 + 0.06 * (1 - max(abs(s), abs(t)) ** 2))
for b in range(3):
    c = U0 + BAY * (b + 0.5); X = lambda s: c + s * BAY / 2; at = lambda s, t, d=0.0: (X(s), t * V, high(s, t) - d)
    for s0, s1 in zip(TT, TT[1:]):
        for t0, t1 in zip(TT, TT[1:]):
            m = ((s0 + s1) / 2, (t0 + t1) / 2); Q = [at(s0, t0), at(s1, t0), at(s1, t1), at(s0, t1)]; d1 = abs(abs(m[0]) - abs(m[1])) < 1e-6; n = (-m[0], -m[1], -1)
            if not d1: k.face('lit render', Q, VAULT, n); continue
            i = 0 if m[0] * m[1] > 0 else 1; k.face('lit render', [Q[i], Q[i + 1], Q[(i + 2) % 4]], VAULT, n); k.face('lit render', [Q[i], Q[(i + 2) % 4], Q[(i + 3) % 4]], VAULT, n)          # (cut along the groin)
    def ribs(p, q, w=0.2, d=0.16, n=9):
        P = [(p[0] + (q[0] - p[0]) * math.sin(math.pi / 2 * i / n), p[1] + (q[1] - p[1]) * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]; L = math.hypot((q[0] - p[0]) * BAY / 2, (q[1] - p[1]) * V); o = (-(q[1] - p[1]) * V / L * w / 2, (q[0] - p[0]) * BAY / 2 / L * w / 2)
        for i in range(n):
            (x0, z0, y0), (x1, z1, y1) = at(*P[i], d), at(*P[i + 1], d)
            k.face('lit render', [(x0 - o[0], z0 - o[1], y0), (x1 - o[0], z1 - o[1], y1), (x1 + o[0], z1 + o[1], y1), (x0 + o[0], z0 + o[1], y0)], RIB, (-P[i][0], -P[i][1], -1))
            for e in (-1, 1): k.face('lit render', [(x0 + e * o[0], z0 + e * o[1], y0), (x1 + e * o[0], z1 + e * o[1], y1), (x1 + e * o[0], z1 + e * o[1], y1 + d + 0.1), (x0 + e * o[0], z0 + e * o[1], y0 + d + 0.1)], dim(RIB, 0.92), (e * o[0], e * o[1], -0.2))
    for e in (-1, 1):
        for f in (-1, 1): ribs((e, f), (0, 0)); k.lathe('lit render', X(e * 0.985), f * (V - 0.2), [(0.0, SPR - 0.75), (0.12, SPR - 0.6), (0.15, SPR - 0.42), (0.24, SPR - 0.36), (0.26, SPR - 0.12), (0.38, SPR - 0.06), (0.4, SPR + 0.1)], RIB, 8, cap=False); ribs((e, f), (0, f * 0.46), 0.16, 0.13); ribs((e, f), (e * 0.46, 0), 0.16, 0.13)
        ribs((0, e * 0.46), (0, 0), 0.16, 0.13, 4); ribs((e * 0.46, 0), (0, 0), 0.16, 0.13, 4)
    k.lathe('lit render', c, 0, [(0.0, high(0, 0) - 0.3), (0.2, high(0, 0) - 0.28), (0.26, high(0, 0) - 0.16), (0.2, high(0, 0))], RIB, 12, cap=False)

# ---------------------------------------------------------------- the walls: a pointed field in each bay with a window in most, piers between the bays
win = lambda s: arch(s, 1.3, FL + 2.0, FL + 4.4, 0.65); niche = lambda s: arch(s, 2.1, FL + 1.6, FL + 4.6, 0.95); field = lambda L, w: unary_union([Polygon([(0, FL), *[(L * (t + 1) / 2, SPR + (RISE + 0.35) * p_(t)) for t in [q / 14 for q in range(-14, 15)]], (L, FL)])])
way = arch(0, 3.6, FL, FL + 2.3, 1.0)
for f in (-1, 1):
    for b in range(3):
        l = Line((U0 + BAY * b, f * V), (U0 + BAY * (b + 1), f * V), (0, -f)); s = field(BAY, 0); g = None
        if f > 0 and b == 1: from shapely.affinity import translate; q = translate(way, l.at(PM, V)); s = s.difference(q); reveal(k, l, q, 0.0, 1.65, LIME, foot=False)
        elif not (f < 0 and b == 1): g = win(BAY / 2); s = s.difference(niche(BAY / 2))
        face(k, 'lit render', l, s, 1.9, LIME)
        if g: splay(k, l, niche(BAY / 2), g, 0.95, LIME, bars=(2, 3), bar=0x2e2a28, tone=(0x9fb8c0, 0xe2e8dc), thick=0.07, glow=0.5); leaded(l, g, -1.05)
        for c in ((1.0, BAY - 1.0) if g else ()): cross(l, c, FL + 2.7)
    for b in range(4): u = U0 + BAY * b; e = 0.34; u0, u1 = max(U0, u - e), min(U1, u + e); pier(k, (u0 + u1) / 2, f * (V - 0.17), (u1 - u0) / 2, 0.17, FL, SPR + 0.35, LIME, stop=False, foot=0.12, crown=0.14)
for d in (-1, 1):                                                          # (its two ends)
    u = U0 if d < 0 else U1; l = Line((u, -V), (u, V), (-d, 0)); s = field(2 * V, 0)
    if d < 0: s = s.difference(arch(V, 3.0, FL, FL + 2.25, 1.0)); g = disc(V - 0.25, -6.35, 0.6); s = s.difference(g); window(k, l, g, 1.0, LIME, bars=(3, 3), bar=0x4a4440, tone=(0x9fb4cc, 0xd9dbe2), thick=0.04, glow=0.6)
    else: g = arch(V, 2.4, FL + 2.7, FL + 6.4, 1.15); s = s.difference(g); window(k, l, g, 0.55, LIME, bars=(3, 5), bar=0x2e2a28, tone=(0xe6cf8f, 0xf4eccb), thick=0.06, glow=2.4); leaded(l, g, -0.53, 0.26, 0.36); [cross(l, V + e * 2.75, FL + 2.75) for e in (-1, 1)]
    face(k, 'lit render', l, s, 1.9, LIME)

# ---------------------------------------------------------------- the porch: a flat ceiling of boards on beams, weapon racks gone, a bench along each wall, old chest
for a_, b_, n, o in (((-4.25, 6.6), (-4.25, 11.8), (1, 0), None), ((1.25, 6.6), (1.25, 11.8), (-1, 0), None), ((-4.25, 6.6), (1.25, 6.6), (0, 1), (3.6, FL, 2.3, 1.0, False)), ((-4.25, 11.8), (1.25, 11.8), (0, -1), (3.0, PF, 2.2, 1.15, True))):
    l = Line(a_, b_, n); s = sheet(0, l.L, PF - 0.05, -8.5); s = s.difference(arch(l.at(PM, a_[1]), o[0], o[1] - 0.6, o[1] + o[2], o[3], pointed=o[4])) if o else s; face(k, 'lit render', l, s, 1.5, dim(LIME, 0.98))
tiles(k, 'lit wood', box(-4.25, 6.6, 1.25, 11.8), -8.5, 1.1, 0x9b7a5a, -1)
for v in (7.4, 9.2, 11.0): k.box('lit wood', -4.25, 1.25, v - 0.11, v + 0.11, -8.74, -8.5, OAK_, 't')
for u in (-3.9, 0.9): bench(k, u, 9.2, (0, 1), 2.6, PEW)
globes(k, PM, 9.2, -9.1, -8.74, 0.17, 1, power=2.2, col=0xffe0b0, stem=INK)

# ---------------------------------------------------------------- the gallery in the west on two posts, the organ on it, its stairs
GY, GT, GU = FL + 3.45, FL + 4.5, -9.0; l = Line((GU, -V), (GU, V), (1, 0)); n = 8
l.block(k, 'lit wood', 0, 2 * V, -0.1, 0, GY, GT, 0xb7a58c, 'az'); l.block(k, 'lit wood', 0, 2 * V, -0.14, 0.05, GT, GT + 0.06, OAK_, 'az'); l.block(k, 'lit wood', 0, 2 * V, -0.1, 0.06, GY, GY + 0.16, OAK_, 'az')
for i in range(n): s0, s1 = 2 * V * i / n + 0.12, 2 * V * (i + 1) / n - 0.12; l.block(k, 'lit wood', s0, s1, 0, 0.03, GY + 0.27, GT - 0.12, 0xd2c4aa, 'i'); face(k, 'lit render', l, arch((s0 + s1) / 2, s1 - s0 - 0.24, GY + 0.33, GT - 0.42, 0.22, pointed=True), 2, 0x8f7b62, 0.035)
tiles(k, 'lit wood', box(U0, -V, GU, V), GY, 1.2, 0xb39d80, -1); tiles(k, 'lit wood', box(U0, -V, GU, V), GY + 0.25, 1.5, BOARD, 1)
for v in (-2.5, 2.5): k.box('lit wood', GU - 0.3, GU - 0.1, v - 0.1, v + 0.1, FL, GY, OAK_, 'tb'); post(GU - 0.2, v, 0.13, 0.13, GY); [k.bar('lit wood', (GU - 0.2, v, GY - 0.75), (GU - 0.2, v + e * 0.7, GY - 0.05), 0.12, 0.12, OAK_) for e in (-1, 1)]
organ(k, Line((U0, -V), (U0, V), (1, 0)), 5.0, 4.6, GY + 0.25, 3.6, 0.4, 0.95, 0xa88b68, 0xd9d2c0, 3); H.lamps.append((-9.6, 0, GT + 1.9, 2.4)); globes(k, -10.7, 0, GY - 0.32, GY, 0.15, 1, power=1.8); globes(k, -10.7, -3.4, GY - 0.32, GY, 0.13, 1, power=1.0); globes(k, -10.7, 3.4, GY - 0.32, GY, 0.13, 1, power=1.0)
for i in range(11): k.box('lit wood', U0 + 0.2 + 0.24 * i, U0 + 0.44 + 0.24 * i, V - 0.95, V - 0.05, FL + 0.3 * i, FL + 0.3 * (i + 1), PEW, 'b')
post(U0 + 1.5, V - 0.5, 1.4, 0.5, FL + 2.4)

# ---------------------------------------------------------------- the benches, the pulpit, the altar and its carved cabinet
for v0, v1 in ((-4.6, -1.75), (1.75, 4.6)): pews(k, 2.5, 7.2, v0, v1, (1, 0), 0.92, 0x8d5f3a, ends=0xb09468)
pu, pv, PK, R8 = 7.9, V - 0.95, 0xd3ba8c, [math.pi / 4 * i for i in range(8)]                                           # (the pulpit: eight sides of a yellowish cream, every edge and arch of it gilt)
k.lathe('lit wood', pu, pv, [(0.1, FL), (0.1, FL + 0.7), (0.2, FL + 0.95), (0.62, FL + 1.35), (0.74, FL + 1.45), (0.74, FL + 2.45), (0.84, FL + 2.52), (0.84, FL + 2.6), (0.0, FL + 2.6)], PK, 8, cap=False)
for y, r_ in ((1.46, 0.77), (2.4, 0.77), (2.58, 0.87)): k.lathe('lit metal', pu, pv, [(r_ - 0.05, FL + y - 0.05), (r_, FL + y), (r_ - 0.05, FL + y + 0.05)], GILT, 8, cap=False)
for a_ in R8:
    e_ = lambda r_, y, q=a_: (pu + r_ * math.cos(q), pv + r_ * math.sin(q), FL + y); k.bar('lit metal', e_(0.75, 1.45), e_(0.75, 2.42), 0.05, 0.05, GILT); k.bar('lit metal', e_(0.75, 1.45), e_(0.24, 0.98), 0.04, 0.04, GILT)
    for z in (0.26, 0.52): k.bar('lit metal', e_(0.72, 1.55, a_ + z), e_(0.72, 2.2, a_ + z), 0.03, 0.03, GILT)
    for z in (0.13, 0.39, 0.65): k.bar('lit metal', e_(0.74, 1.44, a_ + z), e_(0.7, 1.26, a_ + z), 0.05, 0.03, GILT)
    k.bar('lit metal', e_(0.95, 3.95), e_(0.95, 4.4), 0.05, 0.05, GILT); k.bar('lit metal', e_(0.95, 4.02), e_(0.5, 4.3), 0.04, 0.03, GILT); k.bar('lit metal', e_(0.92, 4.02, a_ + 0.39), e_(0.92, 4.24, a_ + 0.39), 0.05, 0.05, GILT); k.bar('lit metal', e_(0.92, 3.74, a_ + 0.39), e_(0.92, 3.58, a_ + 0.39), 0.07, 0.04, GILT)
k.lathe('lit wood', pu, pv, [(0.0, FL + 3.72), (0.9, FL + 3.72), (0.96, FL + 3.78), (0.96, FL + 3.98), (0.86, FL + 4.02), (0.5, FL + 4.28), (0.0, FL + 4.32)], PK, 8, cap=False); k.lathe('lit metal', pu, pv, [(0.95, FL + 3.76), (1.0, FL + 3.8), (0.95, FL + 3.84)], GILT, 8, cap=False); k.lathe('lit metal', pu, pv, [(0.1, FL + 4.3), (0.16, FL + 4.5), (0.05, FL + 4.7), (0.0, FL + 5.0)], GILT, 8, cap=False)
for i in range(7): k.box('lit wood', pu + 0.8 + 0.25 * (6 - i), pu + 1.05 + 0.25 * (6 - i), V - 0.9, V - 0.1, FL + 0.21 * i, FL + 0.21 * (i + 1), PEW, 'b')
post(pu + 0.8, V - 0.7, 1.7, 0.7, FL + 2.6); H.lamps.append((pu - 0.6, pv - 1.4, FL + 3.0, 1.0))
dais(k, box(9.6, -V, U1, V), FL, FL + 0.32, 0xb7ada0, 'lit slabs', 2, 0.4, size=1.3); FC = FL + 0.32; l = Line((U1, -V), (U1, V), (-1, 0)); c = V
l.block(k, 'lit render', c - 1.35, c + 1.35, 0.9, 1.9, FC, FC + 0.95, 0x22382d, 'b'); [(l.block(k, 'lit metal', c + 0.44 * i - 0.02, c + 0.44 * i + 0.02, 1.9, 1.91, FC + 0.3, FC + 0.66, GILT, ''), [k.bar('lit metal', l.P(c + 0.44 * i, 1.905, FC + 0.42), l.P(c + 0.44 * i + e * 0.13, 1.905, FC + 0.64), 0.03, 0.012, GILT) for e in (-1, 1)]) for i in (-2, -1, 0, 1, 2)]; l.block(k, 'lit metal', c - 1.35, c + 1.35, 1.9, 1.908, FC + 0.76, FC + 0.8, GILT, ''); l.block(k, 'lit render', c - 1.45, c + 1.45, 0.82, 1.98, FC + 0.95, FC + 1.03, 0xf7f3ea); l.block(k, 'lit render', c - 0.32, c + 0.32, 1.45, 1.9, FC + 1.03, FC + 1.12, 0xefe8d6, 'b'); [(k.lathe('lit render', *l.p(c + e * 1.1, 1.5), [(0.06, FC + 1.03), (0.09, FC + 1.12), (0.05, FC + 1.24), (0.08, FC + 1.3)], 0xd7dde0, 8, cap=False), [k.lathe('lit render', *l.p(c + e * 1.1 + 0.13 * math.cos(q * 1.26), 1.5 + 0.1 * math.sin(q * 1.26)), [(0.0, FC + 1.3), (0.09, FC + 1.42), (0.0, FC + 1.54)], (0xc76a86, 0x5e7a4c, 0xe6dcd6, 0x6f8a56, 0xb9587a)[q], 6, cap=False) for q in range(5)]) for e in (-1, 1)]
CB = FC + 1.05; l.block(k, 'lit wood', c - 1.5, c + 1.5, 0.55, 1.2, CB, CB + 0.42, CARVE, 'b')
def ogee(x0, x1, y0, y1, r):
    m, h = (x0 + x1) / 2, (x1 - x0) / 2; q = lambda t: (1 - t * t) ** 0.5 * 0.62 + (1 - abs(t)) ** 2.2 * 0.38; return Polygon([(x0, y0), *[(m + h * t, y1 + r * q(t)) for t in [i / 10 for i in range(-10, 11)]], (x1, y0)])
for x0, x1, h, r, n in ((-1.5, -0.52, 1.35, 0.5, 'left'), (-0.52, 0.52, 2.35, 0.55, 'middle'), (0.52, 1.5, 1.35, 0.5, 'right')):          # (three carved fields under gilt curves, set back in the case; the small row under them)
    s = ogee(c + x0 + 0.03, c + x1 - 0.03, CB + 0.42, CB + 0.42 + h, r); band(k, l, s, 0.075, GILT, 0.95, 0.17, 'lit metal'); painted(k, 'hml', ART[n], l, s, 0.86, 9); reveal(k, l, s, 1.0, 0.14, dim(CARVE, 0.7), 'lit wood')
    l.block(k, 'lit wood', c + x0 + 0.03, c + x1 - 0.03, 0.55, 0.84, CB + 0.42, CB + 0.42 + h * 0.98, dim(CARVE, 0.5), 'o')
painted(k, 'hml', ART['row'], l, sheet(c - 1.46, c + 1.46, CB + 0.03, CB + 0.4), 1.205, 9); l.block(k, 'lit metal', c - 1.52, c + 1.52, 1.18, 1.25, CB + 0.39, CB + 0.43, GILT, 'i')
for t in (-1.15, 1.15): l.block(k, 'lit metal', c + t - 0.03, c + t + 0.03, 1.6, 1.66, FC + 1.03, FC + 1.4, GILT, 'b'); l.block(k, 'lamp', c + t - 0.025, c + t + 0.025, 1.605, 1.655, FC + 1.4, FC + 1.62, WAX, 'b', True)
H.lamps.append((10.4, 0, FC + 3.0, 4.6)); H.lamps.append((11.4, -2.6, FC + 2.2, 1.0)); H.lamps.append((11.4, 2.6, FC + 2.2, 1.0))
rail(k, (10.0, -4.0), (10.0, -0.75), 0.72, 0xeee8da, 0.8, FC, 'lit render', False, 0.14); rail(k, (10.0, 0.75), (10.0, 4.0), 0.72, 0xeee8da, 0.8, FC, 'lit render', False, 0.14)
l = Line((U0 + BAY + 0.5, -V), (U0 + 2 * BAY - 0.5, -V), (0, 1)); m = l.L / 2; PF_ = arch(m, 1.9, FL + 2.0, FL + 4.2, 0.95); painted(k, 'hml', ART['garden'], l, PF_, 0.08, 9); band(k, l, PF_, 0.15, GILT, 0.05, 0.14, 'lit metal', False); H.lamps.append((*l.p(m, 1.6), FL + 4.7, 1.2))
l.block(k, 'lit wood', m - 2.9, m - 2.0, 0, 0.12, FL, FL + 2.1, OAK_, 'b'); band(k, l, sheet(m - 2.9, m - 2.0, FL, FL + 2.1), 0.12, dim(LIME, 0.9), 0.0, 0.05)          # (the sacristy's old door)
for u in (-3.9, 4.5): chandelier(k, u, 0, FL + 4.4, 0.66, SPR + RISE * 0.96, 12, 0xe9e8e2, 0.5, 3, 0.42)          # (white glass)

# ---------------------------------------------------------------- what a car meets in there
both((U0, 1.5), (U0, V), (1, 0), SPR); both((U0, -1.5), (U0, -V), (1, 0), SPR); both((U0, -V), (U1, -V), (0, 1), SPR); both((U0, V), (PM - 1.8, V), (0, -1), SPR); both((PM + 1.8, V), (U1, V), (0, -1), SPR); both((U1, -V), (U1, V), (-1, 0), SPR)
for f in (-1, 1): both((-13.65, f * 1.5), (U0, f * 1.5), (0, -f), SPR); both((PM + f * 1.8, V), (PM + f * 1.8, 6.6), (-f, 0), SPR); both((PM + f * 1.8, 6.6), (-4.25 if f < 0 else 1.25, 6.6), (0, 1), -8.5); both((-4.25 if f < 0 else 1.25, 6.6), (-4.25 if f < 0 else 1.25, 11.8), (-f, 0), -8.5); both((PM + f * 1.5, 11.8), (-4.25 if f < 0 else 1.25, 11.8), (0, -1), -8.5); both((PM + f * 1.5, 11.8), (PM + f * 1.5, PV - 0.05), (-f, 0), -8.5)
H.bright = 0.45; end(power=1.0, sky=(0.36, 0.38, 0.5), clear=0.4)
