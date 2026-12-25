"""What lies on the road and on the walls of the Helsinki Thunder circuit, modelled in Blender and brought down to one flat picture (Martin,
26 Dec 2026, of a list of street-race details: "do 1, 2, 3, 4 in blender of course and just a touch of 4 in some parts of the track", and
"make everything in belnder and make sure that it is videorealistic as much as possible"):
1 manhole covers, valve caps and drain grates; 2 leaves and litter blown to the walls' foot; 3 scrapes, tyre marks, car paint and broken
edges on the concrete; 4 old lines covered with darker paint.

    /path/to/python-with-bpy tools/hel/thunder/blender/marks.py [names of tiles]       # a minute; with names: only those, as a look in /tmp

Each tile is a real shape in metres (a lid's studs and letters, a grate's bars over its sump, leaf upon leaf, concrete with pieces out of it)
seen from straight above: Blender says how high every point is, what it is and how much sky it sees; the colours, the wear (what stands
highest is rubbed bright), the relief and the gloss are worked out from that. So the game lays a tile as one flat sheet that takes the low sun
as the shape would.
-> tools/hel/thunder/marks.png (colour, cover), marks-n.png (which way it leans, how rough, how metal); basisu makes the KTX2s of them
   (README); src/world/hel/thunder-marks.json: where each tile lies, in pixels, and how large it is, in metres.
"""
import json
import math
import os
import random
import sys

import bpy                                                        # noqa: E402
import cv2                                                        # noqa: E402
import numpy as np                                                # noqa: E402
from PIL import Image                                             # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..')); TMP = '/tmp/thunder-marks'
ONLY = [a for a in sys.argv[1:] if not a.startswith('-')]
W, H = 2048, 1024
# the tiles: [x, y, w, h] in the picture, [m, m] on the ground (a wall's tile lies along it, its top up)
TILES = {
    'lida': ([0, 0, 256, 256], [1.0, 1.0]), 'lidb': ([256, 0, 256, 256], [1.0, 1.0]), 'lidc': ([512, 0, 256, 256], [1.0, 1.0]),
    'grate': ([768, 0, 256, 256], [0.9, 0.9]), 'grater': ([1024, 0, 256, 256], [0.95, 0.95]), 'plate': ([1280, 0, 512, 256], [1.7, 0.85]),
    'capa': ([1792, 0, 128, 128], [0.36, 0.36]), 'capb': ([1920, 0, 128, 128], [0.36, 0.36]), 'capc': ([1792, 128, 128, 128], [0.36, 0.36]), 'capd': ([1920, 128, 128, 128], [0.4, 0.4]),
    'rub0': ([0, 256, 1024, 128], [4.0, 0.5]), 'rub1': ([1024, 256, 1024, 128], [4.0, 0.5]), 'rub2': ([0, 384, 1024, 128], [4.0, 0.5]),
    'paint0': ([1024, 384, 1024, 128], [4.0, 0.5]), 'paint1': ([0, 512, 1024, 128], [4.0, 0.5]), 'paint2': ([1024, 512, 1024, 128], [4.0, 0.5]),
    'chip0': ([0, 640, 512, 128], [2.0, 0.5]), 'chip1': ([512, 640, 512, 128], [2.0, 0.5]), 'arc0': ([1024, 640, 256, 128], [1.0, 0.5]), 'arc1': ([1280, 640, 256, 128], [1.0, 0.5]), 'bar': ([1536, 640, 512, 128], [3.6, 0.7]),
    'drift0': ([0, 768, 1024, 192], [2.7, 0.506]), 'drift1': ([1024, 768, 1024, 192], [2.7, 0.506]),
    'strip0': ([0, 960, 1024, 64], [4.0, 0.25]), 'strip1': ([1024, 960, 1024, 64], [4.0, 0.25]),
}
IRON, FRAME, ROAD, FILL, SILT, LEAF, STEM, PAPER, GRIT, CONC, PLASTIC = range(1, 12)
EDGE = 3                                                          # px: a tile keeps clear of its neighbours


# ---------------------------------------------------------------- noise, in metres
def _lat(ix, iy, seed):
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + seed * 974634777) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffffff).astype(np.float32) / 16777216.0


def vn(x, y, seed=0):
    x0, y0 = np.floor(x), np.floor(y); fx, fy = x - x0, y - y0; fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = _lat(x0, y0, seed), _lat(x0 + 1, y0, seed), _lat(x0, y0 + 1, seed), _lat(x0 + 1, y0 + 1, seed)
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(x, y, seed=0, n=4):
    t = w = 0.0
    for k in range(n): t = t + vn(x * 2 ** k + 17 * k, y * 2 ** k, seed + k * 31) * 0.5 ** k; w += 0.5 ** k
    return t / w


def ss(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t
def rgb(h): return np.array([(h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255], np.float32)
def C(h): return rgb(h)[None, None, :]


# ---------------------------------------------------------------- shapes
def mesh(name, verts, faces, kind):
    m = bpy.data.meshes.new(name); m.from_pydata(verts, [], faces); m.update(); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); m.materials.append(kind_mat(kind)); return o


def kind_mat(kind):
    """How high a point is (red), what it is (green), which thing of its kind (blue), as light: read back as figures."""
    n = f'kind{kind}'; m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); out = t.nodes.new('ShaderNodeOutputMaterial'); e = t.nodes.new('ShaderNodeEmission'); c = t.nodes.new('ShaderNodeCombineColor')
    g = t.nodes.new('ShaderNodeNewGeometry'); s = t.nodes.new('ShaderNodeSeparateXYZ'); i = t.nodes.new('ShaderNodeObjectInfo'); a = t.nodes.new('ShaderNodeMath'); a.operation = 'ADD'; a.inputs[1].default_value = 1.0
    t.links.new(g.outputs['Position'], s.inputs[0]); t.links.new(s.outputs[2], a.inputs[0]); t.links.new(a.outputs[0], c.inputs[0]); c.inputs[1].default_value = float(kind); t.links.new(i.outputs['Random'], c.inputs[2]); t.links.new(c.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], out.inputs[0])
    return m


def slab(x0, x1, y0, y1, z0, z1, kind, bevel=0.0, yaw=0.0, at=(0, 0)):
    """A block with its top edges eased by `bevel`."""
    b = bevel; c, s = math.cos(yaw), math.sin(yaw); p = lambda x, y, z: (at[0] + x * c - y * s, at[1] + x * s + y * c, z)
    v = [p(x0, y0, z0), p(x1, y0, z0), p(x1, y1, z0), p(x0, y1, z0), p(x0, y0, z1 - b), p(x1, y0, z1 - b), p(x1, y1, z1 - b), p(x0, y1, z1 - b), p(x0 + b, y0 + b, z1), p(x1 - b, y0 + b, z1), p(x1 - b, y1 - b, z1), p(x0 + b, y1 - b, z1)]
    f = [(8, 9, 10, 11)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i) for i in range(4)]
    return v, f


