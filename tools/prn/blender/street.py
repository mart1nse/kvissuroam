"""Pärnu's street and garden things for the preview (?city=parnu&fin=1), one page for the whole town: the white globe lamps
and their balls of flowers, planted borders by the metre (begonias, dusty miller), stone bowls and balls, the Mud Baths'
four-leafed basin, benches, a cycle stand, granite kerbs by the metre.

    python tools/prn/blender/street.py [--nopack] [--keepao] [--flat]

Looked at while modelling (never copied): Martin's photos of the Mud Baths' garden (Sept 2023), the Land Board's oblique air
photos of May 2024. A unit stands with its foot at y 0, its front to +z."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import bake_page, cells, fbm, mix, rgb, sm, vn, _lat
from house import House, PI

U = []


def H(*a, **k):
    h = House(*a, **k); U.append(h); return h


# ---- the Mud Baths' garden
WS = 0xdedad2
h = H('bowl', 101, ground=True)                                          # the fountain's stone bowl under the niche
h.lathe('stone_', 0, 0, [(0.30, 0), (0.33, 0.06), (0.20, 0.14), (0.17, 0.34), (0.22, 0.42), (0.52, 0.62), (0.66, 0.78), (0.70, 0.90), (0.66, 0.92), (0.58, 0.86)], 18, 0xb9b4aa, lo_n=8, o=dict(moss=0.6))
h.grid('stone_', [[(0.6 * c * math.cos(a), 0.86, 0.6 * c * math.sin(a)) for a in [2 * PI * i / 12 for i in range(13)]] for c in (1, 0.02)], 0x77736b, (0, 1, 0), lo=None)
h = H('urn', 103, ground=True)                                           # the shallow bowls beside the steps
h.box('stone_', -0.24, 0.24, 0, 0.22, -0.24, 0.24, WS, skip='d', o=dict(moss=0.4)); h.lathe('stone_', 0, 0, [(0.14, 0.22), (0.12, 0.30), (0.40, 0.42), (0.55, 0.53), (0.57, 0.58), (0.50, 0.57)], 16, WS, lo_n=7, o=dict(moss=0.4))
h.grid('flowers', [[(0.52 * c * math.cos(a), 0.57 + 0.14 * (1 - c * c), 0.52 * c * math.sin(a)) for a in [2 * PI * i / 14 for i in range(15)]] for c in (1, 0.72, 0.4, 0.03)], 0xd56a8c, (0, 1, 0), smooth=True, dens=1.3)
h = H('balls', 105, ground=True); h.box('stone_', -0.2, 0.2, 0, 0.14, -0.2, 0.2, 0xa9a49b, skip='d', o=dict(moss=0.6)); h.lathe('stone_', 0, 0, [(0.27 * math.cos(a), 0.38 + 0.27 * math.sin(a)) for a in np.linspace(-1.2, 1.55, 8)], 14, 0xa9a49b, lo_n=7, o=dict(moss=0.5))
def flowers(f):
    """A mass of begonias: rose, pink and a few pale blossoms over dark leaves; o['kind'] 'silver' dusty miller's felt."""
    S, T, sd = f.S + f.X * 0.0, f.T, f.seed; X, Z = f.X * 1.0, f.Z + f.Y * 0.8
    if f.o.get('kind') == 'silver':
        d, n = cells(S * 26, T * 26, sd); d2, n2 = cells(S * 13 + 5, T * 13, sd + 3)
        c = mix(rgb(0x6b7a70), rgb(0xc9d1cc), np.clip(0.95 - d * 1.35, 0, 1) * (0.7 + 0.4 * n)); c = mix(c, c * 0.55, sm(0.45, 0.75, d2) * 0.7); return mix(c, rgb(0xd9b45f), (d < 0.16) * (n2 > 0.93) * 0.8), np.zeros(S.shape)
    d, n = cells(S * 17, T * 17, sd); d2, n2 = cells(S * 24 + 9, T * 24 + 4, sd + 5)
    leaf = mix(rgb(0x2f4a30), rgb(0x6d8c54), np.clip(1.0 - d2 * 1.5, 0, 1) * (0.55 + 0.6 * n2))
    P = [rgb(q) for q in f.o.get('hues', (0xc9516f, 0xd9688a, 0xe58aa6, 0xb8405e, 0xe9b9c6))]; k = np.floor(n * 4.999).astype(int)
    pet = np.stack([np.choose(k, [q[i] for q in P]) for i in range(3)], -1) * (1.08 - 0.75 * d)[..., None]
    pet = mix(pet, rgb(0xe9c867), sm(0.10, 0.05, d))
    return mix(leaf, pet, sm(0.50, 0.42, d) * (_lat(np.floor(S * 5), np.floor(T * 5), sd + 8) < f.o.get('bloom', 0.93))), np.zeros(S.shape)
