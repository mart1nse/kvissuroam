# What of a person is bare, and what is on the feet: the skin with its face, the eyes, the shoes; and the paints of all of it. A paint is a function
# of a place on the fine piece (its point P, the way it looks N, how open it lies `ao`, what it carries `also`) that gives colours as the screen shows them.
import numpy as np, garment as G, hair as H, bake as B
from human import HUMAN, BONES, unit, rot
from PIL import Image

MASKS = ['lips', 'ears', 'eyelids', 'fingernails', 'inside-mouth']
def mask(name):
    import glob
    for p in glob.glob(f'{HUMAN}/textures/*{name}*'): return np.asarray(Image.open(p).convert('L')) / 255
    return None
def uvs(h):
    uv = np.zeros((len(h.V), 2)); f = [(a, b) for q, t in zip(h.F, h.FT) for a, b in zip(q, t)]; f = np.array(f); uv[f[:, 0]] = h.VT[f[:, 1]]; return uv
def sample(img, uv):
    a = img.shape[0]; return img[np.clip(((1 - uv[:, 1]) * a).astype(int), 0, a - 1), np.clip((uv[:, 0] * a).astype(int), 0, a - 1)]

def lipedge(h, V, F):
    """the points where the skin ends between the lips: 1 there"""
    l = lipline(h); k = h.headk; q = V[b := np.unique(G.border(F))]; on = np.zeros(len(V)); on[b[(np.abs(q[:, 0]) < .032 * k) & (np.abs(q[:, 1] - l[1]) < .02 * k) & (q[:, 2] < l[2] + .035 * k)]] = 1; return on
def shut(h, V, F):
    """the mouth closed: what is behind the lips has been left out, and their two edges meet"""
    on = np.nonzero(lipedge(h, V, F))[0]
    if not len(on): return V
    q = V[on]; V = V.copy()
    for i, p in zip(on, q): d = np.exp(-((q[:, 0] - p[0]) / .003) ** 2); up = q[:, 1] > np.average(q[:, 1], weights=d); V[i, 1:] = [(np.average(q[u, y], weights=d[u] + 1e-9) + np.average(q[~u, y], weights=d[~u] + 1e-9)) / 2 for u in [up] for y in (1, 2)] if up.any() and (~up).any() else p[1:]
    return V
def lids(h, angle):
    """the upper lids drawn down over the eyes by so many degrees, along the ball: open wide they stare"""
    V = h.V.copy(); n = 13380
    for g in 'LR':
        e = eye(h, g)[0]; c = (e.max(0) + e.min(0)) / 2; r = np.ptp(e, axis=0).max() / 2; d = V[:n] - c; l = np.linalg.norm(d, axis=1) / r; t = np.radians(angle) * np.clip((1.7 - l) / .55, 0, 1) * np.clip(d[:, 1] / r / .3 + .1, 0, 1) * (d[:, 2] < 0); y, z = d[:, 1], d[:, 2]; V[:n, 1], V[:n, 2] = c[1] + y * np.cos(t) + z * np.sin(t), c[2] + z * np.cos(t) - y * np.sin(t)
    return V
def corners(h, V, F):
    """the mouth's corners, where the closed lips leave a crease, evened"""
    l = lipline(h); k = h.headk; q = V * [0, 1, 1] + np.abs(V) * [1, 0, 0]; return G.smooth(V, F, 8, hold=np.maximum(1 - np.clip(1.5 * bump(q, np.array([.027 * k, l[1] - .002 * k, l[2] + .02 * k]), np.array([.009, .009, .02]) * k), 0, 1), lipedge(h, V, F)))
def skin(h, keep, fine=2, hide=None):
    """the bare skin where keep(points, weights) is over 0; what each point carries: the masks (lips, ears, lids, nails, mouth), how near the lids' edge it is"""
    F = G.tri([h.F[i] for i in h.faces('body')]); uv = uvs(h); extra = np.concatenate([h.W, uv], 1); k = keep(h.V, h.W); F = F[(k[F] > -.03).any(1)]; F = F[hide(h.V, F)] if hide else F; V, F, X = G.used(h.V, F, extra); V = corners(h, shut(h, V, F), F) if hide else V; low = G.cut(V, F, X, lambda q: keep(q, None))
    for _ in range(fine): V, F, X = G.split4(V, F, X)
    V, F, X = G.cut(V, F, X, lambda q: keep(q, None)); m = [mask(n) for n in MASKS]; also = np.stack([np.zeros(len(V)) if a is None else sample(a, X[:, -2:]) for a in m], 1)
    return (V, F, X[:, :-2], also), (low[0], low[1], low[2][:, :-2])
def eye(h, g):
    n = [i for i in h.faces(f"helper-{'lr'[g == 'R']}-eye")]; V, F = G.used(h.V, G.tri([h.F[i] for i in n])); return (V, F[:, ::-1]) if ((V - V.mean(0)) * G.normals(V, F)).sum() < 0 else (V, F)