def many(name, blocks, kind):
    V, F = [], []
    for v, f in blocks: n = len(V); V += v; F += [tuple(n + i for i in q) for q in f]
    return mesh(name, V, F, kind)


def lathe(name, prof, kind, n=96, at=(0, 0)):
    """A ring or a disc: prof the points (radius, height) from the outside in."""
    V = [(at[0] + r * math.cos(2 * math.pi * i / n), at[1] + r * math.sin(2 * math.pi * i / n), z) for r, z in prof for i in range(n)]
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
    if prof[-1][0] > 1e-6: F.append(tuple(range((len(prof) - 1) * n, len(prof) * n)))
    return mesh(name, V, F, kind)


def plane(w, h, z, kind, nx=2, ny=2, f=None):
    V = [(-w / 2 + w * i / nx, -h / 2 + h * j / ny, z if f is None else f(-w / 2 + w * i / nx, -h / 2 + h * j / ny)) for j in range(ny + 1) for i in range(nx + 1)]
    return mesh('plane', V, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], kind)


def word(text, r, size, z, up, kind, start=0.0, gap=1.02):
    """Letters cast round a lid at radius r, their middle at the angle `start`."""
    wide = lambda ch: size * gap * (0.42 if ch in 'I1' else 0.9) / r; a = start - sum(map(wide, text)) / 2
    for ch in text:
        c = bpy.data.curves.new('t', 'FONT'); c.body = ch; c.size = size; c.extrude = up; c.bevel_depth = up * 0.35; c.align_x = 'CENTER'; c.align_y = 'CENTER'; o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o); c.materials.append(kind_mat(kind))
        a += wide(ch) / 2; o.location = (r * math.sin(a), r * math.cos(a), z); o.rotation_euler = (0, 0, -a); a += wide(ch) / 2


def road(w, square, deep=0.6):
    """The tarmac round a square lid, a hole left in it [half width, half depth]."""
    a, b = square; e = 0.8; V = [(-e, -e, 0), (e, -e, 0), (e, e, 0), (-e, e, 0), (-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, -b, -deep), (a, -b, -deep), (a, b, -deep), (-a, b, -deep)]
    mesh('road', [(x * (w / 1.0) if abs(x) == e else x, y, z) for x, y, z in V], [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i) for i in range(4)], ROAD)


# (a lathe closes its last ring as a floor: a hole wants none)
def open_road(w, h, hole):
    o = lathe('road', [(max(w, h) * 0.75, 0.0), (hole + 0.012, 0.0), (hole, -0.006), (hole, -0.6), (0.0, -0.6)], ROAD); return o


def lid(r, studs, top=0.0, seed=0):
    """A round lid in its frame: the frame's ring, the gap round the lid, its rim; `studs`(x, y) says where a stud may stand."""
    open_road(1.0, 1.0, r + 0.052)
    lathe('frame', [(r + 0.05, -0.02), (r + 0.05, -0.002), (r + 0.046, 0.001), (r + 0.008, 0.001), (r + 0.004, -0.003), (r + 0.004, -0.05), (r - 0.05, -0.06)], FRAME)
    lathe('lid', [(r, -0.05), (r, -0.004), (r - 0.003, top), (r - 0.018, top), (r - 0.021, top - 0.005), (0.0, top - 0.005)], IRON)
    studs()


def tile_lida():
    r = 0.305
    def studs():
        q = 0.034; B = []
        for i in range(-9, 10):
            for j in range(-9, 10):
                x, y = i * q, j * q; d = math.hypot(x, y)
                if d < r - 0.036 and not (0.078 < d < 0.0 or d < 0.088) and not (abs(abs(x) - 0.17) < 0.03 and abs(y) < 0.02): B.append(slab(-0.0108, 0.0108, -0.0108, 0.0108, -0.006, 0.0, IRON, 0.0032, at=(x, y)))
        many('studs', B, IRON); lathe('boss', [(0.082, -0.006), (0.08, 0.0), (0.072, 0.0), (0.07, -0.004), (0.0, -0.004)], IRON); lathe('boss2', [(0.03, -0.005), (0.028, 0.0), (0.012, 0.0), (0.01, -0.004), (0, -0.004)], IRON)
        for s in (-1, 1): lathe(f'hole{s}', [(0.0185, -0.004), (0.017, 0.0005), (0.012, 0.0), (0.011, -0.03), (0, -0.03)], IRON, 24, (s * 0.17, 0.0))
    lid(r, studs)


def tile_lidb():
    r = 0.305
    def studs():
        B = []
        for ring, (r0, r1, n) in enumerate(((0.232, 0.268, 44), (0.108, 0.142, 22), (0.058, 0.092, 14))):
            for i in range(n):
                a = 2 * math.pi * (i + 0.5 * (ring % 2)) / n; m = (r0 + r1) / 2; t = 2 * math.pi * m / n * 0.29
                B.append(slab(-(r1 - r0) / 2, (r1 - r0) / 2, -t, t, -0.006, 0.0, IRON, 0.003, a, (m * math.cos(a), m * math.sin(a))))
        many('ribs', B, IRON); word('HELSINKI', 0.187, 0.056, -0.0035, 0.0032, IRON); word('HELSINKI', 0.187, 0.056, -0.0035, 0.0032, IRON, math.pi)
        lathe('ring', [(0.222, -0.006), (0.2205, 0.0), (0.216, 0.0), (0.2145, -0.0044), (0.158, -0.0044), (0.1565, 0.0), (0.152, 0.0), (0.1505, -0.0055), (0.0, -0.0055)], IRON); lathe('mid', [(0.03, -0.006), (0.026, 0.0), (0, 0.0)], IRON, 6)
    lid(r, studs)


def tile_lidc():
    r = 0.33; open_road(1.0, 1.0, r + 0.042)
    lathe('frame', [(r + 0.04, -0.02), (r + 0.04, -0.002), (r + 0.037, 0.001), (r + 0.007, 0.001), (r + 0.004, -0.003), (r + 0.004, -0.05), (r - 0.05, -0.06)], FRAME)
    lathe('band', [(r, -0.05), (r, -0.002), (r - 0.002, 0.0005), (r - 0.013, 0.0005), (r - 0.015, -0.002), (r - 0.015, -0.03), (0, -0.03)], IRON)
    q = random.Random(5); lathe('fill', [(r - 0.015, -0.02), (r - 0.015, -0.0035), (0.2, -0.003), (0, -0.003)], FILL)
    # (its concrete worn down to the stones: each a flattened lump)
    B = []
    for _ in range(1500):
        a, d = q.uniform(0, 6.283), (r - 0.03) * math.sqrt(q.random()); s = q.uniform(0.0025, 0.0085); n = q.randint(5, 7); t = q.uniform(0, 6); x, y = d * math.cos(a), d * math.sin(a); z = -0.003 + s * q.uniform(0.05, 0.22)
        p = [(x + s * q.uniform(0.75, 1.2) * math.cos(t + 6.283 * i / n), y + s * q.uniform(0.75, 1.2) * math.sin(t + 6.283 * i / n), -0.006) for i in range(n)]
        B.append((p + [(x + (u - x) * 0.6, y + (v - y) * 0.6, z) for u, v, _ in p], [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]))
    many('stones', B, FILL)
    for s in (-1, 1): lathe(f'hole{s}', [(0.03, -0.02), (0.03, 0.0), (0.022, 0.0), (0.02, -0.035), (0, -0.035)], IRON, 32, (s * 0.21, 0.02))


