"""What lies on a race track, made in Blender (Martin, 26 Dec 2026: "away from the ideal line, there is perhaps a bit of dust,
some rubber bits, fine and a few coarser. driving over them kicks up the dust and throws the rubber", then of gravel dragged onto
the road, clods of grass and soil, pine needles and cones, and the powder strewn over spilt oil: "lets build them. make everything
in blender and make sure that it is videorealistic as much as possible").

    /path/to/python-with-bpy tools/race/blender/litter.py [units] [tiles] [puffs] [--look <dir>]

Three files in public/data/litter/, for any track (src/race/litter.js):
 units.bin   the coarse bits as models, a few dozen triangles each, their shade baked into the corners: a unit after the other,
             its name, how many corners and how many of the list, then a corner each Int16 x, y, z (1/20000 m), 0; Int8 normal, 0;
             Uint8 sRGB colour, 255 where the copy's own tint takes hold, then the triangles' list, Uint16. y up, foot at 0.
 tiles.webp  the fine bits seen from straight above, thousands of modelled grains strewn over a square of TILE metres that joins on
             to itself, five kinds side by side: rubber, grit, needles, soil, powder. The top row their colour as lit by the game's own
             low sun (SUN: so each grain has its lit side and its long shadow, and the squares must lie on the map unturned), the
             bottom row, in grey, each grain's rank with its shadow's: a square strewn half as thickly shows the grains of the
             higher ranks alone, whole ones, so one picture serves any thickness.
 puffs.webp  sixteen puffs of dust as volumes: lit from the right (red), from above (green), from the left (blue); below, in grey,
             how thick.
"""
import math
import os
import struct
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Vector, noise, Matrix
from mathutils.bvhtree import BVHTree
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'data', 'litter')
args = sys.argv[1:]
LOOK = args[args.index('--look') + 1] if '--look' in args else None
want = [a for a in args if a in ('units', 'tiles', 'puffs')] or ['units', 'tiles', 'puffs']
STEP = 20000
TILE = 1.2                                       # m
PX = 512                                         # a tile's side in the file
SUN = (310.0, 21.0)                              # (the sun's way round from north, and its height, degrees: Ahvenisto's)

