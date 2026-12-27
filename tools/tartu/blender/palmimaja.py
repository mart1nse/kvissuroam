"""The palm house of the University's botanical garden (Lai 38; tools/tartu/README.md): the great glass house whose sloping front stands behind the garden's wall on Lai, the two lower
ones beside it, the pink old house they were built on to, and what grows inside.

Every corner and roof plane is the Land Board's laser flight of 2024, the panes and doors were read off published photographs and the slanted air photos; the plants inside are guessed.
It stands beside the Toomemägi lap: only what is drawn is new here, a car meets the map's own house and the garden's wall as before.

    /tmp/bv/bin/python tools/tartu/blender/palmimaja.py
"""
import math
import random

from tartu import Kit, M, Site, dim
import parts

parts.hold(0.75)
O = (1304.4, 2390.65)
S = Site('palmimaja', O, 0.0); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, O, -14.6, f); q = t.small()
FRAME, SHEET, PINK, GREY, TRIM, LEAF, STEM = 0xe4e6e8, 0xd9dcde, 0xd8b0a4, 0x8d9aa8, 0xefe9e0, 0x5a8449, 0x7d6250
R = random.Random(4)
gy = lambda u, v: float(M.ground(*[a + b for a, b in zip(t.P(u, v)[:2], S.o)]))


def grid(p, u_, w_, nu, nw, out, fine=1, part='clear', col=0xb9c6c8, thick=0.07):
    """A sheet of panes: from the corner p by u_ (its breadth) and w_ (its height), cut nu by nw by white bars; every fine-th upright is a strong one."""
    at = lambda i, j: tuple(p[c] + u_[c] * i + w_[c] * j for c in range(3)); t.face(part, [at(0, 0), at(1, 0), at(1, 1), at(0, 1)], col, out)
    n = [out[c] / math.sqrt(sum(o * o for o in out)) * 0.05 for c in range(3)]; up = lambda p_: tuple(p_[c] + n[c] for c in range(3))
    for i in range(nu + 1): big = i % fine == 0; (t if big else q).bar('paint', up(at(i / nu, 0)), up(at(i / nu, 1)), thick if big else 0.045, 0.1 if big else 0.05, FRAME, 'az')
    for j in range(nw + 1): big = j in (0, nw); (t if big else q).bar('paint', up(at(0, j / nw)), up(at(1, j / nw)), 0.1 if big else 0.05, 0.1 if big else 0.05, FRAME, 'az')
    if part == 'clear': t.face(part, [tuple(p_[c] - n[c] for c in range(3)) for p_ in (at(0, 0), at(1, 0), at(1, 1), at(0, 1))], col, out)       # (two leaves of glass: a little less is seen through them)


def sheet(P, out, col=SHEET, step=0.6, seam=True):
    """A roof of white sheet with its seams down the slope: P eave a, eave b, top b, top a."""
    t.face('concrete', P, col, out); L = math.dist(P[0], P[1]); n = max(2, round(L / step))
    if not seam: return
    for i in range(1, n): e = i / n; a, b = ([X[j] + (Y[j] - X[j]) * e for j in range(3)] for X, Y in ((P[0], P[1]), (P[3], P[2]))); a[2] += 0.03; b[2] += 0.03; q.bar('metal', a, b, 0.04, 0.05, dim(col, 0.9), 'az')


