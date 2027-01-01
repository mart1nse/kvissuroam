"""The old concrete and tarmac between Biķernieki's start straight and the speedway as one picture laid out along it (tools/riga/between/README.md, 3): joints
and the cracks that came up through them, tarred seams, mended squares, slabs that have sunk a little, tyres' arcs by the gate, oil, dust blown to the
edges, and what is left of the training ground's paint. The shape of it is a field of heights that Blender lights from the evening sun's own way; the
game lays it over the tarmac the ground has there (src/world/riga/between.js). Two channels: how light (.5 as the ground is), how much paint.

    /tmp/venv/bin/python tools/riga/between/blender/apron.py [draft]
      -> public/data/riga/bake/between-apron.webp (2048 x 512: phones, and all until the fine one is in), between-apron-fine.bin, tools/riga/between/tufts.json"""
import json
import math
import os
import struct
import sys

import numpy as np
import shapely
from PIL import Image
from scipy.ndimage import gaussian_filter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import between as B

DRAFT = 'draft' in sys.argv
A0, A1, C0, C1, PW, PH = -10.0, 174.0, -3.0, 29.0, 4096, 1024          # (as src/world/riga/between.js reads it)
da, dc = (A1 - A0) / PW, (C1 - C0) / PH
SUN_AZ, SUN_UP, GAIN = 310, 20, 1.3             # (src/world/sky.js, Riga's; how much of the light's own contrast is kept)
r = np.random.default_rng(1231)
a, c = np.meshgrid(A0 + (np.arange(PW) + .5) * da, C0 + (np.arange(PH) + .5) * dc); a, c = a.astype('f4'), c.astype('f4')
W = B.at(a, c); inside = shapely.contains_xy(B.TAR, W[..., 0], W[..., 1])
edge = np.where(inside, 1, -1).astype('f4')
small = np.s_[::4, ::4]; e_ = shapely.distance(B.TAR.boundary, shapely.points(W[small])) * np.where(inside[small], 1, -1)
up = lambda g: np.asarray(Image.fromarray(g.astype('f4')).resize((PW, PH), Image.BICUBIC))
edge = up(e_)
step = lambda lo, hi, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - lo) / (hi - lo), 0, 1))


def noise(along, across=None, n=1):
    across = across or along; g = r.normal(size=(int((C1 - C0) / across) + 3, int((A1 - A0) / along) + 3)).astype('f4')
    return np.asarray(Image.fromarray(g).resize((PW, PH), Image.BICUBIC))


def field(): return np.full((PH, PW), 9.0, 'f4')


def trace(F, pts, reach=.6, wide=0.0):
    """How near each dot is to a line of points (m), into F."""
    for (a0, c0), (a1, c1) in zip(pts[:-1], pts[1:]):
        i0, i1 = int((min(a0, a1) - reach - A0) / da), int((max(a0, a1) + reach - A0) / da) + 1; j0, j1 = int((min(c0, c1) - reach - C0) / dc), int((max(c0, c1) + reach - C0) / dc) + 1
        i0, j0, i1, j1 = max(i0, 0), max(j0, 0), min(i1, PW), min(j1, PH)
        if i0 >= i1 or j0 >= j1: continue
        s = np.s_[j0:j1, i0:i1]; u, v = a[s] - a0, c[s] - c0; dx, dy = a1 - a0, c1 - c0; L = dx * dx + dy * dy + 1e-9; t = np.clip((u * dx + v * dy) / L, 0, 1)
        F[s] = np.minimum(F[s], np.sqrt((u - t * dx) ** 2 + (v - t * dy) ** 2) - wide)


def crack(p, q, by=.05, seg=.35):
    """From one place to another as a crack goes: never straight, at every size."""
    p, q = np.array(p, float), np.array(q, float); L = np.hypot(*(q - p)); n = max(3, int(L / seg)); t = np.linspace(0, 1, n)
    w = np.cumsum(r.normal(0, by, n)); w -= t * w[-1]; o = np.array([-(q - p)[1], (q - p)[0]]) / max(L, .01)
    return p + t[:, None] * (q - p) + (w + r.normal(0, by * .5, n) * (np.minimum(t, 1 - t) > 0))[:, None] * o


