"""The National Opera from inside: in from the garden under the portico, through the foyer, down the middle of the stalls, over the orchestra pit by a ramp onto the stage, and
out by the scene dock to the side street. The opera's own technical figures (13 Oct 2025) are kept: the proscenium 12.45 by 9.9 m, the stage 24.7 m wide and 25.9 deep, its
edge 2.15 m before the curtain, the pit 16.05 by 5 m, boxes and three rings over the stalls. Guessed, as no floor plan was found: how the foyer lies, where the aisle runs and that
the scene dock is a gate in the side wing. The ramp over the pit is the game's own; the middle door is 2.6 m wide where the real one is 1.9.

    CITY=riga /tmp/bv/bin/python tools/riga/blender/operain.py"""
from inside import *

M, F0, ST = 11.15, 6.1, 6.9; CV, RG = -12.6, 9.2; PIT0, PIT1, APRON, PRO, BACK = -21.4, -26.4, -26.4, -28.55, -55.9; DOCK = -46.1; IV, RED, REDD, NIGHT = 0xf5ecdc, 0xb23a4c, 0x7f2a3e, 0x3a3450
def shoe(r, n=16, v1=PRO):
    """The hall's horseshoe, r from its middle line: up one side, round the back, down the other."""
    return [(M + r, v1), (M + r, (v1 + CV) / 2), *[(M + r * math.cos(math.pi * i / n), CV + r * math.sin(math.pi * i / n)) for i in range(n + 1)], (M - r, (v1 + CV) / 2), (M - r, v1)]


FOY = box(-1.9, 0.0, 24.2, 7.1).union(box(2.4, 7.0, 20.0, 10.9)); PASS = box(M - 2.2, CV + RG - 0.4, M + 2.2, 0.1); SHOE = Polygon(shoe(RG)); ARCH = box(M - 6.22, PRO - 1.2, M + 6.22, PRO + 0.1); STAGE = box(-1.9, BACK, 24.2, PRO - 1.1); DK = box(24.1, DOCK - 2.3, 30.5, DOCK + 2.3)
IN = unary_union([FOY, PASS, SHOE, ARCH, STAGE, DK]).simplify(0.01); start('opera', (945.0, 232.0), 151.9, list(IN.exterior.coords[:-1]), F0, 21.0, 21.0); k = kit('in')
print('ground', [round(land(*p), 2) for p in ((M, 15.2), (33.5, DOCK))])
door_ = way('garden', (M + 0.05, 10.9), 2.6, 1.8, 2.4, head=3.9, spring=3.9, part='lit render', col=IV, seen=0.4)
gate = way('stage', (30.5, DOCK), 3.4, 0.7, 2.4, head=3.4, floor=5.8, part='lit paint', col=0xd8d2c6, seen=0.3)

# ---------------------------------------------------------------- floors: foyer and stalls level, the ramp over the pit, the stage, its dock down to the street
RAMP = box(M - 2.3, APRON, M + 2.3, -19.4); up = lambda u, v: F0 + (ST - F0) * (-19.4 - v) / 7.0; down = lambda u, v: ST - (ST - 5.8) * (u - 24.1) / 6.4
hall(RAMP, 'lit boards', WOODL, ceil=None, plane=up, size=1.2)
hall(DK, 'lit boards', 0x8d7f78, ceil=None, plane=down, size=1.4)
with level(ST, 21.0): hall(unary_union([SHOE.intersection(box(-9, -99, 99, APRON)), ARCH, STAGE]), 'lit boards', lambda i, j: dim(0x6b5a58, 0.95 + 0.1 * rnd.random()), ceil=None, size=1.7)
PITS = box(M - 8.03, PIT1, M + 8.03, PIT0).difference(RAMP)
tiles(k, 'lit slabs', FOY.union(PASS), F0, 1.1, cells(1.1, (0xefe6da, 0xc9b3ae)), 1)
tiles(k, 'lit boards', SHOE.intersection(box(-9, APRON, 99, 99)).difference(RAMP).difference(PITS), F0, 1.5, cells(1.5, (0xb98a5e, 0xa97a52)), 1); rug(k, M - 1.1, M + 1.1, -19.4, 6.0, F0, 0x8f2438)

# ---------------------------------------------------------------- the walls
X = [M + 0.05 + 3.35 * (i - 2) for i in range(5)]; WINS = [(x, 10.9, 1.9, F0 + 0.1, 9.7, dict(rise=0, lights=2, plain=True, power=0.8)) for i, x in enumerate(X) if i != 2]
def top(l):
    u, v = l.p(l.L / 2)
    if u > 24.3: return 10.0
    if v > -0.05: return 10.3
    return (9.0 if v > PRO + 0.05 else 16.8 if v > PRO - 1.1 else 21.0) if v < CV + RG - 0.6 else 10.0