kit.PAINT['flowers'] = flowers; kit.ROUGH['flowers'] = 0.9
def border(name, w, hi, seed, o, n=8, m=5):
    """1 m of a planted border: x along, from z 0 (its front edge) back to -w; its two ends' heights alike, so pieces meet."""
    h = H(name, seed, ground=True); rnd = np.random.default_rng(seed); rows = []
    for j in range(m + 1):
        v = j / m; base = hi * math.sin(PI * min(1, max(0.0, 0.10 + 0.80 * v))) ** 0.6 if 0 < j < m else 0.0; row = []
        for i in range(n + 1):
            e = 1.0 if i in (0, n) else 1 + 0.42 * (rnd.random() - 0.5); row.append((i / n, base * e, -w * v + (0 if j in (0, m) or i in (0, n) else 0.05 * (rnd.random() - 0.5))))
        rows.append(row)
    h.grid('flowers', rows, 0xd56a8c, (0, 1, 0), smooth=True, o=o, lo=[[(0, 0, 0), (1, 0, 0)], [(0, hi * 0.95, -w * 0.25), (1, hi * 0.95, -w * 0.25)], [(0, hi * 0.9, -w * 0.75), (1, hi * 0.9, -w * 0.75)], [(0, 0, -w), (1, 0, -w)]], dens=0.9)
    return h
border('beg0', 0.85, 0.33, 111, {}); border('beg1', 0.85, 0.33, 112, {}); border('sil0', 0.7, 0.30, 113, dict(kind='silver')); border('sil1', 0.7, 0.30, 114, dict(kind='silver'))
h = H('lamp', 121, ground=True)                                          # the white globe lamp on its square foot
IW = 0xe6e8ea; io = dict(chips=0.84, dirt=0.4, mud=0.7, top=0.95)
h.box('painted', -0.2, 0.2, 0, 0.92, -0.2, 0.2, IW, skip='d', o=io); h.box('painted', -0.23, 0.23, 0.90, 0.97, -0.23, 0.23, IW, skip='d', lo=None, o=io)
h.lathe('painted', 0, 0, [(0.085, 0.97), (0.075, 1.02), (0.06, 1.05), (0.05, 3.82), (0.085, 3.86), (0.085, 3.94)], 10, IW, lo_n=4, lo_prof=[(0.07, 0.97), (0.05, 3.94)], o=io)
def globe(f): t_ = f.T / f.h; f.r = 0.25; return f.base * (0.93 + 0.1 * t_ + 0.04 * (vn(f.S * 4, f.T * 4, f.seed) - 0.5))[..., None], np.zeros(f.S.shape)
kit.PAINT['globe'] = globe
h.lathe('globe', 0, 0, [(0.24 * math.cos(a), 4.15 + 0.24 * math.sin(a)) for a in np.linspace(-1.35, 1.56, 9)], 14, 0xf4ead2, lo_n=7, lo_prof=[(0.24 * math.cos(a), 4.15 + 0.24 * math.sin(a)) for a in np.linspace(-1.35, 1.56, 5)])
h = H('basket', 123)                                                     # the ball of flowers half way up it (y 0 its middle)
rnd = np.random.default_rng(7); rows = []
for j in range(9):
    v = -1.45 + 2.95 * j / 8; row = [(0.62 * (1 + (0.16 * (rnd.random() - 0.5))) * math.cos(v), a) for a in range(14)]; row.append(row[0]); rows.append([(q * math.cos(2 * PI * i / 14), 0.52 * math.sin(v) - 0.08 * math.cos(v), q * math.sin(2 * PI * i / 14)) for i, (q, _) in enumerate(row)])
