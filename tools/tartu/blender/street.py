"""Tartu's street furniture made in Blender (Martin, 22 Dec 2026: "review all the elements that have been created by hand
earlier, and use blender to convert these. essentially all of it. start with the toomemägi lap and then continue over all
tartu map"). The kinds of src/world/props.js that stand all over the map: until now a few boxes and tubes each.

    /path/to/python-with-bpy tools/tartu/blender/street.py [--samples 48] [--only light,sign]

(bpy 5.3 from PyPI runs Blender headless: `pip install bpy==5.3.1` in a Python 3.13 venv; 5 s.) Every kind stands in
props.js's own frame: x across, y up from the ground, +v forward (towards the road for a lamp, the way a sign faces), and
takes the room its plain shape took, so what lights it (props.js GLOW), its sign's plate and what a car meets stay where
they are. A pole-like kind is two pieces, its shaft and the rest, because a pole snaps: the broken stretch of a shaft is
props.js's own, the rest goes with the top. (kit.py beside this makes the pieces the hand-made places share the same way.)
Contact shade is baked into the corners' colours (0.6 m of ambient occlusion, the ground under it), so there is no picture:
one file, public/data/tartu/bake/street.bin = a line of JSON (units, pieces, where each lies) padded to 4 bytes, then the
corners (Int16 x y z at 1/2000 m, Int8 normal, Uint8 sRGB colour: 12 bytes) and the triangles (Uint16). Seeded: the same
input gives the same file. The game's side is src/world/streetforms.js.
"""
import hashlib
import json
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'fin', 'blender'))
import bpy                                        # noqa: E402
import numpy as np                                # noqa: E402
from build import Kit, make_object                # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(ROOT, 'public', 'data', 'tartu', 'bake')
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SAMPLES = int(args[args.index('--samples') + 1]) if '--samples' in args else 48
ONLY = args[args.index('--only') + 1].split(',') if '--only' in args else None

GALV, GALVD, DARK, HEAD = 0xa9adb5, 0x8d9199, 0x55525e, 0x7c8089
IRON, WOOD, TAR = 0x2b2a31, 0x64503f, 0x3d322c


# ------------------------------------------------------------------ shapes (u across, v forward, y up)
def turned(k, prof, n, col, cu=0.0, cv=0.0, turn=0.0, to='body', axis='y'):
    """A round thing: prof is (radius, along) from one end to the other; smooth across and along gentle bends, an edge
    where the outline turns by over 35 degrees. axis y stands up, u and v lie (cu, cv are then the other two: v or u, y)."""
    def P(r, h, a):
        c, s = r * math.cos(a), r * math.sin(a)
        return {'y': (cu + c, cv + s, h), 'v': (cu + c, h, cv + s), 'u': (h, cu + c, cv + s)}[axis]
    # (a long stretch gets a ring 0.2 m from each end, so the shade baked where it meets something stays there)
    full = [prof[0]]
    for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
        L = math.hypot(r1 - r0, h1 - h0)
        if L > 0.9: full += [(r0 + (r1 - r0) * t, h0 + (h1 - h0) * t) for t in (0.2 / L, 1 - 0.2 / L)]
        full.append((r1, h1))
    prof = full
    runs, run = [], [prof[0], prof[1]]
    for j in range(2, len(prof)):
        a = math.atan2(prof[j - 1][1] - prof[j - 2][1], prof[j - 1][0] - prof[j - 2][0])
        b = math.atan2(prof[j][1] - prof[j - 1][1], prof[j][0] - prof[j - 1][0])
        d = abs((b - a + math.pi) % (2 * math.pi) - math.pi)
        if d > math.radians(35):
            runs.append(run); run = [prof[j - 1]]
        run.append(prof[j])
    runs.append(run)
    for run in runs:
        verts = [P(r, h, 2 * math.pi * i / n + turn) for r, h in run for i in range(n)]
        faces, outs = [], []
        for j in range(len(run) - 1):
            dr, dh = run[j + 1][0] - run[j][0], run[j + 1][1] - run[j][1]
            sg = 1 if prof[-1][1] >= prof[0][1] else -1
            for i in range(n):
                a = 2 * math.pi * (i + 0.5) / n + turn
                o = (math.cos(a) * dh * sg, math.sin(a) * dh * sg, -dr * sg)
                faces.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
                outs.append({'y': o, 'v': (o[0], o[2], o[1]), 'u': (o[2], o[0], o[1])}[axis])
        # (a point at an end is one corner, not n on one another)
        k.parts[to].append(('smooth', weld(verts, faces, outs), col))


def weld(verts, faces, outs):
    at, new, idx = {}, [], []
    for p in verts:
        key = tuple(round(x, 5) for x in p)
        if key not in at: at[key] = len(new); new.append(p)
        idx.append(at[key])
    fs, os_ = [], []
    for f, o in zip(faces, outs):
        g = []
        for i in f:
            if idx[i] not in g: g.append(idx[i])
        if len(g) > 2: fs.append(tuple(g)); os_.append(o)
    return new, fs, os_


