"""The Old Market Hall by the South Harbour (tools/hel/blender/hel.py): its striped brick ends with three arched doors, the cross house in its middle, and between them
the long aisles of dark timber over yellow brick with the red lozenges, under a raised row of windows. Size and heights from the laser flight, the rest from street photographs.

Its four doors stand open (27 Dec 2026): what is inside is in_halli.py's.

    /tmp/bv/bin/python tools/hel/blender/halli.py
"""
import math

from hel import M, Kit, Site, dim
from shapes import curve, reveal, ring

S = Site('halli', (395.9, 10322.9), 3.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, S.o, -1.24, f)
BRICK, CREAM, YELLOW, RED, POST, FRAME, ROOF, DARK = 0xa85a48, 0xeadfc6, 0xd9b36a, 0x9c4f3c, 0x5c4d42, 0x4b4139, 0x5f6166, 0x33302e
Y0, EA, L2, W2 = 2.78, 6.3, 42.85, 8.0                                                  # the street, the aisles' eaves, half its length, half its width
FL, HEAD, WAY = 2.35, 5.55, 3.3                                                         # (the floor inside, and how high and how wide its doors stand open)
yg = lambda F: (lambda s: min(M.ground(*(F.a[c] + F.d[c] * s + S.o[c] for c in (0, 1))), Y0 + 0.4))


def bands(F, s0, s1, y0, y1, step=0.62, h=0.24, p=0.05):
    """Cream courses over red brick."""
    y = y0 + 0.2
    while y + h < y1: F.box('plaster', s0 - 0.03, s1 + 0.03, 0, p, y, y + h, CREAM, 'b'); y += step


def arched(F, m, w, y0, spring, col=DARK, glass=True, case=0.3, stones=3, depth=0.5, open_=False):
    """An arched opening with its ring of light and red stones, a dark glazed door or window in it."""
    top = spring + w / 2; o = F.cut(m, w, y0, top, 'round', w / 2, depth, floor=not open_); y1 = HEAD if open_ else y0
    A, B = curve(m, w / 2, spring, spring, top), curve(m, w / 2 + case, spring, spring, top + case); ring(F, 'plaster', A, B, 0.05, CREAM, stones, 1); reveal(F, 'plaster', B, 0.0, 0.05, CREAM, False)
    F.quad('glass' if glass else 'wood', [(m - w / 2, -depth, y1), (m + w / 2, -depth, y1), *[(s, -depth, y) for s, y in A[::-1][1:-1] if y > y1 + 0.01]], 0x3d4650 if glass else col, F.dirs()[0])
    n = max(2, round(w / 0.6)); q = lambda a, b, y, z: F.box('metal', a, b, -depth, -depth + 0.07, y, z, col, 'b')
    for i in range(n + 1): s = m - w / 2 + w * i / n; h = spring + math.sqrt(max(0.0, (w / 2) ** 2 - (s - m) ** 2)); q(max(m - w / 2, s - 0.05), min(m + w / 2, s + 0.05), y1, h) if h > y1 else 0
    for y in (HEAD - 0.06,) if open_ else (y0, y0 + (spring - y0) * 0.36, spring - 0.08): q(m - w / 2, m + w / 2, y, y + (0.5 if y == y0 else 0.12))


