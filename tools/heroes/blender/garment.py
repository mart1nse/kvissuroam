# Clothes: a piece of the base mesh's own body stocking is cut out along smooth lines (`cut`), let out to the cut of the real garment, and dropped
# onto the person by Blender's cloth (`drape`), so its folds are where such a garment has them. What comes back is points, triangles and weights.
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from human import unit

class Cloth:
    """V points, F triangles, W weights of the game's bones"""
    def __init__(s, V, F, W, name='cloth'): s.V, s.F, s.W, s.name = np.asarray(V, float), np.asarray(F, int).reshape(-1, 3), np.asarray(W, float), name
    def copy(s): return Cloth(s.V.copy(), s.F.copy(), s.W.copy(), s.name)
    def normals(s): return normals(s.V, s.F)

def normals(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], n)
    return unit(N)
def used(V, F, *more):
    u, i = np.unique(F, return_inverse=True); return (V[u], i.reshape(-1, 3), *[m[u] for m in more])
def tri(quads): return np.array([t for q in quads for t in ([[q[0], q[1], q[2]], [q[0], q[2], q[3]]] if len(q) == 4 else [q[:3]])], int)

def split4(V, F, W, smooth=True):
    """each triangle in four; the new points a little out along the round of the old ones"""
    E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, i = np.unique(E, axis=0, return_inverse=True); i = i.ravel(); n, m = len(V), len(F); M = (V[u[:, 0]] + V[u[:, 1]]) / 2
    if smooth:
        N = normals(V, F); d = V[u[:, 1]] - V[u[:, 0]]; M = M + ((N[u[:, 0]] * -(d * N[u[:, 0]]).sum(1, keepdims=True) + N[u[:, 1]] * (d * N[u[:, 1]]).sum(1, keepdims=True)) * -1 / 8)
    a, b, c = n + i[:m], n + i[m:2 * m], n + i[2 * m:]
    G = np.concatenate([np.stack(t, 1) for t in ([F[:, 0], a, c], [a, F[:, 1], b], [c, b, F[:, 2]], [a, b, c])]); return np.concatenate([V, M]), G, np.concatenate([W, (W[u[:, 0]] + W[u[:, 1]]) / 2])

def cut(V, F, W, field):
    """keep where field(points) is over 0: the points nearest the line are moved onto it, so the border is smooth and no triangle is a sliver"""
    f = field(V); E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); a, b = E[:, 0], E[:, 1]; x = f[a] * f[b] < 0; a, b = a[x], b[x]
    t = f[a] / (f[a] - f[b]); V = V.copy(); W = W.copy(); f = f.copy(); near = np.where(t < .5, a, b); far = np.where(t < .5, b, a); s = np.minimum(t, 1 - t); order = np.argsort(s); V0, W0, done = V.copy(), W.copy(), set()
    for k in order:
        p, q = int(near[k]), int(far[k])
        if p in done: continue
        done.add(p); V[p] = V0[p] + (V0[q] - V0[p]) * s[k]; W[p] = W0[p] + (W0[q] - W0[p]) * s[k]; f[p] = 0
    keep = (f[F] >= 0).all(1) & (f[F] > 0).any(1); F = F[keep]
    # (what is left on its own, a crumb, goes)
    return used(V, F, W)

def smooth(V, F, n, k=.5, hold=None):
    E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); c = np.bincount(E.ravel(), minlength=len(V))[:, None]; V = V.copy(); free = 1 if hold is None else (1 - hold)[:, None]
    for _ in range(n):
        S = np.zeros_like(V); np.add.at(S, E[:, 0], V[E[:, 1]]); np.add.at(S, E[:, 1], V[E[:, 0]]); V += (S / np.maximum(c, 1) - V) * k * free
    return V
def border(F):
    """the open edges, each as (from, to) along its triangle"""
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); k = np.sort(E, 1); u, i, c = np.unique(k, axis=0, return_inverse=True, return_counts=True); return E[c[i.ravel()] == 1]

def even(V, F, rounds=8, k=.5):
    """an open edge's own line, evened along itself (a neckline, a sleeve's end)"""
    E = np.unique(np.sort(border(F), 1), axis=0); c = np.bincount(E.ravel(), minlength=len(V)); on = c == 2; V = V.copy()
    for r in range(rounds * 2):
        S = np.zeros_like(V); np.add.at(S, E[:, 0], V[E[:, 1]]); np.add.at(S, E[:, 1], V[E[:, 0]]); V[on] += (S[on] / 2 - V[on]) * (k if r % 2 == 0 else -k * .96)
    return V

