"""What stands out of a painted house front in Pärnu's preview (?city=parnu&fin=1), one page for the whole town: a window in
parts (its pane, its sash, its casing, sill and head), doors with their frames, lights and steps, eaves with their gutter,
cornices, belts, corner boards, downpipes, a plinth's drip, lamps and number plates, shop fronts and awnings.

    python tools/prn/blender/fronts.py [--nopack] [--keepao] [--flat]

The fronts themselves are the pictures the town already has (src/world/houseskin.js: colours and window places from Martin's
photos and the town's survey). src/world/prn/frontfine.js sets these parts on every window, door, belt and edge the painters
noted. A window's parts are made for an opening of 1.2 by 1.6 m, its lower left corner at 0,0,0, and laid to any size with
their frames kept as wide as they are; runs are 1 m long. All of it in the pages' light grey where the front gives the
colour (GREY, `tint` in blend.js), else in its own paint. Every shape is made here."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import bake_page, fbm, mix, rgb, sm, vn
from house import House, PI

GREY, TIN, IRON = 0xd6d5d3, 0x8f9498, 0x3c3e42
U = []


def H(*a, **k):
    h = House(*a, **k); U.append(h); return h


W, T = 1.2, 1.6


def coat(f):
    """Oil paint on joinery: an even coat with the brush's way in it, a little dirt in the corners, worn to grey wood here and
    there at the foot."""
    X, Y, sd = f.X + f.Z, f.Y + f.Z * 0.3, f.seed; tall = f.h > f.w; a, b = (Y, X) if tall else (X, Y)
    c = f.base * (1 + 0.05 * (fbm(X * 1.7, Y * 2.1, sd, 3) - 0.5) + 0.035 * (vn(a * 6, b * 160, sd + 1) - 0.5))[..., None]
    c = mix(c, c * rgb(0xb9b2aa), sm(0.45, 0.95, fbm(X * 5, Y * 5, sd + 2, 4)) * f.o.get('dirt', 0.35) * 0.45)
    low = sm(0.5, 0.0, f.Y) * f.o.get('mud', 0.0); n = fbm(a * 7, b * 38, sd + 5, 4) + 0.10 * low
    c = mix(c, rgb(0x8d857b) * (0.85 + 0.3 * vn(a * 9, b * 210, sd + 6))[..., None], sm(0.775, 0.79, n) * f.o.get('worn', 0.5))
    c = mix(c, c * rgb(0x9d9286), np.clip(sm(0.25, 0.0, f.Y) * low, 0, 0.5)); f.r = 0.5
    return c, np.zeros(X.shape)
kit.PAINT['coat'] = coat; kit.ROUGH['coat'] = 0.5
po = dict(chips=0.8, dirt=0.35, mud=0.0, top=T)

# ---- panes: a dark room behind each, curtains, a blind, a plant on the sill (a sheet 1.2 by 1.6)
PANES = [dict(curtain=1, n=0), dict(curtain=1, n=1), dict(curtain=1, n=2), dict(curtain=0, n=3), dict(curtain=0, n=4), dict(curtain=1, n=5)]
for k, q in enumerate(PANES):
    h = H(f'pane{k}', 11 + k); h.grid('pane', [[(0, 0, 0.0), (W, 0, 0.0)], [(0, T, 0.0), (W, T, 0.0)]], 0xffffff, (0, 0, 1), o=dict(win=q), dens=0.8)


def litpane(f):
    """A window with its lamp on: a warm blind, brighter towards the lamp, the curtains at its sides against it."""
    S, T_ = f.S / f.w, f.T / f.h; c = mix(rgb(0xd9a660), rgb(0xffe9bd), sm(0.95, 0.1, np.hypot((S - 0.55) * 1.1, (T_ - 0.62) * 0.8)))
    e = np.minimum(S, 1 - S); c = mix(c, rgb(0xc98f55) * (0.8 + 0.2 * np.sin(f.S * 70))[..., None], sm(0.20, 0.17, e + 0.02 * np.sin(T_ * 6)) * 0.8)
    c = mix(c, rgb(0x6b4a35), sm(0.05, 0.03, np.abs(S - 0.3)) * sm(0.24, 0.22, T_) * 0.7); f.r = 0.12
    return c, np.zeros(S.shape)
kit.PAINT['litpane'] = litpane; kit.ROUGH['litpane'] = 0.12
h = H('panel', 19); h.grid('litpane', [[(0, 0, 0.0), (W, 0, 0.0)], [(0, T, 0.0), (W, T, 0.0)]], 0xffffff, (0, 0, 1), dens=0.7)


def shopin(f):
    """A shop window: the street's light in its top, shelves and lamps behind, half seen."""
    S, T_ = f.S / max(f.w, 1e-6), f.T / max(f.h, 1e-6); sd = f.seed
    c = mix(rgb(0x39434d), rgb(0x7f93a4), sm(0.35, 1.0, T_)); i = np.floor(S * 7); n = kit._lat(i, i * 0 + 3, sd); hi = 0.22 + 0.34 * n
    box = (T_ < hi) * sm(0.02, 0.06, np.abs(S * 7 - i - 0.5) * -1 + 0.46)
    cols = np.stack([np.choose(np.floor(kit._lat(i, i * 0 + 5, sd) * 4.99).astype(int), [rgb(q)[j] for q in (0x7d6a63, 0x8f8577, 0x5e6f78, 0x957a7e, 0x70705f)]) for j in range(3)], -1)
    c = mix(c, cols * (0.7 + 0.3 * vn(S * 40, T_ * 30, sd))[..., None], np.clip(box, 0, 1) * 0.75)
    for x in (0.2, 0.5, 0.8): d = np.hypot((S - x) * 2.2, T_ - 0.84); c = mix(c, rgb(0xffe2b0), sm(0.09, 0.02, d) * 0.9); c = mix(c, c * 1.35, sm(0.5, 0.0, d) * 0.4)
    c = mix(c, rgb(0xcfd6e2), sm(0.07, 0.0, np.abs(np.mod(S * 1.2 - T_ * 0.5 + 0.17 * sd, 1.0) - 0.5)) * 0.18); f.r = 0.07
    return c, np.zeros(S.shape)