def pipe(k, path, r, n, col, to='body', ends=False):
    """A pipe along points (u, v, y); r one radius or one a point."""
    rs = r if isinstance(r, (list, tuple)) else [r] * len(path)
    verts, faces, outs = [], [], []
    up0 = None
    for j, p in enumerate(path):
        a, b = path[max(0, j - 1)], path[min(len(path) - 1, j + 1)]
        t = np.array(b, float) - np.array(a, float); t /= np.linalg.norm(t) or 1
        if up0 is None: up0 = np.array((0, 0, 1.0)) if abs(t[2]) < 0.8 else np.array((1.0, 0, 0))
        s = np.cross(t, up0); s /= np.linalg.norm(s) or 1
        w = np.cross(s, t); up0 = w
        for i in range(n):
            q = 2 * math.pi * (i + 0.5) / n
            verts.append(tuple(np.array(p) + rs[j] * (math.cos(q) * s + math.sin(q) * w)))
    for j in range(len(path) - 1):
        m0 = (np.array(path[j]) + np.array(path[j + 1])) / 2
        for i in range(n):
            f = (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
            faces.append(f); outs.append(tuple(np.mean([verts[x] for x in f], axis=0) - m0))
    k.parts[to].append(('smooth', (verts, faces, outs), col))
    if ends:
        for j, g in ((0, -1), (len(path) - 1, 1)):
            d = (np.array(path[1]) - np.array(path[0])) if j == 0 else (np.array(path[-1]) - np.array(path[-2]))
            poly(k, [verts[j * n + i] for i in range(n)], col, tuple(d * g), to)


def poly(k, pts, col, out, to='body'):
    """A flat face, fanned."""
    k.parts[to].append(('quads', [[pts[0], pts[i], pts[i + 1]] for i in range(1, len(pts) - 1)], col, out))


def loft(k, secs, col, to='body', c=0.02, caps=(True, True), axis='v'):
    """A body through sections (along, half width, y0, y1), each a rectangle with its corners cut by c."""
    def ring(a, hw, y0, y1, cc):
        q = [(-hw + cc, y0), (hw - cc, y0), (hw, y0 + cc), (hw, y1 - cc), (hw - cc, y1), (-hw + cc, y1), (-hw, y1 - cc), (-hw, y0 + cc)]
        return [(u, a, y) if axis == 'v' else (a, u, y) for u, y in q]
    rings = [ring(s[0], s[1], s[2], s[3], s[4] if len(s) > 4 else c) for s in secs]
    for j in range(len(rings) - 1):
        A, B = rings[j], rings[j + 1]
        ma, mb = np.mean(A, axis=0), np.mean(B, axis=0)
        for i in range(8):
            q = [A[i], A[(i + 1) % 8], B[(i + 1) % 8], B[i]]
            k.parts[to].append(('quads', [q], col, tuple(np.mean(q, axis=0) - (ma + mb) / 2)))
    d = 1 if secs[-1][0] > secs[0][0] else -1
    ax = (lambda g: (0, g, 0)) if axis == 'v' else (lambda g: (g, 0, 0))
    if caps[0]: poly(k, rings[0], col, ax(-d), to)
    if caps[1]: poly(k, rings[-1], col, ax(d), to)


def bar(k, u0, u1, v0, v1, y0, y1, col, c=0.008, to='body', along='u'):
    """A plank or a bar with its long edges eased."""
    if along == 'u':
        q = [(v0 + c, y0), (v1 - c, y0), (v1, y0 + c), (v1, y1 - c), (v1 - c, y1), (v0 + c, y1), (v0, y1 - c), (v0, y0 + c)]
        A, B = [(u0, v, y) for v, y in q], [(u1, v, y) for v, y in q]
        e = (1, 0, 0)
    elif along == 'v':
        q = [(u0 + c, y0), (u1 - c, y0), (u1, y0 + c), (u1, y1 - c), (u1 - c, y1), (u0 + c, y1), (u0, y1 - c), (u0, y0 + c)]
        A, B = [(u, v0, y) for u, y in q], [(u, v1, y) for u, y in q]
        e = (0, 1, 0)
    else:
        q = [(u0 + c, v0), (u1 - c, v0), (u1, v0 + c), (u1, v1 - c), (u1 - c, v1), (u0 + c, v1), (u0, v1 - c), (u0, v0 + c)]
        A, B = [(u, v, y0) for u, v in q], [(u, v, y1) for u, v in q]
        e = (0, 0, 1)
    m = (np.mean(A, axis=0) + np.mean(B, axis=0)) / 2
    for i in range(8):
        f = [A[i], A[(i + 1) % 8], B[(i + 1) % 8], B[i]]
        k.parts[to].append(('quads', [f], col, tuple((np.mean(f, axis=0) - m) * (1 - np.array(e)))))
    poly(k, A, col, tuple(-x for x in e), to); poly(k, B, col, e, to)


def strip(k, path, w, u0, u1, col, to='body'):
    """A flat iron bent along points (v, y), w broad in its plane, u0 to u1 thick: a bench's cast side."""
    P = [np.array(p, float) for p in path]
    L, R = [], []
    for j, p in enumerate(P):
        t = P[min(len(P) - 1, j + 1)] - P[max(0, j - 1)]; t /= np.linalg.norm(t) or 1
        nn = np.array((-t[1], t[0])); ww = w[j] if isinstance(w, (list, tuple)) else w
        L.append(p + nn * ww / 2); R.append(p - nn * ww / 2)
    for j in range(len(P) - 1):
        a, b, c, d = L[j], L[j + 1], R[j + 1], R[j]
        for u, s in ((u0, -1), (u1, 1)):
            k.parts[to].append(('quads', [[(u, *a), (u, *b), (u, *c), (u, *d)]], col, (s, 0, 0)))
        m = (a + b + c + d) / 4
        for p, q in ((a, b), (c, d)):
            o = (p + q) / 2 - m
            k.parts[to].append(('quads', [[(u0, *p), (u1, *p), (u1, *q), (u0, *q)]], col, (0, o[0], o[1])))
    for p, q, o in ((L[0], R[0], P[0] - P[1]), (L[-1], R[-1], P[-1] - P[-2])):
        k.parts[to].append(('quads', [[(u0, *p), (u1, *p), (u1, *q), (u0, *q)]], col, (0, o[0], o[1])))


def bolts(k, r, y, n=4, col=0x6d7078, to='shaft'):
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        turned(k, [(0.014, y), (0.014, y + 0.022), (0.0001, y + 0.024)], 5, col, r * math.cos(a), r * math.sin(a), to=to)


# ------------------------------------------------------------------ the kinds
def steel_pole(k, r, h, col, n=10, door=True, foot=True):
    """A lamp's steel post: a foot plate with its bolts, a wider lower tube with its little door, the tube above it
    drawn in, tapering to the 0.8 of its foot that props.js gives it."""
    top = r * 0.8
    if foot:
        k.box('shaft', -r * 1.75, r * 1.75, -r * 1.75, r * 1.75, -0.2, 0.025, 0x7b7d84)
        bolts(k, r * 2.0, 0.025)
    if door:
        w = r * 1.12
        turned(k, [(w * 1.05, -0.1), (w * 1.05, 0.05), (w, 0.09), (w, 0.45), (w, 1.25), (r * 0.95, 1.34), (r * 0.9, h * 0.45), (top, h)], n, col, to='shaft')
        loft(k, [(-w * 0.99, 0.045, 0.52, 0.92, 0.012), (-w * 1.09, 0.045, 0.52, 0.92, 0.012)], shade(col, 0.86), to='shaft', caps=(False, True))
        k.box('shaft', -0.008, 0.008, -w * 1.13, -w * 1.05, 0.84, 0.86, 0x3a3b40)
    else:
        turned(k, [(r, -0.1), (r, 0.3), (r * 0.9, h * 0.5), (top, h)], n, col, to='shaft')


def shade(hexv, f):
    return sum(min(255, max(0, round(((hexv >> s) & 255) * f))) << s for s in (16, 8, 0))


def led_head(k, v0, v1, hw, y, col, t=0.1):
    """A flat street light's head from v0 (at the arm) to v1, its glowing underside at y: a neck, a body thickest behind
    the middle, ribs along its back. (y is the top of props.js's lit box, which hangs under it as the lamp's glass: seen
    from far down the street that lit strip is the lamp.)"""
    L = v1 - v0
    loft(k, [(v0 - 0.1, 0.045, y + 0.03, y + 0.03 + 0.09), (v0 + 0.06, 0.07, y + 0.012, y + 0.04 + t * 0.9), (v0 + 0.16, hw * 0.96, y, y + 0.04 + t, 0.03),
             (v0 + L * 0.62, hw, y, y + 0.03 + t * 0.85, 0.03), (v1 - 0.05, hw * 0.86, y, y + 0.02 + t * 0.45, 0.022), (v1, hw * 0.66, y + 0.008, y + 0.02 + t * 0.25, 0.012)], col)
    for i in range(5):
        u = (i - 2) * hw * 0.32
        k.box('body', u - 0.006, u + 0.006, v0 + 0.2, v0 + L * 0.6, y + 0.02 + t * 0.8, y + 0.062 + t, shade(col, 0.9))


def light(k):
    steel_pole(k, 0.09, 8.2, DARK)
    turned(k, [(0.084, 7.86), (0.084, 8.2), (0.06, 8.25), (0.0001, 8.26)], 10, DARK)
    pipe(k, [(0, 0.03, 7.98), (0, 0.22, 8.09), (0, 0.6, 8.155), (0, 1.36, 8.165)], [0.044, 0.042, 0.038, 0.034], 8, DARK)
    led_head(k, 1.4, 2.13, 0.165, 8.02, 0x3f3d48)
    k.box('body', -0.03, 0.03, 0.05, 0.11, 7.9, 8.0, shade(DARK, 0.85))


def wood_pole(k):
    """A wooden pole of the overhead lines: tarred foot, checks down the grain, a tin cap, a cross-arm with its four
    insulators and two stays, a cable's guard pipe, its number plate."""
    n, h = 9, 8.5
    prof = [(0.135, -0.1), (0.132, 0.35), (0.13, 0.75)]
    turned(k, prof, n, TAR, to='shaft')
    turned(k, [(0.13, 0.75), (0.122, 2.6), (0.114, 4.6), (0.106, 6.6), (0.098, h)], n, WOOD, to='shaft')
    for a, y0, y1 in [(0.4, 1.0, 3.1), (2.1, 2.4, 5.0), (3.9, 1.4, 3.6), (5.2, 4.0, 6.9)]:
        r0, r1 = 0.134 - 0.004 * y0, 0.134 - 0.004 * y1
        c0, s0 = math.cos(a), math.sin(a)
        tu, tv = -s0 * 0.006, c0 * 0.006
        k.poly('shaft', [[(c0 * r0 - tu, s0 * r0 - tv, y0), (c0 * r0 + tu, s0 * r0 + tv, y0), (c0 * r1 + tu, s0 * r1 + tv, y1), (c0 * r1 - tu, s0 * r1 - tv, y1)]], shade(WOOD, 0.6), (c0, s0, 0))
    turned(k, [(0.115, h - 0.08), (0.115, h + 0.02), (0.0001, h + 0.09)], n, 0x8b8f96)
    bar(k, -0.75, 0.75, 0.085, 0.175, 7.75, 7.87, shade(WOOD, 0.9), 0.01)
    for s in (-1, 1):
        k.poly('body', [[(s * 0.5, 0.178, 7.77), (s * 0.55, 0.178, 7.77), (s * 0.05, 0.13, 7.2), (s * 0.0, 0.13, 7.2)]], 0x74777e, (0, 1, 0))
        k.poly('body', [[(s * 0.5, 0.17, 7.77), (s * 0.55, 0.17, 7.77), (s * 0.05, 0.12, 7.2), (s * 0.0, 0.12, 7.2)]], 0x74777e, (0, -1, 0))
        for u in (0.33, 0.66):
            turned(k, [(0.012, 7.86), (0.012, 7.95), (0.045, 7.955), (0.05, 7.99), (0.03, 8.015), (0.042, 8.04), (0.03, 8.08), (0.0001, 8.09)], 7, 0xd9d2c8, s * u, 0.13)
    pipe(k, [(-0.09, -0.1, 0.0), (-0.09, -0.1, 2.5)], 0.024, 6, 0x6f7279, 'shaft')
    for y in (0.7, 1.5, 2.3): turned(k, [(0.137, y), (0.137, y + 0.03)], n, 0x777a81, to='shaft')
    k.box('shaft', -0.05, 0.05, 0.12, 0.137, 2.02, 2.17, 0xd8d5cc)
    k.box('shaft', -0.035, 0.035, 0.136, 0.1385, 2.07, 2.12, 0x4a4742)


def visor(k, cv0, cv1, y, r, col):
    """A hood over a round light: three quarters of a short tube, longer at the top."""
    n = 10
    P = []
    for i in range(n + 1):
        a = math.radians(-35 + 250 * i / n)
        P.append((math.cos(a), math.sin(a)))
    for i in range(n):
        (c0, s0), (c1, s1) = P[i], P[i + 1]
        l0, l1 = cv0 + (cv1 - cv0) * (0.45 + 0.55 * max(0, s0)), cv0 + (cv1 - cv0) * (0.45 + 0.55 * max(0, s1))
        q = [(r * c0, cv0, y + r * s0), (r * c1, cv0, y + r * s1), (r * c1, l1, y + r * s1), (r * c0, l0, y + r * s0)]
        k.parts['body'].append(('quads', [q], col, (c0 + c1, 0, s0 + s1)))
        k.parts['body'].append(('quads', [[(u * 0.985, v, y + (yy - y) * 0.985) for u, v, yy in q]], shade(col, 0.8), (-c0 - c1, 0, -s0 - s1)))


def ring(k, cv, y, r0, r1, col, n=14, cu=0.0):
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        k.parts['body'].append(('quads', [[(cu + r0 * math.cos(a), cv, y + r0 * math.sin(a)), (cu + r1 * math.cos(a), cv, y + r1 * math.sin(a)),
                                          (cu + r1 * math.cos(b), cv, y + r1 * math.sin(b)), (cu + r0 * math.cos(b), cv, y + r0 * math.sin(b))]], col, (0, 1, 0)))


def signal(k):
    steel_pole(k, 0.07, 3.4, 0x5b5964, door=False)
    turned(k, [(0.072, 3.36), (0.072, 3.56), (0.0001, 3.6)], 10, 0x5b5964)
    loft(k, [(0.05, 0.165, 2.52, 3.48, 0.03), (0.235, 0.17, 2.52, 3.48, 0.03)], 0x222128)
    # the board round it, dark with a pale edge, before the post
    loft(k, [(0.078, 0.31, 2.34, 3.66, 0.07), (0.096, 0.31, 2.34, 3.66, 0.07)], 0xd9dade)
    loft(k, [(0.09, 0.285, 2.365, 3.635, 0.065), (0.1, 0.285, 2.365, 3.635, 0.065)], 0x1f1e25, caps=(False, True))
    for y in (3.3, 3.0, 2.7):
        ring(k, 0.283, y, 0.092, 0.15, 0x17161b)
        for i in range(14):
            a, b = 2 * math.pi * i / 14, 2 * math.pi * (i + 1) / 14
            k.parts['body'].append(('quads', [[(0.15 * math.cos(a), 0.22, y + 0.15 * math.sin(a)), (0.15 * math.cos(b), 0.22, y + 0.15 * math.sin(b)), (0.15 * math.cos(b), 0.283, y + 0.15 * math.sin(b)), (0.15 * math.cos(a), 0.283, y + 0.15 * math.sin(a))]], 0x17161b, (math.cos(a), 0, math.sin(a))))
        visor(k, 0.28, 0.46, y, 0.125, 0x1b1a20)
    for y in (2.45, 3.45): k.box('body', -0.085, 0.085, -0.085, 0.08, y, y + 0.05, 0x55575d)
    loft(k, [(0.05, 0.055, 0.98, 1.2, 0.015), (0.13, 0.05, 0.99, 1.19, 0.015)], 0xd8b13a, to='shaft')
    turned(k, [(0.028, 0.12), (0.028, 0.142), (0.0001, 0.145)], 8, 0x9b2f35, 0, 1.12, to='shaft', axis='v')


def bench_unit(k, half, wood, iron, seat=0.47):
    """Planks on cast iron sides with a curl for an armrest."""
    for i, (v, y, t) in enumerate([(0.21, seat - 0.028, 0), (0.105, seat - 0.016, 0), (0.0, seat - 0.012, 0), (-0.105, seat - 0.018, 0)]):
        bar(k, -half, half, v - 0.044, v + 0.044, y - 0.034, y, shade(wood, (1.0, 0.94, 1.03, 0.97)[i]), 0.009)
    for i, (v, y) in enumerate([(-0.185, 0.62), (-0.212, 0.74), (-0.238, 0.86)]):
        # (the back's planks lean with it)
        s, c = math.sin(math.radians(12)), math.cos(math.radians(12))
        q = [(-0.017, -0.05), (0.017, -0.05), (0.017, 0.05), (-0.017, 0.05)]
        Q = [(v + a * c - b * s, y + a * s + b * c) for a, b in q]
        for a in range(4):
            (va, ya), (vb, yb) = Q[a], Q[(a + 1) % 4]
            k.parts['body'].append(('quads', [[(-half, va, ya), (half, va, ya), (half, vb, yb), (-half, vb, yb)]], shade(wood, (0.96, 1.02, 0.98)[i]), (0, yb - ya, va - vb)))
        for g in (-1, 1): poly(k, [(g * half, a, b) for a, b in Q], shade(wood, 0.8), (g, 0, 0))
    for g in (-1, 1):
        u0, u1 = g * (half - 0.17) - 0.02, g * (half - 0.17) + 0.02
        strip(k, [(0.27, -0.02), (0.235, 0.1), (0.2, 0.24), (0.215, 0.36), (0.2, 0.405), (0.0, 0.42), (-0.15, 0.4), (-0.19, 0.52), (-0.235, 0.72), (-0.27, 0.92)], [0.05, 0.036, 0.034, 0.04, 0.05, 0.036, 0.05, 0.04, 0.034, 0.028], u0, u1, iron)
        strip(k, [(-0.27, -0.02), (-0.225, 0.1), (-0.175, 0.24), (-0.15, 0.39)], [0.05, 0.036, 0.034, 0.045], u0, u1, iron)
        strip(k, [(0.2, 0.25), (0.05, 0.29), (-0.1, 0.27), (-0.18, 0.23)], 0.022, u0 + 0.008, u1 - 0.008, iron)
        strip(k, [(-0.225, 0.68), (-0.08, 0.705), (0.1, 0.7), (0.205, 0.675), (0.225, 0.625), (0.19, 0.6), (0.165, 0.625)], [0.03, 0.03, 0.034, 0.032, 0.026, 0.022, 0.018], u0 - 0.006, u1 + 0.006, iron)
        strip(k, [(0.17, 0.43), (0.175, 0.55), (0.16, 0.69)], 0.024, u0 + 0.006, u1 - 0.006, iron)
        for v in (0.265, -0.27): k.box('body', u0 - 0.02, u1 + 0.02, v - 0.05, v + 0.05, -0.05, 0.012, iron)


def bench(k): bench_unit(k, 0.85, 0x815a3b, 0x33323a)


def kuuni_bench(k): bench_unit(k, 1.0, 0xa8806e, 0x34313f)


def bin_(k):
    """A round street bin: a drum of upright bars on a foot, a band, a domed lid on three stays, an ash plate."""
    G = 0x35564a
    turned(k, [(0.17, -0.05), (0.17, 0.03), (0.06, 0.05), (0.06, 0.1)], 12, 0x3a3b41)
    turned(k, [(0.2, 0.1), (0.205, 0.66)], 14, shade(G, 0.62))
    for i in range(14):
        a = 2 * math.pi * i / 14
        c, s = math.cos(a), math.sin(a)
        w = 0.033
        q = [(-w, 0), (w, 0)]
        P = lambda r, t, y: (c * r - s * t, s * r + c * t, y)
        k.parts['body'].append(('quads', [[P(0.236, -w, 0.12), P(0.236, w, 0.12), P(0.236, w, 0.64), P(0.236, -w, 0.64)]], G, (c, s, 0)))
        for g in (-1, 1):
            k.parts['body'].append(('quads', [[P(0.236, g * w, 0.12), P(0.21, g * w, 0.12), P(0.21, g * w, 0.64), P(0.236, g * w, 0.64)]], shade(G, 0.85), (-s * g, c * g, 0)))
    for y in (0.09, 0.62): turned(k, [(0.215, y), (0.245, y), (0.245, y + 0.045), (0.215, y + 0.045)], 14, shade(G, 0.9))
    turned(k, [(0.215, 0.665), (0.0001, 0.6)], 14, 0x17181c)
    for i in range(3):
        a = 2 * math.pi * (i + 0.25) / 3
        k.box('body', 0.2 * math.cos(a) - 0.012, 0.2 * math.cos(a) + 0.012, 0.2 * math.sin(a) - 0.012, 0.2 * math.sin(a) + 0.012, 0.62, 0.79, shade(G, 0.8))
    turned(k, [(0.21, 0.77), (0.25, 0.775), (0.25, 0.795), (0.2, 0.835), (0.11, 0.86), (0.0001, 0.868)], 14, G)
    turned(k, [(0.21, 0.77), (0.0001, 0.77)][::-1], 14, 0x23262a)


def rack(k):
    """A cycle stand: two bent hoops on foot plates, a cross-bar in each."""
    C = 0x9a9da6
    for g in (-0.4, 0.4):
        hw, R, top = 0.36, 0.13, 0.8
        path = [(g - hw, 0, -0.05), (g - hw, 0, top - R)]
        for i in range(1, 4): a = math.pi / 2 * i / 4; path.append((g - hw + R - R * math.cos(a), 0, top - R + R * math.sin(a)))
        path.append((g - hw + R, 0, top)); path.append((g + hw - R, 0, top))
        for i in range(1, 4): a = math.pi / 2 * i / 4; path.append((g + hw - R + R * math.sin(a), 0, top - R + R * math.cos(a)))
        path += [(g + hw, 0, top - R), (g + hw, 0, -0.05)]
        pipe(k, path, 0.024, 8, C)
        pipe(k, [(g - hw, 0, 0.36), (g + hw, 0, 0.36)], 0.017, 6, C)
        for s in (-hw, hw): turned(k, [(0.07, -0.02), (0.07, 0.012), (0.03, 0.02)], 10, GALVD, g + s, 0)


def cabinet(k):
    """An electricity cabinet: a concrete foot, two doors with their gap, hinges, a lock and louvres, a lid that runs out."""
    C = 0x85918b
    k.box('body', -0.4, 0.4, -0.165, 0.165, -0.2, 0.09, 0x9a9894)
    loft(k, [(-0.17, 0.395, 0.09, 1.1, 0.012), (0.165, 0.395, 0.09, 1.1, 0.012)], C)
    for g in (-1, 1):
        a, b = sorted((g * 0.008, g * 0.375))
        k.box('body', a, b, 0.16, 0.176, 0.12, 1.07, shade(C, 1.05))
        for i in range(5):
            y = 0.87 + i * 0.03
            k.poly('body', [[(a + 0.07, 0.177, y), (b - 0.07, 0.177, y), (b - 0.07, 0.188, y + 0.006), (a + 0.07, 0.188, y + 0.006)], [(a + 0.07, 0.188, y + 0.006), (b - 0.07, 0.188, y + 0.006), (b - 0.07, 0.177, y + 0.02), (a + 0.07, 0.177, y + 0.02)]], shade(C, 0.82), (0, 1, 0.2))
        for y in (0.2, 0.9): turned(k, [(0.011, y), (0.011, y + 0.09)], 6, 0x5d6662, g * 0.385, 0.172)
    turned(k, [(0.02, 0.176), (0.02, 0.196), (0.0001, 0.198)], 8, 0x3c4143, 0.05, 0.6, axis='v')
    k.box('body', 0.044, 0.056, 0.196, 0.205, 0.56, 0.605, 0x3c4143)
    # the lid, a little higher in the middle
    k.box('body', -0.43, 0.43, -0.2, 0.2, 1.1, 1.13, shade(C, 0.92))
    for s in (-1, 1): k.poly('body', [[(-0.43, s * 0.2, 1.13), (0.43, s * 0.2, 1.13), (0.43, 0, 1.165), (-0.43, 0, 1.165)]], shade(C, 0.97), (0, s * 0.1, 1))
    for g in (-1, 1): k.poly('body', [[(g * 0.43, -0.2, 1.13), (g * 0.43, 0.2, 1.13), (g * 0.43, 0, 1.165)]], shade(C, 0.9), (g, 0, 0))
    # the yellow warning on its left door
    k.poly('body', [[(-0.245, 0.1775, 0.64), (-0.135, 0.1775, 0.64), (-0.19, 0.1775, 0.735)]], 0xe0b63c, (0, 1, 0))
    k.poly('body', [[(-0.197, 0.1785, 0.66), (-0.183, 0.1785, 0.66), (-0.183, 0.1785, 0.71), (-0.197, 0.1785, 0.71)]], 0x2c2b30, (0, 1, 0))


def bollard(k):
    C = 0x1f1e25
    turned(k, [(0.105, -0.05), (0.105, 0.03), (0.088, 0.05), (0.08, 0.1), (0.074, 0.14), (0.07, 0.6), (0.078, 0.615), (0.078, 0.635), (0.071, 0.65)], 12, C)
    turned(k, [(0.0725, 0.65), (0.0725, 0.745)], 12, 0xd8dde6)
    turned(k, [(0.071, 0.745), (0.08, 0.76), (0.08, 0.785), (0.07, 0.8), (0.074, 0.815), (0.062, 0.845), (0.034, 0.865), (0.0001, 0.872)], 12, C)


def striped(k, w, bands, y0, dh, cap=True, blue=0x2f5fb8, white=0xfaf8ff):
    for i in range(bands):
        a, b = y0 + i * dh, y0 + (i + 1) * dh
        bar(k, -w, w, -w, w, a if i else a - 0.1, b, white if i % 2 else blue, w * 0.22, along='y')
    if cap:
        y = y0 + bands * dh
        k.box('body', -w - 0.01, w + 0.01, -w - 0.01, w + 0.01, y, y + 0.022, 0x2c2b32)
        for s in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = w + 0.01
            a = (s[0] * q - s[1] * q, s[1] * q + s[0] * q, y + 0.022); b = (s[0] * q + s[1] * q, s[1] * q - s[0] * q, y + 0.022)
            k.poly('body', [[a, b, (0, 0, y + 0.055)]], 0x33323a, (s[0], s[1], 1))


def raised_post(k): striped(k, 0.065, 7, 0.0, 0.13)


def island_post(k):
    striped(k, 0.055, 7, 0.0, 0.17, cap=True, blue=0x2a5cc0, white=0xf6f5f9)
    turned(k, [(0.024, 1.2), (0.024, 1.5), (0.0001, 1.51)], 8, 0x8a8a94)
    for y in (1.42, 1.7): k.box('body', -0.1, 0.1, 0.02, 0.045, y, y + 0.03, GALVD)
    turned(k, [(0.024, 1.5), (0.024, 1.86), (0.0001, 1.87)], 8, 0x8a8a94)


def lantern(k):
    """The old town's lantern on its cast iron post: a stepped foot, rings, a ladder's bar, a glazed four-sided lamp with
    its frame, a two-stepped roof and a finial. The light itself hangs inside (props.js)."""
    C = 0x2b2a32
    turned(k, [(0.17, -0.05), (0.17, 0.05), (0.145, 0.08), (0.14, 0.32), (0.12, 0.4), (0.09, 0.44), (0.098, 0.48), (0.098, 0.52), (0.078, 0.58), (0.066, 0.95), (0.075, 0.98), (0.075, 1.02), (0.062, 1.06), (0.05, 2.7), (0.062, 2.73), (0.062, 2.77), (0.046, 2.81), (0.042, 3.1)], 12, C, to='shaft')
    pipe(k, [(-0.24, 0, 2.92), (0.24, 0, 2.92)], 0.014, 6, C, 'body')
    for s in (-1, 1): turned(k, [(0.0001, 2.895), (0.024, 2.92), (0.0001, 2.945)], 6, C, s * 0.245, 0)
    turned(k, [(0.042, 3.08), (0.05, 3.12), (0.085, 3.2), (0.05, 3.24), (0.12, 3.29)], 12, C)
    b, t, y0, y1 = 0.125, 0.19, 3.29, 3.66
    k.box('body', -b - 0.012, b + 0.012, -b - 0.012, b + 0.012, y0 - 0.02, y0 + 0.01, C)
    for su in (-1, 1):
        for sv in (-1, 1):
            # a corner's bar
            p, q = np.array((su * b, sv * b, y0)), np.array((su * t, sv * t, y1))
            pipe(k, [tuple(p), tuple(q)], 0.011, 4, C)
    for y, r in ((y0 + 0.13, b + (t - b) * 0.35), (y1 - 0.01, t)):
        for s in (-1, 1):
            pipe(k, [(-r, s * r, y), (r, s * r, y)], 0.008 if y < y1 - 0.02 else 0.014, 4, C)
            pipe(k, [(s * r, -r, y), (s * r, r, y)], 0.008 if y < y1 - 0.02 else 0.014, 4, C)
    e = t + 0.035
    for (r0, h0, r1, h1) in ((e, y1, 0.115, y1 + 0.12), (0.085, y1 + 0.17, 0.02, y1 + 0.25)):
        for su, sv in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            P = lambda r, h, g: (su * r - sv * r * g, sv * r + su * r * g, h)
            k.poly('body', [[P(r0, h0, -1), P(r0, h0, 1), P(r1, h1, 1), P(r1, h1, -1)]], shade(C, 1.12), (su, sv, 0.8))
    k.box('body', -e, e, -e, e, y1 - 0.012, y1 + 0.002, C)
    k.box('body', -0.08, 0.08, -0.08, 0.08, y1 + 0.11, y1 + 0.18, shade(C, 0.8))
    turned(k, [(0.022, y1 + 0.24), (0.012, y1 + 0.28), (0.026, y1 + 0.31), (0.012, y1 + 0.34), (0.0001, y1 + 0.4)], 8, C)


def sign(k):
    """A sign's post: a galvanised tube in a concrete foot, a plastic cap, two rails with their clamps behind the plate."""
    C = 0x9296a0
    turned(k, [(0.11, -0.1), (0.11, 0.015), (0.0355, 0.03)], 10, 0x9d9a97, to='shaft')
    turned(k, [(0.034, 0.0), (0.034, 2.88)], 8, C, to='shaft')
    turned(k, [(0.038, 2.86), (0.038, 2.9), (0.0001, 2.915)], 8, 0x3a3b42, to='shaft')
    # (the clamps go with the plate, 2.5 m up: `body` is lifted as the plate is)
    for y in (2.4, 2.57):                                  # (short: the smallest triangle still hides them from the front)
        bar(k, -0.1, 0.1, 0.034, 0.046, y, y + 0.032, GALVD, 0.004)
        turned(k, [(0.042, y - 0.004), (0.042, y + 0.036)], 8, GALVD)
        for s in (-1, 1): k.box('body', s * 0.045 - 0.01, s * 0.045 + 0.01, -0.05, 0.034, y + 0.004, y + 0.028, GALVD)


def head_on_arm(k, path, r, y, v0, v1, hw):
    pipe(k, path, r, 8, GALV)
    led_head(k, v0, v1, hw, y, HEAD)


def park(k):
    steel_pole(k, 0.065, 6.0, 0x9c9fa8, n=9)
    turned(k, [(0.056, 5.8), (0.056, 6.02), (0.0001, 6.04)], 9, 0x9c9fa8)
    head_on_arm(k, [(0, 0.03, 5.93), (0, 0.16, 5.985), (0, 0.4, 5.99)], 0.026, 5.938, 0.36, 0.86, 0.1)


def park_bin(k):
    park(k)
    turned(k, [(0.14, 0.47), (0.165, 0.5), (0.175, 0.93), (0.165, 0.95)], 12, 0xc23a34, 0, 0.21, to='low')
    turned(k, [(0.0001, 0.468), (0.14, 0.47)], 12, 0x7a2522, 0, 0.21, to='low')
    turned(k, [(0.185, 0.95), (0.19, 0.99), (0.17, 1.03), (0.0001, 1.045)], 12, 0x222127, 0, 0.21, to='low')
    for y in (0.6, 0.85): k.box('low', -0.05, 0.05, 0.03, 0.08, y, y + 0.035, 0x55575d)


def road_lamp_arm(k, s=1):
    path = [(0, 0.02 * s, 9.75), (0, 0.06 * s, 10.05), (0, 0.24 * s, 10.42), (0, 0.55 * s, 10.64), (0, 1.0 * s, 10.76), (0, 1.6 * s, 10.82), (0, 2.24 * s, 10.84)]
    pipe(k, path, [0.055, 0.052, 0.048, 0.045, 0.042, 0.039, 0.036], 8, GALV)


def road_lamp(k):
    steel_pole(k, 0.105, 10.0, GALV)
    turned(k, [(0.086, 9.6), (0.086, 10.0), (0.05, 10.04)], 10, GALV)
    road_lamp_arm(k)
    led_head(k, 2.25, 2.96, 0.14, 10.742, HEAD)


def cross_lamp(k):
    steel_pole(k, 0.105, 10.0, GALV)
    turned(k, [(0.086, 9.85), (0.086, 10.02), (0.0001, 10.05)], 10, GALV)
    head_on_arm(k, [(0, 0.03, 9.85), (0, 0.3, 10.08), (0, 0.75, 10.2), (0, 1.26, 10.24)], 0.038, 10.172, 1.22, 1.8, 0.13)
    head_on_arm(k, [(0, 0.03, 5.55), (0, 0.3, 5.77), (0, 0.7, 5.88), (0, 1.11, 5.92)], 0.034, 5.852, 1.07, 1.65, 0.13)
    turned(k, [(0.098, 5.45), (0.098, 5.7)], 10, GALVD)


def isle_lamp(k):
    steel_pole(k, 0.075, 6.0, GALV)
    turned(k, [(0.066, 5.85), (0.066, 6.0)], 10, GALV)
    led_head(k, -0.17, 0.43, 0.11, 5.982, HEAD)


def kvass(k):
    """The yellow kvass barrel on its trailer: a tank with four hoops and dished ends, a filler hatch, mudguards, spoked
    drawbar with its jockey wheel, tail lamps, the tap box with its counter and a striped edge."""
    Y, Y2, D = 0xf3bd48, 0xe0a636, 0x4a4652
    prof = [(0.0001, -2.03), (0.35, -1.99), (0.66, -1.9), (0.88, -1.78), (1.0, -1.62), (1.0, -0.8), (1.0, 0.0), (1.0, 0.8), (1.0, 1.62), (0.88, 1.78), (0.66, 1.9), (0.35, 1.99), (0.0001, 2.03)]
    turned(k, prof, 24, Y, 0, 1.55, axis='v')
    for v in (-1.55, -0.52, 0.52, 1.55): turned(k, [(1.0, v - 0.05), (1.022, v - 0.04), (1.022, v + 0.04), (1.0, v + 0.05)], 24, Y2, 0, 1.55, axis='v')
    turned(k, [(0.27, 2.5), (0.27, 2.62), (0.3, 2.63), (0.3, 2.67), (0.24, 2.7), (0.0001, 2.72)], 14, 0xbfc3cb, 0, 0.0)
    pipe(k, [(-0.12, 0, 2.71), (-0.12, 0, 2.77), (0.12, 0, 2.77), (0.12, 0, 2.71)], 0.012, 5, 0x7b7f88)
    for s in (-1, 1): bar(k, s * 0.62 - 0.05, s * 0.62 + 0.05, -1.85, 1.95, 0.5, 0.62, D, 0.01, along='v')
    for v in (-1.5, -0.5, 0.5, 1.5):
        bar(k, -0.62, 0.62, v - 0.05, v + 0.05, 0.5, 0.6, D, 0.01)
        for s in (-1, 1): k.poly('body', [[(s * 0.62, v - 0.05, 0.6), (s * 0.62, v + 0.05, 0.6), (s * 0.55, v + 0.05, 0.75), (s * 0.55, v - 0.05, 0.75)]], D, (s, 0, 0))
    for s in (-1, 1):
        c = s * 0.86
        wheel(k, c, 0, 0.36)
        # the guard over it
        n = 8
        for i in range(n):
            a, b = math.pi * (0.06 + 0.88 * i / n), math.pi * (0.06 + 0.88 * (i + 1) / n)
            q = [(c - 0.13, 0.43 * math.cos(a), 0.36 + 0.43 * math.sin(a)), (c + 0.13, 0.43 * math.cos(a), 0.36 + 0.43 * math.sin(a)), (c + 0.13, 0.43 * math.cos(b), 0.36 + 0.43 * math.sin(b)), (c - 0.13, 0.43 * math.cos(b), 0.36 + 0.43 * math.sin(b))]
            o = (0, math.cos((a + b) / 2), math.sin((a + b) / 2))
            k.poly('body', [q], Y2, o); k.poly('body', [[(x, y * 0.985, 0.36 + (z - 0.36) * 0.985) for x, y, z in q]], D, tuple(-x for x in o))
    for s in (-1, 1): pipe(k, [(s * 0.6, 1.85, 0.55), (s * 0.06, 3.1, 0.5)], 0.035, 6, D)
    pipe(k, [(0, 3.0, 0.5), (0, 3.42, 0.5)], 0.045, 8, D, ends=True)
    pipe(k, [(0.12, 2.75, 0.75), (0.12, 2.75, 0.14)], 0.026, 6, 0x9a9da6)
    wheel(k, 0.12, 2.75, 0.1, 0.03)
    k.box('body', 0.9, 1.0, -1.5, -0.9, 1.1, 1.72, 0xe2deea)
    k.box('body', 0.98, 1.26, -1.55, -0.85, 1.06, 1.1, 0xb9b4c4)
    for i in range(7): k.box('body', 0.99, 1.2 if i % 2 else 1.2, -1.55 + i * 0.1, -1.45 + i * 0.1, 1.74, 1.77, 0xe05555 if i % 2 else 0xf4f0f8)
    for v in (-1.33, -1.07):
        pipe(k, [(1.0, v, 1.42), (1.09, v, 1.42), (1.1, v, 1.36)], 0.014, 6, 0xc9ccd4)
        k.box('body', 1.075, 1.095, v - 0.01, v + 0.01, 1.43, 1.51, 0x2b2a31)
    for s in (-1, 1): k.box('body', s * 0.5 - 0.09, s * 0.5 + 0.09, -1.92, -1.86, 0.5, 0.6, 0xa33038)


def wheel(k, cu, cv, r, w=0.1):
    """A road wheel lying across u, at (cu, cv, r high)."""
    n = 18 if r > 0.2 else 10
    def P(rr, h, i):
        a = 2 * math.pi * i / n
        return (cu + h, cv + rr * math.cos(a), r + rr * math.sin(a))
    prof = [(0.6, -1, 0x26242c), (0.92, -1, 0x26242c), (1.0, -0.6, 0x26242c), (1.0, 0.6, 0x26242c), (0.92, 1, 0x26242c), (0.6, 1, 0x26242c)]
    for j in range(5):
        a, b = prof[j], prof[j + 1]
        verts = [P(a[0] * r, a[1] * w, i) for i in range(n)] + [P(b[0] * r, b[1] * w, i) for i in range(n)]
        faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        mid = (b[0] + a[0]) / 2
        outs = [((b[1] + a[1]) if abs(j - 2) == 2 else (b[1] + a[1]) * 0.4, math.cos(2 * math.pi * (i + 0.5) / n) * (0 if abs(j - 2) == 2 else 1), math.sin(2 * math.pi * (i + 0.5) / n) * (0 if abs(j - 2) == 2 else 1)) for i in range(n)]
        k.parts['body'].append(('smooth', (verts, faces, outs), 0x26242c))
    for g in (-1, 1):
        verts = [P(0.62 * r, g * w * 0.95, i) for i in range(n)] + [P(0.3 * r, g * w * 0.45, i) for i in range(n)] + [(cu + g * w * 0.75, cv, r)]
        faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n) for i in range(n)]
        k.parts['body'].append(('smooth', (verts, faces, [(g, 0, 0)] * len(faces)), 0xc9ccd4))


