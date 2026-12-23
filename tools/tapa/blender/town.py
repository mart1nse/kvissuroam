"""More of Tapa's houses made in Blender after the street pictures Martin sent (23 Dec 2026: "every other house in finer detail that you see
in pics"): the white house on Põllu with its shed and garden, the Orthodox church with its gate, the bus station, the houses at the
roundabout, the school and its sports field. The same tools and rules as houses.py and station.py beside it.

    /path/to/python-with-bpy tools/tapa/blender/town.py [pollu8] ...
"""
import math
import sys

import numpy as np

from houses import PVC, Polygon, chimney, corners, flat, gable, grey_roof, hips, mid, ribs, sheetroof, stoop, unary_union  # noqa: F401  (its first lines find Tallinn's tools)
import mapdata as M
import parts
import place
from fronts import Front
from parts import Kit, dim, mixed, soft  # noqa: F401
from station import ZINC, cut, disc, drum, fence, lay, ring, text  # noqa: F401


# ------------------------------------------------------------------ Põllu 8: a white box over a low ground floor with a brown sheet roof round it, a dark balcony,
# bands of dark boards for its parapets; the white shed behind, the children's things in the garden
def pollu8():
    X, Z = 15556.0, 2331.0; G = 50.7; PL = place.Place('tapa-pollu8', (X, Z), G); k = Kit(PL.y0, 71); W_, DK, EV = 0xf1ecdf, 0x3e3431, 56.55
    NE, SE, SW = (15566.11, 2324.44), (15567.3, 2332.31), (15556.54, 2333.91); NW = (15555.35, 2326.04); o = dict(frame=PVC, fw=0.07, sill=0xe9e7e0, depth=0.1)
    def front(a, b, top, seed, col=W_, **q): return PL.front(k, a, b, top, col, cut=False, proud=0.02, seed=seed, lit=q.pop('lit', 0.2), part='plaster', **q)
    frame = lambda f, s, w, y0, y1: [f.box('plaster', *q, 0xdad6cb, '') for q in ((s - w / 2 - 0.1, s + w / 2 + 0.1, 0, 0.03, y1, y1 + 0.1), (s - w / 2 - 0.1, s - w / 2, 0, 0.03, y0 - 0.1, y1), (s + w / 2, s + w / 2 + 0.1, 0, 0.03, y0 - 0.1, y1), (s - w / 2, s + w / 2, 0, 0.03, y0 - 0.1, y0))]
    def win(f, s, w, y0, y1, **q): f.win(s, w, y0, y1, **{**o, **q}); frame(f, s, w, y0, y1)
    def fascia(f):
        for i in range(6): f.box('wood', -0.04, f.L + 0.04, 0, 0.05, EV + 0.02 + 0.15 * i, EV + 0.155 + 0.15 * i, dim(DK, 1.0 + 0.06 * (i % 2)), '')
        f.box('metal', -0.08, f.L + 0.08, -0.25, 0.09, EV + 0.92, EV + 0.97, 0x3a3336, ''); f.quad('plaster', [(0, -0.2, EV - 0.1), (f.L, -0.2, EV - 0.1), (f.L, -0.2, EV + 0.92), (0, -0.2, EV + 0.92)], dim(W_, 0.85), (-f.n[0], -f.n[1], 0))
    f = front(NW, SW, EV + 0.92, 1); win(f, 4.55, 0.78, 54.72, 56.12, panes=(1, 2)); win(f, 6.15, 0.78, 54.72, 56.12, panes=(1, 2)); f.door(7.0, 0.95, G + 0.15, G + 2.25, col=0x7a6a60, leaves=1, kind='glass'); f.win(4.6, 1.3, G + 0.95, G + 2.2, panes=(2, 1), **o); fascia(f); f.done()
    f = front(SE, NE, EV + 0.92, 2); win(f, 2.2, 0.9, 54.8, 56.1, panes=(1, 1)); win(f, 5.6, 1.4, 54.8, 56.1, panes=(2, 1)); win(f, 2.4, 1.3, G + 1.0, G + 2.3, panes=(2, 1)); win(f, 5.6, 1.3, G + 1.0, G + 2.3, panes=(2, 1)); fascia(f); f.done()
    f = front(NE, NW, EV, 3); L = f.L; win(f, 1.7, 0.75, 55.25, 55.95, panes=(1, 1)); win(f, 8.95, 1.35, 55.25, 55.95, panes=(2, 1)); f.door(4.5, 0.95, 53.95, 56.1, col=PVC, leaves=1, kind='glass'); f.win(6.0, 1.1, 54.75, 56.1, panes=(2, 1), **o)
    f.box('wood', 2.9, 6.9, 0, 1.3, 53.75, 53.93, DK, '')                      # (the balcony on the low roof, posts up to the eaves)
    for s in (2.96, 4.9, 6.84): f.box('wood', s - 0.06, s + 0.06, 1.18, 1.3, 53.7, 56.45, DK, '')
    for a, b, d0, d1 in ((2.96, 6.84, 1.2, 1.28), (2.92, 3.0, 0, 1.2), (6.8, 6.88, 0, 1.2)): f.box('wood', a, b, d0, d1, 54.86, 54.95, DK, ''); f.box('wood', a, b, d0, d1, 54.02, 54.09, DK, '')
    for i in range(34): s = 3.05 + 3.72 * i / 33; f.box('wood', s - 0.035, s + 0.035, 1.21, 1.26, 54.09, 54.86, dim(DK, 1.1), 'bt')
    for s in (2.96, 6.84):
        for i in range(9): d = 0.1 + 1.02 * i / 8; f.box('wood', s - 0.025, s + 0.025, d - 0.035, d + 0.035, 54.09, 54.86, dim(DK, 1.1), 'bt')
    for s in (3.6, 6.1): f.win(s, 1.3, G + 0.95, G + 2.2, panes=(2, 1), **o)
    f.done(); [f.pipe(s, 53.6, EV - 0.02, DK, 0.05) for s in (0.35, L - 0.35)]
    f = front(SW, SE, EV, 4); [win(f, s, 1.3, 54.85, 56.1, panes=(2, 1)) for s in (2.0, 5.4, 8.8)]; [win(f, s, 1.3, G + 1.0, G + 2.3, panes=(2, 1)) for s in (2.0, 8.8)]; y = f.yg(5.4) + 0.15; f.door(5.4, 0.95, y, y + 2.1, col=0x5b4a44, leaves=1); stoop(f, 5.4); f.done(); [f.pipe(s, G, EV - 0.02, DK, 0.05) for s in (0.35, f.L - 0.35)]
    sheetroof(k, PL, [SE, NE, NW, SW], ((*mid(NE, SE), 57.32), (*mid(NW, SW), 57.32)), EV, 0x7d7272, over=0.0, pitch=0.55, gut=DK, soffit=0xd8d2c6)
    c = mid(NW, SE, 0.3); chimney(k, PL, c[0], c[1], 57.0, 58.3, 0.75, 0.5, 0xb6a493, turn=(0.99, -0.15))
    # the low roof on two sides: a wall under its north half, posts and an open front to the west, brown sheets with round ribs
    ON, OW, OS = (15561.6, 2321.88), (15549.8, 2323.64), (15550.84, 2330.5); EL, BR = 53.3, 0x6b5a52; WN, WS = (15561.97, 2325.05), (15555.95, 2329.75)
    inn = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); a, b = inn(ON, WN, 0.12), inn(OW, NW, 0.12); f = front(a, b, EL, 5); LL = f.L
    for s in (2.2, 5.6): f.win(s, 1.5, G + 0.95, G + 2.15, panes=(2, 1), **o)
    y = f.yg(8.7) + 0.15; f.door(8.7, 1.0, y, y + 2.1, col=0x5b4a44, leaves=1, light=0.0, kind='panel'); stoop(f, 8.7); f.zone(f.y0, G + 0.3, 0xb7b0a5, 'concrete'); f.done()
    f = front(b, inn(OS, WS, 0.12), EL, 6); f.cut(4.4, 3.4, G + 0.02, G + 2.35, None, 0, 0.2); f.quad('plaster', [(2.7, -3.0, G - 0.1), (6.1, -3.0, G - 0.1), (6.1, -3.0, G + 2.6), (2.7, -3.0, G + 2.6)], 0xcfc7b8, (*f.n, 0)); f.door(1.2, 0.95, G + 0.12, G + 2.2, col=0x6a5850, leaves=1); f.done()
    f = front(inn(OS, WS, 0.12), WS, EL + 0.2, 7); f.done(); f = front(WN, a, EL + 0.2, 8); f.done()
    top = 53.95; A = {'N': [ON, OW, NW, WN], 'W': [OW, OS, WS, NW]}
    for key, q in A.items():
        P = [PL.uv(p) for p in q]; d = np.array(P[1]) - P[0]; l = float(np.hypot(*d)); d = d / l; n = np.array((d[1], -d[0])); mm = sum(np.array(p) for p in P) / 4; n = n if n @ (np.array(P[0]) - mm) > 0 else -n
        k.face('metal', [(*(np.array(P[0]) + n * 0.35), EL - 0.02), (*(np.array(P[1]) + n * 0.35), EL - 0.02), (*P[2], top), (*P[3], top)], BR, (*(n * 0.25), 1)); k.face('wood', [(*(np.array(P[0]) + n * 0.35), EL - 0.08), (*(np.array(P[1]) + n * 0.35), EL - 0.08), (*P[2], top - 0.1), (*P[3], top - 0.1)], dim(DK, 1.2), (0, 0, -1)); k.bar('metal', (*(np.array(P[0]) + n * 0.4), EL - 0.06), (*(np.array(P[1]) + n * 0.4), EL - 0.06), 0.1, 0.12, DK)
        m = round(l / 0.3)
        for i in range(m + 1): t = i / m; p0, p1 = np.array(P[0]) + (np.array(P[1]) - P[0]) * t + n * 0.36, np.array(P[3]) + (np.array(P[2]) - P[3]) * t; k.face('metal', [(*(p0 - d * 0.035), EL + 0.03), (*(p0 + d * 0.035), EL + 0.03), (*(p1 + d * 0.035), top + 0.05), (*(p1 - d * 0.035), top + 0.05)], dim(BR, 1.22), (*(n * 0.25), 1))
    PL.house(5041, 15558.5, 2327.9, W_, hide=True)
    # the shed: upright boards painted white, its west gable half slats, half boards, dark above the slats; light ribbed sheets
    a, b, c, d = (15548.74, 2334.59), (15549.85, 2342.36), (15558.29, 2341.21), (15557.4, 2333.4); SH = 0xefece2; EL = 53.3; RG = 53.95
    f = front(a, b, gable(7.85, EL, RG, 0.4), 9, SH); s0, s1 = 0.25, 3.1; f.box('wood', s0, s1, 0, 0.03, G + 1.55, EL - 0.02, DK, '')
    f.box('wood', s0, s1, 0.0, 0.015, G + 0.05, G + 1.55, 0x4a4340, '')
    for i in range(12): f.box('wood', s0, s1, 0.02, 0.06, G + 0.08 + 0.125 * i, G + 0.15 + 0.125 * i, SH, '')
    for s in (0.14, 3.1, 7.7): f.box('wood', s - 0.07, s + 0.07, 0, 0.07, G - 0.1, EL, SH, '')
    for i in range(18): s = 3.3 + 4.3 * i / 17; f.box('wood', s - 0.012, s + 0.012, 0, 0.022, G, EL - 0.05, dim(SH, 0.86), 'bt')
    f.done()
    for p, q, i, t in ((b, c, 10, EL), (d, a, 11, EL), (c, d, 12, gable(7.85, EL, RG, 0.6))):
        f = front(p, q, t, i, SH); [f.box('wood', s - 0.012, s + 0.012, 0, 0.022, G, EL - 0.05, dim(SH, 0.86), 'bt') for s in np.arange(0.3, f.L, 0.3)]
        if i == 11: f.door(4.4, 1.0, G + 0.1, G + 2.05, col=0xd9d3c4, leaves=1, kind='plank')
        f.done()
    r0, r1 = inn(a, b, 0.4), inn(d, c, 0.4); sheetroof(k, PL, [a, b, c, d], ((*r0, RG), (*r1, RG)), EL, 0xc3c4c3, over=0.35, pitch=0.25, gut=0xa9adac)
    PL.house(5014, 15553.5, 2338.2, SH, hide=True)
    # the garden: a greenhouse, a trampoline in its net, a swing, a blue slide, a play house on legs
    g = lambda x, z: M.ground(x, z); q = Kit(0.0, 72)
    for i in range(8):
        t0, t1 = math.pi * i / 8, math.pi * (i + 1) / 8; p = lambda t, u: (u, 1.45 * math.cos(t), 2.05 * math.sin(t)); q.face('glass', [p(t0, 0), p(t0, 4), p(t1, 4), p(t1, 0)], 0xd6dcdc, (0, math.cos((t0 + t1) / 2), math.sin((t0 + t1) / 2)))
        for u, o_ in ((0, -1), (4, 1)): q.face('glass', [p(t0, u), p(t1, u), (u, 1.45 * math.cos(t1), 0), (u, 1.45 * math.cos(t0), 0)], 0xcfd6d6, (o_, 0, 0))
        for u in (0, 1.33, 2.67, 4): q.bar('metal', p(t0, u), p(t1, u), 0.05, 0.05, 0xf0f0ec, 'az')
    q.box('metal', 3.99, 4.04, -0.42, 0.42, 0, 1.75, 0xe9ebea, ''); lay(k, q, PL.uv((15533.2, 2340.0)), (0.17, 0.985), g(15533.4, 2342))
    q = Kit(0.0, 73); n = 14; C = [(1.75 * math.cos(2 * math.pi * i / n), 1.75 * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for i in range(n): a_, b_ = C[i], C[(i + 1) % n]; q.face('plaster', [(0, 0, 0.72), (*a_, 0.72), (*b_, 0.72)], 0x35363d, (0, 0, 1)); q.bar('metal', (*a_, 0.72), (*b_, 0.72), 0.22, 0.05, 0x4c6d9c, 'az')
    for i in range(0, n, 2): q.tube('metal', [(C[i][0] * 1.05, C[i][1] * 1.05, 0), (C[i][0] * 1.05, C[i][1] * 1.05, 2.45)], 0.03, 0x3a3a40, 5)
    for h in (1.2, 1.65, 2.1, 2.42):
        for i in range(n): q.bar('metal', (*[c * 1.03 for c in C[i]], h), (*[c * 1.03 for c in C[(i + 1) % n]], h), 0.012, 0.012, 0x35363d, 'az')
    lay(k, q, PL.uv((15544.0, 2336.8)), (1, 0), g(15544, 2336.8))
    q = Kit(0.0, 74)
    for u in (0, 3.4): [q.tube('wood', [(u, v, 0), (u, 0, 2.25)], 0.045, 0xb08d68, 6) for v in (-0.85, 0.85)]
    q.tube('wood', [(-0.1, 0, 2.25), (3.5, 0, 2.25)], 0.05, 0xb08d68, 6)
    for u, col in ((0.9, 0xb7463c), (2.4, 0x3a3a40)): [q.tube('metal', [(u + s, 0, 2.2), (u + s, 0, 0.5)], 0.01, 0x77777c, 4) for s in (-0.2, 0.2)]; q.box('wood', u - 0.22, u + 0.22, -0.1, 0.1, 0.46, 0.5, col, '')
    lay(k, q, PL.uv((15538.0, 2333.2)), (0.985, -0.17), g(15539.5, 2333))
    q = Kit(0.0, 75); q.face('plaster', [(0, -0.22, 1.3), (0, 0.22, 1.3), (1.9, 0.22, 0.2), (1.9, -0.22, 0.2)], 0x4f86c4, (0.5, 0, 1)); [q.face('plaster', [(0, v, 1.3), (1.9, v, 0.2), (1.9, v, 0.32), (0, v, 1.46)], 0x4577b0, (0, v, 0)) for v in (-0.22, 0.22)]
    for v in (-0.2, 0.2): q.bar('metal', (-0.5, v, 0), (0, v, 1.4), 0.04, 0.04, 0xc7a13f)
    for i in range(4): q.bar('metal', (-0.42 + 0.12 * i, -0.2, 0.25 + 0.32 * i), (-0.42 + 0.12 * i, 0.2, 0.25 + 0.32 * i), 0.04, 0.04, 0xc7a13f)
    lay(k, q, PL.uv((15538.9, 2337.8)), (-0.17, -0.985), g(15538.9, 2337.8))
    q = Kit(0.0, 76)
    for u in (0, 1.3): [q.bar('wood', (u, v, 0), (u, v, 0.75), 0.08, 0.08, 0xa58a72) for v in (0, 1.1)]
    q.box('boards', 0, 1.3, 0, 1.1, 0.7, 1.6, 0xd9cdb8, ''); q.box('wood', 0.45, 0.85, -0.02, 0, 0.8, 1.45, 0x6a5648, ''); [q.face('wood', [(-0.15, 0.55 + 0.75 * s, 1.5), (1.45, 0.55 + 0.75 * s, 1.5), (1.45, 0.55, 2.1), (-0.15, 0.55, 2.1)], 0x7a6a64, (0, s, 1)) for s in (-1, 1)]; [q.face('boards', [(u, 0, 1.6), (u, 1.1, 1.6), (u, 0.55, 2.04)], 0xd9cdb8, (s, 0, 0)) for u, s in ((0, -1), (1.3, 1))]
    lay(k, q, PL.uv((15534.6, 2335.6)), (0.985, -0.17), g(15535, 2336))
    k.shade(1.2, 24, 0.75); PL.save({'maja': k})


# ------------------------------------------------------------------ the Orthodox church on Pikk: white plaster over a grey foot, tall arched windows with small
# columns, two round shells and a gable over every end (kokoshniks), an eight-sided bell tower with a dark spire, two gilded onions; its gate and railings
def octo(k, part, P, prof, col, n=8, ribs_=None, lit=False):
    """A body of n flat sides round P's nought: prof [(metres from its middle to a side's middle, y)...]; P(u, v) -> the kit's u, v."""
    w = math.cos(math.pi / n); V = lambda r, i: P(r / w * math.cos(math.pi * (2 * i - 1) / n), r / w * math.sin(math.pi * (2 * i - 1) / n)); o = np.array(P(0, 0))
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        for i in range(n):
            m = np.array(P(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n))) - o; q = [(*V(r0, i), y0), (*V(r0, i + 1), y0), (*V(r1, i + 1), y1), (*V(r1, i), y1)]
            q = q[:3] if r1 < 1e-3 else [q[0], q[2], q[3]] if r0 < 1e-3 else q; k.face(part, q, dim(col, 1 + 0.05 * (i % 2)), (*(m * (y1 - y0)), r0 - r1), lit=lit)
            if ribs_: k.bar('metal', (*V(r0 + 0.015, i), y0), (*V(r1 + 0.015, i), y1), 0.07, 0.07, ribs_, 'az')


def cross(k, u, v, y, d, h, col, t=0.07):
    """An Orthodox cross, its arms along d."""
    k.box('metal', u - t / 2, u + t / 2, v - t / 2, v + t / 2, y, y + h, col, '')
    for w, q, r in ((0.62, 0.62, 0), (0.3, 0.8, 0), (0.36, 0.3, 0.12)): a = h * w / 2; k.bar('metal', (u - d[0] * a, v - d[1] * a, y + h * q + r * h * 0.4), (u + d[0] * a, v + d[1] * a, y + h * q - r * h * 0.4), t, t, col)


def onion(k, P, y, r, col):
    """A gilded eight-sided onion, r to a side's middle at its widest, on y; its ball's and cross's foot is given back."""
    f = r / 2.05; pr = [(0.6, 0.0), (1.25, 0.2), (1.82, 0.7), (2.05, 1.3), (1.98, 1.85), (1.6, 2.5), (1.05, 3.15), (0.58, 3.85), (0.26, 4.6), (0.1, 5.2)]
    octo(k, 'metal', P, [(a * f, y + b * f) for a, b in pr], col, lit=True); u, v = P(0, 0); top = y + 5.2 * f; g = 0.19 * f ** 0.6
    k.lathe('metal', u, v, [(0, top - g * 0.6), (g * 0.8, top - g * 0.3), (g, top + g * 0.3), (g * 0.7, top + g), (0, top + g * 1.3)], col, 8); return top + g * 1.2


def shells(f, y, peak, white, roof, back=1.5, o=0.1):
    """A wall's end over its cornice: two round arches with a shell in each, a small gable behind and over them with a cross cut in it."""
    L = f.L; r = L / 4; k = f.k
    for c in (r, 3 * r):
        A = [math.pi * i / 10 for i in range(11)]; Q = lambda q, a, d: (c - q * math.cos(a), d, y + q * math.sin(a))
        for a, b in zip(A, A[1:]):
            f.quad('plaster', [Q(0, a, o), Q(r * 0.8, a, o), Q(r * 0.8, b, o)], dim(white, 0.93), (*f.n, 0)); f.quad('plaster', [Q(r * 0.78, a, o + 0.09), Q(r, a, o + 0.09), Q(r, b, o + 0.09), Q(r * 0.78, b, o + 0.09)], white, (*f.n, 0))
            m = (a + b) / 2; f.quad('plaster', [Q(r * 0.78, a, o), Q(r * 0.78, b, o), Q(r * 0.78, b, o + 0.09), Q(r * 0.78, a, o + 0.09)], dim(white, 0.8), (f.d[0] * math.cos(m), f.d[1] * math.cos(m), -math.sin(m)))
            for q0, d0, d1 in ((r + 0.04, o + 0.2, -back),): f.quad('metal', [Q(q0, a, d0), Q(q0, b, d0), Q(q0, b, d1), Q(q0, a, d1)], roof, (-f.d[0] * math.cos(m), -f.d[1] * math.cos(m), math.sin(m)), True)
            f.quad('metal', [Q(r, a, o + 0.2), Q(r + 0.05, a, o + 0.2), Q(r + 0.05, b, o + 0.2), Q(r, b, o + 0.2)], dim(roof, 0.8), (*f.n, 0))
        for i in range(7): a = math.pi * (i + 0.5) / 7; g = 0.055; f.quad('plaster', [Q(r * 0.22, a, o + 0.03), Q(r * 0.66, a - g, o + 0.04), Q(r * 0.72, a, o + 0.05), Q(r * 0.66, a + g, o + 0.04)], white, (*f.n, 0))
        for i in range(5): a, b = math.pi * i / 5, math.pi * (i + 1) / 5; f.quad('plaster', [Q(0, a, o + 0.05), Q(r * 0.2, a, o + 0.05), Q(r * 0.2, b, o + 0.05)], white, (*f.n, 0))
    m = L / 2; f.slope('plaster', m - r * 0.95, peak - (r * 0.95) * (peak - y) / m, m, peak, 0.12, 0.09, white); f.slope('plaster', m + r * 0.95, peak - (r * 0.95) * (peak - y) / m, m, peak, -0.12, 0.09, white)
    for a, b, c, d in ((m - 0.05, m + 0.05, peak - 1.15, peak - 0.5), (m - 0.2, m + 0.2, peak - 0.88, peak - 0.78)): f.box('plaster', a, b, 0, 0.05, c, d, white, '')


def bay(f, s, w, y0, y1, white, kind='win', sill=0x5f7a62):
    """A tall arched window (or a blind one) between two small ringed columns, an arch of mouldings over them, its sill and the panel under it."""
    sp = y1 - w / 2
    if kind == 'win': f.win(s, w, y0, y1, panes=(2, 5), head='round', rise=w / 2, frame=0xe8e4d8, sill=None, depth=0.22)
    elif kind == 'blind': o = f.cut(s, w, y0, y1, 'round', w / 2, 0.14); f.pane(o, o['s0'], o['s1'], y0, y1, 0.14, dim(white, 0.96), 'plaster')
    ring(f, s, sp, w / 2 + 0.03, w / 2 + 0.17, 1, white, 0.09, 'plaster', 10); ring(f, s, sp, w / 2 + 0.17, w / 2 + 0.34, 1, dim(white, 0.96), 0.05, 'plaster', 10)
    if kind == 'arch': return
    for g in (-1, 1):
        a, b = sorted((s + g * (w / 2 + 0.05), s + g * (w / 2 + 0.29))); f.box('plaster', a, b, 0, 0.07, y0 - 0.1, sp - 0.12, dim(white, 0.95), '')
        for i in range(5): y = y0 + (sp - y0) * (i + 0.5) / 5; f.box('plaster', a - 0.035, b + 0.035, 0, 0.11, y - 0.06, y + 0.06, white, '')
        f.box('plaster', a - 0.06, b + 0.06, 0, 0.13, sp - 0.14, sp, white, '')
    f.quad('metal', [(s - w / 2 - 0.02, 0.1, y0 - 0.1), (s + w / 2 + 0.02, 0.1, y0 - 0.1), (s + w / 2 + 0.02, -0.08, y0 + 0.04), (s - w / 2 - 0.02, -0.08, y0 + 0.04)], sill, (*(np.array(f.n) * 0.6), 1)); f.box('metal', s - w / 2 - 0.02, s + w / 2 + 0.02, 0.0, 0.1, y0 - 0.16, y0 - 0.1, sill, '')
    for a, b, c, d in ((s - w / 2 - 0.29, s + w / 2 + 0.29, y0 - 0.36, y0 - 0.28), (s - w / 2 - 0.29, s + w / 2 + 0.29, y0 - 0.9, y0 - 0.8)): f.box('plaster', a, b, 0, 0.06, c, d, white, '')


def oigeusu():
    D = np.array((0.9823, 0.1874)); E = np.array((-0.1874, 0.9823)); O = np.array((15847.6, 2502.75)) + E * 0.5; X, Z = 15858.0, 2505.0; G = 50.75; PL = place.Place('tapa-oigeusu', (X, Z), G); k = Kit(PL.y0, 81)
    MAP = lambda u, v: tuple(O + D * u + E * v); Q = lambda u, v: PL.uv(MAP(u, v)); d2 = tuple(D); e2 = tuple(E)
    W_, RF, RB, GR, GD, FT = 0xf0ead9, 0x5d6c68, 0x4d5a57, 0x3f6b4c, 0xd9a93a, 0x7f7d80; YC, YE = 57.95, 58.75
    seed = [0]
    def wall(p, q, top=YE, door=None, **o):
        seed[0] += 1; f = PL.front(k, MAP(*p), MAP(*q), top, W_, cut=False, proud=0.0, seed=seed[0], lit=0.35, foot=0.88, **o)
        f.zones.append((0.0, f.L, f.y0, 51.55, FT, 'stone'))
        for a, b in [(-0.05, f.L + 0.05)] if door is None else [(-0.05, door - 1.03), (door + 1.03, f.L + 0.05)]: f.box('plaster', a, b, 0, 0.07, 51.55, 51.7, dim(W_, 0.95), ''); f.box('plaster', a + 0.01, b - 0.01, 0, 0.05, 52.0, 52.12, W_, '')
        f.cornice(-0.02, f.L + 0.02, YC, W_, 0.74, 0.4); f.string(-0.02, f.L + 0.02, YC - 0.22, W_, 0.12, 0.09)
        return f
    def teeth(f, s0, s1): f.box('plaster', s0, s1, 0, 0.07, 57.06, 57.2, W_, ''); f.dentils(s0, s1, 56.88, W_, 0.18, 0.13, 0.17, 0.07)
    def pier(f, s0, s1): f.box('plaster', s0, s1, 0, 0.09, 52.12, YC - 0.2, W_, 'b')
    H, PH = 5.6, 2.7; pk = 61.25
    # the west front: a porch with a deep arch, a blind window to each side of it
    f = wall((0, -PH), (0, PH), gable(2 * PH, YE, pk), PH); f.cut(PH, 2.05, 51.65, 56.1, 'round', 1.025, 1.0); DP = -1.0
    f.quad('plaster', [(PH - 1.1, DP, 51.6), (PH + 1.1, DP, 51.6), (PH + 1.1, DP, 56.2), (PH - 1.1, DP, 56.2)], dim(W_, 0.92), (*f.n, 0))
    f.box('plaster', PH - 0.92, PH + 0.92, DP, DP + 0.1, 51.65, 54.75, W_, ''); f.box('plaster', PH - 1.0, PH + 1.0, DP, DP + 0.2, 54.75, 54.9, W_, '')
    for g in (-1, 1):
        a, b = sorted((PH + g * 0.02, PH + g * 0.62)); f.box('wood', a, b, DP + 0.08, DP + 0.13, 51.65, 54.5, GR, '')
        for y0, y1 in ((51.8, 52.5), (52.62, 53.5), (53.62, 54.38)): f.box('wood', a + 0.1, b - 0.1, DP + 0.13, DP + 0.16, y0, y1, dim(GR, 1.12), '')
    f.box('metal', PH - 0.1, PH + 0.1, DP + 0.0, DP + 0.28, 55.15, 55.45, 0x35333a, ''); bay(f, PH, 2.05, 52.3, 56.1, W_, 'arch')
    for g in (-1, 1):
        a, b = sorted((PH + g * 1.08, PH + g * 1.36)); f.box('plaster', a, b, 0, 0.1, 52.1, 54.95, dim(W_, 0.95), '')
        for i in range(6): y = 52.35 + 0.46 * i; f.box('plaster', a - 0.04, b + 0.04, 0, 0.15, y - 0.08, y + 0.08, W_, '')
        f.box('plaster', a - 0.07, b + 0.07, 0, 0.18, 54.93, 55.08, W_, '')
    teeth(f, 0.75, 2 * PH - 0.75); shells(f, YE, pk, W_, RF); f.done()
    for i in range(5): f.box('concrete', PH - 1.3 - 0.0 * i, PH + 1.3, 0, 0.35 + 0.32 * (4 - i), 50.2, 50.85 + 0.17 * i, dim(0xa29c93, 1 + 0.03 * (i % 2)), '')
    for g in (-1, 1): a, b = sorted((PH + g * 1.3, PH + g * 1.75)); f.box('brick', a, b, 0, 1.7, 50.2, 51.55, 0xa58474, ''); f.box('stone', a - 0.04, b + 0.04, 0, 1.76, 51.55, 51.66, 0x8d8a88, '')
    for v0, v1 in ((-H, -PH), (PH, H)):
        f = wall((1.2, v0), (1.2, v1)); m = f.L / 2; bay(f, m, 1.25, 53.2, 56.15, W_, 'blind'); teeth(f, m - 1.05, m + 1.05); f.done()
    for v in (-PH, PH): a, b = (((1.2, v), (0, v)) if v < 0 else ((0, v), (1.2, v))); f = wall(a, b); f.done()
    # north and south: the front part, the nave with three windows, the wing by the altar
    for g in (-1, 1):
        def side(u0, u1, v, top=YE, **o): return wall((u0, v * g), (u1, v * g), top, **o) if g > 0 else wall((u1, v * g), (u0, v * g), top, **o)
        f = side(1.2, 6.4, H, gable(5.2, YE, pk)); bay(f, 2.6, 1.25, 53.2, 56.15, W_); teeth(f, 1.5, 3.7); shells(f, YE, pk, W_, RF, 1.3); f.done()
        f = side(6.4, 16.9, H - 0.12)
        for i in range(3): s = f.L * (i + 0.5) / 3; bay(f, s, 1.25, 53.2, 56.15, W_); teeth(f, s - 1.05, s + 1.05)
        [pier(f, f.L * i / 3 - 0.28, f.L * i / 3 + 0.28) for i in (1, 2)]; f.done(); [f.pipe(s, 50.8, 58.55, 0x55605c, 0.06) for s in (0.12, f.L - 0.12)]
        f = side(16.9, 22.7, H + 0.05, gable(5.8, YE, 61.5)); teeth(f, 1.8, 4.0); shells(f, YE, 61.5, W_, RF, 1.3)
        if g < 0: bay(f, 2.9, 1.25, 53.2, 56.15, W_)
        else:                                             # (a side door under its arch, on a wooden landing with stairs)
            bay(f, 2.9, 1.25, 52.2, 56.15, W_, 'blind'); f.box('wood', 2.35, 3.45, -0.05, 0.02, 51.95, 54.3, GR, ''); f.box('wood', 2.1, 3.7, 0, 1.3, 51.75, 51.88, 0x7d6a58, '')
            for i in range(6): f.box('wood', 2.1 - 0.28 * (i + 1), 2.1 - 0.28 * i, 0.1, 1.25, 50.4, 51.7 - 0.16 * i, 0x86725f, '')
            fence(k, [f.P(0.5, 1.28, 50.9), f.P(2.1, 1.28, 51.88), f.P(3.7, 1.28, 51.88), f.P(3.7, 0.05, 51.88)], 0, 0.95, 1.2, GR)
        f.done()
    # the altar's end: two short walls and five sides with windows, a half dome
    for a, b in (((22.7, H), (22.7, 2.85)), ((22.7, -2.85), (22.7, -H))): f = wall(a, b); f.done()
    AP = [(22.5 + 2.85 * math.cos(t), 2.85 * math.sin(t)) for t in [math.pi * (0.5 - i / 5) for i in range(6)]]
    for i in range(5):
        f = wall(AP[i], AP[i + 1]); teeth(f, 0.25, f.L - 0.25)
        bay(f, f.L / 2, 0.85, 53.4, 55.9, W_, 'win' if i in (1, 2, 3) else 'blind')
        f.done()
    dome = [(3.2, YE - 0.05), (3.0, 59.5), (2.5, 60.3), (1.7, 60.95), (0.8, 61.3), (0.0, 61.4)]
    for i in range(10):
        t0, t1 = math.pi * (0.5 - i / 10), math.pi * (0.5 - (i + 1) / 10); m = (t0 + t1) / 2; nd = D * math.cos(m) + E * math.sin(m)
        for (r0, y0), (r1, y1) in zip(dome, dome[1:]):
            p = lambda r, t, y: (*Q(22.5 + r * math.cos(t), r * math.sin(t)), y); q = [p(r0, t0, y0), p(r0, t1, y0), p(r1, t1, y1), p(r1, t0, y1)]; k.face('metal', q if r1 else q[:3], dim(RF, 1 + 0.06 * (i % 2)), (*(nd * (y1 - y0)), r0 - r1), lit=True)
    # the roofs: sheets with standing seams
    def plane(q, y, n, along):                             # q: its corners (u, v), y their heights
        k.face('metal', [(*Q(*p), h) for p, h in zip(q, y)], RF, n, lit=True); a, b = np.array(q[0]), np.array(q[1]); c, d = np.array(q[3]), np.array(q[2]); m = max(1, round(np.hypot(*(b - a)) / 0.55))
        for i in range(1, m): p0, p1 = a + (b - a) * i / m, c + (d - c) * i / m; w = np.array(along) * 0.022; k.face('metal', [(*Q(*(p0 - w)), y[0] + (y[1] - y[0]) * i / m + 0.04), (*Q(*(p0 + w)), y[0] + (y[1] - y[0]) * i / m + 0.04), (*Q(*(p1 + w)), y[3] + (y[2] - y[3]) * i / m + 0.04), (*Q(*(p1 - w)), y[3] + (y[2] - y[3]) * i / m + 0.04)], RB, n)
        p, r = (*Q(*q[0]), y[0]), (*Q(*q[1]), y[1]); k.face('metal', [p, r, (*r[:2], r[2] - 0.14), (*p[:2], p[2] - 0.14)], RB, (*(np.array(Q(*q[0])) - Q(*q[3])), 0))
    TH = 0.12; ov = 0.42
    for u0, u1, top, h in ((1.2, 6.4, pk, H), (16.9, 22.7, 61.5, H + 0.05)):
        m = (u0 + u1) / 2; sl = (top - YE) / (m - u0); ye = YE + TH - ov * sl
        plane([(u0 - ov, -h - 0.05), (u0 - ov, h + 0.05), (m, h + 0.05), (m, -h - 0.05)], [ye, ye, top + TH, top + TH], (*(-D * sl), 1), (0, 1)); plane([(u1 + ov, -h - 0.05), (u1 + ov, h + 0.05), (m, h + 0.05), (m, -h - 0.05)], [ye, ye, top + TH, top + TH], (*(D * sl), 1), (0, 1)); k.bar('metal', (*Q(m, -h - 0.08), top + TH + 0.03), (*Q(m, h + 0.08), top + TH + 0.03), 0.22, 0.08, RB)
    sl = (pk - YE) / PH; ye = YE + TH - ov * sl
    for g in (-1, 1): plane([(-0.08, g * (PH + ov)), (3.4, g * (PH + ov)), (3.4, 0), (-0.08, 0)], [ye, ye, pk + TH, pk + TH], (*(E * g * sl), 1), (1, 0))
    k.bar('metal', (*Q(-0.12, 0), pk + TH + 0.03), (*Q(3, 0), pk + TH + 0.03), 0.22, 0.08, RB); NT = 62.05; sl = (NT - YE) / H; ye = YE + TH - ov * sl
    for g in (-1, 1): plane([(6.25, g * (H + ov)), (17.1, g * (H + ov)), (17.1, 0), (6.25, 0)], [ye, ye, NT + TH, NT + TH], (*(E * g * sl), 1), (1, 0))
    k.bar('metal', (*Q(6.2, 0), NT + TH + 0.03), (*Q(17, 0), NT + TH + 0.03), 0.22, 0.08, RB)
    for u, g in ((6.35, -1), (16.95, 1)): k.face('plaster', [(*Q(u, -H - ov), ye - 0.02), (*Q(u, H + ov), ye - 0.02), (*Q(u, 0), NT + TH - 0.02)], W_, (*(D * g), 0))
    for u, v, y0, y1 in ((7.6, -2.6, 60, 62.6), (7.6, 2.6, 60, 62.6)): c = Q(u, v); lay(k, chim(y0, y1, W_), c, d2)
    c = Kit(PL.y0, 82); c.face('metal', [(-0.35, -0.6, 60.45), (0.35, -0.6, 60.45), (0, -0.6, 61.0)], 0x2f3536, (0, -1, 0)); [c.face('metal', [(0.42 * g, -0.68, 60.42), (0, -0.68, 61.08), (0, 0.6, 61.08), (0.42 * g, 0.6, 60.42)], RF, (g, 0, 0.6), lit=True) for g in (-1, 1)]; lay(k, c, Q(11.5, 3.0), (-d2[0], -d2[1]))
    # the bell tower over the front, the drum and its onion over the altar
    TW = 3.75; T = lambda u, v: Q(TW + u, v)
    octo(k, 'plaster', T, [(2.35, 58.9), (2.35, 61.75)], W_, 4); octo(k, 'plaster', T, [(2.35, 61.75), (2.5, 61.85), (2.5, 62.0), (2.35, 62.05)], W_, 4); octo(k, 'metal', T, [(2.5, 62.05), (1.7, 62.6)], RF, 4)
    octo(k, 'plaster', T, [(2.1, 61.9), (2.1, 63.15), (2.28, 63.25), (2.28, 63.42), (2.1, 63.5), (2.1, 64.0), (2.2, 64.06), (2.2, 64.2), (2.1, 64.26)], W_, 8); octo(k, 'metal', T, [(2.31, 63.42), (2.1, 63.52)], RB, 8); octo(k, 'metal', T, [(2.23, 64.2), (2.1, 64.28)], RB, 8)
    w8 = 2.1 / math.cos(math.pi / 8)
    for i in range(8):
        t = 2 * math.pi * i / 8; p = [T(w8 * math.cos(t + g * math.pi / 8), w8 * math.sin(t + g * math.pi / 8)) for g in (1, -1)]; f = Front(k, *p, 67.3, 64.2, W_, 'plaster', 0.0, foot=1.0); s = f.L / 2
        if i % 2 == 0:
            o = f.cut(s, 0.86, 64.45, 66.35, 'round', 0.43, 0.25); f.pane(o, o['s0'], o['s1'], 64.45, 66.35, 0.25, 0x2f3a35, 'wood')
            for j in range(8): f.box('wood', s - 0.42, s + 0.42, -0.22, -0.14, 64.5 + 0.19 * j, 64.6 + 0.19 * j, 0x4c5f54, '')
        ring(f, s, 65.92, 0.46, 0.6, 1, W_, 0.09, 'plaster', 10); ogee(f, s, 65.92, 0.6, 0.76, 0.3, dim(W_, 0.97), 0.14, RB)
        for g in (-1, 1): a, b = sorted((s + g * 0.47, s + g * 0.74)); f.box('plaster', a, b, 0, 0.07, 64.45, 65.75, dim(W_, 0.97), ''); f.box('plaster', a - 0.04, b + 0.04, 0, 0.12, 65.75, 65.95, W_, ''); f.box('plaster', a - 0.03, b + 0.03, 0, 0.1, 65.1, 65.2, W_, '')
        f.done()
    octo(k, 'plaster', T, [(2.1, 67.2), (2.2, 67.25), (2.2, 67.45), (2.42, 67.7), (2.42, 67.85), (2.6, 68.05), (2.6, 68.15), (2.2, 68.25)], W_, 8)
    octo(k, 'metal', T, [(1.95, 68.2), (1.5, 69.6), (0.95, 71.6), (0.72, 72.35)], RF, 8, RB, lit=True); r8 = 2.18 / math.cos(math.pi / 8)
    for i in range(8):                                    # (eight pointed shells round the spire's foot)
        t = 2 * math.pi * i / 8; p = [T(r8 * math.cos(t + g * math.pi / 8), r8 * math.sin(t + g * math.pi / 8)) for g in (1, -1)]; f = Front(k, *p, 68.2, 68.1, W_, 'plaster', 0.0); keel(f, f.L / 2, 68.2, f.L / 2, 1.3, W_, RB, back=0.55)
    octo(k, 'metal', T, [(0.72, 72.35), (0.86, 72.45), (0.86, 72.6), (1.05, 72.8), (1.05, 72.95), (0.62, 73.1), (0.5, 73.35), (0.5, 74.15), (0.72, 74.35), (0.72, 74.45), (0.3, 74.55)], RB, 8)
    parts.hold(0.45); y = onion(k, T, 74.45, 0.86, GD); cross(k, *T(0, 0), y, e2, 1.35, GD, 0.06)
    A = lambda u, v: Q(19.4 + u, v); octo(k, 'plaster', A, [(3.1, 59.2), (3.1, 62.5), (3.2, 62.55), (3.2, 62.75), (3.42, 62.95), (3.42, 63.1), (3.1, 63.2)], W_, 8); octo(k, 'metal', A, [(3.48, 63.1), (2.3, 63.75), (1.25, 64.35)], RF, 8, RB, lit=True)
    octo(k, 'metal', A, [(1.25, 64.3), (1.32, 64.4), (1.32, 64.55), (1.08, 64.65), (1.08, 65.45), (1.2, 65.55), (1.32, 65.75), (1.32, 65.9), (0.9, 66.0)], RB, 8)
    for i in range(8):
        t = 2 * math.pi * i / 8; r8 = 1.1 / math.cos(math.pi / 8); p = [A(r8 * math.cos(t + g * math.pi / 8), r8 * math.sin(t + g * math.pi / 8)) for g in (1, -1)]; f = Front(k, *p, 65, 64.6, RB, 'metal', 0.0); keel(f, f.L / 2, 64.66, f.L * 0.46, 0.75, dim(RF, 1.15), RB, back=0.0, o=0.06)
    y = onion(k, A, 65.95, 2.05, GD); cross(k, *A(0, 0), y, e2, 1.6, GD, 0.08)
    for u, v in ((0.25, 0), (3.8, H - 0.3), (3.8, -H + 0.3), (19.8, H - 0.3), (19.8, -H + 0.3)): cc = Q(u, v); y = (pk if u < 10 else 61.5) + 0.12; k.lathe('metal', *cc, [(0.16, y), (0.12, y + 0.2), (0.17, y + 0.32), (0.08, y + 0.45)], GR, 8); k.lathe('metal', *cc, [(0, y + 0.42), (0.11, y + 0.5), (0, y + 0.64)], GD, 8, False); cross(k, *cc, y + 0.6, e2 if u < 1 else d2, 0.9, GD, 0.05)
    parts.hold(1.0); PL.house(5054, 15859.9, 2505.6, W_, hide=True)
    gate(PL, k, W_, GR)
    k.shade(1.2, 24, 0.75); PL.save({'maja': k})


def chim(y0, y1, col):
    c = Kit(0.0, 83); c.box('plaster', -0.3, 0.3, -0.3, 0.3, y0, y1, col, ''); c.box('plaster', -0.38, 0.38, -0.38, 0.38, y1 - 0.25, y1 - 0.1, col, ''); c.box('metal', -0.36, 0.36, -0.36, 0.36, y1, y1 + 0.05, 0x5b5a5c, ''); return c


def ogee(f, s, y, r0, r1, peak, col, p, edge=None, n=12):
    """A keel arch's band: round at its sides, drawn up into a point in its middle; edge: a sheet along its top."""
    def P(r, i): a = math.pi * i / n; x = -r * math.cos(a); return s + x, y + r * math.sin(a) + peak * max(0.0, 1 - abs(x) / (r * 0.62)) ** 1.5
    for i in range(n):
        q = [P(r0, i), P(r0, i + 1), P(r1, i + 1), P(r1, i)]; f.quad('plaster', [(a, p, b) for a, b in q], col, (*f.n, 0)); m = math.pi * (i + 0.5) / n
        f.quad('metal' if edge else 'plaster', [(*q[3][:1], 0, q[3][1]), (*q[2][:1], 0, q[2][1]), (q[2][0], p + 0.03, q[2][1]), (q[3][0], p + 0.03, q[3][1])], edge or col, (-math.cos(m) * f.d[0], -math.cos(m) * f.d[1], 0.6))


def keel(f, s, y, r, h, col, edge, back=0.5, o=0.0, n=12):
    """A standing keel-shaped shell, r to each side and h high over y, a smaller one cut in it, its sheet running back to what is behind."""
    def P(q, i): a = math.pi * i / n; x = -r * q * math.cos(a); return s + x, y + q * (min(h * 0.62, r) * math.sin(a) + (h - min(h * 0.62, r)) * max(0.0, 1 - abs(x) / (r * q * 0.6)) ** 1.4)
    for i in range(n):
        a, b, c, d = P(1, i), P(1, i + 1), P(0.76, i + 1), P(0.76, i); f.quad(f.part, [(a[0], o + 0.05, a[1]), (b[0], o + 0.05, b[1]), (c[0], o + 0.05, c[1]), (d[0], o + 0.05, d[1])], col, (*f.n, 0)); f.quad(f.part, [(s, o, y), (d[0], o, d[1]), (c[0], o, c[1])], dim(col, 0.9), (*f.n, 0)); m = math.pi * (i + 0.5) / n
        f.quad('metal', [(a[0], o + 0.09, a[1] + 0.02), (b[0], o + 0.09, b[1] + 0.02), (b[0], -back, b[1] + 0.02), (a[0], -back, a[1] + 0.02)], edge, (-math.cos(m) * f.d[0], -math.cos(m) * f.d[1], 0.6))


def gate(PL, k, W_, GR):
    """The churchyard's street side: white pillars with green caps, panels of green bars with arched tops on a low wall, the white gate with two shells."""
    def pillar(x, z, t, w=0.62, h=1.75):
        g = M.ground(x, z); e = Kit(PL.y0, 84); e.box('brick', -w / 2, w / 2, -w / 2, w / 2, g - 0.4, g + h, W_, ''); e.box('plaster', -w / 2 - 0.07, w / 2 + 0.07, -w / 2 - 0.07, w / 2 + 0.07, g + h - 0.08, g + h + 0.04, W_, '')
        for a, b, c, d in ((-0.05, 0.05, h - 0.62, h - 0.26), (-0.15, 0.15, h - 0.49, h - 0.39)):
            for v in (-1, 1): e.box('plaster', a, b, *sorted((v * w / 2, v * (w / 2 + 0.03))), g + c, g + d, dim(W_, 0.85), '')
        e.lathe('metal', 0, 0, [(0.0, g + h + 0.03), (w * 0.82, g + h + 0.04), (0.02, g + h + 0.3)], GR, 4, False); lay(k, turned(e), PL.uv((x, z)), (math.cos(t), math.sin(t))); PL.block(x, z, t, w, w, g - 0.5, g + h)
    def run(a, b):
        a, b = np.array(a, float), np.array(b, float); L = float(np.hypot(*(b - a))); d = (b - a) / L; t = math.atan2(d[1], d[0]); n = max(1, round((L - 0.7) / 1.25)); w = (L - 0.7) / n; e = Kit(PL.y0, 85); y = lambda s: M.ground(*(a + d * s)); g0, g1 = y(0.3), y(L - 0.3); H_ = lambda s: g0 + (g1 - g0) * s / L
        e.face('brick', [(0.3, -0.12, H_(0) - 0.3), (L - 0.3, -0.12, H_(L) - 0.3), (L - 0.3, -0.12, H_(L) + 0.2), (0.3, -0.12, H_(0) + 0.2)], W_, (0, -1, 0)); e.face('brick', [(0.3, 0.12, H_(0) - 0.3), (L - 0.3, 0.12, H_(L) - 0.3), (L - 0.3, 0.12, H_(L) + 0.2), (0.3, 0.12, H_(0) + 0.2)], W_, (0, 1, 0)); e.bar('metal', (0.3, 0, H_(0) + 0.22), (L - 0.3, 0, H_(L) + 0.22), 0.34, 0.05, GR)
        for i in range(n):
            s0 = 0.35 + w * i; h0 = H_(s0 + w / 2)
            for r in (0.36, 0.62, 0.72): e.bar('metal', (s0, 0, h0 + r), (s0 + w, 0, h0 + r), 0.03, 0.035, GR, 'az')
            for r in (1.12, 1.28):
                Pp = [(s0 + w * j / 8, 0, h0 + r + 0.26 * math.sin(math.pi * j / 8) ** 1.0) for j in range(9)]; [e.bar('metal', p, q, 0.03, 0.035, GR, 'az') for p, q in zip(Pp, Pp[1:])]
            m = round(w / 0.135)
            for j in range(1, m): s = s0 + w * j / m; top = h0 + 1.28 + 0.26 * math.sin(math.pi * j / m); e.box('metal', s - 0.009, s + 0.009, -0.009, 0.009, h0 + 0.36, top, GR, 'bt')
            for s in [s0] if i else []: e.box('metal', s - 0.035, s + 0.035, -0.035, 0.035, h0 + 0.2, h0 + 1.5, GR, ''); e.lathe('metal', s, 0, [(0.035, h0 + 1.5), (0.06, h0 + 1.55), (0.0, h0 + 1.8)], GR, 4, False)
        lay(k, e, PL.uv(a), tuple(d)); m = (a + b) / 2; PL.block(m[0], m[1], t, L, 0.3, min(g0, g1) - 0.5, max(g0, g1) + 1.4)
    S = [(15823.0, 2514.0), (15824.4, 2507.5), (15825.75, 2501.1)]; N = [(15827.7, 2494.9), (15829.7, 2490.8), (15832.0, 2486.1), (15834.3, 2481.4)]
    for line in (S, N):
        for a, b in zip(line, line[1:]): run(a, b)
        for i, p in enumerate(line): q = line[min(i + 1, len(line) - 1)]; o = line[i if i < len(line) - 1 else i - 1]; pillar(*p, math.atan2(q[1] - o[1], q[0] - o[0]) if q != o else 0)
    # the gate itself, 3.6 m wide and a metre thick, its leaves standing open
    a, b = np.array((15825.95, 2500.0)), np.array((15827.2, 2496.4)); L = float(np.hypot(*(b - a))); d = (b - a) / L; t = math.atan2(d[1], d[0]); g = M.ground(*((a + b) / 2)); e = Kit(PL.y0, 86); pw, th = 0.85, 0.5
    for s0 in (0, L - pw):
        e.box('brick', s0, s0 + pw, -th, th, g - 0.4, g + 2.75, W_, ''); PL.block(*(a + d * (s0 + pw / 2)), t, pw, 2 * th, g - 0.5, g + 4.4)
        for v in (-1, 1):
            for q in ((s0 + 0.2, s0 + pw - 0.2, 0.4, 1.35), (s0 + pw / 2 - 0.05, s0 + pw / 2 + 0.05, 1.65, 2.15), (s0 + pw / 2 - 0.17, s0 + pw / 2 + 0.17, 1.86, 1.97)): e.box('plaster', q[0], q[1], *sorted((v * th, v * (th + 0.035))), g + q[2], g + q[3], dim(W_, 0.88), '')
    e.box('brick', pw, L - pw, -th * 0.8, th * 0.8, g + 2.35, g + 2.75, W_, '')
    for i, (o, h) in enumerate(((0.05, 0.12), (0.12, 0.14), (0.2, 0.14))): y = g + 2.75 + sum((0.12, 0.14, 0.14)[:i]); e.box('plaster', -o, L + o, -th - o, th + o, y, y + h, dim(W_, 0.97 + 0.015 * i), '')
    y = g + 3.15; e.box('metal', -0.24, L + 0.24, -th - 0.24, th + 0.24, y, y + 0.05, GR, ''); y += 0.05
    for v in (-1, 1):                                     # (a face of two shells and a small gable to the street and to the yard)
        A, B = ((0.05, v * th), (L - 0.05, v * th)); f = Front(e, *((A, B) if v > 0 else (B, A)), gable(L - 0.1, y, y + 1.75), y, W_, 'plaster', 0.0); shells(f, y, y + 1.75, W_, GR, th + 0.02, 0.06); f.done()
        e.face('metal', [(L / 2, th * 1.3, y + 1.85), (L / 2, -th * 1.3, y + 1.85), (L / 2 + v * (L / 2 - 0.35), -th * 1.3, y + 0.42), (L / 2 + v * (L / 2 - 0.35), th * 1.3, y + 0.42)], GR, (v, 0, 1), lit=True)
    e.lathe('metal', L / 2, 0, [(0.16, y + 1.75), (0.1, y + 1.95), (0.2, y + 2.1), (0.22, y + 2.25), (0.13, y + 2.42), (0.0, y + 2.47)], GR, 8)
    for s, c in ((pw + 0.04, 1), (L - pw - 0.04, -1)):       # (its iron leaves, swung in)
        for i in range(9): v = th + 0.08 + 0.095 * i; e.box('metal', s - 0.012, s + 0.012, v - 0.012, v + 0.012, g + 0.12, g + 1.75 + 0.35 * math.sin(math.pi * i / 16), GR, 'bt')
        for r in (0.18, 0.75, 1.65): e.bar('metal', (s, th + 0.05, g + r), (s, th + 0.88, g + r), 0.04, 0.04, GR, 'az')
    lay(k, e, PL.uv(a), tuple(d))


def turned(e):
    """A pillar's four-sided cap turned square to it (a lathe's first corner stands on its u)."""
    for f in e.f:
        if f.smooth and f.part == 'metal':
            c = math.cos(math.pi / 4); R = lambda p: ((p[0] - p[2]) * c, p[1], (p[0] + p[2]) * c); f.p = [R(p) for p in f.p]; f.n = R(f.n); f.smooth = [R(p) for p in f.smooth]
    return e


# ------------------------------------------------------------------ the bus station: a low cream house whose half is a café behind leaning glass, a glazed veranda,
# concrete boxes of flowers along the kerb, timber ones and thujas round the terrace, two glasshouses with red sofas
def sprays(k, u, v, y, h, r, col, seed=0, rows=7, foot=0.12, soft_=0.5):
    """A clipped-looking conifer or a bush made of small upright sprays standing off a dark heart: r its radius a third of the way up, h high."""
    rnd = np.random.default_rng(seed); R = lambda t: r * (min(1.0, (t + foot) / 0.3)) ** 0.5 * (1 - max(0.0, t - 0.25) / 0.75) ** soft_ if t < 1 else 0.0
    k.lathe('plaster', u, v, [(R(0) * 0.6, y), (R(0.3) * 0.8, y + h * 0.3), (R(0.65) * 0.75, y + h * 0.65), (0.0, y + h * 0.93)], dim(col, 0.62), 6, False)
    for i in range(rows):
        t = i / rows; n = max(4, round(9 * R(t) / r))
        for j in range(n):
            a = 2 * math.pi * (j + 0.5 * (i % 2) + rnd.uniform(-0.2, 0.2)) / n; q = R(t) * rnd.uniform(0.78, 0.95); o = R(min(0.98, t + 1.3 / rows)) * rnd.uniform(0.75, 1.05); w = 0.62 * math.pi * R(t) / n + 0.03; c, s = math.cos(a), math.sin(a); y0, y1 = y + h * t, y + h * min(1.03, t + rnd.uniform(1.15, 1.75) / rows)
            k.face('plaster', [(u + c * q - s * w, v + s * q + c * w, y0 + h * 0.03), (u + c * (q * 0.9 + 0.05 * r) , v + s * (q * 0.9 + 0.05 * r), y0 - h * 0.02), (u + c * q + s * w, v + s * q - c * w, y0 + h * 0.03), (u + c * o, v + s * o, y1)], dim(col, rnd.uniform(0.8, 1.2)), (c, s, 0.35))


def blooms(k, u0, u1, v0, v1, y, cols, seed=0, step=0.17):
    """A box of flowers: small heads of petals among leaves."""
    rnd = np.random.default_rng(seed)
    for u in np.arange(u0 + step / 2, u1, step):
        for v in np.arange(v0 + step / 2, v1, step):
            x, z, h, r = u + rnd.uniform(-0.05, 0.05), v + rnd.uniform(-0.05, 0.05), y + rnd.uniform(0.07, 0.16), rnd.uniform(0.065, 0.1); a0 = rnd.uniform(0, 2); c = cols[rnd.integers(len(cols))]; P = [(x + r * math.cos(a0 + i * math.pi / 2), z + r * math.sin(a0 + i * math.pi / 2), h) for i in range(4)]
            for i in range(4): m = a0 + (i + 0.5) * math.pi / 2; k.face('plaster', [P[i], P[(i + 1) % 4], (x, z, h + 0.05)], c, (math.cos(m) * 0.4, math.sin(m) * 0.4, 1))
            for i in range(3): a = a0 + i * 2.1; k.face('plaster', [(x, z, y), (x + 0.12 * math.cos(a) - 0.04 * math.sin(a), z + 0.12 * math.sin(a) + 0.04 * math.cos(a), y + 0.07), (x + 0.12 * math.cos(a) + 0.04 * math.sin(a), z + 0.12 * math.sin(a) - 0.04 * math.cos(a), y + 0.07)], 0x6d8f55, (0, 0, 1))


def tub(k, at, d, l, w, h, col, part, cols, seed):
    """A flower box l by w by h, its rim and what grows in it."""
    e = Kit(k.y0, seed); y = 0.0; e.box(part, -l / 2, l / 2, -w / 2, w / 2, y - 0.2, y + h, col, 't'); t = 0.07; e.box(part, -l / 2 + t, l / 2 - t, -w / 2 + t, w / 2 - t, y + h - 0.06, y + h - 0.05, 0x5a4a3c, 'b')
    for a, b, c, f in ((-l / 2, l / 2, -w / 2, -w / 2 + t), (-l / 2, l / 2, w / 2 - t, w / 2), (-l / 2, -l / 2 + t, -w / 2 + t, w / 2 - t), (l / 2 - t, l / 2, -w / 2 + t, w / 2 - t)): e.box(part, a, b, c, f, y + h - 0.05, y + h + 0.02, dim(col, 1.08), '')
    if part == 'wood':
        for i in range(1, 4):
            for v in (-1, 1): e.box('wood', -l / 2, l / 2, *sorted((v * w / 2, v * (w / 2 + 0.012))), y + h * i / 4 - 0.012, y + h * i / 4 + 0.012, dim(col, 0.6), '')
        for u in (-1, 1):
            for v in (-1, 1): e.box('wood', *sorted((u * l / 2, u * (l / 2 + 0.03))), *sorted((v * w / 2, v * (w / 2 - 0.09))), y - 0.1, y + h, dim(col, 0.85), '')
    if cols: blooms(e, -l / 2 + 0.08, l / 2 - 0.08, -w / 2 + 0.08, w / 2 - 0.08, y + h - 0.05, cols, seed)
    return e


def bussijaam():
    X, Z = 15738.0, 2492.0; G = 50.85; PL = place.Place('tapa-bussijaam', (X, Z), G); k = Kit(PL.y0, 91); CR, DK, RF = 0xe8d6b2, 0x33383a, 0xbfc4c6
    NW, SW, SE, NE = (15728.52, 2479.3), (15731.65, 2496.29), (15752.3, 2492.51), (15749.2, 2475.54); EV, RG = 54.25, 56.15; g = lambda p: M.ground(*p)
    def front(a, b, top, seed, **o): f = PL.front(k, a, b, top, CR, cut=False, proud=0.02, seed=seed, lit=0.3, **o); f.zones.append((0.0, f.L, f.y0, f.yg(1) + 0.22, 0x9b958c, 'concrete')); return f
    # its west side: the wall with the name, then the café's glass leaning out over the pavement, dark posts, a door
    f = front(NW, SW, EV, 1); L = f.L; s0, st = 6.9, 6.05; y0 = f.yg(10) + 0.08; y1 = EV - 0.12; T = lambda s: s0 + (st - s0) * (s - y0) / (y1 - y0)
    f.cut(12.05, 9.9, y0, y1, None, 0, 0.35); f.quad('plaster', [(7.1, 0.0, y0), (7.1, 0.0, y1), (st + 0.06, 0.0, y1)], CR, (*f.n, 0)); f.quad('plaster', [(7.1, -0.02, y0 - 0.02), (17.0, -0.02, y0 - 0.02), (17.0, -0.3, y0 - 0.02), (7.1, -0.3, y0 - 0.02)], 0x9b958c, (0, 0, 1))
    e = Kit(k.y0, 92); text(e, 'BUSSIJAAM', 0, 0, 0, 0.36, 0x2f2d31, flip=1, part='metal'); lay(k, e, f.P(2.75, 0.03, 0)[:2], (f.d[0], f.d[1]), EV - 0.78)
    for i, (a, b) in enumerate(zip((7.0, 8.55, 9.9, 11.2, 12.6, 14.2, 15.7), (8.55, 9.9, 11.2, 12.6, 14.2, 15.7, 17.0))):
        o = dict(s0=a, s1=b, s=(a + b) / 2, w=b - a, y0=y0, y1=y1, sp=y1, arc=None, depth=0.3); f.pane(o, a, b, y0, y1, 0.3, (0x4a5a62, 0x3d4a52, 0x56666c)[i % 3], 'glass'); f.box('metal', b - 0.05, b + 0.05, -0.3, -0.16, y0, y1, DK, '')
        for y in (y0 + 0.05, y0 + 2.2, y1 - 0.05): f.box('metal', a, b, -0.3, -0.18, y - 0.045, y + 0.045, DK, '')
        if i % 2 == 0: f.pane(o, a + 0.25, b - 0.25, y0 + 0.55, y0 + 1.5, 0.285, 0xe8c98f, 'lamp', lit=True)
    f.box('metal', 10.0, 11.1, -0.3, -0.12, y0, y0 + 2.12, 0x4a5156, 'b'); f.box('glass', 10.12, 10.98, -0.14, -0.1, y0 + 0.2, y0 + 2.0, 0x55656c, '')
    for a, b in ((T(y0) - 0.02, st), (9.2, 8.5), (12.3, 13.1), (15.9, 15.1)): k.bar('metal', f.P(a, 0.02, y0), f.P(b, 0.02, y1), 0.12, 0.14, DK)
    f.box('metal', st - 0.1, L + 0.05, -0.05, 0.08, y1 - 0.02, y1 + 0.12, DK, ''); f.done(); f.pipe(0.3, G, EV, DK, 0.05); f.pipe(5.25, G, EV, DK, 0.05)
    # its south gable: glass round the corner under a slanting head, pictures of the kitchen over the veranda, an air pump
    f = front(SW, SE, gable(21.0, EV, RG, 0.5), 2); y0 = f.yg(2) + 0.08; f.cut(2.05, 3.7, y0, y0 + 2.45, None, 0, 0.3)
    for i in range(3): a, b = 0.22 + 1.22 * i, 1.44 + 1.22 * i; o = dict(s0=a, s1=b, s=0, w=1.2, y0=y0, y1=y0 + 2.45, sp=y0 + 2.45, arc=None, depth=0.28); f.pane(o, a, b, y0, y0 + 2.45, 0.28, (0x4a5a62, 0x3d4a52, 0x56666c)[i], 'glass'); f.box('metal', b - 0.05, b + 0.05, -0.28, -0.14, y0, y0 + 2.45, DK, ''); f.box('metal', a, b, -0.28, -0.16, y0, y0 + 0.09, DK, '')
    f.slope('metal', 0.1, y0 + 2.95, 4.0, y0 + 2.4, -0.14, 0.1, DK); k.bar('metal', f.P(0.45, 0.03, y0 + 2.8), f.P(1.3, 0.03, y0), 0.12, 0.14, DK); k.bar('metal', f.P(0.08, 0.02, y0), f.P(0.08, 0.02, y0 + 2.95), 0.12, 0.12, DK)
    f.box('metal', 8.8, 12.3, 0, 0.05, 54.35, 55.25, 0xefe9de, '')
    for i, c in enumerate((0x8a4d4a, 0x6b4a44, 0x9a6a52, 0x7a4a56, 0x8d5f4c)): u = 9.18 + 0.68 * i; f.box('metal', u - 0.28, u + 0.28, 0.05, 0.06, 54.43, 55.17, 0xe3d6c8, ''); [f.box('metal', u + a, u + b, 0.06, 0.07, 54.43 + c0, 54.43 + c1, c, '') for a, b, c0, c1 in (((-0.04, 0.04, 0.08, 0.64), (-0.1, 0.1, 0.44, 0.62)) if i == 0 else ((-0.14, -0.08, 0.1, 0.6), (0.08, 0.14, 0.1, 0.6), (-0.1, 0.1, 0.3, 0.36)) if i == 1 else ((-0.16, 0.16, 0.12, 0.2), (-0.16, 0.16, 0.28, 0.36), (-0.16, 0.16, 0.44, 0.52)) if i == 2 else ((-0.13, 0.13, 0.14, 0.56), (-0.07, 0.07, 0.08, 0.62)) if i == 3 else ((-0.15, 0.1, 0.12, 0.34), (0.1, 0.18, 0.18, 0.28), (-0.18, 0.14, 0.06, 0.1)))]
    f.box('metal', 5.55, 6.45, 0.05, 0.4, 53.35, 54.05, 0xe6e6e2, ''); e = Kit(k.y0, 1); disc(e, 'metal', 0, 0, 0, 0.27, 0x8b8f92, 1, 12); lay(k, e, f.P(5.92, 0.405, 0)[:2], (f.d[0], f.d[1]), 53.7)
    for a, b in ((8.9, 1.7), (18.3, 1.3)): f.win(a, b, y0 + 0.75, y0 + 2.1, panes=(2, 1), frame=DK, sill=None)
    f.done()
    for s0_, w, dp in ((5.6, 5.4, 3.3), (13.2, 6.0, 2.9)):  # (the verandas: glass walls in dark frames, ribbed clear sheets over them)
        ya, yb = y0 + 2.95, y0 + 2.45; f.quad('glass', [(s0_ - 0.15, 0, ya), (s0_ + w + 0.15, 0, ya), (s0_ + w + 0.15, dp + 0.25, yb), (s0_ - 0.15, dp + 0.25, yb)], 0xb9cdc6, (f.n[0] * 0.2, f.n[1] * 0.2, 1), True); f.quad('metal', [(s0_ - 0.15, 0, ya - 0.05), (s0_ + w + 0.15, 0, ya - 0.05), (s0_ + w + 0.15, dp + 0.25, yb - 0.05), (s0_ - 0.15, dp + 0.25, yb - 0.05)], 0x8a9896, (0, 0, -1))
        for i in range(9): s = s0_ + w * i / 8; k.bar('metal', f.P(s, 0, ya + 0.03), f.P(s, dp + 0.25, yb + 0.03), 0.05, 0.05, 0xd9e0dc if i % 4 else DK)
        f.box('metal', s0_ - 0.1, s0_ + w + 0.1, dp, dp + 0.12, yb - 0.17, yb - 0.03, DK, '')
        for i in range(6):
            s = s0_ + w * i / 5; f.box('metal', s - 0.05, s + 0.05, dp - 0.02, dp + 0.08, y0 - 0.1, yb - 0.1, DK, '')
            if i < 5: f.quad('glass', [(s, dp, y0 + 0.1), (s + w / 5, dp, y0 + 0.1), (s + w / 5, dp, yb - 0.17), (s, dp, yb - 0.17)], (0x7f9aa0, 0x6d868c, 0x8aa3a3)[i % 3], (*f.n, 0))
        for g0, s in ((-1, s0_), (1, s0_ + w)):
            f.quad('glass', [(s, 0, y0 + 0.1), (s, dp, y0 + 0.1), (s, dp, yb - 0.1), (s, 0, ya - 0.1)], 0x7b9399, (f.d[0] * g0, f.d[1] * g0, 0)); [f.box('metal', s - 0.04, s + 0.04, d - 0.04, d + 0.04, y0 - 0.1, ya - 0.1 - 0.5 * d / dp, DK, '') for d in (0.05, dp / 2)]
        f.box('metal', s0_, s0_ + w, dp - 0.03, dp + 0.06, y0 - 0.1, y0 + 0.12, DK, ''); f.box('metal', s0_, s0_ + w, dp - 0.01, dp + 0.05, y0 + 0.95, y0 + 1.0, DK, '')
        c = f.P(s0_ + w / 2, dp / 2, 0); PL.block(c[0] + X, c[1] + Z, math.atan2(f.d[1], f.d[0]), w, dp, y0 - 0.5, yb)
    f = front(SE, NE, EV, 3); [f.win(s, 1.3, 52.3, 53.5, panes=(2, 1), frame=PVC) for s in (3, 7.5, 12)]; f.door(15.2, 1.0, f.yg(15.2) + 0.1, f.yg(15.2) + 2.2, col=0x8d8d8a, leaves=1); f.done()
    f = front(NE, NW, gable(21.0, EV, RG, 0.5), 4); [f.win(s, 1.3, 52.3, 53.5, panes=(2, 1), frame=PVC) for s in (4, 9.5, 17)]; f.door(12.8, 1.0, f.yg(12.8) + 0.1, f.yg(12.8) + 2.2, col=0x8d8d8a, leaves=1); f.done()
    sheetroof(k, PL, [SW, SE, NE, NW], ((*mid(SW, SE), RG), (*mid(NE, NW), RG)), EV, RF, over=0.45, pitch=0.42, gut=DK, soffit=0xb8a888, seam=dim(RF, 1.1))
    for x, z, h, c in ((15737.5, 2482.0, 0.75, 0xc4c8c9), (15738.2, 2485.4, 0.95, 0x8b9298), (15741, 2484, 0.5, 0xc4c8c9)): e = Kit(k.y0, 5); e.box('metal', -0.45, 0.45, -0.45, 0.45, 55.3, 55.9 + h, c, 'b'); e.box('metal', -0.55, 0.55, -0.55, 0.55, 55.9 + h, 56.0 + h, dim(c, 1.05), ''); lay(k, e, PL.uv((x, z)), (0.98, -0.18))
    PL.house(5032, 15740.5, 2485.9, CR, hide=True)
    # the kerb's concrete boxes, the terrace's timber ones with thujas, closed parasols, glasshouses, red sofas, a bare lit tree
    d = np.array(SW) - NW; d = d / np.hypot(*d); n = np.array((d[1], -d[0])); n = n if n @ (np.array(NW) - SE) > 0 else -n; W = lambda a, b: np.array(NW) + d * a + n * b; WH, YL, MX = [0xf2efe6, 0xe9e2d6, 0xd8a2b6], [0xf0c843, 0xe8b838], [0xf0c843, 0x8c74b0, 0xf2efe6, 0xe08a4a]
    for i, (a, c) in enumerate(((1.2, WH), (4.0, WH + YL[:1]), (6.9, YL), (9.8, WH), (13.0, WH), (16.0, YL), (19.4, WH), (22.8, WH + YL), (26.3, YL), (29.6, MX))): p = W(a, 2.35); lay(k, tub(k, p, d, 1.95, 0.62, 0.52, 0x8f8a86, 'concrete', c, 100 + i), PL.uv(p), tuple(d), g(p)); PL.block(*p, math.atan2(d[1], d[0]), 1.95, 0.62, g(p) - 0.5, g(p) + 0.52)
    hold = parts.hold; hold(0.75); TH = 0x7ba45f
    for i, (a, b, l, c) in enumerate(((18.9, -0.6, 1.9, MX), (20.9, -0.6, 1.9, YL), (23.6, -0.6, 1.9, MX), (25.6, -0.6, 1.9, YL), (28.2, -0.6, 1.9, MX), (30.1, -0.6, 1.7, YL))): p = W(a, b); lay(k, tub(k, p, d, l, 0.62, 0.85, 0x7b6352, 'wood', c, 120 + i), PL.uv(p), tuple(d), g(p))
    for i in range(5):                                    # (the row by the street, a thuja or three in each)
        p = W(30.7, -2.1 - 2.3 * i); lay(k, tub(k, p, d, 0.62, 1.9, 0.85, 0x8d7560, 'wood', None, 130 + i), PL.uv(p), tuple(d), g(p))
        for j in range(3): q = W(30.7, -1.55 - 2.3 * i - 0.55 * j); sprays(k, *PL.uv(q), g(q) + 0.75, 1.75 + 0.15 * ((i + j) % 3), 0.33, TH, 140 + 3 * i + j, 6)
    for i, (a, b, h) in enumerate(((18.3, -1.5, 1.7), (19.4, -1.7, 1.5), (20.6, -1.6, 1.8), (21.6, -1.8, 1.6), (19.0, -3.3, 1.7), (20.0, -4.2, 1.6))): q = W(a, b); sprays(k, *PL.uv(q), g(q) + 0.1, h + 0.4, 0.32, TH, 170 + i, 6)
    for i, (a, b) in enumerate(((17.9, 0.6), (18.2, -0.2))): q = W(a, b); sprays(k, *PL.uv(q), g(q) + 0.35, 0.55, 0.5, 0xb9c65a, 180 + i, 4, soft_=0.35); lay(k, tub(k, q, d, 1.0, 0.6, 0.45, 0x8f8a86, 'concrete', None, 182 + i), PL.uv(q), tuple(d), g(q))
    A = [W(18.2, -2.4), W(18.2, -9.8), W(29.6, -9.8), W(29.6, -1.4), W(22, -1.4)]; k.face('plaster', [(*PL.uv(p), g(p) + 0.06) for p in (A[0], A[1], A[2], A[3])], 0x9db573, (0, 0, 1), lit=True)
    hold(1.0)
    for a, b in ((24.6, -4.3), (26.0, -6.6)):             # (parasols, tied up)
        q = W(a, b); u, v = PL.uv(q); y = g(q); k.lathe('metal', u, v, [(0.035, y), (0.035, y + 3.35)], 0xe2ddd2, 6); k.lathe('plaster', u, v, [(0.12, y + 0.75), (0.42, y + 1.15), (0.36, y + 1.8), (0.24, y + 2.7), (0.17, y + 3.3), (0.0, y + 3.36)], 0xd3b487, 7, False)
        for i in range(7): t = 2 * math.pi * i / 7; k.bar('plaster', (u + 0.4 * math.cos(t), v + 0.4 * math.sin(t), y + 1.2), (u + 0.18 * math.cos(t), v + 0.18 * math.sin(t), y + 3.25), 0.05, 0.05, dim(0xd3b487, 0.86))
        k.lathe('concrete', u, v, [(0.32, y), (0.32, y + 0.12), (0.08, y + 0.16)], 0x9b958c, 10)
    for (cx, cz) in ((15743.9, 2504.0), (15748.4, 2503.2)):
        e = Kit(k.y0, 6); w, l, h, r = 2.5, 4.0, 1.85, 2.6; FR = 0xe4e6e2
        for u in (-w / 2, w / 2): e.face('glass', [(u, -l / 2, 0.1), (u, l / 2, 0.1), (u, l / 2, h), (u, -l / 2, h)], 0xb4c5c6, (u, 0, 0)); e.face('glass', [(u, -l / 2, h), (u, l / 2, h), (0, l / 2, r), (0, -l / 2, r)], 0xdfe7e8, (u, 0, 1.5), lit=True); [e.bar('metal', (u, v, 0), (u, v, h), 0.05, 0.05, FR) for v in np.linspace(-l / 2, l / 2, 5)]; [e.bar('metal', (u, v, h), (0, v, r), 0.05, 0.05, FR) for v in np.linspace(-l / 2, l / 2, 5)]; [e.bar('metal', (u, -l / 2, y), (u, l / 2, y), 0.05, 0.05, FR) for y in (0.05, 0.9, h)]
        for v in (-l / 2, l / 2): e.face('glass', [(-w / 2, v, 0.1), (w / 2, v, 0.1), (w / 2, v, h), (-w / 2, v, h)], 0xaebfc1, (0, v, 0)); e.face('glass', [(-w / 2, v, h), (w / 2, v, h), (0, v, r)], 0xb9c9ca, (0, v, 0)); [e.bar('metal', (u, v, 0), (u, v, h + 0.3), 0.05, 0.05, FR) for u in (-0.45, 0.45)]
        e.bar('metal', (0, -l / 2, r), (0, l / 2, r), 0.08, 0.06, FR); lay(k, e, PL.uv((cx, cz)), (0.98, -0.18), g((cx, cz))); PL.block(cx, cz, -0.18, w, l, G - 0.5, G + 2.2)
    hold(0.5); e = Kit(k.y0, 7)
    for u in (-1.2, 0.0, 1.2): e.box('plaster', u - 0.55, u + 0.55, -0.4, 0.4, 0.12, 0.42, 0xb83a35, ''); e.box('plaster', u - 0.55, u + 0.55, 0.25, 0.45, 0.42, 0.85, 0xb83a35, ''); [e.box('plaster', *sorted((u + s * 0.55, u + s * 0.42)), -0.4, 0.4, 0.42, 0.6, 0xa8332f, '') for s in (-1, 1)]
    lay(k, e, PL.uv((15740.4, 2506.0)), (0.9, -0.43), g((15740.4, 2506))); hold(1.0)
    q = W(21.9, 0.1); u, v = PL.uv(q); y = g(q); k.tube('wood', [(u, v, y), (u + 0.05, v, y + 1.6), (u, v + 0.05, y + 2.7)], 0.09, 0x5b4a42, 6)
    for a, h in ((0.4, 1.0), (2.2, 0.9), (3.9, 1.1), (5.3, 0.8)): k.tube('wood', [(u, v, y + 2.4 + 0.1 * a / 5), (u + 0.35 * math.cos(a), v + 0.35 * math.sin(a), y + 2.7), (u + 0.75 * math.cos(a), v + 0.75 * math.sin(a), y + 2.4 + h)], 0.035, 0x5b4a42, 5)
    k.shade(1.2, 24, 0.75); PL.save({'maja': k})


# ------------------------------------------------------------------ by the roundabout: the green kiosk of a shop, an unpainted timber house of two storeys, the driving
# school's long yellow house
def ringtee():
    X, Z = 15645.0, 2553.0; G = 50.4; PL = place.Place('tapa-ringtee', (X, Z), G); k = Kit(PL.y0, 95); o = dict(frame=PVC, depth=0.1)
    def front(a, b, top, col, seed, part='plaster', **q): return PL.front(k, a, b, top, col, cut=False, proud=q.pop('proud', 0.02), seed=seed, lit=q.pop('lit', 0.12), part=part, **q)
    # the kiosk: green boards to the street under a deep green band, white brick round it, one slope of old grey sheets
    A, B, C, D = (15687.1, 2566.06), (15680.96, 2558.63), (15674.63, 2563.89), (15680.8, 2571.26); hi, lo = 54.62, 54.05; parts.hold(0.7); GN = 0x58ad5a; f = front(A, B, hi, GN, 1, 'boards'); g = f.yg(4) + 0.05; f.zones.append((0.0, f.L, f.y0, g + 0.2, 0x9b958c, 'concrete'))
    for s in (3.7, 5.88, 8.06): f.win(s, 2.02, g + 1.02, g + 2.55, panes=(2, 1), sill=PVC, case=0.08, cc=PVC, **o)
    f.win(2.1, 0.72, g + 1.02, g + 2.55, panes=(1, 1), sill=PVC, case=0.08, cc=PVC, **o); f.door(0.95, 1.35, g + 0.22, g + 2.45, col=0x4c9a50, leaves=2, kind='plank', depth=0.08); f.box('concrete', 0.1, 1.95, 0, 1.0, g - 0.4, g + 0.17, 0x9b958c, '')
    for s in (4.8, 5.4, 7.1, 7.7, 8.3): [f.box('metal', s0, s0 + 0.02, -0.07, -0.05, g + 1.05, g + 2.5, 0xb8bab8, 'bt') for s0 in (s - 0.15, s + 0.15)]
    for y in (1.35, 1.65, 1.95, 2.25): f.box('metal', 4.9, 9.05, -0.07, -0.055, g + y, g + y + 0.015, 0xb8bab8, '')
    f.box('boards', -0.35, f.L + 0.35, 0, 0.35, g + 2.95, hi + 0.02, GN, '')
    for s in np.arange(-0.3, f.L + 0.35, 0.16): f.box('wood', s, s + 0.018, 0.35, 0.362, g + 2.97, hi - 0.14, dim(GN, 0.72), 'bt')
    f.box('wood', -0.4, f.L + 0.4, 0.3, 0.42, hi - 0.12, hi + 0.04, dim(GN, 1.12), ''); f.done(); parts.hold(1.0); WB = 0xd9d3c8
    for p, q, t, i in ((B, C, [(0, hi), (8.2, lo)], 2), (C, D, lo, 3), (D, A, [(0, lo), (8.2, hi)], 4)):
        f = front(p, q, t, WB, i, 'brick'); f.zones.append((0.0, f.L, f.y0, g + 0.2, 0x9b958c, 'concrete')); L = f.L
        if i == 2: f.win(1.15, 1.55, g + 1.0, g + 2.5, panes=(2, 1), sill=PVC, **o)
        if i == 3: f.win(2.5, 1.3, g + 1.3, g + 2.4, panes=(2, 1), sill=PVC, **o); f.door(6.8, 1.0, g + 0.2, g + 2.25, col=0x7d8f7b, leaves=1)
        f.done(); parts.hold(0.7); h0, h1 = (hi, lo) if i == 2 else (lo, hi)
        if i != 3: f.quad('boards', [(0, 0.05, g + 2.95), (L, 0.05, g + 2.95 - 0.0), (L, 0.05, h1), (0, 0.05, h0)], GN, (*f.n, 0)); f.slope('wood', -0.3, h0 - 0.1, L + 0.3, h1 - 0.1, 0.16, 0.12, dim(GN, 1.12)); f.box('boards', 0, L, 0, 0.05, g + 2.93, g + 2.95, dim(GN, 0.8), '')
        parts.hold(1.0)
    c = [np.array(p) for p in (A, B, C, D)]; m = sum(c) / 4; E = [p + (p - m) / np.hypot(*(p - m)) * 0.62 for p in c]; Y = lambda p: hi + 0.05 + (lo - hi) * (((p - c[1]) @ (c[2] - c[1])) / ((c[2] - c[1]) @ (c[2] - c[1])))
    q = [(*PL.uv(p), Y(p)) for p in E]; k.face('concrete', q, 0x9d9a96, (0, 0, 1), lit=True); k.face('wood', [(a, b, y - 0.1) for a, b, y in q], 0x6f7f68, (0, 0, -1))
    for i in range(4): a, b = q[i], q[(i + 1) % 4]; t = (a[0] + b[0]) / 2 - PL.uv(m)[0], (a[1] + b[1]) / 2 - PL.uv(m)[1]; k.face('concrete', [a, b, (*b[:2], b[2] - 0.1), (*a[:2], a[2] - 0.1)], 0x8c8986, (*t, 0))
    for i in range(1, 27): t = i / 27; a, b = np.array(q[0]) + (np.array(q[1]) - q[0]) * t, np.array(q[3]) + (np.array(q[2]) - q[3]) * t; k.bar('concrete', (a[0], a[1], a[2] + 0.01), (b[0], b[1], b[2] + 0.01), 0.12, 0.05, 0xa5a29d)
    PL.house(5015, 15680.9, 2564.9, WB, hide=True)
    # the timber house: grey boards gone orange where the paint sat, a band of upright boards between its storeys, shop windows below
    S0, N0, W0, W1, W2, W3, W4, S1 = (15645.56, 2557.55), (15638.71, 2548.57), (15620.55, 2562.27), (15622.47, 2564.79), (15619.85, 2566.76), (15622.36, 2570.05), (15624.96, 2568.05), (15627.4, 2571.26); EV, RG = 57.45, 60.25; WD, OR, FR = 0xc6b59b, 0xcfa06a, 0x9a7058
    def timber(f, y):
        f.zones.append((0.0, f.L, f.y0, y + 0.62, 0xa79e92, 'stone'))
        for y0, y1, c, p in ((y + 0.62, y + 0.74, OR, 0.06), (54.5, 54.6, WD, 0.07), (55.12, 55.22, WD, 0.09), (EV - 0.02, EV + 0.1, OR, 0.07)): f.box('wood', -0.03, f.L + 0.03, 0, p, y0, y1, c, '')
        f.box('wood', 0, f.L, 0, 0.03, 54.6, 55.12, OR, ''); [f.box('wood', s, s + 0.015, 0.03, 0.036, 54.6, 55.12, dim(OR, 0.7), 'bt') for s in np.arange(0.2, f.L, 0.17)]
        for a, b in ((-0.03, 0.16), (f.L - 0.16, f.L + 0.03)): f.box('wood', a, b, 0, 0.05, y + 0.62, EV, dim(WD, 0.85), 'b')
    def up(f, s, w=1.0): f.win(s, w, 55.32, 56.95, panes=(3, 3), trans=0.66, frame=0xefe9dc, case=0.13, cc=FR, sill=FR, depth=0.12, lit=0.0); f.box('wood', s - w / 2 - 0.25, s + w / 2 + 0.25, 0, 0.14, 57.08, 57.2, FR, '')
    f = front(S0, N0, gable(11.29, EV, RG), WD, 11, 'boards', lit=0.0); y = f.yg(5) + 0.0; timber(f, y); up(f, 2.6); up(f, 8.75)
    for s in (2.65, 8.85): f.win(s, 1.55, y + 1.0, y + 3.0, panes=(1, 1), frame=0xefe9dc, case=0.13, cc=FR, sill=FR, depth=0.12, lit=0.0)
    f.door(5.7, 1.4, y + 0.28, y + 3.05, col=0x8a5550, leaves=1, light=0.16, case=0.12, cc=FR); f.box('wood', 5.35, 6.05, -0.18, -0.14, y + 1.5, y + 2.45, 0x2f343c, ''); f.box('stone', 4.8, 6.6, 0, 0.9, y - 0.4, y + 0.22, 0xa39b90, ''); f.box('wood', 4.75, 6.85, 0, 0.05, y + 3.42, y + 3.68, 0x8f8172, '')
    f.win(5.65, 0.95, 58.6, 59.15, panes=(1, 1), frame=0x9a8a74, case=0.14, cc=dim(WD, 0.85), sill=None, depth=0.1, lit=0.0); f.done()
    for a, b, i in ((N0, W0, 12), (S1, S0, 13)):
        f = front(a, b, EV, WD, i, 'boards', lit=0.0); y = f.yg(10); timber(f, y)
        for j in range(6): up(f, f.L * (j + 0.5) / 6)
        for j in range(6):
            s = f.L * (j + 0.5) / 6
            if i == 13 and j == 4: f.door(s, 1.1, y + 0.3, y + 2.6, col=0x7d5a4c, leaves=2, case=0.12, cc=FR); f.box('stone', s - 0.9, s + 0.9, 0, 0.9, y - 0.4, y + 0.24, 0xa39b90, ''); f.quad('metal', [(s - 1.2, 0, y + 3.35), (s + 1.2, 0, y + 3.35), (s + 1.2, 1.4, y + 3.0), (s - 1.2, 1.4, y + 3.0)], 0x8c8986, (f.n[0] * 0.25, f.n[1] * 0.25, 1)); f.box('wood', s - 1.2, s + 1.2, 1.34, 1.42, y + 2.88, y + 3.02, 0x6f5a4a, ''); [k.bar('wood', f.P(s + q, 1.35, y + 2.95), f.P(s + q, 0.05, y + 2.0), 0.08, 0.08, 0x6f5a4a) for q in (-1.1, 1.1)]
            else: f.win(s, 1.0, y + 1.3, y + 2.95, panes=(3, 3), trans=0.66, frame=0xefe9dc, case=0.13, cc=FR, sill=FR, depth=0.12, lit=0.0)
        f.done()
    f = front(W0, S1, gable(11.3, EV, RG), WD, 14, 'boards', lit=0.0); y = f.yg(5); timber(f, y); up(f, 1.6); f.done()
    for a, b, t, i in ((W1, W2, 57.1, 15), (W2, W3, gable(4.15, 57.1, 57.75), 16), (W3, W4, 57.1, 17)):
        f = front(a, b, t, WD, i, 'boards', lit=0.0); f.zones.append((0.0, f.L, f.y0, f.yg(1) + 0.6, 0xa79e92, 'stone'))
        if i == 16: f.win(2.05, 0.9, 54.6, 56.0, panes=(2, 3), frame=0xefe9dc, case=0.13, cc=FR, lit=0.0); f.door(2.05, 1.0, f.yg(2) + 0.2, f.yg(2) + 2.3, col=0x7d5a4c, leaves=1, case=0.12, cc=FR)
        f.done()
    grey_roof(k, PL, [S0, N0, W0, S1], ((*mid(S0, N0), RG), (*mid(W0, S1), RG)), EV, over=0.65); grey_roof(k, PL, [W2, W3, W4, W1], ((*mid(W2, W3), 57.75), (*mid(W1, W4), 57.75)), 57.1, over=0.4)
    for t in (0.24, 0.62): p = mid(mid(S0, N0), mid(W0, S1), t); chimney(k, PL, p[0], p[1], 59.7, 61.2, 0.6, 0.6, 0xd9d0c2, turn=(0.8, -0.6))
    PL.house(4984, 15632.7, 2559.9, WD, hide=True)
    a, b, c, d = (15572.4, 2603.9), (15559.3, 2613.49), (15562.69, 2617.96), (15575.72, 2608.46)       # (the long shed behind, one body with it on the map)
    for p, q, t, i in ((a, b, [(0, 53.5), (16.2, 52.0)], 18), (b, c, 52.0, 19), (c, d, [(0, 52.0), (16.1, 52.8)], 20), (d, a, [(0, 52.8), (5.6, 53.5)], 21)): f = front(p, q, t, 0xb3a999, i, 'plaster'); [f.door(s, 2.2, f.yg(s) + 0.05, f.yg(s) + 1.95 if i != 20 else f.yg(s) + 1.6, col=0x7b6a58, leaves=2, kind='plank') for s in ([2.5, 6.5] if i == 18 else [])]; f.done()
    k.face('concrete', [(*PL.uv(p), y) for p, y in ((a, 53.55), (b, 52.05), (c, 52.05), (d, 52.85))], 0x8c8986, (0, 0, 1), lit=True)
    # the driving school: upright cream boards, brown frames, a small gable over the door, grey sheets
    E0, E1, N1, N2, W5, S2 = (15625.67, 2547.9), (15621.96, 2537.05), (15585.85, 2549.29), (15584.8, 2553.36), (15587.43, 2560.85), (15587.43, 2560.87); EV, RG = 53.93, 55.72; YL, BR = 0xefd9a4, 0x6d5140
    f = front(E0, E1, gable(11.47, EV, RG), YL, 31, 'plaster'); y = f.yg(5.5) + 0.02
    for s, w in ((2.7, 2.25), (8.5, 2.4)): f.win(s, w, y + 0.85, y + 2.2, panes=(1, 1), frame=BR, case=0.09, cc=BR, sill=BR, depth=0.1, lit=0.0, curtain=True); [f.box('plaster', a, a + 0.05, -0.09, -0.075, y + 0.9, y + 2.15, 0xe6e4da, 'bt') for a in np.arange(s - w / 2 + 0.12, s + w / 2 - 0.1, 0.16)]
    f.door(5.55, 0.95, y + 0.05, y + 2.1, col=0x8f8d86, leaves=1, kind='glass', case=0.06, cc=BR)
    for g_ in (-1, 1): f.quad('metal', [(5.55, 0, y + 2.85), (5.55, 1.0, y + 2.85), (5.55 + g_ * 1.2, 1.0, y + 2.32), (5.55 + g_ * 1.2, 0, y + 2.32)], 0x8a7a5c, (f.d[0] * g_, f.d[1] * g_, 2)); f.quad('wood', [(5.55, 1.0, y + 2.83), (5.55 + g_ * 1.2, 1.0, y + 2.3), (5.55 + g_ * 1.2, 1.0, y + 2.18), (5.55, 1.0, y + 2.68)], YL, (*f.n, 0)); k.bar('wood', f.P(5.55 + g_ * 1.05, 0.95, y + 2.3), f.P(5.55 + g_ * 1.05, 0.03, y + 1.75), 0.06, 0.06, BR)
    for s in np.arange(0.15, 11.4, 0.2): f.box('wood', s, s + 0.03, 0, 0.018, y + 0.12, f.topat(s) - 0.02, dim(YL, 0.93), 'bt') if not any(a < s < b for a, b in ((1.45, 3.95), (7.2, 9.85), (4.95, 6.15))) else f.box('wood', s, s + 0.03, 0, 0.018, y + 2.45, f.topat(s) - 0.02, dim(YL, 0.93), 'bt')
    f.box('metal', 4.05, 7.1, 0.02, 0.07, y + 3.2, y + 3.62, 0xf2efe6, ''); e = Kit(k.y0, 8); text(e, 'TAPA AUTOKOOL', 0, 0, 0, 0.22, 0x3b373c, part='metal'); lay(k, e, f.P(5.57, 0.075, 0)[:2], (f.d[0], f.d[1]), y + 3.3)
    for a, b in ((-0.02, 0.14), (f.L - 0.14, f.L + 0.02)): f.box('wood', a, b, 0, 0.04, y, EV, dim(YL, 1.05), 'b')
    f.done(); f = front(E1, N1, EV, 0xe6cf9c, 32); [f.win(s, 1.5, y + 0.95, y + 2.15, panes=(2, 1), frame=PVC, sill=BR) for s in (3, 7.5, 12, 19, 24, 29, 34)]; f.door(15.6, 1.0, f.yg(15) + 0.1, f.yg(15) + 2.1, col=0x8f6a4c, leaves=1); f.done()
    f = front(W5, E0, EV + 0.1, 0xb8433c, 33, 'boards'); f.zones.append((26.0, f.L, f.y0, EV + 0.1, 0xe6cf9c, 'plaster')); [f.door(s, 2.6, f.yg(s) + 0.05, f.yg(s) + 2.4, col=0xa23a35, leaves=2, kind='plank') for s in (5, 12, 19)]; [f.win(s, 1.4, y + 0.95, y + 2.15, panes=(2, 1), frame=PVC, sill=BR) for s in (29.5, 34, 38)]; f.done()
    f = front(N1, N2, [(0, EV), (4.2, 54.95)], 0xe6cf9c, 34); f.done(); f = front(N2, W5, [(0, 54.95), (2.0, RG), (7.96, EV + 0.1)], 0xe6cf9c, 35); f.done()
    NWc = (15584.0, 2549.95); sheetroof(k, PL, [E0, E1, NWc, W5], ((*mid(E0, E1), RG), (*mid(NWc, W5), RG)), EV, 0x9a9c9c, over=0.45, pitch=0.5, gut=0x6d6e70, soffit=0xcbbf9f)
    PL.house(5006, 15605.2, 2548.9, YL, hide=True)
    k.shade(1.2, 24, 0.75); PL.save({'maja': k})


# ------------------------------------------------------------------ Ambla maantee 12: the school. A frame of its own (s along the long wing's street side from
# its south-west corner, t inwards): the four storey wing, the hall block across it with tall windows, the old gym and its links, and the new sports
# hall with its dark stair block and foyer, which the map does not have. Walls in panels of cream, sand, brown and near black.
SO, SD, SN = (15374.88, 2737.68), (0.8020, -0.5973), (-0.5973, -0.8020)
def SL(s, t): return (SO[0] + SD[0] * s + SN[0] * t, SO[1] + SD[1] * s + SN[1] * t)


def kool():
    X, Z = 15388.0, 2698.0; G = 50.35; PL = place.Place('tapa-kool', (X, Z), G); k = Kit(PL.y0, 77)
    CR, SA, BR, DK, WH, FR = 0xf0e4cd, 0xe2d0ab, 0xcf9268, 0x4a454c, 0xf3f1ec, 0xf2f0ea; FELT, PUR = 0x5c5a60, 0x6a68a8
    def front(p, q, top, col, seed, **o): f = PL.front(k, SL(*p), SL(*q), top, col, cut=False, proud=0.02, seed=seed, lit=o.pop('lit', 0.14), part='plaster', **o); f.zones.append((0.0, f.L, f.y0, 50.75, 0xa9a39b, 'concrete')); return f
    def win(f, s, w, y0, y1, n=3, **o): f.win(s, w, y0, y1, **{**dict(panes=(n, 1), frame=FR, fw=0.05, mull=0.05, bar=0.05, depth=0.13, sill=0xdad6cd, curtain=False), **o})
    def rect(s0, s1, t0, t1): return Polygon([SL(s0, t0), SL(s1, t0), SL(s1, t1), SL(s0, t1)])
    def join(*r): return unary_union([q.buffer(0.02, join_style=2) for q in r])
    def bays(f, s, cols, y0, y1):                                 # (panels: a joint of shade between two colours, the wall's own where they are alike)
        for i, c in enumerate(cols):
            if c != f.col: f.zones.insert(0, (s[i], s[i + 1], y0, y1, c, 'plaster'))
        for q in s[1:-1]: f.box('plaster', q - 0.02, q + 0.02, 0, 0.012, y0, y1 - 0.1, dim(f.col, 0.8), 'bt')
    ROWS = ((61.45, 63.1), (57.85, 59.5), (54.25, 55.9), (51.05, 51.8))

    # the long wing: fourteen bays to the street, a dark one in their middle; its yard side with a stair at the far end
    f = front((0, 0), (60.24, 0), 63.95, CR, 1); st = 60.24 / 14; C = [CR, BR, CR, SA, CR, CR, CR, BR, CR, CR, CR, CR, BR, SA]
    bays(f, [i * st for i in range(15)], C, f.y0, 63.95); f.zones += [(6 * st + 0.75, 7 * st - 0.75, a, b, DK, 'plaster') for a, b in ((50.8, 51.05), (51.8, 54.25), (55.9, 57.85), (59.5, 61.45), (63.1, 63.7))]; f.ys += [51.05, 51.8, 63.7]
    for i in range(14):
        for y0, y1 in ROWS: win(f, (i + 0.5) * st, 2.7, y0, y1)
    [f.pipe(s, 51.0, 63.8, 0xcfc9bd, 0.05) for s in (st, 5 * st, 9 * st, 13 * st)]; f.done()
    f = front((48.8, 11.45), (7.66, 11.45), 64.1, CR, 2); st = f.L / 10; bays(f, [i * st for i in range(11)], [CR, CR, BR, CR, BR, CR, CR, CR, BR, CR], f.y0, 64.1)
    for i in range(10):
        for y0, y1 in ROWS[:3]: win(f, (i + 0.5) * st, 2.5, y0, y1)
    f.door(3.5 * st, 1.8, 50.45, 52.7, col=0x8a8784, leaves=2, kind='glass'); f.done()
    f = front((0, 6.3), (0, 0), 63.95, BR, 3)
    for y0, y1 in ROWS[:3]: win(f, 2.0, 1.2, y0, y1, 2)
    f.done(); f = front((60.24, 0), (60.24, 14.58), 64.2, BR, 4); f.done()
    f = front((60.24, 14.58), (48.8, 14.58), 63.8, WH, 5); [win(f, 5.5, 2.4, y0, y1) for y0, y1 in ROWS[:3]]; f.done(); f = front((48.8, 14.58), (48.8, 11.45), 63.8, WH, 6); f.done()
    flat(k, PL, join(rect(0, 60.24, 0, 11.45), rect(48.8, 60.24, 11.45, 14.58)), 64.2, FELT, 0x8f8a88, lip=0.2, vents=[(*SL(s, t), 0.9, 0.9, 0.9, 0) for s, t in ((12.0, 6.2), (31.0, 6.0))])
    for p, q in (((47.4, 7.1), (56.4, 7.1)), ((56.4, 7.1), (56.4, 11.4)), ((56.4, 11.4), (47.4, 11.4)), ((47.4, 11.4), (47.4, 7.1))): f = PL.front(k, SL(*p), SL(*q), 67.4, 0xb9bdc4, cut=False, proud=0.0, seed=7, part='metal'); f.y0 = 63.6; f.yg = lambda s: 60.0; f.done()
    flat(k, PL, rect(47.4, 56.4, 7.1, 11.4), 67.45, FELT, 0x9a9896, lip=0.15); u, v = PL.uv(SL(46.6, 9.0)); k.lathe('metal', u, v, [(0.55, 64.0), (0.55, 65.9), (0.75, 65.95), (0.75, 66.4), (0.1, 66.6)], 0xd2d4d6, 12)

    # the hall block: tall windows of the assembly hall over two storeys, a dark stair bay, sand and brown panels, its roof in two heights
    T1, T0 = 67.55, 65.95; f = front((-10.1, 43.36), (-10.1, 6.33), T1, SA, 10); L = f.L; sb = [0, 4.95, 9.55, 14.15, 18.75, 23.95, 27.2, 32.4, 33.7, L]
    bays(f, sb, [BR, SA, SA, SA, SA, DK, SA, BR, SA], f.y0, T1)
    for i, s in enumerate((2.6, 7.2, 11.8, 16.4, 21.0, 25.6, 29.9)):
        w = 2.3 if i != 5 else 1.9; win(f, s, 1.2, 66.2, 66.65, 2, sill=None)
        if i: win(f, s, 1.7, 60.9, 64.9, 2, trans=0.24)
        else: win(f, s, 2.0, 63.95, 65.0, 3); win(f, s, 2.0, 60.9, 63.3, 3, trans=0.24)
        win(f, s, w, 57.2, 59.2, 3, trans=0.24); win(f, s, w, 53.3, 55.3, 3, trans=0.24)
        win(f, s, w * 0.8, 50.75, 51.6, 3)
    for y in np.arange(52.1, 66.0, 1.9): win(f, 33.05, 0.7, y, y + 1.0, 1); win(f, 35.4, 1.5, y, y + 1.0, 2)
    f.done()
    f = front((7.66, 43.4), (-10.1, 43.36), [(0, T0), (6.9, 66.3), (6.9, 67.3), (17.8, T1)], BR, 11); f.zones += [(12.9, 16.0, 50.75, T1, SA, 'plaster')]
    for y in np.arange(51.4, 65.5, 1.9): win(f, 9.2, 0.7, y, y + 1.05, 1)
    f.done()
    f = front((-10.1, 6.33), (7.66, 6.33), [(0, T1), (10.9, T1), (10.9, 66.3), (17.76, T0)], 0xe9c19c, 12); win(f, 4.2, 2.9, 56.0, 64.4, 3, trans=0.5, tone=0x3a3f4a, frame=0x4a4a50)
    for y0, y1 in ROWS[:3]: win(f, 8.6, 1.5, y0, y1, 2)
    f.done()
    f = front((7.66, 6.33), (7.66, 43.4), T0, CR, 13); st = f.L / 9; bays(f, [i * st for i in range(10)], [CR, CR, BR, CR, CR, CR, BR, CR, BR], f.y0, T0)
    for i in range(1, 9):
        for y0, y1 in ((63.2, 64.9), (59.6, 61.3), (56.0, 57.7), (52.5, 54.2)):
            if i == 8: win(f, (i + 0.5) * st, 1.4, y0 + 0.3, y1, 2)
            else: win(f, (i + 0.5) * st, 1.9, y0, y1, 2)
    f.done(); f = PL.front(k, SL(0.8, 6.33), SL(0.8, 43.38), T1, 0xcfc4ae, cut=False, proud=0.0, seed=14); f.y0 = 65.8; f.yg = lambda s: 60.0; f.done()
    flat(k, PL, rect(-10.1, 0.8, 6.33, 43.38), T1 + 0.12, FELT, 0x8f8a88, lip=0.18, vents=[(*SL(-4.5, t), 0.8, 0.6, 1.0, 0.64) for t in (36.0, 40.2)]); flat(k, PL, rect(0.8, 7.66, 6.33, 43.38), 66.1, FELT, 0x8f8a88, lip=0.16, vents=[(*SL(2.0, t), 0.9, 0.7, 1.1, 0.64) for t in (25.0, 31.0, 37.0)])
    for t in (20.0, 23.5): u, v = PL.uv(SL(5.2, t)); k.lathe('metal', u, v, [(0.42, 65.9), (0.42, 67.1), (0.6, 67.15), (0.6, 67.5), (0.1, 67.7)], 0xd2d4d6, 12)
    u, v = PL.uv(SL(-6.0, 39.0)); k.tube('metal', [(u, v, 67.4), (u, v, 72.2)], 0.035, 0xb9bcbe, 5)
    # the low entrance at its south corner, the links to the gym
    f = front((-10.1, -6.19), (0, -6.18), 55.75, 0xf1e2cc, 15); win(f, 2.6, 2.4, 51.9, 52.6, 3); f.door(7.2, 1.9, 51.0, 53.3, col=0x6f6a68, leaves=2, kind='glass'); f.box('concrete', 5.4, 9.2, 0, 2.6, 49.9, 51.0, 0xb9b3a8, ''); [f.box('concrete', 5.4, 9.2, 2.6 + 0.32 * i, 2.92 + 0.32 * i, 49.9, 50.85 - 0.15 * i, 0xb3ada2, '') for i in range(4)]; f.done()
    f = front((-10.1, 6.33), (-10.1, -6.19), 55.75, 0xe2d0ab, 16); win(f, 3.5, 2.6, 52.6, 53.9); f.box('metal', 7.6, 10.6, 0.02, 0.06, 53.1, 54.6, 0x8f8a88, ''); f.done(); f = front((0, -6.18), (0, 0), 55.75, SA, 17); f.done()
    flat(k, PL, rect(-10.1, 0, -6.19, 6.33), 55.85, FELT, 0x77747a, lip=0.22)
    f = front((13.5, 49.8), (-0.28, 49.8), 54.0, 0xe3dccf, 18); f.door(1.6, 1.1, 50.5, 52.6, col=0x8d5b4c, leaves=1); win(f, 5.6, 1.5, 51.5, 52.6, 2); win(f, 9.6, 1.5, 51.5, 52.6, 2); f.done()
    f = front((-0.28, 49.8), (-0.28, 43.36), 54.0, 0xe3dccf, 19); win(f, 3.2, 1.5, 51.5, 52.6, 2); f.done(); flat(k, PL, rect(-0.28, 13.5, 43.36, 49.8), 54.08, FELT, 0x6d6a70, lip=0.2)
    for p, q in (((13.5, 47.0), (7.7, 47.0)), ((7.7, 47.0), (7.7, 42.3)), ((7.7, 42.3), (13.5, 42.3))): f = front(p, q, 56.0, 0xe6ddcb, 20); f.done()
    flat(k, PL, rect(7.7, 13.5, 42.3, 47.0), 56.05, FELT, 0xd8d2c6, lip=0.35)
    # the old gym: brick columns of brown and sand to the road, high windows to the yard over its low side
    f = front((39.6, 56.88), (13.52, 56.88), 59.05, SA, 21); st = f.L / 7; bays(f, [i * st for i in range(8)], [SA, BR, SA, SA, SA, BR, SA], f.y0, 59.05)
    for i in range(7):
        if i not in (3,): win(f, (i + 0.5) * st, 1.9, 54.3, 56.9, 3, trans=0.5)
    f.done(); f = front((13.5, 56.86), (13.5, 42.3), 59.05, SA, 22)
    for i in range(12): a = math.pi * i / 6; f.box('metal', 5.0 + 1.35 * math.cos(a) - 0.12, 5.0 + 1.35 * math.cos(a) + 0.12, 0, 0.04, 56.2 + 1.35 * math.sin(a) - 0.12, 56.2 + 1.35 * math.sin(a) + 0.12, 0x5a4f4a, '')      # (the clock's twelve marks)
    f.done(); f = front((39.6, 36.0), (39.6, 56.88), [(0, 53.4), (6.2, 54.0), (6.2, 59.05), (20.88, 59.05)], SA, 23); f.done()
    f = front((13.5, 42.3), (39.6, 42.3), 59.05, CR, 24); st = f.L / 9; f.zones += [(st, 2 * st, f.y0, 59.05, 0xe6b48c, 'plaster'), (7 * st, 8 * st, f.y0, 59.05, 0xe6b48c, 'plaster')]
    for i in range(9):
        if i != 4: win(f, (i + 0.5) * st, 2.1, 55.0, 57.0)
    f.box('plaster', 4.3 * st, 4.7 * st, 0, 0.4, 54.0, 59.6, CR, 'b'); f.done()
    flat(k, PL, rect(13.5, 39.6, 42.3, 56.88), 59.15, FELT, 0x8f8a88, lip=0.18, vents=[(*SL(s, t), 1.0, 0.9, 0.7, 0.64) for s, t in ((18.0, 52.5), (35.0, 53.0), (18.0, 47.0), (35.0, 47.5))])
    f = front((9.35, 36.0), (39.6, 36.0), 53.4, WH, 25); [win(f, s, 1.6, 51.7, 52.5, 3) for s in (2.6, 11.5, 20.5, 24.0)]; win(f, 7.0, 1.6, 51.5, 52.6, 3); f.door(15.4, 1.0, 50.45, 52.55, col=0x7d3a3a, leaves=1); f.zones.append((5.6, 8.4, 50.75, 53.4, 0xe6b48c, 'plaster')); f.door(28.0, 2.2, 50.45, 52.9, col=0x7d3a3a, leaves=2, kind='panel'); f.done()
    f = front((9.35, 42.3), (9.35, 36.0), [(0, 54.0), (6.3, 53.4)], WH, 26); f.done()
    q = [PL.uv(SL(*p)) for p in ((9.2, 35.8), (39.7, 35.8), (39.7, 42.3), (9.2, 42.3))]; k.face('concrete', [(*q[0], 53.42), (*q[1], 53.42), (*q[2], 54.02), (*q[3], 54.02)], FELT, (0, 0, 1)); k.face('metal', [(*q[0], 53.27), (*q[1], 53.27), (*q[1], 53.42), (*q[0], 53.42)], 0x8f8a88, (-SN[0], -SN[1], 0))
    PL.house(4967, 15382.0, 2708.5, CR, hide=True); PL.houses[-1]['reach'] = 62

    # the sports hall: white boxes, bands of dark windows in threes, a glass foot behind blue columns, a bowed roof with skylights
    E = 64.3; SW_, SE_, TS, TN = 48.3, 73.6, 23.9, 66.4; bow = lambda s: E + 1.05 * (1 - ((s - (SW_ + SE_) / 2) / ((SE_ - SW_) / 2)) ** 2); cut_ = [(SE_ - SW_) * i / 8 for i in range(9)]
    f = front((SE_, TS), (SE_, TN), E, WH, 30, lit=0.0); w3 = lambda s, y0, y1, w=1.55, n=3, g=0.16: [win(f, s + w / 2 + (w + g) * i, w, y0, y1, 1, tone=0x3d4350, frame=0x55565e, sill=None) for i in range(n)]
    [w3(6.4 + 5.8 * i, 59.2, 61.2) for i in range(5)]; [w3(6.4 + 5.8 * i, 55.0, 56.9) for i in range(3)]
    f.cut(24.0, 35.4, 50.3, 53.3, None, 0, 1.6)
    for i in range(18): f.quad('glass', [(6.35 + 1.966 * i, -1.6, 50.7), (8.24 + 1.966 * i, -1.6, 50.7), (8.24 + 1.966 * i, -1.6, 53.3), (6.35 + 1.966 * i, -1.6, 53.3)], 0x3c424e, (*f.n, 0))
    f.quad('metal', [(6.3, -1.62, 50.2), (41.7, -1.62, 50.2), (41.7, -1.62, 53.3), (6.3, -1.62, 53.3)], 0x55565e, (*f.n, 0)); f.quad('concrete', [(6.3, 0, 50.42), (41.7, 0, 50.42), (41.7, -1.6, 50.42), (6.3, -1.6, 50.42)], 0xb9b5ad, (0, 0, 1))
    for i in range(7): u, v, _ = f.P(6.6 + 5.8 * i, -0.25, 0); k.tube('metal', [(u, v, 50.2), (u, v, 53.35)], 0.16, PUR, 9)
    f.done()
    f = front((SE_, TN), (SW_, TN), [(c, bow(SE_ - c)) for c in cut_], WH, 31, lit=0.0); [win(f, s, 1.1, y, y + 1.3, 1, tone=0x3d4350, frame=0x55565e, sill=None) for s, y in ((3.0, 53.4), (8.6, 53.4), (14.4, 53.4), (8.6, 58.5))]; f.door(22.6, 2.2, 50.5, 53.0, col=0x4a4a52, leaves=2, kind='panel'); f.done()
    f = front((SW_, TS), (SE_, TS), [(c, bow(SW_ + c)) for c in cut_], WH, 32); f.done(); f = PL.front(k, SL(SW_, TN), SL(SW_, TS), E, WH, cut=False, proud=0.0, seed=33); f.y0 = 61.5; f.yg = lambda s: 55.0; f.done()
    for i in range(8):
        a, b = SW_ + cut_[i], SW_ + cut_[i + 1]; q = [(*PL.uv(SL(s, t)), bow(s) + 0.02) for s, t in ((a, TS - 0.1), (b, TS - 0.1), (b, TN + 0.1), (a, TN + 0.1))]; k.face('concrete', q, 0x8d8b8e, (0, 0, 1), lit=True)
        for t, o in ((TS - 0.1, -1), (TN + 0.1, 1)): q = [(*PL.uv(SL(s, t)), bow(s) + d) for s, d in ((a, 0.06), (b, 0.06), (b, -0.16), (a, -0.16))]; k.face('metal', q, 0x4f4d53, (SN[0] * o, SN[1] * o, 0))
    for s, o in ((SW_ - 0.08, -1), (SE_ + 0.08, 1)): p, q = PL.uv(SL(s, TS)), PL.uv(SL(s, TN)); k.face('metal', [(*p, E - 0.2), (*q, E - 0.2), (*q, E + 0.16), (*p, E + 0.16)], 0x4f4d53, (SD[0] * o, SD[1] * o, 0))
    for s, t in ((60.9, 33.0), (59.2, 39.0), (62.6, 39.0), (59.2, 45.0), (62.6, 45.0), (59.2, 51.0), (62.6, 51.0), (60.9, 57.0)):          # (the skylights: a white curb, a milky dome)
        e = Kit(PL.y0, 3); y = bow(s); e.box('metal', -1.1, 1.1, -0.75, 0.75, y - 0.1, y + 0.45, 0xe4e4e2, 'bt')
        for i in range(6): a, b = (math.pi * j / 6 for j in (i, i + 1)); e.face('milk', [(-1.1, -0.75 * math.cos(a), y + 0.45 + 0.42 * math.sin(a)), (1.1, -0.75 * math.cos(a), y + 0.45 + 0.42 * math.sin(a)), (1.1, -0.75 * math.cos(b), y + 0.45 + 0.42 * math.sin(b)), (-1.1, -0.75 * math.cos(b), y + 0.45 + 0.42 * math.sin(b))], 0xf1f4f4, (0, -math.cos((a + b) / 2), math.sin((a + b) / 2)))
        [e.face('milk', [(g_ * 1.1, 0.75 * math.cos(math.pi * j / 6), y + 0.45 + 0.42 * math.sin(math.pi * j / 6)) for j in q], 0xe6eaea, (g_, 0, 0)) for g_ in (-1, 1) for q in ((0, 1, 5, 6), (1, 2, 4, 5), (2, 3, 4))]
        lay(k, e, PL.uv(SL(s, t)), SN)
    # its lower strip to the yard, round its south end; the dark stair block; the foyer
    A0, A1 = 20.0, 62.3; f = front((43.8, A1), (43.8, A0), 62.0, WH, 34, lit=0.0); [w3(10.2 + 5.95 * i, 57.4, 59.2) for i in range(4)]; [win(f, 16.6 + 3.05 * i, 2.5, 54.7, 55.5, 2, tone=0x3d4350, frame=0x55565e, sill=None) for i in range(6)]
    f.zones.append((39.4, 41.6, 50.75, 62.0, DK, 'plaster')); f.door(5.0, 2.0, 50.4, 52.7, col=0x4a4a52, leaves=2, kind='panel'); f.done()
    f = front((SW_, A1), (43.8, A1), 62.0, WH, 35); f.done(); f = front((43.8, A0), (58.7, A0), 62.0, WH, 36); win(f, 12.6, 1.6, 57.3, 58.3, 2, tone=0x3d4350, frame=0x55565e, sill=None); f.done()
    flat(k, PL, join(rect(43.8, SW_, A0, A1), rect(SW_, 58.7, A0, TS)), 62.1, 0x6b696e, 0x55535a, lip=0.35)
    BK = 0x44424a; f = front((58.7, 12.7), (71.5, 12.7), 64.3, BK, 37, lit=0.0); f.box('metal', 9.0, 11.6, 0.0, 0.05, 60.3, 62.2, 0xb9bcc2, '')
    for s in (5.6, 6.1): f.box('metal', s - 0.02, s + 0.02, 0.1, 0.14, 60.0, 64.6, 0xc4c5c6, '')
    [f.box('metal', 5.6, 6.1, 0.1, 0.13, y, y + 0.03, 0xc4c5c6, '') for y in np.arange(60.3, 64.6, 0.32)]; f.done(); f = front((58.7, TS), (58.7, 12.7), 64.3, BK, 38); f.done()
    f = front((71.5, 12.7), (71.5, TS), 64.3, BK, 39, lit=0.3); [win(f, 1.2 + 1.75 * i, 1.5, y, y + 1.7, 1, tone=0x353b47, frame=0x33333a, sill=None) for i in range(6) for y in (55.4, 60.2)]; f.zones.append((0, f.L, f.y0, 54.6, WH, 'plaster')); f.done()
    flat(k, PL, rect(58.7, 71.5, 12.7, TS), 64.4, 0x77757a, 0x4a484f, lip=0.45)
    for s in (62.6, 67.0): u, v = PL.uv(SL(s, 19.0)); k.lathe('metal', u, v, [(0.6, 63.8), (0.6, 65.5), (0.8, 65.55), (0.8, 66.0), (0.62, 66.2), (0.1, 66.25)], 0xe2e4e5, 14)
    f = front((64.0, -2.5), (71.5, -2.5), 60.1, WH, 40); e = Kit(PL.y0, 5); text(e, 'TAPA GÜMNAASIUM', 0, 0, 0, 0.34, 0x5c5a68, part='metal'); lay(k, e, f.P(3.75, 0.03, 0)[:2], f.d, 52.0); f.done()
    f = front((64.0, 0.4), (64.0, -2.5), 60.1, WH, 41); f.done()
    f = front((60.24, 0.4), (64.0, 0.4), 60.1, BK, 42, lit=0.5)                                      # (the way in: three storeys of glass set back beside the white box, a blue column)
    for j, (y0, y1) in enumerate(((53.4, 56.2), (56.5, 59.4))): [win(f, 0.75 + 1.13 * i, 1.0, y0, y1, 1, tone=0x353b47, frame=0x33333a, sill=None) for i in range(3)]
    f.door(1.9, 2.4, 50.55, 53.0, col=0x5a5a62, leaves=2, kind='glass', light=0.8); f.done(); u, v, _ = f.P(0.35, 2.3, 0); k.tube('metal', [(u, v, 50.0), (u, v, 60.0)], 0.2, PUR, 10)
    q = [PL.uv(SL(*p)) for p in ((60.24, -2.4), (64.0, -2.4), (64.0, 0.5), (60.24, 0.5))]; k.face('plaster', [(*p, 59.55) for p in q], 0xd8d5cf, (0, 0, -1)); k.face('plaster', [(*q[0], 59.55), (*q[1], 59.55), (*q[1], 60.1), (*q[0], 60.1)], BK, (-SN[0], -SN[1], 0)); k.face('plaster', [(*q[0], 59.55), (*q[3], 59.55), (*q[3], 60.1), (*q[0], 60.1)], BK, (-SD[0], -SD[1], 0))
    a = [(*PL.uv(SL(s, t)), 50.52) for s, t in ((60.3, -4.2), (71.5, -4.2), (71.5, 0.4), (60.3, 0.4))]; k.face('concrete', a, 0xb5b0a6, (0, 0, 1)); [k.face('concrete', [a[i], a[j], (*a[j][:2], 49.7), (*a[i][:2], 49.7)], 0xa8a298, o) for i, j, o in ((0, 1, (-SN[0], -SN[1], 0)), (1, 2, (*SD, 0)), (3, 0, (-SD[0], -SD[1], 0)))]
    f = front((71.5, -2.5), (71.5, 12.7), 60.1, BK, 43, lit=0.4); f.zones += [(0.0, 0.7, f.y0, 60.1, BK, 'plaster'), (0.7, 2.2, f.y0, 60.1, 0xd99a66, 'wood'), (3.4, f.L, f.y0, 54.4, WH, 'plaster')]
    [win(f, 3.5 + 1.75 * i, 1.55, y, y + 1.8, 1, tone=0x353b47, frame=0x33333a, sill=None) for i in range(7) for y in (55.2, 57.8)]; win(f, 8.6, 7.0, 51.6, 53.2, 5, tone=0x3d4350, frame=0x55565e, sill=None); f.box('wood', 0.7, 2.2, 0, 0.35, f.y0, 60.1, 0xd99a66, 'b'); f.done()
    flat(k, PL, join(rect(60.24, 71.5, 0.0, 12.7), rect(60.24, 71.5, -2.5, 0.0)), 60.2, 0x77757a, 0x4a484f, lip=0.4, vents=[(*SL(66.0, 6.0), 1.0, 1.0, 0.8, 0.64)])
    def solid(s0, s1, t0, t1, top): c = SL((s0 + s1) / 2, (t0 + t1) / 2); PL.block(c[0], c[1], math.atan2(SD[1], SD[0]), s1 - s0, t1 - t0, 49.6, top)
    solid(SW_, SE_, TS, TN, 64.8); solid(43.8, SW_, A0, A1, 61.8); solid(SW_, 58.7, A0, TS, 61.8); solid(58.7, 71.5, 12.7, TS, 64.0); solid(60.24, 71.5, -2.5, 12.7, 59.8)
    k.shade(1.3, 24, 0.75); PL.save({'maja': k})


# the school's sports field: a lawn of plastic grass with its lines, the red track round it, the ball court in its end, goals, four masts of
# lamps, the tall fence of welded mesh along the road, the shed, and the ice rink's boards behind. A frame of its own: a along the field (towards
# the school), b across it (away from the road), its nought in the middle circle.
def staadion():
    import shapely
    X, Z = 15274.5, 2761.5; EA, EB = (0.8080, -0.5892), (0.5892, 0.8080); W = lambda a, b: (X + EA[0] * a + EB[0] * b, Z + EA[1] * a + EB[1] * b)
    PL = place.Place('tapa-staadion', (X, Z), 50.3); k, n = Kit(PL.y0, 78), Kit(PL.y0, 79); U = lambda a, b: PL.uv(W(a, b)); g = lambda a, b: M.ground(*W(a, b)); WH = 0xf4f2ec
    RED, CT = 0xb0685a, 0x9a5c56
    def drape(part, poly, col, lift, cell=4.0):                      # (a flat thing over the ground: cut in the map's own squares, so that it lies as they do)
        P = Polygon([W(*p) for p in poly.exterior.coords], [[W(*p) for p in r.coords] for r in poly.interiors]) if hasattr(poly, 'exterior') else poly
        x0, z0, x1, z1 = P.bounds; i0, j0 = math.floor(x0 / cell), math.floor(z0 / cell)
        for i in range(i0, math.ceil(x1 / cell)):
            for j in range(j0, math.ceil(z1 / cell)):
                Q = P.intersection(shapely.box(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell))
                for q in getattr(Q, 'geoms', [Q]):
                    if q.geom_type != 'Polygon' or q.area < 0.003: continue
                    c = list(q.exterior.coords)[:-1]; T = [c] if len(c) <= 4 and q.convex_hull.area - q.area < 1e-4 else [list(t.exterior.coords)[:-1] for t in shapely.constrained_delaunay_triangles(q).geoms]
                    for t in T: k.face(part, [(*PL.uv(p), M.ground(*p) + lift) for p in t], col, (0, 0, 1), lit=True)
    def arc(ca, cb, r, a0, a1, m=24, rb=None): return [(ca + r * math.cos(a0 + (a1 - a0) * i / m), cb + (rb or r) * math.sin(a0 + (a1 - a0) * i / m)) for i in range(m + 1)]
    H = math.pi / 2
    inner = Polygon([(33.0, -22.0), *arc(33.0, 0.6, 22.6, -H, H), (-28.0, 23.2), *arc(-28.0, 0.6, 21.8, H, 3 * H, rb=22.6), (33.0, -22.0)]).buffer(0)
    outer = unary_union([Polygon([(33.0, -28.0), *arc(33.0, 0.6, 27.6, -H, H), (-28.0, 28.4), *arc(-28.0, 0.6, 26.8, H, 3 * H, rb=28.2)]).buffer(0), shapely.box(-45.0, -28.0, 50.5, -22.0), shapely.box(-55.0, 23.2, 66.5, 28.4)])
    end = inner.intersection(shapely.box(35.3, -40, 80, 40)); court = shapely.box(37.0, -11.5, 50.3, 13.2)
    parts.hold(0.6)
    for part, q, c, l in (('concrete', outer.difference(inner), RED, 0.05), ('concrete', end.difference(court), RED, 0.05), ('concrete', court, CT, 0.05), ('plaster', inner.difference(shapely.box(35.3, -40, 80, 40)), 0x86a868, 0.05), ('concrete', unary_union([shapely.box(51.0, -29.0, 60.5, -22.5)]), 0xe8d6ae, 0.05)):
        for p in getattr(q, 'geoms', [q]): drape(part, p, c, l)
    parts.hold(1.0)
    def line(P, col=WH, w=0.09):
        for (a0, b0), (a1, b1) in zip(P, P[1:]):
            l = math.hypot(a1 - a0, b1 - b0); m = max(1, round(l / 4)); u = ((a1 - a0) / l, (b1 - b0) / l); o = (-u[1] * w / 2, u[0] * w / 2); e = w / 2 if l > 1.5 else 0.0
            for i in range(m):
                s0, s1 = l * i / m - (e if i == 0 else 0), l * (i + 1) / m + (e if i == m - 1 else 0); q = [(a0 + u[0] * s + o[0] * t, b0 + u[1] * s + o[1] * t) for s, t in ((s0, -1), (s1, -1), (s1, 1), (s0, 1))]
                k.face('line', [(*U(*p), g(*p) + 0.075) for p in q], col, (0, 0, 1), lit=True)
    R = lambda a0, a1, b0, b1, **o: line([(a0, b0), (a1, b0), (a1, b1), (a0, b1), (a0, b0)], **o); YL = 0xf1c964
    R(-32.3, 32.0, -21.6, 21.8); line([(0, -21.6), (0, 21.8)]); line(arc(0, 0.2, 6.0, 0, 4 * H, 32))
    for d in (-1, 1): e = 32.0 if d > 0 else -32.3; line([(e, -14.6), (e - d * 14.1, -14.6), (e - d * 14.1, 15.3), (e, 15.3)]); line([(e, -6.8), (e - d * 4.5, -6.8), (e - d * 4.5, 7.4), (e, 7.4)]); line(arc(e - d * 9.6, 0.3, 6.0, H * (1 if d > 0 else -1) - (-0.72 if d > 0 else 0.72), H * (3 if d > 0 else 1) - (0.72 if d > 0 else -0.72), 8))
    for a in (-16.0, 16.0): R(a - 14.5, a + 14.5, -20.6, 20.8, col=YL); line([(a - 14.5, 0), (a + 14.5, 0)], col=YL)                                                # (two small fields across the big one, yellow)
    for i in range(1, 5):                                              # (the lanes)
        r = 22.6 + 1.13 * (i - 1) + 0.06; line([(-28.0, 0.6 - r), (33.0, 0.6 - r), *arc(33.0, 0.6, r, -H, H)[1:], (-28.0, 0.6 + r), *arc(-28.0, 0.6, r - 0.8, H, 3 * H, rb=r)[1:]], w=0.07)
    line([(33.0, -28.0), (33.0, -22.1)]); line([(-28.0, 23.2), (-28.0, 28.4)])
    R(37.6, 49.7, -11.0, 12.7); line([(37.6, 0.9), (49.7, 0.9)]); line(arc(43.65, 0.9, 1.8, 0, 4 * H, 16))
    for b, d in ((12.7, -1), (-11.0, 1)): line([(41.2, b), (41.2, b + d * 5.8), (46.1, b + d * 5.8), (46.1, b)]); line([(43.65 + 5.6 * math.cos(t), b + d * (1.2 + 5.6 * math.sin(t))) for t in np.linspace(0, math.pi, 13)])
    # goals with nets, baskets, masts, the players' benches
    def tube(P, r=0.05, c=WH, m=6): k.tube('metal', [(*U(a, b), y) for a, b, y in P], r, c, m)
    def goal(a, b, d, w, h, deep, across=True):
        A = (lambda s, o: (a + d * o, b + s)) if across else (lambda s, o: (a + s, b + d * o)); y = g(a, b) + 0.05; h0, w2 = y + h, w / 2; P = lambda s, o, q: (*A(s, o), q)
        tube([P(-w2, 0, y), P(-w2, 0, h0), P(w2, 0, h0), P(w2, 0, y)], 0.055)
        for s in (-w2, w2): tube([P(s, 0, h0), P(s, deep * 0.45, h0), P(s, deep, y + 0.05), P(s, 0, y + 0.03)], 0.025)
        tube([P(-w2, deep, y + 0.05), P(w2, deep, y + 0.05)], 0.025); tube([P(-w2, deep * 0.45, h0), P(w2, deep * 0.45, h0)], 0.02)
        l = math.hypot(deep * 0.55, h); D = lambda s, o, q: (*U(*A(s, o)), q)
        for q, uv in (([D(-w2, deep * 0.45, h0), D(w2, deep * 0.45, h0), D(w2, deep, y + 0.05), D(-w2, deep, y + 0.05)], [(-w2, 0), (w2, 0), (w2, l), (-w2, l)]), ([D(-w2, 0, h0), D(w2, 0, h0), D(w2, deep * 0.45, h0), D(-w2, deep * 0.45, h0)], [(-w2, 0), (w2, 0), (w2, deep * 0.45), (-w2, deep * 0.45)]),
                      *(([D(s, 0, y), D(s, 0, h0), D(s, deep * 0.45, h0), D(s, deep, y + 0.05)], [(0, 0), (0, h), (deep * 0.45, h), (deep, 0)]) for s in (-w2, w2))): n.face('twine', q, 0xf3f1ea, (0, 0, 1), lit=True, uv=uv)
    goal(32.3, 0.7, 1, 5.0, 2.0, 1.6); goal(-32.6, 0.0, -1, 5.0, 2.0, 1.6); goal(13.6, -23.0, -1, 3.0, 2.0, 1.1, False); goal(3.6, -23.0, -1, 3.0, 2.0, 1.1, False); goal(-39.7, -17.6, -1, 3.0, 2.0, 1.1); goal(-0.4, 24.6, 1, 3.0, 2.0, 1.1, False)
    for b, d in ((13.9, -1), (-12.3, 1)):
        a, y = 43.65, g(43.65, b); k.box('metal', *(lambda p: (p[0] - 0.09, p[0] + 0.09, p[1] - 0.09, p[1] + 0.09))(U(a, b)), y - 0.2, y + 3.0, 0x8b8f94, ''); tube([(a, b, y + 2.9), (a, b + d * 1.0, y + 3.45)], 0.06, 0x8b8f94)
        for q in (0.0, 0.05): k.face('plaster', [(*U(a + s, b + d * (1.05 + q)), y + 2.9 + t) for s, t in ((-0.9, 0), (0.9, 0), (0.9, 1.05), (-0.9, 1.05))], WH if q else 0xd8d6d0, (EB[0] * d * (1 if q else -1), EB[1] * d * (1 if q else -1), 0))
        for s0, s1, t0, t1 in ((-0.3, 0.3, 0.15, 0.2), (-0.3, 0.3, 0.55, 0.6), (-0.3, -0.25, 0.15, 0.6), (0.25, 0.3, 0.15, 0.6)): k.face('plaster', [(*U(a + s, b + d * 1.115), y + 2.9 + t) for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))], 0xd86d5c, (EB[0] * d, EB[1] * d, 0))
        tube([(a + 0.225 * math.cos(t), b + d * (1.42 + 0.225 * math.sin(t)), y + 3.05) for t in np.linspace(0, 4 * H, 11)], 0.012, 0xe2795f, 5)
        for t in np.linspace(0, 4 * H, 9)[:-1]: tube([(a + 0.225 * math.cos(t), b + d * (1.42 + 0.225 * math.sin(t)), y + 3.05), (a + 0.12 * math.cos(t + 0.4), b + d * (1.42 + 0.12 * math.sin(t + 0.4)), y + 2.62)], 0.006, WH, 3)
    for a, b, d in ((-23.3, -28.75, 1), (24.9, -28.75, 1), (-23.3, 29.1, -1), (25.6, 29.1, -1)):
        y = g(a, b); u, v = U(a, b); k.lathe('concrete', u, v, [(0.42, y - 0.3), (0.42, y + 0.25), (0.1, y + 0.26)], 0xb7b2a9, 10); k.lathe('metal', u, v, [(0.2, y + 0.2), (0.17, y + 6.0), (0.09, y + 15.6)], 0xbfc3c6, 10); tube([(a - 1.5, b, y + 15.3), (a + 1.5, b, y + 15.3)], 0.05, 0xb2b6b9)
        for s in (-1.35, 0.0, 1.35):                                     # (a round lamp tipped to the field)
            c = (*U(a + s, b + d * 0.25), y + 15.25); o = np.array((EB[0] * d * 0.75, EB[1] * d * 0.75, -0.66)); t1 = np.array((EA[0], EA[1], 0.0)); t2 = np.cross(o, t1); ring_ = [np.array(c) + o * 0.3 + (t1 * math.cos(q) + t2 * math.sin(q)) * 0.3 for q in np.linspace(0, 4 * H, 11)[:-1]]
            back = np.array(c) - o * 0.12
            for i in range(10): k.face('metal', [tuple(back), tuple(ring_[i]), tuple(ring_[(i + 1) % 10])], 0x6d7074, tuple((ring_[i] + ring_[(i + 1) % 10]) / 2 - np.array(c)))
            for i in range(1, 9): k.face('milk', [tuple(ring_[0]), tuple(ring_[i]), tuple(ring_[i + 1])], 0xf6f4ea, tuple(o), lit=True)
    # the fence along the road: posts every 2.5 m, their tops bent in, panels of mesh
    FB = -29.35; A = list(np.arange(-50.0, 62.6, 2.5)); FG = 0x7f858a
    path = [(a, FB) for a in A] + [(-50.0, FB + 2.5 * i) for i in range(1, 4)]
    def post(a, b, h=3.75, o=(0, 0.3)): y = g(a, b); tube([(a, b, y - 0.3), (a, b, y + h - 0.35), (a + o[0], b + o[1], y + h)], 0.035, FG, 4)
    for p in path: post(*p, o=(0, 0.3) if p[1] == FB else (0.3, 0))
    segs = [((a, FB), (b, FB)) for a, b in zip(A, A[1:])] + [((-50.0, FB + 2.5 * i), (-50.0, FB + 2.5 * (i + 1))) for i in range(3)]
    for p, q in segs:
        o = (0, 0.3) if p[1] == q[1] else (0.3, 0); y0, y1 = g(*p) + 0.06, g(*q) + 0.06; l = math.dist(p, q)
        n.face('mesh', [(*U(*p), y0), (*U(*q), y1), (*U(*q), y1 + 3.35), (*U(*p), y0 + 3.35)], FG, (0, -1, 0), lit=True, uv=[(0, 0), (l, 0), (l, 3.35), (0, 3.35)])
        n.face('mesh', [(*U(*p), y0 + 3.35), (*U(*q), y1 + 3.35), (*U(q[0] + o[0], q[1] + o[1]), y1 + 3.7), (*U(p[0] + o[0], p[1] + o[1]), y0 + 3.7)], FG, (0, -1, 0), lit=True, uv=[(0, 0), (l, 0), (l, 0.46), (0, 0.46)])
    ang = math.atan2(EA[1], EA[0])
    for i in range(0, len(A) - 5, 5):                                  # (what a car stops at: thin boxes along it)
        a0, a1 = A[i], A[i + 5]; c = W((a0 + a1) / 2, FB); PL.block(*c, ang, a1 - a0, 0.16, g((a0 + a1) / 2, FB) - 0.6, g((a0 + a1) / 2, FB) + 3.6)
    # the shed at its end: brown boards, open to the field; two benches, a bin
    c = (15328.6, 2727.3); d = (0.6097, 0.7926); o = (0.7926, -0.6097); S = lambda s, t: (c[0] + d[0] * s + o[0] * t, c[1] + d[1] * s + o[1] * t); y = M.ground(*c); BW = 0x9a6a50
    for p, q, top in ((S(-4, -1.9), S(-4, 1.9), 2.75), (S(4, 1.9), S(4, -1.9), 2.75), (S(4, -1.9), S(-4, -1.9), 2.6), (S(-4, 1.9), S(4, 1.9), 2.6)):
        f = PL.front(k, q, p, y + top, BW, cut=False, proud=0.0, seed=4, part='wood', lit=0.0)
        if f.L > 5: f.cut(2.4, 3.0, y + 0.05, y + 2.2, None, 0, 0.15); f.quad('wood', [(0.9, -0.5, y), (3.9, -0.5, y), (3.9, -0.5, y + 2.3), (0.9, -0.5, y + 2.3)], 0x5f4a44, (*f.n, 0)); f.cut(6.0, 1.6, y + 0.05, y + 2.2, None, 0, 0.15); f.quad('wood', [(5.2, -0.3, y), (6.8, -0.3, y), (6.8, -0.3, y + 2.3), (5.2, -0.3, y + 2.3)], 0x6b5148, (*f.n, 0))
        for s in np.arange(0.18, f.L, 0.18): f.box('wood', s - 0.01, s + 0.01, 0, 0.015, y, y + top, dim(BW, 0.82), 'bt') if not (f.L > 5 and (0.9 < s < 3.9 or 5.2 < s < 6.8)) else None
        f.done()
    q = [(*PL.uv(S(s, t)), y + h) for s, t, h in ((-4.6, -2.7, 2.72), (4.6, -2.7, 2.72), (4.6, 2.5, 2.95), (-4.6, 2.5, 2.95))]; k.face('concrete', q, 0x55535a, (0, 0, 1)); k.face('wood', [(*p[:2], p[2] - 0.16) for p in q], 0x7a5a4a, (0, 0, -1))
    for i in range(4): p, r = q[i], q[(i + 1) % 4]; m = ((p[0] + r[0]) / 2 - PL.uv(c)[0], (p[1] + r[1]) / 2 - PL.uv(c)[1], 0); k.face('metal', [p, r, (*r[:2], r[2] - 0.16), (*p[:2], p[2] - 0.16)], 0x4a474e, m)
    PL.block(*c, math.atan2(d[1], d[0]), 8.0, 3.8, y - 0.5, y + 2.8)
    # the ice rink: boards a man's hip high round tarmac, rounded corners, a red rail on top, a net at each end; a row of steps for those who look on
    RX = (-42.4, -8.2, 30.6, 50.4); r = 6.0; box_ = shapely.box(RX[0] + r, RX[2] + r, RX[1] - r, RX[3] - r).buffer(r, quad_segs=6); drape('concrete', box_, 0xa5a1a0, 0.04)
    P = list(shapely.segmentize(box_.exterior, 2.6).coords); cc = ((RX[0] + RX[1]) / 2, (RX[2] + RX[3]) / 2)
    for p, q in zip(P, P[1:]):
        y0, y1 = g(*p), g(*q); m = ((p[0] + q[0]) / 2 - cc[0], (p[1] + q[1]) / 2 - cc[1]); oo = (EA[0] * m[0] + EB[0] * m[1], EA[1] * m[0] + EB[1] * m[1]); l = math.hypot(*m); t = 0.06; e = lambda p, s: U(p[0] + m[0] / l * s, p[1] + m[1] / l * s)
        for s, z in ((t, 1), (-t, -1)):
            k.face('plaster', [(*e(p, s), y0 - 0.1), (*e(q, s), y1 - 0.1), (*e(q, s), y1 + 0.24), (*e(p, s), y0 + 0.24)], 0xf0d27c, (oo[0] * z, oo[1] * z, 0)); k.face('plaster', [(*e(p, s), y0 + 0.24), (*e(q, s), y1 + 0.24), (*e(q, s), y1 + 1.12), (*e(p, s), y0 + 1.12)], WH, (oo[0] * z, oo[1] * z, 0))
        k.face('plaster', [(*e(p, t), y0 + 1.12), (*e(q, t), y1 + 1.12), (*e(q, -t), y1 + 1.12), (*e(p, -t), y0 + 1.12)], 0xd5776c, (0, 0, 1)); L_ = math.dist(p, q)
        if L_ > 0.8: w = W((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); e0, e1 = W(*p), W(*q); PL.block(*w, math.atan2(e1[1] - e0[1], e1[0] - e0[0]), L_ + 0.1, 0.18, y0 - 0.5, y0 + 1.1)
    for i in range(3):                                                 # (the steps to sit on between the track and the rink's end)
        k_ = [U(a, b) for a, b in ((-6.0, 31.2 + 0.8 * i), (6.0, 31.2 + 0.8 * i), (6.0, 32.0 + 0.8 * i), (-6.0, 32.0 + 0.8 * i))]; y = g(0, 32) + 0.42 * (i + 1); k.face('wood', [(*p, y) for p in k_], 0xc3a88a, (0, 0, 1)); k.face('metal', [(*k_[0], y - 0.42), (*k_[1], y - 0.42), (*k_[1], y), (*k_[0], y)], 0x9aa0a4, (-EB[0], -EB[1], 0)); k.face('metal', [(*k_[3], y - 0.42 * (i + 1)), (*k_[2], y - 0.42 * (i + 1)), (*k_[2], y), (*k_[3], y)], 0x8b9094, (*EB, 0))
        for z, s in ((0, -1), (1, 1)): p, q = (k_[0], k_[3]) if s < 0 else (k_[1], k_[2]); k.face('metal', [(*p, y - 0.42 * (i + 1)), (*q, y - 0.42 * (i + 1)), (*q, y), (*p, y)], 0x8b9094, (EA[0] * s, EA[1] * s, 0))
    PL.block(*W(0, 32.4), ang, 12.0, 2.4, g(0, 32) - 0.5, g(0, 32) + 1.2)
    k.shade(1.0, 20, 0.7); PL.save({'maa': k, 'aed': n})


ALL = ('pollu8', 'oigeusu', 'bussijaam', 'ringtee', 'kool', 'staadion')
if __name__ == '__main__':
    for name in sys.argv[1:] or ALL: globals()[name]()
