"""What stands along the highway in Rõngu's middle (Martin, 23 Dec 2026, with 38 street pictures: "just a few streetview pics too from
rõngu. detaisl these parts, use of course blender as previously"): the grey timber guesthouse with its barn at Tartu mnt 1. Measured and
set down as tools/rongu/blender/centre.py's:

    /path/to/python-with-bpy tools/rongu/blender/highway.py [--file tartumnt] [--samples 48] [--only house]
"""
import math
import sys

from homes import *                                               # noqa: F401,F403
from homes import S, T, At, Face, Ground, unit                    # noqa: E402
from places import box4, halfround                                # noqa: E402,F401
from street import poly                                           # noqa: E402


def teeth(k, f, s0, s1, y, drop, col, n, d=0.0, to='wall', line=None, point=0.35, tone=0.07):
    """Boards hanging side by side under an edge, each cut to a blunt point: from y, or from line(s), down by drop."""
    w = (s1 - s0) / n; line = line or (lambda s: y)
    for i in range(n):
        a, b = s0 + w * i + 0.008, s0 + w * (i + 1) - 0.008; m = (a + b) / 2; c = shade(col, 1 - tone + 2 * tone * rnd(round(s0, 2), i)); lo = min(line(a), line(b)) - drop; q = w * point
        P = [(a, d, line(a)), (a, d, lo + q), (m - w * 0.18, d, lo), (m + w * 0.18, d, lo), (b, d, lo + q), (b, d, line(b))]
        for o in (1, -1): f.quad(k, to, P, shade(c, 1 if o > 0 else 0.8), (0, o, 0))


def curtains(k, f, h, deep=0.09, col=0xcac5ba, d=0.0):
    """Two light curtains drawn aside behind a window's panes."""
    a, b, y0, y1 = h; g = d - deep + 0.004; w = b - a
    for p, q, r in ((a + 0.05, a + w * 0.36, a + w * 0.2), (b - 0.05, b - w * 0.36, b - w * 0.2)): f.quad(k, 'wall', [(p, g, y0 + 0.06), (r, g, y0 + 0.06), (q, g, y1 - 0.06), (p, g, y1 - 0.06)], [shade(col, 0.86), col, col, shade(col, 0.9)])


# ================================================================== Tartu mnt 1: the timber guesthouse, its long roof of dark sheet metal, the porch with
# the toothed boards, the wing behind; the barn and the plank fence to its left. y 0 of the file at world 30.7.
M = Ground('tartumnt', (-8288.0, 14112.0), (-0.674, 0.738), 30.7)
GUEST = At(M, (-8293.9, 14106.6), (-0.674, 0.738), 30.67)
WING = At(M, GUEST.xz(9.4, -4.8), (0.738, 0.674), 30.67)                                                # (its ridge runs away from the road)
BARN = At(M, (-8289.3, 14101.2), (0.753, 0.658), 30.55)
LOG, LOGD, TRIM, FROST, SHEET = 0x9c9283, 0x7d746a, 0x8b7e6e, 0xd2cfc6, 0x7b7c84
LONG, DEEP, WTOP = 18.7, 9.55, 3.55
H = lambda r: WTOP - 0.905 * r if r > -4.75 else WTOP + 0.905 * (DEEP + r)


