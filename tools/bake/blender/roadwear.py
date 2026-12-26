"""Broken road edges and cracks filled with tar, modelled in Blender and brought down to one flat picture, and the pieces that lie loose beside them
(Martin, 26 Dec 2026, of ideas for the streets of Helsinki, Hämeenlinna and Riga: "do all except 4, with maybe more focus on 3, 5 and 7 (7 with even
blender if possible? or others too if it helps)"; 7 being "Crumbled edges: broken tarmac and a little gravel along smaller roads without kerbs").

    /path/to/python-with-bpy tools/bake/blender/roadwear.py [names of rows] [bits] [--look <dir>]          # half a minute; names: only those, into /tmp

Each row is 4 m of road that joins on to itself, seen from straight above (src/world/wear/shape.js, ROWS, says where it lies and how wide it is):
  edgeA, edgeB   the edge of a road without a kerb: plates of tarmac cracked apart, tipped and gone, the bed of gravel under them, chunks and stones
                 thrown out over the ground beside it. The road is on top, the ground below; the second one is worse
  seal, seam     a crack filled with poured tar, a wide band and a narrow one; fine: a crack nobody has filled; joint: a straight joint of tar
Blender says how high every point is, what it is and how much sky it sees; colours, relief and gloss are worked out from that. How surely a point shows
is its rank, in the picture's cover: a stretch of road that is only a little broken shows the high ranks alone, the wide cracks and the nearest
stones, whole ones (src/world/wear/look.js), so one picture serves every road.
-> public/data/roads/wear.webp (colour, rank), wear-n.webp (which way it leans in red and green, how rough in blue), wear-s.webp (phones), and
   public/data/litter/road.bin: a chunk, a crumb and a stone as models, laid out as units.bin (tools/race/blender/litter.py)
"""
import math
import os
import sys

import bpy
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
from scipy.spatial import Voronoi, cKDTree
from shapely.geometry import LineString, Polygon
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'race', 'blender'))
args = sys.argv[1:]
LOOK = args[args.index('--look') + 1] if '--look' in args else None
SIZE, LONG = 1024, 4.0
ROWS = {'edgeA': (0, 307, 1.2), 'edgeB': (307, 614, 1.2), 'seal': (614, 742, 0.5), 'seam': (742, 870, 0.5), 'fine': (870, 972, 0.4), 'joint': (972, 1024, 0.2)}
INSIDE = 0.62                                                                   # (m of an edge's row that lie on the road)
PLATE, BED, STONE, CHUNK, SKIN, TAR = range(1, 7)
K = 2                                                                           # (worked out twice as fine as the picture)

rgb = lambda h: np.array([(h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255], np.float32)
def ss(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t


# ---------------------------------------------------------------- noise that joins on after 4 m (x), in metres; `m` how large its spots are
def _lat(ix, iy, seed):
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + seed * 974634777) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffffff).astype(np.float32) / 16777216.0


def vn(x, y, m, seed=0, my=None):
    n = max(1, round(LONG / m)); x, y = np.asarray(x) / LONG * n, np.asarray(y) / (my or m)
    x0, y0 = np.floor(x), np.floor(y); fx, fy = x - x0, y - y0; fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy); a, b = x0 % n, (x0 + 1) % n
    return (_lat(a, y0, seed) * (1 - fx) + _lat(b, y0, seed) * fx) * (1 - fy) + (_lat(a, y0 + 1, seed) * (1 - fx) + _lat(b, y0 + 1, seed) * fx) * fy


def fbm(x, y, m, seed=0, n=4, my=None):
    t = w = 0.0
    for k in range(n): t = t + vn(x, y, m / 2 ** k, seed + k * 31, (my or m) / 2 ** k) * 0.5 ** k; w += 0.5 ** k
    return t / w


# ---------------------------------------------------------------- Blender: shapes, and what is seen of them from above
def kind_mat(kind):
    """How high a point is (red), what it is (green), a figure of its own (blue), as light: read back as figures."""
    m = bpy.data.materials.get(f'kind{kind}')
    if m: return m
    m = bpy.data.materials.new(f'kind{kind}'); m.use_nodes = True; t = m.node_tree; t.nodes.clear()
    new = t.nodes.new; out, e, c, g, s, a, r = new('ShaderNodeOutputMaterial'), new('ShaderNodeEmission'), new('ShaderNodeCombineColor'), new('ShaderNodeNewGeometry'), new('ShaderNodeSeparateXYZ'), new('ShaderNodeMath'), new('ShaderNodeAttribute')
    a.operation = 'ADD'; a.inputs[1].default_value = 1.0; r.attribute_name = 'own'
    for q, w in ((g.outputs['Position'], s.inputs[0]), (s.outputs[2], a.inputs[0]), (a.outputs[0], c.inputs[0]), (r.outputs['Fac'], c.inputs[2]), (c.outputs[0], e.inputs[0]), (e.outputs[0], out.inputs[0])): t.links.new(q, w)
    c.inputs[1].default_value = float(kind)
    return m


