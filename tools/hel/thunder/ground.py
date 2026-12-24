"""The Thunder course's own ground in the city's map squares (tools/hel/thunder/README.md, step 5).

The city's bake reads the 1 m terrain model at the map's 2 m nodes and levels a road from side to side; the course is wider than any road of
the map, goes over kerbs, medians and tram beds that were not there in 1997, and under bridges the terrain model takes for ground. Here, in the
squares the course lies in:
 - at each station the ground between the two edges is one even curve across, fitted to the city's 1 m terrain model (kerbs and medians, 10 to 15 cm of
   it, fall out of the fit), evened along the course over some metres; under today's bridges it goes straight from one side to the other;
 - that surface goes on for BESIDE metres past each edge, so the walls stand on it and nothing creases under them, and eases into the map's
   own ground over FADE metres more;
 - the surface grid is tarmac from edge to edge (and to the walls' foot);
 - the building-site hall that stands on the course today (HALL) goes, walls, roof and obstacle;
 - thunder-shape.json gets each station's height and tilt as the game reads them afterwards;
 - the trenches of the tram's works beside the course, open when the terrain model was flown in 2021 (TRENCHES), are filled from their edges: a street and a level
   field since;
 - Itäväylä's bridge over the course (`spans`, in vectors.json): its two roads reach back to where the ground is as high as they are, and the wide
   ramp beside them, newer than the 2008 laser flight the city's bridges are read from, stands at the terrain model of 2021's 12 to 13 m, not on the road.
Run after a bake of these squares, before the city's houses and walks are laid on them. A second run changes nothing that matters (the course is
fitted to the terrain model, not to the squares).

  python3 tools/hel/thunder/ground.py heights.npz [check]
"""
import gzip
import json
import os
import struct
import sys

import numpy as np
from affine import Affine
from rasterio import features
from scipy import ndimage
from scipy.spatial import cKDTree
from shapely import contains_xy
from shapely.geometry import MultiPoint, Point, Polygon, box

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import foot  # noqa: E402
import heights  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
HEL = f'{ROOT}/public/data/hel'
SHAPE = f'{ROOT}/src/world/hel/thunder-shape.json'
SX, SZ = range(1, 5), range(12, 16)
S, G0, RES = 640, -800, 2.0
BESIDE, FADE = 2.0, 6.0
# the stations where the terrain model does not show the road: under today's bridges (three footbridges, the metro twice, the metro station with its
# viaducts), and a trench of the tram's works that was open in 2021
UNDER = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'course.json')))['under']
ALONG = (3.0, 5.0, 8.0)                 # stations the height, the tilt and the hollow are evened over
HALL = [(1309, 8298, 1352, 8333)]       # x0, z0, x1, z1: a house whose middle is in one of these and that touches the course goes
TRENCHES = [(1398, 8166, 1536, 8284, 2.25)]     # x0, z0, x1, z1 and the height (m) under which the ground there is a hole
CHECK = 'check' in sys.argv[2:]
smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


def course():
    d = json.load(open(SHAPE))
    return np.array(d['L'], float), np.array(d['R'], float)


def filled(H, X, Z):
    """The heights with TRENCHES filled: each hole and 6 m round it laid as a skin stretched from the ground about it."""
    H = H.copy()
    for a, b, c, d, y in TRENCHES:
        i0, i1 = np.searchsorted(Z[:, 0], (b, d))
        j0, j1 = np.searchsorted(X[0], (a, c))
        h = H[i0:i1, j0:j1]
        hole = ndimage.binary_dilation(h < y, iterations=3)
        hole[[0, -1]] = hole[:, [0, -1]] = False
        h[hole] = np.median(h[~hole])
        for _ in range(1500):
            h[1:-1, 1:-1] = np.where(hole[1:-1, 1:-1], (h[:-2, 1:-1] + h[2:, 1:-1] + h[1:-1, :-2] + h[1:-1, 2:]) / 4, h[1:-1, 1:-1])
        print(f'a trench filled: {int(hole.sum())} nodes, now {h[hole].min():.2f} to {h[hole].max():.2f} m')
    return H


