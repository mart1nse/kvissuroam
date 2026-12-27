"""The National Opera from inside: in from the garden under the portico, through the lobby, down the middle of the stalls, over the orchestra pit by a ramp onto the stage, and
out by the scene dock to the side street. The opera's own technical figures (13 Oct 2025) are kept: the proscenium 12.45 by 9.9 m, the stage 24.7 m wide and 25.9 deep, its
edge 2.15 m before the curtain, the pit 16.05 by 5 m. How it lies follows the house's own floor plan (opera.lv): the lobby along the front, stairs up to the dress circle and to the
balconies on both hands, the stalls half round behind, three boxes on each side of them. How the hall looks follows photographs: ivory and pale green fronts with gilt
figures, their lamps under them, boxes with columns and red velvet beside the stage, the gilt frame with its round corners, brown gold leaves climbing beside it, heads in
medallions over it, a ceiling of framed fields. The game's own: the way down the middle (the real one has a stair to the cafe there and doors beside it), the ramp over the
pit, the door 2.6 m wide where the real one is 1.9. Guessed: the lobby's walls and lamps, the scene dock as a gate in the side wing, the birch wood on the stage.

    CITY=riga /tmp/bv/bin/python tools/riga/blender/operain.py"""
from inside import *
parts.hold(0.35)

M, F0, ST = 11.15, 6.1, 6.9; CV, RG = -12.6, 9.2; PIT0, PIT1, APRON, PRO, BACK = -21.4, -26.4, -26.4, -28.55, -55.9; DOCK = -46.1; IV, RED, REDD, NIGHT = 0xf3ead6, 0x98303c, 0x66202c, 0x3a3450; WALL, SAGE, DEEP, OCHRE, DARKW = 0xe3dcc0, 0xc3ccb8, 0x7d8a7c, 0xe8d9b2, 0x5e3c2c
def shoe(r, n=16, v1=PRO):
    """The hall's horseshoe, r from its middle line: up one side, round the back, down the other."""
    return [(M + r, v1), (M + r, (v1 + CV) / 2), *[(M + r * math.cos(math.pi * i / n), CV + r * math.sin(math.pi * i / n)) for i in range(n + 1)], (M - r, (v1 + CV) / 2), (M - r, v1)]


FOY = box(-1.9, 0.0, 24.2, 7.1).union(box(2.4, 7.0, 20.0, 10.9)); PASS = box(M - 2.2, CV + RG - 0.4, M + 2.2, 0.1); SHOE = Polygon(shoe(RG)); ARCH = box(M - 6.22, PRO - 1.2, M + 6.22, PRO + 0.1); STAGE = box(-1.9, BACK, 24.2, PRO - 1.1); DK = box(24.1, DOCK - 2.3, 30.5, DOCK + 2.3)
STAIRS = [(g, a, b) for g in (-1, 1) for a, b in ((2.9, 7.2), (8.4, 12.6))]; ALC = [box(*(sorted((M + g * a, M + g * b))[0], -2.5), *(sorted((M + g * a, M + g * b))[1], 0.1)) for g, a, b in STAIRS]
IN = unary_union([FOY, PASS, SHOE, ARCH, STAGE, DK, *ALC]).simplify(0.01); start('opera', (945.0, 232.0), 151.9, list(IN.exterior.coords[:-1]), F0, 21.0, 21.0); k = kit('in')
print('ground', [round(land(*p), 2) for p in ((M, 15.2), (33.5, DOCK))])
door_ = way('garden', (M + 0.05, 10.9), 2.6, 1.8, 2.4, head=3.9, spring=3.9, part='lit render', col=IV, seen=0.4)
gate = way('stage', (30.5, DOCK), 3.4, 0.7, 2.4, head=3.4, floor=5.8, part='lit paint', col=0xd8d2c6, seen=0.3)

# ---------------------------------------------------------------- floors: foyer and stalls level, the ramp over the pit, the stage, its dock down to the street
RAMP = box(M - 2.3, APRON, M + 2.3, -19.4); up = lambda u, v: F0 + (ST - F0) * (-19.4 - v) / 7.0; down = lambda u, v: ST - (ST - 5.8) * (u - 24.1) / 6.4
hall(RAMP, 'lit boards', WOODL, ceil=None, plane=up, size=1.2)
hall(DK, 'lit boards', 0x8d7f78, ceil=None, plane=down, size=1.4)
with level(ST, 21.0): hall(unary_union([SHOE.intersection(box(-9, -99, 99, APRON)), ARCH, STAGE]), 'lit boards', lambda i, j: dim(0x6b5a58, 0.95 + 0.1 * rnd.random()), ceil=None, size=1.7)
PITS = box(M - 8.03, PIT1, M + 8.03, PIT0).difference(RAMP)
artfloor(k, FOY.union(PASS), F0, 'mosaic', 1.7, 0xdcd4cc)
tiles(k, 'lit boards', SHOE.intersection(box(-9, APRON, 99, 99)).difference(RAMP).difference(PITS), F0, 1.5, cells(1.5, (0x9a6e48, 0x8c6240)), 1); rug(k, M - 1.1, M + 1.1, -19.4, 6.0, F0, 0x8f2438)

# ---------------------------------------------------------------- the walls
X = [M + 0.05 + 3.35 * (i - 2) for i in range(5)]; WINS = [(x, 10.9, 1.9, F0 + 0.1, 9.7, dict(rise=0, lights=2, plain=True)) for i, x in enumerate(X) if i != 2]
AT = lambda l: l.p(l.L / 2)
def top(l):
    u, v = AT(l)
    if u > 24.3: return 10.0
    if v > -0.05: return 10.3
    if v > -3.85 and abs(u - M) > 2.5: return 9.3
    return (8.93 if v > PRO + 0.05 else 16.8 if v > PRO - 1.1 else 21.0) if v < CV + RG - 0.6 else 8.9
def tint(l): v = AT(l)[1]; return WALL if v > -3.6 else DEEP if v > PRO + 0.05 else SAGE if v > PRO - 1.1 else NIGHT
from collections import defaultdict
G_ = H.G; groups = defaultdict(list)
for l in G_:
    if abs(l.a[1] - PRO) > 0.05 or abs(l.b[1] - PRO) > 0.05: groups[tint(l)].append(l)                                    # (the wall round the stage is laid by itself)