def parasol(k):
    """A cafe's umbrella over its round table: eight panels that sag between their ribs, a hanging edge, a tilt joint."""
    R, y0, y1 = 1.5, 2.2, 2.74
    red, pale = 0xe2524f, 0xf3ece9
    for i in range(8):
        a, b = 2 * math.pi * i / 8, 2 * math.pi * (i + 1) / 8
        m = (a + b) / 2
        c = red if i % 2 else pale
        rib = lambda ang, t: (R * t * math.cos(ang), R * t * math.sin(ang), y1 - (y1 - y0) * (t ** 1.25))
        sag = lambda t: (R * t * 0.955 * math.cos(m), R * t * 0.955 * math.sin(m), y1 - (y1 - y0) * (t ** 1.25) - 0.045 * t)
        T = [0.0, 0.45, 1.0]
        V = [rib(a, 0), rib(a, T[1]), rib(a, 1), rib(b, T[1]), rib(b, 1), sag(T[1]), sag(1)]
        F = [(0, 1, 5), (0, 5, 3), (1, 2, 6, 5), (3, 5, 6, 4)]
        k.parts['body'].append(('smooth', (V, F, [(math.cos(m), math.sin(m), 2)] * 4), c))
        k.parts['body'].append(('smooth', ([(x, y, z - 0.006) for x, y, z in V], F, [(-math.cos(m), -math.sin(m), -2)] * 4), shade(c, 0.7)))
        e = [rib(a, 1), sag(1), rib(b, 1)]
        for p, q in ((e[0], e[1]), (e[1], e[2])):
            f = [p, q, (q[0], q[1], q[2] - 0.15), (p[0], p[1], p[2] - 0.15)]
            k.poly('body', [f], pale if i % 2 else red, (math.cos(m), math.sin(m), 0)); k.poly('body', [[(x * 0.995, y * 0.995, z) for x, y, z in f]], shade(pale if i % 2 else red, 0.75), (-math.cos(m), -math.sin(m), 0))
        pipe(k, [(0.03 * math.cos(a), 0.03 * math.sin(a), 2.0), (R * 0.5 * math.cos(a), R * 0.5 * math.sin(a), y1 - (y1 - y0) * (0.5 ** 1.25) - 0.02)], 0.007, 4, 0xd8d3de)
    turned(k, [(0.022, 0.05), (0.022, 1.3)], 8, 0xe8e4ee); turned(k, [(0.032, 1.3), (0.032, 1.42)], 8, 0xb9b5c2); turned(k, [(0.018, 1.42), (0.018, y1), (0.03, y1 + 0.01), (0.0001, y1 + 0.09)], 8, 0xe8e4ee)
    turned(k, [(0.05, 1.96), (0.05, 2.04)], 8, 0xb9b5c2)
    turned(k, [(0.0001, 0.715), (0.37, 0.715), (0.385, 0.73), (0.385, 0.745), (0.37, 0.76), (0.0001, 0.76)], 20, 0xe8e4ee)
    turned(k, [(0.05, 0.6), (0.12, 0.715)], 8, 0x8d8998)
    turned(k, [(0.25, -0.03), (0.25, 0.05), (0.22, 0.08), (0.05, 0.1), (0.04, 0.3)], 16, 0x54505f)


