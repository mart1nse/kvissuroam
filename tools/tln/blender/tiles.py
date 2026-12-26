"""Tiling pictures of what Tallinn is laid and built of, taken from real stones modelled in Blender (Martin, 22 Dec 2026:
"real color, texture, 3d depth"): limestone rubble, thin limestone slabs, dressed limestone, flagstones, setts, round cobbles, concrete slabs and panels,
brick, clay pantiles, weatherboards. Each is a square of so many metres whose edges meet, seen from straight in front under
an even sky with a little light from above, so its joints are dark and its stones round; near grey, so the model's own corner
colours give it its colour. One small JPG a kind (256 px, 10 to 30 KB), shared by the whole city (src/world/tiles.js).

  /tmp/bv/bin/python tools/tln/blender/tiles.py [kind ...]
  /tmp/bv/bin/python tools/tln/blender/tiles.py heights      how high the same stones stand, for the pavings' depth (src/world/stone3d.js)
"""
import math
import os
import random
import sys
import tempfile

import bpy
import bmesh
from mathutils import Vector, noise

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
OUT = os.path.join(ROOT, 'public', 'data', 'tiles')
PX = 256


def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, rough=0.9):
    """A plain stone: its colour the object's own, a little mottled."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = 0.15
    info = nt.nodes.new('ShaderNodeObjectInfo'); geo = nt.nodes.new('ShaderNodeNewGeometry')
    return m, nt, b, info


def stone_material():
    m, nt, b, info = mat('stone')
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'tone'; at.attribute_type = 'GEOMETRY'
    nt.links.new(at.outputs['Color'], b.inputs['Base Color'])
    return m


def lump(bm, layer, cx, cy, w, h, z0, depth, rnd, r=0.02, rough=0.012, tone=(0.5, 0.5, 0.5), div=5, skew=0.0, dome=0.0, seed=None):
    """One stone: its face w by h at (cx, cy), standing `depth` proud of z0, edges rounded by r, its face uneven."""
    n = div; vs = []
    sx = [rnd.uniform(-skew, skew) for _ in range(4)]; sy = [rnd.uniform(-skew, skew) for _ in range(4)]
    s = rnd.uniform(0, 1000) if seed is None else seed
    tilt = (rnd.uniform(-1, 1) * rough * 1.2, rnd.uniform(-1, 1) * rough * 1.2)
    for j in range(n + 1):
        for i in range(n + 1):
            # (rows close to the edge, for the round of it)
            f = lambda k: [0, 0.5 * r, 1.4 * r][k] if k < 3 else None
            def at(k, size):
                if k == 0: return 0.0
                if k == 1: return min(r * 0.45, size * 0.2)
                if k == n: return size
                if k == n - 1: return size - min(r * 0.45, size * 0.2)
                return min(r * 1.3, size * 0.35) + (size - 2 * min(r * 1.3, size * 0.35)) * (k - 2) / max(1, n - 4)
            x, y = at(i, w), at(j, h); u, v = x / w, y / h
            ox = (sx[0] * (1 - u) + sx[1] * u) * (1 - v) + (sx[2] * (1 - u) + sx[3] * u) * v
            oy = (sy[0] * (1 - u) + sy[1] * u) * (1 - v) + (sy[2] * (1 - u) + sy[3] * u) * v
            e = min(x, w - x, y, h - y)
            z = depth * (1 if e > r else math.sqrt(max(0, 1 - (1 - e / r) ** 2)) if e > 0 else 0)
            if e > 0: z += noise.noise(Vector((x * 9 + s, y * 9, s))) * rough + noise.noise(Vector((x * 28 + s, y * 28, s))) * rough * 0.5 + tilt[0] * (u - 0.5) + tilt[1] * (v - 0.5)
            if dome: z += dome * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2)
            px, py = cx - w / 2 + x + ox, cy - h / 2 + y + oy
            if dome:                                       # (a cobble: its corners drawn in to a round outline)
                a, b_ = 2 * u - 1, 2 * v - 1
                px = cx + (w / 2) * a * math.sqrt(max(0, 1 - b_ * b_ * 0.42)); py = cy + (h / 2) * b_ * math.sqrt(max(0, 1 - a * a * 0.42))
            vs.append(bm.verts.new((px, py, z0 + z)))
            mott = 1 + 0.10 * noise.noise(Vector((px * 5, py * 5, s))) + 0.08 * noise.noise(Vector((px * 24, py * 24, s)))
            vs[-1][layer] = (tone[0] * mott, tone[1] * mott, tone[2] * mott, 1)
    fs = []
    for j in range(n):
        for i in range(n):
            q = [vs[j * (n + 1) + i], vs[j * (n + 1) + i + 1], vs[(j + 1) * (n + 1) + i + 1], vs[(j + 1) * (n + 1) + i]]
            f = bm.faces.new(q); f.smooth = True; fs.append(f)
    return fs


def lay(W, H, stones, joint=(0.42, 0.42, 0.41), jrough=0.006):
    """The scene of one tile, itself and its neighbours: stones a list of lump keywords; the joint's plane under them."""
    bm = bmesh.new(); layer = bm.verts.layers.float_color.new('tone')
    for dx in (-W, 0, W):
        for dy in (-H, 0, H):
            for st in stones:
                x, y = st['cx'] + dx, st['cy'] + dy
                if x + st['w'] < -0.15 or x - st['w'] > W + 0.15 or y + st['h'] < -0.15 or y - st['h'] > H + 0.15: continue
                rnd = random.Random(st['seed']); lump(bm, layer, **{**st, 'cx': x, 'cy': y, 'seed': st['seed'] % 997, 'rnd': rnd})
    n = 40
    g = [[bm.verts.new((-0.3 + (W + 0.6) * i / n, -0.3 + (H + 0.6) * j / n, 0)) for i in range(n + 1)] for j in range(n + 1)]
    for row in g:
        for v in row: v[layer] = (*joint, 1)
    for j in range(n):
        for i in range(n): bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
    me = bpy.data.meshes.new('tile'); bm.to_mesh(me); bm.free()
    me.materials.append(stone_material())
    ob = bpy.data.objects.new('tile', me); bpy.context.scene.collection.objects.link(ob)
    return ob


