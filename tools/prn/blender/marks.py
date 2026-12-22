"""Pärnu's landmarks for the preview (?city=parnu&fin=1), after Endla (endla.py): the Concert Hall, its ribbed steel between
tall strips of window, the glass front round the foyer, the white rim of its slanting roof with the name on it, the walk
that goes round it on columns and out along the car park; and Tallinn Gate, both its fronts and the passage through it.

    python tools/prn/blender/marks.py [--nopack] [--keepao] [--flat]

Looked at while modelling (never copied): photographs from passing cars (Mapillary) and the Land Board's oblique air photos of
2023 and 2024; outlines and heights are the map blocks' own. The hall's heights are from y 2.0 in the game, the gate's from 2.6.
The game lays them in src/world/prn/marksfine.js."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from endla import strokes
from kit import bake_page, cells, fbm, mix, rgb, sm, vn, _lat
from house import House, Win, PI

U = []
STEEL, ALU, CONC, WHITE = 0xb3b7ba, 0xcfd2d3, 0xb6b2aa, 0xe6e6e3
HT = 25.4                                                             # a wall unit's height (cut to the slanting roof in the game)
DECK = 4.6                                                            # the walk's floor
co = dict(mud=0, chips=0.95, dirt=0.35)


def H(*a, **k):
    h = House(*a, **k); U.append(h); return h


# ---------------------------------------------------------------- paints
RIB = ((0, 0.10), (0.10, 0.155), (0.155, 0.245), (0.245, 0.30))       # a rib's crest, side, trough, side (m along the wall), 0.30 in all


def ribs(f):
    """Folded steel sheet, bare silver: the troughs in shade, each sheet a shade of its own, its lying joints and screws, rain."""
    n = f.o['n']; q = np.mod(f.S / f.w * n, 1.0); L = f.o.get('fold', 0.36)                # (0.10 crest, 0.08 side, 0.09 trough, 0.09 side of 0.36 folded)
    a, b, c_ = 0.10 / L, 0.18 / L, 0.27 / L
    up = sm(b, a, q) + sm(c_, 1.0, q); T, sd = f.T, f.seed; S = f.S * 0.30 / L
    sheet = np.floor(f.S / f.w * n / 4.0); row = np.floor(T / 6.2 + 0.31 * np.mod(sheet, 2))
    c = np.broadcast_to(f.base, f.S.shape + (3,)) * (0.96 + 0.08 * _lat(sheet, row, sd))[..., None]
    c = c * (0.62 + 0.42 * np.clip(up, 0, 1))[..., None] * (1 + 0.08 * (fbm(S * 1.4, T * 0.5, sd, 4) - 0.5))[..., None]
    st = sm(0.52, 0.9, vn(S * 13, T * 0.22, sd + 4)) * (0.35 + 0.65 * sm(6.0, 0.0, f.h - T)); c = mix(c, c * rgb(0xbfb9b1), st * 0.45)
    j = T / 6.2 + 0.31 * np.mod(sheet, 2); dj = np.abs(j - np.round(j)) * 6.2; c = mix(c, c * 0.66, sm(0.020, 0.006, dj))
    k = T / 1.55; dy = np.abs(k - np.round(k)) * 1.55; c = mix(c, c * 0.70, sm(0.022, 0.010, np.hypot(dy, (q - 0.5 * a) * L)))                # screws on the crests
    c = mix(c, c * rgb(0xa79d92), sm(1.4, 0.0, T - f.o.get('foot', 0.0)) * 0.30 * (0.5 + fbm(S * 3, T * 2, sd + 7, 3)))
    f.r = 0.36 + 0.18 * st; f.m = 0.55
    return c, np.zeros(f.S.shape)


def foyer(f):
    """The glass front, the foyer behind it: floors as pale bands with a glass rail over them, round white columns, warm lamps
    under each floor, the coloured back wall far in; a joint at each o['xs'], o['ys'], the sky in the upper panes."""
    S, T, sd = f.S, f.T, f.seed; t = T / f.h; X = S + f.o.get('sx', 0.0)
    c = np.broadcast_to(rgb(0x3a444d), S.shape + (3,)) * (0.86 + 0.30 * fbm(X * 0.5, T * 0.4, sd, 3))[..., None]
    fl = f.o['floors']
    for i, y in enumerate(fl):
        up = T - y; nxt = fl[i + 1] if i + 1 < len(fl) else 99
        inn = (up > 0) * (T < nxt)
        wall = (0x8c5a4e, 0x79675c, 0x6d5f63)[i % 3]                                                        # what stands far in on this floor
        c = mix(c, rgb(wall) * (0.55 + 0.30 * vn(X * 0.9, T * 0 + i, sd + 3))[..., None], inn * sm(0.42, 0.56, fbm(X * 0.35 + i * 3, T * 0.05, sd + 5, 3)) * 0.55)
        c = mix(c, rgb(0xe3b987), sm(1.1, 0.0, nxt - T) * inn * 0.30)
        lamp = sm(0.10, 0.03, np.hypot(np.mod(X + i * 0.4, 1.2) - 0.6, (nxt - 0.50 - T) * 1.5)); c = mix(c, rgb(0xf4d8a8), lamp * inn * 0.8)
        c = mix(c, rgb(0x9fc0bd) * 0.86, sm(1.02, 0.98, up) * inn * 0.42); c = mix(c, rgb(0xcbbb9c), sm(0.05, 0.02, np.abs(up - 1.02)) * 0.8)                # the glass rail and its handrail
        c = mix(c, rgb(0xc7cbc9) * (0.9 + 0.12 * vn(X * 2, T * 0, sd))[..., None], sm(0.02, 0.0, up) * sm(-0.42, -0.38, up))
    for x in f.o.get('cols', ()): c = mix(c, rgb(0xcfd1cf) * (0.62 + 0.42 * np.clip(1 - np.abs(S - x + 0.05) / 0.2, 0, 1))[..., None], sm(0.21, 0.18, np.abs(S - x)) * 0.86)
    tree = sm(0.48, 0.66, fbm(X * 0.4 + sd, T * 0.35, sd + 9, 5) + 0.30 * (0.35 - t)); c = mix(c, c * 0.62, tree * 0.55)
    c = mix(c, rgb(0xa9bccb), np.clip(0.08 + 0.34 * t * t + 0.25 * sm(0.55, 0.85, fbm(X * 0.22, T * 0.16, sd + 11, 3)) * t, 0, 0.5))
    n = _lat(np.searchsorted(f.o['xs'], S.ravel()).reshape(S.shape).astype(float), np.searchsorted(f.o['ys'], T.ravel()).reshape(S.shape).astype(float), sd); c = c * (0.90 + 0.20 * n)[..., None]
    for x in f.o['xs']: c = mix(c, rgb(0x2b2f33), sm(0.036, 0.028, np.abs(S - x)))
    for y in f.o['ys']: c = mix(c, rgb(0x2b2f33), sm(0.036, 0.028, np.abs(T - y)))
    f.r = 0.06; return c, np.zeros(S.shape)


def strip(f):
    """A tall narrow window: panes with a blind down here and there, a grey panel at each floor."""
    S, T, sd = f.S, f.T, f.seed; ys = np.array(f.o['ys']); k = np.clip(np.searchsorted(ys, T.ravel()).reshape(T.shape) - 1, 0, len(ys) - 1); n = _lat(k.astype(float), k * 0.0 + 1, sd)
    y0 = ys[k]; y1 = np.append(ys, f.h)[k + 1]; t = (T - y0) / np.maximum(0.05, y1 - y0)
    c = rgb(0x47535d) * (0.70 + 0.55 * t + 0.18 * (n - 0.5))[..., None]
    c = mix(c, rgb(0xa9bccb), 0.30 * sm(0.4, 0.9, t) * (0.5 + n)); tree = sm(0.48, 0.62, fbm(S * 0.9 + sd, T * 0.6, sd, 4)); c = mix(c, c * 0.62, tree * 0.5)
    blind = (n > 0.62) * sm(1 - (n - 0.55) * 1.5, 1 - (n - 0.55) * 1.5 + 0.015, t); c = mix(c, rgb(0xd5d2c8) * (0.90 + 0.10 * np.sin(T * 120))[..., None], blind * 0.8)
    spand = np.isin(k, f.o.get('spand', ())); c = np.where(spand[..., None], rgb(0x7f868b) * (0.92 + 0.1 * fbm(S * 3, T * 3, sd + 2, 3))[..., None], c)
    c = c * (1 - 0.45 * sm(0.16, 0.0, S) - 0.25 * sm(0.16, 0.0, f.w - S))[..., None]
    f.r = np.where(spand, 0.5, 0.07); return c, np.zeros(S.shape)


def slats(f):
    """Upright boards, dark and weathered, gaps between them (the store under the walk)."""
    S, T, sd = f.S, f.T, f.seed; w = 0.12; k = np.floor(S / w); x = S / w - k
    c = f.base * (0.80 + 0.36 * _lat(k, k * 0, sd))[..., None] * (0.9 + 0.2 * vn(S * 60, T * 2.2, sd + 1))[..., None]
    c = mix(c, c * 0.25, sm(0.14, 0.08, x) + sm(0.92, 0.97, x) * 0.7); c = mix(c, rgb(0x8d857b), sm(0.7, 0.0, T) * 0.3)
    f.r = 0.9; return c, np.zeros(S.shape)


kit.PAINT.update(ribs=ribs, foyer=foyer, strip=strip, slats=slats)
kit.ROUGH.update(ribs=0.4, foyer=0.06, strip=0.07, slats=0.9)
kit.METAL.update(ribs=0.55)

# ================================================================ the Concert Hall's walls, from the ground (0) to past the roof's edge
FL = (1.2, 5.0, 9.3, 13.6, 17.9, 22.2)
# folded steel, 2.4 m: near the ribs stand out, far one flat face with them painted on
def steel_bay(name, w, sd, y0=0.0):
    h = H(name, sd, dens=0.62, reach=1.0); n = round(w / 0.30); xs = []
    for i in range(n):
        for a, z in ((0.0, 0.05), (0.10, 0.05), (0.155, 0.0), (0.245, 0.0)): xs.append((i * w / n + a * w / n / 0.30, z))
    xs.append((w, 0.05))
    h.grid('ribs', [[(x, y, z) for x, z in xs] for y in (y0, HT)], STEEL, (0, 0, 1), lo=[[(0, y, 0.03), (w, y, 0.03)] for y in (y0, HT)], o=dict(n=n, foot=1.4))
    return h
steel_bay('ksteel', 2.4, 11); steel_bay('kmull', 1.2, 31)
for v in range(2):                                                    # a strip of window, 1.3 m, set in between steel
    h = H(f'kstrip{v}', 41 + v * 9, dens=0.9, reach=0.8); W = 1.3; ys, sp = [0.0], []
    for y in FL:
        for d in ((1.0, 2.9) if v == 0 else (1.6, 2.6)): ys.append(y + d)
        sp.append(len(ys)); ys.append(y + 3.7); ys.append(y + 4.3)
    ys = [y for y in ys if y < HT - 0.3]
    h.grid('strip', [[(0.05, 0, -0.12), (W - 0.05, 0, -0.12)], [(0.05, HT, -0.12), (W - 0.05, HT, -0.12)]], 0x47535d, (0, 0, 1), o=dict(ys=ys, spand=[i for i in sp]))
    for x0, x1, s in ((0.0, 0.05, 'dub'), (W - 0.05, W, 'dub')): h.box('painted', x0, x1, 0, HT, -0.12, 0.09, ALU, skip=s, o=co, name='kjamb')
    for y in ys[1:]: h.box('painted', 0.05, W - 0.05, y - 0.03, y + 0.03, -0.12, -0.05, 0x9da2a5, skip='blr', lo=None, o=co, name='ksbar')
    for i, y in enumerate(FL[:-1]):                                   # an opening light in a white frame, one of them ajar
        if (i + v) % 2: continue
        a, b = (y + 1.0, y + 2.9) if v == 0 else (y + 1.6, y + 2.6)
        for q in ((0.10, 0.17, a + 0.05, b - 0.05), (W - 0.17, W - 0.10, a + 0.05, b - 0.05), (0.17, W - 0.17, a + 0.05, a + 0.12), (0.17, W - 0.17, b - 0.12, b - 0.05)): h.box('painted', *q, -0.12, -0.03, 0xdcdedd, skip='b', lo=None, o=co, name='kcas')
for v in range(3):                                                    # the foyer's glass, 3.6 m in three lights (the third with doors at its foot)
    h = H(f'kglass{v}', 61 + v * 9, dens=0.8, reach=1.0); W = 3.6; xs = (0, 1.2, 2.4, 3.6); ys = [1.3] + [y for f0 in FL for y in (f0 + 1.45, f0 + 2.9, f0 + 4.3) if y < HT - 0.4]
    h.box('concrete', 0, W, 0, 1.3, -0.1, 0.10, CONC, skip='bdlr', o=dict(mud=0.8, top=1.3, foot=0.9))
    h.grid('foyer', [[(0, 1.3, -0.05), (W, 1.3, -0.05)], [(0, HT, -0.05), (W, HT, -0.05)]], 0xffffff, (0, 0, 1), o=dict(xs=xs, ys=[y - 1.3 for y in ys], floors=[y - 1.3 for y in FL], cols=((0.7,), (2.9,), ())[v], sx=v * 7.3))
    for x in (0.0, 1.2, 2.4): h.box('painted', x - 0.035, x + 0.035, 1.3, HT, -0.05, 0.09, 0x8e9497, skip='bdu', lo=None, o=co, name='kfin')
    for y in ys: h.box('painted', 0, W, y - 0.03, y + 0.03, -0.05, 0.03, 0x84898c, skip='blr', lo=None, o=co, name='ktr')
    if v == 2:
        for x in (1.25, 2.45): h.box('painted', x, x + 1.1, 1.3, 1.38, -0.02, 0.07, 0x5a6066, skip='b', lo=None, o=co, name='kdoor'); h.box('steel', x + 0.95, x + 0.99, 2.0, 2.9, 0.06, 0.11, ALU, skip='b', lo=None, name='khandle')
# the roof's rim, 2.4 m: a white roll standing out over the wall (0: where the wall ends), its top running in over the roof
h = H('krim', 91, dens=1.0, reach=1.0)
h.sweep('painted', [(-0.05, -0.50), (0.62, -0.40), (0.80, -0.22), (0.80, 0.02), (0.66, 0.17), (0.40, 0.22)], 0, 2.4, 0, WHITE, o=dict(mud=0, chips=0.97, dirt=0.8, top=0.3))
h.sweep('tin', [(0.40, 0.22), (0.10, 0.17), (-1.3, 0.20)], 0, 2.4, 0, 0xdedfdd, o=dict(old=0.1, seam=2.4))

# ================================================================ the walk on its columns: 3 m of it, its lip outwards (z 0), the slab running in under the wall
def rail(h, w, z, y=DECK, deep=0.0):
    """A steel handrail with thin bars, posts every 1.5 m."""
    for x in np.arange(0.75, w, 1.5): h.box('painted', x - 0.02, x + 0.02, y, y + 1.05, z - 0.02, z + 0.02, 0x9a9fa2, skip='du', lo=None, o=co, name='krp')
    for r, d in ((0.18, 0.012), (0.38, 0.012), (0.58, 0.012), (0.78, 0.012), (1.05, 0.026)): h.box('painted', 0, w, y + r - d, y + r + d, z - d, z + d, 0xa7acae if d < 0.02 else 0xb9bdbe, skip='lr', lo='front' if d > 0.02 else None, o=co, name='krb%d' % (d > 0.02))
def slab(name, sd, deep, back=False, col=True):
    h = H(name, sd, dens=0.85, reach=1.2); w = 3.0; T0 = DECK - 0.42
    h.box('concrete', 0, w, T0, DECK + 0.10, -0.22, 0, 0xaaa69e, skip='blr', o=dict(mud=0, top=DECK + 0.1, runs=0.8, joints=(0.0, w)))
    if back: h.box('concrete', 0, w, T0, DECK + 0.10, -deep, -deep + 0.22, 0xaaa69e, skip='flr', o=dict(mud=0, top=DECK + 0.1, joints=(0.0, w)))
    h.grid('concrete', [[(0, DECK, -0.22), (w, DECK, -0.22)], [(0, DECK, -deep), (w, DECK, -deep)]], 0xb9b5ac, (0, 1, 0), o=dict(mud=0, joints=(0.0, 1.5, w)), dens=0.5)
    h.grid('concrete', [[(0, T0, -deep), (w, T0, -deep)], [(0, T0, -0.22), (w, T0, -0.22)]], 0x9e9a93, (0, -1, 0), o=dict(mud=0), dens=0.4)
    rail(h, w, -0.10)
    if back: rail(h, w, -deep + 0.10)
    if col:
        for z in ((-0.62, -deep + 0.62) if back else (-0.62,)): h.lathe('concrete', 1.5, z, [(0.20, -0.6), (0.20, 1.0), (0.19, 2.6), (0.19, T0)], 12, 0xb4b0a8, lo_n=5, o=dict(mud=0.8, foot=0.5))
    return h
slab('kwalk', 101, 6.2); slab('kwalkn', 107, 6.2, col=False); slab('kramp', 113, 3.8, back=True)
# the ramp's end: its slab closed, a handrail across; and the flight of steps down beside it, 5.4 m long, 1.6 wide, going down along +x
h = H('krend', 121, dens=0.9); h.box('concrete', 0, 3.8, DECK - 0.42, DECK + 0.10, -0.22, 0, 0xaaa69e, skip='blr', o=dict(mud=0, top=DECK + 0.1, runs=0.6)); rail(h, 3.8, -0.10)
h = H('kstair', 127, dens=0.8, reach=1.2); n = 22; r, g = DECK / n, 5.7 / n
for i in range(n):
    y1 = DECK - i * r; x0 = i * g
    h.grid('concrete', [[(x0, y1 - r, 0), (x0 + g, y1 - r, 0)], [(x0, y1 - r, -1.6), (x0 + g, y1 - r, -1.6)]], 0xb7b3ab, (0, 1, 0), o=dict(mud=0.1), name='kst.t', lo='same'); h.grid('concrete', [[(x0, y1 - r, -1.6), (x0, y1 - r, 0)], [(x0, y1, -1.6), (x0, y1, 0)]], 0x9b978f, (1, 0, 0), o=dict(mud=0.1), name='kst.r', lo='same')
for z, nz in ((0.0, 1), (-1.6, -1)):
    h.grid('concrete', [[(0, DECK - 0.55, z), (5.7, -0.55, z)], [(0, DECK, z), (5.7, 0.0, z)]], 0xa7a39b, (0, 0, nz), o=dict(mud=0)); h.a.tube('painted', h._p([(0, DECK + 0.95, z), (5.7, 0.95, z)]), 0.028, 6, 0xb9bdbe, o=co)
    for x in np.arange(0.2, 5.7, 1.35): h.a.tube('painted', h._p([(x, DECK * (1 - x / 5.7) - 0.1, z), (x, DECK * (1 - x / 5.7) + 0.95, z)]), 0.02, 5, 0x9a9fa2, o=co)
h.grid('concrete', [[(0, DECK - 0.55, -1.6), (0, DECK - 0.55, 0)], [(5.7, -0.55, -1.6), (5.7, -0.55, 0)]], 0x8f8b84, (0, -1, 0), o=dict(mud=0), dens=0.5)
# the white fin the steps end at, leaning (c. 4.6 m), across the way (its broad side to +z)
h = H('kfinw', 131, dens=0.9)
for z, nz in ((0.16, 1), (-0.16, -1)): h.grid('plaster', [[(0, -0.5, z), (2.6, -0.5, z)], [(0.9, 5.1, z), (1.5, 5.1, z)]], 0xdcdad4, (0, 0, nz), o=dict(mud=0.8, dirt=1.0))
for a, b in (((0, -0.5), (0.9, 5.1)), ((1.5, 5.1), (2.6, -0.5)), ((0.9, 5.1), (1.5, 5.1))): h.grid('plaster', [[(*a, 0.16), (*a, -0.16)], [(*b, 0.16), (*b, -0.16)]], 0xd3d1cb, (b[1] - a[1] if a[0] < 1 and b[0] < 1 else 1, 0.3 if a[1] != b[1] else 1, 0) if not (a[0] == 0) else (-1, 0.2, 0), o=dict(mud=0.8))
# the ground storey under the walk, 3 m: dark upright boards with a door, cast concrete with a tall window, a gate of steel mesh
o = dict(mud=0.8, foot=0.6, top=DECK)
for v in range(3):
    h = H(f'kunder{v}', 141 + v * 7, dens=0.8, reach=1.4); W = 3.0; T1 = DECK - 0.4
    if v == 0:
        h.grid('slats', [[(0, -0.6, 0), (W, -0.6, 0)], [(0, T1, 0), (W, T1, 0)]], 0x5b4d44, (0, 0, 1))
        for x in (0.0, 1.5): h.box('painted', x - 0.05, x + 0.05, -0.6, T1, 0, 0.09, 0x4a4e52, skip='bdu', o=co, name='kup')
    elif v == 1:
        h.wall('concrete', 0, W, -0.6, T1, 0.04, CONC, wins=[Win(1.75, 2.75, 0.6, 3.4, depth=0.14, frame=0x5a6066, mull=(), trans=[2.0], curtain=0)], o=o)
    else:
        h.box('concrete', 0, 0.9, -0.6, T1, 0, 0.14, CONC, skip='bdu', o=o); h.grid('flat', [[(0.9, -0.6, -0.02), (W, -0.6, -0.02)], [(0.9, T1, -0.02), (W, T1, -0.02)]], 0x33363a, (0, 0, 1))
        for x in np.arange(1.0, 3.0, 0.14): h.box('painted', x - 0.011, x + 0.011, 0.45, T1, 0.02, 0.05, 0x7d8285, skip='bdu', lo=None, o=co, name='kmesh')
        for y in (0.5, 2.0, 3.6): h.box('painted', 0.9, W, y - 0.03, y + 0.03, 0.0, 0.05, 0x7d8285, skip='blr', o=co, name='kmeshb')
# the canopy over the doors, 3 m of it: a deep slanting band of concrete-grey boards on white posts that lean
h = H('kcanopy', 171, dens=0.9, reach=1.2); W = 3.0
h.grid('stone_', [[(0, 4.35, 2.9), (W, 4.35, 2.9)], [(0, 5.55, 3.3), (W, 5.55, 3.3)]], 0xa39c95, (0, 0, 1), o=dict(dirt=0.8, mud=0)); h.grid('tin', [[(0, 5.55, 3.3), (W, 5.55, 3.3)], [(0, 5.75, 0), (W, 5.75, 0)]], 0x8f9091, (0, 1, 0), o=dict(old=0.2), dens=0.6)
h.grid('painted', [[(0, 4.45, 0), (W, 4.45, 0)], [(0, 4.35, 2.9), (W, 4.35, 2.9)]], 0xd8d6d0, (0, -1, 0), o=co, dens=0.6)
for x in (0.75, 2.25): h.grid('flat', [[(x - 0.12, 4.36, 1.3), (x + 0.12, 4.36, 1.3)], [(x - 0.12, 4.35, 1.54), (x + 0.12, 4.35, 1.54)]], 0xf6e7c8, (0, -1, 0), lo=None)
h = H('kpost', 173, dens=0.9); h.a.tube('plaster', h._p([(0, 0.6, 2.35), (0, 2.5, 2.55), (0, 4.4, 2.75)]), 0.14, 10, 0xe2e1dc, o=dict(mud=0.7)); h.b.tube('plaster', h._p([(0, 0.6, 2.35), (0, 4.4, 2.75)]), 0.14, 4, 0xe2e1dc, o=dict(mud=0.7))
# the name on the roof, standing on its frames: 25 m (its foot 0: the rim's top)
h = H('kname', 181, dens=1.3); w = strokes(h, 'PÄRNU KONTSERDIMAJA', 0, 0.35, 0, 1.75, 0.98, 0.21, 0xeceeee, gap=0.36, deep=0.18)
NAMEW = w - 0.36
for x in np.arange(0.4, NAMEW, 1.34):
    h.a.tube('steel', h._p([(x, 0.1, -0.12), (x, 2.0, -0.12)]), 0.03, 5, 0x9a9fa2); h.a.tube('steel', h._p([(x, 1.7, -0.12), (x, 0.0, -1.7)]), 0.025, 5, 0x9a9fa2)
for y in (0.55, 1.65): h.a.box('painted', 0.1, NAMEW - 0.1, y - 0.03, y + 0.03, -0.10, -0.04, 0x9a9fa2, skip='b')
# on the roof: two round vents under hoods, a plant's grey box; on the square: a low seat of cast concrete, 1.5 m of it
h = H('kvent', 191, dens=0.9); h.lathe('steel', 0, 0, [(0.5, -0.3), (0.5, 0.9), (0.85, 0.9), (0.85, 1.25), (0.3, 1.5), (0.02, 1.52)], 14, 0xb9bdbf, lo_n=6, o=dict(rust=0.05))
h = H('kbox', 193, dens=0.8); h.box('sheet', -0.9, 0.9, -0.2, 0.95, -0.6, 0.6, 0x9da0a2, skip='d', o=dict(rib=0.12, mud=0))
h = H('kseat', 195, dens=1.1); h.box('concrete', 0, 1.5, -0.5, 0.46, -0.26, 0.26, 0xc3bfb6, skip='dlr', o=dict(mud=0.6, top=0.46, joints=(0.0, 1.5))); h.box('wood', 0.03, 1.47, 0.46, 0.52, -0.22, 0.22, 0xa98d72, skip='d', lo=None)

# ================================================================ Tallinn Gate: the front to the moat, 13.5 m (x 0 its left end as one stands before it, y 0: 2.6 in the game)
GW, TRIM, STONE, TIN = 0xe8e5dd, 0xf0eee8, 0xb9b3a8, 0xa6adb4
go = dict(dirt=0.9, mud=0.7, mend=0.8, crack=0.6)


def passage(f):
    """What is seen through the arch: the vaulted way's plastered sides falling into shade, the light arch of its other end."""
    s, y = f.S - f.w / 2, f.T; W = f.w / 2; k = 0.46                                        # (the far end is seen k times as big as the near)
    q = np.maximum(np.abs(s) / W, np.where(y > f.h - W, np.hypot(s, y - (f.h - W)) / W, 0)); far = sm(k + 0.012, k - 0.012, np.where(y > f.h * 0.5, np.hypot(s, np.maximum(0, y - (f.h - W) * 0.78)) / W, np.abs(s) / W)) * (y > 0.62)
    c = np.broadcast_to(rgb(0x8f8a82), f.S.shape + (3,)) * (0.30 + 0.55 * np.clip((q - k) / (1 - k), 0, 1))[..., None] * (0.92 + 0.16 * fbm(f.S * 2, f.T * 2, f.seed, 3))[..., None]
    road = sm(0.0, -0.05, y - 0.62 * np.clip((1 - np.abs(s) / W) / (1 - k), 0, 1)); c = mix(c, rgb(0x6f6a66) * (0.55 + 0.5 * cells(f.S * 7, y * 16, f.seed)[1])[..., None], road)
    sky = mix(np.broadcast_to(rgb(0x8c9a72), c.shape) * (0.75 + 0.5 * fbm(f.S * 5, f.T * 5, f.seed + 2, 4))[..., None], rgb(0xe4d9d2), sm(1.7, 2.4, y + 0.5 * fbm(f.S * 3, f.T * 3, f.seed + 4, 3)))
    f.r = 0.9; return mix(c, sky, far), np.zeros(f.S.shape)


