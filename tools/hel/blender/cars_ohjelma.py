"""An engine programmer's hall in Kannelmäki, in a fenced corner between a street and the commuter line: a dark warehouse of five sides with six numbered doors, whose owner
began by rewriting engines' maps for a club's forum and went on to gearboxes. Built here (24 Dec 2026): the hall as it stands there, its gabled roof and ribbed blue-grey
walls over the map's plain block, on a DYNO EVENING: one door up with a car strapped on the rolling road, its exhaust led out by a hose, a coupe with a laptop on its wing, a queue
with numbers behind the windscreens, the evening's figures in chalk, turbos on a bench, gearboxes on a pallet, a skip of exhausts, and along the gable a curve of light that climbs and falls.
    <Blender python> tools/hel/blender/cars_ohjelma.py"""
import math

from tunerlife import AMBER, COOL, CYAN, DARK, LIME, Life, M, PINK, RED, RUBBER, STEEL, WARM, WHITE, WOOD, dim, hold, mixed, noise

L = Life('cars_ohjelma', (-4527.0, 447.0)); R = L.r
A, B = (-4504.80, 448.65), (-4525.25, 444.90); C = (-4548.35, 454.10); D, E = (-4540.25, 474.55), (-4507.15, 461.40)          # (the hall's corners: the end by the gate, north, west, south, east)
deg = lambda a, b: math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); far = lambda a, b: math.hypot(b[0] - a[0], b[1] - a[1])
TA, TB = L.T(*A, deg(A, B)), L.T(*B, deg(B, C)); LA, LB = far(A, B), far(B, C); Y = 20.4; EAVE, RIDGE = 25.36, 27.5
SHEET, TRIM, DOOR = 0x76828f, 0x2b2e37, 0x3b404c

# ---- the hall: its five walls in ribbed sheets (the map's plain ones are left out), a gable over the map's flat roof
def cut(P, top):
    """A face (u, y) as far as it lies under the line top(u)."""
    out = []
    for p, q in zip(P, P[1:] + P[:1]):
        a, b = top(p[0]) - p[1], top(q[0]) - q[1]
        if a >= 0: out.append(p)
        if a * b < 0: t = a / (a - b); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out
def ribs(T, l, y0, top, holes=(), pitch=0.35, step=5.0):
    """A wall of level ribs from u 0 to l, a dark joint under each; holes [(u0, u1, y1)] from the ground up."""
    y1 = max(top(0), top(l)); ys = [round(y0 + i * pitch, 3) for i in range(int((y1 - y0) / pitch) + 1)] + [y1]; hold(0.7)
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        if b - a < 0.05: continue
        e = [0.0]; [e.extend(h[:2]) for h in holes if h[2] > (a + b) / 2]; e.append(l)
        for p, q in zip(e[::2], e[1::2]):
            n = max(1, round((q - p) / step)); c = dim(SHEET, (0.93 + 0.1 * noise(i, p)) * (0.8 if a < y0 + 0.3 else 1.0))
            for j in range(n):
                s, t = p + (q - p) * j / n, p + (q - p) * (j + 1) / n
                for k0, k1, m in ((a, a + 0.03, dim(c, 0.6)), (a + 0.03, b, c)):
                    P = cut([(s, k0), (t, k0), (t, k1), (s, k1)], top)
                    if len(P) > 2: T.face('metal', [(u, 0, y) for u, y in P], m, (0, 1, 0))
    hold(1.0)
def door(T, u0, u1, dh, no, lit=False, wicket=False, panes=True):
    """A closed sectional door, two rows of small panes in it, its number and lamp over it."""
    F = T.small(); hold(0.7); n = 6; w = (u1 - u0); [T.box('metal', *sorted((e, e + s * 0.12)), 0, 0.05, Y - 0.1, Y + dh + 0.12, TRIM, 'bn') for s, e in ((-1, u0), (1, u1))]; T.box('metal', u0, u1, 0, 0.05, Y + dh, Y + dh + 0.12, TRIM, 'nwe')
    for j in range(n): q0, q1 = Y + dh * j / n, Y + dh * (j + 1) / n; T.box('metal', u0, u1, -0.08, -0.04, q0 + 0.012, q1 - 0.012, dim(DOOR, 0.96 + 0.07 * noise(j, u0 + no)), 'bnwe')
    T.face('metal', [(u0 - 0.1, -0.09, Y - 0.1), (u1 + 0.1, -0.09, Y - 0.1), (u1 + 0.1, -0.09, Y + dh + 0.1), (u0 - 0.1, -0.09, Y + dh + 0.1)], dim(DOOR, 0.5), (0, 1, 0))
    if panes:
        hold(0.25 if lit else 0.7)
        for j in (3, 4):
            for i in range(4): c = u0 + w * (i + 0.5) / 4; F.box('lamp' if lit else 'glass', c - w * 0.085, c + w * 0.085, -0.04, -0.03, Y + dh * (j + 0.3) / n, Y + dh * (j + 0.72) / n, mixed(0xffdca2, 0xf2b27a, noise(i, j)) if lit else 0x5a6478, 'nwebt', lit)
    hold(0.7)
    if wicket: c = (u0 + u1) / 2 + 0.3; F.tube('metal', [(c - 0.42, -0.03, Y + 0.12), (c - 0.42, -0.03, Y + 2.1), (c + 0.42, -0.03, Y + 2.1), (c + 0.42, -0.03, Y + 0.12)], 0.018, 0x8f959d, 4); F.box('metal', c + 0.26, c + 0.36, -0.04, 0.02, Y + 1.05, Y + 1.09, STEEL, '')
    F.box('metal', u0 + 0.5, u0 + 0.8, -0.04, 0.0, Y + 0.35, Y + 0.4, STEEL, 'n'); hold(1.0); over(T, u0, u1, dh, no)
