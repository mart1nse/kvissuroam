"""Tartu's railway station (Vaksali 6, 1877): the long timber house between its two pavilions, the plastered one in the middle with its clerestory roof, sawn valances, brackets
and brick stacks; the porch to the square, the canopy along the first platform, the glazed shelter on the island, three tracks, a diesel train, and the brick water tower beside them.
Places, heights and roofs are the Land Board's laser flight of 2024; boards, windows, brackets and colours were read off its slanted photographs and four street photographs.

    /tmp/bv/bin/python tools/tartu/blender/vaksal.py          # tools/tartu/tracks.py lays the ground level under its tracks, after every new bake of the city's squares
"""
import math
import random

from tartu import IRON, M, Kit, Leaf, Site, dim, mixed, steps
import parts

parts.hold(0.8)
O = (503.0, 3574.0); S = Site('vaksal', O, 28.0); k, f = Kit(S.y0), Kit(S.y0)
DEG = math.degrees(math.atan2(0.7409, 0.6716)); t = S.turn(k, (530.0, 3600.0), DEG, f); q = t.small()          # u along the tracks (towards Valga), v over them: + to the tracks, - to the square
P = lambda u, v: (t.P(u, v)[0] + O[0], t.P(u, v)[1] + O[1]); gy = lambda u, v: M.ground(*P(u, v)); W = lambda *p: [P(*a) for a in p]
OLIVE, OCHRE, CREAM, DARK, TIN, BRICK, PLAT, POST = 0xa89e7e, 0xd0ac6b, 0xf1ead6, 0x6a6462, 0xa7b2bd, 0xc3684c, 0xc4beb8, 0xe6dfc9
FOOT = 0xbdb4aa; WAY = 3.0; FL, FP = 29.9, 30.35                                                                     # the platforms' tops, the floor of the porch (WAY: how wide its four doors stand open: vaksalhall.py, its inside, has the same)
rnd = random.Random(6)


# ---------------------------------------------------------------- what its timber is made of
def tin(pts, out=(0, 0, 1), seams=0.62, under=True, col=TIN):
    """A plane of a roof (its first two points the eaves): sheet with standing seams up its slope, boards under it."""
    t.face('metal', pts, col, (out[0], out[1], 1))
    if under: t.face('plaster', [(u, v, y - 0.09) for u, v, y in pts], dim(CREAM, 0.9), (-out[0], -out[1], -1))
    if not seams: return
    a, b = pts[0], pts[1]; l = math.dist(a[:2], b[:2]); w = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); up = (-w[1], w[0])
    R = [((p[0] - a[0]) * w[0] + (p[1] - a[1]) * w[1], (p[0] - a[0]) * up[0] + (p[1] - a[1]) * up[1], p[2]) for p in pts]; n = max(1, round(l / seams))
    lo, hi = min(r[0] for r in R), max(r[0] for r in R); n = max(1, round((hi - lo) / seams))
    for i in range(1, n):
        s = lo + (hi - lo) * i / n; X = []
        for c, d in zip(R, R[1:] + R[:1]):
            if (c[0] - s) * (d[0] - s) < 0: e = (s - c[0]) / (d[0] - c[0]); X.append((c[1] + (d[1] - c[1]) * e, c[2] + (d[2] - c[2]) * e))
        if len(X) != 2 or abs(X[0][0] - X[1][0]) < 0.3: continue
        g = [(a[0] + w[0] * s + up[0] * r, a[1] + w[1] * s + up[1] * r, y + 0.02) for r, y in X]; q.bar('metal', g[0], g[1], 0.03, 0.045, dim(col, 0.88), 'b')


def lace(a, b, col=CREAM, h=0.2, w=0.3, ya=0.0):
    """A sawn valance under an eave from a to b (u, v, y): a board, and near the eye its scallops with a drilled hole over each."""
    l = math.dist(a, b); n = max(1, round(l / w)); g = lambda e, y: (a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e, a[2] + (b[2] - a[2]) * e + y); d = (b[1] - a[1], -(b[0] - a[0]))
    t.face('sheet', [g(0, -h), g(1, -h), g(1, 0.03), g(0, 0.03)], col, (*d, 0))
    for i in range(n):
        e0, e1 = i / n, (i + 1) / n; c = lambda x: e0 + (e1 - e0) * x
        q.face('sheet', [g(c(0.04), -h), g(c(0.96), -h), g(c(0.8), -h - 0.1), g(c(0.2), -h - 0.1)], col, (*d, 0))


def bracket(u, v, y, du, dv, w=0.62, h=0.95, col=CREAM):
    """A sawn bracket under an eave: from the wall at (u, v), its top at y, out along (du, dv): a curl, a drop and a bow between them."""
    n = (-dv, du); L = [(0, 0), (w, 0), (w, -0.13), (w * 0.72, -0.2), (w * 0.5, -h * 0.36), (w * 0.3, -h * 0.62), (0.16, -h * 0.76), (0.2, -h * 0.9), (0.08, -h), (0, -h)]
    for s in (-0.045, 0.045):
        pt = lambda p: (u + du * p[0] + n[0] * s, v + dv * p[0] + n[1] * s, y + p[1]); o = (n[0] * s, n[1] * s, 0)
        for a, b, c in ((0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 9), (5, 6, 9), (6, 7, 8), (6, 8, 9)): q.face('plaster', [pt(L[a]), pt(L[b]), pt(L[c])], col, o)
    for a, b in zip(L[1:-1], L[2:]):
        g = [(u + du * p[0] + n[0] * s, v + dv * p[0] + n[1] * s, y + p[1]) for p, s in ((a, -0.045), (b, -0.045), (b, 0.045), (a, 0.045))]; q.face('plaster', g, dim(col, 0.9), (du, dv, -0.4))
    q.lathe('plaster', u + du * w * 0.62, v + dv * w * 0.62, [(0.05, y - 0.34), (0.06, y - 0.3), (0.05, y - 0.2)], col, 6)


def frame_(F, s, w, y0, y1, c=0.17, head=True):
    """A window's painted boards: two uprights, a sill on two feet, and over it a sawn head with raised ends."""
    F.box('plaster', s - w / 2 - c, s - w / 2, 0, 0.05, y0 - 0.02, y1 + c, CREAM, ''); F.box('plaster', s + w / 2, s + w / 2 + c, 0, 0.05, y0 - 0.02, y1 + c, CREAM, ''); F.box('plaster', s - w / 2, s + w / 2, 0, 0.05, y1, y1 + c, CREAM, 'lr')
    F.box('plaster', s - w / 2 - c - 0.05, s + w / 2 + c + 0.05, 0, 0.11, y0 - 0.1, y0 - 0.02, CREAM, '')
    if head:
        m = w / 2 + c + 0.06; F.box('plaster', s - m, s + m, 0, 0.12, y1 + c, y1 + c + 0.09, CREAM, ''); K, F.k = F.k, F.kf or F.k
        for x in (-m + 0.09, m - 0.09): F.box('plaster', s + x - 0.08, s + x + 0.08, 0, 0.1, y1 + c + 0.09, y1 + c + 0.24, CREAM, 'b'); F.box('plaster', s + x - 0.05, s + x + 0.05, 0.05, 0.1, y1 - 0.12, y1 + c, CREAM, '')
        F.quad('plaster', [(s - 0.3, 0.09, y1 + c + 0.09), (s + 0.3, 0.09, y1 + c + 0.09), (s, 0.09, y1 + c + 0.27)], CREAM, F.dirs()[0]); F.k = K


def win(F, s, w, y0, y1, head=False, panes=(2, 3), c=0.17): F.win(s, w, y0, y1, panes=panes, frame=CREAM, fw=0.07, mull=0.09, trans=0.66, depth=0.12, sill=None, bar=0.03, tone=None); frame_(F, s, w, y0, y1, c, head)


def battens(F, s0, s1, y0, y1, every=0.24, col=0xcfc6ae):
    """The dark joints between upright boards, seen from near."""
    K, F.k = F.k, F.kf or F.k; n = max(1, round((s1 - s0) / every)); N = F.dirs()[0]
    for i in range(1, n): s = s0 + (s1 - s0) * i / n; F.quad('plaster', [(s - 0.014, 0.012, y0), (s + 0.014, 0.012, y0), (s + 0.014, 0.012, y1), (s - 0.014, 0.012, y1)], col, N)
    F.k = K


def timber(F, base, two=True, wall=37.62):
    """A wall of boards: a stone foot, a breast of upright cream boards under a dark ledge, clapboards, between the storeys a cream band over a dark string."""
    F.zone(0, base + 0.14, DARK if base == FL else FOOT, 'stone'); F.zone(base + 0.14, 30.98, CREAM, 'plaster'); battens(F, 0, F.L, base + 0.16, 30.96); F.box('plaster', -0.02, F.L + 0.02, 0, 0.09, 30.96, 31.05, DARK, '')
    F.box('plaster', 0, F.L, 0, 0.03, base + 0.14, base + 0.26, dim(CREAM, 0.92), 'b')
    if two:
        F.zone(34.6, 35.18, CREAM, 'plaster'); battens(F, 0, F.L, 34.62, 35.16); F.box('plaster', -0.02, F.L + 0.02, 0, 0.12, 34.46, 34.6, DARK, ''); F.box('plaster', -0.02, F.L + 0.02, 0, 0.1, 35.16, 35.26, DARK, '')
    F.box('plaster', 0, F.L, 0, 0.04, wall - 0.3, wall, CREAM, '')


def corner(x, y, a, b, rows, d=0.1):
    """The boards round an outer corner at (x, y) that looks towards a and b: rows of (from, to, colour, how far proud)."""
    for y0, y1, c, p_ in rows: t.box('plaster', *sorted((x - a * d, x + a * p_)), *sorted((y - b * d, y + b * p_)), y0, y1, c, 'tb')


def stack(u, v, y0, y1, w=0.42):
    """A chimney of red brick: a foot, a shaft, a head that steps out."""
    t.box('brick', u - w - 0.06, u + w + 0.06, v - w * 0.8 - 0.06, v + w * 0.8 + 0.06, y0 - 0.5, y0 + (y1 - y0) * 0.42, BRICK, 'b'); t.box('brick', u - w, u + w, v - w * 0.8, v + w * 0.8, y0 + (y1 - y0) * 0.42, y1 - 0.34, dim(BRICK, 1.04), 'b')
    t.box('concrete', u - w - 0.08, u + w + 0.08, v - w * 0.8 - 0.08, v + w * 0.8 + 0.08, y0 + (y1 - y0) * 0.42, y0 + (y1 - y0) * 0.42 + 0.05, 0xd8c6b8, '')
    for i, e in enumerate((0.05, 0.1, 0.14)): t.box('brick', u - w - e, u + w + e, v - w * 0.8 - e, v + w * 0.8 + e, y1 - 0.34 + i * 0.11, y1 - 0.23 + i * 0.11, dim(BRICK, 0.96), '')
    t.box('concrete', u - w - 0.05, u + w + 0.05, v - w * 0.8 - 0.05, v + w * 0.8 + 0.05, y1 - 0.01, y1 + 0.05, 0xa9a09a, 'b')