def tint(l): v = l.p(l.L / 2)[1]; return IV if v > -3.6 else REDD if v > PRO + 0.05 else IV if v > PRO - 1.1 else NIGHT
from collections import defaultdict
G_ = H.G; groups = defaultdict(list)
for l in G_: groups[tint(l)].append(l)
for col, ls in groups.items():                                              # (each part of the house in its own colour)
    H.G = ls; own = [w for w in WINS if col == IV]; doors_ = [((M + 0.05, 10.9), door_)] if col == IV else [((30.5, DOCK), gate)] if col == NIGHT else []
    walls_(k, own, top, 'lit render', col, base=(1.5, 'lit wood', {IV: 0xe6d9c4, REDD: WOODD, NIGHT: 0x2e2a40}[col]) , holes=doors_, y0=5.6, size=2.4, case=('lit paint', GILT) if own else None, deep=0.5)
H.G = G_
tiles(k, 'lit render', FOY, 10.3, 2.2, 0xfaf4ea, -1); tiles(k, 'lit render', PASS, 10.0, 2.2, 0xfaf4ea, -1); tiles(k, 'lit render', DK, 10.0, 2.2, 0xcfc8cc, -1)

# ---------------------------------------------------------------- the foyer: pillars, mirrors in gilt frames, a stair on each hand, lustres
for u in (M - 6.6, M - 3.4, M + 3.5, M + 6.7):
    column(k, u, 6.6, 0.34, 0xe9dccb, y0=F0, y1=9.9); k.box('lit paint', u - 0.45, u + 0.45, 6.15, 7.05, 9.9, 10.3, GILT, 't'); post(u, 6.6, 0.36, 0.36, 10.0)
k.box('lit paint', 2.4, 20.0, 6.35, 6.85, 9.95, 10.29, 0xeee2cf, 't')
for g in (-1, 1):
    a = M + g * 7.0; b = M + g * 12.6
    for i in range(12): x0, x1 = a + (b - a) * i / 12, a + (b - a) * (i + 1) / 12; k.box('lit slabs', min(x0, x1), max(x0, x1), 0.35, 3.2, F0, F0 + 0.3 * (i + 1), 0xe6dccf, 'b')
    k.box('lit slabs', min(b, M + g * 13.05), max(b, M + g * 13.05), 0.35, 3.2, F0, F0 + 3.6, 0xe6dccf, 'b'); post((a + b) / 2, 1.75, abs(b - a) / 2 + 0.1, 1.5, F0 + 1.6)
    for i in range(13): x = a + (b - a) * i / 12; k.lathe('lit paint', x, 3.1, [(0.07, F0 + 0.3 * i), (0.04, F0 + 0.3 * i + 0.4), (0.07, F0 + 0.3 * i + 0.9)], IV, 5, cap=False)
    k.bar('lit wood', (a, 3.1, F0 + 0.95), (b, 3.1, F0 + 4.55), 0.12, 0.1, WOODD)
    chandelier(k, M + g * 5.0, 8.8, 8.9, 0.6, 10.3, 2.2, 6); chandelier(k, M + g * 5.6, 3.6, 8.8, 0.8, 10.3, 3, 8)
    k.box('lit wood', *sorted((M + g * 9.4, M + g * 12.4)), 5.6, 6.3, F0, F0 + 1.1, WOODD, 'b'); k.box('lit slabs', *sorted((M + g * 9.35, M + g * 12.45)), 5.55, 6.35, F0 + 1.1, F0 + 1.16, 0xefe6da, 'b'); post(M + g * 10.9, 5.95, 1.55, 0.42, F0 + 1.3)      # (the cloakrooms' tables)
back = line((24.2, 0.0), (-1.9, 0.0), (0, 1))
for u in (M - 4.4, M + 4.4): s = back.at(u, 0); back.block(k, 'lit paint', s - 1.0, s + 1.0, 0.0, 0.08, F0 + 0.7, F0 + 3.5, GILT, 'i'); back.block(k, 'lit render', s - 0.86, s + 0.86, 0.08, 0.1, F0 + 0.84, F0 + 3.36, 0xcfdcea, 'i')
s = back.at(M, 0); letters(k, back, s - width('PARTERS', 0.34) / 2, 9.72, 'PARTERS', 0.34, 0xa8884c, 0.03, 'lit paint')

