"""What makes a race weekend at Ahvenisto, made in Blender (Martin, 22 Dec 2026: "list the 10 things that would make the
whole track experience more life-like ... review some initial ahvenisto input pictures to draw some inspiration ... implement
them"; his photos: the paddock full of pop-up tents, vans and trailers, a blue pipe railing on the bank, a food stall, flags
along the fence, red and white plastic blocks; boulders and dead stems in the wood), and what stands round the lap (23 Dec).

    /path/to/python-with-bpy tools/fin/blender/life.py [--samples 48] [--only van,rock1] [--look out.png]

Kinds of things, never a real one: no names, numbers of real cars or sponsors, nothing traced from his photos. No people
(he, 23 Dec 2026: "remove people over all ahvenisto").
Every unit's frame: u to its right, +v its front, y up from the ground. Their contact shade is baked into the corners'
colours, so the game needs no picture for them (src/world/hml/life.js). One file, life.bin: count, then a unit after the
other: its name, how many corners and how many of the list, a corner each Int16 u, y, v (1/200 m), 0; Int8 normal, 0; Uint8
sRGB colour and what it takes in the game, then the triangles' list, Uint16. What a corner takes: 255 its own, 0 the copy's first colour (a tent's roof, a van's paint), 128 its second.
"""
import gzip
import hashlib
import json
import math
import os
import random
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy                                        # noqa: E402
import bmesh                                      # noqa: E402
import build as B                                 # noqa: E402
import tarps                                      # noqa: E402
from mathutils import noise                       # noqa: E402
from build import Kit, lathe, OUT                 # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
arg = lambda k, d: args[args.index(k) + 1] if k in args else d
A, B2 = 0xff00ff, 0x00ff00                        # the copy's first and second colour
STEEL, DARK, RUBBER, GLASS, WHITE, WOOD = 0x9aa0a8, 0x3c3f45, 0x1d1e21, 0x27303b, 0xe9e9e6, 0x8a705c