# ---------------------------------------------------------------- the great house: a sloping front of glass 16 m high
U0, U1 = -0.2, 34.3; TOPN, TOPS, FOOTV = 24.8, 20.9, 16.2; BASE = 5.0
low = min(gy(0, 15), gy(34, 15), gy(0, 0)) - 0.4
grid((U0, FOOTV, BASE), (U1 - U0, 0, 0), (0, 11.6 - FOOTV, TOPS - BASE), 34, 11, (0, TOPS - BASE, FOOTV - 11.6), 2)
sheet([(U0 - 0.15, 11.75, TOPS), (U1 + 0.15, 11.75, TOPS), (U1 + 0.15, 1.4, TOPN), (U0 - 0.15, 1.4, TOPN)], (0, 0.35, 1), 0xdfe2e4)
t.face('concrete', [(U0, 1.4, TOPN), (U1, 1.4, TOPN), (U1, 0, TOPN - 0.35), (U0, 0, TOPN - 0.35)], SHEET, (0, -0.2, 1))
t.box('concrete', U0, U1, FOOTV - 0.35, FOOTV + 0.05, low, BASE, 0xe7e5e0, 'b')
grid((U0, 0, 12.6), (U1 - U0, 0, 0), (0, 0, TOPN - 0.35 - 12.6), 23, 6, (0, -1, 0), 2)
for u, n in ((U0, -1), (U1, 1)):                                                 # (its two ends: glass over a white foot, the east one only over the lower house)
    t.box('concrete', u - 0.12, u + 0.12, 8.0 if n > 0 else 0.0, FOOTV - 0.1, low, BASE, 0xe7e5e0, 'b')
    P = [(u, 0, 12.6), (u, 0, BASE), (u, FOOTV, BASE), (u, 11.6, TOPS), (u, 1.4, TOPN), (u, 0, TOPN - 0.35)]; t.face('clear', P, 0xb9c6c8, (n, 0, 0))
    ytop = lambda v: TOPN + (TOPS - TOPN) * (v - 1.4) / 10.2 if v < 11.6 else TOPS + (BASE - TOPS) * (v - 11.6) / (FOOTV - 11.6)
    for i in range(11): v = 0.05 + 1.6 * i; (t if i % 2 == 0 else q).bar('paint', (u + 0.05 * n, v, BASE), (u + 0.05 * n, v, ytop(v)), 0.07, 0.07, FRAME, 'az')
    for j in range(1, 12): y = BASE + (TOPS - BASE) * j / 11; v = 11.6 + (FOOTV - 11.6) * (TOPS - y) / (TOPS - BASE); q.bar('paint', (u + 0.05 * n, 0.05, y), (u + 0.05 * n, v, y), 0.05, 0.05, FRAME, 'az')
    for a, b in (((0, TOPN - 0.35), (1.4, TOPN)), ((1.4, TOPN), (11.6, TOPS)), ((11.6, TOPS), (FOOTV, BASE))): t.bar('paint', (u + 0.03 * n, a[0], a[1]), (u + 0.03 * n, b[0], b[1]), 0.16, 0.16, FRAME, '')
for v in (0.25, 1.2):                                                           # (the walkway's rails along its top)
    for h in (0.5, 1.0): q.bar('metal', (U0, v, TOPN + h - 0.1), (U1, v, TOPN + h - 0.1), 0.035, 0.035, 0xaab0b4, 'az')
    for i in range(24): u = U0 + (U1 - U0) * i / 23; q.bar('metal', (u, v, TOPN - 0.2), (u, v, TOPN + 0.9), 0.035, 0.035, 0xaab0b4, 'az')
# the pink wall it leans on, below its glass
F = t.front((U1, 0), (U0, 0), 12.6, low, PINK, part='plaster', proud=0.0, yg=lambda s: low + 0.4, foot=0.4)
for s in range(12): x = 1.6 + 2.85 * s; [F.win(x, 1.15, y, y + 1.75, (2, 3), frame=TRIM, sill=TRIM) for y in (5.0, 8.7)]
F.done(ends='')
# ---------------------------------------------------------------- the two lower houses
def lower(u0, u1, front, top, back):
    """A lower glass house: upright front, white sheet roof falling to it, panels for the sun along its back edge."""
    b = 1.4; sheet([(u0, front + 0.2, top), (u1, front + 0.2, top), (u1, b, back), (u0, b, back)], (0, 0.24, 1)); t.face('concrete', [(u0, b, back), (u1, b, back), (u1, -0.4, back - 0.4), (u0, -0.4, back - 0.4)], SHEET, (0, -0.3, 1))
    n = int((u1 - u0 - 2) / 1.75)
    for i in range(n):
        a = u0 + 1 + 1.75 * i; t.face('glass', [(a, 3.1, back - 0.1), (a + 1.68, 3.1, back - 0.1), (a + 1.68, 1.55, back + 0.75), (a, 1.55, back + 0.75)], 0x2c3444, (0, 0.5, 1)); t.face('metal', [(a, 3.1, back - 0.13), (a + 1.68, 3.1, back - 0.13), (a + 1.68, 1.55, back + 0.72), (a, 1.55, back + 0.72)], 0x6d737a, (0, -0.5, -1))
    t.bar('paint', (u0, front + 0.2, top - 0.05), (u1, front + 0.2, top - 0.05), 0.14, 0.2, FRAME, '')


