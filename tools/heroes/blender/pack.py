# From $WORK/<name>.npz, .png, .json (people.py) to what the game reads (src/world/figure.js): public/data/heroes/<name>.bin and .webp. `python pack.py [names]`
#   <name>.bin: u32 length of the head | the head, JSON, spaces to a multiple of 4 | places 4 x int16 | normals 4 x int8 | places on the picture 2 x uint16, from its foot up |
#   bones 4 x uint8 | their shares 4 x uint8, 255 in all | triangles uint16: the whole figure's, then two thinner lists over the same points
#   head: n (points), lists [[first, how many corners], ...], bones, J (the joints as modelled, m), scale + at (a place = figure * scale + at), top
# At a shoulder, an elbow, a hip and a knee a bone of its own stands half way between the two it joins, or the limb would pinch flat where it bends.
import json, os, sys
import numpy as np
import garment as G
from PIL import Image
WORK = os.environ.get('WORK', '/root/bl/w'); OUT = os.path.join(os.path.dirname(__file__), '../../../public/data/heroes')
HALF = {'shoulder': ('chest', 'uarm'), 'elbow': ('uarm', 'farm'), 'hip': ('pelvis', 'thigh'), 'knee': ('thigh', 'shin')}
FAR = (.30, .085)

def halves(W, bones):
    W, bones = [w for w in W.T], list(bones); at = {b: i for i, b in enumerate(bones)}
    for h, (a, b) in HALF.items():
        for g in 'LR':
            i, j = at[a if a in at else a + g], at[b + g]; t = np.minimum(W[i], W[j]); W[i] = W[i] - t; W[j] = W[j] - t; W.append(2 * t); bones.append(h + g)
    return np.stack(W, 1), bones
def four(W):
    """the four bones that hold a point most, their shares in 255ths"""
    i = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, i, 1); w = w / w.sum(1, keepdims=True) * 255; q = np.floor(w).astype(int); d = np.argsort(-(w - q), axis=1)
    for r in range(4): q[np.arange(len(q)), d[:, r]] += (q.sum(1) < 255)
    return np.where(q > 0, i, 0), q
def hem(V, W, bones, shirt, J):
    """a shirt's hem hangs over both legs at once: how much of it goes with the thighs is a matter of its height alone, and which of them a soft one from side to side,
    or its front stands in a point between two legs that run, and they come through it beside that"""
    W = W.copy(); p, l, r = (bones.index(b) for b in ('pelvis', 'thighL', 'thighR')); i = np.flatnonzero(shirt); t = W[i, l] + W[i, r]; y = V[i, 1]; low = y < J['thighL'][1] + .12
    if not low.any(): return W
    side = np.sign(J['thighL'][0]); wide = abs(J['thighL'][0]) * 1.15; order = np.argsort(y); ys = np.linspace(y.min(), y[low].max(), 24); step = ys[1] - ys[0]
    share = np.array([np.percentile(t[np.abs(y - q) < step * 1.5], 80) if (np.abs(y - q) < step * 1.5).any() else 0 for q in ys]); share = np.minimum.accumulate(np.convolve(np.pad(share, 2, 'edge'), np.ones(5) / 5, 'valid'))
    to = np.where(low, np.interp(y, ys, share) * KEEP, t); k = np.clip(V[i, 0] * side / wide, -1, 1); k = .5 + .5 * k * (1.5 - .5 * k * k); part = 1 - t; body = W[i].copy(); body[:, [l, r]] = 0
    body *= ((1 - to) / np.maximum(part, 1e-4))[:, None]; body[part < 1e-3] = 0; body[part < 1e-3, p] = (1 - to)[part < 1e-3]; body[:, l] = to * k; body[:, r] = to * (1 - k); W[i] = np.where(low[:, None], body, W[i]); return W
KEEP = .85
def fins(V, F):
    """without the pairs of faces that lie back to back on the same three points: folds the thinning left, which stand out of the cloth as a dark line"""
    _, at = np.unique(np.round(V * 20000).astype(int), axis=0, return_inverse=True); _, i, n = np.unique(np.sort(at.ravel()[F], 1), axis=0, return_inverse=True, return_counts=True); return F[n[i.ravel()] == 1]
