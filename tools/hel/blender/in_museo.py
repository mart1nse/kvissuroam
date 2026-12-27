"""Inside the National Museum of Finland (Gesellius, Lindgren and Saarinen, 1910), open to drive through (27 Dec 2026; in_station.py has Martin's words): halls.py and naves.py;
its outside is museo.py, whose doors stand open at the same places.

What is known, from photographs of its halls: the way in under the granite arch of the great gable on Mannerheimintie; behind it the entrance hall under a round glass light, four
round arches of pale stone round it and between them, on the corners' curved fields, the four paintings from the Kalevala in their mosaic borders (1928): the forging, the fight
for the Sampo with its great bird, the great pike, the field of vipers with its white horse; the curved reception; beside it the bay with three times three tall lights of coloured glass over an
oak bench; the long prehistory hall under a white vault that begins low over the floor, small windows' vaults cut up into it, glass cases with black steel edges on both sides, a floor of dark
stone; the church hall under a cream ribbed vault, a cross hanging over a carved beam, the figures and altar cabinets on blue under red-brown roofs on black posts; rooms with red-brown boards,
gilt frames on cream walls, silver on red steps, a painted cupboard, a white tiled stove and a room painted all round with dark landscapes.
The walls, the wings and the windows' places are the map's, the laser scan's and the photographs'. What is guessed: which wing the church hall is in (here the long rear part of the great hall),
which things stand in the rooms round the yard, the wide openings between the halls, and the door to the gravel yard behind: a car needs a way out. What the pictures show is only its colours and a few
of its shapes, nobody in them. The house itself is closed for its renovation until spring 2027.
u: down the street to the south, v: away from it, 0 0 at (-737, 9302).
Run: /tmp/bv/bin/python tools/hel/blender/in_museo.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from naves import *                                                       # noqa: E402
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from museoart import HIGH, R as ART_R, WIDE                               # noqa: E402

LIME, WHITE_, STONE, SOAP, OAK_, DARK, INK_, GOLD_, RED = 0xe6dccb, 0xf0ece3, 0xbab3a8, 0x8f928c, 0x7a5236, 0x3b2a22, 0x23252a, 0xb8923f, 0x8c3a2e
FL = 11.95; B0, B1, V0, V1 = -3.6, 11.8, -19.4, 49.4; A0, AV, AW = -44.0, -15.4, -1.6; M_ = 4.1; T_ = 0.8                                   # (T_: how thick the walls are)
out = [(B1, V1), (B1, V0), (B0, V0), (B0, AV), (A0, AV), (A0, 18.4), (B0, 18.4), (B0, V1)]; a = math.radians(61.5)
begin('museo', (-737.0, 9302.0), (-737.0 + math.cos(a), 9302.0 + math.sin(a)), out, FL, 22.6, FL + 2.85, 25.0, city='hel')
k = kit('in'); parts.hold(0.3); H.bright = 0.55; street = door('the street door', (M_, V0), 3.9, 4.4, FL + 3.0); VD = 45.0; yard = door('the yard door', (B0, VD), 3.6, 4.5, FL + 2.9)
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

# ---------------------------------------------------------------- what is painted in there: museoart.py's one picture, laid on walls and vaults
ART = 'lit art museo'; parts.GRAIN[ART] = 1.0
def uv_(r, a, b): return ((r[0] + r[2] * a) / 1024, (r[1] + r[3] * (1 - b)) / 1024)
def paint_(l, r, s0, s1, y0, y1, o, step=2.4, lit=False):
    """The piece r of it on a wall, the right way round for who looks at it."""
    a_, b_ = l.P(s0, o, y0), l.P(s1, o, y0); turn = (b_[0] - a_[0]) * l.n[1] - (b_[1] - a_[1]) * l.n[0] < 0; n, m = max(1, round((s1 - s0) / step)), max(1, round((y1 - y0) / step))
    for i in range(n):
        for j in range(m):
            q = [(x / n, z / m) for x, z in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; k.face(ART, [l.P(s0 + (s1 - s0) * x, o, y0 + (y1 - y0) * z) for x, z in q], parts.PAINT, l.N, lit, uv=[uv_(r, 1 - x if turn else x, z) for x, z in q])

# ---------------------------------------------------------------- the entrance hall: four round arches, the corners' painted fields between them, the round glass light
E0, E1, F0, F1 = -2.8, 11.0, -14.5, -2.4; cu, cv = M_, (F0 + F1) / 2; hu, hv = (E1 - E0) / 2, (F1 - F0) / 2; HS, Y0_, EYE = 5.3, FL + 2.5, 2.25; RS = HS * math.sqrt(2); ASH = 0xd3c5ab; CROWN = Y0_ + math.sqrt(RS * RS - EYE * EYE)
hall(box(E0, F0, E1, F1), col=lambda i, j: (0x857c70, 0x7a7166)[(i + j) % 2], ceil=None, size=1.15, cy=22.0); passage(M_, -14.9, 4.0, 'v'); shine((E0, F0, E1, F1), 21.5, k=0.3, blur=4)
R = room(E0, F0, E1, F1, 0, 0, (('v0', M_, 4.0, 2.2, 1.7), ('v1', M_, 5.2, 2.6, 2.2), ('u0', -8.5, 5.2, 2.6, 2.2), ('u1', -5.4, 3.6, 2.8, 1.8)))
for n, m, h in (('v0', cu - E0, hv), ('v1', cu - E0, hv), ('u0', cv - F0, hu), ('u1', cv - F0, hu)):     # (the wall under each arch, the arch's own inside from there to the hall)
    l, s0, W = R[n]; t_ = abs(l.p(0)[0 if n[0] == 'v' else 1] - s0) > 0.01; c = l.L - m if t_ else m; W[:] = [(g.intersection(box(m - HS, -99, m + HS, 99)), a_, w_) for g, a_, w_ in W]
    big = arch(c, HS * 2, FL, Y0_, HS, 20); q, mir = l, (lambda g, l=l, t_=t_: Polygon([(l.L - x, y) for x, y in g.exterior.coords]) if t_ else g); G = [mir(g) for g, _, _ in W]
    face(k, 'lit limestone', l, big.difference(unary_union(G)), 1.8, ASH); d_ = h - HS
    for g in G: reveal(k, l, g, 0, 0.82 if n == 'u0' else 0.42, ASH, 'lit limestone', foot=False); band(k, l, Polygon([(x, max(y, FL)) for x, y in g.exterior.coords]), 0.32, dim(ASH, 1.08), 0, 0.09)
    f_ = Line(l.p(0, d_), l.p(l.L, d_), l.n); reveal(k, f_, big, 0, d_, dim(ASH, 1.04), 'lit limestone', foot=False)
def on(a_, x, y, r=RS):
    """A place on the hall's round vault: a corner's direction a_ (deg), x metres to the side of its middle, y metres up along it from its foot."""
    e = y / RS; b_ = math.radians(a_) + x / (RS * max(0.08, math.cos(e))); return (cu + r * math.cos(e) * math.cos(b_), cv + r * math.cos(e) * math.sin(b_), Y0_ + r * math.sin(e))
def inw(P): m = [sum(c) / len(P) for c in zip(*P)]; return (cu - m[0], cv - m[1], Y0_ - m[2])
MOS = (0xc9b48c, 0x8c5a42, 0xd9cba8, 0x5f6a6a)
SCENES = {225: 'forge', 315: 'sampo', 45: 'pike', 135: 'field'}
NT, NR = 22, 16
for a_, name in SCENES.items():
    Q_ = ART_R[name]
    def pic(u, v, y, a_=a_, Q_=Q_):
        e = math.asin(min(1.0, (y - Y0_) / RS)); t = (math.atan2(v - cv, u - cu) - math.radians(a_) + math.pi) % (2 * math.pi) - math.pi; return uv_(Q_, 0.5 + t * RS * math.cos(e) / WIDE, min(1.0, e * RS / HIGH))
    for i in range(NT):
        t0, t1 = (math.radians(a_ - 45 + 90 * q / NT) for q in (i, i + 1)); lim = lambda t: min(RS * 0.9995, HS / max(abs(math.cos(t)), abs(math.sin(t)))); edge = min(i, NT - 1 - i)
        for j in range(NR):
            P = []
            for t, z in ((t0, j / NR), (t1, j / NR), (t1, (j + 1) / NR), (t0, (j + 1) / NR)): r = EYE + (lim(t) - EYE) * (1 - (1 - z) ** 1.0); P.append((cu + r * math.cos(t), cv + r * math.sin(t), Y0_ + math.sqrt(max(0.0, RS * RS - r * r))))
            stone = edge == 0; rim = edge < 2 or j in (0, NR - 1); k.face('lit render' if rim else ART, P, (dim(ASH, 1.1) if stone and j not in (0, NR - 1) else MOS[(i * 3 + j * 2) % 4]) if rim else parts.PAINT, inw(P), uv=None if rim else [pic(*p) for p in P])
for i in range(24):                                                        # (the light's drum and its glass)
    a0, a1 = (2 * math.pi * z / 24 for z in (i, i + 1)); q = lambda r, y, t: (cu + r * math.cos(t), cv + r * math.sin(t), y); top_ = CROWN + 0.35; k.face('lit render', [q(EYE, CROWN, a0), q(EYE, CROWN, a1), q(EYE, top_, a1), q(EYE, top_, a0)], 0xf2f0ea, (-math.cos(a0), -math.sin(a0), 0))
    for j in range(4): f = lambda z: (EYE * math.cos(math.pi / 2 * z / 4), top_ + 0.55 * math.sin(math.pi / 2 * z / 4)); (ra, ya), (rb, yb) = f(j), f(j + 1); P = [q(ra, ya, a0), q(ra, ya, a1), *([q(rb, yb, a1), q(rb, yb, a0)] if j < 3 else [q(0, yb, a0)])]; k.face('lamp', P, 0xe9eef2, (0, 0, -1), True); k.bar('lit metal', q(ra, ya - 0.02, a0), q(rb, yb - 0.02, a0), 0.03, 0.03, 0xa9b0b2, 'az')
    k.bar('lit metal', q(1.6, top_ + 0.36, a0), q(1.6, top_ + 0.36, a1), 0.03, 0.03, 0xa9b0b2, 'az')
[H.lamps.append((cu + 1.2 * a_, cv + 1.2 * b_, CROWN - 0.1, 5.5)) for a_, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1))]
for e in (-1, 1): [globes(k, cu + e * (HS + 0.5), cv + h * 4.2, FL + 3.0, FL + 5.2, 0.17, 1, power=1.0) for h in (-1, 1)]
RC_ = [Line(l.a, l.b, (-l.n[0], -l.n[1])) for l in bow(8.6, -12.3, 1.75, 75, 255, 9)]        # (the reception, round, of red-brown wood)
for l in RC_: l.block(k, 'lit wood', 0, l.L, -0.12, 0.0, FL, FL + 1.02, 0x8f4a30, ''); l.block(k, 'lit wood', 0, l.L, -0.5, 0.08, FL + 1.02, FL + 1.07, 0xb0683f, ''); l.block(k, 'lit wood', 0, l.L, -0.1, 0.02, FL, FL + 0.12, 0x3a2620, '')
post(8.3, -12.3, 1.55, 1.7, FL + 1.5); R['v0'][0].block(k, 'lit wood', *sorted((R['v0'][0].at(7.4, F0), R['v0'][0].at(9.3, F0))), 0, 0.12, FL, FL + 2.3, OAK_, 'ib')
for i, col in enumerate((RED, 0x2f5f7d, 0xb8923f)): l = R['v1'][0]; s = l.at(-0.2 + i * 0.75 - 0.9, F1); l.block(k, 'lit render', s - 0.3, s + 0.3, 0.02, 0.05, FL + 1.8, FL + 4.2, col, 'i')
# the bay beside it: steps up to three times three tall lights of coloured glass, the oak bench under them
l0 = -5.4; hall(box(E1 - 0.05, l0 - 1.8, E1 + 0.6, l0 + 1.8), col=GREYS, ceil=None, size=1.0, cy=FL + 5); both((E1 + 0.45, l0 - 1.8), (E1 + 0.45, l0 + 1.8), (-1, 0), FL + 6)
for i in range(6): x = E1 + 0.5 + 0.34 * i; k.box('lit slabs', x, x + 0.36 if i < 5 else x + 2.9, l0 - 1.8, l0 + 1.8, FL + 0.17 * i, FL + 0.17 * (i + 1), 0x9a9084)
YB = FL + 1.02; BAYW = [(E1 + 3.5, l0 - 1.8), (E1 + 4.35, l0 - 0.72), (E1 + 4.35, l0 + 0.72), (E1 + 3.5, l0 + 1.8)]; GLOW = (0x4fa8a6, 0xd9a23c, 0xe9e2cc, 0x4f8a4a, 0xb8382f, 0x3f6fae, 0x7a4a8a, 0xe0b86a)
for w_, (a, b) in enumerate(zip(BAYW, BAYW[1:])):
    l = Line(a, b, (-1, 0)); G3 = [sheet(l.L * (z + 0.5) / 3 - 0.185, l.L * (z + 0.5) / 3 + 0.185, YB + 0.75, YB + 4.5) for z in range(3)]; face(k, 'lit render', l, sheet(0, l.L, YB + 0.55, FL + 7.0).difference(unary_union(G3)), 2.0, 0xe6d6a8)
    for z, g in enumerate(G3):
        x0, y0, x1, y1 = g.bounds; band(k, l, g, 0.045, 0x5a3626, 0, 0.05, 'lit wood', False)
        for r in range(15):
            ya, yb = y0 + (y1 - y0) * r / 15, y0 + (y1 - y0) * (r + 1) / 15; c0 = GLOW[(r * (2 if z == 1 else 3) + z * 2 + w_ * 3) % 8]; c1 = GLOW[(r + z + w_ + 2) % 8]
            for q0, q1, c in ((0, 0.2, c1), (0.2, 0.8, c0), (0.8, 1, c1)): l.sheet(k, 'lamp', x0 + (x1 - x0) * q0 + 0.008, x0 + (x1 - x0) * q1 - 0.008, ya + 0.008, yb - 0.008, dim(c, 0.95), -0.06, True)
            if z != 1 or r in (0, 14): m_ = [((x0 + x1) / 2 + 0.085 * math.cos(math.pi * t / 4), (ya + yb) / 2 + 0.085 * math.sin(math.pi * t / 4)) for t in range(8)]; k.face('lamp', [l.P(x, -0.052, y) for x, y in m_], GLOW[(r * 5 + z + 1) % 8], l.N, True)
        l.sheet(k, 'lit render', x0 - 0.02, x1 + 0.02, y0, y1, 0x1d1a18, -0.068)
    l.block(k, 'lit wood', 0, l.L, 0, 0.42, YB, YB + 0.46, 0xa86f3c, 'b'); l.block(k, 'lit wood', 0, l.L, 0, 0.12, YB + 0.46, YB + 0.62, 0xb87f48, 'b'); H.lamps.append((*l.p(l.L / 2, 0.5), YB + 2.6, 1.0))
for g in (-1, 1): q = Line((E1, l0 + g * 1.8), (E1 + 3.5, l0 + g * 1.8), (0, -g)); face(k, 'lit render', q, sheet(0, 3.5, FL, FL + 7.0), 2.4, 0xe6d6a8); q.block(k, 'lit wood', 1.9, 3.5, 0, 0.05, YB, YB + 1.3, 0xa86f3c, 'b')
k.face('lit render', [(E1, l0 - 1.8, FL + 7.0), *[(x, z, FL + 7.0) for x, z in BAYW], (E1, l0 + 1.8, FL + 7.0)], 0xe6d6a8, (0, 0, -1))

# ---------------------------------------------------------------- the long hall of prehistory: a white vault from low over the floor, glass cases with black edges, a dark stone floor
P0, P1, Q0, Q1 = -32.4, -4.4, -14.6, -2.4; mid = -8.5; HP = (Q1 - Q0) / 2; SW, RW = FL + 1.3, 5.2; CREAMW = 0xefe9da; TILE = slab(0x6f6358, 0x665a50, 0x796c60)
hall(box(P0, Q0, P1, Q1), col=TILE, ceil=None, size=1.2, cy=FL + 6.4); passage(-3.6, mid, 5.2, 'u'); passage(-33.0, mid, 5.2, 'u'); shine((P0, Q0, P1, Q1), FL + 6.3, k=0.42, blur=4)
R = room(P0, Q0, P1, Q1, 0, 0, (('u1', mid, 5.2, 2.6, 2.2), ('u0', mid, 5.2, 2.6, 2.2)))
for n in ('v0', 'v1'): paint(R, n, SW, CREAMW)
for n, d in (('u0', 0.62), ('u1', 0.82)): paint(R, n, SW, CREAMW, lune(0, 2 * HP, SW, RW), deep=d)
BAYS_ = [P0 + (P1 - P0) * (i + 0.5) / 7 for i in range(7)]; HOLES = [arch(w - P0, 2.7, SW, FL + 2.7, 1.35, 14) for w in BAYS_]
lunettes(k, (P0, mid), (P1, mid), HP, SW, RW, CREAMW, (HOLES, HOLES), n=8, step=1.6, cheek=0xe2dbc9)
for n in ('v0', 'v1'):
    l = R[n][0]; f_ = abs(l.p(0)[0] - P0) > 0.01
    for i, h in enumerate(HOLES):
        h = Polygon([((l.L - x if f_ else x), max(y, SW)) for x, y in h.exterior.coords]); c = (h.bounds[0] + h.bounds[2]) / 2; w = arch(c, 1.5, FL + 1.75, FL + 2.8, 0.75)
        if (n == 'v0') == (i % 3 != 1): face(k, 'lit render', l, h.difference(w), 2.0, CREAMW); window(k, l, w, 0.4, WHITE_, bars=(3, 4), tone=(0x93a7c4, 0xd3d0dc), glow=1.0)
        else: face(k, 'lit render', l, h, 0.5, [lambda u, v, y: mixed(0x8a5a3c, mixed(0x3f4a38, 0x9fb0a8, min(1, max(0, (y - FL - 2.7) / 0.9))), min(1, max(0, (y - FL - 1.9 - 0.2 * math.sin(u * 2.2)) / 0.4))), 0xd9d2c0][i % 2], 0.0)        # (a photograph of a moor as high as the wall)
def finds(l, s0, s1, o, y, cols, z=0):
    """What was dug up: pots, axes, rings, each with room round it."""
    n = max(2, round((s1 - s0) / 0.55))
    for i in range(n):
        s = s0 + (s1 - s0) * (i + 0.5) / n; q = (i * 7 + z * 5 + n) % 5; c = cols[(i + z) % len(cols)]; p = l.p(s, o)
        if q in (0, 3): r = 0.13 + 0.02 * q; k.lathe('lit render', *p, [(r * 0.55, y), (r, y + 0.16), (r * 0.7, y + 0.28 + 0.03 * q), (r * 0.8, y + 0.33 + 0.03 * q)], c, 8, cap=False)
        elif q == 1: l.block(k, 'lit render', s - 0.17, s + 0.17, o - 0.05, o + 0.03, y, y + 0.1, c)
        elif q == 2: [l.block(k, 'lit render', s + e - 0.03, s + e + 0.03, o - 0.03, o + 0.03, y, y + h, c) for e, h in ((-0.14, 0.2), (0.0, 0.29), (0.14, 0.17))]
        else: k.lathe('lit render', *p, [(0.17, y), (0.17, y + 0.03), (0.09, y + 0.07), (0.0, y + 0.08)], c, 9, cap=False)
BRONZE, CLAY, FLINT = (0x7a6a3a, 0x5f7a60, 0x8f7a44, 0x4f5f4c), (0xa8754a, 0x8f5c3c, 0xb98a5e, 0x6b4a38), (0x8b8f8c, 0x6f7673, 0xa9a79c, 0xc9b99a); EDGE = 0x1f2124
def glass(u0, u1, v0, v1, h, kind, i):
    """A case one walks round: black steel edges, glass, a pale board in its middle with a picture and lines on it, two shelves of finds on both sides, its light in the lid."""
    um, vm = (u0 + u1) / 2, (v0 + v1) / 2; k.box('lit render', u0, u1, v0, v1, FL, FL + 0.22, EDGE, 'b'); k.box('lit render', u0, u1, v0, v1, FL + h - 0.12, FL + h, EDGE, ''); k.box('lit render', u0 + 0.05, u1 - 0.05, v0 + 0.05, v1 - 0.05, FL + 0.22, FL + 0.25, 0xcfcabb, 'b')
    for a in (u0 + 0.03, u1 - 0.03):
        for b in (v0 + 0.03, v1 - 0.03): k.box('lit render', a - 0.03, a + 0.03, b - 0.03, b + 0.03, FL + 0.22, FL + h - 0.12, EDGE, 'tb')
    for a, b, n in (((u0, v0), (u1, v0), (0, -1)), ((u0, v1), (u1, v1), (0, 1)), ((u0, v0), (u0, v1), (-1, 0)), ((u1, v0), (u1, v1), (1, 0))): l = Line(a, b, n); l.sheet(k, 'clear', 0.05, l.L - 0.05, FL + 0.22, FL + h - 0.12, 0x9fb0b0, 0.0)
    k.box('lit render', u0 + 0.25, u1 - 0.25, vm - 0.03, vm + 0.03, FL + 0.25, FL + h - 0.12, 0xe9e6dc, 'tb')
    for g in (-1, 1):
        l = Line((u0 + 0.25, vm + g * 0.03), (u1 - 0.25, vm + g * 0.03), (0, g)); L = l.L; l.sheet(k, 'lit render', L * 0.1, L * 0.45, FL + 1.75, FL + 2.2, (0x8a8478, 0x6f7a6c, 0x9a8a6c)[(i + (g > 0)) % 3], 0.006); [l.sheet(k, 'lit render', L * 0.54, L * (0.9 - 0.07 * (z % 3)), FL + 2.16 - 0.07 * z, FL + 2.18 - 0.07 * z, 0x55524c, 0.006) for z in range(6)]
        for y in (0.75, 1.25): l.block(k, 'clear', 0.0, L, 0.05, (v1 - v0) / 2 - 0.1, FL + y - 0.012, FL + y, 0x9fb8b4, 'iaz'); finds(l, 0.15, L - 0.15, (v1 - v0) * 0.24, FL + y, kind, i + round(y * 2))
        finds(l, 0.1, L - 0.1, (v1 - v0) * 0.26, FL + 0.25, kind, i + 3)
    k.face('lamp', [(u0 + 0.15, v0 + 0.15, FL + h - 0.125), (u1 - 0.15, v0 + 0.15, FL + h - 0.125), (u1 - 0.15, v1 - 0.15, FL + h - 0.125), (u0 + 0.15, v1 - 0.15, FL + h - 0.125)], 0xf4efe0, (0, 0, -1), True); [H.lamps.append((um, vm + g * (v1 - v0) * 0.3, FL + h - 0.25, 0.55)) for g in (-1, 1)]; post(um, vm, (u1 - u0) / 2, (v1 - v0) / 2, FL + h)
for i in range(6):
    u = P0 + 3.0 + 4.42 * i
    for g in (-1, 1): w = 1.35 if (i + (g > 0)) % 3 else 1.0; v = mid + g * 4.15; glass(u - w, u + w, v - 0.65, v + 0.65, 2.45, (FLINT, CLAY, BRONZE)[(i + (g > 0)) % 3], i * 2 + (g > 0))
for i in range(6): u = P0 + 2.6 + 4.55 * i; k.box('lit metal', u - 0.2, u + 0.2, mid - 0.2, mid + 0.2, SW + RW - 0.14, SW + RW - 0.1, 0x3a3c3e, 't'); k.box('lamp', u - 0.1, u + 0.1, mid - 0.1, mid + 0.1, SW + RW - 0.32, SW + RW - 0.14, 0xfff0d6, 't', True); H.lamps.append((u, mid, SW + RW - 0.6, 3.0))

# ---------------------------------------------------------------- the north end: gilt frames over dark wood, then a room painted all round with landscapes
X0, X1, Y0, Y1 = A0 + T_, -33.6, -14.6, 17.6; CN = FL + 4.6; YS = 4.2; BOARD, GREYF, CRM = slab(0x8a4f34, 0x82472e, 0x935739), slab(0x7d7264, 0x736859, 0x867a6b), 0xe9dfc4; PLINTH = 0x7b7d7e
hall(box(X0, Y0, X1, YS), col=BOARD, part='lit wood', ceil=0xdcd8cc, size=1.3, cy=CN); hall(box(X0, YS, X1, Y1), col=GREYF, part='lit wood', ceil=None, size=1.3, cy=CN); shine((X0, Y0, X1, YS), CN, k=0.3, blur=6)
R = room(X0, Y0, X1, Y1, 0, 0, (('u1', mid, 5.2, 2.6, 1.9), ('u1', 13.9, 4.6, 2.4, 1.7)))
for n in ('u0', 'u1', 'v0', 'v1'): paint(R, n, CN, lambda u, v, y: (0x8f9a80 if y < FL + 0.86 else 0x4a605a) if v > YS - 0.05 else 0x7a7c78 if y < FL + 0.2 else CRM, deep=0.62, size=1.4)
for i in range(12):
    for j in range(17):
        u, v = X0 + (X1 - X0) * i / 12, YS + (Y1 - YS) * j / 17; k.face('lit render', [(u, v, CN), (u + (X1 - X0) / 12, v, CN), (u + (X1 - X0) / 12, v + (Y1 - YS) / 17, CN), (u, v + (Y1 - YS) / 17, CN)], lambda u, v, y: mixed(0x8c9c96, 0xc9b5a0, max(0.0, math.sin(u * 0.9 + 1.4 * math.sin(v * 0.5))) * 0.55 + 0.18 * math.sin(v * 1.9 + u)), (0, 0, -1))
k.box('lit render', X0, X1, YS - 0.16, YS + 0.16, CN - 0.5, CN, CRM, 't')
def woods(n, a, b, c0, c1):
    """The dark landscape on a wall of the painted room, from a to b along it, thin rails between its fields."""
    l, s0, _ = R[n]; f_ = abs(l.p(0)[0 if n[0] == 'v' else 1] - s0) > 0.01; a, b = sorted((l.L - (q - s0) if f_ else q - s0) for q in (a, b)); r = ART_R['woods']; paint_(l, (r[0] + r[2] * c0, r[1], r[2] * (c1 - c0), r[3]), a, b, FL + 0.92, CN - 0.1, 0.012, 3.6); m = max(1, round((b - a) / 1.7))
    for i in range(m + 1): s = a + (b - a) * i / m; l.block(k, 'lit wood', max(a, s - 0.045), min(b, s + 0.045), 0, 0.045, FL + 0.9, CN - 0.1, 0x76826c, 'itb')
    for y in (FL + 0.86, CN - 0.1): l.block(k, 'lit wood', a, b, 0, 0.05, y, y + 0.08, 0x8f9a80, 'iab')
woods('u0', YS + 0.2, Y1 - 0.05, 0.0, 0.46); woods('v1', X0 + 0.05, X1 - 0.05, 0.46, 0.78); woods('u1', YS + 0.2, 11.2, 0.78, 1.0); woods('u1', 16.65, Y1 - 0.05, 0.3, 0.33)
spots(k, box(X0, Y0, X1, YS), 3.2, 2.0, y=CN); [H.lamps.append((u, v, CN - 0.7, 2.2)) for u in (-41, -36) for v in (6.4, 11, 15.6)]
l = R['u0'][0]; S_ = lambda v: v - Y0 if abs(l.p(0)[1] - Y0) < 0.01 else l.L - (v - Y0); a, b = sorted((S_(-6.6), S_(0.4))); l.block(k, 'lit wood', a, b, 0, 0.1, FL, FL + 3.4, 0x6a3424, 'ib'); [l.block(k, 'lit wood', a + (b - a) * i / 3 - 0.08, a + (b - a) * i / 3 + 0.08, 0.1, 0.15, FL, FL + 3.4, 0x7d422c, 'ib') for i in range(4)]; l.block(k, 'lit wood', a, b, 0.1, 0.17, FL + 3.28, FL + 3.4, 0x8a4c32, 'ib')
GILT = 0xc79a45
def framed(l, s, w, h, i, y=1.5, o=0.0, by=0.15):
    g_ = sheet(s - w / 2, s + w / 2, FL + y, FL + y + h); band(k, l, g_, by, GILT if i % 4 != 3 else 0x2a2420, o, 0.09, 'lit wood', False); band(k, l, g_, 0.035, 0xe0bd6a, o, 0.105, 'lit metal', False); r = ART_R[('view0', 'view1', 'view3', 'view2')[i % 4]]; q = (w / h) / (r[2] / r[3])
    r = (r[0] + r[2] * (1 - q) / 2, r[1], r[2] * q, r[3]) if q < 1 else (r[0], r[1] + r[3] * (1 - 1 / q) * 0.4, r[2], r[3] / q); paint_(l, r, s - w / 2, s + w / 2, FL + y, FL + y + h, o + 0.05); H.lamps.append((*l.p(s, 1.1), FL + y + h + 0.5, 0.5))
for i, v in enumerate((-5.4, -3.1, -0.8)): framed(l, S_(v), 1.45, 1.75, i, 1.25, 0.1, 0.2)
for i, (v, w, h) in enumerate(((-13.2, 1.1, 1.4), (-11.4, 1.7, 1.2), (-9.4, 1.0, 1.3), (-7.7, 0.8, 1.0), (2.6, 1.3, 1.0))): framed(l, S_(v), w, h, i + 1, 1.5)
l = R['v0'][0]; [framed(l, 1.6 + 2.2 * i, w, h, i + 2, 1.6) for i, (w, h) in enumerate(((1.2, 0.9), (1.4, 1.7), (1.4, 1.7), (1.0, 1.3)))]
l = R['u1'][0]; S1 = lambda v: v - Y0 if abs(l.p(0)[1] - Y0) < 0.01 else l.L - (v - Y0); [framed(l, S1(v), w, h, i, 1.6) for i, (v, w, h) in enumerate(((-3.6, 1.0, 1.3), (-1.8, 1.6, 1.2), (0.3, 1.2, 1.5), (2.4, 1.0, 1.0)))]
def chest(u, v, turn=0):
    """A bow-fronted chest of drawers under a marble top on its grey plinth."""
    k.box('lit render', u - 0.9, u + 0.9, v - 1.3, v + 1.3, FL, FL + 0.18, PLINTH, 'b'); P = lambda e, y: [(u + 0.32 * e * (1 + 0.12 * math.cos(math.pi * z / 3)) * 1, v + 0.72 * z / 3) for z in range(-3, 4)]
    for y0, y1, c in ((0.32, 0.56, 0x7a3a26), (0.57, 0.81, 0x84412a), (0.82, 1.04, 0x7a3a26)): k.box('lit wood', u - 0.34, u + 0.34, v - 0.7, v + 0.7, FL + y0, FL + y1, c, ''); [k.box('lit metal', u + e * 0.35 - 0.015, u + e * 0.35 + 0.015, v + z - 0.12, v + z + 0.12, FL + y0 + 0.09, FL + y0 + 0.13, GILT, '') for e in (-1, 1) for z in (-0.36, 0.36)]
    for a in (-1, 1): [k.box('lit wood', u + a * 0.3 - 0.04, u + a * 0.3 + 0.04, v + b * 0.62 - 0.04, v + b * 0.62 + 0.04, FL + 0.18, FL + 0.33, 0x5a2a1c, 'tb') for b in (-1, 1)]
    k.box('lit marble', u - 0.38, u + 0.38, v - 0.76, v + 0.76, FL + 1.04, FL + 1.09, 0xd9cfc2, 'b'); post(u, v, 0.9, 1.3, FL + 1.3)
chest(-41.2, -10.6); chest(-35.0, -12.9)
def silver(u, v, m):
    """Plates and tankards of silver on red steps under a rail."""
    k.box('lit render', u - 0.75, u + 0.75, v - m - 0.3, v + m + 0.3, FL, FL + 0.16, PLINTH, 'b')
    for i, (d, h) in enumerate(((0.55, 0.45), (0.2, 0.8), (-0.15, 1.15))):
        k.box('lit render', u - 0.6, u + d, v - m, v + m, FL + 0.16, FL + h, 0xb3261f, 'b')
        for j in range(4): z = v - m + 2 * m * (j + 0.5) / 4; k.lathe('lit metal', u + d - 0.17, z, [(0.09, FL + h), (0.09, FL + h + 0.16), (0.06, FL + h + 0.2), (0.0, FL + h + 0.24)] if (i + j) % 2 else [(0.05, FL + h), (0.17, FL + h + 0.05), (0.19, FL + h + 0.06), (0.0, FL + h + 0.065)], 0xd3d6d8, 9, cap=False)
    post(u, v, 0.75, m + 0.3, FL + 1.3)
silver(X0 + 1.0, -13.0, 0.9); silver(-34.7, -1.2, 1.1)
u, v = X0 + 0.55, 1.9; k.box('lit wood', u - 0.35, u + 0.35, v - 0.8, v + 0.8, FL, FL + 1.0, 0x5f2f26, 'b'); k.box('lit wood', u - 0.3, u + 0.24, v - 0.72, v + 0.72, FL + 1.0, FL + 2.1, 0x46322c, 'b'); k.box('lit wood', u - 0.38, u + 0.4, v - 0.85, v + 0.85, FL + 2.1, FL + 2.2, 0x5f2f26, ''); post(u, v, 0.4, 0.85, FL + 2.3)
for z in (-0.4, 0.4): k.box('lit wood', u + 0.35, u + 0.38, v + z - 0.3, v + z + 0.3, FL + 0.12, FL + 0.88, 0x8c3a2e, 'b'); k.box('lit wood', u + 0.24, u + 0.27, v + z - 0.27, v + z + 0.27, FL + 1.1, FL + 2.0, 0x6a4a3c, 'b'); [k.box('lit render', u + 0.385, u + 0.39, v + z + a - 0.05, v + z + a + 0.05, FL + 0.5 + b - 0.05, FL + 0.5 + b + 0.05, c, 'b') for a, b, c in ((0, 0, 0xd9b04a), (0.1, 0.1, 0x9fb05f), (-0.1, 0.1, 0x9fb05f), (0, 0.17, 0xc9543a), (0, -0.16, 0x9fb05f))]
# the painted room: a table laid under white cloth, chairs of pale birch, a white tiled stove, a long clock
u, v = -41.0, 9.6; k.face(ART, [(u - 1.9, v - 2.6, FL + 0.012), (u + 1.9, v - 2.6, FL + 0.012), (u + 1.9, v + 2.6, FL + 0.012), (u - 1.9, v + 2.6, FL + 0.012)], parts.PAINT, (0, 0, 1), uv=[uv_(ART_R['cloth'], *q) for q in ((0, 0), (0, 1), (1, 1), (1, 0))]); k.lathe('lit render', u, v, [(1.0, FL + 0.12), (0.92, FL + 0.4), (0.9, FL + 0.74), (0.0, FL + 0.75)], 0xf2efe8, 18, cap=False); [k.lathe('lit render', u + 0.62 * math.cos(z), v + 0.62 * math.sin(z), [(0.15, FL + 0.755), (0.15, FL + 0.77), (0.0, FL + 0.765)], 0xb9c4d6, 8, cap=False) for z in (0.4, 1.7, 2.9, 4.2, 5.4)]; [k.lathe('lit render', u + a, v + b, [(0.04, FL + 0.75), (0.02, FL + 1.0), (0.0, FL + 1.02)], 0xf4e8c8, 6, cap=False) for a, b in ((0.1, 0.1), (-0.12, 0.0))]
for z in (0.0, 1.26, 2.5, 3.8, 5.0): chair(k, u + 1.35 * math.cos(z), v + 1.35 * math.sin(z), (-math.cos(z), -math.sin(z)), 0xd3a865)
post(u, v, 1.5, 1.5, FL + 1.2); u, v = X0 + 0.6, 15.6
for y0, y1, r in ((0, 0.35, 0.62), (0.35, 1.3, 0.54), (1.3, 1.42, 0.64), (1.42, 3.3, 0.46), (3.3, 3.5, 0.6)): k.lathe('lit glazed', u, v, [(r, FL + y0), (r, FL + y1), (0.0, FL + y1)], 0xeef0f0, 14, cap=False)
for i in range(6): k.lathe('lit render', u, v, [(0.468, FL + 1.55 + 0.3 * i), (0.468, FL + 1.62 + 0.3 * i)], 0x7f97b8, 14, cap=False)
post(u, v, 0.65, 0.65, FL + 4); u, v = -38.6, Y1 - 0.35; k.box('lit wood', u - 0.24, u + 0.24, v - 0.2, v + 0.2, FL, FL + 1.55, 0xc9a93f, 'b'); k.box('lit wood', u - 0.3, u + 0.3, v - 0.22, v + 0.22, FL + 1.55, FL + 2.15, 0xb8962f, 'b'); dial(k, Line((u - 0.3, v - 0.22), (u + 0.3, v - 0.22), (0, -1)), 0.3, FL + 1.85, 0.21, 0.01, (10, 9), 0xf0ead8, 0x4a3a20, False); post(u, v, 0.3, 0.25, FL + 2.3)
chest(-34.7, 8.4)

# ---------------------------------------------------------------- the rooms behind the yard: white wall cases with round-headed niches, cream walls, red-brown boards
Z0, Z1, K0, K1 = -32.4, -4.4, 10.4, 17.6; CR_ = FL + 4.3; WHT = 0xe9e8e2
hall(box(Z0, K0, Z1, K1), col=BOARD, part='lit wood', ceil=0xe4e0d6, size=1.3, cy=CR_); passage(-33.0, 13.9, 4.6, 'u'); passage(-3.6, 13.9, 4.6, 'u'); shine((Z0, K0, Z1, K1), CR_, k=0.32, blur=6)
R = room(Z0, K0, Z1, K1, 0, 0, (('u0', 13.9, 4.6, 2.4, 1.55), ('u1', 13.9, 4.6, 2.4, 1.55)))
low_ = lambda u, v, y: 0x7a7c78 if y < FL + 0.2 else CRM
for n, d in (('u0', 0.62), ('u1', 0.82), ('v0', 0.4)): paint(R, n, CR_, low_, deep=d)
Lw = Z1 - Z0; W2 = [arch(1.9 + 4.85 * i, 1.5, FL + 1.5, FL + 3.0, 0.5) for i in range(6)]; l, mir = paint(R, 'v1', CR_, low_, None, W2)
for i, w in enumerate(W2): window(k, l, mir(w), 0.5, 0x5a4334, bars=(3, 5), bar=0x5a4334, tone=(0x93a7c4, 0xd3d0dc), glow=0.8); s = 4.3 + 4.85 * i; framed(l, l.L - s if abs(l.p(0)[0] - Z0) > 0.01 else s, 0.95, 1.2, i, 1.6, 0, 0.12) if s < l.L - 0.8 else None
l = R['v0'][0]
for i in range(8):                                                          # (along the yard's wall: the white cases with their niches, glass and china in them)
    s0, s1 = 1.0 + 3.25 * i, 1.0 + 3.25 * (i + 1); l.block(k, 'lit render', s0, s1, 0, 0.5, FL, FL + 0.75, WHT, 'ib'); l.block(k, 'lit render', s0 + 0.3, s1 - 0.3, 0.5, 0.53, FL + 0.2, FL + 0.58, dim(WHT, 1.03), 'ib'); l.block(k, 'lit render', s0 - 0.09, s0 + 0.09, 0, 0.5, FL + 0.75, FL + 2.75, WHT, 'ib'); l.block(k, 'lit render', s0, s1, 0, 0.55, FL + 2.75, FL + 3.05, WHT, 'i'); l.sheet(k, 'lit render', s0, s1, FL + 0.75, FL + 2.75, 0xd6dcd8, 0.03)
    n_ = arch((s0 + s1) / 2, 1.1, FL + 1.0, FL + 2.0, 0.55); face(k, 'lit render', l, n_, 2.0, 0xb9c6c4, 0.036); l.sheet(k, 'clear', s0 + 0.1, s1 - 0.1, FL + 0.78, FL + 2.72, 0x9fb0b0, 0.49); k.face('lamp', [l.P(s0 + 0.15, 0.4, FL + 2.74), l.P(s1 - 0.15, 0.4, FL + 2.74), l.P(s1 - 0.15, 0.28, FL + 2.74), l.P(s0 + 0.15, 0.28, FL + 2.74)], 0xfff4e0, (0, 0, -1), True); H.lamps.append((*l.p((s0 + s1) / 2, 0.75), FL + 2.6, 0.9))
    for y in (0.76, 1.3, 1.85): l.block(k, 'clear', s0 + 0.1, s1 - 0.1, 0.05, 0.4, FL + y - 0.012, FL + y, 0x9fb8b4, 'iaz') if y > 1 else None; finds(l, s0 + 0.2, s1 - 0.2, 0.24, FL + y, ((0x5f9a6a, 0xe9ecee, 0x8fb8c0), (0xe9ecee, 0x7f97c0, 0xf4f1ea), (0xb8683a, 0x3a3230, 0xd9d2c0))[(i + round(y * 2)) % 3], i + round(y * 3))
l.block(k, 'lit render', 0.91, 27.09, 0, 0.6, FL + 3.05, FL + 3.12, dim(WHT, 1.04), 'i'); post(*l.p(14.0, 0.28), 13.1, 0.3, FL + 3.1); spots(k, box(Z0, K0, Z1, K1), 3.1, 1.7, y=CR_)

# ---------------------------------------------------------------- the church hall: five bays of a cream ribbed vault, the cross over its carved beam, the figures under their red-brown roofs
C0, C1 = -1.6, 48.6; HC = (E1 - E0) / 2; SC, RC = FL + 3.5, 6.5; CRV, RIBC = 0xeee4c6, 0xd9caa2; BL = (C1 - C0) / 5
hall(box(E0, C0, E1, C1), col=TILE, ceil=None, size=1.2, cy=SC + RC); passage(M_, -2.0, 5.2, 'v'); hall(box(B0, VD - 1.8, E0 + 0.05, VD + 1.8), col=GREYS, ceil=None, size=1.0, cy=FL + 4); shine((E0, C0, E1, C1), SC + RC - 0.5, k=0.42, blur=4)
R = room(E0, C0, E1, C1, 0, 0, (('v0', M_, 5.2, 2.6, 2.2), ('u0', 13.9, 4.6, 2.4, 1.7), ('u0', VD, 3.6, 2.1, 0.8)))
def pt(t): c = 0.3; return math.sqrt(max(0.0, 1 - ((abs(t) + c) / (1 + c)) ** 2)) / math.sqrt(1 - (c / (1 + c)) ** 2)      # (a pointed arch's height over its foot, 0 to 1)
NP = 9; TS = [math.sin(math.pi / 2 * i / NP) for i in range(NP + 1)]; wallarch = lambda c, h=1.0: [(c + BL / 2 * t, SC + RC * h * pt(t)) for t in [-q for q in TS[::-1]] + TS[1:]]
low2 = lambda u, v, y: 0x9d9280 if y < FL + 0.35 else CRV
for n in ('u0', 'u1'):
    l = R[n][0]; ex = unary_union([Polygon(wallarch(BL * (i + 0.5))) for i in range(5)]); W3 = []
    for i in range(5):
        c = BL * (i + 0.5); f_ = abs(l.p(0)[1] - C0) > 0.01; v_ = C0 + (l.L - c if f_ else c)
        if n == 'u1' or v_ > 18.5: W3 += [arch(c + e * 1.55, 1.35, FL + 4.6, FL + 6.7, 1.1, 10, True) for e in (-1, 1)]
    paint({n: R[n]}, n, SC, low2, ex.difference(unary_union(W3)) if W3 else ex, deep=0.82, size=2.0)
    for w in W3: window(k, l, w, 0.55, WHITE_, bars=(2, 7), tone=(0x93a7c4, 0xd9d4d0), glow=1.2)
endarch = Polygon([(HC + HC * t, SC + RC * pt(t)) for t in [-q for q in TS[::-1]] + TS[1:]])
for n in ('v0', 'v1'): paint(R, n, SC, low2, endarch, size=2.0)
for i in range(5):
    m = C0 + BL * (i + 0.5); at = lambda x, z: (M_ + HC * x, m + BL / 2 * z, SC + RC * pt(min(abs(x), abs(z))))
    for t0, t1 in zip(TS, TS[1:]):
        for g in (-1, 1):
            for h in (-1, 1):
                for A, B in (((lambda t, w: (g * t, h * w)), 0), ((lambda t, w: (g * w, h * t)), 1)):
                    P = [at(*A(t0, t0)), at(*A(t0, 1)), at(*A(t1, 1)), at(*A(t1, t1))]; k.face('lit render', P, CRV, (0, 0, -1))
    r_ = lambda P, w: [k.bar('lit render', a, b, w, 0.13, RIBC, 'az') for a, b in zip(P, P[1:])]; dn = lambda q: (q[0], q[1], q[2] - 0.045)
    for g in (-1, 1): r_([dn(at(t, g * t)) for t in [-q for q in TS[::-1]] + TS[1:]], 0.15)
    r_([dn((M_ + HC * t, m - BL / 2 + (0.09 if i == 0 else 0), SC + RC * pt(t))) for t in [-q for q in TS[::-1]] + TS[1:]], 0.2)
    k.lathe('lit render', M_, m, [(0.0, SC + RC - 0.2), (0.24, SC + RC - 0.17), (0.3, SC + RC - 0.03)], RIBC, 10, cap=False)
    H.lamps.append((M_, m, SC + 3.4, 8.0)); [H.lamps.append((M_ + e * 5.6, m, FL + 3.4, 1.6)) for e in (-1, 1)]
    if i:
        for e in (-1, 1): pier(k, M_ + e * (HC - 0.16), m - BL / 2, 0.16, 0.24, FL, SC + 0.05, RIBC, cap=RIBC, foot=0.3, crown=0.25)
NAVY, REDR, POST_ = 0x24335f, 0x7a3a2c, 0x23221f; WOODS = (0x9a6b3f, 0x7f5432, 0xb08a58, 0x8a6a4a)
def shrine(u, v0, v1, g, i):
    """What stands under one red-brown roof on black posts: a blue base with a pane along it, carved figures, an altar cabinet of gilt fields. g: which side the way is on."""
    a, b = u - 0.85, u + 0.85; k.box('lit render', a, b, v0, v1, FL, FL + 0.3, POST_, 'b'); k.box('lit render', a + 0.05, b - 0.05, v0 + 0.05, v1 - 0.05, FL + 0.3, FL + 0.75, NAVY, 'b'); k.box('lit render', a - 0.15, b + 0.15, v0 - 0.1, v1 + 0.1, FL + 2.75, FL + 2.87, REDR, ''); k.box('lit render', u - 0.03, u + 0.03, v0 + 0.1, v1 - 0.1, FL + 0.75, FL + 2.6, (NAVY, 0xd9a52c)[i % 4 == 1], 'b')
    for v in (v0 + 0.05, (v0 + v1) / 2, v1 - 0.05): [k.box('lit render', x - 0.035, x + 0.035, v - 0.035, v + 0.035, FL, FL + 2.75, POST_, 'tb') for x in (a, b)]
    for x in (a, b): k.box('lamp', x - 0.03, x + 0.03, v0 + 0.1, v1 - 0.1, FL + 2.7, FL + 2.745, 0xffe9c0, 't', True); k.face('clear', [(x, v0, FL + 0.3), (x, v1, FL + 0.3), (x, v1, FL + 1.1), (x, v0, FL + 1.1)], 0x9fb0b0, (1 if x > u else -1, 0, 0))
    n = max(3, round((v1 - v0) / 0.95))
    for e in (-1, 1):
        for j in range(n):
            v = v0 + (v1 - v0) * (j + 0.5) / n; h = 0.95 + 0.3 * ((i * 3 + j * 5 + (e > 0)) % 4) / 3; y = FL + 0.75 + 0.18 * ((j + i) % 3)
            if (j + i + (e > 0)) % 4 == 2:                                  # (an altar cabinet: its middle and two wings)
                l = Line((u + e * 0.2, v - 0.42), (u + e * 0.2, v + 0.42), (e, 0)); l.block(k, 'lit wood', 0, l.L, -0.08, 0, y, y + 1.3, 0x5a3a26, 'b'); paint_(l, ART_R['altar'], 0, l.L, y + 0.02, y + 1.0, 0.012, 1.0); l.block(k, 'lit metal', 0.1, l.L - 0.1, -0.05, 0.0, y + 1.02, y + 1.3, GILT, ''); l.block(k, 'lit wood', -0.03, l.L + 0.03, -0.08, 0.04, y + 1.3, y + 1.36, 0x5a3a26, '')
            else: k.box('lit render', u + e * 0.42 - 0.2, u + e * 0.42 + 0.2, v - 0.2, v + 0.2, FL + 0.75, y + 0.02, NAVY, 'b'); saint(k, u + e * 0.42, v, y + 0.02, h, (e, 0), WOODS[(i + j * 3) % 4], 'lit wood', (i + j) % 2 == 0)
    [H.lamps.append((u + e * 0.8, v, FL + 2.5, 0.7)) for e in (-1, 1) for v in (v0 + (v1 - v0) * 0.25, v0 + (v1 - v0) * 0.75)]; post(u, (v0 + v1) / 2, 0.95, (v1 - v0) / 2 + 0.05, FL + 2.9)
for i, v in enumerate((2.0, 7.0, 12.0, 17.0, 22.0, 27.0, 32.0, 37.0)): shrine(M_ + 4.7, v, v + 3.9, -1, i)
for i, v in enumerate((3.0, 20.6, 25.6, 30.6)): shrine(M_ - 4.9, v, v + 3.9, 1, i + 3)
YR = FL + 4.35; VR = C0 + BL * 4                                            # (the carved beam across the hall, the cross hanging over it)
for y0, y1 in ((0, 0.12), (0.62, 0.74)): k.box('lit wood', E0, E1, VR - 0.08, VR + 0.08, YR + y0, YR + y1, 0x5f4632, '')
n = 34; [k.box('lit wood', E0 + (E1 - E0) * i / n - 0.05, E0 + (E1 - E0) * i / n + 0.05, VR - 0.04, VR + 0.04, YR + 0.12, YR + 0.62, 0x6a4e38, 'tb') for i in range(1, n)]; [k.box('lit wood', E0 + (E1 - E0) * (i + 0.5) / n - 0.11, E0 + (E1 - E0) * (i + 0.5) / n + 0.11, VR - 0.03, VR + 0.03, YR + 0.27, YR + 0.47, (0x8a6a3c, 0x7a3a2c)[i % 2], '') for i in range(n)]
k.box('lit wood', M_ - 0.09, M_ + 0.09, VR - 0.07, VR + 0.07, YR + 0.95, YR + 3.0, 0x9a5a30, ''); k.box('lit wood', M_ - 0.75, M_ + 0.75, VR - 0.07, VR + 0.07, YR + 2.25, YR + 2.43, 0x9a5a30, ''); [k.lathe('lit metal', M_ + x, VR - 0.09, [(0.0, YR + y - 0.09), (0.09, YR + y), (0.0, YR + y + 0.09)], 0xc99a48, 8, cap=False) for x, y in ((0, 3.0), (-0.75, 2.34), (0.75, 2.34), (0, 0.97))]; k.bar('lit metal', (M_, VR, YR + 3.0), (M_, VR, SC + RC - 0.3), 0.015, 0.015, POST_, 'az'); H.lamps.append((M_, VR - 2.0, YR + 2.2, 2.0))
l = R['v1'][0]                                                              # (leaves out of old books, lit from behind; two bells)
for i in range(5):
    for j in range(4): s, y = l.L / 2 - 1.9 + 0.76 * i, FL + 0.9 + 0.72 * j; l.block(k, 'lit render', s - 0.34, s + 0.42, 0.02, 0.06, y - 0.05, y + 0.67, POST_, 'ib'); paint_(l, ART_R[f'leaf{(i * 2 + j) % 3}'], s - 0.19, s + 0.27, y - 0.01, y + 0.63, 0.066, 1.0, True)
for g in (-1, 1): u, v = M_ + g * 4.9, 45.9; k.lathe('lit metal', u, v, [(0.55, FL + 0.7), (0.5, FL + 0.8), (0.36, FL + 1.25), (0.26, FL + 1.55), (0.0, FL + 1.6)], (0x5f7a60, 0x8f7a44)[(g + 1) // 2], 12, cap=False) if g > 0 else None; (k.box('lit wood', u - 0.75, u + 0.75, v - 0.75, v + 0.75, FL, FL + 0.6, POST_), post(u, v, 0.75, 0.75, FL + 1.8)) if g > 0 else None
end(power=1.0, sky=(0.46, 0.5, 0.6))