# ---------------------------------------------------------------- the two timber pavilions
def pavilion(sm, end, chims):
    """end: -1 its free end wall looks towards -u (Tallinn's side), 1 towards +u."""
    H, h = 5.4, 4.6; s0, s1, e0, e1 = sm - h, sm + h, sm - H, sm + H; v0, v1 = -18.4, -1.4; K = 0.33; YR = 39.5; ye = YR - K * H; b0, b1 = sm - 2.0, sm + 2.0; GB = 2.75; yg = YR - K * GB; hip = H - GB
    back, side = min(gy(sm, -19), 29.0) - 0.3, 29.4
    for (a, b), base in (((( s0, v1), (s1, v1)), FL), (((s1, v0), (s0, v0)), 29.75)):       # (to the tracks, to the square: a window each side of the bay)
        F = t.front(a, b, ye - 0.02, back if base < FL else FL - 0.3, OLIVE, part='boards'); timber(F, base)
        for s in (1.3, F.L - 1.3): win(F, s, 0.85, 31.2, 33.1, True); win(F, s, 0.85, 35.55, 37.0, True)
        F.done(ends='')
        y = 1 if base == FL else -1; va = (v1 if y == 1 else v0); vb = va + 0.4 * y                               # (its bay, up into the gable)
        G = t.front((b0, vb) if y == 1 else (b1, vb), (b1, vb) if y == 1 else (b0, vb), [(0, yg + K * 0.75 - 0.04), (2.0, YR - 0.06), (4.0, yg + K * 0.75 - 0.04)], back if base < FL else FL - 0.3, OLIVE, part='boards')
        timber(G, base, True, 37.3)
        for y0, y1 in ((31.2, 33.3), (35.4, 36.95)):
            for s in ((1.42, 2.58) if y == 1 else (1.0, 2.0, 3.0)): G.win(s, 0.86 if y == 1 else 0.78, y0, y1, panes=(1, 4) if y == -1 else (2, 3), frame=CREAM, fw=0.06, mull=0.07, trans=0.66, depth=0.12, sill=None, bar=0.03)
            a, b = (0.99, 3.01) if y == 1 else (0.61, 3.39); G.box('plaster', a - 0.16, a, 0, 0.05, y0 - 0.02, y1 + 0.85, CREAM, ''); G.box('plaster', b, b + 0.16, 0, 0.05, y0 - 0.02, y1 + 0.85, CREAM, ''); G.box('plaster', a, b, 0, 0.03, y1, y1 + 0.85, dim(CREAM, 0.97), 'lr')
            for m in ((2.0,) if y == 1 else (1.5, 2.5)): G.box('plaster', m - 0.13, m + 0.13, 0, 0.05, y0 - 0.02, y1, CREAM, '')
            G.box('plaster', a - 0.22, b + 0.22, 0, 0.12, y0 - 0.1, y0 - 0.02, CREAM, ''); G.box('plaster', a - 0.24, b + 0.24, 0, 0.14, y1 + 0.85, y1 + 0.95, CREAM, '')
            K_, G.k = G.k, G.kf or G.k; G.box('plaster', a + 0.1, b - 0.1, 0.03, 0.05, y1 + 0.13, y1 + 0.18, dim(CREAM, 0.9), ''); G.box('plaster', a + 0.1, b - 0.1, 0.03, 0.05, y1 + 0.66, y1 + 0.71, dim(CREAM, 0.9), ''); G.k = K_
        G.zone(38.0, 40.0, CREAM, 'plaster'); battens(G, 0.2, 3.8, 38.05, 38.9); G.done(ends='lr')
        for x in (b0, b1): corner(x, vb, 0.2, y, ((FL if y == 1 else 28.2, 30.96, CREAM, 0.215), (31.05, 34.46, CREAM, 0.215), (34.6, 35.16, CREAM, 0.215), (35.26, 38.3, CREAM, 0.215)), 0.42)
        # (the open truss before the gable: a tie, a king post, two struts, brackets that carry it)
        vt = vb + y * 1.15; q_ = lambda a, b, w=0.13: t.bar('plaster', a, b, w, w, CREAM)
        q_((sm - 2.2, vt, 38.42), (sm + 2.2, vt, 38.42), 0.15); q_((sm, vt, 38.1), (sm, vt, YR - 0.16), 0.15); [q_((sm + x * 0.08, vt, 38.5), (sm + x * 1.05, vt, 38.95), 0.1) for x in (-1, 1)]
        for x in (-1, 1):
            t.bar('plaster', (sm + x * 1.9, vb + y * 0.15, 38.42), (sm + x * 1.9, vt + y * 0.1, 38.42), 0.13, 0.13, CREAM); t.bar('plaster', (sm + x * 1.9, vb + y * 0.18, 37.5), (sm + x * 1.9, vt - y * 0.1, 38.36), 0.11, 0.11, CREAM); bracket(sm + x * 1.9, vb + y * 0.18, 38.36, 0, y, 0.7, 1.05)
            bracket(sm + x * (h + 0.0), va + y * 0.18, ye - 0.05, 0, y, 0.55, 0.8); bracket(sm + x * (h - 1.9), va + y * 0.18, ye - 0.05, 0, y, 0.55, 0.8)
    ce = s0 if end == -1 else s1; cw = s1 if end == -1 else s0                                # (its free end; the other end stands over the wing's roof)
    F = t.front((ce, v0) if end == -1 else (ce, v1), (ce, v1) if end == -1 else (ce, v0), ye - 0.02, 28.2, OLIVE, part='boards'); timber(F, 30.0); loc = lambda v: (v - v0) if end == -1 else (v1 - v)
    for v in ((-13.6, -11.4, -9.2, -7.0) if end == -1 else (-14.8, -4.6)): win(F, loc(v), 0.95, 31.2, 32.8); win(F, loc(v), 0.95, 35.45, 36.95)
    if end == -1:
        F.door(loc(-13.6) + 0.1, 1.15, 28.5, 30.55, col=0xd6cfba, leaves=2, frame=CREAM, depth=0.08); q.box('metal', ce - 0.3, ce - 0.16, -11.7, -10.5, 30.5, 30.95, 0xb5b7ba, '')
        q.lathe('milk', ce - 0.33, -12.6, [(0.0, 31.38), (0.12, 31.44), (0.15, 31.55), (0.1, 31.68), (0.0, 31.72)], 0xf6f0e2, 8); q.box('paint', ce - 0.23, ce - 0.19, -14.9, -14.55, 32.25, 32.7, 0xf4efe6, '')
    else:
        # (a glazed balcony over a doorway: posts, a cream parapet, three windows behind it, a roof of its own)
        for v in (-11.2, -8.6): win(F, loc(v), 0.95, 31.2, 32.8)
        F.door(loc(-9.9), 1.0, 30.05, 32.6, col=0x8b7a5e, leaves=1, light=0.25, frame=CREAM, depth=0.12, case=0.12, cc=CREAM)
        for v in (-11.4, -9.9, -8.4): win(F, loc(v), 0.9, 35.6, 36.9)
        c0, c1, o1 = -12.3, -7.5, ce + 1.75; t.box('plaster', ce, o1, c0, c1, 34.5, 34.72, CREAM, ''); tin([(o1 + 0.45, c0 - 0.4, 36.92), (o1 + 0.45, c1 + 0.4, 36.92), (ce, c1 + 0.4, 37.52), (ce, c0 - 0.4, 37.52)][::1], (0.3, 0)); lace((o1 + 0.45, c0 - 0.4, 36.9), (o1 + 0.45, c1 + 0.4, 36.9)); lace((ce + 0.2, c0 - 0.4, 37.4), (o1 + 0.45, c0 - 0.4, 36.9)); lace((o1 + 0.45, c1 + 0.4, 36.9), (ce + 0.2, c1 + 0.4, 37.4))
        for v in (c0 + 0.1, (c0 + c1) / 2, c1 - 0.1): t.box('plaster', o1 - 0.16, o1, v - 0.08, v + 0.08, 34.7, 36.85, CREAM, 'tb'); bracket(ce + 0.18, v, 34.5, 1, 0, 1.2, 1.3); q.bar('plaster', (o1 - 0.08, v - 0.5 if v > c0 + 0.2 else v, 36.8), (o1 - 0.08, v, 36.35), 0.07, 0.07, CREAM)
        for a, b in (((o1 - 0.08, c0), (o1 - 0.08, c1)), ((ce + 0.2, c0 + 0.08), (o1, c0 + 0.08)), ((ce + 0.2, c1 - 0.08), (o1, c1 - 0.08))):
            t.bar('plaster', (*a, 35.62), (*b, 35.62), 0.12, 0.09, CREAM); t.bar('plaster', (*a, 34.84), (*b, 34.84), 0.08, 0.08, CREAM); l = math.dist(a, b); n = round(l / 0.13)
            for i in range(1, n): e = i / n; c = (a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e); q.bar('plaster', (*c, 34.86), (*c, 35.6), 0.05, 0.05, CREAM, 'tb')
        t.box('concrete', ce, ce + 1.5, -10.7, -9.1, 28.2, 30.0, 0xbdb5ae); t.box('concrete', ce + 1.5, ce + 1.9, -10.7, -9.1, 28.2, 29.7, 0xbdb5ae); t.box('concrete', ce + 1.9, ce + 2.3, -10.7, -9.1, 28.2, 29.4, 0xbdb5ae)
    F.done(ends='')
    F = t.front((cw, v1) if end == -1 else (cw, v0), (cw, v0) if end == -1 else (cw, v1), ye - 0.02, 34.2, OLIVE, part='boards'); G = t.front((cw, -15.4), (cw, v0), 34.2, 28.2, OLIVE, part='boards') if end == -1 else t.front((cw, v0), (cw, -15.4), 34.2, 28.2, OLIVE, part='boards'); timber(G, 29.75, False, 34.2); G.done(ends=''); F.zone(34, 35.18, CREAM, 'plaster'); F.box('plaster', 0, F.L, 0, 0.1, 35.16, 35.26, DARK, ''); F.box('plaster', 0, F.L, 0, 0.04, 37.32, 37.62, CREAM, ''); F.done(ends='')
    for x, y in ((s0, v0), (s1, v0), (s0, v1), (s1, v1)):                                       # (its corners' boards)
        a, b = (1 if x == s1 else -1), (1 if y == v1 else -1); lo = FL if b == 1 else 28.3
        corner(x, y, a, b, ((lo, 30.96, CREAM if b == 1 else dim(CREAM, 0.94), 0.2), (31.05, 34.46, dim(OLIVE, 0.97), 0.215), (34.6, 35.16, CREAM, 0.2), (35.26, 37.6, dim(OLIVE, 0.97), 0.215)))
    # (the roof: two slopes, hipped at its four corners, the middle of it running on over the bays)
    w0, w1, g0, g1 = -19.2, -0.6, -20.05, 0.55
    for x in (-1, 1):
        a = [(sm + x * H, w0, ye), (sm + x * H, w1, ye), (sm + x * GB, w1 - hip, yg), (sm + x * GB, w0 + hip, yg)]; tin(a if x == 1 else [a[1], a[0], a[3], a[2]], (x * 0.33, 0)); a = [(sm + x * GB, g0, yg), (sm + x * GB, g1, yg), (sm, g1, YR), (sm, g0, YR)]; tin(a if x == 1 else [a[1], a[0], a[3], a[2]], (x * 0.33, 0))
        for w_, y, g in ((w1, 1, g1), (w0, -1, g0)):
            a = [(sm + x * H, w_, ye), (sm + x * GB, w_, ye), (sm + x * GB, w_ - y * hip, yg)]; tin(a if x * y > 0 else [a[1], a[0], a[2]], (0, y * 0.33)); lace((sm + x * H, w_, ye), (sm + x * (GB - 0.05), w_, ye)); lace((sm + x * GB, w_ - y * hip, yg), (sm + x * GB, g, yg)); lace((sm + x * GB, g, yg), (sm, g, YR))
            t.face('boards', [(sm + x * (GB - 0.35), w_ - y * hip, ye), (sm + x * (GB - 0.35), w_ - y * 0.4, ye), (sm + x * (GB - 0.35), w_ - y * 0.4, yg), (sm + x * (GB - 0.35), w_ - y * hip, yg)], OLIVE, (x, 0, 0))
            q.lathe('plaster', sm + x * GB, g, [(0.02, yg - 0.62), (0.07, yg - 0.5), (0.03, yg - 0.36), (0.08, yg - 0.2)], CREAM, 6)
        lace((sm + x * H, w0, ye), (sm + x * H, w1, ye))
    t.tube('metal', [(sm, g0, YR + 0.02), (sm, g1, YR + 0.02)], 0.07, dim(TIN, 0.92), 5)
    for u, v, top in chims: stack(u, v, YR - K * abs(u - sm), top)