def stool(k):
    C = 0x54505f
    turned(k, [(0.0001, 0.42), (0.19, 0.425), (0.205, 0.44), (0.205, 0.46), (0.19, 0.48), (0.06, 0.474), (0.0001, 0.472)], 14, 0x6b6678)
    turned(k, [(0.028, 0.03), (0.028, 0.42)], 8, C); turned(k, [(0.16, -0.03), (0.16, 0.02), (0.13, 0.035), (0.03, 0.05)], 14, C)
    for i in range(8):
        a, b = 2 * math.pi * i / 8, 2 * math.pi * (i + 1) / 8
        pipe(k, [(0.115 * math.cos(a), 0.115 * math.sin(a), 0.17), (0.115 * math.cos(b), 0.115 * math.sin(b), 0.17)], 0.008, 4, C)


# the file's units: the kinds of props.js they stand for
UNITS = [('light', [0], light), ('pole', [1], wood_pole), ('signal', [2], signal), ('bench', [3], bench), ('bin', [4], bin_), ('rack', [5], rack),
         ('cabinet', [6], cabinet), ('bollard', [8], bollard), ('lantern', [9], lantern), ('sign', ['sign'], sign), ('raised', [40], raised_post),
         ('park', [41], park), ('parkbin', [42], park_bin), ('roadlamp', [43], road_lamp), ('crosslamp', [44], cross_lamp), ('islelamp', [45], isle_lamp),
         ('islepost', [46, 47], island_post), ('kuunibench', [48], kuuni_bench), ('kvass', [49], kvass), ('parasol', [50], parasol), ('stool', [51], stool)]