# ---------------------------------------------------------------- the three rings: white and gilt parapets with their lamps, red behind
def band(r0, r1, y0, y1, part, col, up=None, v1=PRO):
    """A strip round the horseshoe: from r0 at y0 to r1 at y1, seen from the hall's middle (up 1, -1: a floor or an underside)."""
    P, Q = shoe(r0, 14, v1), shoe(r1, 14, v1)
    for a, b, c, d in zip(P, P[1:], Q[1:], Q):
        m = ((a[0] + b[0]) / 2 - M, max(0.0, (a[1] + b[1]) / 2 - CV)); L = math.hypot(*m) or 1; k.face(part, [(*a, y0), (*b, y0), (*c, y1), (*d, y1)], col, (0, 0, up) if up else (-m[0] / L, -m[1] / L, 0))


Y = (9.35, 12.5, 15.6); R0, R1 = 8.35, 11.2; TOP = 20.4; count = 0
for t, y in enumerate(Y):
    band(R0, RG if t == 0 else R1, y - 0.42, y - 0.42, 'lit render', dim(IV, 0.92), -1); band(R0, R0, y - 0.42, y + 0.92, 'lit render', IV); band(R0, R0 + 0.22, y + 0.92, y + 0.92, 'lit wood', RED, 1); band(R0 + 0.22, R1, y, y, 'lit boards', 0x8a5a4a, 1)
    for a, b in ((-0.42, -0.3), (0.76, 0.92)): band(R0 - 0.05, R0 - 0.05, y + a, y + b, 'lit paint', GILT)
    nx = Y[t + 1] - 0.42 if t < 2 else TOP; band(R1, R1, y, nx, 'lit render', RED if t < 2 else 0xc95a62)
    P = shoe(R0 - 0.02, 14); Q = shoe(R0 + 0.45, 14); Z = shoe(R1 - 0.02, 14)
    for i, (a, b) in enumerate(zip(P, P[1:])):
        long_ = math.dist(a, b); n = max(1, round(long_ / 1.85))
        for j in range(n):                                                  # (a gilt garland on each field, a pair of candles between)
            e0, e1 = (j + 0.2) / n, (j + 0.8) / n; p, q = lerp(a, b, e0), lerp(a, b, e1); m = ((p[0] + q[0]) / 2 - M, max(0.0, (p[1] + q[1]) / 2 - CV)); L = math.hypot(*m); N = (-m[0] / L, -m[1] / L); o = lambda s, h: (s[0] + N[0] * 0.05, s[1] + N[1] * 0.05, y + h); c = lerp(p, q, 0.5)
            k.face('lit paint', [o(p, 0.5), o(c, 0.22), o(c, 0.08), o(p, 0.38)], GILT, (*N, 0.2)); k.face('lit paint', [o(c, 0.22), o(q, 0.5), o(q, 0.38), o(c, 0.08)], GILT, (*N, 0.2))
        w = (a[0] + (M - a[0]) * 0.03, a[1] + (CV - a[1]) * 0.03 if a[1] > CV else a[1])
        for h in (0.62,): k.lathe('lamp', *w, [(0.03, y + h), (0.09, y + h + 0.08), (0.09, y + h + 0.22), (0.02, y + h + 0.32)], 0xffe6b8, 6); H.lamps.append((*w, y + h + 0.2, 0.9)) if i % 2 == 0 else None
        d, e = Q[i], Z[i]
        if t == 0 and 0 < i < len(P) - 1:                                   # (the first ring is boxes: a low wall between two)
            nrm = (-(e[1] - d[1]), e[0] - d[0])
            for s_ in (1, -1): k.face('lit render', [(*d, y), (*e, y), (*e, nx), (*d, y + 1.5)], REDD, (nrm[0] * s_, nrm[1] * s_, 0))
    for r, h in ((9.15, 0.85), (10.2, 1.2)):
        S_ = shoe(r, 14, PRO + 1.2); acc = 0.0
        for a, b in zip(S_, S_[1:]):
            L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = max(1, int(L / 0.68)); l = Line(a, b, (0, 0))
            for j in range(n): s = L * (j + 0.5) / n; p0, p1 = l.p(s - 0.25), l.p(s + 0.25); m = (M - (p0[0] + p1[0]) / 2, min(0.0, CV - (p0[1] + p1[1]) / 2)); q = math.hypot(*m); N = (m[0] / q, m[1] / q); f = 0.0 if r < 10 else 0.35; count += 1; k.face('lit render', [(*p0, y + f), (*p1, y + f), (*p1, y + h), (*p0, y + h)], RED, (*N, 0)); k.face('lit render', [(*p0, y + h), (*p1, y + h), (p1[0] - N[0] * 0.1, p1[1] - N[1] * 0.1, y + h), (p0[0] - N[0] * 0.1, p0[1] - N[1] * 0.1, y + h)], dim(RED, 1.15), (0, 0, 1))