F1, F2 = 5.0, 3.6
lower(34.3, 50.4, 11.4, 15.9, 18.1); lower(50.4, 79.0, 10.1, 14.9, 17.1)
grid((34.45, 11.4, F1 + 0.2), (15.95, 0, 0), (0, 0, 15.85 - F1 - 0.2), 11, 7, (0, 1, 0), 1); t.box('concrete', 34.3, 50.4, 11.1, 11.45, low - 2, F1 + 0.2, 0xe7e5e0, 'b')
t.box('concrete', 50.25, 75.0, 9.8, 10.15, 0.6, F2 + 0.4, 0xe7e5e0, 'b'); grid((50.4, 10.1, F2 + 0.4), (24.6, 0, 0), (0, 0, 14.85 - F2 - 0.4), 16, 7, (0, 1, 0), 1)
t.face('clear', [(50.4, 10.1, 14.9), (50.4, 11.4, 15.9), (50.4, 11.4, F1), (50.4, 10.1, F1)], 0xb9c6c8, (1, 0, 0)); t.face('concrete', [(50.4, 11.4, 15.9), (50.4, 1.4, 18.1), (50.4, 1.4, 17.1), (50.4, 10.3, 14.9)], SHEET, (1, 0, 0))
END = [(75.0, 10.1), (79.3, 8.8), (80.4, 7.3), (80.5, 0.0)]                       # (its round end, in three flats)
for (a, va), (b, vb) in zip(END, END[1:]):
    n = (vb - va, -(b - a)); n = (-n[0], -n[1], 0) if n[0] < 0 else (n[0], n[1], 0); h = lambda v: 14.9 + (17.1 - 14.9) * (10.1 - max(v, 1.4)) / 8.7; L = math.hypot(b - a, vb - va)
    g_ = F2 + 0.2; m = max(1, round(L / 1.5)); t.face('clear', [(a, va, g_), (b, vb, g_), (b, vb, h(vb)), (a, va, h(va))], 0xb9c6c8, n); t.face('concrete', [(a, va, 0.4), (b, vb, 0.4), (b, vb, g_), (a, va, g_)], 0xe7e5e0, n)
    for i in range(m + 1): e = i / m; u, v = a + (b - a) * e, va + (vb - va) * e; t.bar('paint', (u, v, g_), (u, v, h(v)), 0.07, 0.07, FRAME, 'az')
    for j in range(8): y = g_ + (14.85 - g_) * j / 7; q.bar('paint', (a, va, y), (b, vb, y), 0.05, 0.05, FRAME, 'az')
    t.bar('paint', (a, va, h(va)), (b, vb, h(vb)), 0.14, 0.2, FRAME, '')
t.face('concrete', [(79.0, 10.2, 14.9), (79.45, 8.9, 15.2), (80.55, 7.35, 15.6), (80.65, 1.4, 17.1), (79.0, 1.4, 17.1)], SHEET, (0.1, 0.25, 1)); t.face('concrete', [(80.65, 1.4, 17.1), (80.65, -0.4, 16.7), (79.0, -0.4, 16.7), (79.0, 1.4, 17.1)], SHEET, (0, -0.3, 1))
# its back over the old house, and the old house: pink, two rows of windows, pale sheet roofs
grid((34.3, -0.35, 13.4), (16.1, 0, 0), (0, 0, 4.3), 9, 3, (0, -1, 0), 1); grid((50.4, -0.35, 11.4), (30.1, 0, 0), (0, 0, 5.3), 17, 3, (0, -1, 0), 1)
def old(a, b, top, foot, n, rows):
    F = t.front(a, b, top, foot, PINK, part='plaster', proud=0.0, yg=lambda s: foot + 0.6, foot=0.7); F.plinth(0.8, 0xb5a9a2, 0.06, 'concrete'); L = math.hypot(b[0] - a[0], b[1] - a[1])
    for i in range(n): x = L * (i + 0.5) / n; [F.win(x, 1.1, y, y + 1.65, (2, 3), frame=TRIM, sill=TRIM) for y in rows]
    F.gutter(0, L, top - 0.05, 0x9aa2aa); F.done(ends='lr')