HIGH = {}          # (how high each kind's stones stand, asked for instead of the picture: `heights`)


def height_of(name, W):
    """The same square, but how high every point of it stands: 0 the joint's bottom, 1 a stone's top, in 256 steps."""
    import numpy as np
    from PIL import Image
    sc = bpy.context.scene; ob = bpy.data.objects['tile']; zs = [v.co.z for v in ob.data.vertices]; top = max(zs)
    m = bpy.data.materials.new('high'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    geo, sep, mul, em, out = (nt.nodes.new(t) for t in ('ShaderNodeNewGeometry', 'ShaderNodeSeparateXYZ', 'ShaderNodeMath', 'ShaderNodeEmission', 'ShaderNodeOutputMaterial'))
    mul.operation = 'DIVIDE'; mul.inputs[1].default_value = top
    nt.links.new(geo.outputs['Position'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mul.inputs[0]); nt.links.new(mul.outputs[0], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs[0])
    ob.data.materials.clear(); ob.data.materials.append(m)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.use_denoising = False; sc.cycles.device = 'CPU'; sc.cycles.max_bounces = 0
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = W
    co = bpy.data.objects.new('c', cam); co.location = (W / 2, W / 2, 5); sc.collection.objects.link(co); sc.camera = co
    sc.view_settings.view_transform = 'Raw'; sc.render.resolution_x = sc.render.resolution_y = PX * 2
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '16'; sc.render.image_settings.color_mode = 'BW'
    tmp = os.path.join(tempfile.gettempdir(), f'high-{name}.png'); sc.render.filepath = tmp; bpy.ops.render.render(write_still=True)
    a = np.asarray(Image.open(tmp)).astype(float); a = a / (65535 if a.max() > 255 else 255)
    HIGH[name] = (a.reshape(PX, 2, PX, 2).mean((1, 3)), top)
    print(name, 'top', round(top, 4), 'm, mean', round(float(HIGH[name][0].mean()), 3), flush=True)


def heights():
    """One strip for the pavements' first four pictures and the kerb, in the order of LAYERS (src/world/tln/pavetile.js), what has no joints left flat."""
    import numpy as np
    from PIL import Image
    global shoot
    was, shoot = shoot, lambda name, W, H, **o: height_of(name, W)
    order = ('slabs', 'pavers', 'setts', 'flags')
    for k in order: clean(); KINDS[k]()
    shoot = was
    a = np.concatenate([HIGH[k][0] for k in order])
    path = os.path.join(OUT, 'heights.webp'); Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype('uint8')).convert('RGB').save(path, quality=88, method=6)
    print('heights', os.path.getsize(path) // 1024, 'KB', {k: round(HIGH[k][1], 4) for k in order})


def shoot(name, W, H, sun=1.5, sky=0.55, up=0.9, side=0.25, q=86):
    """The tile's square from straight in front: an even sky, a softer light from the picture's top."""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = False; sc.cycles.device = 'CPU'; sc.cycles.max_bounces = 3
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = max(W, H)
    co = bpy.data.objects.new('c', cam); co.location = (W / 2, H / 2, 5); sc.collection.objects.link(co); sc.camera = co
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = sky; sc.world = w
    li = bpy.data.lights.new('s', 'SUN'); li.energy = sun; li.angle = 0.6
    lo = bpy.data.objects.new('s', li); lo.rotation_euler = (-math.atan2(up, 1.0), -math.atan2(side, 1.0), 0); sc.collection.objects.link(lo)
    sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x = PX * 2; sc.render.resolution_y = round(PX * 2 * H / W); sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'; tmp = os.path.join(tempfile.gettempdir(), f'tile-{name}.png'); sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    from PIL import Image
    im = Image.open(tmp).convert('RGB').resize((PX, round(PX * H / W)), Image.LANCZOS)
    # (its mean brought to a light grey: the model's corner colours carry the stone's own)
    import numpy as np
    a = np.asarray(im).astype(float) / 255; l = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    m = l.mean(); l = np.clip(l * 0.52 / m, 0, 1)
    s = np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)
    os.makedirs(OUT, exist_ok=True); path = os.path.join(OUT, f'{name}.jpg')
    Image.fromarray((s * 255 + 0.5).astype('uint8')).save(path, quality=q, subsampling=0)
    print(name, os.path.getsize(path) // 1024, 'KB, mean', round(float(l.mean()), 3), flush=True)


def tone(rnd, base, spread, warm=0.02):
    k = base * (1 + rnd.uniform(-spread, spread)); w = rnd.uniform(-warm, warm)
    return (k * (1 + w), k, k * (1 - w))


def courses(W, H, heights, lengths, rnd, joint, **o):
    """Rows of stones that meet round the tile's edges: heights and lengths (least, most)."""
    hs = []
    while sum(hs) < H: hs.append(rnd.uniform(*heights))
    k = H / sum(hs); hs = [h * k for h in hs]
    y, out = 0.0, []
    for h in hs:
        ls = []
        while sum(ls) < W: ls.append(rnd.uniform(*lengths))
        k = W / sum(ls); x = rnd.uniform(0, W)
        for l in ls:
            l *= k; j = joint * rnd.uniform(0.6, 1.4)
            out.append(dict(cx=(x + l / 2) % W, cy=y + h / 2, w=l - j, h=h - j, seed=rnd.randrange(1 << 30), z0=-0.01, **{a: (b(rnd) if callable(b) else b) for a, b in o.items()}))
            x += l
        y += h
    return out


def rubble():
    r = random.Random(3); W = 2.4
    lay(W, W, courses(W, W, (0.07, 0.24), (0.18, 0.62), r, 0.022, depth=lambda q: q.uniform(0.03, 0.055), r=0.022, rough=0.016, skew=0.012, div=7, tone=lambda q: tone(q, 0.56, 0.24, 0.05)), joint=(0.24, 0.23, 0.215))
    shoot('rubble', W, W)


def drystone():
    """Thin limestone slabs laid on one another as they split (Tallinn's garden and park walls): long courses of 6 to 14 cm."""
    r = random.Random(7); W = 2.4
    lay(W, W, courses(W, W, (0.06, 0.135), (0.3, 1.1), r, 0.012, depth=lambda q: q.uniform(0.02, 0.075), r=0.02, rough=0.02, skew=0.014, div=8, tone=lambda q: tone(q, 0.55, 0.22, 0.05)), joint=(0.13, 0.125, 0.115))
    shoot('drystone', W, W, up=1.1)


def ashlar():
    r = random.Random(5); W = 2.4
    lay(W, W, courses(W, W, (0.28, 0.36), (0.45, 0.95), r, 0.012, depth=0.025, r=0.01, rough=0.004, skew=0.001, div=8, tone=lambda q: tone(q, 0.58, 0.1, 0.03)), joint=(0.3, 0.29, 0.275))
    shoot('ashlar', W, W)


def flags():
    r = random.Random(8); W = 3.0
    lay(W, W, courses(W, W, (0.35, 0.6), (0.4, 0.95), r, 0.018, depth=0.022, r=0.014, rough=0.006, skew=0.012, div=7, tone=lambda q: tone(q, 0.56, 0.16, 0.04)), joint=(0.2, 0.2, 0.185))
    shoot('flags', W, W, up=0.15)


def setts():
    """Granite cubes of 9 to 11 cm in rows."""
    r = random.Random(12); W = 1.6; n = 15; out = []
    for j in range(n):
        ls = [r.uniform(0.09, 0.125) for _ in range(14)]; k = W / sum(ls); x = r.uniform(0, W)
        for l in ls:
            l *= k; out.append(dict(cx=(x + l / 2) % W, cy=(j + 0.5) * W / n, w=l - 0.012, h=W / n - 0.012, seed=r.randrange(1 << 30), z0=-0.005, depth=r.uniform(0.018, 0.028), r=0.018, rough=0.006, skew=0.005, div=6, tone=tone(r, 0.52, 0.28, 0.05))); x += l
    lay(W, W, out, joint=(0.17, 0.165, 0.15)); shoot('setts', W, W, up=0.15)


def cobbles():
    """Round field stones of 10 to 20 cm, set close (the Old Town's streets)."""
    r = random.Random(21); W = 2.4; pts = []
    for _ in range(9000):
        rad = r.uniform(0.065, 0.12) * (1 if len(pts) < 150 else 0.62); x, y = r.uniform(0, W), r.uniform(0, W)
        ok = True
        for (a, b, c) in pts:
            dx = min(abs(a - x), W - abs(a - x)); dy = min(abs(b - y), W - abs(b - y))
            if math.hypot(dx, dy) < (c + rad) * 0.86: ok = False; break
        if ok: pts.append((x, y, rad))
    out = [dict(cx=x, cy=y, w=2 * c * r.uniform(1.0, 1.16), h=2 * c * r.uniform(0.94, 1.08), seed=r.randrange(1 << 30), z0=-0.01, depth=0.02, r=c * 0.6, rough=0.006, dome=0.028, div=8, tone=tone(r, 0.5, 0.34, 0.09)) for x, y, c in pts]
    lay(W, W, out, joint=(0.17, 0.165, 0.145)); shoot('cobbles', W, W, up=0.15)


def slabs():
    """Concrete paving slabs, 30 by 30 cm, a few newer and a few sunk."""
    r = random.Random(31); W = 2.4; n = 8
    out = [dict(cx=(i + 0.5) * W / n, cy=(j + 0.5) * W / n, w=W / n - 0.008, h=W / n - 0.008, seed=r.randrange(1 << 30), z0=-0.01, depth=0.02 + r.uniform(-0.003, 0.003), r=0.007, rough=0.0025, skew=0.001, div=7, tone=tone(r, 0.57, 0.09, 0.015)) for i in range(n) for j in range(n)]
    lay(W, W, out, joint=(0.18, 0.18, 0.165)); shoot('slabs', W, W, up=0.12)


def pavers():
    """Concrete blocks of 10 by 20 cm in a running bond (unikivi walks)."""
    r = random.Random(33); W = 1.6; n = 16; out = []
    for j in range(n):
        for i in range(8):
            x = (i + (0.5 if j % 2 else 0)) * 0.2 + 0.1
            out.append(dict(cx=x % W, cy=(j + 0.5) * 0.1, w=0.2 - 0.007, h=0.1 - 0.007, seed=r.randrange(1 << 30), z0=-0.01, depth=0.02 + r.uniform(-0.002, 0.002), r=0.008, rough=0.002, skew=0.0008, div=6, tone=tone(r, 0.56, 0.12, 0.02)))
    lay(W, W, out, joint=(0.18, 0.18, 0.165)); shoot('pavers', W, W, up=0.12)


def brick():
    r = random.Random(41); W = 1.56; rows = 20; H = W; out = []
    for j in range(rows):
        for i in range(6):
            x = (i + (0.5 if j % 2 else 0)) * 0.26 + 0.13
            out.append(dict(cx=x % W, cy=(j + 0.5) * H / rows, w=0.25, h=H / rows - 0.011, seed=r.randrange(1 << 30), z0=-0.004, depth=0.012 + r.uniform(-0.002, 0.002), r=0.005, rough=0.003, skew=0.001, div=6, tone=tone(r, 0.54, 0.2, 0.06)))
    lay(W, H, out, joint=(0.6, 0.6, 0.58)); shoot('brick', W, H)


def pantiles():
    """Clay pantiles (S-kivi): rows of 32 cm that lap over the row under, waves of 20 cm."""
    r = random.Random(51); W = 1.6; rows, cols = 5, 8
    bm = bmesh.new(); layer = bm.verts.layers.float_color.new('tone'); cw, rh = W / cols, W / rows
    tones = {(i, j): tone(r, 0.52, 0.2, 0.06) for i in range(cols) for j in range(rows)}
    n, m = 12, 5
    for j in range(-1, rows + 2):
        for i in range(-2, cols + 2):
            t = tones[(i % cols, j % rows)]; q = random.Random((i % cols) * 31 + (j % rows)); lift = q.uniform(-0.002, 0.004); s = q.uniform(0, 99)
            g = []
            for b in range(m + 2):
                row = []
                for a in range(n + 1):
                    u = a / n; v = min(1, max(0, (b - 1) / m))
                    x = (i + u * 1.04) * cw
                    z = 0.034 * math.sin(u * 2 * math.pi + 0.6) + 0.03 * (1 - v) + lift - (0.02 if b == 0 else 0)
                    y = j * rh + v * (rh + 0.05)
                    vert = bm.verts.new((x, y, z)); k = 1 + 0.14 * noise.noise(Vector((x * 6, y * 6, s))) + 0.08 * noise.noise(Vector((x * 30, y * 30, s)))
                    vert[layer] = (t[0] * k, t[1] * k, t[2] * k, 1); row.append(vert)
                g.append(row)
            for b in range(m + 1):
                for a in range(n): f = bm.faces.new((g[b][a], g[b][a + 1], g[b + 1][a + 1], g[b + 1][a])); f.smooth = b > 0
    me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); me.materials.append(stone_material())
    ob = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(ob)
    shoot('pantiles', W, W, up=0.6, side=0.8)


def boards():
    """Horizontal weatherboards of 14 cm (a wooden house's front), nailed, their joints staggered."""
    r = random.Random(61); W = 2.24; n = 16; out = []
    bm = bmesh.new(); layer = bm.verts.layers.float_color.new('tone'); h = W / n
    for j in range(-1, n + 1):
        q = random.Random(j % n); t = tone(q, 0.58, 0.06, 0.015); s = q.uniform(0, 99); m = 60
        prof = [(0, -0.012), (0.0, 0.016), (0.006, 0.02), (h * 0.5, 0.012), (h + 0.004, 0.003)]
        rows = []
        for (y, z) in prof:
            row = []
            for a in range(m + 1):
                x = -0.3 + (W + 0.6) * a / m; xx = x % W
                v = bm.verts.new((x, j * h + y, z + 0.0015 * math.sin(xx / W * 2 * math.pi * 2 + s))); k = 1 + 0.08 * noise.noise(Vector((math.cos(xx / W * 2 * math.pi) * 2 + s, math.sin(xx / W * 2 * math.pi) * 2, y * 40)))
                v[layer] = (t[0] * k, t[1] * k, t[2] * k, 1); row.append(v)
            rows.append(row)
        for b in range(len(prof) - 1):
            for a in range(m): f = bm.faces.new((rows[b][a], rows[b][a + 1], rows[b + 1][a + 1], rows[b + 1][a])); f.smooth = b > 1
    me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); me.materials.append(stone_material())
    ob = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(ob)
    shoot('boards', W, W, sun=1.8)