def lipline(h):
    b = h.bone('head') > .5; m = sample(mask('lips'), uvs(h)) > .5; b[13380:] = False; q = h.V[m & b]; return np.array([0, (q[:, 1].max() * .52 + q[:, 1].min() * .48), q[:, 2].min()])
# ---- paints
def mixc(a, b, t): t = np.asarray(t)[:, None]; return a * (1 - t) + b * t
def bump(P, at, r): return np.exp(-(((P - at) / r) ** 2).sum(1))
def skin_paint(h, tone, lips=None, brow=None, lash=.7, blush=.5, stubble=0., stub=None, ears=1., browy=0., brown=1.):
    """tone: the skin's colour; brow, stub: hair colours"""
    e = h.J['eyeR']; k = h.headk; tone = B.hexc(tone); red = tone * [1.04, .74, .68]; lip = B.hexc(lips) if lips else tone * [.93, .66, .62]; dark = tone * [.55, .42, .38]; eyes = [eye(h, g)[0] for g in 'LR']; ec = [(v.max(0) + v.min(0)) / 2 for v in eyes]; er = [(v.max(0) - v.min(0)).max() / 2 for v in eyes]; mouth = lipline(h)
    def f(d):
        P, N, a = d['P'], d['N'], d['also']; q = np.abs(P[:, 0]); c = np.repeat(tone[None], len(P), 0) * (1 + .05 * B.noise(P, .05, 3) + .03 * B.noise(P, .012, 4))[:, None]; Q = np.stack([q, P[:, 1], P[:, 2]], 1); head = P[:, 1] > h.J['head'][1] - .06 * k
        c = mixc(c, red, np.clip(blush * head * (.75 * bump(Q, np.array([.043, e[1] - .036 * k, e[2] - .01]), np.array([.022, .017, .04]) * k) + .7 * bump(Q, np.array([0, e[1] - .032 * k, e[2] - .045 * k]), np.array([.016, .014, .03]) * k)), 0, 1)); c = mixc(c, red, np.clip(a[:, 1] * .4 * ears, 0, 1))
        for g in 'LR':     # (knuckles, elbows: redder)
            c = mixc(c, red, .28 * bump(P, h.J['farm' + g], .035) + .25 * bump(P, h.J['palm' + g], .035))
        c = mixc(c, lip, np.clip(a[:, 0] * 1.2, 0, 1) * .85); c = mixc(c, tone * [1.06, .98, .96], np.clip(a[:, 3], 0, 1) * .5); c = mixc(c, dark * .6, np.clip(a[:, 4], 0, 1))
        # the line between the lips, the lids' edge with its lashes, a little shade round the eyes
        c = mixc(c, dark * .75, .75 * a[:, 0] * np.exp(-((P[:, 1] - mouth[1] - .0005) / .0014) ** 2) * (q < .024 * k))
        for v, r in zip(ec, er):
            l = np.linalg.norm(P - v, axis=1); up = np.clip((P[:, 1] - v[1]) / r + .25, 0, 1); front = P[:, 2] < v[2]; c = mixc(c, dark, front * np.exp(-((l - r) / (r * .5)) ** 2) * .22); c = mixc(c, dark * .35, lash * front * np.exp(-((l - r) / (r * .085)) ** 2) * (.35 + .65 * up))
        if brow is not None:
            x = q / k; y = (P[:, 1] - e[1]) / k - browy; mid = np.interp(x, [.012, .03, .046, .058], [.0205, .0245, .0255, .0195]); th = np.interp(x, [.010, .016, .03, .046, .06], [.0, .0042, .0042, .003, 0]) * brown; w = np.clip(1.25 - np.abs(y - mid) / np.maximum(th, 1e-5), 0, 1) * (P[:, 2] < e[2]) * (th > 0); st = .72 + .28 * np.sin((x * 1400 + y * 900)); c = mixc(c, B.hexc(brow) * 1.0, np.clip(w * st * .85, 0, 1))
        if stubble: 
            y = (P[:, 1] - e[1]) / k; z = (P[:, 2] - e[2]) / k; w = np.clip((-.05 - y) / .012, 0, 1) * np.clip((z < .055) * 1., 0, 1) * np.clip((P[:, 1] - h.J['neck'][1] - .035 * k) / .02, 0, 1) * (1 - a[:, 0]); c = mixc(c, B.hexc(stub or brow), w * stubble * (.8 + .2 * B.noise(P, .003, 9)))
        return c
    return f