def over(T, u0, u1, dh, no, k=0.3):
    F = T.small(); c = (u0 + u1) / 2; L.word(T, u0 + 0.3, 0.012, Y + dh + 0.18, str(no), 0.4, 0xe6eaee, font='sans', keep=0.4); hold(0.5); F.box('metal', c - 0.16, c + 0.16, 0, 0.26, Y + dh + 0.42, Y + dh + 0.47, TRIM, ''); hold(0.2); F.box('lamp', c - 0.12, c + 0.12, 0.05, 0.22, Y + dh + 0.36, Y + dh + 0.42, 0xffe6bc, 't', True); hold(1.0)
    if no != 2: L.halo(T, c, 0.03, Y + dh - 0.1, 1.5, 1.1, WARM, 0.2)
    L.pool(*L.xz(T, c, 1.3), 2.3, WARM, k, oval=1.15, deg=math.degrees(T.a))

topA = lambda u: RIDGE + (EAVE - RIDGE) * u / LA; DA = ((2.0, 5.7), (7.6, 11.4), (13.1, 16.8)); HA = 3.45; DB = ((1.7, 4.9), (6.4, 9.6), (11.1, 14.3)); HB = 3.3
[L.S.off(p, q, 25.3) for p, q in ((A, B), (B, C), (C, D), (D, E), (E, A))]; W = tuple((p + q) / 2 for p, q in zip(C, D))          # (W: the ridge's western end)
ribs(TA, LA, Y - 0.35, topA, [(a, b, Y + HA) for a, b in DA], (HA + 0.35) / 11); ribs(TB, LB, Y - 0.35, lambda u: EAVE, [(a, b, Y + HB) for a, b in DB], (HB + 0.35) / 11)          # (a joint at the doors' heads)
for p, q, a, b in ((C, W, EAVE, RIDGE), (W, D, RIDGE, EAVE), (D, E, EAVE, EAVE), (E, A, EAVE, RIDGE)): l = far(p, q); ribs(L.T(*p, deg(p, q)), l, Y - 0.6, lambda u, a=a, b=b, l=l: a + (b - a) * u / l, pitch=0.7, step=9.0)
door(TA, *DA[0], HA, 1, lit=True); door(TA, *DA[2], HA, 3, wicket=True); [door(TB, a, b, HB, 4 + i, lit=i == 0, wicket=i == 1) for i, (a, b) in enumerate(DB)]; over(TA, *DA[1], HA, 2, 0.2)
F = TA.small(); hold(0.7); F.box('metal', 18.0, 18.95, 0, 0.05, Y - 0.05, Y + 2.15, DOOR, 'bn'); F.box('metal', 18.12, 18.2, 0.05, 0.1, Y + 1.0, Y + 1.04, STEEL, 'n'); hold(1.0)
G = L.T(*L.o); U = lambda p: (p[0] - L.o[0], p[1] - L.o[1]); ov = 0.35; hold(0.8)
w_ = ((C[0] - B[0]) / LB, (C[1] - B[1]) / LB); out = lambda p, a, b=0.0: (p[0] - w_[1] * a + w_[0] * b, p[1] + w_[0] * a + w_[1] * b)                    # (a metres out to the yard, b to the west)
def roof(P, col): [G.face('metal', [(*U(p), y - 0.03 * (k < 0)) for p, y in P], dim(col, 0.7 if k < 0 else 1.0), (0, 0, k)) for k in (1, -1)]
s = (RIDGE - EAVE) / 11.05; W1 = out(W, 0, ov); A1 = (A[0] + 0.35, A[1] - 0.2)
roof([(out(B, ov), EAVE - ov * s + 0.03), (out(C, ov, ov), EAVE - ov * s + 0.03), (W1, RIDGE + 0.03), (A1, RIDGE + 0.05)], 0x474a55); roof([(A1, RIDGE + 0.05), (W1, RIDGE + 0.03), (out(D, -ov, ov), EAVE - ov * s + 0.03), (out(E, -ov), EAVE - ov * s + 0.03)], 0x555966)
for p, y0, q, y1 in ((A1, RIDGE, out(B, ov), EAVE - ov * s), (out(B, ov), EAVE - ov * s, out(C, ov, ov), EAVE - ov * s), (out(C, ov, ov), EAVE - ov * s, W1, RIDGE), (W1, RIDGE, out(D, -ov, ov), EAVE - ov * s), (out(D, -ov, ov), EAVE - ov * s, out(E, -ov), EAVE - ov * s), (out(E, -ov), EAVE - ov * s, A1, RIDGE)): G.bar('metal', (*U(p), y0 - 0.1), (*U(q), y1 - 0.1), 0.1, 0.3, TRIM)
for i in range(5): t = (i + 0.7) / 5.4; p = (A[0] + (W[0] - A[0]) * t, A[1] + (W[1] - A[1]) * t); G.lathe('metal', *U(p), [(0.16, RIDGE - 0.1), (0.16, RIDGE + 0.5), (0.26, RIDGE + 0.52), (0.26, RIDGE + 0.6), (0.0, RIDGE + 0.72)], 0x3a3d46, 8, cap=False)
F.tube('metal', [(LA - 0.12, 0.1, 25.1), (LA - 0.12, 0.1, Y + 0.25), (LA - 0.12, 0.3, Y + 0.08)], 0.05, TRIM, 6); hold(1.0)

# ---- the landmark: a torque curve and a power curve in tube along the gable
def ease(P, u):
    """A smooth line through points (u, height)."""
    i = max(0, min(len(P) - 2, sum(p[0] <= u for p in P) - 1)); a, b = P[i], P[i + 1]; g = lambda k: (P[min(len(P) - 1, k + 1)][1] - P[max(0, k - 1)][1]) / (P[min(len(P) - 1, k + 1)][0] - P[max(0, k - 1)][0]); w = b[0] - a[0]; t = (u - a[0]) / w
    return (2 * t ** 3 - 3 * t * t + 1) * a[1] + (t ** 3 - 2 * t * t + t) * w * g(i) + (3 * t * t - 2 * t ** 3) * b[1] + (t ** 3 - t * t) * w * g(i + 1)