# ---------------------------------------------------------------- the wings between them
def way(F, s, y0, y1, c=0.16):
    """An open way in, wider than the door that is there in life (1.9 and 1.3 m), or no car would pass: its case, a leaf folded back at each side."""
    F.cut(s, WAY, y0, y1, depth=0.3, reveal=CREAM, floor=False); a, b = s - WAY / 2, s + WAY / 2; F.box('plaster', a - c, a, 0, 0.06, y0, y1 + c, CREAM, 'b'); F.box('plaster', b, b + c, 0, 0.06, y0, y1 + c, CREAM, 'b'); F.box('plaster', a, b, 0, 0.06, y1, y1 + c, CREAM, 'lr')


def wing(a, b, chims, dorm, open_):
    L = b - a; y0 = min(gy((a + b) / 2, -16), 29.1) - 0.3
    F = t.front((b, -15.6), (a, -15.6), 34.75, y0, OLIVE, part='boards'); timber(F, 29.75, False, 34.75); n = 9; p_ = L / n
    for i in range(n): F.win(p_ * (i + 0.5), 1.12, 31.2, 33.75, panes=(2, 4), frame=CREAM, fw=0.07, mull=0.08, trans=0.7, depth=0.12, sill=None, bar=0.03)
    for i in range(n + 1): F.box('plaster', max(0, p_ * i - 0.13), min(L, p_ * i + 0.13), 0, 0.07, 31.05, 34.2, CREAM, 'b')
    F.box('plaster', 0, L, 0, 0.09, 33.92, 34.45, CREAM, ''); F.done(ends='')
    F = t.front((a, -1.4), (b, -1.4), 34.45, FL - 0.3, OLIVE, part='boards'); timber(F, FL, False, 34.45); n = 6; p_ = L / n
    for i in range(n):
        if i == open_: way(F, p_ * (i + 0.5), FL - 0.02, 33.1)
        elif i in (2, 4): F.door(p_ * (i + 0.5), 1.3, FL + 0.05, 33.1, col=0x8d7b5f if i == 2 else 0xb9ae93, leaves=2, light=0.24, frame=CREAM, depth=0.14, case=0.16, cc=CREAM, kind='glass' if i == 2 else 'panel')
        else: win(F, p_ * (i + 0.5), 1.15, 31.2, 33.15, True, (2, 3), 0.2)
    F.done(ends='')
    tin([(b, -16.25, 34.85), (a, -16.25, 34.85), (a, -8.4, 37.3), (b, -8.4, 37.3)], (0, -0.3)); tin([(a, -0.85, 34.45), (b, -0.85, 34.45), (b, -8.4, 37.3), (a, -8.4, 37.3)], (0, 0.3)); lace((b, -16.25, 34.84), (a, -16.25, 34.84)); t.tube('metal', [(a, -8.4, 37.32), (b, -8.4, 37.32)], 0.07, dim(TIN, 0.92), 5)
    for u, v, top in chims: stack(u, v, 37.3 - 0.33 * abs(v + 8.4), top)
    for u in dorm:                                                                             # (half-round vents in the roof)
        for v, y in ((-12.6, -1), (-4.4, 1)):
            r, yb = 0.42, 37.3 - 0.33 * abs(v + 8.4); A = [(math.cos(math.pi * i / 6) * r, math.sin(math.pi * i / 6) * r * 1.1) for i in range(7)]
            for c, d in zip(A, A[1:]): t.face('metal', [(u + c[0], v + y * 0.35, yb + c[1]), (u + d[0], v + y * 0.35, yb + d[1]), (u + d[0], v - y * 1.35, yb + 0.42), (u + c[0], v - y * 1.35, yb + 0.42)], dim(TIN, 1.05), (c[0] + d[0], 0, c[1] + d[1] + 0.1))
            t.face('plaster', [(u + c[0], v + y * 0.33, yb + c[1]) for c in A] , CREAM, (0, y, 0)); q.face('plaster', [(u + c[0] * 0.66, v + y * 0.345, yb + 0.05 + c[1] * 0.66) for c in A], 0x4a4a50, (0, y, 0))