kit.PAINT['shopin'] = shopin; kit.ROUGH['shopin'] = 0.07
for k in range(3):
    h = H(f'shop{k}', 21 + k * 3); h.grid('shopin', [[(0, 0, 0.0), (2.4, 0, 0.0)], [(0, 2.2, 0.0), (2.4, 2.2, 0.0)]], 0xffffff, (0, 0, 1), dens=0.55)


# ---- sashes: the frame and its bars, standing 5 cm before the pane
def sash(name, seed, fw=0.065, mull=(), trans=(), low=(), thin=(), dens=0.8):
    """mull: whole uprights; low: uprights under the lowest crossbar; trans: crossbars; thin: (x0, x1, y0, y1) glazing bars."""
    h = H(name, seed, dens=dens); z = 0.05
    def b(x0, x1, y0, y1, front=z, skip='b', lo=None): h.box('coat', x0, x1, y0, y1, 0.0, front, GREY, skip=skip, lo=lo, o=po)
    b(0, fw, 0, T, skip='bdul', lo='front'); b(W - fw, W, 0, T, skip='bdur', lo='front'); b(fw, W - fw, 0, fw, skip='bdlr', lo='front'); b(fw, W - fw, T - fw, T, skip='bulr', lo='front')
    top = trans[0] if trans else T
    for x in mull: b(x - 0.05, x + 0.05, fw, T - fw, z + 0.012, skip='bdu', lo='front'); b(x - 0.018, x + 0.018, fw, T - fw, z + 0.024, skip='bdu')
    for x in low: b(x - 0.05, x + 0.05, fw, top, z + 0.012, skip='bdu', lo='front'); b(x - 0.018, x + 0.018, fw, top, z + 0.024, skip='bdu')
    for y in trans: b(fw, W - fw, y - 0.045, y + 0.045, z + 0.018, skip='blr', lo='front'); b(fw, W - fw, y - 0.045, y - 0.02, z + 0.034, skip='blr')
    for x0, x1, y0, y1 in thin: b(x0, x1, y0, y1, z - 0.018, skip='bdu' if x1 - x0 < y1 - y0 else 'blr')
    for x in (fw + 0.012, W - fw - 0.012):                                 # the hinges
        for y in (0.22, T * 0.52): h.box('steel', x - 0.012, x + 0.012, y - 0.05, y + 0.05, 0.03, z + 0.01, 0xb8babd, skip='bdulr', lo=None)
    return h
yT = T * 0.7
sash('s0', 31); sash('s1', 32, mull=(W / 2,)); sash('s2', 33, mull=(W / 3, W * 2 / 3)); sash('sT', 34, trans=(yT,), low=(W / 2,))
sash('sTb', 35, trans=(yT,), low=(W / 2,), thin=[(0.065, W - 0.065, y - 0.012, y + 0.012) for y in (yT * 0.36, yT * 0.68)] + [(x - 0.012, x + 0.012, yT, T - 0.065) for x in (W / 2,)])      # small panes, an old wooden house's
sash('s1r', 36, mull=(W / 2,), thin=[(0.065, W - 0.065, T / 2 - 0.014, T / 2 + 0.014)]); sash('s0r', 37, trans=(T * 0.62,))
sash('sm', 38, fw=0.055, mull=(W * 0.36,))                                 # a new house's: one narrow leaf, one broad

# ---- casings round the opening, m = 0.1 of margin
M = 0.10
def casing(name, seed, kind, prof, dens=0.8, o=None, sides='lrud'):
    """prof [(out from the opening, how far it stands out), ...] from the opening's edge outwards, laid round all four sides."""
    h = H(name, seed, dens=dens)
    def side(a, b, n, lo):                                                  # a, b: the opening's corners; n: outwards in the wall
        for (d0, z0), (d1, z1) in zip(prof, prof[1:]):
            def q(p, d, z, end): t = 1 if end else -1; ax = (b[0] - a[0], b[1] - a[1]); l = math.hypot(*ax); return (p[0] + n[0] * d + ax[0] / l * d * t, p[1] + n[1] * d + ax[1] / l * d * t, z)
            nn = (n[0] * (z0 - z1), n[1] * (z0 - z1), abs(d1 - d0) + 1e-3)
            h.grid(kind, [[q(a, d0, z0, 0), q(b, d0, z0, 1)], [q(a, d1, z1, 0), q(b, d1, z1, 1)]], GREY, nn, lo='same' if lo and d1 - d0 > 0.03 else None, o=o or po)
    for k, a, b, n in (('l', (0, 0), (0, T), (-1, 0)), ('r', (W, 0), (W, T), (1, 0)), ('u', (0, T), (W, T), (0, 1)), ('d', (0, 0), (W, 0), (0, -1))):
        if k in sides: side(a, b, n, 1)
    return h