def guest(k):
    boards, front = lap(LOG, LOGD, 'gh', 0.15, 0.16), Face((0, 0), (LONG, 0)); left, right, back = Face((0, -DEEP), (0, 0)), Face((LONG, 0), (LONG, -DEEP)), Face((LONG, -DEEP), (0, -DEEP))
    at = lambda c, w=1.1, y0=0.9, y1=2.58: (c - w / 2, c + w / 2, y0, y1); W = [at(c) for c in (2.77, 5.73, 11.06, 14.11, 16.68)]; D = (8.86, 10.07, 0.1, 2.63)
    wall(k, front, 0, LONG, [(0.18, 3.5, boards)], [*W, D])
    for f in (front, left, right, back): f.block(k, 'stone', 0, f.len, 0, 0.05, -0.8, 0.18, 0x8a827c)
    for f in (left, right):
        lo = top(lambda s, f=f: H(-DEEP + s if f is left else -s) - 0.1, 4.75 if f is right else DEEP - 4.75); G = [at(2.6), at(6.9)]; U = [at(3.75, 0.75, 4.1, 5.3), at(5.75, 0.75, 4.1, 5.3)]
        wall(k, f, 0, DEEP, [(0.18, 3.5, boards), (3.5, 7.9, upright(LOG, LOGD, ('ghg', f is left), 0.17, 0.16))], [*G, *U], lo); f.block(k, 'wall', 0, DEEP, 0, 0.06, 3.44, 3.56, TRIM)
        for i, h in enumerate((*G, *U)): win(k, f, h, WHITE, TRIM, 0.13, 0.08, 2, (0.66,) if i < 2 else (), seed=('gs', f is left, i), sill=TRIM); curtains(k, f, h, 0.08)
        for i, h in enumerate(G): hood(k, f, h)
    B = [at(1.6), at(6.9), at(16.6), at(14.4)]
    wall(k, back, 0, LONG, [(0.18, 3.5, boards)], B)
    for i, h in enumerate(B): win(k, back, h, WHITE, TRIM, 0.13, 0.08, 2, (0.66,), seed=('gb', i), sill=TRIM)
    for i, h in enumerate(W):
        win(k, front, h, WHITE, TRIM, 0.15, 0.08, 2, (0.66,), seed=('gw', i), sill=TRIM); curtains(k, front, h, 0.08)
        if i != 2: hood(k, front, h)
    for f in (front, back):
        for s in (0, LONG): f.block(k, 'wood', s - 0.02 if s == 0 else s - 0.2, 0.2 if s == 0 else s + 0.02, 0, 0.035, 0.18, 3.5, TRIM)
    # the double door, its fields one over another, a light of four panes over it
    a, b, y0, y1 = D; door(k, front, D, 0x8f9c90, TRIM, 0.1, 0.06, 'gd', style='plain', leaves=2, light=0.24, frame=FROST, to='wall')
    for i in range(2):
        p, q = a + (b - a) * i / 2 + 0.09, a + (b - a) * (i + 1) / 2 - 0.09
        for u, v in ((0.12, 0.42), (0.52, 0.95), (1.05, 1.62), (1.72, 2.14)): front.block(k, 'wall', p, q, -0.045, -0.018, y0 + u, y0 + v, 0xa3ad9f, 0.03, flat=True); front.rect(k, 'wall', p + 0.09, q - 0.09, y0 + u + 0.08, y0 + v - 0.08, -0.014, 0x8a988c)
    # the roof: long sheets with standing seams, a flat run over the eaves
    gable(k, 0, LONG, -DEEP, 0, WTOP, WTOP, -4.75, WTOP + 0.905 * 4.8, 'folds', over=0.42, eave=0.62, thick=0.14, trim=SHEET, under=LOGD, verge=0.16, ridge=SHEET, seed='ghr', gutter=SHEET, col=SHEET, amt=0.35, tone=0.05)
    beam(k, 'wall', (-0.42, 0.24, H(0.24) + 0.02), (LONG + 0.42, 0.24, H(0.24) + 0.02), 0.05, 0.06, shade(SHEET, 0.92))
    chimney(k, 7.73, -4.55, 0.72, 0.5, 7.0, 9.02, 0xa8715c, 0x8d7a70); chimney(k, 14.2, -4.55, 0.62, 0.5, 7.0, 8.62, 0xb7a69b, 0x9b8e86)
    fan(k, 11.07, -2.2, 0.69)
    porch(k, front)
    # the low part behind, its glazed door
    P = [(9.4, -11.72, 3.0), (3.3, -11.72, 3.0), (3.3, -9.5, 3.62), (9.4, -9.5, 3.62)]; shed(k, P, 'folds', 0.1, SHEET, LOGD, 'ghl', SHEET, col=SHEET, amt=0.35, tone=0.05)
    f, g = Face((9.4, -11.32), (3.47, -11.32)), Face((3.47, -11.32), (3.47, -9.55)); L = [(0.6, 1.7, 0.9, 2.3), (4.6, 5.5, 0.9, 2.3)]; dd = (2.6, 3.55, 0.1, 2.2)
    wall(k, f, 0, f.len, [(0.0, 2.95, boards)], [*L, dd]); wall(k, g, 0, g.len, [(0.0, 3.05, boards)], []); door(k, f, dd, 0x7b9499, FROST, 0.1, 0.06, 'gdb', glass=(0.2, 0.8, 0.45, 0.9))
    for i, h in enumerate(L): win(k, f, h, WHITE, TRIM, 0.12, 0.08, 2, seed=('gl', i), sill=TRIM)
    steps(k, 9.4 - 3.9, 9.4 - 2.3, -11.32, 2, 0.13, 0.4, 0x9a938c, 0.1, out=-1)