def even(v, s):
    return ndimage.gaussian_filter1d(v, s, axis=0, mode='wrap')


def fitted(L, R, at):
    """Height, tilt and hollow across the course at each station: y = c0 + c1 q + c2 q2, q metres to the right of the middle."""
    n = len(L)
    M, w = (L + R) / 2, np.hypot(*(R - L).T)
    u = (R - L) / w[:, None]
    c = np.zeros((n, 3))
    for i in range(n):
        q = np.linspace(-w[i] / 2 + 0.6, w[i] / 2 - 0.6, 33)
        y = at(M[i, 0] + u[i, 0] * q, M[i, 1] + u[i, 1] * q)
        A = np.c_[np.ones_like(q), q, (q * q - (w[i] ** 2) / 12)]
        g = np.ones_like(q)
        for _ in range(8):              # (a median's kerb is an outlier, not the road's shape)
            k = np.linalg.lstsq(A * g[:, None] ** 0.5, y * g ** 0.5, rcond=None)[0]
            r = np.abs(A @ k - y)
            g = 1 / np.maximum(r, 0.03)
        k[2] = np.clip(k[2], -0.006, 0.006)
        k[0] -= k[2] * w[i] ** 2 / 12
        c[i] = k
    for a, b in UNDER:
        t = np.linspace(0, 1, b - a + 1)[:, None]
        c[a:b + 1] = c[a] * (1 - t) + c[b] * t
    c[:, 1] = np.clip(c[:, 1], -0.07, 0.07)
    return M, u, w, np.stack([even(c[:, k], s) for k, s in enumerate(ALONG)], 1)


def surface(M, u, w, c, x, z, reach):
    """The course's own ground at points x, z, and how far each is outside its edge (inf where none is within reach)."""
    n = len(M)
    xy = np.stack([x, z], 1)
    d, k = cKDTree(M).query(xy, distance_upper_bound=w.max() / 2 + reach + 2)
    ok = np.isfinite(d)
    k = np.where(ok, k, 0)
    t = np.roll(M, -1, 0) - np.roll(M, 1, 0)
    t /= np.hypot(*t.T)[:, None]
    f = k + np.clip(((xy - M[k]) * t[k]).sum(1) / 2.0, -1, 1)
    a = np.floor(f).astype(int)
    e = f - a
    to = lambda v: v[a % n] * (1 - e) + v[(a + 1) % n] * e
    q = (xy[:, 0] - to(M[:, 0])) * to(u[:, 0]) + (xy[:, 1] - to(M[:, 1])) * to(u[:, 1])
    half = to(w) / 2
    out = np.abs(q) - half
    p = np.clip(q, -half, half)         # (past the edge the curve goes on straight, as it leaves the edge)
    y = to(c[:, 0]) + to(c[:, 1]) * q + to(c[:, 2]) * (p * p + 2 * p * (q - p))
    return y, np.where(ok, out, np.inf)


# Itäväylä over the course: [x, z] along each road's middle and half its width there. The ramp takes the place of three pieces the laser of 2008 knew
# nothing of (a 15 m stretch of the ramp, its footway, a stair that came down in the middle of the course)
RIGHT = 1                               # (a railing's side: to the right along the road's own points)
WEST = {'Itäväylä 1': ([1804.38, 8012.66], [1790.2, 8008.9]), 'Itäväylä 2': ([1801.35, 8024.75], [1784.6, 8020.3])}
RAMP = [(1784.6, 8026.6, 8.2), (1799.0, 8031.0, 8.2), (1814.0, 8035.0, 8.2), (1832.0, 8039.6, 8.0), (1856.0, 8046.0, 6.4), (1880.0, 8052.2, 4.6), (1898.0, 8056.6, 3.4)]


