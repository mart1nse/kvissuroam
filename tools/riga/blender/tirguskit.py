"""What the recipes of Riga's Central Market share (tirgus1.py to tirgus4.py): the end of a pavilion with its great arched window between corner blocks, its long side,
the roof of a zeppelin hangar in standing-seam steel, and the stalls with their fruit. Sizes off the laser scan (a wall's line and every roof edge to some 10 cm), the
fronts' rhythm off street photographs. The four halls side by side are one design; the meat hall is the same one lower and longer (`MEAT` in tirgus3.py).

A hall stands in a frame of its own: u across it from its middle line (to the east), v along it from the canal end (0) to the market end.
"""
import math
import random

import fronts
from parts import Kit, hold, soft
from riga import Turn, dim, mixed
from shapes import vault

WALL, PINK, PALE, FLUTE, STEEL, SHEET = 0xe4d0a6, 0xdec5a0, 0xece4d3, 0xf0e4c6, 0xa9bfca, 0xb9cbd3
FOOT, FRAME, DARK, LAMPS, GLASS, SKY = 0xa8958c, 0x3a4147, 0x2f3438, 0xffd9a0, 0x5d7484, 0x93a9b8
CORN = [(0.0, 0.0), (0.1, 0.05), (0.14, 0.28), (0.44, 0.4), (0.5, 0.62), (0.64, 0.7), (0.64, 0.86), (0.0, 0.92)]          # the corner blocks' cornice, out and up
BAND = [(0.0, 0.0), (0.1, 0.04), (0.12, 0.2), (0.28, 0.3), (0.28, 0.5), (0.0, 0.6)]                                       # the one under the great window
HALL = dict(W=18.55, blk=(12.4, 18.95), line=[(17.3, 14.6), (14.4, 21.0), (7.7, 25.4), (0.0, 27.1)], roof=[(19.3, 13.75), (17.1, 14.25), (13.1, 19.9), (7.15, 23.9), (0.0, 25.3)],
            arch=(12.5, 13.05, 13.3, 23.15), piers=(2.6, 6.2, 9.8), pier=0.78, pil=((6.2, 1.1), (9.8, 1.1)), band=12.4, corn=13.05, top=14.6, B=7.4, out=0.85, port=(3.9, 2.15, 0.6),
            wins=((4.86, 1.3, 7.5, 11.4), (8.0, 1.75, 7.5, 11.4), (11.32, 1.5, 8.6, 11.4)), eave=13.7, wall=WALL, trim=PINK, roofc=STEEL, sheet=SHEET, back=2.3)


def sash(F, o, nx, ny, tx=(), ty=(), col=FRAME, fw=0.09, thick=0.085, thin=0.035, depth=None):
    """A steel window's bars: thick ones at tx, ty of its nx by ny panes, thin ones (near only) at the rest."""
    d = o['depth'] if depth is None else depth; w, h = o['s1'] - o['s0'], o['y1'] - o['y0']
    F.bars(o, d, d - 0.09, col, [(o['s0'] + w * i / nx, thick if i in tx else thin) for i in range(1, nx)], [(o['y0'] + h * j / ny, thick if j in ty else thin) for j in range(1, ny)], fw)


def flutes(F, s, y0, y1, w=2.1, col=FLUTE, n=5, trim=None):
    """The art deco panel on a corner block: pale flutes over a sill, small blocks and two frames one in the other above them."""
    b = w / n; N, E, W_ = F.dirs(); G = near(F); trim = trim or F.col; H = 1.35
    for i in range(n):
        a = s - w / 2 + b * i
        for p, q, g in ((a, a + b / 2, 1), (a + b / 2, a + b, -1)):
            o0, o1 = (0.17, 0.02) if g > 0 else (0.02, 0.17); out = (F.d[0] * g * 0.5 + F.n[0], F.d[1] * g * 0.5 + F.n[1], 0)
            F.quad('plaster', [(p, o0, y0), (q, o1, y0), (q, o1, y1), (p, o0, y1)], dim(col, 1.0 if g > 0 else 0.94), out)
        G.box('plaster', a + b * 0.22, a + b * 0.78, 0, 0.2, y1 + 0.02, y1 + 0.24, trim, '')
    F.box('stone', s - w / 2 - 0.22, s + w / 2 + 0.22, 0, 0.24, y0 - 0.2, y0, dim(trim, 1.04), ''); y = y1 + 0.3
    for m, o, hh in ((0.0, 0.1, H), (0.24, 0.04, H - 0.48), (0.48, 0.14, H - 0.96)):
        if o < 0.05: F.quad('plaster', [(s - w / 2 + m, 0.105, y + m), (s + w / 2 - m, 0.105, y + m), (s + w / 2 - m, 0.105, y + m + hh), (s - w / 2 + m, 0.105, y + m + hh)], dim(trim, 0.86), N)
        else: F.box('plaster', s - w / 2 + m, s + w / 2 - m, 0, o, y + m, y + m + hh, trim, 'b' if m else '')


def near(F):
    """The same front, drawn into the kit that is seen from near only."""
    import copy
    G = copy.copy(F); G.k = F.kf or F.k; return G