y = Y + 4.22; TQ, PW = [(1.3, 0.22), (2.4, 0.55), (3.6, 1.45), (4.8, 1.86), (6.4, 1.88), (9.0, 1.68), (12.0, 1.3), (15.0, 0.88), (17.3, 0.36)], [(1.3, 0.07), (3.6, 0.32), (7.0, 0.82), (10.4, 1.2), (12.9, 1.22), (15.2, 0.98), (17.3, 0.58)]
for P, c, r, g in ((TQ, CYAN, 0.04, 0.3), (PW, PINK, 0.034, 0.26)):
    n = 48; Q = [(1.3 + 16.0 * i / n, y + ease(P, 1.3 + 16.0 * i / n)) for i in range(n + 1)]; L.tube(TA, [(u, 0.11, h) for u, h in Q], c, r, 5); col = [((c >> k) & 255) / 255 for k in (16, 8, 0)]; m = [q ** 2.2 * 0.16 for q in col]; o = TA.D((0, 1, 0))
    for (u0, h0), (u1, h1) in zip(Q[::2], Q[2::2]):
        for e in (g, -g): L.raw('glow', [(*TA.P(u0, 0.03), h0), (*TA.P(u1, 0.03), h1), (*TA.P(u1, 0.03), h1 + e), (*TA.P(u0, 0.03), h0 + e)], [tuple(m), tuple(m), (0, 0, 0), (0, 0, 0)], out=o)
    [F.bar('metal', (Q[i][0], 0, Q[i][1]), (Q[i][0], 0.11, Q[i][1]), 0.03, 0.03, DARK) for i in range(2, n, 7)]
L.tube(TA, [(1.05, 0.09, y + 2.1), (1.05, 0.09, y), (17.6, 0.09, y)], 0xd9dcf2, 0.018); [L.tube(TA, [(1.05 + 2.36 * i, 0.09, y - 0.1), (1.05 + 2.36 * i, 0.09, y + 0.1)], 0xd9dcf2, 0.014) for i in range(1, 8)]
L.neon(TA, 7.6, 0, y + 0.95, 'NM', 0.34, CYAN, halo=0.1); L.neon(TA, 17.95, 0, y + 0.3, 'HV', 0.32, PINK, halo=0.1)

# ---- behind door 2: the rolling road, its car strapped down nose in, screens on the back wall, the desk
u0, u1, d, h = 6.3, 12.7, 8.7, 4.1; mid = 9.5; F = TA.small()
glow = lambda c, lo=0.5: (lambda u, v, e: dim(c, lo + (1.0 - lo) * min(1.0, max(0.0, (e - Y) / 3.6)) ** 0.7))
for i in range(4): a, b = u0 + (u1 - u0) * i / 4, u0 + (u1 - u0) * (i + 1) / 4; [TA.face('lamp', [(a, -d, Y + p), (b, -d, Y + p), (b, -d, Y + q), (a, -d, Y + q)], glow(c, k), (0, 1, 0), True) for p, q, c, k in ((0, 1.2, 0x77809a, 0.55), (1.2, 1.32, 0xd97a9c, 0.6), (1.32, h, 0xb9b6bf, 0.62))]
for e, s in ((u0, 1), (u1, -1)):
    for i in range(3): a, b = -d * i / 3 - 0.1, -d * (i + 1) / 3; [TA.face('lamp', [(e, a, Y + p), (e, b, Y + p), (e, b, Y + q), (e, a, Y + q)], glow(c, k), (s, 0, 0), True) for p, q, c, k in ((0, 1.2, 0x6d7690, 0.5), (1.2, 1.32, 0xc96f90, 0.6), (1.32, h, 0xa9a6b2, 0.6))]
