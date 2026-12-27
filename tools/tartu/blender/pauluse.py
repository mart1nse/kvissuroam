"""St Paul's church in Tartu (Pauluse kirik, Riia 27; Eliel Saarinen, 1915 to 1917): red brick under clay tiles, the great tapering tower with its strip of windows
between two half-round oriels over a stepped granite portal, the wide nave with its two cross wings, the parish house that stands forward to the street on the left.
Its outline is the map's, its eaves, ridges and the tower's heights the Land Board's laser flight of 2024 (eaves 35 to 37, ridge 44.5, tower 54, cross 68.2 over a ground of
25.8); windows, portal and oriels were read off photographs from the street and from the air.

    /tmp/bv/bin/python tools/tartu/blender/pauluse.py
"""
import math

from tartu import Kit, M, Site, dim
import parts
from brickwork import brickwork

parts.hold(0.8)
O = (1083.5, 3791.0)
S = Site('pauluse', O, 25.7); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, O, -40, f); q = t.small()            # u along the street's front to the right, v out to Riia
B, BP, TILE, COPPER, STONE, GLASS, RED = 0xa75a45, 0xbb705a, 0xb8674a, 0x5f8373, 0x8b8580, 0x43515f, 0x7c3a30
FOOT = 24.6
W_ = brickwork(S, t, B, BP, FOOT, 37.0); wall = W_.wall


def slim(F, s, w, y0, y1, step=0.7, d=0.35, head=None, rise=0.0, ups=1, sill=True):
    """A tall narrow window of small panes in a red wooden frame."""
    o = F.cut(s, w, y0, y1, head, rise, d); F.glaze(o, d, GLASS, False, False); a, b = o['s0'], o['s1']; K = F.k; F.k = F.kf or K
    n = max(1, round((o['sp'] - y0) / step))
    for i in range(1, n): y = y0 + (o['sp'] - y0) * i / n; F.box('wood', a, b, -d, -d + 0.06, y - 0.025, y + 0.025, RED, 'lr')
    F.k = K
    for i in range(1, ups + 1): x = a + w * i / (ups + 1); F.box('wood', x - 0.03, x + 0.03, -d, -d + 0.09, y0, F.headat(o, x), RED, 'tb')
    if sill: F.quad('stone', [(a, 0.07, y0 - 0.02), (b, 0.07, y0 - 0.02), (b, -d, y0 + 0.12), (a, -d, y0 + 0.12)], 0xa39c95, (F.n[0], F.n[1], 1.2)); F.box('stone', a, b, 0, 0.07, y0 - 0.12, y0 - 0.02, 0xa39c95, 'tb')


def low(F, s, y0=26.75, y1=28.75, w=1.0):
    """One of the small round-headed windows of the ground floor, a fan of bricks over it."""
    o = F.cut(s, w, y0, y1, 'round', w / 2, 0.32); F.glaze(o, 0.32, GLASS, False, False); F.bars(o, 0.32, 0.24, 0x6a4a38, [(s, 0.05)], [(y0 + 0.7, 0.04), (y0 + 1.4, 0.04)], 0.07, 'wood'); F.casing(o, 0.2, BP, 0.03, 'brick')


def base(F): F.plinth(1.0, 0x8d807c, 0.1, 'rubble')


def under(F, y):
    """The bricks that step out under an eave, the gutter."""
    F.mould(0, F.L, y - 0.55, [(0, 0), (0.1, 0), (0.1, 0.16), (0.2, 0.16), (0.2, 0.34), (0.32, 0.36), (0.32, 0.55), (0, 0.58)], B, 'brick', ends=True); F.gutter(0, F.L, y + 0.04, 0x5a4b48, 0.44, 0.09)


def roof(P, out, col=TILE): t.face('pantiles', P, col, out)
def ridge(a, b): t.bar('pantiles', a, b, 0.34, 0.24, dim(TILE, 0.92), '')


# ---------------------------------------------------------------- the nave
E, R, UC = 37.0, 44.5, -11.2