def loft(k, rings, n, col, kind='wall', caps=True, flat=False):
    """Rings of n points (centre u v y, half widths a along its own x way, b across, the way its a lies as an angle, tilt
    ignored) joined up, smooth: a body, a limb, a hull."""
    verts, faces, outs = [], [], []
    for (u, v, y, a, b, *r) in rings:
        ang = r[0] if r else 0
        for i in range(n):
            q = 2 * math.pi * (i + 0.5) / n
            x, w = a * math.cos(q), b * math.sin(q)
            verts.append((u + x * math.cos(ang) - w * math.sin(ang), v + x * math.sin(ang) + w * math.cos(ang), y))
    for j in range(len(rings) - 1):
        m0 = [(rings[j][c] + rings[j + 1][c]) / 2 for c in range(3)]
        for i in range(n):
            f = (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
            m = [sum(verts[x][c] for x in f) / 4 for c in range(3)]
            dy = rings[j][3] - rings[j + 1][3]
            faces.append(f); outs.append((m[0] - m0[0], m[1] - m0[1], dy * 0.5))
    if caps:
        for j, s in ((0, -1), (len(rings) - 1, 1)):
            faces.append(tuple(j * n + i for i in range(n))); outs.append((0, 0, s * (1 if rings[-1][2] >= rings[0][2] else -1)))
    k.parts[kind].append(('smooth', (verts, faces, outs), col))


def tube(k, path, r, n, col, kind='wall'):
    """A pipe or a limb along points (u, v, y), r one radius or one a point."""
    rs = r if isinstance(r, (list, tuple)) else [r] * len(path)
    verts, faces, outs = [], [], []
    for j, p in enumerate(path):
        a, b = path[max(0, j - 1)], path[min(len(path) - 1, j + 1)]
        t = [b[i] - a[i] for i in range(3)]; l = math.sqrt(sum(x * x for x in t)) or 1; t = [x / l for x in t]
        up = (0, 0, 1) if abs(t[2]) < 0.8 else (0, 1, 0)
        s = [t[1] * up[2] - t[2] * up[1], t[2] * up[0] - t[0] * up[2], t[0] * up[1] - t[1] * up[0]]; l = math.sqrt(sum(x * x for x in s)); s = [x / l for x in s]
        w = [s[1] * t[2] - s[2] * t[1], s[2] * t[0] - s[0] * t[2], s[0] * t[1] - s[1] * t[0]]
        for i in range(n):
            q = 2 * math.pi * (i + 0.5) / n
            verts.append(tuple(p[c] + rs[j] * (math.cos(q) * s[c] + math.sin(q) * w[c]) for c in range(3)))
    for j in range(len(path) - 1):
        m0 = [(path[j][c] + path[j + 1][c]) / 2 for c in range(3)]
        for i in range(n):
            f = (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
            m = [sum(verts[x][c] for x in f) / 4 for c in range(3)]
            faces.append(f); outs.append(tuple(m[c] - m0[c] for c in range(3)))
    for j, s in ((0, -1), (len(path) - 1, 1)):
        a, b = (path[0], path[1]) if j == 0 else (path[-2], path[-1])
        faces.append(tuple(j * n + i for i in range(n))); outs.append(tuple(s * (b[c] - a[c]) for c in range(3)))
    k.parts[kind].append(('smooth', (verts, faces, outs), col))


def side(k, prof, w, col, tuck=None, kind='wall'):
    """A vehicle's body: its side's outline (v, y) drawn across `w`, the top's edges drawn in by `tuck` (a figure a point)."""
    n = len(prof); tuck = tuck or [0] * n
    L = [(-w / 2 + tuck[i], v, y) for i, (v, y) in enumerate(prof)]; R = [(w / 2 - tuck[i], v, y) for i, (v, y) in enumerate(prof)]
    quads = []
    for i in range(n):
        j = (i + 1) % n; quads.append([L[i], L[j], R[j], R[i]])
    k.poly(kind, quads + [L, R[::-1]], col)


def wheel(k, u, v, r=0.33, w=0.2, rim=0xa9adb2):
    s = 1 if u > 0 else -1
    n = 12
    ring = lambda q, uu: [(uu, v + q * math.cos(2 * math.pi * i / n), r + q * math.sin(2 * math.pi * i / n)) for i in range(n)]
    a, b, c, d = ring(r, u), ring(r, u - s * w), ring(r * 0.62, u + s * 0.005), ring(r * 0.62, u + s * 0.006)
    verts = a + b; faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    outs = [(0, math.cos(2 * math.pi * (i + 0.5) / n), math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)]
    k.parts['wall'].append(('smooth', (verts, faces, outs), RUBBER))
    k.poly('wall', [a], RUBBER, (s, 0, 0))
    k.poly('slats', [d], rim, (s, 0, 0))
    k.poly('slats', [[(uu + s * 0.004, vv, yy) for uu, vv, yy in ring(r * 0.2, u + s * 0.006)]], DARK, (s, 0, 0))


# ------------------------------------------------------------------ the paddock
def tent(k, w, d, h=2.15, peak=3.15, walls=()):
    """A pop-up tent: legs with feet, the scissor frame, a sagging roof to a peak with its hanging edge."""
    for su in (-1, 1):
        for sv in (-1, 1):
            u, v = su * (w / 2 - 0.05), sv * (d / 2 - 0.05)
            k.box('wall', u - 0.022, u + 0.022, v - 0.022, v + 0.022, 0, h, STEEL)
            k.box('wall', u - 0.06, u + 0.06, v - 0.06, v + 0.06, 0, 0.012, DARK)
            k.box('wall', u - 0.11, u + 0.11, v - 0.11, v + 0.11, 0.012, 0.1, 0x6a6c70)     # (its weight)
    for su, sv, eu, ev in ((-1, -1, 1, -1), (-1, 1, 1, 1), (-1, -1, -1, 1), (1, -1, 1, 1)):
        a = (su * (w / 2 - 0.05), sv * (d / 2 - 0.05)); b = (eu * (w / 2 - 0.05), ev * (d / 2 - 0.05)); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        tube(k, [(*a, h - 0.45), (*m, h - 0.05)], 0.012, 4, STEEL, 'slats'); tube(k, [(*m, h - 0.05), (*b, h - 0.45)], 0.012, 4, STEEL, 'slats')
    # the roof: four sides in rows from the edge to the peak, each hanging a little between
    n, rows = 6, 4; P = lambda f, t: None
    corners = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    ridge = max(0, w - d) / 2
    for c in range(4):
        (ua, va), (ub, vb) = corners[c], corners[(c + 1) % 4]
        ta = (-ridge if ua < 0 else ridge, 0); tb = (-ridge if ub < 0 else ridge, 0)
        verts, faces, outs = [], [], []
        for j in range(rows + 1):
            t = j / rows; y = h + 0.06 + (peak - h - 0.06) * (t ** 1.25)
            for i in range(n + 1):
                f = i / n; sag = 0.05 * math.sin(math.pi * f) * (1 - t) - 0.05 * math.sin(math.pi * t)
                e = (ua + (ub - ua) * f, va + (vb - va) * f); p = (ta[0] + (tb[0] - ta[0]) * f, 0)
                verts.append((e[0] + (p[0] - e[0]) * t, e[1] + (p[1] - e[1]) * t, y - sag))
        m = ((ua + ub) / 2, (va + vb) / 2); o = (m[0], m[1], 2.5)
        for j in range(rows):
            for i in range(n):
                q = j * (n + 1) + i; faces.append((q, q + 1, q + n + 2, q + n + 1)); outs.append(o)
        k.parts['wall'].append(('smooth', (verts, faces, outs), A))
        under = [(x * 0.994, z * 0.994, y - 0.018) for x, z, y in verts]                 # (seen from under it too: a sheet of its own, or the shade's rays catch between the two)
        k.parts['wall'].append(('smooth', (under, faces, [(-a, -b, -c2) for a, b, c2 in outs]), A))
        low = [(x, z, y - 0.24) for x, z, y in verts[:n + 1]]
        val = [[verts[i], verts[i + 1], low[i + 1], low[i]] for i in range(n)]
        inn = lambda polys: [[(x * 0.99, z * 0.99, y) for x, z, y in q] for q in polys]
        k.poly('wall', val, A, (m[0], m[1], 0)); k.poly('wall', inn(val), A, (-m[0], -m[1], 0))
        if c in walls:
            L = [[(ua + (ub - ua) * i / n, va + (vb - va) * i / n + 0.0, h - 0.1), (ua + (ub - ua) * (i + 1) / n, va + (vb - va) * (i + 1) / n, h - 0.1),
                  (ua + (ub - ua) * (i + 1) / n, va + (vb - va) * (i + 1) / n + 0.03 * (i % 2), 0.04), (ua + (ub - ua) * i / n, va + (vb - va) * i / n + 0.03 * ((i + 1) % 2), 0.04)] for i in range(n)]
            k.poly('wall', L, 0xd9d8d4, (m[0], m[1], 0)); k.poly('wall', inn(L), 0xd9d8d4, (-m[0], -m[1], 0))


def tent3(k): tent(k, 3, 3)
def tent6(k): tent(k, 6, 3, peak=3.2, walls=(0, 1))
def tent8(k): tent(k, 8, 5, h=2.4, peak=3.9, walls=(0,))


def lights(k, w, vf, vb, yf, yb, half=0.12):
    for s in (-1, 1):
        k.box('slats', s * (w / 2 - 0.3), s * (w / 2 - 0.05), vf - 0.02, vf + 0.015, yf - 0.09, yf + 0.09, 0xf4eedb)
        k.box('slats', s * (w / 2 - half), s * (w / 2 - 0.03), vb - 0.015, vb + 0.02, yb - 0.17, yb + 0.17, 0xa8362f)
    k.box('slats', -0.26, 0.26, vb - 0.02, vb, 0.55, 0.66, WHITE); k.box('slats', -0.26, 0.26, vf, vf + 0.02, 0.42, 0.53, WHITE)


def pane(k, pts, out): k.poly('slats', [pts], GLASS, out)


def van(k):
    """A high panel van, 5.5 m."""
    w = 1.98
    prof = [(2.62, 0.42), (2.72, 0.62), (2.66, 0.98), (2.02, 1.22), (1.28, 2.02), (1.0, 2.36), (0.7, 2.46), (-2.6, 2.5), (-2.72, 2.4), (-2.78, 0.62), (-2.74, 0.4)]
    side(k, prof, w, A, [0.1, 0.05, 0.05, 0.06, 0.14, 0.2, 0.22, 0.2, 0.18, 0.02, 0.02])
    for s in (-1, 1):
        x = lambda y: s * (w / 2 + 0.008 - max(0, (y - 1.1)) * 0.115)
        pane(k, [(x(1.24), 1.72, 1.24), (x(1.98), 1.16, 1.98), (x(1.98), 0.55, 1.98), (x(1.24), 0.55, 1.24)], (s, 0, 0))
        for v in (0.48, -0.75): k.box('slats', x(1.0) - 0.004, x(1.0) + 0.004, v - 0.012, v + 0.012, 0.5, 2.2, 0x5a5d63)
        k.box('slats', s * (w / 2 - 0.02), s * (w / 2 + 0.012), -2.72, 2.6, 0.5, 0.66, DARK)
        k.box('wall', s * (w / 2 + 0.02), s * (w / 2 + 0.2), 1.5, 1.62, 1.3, 1.62, DARK)
        for v in (1.72, -1.72): wheel(k, s * (w / 2 + 0.01), v, 0.34, 0.24)
    pane(k, [(-0.8, 2.03, 1.24), (0.8, 2.03, 1.24), (0.7, 1.3, 2.02), (-0.7, 1.3, 2.02)], (0, 1, 1))
    k.box('slats', -0.62, 0.62, 2.68, 2.74, 0.66, 0.92, DARK); k.box('wall', -0.95, 0.95, 2.62, 2.8, 0.36, 0.6, DARK); k.box('wall', -0.97, 0.97, -2.86, -2.74, 0.4, 0.58, DARK)
    k.box('slats', -0.008, 0.008, -2.8, -2.77, 0.62, 2.35, 0x5a5d63)
    lights(k, w, 2.7, -2.79, 0.84, 1.15)


def camper(k):
    """A motorhome, 6.4 m, its bed over the cab."""
    w = 2.2
    prof = [(3.1, 0.45), (3.2, 0.66), (3.12, 1.02), (2.5, 1.26), (2.02, 1.8), (2.5, 1.98), (2.6, 2.3), (2.3, 2.82), (1.9, 2.95), (-3.1, 2.95), (-3.2, 2.8), (-3.2, 0.5)]
    side(k, prof, w, 0xe6e4df, [0.18, 0.12, 0.12, 0.12, 0.06, 0.02, 0.02, 0.05, 0.1, 0.06, 0.04, 0.02])
    for s in (-1, 1):
        x = s * (w / 2 + 0.008)
        k.box('slats', x - 0.004, x + 0.004, -3.05, 1.7, 1.02, 1.2, A); k.box('slats', x - 0.004, x + 0.004, -3.05, 1.2, 0.86, 0.94, A)
        pane(k, [(x, 2.2, 1.24), (x, 1.9, 1.76), (x, 1.3, 1.76), (x, 1.3, 1.24)], (s, 0, 0))
        for v0, v1 in ((-0.2, 0.7), (-2.6, -1.5)): pane(k, [(x, v0, 1.45), (x, v1, 1.45), (x, v1, 2.05), (x, v0, 2.05)], (s, 0, 0))
        k.box('slats', s * (w / 2 - 0.02), s * (w / 2 + 0.012), -3.1, 3.0, 0.46, 0.6, 0x77797d)
        for v in (2.1, -1.95): wheel(k, s * (w / 2 + 0.0), v, 0.34, 0.24)
    pane(k, [(-0.88, 2.51, 1.28), (0.88, 2.51, 1.28), (0.84, 2.06, 1.78), (-0.84, 2.06, 1.78)], (0, 1, 1))
    k.box('slats', -0.6, 0.6, 3.15, 3.21, 0.7, 0.96, DARK); k.box('wall', -1.0, 1.0, 3.08, 3.26, 0.38, 0.62, 0x9b9da0)
    k.box('slats', w / 2, w / 2 + 0.012, -1.25, -0.6, 0.62, 2.5, 0xd2d0ca)                  # its door
    tube(k, [(w / 2 + 0.05, -2.9, 2.75), (w / 2 + 0.05, 1.7, 2.75)], 0.07, 6, 0xd8d6d0)      # the awning rolled in
    lights(k, w, 3.18, -3.21, 0.86, 1.1)


def boxtrailer(k):
    """A closed car trailer, 5.4 m, two axles, on its drawbar's wheel."""
    w = 2.2
    side(k, [(2.7, 0.55), (2.72, 1.9), (2.4, 2.45), (-2.7, 2.5), (-2.72, 0.55)], w, A, [0, 0.0, 0.06, 0.05, 0])
    for s in (-1, 1):
        for v in (-0.05, -0.85): wheel(k, s * (w / 2 + 0.02), v, 0.29, 0.2)
        k.box('wall', s * (w / 2 - 0.1), s * (w / 2 + 0.14), -1.3, 0.4, 0.62, 0.68, DARK)
        k.box('slats', s * (w / 2 - 0.01), s * (w / 2 + 0.012), -2.7, 2.7, 0.55, 0.64, STEEL)
    k.box('slats', w / 2, w / 2 + 0.012, 1.4, 2.1, 0.75, 2.2, 0xd6d5d1); k.box('slats', -0.012, 0.012, -2.74, -2.71, 0.7, 2.4, DARK)
    for s in (-1, 1): tube(k, [(s * 0.55, 2.7, 0.6), (0, 4.0, 0.6)], 0.04, 4, STEEL)
    tube(k, [(0.1, 3.7, 0.1), (0.1, 3.7, 0.95)], 0.03, 5, STEEL); k.box('wall', 0.06, 0.14, 3.6, 3.8, 0, 0.2, RUBBER)
    lights(k, w, 2.69, -2.74, 0.9, 0.95)


def flattrailer(k):
    """An open car trailer with its ramps down."""
    for s in (-1, 1):
        k.box('wall', s * 0.62, s * 1.02, -2.2, 2.2, 0.5, 0.56, 0x8d9195); k.box('wall', s * 1.0, s * 1.06, -2.2, 2.2, 0.42, 0.66, STEEL)
        for v in (-0.1, -0.85): wheel(k, s * 1.3, v, 0.29, 0.2)
        k.box('wall', s * 1.06, s * 1.34, -1.3, 0.35, 0.62, 0.66, STEEL)
        k.poly('wall', [[(s * 0.62, -2.2, 0.55), (s * 1.02, -2.2, 0.55), (s * 1.02, -3.9, 0.04), (s * 0.62, -3.9, 0.04)]], 0x8d9195, (0, 0, 1))
        tube(k, [(s * 0.6, 2.2, 0.5), (0, 3.5, 0.5)], 0.045, 4, STEEL)
    for v in (-2.1, -0.7, 0.7, 2.1): k.box('wall', -1.0, 1.0, v - 0.05, v + 0.05, 0.42, 0.5, STEEL)
    k.box('wall', -0.2, 0.2, 2.5, 2.8, 0.55, 0.85, DARK)


def saloon(k, racer=True):
    """A small two-door saloon of the sixties made ready to race: a kind of car, no make: a boxy body, round lamps, a white
    roundel on the door and bonnet, a roll cage's shadow behind the glass."""
    w = 1.58
    low = [(2.02, 0.3), (2.08, 0.5), (2.06, 0.74), (1.94, 0.82), (0.86, 0.9), (0.62, 0.92), (-0.98, 0.94), (-1.2, 0.92), (-1.98, 0.86), (-2.08, 0.78), (-2.1, 0.46), (-2.04, 0.3)]
    side(k, low, w, A, [0.06, 0.02, 0.03, 0.06, 0.06, 0.06, 0.05, 0.05, 0.05, 0.03, 0.02, 0.04])
    top = [(0.74, 0.9), (0.26, 1.3), (0.1, 1.345), (-0.78, 1.33), (-0.92, 1.28), (-1.26, 0.92)]
    side(k, top, w - 0.12, 0xe8e6e0, [0.0, 0.14, 0.18, 0.18, 0.15, 0.0])
    pane(k, [(-0.68, 0.72, 0.94), (0.68, 0.72, 0.94), (0.56, 0.3, 1.27), (-0.56, 0.3, 1.27)], (0, 1, 1))
    pane(k, [(-0.66, -1.25, 0.96), (0.66, -1.25, 0.96), (0.56, -0.96, 1.25), (-0.56, -0.96, 1.25)], (0, -1, 1))
    for s in (-1, 1):
        x = lambda y: s * (w / 2 - 0.055 - (y - 0.9) * 0.33)
        pane(k, [(x(0.96), 0.56, 0.96), (x(1.26), 0.2, 1.26), (x(1.26), -0.32, 1.26), (x(0.96), -0.36, 0.96)], (s, 0, 0))
        pane(k, [(x(0.96), -0.42, 0.96), (x(1.26), -0.38, 1.26), (x(1.25), -0.82, 1.25), (x(0.96), -1.04, 0.96)], (s, 0, 0))
        n = 12; c = [(s * (w / 2 + 0.004), -0.02 + 0.2 * math.cos(6.2832 * i / n), 0.62 + 0.2 * math.sin(6.2832 * i / n)) for i in range(n)]
        k.poly('slats', [c], WHITE, (s, 0, 0))
        k.box('slats', s * (w / 2 + 0.004), s * (w / 2 + 0.007), -0.06, 0.0, 0.52, 0.72, DARK)
        for v in (1.24, -1.24):
            n = 10; arch = [(s * (w / 2 + 0.003), v + 0.33 * math.cos(math.pi * i / n), 0.3 + 0.33 * math.sin(math.pi * i / n)) for i in range(n + 1)]
            k.poly('slats', [arch], 0x141518, (s, 0, 0)); wheel(k, s * (w / 2 + 0.015), v, 0.285, 0.17, 0xc2c5c8)
        n = 10; lamp = [(s * 0.58 + 0.09 * math.cos(6.2832 * i / n), 2.085, 0.62 + 0.09 * math.sin(6.2832 * i / n)) for i in range(n)]
        k.poly('slats', [lamp], 0xf1ecd8, (0, 1, 0)); k.box('slats', s * 0.56, s * 0.72, -2.12, -2.09, 0.6, 0.74, 0xa8362f)
    k.box('slats', -0.44, 0.44, 2.07, 2.09, 0.52, 0.7, 0x26282c); k.box('wall', -0.76, 0.76, 2.05, 2.15, 0.36, 0.44, 0xb9bdc1); k.box('wall', -0.76, 0.76, -2.17, -2.07, 0.4, 0.48, 0xb9bdc1)
    n = 12; k.poly('slats', [[(0.22 * math.cos(6.2832 * i / n), 1.36 + 0.22 * math.sin(6.2832 * i / n), 0.872) for i in range(n)]], WHITE, (0, 0, 1))


def kitpile(k):
    """What lies round a racing car: tyres standing stacked, a jack, a tool chest, fuel cans, a folding table."""
    for u, v, n in ((-0.9, 0.0, 4), (-0.25, 0.1, 3)):
        prof = []
        for t in range(n): y = t * 0.2; prof += [(0.25, y), (0.29, y + 0.04), (0.295, y + 0.1), (0.29, y + 0.16)]
        lathe(k, 'wall', u, v, prof + [(0.25, n * 0.2)], 10, RUBBER); lathe(k, 'wall', u, v, [(0.25, n * 0.2), (0.17, n * 0.2 - 0.02), (0.16, n * 0.2 - 0.12), (0.001, n * 0.2 - 0.13)], 10, 0xa9adb2)
    k.box('wall', 0.35, 1.0, -0.25, 0.2, 0.12, 0.92, 0xb0423c); k.box('wall', 0.33, 1.02, -0.27, 0.22, 0.92, 0.96, DARK)
    for y in (0.3, 0.5, 0.7): k.box('slats', 0.4, 0.95, 0.2, 0.215, y, y + 0.02, 0xd0d2d4)
    for u, c in ((1.3, 0xb0423c), (1.55, 0x3d5f8e)): k.box('wall', u - 0.1, u + 0.1, -0.16, 0.16, 0, 0.36, c); k.box('wall', u - 0.03, u + 0.03, -0.1, 0.08, 0.36, 0.42, DARK)


def table(k):
    k.box('wall', -0.9, 0.9, -0.37, 0.37, 0.71, 0.745, 0xcfcac0)
    for s in (-1, 1): tube(k, [(s * 0.7, -0.32, 0), (s * 0.7, 0.32, 0.71)], 0.014, 4, STEEL); tube(k, [(s * 0.7, 0.32, 0), (s * 0.7, -0.32, 0.71)], 0.014, 4, STEEL)
    k.box('wall', -0.75, -0.3, -0.2, 0.16, 0.745, 1.02, 0x4a6f9c); k.box('wall', -0.77, -0.28, -0.22, 0.18, 1.02, 1.07, WHITE)
    lathe(k, 'wall', 0.2, 0.05, [(0.055, 0.745), (0.06, 0.95), (0.03, 0.99), (0.03, 1.03)], 8, 0x7a7e84)
    for u in (0.45, 0.6): lathe(k, 'wall', u, -0.1, [(0.03, 0.745), (0.038, 0.84)], 6, WHITE)


def chair(k):
    """A folding camping chair."""
    for s in (-1, 1):
        tube(k, [(s * 0.28, 0.25, 0), (s * 0.28, -0.22, 0.45)], 0.013, 4, DARK); tube(k, [(s * 0.28, -0.25, 0), (s * 0.28, 0.22, 0.45)], 0.013, 4, DARK)
        tube(k, [(s * 0.28, -0.22, 0.42), (s * 0.27, -0.33, 0.95)], 0.013, 4, DARK); k.box('wall', s * 0.25, s * 0.33, -0.22, 0.24, 0.62, 0.65, DARK)
        tube(k, [(s * 0.29, 0.22, 0.42), (s * 0.29, 0.22, 0.62)], 0.012, 4, DARK)
    q = [[(-0.27, 0.24, 0.45), (0.27, 0.24, 0.45), (0.26, -0.2, 0.41), (-0.26, -0.2, 0.41)], [(-0.26, -0.2, 0.41), (0.26, -0.2, 0.41), (0.27, -0.33, 0.95), (-0.27, -0.33, 0.95)]]
    k.poly('wall', q, A, (0, 1, 1)); k.poly('wall', [[(x, z - 0.012, y - 0.012) for x, z, y in f] for f in q], A, (0, -1, -1))


def stall(k):
    """A food stall: a trailer's box with its long hatch up, a lit counter inside, a menu board, a gas bottle."""
    w, d = 4.2, 2.1
    k.box('wall', -w / 2, w / 2, -d / 2, d / 2, 0.45, 1.12, 0x26282c); k.box('wall', -w / 2, w / 2, -d / 2, d / 2, 2.45, 2.62, 0x26282c)
    k.box('wall', -w / 2, w / 2, -d / 2, -d / 2 + 0.05, 1.12, 2.45, 0x26282c)
    for s in (-1, 1): k.box('wall', s * (w / 2 - 0.45), s * w / 2, -d / 2, d / 2, 1.12, 2.45, 0x26282c)
    k.box('wall', -w / 2 + 0.45, w / 2 - 0.45, d / 2, d / 2 + 0.34, 1.1, 1.14, 0xbfa78a)
    k.poly('wall', [[(-1.62, d / 2, 2.45), (1.62, d / 2, 2.45), (1.62, d / 2 + 1.15, 2.72), (-1.62, d / 2 + 1.15, 2.72)]], 0xe6e2d8, (0, 0, 1))
    k.poly('wall', [[(-1.62, d / 2, 2.44), (1.62, d / 2, 2.44), (1.62, d / 2 + 1.15, 2.71), (-1.62, d / 2 + 1.15, 2.71)]], 0xe6e2d8, (0, 0, -1))
    for s in (-1, 1): tube(k, [(s * 1.55, d / 2, 1.75), (s * 1.55, d / 2 + 0.95, 2.66)], 0.014, 4, STEEL)
    k.box('slats', -1.6, 1.6, -d / 2 + 0.05, -d / 2 + 0.07, 1.5, 2.35, 0xffe3ae)                       # the lit back
    k.box('slats', -1.5, 1.5, 0.2, 0.7, 2.38, 2.42, 0xfff1cf)
    for u in (-1.1, -0.2, 0.7): k.box('wall', u, u + 0.6, -d / 2 + 0.1, -d / 2 + 0.6, 1.12, 1.5, STEEL)
    k.box('slats', 0.9, 1.6, d / 2 + 0.005, d / 2 + 0.02, 0.55, 1.02, 0xf2eee2)
    for y in (0.64, 0.74, 0.84, 0.94): k.box('slats', 0.97, 1.5, d / 2 + 0.02, d / 2 + 0.023, y, y + 0.035, 0x55504a)
    for s in (-1, 1): wheel(k, s * (w / 2 - 0.02), 0.0, 0.29, 0.2)
    lathe(k, 'wall', -w / 2 - 0.3, -0.6, [(0.15, 0), (0.155, 0.1), (0.155, 0.46), (0.1, 0.56), (0.04, 0.58), (0.04, 0.66)], 9, 0x8b9298)
    k.box('wall', 2.5, 3.1, d / 2 + 0.3, d / 2 + 0.34, 0.0, 1.05, 0x2b2d31); k.box('slats', 2.56, 3.04, d / 2 + 0.34, d / 2 + 0.345, 0.15, 0.98, 0x3d4046)


def toilet(k):
    k.box('wall', -0.55, 0.55, -0.55, 0.55, 0.05, 2.12, 0x4d78a8); k.box('wall', -0.58, 0.58, -0.58, 0.58, 0, 0.12, 0x6b6e73)
    side(k, [(0.58, 2.12), (0.3, 2.32), (-0.3, 2.32), (-0.58, 2.12)], 1.16, 0xe3e5e6, [0, 0.25, 0.25, 0])
    k.box('slats', -0.42, 0.42, 0.55, 0.57, 0.14, 2.02, 0xc9d3dc); k.box('slats', 0.28, 0.36, 0.57, 0.59, 1.0, 1.12, DARK)


def mast(k):
    """The paddock's loudspeaker post: a wooden pole, two horns, a cable box."""
    lathe(k, 'wall', 0, 0, [(0.13, -0.3), (0.12, 0), (0.085, 7.0), (0.001, 7.04)], 8, 0x8a6b5c)
    for s in (-1, 1):
        ring = lambda q, r: [(s * q, r * math.cos(2 * math.pi * i / 10), 6.4 + r * math.sin(2 * math.pi * i / 10)) for i in range(10)]
        a, b = ring(0.14, 0.05), ring(0.62, 0.25)
        qs = [[a[i], a[(i + 1) % 10], b[(i + 1) % 10], b[i]] for i in range(10)]
        for q in qs:
            m = [sum(p[c] for p in q) / 4 for c in range(3)]; k.poly('wall', [q], 0xb9bcc0, (0, m[1], m[2] - 6.4)); k.poly('wall', [q], 0x8d9094, (0, -m[1], 6.4 - m[2]))
    k.box('wall', -0.11, 0.11, 0.1, 0.24, 1.3, 1.7, 0x9a9ea3)


def pole(k):
    """A flag pole, 9 m, white, with its ball and cleat."""
    lathe(k, 'wall', 0, 0, [(0.16, -0.1), (0.16, 0.06), (0.06, 0.08), (0.055, 3.0), (0.035, 9.0), (0.001, 9.0)], 8, WHITE)
    lathe(k, 'wall', 0, 0, [(0.02, 9.0), (0.075, 9.07), (0.075, 9.12), (0.001, 9.2)], 8, 0xc9a254); k.box('wall', -0.02, 0.02, 0.05, 0.12, 1.1, 1.3, STEEL)


def feather(k):
    """A feather flag's rod: straight up and bending over at the top (the sail is the game's, it moves), its weighted foot."""
    tube(k, [(0, 0, 0.08), (0, 0, 2.6), (0.02, 0, 3.5), (0.12, 0, 4.2), (0.36, 0, 4.72), (0.7, 0, 4.92)], [0.02, 0.016, 0.013, 0.011, 0.009, 0.007], 5, DARK)
    k.box('wall', -0.3, 0.3, -0.05, 0.05, 0, 0.05, DARK); k.box('wall', -0.05, 0.05, -0.3, 0.3, 0, 0.05, DARK); lathe(k, 'wall', 0, 0, [(0.17, 0.05), (0.19, 0.09), (0.17, 0.14), (0.04, 0.14)], 9, 0x55585d)


def piperail(k):
    """2 m of the blue pipe railing along the bank: a post, the hand rail, the middle rail (from u 0 to 2)."""
    tube(k, [(0, 0, -0.3), (0, 0, 1.06)], 0.026, 6, A); k.box('wall', -0.06, 0.06, -0.06, 0.06, 0, 0.015, A)
    tube(k, [(0, 0, 1.08), (2, 0, 1.08)], 0.026, 6, A); tube(k, [(0, 0, 0.56), (2, 0, 0.56)], 0.02, 5, A)


def plastic(k):
    """A red or white plastic barrier block, 1.2 m, hollow, with its fork slots."""
    side(k, [(0.24, 0), (0.24, 0.22), (0.13, 0.4), (0.09, 0.78), (-0.09, 0.78), (-0.13, 0.4), (-0.24, 0.22), (-0.24, 0)], 1.18, A, [0.0, 0.0, 0.03, 0.05, 0.05, 0.03, 0, 0])
    for s in (-1, 1): k.box('slats', s * 0.2, s * 0.42, -0.245, 0.245, 0.03, 0.13, 0x3a3032)


# ------------------------------------------------------------------ the wood
def rock(k, seed, r, flat, fine=3):
    """A boulder the ice left: a ball pushed in and out by noise and cut by a few planes, moss where it faces up."""
    from mathutils import Vector, noise
    rnd = random.Random(seed)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=fine, radius=1)
    cuts = [(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 1))).normalized(), rnd.uniform(0.62, 0.85)) for _ in range(7)]
    off = Vector((seed * 3.1, seed * 1.7, 0))
    for v in bm.verts:
        p = v.co.copy()
        for n, d in cuts:
            e = p.dot(n) - d
            if e > 0: p -= n * e * 0.85
        p *= 1 + 0.16 * noise.noise(p * 1.7 + off) + 0.05 * noise.noise(p * 5 + off)
        v.co = Vector((p.x * r, p.y * r * 0.8, p.z * r * flat + r * flat * 0.45))
    bm.normal_update()
    verts = [(v.co.x, -v.co.y, v.co.z) for v in bm.verts]
    lists = {}
    for f in bm.faces:
        c = f.calc_center_median()
        if max(v.co.z for v in f.verts) < -0.05: continue
        m = f.normal.z + 0.5 * noise.noise(c * (2.4 / r) + off)
        t = noise.noise(c * (6 / r) + off)
        col = (0x5d6a3a if t > 0 else 0x68733f) if m > 0.6 else 0x7a7a52 if m > 0.5 else (0x8a8785 if t > 0.05 else 0x817e7b if t > -0.3 else 0x928d87)
        lists.setdefault(col, []).append((tuple(v.index for v in f.verts), (f.normal.x, -f.normal.y, f.normal.z)))
    for col, fs in lists.items(): k.parts['wall'].append(('smooth', (verts, [f for f, _ in fs], [o for _, o in fs]), col))
    bm.free()


