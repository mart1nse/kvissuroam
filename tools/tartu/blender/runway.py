"""The runway of the drag strip at Ülenurme (Martin, 28 Dec 2026: "perhaps revamp ülenurma drag strip tarmac its lines and other items with blender
and make it a notch nicer"): three pictures in public/data/tartu/, read by src/world/runwayfine.js.

    /path/to/python-with-bpy tools/tartu/blender/runway.py [stones] [wear] [rubber] [--look <dir>]        (all three: some 3 minutes)

 runway-stones.webp   TILE m of the runway's top as crushed stone rolled into tar, every stone modelled, seen from straight above; it joins on to itself.
                      Red and green: which way the top leans there (x, y), blue: how light, its nooks dark, alpha: how high (the stones' tops 255, the
                      tar between them low: paint and rubber go off the tops first). -s: half as fine, a phone's.
 runway-wear.webp     the whole width of it, ACROSS by LONG m, joining on to itself along: red how light (the paver's lanes, mended pieces, old
                      stains; 128 as it is), green the tar poured into its joints and cracks, blue how much paint has worn off there.
 runway-rubber.webp   the rubber of both lanes, from RD0 m before the start line on: as Malmi's is made (tools/hel/malmi-rubber.py), hundreds of
                      soft streaks over each other, but where the logged runs really went (public/data/drag-line.json).
"""
import base64
import json
import math
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
OUT = os.path.join(ROOT, 'public', 'data', 'tartu')
args = sys.argv[1:]
LOOK = args[args.index('--look') + 1] if '--look' in args else None
want = [a for a in args if a in ('stones', 'wear', 'rubber')] or ['stones', 'wear', 'rubber']
TILE, PX = 1.5, 1024                              # m and dots of the stones' picture
ACROSS, LONG = 32.0, 64.0                         # m of the wear's picture, 512 x 1024 dots
RD0, RLONG, RWIDE = -28.0, 384.0, 20.0            # m of the rubber's, 2048 x 512


def save(im, name, q, **kw):
    p = os.path.join(OUT, name); im.save(p, quality=q, method=6, **kw); print(f'  {name}: {os.path.getsize(p) / 1024:.0f} KB {im.size}')