# ---------------------------------------------------------------- the plastered pavilion in the middle
def centre():
    s0, s1, v0, v1, sm = -9.6, -0.6, -16.1, -1.3, -5.0
    def plaster(F, y0, bay=False):
        """Ochre plaster drawn in courses, a dark string, white panels under the eaves."""
        F.zone(0, y0 + 1.0, dim(OCHRE, 0.72), 'stone'); F.box('stone', 0, F.L, 0, 0.12, 35.38, 35.62, DARK, ''); F.box('plaster', 0, F.L, 0, 0.09, 37.95, 38.12, DARK, ''); F.zone(38.12, 40.2, CREAM); K, F.k = F.k, F.kf or F.k; N = F.dirs()[0]
        ys = [y0 + 1.0 + 0.44 * i for i in range(20)]
        for y in [y for y in ys if y < 35.2 or 35.8 < y < 37.8]:
            x = 0.0
            for a, b in sorted((o['s0'] - 0.02, o['s1'] + 0.02) for o in F.o if o['y0'] < y < o['y1']) + [(F.L, F.L)]:
                if a - x > 0.05: F.quad('plaster', [(x, 0.012, y - 0.02), (a, 0.012, y - 0.02), (a, 0.012, y + 0.02), (x, 0.012, y + 0.02)], dim(OCHRE, 0.76), N)
                x = b
        n = max(1, round(F.L / 1.35))
        if not bay:
            for i in range(n): a, b = F.L * i / n + 0.14, F.L * (i + 1) / n - 0.14; F.box('plaster', a, b, 0, 0.035, 38.36, 38.42, dim(CREAM, 0.86), ''); F.box('plaster', a, b, 0, 0.035, 39.12, 39.18, dim(CREAM, 0.86), ''); F.box('plaster', a, a + 0.06, 0, 0.035, 38.42, 39.12, dim(CREAM, 0.86), 'tb'); F.box('plaster', b - 0.06, b, 0, 0.035, 38.42, 39.12, dim(CREAM, 0.86), 'tb')
        F.k = K
    for y in (1, -1):
        va = v1 if y == 1 else v0; vb = va + 0.4 * y; base = FL if y == 1 else FP; lo = FL - 0.3 if y == 1 else 28.4
        F = t.front((s0, va) if y == 1 else (s1, va), (s1, va) if y == 1 else (s0, va), 39.58, lo, OCHRE)
        for s in (1.62, F.L - 1.62): F.win(s, 1.15, 31.1, 33.2, panes=(2, 3), frame=CREAM, fw=0.07, mull=0.09, trans=0.66, depth=0.16, sill=CREAM); F.win(s, 1.0, 35.98, 37.72, panes=(2, 3), frame=CREAM, fw=0.07, mull=0.09, trans=0.66, depth=0.16, sill=CREAM)
        F.cut(abs((s0 if y == 1 else s1) - sm), WAY, base - 0.02, 33.1, depth=0.3, reveal=CREAM, floor=False); plaster(F, base)
        for s in (0.34, F.L - 0.34): F.box('plaster', s - 0.34, s + 0.34, 0, 0.09, base, 35.38, OCHRE, 'b'); F.box('plaster', s - 0.34, s + 0.34, 0, 0.09, 35.62, 37.95, OCHRE, 'b')
        F.done(ends='')
        for s in (0.1, 1.25, 2.5, F.L - 2.5, F.L - 1.25, F.L - 0.1): bracket(s0 + s, va + y * 0.18, 39.55, 0, y, 0.6, 1.0)
        G = t.front((sm - 2, vb) if y == 1 else (sm + 2, vb), (sm + 2, vb) if y == 1 else (sm - 2, vb), [(0, 39.55), (2, 40.35), (4, 39.55)], lo, OCHRE)
        way(G, 2.0, base - 0.02, 33.1, 0.1); G.win(2.0, 1.15, 35.98, 37.72, panes=(2, 3), frame=CREAM, fw=0.07, mull=0.09, trans=0.66, depth=0.16, sill=CREAM); plaster(G, base, True)
        for s in (0.36, 3.64): e = 0.2 if s < 1 else 3.8; G.box('plaster', e - 0.2, e + 0.2, 0, 0.1, base, 35.38, OCHRE, 'b'); G.box('plaster', s - 0.36, s + 0.36, 0, 0.1, 35.62, 37.95, OCHRE, 'b')
        G.box('plaster', 1.3, 2.7, 0, 0.05, 37.84, 38.62, CREAM, ''); K, G.k = G.k, G.kf or G.k; c = [G.P(2.0 + 0.27 * math.cos(math.pi * i / 6), 0.07, 38.24 + 0.27 * math.sin(math.pi * i / 6)) for i in range(13)]; G.k.tube('plaster', c, 0.035, CREAM, 4); G.box('plaster', 1.4, 2.6, 0, 0.05, 38.8, 39.35, CREAM, ''); G.k = K; G.done(ends='lr')
        # (its own small gable over the bay, on two brackets)
        w = 2.35
        for x in (-1, 1): a = [(sm + x * w, vb + y * 0.95, 39.62), (sm + x * w, vb - y * 1.4, 39.62), (sm, vb - y * 1.4, 40.5), (sm, vb + y * 0.95, 40.5)]; tin(a if x * y < 0 else [a[1], a[0], a[3], a[2]], (x * 0.35, 0)); lace((sm + x * w, vb + y * 0.95, 39.6), (sm, vb + y * 0.95, 40.48)); bracket(sm + x * 1.7, vb + y * 0.18, 39.62, 0, y, 0.72, 1.2)
        t.bar('plaster', (sm - 1.75, vb + y * 0.8, 39.72), (sm + 1.75, vb + y * 0.8, 39.72), 0.1, 0.1, CREAM); t.bar('plaster', (sm, vb + y * 0.8, 39.5), (sm, vb + y * 0.8, 40.4), 0.1, 0.1, CREAM)
        # (the great gable over all of it: cream boards behind an open truss)
        vg = va + y * 0.2; t.face('plaster', [(sm - 2.35, vg, 39.7), (sm + 2.35, vg, 39.7), (sm + 2.35, vg, 40.98), (sm, vg, 41.7), (sm - 2.35, vg, 40.98)], CREAM, (0, y, 0)); vt = va + y * 1.35
        t.bar('plaster', (sm - 2.5, vt, 41.0), (sm + 2.5, vt, 41.0), 0.16, 0.16, CREAM); t.bar('plaster', (sm, vt, 40.72), (sm, vt, 41.68), 0.16, 0.16, CREAM); [t.bar('plaster', (sm + x * 0.1, vt, 41.08), (sm + x * 1.2, vt, 41.38), 0.1, 0.1, CREAM) for x in (-1, 1)]
        for x in (-1, 1): t.bar('plaster', (sm + x * 2.25, vg, 41.0), (sm + x * 2.25, vt + y * 0.12, 41.0), 0.14, 0.14, CREAM); bracket(sm + x * 2.25, vg, 40.95, 0, y, 0.95, 1.2); bracket(sm + x * 2.35, vg - y * 0.4, 40.92, x, 0, 0.5, 0.95); q.bar('plaster', (sm + x * 2.0, vg + y * 0.03, 39.9), (sm + x * 2.0, vg + y * 0.03, 40.85), 0.09, 0.05, dim(CREAM, 0.86)); q.bar('plaster', (sm + x * 2.0, vg + y * 0.03, 40.85), (sm, vg + y * 0.03, 41.42), 0.09, 0.05, dim(CREAM, 0.86))
    for x, s in ((-1, s0), (1, s1)):                                                             # (its long sides stand over the wings' roofs)
        F = t.front((s, v0) if x == -1 else (s, v1), (s, v1) if x == -1 else (s, v0), 39.58, 34.0, OCHRE); plaster(F, 29.9)
        for a in (0.4, F.L / 2, F.L - 0.4): F.box('plaster', a - 0.34, a + 0.34, 0, 0.09, 35.62, 37.95, OCHRE, 'b')
        F.done(ends=''); [bracket(s + x * 0.18, v0 + a, 39.55, x, 0, 0.6, 0.9) for a in (0.2, 2.5, 4.9, 7.4, 9.9, 12.3, 14.6)]
        for w, y in ((v0, -1), (v1, 1)):
            for y0, y1, c, p_ in ((28.4 if y == -1 else FL, 35.38, OCHRE, 0.265), (35.38, 35.62, DARK, 0.3), (35.62, 37.95, OCHRE, 0.265), (37.95, 38.12, DARK, 0.27), (38.12, 39.56, CREAM, 0.18)): t.box('plaster', *sorted((s - x * 0.1, s + x * p_)), *sorted((w - y * 0.1, w + y * p_)), y0, y1, c, 'tb')
        r0, r1 = -16.95, -0.45; e = sm + x * 5.4; m = sm + x * 2.3; hp = 1.55
        a = [(e, r0, 39.6), (e, r1, 39.6), (m, r1 - 3.1, 40.2), (m, r0 + 3.1, 40.2)]; tin(a if x == 1 else [a[1], a[0], a[3], a[2]], (x * 0.2, 0)); lace((e, r0, 39.6), (e, r1, 39.6))
        for w, y in ((r1, 1), (r0, -1)): a = [(e, w, 39.6), (m, w, 39.6), (m, w - y * 3.1, 40.2)]; tin(a if x * y > 0 else [a[1], a[0], a[2]], (0, y * 0.2)); lace((e, w, 39.6), (sm + x * 2.3, w, 39.6))
        t.face('boards', [(m, r0 + 0.65, 39.6), (m, r1 - 0.65, 39.6), (m, r1 - 0.65, 40.9), (m, r0 + 0.65, 40.9)], dim(OLIVE, 0.9), (x, 0, 0)); g0, g1 = -17.75, 0.45
        a = [(sm + x * 3.0, g0, 40.88), (sm + x * 3.0, g1, 40.88), (sm, g1, 41.85), (sm, g0, 41.85)]; tin(a if x == 1 else [a[1], a[0], a[3], a[2]], (x * 0.33, 0)); lace((sm + x * 3.0, g0, 40.86), (sm + x * 3.0, g1, 40.86))
        for g in (g0, g1): lace((sm + x * 3.0, g, 40.86), (sm, g, 41.83)); q.lathe('plaster', sm + x * 3.0, g, [(0.02, 40.2), (0.08, 40.34), (0.03, 40.5), (0.08, 40.68)], CREAM, 6)
        for i in range(8): v = -15.6 + i * 1.95; q.box('plaster', *sorted((m, sm + x * 2.85)), v - 0.06, v + 0.06, 40.66, 40.8, CREAM, 't')
    t.tube('metal', [(sm, -17.75, 41.87), (sm, 0.45, 41.87)], 0.07, dim(TIN, 0.92), 5)


pavilion(-29.1, -1, ((-31.0, -4.5, 40.9), (-25.6, -4.7, 40.6), (-31.4, -14.2, 40.7), (-27.6, -14.6, 41.1)))
pavilion(18.9, 1, ((16.5, -4.8, 40.9), (20.4, -4.8, 41.0), (16.5, -14.5, 40.8), (20.6, -14.5, 41.0)))
wing(-24.5, -9.6, ((-16.7, -5.8, 38.4), (-11.4, -6.4, 38.5), (-16.7, -11.0, 38.4)), (-20.0, -14.2), 2); wing(-0.6, 14.3, ((6.6, -6.0, 38.4), (1.1, -10.6, 38.6), (6.6, -10.8, 38.4)), (4.3, 10.2), 2)
centre()


# ---------------------------------------------------------------- the porch to the square
def porch():
    u0, u1, v0, v1 = -10.2, 0.2, -21.0, -16.2; G, G2 = 0xc49a8e, 0xb98f84; k_ = k
    for i in range(4): t.box('granite', u0 + (u1 - u0) * i / 4, u0 + (u1 - u0) * (i + 1) / 4, v0, v1, 28.4, FP, dim(0xc4a79c, 0.98 + 0.02 * (i % 2)), 'b' + ('l' if i else '') + ('r' if i < 3 else ''))
    S.slab(W((u0, v0), (u1, v0), (u1, v1 - 0.25), (u0, v1 - 0.25)), FP)          # (up to the open door: from there on the floor is the hall's)
    g = min(gy(-5, -25.9), gy(-9, -25.9), gy(0, -25.9)); steps(S, k, *W((u1 - 0.9, v0), (u0 + 0.9, v0)), 4.9, g, FP, G, 0.16, 'granite'); sg = [gy(u0 - 2.4, -19), gy(u1 + 2.4, -19)]
    steps(S, k, *W((u0, v0 + 0.9), (u0, v1 - 0.9)), 2.2, sg[0], FP, G2, 0.16, 'granite'); steps(S, k, *W((u1, v1 - 0.9), (u1, v0 + 0.9)), 2.2, sg[1], FP, G2, 0.16, 'granite')
    for u, a in ((u0, -1), (u1, 1)):
        t.box('granite', *sorted((u + a * 0.75, u - a * 0.9)), v0 - 0.75, v0 + 0.9, 28.4, FP - 0.28, 0xcdb2a7); t.box('granite', *sorted((u + a * 0.8, u - a * 0.9)), v0 - 0.8, v0 + 0.9, FP - 0.28, FP + 0.04, 0xd8c4ba, ''); t.box('granite', *sorted((u, u + a * 2.3)), v1 - 0.9, v1 - 0.5, 28.4, FP, 0xcdb2a7)
        c = P(u + a * 1.15, v1 - 0.7); S.solid(*c, DEG, 1.15, 0.25, FP + 0.5)
    y = 33.95
    for u in (u0 + 0.35, u0 + 3.35, u1 - 3.35, u1 - 0.35):
        for v in (v0 + 0.35, v1 - 0.25):
            t.box('plaster', u - 0.13, u + 0.13, v - 0.13, v + 0.13, FP, y, POST, 'tb'); t.box('plaster', u - 0.2, u + 0.2, v - 0.2, v + 0.2, FP, FP + 0.22, POST, 'b'); q.box('plaster', u - 0.18, u + 0.18, v - 0.18, v + 0.18, y - 0.62, y - 0.5, POST, '')
            for x in (-1, 1):
                if u0 + 0.2 < u + x * 0.75 < u1 - 0.2: t.bar('plaster', (u, v, y - 0.8), (u + x * 0.75, v, y - 0.05), 0.11, 0.11, POST)
            if v < v0 + 1: S.post(*P(u, v), 0.2, y)
    for v in (v0 + 0.35, v1 - 0.25): t.bar('plaster', (u0 + 0.1, v, y + 0.08), (u1 - 0.1, v, y + 0.08), 0.2, 0.24, POST)
    for u in (u0 + 0.35, u1 - 0.35): t.bar('plaster', (u, v0 + 0.2, y + 0.08), (u, v1, y + 0.08), 0.2, 0.24, POST)
    E0, E1, F0, F1 = u0 - 0.55, u1 + 0.55, v0 - 0.65, v1 + 0.1; ye, yr = 34.25, 35.15; r0, r1 = (u0 + 2.6, v0 + 2.6), (u1 - 2.6, v0 + 2.6)
    tin([(E1, F0, ye), (E0, F0, ye), (*r0, yr), (*r1, yr)], (0, -0.3)); tin([(E0, F0, ye), (E0, F1, ye), (r0[0], F1, yr), (*r0, yr)], (-0.3, 0)); tin([(E1, F1, ye), (E1, F0, ye), (*r1, yr), (r1[0], F1, yr)], (0.3, 0)); tin([(r1[0], F1, yr), (r0[0], F1, yr), (*r0, yr), (*r1, yr)], (0, 0), 0)
    t.face('plaster', [(E0, F0, ye - 0.06), (E1, F0, ye - 0.06), (E1, F1, ye - 0.06), (E0, F1, ye - 0.06)], dim(CREAM, 0.95), (0, 0, -1)); lace((E1, F0, ye), (E0, F0, ye)); lace((E0, F0, ye), (E0, F1, ye)); lace((E1, F1, ye), (E1, F0, ye))
    for u in (-7.4, -2.6): q.tube('metal', [(u, -18.6, 34.2), (u, -18.6, 33.75)], 0.02, IRON, 4); q.lathe('lamp', u, -18.6, [(0.0, 33.42), (0.13, 33.46), (0.17, 33.6), (0.1, 33.74), (0.0, 33.76)], 0xffe9bd, 8)