CEIL = Polygon(shoe(R1)); tiles(k, 'lit render', CEIL, lambda u, v: TOP + 0.9 * max(0.0, 1 - (math.hypot(u - M, (v + 14) * 0.75) / 8.0) ** 2), 1.6, IV, -1)
disc = lambda r, n=30: Polygon([(M + r * math.cos(2 * math.pi * i / n), -14 + r * math.sin(2 * math.pi * i / n)) for i in range(n)])
tiles(k, 'lit paint', disc(6.6).difference(disc(6.25)), TOP - 0.05, 3.0, GILT, -1)
chandelier(k, M, -14, 14.6, 2.0, TOP + 0.8, 18, 18); chandelier(k, M, -14, 15.8, 1.2, TOP + 0.8, 10, 10); chandelier(k, M, -14, 16.8, 0.6, TOP + 0.8, 4, 6)

# ---------------------------------------------------------------- the stalls: twelve rows on each hand, a clear way down the middle
for g in (-1, 1):
    for i in range(12):
        v = -7.4 - 1.02 * i; half = RG - 0.9 if v < CV else math.sqrt(max(0, (RG - 0.9) ** 2 - (v - CV) ** 2)); n = int((half - 2.35) / 0.58)
        if n < 1: continue
        a, b = M + g * 2.35, M + g * (2.35 + 0.58 * n); k.box('lit render', min(a, b), max(a, b), v - 0.45, v, F0 + 0.32, F0 + 0.46, dim(RED, 1.1), 'b')
        for j in range(n): x0, x1 = sorted((a + g * (0.58 * j + 0.03), a + g * (0.58 * j + 0.55))); k.box('lit render', x0, x1, v, v + 0.12, F0 + 0.1, F0 + 0.98, RED, 'b')
    for v0, v1, w in ((-7.0, -8.2, 5.6), (-8.2, -11.0, 7.2), (-11.0, -19.0, 8.4)): post(M + g * (2.3 + w) / 2, (v0 + v1) / 2, (w - 2.3) / 2, abs(v1 - v0) / 2, F0 + 1.2)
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
fr = line((M + R1, PRO), (M - R1, PRO), (0, 1)); c = R1; plate(k, fr, box(0, 9.0, 2 * R1, TOP + 0.3).difference(box(c - 6.22, 0, c + 6.22, ST + 9.9)), 'lit render', IV, 2.2)
back_ = line((M - 13, PRO - 1.1), (M + 13, PRO - 1.1), (0, -1)); plate(k, back_, box(-0.05, 16.7, 26.1, 21.0), 'lit render', NIGHT, 3.0); tiles(k, 'lit paint', box(M - 6.22, PRO - 1.15, M + 6.22, PRO), ST + 9.9, 2.0, GILT, -1)
for e in (-1, 1): fr.block(k, 'lit paint', *sorted((c + e * 6.22, c + e * 6.8)), 0, 0.22, ST, ST + 10.4, GILT, 'i'); fr.block(k, 'lit paint', *sorted((c + e * 7.0, c + e * 7.12)), 0, 0.12, ST, ST + 10.7, GILT, 'i')
fr.block(k, 'lit paint', c - 6.8, c + 6.8, 0, 0.22, ST + 9.9, ST + 10.45, GILT, 'i'); fr.block(k, 'lit paint', c - 1.6, c + 1.6, 0.05, 0.4, ST + 9.6, ST + 11.5, dim(GILT, 1.05), 'i'); fr.block(k, 'lit render', c - 0.9, c + 0.9, 0.4, 0.45, ST + 10.0, ST + 11.2, RED, 'i')
def cloth(u0, u1, v, y0, y1, col, N, folds, deep=0.16, part='lit render'):
    """A hanging cloth in folds from u0 to u1."""
    P = [(u0 + (u1 - u0) * i / (folds * 2), v + (deep if i % 2 else -deep) / 2) for i in range(folds * 2 + 1)]; ys = [y0, (y0 + y1) / 2, y1]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        for h0, h1 in zip(ys, ys[1:]): k.face(part, [(*a, h0), (*b, h0), (*b, h1), (*a, h1)], dim(col, 1.08 if i % 2 else 0.88), (0.35 * (1 if i % 2 else -1), N, 0))