def hang(V, N, W, F, shirt, bones, J):
    """under the waist a shirt's back hangs from side to side, it does not go in where the body does: each height's outline there drawn round as a string would lie"""
    arms = W[:, [i for i, b in enumerate(bones) if b[1:4] == 'arm' or b[:4] in ('hand', 'palm')]].sum(1); on = shirt & (arms < .1); mid = V[on].mean(0) * [1, 0, 1]; tree = G.tree(V, F[on[F].all(1)]); top, foot = J['belly'][1], V[on][:, 1].min(); ys = np.arange(foot, top + .02, .01); an = np.arange(72) * np.pi / 36; R = np.full((len(ys), 72), np.nan)
    for i, y in enumerate(ys):
        for k, t in enumerate(an): h = tree.ray_cast(tuple(mid + [np.sin(t), y, np.cos(t)]), (-np.sin(t), 0, -np.cos(t)), 1)[0]; R[i, k] = np.nan if h is None else np.hypot(h[0] - mid[0], h[2] - mid[2])
    for i in range(len(ys) - 2, -1, -1): R[i] = np.where(np.isnan(R[i]), R[i + 1], R[i])
    c = np.stack([np.sin(an), np.cos(an)], 1); H = R.copy()
    for i in range(len(ys)):
        p = R[i, :, None] * c
        for k in range(72):    # (how far out along k the straight lines between the points on both its sides go)
            for u in range(1, 14):
                for v in range(1, 14):
                    a, b = p[k - u], p[(k + v) % 72]; d = b - a; q = c[k, 0] * d[1] - c[k, 1] * d[0]; r = (a[0] * d[1] - a[1] * d[0]) / q if abs(q) > 1e-9 else 0; H[i, k] = max(H[i, k], r) if r < .4 else H[i, k]
    D = (H - R) * (np.cos(an) > -.2); D *= np.clip((top - ys) / (top - J['thighL'][1]) * 1.4, 0, 1)[:, None]; i = np.flatnonzero(on & (V[:, 1] < top)); q = V[i] - mid; t = (np.arctan2(q[:, 0], q[:, 2]) / (np.pi / 36)) % 72; r = np.clip((V[i, 1] - foot) / .01, 0, len(ys) - 1.001); a, b = t.astype(int) % 72, r.astype(int); u, v = t % 1, r % 1
    out = (D[b, a] * (1 - u) + D[b, (a + 1) % 72] * u) * (1 - v) + (D[b + 1, a] * (1 - u) + D[b + 1, (a + 1) % 72] * u) * v; V = V.copy(); V[i] += q * [1, 0, 1] / np.linalg.norm(q[:, [0, 2]], axis=1, keepdims=True) * out[:, None]
    _, at = np.unique(np.round(V * 20000).astype(int), axis=0, return_inverse=True); at = at.ravel(); g = at[F[shirt[F].all(1)]]; M = G.normals(np.array([V[k] for k in np.unique(at, return_index=True)[1]]), g)[at]; k = np.zeros(len(V)); k[i] = np.clip(out / .004, 0, 1); N = N * (1 - k[:, None]) + M * k[:, None]; return V, N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
def outer(V, F):
    """the faces of a piece that look away from its middle (a hem that curls in has others)"""
    mid = V[np.unique(F)].mean(0) * [1, 0, 1]; n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); c = V[F].mean(1) * [1, 0, 1] - mid; return F[(n * c).sum(1) > .3 * np.linalg.norm(n, axis=1) * np.linalg.norm(c, axis=1)]
def behind(P, V, F, deep):
    """the points P, each where a piece lies over it brought at least `deep` behind that piece's outer side"""
    over = G.tree(V, outer(V, F))
    q, n, _, d = (np.array(x) for x in zip(*(over.find_nearest(tuple(p)) for p in P))); out = ((P - q) * n).sum(1); return P - n * (np.maximum(out + deep, 0) * (np.linalg.norm(P - q - n * out[:, None], axis=1) < .006) * (np.abs(out) < .05))[:, None]
