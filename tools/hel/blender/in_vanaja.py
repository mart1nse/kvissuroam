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
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from naves import *                                                       # noqa: E402

LIME, VAULT, RIB, OAK_, PEW, BOARD, GILT, CARVE = 0xebe4d6, 0xe6dfd0, 0xc9937a, 0x6b4634, 0x9a7a5c, 0xa98a68, 0xc79a48, 0x7a4c2c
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
hall(unary_union([box(U0, -V, U1, V), box(-13.7, -1.5, U0 + 0.01, 1.5), box(PM - 1.8, V - 0.01, PM + 1.8, 6.6)]), part='lit wood', col=board_, ceil=None, size=1.1, cy=SPR + 2)
hall(unary_union([box(-4.25, 6.6, 1.25, 11.8), box(PM - 1.5, 11.7, PM + 1.5, PV)]), col=0xb0a79c, ceil=None, size=1.1, plane=slope_, cy=-8.5)

# ---------------------------------------------------------------- the vaults: three bays, pointed, with ribs of brick that make a star of each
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
        for f in (-1, 1): ribs((e, f), (0, 0)); ribs((e, f), (0, f * 0.46), 0.16, 0.13); ribs((e, f), (e * 0.46, 0), 0.16, 0.13)
        ribs((0, e * 0.46), (0, 0), 0.16, 0.13, 4); ribs((e * 0.46, 0), (0, 0), 0.16, 0.13, 4)
    k.lathe('lit render', c, 0, [(0.0, high(0, 0) - 0.3), (0.2, high(0, 0) - 0.28), (0.26, high(0, 0) - 0.16), (0.2, high(0, 0))], RIB, 12, cap=False)

# ---------------------------------------------------------------- the walls: a pointed field in each bay with a window in most, piers between the bays
win = lambda s: arch(s, 1.1, FL + 2.5, FL + 5.0, 0.9, pointed=True); field = lambda L, w: unary_union([Polygon([(0, FL), *[(L * (t + 1) / 2, SPR + (RISE + 0.35) * p_(t)) for t in [q / 14 for q in range(-14, 15)]], (L, FL)])])
way = arch(0, 3.6, FL, FL + 2.3, 1.0)
for f in (-1, 1):
    for b in range(3):
        l = Line((U0 + BAY * b, f * V), (U0 + BAY * (b + 1), f * V), (0, -f)); s = field(BAY, 0); g = None
        if f > 0 and b == 1: from shapely.affinity import translate; q = translate(way, l.at(PM, V)); s = s.difference(q); reveal(k, l, q, 0.0, 1.65, LIME, foot=False)
        elif not (f < 0 and b == 1): g = win(BAY / 2); s = s.difference(g)
        face(k, 'lit render', l, s, 1.9, LIME)
        if g: window(k, l, g, 0.95, LIME, bars=(3, 6), bar=0x4a4440, tone=(0x9fb4cc, 0xd9dbe2), thick=0.04, glow=1.6)
    for b in range(4): u = U0 + BAY * b; e = 0.34; u0, u1 = max(U0, u - e), min(U1, u + e); pier(k, (u0 + u1) / 2, f * (V - 0.17), (u1 - u0) / 2, 0.17, FL, SPR + 0.35, LIME, stop=False, foot=0.12, crown=0.14)
