"""The houses on Rautatientori's east side (Mikonkatu) and the brown brick one that closes Kaivokatu: the casino's red house with its bow at the corner and round gable,
the pale yellow Jugend house under a red roof, the long brown block with the cinema's sign on its roof, and the brick house of 1913 with copper bays, a tower at the
corner and a green mansard, with its neighbour in the same row. Outlines off the map, heights off the laser scan, the fronts off street photographs.
    <Blender python> tools/hel/blender/rautatientori.py"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hel import IRON, Kit, M, Site, dim  # noqa: E402
from palace import palace, storey  # noqa: E402
from shapes import curve, flat, inset, reveal, ring  # noqa: E402
from street import awning, near as twin, noise, panes, sign  # noqa: E402

O = (20.0, 9762.0); S = Site('rautatientori', O, 2.5); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, O, 0.0, f); F = T.small(); G = M.ground; uv = lambda p: S.uv(p)
COP, DARK, LAMPS = 0x7fc0ab, 0x35333a, 0xf6ead2
for b_, x_, z_, r_ in ((254, 36, 9676, 45), (225, 20, 9706, 40), (202, 22, 9748, 40), (193, 38, 9828, 60)): S.house(b_, x_, z_, hide=True, r=r_, reach=90)


def unit(a, b): L = math.dist(a, b); return (b[0] - a[0]) / L, (b[1] - a[1]) / L


def along(a, b, s, e=0.0):
    """The map's point s m along the front from a to b, e m before it."""
    d = unit(a, b); return a[0] + d[0] * s - d[1] * e, a[1] + d[1] * s + d[0] * e


def shops(a, b, top, n, col, frame=0x3a3636, p=0.55, names=(), cloths=(), seed=1, arch=False, head=0.75, band=None, wide=0.72, part='stone', ends='lr'):
    """A ground floor of shops from a to b, standing p m before the house: n windows between pillars, a band for the names over them."""
    L = math.dist(a, b); yg = lambda s: G(*along(a, b, s, p + 0.6)); lo = min(yg(L * i / 8) for i in range(9)); Q = T.front(uv(a), uv(b), top, lo - 0.7, col, part=part, proud=p, yg=yg, foot=0.9, seed=seed, lit=0.5); q = twin(F, Q); w = L / n
    for i in range(n):
        s = w * (i + 0.5); g = yg(s) + 0.06; y1 = top - head
        if y1 - g < 1.8: continue                                                   # (the street has climbed too high for a window here)
        if arch: Q.shop(s, w * wide, g, y1, nx=2, frame=frame, depth=0.45, riser=0.35, trans=0.7, head='round', rise=min(w * wide / 2, 1.1), lit=noise(i, seed) > 0.3)
        else: Q.shop(s, w * wide, g, y1, nx=3 if w > 3.2 else 2, frame=frame, depth=0.45, riser=0.35, trans=0.76, lit=noise(i, seed) > 0.25)
    Q.mould(0, L, top - 0.3, [(0, 0), (0.06, 0.02), (0.14, 0.18), (0.14, 0.3), (0, 0.34)], dim(col, 1.06), part)
    if band is not None: Q.box(part if band == col else 'plaster', 0, L, 0, 0.07, top - head + 0.08, top - 0.32, band, 'b')
    for s, text, h, c in names: sign(q, s, top - head / 2 - h / 2 - 0.1, text, h, c, 0.06, part='lamp', o=0.09, lit=True)
    for s0, s1, c in cloths: awning(Q, s0, s1, top - head, top - head - 0.75, 1.35, c)
    Q.done(ends=ends, cap=True); return Q


def roof(a, b, e0, y0, e1, y1, col, e2=None, y2=None, part='metal', s0=0.0, s1=None):
    """The slope over a front's eave: from e0 m before the wall at y0 back to e1 at y1 (and on to e2 at y2)."""
    L = math.dist(a, b); s1 = L if s1 is None else s1; P = lambda s, e, y: (*uv(along(a, b, s, e)), y); d = unit(a, b); n = (-d[1], d[0])
    for (ea, ya), (eb, yb) in [((e0, y0), (e1, y1))] + ([((e1, y1), (e2, y2))] if e2 is not None else []):
        m = max(1, round((s1 - s0) / 9)); [T.face(part, [P(s0 + (s1 - s0) * i / m, ea, ya), P(s0 + (s1 - s0) * (i + 1) / m, ea, ya), P(s0 + (s1 - s0) * (i + 1) / m, eb, yb), P(s0 + (s1 - s0) * i / m, eb, yb)], col, (n[0] * (yb - ya), n[1] * (yb - ya), max(0.05, ea - eb))) for i in range(m)]