def even(im, V, uv, F, shirt, J):
    """the shade the body's shape left on the shirt under the waist taken off its picture, seams and weave kept: it hangs there now (`hang`)"""
    import bake as B
    from scipy.spatial import cKDTree
    a = np.asarray(im).astype(float); f = F[shirt[F].all(1) & (V[F][:, :, 1].min(1) < J['belly'][1] + .03) & (np.abs(V[F][:, :, 0]).max(1) < abs(J['uarmL'][0]) * 1.5)]; tri, bc = B.raster(uv, f, len(a)); y, x = np.nonzero(tri >= 0); P = (V[f[tri[y, x]]] * bc[y, x][:, :, None]).sum(1); c = a[y, x]
    s = np.random.default_rng(1).permutation(len(P))[:6000]; d, i = cKDTree(P[s]).query(P[s], 48); w = np.exp(-(d / .012) ** 2)[:, :, None]; m = (c[s][i] * w).sum(1) / w.sum(1); d, i = cKDTree(P[s]).query(P, 6); w = 1 / (d + .002)[:, :, None]; m = (m[i] * w).sum(1) / w.sum(1)
    k = np.clip((J['belly'][1] + .03 - P[:, 1]) / .05, 0, 1)[:, None] * .9; a[y, x] = np.clip(c * (1 - k + k * np.median(m, axis=0) / np.maximum(m, 8)), 0, 255); return Image.fromarray(a.astype('u1'))
def scalp(im, V, uv, F, hair, cap, skin, J):
    """the skin under the hair painted as the hair is, where it lies all round: it shows between the locks, and in its own colour it is spots"""
    import bake as B
    a = np.asarray(im).copy(); size = len(a); own = F[hair[F].all(1)]; f = F[skin[F].all(1) & (V[F][:, :, 1].max(1) > J['head'][1])]; tri, bc = B.raster(uv, f, size); y, x = np.nonzero(tri >= 0)
    P = (V[f[tri[y, x]]] * bc[y, x][:, :, None]).sum(1); eye = np.array([0, J['eyeR'][1] + .01, J['head'][2]]); way = P - eye; way /= np.linalg.norm(way, axis=1, keepdims=True); over = G.tree(V, F[(hair | cap)[F].all(1)]); rnd = np.random.default_rng(3).normal(size=(16, 3)) * .13; at = tuple(eye)
    cell, back = np.unique(np.round(way * 40).astype(int), axis=0, return_inverse=True); w = cell / 40; got = np.array([np.mean([over.ray_cast(at, tuple(q + r), .3)[0] is not None for r in rnd]) for q in w])[back.ravel()]
    t = uv[own].mean(1); c = a[np.clip((t[:, 1] * size).astype(int), 0, size - 1), np.clip((t[:, 0] * size).astype(int), 0, size - 1)].mean(0) * .9; k = np.clip((got - .6) / .2, 0, 1)[:, None]; a[y, x] = (a[y, x] * (1 - k) + c * k).astype('u1'); return Image.fromarray(a)
def share(q, a, b, c):
    """how much of a triangle's three corners a point on it has"""
    u, v, w = b - a, c - a, q - a; A, B, C, D, E = ((x * y).sum(1) for x, y in ((u, u), (u, v), (v, v), (w, u), (w, v))); d = np.maximum(A * C - B * B, 1e-14); y, z = (C * D - B * E) / d, (A * E - B * D) / d; r = np.clip(np.stack([1 - y - z, y, z], 1), 0, 1); return r / r.sum(1, keepdims=True)
