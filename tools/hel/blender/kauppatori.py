"""The fronts along the Market Square's north side (tools/hel/blender/palace.py), from the Esplanade to the Presidential Palace: the white and the cream house by
Unioninkatu, City Hall with its portico, the pink house with the gable, the Swedish embassy, its yellow neighbour, the Supreme Court with its black dome, and the
Palace round its forecourt with the iron fence and the gate a car does not get through. Their yards, roofs and side streets are the houses' own recipes.

    /tmp/bv/bin/python tools/hel/blender/kauppatori.py
"""
import math

from hel import GOLD, IRON, M, RED_GRANITE, WHITE, Kit, Site, dim
from palace import palace, portico, storey

S = Site('kauppatori', (472.0, 10100.0), 4.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, S.o, 0, f)
PINKISH, CREAM, BLUE, PINK, BROWN, OCHRE, SAND, LEMON = 0xece2dc, 0xf2dfb0, 0xb9c9d8, 0xe2aa90, 0xb8844a, 0xdfae58, 0xcfc6a8, 0xf0d878
FOOT, GREY, ROOF, PALE = 0xb29488, 0x8b8782, 0x4a4d52, 0xe9e5dc


def balusters(at, s0, s1, e, y, h, col, every=0.34, posts=3.2, w=0.32, k=k, f=f):
    """A stone railing along a front from s0 to s1, e metres before the map's wall: a foot, turned posts, a rail, a pier now and then."""
    n = max(1, round((s1 - s0) / posts)); P = lambda s, o: S.uv(at(s, e + o)); K = S.turn(k, S.o, 0, f)
    def run(a, b, o0, o1, y0, y1, c):
        A, B, C_, D = P(a, o0), P(b, o0), P(b, o1), P(a, o1); d = (A[0] - D[0], A[1] - D[1])
        for q, out in (([(*D, y0), (*C_, y0), (*C_, y1), (*D, y1)], (-d[0], -d[1], 0)), ([(*A, y0), (*B, y0), (*B, y1), (*A, y1)], (*d, 0)), ([(*D, y1), (*C_, y1), (*B, y1), (*A, y1)], (0, 0, 1))): K.face('plaster', q, c, out)
        for q, sg in (((A, D), -1), ((B, C_), 1)): K.face('plaster', [(*q[0], y0), (*q[1], y0), (*q[1], y1), (*q[0], y1)], c, ((B[0] - A[0]) * sg, (B[1] - A[1]) * sg, 0))
    run(s0, s1, -w / 2, w / 2, y, y + 0.14 * h, col); run(s0, s1, -w / 2 - 0.03, w / 2 + 0.03, y + 0.84 * h, y + h, col)
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n; a, b = max(s0, s - 0.24), min(s1, s + 0.24); run(a, b, -w / 2 - 0.05, w / 2 + 0.05, y, y + h * 1.06, dim(col, 1.03))
        if i < n:
            m = max(1, round(((s1 - s0) / n - 0.5) / every))
            for j in range(m): q = P(s + 0.24 + ((s1 - s0) / n - 0.48) * (j + 0.5) / m, 0); T.small().lathe('plaster', *q, [(0.07, y + 0.12 * h), (0.1, y + 0.34 * h), (0.05, y + 0.62 * h), (0.08, y + 0.86 * h)], dim(col, 0.97), 5, False)


def iron(at, s0, s1, e, y, h=0.95, col=IRON, side=0.0):
    """A balcony's iron railing along a front, `side` metres deep at its ends."""
    q = T.small(); P = lambda s, o=0.0: S.uv(at(s, e + o)); R = [(P(s0), P(s1))] + ([(P(s0, -side), P(s0)), (P(s1), P(s1, -side))] if side else [])
    for a, b in R:
        for v in (0.06, h): q.bar('metal', (*a, y + v), (*b, y + v), 0.05, 0.05, col)
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(2, round(L / 0.15)); g = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        for i in range(1, n): q.bar('metal', (*g(i / n), y + 0.06), (*g(i / n), y + h), 0.022, 0.022, col, 'be')


