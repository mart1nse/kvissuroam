"""The Central Market's fifth hall, the meat pavilion (tools/riga/blender/tirguskit.py): the same hangar lower and longer, lying across the others, with a second great
window in the middle of its long side to the square; behind it the terrace, the cold store along the canal with its loading ramp, and a tower at each of its ends.

    /tmp/bv/bin/python tools/riga/blender/tirgus3.py
"""
import math

from riga import Kit, Site, dim
from tirguskit import AWN, FRAME, GLASS, HALL, end, finish, foot, great, mark, near, roof, sash, side, stencil, table
from warekit import hide

S = Site('tirgus3', (1120.0, 746.0), 5.0); K = {n: Kit(S.y0) for n in ('m1', 'm1fine', 'm2', 'm2fine')}
DEG = -127.07; O = (1090.1 + 17.5 * math.cos(math.radians(-126.67)), 799.7 + 17.5 * math.sin(math.radians(-126.67)))
A = S.turn(K['m1'], O, DEG, K['m1fine']); N = S.turn(K['m2'], O, DEG, K['m2fine'])        # (u across the hall, to the canal; v along it, from the tram's street)
P = lambda u, v: (lambda p: (p[0] + S.o[0], p[1] + S.o[1]))(A.P(u, v))
CREAM, ROSE, SLATE, FLASH = 0xe6d8ae, 0xddc3aa, 0x747e8a, 0xa3adb4; V0, V1 = 0.75, 112.3
MEAT = dict(HALL, W=15.8, blk=(10.4, 16.2), line=[(15.0, 14.5), (11.0, 21.5), (0.0, 25.0)], roof=[(16.6, 13.75), (14.6, 14.25), (9.8, 20.55), (0.0, 22.6)], arch=(10.3, 12.35, 12.6, 22.1), piers=(2.15, 5.15, 8.1), pier=0.66,
            pil=((5.35, 0.8), (7.95, 0.8)), band=11.7, corn=12.7, top=14.5, B=6.6, port=(3.1, 1.95, 0.55), wins=((4.02, 1.35, 7.2, 10.95), (6.65, 1.45, 7.2, 10.95), (9.25, 1.35, 7.2, 10.95)), flute=(6.9, 10.95), wall=CREAM, trim=ROSE, roofc=SLATE, sheet=FLASH, back=2.0)
end(A, V0, -1, 5.1, H=MEAT, through=True, seed=3, dentil=True); end(A, V1, 1, 5.15, H=MEAT, through=True, seed=9, dentil=True)
sky = lambda vs: [(-1, v, v + 0.95, 1) for v in vs]
roof(A, V0 + 1.9, V1 - 1.9, H=MEAT, vent=(0.9, 23.1), lights=[*sky([23.0 + 2.6 * i for i in range(6)]), *sky([76.5 + 2.6 * i for i in range(6)]), *[(1, v, v + 0.95, 1) for v in [16.0 + 5.4 * i for i in range(16)]]])
T0, T1 = 42.0, 71.2; P0, P1 = (6.0, 14.6), (98.6, 107.2)
side(A, -1, 6.0, T0, 5.15, H=MEAT, items=[('win', 17.2 + 4.05 * i) for i in range(6)], seed=5, pipes=(15.0, 41.3)); side(A, -1, T1, 107.2, 5.15, H=MEAT, items=[('win', 75.7 + 4.05 * i) for i in range(6)], seed=6, pipes=(71.9, 98.2))
side(A, 1, 6.0, 107.2, 5.0, H=dict(MEAT, W=16.4), seed=7, plain=10.5)