def rock1(k): rock(k, 3, 1.15, 0.72, 4)
def rock2(k): rock(k, 8, 0.6, 0.8)
def rock3(k): rock(k, 14, 1.9, 0.62, 4)


def snag(k):
    """A dead pine left standing: grey, bark gone in strips, broken off at 9 m, dry stubs."""
    rnd = random.Random(5); path = [(0.02 * i * math.sin(i), 0.03 * i, -0.3 + i * 1.18) for i in range(9)]
    tube(k, path, [0.17, 0.155, 0.145, 0.135, 0.12, 0.105, 0.09, 0.07, 0.03], 7, 0x9d9692)
    for i in range(16):
        y = rnd.uniform(1.4, 8.8); q = rnd.uniform(0, 6.28); l = rnd.uniform(0.25, 1.1) * (1 - 0.05 * y); f = y / 1.18; b = path[min(8, int(f))]
        tube(k, [(b[0], b[1], y), (b[0] + math.cos(q) * l * 0.6, b[1] + math.sin(q) * l * 0.6, y - 0.06 * l), (b[0] + math.cos(q) * l, b[1] + math.sin(q) * l, y - 0.3 * l)], [0.022, 0.014, 0.005], 4, 0x8c8480)


# ------------------------------------------------------------------ the pond
def swan(k):
    """A whooper swan on the water: a long hull, folded wings, the neck straight up, a yellow bill."""
    loft(k, [(0, 0.0, -0.06, 0.1, 0.34), (0, 0.0, 0.05, 0.2, 0.52), (0, -0.04, 0.17, 0.215, 0.54), (0, -0.08, 0.28, 0.15, 0.44), (0, -0.14, 0.34, 0.05, 0.22)], 9, 0xf0ede6)
    loft(k, [(0, -0.5, 0.2, 0.1, 0.12), (0, -0.66, 0.3, 0.05, 0.1), (0, -0.74, 0.33, 0.015, 0.02)], 6, 0xe6e2da)
    tube(k, [(0, 0.36, 0.14), (0, 0.5, 0.3), (0, 0.52, 0.52), (0, 0.5, 0.74), (0, 0.53, 0.86)], [0.09, 0.055, 0.042, 0.038, 0.04], 7, 0xf0ede6)
    tube(k, [(0, 0.5, 0.88), (0, 0.6, 0.87), (0, 0.66, 0.85)], [0.045, 0.045, 0.025], 6, 0xf0ede6); tube(k, [(0, 0.655, 0.852), (0, 0.72, 0.838)], [0.024, 0.02], 5, 0xd9a93a); tube(k, [(0, 0.72, 0.838), (0, 0.78, 0.826)], [0.02, 0.01], 5, 0x26241f)