kit.PAINT.update(passage=passage); kit.ROUGH.update(passage=0.95)


def pilaster(h, x, w, y0, y1, out=0.14):
    """A flat pilaster: a base of two steps, its shaft with a sunk field, a small capital."""
    b = lambda a, y2, y3, o_, k: h.box('plaster', x - a, x + w + a, y2, y3, 0, o_, TRIM, skip='b', lo='front', o=dict(dirt=0.6, mud=0.5 if y2 < 1 else 0), name=f'gp{w:.2f}{k}')
    b(0.10, y0, y0 + 0.30, out + 0.10, 'a'); b(0.05, y0 + 0.30, y0 + 0.42, out + 0.05, 'b'); b(0.0, y0 + 0.42, y1 - 0.45, out, 's')
    b(0.04, y1 - 0.45, y1 - 0.36, out + 0.04, 'c'); b(0.02, y1 - 0.36, y1 - 0.14, out + 0.02, 'd'); b(0.10, y1 - 0.14, y1, out + 0.10, 'e')


def lattice(h, cx, w, ys, z):
    """The iron gate in the arch: two leaves of slim bars, a round rosette at each leaf's middle, spear heads along the top."""
    r = w / 2; o_ = dict(mud=0, chips=0.7, dirt=0.4); c = 0x34373b
    top = lambda x: ys + math.sqrt(max(0.0, r * r - (x - cx) ** 2)) - 0.03
    for i in range(1, 16):
        x = cx - r + w * i / 16; h.box('painted', x - 0.012, x + 0.012, 0.05, top(x), z - 0.012, z + 0.012, c, skip='bdu', lo=None, o=o_, name='glb')
    for y in (0.18, 1.15, 2.05, ys): h.box('painted', cx - r, cx + r, y - 0.025, y + 0.025, z - 0.018, z + 0.018, c, skip='blr', lo=None, o=o_, name='glh')
    for s in (-0.5, 0.5):
        A = [2 * PI * i / 14 for i in range(15)]
        for q in (0.40, 0.20): h.a.tube('painted', h._p([(cx + s * r + q * math.cos(a), 1.6 + q * math.sin(a), z + 0.015) for a in A]), 0.014, 4, c, o=o_)
    h.box('painted', cx - 0.03, cx + 0.03, 0.05, ys + r - 0.03, z - 0.03, z + 0.03, c, skip='bdu', lo=None, o=o_, name='glm')


