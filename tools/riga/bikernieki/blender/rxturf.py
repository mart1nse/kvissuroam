"""The one picture of the rallycross track's tyre banks (Martin, 29 Dec 2026: "a bit omre realism if at all possible. give blender a run for its money. the
tires, the grass ontop of it, make it look real and the transition over to the field"): everything in it is modelled blade by blade and block by
block, rendered by Cycles under an even sky, so what is dark in it is what lies deep.

    /path/to/python-with-bpy tools/riga/bikernieki/blender/rxturf.py [rows]     (some 3 minutes)    then python3 tools/bake/leaf-small.py
        -> public/data/riga/bake/rxturf.webp (1024 x 2048 with its smaller copies under it: src/world/leafpic.js), rxturf-n.webp (which way it leans, half as fine)

ROWS is where each thing lies (dots from the top); rxbank.py and rxturf.py both read it. A row that is said to be so many metres wide comes round on itself:
    sward   2.5 x 1.25 m   the turf from above: short blades, moss, clover, needles off the pines, bare earth between
    edge    2.5 x 0.60 m   its ragged end, whole at the top and single tufts at the foot
    tread   1.047 x 0.335  a lorry tyre's tread, a third of the way round, worn, dust and grit in its grooves
    side    1.047 x 0.15   its side wall, from the shoulder (top) in
    fringe  2.5 x 0.42     grass seen from the side, one long row
    clumps  8, SIZE m      three tufts, one in seed, one that hangs over, dandelion and plantain, clover and yarrow, dry straw
"""
import math, os, sys, tempfile
import numpy as np

W, H = 1024, 2048
ROWS = {'sward': (0, 512), 'edge': (528, 768), 'tread': (784, 1104), 'side': (1120, 1248), 'fringe': (1264, 1440), 'clump0': (1520, 1776), 'clump1': (1784, 2040)}
CELL = 256
SIZE = [0.46, 0.44, 0.5, 0.6, 0.6, 0.5, 0.52, 0.48]                          # (how many metres each clump's cell is across)
def uv(row, s, t):
    """s: along it, whole turns; t: 0 at the row's top, 1 at its foot (a dot inside its rim)."""
    a, b = ROWS[row]; return (s, 1 - (a + 1 + (b - a - 2) * t) / H)
def cell(i, s, t):
    a, b = ROWS[f'clump{i // 4}']; return (((i % 4) + 0.01 + 0.98 * s) * CELL / W, 1 - (a + 1 + (b - a - 2) * t) / H)