def slab(at, s0, s1, e0, e1, y0, y1, col, part='plaster', turn=None):
    a, b, c, d = (S.uv(at(s, e)) for s, e in ((s0, e0), (s1, e0), (s1, e1), (s0, e1))); K = turn or T
    for q, o in (((d, c), (a, d)), ((a, d), (b, a)), ((c, b), (a, b))): out = (o[1][0] - o[0][0], o[1][1] - o[0][1], 0); K.face(part, [(*q[0], y0), (*q[1], y0), (*q[1], y1), (*q[0], y1)], col, out)
    K.face(part, [(*a, y1), (*b, y1), (*c, y1), (*d, y1)], col, (0, 0, 1)); K.face(part, [(*a, y0), (*b, y0), (*c, y0), (*d, y0)], dim(col, 0.85), (0, 0, -1))


def globe(x, z, y, h=2.6, col=0x2f4f48, r=0.24):
    u = S.uv((x, z)); T.small().lathe('metal', *u, [(0.13, y), (0.1, y + 0.3), (0.05, y + 0.42), (0.045, y + h - 0.1), (0.1, y + h - 0.05), (0.1, y + h)], col, 7); T.small().lathe('lamp', *u, [(0.02, y + h), (r * 0.7, y + h + r * 0.3), (r, y + h + r), (r * 0.7, y + h + r * 1.7), (0.0, y + h + r * 2)], 0xfff3da, 9)


def flagpole(x, z, y, h, col=WHITE, flag=None):
    u = S.uv((x, z)); T.tube('metal', [(*u, y), (*u, y + h)], 0.07, col, 6); T.small().lathe('metal', *u, [(0.02, y + h), (0.11, y + h + 0.1), (0.02, y + h + 0.24)], GOLD, 6)
    if flag:
        W, H, n = 2.9, 1.8, 7; wave = lambda t: 0.28 * math.sin(t * 7.0) * t; P = lambda t, g: (u[0] + 0.07 + W * t, u[1] + wave(t), y + h - 0.15 - H * (1 - g) - 0.35 * t * t)
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            for g0, g1 in ((0, 4 / 11), (4 / 11, 7 / 11), (7 / 11, 1)):
                c = flag[1] if g0 == 4 / 11 or 5 / 18 - 0.02 < (t0 + t1) / 2 < 8 / 18 else flag[0]
                for sg in (1, -1): T.face('paint', [P(t0, g0), P(t1, g0), P(t1, g1), P(t0, g1)], c, (0, sg, 0.05))


# ------------------------------------------------------------ 1  the white corner house and the cream one beside it
A, B = (318.95, 10118.3), (365.05, 10117.15); L = 46.11; at = lambda s: (A[0] + (B[0] - A[0]) * s / L, A[1] + (B[1] - A[1]) * s / L); E = 18.9
G = lambda sill, head, w, **o: storey(3.5, sill, head, w, **o)
R = [G(5.3, 8.0, 1.9, case=0.12, depth=0.34, panes=(1, 1), stone=dim(PINKISH, 1.0)), storey(9.1, 10.2, 12.5, 1.35, hood='flat', case=0.18, string=(0.45, 0.2), apron=WHITE), storey(13.8, 14.7, 16.5, 1.3, case=0.18, string=(0.26, 0.12), panes=(2, 2))]
q = dict(quoins=True, up=0.0)
Tn, a1, n1 = palace(S, k, f, at(0), at(21.5), 4.75, E, PINKISH, [(0, 5.9, 0, 2, q), (5.9, 15.6, 0.16, 3, dict(q, hood={1: 'tri'}, up=0.0, doors={2: (None, 1.7, 8.0, 4.0)})), (15.6, 21.5, 0, 2, q)], R, gran=FOOT, seed=1, ent=1.7, out=0.7, bare=False, door=0x8c7868)
balusters(a1, 5.9, 15.6, 0.75, E + 0.05, 0.75, PINKISH)
for s in (0.4, 21.1): slab(a1, s - 0.3, s + 0.3, 0.45, 1.05, E, E + 0.85, PINKISH)
R = [G(4.95, 8.0, 2.15, case=0.0, depth=0.36, panes=(1, 1), stone=CREAM), storey(9.0, 10.3, 12.3, 1.45, hood='flat', case=0.2, string=(0.5, 0.2), stone=CREAM, apron=WHITE), storey(13.6, 14.6, 16.3, 1.4, case=0.2, string=(0.3, 0.14), stone=CREAM, panes=(2, 2), hood='flat')]
palace(S, k, f, at(21.5), at(L), 4.9, E - 0.35, CREAM, [(0, 24.6, 0, 8, dict(m=0.6, doors={0: (None, 1.7, 8.0, 3.75), 4: (None, 2.3, 7.7, 3.75)}))], R, gran=FOOT, seed=2, ent=1.6, out=0.75, bare=False, quoins=True, door=0x8a3b34, pipes=(0.35, 24.3))
S.off(A, B, E + 0.3)