# ---- joints, cracks, tar
seams = [6.6, 13.4, 20.4]                          # (the lanes it was poured in, along it)
joint, fine, tar, tufts = field(), field(), field(), []
for k, s in enumerate(seams): trace(joint, [(x, s + .03 * math.sin(x / 9 + k)) for x in np.arange(A0 + 4, A1, 2.0)], wide=.012 if k < 2 else .035)
cuts = np.cumsum(r.uniform(3.1, 3.9, 60)) + A0 + 3
for x in cuts:
    for lo, hi in zip([-3] + seams, seams + [29]):
        t = r.random(); y = x + r.normal(0, .05)
        if t < .62: trace(joint, crack((y, lo), (y, hi), .016), wide=.008)
        elif t < .84: trace(fine, crack((y, lo), (y + r.normal(0, .5), hi), .07))
        if r.random() < .2: trace(tar, crack((y, lo), (y, hi), .03, .6), wide=.045)
for _ in range(64):                                 # (across the slabs, some forked; the north end is the worst of it)
    x = A0 + (A1 - A0) * (r.random() ** 1.5); y, h = r.uniform(0, 27), r.choice([.6, -.6, 1.2, 1.9]) + r.normal(0, .35); L = r.uniform(2, 9)
    e = (x + L * math.cos(h), y + L * math.sin(h)); k = crack((x, y), e, .09); trace(fine, k)
    if r.random() < .55: m = k[len(k) // 2]; trace(fine, crack(m, (m[0] + r.normal(0, 2), m[1] + r.normal(0, 2)), .09))
    if r.random() < .28: trace(tar, k, wide=.04)
nets = field()                                     # (and broken up into a net where water stands or lorries turned)
from scipy.spatial import Voronoi
for x, y, R in ((6, 21, 3.2), (23, 2.6, 2.3), (17, 23.5, 2.6), (52, 17.8, 1.8), (91, 5.0, 2.2), (127, 24, 2.8), (150, 10, 2.5), (165, 15, 2.4)):
    V = Voronoi(np.c_[x + r.normal(0, R * .6, 130), y + r.normal(0, R * .5, 130)])
    for i, j in V.ridge_vertices:
        if min(i, j) >= 0 and all(np.hypot(*(V.vertices[q] - (x, y))) < R * (1.05 + .25 * math.sin(3 * math.atan2(V.vertices[q][1] - y, V.vertices[q][0] - x))) for q in (i, j)): trace(nets, [V.vertices[i], V.vertices[j]], .3)

# ---- heights
slab = np.zeros((PH, PW), 'f4'); tone = np.zeros((PH, PW), 'f4'); row = np.searchsorted(cuts, a[0]); lane = np.searchsorted(seams, c[:, 0])
S, T = r.normal(0, .0016, (4, 64)), r.normal(0, .030, (4, 64)); tilt = r.normal(0, .0011, (4, 64)); slab = S[lane][:, row].astype('f4'); tone = T[lane][:, row].astype('f4')
slab = slab + (tilt[lane][:, row] * ((a - np.r_[A0, cuts][row][None]) - 1.7)).astype('f4')
slab = gaussian_filter(slab, .7); tone = gaussian_filter(tone, .8)
grit = noise(.07) * .5 + noise(.045, .032) * .7; pit = np.clip(noise(.09) - 1.7, 0, 1.5) * step(-.4, 1.0, noise(5)); broad, mid = noise(14, 9), noise(3.2)
g = lambda F, w: np.exp(-(np.maximum(F, 0) / w) ** 2)
worn = step(-.8, 1.2, noise(1.1) + .5 * noise(.35))                                # (an edge eaten away here, whole there)
high = slab + .0011 * grit - .004 * pit + .004 * noise(6, 5) - .011 * g(joint, .032) - .004 * worn * g(joint, .09) - .009 * g(fine, .026) * (.4 + .8 * worn) - .006 * g(nets, .026) + .0035 * g(tar, .05)
# mended squares: newer tarmac, a little proud of the old, dark, its rim tarred
patch = np.zeros((PH, PW), 'f4')
for x, y, w, h, k in ((12, 11, 5.2, 2.3, .8), (31, 16.8, 2.4, 3.4, .6), (44, 8.3, 7.5, 1.3, .9), (63, 11.2, 2.2, 2.0, .7), (78, 17, 3.2, 4.4, .55), (97, 9.5, 1.7, 1.7, .9), (109, 21.5, 6.2, 2.0, .7), (137, 15, 2.6, 2.6, .8), (157, 9, 4.0, 3.0, .6), (-3, 7, 4.5, 3.0, .7)):
    d = np.maximum(abs(a - x + .04 * noise(1.5)) - w / 2, abs(c - y + .04 * noise(1.5)) - h / 2); on = step(.03, -.03, d); patch = np.maximum(patch, k * on); high += on * (.004 + .0012 * grit - slab); tone -= .09 * k * on + .10 * np.exp(-((d + .02) / .05) ** 2)
    high -= .004 * np.exp(-(d / .03) ** 2)

# ---- light: the field of heights lit in Blender
az, el = math.radians(SUN_AZ), math.radians(SUN_UP); sx, sy = math.sin(az) * math.cos(el), math.cos(az) * math.cos(el)        # (Blender's x east, y north)
la, lc = sx * B.ALONG[0] - sy * B.ALONG[1], sx * B.ACROSS[0] - sy * B.ACROSS[1]
if DRAFT:
    gc, ga = np.gradient(high, dc, da); light = .55 + 1.02 * np.clip(math.sin(el) - la * ga - lc * gc, 0, None) / np.sqrt(1 + ga ** 2 + gc ** 2)
else:
    import bpy
    from mathutils import Vector
    def part(i0, i1, pad=40):
        I = np.clip(np.arange(i0 - pad, i1 + pad), 0, PW - 1); n = len(I); bpy.ops.wm.read_factory_settings(use_empty=True)
        X = np.broadcast_to(A0 + (np.arange(i0 - pad, i1 + pad) + .5) * da, (PH, n)); Y = c[:, :1] + 0 * X; x0 = X[0, 0]; me = bpy.data.meshes.new('a')
        me.vertices.add(PH * n); me.vertices.foreach_set('co', np.stack([X - x0, Y, high[:, I]], -1).astype('f4').ravel())
        v = (np.arange(PH - 1)[:, None] * n + np.arange(n - 1)[None]).ravel(); q = np.stack([v, v + 1, v + n + 1, v + n], -1)
        me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel().astype('i4')); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(len(q), dtype='i4') * 4); me.polygons.foreach_set('use_smooth', np.ones(len(q), bool)); me.update()
        m = bpy.data.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.5, .5, .5, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; me.materials.append(m)
        sc = bpy.context.scene; sc.collection.objects.link(bpy.data.objects.new('a', me)); sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 40; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 1
        w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55; sc.world = w
        s = bpy.data.lights.new('s', 'SUN'); s.energy = 3.2; s.angle = .10; so = bpy.data.objects.new('s', s); sc.collection.objects.link(so); so.rotation_euler = Vector((la, lc, math.sin(el))).to_track_quat('Z', 'Y').to_euler()
        wide = i1 - i0; cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = max(wide * da, PH * dc); co = bpy.data.objects.new('c', cam); co.location = (pad * da + (wide - 1) / 2 * da, (C0 + C1) / 2, 5); sc.collection.objects.link(co); sc.camera = co
        sc.render.resolution_x, sc.render.resolution_y = wide, PH; sc.render.pixel_aspect_x = da / dc; sc.view_settings.view_transform = 'Raw'; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'
        f = f'/tmp/apron-{i0}.exr'; sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); px = np.empty(wide * PH * 4, 'f4'); im.pixels.foreach_get(px); os.remove(f); return px.reshape(PH, wide, 4)[..., 0]
    light = np.concatenate([part(k, k + 1024) for k in range(0, PW, 1024)], 1)