# ------------------------------------------------------------------ what stands round the lap (23 Dec 2026)
# (Martin picked these from two in-car recordings of the real lap: "do all except for 18 , 23, 33, 34". The kinds of
# things and their sizes come from there; every shape is made up here, and no lettering or sponsor of theirs is in it)
TUBE, TARP, PLANK, TIMBER, DARKBOX = 0xe4e5e4, 0x202227, 0xdcd9d1, 0x7d5f4b, 0x41474e


def mframe(k):
    """A marshal's place: a frame of white tubes like a small goal, a mesh box on its cross bar, a bench board."""
    for s in (-1, 1):
        tube(k, [(s * 1.25, 0, -0.2), (s * 1.25, 0, 2.3)], 0.032, 6, TUBE); tube(k, [(s * 1.25, -1.05, -0.2), (s * 1.25, -1.05, 1.1), (s * 1.25, 0, 2.28)], 0.028, 6, TUBE)
        tube(k, [(s * 1.25, 0, 0.32), (s * 1.25, -1.05, 0.32)], 0.024, 5, TUBE)
    for v, y in ((0, 2.3), (0, 0.98), (-1.05, 1.1), (-1.05, 0.32)): tube(k, [(-1.25, v, y), (1.25, v, y)], 0.03 if y > 2 else 0.024, 6, TUBE)
    k.box('wall', -1.2, 1.2, -1.02, -0.72, 0.44, 0.48, 0x9d8a77)
    # (the mesh box: a frame and its thin wires)
    for y in (0.5, 0.96):
        for v in (-0.02, -0.36): tube(k, [(0.35, v, y), (1.15, v, y)], 0.012, 4, STEEL, 'slats')
    for i in range(7):
        u = 0.35 + 0.8 * i / 6; k.box('slats', u - 0.005, u + 0.005, -0.03, -0.018, 0.5, 0.96, STEEL)
    for i in range(5): k.box('slats', 0.35, 1.15, -0.03, -0.018, 0.5 + 0.092 * (i + 0.5) - 0.004, 0.5 + 0.092 * (i + 0.5) + 0.004, STEEL)
    k.box('wall', 0.5, 0.8, -0.3, -0.1, 0.5, 0.84, 0xb23f36)                               # (the extinguisher's box in it)
    k.box('wall', -0.42, 0.42, 0.03, 0.05, 1.68, 2.2, 0xe9e9e6)                              # (the number's plate)


def barrel(k):
    """A plastic drum by a marshal's place, its two hoops."""
    lathe(k, 'wall', 0, 0, [(0.27, 0), (0.29, 0.05), (0.29, 0.28), (0.305, 0.3), (0.305, 0.33), (0.29, 0.35), (0.29, 0.58), (0.305, 0.6), (0.305, 0.63), (0.29, 0.65), (0.285, 0.86), (0.25, 0.89), (0.001, 0.885)], 12, A)


def skip(k):
    """A small steel tub for rubbish, its two ends sloping out, a rim round its top and ribs down its sides (behind the rail by the bridge)."""
    W, H, foot, top = 1.25, 1.2, 0.62, 1.0
    ring = lambda y, e=0.0: [(s * (foot + (top - foot) * y / H - e), t * (W / 2 - e)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    lo, hi, inn = ring(0.08), ring(H), ring(H, 0.05)
    for i in range(4):
        j, o = (i + 1) % 4, [(0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)][i]
        k.poly('wall', [[(*lo[i], 0.08), (*lo[j], 0.08), (*hi[j], H), (*hi[i], H)]], A, o)
        k.poly('wall', [[(*hi[i], H), (*hi[j], H), (*inn[j], H), (*inn[i], H)]], A, (0, 0, 1))
        k.poly('wall', [[(*inn[i], H), (*inn[j], H), (*ring(0.7, 0.05)[j], 0.7), (*ring(0.7, 0.05)[i], 0.7)]], A, tuple(-v for v in o))
    k.poly('wall', [[(*p, 0.7) for p in ring(0.7, 0.05)]], 0x3a332c, (0, 0, 1))
    for t in (-1, 1):
        k.box('wall', -top - 0.03, top + 0.03, t * W / 2, t * (W / 2 + 0.05), H - 0.09, H, A)
        for u in (-0.45, 0, 0.45): k.box('wall', u - 0.03, u + 0.03, t * W / 2, t * (W / 2 + 0.04), 0.1, H - 0.09, A)
    for t in (-0.4, 0.4): k.box('wall', -0.55, 0.55, t - 0.05, t + 0.05, 0, 0.09, 0x4a4d52)


def container(k):
    """A shipping container, 6.1 m: its sides' corrugations, the corner posts and castings, the doors' four bars at +u."""
    L, W, H = 6.06, 2.44, 2.59
    fr = lambda u0, u1, v0, v1, y0, y1: k.box('wall', u0, u1, v0, v1, y0, y1, A)
    for su in (-1, 1):
        for sv in (-1, 1):
            fr(su * (L / 2 - 0.16), su * L / 2, sv * (W / 2 - 0.14), sv * W / 2, 0, H)
            for y in (0, H - 0.12): k.box('wall', su * (L / 2 - 0.18), su * (L / 2 + 0.006), sv * (W / 2 - 0.16), sv * (W / 2 + 0.006), y, y + 0.12, 0x5d6167)
        fr(su * (L / 2 - 0.12), su * L / 2, -W / 2, W / 2, 0.0, 0.16); fr(su * (L / 2 - 0.12), su * L / 2, -W / 2, W / 2, H - 0.12, H)
    n = 22
    for sv in (-1, 1):
        fr(-L / 2, L / 2, sv * (W / 2 - 0.1), sv * W / 2, 0, 0.15); fr(-L / 2, L / 2, sv * (W / 2 - 0.08), sv * W / 2, H - 0.07, H)
        q = []; prof = [(0, 0.012), (0.3, 0.012), (0.5, 0.05), (0.8, 0.05)]
        pts = [(-L / 2 + 0.16 + (i + f) * (L - 0.32) / n, sv * (W / 2 - d)) for i in range(n) for f, d in prof] + [(L / 2 - 0.16, sv * (W / 2 - 0.012))]
        for a, b in zip(pts, pts[1:]): q.append([(*a, 0.15), (*b, 0.15), (*b, H - 0.07), (*a, H - 0.07)])
        k.poly('wall', q, A, (0, sv, 0))
    k.poly('wall', [[(-L / 2 + 0.05, -W / 2 + 0.1, 0.16), (-L / 2 + 0.05, W / 2 - 0.1, 0.16), (-L / 2 + 0.05, W / 2 - 0.1, H - 0.12), (-L / 2 + 0.05, -W / 2 + 0.1, H - 0.12)]], A, (-1, 0, 0))
    k.box('wall', -L / 2 + 0.05, L / 2 - 0.05, -W / 2 + 0.05, W / 2 - 0.05, H - 0.09, H - 0.03, A)
    for s in (-1, 1):
        k.box('wall', L / 2 - 0.05, L / 2 - 0.02, s * 0.01, s * (W / 2 - 0.14), 0.16, H - 0.12, A)
        for v in (0.3, 0.82): tube(k, [(L / 2, s * v, 0.18), (L / 2, s * v, H - 0.16)], 0.017, 5, 0xb9bdc2, 'slats'); k.box('slats', L / 2 - 0.01, L / 2 + 0.03, s * v - 0.02, s * (v + 0.2), 1.02, 1.07, 0xb9bdc2)


def tpole(k):
    """A brown timber pole, 9.4 m: checks down it, a short arm with two insulators, a band of steel at a man's height."""
    tube(k, [(0, 0, -0.5), (0.0, 0.0, 0.2), (0.012, 0.008, 3.2), (0.0, 0.02, 6.4), (0.02, 0.01, 9.4)], [0.17, 0.155, 0.142, 0.125, 0.105], 9, TIMBER)
    for a, y0, y1 in ((0.4, 0.5, 2.6), (2.2, 1.5, 5.0), (3.9, 0.3, 3.4), (5.2, 3.6, 7.8)):
        r = 0.146 - 0.0045 * (y0 + y1) / 2 * 0.9; c, s = math.cos(a), math.sin(a)
        k.poly('slats', [[(r * c - 0.006 * s, r * s + 0.006 * c, y0), (r * c + 0.006 * s, r * s - 0.006 * c, y0), ((r - 0.004) * c + 0.004 * s, (r - 0.004) * s - 0.004 * c, y1), ((r - 0.004) * c - 0.004 * s, (r - 0.004) * s + 0.004 * c, y1)]], 0x4a382d, (c, s, 0))
    lathe(k, 'wall', 0.006, 0.004, [(0.153, 1.72), (0.158, 1.73), (0.158, 1.79), (0.152, 1.8)], 9, STEEL)
    k.box('wall', -0.42, 0.42, -0.05, 0.04, 8.9, 9.0, 0x6e5443)
    for u in (-0.36, 0.36): lathe(k, 'wall', u, 0, [(0.02, 9.0), (0.045, 9.04), (0.05, 9.1), (0.03, 9.15), (0.001, 9.17)], 6, 0xcfd2d2)


def ring_tyre(k, u, v, y, r=0.32, w=0.2, col=RUBBER, n=11, hole=True):
    """One tyre lying: its tread bulging, the hole with the bead's lip (none where another lies on it)."""
    lathe(k, 'wall', u, v, [(r * 0.8, y), (r * 0.97, y + w * 0.16), (r, y + w * 0.5), (r * 0.97, y + w * 0.84), (r * 0.8, y + w)], n, col)
    if hole: lathe(k, 'wall', u, v, [(r * 0.8, y + w), (r * 0.6, y + w * 0.93), (r * 0.56, y + w * 0.6), (r * 0.5, y + w * 0.15), (0.001, y + w * 0.14)], n, 0x141519)


def tyrebale(k):
    """A round bale of black tyre stacks strapped together, 1.9 m across: seven stacks of five and two bands."""
    rnd = random.Random(4)
    for i in range(7):
        a = i * math.pi / 3; u, v = (0, 0) if i == 6 else (0.635 * math.cos(a), 0.635 * math.sin(a))
        for t in range(5): ring_tyre(k, u + rnd.uniform(-0.02, 0.02), v + rnd.uniform(-0.02, 0.02), t * 0.2, 0.315, 0.2, RUBBER if (i + t) % 3 else 0x26272b, 9, t == 4)
    for y in (0.3, 0.72):
        q = []; n = 18
        ring = [((0.965 + 0.008) * math.cos(2 * math.pi * i / n), (0.965 + 0.008) * math.sin(2 * math.pi * i / n)) for i in range(n)]
        for i in range(n): q.append([(*ring[i], y), (*ring[(i + 1) % n], y), (*ring[(i + 1) % n], y + 0.05), (*ring[i], y + 0.05)])
        for f in q: k.poly('slats', [f], 0xb9b2a0, (f[0][0], f[0][1], 0))


def tyresloose(k):
    """A few tyres left lying: a low stack fallen over, two on the grass, one leaning."""
    for u, v, y in ((0, 0, 0), (0.03, 0.02, 0.2), (0.78, 0.2, 0), (-0.72, -0.34, 0), (0.35, 0.86, 0)): ring_tyre(k, u, v, y, 0.32, 0.2, RUBBER if y or u > 0.5 else 0x2a2b2f)


def tarp(k, seed, cloth=tarps.drape, **how):
    """4 m of a tyre wall under tarpaulin (u 0 to 4, its front at v 0.45, some 1.05 m high): the sheet is cloth let fall over the stacks
    (tarps.py), its folds' light and dark and the mud at its hem in its corners' colours; behind it the stacks themselves, dark, for
    where the hem hangs short or two sheets part, and at the back the rail the wall leans on, its upper edge a hand over the sheet."""
    pts, faces, look, front, top = cloth(seed, **how)
    k.parts['wall'].append(('smooth', (pts, faces, [(0, 0, 0)] * len(faces)), A)); k.cloth = {}
    ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0.0, min(1.0, (x - a) / (b - a))))
    rnd = random.Random(seed + 7); mud = [rnd.uniform(0.06, 0.2) for _ in range(9)]
    for (u, v, y), (n, bend) in zip(pts, look):
        i = max(0.0, min(7.99, u * 2)); hem = mud[int(i)] * (1 - i % 1) + mud[int(i) + 1] * (i % 1)
        tone = max(0.34, min(1.0, 0.74 + 0.16 * n.z + (1.6 if cloth is tarps.taut else 5.5) * bend)) * (1 - 0.34 * (1 - ss(0, hem, y - 0.02)))
        # (a tight one has few folds to be seen by: what rain, rubber and a rub or two have left on it, drawn out along the wall)
        if cloth is tarps.taut and v > 0.3: tone *= 1 - 0.26 * ss(0, 0.55, noise.noise((u * 1.3, y * 1.7, seed * 1.7))) - 0.18 * ss(0.05, 0.5, noise.noise((u * 3.1, y * 4.4, seed * 0.9)))
        k.cloth[(round(u, 4), round(-v, 4), round(y, 4))] = (n, tone)
    # the stacks: what is under the sheet, a hand's breadth further in
    nu, rows = 26, (0.0, 0.34, 0.68, 0.97); vs = [(4.0 * i / nu, front(4.0 * i / nu, h * 0.9) - 0.035 - 0.1 * (h > 0.9), top(4.0 * i / nu) * h) for i in range(nu + 1) for h in rows]
    fs = [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(nu) for j in range(3)]
    k.parts['wall'].append(('smooth', (vs, fs, [(0, 1, 0.1)] * len(fs)), 0x1b1c20))
    k.poly('slats', [[(0, -0.44, 0), (4, -0.44, 0), (4, -0.44, 0.9), (0, -0.44, 0.9)]], 0x232428, (0, -1, 0))