def nave():
    # the front to the street, either side of the tower
    F = wall((-22.6, 9.6), (0, 9.6), E); base(F)
    for x in (1.5, 3.2, 4.9): low(F, x)
    for x in (17.6, 19.0, 20.4, 21.7): low(F, x, w=0.9)
    under(F, E); F.done(ends='')
    # the long wall to the right (north-east): five deep bays of glass between brick pillars
    F = wall((0, 9.6), (0, -9.8), E); base(F)
    for i in range(5):
        c = 2.6 + 3.6 * i; slim(F, c, 2.5, 28.0, 35.4, 0.72, 0.75, ups=3); F.box('brick', c + 1.42, c + 2.18, 0, 0.38, FOOT, 35.9, B, 'bt'); F.quad('pantiles', [(c + 1.42, 0.38, 35.9), (c + 2.18, 0.38, 35.9), (c + 2.18, 0, 36.4), (c + 1.42, 0, 36.4)], TILE, (F.n[0], F.n[1], 1.0))
    under(F, E); F.done(ends='')
    # the left one, short, in the corner behind the parish house
    F = wall((-22.8, -9.6), (-22.8, 2.7), E); base(F); [slim(F, x, 1.9, 29.0, 35.2, 0.75, 0.6, ups=2) for x in (2.2, 5.8, 9.4)]; under(F, E); F.done(ends='')
    # the back: the altar's wall, its tall blind bays
    F = wall((0.0, -31.5), (-22.8, -31.5), E - 0.6); base(F)
    for x in (2.0, 4.4, 18.4, 20.8): low(F, x)
    for x in (3.2, 6.4, 9.6, 13.2, 16.4, 19.6): slim(F, x, 1.0, 31.0, 35.0, 0.7, 0.35)
    under(F, E - 0.6); F.done(ends='')
    e, y = 0.62, E - 0.3; a, b = -22.8 - e, e; v0, v1 = -31.5 - e, 9.6 + e; r0, r1 = (UC, -24.0, R), (UC, 3.0, R)
    n = lambda s: (s * (R - y), 0, abs(b - UC))
    roof([(b, v1, y), (b, v0, y), r0, r1], n(1)); roof([(a, v0, y), (a, v1, y), r1, r0], n(-1)); roof([(a, v1, y), (b, v1, y), r1], (0, 1, 1)); roof([(b, v0, y), (a, v0, y), r0], (0, -1, 1))
    ridge(r0, r1); [ridge(p, r) for p, r in (((b, v1, y), r1), ((a, v1, y), r1), ((b, v0, y), r0), ((a, v0, y), r0))]
    for x0, x1, vv, n_ in ((a, b, v1, (0, 1, 0)), (b, a, v0, (0, -1, 0))): t.face('wood', [(x0, vv, y - 0.22), (x1, vv, y - 0.22), (x1, vv, y), (x0, vv, y)], 0x5d3a30, n_)
    for u, g in ((a, -1), (b, 1)): t.face('wood', [(u, v0, y - 0.22), (u, v1, y - 0.22), (u, v1, y), (u, v0, y)], 0x5d3a30, (g, 0, 0)); t.face('wood', [(u, v0, y - 0.2), (u, v1, y - 0.2), (u - g * e, v1, y - 0.2), (u - g * e, v0, y - 0.2)], 0x5d3a30, (0, 0, -1))
    # the chimney by the altar, two hatches in the tiles
    t.box('brick', -17.4, -16.2, -29.4, -28.2, 37.5, 45.6, B, 'b'); t.box('brick', -17.55, -16.05, -29.55, -28.05, 45.0, 45.4, BP, ''); t.box('concrete', -17.5, -16.1, -29.5, -28.1, 45.6, 45.75, 0x77706c, '')