lin = lambda c: np.where(np.asarray(c) <= 0.04045, np.asarray(c) / 12.92, ((np.asarray(c) + 0.055) / 1.055) ** 2.4)
enc = lambda c: np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)
rgb = lambda h: np.array([(h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255])


# ------------------------------------------------------------------ shapes, as (points, faces, a colour a face)
def bm_out(bm, col):
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    v = np.array([p.co[:] for p in bm.verts]); f = [[p.index for p in q.verts] for q in bm.faces]
    bm.free()
    return v, f, [col] * len(f)


def lump(rnd, sub=2, rough=0.35, freq=1.6, flat=0.7, col=(0.2, 0.2, 0.2), keep=None):
    """A stone, a crumb, a clod: a ball pushed in and out by noise, thinned to `keep` triangles."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    o = Vector(rnd.uniform(-50, 50, 3))
    for v in bm.verts:
        n = noise.noise(v.co * freq + o) + 0.5 * noise.noise(v.co * freq * 2.3 + o)
        v.co = v.co * (1 + rough * n); v.co.z *= flat
    if keep and len(bm.faces) > keep:
        me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(ob)
        m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = keep / len(me.polygons)
        dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); bm.from_object(ob, dg)
        bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    return bm_out(bm, col)


def shard(rnd, n=11, col=(0.3, 0.3, 0.3), flat=0.62):
    """A piece of crushed stone: the hull of a few points, its long edges broken."""
    bm = bmesh.new()
    p = rnd.normal(size=(n, 3)); p /= np.linalg.norm(p, axis=1)[:, None]; p *= rnd.uniform(0.75, 1.0, (n, 1)) * np.array([1, rnd.uniform(0.62, 0.9), flat * rnd.uniform(0.8, 1.15)])
    for q in p:
        bm.verts.new(q)
    r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[g for g in set(r['geom_interior'] + r['geom_unused']) if isinstance(g, bmesh.types.BMVert)], context='VERTS')
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.055, segments=1, affect='EDGES')
    bmesh.ops.triangulate(bm, faces=bm.faces)
    return bm_out(bm, col)


def sweep(path, radii, n, col, flat=1.0, caps=True, ragged=0.0, rnd=None):
    """A strand along points: a roll of rubber, a needle, a root, a twig."""
    path = np.asarray(path, float); m = len(path); V, F = [], []
    up = np.array([0, 0, 1.0])
    for j in range(m):
        t = path[min(m - 1, j + 1)] - path[max(0, j - 1)]; t /= np.linalg.norm(t) + 1e-12
        s = np.cross(t, up if abs(t[2]) < 0.9 else np.array([1.0, 0, 0])); s /= np.linalg.norm(s); w = np.cross(s, t)
        for i in range(n):
            q = 2 * math.pi * i / n; r = radii[j] * (1 + (rnd.uniform(-ragged, ragged) if ragged else 0))
            V.append(path[j] + r * (math.cos(q) * s + flat * math.sin(q) * w))
    for j in range(m - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            F += [[a, a + n, b], [b, a + n, b + n]]
    if caps:
        for j in (0, m - 1):
            c = len(V); V.append(path[j])
            for i in range(n):
                a, b = j * n + i, j * n + (i + 1) % n
                F.append([c, a, b] if j == 0 else [c, b, a])
    return np.array(V), F, [col] * len(F)


def blade(p, way, length, wide, droop, col, tip, n=3, up=0.5):
    """A blade of grass from p: a strip that bends over and ends in a point."""
    V, F, C = [], [], []
    s = np.array([-way[1], way[0], 0.0])
    for j in range(n):
        q = j / n; c = np.asarray(p) + np.array([way[0], way[1], 0]) * length * (q - 0.12 * q * q) + np.array([0, 0, 1]) * length * (up * q - droop * q * q)
        w = wide * (1 - 0.6 * q) / 2; V += [c - s * w, c + s * w]
    q = 1.0; V.append(np.asarray(p) + np.array([way[0], way[1], 0]) * length * 0.88 + np.array([0, 0, 1]) * length * (up - droop))
    for j in range(n - 1):
        a = 2 * j; F += [[a, a + 3, a + 1], [a, a + 2, a + 3]]; k = j / (n - 1); C += [col * (1 - k) + tip * k] * 2      # (its face to the sky)
    F.append([2 * n - 1, 2 * n - 2, 2 * n]); C.append(tip)
    return np.array(V), F, C


def join(parts):
    V, F, C, o = [], [], [], 0
    for v, f, c in parts:
        V.append(np.asarray(v)); F += [[i + o for i in q] for q in f]; C += list(c); o += len(v)
    return np.concatenate(V), F, C


def moved(part, scale=1.0, turn=0.0, at=(0, 0, 0), tilt=None):
    v, f, c = part; M = np.eye(3)
    if tilt is not None:
        M = np.array(Matrix.Rotation(tilt[0], 3, 'X') @ Matrix.Rotation(tilt[1], 3, 'Y'))
    R = np.array(Matrix.Rotation(turn, 3, 'Z')) @ M
    return (v * scale) @ R.T + np.asarray(at), f, c


NEEDLE = [rgb(h) for h in (0x9a6a35, 0xa87a3e, 0x8a5a30, 0x7a5638, 0xb48a4c, 0x6f5a40, 0x5d6a35)]
SOILS = [rgb(h) for h in (0x4a3a2c, 0x3f3126, 0x57432f, 0x4d3b2a)]
GREENS = [rgb(h) for h in (0x5c7434, 0x6d8440, 0x4f6a30, 0x87904c, 0x9a9458)]


def needle(rnd, L=0.05, r=0.0008, n=3, seg=3, bend=0.12):
    """A pair of pine needles from one sheath, each bent its own way."""
    out = []
    way = rnd.uniform(0.03, 0.16); col = NEEDLE[rnd.integers(len(NEEDLE))]
    for s in (-1, 1):
        l = L * rnd.uniform(0.85, 1.0); b = bend * rnd.uniform(-1, 1); p = []
        for j in range(seg + 1):
            q = j / seg; p.append((l * q, s * way * l * q + b * l * q * q, r + 0.004 * rnd.uniform(0, 1) * q))
        out.append(sweep(p, [r * (1.25 if j == 0 else 1 - 0.5 * j / seg) for j in range(seg + 1)], n, col, caps=False))
    out.append(sweep([(-0.002, 0, r), (0.004, 0, r)], [r * 1.7, r * 1.6], n, NEEDLE[3] * 0.7, caps=True))
    return join(out)


def roll(rnd, L=1.0, r=0.16, seg=7, n=6, curl=1.2, col=None):
    """Rubber rubbered off a tyre: a strand rolled up under the shoulder, thick in the middle, frayed, curled."""
    a, p, at = rnd.uniform(0, 6.28), [], np.zeros(3); k = rnd.uniform(-curl, curl)
    for j in range(seg + 1):
        q = j / seg; p.append(at.copy()); w = a + k * (q - 0.5) * 2.2
        at = at + np.array([math.cos(w), math.sin(w), 0.0]) * L / seg
    p = np.array(p); p -= p.mean(0); p[:, 2] = r * 0.9 + rnd.uniform(0, 0.35, seg + 1) * r
    R = [r * (0.28 + 0.85 * math.sin(math.pi * (0.06 + 0.88 * j / seg)) ** 0.7) * rnd.uniform(0.75, 1.2) for j in range(seg + 1)]
    return sweep(p, R, n, col if col is not None else rgb(0x726f6b), flat=0.8, ragged=0.22, rnd=rnd)


# ------------------------------------------------------------------ the coarse bits
def u_roll(rnd):
    return moved(roll(rnd, 1.0, 0.13, 8, 6, 1.5), 0.030)                      # (3 cm long)


def u_crumb(rnd):
    v, f, c = lump(rnd, 2, 0.75, 1.5, 0.62, rgb(0x74716d), 44)
    return moved((v, f, c), 0.0085)


def u_shred(rnd):
    """A strip torn off a tread: long, flat, curled up at one end."""
    return moved(roll(rnd, 1.0, 0.085, 10, 6, 2.1, rgb(0x6a6764)), 0.085)


def u_stone(rnd):
    return moved(shard(rnd, 11, rgb(0xb9b2a9)), 0.0135)


def u_pebble(rnd):
    return moved(lump(rnd, 2, 0.34, 1.1, 0.66, rgb(0xb0a89e), 60), 0.012)


def u_clod(rnd):
    """Torn-up turf: a lump of soil with crumbs round it, the grass still on, roots hanging out."""
    parts = []
    body = lump(rnd, 3, 0.5, 1.35, 0.6, SOILS[0], 130)
    v, f, _ = body; c = [SOILS[rnd.integers(4)] * rnd.uniform(0.85, 1.15) for _ in f]
    parts.append(((v * np.array([0.052, 0.04, 0.036])) + np.array([0, 0, 0.016]), f, c))
    for _ in range(5):
        a, d = rnd.uniform(0, 6.28), rnd.uniform(0.05, 0.095)
        parts.append(moved(lump(rnd, 1, 0.5, 1.5, 0.7, SOILS[rnd.integers(4)], None), rnd.uniform(0.005, 0.012), 0, (math.cos(a) * d, math.sin(a) * d, 0.004)))
    for _ in range(26):
        a = rnd.normal(0.5, 0.9); p = (rnd.uniform(-0.035, 0.035), rnd.uniform(-0.026, 0.026), 0.026)
        g = GREENS[rnd.integers(3)]
        parts.append(blade(p, (math.cos(a), math.sin(a)), rnd.uniform(0.045, 0.105), rnd.uniform(0.0028, 0.0045), rnd.uniform(0.45, 1.0), g * 0.75, GREENS[rnd.integers(1, 5)], 3, rnd.uniform(0.35, 0.95)))
    for _ in range(7):
        a = rnd.uniform(0, 6.28); d = np.array([math.cos(a), math.sin(a), 0]); l = rnd.uniform(0.02, 0.045)
        parts.append(sweep([d * 0.035 + (0, 0, 0.012), d * (0.035 + l * 0.6) + (0, 0, 0.009), d * (0.035 + l) + (rnd.uniform(-0.01, 0.01), 0, 0.002)], [0.0011, 0.0008, 0.0004], 3, rgb(0xa08a68), caps=False))
    return join(parts)


def u_turf(rnd):
    """A handful of torn grass, lying flat, a little soil at its foot."""
    parts = [moved(lump(rnd, 1, 0.6, 1.6, 0.6, SOILS[2]), 0.011, 0, (-0.004, 0, 0.005)), moved(lump(rnd, 1, 0.6, 1.6, 0.6, SOILS[1]), 0.007, 0, (-0.014, 0.008, 0.003))]
    for _ in range(17):
        a = rnd.normal(0, 0.55); p = (rnd.uniform(-0.008, 0.008), rnd.uniform(-0.012, 0.012), rnd.uniform(0.003, 0.009))
        parts.append(blade(p, (math.cos(a), math.sin(a)), rnd.uniform(0.04, 0.1), rnd.uniform(0.0026, 0.004), rnd.uniform(0.12, 0.3), GREENS[rnd.integers(3)], GREENS[rnd.integers(1, 5)], 3, rnd.uniform(0.08, 0.3)))
    return join(parts)


def u_needles(rnd):
    """A few pairs of needles that hang together."""
    parts = []
    for k in range(6):
        parts.append(moved(needle(rnd, rnd.uniform(0.042, 0.062), 0.00095, 3, 2, 0.2), 1, rnd.uniform(0, 6.28), (rnd.uniform(-0.018, 0.018), rnd.uniform(-0.018, 0.018), 0.0012 * k), (rnd.uniform(-0.08, 0.08), rnd.uniform(-0.12, 0.02))))
    return join(parts)


def u_cone(rnd):
    """A small pine cone, open: its scales in the spiral they grow in, each a wedge with a pale boss at its tip."""
    parts = [moved(lump(rnd, 1, 0.05, 1, 1.0, rgb(0x5a4330)), 0.0085)]
    N = 46; L = 0.043; core = parts[0][0] * np.array([1.0, 1.0, 2.2]); parts[0] = (core, parts[0][1], parts[0][2])
    dark, mid, boss = rgb(0x6b4e36), rgb(0x8d6c4c), rgb(0xb09474)
    for k in range(N):
        q = (k + 0.5) / N; a = k * 2.39996; z = (q - 0.45) * L
        r = 0.0150 * math.sin(math.pi * (0.1 + 0.82 * q)) ** 0.75; lift = 0.15 + 0.95 * q; w = 0.0062 * (0.55 + 0.6 * math.sin(math.pi * q))
        d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-d[1], d[0], 0]); u = np.array([0, 0, 1.0])
        out = d * math.cos(lift) + u * math.sin(lift); top = u * math.cos(lift) - d * math.sin(lift)
        b = d * 0.005 + u * (z - 0.004); e = b + out * r
        p = [b - s * w * 0.35, b + s * w * 0.35, e + s * w * 0.62, e - s * w * 0.62, e + out * 0.0018 + top * 0.0024, e - top * 0.0022]
        parts.append((np.array(p), [[0, 1, 2], [0, 2, 3], [3, 2, 4], [1, 0, 3], [1, 3, 2], [2, 3, 5]], [dark, dark, boss, mid * 0.6, mid * 0.6, boss * 0.8]))
    v, f, c = join(parts)
    v, f, c = moved((v, f, c), 1, 0, (0, 0, 0), (0, math.pi / 2 - 0.12)); v[:, 2] -= v[:, 2].min()
    return v, f, c


def u_twig(rnd):
    """A dead twig end with two side shoots."""
    B = rgb(0x6a5a4c); P = [(-0.07, 0, 0.003), (-0.02, 0.006, 0.006), (0.03, 0.001, 0.005), (0.075, 0.012, 0.003)]
    return join([sweep(P, [0.0032, 0.0028, 0.0022, 0.0013], 5, B, ragged=0.15, rnd=rnd),
                 sweep([(-0.02, 0.006, 0.006), (0.004, 0.028, 0.009), (0.02, 0.05, 0.003)], [0.0021, 0.0016, 0.0009], 4, B * 0.9),
                 sweep([(0.025, 0.001, 0.005), (0.045, -0.014, 0.008), (0.07, -0.022, 0.002)], [0.0018, 0.0014, 0.0008], 4, B * 1.1)])


UNITS = [('roll', u_roll, 3, 1), ('crumb', u_crumb, 5, 1), ('shred', u_shred, 61, 1), ('stone', u_stone, 8, 1), ('pebble', u_pebble, 11, 1), ('clod', u_clod, 21, 0), ('turf', u_turf, 27, 0),
         ('needles', u_needles, 31, 0), ('cone', u_cone, 41, 0), ('twig', u_twig, 51, 0)]


def shade(v, f, rays=48, reach=0.05):
    """How open the sky is over each corner, the ground under the thing counted in: a corner a face."""
    tree = BVHTree.FromPolygons([Vector(p) for p in v], f, all_triangles=False)
    rnd = np.random.default_rng(1); out = []
    dirs = rnd.normal(size=(rays * 2, 3)); dirs /= np.linalg.norm(dirs, axis=1)[:, None]
    # a corner's normal: the mean of the faces round it, but not over a sharp edge
    fn = []
    for q in f:
        a, b, c = v[q[0]], v[q[1]], v[q[2]]; n = np.cross(b - a, c - a); fn.append(n)
    fn = np.array(fn); un = fn / (np.linalg.norm(fn, axis=1)[:, None] + 1e-15)
    at = {}
    for i, q in enumerate(f):
        for p in q:
            at.setdefault(p, []).append(i)
    size = np.abs(v).max()
    for i, q in enumerate(f):
        row = []
        for p in q:
            n = sum((fn[j] for j in at[p] if un[j] @ un[i] > 0.55), np.zeros(3)); n = n / (np.linalg.norm(n) + 1e-15)
            o = v[p] * 0.92 + v[q].mean(0) * 0.08 + un[i] * size * 0.004; hit = 0.0; tot = 0.0
            for d in dirs:
                w = d @ n
                if w <= 0.02:
                    continue
                tot += w
                if d[2] < 0 and -o[2] / d[2] < reach:
                    hit += w * 0.8; continue                                    # (the road under it)
                if tree.ray_cast(Vector(o), Vector(d), reach)[0] is not None:
                    hit += w
            row.append((n, 1 - hit / max(tot, 1e-6)))
        out.append(row)
    return out


def units(what=None, file='units.bin', out=OUT):
    """what: (name, a function of a random generator that gives points, faces and a colour a face (or one a corner), the seed, 1 where a copy's own tint colours it)."""
    what = what or UNITS
    data = bytearray(struct.pack('<I', len(what))); made = {}
    for name, make, seed, tint in what:
        v, f, c = make(np.random.default_rng(seed)); v = np.asarray(v)
        v[:, 2] -= max(0, v[:, 2].min())
        # triangles alone
        F, C = [], []
        for q, col in zip(f, c):
            for k in range(1, len(q) - 1):
                F.append([q[0], q[k], q[k + 1]]); C.append(col if np.ndim(col) == 1 else np.asarray(col)[[0, k, k + 1]])
        sh = shade(v, F); seen = {}; verts = []; index = []
        for t, col, row in zip(F, C, sh):
            for h, (p, (n, s)) in enumerate(zip(t, row)):
                k = 0.34 + 0.66 * s; rgb8 = tuple(int(round(255 * min(1, max(0, float(x))))) for x in enc(lin(col if np.ndim(col) == 1 else col[h]) * k))
                key = (p, tuple(int(round(127 * x)) for x in n), rgb8)
                if key not in seen:
                    seen[key] = len(verts); verts.append(key)
                index.append(seen[key])
        nm = name.encode(); data += struct.pack('<B', len(nm)) + nm + struct.pack('<II', len(verts), len(index))
        for p, n, col in verts:
            x, y, z = v[p]                                                       # (Blender's z is the game's y; its y the game's -z)
            data += struct.pack('<hhhh bbbb BBBB', round(x * STEP), round(z * STEP), round(-y * STEP), 0, n[0], n[2], -n[1], 0, *col, 255 if tint else 0)
        data += struct.pack(f'<{len(index)}H', *index)
        print(f'{name:8s} {len(index) // 3:4d} triangles, {len(verts):4d} corners, {np.ptp(v, axis=0) * 100} cm')
        made[name] = (v, F, C)
    os.makedirs(out, exist_ok=True); open(os.path.join(out, file), 'wb').write(data)
    print(file, len(data) // 1024, 'KB')
    return made


# ------------------------------------------------------------------ the fine bits, strewn and seen from above
def clumps(rnd, n, k, thin):
    """n places over the square, thicker in clumps (a noise that joins on at the edges)."""
    g = 24; f = np.zeros((g, g)); yy, xx = np.mgrid[0:g, 0:g] / g
    for _ in range(9):
        a, b = rnd.integers(-3, 4, 2); f += np.cos(2 * math.pi * (a * xx + b * yy + rnd.uniform()))
    f = (f - f.min()) / np.ptp(f); f = thin + (1 - thin) * f ** k; out = []
    while len(out) < n:
        x, y = rnd.uniform(size=2)
        if rnd.uniform() < f[int(y * g), int(x * g)]:
            out.append((x * TILE, y * TILE))
    return np.array(out)


def strew(rnd, protos, n, size, col, k=1.6, thin=0.25, lie=0.0, power=2.0, flat=None):
    """n copies of the prototypes, each its own size between the two (many small, few large), turn, colour and rank."""
    P = clumps(rnd, n, k, thin); out = []
    for i in range(n):
        s = size[0] + (size[1] - size[0]) * rnd.uniform() ** power; pr = protos[rnd.integers(len(protos))]
        c = col[rnd.integers(len(col))] * rnd.uniform(0.75, 1.25)
        tilt = (rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25)) if flat is None else flat
        v, f, cc = moved(pr, s, rnd.uniform(0, 2 * math.pi), (0, 0, 0), tilt)
        v[:, 2] -= v[:, 2].min(); v[:, 2] += rnd.uniform(0, lie); v[:, :2] += P[i]
        out.append((v, f, c if cc is None else None, cc, rnd.uniform()))
    return out


def mesh_of(name, things, flat=False):
    """One mesh of all of them with their copies over the edges, each corner's colour and rank; `flat`: laid down as their shadows."""
    V, F, C, R, o = [], [], [], [], 0
    az, el = math.radians(SUN[0]), math.radians(SUN[1]); away = np.array([-math.sin(az), -math.cos(az)]) / math.tan(el)       # (Blender: x east, y north)
    pad = 0.12
    for v, f, c, cc, r in things:
        x0, y0 = v[:, 0].min(), v[:, 1].min(); x1, y1 = v[:, 0].max(), v[:, 1].max()
        for dx in (-TILE, 0, TILE):
            for dy in (-TILE, 0, TILE):
                if x1 + dx < -pad or x0 + dx > TILE + pad or y1 + dy < -pad or y0 + dy > TILE + pad:
                    continue
                w = v + np.array([dx, dy, 0])
                if flat:
                    w = np.column_stack([w[:, 0] + away[0] * w[:, 2], w[:, 1] + away[1] * w[:, 2], np.full(len(w), 1e-5 + 4e-5 * r)])
                V.append(w); F += [[i + o for i in q] for q in f]; o += len(v)
                C += [c] * len(f) if cc is None else list(cc); R += [r] * len(f)
    me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(V).tolist(), [], F); me.update()
    col = me.attributes.new('col', 'FLOAT_COLOR', 'FACE'); a = np.ones((len(F), 4), np.float32); a[:, :3] = lin(np.array(C)); col.data.foreach_set('color', a.ravel())
    rk = me.attributes.new('rank', 'FLOAT', 'FACE'); rk.data.foreach_set('value', np.array(R, np.float32))
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob


def mat(name, kind):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear()
    o = t.nodes.new('ShaderNodeOutputMaterial'); a = t.nodes.new('ShaderNodeAttribute')
    if kind == 'lit':
        a.attribute_name = 'col'; b = t.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.85
        t.links.new(a.outputs['Color'], b.inputs['Base Color'])
    elif kind == 'rank':
        a.attribute_name = 'rank'; b = t.nodes.new('ShaderNodeEmission'); s = t.nodes.new('ShaderNodeMath'); s.operation = 'MULTIPLY_ADD'; s.inputs[1].default_value = 0.65; s.inputs[2].default_value = 0.35
        t.links.new(a.outputs['Fac'], s.inputs[0]); t.links.new(s.outputs[0], b.inputs['Color'])
    elif kind == 'white':
        b = t.nodes.new('ShaderNodeEmission')
    elif kind == 'black':
        b = t.nodes.new('ShaderNodeEmission'); b.inputs['Color'].default_value = (0, 0, 0, 1)
    else:
        b = t.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs['Color'].default_value = (0.07, 0.07, 0.072, 1)
    t.links.new(b.outputs[0], o.inputs[0])
    return m


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.view_settings.view_transform = 'Raw'; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'
    sc.render.film_transparent = True; sc.cycles.use_denoising = False
    return sc


def shot(sc, res, spp, box=1.0):
    sc.render.resolution_x = sc.render.resolution_y = res; sc.render.resolution_percentage = 100; sc.cycles.samples = spp; sc.cycles.filter_width = box; sc.cycles.pixel_filter_type = 'BOX'
    path = f'/tmp/litter-shot-{os.getpid()}.exr'; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path); a = np.array(im.pixels[:], np.float32).reshape(res, res, 4)[::-1]; bpy.data.images.remove(im)
    return a                                                                    # (its first row the north edge)


