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
Trees stand on the ground as it is after it. The laser's crowns that are none (tyre rows, heaps, what was parked there) go: all
inside the course's ring and in BARE_OF, where the photo of May 2023 shows open ground; the small spruces it does show are put in.
Run after a new bake of the two squares, then paint.py, then this again (for the surfaces), then green.py.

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
# the pond at the infield's top: its outline in the photo, and its water's level; its bed a hand's length under that (POND in src/world/tln/tapacross.js)
POND = [[13486.3, 3290.4], [13493, 3287.6], [13500.8, 3284.6], [13505.6, 3282.7], [13506.4, 3287], [13506, 3292.9], [13498.8, 3293.3], [13495, 3297.7], [13489.2, 3296.2], [13485.4, 3294.4]]
LEVEL = 44.45
# (x0, z0, x1, z1: no tree there in the photo; and what stands inside the ring all the same)
BARE_OF = [(13565, 3418, 13600, 3500), (13500, 3490, 13600, 3565), (13440, 3505, 13500, 3600), (13586, 3446, 13655, 3514), (13655, 3475, 13664, 3514)]
KEPT = [(13486.5, 3296.4)]                                             # (the bare willow over the pond)
SPRUCES = [(13293.5, 3481.3, 3.4), (13298.5, 3477, 2.6), (13303.7, 3486.7, 3.1), (13307, 3481.3, 3.8), (13309.8, 3486.7, 2.4), (13317, 3482.4, 3.6), (13291.3, 3483.5, 2.8), (13328.3, 3502.6, 3.2),
           (13338, 3497.6, 2.9), (13339.1, 3504.8, 2.3), (13388.5, 3498.3, 3.5), (13397.8, 3498.3, 2.7), (13384, 3508.5, 2.2), (13355.9, 3526.5, 3.3), (13383.7, 3484.6, 3.7), (13391.3, 3485.7, 3.0),
           (13185.9, 3479, 3.6), (13188, 3482.4, 2.8), (13208.7, 3527, 6.2), (13210.9, 3482.4, 2.6), (13225, 3477, 3.0), (13248.9, 3531.3, 5.4)]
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
    new = np.where(inside(X, Z, ring=POND), np.minimum(new, LEVEL - 0.4), new)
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
            tr, gone, came = trees(tr, d, G0 + sx * S, lambda x, z: read(hq * Q + OFF, np.array([x]), np.array([z]))[0])
            struct.pack_into('<I', body, 20, len(tr))
            body[t0:t0 + nt * 24] = tr.astype('<f4').tobytes()
            print(f'{sx}_{SZ}: {int(mv.sum())} of {nt} trees follow the ground, {gone} that are none go, {came} small spruces come')
        with open(f'{TLN}/sec/{sx}_{SZ}.kvs', 'wb') as f:
            f.write(gzip.compress(bytes(body), 9, mtime=0))
    lanes()


def trees(tr, d, x0, at):
    L, R, M = (np.array(d[k], float) for k in ('L', 'R', 'pts'))
    xz = tr[:, [0, 2]].astype(float)
    off = inside(*xz.T, ring=[list(p) for p in M])
    dist, k = cKDTree(M).query(xz)
    off |= dist < np.hypot(*(L - R).T)[k] / 2 + 3.5
    for a, b, c, e in BARE_OF:
        off |= (xz[:, 0] > a) & (xz[:, 0] < c) & (xz[:, 1] > b) & (xz[:, 1] < e)
    for x, z in KEPT:
        off &= np.hypot(xz[:, 0] - x, xz[:, 1] - z) > 1.5
    # (those put in by an earlier run are inside the ring or named here: out and in again)
    for x, z, h in SPRUCES:
        off |= np.hypot(xz[:, 0] - x, xz[:, 1] - z) < 0.5
    new = [(x, at(x, z), z, h, h * 0.62, 1) for x, z, h in SPRUCES if x0 <= x < x0 + S]
    return np.concatenate([tr[~off], np.array(new, np.float32).reshape(-1, 6)]), int(off.sum()), len(new)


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