def wing(g):
    """A cross wing: a low gable to the side over a row of eight tall slim windows, the small round ones under them."""
    u0, u1 = (0.0, 7.0) if g > 0 else (-22.8, -30.0); c, e = -20.6, 35.0; va, vb = -9.8, -31.4; h = (va - vb) / 2; pk = 39.0
    F = wall((u1, va), (u1, vb), [(0, e), (h * 0.62, e + 0.25), (h, pk - 0.7), (2 * h - h * 0.62, e + 0.25), (2 * h, e)]) if g > 0 else wall((u1, vb), (u1, va), [(0, e), (h * 0.62, e + 0.25), (h, pk - 0.7), (2 * h - h * 0.62, e + 0.25), (2 * h, e)])
    base(F); L = F.L
    for i in range(8): slim(F, L / 2 + (i - 3.5) * 1.25, 0.72, 30.4, 34.9, 0.62, 0.42, ups=1)
    for s in (2.1, 3.5, L - 3.5, L - 2.1): slim(F, s, 0.72, 31.0, 34.0, 0.62, 0.35)
    for i in range(7): low(F, 2.0 + (L - 4.0) * i / 6, w=0.95)
    F.box('brick', 0.4, L - 0.4, 0, 0.09, 29.7, 29.95, BP, ''); F.box('brick', L / 2 - 5.6, L / 2 + 5.6, 0, 0.09, 35.2, 35.4, BP, ''); F.done(ends='')
    for vv, s in ((va, 1), (vb, -1)):
        A, Z = ((u0, vv), (u1, vv)); F = wall(*((A, Z) if g * s > 0 else (Z, A)), e); base(F); low(F, 2.4); low(F, 4.9); slim(F, 2.4, 0.8, 30.8, 34.0, 0.65); slim(F, 4.9, 0.8, 30.8, 34.0, 0.65); under(F, e); F.done(ends='')
    # the roof: two sides from the low gable back into the nave's tiles
    x1 = u1 + g * 0.6; ov = 0.6; y = e - 0.25; back = UC + g * 3.0; m = 0.62
    vq = lambda vv, s: vv + s * ov
    for vv, s in ((va, 1), (vb, -1)):
        k1 = c + s * h * (1 - m)
        roof([(x1, vq(vv, s), y), (back, vq(vv, s), y), (back, k1, e + 0.75), (x1, k1, e + 0.75)], (0, s * 0.3, 1)); roof([(x1, k1, e + 0.75), (back, k1, e + 0.75), (back, c, pk), (x1, c, pk)], (0, s * 0.9, 1))
        t.face('wood', [(x1, vq(vv, s), y - 0.2), (u0, vq(vv, s), y - 0.2), (u0, vq(vv, s), y), (x1, vq(vv, s), y)], 0x5d3a30, (0, s, 0)); t.face('wood', [(x1, vq(vv, s), y - 0.18), (u0, vq(vv, s), y - 0.18), (u0, vv, y - 0.18), (x1, vv, y - 0.18)], 0x5d3a30, (0, 0, -1))
        for p, r in (((x1, vq(vv, s), y), (x1, k1, e + 0.75)), ((x1, k1, e + 0.75), (x1, c, pk))): t.bar('wood', p, r, 0.12, 0.34, 0x5d3a30, ''); t.face('wood', [(*p[:2], p[2] - 0.1), (*r[:2], r[2] - 0.1), (u1, r[1], r[2] - 0.1), (u1, p[1], p[2] - 0.1)], 0x5d3a30, (0, 0, -1))
    ridge((x1, c, pk), (back, c, pk))


# ---------------------------------------------------------------- the tower
TV, Y0, YT = 4.9, 36.0, 53.6                                                     # its middle back from the street, where it begins to lean, its shoulder
half = lambda y: 5.25 + (3.65 - 5.25) * max(0, (y - 27.0)) / (YT - 27.0)          # half its width at a height
REC, DEEP = 1.25, 0.75                                                           # the strip down each side's middle, how deep it lies