old((79.0, -0.7), (45.3, -0.7), 10.7, 0.8, 12, (3.0, 7.2)); old((45.3, -0.5), (45.3, -5.7), 11.3, 1.2, 2, (3.3, 7.6)); old((45.3, -5.7), (27.5, -5.7), 11.3, 1.2, 7, (3.3, 7.6)); old((27.5, -5.7), (27.5, 0), 11.3, 1.6, 2, (3.6, 7.6))
sheet([(79.2, -1.1, 10.7), (45.2, -1.1, 10.7), (45.2, 0.3, 11.5), (79.2, 0.3, 11.5)], (0, -0.5, 1), GREY)
sheet([(35.2, -6.1, 11.2), (27.1, -6.1, 11.2), (27.1, -0.3, 14.0), (35.2, -0.3, 14.0)], (0, -0.45, 1), GREY); t.face('plaster', [(27.5, -5.7, 11.2), (27.5, 0, 11.2), (27.5, 0, 13.9)], PINK, (-1, 0, 0))
RU = 40.2                                                                        # (the part that comes forward has a roof of its own, hipped to the river)
for s, u in ((-1, 34.8), (1, 45.7)): sheet([(u, -6.1, 11.2), (u, 0, 11.2), (RU, 0, 14.5), (RU, -3.2, 14.5)], (s * 0.6, 0, 1), GREY)
t.face('concrete', [(34.8, -6.1, 11.2), (45.7, -6.1, 11.2), (RU, -3.2, 14.5)], GREY, (0, -0.7, 1))
for u, v, y in ((31.0, -1.6, 14.9), (44.0, -1.2, 14.6), (58.0, -0.2, 13.0)): t.box('brick', u - 0.4, u + 0.4, v - 0.3, v + 0.3, 10, y, 0xb0705c, 'b')
# ---------------------------------------------------------------- the way in: steps, a glazed double door in white, the banner's frame, flagpoles
g0 = gy(37, 13.5)
t.box('stone', 34.9, 39.6, 11.4, 13.4, g0 - 0.3, F1 + 0.2, 0xb9b2a8, 'b'); t.box('stone', 34.7, 39.8, 13.4, 13.8, g0 - 0.3, (g0 + F1 + 0.2) / 2, 0xb9b2a8, 'b')
for a, b in ((36.0, 36.1), (37.15, 37.25), (38.35, 38.45)): t.box('paint', a, b, 11.38, 11.55, F1 + 0.2, F1 + 2.7, 0xf4f5f4, 'b')
t.box('paint', 35.9, 38.55, 11.38, 11.6, F1 + 2.6, F1 + 2.8, 0xf4f5f4, ''); t.box('paint', 35.2, 39.3, 11.4, 12.7, F1 + 3.0, F1 + 3.12, 0xdfe5e8, '')
for x in (36.95, 37.45): q.bar('metal', (x, 11.62, F1 + 0.9), (x, 11.62, F1 + 1.8), 0.04, 0.04, 0x9aa0a6, '')
for u, c in ((34.0, (0xf3f0ea, 0xc85a58, 0xf3f0ea)), (41.0, (0x5b86b8, 0x35363c, 0xf3f2ee))):
    g = gy(u, 15.2); t.lathe('paint', u, 15.2, [(0.07, g - 0.2), (0.05, 14.2), (0.09, 14.25), (0.02, 14.4)], 0xeeeeec, 8)
    for i in range(3): t.face('paint', [(u + 0.08, 15.2, 13.9 - 0.45 * i), (u + 2.2, 15.35, 13.75 - 0.45 * i), (u + 2.2, 15.35, 13.3 - 0.45 * i), (u + 0.08, 15.2, 13.45 - 0.45 * i)], c[i], (0, 1, 0)); t.face('paint', [(u + 0.08, 15.19, 13.9 - 0.45 * i), (u + 2.2, 15.34, 13.75 - 0.45 * i), (u + 2.2, 15.34, 13.3 - 0.45 * i), (u + 0.08, 15.19, 13.45 - 0.45 * i)], c[i], (0, -1, 0))