# ------------------------------------------------------------ 2  City Hall: pale blue, its pavilions between double pillars, two wings of seven windows, the portico
A, B = (373.1, 10116.62), (444.45, 10115.4); E = 20.31
R = [G(5.65, 7.7, 1.35, case=0.1, stone=BLUE), storey(8.85, 10.35, 12.75, 1.35, case=0.1, string=(0.4, 0.2), stone=BLUE, panes=(2, 3)), storey(13.9, 14.85, 16.55, 1.35, case=0.1, string=None, stone=BLUE, panes=(2, 2))]
PAV = dict(pil='corinthian', pil_s=[0.6, 1.75, 5.6, 6.75], pw=0.85, hood={0: 'flat'}, col=WHITE, w={0: 1.6})
Tn, a2, n2 = palace(S, k, f, A, B, 4.85, E, BLUE, [(0, 7.35, 0.65, 1, PAV), (7.35, 27.6, 0, 7), (27.6, 44.6, 0.35, 5, dict(m=0.9, pil='corinthian', pw=0.85, up=0.0, doors={1: (None, 1.9, 8.0, 4.9), 2: (None, 1.9, 8.0, 4.9), 3: (None, 1.9, 8.0, 4.9)})),
                                                  (44.6, 64.0, 0, 7), (64.0, 71.35, 0.65, 1, PAV)], R, gran=FOOT, seed=3, ent=1.85, out=0.75, pipes=(7.6, 27.4, 44.8, 63.8), door=0x6b4632, bare=False)
for a, b in (((373.1, 10117.6), (378.4, 10117.65)), ((378.4, 10117.5), (380.6, 10117.4)), ((380.49, 10116.49), (400.85, 10116.17)), ((417.65, 10115.83), (437.1, 10115.52)), ((437.1, 10116.0), (439.2, 10116.0)), ((439.2, 10116.2), (444.45, 10115.8)), ((400.85, 10116.17), (417.65, 10115.83))): S.off(a, b, E + 0.3)
deg = math.degrees(math.atan2(-n2[0], n2[1])); t = S.turn(k, a2(36.1, 0), deg, f); H = 8.5
t.gable(-H, H, 0.65, E + 0.02, E + 3.0, WHITE, p=0.75, t=0.5, back=6.0, field=dim(BLUE, 1.1), roof=0xc9d3da)
for g in (-1, 1): t.face('metal', [(0, -8.0, E + 3.4), (0, 0.9, E + 3.4), (g * (H + 0.7), 0.9, E + 0.35), (g * (H + 0.7), -8.0, E + 0.35)], 0xc3ced6, (g * 3, 0, H))
q = [(0.62 * math.cos(2 * math.pi * i / 14), 0.72, E + 1.35 + 0.75 * math.sin(2 * math.pi * i / 14)) for i in range(14)]; t.small().face('paint', q[:8], GOLD, (0, 1, 0)); t.small().face('paint', [q[0], *q[7:]], 0x3f62a8, (0, 1, 0))
V0, V1, YP = 0.65, 5.4, 9.0                                                            # (the portico: six square pillars before, its floor two steps up, a terrace on it)
gy = min(M.ground(*a2(s, V1 + 0.6)) for s in (28, 36, 44))
t.box('stone', -H - 0.2, H + 0.2, V0, V1, gy - 0.6, 4.3, FOOT, 'b'); t.box('stone', -4.6, 4.6, V1, V1 + 0.38, gy - 0.6, 4.12, FOOT, 'b')
for i in range(6):
    u = -H + 0.6 + (2 * H - 1.2) * i / 5
    for v in ((V1 - 0.6, 1.3) if i in (0, 5) else (V1 - 0.6,)):
        t.box('stone', u - 0.55, u + 0.55, v - 0.55, v + 0.55, 4.3, 5.35, FOOT, 'b'); K_ = 'plaster'
        t.box(K_, u - 0.5, u + 0.5, v - 0.5, v + 0.5, 5.35, 5.6, WHITE, 'b'); t.box(K_, u - 0.41, u + 0.41, v - 0.41, v + 0.41, 5.6, 7.85, WHITE, 'bt'); t.box(K_, u - 0.47, u + 0.47, v - 0.47, v + 0.47, 7.85, 7.97, WHITE, ''); t.box(K_, u - 0.54, u + 0.54, v - 0.54, v + 0.54, 7.97, 8.12, WHITE, '')