# ---------------------------------------------------------------- the first platform, its canopy
A0, A1 = -152.0, 84.0; EDGE = 3.6                                                       # (how far the platform goes; its edge)


def platform1():
    n = 30; l = (A1 - A0) / n
    for i in range(n):
        a, b = A0 + l * i, A0 + l * (i + 1); c = dim(PLAT, 0.965 + 0.05 * ((i * 7) % 5) / 5)
        t.face('concrete', [(a, -1.2, FL), (b, -1.2, FL), (b, EDGE - 0.42, FL), (a, EDGE - 0.42, FL)], c, (0, 0, 1)); t.face('concrete', [(a, EDGE - 0.42, FL), (b, EDGE - 0.42, FL), (b, EDGE + 0.05, FL), (a, EDGE + 0.05, FL)], 0xf2efe8, (0, 0, 1))
        t.face('concrete', [(a, EDGE + 0.05, FL - 0.24), (b, EDGE + 0.05, FL - 0.24), (b, EDGE + 0.05, FL), (a, EDGE + 0.05, FL)], 0xe3ded6, (0, 1, 0)); t.face('concrete', [(a, EDGE - 0.02, FL - 0.24), (b, EDGE - 0.02, FL - 0.24), (b, EDGE + 0.05, FL - 0.24), (a, EDGE + 0.05, FL - 0.24)], 0x9b948d, (0, 0, -1))
        old = -46 < a < 40; t.face('rubble' if old else 'concrete', [(a, EDGE - 0.02, 28.8), (b, EDGE - 0.02, 28.8), (b, EDGE - 0.02, FL - 0.24), (a, EDGE - 0.02, FL - 0.24)], 0xb9a596 if old else dim(PLAT, 0.95), (0, 1, 0))
        q.face('concrete', [(b - 0.02, -1.2, FL + 0.004), (b + 0.02, -1.2, FL + 0.004), (b + 0.02, EDGE - 0.42, FL + 0.004), (b - 0.02, EDGE - 0.42, FL + 0.004)], dim(PLAT, 0.7), (0, 0, 1))
    m = 40; l = (A1 - A0) / m
    for i in range(m): a, b = A0 + l * i, A0 + l * (i + 1); q.face('paint', [(a, 2.72, FL + 0.006), (b, 2.72, FL + 0.006), (b, 2.86, FL + 0.006), (a, 2.86, FL + 0.006)], dim(0xe9c25a, 0.94 + 0.1 * rnd.random()), (0, 0, 1))
    S.slab(W((A0, -1.2), (A1, -1.2), (A1, EDGE + 0.05), (A0, EDGE + 0.05)), FL)
    for a, x in ((A0, -1), (A1, 1)):                                                      # (a ramp down to the ballast at each end)
        e = a + x * 7.0; g = 29.12; p = [(a, -1.2, FL), (a, EDGE + 0.05, FL), (e, EDGE + 0.05, g), (e, -1.2, g)]; t.face('concrete', p, dim(PLAT, 0.96), (0, 0, 1)); t.face('concrete', [(a, EDGE + 0.05, 28.8), (e, EDGE + 0.05, 28.8), (e, EDGE + 0.05, g), (a, EDGE + 0.05, FL)], dim(PLAT, 0.92), (0, 1, 0)); t.face('concrete', [(a, -1.2, 28.6), (e, -1.2, 28.6), (e, -1.2, g), (a, -1.2, FL)], dim(PLAT, 0.92), (0, -1, 0))
        S.slab(W((a - x * 1.4, -1.2), (a - x * 1.4, EDGE + 0.05), (e + x * 0.5, EDGE + 0.05), (e + x * 0.5, -1.2)), [(*P(a, -1.2), FL), (*P(a, EDGE), FL), (*P(e, -1.2), g)], FL)
    S.wall(*W((A0, EDGE - 0.12), (A1, EDGE - 0.12)), top=FL + 0.2)          # (0.2 m over the platform's top: with less a car on the rails is only held softly)
    # (a steel rail along the car park, bars between its posts)
    for a, b in ((-104.0, -49.0),):
        n = round((b - a) / 2.2); v = -1.05
        for h, w in ((1.05, 0.06), (0.9, 0.04), (0.14, 0.04)): t.bar('metal', (a, v, FL + h), (b, v, FL + h), w, w, 0xa8a89f)
        for i in range(n + 1): u = a + (b - a) * i / n; t.box('metal', u - 0.03, u + 0.03, v - 0.03, v + 0.03, FL - 0.3, FL + 1.05, 0xa8a89f, 'tb')
        n = round((b - a) / 0.14); [q.box('metal', u - 0.009, u + 0.009, v - 0.009, v + 0.009, FL + 0.14, FL + 0.9, 0xa8a89f, 'tblr' if i % 2 else 'tb') for i in range(1, n) for u in (a + (b - a) * i / n,)]
        S.wall(*W((a, v), (b, v)), top=FL + 1.05, both=True)
    t.face('concrete', [(A0, -1.2, 28.5), (A1, -1.2, 28.5), (A1, -1.2, FL), (A0, -1.2, FL)], dim(PLAT, 0.9), (0, -1, 0))


def canopy():
    a, b, y0, y1, v0, v1 = -34.6, 24.3, 34.42, 33.52, -0.95, 3.42; n = 8; yv = lambda v: y0 + (y1 - y0) * (v - v0) / (v1 - v0)
    for i in range(n): c, d = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; tin([(d, v1, y1), (c, v1, y1), (c, v0, y0), (d, v0, y0)][::1], (0, 0.2), 0, False); t.face('boards', [(c, v0, y0 - 0.1), (d, v0, y0 - 0.1), (d, v1, y1 - 0.1), (c, v1, y1 - 0.1)], dim(CREAM, 0.93), (0, 0.2, -1), lit=True)
    ends = ((-40.7, a), (b, 30.5))
    for c, d in ends:                                                                      # (past the house it stands by itself, a roof with two slopes)
        for y, v in ((1, 3.42), (-1, -3.6)):
            p = [(c, v, 33.5), (d, v, 33.5), (d, -0.05, 34.36), (c, -0.05, 34.36)]; tin(p if y == -1 else [p[1], p[0], p[3], p[2]], (0, y * 0.25), 0.62, False); t.face('boards', [(u, w, h - 0.1) for u, w, h in p], dim(CREAM, 0.93), (0, y * 0.25, -1), lit=True)
        e = c if c < a else d; x = -1 if c < a else 1
        for y, v in ((1, 3.42), (-1, -3.6)): t.bar('plaster', (e, v, 33.45), (e, -0.05, 34.31), 0.1, 0.22, POST)
        for v in (2.4, -2.75):
            u = e - x * 0.35; t.bar('plaster', (u, v, 32.4), (u, v * 0.42, 33.92), 0.14, 0.14, POST)
        t.box('plaster', *sorted((e - x * 0.28, e - x * 0.42)), -3.1, 2.75, 33.02, 33.2, POST, ''); yb = 32.62
        t.box('paint', *sorted((e - x * 0.3, e - x * 0.35)), -0.75, -0.25, yb, yb + 0.45, 0x7a5444, ''); [q.bar('metal', (e - x * 0.33, v, yb + 0.45), (e - x * 0.33, v, 33.03), 0.025, 0.025, IRON) for v in (-0.68, -0.32)]
        for s in (-1, 1): c_ = e - x * 0.325 + s * 0.032; q.box('paint', c_ - 0.004, c_ + 0.004, -0.53, -0.47, yb + 0.07, yb + 0.38, 0xf4efe6, ''); q.bar('paint', (c_, -0.5, yb + 0.37), (c_, -0.5 - s * x * 0.09, yb + 0.29), 0.008, 0.05, 0xf4efe6)
    t.bar('metal', (-40.7, 3.46, 33.5), (30.5, 3.46, 33.5), 0.1, 0.12, dim(TIN, 0.9)); t.bar('plaster', (-40.7, 3.38, 33.38), (30.5, 3.38, 33.38), 0.05, 0.16, POST); t.bar('plaster', (-40.5, 2.4, 33.5), (30.3, 2.4, 33.5), 0.16, 0.22, POST)
    n = 17; row = [-40.35 + (30.15 + 40.35) * i / (n - 1) for i in range(n)]
    for u in [x for u in row for x in ((u - 1.95, u + 1.95) if min(abs(u + 5.0), abs(u + 18.3)) < 0.3 else (u,))]:        # (a pair of posts where one would stand before an open door)
        out = u < a or u > b
        def post(v, wall):
            t.box('plaster', u - 0.12, u + 0.12, v - 0.12, v + 0.12, FL if wall else min(FL, gy(u, v) - 0.3), 33.42, POST, 'tb'); q.box('plaster', u - 0.15, u + 0.15, v - 0.15, v + 0.15, FL, FL + 0.7, POST, 'b'); q.box('plaster', u - 0.17, u + 0.17, v - 0.17, v + 0.17, 32.5, 32.62, POST, ''); S.post(*P(u, v), 0.2, 33.3)
            for x in (-1, 1):
                if -40.6 < u + x * 0.95 < 30.4: t.bar('plaster', (u, v, 32.42), (u + x * 0.95, v, 33.4), 0.12, 0.12, POST)
        post(2.4, True)
        if out: post(-2.75, False); t.bar('plaster', (u, -2.75, 33.46), (u, -2.7, 33.5), 0.3, 0.2, POST)
        else:
            t.box('plaster', u - 0.07, u + 0.07, -1.2, 2.95, 33.0, 33.2, POST, ''); t.bar('plaster', (u, 2.3, 32.3), (u, 1.3, 33.02), 0.11, 0.11, POST); q.box('plaster', u - 0.075, u + 0.075, 2.95, 3.12, 33.06, 33.2, POST, '')
            if i % 2: q.box('glow', u + 0.5, u + 1.9, 0.62, 0.72, 33.32, 33.38, 0xfff3d8, '')
    for i in range(68):
        u = -40.4 + i * 1.05
        if u > 30.4: break
        out = u < a or u > b
        if out: q.bar('plaster', (u, 3.4, 33.36), (u, -0.05, 34.2), 0.07, 0.14, POST, 't'); q.bar('plaster', (u, -3.55, 33.36), (u, -0.05, 34.2), 0.07, 0.14, POST, 't')
        else: q.bar('plaster', (u, v1 - 0.05, y1 - 0.16), (u, v0, y0 - 0.16), 0.07, 0.14, POST, 't')
    if 1:                                                                                   # (the station's clock, benches, bins, a board with the trains, plates)
        u, v = -13.6, 1.35; q.tube('metal', [(u, v, 33.6), (u, v, 33.05)], 0.03, IRON, 5)
        for x in (-1, 1): c = [(u + x * 0.09, v + 0.33 * math.cos(math.pi * i / 8), 32.72 + 0.33 * math.sin(math.pi * i / 8)) for i in range(16)]; q.face('milk', c[:9] + [], 0xfbf7ee, (x, 0, 0)); q.face('milk', c[8:] + [c[0]], 0xfbf7ee, (x, 0, 0)); q.bar('paint', (u + x * 0.1, v, 32.72), (u + x * 0.1, v + 0.16, 32.86), 0.01, 0.035, IRON); q.bar('paint', (u + x * 0.1, v, 32.72), (u + x * 0.1, v - 0.03, 32.98), 0.01, 0.025, IRON)
        q.tube('metal', [(u, v + 0.35 * math.cos(math.pi * i / 8), 32.72 + 0.35 * math.sin(math.pi * i / 8)) for i in range(17)], 0.05, 0x55555c, 5)
    for u in (-20.6, -15.0, 3.2, 8.4): bench(u, -0.62, FL, 1)
    for u in (-24.0, -1.0, 12.8): q.lathe('metal', u, 2.0, [(0.2, FL), (0.22, FL + 0.75), (0.2, FL + 0.82), (0.0, FL + 0.86)], 0x5d6a62, 8)
    q.box('paint', -9.5, -9.44, -0.3, 0.9, 31.0, 32.4, 0x4e8a63, ''); q.box('paint', -9.53, -9.41, -0.22, 0.82, 31.1, 32.3, 0xf3efe4, 'tb'); [q.box('metal', -9.5, -9.44, v - 0.03, v + 0.03, FL, 31.0, IRON, '') for v in (-0.2, 0.8)]