def make():
    import bpy
    from PIL import Image, ImageDraw, ImageFont
    HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..', '..', '..'); OUT = os.path.join(ROOT, 'public/data/riga/bake'); KEEP = os.path.join(tempfile.gettempdir(), 'rxturf'); os.makedirs(KEEP, exist_ok=True)
    R = np.random.default_rng(29)
    lin = lambda c: np.where(np.asarray(c) <= 0.04045, np.asarray(c) / 12.92, ((np.asarray(c) + 0.055) / 1.055) ** 2.4)
    hx = lambda h: lin([((h >> s) & 255) / 255 for s in (16, 8, 0)])
    mix = lambda a, b, t: a + (b - a) * np.asarray(t)[..., None]

    # ------------------------------------------------ meshes out of lists
    class Heap:
        def __init__(self): self.v, self.f, self.c, self.n = [], [], [], 0
        def add(self, v, f, c): self.v.append(v.reshape(-1, 3)); self.f.append(f.reshape(-1, 4) + self.n); self.c.append(np.broadcast_to(c, v.shape).reshape(-1, 3)); self.n += v.size // 3
        def build(self, name):
            v, f, c = (np.concatenate(x) for x in (self.v, self.f, self.c)); me = bpy.data.meshes.new(name)
            me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel())
            me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 4, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(f), 4, np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
            a = me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.clip(c, 0, 1), np.ones(len(c))].astype(np.float32).ravel()); me.update(); me.validate()
            ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(bpy.data.materials['leaf']); return ob

    def blades(h, at, l, w, a, lean, col0, col1, K=6, curl=0.9, shape=None, fold=0.35, twist=0.0):
        """Many blades: at (n, 3) their feet, l long, w wide (half), a the way each goes over, lean from upright, more by `curl` at its tip (rad)."""
        n = len(at); l, w, a, lean, curl, twist = (np.broadcast_to(np.asarray(x, float), (n,)) for x in (l, w, a, lean, curl, twist)); t = np.linspace(0, 1, K + 1)
        wide = shape(t) if shape else np.minimum(1, 0.55 + 1.4 * t) * np.clip((1 - t) * 2.2, 0.02, 1); ang = lean[:, None] + curl[:, None] * t ** 1.5; st = l[:, None] / K
        r = np.concatenate([np.zeros((n, 1)), np.cumsum(np.sin(ang[:, :-1]) * st, 1)], 1); z = np.concatenate([np.zeros((n, 1)), np.cumsum(np.cos(ang[:, :-1]) * st, 1)], 1); aa = a[:, None] + twist[:, None] * t
        mid = np.stack([at[:, None, 0] + r * np.cos(aa), at[:, None, 1] + r * np.sin(aa), at[:, None, 2] + z], -1); s = np.stack([-np.sin(aa + twist[:, None] * t), np.cos(aa + twist[:, None] * t), 0 * aa], -1); up = np.stack([-np.cos(ang) * np.cos(aa), -np.cos(ang) * np.sin(aa), np.sin(ang)], -1)
        ww = (w[:, None] * wide)[..., None]; v = np.stack([mid - s * ww + up * ww * fold, mid, mid + s * ww + up * ww * fold], 2)
        i = np.arange(n * (K + 1) * 3).reshape(n, K + 1, 3); f = np.concatenate([np.stack([i[:, :-1, q], i[:, :-1, q + 1], i[:, 1:, q + 1], i[:, 1:, q]], -1).reshape(-1, 4) for q in (0, 1)])
        c = mix(np.asarray(col0)[:, None, :] if np.ndim(col0) == 2 else np.broadcast_to(col0, (n, 1, 3)), np.asarray(col1)[:, None, :] if np.ndim(col1) == 2 else np.broadcast_to(col1, (n, 1, 3)), np.broadcast_to(t ** 0.8, (n, K + 1)))
        c = np.stack([c * 1.0, c * 0.86, c * 1.0], 2); h.add(v, f, c); return mid

    # ------------------------------------------------ colours, as they are under an even sky
    GREEN, FRESH, OLIVE, STRAWY, BROWN, ROOT, NEEDLE, MOSS = hx(0x5f7a38), hx(0x7f9a48), hx(0x6f7440), hx(0xb7a36c), hx(0x7a6244), hx(0x8d8a5a), hx(0x8a5f3e), hx(0x7c8a3a)
    def greens(n, dry=0.18):
        a = mix(np.broadcast_to(GREEN, (n, 3)), FRESH, R.random(n)); a = mix(a, OLIVE, R.random(n) * 0.7); d = R.random(n) < dry; a[d] = mix(a[d], STRAWY, 0.5 + 0.5 * R.random(d.sum())); return a * (0.8 + 0.4 * R.random((n, 1)))
    def tuft(h, x, y, z, n, tall, wide=0.045, spread=0.5, dry=0.18, w=0.0022, curl=1.2, way=None, K=7):
        """One tussock: its blades out of one foot, the outer ones lying over."""
        q = np.sqrt(R.random(n)); a = R.random(n) * 6.283; at = np.c_[x + wide * q * np.cos(a), y + wide * q * np.sin(a), np.full(n, z) - 0.01]; l = tall * (0.45 + 0.55 * R.random(n)) * (1.08 - 0.3 * q)
        a = a + R.normal(0, 0.5, n); 
        if way is not None: a = way + R.normal(0, 0.75, n)
        g = greens(n, dry); tip = mix(g * 1.15, STRAWY, 0.65 * R.random(n) ** 2); return blades(h, at, l, w * (0.7 + 0.6 * R.random(n)), a, 0.05 + spread * q * (0.4 + 0.8 * R.random(n)), mix(g * 0.85, ROOT, 0.55 * R.random(n)), tip, K, curl * (0.25 + R.random(n)), twist=R.normal(0, 0.5, n))
    LEAF = lambda t: np.sin(np.pi * np.clip(t * 0.94 + 0.05, 0, 1)) ** 0.7
    TOOTH = lambda t: np.sin(np.pi * np.clip(t ** 1.4 * 0.95 + 0.03, 0, 1)) ** 0.8 * (0.62 + 0.38 * np.abs(np.sin(t * 15)))
    def rosette(h, x, y, z, n, l, w, col, shape=LEAF, lean=1.05, K=12):
        a = 6.283 * np.arange(n) / n + R.normal(0, 0.2, n); blades(h, np.c_[x + 0.006 * np.cos(a), y + 0.006 * np.sin(a), np.full(n, z)], l * (0.7 + 0.5 * R.random(n)), w, a, lean * (0.75 + 0.4 * R.random(n)), hx(0x8a8a58), col * (0.85 + 0.3 * R.random((n, 1))), K, 0.35, shape, 0.25)
    def clover(h, x, y, z, n, r, tall):
        q = r * np.sqrt(R.random(n)); a = R.random(n) * 6.283; X, Y, Z = x + q * np.cos(a), y + q * np.sin(a), z + tall * (0.5 + 0.5 * R.random(n)); blades(h, np.c_[X, Y, np.full(n, z)], Z - z, 0.0008, 0, 0, GREEN, GREEN, 2, 0)
        for k in range(3): blades(h, np.c_[X, Y, Z], 0.013 * (0.8 + 0.4 * R.random(n)), 0.0065, a + 2.094 * k, 1.25, hx(0x6f9450), hx(0x4f7d3c), 5, 0.2, LEAF, 0.2)
    def heads(h, X, Y, Z, n, r, col, up=0.4):
        """A flower: n small leaves out of one point, all round."""
        for x, y, z in zip(X, Y, Z): a = R.random(n) * 6.283; blades(h, np.tile([[x, y, z]], (n, 1)), r * (0.6 + 0.5 * R.random(n)), r * 0.16, a, np.arccos(np.clip(up + (1 - up) * R.random(n), -1, 1)), col * 0.8, col, 3, 0.3, LEAF, 0.1)
    def seeds(h, x, y, z, n, tall):
        """Grass in seed: thin stems, a plume of small husks at each one's end."""
        a = R.random(n) * 6.283; at = np.c_[x + R.normal(0, 0.03, n), y + R.normal(0, 0.03, n), np.full(n, z)]; mid = blades(h, at, tall * (0.75 + 0.25 * R.random(n)), 0.0011, a, 0.05 + 0.18 * R.random(n), hx(0x8f9558), hx(0xb5a273), 10, 0.35 * R.random(n), lambda t: 1 + 0 * t)
        for m in mid:
            for j in range(26): p = m[7] + (m[10] - m[7]) * j / 25; b = R.random() * 6.283; blades(h, p[None], 0.012 + 0.016 * (1 - j / 25), 0.0014, b, 0.5, hx(0x9c8a68), hx(0xc0a884), 2, 0.5, LEAF)

    # ------------------------------------------------ the studio: an even sky, no lens, colours as they are
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 4
    sc.render.film_transparent = True; sc.view_settings.view_transform = 'Raw'; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '16'
    wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 1.0
    def material(name, normal=False):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial')
        if normal:
            g = nt.nodes.new('ShaderNodeNewGeometry'); t = nt.nodes.new('ShaderNodeVectorMath'); t.operation = 'MULTIPLY_ADD'; t.inputs[1].default_value = (0.5,) * 3; t.inputs[2].default_value = (0.5,) * 3; e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(g.outputs['Normal'], t.inputs[0]); nt.links.new(t.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0]); return m
        a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'C'; d = nt.nodes.new('ShaderNodeBsdfDiffuse'); s = nt.nodes.new('ShaderNodeBsdfTranslucent'); x = nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = 0.0 if name == 'rubber' else 0.3
        nt.links.new(a.outputs[0], d.inputs[0]); nt.links.new(a.outputs[0], s.inputs[0]); nt.links.new(d.outputs[0], x.inputs[1]); nt.links.new(s.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); return m
    material('leaf'); material('rubber'); material('normal', True); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_end = 50
    def shoot(name, obs, centre, wide, w, h, top=True, tilt=0.0, normal=False, fine=2):
        """What stands there, `wide` metres over w dots, from above or from the side (`tilt` down, rad): colours (linear), cover, which way it leans."""
        cam.location = (centre[0], centre[1], 10) if top else (centre[0], centre[1] - 10 * math.cos(tilt), centre[2] + 10 * math.sin(tilt)); cam.rotation_euler = (0, 0, 0) if top else (math.pi / 2 - tilt, 0, 0); cam.data.sensor_fit = 'HORIZONTAL'; cam.data.ortho_scale = wide
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w * fine, h * fine, 100; got = []
        for k in range(1 + normal):
            sc.view_layers[0].material_override = bpy.data.materials['normal'] if k else None; sc.cycles.samples = 16 if k else 64; f = os.path.join(KEEP, f'{name}{k}.exr'); sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f, check_existing=False); im.colorspace_settings.name = 'Non-Color'
            a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); a = a.reshape(h * fine, w * fine, 4)[::-1]; a = a.reshape(h, fine, w, fine, 4).mean((1, 3)); got.append(a)
        for o in obs: bpy.data.objects.remove(o)
        a = got[0]; al = a[..., 3]; return a[..., :3] / np.maximum(al, 1e-3)[..., None], al, (got[1][..., :3] if normal else None)
    def field(w, h, cells, seed, X, Y):
        """A soft noise that comes round on itself along X."""
        r = np.random.default_rng(seed); ny = max(2, round(cells * h / w)); g = r.random((ny + 2, cells)); x = (X / w * cells) % cells; y = np.clip(Y / h * ny, 0, ny - 1e-6); i, j = np.floor(x).astype(int), np.floor(y).astype(int); f, q = x - i, y - j; f, q = f * f * (3 - 2 * f), q * q * (3 - 2 * q); i %= cells; k = (i + 1) % cells
        return (g[j, i] * (1 - f) + g[j, k] * f) * (1 - q) + (g[j + 1, i] * (1 - f) + g[j + 1, k] * f) * q

    # ------------------------------------------------ the rows
    def turf(tall, depth, ragged):
        """The turf from above, 2.5 m that come round on themselves; ragged: whole at the far side (y = depth), single tufts at y = 0."""
        L = 2.5; h = Heap(); nx, ny = 625, round(depth / 0.004) + 30
        if not ragged:                                           # the earth: crumbs, needles on it
            x = np.linspace(-0.05, L + 0.05, nx); y = np.linspace(-0.06, depth + 0.06, ny); X, Y = np.meshgrid(x, y); z = sum(field(L, depth, c, 5 + c, X % L, np.clip(Y, 0, depth)) * a for c, a in ((14, 0.03), (60, 0.012), (240, 0.007))); i = np.arange(nx * ny).reshape(ny, nx); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1)
            c = mix(np.broadcast_to(hx(0x6d573f), X.shape + (3,)), hx(0x94795a), field(L, depth, 120, 9, X % L, np.clip(Y, 0, depth))); c = mix(c, MOSS, np.clip(field(L, depth, 9, 77, X % L, np.clip(Y, 0, depth)) * 3 - 1.7, 0, 0.85)); h.add(np.stack([X, Y, z - 0.03], -1), f, c)
        def spread(n, r=0.12):
            x = R.random(n) * L; y = -0.05 + (depth + 0.1) * R.random(n)
            if ragged: t = y / depth + 0.45 * (field(L, depth, 11, 3, x, np.clip(y, 0, depth)) - 0.5) + 0.35 * (field(L, depth, 34, 4, x, np.clip(y, 0, depth)) - 0.5); ok = R.random(n) < np.clip((t - 0.12) * 2.0, 0, 1) ** 1.5; x, y = x[ok], y[ok]
            return x, y
        def around(x, *more): k = np.concatenate([np.arange(len(x)), np.nonzero(x < 0.2)[0], np.nonzero(x > L - 0.2)[0]]); o = np.r_[np.zeros(len(x)), np.full((x < 0.2).sum(), L), np.full((x > L - 0.2).sum(), -L)]; return (x[k] + o, *[m[k] for m in more])
        x, y = spread(3400 if not ragged else 2300)              # (tussocks, each leaning its own way, every blade twice where it hangs over the seam)
        thick = 0.35 + 0.9 * field(L, depth, 8, 21, x, np.clip(y, 0, depth)); m = 13; n = len(x) * m; ax, ay = np.repeat(x, m) + R.normal(0, 0.016, n), np.repeat(y, m) + R.normal(0, 0.016, n); on = R.random(n) < np.repeat(thick, m); aa = np.repeat(R.random(len(x)) * 6.283, m) + R.normal(0, 0.9, n); l = tall * (0.5 + 0.8 * R.random(n)) * np.repeat(0.7 + 0.6 * R.random(len(x)), m)
        g = greens(n, 0.2) * np.repeat(0.82 + 0.36 * R.random((len(x), 1)), m, 0); ax, ay, aa, l, g = ax[on] % L, ay[on], aa[on], l[on], g[on]; w = 0.0021 * (0.7 + 0.7 * R.random(len(l))); le = 0.45 + 0.6 * R.random(len(l)); cu = 0.9 * R.random(len(l)); tip = mix(g * 1.12, STRAWY, 0.6 * R.random(len(l)) ** 2); ax, ay, aa, l, g, w, le, cu, tip = around(ax, ay, aa, l, g, w, le, cu, tip)
        blades(h, np.c_[ax, ay, np.zeros(len(ax))], l, w, aa, le, g * 0.8, tip, 5, cu)
        n = 1500 if not ragged else 500; x, y = spread(n); a, l, ce = R.random(len(x)) * 6.283, 0.03 + 0.04 * R.random(len(x)), mix(np.broadcast_to(NEEDLE, (len(x), 3)), STRAWY, R.random(len(x)) * 0.8); z = 0.005 + 0.03 * R.random(len(x)); x, y, a, l, ce, z = around(x, y, a, l, ce, z); blades(h, np.c_[x, y, z], l, 0.0009, a, 1.52, ce, ce, 2, 0.05, lambda t: 1 + 0 * t)
        x, y = spread(22 if not ragged else 9)
        for x, y in zip(*around(x, y)): clover(h, x, y, 0.0, 45, 0.07, 0.05)
        x, y = spread(12 if not ragged else 6)
        for i, (x, y) in enumerate(zip(*around(x, y))): rosette(h, x, y, 0.012, 9, 0.075, 0.010 if i % 2 else 0.017, hx(0x64883e) if i % 2 else hx(0x6d8a4a), TOOTH if i % 2 else LEAF, 1.25)
        return h.build('turf')

    def relief(Z, C, wide, tall, name='rubber'):
        """A sheet of heights (rows from the top, metres) as a mesh that lies flat, three times over along x so its edges know their neighbours."""
        h, w = Z.shape; Z = np.concatenate([Z[:, -w // 8:], Z, Z[:, :w // 8]], 1); C = np.concatenate([C[:, -w // 8:], C, C[:, :w // 8]], 1); x = (np.arange(Z.shape[1]) - w // 8 + 0.5) / w * wide; y = (h - np.arange(h) - 0.5) / h * tall; X, Y = np.meshgrid(x, y); i = np.arange(Z.size).reshape(Z.shape); q = Heap(); q.add(np.stack([X, Y, Z], -1), np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1), C); ob = q.build(name); ob.data.materials.clear(); ob.data.materials.append(bpy.data.materials['rubber']); return ob
    ease = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    RUB, WORN, DUST, WET = hx(0x59585a), hx(0x74716f), hx(0xb09c7e), hx(0x3a3839)
    def tread():
        w, h = 1536, 480; WI, HI = 1.047, 0.335; X, Y = np.meshgrid((np.arange(w) + 0.5) / w * WI, (np.arange(h) + 0.5) / h * HI); n = 9; P = WI / n; warp = lambda c, a, s: (field(WI, HI, c, s, X, Y) - 0.5) * a
        x, y = X + warp(20, 0.004, 1), Y + warp(20, 0.004, 2); t = np.abs(y / HI - 0.5) * 2                                    # (0 the middle, 1 the shoulders)
        zig = 0.013 * (2 * np.abs(((x / P) % 1) * 2 - 1) - 1); d = np.full(X.shape, 9.0)                                       # d: how far from the nearest groove's middle less its half width
        for c, ww in ((0.20, 0.0065), (0.40, 0.0055), (0.60, 0.0055), (0.80, 0.0065)): d = np.minimum(d, np.abs(y - c * HI - zig * (1 if c in (0.20, 0.60) else -1)) - ww)
        for lo, hi, off, sl, ww in ((0, 0.20, 0.0, 0.10, 0.0085), (0.20, 0.40, 0.5, 0.5, 0.0036), (0.40, 0.60, 0.25, -0.6, 0.0036), (0.60, 0.80, 0.0, 0.5, 0.0036), (0.80, 1.0, 0.5, -0.10, 0.0085)):
            band = (y / HI >= lo - 0.03) & (y / HI < hi + 0.03); u = ((x + sl * (y - (lo + hi) / 2 * HI)) / P + off) % 1; e = np.minimum(u, 1 - u) * P - ww; d = np.where(band, np.minimum(d, e), d)
        depth = 0.013; z = depth * ease(d, -0.0012, 0.0022); top = ease(d, 0.0, 0.004)
        sip = np.abs((((x + 0.2 * np.abs(y - HI / 2)) / P * 4) % 1) - 0.5) * P / 4; z -= 0.004 * (1 - ease(sip, 0.0004, 0.0013)) * top * (t < 0.62)                                       # (the thin cuts across the middle blocks)
        chips = np.clip(field(WI, HI, 60, 31, X, Y) * 3 - 2.25, 0, 1) * (1 - ease(d, 0.004, 0.016)); z -= 0.006 * chips * top; z += top * (field(WI, HI, 200, 5, X, Y) - 0.5) * 0.0010 + top * (field(WI, HI, 26, 6, X, Y) - 0.5) * 0.002
        stone = np.clip(field(WI, HI, 150, 8, X, Y) * 4 - 3.1, 0, 1) * (1 - top); fill = np.clip(field(WI, HI, 12, 12, X, Y) * 1.6 - 0.35, 0, 1) * (0.35 + 0.65 * Y / HI); z += (1 - top) * (0.0055 * fill + 0.006 * stone)
        worn = np.clip(0.35 + 1.1 * (field(WI, HI, 40, 14, X, Y) - 0.4) + 0.35 * (1 - ease(d, 0.001, 0.006)), 0, 1); c = mix(np.broadcast_to(RUB, X.shape + (3,)), WORN, worn * top); dust = np.clip(0.85 * (1 - top) * fill + 0.42 * np.clip(field(WI, HI, 9, 15, X, Y) * 1.7 - 0.65, 0, 1) * (0.3 + field(WI, HI, 300, 16, X, Y)) + 0.75 * ease(Y / HI + 0.25 * (field(WI, HI, 16, 17, X, Y) - 0.5), 0.72, 1.02) * (0.35 + 0.65 * field(WI, HI, 120, 18, X, Y)), 0, 0.92)
        c = mix(c, DUST, dust); c = mix(c, hx(0xa49c90), stone * 0.8); c = mix(c, MOSS * 0.8, 0.5 * (1 - top) * np.clip(field(WI, HI, 7, 19, X, Y) * 3 - 2.1, 0, 1)); streak = np.clip(field(WI, HI, 90, 23, X, Y * 0.12) * 2.6 - 1.7, 0, 1) * ease(Y / HI, -0.1, 0.4); c = mix(c, WET, 0.35 * streak * top); return z, c * (1 - (0.68 - 0.30 * fill) * (1 - top))[..., None], WI, HI        # (deep between the blocks it is dark, or the tread is gone from the driver's seat)
    def side():
        w, h = 1536, 192; WI, HI = 1.047, 0.15; X, Y = np.meshgrid((np.arange(w) + 0.5) / w * WI, (np.arange(h) + 0.5) / h * HI); t = Y / HI; z = 0.010 * np.sin(np.pi * np.clip(t * 0.9 + 0.1, 0, 1))
        for a, b in ((0.10, 0.0022), (0.135, 0.0018), (0.62, 0.0020), (0.86, 0.0030), (0.92, 0.0022)): z += b * np.exp(-((t - a) / 0.011) ** 2)
        z += 0.0014 * (np.sin(X / WI * 6.2832 * 110) > 0) * ease(t, 0.15, 0.17) * (1 - ease(t, 0.24, 0.26))                     # (fine ribs under the shoulder)
        im = Image.new('L', (w * 2, h * 2), 0); dr = ImageDraw.Draw(im); font = next((f for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf') if os.path.exists(f)), None)
        if font: dr.text((260, 120), '385/65 R 22.5', font=ImageFont.truetype(font, 96), fill=255); dr.text((1760, 138), 'TUBELESS  REGROOVABLE', font=ImageFont.truetype(font, 58), fill=255)
        z += 0.0030 * np.asarray(im.resize((w, h), Image.LANCZOS)) / 255.0; z += (field(WI, HI, 200, 41, X, Y) - 0.5) * 0.0008
        c = mix(np.broadcast_to(RUB, X.shape + (3,)), WORN, field(WI, HI, 30, 42, X, Y) * 0.6); return z, mix(c, DUST, np.clip(0.08 + 0.35 * ease(t, 0.35, 0.95) + 0.5 * (field(WI, HI, 24, 43, X, Y) - 0.55) + 0.3 * (field(WI, HI, 200, 44, X, Y) - 0.5), 0, 0.85)), WI, HI

    def clump(i):
        h = Heap(); C = [(170, 0.30, 0.055, 0.55, 0.16), (210, 0.24, 0.085, 0.75, 0.22), (120, 0.38, 0.045, 0.42, 0.25)]
        if i < 3: n, tall, wide, sp, dry = C[i]; tuft(h, 0, 0, 0, n, tall * 1.3, wide, sp, dry, 0.0027); tuft(h, 0.09 - 0.07 * i, 0.03, 0, n // 2, tall * 0.8, wide, sp, dry, 0.0024); tuft(h, -0.11, 0.02, 0, n // 3, tall * 0.7, wide, sp, dry, 0.0024)
        elif i == 3: tuft(h, 0, 0, 0, 150, 0.27, 0.06, 0.7, 0.35, 0.0024); seeds(h, 0, 0, 0, 13, 0.54)
        elif i == 4: [tuft(h, x, 0.02, 0.44 + R.uniform(-0.03, 0.03), 85, 0.46, 0.05, 1.9, 0.25, 0.0026, 1.9, -1.57) for x in (-0.19, -0.11, -0.03, 0.05, 0.12, 0.19)]          # (hangs over an edge towards us)
        elif i == 5:
            rosette(h, -0.11, 0, 0.01, 11, 0.20, 0.022, hx(0x5e8a3a), TOOTH, 0.8, 16); rosette(h, 0.12, 0.02, 0.01, 9, 0.17, 0.034, hx(0x6a8c46), LEAF, 0.75, 12); tuft(h, 0.02, 0.06, 0, 90, 0.25, 0.09, 0.5, 0.2, 0.0024); s = np.array([[-0.13, 0, 0.0], [-0.08, 0.01, 0.0], [-0.16, 0.02, 0.0]]); m = blades(h, s, np.array([0.27, 0.21, 0.31]), 0.0022, 1.0, 0.08, hx(0x9a8a5a), hx(0x8fa05a), 6, 0.2, lambda t: 1 + 0 * t); heads(h, m[:2, -1, 0], m[:2, -1, 1], m[:2, -1, 2], 70, 0.020, hx(0xe2b93a), 0.0); heads(h, m[2:, -1, 0], m[2:, -1, 1], m[2:, -1, 2], 160, 0.026, hx(0xd9d6cc), -1.0)
        elif i == 6:
            clover(h, 0, 0, 0, 170, 0.20, 0.13); tuft(h, 0, 0.05, 0, 100, 0.24, 0.12, 0.5, 0.2, 0.0023); n = 7; x = R.uniform(-0.2, 0.2, n); m = blades(h, np.c_[x, 0 * x, 0 * x], 0.17 + 0.08 * R.random(n), 0.0012, R.random(n) * 6, 0.12, GREEN, GREEN, 5, 0.2, lambda t: 1 + 0 * t); heads(h, m[:, -1, 0], m[:, -1, 1], m[:, -1, 2], 55, 0.013, hx(0xe4dccf), -0.4)
            for x in (-0.09, 0.12): m = blades(h, np.array([[x, 0.02, 0]]), 0.40, 0.0018, 0.4, 0.06, hx(0x7d8a55), hx(0x7d8a55), 8, 0.1, lambda t: 1 + 0 * t)[0]; q = R.normal(0, 0.024, (26, 2)); heads(h, m[-1, 0] + q[:, 0], m[-1, 1] + q[:, 1], m[-1, 2] + 0.006 - 9 * (q ** 2).sum(1), 9, 0.006, hx(0xe9e4da), 0.6); blades(h, np.tile(m[4], (14, 1)) + R.normal(0, 0.03, (14, 3)) * [0.1, 0.1, 1], 0.06, 0.006, R.random(14) * 6.283, 1.0, GREEN, FRESH, 8, 0.4, TOOTH)
        else: tuft(h, 0, 0, 0, 170, 0.33, 0.07, 0.75, 0.95, 0.0023, 1.5); tuft(h, 0.1, 0, 0, 60, 0.2, 0.05, 0.6, 0.3, 0.0023)
        return h.build('clump')
    def fringe():
        L = 2.5; h = Heap()
        for i in range(150):
            x = L * R.random(); n = int(16 + 34 * R.random()); tall = 0.12 + 0.20 * field(L, 1, 7, 51, np.array([x]), np.array([0.0]))[0] + 0.12 * R.random() ** 3; s = R.bit_generator.state
            for o in (-L, 0, L):
                if -0.4 < x + o < L + 0.4: R.bit_generator.state = s; tuft(h, x + o, 0.12 * ((i * 0.618) % 1), 0, n, tall, 0.035, 0.6, 0.22, 0.0026)
        return h.build('fringe')

    jobs = {'sward': lambda: shoot('sward', [turf(0.075, 1.25, False)], (1.25, 0.625), 2.5, W, 512, normal=True), 'edge': lambda: shoot('edge', [turf(0.085, 0.586, True)], (1.25, 0.293), 2.5, W, 240)}
    def rel(name, fn, h): return lambda: (lambda z, c, w, t: shoot(name, [relief(z, c, w, t)], (w / 2, t / 2), w, W, h, normal=True))(*fn())
    jobs['tread'] = rel('tread', tread, 320); jobs['side'] = rel('side', side, 128); jobs['fringe'] = lambda: shoot('fringe', [fringe()], (1.25, 0, 0.215 - 0.01), 2.5, W, 176, top=False, tilt=0.12)
    for i in range(8): jobs[f'c{i}'] = lambda i=i: shoot(f'c{i}', [clump(i)], (0, 0, SIZE[i] / 2 - 0.012), SIZE[i], CELL, CELL, top=False, tilt=0.15)
    want = sys.argv[1:] or list(jobs)
    for n in want: R = np.random.default_rng(sum(map(ord, n)) * 7 + 29); c, a, q = jobs[n](); np.savez(os.path.join(KEEP, n + '.npz'), c=c, a=a, **({'n': q} if q is not None else {})); print(n, 'cover', round(float((a > 0.5).mean()), 2), 'mean', np.round(c[a > 0.5].mean(0), 3), flush=True)

    # ------------------------------------------------ all on one sheet, its smaller copies under it
    rgb, al, nm = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32), np.tile(np.float32([0.5, 0.5, 1.0]), (H, W, 1))
    def lay(n, y, x, pad):
        g = np.load(os.path.join(KEEP, n + '.npz')); c, a = g['c'], g['a'] if pad != 'whole' else np.ones(g['a'].shape, np.float32); h, w = a.shape; rgb[y:y + h, x:x + w] = c; al[y:y + h, x:x + w] = a
        if 'n' in g: nm[y:y + h, x:x + w] = g['n']
        if pad in ('whole', 'top'): m = 8; rgb[max(0, y - m):y, x:x + w] = c[:1]; al[max(0, y - m):y, x:x + w] = 1; nm[max(0, y - m):y] = nm[y]
        if pad == 'whole': rgb[y + h:y + h + 8, x:x + w] = c[-1:]; al[y + h:y + h + 8, x:x + w] = 1; nm[y + h:y + h + 8] = nm[y + h - 1]
    for n, p in (('sward', 'whole'), ('edge', 'top'), ('tread', 'whole'), ('side', 'whole'), ('fringe', '')): lay(n, ROWS[n][0], 0, p)
    for i in range(8): lay(f'c{i}', ROWS[f'clump{i // 4}'][0], (i % 4) * CELL, '')
    def bleed(c, a):                                             # (the colour goes on past a blade's edge, or its smaller copies go dark there)
        from scipy.ndimage import distance_transform_edt; i = distance_transform_edt(a < 0.35, return_distances=False, return_indices=True); return c[i[0], i[1]]
    c, a = bleed(rgb, al), al; out = np.zeros((2 * H, W, 4), np.float32); y0 = 0
    # each piece's cover, kept in every copy (as tools/fin/blender/plants.py does): thin blades would be gone some metres off
    cells = [(ROWS['edge'][0] + k * 40, 0, 40, W) for k in range(6)] + [(*ROWS['fringe'][:1], 0, 176, W)] + [(ROWS[f'clump{j}'][0], i * CELL, 256, CELL) for j in (0, 1) for i in range(4)]; share = [(a[y:y + h, x:x + w] >= 0.5).mean() for y, x, h, w in cells]
    for k in range(7):
        s = a.copy(); hh, ww = a.shape
        if k:
            for (y, x, h, w), f in zip(cells, share): q = s[y >> k:max((y + h) >> k, (y >> k) + 1), x >> k:max((x + w) >> k, (x >> k) + 1)]; t = np.quantile(q, max(0.0, 1 - f)); q *= min(6.0, 0.5 / max(t, 1e-3))
        srgb = np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - 0.055); out[y0:y0 + hh, :ww] = np.dstack([srgb, np.clip(s, 0, 1)]); y0 += hh
        c = c.reshape(hh // 2, 2, ww // 2, 2, 3).mean((1, 3)); a = a.reshape(hh // 2, 2, ww // 2, 2).mean((1, 3))
    p = os.path.join(OUT, 'rxturf.webp'); Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(p, quality=86, alpha_quality=90, method=6, exact=True)
    n = nm.reshape(H // 2, 2, W // 2, 2, 3).mean((1, 3)); q = os.path.join(OUT, 'rxturf-n.webp'); Image.fromarray((np.clip(n, 0, 1) * 255 + 0.5).astype(np.uint8)).save(q, quality=88, method=6); print(os.path.getsize(p) // 1024, 'KB', os.path.getsize(q) // 1024, 'KB')


if __name__ == '__main__': make()
