# Hair as it is made for a figure: every lock is grown from the scalp as a line that falls over the head and the shoulders (`grow`), and laid out as a
# thin tube (`tubes`), some hundreds of them. The game never sees those: `hull` puts one skin round them all, and the texture takes the locks' colour,
# light and shade from what a look through that skin meets (bake.py).
import bpy, numpy as np
from scipy.spatial import cKDTree
import garment as G
from human import unit, rot

class Skin:
    """how near a point is to the person's skin, and which way is out"""
    def __init__(s, V, F):
        for _ in range(1): V, F, _w = G.split4(V, F, np.zeros((len(V), 1)))
        s.V, s.F, s.N = V, F, G.normals(V, F); s.t = cKDTree(V)
    def out(s, P):
        d, i = s.t.query(P, workers=4); return ((P - s.V[i]) * s.N[i]).sum(1), s.N[i], i

def head_skin(h, low=0.):
    """the head's own skin without what is inside it"""
    F = G.tri([h.F[i] for i in h.faces('body')]); w = h.bone('head', 'neck'); F = F[(w[F] > .5).all(1) & (h.V[F][:, :, 1].min(1) > h.J['neck'][1] + low)]; return h.V, F

def hairline(h, V, front=.066, temple=.04, ear=-.012, back=-.085, nape=None):
    """over 0 where hair grows on the head"""
    e = h.J['eyeR']; k = h.headk; z = V[:, 2] - e[2]; y = V[:, 1] - e[1]
    line = np.interp(z, np.array([-.03, .015, .045, .075, .1, .13, .19]) * k, np.array([front, front - .008, temple, ear + .012, ear, (ear + back) / 2 - .01, back]) * k); r = y - line
    # (round the ear, none on it)
    a = np.array([.076 * k, e[1] - .012 * k, e[2] + .098 * k]); q = np.abs(V[:, 0:1]); d = np.linalg.norm((np.concatenate([q, V[:, 1:]], 1) - a) / np.array([.05, .036, .024]) / k, axis=1); return np.where(d < 1, -.01, r)

