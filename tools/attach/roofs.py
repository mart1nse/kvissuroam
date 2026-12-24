#!/usr/bin/env python3
"""The map's own houses whose roofs are wrong, put right from a laser flight.

  python3 tools/attach/roofs.py <city folder> <laz folder> E0,N0,H0 x0,z0,x1,z1 [--write] [--skip x,z;x,z ...]

The Land Board's 3D houses are made by a program from an old flight; one in fifty in a small town is not as it is there: a
summer cottage with a corner drawn out to a spike 6 m tall, a shed as it was before it was rebuilt. Each house of the squares
between the two corners is held against the highest return of a newer flight a square metre (class 6, buildings). Where a
quarter of its roof is 1.5 m off and a plain roof (flat, one slope, a gable either way, a hip) over the same outline fits the
laser, its walls and roof are written anew in the square (public/data/<city>/sec), at the foot, colours and number it had. Where none
fits, corners that stand over the laser's roof come down to it. A house the flight does not show well stays, and one is made taller
only on a clean fit: boughs over a shed are read as roof too. Only prints without --write. Then houses.py for the squares it
names, as after a bake. --skip: houses that are Blender's.
"""
import argparse, glob, gzip, os, struct, sys, tempfile
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import shapely
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Polygon
from shapely.ops import split, unary_union

GRID0, S = -800, 640
OFF, SHARE = 1.5, 0.22          # a roof this far off (m) over this share of its metres is wrong


def tops(job):
    """The highest building return of each square metre of one sheet, in the game's metres."""
    import laspy
    f, (E0, N0, H0) = job
    with laspy.open(f) as l:
        h = l.header; x0, z0 = int(np.floor(h.mins[0] - E0)), int(np.floor(N0 - h.maxs[1])); w, d = int(h.maxs[0] - h.mins[0]) + 2, int(h.maxs[1] - h.mins[1]) + 2
        T = np.full((d, w), -99, np.float32)
        for c in l.chunk_iterator(6_000_000):
            m = np.asarray(c.classification) == 6
            np.maximum.at(T, ((N0 - np.asarray(c.y)[m] - z0).astype(int), (np.asarray(c.x)[m] - E0 - x0).astype(int)), (np.asarray(c.z)[m] - H0).astype(np.float32))
    return x0, z0, T