# the palm of flowerpots on the lawn by the gate
def pots(P, r=0.12):
    n = max(2, round(sum(math.dist(a, b) for a, b in zip(P, P[1:])) / 0.24))
    for i in range(n):
        s = i / n * (len(P) - 1); j = int(s); e = s - j; a = [P[j][c] + (P[j + 1][c] - P[j][c]) * e for c in range(3)]; s2 = min((i + 0.95) / n * (len(P) - 1), len(P) - 1.001); j2 = int(s2); b = [P[j2][c] + (P[j2 + 1][c] - P[j2][c]) * (s2 - j2) for c in range(3)]
        q.tube('stone', [tuple(a), tuple(b)], r * (1.0 if i % 2 else 0.88), dim(0xc98a63, 0.94 + 0.06 * (i % 2)), 7)
cu, cv = 33.0, 26.0; g = gy(cu, cv)
for i in range(5): a = 6.283 * i / 5; pots([(cu + 0.2 * math.cos(a), cv + 0.2 * math.sin(a), g), (cu + 0.13 * math.cos(a), cv + 0.13 * math.sin(a), g + 1.9)], 0.11)
t.lathe('wood', cu, cv, [(0.24, g + 1.75), (0.27, g + 2.0), (0.24, g + 2.2)], 0x6d5545, 8)
for i, (h, r) in enumerate(((2.0, 0.5), (0.7, 1.5), (1.5, 1.1), (0.8, 1.6), (1.2, 1.3), (1.7, 0.8), (0.9, 1.4))): a = 6.283 * i / 7 + 0.3; pots([(cu, cv, g + 2.05), (cu + r * 0.5 * math.cos(a), cv + r * 0.5 * math.sin(a), g + 2.1 + h * 0.75), (cu + r * math.cos(a), cv + r * math.sin(a), g + 2.1 + h)], 0.13)

# ---------------------------------------------------------------- inside: earth, paths, palms, bananas and what stands under them
C = Kit(S.y0); T_ = S.turn(C, O, -14.6)


class ins:
    """What stands inside, each thing with its share of the light that comes in (lit: its colour as it is seen)."""
    face = staticmethod(lambda part, P, col, out, e=0.8: T_.face(part, P, dim(col, e * 1.2), out))
    box = staticmethod(lambda part, u0, u1, v0, v1, y0, y1, col, skip='b', e=0.8: T_.box(part, u0, u1, v0, v1, y0, y1, dim(col, e * 1.2), skip))
    tube = staticmethod(lambda part, P, r, col, n=6, e=0.8: T_.tube(part, P, r, dim(col, e * 1.2), n))


ins.face('lit lawn', [(U0, 0.1, BASE), (U1, 0.1, BASE), (U1, FOOTV - 0.3, BASE), (U0, FOOTV - 0.3, BASE)], 0x6d7a50, (0, 0, 1), 0.7); ins.face('lit pavers', [(U0, 11.8, BASE + 0.03), (U1, 11.8, BASE + 0.03), (U1, 13.4, BASE + 0.03), (U0, 13.4, BASE + 0.03)], 0xc9bba8, (0, 0, 1), 0.8)
ins.face('lit plaster', [(U0, 0.12, BASE), (U1, 0.12, BASE), (U1, 0.12, 12.6), (U0, 0.12, 12.6)], 0xd6cdbb, (0, 1, 0), 0.6)
for u0, u1, v1, y, yt in ((34.4, 50.4, 11.3, F1 + 0.2, 13.4), (50.4, 80.2, 9.9, F2 + 0.4, 11.4)):
    ins.face('lit pavers', [(u0, 0, y), (u1, 0, y), (u1, v1 - (2.6 if u1 > 80 else 0), y), (u0, v1, y)], 0xb9b0a0, (0, 0, 1), 0.75); ins.face('lit plaster', [(u0, 0.05, y), (u1, 0.05, y), (u1, 0.05, yt), (u0, 0.05, yt)], 0xd9cfae, (0, 1, 0), 0.7)
    for lv in (1, 2): ins.box('lit concrete', u0, u1, 0.05, 5.2, y + 3.4 * lv - 0.25, y + 3.4 * lv, 0xcfcac0, '', 0.6)