half = np.median(light[inside]); print('light', light[inside].mean().round(3), light[inside].std().round(3))

# ---- what lies on it: tyres, oil, dust, damp
rub = np.zeros((PH, PW), 'f4')
def tyres(way, k, gauge=1.5, w=.10):
    way = np.array(way, float); d = np.gradient(way, axis=0); d /= np.hypot(*d.T)[:, None]; o = np.c_[-d[:, 1], d[:, 0]]
    for s in (-.5, .5):
        F = field(); trace(F, way + o * gauge * s, .5); rub[:] = np.maximum(rub, k * np.exp(-(F / w) ** 4) * (.55 + .45 * step(-1, 1, noise(1.4) + .6 * noise(.16, 3))))
def arc(x, y, R, t0, t1): t = np.radians(np.linspace(t0, t1, max(6, int(abs(t1 - t0) / 5)))); return np.c_[x + R * np.cos(t), y + R * np.sin(t)]
for x, y, R, t0, t1, k in ((30, 26, 14, 185, 268, .34), (34, 27, 19, 190, 262, .26), (-2, 27, 15, 275, 352, .32), (-6, 29, 19, 280, 345, .24), (27, 24, 10, 180, 262, .22), (40, 30, 26, 205, 262, .18),
                           (118, 24, 7, 20, 250, .20), (121, 13, 5.2, 0, 330, .26), (62, 9, 4.4, 40, 300, .17), (150, 15, 9, 100, 220, .2), (88, 30, 20, 200, 300, .15)): tyres(arc(x, y, R, t0, t1), k)
