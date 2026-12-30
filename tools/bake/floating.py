"""What hangs in the air at a city's Blender places (Martin, 30 Dec 2026, of Helsinki: "Some fences barriers and bollards low poles hanging in the air").
    python tools/bake/floating.py hel|hml|riga|tln|tartu|rpl [place ...]        (needs mathutils, which comes with bpy; writes nothing; some minutes a city, a second or two a place)
Two faults, both in the recipes: a post, bollard or lamp whose foot ends over the ground (set at ONE height, that of a middle or a floor, where the ground falls away), and a
wall with a face to one side alone, seen from its other side: the page does not draw it there, so its coping, rail and posts hang by themselves. Against the drawn ground of the
map's squares, the models of all places near and the map's own houses. Behind each: a view for tools/hel/shots.mjs. What hangs
there in life too (a lamp on a wire, a sign off its wall by a hand, a car on a lift) is told as well: look before mending."""
import gzip
import json
import math
import os
import struct
import sys

import bpy  # noqa: F401 (brings mathutils)
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); S, G = 640, -800
city, only = sys.argv[1], sys.argv[2:]
DATA = os.path.join(ROOT, 'public/data', '' if city == 'tartu' else city)
AREAS = json.load(open(f'{ROOT}/src/world/{city}/remaster.json'))
GAP, LOW = 0.12, 3.0                                                             # (m of air under a foot that count; how high over the ground a thing is still looked at)
FLAT = {'glow', 'skid', 'line', 'pool', 'floor', 'setts', 'slabs', 'pavers', 'cobbles', 'flags', 'tarmac', 'grit', 'lawn'}
BOTH = {'net', 'sheet', 'rust', 'mesh', 'twine', 'clear', 'leaf', 'leaves', 'glow', 'light', 'line', 'skid', 'neon'}
_sq = {}


def square(sx, sz):
    if (sx, sz) not in _sq:
        f = f'{DATA}/sec/{sx}_{sz}.kvs'; r = None
        if os.path.exists(f):
            b = open(f, 'rb').read(); b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
            nv = struct.unpack('<8I', b[:32])[4]; hn, sn, dn = (321, 640, 1281) if len(b) > 32 + 321 * 321 * 2 + 640 * 640 + 1281 * 1281 else (161, 320, 641)
            o = 32 + hn * hn * 2 + sn * sn + dn * dn; P = np.frombuffer(b, np.int16, nv * 3, o).reshape(-1, 3); B = np.frombuffer(b, np.int16, nv, o + nv * 13)
            r = (np.frombuffer(b, np.uint16, hn * hn, 32).reshape(hn, hn) * 0.01 - 100, np.stack([P[:, 0] * .05 + G + sx * S, P[:, 1] * .01, P[:, 2] * .05 + G + sz * S], 1).reshape(-1, 3, 3), B[::3])
        _sq[sx, sz] = r
    return _sq[sx, sz]