casing('cflat', 41, 'coat', [(0, 0.0), (0, 0.068), (M, 0.068), (M, 0.0)])
casing('cmould', 42, 'coat', [(0, 0.0), (0.0, 0.06), (0.018, 0.072), (0.035, 0.06), (M - 0.025, 0.06), (M - 0.018, 0.085), (M, 0.085), (M, 0.0)])
casing('cplast', 43, 'plaster', [(0, 0.0), (0, 0.066), (M - 0.012, 0.066), (M, 0.05), (M, 0.0)], o=dict(dirt=0.5, mud=0.1))
# sills, 1 m (0 its left end; the ends closed by a cap each): a tin sill, a stone one
h = H('sill', 45); h.sweep('tin', [(0.0, -0.05), (0.15, -0.075), (0.155, -0.055), (0.0, 0.015)], 0, 1, 0, TIN, ends='lr', o=dict(old=0.35, seam=2.0, sheet=5), dens=0.8, far=[(1, 2), (2, 3)])
h = H('sills', 46); h.sweep('stone_', [(0.05, -0.09), (0.12, -0.09), (0.135, -0.075), (0.135, -0.015), (0.0, 0.01)], 0, 1, 0, GREY, ends='lr', o=dict(moss=0.15, dirt=0.5), dens=0.8, far=[(1, 3), (3, 4)])
# heads: a shelf on its moulding, 1 m; a gable over a window
h = H('hood', 47); h.sweep('coat', [(0.03, 0.0), (0.05, 0.02), (0.05, 0.05), (0.09, 0.075), (0.15, 0.085), (0.16, 0.115)], 0, 1, 0, GREY, ends='lr', o=po, far=[(0, 3), (3, 5)]); h.sweep('tin', [(0.16, 0.115), (0.172, 0.115), (0.172, 0.127), (0.0, 0.165)], 0, 1, 0, TIN, ends='', o=dict(old=0.4, seam=3), far=[(1, 2), (2, 3)])
h = H('ped', 48)                                                         # (over an opening 1.2 wide with its casing: from -0.2 to 1.4)
a, b, c = (-0.2, 0.05), (0.6, 0.42), (1.4, 0.05)
h.grid('coat', [[(a[0] + 0.05, 0.02, 0.05), (c[0] - 0.05, 0.02, 0.05)], [(b[0] - 0.02, b[1], 0.05), (b[0] + 0.02, b[1], 0.05)]], GREY, (0, 0, 1), o=po)
h.sweep('coat', [(0.04, -0.02), (0.13, 0.0), (0.14, 0.045), (0.05, 0.05)], a[0], c[0], 0, GREY, ends='lr', o=po)
for p, q in ((a, b), (b, c)): h.rake('coat', p, q, [(0.05, -0.02), (0.12, -0.01), (0.15, 0.03), (0.16, 0.06)], 0, GREY, o=po); h.rake('tin', p, q, [(0.165, 0.06), (0.165, 0.075), (0.0, 0.10)], 0, TIN, o=dict(old=0.4, seam=2))
# a carved board over a wooden house's window, 1.2 wide, its lower edge sawn in waves
h = H('lace', 49)
xs = [i / 24 * 1.5 - 0.15 for i in range(25)]; low = lambda x: 0.05 + 0.03 * abs(math.sin((x - 0.6) * PI / 0.25)); up = lambda x: 0.17 + 0.09 * max(0.0, 1 - abs(x - 0.6) / 0.42) ** 1.5
h.grid('coat', [[(x, low(x), 0.085) for x in xs], [(x, up(x), 0.085) for x in xs]], GREY, (0, 0, 1), o=po); h.grid('coat', [[(x, low(x), 0.04) for x in xs], [(x, low(x), 0.085) for x in xs]], GREY, (0, -1, 0), lo=None, o=po)
h.sweep('coat', [(0.05, 0.17), (0.14, 0.18), (0.145, 0.205), (0.0, 0.225)], -0.17, 0.2, 0, GREY, ends='lr', o=po); h.sweep('coat', [(0.05, 0.17), (0.14, 0.18), (0.145, 0.205), (0.0, 0.225)], 1.0, 1.37, 0, GREY, ends='lr', o=po)

# ---- a shop window's frame, an opening 2.4 by 2.2 with a panel under it
h = H('sshop', 51); z = 0.06; so = dict(chips=0.9, dirt=0.3, mud=0.2, top=2.2)
for x0, x1, y0, y1, s in ((0, 0.07, 0, 2.2, 'bdul'), (2.33, 2.4, 0, 2.2, 'bdur'), (0.07, 2.33, 0, 0.09, 'bdlr'), (0.07, 2.33, 2.13, 2.2, 'bulr')): h.box('coat', x0, x1, y0, y1, 0, z, GREY, skip=s, lo='front', o=so)
h = H('smull', 52); h.box('coat', -0.03, 0.03, 0, 2.2, 0, 0.055, GREY, skip='bdu', lo='front', o=so)

