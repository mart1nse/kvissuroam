# What a figure carries on it that is neither cloth nor hair: a cap, a hood, sunglasses, a hair tie. All of them shapes of a few hundred triangles.
import numpy as np, garment as G, hair as H, bake as B
from human import unit, rot

def tube(path, r, sides=8, flat=None, close=True):
    """a tube along points; r: a radius each; flat: how thick beside its width, and `up`, the way it is thin"""
    P = np.asarray(path, float); n = len(P); T = unit(np.gradient(P, axis=0)); up = np.array([0, 1., 0]) if flat is None else np.asarray(flat[1], float); a = unit(np.cross(T, up)); b = np.cross(a, T); r = np.broadcast_to(r, n); k = 1 if flat is None else flat[0]; an = np.arange(sides) * 2 * np.pi / sides
    V = (P[:, None] + a[:, None] * (np.cos(an)[None] * r[:, None])[..., None] + b[:, None] * (np.sin(an)[None] * r[:, None] * k)[..., None]).reshape(-1, 3); F = []
    for i in range(n - 1):
        for j in range(sides): p, q, u, w = i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + j, (i + 1) * sides + (j + 1) % sides; F += [[p, u, w], [p, w, q]]
    if close:
        V = np.concatenate([V, P[:1], P[-1:]]); m = n * sides
        for j in range(sides): F += [[m, j, (j + 1) % sides], [m + 1, (n - 1) * sides + (j + 1) % sides, (n - 1) * sides + j]]
    F = np.array(F); N = G.normals(V, F)
    if ((V[:n * sides] - np.repeat(P, sides, 0)) * N[:n * sides]).sum() < 0: F = F[:, ::-1]
    return V, F
def ball(c, r, way, rings, sides):
    """the part of a ball that looks along `way`: rings so many degrees from it"""
    w = unit(np.asarray(way, float)); a = unit(np.cross([0, 1., 0], w)); b = np.cross(w, a); q = np.arange(sides) * 2 * np.pi / sides; V = [c + w * r]; F = []
    for i, d in enumerate(np.radians(rings[1:])): V += list(c + r * (w * np.cos(d) + np.sin(d) * (np.cos(q)[:, None] * a + np.sin(q)[:, None] * b)))
    at = lambda i, j: 1 + i * sides + j % sides
    for j in range(sides):
        F.append([0, at(0, j), at(0, j + 1)])
        for i in range(len(rings) - 2): F += [[at(i, j), at(i + 1, j), at(i + 1, j + 1)], [at(i, j), at(i + 1, j + 1), at(i, j + 1)]]
    return outward(np.array(V), np.array(F), c)
def grid(P, wrap=False):
    """rows x columns of points to triangles"""
    r, c = P.shape[:2]; F = []
    for i in range(r - 1):
        for j in range(c if wrap else c - 1): p, q, u, w = i * c + j, i * c + (j + 1) % c, (i + 1) * c + j, (i + 1) * c + (j + 1) % c; F += [[p, u, w], [p, w, q]]
    return P.reshape(-1, 3), np.array(F)
def outward(V, F, mid):
    N = G.normals(V, F); return (V, F[:, ::-1]) if ((V - mid) * N).sum() < 0 else (V, F)

