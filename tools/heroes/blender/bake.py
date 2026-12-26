# From the fine pieces to what the game draws: each piece thinned, its triangles laid flat on one picture, and in every texel of that picture what a
# look straight in meets of the fine piece: its colour, how open it lies to the sky, and the light its folds or strands would take.
import numpy as np, trimesh, xatlas
from scipy.spatial import cKDTree
from PIL import Image
import garment as G, hair as H
from human import unit

class Piece:
    """fine: (V, F) as modelled; low: (V, F) as drawn; paint(field) -> colours 0 to 1 (as the screen shows them); W: weights a drawn point (points, bones);
    far: how far in and out of the drawn skin the fine one is looked for; dense: how sharp beside the other pieces; also: what the fine points carry (points, n);
    plain: what the others see of it in place of the fine one (hair); keep: nothing of it is left out for being hidden; even: how often its shade is evened over its neighbours"""
    def __init__(s, name, fine, low, paint, W, dense=1., far=.02, also=None, soft=.25, ao=1., relief=.5, plain=None, keep=False, even=0):
        s.name, s.V, s.F, s.lV, s.lF, s.paint, s.W, s.dense, s.far, s.also, s.soft, s.ao, s.relief, s.plain, s.keep, s.even = name, *fine, *low, paint, W, dense, far, also, soft, ao, relief, plain, keep, even

def openness(P, N, mesh, rays=48, far=.3, seed=2, hard=False):
    """0 to 1: how much of the sky over each point nothing near covers"""
    r = np.random.default_rng(seed); n = len(P); a = r.random((rays, 2)); z = np.sqrt(1 - a[:, 0]); q = np.sqrt(a[:, 0]); D = np.stack([q * np.cos(6.2832 * a[:, 1]), q * np.sin(6.2832 * a[:, 1]), z], 1); s = np.zeros(n)
    t = unit(np.cross(N, np.where(np.abs(N[:, 1:2]) > .9, [[1., 0, 0]], [[0, 1., 0]]))); b = np.cross(N, t); O = P + N * .0012; tree = mesh.ray._scene if hasattr(mesh.ray, '_scene') else None
    for d in D:
        w = t * d[0] + b * d[1] + N * d[2]; h = first(mesh, O, w, far); s += np.where(np.isfinite(h), 0 if hard else np.clip(h / far, 0, 1) ** .7, 1)
    return s / rays
def first(mesh, O, D, far=np.inf):
    """how far each look goes until it meets the mesh"""
    e = scene(mesh); return np.where((d := e.run(O.astype(np.float32), D.astype(np.float32), np.full(len(O), min(far, 1e6), np.float32), query='DISTANCE')) >= far * .9999, np.inf, d)
def hits(mesh, O, D, far):
    e = scene(mesh); r = e.run(O.astype(np.float32), D.astype(np.float32), np.full(len(O), far, np.float32), output=1); return r['tfar'], r['primID'].astype(np.int64), r['u'], r['v']
_scenes = {}
def scene(m):
    if id(m) not in _scenes:
        from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
        sc = rs.EmbreeScene(); TriangleMesh(sc, np.asarray(m.vertices, np.float32)[np.asarray(m.faces)].reshape(-1, 3, 3)); _scenes[id(m)] = (sc, m)
    return _scenes[id(m)][0]

def tri_mesh(V, F): return trimesh.Trimesh(V, F, process=False, validate=False)
def raster(uv, F, size):
    """which triangle lies over each texel, and where in it"""
    ids = np.full((size, size), -1, np.int32); bc = np.zeros((size, size, 3), np.float32); P = uv * size
    for f, (a, b, c) in enumerate(P[F]):
        lo = np.maximum(np.floor(np.minimum(np.minimum(a, b), c) - 1).astype(int), 0); hi = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c) + 1).astype(int), size - 1)
        if (hi < lo).any(): continue
        x, y = np.meshgrid(np.arange(lo[0], hi[0] + 1) + .5, np.arange(lo[1], hi[1] + 1) + .5); d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9: continue
        v = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / d; w = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / d; u = 1 - v - w; e = -.75 / max(np.sqrt(abs(d)), 1); m = np.minimum(np.minimum(u, v), w); old = bc[lo[1]:hi[1] + 1, lo[0]:hi[0] + 1]; oi = ids[lo[1]:hi[1] + 1, lo[0]:hi[0] + 1]
        ok = (m > e) & ((oi < 0) | (m > old.min(2))); oi[ok] = f; old[ok] = np.stack([u, v, w], -1)[ok]
    return ids, bc