def archway(h, cx, w, ys, kd=0.62):
    """The arch's own dressings: impost blocks, a ring of wedge stones with its key, the gate in it, the way behind."""
    r = w / 2; n = 13
    for i in range(n):
        a0, a1 = PI * i / n, PI * (i + 1) / n; key = i == n // 2
        h.wedge('plaster', cx, ys, r, r + (0.52 if key else 0.36), a0 + 0.012, a1 - 0.012, 0, 0.13 if key else 0.08, TRIM, o=dict(dirt=0.6, mud=0), lo='same')
    for s in (-1, 1):
        x0 = cx + s * (r + 0.18); h.box('plaster', x0 - 0.24, x0 + 0.24, ys - 0.20, ys, 0, 0.13, TRIM, skip='b', lo='front', o=dict(dirt=0.7, mud=0), name='gimp'); h.box('plaster', x0 - 0.18, x0 + 0.18, -0.6, ys - 0.20, 0, 0.07, TRIM, skip='bdu', lo='front', o=dict(dirt=0.8, mud=0.8), name='gjam')
    lattice(h, cx, w, ys, -0.30)
    h.grid('passage', [[(cx - r - 0.3, -0.6, -kd), (cx + r + 0.3, -0.6, -kd)], [(cx - r - 0.3, ys + r + 0.3, -kd), (cx + r + 0.3, ys + r + 0.3, -kd)]], 0x8f8a82, (0, 0, 1), lo=None)


