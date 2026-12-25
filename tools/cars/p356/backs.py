# which pieces are looked at from behind: rays from all round, the first face met, whether it looks away. A piece mostly seen so is turned, its image with it
import numpy as np
def seen(P, rays=90000, seed=1):
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    V, F, own, n = [], [], [], 0
    for k, p in enumerate(P): V.append(p.V); F.append(p.F + n); own += [k] * len(p.F); n += len(p.V)
    V = np.concatenate(V); F = np.concatenate(F); own = np.array(own); T = BVHTree.FromPolygons(V.tolist(), F.tolist()); rng = np.random.default_rng(seed); bad = np.zeros(len(F), int); good = np.zeros(len(F), int)
    for _ in range(rays):
        a = rng.uniform(0, 6.283); y = rng.uniform(.25, 3.5); o = np.array([np.cos(a) * 5, y, np.sin(a) * 5]); f = V[F[rng.integers(len(F))]].mean(0) + rng.normal(0, .05, 3); d = f - o; d /= np.linalg.norm(d); h = T.ray_cast(Vector(o), Vector(d))
        if h[0] is None: continue
        if h[1].dot(Vector(d)) > 0.02: bad[h[2]] += 1
        else: good[h[2]] += 1
    return V, F, own, bad, good
def turn(P):
    P = [p for p in P if p.mat != 'glass' and len(p.F)]; V, F, own, bad, good = seen(P); b = np.bincount(own, bad, len(P)); g = np.bincount(own, good, len(P)); at = {id(p): k for k, p in enumerate(P)}
    for k, p in enumerate(P):
        if hasattr(p, 'src') and id(p.src) in at: j = at[id(p.src)]; b[j] += b[k]; g[j] += g[k]; b[k] = g[k] = -1
    n = 0
    for k, p in enumerate(P):
        j = at.get(id(p.src), k) if hasattr(p, 'src') else k
        if b[j] > g[j]: p.F = p.F[:, ::-1]; p.N = -p.N; n += 1
    print('turned', n, 'of', len(P)); return P
def tell(P, n=8):
    V, F, own, bad, good = seen(P, seed=2); print('seen', good.sum(), 'from behind', bad.sum())
    for k in np.argsort(-np.bincount(own, bad, len(P)))[:n]: m = own == k; print(' ', P[k].mat, 'behind', bad[m].sum(), 'front', good[m].sum(), 'faces', m.sum(), V[F[m]].reshape(-1, 3).min(0).round(2), V[F[m]].reshape(-1, 3).max(0).round(2))
