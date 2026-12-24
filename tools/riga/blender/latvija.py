"""The hotel Latvija at the corner of Elizabetes iela and Brivibas iela, Riga: a slab of 26 storeys (1979, clad anew in 2001), long sides of level grey bands and rows of windows
in a frame of blue glass, the lifts' own grey slab standing out at one end and over the roof, an escape stair in a cage up the other; at its foot three storeys in grey panels,
glazed to the street, and the striped glass prow of the shops on Brivibas.
Plan and heights are the city's own 3D model (main roof 88.8, the lifts' slab 103.2, the foot 20.3), the fronts were read off street photographs. No firm's name on it.

    /tmp/bv/bin/python tools/riga/blender/latvija.py
"""
import math

from riga import IRON, M, Kit, Site, dim, mixed
import parts
from skykit import roof, shine

parts.hold(0.8)
O = (1160.0, -386.0)
S = Site('latvija', O, 7.0); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, O, 45.0, f); q = t.small()       # u along the slab to Brivibas iela (south-east), v to Elizabetes iela (south-west)
GREY, BAND, WHITE, FOOT, BROWN, DARK, PALE, ROOF = 0xa2a8b0, 0x949ba4, 0xeceff2, 0x8b9199, 0x8a8583, 0x565d66, 0xc8ccd0, 0xb4b3b0
W = lambda u, v: (O[0] + u * t.c - v * t.s, O[1] + u * t.s + v * t.c)
G = 6.4


def quad(part, a, b, y0, y1, col, T=t): L = math.dist(a, b); T.face(part, [(*a, y0), (*b, y0), (*b, y1), (*a, y1)], col, (-(b[1] - a[1]) / L, (b[0] - a[0]) / L, 0))


