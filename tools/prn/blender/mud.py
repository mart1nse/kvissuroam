"""The Pärnu Mud Baths (1927) for the Pärnu preview (?city=parnu&fin=1): the wings' bays with their
windows set in, pilasters and cornices, the portico of six columns with its side arches and pediment, the drum and its
ribbed dome, the two end pavilions with their niches (the garden's lamps, borders, basin and benches: street.py).

    python tools/prn/blender/mud.py [--nopack] [--keepao] [--flat]

Looked at while modelling (never copied): Martin's four photos (Sept 2023 and an older one) and the Land Board's oblique air
photos of May 2024; the widths and heights are the map block's own (its gable, eaves, ridge and drum). Heights are from the
house's floor, y 1.9 in the game. The game lays them in src/world/prn/mudfine.js."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import bake_page, fbm, mix, rgb, sm, vn, _lat
from house import House, Win, PI

PE, CR, CR2, PL, TIN, FR = 0xebcdb7, 0xeee9e2, 0xe2dcd3, 0x9a9794, 0xbdc4cb, 0xdfe0df       # apricot walls, white trim, grey plinth, tin, window frames
U = []


def H(*a, **k):
    h = House(*a, **k); U.append(h); return h


LO = -0.5                                                             # a wall's foot, under the ground

# ---- a bay of the wings: two casements under a transom, a sill on a white panel; three of them, each its own wear
W, TOP = 2.86, 3.77
for k in range(3):
    h = H(f'mw{k}', 11 + k * 7)
    x0, x1 = (W - 1.28) / 2, (W + 1.28) / 2
    h.wall('plaster', 0, W, LO, TOP, 0, PE, wins=[Win(x0, x1, 1.28, 3.47, depth=0.13, frame=FR, mull=[0.64], trans=[1.28], bars=((), (0.42, 0.85, 1.73)), n=k * 3 + 1)],
           o=dict(base=(0.75, PL), foot=0.6, fields=[(x0 - 0.05, x1 + 0.05, 0.76, 1.72, CR)], sx=k * 5.3), reveal=CR, sill=(0x8f9296, 0.08, 0.09, 0.09))
# a stretch of wall with no window (what is left at a corner or in a porch), 1 m
h = H('mwall', 47); h.wall('plaster', 0, 1, LO, TOP, 0, PE, o=dict(base=(0.75, PL), foot=0.6))
# the pilaster over two bays' joint
def pil(name, w, y1, seed, out=0.055, col=CR):
    h = H(name, seed); h.box('plaster', -w / 2, w / 2, LO, y1, 0, out, col, skip='bdu', o=dict(base=(0.75, PL), foot=0.6, dirt=0.8)); return h
pil('mpil', 0.5, TOP, 51)
# a corner that stands out: the two pilasters round it (its own corner at x 0, z 0; the walls go to -x and to -z)
h = H('mcor', 53)
h.wall('plaster', -0.45, 0.055, LO, TOP, 0.055, CR, o=dict(base=(0.75, PL), foot=0.6, dirt=0.8)); h.grid('plaster', [[(-0.45, LO, 0), (-0.45, LO, 0.055)], [(-0.45, TOP, 0), (-0.45, TOP, 0.055)]], CR, (-1, 0, 0), lo=None)
h.turn(0, 0, 90).wall('plaster', -0.055, 0.45, LO, TOP, 0.055, CR, o=dict(base=(0.75, PL), foot=0.6, dirt=0.8)); h.grid('plaster', [[(0.45, LO, 0), (0.45, LO, 0.055)], [(0.45, TOP, 0), (0.45, TOP, 0.055)]], CR, (1, 0, 0), lo=None)

# ---- the wings' cornice, 2 m: a white band, small blocks, the gutter's moulding, the tin's edge going back onto the roof
# (the map's roofs meet the walls 4.55 over the floor and go on down over the cornice: its edge is that much lower)
CP = [(0.0, 3.67), (0.075, 3.67), (0.075, 3.87), (0.11, 3.91), (0.11, 4.02), (0.30, 4.02), (0.30, 4.11), (0.37, 4.18), (0.37, 4.25)]
CT = [(0.37, 4.25), (0.40, 4.25), (0.40, 4.285), (-0.34, 4.66)]
WC = dict(dirt=0.6, mud=0)
def cornice(h, x0, x1, z, cp, ct, mitre=(0, 0), ends='', step=0.2, dy=(3.92, 4.015), lo='same'):
    h.sweep('plaster', cp, x0, x1, z, CR, ends=ends, o=WC, mitre=mitre, lo=lo); h.sweep('tin', ct, x0, x1, z, TIN, ends='', o=dict(old=0.35), mitre=mitre, lo=lo)
    h.dentils('plaster', x0 + (0 if not mitre[0] else -0.1), x1 + (0 if not mitre[1] else 0.1), step, 0.09, dy[0], dy[1], z + 0.10, z + 0.24, CR, o=WC)
h = H('mcorn', 57); cornice(h, 0, 2, 0, CP, CT)
h = H('mcornq', 58)                                                    # round a corner that stands out (its walls' corner at 0, 0)
cornice(h, -0.6, 0, 0, CP, CT, mitre=(0, 1)); h.turn(0, 0, 90); cornice(h, 0, 0.6, 0, CP, CT, mitre=(1, 0)); h.turn()

# ---- a column: plinth, base ring, a shaft of drums, the capital (big: two scrolls; small: a plain ring)
def volute(f):
    a, r = f.S / max(f.w, 1e-6), f.T / max(f.h, 1e-6); c = f.base * (1 + 0.05 * (vn(f.S * 30, f.T * 30, f.seed) - 0.5))[..., None]
    q = np.mod(r * 2.6 - a, 1.0); return mix(c, c * 0.62, sm(0.16, 0.05, np.abs(q - 0.5) * 1.0) * sm(0.02, 0.2, r) * 0.6), np.zeros(a.shape)
kit.PAINT['volute'] = volute; kit.ROUGH['volute'] = 0.85
def column(name, H1, r0, r1, seed, ionic, n=16):
    h = H(name, seed, reach=0.8); WHT = 0xeae8e4; so = dict(ashlar=(9.0, 1.27), dirt=0.6, mud=0.4)
    b = r0 * 1.32
    h.box('stone_', -b, b, 0, 0.12 * r0 / 0.4 + 0.02, -b, b, WHT, skip='bd', lo='same', o=dict(moss=0.35)); y = 0.12 * r0 / 0.4 + 0.02
    h.box('stone_', -b, b, 0, y, -b, b, WHT, skip='fdlru', lo=None)
    h.lathe('plaster', 0, 0, [(r0 * 1.26, y), (r0 * 1.32, y + r0 * 0.14), (r0 * 1.24, y + r0 * 0.27), (r0 * 1.08, y + r0 * 0.30), (r0 * 1.12, y + r0 * 0.42), (r0 * 1.0, y + r0 * 0.5)], n, WHT, lo_n=6, o=dict(mud=0.5))
    yb = y + r0 * 0.5; cap = 0.46 if ionic else 0.24; yt = H1 - cap
    prof = [(r0 + (r1 - r0) * (t ** 1.7), yb + (yt - yb) * t) for t in (0, 0.33, 0.66, 1.0)]
    h.lathe('plaster', 0, 0, prof, n, WHT, lo_n=7, lo_prof=[prof[0], prof[-1]], o=so)
    if ionic:
        h.lathe('plaster', 0, 0, [(r1, yt), (r1 * 1.16, yt + 0.05), (r1 * 1.16, yt + 0.10), (r1 * 1.3, yt + 0.22)], n, WHT, lo_n=6)
        w = r1 * 1.42; h.box('plaster', -w, w, yt + 0.20, yt + 0.34, -r1 * 1.06, r1 * 1.06, WHT, lo='front')
        for s in (-1, 1):                                              # the scrolls: a roll from front to back, its spiral on both faces
            cx, cy, R, d = s * w, yt + 0.16, 0.17, r1 * 1.12; A = [2 * PI * i / 12 for i in range(13)]
            h.a.grid('plaster', [[(cx + R * math.cos(a), cy + R * math.sin(a), z) for a in A] for z in (-d, d)], WHT, about=(cx, cy, 0), smooth=True, key=f'{name}roll{s}')
            for z, nz in ((d, 1), (-d, -1)): h.grid('volute', [[(cx + q * R * math.cos(a), cy + q * R * math.sin(a), z) for a in A] for q in (0.04, 1.0)], WHT, (0, 0, nz), lo='same' if nz > 0 else None, name=f'{name}vol')
        q = r1 * 1.3; h.box('plaster', -q, q, yt + 0.34, H1, -q, q, WHT, skip='u', lo='front')
    else:
        h.lathe('plaster', 0, 0, [(r1, yt), (r1 * 1.12, yt + 0.04), (r1 * 1.12, yt + 0.07), (r1 * 1.38, yt + 0.15)], n, WHT, lo_n=6)
        q = r1 * 1.42; h.box('plaster', -q, q, yt + 0.15, H1, -q, q, WHT, skip='u', lo='front')
    return h
column('mcol', 5.38, 0.42, 0.355, 61, True); column('mcols', 2.98, 0.25, 0.21, 63, False, 14)

# ================================================================ the portico and the block behind it (x 0 its middle, z 0 the
# map block's gable, its roof kept: eaves 7.55, ridge 11.1)
F, HW, Z0, ZB, AR = 0.82, 8.73, 0.12, -4.1, 6.2                          # its floor, half width, front, back wall, the beam's underside
COLX = (-6.75, -4.05, -1.35, 1.35, 4.05, 6.75)
t = H('mtemple', 71, dens=0.72, reach=1.6, near=[(x, -0.45, 0.4, AR) for x in COLX])
ST = 0xb4aea6
# podium and steps
t.grid('stone_', [[(-HW, F, Z0), (HW, F, Z0)], [(-HW, F, ZB), (HW, F, ZB)]], ST, (0, 1, 0), o=dict(w=1.1, moss=0.1), dens=0.7)
for a, b in ((-HW - 0.05, -5.6), (5.6, HW + 0.05)): t.wall('stone_', a, b, LO, F, Z0 + 0.1, ST, o=dict(w=1.3, moss=0.7)); t.grid('stone_', [[(a, F, Z0 + 0.1), (b, F, Z0 + 0.1)], [(a, F, Z0), (b, F, Z0)]], ST, (0, 1, 0), o=dict(w=1.3))
for k in range(5):
    y, z = F - 0.125 * k, Z0 + 0.1 + 0.36 * k
    t.grid('stone_', [[(-5.6, y - 0.13 if k < 4 else LO, z), (5.6, y - 0.13 if k < 4 else LO, z)], [(-5.6, y, z), (5.6, y, z)]], ST, (0, 0, 1), o=dict(w=1.4, moss=0.5))
    if k: t.grid('stone_', [[(-5.6, y, z), (5.6, y, z)], [(-5.6, y, z - 0.36), (5.6, y, z - 0.36)]], ST, (0, 1, 0), o=dict(w=1.4, moss=0.3))
    for s in (-1, 1): t.grid('stone_', [[(s * 5.6, LO, Z0 + 0.1), (s * 5.6, LO, z)], [(s * 5.6, y, Z0 + 0.1), (s * 5.6, y, z)]], ST, (s, 0, 0), lo=None)
# the corner piers, square, with their base and cap
for s in (-1, 1):
    a, b = sorted((s * 7.55, s * HW)); o = dict(mud=0.5, dirt=0.8, foot=0.0)
    t.wall('plaster', a, b, F, AR, Z0, CR, o=o, name='pierf')
    t.grid('plaster', [[(s * 7.55, F, -0.95), (s * 7.55, F, Z0)], [(s * 7.55, AR, -0.95), (s * 7.55, AR, Z0)]], CR, (-s, 0, 0), o=o)
    t.grid('plaster', [[(a, F, -0.95), (b, F, -0.95)], [(a, AR, -0.95), (b, AR, -0.95)]], CR, (0, 0, -1), o=o, lo=None)
    t.box('stone_', s * 7.5, s * (HW + 0.06), F, F + 0.28, -1.0, Z0 + 0.06, CR2, skip='bd', lo=None, name=f'pierb{s}')
    t.box('plaster', a - 0.04, b + 0.04, AR - 0.16, AR, -0.95, Z0 + 0.04, CR, skip='bu', lo=None, name=f'pierc{s}')
# the back wall under the portico: a door between two tall arched windows, a blind white arch at each end
AW = dict(arch=True, depth=0.22, frame=FR)
bars5 = lambda n, h0: ((0.32, 0.96), tuple(h0 * i / n for i in range(1, n)))
wins = [Win(-3.34, -2.06, 1.35, 4.0, mull=[0.64], trans=[1.35], bars=bars5(6, 2.65), curtain=0, n=2, **AW), Win(-0.68, 0.68, F, 4.0, mull=[0.68], trans=[2.35], panel=0.75, bars=((0.34, 1.02), (0.55, 1.1, 1.65, 2.85)), curtain=0, n=3, **AW),
        Win(2.06, 3.34, 1.35, 4.0, mull=[0.64], trans=[1.35], bars=bars5(6, 2.65), curtain=0, n=5, **AW)] + [Win(s * 5.4 - 0.62, s * 5.4 + 0.62, F, 3.9, blank=0xe6e2dc, **AW) for s in (-1, 1)]
t.wall('plaster', -8.28, 8.28, F, AR, ZB, 0xe6c4ae, wins=wins, o=dict(mud=0.35, dirt=0.4), sill=None)
for x in (-2.7, 2.7): t.box('stone_', x - 0.75, x + 0.75, 1.24, 1.35, ZB, ZB + 0.1, CR2, skip='b', lo=None)
for x in COLX: t.box('plaster', x - 0.33, x + 0.33, F, AR, ZB, ZB + 0.08, CR, skip='bdu', lo='front', name='bpil')
for x in (-5.4, -2.7, 0, 2.7, 5.4):                                     # the impost blocks and the stone over each arch
    for s in (-1, 1): t.box('plaster', x + s * 0.68 - 0.13 + s * 0.12, x + s * 0.68 + 0.13 + s * 0.12, 3.88, 4.08, ZB, ZB + 0.06, CR, skip='b', lo=None, name='imp')
    t.grid('plaster', [[(x - 0.12, 4.66, ZB + 0.07), (x + 0.12, 4.66, ZB + 0.07)], [(x - 0.2, 5.45, ZB + 0.07), (x + 0.2, 5.45, ZB + 0.07)]], CR, (0, 0, 1), lo=None, name='keyb')
    for s in (-1, 1): t.grid('plaster', [[(x + s * 0.12, 4.66, ZB), (x + s * 0.12, 4.66, ZB + 0.07)], [(x + s * 0.2, 5.45, ZB), (x + s * 0.2, 5.45, ZB + 0.07)]], CR, (s, 0, 0), lo=None, name='keys')
t.grid('plaster', [[(-HW, AR, Z0), (HW, AR, Z0)], [(-HW, AR, ZB), (HW, AR, ZB)]], CR2, (0, -1, 0), o=dict(dirt=0.2, mud=0), dens=0.5)
# the frieze round it, its medallions, the cornice and what is over it
Y1 = 6.74
FP = [(0.0, Y1), (0.06, Y1), (0.06, Y1 + 0.13), (0.11, Y1 + 0.18), (0.11, Y1 + 0.32), (0.34, Y1 + 0.32), (0.34, Y1 + 0.42), (0.43, Y1 + 0.51), (0.43, Y1 + 0.58)]
FT = [(0.43, Y1 + 0.58), (0.46, Y1 + 0.58), (0.46, Y1 + 0.62), (-0.30, Y1 + 0.95)]
t.wall('plaster', -HW, HW, AR, Y1, Z0, PE, o=dict(dirt=0.8, mud=0))
t.sweep('plaster', [(0, AR), (0.035, AR), (0.035, AR + 0.12), (0, AR + 0.12)], -HW, HW, Z0, CR, lo=None, o=WC)
for x in (-8.14, *COLX, 8.14): t.disc('plaster', x, 6.50, 0.18, Z0, CR, n=14, out=0.05, o=dict(dirt=0.2, mud=0), lo=None); t.disc('plaster', x, 6.50, 0.10, Z0 + 0.05, CR, n=10, out=0.03, o=dict(dirt=0.2, mud=0), lo=None)
t.sweep('plaster', FP, -HW, HW, Z0, CR, o=WC, mitre=(1, 1)); t.sweep('tin', FT[:3], -HW, HW, Z0, TIN, mitre=(1, 1)); t.grid('tin', [[(-HW - 0.46, FT[2][1], Z0 + 0.46), (HW + 0.46, FT[2][1], Z0 + 0.46)], [(-HW, FT[2][1] + 0.05, -0.25), (HW, FT[2][1] + 0.05, -0.25)]], TIN, (0, 1, 0))
t.dentils('plaster', -HW - 0.1, HW + 0.1, 0.3, 0.14, Y1 + 0.19, Y1 + 0.315, Z0 + 0.10, Z0 + 0.27, CR, o=WC)
# the sides: a tall arch through the portico's end, a pilaster, a bay of two windows one over the other
for s in (-1, 1):
    t.turn(s * HW, Z0 if s > 0 else -10.42 + 0.0, 90 if s > 0 else -90)       # (local x: from the front backwards on the right side, from the back forwards on the left)
    L = 10.54; X = (lambda a, b: (a, b)) if s > 0 else (lambda a, b: (L - b, L - a)); n = f'sd'
    o = dict(mud=0.5, dirt=0.8)
    a, b = X(0, 1.07); t.wall('plaster', a, b, F, AR, 0, CR, o=o, name='pierf')
    a, b = X(1.07, 3.62); c = (a + b) / 2
    t.wall('plaster', a, b, F, AR, 0, PE, wins=[Win(c - 0.93, c + 0.93, F, 3.95, arch=True, depth=0.5, open=True, seg=16)], o=o, reveal=PE)
    for q in (-1, 1): t.box('plaster', c + q * 1.02 - 0.13, c + q * 1.02 + 0.13, 3.8, 4.05, -0.5, 0.06, CR, skip='b', lo=None, name='impo')
    t.grid('plaster', [[(c - 0.13, 4.86, 0.08), (c + 0.13, 4.86, 0.08)], [(c - 0.21, 5.42, 0.08), (c + 0.21, 5.42, 0.08)]], CR, (0, 0, 1), lo=None, name='keyb')
    for q in (-1, 1): t.grid('plaster', [[(c + q * 0.13, 4.86, 0), (c + q * 0.13, 4.86, 0.08)], [(c + q * 0.21, 5.42, 0), (c + q * 0.21, 5.42, 0.08)]], CR, (q, 0, 0), lo=None, name='keys')
    a, b = X(3.62, 10.42); c = X(6.75, 6.75)[0]
    t.wall('plaster', a, b, LO, AR, 0, PE, wins=[Win(c - 0.56, c + 0.56, 1.28, 3.47, depth=0.13, frame=FR, mull=[0.56], trans=[1.28], bars=((), (0.42, 0.85, 1.73)), n=4), Win(c - 0.56, c + 0.56, 4.55, 5.80, depth=0.13, frame=FR, mull=[0.56], bars=((), (0.42, 0.84)), n=6)],
           o=dict(base=(0.75, PL), foot=0.6, dirt=0.9), reveal=CR, sill=(0x8f9296, 0.08, 0.09, 0.09))
    for p, w in ((4.15, 1.0), (9.0, 0.62)): x = X(p, p)[0]; t.box('plaster', x - w / 2, x + w / 2, LO, AR, 0, 0.055, CR, skip='bdu', lo='front', o=dict(base=(0.75, PL), foot=0.6, dirt=0.8), name=f'spil{w}')
    t.grid('stone_', [[X(-0.1, 3.66)[0:1] + (LO, 0.03), X(-0.1, 3.66)[1:2] + (LO, 0.03)], [X(-0.1, 3.66)[0:1] + (F, 0.03), X(-0.1, 3.66)[1:2] + (F, 0.03)]], ST, (0, 0, 1), o=dict(w=1.3, moss=0.7))
    t.wall('plaster', 0, L, AR, Y1, 0, PE, o=dict(dirt=0.8, mud=0)); t.sweep('plaster', FP, 0, L, 0, CR, o=WC, mitre=(1, 0) if s > 0 else (0, 1)); t.sweep('tin', FT, 0, L, 0, TIN, mitre=(1, 0) if s > 0 else (0, 1))
    t.dentils('plaster', 0, L, 0.3, 0.14, Y1 + 0.19, Y1 + 0.315, 0.10, 0.27, CR, o=WC)
    for p in (0.59, 4.15, 9.0): t.disc('plaster', X(p, p)[0], 6.50, 0.18, 0, CR, n=14, out=0.05, o=dict(dirt=0.2, mud=0), lo=None)
    x = X(9.9, 9.9)[0]; t.a.tube('steel', t._p([(x, 0.0, 0.10), (x, Y1 + 0.1, 0.10), (x, Y1 + 0.3, 0.36)]), 0.055, 6, 0xb7bcc2, o=dict(rust=0.15))        # the downpipe
    t.turn()
    # the arch's inside face, and the portico's side seen from under it
    t.turn(s * (HW - 0.5), Z0 if s < 0 else 0, -90 if s > 0 else 90)
    # (looking inwards: on the right side local x runs forwards)
    a, b = (-3.62 + Z0, -1.07 + Z0) if s > 0 else (1.07, 3.62); c = (a + b) / 2
    e0, e1 = (ZB, -0.95) if s > 0 else (Z0 + 0.95, Z0 - ZB)
    t.wall('plaster', e0, e1, F, AR, 0, PE, wins=[Win(c - 0.93, c + 0.93, F, 3.95, arch=True, depth=0.001, open=True, seg=16)], o=dict(dirt=0.3, mud=0.3), dens=0.7)
    t.turn()
# the pediment: its field, a white band along its foot, the half round window in its ring of blocks, the mouldings up both slopes
G0, GA = Y1 + 0.63, 11.0; sl = 0.4176; ZT = -0.22          # (the roof's own slope, its ridge at 11.1)
for s in (-1, 1):
    xs = [s * HW * i / 8 for i in range(9)]
    t.grid('plaster', [[(x, G0 - 0.05, ZT) for x in xs], [(x, max(G0 - 0.04, GA - abs(x) * sl), ZT) for x in xs]], 0xeaceb4, (0, 0, 1), o=dict(dirt=0.5, mud=0.0, sx=4 + s * 4), lo=[[(0, G0 - 0.05, ZT), (s * HW, G0 - 0.05, ZT)], [(0, GA, ZT), (s * HW, G0 - 0.04, ZT)]])
t.box('plaster', -HW + 1.7, HW - 1.7, G0, G0 + 0.24, ZT, ZT + 0.05, CR, skip='bdlr', lo='front', o=WC)
RP = [(-0.02, -0.42), (0.05, -0.42), (0.05, -0.30), (0.09, -0.26), (0.09, -0.14), (0.47, -0.14), (0.47, -0.04), (0.56, 0.05), (0.56, 0.12)]
RT = [(0.56, 0.12), (0.59, 0.12), (0.59, 0.155), (-0.20, 0.155)]
for s in (-1, 1):
    A, B = (s * (HW + 0.46), GA - (HW + 0.46) * sl), (0, GA)
    t.rake('plaster', A, B, RP, ZT, CR, o=WC); t.rake('tin', A, B, RT, ZT, TIN)
    f = lambda x: A[1] + (HW + 0.46 - abs(x)) * sl
    t.dentils('plaster', *sorted((s * 0.25, s * (HW - 0.9))), 0.3, 0.14, -0.25, -0.145, ZT + 0.08, ZT + 0.27, CR, slope=f, o=WC)
def lunette(h, cy, r, z, kind, col, o, n=16, frame=FR):
    A = [PI - PI * i / n for i in range(n + 1)]
    h.grid(kind, [[(r * math.cos(a), cy, z) for a in A], [(r * math.cos(a), cy + r * math.sin(a), z) for a in A]], col, (0, 0, 1), o=o)
cy, r = G0 + 0.36, 1.18
lunette(t, cy, r, ZT + 0.015, 'pane', 0xffffff, dict(xy=(-r, cy, 2 * r), win=dict(bars=(tuple(r + r * k / 4 for k in (-3, -2, -1, 0, 1, 2, 3)), (0.33, 0.66)), bw=0.022, frame=0xf1f0ec, curtain=0)))
A = [PI * i / 16 for i in range(17)]
t.grid('plaster', [[((r + 0.16) * math.cos(a), cy + (r + 0.16) * math.sin(a), ZT + 0.10) for a in A], [(r * math.cos(a), cy + r * math.sin(a), ZT + 0.10) for a in A]], CR, (0, 0, 1), lo=None)
t.grid('plaster', [[(r * math.cos(a), cy + r * math.sin(a), ZT) for a in A], [(r * math.cos(a), cy + r * math.sin(a), ZT + 0.10) for a in A]], CR, (0, -1, 0), lo=None)
t.box('plaster', -r - 0.2, r + 0.2, cy - 0.1, cy, ZT, ZT + 0.12, CR, skip='bd', lo='front')
N = 13
for k in range(N):                                                      # the ring's blocks, long and short, the one in the middle up to the peak
    a0, a1 = PI * k / N + 0.012, PI * (k + 1) / N - 0.012; mid = k == N // 2
    t.wedge('plaster', 0, cy, r + 0.17, r + (0.86 if k % 2 else 0.66), a0, a1, ZT, ZT + (0.16 if k % 2 else 0.13), CR, o=dict(dirt=0.3, mud=0), lo='same')
t.grid('plaster', [[(-0.17, cy + r + 0.15, ZT + 0.24), (0.17, cy + r + 0.15, ZT + 0.24)], [(-0.36, GA - 0.36, ZT + 0.24), (0.36, GA - 0.36, ZT + 0.24)]], CR, (0, 0, 1))
for s in (-1, 1): t.grid('plaster', [[(s * 0.17, cy + r + 0.15, ZT), (s * 0.17, cy + r + 0.15, ZT + 0.24)], [(s * 0.36, GA - 0.36, ZT), (s * 0.36, GA - 0.36, ZT + 0.24)]], CR, (s, 0, 0), lo=None)
# the block's cornice on along its sides over the wings' roofs, 2 m
h = H('mtcorn', 73, dens=0.7); h.sweep('plaster', FP, 0, 2, 0, CR, o=WC); h.sweep('tin', FT, 0, 2, 0, TIN); h.dentils('plaster', 0, 2, 0.3, 0.14, Y1 + 0.19, Y1 + 0.315, 0.10, 0.27, CR, o=WC)
h.wall('plaster', 0, 2, 4.3, Y1, 0, PE, o=dict(dirt=0.8, mud=0))

# ================================================================ the drum and the dome (x 0, z 0 its middle)
d = H('mdrum', 81, dens=0.72, reach=1.0); R, YB, YT = 4.2, 8.95, 11.15
slope = (11.1 - 7.55) / 8.5; roofy = lambda x: 7.55 + (8.5 - abs(x)) * slope
for q in range(4):
    d.turn(*[(0, R), (R, 0), (0, -R), (-R, 0)][q], 90 * q)
    ws = [Win(x - 0.30, x + 0.30, 9.92, 10.78, depth=0.1, frame=FR, fw=0.045, curtain=0, cross=[(0, 0, 0.6, 0.86), (0.6, 0, 0, 0.86)], bars=((0.3,), ()), bw=0.018, n=i) for i, x in enumerate((-1.44, -0.48, 0.48, 1.44))]
    d.wall('plaster', -R, R, YB, YT, 0, PE, wins=ws, o=dict(dirt=0.8, mud=0, sx=q * 9.0), reveal=CR, sill=(0x9a9da1, 0.05, 0.05, 0.05))
    for x in (-3.1, 3.1): d.disc('plaster', x, 10.32, 0.44, 0, CR, n=18, out=0.045, o=dict(dirt=0.25, mud=0), lo=None)
    pr = [(0, YT - 0.02), (0.06, YT - 0.02), (0.06, YT + 0.10), (0.24, YT + 0.19), (0.24, YT + 0.27), (0.31, YT + 0.33)]
    d.sweep('plaster', pr, -R, R, 0, CR, o=WC, mitre=(1, 1))
    st = [(0.31, YT + 0.33), (0.33, YT + 0.33), (0.33, YT + 0.37)]
    for k in range(3): o0 = 0.33 - 0.33 * (k + 1); y = YT + 0.37 + 0.165 * k; st += [(o0, y + 0.02), (o0, y + 0.165)]
    st += [(-1.9, YT + 1.30)]
    d.sweep('tin', st, -R, R, 0, TIN, mitre=(1, 1), o=dict(old=0.3, seam=0.7, sheet=9))
d.turn()
for s in (-1, 1):                                                       # the roof made whole round the drum's foot
    d.grid('tin', [[(s * 3.9, roofy(3.9) + 0.03, 4.95), (s * 4.95, roofy(4.95) + 0.03, 4.95)], [(s * 3.9, roofy(3.9) + 0.03, -4.95), (s * 4.95, roofy(4.95) + 0.03, -4.95)]], TIN, (0, 1, 0), dens=0.6)
    for z0, z1 in ((3.9, 4.95), (-4.95, -3.9)): d.grid('tin', [[(0, roofy(0) + 0.03, z1), (s * 4.95, roofy(4.95) + 0.03, z1)], [(0, roofy(0) + 0.03, z0), (s * 4.95, roofy(4.95) + 0.03, z0)]], TIN, (0, 1, 0), dens=0.6)
RD, CY = 2.92, YT + 1.02
def ribs(f):
    """The dome's sheets: a standing rib every o['n']th of the way round, lying joints, streaks and moss low down."""
    n = f.o['n']; a = f.S / f.w * n; k = np.floor(a); x = a - k; t = f.T; j = t / 1.25 + 0.5 * np.mod(k, 2); jj = np.floor(j); y = j - jj; w = f.o['circ'] / n * np.maximum(0.12, np.cos(np.clip(t / RD, 0, 1.5)))
    c = f.base * (0.90 + 0.17 * _lat(k, jj, f.seed))[..., None] * (1 + 0.10 * (fbm(f.S * 1.2, t, f.seed + 1, 4) - 0.5))[..., None]
    d_ = np.minimum(x, 1 - x) * w; c = mix(c, c * 1.12, sm(0.045, 0.028, d_)); c = mix(c, c * 0.42, sm(0.022, 0.010, np.abs(d_ - 0.045)) * (x < 0.5) * 0.8)
    c = mix(c, c * 0.6, sm(0.022, 0.006, np.minimum(y, 1 - y) * 1.25))
    c = mix(c, rgb(0x74785f), sm(0.55, 0.75, fbm(f.S * 2, t * 2.2, f.seed + 4, 5)) * sm(1.4, 0.2, t) * 0.55)
    f.r, f.m = 0.4, 0.3; return c, np.zeros(f.S.shape)