for d in (-1, 1):                                                          # (its two ends)
    u = U0 if d < 0 else U1; l = Line((u, -V), (u, V), (-d, 0)); s = field(2 * V, 0)
    if d < 0: s = s.difference(arch(V, 3.0, FL, FL + 2.25, 1.0)); g = disc(V - 0.25, -6.35, 0.6); s = s.difference(g); window(k, l, g, 1.0, LIME, bars=(3, 3), bar=0x4a4440, tone=(0x9fb4cc, 0xd9dbe2), thick=0.04, glow=0.6)
    else: g = arch(V, 2.5, FL + 2.6, FL + 6.4, 1.7, pointed=True); s = s.difference(g); window(k, l, g, 0.9, LIME, bars=(5, 11), bar=0x4a4440, tone=(0xe2c98c, 0xf0e4c0), thick=0.035, glow=6.0)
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
for v0, v1 in ((-4.6, -1.75), (1.75, 4.6)): pews(k, 2.5, 7.2, v0, v1, (1, 0), 0.92, PEW)
pu, pv = 7.9, V - 0.95; k.lathe('lit wood', pu, pv, [(0.12, FL + 0.9), (0.5, FL + 1.25), (0.74, FL + 1.5), (0.74, FL + 2.45), (0.82, FL + 2.5), (0.82, FL + 2.58), (0.0, FL + 2.58)], 0xb39a76, 8, cap=False); k.lathe('lit wood', pu, pv, [(0.95, FL + 3.7), (0.95, FL + 3.85), (0.5, FL + 4.1), (0.14, FL + 4.9), (0.0, FL + 5.3)], 0xb39a76, 8, cap=False); k.lathe('lit wood', pu, pv, [(0.0, FL + 3.7), (0.95, FL + 3.7)], 0x9a8262, 8, cap=False); k.box('lit wood', pu - 0.12, pu + 0.12, pv - 0.12, pv + 0.12, FL, FL + 1.0, OAK_, 'tb'); k.box('lit wood', pu - 0.4, pu + 0.4, V - 0.2, V - 0.02, FL + 2.5, FL + 3.75, 0xa88f6c, 'b')
for i in range(7): k.box('lit wood', pu + 0.8 + 0.25 * (6 - i), pu + 1.05 + 0.25 * (6 - i), V - 0.9, V - 0.1, FL + 0.21 * i, FL + 0.21 * (i + 1), PEW, 'b')
post(pu + 0.8, V - 0.7, 1.7, 0.7, FL + 2.6); H.lamps.append((pu - 0.6, pv - 1.4, FL + 3.0, 1.0))
dais(k, box(9.6, -V, U1, V), FL, FL + 0.32, 0xb7ada0, 'lit slabs', 2, 0.4, size=1.3); FC = FL + 0.32; l = Line((U1, -V), (U1, V), (-1, 0)); c = V
l.block(k, 'lit render', c - 1.35, c + 1.35, 0.9, 1.9, FC, FC + 0.95, 0xf0ebe0, 'b'); l.block(k, 'lit render', c - 1.45, c + 1.45, 0.82, 1.98, FC + 0.95, FC + 1.03, 0xf7f3ea); l.block(k, 'lit render', c - 0.3, c + 0.3, 1.98, 2.0, FC + 0.35, FC + 1.0, 0x8c2730, 'i')
CB = FC + 1.05; l.block(k, 'lit wood', c - 1.5, c + 1.5, 0.55, 1.2, CB, CB + 0.42, CARVE, 'b')
def ogee(x0, x1, y0, y1, r):
    m, h = (x0 + x1) / 2, (x1 - x0) / 2; q = lambda t: (1 - t * t) ** 0.5 * 0.62 + (1 - abs(t)) ** 2.2 * 0.38; return Polygon([(x0, y0), *[(m + h * t, y1 + r * q(t)) for t in [i / 10 for i in range(-10, 11)]], (x1, y0)])