# ------------------------------------------------------------------ the tower
U0, U1, V0, V1, Y0, TOP, N = -18.0, 22.6, -10.7, 6.2, 19.6, 88.8, 22
row = (TOP - 3.2 - Y0) / N
for a, b in (((U0, V1), (U1, V1)), ((U1, V0), (U0, V0))):                       # its two long sides: glass all over, the bands and the pale panels stand before it
    L = U1 - U0; d = 1 if a[0] < b[0] else -1; o = d; s0, s1 = (3.0, L - 4.7) if d > 0 else (4.7, L - 3.0); P = lambda s, e: (a[0] + d * s, a[1] + o * e)
    shine(t, 'novira', a, b, Y0, TOP, (1.5, row))
    for i in range(N + 1):
        y = Y0 + row * i; lo, hi = (y - 0.55 if i else y - 0.4), y + 0.72; hi = min(hi, TOP - 2.6); c = BAND if i % 2 else dim(BAND, 1.04)
        quad('panels', P(s0, 0.14), P(s1, 0.14), lo, hi, c); t.face('concrete', [(*P(s0, 0), hi), (*P(s1, 0), hi), (*P(s1, 0.14), hi), (*P(s0, 0.14), hi)], PALE, (0, 0, 1)); t.face('concrete', [(*P(s0, 0), lo), (*P(s1, 0), lo), (*P(s1, 0.14), lo), (*P(s0, 0.14), lo)], dim(BAND, 0.8), (0, 0, -1))
        if i == N: break
        n = 16; w = (s1 - s0) / n; y1 = Y0 + row * (i + 1) - 0.55
        for j in range(n):
            x = s0 + w * j + (0.0 if (j + i // 1) % 2 else w - 0.86); quad('concrete', P(x, 0.07), P(x + 0.86, 0.07), hi, y1, WHITE)
    for s in (s0, s1): quad('concrete', P(s - 0.12, 0.2), P(s + 0.12, 0.2), Y0, TOP - 2.6, PALE)
    quad('concrete', P(0, 0.1), P(L, 0.1), TOP - 0.35, TOP + 0.35, PALE)
    # the rail that leans out over the roof's edge
    for i in range(27): x = L * (i + 0.5) / 27; q.bar('metal', (*P(x, -0.3), TOP + 0.3), (*P(x, 1.1), TOP + 2.1), 0.07, 0.07, 0xd5d9dc)
    q.bar('metal', (*P(0, 1.1), TOP + 2.1), (*P(L, 1.1), TOP + 2.1), 0.08, 0.08, 0xd5d9dc)
# the north-west end: blue glass, a dark wall between, the escape stair in its cage before it
shine(t, 'novira', (U0, V0), (U0, -6.2), Y0, TOP, (1.5, row)); shine(t, 'novira', (U0, 3.0), (U0, V1), Y0, TOP, (1.5, row))
quad('panels', (U0 + 0.5, -6.2), (U0 + 0.5, 3.0), Y0, TOP, DARK)
for v, g in ((-6.2, 1), (3.0, -1)): t.face('panels', [(U0, v, Y0), (U0 + 0.5, v, Y0), (U0 + 0.5, v, TOP), (U0, v, TOP)], DARK, (0, g, 0))
c0, c1, IR = -3.6, -0.6, 0xc6ccd2
for v in (c0, c1):
    t.bar('paint', (U0 - 0.9, v, Y0), (U0 - 0.9, v, TOP + 4), 0.16, 0.16, IR)
for i in range(N + 2):
    y = Y0 + row * i; g = 1 if i % 2 else -1; m = (c0 + c1) / 2; t.box('concrete', U0 - 0.9, U0 + 0.5, c0, c1, y - 0.1, y, dim(IR, 0.9), 'e')
    if i <= N: t.face('concrete', [(U0 - 0.85, m - g * 1.4, y), (U0 - 0.1, m - g * 1.4, y), (U0 - 0.1, m + g * 1.4, y + row), (U0 - 0.85, m + g * 1.4, y + row)], dim(IR, 0.82), (0, -g * 0.6, 1)); t.face('concrete', [(U0 - 0.85, m - g * 1.4, y - 0.12), (U0 - 0.1, m - g * 1.4, y - 0.12), (U0 - 0.1, m + g * 1.4, y + row - 0.12), (U0 - 0.85, m + g * 1.4, y + row - 0.12)], dim(IR, 0.7), (0, g * 0.6, -1))
    q.bar('metal', (U0 - 0.9, c0, y + 1.0), (U0 - 0.9, c1, y + 1.0), 0.05, 0.05, IR); q.bar('metal', (U0 - 0.9, c0, y), (U0 - 0.9, c1, y + row), 0.05, 0.05, IR)
# the south-east end: glass, and the lifts' slab of grey panels with its one strip of windows
shine(t, 'novira', (U1, V1), (U1, 2.2), Y0, TOP, (1.35, row)); shine(t, 'novira', (U1, -8.1), (U1, V0), Y0, TOP, (1.35, row))
B0, B1, BV0, BV1, BT = U1, 25.6, -8.1, 2.2, 103.2
quad('panels', (B1, BV1), (B1, BV0), Y0, BT, GREY); shine(t, 'radisson', (B0, BV1), (B1 - 0.7, BV1), Y0, TOP + 6, (1.15, row)); quad('panels', (B1 - 0.7, BV1), (B1, BV1), Y0, BT, GREY); quad('panels', (B0, BV1), (B1 - 0.7, BV1), TOP + 6, BT, GREY)
quad('panels', (B1, BV0), (B0, BV0), Y0, BT, GREY); quad('panels', (B0, BV0), (B0, BV1), TOP, BT, dim(GREY, 0.96)); t.box('concrete', B0 - 0.1, B1 + 0.1, BV0 - 0.1, BV1 + 0.1, BT, BT + 0.3, PALE, '')
for i in range(N + 4):
    y = Y0 + 0.9 + row * i; quad('concrete', (B1 + 0.05, 0.2), (B1 + 0.05, -1.35), y - 0.12, y + 1.75, 0x5a626c); shine(t, 'windark', (B1 + 0.07, 0.08), (B1 + 0.07, -1.23), y, y + 1.63, (0.655, 1.63))
for v in (-4.4,): t.box('concrete', B1, B1 + 0.05, v - 0.05, v + 0.05, Y0, BT, dim(GREY, 0.82), 'tb')
for v in (BV0 + 0.3, BV0 + 3.7, BV0 + 7.0, BV1 - 0.3):                                             # the aerials' brackets on its head
    q.bar('metal', (B1, v, BT - 1.6), (B1 + 1.5, v, BT + 1.6), 0.07, 0.07, 0xd5d9dc); q.bar('metal', (B0, v, BT + 0.3), (B0, v, BT + 2.2), 0.06, 0.06, 0xd5d9dc)
q.bar('metal', (B1 + 1.5, BV0 + 0.3, BT + 1.6), (B1 + 1.5, BV1 - 0.3, BT + 1.6), 0.07, 0.07, 0xd5d9dc)
q.tube('metal', [(24, -3, BT), (24, -3, BT + 6)], 0.07, 0xe8ecee, 5); q.tube('metal', [(23.4, 0.6, BT), (23.4, 0.6, BT + 4)], 0.05, 0xe8ecee, 5)
roof(t, [(U0, V0), (U0, V1), (U1, V1), (U1, V0)], TOP, ROOF); t.box('panels', -11.4, 19.4, -8.4, 2.0, TOP, 94.6, GREY); t.box('panels', -4.3, 21.0, 2.0, 3.6, TOP, 95.0, dim(GREY, 0.94)); q.box('metal', -9, -5, -6, -3, 94.6, 96.2, 0xc3c8cc); q.box('metal', 2, 8, -6.6, -4, 94.6, 95.8, 0xb9bec3)

# ------------------------------------------------------------------ its foot: the roof, the lamps of its rooms, the panelled ends
PT = 20.3; A, B, C, D = (-38.0, 20.1), (37.3, 18.1), (36.5, -10.3), (-39.2, -24.6)
roof(t, [D, A, B, C, (36.5, -25.8)], PT - 0.7, ROOF)
P = lambda s, e=0.0: (A[0] + (B[0] - A[0]) * s / 75.33 - 0.0266 * e, A[1] + (B[1] - A[1]) * s / 75.33 + e)                # along the street's front from its north-west corner, e out of it


def cap(a, b, y=PT, w=0.5):
    """The top of a panelled wall: its coping, its back over the roof."""
    L = math.dist(a, b); n = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L); X = lambda p, e: (p[0] + n[0] * e, p[1] + n[1] * e)
    t.face('concrete', [(*X(a, 0.06), y), (*X(b, 0.06), y), (*X(b, -w), y), (*X(a, -w), y)], PALE, (0, 0, 1)); quad('panels', X(b, -w), X(a, -w), y - 0.75, y, dim(FOOT, 0.9))


def panelled(a, b, lift, col, bays):
    """The folded panels over Antonijas iela: an upper tier that leans out over a row of windows, a lower one over another, pale fins between the bays."""
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-d[1], d[0]); X = lambda s, e: (a[0] + d[0] * s + n[0] * e, a[1] + d[1] * s + n[1] * e); w = L / bays
    for y0, y1, e0, e1 in ((14.9, PT, 0.55, 0.0), (10.6, 13.0, 0.75, 0.15), (G, 8.6, 0.55, 0.55)):
        t.face('panels', [(*X(0, e0), y0), (*X(L, e0), y0), (*X(L, e1), y1), (*X(0, e1), y1)], col, (n[0], n[1], 0.15)); t.face('panels', [(*X(0, -0.4), y0), (*X(L, -0.4), y0), (*X(L, e0), y0), (*X(0, e0), y0)], dim(col, 0.72), (0, 0, -1))
        for s, g in ((0, -1), (L, 1)): t.face('panels', [(*X(s, -0.5), y0), (*X(s, e0), y0), (*X(s, e1), y1), (*X(s, -0.5), y1)], col, (d[0] * g, d[1] * g, 0))
    for y0, y1, h in ((13.0, 14.9, 0), (8.6, 10.6, 1)):
        quad('panels', X(0, -0.1), X(L, -0.1), y0 - 0.1, y1 + 0.05, dim(col, 0.8))
        for i in range(bays):
            if (i + h) % 3 != 2: s = w * i + 0.5; shine(t, 'windark', X(s, -0.05), X(s + w - 1.0, -0.05), y0 + 0.05, y1, (0.9, y1 - y0))
    for i in range(bays + 1):
        s = min(max(w * i, 0.2), L - 0.2)
        for (ya, ea), (yb, eb) in (((14.8, 0.8), (PT + 0.1, 0.25)), ((10.4, 1.0), (13.1, 0.4))): t.face('concrete', [(*X(s - 0.17, ea), ya), (*X(s + 0.17, ea), ya), (*X(s + 0.17, eb), yb), (*X(s - 0.17, eb), yb)], PALE, (n[0], n[1], 0)); [t.face('concrete', [(*X(s + g * 0.17, ea - 0.35), ya), (*X(s + g * 0.17, ea), ya), (*X(s + g * 0.17, eb), yb), (*X(s + g * 0.17, eb - 0.35), yb)], dim(PALE, 0.9), (d[0] * g, d[1] * g, 0)) for g in (-1, 1)]
        q.box('concrete', *sorted((X(s, 0.2)[0] - 0.17, X(s, 0.2)[0] + 0.17)), *sorted((X(s, 0.2)[1] - 0.17, X(s, 0.2)[1] + 0.17)), G, 10.6, PALE)
    cap(a, b)