def tower():
    ys = [27.0, 30, 33, Y0, 39, 42, 45, 48, 51, YT]
    for i, deg in enumerate((0, 90, 180, 270)):                                  # (0 looks to the street)
        T = t.turn((UC, TV), deg); y_ = ys if i == 0 else [Y0, 39, 42, 45, 48, 51, YT]; qq = T.small()
        for a, b in zip(y_, y_[1:]):
            A, Z = half(a), half(b); street = i == 0
            rec = a >= 38.9
            for g in (-1, 1):
                i0 = REC if rec else 0.0; step = 0.45
                T.face('brick', [(g * i0, A, a), (g * (A - step), A, a), (g * (Z - step), Z, b), (g * i0, Z, b)], B, (0, 1, 0.06))
                T.face('brick', [(g * (A - step), A, a), (g * (A - step), A - step, a), (g * (Z - step), Z - step, b), (g * (Z - step), Z, b)], dim(B, 0.95), (g, 0, 0))
                if rec:                                                          # (the strip's cheek steps in twice, as the bricks do)
                    for j, (s0, d0, d1) in enumerate(((REC, 0.0, DEEP * 0.5), (REC - 0.24, DEEP * 0.5, DEEP))):
                        T.face('brick', [(g * s0, A - d0, a), (g * s0, A - d1, a), (g * s0, Z - d1, b), (g * s0, Z - d0, b)], dim(B, 0.92), (-g, 0, 0))
                        T.face('brick', [(g * s0, A - d1, a), (g * (s0 - 0.24), A - d1, a), (g * (s0 - 0.24), Z - d1, b), (g * s0, Z - d1, b)], dim(B, 1.03), (0, 1, 0))
        # the strip: windows one over another between dark red rails
        w = REC - 0.48 + 0.24; o = lambda y: half(y) - DEEP; lo, hi = 39.0, 51.4; n = 7
        T.face('brick', [(-w, o(hi), hi), (w, o(hi), hi), (w, o(YT), YT), (-w, o(YT), YT)], dim(B, 0.9), (0, 1, 0)); T.face('glass', [(-w, o(lo) - 0.1, lo), (w, o(lo) - 0.1, lo), (w, o(hi) - 0.1, hi), (-w, o(hi) - 0.1, hi)], GLASS, (0, 1, 0.06))
        for j in range(n + 1): y = lo + (hi - lo) * j / n; T.box('wood', -w, w, o(y) - 0.12, o(y) + 0.05, y - 0.13, y + 0.13, RED, 'lr')
        for x in (-w + 0.05, w - 0.05): T.bar('wood', (x, o(lo), lo), (x, o(hi), hi), 0.1, 0.12, RED, 'az')
        for x in (-w / 3, w / 3): qq.bar('wood', (x, o(lo) - 0.04, lo), (x, o(hi) - 0.04, hi), 0.045, 0.06, RED, 'az')
        for j in range(n):
            for e in (0.25, 0.5, 0.75): y = lo + (hi - lo) * (j + e) / n; qq.box('wood', -w, w, o(y) - 0.08, o(y) - 0.03, y - 0.022, y + 0.022, RED, 'lr')
        T.face('stone', [(-REC, half(39) - DEEP, 39), (REC, half(39) - DEEP, 39), (REC, half(39), 38.95), (-REC, half(39), 38.95)], STONE, (0, 0, 1))
        # the shoulders: the two corner piers end under slabs of dark sheet
        z = half(YT)
        for g in (-1, 1): a, b = sorted((g * (REC - 0.1), g * (z + 0.22))); T.box('concrete', a, b, 1.9, z + 0.22, YT, YT + 0.22, 0x3f4547, '')
        T.box('concrete', -REC, REC, 1.9, z - DEEP + 0.25, YT - 0.12, YT + 0.06, 0x3f4547, '')
        # the belfry, set back: a tall opening of louvres a side
        F = T.front((-2.75, 2.75), (2.75, 2.75), 57.0, YT, B, part='brick', proud=0.0, yg=lambda s: YT, foot=0.0); o_ = F.cut(2.75, 1.7, 54.0, 56.7, None, 0, 0.4)
        F.pane(o_, o_['s0'], o_['s1'], 54.0, 56.7, 0.4, 0x3a2420, 'wood')
        for j in range(6): x = 1.9 + 1.7 * (j + 0.5) / 6; F.box('wood', x - 0.06, x + 0.06, -0.4, -0.18, 54.0, 56.7, RED, 'tb')
        for x in (0.8, 4.7): F.box('brick', x - 0.5, x + 0.5, 0, 0.16, YT, 56.6, BP, 'b')
        F.done(ends='')
        # the copper: a skirt that leans in, then the pyramid
        for (r0, a), (r1, b), c_ in (((3.35, 56.75), (3.3, 57.0), 0.9), ((3.3, 57.0), (2.45, 61.4), 1.0), ((2.45, 61.4), (0.06, 66.6), 1.07)):
            T.face('concrete', [(-r0, r0, a), (r0, r0, a), (r1, r1, b), (-r1, r1, b)], dim(COPPER, c_), (0, 1, 0.3))
            if b - a > 1:
                for e in range(-3, 4): qq.bar('metal', (r0 * e / 3.5, r0 + 0.01, a), (r1 * e / 3.5, r1 + 0.01, b), 0.05, 0.06, dim(COPPER, 1.1), 'az')
        T.face('wood', [(-3.35, 3.35, 56.75), (3.35, 3.35, 56.75), (2.75, 2.75, 56.75), (-2.75, 2.75, 56.75)], 0x6a4038, (0, 0, -1))
    t.lathe('paint', UC, TV, [(0.05, 66.5), (0.16, 66.75), (0.05, 67.0)], 0xc7a75a, 6); t.cross(UC, TV, 66.9, 1.5, 0xc7a75a, 0)
    portal()
    for g in (-1, 1): oriel(UC + g * 5.65)