for col, ls in groups.items():                                              # (each part of the house in its own colour)
    H.G = ls; own = [w for w in WINS if col == WALL]; doors_ = [((M + 0.05, 10.9), door_)] if col == WALL else [((30.5, DOCK), gate)] if col == NIGHT else []
    walls_(k, own, top, 'lit render', col, base=(1.2, 'lit wood', {WALL: 0xcdbd9c, DEEP: DARKW, SAGE: SAGE, NIGHT: 0x2e2a40}[col]), holes=doors_, y0=5.6, size=2.4, case=('lit paint', GILT) if own else None, deep=0.5)
H.G = G_
tiles(k, 'lit render', FOY, 10.3, 2.2, 0xfaf4ea, -1); tiles(k, 'lit render', PASS, 8.9, 2.2, 0xfaf4ea, -1); tiles(k, 'lit render', DK, 10.0, 2.2, 0xcfc8cc, -1); [tiles(k, 'lit render', q, 9.3, 2.2, 0xfaf4ea, -1) for q in ALC]

# ---------------------------------------------------------------- the lobby: pillars, a stair up on each hand to the dress circle and to the balconies, green silk, mirrors, lustres
back = line((24.2, 0.0), (-1.9, 0.0), (0, 1)); SP, RI = 7.75, 0.95; holes = [(back.at(M, 0), 4.4)] + [(back.at(M + g * (a + b) / 2, 0), b - a) for g, a, b in STAIRS]
plate(k, back, box(0, SP, back.L, 10.3).difference(unary_union([Polygon(pts(s, w, SP - 1, SP, RI)) for s, w in holes])), 'lit render', WALL, 2.2)
for s, w in holes:
    P = pts(s, w, F0 + 0.02, SP, RI); reveal(k, back, P, -0.3, 0.0, 'lit render', IV); artarch(k, back, P, 0.24, 0.05, 'egg'); back.block(k, 'lit paint', s - 0.22, s + 0.22, 0.02, 0.16, SP + RI - 0.05, SP + RI + 0.5, GILT, 'i')
for u in (M - 6.6, M - 3.4, M + 3.5, M + 6.7):
    k.lathe('lit render', u, 6.6, [(0.44, F0), (0.44, F0 + 0.35), (0.36, F0 + 0.45), (0.33, F0 + 1.2), (0.29, 9.3)], 0xb98a80, 12, cap=False); k.lathe('lit paint', u, 6.6, [(0.3, 9.28), (0.34, 9.36), (0.31, 9.42), (0.46, 9.85)], GILT, 10, cap=False); k.box('lit paint', u - 0.48, u + 0.48, 6.12, 7.08, 9.85, 10.0, GILT, ''); post(u, 6.6, 0.42, 0.42, 10.0)
k.box('lit render', 2.4, 20.0, 6.3, 6.9, 9.99, 10.29, 0xeee2cf, 't')
for l in H.G:                                                               # (the cornice all round, and flat pillars where the front steps out)
    if AT(l)[1] > -0.05 and l.L > 0.3: artband(k, l, 0, l.L, 9.6, 10.29, 'stucco', 0.06)
artband(k, back, 0, back.L, 9.6, 10.29, 'stucco', 0.06)
for g, a, b in STAIRS:
    u0, u1 = sorted((M + g * a, M + g * b)); n = 9
    for i in range(n): v1 = 1.0 - 0.27 * i; k.box('lit slabs', u0 - (0.25 if i < 4 else 0), u1 + (0.25 if i < 4 else 0), v1 - 0.27 if i < n - 1 else -2.5, v1, F0, F0 + 0.15 * (i + 1), 0xe9dfd2, 'ba' if i else 'b')
    y = F0 + 0.15 * n
    for i in range(n): v1 = 1.0 - 0.27 * i; h = F0 + 0.15 * (i + 1) + 0.006; e = v1 - 0.27 if i < n - 1 else -2.4; k.face('lit render', [((u0 + u1) / 2 - 1.1, v1 + 0.006, h), ((u0 + u1) / 2 + 1.1, v1 + 0.006, h), ((u0 + u1) / 2 + 1.1, e, h), ((u0 + u1) / 2 - 1.1, e, h)], RED, (0, 0, 1)); k.face('lit render', [((u0 + u1) / 2 - 1.1, v1 + 0.006, h - 0.15), ((u0 + u1) / 2 + 1.1, v1 + 0.006, h - 0.15), ((u0 + u1) / 2 + 1.1, v1 + 0.006, h), ((u0 + u1) / 2 - 1.1, v1 + 0.006, h)], dim(RED, 0.8), (0, 1, 0))
    post((u0 + u1) / 2, -0.75, (u1 - u0) / 2 + 0.25, 1.75, F0 + 1.4); end = line((u1, -2.5), (u0, -2.5), (0, 1)); c = end.L / 2
    end.block(k, 'lit paint', c - 1.12, c + 1.12, 0, 0.1, y, y + 1.92, GILT, 'i'); end.block(k, 'lit wood', c - 1.0, c + 1.0, 0.1, 0.13, y, y + 1.82, 0x7c4a34, 'i')
    for e in (-1, 1): [end.block(k, 'lit wood', *sorted((c + e * 0.1, c + e * 0.88)), 0.13, 0.16, y + 1.82 * z0, y + 1.82 * z1, 0x95603f, 'i') for z0, z1 in ((0.06, 0.36), (0.44, 0.94))]; end.block(k, 'lit paint', c + e * 0.05 - 0.02, c + e * 0.05 + 0.02, 0.13, 0.22, y + 0.75, y + 0.95, GILT, 'i')
    for x in (u0 + 0.12, u1 - 0.12):                                        # (rails of brass on turned posts)
        for i in (0, 3, 6, 8): v1 = 0.86 - 0.27 * i; k.lathe('lit paint', x, v1, [(0.06, F0 + 0.15 * (i + 1)), (0.03, F0 + 0.15 * (i + 1) + 0.25), (0.045, F0 + 0.15 * (i + 1) + 0.85)], GILT, 6, cap=False)
        k.bar('lit paint', (x, 0.95, F0 + 0.98), (x, -1.3, F0 + 2.23), 0.07, 0.06, GILT)
    H.lamps.append(((u0 + u1) / 2, -1.0, 8.4, 1.6)); k.lathe('lamp', (u0 + u1) / 2, -1.0, [(0.02, 8.45), (0.16, 8.55), (0.2, 8.75), (0.08, 8.95)], 0xffedc8, 8, cap=False); k.lathe('lit paint', (u0 + u1) / 2, -1.0, [(0.1, 8.95), (0.03, 9.0), (0.03, 9.3)], GILT, 6, cap=False)