for _ in range(16):
    y0, y1, x = r.uniform(3, 24), r.uniform(3, 24), r.uniform(-8, 110); L = r.uniform(25, 60); t = np.linspace(0, 1, 24); tyres(np.c_[x + L * t, y0 + (y1 - y0) * (t * t * (3 - 2 * t)) * .5 + .5 * np.sin(5 * t)], r.uniform(.05, .13))
oil = np.zeros((PH, PW), 'f4')
for _ in range(70):
    x, y, R = r.uniform(A0, A1), r.uniform(1, 26), r.gamma(2, .13) + .08; i, j = int((x - A0) / da), int((y - C0) / dc); k = int(3 * R / dc) + 2; s = np.s_[max(j - k, 0):j + k, max(i - k, 0):i + k]
    oil[s] = np.maximum(oil[s], r.uniform(.1, .38) * np.exp(-(((a[s] - x) ** 2 * r.uniform(.5, 1.2) + (c[s] - y) ** 2) / R ** 2) ** 1.4))
strip = step(20.38, 20.46, c)
dust = np.clip(step(2.6, .1, edge + .7 * mid + .5 * noise(.6)) * .8 + .5 * step(.25, 1.6, mid + .8 * broad), 0, 1) * step(-.6, .8, noise(.5) + 1.2)
grow = g(joint, .07) * step(.3, 1.3, noise(.8) + .6 * step(6, 0, edge))                             # (earth, and green, in the joints)
tone = tone + .035 * broad + .030 * mid + .022 * noise(.5) + .030 * grit - .12 * pit + .10 * dust - .05 * strip * (1 - dust)
dark = (1 - rub) * (1 - oil) * (1 - .42 * g(joint, .035)) * (1 - .30 * g(fine, .030)) * (1 - .24 * g(nets, .030)) * (1 - .50 * g(tar, .03)) * (1 - .16 * grow)
shade = np.clip(.5 * (light / half) ** GAIN * (1 + tone) * dark, 0, 1)

# ---- paint: two figures of eight to learn to slide on, parking by numbers, lines nobody has painted again
paint = np.zeros((PH, PW), 'f4')
def ring(x, z, R, w=.11, k=1.0):
    (x, y), d = [float(v) for v in B.to_ac(x, z)], None; d = abs(np.hypot(a - x, c - y) - R); np.maximum(paint, k * step(w / 2 + .03, w / 2 - .02, d), out=paint)
def line(p, q, w=.11, k=1.0):
    F = field(); p, q = (np.ravel(B.to_ac(*v)) for v in (p, q)); trace(F, [p, q], .4); np.maximum(paint, k * step(w / 2 + .03, w / 2 - .02, F), out=paint)