def kerb():
    """Granite kerbstones, a metre long, split-faced and worn (rows of half a metre: a stone's top and face take one row's middle)."""
    r = random.Random(52); W = 2.0; out = []
    for j in range(4):
        x = r.uniform(0, 1)
        for i in range(2):
            out.append(dict(cx=(x + i + 0.5) % W, cy=(j + 0.5) * 0.5, w=1 - 0.012, h=0.499, seed=r.randrange(1 << 30), z0=-0.01, depth=0.03 + r.uniform(-0.003, 0.003), r=0.012, rough=0.006, skew=0.0, div=22, tone=tone(r, 0.55, 0.14, 0.015)))
    lay(W, W, out, joint=(0.16, 0.155, 0.14)); shoot('kerb', W, W, up=0.2)


def speckle(name, W, grains, base, spread, broad, seed):
    """Tarmac and gravel: small stones pressed together, each its own shade, lit from the top (too many to model one by one)."""
    import numpy as np
    from PIL import Image
    g = np.random.default_rng(seed); n = PX * 2; A = np.full((n, n), base * 0.55); Z = np.zeros((n, n))
    yy, xx = np.mgrid[0:n, 0:n]
    for (count, lo, hi) in grains:
        for _ in range(count):
            c, d, rad, t, z = *g.uniform(0, n, 2), g.uniform(lo, hi) / W * n, base * (1 + spread * g.normal()), g.uniform(0, 1)
            k = int(rad) + 2; ix = (np.arange(int(c) - k, int(c) + k + 1)); iy = (np.arange(int(d) - k, int(d) + k + 1))
            dx = (ix - c)[None, :] / rad; dy = (iy - d)[:, None] / (rad * g.uniform(0.7, 1.0)); q = dx * dx + dy * dy
            m = q < 1; J, I = np.ix_(iy % n, ix % n); sh = t * (1.0 - 0.28 * dy - 0.35 * q)
            A[J, I] = np.where(m, sh, A[J, I])
    f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None, :] ** 2
    lowf = np.real(np.fft.ifft2(np.fft.fft2(g.normal(size=(n, n))) * np.exp(-f * (n / 5) ** 2))); lowf /= lowf.std()
    A = np.clip(A * (1 + broad * lowf), 0.01, 1)
    A = A.reshape(PX, 2, PX, 2).mean((1, 3)); A = np.clip(A * 0.52 / A.mean(), 0, 1)
    s = np.where(A <= 0.0031308, A * 12.92, 1.055 * A ** (1 / 2.4) - 0.055)
    path = os.path.join(OUT, f'{name}.jpg'); Image.fromarray((s * 255 + 0.5).astype('uint8')).convert('RGB').save(path, quality=84, subsampling=0)
    print(name, os.path.getsize(path) // 1024, 'KB', flush=True)


def tarmac():
    """A footway's fine tarmac."""
    speckle('tarmac', 1.6, [(26000, 0.003, 0.008)], 0.5, 0.2, 0.05, 5)


def grit():
    """A gravel path: crushed stone, a few bigger ones on top."""
    speckle('grit', 1.6, [(16000, 0.004, 0.011), (900, 0.01, 0.02)], 0.5, 0.24, 0.08, 6)


def straw():
    """The side of a straw bale: straws of 3 to 5 mm lying mostly along it, the nearer ones paler, dark where one sees in between."""
    import numpy as np
    from PIL import Image, ImageDraw
    g = np.random.default_rng(12); n = PX * 2; im = Image.new('L', (n, n), 40); d = ImageDraw.Draw(im); px = n / 0.56
    for i in range(5200):
        t = i / 5200; l = g.uniform(0.03, 0.15) * px / 2; a = g.normal(0, 0.2) if g.random() > 0.12 else g.uniform(-1.4, 1.4); x, y = g.uniform(0, n, 2)
        c = int(np.clip((44 + 118 * t) * g.normal(1, 0.16), 14, 235)); w = int(round(g.uniform(0.0026, 0.0048) * px)); du, dv = np.cos(a) * l, np.sin(a) * l
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                if not (-l < x + ox < n + l and -l < y + oy < n + l): continue
                e = (x + ox - du, y + oy - dv, x + ox + du, y + oy + dv); d.line([q + 1.6 * (j % 2) for j, q in enumerate(e)], fill=max(10, c - 62), width=w); d.line(e, fill=c, width=max(1, w - 1))
    A = (np.asarray(im, 'f4') / 255).reshape(PX, 2, PX, 2).mean((1, 3)); A = np.clip(A * 0.52 / A.mean(), 0, 1); s = np.where(A <= 0.0031308, A * 12.92, 1.055 * A ** (1 / 2.4) - 0.055)
    path = os.path.join(OUT, 'straw.jpg'); Image.fromarray((s * 255 + 0.5).astype('uint8')).convert('RGB').save(path, quality=80, subsampling=0); print('straw', os.path.getsize(path) // 1024, 'KB')


def punched():
    """Sheet steel punched with holes set to and fro (the wall under Itäväylä at Kalasatama): 2.56 m across and 5.12 m high, so its uv count a metre
    of height as half of one. Its top quarter has the wide holes, 8 cm; under that they grow smaller and fewer down to the foot. A hole is a
    darker sheet behind, its upper rim in shade."""
    import numpy as np
    from PIL import Image
    W, H, K = PX, PX * 2, 4; v, u = np.mgrid[0:H * K, 0:W * K] / K + 0.5 / K; A = np.full((H * K, W * K), 0.62); g = np.random.default_rng(4); y = 0.0; j = 0
    while y < H:
        t = 0.0 if y < 128 else (y - 128) / 384; n = 20 if t < 0.55 else 10; step = 11.1 if t < 0.55 else 16.0; r = 4.1 if y < 122 else 3.4 - 2.0 * t; p = W / n; cy = y + step / 2
        i = round(cy * K); a, b = max(0, i - 6 * K), min(H * K, i + 6 * K); q = (u[a:b] - (0.5 * (j % 2)) * p) % p - p / 2; d = np.hypot(q, v[a:b] - cy) / r; A[a:b] = np.where(d < 1, 0.17 + 0.16 * np.clip((v[a:b] - cy) / r * 0.5 + 0.5, 0, 1), A[a:b]); y += step; j += 1
    A = A.reshape(H, K, W, K).mean((1, 3)); A = np.clip(A * 0.52 / A.mean(), 0, 1); s = np.where(A <= 0.0031308, A * 12.92, 1.055 * A ** (1 / 2.4) - 0.055)
    path = os.path.join(OUT, 'punched.jpg'); Image.fromarray((s * 255 + 0.5).astype('uint8')).convert('RGB').save(path, quality=80, subsampling=0); print('punched', os.path.getsize(path) // 1024, 'KB', flush=True)


def panels():
    """The square's great concrete panels (Vabaduse väljak): four by two of them to a picture, 1.25 by 3 m each (so a picture is 5
    by 6 m; the recipe stretches its u), dark joints, each pale in its middle where it dries first and darker along its edges."""
    import numpy as np
    from PIL import Image
    g = np.random.default_rng(9); n = PX * 2; f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None, :] ** 2
    def cloud(s): a = np.real(np.fft.ifft2(np.fft.fft2(g.normal(size=(n, n))) * np.exp(-f * s * s))); return a / a.std()
    big, mid, fine = cloud(60), cloud(16), cloud(1.2); v, u = np.mgrid[0:n, 0:n] + 0.5; A = np.zeros((n, n)); W, H = n / 4, n / 2
    for j in range(2):
        for i in range(4):
            du = np.minimum(u - i * W, (i + 1) * W - u) / W * 1.25; dv = np.minimum(v - j * H, (j + 1) * H - v) / H * 3.0; m = (du > 0) & (dv > 0); d = np.minimum(du, dv)      # (metres to the panel's edge)
            t = 0.5 * (1 + 0.06 * g.normal()); dry = np.clip((d - 0.16 - 0.07 * mid) / 0.16, 0, 1)
            A = np.where(m, t * (0.9 + 0.13 * dry * (0.75 + 0.25 * np.tanh(big))) * (1 + 0.022 * mid + 0.05 * fine) * np.clip(0.42 + d / 0.022 * 0.58, 0.42, 1), A)
    A = np.clip(A * 0.52 / A.mean(), 0, 1); s = np.where(A <= 0.0031308, A * 12.92, 1.055 * A ** (1 / 2.4) - 0.055)
    path = os.path.join(OUT, 'panels.jpg'); Image.fromarray((s * 255 + 0.5).astype('uint8')).convert('RGB').save(path, quality=80, subsampling=0); print('panels', os.path.getsize(path) // 1024, 'KB', flush=True)


def panes():
    """A glass tower's wall: eight bays by eight floors (a picture is 8 cells each way: `panes` in parts.py), seen from the
    street, a little from below. Rooms behind the glass with their ceilings, lamps, back walls and blinds, modelled and lit;
    over them the glass's own tint and what it gives back of an evening sky, a pane at a time a shade off; between them
    the floors' panels and the bars. In its own colours, not grey: a tower's corner colours only tint it."""
    import numpy as np
    from PIL import Image
    clean(); r = random.Random(29); N, bw, fh = 8, 1.5, 3.4; W, H = N * bw, N * fh; PX2 = 512
    sc = bpy.context.scene
    def flat(name, col, e=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 0.9; b.inputs['Specular IOR Level'].default_value = 0.1
        if e: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = e
        return m
    M = {k: flat(k, *v) for k, v in dict(ceil=((.62, .62, .6),), wall=((.42, .42, .43),), wall2=((.32, .26, .2),), floor=((.16, .15, .15),), blind=((.42, .43, .43),), dark=((.05, .06, .07),),
                                         lamp=((1, .82, .55), 1.0), cool=((.95, .97, 1), 0.85), lampceil=((1, .7, .4), .62), coolceil=((.8, .84, .8), .5), lampwall=((1, .62, .34), .4), coolwall=((.62, .66, .62), .36), desk=((.3, .24, .18),), panel=((.085, .11, .15),), bar=((.27, .31, .36),), slab=((.12, .13, .15),)).items()}
    def quads(name, Q):
        """Q: [(material, four corners (x, y, z))...]: z back from the glass is under 0; what lies deeper stands lower, as from the street."""
        me = bpy.data.meshes.new(name); V, F, I = [], [], []; keys = list(dict.fromkeys(k for k, _ in Q))
        for k, c in Q: F.append(tuple(range(len(V), len(V) + 4))); V += [(x, y + (z * 0.42 if z < 0 else 0), z) for x, y, z in c]; I.append(keys.index(k))
        me.from_pydata(V, [], F)
        for k in keys: me.materials.append(M[k])
        for p, i in zip(me.polygons, I): p.material_index = i
        ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); return ob
    def block(k, x0, x1, y0, y1, z0, z1):
        return [(k, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]), (k, [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]), (k, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]),
                (k, [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)]), (k, [(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)])]
    rooms, cells = [], {}
    for j in range(N):
        i = r.randrange(3); end = i + N
        while i < end:
            n = min(end - i, r.choice((1, 2, 2, 3, 4))); lit = r.choice(('lamp', 'lamp', 'cool')) if r.random() < 0.2 else ''; rooms.append((i, n, j, r.randrange(1 << 30), lit))
            for q in range(i, i + n): cells[(q % N, j)] = lit
            i += n
    IN, FR = [], []
    for i, n, j, seed, lit in rooms:
        for dx in (-N, 0):
            for dy in (-N, 0, N):
                q = random.Random(seed); x0, x1 = (i + dx) * bw, (i + dx + n) * bw; y0, y1, d = (j + dy) * fh, (j + dy) * fh + 2.9, -q.uniform(3.5, 6)
                IN += [(lit + 'ceil', [(x0, y1, 0), (x1, y1, 0), (x1, y1, d), (x0, y1, d)]), ('floor', [(x0, y0, 0), (x1, y0, 0), (x1, y0, d), (x0, y0, d)]),
                       (lit + 'wall' if lit else q.choice(('wall', 'wall', 'wall2')), [(x0, y0, d), (x1, y0, d), (x1, y1, d), (x0, y1, d)]), ('wall', [(x0, y0, 0), (x0, y1, 0), (x0, y1, d), (x0, y0, d)]), ('wall', [(x1, y0, 0), (x1, y1, 0), (x1, y1, d), (x1, y0, d)])]
                for k in range(n):                                    # lamps in the ceiling, on in a few rooms
                    for z in ((-0.9, -2.3, -3.2) if q.random() < 0.5 else (-1.5, -2.9)):
                        w0 = -0.02 if n > 1 else 0.2                                       # (rows that run on through a room, thin: a short one a pane read as a sign on it)
                        if lit: IN += [(lit, [(x0 + (k + w0) * bw, y1 - 0.03, z), (x0 + (k + 1 - w0) * bw, y1 - 0.03, z), (x0 + (k + 1 - w0) * bw, y1 - 0.03, z - 0.11), (x0 + (k + w0) * bw, y1 - 0.03, z - 0.11)])]
                    if q.random() < 0.3: h = q.choice((0.7, 1.1, 1.6, 2.1)); IN += [('blind', [(x0 + (k + 0.04) * bw, y1 - h, -0.12), (x0 + (k + 0.96) * bw, y1 - h, -0.12), (x0 + (k + 0.96) * bw, y1, -0.12), (x0 + (k + 0.04) * bw, y1, -0.12)])]
                    if q.random() < 0.5: IN += block('desk', x0 + (k + 0.1) * bw, x0 + (k + 0.9) * bw, y0 + 0.85, y0 + 0.95, -1.4, -0.7) + block('dark', x0 + (k + (o := q.uniform(0.12, 0.6))) * bw, x0 + (k + o + 0.26) * bw, y0 + 1.0, y0 + 1.3, -1.0, -0.95)
    for j in range(-1, N + 2): FR += block('panel', -bw, W + bw, j * fh - 0.5, j * fh + 0.42, -0.3, 0.0) + block('bar', -bw, W + bw, j * fh - 0.53, j * fh - 0.46, 0, 0.07) + block('bar', -bw, W + bw, j * fh + 0.40, j * fh + 0.47, 0, 0.07)
    for i in range(-1, N + 2): FR += block('bar', i * bw - 0.035, i * bw + 0.035, -fh, H + fh, 0, 0.12)
    a, b = quads('rooms', IN), quads('bars', FR)
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = W; cam.sensor_fit = 'HORIZONTAL'
    co = bpy.data.objects.new('c', cam); co.location = (W / 2, H / 2, 9); sc.collection.objects.link(co); sc.camera = co
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.86, 0.93, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9; sc.world = w
    li = bpy.data.lights.new('s', 'SUN'); li.energy = 1.2; li.angle = 0.5; lo = bpy.data.objects.new('s', li); lo.rotation_euler = (-0.8, 0.5, 0); sc.collection.objects.link(lo)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = False; sc.cycles.device = 'CPU'; sc.cycles.max_bounces = 3; sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x = PX2; sc.render.resolution_y = PX2; sc.render.pixel_aspect_x = 1; sc.render.pixel_aspect_y = H / W; sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    def go(hide, name):
        for o in (a, b): o.hide_render = o is hide
        p = os.path.join(tempfile.gettempdir(), f'tile-{name}.png'); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
        A = np.asarray(Image.open(p).convert('RGBA')).astype('f4') / 255; C = A[..., :3]; return np.where(C <= 0.04045, C / 12.92, ((C + 0.055) / 1.055) ** 2.4), A[..., 3:]
    room, _ = go(b, 'rooms'); bars, cover = go(a, 'bars')
    # the glass: what comes through it, blue-grey, and what it gives back of the sky, each pane a shade and a slant of its own
    back = np.zeros((PX2, PX2, 3), 'f4'); c = PX2 // N; yy, xx = np.mgrid[0:c, 0:c] / c
    for j in range(N):
        for i in range(N):
            k, t, u = r.uniform(0.55, 1.15) + (0.55 if r.random() < 0.08 else 0), r.uniform(-0.3, 0.45), r.uniform(-0.2, 0.2); g = k * (1 + t * (0.5 - yy) + u * (xx - 0.5) + 0.05 * np.sin(6 * (yy + xx * r.uniform(-1, 1)) + r.uniform(0, 6)))
            back[(N - 1 - j) * c:(N - j) * c, i * c:(i + 1) * c] = g[..., None] * np.array([0.075, 0.115, 0.175], 'f4')
    out = (room * np.array([0.46, 0.50, 0.54], 'f4') * 1.05 + back) * (1 - cover) + bars * cover
    s = np.clip(np.where(out <= 0.0031308, out * 12.92, 1.055 * np.clip(out, 1e-6, None) ** (1 / 2.4) - 0.055), 0, 1)
    path = os.path.join(OUT, 'panes.jpg'); Image.fromarray((s * 255 + 0.5).astype('uint8')).save(path, quality=84, subsampling=0); print('panes', os.path.getsize(path) // 1024, 'KB', s.reshape(-1, 3).mean(0) * 255)


KINDS = dict(panes=panes, straw=straw, punched=punched, panels=panels, kerb=kerb, tarmac=tarmac, grit=grit, rubble=rubble, drystone=drystone, ashlar=ashlar, flags=flags, setts=setts, cobbles=cobbles, slabs=slabs, pavers=pavers, brick=brick, pantiles=pantiles, boards=boards)
if __name__ == '__main__':
    if sys.argv[1:] == ['heights']: heights(); sys.exit()
    for k in (sys.argv[1:] or KINDS): clean(); KINDS[k]()