def hood(k, f, h):
    """The shelf over a window, small teeth hanging from it."""
    a, b, _, y = h; f.block(k, 'wall', a - 0.17, b + 0.17, 0, 0.05, y + 0.13, y + 0.42, TRIM); f.block(k, 'wall', a - 0.23, b + 0.23, 0, 0.15, y + 0.42, y + 0.5, shade(TRIM, 1.08), 0.02); teeth(k, f, a - 0.17, b + 0.17, y + 0.42, 0.17, shade(TRIM, 1.16), 11, 0.075)


def fan(k, c, r, R):
    """The half-round window in the roof under its own little vault."""
    y0 = WTOP - 0.905 * r - 0.06; n = 14; at = lambda i, q: (c - q * math.cos(math.pi * i / n), y0 + q * math.sin(math.pi * i / n)); bk = lambda y: (WTOP - y) / 0.905 - 0.05
    poly(k, [(*((s, r - 0.03, y)),) for s, y in (at(i, R - 0.05) for i in range(n + 1))], 0x4b5163, (0, 1, 0), 'glass')
    for i in range(n):
        (a, u), (b, v), (e, p), (g, q) = at(i, R), at(i + 1, R), at(i, R - 0.1), at(i + 1, R - 0.1); o = (-math.cos(math.pi * (i + 0.5) / n), 0, math.sin(math.pi * (i + 0.5) / n))
        quad(k, 'wall', [(e, r + 0.02, p), (g, r + 0.02, q), (b, r + 0.02, v), (a, r + 0.02, u)], WHITE, (0, 1, 0)); quad(k, 'wall', [(e, r - 0.03, p), (g, r - 0.03, q), (g, r + 0.02, q), (e, r + 0.02, p)], WHITED, (-o[0], 0, -o[2]))
        (a, u), (b, v) = at(i, R + 0.05), at(i + 1, R + 0.05); quad(k, 'wall', [(a, r + 0.06, u), (b, r + 0.06, v), (b, min(bk(v), r - 0.02), v), (a, min(bk(u), r - 0.02), u)], shade(SHEET, 0.96), o); quad(k, 'wall', [(a, r + 0.06, u), (b, r + 0.06, v), (at(i + 1, R)[0], r + 0.05, at(i + 1, R)[1]), (at(i, R)[0], r + 0.05, at(i, R)[1])], shade(SHEET, 0.85), (0, 1, 0))
    for x in (-0.5, 0.5):                                                                              # (its two bars part from the middle of the sill)
        t = (c + x * (R - 0.06), y0 + 0.866 * (R - 0.06)); quad(k, 'wall', [(c - 0.03, r, y0), (c + 0.03, r, y0), (t[0] + 0.03, r, t[1]), (t[0] - 0.03, r, t[1])], WHITE, (0, 1, 0))
    k.box('wall', c - R - 0.03, c + R + 0.03, r - 0.05, r + 0.06, y0 - 0.02, y0 + 0.07, WHITE)


