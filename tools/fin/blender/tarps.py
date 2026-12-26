"""Tarpaulin hung over a tyre wall, as cloth (Martin, 26 Dec 2026, of the wall outside Ahvenisto's corner after the bridge: "also
blender the barrier material, they blue-black parts are quite wavy in the video"). A sheet a little longer than its wall is laid over
the stacks' tops and let go: it falls against them, folds up in between, is blown about for a second and comes to rest. Then it is
thinned to what a bay may weigh, its normals those of the whole cloth. life.py's units `tarpa` to `tarpd` are four of them.

Nothing here is traced off his recording: the seeds are picked by eye for broad waves, creases on the slant and a hem that hangs
short in places, so the feet of the tyres show."""
import math
import random

import bpy
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree


def stacks(rnd, L, H, gap):
    """The tyre stacks' outline seen from the track, one surface: a bulge a stack, some closer, some further apart, some set back
    a hand, a softer one a tyre; its top a little up and down. Gives (verts, faces) in Blender's frame and front(u, y), top(u)."""
    mid, u = [], -0.7
    while u < L + 0.8: mid.append((u, rnd.uniform(-0.1, 0.03), rnd.uniform(-0.07, 0.03), rnd.uniform(0.3, 0.34))); u += rnd.uniform(*gap)
    def front(u, y):
        best = 0.16
        for m, dv, _, r in mid:
            r += 0.012 * math.cos(2 * math.pi * y / 0.2 + math.pi)
            if abs(u - m) < r: best = max(best, 0.09 + dv + math.sqrt(r * r - (u - m) ** 2))
        return best
    top = lambda u: H + sum(dh * max(0, 1 - abs(u - m) / 0.5) for m, _, dh, _ in mid)
    nu, ny, verts, faces = int((L + 0.6) / 0.055), 20, [], []
    for i in range(nu + 1):
        u = -0.3 + (L + 0.6) * i / nu
        for j in range(ny + 1): y = top(u) * j / ny; verts.append((u, -front(u, min(y, H * 0.97)) + (0.03 if j == ny else 0), y))
        verts += [(u, 0.44, top(u)), (u, 0.44, 0)]
    m = ny + 3
    for i in range(nu):
        for j in range(m - 1): a = i * m + j; faces.append((a, a + m, a + m + 1, a + 1))
    return verts, faces, front, top


def obj(name, verts, faces):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob


