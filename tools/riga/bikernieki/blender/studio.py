"""What rxcloth.py and gear.py render their pictures with (Martin, 30 Dec 2026: "redo them with high immersion and quality in blender"): sheets of heights
and colours, cloth that Blender hangs up by its eyelets and lets fall, and a studio of an even sky with a soft sun high on the left, so a fold has a lit side."""
import math, os, tempfile
import numpy as np
import bpy

KEEP = os.path.join(tempfile.gettempdir(), 'bikgear'); os.makedirs(KEEP, exist_ok=True)
lin = lambda c: np.where(np.asarray(c) <= 0.04045, np.asarray(c) / 12.92, ((np.asarray(c) + 0.055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - 0.055)
hx = lambda h: lin([((h >> s) & 255) / 255 for s in (16, 8, 0)])
mix = lambda a, b, t: a + (b - a) * np.asarray(t)[..., None]
ease = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
flat = lambda c, X: np.broadcast_to(hx(c), X.shape + (3,)).copy()


def field(w, h, cells, seed, X, Y):
    """A soft noise that comes round on itself along X; cells: so many over the width w (the same size up and down)."""
    r = np.random.default_rng(seed); ny = max(2, round(cells * h / w)); g = r.random((ny + 2, cells)); x = (X / w * cells) % cells; y = np.clip(Y / h * ny, 0, ny - 1e-6)
    i, j = np.floor(x).astype(int), np.floor(y).astype(int); f, q = x - i, y - j; f, q = f * f * (3 - 2 * f), q * q * (3 - 2 * q); i %= cells; k = (i + 1) % cells
    return (g[j, i] * (1 - f) + g[j, k] * f) * (1 - q) + (g[j + 1, i] * (1 - f) + g[j + 1, k] * f) * q


def rough(w, h, cells, seed, X, Y, n=4):
    """That noise in n sizes one over another, 0 to 1."""
    s = a = 0
    for i in range(n): s = s + field(w, h, cells * 2 ** i, seed + i, X, Y) * 0.55 ** i; a += 0.55 ** i
    return s / a


def sheet(w, h, fine=2):
    """The places of a picture's dots, from its top left: X, Y in dots of the finished picture."""
    return np.meshgrid((np.arange(w * fine) + 0.5) / fine, (np.arange(h * fine) + 0.5) / fine)


sc = None
def studio(sun=1.0):
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 3
    sc.render.film_transparent = True; sc.view_settings.view_transform = 'Raw'; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '16'
    wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 1 - 0.36 * sun
    if sun: l = bpy.data.lights.new('s', 'SUN'); l.energy = math.pi * 0.52 * sun; l.angle = 0.6; o = bpy.data.objects.new('s', l); sc.collection.objects.link(o); o.rotation_euler = (-0.72, -0.42, 0)
    for name in ('sheet', 'normal'):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial')
        if name == 'normal':
            g = nt.nodes.new('ShaderNodeNewGeometry'); t = nt.nodes.new('ShaderNodeVectorMath'); t.operation = 'MULTIPLY_ADD'; t.inputs[1].default_value = (0.5,) * 3; t.inputs[2].default_value = (0.5,) * 3; e = nt.nodes.new('ShaderNodeEmission')
            nt.links.new(g.outputs['Normal'], t.inputs[0]); nt.links.new(t.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0]); continue
        a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'C'; d = nt.nodes.new('ShaderNodeBsdfDiffuse'); nt.links.new(a.outputs[0], d.inputs[0]); nt.links.new(d.outputs[0], o.inputs[0])
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.location = (0, 0, 20); cam.data.clip_end = 60


def mesh(name, v, f, c=None):
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 4, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(f), 4, np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    if c is not None: a = me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.clip(c, 0, 1), np.ones(len(c))].astype(np.float32).ravel())
    me.update(); me.validate(); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob


