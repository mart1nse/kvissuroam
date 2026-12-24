"""Kallio church on its rock (tools/hel/blender/hel.py): grey granite, the tower that closes the long street up from the centre, its copper lantern, the nave with
pillared walls, the round apse over the slope and the two wings. Measured on the 2008 laser flight, the rest from street photographs.

    /tmp/bv/bin/python tools/hel/blender/kallio.py
"""
import math

from hel import COPPER, GOLD, M, Kit, Site, dim
from shapes import curve, reveal, ring

S = Site('kallio', (268.0, 8302.0), 27.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, S.o, 0.0, f)
G, LIGHT, GREEN, DARK = 0x97948f, 0xb8b3aa, 0x86b3a0, 0x4a5058
gr = lambda u, v: M.ground(S.o[0] + u, S.o[1] + v); near = lambda a, b: (lambda s, L=math.hypot(b[0] - a[0], b[1] - a[1]): gr(a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L))


def wall(a, b, top, seed, foot=0.86, y0=None):
    lo = min(gr(*a), gr(*b), gr((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) if y0 is None else y0
    return T.front(a, b, top, lo - 0.6, G, part='rubble', proud=0.0, yg=near(a, b) if y0 is None else (lambda s: y0), foot=foot, seed=seed)


def slot(F, m, w, y0, y1, n=1, bars=6):
    """A tall narrow window between smooth stone posts."""
    F.win(m, w, y0, y1, panes=(1, bars), depth=0.55, case=0.0, frame=0x8b9088, sill=LIGHT)


# ------------------------------------------------------------ the nave: high walls between pillars, low aisles with a lean-to of copper, the steep copper roof
N0, N1, HW, AW, EV, RD = -21.6, 6.2, 9.4, 13.6, 48.6, 56.0
for g in (-1, 1):
    a, b = ((-g * -HW, N1), (g * HW, N0)) if g > 0 else ((-HW, N0), (-HW, N1)); a = (g * HW, N1) if g > 0 else (-HW, N0); b = (g * HW, N0) if g > 0 else (-HW, N1)
    F = wall(a, b, EV, 3 + g, 0.95, y0=37.5); L = F.L; n = 6
    for i in range(n):
        m = (i + 0.5) * L / n; F.win(m, 2.3, 40.6, 45.2, panes=(3, 4), head='round', rise=1.15, depth=0.5, case=0.0, frame=0x8b9088, sill=LIGHT); A = curve(m, 1.15, 44.05, 44.05, 45.2, 12); ring(F, 'stone', A, curve(m, 1.5, 44.05, 44.05, 45.55, 12), 0.05, LIGHT)
    for i in range(n + 1): s = min(max(i * L / n, 0.45), L - 0.45); F.box('stone', s - 0.42, s + 0.42, 0, 0.55, 37.5, 47.4, LIGHT, 'b'); F.box('stone', s - 0.55, s + 0.55, 0, 0.7, 47.4, 47.9, LIGHT, '')
    for i in range(int(L / 0.95)): s = 0.5 + i * 0.95; F.box('stone', s - 0.2, s + 0.2, 0, 0.35, 47.55, 48.2, LIGHT, 'b')
    F.box('stone', 0, L, 0, 0.5, 48.2, EV, LIGHT, ''); F.done(ends='')
    a = (g * AW, N1 - 1.5) if g > 0 else (-AW, N0 + 2.0); b = (g * AW, N0 + 2.0) if g > 0 else (-AW, N1 - 1.5); F = wall(a, b, 37.6, 6 + g); L = F.L
    for i in range(6):
        m = (i + 0.5) * L / 6; [F.win(m + e * 0.75, 1.0, 32.2, 35.3, panes=(2, 4), depth=0.4, frame=0x8b9088, sill=LIGHT) for e in (-1, 1)]; F.box('stone', i * L / 6 - 0.0, i * L / 6 + 0.7, 0, 0.35, 28, 37.0, LIGHT, 'b')
    F.box('stone', 0, L, 0, 0.3, 37.1, 37.6, LIGHT, ''); F.done()
    T.face('metal', [(g * (AW + 0.35), N0 + 1.8, 37.6), (g * (AW + 0.35), N1 - 1.4, 37.6), (g * HW, N1 - 1.4, 40.1), (g * HW, N0 + 1.8, 40.1)], GREEN, (g * 2.5, 0, 4.5))
    n = 22
    for i in range(n):                                                                  # (the big roof, its standing seams)
        v0, v1 = N0 - 0.5 + (N1 - N0 + 0.5) * i / n, N0 - 0.5 + (N1 - N0 + 0.5) * (i + 1) / n; T.face('metal', [(g * (HW + 0.7), v0, EV + 0.02), (g * (HW + 0.7), v1, EV + 0.02), (0, v1, RD), (0, v0, RD)], dim(GREEN, 0.97 + 0.05 * ((i * 5) % 4) / 3), (g * 7.4, 0, 10)); f.bar('metal', (*T.P(g * (HW + 0.7), v0), EV + 0.06), (*T.P(0, v0), RD + 0.04), 0.06, 0.07, dim(GREEN, 0.93), 'be')
T.box('metal', -0.35, 0.35, -7.5, -6.8, RD - 0.3, RD + 1.3, GREEN, 'b'); T.lathe('metal', 0, -7.15, [(0.6, RD + 1.3), (0.3, RD + 1.7), (0.03, RD + 2.6)], GREEN, 8)
# its north end: gable, the great arched window, the porch with three doors
F = T.front((HW, N0), (-HW, N0), [(0, EV + 0.4), (HW - 1.2, RD + 0.9), (HW + 1.2, RD + 0.9), (2 * HW, EV + 0.4)], 29.0, G, part='rubble', proud=0.0, yg=lambda s: 30, foot=0.88, seed=11)
F.win(HW, 5.0, 40.5, 47.8, panes=(6, 7), head='round', rise=2.5, depth=0.7, frame=0x8b9088, sill=LIGHT); ring(F, 'stone', curve(HW, 2.5, 45.3, 45.3, 47.8), curve(HW, 3.0, 45.3, 45.3, 48.3), 0.08, LIGHT)
for s in (HW - 5.0, HW + 5.0): slot(F, s, 0.9, 41, 46.5)
for s in (0.8, 2 * HW - 0.8): F.box('stone', s - 0.8, s + 0.8, 0, 0.5, 30, EV + 0.6, LIGHT, 'b')
F.done()
for a, b, s in (((AW, N0 + 2.0), (HW, N0 + 2.0), 12), ((-HW, N0 + 2.0), (-AW, N0 + 2.0), 13)): F = wall(a, b, 39.0, s); F.done()
F = wall((6.2, -25.6), (-6.2, -25.6), 39.6, 14); m = 6.2
for i, w in ((-1, 1.7), (0, 2.1), (1, 1.7)):
    c = m + i * 3.4; y = 30.15; top = 34.2 if i else 35.0; o = F.cut(c, w, y, top, 'round', w / 2, 0.8); A = curve(c, w / 2, top - w / 2, top - w / 2, top, 12); F.quad('wood', [(c - w / 2, -0.8, y), (c + w / 2, -0.8, y), *[(s, -0.8, q) for s, q in A[::-1][1:-1]]], 0x6b4a34, F.dirs()[0]); F.box('metal', c - 0.02, c + 0.02, -0.8, -0.77, y, top, 0x2c2622, 'b')
    B = curve(c, w / 2 + 0.42, top - w / 2, top - w / 2, top + 0.42, 12); ring(F, 'stone', A, B, 0.12, LIGHT, 1, i + 2); reveal(F, 'stone', B, 0, 0.12, LIGHT, False)
F.box('stone', 0, 2 * m, 0, 0.3, 38.9, 39.6, LIGHT, ''); F.done()
for g in (-1, 1): a, b = ((6.2, N0), (6.2, -25.6)) if g > 0 else ((-6.2, -25.6), (-6.2, N0)); F = wall(a, b, 39.6, 15 + g); slot(F, F.L / 2, 0.8, 33, 36.5); F.done()
T.face('metal', [(-6.2, -25.6, 39.5), (6.2, -25.6, 39.5), (6.2, N0, 39.5), (-6.2, N0, 39.5)], GREEN, (0, 0, 1)); T.box('stone', -7.4, 7.4, -27.4, -25.6, 29.4, 30.1, LIGHT, 'b'); T.box('stone', -8.2, 8.2, -28.2, -25.6, 29.2, 29.8, LIGHT, 'b')

# ------------------------------------------------------------ the tower: rubble, four tall slots a side between smooth posts, stepped shoulders, the copper lantern
X, V0, V1, C = 6.0, 6.2, 18.6, 12.4; TY = 79.0
for a, b, s in (((-X, V1), (X, V1), 21), ((X, V1), (X, V0), 22), ((X, V0), (-X, V0), 23), ((-X, V0), (-X, V1), 24)):
    F = T.front(a, b, [(0, 77.4), (1.79, 77.4), (1.81, TY), (F_L := math.hypot(b[0] - a[0], b[1] - a[1])) and (F_L - 1.81, TY), (F_L - 1.79, 77.4), (F_L, 77.4)], 26.5, G, part='rubble', proud=0.0, yg=lambda s_: 30.0, foot=0.9, seed=s); L = F.L; m = L / 2; w = 1.62
    for i in range(4):
        c = m + (i - 1.5) * w
        for y0, y1 in ((58.6, 63.6), (64.6, 69.8), (70.8, 74.6)): slot(F, c, 0.82, y0, y1)
    for i in range(5): c = m + (i - 2) * w; F.box('stone', c - 0.3, c + 0.3, 0, 0.42, 56.6 - (0.6 if i in (0, 4) else 0), TY - 0.4, LIGHT, 'b'); F.box('stone', c - 0.4, c + 0.4, 0, 0.55, TY - 0.4, TY + 0.5, LIGHT, '')
    F.box('stone', m - 2 * w, m + 2 * w, 0, 0.2, 75.2, 76.4, LIGHT, ''); F.box('stone', 0, L, 0, 0.14, 54.0, 54.5, LIGHT, 'b')
    for s_ in (0.9, L - 0.9): F.box('stone', s_ - 0.9, s_ + 0.9, -0.4, 0.12, 77.2, 77.7, LIGHT, '')
    if s in (21, 22, 24):
        for c in (m - 1.9, m, m + 1.9): F.win(c, 1.0, 43.6, 46.2, panes=(2, 3), depth=0.4, frame=0x8b9088, sill=LIGHT)
    F.done()
cv = (V0 + V1) / 2; T.box('stone', -5.0, 5.0, cv - 5.2, cv + 5.2, 78.4, 80.6, G, 'b'); T.box('stone', -5.2, 5.2, cv - 5.4, cv + 5.4, 80.6, 81.0, LIGHT, '')
for a, b in (((-4.1, 4.3), (4.1, 4.3)), ((4.1, 4.3), (4.1, -4.3)), ((4.1, -4.3), (-4.1, -4.3)), ((-4.1, -4.3), (-4.1, 4.3))):
    F = T.front((a[0], a[1] + cv), (b[0], b[1] + cv), 86.0, 81.0, LIGHT, part='stone', proud=0.0, yg=lambda s_: 81.0, foot=0.95, seed=31); n = 5
    for i in range(n): F.win((i + 0.9) * F.L / (n + 0.8), 0.8, 81.8, 85.0, panes=(1, 3), depth=0.35, frame=0x8b9088, sill=LIGHT)
    F.cornice(0, F.L, 85.6, LIGHT, 0.55, 0.45, 'stone'); F.done()
T.lathe('metal', 0, cv, [(5.2, 86.1), (4.3, 86.7), (4.1, 87.3), (3.9, 88.2), (3.2, 89.4), (2.1, 90.2), (1.0, 90.6), (0.9, 91.4), (1.1, 91.6), (0.5, 92.3), (0.12, 92.8)], GREEN, 20); T.cross(0, cv, 92.6, 2.6, GOLD, 0.35)

# ------------------------------------------------------------ the apse over the slope, its half dome, and the two wings under flat green roofs
R, CV, n = 6.9, 20.2, 14
for i in range(n):
    a0, a1 = math.pi * i / n, math.pi * (i + 1) / n; a, b = (R * -math.cos(a0), CV + R * math.sin(a0)), (R * -math.cos(a1), CV + R * math.sin(a1)); F = T.front(a, b, 48.0, 26.0, G, part='rubble', proud=0.0, yg=lambda s_: 29.0, foot=0.86, seed=40 + i)
    if i % 2: F.win(F.L / 2, 0.9, 38.4, 45.4, panes=(1, 6), depth=0.4, frame=0x8b9088, sill=LIGHT); F.box('stone', 0.05, F.L - 0.05, 0, 0.12, 46.0, 46.6, LIGHT, 'b')
    else: F.box('stone', 0.2, F.L - 0.2, 0, 0.4, 36.0, 46.8, LIGHT, 'b')
    F.box('stone', 0, F.L, 0, 0.45, 47.4, 48.1, LIGHT, ''); F.done(ends='')
    for j in range(5):                                                                  # (the half dome, against the tower)
        h0, h1 = math.pi / 2 * j / 5, math.pi / 2 * (j + 1) / 5; P = lambda g_, h: (-6.9 * math.cos(g_) * math.cos(h), CV + 6.9 * math.sin(g_) * math.cos(h), 48.1 + 6.4 * math.sin(h)); mm = (a0 + a1) / 2; T.face('metal', [P(a0, h0), P(a1, h0), P(a1, h1), P(a0, h1)][: 3 if j == 4 else 4], dim(GREEN, 0.97 + 0.04 * (i % 2)), (-math.cos(mm) * math.cos(h0 + 0.15), math.sin(mm) * math.cos(h0 + 0.15), math.sin(h0 + 0.15)))
for g in (-1, 1): a, b = ((-6.0, V1), (-6.9, CV)) if g < 0 else ((6.9, CV), (6.0, V1)); T.face('rubble', [(*a, 27), (*b, 27), (*b, 48), (*a, 48)], G, (g, 0.3, 0))
for g in (-1, 1):
    for (u0, u1, v0, v1, top, q) in ((6.0, 14.6, 8.4, 18.6, 40.4, 0), (14.6, 25.6 if g > 0 else 24.0, 7.2, 19.2, 42.6, 1)):
        P = [(g * u0, v0), (g * u1, v0), (g * u1, v1), (g * u0, v1)]; P = P if g > 0 else P[::-1]          # (clockwise seen from above, z down: outside on the left of each way back)
        for i in range(4):
            b, a = P[i], P[(i + 1) % 4]
            if abs(a[0] - b[0]) < 0.01 and abs(abs(a[0]) - (u0 if q == 0 else 99)) < 0.01: continue
            F = wall(a, b, top, 50 + i + 4 * q + g, 0.86, y0=min(28.5, gr(*a), gr(*b))); L = F.L; m = L / 2
            if L > 5:
                for y0, y1 in ((31.0, 33.4), (36.0, 38.8)):
                    for e in ((-1.7, 0, 1.7) if q or L > 8 else (0,)): F.win(m + e, 1.1, y0, y1, panes=(2, 3), depth=0.4, frame=0x8b9088, sill=LIGHT)
            F.box('stone', 0, L, 0, 0.3, top - 0.55, top, LIGHT, ''); F.done()
        u = sorted((g * u0, g * u1)); T.face('metal', [(u[0], v0, top - 0.05), (u[1], v0, top - 0.05), (u[1], v1, top - 0.05), (u[0], v1, top - 0.05)], GREEN, (0, 0, 1))
S.house(2729, 268, 8301, hide=True, roof=True, r=70, reach=50)
k.shade(2.0, 26, 0.7, others=[f]); f.shade(0.7, 10, 0.6, others=[k])
S.save({'main': k, 'fine': f})