def frond(u, v, y, a, L, up, col, w=0.55):
    """One leaf of a palm: a bent blade, folded along its middle, seen from both sides."""
    P = [(u + math.cos(a) * L * e, v + math.sin(a) * L * e, y + up * L * (1.6 * e - 1.9 * e * e)) for e in (0, 0.35, 0.7, 1.0)]; W = (0.12, w, w * 0.8, 0.03); m = (-math.sin(a), math.cos(a))
    for (p, wa), (r, wb) in zip(zip(P, W), zip(P[1:], W[1:])):
        for s in (-1, 1):
            c = dim(col, 0.9 if s < 0 else 1.08); A = [p, r, (r[0] + m[0] * wb * s, r[1] + m[1] * wb * s, r[2] - wb * 0.45), (p[0] + m[0] * wa * s, p[1] + m[1] * wa * s, p[2] - wa * 0.45)]
            ins.face('lit lawn', A, c, (0, 0, 1), 0.85); ins.face('lit lawn', A, dim(c, 0.75), (0, 0, -1), 0.8)


def palm(u, v, y, h, L, n, col):
    P = [(u, v, y), (u + 0.25, v, y + h * 0.5), (u + 0.1, v + 0.1, y + h)]; ins.tube('lit wood', P, 0.2, STEM, 6, 0.7)
    for i in range(n): a = 6.283 * i / n + R.uniform(-0.2, 0.2); frond(u + 0.1, v + 0.1, y + h, a, L * R.uniform(0.85, 1.1), R.uniform(0.35, 1.0) if i % 2 else R.uniform(0.9, 1.5), col)


for u, v, h, L in ((4, 6, 11.5, 3.3), (10.5, 8, 9, 3.4), (17, 5, 13, 3.4), (23.5, 8.5, 9.5, 3.2), (30, 6, 12, 3.0), (13.8, 3.6, 7, 2.6), (27, 3.4, 7.5, 2.6)): palm(u, v, BASE, h, L, 15, dim(LEAF, R.uniform(0.75, 1.0)))
for i in range(15):                                                              # (what stands between them: broad leaved trees and bananas, half as high)
    u, v, h = U0 + 1.8 + 2.25 * i, R.uniform(2.0, 9.5), R.uniform(2.6, 6.5); ins.tube('lit wood', [(u, v, BASE), (u + 0.2, v, BASE + h)], 0.09, STEM, 5, 0.6)
    for j in range(12): e = R.uniform(0.35, 1.0); frond(u + 0.2 * e, v, BASE + h * e, 2.4 * j + i, R.uniform(1.0, 1.9), R.uniform(0.3, 1.3), dim((0x5b8748, 0x3f6d42, 0x779a52, 0x4d7a55)[(i + j) % 4], R.uniform(0.8, 1.1)), R.uniform(0.35, 0.6))
for i in range(26): u, v = U0 + 1.4 + 1.27 * i, R.choice((3.0, 7.5, 10.2, 10.8, 14.4)); y = BASE; L = R.uniform(0.9, 2.2) if v < 13 else 0.7; [frond(u, v, y + R.uniform(0, 1.2) * (v < 13), 6.283 * j / 6 + i, L, R.uniform(0.9, 2.0), (0x6f9a55, 0x4f7d4a, 0x86a45e)[i % 3], 0.35) for j in range(6)]
for i in range(16):
    u = 41 + 2.4 * i; v, y = (8.6, F1 + 0.2) if u < 50 else (7.6, F2 + 0.4)
    if u > 78: break
    for j in range(6): frond(u, v, y + 0.6, 6.283 * j / 6 + i, R.uniform(0.8, 1.5), R.uniform(0.9, 2.0), (0x6f9a55, 0x4f7d4a, 0x93ab62)[i % 3], 0.3)
    ins.box('lit wood', u - 0.35, u + 0.35, v - 0.35, v + 0.35, y, y + 0.55, 0xb08063, 'b', 0.7)

if __name__ == '__main__':
    S.house(152, 1330, 2392, hide=True, r=50)
    print('main', len(k.f), 'fine', len(f.f), 'inside', len(C.f), flush=True)
    k.shade(1.8, 18, 0.62, others=[f]); f.shade(0.6, 9, 0.55, others=[k]); C.shade(1.2, 10, 0.6)
    S.save(dict(main=k, fine=f, inside=C))