# the small gabled fronts beside its corner blocks: two tall windows, three slits under the gable
for v0, v1 in (P0, P1):
    F = A.front((-15.8, v0), (-15.8, v1), [(0, 14.2), ((v1 - v0) / 2, 15.75), (v1 - v0, 14.2)], 4.4, ROSE, proud=0.45, yg=lambda s: 5.15, foot=0.94, seed=int(v0), lit=0.3); m = F.L / 2
    for s in (-1.75, 1.75): stencil(F, m + s, 1.8, 7.4, 11.3); mark(F, m + s, 11.65, 12.4)
    for s in (-1, 0, 1): o = F.cut(m + s * 0.95, 0.42, 13.3, 14.5, depth=0.25); F.glaze(o, 0.25, GLASS, lit=False, curtain=False)
    for s in (0.35, m, F.L - 0.35): F.box('plaster', s - 0.35, s + 0.35, 0, 0.16, 4.6, 12.3, dim(ROSE, 1.04), 'bt')
    foot(F, 1.2); F.mould(0, F.L, 12.35, [(0.0, 0.0), (0.16, 0.05), (0.2, 0.2), (0.38, 0.32), (0.38, 0.48), (0.0, 0.54)], dim(ROSE, 1.06)); F.copings(dim(ROSE, 1.05), 0.16, 0.14, -0.4); F.done()
    for a, b, g in ((v0, (v0 + v1) / 2, -1), (v1, (v0 + v1) / 2, 1)): A.face('paint', [(-16.05, a, 14.15), (-16.05, b, 15.7), (-13.6, b, 15.7), (-14.7, a, 14.15)], dim(SLATE, 1.05), (0, g, 4))

# the second great window, in the middle of the long side
L = T1 - T0; m = L / 2; F = A.front((-16.0, T0), (-16.0, T1), [(0, 19.0), (2.1, 19.0), (2.11, 19.75), (m, 23.2), (L - 2.11, 19.75), (L - 2.1, 19.0), (L, 19.0)], 4.4, CREAM, proud=0.65, yg=lambda s: 5.15, foot=0.93, seed=31, lit=0.35)
great(F, m, 9.3, 14.35, 14.6, 20.7, (2.55, 6.0), 0.6, CREAM)
for s in (1.05, L - 1.05): F.box('plaster', s - 1.05, s + 1.05, 0, 0.3, 4.5, 18.6, ROSE, 'b'); near(F).box('plaster', s - 0.55, s + 0.55, 0, 0.42, 14.6, 17.6, dim(ROSE, 1.06), 'b')
for i in range(3):
    for h in (-1, 1): s = m + h * (4.6 + 3.55 * i); stencil(F, s, 1.75, 7.4, 11.4); mark(F, s, 11.7, 12.45); F.box('plaster', s + h * 1.775 - 0.42, s + h * 1.775 + 0.42, 0, 0.2, 4.5, 12.7, ROSE, 'bt')
F.cut(m, 3.6, 5.1, 8.0, depth=0.6, floor=False);      # (the door to the square stands open: tirgusin.py)
 stencil(F, m, 3.6, 8.7, 11.4, nx=6, ny=6, lit=True); F.box('stone', m - 2.4, m + 2.4, 0, 1.4, 8.15, 8.32, 0xc9d3d6, '')
for h in (-1, 1): F.box('plaster', m + h * 2.4 - 0.45, m + h * 2.4 + 0.45, 0, 0.3, 4.5, 12.7, ROSE, 'bt'); F.lantern(m + h * 2.4, 8.4)
foot(F, 1.2); F.mould(0, L, 12.75, [(0.0, 0.0), (0.16, 0.05), (0.2, 0.26), (0.46, 0.4), (0.46, 0.62), (0.56, 0.68), (0.56, 0.84), (0.0, 0.9)], dim(ROSE, 1.06)); F.copings(dim(CREAM, 1.05), 0.18, 0.16, -0.45); F.done(rows=[13.6])
c = (T0 + T1) / 2; hv = (T1 - T0) / 2 - 0.35
for g in (-1, 1):
    e, r = c + g * hv, c + g * hv * (1 - 0.69)
    A.face('paint', [(-16.3, e, 18.0), (-16.3, r, 20.55), (-9.7, r, 20.6), (-11.7, e, 18.0)], dim(SLATE, 1.03), (0, g, 4)); A.face('paint', [(-16.3, r, 20.55), (-16.3, c, 21.7), (-4.2, c, 21.75), (-9.7, r, 20.6)], dim(SLATE, 1.06), (0, g, 4))
    A.face('plaster', [(-16.3, e, 13.6), (-14.6, e, 14.2), (-11.7, e, 18.02), (-16.3, e, 18.02)], dim(CREAM, 0.97), (0, g, 0)); A.box('paint', -16.5, -11.4, e - 0.2, e + 0.2, 17.85, 18.1, FLASH, '')
    for s in ((0, 0.33), (0.33, 0.66), (0.66, 1)): A.face('plaster', [(-16.35, e + (c - e) * s[0], 17.95 + 3.7 * s[0]), (-16.35, e + (c - e) * s[1], 17.95 + 3.7 * s[1]), (-16.35, e + (c - e) * s[1], 19.6 + 3.4 * s[1]), (-16.35, e + (c - e) * s[0], 18.9 + 4.1 * s[0])], dim(CREAM, 0.95), (1, 0, 0))