def ground(x, z):
    sx, sz = int((x - G) // S), int((z - G) // S); q = square(sx, sz)
    if not q: return None
    H = q[0]; n = H.shape[0] - 1; r = S / n; a, b = (x - G - sx * S) / r, (z - G - sz * S) / r; i, j = min(int(a), n - 1), min(int(b), n - 1); f, g = a - i, b - j
    return float((H[j, i] * (1 - f) + H[j, i + 1] * f) * (1 - g) + (H[j + 1, i] * (1 - f) + H[j + 1, i + 1] * f) * g)


def bake(name):
    """A place's shapes: [(model, part, corners [n, 3] on the map, triangles [t, 3])]."""
    f = f'{DATA}/bake/{name}.bin'
    if not os.path.exists(f): return []
    b = open(f, 'rb').read(); b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
    n0 = struct.unpack('<I', b[:4])[0]; at = np.array(AREAS[name]['at'], float); out = []
    for q in json.loads(b[4:4 + n0]):
        o = 4 + n0 + q['off']; n, t = q['n'], q['t']; P = np.frombuffer(b, np.int16, n * 3, o).reshape(-1, 3) / 200 + at
        for k in (n * 6, n * 4, n * 4, n * 4, *([n * 4] if q.get('lm') else [])): o += (k + 3) & ~3
        out.append((q['model'], q['part'], P, np.frombuffer(b, np.uint16 if n < 65536 else np.uint32, t * 3, o).reshape(-1, 3).astype(np.int64)))
    return out


from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

BOX = {n: (a['at'][0], a['at'][2]) for n, a in AREAS.items()}
total = 0
for name, area in AREAS.items():
    if only and name not in only: continue
    own = [q for q in bake(name) if not q[0].endswith('far') and q[0] in area.get('models', [q[0]])]
    if not own: continue
    T, part, mine = [], [], []
    for m, p, P, I in own: T.append(P[I]); part += [p] * len(I); mine.append(np.ones(len(I), bool))
    lo, hi = np.concatenate(T).reshape(-1, 3).min(0), np.concatenate(T).reshape(-1, 3).max(0)
    for o in AREAS:                                                              # (the places beside it, and the map's houses that nobody hides)
        if o != name and math.hypot(BOX[o][0] - area['at'][0], BOX[o][1] - area['at'][2]) < 260:
            for m, p, P, I in bake(o):
                if m.endswith('far') or m not in AREAS[o].get('models', [m]) or P[:, 0].min() > hi[0] + 5 or P[:, 0].max() < lo[0] - 5 or P[:, 2].min() > hi[2] + 5 or P[:, 2].max() < lo[2] - 5: continue
                T.append(P[I]); part += [p] * len(I); mine.append(np.zeros(len(I), bool))
    hide = {h['base'] for h in area.get('houses', [])}
    for sx in range(int((lo[0] - G) // S), int((hi[0] - G) // S) + 1):
        for sz in range(int((lo[2] - G) // S), int((hi[2] - G) // S) + 1):
            q = square(sx, sz)
            if not q or not len(q[1]): continue
            c = q[1].mean(1); g = (c[:, 0] > lo[0] - 5) & (c[:, 0] < hi[0] + 5) & (c[:, 2] > lo[2] - 5) & (c[:, 2] < hi[2] + 5) & ~np.isin(q[2], list(hide)); X = q[1][g]
            T.append(X); part += ['house'] * len(X); mine.append(np.zeros(len(X), bool))
    T, mine, part = np.concatenate(T).astype(float), np.concatenate(mine), np.array(part)
    n = len(T); tree = BVHTree.FromPolygons([Vector(v) for v in T.reshape(-1, 3)], [(i * 3, i * 3 + 1, i * 3 + 2) for i in range(n)])
    # the shapes that hang together
    key = np.unique(np.round(T.reshape(-1, 3) * 100).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1); tri = np.repeat(np.arange(n), 3)
    _, lab = connected_components(coo_matrix((np.ones(n * 3), (tri, n + key)), shape=(n + key.max() + 1,) * 2)); lab = np.unique(lab[:n], return_inverse=True)[1]
    k = lab.max() + 1; a, b = np.full((k, 3), 1e9), np.full((k, 3), -1e9); np.minimum.at(a, lab, T.min(1)); np.maximum.at(b, lab, T.max(1)); size = b - a
    who = np.zeros(k, int); who[lab] = np.arange(n); found = []
    down = Vector((0, -1, 0))
    # what stands on the ground, on a house or on what stands there; a chain, a rail or a coping bears only what is over it, never the post beside it
    thin = (size[:, 1] < 0.4) & (np.maximum(size[:, 0], size[:, 2]) > 1.2) & ~np.isin(part[who], list(FLAT)); low = np.zeros(k, bool); firm = np.zeros(k, bool); firm[lab[~mine]] = True
    V, at = np.unique(np.round(T.reshape(-1, 3), 2), axis=0, return_index=True); vl = lab[at // 3]; vg = np.array([v if (v := ground(x, z)) is not None else 1e9 for x, z in V[:, [0, 2]]]) if len(V) < 4e5 else None
    if vg is None: print(name, 'too large'); continue
    np.logical_or.at(firm, vl, V[:, 1] < vg + GAP); np.logical_or.at(low, vl, V[:, 1] < vg + LOW + 1)
    pairs = set(); more = [(Vector(p), l) for p, l in zip(V[low[vl]], vl[low[vl]])]
    for t in np.flatnonzero(low[lab] & mine):                                    # (long triangles: points along them too)
        P = T[t]; L = max(np.linalg.norm(P[i] - P[i - 1]) for i in range(3))
        if L > 0.25:
            for i in range(3): m = min(12, int(np.linalg.norm(P[i] - P[i - 1]) / 0.2)); more += [(Vector(P[i - 1] + (P[i] - P[i - 1]) * (q + 1) / (m + 1)), lab[t]) for q in range(m)]
    for p, l in more:
        for _, _, i, d in tree.find_nearest_range(p, 0.045):
            if lab[i] != l: pairs.add((min(l, lab[i]), max(l, lab[i])))
    near = [[] for _ in range(k)]
    for p, q in pairs: near[p].append(q); near[q].append(p)
    todo = list(np.flatnonzero(firm))
    while todo:
        j = todo.pop()
        for c in near[j]:
            if not firm[c] and (not thin[j] or a[c][1] > b[j][1] - 0.12): firm[c] = True; todo.append(c)
    for c in range(k):
        w = who[c]; h = size[c][1]; wide = max(size[c][0], size[c][2])
        if firm[c] or not mine[w] or part[w] in FLAT | {'lamp', 'light', 'sheet'} or h < 0.4 or wide > 1.6 or h < 0.7 * wide: continue
        x, z, y = (a[c][0] + b[c][0]) / 2, (a[c][2] + b[c][2]) / 2, a[c][1]; g = ground(x, z)
        if g is None or not GAP < y - g < LOW: continue
        if any(lab[i] != c and not thin[lab[i]] and size[lab[i]][1] > 0.7 for q in (0.2, 0.7) for _, _, i, d in tree.find_nearest_range(Vector((x, y + h * q, z)), wide / 2 + 0.25)): continue      # (a part of something, a hair off it)
        if any(lab[i] != c and N1[1] ** 2 > 0.3 for _, N1, i, d in tree.find_nearest_range(Vector((x, y - 0.02, z)), wide / 2 + 0.05)) and tree.ray_cast(Vector((x, y - 0.005, z)), down, 0.14)[0] is not None: continue
        eye = None                                                              # (somewhere it can be seen from, for a picture of it)
        for q in range(16):
            ex, ez = x + 6 * math.cos(q * math.pi / 8), z + 6 * math.sin(q * math.pi / 8); e = ground(ex, ez)
            if e is None: continue
            f = tree.ray_cast(Vector((ex, y + 2.5, ez)), down, 9)[0]; p = Vector((ex, max(e, f.y if f else -999) + 1.6, ez)); v = Vector((x, y + h / 2, z)) - p
            if tree.ray_cast(p, v.normalized(), v.length - wide - 0.1)[0] is None: eye = (ex, ez); break
        found.append(('post', part[w], x, z, y - g, eye))
    # a wall seen from behind, by somebody who stands out of doors there
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(N, axis=1) / 2; N = N / np.maximum(A, 1e-9)[:, None] / 2
    M = T.mean(1); up = Vector((0, 1, 0))
    for i in np.flatnonzero(mine & (np.abs(N[:, 1]) < 0.4) & (A > 0.12) & ~np.isin(part, list(BOTH))):
        nx, nz = N[i][0], N[i][2]; l = math.hypot(nx, nz); nx, nz = nx / l, nz / l; g = ground(M[i][0], M[i][2])
        if g is None or M[i][1] - g > LOW + 1: continue
        for D in (2.0, 4.0, 7.0):
            ex, ez = M[i][0] - nx * D, M[i][2] - nz * D; e = ground(ex, ez)
            if e is None: continue
            f, _, _, fd = tree.ray_cast(Vector((ex, M[i][1] + 1.0, ez)), down, 30); foot = max(e, f.y if f else -999)
            if foot > M[i][1] + 1.0: continue
            q = Vector((ex, foot + 1.5, ez)); v = Vector(M[i]) - q; d = v.length; v.normalize()
            if any((ground(*(M[i][[0, 2]] + (np.array([ex, ez]) - M[i][[0, 2]]) * s)) or -99) > M[i][1] + (q.y - M[i][1]) * s for s in (0.02, 0.1, 0.25, 0.5, 0.75)): continue
            hit = tree.ray_cast(q, v, d - 0.01)
            if hit[0] is not None or tree.ray_cast(q, up, 60)[0] is not None: continue
            # (a free wall: over it one looks out, or it is the inside of a house nobody gets into)
            if tree.ray_cast(q, (Vector((M[i][0], foot + 4.5, M[i][2])) - q).normalized(), d + 6)[0] is not None or tree.ray_cast(Vector((M[i][0] + nx * 0.4, foot + 1.2 + LOW, M[i][2] + nz * 0.4)), up, 60)[0] is not None: continue
            found.append(('back', part[i], M[i][0], M[i][2], M[i][1] - g, (ex, ez))); break
    # told by spots of 8 m
    spots = {}
    for kind, p, x, z, h, eye in found: spots.setdefault((kind, p, round(x / 8), round(z / 8)), []).append((x, z, h, *(eye or (0, 0))))
    total += len(found)
    for (kind, p, *_), l in sorted(spots.items(), key=lambda s: -len(s[1])):
        l = np.array(l)
        if kind == 'back' and len(l) < 2: continue
        print(f'{name:14} {"foot in the air" if kind == "post" else "seen from behind"}  {len(l):3} x {p:8} at {l[:, 0].mean():.0f}, {l[:, 1].mean():.0f}  {l[:, 2].min():.2f} to {l[:, 2].max():.2f} m over the ground{f"   {l[0, 3]:.0f},1.6,{l[0, 4]:.0f},{l[0, 0]:.0f},{max(0.6, l[0, 2]):.1f},{l[0, 1]:.0f}" if l[0, 3] else ""}', flush=True)
print(f'{city}: {total}')