def sconce(l, s, y, col=GILT):
    """A gilt arm with two lamps on a wall."""
    l.block(k, 'lit paint', s - 0.07, s + 0.07, 0, 0.05, y - 0.25, y + 0.2, col, 'i')
    for e in (-1, 1): k.bar('lit paint', l.P(s, 0.05, y - 0.1), l.P(s + e * 0.17, 0.2, y), 0.03, 0.03, col); k.lathe('lamp', *l.p(s + e * 0.17, 0.2), [(0.03, y), (0.075, y + 0.1), (0.05, y + 0.24)], 0xffe9bc, 6, cap=False)
    H.lamps.append((*l.p(s, 0.3), y + 0.15, 0.45))
for u in (M - 7.8, M - 2.55, M + 2.55, M + 7.8): sconce(back, back.at(u, 0), F0 + 2.3)
SILK = 0x8fae8a
for a, b, N in (((-1.9, 0.0), (-1.9, 7.1), (1, 0)), ((24.2, 7.1), (24.2, 0.0), (-1, 0))):      # (the lobby's ends: silk in gilt frames, a mirror over a settee)
    l = line(a, b, N); c = l.L / 2
    for s, w in ((c - 2.35, 1.5), (c, 2.6), (c + 2.35, 1.5)): artwall(k, l, box(s - w / 2, F0 + 1.45, s + w / 2, 9.35), 'damask', 0.9, 0.02, col=SILK); artarch(k, l, [(s - w / 2, F0 + 1.45), (s - w / 2, 9.35), (s + w / 2, 9.35), (s + w / 2, F0 + 1.45)], 0.1, 0.05, 'egg', out=False); l.block(k, 'lit paint', s - w / 2, s + w / 2, 0.02, 0.05, F0 + 1.4, F0 + 1.5, GILT, 'i')
    l.block(k, 'lit paint', c - 0.95, c + 0.95, 0.03, 0.12, F0 + 1.7, F0 + 3.2, GILT, 'i'); l.block(k, 'lit render', c - 0.83, c + 0.83, 0.12, 0.13, F0 + 1.82, F0 + 3.08, 0xcfdcea, 'i'); settee(k, l, c, 1.9, RED); settee(k, l, c - 2.35, 0.75, RED); settee(k, l, c + 2.35, 0.75, RED)
for a, b in (((2.4, 7.1), (-1.9, 7.1)), ((24.2, 7.1), (20.0, 7.1))):        # (beside the way in: the season's bills)
    l = line(a, b, (0, -1)); [art(f'poster{i}', k, l, l.L * (0.27 + 0.46 * j), F0 + 1.5, 0.95, frame=('lit paint', GILT, 0.07, 0.03)) for j, i in enumerate((0, 2) if a[0] < 9 else (1, 0))]; settee(k, l, l.L / 2, 2.2, RED)
for u, r, p_ in ((M, 0.95, 2.4), (M - 8.2, 0.8, 1.9), (M + 8.2, 0.8, 1.9)): crystal(k, u, 3.6, 8.55, r, 10.3, p_, 10, 2)
for u in (M - 4.95, M + 5.05): crystal(k, u, 8.9, 8.7, 0.6, 10.3, 1.2, 8, 1)
ring_ = lambda x, y, r, z, n=28: [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), z) for i in range(n + 1)]
for u, w in ((M, 4.6), (M - 8.2, 3.6), (M + 8.2, 3.6)): artstrip(k, 'stucco', ring_(u, 3.6, w / 2, 10.27, 20), ring_(u, 3.6, w / 2 - 0.55, 10.27, 20), (0, 0, -1)); artstrip(k, 'egg', ring_(u, 3.6, w / 2 + 0.14, 10.26, 20), ring_(u, 3.6, w / 2, 10.24, 20), (0, 0, -1))
s = back.at(M, 0); letters(k, back, s - width('PARTERS', 0.3) / 2, 9.23, 'PARTERS', 0.3, 0xa8884c, 0.03, 'lit paint')

# ---------------------------------------------------------------- the three rings: white and gilt parapets with their lamps, red behind
def band(r0, r1, y0, y1, part, col, up=None, v1=PRO):
    """A strip round the horseshoe: from r0 at y0 to r1 at y1, seen from the hall's middle (up 1, -1: a floor or an underside)."""
    P, Q = shoe(r0, 14, v1), shoe(r1, 14, v1)
    for a, b, c, d in zip(P, P[1:], Q[1:], Q):
        m = ((a[0] + b[0]) / 2 - M, max(0.0, (a[1] + b[1]) / 2 - CV)); L = math.hypot(*m) or 1; k.face(part, [(*a, y0), (*b, y0), (*c, y1), (*d, y1)], col, (0, 0, up) if up else (-m[0] / L, -m[1] / L, 0))


def cheek(a, b, y, h0, h1, col=REDD):
    """The low wall between two boxes: padded, its top swinging up from the parapet (a) to the wall behind (b), a rail of dark wood on it."""
    n = 5; L = math.dist(a, b); N = (-(b[1] - a[1]) / L * 0.03, (b[0] - a[0]) / L * 0.03); at = lambda t, e, z: (a[0] + (b[0] - a[0]) * t + N[0] * e, a[1] + (b[1] - a[1]) * t + N[1] * e, z); h = lambda t: y + h0 + (h1 - h0) * (0.5 - 0.5 * math.cos(math.pi * min(1.0, t * 1.25)))
    for i in range(n):
        p, q = i / n, (i + 1) / n
        for e in (1, -1): k.face('lit render', [at(p, e, y), at(q, e, y), at(q, e, h(q)), at(p, e, h(p))], col, (N[0] * e, N[1] * e, 0))
        k.bar('lit wood', at(p, 0, h(p)), at(q, 0, h(q)), 0.1, 0.07, DARKW)