def portal():
    """The doorway: a round arch of granite in five steps, a studded double door of dark oak, the stone pulpit under the tower's window."""
    v = TV + half(27.0); F = t.front((UC - half(27), v), (UC + half(27), v), 27.0, FOOT, B, part='brick', proud=0.0, yg=lambda s: 25.6, foot=0.9); F.plinth(1.0, 0x8d807c, 0.1, 'rubble'); F.done(ends='lr')
    r, n = 1.45, 10; g0 = 25.55; sp = 28.6
    for i in range(5):                                                           # (rings of stone, each one farther in)
        ro, ri = r + 0.3 * (5 - i), r + 0.3 * (4 - i); o = v + 0.8 - 0.16 * i; c = dim(STONE, 1.0 - 0.05 * i); arc = lambda q_: [(-q_, g0)] + [(-q_ * math.cos(math.pi * j / n), sp + q_ * math.sin(math.pi * j / n)) for j in range(n + 1)] + [(q_, g0)]
        A, Z = arc(ro), arc(ri)
        for (a, b), (c0, d) in zip(zip(A, A[1:]), zip(Z, Z[1:])):
            t.face('stone', [(UC + a[0], o, a[1]), (UC + b[0], o, b[1]), (UC + d[0], o, d[1]), (UC + c0[0], o, c0[1])], c, (0, 1, 0)); m = ((c0[0] + d[0]) / 2, (c0[1] + d[1]) / 2 - sp)
            t.face('stone', [(UC + c0[0], o, c0[1]), (UC + d[0], o, d[1]), (UC + d[0], o - 0.3, d[1]), (UC + c0[0], o - 0.3, c0[1])], dim(c, 0.9), (-m[0], 0, -max(m[1], 0)))
            if i == 0: m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - sp); t.face('stone', [(UC + a[0], o, a[1]), (UC + b[0], o, b[1]), (UC + b[0], v - 0.3, b[1]), (UC + a[0], v - 0.3, a[1])], c, (m[0], 0, max(m[1], 0)))
    Z = [(-r * math.cos(math.pi * j / n), sp + r * math.sin(math.pi * j / n)) for j in range(n + 1)]
    d = v + 0.36
    for a, b in zip(Z, Z[1:]): t.face('stone', [(UC + a[0], d - 0.25, sp), (UC + b[0], d - 0.25, sp), (UC + b[0], d - 0.25, b[1]), (UC + a[0], d - 0.25, a[1])], 0xa89e92, (0, 1, 0))
    for g in (-1, 1):
        a, b = sorted((UC + g * 0.02, UC + g * r)); t.box('wood', a, b, d - 0.3, d - 0.22, g0, sp + 0.05, 0x3b2a26, 'b')
        for i in range(4):
            for j in range(9): x, y = a + (b - a) * (i + 0.5) / 4, g0 + 0.3 + (sp - g0 - 0.5) * j / 8; q.lathe('wood', x, d - 0.2, [(0.12, y - 0.12), (0.12, y + 0.12)], 0x4a352e, 4)
        t.box('concrete', UC + g * 3.4 - 0.75, UC + g * 3.4 + 0.75, v + 0.75, v + 1.35, 25.3, 26.15, 0xb0aba4, 'b'); 
        for j in range(5): q.lathe('lawn', UC + g * 3.4 - 0.55 + 0.27 * j, v + 1.05, [(0.12, 26.1), (0.24, 26.3), (0.2, 26.5), (0.02, 26.65)], (0x6f8a5a, 0x86985c)[j % 2], 6)
    t.box('lamp', UC - 0.13, UC + 0.13, d - 0.22, d - 0.05, sp + 0.65, sp + 0.9, 0xffe9c0, '')
    t.box('stone', UC - r - 1.6, UC + r + 1.6, v, v + 1.5, 25.2, 25.66, 0xa9a29a, 'b')
    # the pulpit: a balcony of stone on a round boss
    y = 38.9; v1 = TV + half(y); t.box('stone', UC - 1.55, UC + 1.55, v1 - 0.5, v1 + 0.3, y - 2.1, y - 0.1, STONE, ''); t.box('stone', UC - 1.65, UC + 1.65, v1 - 0.4, v1 + 0.4, y - 0.1, y + 0.08, dim(STONE, 1.08), '')
    for x in (-1.25, 1.25): t.box('stone', UC + x - 0.2, UC + x + 0.2, v1 + 0.3, v1 + 0.42, y - 2.0, y - 0.2, dim(STONE, 1.06), '')
    t.lathe('stone', UC, v1 + 0.25, [(0.05, y - 3.4), (0.42, y - 3.2), (0.68, y - 2.75), (0.72, y - 2.3), (0.84, y - 2.2), (0.84, y - 2.0), (0.76, y - 1.9), (0.76, y - 0.3), (0.86, y - 0.2), (0.86, y - 0.02), (0.02, y)], STONE, 12)