h = H('ggate', 201, dens=1.15, reach=1.6); W = 13.5; cx = W / 2
side = dict(depth=0.22, frame=0x6f655c, glass=0x3d4650, curtain=0, bars=((0.33, 0.66), (0.5, 1.0)))
h.wall('plaster', 0, W, -0.8, 6.7, 0, GW, wins=[Win(cx - 1.8, cx + 1.8, -0.8, 2.6, arch=True, open=True, depth=0.62, seg=16)] + [Win(x, x + 1.0, 1.35, 2.85, **side, n=i * 3) for i, x in enumerate((2.0, W - 3.0))], o=dict(go, base=(-0.1 + 0.8, 0xc9c4ba)))
archway(h, cx, 3.6, 2.6)
for x in (0.25, 3.35): pilaster(h, x, 0.85, -0.1, 6.55); pilaster(h, W - x - 0.85, 0.85, -0.1, 6.55)
for x in (1.75, W - 3.25):                                            # the small windows' frames
    h.box('plaster', x, x + 1.5, 2.85, 3.05, 0, 0.09, TRIM, skip='b', lo='front', o=dict(mud=0), name='gwf'); h.box('stone_', x, x + 1.5, 1.18, 1.35, 0, 0.13, STONE, skip='b', lo='front', name='gws')
    h.box('plaster', x + 0.05, x + 0.25, 1.35, 2.85, 0, 0.06, TRIM, skip='bdu', lo='front', o=dict(mud=0), name='gwl'); h.box('plaster', x + 1.25, x + 1.45, 1.35, 2.85, 0, 0.06, TRIM, skip='bdu', lo='front', o=dict(mud=0), name='gwl')