def cap(P, rings, col, plain=(), wall=0xd8d0c4, low=1.0, top=None):
    """What a house has over and behind its street fronts: P its outline (the house to the left of the way), rings [(metres drawn in, one figure or one an edge; height)..]
    from the eaves up, a flat roof on the last; plain: the edges that get a wall of plain plaster, the yard's and the neighbours' sides."""
    Q = [(inset(P, d if isinstance(d, (list, tuple)) else [d] * len(P)), y) for d, y in rings]
    for (A, ya), (B, yb) in zip(Q, Q[1:]):
        for i in range(len(P)):
            a0, a1, b0, b1 = A[i], A[(i + 1) % len(P)], B[i], B[(i + 1) % len(P)]; d = unit(a0, a1); T.face('metal', [(*uv(a0), ya), (*uv(a1), ya), (*uv(b1), yb), (*uv(b0), yb)], col, (-d[1] * (yb - ya + 0.01), d[0] * (yb - ya + 0.01), 0.2 + math.dist(a0, b0)))
    flat(T, [uv(p) for p in Q[-1][0]], Q[-1][1], dim(col if top is None else top, 1.04))
    for i in plain:
        X = T.front(uv(P[i]), uv(P[(i + 1) % len(P)]), Q[0][1], low, wall, proud=0.0, seed=i + 9, lit=0.15); m = int(X.L / 4.2)
        for j in range(m):
            for e in range(int((Q[0][1] - 5) / 3.4)): X.win(X.L * (j + 0.5) / m, 1.2, 4.6 + 3.4 * e, 6.4 + 3.4 * e, panes=(1, 1), depth=0.12, sill=None, curtain=False)
        X.done(ends='', cap=False)


def bow(a, b, s, w, out, y0, y1, col, rows, trim, cap=COP, caph=0.7, ww=0.95, foot=True, sides=5, seed=1, base=0.35, frame=0xefece2, part='plaster'):
    """A bay window that swells out of a front at s, w wide, in five faces, rows [(sill, head)..]; a lid of copper, a foot that draws in."""
    r = w / 2; c = lambda t, h=1.0: along(a, b, s - r * h * math.cos(t), base + out * h * math.sin(t)); A = [math.pi * i / sides for i in range(sides + 1)]; mid = along(a, b, s, base)
    for i, (t0, t1) in enumerate(zip(A, A[1:])):
        p, q = c(t0), c(t1); D = (p[0] + q[0]) / 2 - mid[0], (p[1] + q[1]) / 2 - mid[1]; X = T.front(uv(p), uv(q), y1, y0, col, part=part, proud=0.0, seed=seed + i, lit=0.15)
        for sl, hd in rows:
            if X.L > 0.7: X.win(X.L / 2, min(ww, X.L - 0.22), sl, hd, panes=(1 if X.L < 1.3 else 2, 3), depth=0.14, case=0.0, sill=trim, curtain=False, frame=frame)
        X.box(part, 0, X.L, 0, 0.1, y1 - 0.4, y1, trim, ''); X.done(ends='', cap=False)
        for h0, z0, h1, z1, cc, pt, up in ((1.08, y1, 1.08, y1 + 0.1, cap, 'metal', 0), (1.08, y1 + 0.1, 0.3, y1 + caph, cap, 'metal', 1.5)): T.face(pt, [(*uv(c(t0, h0)), z0), (*uv(c(t1, h0)), z0), (*uv(c(t1, h1)), z1), (*uv(c(t0, h1)), z1)], cc, (*D, up * r))
        T.face('metal', [(*uv(c(t0, 0.3)), y1 + caph), (*uv(c(t1, 0.3)), y1 + caph), (*uv(mid), y1 + caph + 0.05)], cap, (0, 0, 1))
        if foot: T.face(part, [(*uv(c(t0, 0.5)), y0 - 0.75), (*uv(c(t1, 0.5)), y0 - 0.75), (*uv(c(t1)), y0), (*uv(c(t0)), y0)], dim(trim, 0.95), (*D, -r)); T.face(part, [(*uv(c(t0, 0.5)), y0 - 0.75), (*uv(c(t1, 0.5)), y0 - 0.75), (*uv(mid), y0 - 0.95)], dim(trim, 0.8), (0, 0, -1))


def crown(a, b, s, w, y0, y1, col, trim, p=0.35, back=-3.0, eye=0.7, metal=0x5a5458, square=0.8):
    """A round-topped gable over an eave, w wide from y0 to y1, a round window in it and a barrel of roof behind."""
    pa, pb = along(a, b, s - w / 2), along(a, b, s + w / 2); h = min(y1 - y0 - square, w / 2); K = [(w / 2 - w / 2 * math.cos(t), y0 + square + h * math.sin(t)) for t in (math.pi * i / 12 for i in range(13))]
    Q = T.front(uv(pa), uv(pb), [(0, K[0][1]), *K[1:-1], (w, K[-1][1])], y0 - 0.1, col, proud=p, seed=int(s * 7), lit=0.1); q = twin(F, Q)
    if eye: Q.win(w / 2, eye * 2, y0 + 0.5, y0 + 0.5 + eye * 1.9, panes=(3, 2), head='round', rise=eye, depth=0.2, case=0.0, sill=trim, curtain=False); A, B = curve(w / 2, eye + 0.3, y0 + 0.5, y0 + 0.5 + eye * 0.9, y0 + 0.8 + eye * 1.9, 10), curve(w / 2, eye + 0.04, y0 + 0.5, y0 + 0.5 + eye * 0.9, y0 + 0.54 + eye * 1.9, 10); ring(Q, 'plaster', A, B, 0.08, trim); reveal(q, 'plaster', A, 0, 0.08, trim)
    Q.done(ends='lr', cap=False); Q.copings(trim, t=0.18, p=0.16, back=-0.3); P = lambda s_, o, y: Q.P(s_, o, y); N = Q.dirs()[0]
    for (x0, z0), (x1, z1) in zip(K, K[1:]): T.face('metal', [P(x0, -0.3, z0), P(x1, -0.3, z1), P(x1, back, z1), P(x0, back, z0)], metal, ((z0 - z1) * N[1] * -1, (z0 - z1) * N[0], abs(x1 - x0) + 0.01))
    return Q, q