# ---- doors: a leaf 1 m by 2.1 of framed panels, its handle on the left, the frame round it, the light over it, two sorts
def leaf(name, seed, glazed, col=GREY):
    h = H(name, seed, dens=0.9); z = 0.035; L, HH = 1.0, 2.1; o = dict(chips=0.75, dirt=0.5, mud=0.8, top=HH)
    rows = [(0.16, 0.72), (0.86, 1.94)] if glazed else [(0.16, 0.66), (0.78, 1.28), (1.40, 1.94)]
    X = (0.12, 0.88)
    h.grid('coat', [[(0, 0, z), (L, 0, z)], [(0, HH, z), (L, HH, z)]], col, (0, 0, 1), lo='same', o=o) if False else None
    ys = [0] + [v for r in rows for v in r] + [HH]
    h.box('coat', 0, X[0], 0, HH, 0, z, col, skip='bud', lo='front', o=o); h.box('coat', X[1], L, 0, HH, 0, z, col, skip='bud', lo='front', o=o)
    for k in range(0, len(ys), 2): h.box('coat', X[0], X[1], ys[k], ys[k + 1], 0, z, col, skip='blr', lo='front', o=o)
    for k, (y0, y1) in enumerate(rows):
        if glazed and k == 1: h.grid('pane', [[(X[0], y0, 0.012), (X[1], y0, 0.012)], [(X[0], y1, 0.012), (X[1], y1, 0.012)]], 0xffffff, (0, 0, 1), o=dict(win=dict(curtain=1, n=1))); h.box('coat', X[0], X[1], (y0 + y1) / 2 - 0.012, (y0 + y1) / 2 + 0.012, 0.012, 0.03, col, skip='blr', lo=None, o=o); continue
        h.grid('coat', [[(X[0], y0, 0.01), (X[1], y0, 0.01)], [(X[0], y1, 0.01), (X[1], y1, 0.01)]], col, (0, 0, 1), o=dict(o, chips=0.85))
        m = 0.07; h.box('coat', X[0] + m, X[1] - m, y0 + m, y1 - m, 0.01, 0.026, col, skip='b', lo=None, o=o)
    h.box('steel', 0.035, 0.085, 0.94, 1.16, z, z + 0.008, 0xb9a878, skip='b', lo=None); h.a.tube('steel', [(0.06, 1.08, z), (0.06, 1.08, z + 0.05), (0.17, 1.08, z + 0.055)], 0.011, 6, 0xb9a878)
    h.box('steel', X[0], X[1], 0.02, 0.13, z, z + 0.004, 0x9a9184, skip='b', lo=None)
    return h
leaf('dleaf', 61, False); leaf('dglass', 62, True)
h = H('dlight', 63); h.grid('pane', [[(0, 0, 0.01), (1, 0, 0.01)], [(0, 0.35, 0.01), (1, 0.35, 0.01)]], 0xffffff, (0, 0, 1), o=dict(win=dict(curtain=0, n=3)))
h.box('coat', 0, 1, -0.05, 0.01, 0, 0.05, GREY, skip='blr', lo='front', o=po)
# door frame: an upright 2.1 high, a head 1 m long
h = H('djamb', 64); h.sweep('coat', [(0.0, 0), (0.0, 0)], 0, 0.001, 0, GREY) if False else None
h.box('coat', -0.1, 0, 0, 2.1, 0, 0.075, GREY, skip='bdu', lo='front', o=dict(po, mud=0.6, top=2.1)); h.box('coat', -0.115, -0.085, 0, 2.1, 0, 0.095, GREY, skip='bdu', lo=None, o=dict(po, mud=0.6, top=2.1))
h.box('stone_', -0.13, 0.0, 0, 0.18, 0, 0.10, GREY, skip='bd', lo=None, o=dict(moss=0.1))
h = H('dhead', 65); h.sweep('coat', [(0.0, 0.0), (0.075, 0.0), (0.075, 0.08), (0.095, 0.085), (0.1, 0.115), (0.0, 0.13)], 0, 1, 0, GREY, ends='lr', o=po, far=[(1, 4), (4, 5)])
h = H('dstep', 66, ground=True); h.box('stone_', 0, 1, 0, 0.15, 0, 0.36, 0xaaa6a1, skip='bd', lo='same', o=dict(moss=0.35, dirt=0.6)); h.grid('steel', [[(0.18, 0.156, 0.30), (0.82, 0.156, 0.30)], [(0.18, 0.156, 0.06), (0.82, 0.156, 0.06)]], 0x6c6863, (0, 1, 0), lo=None)
# a roof over a door: a tin slope on two sawn brackets, 1.6 wide, its underside boarded (y 0: where it meets the wall is 0.42 up)
h = H('dhood', 67, reach=0.8)
h.grid('tin', [[(-0.85, 0.12, 0.85), (0.85, 0.12, 0.85)], [(-0.85, 0.45, 0.0), (0.85, 0.45, 0.0)]], 0x7f7f83, (0, 1, 0.4), o=dict(old=0.5, seam=0.42)); h.grid('boards', [[(-0.83, 0.42, 0.0), (0.83, 0.42, 0.0)], [(-0.83, 0.07, 0.83), (0.83, 0.07, 0.83)]], GREY, (0, -1, -0.4), o=dict(w=0.11))
h.box('coat', -0.86, 0.86, 0.04, 0.13, 0.82, 0.86, GREY, skip='', lo='front', o=po)
for s in (-1, 1):
    h.a.quad('coat', (s * 0.85, 0.05, 0.84), (s * 0.85, 0.42, 0.0), (s * 0.85, 0.45, 0.0), (s * 0.85, 0.12, 0.85), GREY, (s, 0, 0), o=po)
    A = [(0.0, -0.62), (0.05, -0.60), (0.10, -0.44), (0.26, -0.22), (0.50, -0.06), (0.66, 0.02), (0.68, 0.10)]
    for x in (s * 0.70 - 0.035, s * 0.70 + 0.035): h.grid('coat', [[(x, y, z) for z, y in A], [(x, max(y + 0.06, 0.40 - 0.42 * z), max(0.0, z - 0.06)) for z, y in A]], GREY, (1 if x > s * 0.70 else -1, 0, 0), lo=None, o=po)
    h.grid('coat', [[(s * 0.70 - 0.035, y, z) for z, y in A], [(s * 0.70 + 0.035, y, z) for z, y in A]], GREY, (0, -1, 1), o=po)
