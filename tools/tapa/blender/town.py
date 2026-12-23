"""More of Tapa's houses made in Blender after the street pictures Martin sent (23 Dec 2026: "every other house in finer detail that you see
in pics"): the white house on Põllu with its shed and garden, the Orthodox church with its gate, the bus station, the houses at the
roundabout, the school and its sports field. The same tools and rules as houses.py and station.py beside it.

    /path/to/python-with-bpy tools/tapa/blender/town.py [pollu8] ...
"""
import math
import sys

import numpy as np

from houses import PVC, chimney, corners, flat, gable, grey_roof, hips, mid, ribs, sheetroof, stoop  # noqa: F401  (its first lines find Tallinn's tools)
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


ALL = ('pollu8', 'oigeusu')
if __name__ == '__main__':
    for name in sys.argv[1:] or ALL: globals()[name]()