P = [(-H - 0.05, V0), (-H - 0.05, V1), (H + 0.05, V1), (H + 0.05, V0)]
t.entablature(P, 8.1, YP + 0.1, WHITE, p=0.4, closed=False, blocks=False); t.face('plaster', [(-H, V0, 8.1), (H, V0, 8.1), (H, V1, 8.1), (-H, V1, 8.1)], dim(WHITE, 0.9), (0, 0, -1)); t.face('slabs', [(-H, V0, YP + 0.12), (H, V0, YP + 0.12), (H, V1 + 0.3, YP + 0.12), (-H, V1 + 0.3, YP + 0.12)], 0xb9b6b0, (0, 0, 1))
s_ = t.small()
for a, b in (((-H + 0.1, V0 + 0.3), (-H + 0.1, V1)), ((-H + 0.1, V1), (H - 0.1, V1)), ((H - 0.1, V1), (H - 0.1, V0 + 0.3))):
    for y in (0.3, 0.85): s_.bar('metal', (*a, YP + 0.12 + y), (*b, YP + 0.12 + y), 0.05, 0.05, 0x8f9aa0)
    n = max(2, round(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.3))
    for i in range(n): e = (i + 0.5) / n; p = (a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e); s_.bar('metal', (*p, YP + 0.12), (*p, YP + 0.97), 0.03, 0.03, 0x8f9aa0, 'be')
for i in range(5): u = -H + 2.2 + (2 * H - 4.4) * i / 4; t.box('wood', u - 0.75, u + 0.75, V1 + 0.02, V1 + 0.34, YP + 0.5, YP + 0.78, 0x4c5a4a, ''); [s_.lathe('paint', u - 0.6 + 0.24 * j, V1 + 0.2, [(0.04, YP + 0.72), (0.19, YP + 0.84), (0.16, YP + 1.0), (0, YP + 1.08)], (0xd9607e, 0x6f9a56, 0xe68aa4)[(i + j) % 3], 6) for j in range(6)]
for g in (-1, 1): globe(*[a2(36.1 + g * (H - 0.15), V1 - 0.1)[c] for c in (0, 1)], YP + 0.1, 1.7)
c = [a2(36.1 + u, v) for u, v in ((-H - 0.2, V0), (-H - 0.2, V1), (H + 0.2, V1), (H + 0.2, V0))]; S.wall(*c, top=10.0)
p = a2(36.1, -3.0); flagpole(p[0], p[1], E + 2.6, 8.5, flag=(0xf6f6f4, 0x2c5aa0))

# ------------------------------------------------------------ 3  the pink house with its gable
A, B = (455.1, 10115.2), (471.2, 10114.85); E = 15.9
R = [storey(2.95, 4.85, 6.7, 1.25, case=0.14, panes=(2, 2)), storey(7.75, 8.85, 11.15, 1.25, case=0.16, hood='flat', string=(0.4, 0.16)), storey(12.1, 12.55, 13.95, 1.25, case=0.16, string=None, panes=(2, 2))]
Tn, a3, n3 = palace(S, k, f, A, B, 3.95, E, PINK, [(0, 3.3, 0, 1, dict(pil='doric', pw=0.5)), (3.3, 12.8, 0.15, 3, dict(doors={1: (None, 1.4, 6.9, 3.4)})), (12.8, 16.1, 0, 1, dict(pil='doric', pw=0.5))], R, trim=PALE, gran=FOOT, seed=4, ent=1.25, out=0.6, frame=0xf4f1ea)
deg = math.degrees(math.atan2(-n3[0], n3[1])); t = S.turn(k, a3(8.05, 0), deg, f); H = 6.4
t.gable(-H, H, 0.45, E, E + 2.7, PALE, p=0.6, t=0.45, back=4.0, field=PINK, roof=ROOF)
for g in (-1, 1): t.face('metal', [(0, -9.0, E + 3.05), (0, 0.7, E + 3.05), (g * (H + 0.6), 0.7, E + 0.3), (g * (H + 0.6), -9.0, E + 0.3)], ROOF, (g * 2.7, 0, H))
q = [(1.05 * math.cos(math.pi * i / 10), 0.5, E + 0.75 + 1.05 * math.sin(math.pi * i / 10)) for i in range(11)]; t.face('glass', q, 0x46505a, (0, 1, 0))
for i in range(10): a, b = q[i], q[i + 1]; g = lambda p, r: (p[0] * r, 0.56, E + 0.75 + (p[2] - E - 0.75) * r); t.small().face('plaster', [g(a, 1), g(b, 1), g(b, 1.2), g(a, 1.2)], PALE, (0, 1, 0))
for i in (3, 5, 7): t.small().bar('metal', (0, 0.53, E + 0.75), (q[i][0], 0.53, q[i][2]), 0.05, 0.04, WHITE)
slab(a3, 3.3, 12.8, 0.45, 1.35, 7.95, 8.15, PALE); iron(a3, 3.35, 12.75, 1.3, 8.15, 0.95, 0x6b5a4e, 0.8)
for s in (3.9, 6.6, 9.5, 12.2): slab(a3, s - 0.1, s + 0.1, 0.45, 1.1, 7.5, 7.95, PALE)
p = a3(8.05, -6.0); flagpole(p[0], p[1], E + 2.0, 9.0)