def oriel(uc):
    """A half-round tower of brick on stone corbels, four tall slim windows round it, a flat cap of sheet."""
    vc, n = 9.6, 7; r, y0, y1 = 2.15, 31.4, 40.4; c = (uc, vc); P = [(uc - r * math.cos(math.pi * i / n), vc + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    P = [(uc - r, vc - 2.2)] + P + [(uc + r, vc - 2.2)]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        F = t.front(a, b, y1, y0, B, part='brick', proud=0.0, yg=lambda s: y0, foot=0.0)
        if i in (2, 4, 6): slim(F, F.L / 2, 0.5, 33.0, 37.2, 0.5, 0.22, ups=1)
        F.done(ends='')
    t.lathe('stone', *c, [(0.4, 30.0), (1.2, 30.25), (1.35, 30.5), (1.7, 30.65), (1.85, 30.9), (2.2, 31.05), (2.32, 31.35), (2.32, 32.1), (2.17, 32.2)], STONE, 18, cap=False)
    t.lathe('concrete', *c, [(2.18, 40.2), (2.42, 40.35), (2.42, 40.55), (0.05, 40.95)], 0x3f4547, 18)
    t.box('brick', uc - r + 0.02, uc + r - 0.02, vc - 3.2, vc, y0 + 2, y1, B, 'bt'); t.box('concrete', uc - r - 0.1, uc + r + 0.1, vc - 3.3, vc, y1, y1 + 0.2, 0x3f4547, 'b')


# ---------------------------------------------------------------- the parish house
def parish():
    e, h = 36.0, 40.0; a, b, v0, v1 = -37.0, -22.5, 14.2, 23.65; low_ = lambda F, s: slim(F, s, 1.1, 27.0, 29.0, 0.7, 0.28, 'seg', 0.2); mid = lambda F, s: slim(F, s, 1.15, 30.0, 32.4, 0.8, 0.28); up = lambda F, s: slim(F, s, 1.0, 33.3, 35.0, 0.6, 0.28)
    # the street's wing: end to Riia, both sides
    F = wall((a, v1), (b, v1), e); base(F)
    for i in range(5): s = 1.7 + (F.L - 3.4) * i / 4; low_(F, s); mid(F, s); up(F, s)
    F.box('brick', 0.2, F.L - 0.2, 0, 0.08, 29.35, 29.6, BP, ''); under(F, e); F.done(ends='')
    F = wall((b, v1), (b, 9.6), e); base(F)
    for i in range(5):
        s = 1.8 + (F.L - 3.8) * i / 4
        if i == 3: F.door(s, 1.5, 25.75, 28.7, 'round', 0.7, 0x4a3029, 2, kind='plank', depth=0.35)
        else: low_(F, s)
        mid(F, s); up(F, s)
    F.box('brick', 0.2, F.L - 0.2, 0, 0.08, 29.35, 29.6, BP, ''); under(F, e); F.done(ends='')
    F = wall((-38.7, -0.7), (-38.7, 14.3), e + 1.0); base(F)
    for i in range(5): s = 1.7 + (F.L - 3.4) * i / 4; low_(F, s); mid(F, s); up(F, s)
    under(F, e + 1.0); F.done(ends='')
    F = wall((-38.7, 14.3), (a, 14.3), e + 1.0); F.done(ends=''); F = wall((a, 14.3), (a, v1), e); base(F)
    for s in (2.0, 4.8, 7.6): low_(F, s); mid(F, s); up(F, s)
    under(F, e); F.done(ends='')
    F = wall((-22.8, -0.7), (-38.7, -0.7), e + 1.0); base(F)
    for i in range(5): s = 1.9 + (F.L - 3.8) * i / 4; low_(F, s); mid(F, s); up(F, s)
    under(F, e + 1.0); F.done(ends='')
    # the roofs: one across, against the nave, one forward to the street, hipped, with two round-headed dormers over the end
    o, y = 0.55, e + 0.75; c = 6.6; r = 41.2; L, Z = (-38.7 - o, -15.0); g = [(L, -0.7 - o), (L, 14.3 + o)]
    H_ = -16.4                                                                  # (to the front it ends in a hip on the church's own roof, over the corner between the two)
    roof([(L, 14.3 + o, y), (-22.6, 14.3 + o, y), (H_, c, r), (L + 5.5, c, r)], (0, 0.6, 1)); roof([(-22.6, 14.3 + o, y), (-22.6, 10.1, 36.6), (H_, c, 40.4), (H_, c, r)], (1, 0.6, 0.8)); roof([(Z, -0.7 - o, y), (L, -0.7 - o, y), (L + 5.5, c, r), (Z, c, r)], (0, -0.6, 1)); roof([(L, -0.7 - o, y), (L, 14.3 + o, y), (L + 5.5, c, r)], (-1, 0, 1))
    ridge((L + 5.5, c, r), (H_, c, r)); [ridge((*p, y), (L + 5.5, c, r)) for p in g]
    y = e - 0.25; A, C, V = a - o, b + o, v1 + o; m = (A + C) / 2; top = 40.6; rv = V - 6.2
    roof([(A, V, y), (C, V, y), (m, rv, top)], (0, 1, 1)); roof([(C, V, y), (C, 8.0, y), (m, 8.0, top), (m, rv, top)], (0.7, 0, 1)); roof([(A, 8.0, y), (A, V, y), (m, rv, top), (m, 8.0, top)], (-0.7, 0, 1))
    ridge((m, 8.0, top), (m, rv, top)); ridge((A, V, y), (m, rv, top)); ridge((C, V, y), (m, rv, top))
    for (p0, p1, n_, i_) in (((A, V), (C, V), (0, 1), (0, -o)), ((C, V), (C, 9.6), (1, 0), (-o, 0)), ((A, 14.3), (A, V), (-1, 0), (o, 0)), ((L, -0.7 - o), (L, 14.3 + o), (-1, 0), (o, 0)), ((-22.8, -0.7 - o), (L, -0.7 - o), (0, -1), (0, o))):
        yy = y if p0[0] in (A, C) else e + 0.75; t.face('wood', [(*p0, yy - 0.2), (*p1, yy - 0.2), (*p1, yy), (*p0, yy)], 0x5d3a30, (*n_, 0)); t.face('wood', [(*p0, yy - 0.18), (*p1, yy - 0.18), (p1[0] + i_[0], p1[1] + i_[1], yy - 0.18), (p0[0] + i_[0], p0[1] + i_[1], yy - 0.18)], 0x5d3a30, (0, 0, -1))
    for at, deg in (((m - 2.9, v1 - 0.6), 0), ((m, v1 - 0.6), 0), ((m + 2.9, v1 - 0.6), 0), ((b - 0.6, 19.4), -90), ((b - 0.6, 15.6), -90)): dormer(at, deg, 36.55)
    t.box('brick', -30.6, -29.4, 9.2, 10.2, 39.5, 42.8, B, 'b'); t.box('brick', -30.75, -29.25, 9.05, 10.35, 42.3, 42.6, BP, '')


def dormer(at, deg, y):
    """A small half-round window in the tiles under its own arched hood."""
    T = t.turn(at, deg); r, n = 0.85, 6; A = [(-r * math.cos(math.pi * i / n), y + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for a, b in zip(A, A[1:]):
        T.face('glass', [(a[0], -0.05, y), (b[0], -0.05, y), (b[0], -0.05, b[1]), (a[0], -0.05, a[1])], GLASS, (0, 1, 0)); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - y); s = 1.18; O_ = lambda p: (p[0] * s, y + (p[1] - y) * s)
        c, d = O_(a), O_(b); T.face('concrete', [(c[0], 0.12, c[1]), (d[0], 0.12, d[1]), (d[0], -2.6, d[1]), (c[0], -2.6, c[1])], TILE, (m[0], 0, m[1])); T.face('wood', [(a[0], 0.12, a[1]), (b[0], 0.12, b[1]), (d[0], 0.12, d[1]), (c[0], 0.12, c[1])], 0xd8c4ae, (0, 1, 0)); T.face('wood', [(a[0], 0.12, a[1]), (b[0], 0.12, b[1]), (b[0], -0.06, b[1]), (a[0], -0.06, a[1])], 0xc4ac97, (-m[0], 0, -m[1]))
    T.box('wood', -r, r, -0.06, 0.1, y - 0.1, y, 0xd8c4ae, ''); T.box('wood', -0.03, 0.03, -0.05, 0.02, y, y + r, 0xd8c4ae, 'bt')


nave(); wing(1); wing(-1); tower(); parish()
if __name__ == '__main__':
    S.house(2456, 1067.4, 3796.0, hide=True, r=46)
    print('main', len(k.f), 'fine', len(f.f), 'faces', flush=True)
    k.shade(1.8, 20, 0.62, others=[f]); f.shade(0.7, 10, 0.55, others=[k])
    S.save(dict(main=k, fine=f))
