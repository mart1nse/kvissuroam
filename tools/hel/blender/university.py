"""The University's main building on Senate Square's west side: its front to the square anew (tools/hel/blender/palace.py), the rest stays the house's own
recipe. Measured on the laser flight of 2008: the street falls from 10.2 to 6.7 m along it, its cornice stands at 27.0, the landing under its columns at 9.95.

    /tmp/bv/bin/python tools/hel/blender/university.py
"""
from hel import IRON, M, WHITE, Kit, Site, dim, granite_wall, paved, steps
from palace import palace, portico, storey

S = Site('university', (297.0, 9950.3), 8.5); k, f = Kit(S.y0), Kit(S.y0)
CREAM, FOOT, ROOF, EAVE = 0xeecb84, 0xa58d82, 0x5b5e62, 27.0
F0 = storey(10.0, 11.75, 14.3, 1.35, stone=dim(CREAM, 0.99), case=0.0, depth=0.34)
F1 = storey(15.9, 16.75, 19.0, 1.3, hood='fan', case=0.14, string=(0.55, 0.26), stone=False)
F2 = storey(21.35, 21.5, 23.3, 1.3, case=0.0, string=(0.3, 0.14), panes=(2, 2), depth=0.32)
FL = [F0, F1, F2]
A, B = (296.05, 9992.25), (294.32, 9908.45); L = 83.82
C = dict(lo=1, up=0.0, m=0.9, arch={1: True}, hood={1: None}, w={1: 1.6})
G = dict(hi=1, m=0.9, base=10.1, doors={i: (None, 2.2, 14.2, 10.1) for i in (1, 2, 3)})
T, at, n = palace(S, k, f, A, B, 10.0, EAVE, CREAM, [
    (0, 11.2, 1.1, 3, dict(base=7.7, cellar=(9.3, 10.2, 1.1))), (11.2, 29.1, 0, 6, dict(base=8.6, cellar=(9.7, 10.4, 1.1))), (29.1, 33.6, 0.85, 1, dict(base=9.9)), (33.6, 50.6, 3.0, 5, G), (33.6, 50.6, 0.85, 5, C),
    (50.6, 54.9, 0.85, 1, dict(base=10.1)), (54.9, 72.7, 0, 6, dict(base=10.4)), (72.7, L, 1.1, 3, dict(base=10.75))], FL, gran=FOOT, seed=9, ent=2.1, out=0.85, roofed=ROOF, pipes=(11.4, 28.9, 55.1, 72.5), door=0x4f5a50)
for F in T.fronts:
    if F.y0 < 12: F.mould(0, F.L, 11.05, [(0.0, 0), (0.06, 0.03), (0.1, 0.12), (0.12, 0.2), (0.0, 0.27)], WHITE)
t = portico(S, k, f, at, n, 33.6, 50.6, 1.15, 3.55, 15.9, 24.9, 6, 0.53, order='ionic', gable=2.9, ent=2.1, field=CREAM, inset=0.75, back=10.0, roof=ROOF, out=0.85)
t.tube('metal', [(0, -5, 29.5), (0, -5, 43.0)], 0.11, WHITE, 6)
# the steps from the square: a landing before the doors, eleven down, a block with a lamp at each end
P = 0xd6c4b8; q = lambda s, e: at(s, e); Y = 9.95; s0, s1 = 31.0, 53.2
paved(S, k, [q(s0, 3.2), q(s1, 3.2), q(s1, 6.0), q(s0, 6.0)], Y, P, 'slabs', 4.0, drive=False); S.slab([q(s0, 3.3), q(s1, 3.3), q(s1, 4.8), q(s0, 4.8)], Y)
low = min(M.ground(*q(s, 10.4)) for s in (s0, 42, s1)); steps(S, k, q(s0, 6.0), q(s1, 6.0), 4.2, low - 0.03, Y, P, rise=0.16, crest=1.2)
W = S.turn(k, S.o, 0, f)
for s, g in ((s0 - 1.0, -1), (s1 + 1.0, 1)):
    a, b = q(s - 1.0, 9.6), q(s + 1.0, 4.4); top = Y + 0.12
    granite_wall(S, k, [q(s - 1, 1.3), q(s - 1, 9.4), q(s + 1, 9.4), q(s + 1, 1.3)][::-1], top, FOOT, t=1.0, over=0.05)
    p = S.uv(q(s, 8.4)); W.box('stone', p[0] - .5, p[0] + .5, p[1] - .5, p[1] + .5, top, top + .3, P); W.lathe('metal', *p, [(0.24, top + .3), (0.16, top + .55), (0.09, top + .8), (0.08, top + 2.9), (0.13, top + 3.0), (0.06, top + 3.1)], IRON, 8)
    W.lathe('milk', *p, [(0.13, top + 3.1), (0.23, top + 3.55)], 0xfff0d8, 6, cap=False); W.lathe('metal', *p, [(0.28, top + 3.55), (0.28, top + 3.6), (0.1, top + 3.8), (0.04, top + 3.95)], IRON, 6); S.post(*q(s, 8.4), 0.3, top + 3)
k.shade(2.0, 26, 0.7, others=[f]); f.shade(0.7, 14, 0.6, others=[k])
S.save({'main': k, 'fine': f})