def porch(k, front):
    a, b, m, R, eave, peak = 7.8, 12.72, 10.26, 1.95, 2.92, 3.5; y = lambda s: peak - (peak - eave) * abs(s - m) / (m - a); back = lambda s: (WTOP - y(s)) / 0.905 - 0.05
    k.box('stone', 8.1, 12.42, 0, 1.78, -0.5, 0.08, 0x9d968e); k.box('stone', 8.6, 10.4, 1.78, 2.1, -0.5, -0.03, 0x938c85)
    for s0, s1, o in ((a, m, -1), (m, b, 1)):
        E, F = (s0, s1) if o > 0 else (s1, s0); C = [(s0, R, y(s0) + 0.05), (s1, R, y(s1) + 0.05), (s1, back(s1), y(s1) + 0.05), (s0, back(s0), y(s0) + 0.05)]; nrm = (o * (peak - eave), 0, abs(s1 - s0)); quad(k, 'wall', C, SHEET, nrm)
        quad(k, 'wall', [(p, r, h - 0.1) for p, r, h in C], shade(FROST, 0.72), (0, 0, -1))
        for i in range(1, 5): s = s0 + (s1 - s0) * i / 5; beam(k, 'trim', (s, R, y(s) + 0.05), (s, back(s), y(s) + 0.05), 0.02, 0.025, shade(SHEET, 0.9), ends=False)
    f = Face((a, R), (b, R)); teeth(k, f, 0.02, f.len - 0.02, 0, 0.4, FROST, 24, -0.05, line=lambda s: y(a + s) - 0.02)
    for s0, s1 in ((0, m - a), (m - a, b - a)): f.quad(k, 'wall', [(s0, 0.01, y(a + s0) - 0.1), (s1, 0.01, y(a + s1) - 0.1), (s1, 0.01, y(a + s1) + 0.06), (s0, 0.01, y(a + s0) + 0.06)], shade(SHEET, 0.94))
    for s, o in ((a, -1), (b, 1)):
        q = Face((s, 0), (s, R)) if o < 0 else Face((s, R), (s, 0)); q.block(k, 'wall', 0, R, -0.03, 0.0, eave - 0.1, eave + 0.06, shade(SHEET, 0.94)); teeth(k, q, 0.1, R - 0.06, eave - 0.08, 0.26, FROST, 9, -0.04)
    for s, r in ((8.34, 1.6), (10.51, 1.6), (12.17, 1.6), (8.34, 0.1), (12.17, 0.1)):
        w = 0.11; post(k, 'wall', s, r, 0.08, 3.0, 0.2, FROST); k.box('wall', s - w - 0.03, s + w + 0.03, r - w - 0.03, r + w + 0.03, 0.08, 0.92, shade(FROST, 0.95)); k.box('wall', s - w - 0.05, s + w + 0.05, r - w - 0.05, r + w + 0.05, 0.92, 0.98, FROST); k.box('wall', s - w - 0.05, s + w + 0.05, r - w - 0.05, r + w + 0.05, 2.5, 2.56, FROST)
        for u in (-0.05, 0, 0.05): k.box('trim', s + u - 0.008, s + u + 0.008, r + 0.1, r + 0.104, 1.05, 2.45, shade(FROST, 0.62))
    for p, q in (((10.62, 1.6), (12.05, 1.6)), ((12.17, 1.5), (12.17, 0.2)), ((8.34, 0.2), (8.34, 1.5))):
        beam(k, 'wall', (*p, 0.84), (*q, 0.84), 0.11, 0.07, FROST); beam(k, 'wall', (*p, 0.16), (*q, 0.16), 0.09, 0.07, FROST); n = 8
        for i in range(n):
            t = (i + 0.5) / n; turned(k, [(0.03, 0.23), (0.045, 0.3), (0.058, 0.42), (0.035, 0.58), (0.022, 0.66), (0.045, 0.72), (0.03, 0.84)], 7, FROST, p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, to='trim')
    k.box('trim', 10.45, 10.6, 1.71, 1.84, 2.02, 2.3, 0x2f2b2e); k.box('trim', 10.43, 10.62, 1.69, 1.86, 2.3, 2.34, 0x2f2b2e)