class Heap:
    """Many things of one kind as one mesh, each with a figure of its own; whatever hangs over an end of the 4 m stands at the other end too."""
    def __init__(self): self.v, self.f, self.own, self.n = [], [], [], 0
    def add(self, v, f, own):
        v = np.asarray(v, float)
        for dx in (0, LONG, -LONG):
            if dx and not (v[:, 0].max() + dx > -0.02 and v[:, 0].min() + dx < LONG + 0.02): continue
            self.v.append(v + (dx, 0, 0)); self.f += [tuple(self.n + i for i in q) for q in f]; self.own += [own] * len(v); self.n += len(v)
    def lay(self, name, kind):
        if not self.n: return
        m = bpy.data.meshes.new(name); m.from_pydata(np.concatenate(self.v).tolist(), [], self.f); m.update()
        m.attributes.new('own', 'FLOAT', 'POINT').data.foreach_set('value', np.array(self.own, np.float32))
        o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); m.materials.append(kind_mat(kind))


def sheet(name, Z, wide, kind):
    """The ground as a net of heights, rows from the top of the picture down."""
    ny, nx = Z.shape; X, Y = np.meshgrid(np.linspace(0, LONG, nx), np.linspace(0, wide, ny)); V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    I = np.arange(nx * ny).reshape(ny, nx); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
    m = bpy.data.meshes.new(name); m.vertices.add(len(V)); m.vertices.foreach_set('co', V.astype(np.float32).ravel()); m.loops.add(F.size); m.loops.foreach_set('vertex_index', F.ravel()); m.polygons.add(len(F))
    m.polygons.foreach_set('loop_start', np.arange(len(F)) * 4); m.update(calc_edges=True); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); m.materials.append(kind_mat(kind))


def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for b in (bpy.data.meshes, bpy.data.cameras):
        for x in list(b): b.remove(x)


def sky_mat(reach):
    m = bpy.data.materials.get('sky') or bpy.data.materials.new('sky'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); a = t.nodes.new('ShaderNodeAmbientOcclusion'); a.inputs['Distance'].default_value = reach; a.samples = 1
    e = t.nodes.new('ShaderNodeEmission'); o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(a.outputs['AO'], e.inputs['Strength']); t.links.new(e.outputs[0], o.inputs[0]); return m


def shot(wide, px, py, samples, override=None, width=0.01):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; s.cycles.filter_width = width; s.cycles.pixel_filter_type = 'GAUSSIAN' if width > 0.1 else 'BOX'
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = px, py, 100; s.view_settings.view_transform = 'Raw'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'; s.render.film_transparent = True; s.cycles.max_bounces = 0
    cam = bpy.data.objects.get('cam')
    if not cam: c = bpy.data.cameras.new('cam'); c.type = 'ORTHO'; c.clip_end = 10; cam = bpy.data.objects.new('cam', c); bpy.context.collection.objects.link(cam)
    # (Blender's y goes up the picture, ours down it: seen from above with y turned over the shapes would be mirrored, so the rows are turned after)
    cam.location = (LONG / 2, wide / 2, 5); cam.data.ortho_scale = LONG; s.camera = cam; bpy.context.view_layer.material_override = override
    path = f'/tmp/roadwear-{os.getpid()}.exr'; s.render.filepath = path; bpy.ops.render.render(write_still=True)
    i = bpy.data.images.load(path, check_existing=False); i.colorspace_settings.name = 'Non-Color'; a = np.empty(px * py * i.channels, np.float32); i.pixels.foreach_get(a); a = a.reshape(py, px, i.channels).copy(); bpy.data.images.remove(i); os.remove(path); return a


def seen(name, reach=0.05):
    r0, r1, wide = ROWS[name]; h = r1 - r0; a = shot(wide, SIZE * K, h * K, 1); o = shot(wide, SIZE, h, 40, sky_mat(reach), 1.0)
    sky = zoom(o[..., 0], K, order=1); return a[..., 0] - 1.0, np.rint(a[..., 1]).astype(int), a[..., 2], np.clip(sky, 0, 1)