kit.PAINT['ribs'] = ribs; kit.ROUGH['ribs'] = 0.4
arc = [0.0, 0.24, 0.48, 0.72, 0.95, 1.16, 1.30]
d.lathe('ribs', 0, 0, [(RD * math.cos(a), CY + RD * math.sin(a)) for a in arc], 32, 0xc4cace, lo_n=14, lo_prof=[(RD * math.cos(a), CY + RD * math.sin(a)) for a in arc[::2]], o=dict(n=32, circ=2 * PI * RD), dens=1.0)
y = CY + RD * math.sin(1.30); q = RD * math.cos(1.30)
d.lathe('painted', 0, 0, [(q + 0.05, y - 0.10), (q + 0.10, y - 0.04), (q + 0.10, y + 0.14), (q + 0.02, y + 0.16)], 24, TIN, lo_n=10, o=dict(chips=0.9, mud=0))
d.grid('painted', [[((q + 0.04) * c * math.cos(a), y + 0.16 + 0.05 * (1 - c), (q + 0.04) * c * math.sin(a)) for a in [2 * PI * i / 16 for i in range(17)]] for c in (1.0, 0.02)], TIN, (0, 1, 0), o=dict(chips=0.9, mud=0))

# ================================================================ an end pavilion (x 0 its middle, z 0 the block's gable: eaves 4.55, ridge 7.0)
PW, PZ, PB = 4.46, 0.12, -2.0
PF = 0.32                                                               # the porch's floor
p = H('mpav', 91, dens=0.9, reach=1.3, near=[(x, -0.28, 0.24, 3.3) for x in (-3.95, -1.32, 1.32, 3.95)])
p.grid('stone_', [[(-PW - 0.1, PF, PZ + 0.15), (PW + 0.1, PF, PZ + 0.15)], [(-PW - 0.1, PF, PB), (PW + 0.1, PF, PB)]], ST, (0, 1, 0), o=dict(w=0.9, moss=0.4), dens=0.6)
p.wall('stone_', -PW - 0.1, PW + 0.1, LO, PF, PZ + 0.15, ST, o=dict(w=1.2, moss=0.7), dens=0.7)
for s in (-1, 1): p.grid('stone_', [[(s * (PW + 0.1), LO, PZ + 0.15), (s * (PW + 0.1), LO, PB)], [(s * (PW + 0.1), PF, PZ + 0.15), (s * (PW + 0.1), PF, PB)]], ST, (s, 0, 0), dens=0.7)
NW = 0.64                                                               # the niche: a shallow half round, its shell above
p.wall('plaster', -PW, PW, PF, 3.3, PB, 0xe7c5ab, wins=[Win(-NW, NW, 0.58, 2.45, arch=True, depth=0.02, open=True)], o=dict(base=(0.55, PL), foot=0.4, dirt=0.4, mud=0.5))
A = [PI - PI * i / 10 for i in range(11)]
p.grid('plaster', [[(NW * math.cos(a), y, PB - 0.34 * math.sin(a)) for a in A] for y in (0.58, 1.5, 2.45)], 0xe4e2df, (0, 0, 1), smooth=True, lo=None, o=dict(dirt=0.6, mud=0.8))
p.grid('plaster', [[(NW * math.cos(a) * math.cos(b), 2.45 + NW * math.sin(b), PB - 0.34 * math.sin(a) * math.cos(b)) for a in A] for b in (0, 0.5, 1.0, 1.45)], 0xe4e2df, (0, -0.5, 1), smooth=True, lo=None, o=dict(dirt=0.3, mud=0))
p.grid('plaster', [[(-NW, 0.58, PB), (NW, 0.58, PB)], [(-NW, 0.58, PB - 0.34), (NW, 0.58, PB - 0.34)]], 0xc9c6c1, (0, 1, 0), lo=None)
p.disc('relief', 0, 1.35, 0.17, PB - 0.33, 0xb9b2a4, n=12, out=0.05, lo=None, o=dict(at=(0, 1.35), blobs=[(0, 0, 0.06, 0.06, 0, 0.05)] + [(0.105 * math.cos(q * PI / 3), 0.105 * math.sin(q * PI / 3), 0.05, 0.03, q * PI / 3, 0.035) for q in range(6)], ground=0x9a9184))
for s in (-1, 1):
    p.disc('plaster', s * 2.62, 2.4, 0.46, PB, 0xe9e6e1, n=20, out=0.05, o=dict(dirt=0.3, mud=0))
    p.box('plaster', *sorted((s * (PW - 0.5), s * PW)), PF, 3.3, PB, PB + 0.08, CR, skip='bdu', lo='front', o=dict(base=(0.55, PL), foot=0.4, dirt=0.6), name=f'anta')
