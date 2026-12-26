"""What lies and grows on the ground of Hämeenlinna and Helsinki under the northern lights, made in Blender (Martin, 26 Dec 2026:
"seeing a lot of leaves here and then which play when you drive through them and swirl around", then moss and grass in the cracks:
"Start building, use blender. add also to the racetracks which might apply").

    /path/to/python-with-bpy tools/fin/blender/nature.py [--look <dir>]

public/data/nature/ground.bin, in the units' format of tools/race/blender/litter.py (src/race/litter.js reads it): a unit after the other,
its name, how many corners and how many of the list, then a corner each Int16 x, y, z (1/20000 m), 0; Int8 normal, 0; Uint8 sRGB colour, 255
where the copy's own tint takes hold; then the triangles' list, Uint16. y up, foot at 0.

  birch, lime, oak, maple   one leaf each, folded along its midrib and curled as it dried, its stalk with it; pale here, coloured by its copy's tint
  small, large              what a wind has laid together: some twenty leaves in most of a square metre (birch and lime; maple, oak and lime)
  smallrow, largerow        the same along the foot of a kerb or a wall, which stands at y 0
  seam                      moss and short grass as they grow out of a kerb's or a wall's foot: a strip of 0.6 m along x
  tuft                      a clump of grass with a rosette of dandelion leaves in it, as in a crack of the paving
"""
import math
import os
import struct
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'data', 'nature')
LOOK = sys.argv[sys.argv.index('--look') + 1] if '--look' in sys.argv else None
STEP = 20000
lin = lambda c: np.where(np.asarray(c) <= 0.04045, np.asarray(c) / 12.92, ((np.asarray(c) + 0.055) / 1.055) ** 2.4)
enc = lambda c: np.where(np.asarray(c) <= 0.0031308, 12.92 * np.asarray(c), 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)
rgb = lambda h: np.array([(h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255])

# A part is (corners n x 3, triangles, a colour a corner n x 3), z up.
def join(parts):
    V, F, C, o = [], [], [], 0
    for v, f, c in parts:
        V.append(v); F += [[i + o for i in q] for q in f]; C.append(c); o += len(v)
    return np.concatenate(V), F, np.concatenate(C)


def turned(part, yaw=0.0, tip=(0.0, 0.0), at=(0, 0, 0), k=1.0):
    v, f, c = part; cx, sx, cy, sy, cz, sz = math.cos(tip[0]), math.sin(tip[0]), math.cos(tip[1]), math.sin(tip[1]), math.cos(yaw), math.sin(yaw)
    R = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    return (v * k) @ R.T + np.asarray(at), f, c


# ------------------------------------------------------------------ leaves: x along the midrib, y across, z up; 1 long
# half widths along the midrib, from its foot (0) to its tip (1)
FORM = {
    'birch': [(0.0, 0.03), (0.13, 0.27), (0.30, 0.375), (0.52, 0.29), (0.76, 0.12), (1.0, 0.0)],
    'lime': [(-0.05, 0.15), (0.10, 0.40), (0.34, 0.46), (0.60, 0.35), (0.84, 0.14), (1.0, 0.0)],
    'oak': [(0.0, 0.05), (0.14, 0.15), (0.24, 0.10), (0.38, 0.25), (0.47, 0.16), (0.62, 0.33), (0.71, 0.22), (0.84, 0.27), (0.95, 0.15), (1.0, 0.0)],
}
# (the far leaves of a drift: the same outline with fewer corners)
PLAIN = {
    'birch': [(0.0, 0.06), (0.26, 0.37), (0.62, 0.23), (1.0, 0.0)],
    'lime': [(-0.02, 0.24), (0.30, 0.46), (0.70, 0.27), (1.0, 0.0)],
    'oak': [(0.0, 0.08), (0.30, 0.20), (0.62, 0.31), (0.90, 0.20), (1.0, 0.0)],
}


def scrap(kind, rnd, fold, curl):
    """A leaf as it is from some metres on: a sheet folded along its midrib, four triangles (a maple's ten)."""
    if kind == 'maple':
        V, C = [(0.0, 0.0, 0.02)], [(0.72, 0.68, 0.62)]
        for k, r in enumerate([0.42, 0.2, 0.72, 0.28, 0.82, 0.28, 0.72, 0.2, 0.42]):
            a = math.radians(-120 + 30 * k); V.append((r * math.cos(a), r * math.sin(a), curl * 0.16 * r * (1 + math.sin(2 * a + fold * 9)))); e = rnd.uniform(0.78, 1); C.append((e, e, e))
        return np.array(V), [[0, i, i + 1] for i in range(1, 9)], np.array(C)
    w = {'birch': 0.36, 'lime': 0.45, 'oak': 0.29}[kind]; t = {'birch': 0.34, 'lime': 0.36, 'oak': 0.56}[kind]; V, C = [(0, 0, 0.0), (1, 0, 0.3 * curl), (0.5, 0, -0.04 * curl)], [(0.8, 0.78, 0.74)] * 3
    for s in (-1, 1):
        a = fold * rnd.uniform(0.5, 1.6); V.append((t, s * w * math.cos(a), w * math.sin(a))); e = rnd.uniform(0.78, 1); C.append((e, e, e))
    return np.array(V, float), [[0, 2, 4], [2, 1, 4], [0, 3, 2], [2, 3, 1]], np.array(C, float)


def leaf(kind, rnd, fold=0.35, curl=0.5, roll=0.0, stalk=True, plain=False):
    """Folded up from its midrib by `fold` (radians a side), its tip bent up by `curl`, its edges rolled in by `roll`."""
    if kind == 'maple':
        return maple(rnd, fold, curl, stalk, plain)
    V, C, F = [], [], []
    form = (PLAIN if plain else FORM)[kind]
    s0, s1 = fold * rnd.uniform(0.6, 1.4), fold * rnd.uniform(0.6, 1.4)
    bend = lambda t: curl * (0.10 * math.sin(math.pi * t) * -1 + 0.34 * t * t)          # (the middle on the ground, foot and tip off it)
    twist = rnd.uniform(-0.25, 0.25)
    for t, w in form:
        z = bend(t); q = twist * (t - 0.4)
        V.append((t, 0.0, z)); C.append((0.80, 0.78, 0.74))                              # (the midrib: darker than the blade beside it)
        for side, s in ((-1, s0), (1, s1)):
            a = s + roll * w * 2 + side * q
            V.append((t, side * w * math.cos(a), z + w * math.sin(a))); e = rnd.uniform(0.80, 1.0); C.append((e, e * 0.97, e * 0.93))
    n = len(form)
    for i in range(n - 1):
        a, b = i * 3, i * 3 + 3
        for side in (1, 2):
            q = [[a, b, b + side], [a, b + side, a + side]] if side == 1 else [[a, b + side, b], [a, a + side, b + side]]
            for t in q:
                if i == n - 2 and t.count(b + side):                                     # (its tip is one corner)
                    t = [b if k == b + side else k for k in t]
                if len(set(t)) == 3:
                    F.append(t)
    if stalk:
        o = len(V); L = {'birch': 0.36, 'lime': 0.5, 'oak': 0.08}[kind]
        V += [(0.02, -0.013, bend(0)), (0.02, 0.013, bend(0)), (-L, 0.05, bend(0) * 0.2 + 0.09)]; C += [(0.62, 0.55, 0.48)] * 3; F.append([o, o + 1, o + 2])
    return np.array(V, float), F, np.array(C, float)


def maple(rnd, fold, curl, stalk, plain):
    """Five lobes round the stalk's foot, each with its shoulders, the blade cupped and its tips curled up."""
    V, C, F = [(0.0, 0.0, 0.0)], [(0.80, 0.77, 0.72)], []
    ring = []
    for k, (a, r) in enumerate([(-118, 0.44), (-62, 0.74), (0, 0.82), (62, 0.74), (118, 0.44)]):
        a = math.radians(a + rnd.uniform(-5, 5)); r *= rnd.uniform(0.92, 1.06)
        for da, q in ([(-0.27, 0.60), (0, 1.0), (0.27, 0.60)] if plain else [(-0.36, 0.52), (-0.20, 0.72), (0, 1.0), (0.20, 0.72), (0.36, 0.52)]):
            ring.append((a + da, r * q, q))
        if k < 4:
            ring.append((a + math.radians(30), 0.31, 0.3))                               # (the bay between two lobes)
    ph = rnd.uniform(0, 6.28)
    for a, r, q in ring:
        z = curl * (0.10 + 0.13 * math.sin(2 * a + ph)) * (r / 0.8) ** 2 + fold * (0.05 if q == 1.0 else 0.0) - (0.04 if q == 0.3 else 0.0) + 0.04
        V.append((r * math.cos(a), r * math.sin(a), z)); e = rnd.uniform(0.80, 1.0); C.append((e, e * 0.96, e * 0.90))
    n = len(ring); F = [[0, i, i + 1] for i in range(1, n)]
    if stalk:
        o = len(V); V += [(0.0, -0.014, 0.0), (0.0, 0.014, 0.0), (-0.75, 0.08, 0.10)]; C += [(0.62, 0.46, 0.42)] * 3; F.append([o, o + 2, o + 1])
    v = np.array(V, float); v[:, 0] -= 0.1
    return v, F, np.array(C, float)


def one(kind, long, seed, **k):
    """A leaf by itself, `long` m, lying about its middle."""
    def make(_):
        rnd = np.random.default_rng(seed); v, f, c = leaf(kind, rnd, **k); v = v * long; v[:, 0] -= (v[:, 0].max() + v[:, 0].min()) / 2 + 0.1 * long; v[:, 2] -= v[:, 2].min() - 0.0015
        return v, f, c
    return make


HUE = [(1.0, 1.0, 1.0), (0.92, 0.82, 0.74), (0.80, 0.68, 0.62), (0.95, 1.0, 0.82), (1.0, 0.90, 0.74)]


def drift(mix, n, wide, seed):
    """Leaves the wind has laid together, thicker towards the middle, some on others."""
    def make(_):
        rnd = np.random.default_rng(seed); out = []; P = []
        for _ in range(n):
            kind, long = mix[rnd.integers(len(mix))]
            for _ in range(30):                                                          # (not one right on another)
                a, r = rnd.uniform(0, 6.283), wide * math.sqrt(rnd.uniform(0, 1)) * rnd.uniform(0.55, 1); x, y = r * math.cos(a), 0.72 * r * math.sin(a)
                if all((x - p[0]) ** 2 + (y - p[1]) ** 2 > (0.55 * long) ** 2 for p in P):
                    break
            P.append((x, y)); near = sum((x - p[0]) ** 2 + (y - p[1]) ** 2 < (1.0 * long) ** 2 for p in P[:-1])
            v, f, c = leaf(kind, rnd, fold=rnd.uniform(0.05, 0.5), curl=rnd.uniform(0.1, 0.9), stalk=False, plain=True) if len(P) % 4 == 0 else scrap(kind, rnd, rnd.uniform(0.05, 0.55), rnd.uniform(0.2, 1.0))
            # each its own shade of the copies' tint: straw, brown, a greener one
            hue = HUE[rnd.integers(5)]
            v, f, c = turned((v * long * rnd.uniform(0.8, 1.15), f, c * np.array(hue)), rnd.uniform(0, 6.283), (rnd.normal(0, 0.16), rnd.normal(0, 0.16)))
            v[:, 2] -= v[:, 2].min(); v += (x, y, 0.001 + 0.009 * min(near, 2)); out.append((v, f, c))
        return join(out)
    return make


def ribbon(mix, n, long, seed):
    """The same laid along a kerb by the wind: thick at its foot (y 0), thinner out into the road (-y)."""
    def make(_):
        rnd = np.random.default_rng(seed); out = []; P = []
        for k in range(n):
            kind, size = mix[rnd.integers(len(mix))]; x = long * (rnd.uniform(-0.5, 0.5) * 0.8 + rnd.normal(0, 0.08)); y = -0.035 - min(0.75, rnd.exponential(0.13)); near = sum((x - p[0]) ** 2 + (y - p[1]) ** 2 < size ** 2 for p in P); P.append((x, y))
            v, f, c = leaf(kind, rnd, fold=rnd.uniform(0.05, 0.5), curl=rnd.uniform(0.1, 0.9), stalk=False, plain=True) if k % 4 == 0 else scrap(kind, rnd, rnd.uniform(0.05, 0.55), rnd.uniform(0.2, 1.0))
            v, f, c = turned((v * size * rnd.uniform(0.8, 1.15), f, c * np.array(HUE[rnd.integers(5)])), rnd.uniform(0, 6.283), (rnd.normal(0, 0.2), rnd.normal(0, 0.2)))
            v[:, 2] -= v[:, 2].min(); v += (x, y - max(0, v[:, 1].max() + y), 0.001 + 0.011 * min(near, 4)); out.append((v, f, c))
        return join(out)
    return make


# ------------------------------------------------------------------ moss and grass
MOSS = [rgb(h) for h in (0x5c6a34, 0x6b7538, 0x4f5c2e, 0x7a7c42)]
GRASS = [rgb(h) for h in (0x69793f, 0x7a864a, 0x5b6a38, 0xa0965c, 0xb8a56c)]


def blade(rnd, at, way, long, wide, droop, col, n=3):
    V, C, F = [], [], []
    dx, dy = math.cos(way), math.sin(way); base, tip = col * 0.62, np.minimum(1, col * 1.12)
    for i in range(n):
        t = i / n; r = long * (0.30 * t + droop * t * t); z = long * (t - 0.42 * droop * t * t); w = wide * (1 - 0.55 * t) / 2
        for s in (-1, 1):
            V.append((at[0] + dx * r - dy * w * s, at[1] + dy * r + dx * w * s, at[2] + z)); C.append(base * (1 - t) + tip * t)
    V.append((at[0] + dx * long * (0.30 + droop), at[1] + dy * long * (0.30 + droop), at[2] + long * (1 - 0.42 * droop))); C.append(tip)
    for i in range(n - 1):
        a = i * 2; F += [[a, a + 1, a + 3], [a, a + 3, a + 2]]
    a = (n - 1) * 2; F.append([a, a + 1, a + 2])
    return np.array(V), F, np.array(C)


def cushion(rnd, x, y, rx, ry, h, col):
    """A cushion of moss: a low dome of nine corners, its rim uneven and in the crack."""
    V, C = [(x, y, h)], [np.minimum(1, col * 1.15)]; m = 7; a0 = rnd.uniform(0, 6.28)
    for i in range(m):
        a = a0 + 6.2832 * i / m; q = rnd.uniform(0.5, 0.66); V.append((x + rx * q * math.cos(a), y + ry * q * math.sin(a), h * rnd.uniform(0.62, 0.9))); C.append(col * rnd.uniform(0.86, 1.06))
    for i in range(m):
        a = a0 + 6.2832 * (i + 0.5) / m; q = rnd.uniform(0.82, 1.15); V.append((x + rx * q * math.cos(a), y + ry * q * math.sin(a), -0.004)); C.append(col * 0.58)
    F = []
    for i in range(m):
        j = (i + 1) % m; F += [[0, 1 + i, 1 + j], [1 + i, 1 + m + i, 1 + j], [1 + j, 1 + m + i, 1 + m + j]]
    return np.array(V), F, np.array(C)


def seam(_):
    rnd = np.random.default_rng(12); out = []; x = -0.29
    while x < 0.28:
        rx = rnd.uniform(0.035, 0.075); out.append(cushion(rnd, x + rx, rnd.uniform(-0.006, 0.008), rx * 1.2, rnd.uniform(0.018, 0.034), rnd.uniform(0.012, 0.024), MOSS[rnd.integers(4)])); x += rx * rnd.uniform(1.7, 2.9)
    for _ in range(26):
        x = rnd.uniform(-0.3, 0.3); out.append(blade(rnd, (x, rnd.uniform(-0.012, 0.012), 0), rnd.uniform(0, 6.283), rnd.uniform(0.045, 0.13) * (1.25 if abs(x - 0.12) < 0.08 else 0.9), 0.0052, rnd.uniform(0.1, 0.6), GRASS[rnd.integers(5)], 2))
    return join(out)


def tuft(_):
    rnd = np.random.default_rng(5); out = []
    for k in range(9):                                                                    # the dandelion's leaves, flat on the ground, toothed
        a = 6.283 * k / 9 + rnd.uniform(-0.2, 0.2); L = rnd.uniform(0.10, 0.16); g = rgb(0x5a6d38) * rnd.uniform(0.85, 1.1); V, C, F = [], [], []
        for i, (t, w) in enumerate([(0, 0.05), (0.3, 0.10), (0.42, 0.055), (0.66, 0.15), (0.76, 0.09), (1.0, 0.0)]):
            z = 0.012 + 0.10 * L * math.sin(math.pi * min(1, t * 1.1))
            for s in (-1, 0, 1):
                V.append((L * t, s * w * L * 2, z + (0.008 if s else 0))); C.append(g * (1.25 if s == 0 else 0.92))
        for i in range(5):
            for s in (0, 1):
                a0 = i * 3 + s; F += [[a0, a0 + 3, a0 + 4], [a0, a0 + 4, a0 + 1]]
        out.append(turned((np.array(V), F, np.array(C)), a))
    for _ in range(26):
        a = rnd.uniform(0, 6.283); r = 0.035 * math.sqrt(rnd.uniform(0, 1)); out.append(blade(rnd, (r * math.cos(a), r * math.sin(a), 0), a + rnd.uniform(-0.7, 0.7), rnd.uniform(0.09, 0.24), 0.0062, rnd.uniform(0.1, 0.7), GRASS[rnd.integers(5)], 3))
    return join(out)


# (name, maker, 1: its copies' own tint colours it, how strong the baked shade is)
UNITS = [
    ('birch', one('birch', 0.075, 3, fold=0.42, curl=0.7, roll=0.4), 1, 0.7), ('lime', one('lime', 0.092, 8, fold=0.5, curl=1.0, roll=0.7), 1, 0.7),
    ('oak', one('oak', 0.118, 4, fold=0.3, curl=0.8, roll=0.5), 1, 0.7), ('maple', one('maple', 0.13, 6, fold=0.5, curl=1.0), 1, 0.7),
    ('small', drift([('birch', 0.075), ('birch', 0.07), ('lime', 0.088)], 38, 0.62, 21), 1, 0.55), ('large', drift([('maple', 0.128), ('oak', 0.115), ('lime', 0.092), ('maple', 0.12)], 26, 0.66, 23), 1, 0.55),
    ('smallrow', ribbon([('birch', 0.075), ('birch', 0.07), ('lime', 0.088)], 46, 1.7, 31), 1, 0.55), ('largerow', ribbon([('maple', 0.128), ('oak', 0.115), ('lime', 0.092), ('maple', 0.12)], 34, 1.8, 33), 1, 0.55),
    ('seam', seam, 0, 0.75), ('tuft', tuft, 0, 0.8),
]


def shade(v, F, rays=40, reach=0.09):
    """A corner's normal over its faces, and how open the sky is over it, the ground under the thing counted in."""
    tree = BVHTree.FromPolygons([Vector(p) for p in v], F, all_triangles=True); rnd = np.random.default_rng(1)
    d = rnd.normal(size=(rays * 2, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
    N = np.zeros_like(v)
    for q in F:
        n = np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]); n = n if n[2] >= 0 else -n      # (sheets: lit from their upper side)
        for p in q:
            N[p] += n
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-15; S = np.ones(len(v))
    for i, p in enumerate(v):
        w = d @ N[i]; on = w > 0.05; hit = 0.0
        for q, k in zip(d[on], w[on]):
            if q[2] < 0 and p[2] / -q[2] < reach or tree.ray_cast(Vector(p + N[i] * 0.0012 + q * 0.002), Vector(q), reach)[0] is not None:
                hit += k
        S[i] = 1 - hit / max(w[on].sum(), 1e-6)
    return N, S


def main():
    os.makedirs(OUT, exist_ok=True); data = bytearray(struct.pack('<I', len(UNITS))); made = {}
    for name, make, tint, deep in UNITS:
        v, F, c = make(None); used = sorted({i for t in F for i in t}); to = {i: k for k, i in enumerate(used)}; v, c, F = v[used], c[used], [[to[i] for i in t] for t in F]
        F = [t if np.cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]])[2] >= 0 else [t[0], t[2], t[1]] for t in F]       # (their upper side in front: the game lights a sheet's back from the other way)
        N, S = shade(v, F); c = enc(lin(np.clip(c, 0, 1)) * (1 - deep + deep * S)[:, None]); nm = name.encode()
        data += struct.pack('<B', len(nm)) + nm + struct.pack('<II', len(v), len(F) * 3)
        for p, n, q in zip(v, N, c):
            data += struct.pack('<hhhh bbbb BBBB', round(p[0] * STEP), round(p[2] * STEP), round(-p[1] * STEP), 0, *(int(round(127 * x)) for x in (n[0], n[2], -n[1])), 0, *(int(round(255 * float(x))) for x in np.clip(q, 0, 1)), 255 if tint else 0)
        data += struct.pack(f'<{len(F) * 3}H', *[i for t in F for i in t]); made[name] = (v, F, c)
        print(f'{name:6s} {len(F):4d} triangles, {len(v):4d} corners, {(np.ptp(v, axis=0) * 100).round(1)} cm')
    open(os.path.join(OUT, 'ground.bin'), 'wb').write(data); print('ground.bin', len(data) // 1024, 'KB')
    if LOOK:
        look(made)


def look(made):
    """A picture of the units side by side, in Cycles: for the eye only."""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.view_settings.view_transform = 'Standard'
    m = bpy.data.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; a = m.node_tree.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'col'; m.node_tree.links.new(a.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.8
    TINT = {'birch': 0xc9a24a, 'lime': 0xa89a4c, 'oak': 0x94683e, 'maple': 0xb5733a, 'small': 0xbf9a48, 'large': 0xab7a42}; x = 0
    for name, (v, F, c) in made.items():
        w = np.ptp(v[:, 0]); s = 0.5 / max(np.ptp(v, axis=0)); me = bpy.data.meshes.new(name); me.from_pydata((v * s + (x + 0.3, 0, 0)).tolist(), [], F); q = np.ones((len(v), 4), np.float32); q[:, :3] = lin(c) * lin(rgb(TINT.get(name, 0xffffff)))
        me.attributes.new('col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', q.ravel()); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new(name, me)); x += 0.6
    g = bpy.data.meshes.new('g'); g.from_pydata([(-5, -5, 0), (9, -5, 0), (9, 5, 0), (-5, 5, 0)], [], [(0, 1, 2, 3)]); gm = bpy.data.materials.new('g'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.09, 0.09, 0.1, 1); g.materials.append(gm); sc.collection.objects.link(bpy.data.objects.new('g', g))
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.2; l.angle = 0.03; lo = bpy.data.objects.new('s', l); lo.rotation_euler = (math.radians(55), 0, math.radians(35)); sc.collection.objects.link(lo); W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.6, 0.8, 1); W.node_tree.nodes['Background'].inputs[1].default_value = 0.7
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = x; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); d = Vector((0, -1, 0.9)); co.location = Vector((x / 2, 0, 0.03)) + d * 3; co.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = 1900, 260; sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = os.path.join(LOOK, 'ground.png'); bpy.ops.render.render(write_still=True)


main()
