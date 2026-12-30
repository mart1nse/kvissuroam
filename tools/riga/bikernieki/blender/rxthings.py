"""What stands singly beside Biķernieki's rallycross track (Martin, 27 Dec 2026: "go frame by frame in the videos and build everythign with high
detail in blender"), as his three recordings and street photographs show it; every word on them is made up (rx/banners.py):

    /path/to/python-with-bpy tools/riga/bikernieki/blender/rxthings.py        -> public/data/riga/bake/bikrxthings.bin

    rxarm        the start's lamps on an arm out over the road from the pit side      rxtent, rxtentw   tents of 3 m, red and white
    rxcage       a marshal's cage of tube and mesh, empty                             rxhut             a marshals' cabin
    rxwire       a concrete pole with a striped sleeve over its foot                  rxjump            the board before the jump
    rxsplit      the dark block with a white diamond where the lanes part             rxflex            a post that bends, red and white
    rxwrap       a white bundle of tyres at a wall's end                              rxjet             the box that throws a flame at the jump
    rxlift       a camera's scissor lift, its platform empty                          rxbig             the big screen on its trailer
    rxflag1, 2   tall flags on bent poles                                             rxone .. rxfour   the grid's numbers
    rxlight      a marshals' lamp panel on a post                                     rxfinish          the board at the line

Each stands on its own foot, v = 0 its front, looking to -v. <name>far is the plain form."""
from rxwalls import *
from rxwalls import cloth, printed, rod, uvs
from rxbank import rxwrap
from dress import *
from dress import OWN, bagof, card, dress, front, pipe, put, skin, slab, tint
from rxwalls import CELLS
POLE, DARK, WHITEP = 0xb9bec2, 0x33343c, 0xe9e8e3


def pic(k, name, u0, u1, y0, y1, v=0.0, part='rxprint', g=0xf2f2f2):
    k.face(part, [(u0, v, y0), (u1, v, y0), (u1, v, y1), (u0, v, y1)], g, FRONT, uv=[uvs(name, 1, 0), uvs(name, 0, 0), uvs(name, 0, 1), uvs(name, 1, 1)])


def done(k, near, reach=0.5, strength=0.5): return dress(shaded(k, reach=reach, strength=strength)) if near else k
def tubes(k, l, r, col, near): [pipe(k, list(p), r, col, 'zinc', 6) if near else rod(k, 'paint', list(p), r, [col] * len(p), n=3) for p in l]