h = H('dslab', 68, reach=0.8)                                            # a flat canopy, a new house's: 1.6 wide, two rods up to the wall
h.box('coat', -0.8, 0.8, 0, 0.09, 0, 0.95, 0x5a5e63, skip='b', lo='same', o=po)
for s in (-0.66, 0.66): h.a.tube('steel', [(s, 0.09, 0.80), (s, 0.75, 0.0)], 0.011, 5, 0x9da1a5)

# ---- edges, 1 m runs (y 0: the wall's top edge)
h = H('eave', 71)                                                        # a wooden house's: boards under, a fascia, a half round gutter
h.sweep('boards', [(0.0, -0.16), (0.20, -0.16)], 0, 1, 0, GREY, o=dict(w=0.09, dirt=0.4)); h.sweep('coat', [(0.20, -0.19), (0.20, 0.0)], 0, 1, 0, GREY, o=po); h.sweep('coat', [(0.0, -0.24), (0.045, -0.24), (0.045, -0.16)], 0, 1, 0, GREY, lo=None, o=po)
g = [(0.21 + 0.065 - 0.065 * math.cos(PI * i / 6), -0.03 - 0.065 * math.sin(PI * i / 6)) for i in range(7)]
h.sweep('tin', g, 0, 1, 0, TIN, o=dict(old=0.4, seam=5, sheet=9), far=[(0, 3), (3, 6)]); h.sweep('tin', [(0.34, -0.03), (0.328, -0.02), (0.20, -0.05)], 0, 1, 0, TIN, lo=None, o=dict(old=0.5, seam=5)); h.sweep('tin', [(0.24, 0.015), (-0.12, 0.10)], 0, 1, 0, TIN, o=dict(old=0.3, seam=0.5))
h.box('steel', 0.48, 0.505, -0.115, 0.01, 0.20, 0.35, 0x7e8388, skip='b', lo=None)
h = H('eavec', 72); h.grid('tin', [[(0, y, z) for z, y in g], [(0, -0.03, z) for z, y in g]], TIN, (-1, 0, 0), lo='same', o=dict(old=0.4, seam=5)); h.grid('coat', [[(0, -0.19, 0), (0, -0.19, 0.20)], [(0, 0.0, 0), (0, 0.0, 0.20)]], GREY, (-1, 0, 0), o=po)      # its end, the left one
CP = [(0.0, -0.42), (0.035, -0.42), (0.035, -0.36), (0.06, -0.33), (0.06, -0.22), (0.10, -0.19), (0.17, -0.17), (0.17, -0.10), (0.215, -0.055), (0.225, -0.01)]
CT = [(0.225, -0.01), (0.245, -0.01), (0.245, 0.012), (-0.12, 0.09)]
h = H('corn', 73); h.sweep('plaster', CP, 0, 1, 0, GREY, o=dict(dirt=0.6, mud=0), far=[(0, 2), (2, 6), (6, 9)]); h.sweep('tin', CT, 0, 1, 0, TIN, o=dict(old=0.3, seam=0.5), far=[(1, 2), (2, 3)])      # a plastered house's moulded cornice
h = H('cornc', 74); h.grid('plaster', [[(0, y, 0) for p, y in CP], [(0, y, p) for p, y in CP]], GREY, (-1, 0, 0), o=dict(dirt=0.6, mud=0))
h = H('rakeb', 75); h.sweep('coat', [(0.0, -0.20), (0.14, -0.20), (0.14, 0.0)], 0, 1, 0, GREY, o=po); h.sweep('tin', [(0.14, 0.0), (0.165, 0.0), (0.165, 0.025), (-0.1, 0.06)], 0, 1, 0, TIN, o=dict(old=0.3, seam=3)); h.sweep('coat', [(0.0, -0.25), (0.05, -0.25), (0.05, -0.20)], 0, 1, 0, GREY, lo=None, o=po)      # a gable's boards
h = H('cap', 76); h.sweep('tin', [(0.0, -0.10), (0.05, -0.10), (0.05, 0.0), (-0.14, 0.02)], 0, 1, 0, 0x74787d, o=dict(old=0.15, seam=2.0))                                                                              # a flat roof's tin edge
h = H('belt', 77); h.sweep('coat', [(0.0, 0.0), (0.045, 0.0)], 0, 1, 0, GREY, ends='', lo=None, o=po); h.sweep('coat', [(0.045, 0.0), (0.045, 0.09), (0.075, 0.115), (0.08, 0.14)], 0, 1, 0, GREY, ends='', o=po, far=[(0, 1), (1, 3)]); h.sweep('tin', [(0.08, 0.14), (0.09, 0.14), (0.0, 0.175)], 0, 1, 0, TIN, lo=None, o=dict(old=0.4, seam=4))
h = H('drip', 78); h.sweep('tin', [(0.02, -0.03), (0.055, -0.035), (0.055, -0.015), (0.0, 0.04)], 0, 1, 0, TIN, o=dict(old=0.45, seam=2.4), far=[(1, 2), (2, 3)])                                                                              # over a plinth
h = H('cboard', 79); h.box('coat', 0, 0.14, 0, 1, 0, 0.035, GREY, skip='bdu', lo='front', o=dict(po, top=99)); h.box('coat', 0.0, 0.02, 0, 1, 0, 0.045, GREY, skip='bdu', lo=None, o=dict(po, top=99))                      # a corner board, 1 m of its height