def leaf(q, size, at, z, kind='birch', yaw=None, curl=None, lean=0.0):
    """A dry leaf: an outline of its kind, folded a little along its middle rib, its rim curled up, its stalk."""
    N = 14; yaw = q.uniform(0, 6.283) if yaw is None else yaw; curl = q.uniform(0.1, 0.5) if curl is None else curl; L = size
    if kind == 'birch': half = lambda t: 0.40 * math.sin(math.pi * min(1, t / 0.98) ** 0.72) ** 0.9 * (1 + 0.1 * math.sin(t * 60))
    elif kind == 'lime': half = lambda t: 0.5 * (math.sin(math.pi * t ** 0.6) ** 0.75) * (1 + 0.05 * math.sin(t * 70))
    elif kind == 'willow': half = lambda t: 0.13 * math.sin(math.pi * t) ** 0.8
    else: half = lambda t: (0.24 + 0.34 * max(0.0, math.cos(t * 9.4 - 2.4)) ** 1.5 * (1.2 - 0.5 * t) + 0.16 * math.sin(math.pi * t)) * min(1.0, 3.2 * (1 - t) + 0.05) * min(1, 6 * t + 0.25)
    c, s = math.cos(yaw), math.sin(yaw); up = q.choice((1, 1, -1)); V, F = [], []; tw = q.uniform(-0.5, 0.5)
    for i in range(N + 1):
        t = i / N; w = max(0.004, half(t))
        for k in (-1, -0.5, 0, 0.5, 1):
            x = (t - 0.5) * L; y = k * w * L; h = up * curl * L * (0.55 * abs(k) ** 1.7 * w / 0.45 + 0.35 * (2 * t - 1) ** 2 + tw * 0.25 * k * (t - 0.5)) + lean * y
            V.append((at[0] + x * c - y * s, at[1] + x * s + y * c, z + h))
    lo = min(v[2] for v in V); V = [(a, b, h - lo + z) for a, b, h in V]
    for i in range(N):
        for k in range(4): a = i * 5 + k; F.append((a, a + 1, a + 6, a + 5))
    mesh('leaf', V, F, LEAF)
    p = V[2]; e = 0.32 * L; a = yaw + math.pi + q.uniform(-0.4, 0.4); r = 0.011 * L; d = (math.cos(a), math.sin(a)); n = (-d[1] * r, d[0] * r)
    mesh('stalk', [(p[0] + n[0], p[1] + n[1], p[2] + 0.0006), (p[0] - n[0], p[1] - n[1], p[2] + 0.0006), (p[0] + e * d[0] - n[0], p[1] + e * d[1] - n[1], z + 0.002), (p[0] + e * d[0] + n[0], p[1] + e * d[1] + n[1], z + 0.002)], [(0, 1, 2, 3)], STEM)


def sump(w, h, z, seed, n=9):
    """What lies in a gully under its grate: silt and a few leaves caught there."""
    q = random.Random(seed); plane(w, h, z, SILT, 24, 24, lambda x, y: z + 0.03 * math.sin(9 * x + seed) * math.cos(7 * y))
    for _ in range(n): leaf(q, q.uniform(0.05, 0.08), (q.uniform(-w / 2.6, w / 2.6), q.uniform(-h / 2.6, h / 2.6)), z + 0.03, q.choice(('birch', 'lime', 'maple')))


def tile_grate():
    a = 0.262; road(1.2, (a + 0.045, a + 0.045))
    F = a + 0.043; B = [slab(-F, F, -F, -a, -0.05, 0.001, FRAME, 0.003), slab(-F, F, a, F, -0.05, 0.001, FRAME, 0.003), slab(-F, -a, -a, a, -0.05, 0.001, FRAME, 0.003), slab(a, F, -a, a, -0.05, 0.001, FRAME, 0.003)]
    many('frame', B, FRAME); g = a - 0.006; bars = [slab(-g, g, -g, -g + 0.03, -0.045, -0.004, IRON, 0.003), slab(-g, g, g - 0.03, g, -0.045, -0.004, IRON, 0.003), slab(-g, -g + 0.03, -g, g, -0.045, -0.004, IRON, 0.003), slab(g - 0.03, g, -g, g, -0.045, -0.004, IRON, 0.003), slab(-0.014, 0.014, -g, g, -0.045, -0.006, IRON, 0.003)]
    n = 9
    for i in range(n): y = -g + 0.03 + (2 * g - 0.06) * (i + 0.5) / n; dip = 0.004 + 0.006 * (1 - abs(2 * (i + 0.5) / n - 1)); bars.append(slab(-g, g, y - 0.0125, y + 0.0125, -0.05, -dip, IRON, 0.004))
    many('bars', bars, IRON); sump(0.7, 0.7, -0.32, 3)


def tile_grater():
    r = 0.29; open_road(0.95, 0.95, r + 0.05)
    for o in list(bpy.data.objects):
        if o.name == 'road': bpy.data.objects.remove(o)
    n = 96; prof = [(0.8, 0.0), (r + 0.06, 0.0), (r + 0.048, -0.006), (r + 0.048, -0.6)]; V = [(p * math.cos(6.28319 * i / n), p * math.sin(6.28319 * i / n), z) for p, z in prof for i in range(n)]; mesh('road', V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)], ROAD)
    def ring(nm, prof, kind):
        V = [(p * math.cos(6.28319 * i / n), p * math.sin(6.28319 * i / n), z) for p, z in prof for i in range(n)]; mesh(nm, V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)], kind)
    ring('frame', [(r + 0.047, -0.03), (r + 0.047, -0.002), (r + 0.044, 0.001), (r + 0.008, 0.001), (r + 0.005, -0.003), (r + 0.005, -0.06)], FRAME); ring('rim', [(r, -0.05), (r, -0.004), (r - 0.003, -0.001), (r - 0.03, -0.001), (r - 0.033, -0.004), (r - 0.033, -0.05)], IRON)
    B = []; g = r - 0.03
    for i in range(-6, 7):
        y = i * 0.041; w = math.sqrt(max(0, g * g - y * y))
        if w > 0.03: B.append(slab(-w, w, y - 0.0115, y + 0.0115, -0.05, -0.005, IRON, 0.004))
    for x in (-0.1, 0.1): w = math.sqrt(g * g - x * x); B.append(slab(x - 0.013, x + 0.013, -w, w, -0.05, -0.004, IRON, 0.003))
    many('bars', B, IRON); sump(0.7, 0.7, -0.35, 8, 7)