R_ = random.Random(3)
for x0, x1, h, r, n in ((-1.5, -0.52, 1.35, 0.5, 7), (-0.52, 0.52, 2.35, 0.55, 12), (0.52, 1.5, 1.35, 0.5, 7)):
    s = ogee(c + x0 + 0.03, c + x1 - 0.03, CB + 0.42, CB + 0.42 + h, r); band(k, l, s, 0.07, GILT, 0.95, 0.16, 'lit metal'); face(k, 'lit wood', l, s, 0.7, dim(CARVE, 0.55), 0.72); reveal(k, l, s, 1.0, 0.28, dim(CARVE, 0.8), 'lit wood')
    for j in range(2 if h < 2 else 3):                                     # (its carved groups: rows of small figures under fretted canopies, brown and gilt, with no faces to them)
        y = CB + 0.48 + j * 0.84; l.block(k, 'lit metal', c + x0 + 0.06, c + x1 - 0.06, 0.74, 0.97, y - 0.05, y, GILT, 'i')
        for i in range(n):
            x = c + x0 + 0.13 + (x1 - x0 - 0.26) * (i + 0.5) / n; w = 0.05 + 0.02 * R_.random(); hh = 0.34 + 0.24 * R_.random(); o = 0.78 + 0.1 * R_.random(); q = R_.choice((CARVE, 0x935f38, 0x5f3a22, 0xa87842))
            if y + hh > s.bounds[3] - 0.25: continue
            k.lathe('lit wood', *l.p(x, o), [(w, y), (w * 1.1, y + hh * 0.3), (w * 0.8, y + hh * 0.72), (w * 0.35, y + hh * 0.78), (w * 0.62, y + hh * 0.88), (0.0, y + hh)], q, 5, cap=False)
for t in (-1.15, 1.15): l.block(k, 'lit metal', c + t - 0.03, c + t + 0.03, 1.6, 1.66, FC + 1.03, FC + 1.4, GILT, 'b'); l.block(k, 'lamp', c + t - 0.025, c + t + 0.025, 1.605, 1.655, FC + 1.4, FC + 1.62, WAX, 'b', True)
H.lamps.append((10.4, 0, FC + 3.0, 4.6)); H.lamps.append((11.4, -2.6, FC + 2.2, 1.0)); H.lamps.append((11.4, 2.6, FC + 2.2, 1.0))
rail(k, (10.0, -4.4), (10.0, -1.0), 0.75, 0x8d6a4c, 0.3, FC, stop=False); rail(k, (10.0, 1.0), (10.0, 4.4), 0.75, 0x8d6a4c, 0.3, FC, stop=False)
l = Line((U0 + BAY + 0.5, -V), (U0 + 2 * BAY - 0.5, -V), (0, 1)); m = l.L / 2; picture(k, l, arch(m, 1.9, FL + 2.0, FL + 4.2, 0.95), 0.05, (0x3a2a24, 0x5b4236, 0x86684f, 0xb79a78, 0x8f93a0, 0x5d6880), 0.15, GILT); H.lamps.append((*l.p(m, 1.6), FL + 4.7, 1.2))
l.block(k, 'lit wood', m - 2.9, m - 2.0, 0, 0.12, FL, FL + 2.1, OAK_, 'b'); band(k, l, sheet(m - 2.9, m - 2.0, FL, FL + 2.1), 0.12, dim(LIME, 0.9), 0.0, 0.05)          # (the sacristy's old door)
for u in (-3.9, 4.5): chandelier(k, u, 0, FL + 4.6, 0.62, SPR + RISE * 0.96, 10, BRASS, 0.9, 2, 0.5)

# ---------------------------------------------------------------- what a car meets in there
both((U0, 1.5), (U0, V), (1, 0), SPR); both((U0, -1.5), (U0, -V), (1, 0), SPR); both((U0, -V), (U1, -V), (0, 1), SPR); both((U0, V), (PM - 1.8, V), (0, -1), SPR); both((PM + 1.8, V), (U1, V), (0, -1), SPR); both((U1, -V), (U1, V), (-1, 0), SPR)
for f in (-1, 1): both((-13.65, f * 1.5), (U0, f * 1.5), (0, -f), SPR); both((PM + f * 1.8, V), (PM + f * 1.8, 6.6), (-f, 0), SPR); both((PM + f * 1.8, 6.6), (-4.25 if f < 0 else 1.25, 6.6), (0, 1), -8.5); both((-4.25 if f < 0 else 1.25, 6.6), (-4.25 if f < 0 else 1.25, 11.8), (-f, 0), -8.5); both((PM + f * 1.5, 11.8), (-4.25 if f < 0 else 1.25, 11.8), (0, -1), -8.5); both((PM + f * 1.5, 11.8), (PM + f * 1.5, PV - 0.05), (-f, 0), -8.5)
end(power=1.35, sky=(0.36, 0.38, 0.5), clear=0.4)
