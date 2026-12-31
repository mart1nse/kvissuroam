"""The grain of Tamme staadion's ground, one picture that joins on to itself (public/data/tartu/tamme-turf.webp, 512 dots; -s: 256, a phone's), read by src/world/tartu/tammeground.js:
red the mown grass seen from above, every blade modelled and lit (0.5 its mean), green how yellow or fresh a tuft is, blue the track's rubber crumbs, alpha the artificial turf.

    <python with bpy> tools/tartu/blender/tammeturf.py        (a minute)"""
import math
import os

import bpy
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'data', 'tartu')
PX = 512
R = np.random.default_rng(1932)


def scene(V, F, C):
    """Shapes over a unit square, seen from above under a low sun and the sky, its grey 0..1."""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    me = bpy.data.meshes.new('m'); me.from_pydata([], [], []); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel())
    me.loops.add(len(F) * 3); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F), dtype=np.int32) * 3); me.update()
    a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[C, C, C, np.ones(len(C))].astype(np.float32).ravel())
    ob = bpy.data.objects.new('m', me); sc.collection.objects.link(ob)
    mat = bpy.data.materials.new('m'); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes['Principled BSDF']; c = nt.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'col'; nt.links.new(c.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.8; me.materials.append(mat)
    sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 2.2; sun.angle = 0.12; so = bpy.data.objects.new('s', sun); so.rotation_euler = (0.75, 0, 0.7); sc.collection.objects.link(so)
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.8, 0.8, 0.8, 1); sc.world = w
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 1; co = bpy.data.objects.new('c', cam); co.location = (0.5, 0.5, 3); sc.collection.objects.link(co); sc.camera = co
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 2; sc.render.resolution_x = sc.render.resolution_y = PX; sc.view_settings.view_transform = 'Raw'; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.filepath = '/tmp/tammeturf.exr'
    bpy.ops.render.render(write_still=True); im = bpy.data.images.load('/tmp/tammeturf.exr'); p = np.empty(PX * PX * 4, np.float32); im.pixels.foreach_get(p); return p.reshape(PX, PX, 4)[::-1, :, 1]


def noise(s):
    n = gaussian_filter(R.normal(size=(PX, PX)), s, mode='wrap'); return n / n.std()


def even(a, want=0.5, dev=0.17):
    a = a - gaussian_filter(a, 60, mode='wrap'); a = a / a.std(); return np.clip(want + dev * np.clip(a, -2.9, 2.9), 0, 1)


def scatter(n, make, tones):
    xy = R.random((n, 2)); V, F, C = [], [], []; o = 0
    for i in range(n):
        v, f = make(); t = tones(xy[i])
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                x, y = xy[i, 0] + dx, xy[i, 1] + dy
                if not (-0.04 < x < 1.04 and -0.04 < y < 1.04): continue
                V.append(v + (x, y, 0)); F.append(f + o); C.append(np.full(len(v), t)); o += len(v)
    V.append(np.array([[-1, -1, -0.02], [2, -1, -0.02], [2, 2, -0.02], [-1, 2, -0.02]])); F.append(np.array([[0, 1, 2], [0, 2, 3]]) + o); C.append(np.full(4, 0.05))
    return np.concatenate(V), np.concatenate(F), np.concatenate(C)


tuft = noise(14) * 0.6 + noise(5) * 0.4


def blade(L=0.03, w=0.0022, h=0.022):
    a = R.normal(0, 1.1) + (0 if R.random() < 0.7 else math.pi); l = L * R.uniform(0.5, 1.2); ww = w * R.uniform(0.7, 1.4); hh = h * R.uniform(0.4, 1.1); c, s = math.cos(a), math.sin(a)
    P = [(0, 1.0, 0), (0.4, 1.0, 0.75), (0.8, 0.7, 1.0), (1.0, 0.05, 0.86)]; v = []
    for q, k, z in P:
        for g in (-1, 1): v.append((q * l * c - g * ww * k * s, q * l * s + g * ww * k * c, z * hh))
    return np.array(v), np.array([[0, 1, 3], [0, 3, 2], [2, 3, 5], [2, 5, 4], [4, 5, 7], [4, 7, 6]])


at = lambda n, p: n[int(p[1] * PX) % PX, int(p[0] * PX) % PX]
grass = scene(*scatter(26000, blade, lambda p: float(np.clip(0.42 + 0.08 * at(tuft, p) + R.normal(0, 0.08), 0.12, 0.8))))
short = lambda: blade(0.016, 0.0016, 0.012)
turf = scene(*scatter(30000, short, lambda p: float(np.clip(R.normal(0.42, 0.06), 0.1, 0.8)) if R.random() > 0.16 else 0.04))


def crumb():
    a = R.normal(size=(8, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; r = R.uniform(0.006, 0.0125); v = np.array([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], float) * 0.6 + a * 0.35
    q = R.uniform(0, 6.28); c, s = math.cos(q), math.sin(q); v = np.c_[v[:, 0] * c - v[:, 1] * s, v[:, 0] * s + v[:, 1] * c, v[:, 2] * 0.6] * r
    return v, np.array([[4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]])


rub = scene(*scatter(14000, crumb, lambda p: float(np.clip(R.normal(0.42, 0.07), 0.1, 0.8))))
hue = np.clip(0.5 + 0.17 * (0.5 * noise(22) + 0.45 * noise(8) + 0.35 * noise(2.2)), 0, 1)
im = np.stack([even(grass, 0.5, 0.18), hue, even(rub, 0.5, 0.15), even(turf, 0.5, 0.17)], -1)
for name, a in (('tamme-turf.webp', im), ('tamme-turf-s.webp', im.reshape(256, 2, 256, 2, 4).mean((1, 3)))):
    p = os.path.join(OUT, name); Image.fromarray((a * 255 + 0.5).astype(np.uint8), 'RGBA').save(p, quality=72, alpha_quality=60, method=6, exact=True); print(name, os.path.getsize(p) // 1024, 'KB', a.mean((0, 1)), a.std((0, 1)))