TA.face('lamp', [(u0, -0.1, Y + h), (u1, -0.1, Y + h), (u1, -d, Y + h), (u0, -d, Y + h)], 0x6d6c7a, (0, 0, -1), True); TA.face('concrete', [(u0, 0.0, Y), (u1, 0.0, Y), (u1, -d, Y), (u0, -d, Y)], 0x9a979c, (0, 0, 1)); hold(0.6)
for e, s in ((DA[1][0], 1), (DA[1][1], -1)): TA.box('metal', *sorted((e, e - s * 0.02)), -0.28, 0.0, Y, Y + HA, TRIM, 'bt'); TA.box('metal', *sorted((e - s * 0.12, e)), 0, 0.05, Y - 0.1, Y + HA + 0.12, TRIM, 'bn'); F.box('metal', *sorted((e, e + s * 0.07)), -0.5, -0.3, Y, Y + h - 0.3, STEEL, 'b')
TA.box('metal', *DA[1], 0, 0.05, Y + HA, Y + HA + 0.12, TRIM, 'nwe'); TA.box('metal', *DA[1], -0.3, -0.02, Y + HA - 0.24, Y + HA, DOOR, 't'); TA.face('lamp', [(u0, -0.12, Y + HA), (u1, -0.12, Y + HA), (u1, -0.12, Y + h), (u0, -0.12, Y + h)], 0x5d5c6a, (0, -1, 0), True); hold(0.15)
[TA.box('lamp', mid + s - 0.07, mid + s + 0.07, -d + 0.8, -1.0, Y + h - 0.16, Y + h - 0.1, 0xfbfbff, 't', True) for s in (-1.5, 1.5)]; hold(1.0)
L.pool3(TA, mid, -2.6, Y + 0.012, 3.0, 3.4, 0xf4f1ff, 0.34); L.pool(*L.xz(TA, mid, 1.7), 4.0, 0xf6f0ff, 0.5, oval=0.95, deg=math.degrees(TA.a))
x, z = L.xz(TA, mid, -4.05); TI = L.T(x, z, deg(A, B) + 180); L.dyno(TI, 0, 0, Y, col=0x3a4258, neon=CYAN, screen=False); L.car(*L.xz(TI, 0, 0.05), deg(A, B) + 180, 'sierra #f1f1ec', lift=0.12 + Y - M.ground(*L.xz(TI, 0, 0.05)))
def screen(T, u, v, y, w, h, what):
    """A monitor's face: 'map' an engine's table in its colours, 'run' a run's two curves."""
    F = T.small(); hold(0.15); F.face('lamp', [(u - w / 2, v, y), (u + w / 2, v, y), (u + w / 2, v, y + h), (u - w / 2, v, y + h)], 0x141b2a, (0, 1, 0), True); a, b = w * 0.92, h * 0.86; k = (w * 0.04, h * 0.07)
    if what == 'map':
        for i in range(8):
            for j in range(6): q = min(1.0, max(0.0, 0.13 * i + 0.09 * j - 0.18 + 0.12 * noise(i, j))); c = mixed(0x3fa7c9, 0xb9d95e, q * 2) if q < 0.5 else mixed(0xf0c84a, 0xe5587a, q * 2 - 1); F.face('lamp', [(u - w / 2 + k[0] + a * (i + e) / 8, v + 0.004, y + k[1] + b * (j + f) / 6) for e, f in ((0.06, 0.08), (0.94, 0.08), (0.94, 0.92), (0.06, 0.92))], c, (0, 1, 0), True)
    else:
        [F.tube('lamp', [(u - w / 2 + k[0] + a * i / 14, v + 0.012, y + k[1] + b * 0.42 * ease(P, 1.3 + 16.0 * i / 14)) for i in range(15)], w * 0.007, mixed(c, 0xffffff, 0.2), 4) for P, c in ((TQ, CYAN), (PW, PINK))]; [F.face('lamp', [(u - w / 2 + k[0], v + 0.003, y + k[1] + b * g), (u + w / 2 - k[0], v + 0.003, y + k[1] + b * g), (u + w / 2 - k[0], v + 0.003, y + k[1] + b * g + 0.012), (u - w / 2 + k[0], v + 0.003, y + k[1] + b * g + 0.012)], 0x3a4762, (0, 1, 0), True) for g in (0, 0.33, 0.66)]
    hold(1.0)
TA.box('metal', mid - 1.35, mid + 1.35, -d + 0.02, -d + 0.1, Y + 1.85, Y + 3.45, 0x1c1d25, 'n'); screen(TA, mid, -d + 0.105, Y + 1.92, 2.56, 1.46, 'run')
TA.box('wood', 11.75, 12.65, -6.4, -3.6, Y + 0.76, Y + 0.81, WOOD, ''); [F.box('metal', 11.8, 11.85, v - 0.03, v + 0.03, Y, Y + 0.76, DARK, 'bt') for v in (-6.3, -3.7)]                    # (the desk by the wall, two screens turned to the door)
for v, w in ((-5.9, 'map'), (-4.7, 'run')): x, z = L.xz(TA, 12.2, v); t = L.T(x, z, deg(A, B) + 28); t.box('paint', -0.36, 0.36, -0.03, 0.0, Y + 1.0, Y + 1.46, 0x1c1d25, ''); t.small().box('metal', -0.04, 0.04, -0.06, -0.02, Y + 0.81, Y + 1.1, DARK, 'b'); screen(t, 0, 0.004, Y + 1.02, 0.68, 0.42, w)
L.cabinet(TA, 6.75, -2.2, Y, 0x5f7fa8); L.shelf(TA, 7.2, -d + 0.4, Y, 1.6, what='boxes'); F.tube('metal', [(u0 + 0.5, -d + 0.4, Y + 3.6), (u0 + 0.5, -0.6, Y + 3.6)], 0.2, 0xb9bdc6, 9)
hold(0.5); F.tube('metal', [(11.1, -1.72, Y + 0.33), (11.0, -1.2, Y + 0.24), (10.7, -0.3, Y + 0.12), (10.85, 0.9, Y + 0.08), (11.6, 1.9, Y + 0.06), (12.6, 2.3, Y + 0.06), (13.5, 2.0, Y + 0.09)], 0.085, 0xd98a4a, 8)          # (the exhaust's hose, out of the door and along the wall)
hold(1.0)