def ground(name):
    r0, r1, wide = ROWS[name]; h = (r1 - r0) * K; return np.meshgrid((np.arange(SIZE * K) + 0.5) / (SIZE * K) * LONG, (np.arange(h) + 0.5) / h * wide)


def leans(z, m, strength=1.0, most=1.2):
    """x along the row, y down it: how the surface leans, as a normal's two level parts."""
    gx = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) / (2 * m); gy = np.zeros_like(z); gy[1:-1] = (z[2:] - z[:-2]) / (2 * m)
    gx, gy = np.clip(gx * strength, -most, most), np.clip(gy * strength, -most, most); l = np.sqrt(gx * gx + gy * gy + 1); return np.stack([-gx / l, -gy / l], -1)


# ---------------------------------------------------------------- a road's edge
def rough(poly, q, m=0.012, amp=0.004):
    """An outline broken as tarmac breaks: walked in small steps, each pushed in or out."""
    P = np.array(poly.segmentize(m).exterior.coords)[:-1]
    P = P + q.uniform(-amp, amp, P.shape); r = Polygon(P); return r if r.is_valid else poly


def prism(poly, top, low, own, heap, bevel=0.004):
    """A plate: its top (a function of x, y) eased at the rim, its broken side going down and in a little."""
    P = np.array(poly.exterior.coords)[:-1]
    if poly.exterior.is_ccw is False: P = P[::-1]
    n = len(P); c = P.mean(0); d = P - c; l = np.linalg.norm(d, axis=1, keepdims=True); I = c + d * np.maximum(0, 1 - bevel / np.maximum(l, 1e-4))
    v = [(x, y, top(x, y)) for x, y in I] + [(x, y, top(x, y) - bevel * 0.8) for x, y in P] + [(x, y, low) for x, y in P]
    f = [tuple(range(n))] + [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)] + [(n + k, 2 * n + k, 2 * n + (k + 1) % n, n + (k + 1) % n) for k in range(n)]
    heap.add(v, f, own)


def stones(q, at, size, z, heap, own=None, flat=0.7):
    """Crushed stones: each a ball of twenty faces with its corners pulled about."""
    g = (1 + 5 ** 0.5) / 2; B = np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]) / 1.902
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for k, (x, y) in enumerate(at):
        M, _ = np.linalg.qr(q.normal(size=(3, 3))); v = B * q.uniform(0.72, 1.28, (12, 1)) @ M; v = v * np.array([1, q.uniform(0.6, 1), flat]); a = q.uniform(0, 6.28); c, s = math.cos(a), math.sin(a)
        v = v @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) * size[k] / 2; heap.add(v + (x, y, z(x, y) + size[k] * flat * 0.3), F, q.uniform() if own is None else own[k])