quad('panels', (36.5, -25.8), D, G, PT, BROWN); quad('panels', C, (36.5, -25.8), G, PT, FOOT); cap((36.5, -25.8), D)
panelled(D, A, 0, BROWN, 11); panelled(A, P(3.4), 0, BROWN, 1)
# pale upright sheets over the glass house of the restaurant
quad('panels', P(3.4), P(29), 14.0, PT, mixed(PALE, GREY, 0.35)); cap(P(3.4), P(29))
for i in range(14): s = 3.6 + 25.2 * i / 13; quad('concrete', P(s - 0.13, 0.3), P(s + 0.13, 0.3), 14.6, PT + 0.15, PALE); [t.face('concrete', [(*P(s + g * 0.13), 14.6), (*P(s + g * 0.13, 0.3), 14.6), (*P(s + g * 0.13, 0.3), PT + 0.15), (*P(s + g * 0.13), PT + 0.15)], dim(PALE, 0.85), (g, 0, 0)) for g in (-1, 1)]
for a, b in ((P(3.4, 5.6), P(26.6, 5.6)), (P(3.4), P(3.4, 5.6)), (P(26.6, 5.6), P(26.6))): shine(t, 'greenfoot', a, b, G, 14.3, (1.9, 1.9)); quad('concrete', a, b, 14.2, 14.75, DARK)
roof(t, [P(3.4), P(3.4, 5.6), P(26.6, 5.6), P(26.6)], 14.7, ROOF)
# the glazed halls to the street and round the corner, a grey band standing out over them
quad('panels', P(29, 0.9), P(75.3, 0.9), 15.2, PT, FOOT); quad('panels', (B[0] + 0.9, B[1] + 0.9), (C[0] + 0.9, C[1]), 15.2, PT, FOOT); t.face('panels', [(*P(75.2, 0.9), 15.2), (B[0] + 0.9, B[1] + 0.9, 15.2), (B[0] + 0.9, B[1] + 0.9, PT), (*P(75.2, 0.9), PT)], FOOT, (0, 1, 0)); quad('panels', P(29), P(29, 0.9), 14.0, PT, FOOT)
for a, b in ((P(29, 0.9), P(75.3, 0.9)), ((B[0] + 0.9, B[1] + 0.9), (C[0] + 0.9, C[1]))): cap(a, b, PT, 1.4)
t.face('panels', [(*P(29), 15.2), (*P(75.3), 15.2), (B[0] + 0.9, B[1] + 0.9, 15.2), (*P(29, 0.9), 15.2)], dim(FOOT, 0.72), (0, 0, -1)); t.face('panels', [(B[0], B[1], 15.2), (C[0], C[1], 15.2), (C[0] + 0.9, C[1], 15.2), (B[0] + 0.9, B[1] + 0.9, 15.2)], dim(FOOT, 0.72), (0, 0, -1))
shine(t, 'greenfoot', P(26.6), P(75.33), G + 0.9, 15.2, (2.45, 1.95)); shine(t, 'greenfoot', B, C, G + 0.9, 15.2, (2.4, 1.95)); quad('granite', P(26.6, 0.1), P(75.33, 0.1), G, G + 1.0, 0x7f848a); quad('granite', (B[0] + 0.1, B[1]), (C[0] + 0.1, C[1]), G, G + 1.0, 0x7f848a)
for i in range(20): s = 27.2 + 47.9 * i / 19; quad('concrete', P(s - 0.08, 0.2), P(s + 0.08, 0.2), G + 0.9, 15.2, 0x5a626a)
for s in (30.4, 43.5): shine(t, 'shopglass', P(s, 0.25), P(s + 4.6, 0.25), G + 1.0, 9.9, (1.15, 2.9)); [q.box('metal', P(s + 2.3 + g * 0.16)[0] - 0.02, P(s + 2.3 + g * 0.16)[0] + 0.02, P(s, 0.28)[1], P(s, 0.36)[1], 8.1, 9.1, 0xd8dcdf) for g in (-1, 1)]
# the porch over the drive: a grey slab on four pairs of posts
for a, b in ((P(31, 6.4), P(57.4, 6.4)), (P(31), P(31, 6.4)), (P(57.4, 6.4), P(57.4))): quad('panels', a, b, 12.6, 14.0, GREY); quad('concrete', a, b, 13.9, 14.15, PALE)
roof(t, [P(31), P(31, 6.4), P(57.4, 6.4), P(57.4)], 14.0, ROOF); t.face('panels', [(*P(31), 12.6), (*P(57.4), 12.6), (*P(57.4, 6.4), 12.6), (*P(31, 6.4), 12.6)], 0xd9dadb, (0, 0, -1))
for i in range(4):
    s = 33.4 + 7.2 * i; u, v = P(s, 5.2); t.box('concrete', u - 0.38, u + 0.38, v - 0.38, v + 0.38, G, 12.6, 0xc2c6cb, 'tb'); S.post(*W(u, v), 0.5, 13)
    for x in (2.2, 4.4): c = P(s + 3.4, x - 1.0); first = len(f.f); q.box('lamp', c[0] - 0.3, c[0] + 0.3, c[1] - 0.3, c[1] + 0.3, 12.52, 12.6, 0xffe2ba, 't')