# ---- before door 3: a coupe with its bonnet up, the laptop on its wing, the cable in at the window
def hood(x, z, dg, what, col, prof, half, up=62):
    """A car with its bonnet open: the lid on its prop, an engine of five lying in the dark over the shut one; prof: the bonnet's own line [(forward, height)], nose to hinge."""
    L.car(x, z, dg, what); T = L.T(x, z, dg); F = T.small(); G_ = lambda q: L.gy(T, 0, q); f0, f1 = prof[0][0], prof[-1][0]; hold(0.5)
    def H(q): return next((b + (e - b) * (a - q) / (a - c) for (a, b), (c, e) in zip(prof, prof[1:]) if c <= q <= a), prof[-1][1])
    e = lambda q: G_(q) + H(q) + 0.03; S = [f0 + (f1 - f0) * i / 4 for i in range(5)]; m = (f0 + f1) / 2
    for p, q in zip(S, S[1:]): F.face('metal', [(-half, p, e(p)), (half, p, e(p)), (half, q, e(q)), (-half, q, e(q))], 0x24232a, (0, 0, 1)); [F.face('paint', [(s * half, p, e(p) - 0.05), (s * half, q, e(q) - 0.05), (s * half, q, e(q) + 0.015), (s * half, p, e(p) + 0.015)], dim(col, 0.8), (s, 0, 0)) for s in (-1, 1)]
    F.box('metal', -half * 0.75, half * 0.75, f0 - 0.16, f0 - 0.06, e(f0 - 0.1), e(f0 - 0.1) + 0.06, 0x3a3a42, 'b'); F.bar('metal', (0.1, f0 - 0.2, e(f0 - 0.2) + 0.05), (0.02, f1 + 0.28, e(f1 + 0.28) + 0.05), 0.24, 0.12, 0xb9bec4); F.bar('paint', (0.09, f0 - 0.26, e(f0 - 0.26) + 0.12), (0.03, f1 + 0.36, e(f1 + 0.36) + 0.12), 0.1, 0.02, 0xc8453e)
    [F.tube('metal', [(-0.02, f0 - 0.3 - 0.15 * i, e(m) + 0.08), (-0.2, f0 - 0.32 - 0.15 * i, e(m) + 0.1), (-0.32, m, e(m) + 0.03)], 0.026, 0xc9ccd2, 5) for i in range(5)]; F.tube('metal', [(-0.34, f0 - 0.25, e(m) + 0.05), (-0.34, f1 + 0.3, e(m) + 0.05)], 0.05, 0xc9ccd2, 7)
    L.turbo(F, 0.4, m + 0.1, e(m) - 0.04, 0.1); F.tube('paint', [(0.42, m, e(m) + 0.1), (0.52, f0 - 0.3, e(m) + 0.07), (0.1, f0 - 0.14, e(f0) + 0.09), (-0.36, f0 - 0.24, e(m) + 0.06)], 0.04, 0x4a6fd0, 7); F.box('paint', -half + 0.08, -half + 0.32, f1 + 0.14, f1 + 0.32, e(f1 + 0.2) - 0.02, e(f1 + 0.2) + 0.1, 0x33343c, 'b')
    c, s = math.cos(math.radians(up)), math.sin(math.radians(up)); n = f0 - f1; hy = G_(f1) + H(f1) + 0.045; Q = lambda t, o: (f1 + 0.02 + n * t * c - o * s, hy + n * t * s + o * c); bow = lambda t: 0.025 * math.sin(math.pi * t)
    for o, k in ((0.0, 1), (-0.035, -1)):
        for i in range(3): (a, b), (p, q) = Q(i / 3, o + bow(i / 3)), Q((i + 1) / 3, o + bow((i + 1) / 3)); F.face('paint', [(-half, a, b), (half, a, b), (half, p, q), (-half, p, q)], col if k > 0 else mixed(dim(col, 0.7), 0x9aa1a8, 0.25), (0, -k * s, k * c))
    for g in (-1, 1): (a, b), (p, q), (r, t), (k, l) = Q(0, 0), Q(1, 0), Q(1, -0.035), Q(0, -0.035); F.face('paint', [(g * half, a, b), (g * half, p, q), (g * half, r, t), (g * half, k, l)], dim(col, 0.8), (g, 0, 0))
    (p, q), (r, t) = Q(1, 0), Q(1, -0.035); F.face('paint', [(-half, p, q), (half, p, q), (half, r, t), (-half, r, t)], dim(col, 0.9), (0, c, s)); [F.bar('paint', (a, *Q(0.08, -0.045)), (b, *Q(0.92, -0.045)), 0.05, 0.03, mixed(dim(col, 0.5), 0x9aa1a8, 0.12)) for a, b in ((-half * 0.8, -0.1), (half * 0.8, 0.1))]
    F.bar('metal', (half - 0.06, f0 - 0.35, e(f0 - 0.35)), (half - 0.12, *Q(0.62, -0.04)), 0.014, 0.014, 0xd9dcdf); hold(1.0); return T, e
x, z = L.xz(TA, 15.5, 3.1); T, e = hood(x, z, deg(A, B) + 22, 's2 #0b4a36', 0x0b4a36, [(2.02, 0.75), (1.6, 0.82), (1.2, 0.87), (0.74, 0.91)], 0.66); F = T.small(); q = e(1.1) + 0.0
hold(0.4); F.box('sheet', 0.5, 0.98, 0.72, 1.3, q - 0.01, q + 0.015, 0xc97a8a, 'b'); F.box('metal', 0.55, 0.92, 0.86, 1.12, q + 0.015, q + 0.035, 0x2a2b33, 'b')
t = L.T(*L.xz(T, 0.735, 0.86), math.degrees(T.a) + 10); t.small().box('metal', -0.185, 0.185, -0.02, 0.0, q + 0.03, q + 0.29, 0x2a2b33, 'b'); screen(t, 0, 0.003, q + 0.045, 0.35, 0.23, 'map'); hold(0.5)
F.tube('paint', [(0.6, 0.9, q + 0.03), (0.8, 0.5, q + 0.1), (0.9, 0.2, q + 0.13), (0.8, -0.1, q + 0.22), (0.62, -0.25, q + 0.12)], 0.012, 0xf0b24a, 5); hold(1.0)
F = TA.small(); hold(0.5); K = ((11.6, 0.1), (12.3, 1.2), (12.7, 3.0), (13.0, 4.8), (14.0, 6.0), (15.3, 6.3), (16.3, 5.7), (16.4, 4.9)); F.tube('paint', [(u, v, L.gy(TA, u, v) + 0.02) for u, v in ((ease([(i, k[0]) for i, k in enumerate(K)], t / 4), ease([(i, k[1]) for i, k in enumerate(K)], t / 4)) for t in range(4 * len(K) - 3))] + [(16.1, 4.6, q + 0.03)], 0.014, 0xf08a3a, 4); hold(1.0)          # (the lead out to it)
L.cabinet(L.T(*L.xz(TA, 17.7, 1.5), deg(A, B) + 10), 0, 0, L.gy(TA, 17.7, 1.5), 0xc8453e); L.jack(*L.xz(TA, 13.6, 4.2), 130); L.halo(L.T(*L.xz(T, 0.735, 1.05), math.degrees(T.a)), 0, 0, q + 0.2, 0.7, 0.5, CYAN, 0.12)