def eye_paint(h, g, iris=0x5d7a86, wide=30):
    V = eye(h, g)[0]; c = (V.max(0) + V.min(0)) / 2; r = (V.max(0) - V.min(0)).max() / 2; fw = unit(np.array([0, -.04, -1.])); I = B.hexc(iris)
    def f(d):
        n = unit(d['P'] - c); a = np.degrees(np.arccos(np.clip(n @ fw, -1, 1))); w = np.repeat(np.array([[.90, .875, .86]]), len(n), 0); w = w ; w = mixc(w, I * (.75 + .5 * np.clip(a / 26, 0, 1))[:, None], np.clip((wide - a) / 3, 0, 1)); w = mixc(w, I * .3, np.exp(-((a - wide + 1) / 2.4) ** 2) * .8); w = mixc(w, np.array([.03, .03, .035]), np.clip((13.5 - a) / 2, 0, 1)); w = w * (1 - .5 * np.clip((n[:, 1:2] + .05) / .4, 0, 1)); hl = unit(np.array([.25, .3, -1.])); return mixc(w, np.array([1, 1, 1.]), np.clip((5.5 - np.degrees(np.arccos(np.clip(n @ hl, -1, 1)))) / 1.5, 0, 1))
    return f

def cloth_paint(colour, weave=.05, patch=.05, seed=0, extra=None, worn=.0):
    """a plain cloth with its nuance: the weave as a fine grain, broad tones, paler where it is worn; extra(colours, d) paints on it (seams, a zip)"""
    C = B.hexc(colour)
    def f(d):
        P = d['P']; c = np.repeat(C[None], len(P), 0) * (1 + weave * B.noise(P, .006, seed + 5) + patch * B.noise(P, .09, seed + 6))[:, None]
        if worn: c = mixc(c, C * .5 + .5 * np.array([.82, .82, .86]), worn * np.clip((d['ao'] - .55) * 2, 0, 1))
        return np.clip(extra(c, d) if extra else c, 0, 1)
    return f
def hair_paint(root, tip, light=.0, seed=0, vary=.16, fine=1.):
    """also: lock, how far along it, where round it"""
    A, C = B.hexc(root), B.hexc(tip)
    def f(d):
        a = d['also']; r = np.random.default_rng(seed + 1).uniform(1 - vary, 1 + vary, 20000); c = mixc(np.repeat(A[None], len(a), 0), C, np.clip(a[:, 1], 0, 1) ** 1.3); strand = 1 + fine * (.13 * np.sin(a[:, 2] * 6.283 * 5 + a[:, 1] * 9) + .06 * np.sin(a[:, 2] * 6.283 * 11 + a[:, 0])); c = c * (r[a[:, 0].astype(int) % 20000] * strand)[:, None]; return np.where(d['hit'][:, None], c, c * .75) * (1 + light * np.clip(d['N'][:, 1:2], 0, 1))
    return f

# ---- shoes: the foot let out and evened (so no toes show), on a sole of its own outline
def shoe(h, g, sole=.024, puff=.0075, high=.105, toe=1.0, flare=.004):
    """-> (upper V F, sole V F), W; the figure stands on y 0 with `sole` under the foot (h was lifted by it)"""
    w = h.bone('foot' + g, 'toe' + g, 'shin' + g); a = h.J['foot' + g]; F = G.tri([h.F[i] for i in h.faces('body')]); F = F[(w[F] > .5).all(1) & (h.V[F][:, :, 1].max(1) < a[1] + .1)]; V, F, W = G.used(h.V, F, h.W); N = G.normals(V, F); V = V + N * puff; low = V[:, 1] < sole + .02; V[:, 1] = np.maximum(V[:, 1], sole * .7)
    # (the shaft closed on top so the skin round it is a shut one)
    b = np.unique(G.border(F)); c = len(V); V = np.concatenate([V, V[b].mean(0, keepdims=True)]); F = np.concatenate([F, [[y, x, c] for x, y in G.border(F)]]); U, UF = H.hull([(V, F)], voxel=.006, smooth=16, tris=10 ** 7)
    top = a[1] + high - .08; slope = .12; U, UF, _ = G.cut(U, UF, np.zeros((len(U), 1)), lambda q: top + slope * (q[:, 2] - a[2]) - q[:, 1]); U = G.even(U, UF, 10)
    from scipy.spatial import ConvexHull
    near = U[U[:, 1] < sole + .035][:, [0, 2]]; p = near[ConvexHull(near).vertices]; m = p.mean(0); t = np.linspace(0, 1, 40, endpoint=False); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[p, p[:1]], axis=0), axis=1))]; q = np.r_[p, p[:1]]; o = np.stack([np.interp(t * s[-1], s, q[:, i]) for i in (0, 1)], 1)
    # (its waist: drawn in on the inner side)
    L = o[:, 1].max() - o[:, 1].min(); inner = 1 if g == 'L' else -1; z = (o[:, 1] - o[:, 1].min()) / L; o[:, 0] -= inner * .012 * np.exp(-((z - .55) / .16) ** 2) * (np.sign(o[:, 0] - m[0]) == inner)
    for _ in range(3): o = (o + (np.roll(o, 1, 0) + np.roll(o, -1, 0)) / 2) / 2
    n = unit(np.stack([-(np.roll(o, -1, 0) - np.roll(o, 1, 0))[:, 1], (np.roll(o, -1, 0) - np.roll(o, 1, 0))[:, 0]], 1)); n *= np.sign(((o - m) * n).sum(1).mean()); z = (o[:, 1] - o[:, 1].min()) / L; lift = .014 * np.clip((.16 - z) / .16, 0, 1) ** 1.6 * toe
    rows = [(-.008, 0.), (0., .004), (flare, sole * .55), (flare * .8, sole * .95), (-.002, sole * 1.15), (-.012, sole * 1.2)]; S = np.concatenate([np.stack([o[:, 0] + n[:, 0] * e, y + lift * (1 - .3 * y / sole), o[:, 1] + n[:, 1] * e], 1) for e, y in rows] + [[[m[0], .002, m[1]]], [[m[0], sole * 1.2, m[1]]]]); k = 40; SF = []
    for r in range(len(rows) - 1):
        for i in range(k): a0, a1, b0, b1 = r * k + i, r * k + (i + 1) % k, (r + 1) * k + i, (r + 1) * k + (i + 1) % k; SF += [[a0, b0, b1], [a0, b1, a1]]
    for i in range(k): SF += [[i, (i + 1) % k, len(rows) * k], [(len(rows) - 1) * k + i, len(rows) * k + 1, (len(rows) - 1) * k + (i + 1) % k]]
    SF = np.array(SF); Nn = G.normals(S, SF); 
    if (Nn[2 * k:3 * k, [0, 2]] * n).sum() < 0: SF = SF[:, ::-1]
    return (U, UF), (S, SF)