def wheel(k, u, v, r, wide, near):
    """A wheel that stands across v: tread, two flanks, a pale rim."""
    n = 12 if near else 6; P = [(u + r * math.cos(2 * math.pi * i / n), r + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for (a, y0), (b, y1) in zip(P, P[1:] + P[:1]): k.face('paint', [(a, v - wide / 2, y0), (b, v - wide / 2, y1), (b, v + wide / 2, y1), (a, v + wide / 2, y0)], RUBBER, ((a + b) / 2 - u, 0, (y0 + y1) / 2 - r))
    for s in (-1, 1):
        k.face('paint', [(a, v + s * wide / 2, y) for a, y in P], dim(RUBBER, 1.15), (0, s, 0))
        if near: k.face('paint', [(u + (a - u) * 0.55, v + s * (wide / 2 + 0.01), r + (y - r) * 0.55) for a, y in P], 0xb9bcbd, (0, s, 0))


def rxarm(near=True):
    k = Kit(); H, A = 5.35, 7.4
    k.box('concrete', -0.55, 0.55, -0.55, 0.55, -0.1, 0.42, 0xb7b4ab)
    for u, v in ((-0.18, -0.18), (0.18, -0.18), (0, 0.2)): tubes(k, [((u, v, 0.4), (u, v, H + 0.2))], 0.035, POLE, near)
    for u, y in ((-0.18, H + 0.2), (-0.18, H - 0.18)): tubes(k, [((u, 0, y), (-A, 0, y))], 0.03, POLE, near)
    if near:
        for i in range(12): y = 0.5 + i * 0.4; tubes(k, [((-0.18, -0.18, y), (0.18, -0.18, y + 0.4)), ((0.18, -0.18, y), (0, 0.2, y + 0.4))], 0.012, POLE, False)
        for i in range(17): u = -0.18 - i * 0.42; tubes(k, [((u, 0, H + 0.2), (u - 0.42, 0, H - 0.18)) if i % 2 else ((u, 0, H - 0.18), (u - 0.42, 0, H + 0.2))], 0.011, POLE, False)
        tubes(k, [((0.1, 0.1, H + 0.9), (-3.4, 0, H + 0.2))], 0.008, STEEL, False); tubes(k, [((0, 0.0, H), (0.1, 0.1, H + 0.95))], 0.03, POLE, True)
    for c in (-3.0, -6.4):                                       # two boxes of lamps, one before each half of the grid
        k.box('paint', c - 0.75, c + 0.75, 0.02, 0.16, H - 0.98, H - 0.22, DARK)
        for j in range(3):
            y = H - 0.42 - 0.2 * j; col = (0xd8453f, 0xd8453f, 0x5fd08a)[j]
            for i in range(5):
                u = c - 0.56 + 0.28 * i
                if near: disc(k, 'paint', u, 0.014, y, 0.095, 0x1d1d22, 10); disc(k, 'glow', u, 0.004, y, 0.07, col if j < 2 else 0x24523a, 10)
                else: k.face('glow', [(u - 0.06, 0.004, y - 0.06), (u + 0.06, 0.004, y - 0.06), (u + 0.06, 0.004, y + 0.06), (u - 0.06, 0.004, y + 0.06)], col if j < 2 else 0x24523a, FRONT)
    return done(k, near)


def tent(col, near, letters):
    """A folding tent of 3 m: its cloth strained over a peak and four corners, slack in between; under it the scissors that open it, a table, crates."""
    k = Kit(); S, E, T = 1.5, 2.02, 3.02; ALU = 0xd3d5d4; m = 6 if near else 2; red = tint('roof', col); eave = S + 0.05
    C = [(-eave, S - eave), (eave, S - eave), (eave, S + eave), (-eave, S + eave)]
    for i in range(4):
        a, b = C[i], C[(i + 1) % 4]; o = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - S, 1.4)
        def P(p, t, dy=0.0):                                     # (p along the eave, t up to the peak)
            q = p * 2 - 1; f = 1 - t; x, z = (a[0] * (1 - p) + b[0] * p) * f, S + ((a[1] - S) * (1 - p) + (b[1] - S) * p) * f; sag = 0.085 * (1 - q * q) * math.sin(math.pi * min(1, t * 1.15) ** 0.8) * f ** 0.5
            return (x, z, E + (T - E) * (t ** 1.12) - sag - 0.035 * (1 - q * q) * f ** 6 + dy)
        skin(k, P, m, m, o, lambda p, t: cell('roof', 0.5 + (p - 0.5) * (1 - t), 1 - t), tuple(c * (0.95 + 0.03 * i) for c in red))
        if near: skin(k, lambda p, t: P(p, t, -0.03), m, m, tuple(-x for x in o), lambda p, t: cell('roof', 0.5 + (p - 0.5) * (1 - t), 1 - t), tuple(c * 0.62 for c in red))        # (from under: the sun comes through it)
        out = (o[0] / S, o[1] / S); printed = letters and i % 2 == 0; r = S * 2 * 0.95
        def V(p, t): q = 0.012 * math.sin(p * 23 + i) * t + 0.03 * t * math.sin(p * 3.14); x, z, y = P(p, 0); return (x + out[0] * q, z + out[1] * q, y - (0.31 + 0.008 * math.sin(p * 31 + 2 * i)) * t)
        skin(k, V, 10 if near else 2, 2 if near else 1, (*out, 0), (lambda p, t: cell('valance', 1 - p, t)) if printed else (lambda p, t: row('weave', p * 1.5 + i * 0.3, 0.1 + 0.4 * t)), OWN if printed else tuple(c * 0.92 for c in tint('weave', col)))
    for u in (-S, S):
        for v in (0, 2 * S):
            su, sv = (1 if u > 0 else -1), (1 if v > S else -1)
            if not near: k.box('paint', u - 0.02, u + 0.02, v - 0.02, v + 0.02, 0, E, ALU, skip='bt'); continue
            slab(k, 'zinc', u - 0.021, u + 0.021, v - 0.021, v + 0.021, 0.02, E, ALU, skip='bt'); slab(k, 'zinc', u - 0.028, u + 0.028, v - 0.028, v + 0.028, 0.35, 1.32, dim(ALU, 0.94)); slab(k, 'plastic', u - 0.037, u + 0.037, v - 0.037, v + 0.037, 1.30, 1.38, 0x3a3a42); slab(k, 'plastic', u - 0.04, u + 0.04, v - 0.04, v + 0.04, E - 0.07, E - 0.01, 0x3a3a42)
            p = 0.13; card(k, 'foot', (u - p, v - p, 0.03), (u + p, v - p, 0.03), (u + p, v + p, 0.03), (u - p, v + p, 0.03), UP, 0x9c9a98); bagof(k, u - su * 0.05, v + sv * 0.03, 0.02, 0.50, 0.26, 0.13, 0.3 * su * sv); (su > 0) and bagof(k, u - su * 0.03, v - sv * 0.02, 0.13, 0.44, 0.24, 0.11, 1.2)
            pipe(k, [(u + su * 0.05, v + sv * 0.05, E - 0.02), (u + su * 0.62, v + sv * 0.62, 0.0)], 0.007, 0xe9e2d2, 'weave', 3); k.box('paint', u + su * 0.62 - 0.012, u + su * 0.62 + 0.012, v + sv * 0.62 - 0.012, v + sv * 0.62 + 0.012, 0, 0.09, STEEL)
    if near:
        Y0, Y1 = 1.60, E - 0.05                                   # the scissors: two crosses a side
        for i in range(4):
            a, b = [((-S, 0), (S, 0)), ((S, 0), (S, 2 * S)), ((S, 2 * S), (-S, 2 * S)), ((-S, 2 * S), (-S, 0))][i]
            for h in range(4):
                p, q = (tuple(a[j] + (b[j] - a[j]) * x / 4 for j in (0, 1)) for x in (h, h + 1))
                k.bar('paint', (*p, Y0), (*q, Y1), 0.012, 0.026, ALU); k.bar('paint', (*p, Y1), (*q, Y0), 0.012, 0.026, dim(ALU, 0.93))
        pipe(k, [(0, S, 2.1), (0, S, T - 0.03)], 0.02, ALU, 'zinc'); [k.bar('paint', (x * S, S + z * S, Y1), (0, S, 2.25), 0.012, 0.024, ALU) for x in (-1, 1) for z in (-1, 1)]
        # a table with a cloth, three crates, a can, a folding chair
        slab(k, 'plastic', -0.85, 0.85, 1.75, 2.4, 0.71, 0.745, 0xe4e1d8, skip=''); [tubes(k, [((u, 1.8, 0), (u, 2.33, 0.71)), ((u, 2.33, 0), (u, 1.8, 0.71))], 0.013, STEEL, True) for u in (-0.72, 0.72)]
        for u, v, y, c, w in ((-0.45, 1.8, 0, 0x4f9aa8, 0.6), (0.3, 1.86, 0, 0xd06a58, 0.6), (-0.4, 1.86, 0.745, 0xe0b850, 0.42)):
            h, d = (0.33, 0.4) if w > 0.5 else (0.22, 0.3); F = lambda a, b, o: card(k, 'crate', (*a, y), (*b, y), (*b, y + h), (*a, y + h), o, c); u0, u1 = u - w / 2, u + w / 2
            F((u1, v), (u0, v), FRONT); F((u0, v + d), (u1, v + d), BACK); F((u0, v), (u0, v + d), (-1, 0, 0)); F((u1, v + d), (u1, v), (1, 0, 0)); slab(k, 'plastic', u0, u1, v, v + d, y + h - 0.05, y + h - 0.04, dim(c, 0.55), skip='bwens')
        k.box('paint', 0.35, 0.5, 2.0, 2.3, 0.745, 1.12, 0xc9524c); pipe(k, [(0.42, 2.05, 1.12), (0.42, 2.08, 1.17), (0.42, 2.22, 1.17), (0.42, 2.25, 1.12)], 0.012, 0xc9524c, 'plastic', 4)
        for u in (0.62, 1.06): tubes(k, [((u, 0.95, 0), (u, 1.38, 0.86)), ((u, 1.36, 0), (u, 0.92, 0.46))], 0.012, 0x55565c, True)
        W = lambda a, b: row('weave', 0.2 + a * 0.2, 0.2 + 0.2 * b); skin(k, lambda a, b: (0.62 + 0.44 * a, 0.93 + 0.36 * b, 0.45 - 0.05 * math.sin(math.pi * a) - 0.04 * b), 4, 2, UP, W, tint('weave', 0x55a0a6)); skin(k, lambda a, b: (0.62 + 0.44 * a, 1.27 + 0.10 * b - 0.03 * math.sin(math.pi * a), 0.55 + 0.30 * b), 4, 2, FRONT, W, tint('weave', 0x55a0a6))
    return done(k, near, 0.7, 0.42)
def rxtent(near=True): return tent(0xc6494d, near, True)
def rxtentw(near=True): return tent(0xeceae4, near, False)


def rxcage(near=True):
    k = Kit(); W, D, H = 0.8, 1.2, 2.15; C = 0x9ba3a8
    for u in (-W, W):
        for v in (0, D): tubes(k, [((u, v, 0), (u, v, H))], 0.028, C, near)
    for y in (0.08, 1.05, H): tubes(k, [((-W, 0, y), (W, 0, y)), ((-W, D, y), (W, D, y)), ((-W, 0, y), (-W, D, y)), ((W, 0, y), (W, D, y))], 0.02, C, near)
    for a, b, n in (((-W, 0), (W, 0), FRONT), ((-W, 0), (-W, D), (-1, 0, 0)), ((W, 0), (W, D), (1, 0, 0))):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        for s in (1, -1): k.face('mesh', [(*a, 0.08), (*b, 0.08), (*b, H), (*a, H)], 0xb4bbbf, tuple(s * x for x in n), uv=[(0, 0.08), (L, 0.08), (L, H), (0, H)])
    k.box('sheet', -W - 0.12, W + 0.12, -0.18, D + 0.12, H, H + 0.04, 0xb8c0c4); k.box('wood', -W + 0.05, W - 0.05, 0.05, D - 0.05, 0.03, 0.08, WOOD)
    if near: k.box('paint', -0.28, 0.28, -0.03, -0.01, 1.15, 1.5, YELLOW); k.lathe('paint', 0.55, 0.85, [(0.0, 0.08), (0.09, 0.08), (0.09, 0.52), (0.03, 0.6), (0, 0.6)], 0xb8423f, 8)
    return done(k, near)


def rxhut(near=True):
    k = Kit(); W, D, H = 1.5, 2.2, 2.5; k.box('sheet', -W, W, 0, D, 0.18, H, lambda u, v, y: dim(0xe3e2dc, 0.8 + 0.2 * min(1, y / 0.8)), skip='b'); k.box('paint', -W - 0.08, W + 0.08, -0.12, D + 0.08, H, H + 0.09, 0xb9574f)
    for u in (-1.1, 1.1): k.box('concrete', u - 0.2, u + 0.2, 0.1, D - 0.1, -0.05, 0.19, CONC)
    k.box('paint', -1.25, 0.25, -0.03, 0.01, 1.05, 2.05, 0xf2f0ea); k.face('glass', [(-1.18, -0.035, 1.12), (0.18, -0.035, 1.12), (0.18, -0.035, 1.98), (-1.18, -0.035, 1.98)], 0x465468, FRONT)
    k.box('paint', 0.5, 1.25, -0.03, 0.01, 0.2, 2.1, 0xc9cbc9); pic(k, 'crest', 0.56, 1.19, 1.5, 1.87, -0.035) if near else None
    if near: k.box('paint', -0.52, -0.48, -0.045, -0.03, 1.12, 1.98, 0xf2f0ea); k.box('paint', 1.1, 1.17, -0.07, -0.03, 1.05, 1.09, STEEL); k.box('wood', 0.4, 1.35, -0.7, -0.05, 0, 0.17, WOOD); tubes(k, [((-1.35, 0.3, H), (-1.35, 0.3, H + 1.3))], 0.012, STEEL, False)
    return done(k, near, 0.6)


def rxwire(near=True):
    k = Kit(); H = 7.5; k.lathe('concrete', 0, 0, [(0.17, -0.1), (0.15, 2.6), (0.10, H), (0.0, H)], 0xb1aea6, 10 if near else 5); n, r = (12, 0.185) if near else (5, 0.19)
    for i in range(n):                                           # (the soft sleeve, slanted stripes)
        a, b = (2 * math.pi * j / n for j in (i, i + 1)); p, q = ((r * math.cos(t), r * math.sin(t)) for t in (a, b)); x0, y0, x1, y1 = CELLS['wire']; g = 0.05 + 0.4 * i / n, 0.05 + 0.4 * (i + 1) / n
        k.face('rxprint', [(*p, 0), (*q, 0), (*q, 2.4), (*p, 2.4)], 0xe6e6e6, (p[0] + q[0], p[1] + q[1], 0), uv=[uvs('wire', g[0], 0.02), uvs('wire', g[1], 0.02), uvs('wire', g[1], 0.98), uvs('wire', g[0], 0.98)])
    if near: k.box('paint', -0.6, 0.6, -0.05, 0.05, H - 0.35, H - 0.25, STEEL); [k.lathe('paint', u, 0, [(0.035, H - 0.25), (0.045, H - 0.15), (0.02, H - 0.08)], 0x7d6a5a, 6) for u in (-0.5, 0.5)]
    return done(k, near)


def sign(name, w, y0, y1, near, back=0x9a9ca0, legs=None):
    """A board of sheet metal with a rolled edge, clamped on two posts that stand in blocks, a prop behind each."""
    k = Kit(); pic(k, name, -w / 2, w / 2, y0, y1, -0.05); k.box('paint', -w / 2 - 0.012, w / 2 + 0.012, -0.046, -0.018, y0 - 0.012, y1 + 0.012, back, skip='' if near else 's')
    for u in legs or (-w / 2 + 0.12, w / 2 - 0.12):
        tubes(k, [((u, 0.03, 0), (u, 0.03, y1 + 0.03))], 0.024, POLE, near)
        if near:
            for y in (y0 + 0.12, y1 - 0.12): k.box('paint', u - 0.045, u + 0.045, -0.02, 0.062, y - 0.02, y + 0.02, 0x7e8086); k.box('paint', -w / 2, w / 2, -0.018, -0.002, y - 0.018, y + 0.018, 0xb0b2b4, skip='n')
            tubes(k, [((u, 0.04, y0 + 0.3), (u, 0.78, 0.1))], 0.018, POLE, True); slab(k, 'crete', u - 0.13, u + 0.13, 0.62, 0.96, 0, 0.13, 0xb0ada4); k.lathe('paint', u, 0.03, [(0.1, 0), (0.1, 0.012), (0.034, 0.016), (0.034, 0.09), (0.0, 0.09)], 0x8d8f94, 8); bagof(k, u + 0.02, 0.76, 0.12, 0.46, 0.25, 0.11, 0.2)
    return done(k, near)
def rxjump(near=True): return sign('crest', 1.7, 0.75, 1.75, near)
def rxfinish(near=True): return sign('finish', 3.4, 0.9, 1.96, near)
def rxone(near=True): return sign('one', 0.8, 0.5, 1.0, near, legs=(0,))
def rxtwo(near=True): return sign('two', 0.8, 0.5, 1.0, near, legs=(0,))
def rxthree(near=True): return sign('three', 0.8, 0.5, 1.0, near, legs=(0,))
def rxfour(near=True): return sign('four', 0.8, 0.5, 1.0, near, legs=(0,))


def rxsplit(near=True):
    k = block(1.2, 1.2, 1.2, 501, 0x4b4a55, lean=0.02, gap=0.0, slots=(), drips=2, chips=2, chip=0.05) if near else Kit()
    if not near: k.box('concrete', -0.6, 0.6, 0, 1.2, -0.05, 1.2, 0x4b4a55, skip='b')
    pic(k, 'split', -0.48, 0.48, 0.14, 1.10, -0.012); return shaded(k, ground=UNDER) if near else k


def rxflex(near=True):
    k = Kit(); n = 9 if near else 4
    if near: k.lathe('paint', 0, 0, [(0.15, 0), (0.145, 0.03), (0.075, 0.055), (0.05, 0.10), (0.0, 0.1)], 0x3a3a40, 12); dress(k, {'paint': 'plastic'}); pipe(k, [(0, 0, 0.06), (0, 0, 0.98)], 0.042, OWN, 'bands', n); k.lathe('paint', 0, 0, [(0.044, 0.98), (0.036, 1.01), (0.0, 1.02)], 0xf1efe9, n); return done(k, near, 0.3, 0.3)
    k.lathe('paint', 0, 0, [(0.13, 0), (0.05, 0.06)], 0x3a3a40, n)
    for i in range(5): y = 0.06 + 0.19 * i; k.lathe('paint', 0, 0, [(0.042, y), (0.042, y + 0.19)] + ([(0.0, y + 0.21)] if i == 4 else []), (0xd5524c, 0xf1efe9)[i % 2], n)
    return k


def rxjet(near=True):
    k = Kit(); k.box('paint', -0.42, 0.42, 0, 0.7, 0.03, 0.42, 0x6d6f78); k.box('paint', -0.45, 0.45, -0.02, 0.72, 0.42, 0.455, 0x85878f)
    if not near: k.lathe('paint', 0, 0.35, [(0.11, 0.46), (0.11, 0.62), (0.06, 0.7)], STEEL, 4); k.box('paint', -0.36, 0.36, -0.015, 0, 0.1, 0.3, YELLOW); return k
    front(k, 'box', -0.42, 0.42, 0.04, 0.415, -0.004); k.lathe('paint', 0, 0.35, [(0.16, 0.455), (0.16, 0.48), (0.12, 0.485), (0.12, 0.62), (0.085, 0.72), (0.075, 0.72), (0.09, 0.6), (0.0, 0.55)], 0x8f8d8c, 14, cap=False); [pipe(k, [(0.12 * math.cos(q), 0.35 + 0.12 * math.sin(q), 0.47), (0.16 * math.cos(q), 0.35 + 0.16 * math.sin(q), 0.74), (0.02 * math.cos(q), 0.35 + 0.02 * math.sin(q), 0.86)], 0.007, 0x77787c, 'zinc', 4) for q in (0.4, 1.97, 3.54, 5.11)]
    for u in (-0.36, 0.36): k.box('paint', u - 0.05, u + 0.05, 0.05, 0.65, 0, 0.03, 0x4a4a50)
    for u, v, c in ((0.74, 0.30, 0xd05a4c), (0.76, 0.62, 0x8fa4a8)):
        k.lathe('paint', u, v, [(0.12, 0), (0.135, 0.03), (0.14, 0.1), (0.14, 0.60), (0.12, 0.68), (0.05, 0.74), (0.035, 0.8), (0, 0.8)], c, 14); pipe(k, [(u + 0.085 * math.cos(q), v + 0.085 * math.sin(q), 0.86) for q in (0.2, 1.5, 2.8, 4.1, 5.4)], 0.012, c, 'metal', 5); [pipe(k, [(u + 0.085 * math.cos(q), v + 0.085 * math.sin(q), 0.70), (u + 0.085 * math.cos(q), v + 0.085 * math.sin(q), 0.86)], 0.01, c, 'metal', 4) for q in (0.2, 2.8, 5.0)]
    pipe(k, [(0.74, 0.30, 0.8), (0.66, 0.31, 0.83), (0.56, 0.34, 0.55), (0.55, 0.37, 0.2), (0.41, 0.4, 0.22)], 0.012, 0xd7693f, 'plastic', 6); return done(k, near, 0.4, 0.5)


def rxlift(near=True):
    k = Kit(); O = 0xd99a4a; H = 4.3; L = 1.15; k.box('paint', -1.2, 1.2, 0, 1.15, 0.28, 0.72, O)
    for u in (-0.85, 0.85):
        for v in (0.06, 1.09): wheel(k, u, v, 0.28, 0.2, near)
    n = 4; dy = (H - 0.75) / n
    for i in range(n):
        y0, y1 = 0.75 + dy * i, 0.75 + dy * (i + 1)
        for v in (0.18, 0.97): tubes(k, [((-L, v, y0), (L, v, y1)), ((L, v, y0), (-L, v, y1))], 0.04, dim(O, 0.9), near)
        if near: tubes(k, [((-L, 0.18, y0), (-L, 0.97, y0)), ((L, 0.18, y0), (L, 0.97, y0))], 0.025, STEEL, False)
    k.box('paint', -1.35, 1.35, -0.02, 1.17, H, H + 0.12, 0x8f9498)
    for u in (-1.33, -0.45, 0.45, 1.33):
        for v in (0, 1.15): tubes(k, [((u, v, H + 0.1), (u, v, H + 1.15))], 0.018, O, False)
    for y in (H + 0.6, H + 1.15): tubes(k, [((-1.33, v, y), (1.33, v, y)) for v in (0, 1.15)] + [((u, 0, y), (u, 1.15, y)) for u in (-1.33, 1.33)], 0.018, O, False)
    if near: tubes(k, [((0.2, 0.5, H + 0.1), (0.35, 0.45, H + 1.2)), ((0.5, 0.65, H + 0.1), (0.35, 0.45, H + 1.2)), ((0.55, 0.3, H + 0.1), (0.35, 0.45, H + 1.2))], 0.015, DARK, False); k.box('paint', 0.22, 0.48, 0.1, 0.62, H + 1.2, H + 1.42, DARK)
    return done(k, near)


def rxbig(near=True):
    k = Kit(); W, Y0, Y1 = 2.4, 1.15, 4.15; k.box('paint', -W - 0.1, W + 0.1, 0, 0.34, Y0 - 0.1, Y1 + 0.1, DARK); pic(k, 'screen', -W, W, Y0, Y1, -0.012, 'rxprintlit', 0xffffff)
    k.box('paint', -1.7, 1.7, 0.1, 1.9, 0.5, 0.78, 0x7f868c); k.box('paint', -1.0, 1.0, 0.7, 1.8, 0.78, 1.5, 0xd8d8d2); k.bar('paint', (-0.5, 0.5, 0.7), (-0.5, 0.5, 3.4), 0.18, 0.18, STEEL); k.bar('paint', (0.5, 0.5, 0.7), (0.5, 0.5, 3.4), 0.18, 0.18, STEEL)
    for u in (-1.1, 1.1): wheel(k, u, 1.05, 0.34, 0.22, near)
    for u in (-1.95, 1.95): k.bar('paint', (u, 0.3, 0.0), (u, 0.3, 0.7), 0.08, 0.08, STEEL); k.bar('paint', (u, 1.7, 0.0), (u, 1.7, 0.7), 0.08, 0.08, STEEL); k.bar('paint', (u, 0.3, 0.64), (u, 1.7, 0.64), 0.08, 0.08, STEEL)
    return done(k, near)


def feather(name, col, near):
    """A flag twice a man's height on a pole that bends over at its head, its cloth filled by a light wind; at its foot a cross of steel and a sandbag."""
    k = Kit(); Y0, B, Y1, R = 0.62, 3.05, 4.02, 0.74; px = lambda y: 0.0 if y < B else (R - 0.02) * (1 - math.sqrt(max(0.0, 1 - ((y - B) / (Y1 - B)) ** 2))); n = 18 if near else 7
    lean = lambda y: 0.10 * (y / Y1) ** 2                          # (the wind bends the pole a little too)
    def P(a, b): y = Y0 + (Y1 - Y0) * b; y = Y0 + (Y1 - Y0) * (1 - (1 - b) ** 1.25); x0 = px(y); u = x0 + (R - x0) * a; w = a * (R - x0) / R; return (u - 0.03 * w * math.sin(3 * b + 1), lean(y) + 0.10 * w * math.sin(5.2 * b + 2.2 * a + col) + 0.035 * w * math.sin(12.5 * b - 3 * a), y)
    def U(a, b): t = (1 - b) ** 1.25; return cell(name, a, t)
    # (read from the track: the pole stands at the reader's left, which is +u there)
    skin(k, lambda a, b: (-P(a, b)[0], *P(a, b)[1:]), 4 if near else 2, n, FRONT, U, OWN)
    ys = [0.05, 1.2, Y0 + 1.6, B] + [B + (Y1 - B) * math.sin(q * math.pi / 2 / (7 if near else 3)) for q in range(1, (7 if near else 3) + 1)]; pts = [(-px(y), lean(y), y) for y in ys]; rr = [0.021, 0.018, 0.015, 0.012] + [0.009] * (len(ys) - 4)
    if near: pipe(k, pts, rr, 0xdadcdb, 'plastic', 6)
    else: rod(k, 'paint', pts, rr, [0xdadcdb] * len(pts), n=3)
    if near:
        for q in range(4): c, s_ = math.cos(q * math.pi / 2 + 0.6), math.sin(q * math.pi / 2 + 0.6); k.bar('paint', (0.03 * c, 0.03 * s_, 0.05), (0.42 * c, 0.42 * s_, 0.018), 0.035, 0.012, 0x6f7076)
        k.lathe('paint', 0, 0, [(0.05, 0.02), (0.045, 0.09), (0.026, 0.1), (0.026, 0.3), (0.0, 0.3)], 0x6f7076, 8); bagof(k, 0.12, 0.02, 0.04, 0.5, 0.27, 0.12, 0.5); bagof(k, -0.14, -0.03, 0.04, 0.48, 0.26, 0.12, 0.8)
    else: k.box('concrete', -0.28, 0.28, -0.2, 0.2, 0, 0.12, 0xb5ac9c)
    return done(k, near, 0.5, 0.3)
def rxflag1(near=True): return feather('pink', 0.4, near)
def rxflag2(near=True): return feather('teal', 1.7, near)


def rxlight(near=True):
    k = Kit(); tubes(k, [((0, 0.10, 0), (0, 0.10, 2.52))], 0.035, POLE, near); w, h, y0 = 0.84, 0.63, 1.82; k.box('paint', -w / 2, w / 2, 0, 0.08, y0, y0 + h, 0x55555c, skip='n' if near else '')
    lamps = [(i, j) for j in range(1, 11, 3) for i in range(1, 15, 3)] if near else [(3, 3), (11, 3), (3, 8), (11, 8)]
    if near: front(k, 'panel', -w / 2, w / 2, y0, y0 + h, -0.001); k.box('paint', -w / 2 - 0.01, w / 2 + 0.01, -0.13, 0.08, y0 + h, y0 + h + 0.012, 0x4a4a50, skip='')
    for i, j in lamps:                                           # (one lens in nine burns; the rest are the picture's)
        u, y, r = w / 2 - w * (16 + 18 * (i + 0.5)) / 320, y0 + h - h * (12 + 18 * (j + 0.5)) / 240, 0.021 if near else 0.045
        k.face('glow', [(u + r * math.cos(q), -0.01, y + r * math.sin(q)) for q in (0.785, 2.356, 3.927, 5.498)], 0xf0c45e if (i + j) % 2 else 0xe8a84c, FRONT)
    if near:
        for y in (y0 + 0.1, y0 + h - 0.1): k.box('paint', -0.09, 0.09, 0.08, 0.145, y - 0.025, y + 0.025, 0x8d8f94)
        k.box('paint', -0.15, 0.15, 0.135, 0.33, 0.85, 1.35, 0xd8d6cf, skip='s'); card(k, 'door', (-0.15, 0.331, 0.85), (0.15, 0.331, 0.85), (0.15, 0.331, 1.35), (-0.15, 0.331, 1.35), BACK, 0xe0ded6)
        pipe(k, [(0.05, 0.14, 0.86), (0.07, 0.15, 0.4), (0.04, 0.2, 0.05), (0.3, 0.5, 0.02), (0.7, 0.62, 0.02)], 0.012, 0x3c3c42, 'plastic', 5); pipe(k, [(0, 0.14, 1.35), (0.03, 0.17, 1.6), (0, 0.10, y0 + 0.2)], 0.01, 0x3c3c42, 'plastic', 4)
        slab(k, 'crete', -0.34, 0.34, -0.2, 0.42, 0, 0.15, 0xb0ada4); k.lathe('paint', 0, 0.10, [(0.11, 0.15), (0.11, 0.165), (0.05, 0.17), (0.05, 0.28), (0.0, 0.28)], 0x8d8f94, 8); bagof(k, 0.17, 0.12, 0.14, 0.48, 0.27, 0.12, 1.4)
    return done(k, near)


def rxpole(near=True):
    """A post somebody drove in before the cloth and tied it to: its face stands 10 cm out of the wall, and that is
    what a car sliding along it catches on (src/world/riga/bikbays.js). It leans a little, its foot is trodden mud and a lump of concrete."""
    k = Kit(); R = 0.045; at = lambda y: (0.03 * (y - 0.5) - 0.012 * y * y, -0.055 - 0.012 * (y - 0.5))
    if not near:
        k.box('paint', -R, R, -0.1, -0.01, -0.1, 1.17, 0xb4b9bb, skip='b'); k.box('paint', -R - 0.004, R + 0.004, -0.104, -0.01, 0.84, 0.98, 0xc9695c, skip='b'); return done(k, near)
    pipe(k, [(*at(y), y) for y in (-0.15, 0.3, 0.75, 1.17)], R, 0xc3c7c8, 'zinc', 9, 0.3); u, v = at(1.17); k.lathe('paint', u, v, [(R + 0.003, 1.15), (R + 0.003, 1.172), (0.0, 1.185)], 0x4a4a50, 9)
    pipe(k, [(*at(y), y) for y in (0.84, 0.985)], R + 0.0035, OWN, 'bands', 9)                                 # tape wound round it once
    for y, d, col in ((0.24, 0.02, 0xd98a4a), (0.62, -0.03, 0x4f7f9c), (1.06, 0.015, 0xd98a4a)):              # straps, each pulled another way, over the pole into the cloth
        u, v = at(y); rim = [(u + (R + 0.004) * math.cos(a), v + (R + 0.004) * math.sin(a)) for a in [math.pi * (1 + j / 6) for j in range(7)]]
        path = [(-0.34, 0.02, y - 0.05 + d), (-0.2, -0.006, y - 0.02 + d)] + [(*p, y) for p in rim] + [(0.2, -0.006, y + 0.015 - d), (0.36, 0.02, y + 0.05 - d)]
        for (a, b) in zip(path, path[1:]):
            n = Vector((b[1] - a[1], a[0] - b[0], 0)).normalized(); w = 0.019
            k.face('paint', [(a[0], a[1], a[2] - w), (b[0], b[1], b[2] - w), (b[0], b[1], b[2] + w), (a[0], a[1], a[2] + w)], col, tuple(n if n[1] < 0 else -n))
        k.box('paint', u + 0.075, u + 0.15, -0.045, -0.012, y - 0.028 - d * 0.5, y + 0.03 - d * 0.5, 0x8d9296)         # its ratchet
    for (u0, v0, a, l) in ((0.02, -0.1, 0.4, 0.17), (-0.03, -0.09, -0.5, 0.12)): k.bar('paint', (u0, v0, 0.62), (u0 + l * math.sin(a), v0 - 0.012, 0.62 - l), 0.03, 0.003, 0x4f7f9c)   # loose ends
    k.lathe('concrete', 0.01, -0.06, [(0.24, -0.04), (0.2, 0.03), (0.12, 0.075), (0.045, 0.085)], 0x9b8b74, 11); return done(k, near, 0.35, 0.45)


THINGS = (rxarm, rxtent, rxtentw, rxcage, rxhut, rxwire, rxjump, rxfinish, rxone, rxtwo, rxthree, rxfour, rxsplit, rxflex, rxwrap, rxjet, rxlift, rxbig, rxflag1, rxflag2, rxlight, rxpole)
if __name__ == '__main__':
    bake('rxthings', {n: m for f in THINGS for n, m in ((f.__name__, f), (f.__name__ + 'far', lambda f=f: f(False)))})