def spans(dem):
    f = f'{HEL}/vectors.json'
    v = json.load(open(f))
    decks, done = [], 0
    A, B = np.meshgrid((-1.5, 0, 1.5), (-1.5, 0, 1.5))
    level = lambda x, z: round(float(np.median(dem(x + A.ravel(), z + B.ravel()))), 2)
    for d in v['decks']:
        p = d['pts']
        if d.get('n') == 'silta' and all(1780 < q[0] < 1900 and 8000 < q[1] < 8058 for q in p):
            continue
        for end, back in WEST.values():
            for at in (0, -1):
                if abs(p[at][0] - end[0]) + abs(p[at][1] - end[1]) < 0.1:
                    y = level(*back)
                    p.insert(0 if at == 0 else len(p), [*back, y, y])
                    for k in ('rs', 'ws'):
                        if k in d:
                            d[k].insert(0 if at == 0 else len(d[k]), d[k][at])
                    done += 1
        if d.get('n') == 'Itäväylä' and p[0][0] < 1800 and p[0][1] > 8015:      # (no railing between it and the ramp beside it)
            d['rs'] = [r if q[0] > 1893 else r & ~RIGHT for r, q in zip(d['rs'], p)]
        decks.append(d)
    if done:
        ys = [level(x, z) if x < 1850 else None for x, z, _ in RAMP]
        last = [i for i, y in enumerate(ys) if y is not None][-1]
        far = 13.9                                      # (Itäväylä's own height where the ramp joins it)
        for i in range(last + 1, len(ys)):
            t = (RAMP[i][0] - RAMP[last][0]) / (RAMP[-1][0] - RAMP[last][0])
            ys[i] = round(ys[last] + (far - ys[last]) * t, 2)
        decks.append({'k': 1, 'hw': 8.2, 'pts': [[x, z, y, y] for (x, z, _), y in zip(RAMP, ys)], 'rs': [RIGHT] * len(RAMP), 'n': 'Itäväylän ramppi',
                      'ws': [w for _, _, w in RAMP], 'b': 'girder', 'land': 1})
        for r in v['roads']:                              # (the ramp's own road is on it, not on the ground under it)
            q = r['pts']
            if not r.get('e') and abs(q[0][0] - 1814) < 1.5 and abs(q[0][1] - 8035) < 1.5 and abs(q[-1][0] - 1898) < 1.5:
                r['e'] = 1
        v['decks'] = decks
        json.dump(v, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
        print('Itäväylä: ', done, 'ends moved back, the ramp at', ys)


def main():
    g = np.load(sys.argv[1])
    D, dx, dz, st = g['h'].astype(float), float(g['x0']), float(g['z0']), float(g['step'])
    dem = lambda x, z: ndimage.map_coordinates(D, [(np.asarray(z) - dz) / st, (np.asarray(x) - dx) / st], order=1, mode='nearest')
    meta = json.load(open(f'{HEL}/meta.json'))
    Q, OFF = meta['height']['scale'], meta['height']['offset']
    HN, SN, DN = meta['height']['n'], meta['surface']['n'], meta['sdf']['n']
    dres, dmin, dspan = meta['sdf']['res'], meta['sdf']['min'], meta['sdf']['max'] - meta['sdf']['min']
    L, R = course()
    M, u, w, c = fitted(L, R, dem)
    inner, outer = sorted((Polygon(L), Polygon(R)), key=lambda p: p.area)
    ring = outer.buffer(0).difference(inner.buffer(0))
    names = [(sx, sz) for sz in SZ for sx in SX if os.path.exists(f'{HEL}/sec/{sx}_{sz}.kvs')]
    raw = {k: gzip.open(f'{HEL}/sec/{k[0]}_{k[1]}.kvs').read() for k in names}
    x0, z0 = G0 + SX[0] * S, G0 + SZ[0] * S
    W, H_ = len(SX) * (HN - 1) + 1, len(SZ) * (HN - 1) + 1
    H = np.full((H_, W), np.nan)
    for (sx, sz), r in raw.items():
        a, b = (sz - SZ[0]) * (HN - 1), (sx - SX[0]) * (HN - 1)
        H[a:a + HN, b:b + HN] = np.frombuffer(r, '<u2', HN * HN, 32).reshape(HN, HN) * Q + OFF
    X, Z = np.meshgrid(x0 + np.arange(W) * RES, z0 + np.arange(H_) * RES)
    y, out = surface(M, u, w, c, X.ravel(), Z.ravel(), BESIDE + FADE)
    y, out = y.reshape(X.shape), out.reshape(X.shape)
    wgt = smooth(1 - (out - BESIDE) / FADE)
    full = filled(H, X, Z)
    new = np.where(np.isfinite(out) & (wgt > 0), full + wgt * (y - full), full)
    if np.isnan(new[wgt > 0]).any():
        sys.exit('a map square under the course is missing')
    ch = np.nan_to_num(np.abs(new - H))
    print(f'heights: {int((ch > 0.05).sum())} nodes change by over 5 cm, {int((ch > 0.5).sum())} by over half a metre, most {ch.max():.2f} m')
    hq = np.clip(np.round((np.nan_to_num(new) - OFF) / Q), 0, 65535).astype('<u2')
    ground = hq * Q + OFF
    read = lambda A, x, z: ndimage.map_coordinates(A, [(np.asarray(z) - z0) / RES, (np.asarray(x) - x0) / RES], order=1, mode='nearest')
    under = np.zeros(len(M), bool)
    for a, b in UNDER:
        under[a:b + 1] = True
    err = read(ground, *M.T) - dem(*M.T)
    print(f"the middle against the terrain model, those stations left out: {np.sqrt((err[~under] ** 2).mean()):.3f} m rms, most {np.abs(err[~under]).max():.2f}")
    up = np.gradient(even(read(ground, *M.T), 2)) / 2 * 100
    print(f'steepest up {up.max():.1f} % at {int(up.argmax())}, down {up.min():.1f} % at {int(up.argmin())}; tilt {c[:, 1].min() * 100:.1f} to {c[:, 1].max() * 100:.1f} %')
    if CHECK:
        return
    spans(dem)
    paved = ring.buffer(1.0)
    free = Polygon(outer.exterior).buffer(0.3).difference(inner.buffer(-0.3))
    for (sx, sz), r in raw.items():
        X0, Z0 = G0 + sx * S, G0 + sz * S
        if not box(X0, Z0, X0 + S, Z0 + S).intersects(ring.buffer(12)):
            continue
        a, b = (sz - SZ[0]) * (HN - 1), (sx - SX[0]) * (HN - 1)
        body = bytearray(r)
        body[32:32 + HN * HN * 2] = np.ascontiguousarray(hq[a:a + HN, b:b + HN]).tobytes()
        o = 32 + HN * HN * 2
        sur = np.frombuffer(r, 'u1', SN * SN, o).reshape(SN, SN).copy()
        gx, gz = np.meshgrid(X0 + np.arange(SN) + 0.5, Z0 + np.arange(SN) + 0.5)
        sur[contains_xy(paved, gx, gz)] = 1
        body[o:o + SN * SN] = sur.tobytes()
        o += SN * SN
        nv, nt = struct.unpack_from('<2I', r, 16)
        sdf = np.frombuffer(r, 'u1', DN * DN, o).reshape(DN, DN).copy()
        body, nv, gone = hall(body, sdf, o, nv, nt, X0, Z0, ring, dres, dmin, dspan, DN)
        t0 = o + DN * DN + nv * 15
        tr = np.frombuffer(bytes(body), '<f4', nt * 6, t0).reshape(-1, 6).copy()
        if nt:
            mv = read(ground, tr[:, 0], tr[:, 2]) - read(H, tr[:, 0], tr[:, 2])
            tr[:, 1] += np.where(np.abs(mv) > 0.02, mv, 0)
            body[t0:t0 + nt * 24] = tr.astype('<f4').tobytes()
        inside = int(contains_xy(free, tr[:, 0].astype(float), tr[:, 2].astype(float)).sum()) if nt else 0
        with open(f'{HEL}/sec/{sx}_{sz}.kvs', 'wb') as f:
            f.write(gzip.compress(bytes(body), 6, mtime=0))
        print(f'{sx}_{sz}: {gone} triangles of the hall go, {inside} trees stand inside the course' + (' (the bake left them there: the game takes them out)' if inside else ''))
    d = json.load(open(SHAPE))
    d['y'] = np.round(read(ground, *M.T), 3).tolist()
    d['tilt'] = np.round(c[:, 1], 4).tolist()
    json.dump(d, open(SHAPE, 'w'), separators=(',', ':'))
    foot.write()
    heights.write()


def hall(body, sdf, o, nv, nt, X0, Z0, ring, dres, dmin, dspan, DN):
    """The houses of HALL out of a square: their triangles, and the obstacle field round them made again from the houses and trees left."""
    b0 = o + DN * DN
    pq = np.frombuffer(bytes(body), '<i2', nv * 3, b0).reshape(-1, 3)
    if not nv:
        return body, nv, 0
    P = np.c_[pq[:, 0] * 0.05 + X0, pq[:, 2] * 0.05 + Z0].reshape(-1, 3, 2)
    mid = P.mean(1)
    base = np.frombuffer(bytes(body), '<i2', nv, b0 + nv * 13).reshape(-1, 3)[:, 0]
    drop = np.zeros(len(P), bool)
    for x0, z0, x1, z1 in HALL:
        near = (mid[:, 0] > x0) & (mid[:, 0] < x1) & (mid[:, 1] > z0) & (mid[:, 1] < z1)
        for v in np.unique(base[near]):
            of = near & (base == v)
            if MultiPoint(P[of].reshape(-1, 2)).convex_hull.intersects(ring.buffer(-0.3)):
                drop |= of
    if not drop.any():
        return body, nv, 0
    keep = np.repeat(~drop, 3)
    parts, at = [], b0
    for size in (6, 3, 3, 1, 2):
        parts.append(np.frombuffer(bytes(body), 'u1', nv * size, at).reshape(nv, size)[keep].tobytes())
        at += nv * size
    # the obstacle field, over the hall's box and 13 m round it, at a quarter of a metre
    lo, hi = P[drop].reshape(-1, 2).min(0) - 13, P[drop].reshape(-1, 2).max(0) + 13
    c0, r0 = np.maximum(np.floor((lo - (X0, Z0)) / dres).astype(int), 0)
    c1, r1 = np.minimum(np.ceil((hi - (X0, Z0)) / dres).astype(int), DN - 1)
    pad = 16.0
    nx, nz = int((c1 - c0) * dres / 0.25 + 2 * pad / 0.25) + 1, int((r1 - r0) * dres / 0.25 + 2 * pad / 0.25) + 1
    ax, az = X0 + c0 * dres - pad - 0.125, Z0 + r0 * dres - pad - 0.125
    win = box(ax, az, ax + nx * 0.25, az + nz * 0.25)
    left = [(Polygon(t), 1) for t in P[~drop] if abs((t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[1, 1] - t[0, 1]) * (t[2, 0] - t[0, 0])) > 0.02 and win.intersects(box(*t.min(0), *t.max(0)))]
    tr = np.frombuffer(bytes(body), '<f4', nt * 6, b0 + nv * 15).reshape(-1, 6)
    left += [(Point(t[0], t[2]).buffer(min(0.45, max(0.14, 0.035 * t[3])), 6), 1) for t in tr if ax < t[0] < ax + nx * 0.25 and az < t[2] < az + nz * 0.25]
    occ = features.rasterize(left, (nz, nx), transform=Affine(0.25, 0, ax, 0, 0.25, az), all_touched=True) > 0 if left else np.zeros((nz, nx), bool)
    sd = (ndimage.distance_transform_edt(~occ) - ndimage.distance_transform_edt(occ)) * 0.25 if occ.any() else np.full(occ.shape, 99.0)
    k = int(pad / 0.25)
    sd = sd[k::2, k::2][:r1 - r0 + 1, :c1 - c0 + 1]
    fresh = np.clip(np.round((sd - dmin) / dspan * 255), 0, 255).astype('u1')
    was = sdf[r0:r1 + 1, c0:c1 + 1]
    sdf[r0:r1 + 1, c0:c1 + 1] = np.maximum(was, fresh)
    body[o:o + DN * DN] = sdf.tobytes()
    end = b0 + nv * 15
    body = bytearray(bytes(body[:b0]) + b''.join(parts) + bytes(body[end:]))
    nv = int(keep.sum())
    struct.pack_into('<I', body, 16, nv)
    return body, nv, int(drop.sum())


if __name__ == '__main__':
    main()