def sun_and_sky(sc, sun=3.4, sky=0.75):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.86, 0.93, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = sky
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = sun; l.angle = 0.012; l.color = (1, 0.97, 0.92); o = bpy.data.objects.new('sun', l); sc.collection.objects.link(o)
    az, el = math.radians(SUN[0]), math.radians(SUN[1]); d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()


def kinds():
    R = lambda s: np.random.default_rng(s)
    r = R(100); unit = lambda p: (p[0] / np.ptp(p[0][:, :2], axis=0).max(), p[1], None)                   # (a metre long, for `size` to say)
    crumbs = [unit(lump(r, 1, 0.7, 1.5, 0.6)) for _ in range(9)]; rolls = [unit(roll(r, 1.0, r.uniform(0.08, 0.15), 7, 6, 2.0)) for _ in range(14)]
    flakes = [unit(lump(r, 2, 0.8, 1.2, 0.22, (0, 0, 0), 60)) for _ in range(6)]
    stones = [unit(shard(r, 10)) for _ in range(14)]; grains = [unit(shard(r, 7)) for _ in range(9)]
    lumps = [unit(lump(r, 2, 0.6, 1.4, 0.7)) for _ in range(9)]
    pairs = []
    for _ in range(26):
        v, f, c = needle(r, 1.0, 0.021, 3, 4, 0.22); v[:, 2] = np.abs(v[:, 2]); pairs.append((v, f, None))
    blades = []
    for _ in range(12):
        v, f, c = blade((0, 0, 0.02), (1, 0), 1.0, r.uniform(0.045, 0.08), r.uniform(0.0, 0.12), np.zeros(3), np.zeros(3), 5, r.uniform(0.0, 0.16)); v[:, 1] += r.uniform(-0.3, 0.3) * v[:, 0] ** 2; blades.append((v, f, None))
    DARK = [rgb(h) for h in (0x2a292a, 0x343233, 0x242324, 0x3b3835)]
    GRAN = [rgb(h) for h in (0x8f8a86, 0x9d958d, 0x7c7978, 0xa8a199, 0x8c7469, 0x6d6a69, 0xb8b2a8)]
    SAND = [rgb(h) for h in (0x9a8a74, 0x8a7c6a, 0xa89a84, 0x77706a)]
    PALE = [rgb(h) for h in (0xb5aa99, 0xa89d8d, 0xc0b6a6, 0x9c9486)]
    BARK = [rgb(h) for h in (0x6d4f3a, 0x82603f, 0x5a4636)]
    q = R(7)
    yield 'rubber', strew(q, crumbs, 1500, (0.0022, 0.0058), DARK, 1.8, 0.2, 0, 1.6) + strew(q, rolls, 330, (0.006, 0.021), DARK, 1.6, 0.25, 0.0006, 1.8, (0, 0)) + strew(q, flakes, 46, (0.009, 0.024), DARK, 1.4, 0.3)
    q = R(17)
    yield 'grit', strew(q, grains, 3400, (0.0022, 0.005), SAND + GRAN[:3], 1.6, 0.2, 0, 1.5) + strew(q, stones, 420, (0.005, 0.0125), GRAN, 1.6, 0.2, 0, 1.6) + strew(q, stones, 34, (0.013, 0.022), GRAN, 1.3, 0.3)
    q = R(27)
    yield 'needles', strew(q, pairs, 400, (0.034, 0.064), NEEDLE, 1.5, 0.22, 0.002, 1.0, (0, 0)) + strew(q, flakes, 150, (0.004, 0.014), BARK, 1.4, 0.3) + strew(q, crumbs, 500, (0.002, 0.004), BARK, 1.4, 0.3)
    q = R(37)
    yield 'soil', strew(q, lumps, 1700, (0.0022, 0.008), SOILS, 1.9, 0.15, 0, 1.8) + strew(q, lumps, 95, (0.009, 0.022), SOILS, 1.6, 0.2, 0, 1.6) + strew(q, blades, 150, (0.018, 0.07), GREENS, 1.5, 0.2, 0.002, 1.2, (0, 0))
    q = R(47)
    yield 'powder', strew(q, grains, 5200, (0.0022, 0.005), PALE, 1.3, 0.3, 0, 1.3) + strew(q, crumbs, 300, (0.005, 0.009), PALE, 1.3, 0.3, 0, 1.4)