# three flags from their poles over the restaurant
for i, C3 in enumerate(((0x9e2b3a, 0xf4f2ee, 0x9e2b3a), (0x2c4fa0, 0x2c4fa0, 0x2c4fa0), (0x9e2b3a, 0xf4f2ee, 0x9e2b3a))):
    s = 20.4 + 2.6 * i; a, b = P(s, 0.1), P(s, 3.6); q.bar('metal', (*a, 16.0), (*b, 20.6), 0.07, 0.07, 0xe8ecee)
    X = lambda h, w: (P(s, 3.5 - h * 1.5)[0] + w * 0.5, P(s, 3.5 - h * 1.5)[1] - w * 0.12, 20.5 - h * 1.95 - w * 0.95)
    for j, (h0, h1) in enumerate(((0, 0.42), (0.42, 0.62), (0.62, 1.04))):
        for w0, w1 in ((0, 0.9), (0.9, 1.9)): R = [X(h0, w0), X(h1, w0), X(h1, w1), X(h0, w1)]; e = 0.06 if w1 > 1 else -0.06; [q.face('paint', R, dim(C3[j], 1.0 + e), (0.2, g, 0.1), g < 0) for g in (1, -1)]
# planters with their pale walls before the restaurant are the street's; the houses of plant on the roof
for u0, u1, v0, v1, y in ((-37, -18.9, -6.3, 6.2, 23.5), (14.2, 28.3, -25.8, -13.0, 22.5), (-34.2, -22, -24.4, -12.1, 23.8), (25.6, 28.5, -11.4, -4.0, 22.7)): t.box('panels', u0, u1, v0, v1, PT - 0.7, y, mixed(FOOT, GREY, 0.5))