# ------------------------------------------------------------ 4  the Swedish embassy: warm brown plaster, thirteen windows, a stone railing over the cornice, a copper canopy
A, B = (472.35, 10115.19), (512.0, 10114.29); E = 18.45; ST = 0xb09a8a
R = [storey(3.2, 6.05, 8.55, 1.5, case=0.16, cp=0.04, panes=(3, 4)), storey(9.9, 10.75, 13.75, 1.5, case=0.18, cp=0.05, string=(0.35, 0.14), panes=(3, 5)), storey(14.9, 15.2, 16.45, 1.35, case=0.16, cp=0.04, string=None, panes=(3, 2))]
Tn, a4, n4 = palace(S, k, f, A, B, 5.0, E, BROWN, [(0, 39.66, 0, 13, dict(m=0.7, cellar=(3.75, 4.45, 1.3), doors={6: ('arc', 1.9, 7.9, 3.9)}))], R, trim=ST, gran=0x9d8c80, seed=5, ent=1.35, out=0.75, quoins=False, frame=0xcfc6b6, door=0x7a4f2c, sill=ST)
balusters(a4, 0.1, 39.56, 0.62, E + 0.08, 0.95, ST)
for s in (0.35, 39.3): Tn.fronts[0].quoins(s - 0.35 if s < 1 else s + 0.36, 1 if s < 1 else -1, 5.0, E - 1.35, ST, 0.75, 0.45, 0.05)
m = 0.7 + (39.66 - 1.4) / 13 * 6.5; deg = math.degrees(math.atan2(-n4[0], n4[1])); t = S.turn(k, a4(m, 0), deg, f)
for g in (-1, 1): t.column(g * 1.55, 0.85, 3.8, 8.4, 0.24, ST, 'doric', 12); t.box('plaster', g * 1.55 - 0.3, g * 1.55 + 0.3, 0.2, 1.15, 8.4, 8.75, ST, '')
C4 = 0x6fae8f; n = 9                                                                    # (the canopy: a thin copper roof with a cut edge)
t.face('metal', [(-3.0, 0.3, 9.55), (3.0, 0.3, 9.55), (3.0, 2.7, 8.95), (-3.0, 2.7, 8.95)], C4, (0, 0.2, 1)); t.face('metal', [(-3.0, 0.3, 9.5), (3.0, 0.3, 9.5), (3.0, 2.7, 8.9), (-3.0, 2.7, 8.9)], dim(C4, 0.6), (0, -0.2, -1))
for i in range(24): u = -3.0 + 0.25 * i; t.small().face('metal', [(u, 2.71, 8.95), (u + 0.25, 2.71, 8.95), (u + 0.25, 2.71, 8.8), (u + 0.125, 2.71, 8.62), (u, 2.71, 8.8)], dim(C4, 0.95), (0, 1, 0))
for g in (-1, 1):
    t.face('metal', [(g * 3.0, 0.3, 9.55), (g * 3.0, 2.7, 8.95), (g * 3.0, 2.7, 8.7), (g * 3.0, 0.3, 9.3)], C4, (g, 0, 0)); t.small().tube('metal', [(g * 2.7, 0.35, 11.2), (g * 2.7, 2.5, 9.0)], 0.03, IRON, 4)