for x, z in ((7994.3, -1431.6), (8001.8, -1435.3)):
    for R in (4.55, 4.05, 2.55, 2.05): ring(x, z, R, .13, .95)
    ring(x, z, .16, .2, .9)
d4 = np.array([7.0, 15.0]) / math.hypot(7, 15); o4 = np.array([d4[1], -d4[0]])
for i in range(4):
    p = np.array([7990.2, -1459.6]) + o4 * 1.62 * (i - 1.1); q = p + d4 * 15.2; line(p, q, .12, .95)
    for t in (0, 5.0, 10.1, 15.2): m = p + d4 * t; line(m - o4 * .32, m + o4 * .32, .1, .9)
for o in (0, 1.75): p = np.array([7973.6, -1464.2]) + o4 * o; line(p, p + d4 * 14.5, .11, .8)
line((7990.2, -1464.4), (7992.4, -1463.4), .22, .9)
for x, z in ((7980, -1462), (7969.5, -1481), (7961, -1499), (7984.5, -1469)):
    for s in np.arange(-2.4, 2.5, .8): p = np.array([x, z]); line(p + d4 * s - d4 * .12, p + d4 * s + d4 * .12, .1, .6); line(p + o4 * s - o4 * .12, p + o4 * s + o4 * .12, .1, .6)
for k in range(13): p = np.array(B.at(28 + 2.7 * k, 4.2)); q = np.array(B.at(28 + 2.7 * k, 8.8)); line(p, q, .1, .42)                                       # (bays along the verge, nearly gone)
gone = step(-.9, .7, noise(.5) + .7 * noise(.13) + .35 * noise(.05) + .5 * noise(3)); paint = paint * (.22 + .78 * gone) * (1 - .8 * g(joint, .04)) * (1 - .6 * g(fine, .03)) * (1 - .6 * rub) * (1 - patch) * step(0, .6, edge)
# what lies outside the paving is as the ground is
on = step(-.05, .35, edge + .12 * noise(.35)); shade = .5 + (shade - .5) * on

j, i = np.nonzero((grow > .5) & (edge > .15) & (edge < 9) & (r.random((PH, PW)) < .012)); pick = r.permutation(len(j))[:340]
W_ = B.at(a[j[pick], i[pick]], c[j[pick], i[pick]]); json.dump([[round(float(x), 2), round(float(z), 2)] for x, z in W_], open(os.path.join(B.HERE, 'tufts.json'), 'w')); print(len(pick), 'tufts')
BAKE = os.path.join(B.ROOT, 'public', 'data', 'riga', 'bake')
if DRAFT:
    base = np.array([.285, .27, .255])[None, None]; s = shade[..., None]; im = np.where(s < .5, base * (2 * s), base + (np.array([.62, .6, .56]) - base) * (2 * s - 1) * .8); im = im + (np.array([.68, .67, .64]) - im) * paint[..., None]
    im = (np.where(inside[..., None], im, .1) ** (1 / 2.2) * 255).astype('u1'); Image.fromarray(im).save('/tmp/v/apron.png'); sys.exit()
sys.path.insert(0, os.path.join(B.ROOT, 'tools', 'sky')); import pack as skypack
v = {k: skypack.webp((np.clip(x, 0, 1) * 255 + .5).astype('uint8'), q) for k, x, q in (('shade', shade, 72), ('paint', paint, 78))}
head = json.dumps({'pics': [[k, len(b)] for k, b in v.items()], 'pairs': [['apron', 'shade', 'paint']], 'info': None}, separators=(',', ':')).encode()
with open(os.path.join(BAKE, 'between-apron-fine.bin'), 'wb') as f: f.write(struct.pack('<I', len(head)) + head + b''.join(v.values()))
low = lambda x: x.reshape(PH // 2, 2, PW // 2, 2).mean((1, 3)); pic = np.stack([low(shade), low(paint), 0 * low(paint)], -1)
Image.fromarray((np.clip(pic, 0, 1) * 255 + .5).astype('uint8')).save(os.path.join(BAKE, 'between-apron.webp'), quality=78, method=6)
for n in ('between-apron-fine.bin', 'between-apron.webp'): print(n, os.path.getsize(os.path.join(BAKE, n)) // 1024, 'KB')