def cap(h, puff=.012, brim=.043, tilt=.10, peak=.072, wide=.078):
    """a baseball cap: a dome let out from the skull, its rim over the brows and low behind; a bent peak. -> (V, F), which of them is peak"""
    k = h.headk; e = h.J['eyeR']; c = np.array([0, e[1] + .035 * k, e[2] + .088 * k]); hv, hf = H.head_skin(h, .05 * k); d = unit(hv - c); r = np.linalg.norm(hv - c, axis=1); from scipy.spatial import cKDTree; t = cKDTree(d); rows, cols = 13, 36; P = np.zeros((rows, cols, 3)); rim = lambda z: e[1] + brim * k - tilt * (z - e[2])
    for j in range(cols):
        a = j / cols * 2 * np.pi; f = np.array([np.sin(a), 0, -np.cos(a)])
        lo, hi = -.9, 1.5       # (how steep the rim lies this way)
        for _ in range(24):
            m = (lo + hi) / 2; w = np.array([0, np.sin(m), 0]) + f * np.cos(m); q = t.query(w, 6)[1]; p = c + w * (r[q].mean() + puff * k); lo, hi = (m, hi) if p[1] < rim(p[2]) else (lo, m)
        for i in range(rows): u = i / (rows - 1); m = lo + (np.pi / 2 - lo) * u; w = np.array([0, np.sin(m), 0]) + f * np.cos(m); q = t.query(w, 14)[1]; P[i, j] = c + w * (r[q].mean() + puff * k * (1 + .35 * np.sin(np.pi * u)))
    for _ in range(3): P[1:-1] = (P[1:-1] * 2 + np.roll(P, 1, 1)[1:-1] + np.roll(P, -1, 1)[1:-1] + P[:-2] + P[2:]) / 6
    V, F = outward(*grid(P, True), c); front = P[0, 0]; m, n = 13, 7; Q = np.zeros((2, n, m, 3))
    for j in range(m):
        x = (j / (m - 1) * 2 - 1); X = x * wide * k; i = int(np.argmin(np.abs(P[0, :, 0] - X) + (P[0, :, 2] > c[2]) * 9)); b = P[0, i]; reach = peak * k * np.sqrt(max(1 - (abs(x) * .97) ** 2.6, 0))
        for l in range(n): u = l / (n - 1); q = np.array([X * (1 + .02 * u), b[1] + .003 * k - reach * u * .16 - (X / k) ** 2 * 2.0 * (.35 + .65 * u) * k, b[2] + .004 * k - reach * u]); Q[0, l, j] = q + [0, .0022, 0]; Q[1, l, j] = q - [0, .0022, 0]
    top_, tf = grid(Q[0]); bot, bf = grid(Q[1]); s = 0 if G.normals(top_, tf)[:, 1].mean() > 0 else 1; tf = tf[:, ::-1] if s else tf; bf = bf if s else bf[:, ::-1]; kk = n * m; edge = [(n - 1) * m + j for j in range(m)]; E = []
    for a, b in zip(edge[:-1], edge[1:]): E += [[a, b, kk + b], [a, kk + b, kk + a]]
    pv, pf = np.concatenate([top_, bot]), np.concatenate([tf, bf + kk, E]); e_ = G.normals(pv, np.array(E))[edge]
    if e_[:, 2].mean() > 0: pf[-len(E):] = pf[-len(E):, ::-1]
    return (V, F), (pv, pf), c
def cap_paint(h, colour, c, trim=None):
    C = B.hexc(colour); T = B.hexc(trim) if trim is not None else C * .8
    def f(d):
        P = d['P']; x, z = P[:, 0] - c[0], P[:, 2] - c[2]; a = np.arctan2(x, -z); q = np.repeat(C[None], len(P), 0) * (1 + .05 * B.noise(P, .004, 21) + .05 * B.noise(P, .03, 22))[:, None]; rad = np.hypot(x, z); s = np.abs(((a / (np.pi / 3)) + .5) % 1 - .5) * rad * np.pi / 3; q = q * (1 - .3 * np.exp(-(s / .0016) ** 2) * (d['P'][:, 1] > c[1] + .01))[:, None]
        return np.where((rad < .008)[:, None], T, q)
    return f

def hood(h, neck, size=1.):
    """a hood lying on the back: a thick fold round the neck that hangs behind it. neck: the collar's points"""
    k = size; m = neck.mean(0); a = np.linspace(-2.75, 2.75, 30); rx, rz = np.ptp(neck[:, 0]) / 2, np.ptp(neck[:, 2]) / 2; back = (1 + np.cos(a)) / 2; P = np.stack([m[0] + np.sin(a) * (rx + .018 * k + .016 * k * back), m[1] - .012 * k + .012 * k * back - .05 * k * (1 - back) ** 2, m[2] + np.cos(a) * (rz + .016 * k + .03 * k * back)], 1); r = (.013 + .021 * back) * k; parts = [tube(P, r, 10)]
    for s in np.linspace(-.8, .8, 7): q = np.array([[s * .062 * k, m[1] + .012 * k, m[2] + rz + .035 * k], [s * .066 * k, m[1] - .035 * k, m[2] + rz + .066 * k], [s * .045 * k, m[1] - .085 * k * (1 - .35 * s * s), m[2] + rz + .058 * k]]); t = np.linspace(0, 1, 7); w = np.stack([np.interp(t, [0, .5, 1], q[:, i]) for i in range(3)], 1); parts.append(tube(w, np.interp(t, [0, .5, 1], [.024, .026, .014]) * k, 8))
    return H.hull(parts, voxel=.007 * k, smooth=7, tris=420)