for e in (-1, 1): cloth(*sorted((M + e * 4.7, M + e * 6.25)), PRO - 0.75, ST, ST + 9.9, RED, 1, 5); cloth(*sorted((M + e * 4.7, M + e * 6.25)), PRO - 0.8, ST, ST + 9.9, REDD, -1, 4)
cloth(M - 6.2, M + 6.2, PRO - 0.5, ST + 8.5, ST + 9.9, RED, 1, 16); k.box('lit paint', M - 6.2, M + 6.2, PRO - 0.6, PRO - 0.4, ST + 8.42, ST + 8.52, GILT, '')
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
def sky(i, j): return dim(mixed(0xf2b8b4, 0x5a66a8, min(1.0, max(0.0, j / 7.0))), 0.97 + 0.06 * rnd.random())
for j in range(8):
    y0, y1 = hz + 1.25 * j, hz + 1.25 * (j + 1)
    for i in range(10): bk.quad(k, 'lit render', 2.6 * i, 2.6 * (i + 1), y0, y1, sky(i, j)) if hasattr(bk, 'quad') else k.face('lit render', [bk.P(2.6 * i, 0, y0), bk.P(2.6 * i + 2.6, 0, y0), bk.P(2.6 * i + 2.6, 0, y1), bk.P(2.6 * i, 0, y1)], sky(i, j), (0, 1, 0))
for i in range(10):
    for j in range(3): k.face('lit render', [bk.P(2.6 * i, 0, ST + 1.07 * j), bk.P(2.6 * i + 2.6, 0, ST + 1.07 * j), bk.P(2.6 * i + 2.6, 0, ST + 1.07 * j + 1.07), bk.P(2.6 * i, 0, ST + 1.07 * j + 1.07)], mixed(0x4a5a92, 0xc9a3bd, j / 2), (0, 1, 0))
P_ = [(13 + 1.5 * math.cos(2 * math.pi * i / 20), hz + 5.4 + 1.5 * math.sin(2 * math.pi * i / 20)) for i in range(20)]
for a, b in zip(P_, P_[1:] + P_[:1]): k.face('lamp', [bk.P(13, 0.04, hz + 5.4), bk.P(a[0], 0.04, a[1]), bk.P(b[0], 0.04, b[1])], 0xfff3d6, (0, 1, 0))
for i in range(6): w = 1.3 - 0.13 * i; y = hz - 0.35 - 0.42 * i; k.face('lit paint', [bk.P(13 - w, 0.03, y), bk.P(13 + w, 0.03, y), bk.P(13 + w, 0.03, y + 0.1), bk.P(13 - w, 0.03, y + 0.1)], 0xffe9c8, (0, 1, 0))
for i in range(26): s, h = i * 1.0 + 0.3 * rnd.random(), 0.9 + 1.3 * rnd.random(); k.face('lit render', [bk.P(s - 0.75, 0.02, hz - 0.05), bk.P(s + 0.75, 0.02, hz - 0.05), bk.P(s, 0.02, hz + h)], mixed(0x46527e, 0x5d6a92, rnd.random()), (0, 1, 0))
wall((M - 13, -53.6), (M + 13, -53.6), (0, 1), ST + 9)
tiles(k, 'lit render', STAGE, 20.9, 4.0, 0x2a2638, -1)
for u, v, n in ((1.4, DOCK - 5.0, 3), (22.6, -34.8, 2)):                    # (cases on wheels behind the cloths)
    for i in range(n): k.box('lit wood', u - 0.6, u + 0.6, v - 0.45 + 1.1 * i, v + 0.45 + 1.1 * i, ST + 0.12, ST + 1.0 + 0.2 * (i % 2), (0x4d5a78, 0x6a4a58, 0x3f4a4e)[i % 3], 'b')
    post(u, v + 0.55 * (n - 1), 0.65, 0.5 + 0.55 * (n - 1), ST + 1.3)
strip(k, (24.4, DOCK), (30.2, DOCK), 9.95, 0.14, 1.6); [H.lamps.append(p) for p in ((M, -29.8, ST + 9.3, 8.0), (M - 9.5, -46.0, ST + 8.0, 7.0), (M + 9.5, -46.0, ST + 8.0, 7.0), (M + 10.5, -31.0, ST + 8.0, 4.0), (M - 10.5, -31.0, ST + 8.0, 4.0))]
print('seats', count); done(power=1.5)