def bake_ao(obs, floor=None):
    """0.6 m of ambient occlusion into the corners' colours, the ground under the thing (flat at 0, or floor's faces)."""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.seed = 42
    sc.world = sc.world or bpy.data.worlds.new('w'); sc.world.light_settings.distance = 0.6
    sc.render.bake.target = 'VERTEX_COLORS'
    if floor is None: bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); ground = bpy.context.active_object
    else: ground = make_object('floor', [('quads', floor, 0xffffff, (0, 0, 1))], -99.0)
    for ob in obs:
        m = bpy.data.materials.new(ob.name); m.use_nodes = True; ob.data.materials.append(m)
        at = ob.data.color_attributes.new('ao', 'FLOAT_COLOR', 'CORNER')
        ob.data.color_attributes.active_color = at
    bpy.ops.object.select_all(action='DESELECT')
    for ob in obs: ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.bake(type='AO')
    bpy.data.objects.remove(ground)


enc = lambda x: x * 12.92 if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055       # (make_object's colours are linear)


def corners(ob, at=(0.0, 0.0, 0.0), dark=0.42):
    me = ob.data
    me.calc_loop_triangles()
    col, ao = me.color_attributes['col'].data, me.color_attributes['ao'].data
    out = []
    for t in me.loop_triangles:
        for li in t.loops:
            n, p, c = me.corner_normals[li].vector, me.vertices[me.loops[li].vertex_index].co, col[li].color
            a = max(0.0, min(1.0, ao[li].color[0]))
            a = dark + (1 - dark) * a                                     # (shade, never black: the game's own light does the rest)
            out.append(struct.pack('<hhh bbb BBB', *(round(max(-16.3, min(16.3, x)) * 2000) for x in (p.x - at[0], p.z - at[1], -p.y - at[2])),
                                   *(round(x * 127) for x in (n.x, n.z, -n.y)), *(round(enc(min(1.0, max(0.0, x * a))) * 255) for x in c[:3])))
    return out