# ---------------------------------------------------------------- the casino: red plaster between tall flat pillars, a stone ground floor with a balcony of balusters on it
RED, RT, RS = 0xbd8b78, 0xc99a86, 0x8f6a62; A0, A1 = (3.2, 9662.1), (3.8, 9691.4); N0 = (69.6, 9660.6); LA = math.dist(A0, A1); FA = [storey(7.3, 8.0, 10.1, 2.3, panes=(3, 2), case=0.0, string=None, depth=0.3), storey(10.9, 11.5, 14.0, 2.3, panes=(3, 3), case=0.0, string=(0.3, 0.12), depth=0.3), storey(14.7, 15.2, 17.6, 2.3, panes=(3, 3), case=0.0, string=None, depth=0.3)]
OA = dict(trim=RT, gran=RS, ent=1.2, out=0.75, blocks=True, frame=0xd9cfc2, roofed=0x3f4147, sill=RT, foot=lambda x, z: 6.9)
palace(S, k, f, A0, A1, 7.0, 19.6, RED, [(0, 6.4, 0, 0), (6.4, 13.6, 0, 2, dict(pil='doric', pw=0.9)), (13.6, 21.0, 0.3, 2, dict(pil='doric', pw=0.9)), (21.0, LA, 0, 2, dict(pil='doric', pw=0.9))], FA, seed=51, **OA)
bow(A0, A1, 3.6, 4.6, 1.5, 7.0, 21.6, RED, [(8.0, 10.1), (11.5, 14.0), (15.2, 17.6), (19.0, 20.8)], RT, cap=0x3f4147, caph=1.6, foot=False, ww=1.3, seed=60)
q0 = shops(A0, A1, 6.4, 8, RS, p=1.5, seed=52, names=[(9.2, 'CASINO HELSINKI', 0.42, 0xd8b6ff), (24.0, 'RAY BAR', 0.36, 0xd8b6ff)], band=0x4a3350, head=1.15, wide=0.78, ends='lr'); z = twin(F, q0)
for o0, o1, y0, y1 in ((-0.3, -0.05, 7.3, 7.5), (-0.32, -0.02, 6.42, 6.6)): q0.box('stone', 0, LA, o0, o1, y0, y1, dim(RS, 1.1), 'b')
for i in range(9): s = min(max(LA * i / 8, 0.25), LA - 0.25); q0.box('stone', s - 0.25, s + 0.25, -0.4, 0.04, 6.4, 7.62, dim(RS, 1.06), 'b')
for i in range(72): s = LA * (i + 0.5) / 72; z.box('stone', s - 0.07, s + 0.07, -0.25, -0.1, 6.6, 7.3, dim(RS, 1.04), 'bt')
Q, q = crown(A0, A1, 17.3, 7.4, 19.6, 24.6, RED, RT, p=0.6, eye=0, back=-6, metal=0x3f4147, square=1.2); sign(q, 3.7, 21.4, 'CASINO', 0.95, 0xfff4e6, 0.1, part='lamp', o=0.05, lit=True); sign(q, 3.7, 20.5, 'HELSINKI', 0.5, 0xfff4e6, 0.08, part='lamp', o=0.05, lit=True)
for s0, s1 in ((6.4, 13.6), (21.0, LA)):                                              # (the mansard: ribbons of glass in dark metal)
    pa, pb = along(A0, A1, s0), along(A0, A1, s1); R = T.front(uv(pa), uv(pb), 22.6, 19.5, 0x3f4147, part='metal', proud=-1.0, seed=int(s0)); panes(R, 0.5, R.L - 0.5, 20.6, 22.0, 0.03, 6, 5, 0.2); [twin(F, R).box('metal', 0.5 + (R.L - 1) * i / 6 - 0.05, 0.5 + (R.L - 1) * i / 6 + 0.05, 0.03, 0.12, 20.6, 22.0, 0x2f3036, 'bt') for i in range(7)]; R.done(ends='lr', cap=False)
