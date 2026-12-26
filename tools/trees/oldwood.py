"""The wood of a very old tree, made in Blender (Martin, 26 Dec 2026, of the parks of Helsinki and Hämeenlinna: big old park trees): the stem with
the first metres of its boughs grown into it, roots that stand out of the ground, burls, a hollow with a healed rim. The parts are laid as plain
tubes and balls, melted into one body by Blender's voxel remesh, roughened, hollowed out, and thinned to what a game can draw; the light in its
corners is asked of the fine body, so the thin one is lit as that one. Its bark is the picture its kind has (bark.py), folded round it to and fro.
crown.py calls it for the kinds that say `old`."""
import math
import numpy as np
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

TAU = 2 * math.pi


def tube(p, r, sides=14):
    """A closed tube along p: corners and triangles."""
    p = np.asarray(p, float); r = np.asarray(r, float); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
    ref = np.where(np.abs(d[:, 1:2]) > 0.9, [[1.0, 0, 0]], [[0, 1.0, 0]]); u = np.cross(ref, d); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(d, u); a = np.arange(sides) / sides * TAU
    v = (p[:, None] + (u[:, None] * np.cos(a)[None, :, None] + w[:, None] * np.sin(a)[None, :, None]) * r[:, None, None]).reshape(-1, 3); n = len(p); f = []
    for i in range(n - 1):
        for j in range(sides): q, k = i * sides + j, i * sides + (j + 1) % sides; f += [(q, k, q + sides), (k, k + sides, q + sides)]
    v = np.vstack([v, p[0] - d[0] * r[0] * 0.5, p[-1] + d[-1] * r[-1] * 0.7]); a0, a1 = n * sides, n * sides + 1
    for j in range(sides): k = (j + 1) % sides; f += [(a0, k, j), (a1, (n - 1) * sides + j, (n - 1) * sides + k)]
    return v, f


def ball(at, r, squash=(1, 1, 1), axes=None):
    m = bmesh.new(); bmesh.ops.create_icosphere(m, subdivisions=3, radius=1); v = np.array([x.co[:] for x in m.verts]) * np.array(squash) * r; f = [tuple(q.index for q in t.verts) for t in m.faces]; m.free()
    if axes is not None: v = v @ np.asarray(axes)
    return v + at, f


def body(parts, name):
    V, F, n = [], [], 0
    for v, f in parts: V.append(v); F += [tuple(int(k) + n for k in t) for t in f]; n += len(v)
    me = bpy.data.meshes.new(name); me.from_pydata(np.vstack(V).tolist(), [], F); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def solid(o, mods):
    """The object with those modifiers worked out: a new mesh in its place."""
    for kind, args in mods:
        m = o.modifiers.new(kind, kind)
        for k, v in args.items(): setattr(m, k, v)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me
    return o


def read(o):
    me = o.data; me.calc_loop_triangles(); n = len(me.vertices); v = np.zeros(n * 3); me.vertices.foreach_get('co', v); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', t)
    return v.reshape(-1, 3), t.reshape(-1, 3)


def swell(v, rng, waves):
    """A slow roughness of a few sizes: (metres long, metres high) each, the same along the grain half as quick."""
    out = np.zeros(len(v))
    for long, high in waves:
        for _ in range(5): d = rng.normal(size=3); d /= np.linalg.norm(d); d[1] *= 0.5; out += np.sin(v @ d * TAU / long + rng.uniform(0, TAU)) * high / 2.2
    return out