# ------------------------------------------------------------------ the shops' prow on Brivibas iela: glass behind level blades, leaning out to its point
A2, B2, C2, C3 = (37.4, -8.6), (49.65, 17.4), (48.95, -6.4), (48.45, -26.1); LE = 1.5; T2, H = 21.4, 14.0
b2 = (B2[0] + 0.45 * LE, B2[1] + LE * 1.1); c2 = (C3[0] + 0.5, C3[1]); a2 = (A2[0] - 0.35, A2[1])
shine(t, 'slats', A2, B2, G, T2, (1.8, 3.8), 0xa4b0b8, b2, a2); shine(t, 'slats', B2, C3, G, T2, (1.8, 3.8), 0xa4b0b8, c2, b2)
roof(t, [a2, b2, (C2[0] + 0.5, C2[1]), (A2[0] + 1, A2[1] - 1)], T2 - 0.5, ROOF)
quad('panels', (c2[0] - 0.35, c2[1]), (b2[0] - 0.35, b2[1] - 0.6), T2 - 1.6, T2, 0x8f969d); quad('panels', (b2[0] - 0.3, b2[1] - 0.5), (a2[0] + 0.3, a2[1]), T2 - 1.6, T2, 0x8f969d); t.face('concrete', [(*b2, T2), (*c2, T2), (c2[0] - 0.35, c2[1], T2), (b2[0] - 0.35, b2[1] - 0.6, T2)], PALE, (0, 0, 1)); t.face('concrete', [(*b2, T2), (*a2, T2), (a2[0] + 0.3, a2[1], T2), (b2[0] - 0.3, b2[1] - 0.5, T2)], PALE, (0, 0, 1))
for i in range(13):
    y = 10.6 + 0.85 * i; h = (y - G) / (T2 - G); z = lambda a, b: (a[0] + (b[0] - a[0]) * h, a[1] + (b[1] - a[1]) * h); a, b, c = z(A2, a2), z(B2, b2), z(C3, c2)
    for p, r in ((a, b), (b, c)):
        L = math.dist(p, r); d = ((r[0] - p[0]) / L, (r[1] - p[1]) / L); n = (-d[1], d[0]); X = lambda s, e: (p[0] + d[0] * s + n[0] * e, p[1] + d[1] * s + n[1] * e); E = 0.42; e0, e1 = (0, L + 0.1) if p == a else (-0.1, L)
        quad('concrete', X(e0, E), X(e1, E), y - 0.09, y + 0.09, 0xb9c0c5); t.face('concrete', [(*X(e0, 0.05), y + 0.09), (*X(e1, 0.05), y + 0.09), (*X(e1, E), y + 0.09), (*X(e0, E), y + 0.09)], 0xcdd2d6, (0, 0, 1)); t.face('concrete', [(*X(e0, 0.05), y - 0.09), (*X(e1, 0.05), y - 0.09), (*X(e1, E), y - 0.09), (*X(e0, E), y - 0.09)], 0x8d959c, (0, 0, -1))
