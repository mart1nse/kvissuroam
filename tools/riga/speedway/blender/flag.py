"""The long flag of Latvia over the rows of the two stands by the start line (Martin, 30 Dec 2026, of a still of a meeting: "the logn latvian flag for the grandstands", then
"make sure the flag is in blender anw tih high quality and some small wavy wrinkles"): 33 m of cloth let fall on the seats by Blender's own cloth, so it hangs from
back to back, dips a little over the two ways (it is held taut there) and bridges the gap between the stands; its creases lit once, from where the game's sun stands.

    /tmp/bv/bin/python tools/riga/speedway/blender/flag.py [keep: the cloth as it fell last time, /tmp/flag.npy]        (4 minutes)
      -> public/data/riga/bake/speedway-flag.bin     its shape, a grid: u16 along, u16 across, then x y z of every point, i16 of 2 mm, in stand st3's own frame moved by MID
         public/data/riga/bake/speedway-flag.webp    2048 x 512, the cloth's colours with its creases in them

The stands are as they were under it. A stand that is changed (tall in ../../bikernieki/blender/stands.py, shells in speedstands.py) or moved: `under` below says what the cloth falls on.
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..')); BAKE = os.path.join(ROOT, 'public', 'data', 'riga', 'bake')
PLAN = {t[0]: t[1:] for t in json.load(open(f'{ROOT}/src/world/riga/speedway-plan.json'))['things']}
SLAB, RISE, RUN, HS, FIRST = 1.85, .452, .765, 1.5, .47                # (the tall stand's steps, tools/riga/bikernieki/blender/stands.py)
LONG = (27.33, 26.92)                                                   # (stands st3 and st4 along their fronts)
E0, E1 = 3.0, 11.0                                                      # rows it lies from and to
MID = (-14.6, 7.3, 5.4)                                                 # u, v, y the shape is written round
SUN_AZ, SUN_UP = math.radians(310), math.radians(24)
r = np.random.default_rng(118)

A, B = PLAN['st3'], PLAN['st4']
c, s = math.cos(A[2]), math.sin(A[2]); dx, dz = B[0] - A[0], B[1] - A[1]
OU, OV, TURN = dx * c - dz * s, dx * s + dz * c, B[2] - A[2]             # where st4 stands in st3's frame (u the looker's left, v away from the track)
way = lambda l: l * .2                                                  # (a stand's two ways lie so far from its middle)
U0, U1 = way(LONG[0]) - .72 - 2.0, OU - way(LONG[1]) + .72 + 4.0          # its ends, where Martin drew them (30 Dec 2026: "make the sides shorter of the flag. also the outer row dips,make them more shallow")
DIP = .13                                                               # how far it sinks over a way, under the line of the seats' backs
ga, gb = -LONG[0] / 2, OU + LONG[1] / 2                                   # the gap between the stands
print('cloth', round(U0 - U1, 1), 'm by', round((E1 - E0) * math.hypot(RUN, RISE), 1), 'm; the gap', round(ga - gb, 2), 'm wide,', round(OV, 2), 'm of a step in it')
shift = lambda u: (lambda t: OV * t * t * (3 - 2 * t))(np.clip((ga + .3 - u) / (ga - gb + .6), 0, 1)) + np.where(u < gb, (u - OU) * -TURN, 0)


def under(u, v):
    """How high the steps and seats stand at (u, v)."""
    on2 = u < (ga + gb) / 2; ul = np.where(on2, u - OU, u); vl = v - shift(u); l = np.where(on2, LONG[1], LONG[0])
    k = np.clip(np.floor((vl - SLAB) / RUN), 0, 12); f = vl - SLAB - k * RUN; y = HS + FIRST + RISE * k
    d = np.minimum(abs(ul - way(l)), abs(ul + way(l))); w = d < .66
    h = np.where(w, HS + FIRST + RISE * ((vl - SLAB) / RUN - .43) + .46 - DIP * (1 - (d / .66) ** 2), y)      # (over a way: what holds the cloth up is its own pull, from back to back)
    n = np.round((l * .4 - 1.3) / .5); L = (l * .4 - 1.3) / n; i = np.abs(((ul + way(l) - .65) / L) % 1 - .5)         # (a seat's middle at 0)
    back = (f > .27) & (f < .40) & (i < .45); pan = (f <= .27) & (i < .45)
    h = np.where(~w & back, y + .48 - .10 * np.clip((i - .34) / .11, 0, 1), np.where(~w & pan, y + .12, h))
    return np.where((u < ga) & (u > gb), 0, h)


NU, NV = 540, 118
eu = np.linspace(0, 1, NU); ev = np.linspace(0, 1, NV)
if 'keep' not in sys.argv:
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene

    def grid(name, U, V, Y):
        n, m = U.shape; me = bpy.data.meshes.new(name); me.vertices.add(n * m); me.vertices.foreach_set('co', np.stack([U, -V, Y], -1).astype('f4').ravel())
        a = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)[None]).ravel(); q = np.stack([a, a + 1, a + m + 1, a + m], -1)
        me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel().astype('i4')); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(len(q), dtype='i4') * 4); me.update()
        if me.polygons[0].normal.z < 0: me.flip_normals()
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
    gu, gv = np.linspace(U0 + 1, U1 - 1, 760), np.arange(SLAB + E0 * RUN - 1.8, SLAB + E1 * RUN + 1.0, .055)
    GU, GV = np.meshgrid(gu, gv); seats = grid('seats', GU, GV, under(GU, GV)); m = seats.modifiers.new('c', 'COLLISION'); seats.collision.thickness_outer = .02; seats.collision.cloth_friction = 14
    # the cloth let go a hand over the backs, with some more of it than there is room for
    CU, E = np.meshgrid(U0 + (U1 - U0) * eu, E0 + (E1 - E0) * ev)
    bump = lambda k: gaussian_filter(r.normal(size=(NV, NU)), k)
    w = bump((7, 5)); w /= w.std(); CU2 = CU + .02 * w
    V = SLAB + RUN * E + .35 + shift(CU); Y = HS + FIRST + RISE * E + .62 + .03 * w
    cloth = grid('flag', CU2, V, Y); pin = cloth.vertex_groups.new(name='pin')
    ties = [j * NU + i for j, step_ in ((NV - 1, 46), (0, 71)) for i in list(range(0, NU, step_)) + [NU - 1]]
    pin.add(ties, 1.0, 'REPLACE')
    m = cloth.modifiers.new('cloth', 'CLOTH'); S = m.settings; S.quality = 7; S.mass = .18; S.tension_stiffness = S.compression_stiffness = 18; S.shear_stiffness = 6; S.bending_stiffness = .12
    S.tension_damping = S.compression_damping = 8; S.air_damping = 2.5; S.vertex_group_mass = 'pin'; S.pin_stiffness = .6; S.shrink_min = -.022
    m.collision_settings.collision_quality = 3; m.collision_settings.distance_min = .012; m.collision_settings.use_self_collision = False
    END = 70; m.point_cache.frame_end = END; sc.frame_end = END
    import time
    t0 = time.time()
    for f in range(1, END + 1):
        sc.frame_set(f)
        if f % 10 == 0: print('frame', f, round(time.time() - t0), 's', flush=True)
    me = cloth.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(NU * NV * 3, 'f4'); me.vertices.foreach_get('co', co); np.save('/tmp/flag.npy', co.reshape(NV, NU, 3))
C = np.load('/tmp/flag.npy').astype('f8')
P = np.stack([C[..., 0], -C[..., 1], C[..., 2]], -1)
# (where a seat's corner by the gap caught it, it is stroked flat)
KNOT = (U0 + 15.84) / (U0 - U1) * NU; jj, ii = np.mgrid[0:NV, 0:NU]; knot = np.exp(-(((ii - KNOT) / 9) ** 2 + ((jj - .62 * NV) / 11) ** 2) ** 2)[..., None]
P = P * (1 - knot) + gaussian_filter(P, (7, 7, 0)) * knot
print('over the seats', np.percentile(P[..., 2] - under(P[..., 0], P[..., 1]), (0, 2, 50, 98)).round(3))

# ---- the shape the game draws: each fourth point, evened over its own cell
su, sv = np.linspace(0, NU - 1, 161), np.linspace(0, NV - 1, 30); SV, SU = np.meshgrid(sv, su, indexing='ij')
soft = np.stack([map_coordinates(gaussian_filter(P[..., k], (1.2, 1.2), mode='nearest'), [SV, SU], order=1) for k in range(3)], -1)
with open(f'{BAKE}/speedway-flag.bin', 'wb') as o: o.write(np.array([161, 30], '<u2').tobytes() + np.round((soft - MID) * 500).astype('<i2').tobytes())

# ---- its light: the cloth as it fell, twice as fine, with the creases it was folded by, the small wrinkles a simulation has no points for, and its seams
FU, FV = NU * 3, NV * 3; Q = np.stack([map_coordinates(P[..., k], np.meshgrid(np.linspace(0, NV - 1, FV), np.linspace(0, NU - 1, FU), indexing='ij'), order=3, mode='nearest') for k in range(3)], -1)
du, dv = np.gradient(Q, axis=1), np.gradient(Q, axis=0); nr = np.cross(du, dv); nr /= np.linalg.norm(nr, axis=-1, keepdims=True); nr *= np.sign(nr[..., 2:3])
tu, tv = np.linspace(0, U0 - U1, FU)[None], np.linspace(0, (E1 - E0) * math.hypot(RUN, RISE), FV)[:, None]
n1 = lambda a, b: (lambda x: x / x.std())(gaussian_filter(r.normal(size=(FV, FU)), (b / .02, a / .02), mode='wrap'))        # (noise as long as a along the flag and b across it)
warp = .10 * n1(.8, .5); fold = lambda t, w: np.exp(-((t + warp * .15) / w) ** 2)
wrink = np.abs(np.sin((tu * 2.1 + 3.4 * n1(.9, .35)))) ** .6 * np.clip(.5 + .5 * n1(1.4, .8), 0, 1.6)                    # (short ridges that lean and run into one another)
# small waves some 20 to 40 cm from crest to crest that run up and down the cloth, bend, come and go: what a hundred hands leave in it
gj, gi = np.mgrid[0:FV, 0:FU].astype('f4')
bent = lambda f, a: map_coordinates(f, [gj + a / .02 * n1(.5, .6), gi + a / .02 * n1(.45, .8)], order=1, mode='nearest')
wave = bent(n1(.065, .42), .16) * np.clip(.65 + .4 * n1(1.0, 1.2), .1, 1.6) + .6 * bent(n1(.3, .085), .14) * np.clip(.2 + .6 * n1(.8, 1.4), 0, 1.5)
rel = .013 * wave + .004 * wrink + .0022 * n1(.07, .16) + .0016 * n1(.16, .05)
for k in range(1, 26): rel = rel + .004 * fold(tu - k * 1.55, .018) * (1 if k % 2 else -1)
for k in (1, 2, 3): rel = rel + .004 * fold(tv - k * 1.78, .018) * (1 if k % 2 else -1)
Q += nr * rel[..., None]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
me = bpy.data.meshes.new('f'); me.vertices.add(FU * FV); me.vertices.foreach_set('co', np.stack([Q[..., 0], -Q[..., 1], Q[..., 2]], -1).astype('f4').ravel())
a = (np.arange(FV - 1)[:, None] * FU + np.arange(FU - 1)[None]).ravel(); q = np.stack([a, a + 1, a + FU + 1, a + FU], -1)
me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel().astype('i4')); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(len(q), dtype='i4') * 4); me.update()
uv = np.stack(np.broadcast_arrays(np.linspace(0, 1, FU)[None], np.linspace(0, 1, FV)[:, None]), -1).reshape(-1, 2)
me.uv_layers.new(name='uv').data.foreach_set('uv', uv[q.ravel()].astype('f4').ravel())
if me.polygons[0].normal.z < 0: me.flip_normals()
me.polygons.foreach_set('use_smooth', np.ones(len(q), bool)); me.update()
W, H = 2048, 512
mat = bpy.data.materials.new('m'); mat.use_nodes = True; nt = mat.node_tree; b_ = nt.nodes['Principled BSDF']; b_.inputs['Base Color'].default_value = (.6, .6, .6, 1); b_.inputs['Roughness'].default_value = .9; b_.inputs['Specular IOR Level'].default_value = .1
img = bpy.data.images.new('b', W, H, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; nt.nodes.active = t; me.materials.append(mat)
ob = bpy.data.objects.new('f', me); sc.collection.objects.link(ob); sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 128; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 2
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = .5; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); sc.world = w
sl = bpy.data.lights.new('s', 'SUN'); sl.energy = 3; sl.angle = .1; so = bpy.data.objects.new('s', sl); sc.collection.objects.link(so)
X, Z = math.sin(SUN_AZ), -math.cos(SUN_AZ); so.rotation_euler = Vector((math.cos(SUN_UP) * (X * c - Z * s), -math.cos(SUN_UP) * (X * s + Z * c), math.sin(SUN_UP))).to_track_quat('Z', 'Y').to_euler()
bpy.context.view_layer.objects.active = ob; ob.select_set(True); bpy.ops.object.bake(type='COMBINED', margin=2)
px = np.empty(W * H * 4, 'f4'); img.pixels.foreach_get(px); light = px.reshape(H, W, 4)[..., 0]; light[0], light[-1] = light[1], light[-2]; light[:, 0], light[:, -1] = light[:, 1], light[:, -2]
np.save('/tmp/flag-light.npy', light); print('light', np.percentile(light, (1, 25, 50, 75, 99)).round(3))
g = np.clip(light / gaussian_filter(light, (60, 160), mode='nearest'), .35, 1.7) ** .85                                    # (how the whole lies to the sun is the game's own light)

# ---- its colours: red, white and red as two, one and two; cloth in lengths sewn together, a hem
at = np.linspace(0, 1, H)[:, None] + .0012 * gaussian_filter(r.normal(size=(1, W)), (0, 30)) * 30; edge = lambda x: np.clip((at - x) * H + .5, 0, 1); white = edge(.4) * (1 - edge(.6))
lin = lambda h: ((np.array([h >> 16 & 255, h >> 8 & 255, h & 255]) / 255) ** 2.2)
col = lin(0x8a2b3b) * (1 - white[..., None]) + lin(0xe9e4dc) * white[..., None]
mu, mv = np.linspace(0, U0 - U1, W)[None], np.linspace(0, 7.1, H)[:, None]
seam = np.maximum.reduce([np.exp(-((mu - k * 3.1) / .022) ** 2) for k in range(1, 13)]) * .13; seam = np.maximum(seam, .16 * np.exp(-((at - .4) * H / 1.2) ** 2)); seam = np.maximum(seam, .16 * np.exp(-((at - .6) * H / 1.2) ** 2))
hem = np.where((mv < .07) | (mv > 7.03) | (mu < .07) | (mu > U0 - U1 - .07), .88, 1)
pic = col * (.92 * g * (1 - seam) * hem * (1 + .025 * gaussian_filter(r.normal(size=(H, W)), (20, 30)) * 60))[..., None]
Image.fromarray((np.clip(pic, 0, 1) ** (1 / 2.2) * 255 + .5).astype('uint8')).save(f'{BAKE}/speedway-flag.webp', quality=88, method=6)      # (row 0 its lower edge, column 0 the looker's left)
for n in ('bin', 'webp'): print(n, os.path.getsize(f'{BAKE}/speedway-flag.{n}') // 1024, 'KB')