def mark(F, s, y0=12.35, y1=13.0, col=None, w=0.24):
    """The small upright ornament over a window."""
    near(F).box('plaster', s - w / 2, s + w / 2, 0, 0.09, y0, y1, col or dim(F.col, 0.92), '')


def foot(F, y, p=0.12, col=FOOT, s0=0.0, s1=None): F.plinth(y, col, p, 'ashlar', s0, s1)


def stencil(F, s, w, y0, y1, lit=None, nx=4, ny=8, sill=None, tone=None, depth=0.32):
    """One of the lower windows: four panes across, eight up, every second bar a thick one."""
    o = F.cut(s, w, y0, y1, depth=depth); F.glaze(o, depth, tone if tone is not None else F.rnd.choice((GLASS, dim(GLASS, 0.88), dim(GLASS, 1.12))), lit, curtain=False)
    sash(F, o, nx, ny, tx=(nx // 2,) if nx % 2 == 0 else (), ty=tuple(range(2, ny, 2)))
    F.box('stone', s - w / 2 - 0.12, s + w / 2 + 0.12, 0, 0.13, y0 - 0.16, y0, sill or dim(F.col, 1.05), '')
    return o


def great(F, W, hw, y0, sp, yt, piers, pier, wall, frame=FRAME, low=2.66):
    """The great arched window at s = W of a front: piers of plaster between its lights, each light two or three bays of steel sash."""
    was = fronts.N_ARC; fronts.N_ARC = 21; o = F.cut(W, 2 * hw, y0, yt, 'round', yt - sp, 0.62); fronts.N_ARC = was; k = (yt - y0) / 10.1; low *= k
    E = [-hw, *[x for p in reversed(piers) for x in (-p - pier / 2, -p + pier / 2)], *[x for p in piers for x in (p - pier / 2, p + pier / 2)], hw]
    tone = lambda u, w_, y: mixed(0xd9b48c, GLASS, min(1, 0.35 + max(0, y - y0) / 2.6)) if y < y0 + 2.7 else mixed(GLASS, SKY, min(1, (y - y0 - 2.6) / 7))
    for s0, s1 in zip(E[::2], E[1::2]):
        for h0, h1 in ((y0, y0 + low), (y0 + low, y0 + 6.0 * k), (y0 + 6.0 * k, yt)): F.pane(o, W + s0, W + s1, h0, h1, 0.6, tone)
    F.bars(o, 0.6, 0.16, wall, [(W + s * p, pier) for p in piers for s in (-1, 1)], [], 0.0, 'plaster')
    ups = [(W + x + sg * 0.05, 0.1) for s0, s1 in zip(E[::2], E[1::2]) for x, sg in ((s0, 1), (s1, -1)) if abs(abs(x) - hw) > 0.1]; cols = []
    for s0, s1 in zip(E[::2], E[1::2]):
        n = 3 if s0 * s1 < 0 else 2
        for i in range(1, 2 * n): (ups if i % 2 == 0 else cols).append((W + s0 + (s1 - s0) * i / (2 * n), 0.085 if i % 2 == 0 else 0.035))
    m = int((yt - y0) / 0.665); F.bars(o, 0.6, 0.5, frame, ups + cols, [(y0 + 0.665 * j, 0.085 if j % 2 == 0 else 0.035) for j in range(1, m)], 0.1)
    return o


def end(t, v, g, gy, H=HALL, through=False, seed=1, lit=0.3, marks=True, low=True, dentil=False, blocks=(-1, 1)):
    """A hall's end at v, looking out along v by g (-1 the canal's side); gy: the ground before it. through: its portal stands open."""
    W, (bi, bo) = H['W'], H['blk']; a, b = ((W, v), (-W, v)) if g < 0 else ((-W, v), (W, v)); wall, trim = H['wall'], H['trim']; e0 = H['line'][0]
    top = [(0.0, e0[1]), *[(W - x, y) for x, y in H['line']], *[(W + x, y) for x, y in H['line'][-2::-1]], (2 * W, e0[1])]
    F = t.front(a, b, top, gy - 0.7, wall, proud=0.0, yg=lambda s: gy, foot=0.93, seed=seed, lit=lit); N = F.dirs()[0]
    F.o.append(dict(s0=W - H['port'][1], s1=W + H['port'][1], s=W, w=2 * H['port'][1], y0=gy - 0.7, y1=11.25, sp=11.25, arc=None, depth=0))              # (behind the portal's own opening)
    # the great window
    hw, y0, sp, yt = H['arch']; great(F, W, hw, y0, sp, yt, H['piers'], H['pier'], wall, H.get('frame', FRAME))
    # under it: pilasters, windows, the band that steps out over them
    yb = H['band']; pw, po, pp = H['port']; path = [(W - bi, 0.0)]; q = lambda s, o_: F_(t, a, b, s, o_)
    for s in sorted([W + x * p for p, _ in H['pil'] for x in (-1, 1)] + [W]):
        w_, p_ = (pw, pp) if s == W else (dict(H['pil'])[round(abs(s - W), 3)] / 2 if round(abs(s - W), 3) in dict(H['pil']) else 0.55, 0.36)
        path += [(s - w_ - 0.03, 0.0), (s - w_ - 0.03, p_), (s + w_ + 0.03, p_), (s + w_ + 0.03, 0.0)]
        if s != W: F.box('plaster', s - w_, s + w_, 0, p_, gy - 0.6, yb + 0.02, trim, 'bt'); F.box('ashlar', s - w_ - 0.1, s + w_ + 0.1, 0, p_ + 0.12, gy - 0.6, gy + 1.15, FOOT, 'b')
    path.append((W + bi, 0.0)); t.mould([q(*p) for p in path], [(o_, yb + h) for o_, h in BAND], dim(trim, 1.05), closed=False, long=12)
    F.box('plaster', W - pw - 0.02, W + pw + 0.02, 0.0, pp * 0.6, yb + 0.5, y0 + 0.45, trim, 'b'); F.box('stone', W - pw - 0.08, W + pw + 0.08, -0.1, pp * 0.6 + 0.08, y0 + 0.45, y0 + 0.56, dim(trim, 1.06), '')
    if low:
        for i, (d, w, w0, w1) in enumerate(H['wins']):
            for s in (-1, 1):
                stencil(F, W + s * d, w, w0, w1, ny=8 if w1 - w0 > 3.4 else 6)
                if w0 > gy + 3.1:                                                      # (a low steel door under the short one)
                    F.door(W + s * d, w * 0.9, gy + 0.05, gy + 2.3, kind='panel', col=0xa9bab6, frame=FRAME, depth=0.3)
                elif marks: mark(F, W + s * d, w1 + 0.32, H['band'] - 0.1)
    # the portal: a block that stands out, its deep opening with doors below and a window above
    A, B = q(W - pw, 0), q(W + pw, 0); P = t.front(A, B, yb + 0.02, gy - 0.7, trim, proud=pp, yg=lambda s: gy, foot=0.95, seed=seed + 5, lit=0.4); D = 0.75
    if through:
        o = P.cut(pw, 2 * po, gy - 0.05, 11.25, depth=pp + 0.62, floor=False)
        for s0 in (o['s0'], o['s1']):                                                  # (its doors stand open, flat in the reveal)
            s_ = s0 + (0.03 if s0 < pw else -0.09); P.box('metal', s_, s_ + 0.06, -1.15, -0.05, gy + 0.1, gy + 2.75, FRAME, 'b')
        P.box('plaster', o['s0'], o['s1'], -1.2, -0.3, gy + 2.95, gy + 3.45, trim, 'lr'); y1 = gy + 3.45
    else:
        o = P.cut(pw, 2 * po, gy + 0.02, 11.25, depth=D); y1 = gy + 3.4; P.box('plaster', o['s0'], o['s1'], -D, -0.3, gy + 2.85, y1, trim, 'lr')
        P.glaze(o, D, lit=True, curtain=False, y1=gy + 2.85); d = dict(o, y1=gy + 2.85, sp=gy + 2.85); P.bars(d, D, D - 0.1, FRAME, [(o['s0'] + 2 * po * i / 6, 0.12 if i % 2 == 0 else 0.07) for i in range(1, 6)], [(gy + 2.2, 0.1)], 0.12)
        P.quad('metal', [(o['s0'], -D + 0.03, gy), (o['s1'], -D + 0.03, gy), (o['s1'], -D + 0.03, gy + 0.55), (o['s0'], -D + 0.03, gy + 0.55)], FRAME, N)
    P.box('stone', o['s0'], o['s1'], -0.35, -0.12, y1 - 0.02, y1 + 0.12, dim(trim, 1.06), 'lr')
    u = dict(o, y0=y1 + 0.1); P.glaze(u, D, lit=through, curtain=False, tone=GLASS); sash(P, u, 6, 4, tx=(2, 4), ty=(2,), depth=D)
    foot(P, 1.15); P.done(); foot(F, 1.15); F.done(rows=[y0 - 0.6], ends='', cap=False)
    # the corner blocks
    for h in blocks: block(t, v, g, h, gy, H, seed + h, dentil)
    # its top's edge, and the slope of sheet that falls from it to the roof
    L = [(-x, y) for x, y in H['line'][:-1]] + [(x, y) for x, y in H['line'][::-1]]; R = H['roof'][1:]; R = [(-x, y) for x, y in R[:-1]] + [(x, y) for x, y in R[::-1]]; lt = 0.16; e_ = Turn(late_of(t.k), t.o, t.a)
    for (x0, y0_), (x1, y1_), (x2, y2_), (x3, y3_) in zip(L, L[1:], R, R[1:]):
        f = lambda c, y, o_: (c, v + g * o_, y); l = math.hypot(x1 - x0, y1_ - y0_); up = (-(y1_ - y0_) / l, 0, (x1 - x0) / l); c = lambda x, y, k: (x + up[0] * k, y + up[2] * k)
        (p0, z0), (p1, z1) = c(x0, y0_, lt), c(x1, y1_, lt); n = max(1, round(l / 2.6)); w = lambda A_, B_, j: tuple(A_[i] + (B_[i] - A_[i]) * j / n for i in range(3))
        e_.face('paint', [f(x0, y0_ - 0.12, 0.1), f(x1, y1_ - 0.12, 0.1), f(p1, z1, 0.1), f(p0, z0, 0.1)], H['sheet'], (0, g, 0))
        e_.face('paint', [f(x0, y0_ - 0.12, 0.0), f(x1, y1_ - 0.12, 0.0), f(x1, y1_ - 0.12, 0.1), f(x0, y0_ - 0.12, 0.1)], dim(H['sheet'], 0.8), (-up[0], 0, -up[2]))
        e_.face('paint', [f(p0, z0, 0.1), f(p1, z1, 0.1), f(p1, z1, -0.35), f(p0, z0, -0.35)], dim(H['sheet'], 1.05), up)
        for j in range(n):                                                             # (its sheets, each a shade of its own)
            a0, a1, b0, b1 = w(f(p0, z0, -0.35), f(p1, z1, -0.35), j), w(f(p0, z0, -0.35), f(p1, z1, -0.35), j + 1), w(f(x2, y2_, -H['back']), f(x3, y3_, -H['back']), j), w(f(x2, y2_, -H['back']), f(x3, y3_, -H['back']), j + 1)
            t.face('paint', [a0, a1, b1, b0], dim(H['sheet'], 0.94 + 0.09 * ((j * 5 + round(abs(x0))) % 4) / 3), (up[0] * 0.8, -g * 0.8, up[2] * 0.8))
    return F


def F_(t, a, b, s, o):
    """The place s along the line a to b and o before it, in the frame's own two figures."""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); return (a[0] + d[0] * s - d[1] * o, a[1] + d[1] * s + d[0] * o)


def block(t, v, g, h, gy, H, seed=1, dentil=False):
    """A corner block: two faces with their fluted panels, the cornice round it and the low wall over that."""
    bi, bo = H['blk']; W = H['W']; vf, vb = v + g * H['out'], v + g * H['out'] - g * H['B']; wall, trim = H['wall'], H.get('blockc', H['trim']); yc, yt = H['corn'], H['top']; ui, uo = h * bi, h * bo
    path = [(h * W, vb), (uo, vb), (uo, vf), (ui, vf), (ui, v)]; path = path[::-1] if g * h > 0 else path
    a, b = sorted((ui, uo), reverse=g < 0); F = t.front((a, vf), (b, vf), yt, gy - 0.7, trim, proud=0.0, yg=lambda s: gy, foot=0.93, seed=seed + 11)
    fl = H.get('flute', (7.0, 11.35)); foot(F, 1.2); flutes(F, F.L / 2 + (0.1 if h * g < 0 else -0.1), *fl, trim=trim); F.done(rows=[yc], ends='', cap=False)
    a, b = sorted((vf, vb), reverse=h > 0); F = t.front((uo, a), (uo, b), yt, gy - 0.7, trim, proud=0.0, yg=lambda s: gy, foot=0.93, seed=seed + 12)
    foot(F, 1.2); flutes(F, F.L / 2, *fl, trim=trim); F.done(rows=[yc], ends='', cap=False)
    s0 = (min(v, vf), max(v, vf)); t.face('plaster', [(ui, s0[0], gy - 0.7), (ui, s0[1], gy - 0.7), (ui, s0[1], yt), (ui, s0[0], yt)], dim(trim, 0.97), (-h, 0, 0)); t.box('metal', ui - h * 0.03, ui + h * 0.02, v + g * 0.2, vf - g * 0.15, 12.2, 12.75, DARK, '')
    x0, x1 = sorted((h * W, uo)); t.face('plaster', [(x0, vb, gy - 0.7), (x1, vb, gy - 0.7), (x1, vb, yt), (x0, vb, yt)], dim(trim, 0.97), (0, -g, 0))
    t.mould(path, [(o, yc + y) for o, y in CORN], dim(trim, 1.06), closed=False, long=9); t.mould(path, [(0.0, yt - 0.1), (0.08, yt - 0.1), (0.08, yt + 0.05), (-0.35, yt + 0.09)], dim(trim, 1.04), closed=False, long=9)
    if dentil: t.blocks(path, yc + 0.05, 0.24, 0.2, 0.2, 0.36, dim(trim, 1.06), closed=False)
    q = sorted((h * (bo - 2.4), uo)); w = sorted((vf, vb)); t.face('paint', [(q[0], w[0], yt + 0.02), (q[1], w[0], yt + 0.02), (q[1], w[1], yt + 0.02), (q[0], w[1], yt + 0.02)], H['sheet'], (0, 0, 1))
    if True:
        q = sorted((ui, h * (bo - 2.4))); w = sorted((vf, v)); t.face('paint', [(q[0], w[0], yt + 0.02), (q[1], w[0], yt + 0.02), (q[1], w[1], yt + 0.02), (q[0], w[1], yt + 0.02)], H['sheet'], (0, 0, 1))


def side(t, h, v0, v1, gy, H=HALL, items=(), seed=1, lit=0.3, plain=None, pipes=()):
    """A hall's long wall on the side h between v0 and v1, its cornice under the eave; items: ('win', v), ('blind', v), ('bay', v0, v1); plain: only what stands over
    that height is drawn (a house leans against the rest)."""
    W = H['W']; a, b = sorted((v0, v1), reverse=h > 0); e = H['eave']; y0 = gy - 0.7 if plain is None else plain; X = lambda v: abs(v - a)
    F = t.front((h * W, a), (h * W, b), e, y0, H['wall'], proud=0.0, yg=lambda s: gy, foot=0.93 if plain is None else 1.0, seed=seed, lit=lit)
    skip = [sorted((X(i[1]), X(i[2]))) for i in items if i[0] == 'bay']; w = 1.72
    for i in items:
        s = X(i[1])
        if i[0] == 'win':
            stencil(F, s, w, 7.5, 11.4); mark(F, s); G = near(F)
            for x in (-1, 1): F.box('plaster', s + x * 1.72 - 0.42, s + x * 1.72 + 0.42, 0, 0.2, gy - 0.5, e - 0.55, H['trim'], 'bt')
        elif i[0] == 'blind':
            F.box('plaster', s - 1.9, s - 1.45, 0, 0.2, gy - 0.5, e - 0.55, H['trim'], 'bt'); F.box('plaster', s + 1.45, s + 1.9, 0, 0.2, gy - 0.5, e - 0.55, H['trim'], 'bt'); mark(F, s, 12.0, 12.9)
            F.box('plaster', s - 1.25, s + 1.25, 0, 0.1, 6.9, 11.5, dim(H['wall'], 1.04), 'b')
        elif i[0] == 'bay': bay(t, h, i[1], i[2], gy, H, seed + 3, lit)
    if plain is None: foot(F, 1.2)
    run = [0.0, *[x for q in skip for x in q], F.L]
    for s0, s1 in zip(run[::2], run[1::2]): F.mould(s0, s1, e - 0.62, [(0.0, 0.0), (0.2, 0.05), (0.24, 0.24), (0.42, 0.34), (0.42, 0.52), (0.5, 0.56), (0.5, 0.66), (0.0, 0.68)], dim(H['trim'], 1.05), ends=False)
    for p in pipes: F.pipe(X(p), gy + 0.1, e - 0.3, 0x9aa6ac, 0.07, 0.34)
    F.done(ends='', cap=False)
    return F


def bay(t, h, v0, v1, gy, H, seed, lit):
    """The bay in the middle of a long side: a low gable, a wide window over the doors, a tall arched niche to each side."""
    W = H['W']; a, b = sorted((v0, v1), reverse=h > 0); L = abs(v1 - v0); m = L / 2; p = 0.6
    F = t.front((h * W, a), (h * W, b), [(0, 14.35), (m, 15.55), (L, 14.35)], gy - 0.7, H['trim'], proud=p, yg=lambda s: gy, foot=0.94, seed=seed, lit=0.8); w = 2.9
    o = F.cut(m, w, gy + 0.05, gy + 2.75, depth=0.6); F.glaze(o, 0.6, lit=True, curtain=False); sash(F, o, 6, 4, tx=(2, 4), ty=(3,), fw=0.12); stencil(F, m, w, 8.55, 11.6, nx=6, ny=6, lit=True, depth=0.4)
    F.box('stone', m - w / 2 - 0.4, m + w / 2 + 0.4, 0, 1.3, gy + 2.95, gy + 3.12, 0xc9d3d6, ''); foot(F, 1.2, p=0.12)
    for s in (-1, 1):
        F.box('plaster', m + s * 2.35 - 0.45, m + s * 2.35 + 0.45, 0, 0.2, gy - 0.5, 12.9, dim(H['trim'], 1.03), 'bt'); c = m + s * (2.8 + (m - 2.8) / 2); q = F.cut(c, 2.2, 6.9, 12.1, 'round', 1.1, 0.28); F.pane(q, q['s0'], q['s1'], 6.9, 12.1, 0.28, dim(H['wall'], 1.04), 'plaster')
        F.lantern(m + s * 2.35, 8.3)
    F.mould(0, L, 12.95, [(0.0, 0.0), (0.16, 0.05), (0.2, 0.24), (0.4, 0.36), (0.4, 0.54), (0.5, 0.6), (0.5, 0.72), (0.0, 0.76)], dim(H['trim'], 1.06))
    F.copings(dim(H['trim'], 1.05), 0.16, 0.14, -0.4); F.done()
    x0, x1 = sorted((h * (W + p), h * (W - 2.6))); t.face('paint', [(h * (W + p - 0.2), v0, 14.3), (h * (W + p - 0.2), (v0 + v1) / 2, 15.5), (h * (W - 2.6), (v0 + v1) / 2, 15.5), (h * (W - 2.6), v0, 14.3)], H['sheet'], (0, -1 if v1 > v0 else 1, 4))
    t.face('paint', [(h * (W + p - 0.2), v1, 14.3), (h * (W + p - 0.2), (v0 + v1) / 2, 15.5), (h * (W - 2.6), (v0 + v1) / 2, 15.5), (h * (W - 2.6), v1, 14.3)], H['sheet'], (0, 1 if v1 > v0 else -1, 4))


def roof(t, v0, v1, H=HALL, lights=(), vent=None, seam=1.15, under=None):
    """The hangar's roof from v0 to v1 in standing-seam steel. lights: (side, v from, v to, panes) skylights on its steep slopes; vent: (half its width, its top) along the ridge."""
    R = H['roof']; prof = [(-x, y) for x, y in R[:-1]] + [(x, y) for x, y in R[::-1]]; c = H['roofc']; n = len(R) - 1
    vault(t, 'paint', (0, v0), (0, v1), [(-o, y) for o, y in prof[::-1]], [dim(c, k) for k in (0.92, 1.0, 1.03, 1.06, 1.06, 1.03, 1.0, 0.92)][:2 * n], sharp=0.97, long=5.5)
    f = t.small(); late = Turn(late_of(t.fine), t.o, t.a); m = round((v1 - v0) / seam)
    for i in range(1, m):                                                              # (the seams: a thin fold each, near only)
        v = v0 + (v1 - v0) * i / m
        for (a, y0), (b, y1) in zip(prof, prof[1:]):
            l = math.hypot(b - a, y1 - y0); up = (-(y1 - y0) / l * 0.06, (b - a) / l * 0.06)
            for g in (-1, 1): late.face('paint', [(a, v + g * 0.035, y0), (b, v + g * 0.035, y1), (b + up[0], v, y1 + up[1]), (a + up[0], v, y0 + up[1])], dim(c, 1.08 if g < 0 else 0.9), (up[0], g * 0.05, up[1]))
    if vent:
        w, yt = vent; y = H['roof'][-1][1] - 0.12; t.box('paint', -w, w, v0 + 0.6, v1 - 0.6, y - 0.4, yt - 0.25, dim(c, 0.8), 'bt')
        for g in (-1, 1): t.face('paint', [(g * (w + 0.25), v0 + 0.4, yt - 0.3), (g * (w + 0.25), v1 - 0.4, yt - 0.3), (0, v1 - 0.4, yt), (0, v0 + 0.4, yt)], dim(c, 1.05), (g * 0.2, 0, 1))
    else: t.box('paint', -0.45, 0.45, v0, v1, H['roof'][-1][1] - 0.05, H['roof'][-1][1] + 0.12, dim(c, 1.06), 'b')
    (a, y0), (b, y1) = R[1], R[2]; l = math.hypot(b - a, y1 - y0); nx, ny = (y1 - y0) / l, (a - b) / l
    for s, va, vb, k in lights:
        q = lambda e, v, o: (s * (a + (b - a) * e + nx * o), v, y0 + (y1 - y0) * e + ny * o); e0, e1 = 0.30, 0.86; out = (s * nx, 0, ny)
        t.face('glass', [q(e0, va, 0.1), q(e0, vb, 0.1), q(e1, vb, 0.1), q(e1, va, 0.1)], 0x6d8292, out)
        for e, w in ((e0, -1), (e1, 1)): t.face('paint', [q(e, va, 0.0), q(e, vb, 0.0), q(e, vb, 0.16), q(e, va, 0.16)], dim(c, 0.8), (s * (b - a) * w, 0, (y1 - y0) * w))
        G = f if k > 1 else t
        for i in range(k + 1):
            v = va + (vb - va) * i / k; r = 0.07 if i in (0, k) else 0.04; (t if i in (0, k) else f).face('paint', [q(e0, v - r, 0.16), q(e0, v + r, 0.16), q(e1, v + r, 0.16), q(e1, v - r, 0.16)], 0xe4e8e8, out)
        for e in (e0, e1): f.face('paint', [q(e - 0.012, va, 0.17), q(e - 0.012, vb, 0.17), q(e + 0.012, vb, 0.17), q(e + 0.012, va, 0.17)], 0xe4e8e8, out)


def house(t, a, b, gy, seed=1, top=13.4, peak=15.1, arch=True, col=PALE, doors=True):
    """The front of one of the low houses between the halls: pale plaster, a middle that stands out under a curved gable with a tall round-headed window over the doors,
    pairs of windows above and shop windows below to both sides."""
    F = t.front(a, b, top, gy - 0.7, col, proud=0.0, yg=lambda s: gy, foot=0.95, seed=seed, lit=0.35); L = F.L; m = L / 2; w = 3.35; trim = dim(col, 1.05); n = 10; rise = peak - top - 0.75
    G = t.front(F_(t, a, b, m - w, 0), F_(t, a, b, m + w, 0), [(0, top + 0.25), (0.9, top + 0.25), (0.91, top + 0.75), *[(0.91 + (2 * w - 1.82) * i / n, top + 0.75 + rise * math.sin(math.pi * i / n) ** 0.8) for i in range(1, n)], (2 * w - 0.91, top + 0.75), (2 * w - 0.9, top + 0.25), (2 * w, top + 0.25)], gy - 0.7, col, proud=0.4, yg=lambda s: gy, foot=0.95, seed=seed + 1, lit=0.7)
    o = G.cut(w, 3.5, 9.0, 12.95, 'round', 1.75, 0.35); G.glaze(o, 0.35, tone=GLASS, lit=False, curtain=False); G.casing(o, 0.26, trim, 0.09); G.bars(o, 0.35, 0.25, FRAME, [(w + x, 0.1 if abs(x) > 0.5 else 0.045) for x in (-0.875, 0.0, 0.875)], [(10.1, 0.045), (11.2, 0.12), (12.1, 0.045)], 0.1)
    G.box('stone', w - 2.1, w + 2.1, 0, 0.16, 8.75, 8.98, trim, ''); q = G.cut(w, 2.8, gy + 0.05, gy + 2.7, depth=0.45); G.glaze(q, 0.45, lit=True, curtain=False); sash(G, q, 4, 4, tx=(1, 2, 3), ty=(3,), fw=0.12)
    G.box('sheet', w - 1.8, w + 1.8, 0, 1.2, gy + 2.95, gy + 3.03, 0xbfd2d4, ''); foot(G, 0.8, 0.08, 0xb9b0a8); G.copings(dim(trim, 1.02), 0.14, 0.1, -0.4); G.done(rows=[8.7])
    side_ = m - w; k = max(1, round(side_ / 2.6))
    for h in (-1, 1):
        for i in range(k):
            s = m + h * (w + side_ * (i + 0.5) / k); d = side_ / k
            stencil(F, s, min(1.75, d - 0.7), 9.5, 11.6, nx=4, ny=4); near(F).box('plaster', s - d / 2 + 0.03, s - d / 2 + 0.33, 0, 0.12, gy + 0.8, top - 0.75, trim, 'bt')
            o = F.cut(s, min(2.0, d - 0.55), gy + 0.75, gy + 3.0, depth=0.3); F.glaze(o, 0.3, lit=F.rnd.random() < 0.6, curtain=False); sash(F, o, 2, 2, tx=(1,), ty=(1,))
    for s0, s1 in ((0, m - w), (m + w, L)): F.string(s0, s1, 8.75, trim); F.cornice(s0, s1, top - 0.62, trim, 0.42, 0.36, ends=False)
    foot(F, 0.8, 0.08, 0xb9b0a8); F.done(); return F


def late_of(k):
    """A kit beside k for what is laid on at the end: thin things that would throw a broad shade over the corner of the big face they lie on."""
    if not hasattr(k, 'late'): k.late = Kit(k.y0)
    return k.late


def finish(S, K, reach=1.6, rays=24, strength=0.62, own=()):
    """The shade where shapes meet, each model with its fine one, and the files. own: models that stand in nobody else's shade."""
    for n, k in K.items():
        if n in own: k.shade(1.4, 16, 0.55)
        elif n.endswith('fine'): k.shade(0.6, 10, 0.55, others=[K[n[:-4]]] if n[:-4] in K else [])
        else: k.shade(reach, rays, strength, others=[K[n + 'fine']] if n + 'fine' in K else [])
    for k in K.values():
        if hasattr(k, 'late'): k.f += k.late.f
    S.save({n: k for n, k in K.items() if k.f})


# ---------------------------------------------------------------- the market: stalls under their awnings, crates of fruit
FRUIT = (0xf08a3c, 0xe0523f, 0xf2c94a, 0xa9c65a, 0xf6b04a, 0xc6433c, 0x8d5a8c, 0xf3e08a, 0x6fa85a)
AWN = (0x8fd0c4, 0xf2a99a, 0xf6d58a, 0xa9c8ea, 0xbfe0b0, 0xe7b7d6)
CRATE, TABLE = 0xd8b98a, 0x7f9a8c


def heap(t, u, v, w, d, y, col, tilt=0.0, seed=0, part='plaster', n=4, m=3):
    """A crate of fruit seen from a car: its low sides, and n by m of them on a bed of their own shade, each four faces that share a ball's roundness.
    tilt: how much higher it stands at the back (+v)."""
    hold(0.35); r = random.Random(seed * 7 + 1); h = 0.15; Y = lambda b: y + tilt * (b / d + 0.5)
    for a0, b0, a1, b1, o in ((-w / 2, -d / 2, w / 2, -d / 2, (0, -1, 0)), (-w / 2, d / 2, -w / 2, -d / 2, (-1, 0, 0)), (w / 2, -d / 2, w / 2, d / 2, (1, 0, 0))):
        t.face('wood', [(u + a0, v + b0, Y(b0)), (u + a1, v + b1, Y(b1)), (u + a1, v + b1, Y(b1) + h), (u + a0, v + b0, Y(b0) + h)], CRATE, o)
    q = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]; t.face(part, [(u + a, v + b, Y(b) + h * 0.72) for a, b in q], dim(col, 0.62), (0, 0, 1)); a, b = w * 0.96 / n / 2, d * 0.96 / m / 2; z = min(a, b) * 1.15
    for i in range(n):
        for j in range(m):
            x, k = -w * 0.48 + a * (2 * i + 1), -d * 0.48 + b * (2 * j + 1); c = [soft(dim(col, r.uniform(0.86, 1.1)))] * 3; e = r.uniform(0.0, 0.05); C = (*t.P(u + x, v + k), Y(k) + h * 0.8 + z + e); R = [(x - a, k - b), (x + a, k - b), (x + a, k + b), (x - a, k + b)]
            R = [((*t.P(u + p, v + g), Y(g) + h * 0.72 + e), t.D(((p - x) / a, (g - k) / b, 0.35))) for p, g in R]
            for f in range(4): p, g = R[f], R[(f + 1) % 4]; t.k._smooth(part, [p[0], g[0], C], [p[1], g[1], (0, 0, 1)], c)
    hold(1.0)