def edge(name, seed, bad):
    """bad: 0 a little crumbled .. 1 broken well into the road."""
    clear(); q = np.random.default_rng(seed); wide = ROWS[name][2]
    # the line it breaks along, with bites taken out of it
    bites = [(q.uniform(0, LONG), q.uniform(0.10, 0.2 + 0.1 * bad), q.uniform(0.07, 0.13 + 0.16 * bad)) for _ in range(4 + round(5 * bad))]
    def rim(x):
        y = INSIDE - 0.02 - 0.05 * bad + 0.17 * (fbm(x, 0 * x, 1.0, seed, 2) - 0.5) + 0.11 * (vn(x, 0 * x, 0.25, seed + 5) - 0.5) + 0.05 * (vn(x, 0 * x, 0.08, seed + 9) - 0.5)
        for bx, bw, bd in bites: d = (np.asarray(x) - bx + LONG / 2) % LONG - LONG / 2; y = y - bd * np.clip(1 - (d / bw) ** 2, 0, 1) ** 0.8
        low = 0.30 - 0.05 * bad; return np.where(y < low + 0.1, low + 0.1 * np.exp((y - low - 0.1) / 0.1), y)      # (never far into the lane)
    # the plates between its cracks: small ones by the rim, larger ones further in
    P = []
    for _ in range(9000):
        x, y = q.uniform(0, LONG), q.uniform(-0.1, INSIDE + 0.1); d = max(0.0, float(rim(np.float64(x))) - y); r = 0.045 + 0.42 * d ** 1.15 + (0.05 if d > 0.3 else 0)
        if all(min(abs(x - a), LONG - abs(x - a)) ** 2 + (y - b) ** 2 > ((r + c) / 2) ** 2 * 1.0 for a, b, c in P): P.append((x, y, r))
    A = np.array([(x + o, y) for o in (-LONG, 0, LONG) for x, y, _ in P]); V = Voronoi(A); xs = np.linspace(-0.6, LONG + 0.6, 1200); land = Polygon([(-0.6, -0.5)] + list(zip(xs, rim(xs))) + [(LONG + 0.6, -0.5)])
    # (and the long crack that runs along a road's edge where cars press it down, a second one where it is worse)
    longs = []
    for k in range(1 + (bad > 0.5)):
        cx = np.linspace(-0.6, LONG + 0.6, 700); cy = 0.36 - 0.13 * k + 0.11 * (fbm(cx, 0 * cx, 1.3, seed + 40 + k, 2) - 0.5) + 0.07 * (vn(cx, 0 * cx, 0.16, seed + 44 + k) - 0.5) + 0.02 * (vn(cx, 0 * cx, 0.04, seed + 48 + k) - 0.5); longs.append((LineString(list(zip(cx, cy))), 0.0042 - 0.001 * k))
    # (no crack is a straight line: every point is pushed aside a little by where it lies, so two plates' sides go on fitting each other)
    def bent(poly):
        p = np.array(poly.segmentize(0.012).exterior.coords)[:-1]; x, y = p[:, 0], p[:, 1]
        p = np.stack([x + 0.036 * (vn(x, y, 0.13, seed + 51) - 0.5) + 0.020 * (vn(x, y, 0.045, seed + 52) - 0.5) + 0.008 * (vn(x, y, 0.017, seed + 55) - 0.5), y + 0.036 * (vn(x, y, 0.13, seed + 53) - 0.5) + 0.020 * (vn(x, y, 0.045, seed + 54) - 0.5) + 0.008 * (vn(x, y, 0.017, seed + 56) - 0.5)], 1); r = Polygon(p)
        return r if r.is_valid else poly
    plates, gone = Heap(), []
    for i in range(len(P), 2 * len(P)):
        reg = V.regions[V.point_region[i]]
        if not reg or -1 in reg: continue
        cell = Polygon(V.vertices[reg]); d = float(rim(np.float64(A[i][0]))) - A[i][1]; cell = cell.intersection(land)
        if cell.is_empty or cell.geom_type != 'Polygon': continue
        cell = bent(cell)
        if d < 0.13 and q.uniform() < (0.24 + 0.3 * bad) * (1 - max(0, d) / 0.16): gone.append((A[i], cell)); continue
        gap = 0.0006 + (0.0046 + 0.003 * bad) * math.exp(-max(0, d) / (0.10 + 0.07 * bad)); cell = cell.buffer(-gap / 2 * q.choice((0.1, 0.35, 0.8, 1.2, 1.9)), join_style='mitre')
        for line, w in longs: cell = cell.difference(line.buffer(w * q.uniform(0.6, 1.5)))
        sag = 0.0 if d > 0.3 else -0.017 * math.exp(-max(0, d) / 0.09) * q.uniform(0.2, 1.3) * (0.7 + 0.6 * bad); tx, ty = q.normal(0, 0.05 * math.exp(-max(0, d) / 0.1), 2); own = q.uniform()
        for c in (cell.geoms if hasattr(cell, 'geoms') else [cell]):
            if c.is_empty or c.area < 6e-5 or c.geom_type != 'Polygon': continue
            c = rough(Polygon(c.exterior), q, 0.012, 0.0008 if d > 0.15 else 0.0018); mx, my = c.centroid.coords[0]
            prism(c, lambda x, y: sag + (x - mx) * tx + (y - my) * ty, -0.075, own, plates)
    plates.lay('plates', PLATE)
    # the bed under it, and the ground beside it
    nx, ny = 1000, 300; X, Y = np.meshgrid(np.linspace(0, LONG, nx), np.linspace(0, wide, ny)); out = Y - rim(X); bed = lambda x, y, o: mix(-0.038, -0.006, ss(0.02, 0.2, o)) + 0.010 * (fbm(x, y, 0.09, seed + 60, 3) - 0.5)
    sheet('bed', np.where(out < 0.0, -0.038, bed(X, Y, out)).astype(np.float32), wide, BED)
    z = lambda x, y: float(bed(np.float64(x), np.float64(y), float(y - rim(np.float64(x)))))
    # stones: thick in the broken rim, thinning out over the ground; a few up on the road
    at, size = [], []
    for _ in range(round(5200 + 2600 * bad)):
        x = q.uniform(0, LONG); o = q.exponential(0.085 + 0.03 * bad) - 0.012; y = float(rim(np.float64(x))) + o
        if y < wide - 0.02: at.append((x, y)); size.append(min(0.03, 0.0045 + q.exponential(0.0045) + (0.004 if o < 0.06 else 0)))
    heap = Heap(); stones(q, at, size, z, heap); heap.lay('stones', STONE)
    up = Heap(); on = [(q.uniform(0, LONG), None) for _ in range(150)]; on = [(x, float(rim(np.float64(x))) - q.exponential(0.09)) for x, _ in on]; stones(q, on, q.uniform(0.004, 0.012, len(on)), lambda x, y: 0.0, up); up.lay('stones up', STONE)
    # what broke off lies where it was pushed: chunks of tarmac, their broken sides up or not
    chunks = Heap()
    for (x, y), cell in gone:
        if q.uniform() < 0.3 or cell.geom_type != 'Polygon' or cell.area < 1e-4: continue
        s = q.uniform(0.45, 0.85); c = affinity.rotate(affinity.scale(cell, s, s), q.uniform(-70, 70)); dx, dy = q.normal(0, 0.05), abs(q.normal(0.05, 0.06)); c = rough(affinity.translate(c, dx, dy), q, 0.01, 0.004); mx, my = c.centroid.coords[0]
        if my > wide - 0.08: continue
        zz = z(mx, my); tx, ty = q.normal(0, 0.17, 2); prism(c, lambda a, b: zz + 0.028 + (a - mx) * tx + (b - my) * ty, zz - 0.02, q.uniform(), chunks, 0.005)
    for _ in range(round(50 + 70 * bad)):
        x = q.uniform(0, LONG); y = float(rim(np.float64(x))) + q.exponential(0.11) + 0.01; n = q.integers(5, 8); r = q.uniform(0.010, 0.032)
        if y > wide - 0.05: continue
        a = np.sort(q.uniform(0, 6.28, n)); c = Polygon([(x + r * q.uniform(0.7, 1.2) * math.cos(t), y + r * q.uniform(0.7, 1.2) * math.sin(t)) for t in a])
        if not c.is_valid or c.area < 5e-5: continue
        zz = z(x, y); tx, ty = q.normal(0, 0.25, 2); prism(c, lambda p, o: zz + r * 0.8 + (p - x) * tx + (o - y) * ty, zz - 0.01, q.uniform(), chunks, 0.003)
    chunks.lay('chunks', CHUNK)

    H, kind, own, sky = seen(name); X, Y = ground(name); R = rim(X); out = Y - R; m = LONG / (SIZE * K); grain = fbm(X, Y, 0.012, seed + 70, 3); spot = vn(X, Y, 0.007, seed + 75); big = fbm(X, Y, 0.35, seed + 78, 3)
    # (tarmac's own stones, where it is broken open or its top is worn: the road itself is what lies there, so a plate that lies flat shows nothing of ours)
    tarmac = mix(rgb(0x5d5c61), rgb(0x86837f), ss(0.55, 0.75, spot)[..., None]) * (0.78 + 0.44 * grain)[..., None]
    earth = mix(rgb(0x5d5348), rgb(0x857a6b), fbm(X, Y, 0.05, seed + 80, 3)[..., None]) * (0.8 + 0.4 * grain)[..., None]
    P4 = np.array([rgb(c) for c in (0x9b9791, 0x7d7a77, 0xb0a99e, 0x8f8478, 0x6a686a, 0xa59a8e)], np.float32); stone = P4[(own * 997 % 1 * len(P4)).astype(int).clip(0, 5)] * (0.82 + 0.36 * vn(X, Y, 0.004, seed + 82))[..., None]
    col = np.zeros(H.shape + (3,), np.float32); rank = np.zeros_like(H)
    deep = ss(-0.006, -0.02, H)                                                 # (down in a crack)
    near = np.exp(-np.clip(-out, 0, None) / 0.17)
    k = kind == PLATE; low = ss(-0.0015, -0.012, H); col = np.where(k[..., None], tarmac * mix(1.0, 0.86, low)[..., None], col); shade = np.clip(1.15 * (1 - sky), 0, 1); rank = np.where(k, np.maximum(0.62 * low * near + 0.30 * ss(0.10, 0.0, -out), shade * (0.35 + 0.6 * near)), rank)
    k = (kind == BED) & (out < 0.004); col = np.where(k[..., None], rgb(0x35302b) * (0.7 + 0.6 * grain)[..., None], col); rank = np.where(k, 0.52 + 0.48 * near, rank)
    # (the long crack counts as much as the rim)
    for line, _ in longs:
        c = np.array(line.coords); d = np.abs(Y - np.interp(X, c[:, 0], c[:, 1])); rank = np.where((kind == BED) & (d < 0.012), np.maximum(rank, 0.74 + 0.26 * ss(0.35, 0.6, vn(X, 0 * Y, 0.5, seed + 90))), rank)
    # (where the road is gone but would lie, the bed covers it whole; past the road's own line it thins out over whatever ground is there)
    past = Y - np.maximum(R, INSIDE - 0.03); k = (kind == BED) & (out >= 0.004); fade = np.exp(-np.clip(past, 0, None) / (0.10 + 0.05 * bad)) * mix(1.0, 0.45, ss(0.05, 0.36, INSIDE - Y)); col = np.where(k[..., None], earth, col); rank = np.where(k, np.clip(fade * (0.9 + 0.55 * (big - 0.42) * ss(-0.02, 0.06, past)) + 0.25 * (grain - 0.5) * fade * ss(-0.02, 0.06, past), 0, 1), rank)
    k = kind == STONE; col = np.where(k[..., None], stone, col); rank = np.where(k, np.where(past < 0, np.maximum(rank, 0.9 * fade), np.clip(0.98 - 1.05 * np.clip(past, 0, None) - 0.34 * own, 0.16, 1)) * np.where(out < -0.02, 0.8 - 0.4 * own, 1), rank)
    k = kind == CHUNK; col = np.where(k[..., None], tarmac * 0.92, col); rank = np.where(k, np.clip(1.0 - 0.6 * np.clip(past, 0, None) - 0.35 * own, 0.3, 1), rank)
    # (soft at both sides of the row: nothing ends in a straight line)
    rank = rank * ss(0, 0.06, Y) * ss(wide, wide - 0.1, Y)
    col = col * mix(0.36, 1.0, sky ** 0.9)[..., None]
    relief = np.clip(H, -0.03, 0.05) + 0.0016 * (spot - 0.5) + 0.001 * (grain - 0.5)
    return col, rank, leans(relief, m, 0.8), np.full_like(H, 0.92)


