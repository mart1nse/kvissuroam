"""The autocross track's real ground in the map's squares 21_6 and 22_6 (tools/tapa/cross/README.md).

The town's bake read the national 1 m terrain model at the map's 2 m nodes: the jumps are in it, but the banks beside the
course, the walls of what is dug out of the infield and the tops of the mounds are rounded off, by up to 1.9 m, and the
old lanes lie over it as roads. Here, inside the track's own outline:
 - every 2 m node is fitted to the laser's ground (lidar.py) so that what the game reads between the nodes lies nearest to
   it (6 cm rms: banks half a metre high and a stride wide are what a 2 m grid cannot hold);
 - across the course the ground is one even curve from border to border at each metre (its height, its tilt, its hollow),
   evened along the course over a metre or two: jumps and banked bends stay, a clod does not;
 - all of it eases into the map's own ground over the last FADE metres inside the outline, so nothing outside changes;
 - the map's lanes over the track go (they are another year's), what is left of them outside stays;
 - the wheels' surface is gravel on the course and on every bare lane (paint.py's mask of bare ground), grass elsewhere.
Trees stand on the ground as it is after it. Run after a new bake of the two squares, then paint.py.

  python3 tools/tapa/cross/ground.py [check]
"""
import glob
import gzip
import json
import os
import struct
import sys

import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lidar  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
TLN = f'{ROOT}/public/data/tln'
OUTLINE = [[13118, 3300], [13240, 3270], [13480, 3236], [13560, 3240], [13592, 3380], [13580, 3500], [13500, 3560], [13470, 3664], [13360, 3664], [13240, 3560], [13118, 3530]]
FADE = 12.0
LANES = {138814, 138815, 138816, 138817, 138818, 138819, 138820, 138821, 138824, 138825, 138826, 138828, 136465, 137109, 137133}
ALONG, TILT = 0.9, 1.6                      # m, how far the course's height and its tilt are evened along it
Q, OFF, HN, SN, SDFN, S, G0, RES = 0.01, -100.0, 321, 640, 1281, 640, -800, 2.0
SX, SZ = (21, 22), 6
CHECK = 'check' in sys.argv[1:]
smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


def inside(x, z, ring=OUTLINE):
    x, z, r = np.asarray(x, float), np.asarray(z, float), np.zeros(np.shape(x), bool)
    for (ax, az), (bx, bz) in zip(ring, ring[1:] + ring[:1]):
        if az != bz:
            r ^= ((az > z) != (bz > z)) & (x < (bx - ax) * (z - az) / (bz - az) + ax)
    return r