def old_wood(c, limbs, lite, seed):
    """c: the kind's figures (crown.py), `old` among them: roots, burls, hollow (height, half width, half height, way round), foot (a cleft at the ground).
    limbs: crown.py's (places, half widths, sides), the stem first. -> the body's corners, triangles, normals, bark places, moss, light; and the limbs that
    are left to draw as they were, begun where the body ends."""
    bpy.ops.wm.read_factory_settings(use_empty=True); rng = np.random.default_rng(seed); o = c['old']; H = c['H']
    sp, sr = np.asarray(limbs[0][0], float), np.asarray(limbs[0][1], float); at = lambda y: np.array([np.interp(y, sp[:, 1], sp[:, 0]), y, np.interp(y, sp[:, 1], sp[:, 2])]); wide = lambda y: float(np.interp(y, sp[:, 1], sr))
    top = o['top']; ys = np.concatenate([[-0.35, 0.0, 0.35, 0.8], np.arange(1.4, top, 0.6), [top]]); lines, parts = [], []
    girth = np.array([wide(max(y, 0.8)) * (1 + 0.22 * math.exp(-max(y, 0) / 0.45)) for y in ys]); stem = (np.array([at(max(y, 0)) + (0, min(y, 0), 0) for y in ys]), girth); parts.append(tube(*stem, 20)); lines.append(stem)
    # the boughs that leave the stem below its top: their first metres are of the body
    rest = [None]; keep = 0.075; boughs = 1
    for p, r, sides in limbs[1:]:
        p, r = np.asarray(p, float), np.asarray(r, float); n = len(p)
        if r[1] < keep or p[0][1] > top - 0.2 or np.hypot(*(p[0] - at(p[0][1]))[[0, 2]]) > 0.6: rest.append((p, r, sides)); continue
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); end = next((i for i in range(1, n) if r[i] < keep * 0.9 or run[i] > o.get('bough', 3.0)), n - 1)
        q, w = p[:end + 1].copy(), r[:end + 1].copy(); w[0] = min(w[0] * 1.25, wide(p[0][1]) * 0.85)
        if len(q) == 2: q = np.array([q[0], (q[0] + q[1]) / 2, q[1]]); w = np.array([w[0], w[:2].mean(), w[1]])
        parts.append(tube(q, w * 1.03, 12)); lines.append((q, w)); boughs = len(lines)
        if end < n - 1: rest.append((p[end - 0:], r[end:], max(sides, 5 if not lite else 4)))
    rest[0] = (np.vstack([at(top - 0.12), sp[sp[:, 1] > top]]), np.concatenate([[wide(top)], sr[sp[:, 1] > top]]), limbs[0][2]) if (sp[:, 1] > top).any() else None
    # the roots: out of the stem at knee to breast height, down its foot and a little way over the ground, each its own size
    # (over each root a rib goes up the stem, as an old lime's or oak's foot is fluted)
    way = lambda a: np.array([math.cos(a), 0, math.sin(a)]); k = o['roots']; turn = rng.uniform(0, TAU); R0 = wide(0.8)
    for j in range(k):
        az = turn + (j + rng.uniform(-0.28, 0.28)) / k * TAU; big = rng.uniform(0.65, 1.15); reach = R0 + rng.uniform(0.35, 1.0) * o['reach'] * big; out = lambda a, d, y: np.array([math.cos(a) * d, y, math.sin(a) * d]) + at(0) * (1, 0, 1)
        bend = rng.uniform(-0.5, 0.5); h = rng.uniform(0.75, 1.5) * big
        q = np.array([out(az, R0 * 0.62, h), out(az, R0 * 0.92, h * 0.50), out(az + bend * 0.1, R0 * 1.25, h * 0.20), out(az + bend * 0.35, (R0 * 1.3 + reach) / 2 + 0.1, 0.07), out(az + bend * 0.7, reach, -0.02), out(az + bend, reach + 0.35, -0.20)])
        up = rng.uniform(1.6, 3.4) * big; rib = np.array([at(y) + way(az + bend * 0.1 * y) * wide(max(y, 0.8)) * 0.86 for y in np.linspace(h * 0.5, up, 5)]); parts.append(tube(rib, np.array([0.17, 0.155, 0.13, 0.10, 0.05]) * big * (R0 / 0.55), 8))
        w = np.array([0.10, 0.19, 0.20, 0.15, 0.10, 0.05]) * big * (R0 / 0.55); parts.append(tube(q, w, 10)); lines.append((q, w))
    frame = lambda a: np.array([way(a), [0, 1, 0], way(a + math.pi / 2)])
    for j in range(o['burls']):
        y = rng.uniform(0.7, top - 0.5); a = rng.uniform(0, TAU); s = rng.uniform(0.13, 0.30) * (R0 / 0.5); parts.append(ball(at(y) + way(a) * wide(y) * 0.88, s * 1.25, (0.62, rng.uniform(1.0, 1.9), 1.0), frame(a)))
    for y, a, w, long in o.get('snags', []):                     # (what is left of a bough that broke off: a stump that thins a little and ends ragged)
        m = at(y) + way(a) * wide(y) * 0.6; d = way(a) + np.array([0, 0.55, 0]); d /= np.linalg.norm(d); t = np.array([0, 0.35, 0.7, 1.0])[:, None]; parts.append(tube(m + d * t * (long + wide(y) * 0.4), np.array([1.35, 1.05, 0.95, 0.72]) * w, 10))
        e = m + d * (long + wide(y) * 0.4); [parts.append(tube(np.array([e - d * 0.1, e + d * rng.uniform(0.10, 0.30) + rng.normal(0, 0.03, 3)]) + rng.normal(0, w * 0.35, 3), np.array([0.05, 0.02]), 6)) for _ in range(3)]
    holes = []
    for y, hw, hh, a in o.get('holes', []):                   # (a hollow and the lip the tree has grown round it)
        m = at(y) + way(a) * wide(max(y, 0.8)) * 1.0; ring = np.arange(13) / 12 * TAU; e = way(a + math.pi / 2)
        q = m + np.cos(ring)[:, None] * e * hw * 1.45 + np.sin(ring)[:, None] * np.array([0, 1.0, 0]) * hh * 1.35 - way(a) * 0.05
        if y > 0.9: parts.append(tube(q, np.full(13, hw * 0.62), 8))
        holes.append(ball(m - way(a) * 0.10, 1.0, (wide(max(y, 0.8)) * 0.85, hh, hw), frame(a)))
    b = solid(body(parts, 'wood'), [('REMESH', dict(mode='VOXEL', voxel_size=0.045, use_smooth_shade=True)), ('SMOOTH', dict(factor=0.5, iterations=6))])
    v, f = read(b); n = np.zeros(len(v) * 3); b.data.vertices.foreach_get('normal', n); v = v + n.reshape(-1, 3) * swell(v, rng, [(1.5, 0.060), (0.6, 0.028), (0.24, 0.009)])[:, None]; b.data.vertices.foreach_set('co', v.ravel()); b.data.update()
    if holes:
        cut = body(holes, 'holes'); b = solid(b, [('BOOLEAN', dict(object=cut, operation='DIFFERENCE', solver='EXACT'))]); b = solid(b, [('REMESH', dict(mode='VOXEL', voxel_size=0.04, use_smooth_shade=True)), ('SMOOTH', dict(factor=0.5, iterations=2))])
    fine, tris = read(b); tree = BVHTree.FromPolygons(fine.tolist(), tris.tolist()); nf = np.zeros(len(fine) * 3); b.data.vertices.foreach_get('normal', nf); nf = nf.reshape(-1, 3)
    want = o['tris'][1 if lite else 0]; thin = solid(b, [('DECIMATE', dict(ratio=min(1.0, want / len(tris)), use_collapse_triangulate=True))]); v, f = read(thin)
    under = (v[f][:, :, 1] < -0.22).all(1); f = f[~under]                                       # (what is under the ground for good)
    # each corner's normal and light from the fine body
    from scipy.spatial import cKDTree
    near = cKDTree(fine).query(v)[1]; n = nf[near]; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
    dirs = []
    for i in range(40): y = 1 - (i + 0.5) / 40 * 1.15; r = math.sqrt(max(0, 1 - y * y)); a = i * 2.39996; dirs.append((r * math.cos(a), y, r * math.sin(a)))
    dirs = np.array(dirs); sky = np.zeros(len(v)); side = np.zeros((len(v), 5)); five = np.array([(1, .3, 0), (-1, .3, 0), (0, .3, 1), (0, .3, -1), (0, 1, 0)]); five = five / np.linalg.norm(five, axis=1)[:, None]
    def free(p, d, far): return tree.ray_cast(Vector(p), Vector(d), far)[0] is None and not (d[1] < 0 and p[1] + d[1] * far < 0)
    for i in range(len(v)):
        p = v[i] + n[i] * 0.05; w = np.clip(dirs @ n[i], 0, 1) ; s = [w[k] * (free(p, dirs[k], 1.6)) for k in range(40) if w[k] > 0.02]; sky[i] = sum(s) / max(1e-6, w[w > 0.02].sum())
        for k in range(5): side[i, k] = np.mean([free(p + n[i] * 0.02, five[k] + e, 1.4) for e in (rng.normal(0, 0.22, (5, 3)))])
    # which line each triangle's bark runs along (the stem with its roots, or a bough), and the bark's place on it: round it to and fro, up it as far as it has come
    segs = []
    for li, (p, r) in enumerate(lines):
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        for i in range(len(p) - 1): segs.append((li if li < boughs else 0, p[i], p[i + 1], r[i], r[i + 1], run[i]))
    def onto(x, s): _, a, b2, r0, r1, _ = s; d = b2 - a; t = np.clip(((x - a) @ d) / (d @ d), 0, 1); return t, np.linalg.norm(x - a - t[:, None] * d, axis=1) - (r0 + (r1 - r0) * t)
    # (told corner by corner and evened over the neighbours, so a bough's bark begins along one line round its foot, not triangle by triangle)
    far = np.full((len(v), boughs), 9.0)
    for s in segs: far[:, s[0]] = np.minimum(far[:, s[0]], onto(v, s)[1] + (0.0 if s[0] == 0 else 0.05))
    for _ in range(4):
        m_, k_ = np.zeros_like(far), np.zeros(len(v))
        for a, b2 in ((0, 1), (1, 2), (2, 0)): np.add.at(m_, f[:, a], far[f[:, b2]]); np.add.at(k_, f[:, a], 1); np.add.at(m_, f[:, b2], far[f[:, a]]); np.add.at(k_, f[:, b2], 1)
        far = 0.4 * far + 0.6 * m_ / np.maximum(k_, 1)[:, None]
    who = far[f].mean(1).argmin(1)
    # (the bark goes round a stem three times and a bough once, and meets itself: a triangle over a seam is cut in two there, or it would show the picture's edge)
    fold = np.array([max(1, round(TAU * float(np.median(r)) / 1.15)) for _, r in lines]); A = np.hstack([v, n, sky[:, None], side]); out = {}; V2, F2 = [], []
    def lay(i, li, near_):
        x = v[i]
        if li == 0:                                             # the stem: round its own middle, up it by the height; over a root it goes on outwards, as the bark there does
            q = x - at(max(x[1], 0)); a = math.atan2(q[2], q[0]) / TAU * fold[0]; up = x[1] - max(0.0, math.hypot(q[0], q[2]) - 1.25 * wide(max(x[1], 0.8)))
        else:
            _, s, t = min(((abs(dd[0]), s, float(t[0])) for s in segs if s[0] == li for t, dd in [onto(v[i:i + 1], s)]), key=lambda g: g[0])
            d = s[2] - s[1]; L = np.linalg.norm(d); p = lines[li][0]; whole = p[-1] - p[0]; ref = np.array([1.0, 0, 0]) if abs(whole[1]) > 0.7 * np.linalg.norm(whole) else np.array([0, 1.0, 0]); d = d / L; u = np.cross(ref, d); u /= np.linalg.norm(u); w = np.cross(d, u); q = x - s[1]
            a = math.atan2(q @ w, q @ u) / TAU * fold[li]; up = s[5] + t * L
        a += round((near_ - a) / fold[li]) * fold[li] if near_ is not None else 0
        return a, up / 2.30 + li * 0.37 % 1
    def put(row):
        key = tuple(np.rint(row * 2000).astype(int))
        if key not in out: out[key] = len(V2); V2.append(row)
        return out[key]
    for t, li in zip(f, who):
        rows, first = [], None
        for i in t: u, w = lay(int(i), int(li), first); first = u if first is None else first; rows.append(np.concatenate([A[i], [u, w]]))
        us = [r[-2] for r in rows]; lo = math.floor(min(us) + 1e-6)
        while lo < max(us) - 1e-6:                            # (the part of it that lies in each turn of the bark)
            poly = rows
            for edge, sign in ((lo, 1), (lo + 1, -1)):
                q = []
                for k in range(len(poly)):
                    a_, b_ = poly[k], poly[(k + 1) % len(poly)]; da, db = (a_[-2] - edge) * sign, (b_[-2] - edge) * sign
                    if da >= 0: q.append(a_)
                    if da * db < 0: q.append(a_ + (b_ - a_) * (da / (da - db)))
                poly = q
                if not poly: break
            if len(poly) > 2:
                ids = []
                for r in poly: r = r.copy(); r[-2] = np.clip(r[-2] - lo, 0, 1); ids.append(put(r))
                F2 += [(ids[0], ids[k], ids[k + 1]) for k in range(1, len(ids) - 1) if len({ids[0], ids[k], ids[k + 1]}) == 3]
            lo += 1
    V2 = np.array(V2); N2 = V2[:, 3:6]; sky, side, U2 = V2[:, 6], V2[:, 7:12], V2[:, 12:].copy(); V2 = V2[:, :3]; U2[:, 1] -= math.floor(U2[:, 1].min())
    # moss at the foot and on what lies level, lichen in patches up the stem
    patch = swell(V2, rng, [(1.6, 0.5), (0.7, 0.35)]); moss = np.clip(0.95 - V2[:, 1] / 1.3, 0, 1) * 0.8 + np.clip(N2[:, 1] - 0.25, 0, 1) * 0.9 + np.clip(patch + 0.10, 0, 1) * 0.60
    print('old wood', c['H'], 'm,', len(V2), 'corners', len(F2), 'triangles, of', len(tris), 'fine', flush=True)
    return dict(V=V2, F=np.array(F2), N=N2, UV=U2, moss=np.clip(moss, 0, 1), sky=sky, side=side), [x for x in rest if x is not None]