def main(units, file):
    """units: (name, what of the game's it stands for, its function, its pieces); file: public/data/tartu/bake/<file>.bin"""
    os.makedirs(OUT, exist_ok=True)
    head, verts, tris = {'units': {}}, [], []
    for name, kinds, fn, *pieces in units:
        if ONLY and name not in ONLY: continue
        pieces = pieces[0] if pieces else ('shaft', 'low', 'body')
        bpy.ops.wm.read_factory_settings(use_empty=True)
        k = Kit(); k.parts = {p: [] for p in pieces}; k.at, k.low, k.floor = (0.0, 0.0, 0.0), 0.0, None       # (the unit's own middle, u, y and v: corners reach 16 m from it; the height nothing is seen under; the ground's faces where it is not flat)
        fn(k)
        obs = [(p, make_object(f'{name}-{p}', k.parts[p], k.low)) for p in pieces if k.parts[p]]
        cut = sum(max(abs(v.co.x - k.at[0]), abs(v.co.z - k.at[1]), abs(v.co.y + k.at[2])) > 16.3 for _, o in obs for v in o.data.vertices)
        if cut: print(f'!! {name}: {cut} points lie over 16 m from its own `at` and are pushed in to that: make two units of it')
        bake_ao([o for _, o in obs], k.floor)
        unit = {'kinds': kinds, 'pieces': {}, **({'at': k.at} if any(k.at) else {})}
        for p, ob in obs:
            at, v0, idx = {}, len(verts), []
            for c in corners(ob, k.at, 0.8 if p in ('lit', 'things') else 0.94 if p in ('mortar', 'far') else 0.66 if p == 'render' else 0.42):      # (what shines of its own is hardly shaded, nor what lies under stones or a finer form: rows.py; clean new plaster half as much)
                if c not in at: at[c] = len(verts) - v0; verts.append(c)
                idx.append(at[c])
            assert len(verts) - v0 < 65536
            unit['pieces'][p] = [v0, len(verts) - v0, len(tris), len(idx)]
            tris += idx
        head['units'][name] = unit
        print(name, {p: (v[1], v[3] // 3) for p, v in unit['pieces'].items()}, flush=True)
    head['corners'], head['indices'] = len(verts), len(tris)
    text = json.dumps(head, separators=(',', ':')).encode()
    text += b' ' * (-(len(text) + 4) % 4)
    body = b''.join(verts)
    body += b'\0' * (-len(body) % 4)
    out = struct.pack('<I', len(text)) + text + body + np.array(tris, np.uint16).tobytes()
    path = os.path.join(OUT, f'{file}.bin') if not ONLY else f'/tmp/{file}-only.bin'
    open(path, 'wb').write(out)
    man = {'blender': bpy.app.version_string, 'samples': SAMPLES, 'bytes': len(out), 'hash': hashlib.sha1(out).hexdigest()[:12],
           'triangles': {n: sum(p[3] // 3 for p in u['pieces'].values()) for n, u in head['units'].items()}}
    if not ONLY: json.dump(man, open(os.path.join(OUT, f'{file}-manifest.json'), 'w'), indent=1)
    print(man)


if __name__ == '__main__':
    main(UNITS, 'street')
