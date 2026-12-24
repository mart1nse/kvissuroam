"""The Government Palace on Senate Square's east side (tools/hel/blender/palace.py), a block of its own round a yard, measured on the laser flight of 2008:
its foot follows the street, 8.4 to 5.2 m, its cornice stands at 25.9; the steps and the landing before its portico are what a car meets as well.

    /tmp/bv/bin/python tools/hel/blender/government.py
"""
import math

from hel import GOLD, IRON, M, RED_GRANITE, WHITE, Kit, Site, dim, granite_wall, paved, steps
from palace import palace, portico, storey

S = Site('government', (490.0, 9947.4), 7.0); k, f = Kit(S.y0), Kit(S.y0)
YELLOW, FOOT, ROOF = 0xe4ad50, 0x9d8276, 0x55585c; BASE, EAVE = 9.35, 25.9
F0 = storey(BASE, 11.0, 14.0, 1.35, arch=True, stone=dim(YELLOW, 0.99), case=0.26, panes=(2, 4), cp=0.08, apron=WHITE)
F1 = storey(15.7, 17.0, 19.7, 1.35, hood='flat', case=0.2, string=(0.5, 0.26), apron=WHITE)
F2 = storey(20.6, 21.4, 23.2, 1.35, case=0.18, string=None, panes=(2, 2))
FL = [F0, F1, F2]; END = dict(pil='corinthian', pw=0.95, m=0.75)
# to the square: end pavilions with pillars, six windows a wing, the portico of six columns on its three arches
A, B = (461.6, 9905.4), (461.6, 9989.3); L = B[1] - A[1]; MID = (dict(lo=1, up=0.9, m=0.9, hood={1: 'flat'}))
T, at, n = palace(S, k, f, A, B, BASE, EAVE, YELLOW, [
    (0, 11.2, 0.3, 3, END), (11.2, 29.1, 0.0, 6), (29.1, 33.6, 0.42, 1, dict(up=0.9, hood={1: 'tri'})), (33.6, 50.5, 2.45, 5, dict(hi=1, m=0.9, doors={1: ('arc', 2.15, 14.2), 2: ('arc', 2.15, 14.2), 3: ('arc', 2.15, 14.2)})),
    (33.6, 50.5, 0.42, 5, MID), (50.5, 55.0, 0.42, 1, dict(up=0.9, hood={1: 'tri'})), (55.0, 72.7, 0.0, 6), (72.7, L, 0.3, 3, END)], FL, gran=FOOT, seed=3, roofed=ROOF, pipes=(11.4, 28.9, 55.2, 72.5))