# ---------------------------------------------------------------- behind it: the terrace over the loading yard, the cold store along the canal
PALE, LINE, TAR = 0xe9e3d4, 0xf0ebdf, 0x9aa1a6; G = 4.15
def flat(u0, u1, v0, v1, y, c=TAR, n=1):
    for i in range(n): a, b = v0 + (v1 - v0) * i / n, v0 + (v1 - v0) * (i + 1) / n; N.face('paint', [(u0, a, y), (u1, a, y), (u1, b, y), (u0, b, y)], dim(c, 0.97 + 0.05 * (i % 2)), (0, 0, 1))
flat(15.9, 28.0, 2.6, 108.0, 10.62, n=14)
for g, v, w0, w1, gy in ((-1, 2.6, 16.2, 27.4, 4.9), (1, 108.0, 16.2, 27.4, 4.95)):         # (its two ends: arches of concrete, the yard in the dark behind them)
    a, b = ((w1, v), (w0, v)) if g < 0 else ((w0, v), (w1, v)); F = N.front(a, b, 11.0, 4.0, LINE, proud=0.0, yg=lambda s: gy, foot=0.92, seed=40 + g); w = F.L / 3
    for i in range(3):
        o = F.cut(w * (i + 0.5), w - 0.9, gy + 0.05, 9.6, 'round', (w - 0.9) / 2, 0.8)
        if i == 1 or g < 0: F.glaze(o, 0.8, lit=True if g < 0 else None, curtain=False); F.bars(o, 0.8, 0.68, FRAME, [(w * (i + 0.5) + x, 0.07) for x in (-0.7, 0, 0.7)], [(gy + 2.5, 0.1)], 0.1)
        else: F.pane(o, o['s0'], o['s1'], gy, 9.6, 0.8, 0x8b9199, 'boards')
        F.casing(o, 0.24, dim(LINE, 1.05), 0.1)
    F.box('concrete', 0, F.L, 0, 0.55, 10.35, 11.0, dim(LINE, 1.04), ''); F.plinth(0.7, 0xb5b0a8, 0.08); F.done()
    if g < 0: [F.awning(w * i + 0.35, w * (i + 1) - 0.35, 8.0, AWN[(0, 2, 1)[i]], out=1.5, drop=0.55, stripe=0xfaf4e8) for i in range(3)]
rail = N.small()
for v in (2.75, 107.85): rail.bar('metal', (16.6, v, 11.95), (27.3, v, 11.95), 0.05, 0.05, 0xaeb9be, ''); rail.bar('metal', (16.6, v, 11.5), (27.3, v, 11.5), 0.035, 0.035, 0xaeb9be, ''); [rail.box('metal', 16.6 + 1.78 * i - 0.025, 16.6 + 1.78 * i + 0.025, v - 0.025, v + 0.025, 11.0, 11.95, 0xaeb9be, 'bt') for i in range(7)]
for v0, v1, u, y, sgn in ((2.6, 10.7, 27.7, 11.0, 1), (102.7, 108.0, 27.7, 11.0, 1)):
    F = N.front((u, v1), (u, v0), y, 3.6, LINE, proud=0.0, yg=lambda s: 4.6, foot=0.92, seed=int(v0)); [F.win(s, 1.5, 7.2, 9.2, panes=(2, 2), frame=FRAME, depth=0.22) for s in (F.L * 0.28, F.L * 0.72)]; F.box('concrete', 0, F.L, 0, 0.5, 10.4, 11.0, dim(LINE, 1.04), ''); F.plinth(0.9, 0xb5b0a8, 0.08); F.done()