def glasses(h, lens=0x2a2622, frame=0x3a2a22):
    k = h.headk; parts = []; e = h.J['eyeR']; z0 = e[2] - .031 * k
    for s in (-1, 1):
        n = 14; a = np.arange(n) * 2 * np.pi / n; x = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .8 * .0265 * k; y = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .8 * .0225 * k; X = s * (.033 * k) + x; R = np.stack([X, e[1] - .002 * k + y, z0 + (X / k) ** 2 * 5.0 * k], 1); mid = R.mean(0) - [0, 0, .002]; V = np.concatenate([R, R + [0, 0, .004], [mid], [mid + [0, 0, .005]]]); F = []
        for i in range(n): j = (i + 1) % n; F += [[i, j, 2 * n], [n + j, n + i, 2 * n + 1], [i, n + i, n + j], [i, n + j, j]]
        parts.append(outward(V, np.array(F), mid + [0, 0, .003])); parts.append(tube([[s * .058 * k, e[1] + .004 * k, z0 + .017 * k], [s * .076 * k, e[1] + .004 * k, z0 + .05 * k], [s * .079 * k, e[1] - .002 * k, z0 + .115 * k]], .0022, 4))
    parts.append(tube([[-.009 * k, e[1] + .006 * k, z0 + .001], [.009 * k, e[1] + .006 * k, z0 + .001]], .002, 4)); return B.stack(parts)

def sandal(h, g, sole=.014):
    """for a bare foot: its sole and the bands over it, each (V, F)"""
    w = h.bone('foot' + g, 'toe' + g); F = G.tri([h.F[i] for i in h.faces('body')]); F = F[(w[F] > .5).all(1)]; V, F, _ = G.used(h.V, F, h.W); a, t = h.J['foot' + g], h.J['toe' + g]; R = getattr(h, 'sat', {}).get(g, np.eye(3)); V = (V - a) @ R + a; t = (t - a) @ R + a; ax = unit((t - a) * [1, 0, 1]); sx = np.array([-ax[2], 0, ax[0]]); low = V[:, 1].min(); flat = V[V[:, 1] < low + .03]; u, v = (flat - a) @ ax, (flat - a) @ sx; U = np.linspace(u.min() - .006, u.max() + .006, 12); L, R_ = [], []
    for q in U: m = np.abs(u - q) < .014; L.append(v[m].min() - .006); R_.append(v[m].max() + .006)
    ease = lambda s: np.convolve(np.r_[s[:1], s, s[-1:]], [.25, .5, .25], 'valid'); L, R_ = ease(np.array(L)), ease(np.array(R_)); mid = (L + R_) / 2; hw = (R_ - L) / 2 * np.sqrt(np.clip(1 - (np.linspace(-1, 1, 12) * .93) ** 6, 0, 1)); ring = np.concatenate([np.stack([U, mid + hw], 1), np.stack([U, mid - hw], 1)[::-1]]); W = lambda y: a * [1, 0, 1] + ring[:, :1] * ax + ring[:, 1:] * sx + [0, y, 0]
    P = np.stack([W(low - sole), W(low - .001)]); S, f = grid(P, True); n = ring.shape[0]; S = np.concatenate([S, P[0].mean(0)[None], P[1].mean(0)[None]]); f = np.concatenate([f, [[(i + 1) % n, i, 2 * n] for i in range(n)], [[n + i, n + (i + 1) % n, 2 * n + 1] for i in range(n)]]); out = [outward(S, f, S.mean(0))]
    for at_, wide in ((.68, .022), (.30, .016)):
        c = U[0] + (U[-1] - U[0]) * at_; q = V[np.abs((V - a) @ ax - c) < .012]; m = q.mean(0); r = q - m; an = np.arctan2(r[:, 1], r @ sx); T = np.linspace(-.35, np.pi + .35, 15); rad = np.hypot(r[:, 1], r @ sx); k = np.array([np.max(np.r_[rad[np.abs(an - x) < .3], .004]) for x in T]) + .003; o = m + (np.cos(T) * k)[:, None] * sx + np.array([0, 1., 0]) * (np.sin(T) * k)[:, None]; o[:, 1] = np.maximum(o[:, 1], low - .002)
        out.append(outward(*grid(np.stack([o - ax * wide / 2, o + ax * wide / 2])), m))
    return [((S - a) @ R.T + a, f) for S, f in out]                                              # (made for a foot that stands, then turned as hers is)