p.grid('plaster', [[(-PW, 3.3, PZ), (PW, 3.3, PZ)], [(-PW, 3.3, PB), (PW, 3.3, PB)]], CR2, (0, -1, 0), o=dict(dirt=0.2, mud=0), dens=0.5)
for q, (x0, x1, tx, tz, dg) in enumerate(((-PW, PW, 0, PZ, 0), (0, PZ - PB, PW, PZ, 90), (0, PZ - PB, -PW, PB, -90))):
    p.turn(tx, tz, dg); m = ((1, 1), (1, 0), (0, 1))[q]
    p.wall('plaster', x0, x1, 3.3, 3.70, 0, CR, o=WC)
    cornice(p, x0, x1, 0, CP, CT if q else CT[:3], mitre=m)
p.turn()
p.grid('tin', [[(-PW - 0.40, 4.285, PZ + 0.40), (PW + 0.40, 4.285, PZ + 0.40)], [(-PW, 4.33, -0.2), (PW, 4.33, -0.2)]], TIN, (0, 1, 0))
P0, PA, zt = 4.30, 6.92, -0.16; sl = 0.572
for s in (-1, 1):
    xs = [s * PW * i / 6 for i in range(7)]
    p.grid('plaster', [[(x, P0 - 0.03, zt) for x in xs], [(x, max(P0 - 0.02, PA - abs(x) * sl), zt) for x in xs]], 0xeaceb4, (0, 0, 1), o=dict(dirt=0.5, mud=0, sx=4 + s * 4), lo=[[(0, P0 - 0.03, zt), (s * PW, P0 - 0.03, zt)], [(0, PA, zt), (s * PW, P0 - 0.02, zt)]])
    A_, B_ = (s * (PW + 0.40), PA - (PW + 0.40) * sl), (0, PA)
    rp = [(-0.02, -0.33), (0.04, -0.33), (0.04, -0.23), (0.07, -0.20), (0.07, -0.11), (0.36, -0.11), (0.36, -0.03), (0.43, 0.04), (0.43, 0.10)]; rt = [(0.43, 0.10), (0.46, 0.10), (0.46, 0.125), (-0.16, 0.125)]
    p.rake('plaster', A_, B_, rp, zt, CR, o=WC); p.rake('tin', A_, B_, rt, zt, TIN)
    f = lambda x: A_[1] + (PW + 0.40 - abs(x)) * sl
    p.dentils('plaster', *sorted((s * 0.2, s * (PW - 0.6))), 0.24, 0.10, -0.195, -0.115, zt + 0.06, zt + 0.22, CR, slope=f, o=WC)