# ---- a downpipe: 1 m of it, its clip, the bend from the gutter to the wall (y 0 the gutter's underside), its shoe
PO = dict(old=0.5, seam=9, sheet=2.2)
def pipe(h, path, r=0.048, n=8): h.a.tube('tin', path, r, n, TIN, o=PO); h.b.tube('tin', [path[0], path[-1]], r, 4, TIN, o=PO); return h
pipe(H('pipe', 81), [(0, 0, 0.09), (0, 1, 0.09)])
h = H('pclip', 82, far=False); h.lathe('steel', 0, 0.09, [(0.05, -0.02), (0.058, -0.02), (0.058, 0.02), (0.05, 0.02)], 8, 0x7e8388); h.box('steel', -0.012, 0.012, -0.012, 0.012, 0, 0.05, 0x7e8388, skip='bf', lo=None)
pipe(H('pbend', 83), [(0, 0, 0.275), (0, -0.10, 0.275), (0, -0.16, 0.255), (0, -0.40, 0.11), (0, -0.46, 0.09), (0, -0.56, 0.09)])
pipe(H('pshoe', 84), [(0, 0.45, 0.09), (0, 0.24, 0.09), (0, 0.17, 0.11), (0, 0.10, 0.22)], r=0.052)

# ---- small things on a front
h = H('lamp', 91); h.box('steel', -0.05, 0.05, -0.12, 0.12, 0, 0.03, IRON, skip='b', lo=None); h.a.tube('steel', [(0, 0.05, 0.03), (0, 0.14, 0.10), (0, 0.14, 0.20)], 0.012, 5, IRON)
h.lathe('steel', 0, 0.2, [(0.03, 0.14), (0.11, 0.09), (0.115, 0.07)], 8, IRON, lo_n=4); h.lathe('flat', 0, 0.2, [(0.075, 0.07), (0.085, -0.08), (0.05, -0.12), (0.0, -0.13)], 8, 0xf6e6c2, lo_n=4)
def plate(f):
    e = np.minimum(np.minimum(f.S, f.w - f.S), np.minimum(f.T, f.h - f.T)); c = np.broadcast_to(rgb(0x35507f), f.S.shape + (3,)).copy(); c = mix(c, rgb(0xeeeae2), sm(0.018, 0.013, np.abs(e - 0.018)) * sm(0.006, 0.01, e))
    return c * (0.95 + 0.1 * vn(f.S * 30, f.T * 30, f.seed))[..., None], np.zeros(f.S.shape)
kit.PAINT['plate'] = plate; kit.ROUGH['plate'] = 0.3
h = H('plate', 92); h.box('plate', -0.19, 0.19, -0.13, 0.13, 0, 0.018, 0xffffff, skip='bdlr', lo=None, dens=1.6)
h = H('flagh', 93, far=False); h.a.tube('steel', [(0, 0, 0), (0, 0.10, 0.12)], 0.02, 6, IRON)                                    # a flag's holder by the door
h = H('vent', 94); h.box('steel', -0.14, 0.14, -0.09, 0.09, 0, 0.015, 0x6f6f73, skip='b', lo='front'); [h.box('steel', -0.11, 0.11, y - 0.012, y + 0.006, 0.015, 0.024, 0x55565a, skip='b', lo=None, name='slat') for y in (-0.045, 0, 0.045)]
h = H('boxm', 95); h.box('coat', -0.17, 0.17, -0.2, 0.2, 0, 0.1, 0x5f7f86, skip='b', lo='front', o=dict(chips=0.7)); h.box('coat', -0.18, 0.18, 0.19, 0.215, 0, 0.12, 0x5f7f86, skip='b', lo=None, o=dict(chips=0.7)); h.box('steel', -0.1, 0.1, 0.1, 0.125, 0.1, 0.104, 0x3a3c40, skip='b', lo=None)