# ------------------------------------------------------------------ the stones, in Blender
def stones():
    import bpy
    import bmesh
    rnd = np.random.default_rng(1110)
    bpy.ops.wm.read_factory_settings(use_empty=True)

    def shard(n):
        """crushed stone: the hull of a few points, its top rolled flat"""
        bm = bmesh.new(); p = rnd.normal(size=(n, 3)); p /= np.linalg.norm(p, axis=1)[:, None]
        p *= rnd.uniform(0.8, 1.0, (n, 1)) * np.array([1, rnd.uniform(0.68, 0.95), 0.75]); p[:, 2] = np.minimum(p[:, 2], 0.3 + 0.1 * p[:, 0] * rnd.uniform(-1, 1))
        for q in p: bm.verts.new(q)
        r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[g for g in set(r['geom_interior'] + r['geom_unused']) if isinstance(g, bmesh.types.BMVert)], context='VERTS')
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces)
        bm.verts.ensure_lookup_table(); v = np.array([q.co[:] for q in bm.verts]); f = np.array([[q.index for q in t.verts] for t in bm.faces]); bm.free()
        return v, f[v[f].mean(1)[:, 2] > -0.35]                                       # (nothing of its underside)
    kinds = [shard(int(n)) for n in rnd.integers(9, 15, 14)]

    # where they lie: the coarse ones first, each no nearer to another than their sizes, then finer ones in what is left
    cell = 0.008; G = int(TILE / cell) + 1; grid = [[] for _ in range(G * G)]; put = []
    for size0, size1, tries in ((0.0060, 0.0090, 40000), (0.0040, 0.0060, 90000), (0.0022, 0.0038, 170000)):
        xy = rnd.uniform(0, TILE, (tries, 2)); ss = rnd.uniform(size0, size1, tries)
        for (x, y), s in zip(xy, ss):
            i, j = int(x / cell), int(y / cell); ok = True
            for a in range(-3, 4):
                for b in range(-3, 4):
                    for (u, w, t) in grid[((j + b) % G) * G + (i + a) % G]:
                        dx = abs(x - u); dy = abs(y - w); dx = min(dx, TILE - dx); dy = min(dy, TILE - dy)
                        if dx * dx + dy * dy < (0.80 * (s + t)) ** 2: ok = False; break
                    if not ok: break
                if not ok: break
            if ok: grid[j * G + i].append((x, y, s)); put.append((x, y, s))
    print('  stones laid', len(put))
    V, F, C, o = [], [], [], 0
    pal = np.array([[0.40, 0.39, 0.39], [0.33, 0.33, 0.35], [0.47, 0.45, 0.43], [0.27, 0.27, 0.29], [0.44, 0.39, 0.37], [0.60, 0.58, 0.55]])
    for x, y, s in put:
        v, f = kinds[rnd.integers(len(kinds))]; a = rnd.uniform(0, 6.2832); c, d = math.cos(a), math.sin(a)
        tx, ty = rnd.normal(0, 0.07, 2)
        q = np.stack([v[:, 0] * c - v[:, 1] * d, v[:, 0] * d + v[:, 1] * c, v[:, 2] + v[:, 0] * tx + v[:, 1] * ty], 1) * s * 1.16
        q[:, 2] += 0.0034 - 0.32 * s + rnd.normal(0, 0.0004)
        col = pal[min(5, int(rnd.choice(6, p=[0.3, 0.24, 0.18, 0.12, 0.1, 0.06])))] * rnd.uniform(0.85, 1.12)
        for ox in ((0, TILE) if x < 0.02 else (0, -TILE) if x > TILE - 0.02 else (0,)):
            for oy in ((0, TILE) if y < 0.02 else (0, -TILE) if y > TILE - 0.02 else (0,)):
                V.append(q + (x + ox, y + oy, 0)); F.append(f + o); C.append(np.repeat(col[None], len(f), 0)); o += len(v)
    # the tar they lie in: a sheet with sand in it, a little up and down
    n = 512; g = np.linspace(0, TILE, n + 1); h = gaussian_filter(rnd.normal(size=(n, n)), 1.1, mode='wrap'); h = np.pad(h / h.std(), (0, 1), mode='wrap') * 0.00035
    X, Y = np.meshgrid(g, g); V.append(np.stack([X.ravel(), Y.ravel(), h.ravel()], 1)); i = np.arange(n * n).reshape(n, n); i = i + (i // n)
    a = i.ravel(); q = np.concatenate([np.stack([a, a + 1, a + n + 2], 1), np.stack([a, a + n + 2, a + n + 1], 1)]); F.append(q + o); C.append(np.repeat([[0.17, 0.168, 0.175]], len(q), 0) * rnd.uniform(0.75, 1.3, (len(q), 1)))
    V, F, C = np.concatenate(V), np.concatenate(F), np.concatenate(C); print('  triangles', len(F))
    me = bpy.data.meshes.new('top'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel())
    me.loops.add(len(F) * 3); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F), dtype=np.int32) * 3); me.update()
    at = me.color_attributes.new('col', 'FLOAT_COLOR', 'CORNER'); at.data.foreach_set('color', np.repeat(np.c_[C, np.ones(len(C))], 3, 0).astype(np.float32).ravel())
    ob = bpy.data.objects.new('top', me); sc = bpy.context.scene; sc.collection.objects.link(ob)
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = TILE; cam.clip_end = 5; co = bpy.data.objects.new('c', cam); co.location = (TILE / 2, TILE / 2, 1); sc.collection.objects.link(co); sc.camera = co
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0
    sc.render.resolution_x = sc.render.resolution_y = PX; sc.view_settings.view_transform = 'Raw'
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '16'; sc.render.image_settings.color_mode = 'RGB'
    mat = bpy.data.materials.new('m'); mat.use_nodes = True; me.materials.append(mat); nt = mat.node_tree
    out = []
    for what, samples in (('lean', 24), ('grey', 40), ('high', 16)):
        nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; em = N('ShaderNodeEmission'); o_ = N('ShaderNodeOutputMaterial'); L(em.outputs[0], o_.inputs[0])
        if what == 'grey':
            ao = N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.007; ao.samples = 8; c = N('ShaderNodeVertexColor'); c.layer_name = 'col'; L(c.outputs[0], ao.inputs['Color']); L(ao.outputs['Color'], em.inputs[0])
        else:
            ge = N('ShaderNodeNewGeometry'); m = N('ShaderNodeVectorMath'); m.operation = 'MULTIPLY_ADD'
            L(ge.outputs['Normal' if what == 'lean' else 'Position'], m.inputs[0]); m.inputs[1].default_value = (0.5, 0.5, 0.5) if what == 'lean' else (0, 0, 200); m.inputs[2].default_value = (0.5, 0.5, 0.5) if what == 'lean' else (0, 0, 0.2)
            L(m.outputs[0], em.inputs[0])
        sc.cycles.samples = samples; f = f'/tmp/runway-{what}.exr'; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.filepath = f; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(f); im.colorspace_settings.name = 'Non-Color'; p = np.empty(PX * PX * 4, np.float32); im.pixels.foreach_get(p); out.append(p.reshape(PX, PX, 4)[::-1, :, :3])
    lean, grey, high = out
    H = np.clip((high[..., 2] - 0.2) / (np.percentile(high[..., 2], 97) - 0.2), 0, 1)
    B = grey.mean(-1); B = np.clip(B, 0, 1) ** (1 / 2.2)
    print('  mean grey', B.mean(), 'high', H.mean(), 'lean', np.abs(lean[..., :2] - 0.5).mean())
    a = np.stack([lean[..., 0], lean[..., 1], B, H], -1); im = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA')
    save(im, 'runway-stones.webp', 56, alpha_quality=45, exact=True)
    s = (a.reshape(PX // 2, 2, PX // 2, 2, 4).mean((1, 3)) * 255 + 0.5).astype(np.uint8); save(Image.fromarray(s, 'RGBA'), 'runway-stones-s.webp', 60, alpha_quality=45, exact=True)
    if LOOK:
        light = np.clip((lean[..., 0] - 0.5) * 2 * 0.6 + (lean[..., 1] - 0.5) * 2 * 0.3 + lean[..., 2] * 0.6, 0, 1.4)
        Image.fromarray((np.clip(B * light * 1.3, 0, 1) * 255).astype(np.uint8)).save(f'{LOOK}/stones.png')


# ------------------------------------------------------------------ its age
def noise(rnd, h, w, s, sy=None):
    n = gaussian_filter(rnd.normal(size=(h, w)), (sy or s, s), mode='wrap'); return n / n.std()


def wear():
    rnd = np.random.default_rng(26); W, H = 512, 1024; m = W / ACROSS
    x = (np.arange(W) + 0.5) / m - ACROSS / 2; y = (np.arange(H) + 0.5) / m
    X, Y = np.meshgrid(x, y)
    tone = 0.035 * noise(rnd, H, W, 34, 60) + 0.022 * noise(rnd, H, W, 9, 22) + 0.012 * noise(rnd, H, W, 2.2)
    seal = np.zeros((H, W))
    # the paver's lanes, 5 m wide, each a shade of its own and rolled a little darker along its middle; their joints poured with tar, worn off in places
    joints = [-12.6, -7.6, -2.55, 2.5, 7.6, 12.7]
    for a, b in zip([-17] + joints, joints + [17]):
        tone += np.where((X >= a) & (X < b), rnd.uniform(-0.05, 0.05) - 0.018 * np.cos((X - a) / (b - a) * 2 * math.pi), 0)
    wob = lambda amp, s: amp * noise(rnd, 1, H, s)[0]
    for j in joints:
        d = np.abs(X - (j + wob(0.035, 14) + wob(0.012, 2.5))[:, None]); keep = np.clip(0.55 + 0.6 * noise(rnd, H, 1, 1, 22)[:, 0], 0, 1)[:, None]
        seal = np.maximum(seal, np.clip((0.055 + 0.03 * noise(rnd, H, 1, 1, 5)[:, 0:1] - d) / 0.05, 0, 1) * (0.25 + 0.65 * keep)); tone -= 0.05 * np.exp(-(d / 0.2) ** 2)
    # cracks: across from edge to joint as frost makes them, and thin ones that wander along; some sealed, broad and black, some only a hair
    def crack(p, wide, dark):
        """p: points (x, y); drawn round the ends of the picture"""
        nonlocal seal
        p = np.array(p); t = np.linspace(0, 1, len(p)); n = int(np.linalg.norm(np.diff(p, axis=0), axis=1).sum() * m * 1.4) + 2; tt = np.linspace(0, 1, n)
        px = np.interp(tt, t, p[:, 0]) + 0.05 * gaussian_filter1d(rnd.normal(size=n), 2.0) + 0.22 * gaussian_filter1d(rnd.normal(size=n), 9); py = np.interp(tt, t, p[:, 1]) + 0.05 * gaussian_filter1d(rnd.normal(size=n), 2.0) + 0.3 * gaussian_filter1d(rnd.normal(size=n), 9)
        for a, b in zip(px, py):
            i, j = (a + ACROSS / 2) * m - 0.5, b * m - 0.5
            for jj in range(int(j) - 2, int(j) + 4):
                for ii in range(int(i) - 2, int(i) + 4):
                    if 0 <= ii < W:
                        v = np.clip((wide * m / 2 + 0.55 - math.hypot(ii - i, jj - j)), 0, 1) * dark
                        if v > seal[jj % H, ii]: seal[jj % H, ii] = v
    for yy in (5.5, 17.0, 26.5, 41.0, 52.5, 59.0):
        a, b = sorted(rnd.choice([-15.5] + joints + [15.5], 2, replace=False)); sealed = rnd.random() < 0.55
        crack([(a, yy), ((a + b) / 2, yy + rnd.uniform(-1, 1)), (b, yy + rnd.uniform(-1.2, 1.2))], 0.09 if sealed else 0.035, 0.8 if sealed else 0.4)
        if rnd.random() < 0.6: c = a + (b - a) * rnd.uniform(0.3, 0.7); crack([(c, yy), (c + rnd.uniform(-1, 1), yy + rnd.uniform(1.5, 3.5))], 0.035, 0.4)
    for _ in range(9):
        a, b, l = rnd.uniform(-14, 14), rnd.uniform(0, LONG), rnd.uniform(2, 7); crack([(a, b), (a + rnd.uniform(-0.6, 0.6), b + l / 2), (a + rnd.uniform(-0.8, 0.8), b + l)], 0.03, 0.35)
    # three pieces milled out and laid again: as broad as their lane or half of it, only a little darker, a bead of tar round them (never a dark square: his picture)
    for a, b, y0, l in ((-7.55, -4.9, 12.0, 6.2), (7.65, 12.65, 33.0, 8.5), (-12.55, -9.8, 46.5, 4.2)):
        ex = np.minimum(X - a, b - X) + 0.02 * noise(rnd, H, W, 3); ey = np.minimum(Y - y0, y0 + l - Y) + 0.02 * noise(rnd, H, W, 3); e = np.minimum(ex, ey)
        tone -= 0.03 * np.clip(e / 0.12, 0, 1); seal = np.maximum(seal, 0.4 * np.clip(1 - np.abs(e) / 0.06, 0, 1))
    for _ in range(26):                          # oil and kerosene, long dry
        a, b, r = rnd.uniform(-15, 15), rnd.uniform(0, LONG), rnd.uniform(0.12, 0.6); dy = (Y - b + LONG / 2) % LONG - LONG / 2
        q = np.hypot(X - a, dy * 0.8) / r + 0.22 * noise(rnd, H, W, 5); tone -= rnd.uniform(0.02, 0.07) * np.clip(1.25 - q, 0, 1)
    off = 0.5 + 0.17 * noise(rnd, H, W, 11, 20) + 0.13 * noise(rnd, H, W, 2.0) + 0.07 * noise(rnd, H, W, 0.7)
    a = np.stack([0.5 + tone * 2, seal, off], -1); im = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)); save(im, 'runway-wear.webp', 80)
    if LOOK: im.save(f'{LOOK}/wear.png')