for i, (a, b) in enumerate(((-0.12, cx - 1.85), (cx + 1.85, W + 0.12))): h.box('stone_', a, b, -0.8, -0.1, 0, 0.30, STONE, skip='bd', lo='front', o=dict(mud=0.9, w=1.1), name=f'gfoot{i}')
# the entablature: architrave, frieze, dentils, a cornice under tin; its ends go round the corners
h.box('plaster', 0, W, 6.45, 6.75, 0, 0.18, TRIM, skip='bu', lo='front', o=dict(mud=0)); h.box('plaster', 0, W, 6.75, 7.20, 0, 0.12, GW, skip='bu', lo='front', o=dict(mud=0, dirt=0.8))
h.dentils('plaster', 0.1, W - 0.1, 0.26, 0.13, 7.20, 7.34, 0.12, 0.30, TRIM, o=dict(mud=0))
h.sweep('plaster', [(0.12, 7.20), (0.16, 7.34), (0.34, 7.36), (0.40, 7.50), (0.56, 7.56), (0.60, 7.70)], -0.02, W + 0.02, 0, TRIM, ends='lr', o=dict(mud=0, dirt=1.0))
h.sweep('tin', [(0.60, 7.70), (0.63, 7.70), (0.63, 7.74), (0.0, 7.88)], -0.05, W + 0.05, 0, TIN, o=dict(old=0.15, seam=1.2))
# the gable over it: a pedestal at each end, a hollow sweep up from it, a great round head; tin along its top
def outline():
    P = [(0.0, 7.7), (0.0, 8.35), (1.25, 8.35), (1.25, 8.05)]
    P += [(1.25 + 2.35 * math.sin(a), 8.05 + 1.35 * (1 - math.cos(a))) for a in [PI / 2 * i / 8 for i in range(1, 9)]]
    P += [(3.60, 9.62), (3.92, 9.62)]
    c0, r0 = (cx, 8.95), 2.83; a0 = PI - math.asin((9.62 - 8.95) / r0)
    return P + [(c0[0] + r0 * math.cos(a), c0[1] + r0 * math.sin(a)) for a in [a0 - (a0 - PI / 2) * i / 9 for i in range(1, 10)]]