# ---------------------------------------------------------------- cracks
def wander(X, seed, amp, sharp):
    """A crack's way: long bends, then the short zigzag round the stones."""
    return amp * 2 * (fbm(X, 0 * X, 1.6, seed, 2) - 0.5) + sharp * 2 * (vn(X, 0 * X, 0.17, seed + 3) - 0.5) + 0.5 * sharp * 2 * (vn(X, 0 * X, 0.06, seed + 6) - 0.5) + 0.25 * sharp * 2 * (vn(X, 0 * X, 0.022, seed + 8) - 0.5)


def poured(name, seed, half, amp, sharp, branches=0):
    """Tar poured along a crack: a flat band with soft shoulders, in lengths where the pourer stopped, thin or gone where wheels have carried it off."""
    clear(); wide = ROWS[name][2]; X, Y = ground(name); m = LONG / (SIZE * K); q = np.random.default_rng(seed); own = lambda k: _lat(np.floor(X / LONG * 6), 0 * X + k, seed)
    line = wide / 2 + wander(X, seed, amp, sharp); w = half * (0.72 + 0.56 * vn(X, 0 * X, 0.4, seed + 11) + 0.34 * (vn(X, 0 * X, 0.05, seed + 13) - 0.5)); D = np.abs(Y - line) + 0.004 * (vn(X, Y, 0.02, seed + 15) - 0.5)
    band = ss(1.0, 0.72, D / w); crack = D
    for _ in range(branches):
        x0, L, side = q.uniform(0, LONG), q.uniform(0.18, 0.42), q.choice((-1, 1)); dx = (X - x0) % LONG; t = np.clip(dx / L, 0, 1); d = np.abs(Y - (line + side * (wide * 0.44) * t ** 1.2 + 0.012 * (vn(X, 0 * X, 0.05, seed + 21) - 0.5) * 4 * t)) + 0.003 * (vn(X, Y, 0.02, seed + 16) - 0.5)
        on = (dx < L); band = np.maximum(band, np.where(on, ss(1.0, 0.7, d / (w * mix(0.8, 0.35, t))), 0)); crack = np.where(on, np.minimum(crack, d), crack)
    thin = fbm(X, Y, 0.35, seed + 17, 3); lap = ss(0.0, 0.05, (X / LONG * 6) % 1); high = band * (0.0028 + 0.0016 * (thin - 0.5)) + band * 0.0006 * (1 - lap); open_ = ss(0.0028, 0.0008, crack) * ss(0.55, 0.75, vn(X, 0 * X, 0.3, seed + 19))
    sheet('road', zoom((high - 0.006 * open_)[::2, ::2], 1, order=0).astype(np.float32), wide, TAR); H, kind, _, sky = seen(name, 0.02); H = high - 0.006 * open_ + 0.0003 * (fbm(X, Y, 0.01, seed + 23, 3) - 0.5)
    grit = ss(0.62, 0.8, vn(X, Y, 0.006, seed + 25)) * ss(0.4, 0.75, fbm(X, Y, 0.12, seed + 27, 3)); col = mix(rgb(0x27262b), rgb(0x3d3b40), fbm(X, Y, 0.06, seed + 29, 3)[..., None]); col = mix(col, rgb(0x6d6a68), (0.55 * grit)[..., None]) * (1 - 0.65 * open_)[..., None] * mix(0.5, 1, sky)[..., None]
    rank = band * np.clip(0.55 + 0.75 * (thin - 0.22) + 0.12 * own(1), 0, 1); rank = np.maximum(rank, 0.95 * open_)
    return col, rank, leans(H, m, 2.2), mix(0.34, 0.75, np.clip(grit + 0.5 * (1 - band), 0, 1))


