"""The speedway's shale, one tile of 4 by 4 m whose edges meet (x along the track): crushed brick and sand of 2 to 8 mm, packed, drawn out along the way by
the riders' tyres and the drag that is pulled over it between the heats. The relief is a height field in Blender, lit low from the side; its mean is
brought to a light grey, the game's corners give it its colour (src/world/riga/speedway.js, `shale`).

  /tmp/bv/bin/python tools/riga/speedway/blender/shale.py        -> public/data/riga/bake/speedway-shale.jpg (512 px)
"""
import math
import os
import tempfile

import bpy
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
OUT = os.path.join(ROOT, 'public', 'data', 'riga', 'bake', 'speedway-shale.jpg')
PX, W, N = 512, 4.0, 1024                       # the picture's pixels, its metres, the height field's points a side
r = np.random.default_rng(27)


def smooth(along, across):
    """Noise whose edges meet, `along` by `across` metres wide, its spread 1."""
    fx, fy = np.fft.fftfreq(N, W / N)[None, :], np.fft.fftfreq(N, W / N)[:, None]
    a = np.real(np.fft.ifft2(np.fft.fft2(r.normal(size=(N, N))) * np.exp(-2 * np.pi ** 2 * ((fx * along) ** 2 + (fy * across) ** 2))))
    return a / a.std()


def bent(a, *waves):
    """The same, its lines drawn in long bends (metres to the side, turns a tile, phase), as tyres that slide leave them."""
    y, x = np.mgrid[0:N, 0:N]; d = sum(m * np.sin(2 * np.pi * (n * x / N) + p) for m, n, p in waves) / W * N
    f = y + d; j = np.floor(f).astype(int); t = f - j
    return a[j % N, x] * (1 - t) + a[(j + 1) % N, x] * t


grain = smooth(.0035, .0035) * .9 + smooth(.009, .008) * .8
clods = np.clip(smooth(.011, .010) - 1.55, 0, 1.6) * np.clip(.7 + .4 * smooth(.12, .1), .1, 2)
# (faint: the tyres' own tracks are the lap's, worn.py; a tile's would come again every 4 m)
ruts = .4 * (bent(smooth(.45, .014), (.05, 1, .4), (.02, 2, 1)) * .5 + bent(smooth(.7, .034), (.06, 1, 2.6)) * .5 + bent(smooth(.25, .008), (.03, 1, 4.4)) * .3)
worn = np.clip(.7 + .3 * smooth(.12, .06), .05, 1.6)
high = .0021 * grain + .0062 * clods + .0036 * ruts * worn + .0012 * smooth(.09, .08)
tone = 1 + .11 * smooth(.004, .004) + .05 * smooth(.012, .011) + .025 * bent(smooth(.6, .02), (.05, 1, .4)) + .02 * smooth(.07, .05) + .22 * np.clip(clods, 0, 1)

M = 64; n = N + 2 * M + 1; k = (np.arange(n) - M) % N; H = high[np.ix_(k, k)]; T = np.clip(tone[np.ix_(k, k)] * .5, .05, .95)
g = (np.arange(n) - M) * W / N; X, Y = np.meshgrid(g, g)
bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new('shale'); me.vertices.add(n * n); me.vertices.foreach_set('co', np.stack([X, Y, H], -1).astype('f4').ravel())
i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None, :]).ravel(); q = np.stack([i, i + 1, i + n + 1, i + n], -1)
me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel().astype('i4')); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(len(q), dtype='i4') * 4); me.update()
at = me.attributes.new('tone', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.stack([T, T, T, np.ones_like(T)], -1).astype('f4').ravel())
m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = .05
a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'tone'; nt.links.new(a.outputs['Color'], b.inputs['Base Color']); me.materials.append(m)
sc = bpy.context.scene; sc.collection.objects.link(bpy.data.objects.new('shale', me))
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = False; sc.cycles.device = 'CPU'; sc.cycles.max_bounces = 2
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = W; co = bpy.data.objects.new('c', c); co.location = (W / 2, W / 2, 5); sc.collection.objects.link(co); sc.camera = co
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = .7; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); sc.world = w
s = bpy.data.lights.new('s', 'SUN'); s.energy = 1.6; s.angle = .3; so = bpy.data.objects.new('s', s); so.rotation_euler = (-math.radians(58), math.radians(22), 0); sc.collection.objects.link(so)
sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = PX * 2; sc.render.image_settings.file_format = 'PNG'
tmp = os.path.join(tempfile.mkdtemp(), 'shale.png'); sc.render.filepath = tmp; bpy.ops.render.render(write_still=True)
p = np.asarray(Image.open(tmp).convert('RGB').resize((PX, PX), Image.LANCZOS)).astype('f4') / 255
l = np.where(p <= .04045, p / 12.92, ((p + .055) / 1.055) ** 2.4); l = np.clip(l * .52 / l.mean(), 0, 1)
o = np.where(l <= .0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - .055)
Image.fromarray((o * 255 + .5).astype('uint8')).save(OUT, quality=80); print(os.path.getsize(OUT) // 1024, 'KB, spread', round(float(l.std()), 3))