L = outline(); full = L + [(W - x, y) for x, y in L[::-1][1:]]
xs = [p[0] for p in full]
h.grid('plaster', [[(x, 7.6, 0.02) for x, y in full], [(x, y, 0.02) for x, y in full]], GW, (0, 0, 1), o=dict(go, mud=0, sx=3)); h.grid('plaster', [[(x, 7.6, -0.5) for x, y in full], [(x, y, -0.5) for x, y in full]], GW, (0, 0, -1), o=dict(go, mud=0, sx=9), dens=0.6)
for (ax, ay), (bx, by) in zip(full, full[1:]):                        # its edge, and a lip of tin over it
    d = math.hypot(bx - ax, by - ay)
    if d < 1e-3: continue
    nx, ny = -(by - ay) / d, (bx - ax) / d
    h.grid('tin' if ny > 0.05 else 'plaster', [[(ax + nx * 0.05, ay + ny * 0.05, 0.14), (bx + nx * 0.05, by + ny * 0.05, 0.14)], [(ax + nx * 0.05, ay + ny * 0.05, -0.62), (bx + nx * 0.05, by + ny * 0.05, -0.62)]], TIN if ny > 0.05 else GW, (nx, ny, 0), o=dict(old=0.15, seam=9, mud=0), name=None)
    if ny > 0.05: h.grid('plaster', [[(ax - nx * 0.20, ay - ny * 0.20, 0.10), (bx - nx * 0.20, by - ny * 0.20, 0.10)], [(ax + nx * 0.05, ay + ny * 0.05, 0.14), (bx + nx * 0.05, by + ny * 0.05, 0.14)]], TRIM, (0, 0, 1), o=dict(mud=0, dirt=1.0)); h.grid('plaster', [[(ax - nx * 0.20, ay - ny * 0.20, 0.02), (bx - nx * 0.20, by - ny * 0.20, 0.02)], [(ax - nx * 0.20, ay - ny * 0.20, 0.10), (bx - nx * 0.20, by - ny * 0.20, 0.10)]], TRIM, (-nx, -ny, 0.2), lo=None, o=dict(mud=0))