Y = (9.35, 12.5, 15.6); R0, R1 = 8.35, 11.2; TOP = 20.4; count = 0; toward = lambda c: (M - c[0], min(0.0, CV - c[1]), 0)
up_ = lambda P, y: [(*p, y) for p in P]
for t, y in enumerate(Y):
    band(R0, RG if t == 0 else R1, y - 0.42, y - 0.42, 'lit render', dim(IV, 0.92), -1); band(R0 - 0.06, R0 + 0.24, y + 0.94, y + 0.94, 'lit render', RED, 1); band(R0 - 0.06, R0 - 0.06, y + 0.86, y + 0.94, 'lit render', RED); band(R0 + 0.24, R1, y, y, 'lit boards', 0x6e463a, 1)
    P = shoe(R0, 14); artstrip(k, 'parapet', up_(P, y - 0.42), up_(P, y + 0.86), toward)
    nx = Y[t + 1] - 0.42 if t < 2 else TOP; band(R1, R1, y, nx, 'lit render', DEEP if t < 2 else OCHRE)
    Q = shoe(R0 + 0.45, 14); Z = shoe(R1 - 0.02, 14); C_ = shoe(R0 + 1.55, 14); IW = shoe(R1 - 0.03, 14)
    for i, (a, b) in enumerate(zip(P, P[1:])):
        for e in ((0.25, 0.75) if math.dist(a, b) > 4 else (0.5,) if i % 2 else ()):                                       # (the lamps: two glass flowers on a gilt arm under each second field)
            w = lerp(a, b, e); m = toward(w); L = math.hypot(*m[:2]); n = (m[0] / L, m[1] / L); q = lambda o, x: (w[0] + n[0] * o - n[1] * x, w[1] + n[1] * o + n[0] * x)
            k.bar('lit paint', (*q(0.0, 0), y - 0.3), (*q(0.3, 0), y - 0.22), 0.035, 0.035, GILT)
            for x in (-0.17, 0.17): k.bar('lit paint', (*q(0.3, 0), y - 0.22), (*q(0.36, x), y - 0.2), 0.03, 0.03, GILT, 'az'); k.lathe('lamp', *q(0.36, x), [(0.03, y - 0.44), (0.12, y - 0.4), (0.09, y - 0.3), (0.03, y - 0.21)], 0xffdf9e, 6, cap=False)
            H.lamps.append((*q(0.5, 0), y - 0.45, 1.1))
        d, e = Q[i], Z[i]
        if t < 2 and i % 2 == 0: k.lathe('lit paint', *C_[i], [(0.09, y), (0.06, y + 0.12), (0.06, nx - 0.2), (0.12, nx)], 0xa9b3a4, 6, cap=False)
        if t < 2:                                                           # (doors of dark wood at the back)
            l = Line(IW[i], IW[i + 1], toward(lerp(a, b, 0.5))[:2]); [l.block(k, 'lit wood', s - 0.55, s + 0.55, 0, 0.06, y, y + 2.15, DARKW, 'i') for s in ((l.L / 2,) if l.L < 4 else (l.L * 0.2, l.L * 0.5, l.L * 0.8))]
        if t == 0 and 0 < i < len(P) - 1:                                   # (the first ring is boxes: a low wall between two)
            cheek(d, e, y, 1.05, 1.75)
    for r, h in ((9.15, 0.85), (10.2, 1.2)):
        S_ = shoe(r, 14, PRO + 3.6); acc = 0.0
        for a, b in zip(S_, S_[1:]):
            L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = max(1, int(L / 0.68)); l = Line(a, b, (0, 0))
            for j in range(n): s = L * (j + 0.5) / n; p0, p1 = l.p(s - 0.25), l.p(s + 0.25); m = (M - (p0[0] + p1[0]) / 2, min(0.0, CV - (p0[1] + p1[1]) / 2)); q = math.hypot(*m); N = (m[0] / q, m[1] / q); f = 0.0 if r < 10 else 0.35; count += 1; k.face('lit render', [(*p0, y + f), (*p1, y + f), (*p1, y + h), (*p0, y + h)], RED, (*N, 0)); k.face('lit wood', [(*p0, y + h), (*p1, y + h), (p1[0] - N[0] * 0.1, p1[1] - N[1] * 0.1, y + h), (p0[0] - N[0] * 0.1, p0[1] - N[1] * 0.1, y + h)], DARKW, (0, 0, 1))
    # the stage boxes: the front bows out, columns with gilt feet, velvet in bows, a crown over the last
    for g in (-1, 1):
        va, vb = PRO + 0.3, PRO + 3.3; B_ = [(M + g * (R0 - 0.02 - 0.55 * math.sin(math.pi * i / 8) ** 0.8), va + (vb - va) * i / 8) for i in range(9)]; tw = lambda c, g=g: (-g, 0.25 * (c[1] - (va + vb) / 2), 0)
        artstrip(k, 'parapet', up_(B_, y - 0.42), up_(B_, y + 0.86), tw); G2 = [(M + g * (R0 + 0.2), p[1]) for p in B_]
        for h, sg, c, part in ((y + 0.95, 1, RED, 'lit render'), (y - 0.42, -1, dim(IV, 0.9), 'lit render')): [k.face(part, [(*p, h), (*q, h), (*q2, h), (*p2, h)], c, (0, 0, sg)) for p, q, p2, q2 in zip(B_, B_[1:], G2, G2[1:])]
        for p, q in zip(B_, B_[1:]): k.face('lit render', [(*p, y + 0.86), (*q, y + 0.86), (*q, y + 0.95), (*p, y + 0.95)], RED, tw(lerp(p, q, 0.5)))
        hi = nx if t < 2 else y + 3.0; l = line((M + g * (R0 + 0.35), va if g > 0 else vb), (M + g * (R0 + 0.35), vb if g > 0 else va), (-g, 0))
        for v in (va + 0.1, vb - 0.1): k.lathe('lit paint', M + g * (R0 + 0.1), v, [(0.2, y + 0.95), (0.2, y + 1.05), (0.15, y + 1.2), (0.17, y + 1.55)], GILT, 8, cap=False); k.lathe('lit render', M + g * (R0 + 0.1), v, [(0.15, y + 1.55), (0.125, hi - 0.35)], IV, 8, cap=False); k.lathe('lit paint', M + g * (R0 + 0.1), v, [(0.13, hi - 0.35), (0.14, hi - 0.28), (0.24, hi)], GILT, 8, cap=False)
        swag(k, l, 0.25, l.L - 0.25, hi - 0.02, 0.8, 2, RED, 0.05); [drape(k, l, s, 0.7, y + 0.9, hi - 0.1, RED, 0.0, tie=e) for s, e in ((0.55, -1), (l.L - 0.55, 1))]
        for s_ in (1, -1): k.face('lit render', [(M + g * (R0 + 0.3), vb + 0.05, y), (M + g * R1, vb + 0.05, y), (M + g * R1, vb + 0.05, hi), (M + g * (R0 + 0.3), vb + 0.05, hi)], REDD if s_ < 0 else DEEP, (0, s_, 0))
        if t == 2: k.box('lit render', *sorted((M + g * (R0 - 0.2), M + g * R1)), va - 0.2, vb + 0.2, hi, hi + 0.4, IV, ''); l2 = line((M + g * (R0 - 0.22), va - 0.2 if g > 0 else vb + 0.2), (M + g * (R0 - 0.22), vb + 0.2 if g > 0 else va - 0.2), (-g, 0)); artband(k, l2, 0, l2.L, hi + 0.02, hi + 0.38, 'egg', 0.02); k.face('lit paint', [l2.P(0, 0.05, hi + 0.4), l2.P(l2.L, 0.05, hi + 0.4), l2.P(l2.L / 2, 0.05, hi + 1.25)], GILT, l2.N)