def tarpa(k): tarp(k, 11, short=((0.9, 0.5, 0.2),))
def tarpb(k): tarp(k, 12, gap=(0.65, 1.0), short=((2.6, 0.7, 0.22),))
def tarpc(k): tarp(k, 21, wind=1.8)
def tarpd(k): tarp(k, 22, gap=(0.7, 1.2), wind=2.0)
def tauta(k): tarp(k, 31, tarps.taut)
def tautb(k): tarp(k, 32, tarps.taut)
def tautc(k): tarp(k, 33, tarps.taut)
def tautd(k): tarp(k, 34, tarps.taut, slit=(0.05, 0.14))             # (it stops short of the next one: the dark of the tyres between them)
def tarpend(k):
    """The end of a covered wall: the sheet taken round the last stack and let hang in folds (closes u 0, looks along -u)."""
    na, prof = 14, ((0.012, 1.1), (0.3, 1.02), (0.62, 0.97), (0.9, 0.95), (1.03, 0.82), (1.05, 0.4), (1.045, 0.0))
    verts, faces, outs = [], [], []; rnd = random.Random(5); ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    for i in range(na + 1):
        a = math.pi * (i / na - 0.5); hold = math.cos(a) ** 0.6 if 0 < i < na else 0
        for j, (y, r) in enumerate(prof):
            f = (0.05 * math.sin(5 * a + ph[0]) + 0.03 * math.sin(9 * a + ph[1] + y)) * hold * (1 - y * 0.7)
            q = 0.46 * r + f; verts.append((0.03 - (q * 0.62) * math.cos(a), q * math.sin(a), y + (0.02 * math.sin(4 * a + ph[2]) * hold if j == 0 else 0)))
    m = len(prof)
    for i in range(na):
        for j in range(m - 1):
            x = i * m + j; faces.append((x, x + 1, x + m + 1, x + m)); a = math.pi * ((i + 0.5) / na - 0.5); outs.append((-math.cos(a), math.sin(a), 0.1 if j < 3 else 1.5))
    k.parts['wall'].append(('smooth', (verts, faces, outs), A))


def tarprail(k):
    """4 m of the rail behind a covered wall: of the three beams only the upper edge shows over the sheets, white."""
    k.box('wall', 0, 4, -0.56, -0.47, 0.86, 1.1, A)


def bluetyres(k):
    """Where the covered wall ends towards the traffic: bare stacks a hand higher than the sheets, across the wall's end (u on past it, +v
    to the road): their tyres painted blue, three pale ones at the foot of the front one, a black one or two lying before them."""
    rnd = random.Random(9); blue = (0x4a86bd, 0x3f78ad, 0x5790c4)
    for u, v, n, foot in ((0.36, 0.2, 6, 3), (0.3, -0.45, 6, 0), (0.36, -1.08, 6, 0), (0.98, -0.12, 2, 9)):
        for t in range(n):
            col = blue[(t + round(v * 3)) % 3] if t >= foot else RUBBER if foot == 9 else (0xc9ccc8, 0xbfc1ba, 0xd2d4d0)[t]
            ring_tyre(k, u + rnd.uniform(-0.03, 0.03), v + rnd.uniform(-0.03, 0.03), t * 0.205, 0.32, 0.205, col, 11, t == n - 1)


def shard(k, rnd, u, v, r, cols):
    """A stone, half in the ground: a block with its corners broken off along up to nine planes, large faces beside small
    ones; a chip has a few faces. Each face is its own shade of one colour. (Nine points of a ball gave a pyramid: the banks
    looked strewn with grey paper, 24 Dec 2026.)"""
    from mathutils import Vector, Matrix
    bm = bmesh.new()
    if r <= 0.05:
        for i in range(6): a = 2.1 * (i % 3) + (i > 2) + rnd.uniform(-0.5, 0.5); q = r * rnd.uniform(0.6, 1.1) * (0.6 if i > 2 else 1); bm.verts.new((math.cos(a) * q, math.sin(a) * q * 0.8, r * (rnd.uniform(0.3, 0.6) if i > 2 else -0.3)))
        bmesh.ops.convex_hull(bm, input=bm.verts[:])
    else:
        bmesh.ops.create_cube(bm, size=2 * r); bmesh.ops.transform(bm, matrix=Matrix.Rotation(rnd.uniform(0, 6.28), 4, 'Z') @ Matrix.Rotation(rnd.uniform(-0.3, 0.3), 4, 'X') @ Matrix.Diagonal((rnd.uniform(0.75, 1.15), rnd.uniform(0.6, 0.9), rnd.uniform(0.5, 0.75), 1)), verts=bm.verts[:])
        for _ in range(9 if r > 0.12 else 5):
            d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0.35, 0.7))).normalized()
            far = max(d.dot(q.co) for q in bm.verts)       # (a plane takes the outermost corner off, more or less of it)
            cut = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=d * far * rnd.uniform(0.68, 0.9), plane_no=d, clear_outer=True)
            bmesh.ops.contextual_create(bm, geom=[e for e in cut['geom_cut'] if isinstance(e, bmesh.types.BMEdge)])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.05 * r); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.normal_update()
    y = r * rnd.uniform(0.0, 0.22); col = rnd.choice(cols)
    for f in bm.faces:
        if f.normal.z < -0.6 or max(q.co.z for q in f.verts) + y < -0.02: continue                     # (its underside)
        t = rnd.uniform(0.9, 1.08); k.poly('wall', [[(u + q.co.x, v - q.co.y, y + q.co.z) for q in f.verts]], sum(min(255, round((col >> e & 255) * t)) << e for e in (16, 8, 0)), (f.normal.x, -f.normal.y, f.normal.z))
    bm.free()


def scree(k, seed, n, rmin, rmax, cols, su=1.5, sv=0.9):
    """Stones that have come down a cut: large ones at its foot (+v), small ones between, and the chips that came with each
    large one below it."""
    rnd = random.Random(seed)
    for i in range(n):
        q = rnd.random(); r = rmin + (rmax - rmin) * q ** 3; u, v = rnd.gauss(0, su * 0.5), rnd.uniform(-sv, sv) * (0.6 + 0.4 * q)
        shard(k, rnd, u, v, r, cols)
        for _ in range(3 if r > 0.12 else 1): shard(k, rnd, u + rnd.gauss(0, 0.12 + r), v + r + rnd.uniform(0, 0.3), rnd.uniform(0.022, 0.05), cols)


# (the colours of the earth they lie in, not of a kerb)
GREYS = (0xa29280, 0x918475, 0xb0a08a, 0x857a6c); REDS = (0xa0816a, 0x8f7462, 0xac8c74, 0x836d5b)
def screea(k): scree(k, 11, 13, 0.06, 0.3, GREYS)
def screeb(k): scree(k, 23, 11, 0.05, 0.22, GREYS, 1.2, 1.0)
def screec(k): scree(k, 37, 11, 0.045, 0.2, REDS, 1.3, 1.0)


def roots(k):
    """Pine roots over a cut's upper edge (the edge along u at v 0, the cut falling to +v), laid on the ground as it lies
    there (the game gives each corner its own ground): thick where they come out of the turf, forking, in and out of the
    sand as they go down. (They had a cut's slope of their own, and on a gentler one only their first hand showed, a row of
    black dashes.)"""
    rnd = random.Random(9)
    def run(u, v, way, l, r, fork):
        path, rs, n = [], [], max(4, round(l / 0.16)); ph = rnd.uniform(0, 6.28)
        for j in range(n + 1):
            t = j / n; path.append((u, v, 0.5 * r + (0.016 * math.sin(ph + 6 * t * l) + 0.004) * min(1, 3 * t) - 0.03 * t ** 6)); rs.append(r * (1 - 0.72 * t))
            if fork and j and rnd.random() < 0.3: run(u, v, way + rnd.choice((-1, 1)) * rnd.uniform(0.4, 0.9), l * (1 - t) * rnd.uniform(0.4, 0.8), rs[-1] * 0.7, False)
            way += rnd.uniform(-0.3, 0.3) - 0.12 * way; u += math.sin(way) * l / n; v += math.cos(way) * l / n
        tube(k, path, rs, 5, rnd.choice((0x9a8570, 0xa8927c, 0x8a7562)))
    for i in range(7): run(-1.5 + 3.0 * (i + rnd.uniform(0.1, 0.9)) / 7, -0.3 + rnd.uniform(-0.2, 0.2), rnd.uniform(-0.5, 0.5), rnd.uniform(0.8, 2.3), rnd.uniform(0.02, 0.045), True)


def boards(k, tones, W=4.0, H=2.3, seed=1):
    """4 m of an old board wall (from u 0 to 4), seven boards lying one over the other, each weathered its own way, the
    posts behind."""
    rnd = random.Random(seed); n = 7; h = H / n
    for i in range(n):
        cut = rnd.choice((0, 0, 1.4, 2.3)); parts = [(0, W)] if not cut else [(0, cut), (cut, W)]
        for a, b in parts:
            off = rnd.uniform(-0.008, 0.008); k.box('wall', a + 0.006, b - 0.006, -0.028 + off, off, 0.12 + i * h + 0.012, 0.12 + (i + 1) * h - 0.012, rnd.choice(tones))
    for u in (0.02, 2.0): k.box('wall', u, u + 0.11, -0.16, -0.03, -0.4, H + 0.05, 0x7b7067)