h.a.grid('flowers', rows, 0, about=(0, 0, 0), smooth=True, key='basket', o=dict(hues=(0xc9517f, 0xb0406c, 0xd9789c, 0x9a3f78, 0xe3a5bd), bloom=0.8)); h.b.grid('flowers', [[r[i] for i in (0, 2, 4, 6, 8, 10, 12, 14)] for r in rows[::2]], 0, about=(0, 0, 0), smooth=True, key='basket')
h = H('bench', 125, ground=True)                                         # a white slatted bench, 1.9 m
wo = dict(w=0.4, grey=0.1, mud=0.2)
for k in range(4): z = 0.22 - 0.115 * k; h.box('wood', -0.95, 0.95, 0.42, 0.455, z - 0.045, z + 0.045, 0xe9e6df, lo='same' if k == 0 else None, o=wo)
for k in range(3): y = 0.56 + 0.13 * k; z = -0.24 - 0.035 * k; h.box('wood', -0.95, 0.95, y - 0.045, y + 0.045, z - 0.015, z + 0.015, 0xe9e6df, lo='same' if k == 1 else None, o=wo)
for s in (-0.72, 0.72): h.box('concrete', s - 0.05, s + 0.05, 0, 0.42, -0.2, 0.22, 0xcfccc6, lo='same'); h.a.bar('steel', (s, 0.40, -0.18), (s, 0.88, -0.33), 0.045, 0xc3c4c6)
h = H('basin', 127, ground=True, dens=0.8)                               # the garden's middle: a four-leafed stone basin, a figure on a block in it
def leaf4(q): return 1.55 + 0.42 * abs(math.cos(2 * q)) ** 0.7 + 0.06 * math.cos(4 * q)
A = [2 * PI * i / 32 for i in range(33)]; ring = lambda k, y, add=0.0: [((leaf4(a) * k + add) * math.cos(a), y, (leaf4(a) * k + add) * math.sin(a)) for a in A]
ab = (0, 0.1, 0)
h.a.grid('stone_', [ring(1, -0.2, 0.05), ring(1, 0.36, 0.0)], WS, about=ab, key='bas0', o=dict(moss=0.5)); h.a.grid('stone_', [ring(1, 0.36, 0.03), ring(1, 0.44, 0.03)], WS, about=ab, key='bas1'); h.grid('stone_', [ring(1, 0.44, 0.03), ring(1, 0.44, -0.26)], WS, (0, 1, 0), o=dict(moss=0.3))
h.grid('stone_', [ring(1, 0.44, -0.26), ring(1, 0.24, -0.34)], WS, (0, 1, 0), smooth=True, lo=None); h.grid('stone_', [ring(1, 0.24, -0.34), ring(0.02, 0.22)], 0xcfd4d0, (0, 1, 0), o=dict(moss=0.45), dens=0.7)
h.b.grid('stone_', [ring(1, -0.2, 0.05)[::4], ring(1, 0.44, 0.0)[::4]], WS, about=ab, key='bas0')
h.box('stone_', -0.27, 0.27, 0.2, 1.05, -0.27, 0.27, 0xc9c0a6, skip='d', o=dict(moss=0.5)); h.box('stone_', -0.32, 0.32, 1.05, 1.12, -0.32, 0.32, 0xc9c0a6, skip='', lo=None)
BR = 0x7fa396                                                            # (green bronze: a child holding a jug)
h.lathe('plaster', 0.0, 0, [(0.13, 1.12), (0.16, 1.24), (0.15, 1.42), (0.17, 1.56), (0.145, 1.70), (0.17, 1.82), (0.10, 1.92), (0.055, 1.95), (0.055, 1.98), (0.10, 2.03), (0.115, 2.11), (0.09, 2.20), (0.02, 2.24)], 10, BR, lo_n=5, o=dict(dirt=0.9, mud=0.3))
for s in (-1, 1): h.a.tube('plaster', [(s * 0.15, 1.80, 0), (s * 0.24, 1.66, 0.06), (s * 0.12, 1.58, 0.20)], [0.05, 0.045, 0.04], 6, BR, o=dict(dirt=0.6))
h.a.lathe('plaster', 0, 0.22, [(0.05, 1.42), (0.10, 1.50), (0.10, 1.60), (0.05, 1.68), (0.07, 1.72)], 8, BR, o=dict(dirt=0.6))
h = H('rack', 129, ground=True); wp = dict(chips=0.8, mud=0.2)          # the white cycle stand on the grass by the steps
for z in (-0.25, 0.25): h.a.tube('painted', [(-1.0, 0.04, z), (1.0, 0.04, z)], 0.02, 5, 0xe9ebec, o=wp)
for k in range(5): x = -0.8 + 0.4 * k; h.a.tube('painted', [(x, 0.04, -0.25), (x + 0.12, 0.42, 0.0), (x + 0.2, 0.40, 0.12), (x + 0.1, 0.04, 0.25)], 0.017, 5, 0xe9ebec, o=wp)

# ---- kerbs: a granite kerbstone, 1 m, its joint at each end
def granite(f):
    q = f.X + f.Y * 1.7 + f.Z * 1.3; sd = f.seed; c = f.base * (1 + 0.18 * (fbm(q * 3, f.T * 5, sd, 4) - 0.5))[..., None]; k = vn(f.S * 130, f.T * 130, sd + 1); c = c * (0.86 + 0.28 * k)[..., None]
    c = mix(c, rgb(0x5a5558), (vn(f.S * 95, f.T * 95, sd + 2) > 0.80) * 0.45); c = mix(c, rgb(0xcaa79a), (vn(f.S * 70, f.T * 70, sd + 3) > 0.84) * 0.3)
    e = np.minimum(f.S, f.w - f.S); c = mix(c, c * 0.35, sm(0.010, 0.003, e)); c = mix(c, c * 1.12, sm(0.05, 0.0, np.abs(f.Y - 0.13)) * 0.4)
    return mix(c, c * rgb(0x8b8274), sm(0.07, 0.0, f.Y) * 0.55), np.zeros(q.shape)
kit.PAINT['granite'] = granite; kit.ROUGH['granite'] = 0.7
for k in range(3):
    h = H(f'kerb{k}', 131 + k, ground=True); P = [(0.0, -0.12), (0.012, 0.115), (-0.02, 0.14), (-0.16, 0.145)]; col = (0xb1aba8, 0xa7a2a3, 0xb9afa9)[k]
    h.grid('granite', [[(0, y, z), (1, y, z)] for z, y in P[:2]], col, (0, 0, 1)); h.grid('granite', [[(0, y, z), (1, y, z)] for z, y in P[1:3]], col, (0, 1, 1), lo=None); h.grid('granite', [[(0, y, z), (1, y, z)] for z, y in P[2:]], col, (0, 1, 0))

if __name__ == '__main__':
    bake_page('street', [u for h in U for u in h.units()], size=1024, samples=40, reach=0.7)