def tiles():
    big = 2; res = PX * big; cols, ranks = [], []
    for name, things in kinds():
        sc = fresh(); lit, rk, wh, bl, gr = (mat(k, k) for k in ('lit', 'rank', 'white', 'black', 'ground'))
        ob = mesh_of(name, things); ob.data.materials.append(lit); sh = mesh_of(name + '-shadow', things, True); sh.data.materials.append(rk); sh.hide_render = True
        g = bpy.data.meshes.new('g'); g.from_pydata([(-1, -1, 0), (3, -1, 0), (3, 3, 0), (-1, 3, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('g', g); sc.collection.objects.link(go); g.materials.append(gr)
        cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = TILE; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); co.location = (TILE / 2, TILE / 2, 1); sc.camera = co
        sun_and_sky(sc)
        beauty = shot(sc, res, 28, 1.0)[:, :, :3]
        ob.data.materials[0] = wh; g.materials[0] = bl; mask = shot(sc, res, 1, 0.01)[:, :, 0] > 0.5
        ob.data.materials[0] = rk; sh.hide_render = False; rank = shot(sc, res, 1, 0.01)[:, :, 0]
        # the ground beside a grain takes the grains' mean colour, a grain's shadow is black; then half the size, a thin thing kept whole
        mean = beauty[mask].mean(0); c = np.where(mask[:, :, None], beauty, 0); on = rank > 0.1
        # (how much of the sun and sky a flat white sheet gets here is 1: the game puts its own light back)
        flat = (3.4 * math.sin(math.radians(SUN[1])) / math.pi * math.pi + 0.75 * math.pi) / math.pi
        c, mean = c / flat, mean / flat
        F = lambda a: a.reshape(PX, big, PX, big, -1)
        w = F(on.astype(np.float32)[:, :, None]).sum((1, 3)); half = F(c * on[:, :, None]).sum((1, 3)) / np.maximum(w, 1)
        half = np.where(w > 0, half, mean); rmax = F(rank[:, :, None]).max((1, 3))[:, :, 0]; cov = w[:, :, 0] / big ** 2
        cols.append(half); ranks.append(rmax * (0.62 + 0.38 * cov))
        share = on.mean(); print(f'{name:8s} {len(things)} grains, {100 * share:.1f} % of the square with their shadows, {100 * mask.mean():.1f} % without; mean colour {enc(mean).round(3)}')
    top = np.concatenate(cols, 1); low = np.concatenate(ranks, 1)[:, :, None].repeat(3, 2)
    img = np.concatenate([enc(np.clip(top, 0, 1)), np.clip(low, 0, 1)], 0)
    Image.fromarray((img * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, 'tiles.webp'), quality=88, method=6)
    print('tiles.webp', os.path.getsize(os.path.join(OUT, 'tiles.webp')) // 1024, 'KB', img.shape)


# ------------------------------------------------------------------ the dust, as volumes
def even(a, s=1.5):
    k = np.exp(-0.5 * (np.arange(-5, 6) / s) ** 2); k /= k.sum()
    for ax in (0, 1): a = np.apply_along_axis(lambda r: np.convolve(r, k, 'same'), ax, a)
    return a


def puffs(cell=96):
    top, low = [], []
    for j in range(4):
        a, b = [], []
        for i in range(4):
            k = j * 4 + i; sc = fresh(); sc.cycles.volume_bounces = 2; sc.cycles.max_bounces = 4; sc.cycles.volume_biased = True; sc.cycles.volume_step_rate = 2.0; sc.cycles.volume_max_steps = 64
            bpy.ops.mesh.primitive_cube_add(size=2.0); ob = bpy.context.object
            m = bpy.data.materials.new('v'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = lambda kind: t.nodes.new(kind)
            o, vol, co = N('ShaderNodeOutputMaterial'), N('ShaderNodeVolumePrincipled'), N('ShaderNodeTexCoord')
            n1 = N('ShaderNodeTexNoise'); n1.noise_dimensions = '4D'; n1.inputs['W'].default_value = 7.3 * k; n1.inputs['Scale'].default_value = 1.7; n1.inputs['Detail'].default_value = 7; n1.inputs['Roughness'].default_value = 0.62; n1.inputs['Distortion'].default_value = 0.35
            ln = N('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; t.links.new(co.outputs['Object'], n1.inputs['Vector']); t.links.new(co.outputs['Object'], ln.inputs[0])
            # thick in the middle, torn by the noise towards its edge
            ma = N('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = -1.25; ma.inputs[2].default_value = 0.62; t.links.new(ln.outputs['Value'], ma.inputs[0])
            mb = N('ShaderNodeMath'); mb.operation = 'MULTIPLY_ADD'; mb.inputs[1].default_value = 2.5; mb.inputs[2].default_value = -1.0; t.links.new(n1.outputs['Fac'], mb.inputs[0])
            ad = N('ShaderNodeMath'); ad.operation = 'ADD'; ad.use_clamp = True; t.links.new(ma.outputs[0], ad.inputs[0]); t.links.new(mb.outputs[0], ad.inputs[1])
            mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 5.0; t.links.new(ad.outputs[0], mu.inputs[0]); t.links.new(mu.outputs[0], vol.inputs['Density'])
            vol.inputs['Color'].default_value = (0.92, 0.92, 0.92, 1); vol.inputs['Anisotropy'].default_value = 0.2; t.links.new(vol.outputs[0], o.inputs['Volume']); ob.data.materials.append(m)
            cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 2.0; cx = bpy.data.objects.new('c', cam); sc.collection.objects.link(cx); cx.location = (0, 0, 4); sc.camera = cx
            l = bpy.data.lights.new('s', 'SUN'); l.energy = math.pi; l.angle = 0.1; lo = bpy.data.objects.new('s', l); sc.collection.objects.link(lo); ch = []
            for d in ((1, 0, 0.25), (0, 1, 0.25), (-1, 0, 0.25)):
                lo.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); s = shot(sc, cell, 14, 1.5); al = s[:, :, 3]; ch.append(s[:, :, 0])
            # (few samples and a soft thing: the grain is evened, its light weighed by how thick it is there)
            al = even(al); ch = [np.where(al > 0.01, even(c) / np.maximum(al, 0.01), 0.0) for c in ch]
            yy, xx = np.mgrid[0:cell, 0:cell]; e = np.clip((1 - np.hypot((xx + 0.5) / cell * 2 - 1, (yy + 0.5) / cell * 2 - 1)) / 0.12, 0, 1)
            a.append(np.stack(ch, 2)); b.append(al * e * e * (3 - 2 * e))
        top.append(np.concatenate(a, 1)); low.append(np.concatenate(b, 1))
    T, L = np.concatenate(top, 0), np.concatenate(low, 0); print('puffs lit', np.percentile(T[L > 0.2], [5, 50, 95]).round(3), 'thick', np.percentile(L[L > 0.05], [50, 95, 100]).round(3))
    T = np.clip(T / np.percentile(T[L > 0.2], 99), 0, 1); T = np.where(L[:, :, None] > 0.02, T, T[L > 0.2].mean())
    img = np.concatenate([T, L[:, :, None].repeat(3, 2)], 0)
    Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, 'puffs.webp'), quality=90, method=6)
    print('puffs.webp', os.path.getsize(os.path.join(OUT, 'puffs.webp')) // 1024, 'KB', img.shape)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if 'units' in want:
        made = units()
        if LOOK:                                                                     # a picture of them side by side
            sc = fresh(); sc.view_settings.view_transform = 'Standard'; lit = mat('lit', 'lit'); gr = mat('ground', 'ground'); x = 0
            for name, (v, F, C) in made.items():
                w = np.ptp(v[:, 0]); s = 0.1 / max(np.ptp(v, axis=0)); x += 0.065; me = bpy.data.meshes.new(name); me.from_pydata((v * s + np.array([x, 0, 0])).tolist(), [], F); a = me.attributes.new('col', 'FLOAT_COLOR', 'FACE')
                q = np.ones((len(F), 4), np.float32); q[:, :3] = lin(np.array(C)); a.data.foreach_set('color', q.ravel()); me.materials.append(lit); sc.collection.objects.link(bpy.data.objects.new(name, me)); x += 0.065
            g = bpy.data.meshes.new('g'); g.from_pydata([(-5, -5, 0), (5, -5, 0), (5, 5, 0), (-5, 5, 0)], [], [(0, 1, 2, 3)]); g.materials.append(gr); sc.collection.objects.link(bpy.data.objects.new('g', g))
            sun_and_sky(sc); cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = x; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); d = Vector((0, -1, 0.9)); co.location = Vector((x / 2, 0, 0.02)) + d * 2; co.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); sc.camera = co
            sc.render.image_settings.file_format = 'PNG'; sc.render.resolution_x, sc.render.resolution_y = 1700, 300; sc.cycles.samples = 40; sc.render.filepath = os.path.join(LOOK, 'units.png'); bpy.ops.render.render(write_still=True)
    if 'tiles' in want:
        tiles()
    if 'puffs' in want:
        puffs()