for i in range(6): v = 24.0 + 13.5 * i; N.box('paint', 20.5, 22.1, v, v + 2.2, 10.6, 11.7, 0xc6cdd0, 'b')

C0, C1 = 27.5, 36.3; Va, Vb = 19.3, 94.0; H1, H0 = 18.9, 16.35
F = N.front((C1, Vb), (C1, Va), H0, 3.4, PALE, proud=0.0, yg=lambda s: 5.2, foot=0.94, seed=51, lit=0.4); L = F.L; k = 12; w = L / k
for i in range(k):
    s = w * (i + 0.5); o = F.cut(s, 2.9, 9.75, 11.45, depth=0.25); F.glaze(o, 0.25); F.bars(o, 0.25, 0.17, FRAME, [(o['s0'] + 0.97, 0.09), (o['s1'] - 0.97, 0.09)], [], 0.09); F.box('stone', s - 1.6, s + 1.6, 0, 0.1, 9.62, 9.75, dim(PALE, 1.04), '')
    if i % 3 == 1: F.door(s, 2.4, 5.3, 7.9, col=0x8fa6a8, kind='plank', leaves=2, depth=0.28)
    else: o = F.cut(s, 3.3, 5.95, 7.9, depth=0.25); F.glaze(o, 0.25, lit=F.rnd.random() < 0.6); F.bars(o, 0.25, 0.17, FRAME, [(o['s0'] + 1.1, 0.09), (o['s1'] - 1.1, 0.09)], [], 0.09)
    for j in range(3): c_ = s + (j - 1) * w / 3; o = F.cut(c_, w / 3 - 0.35, 15.05, 15.85, depth=0.2); F.glaze(o, 0.2, dim(GLASS, 0.95), lit=False, curtain=False); F.bars(o, 0.12 + 0.08, 0.12, FRAME, (), (), 0.07)
F.string(0, L, 12.25, LINE, 0.14, 0.28); F.string(0, L, 14.75, LINE, 0.1, 0.18); F.done(rows=[12.6])
n = 25
for i in range(n): a, b = Va + (Vb - Va) * i / n, Va + (Vb - Va) * (i + 1) / n; N.face('paint', [(C1 + 0.55, a, H0 + 0.02), (C1 + 0.55, b, H0 + 0.02), (24.9, b, 19.15), (24.9, a, 19.15)], dim(0xaab4ba, 0.95 + 0.05 * (i % 3)), (0.24, 0, 1))
N.box('paint', C1 + 0.35, C1 + 0.6, Va, Vb, H0 - 0.2, H0 + 0.05, 0x8d979c, 'ew'); N.face('paint', [(C1, Va, H0 - 0.02), (C1, Vb, H0 - 0.02), (C1 + 0.55, Vb, H0 - 0.02), (C1 + 0.55, Va, H0 - 0.02)], dim(PALE, 0.8), (0, 0, -1))
F = N.front((25.3, Va), (25.3, Vb), 19.05, 10.4, PALE, proud=0.0, yg=lambda s: 10.62, foot=0.95, seed=52, lit=0.2)
for i in range(14): s = F.L * (i + 0.5) / 14; o = F.cut(s, 3.6, 16.6, 18.0, depth=0.2); F.glaze(o, 0.2, GLASS, lit=False, curtain=False); F.bars(o, 0.12 + 0.08, 0.12, FRAME, (), (), 0.08); (F.door(s, 1.6, 10.7, 13.0, col=0x8fa6a8, depth=0.2) if i % 4 == 1 else stencil(F, s, 1.6, 12.2, 13.7, nx=2, ny=2, lit=None))
F.done()
for v, g in ((Va + 0.02, -1), (Vb - 0.02, 1)): N.face('plaster', [(25.3, v, 10.4), (C1, v, 3.4), (C1, v, H0), (25.3, v, 19.05)], PALE, (0, g, 0)); N.box('plaster', C1 - 0.35, C1 + 0.08, v - 0.2, v + 0.2, 3.4, H0, LINE, 'bt')
# the loading ramp: its canopy, its deck, the wall along the lane
for i in range(k):
    a, b = Va + (Vb - Va) * i / k, Va + (Vb - Va) * (i + 1) / k; N.face('sheet', [(C1, a, 8.75), (C1, b, 8.75), (C1 + 2.5, b, 8.4), (C1 + 2.5, a, 8.4)], dim(0xb3c4c8, 0.96 + 0.05 * (i % 2)), (0.1, 0, 1)); N.face('paint', [(C1, a, 8.6), (C1, b, 8.6), (C1 + 2.45, b, 8.25), (C1 + 2.45, a, 8.25)], dim(PALE, 0.85), (0, 0, -1)); N.bar('metal', (C1 + 0.05, a + 0.1, 9.6), (C1 + 2.3, a + 0.1, 8.42), 0.07, 0.07, 0x9aa6a8, ''); N.face('concrete', [(C1, a, 5.2), (C1, b, 5.2), (C1 + 3.1, b, 5.2), (C1 + 3.1, a, 5.2)], dim(0xc9c4bb, 0.97 + 0.05 * (i % 2)), (0, 0, 1))