def end(a, b, seed):
    """One end of the hall: three arched doors, a tall window under a small gable, side walls with round windows and steps."""
    m = W2; E = [(2.05, 10.8, 8.3), (5.3, 8.3, 7.35), (7.0, 7.35, 6.5)]; up = [(m + g * (d + o), y) for g in (-1, 1) for d, hi, lo in E for o, y in ((-0.005, hi), (0.005, lo))]
    F = T.front(a, b, [(0.0, 6.5), *sorted(up), (2 * m, 6.5)], Y0 - 0.5, BRICK, part='brick', proud=0.0, yg=yg(T.front(a, b, 1, 0, 0)), seed=seed); L = F.L
    arched(F, m, WAY, FL, 4.62, open_=True); F.plinth(0.62, 0x8f8a86, 0.06); [arched(F, m + g * 4.05, 1.9, Y0 + 0.05, 4.75) for g in (-1, 1)]
    for s0, s1 in ((0.0, m - 5.35), (m - 2.75, m - 2.0), (m + 2.0, m + 2.75), (m + 5.35, L)): bands(F, s0 + 0.03, s1 - 0.03, 3.4, 6.35)
    F.cornice(0, L, 6.42, CREAM, 0.4, 0.32)
    F.win(m, 2.0, 7.35, 9.9, panes=(3, 4), head='round', rise=1.0, depth=0.35, case=0.28, cc=CREAM, cp=0.06, frame=FRAME, sill=CREAM); F.box('plaster', m - 1.35, m + 1.35, 0, 0.1, 6.85, 7.2, CREAM, 'b')
    for g in (-1, 1): bands(F, m + g * 1.72 - 0.3, m + g * 1.72 + 0.3, 6.95, 9.9)
    for g in (-1, 1):                                                                   # (the round windows, the steps down to the corner and what stands on them)
        c = m + g * 3.75; R = [(c + 0.62 * math.cos(2 * math.pi * i / 16), 7.35 + 0.62 * math.sin(2 * math.pi * i / 16)) for i in range(17)]; o = lambda r: [(c + (s - c) * r, 7.35 + (y - 7.35) * r) for s, y in R]
        F.quad('glass', [(s, 0.03, y) for s, y in R[:-1]], 0x3d4650, F.dirs()[0]); ring(F, 'plaster', R, o(1.5), 0.08, CREAM); reveal(F, 'plaster', o(1.5), 0, 0.08, CREAM, False)
        for a0, a1, y in ((2.05, 5.3, 8.3), (5.3, 7.0, 7.35), (7.0, L / 2, 6.5)):
            q = sorted((m + g * a0, m + g * a1)); F.box('plaster', q[0], q[1], -0.4, 0.16, y, y + 0.22, CREAM, ''); e = m + g * (a1 - 0.3); u = F.P(e, -0.1, 0)
            f.lathe('plaster', u[0], u[1], [(0.24, y + 0.2), (0.24, y + 0.5), (0.13, y + 0.62), (0.26, y + 0.85), (0.2, y + 1.08), (0.05, y + 1.3)], CREAM, 8)
        F.win(m + g * 6.75, 0.75, 4.1, 5.5, panes=(1, 2), depth=0.2, case=0.18, cc=CREAM, cp=0.1, frame=CREAM, hood='tri')
    F.done(); t = S.turn(k, S.o, -1.24, f); r = math.degrees(math.atan2(F.d[1], F.d[0])); c = F.P(m, 0, 0); t = S.turn(k, (c[0] + S.o[0], c[1] + S.o[1]), r, f)
    t = t.turn((0, 0), 180) if (t.D((0, 1, 0))[0] * F.n[0] + t.D((0, 1, 0))[1] * F.n[1]) < 0 else t
    t.gable(-2.1, 2.1, 0.02, 10.75, 11.75, CREAM, p=0.45, t=0.32, back=1.4, field=CREAM, roof=ROOF, blocks=False); t.box('plaster', -0.45, 0.45, -0.7, 0.3, 11.7, 12.3, CREAM, 'b'); t.lathe('plaster', 0, -0.2, [(0.4, 12.3), (0.5, 12.42), (0.2, 12.55), (0.33, 12.85), (0.24, 13.1), (0.05, 13.3)], CREAM, 9)
    t.box('brick', -2.0, 2.0, -1.4, -0.35, 6.3, 10.8, BRICK, 'bs')