def tile_plate():
    a, b = 0.62, 0.3; road(1.7, (a + 0.035, b + 0.035)); F, G = a + 0.034, b + 0.034
    many('frame', [slab(-F, F, -G, -b, -0.05, 0.001, FRAME, 0.003), slab(-F, F, b, G, -0.05, 0.001, FRAME, 0.003), slab(-F, -a, -b, b, -0.05, 0.001, FRAME, 0.003), slab(a, F, -b, b, -0.05, 0.001, FRAME, 0.003)], FRAME)
    B, L = [], []
    for s in (-1, 1):
        x0, x1 = (-a + 0.004, -0.004) if s < 0 else (0.004, a - 0.004); B.append(slab(x0, x1, -b + 0.004, b - 0.004, -0.04, -0.003, IRON, 0.002))
        # (treads: lens after lens, each across its neighbour)
        for i in range(24):
            for j in range(24):
                x, y = x0 + 0.024 + i * 0.0245, -b + 0.026 + j * 0.0238
                if x > x1 - 0.02 or y > b - 0.02 or (abs(x - (x0 + x1) / 2) < 0.04 and abs(abs(y) - 0.2) < 0.03): continue
                t = math.pi / 4 if (i + j) % 2 else -math.pi / 4; c, z = math.cos(t), math.sin(t); n = 10; u = [(0.0125 * math.cos(6.283 * k / n), 0.0036 * math.sin(6.283 * k / n)) for k in range(n)]
                P = [(x + p * c - q * z, y + p * z + q * c, -0.004) for p, q in u] + [(x + 0.72 * (p * c - q * z), y + 0.72 * (p * z + q * c), -0.0012) for p, q in u]; L.append((P, [tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]))
        for y in (-0.2, 0.2): lathe('lift', [(0.026, -0.0035), (0.024, -0.001), (0.018, -0.001), (0.016, -0.02), (0, -0.02)], IRON, 24, ((x0 + x1) / 2, y))
    many('plates', B, IRON); many('treads', L, IRON)


def cap(kind):
    r = 0.078; lathe('road', [(0.4, 0.0), (r + 0.03, 0.0), (r + 0.025, -0.005), (r + 0.025, -0.1), (0, -0.1)], ROAD, 48); lathe('frame', [(r + 0.024, -0.02), (r + 0.023, 0.0), (r + 0.006, 0.0), (r + 0.004, -0.004), (r + 0.004, -0.03), (0, -0.03)], FRAME, 48)
    lathe('lid', [(r, -0.03), (r - 0.002, -0.002), (r - 0.012, -0.002), (r - 0.014, -0.006), (0, -0.006)], IRON, 48)
    if kind == 'v': word('V', 0.0001, 0.085, -0.006, 0.003, IRON)
    elif kind == 'k': word('K', 0.0001, 0.085, -0.006, 0.003, IRON)
    else: many('grid', [slab(-0.006, 0.006, -0.006, 0.006, -0.007, -0.002, IRON, 0.002, at=(i * 0.019, j * 0.019)) for i in range(-3, 4) for j in range(-3, 4) if math.hypot(i, j) * 0.019 < 0.056], IRON)


def tile_capa(): cap('v')
def tile_capb(): cap('grid')
def tile_capc(): cap('k')


def tile_capd():
    a = 0.095; road(0.5, (a + 0.022, a + 0.022)); F = a + 0.02
    many('frame', [slab(-F, F, -F, -a, -0.03, 0, FRAME, 0.002), slab(-F, F, a, F, -0.03, 0, FRAME, 0.002), slab(-F, -a, -a, a, -0.03, 0, FRAME, 0.002), slab(a, F, -a, a, -0.03, 0, FRAME, 0.002)], FRAME)
    many('lid', [slab(-a + 0.004, a - 0.004, -a + 0.004, a - 0.004, -0.02, -0.005, IRON, 0.002)] + [slab(-0.007, 0.007, -0.007, 0.007, -0.006, -0.0015, IRON, 0.002, at=(i * 0.024, j * 0.024)) for i in range(-3, 4) for j in range(-3, 4) if i or j], IRON); plane(0.3, 0.3, -0.03, FRAME)


def drift(seed, n, lit):
    """A drift against the wall's foot (the tile's top edge): leaf on leaf close to it, one here and there farther out, grit between them."""
    q = random.Random(seed); w, h = TILES['drift0'][1]; heap = lambda x: 0.35 + 0.65 * max(0, math.sin(x * 2.1 + seed) * 0.6 + math.sin(x * 5.3 + 2 * seed) * 0.4 + 0.25)
    at = []
    for _ in range(n * 3):
        x = q.uniform(-w / 2 + 0.05, w / 2 - 0.05); k = heap(x)
        if q.random() > k * 1.1: continue
        y = h / 2 - 0.035 - abs(q.gauss(0, 0.05 + 0.1 * k)) - (q.uniform(0, 0.25) if q.random() < 0.12 else 0)
        if y > -h / 2 + 0.05: at.append((x, y, k))
        if len(at) >= n: break
    for i, (x, y, k) in enumerate(at): leaf(q, q.uniform(0.034, 0.07), (x, y), 0.001 + 0.03 * k * q.random() * max(0, 1 - (h / 2 - y) / 0.2), q.choices(('birch', 'lime', 'maple', 'willow'), (6, 4, 2, 2))[0])
    G = []
    for _ in range(1700):
        x, y = q.uniform(-w / 2 + 0.03, w / 2 - 0.03), h / 2 - abs(q.gauss(0, 0.11)); s = q.uniform(0.0012, 0.0042) * (1.6 if q.random() < 0.06 else 1)
        if y < -h / 2 + 0.03: continue
        t = q.uniform(0, 6); p = [(x + s * q.uniform(0.7, 1.3) * math.cos(t + 1.2566 * i), y + s * q.uniform(0.7, 1.3) * math.sin(t + 1.2566 * i), 0.0) for i in range(5)]; G.append((p + [(x, y, s * 1.2)], [(i, (i + 1) % 5, 5) for i in range(5)]))
    # (a grain's own shade: a hundred to a thing)
    for i in range(0, len(G), 60): many('grit', G[i:i + 60], GRIT)
    # flat litter among them: a till slip, a ticket's half, a crushed cup lid
    for x, y, a, b, yaw in lit:
        V = [(-a + 2 * a * i / 8, -b + 2 * b * j / 4, 0.004 + 0.006 * math.sin(i * 1.3 + j + seed) * (i / 8)) for j in range(5) for i in range(9)]; c, s = math.cos(yaw), math.sin(yaw)
        mesh('paper', [(x + u * c - v * s, y + u * s + v * c, z + 0.012) for u, v, z in V], [(j * 9 + i, j * 9 + i + 1, j * 9 + i + 10, j * 9 + i + 9) for j in range(4) for i in range(8)], PAPER)