def wing(k):
    """Two storeys behind the house, its gable to the garden: s away from the road, r across it."""
    boards = lap(shade(LOG, 0.98), LOGD, 'ghw', 0.15, 0.16); L, w = 8.75, 3.95; h0 = 6.05; hr = lambda r: h0 + 0.92 * (r if r < 1.98 else w - r)
    side, gab, far = Face((0, w), (L, w)), Face((L, w), (L, 0)), Face((L, 0), (0, 0)); U = [(5.6, 6.7, 3.9, 5.1), (7.1, 8.1, 3.9, 5.1)]; V = [(6.2, 7.2, 1.0, 2.4)]
    wall(k, side, 3.0, L, [(0.1, 3.3, boards), (3.3, 6.0, boards)], [*U, *V]); wall(k, far, 0, L - 3.0, [(0.1, 3.3, boards), (3.3, 6.0, boards)], [(0.7, 2.2, 3.9, 5.1)])
    G = [(0.55, 1.6, 3.9, 5.1), (2.35, 3.4, 3.9, 5.1), (1.4, 2.5, 1.0, 2.4)]; wall(k, gab, 0, w, [(0.1, 3.3, boards), (3.3, 8.2, boards)], G, top(lambda s: hr(w - s) - 0.1, w - 1.98))
    for f, H_ in ((side, [*U, *V]), (far, [(0.7, 2.2, 3.9, 5.1)]), (gab, G)):
        for i, h in enumerate(H_): win(k, f, h, WHITE, TRIM, 0.12, 0.08, 3 if f is far else 2, (0.66,), seed=('gwi', f.len, i), sill=TRIM)
        f.block(k, 'wall', 3.0 if f is side else 0, f.len if f is not far else L - 3.0, 0, 0.05, 3.22, 3.36, TRIM); f.block(k, 'stone', 0, f.len, 0, 0.05, -0.8, 0.1, 0x8a827c)
    gable(k, 0, L, 0, w, h0, h0, 1.98, hr(1.979), 'folds', ov=(0.0, 0.42), eave=0.42, thick=0.12, trim=SHEET, under=LOGD, verge=0.15, ridge=SHEET, seed='ghwr', col=SHEET, ends=(False, True), amt=0.35, tone=0.05)


def barn(k):
    OLD, OLDD = 0x9a9083, 0x7a7269; L, D = 18.85, 7.08; e = 1.8; yr = e + 3.58; boards = upright(OLD, OLDD, 'bn', 0.17, 0.22); H_ = lambda r: e - r if r > -3.55 else e - 0.05 + (D + r) * 1.02
    yard, far, road, end = Face((0, 0), (L, 0)), Face((L, -D), (0, -D)), Face((0, -D), (0, 0)), Face((L, 0), (L, -D)); A = [(3.0, 5.4, 0.1, 1.62), (9.2, 10.2, 0.1, 1.6), (14.0, 15.0, 0.1, 1.6)]
    wall(k, yard, 0, L, [(0.05, 1.7, boards)], A); wall(k, far, 0, L, [(0.05, 1.65, boards)], [])
    for f, s in ((road, 1), (end, -1)): lo = top(lambda q, s=s: H_(-D + q if s > 0 else -q) - 0.08, D - 3.55 if s > 0 else 3.55); wall(k, f, 0, D, [(0.05, 1.8, boards), (1.8, 5.5, upright(shade(OLD, 0.95), OLDD, ('bg', s), 0.19, 0.22))], [], lo); f.block(k, 'wood', 0, D, 0, 0.04, 1.72, 1.86, OLDD)
    for f in (yard, far, road, end): f.block(k, 'stone', 0, f.len, 0, 0.06, -0.8, 0.1, 0x8d8580)
    door(k, yard, A[0], 0x75685a, OLDD, 0.1, 0.05, 'bd0', leaves=2); door(k, yard, A[1], 0x7a6b5c, OLDD, 0.1, 0.05, 'bd1'); door(k, yard, A[2], 0x6f6459, OLDD, 0.1, 0.05, 'bd2')
    gable(k, 0, L, -D, 0, e - 0.05, e, -3.55, yr, 'eternit', over=0.4, eave=0.5, thick=0.1, trim=OLDD, under=OLDD, verge=0.15, ridge=0x7d7875, seed='bnr', col=0x8b8280, old=0x6d6a5c, amt=1.0)