def under(V, W, F, shirt, low):
    """what is worn under the shirt goes with it: over the hem it moves as the cloth before it does (easing into its own way below), lies a little deeper,
    and is left out where nobody sees it, or a leg that runs comes through the shirt's back in dark splinters"""
    a = np.arctan2(V[:, 0], V[:, 2] - V[shirt][:, 2].mean()); S, i = np.flatnonzero(shirt), np.flatnonzero(low & (V[:, 1] > V[shirt][:, 1].min() - .1)); near = np.abs((a[i][:, None] - a[S][None] + np.pi) % (2 * np.pi) - np.pi) < .3
    y = V[i, 1] - np.where(near, V[S][None, :, 1], 9).min(1); high = np.full(len(V), -1.); high[i] = y; F = F[~(low[F].all(1) & (high[F] > .004).all(1) & (high[F].mean(1) > .02))]    # (what is left ends 2 cm over the hem)
    V, W = V.copy(), W.copy(); V[i, 1] -= np.maximum(y - .02, 0); f = F[shirt[F].all(1)]; V[i] = behind(V[i], V, f, DEEP); f = outer(V, f); tree = G.tree(V, f); q, _, k, _ = (np.array(x) for x in zip(*(tree.find_nearest(tuple(p)) for p in V[i]))); k = f[k]
    w = share(q, *(V[k[:, r]] for r in range(3))); t = np.clip(1 + y / .07, 0, 1); t = (t * t * (3 - 2 * t))[:, None]; W[i] = W[i] * (1 - t) + (W[k] * w[:, :, None]).sum(1) * t; return V, W, F
DEEP = .014
def pack(name):
    m = np.load(f'{WORK}/{name}.npz'); j = json.load(open(f'{WORK}/{name}.json')); V, N, uv, F = m['V'], m['N'], m['uv'], m['F']; shirt, low = (np.array([p in q for p in j['parts']])[m['part']] for q in (['top'], ['trousers', 'skirt'])); F = fins(V, F); V, N = hang(V, N, m['W'], F, shirt, j['bones'], j['J']); W = hem(V, m['W'], j['bones'], shirt, j['J'])
    V, W, F = under(V, W, F, shirt, low); hair, skin, cap = (np.array([p == q for p in j['parts']])[m['part']] for q in ('hair', 'skin', 'cap')); i = np.flatnonzero(skin & (V[:, 1] > j['J']['head'][1])); V[i] = behind(V[i], V, F[hair[F].all(1)], .003); on = np.unique(F); to = np.zeros(len(V), int); to[on] = np.arange(len(on)); V, N, uv, W, F = V[on], N[on], uv[on], W[on], to[F]; W, bones = halves(W, j['bones']); B, w = four(W)
    im = scalp(even(Image.open(f'{WORK}/{name}.png').convert('RGB'), V, uv, F, shirt[on], j['J']), V, uv, F, hair[on], cap[on], skin[on], j['J']); lists, tris, at = [], [], 0
    for f in (F, *(G.fewer(V, F, int(len(F) * k), turn=.004) for k in FAR)): lists.append([at, len(f) * 3]); at += len(f) * 3; tris.append(f)
    mid = (V.max(0) + V.min(0)) / 2; s = 32000 / np.abs(V - mid).max(); q = np.zeros((len(V), 4), '<i2'); q[:, :3] = np.round((V - mid) * s); n = np.zeros((len(V), 4), 'i1'); n[:, :3] = np.round(N * 127); u = np.round(np.clip(np.stack([uv[:, 0], 1 - uv[:, 1]], 1), 0, 1) * 65535).astype('<u2')
    head = json.dumps(dict(n=len(V), lists=lists, bones=bones, J={k: [round(x, 4) for x in v] for k, v in (j['J'] | dict(lip=j['lip'])).items()}, scale=1 / s, at=[round(float(x), 5) for x in mid], top=j['top']), separators=(',', ':')).encode(); head += b' ' * (-len(head) % 4)
    b = len(head).to_bytes(4, 'little') + head + q.tobytes() + n.tobytes() + u.tobytes() + B.astype('u1').tobytes() + w.astype('u1').tobytes() + np.concatenate(tris).astype('<u2').tobytes()
    os.makedirs(OUT, exist_ok=True); open(f'{OUT}/{name}.bin', 'wb').write(b); im.save(f'{OUT}/{name}.webp', quality=86, method=6); print(name, len(V), 'points', [l[1] // 3 for l in lists], 'triangles', len(b) // 1024, 'KB and', os.path.getsize(f'{OUT}/{name}.webp') // 1024, 'KB')
if __name__ == '__main__':
    for n in sys.argv[1:] or ['lifter', 'jogger', 'mint', 'lilac', 'dad', 'boy8', 'boy6', 'mum']: pack(n)