ORB = shoe(R1 - 0.05, 14); artstrip(k, 'key', up_(ORB, TOP - 1.25), up_(ORB, TOP - 0.75), toward); artstrip(k, 'egg', up_(ORB, TOP - 0.34), up_(shoe(R1 - 0.3, 14), TOP - 0.02), lambda c: (*toward(c)[:2], -6.0))

# ---------------------------------------------------------------- the ceiling: a dark red field, framed panels of scrolls on it, the great lustre in its round
CEIL = Polygon(shoe(R1)); tiles(k, 'lit render', CEIL, TOP, 2.4, 0x8c4a40, -1); VC = -15.0
def field(u, v, w, h, turn=False):
    """A sunk field with its painting: a cream frame, a gilt moulding, scrolls."""
    W, H_ = (h, w) if turn else (w, h); a, b, c, d = u - W / 2, u + W / 2, v - H_ / 2, v + H_ / 2; q, z = 0.42, TOP - 0.22
    for x0, x1, y0, y1 in ((a, b, c, c + q), (a, b, d - q, d), (a, a + q, c + q, d - q), (b - q, b, c + q, d - q)): k.box('lit render', x0, x1, y0, y1, z, TOP, IV, 't')
    R = lambda e, zz: [(a + e, c + e, zz), (b - e, c + e, zz), (b - e, d - e, zz), (a + e, d - e, zz), (a + e, c + e, zz)]
    artstrip(k, 'egg', R(q, z - 0.005), R(q + 0.17, z + 0.1), (0, 0, -1)); artstrip(k, 'egg', R(0.0, z - 0.01), R(0.13, z - 0.01), (0, 0, -1)); e = q + 0.12
    P = [(a + e, c + e), (b - e, c + e), (b - e, d - e), (a + e, d - e)]; P = P[1:] + P[:1] if turn else P; artface(k, 'scroll', [(*p, z + 0.1) for p in P], (0, 0, -1), n=(3, 1))
for u in (M - 6.9, M, M + 6.9): field(u, PRO + 2.3, 6.5, 2.9)
field(M, -21.9, 6.5, 2.9); field(M, -7.6, 6.5, 2.9)
for g in (-1, 1): field(M + g * 7.4, -20.9, 6.5, 2.9, True); field(M + g * 7.4, -13.9, 6.5, 2.9, True)
k.face('lit render', [(*p[:2], TOP - 0.1) for p in ring_(M, VC, 4.9, 0, 32)[:-1]], IV, (0, 0, -1)); artstrip(k, 'egg', ring_(M, VC, 5.1, TOP - 0.14), ring_(M, VC, 4.8, TOP - 0.16), (0, 0, -1)); artstrip(k, 'stucco', ring_(M, VC, 4.8, TOP - 0.13), ring_(M, VC, 3.7, TOP - 0.13), (0, 0, -1)); artstrip(k, 'egg', ring_(M, VC, 3.72, TOP - 0.15), ring_(M, VC, 3.52, TOP - 0.13), (0, 0, -1)); artstrip(k, 'stucco', ring_(M, VC, 1.5, TOP - 0.13, 16), ring_(M, VC, 0.6, TOP - 0.13, 16), (0, 0, -1), col=0xf2cf7c)
for i in range(8): t = 2 * math.pi * (i + 0.5) / 8; R = lambda r, w, t=t: (M + r * math.cos(t) - w * math.sin(t), VC + r * math.sin(t) + w * math.cos(t), TOP - 0.13); artface(k, 'grotesk', [R(1.65, 0.6), R(1.65, -0.6), R(3.4, -0.6), R(3.4, 0.6)], (0, 0, -1))
crystal(k, M, VC, 15.0, 2.0, TOP - 0.1, 30, 16, 3)