def bench(u, v, y, side, l=1.9):
    for i in range(4): q.box('wood', u - l / 2, u + l / 2, v + side * (0.02 + i * 0.12) - 0.05, v + side * (0.02 + i * 0.12) + 0.05, y + 0.43, y + 0.47, 0xb08a63, '')
    for i in range(3): q.box('wood', u - l / 2, u + l / 2, v - side * (0.09 + 0.02 * i) - 0.015, v - side * (0.09 + 0.02 * i) + 0.015, y + 0.56 + i * 0.13, y + 0.66 + i * 0.13, 0xb08a63, '')
    for s in (-l * 0.4, l * 0.4): q.box('metal', u + s - 0.03, u + s + 0.03, *sorted((v - side * 0.12, v + side * 0.42)), y + 0.36, y + 0.43, IRON, ''); q.box('metal', u + s - 0.03, u + s + 0.03, *sorted((v + side * 0.34, v + side * 0.42)), y, y + 0.4, IRON, ''); q.box('metal', u + s - 0.03, u + s + 0.03, *sorted((v - side * 0.15, v - side * 0.08)), y, y + 0.95, IRON, '')


# ---------------------------------------------------------------- the island between the second and the third track, its long shelter
I0, I1, V0, V1 = -140.0, 22.5, 12.35, 18.35


def island():
    n = 24; l = (I1 - I0) / n
    for i in range(n):
        a, b = I0 + l * i, I0 + l * (i + 1); c = dim(PLAT, 0.965 + 0.05 * ((i * 5) % 7) / 7)
        t.face('slabs', [(a, V0 + 0.4, FL), (b, V0 + 0.4, FL), (b, V1 - 0.95, FL), (a, V1 - 0.95, FL)], c, (0, 0, 1))
        for v0, v1, h in ((V0, V0 + 0.4, 0xdcd7cf), (V1 - 0.95, V1 - 0.4, 0xcbc5be), (V1 - 0.4, V1, 0xf2efe8)): t.face('concrete', [(a, v0, FL), (b, v0, FL), (b, v1, FL), (a, v1, FL)], h, (0, 0, 1))
        for v, y in ((V0, -1), (V1, 1)): t.face('concrete', [(a, v, 28.8), (b, v, 28.8), (b, v, FL), (a, v, FL)], dim(0xc9c5bf, 0.97 + 0.05 * ((i * 3) % 5) / 5), (0, y, 0)); q.box('concrete', b - 0.015, b + 0.015, *sorted((v, v + y * 0.006)), 29.1, FL, 0x8d8882, 'tb')
        q.face('paint', [(a, V1 - 0.86, FL + 0.006), (b, V1 - 0.86, FL + 0.006), (b, V1 - 0.72, FL + 0.006), (a, V1 - 0.72, FL + 0.006)], 0xe9c25a, (0, 0, 1))
    S.slab(W((I0, V0), (I1, V0), (I1, V1), (I0, V1)), FL); S.wall(*W((I1, V0 + 0.12), (I0, V0 + 0.12)), top=FL + 0.2); S.wall(*W((I0, V1 - 0.12), (I1, V1 - 0.12)), top=FL + 0.2)
    for a, x in ((I0, -1), (I1, 1)):
        e = a + x * 7.0; g = 29.12; t.face('concrete', [(a, V0, FL), (a, V1, FL), (e, V1, g), (e, V0, g)], dim(PLAT, 0.96), (0, 0, 1)); [t.face('concrete', [(a, v, 28.8), (e, v, 28.8), (e, v, g), (a, v, FL)], dim(PLAT, 0.92), (0, y, 0)) for v, y in ((V0, -1), (V1, 1))]
        S.slab(W((a - x * 1.4, V0), (a - x * 1.4, V1), (e + x * 0.5, V1), (e + x * 0.5, V0)), [(*P(a, V0), FL), (*P(a, V1), FL), (*P(e, V0), g)], FL)
    # (the roof on one row of posts, braced to both sides)
    a, b, vm, w, yr, ye = -137.0, 20.0, 15.3, 3.35, 34.47, 33.98; n = 20; GR = 0xc6cdb8
    for i in range(n):
        c, d = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        for y in (-1, 1): p = [(c, vm + y * w, ye), (d, vm + y * w, ye), (d, vm, yr), (c, vm, yr)]; tin(p if y == -1 else [p[1], p[0], p[3], p[2]], (0, y * 0.15), 0.98, False); t.face('boards', [(u, v, h - 0.12) for u, v, h in p], dim(GR, 0.98), (0, y * 0.15, -1), lit=True)
    for y in (-1, 1): t.bar('metal', (a, vm + y * (w + 0.03), ye - 0.02), (b, vm + y * (w + 0.03), ye - 0.02), 0.07, 0.12, dim(TIN, 0.92)); t.bar('plaster', (a, vm + y * (w - 0.05), ye - 0.18), (b, vm + y * (w - 0.05), ye - 0.18), 0.07, 0.2, GR)
    for u in (a, b): [t.bar('plaster', (u, vm + y * w, ye - 0.1), (u, vm, yr - 0.1), 0.1, 0.24, GR) for y in (-1, 1)]
    t.bar('plaster', (a + 0.2, vm, 34.2), (b - 0.2, vm, 34.2), 0.2, 0.2, GR); n = 30; vs = 13.35
    for i in range(n):
        u = a + 1.0 + (b - a - 2.0) * i / (n - 1); t.box('plaster', u - 0.15, u + 0.15, vm - 0.15, vm + 0.15, FL, 34.1, GR, 'tb'); q.box('plaster', u - 0.19, u + 0.19, vm - 0.19, vm + 0.19, FL, FL + 0.5, GR, 'b'); S.post(*P(u, vm), 0.24, 33.6)
        for y in (-1, 1): t.bar('plaster', (u, vm, 32.45), (u, vm + y * (w - 0.3), 33.72), 0.15, 0.17, GR); q.bar('plaster', (u, vm + y * (w - 0.1), 33.78), (u, vm, 34.08), 0.12, 0.14, GR); (t.bar('plaster', (u, vm, 33.0), (u + y * 0.95, vm, 34.12), 0.13, 0.13, GR) if a < u + y * 0.95 < b else None)
        if i % 3 == 1: q.box('glow', u + 1.6, u + 3.0, 16.4, 16.5, 33.62, 33.68, 0xfff3d8, '')
    # (the glazed screen to the second track: a breast of olive boards, tall panes in small bars; gaps with benches between its lengths)
    runs = ((-133.0, -112.0), (-107.0, -86.0), (-81.0, -60.0), (-55.0, -34.0), (-29.0, -8.0)); top = 32.75
    for c, d in runs:
        m = round((d - c) / 1.31); l = (d - c) / m
        for y0, y1, e in ((FL, FL + 0.14, 0.08), (30.82, 30.92, 0.07), (top - 0.12, top + 0.06, 0.09)): t.box('plaster', c - 0.08, d + 0.08, vs - e, vs + e, y0, y1, GR, 'b' if y0 == FL else '')
        for y in (-1, 1): t.face('plaster', [(c, vs + y * 0.03, FL + 0.1), (d, vs + y * 0.03, FL + 0.1), (d, vs + y * 0.03, 30.86), (c, vs + y * 0.03, 30.86)], 0xa69d7c, (0, y, 0))
        t.face('clear', [(c, vs, 30.9), (d, vs, 30.9), (d, vs, top - 0.1), (c, vs, top - 0.1)], 0x9fb0b4, (0, -1, 0))
        for i in range(m + 1):
            u = c + l * i; big = i % 4 == 0; e = 0.09 if big else 0.05; t.box('plaster', u - e, u + e, vs - e, vs + e, FL, top, GR, 'tb')
            if big: t.bar('plaster', (u, vs, top), (u, vs, 33.9), 0.14, 0.14, GR)
            if i < m: [q.box('plaster', u + 0.05, u + l - 0.05, vs - 0.015, vs + 0.015, y - 0.02, y + 0.02, GR, 'lr') for y in (31.35, 31.8, 32.25)]; q.box('plaster', u + l / 2 - 0.02, u + l / 2 + 0.02, vs - 0.018, vs + 0.018, 30.92, top - 0.12, GR, 'tb'); [q.box('plaster', u + l * j / 8 - 0.012, u + l * j / 8 + 0.012, vs - 0.045, vs + 0.045, FL + 0.14, 30.82, 0x8d8465, 'tblr') for j in range(1, 8)]
        S.wall(*W((c, vs), (d, vs)), top=top, both=True); S.post(*P(c, vs), 0.15, top); S.post(*P(d, vs), 0.15, top)
    for (_, c), (d, _) in zip(runs, runs[1:]): bench((c + d) / 2, vs + 0.5, FL, 1)
    for u, x in ((a + 1.0, -1), (b - 1.0, 1)):
        for v, num in ((vm - 1.5, '2'), (vm + 1.5, '3')): c = u + x * 0.2; t.box('paint', *sorted((c, c + x * 0.05)), v - 0.25, v + 0.25, 32.75, 33.2, 0x7a5444, ''); digit(num, c + x * 0.06, v, 32.98, 0.28, x)


def digit(n, u, v, y, h, x):
    """A number of paint in the plane across the platform, read from its x side."""
    G = {'2': ((-0.3, 0.32), (-0.15, 0.5), (0.18, 0.5), (0.32, 0.3), (0.2, 0.05), (-0.32, -0.5), (0.34, -0.5)), '3': ((-0.3, 0.36), (-0.1, 0.5), (0.2, 0.48), (0.3, 0.27), (0.0, 0.03), (0.32, -0.2), (0.2, -0.46), (-0.1, -0.5), (-0.32, -0.34))}[n]
    p = [(u, v - x * a * h, y + b * h) for a, b in G]; [q.bar('paint', a, b, 0.012, 0.045, 0xf4efe6) for a, b in zip(p, p[1:])]