N.box('sheet', C1 + 2.42, C1 + 2.56, Va, Vb, 8.2, 8.45, 0x8d9fa4, 'ns'); f = N.small()
R0, R1 = C1 + 3.1, C1 + 3.4
F = N.front((R1, Vb), (R1, Va), 6.05, 3.2, 0xdcd4c6, proud=0.0, yg=lambda s: 4.2, foot=0.9, seed=53, part='concrete'); F.done()
N.face('concrete', [(R0, Va, 5.2), (R0, Vb, 5.2), (R0, Vb, 6.05), (R0, Va, 6.05)], 0xd2cabd, (-1, 0, 0)); N.box('sheet', R0 - 0.08, R1 + 0.1, Va, Vb, 6.03, 6.13, 0x9fb6c0, 'ns')
for i in range(19): v = Va + (Vb - Va) * (i + 0.5) / 19; f.box('concrete', R1 - 0.02, R1 + 0.07, v - 0.12, v + 0.12, 3.6, 6.03, 0xe2dbce, 'bt')
S.wall(P(R1, Va), P(R1, Vb), top=6.1, both=True)

# the two towers at its ends: a gable to the canal and one to the yard, four rows of small windows, the topmost round-headed
for v0, v1, gs, sgn in ((10.7, 19.3, 4.5, -1), (94.0, 102.7, 4.4, 1)):
    vm = (v0 + v1) / 2; w = v1 - v0
    for u, a, b, y0 in ((35.2, v1, v0, 3.4), (18.6, v0, v1, 10.4)):
        F = N.front((u, a), (u, b), [(0, 18.2), (w / 2, 20.95), (w, 18.2)], y0, PALE, proud=0.0, yg=lambda s: gs if y0 < 9 else 10.62, foot=0.94, seed=int(v0 + u), lit=0.35)
        for r, (h0, h1, sh) in enumerate(((5.6, 7.3, None), (8.9, 10.5, None), (12.1, 13.7, None), (15.2, 16.9, 'round'))):
            if h0 < y0 + 1: continue
            for s in (w * 0.3, w * 0.7):
                o = F.cut(s, 1.15, h0, h1, sh, 0.5 if sh == 'round' else 0, 0.25); F.glaze(o, 0.25); F.bars(o, 0.17 + 0.08, 0.17, FRAME, (), (), 0.07); F.bars(o, 0.25, 0.18, FRAME, [(s, 0.06)], [(h1 - 0.62, 0.06)], 0); F.box('stone', s - 0.7, s + 0.7, 0, 0.1, h0 - 0.12, h0, LINE, '')
        o = F.cut(w / 2, 0.8, 18.35, 19.15, 'round', 0.4, 0.2); F.glaze(o, 0.2, GLASS, lit=False, curtain=False); F.casing(o, 0.14, LINE, 0.06); F.string(0, w, 11.55, LINE); F.string(0, w, 17.75, LINE); F.copings(LINE, 0.14, 0.12, -0.35); F.done()
    for v, a, b in ((v0, 35.2, 18.6), (v1, 18.6, 35.2)):
        F = N.front((a, v), (b, v), 18.25, 3.6, PALE, proud=0.0, yg=lambda s: gs, foot=0.94, seed=int(v) + 7)
        if (v == v0) == (sgn < 0):
            s = F.L * (0.36 if sgn < 0 else 0.64); F.door(s, 1.3, gs + 0.25, gs + 2.7, col=0x8fa6a8, depth=0.25); F.box('stone', s - 1.0, s + 1.0, 0, 0.7, gs + 2.95, gs + 3.1, LINE, ''); F.box('concrete', s - 0.9, s + 0.9, 0, 1.0, gs - 0.5, gs + 0.22, 0xc9c4bb, 'b')
            o = F.cut(s, 0.9, 14.2, 15.1, 'round', 0.45, 0.2); F.glaze(o, 0.2, GLASS, lit=False, curtain=False); F.casing(o, 0.16, LINE, 0.07); F.string(0, F.L, 11.55, LINE); F.plinth(0.9, 0xb5b0a8, 0.08); F.pipe(0.5, gs, 18.0, 0xb9c2c4)
        F.cornice(0, F.L, 17.9, LINE, 0.3, 0.3); F.done()
    for g in (-1, 1):
        for i in range(3): a, b = 18.3 + 5.75 * i, 18.3 + 5.75 * (i + 1); N.face('paint', [(a, vm + g * (w / 2 + 0.35), 18.1), (b, vm + g * (w / 2 + 0.35), 18.1), (b, vm, 21.0), (a, vm, 21.0)], dim(0xaab4ba, 0.95 + 0.05 * i), (0, g * 0.6, 1))