L = math.dist(B2, C3)
for a, b, e in ((B2, C3, 0.5),): quad('panels', (a[0] + e, a[1] - 0.6), (b[0] + e, b[1]), 9.4, 10.35, 0x8f969d); t.face('panels', [(a[0] + 0.05, a[1] - 0.6, 9.4), (b[0] + 0.05, b[1], 9.4), (b[0] + e, b[1], 9.4), (a[0] + e, a[1] - 0.6, 9.4)], 0x6d747b, (0, 0, -1))
for i in range(6): v = 13.6 - 7.6 * i; quad('concrete', (48.95 + 0.42 + (v - 0) * 0.016, v + 0.25), (48.95 + 0.42 + v * 0.016, v - 0.25), G, 9.4, 0xaab1b6)
# the stair of steel between the hotel and the shops
for i in range(16): q.box('metal', 39.3 + 0.02 * i, 41.0 + 0.02 * i, 11.4 - 0.62 * i, 11.95 - 0.62 * i, 7.35 + 0.42 * i, 7.41 + 0.42 * i, 0xaab1b6, '')
for u in (39.25, 41.35): q.bar('metal', (u, 11.9, 7.2), (u, 2.0, 13.8), 0.08, 0.3, 0x8f969d); q.bar('metal', (u, 11.9, 8.3), (u, 2.0, 14.9), 0.05, 0.05, 0x8f969d)

try: S.house(676, *O, hide=True, r=75); S.house(757, 1149, -366, hide=True, r=75); S.house(762, 1189, -355, hide=True, r=75)
except Exception as e: print('WARNING: the map has no such house now:', e)
S.free(*W(6.0, 22.2), 45.0, 13.2, 3.4)
k.shade(2.6, 14, 0.55, others=[f]); f.shade(0.8, 8, 0.5, others=[k])
S.save(dict(main=k, fine=f))