# ---- between the doors: turbos on a bench, ear defenders on their hooks; the evening's figures in chalk before door 1
F = TA.small(); hold(0.55); TA.box('wood', 5.85, 7.45, 0.12, 0.72, Y + 0.84, Y + 0.9, WOOD, ''); [F.box('metal', u - 0.03, u + 0.03, v - 0.03, v + 0.03, L.gy(TA, u, v) - 0.05, Y + 0.84, DARK, 'bt') for u in (5.92, 7.38) for v in (0.18, 0.66)]; F.box('wood', 5.9, 7.4, 0.16, 0.66, Y + 0.24, Y + 0.28, dim(WOOD, 0.8), '')
for u, r, c in ((6.05, 0.14, 0xd9dce0), (6.5, 0.11, 0xb9a07a), (6.95, 0.16, 0xc9ccd2)): L.turbo(F, u, 0.42, Y + 0.9, r, c)
[F.tube('metal', [(5.98 + 0.34 * i, 0.4, Y + 0.33), (6.2 + 0.34 * i, 0.4, Y + 0.33)], 0.075, c, 9) for i, c in enumerate((0x9a7a5a, 0xb9bdc3, 0x8f959c, 0xa98a6a))]; F.box('wood', 5.95, 7.35, 0.0, 0.03, Y + 1.78, Y + 1.92, 0x8a6f58, 'n')
for i, c in enumerate((0xe8b23c, 0xd9577a, 0x4f9fb0, 0xe8e4dc)):
    u = 6.12 + 0.36 * i; F.tube('metal', [(u, 0.03, Y + 1.86), (u, 0.09, Y + 1.85), (u, 0.09, Y + 1.88)], 0.008, STEEL, 4)
    if i != 2: F.tube('paint', [(u + 0.1 * math.cos(a), 0.08, Y + 1.72 + 0.14 * math.sin(a)) for a in (math.pi * k / 7 for k in range(8))], 0.013, DARK, 4); [F.tube('paint', [(u + s * 0.045, 0.08, Y + 1.68), (u + s * 0.075, 0.08, Y + 1.68), (u + s * 0.125, 0.08, Y + 1.68), (u + s * 0.13, 0.08, Y + 1.68)], 0.055, c, 9) for s in (-1, 1)]; [F.face('paint', [(u + s * 0.131, 0.08 + 0.055 * math.cos(math.pi * k / 4), Y + 1.68 + 0.055 * math.sin(math.pi * k / 4)) for k in range(8)], dim(c, 0.9), (s, 0, 0)) for s in (-1, 1)]
L.word(F, 6.65, 0.012, Y + 2.05, 'KUULOSUOJAIMET', 0.1, 0xe6eaee, keep=0.5); L.solid(TA, 5.85, 7.45, 0.1, 0.75, Y + 0.95)
x, z = L.xz(TA, 3.2, 3.0); T = L.T(x, z, deg(A, B) + 24); F = T.small(); y0 = L.gy(T); hold(0.5); T.box('wood', -0.85, 0.85, -0.04, 0.0, y0 + 0.55, y0 + 1.95, 0x9a7a5a, ''); T.box('paint', -0.79, 0.79, 0.0, 0.006, y0 + 0.61, y0 + 1.89, 0x2c3a38, 'nbtwe')
[F.bar('wood', (s * 0.92, 0.05, y0 - 0.02), (s * 0.86, -0.02, y0 + 1.98), 0.06, 0.04, 0x8a6f58) for s in (-1, 1)]; [F.bar('wood', (s * 0.6, -0.55, y0 - 0.02), (s * 0.6, -0.05, y0 + 1.7), 0.05, 0.03, 0x7a604a) for s in (-1, 1)]; hold(1.0)
L.word(F, 0, 0.012, y0 + 1.65, 'ILLAN AJOT', 0.15, 0xf4e6b8, font='slant', keep=0.6); [L.word(F, u, 0.012, y0 + 1.46, w, 0.09, c, font='slim', keep=0.6) for u, w, c in ((-0.55, 'NRO', 0xd9dcd6), (0.02, 'HV', PINK), (0.52, 'NM', CYAN))]; F.box('paint', -0.7, 0.7, 0.006, 0.01, y0 + 1.41, y0 + 1.418, 0xb9c4be, 'n')
for i, (a, b, c) in enumerate((('1', '212', '298'), ('2', '341', '467'), ('3', '163', '235'), ('4', '275', '390'), ('5', '?', '?'))): [L.word(F, u, 0.012, y0 + 1.24 - 0.145 * i, w, 0.1, k, font='slant', keep=0.6) for u, w, k in ((-0.55, a, 0xe9ece6), (0.02, b, 0xf0b8cb if i != 1 else 0xf6d34a), (0.52, c, 0xb5e4e6 if i != 1 else 0xf6d34a))]
F.box('wood', -0.4, 0.4, 0.0, 0.06, y0 + 0.57, y0 + 0.6, 0x8a6f58, 'n'); L.solid(T, -0.85, 0.85, -0.5, 0.08, y0 + 1.95)
for u, v, r, c in ((4.7, 5.0, 200, 0xc97a8a), (5.7, 5.5, 188, 0x5f9ea8), (6.9, 5.4, 172, 0xd9a24a), (12.9, 5.8, 160, 0x8f7ab8)): L.chair(*L.xz(TA, u, v), deg(A, B) + r, c)
L.reel(*L.xz(TA, 5.9, 4.2)); T = L.T(*L.xz(TA, 5.9, 4.2)); F = T.small(); y0 = L.gy(T) + 0.72; [F.lathe('paint', a, b, [(0.035, y0), (0.042, y0 + 0.09), (0.034, y0 + 0.085), (0.03, y0 + 0.07)], c, 8) for a, b, c in ((0.3, 0.1, 0xe8e4dc), (0.12, 0.36, 0xd97a9c), (-0.3, -0.2, 0x5f9ea8))]; F.lathe('metal', 0.33, -0.18, [(0.05, y0), (0.05, y0 + 0.24), (0.035, y0 + 0.27), (0.035, y0 + 0.32), (0.0, y0 + 0.325)], 0xb9bec4, 9, cap=False)
L.cooler(*L.xz(TA, 7.6, 6.0), 30); L.rubbish(*L.xz(TA, 12.4, 0.5)); L.boombox(*L.xz(TA, 5.9, 4.2), deg(A, B) + 20, M.ground(*L.xz(TA, 5.9, 4.2)) + 0.72); L.cones([L.xz(TA, u, 1.0) for u in (7.9, 11.3)])