P4 = [A0, A1, (21.9, 9691.1), (21.8, 9684.5), (22.3, 9675.0), (70.0, 9674.0), N0]; E_ = lambda d, b=0.0: [d, b, b, b, b, 0.0, d]; cap(P4, [(E_(-0.2), 19.75), (E_(1.05), 20.0), (E_(1.15), 22.65), (E_(6.0, 1.5), 25.2)], 0x4a4c52, plain=(1, 2, 3, 4, 5), wall=0xcdbfae)
cap([(21.9, 9691.1), (43.0, 9690.6), (43.0, 9684.2), (21.8, 9684.5)], [(0.0, 18.8)], 0x8b8885, plain=(0, 1, 2)); cap([(43.0, 9690.6), (70.3, 9690.0), (70.0, 9683.8), (43.0, 9684.2)], [(0.0, 23.1), (1.4, 27.5)], 0x8b8885, plain=(0, 1, 2, 3))
palace(S, k, f, N0, A0, 7.6, 19.6, RED, [(0, 62.0, 0, 16, dict(pil='doric', pw=0.8)), (62.0, math.dist(N0, A0), 0.3, 1)], FA, seed=54, **OA)
QN = shops(along(N0, A0, 33.0), A0, 7.0, 9, RS, p=0.6, seed=55, band=0x4a3350, head=1.05)
c = uv(along(N0, A0, 64.4, 0.9)); T.box('paint', c[0] - 0.12, c[0] + 0.12, c[1] - 0.55, c[1] + 0.35, 8.6, 17.4, 0x3d2947, '')

# ---------------------------------------------------------------- the pale yellow house: arches of grey stone, two bays, round gables under a red roof
YEL, YT, YS = 0xe6d5a6, 0xf1e6c8, 0xa9a49a; B0, B1 = (3.7, 9691.6), (4.4, 9720.9); LB = math.dist(B0, B1); FB = [storey(7.0, 7.9, 10.0, 1.35, panes=(2, 3), string=(0.3, 0.2), arch=False, hood='flat'), storey(10.7, 11.5, 13.7, 1.35, panes=(2, 3), string=None), storey(14.3, 15.0, 17.2, 1.35, panes=(2, 3), string=(0.24, 0.12), hood='flat'), storey(17.9, 18.6, 20.6, 1.3, panes=(2, 3), string=None), storey(21.3, 21.9, 23.6, 1.2, panes=(2, 2), string=(0.24, 0.14))]
palace(S, k, f, B0, B1, 7.0, 25.4, YEL, [(0, 7.4, 0.25, 2, dict(m=0.7, skip={i: (0, 1) for i in (1, 2, 3)})), (7.4, LB - 7.4, 0.0, 5, dict(m=0.4)), (LB - 7.4, LB, 0.25, 2, dict(m=0.7, skip={i: (0, 1) for i in (1, 2, 3)}))], FB, trim=YT, gran=YS, ent=1.1, out=0.8, blocks=True, frame=0x9d6b52, seed=57, sill=YT, roofed=0xb9594a, foot=lambda x, z: 6.9)
for i, s in enumerate((3.7, LB - 3.7)):
    bow(B0, B1, s, 4.7, 1.1, 11.0, 20.9, YEL, [(11.5, 13.7), (15.0, 17.2), (18.4, 20.4)], YT, cap=0xb9594a, caph=0.9, ww=1.2, seed=61 + i * 7, base=0.5, frame=0x9d6b52); crown(B0, B1, s, 6.4, 25.4, 29.4, YEL, YT, p=0.5, eye=0.8, back=-5, metal=0xb9594a)
shops(B0, B1, 6.8, 9, YS, frame=0x4a3a34, p=0.45, arch=True, seed=58, wide=0.7, head=0.95, names=[(8.2, 'VAPIANO', 0.4, 0xff9a86), (21.0, 'RAVINTOLA', 0.34, LAMPS)], cloths=[(4.1, 6.3, 0x8f3d3a), (10.6, 12.8, 0x8f3d3a), (13.9, 16.0, 0x8f3d3a)])
cap([B0, B1, (22.6, 9720.6), (21.9, 9691.1)], [([-0.7, 0, 0, 0], 25.45), ([3.4, 0, 2.4, 0], 29.0), ([7.0, 0, 6.0, 0], 30.0)], 0xb9594a, plain=(1, 2, 3), wall=0xd9ceb0); cap([(22.1, 9703.2), (22.6, 9720.6), (39.9, 9720.2), (39.7, 9703.1)], [(0.0, 8.7)], 0xa9bcc8, plain=(1, 2)); cap([(21.9, 9691.1), (22.1, 9703.2), (39.7, 9703.1), (39.5, 9690.9)], [(0.0, 10.9)], 0x8b8885, plain=(0, 2)); c = uv(along(B0, B1, LB / 2, -2.8)); T.box('metal', c[0] - 1.5, c[0] + 1.5, c[1] - 1.7, c[1] + 1.7, 27.5, 30.4, 0xb9594a, 'b'); T.lathe('metal', *c, [(2.1, 30.4), (1.95, 31.0), (1.35, 31.9), (0.6, 32.5), (0.12, 32.8), (0.08, 35.0), (0, 35.05)], 0xb0503f, 12)
for i in (1, 2, 3, 4): s = LB * i / 5; pa, pb = along(B0, B1, s - 0.9), along(B0, B1, s + 0.9); R = T.front(uv(pa), uv(pb), 28.0, 25.9, YEL, proud=-0.7, seed=70 + i); R.win(0.9, 1.0, 26.3, 27.6, panes=(2, 2), depth=0.12, sill=None); R.done(ends='lr', cap=False); R.box('metal', -0.15, 1.95, -3.0, 0.2, 28.0, 28.15, 0xb0503f, '')