def tile_drift0(): drift(4, 300, [(0.72, 0.08, 0.052, 0.021, 0.5), (-0.93, 0.13, 0.03, 0.02, 2.2)])
def tile_drift1(): drift(9, 190, [(-0.35, 0.11, 0.065, 0.026, -0.3)])


def chipped(seed):
    """The wall's face with pieces broken out along its top edge and gouges dragged along it: a sheet of points pushed in, its breaks in facets."""
    q = random.Random(seed); w, h = TILES['chip0'][1]; nx, ny = 700, 175; r = np.random.RandomState(seed)
    X, Y = np.meshgrid(np.linspace(-w / 2, w / 2, nx + 1), np.linspace(-h / 2, h / 2, ny + 1)); Z = np.zeros_like(X); K = np.zeros_like(X)
    # broken places: cells of stone each at its own slant
    spots = [(-0.55 + 0.75 * i + q.uniform(-0.2, 0.2), h / 2 - q.uniform(-0.03, 0.01), q.uniform(0.09, 0.2), q.uniform(0.045, 0.1)) for i in range(3)] + [(q.uniform(-0.85, 0.85), q.uniform(-0.12, 0.08), q.uniform(0.02, 0.05), q.uniform(0.015, 0.035)) for _ in range(3)]
    pts = r.uniform((-w / 2, -h / 2), (w / 2, h / 2), (1500, 2)); tilt = r.uniform(-1, 1, (1500, 3))
    from scipy.spatial import cKDTree
    d, idx = cKDTree(pts).query(np.stack([X.ravel(), Y.ravel()], 1)); idx = idx.reshape(X.shape); facet = tilt[idx, 0] * 0.004 + (X - pts[idx, 0]) * tilt[idx, 1] * 0.35 + (Y - pts[idx, 1]) * tilt[idx, 2] * 0.35
    for x, y, a, b in spots:
        e = np.sqrt(((X - x) / a) ** 2 + ((Y - y) / b) ** 2) + 0.9 * (fbm(X * 14 + seed, Y * 14, seed) - 0.5); deep = ss(1.0, 0.86, e) * (0.35 + 0.65 * ss(1.0, 0.2, e)); Z -= deep * min(a, b) * 0.42; Z += np.where(deep > 0.02, 0.6 * facet * deep, 0); K = np.maximum(K, deep)
    # gouges: a bundle of scratches along the wall, hard at their start
    for _ in range(3):
        x0, y0, L = q.uniform(-0.9, 0.2), q.uniform(-0.17, 0.17), q.uniform(0.4, 1.1); sl = q.uniform(-0.03, 0.03)
        for _ in range(q.randint(4, 9)):
            o = q.gauss(0, 0.02); ww = q.uniform(0.0022, 0.006); a = x0 + q.uniform(0, 0.15); b = a + L * q.uniform(0.4, 1); y = y0 + o + sl * (X - x0) + 0.0015 * np.sin(X * 40 + o * 900); dd = np.exp(-((Y - y) / ww) ** 2) * ss(a, a + 0.01, X) * ss(b, b - 0.25, X); Z -= dd * ww * 0.6; K = np.maximum(K, 0.75 * dd)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); I = np.arange((nx + 1) * (ny + 1)).reshape(ny + 1, nx + 1); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
    m = bpy.data.meshes.new('wall'); m.from_pydata(V.tolist(), [], F.tolist()); m.update(); o = bpy.data.objects.new('wall', m); bpy.context.collection.objects.link(o); m.materials.append(kind_mat(CONC)); return K[::-1]


# ---------------------------------------------------------------- Blender: how high, what, how much sky
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for b in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras):
        for x in list(b): b.remove(x)


def sky_mat(reach):
    m = bpy.data.materials.get('sky') or bpy.data.materials.new('sky'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); a = t.nodes.new('ShaderNodeAmbientOcclusion'); a.inputs['Distance'].default_value = reach; a.samples = 1; e = t.nodes.new('ShaderNodeEmission'); o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(a.outputs['AO'], e.inputs['Strength']); t.links.new(e.outputs[0], o.inputs[0]); return m


def shot(w, h, px, py, path, samples, override=None, width=0.01):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; s.cycles.filter_width = width; s.cycles.pixel_filter_type = 'GAUSSIAN' if width > 0.1 else 'BOX'
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = px, py, 100; s.view_settings.view_transform = 'Raw'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'; s.render.film_transparent = True; s.cycles.max_bounces = 0
    cam = bpy.data.objects.get('cam')
    if not cam: c = bpy.data.cameras.new('cam'); c.type = 'ORTHO'; c.clip_end = 10; cam = bpy.data.objects.new('cam', c); bpy.context.collection.objects.link(cam); cam.location = (0, 0, 5)
    cam.data.ortho_scale = max(w, h * px / py) if px >= py else h; s.camera = cam; bpy.context.view_layer.material_override = override; s.render.filepath = path; bpy.ops.render.render(write_still=True)
    i = bpy.data.images.load(path, check_existing=False); i.colorspace_settings.name = 'Non-Color'; a = np.empty(px * py * i.channels, np.float32); i.pixels.foreach_get(a); a = a.reshape(py, px, i.channels)[::-1].copy(); bpy.data.images.remove(i); return a


def seen(name):
    """A tile twice as fine as it will be: heights in metres, kinds, a figure a thing, cover, and the sky it sees."""
    (x, y, pw, ph), (w, h) = TILES[name]; k = 2; a = shot(w, h, pw * k, ph * k, f'{TMP}/{name}.exr', 1); reach = 0.05 if w < 1.2 else 0.06
    o = shot(w, h, pw, ph, f'{TMP}/{name}-sky.exr', 40, sky_mat(reach), 1.0); sky = cv2.resize(o[..., 0], (pw * k, ph * k), interpolation=cv2.INTER_LINEAR)
    cover = a[..., 3] > 0.5; z = np.where(cover, a[..., 0] - 1.0, 0.0); kind = np.where(cover, np.rint(a[..., 1]), 0).astype(int); return z.astype(np.float32), kind, a[..., 2], cover.astype(np.float32), np.clip(sky, 0, 1)