def roots(V, F, field, n, seed=1):
    r = np.random.default_rng(seed); T = V[F]; a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); f = r.choice(len(F), n * 8, p=a / a.sum()); u = r.random((n * 8, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u)
    P = T[f, 0] + (T[f, 1] - T[f, 0]) * u[:, :1] + (T[f, 2] - T[f, 0]) * u[:, 1:]; N = unit(np.cross(T[f, 1] - T[f, 0], T[f, 2] - T[f, 0])); ok = field(P) > 0; P, N = P[ok], N[ok]
    # (evenly: a new root keeps off the ones before it)
    keep = []; t = np.zeros((0, 3)); lim = np.sqrt((a[(field(V)[F] > 0).all(1)].sum() / 2) / n) * .75
    for i in range(len(P)):
        if len(keep) >= n: break
        if not len(keep) or ((t - P[i]) ** 2).sum(1).min() > lim ** 2: keep.append(i); t = np.concatenate([t, P[i:i + 1]])
    return P[keep], N[keep]

def grow(P, N, skin, length, comb, points=22, lift=.6, fall=.35, stiff=.75, gap=(.004, .018), press=1., keep=None, seed=3):
    """lines of `points` points from each root: they set out along the skin's own way (`lift`) and the comb's, and gravity takes over (`fall` a step)"""
    r = np.random.default_rng(seed); n = len(P); L = np.broadcast_to(length, n) * r.uniform(.82, 1.08, n); seg = (L / (points - 1))[:, None]; C = np.zeros((n, points, 3)); C[:, 0] = P; d = unit(N * lift + comb(P, N)); g = r.uniform(*gap, n); p = P.copy()
    for k in range(1, points):
        d = unit(d * stiff + comb(p, N) * (1 - stiff) * .5 + np.array([0, -1, 0]) * fall * (1 - stiff) * 4 * min(1, k / 4)); p = p + d * seg
        for _ in range(2):
            o, m, i = skin.out(p); want = g * min(1, k / 3); near = o < .06; push = np.where(near, np.maximum(want - o, 0), 0); p = p + m * push[:, None]
        if press < 1: o, m, i = skin.out(p); p = p - m * (np.maximum(o - want, 0) * (1 - press) * (o < .08))[:, None]
        if keep is not None: p = keep(p)
        d = unit(d * .5 + (p - C[:, k - 1]) / np.maximum(np.linalg.norm(p - C[:, k - 1], axis=1, keepdims=True), 1e-9) * .5); C[:, k] = p
    return C

def frames(C):
    T = unit(np.gradient(C, axis=1)); a = np.zeros_like(T); a[..., 1] = 1; s = unit(np.cross(T, np.where(np.abs(T[..., 1:2]) > .95, [[[1., 0, 0]]], a))); return T, s, np.cross(s, T)
def finer(C, m):
    """the same lines with m points, smooth"""
    from scipy.interpolate import CubicSpline
    t = np.linspace(0, 1, C.shape[1]); return CubicSpline(t, C, axis=1)(np.linspace(0, 1, m))
def curl(C, r=.009, turns=None, pitch=.035, m=90, seed=5, grow_in=.12):
    """each line wound into a ringlet"""
    q = np.random.default_rng(seed); D = finer(C, m); l = np.concatenate([np.zeros((len(D), 1)), np.cumsum(np.linalg.norm(np.diff(D, axis=1), axis=2), axis=1)], 1); T, a, b = frames(D); T, a, b = (G_ for G_ in (T, a, b)); ph = q.uniform(0, 6.283, (len(D), 1)) + l / pitch * 6.283 * q.uniform(.8, 1.25, (len(D), 1)) * q.choice([-1, 1], (len(D), 1)); R = r * q.uniform(.6, 1.3, (len(D), 1)) * np.clip(np.linspace(0, 1, m) / grow_in, 0, 1)
    return D + a * (np.cos(ph) * R)[..., None] + b * (np.sin(ph) * R)[..., None]
def tubes(C, r, sides=5, tip=.25, flat=1., seed=7, vary=.25):
    """points, triangles, and for each point which lock it is of, how far along it lies, and where round it"""
    q = np.random.default_rng(seed); n, m = C.shape[:2]; T, a, b = frames(C); t = np.linspace(0, 1, m); R = np.broadcast_to(r, n)[:, None] * q.uniform(1 - vary, 1 + vary, (n, 1)) * np.interp(t, [0, .08, .6, 1], [.7, 1, .95, tip])[None]
    an = np.arange(sides) * 2 * np.pi / sides; P = C[:, :, None] + a[:, :, None] * (np.cos(an)[None, None] * R[..., None])[..., None] + b[:, :, None] * (np.sin(an)[None, None] * R[..., None] * flat)[..., None]
    i, j, k = np.meshgrid(np.arange(n), np.arange(m - 1), np.arange(sides), indexing='ij'); at = lambda i, j, k: (i * m + j) * sides + k % sides; A, B, Cc, D = at(i, j, k), at(i, j + 1, k), at(i, j + 1, k + 1), at(i, j, k + 1); F = np.concatenate([np.stack([A, B, Cc], -1).reshape(-1, 3), np.stack([A, Cc, D], -1).reshape(-1, 3)])
    info = np.stack(np.broadcast_arrays(np.arange(n)[:, None, None], t[None, :, None], an[None, None] / 6.2832), -1).reshape(-1, 3).astype(float); V = P.reshape(-1, 3)
    if np.sum(G.normals(V, F)[:sides * m] * (V[:sides * m] - np.repeat(C[0], sides, 0))) < 0: F = F[:, ::-1]
    return V, F, info

def hull(parts, voxel=.008, smooth=6, tris=1800, shrink=0.):
    """one closed skin round all of it (Blender's voxel remesh), evened and thinned"""
    G.clear(); V, F, n = [], [], 0
    for v, f in parts: V.append(v); F.append(np.asarray(f) + n); n += len(v)
    o = G.mesh('h', np.concatenate(V), np.concatenate(F)); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m.adaptivity = 0
    s = o.modifiers.new('s', 'SMOOTH'); s.iterations = smooth; s.factor = .5
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); me.calc_loop_triangles(); V, F = read(me); e.to_mesh_clear()
    # (only the outer skin: what is shut in inside goes)
    lab = pieces(F, len(V)); big = np.bincount(lab[F[:, 0]]).argmax(); V, F = G.used(V, F[lab[F[:, 0]] == big]); return thin(V, F, tris)
def read(me):
    V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); F = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', F); return V.reshape(-1, 3).astype(float), F.reshape(-1, 3)
def pieces(F, n):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    return connected_components(coo_matrix((np.ones(len(F) * 2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), shape=(n, n)), directed=False)[1]
def thin(V, F, tris, hold=None, factor=.8):
    """fewer triangles by Blender's own collapse; hold: 0 to 1 a point, where they are to stay"""
    if len(F) <= tris: return V, F
    G.clear(); o = G.mesh('d', V, F); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / len(F); m.use_collapse_triangulate = True
    if hold is not None:
        g = o.vertex_groups.new(name='h')
        for i in np.nonzero(hold > .01)[0]: g.add([int(i)], float(hold[i]), 'REPLACE')
        m.vertex_group = 'h'; m.invert_vertex_group = True; m.vertex_group_factor = factor
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); me.calc_loop_triangles(); r = read(me); e.to_mesh_clear(); G.clear(); return r