p = a4(m, -2.0); flagpole(p[0], p[1], E + 0.5, 8.0); u = S.uv(p)
for i in range(7):                                                                      # (the Swedish flag)
    t0, t1 = i / 7, (i + 1) / 7; P = lambda e, g: (u[0] + 0.07 + 2.9 * e, u[1] + 0.28 * math.sin(e * 7) * e, E + 8.35 - 1.8 * (1 - g) - 0.35 * e * e)
    for g0, g1 in ((0, 0.4), (0.4, 0.6), (0.6, 1)):
        for sg in (1, -1): T.face('paint', [P(t0, g0), P(t1, g0), P(t1, g1), P(t0, g1)], 0xf0c43c if g0 == 0.4 or i == 2 else 0x2f6aa8, (0, sg, 0.05))

# ------------------------------------------------------------ 5  the yellow house with balconies
A, B = (513.2, 10113.83), (529.65, 10113.45); E = 17.4
R = [storey(3.6, 4.75, 6.7, 1.35, case=0.12, panes=(2, 2)), storey(7.9, 8.6, 10.75, 1.3, case=0.18, hood='flat', string=(0.35, 0.16)), storey(11.9, 12.4, 14.4, 1.3, case=0.18, string=(0.24, 0.12))]
Tn, a5, n5 = palace(S, k, f, A, B, 4.1, E, OCHRE, [(0, 6.2, 0, 2, dict(quoins=True)), (6.2, 10.25, 0.14, 1, dict(doors={0: (None, 1.5, 6.9, 3.6)}, hood={1: 'seg'})), (10.25, 16.45, 0, 2, dict(quoins=True))], R, trim=PALE, gran=GREY, seed=6, ent=1.75, out=0.7, door=0x4b4238)
for y in (7.95, 11.75): slab(a5, 6.6, 9.85, 0.4, 1.35, y, y + 0.16, dim(PALE, 0.95)); iron(a5, 6.65, 9.8, 1.3, y + 0.16, 0.95, 0x3b3835, 0.85); [slab(a5, s - 0.1, s + 0.1, 0.4, 1.05, y - 0.4, y, PALE) for s in (6.95, 9.5)]

# ------------------------------------------------------------ 6  the Supreme Court: grey sand, three bays forward under a black dome
A, B = (539.3, 10113.65), (577.35, 10113.2); L = 38.05; E = 17.75
R = [storey(3.7, 5.15, 7.05, 1.35, case=0.0, stone=SAND, panes=(2, 2)), storey(7.95, 8.85, 11.55, 1.35, case=0.18, hood='flat', string=(0.45, 0.2), apron=PALE), storey(12.75, 13.35, 15.25, 1.3, case=0.16, string=(0.24, 0.12), panes=(2, 2))]
Tn, a6, n6 = palace(S, k, f, A, B, 4.35, E, SAND, [(0, 14.4, 0, 5, dict(pil='doric', pw=0.42)), (14.4, 23.65, 0.3, 3, dict(pil='doric', pw=0.55, hood={1: 'tri'}, up=0.55, doors={1: (None, 1.9, 7.2, 3.75)})), (23.65, L, 0, 5, dict(pil='doric', pw=0.42))], R, trim=PALE, gran=GREY, seed=7, ent=1.5, out=0.65, quoins=True, pipes=(14.2, 23.85), door=0x4a3428)
slab(a6, 16.6, 21.4, 0.6, 1.75, 7.75, 7.98, PALE); balusters(a6, 16.7, 21.3, 1.6, 7.98, 0.9, PALE)
for s in (16.95, 21.05): slab(a6, s - 0.16, s + 0.16, 0.6, 1.5, 7.0, 7.75, PALE)
balusters(a6, 14.5, 23.55, 0.55, E + 0.6, 0.85, PALE)
deg = math.degrees(math.atan2(-n6[0], n6[1])); t = S.turn(k, a6(19.02, 0), deg, f); BL = 0x34363c
def oval(r, y, a, b, v0=-3.6, m=20): return [(a * r * math.copysign(abs(math.cos(2 * math.pi * i / m)) ** 0.62, math.cos(2 * math.pi * i / m)), v0 + b * r * math.copysign(abs(math.sin(2 * math.pi * i / m)) ** 0.62, math.sin(2 * math.pi * i / m)), y) for i in range(m)]
RG = [oval(r, y, 4.7, 3.7) for r, y in ((1.04, E + 0.2), (1.04, E + 0.55), (1.0, E + 0.6), (0.985, E + 1.6), (0.93, E + 2.6), (0.82, E + 3.45), (0.66, E + 4.05), (0.52, E + 4.3))]
for a, b in zip(RG, RG[1:]):
    for i in range(20): j = (i + 1) % 20; c = ((a[i][0] + a[j][0]) / 2, (a[i][1] + a[j][1]) / 2 + 3.6); t.face('metal', [a[i], a[j], b[j], b[i]], dim(BL, 1.0 + 0.08 * (i % 2)), (*c, 1.0))