def boardsa(k): boards(k, (0xdedbd3, 0xd3cfc6, 0xe3e1da, 0xc9c4ba), seed=3)
def boardsb(k): boards(k, (0xd8d4ca, 0xc5bfb4, 0xe0ddd5, 0xd0cbc2), seed=8)


def adwall(k):
    """4 m of the tall wall behind the first corner's boards (from u 0 to 4): sheets of old plywood on a frame, brown
    with weather, stained from the top."""
    rnd = random.Random(6)
    for i in range(4):
        for j in range(2):
            c = rnd.choice((0xb59b8b, 0xa68c7d, 0xbda598, 0x9b8377)); k.box('wall', i + 0.008, i + 0.992, -0.03 + rnd.uniform(-0.006, 0.006), 0, 0.05 + j * 1.3, 1.34 + j * 1.3, c)
    for u in (0.03, 1.95): k.box('wall', u, u + 0.1, -0.2, -0.03, -0.5, 4.9, 0x6d5a4e); tube(k, [(u + 0.05, -0.15, 2.6), (u + 0.05, -1.6, -0.2)], 0.045, 5, 0x6d5a4e)
    k.box('wall', 0, 4, -0.03, 0.02, 2.66, 2.74, 0x8b7669)


def bannerframe(k):
    """The steel frame of a tall banner, 4.4 m by 5.4: its cloth's face is the game's own picture, on the front."""
    for u in (-2.2, 0, 2.2): k.box('wall', u - 0.05, u + 0.05, -0.12, -0.03, -0.4, 6.4, STEEL)
    for y in (0.95, 3.6, 6.3): k.box('wall', -2.25, 2.25, -0.09, -0.03, y, y + 0.08, STEEL)
    for u in (-2.2, 2.2): tube(k, [(u, -0.1, 4.6), (u, -2.4, -0.2)], 0.045, 5, STEEL)
    k.box('wall', -2.2, 2.2, -0.03, -0.01, 1.0, 6.36, 0xd9d7d2)


def gallery(k):
    """One bay, 4.377 m (from u 0), of the white gallery along the paddock house's track side: posts from the ground, a deck
    at the first floor with its white board parapet and wires over it, a counter below."""
    W = 4.377
    k.box('wall', 0, 0.12, 1.22, 1.34, -0.5, 5.35, 0xe8e8e5)
    k.box('wall', 0, W, 0.02, 1.36, 2.62, 2.8, 0xdfdfdc); k.box('wall', 0, W, 1.34, 1.4, 2.5, 2.86, 0xecece9)                      # the deck and its white edge
    k.box('wall', 0, W, 1.3, 1.36, 3.42, 3.86, 0xecece9); k.box('wall', 0, W, 1.24, 1.42, 3.86, 3.9, 0xd4d4d0)                      # the parapet's board
    k.box('wall', 0, W, 1.25, 1.33, 5.25, 5.37, 0xe8e8e5); k.box('wall', 0, 0.1, 0.0, 1.3, 5.25, 5.35, 0xe8e8e5)
    for y in (4.2, 4.52, 4.86): k.box('slats', 0, W, 1.29, 1.302, y, y + 0.012, 0xb9bdc1)
    k.box('wall', 0.5, W - 0.4, 0.9, 1.3, 1.02, 1.08, 0xe2e2de); k.box('wall', 0.5, W - 0.4, 1.24, 1.3, 0.72, 1.02, 0xd9d9d5)
    k.box('slats', 1.2, 2.9, 0.021, 0.04, 0.95, 2.1, 0x34383e)                                                                        # (the dark opening behind it)
    for u in (0.9, 2.0, 3.2): k.box('wall', u, u + 0.42, 0.45, 0.85, 0.42, 0.47, 0x4b4f55); k.box('wall', u, u + 0.42, 0.41, 0.45, 0.42, 0.92, 0x4b4f55)
    for u in (0.94, 2.04, 3.24):
        for du in (0, 0.34):
            for v in (0.45, 0.82): k.box('slats', u + du - 0.012, u + du + 0.012, v - 0.012, v + 0.012, 0, 0.42, 0x3a3d42)


def whiteboard(k):
    """The great white board at the gallery's end: 5 m by 3.6 on a frame, a ring drawn on it."""
    k.box('wall', -2.5, 2.5, -0.06, 0, 0.25, 3.85, 0xedeeec); k.box('wall', -2.56, 2.56, -0.1, 0.03, 3.85, 3.93, 0xc9cbcb)
    for u in (-2.3, 0, 2.3): k.box('wall', u - 0.05, u + 0.05, -0.16, -0.06, -0.4, 3.9, STEEL); tube(k, [(u, -0.12, 2.9), (u, -1.6, -0.2)], 0.04, 5, STEEL)
    n = 28
    for r0, r1, a0, a1 in ((0.98, 1.06, 0, 28), (0.62, 0.72, 3, 25)):
        for i in range(a0, a1):
            p = lambda r, j: (r * math.cos(2 * math.pi * j / n), 0.006, 2.05 + r * math.sin(2 * math.pi * j / n))
            k.poly('slats', [[p(r0, i), p(r0, i + 1), p(r1, i + 1), p(r1, i)]], 0x5b7fb4, (0, 1, 0))


def cabin(k, u0, u1, y, col=DARKBOX, W=2.44, H=2.75, v0=0.0, front=(), back=(), door=None):
    """A container made into offices: its ribbed sheet, frame, white windows (list of their u) and a door."""
    v1 = v0 + W
    k.box('wall', u0 + 0.05, u1 - 0.05, v0 + 0.05, v1 - 0.05, y + 0.1, y + H - 0.08, col)
    for u in (u0, u1 - 0.14):
        for v in (v0, v1 - 0.14): k.box('wall', u, u + 0.14, v, v + 0.14, y, y + H, 0x353a40)
    for yy in (y, y + H - 0.14):
        for v in (v0, v1 - 0.12): k.box('wall', u0, u1, v, v + 0.12, yy, yy + 0.14, 0x353a40)
        for u in (u0, u1 - 0.12): k.box('wall', u, u + 0.12, v0, v1, yy, yy + 0.14, 0x353a40)
    n = int((u1 - u0) / 0.28)
    for i in range(1, n):
        u = u0 + (u1 - u0) * i / n
        for v, s in ((v1 - 0.04, 1), (v0 + 0.04, -1)): k.poly('slats', [[(u - 0.03, v, y + 0.14), (u + 0.03, v, y + 0.14), (u + 0.03, v, y + H - 0.14), (u - 0.03, v, y + H - 0.14)]], 0x4b525a, (0, s, 0))
    for lst, v, s in ((front, v1 - 0.03, 1), (back, v0 + 0.03, -1)):
        for u, w, a, b in lst:
            k.box('wall', u - w / 2 - 0.07, u + w / 2 + 0.07, min(v, v + s * 0.05), max(v, v + s * 0.05), y + a - 0.07, y + b + 0.07, 0xecedec)
            k.box('slats', u - w / 2, u + w / 2, min(v + s * 0.05, v + s * 0.055), max(v + s * 0.05, v + s * 0.055), y + a, y + b, GLASS)
            k.box('slats', u - 0.02, u + 0.02, min(v + s * 0.055, v + s * 0.062), max(v + s * 0.055, v + s * 0.062), y + a, y + b, 0xecedec)
    if door is not None:
        k.box('wall', door - 0.52, door + 0.52, v1 - 0.03, v1 + 0.02, y + 0.12, y + 2.25, 0xecedec); k.box('slats', door - 0.42, door + 0.42, v1 + 0.02, v1 + 0.03, y + 0.18, y + 2.17, 0x59616a)
        k.box('slats', door + 0.26, door + 0.36, v1 + 0.03, v1 + 0.06, y + 1.1, y + 1.14, STEEL)


def handrail(k, pts, posts=1.5, h=1.05, col=STEEL):
    """A steel railing along points (u, v, y of the floor)."""
    for hh in (h, h * 0.55): tube(k, [(u, v, y + hh) for u, v, y in pts], 0.02 if hh == h else 0.014, 5, col, 'wall' if hh == h else 'slats')
    for (a, b) in zip(pts, pts[1:]):
        l = math.dist(a, b); n = max(1, round(l / posts))
        for i in range(n + 1): t = i / n; u, v, y = (a[c] + (b[c] - a[c]) * t for c in range(3)); tube(k, [(u, v, y), (u, v, y + h)], 0.017, 4, col, 'slats')


def stairs(k, u0, u1, v0, v1, y0, y1, col=STEEL):
    """A straight steel stair climbing along u from (u0, y0) to (u1, y1), its strings, treads and railings."""
    n = max(3, round((y1 - y0) / 0.19)); s = 1 if u1 > u0 else -1
    for i in range(n): u = u0 + (u1 - u0) * i / n; y = y0 + (y1 - y0) * (i + 1) / n; k.box('wall', u, u + s * 0.27, v0 + 0.03, v1 - 0.03, y - 0.035, y, col)
    for v in (v0, v1): k.poly('wall', [[(u0, v, y0 - 0.02), (u1, v, y1 - 0.02), (u1, v, y1 - 0.24), (u0 + s * 0.2, v, y0 - 0.1)]], 0x7e848b, (0, 1 if v == v1 else -1, 0)); k.poly('wall', [[(u0, v, y0 - 0.02), (u1, v, y1 - 0.02), (u1, v, y1 - 0.24), (u0 + s * 0.2, v, y0 - 0.1)]], 0x7e848b, (0, -1 if v == v1 else 1, 0))
    for v in (v0, v1): handrail(k, [(u0, v, y0), (u1, v, y1)], 1.3)


def acunit(k, u, v, y, s=1):
    k.box('wall', u - 0.4, u + 0.4, min(v, v + s * 0.3), max(v, v + s * 0.3), y, y + 0.56, 0xe7e8e7)
    n = 12; k.poly('slats', [[(u - 0.1 + 0.21 * math.cos(6.2832 * i / n), v + s * 0.305, y + 0.28 + 0.21 * math.sin(6.2832 * i / n)) for i in range(n)]], 0x6c7177, (0, s, 0))


def offices(k):
    """The dark container offices by the paddock's end, +v to the track: three below, two over them, a terrace with its
    railing, a steel stair at the left, white windows, the coolers."""
    cabin(k, -4.6, 1.4, 0.2, front=((-3.2, 1.0, 0.95, 2.0), (-0.6, 1.0, 0.95, 2.0)), back=((-2, 1, 1, 2),), door=-1.9)
    cabin(k, 1.44, 4.6, 0.2, front=((2.3, 0.7, 0.95, 2.0), (3.6, 0.7, 0.95, 2.0)))
    cabin(k, -1.6, 4.4, 2.95, front=((0.2, 1.3, 0.7, 2.05), (3.0, 1.3, 0.7, 2.05)), back=((1, 1, 1, 2),), door=1.6)
    cabin(k, -4.6, 4.6, 0.2, v0=-2.48)
    k.box('wall', -4.6, 4.6, -2.4, 2.44, -0.4, 0.2, 0x6e6f70)
    k.box('wall', -4.62, 4.62, -2.5, 2.5, 2.95, 3.01, 0x8b8f93)
    handrail(k, [(-1.7, 2.4, 3.01), (-4.55, 2.4, 3.01), (-4.55, -2.4, 3.01), (4.55, -2.4, 3.01), (4.55, -0.1, 3.01)])
    stairs(k, -8.6, -4.62, 0.2, 1.2, 0.0, 3.0)
    for u, v, y in ((-4.0, 2.42, 0.2), (0.7, 2.42, 0.3), (-0.9, 2.42, 3.2)): acunit(k, u, v, y)
    k.box('wall', -1.6, 4.4, 0, 2.44, 5.7, 5.76, 0x7b8086); tube(k, [(3.9, 0.5, 5.7), (3.9, 0.5, 8.4)], 0.03, 5, STEEL)