# ---------------------------------------------------------------- the stalls under their own roof along the square
for v0, v1, c in ((15.5, 41.0, AWN[2]), (41.0, 53.3, AWN[1]), (59.6, 71.0, AWN[1]), (71.0, 96.5, AWN[0])):
    n = max(1, round((v1 - v0) / 2.6)); um, h = -19.3, 2.3
    for i in range(n):
        a, b = v0 + (v1 - v0) * i / n, v0 + (v1 - v0) * (i + 1) / n
        for g in (-1, 1): A.face('sheet', [(um, a, 7.85), (um, b, 7.85), (um + g * h, b, 7.2), (um + g * h, a, 7.2)], dim(0xb58f7c, 0.95 + 0.08 * (i % 2)), (g * 0.28, 0, 1)); A.face('sheet', [(um + g * h, a, 7.2), (um + g * h, b, 7.2), (um + g * h, b, 6.92), (um + g * h, a, 6.92)], c if i % 2 else 0xfaf4e8, (g, 0, 0))
        A.face('paint', [(um - h, a, 7.17), (um - h, b, 7.17), (um + h, b, 7.17), (um + h, a, 7.17)], 0xd8c8b4, (0, 0, -1)); A.box('plaster', um + 0.5, um + 0.7, a + 0.05, b - 0.05, 5.1, 7.17, dim(0xe8dccb, 0.96 + 0.06 * (i % 2)), 'bt')
        T = A.turn((um - 1.1, (a + b) / 2), -90); table(T, 0, 0, (b - a) * 0.88, 1.15, 5.12, seed=int(v0) + i, flowers=(i + int(v0)) % 5 == 3)
        for u in (um - h + 0.1, um + h - 0.1): A.box('metal', u - 0.035, u + 0.035, a - 0.035, a + 0.035, 5.0, 7.2, 0x7f8f88, 'bt')
    S.wall(P(um + 0.7, v0), P(um - 1.75, v0), P(um - 1.75, v1), P(um + 0.7, v1), P(um + 0.7, v0), top=7.8)

hide(S, (1119.6, 744.3))
finish(S, K)