def seen(pieces, body=None, rays=64, least=.03):
    """what nothing outside can see goes: the scalp under the hair, the ribs under a shirt (a ring round what is seen stays, for the limbs move)"""
    whole = tri_mesh(*stack([(p.lV, p.lF) for p in pieces if p.name != 'x'])); 
    for p in pieces:
        if p.keep: continue
        N = G.normals(p.lV, p.lF); T = p.lV[p.lF]; n = unit(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); o = np.max([openness(T @ np.array(b), n, whole, rays, far=2., hard=True) for b in ([1 / 3] * 3, [.8, .1, .1], [.1, .8, .1], [.1, .1, .8])], 0); on = o > least; v = np.zeros(len(p.lV), bool)
        for _ in range(1): v[:] = False; v[p.lF[on]] = True; on = v[p.lF].any(1)
        if not on.all(): p.lV, p.lF, p.W = G.used(p.lV, p.lF[on], p.W)
def lay(pieces, size, pad=3):
    """all pieces' triangles flat on one sheet: for each piece (which old point each new one is, triangles, places)"""
    at = xatlas.Atlas()
    for p in pieces: at.add_mesh((p.lV * p.dense).astype(np.float32), p.lF.astype(np.uint32), G.normals(p.lV, p.lF).astype(np.float32))
    c, k = xatlas.ChartOptions(), xatlas.PackOptions(); c.max_cost = 14; c.normal_deviation_weight = .9; c.normal_seam_weight = .5; c.max_iterations = 3; k.padding = pad; k.bilinear = True; k.rotate_charts = True
    # (charts once, packed again and again: the scale at which everything lies on one sheet)
    k.texels_per_unit = 100; at.generate(c, k); charts = [at[i] for i in range(len(pieces))]; best = None; scale = [np.sqrt(area(p.lV[m], f) / max(area(np.c_[uv * [at.width, at.height], uv[:, 0] * 0], f), 1e-9)) for p, (m, f, uv) in zip(pieces, charts)]; flat = [uv * [at.width, at.height] * s for (m, f, uv), s in zip(charts, scale)]; lo, hi = 0., 3000.
    for t in range(9):
        q = (lo + hi) / 2; bt = xatlas.Atlas(); k.texels_per_unit = 1; k.bruteForce = False
        for p, (m, f, uv), u in zip(pieces, charts, flat): bt.add_uv_mesh((u * p.dense * q).astype(np.float32), f.astype(np.uint32))
        bt.pack(k) if hasattr(bt, 'pack') else bt.generate(c, k)
        if bt.atlas_count == 1 and max(bt.width, bt.height) <= size: lo = q; best = [bt[i] for i in range(len(pieces))], (bt.width, bt.height)
        else: hi = q
    print(f'  {lo:.0f} texels a metre, {best[1]}'); w, h = best[1]; return [(c[0][m].astype(int), f.astype(int), uv * [w / size, h / size]) for (m, f, uv), c in zip(best[0], charts)]