def planks(k):
    """The yard's fence from the barn to the house: a pair of lighter gates, a sheet of blue steel, old grey boards; the pole's stay."""
    g = lambda s, r: GUEST.ground(s, r)
    fence(k, [(-6.95, 0.35), (-4.1, 0.45)], g, 1.95, 0xa5937c, 'pales', 'pg', 1.42, 0x8b7c6a, gap=0.03); f = Face((-4.05, 0.3), (-2.85, 0.3)); y = g(-3.4, 0.3)
    for i in range(8): f.rect(k, 'wall', i * 0.15, i * 0.15 + 0.075, y, y + 2.15, 0.0, 0x8fa0b4); f.rect(k, 'wall', i * 0.15 + 0.075, i * 0.15 + 0.15, y, y + 2.15, 0.02, 0x9fb0c2)
    f.quad(k, 'wall', [(0, -0.02, y), (1.2, -0.02, y), (1.2, -0.02, y + 2.15), (0, -0.02, y + 2.15)], 0x7f90a4, (0, -1, 0))
    fence(k, [(-4.05, 0.5), (-0.1, 0.35)], g, 1.72, 0x8c8378, 'pales', 'po', 2.0, 0x71695f, gap=0.012)


def pole(k):
    """The wires' pole before the hedge, and the stay that leans on it."""
    WOOD = 0x9b8f7f; turned(k, [(0.15, -0.3), (0.14, 2.0), (0.105, 10.1)], 9, WOOD, 5.9, 1.8, to='wall'); tube(k, [(0.8, 2.0, -0.35), (5.75, 1.82, 8.35)], 0.105, shade(WOOD, 0.93), 8, 'wall'); k.box('trim', 5.74, 6.06, 1.7, 1.95, 8.95, 9.2, 0xe2e2e2)
    k.box('trim', 5.99, 6.12, 1.7, 1.9, 1.5, 2.15, 0xb7b4ae)
    for y, w in ((9.75, 0.32), (9.45, 0.3)): k.box('trim', 5.88, 5.92, 1.8 - w, 1.8 + w, y, y + 0.05, 0x6f6c6c)


TARTUMNT = [unit('house', GUEST, guest, (9.3, -4.7, 2.5), (-5, 25, -16, 6)), unit('wing', WING, wing, (6, 2, 4), (-4, 14, -5, 9), kinds=('house',)), unit('barn', BARN, barn, (9.4, -3.5, 1.5), (-4, 24, -12, 6)), unit('fence', GUEST, planks, (-3.5, 0.4, 1), (-9, 2, -3, 3)), unit('pole', GUEST, pole, (4, 1.8, 4), (-1, 8, -1, 4))]

FILES = {'tartumnt': TARTUMNT}

if __name__ == '__main__':
    want = sys.argv[sys.argv.index('--file') + 1] if '--file' in sys.argv else None
    for name, units in FILES.items():
        if want in (None, name): S.main(units, f'lm-{name}')