def shoe_weights(h, g, V):
    W = np.zeros((len(V), len(BONES))); a, t = h.J['foot' + g], h.J['toe' + g]; u = np.clip((V[:, 2] - t[2] + .012) / -.03 + .0, 0, 1); s = np.clip((V[:, 1] - a[1] - .015) / .05, 0, .6); W[:, BONES.index('toe' + g)] = u * (1 - s); W[:, BONES.index('foot' + g)] = (1 - u) * (1 - s); W[:, BONES.index('shin' + g)] = s; return W
def shoe_paint(h, g, main, sole, lace, accent=None, stripe=None, sole_h=.024):
    M, S, L = B.hexc(main), B.hexc(sole), B.hexc(lace); A = B.hexc(accent) if accent is not None else M * .8; a, t = h.J['foot' + g], h.J['toe' + g]; ax = unit((t - a) * [1, 0, 1]); sx = np.array([-ax[2], 0, ax[0]])
    def f(d):
        P, N = d['P'], d['N']; q = P - a; u = q @ ax; v = q @ sx; c = np.repeat(M[None], len(P), 0) * (1 + .05 * B.noise(P, .004, 11) + .05 * B.noise(P, .03, 12))[:, None]; Lf = (t - a) @ ax
        # the heel's cup, the toe's cap, the stripe on the flank; the tongue with its laces
        c = mixc(c, A, np.clip((-.028 - u) / .004, 0, 1) * .9); c = mixc(c, A * .5 + M * .5, np.clip((u - Lf - .012) / .004, 0, 1) * .6)
        if stripe is not None: c = mixc(c, B.hexc(stripe), np.clip(1.6 - np.abs(((u + .01) - (P[:, 1] - a[1]) * -.7 - .03) / .007), 0, 1) * (np.abs(v) > .022) * (P[:, 1] > sole_h * 1.4))
        on = np.clip((.019 - np.abs(v)) / .003, 0, 1) * np.clip((N[:, 1] - .25) / .1, 0, 1) * np.clip((u - .0) / .01, 0, 1) * np.clip((Lf - .01 - u) / .006, 0, 1); c = mixc(c, M * .62, on); w = np.abs(((u + np.abs(v) * .5) / .0125) % 1 - .5); c = mixc(c, L, on * np.clip((.27 - w) / .08, 0, 1)); return c * (1 - .25 * np.exp(-(P[:, 1:2] - sole_h * 1.2) / .004))
    def s(d):
        P, N = d['P'], d['N']; c = np.repeat(S[None], len(P), 0) * (1 + .05 * B.noise(P, .006, 13))[:, None]; c = np.where(N[:, 1:2] < -.5, c * .35, c); c = mixc(c, S * .7, np.exp(-((P[:, 1] - sole_h * .5) / .0018) ** 2) * .8); return mixc(c, np.array([.33, .32, .33]), np.clip((.007 - P[:, 1]) / .003, 0, 1) * .8)
    return f, s