# ---------------------------------------------------------------- the long brown block: rows upon rows of the same window, a storey set back over them, the cinema's name on top
BRN, BT, STEEL = 0xa8907f, 0xb9a595, 0x5b5552; C = [(4.45, 9721.1), (5.8, 9778.1), (18.4, 9777.6), (45.2, 9762.9)]
def block(a, b, n, seed, names=(), cloths=(), logos=()):
    L = math.dist(a, b); lo = min(G(*along(a, b, L * i / 8, 1.0)) for i in range(9)); Q = T.front(uv(a), uv(b), 27.0, lo - 0.7, BRN, part='slabs', proud=0.25, yg=lambda s: G(*along(a, b, s, 0.9)), foot=0.9, seed=seed, lit=0.12); q = twin(F, Q); w = L / n
    Q.zone(0, 7.0, 0x4a4240, 'stone')
    m = max(1, round(L / 5.4))
    for i in range(m): s = L * (i + 0.5) / m; Q.shop(s, L / m - 0.7, Q.yg(s) + 0.06, 5.9, nx=3, frame=DARK, depth=0.5, riser=0.2, trans=0.8, lit=noise(i, seed) > 0.2)
    for i in range(n):
        s = w * (i + 0.5); Q.win(s, min(2.2, w - 0.45), 7.5, 9.2, panes=(2, 1), frame=STEEL, depth=0.22, sill=None, curtain=False, tone=0x4d5666, lit=noise(i, seed, 3) > 0.7)
        for e in range(6): y = 10.6 + 2.72 * e; Q.win(s, 1.3, y, y + 1.75, panes=(1, 1), frame=0xbfc3bb, fw=0.09, depth=0.1, case=0.0, sill=None, tone=0x7f93a8)
    q = twin(F, Q); [Q.box('slabs', 0, L, 0, 0.1, y, y + 0.22, BT, '') for y in (7.05, 9.75)]; Q.done(ends='lr', cap=False); Q.box('slabs', -0.05, L + 0.05, -1.2, 0.45, 26.85, 27.2, BT, '')
    for y in (27.75, 28.2): F.bar('metal', q.P(0, 0.2, y), q.P(L, 0.2, y), 0.05, 0.05, STEEL)
    [F.bar('metal', q.P(L * i / (n * 2), 0.2, 27.2), q.P(L * i / (n * 2), 0.2, 28.2), 0.035, 0.035, STEEL, 'be') for i in range(n * 2 + 1)]
    for s0, s1, c in cloths: awning(Q, s0, s1, 5.7, 4.9, 1.9, c)
    for s, y, text, h, c in names: sign(q, s, y, text, h, c, 0.08, part='lamp', o=0.1, lit=True)
    return Q


P2 = [*C, (36.5, 9747.8), (21.7, 9757.5), (19.8, 9721.0)]; cap(P2, [(0.0, 27.2)], 0x7d7672, plain=(3, 4, 5, 6), wall=0xc9bcab); cap([(19.8, 9721.0), (19.9, 9728.5), (33.0, 9728.3), (32.9, 9720.6)], [(0.0, 23.1)], 0x8b8885, plain=(1, 2, 3)); PA = inset(P2, [3.4, 3.4, 3.4, 0.0, 1.2, 1.2, 0.0]); flat(T, [uv(p) for p in PA], 33.5, 0x7d7672); RC = None
for i, (a, b) in enumerate(zip(PA, PA[1:] + PA[:1])):
    R = T.front(uv(a), uv(b), 33.4, 27.1, BRN, part='slabs' if i < 3 else 'plaster', proud=0.0, seed=88 + i); m = round(R.L / 2.7)
    if i < 3: R.box('slabs', 0, R.L, 0, 0.05, 27.2, 29.4, 0x4f4a48, 'b'); [R.win(R.L * (j + 0.5) / m, 1.0, 30.8, 32.0, panes=(1, 1), frame=0xbfc3bb, depth=0.12, sill=None, tone=0x7f93a8) for j in range(m)]; R.box('slabs', -0.1, R.L + 0.1, -0.6, 0.12, 33.3, 33.6, BT, '')
    R.done(ends='', cap=False); RC = RC or R