t = portico(S, k, f, at, n, 33.6, 50.5, 0.72, 2.75, 15.7, 24.0, 6, 0.5, gable=3.0, field=dim(YELLOW, 1.0), inset=0.72, back=9.0, roof=ROOF)
q = [(0.95 * math.cos(2 * math.pi * i / 20), 2.8, 27.05 + 0.95 * math.sin(2 * math.pi * i / 20)) for i in range(20)]       # (the clock in the gable)
for i in range(1, 19): t.face('paint', [q[0], q[i], q[i + 1]], 0x3b3a3c, (0, 1, 0))
for i in range(20): a, b = q[i], q[(i + 1) % 20]; g = lambda p, r, o: (p[0] * r, 2.75 + o, 27.05 + (p[2] - 27.05) * r); t.face('metal', [g(a, 1, .14), g(b, 1, .14), g(b, 1.16, .14), g(a, 1.16, .14)], GOLD if i % 5 == 0 else 0x8c7a4a, (0, 1, 0))
for ang, l in ((300, 0.5), (60, 0.75)): r = math.radians(ang); t.small().bar('paint', (0, 2.86, 27.05), (l * math.sin(r), 2.86, 27.05 + l * math.cos(r)), 0.06, 0.05, GOLD)
# the low dome behind the gable, its rail and the flagpole
t.lathe('metal', 0, -8.6, [(5.6, 28.0), (5.6, 29.2), (5.2, 29.6), (3.4, 30.6), (0, 31.1)], ROOF, 28); t.small().tube('metal', [(2.4 * math.cos(a * math.pi / 8), -8.6 + 2.4 * math.sin(a * math.pi / 8), 31.6) for a in range(17)], 0.03, IRON, 4)
t.tube('metal', [(0, -8.6, 31.0), (0, -8.6, 44.0)], 0.11, WHITE, 6)
# the other three streets: the same storeys, quieter
OT = [storey(BASE, 11.0, 14.0, 1.3, arch=True, stone=dim(YELLOW, 0.99), case=0.0, panes=(2, 4)), storey(15.7, 17.0, 19.5, 1.3, case=0.16, string=(0.4, 0.2)), storey(20.6, 21.4, 23.1, 1.3, case=0.14, string=None, panes=(2, 2))]
palace(S, k, f, (570.2, 9903.6), (461.4, 9905.4), BASE + 2.4, EAVE, YELLOW, [(0, 18.8, 0.2, 5), (18.8, 90.0, 0, 21), (90.0, 108.8, 0.2, 5)], [dict(OT[0], sill=12.6, y=BASE + 2.4), *OT[1:]], gran=FOOT, seed=5, roofed=ROOF, bare=False)
palace(S, k, f, (461.8, 9989.3), (571.8, 9986.9), 6.4, EAVE, YELLOW, [(0, 19.6, 0.2, 6), (19.6, 90.4, 0, 21), (90.4, 110.0, 0.2, 6)], [storey(6.4, 7.4, 10.0, 1.3, arch=True, stone=dim(YELLOW, 0.99), case=0.0, panes=(2, 4)), storey(10.9, 11.7, 14.0, 1.3, stone=dim(YELLOW, 1.0), string=(0.3, 0.14)), *OT[1:]], gran=FOOT, seed=6, roofed=ROOF, bare=False)
palace(S, k, f, (571.8, 9986.9), (570.2, 9903.6), BASE, EAVE, YELLOW, [(0, 15.8, 0.2, 4), (15.8, 67.9, 0, 15), (67.9, 83.3, 0.2, 4)], OT, gran=FOOT, seed=7, roofed=ROOF, bare=False)
# its roof round the yard, and the yard's plain walls
W = S.turn(k, S.o, 0, f); u = lambda x, z: S.uv((x, z)); O = [u(460.9, 9904.7), u(570.9, 9903.0), u(572.5, 9987.6), u(461.0, 9990.0)]; I = [u(477.6, 9921.4), u(555.6, 9920.0), u(556.4, 9972.0), u(478.0, 9973.6)]; R = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(O, I)]
for i in range(4):
    j = (i + 1) % 4; n_ = 14 if i % 2 == 0 else 10
    for P, Q, y0, y1, sg in ((O, R, EAVE + 0.25, 28.3, 1), (I, R, EAVE + 0.1, 28.3, -1)):
        d = (P[j][0] - P[i][0], P[j][1] - P[i][1]); m = ((P[i][0] + P[j][0]) / 2 - (Q[i][0] + Q[j][0]) / 2, (P[i][1] + P[j][1]) / 2 - (Q[i][1] + Q[j][1]) / 2)
        for c in range(n_):
            l = lambda V, f_: (V[i][0] + (V[j][0] - V[i][0]) * f_, V[i][1] + (V[j][1] - V[i][1]) * f_); a, b = c / n_, (c + 1) / n_
            W.face('metal', [(*l(P, a), y0), (*l(P, b), y0), (*l(Q, b), y1), (*l(Q, a), y1)], dim(ROOF, 0.96 + 0.06 * (c % 3) / 2), (m[0], m[1], 14)); W.small().bar('metal', (*l(P, a), y0 + .03), (*l(Q, a), y1 + .03), 0.05, 0.06, dim(ROOF, 1.12))
    a, b = I[i], I[j]; F = W.front(b, a, EAVE + 0.1, 4.5, dim(YELLOW, 1.05), proud=0.0, seed=20 + i); N = max(4, round(F.L / 3.6))
    for c in range(N):
        for y, h in ((8.0, 2.0), (12.0, 2.2), (17.0, 2.2), (21.4, 1.7)): F.win(F.L * (c + 0.5) / N, 1.25, y, y + h, depth=0.12, sill=None, curtain=False, lit=False)
    F.done(ends='')
for i, (a, b) in enumerate(zip(R, R[1:] + R[:1])):                                      # (chimneys along the ridge)
    for c in range(5 if i % 2 == 0 else 3): e = (c + 0.6) / (5.4 if i % 2 == 0 else 3.4); x, z = a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e; W.box('plaster', x - 0.7, x + 0.7, z - 0.5, z + 0.5, 27.6, 29.5, dim(YELLOW, 0.86)); W.box('metal', x - 0.85, x + 0.85, z - 0.65, z + 0.65, 29.5, 29.7, 0x3b3d41, '')