# its relief: two seated figures under a half round, on a slab, the wedge stone over it
rr, ry = 0.92, P0 + 0.34
fig = lambda m, x, y: [(x, y + 0.30, 0.13, 0.22, 0.15 * m, 0.10), (x + 0.02 * m, y + 0.60, 0.075, 0.09, 0, 0.09), (x - 0.17 * m, y + 0.10, 0.24, 0.09, -0.12 * m, 0.09), (x - 0.38 * m, y + 0.05, 0.08, 0.14, 0.4 * m, 0.08), (x - 0.13 * m, y + 0.36, 0.20, 0.05, -0.55 * m, 0.08), (x + 0.15 * m, y + 0.30, 0.05, 0.20, -0.5 * m, 0.07)]
A = [PI * i / 16 for i in range(17)]
B = fig(1, 1.20, 0.05) + fig(-1, 0.62, 0.02) + [(0.92, 0.12, 0.24, 0.10, 0, 0.08), (0.90, 0.42, 0.10, 0.12, 0.3, 0.06)]
ys = [(-rr + 2 * rr * i / 16) for i in range(17)]
p.grid('relief', [[(x, ry, zt + 0.03) for x in ys], [(x, ry + math.sqrt(max(0, rr * rr - x * x)) + 0.001, zt + 0.03) for x in ys]], 0xedebe6, (0, 0, 1), o=dict(blobs=B, ground=0xa3aab0, at=(-rr, ry)), dens=1.6)
p.grid('plaster', [[((rr + 0.09) * math.cos(a), ry + (rr + 0.09) * math.sin(a), zt + 0.09) for a in A], [(rr * math.cos(a), ry + rr * math.sin(a), zt + 0.09) for a in A]], CR, (0, 0, 1), lo=None)
p.box('plaster', -rr - 0.2, rr + 0.2, ry - 0.16, ry, zt, zt + 0.16, CR, skip='bd', lo='front', o=WC)
p.grid('plaster', [[(-0.13, ry + rr + 0.02, zt + 0.16), (0.13, ry + rr + 0.02, zt + 0.16)], [(-0.25, PA - 0.30, zt + 0.16), (0.25, PA - 0.30, zt + 0.16)]], CR, (0, 0, 1))
for s in (-1, 1): p.grid('plaster', [[(s * 0.13, ry + rr + 0.02, zt), (s * 0.13, ry + rr + 0.02, zt + 0.16)], [(s * 0.25, PA - 0.30, zt), (s * 0.25, PA - 0.30, zt + 0.16)]], CR, (s, 0, 0), lo=None)

if __name__ == '__main__':
    bake_page('mud', [u for h in U for u in h.units()], size=2048, samples=40, reach=1.2)