block(C[0], C[1], 21, 81, names=[(12, 6.15, 'VAPIANO', 0.5, 0xff7a66), (27, 6.15, 'RAVINTOLA', 0.45, LAMPS), (46, 6.15, 'KAHVILA', 0.45, LAMPS), (9.4, 21.05, 'VAPIANO', 0.6, 0xff7a66)], cloths=[(38.5, 42.8, 0x7d2f36), (43.8, 48.2, 0x7d2f36), (49.2, 53.5, 0x7d2f36), (5.8, 10.2, 0x3f4a44), (11.2, 15.6, 0x3f4a44)])
block(C[1], C[2], 5, 83); block(C[2], C[3], 11, 85, names=[(8, 6.15, 'APTEEKKI', 0.45, 0xa6f0b8)], cloths=[(14, 18, 0x7d2f36)]); [S.bare(min(a[0], b[0]) - 1.5, min(a[1], b[1]) - 1.5, max(a[0], b[0]) + 1.5, max(a[1], b[1]) + 1.5) for a, b in ((C[0], C[1]), (C[1], C[2]))]
q = twin(F, RC); sign(q, 10.8, 34.1, 'FINNKINO', 1.25, 0xffc44a, 0.14, part='lamp', lit=True); A = [(6.2 + 0.95 * math.cos(t), 34.75 + 0.95 * math.sin(t)) for t in (math.pi * i / 8 for i in range(16))]; [RC.quad('lamp', [(6.2, 0.02, 34.75), (*[(u, 0.02, v) for u, v in (p, r)][0],), (*[(u, 0.02, v) for u, v in (p, r)][1],)], 0xffb52e, RC.dirs()[0], True) for p, r in zip(A, A[1:] + A[:1])]; [q.quad('plaster', [(6.2 + 0.22 * g - 0.09, 0.05, 34.2), (6.2 + 0.22 * g + 0.09, 0.05, 34.2), (6.2 + 0.22 * g + 0.09, 0.05, 35.3), (6.2 + 0.22 * g - 0.09, 0.05, 35.3)], 0x3a3230, RC.dirs()[0]) for g in (-1, 1)]
for i in range(8): s = 4.8 + 1.4 * i; T.bar('metal', RC.P(s, -0.1, 33.5), RC.P(s, -0.1, 35.6), 0.06, 0.06, IRON)
for i in range(14): s = 44.0 + 0.62 * i; F.bar('metal', RC.P(s, -0.3, 33.5), RC.P(s, -0.3, 35.0), 0.05, 0.05, 0xc8ccd0)
F.bar('metal', RC.P(44, -0.3, 35.0), RC.P(52.1, -0.3, 35.0), 0.06, 0.06, 0xc8ccd0)

# ---------------------------------------------------------------- the brick house: pillars of brown brick, bays of dark copper between them, arches at the top, a tower at the corner
BRK, BC, ST = 0x7a736b, 0x44504e, 0x857a70; D0, D1, D2, D3, D4, D5 = (13.0, 9804.1), (7.3, 9807.4), (6.6, 9815.7), (7.2, 9840.4), (7.9, 9869.7), (43.0, 9789.2)
def brick(a, b, n, eave, seed, rows, bays=True, arches=False, ends='lr', tone=BRK, shopn=None, names=(), cloths=(), p=0.25, foot=True):
    """A brick front of n bays between pillars; rows: [(sill, head, kind)..], kind 'bay' (dark copper bays in one piece), 'win', 'arch'."""
    L = math.dist(a, b); lo = min(G(*along(a, b, L * i / 8, 1.0)) for i in range(9)); Q = T.front(uv(a), uv(b), eave, 5.6 if foot else lo - 0.7, tone, part='brick', proud=p, yg=(lambda s: 5.6) if foot else (lambda s: G(*along(a, b, s, 0.9))), foot=1.0 if foot else 0.9, seed=seed, lit=0.14); q = twin(F, Q); w = L / n; B = [(y0, y1) for y0, y1, t in rows if t == 'bay']
    for i in range(n):
        s = w * (i + 0.5); ww = min(2.3, w - 1.35)
        for y0, y1, t in rows:
            if t == 'win': Q.win(s, ww, y0, y1, panes=(3, 3), frame=0xe6e2da, depth=0.3, case=0.0, sill=ST, curtain=False)
            elif t == 'arch': Q.win(s, ww * 0.96, y0, y1, panes=(3, 3), head='round', rise=min(ww * 0.48, y1 - y0 - 0.5), frame=0xe6e2da, depth=0.35, case=0.0, sill=ST, curtain=False)
        if B:                                                                       # (one bay of three faces, floor over floor, sheets of dark copper between)
            y0, y1 = B[0][0] - 0.6, B[-1][1] + 0.7; h, o = ww / 2 + 0.1, 0.42; P = [(s - h, 0.0), (s - h * 0.62, o), (s + h * 0.62, o), (s + h, 0.0)]
            for (s0, o0), (s1, o1) in zip(P, P[1:]):
                pa, pb = Q.P(s0, o0, 0)[:2], Q.P(s1, o1, 0)[:2]; X = T.front(pa, pb, y1, y0, BC, part='plaster', proud=0.0, seed=seed + i, lit=0.15); nw = 2 if X.L > 1 else 1
                for a_, b_ in B: [X.win(X.L * (j + 0.5) / nw, X.L / nw - 0.1, a_, b_, panes=(1, 2), frame=0x4c5654, fw=0.05, depth=0.06, sill=None, curtain=False) for j in range(nw)]
                X.done(ends='', cap=False)
            for y, up in ((y0, -1), (y1, 1)): Q.quad('plaster', [(p_[0], p_[1], y) for p_ in P], dim(BC, 0.8 if up < 0 else 1.1), (0, 0, up))
            for y0_, y1_ in zip([B[0][0] - 0.6] + [v for _, v in B], [u for u, _ in B] + [B[-1][1] + 0.7]): q.box('plaster', s - h * 0.5, s + h * 0.5, o, o + 0.05, y0_ + 0.12, y1_ - 0.12, dim(BC, 1.2), 'b')
    top = eave - 1.0
    for i in range(n + 1): s = min(max(w * i, 0.42), L - 0.42); Q.box('brick', s - 0.42, s + 0.42, 0, 0.34, 6.6, top - 0.3, tone, 'bt'); Q.box('stone', s - 0.5, s + 0.5, 0, 0.44, top - 0.55, top, ST, ''); q.box('stone', s - 0.24, s + 0.24, 0.34, 0.5, top - 1.5, top - 0.6, dim(ST, 1.08), '')
    Q.mould(0, L, eave - 0.95, [(0, 0), (0.18, 0.08), (0.24, 0.42), (0.6, 0.6), (0.66, 0.92), (0, 1.0)], ST, 'stone'); Q.done(ends=ends, cap=False); m = max(1, int(L / 0.9)); [q.box('stone', L * (i + 0.5) / m - 0.14, L * (i + 0.5) / m + 0.14, 0.2, 0.52, eave - 0.62, eave - 0.36, dim(ST, 0.92), '') for i in range(m)]
    if foot: shops(a, b, 6.5, shopn or n, 0x665a52, frame=0x2e2c2e, p=p + 0.3, seed=seed + 3, names=names, cloths=cloths, band=0x2c292b, head=1.15, wide=0.76)
    q_ = [along(a, b, s, e) for s in (0, L) for e in (-1.2, 2.2)]; S.bare(min(v[0] for v in q_), min(v[1] for v in q_), max(v[0] for v in q_), max(v[1] for v in q_)); return Q