# ---------------------------------------------------------------- the stalls: twelve rows on each hand, a clear way down the middle
BX = (-13.5, -20.7)                                                         # (the boxes on both hands, 1 to 3 and 4 to 6)
for g in (-1, 1):
    for i in range(12):
        v = -7.4 - 1.02 * i; half = 6.75 if v < BX[0] + 0.6 else RG - 0.9 if v < CV else math.sqrt(max(0, (RG - 0.9) ** 2 - (v - CV) ** 2)); n = int((half - 2.35) / 0.58)
        if n < 1: continue
        a, b = M + g * 2.35, M + g * (2.35 + 0.58 * n); k.box('lit render', min(a, b), max(a, b), v - 0.45, v, F0 + 0.32, F0 + 0.46, dim(RED, 1.12), 'b')
        for j in range(n + 1): x = a + g * 0.58 * j; k.box('lit wood', x - 0.03, x + 0.03, v - 0.42, v + 0.05, F0, F0 + 0.62, DARKW, 'b')
        for j in range(n):                                                  # (a back with a round head, velvet before and wood behind)
            x0, x1 = sorted((a + g * (0.58 * j + 0.04), a + g * (0.58 * j + 0.54))); xm = (x0 + x1) / 2; O = [(x0, 0.12), (x1, 0.12), (x1, 0.84), (x1 - 0.09, 0.96), (xm, 1.02), (x0 + 0.09, 0.96), (x0, 0.84)]
            k.face('lit render', [(x, v, F0 + h) for x, h in O], RED, (0, -1, 0)); k.face('lit wood', [(x, v + 0.08, F0 + h) for x, h in O], DARKW, (0, 1, 0)); [k.face('lit wood', [(p[0], v, F0 + p[1]), (q[0], v, F0 + q[1]), (q[0], v + 0.08, F0 + q[1]), (p[0], v + 0.08, F0 + p[1])], dim(DARKW, 1.25), (0, 0, 1)) for p, q in zip(O[2:], O[3:])]
    for v0, v1, w in ((-7.0, -8.2, 5.6), (-8.2, -11.0, 7.2), (-11.0, -12.9, 8.4), (-12.9, -19.1, 6.8)): post(M + g * (2.3 + w) / 2, (v0 + v1) / 2, (w - 2.3) / 2, abs(v1 - v0) / 2, F0 + 1.2)
    u = M + g * 7.05; l = line((u, BX[0]) if g < 0 else (u, BX[1]), (u, BX[1]) if g < 0 else (u, BX[0]), (-g, 0)); F_ = F0 + 0.3; k.box('lit boards', *sorted((u, M + g * RG)), BX[1], BX[0], F0, F_, 0x6e463a, 'b')
    artband(k, l, 0, l.L, F0 + 0.12, F0 + 1.02, 'gilt', 0.02); k.box('lit render', u - 0.12, u + 0.12, BX[1] - 0.05, BX[0] + 0.05, F0 + 1.02, F0 + 1.14, RED, ''); k.box('lit wood', u - 0.06, u + 0.06, BX[1], BX[0], F0, F0 + 1.02, DARKW, 'b'); post(M + g * (7.05 + RG) / 2, sum(BX) / 2, (RG - 7.05) / 2, (BX[0] - BX[1]) / 2, F0 + 1.3)
    for j in range(4):
        v = BX[1] + 2.4 * j; k.lathe('lit paint', u, v, [(0.09, F0 + 1.14), (0.06, F0 + 1.3), (0.06, 8.3), (0.12, 8.5), (0.22, 8.92)], GILT, 7, cap=False)
        cheek((u, v), (M + g * (RG - 0.05), v), F_, F0 + 1.1 - F_, F0 + 1.75 - F_)
        if j < 3:
            for q in (0.7, 1.7): x, z = u + g * 0.75, v + q; k.box('lit render', x - 0.22, x + 0.22, z - 0.22, z + 0.22, F_ + 0.42, F_ + 0.5, RED, 'b'); k.box('lit render', *sorted((x + g * 0.2, x + g * 0.26)), z - 0.21, z + 0.21, F_ + 0.5, F_ + 0.95, RED, 'b'); [k.bar('lit paint', (x + p, z + r, F_), (x + p, z + r, F_ + 0.42), 0.03, 0.03, GILT, 'az') for p in (-0.19, 0.19) for r in (-0.19, 0.19)]
# the pit: its rail, its dark floor two metres down, music stands with their lamps
for g in (-1, 1):
    a, b = sorted((M + g * 2.3, M + g * 8.03)); P_ = box(a, PIT1, b, PIT0); y = F0 - 1.0; tiles(k, 'lit boards', P_, y, 1.6, 0x5a4648, 1)
    for p, q, N, h in (((a, PIT0), (b, PIT0), (0, -1, 0), F0), ((a, PIT1), (b, PIT1), (0, 1, 0), ST), ((a, PIT1), (a, PIT0), (1, 0, 0), F0), ((b, PIT1), (b, PIT0), (-1, 0, 0), F0)): k.face('lit wood', [(*p, y), (*q, y), (*q, h + 0.02), (*p, h + 0.02)], 0x4a3438, N)
    k.box('lit wood', a, b, PIT0 - 0.02, PIT0 + 0.14, F0, F0 + 0.95, 0xe6d9c4, 'b'); k.box('lit wood', a, b, PIT0 - 0.06, PIT0 + 0.18, F0 + 0.95, F0 + 1.05, RED, 'b'); e = M + g * 2.3
    k.face('lit wood', [(e, PIT0, y), (e, PIT1, y), (e, PIT1, ST), (e, PIT0, up(0, PIT0))], 0x8a6048, (g, 0, 0)); k.bar('lit paint', (e, PIT0, up(0, PIT0) + 0.5), (e, PIT1, ST + 0.5), 0.07, 0.07, GILT)
    for v in np.linspace(PIT0, PIT1, 5): k.bar('lit paint', (e, v, up(0, v) - 0.05), (e, v, up(0, v) + 0.5), 0.05, 0.05, GILT)
    for i in range(3):
        for j in range(2): u, v = M + g * (3.5 + 1.6 * i), PIT0 - 1.3 - 2.0 * j; k.bar('lit paint', (u, v, y), (u, v, y + 1.05), 0.04, 0.04, 0x2a2630); k.face('lit render', [(u - 0.28, v, y + 1.0), (u + 0.28, v, y + 1.0), (u + 0.28, v - 0.12, y + 1.4), (u - 0.28, v - 0.12, y + 1.4)], 0xfaf2de, (0, 0.95, 0.3)); H.lamps.append((u, v + 0.3, y + 1.5, 0.35))
    post((a + b) / 2, (PIT0 + PIT1) / 2, (b - a) / 2, abs(PIT1 - PIT0) / 2 + 0.05, ST + 1.0)
    c = sorted((M + g * 8.03, M + g * RG)); k.box('lit wood', c[0], c[1], APRON - 0.02, APRON + 0.02, F0, ST, WOODD, 'b')

# ---------------------------------------------------------------- the proscenium: a gilt frame 12.45 by 9.9 m, the red curtain drawn aside
fr = line((M + R1, PRO), (M - R1, PRO), (0, 1)); c = R1
def stage_(d, n=7):
    """The opening's outline, d wider: straight sides, round corners."""
    w, h, r = 6.22 + d, ST + 9.9 + d, 2.3 + d; a = [(math.pi / 2 * i / n) for i in range(n + 1)]; return [(c - w, ST), *[(c - w + r - r * math.cos(t), h - r + r * math.sin(t)) for t in a], *[(c + w - r + r * math.sin(t), h - r + r * math.cos(t)) for t in a], (c + w, ST)]