def aisle(a, b, seed):
    """A long side: timber posts, lozenges of red brick in yellow, a row of windows over them; the lean-to roof, the raised windows and the upper roof."""
    F = T.front(a, b, EA, Y0 - 0.5, YELLOW, part='brick', proud=0.0, yg=yg(T.front(a, b, 1, 0, 0)), seed=seed, foot=0.92); L = F.L; n = 14; w = L / n; N = F.dirs()[0]; G = Leaf_(F)
    F.zone(4.72, EA, POST, 'wood')
    for i in range(n):
        m = (i + 0.5) * w; c = 3.88; W, H = w / 2 - 0.16, 0.74
        for r, th in ((1.0, 0.24), (0.52, 0.24)):                                         # (two lozenges a bay, their lines a stretcher thick)
            for gx in (-1, 1):
                for gy in (-1, 1):
                    p = lambda e, o: (m + gx * (W * r * e - o * 0.0), 0.02, c + gy * (H * r * (1 - e)) + o)
                    G('brick', [p(0, -th / 2), p(1, -th / 2), p(1, th / 2), p(0, th / 2)], RED, N)
        G('brick', [(m - 0.17, 0.02, c - 0.09), (m + 0.17, 0.02, c - 0.09), (m + 0.17, 0.02, c + 0.09), (m - 0.17, 0.02, c + 0.09)], RED, N)
        for g in (-1, 1): F.win(m + g * w / 4, w / 2 - 0.26, 4.98, 6.02, panes=(2, 2), depth=0.1, frame=FRAME, fw=0.07, lit=False)
    for i in range(n + 1): s = min(max(i * w, 0.09), L - 0.09); F.box('wood', s - 0.09, s + 0.09, 0, 0.1, 3.0, EA, POST, 'b')
    F.box('wood', 0, L, 0, 0.12, 4.68, 4.86, POST, 'b'); F.box('wood', 0, L, 0, 0.12, 3.02, 3.16, POST, 'b'); F.box('wood', 0, L, 0, 0.14, EA - 0.2, EA, POST, 'b'); F.box('stone', 0, L, 0, 0.1, Y0 - 0.5, 3.02, 0x9a958e, 'b')
    for i in range(0, n + 1, 3): F.pipe(min(max(i * w, 0.3), L - 0.3), Y0 + 0.1, EA - 0.05, 0x7a4f45)
    F.gutter(0, L, EA + 0.02, 0x4a4844, o=0.62, r=0.07); F.done(ends='', cap=False)
    # what is over it: d metres in from the wall
    P = lambda s, d, y: F.P(s, -d, y); K = F.k; n0 = F.n; g = 1.2 / 3.4
    K.face('metal', [P(0, -0.65, EA), P(L, -0.65, EA), P(L, 3.4, EA + 1.15), P(0, 3.4, EA + 1.15)], ROOF, (n0[0] * 0.3, n0[1] * 0.3, 1)); K.face('wood', [P(0, -0.65, EA - 0.03), P(L, -0.65, EA - 0.03), P(L, 0, EA), P(0, 0, EA)], POST, (0, 0, -1))
    K.face('glass', [P(0, 3.4, 7.55), P(L, 3.4, 7.55), P(L, 3.4, 8.6), P(0, 3.4, 8.6)], 0x4b5863, (*n0, 0)); m2 = 28
    for y0, y1 in ((7.4, 7.62), (8.5, 8.72)): K.face('wood', [P(0, 3.33, y0), P(L, 3.33, y0), P(L, 3.33, y1), P(0, 3.33, y1)], FRAME, (*n0, 0))
    for i in range(m2 + 1):
        s = min(max(L * i / m2, 0.07), L - 0.07); w_ = 0.07 if i % 2 == 0 else 0.045; f.face('wood', [P(s - w_, 3.34, 7.5), P(s + w_, 3.34, 7.5), P(s + w_, 3.34, 8.6), P(s - w_, 3.34, 8.6)], FRAME, (*n0, 0))
        if i % 4 == 1 and i < m2: K.face('glass', [P(s, 3.33, 8.45), P(s + L / m2, 3.33, 8.45), P(s + L / m2, 2.75, 8.1), P(s, 2.75, 8.1)], 0x9aa6ae, (n0[0] * 0.4, n0[1] * 0.4, 1))
    K.face('metal', [P(0, 2.85, 8.62), P(L, 2.85, 8.62), P(L, W2, 9.95), P(0, W2, 9.95)], dim(ROOF, 1.05), (n0[0] * 0.27, n0[1] * 0.27, 1)); K.face('wood', [P(0, 2.85, 8.5), P(L, 2.85, 8.5), P(L, 2.85, 8.62), P(0, 2.85, 8.62)], POST, (*n0, 0)); K.face('wood', [P(0, 2.85, 8.5), P(L, 2.85, 8.5), P(L, 3.4, 8.6), P(0, 3.4, 8.6)], POST, (0, 0, -1))