def read(f):
    b = gzip.open(f).read(); nv = struct.unpack('<8I', b[:32])[4]
    h, s, d = (321, 640, 1281) if len(b) > 32 + 321 * 321 * 2 + 640 * 640 + 1281 * 1281 else (161, 320, 641)
    o = 32 + h * h * 2 + s * s + d * d
    def take(t, n, at): return np.frombuffer(b, t, nv * n, o + nv * at).reshape(nv // 3, 3, n)
    return b, o, nv, dict(p=take('<i2', 3, 0), n=take('i1', 3, 6), c=take('u1', 3, 9), k=take('u1', 1, 12), b=take('<i2', 1, 13))


def write(f, b, o, nv, keep, new):
    Q = {k: np.concatenate([v[keep], *[n[k] for n in new]]) for k, v in b[1].items()}; n = len(Q['p']) * 3; h = bytearray(b[0][:32]); struct.pack_into('<I', h, 16, n)
    body = b''.join(Q[k].astype(t).tobytes() for k, t in (('p', '<i2'), ('n', 'i1'), ('c', 'u1'), ('k', 'u1'), ('b', '<i2')))
    open(f, 'wb').write(gzip.compress(bytes(h) + b[0][32:o] + body + b[0][o + nv * 15:], 9, mtime=0))


def parts(p, base):
    """The numbers of the triangles of each house: one number (its foot's height) and corners over one another."""
    n = len(p); key, inv = np.unique(np.c_[p.reshape(-1, 3)[:, [0, 2]], np.repeat(base, 3)], axis=0, return_inverse=True); m = len(key)
    near = cKDTree(key * (1, 1, 1000)).query_pairs(6, output_type='ndarray')          # (a wall and its roof may miss each other by a few steps of 5 cm)
    a, b = np.r_[np.repeat(np.arange(n), 3), near[:, 0] + n], np.r_[inv.ravel() + n, near[:, 1] + n]; g = coo_matrix((np.ones(len(a)), (a, b)), shape=(n + m, n + m))
    lab = connected_components(g, directed=False)[1][:n]; order = np.argsort(lab, kind='stable')
    return np.split(order, np.flatnonzero(np.diff(lab[order])) + 1)


def heights(tris, X, Z):
    """How high a set of triangles stands over each point (-99 where none is)."""
    Y = np.full(X.shape, -99.0)
    for (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) in tris:
        d = (x2 - x1) * (z3 - z1) - (x3 - x1) * (z2 - z1)
        if abs(d) < 1e-6: continue
        u, v = ((X - x1) * (z3 - z1) - (x3 - x1) * (Z - z1)) / d, ((x2 - x1) * (Z - z1) - (X - x1) * (z2 - z1)) / d; m = (u >= 0) & (v >= 0) & (u + v <= 1)
        Y[m] = np.maximum(Y[m], (y1 + u * (y2 - y1) + v * (y3 - y1))[m])
    return Y


def fit(A, h):
    """Least squares twice, the second time without what the first is a metre off."""
    k = np.ones(len(h), bool)
    for _ in range(3):
        q = np.linalg.lstsq(A[k], h[k], rcond=None)[0]; r = np.abs(A @ q - h); k = r < max(0.6, np.median(r) * 2.5)
        if k.sum() < 6: break
    return q, r


def roof(U, V, h, L, W):
    """The plain roof that fits best: (its error, its height at any (u, v), the lines it is folded along)."""
    one = np.ones(len(h)); out = []
    def add(q, r, H, folds, cost, ok=True):
        if ok: out.append((np.mean(np.minimum(r, 2)) + cost, float(np.mean(r < 0.7)), H, folds))
    q, r = fit(np.c_[one], h); add(q, r, lambda u, v, q=q: q[0] + 0 * u, [], 0)
    q, r = fit(np.c_[one, U, V], h); add(q, r, lambda u, v, q=q: q[0] + q[1] * u + q[2] * v, [], 0.05, abs(q[1]) + abs(q[2]) < 1)
    B = L + W
    for turned, (P, w) in enumerate(((V, W), (U, L))):
        for c in np.arange(-0.25, 0.26, 0.05) * w:
            q, r = fit(np.c_[one, -np.abs(P - c)], h); add(q, r, (lambda u, v, q=q, c=c, t=turned: q[0] - q[1] * np.abs((u if t else v) - c)), [((c, -B), (c, B)) if turned else ((-B, c), (B, c))], 0.08 + 0.1 * abs(c) / w, 0.12 < q[1] < 2)
    e = (L - W) / 2
    q, r = fit(np.c_[one, -np.maximum(np.abs(V), np.abs(U) - e)], h)
    add(q, r, lambda u, v, q=q: q[0] - q[1] * np.maximum(np.abs(v), np.abs(u) - e), [((-B, 0), (B, 0))] + [((s * (e - B), t * -B), (s * (e + B), t * B)) for s in (-1, 1) for t in (-1, 1)], 0.12, 0.12 < q[1] < 2)
    return min(out, key=lambda a: a[0])


def main():
    a = argparse.ArgumentParser(); a.add_argument('city'); a.add_argument('laz'); a.add_argument('frame'); a.add_argument('box'); a.add_argument('--write', action='store_true'); a.add_argument('--skip', default=''); a = a.parse_args()
    frame = tuple(map(float, a.frame.split(','))); x0, z0, x1, z1 = map(float, a.box.split(',')); skip = [tuple(map(float, s.split(','))) for s in a.skip.split(';') if s]
    cache = os.path.join(tempfile.gettempdir(), 'roofs-' + os.path.basename(os.path.abspath(a.laz)) + '.npy')
    if not os.path.exists(cache):
        with ProcessPoolExecutor(3) as pool: got = list(pool.map(tops, [(f, frame) for f in sorted(glob.glob(a.laz + '/*.laz'))]))
        gx, gz = min(g[0] for g in got), min(g[1] for g in got); T = np.full((max(g[1] + g[2].shape[0] for g in got) - gz + 1, max(g[0] + g[2].shape[1] for g in got) - gx + 1), -99, np.float32); T[0, 0], T[0, 1] = gx, gz
        for x, z, t in got: q = T[z - gz + 1:z - gz + 1 + t.shape[0], x - gx:x - gx + t.shape[1]]; np.maximum(q, t, out=q)
        np.save(cache, T)
    T = np.load(cache); gx, gz = int(T[0, 0]), int(T[0, 1]) - 1; T[0, :2] = -99; squares, seen, wrong, mended = [], 0, 0, 0
    for f in sorted(glob.glob(a.city + '/sec/*.kvs')):
        sx, sz = map(int, os.path.basename(f)[:-4].split('_')); ox, oz = GRID0 + sx * S, GRID0 + sz * S
        if ox + S <= x0 or ox >= x1 or oz + S <= z0 or oz >= z1: continue
        raw, o, nv, D = read(f)
        if not nv: continue
        P = D['p'] * np.array([.05, .01, .05]) + np.array([ox, 0, oz]); base = D['b'][:, 0, 0]; kind = D['k'][:, 0, 0]; keep, new = np.ones(len(P), bool), []
        for i in parts(D['p'], base):
            r = i[kind[i] == 1]; w = i[kind[i] != 1]
            if not len(r) or not len(w) or np.ptp(P[i][..., 1]) < 1.5: continue          # (a canopy on posts stands on its own lowest point)
            q = P[r]; X, Z = np.meshgrid(np.arange(np.floor(q[..., 0].min()) + .5, q[..., 0].max()), np.arange(np.floor(q[..., 2].min()) + .5, q[..., 2].max()))
            jj, ii = (Z - gz).astype(int), (X - gx).astype(int)
            if not X.size or jj.min() < 0 or ii.min() < 0 or jj.max() >= T.shape[0] or ii.max() >= T.shape[1]: continue
            Y = heights(q, X, Z); L = T[jj, ii]; on = Y > -90; have = on & (L > -90); seen += 1
            if have.sum() < 16 or have.sum() < 0.6 * on.sum() or min(jj.min(), ii.min()) < 1 or jj.max() + 1 >= T.shape[0] or ii.max() + 1 >= T.shape[1]: continue
            M = np.max([T[jj + a, ii + b] for a in (-1, 0, 1) for b in (-1, 0, 1)], 0); spike = lambda Y: ((Y - M)[have] > 1.6).sum()          # (metres that stand well over all the laser saw round them)
            if np.mean(np.abs(Y - L)[have] > OFF) < SHARE and spike(Y) < 3: continue
            cx, cz = X[on].mean(), Z[on].mean(); wrong += 1; was = np.mean(np.minimum(np.abs(Y - L)[have], 2)); say = f'{sx}_{sz} base {base[i[0]]} at {cx:.0f}, {cz:.0f}: {on.sum()} m2, {np.abs(Y - L)[have].max():.1f} m off at most'
            if any(np.hypot(cx - x, cz - z) < 14 for x, z in skip): print(say, '- Blender\'s'); continue
            G = unary_union([Polygon(t[:, [0, 2]]).buffer(0.03, join_style=2) for t in q]).buffer(-0.03, join_style=2).simplify(0.15)
            if G.geom_type != 'Polygon' or len(G.interiors): print(say, '- left (its outline)'); continue
            R = np.array(G.minimum_rotated_rectangle.exterior.coords)[:4]; e = R[1] - R[0], R[2] - R[1]; e = max(e, key=np.linalg.norm); ln = np.linalg.norm(e); d = e / ln; n = np.array([-d[1], d[0]]); c = R.mean(0)
            C = np.c_[X[have], Z[have]] - c; near = shapely.contains_xy(G.buffer(-0.45), X[have], Z[have]) if G.area > 30 else np.ones(len(C), bool); wd = np.ptp((R - c) @ n)
            if near.sum() < 12: print(say, '- left (small)'); continue
            err, good, H, folds = roof((C @ d)[near], (C @ n)[near], L[have][near].astype(float), ln, wd); foot = P[i][..., 1].min()
            higher = np.median((L - Y)[have]) > 0.3
            if good < (0.9 if higher else 0.72) or err > was - (0.04 if spike(Y) > 2 else 0.25):
                v = P[i].reshape(-1, 3).copy(); up = v[:, 1] > foot + 1.5; ground = np.array([T[int(z - gz) - 1:int(z - gz) + 2, int(x - gx) - 1:int(x - gx) + 2].max() for x, _, z in v]); down = up & (ground > foot + 1) & (v[:, 1] > ground + 0.7)
                v[down, 1] = ground[down]; v = v.reshape(-1, 3, 3); Yn = heights(v[kind[i] == 1], X, Z); now = np.mean(np.minimum(np.abs(Yn - L)[have], 2))
                if not down.any() or now > was - (0 if spike(Yn) < spike(Y) / 2 else 0.12): print(say, f'- left (no plain roof: {good:.2f}, {err:.2f} for {was:.2f})'); continue
                N = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); old = np.cross(P[i][:, 1] - P[i][:, 0], P[i][:, 2] - P[i][:, 0]); size = np.linalg.norm(N, axis=1); ok = size > 0.02; side = np.sign((old * D['n'][i][:, 0]).sum(1)); N = N * side[:, None] / np.maximum(1e-9, size)[:, None]
                new.append(dict(p=np.round((v - np.array([ox, 0, oz])) / np.array([.05, .01, .05]))[ok], n=np.repeat(np.round(N * 127)[:, None], 3, 1)[ok], **{k: D[k][i][ok] for k in 'ckb'})); keep[i] = False; mended += 1
                print(say, f'- mended: corners down, {v[..., 1].max() - foot:.1f} m tall ({P[i][..., 1].max() - foot:.1f}), {now:.2f} for {was:.2f}'); continue
            loc = Polygon((np.array(G.exterior.coords) - c) @ np.c_[d, n]); pieces = [loc]; lines = [LineString(l) for l in folds]
            for l in lines: pieces = [s for p in pieces for s in split(p, l).geoms]
            up = lambda u, v: max(foot + 1.8, float(H(u, v)) - 0.1); tris, kinds = [], []; back = lambda u, v, y: np.array([c[0] + u * d[0] + v * n[0], y, c[1] + u * d[1] + v * n[1]])
            for p in pieces:
                m = p.representative_point(); g = 0.01; hu, hv = (H(m.x + g, m.y) - H(m.x, m.y)) / g, (H(m.x, m.y + g) - H(m.x, m.y)) / g; h0 = float(H(m.x, m.y)) - 0.1      # (each piece one plane, so its corners agree on the folds)
                for t in shapely.constrained_delaunay_triangles(p).geoms: tris.append([back(u, v, max(foot + 1.8, h0 + hu * (u - m.x) + hv * (v - m.y))) for u, v in list(t.exterior.coords)[:3]]); kinds.append(1)
            ring = np.array(shapely.geometry.polygon.orient(loc).exterior.coords)
            for s, t in zip(ring[:-1], ring[1:]):
                cut = sorted({0.0, 1.0, *[LineString([s, t]).project(x) / np.linalg.norm(t - s) for l in lines if (x := LineString([s, t]).intersection(l)).geom_type == 'Point']}); pt = [s + (t - s) * k for k in cut]
                for m, k in zip(pt[:-1], pt[1:]):
                    if np.linalg.norm(k - m) < 0.02: continue
                    a0, a1, b0, b1 = back(*m, foot), back(*k, foot), back(*m, up(*m)), back(*k, up(*k)); tris += [[a0, a1, b1], [a0, b1, b0]]; kinds += [0, 0]
            t = np.array(tris); kinds = np.array(kinds); N = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); N /= np.maximum(1e-9, np.linalg.norm(N, axis=1))[:, None]
            mid = t.mean(1) - np.array([0, 0, 0]); out = np.where(kinds == 1, N[:, 1], 0.0)
            for j in np.flatnonzero(kinds == 0): out[j] = 1 if not G.contains(shapely.Point(mid[j, 0] + N[j, 0] * 0.05, mid[j, 2] + N[j, 2] * 0.05)) else -1
            old = np.cross(P[r][:, 1] - P[r][:, 0], P[r][:, 2] - P[r][:, 0])[:, 1]; wind = 1 if (old * D['n'][r][:, 0, 1]).sum() > 0 else -1                 # (which way round the bake lists a triangle's corners)
            flip = np.sign(out) != wind; N[out < 0] *= -1; t[flip] = t[flip][:, ::-1]
            tint = {1: np.median(D['c'][r].reshape(-1, 3), 0), 0: np.median(D['c'][w].reshape(-1, 3), 0)}; pq = np.round((t - np.array([ox, 0, oz])) / np.array([.05, .01, .05]))
            if np.abs(pq).max() > 32767: print(say, '- left (out of the square)'); continue
            new.append(dict(p=pq, n=np.repeat(np.round(N * 127)[:, None], 3, 1), c=np.array([[tint[k]] * 3 for k in kinds]), k=np.repeat(np.where(kinds == 1, 1, np.bincount(kind[w]).argmax())[:, None, None], 3, 1), b=np.full((len(t), 3, 1), base[i[0]]))); keep[i] = False; mended += 1
            print(say, f'- mended: {("flat or one slope", "a gable")[len(folds) == 1] if len(folds) < 2 else "a hip"}, {t[..., 1].max() - foot:.1f} m tall ({P[i][..., 1].max() - foot:.1f}), {good:.2f}')
        if new:
            squares.append(f'{sx}_{sz}')
            if a.write: write(f, (raw, D), o, nv, keep, new)
    print(seen, 'houses,', wrong, 'wrong,', mended, 'mended in', ' '.join(squares) or 'none', '' if a.write else '(nothing written)')


if __name__ == '__main__': main()