def area(V, F): return np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1).sum() / 2
def dress(pieces, size, body=None, light=(0, 1, 0), pad=3, shut=1.0):
    """the drawn mesh of a figure and its picture"""
    seen(pieces, body); plain = [p.plain or (p.V, p.F) for p in pieces]; whole = None; out = dict(V=[], N=[], uv=[], W=[], F=[], part=[]); sheet = np.zeros((size, size, 3), np.float32); full = np.zeros((size, size), bool); n = 0; laid = lay(pieces, size, pad)
    for q, (p, (m, F, uv)) in enumerate(zip(pieces, laid)):
        N = G.normals(p.V, p.F); O = openness(p.V, N, tri_mesh(*stack([(p.V, p.F) if o is p else r for o, r in zip(pieces, plain)] + ([body] if body and p.name != 'skin' else []))), 32); O = G.smooth(O[:, None], p.F, p.even)[:, 0] if p.even else O; fine = tri_mesh(p.V, p.F); low = p.lV[m]
        # (the drawn points take the light of the fine piece round them, not of their own few triangles)
        t = cKDTree(p.V); d, i = t.query(low, k=min(24, len(p.V))); w = 1 / (d + p.soft * .02 + 1e-5); lN = unit((N[i] * w[..., None]).sum(1)); g = G.normals(p.lV, p.lF)[m]; lN = unit(np.where((lN * g).sum(1, keepdims=True) < .2, g, lN))
        ids, bc = raster(uv, F, size); y, x = np.nonzero(ids >= 0); f = F[ids[y, x]]; b = bc[y, x][..., None]; P = (low[f] * b).sum(1); fN = unit((g[f] * b).sum(1)); sN = unit((lN[f] * b).sum(1))
        d, tid, u, v = hits(fine, P + fN * p.far, -fN, p.far * 2.5); ok = tid >= 0; tid = np.where(ok, tid, 0); mixv = np.stack([1 - u - v, u, v], 1)[..., None]; c = p.F[tid]; get = lambda A: (A[c] * mixv).sum(1)
        ni = t.query(P)[1]; pick = lambda A: np.where(ok[:, None], get(A), A[ni]); hP = pick(p.V); hN = unit(pick(N)); hN = np.where((hN * fN).sum(1, keepdims=True) < 0, -hN, hN); ao = pick(O[:, None])[:, 0]; also = None if p.also is None else pick(p.also); near = ok if p.also is None else ok
        if p.also is not None and ok.any(): also[ok, 0] = p.also[c[ok, 0], 0]          # (which lock: no mean of two)
        col = p.paint(dict(P=hP, N=hN, ao=ao, also=also, hit=ok, L=P)); L = unit(np.array(light, float)); rel = (.62 + .38 * (hN @ L)) / (.62 + .38 * (sN @ L)); rel = 1 + (rel - 1) * p.relief; a = 1 - p.ao * (1 - np.clip(ao, 0, 1)) * .8 * shut
        sheet[y, x] = np.clip(col * (a * rel)[:, None], 0, 1); full[y, x] = True; out['V'].append(low); out['N'].append(lN); out['uv'].append(uv); out['W'].append(p.W[m]); out['F'].append(F + n); out['part'].append(np.full(len(m), q)); n += len(m)
    from scipy.ndimage import distance_transform_edt
    _, (iy, ix) = distance_transform_edt(~full, return_indices=True); sheet = sheet[iy, ix]; r = {k: np.concatenate(v) for k, v in out.items()}; print(f"  {len(r['F'])} triangles, {n} corners, {full.mean() * 100:.0f} % of the picture used"); return r, Image.fromarray((sheet * 255 + .5).astype(np.uint8))
def stack(parts):
    V, F, n = [], [], 0
    for v, f in parts: V.append(v); F.append(np.asarray(f) + n); n += len(v)
    return np.concatenate(V), np.concatenate(F)

# colours: 0xrrggbb to three numbers; soft noise of a place
def hexc(h): return np.array([(h >> 16) / 255, (h >> 8 & 255) / 255, (h & 255) / 255])
def noise(P, size, seed=0):
    """a smooth value of the place, -1 to 1, its lumps about `size` metres"""
    r = np.random.default_rng(seed); T = r.uniform(-1, 1, (32, 32, 32)); q = P / size + 57.3 * (seed + 1); i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); s = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): s = s + T[(i[:, 0] + a) % 32, (i[:, 1] + b) % 32, (i[:, 2] + c) % 32] * (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
    return s