# ---- an awning over a shop window: 1 m of striped cloth, its scalloped edge, an arm (y 0: its foot, it meets the wall 0.75 up)
def stripes(f):
    k = np.mod(np.floor(f.X / 0.125 + 1e-6), 2); c = mix(f.base * 1.0, np.broadcast_to(rgb(0xece8e0), f.S.shape + (3,)), k); c = c * (1 + 0.10 * (fbm(f.S * 3, f.T * 5, f.seed, 4) - 0.5))[..., None]
    return mix(c, c * 0.72, sm(0.03, 0.0, np.minimum(np.abs(f.T), np.abs(f.h - f.T))) * 0.5), np.zeros(f.S.shape)
kit.PAINT['stripes'] = stripes; kit.ROUGH['stripes'] = 0.95
for k, col in enumerate((0xa9626b, 0x5f7f86, 0x8b8458)):
    h = H(f'awn{k}', 97 + k, reach=1.0); h.grid('stripes', [[(0, 0.16, 1.05), (1, 0.16, 1.05)], [(0, 0.78, 0.0), (1, 0.78, 0.0)]], col, (0, 1, 0.6)); h.grid('stripes', [[(0, 0.76, 0.0), (1, 0.76, 0.0)], [(0, 0.14, 1.03), (1, 0.14, 1.03)]], col, (0, -1, -0.6), lo=None, dens=0.6)
    xs = [i / 32 for i in range(33)]; h.grid('stripes', [[(x, 0.0 + 0.035 * abs(math.cos(x * 8 * PI)) ** 2, 1.06) for x in xs], [(x, 0.17, 1.05) for x in xs]], col, (0, 0, 1), lo=[[(0, 0.02, 1.06), (1, 0.02, 1.06)], [(0, 0.17, 1.05), (1, 0.17, 1.05)]])
h = H('awna', 99, far=False); h.a.tube('steel', [(0, 0.05, 0.0), (0, 0.18, 1.02)], 0.014, 5, 0xc9c9c6)

# ---- a shop's sign that stands out over the pavement, on an iron arm; a chimney; a roof's ladder; a dormer comes with the map
h = H('blade', 101); h.a.tube('steel', [(0, 0.42, 0), (0, 0.42, 0.78)], 0.012, 5, IRON); h.a.tube('steel', [(0, 0.12, 0), (0, 0.38, 0.4)], 0.009, 5, IRON); h.box('coat', -0.02, 0.02, -0.12, 0.36, 0.14, 0.74, GREY, skip='', lo='same', o=po)
h = H('chim', 103, reach=0.8)
h.box('brick', -0.36, 0.36, -1.0, 1.0, -0.27, 0.27, 0xa8705f, skip='du', lo='same'); h.box('brick', -0.41, 0.41, 0.86, 1.0, -0.32, 0.32, 0xa8705f, skip='', lo=None); h.box('concrete', -0.43, 0.43, 1.0, 1.06, -0.34, 0.34, 0xb1aca5, skip='d', lo='same')
for x in (-0.17, 0.17): h.box('brick', x - 0.09, x + 0.09, 1.06, 1.22, -0.1, 0.1, 0x8d5f52, skip='d', lo=None)

# ---- arched and round openings (r 0.6, their middle at 0,0,0; an arch's foot is its spring line): laid to any size with the
# frame and the casing kept as wide as they are (`fitRound` in frontfine.js)
R0, HALF, FULL = 0.6, (0.0, PI, 14, 8), (0.0, 2 * PI, 24, 12)
def ring(r, z, a, n): return [(r * math.cos(a[0] + (a[1] - a[0]) * i / n), r * math.sin(a[0] + (a[1] - a[0]) * i / n), z) for i in range(n + 1)]
def turned(h, kind, prof, a, lo=True, col=GREY, o=None, dens=0.8):
    """prof [(radius, how far it stands out), ...] from the inside outwards, laid round the opening."""
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        far = lo and abs(r1 - r0) > 0.03; n = a[2]; want = (z0 - z1, abs(r1 - r0) + 1e-4)
        h.grid(kind, [ring(r0, z0, a, n), ring(r1, z1, a, n)], col, (0, 0, 1), lo=[ring(r0, z0, a, a[3]), ring(r1, z1, a, a[3])] if far else None, o=o or po, dens=dens, smooth=abs(r1 - r0) < 0.02)
        for u in (h.a, h.b) if far else (h.a,):                       # (which way it looks: by the profile, not by one way out)
            g = u.g[-1]; p = g['P']; q = np.cross(p[0, 1] - p[0, 0], p[1, 0] - p[0, 0]); m = (p[0, 0] + p[0, 1]) / 2; m = m / max(1e-9, np.linalg.norm(m[:2]))
            g['flip'] = bool(q[0] * m[0] * want[0] + q[1] * m[1] * want[0] + q[2] * want[1] < 0)