def render(Z, C, w, h, dot, around=False, samples=48):
    """Heights Z (metres, rows from the top) and colours C as a picture of w x h; dot: metres a dot of it. around: comes round on itself along x."""
    H, W = Z.shape; fine = W // w; m = W // 16 if around else 4 * fine; side = dict(mode='wrap') if around else dict(mode='edge')
    Z = np.pad(np.pad(Z, ((0, 0), (m, m)), **side), ((4 * fine, 4 * fine), (0, 0)), 'edge'); C = np.pad(np.pad(C, ((0, 0), (m, m), (0, 0)), **side), ((4 * fine, 4 * fine), (0, 0), (0, 0)), 'edge')
    q = dot / fine; x = (np.arange(Z.shape[1]) - m + 0.5 - W / 2) * q; y = -(np.arange(Z.shape[0]) - 4 * fine + 0.5 - H / 2) * q; X, Y = np.meshgrid(x, y); i = np.arange(Z.size).reshape(Z.shape)
    ob = mesh('sheet', np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1).reshape(-1, 4), C.reshape(-1, 3)); ob.data.materials.append(bpy.data.materials['sheet'])
    cam = sc.camera; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.ortho_scale = w * dot; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w * fine, h * fine, 100; got = []
    for k in range(2):
        sc.view_layers[0].material_override = bpy.data.materials['normal'] if k else None; sc.cycles.samples = 6 if k else samples; f = os.path.join(KEEP, f'shot{os.getpid()}.exr'); sc.render.filepath = f; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(f, check_existing=False); im.colorspace_settings.name = 'Non-Color'; a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
        got.append(a.reshape(h * fine, w * fine, 4)[::-1].reshape(h, fine, w, fine, 4).mean((1, 3))[..., :3])
    bpy.data.objects.remove(ob); return got


def hang(nx, ny, wide, tall, held, slack=0.03, wind=0.0, frames=50, seed=1, stiff=6.0, sideways=False):
    """A cloth of wide x tall m hung up by Blender: held(i, j) says which of its (nx + 1) x (ny + 1) knots are tied, slack: how much more cloth there is than
    room for it. Its heights, rows from the top (metres off the plane it hangs in)."""
    keep = os.path.join(KEEP, f'hang-{nx}-{ny}-{wide}-{tall}-{slack}-{wind}-{seed}-{stiff}-{held.__name__}.npy')
    if os.path.exists(keep): return np.load(keep)
    r = np.random.default_rng(seed); x = np.linspace(-wide / 2, wide / 2, nx + 1); y = np.linspace(tall, 0, ny + 1); X, Y = np.meshgrid(x, y); i = np.arange(X.size).reshape(X.shape)
    bump = rough(wide, tall, 9, seed, X + wide / 2, tall - Y, 3) - 0.5; tied = np.array([[bool(held(a, b)) for a in range(nx + 1)] for b in range(ny + 1)])
    ob = mesh('cloth', np.stack([X, 0.012 * bump * ~tied, Y], -1).reshape(-1, 3), np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1).reshape(-1, 4)); g = ob.vertex_groups.new(name='held'); g.add([int(k) for k in i[tied]], 1.0, 'REPLACE')
    s = ob.modifiers.new('cloth', 'CLOTH').settings; s.vertex_group_mass = 'held'; s.quality = 8; s.mass = 0.35; s.air_damping = 3; s.tension_stiffness = s.compression_stiffness = 40; s.shear_stiffness = 12; s.bending_stiffness = stiff; s.tension_damping = s.compression_damping = 15; s.shrink_min = s.shrink_max = -slack
    if wind: bpy.ops.object.effector_add(type='WIND', location=(0, 3, tall / 2), rotation=(math.pi / 2, 0, 0)); bpy.context.object.field.strength = wind; bpy.context.object.field.noise = 3
    pc = ob.modifiers['cloth'].point_cache; pc.frame_start, pc.frame_end = 1, frames; got = 0
    for f in range(1, frames + 1): sc.frame_set(f)
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); a = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get('co', a); Z = -a.reshape(ny + 1, nx + 1, 3)[..., 1]
    for o in [o for o in sc.objects if o.name.startswith(('cloth', 'Wind', 'Field'))]: bpy.data.objects.remove(o)
    np.save(keep, Z); return Z


def spread(Z, w, h):
    """Heights brought to h x w dots, smooth."""
    from scipy.ndimage import map_coordinates; H, W = Z.shape; y, x = np.meshgrid(np.linspace(0, H - 1, h), np.linspace(0, W - 1, w), indexing='ij'); return map_coordinates(Z, [y, x], order=3, mode='nearest')