def leans(z, m, strength=1.0, most=1.4):
    """The way each point leans, from the heights (metres a pixel m)."""
    gx = np.zeros_like(z); gy = np.zeros_like(z); gx[:, 1:-1] = (z[:, 2:] - z[:, :-2]) / (2 * m); gy[1:-1] = (z[:-2] - z[2:]) / (2 * m)       # (y up the tile)
    gx, gy = np.clip(gx * strength, -most, most), np.clip(gy * strength, -most, most); n = np.stack([-gx, -gy, np.ones_like(z)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)


def ground(name):
    (x, y, pw, ph), (w, h) = TILES[name]; return np.meshgrid((np.arange(pw * 2) + 0.5) / (pw * 2) * w - w / 2, h / 2 - (np.arange(ph * 2) + 0.5) / (ph * 2) * h)


# ---------------------------------------------------------------- colours, wear and gloss of each kind of tile
def iron(name, seed):
    """Lids, caps and grates: cast iron, dark and rusty in its hollows, rubbed bright where the wheels go, tarmac closed round it."""
    z, kind, rnd, cover, sky = seen(name); X, Y = ground(name); m = TILES[name][1][0] / z.shape[1]; w, h = TILES[name][1]
    deep = z < -0.045; n = fbm(X * 60, Y * 60, seed, 4); big = fbm(X * 5, Y * 5, seed + 3, 3); fine = vn(X * 420, Y * 420, seed + 5)
    metalk = (kind == IRON) | (kind == FRAME); top = ss(-0.0035, -0.0004, z + 0.0012 * (n - 0.5)); broad = 0.55 + 0.75 * (big - 0.25); worn = np.clip(top * broad, 0, 1) * metalk
    # (edges of what stands up are rubbed first)
    edge = np.clip((z - cv2.GaussianBlur(z, (0, 0), 0.004 / m)) / 0.0016, 0, 1) * top
    worn = np.clip((worn * 0.8 + 0.45 * edge * metalk) * np.where(kind == FRAME, 0.35 + 0.75 * ss(0.3, 0.7, fbm(X * 22, Y * 22, seed + 51, 3)), 1), 0, 1); dirt = np.clip((1 - top) * (0.55 + 0.6 * n), 0, 1)
    rust = ss(0.52, 0.72, fbm(X * 14, Y * 14, seed + 9, 4)) * (1 - 0.8 * worn); col = mix(C(0x605a55), C(0x74523c), (0.6 * rust)[..., None]); col = mix(col, C(0x6e675c), (0.55 * dirt)[..., None]); col = mix(col, C(0xd6d1c8), (0.9 * worn)[..., None]) * (0.92 + 0.16 * fine)[..., None]
    rough = np.where(metalk, mix(0.78, 0.34, worn) + 0.1 * (n - 0.5), 0.9); metal = np.where(metalk, mix(0.1, 0.55, worn) * (1 - 0.5 * rust), 0.0)   # (worn steel under an evening sky has little to mirror: half of what it shows is its own pale colour)
    if (kind == FILL).any():
        k = kind == FILL; stone = ss(-0.0029, -0.0022, z); g = mix(C(0x7e7a72), mix(C(0x6f6a66), C(0xa39a8e), vn(X * 130, Y * 130, 77)[..., None]), stone[..., None]) * (0.8 + 0.4 * n)[..., None]; col = np.where(k[..., None], g * mix(1.06, 0.72, ss(0.4, 0.7, big + 0.3 * (n - 0.5)))[..., None], col); rough = np.where(k, 0.82 - 0.12 * stone, rough)
    leafk = (kind == LEAF) | (kind == STEM)
    if leafk.any(): col = np.where(leafk[..., None], leafy(rnd, X, Y, z) * 0.55, col); rough = np.where(leafk, 0.8, rough)
    if (kind == SILT).any(): col = np.where((kind == SILT)[..., None], C(0x2b2723) * (0.7 + 0.6 * n)[..., None], col)
    # (down in a gully it is dark, whatever lies there)
    col = col * mix(1.0, 0.34, ss(-0.02, -0.2, z))[..., None]
    # the tarmac closed round it: a darker ring, tar at its seam, gone unevenly
    rk = kind == ROAD; r = np.sqrt(X * X + Y * Y) if name[:4] not in ('grat', 'plat', 'capd') or name == 'grater' else None
    inner = {'lida': 0.357, 'lidb': 0.357, 'lidc': 0.372, 'grater': 0.35, 'capa': 0.104, 'capb': 0.104, 'capc': 0.104}.get(name)
    if r is not None: d = r - inner
    else: a, b = {'grate': (0.307, 0.307), 'plate': (0.655, 0.335), 'capd': (0.117, 0.117)}[name]; d = np.maximum(np.abs(X) - a, np.abs(Y) - b)
    span = min(w, h) / 2 - (inner if r is not None else {'grate': 0.307, 'plate': 0.335, 'capd': 0.117}[name]); jag = 0.25 * (fbm(X * 11, Y * 11, seed + 21, 3) - 0.5) * span / 0.13 * 0.5
    ring = ss(0.86, 0.45, d / span + jag * 1.2); seam = np.exp(-((d - 0.006) / 0.007) ** 2); grain = fbm(X * 150, Y * 150, seed + 31, 3); tar = C(0x5a585a) * (0.62 + 0.7 * grain)[..., None]
    a = np.where(rk, np.clip(ring * 0.62 + seam * 0.9, 0, 0.95), cover); col = np.where(rk[..., None], mix(tar, C(0x242326), (0.8 * seam)[..., None]), col); rough = np.where(rk, mix(0.86, 0.5, seam), rough); metal = np.where(rk, 0, metal)
    # (sand swept against the frame's far side and into the gap)
    sand = ss(0.5, 0.85, fbm(X * 7 + 3, Y * 7, seed + 41, 3) + 0.5 * (n - 0.5)) * (1 - top) * (metalk & ~deep); col = mix(col, C(0x8d8272), (0.42 * sand)[..., None])
    zz = z + np.where(metalk, 0.0004 * (n - 0.5) + 0.0002 * (fine - 0.5), 0.0011 * (grain - 0.5)); zz = np.where(deep, -0.045, zz); nor = leans(zz, m, 1.0)
    return col * mix(0.32, 1.0, sky ** 0.9)[..., None], a, nor, rough, metal


def leafy(rnd, X, Y, z):
    """A leaf's own colour out of its figure: ochre, brown, a few still yellow, a red one. As pale as a leaf long dry: the northern lights over Helsinki have little red, and a brown one
    is black under them."""
    P = np.array([rgb(c) for c in (0xdca474, 0xb8805c, 0xf0bc7c, 0xcc8c5c, 0x9c7054, 0xf6cc84, 0xd07c54, 0xe4ac78, 0x8a6654, 0xe29a68)], np.float32); i = np.clip((rnd * 9999 % 1) * len(P), 0, len(P) - 1).astype(int)
    return P[i] * (0.72 + 0.5 * fbm(X * 90 + rnd * 50, Y * 90, 3, 3))[..., None] * (0.85 + 0.3 * ((rnd * 777) % 1))[..., None]


def drifted(name, seed):
    z, kind, rnd, cover, sky = seen(name); X, Y = ground(name); w, h = TILES[name][1]; m = w / z.shape[1]
    col = np.where(((kind == LEAF) | (kind == STEM))[..., None], leafy(rnd, X, Y, z), 0.5 * np.ones(3, np.float32)); g = kind == GRIT; col = np.where(g[..., None], mix(C(0x7a726a), C(0xb0a698), ((rnd * 313) % 1)[..., None]) * (0.7 + 0.5 * vn(X * 400, Y * 400, 4))[..., None], col)
    p = kind == PAPER; ink = (vn(X * 160, Y * 420, 6) > 0.62) * 0.35; col = np.where(p[..., None], C(0xd8d4c8) * (1 - ink)[..., None] * (0.85 + 0.2 * fbm(X * 30, Y * 30, 8))[..., None], col); col = np.where((kind == STEM)[..., None], C(0x6b4a30), col)
    # dust lying at the wall's foot, thick against it and thin a hand out; and the shade under the leaves on it
    far = (h / 2 - Y) + 0.12 * (fbm(X * 4, Y * 4, seed, 3) - 0.5); dust = np.clip(ss(0.34, 0.02, far), 0, 1) * (0.25 + 0.55 * fbm(X * 45, Y * 45, seed + 2, 3)) * ss(w / 2, w / 2 - 0.3, np.abs(X)); under = cv2.GaussianBlur(((kind == LEAF) | p).astype(np.float32), (0, 0), 0.008 / m)
    dcol = C(0x8f857a) * (0.8 + 0.4 * vn(X * 300, Y * 300, 9))[..., None]; bare = cover < 0.5; sh = np.clip(0.75 * under, 0, 0.6)
    a = np.where(bare, np.clip(np.maximum(dust, sh), 0, 0.85), 1.0); col = np.where(bare[..., None], dcol * (1 - 0.75 * sh / np.maximum(a, 1e-3) * (sh > dust * 0.5))[..., None].clip(0.12, 1), col); up = np.where(bare, 0, z); nor = leans(up + 0.0005 * vn(X * 300, Y * 300, 11), m, 0.8, 0.9)
    return col * mix(0.42, 1.0, sky)[..., None] ** np.where(bare, 0.0, 1.0)[..., None], a, nor, np.where(kind == LEAF, 0.62, 0.92).astype(np.float32), np.zeros_like(z)


def concrete(X, Y, seed):
    """The cast wall's skin: how high each point stands (0 to 1): what touches it catches on the high ones."""
    return np.clip(0.55 * fbm(X * 55, Y * 55, seed, 4) + 0.3 * vn(X * 260, Y * 260, seed + 7) + 0.25 * fbm(X * 7, Y * 9, seed + 13, 3), 0, 1)


def rubbed(name, seed, kind):
    """What a car leaves along the wall: tyre rubber in long smears (`rub`), its paint in scratches (`paint`), caught by the concrete's high
    spots and missing from its pores, a thin grey haze round the hard part, all of it thinning along the car's way."""
    X, Y = ground(name); w, h = TILES[name][1]; q = random.Random(seed); hi = concrete(X, Y, seed); m = w / X.shape[1]; press = np.zeros_like(X); haze = np.zeros_like(X); rub = kind == 'rub'; T = X + w / 2
    pore = ss(0.30, 0.5, 0.6 * vn(X * 230, Y * 230, seed + 7) + 0.4 * vn(X * 95, Y * 95, seed + 17))
    for i in range(4 if rub else 7):                                                        # (a bundle: each its own height, length and weight)
        y0, ww = q.uniform(-0.12, 0.12), q.uniform(0.03, 0.085) if rub else q.uniform(0.014, 0.065); a0, L = 0.25 + q.uniform(0, 0.9), q.uniform(1.0, 2.6); y = y0 + q.uniform(-0.02, 0.02) * T + 0.008 * np.sin(T * 2.3 + i + seed)
        # (scratch by scratch: each begins and ends where it likes, and is heavier or fainter)
        k = np.floor((Y - y) * (210 if rub else 150)); r0, r1, r2 = _lat(k, k * 0, seed + i), _lat(k, k * 0 + 1, seed + i), _lat(k, k * 0 + 2, seed + i); wob = 0.18 * (fbm(X * 3.0, Y * 20, seed + 8, 3) - 0.5)
        begin = a0 + (0.32 if rub else 0.5) * r0 + wob; end = a0 + L * (0.35 + 0.65 * r1) + 2 * wob; along = ss(begin, begin + 0.10, T) * ss(end, end - L * 0.45, T); prof = np.exp(-((Y - y) / (ww * 0.62)) ** 2); weight = 0.5 + 0.8 * r2 if rub else ss(0.25, 0.85, r2) * 1.4
        press = np.maximum(press, prof * along * weight * q.uniform(0.75, 1.1)); haze = np.maximum(haze, np.exp(-((Y - y) / (ww * 1.5)) ** 2) * ss(a0 - 0.1, a0 + 0.5, T) * ss(a0 + L * 1.05, a0 + L * 0.3, T) * q.uniform(0.6, 1))
    keep = ss(0, 0.06, h / 2 - np.abs(Y)) * ss(0, 0.1, w / 2 - np.abs(X)); judder = 0.72 + 0.4 * vn(X * 6.5, Y * 0.1, seed + 3); press *= judder * keep; haze *= keep * (0.55 + 0.9 * (fbm(X * 5, Y * 30, seed + 19, 3) - 0.2))
    a = np.clip(ss(0.16, 0.95, press + 0.45 * (hi - 0.42)) * press ** 0.35, 0, 1) * mix(0.35, 1.0, pore) * (0.84 if rub else 0.92); thin = np.clip(haze, 0, 1) * mix(0.5, 1.0, pore) * (0.34 if rub else 0.3)
    if rub: col = mix(C(0x333032), C(0x5b5757), (0.8 * vn(X * 60, Y * 260, seed + 4))[..., None]); thinc = C(0x67625f); rough = 0.66 - 0.16 * a
    else: col = C(0xf4f2ee) * (0.78 + 0.28 * fbm(X * 1.2, Y * 200, seed + 4, 3))[..., None]; thinc = C(0xe2ddd4); rough = 0.52 + 0.2 * hi
    A = a + thin * (1 - a); col = (col * a[..., None] + thinc * (thin * (1 - a))[..., None]) / np.maximum(A, 1e-3)[..., None]
    return col, A, leans(-0.0009 * press * (0.3 + vn(X * 1.0, Y * 330, seed + 6)) + 0.0008 * hi, m, 1.0), np.asarray(rough, np.float32), np.zeros_like(X)


def arc(name, seed):
    """A turning tyre pressed flat to the wall: curved scuffs one in the other."""
    X, Y = ground(name); w, h = TILES[name][1]; q = random.Random(seed); hi = concrete(X, Y, seed); m = w / X.shape[1]; press = np.zeros_like(X)
    for i in range(3):
        cx, cy, r = -0.22 + 0.2 * i + q.uniform(-0.04, 0.04), -0.3 + q.uniform(-0.03, 0.03), 0.33 + q.uniform(-0.02, 0.02); d = np.sqrt((X - cx) ** 2 + (Y - cy) ** 2); t = np.arctan2(Y - cy, X - cx)
        press = np.maximum(press, ss(0.055, 0.012, np.abs(d - r)) * (0.3 + 1.0 * fbm(d * 170, t * 1.6 + i * 5, seed + i, 3)) * ss(0.35, 0.9, t) * ss(2.9, 2.0, t))
    pore = ss(0.30, 0.5, 0.6 * vn(X * 230, Y * 230, seed + 7) + 0.4 * vn(X * 95, Y * 95, seed + 17)); press *= 0.6 + 0.7 * fbm(X * 5, Y * 5, seed + 3, 3)
    a = ss(0.2, 1.0, press + 0.45 * (hi - 0.42)) * mix(0.3, 1.0, pore) * 0.8 * ss(0, 0.04, w / 2 - np.abs(X)) * ss(0, 0.03, h / 2 - np.abs(Y)); return mix(C(0x333032), C(0x5b5757), (0.8 * vn(X * 60, Y * 60, seed + 4))[..., None]), a, leans(0.0006 * hi, m), 0.6 + 0 * hi, np.zeros_like(X)


def broken(name, seed):
    clear(); K = chipped(seed); z, kind, rnd, cover, sky = seen(name); X, Y = ground(name); w, h = TILES[name][1]; m = w / z.shape[1]
    K = cv2.resize(K.astype(np.float32), (z.shape[1], z.shape[0]), interpolation=cv2.INTER_LINEAR); n = fbm(X * 70, Y * 70, seed + 2, 4); st = vn(X * 52, Y * 52, seed + 4)
    # (fresh inside: pale paste, its stones grey, brown and near black)
    # (a gouge is crushed paste, pale all over; only where a piece came out do the stones show)
    gone = ss(0.77, 0.9, K); stone = ss(0.56, 0.7, st) * gone; col = mix(mix(C(0xd9d4c9), C(0xbab3a6), gone[..., None]) * (0.84 + 0.28 * n)[..., None], mix(C(0x86807a), C(0xa39382), vn(X * 21, Y * 21, 6)[..., None]), (0.8 * stone)[..., None]); a = ss(0.06, 0.3, K + 0.1 * (n - 0.5))
    return col * mix(0.45, 1, sky)[..., None], a, leans(z + 0.0006 * n * K, m, 1.0), 0.9 + 0 * z, np.zeros_like(z)


def blackout(name, seed):
    """Road paint of a darker kind rolled over an old line: its edges run a little past the line, the stones' tops worn through to the white in
    places, and it is smoother than the tarmac, so the low sun finds it."""
    X, Y = ground(name); w, h = TILES[name][1]; m = w / X.shape[1]; hi = 0.6 * fbm(X * 95, Y * 95, seed, 3) + 0.4 * vn(X * 210, Y * 210, seed + 2); half = h / 2 - 0.022; side = np.abs(Y) - half * (1 + 0.05 * (fbm(X * 3, Y * 0.1, seed + 3, 3) - 0.5)); a = ss(0.012, -0.012, side + 0.02 * (hi - 0.5)) * ss(0.0, 0.03, w / 2 - np.abs(X))
    inside = ss(-0.02, -0.045, side); bare = fbm(X * 2.2, Y * 6, seed + 5, 3); through = ss(0.66, 0.8, 0.62 * hi + 0.5 * bare) * inside; roll = 0.9 + 0.12 * fbm(X * 0.8, Y * 60, seed + 9, 2)
    col = mix(C(0x323136) * roll[..., None], C(0x9c9a99), (0.62 * through)[..., None]) * (0.86 + 0.26 * hi)[..., None]; edgew = ss(0.0, 1.0, np.exp(-((side + 0.004) / 0.005) ** 2) * (fbm(X * 9, Y * 9, seed + 11, 2) > 0.55)); col = mix(col, C(0xa9a7a5), (0.35 * edgew)[..., None])
    return col, np.clip(a * (0.93 - 0.3 * ss(0.62, 0.85, bare)), 0, 1), leans(0.0012 * hi, m, 0.7), mix(0.42, 0.62, through) + 0.06 * (hi - 0.5), np.zeros_like(X)


# ---------------------------------------------------------------- the picture
def half(a): return cv2.resize(a.astype(np.float32), (a.shape[1] // 2, a.shape[0] // 2), interpolation=cv2.INTER_AREA)


def main():
    os.makedirs(TMP, exist_ok=True); colour = np.zeros((H, W, 3), np.float32); cover = np.zeros((H, W), np.float32); rel = np.zeros((H, W, 4), np.float32); rel[...] = (0.5, 0.5, 0.9, 0.0)
    colour[...] = rgb(0x5a585a)
    for i, name in enumerate(TILES):
        if ONLY and name not in ONLY: continue
        clear(); (x, y, w, h), _ = TILES[name]; kind = name.rstrip('0123456789')
        if kind in ('rub', 'paint'): got = rubbed(name, 40 + i, kind)
        elif kind == 'arc': got = arc(name, 60 + i)
        elif kind == 'chip': got = broken(name, 11 + i)
        elif kind in ('strip', 'bar'): got = blackout(name, 80 + i)
        else: globals()[f'tile_{name}'](); got = drifted(name, 20 + i) if kind == 'drift' else iron(name, 30 + i)
        col, a, nor, rough, metal = got; rough = rough + np.zeros_like(a); A = half(a); c = half(np.clip(col, 0, 1) ** 2.2 * a[..., None]) / np.maximum(A, 1e-3)[..., None]
        # (what is not covered keeps the colour beside it, or the smaller copies would draw a dark rim)
        soft = cv2.GaussianBlur(c * A[..., None], (0, 0), 5); sa = cv2.GaussianBlur(A, (0, 0), 5); fill = soft / np.maximum(sa, 1e-3)[..., None]; far = np.mean(c[A > 0.5], axis=0) if (A > 0.5).any() else rgb(0x5a585a); t = ss(0.0, 0.05, sa)[..., None]; fill = fill * t + far * (1 - t); c = np.where((A > 0.04)[..., None], c, fill)
        e = np.zeros_like(A); e[EDGE:-EDGE, EDGE:-EDGE] = 1; A = A * e; n = half(nor); n /= np.linalg.norm(n, axis=-1, keepdims=True)
        colour[y:y + h, x:x + w] = np.clip(c, 0, 1) ** (1 / 2.2); cover[y:y + h, x:x + w] = A; rel[y:y + h, x:x + w] = np.dstack([n[..., 0] * 0.5 + 0.5, n[..., 1] * 0.5 + 0.5, half(np.clip(rough, 0.05, 1)), half(np.clip(metal, 0, 1))]); print('tile', name, f'{A.mean():.2f} covered')
    out = os.path.join(TMP, 'look-') if ONLY else os.path.join(HERE, '..', '')
    Image.fromarray((np.dstack([colour, cover]) * 255 + 0.5).astype(np.uint8), 'RGBA').save(f'{out}marks.png'); Image.fromarray((np.clip(rel, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(f'{out}marks-n.png')
    if not ONLY:
        with open(os.path.join(ROOT, 'src', 'world', 'hel', 'thunder-marks.json'), 'w') as f: json.dump({n: [*r, *m] for n, (r, m) in TILES.items()}, f, separators=(',', ':')); f.write('\n')


main()