# ---- the queue along the fence, a number behind each windscreen
SCR = dict(e36=((0.66, 0.955), (0.32, 1.14)), golf2=((0.62, 1.0), (0.36, 1.16)), v940=((0.6, 0.985), (0.3, 1.21)), evo6=((0.62, 1.02), (0.34, 1.195)))
def queue(x, z, dg, what, no):
    L.car(x, z, dg, what); T = L.T(x, z, dg); F = T.small(); (f0, h0), (f1, h1) = SCR[what.split(' ')[0]]; g = L.gy(T, 0, f0); n = (h1 - h0, f0 - f1); l = math.hypot(*n); n = (n[0] / l, n[1] / l); P = lambda u, t, o=0.03: (u, f0 + (f1 - f0) * t + n[0] * o, g + h0 + (h1 - h0) * t + n[1] * o + 0.03 * (1 - u / 0.6))
    hold(0.4); F.face('paint', [P(0.1, 0.02), P(0.54, 0.02), P(0.54, 1.0), P(0.1, 1.0)], 0xf6f1e4, (0, n[0], n[1])); hold(1.0)
    from carlife import outline
    for Q, _ in outline(str(no), 0.72, 'sans')[0]: F.face('paint', [P(0.32 + q[0] * l, 0.15 + q[1], 0.04) for q in Q], 0xb0407f, (0, n[0], n[1]))
queue(-4510.2, 435.9, 22, 'golf2 #40359a', 5); queue(-4513.7, 434.6, 18, 'evo6 #c80d14', 6); queue(-4520.4, 432.0, 25, 'v940 #14233f', 7); queue(-4528.0, 429.4, 14, 'e36 #e3ab12', 9)
L.car(-4537.6, 426.9, 21, 'golf2 #1b1c20'); L.car(*L.xz(TB, 18.6, 3.0), deg(B, C) + 7, 'e36 #e9e9e6'); L.burn((-4500.5, 440.6), (-4517.0, 438.4), 0.5); L.burn((-4531.0, 437.0), (-4545.0, 436.0), -1.6, dark=0.5)

# ---- the yard's corner: a skip of silencers and pipes, what fell beside it, gearboxes on their pallets with a tag each
T = L.T(-4552.6, 423.8, 66); F = T.small(); y0 = L.gy(T); hold(0.65)
for s in (-1, 1): T.face('metal', [(-2.2, s * 0.85, y0 + 0.15), (2.2, s * 0.85, y0 + 0.15), (2.9, s * 1.05, y0 + 1.5), (-2.9, s * 1.05, y0 + 1.5)], 0x9a5b4a, (0, s, -0.1)); T.face('metal', [(-2.1, s * 0.8, y0 + 0.3), (2.1, s * 0.8, y0 + 0.3), (2.82, s * 0.98, y0 + 1.5), (-2.82, s * 0.98, y0 + 1.5)], 0x6d4236, (0, -s, 0.1)); T.box('metal', -2.95, 2.95, *sorted((s * 0.97, s * 1.1)), y0 + 1.46, y0 + 1.56, 0x8a5042, ''); [F.bar('metal', (u * 0.78, s * 0.87, y0 + 0.15), (u, s * 1.07, y0 + 1.46), 0.1, 0.06, 0x8a5042) for u in (-1.9, -0.65, 0.65, 1.9)]
for s in (-1, 1): T.face('metal', [(s * 2.2, -0.85, y0 + 0.15), (s * 2.2, 0.85, y0 + 0.15), (s * 2.9, 1.05, y0 + 1.5), (s * 2.9, -1.05, y0 + 1.5)], 0x94574a, (s, 0, -0.3)); T.box('metal', *sorted((s * 2.85, s * 2.97)), -1.1, 1.1, y0 + 1.46, y0 + 1.56, 0x8a5042, ''); [F.lathe('metal', s * 2.0, v, [(0.07, y0 - 0.02), (0.07, y0 + 0.16)], DARK, 6) for v in (-0.6, 0.6)]
T.face('metal', [(-2.75, -0.96, y0 + 1.36), (2.75, -0.96, y0 + 1.36), (2.75, 0.96, y0 + 1.38), (-2.75, 0.96, y0 + 1.38)], 0x55483f, (0, 0, 1)); L.solid(T, -2.9, 2.9, -1.1, 1.1, y0 + 1.56)
def pipe(F, u, v, y, a, l, c, tilt=0.0, box=True):
    """An old exhaust: a silencer, its bent pipes."""
    q = lambda t, o=0.0: (u + math.cos(a) * t - math.sin(a) * o, v + math.sin(a) * t + math.cos(a) * o, y + tilt * t + 0.1)
    F.tube('metal', [q(-l / 2), q(-l * 0.2, 0.05), q(l * 0.1), q(l * 0.32, 0.12), q(l / 2, 0.1)], 0.032, c, 5)
    if box: F.tube('metal', [q(-l * 0.2, 0.05), q(-l * 0.2 + 0.5, 0.03)], 0.11, dim(c, 1.1), 8); F.tube('metal', [q(-l * 0.2 - 0.02, 0.05), q(-l * 0.2, 0.05)], 0.09, dim(c, 0.8), 8)