R1 = [(7.6, 9.8, 'bay'), (11.0, 13.2, 'bay'), (14.6, 16.8, 'win'), (18.0, 19.9, 'win'), (21.0, 23.1, 'arch')]; RT_ = [(7.6, 9.8, 'win'), (11.0, 13.2, 'win'), (14.6, 16.8, 'win'), (18.0, 19.9, 'win'), (21.8, 23.9, 'win'), (25.4, 27.5, 'win'), (29.0, 31.8, 'arch')]
Q1 = brick(D2, D3, 6, 25.0, 91, R1, names=[(3.0, 'COFFEE', 0.4, LAMPS), (8.4, 'LUNCH', 0.4, LAMPS), (13.2, 'ROASBERG', 0.4, 0xffb0a0), (18.4, 'WINE', 0.4, LAMPS)]); Q2 = brick(D3, D4, 7, 24.4, 95, [(7.6, 9.8, 'bay'), (11.0, 13.2, 'bay'), (14.6, 16.8, 'win'), (18.4, 20.6, 'win')], names=[(8.0, 'ESPRESSO HOUSE', 0.42, 0xbfe08a), (21.5, 'Danske Bank', 0.42, LAMPS)], cloths=[(4.6, 8.0, 0x33262a), (8.8, 12.2, 0x33262a), (13.0, 16.4, 0x33262a)])
Z0, Z1 = (22.4, 9799.5), (17.0, 9820.0)
brick(D1, D2, 2, 34.6, 101, RT_, shopn=2); brick(D0, D1, 2, 34.6, 103, RT_, shopn=1); brick(D5, D0, 9, 30.2, 105, [(7.6, 9.8, 'win'), (11.0, 13.2, 'win'), (14.6, 16.8, 'win'), (18.0, 19.9, 'win'), (21.4, 23.4, 'win'), (25.0, 27.6, 'arch')], shopn=9)
t0, t1 = along(D5, D0, math.dist(D5, D0) - 11.0), D0; X = T.front(uv(t0), uv(t1), 34.6, 28.0, BRK, part='brick', proud=0.3, seed=111); [X.win(X.L * (i + 0.5) / 3, 1.9, 30.6, 32.8, panes=(3, 2), frame=0xe6e2da, depth=0.3, sill=ST, curtain=False) for i in range(3)]; X.done(cap=False); X.mould(0, X.L, 33.65, [(0, 0), (0.18, 0.08), (0.24, 0.42), (0.6, 0.6), (0.66, 0.92), (0, 1.0)], ST, 'stone')
e0 = along(D5, D0, math.dist(D5, D0) - 11.0, -10.5); X = T.front(uv(D2), uv(e0), 34.6, 24.6, BRK, part='brick', proud=0.0, seed=113); [X.win(X.L * (i + 0.5) / 4, 1.6, y0, y1, panes=(3, 3), frame=0xe6e2da, depth=0.25, sill=ST, curtain=False) for i in range(4) for y0, y1 in ((26.0, 28.0), (30.0, 32.4))]; X.done(cap=False); X = T.front(uv(e0), uv(t0), 34.6, 28.0, BRK, part='brick', proud=0.0, seed=114); X.done(cap=False)
D6, D7, D8 = (68.5, 9774.0), (72.0, 9780.0), (73.7, 9839.2); R3 = [(7.6, 9.8, 'win'), (11.0, 13.2, 'win'), (14.6, 16.8, 'win'), (18.0, 19.9, 'win'), (21.4, 23.4, 'win'), (25.0, 27.6, 'win')]; brick(D6, D5, 8, 30.2, 107, R3); brick(D7, D6, 2, 30.2, 108, R3, shopn=1); brick(D8, D7, 15, 30.2, 109, R3, foot=False)
cap([(12.8, 9804.2), (13.2, 9840.3), (43.0, 9839.8), D8, D7, D6, D5], [([0, 0, 0, -0.5, -0.5, -0.5, -0.5], 30.2), ([1.5, 1.0, 1.0, 4.0, 4.0, 4.0, 4.0], 33.0)], COP, plain=(1, 2), top=0x8a9a92, wall=0xb5a79b)
cap([D3, D4, (45.0, 9869.1), (43.0, 9839.8)], [([-0.5, 0, 0, 0], 24.45), ([2.2, 0, 2.2, 0], 29.0)], COP, plain=(1, 2), top=0x8a9a92, wall=0xb5a79b)
flat(T, [uv(p) for p in (D0, D1, D2, e0, t0)][::-1], 34.7, 0x5d5a58); P5 = [D0, D1, D2, e0, t0]
for i, (a, b) in enumerate(zip(P5, P5[1:] + P5[:1])): X = T.front(uv(a), uv(b), 35.7, 34.55, ST, part='stone', proud=0.35, seed=120 + i); X.done(cap=False); X.box('stone', 0, X.L, -0.5, 0.15, 35.6, 35.8, ST, ''); q = twin(F, X); m = max(2, int(X.L / 1.1)); [q.box('stone', X.L * (j + 0.5) / m - 0.2, X.L * (j + 0.5) / m + 0.2, 0, 0.12, 34.8, 35.5, dim(ST, 0.88), 'b') for j in range(m)]
c = uv((11.5, 9811.0)); T.lathe('metal', *c, [(0.12, 34.7), (0.09, 40.5), (0.0, 40.6)], 0xd8d8d4, 7); T.face('paint', [(c[0], c[1], 39.0), (c[0] + 0.3, c[1] - 2.2, 38.9), (c[0] + 0.3, c[1] - 2.2, 40.1), (c[0], c[1], 40.2)], 0xf0eee9, (1, 0.15, 0)); T.face('paint', [(c[0], c[1], 39.0), (c[0] + 0.3, c[1] - 2.2, 38.9), (c[0] + 0.3, c[1] - 2.2, 40.1), (c[0], c[1], 40.2)], 0xf0eee9, (-1, -0.15, 0))
# their mansards of green copper, with round dormers, a gable of copper in the middle of the second
for a, b, e, s0, s1, n in ((D2, D3, 25.0, 0.0, math.dist(D2, D3), 6), (D3, D4, 24.4, 0.0, math.dist(D3, D4), 7)):
    roof(a, b, 0.7, e, -2.2, e + 4.6, COP, -6.1, 30.25 if n == 6 else 29.05, s0=s0, s1=s1); X = T.front(uv(a), uv(b), e + 4.7, e + 4.4, COP, part='metal', proud=-2.0); X.box('metal', 0, X.L, -0.4, 0.2, e + 4.45, e + 4.8, dim(COP, 1.05), '')
    for i in range(n):
        s = (s1 - s0) * (i + 0.5) / n; pa, pb = along(a, b, s - 0.95), along(a, b, s + 0.95); K = [(0.95 - 0.95 * math.cos(t), e + 1.5 + 0.95 * math.sin(t)) for t in (math.pi * j / 8 for j in range(9))]
        R = T.front(uv(pa), uv(pb), [(0, e + 1.5), *K[1:-1], (1.9, e + 1.5)], e - 0.1, COP, part='metal', proud=0.1, seed=130 + i); R.win(0.95, 1.4, e + 0.35, e + 2.1, panes=(2, 2), head='round', rise=0.65, frame=0xe6e2da, depth=0.14, sill=None, curtain=False); R.done(ends='', cap=False); N = R.dirs()[0]
        for (x0, z0), (x1, z1) in zip([(0, e)] + K, K + [(1.9, e)]): D_ = R.dirs()[1]; T.face('metal', [R.P(x0, 0.08, z0), R.P(x1, 0.08, z1), R.P(x1, -2.4, z1), R.P(x0, -2.4, z0)], dim(COP, 0.97), (D_[0] * (z0 - z1), D_[1] * (z0 - z1), x1 - x0 + 0.02))
crown(D3, D4, 17.0, 4.6, 29.0, 32.6, COP, dim(COP, 1.08), p=-2.0, eye=0.6, back=-4, metal=COP, square=0.8)
Q = T.front(uv(D2), uv(D3), 40, 20, 0, proud=-1.4); q = twin(F, Q); sign(q, 6.6, 28.0, 'UNITAS', 0.8, 0xfff0d8, 0.08, part='lamp', lit=True)
k.shade(1.8, 24, 0.72, others=[f]); f.shade(0.7, 12, 0.6, others=[k])
S.save({'main': k, 'fine': f})