def scaffold(k):
    """The stair tower beside race control: four storeys' worth of scaffold tubes, two flights, plank decks, its nets."""
    W, D = 2.6, 1.6
    for u in (0, W):
        for v in (0, D): tube(k, [(u, v, -0.3), (u, v, 7.2)], 0.026, 6, 0xb4b9be)
    for y in (0.3, 2.95, 4.0, 5.65, 6.7):
        for v in (0, D): tube(k, [(0, v, y), (W, v, y)], 0.022, 5, 0xb4b9be)
        for u in (0, W): tube(k, [(u, 0, y), (u, D, y)], 0.022, 5, 0xb4b9be)
    for y in (2.95, 5.65): k.box('wall', 0.0, W, 0.02, 0.8, y, y + 0.05, 0xa89279)
    stairs(k, 0.15, 2.5, 0.85, 1.55, 0.0, 2.98); stairs(k, 2.45, 0.1, 0.85, 1.55, 3.0, 5.68)
    for v in (0, D): tube(k, [(0, v, 0.3), (W, v, 2.95)], 0.018, 4, 0xb4b9be, 'slats'); tube(k, [(W, v, 2.95), (0, v, 5.65)], 0.018, 4, 0xb4b9be, 'slats')


def wfence(k, H):
    """2 m of a high mesh fence's white steel (from u 0 to 2), its foot on whatever it stands on: a post, the top and
    middle rail. The mesh itself is one see-through sheet, the game's."""
    k.box('wall', -0.035, 0.035, -0.035, 0.035, 0, H, 0xe7e8e7); k.box('wall', 0, 2, -0.02, 0.02, H - 0.05, H, 0xe7e8e7)
    k.box('wall', 0, 2, -0.014, 0.014, H * 0.5, H * 0.5 + 0.028, 0xdcdddc)


def fencehi(k): wfence(k, 4.6)
def fencelo(k): wfence(k, 3.2)


def chainfence(k):
    """2 m of the chain-link fence on top of a cut (from u 0 to 2): a thin post, its wires."""
    tube(k, [(0, 0, -0.4), (0, 0, 1.75)], 0.024, 5, 0x8f959a)
    for y in (0.08, 0.9, 1.72): k.box('slats', 0, 2, -0.006, 0.006, y, y + 0.012, 0x9ba0a5)


def deck_frame():
    """The bridge as the game has it: the deck's line and heights (public/data/hml/vectors.json, out of tools/fin/ahvenisto-bridge.py),
    the ground of its map square, the lower road's edges."""
    H = os.path.join(OUT, '..'); V = json.load(open(os.path.join(H, 'vectors.json'))); S = json.load(open(os.path.join(OUT, '../../../../src/world/hml/ahvenisto-shape.json')))
    d = next(q for q in V['decks'] if q.get('n') == 'Ahvenisto'); P = d['pts']; n = len(P); O = P[n // 2]
    m = json.load(open(os.path.join(H, 'meta.json'))); size, g0 = m['sector']['size'], m['sector']['grid0']; i, j = int((O[0] - g0) // size), int((O[1] - g0) // size)
    raw = gzip.decompress(open(os.path.join(H, 'sec', f'{i}_{j}.kvs'), 'rb').read()); hn = struct.unpack('<I', raw[4:8])[0]; q, off = m['height']['scale'], m['height']['offset']; res = size / (hn - 1)
    node = lambda a, b: struct.unpack_from('<H', raw, 32 + 2 * (b * hn + a))[0] * q + off

    def ground(x, z):
        u, v = (x - g0 - i * size) / res, (z - g0 - j * size) / res; a, b = int(u), int(v); f, g = u - a, v - b
        return (node(a, b) * (1 - f) + node(a + 1, b) * f) * (1 - g) + (node(a, b + 1) * (1 - f) + node(a + 1, b + 1) * f) * g
    cum = [0.0]
    for a, b in zip(P, P[1:]): cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))

    def at(t, o):                                    # t m along the deck, o m to its side (over 0 the first height's): x, z and the deck's top
        k = max(0, min(n - 2, next((k for k in range(n - 1) if cum[k + 1] >= t), n - 2))); a, b = P[k], P[k + 1]; l = cum[k + 1] - cum[k]; f = (t - cum[k]) / l
        dx, dz = (b[0] - a[0]) / l, (b[1] - a[1]) / l; g = (d['hw'] - o) / (2 * d['hw'])
        return a[0] + dx * f * l - dz * o, a[1] + dz * f * l + dx * o, (a[2] + (a[3] - a[2]) * g) * (1 - f) + (b[2] + (b[3] - b[2]) * g) * f

    def over(o, side):                               # where the deck's line at o crosses the lower road's edge, m along it
        E, best = S['L' if side < 0 else 'R'], (9e9, 0)
        for s in range(S['lower'] - 12, S['lower'] + 12):
            a, b = E[s], E[s + 1]
            for h in range(8):
                x, z = a[0] + (b[0] - a[0]) * h / 8, a[1] + (b[1] - a[1]) * h / 8
                for t in range(0, 4 * int(cum[-1])): p = at(t / 4, o); r = math.hypot(p[0] - x, p[1] - z); best = min(best, (r, t / 4))
        return best[1]
    return d['hw'], cum[-1], at, over, ground, (O[0], O[1], round(S['y'][S['lower']], 2))


FRAME = None


def bridge(k):
    """The bridge over the lower road, whole, in the map's own directions (u along x, v along z) from its deck's middle and the
    lower road's height: a pale edge beam each side, a wide flat girder set back under it, low abutments at the tops of the two
    slopes, and what carries it: four slanted blades, two a side, their feet behind the rails, their heads in over the road;
    a drain's pipe and its stay (how it stands: Martin's in-car recording, September 2026)."""
    global FRAME
    hw, LEN, at, over, ground, O = FRAME = deck_frame()
    p3 = lambda t, o, dy: (lambda q: (q[0] - O[0], q[1] - O[1], q[2] + dy - O[2]))(at(t, o))
    rnd = random.Random(7); EDGE, GIRD, SOFF, BUTT = 0xb7b2aa, 0x98928a, 0x827c75, 0xa39d95
    tone = lambda c, f: sum(min(255, int(((c >> s) & 255) * f)) << s for s in (16, 8, 0))
    # ---- the cross-section, from the deck's lip round under it: (o, metres over the deck's top), its colour; one side, then the other mirrored
    half = [(hw - 0.17, 0.0, EDGE), (hw - 0.17, 0.07, EDGE), (hw + 0.05, 0.07, EDGE), (hw + 0.05, -0.2, EDGE), (hw + 0.05, -0.44, tone(EDGE, 0.93)), (hw - 0.22, -0.44, SOFF), (hw - 0.86, -0.4, GIRD), (hw - 1.02, -0.66, GIRD), (hw - 1.16, -0.93, SOFF)]
    ring = half + [(1.4, -0.95, SOFF), (-1.4, -0.95, SOFF)] + [(-o, y, c) for o, y, _ in half[::-1] for c in (0,)]
    cols = [c for _, _, c in half] + [SOFF, SOFF] + [c for _, _, c in half[-2::-1]] + [EDGE]
    n = round(LEN / 1.5); T = [LEN * i / n for i in range(n + 1)]
    for a, b in zip(T, T[1:]):
        f = 0.95 + 0.09 * rnd.random()
        for (o0, y0, _), (o1, y1, _), c in zip(ring, ring[1:], cols):
            out = (o1 - o0, y1 - y0); e = p3((a + b) / 2, 1, 0); w = p3((a + b) / 2, -1, 0); ux, uz = (e[0] - w[0]) / 2, (e[1] - w[1]) / 2
            nx, ny = out[1], -out[0]                 # (the ring runs round the outside: this is its way out)
            k.poly('wall', [[p3(a, o0, y0), p3(b, o0, y0), p3(b, o1, y1), p3(a, o1, y1)]], tone(c, f if c == EDGE else 0.97 + 0.05 * rnd.random()), (-nx * ux, -nx * uz, -ny))
    for t, s in ((0, -1), (LEN, 1)):                 # its two ends, buried in the road's bank
        e, w = p3(t, 1, 0), p3(t - s, 1, 0)
        for o in (hw + 0.05, -hw - 0.05): k.poly('wall', [[p3(t, o, 0.07), p3(t, o - math.copysign(0.5, o), 0.07), p3(t, o - math.copysign(0.5, o), -0.44), p3(t, o, -0.44)]], EDGE, (e[0] - w[0], e[1] - w[1], 0))

    def block(t0, t1, o0, o1, top, foot, c):         # a box in the deck's own frame: its top a height under the deck, its foot over the lower road
        q = [(t0, o0), (t1, o0), (t1, o1), (t0, o1)]; hi = [p3(*c_, top) for c_ in q]; lo = [(x, z, foot) for x, z, _ in hi]
        m = [sum(x[i] for x in hi) / 4 for i in range(2)]
        for i in range(4):
            a, b = i, (i + 1) % 4; e = ((hi[a][0] + hi[b][0]) / 2 - m[0], (hi[a][1] + hi[b][1]) / 2 - m[1], 0)
            k.poly('wall', [[lo[a], lo[b], hi[b], hi[a]]], c, e)
        k.poly('wall', [hi], c, (0, 0, 1))
    low = lambda t, s: min(ground(*at(t - s * d, o)[:2]) for o in (-5, -4.4, 0, 4.4, 5) for d in (0, 0.5)) - O[2] - 0.7
    # ---- the abutments: a sill across under the girder where the slope comes up to it, a short wing along each side
    for t, s in ((2.7, -1), (LEN - 2.1, 1)):
        block(t, t + s * 0.5, -hw + 0.7, hw - 0.7, -0.9, low(t, s), BUTT)
        for o in (-1, 1): block(t - s * 0.25, t + s * 1.9, o * (hw - 0.72), o * (hw - 0.36), -0.42, low(t, s), tone(BUTT, 1.05))
    # ---- the slanted blades: a side of the road each, one under each edge of the girder. Their heads in the soffit `head` m
    # past the road's edge along the deck, leaning out from there down to the ground behind the rail
    LEAN, W0, W1, T0, T1 = 0.82, 0.38, 0.52, 0.15, 0.2; feet = []
    for side, s, head in ((-1, 1, 1.3), (1, -1, 0.7)):
        for o in (-3.35, 3.35):
            t0 = over(o, side) + s * head; top = at(t0, o)[2] - 0.9; h = 0.0
            while top - h > ground(*at(t0 + s * LEAN * h, o)[:2]): h += 0.05
            foot = t0 + s * LEAN * h; H = h + 0.7; m = 5
            def pt(f, e, w):                         # f down the blade, e and w to its faces and its sides
                t = t0 + s * (LEAN * H * f + e * (T1 + (T0 - T1) * f) / math.cos(math.atan(LEAN))); x, z, _ = at(t, o + w * (W1 + (W0 - W1) * f)); return (x - O[0], z - O[1], top - H * f - O[2])
            a, b = at(t0, o), at(t0 + s, o); fx, fz = b[0] - a[0], b[1] - a[1]
            for i in range(m):
                f0, f1 = i / m, (i + 1) / m
                k.poly('wall', [[pt(f0, 1, -1), pt(f0, 1, 1), pt(f1, 1, 1), pt(f1, 1, -1)]], tone(EDGE, 0.98), (fx, fz, 0.8))
                k.poly('wall', [[pt(f0, -1, -1), pt(f0, -1, 1), pt(f1, -1, 1), pt(f1, -1, -1)]], tone(GIRD, 0.96), (-fx, -fz, -0.8))
                for w in (-1, 1): c = at(t0, o + w); k.poly('wall', [[pt(f0, -1, w), pt(f0, 1, w), pt(f1, 1, w), pt(f1, -1, w)]], tone(EDGE, 0.92), (c[0] - a[0], c[1] - a[1], 0))
            c = at(foot - s * 0.5, o); feet.append([round(c[0], 2), round(c[1], 2), round(math.atan2(fz, fx), 3)])
            g = ground(*at(foot, o)[:2]) - O[2]; block(foot - 0.5, foot + 0.5, o - 0.62, o + 0.62, 0, g - 0.6, BUTT)
            # (its foot's block just out of the ground: the block's top was the deck's, so it is let down there)
            for i in range(5): kind, geo, c, *r = k.parts['wall'][-5 + i]; k.parts['wall'][-5 + i] = (kind, [[(u, v, g + 0.14 if y > g else y) for u, v, y in q] for q in geo], c, *r)
    # ---- the drain by the driver's left: a dark pipe down from the deck and its stay
    t = over(1.2, -1) + 4.6; x, z, y = at(t, 1.2); g = ground(x, z)
    tube(k, [(x - O[0], z - O[1], g - 0.4 - O[2]), (x - O[0], z - O[1], y - 0.9 - O[2])], 0.06, 6, 0x4a443f)
    t = over(-1.6, -1) + 3.9; a, b = at(t, -1.6), at(t - 2.4, -1.6); tube(k, [(a[0] - O[0], a[1] - O[1], ground(a[0], a[1]) - 0.3 - O[2]), (b[0] - O[0], b[1] - O[1], b[2] - 0.9 - O[2])], 0.035, 5, 0x4a443f)
    # ---- what a car down there meets of it (src/world/hml/ahvenisto.js, as piers, which let a car on the deck by): the blades' feet
    # [x, z, the way along the deck], and up each slope the line where the girder comes under STOP m over it
    STOP, stops = 1.9, []
    for s in (1, -1):
        row = []
        for o in [-hw + hw * i / 5 for i in range(11)]:
            t = LEN / 2
            while 0 < t < LEN and at(t, o)[2] - 0.95 - ground(*at(t, o)[:2]) > STOP: t += s * 0.1
            row.append([round(v, 2) for v in at(t, o)[:2]])
        stops.append(row)
    FRAME = (*FRAME, {'at': [O[0], O[1], O[2]], 'feet': feet, 'stops': stops})


