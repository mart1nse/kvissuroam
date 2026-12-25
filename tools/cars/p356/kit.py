# small tools for the car's pieces: sheets, tubes, turned shapes, all as (points, triangles, normals), metres, x right, y up, z back
import numpy as np
A = np.array

def unit(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)

class Piece:
    def __init__(s, mat, V, F, N, uv=None): s.mat, s.V, s.F, s.N, s.uv = mat, np.asarray(V, float), np.asarray(F, int).reshape(-1, 3), np.asarray(N, float), uv
    def mirrored(s): p = Piece(s.mat, s.V * [-1, 1, 1], s.F[:, ::-1], s.N * [-1, 1, 1], s.uv); p.src = s; return p
    def moved(s, R=None, t=(0, 0, 0)): R = np.eye(3) if R is None else R; return Piece(s.mat, s.V @ R.T + A(t), s.F, s.N @ R.T, s.uv)

def shaded(mat, V, F, deg=35):
    """normals out of the faces, smooth where two meet at under `deg`"""
    V = np.asarray(V, float); F = np.asarray(F, int)
    key = np.round(V * 2e4).astype(np.int64); _, w = np.unique(key, axis=0, return_inverse=True); w = w.ravel(); G = w[F]
    ok = (G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 0] != G[:, 2]); F = F[ok]; G = G[ok]
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(fn, axis=1); ok = ar > 1e-12; F, G, fn, ar = F[ok], G[ok], fn[ok], ar[ok]; un = fn / ar[:, None]
    by = {}
    for f, g in enumerate(G):
        for k in g: by.setdefault(int(k), []).append(f)
    lim = np.cos(np.radians(deg)); out, nn, idx, seen = [], [], np.zeros_like(F), {}
    for f in range(len(F)):
        for c in range(3):
            fs = [q for q in by[int(G[f, c])] if un[q] @ un[f] > lim]; n = unit(fn[fs].sum(0)); k = (int(G[f, c]), *np.round(n * 200).astype(int))
            if k not in seen: seen[k] = len(out); out.append(V[F[f, c]]); nn.append(n)
            idx[f, c] = seen[k]
    return Piece(mat, out, idx, nn)

def sheet(P, wrapu=False, wrapv=False, flip=False):
    """a grid of points (a, b, 3) as points and triangles"""
    P = np.asarray(P, float); a, b = P.shape[:2]; i, j = np.meshgrid(np.arange(a if wrapu else a - 1), np.arange(b if wrapv else b - 1), indexing='ij'); i, j = i.ravel(), j.ravel()
    q = lambda x, y: (x % a) * b + y % b
    F = np.concatenate([np.stack([q(i, j), q(i + 1, j), q(i + 1, j + 1)], 1), np.stack([q(i, j), q(i + 1, j + 1), q(i, j + 1)], 1)])
    return P.reshape(-1, 3), F[:, ::-1] if flip else F

def grid(mat, P, deg=35, **k): return shaded(mat, *sheet(P, **k), deg=deg)

def fan(ring, mid=None, flip=False):
    ring = np.asarray(ring, float); n = len(ring); V = np.r_[ring, [ring.mean(0) if mid is None else mid]]; i = np.arange(n); F = np.stack([i, (i + 1) % n, np.full(n, n)], 1); return V, F[:, ::-1] if flip else F

def join(mat, parts, deg=35):
    V, F, n = [], [], 0
    for v, f in parts: V.append(v); F.append(np.asarray(f) + n); n += len(v)
    return shaded(mat, np.concatenate(V), np.concatenate(F), deg)

def frames(P, up, closed=False):
    P = np.asarray(P, float); T = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else unit(np.gradient(P, axis=0)); U = np.broadcast_to(np.asarray(up, float), P.shape)
    S = unit(np.cross(T, U)); return T, S, np.cross(S, T)