t.face('metal', RG[-1], BL, (0, 0, 1)); w = [(p[0], p[1]) for p in oval(0.5, 0, 4.7, 3.7)]
for i in range(20): a, b = w[i], w[(i + 1) % 20]; [t.small().bar('metal', (*a, E + y), (*b, E + y), 0.05, 0.05, IRON) for y in (4.75, 5.2)]; t.small().bar('metal', (*a, E + 4.3), (*a, E + 5.2), 0.04, 0.04, IRON)
c = E + 2.35; q = [(1.0 * math.cos(2 * math.pi * i / 16), c + 1.0 * math.sin(2 * math.pi * i / 16)) for i in range(16)]     # (the round window and its scrolls)
t.box('plaster', -1.6, 1.6, -0.4, 0.15, E + 0.6, E + 1.5, PALE, 'b'); t.face('glass', [(x, 0.05, y) for x, y in q], 0x3d4650, (0, 1, 0))
for i in range(16): a, b = q[i], q[(i + 1) % 16]; g = lambda p, r, o: (p[0] * r, o, c + (p[1] - c) * r); t.face('plaster', [g(a, 1, 0.16), g(b, 1, 0.16), g(b, 1.32, 0.16), g(a, 1.32, 0.16)], PALE, (0, 1, 0)); t.face('plaster', [g(a, 1.32, 0.16), g(b, 1.32, 0.16), g(b, 1.32, -0.7), g(a, 1.32, -0.7)], PALE, (a[0] + b[0], 0, a[1] + b[1] - 2 * c))
for g in (-1, 1): t.small().tube('plaster', [(g * (1.3 + 0.9 * math.sin(e * 0.45)), 0.0, E + 3.0 - 0.32 * e) for e in range(6)], 0.2, PALE, 6); t.box('plaster', g * 4.6 - 0.3, g * 4.6 + 0.3, 0.2, 0.8, E + 0.55, E + 1.7, PALE, 'b'); T_ = t.small(); T_.lathe('plaster', g * 4.6, 0.5, [(0.12, E + 1.7), (0.3, E + 2.0), (0.26, E + 2.3), (0.1, E + 2.45), (0.02, E + 2.8)], PALE, 8)
p = a6(19.02, -3.6); flagpole(p[0], p[1], E + 4.2, 7.5)

# ------------------------------------------------------------ 7  the Presidential Palace: lemon yellow, six white columns, its forecourt between two low wings behind an iron fence
A, B = (576.92, 10091.4), (625.54, 10090.35); L = 48.63; E = 17.3
R = [storey(4.2, 5.3, 7.4, 1.3, arch=True, case=0.0, stone=LEMON, panes=(2, 3)), storey(8.5, 9.6, 12.0, 1.3, case=0.14, hood=None, string=(0.35, 0.18), apron=WHITE), storey(12.9, 13.6, 15.1, 1.25, case=0.14, string=None, panes=(2, 2))]
Tn, a7, n7 = palace(S, k, f, A, B, 4.75, E, LEMON, [(0, 17.3, 0, 6), (17.3, 31.0, 1.55, 5, dict(hi=1, m=0.5, doors={1: ('arc', 1.6, 7.5, 4.3), 2: ('arc', 1.6, 7.5, 4.3), 3: ('arc', 1.6, 7.5, 4.3)})), (17.3, 31.0, 0.12, 5, dict(lo=1, m=0.5)), (31.0, L, 0, 6)], R, gran=GREY, seed=8, ent=1.4, out=0.6, bare=False, door=0x51493c)
t = portico(S, k, f, a7, n7, 17.3, 31.0, 0.42, 1.85, 8.5, 15.9, 6, 0.42, order='ionic', gable=2.7, ent=1.45, field=dim(LEMON, 1.04), inset=0.62, back=7.0, out=0.6, roof=0x5b6067)
S.off(A, (585.4, 10091.2), E + 0.3); S.off((585.4, 10091.2), (594.2, 10091.0), E + 0.3); S.off((594.2, 10092.25), (607.85, 10092.0), E + 0.3); S.off((594.2, 10091.0), (607.85, 10090.6), E + 0.3); S.off((607.85, 10090.52), (617.05, 10090.33), E + 0.3); S.off((617.05, 10090.4), B, E + 0.3)
p = a7(24.15, -3.0); flagpole(p[0], p[1], E + 2.4, 7.5, flag=(0xf6f6f4, 0x2c5aa0))
W1 = [storey(4.2, 5.2, 7.2, 1.35, arch=True, case=0.16, panes=(2, 3))]
for a, b, m, s in (((585.4, 10093.05), (585.45, 10112.7), 6, 9), ((617.9, 10112.3), (617.06, 10090.55), 6, 10)):       # (the wings' sides to the court; a is on the left of who looks at them)
    a, b = (b, a) if s == 9 else (a, b); H = math.hypot(b[0] - a[0], b[1] - a[1]); Tw, aw, nw = palace(S, k, f, a, b, 4.7, 8.35, LEMON, [(0, H, 0, m)], W1, gran=GREY, seed=s, ent=0.75, out=0.4, pr=0.2)
    balusters(aw, 0.1, H - 0.1, 0.1, 8.42, 0.7, 0x8d8a86, posts=3.6)