def bridge_ground():
    """The map's ground round it, for its contact shade alone."""
    hw, LEN, at, over, ground, O = FRAME[:6]; verts, faces, n = [], [], 27
    x0, z0 = O[0] - 26, O[1] - 26
    for j in range(n):
        for i in range(n): x, z = x0 + 2 * i, z0 + 2 * j; verts.append((x - O[0], -(z - O[1]), ground(x, z) - O[2] - 0.01))
    for j in range(n - 1):
        for i in range(n - 1):
            x, z = x0 + 2 * i + 1, z0 + 2 * j + 1
            if abs(ground(x, z) - O[2]) < 5: faces.append((j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i))
    me = bpy.data.meshes.new('bridge-ground'); me.from_pydata(verts, [], faces); ob = bpy.data.objects.new('bridge-ground', me); bpy.context.scene.collection.objects.link(ob)
    return ob


def flare(k):
    """A rail's flared end, 4 m (from u 0, bending away to -v): two tiers of beam on their posts."""
    pts = [(4.0 * i / 8, -1.5 * (i / 8) ** 2.4) for i in range(9)]
    for y in (0.3, 0.72):
        for i, ((u0, v0), (u1, v1)) in enumerate(zip(pts, pts[1:])):
            for (ya, da), (yb, db) in zip([(0, 0.0), (0.09, 0.05), (0.16, 0.0), (0.23, 0.05), (0.32, 0.0)], [(0.09, 0.05), (0.16, 0.0), (0.23, 0.05), (0.32, 0.0)]):
                k.poly('wall', [[(u0, v0 + da, y + ya), (u1, v1 + da, y + ya), (u1, v1 + db, y + yb), (u0, v0 + db, y + yb)]], A if i < 4 else B2, (0, 1, 0))
                k.poly('wall', [[(u0, v0 + da - 0.012, y + ya), (u1, v1 + da - 0.012, y + ya), (u1, v1 + db - 0.012, y + yb), (u0, v0 + db - 0.012, y + yb)]], 0x9a9fa5, (0, -1, 0))
    for i in (0, 4, 8): u, v = pts[i]; k.box('wall', u - 0.05, u + 0.05, v - 0.16, v - 0.03, -0.4, 1.06, 0x868c93)


def hut(k):
    """A small white cabin on skids, 3 m by 2.2: a marshal's or a timekeeper's shelter."""
    k.box('wall', -1.5, 1.5, -1.1, 1.1, 0.18, 2.4, 0xe2e2de); k.box('wall', -1.62, 1.62, -1.22, 1.22, 2.4, 2.5, 0x8d9094)
    for v in (-0.8, 0.8): k.box('wall', -1.5, 1.5, v - 0.08, v + 0.08, 0, 0.18, 0x6d5a4e)
    k.box('wall', -0.9, 0.5, 1.1, 1.13, 1.1, 1.95, 0xf0f0ee); k.box('slats', -0.84, 0.44, 1.13, 1.135, 1.16, 1.89, GLASS)
    k.box('wall', 1.5, 1.53, -0.6, 0.2, 0.25, 2.2, 0xcfd2d2); k.box('slats', 1.53, 1.56, 0.0, 0.08, 1.15, 1.2, DARK)


def boardlegs(k):
    """A trackside board's back and its two legs, 1 m by 1 (its face is the game's picture on +v)."""
    k.box('wall', -0.52, 0.52, -0.04, 0, 0.78, 1.82, 0xb9bdc0)
    for u in (-0.4, 0.4): k.box('wall', u - 0.03, u + 0.03, -0.09, -0.04, -0.3, 1.8, 0x868c93)


UNITS = [tent3, tent6, tent8, van, camper, boxtrailer, flattrailer, saloon, kitpile, table, chair, stall, toilet, mast, pole, feather, piperail, plastic,
         rock1, rock2, rock3, snag, swan,
         mframe, barrel, container, tpole, tyrebale, tyresloose, tarpa, tarpb, tarpc, tarpd, tauta, tautb, tautc, tautd, tarpend, tarprail, bluetyres, screea, screeb, screec, roots, boardsa, boardsb, adwall,
         bannerframe, gallery, whiteboard, offices, scaffold, fencehi, fencelo, chainfence, flare, hut, boardlegs, skip, bridge]
STEP = 14.0


def main(every=UNITS, file='life', STEP=STEP):
    # (the drift day's things are a file of their own, made the same way: driftday.py)
    only = arg('--only', '').split(',') if '--only' in args else None
    units = [u for u in every if not only or u.__name__ in only]
    samples = int(arg('--samples', '32'))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.seed = 42
    sc.world = bpy.data.worlds.new('w'); sc.world.light_settings.distance = 1.4
    made, cloth = [], {}
    for i, fn in enumerate(units):
        k = Kit(); fn(k); obs = []
        for kind in ('wall', 'metal', 'slats'):
            if not k.parts[kind]: continue
            ob = B.make_object(f'{fn.__name__}-{kind}', k.parts[kind], -1.0 if fn is swan else -9.0 if fn is bridge else 0.0); ob.location = (i * STEP + (80 if fn is bridge else 0), 0, 0); obs.append((kind, ob))
        if fn is bridge: bridge_ground().location = obs[0][1].location
        made.append((fn.__name__, obs)); cloth[fn.__name__] = getattr(k, 'cloth', None)
    bpy.ops.mesh.primitive_plane_add(size=STEP * len(units) + 40, location=(STEP * len(units) / 2, 0, -0.002))
    ground = bpy.context.active_object
    # the shade into the corners' own colours
    solid = [ob for _, l in made for kind, ob in l if kind != 'slats']
    for ob in solid:
        ob.data.color_attributes.new('ao', 'FLOAT_COLOR', 'CORNER'); ob.data.color_attributes.active_color = ob.data.color_attributes['ao']
        ob.data.materials.append(bpy.data.materials.get('m') or bpy.data.materials.new('m'))
    bpy.ops.object.select_all(action='DESELECT')
    for ob in solid: ob.select_set(True)
    bpy.context.view_layer.objects.active = solid[0]
    sc.render.bake.target = 'VERTEX_COLORS'
    bpy.ops.object.bake(type='AO')
    out = bytearray(struct.pack('<I', len(made))); tris = {}
    for name, l in made:
        verts, index = {}, []            # (corners at one place with one normal and one own colour are one corner, its shade their mean)
        for kind, ob in l:
            me = ob.data; me.calc_loop_triangles(); col = me.color_attributes['col'].data; ao = me.color_attributes['ao'].data if kind != 'slats' else None
            for t in me.loop_triangles:
                for li in t.loops:
                    n, p, c = me.corner_normals[li].vector, me.vertices[me.loops[li].vertex_index].co, col[li].color
                    first = c[0] > 0.99 and c[1] < 0.01 and c[2] > 0.99; second = c[1] > 0.99 and c[0] < 0.01 and c[2] < 0.01
                    # (the shade softened: a corner stands for all the face round it)
                    f = 1.0 if ao is None else 0.42 + 0.58 * min(1, ao[li].color[0]) ** 0.8
                    own = cloth[name] and first and cloth[name].get((round(p.x, 4), round(p.y, 4), round(p.z, 4)))
                    if own: n = own[0]; f *= own[1]                      # (a sheet's own folds: the whole cloth's, not the thinned one's)
                    rgb = (255.0,) * 3 if first or second else tuple(round((v * 12.92 if v < 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055) * 255) for v in c[:3])
                    key = (round(p.x * 200), round(p.z * 200), round(-p.y * 200), round(n.x * 20), round(n.z * 20), round(-n.y * 20), rgb, 0 if first else 128 if second else 255)
                    at = verts.get(key)
                    if at is None: at = verts[key] = [len(verts), (round(n.x * 127), round(n.z * 127), round(-n.y * 127)), 0.0, 0]
                    at[2] += f; at[3] += 1; index.append(at[0])
        tris[name] = [len(index) // 3, len(verts)]
        nm = name.encode(); out += struct.pack('<B', len(nm)) + nm + struct.pack('<II', len(verts), len(index))
        for (u, y, v, _, _, _, rgb, slot), (_, n, f, m) in verts.items():
            out += struct.pack('<hhhh bbbb BBBB', u, y, v, 0, *n, 0, *(min(255, max(0, round(q * f / m))) for q in rgb), slot)
        out += struct.pack(f'<{len(index)}H', *index)
    print(tris, len(out))
    if '--look' in args:
        look(sc, made, ground, arg('--look', ''))
    if only: return
    open(os.path.join(OUT, file + '.bin'), 'wb').write(out)
    if FRAME: json.dump(FRAME[6], open(os.path.join(OUT, '../../../../src/world/hml/ahvenisto-bridge.json'), 'w'), separators=(',', ':'))
    man = json.load(open(os.path.join(OUT, 'manifest.json')))
    man[file] = {'units': tris, 'bin': len(out), 'hash': hashlib.sha1(bytes(out)).hexdigest()[:12]}
    json.dump(man, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1)


def look(sc, made, ground, path):
    """All of them on one picture, to look at."""
    paint = [0x4f74b0, 0xb8443f, 0xd9d6cf, 0x3f7f86, 0xc98a3a]
    m = bpy.data.materials.new('look'); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'show'; nt.links.new(at.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.8
    cols, gap = 8, 0
    for i, (name, l) in enumerate(made):
        small = max(max(abs(v.co.x), abs(v.co.y), v.co.z * 0.7) for _, ob in l for v in ob.data.vertices) < 2.2
        for kind, ob in l:
            me = ob.data; sh = me.color_attributes.new('show', 'FLOAT_COLOR', 'CORNER'); col = me.color_attributes['col'].data; ao = me.color_attributes['ao'].data if kind != 'slats' else None
            pc = [((paint[i % 5] >> s) & 255) / 255 for s in (16, 8, 0)]; pd = [0.2, 0.22, 0.28]
            for j, c in enumerate(col):
                c = c.color; q = pc if (c[0] > 0.99 and c[1] < 0.01 and c[2] > 0.99) else pd if (c[1] > 0.99 and c[0] < 0.01) else [1.055 * max(v, 0.0031308) ** (1 / 2.4) - 0.055 for v in c[:3]]
                f = 1 if ao is None else 0.42 + 0.58 * min(1, ao[j].color[0]) ** 0.8
                sh.data[j].color = (*[(v * f) ** 2.2 for v in q], 1)
            me.materials.clear(); me.materials.append(m)
            s = 3.0 if small else 1.0
            ob.scale = (s, s, s); ob.location = ((i % cols) * 9, -(i // cols) * 9, 0); ob.rotation_euler = (0, 0, math.radians(205))
    rows = (len(made) - 1) // cols + 1
    ground.location = (31, -15, -0.01)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(-40))); bpy.context.object.data.energy = 3.2
    sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.8, 0.95, 1); sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.7
    bpy.ops.object.camera_add(location=(31.5, -(rows - 1) * 9 / 2 - 60, 42)); cam = bpy.context.object; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 76
    from mathutils import Vector
    cam.rotation_euler = (Vector((31.5, -(rows - 1) * 9 / 2, 1.5)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam
    sc.render.resolution_x = 2000; sc.render.resolution_y = int(2000 * (rows * 9 * 0.72 + 6) / 76); sc.cycles.samples = 12; sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__': main()