def drape(seed, L=4.0, H=1.0, slack=0.1, gap=(0.6, 0.9), wind=1.0, short=((0.9, 0.5, 0.2),), cords=2, nu=68, nv=28, frames=60, tris=860):
    """One sheet, L m long: slack, how much more cloth there is than wall; short: where its hem hangs short, (u, half as wide, by how
    much); cords: how many eyelets are tied back on its front. Gives (points u v y, faces, normals, front)."""
    rnd = random.Random(seed); sc = bpy.context.scene; made = []
    v_, f_, front, top = stacks(rnd, L, H, gap)
    st = obj('stacks', v_, f_); st.modifiers.new('c', 'COLLISION'); st.collision.thickness_outer = 0.012; st.collision.cloth_friction = 12
    gr = obj('floor', [(-3, 3, 0), (L + 3, 3, 0), (L + 3, -3, 0), (-3, -3, 0)], [(0, 3, 2, 1)]); gr.modifiers.new('c', 'COLLISION'); gr.collision.thickness_outer = 0.01
    hem = lambda u: 0.03 + sum(d * math.exp(-((u - c) / w) ** 2) for c, w, d in short) + 0.03 * noise.noise(Vector((u * 1.3, seed, 0)))
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]; amp = math.sqrt(slack) * 0.5
    verts, faces = [], []
    J1, J2 = 3, 11                                  # (rows up the back, over the top; the rest is the front)
    for j in range(nv + 1):
        for i in range(nu + 1):
            u = L * i / nu; hold = min(1, 6 * min(i, nu - i) / nu)
            w = (math.sin(2 * math.pi * u / 0.86 + ph[0]) * 0.55 + math.sin(2 * math.pi * u / 0.49 + ph[1]) * 0.35 + 0.45 * math.sin(2 * math.pi * u / 1.9 + ph[2])) * amp * hold
            nz = 0.03 * noise.noise(Vector((u * 2.1, j * 0.11, seed * 3.7)))
            if j <= J1: verts.append((u, 0.47, H - 0.2 + 0.25 * j / J1))
            elif j <= J2: f = (j - J1) / (J2 - J1); verts.append((u, 0.47 - 0.93 * f, H + 0.05 + abs(w) * 0.6 * (1 - abs(2 * f - 1)) + 0.02 * f))
            else:
                f = (j - J2) / (nv - J2); lean = 0.16 * math.sin(2 * math.pi * u / 2.7 + ph[3]) * f * hold           # (its hem dragged aside: the creases lie on the slant)
                verts.append((u + lean, -(0.46 + 0.05 * f + w * (0.3 + 0.7 * f) + nz), H + 0.07 + (hem(u) - H - 0.07) * f))
    for j in range(nv):
        for i in range(nu): a = j * (nu + 1) + i; faces.append((a, a + 1, a + nu + 2, a + nu + 1))
    sh = obj('sheet', verts, faces); pin = sh.vertex_groups.new(name='pin'); pin.add(list(range((nu + 1) * J1)), 1.0, 'REPLACE')
    for k in range(cords): pin.add([round(J2 + (nv - J2) * rnd.uniform(0.3, 0.75)) * (nu + 1) + round(nu * (k + rnd.uniform(0.25, 0.75)) / cords)], 0.6, 'REPLACE')
    cm = sh.modifiers.new('cloth', 'CLOTH'); s = cm.settings
    s.quality = 5; s.mass = 0.35; s.tension_stiffness = 25; s.compression_stiffness = 12; s.shear_stiffness = 8; s.bending_stiffness = 0.9; s.air_damping = 1.2
    s.vertex_group_mass = 'pin'; s.pin_stiffness = 1
    c = cm.collision_settings; c.collision_quality = 2; c.distance_min = 0.012; c.use_self_collision = False
    bpy.ops.object.effector_add(type='WIND', location=(L / 2, -3, 0.3), rotation=(math.radians(-65), 0, math.radians(rnd.uniform(-35, 35)))); wd = bpy.context.object
    wd.field.strength = 60 * wind; wd.field.noise = 4; wd.field.seed = seed
    bpy.ops.object.effector_add(type='TURBULENCE', location=(L / 2, -0.6, 0.4)); tb = bpy.context.object; tb.field.strength = 45 * wind; tb.field.size = 0.9; tb.field.seed = seed
    cm.point_cache.frame_start = 1; cm.point_cache.frame_end = frames
    for f in range(1, frames + 1):
        if f == int(frames * 0.45): wd.field.strength *= 0.25; tb.field.strength *= 0.3           # (the wind drops)
        sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); whole = bpy.data.meshes.new_from_object(sh.evaluated_get(dg))
    # the whole cloth's normals and how it bends at each point, looked up from the thinned one
    tree = BVHTree.FromPolygons([v.co.copy() for v in whole.vertices], [tuple(p.vertices) for p in whole.polygons])
    vn = [Vector(n.vector) for n in whole.vertex_normals]; near = [[] for _ in vn]
    for e in whole.edges: a, b = e.vertices; near[a].append(b); near[b].append(a)
    def bend(a, reach=3):                           # (over 0 on a ridge, under 0 in a fold, metres over a hand's breadth)
        ring, seen = {a}, {a}
        for _ in range(reach): ring = {b for q in ring for b in near[q]} - seen; seen |= ring
        p, n = whole.vertices[a].co, vn[a]; return -sum((whole.vertices[q].co - p).dot(n) for q in ring) / max(1, len(ring))
    ridge = [bend(a) for a in range(len(vn))]
    lo = bpy.data.objects.new('lo', whole.copy()); sc.collection.objects.link(lo)
    d = lo.modifiers.new('d', 'DECIMATE'); d.ratio = tris / (2 * nu * nv); d.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get(); thin = bpy.data.meshes.new_from_object(lo.evaluated_get(dg))
    flip = -1 if sum(n.z for n in vn[nu * J2 // 2:nu * J2]) < 0 else 1
    def look(p):                                    # -> normal (Blender's frame), bend
        _, n, i, _ = tree.find_nearest(p); q = whole.polygons[i].vertices; w = [1 / (1e-5 + (whole.vertices[a].co - p).length) for a in q]
        return sum((vn[a] * k for a, k in zip(q, w)), Vector()).normalized() * flip, flip * sum(ridge[a] * k for a, k in zip(q, w)) / sum(w)
    pts = [v.co.copy() for v in thin.vertices]; out = ([(p.x, -p.y, max(0.004, p.z)) for p in pts], [tuple(p.vertices)[::flip] for p in thin.polygons], [look(p) for p in pts], front, top)
    sc.frame_set(1)
    for o in (st, gr, sh, wd, tb, lo): bpy.data.objects.remove(o, do_unlink=True)
    return out