def sweep(mat, P, sec, up=(0, 1, 0), closed=False, caps=True, deg=35, scale=None, shut=True):
    """sec: (side, up) pairs run along P; scale(i) may size it on the way"""
    T, S, U = frames(P, up, closed); sec = np.asarray(sec, float); P = np.asarray(P, float); k = np.ones((len(P), 2)) if scale is None else A([np.broadcast_to(scale(q), 2) for q in np.linspace(0, 1, len(P))])
    G = P[:, None] + S[:, None] * (sec[None, :, :1] * k[:, None, :1]) + U[:, None] * (sec[None, :, 1:] * k[:, None, 1:]); parts = [sheet(G, wrapu=closed, wrapv=shut)]
    if caps and not closed and shut: parts += [fan(G[0]), fan(G[-1], flip=True)]
    return join(mat, parts, deg)

def ring(n, r=1., a0=0.): t = a0 + np.arange(n) * 2 * np.pi / n; return np.stack([np.cos(t), np.sin(t)], 1) * r
def tube(mat, P, r, n=6, **k): return sweep(mat, P, ring(n, r), **k)

def turned(mat, prof, n=24, deg=35, at=(0, 0, 0), axis=(0, 0, 1)):
    """prof: (radius, height) pairs turned about `axis`"""
    prof = np.asarray(prof, float); t = np.arange(n) * 2 * np.pi / n; R = basis(axis); G = np.stack([prof[None, :, 0] * np.cos(t)[:, None], prof[None, :, 0] * np.sin(t)[:, None], np.broadcast_to(prof[None, :, 1], (n, len(prof)))], -1)
    p = grid(mat, G, deg, wrapu=True); return p.moved(R, at)
def basis(axis, up=(0, 1, 0)):
    z = unit(A(axis, float)); up = A(up, float) if abs(z @ unit(A(up, float))) < .98 else A([1., 0, 0]); x = unit(np.cross(up, z)); return np.stack([x, np.cross(z, x), z], 1)

def block(mat, size, at=(0, 0, 0), R=None, e=4., n=4, deg=40):
    """a rounded block (a superellipsoid): size whole width, height, depth"""
    q = np.linspace(-1, 1, 2 * n + 1); V, F, m = [], [], 0
    for ax in range(3):
        for s in (-1, 1):
            a, b = np.meshgrid(q, q, indexing='ij'); P = np.zeros((*a.shape, 3)); P[..., ax] = s; P[..., (ax + 1) % 3] = a; P[..., (ax + 2) % 3] = b
            l = (np.abs(P) ** e).sum(-1, keepdims=True) ** (1 / e); v, f = sheet(P / l, flip=s < 0); V.append(v); F.append(f + m); m += len(v)
    return shaded(mat, np.concatenate(V) * A(size) / 2, np.concatenate(F), deg).moved(R, at)

def spline(P, n, closed=False):
    from scipy.interpolate import CubicSpline
    P = np.asarray(P, float); Q = np.r_[P, P[:1]] if closed else P; s = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(Q, axis=0), axis=1) ** .5, 1e-9))]
    f = CubicSpline(s, Q, bc_type='periodic' if closed else 'natural'); fine = f(np.linspace(0, s[-1], 800)); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))]
    t = np.linspace(0, l[-1], n + 1)[:-1] if closed else np.linspace(0, l[-1], n); return np.stack([np.interp(t, l, fine[:, k]) for k in range(P.shape[1])], 1)
def line(P, step):
    """straight pieces, a point each `step` metres and at every corner"""
    out = []
    for a, b in zip(P[:-1], P[1:]): m = max(1, int(round(np.linalg.norm(A(b) - A(a)) / step))); out += [A(a) + (A(b) - A(a)) * k / m for k in range(m)]
    return A(out + [A(P[-1])])
def rotx(a): c, s = np.cos(a), np.sin(a); return A([[1, 0, 0], [0, c, -s], [0, s, c]])
def roty(a): c, s = np.cos(a), np.sin(a); return A([[c, 0, s], [0, 1, 0], [-s, 0, c]])