def bunch(t, u, v, y, col, r=0.2, h=0.55, seed=0, pot=0x9fb2b8):
    """Flowers in a bucket: nine blossoms, each four faces that share a ball's roundness, over their green."""
    hold(0.4); R = random.Random(seed * 5 + 2); t.lathe('plaster', u, v, [(r * 0.55, y), (r * 0.8, y + h * 0.5)], pot, 6, cap=False); t.lathe('plaster', u, v, [(r * 0.75, y + h * 0.45), (r * 1.25, y + h * 0.78), (0.0, y + h * 1.05)], 0x6f9f5c, 6)
    for i in range(9):
        a = 2.4 * i + R.uniform(-0.3, 0.3); e = r * 1.1 * math.sqrt(i / 8); x, z, k = u + e * math.cos(a), v + e * math.sin(a), y + h * (1.1 - 0.42 * i / 8); q = r * 0.42; c = [soft(dim(col, R.uniform(0.85, 1.12)) if R.random() < 0.8 else 0xfff2d8)] * 3; L = (math.cos(a) * i / 8, math.sin(a) * i / 8)
        P = [((*t.P(x + q * sx, z + q * sz), k - q * 0.3), t.D((sx + L[0], sz + L[1], 0.3))) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; C = (*t.P(x + L[0] * q * 0.5, z + L[1] * q * 0.5), k + q * 0.8)
        for f in range(4): p, g = P[f], P[(f + 1) % 4]; t.k._smooth('plaster', [p[0], g[0], C], [p[1], g[1], (0, 0, 1)], c)
    hold(1.0)


def table(t, u, v, w, d, y, seed=0, flowers=False, legs=True):
    """A sloping counter of crates, its front to -v."""
    r = random.Random(seed); t.box('wood', u - w / 2, u + w / 2, v - d / 2, v + d / 2, y + 0.62, y + 0.7, TABLE, ''); t.box('sheet', u - w / 2, u + w / 2, v - d / 2 + 0.02, v - d / 2 + 0.03, y + 0.12, y + 0.62, dim(r.choice(AWN), 0.95), 'tbwes')
    n = max(2, round(w / 0.72)); rows = 2 if d > 0.95 else 1; F = t.small()
    for i in range(n):
        for j in range(rows):
            x, z = u - w / 2 + w * (i + 0.5) / n, v - d / 2 + d * (j + 0.5) / rows
            if flowers: bunch(F, x, z, y + 0.7 + 0.12 * j, r.choice((0xf0a0b4, 0xf6d26a, 0xffffff, 0xd98acb, 0xf08a6c, 0xb9a0e4)), 0.2, 0.55, i)
            else: heap(F, x, z, w / n * 0.94, d / rows * 0.94, y + 0.72 + 0.16 * j, r.choice(FRUIT), 0.14, seed * 31 + i * 5 + j)


def canopy(t, u0, u1, v0, v1, y0, y1, col, part='sheet', post=0x5f7a70, foot=5.4, every=3.2, rib=True, val=0.0):
    """A lean-to of corrugated sheet on thin posts, y0 high at v0 and y1 at v1."""
    n = max(1, round((u1 - u0) / 1.6))
    for i in range(n):
        a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n; c = dim(col, 0.95 + 0.1 * (i % 2)); t.face(part, [(a, v0, y0), (b, v0, y0), (b, v1, y1), (a, v1, y1)], c, (0, (y0 - y1) / (abs(v1 - v0) or 1) * (1 if v1 > v0 else -1), 1))
        if val: t.face(part, [(a, v0, y0), (b, v0, y0), (b, v0, y0 - val), (a, v0, y0 - val)], dim(c, 0.95), (0, -1 if v0 < v1 else 1, 0))
    m = max(1, round((u1 - u0) / every))
    for i in range(m + 1):
        u = u0 + 0.1 + (u1 - u0 - 0.2) * i / m
        for v, y in ((v0 + 0.12 * (1 if v1 > v0 else -1), y0), (v1 - 0.12 * (1 if v1 > v0 else -1), y1)): t.box('metal', u - 0.035, u + 0.035, v - 0.035, v + 0.035, foot, y, post, 'bt')


def umbrella(t, u, v, y, r, col, h=2.35, deg=0.0, n=4):
    """A square (or eight-sided) market umbrella with its hanging edge."""
    a0 = math.radians(deg) + math.pi / n; P = [(u + r * math.cos(a0 + 2 * math.pi * i / n), v + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]
    for i in range(n):
        p, q = P[i], P[(i + 1) % n]; o = ((p[0] + q[0]) / 2 - u, (p[1] + q[1]) / 2 - v); c = dim(col, 0.93 + 0.12 * (i % 2)); t.face('sheet', [(*p, y + h), (*q, y + h), (u, v, y + h + r * 0.36)], c, (o[0], o[1], r * 2)); t.face('sheet', [(*p, y + h), (*q, y + h), (*q, y + h - 0.2), (*p, y + h - 0.2)], dim(c, 0.94), (o[0], o[1], 0))
    t.box('metal', u - 0.03, u + 0.03, v - 0.03, v + 0.03, y, y + h + r * 0.3, 0xd9dcd8, 'bt')