# ---------------------------------------------------------------- the tracks: broken stone, concrete sleepers, brown rails
T1, T2, T3 = 5.55, 10.4, 20.2; R0, R1 = -178.0, 112.0; BED = 29.12


def tracks():
    n = 36; l = (R1 - R0) / n; ST = 0xaea49f
    def strip(a, b, V, C, part='grit'):
        for (v0, y0), (v1, y1), c in zip(V, V[1:], C): t.face(part, [(a, v0, y0), (b, v0, y0), (b, v1, y1), (a, v1, y1)], c, (0, 0, 1))
    for i in range(n):
        a, b = R0 + l * i, R0 + l * (i + 1); c = lambda j: dim(ST, 0.93 + 0.1 * (((i * 7 + j * 5) % 9) / 9)); free1, free2 = not (A0 - 7 < a and b < A1 + 7), b < I0 - 6 or a > I1 + 6
        V = [(3.5, BED), (T1 + 1.5, BED), (T1 + 1.95, BED - 0.03), (T2 - 1.95, BED - 0.03), (T2 - 1.5, BED), (12.4, BED)]
        if free1: V = [(1.6, 28.9), (2.6, BED), *V[1:]]
        strip(a, b, V, [c(j) if j != (3 if free1 else 2) else dim(0xd2cac0, 0.96 + 0.05 * (i % 3) / 3) for j in range(len(V) - 1)])
        V = [(12.4 if free2 else 18.3, BED), (T3 + 1.6, BED), (T3 + 3.2, 28.75)]; strip(a, b, V, [c(6), c(7)])
    S.ground('gravel', *W((R0, 3.7), (R1, 3.7), (R1, 23.4), (R0, 23.4))); S.ground('tarmac', *W((A0 - 7, -1.6), (A1 + 7, -1.6), (A1 + 7, 3.4), (A0 - 7, 3.4)))              # (level under it: tools/tartu/tracks.py)
    m = 24; l = (R1 - R0) / m
    for T in (T1, T2, T3):
        for i in range(m):
            for s in (-0.79, 0.79):
                a, b = (R0 + l * i, T + s), (R0 + l * (i + 1), T + s); t.box('rust', a[0], b[0], a[1] - 0.036, a[1] + 0.036, BED - 0.02, BED + 0.115, 0x9a7565, 'lrbt'); t.face('metal', [(a[0], a[1] - 0.036, BED + 0.116), (b[0], a[1] - 0.036, BED + 0.116), (b[0], a[1] + 0.036, BED + 0.116), (a[0], a[1] + 0.036, BED + 0.116)], 0xc3c1c4 if T != T3 else 0xa58a7c, (0, 0, 1))
        for i in range(round((95.0 + 128.0) / 0.62)):
            u = -128.0 + i * 0.62
            if -112.5 < u < -37.5 and T == T2: continue                                                       # (under the train)
            c = dim(0xc9c0b6 if T != T3 else 0xa08a7c, 0.94 + 0.1 * rnd.random()); e = 1.3; q.box('concrete' if T != T3 else 'wood', u - 0.13, u + 0.13, T - e, T + e, BED - 0.02, BED + 0.035, c, 'blr' if i % 2 else 'b')


# ---------------------------------------------------------------- a diesel train of three coaches, orange with dark glass
def train(u0, u1, T):
    y0 = BED + 0.116; RED, GR, GL, WH = 0xe2673c, 0x5a5d66, 0x343a46, 0xf2eee8; w = 1.72; n = 3; L = (u1 - u0) / n
    B = [(0.42, w - 0.12), (0.78, w), (1.55, w), (1.72, w), (2.72, w - 0.02), (2.9, w - 0.03), (3.45, w - 0.12), (3.9, w - 0.5), (4.08, w - 1.0)]; C = [GR, RED, RED, GL, RED, RED, GR, GR]          # (how wide it is at each height, what colour between them)
    ring = lambda u, nar=0.0, low=0.0, fwd=None: [((u if fwd is None else u + fwd(y)), T + s * max(0.1, b - nar), y0 + y - (low * max(0, (y - 1.5) / 2.6)))for s in (-1, 1) for y, b in B]
    def skin(a, b, cols, part='paint'):
        m = len(B)
        for s in (0, 1):
            for j in range(m - 1): p = [a[s * m + j], b[s * m + j], b[s * m + j + 1], a[s * m + j + 1]]; c = cols[j]; t.face('glass' if c == GL else part, p, c, (0, -1 if s == 0 else 1, 0.4 if j > 5 else 0))
        t.face(part, [a[m - 1], b[m - 1], b[2 * m - 1], a[2 * m - 1]], GR, (0, 0, 1)); t.face('metal', [a[0], b[0], b[m], a[m]], 0x46474d, (0, 0, -1))
    for i in range(n):
        a, b = u0 + L * i + (0.35 if i else 0), u0 + L * (i + 1) - (0.35 if i < n - 1 else 0); c0, c1 = a + (2.4 if i == 0 else 0), b - (2.4 if i == n - 1 else 0); cuts = [c0]; doors = [c0 + (c1 - c0) * e for e in (0.27, 0.73)]
        for d in doors: cuts += [d - 0.75, d + 0.75]
        cuts.append(c1)
        for x, y in zip(cuts, cuts[1:]):
            dr = abs(y - x - 1.5) < 1e-6; skin(ring(x), ring(y), [GR, WH, WH, GL, WH, RED, GR, GR] if dr else C)
            if dr:
                for s in (-1, 1): q.box('paint', (x + y) / 2 - 0.02, (x + y) / 2 + 0.02, *sorted((T + s * (w - 0.02), T + s * (w + 0.012))), y0 + 0.8, y0 + 2.85, 0x3a3d45, 'tb')
            else:
                k_ = round((y - x) / 1.7)
                for j in range(1, k_):
                    for s in (-1, 1): e = x + (y - x) * j / k_; q.box('paint', e - 0.05, e + 0.05, *sorted((T + s * (w - 0.03), T + s * (w + 0.008))), y0 + 1.72, y0 + 2.72, 0x23262e, 'tb')
        for x in ((c0, 1),) if i else ():                                                       # (the bellows between two coaches)
            t.box('metal', a - 0.72, a + 0.02, T - 1.35, T + 1.35, y0 + 0.75, y0 + 3.6, 0x3c3d44, 'lr')
        for e, s in ((a, -1), (b, 1)):
            if (i == 0 and s == -1) or (i == n - 1 and s == 1): continue
            r = ring(e); m = len(B); t.face('metal', [r[0], r[m], r[m + 1], r[1]], GR, (s, 0, 0)); [t.face('paint', [r[j], r[m + j], r[m + j + 1], r[j + 1]], dim(RED, 0.8), (s, 0, 0)) for j in range(1, m - 1)]
        for e in (a + 3.4, b - 3.4):                                                                # (its bogies)
            t.box('metal', e - 1.5, e + 1.5, T - 1.2, T + 1.2, y0 + 0.25, y0 + 0.62, 0x4a4a50, 'b')
            for d in (-1.1, 1.1):
                for s in (-0.79, 0.79): c = [(e + d + 0.42 * math.cos(math.pi * j / 6), T + s * 1.12, y0 + 0.42 + 0.42 * math.sin(math.pi * j / 6)) for j in range(12)]; q.face('metal', c[:7], 0x6b6664, (0, s, 0)); q.face('metal', c[6:] + c[:1], 0x6b6664, (0, s, 0))
        for j in range(5): e = a + 4 + (b - a - 8) * j / 4; t.box('metal', e - 1.35, e + 1.35, T - 0.95, T + 0.95, y0 + 4.05, y0 + 4.05 + (0.38, 0.28, 0.45, 0.3, 0.4)[j], (0x5c5d64, 0xd9b36a, 0x6a6b72, 0x5c5d64, 0xc9a45e)[j], 'b')
        t.box('metal', a + 4.5, b - 4.5, T - 1.3, T + 1.3, y0 + 0.2, y0 + 0.66, 0x44454b, 'b') if b - a > 12 else None
    for e, s in ((u0 + 2.4, -1), (u1 - 2.4, 1)):                                                       # (its noses: the glass leans back, the chin comes forward)
        reach = lambda y: s * (2.4 if y < 1.2 else 2.4 - (y - 1.2) * 0.42 if y < 2.7 else 1.77 - (y - 2.7) * 1.25); st = [ring(e)]
        for g, nar in ((0.45, 0.05), (0.8, 0.26), (1.0, 0.62)): st.append([(e + reach(y) * g, T + sd * max(0.08, bw - nar), y0 + y) for sd in (-1, 1) for y, bw in B])
        m = len(B)
        for a, b in zip(st, st[1:]):
            for sd in (0, 1):
                for j in range(m - 1): p = [a[sd * m + j], b[sd * m + j], b[sd * m + j + 1], a[sd * m + j + 1]]; c = C[j]; t.face('glass' if c == GL else 'paint', p, WH if j == 1 else c, (s * 0.4, -1 if sd == 0 else 1, 0.1))
            t.face('paint', [a[m - 1], b[m - 1], b[2 * m - 1], a[2 * m - 1]], RED, (s * 0.3, 0, 1)); t.face('metal', [a[0], b[0], b[m], a[m]], 0x46474d, (0, 0, -1))
        r = st[-1]
        for j in range(m - 1): c = (GR, WH, RED, GL, GL, GL, RED, RED)[j]; t.face('glass' if c == GL else 'paint', [r[j], r[m + j], r[m + j + 1], r[j + 1]], c, (s, 0, 0.2))
        for sd in (-1, 1): c = (e + reach(1.2) * 0.95, T + sd * 1.15); t.box('lamp', *sorted((c[0], c[0] + s * 0.12)), c[1] - 0.24, c[1] + 0.24, y0 + 1.18, y0 + 1.36, 0xfff1d2, '')
        t.box('metal', *sorted((e + s * 2.35, e + s * 2.9)), T - 0.2, T + 0.2, y0 + 0.62, y0 + 0.95, 0x44454b, '')
    c = P((u0 + u1) / 2, T); S.solid(*c, DEG, (u1 - u0) / 2 + 0.2, w - 0.05, y0 + 4.0)