def split(name, seed):
    """A crack nobody has filled: a dark line that forks, its rims crumbled, dust in it."""
    clear(); wide = ROWS[name][2]; X, Y = ground(name); m = LONG / (SIZE * K); q = np.random.default_rng(seed); line = wide / 2 + wander(X, seed, 0.05, 0.028); W = 0.0016 + 0.0042 * fbm(X, 0 * X, 0.5, seed + 2, 3) ** 1.5 * 2
    D = np.abs(Y - line); depth = ss(1.25, 0.6, D / W); rk = 0.72 + 0.28 * ss(0.3, 0.6, vn(X, 0 * X, 0.7, seed + 4)); rank = depth * rk
    for k in range(17):
        x0, L, side, e = q.uniform(0, LONG), q.uniform(0.12, 0.5), q.choice((-1, 1)), q.uniform(0.7, 1.6); back = q.choice((False, True)); dx = (X - x0) % LONG; t = np.clip(dx / L, 0, 1); t = 1 - t if back else t
        d = np.abs(Y - (line + side * wide * q.uniform(0.2, 0.42) * t ** e + 0.02 * (vn(X, 0 * X, 0.045, seed + 31 + k) - 0.5) * 2)); d = d / np.sqrt(1 + (wide * 0.35 / L) ** 2); w = mix(0.0032, 0.0012, t); c = np.where(dx < L, ss(1.25, 0.6, d / w), 0); depth = np.maximum(depth, c); rank = np.maximum(rank, c * mix(0.7, 0.34, t))
    crumb = ss(0.55, 0.7, vn(X, Y, 0.011, seed + 6)) * ss(0.03, 0.006, D) * ss(0.45, 0.7, vn(X, 0 * X, 0.22, seed + 7)); Z = -0.008 * depth - 0.0025 * crumb
    sheet('road', Z[::2, ::2].astype(np.float32), wide, SKIN); _, _, _, sky = seen(name, 0.02); dust = fbm(X, Y, 0.04, seed + 9, 3); col = mix(rgb(0x2a2726), rgb(0x5b5148), (0.6 * dust)[..., None]); col = np.where((depth < 0.3)[..., None], rgb(0x55534f), col) * mix(0.6, 1, sky)[..., None]
    return col, np.clip(np.maximum(rank, 0.6 * crumb), 0, 1), leans(Z, m, 1.0), np.full_like(X, 0.95)