def Leaf_(F): return lambda part, pts, col, out: f.face(part, [F.P(*p) for p in pts], col, out)


CV, CU = 5.4, 9.1; TOPC, RID = 9.0, 11.6                                                # the cross house: half its breadth along the hall, half its depth, its eaves and ridge
end((W2, -L2), (-W2, -L2), 1); end((-W2, L2), (W2, L2), 2)
for a, b, s in (((-W2, -L2), (-W2, -CV), 3), ((-W2, CV), (-W2, L2), 4), ((W2, L2), (W2, CV), 5), ((W2, -CV), (W2, -L2), 6)): aisle(a, b, s)
for a, b, s, g in (((-CU, -CV), (-CU, CV), 7, -1), ((CU, CV), (CU, -CV), 8, 1)):
    F = T.front(a, b, TOPC, Y0 - 0.5, BRICK, part='brick', proud=0.0, yg=yg(T.front(a, b, 1, 0, 0)), seed=s); m = CV; w, sp = 5.4, 5.7; o = F.cut(m, w, FL, sp + w / 2, 'round', w / 2, 0.6, floor=False); F.plinth(0.7, 0x8f8a86, 0.08); P0 = WAY / 2; [F.box('stone', min(m + e * P0, m + e * w / 2), max(m + e * P0, m + e * w / 2), -0.62, 0, FL - 0.4, Y0, 0x8f8a86, 'b') for e in (-1, 1)]
    A, B = curve(m, w / 2, sp, sp, sp + w / 2, 18), curve(m, w / 2 + 0.55, sp, sp, sp + w / 2 + 0.55, 18); ring(F, 'plaster', A, B, 0.07, CREAM); reveal(F, 'plaster', B, 0, 0.07, CREAM, False)
    N = F.dirs()[0]
    for i, (p, q, r, t_) in enumerate(zip(A, A[1:], B, B[1:])):
        if i % 2 and p[1] > sp - 0.01: F.quad('brick', [(p[0], 0.085, p[1]), (q[0], 0.085, q[1]), (t_[0], 0.085, t_[1]), (r[0], 0.085, r[1])], BRICK, N)
    F.quad('glass', [(m - w / 2, -0.6, HEAD), (m + w / 2, -0.6, HEAD), *[(s_, -0.6, y) for s_, y in A[::-1][1:-1]]], 0x39424c, N)
    for e in (-1, 1): q = sorted((m + e * P0, m + e * w / 2)); F.quad('glass', [(q[0], -0.6, Y0), (q[1], -0.6, Y0), (q[1], -0.6, HEAD), (q[0], -0.6, HEAD)], 0x39424c, N)          # (the open way in between its two pillars)
    for e in (-1, 1): F.box('plaster', m + e * (P0 + 0.32) - 0.32, m + e * (P0 + 0.32) + 0.32, -0.6, 0.0, FL - 0.3, 7.7, CREAM, 'b'); F.box('plaster', m + e * (P0 + 0.32) - 0.38, m + e * (P0 + 0.32) + 0.42, -0.6, 0.1, 5.6, 5.85, CREAM, '')
    F.box('plaster', m - w / 2, m + w / 2, -0.6, -0.1, HEAD, HEAD + 0.27, CREAM, '')
    for i in range(13): s_ = m - w / 2 + w * i / 12; h = sp + math.sqrt(max(0, (w / 2) ** 2 - (s_ - m) ** 2)); F.box('metal', s_ - 0.035, s_ + 0.035, -0.6, -0.54, HEAD if abs(s_ - m) < P0 else Y0, h, DARK, 'b')
    for y in (6.4, 7.2): F.box('metal', m - w / 2, m + w / 2, -0.6, -0.54, y, y + 0.09, DARK, 'b')
    for y in (Y0 + 0.9, 4.4): [F.box('metal', min(m + e * P0, m + e * w / 2), max(m + e * P0, m + e * w / 2), -0.6, -0.54, y, y + 0.09, DARK, 'b') for e in (-1, 1)]
    for s0, s1 in ((0.0, m - w / 2 - 0.6), (m + w / 2 + 0.6, 2 * m)): bands(F, s0 + 0.03, s1 - 0.03, 3.55, 8.9)
    F.cornice(0, 2 * m, TOPC - 0.35, CREAM, 0.42, 0.4); F.done()
    t = T.turn((g * CU, 0), -90 * g); t.gable(-CV, CV, 0.0, TOPC, RID, CREAM, p=0.6, t=0.4, back=1.0, field=dim(CREAM, 0.97), roof=ROOF); t.small().lathe('paint', 0, 0.05, [(0, TOPC + 0.9)] + [(0.02, TOPC + 0.9)], 0x6c86a8, 6)
    t.box('brick', -0.75, 0.75, -1.5, 0.15, RID - 0.35, RID + 0.75, BRICK, 'b'); t.box('plaster', -0.95, 0.95, -1.7, 0.35, RID + 0.75, RID + 1.0, CREAM, ''); t.lathe('plaster', 0, -0.68, [(0.95, RID + 1.0), (0.6, RID + 1.5), (0.28, RID + 1.75), (0.12, RID + 2.3), (0.03, RID + 3.1)], CREAM, 8)
    for e in (-1, 1): t.small().lathe('plaster', e * (CV - 0.35), -0.3, [(0.3, TOPC + 0.3), (0.3, TOPC + 0.75), (0.15, TOPC + 0.9), (0.3, TOPC + 1.2), (0.05, TOPC + 1.6)], CREAM, 8)