# in the round head a shallow field with a wreathed shield (no arms on it)
h.disc('plaster', cx, 9.55, 0.95, 0.02, TRIM, n=24, out=0.07, o=dict(mud=0, dirt=0.7), r0=0.72); h.disc('plaster', cx, 9.55, 0.72, 0.02, 0xdcd8cf, n=20, out=0.02, o=dict(mud=0))
h.grid('stone_', [[(cx - 0.12, 9.02, 0.10), (cx + 0.12, 9.02, 0.10)], [(cx - 0.36, 9.35, 0.13), (cx + 0.36, 9.35, 0.13)], [(cx - 0.40, 9.98, 0.13), (cx + 0.40, 9.98, 0.13)]], 0xcfcabf, (0, 0, 1), o=dict(moss=0.05))

# ---------------------------------------------------------------- its front to the town, 8.7 m
h = H('gtown', 221, dens=1.15, reach=1.6); W = 8.75; cx = W / 2
h.wall('plaster', 0, W, -0.6, 6.7, 0, GW, wins=[Win(cx - 1.65, cx + 1.65, -0.6, 2.75, arch=True, open=True, depth=0.62, seg=16)], o=dict(go, base=(1.25, 0xc9c4ba), sx=21))
archway(h, cx, 3.3, 2.75)
for x in (0.15, 1.45): pilaster(h, x, 0.70, 0.3, 6.55); pilaster(h, W - x - 0.70, 0.70, 0.3, 6.55)
h.box('plaster', 0, W, 6.45, 6.75, 0, 0.18, TRIM, skip='bu', lo='front', o=dict(mud=0)); h.box('plaster', 0, W, 6.75, 7.30, 0, 0.12, GW, skip='bu', lo='front', o=dict(mud=0, dirt=0.8))
h.dentils('plaster', 0.1, W - 0.1, 0.26, 0.13, 7.30, 7.44, 0.12, 0.30, TRIM, o=dict(mud=0))
h.sweep('plaster', [(0.12, 7.30), (0.16, 7.44), (0.34, 7.46), (0.40, 7.60), (0.54, 7.66), (0.56, 7.78)], -0.02, W + 0.02, 0, TRIM, ends='lr', o=dict(mud=0, dirt=1.0)); h.sweep('tin', [(0.56, 7.78), (0.0, 7.88)], -0.02, W + 0.02, 0, TIN, o=dict(old=0.15, seam=1.2))
top = 9.72; h.grid('plaster', [[(0, 7.8, 0.02), (cx, 7.8, 0.02), (W, 7.8, 0.02)], [(0, 7.95, 0.02), (cx, top, 0.02), (W, 7.95, 0.02)]], GW, (0, 0, 1), o=dict(go, mud=0, sx=33))
for a, b in (((-0.35, 7.82), (cx, top)), ((W + 0.35, 7.82), (cx, top))):
    h.rake('plaster', a, b, [(0.02, -0.02), (0.20, 0.02), (0.26, 0.16), (0.42, 0.22), (0.44, 0.34)], 0, TRIM, o=dict(mud=0, dirt=1.0)); h.rake('tin', a, b, [(0.44, 0.34), (0.46, 0.38), (-0.25, 0.42)], 0, 0xa8716b, o=dict(old=0.1, seam=9))
h.disc('plaster', cx, 8.65, 0.42, 0.02, TRIM, n=18, out=0.06, o=dict(mud=0), r0=0.28); h.disc('flat', cx, 8.65, 0.28, 0.02, 0x59605f, n=14, out=0.012)

print('name', round(NAMEW, 2))
if __name__ == '__main__':
    bake_page('marks', [u for h in U for u in h.units()], size=2048, samples=40, reach=1.4)