def wear_row(name):
    if name == 'edgeA': return edge(name, 11, 0.25)
    if name == 'edgeB': return edge(name, 29, 0.9)
    if name == 'seal': return poured(name, 41, 0.040, 0.06, 0.030, 5)
    if name == 'seam': return poured(name, 57, 0.024, 0.07, 0.022, 3)
    if name == 'fine': return split(name, 73)
    return poured(name, 91, 0.017, 0.004, 0.0025)


# ---------------------------------------------------------------- the picture
def half(a): s = a.shape; return a.reshape(s[0] // 2, 2, s[1] // 2, 2, -1).mean((1, 3)).reshape((s[0] // 2, s[1] // 2) + s[2:])


def by_cover(col, a):
    """Halved with each point weighed by how surely it shows, or the clear parts' colour would creep into every edge."""
    w = a[..., None] + 0.02; return half(col * w) / half(w), half(a)


def main():
    if '--row' in args:                                                          # (one row, for the process that asked)
        name, to = args[args.index('--row') + 1:][:2]; np.savez(to, *wear_row(name)); return
    rows = [a for a in args if a in ROWS]
    if not rows and 'bits' not in args: rows = list(ROWS)
    if rows:
        C = np.zeros((SIZE, SIZE, 4), np.float32); N = np.zeros((SIZE, SIZE, 3), np.float32); N[...] = (0.5, 0.5, 0.92); C[..., :3] = rgb(0x5a585a)
        import subprocess
        asked = {name: subprocess.Popen([sys.executable, os.path.abspath(__file__), '--row', name, f'/tmp/roadwear-{name}.npz'], stdout=subprocess.DEVNULL) for name in rows}
        for name in rows:
            asked[name].wait(); d = np.load(f'/tmp/roadwear-{name}.npz'); r0, r1, _ = ROWS[name]; col, a, n, r = (d[f'arr_{i}'] for i in range(4)); c, a = by_cover(np.clip(col, 0, 1), np.clip(a, 0, 1)); C[r0:r1, :, :3] = c; C[r0:r1, :, 3] = a; N[r0:r1, :, :2] = 0.5 + 0.5 * half(n); N[r0:r1, :, 2] = half(np.asarray(r, np.float32)); print(name, 'shows', round(float((a > 0.5).mean()), 3), flush=True)
        whole = len(rows) == len(ROWS); out = os.path.join(ROOT, 'public', 'data', 'roads') if whole else (LOOK or '/tmp'); os.makedirs(out, exist_ok=True); u8 = lambda a: (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
        Image.fromarray(u8(C), 'RGBA').save(os.path.join(out, 'wear.webp'), quality=86, alpha_quality=82, method=6, exact=True); Image.fromarray(u8(N), 'RGB').save(os.path.join(out, 'wear-n.webp'), quality=84, method=6)
        c, a = by_cover(C[..., :3], C[..., 3]); Image.fromarray(u8(np.dstack([c, a])), 'RGBA').save(os.path.join(out, 'wear-s.webp'), quality=84, alpha_quality=80, method=6, exact=True)
        for f in ('wear.webp', 'wear-n.webp', 'wear-s.webp'): print(f, os.path.getsize(os.path.join(out, f)) // 1024, 'KB')
        if LOOK:                                                                # (as it lies on a road, all of it and the high ranks alone)
            os.makedirs(LOOK, exist_ok=True); road = rgb(0x8d8b90); green = rgb(0x6d7a4f); L = np.zeros((SIZE, SIZE, 3), np.float32) + road
            for r0, _, w in (ROWS['edgeA'], ROWS['edgeB']): L[r0 + int(INSIDE / w * 307):r0 + 307] = green
            for tag, s in (('all', 1.0), ('some', 0.45)): t = ss(1 - s, 1.25 - 0.85 * s, C[..., 3])[..., None]; Image.fromarray(u8(L * (1 - t) + C[..., :3] * t)).save(os.path.join(LOOK, f'wear-{tag}.jpg'), quality=92)
    if not rows or len(rows) == len(ROWS):
        import litter as T
        old = T.rgb(0x6b696c); inner = T.rgb(0x8a8681)
        def u_chunk(q):
            v, f, c = T.moved(T.shard(q, 13, old, 0.42), 0.055); return v, f, [old if v[list(p)][:, 2].min() > v[:, 2].max() * 0.55 else inner * q.uniform(0.75, 1.1) for p in f]
        T.units([('chunk', u_chunk, 5, 0), ('crumble', lambda q: T.moved(T.shard(q, 10, T.rgb(0x777473), 0.6), 0.02), 8, 0), ('gravel', lambda q: T.moved(T.shard(q, 11, T.rgb(0xb4aea4)), 0.0125), 3, 1)], 'road.bin')


if __name__ == '__main__': main()