def poles():
    """Bent lamp posts on the platforms, a signal at each end."""
    def lamp(u, v, y, arms):
        t.tube('metal', [(u, v, y), (u, v, y + 5.2)], 0.06, 0xaab0b4, 6); q.box('concrete', u - 0.16, u + 0.16, v - 0.16, v + 0.16, y, y + 0.16, 0xc4beb8); S.post(*P(u, v), 0.18, y + 4)
        for d in arms: t.tube('metal', [(u, v, y + 5.1), (u, v + d * 0.25, y + 5.5), (u, v + d * 0.8, y + 5.62), (u, v + d * 1.2, y + 5.6)], 0.045, 0xaab0b4, 5); t.box('metal', u - 0.12, u + 0.12, *sorted((v + d * 1.1, v + d * 1.75)), y + 5.55, y + 5.68, 0xc2c6c8, 'b'); t.box('lamp', u - 0.1, u + 0.1, *sorted((v + d * 1.15, v + d * 1.7)), y + 5.52, y + 5.55, 0xffefcf, '')
    for u in (-146, -118, -90, -62, 38, 58, 78): lamp(u, -0.55, FL, (1,))
    for u in (-138.6, 21.3): lamp(u, 15.3, FL, (-1, 1))
    for u, v in ((-159, 8.0), (92, 8.0), (92, 17.8)):
        t.tube('metal', [(u, v, BED - 0.2), (u, v, 33.6)], 0.07, 0x8e9296, 6); t.box('paint', u - 0.16, u + 0.16, v - 0.22, v + 0.22, 32.3, 33.7, 0x3b3a40, ''); S.post(*P(u, v), 0.2, 33)
        for i, c in enumerate((0xe0624e, 0xf0c25a, 0x6fc58d)): x = 1 if u < 0 else -1; q.lathe('lamp' if i == 0 else 'glass', u + x * -0.2, v, [(0.0, 33.4 - i * 0.42), (0.1, 33.42 - i * 0.42), (0.1, 33.58 - i * 0.42), (0.0, 33.6 - i * 0.42)], c, 8)


def walls():
    """What a car meets of the house, and what of the map's makes room for it."""
    for a, b, v0, v1 in ((-33.7, -24.7, -18.4, -1.4), (14.5, 23.5, -18.4, -1.4)): S.solid(*P((a + b) / 2, (v0 + v1) / 2), DEG, (b - a) / 2 + 0.2, (v1 - v0) / 2 + 0.2, 37.0)      # (the two pavilions; between them the house is open, its walls are vaksalhall.py's)
    S.free(*P(-4, 0.3), DEG, 38, 3.3)                                                     # (the survey's walls stand under the platform's roof, 0.4 m from its posts' line: without this a car cannot get through there)
    S.solid(*P(24.5, -9.9), DEG, 1.2, 0.9, 30.4); S.clear(*W((-160, -2.2), (90, -2.2), (90, 24), (-160, 24))); S.clear(*W((-36, -24), (28, -24), (28, 0), (-36, 0)))
    for b, u, v in ((2692, None, None),): S.house(b, 533.8, 3590.0, hide=True, r=45)
    S.house(3363, 540.6, 3584.0, hide=True, r=9); S.house(3284, 526.9, 3596.9, hide=True, r=45); S.house(3335, 479.6, 3567.4, hide=True, r=84)


# ---------------------------------------------------------------- the water tower
def tower():
    T = Site('veetorn', (660.15, 3700.3), 28.0); m, d = Kit(T.y0), Kit(T.y0); w = T.turn(m, (660.15, 3700.3), 0, d); dq = w.small(); g = M.ground(660.15, 3700.3) - 0.4; n = 32; RB, LB = 0xb9694f, 0xd6c3b2
    w.lathe('granite', 0, 0, [(4.25, g), (4.2, g + 1.5), (4.0, g + 1.62)], 0xb3aaa4, n, cap=False); H = 47.2
    def wall(r0, r1, y0, y1, col, wins=(), part='brick'):
        """A ring of brick in 32 flat sides, a small arched window cut into some of them."""
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; am = (a0 + a1) / 2; o = (math.cos(am), math.sin(am), 0); p = lambda e, y, dep=0.0: ((lambda r, x, z: (x * (r - dep) / r, z * (r - dep) / r, y))(r0 + (r1 - r0) * (y - y0) / (y1 - y0), *[(r0 + (r1 - r0) * (y - y0) / (y1 - y0)) * ((1 - e) * a + e * b) for a, b in ((math.cos(a0), math.cos(a1)), (math.sin(a0), math.sin(a1)))])); c = dim(col, 0.97 + 0.05 * ((i * 5) % 7) / 7)
            hole = [h for h in wins if h[0] == i]
            if not hole: m.face(part, [p(0, y0), p(1, y0), p(1, y1), p(0, y1)], c, o); continue
            _, b0, b1, e0 = hole[0]; e1 = 1 - e0
            for q0, q1, z0, z1 in ((0, 1, y0, b0), (0, e0, b0, b1), (e1, 1, b0, b1), (0, 1, b1, y1)): m.face(part, [p(q0, z0), p(q1, z0), p(q1, z1), p(q0, z1)], c, o)
            for a, b in (((e0, b0), (e1, b0)), ((e1, b0), (e1, b1)), ((e1, b1), (e0, b1)), ((e0, b1), (e0, b0))): m.face(part, [p(*a), p(*b), p(*b, 0.24), p(*a, 0.24)], dim(c, 0.8), (o[0] * 0.2 + (0 if a[0] != b[0] else (0.5 - a[0]) * -math.sin(am)), o[1] * 0.2 + (0 if a[0] != b[0] else (0.5 - a[0]) * math.cos(am)), 0 if a[0] == b[0] else (1 if a[1] == b0 else -1)))
            m.face('glass', [p(e0, b0, 0.22), p(e1, b0, 0.22), p(e1, b1, 0.22), p(e0, b1, 0.22)], 0x4a5058, o); x = (e0 + e1) / 2; [d.face('plaster', [p(x + s - 0.03, b0, 0.2), p(x + s + 0.03, b0, 0.2), p(x + s + 0.03, b1, 0.2), p(x + s - 0.03, b1, 0.2)], 0xe6dccb, o) for s in (0,)]; d.face('plaster', [p(e0, (b0 + b1) / 2 - 0.03, 0.2), p(e1, (b0 + b1) / 2 - 0.03, 0.2), p(e1, (b0 + b1) / 2 + 0.03, 0.2), p(e0, (b0 + b1) / 2 + 0.03, 0.2)], 0xe6dccb, o)
            for a, b, z0, z1 in ((e0 - 0.09, e1 + 0.09, b1, b1 + 0.26), (e0 - 0.09, e1 + 0.09, b0 - 0.16, b0)): m.face('stone', [p(a, z0, -0.06), p(b, z0, -0.06), p(b, z1, -0.06), p(a, z1, -0.06)], LB, o); m.face('stone', [p(a, z1, -0.06), p(b, z1, -0.06), p(b, z1), p(a, z1)], LB, (0, 0, 1)); m.face('stone', [p(a, z0, -0.06), p(b, z0, -0.06), p(b, z0), p(a, z0)], dim(LB, 0.8), (0, 0, -1))
    ring = lambda prof, col, part='brick': w.lathe(part, 0, 0, prof, col, n, cap=False)
    wall(3.98, 3.86, g + 1.62, 36.0, RB, [(i, 32.9, 34.3, 0.2) for i in (2, 10, 18, 26)]); ring([(3.86, 36.0), (3.98, 36.05), (3.98, 36.25), (3.84, 36.3)], dim(RB, 1.08)); wall(3.84, 3.72, 36.3, 42.0, RB, [(i, 38.6, 40.0, 0.2) for i in (6, 14, 22, 30)]); ring([(3.72, 42.0), (3.84, 42.05), (3.84, 42.25), (3.7, 42.3)], dim(RB, 1.08)); wall(3.7, 3.62, 42.3, H, RB, [(i, 44.0, 45.4, 0.2) for i in (2, 10, 18, 26)])
    ring([(3.62, H), (3.8, H + 0.25), (3.8, H + 0.45), (4.1, H + 0.8), (4.1, H + 1.0), (4.45, H + 1.4), (4.6, H + 1.45), (4.6, H + 1.7), (4.5, H + 1.75)], dim(RB, 0.94))
    for i in range(n):                                                                            # (the arches that carry its head)
        a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a); dq.bar('brick', (3.62 * c, 3.62 * s, H - 0.5), (4.26 * c, 4.26 * s, H + 1.14), 0.26, 0.3, dim(RB, 1.05))
    y = H + 1.75; wall(4.5, 4.5, y, 53.4, RB); ring([(4.5, 53.4), (4.66, 53.45), (4.66, 53.7), (4.5, 53.75)], dim(RB, 1.08)); wall(4.5, 4.5, 53.75, 56.1, RB, [(i, 54.15, 55.35, 0.14) for i in range(0, n, 2)]); ring([(4.5, 56.1), (4.66, 56.15), (4.66, 56.35), (4.55, 56.4), (4.55, 56.7), (4.85, 57.0), (4.85, 57.2), (5.1, 57.3), (5.1, 57.42)], dim(RB, 1.0))
    for i in range(0, n): a = 2 * math.pi * (i + 0.5) / n; c, s = math.cos(a), math.sin(a); dq.bar('brick', (4.5 * c, 4.5 * s, 56.62), (4.84 * c, 4.84 * s, 56.95), 0.2, 0.22, dim(RB, 1.1))
    w.lathe('metal', 0, 0, [(5.14, 57.38), (5.14, 57.46), (0.5, 58.75), (0.0, 58.85)], 0x8d7a72, n); w.lathe('metal', 0, 0, [(0.13, 58.7), (0.13, 60.6), (0.0, 60.62)], 0x55525a, 8)
    for h in (0.55, 1.0): dq.tube('metal', [(4.95 * math.cos(2 * math.pi * i / 24), 4.95 * math.sin(2 * math.pi * i / 24), 57.46 + h) for i in range(25)], 0.02, 0x77757a, 4)
    for i in range(12): a = 2 * math.pi * i / 12; c, s = 4.95 * math.cos(a), 4.95 * math.sin(a); dq.tube('metal', [(c, s, 57.4), (c, s, 58.5)], 0.02, 0x77757a, 4)
    a = math.atan2(3600 - 3700.3, 560 - 660.15); D = T.turn(m, (660.15 + 4.36 * math.cos(a), 3700.3 + 4.36 * math.sin(a)), math.degrees(a) - 90, d)
    F = D.front((-1.0, 0.0), (1.0, 0.0), g + 3.6, g, 0xb3aaa4, part='granite'); F.door(1.0, 1.25, g + 0.55, g + 3.0, col=0x6d5a4c, leaves=2, frame=0x8b7a6b, depth=0.3, head='round', rise=0.5); F.done(ends='lr'); D.box('granite', -1.08, 1.08, -0.6, 0.26, g + 3.6, g + 3.8, 0xc4bbb4, ''); [D.box('granite', *sorted((x, x * 0.72)), -0.6, 0.17, g, g + 3.6, 0xb3aaa4, 'tb') for x in (-1.0, 1.0)]
    # (young trees have taken hold on its roof's edge: left out; its wall alone is met)
    c = 4.15; [T.solid(660.15, 3700.3, r, c * 0.96, c * 0.42, 57.0) for r in (0, 45, 90, 135)]; T.house(2796, 660.15, 3700.3, hide=True, r=9)
    m.shade(1.8, 20, 0.62, others=[d]); d.shade(0.7, 10, 0.55, others=[m]); T.save(dict(main=m, fine=d))


porch(); platform1(); canopy(); island(); tracks(); train(-112.0, -38.0, T2); poles()
if __name__ == '__main__':
    walls(); print('main', len(k.f), 'fine', len(f.f), 'faces', flush=True)
    k.shade(1.6, 18, 0.6, others=[f]); f.shade(0.6, 8, 0.5, others=[k])
    S.save(dict(main=k, fine=f)); tower()