def fit(g, step):
    """the nodes, `step` apart, whose reading between them lies nearest to the cells of g"""
    k = int(round(step / lidar.R))
    h, w = g.shape

    def base(m, n):
        t = (np.arange(m) + 0.5) / k
        i = np.minimum(np.floor(t).astype(int), n - 2)
        f = t - i
        return sparse.csr_matrix((np.r_[1 - f, f], (np.r_[np.arange(m), np.arange(m)], np.r_[i, i + 1])), (m, n))
    bx, bz = base(w, w // k + 1), base(h, h // k + 1)
    solve = lambda b: splu((b.T @ b + 1e-6 * sparse.eye(b.shape[1])).tocsc()).solve
    return solve(bx)(solve(bz)(bz.T @ g @ bx).T).T


def tidy(g):
    """the course evened from border to border"""
    d = json.load(open(f'{ROOT}/src/race/tapacross.json'))
    P, L, Rr = (np.array(d[k], float) for k in ('pts', 'L', 'R'))
    n = len(P)
    w = np.hypot(*(L - Rr).T)
    u = (L - Rr) / w[:, None]                                   # to the left
    M = (L + Rr) / 2
    c = np.zeros((n, 3))
    for i in range(n):
        s = np.linspace(-w[i] / 2 + 0.9, w[i] / 2 - 0.9, 25)
        c[i] = np.polyfit(s, lidar.at(g, M[i, 0] + u[i, 0] * s, M[i, 1] + u[i, 1] * s), 2)
    c[:, 2] = ndimage.gaussian_filter1d(c[:, 2], ALONG, mode='wrap')
    c[:, 1] = ndimage.gaussian_filter1d(c[:, 1], TILT, mode='wrap')
    c[:, 0] = ndimage.gaussian_filter1d(c[:, 0], TILT, mode='wrap')
    x, z = np.meshgrid(lidar.X0 + (np.arange(g.shape[1]) + 0.5) * lidar.R, lidar.Z0 + (np.arange(g.shape[0]) + 0.5) * lidar.R)
    dist, k = cKDTree(M).query(np.stack([x.ravel(), z.ravel()], 1), distance_upper_bound=w.max() / 2 + 4)
    ok = np.isfinite(dist)
    xy, k = np.stack([x.ravel(), z.ravel()], 1)[ok], k[ok]
    # (its place along the course to a part of a point)
    t = np.roll(M, -1, 0) - np.roll(M, 1, 0)
    t /= np.hypot(*t.T)[:, None]
    f = k + np.clip(((xy - M[k]) * t[k]).sum(1), -1, 1)
    a = np.floor(f).astype(int)
    e = f - a
    at = lambda v: v[a % n] * (1 - e) + v[(a + 1) % n] * e
    q = ((xy - np.stack([at(M[:, 0]), at(M[:, 1])], 1)) * np.stack([at(u[:, 0]), at(u[:, 1])], 1)).sum(1)
    half = at(w) / 2
    even = at(c[:, 2]) + at(c[:, 1]) * q + at(c[:, 0]) * q * q
    out = g.copy().ravel()
    out[ok] += smooth((half + 0.9 - np.abs(q)) / 1.6) * (even - out[ok])
    return out.reshape(g.shape)


def main():
    raw = [gzip.open(f'{TLN}/sec/{sx}_{SZ}.kvs').read() for sx in SX]
    grids = [np.frombuffer(r, '<u2', HN * HN, 32).reshape(HN, HN) for r in raw]
    H = np.concatenate([grids[0], grids[1][:, 1:]], 1) * Q + OFF            # (the two squares as one; they share a column)
    x0, z0 = G0 + SX[0] * S, G0 + SZ * S
    g = tidy(lidar.ground().astype(float))
    c0, r0 = int((lidar.X0 - x0) / RES), int((lidar.Z0 - z0) / RES)
    N = fit(g, RES)[:HN - r0]                                               # (the laser's box reaches past the squares)
    X, Z = np.meshgrid(x0 + np.arange(H.shape[1]) * RES, z0 + np.arange(H.shape[0]) * RES)
    ring = np.array(OUTLINE + OUTLINE[:1], float)
    fine = np.concatenate([np.linspace(ring[i], ring[i + 1], 80) for i in range(len(ring) - 1)])
    edge = cKDTree(fine).query(np.stack([X.ravel(), Z.ravel()], 1))[0].reshape(X.shape)
    wgt = np.where(inside(X, Z), smooth(edge / FADE), 0)
    new = H.copy()
    box = (slice(r0, r0 + N.shape[0]), slice(c0, c0 + N.shape[1]))
    new[box] += wgt[box] * (N - H[box])
    hq = np.clip(np.round((new - OFF) / Q), 0, 65535).astype('<u2')
    ch = np.abs(hq * Q + OFF - H)
    print(f'heights: {int((ch > 0.05).sum())} nodes change by over 5 cm, {int((ch > 0.5).sum())} by over half a metre, most {ch.max():.2f} m')
    d = json.load(open(f'{ROOT}/src/race/tapacross.json'))
    P = np.array(d['pts'], float)
    read = lambda A, x, z: ndimage.map_coordinates(A, [(z - z0) / RES, (x - x0) / RES], order=1)
    l, a, b = lidar.at(lidar.ground(), *P.T), read(H, *P.T), read(hq * Q + OFF, *P.T)
    print(f'the course\'s middle from the laser\'s ground: {np.sqrt(((a - l) ** 2).mean()):.2f} m rms before, {np.sqrt(((b - l) ** 2).mean()):.3f} after, most {np.abs(b - l).max():.2f}')
    gr = np.gradient(ndimage.uniform_filter1d(b, 3, mode='wrap')) * 100
    print(f'steepest up {gr.max():.0f} % at {int(gr.argmax())}, down {gr.min():.0f} % at {int(gr.argmin())}; lowest {b.min():.1f}, highest {b.max():.1f}')
    if CHECK:
        return
    bare = np.load(f'{lidar.CACHE}/tapa-bare.npy') if os.path.exists(f'{lidar.CACHE}/tapa-bare.npy') else None      # (paint.py's, 1 m, both squares)
    if bare is None:
        print('no mask of bare ground yet: run paint.py, then this again for the surfaces')
    for k, sx in enumerate(SX):
        r, q = raw[k], hq[:, k * (HN - 1):k * (HN - 1) + HN]
        body = bytearray(r)
        body[32:32 + HN * HN * 2] = np.ascontiguousarray(q).tobytes()
        o = 32 + HN * HN * 2
        if bare is not None:
            sur = np.frombuffer(r, 'u1', SN * SN, o).reshape(SN, SN).copy()
            gx, gz = np.meshgrid(G0 + sx * S + np.arange(SN) + 0.5, z0 + np.arange(SN) + 0.5)
            m = inside(gx, gz)
            sur[m] = np.where(bare[:, k * SN:(k + 1) * SN][m], 2, 0)
            body[o:o + SN * SN] = sur.tobytes()
        nv, nt = struct.unpack_from('<2I', r, 16)
        t0 = o + SN * SN + SDFN * SDFN + nv * 15
        tr = np.frombuffer(r, '<f4', nt * 6, t0).reshape(-1, 6).copy()
        if nt:
            was, now = read(H, tr[:, 0], tr[:, 2]), read(hq * Q + OFF, tr[:, 0], tr[:, 2])
            mv = np.abs(now - was) > 0.02
            tr[mv, 1] += (now - was)[mv]
            body[t0:t0 + nt * 24] = tr.astype('<f4').tobytes()
            print(f'{sx}_{SZ}: {int(mv.sum())} of {nt} trees follow the ground')
        with open(f'{TLN}/sec/{sx}_{SZ}.kvs', 'wb') as f:
            f.write(gzip.compress(bytes(body), 9, mtime=0))
    lanes()


def lanes():
    for f in glob.glob(f'{TLN}/sv/2[0-3]_[5-7].json'):
        v = json.load(open(f))
        out, had = [], False
        for q in v['roads']:
            if q.get('id') not in LANES:
                out.append(q)
                continue
            p = np.array(q['pts'], float)
            keep = ~inside(p[:, 0], p[:, 1])
            run = []
            for i in range(len(p) + 1):                       # (what is left of it outside the outline)
                if i < len(p) and keep[i]:
                    run.append(q['pts'][i])
                else:
                    if len(run) > 1:
                        out.append({**q, 'pts': run})
                    run = []
            had |= not keep.all()
        if had:
            v['roads'] = out
            json.dump(v, open(f, 'w'), separators=(',', ':'), ensure_ascii=False)
            print(os.path.basename(f), 'without the old lanes')


if __name__ == '__main__':
    lanes() if 'lanes' in sys.argv[1:] else main()