# the landing before the three arches, down it a flight to each side and one more along the pavement, posts with iron lamps
G = 0xcdb6a8; X0, X1, Y = 454.6, 459.0, 9.12; Z0, Z1 = 9941.2, 9953.6; YN, YS = 7.62, 7.62
paved(S, k, [(X0, Z0), (X1, Z0), (X1, Z1), (X0, Z1)], Y, G, 'slabs', 4.0, drive=False); S.slab([(X0, Z0 + 1.0), (X1 + 0.3, Z0 + 1.0), (X1 + 0.3, Z1 - 1.0), (X0, Z1 - 1.0)], Y)
steps(S, k, (X1, Z0), (X0, Z0), 3.0, YN, Y, G, crest=1.0); steps(S, k, (X0, Z1), (X1, Z1), 3.0, YS, Y, G, crest=1.0)
paved(S, k, [(X0, Z0 - 5.2), (X1, Z0 - 5.2), (X1, Z0 - 3.0), (X0, Z0 - 3.0)], YN, G, 'slabs', 4.0); paved(S, k, [(X0, Z1 + 3.0), (X1, Z1 + 3.0), (X1, Z1 + 5.4), (X0, Z1 + 5.4)], YS, G, 'slabs', 4.0)
gN, gS = M.ground(456.5, Z0 - 6.6), M.ground(456.5, Z1 + 8.6)
steps(S, k, (X1, Z0 - 5.2), (X0, Z0 - 5.2), 1.0, gN, YN, G, crest=0.6); steps(S, k, (X0, Z1 + 5.4), (X1, Z1 + 5.4), 2.4, gS, YS, G, crest=0.8)
granite_wall(S, k, [(X0, Z0), (X0, Z1)], Y + 0.12, FOOT, t=0.4)
for a, b in (((X0, Z0 - 5.2), (X0, Z0 - 3.0)), ((X0, Z1 + 3.0), (X0, Z1 + 5.4))): granite_wall(S, k, [a, b], YN + 0.1, FOOT, t=0.4)
s = W.small(); a, b = u(X0 + 0.2, Z0 + 0.6), u(X0 + 0.2, Z1 - 0.6)
for y in (0.2, 1.0): s.bar('metal', (*a, Y + y), (*b, Y + y), 0.05, 0.05, IRON)
for i in range(1, 70): z = a[1] + (b[1] - a[1]) * i / 70; s.bar('metal', (a[0], z, Y + 0.2), (a[0], z, Y + 1.0), 0.022, 0.022, IRON)
for z in (Z0 - 0.4, Z0 - 6.0, Z1 + 0.4, Z1 + 7.6):
    x, w = X0 - 0.1, 0.62; g = M.ground(x, z) - 0.3; top = max(g + 1.6, (Y if abs(z - 9947.4) < 7 else YN) + 0.35); p = u(x, z)
    W.box('ashlar', p[0] - w, p[0] + w, p[1] - w, p[1] + w, g, top, FOOT); W.box('stone', p[0] - w * .86, p[0] + w * .86, p[1] - w * .86, p[1] + w * .86, top, top + 0.22, dim(FOOT, 1.1)); S.post(x, z, 0.62, top + 1)
    for i in range(4):                                                              # (an iron stand of four legs, the lantern over it)
        c, e = ((-1, -1), (1, -1), (1, 1), (-1, 1))[i]; W.bar('metal', (p[0] + c * .42, p[1] + e * .42, top + .22), (p[0] + c * .1, p[1] + e * .1, top + 1.7), 0.06, 0.06, IRON); c2, e2 = ((1, -1), (1, 1), (-1, 1), (-1, -1))[i]
        for h, r in ((0.55, .35), (1.2, .21)): W.small().bar('metal', (p[0] + c * r, p[1] + e * r, top + .22 + h), (p[0] + c2 * r, p[1] + e2 * r, top + .22 + h), 0.05, 0.07, IRON)
    W.lathe('metal', *p, [(0.1, top + 1.7), (0.16, top + 1.8), (0.07, top + 2.0)], IRON, 8); W.lathe('milk', *p, [(0.17, top + 2.0), (0.3, top + 2.55)], 0xfff0d8, 6, cap=False); W.lathe('metal', *p, [(0.36, top + 2.55), (0.36, top + 2.62), (0.12, top + 2.85), (0.05, top + 3.05)], IRON, 6)
S.house(479, 478, 9949, YELLOW, hide=True, r=130, reach=100)                 # (it stands in the square west of its middle)
k.shade(2.0, 26, 0.7, others=[f]); f.shade(0.7, 14, 0.6, others=[k])
S.save({'main': k, 'fine': f})