plate(k, fr, box(0, ST - 0.05, 2 * R1, TOP + 0.3).difference(Polygon(stage_(0.0))), 'lit render', SAGE, 2.2)
reveal(k, fr, stage_(0.0), -1.1, 0.12, 'lit paint', GILT)                   # (the gilt frame: three mouldings, the middle one the highest)
for d, w, o, name in ((0.0, 0.26, 0.12, 'egg'), (0.26, 0.42, 0.24, 'stucco'), (0.68, 0.24, 0.12, 'egg')): artarch(k, fr, stage_(d), w, o, name, col=0xf7c95e if name == 'stucco' else 0xffffff, step=1.2)
for d, o0, o1 in ((0.26, 0.12, 0.24),): reveal(k, fr, stage_(d), o0, o1, 'lit paint', GILT)
back_ = line((M - 13, PRO - 1.1), (M + 13, PRO - 1.1), (0, -1)); plate(k, back_, box(-0.05, 16.7, 26.1, 21.0), 'lit render', NIGHT, 3.0); tiles(k, 'lit paint', box(M - 6.22, PRO - 1.15, M + 6.22, PRO - 0.3), ST + 9.9, 2.0, GILT, -1)
for e in (-1, 1):
    s0, s1 = sorted((c + e * 7.3, c + e * 8.22)); h = (s1 - s0) / cell_('grotesk')[1][4]; [art('grotesk', k, fr, (s0 + s1) / 2, ST + 0.4 + h * i, s1 - s0, h, 0.04) for i in range(7)]
y = ST + 11.02; x = 0.95                                                    # (over the frame: heads in rings, scrolls between them; the crest in the middle)
for w, name in ((1.0, None), (1.15, 'medal'), (2.75, 'scroll'), (1.15, 'medal')):
    if name: [art(name, k, fr, c + e * (x + w / 2), y, w, 1.15, 0.05) for e in (-1, 1)]
    x += w + 0.12
ORP = lambda y0, y1, name: artband(k, fr, 0, fr.L, y0, y1, name, 0.07)
ORP(y + 1.25, y + 1.75, 'key'); ORP(TOP - 0.34, TOP - 0.02, 'egg')
for e in (-1, 1): artface(k, 'stucco', [fr.P(*((c + e * 1.75 * a), 0.3, y + b)) for a, b in (((0, 0.05), (1, 0.25), (1, 0.75), (0, 1.0)) if e * (1 if fr.r else -1) > 0 else ((1, 0.25), (0, 0.05), (0, 1.0), (1, 0.75)))], fr.N, 0xf7c95e, cut=(0.04, 0.12, 0.46, 0.88))
art('medal', k, fr, c, y - 0.2, 1.3, 1.45, 0.36, frame=('lit paint', GILT, 0.14, 0.08)); k.face('lit paint', [fr.P(c - 0.9, 0.38, y + 1.35), fr.P(c + 0.9, 0.38, y + 1.35), fr.P(c + 0.5, 0.38, y + 1.95), fr.P(c, 0.38, y + 1.7), fr.P(c - 0.5, 0.38, y + 1.95)], GILT, fr.N)
def cloth(u0, u1, v, y0, y1, col, N, folds, deep=0.16, part='lit render'):
    """A hanging cloth in folds from u0 to u1."""
    P = [(u0 + (u1 - u0) * i / (folds * 2), v + (deep if i % 2 else -deep) / 2) for i in range(folds * 2 + 1)]; ys = [y0, (y0 + y1) / 2, y1]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        for h0, h1 in zip(ys, ys[1:]): k.face(part, [(*a, h0), (*b, h0), (*b, h1), (*a, h1)], dim(col, 1.08 if i % 2 else 0.88), (0.35 * (1 if i % 2 else -1), N, 0))
cl = line((M + 6.22, PRO - 0.75), (M - 6.22, PRO - 0.75), (0, 1))
for e in (-1, 1): drape(k, cl, 6.22 + e * 5.3, 1.9, ST, ST + 9.9, RED, 0.0, tie=e); cloth(*sorted((M + e * 4.4, M + e * 6.25)), PRO - 0.85, ST, ST + 9.9, REDD, -1, 4)
swag(k, cl, 0.0, cl.L, ST + 9.95, 2.5, 7, RED, 0.25); k.face('lit render', [(M - 6.2, PRO - 0.84, ST + 7.6), (M + 6.2, PRO - 0.84, ST + 7.6), (M + 6.2, PRO - 0.84, ST + 9.9), (M - 6.2, PRO - 0.84, ST + 9.9)], REDD, (0, -1, 0))
for e in (-1, 1): post(M + e * 5.5, PRO - 0.6, 0.8, 0.3, ST + 9)

# ---------------------------------------------------------------- the stage: a birch wood by a lake under the moon, cloths for its wings, the light bars over it
WV = (-32.6, -37.4, -42.2, -50.0)
for i, v in enumerate(WV):
    for e in (-1, 1):
        inner_ = 7.4 + 0.2 * i; l = [M + e * inner_, M + e * 12.7]; N = 1
        for s_ in (1, -1): k.face('lit render', [(l[0], v + 0.02 * s_, ST), (l[1], v + 0.02 * s_, ST), (l[1], v + 0.02 * s_, ST + 11.5), (l[0], v + 0.02 * s_, ST + 11.5)], (0x5f6a9a, 0x55608f, 0x4d5784, 0x465079)[i] if s_ > 0 else NIGHT, (0, s_, 0))
        for j in range(3):                                                  # (birches painted on the cloth)
            x = M + e * (inner_ + 0.5 + 1.55 * j); lean = 0.25 * (rnd.random() - 0.5)
            k.face('lit paint', [(x - 0.17, v + 0.05, ST), (x + 0.17, v + 0.05, ST), (x + 0.09 + lean, v + 0.05, ST + 9.5), (x - 0.09 + lean, v + 0.05, ST + 9.5)], (0xf3eff2, 0xe4e1ee, 0xd2d2e8, 0xc2c4e0)[i], (0, 1, 0))
            for h in range(7): y = ST + 0.6 + 1.25 * h + 0.5 * rnd.random(); k.face('lit paint', [(x - 0.14, v + 0.06, y), (x + 0.1, v + 0.06, y + 0.04), (x + 0.1, v + 0.06, y + 0.12), (x - 0.14, v + 0.06, y + 0.1)], 0x47435a, (0, 1, 0))
            for h in range(4): y = ST + 5.5 + 1.1 * h; w = 0.9 + 0.5 * rnd.random(); x_ = x + 0.7 * (rnd.random() - 0.5); k.face('lit render', [(x_ - w, v + 0.07, y), (x_, v + 0.07, y - 0.5), (x_ + w, v + 0.07, y + 0.1), (x_ + 0.2, v + 0.07, y + 0.75)], mixed(0x7fa58e, 0xb7c58a, rnd.random()), (0, 1, 0))
        post(M + e * (inner_ + 12.7) / 2, v, (12.7 - inner_) / 2, 0.12, ST + 3)
    cloth(M - 12.7, M + 12.7, v + 0.1, ST + 10.2, ST + 13.6, (0x5a4a86, 0x524478, 0x4a3e6c, 0x423861)[i], 1, 14, 0.2)
    if i < 3:
        v_ = v - 1.2; k.bar('lit paint', (M - 9, v_, ST + 9.6), (M + 9, v_, ST + 9.6), 0.09, 0.09, 0x2a2630)
        for j in range(7): u = M - 7.8 + 2.6 * j; k.lathe('lit paint', u, v_, [(0.19, ST + 8.95), (0.15, ST + 9.45), (0.0, ST + 9.5)], 0x2a2630, 7, cap=False); k.lathe('lamp', u, v_, [(0.0, ST + 8.97), (0.17, ST + 8.98)], (0xffe2bc, 0xcfd8ff, 0xffd0dc)[j % 3], 7); H.lamps.append((u, v_, ST + 8.8, 5.0)) if j % 2 == 0 else None