def fewer(V, F, tris, turn=.012):
    """which triangles of a sheet are enough: its points stay where they are and an open edge is thinned along itself, so a hem stays a hem (meshoptimizer);
    turn: what a turned normal weighs, m"""
    import ctypes as c, meshoptimizer.simplifier as mo
    if len(F) <= tris: return F
    # (asked by its own C name: the package's wrapper hands its sizes over as half as wide as they are)
    f = mo.lib.meshopt_simplifyWithAttributes; p, z = c.c_void_p, c.c_size_t; f.restype = z; f.argtypes = [p, p, z, p, z, z, p, z, p, z, p, z, c.c_float, c.c_uint, p]
    I = np.ascontiguousarray(F, np.uint32).ravel(); d = np.zeros_like(I); P, N = np.ascontiguousarray(V, np.float32), np.ascontiguousarray(normals(V, F), np.float32); w = np.full(3, turn / np.ptp(V, axis=0).max(), np.float32)
    n = f(d.ctypes.data, I.ctypes.data, len(I), P.ctypes.data, len(P), 12, N.ctypes.data, 12, w.ctypes.data, 3, None, tris * 3, 1., 0, None); return d[:n].reshape(-1, 3).astype(int)

def mesh(name, V, F, scene=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(int(q) for q in f) for f in F]); me.update(); o = bpy.data.objects.new(name, me); (scene or bpy.context.scene).collection.objects.link(o); return o
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)

def drape(c, body, rest=None, pin=None, frames=50, stuff=dict(mass=.25, tension=12, shear=6, bending=.4, damping=4), gap=.004, selfc=True, gravity=1., push=0., substeps=6):
    """c: Cloth as it lies on the person now; rest: its own cut (the lengths it wants to have); body: [(V, F)] it falls on; pin: 0 to 1 a point"""
    clear(); sc = bpy.context.scene; sc.gravity = (0, -9.81 * gravity, 0); sc.frame_start, sc.frame_end = 1, frames
    for k, (V, F) in enumerate(body):
        o = mesh(f'body{k}', V, F); o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = gap; o.collision.thickness_inner = .02; o.collision.cloth_friction = 12; o.collision.damping = .6
    o = mesh('cloth', c.V, c.F); o.shape_key_add(name='Basis')
    if rest is not None:
        k = o.shape_key_add(name='rest'); k.data.foreach_set('co', np.asarray(rest, np.float32).ravel()); k.value = 0
    m = o.modifiers.new('cloth', 'CLOTH'); s, q = m.settings, m.collision_settings
    s.quality = substeps; s.mass = stuff['mass']; s.tension_stiffness = s.compression_stiffness = stuff['tension']; s.shear_stiffness = stuff['shear']; s.bending_stiffness = stuff['bending']; s.tension_damping = s.compression_damping = s.shear_damping = stuff['damping']; s.bending_damping = .5; s.air_damping = 2
    if rest is not None: s.rest_shape_key = o.data.shape_keys.key_blocks['rest']
    if pin is not None:
        g = o.vertex_groups.new(name='pin')
        for i in np.nonzero(pin > .001)[0]: g.add([int(i)], float(pin[i]), 'REPLACE')
        s.vertex_group_mass = 'pin'; s.pin_stiffness = 1
    if push: s.use_pressure = True; s.uniform_pressure_force = push
    q.use_collision = True; q.distance_min = gap; q.collision_quality = 3; q.use_self_collision = selfc; q.self_distance_min = .003; q.self_friction = 5
    m.point_cache.frame_start, m.point_cache.frame_end = 1, frames; dg = bpy.context.evaluated_depsgraph_get()
    for f in range(1, frames + 1): sc.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); e.to_mesh_clear(); r = c.copy(); r.V = V.reshape(-1, 3).astype(float); clear(); return r

def tree(V, F): return BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(q) for q in f) for f in F])
def outside(c, V, F, gap=.003, rounds=2):
    """no point of the cloth inside the body: what is goes out along the body's own way there"""
    t = tree(V, F); 
    for _ in range(rounds):
        for i, p in enumerate(c.V):
            q, n, _, d = t.find_nearest(Vector(p))
            if q is None: continue
            o = Vector(p) - q; h = o.dot(n)
            if h < gap and d < .08 and (o - n * h).length < .006 + .7 * abs(h): c.V[i] = np.array(p) + np.array(n) * (gap - h)          # (not what stands past an open edge)
    return c
def near(V, V0, F0, most=.0025):
    """a thinned skin's points back on the skin they stand for: now and then one is thrown far out"""
    t = tree(V0, F0); V = V.copy()
    for i, p in enumerate(V):
        q, _, _, d = t.find_nearest(Vector(p))
        if d > most: V[i] = q
    return V
def carry(V, V0, F0, W0):
    """the weights of the body under each point"""
    t = tree(V0, F0); out = np.zeros((len(V), W0.shape[1]))
    for i, p in enumerate(V):
        q, n, f, d = t.find_nearest(Vector(p)); a, b, c = V0[F0[f]]; v0, v1, v2 = b - a, c - a, np.array(q) - a; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; m = d00 * d11 - d01 * d01 or 1e-12; v, w = (d11 * d20 - d01 * d21) / m, (d00 * d21 - d01 * d20) / m
        out[i] = W0[F0[f][0]] * (1 - v - w) + W0[F0[f][1]] * v + W0[F0[f][2]] * w
    out = np.clip(out, 0, None); return out / out.sum(1, keepdims=True)
