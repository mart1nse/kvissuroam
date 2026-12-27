"""Inside the National Museum of Finland (Gesellius, Lindgren and Saarinen, 1910), open to drive through (27 Dec 2026; in_station.py has Martin's words): halls.py and naves.py;
its outside is museo.py, whose doors stand open at the same places.

What is known, from photographs and what is written of it: the way in under the granite arch of the great gable on Mannerheimintie, up a few steps; behind it the tall entrance
hall with its stone pillars and the four frescoes from the Kalevala on the four sides of its vault, the stair with stained glass beside it; to the north the long
vaulted hall of the prehistory exhibition, white, with high windows cut up into the vault and dark glass cases along both sides; the church hall with its ribbed vault, a wooden
cross, altar cabinets and carved work on dark plinths. The walls, the wings and the windows' places are the map's, the laser scan's and the photographs'.
What is guessed: which wing the church hall is in (here the long rear part of the great hall), the rooms round the yard, the wide openings between the halls, and the
door to the gravel yard behind: a car needs a way out. The frescoes are fields of colour, no figures. The house itself is closed for its renovation until spring 2027.
u: down the street to the south, v: away from it, 0 0 at (-737, 9302).
Run: /tmp/bv/bin/python tools/hel/blender/in_museo.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from naves import *                                                       # noqa: E402

LIME, WHITE_, STONE, SOAP, OAK_, DARK, INK_, GOLD_, RED = 0xe6dccb, 0xf0ece3, 0xbab3a8, 0x8f928c, 0x7a5236, 0x3b2a22, 0x23252a, 0xb8923f, 0x8c3a2e
FL = 11.95; B0, B1, V0, V1 = -3.6, 11.8, -19.4, 49.4; A0, AV, AW = -44.0, -15.4, -1.6; M_ = 4.1; T_ = 0.8                                   # (T_: how thick the walls are)
out = [(B1, V1), (B1, V0), (B0, V0), (B0, AV), (A0, AV), (A0, 18.4), (B0, 18.4), (B0, V1)]; a = math.radians(61.5)
begin('museo', (-737.0, 9302.0), (-737.0 + math.cos(a), 9302.0 + math.sin(a)), out, FL, 22.6, FL + 2.85, 25.0, city='hel')
k = kit('in'); street = door('the street door', (M_, V0), 3.9, 4.4, FL + 3.0); VD = 45.0; yard = door('the yard door', (B0, VD), 3.6, 4.5, FL + 2.9)
gate(street, arch(street['s'], 3.9, FL, FL + 1.82, 1.95), OAK_, 0.95, 0xa8a198); gate(yard, None, OAK_, 0.8, LIME)
slab = lambda *c: (lambda i, j: c[(i * 5 + j * 3) % len(c)]); GREYS = slab(0xa39d93, 0x99938a, 0xaca69b); BROWN = slab(0x9c8f80, 0x928577, 0xa6998a)


def room(u0, v0, u1, v1, y1, col, opens=(), top=FL + 6, size=2.4, dado=None):
    """Four walls of a hall seen from inside: opens (side 'u0' 'u1' 'v0' 'v1', middle along it, width, spring, rise). Walls one drives against, open where the openings are."""
    L_ = {}
    for name, p, q, n in (('v0', (u0, v0), (u1, v0), (0, 1)), ('v1', (u0, v1), (u1, v1), (0, -1)), ('u0', (u0, v0), (u0, v1), (1, 0)), ('u1', (u1, v0), (u1, v1), (-1, 0))):
        l = Line(p, q, n); s0 = p[0] if name[0] == 'v' else p[1]; W = [(arch(m - s0, w, FL - 1, FL + sp, r), m - s0, w) for side, m, w, sp, r in opens if side == name]
        L_[name] = (l, s0, W); x = 0.0; flip = lambda s: s if abs(l.p(0)[0] - p[0]) + abs(l.p(0)[1] - p[1]) < 0.01 else l.L - s
        for _, m, w in sorted(W, key=lambda q: q[1]): both(l.p(flip(x)), l.p(flip(m - w / 2)), n, top); x = m + w / 2
        both(l.p(flip(x)), l.p(flip(l.L)), n, top)
    return L_


def paint(L_, name, y1, col, extra=None, holes=(), size=2.4, deep=0.42):
    """One wall of a room: its openings cut out, their sides, a stone moulding round each."""
    l, s0, W = L_[name]; turn_ = abs(l.p(0)[0 if name[0] == 'v' else 1] - s0) > 0.01; mir = lambda g: Polygon([(l.L - x, y) for x, y in g.exterior.coords]) if turn_ else g
    s = sheet(0, l.L, FL, y1); s = unary_union([s, extra]) if extra is not None else s; G = [mir(g) for g, _, _ in W] + [mir(h) for h in holes]
    face(k, 'lit render', l, s.difference(unary_union(G)) if G else s, size, col)
    for g, _, _ in W: h = mir(g); reveal(k, l, h, 0, deep, STONE, foot=False); band(k, l, Polygon([(x, max(y, FL)) for x, y in h.exterior.coords]), 0.3, STONE, 0, 0.1)
    return l, mir


def passage(side_u, side_v, w, along):
    """The floor of an opening through a wall."""
    hall(box(side_u - (T_ if along == 'u' else w / 2), side_v - (w / 2 if along == 'u' else T_), side_u + (T_ if along == 'u' else w / 2), side_v + (w / 2 if along == 'u' else T_)), col=GREYS, ceil=None, size=1.0, cy=FL + 5)


# ---------------------------------------------------------------- the lobby behind the granite arch
hall(box(M_ - 3.2, -18.5, M_ + 3.2, -15.3), col=GREYS, ceil=None, size=1.0, cy=FL + 4.6); hall(box(M_ - 1.95, V0, M_ + 1.95, -18.4), col=GREYS, ceil=None, size=1.0, cy=FL + 4)
R = room(M_ - 3.2, -18.5, M_ + 3.2, -15.3, 0, 0, (('v0', M_, 3.9, 1.82, 1.95), ('v1', M_, 4.0, 2.2, 1.7)))
for n in ('u0', 'u1', 'v0', 'v1'): paint(R, n, FL + 3.0, LIME, lune(0, 6.4, FL + 3.0, 1.75) if n[0] == 'v' else None)
barrel(k, (M_, -18.5), (M_, -15.3), 3.2, FL + 3.0, 1.75, LIME, 12, 1.6)
globes(k, M_, -16.9, FL + 3.9, FL + 4.7, 0.2, 1, power=2.2)

# ---------------------------------------------------------------- the entrance hall: four stone pillars in its corners, the vault with its four fields
E0, E1, F0, F1 = -2.8, 11.0, -14.5, -2.4; SP, CR = FL + 6.0, FL + 11.2; cu, cv = M_, (F0 + F1) / 2; hu, hv = (E1 - E0) / 2, (F1 - F0) / 2
hall(box(E0, F0, E1, F1), col=lambda i, j: (0xa8a297, 0x7f7a72)[(i + j) % 2], ceil=None, size=1.15, cy=22.0); passage(M_, -14.9, 4.0, 'v')
R = room(E0, F0, E1, F1, 0, 0, (('v0', M_, 4.0, 2.2, 1.7), ('v1', M_, 5.2, 2.6, 2.2), ('u0', -8.5, 5.2, 2.6, 2.2), ('u1', -5.4, 3.6, 2.8, 1.8)))
two = lambda u, v, y: STONE if y < FL + 1.1 else LIME
for n in ('v0', 'v1', 'u0', 'u1'): paint(R, n, SP, two, deep=0.82 if n == 'u0' else 0.42)
SEA = {                                                                    # (four paintings: what each is made of from its foot up, in wide soft fields)
    'v0': (0x5d3b2a, 0x8a4b2c, 0xc07a35, 0xd9a54a, 0xb9c0b4, 0x7f98a8), 'v1': (0x23405a, 0x2f5f7d, 0x5f93a3, 0xa9bfb4, 0xe2c27a, 0xc9843f),
    'u0': (0x4c5a34, 0x7a7d3c, 0xb39a46, 0xd8b765, 0xc9cdbb, 0x8ba3ab), 'u1': (0x2b2f45, 0x44546d, 0x6f8797, 0xb8b79c, 0xe0b25a, 0xb8602f)}
q_ = lambda t: (math.cos(t), math.sin(t))                                   # (the vault: four sides that lean together, each a quarter round)
def fresco(C, nu, nv):
    """What is painted at a place of one side: its fields from its foot to its head, their edges in waves."""
    def at(u, v, y):
        s_ = min(1.0, (y - SP) / (CR - SP)); c_ = max(0.05, math.cos(math.asin(s_))); m = ((u - cu) / hu if nv else (v - cv) / hv) / c_; t = math.asin(s_) / (math.pi / 2 * 0.94)
        z = min(0.999, max(0.0, (t - 0.12) / 0.66 + 0.1 * math.sin(m * 5.3 + C[0]) + 0.05 * math.sin(m * 13 + C[1] + t * 9))) * (len(C) - 1); return dim(mixed(C[int(z)], C[int(z) + 1], z - int(z)), 1.0 + 0.12 * math.sin(m * 21 + t * 31))
    return at


N, NX = 14, 20
for name, (nu, nv) in (('v0', (0, -1)), ('v1', (0, 1)), ('u0', (-1, 0)), ('u1', (1, 0))):
    paint_ = fresco(SEA[name], nu, nv)
    for i in range(N):
        t0, t1 = math.pi / 2 * i / N * 0.94, math.pi / 2 * (i + 1) / N * 0.94; (c0, s0), (c1, s1) = q_(t0), q_(t1); t = (i + 0.5) / N; X = [-1, -0.91, -0.82, *[-0.82 + 1.64 * j / (NX - 4) for j in range(1, NX - 4)], 0.82, 0.91, 1] if t < 0.8 else [-1, -0.5, 0, 0.5, 1]
        for x0, x1 in zip(X, X[1:]):
            P = lambda x, c, s: (cu + (nu * hu * c if nu else x * hu * c), cv + (nv * hv * c if nv else x * hv * c), SP + (CR - SP) * s); m = abs(x0 + x1) / 2
            col = (0xa8703a, 0x5f7a70)[i % 2] if m > 0.91 or t > 0.9 else GOLD_ if m > 0.82 or t < 0.08 or t > 0.8 else paint_
            k.face('lit render', [P(x0, c0, s0), P(x1, c0, s0), P(x1, c1, s1), P(x0, c1, s1)], col, (-nu, -nv, -0.8))
c = math.cos(math.pi / 2 * 0.94); k.face('lit render', [(cu + a_ * hu * c, cv + b_ * hv * c, SP + (CR - SP) * math.sin(math.pi / 2 * 0.94)) for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], GOLD_, (0, 0, -1))
for n in ('v0', 'v1', 'u0', 'u1'): R[n][0].block(k, 'lit render', 0, R[n][0].L, 0, 0.22, SP - 0.3, SP, STONE, 'iazb')
for g in (-1, 1):
    for h in (-1, 1): pillar(k, cu + g * (hu - 1.0), cv + h * (hv - 0.9), 0.42, FL, SP - 0.35, SOAP, cap=STONE, n=12, foot=0.45); k.box('lit render', cu + g * (hu - 0.5) - 0.62, cu + g * (hu - 0.5) + 0.62, cv + h * (hv - 0.45) - 0.55, cv + h * (hv - 0.45) + 0.55, SP - 0.36, SP - 0.02, STONE)
chandelier(k, cu, cv, FL + 6.4, 1.5, CR - 0.2, 14, INK_, 1.8, 2); [globes(k, cu + g * 4.6, cv + h * 3.6, FL + 3.6, SP - 0.4, 0.22, 1, power=1.3) for g in (-1, 1) for h in (-1, 1)]
H.lamps.append((cu, cv, SP + 0.6, 7.0))
l = Line((E0 + 0.1, -4.4), (E0 + 0.1, -2.5), (1, 0)); counter(k, l, 0.0, 1.9, DARK, STONE, 0.2, 1.0, 1.05, 'lit wood', True)
for i, col in enumerate((RED, 0x2f5f7d, GOLD_)): R['u0'][0].block(k, 'lit render', 0.5 + i * 1.0, 1.3 + i * 1.0, 0.02, 0.05, FL + 1.8, FL + 4.6, col, 'i')
# the stair beside it: stone steps up to a landing with three tall windows of coloured glass
l0 = -5.4; hall(box(E1 - 0.05, l0 - 1.8, E1 + 0.6, l0 + 1.8), col=GREYS, ceil=None, size=1.0, cy=FL + 5); both((E1 + 0.45, l0 - 1.8), (E1 + 0.45, l0 + 1.8), (-1, 0), FL + 6)
for i in range(9): x = E1 + 0.5 + 0.34 * i; k.box('lit slabs', x, x + 0.36 if i < 8 else x + 1.3, l0 - 1.8, l0 + 1.8, FL + 0.17 * i, FL + 0.17 * (i + 1), 0xb3ada2)
st = Line((E1 + 4.5, l0 - 1.8), (E1 + 4.5, l0 + 1.8), (-1, 0)); G3 = [arch(1.8 + e * 1.15, 0.95, FL + 2.5, FL + 5.2, 0.48) for e in (-1, 0, 1)]; face(k, 'lit render', st, sheet(0, 3.6, FL + 1.4, FL + 7.0).difference(unary_union(G3)), 2.0, LIME)
for i, g in enumerate(G3):
    b = g.bounds
    for a_ in range(3):
        for c_ in range(9):
            p = box(b[0] + (b[2] - b[0]) * a_ / 3, b[1] + (b[3] - b[1]) * c_ / 9, b[0] + (b[2] - b[0]) * (a_ + 1) / 3, b[1] + (b[3] - b[1]) * (c_ + 1) / 9).intersection(g)
            if p.area > 0.01: face(k, 'lit render', st, p, 2.0, dim((0x3f6f9a, 0xc9963a, 0xa33f35, 0x4f8a6a, 0xd8c48a, 0x5a4a86)[(a_ * 5 + c_ * 3 + i) % 6], 1.25), -0.1, lit=True)
    band(k, st, g, 0.12, STONE, 0, 0.06); H.lamps.append((E1 + 3.9, l0 + (i - 1) * 1.15, FL + 4.2, 1.1))
for g in (-1, 1): q = Line((E1, l0 + g * 1.8), (E1 + 4.5, l0 + g * 1.8), (0, -g)); face(k, 'lit render', q, sheet(0, 4.5, FL, FL + 7.0), 2.4, LIME)
k.face('lit render', [(E1, l0 - 1.8, FL + 7.0), (E1 + 4.5, l0 - 1.8, FL + 7.0), (E1 + 4.5, l0 + 1.8, FL + 7.0), (E1, l0 + 1.8, FL + 7.0)], LIME, (0, 0, -1))

# ---------------------------------------------------------------- the long hall of prehistory: a white vault, high windows, dark cases of light down both sides
P0, P1, Q0, Q1 = -32.4, -4.4, -14.6, -2.4; mid = -8.5; HP = (Q1 - Q0) / 2; SW, RW = FL + 3.9, 4.6
hall(box(P0, Q0, P1, Q1), col=BROWN, ceil=None, size=1.5, cy=21.0); passage(-3.6, mid, 5.2, 'u'); passage(-33.0, mid, 5.2, 'u')
R = room(P0, Q0, P1, Q1, 0, 0, (('u1', mid, 5.2, 2.6, 2.2), ('u0', mid, 5.2, 2.6, 2.2)))
WIN = [-44 + 45 * (i + 0.5) / 11 for i in range(11)]; WIN = [w for w in WIN if P0 + 1.4 < w < P1 - 1.0]; IN = [P0 + 2.4 + (P1 - P0 - 4.8) * i / 5 for i in range(6)]
for n in ('v0', 'v1'): paint(R, n, SW, WHITE_)
for n, d in (('u0', 0.62), ('u1', 0.82)): paint(R, n, SW, WHITE_, lune(0, 2 * HP, SW, RW), deep=d)
HOLES = [arch(w - P0, 2.4, SW, FL + 6.0, 1.2) for w in WIN]; HOL2 = [arch(w - P0, 2.4, SW, FL + 6.0, 1.2) for w in IN]
lunettes(k, (P0, mid), (P1, mid), HP, SW, RW, WHITE_, (HOLES, HOL2), n=7, step=1.6, cheek=LIME)
for n, HO in (('v0', HOLES), ('v1', HOL2)):
    l = R[n][0]; f_ = abs(l.p(0)[0] - P0) > 0.01
    for h in HO:
        h = Polygon([((l.L - x if f_ else x), max(y, SW)) for x, y in h.exterior.coords]); w = arch((h.bounds[0] + h.bounds[2]) / 2, 1.7, SW + 0.35, FL + 5.9, 0.85); face(k, 'lit render', l, h.difference(w), 2.0, WHITE_); window(k, l, w, 0.4, WHITE_, bars=(3, 3), tone=(0x93a7c4, 0xd3d0dc), glow=1.0)
def finds(l, s0, s1, o, y, cols, z=0):
    """What was dug up: pots, axes, rings, each with room round it."""
    n = max(2, round((s1 - s0) / 0.62))
    for i in range(n):
        s = s0 + (s1 - s0) * (i + 0.5) / n; q = (i * 7 + z * 5 + n) % 5; c = cols[(i + z) % len(cols)]; p = l.p(s, o)
        if q in (0, 3): r = 0.13 + 0.02 * q; k.lathe('lit render', *p, [(r * 0.55, y), (r, y + 0.16), (r * 0.7, y + 0.28 + 0.03 * q), (r * 0.8, y + 0.33 + 0.03 * q)], c, 8, cap=False)
        elif q == 1: l.block(k, 'lit render', s - 0.17, s + 0.17, o - 0.05, o + 0.03, y, y + 0.13, c)
        elif q == 2: [l.block(k, 'lit render', s + e - 0.035, s + e + 0.035, o - 0.03, o + 0.03, y, y + h, c) for e, h in ((-0.14, 0.24), (0.0, 0.33), (0.14, 0.2))]
        else: k.lathe('lit render', *p, [(0.17, y), (0.17, y + 0.03), (0.09, y + 0.07), (0.0, y + 0.08)], c, 9, cap=False)


def case(l, s0, s1, deep, h, kind, back=0xd9cfb8):
    """A tall case of dark steel with a lit back, things of stone, bronze and clay on its shelves."""
    l.block(k, 'lit render', s0, s1, 0.02, deep, FL, FL + 0.7, INK_, 'ib'); l.block(k, 'lit render', s0, s1, 0.02, deep, FL + h - 0.12, FL + h, INK_, 'i'); l.sheet(k, 'lit render', s0 + 0.06, s1 - 0.06, FL + 0.7, FL + h - 0.12, back, 0.06)
    for s in (s0 + 0.04, s1 - 0.04): l.block(k, 'lit render', s - 0.04, s + 0.04, 0.02, deep, FL + 0.7, FL + h - 0.12, INK_, 'tb')
    for j, y in enumerate((0.7, 1.35, 1.95)):
        if y > h - 0.5: continue
        if j: l.block(k, 'lit render', s0 + 0.08, s1 - 0.08, 0.06, deep - 0.12, FL + y - 0.03, FL + y, 0x8b9490, 'iaz')
        finds(l, s0 + 0.3, s1 - 0.3, deep * 0.55, FL + y, kind, j)
    H.lamps.append((*l.p((s0 + s1) / 2, deep * 0.6), FL + h - 0.3, 0.8 * (s1 - s0) / 3))
BRONZE, CLAY, FLINT = (0x7a6a3a, 0x5f7a60, 0x8f7a44, 0x4f5f4c), (0xa8754a, 0x8f5c3c, 0xb98a5e, 0x6b4a38), (0x8b8f8c, 0x6f7673, 0xa9a79c, 0xc9b99a)
for n in ('v0', 'v1'):
    l = R[n][0]
    for i in range(6): s = 0.9 + 4.45 * i; case(l, s, s + 3.7, 0.75, 2.5, (FLINT, CLAY, BRONZE)[i % 3], (0xd9cfb8, 0xc9d0cc, 0xdcc8a4)[i % 3]); post(*l.p(s + 1.85, 0.38), *((1.85, 0.4)), FL + 2.5)
for u in (-28.5, -21.2, -15.6, -8.3):                                         # (low cases in the hall, a pillar's width off the way down its middle)
    for g in (-1, 1): v = mid + g * 3.7; k.box('lit render', u - 0.9, u + 0.9, v - 0.35, v + 0.35, FL, FL + 0.8, INK_); k.box('lit render', u - 0.86, u + 0.86, v - 0.31, v + 0.31, FL + 0.8, FL + 0.84, 0xe2d6bc, 'b'); finds(Line((u - 0.8, v), (u + 0.8, v), (0, -g)), 0, 1.6, 0, FL + 0.84, (BRONZE, CLAY)[(g + 1) // 2], round(abs(u))); post(u, v, 0.95, 0.4, FL + 1.1)
for i in range(6): [(k.box('lamp', u - 0.13, u + 0.13, mid + g * 2.4 - 0.13, mid + g * 2.4 + 0.13, SW + 2.2, SW + 2.46, 0xfff0d6, '', True), k.box('lit render', u - 0.012, u + 0.012, mid + g * 2.4 - 0.012, mid + g * 2.4 + 0.012, SW + 2.46, SW + RW * 0.9, INK_, 'tb'), H.lamps.append((u, mid + g * 2.4, SW + 2.0, 1.5))) for u in [P0 + 2.6 + 4.55 * i] for g in (-1, 1)]

# ---------------------------------------------------------------- the north end: a blue room with a long boat, then the rooms behind the yard
X0, X1, Y0, Y1 = A0 + T_, -33.6, -14.6, 17.6; CN = FL + 4.6; NAVY = 0x3f5a6e
hall(box(X0, Y0, X1, Y1), col=slab(0x8a6a4c, 0x82633f, 0x936f50), part='lit wood', ceil=0xd9d4c8, size=1.3, cy=CN)
R = room(X0, Y0, X1, Y1, 0, 0, (('u1', mid, 5.2, 2.6, 1.9), ('u1', 13.9, 4.6, 2.4, 1.7)))
for n in ('u0', 'u1', 'v0', 'v1'): paint(R, n, CN, lambda u, v, y: DARK if y < FL + 0.25 else NAVY, deep=0.62)
for v in (-12.5, -6.4, -0.3, 5.8, 11.9, 16.2): k.box('lit wood', X0, X1, v - 0.14, v + 0.14, CN - 0.32, CN - 0.02, OAK_, 't')
spots(k, box(X0, Y0, X1, Y1), 3.2, 2.3, y=CN)
bx, by_ = X0 + 1.5, 2.4                                                        # (a sewn boat on its trestles along the outer wall)
for i in range(10):
    for g in (-1, 1):
        for j in range(3):
            w = lambda s, t: (bx + g * (0.18 + 0.52 * t) * (1 - abs(s) ** 2.4), by_ + 4.2 * s, FL + 0.55 + 0.75 * t + 0.5 * abs(s) ** 3); s0, s1 = -1 + i / 5, -1 + (i + 1) / 5; k.face('lit wood', [w(s0, j / 3), w(s1, j / 3), w(s1, (j + 1) / 3), w(s0, (j + 1) / 3)], (0x8a5c38, 0x7a4f30, 0x94683f)[j], (g, 0, -0.3)); k.face('lit wood', [w(s0, j / 3), w(s1, j / 3), w(s1, (j + 1) / 3), w(s0, (j + 1) / 3)], (0x6b452a, 0x5f3d25, 0x745033)[j], (-g, 0, 0.3))
for v in (by_ - 2, by_ + 2): k.box('lit wood', bx - 0.6, bx + 0.6, v - 0.08, v + 0.08, FL, FL + 0.6, DARK)
post(bx, by_, 0.8, 4.4, FL + 2)
l = R['u1'][0]; f_ = abs(l.p(0)[1] - Y0) > 0.01; S_ = lambda v: (l.L - (v - Y0)) if f_ else v - Y0
for v0, v1 in ((-3.8, 0.4), (1.4, 5.6), (6.6, 10.8)): a_, b_ = sorted((S_(v0), S_(v1))); case(l, a_, b_, 0.75, 2.6, (0xb8452f, 0x2f5f7d, 0xe2c27a, 0xf0ece3), 0xe0d6c0); post(*l.p((a_ + b_) / 2, 0.38), 0.4, 2.1, FL + 2.5)
l = R['u0'][0]
for v, C in ((-10.5, (0x7a4a30, 0xc99a5a, 0xa8b8b8)), (-6.2, (0x3f5a4a, 0x8aa07a, 0xd9d2b8)), (9.6, (0x6f3a30, 0xc06a40, 0xe2c69a)), (13.6, (0x35506a, 0x7fa0b0, 0xe0dcc8))): s = v - Y0 if abs(l.p(0)[1] - Y0) < 0.01 else l.L - (v - Y0); picture(k, l, sheet(s - 1.2, s + 1.2, FL + 1.3, FL + 3.1), 0, C, 0.12)

Z0, Z1, K0, K1 = -32.4, -4.4, 10.4, 17.6; CR_ = FL + 4.3; OXB = 0x7a3f38
hall(box(Z0, K0, Z1, K1), col=slab(0x8a6a4c, 0x82633f, 0x936f50), part='lit wood', ceil=0xe4ddcf, size=1.3, cy=CR_); passage(-33.0, 13.9, 4.6, 'u'); passage(-3.6, 13.9, 4.6, 'u')
R = room(Z0, K0, Z1, K1, 0, 0, (('u0', 13.9, 4.6, 2.4, 1.55), ('u1', 13.9, 4.6, 2.4, 1.55)))
for n, d in (('u0', 0.62), ('u1', 0.82), ('v0', 0.4)): paint(R, n, CR_, lambda u, v, y: DARK if y < FL + 0.25 else OXB, deep=d)
Lw = Z1 - Z0; W2 = [arch(1.9 + 4.85 * i, 1.5, FL + 1.5, FL + 3.0, 0.5) for i in range(6)]; l, mir = paint(R, 'v1', CR_, lambda u, v, y: DARK if y < FL + 0.25 else OXB, None, W2)
for w in W2: window(k, l, mir(w), 0.5, WHITE_, bars=(2, 4), tone=(0x93a7c4, 0xd3d0dc), glow=0.8); band(k, l, mir(w), 0.14, LIME, 0, 0.05)
for i in range(9): u = Z0 + 1.6 + 3.1 * i; k.box('lit wood', u - 0.13, u + 0.13, K0, K1, CR_ - 0.3, CR_ - 0.02, OAK_, 't')
spots(k, box(Z0, K0, Z1, K1), 3.1, 2.7, y=CR_); l = R['v0'][0]
for i, C in enumerate(((0x4a3a2c, 0x8a6a48, 0xd9c49a), (0x2f4a5c, 0x6f93a3, 0xe2d6b8), (0x5a3a2a, 0xb08050, 0xe8d8b0), (0x33453a, 0x7f9a72, 0xdcd6b4), (0x6a2f2a, 0xb8603a, 0xe6c48a))): s = 3.0 + 5.5 * i; picture(k, l, sheet(s - 1.0, s + 1.0, FL + 1.2, FL + 3.4), 0, C, 0.16); H.lamps.append((*l.p(s, 1.2), FL + 3.7, 0.7))
for i in range(5): s = 5.7 + 5.5 * i if i < 4 else None; case(l, s - 1.4, s + 1.4, 0.6, 2.2, (0xc9b27a, 0xb8b4a8, 0x8fa3ab), 0xd9cfb8) if s else None; post(*l.p(s, 0.3), 1.45, 0.35, FL + 2.2) if s else None

# ---------------------------------------------------------------- the church hall: five bays of ribbed vault, the cross, cabinets and carved work on dark plinths
C0, C1 = -1.6, 48.6; HC = (E1 - E0) / 2; SC, RC = FL + 5.4, 6.2; PAR = 0x9d9488
hall(box(E0, C0, E1, C1), col=slab(0xa79d8e, 0x9d9384, 0xb1a798), ceil=None, size=1.6, cy=23.0); passage(M_, -2.0, 5.2, 'v'); hall(box(B0, VD - 1.8, E0 + 0.05, VD + 1.8), col=GREYS, ceil=None, size=1.0, cy=FL + 4)
R = room(E0, C0, E1, C1, 0, 0, (('v0', M_, 5.2, 2.6, 2.2), ('u0', 13.9, 4.6, 2.4, 1.7), ('u0', VD, 3.6, 2.1, 0.8)))
BV = [1.4 + 48.0 * (i + 0.5) / 10 for i in range(10)]; WEST = [18.4 + 31.0 * (i + 0.5) / 7 for i in range(7)]                    # (the windows, where the fronts have them)
hole = lambda v: arch(v - C0, 3.0, SC, FL + 9.3, 1.5); pane = lambda s: arch(s, 1.9, SC + 0.5, FL + 9.1, 0.95)
lunettes(k, (M_, C0), (M_, C1), HC, SC, RC, WHITE_, ([hole(v) for v in BV], [hole(v) for v in WEST]), n=8, step=2.0, cheek=LIME)
pale = lambda u, v, y: PAR if y < FL + 0.9 else LIME
for n, VS in (('u0', WEST), ('u1', BV)):
    l, mir = paint(R, n, SC, pale, deep=0.82)
    for v in VS:
        h = mir(hole(v)); h = Polygon([(x, max(y, SC)) for x, y in h.exterior.coords]); w = pane((h.bounds[0] + h.bounds[2]) / 2); face(k, 'lit render', l, h.difference(w), 2.2, LIME); window(k, l, w, 0.5, WHITE_, bars=(3, 5), tone=(0x93a7c4, 0xd3d0dc), glow=1.1); band(k, l, w, 0.12, STONE, 0, 0.05)
for n in ('v0', 'v1'): paint(R, n, SC, pale, lune(0, 2 * HC, SC, RC))
c = Line((M_, C0), (M_, C1), (1, 0)); BAYS = [(C1 - C0) * i / 5 for i in range(6)]
for s in BAYS: rib(k, c, min(c.L - 0.35, max(0.35, s)), 0.6, HC, SC, RC, STONE, 14, 0.28)
for s0, s1 in zip(BAYS, BAYS[1:]):                                          # (the crossing ribs of each bay, from corner to corner over the vault)
    for g in (-1, 1):
        for j in range(12):
            t0, t1 = j / 12, (j + 1) / 12; at = lambda t, e: c.P((s0 + (s1 - s0) * (t if g > 0 else 1 - t)) + e * 0.16, -HC * 0.975 * math.cos(math.pi * t), SC + RC * 0.965 * math.sin(math.pi * t)); tm = (t0 + t1) / 2; k.face('lit render', [at(t0, -1), at(t0, 1), at(t1, 1), at(t1, -1)], STONE, (0.6 * math.cos(math.pi * tm), 0, -1) if tm != 0.5 else (0, 0, -1))
for s in BAYS[1:-1]:                                                        # (the wall's half pillars under them)
    for e in (-1, 1): pier(k, M_ + e * (HC - 0.2), C0 + s, 0.22, 0.4, FL, SC, STONE, cap=STONE, foot=0.6, crown=0.3)
for i in range(5): v = C0 + 5.0 + 10.04 * i; chandelier(k, M_, v, FL + 6.2, 1.1, SC + RC - 0.2, 12, INK_, 1.5)


def cabinet(l, s, w, h, cols, back=GOLD_):
    """An altar cabinet on its dark plinth: a gilt field between two painted wings."""
    l.block(k, 'lit render', s - w * 0.95, s + w * 0.95, 0.05, 0.95, FL, FL + 0.95, INK_, 'ib'); l.block(k, 'lit wood', s - w / 2, s + w / 2, 0.2, 0.55, FL + 0.95, FL + 0.95 + h, DARK, 'ib'); l.sheet(k, 'lit metal', s - w / 2 + 0.08, s + w / 2 - 0.08, FL + 1.03, FL + 0.87 + h, back, 0.57)
    for g in (-1, 1): l.block(k, 'lit wood', *sorted((s + g * w / 2, s + g * w * 0.94)), 0.42, 0.5, FL + 0.95, FL + 0.95 + h, DARK, 'ib'); [l.sheet(k, 'lit render', min(s + g * w * 0.53, s + g * w * 0.91), max(s + g * w * 0.53, s + g * w * 0.91), FL + 1.0 + (h - 0.1) * j / 3, FL + 0.96 + (h - 0.1) * (j + 1) / 3, cols[(j + (g > 0)) % len(cols)], 0.52) for j in range(3)]
    for i in range(5): x = s + w * (i - 2) * 0.18; l.block(k, 'lit wood', x - 0.09, x + 0.09, 0.58, 0.72, FL + 1.12, FL + 0.95 + h * (0.72 + 0.12 * (i == 2)), (0x9a6b3a, 0xb58a4a)[i % 2], 'i')
    H.lamps.append((*l.p(s, 1.8), FL + 1.2 + h, 1.5)); post(*l.p(s, 0.5), w * 0.95, 0.5, FL + 2.5, l.d)


for n, VS in (('u0', (1.0, 5.6, 21.6, 30.4, 39.0)), ('u1', (2.4, 11.4, 20.4, 29.4, 38.2, 45.4))):
    l = R[n][0]; f_ = abs(l.p(0)[1] - C0) > 0.01
    for i, v in enumerate(VS): cabinet(l, (l.L - (v - C0)) if f_ else v - C0, 1.7 + 0.3 * (i % 2), 1.9 + 0.5 * ((i * 2) % 3) / 2, ((0x8c3a2e, 0x2f5f4f, 0x35506a), (0x2f4a5c, 0x9a4a30, 0x7a7d3c))[i % 2])
l = R['v1'][0]; y = FL + 3.9; [l.block(k, 'lit wood', l.L / 2 - a_, l.L / 2 + a_, 0.12, 0.3, y + b_, y + c_, 0x8a5c38, 'i') for a_, b_, c_ in ((0.14, 0, 3.6), (1.15, 2.2, 2.48))]; l.block(k, 'lit wood', l.L / 2 - 2.4, l.L / 2 + 2.4, 0.05, 0.4, y - 0.35, y, DARK, 'i'); H.lamps.append((M_, C1 - 2.2, y + 1.5, 2.4))
for g in (-1, 1):                                                           # (two church bells on their stands, a carved pulpit's drum)
    u, v = M_ + g * 5.0, 36.0 - 0.6 * g; k.lathe('lit metal', u, v, [(0.55, FL + 0.7), (0.5, FL + 0.8), (0.36, FL + 1.25), (0.26, FL + 1.55), (0.0, FL + 1.6)], (0x5f7a60, 0x8f7a44)[(g + 1) // 2], 12, cap=False); k.box('lit wood', u - 0.75, u + 0.75, v - 0.75, v + 0.75, FL, FL + 0.6, INK_); post(u, v, 0.75, 0.75, FL + 1.8)
u, v = M_ + 4.9, 15.9; k.lathe('lit wood', u, v, [(0.25, FL), (0.25, FL + 0.8), (0.75, FL + 1.3), (0.8, FL + 2.3), (0.86, FL + 2.35), (0.7, FL + 2.35)], 0x7a4a30, 8); post(u, v, 0.8, 0.8, FL + 2.4)
end(power=1.0, sky=(0.46, 0.5, 0.6))