# ------------------------------------------------------------------ the rubber
def rubber():
    rnd = np.random.default_rng(402); W, H, UP = 2048, 512, 2; m = W / RLONG
    s = RD0 + (np.arange(W) + 0.5) / m; rows = (np.arange(H * UP) + 0.5) * RWIDE / H / UP - RWIDE / 2; heap = np.zeros((H * UP, W), np.float32)
    ease = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    def wander(long, much):
        pad = int(long * m * 3) + 4; w = gaussian_filter1d(rnd.normal(size=W + 2 * pad), long * m / 2)[pad:W + pad]; return much * w / w.std()
    def streak(o, a, wide=0.27):
        if a.max() < 1e-3: return
        k = np.nonzero(a > 1e-4)[0]; k0, k1 = k[0], k[-1] + 1; o = o[k0:k1]; r0 = max(0, int((o.min() - 0.4 + RWIDE / 2) * H * UP / RWIDE)); r1 = min(H * UP, int((o.max() + 0.4 + RWIDE / 2) * H * UP / RWIDE) + 1)
        r = np.abs(rows[r0:r1, None] - o[None]) / (wide / 2)
        heap[r0:r1, k0:k1] += (a[k0:k1] * np.clip((1.18 - r) / 0.36, 0, 1) * (0.72 + 0.28 * np.clip(r, 0, 1) ** 2)).astype(np.float32)
    # where the logged runs went, across each lane: their share by the metre, that the streaks are drawn out of
    j = json.load(open(os.path.join(ROOT, 'public', 'data', 'drag-line.json'))); P = json.load(open(os.path.join(ROOT, 'src', 'race', 'dragpath.json')))['pts']
    band = np.frombuffer(base64.b64decode(j['band']), np.uint8).reshape(j['rows'], j['cols']).astype(float); acr = -j['e'] + np.arange(j['cols']) * j['od']
    # (the strip's own frame: src/race/dragstrip.js, src/world/lennujaam.js)
    A, B = np.array([-1231.9, 11083.2]), np.array([558.3, 10962.2]); U = (B - A) / np.linalg.norm(B - A); O = A + U * 1110; D = -U; R = np.array([-D[1], D[0]])
    p0 = np.array(P[0]) - O; d0 = p0 @ D; w0 = p0 @ R; print(f'  the logged line begins {d0:.1f} m down the strip, {w0:.1f} m across')
    mean = {}
    for lane in (5.5, -5.5):
        on = np.abs(acr + w0 - lane) < 3.4; q = band[:, on]; xs = acr[on] + w0; t = q.sum(1); mid = np.where(t > 0, (q * xs).sum(1) / np.maximum(t, 1), lane); mean[lane] = gaussian_filter1d(np.interp(s, d0 + np.arange(j['rows']) * j['os'], mid), 6 * m)
        print(f'  lane {lane}: driven middle at 0, 50, 150, 300 m:', ', '.join(f'{np.interp(v, s, mean[lane]):.2f}' for v in (0, 50, 150, 300)))
    for lane in (5.5, -5.5):
        mid = lane + np.clip(mean[lane] - lane, -0.5, 0.5)
        for k in range(120):                     # launches, let go one after another; every sixth steps out, every ninth is a fresh black one, a few held right down the strip
            front = k % 4 == 3; s0 = -(rnd.uniform(0.5, 1.3) if front else rnd.normal(3.4, 0.45)) - rnd.gamma(1.4, 0.8) * (k % 3 == 0)
            far = min(200.0, 16 + rnd.gamma(1.8, 24)) if k % 9 and k % 6 else rnd.uniform(70, 230); on = s - s0; loose = ease(on / 30)
            way = mid + rnd.normal(0, 0.36) + on * rnd.normal(0, 0.005) + wander(30, 0.26) * loose + (wander(18, 0.6) * ease(on / 20) if k % 6 == 0 else 0); way = np.clip(way, lane - 2.7, lane + 2.7)
            hard = rnd.uniform(0.3, 1.0) ** 2.2 * 0.24 * (2.6 if k % 9 == 0 else 1.7 if k % 6 == 0 else 1) * np.clip(0.75 + wander(9, 0.4), 0, None) * np.clip(on / 1.1, 0, 1) * np.clip(1 - on / far, 0, 1)
            track = rnd.uniform(1.4, 1.62)
            for side in (-1, 1):
                if k % 11 != 5 or side > 0: streak(way + side * track / 2, hard * rnd.uniform(0.75, 1.1), 0.27 * rnd.uniform(0.8, 1.15))
        for k in range(46):                      # what rolls on down the strip in the wheels' tracks: thin and grey
            s0 = rnd.uniform(15, 150); far = rnd.uniform(90, 260); on = s - s0; way = mid + rnd.normal(0, 0.5) + wander(60, 0.3)
            a = rnd.uniform(0.02, 0.07) * ease(on / 25) * ease((far - on) / 60) * np.clip(0.8 + wander(20, 0.35), 0, None)
            for side in (-1, 1): streak(way + side * 0.76, a, 0.24)
        for k in range(44):                      # tyres warmed behind the line
            s0 = rnd.uniform(-25.0, -11.0); on = s - s0; far = rnd.uniform(5, 14) + (7 if k % 3 == 0 else 0); way = lane + rnd.normal(0, 0.34) + wander(9, 0.2) * ease(on / 5)
            hard = rnd.uniform(0.4, 1.0) ** 1.6 * 0.38 * np.clip(0.8 + wander(4, 0.3), 0, None) * np.clip(on / 0.4, 0, 1) * np.clip(1 - on / far, 0, 1) ** 0.8
            for side in (-1, 1): streak(way + side * 0.76, hard * rnd.uniform(0.75, 1.1))
    # none by the finish (Martin, 6 Dec 2026: "fade the tire marks out from 70m before the finish to 50m")
    heap *= np.clip((s - RD0 - 0.3) / 1.2, 0, 1) * np.clip((402.336 - 50 - s) / 20, 0, 1) * np.clip((RWIDE / 2 - 0.1 - np.abs(rows[:, None])) / 0.4, 0, 1)
    fine = sum(k * (lambda n: n / n.std())(gaussian_filter(rnd.normal(size=(H * UP, W)), (wide, long))) for k, wide, long in ((0.6, 1.0, 26), (0.6, 2.6, 46), (0.35, 6, 70)))
    heap *= np.exp(0.42 * fine); g = 1 - np.exp(-0.8 * heap.reshape(H, UP, W).mean(1))
    lane = lambda d, k=1.2: float(np.mean([g[int((v - k + RWIDE / 2) * H / RWIDE):int((v + k + RWIDE / 2) * H / RWIDE), int((d - RD0) * m)].mean() for v in (5.5, -5.5)]))
    print('  a lane\'s middle 2.4 m:', ', '.join(f'{d} m {lane(d):.2f}' for d in (-18, -7, -2, 3, 12, 25, 50, 100, 200, 320)), f'; the blackest {g.max():.2f}')
    im = Image.fromarray((g * 255 + 0.5).astype(np.uint8)); save(im.convert('RGB'), 'runway-rubber.webp', 80)
    if LOOK: Image.fromarray((168 * (1 - 0.7 * g)).astype(np.uint8)).save(f'{LOOK}/rubber.png')


for w in want: print(w); globals()[w]()