for a, b, s in (((-W2 + 0.05, CV), (-CU, CV), 9), ((CU, CV), (W2 - 0.05, CV), 10), ((-CU, -CV), (-W2 + 0.05, -CV), 11), ((W2 - 0.05, -CV), (CU, -CV), 12)): F = T.front(a, b, TOPC, Y0 - 0.5, BRICK, part='brick', proud=0.0, yg=lambda s_: Y0, seed=s); bands(F, 0.02, F.L, 3.55, 8.9); F.done()
for g in (-1, 1):                                                                       # (the cross house's sides over the aisles' roofs, and its own two slopes)
    q = (-W2, W2) if g > 0 else (W2, -W2); F = T.front((q[0], g * CV), (q[1], g * CV), TOPC, 6.2, BRICK, part='brick', proud=0.0, yg=lambda s_: 6.2, foot=0.97, seed=13 + g); bands(F, 0, F.L, 6.4, 8.95, 0.62); F.done()
    T.face('metal', [(-CU - 0.3, g * (CV + 0.45), TOPC + 0.02), (CU + 0.3, g * (CV + 0.45), TOPC + 0.02), (CU + 0.3, 0, RID + 0.22), (-CU - 0.3, 0, RID + 0.22)], ROOF, (0, g * 0.45, 1))
S.house(201, 395.9, 10322.9, hide=True, roof=True, r=60)
S.free(395.9, 10322.9, -1.24, 9.2, L2 + 0.4)                                             # (what a car meets of it is in_halli.py's)
k.shade(1.6, 24, 0.7, others=[f]); f.shade(0.6, 10, 0.6, others=[k])
S.save({'main': k, 'fine': f})