bk = line((M + 13.0, -53.6), (M - 13.0, -53.6), (0, 1)); hz = ST + 3.2
for j in range(20):                                                         # (an evening sky in soft bands, clouds drawn across it)
    y0, y1 = hz + 0.5 * j, hz + 0.5 * (j + 1); c = mixed(0xf2b8b4, 0x5a66a8, min(1.0, j / 15)); [k.face('lit render', [bk.P(6.5 * i, 0, y0), bk.P(6.5 * i + 6.5, 0, y0), bk.P(6.5 * i + 6.5, 0, y1), bk.P(6.5 * i, 0, y1)], c, (0, 1, 0)) for i in range(4)]
for x, y, w in ((4.0, 2.2, 3.4), (8.5, 3.4, 2.6), (18.0, 1.7, 3.8), (21.5, 3.9, 2.8), (16.0, 7.4, 2.4), (6.0, 6.6, 3.0)): k.face('lit render', [bk.P(x + w * a, 0.015, hz + y + b) for a, b in ((-1, 0), (-0.4, -0.12), (0.5, -0.1), (1, 0.03), (0.45, 0.22), (0.05, 0.34), (-0.4, 0.2))], mixed(0xf7cdbc, 0x8a86b8, y / 9), (0, 1, 0))
for i in range(10):
    for j in range(3): k.face('lit render', [bk.P(2.6 * i, 0, ST + 1.07 * j), bk.P(2.6 * i + 2.6, 0, ST + 1.07 * j), bk.P(2.6 * i + 2.6, 0, ST + 1.07 * j + 1.07), bk.P(2.6 * i, 0, ST + 1.07 * j + 1.07)], mixed(0x4a5a92, 0xc9a3bd, j / 2), (0, 1, 0))
P_ = [(13 + 1.5 * math.cos(2 * math.pi * i / 20), hz + 5.4 + 1.5 * math.sin(2 * math.pi * i / 20)) for i in range(20)]
for a, b in zip(P_, P_[1:] + P_[:1]): k.face('lamp', [bk.P(13, 0.04, hz + 5.4), bk.P(a[0], 0.04, a[1]), bk.P(b[0], 0.04, b[1])], 0xfff3d6, (0, 1, 0))
for i in range(6): w = 1.3 - 0.13 * i; y = hz - 0.35 - 0.42 * i; k.face('lit paint', [bk.P(13 - w, 0.03, y), bk.P(13 + w, 0.03, y), bk.P(13 + w, 0.03, y + 0.1), bk.P(13 - w, 0.03, y + 0.1)], 0xffe9c8, (0, 1, 0))
for i in range(26): s, h = i * 1.0 + 0.3 * rnd.random(), 0.9 + 1.3 * rnd.random(); k.face('lit render', [bk.P(s - 0.75, 0.02, hz - 0.05), bk.P(s + 0.75, 0.02, hz - 0.05), bk.P(s, 0.02, hz + h)], mixed(0x46527e, 0x5d6a92, rnd.random()), (0, 1, 0))
wall((M - 13, -53.6), (M + 13, -53.6), (0, 1), ST + 9)
tiles(k, 'lit render', STAGE, 20.9, 4.0, 0x2a2638, -1); plate(k, line((24.15, DOCK + 2.35), (24.15, DOCK - 2.35), (-1, 0)), box(0, 9.98, 4.7, 21.0), 'lit render', NIGHT, 3.0)
for u, v, n in ((1.4, DOCK - 5.0, 3), (22.6, -34.8, 2)):                    # (cases on wheels behind the cloths)
    for i in range(n): k.box('lit wood', u - 0.6, u + 0.6, v - 0.45 + 1.1 * i, v + 0.45 + 1.1 * i, ST + 0.12, ST + 1.0 + 0.2 * (i % 2), (0x4d5a78, 0x6a4a58, 0x3f4a4e)[i % 3], 'b')
    post(u, v + 0.55 * (n - 1), 0.65, 0.5 + 0.55 * (n - 1), ST + 1.3)
strip(k, (24.4, DOCK), (30.2, DOCK), 9.95, 0.14, 1.6); [H.lamps.append(p) for p in ((M, -29.8, ST + 9.3, 8.0), (M - 9.5, -46.0, ST + 8.0, 7.0), (M + 9.5, -46.0, ST + 8.0, 7.0), (M + 10.5, -31.0, ST + 8.0, 4.0), (M - 10.5, -31.0, ST + 8.0, 4.0))]
for i in range(11):                                                         # (the row of lights before the frame)
    u = M - 6 + 1.2 * i; k.lathe('lit paint', u, PRO + 0.95, [(0.13, TOP - 1.95), (0.13, TOP - 1.55), (0.03, TOP - 1.45)], 0x2a2630, 6, cap=False); H.lamps.append((u, PRO + 1.6, TOP - 1.9, 1.6)) if i % 2 == 0 else None
k.bar('lit paint', (M - 7.5, PRO + 0.95, TOP - 1.42), (M + 7.5, PRO + 0.95, TOP - 1.42), 0.07, 0.07, 0x2a2630)
H.bright = 0.5
b = FOY.bounds; shine((b[0], -0.1, b[2], b[3]), 9.7, k=0.75, blur=4); shine((-1.9, BACK, 24.2, PRO), 21.0, k=0.2, blur=8)       # (the foyer's mosaic; the stage's boards)
print('seats', count); done(power=1.5)