for i in range(15): pipe(F, R.uniform(-1.9, 1.9), R.uniform(-0.6, 0.6), y0 + 1.36 + 0.055 * (i % 6), R.uniform(-0.6, 0.6) + (math.pi if i % 2 else 0), R.uniform(1.4, 2.4), (0x8f8078, 0xa98468, 0x7c7f86, 0xb9b4ad)[i % 4], R.uniform(-0.12, 0.3), i % 3 != 2)
for i in range(6): pipe(F, 0.3 + R.uniform(-1.6, 1.6), -1.7 - R.uniform(-0.2, 0.5), y0 - 0.03 + 0.06 * (i % 3), R.uniform(-0.5, 0.5), R.uniform(1.3, 2.0), (0xa98468, 0x8f8078, 0x94999f)[i % 3], 0.0, i % 2 == 0)
def gearbox(F, u, v, y, turn, c, tag):
    q = lambda a, b: (u + math.cos(turn) * a - math.sin(turn) * b, v + math.sin(turn) * a + math.cos(turn) * b)
    for a, b, r0, r1 in ((-0.34, -0.14, 0.2, 0.17), (-0.14, 0.12, 0.14, 0.12), (0.12, 0.34, 0.11, 0.07)): F.tube('metal', [(*q(a, 0), y + 0.2), (*q((a + b) / 2, 0), y + 0.2), (*q(b, 0), y + 0.2)], (r0 + r1) / 2, c, 9)
    F.face('metal', [(*q(-0.345, 0.17 * math.cos(math.pi * k / 5)), y + 0.2 + 0.17 * math.sin(math.pi * k / 5)) for k in range(10)], 0x2a2b31, (-math.cos(turn), -math.sin(turn), 0)); F.tube('metal', [(*q(0.0, -0.2), y + 0.15), (*q(0.0, 0.2), y + 0.15)], 0.07, dim(c, 0.9), 8); F.face('sheet', [(*q(-0.02, 0.215), y + 0.02), (*q(0.12, 0.215), y + 0.02), (*q(0.12, 0.215), y + 0.12), (*q(-0.02, 0.215), y + 0.12)], tag, (0, 1, 0))
for i, u in enumerate((10.35, 15.35)):
    x, z = L.xz(TB, u, 0.75); L.pallets(x, z, deg(B, C) + 2 * i, 1 + i); t = L.T(x, z, deg(B, C) + 2 * i); hold(0.5); [gearbox(t.small(), a, b, L.gy(t) + 0.145 * (1 + i), r, c, g) for a, b, r, c, g in ((-0.05, 0.2, 0.1 + i, 0xb4b8bd, 0xf0c84a), (0.05, -0.18, 3.0 - 0.3 * i, 0xa39c92, 0xd97a9c))]; hold(1.0)
L.tyres(*L.xz(TB, 23.0, 0.6), 4); L.tyres(*L.xz(TB, 23.7, 0.75), 3); L.drums(*L.xz(TB, 5.65, 0.45), deg(B, C), 1); L.flood(-4547.6, 420.8, 340, 6.5, 2, col=0xf2ecff, throw=9.0, k=0.17)
L.word(TB, 20.2, 0.012, Y + 3.75, 'VAIHTEISTOT', 0.5, 0xe6eaee, keep=0.4); L.wreck(-4557.2, 434.8, 187, 0xa3abb0, kind='hatch'); L.engine(-4555.6, 430.6, 30); L.tyres(-4558.6, 431.2, 5); L.tyres(-4557.9, 430.7, 2)          # (a donor for its box and what came out of it)

# ---- the mesh fence along the street, its gate slid open
L.fence([(-4557.0, 417.6), (-4549.0, 418.6), (-4541.0, 421.0), (-4525.0, 426.4), (-4512.0, 431.0), (-4505.3, 433.3), (-4505.0, 436.2)], 1.75, 0x33363f, wire=True)
T = L.T(-4505.35, 429.6, 88); F = T.small(); y0 = L.gy(T, 6, 0) + 0.12; hold(0.6); [F.bar('metal', (0.4, 0, y0 + h), (6.9, 0, y0 + h), 0.06, 0.06, 0x3d414b) for h in (0.05, 1.7)]; [F.bar('metal', (u, 0, y0 + 0.05), (u, 0, y0 + 1.7), 0.05, 0.05, 0x3d414b, 'az') for u in (0.4, 2.55, 4.7, 6.9)]; [T.face('mesh', [(0.4, 0, y0 + 0.05), (6.9, 0, y0 + 0.05), (6.9, 0, y0 + 1.7), (0.4, 0, y0 + 1.7)], 0xb9c2c8, (0, s, 0)) for s in (1, -1)]; hold(1.0)
L.S.wall(L.xz(T, 0.4, 0), L.xz(T, 6.9, 0), top=y0 + 1.7, both=True); L.post(L.T(-4504.95, 446.9), 0, 0, 0.1, 1.9); L.T(-4504.95, 446.9).box('metal', -0.06, 0.06, -0.06, 0.06, 20.0, 22.3, 0x3d414b, 'b')
L.lights([(-4504.6, 447.6), (-4504.5, 435.4)], h=4.3, sag=0.5)
L.S.clear((-4556, 419), (-4541, 422), (-4506, 434), (-4504, 448), (-4525, 446), (-4549, 455), (-4560, 440))
L.done()