for a, b, s in (((577.35, 10113.15), (585.45, 10112.7), 11), ((617.9, 10112.3), (626.0, 10112.1), 12)):                 # (their ends to the street: a blind arch between four half columns, a beam and a low attic)
    H = math.hypot(b[0] - a[0], b[1] - a[1]); Tw, aw, nw = palace(S, k, f, a, b, 4.6, 8.35, LEMON, [(0, H, 0, 1, dict(up=0.75))], W1, gran=GREY, seed=s, ent=0.95, out=0.45)
    tw = S.turn(k, aw(H / 2, 0), math.degrees(math.atan2(-nw[0], nw[1])), f)
    for u in (-3.5, -1.35, 1.35, 3.5): tw.column(u, 0.42, 4.55, 7.45, 0.27, WHITE, 'doric', 12)
F0, F1 = (585.6, 10112.6), (617.8, 10112.2); D = 32.2; g = lambda s: (F0[0] + (F1[0] - F0[0]) * s / D, F0[1] + (F1[1] - F0[1]) * s / D); fy = min(M.ground(*g(s)) for s in range(0, 33, 4)); GR = 0xb9a093; YF = fy + 0.62; s_ = T.small()
GATES = ((4.2, 7.8), (14.0, 18.2), (24.4, 28.0)); POSTS = sorted({0.3, D - 0.3, *[v for q in GATES for v in q], 10.9, 21.3})
for a, b in zip(POSTS, POSTS[1:]):
    gate = (a, b) in GATES; A_, B_ = S.uv(g(a)), S.uv(g(b)); y0 = fy + 0.1 if gate else YF; hh = 2.0 if gate else 1.75
    if not gate: T.box('stone', A_[0], B_[0], A_[1] - 0.24, A_[1] + 0.24, fy - 0.5, YF, GR, 'b')
    for y in (y0 + 0.12, y0 + 0.5, y0 + hh - 0.25): k.bar('metal', (*A_, y), (*B_, y), 0.05, 0.05, IRON)
    n = round((b - a) / 0.17)
    for i in range(1, n): u = S.uv(g(a + (b - a) * i / n)); s_.bar('metal', (*u, y0 + 0.05), (*u, y0 + hh), 0.028, 0.028, IRON, 'be'); s_.lathe('paint', *u, [(0.03, y0 + hh), (0.035, y0 + hh + 0.05), (0.0, y0 + hh + 0.17)], GOLD, 4, False)
for i, s in enumerate(POSTS):
    u = S.uv(g(s)); T.box('metal', u[0] - 0.13, u[0] + 0.13, u[1] - 0.13, u[1] + 0.13, fy, fy + 2.75, IRON, 'b'); T.box('metal', u[0] - 0.19, u[0] + 0.19, u[1] - 0.19, u[1] + 0.19, fy + 2.75, fy + 2.85, IRON, '')
    s_.lathe('lamp' if i % 2 else 'paint', *u, [(0.03, fy + 2.85), (0.16, fy + 2.93), (0.23, fy + 3.1), (0.16, fy + 3.27), (0, fy + 3.33)], 0xfff3da if i % 2 else GOLD, 9)
S.wall(g(0), g(D), top=fy + 2.7, both=True)
k.shade(1.8, 26, 0.7, others=[f]); f.shade(0.7, 14, 0.6, others=[k])
S.save({'main': k, 'fine': f})