def ray(h, ang, r0, r1, hw, z, lo=True):
    """A glazing bar standing off the middle at an angle."""
    c, s = math.cos(ang), math.sin(ang); at = lambda r, t, zz: (c * r - s * t, s * r + c * t, zz)
    h.grid('coat', [[at(r0, -hw, z), at(r0, hw, z)], [at(r1, -hw, z), at(r1, hw, z)]], GREY, (0, 0, 1), lo='same' if lo else None, o=po)
    for t in (-hw, hw): h.grid('coat', [[at(r0, t, 0), at(r0, t, z)], [at(r1, t, 0), at(r1, t, z)]], GREY, (-s * t, c * t, 0), lo=None, o=po)
def disc(h, a, kind='pane', col=0xffffff, z=0.0, o=None):
    f = lambda n: [ring(0.001, z, a, n), ring(R0, z, a, n)]
    h.grid(kind, f(a[2]), col, (0, 0, 1), lo=f(a[3]), o=o or dict(xy=(-R0, -R0 if a is FULL else 0.0, 2 * R0), win=dict(curtain=0, n=3 + len(U) % 3)), dens=0.8)
h = H('apane', 111); disc(h, HALF)
h = H('rpane', 112); disc(h, FULL)
def fan(f):
    """Boards or panels of an arched door's head."""
    c, H_ = coat(f); a = np.arctan2(f.Y, f.X); j = np.abs(np.mod(a / (PI / 6) + 0.5, 1.0) - 0.5) * (PI / 6) * np.hypot(f.X, f.Y)
    return mix(c, c * 0.45, sm(0.014, 0.004, j) * (np.hypot(f.X, f.Y) > 0.12)), H_
kit.PAINT['fan'] = fan; kit.ROUGH['fan'] = 0.5
h = H('awood', 113); disc(h, HALF, 'fan', GREY, 0.02, po); turned(h, 'coat', [(0.52, 0.02), (0.52, 0.045), (0.6, 0.045)], HALF); turned(h, 'coat', [(0.09, 0.02), (0.09, 0.045), (0.14, 0.045), (0.14, 0.02)], HALF, lo=False)
h = H('ahead', 114); turned(h, 'coat', [(0.535, 0.0), (0.535, 0.05), (0.6, 0.05)], HALF); ray(h, PI / 2, 0.0, 0.54, 0.028, 0.056); [ray(h, PI / 2 + s * PI / 3.6, 0.16, 0.54, 0.014, 0.034, lo=False) for s in (-1, 1)]; turned(h, 'coat', [(0.15, 0.0), (0.15, 0.034), (0.18, 0.034), (0.18, 0.0)], HALF, lo=False)
h.box('coat', -0.535, 0.535, -0.045, 0.045, 0, 0.068, GREY, skip='blr', lo='front', o=po)
h = H('asmall', 115); turned(h, 'coat', [(0.535, 0.0), (0.535, 0.05), (0.6, 0.05)], HALF); ray(h, PI / 2, 0.0, 0.54, 0.03, 0.056)
h = H('rsash', 116); turned(h, 'coat', [(0.535, 0.0), (0.535, 0.05), (0.6, 0.05)], FULL); [ray(h, k * PI / 2, 0.0, 0.54, 0.02, 0.05) for k in range(4)]
h = H('rsash1', 117); turned(h, 'coat', [(0.52, 0.0), (0.52, 0.055), (0.6, 0.055)], FULL)
CAS = [(R0, 0.0), (R0, 0.066), (R0 + M - 0.012, 0.066), (R0 + M, 0.05), (R0 + M, 0.0)]; pl = dict(dirt=0.5, mud=0.1)
h = H('archc', 118); turned(h, 'plaster', CAS, HALF, o=pl)
h = H('roundc', 119); turned(h, 'plaster', CAS, FULL, o=pl)
h = H('keys', 120); h.grid('plaster', [[(-0.055, -0.03, 0.105), (0.055, -0.03, 0.105)], [(-0.085, 0.2, 0.125), (0.085, 0.2, 0.125)]], GREY, (0, 0, 1), o=pl); [h.grid('plaster', [[(s * 0.055, -0.03, 0.0), (s * 0.055, -0.03, 0.105)], [(s * 0.085, 0.2, 0.0), (s * 0.085, 0.2, 0.125)]], GREY, (s, 0, 0), lo=None, o=pl) for s in (-1, 1)]; h.grid('plaster', [[(-0.085, 0.2, 0.125), (0.085, 0.2, 0.125)], [(-0.085, 0.2, 0.0), (0.085, 0.2, 0.0)]], GREY, (0, 1, 0), lo=None, o=pl)
casing('cplastu', 121, 'plaster', [(0, 0.0), (0, 0.066), (M - 0.012, 0.066), (M, 0.05), (M, 0.0)], o=pl, sides='lrd')      # the casing under an arch: no head
h = H('tbar', 122); h.box('coat', 0, 1, -0.022, 0.022, 0, 0.056, GREY, skip='blr', lo='front', o=po)                       # a crossbar, 1 m

if __name__ == '__main__':
    bake_page('fronts', [u for h in U for u in h.units()], size=2048, samples=40, reach=0.5)
