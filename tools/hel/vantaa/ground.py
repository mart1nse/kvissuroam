"""The kart track's real ground in the map's squares (tools/hel/vantaa/README.md).

The city's bake has the National Land Survey's height model at the map's 2 m nodes. Inside the track's site (`site` in ground.json):
 - across the course the ground is one plane from edge to edge at each metre, its height and its tilt evened along the course over
   a few metres, so the bends keep the bank they have and a lap has no steps in it; the paddock's tarmac and the car circuit's are
   evened a little too (the model has parked cars and barriers in it);
 - the nodes are fitted so that what the game reads between them lies nearest to that;
 - all of it eases into the map's own ground over the last FADE metres inside the site, so nothing outside changes;
 - what the wheels feel: tarmac on the course, the paddock, the link roads and the car circuit, gravel where it lies, grass
   elsewhere (the track's exact edges are the game's own: src/world/hel/vantaa.js);
 - no tree stands on any of it, nor inside the course's ring but where the photo has one; the others follow the ground.
Run again after every new bake of the squares, then paint.py.

  python3 tools/hel/vantaa/ground.py [check]
"""
import glob
import gzip
import json
import os
import struct
import sys

import cv2
import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree

from common import E0, E1, HERE, N0, N1, ROOT, closed, heights, lefts

HEL = f'{ROOT}/public/data/hel'
Q, OFF, HN, SN, SDFN, S, G0 = 0.01, -100.0, 321, 640, 1281, 640, -800
R = 0.5                                     # m a cell, the fine ground
ALONG, TILT, FADE = 3.0, 4.0, 14.0          # m
CHECK = 'check' in sys.argv[1:]
smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
W, H = int((E1 - E0) / R), int((N1 - N0) / R)


def fine():
    """the height model at R metres (cell centres), row 0 the northmost"""
    dem = heights()
    r, c = (np.arange(H) + 0.5) * R / 2 - 0.5, (np.arange(W) + 0.5) * R / 2 - 0.5
    return ndimage.map_coordinates(dem, np.meshgrid(r, c, indexing='ij'), order=3, mode='nearest')


def at(g, e, n):
    return ndimage.map_coordinates(g, [(N1 - np.asarray(n, float)) / R - 0.5, (np.asarray(e, float) - E0) / R - 0.5], order=1, mode='nearest')


def mask(polys, px=R):
    m = np.zeros((int((N1 - N0) / px), int((E1 - E0) / px)), np.uint8)
    for q in polys:
        cv2.fillPoly(m, [np.round(np.stack([(np.array(q)[:, 0] - E0) / px, (N1 - np.array(q)[:, 1]) / px], 1) * 16 - 8).astype(np.int32)], 1, shift=4)
    return m.astype(bool)


def ribbon(P, w, loop=True):
    """a strip w wide along a line, as polygons"""
    P, w = np.asarray(P, float), np.broadcast_to(np.asarray(w, float), len(P))
    if loop:
        n = lefts(P)
    else:
        t = np.gradient(P, axis=0)
        n = np.stack([-t[:, 1], t[:, 0]], 1) / np.hypot(*t.T)[:, None]
    a, b = P + n * w[:, None] / 2, P - n * w[:, None] / 2
    k = range(len(P) if loop else len(P) - 1)
    return [[a[i], a[(i + 1) % len(P)], b[(i + 1) % len(P)], b[i]] for i in k]


def course():
    d = json.load(open(f'{ROOT}/src/race/vantaa.json'))
    local = lambda k: np.stack([np.array(d[k], float)[:, 0], -8000 - np.array(d[k], float)[:, 1]], 1)
    return local('pts'), local('L'), local('R')


def tidy(g):
    """the course one plane across at each metre"""
    _, L, Rr = course()
    n, w = len(L), np.hypot(*(L - Rr).T)
    u, M = (L - Rr) / w[:, None], (L + Rr) / 2
    c = np.zeros((n, 2))
    for i in range(n):
        s = np.linspace(-w[i] / 2 + 0.3, w[i] / 2 - 0.3, 15)
        c[i] = np.polyfit(s, at(g, M[i, 0] + u[i, 0] * s, M[i, 1] + u[i, 1] * s), 1)
    c[:, 1] = ndimage.gaussian_filter1d(c[:, 1], ALONG, mode='wrap')
    c[:, 0] = ndimage.gaussian_filter1d(c[:, 0], TILT, mode='wrap')
    e, no = np.meshgrid(E0 + (np.arange(W) + 0.5) * R, N1 - (np.arange(H) + 0.5) * R)
    xy = np.stack([e.ravel(), no.ravel()], 1)
    dist, k = cKDTree(M).query(xy, distance_upper_bound=w.max() / 2 + 4)
    ok = np.isfinite(dist)
    xy, k = xy[ok], k[ok]
    t = np.roll(M, -1, 0) - np.roll(M, 1, 0)
    t /= np.hypot(*t.T)[:, None]
    f = k + np.clip(((xy - M[k]) * t[k]).sum(1), -1, 1)
    a = np.floor(f).astype(int)
    r = f - a
    get = lambda v: v[a % n] * (1 - r) + v[(a + 1) % n] * r
    q = ((xy - np.stack([get(M[:, 0]), get(M[:, 1])], 1)) * np.stack([get(u[:, 0]), get(u[:, 1])], 1)).sum(1)
    out = g.copy().ravel()
    out[ok] += smooth((get(w) / 2 + 3.4 - np.abs(q)) / 2.6) * (get(c[:, 1]) + get(c[:, 0]) * q - out[ok])
    return out.reshape(g.shape)


def fit(g, x0, z0, nx, nz):
    """the 2 m nodes whose reading between them lies nearest to the cells of g; g's first cell belongs at node (x0, z0)"""
    k = int(round(2 / R))
    h, w = g.shape

    def base(m, n):
        t = (np.arange(m) + 0.5) / k
        i = np.minimum(np.floor(t).astype(int), n - 2)
        f = t - i
        return sparse.csr_matrix((np.r_[1 - f, f], (np.r_[np.arange(m), np.arange(m)], np.r_[i, i + 1])), (m, n))
    bx, bz = base(w, w // k + 1), base(h, h // k + 1)
    solve = lambda b: splu((b.T @ b + 1e-6 * sparse.eye(b.shape[1])).tocsc()).solve
    return solve(bx)(solve(bz)(bz.T @ g @ bx).T).T


def surfaces(px):
    """what lies where, px metres a cell: 0 grass, 1 tarmac, 2 gravel; and which cells are ours to say"""
    G = json.load(open(f'{HERE}/ground.json'))
    _, L, Rr = course()
    ring = [[L[i], L[(i + 1) % len(L)], Rr[(i + 1) % len(L)], Rr[i]] for i in range(len(L))]
    C = G['circuit']
    circuit = ribbon(C['pts'], C['w']) + ribbon(C['spur'], C['spurw'], loop=False)
    gravel, paved = mask(G['gravel'].values(), px), mask(list(G['paved'].values()) + ring + circuit, px)
    island = mask([G['gravel']['island']], px)
    s = np.where(paved & ~island, 1, np.where(gravel | island, 2, 0)).astype(np.uint8)
    return s, mask([G['site']] + circuit, px), mask(ring, px)


def main():
    raw0 = fine()
    g = tidy(raw0)
    sur, ours, track = surfaces(R)
    # (parked cars, barriers and huts in the model: the tarmac round the course evened over a few metres)
    flat = (sur == 1) & ~ndimage.binary_dilation(track, iterations=8)
    wide = ndimage.gaussian_filter(ndimage.median_filter(raw0, 13), 5)
    soft = ndimage.gaussian_filter(flat.astype(float), 3)
    g += (wide - g) * np.where(flat, np.clip(soft * 1.4 - 0.4, 0, 1), 0)
    P, L, Rr = course()
    half = np.hypot(*(L - Rr).T) / 2
    N = fit(g, 0, 0, 0, 0)                                          # node (r, c) at n = N1 - 2 r, e = E0 + 2 c
    site = mask([json.load(open(f'{HERE}/ground.json'))['site']], 1.0)
    edge = ndimage.distance_transform_edt(np.pad(site, 1))[1:-1, 1:-1]
    circ = ndimage.distance_transform_edt(~mask(ribbon(json.load(open(f'{HERE}/ground.json'))['circuit']['pts'], 9.0), 1.0))
    ne, nn = np.meshgrid(E0 + np.arange(N.shape[1]) * 2, N1 - np.arange(N.shape[0]) * 2)
    look = lambda A: ndimage.map_coordinates(A.astype(float), [N1 - nn - 0.5, ne - E0 - 0.5], order=1, mode='nearest')
    wgt = np.maximum(smooth(look(edge) / FADE), smooth((8 - look(circ)) / 8))
    files = sorted(f for f in glob.glob(f'{HEL}/sec/*.kvs') if os.path.basename(f)[:-4] in {f'{a}_{b}' for a in (0, 1, 2) for b in (-13, -12)})
    s1, o1, _ = surfaces(1.0)
    most = 0
    for f in files:
        sx, sz = map(int, os.path.basename(f)[:-4].split('_'))
        x0, z0 = G0 + sx * S, G0 + sz * S
        r = gzip.open(f).read()
        old = np.frombuffer(r, '<u2', HN * HN, 32).reshape(HN, HN) * Q + OFF
        X, Z = np.meshgrid(x0 + np.arange(HN) * 2, z0 + np.arange(HN) * 2)
        ci, ri = (X - E0) / 2, (N1 + 8000 + Z) / 2
        inb = (ci >= 0) & (ci < N.shape[1]) & (ri >= 0) & (ri < N.shape[0])
        assert np.allclose(ci, np.round(ci)) and np.allclose(ri, np.round(ri))
        ci, ri = np.clip(ci, 0, N.shape[1] - 1).astype(int), np.clip(ri, 0, N.shape[0] - 1).astype(int)
        w = np.where(inb, wgt[ri, ci], 0)
        hq = np.clip(np.round((old + w * (N[ri, ci] - old) - OFF) / Q), 0, 65535).astype('<u2')
        new = hq * Q + OFF
        ch = np.abs(new - old)
        most = max(most, ch.max())
        print(f'{sx}_{sz}: {int((ch > 0.05).sum())} nodes change by over 5 cm, {int((ch > 0.5).sum())} by over half a metre, most {ch.max():.2f} m')
        if CHECK:
            continue
        body = bytearray(r)
        body[32:32 + HN * HN * 2] = np.ascontiguousarray(hq).tobytes()
        o = 32 + HN * HN * 2
        su = np.frombuffer(r, 'u1', SN * SN, o).reshape(SN, SN).copy()
        gx, gz = np.meshgrid(x0 + np.arange(SN) + 0.5, z0 + np.arange(SN) + 0.5)
        c, q = np.floor(gx - E0).astype(int), np.floor(N1 + 8000 + gz).astype(int)
        ok = (c >= 0) & (c < s1.shape[1]) & (q >= 0) & (q < s1.shape[0])
        c, q = np.clip(c, 0, s1.shape[1] - 1), np.clip(q, 0, s1.shape[0] - 1)
        m = ok & o1[q, c]
        su[m] = s1[q, c][m]
        body[o:o + SN * SN] = su.tobytes()
        nv, nt = struct.unpack_from('<2I', r, 16)
        t0 = o + SN * SN + SDFN * SDFN + nv * 15
        tr = np.frombuffer(r, '<f4', nt * 6, t0).reshape(-1, 6).copy()
        if nt:
            read = lambda A: ndimage.map_coordinates(A, [(tr[:, 2] - z0) / 2, (tr[:, 0] - x0) / 2], order=1, mode='nearest')
            tr[:, 1] += np.where(np.abs(read(new) - read(old)) > 0.02, read(new) - read(old), 0)
            out = bare(np.stack([tr[:, 0], -8000 - tr[:, 2]], 1), s1, P, half)
            tr = tr[~out]
            struct.pack_into('<I', body, 20, len(tr))
            body[t0:t0 + nt * 24] = tr.astype('<f4').tobytes()
            print(f'   {int(out.sum())} of {nt} trees stood where the site has none')
        if bytes(body) == r:
            continue
        with open(f, 'wb') as fh:
            fh.write(gzip.compress(bytes(body), 9, mtime=0))
    report(raw0, g, N, P, L, Rr)


def bare(en, s1, P, half):
    """trees that are none: on tarmac and gravel, by the course and inside its ring"""
    c, q = np.floor(en[:, 0] - E0).astype(int), np.floor(N1 - en[:, 1]).astype(int)
    ok = (c >= 0) & (c < s1.shape[1]) & (q >= 0) & (q < s1.shape[0])
    hard = ndimage.binary_dilation(s1 > 0, iterations=2)
    out = np.zeros(len(en), bool)
    out[ok] = hard[q[ok], c[ok]]
    dist, k = cKDTree(P).query(en)
    out |= dist < half[k] + 9
    ring = mask([P], 1.0)
    out[ok] |= ring[q[ok], c[ok]]
    return out


def report(raw, g, N, P, L, Rr):
    node = lambda e, n: ndimage.map_coordinates(N, [(N1 - n) / 2, (e - E0) / 2], order=1)
    a, b, c = at(raw, *P.T), at(g, *P.T), node(*P.T)
    print(f'the course\'s middle: {np.sqrt(((a - b) ** 2).mean()):.3f} m rms from the model to the evened ground, {np.sqrt(((c - b) ** 2).mean()):.3f} from there to what the game reads')
    w = np.hypot(*(L - Rr).T)
    bank = (node(*(L + (Rr - L) * 0.06).T) - node(*(Rr + (L - Rr) * 0.06).T)) / (w * 0.88) * 100
    gr = np.gradient(ndimage.uniform_filter1d(c, 3, mode='wrap')) * 100
    print(f'lowest {c.min():.1f} at {int(c.argmin())}, highest {c.max():.1f} at {int(c.argmax())}; steepest up {gr.max():.1f} % at {int(gr.argmax())}, down {gr.min():.1f} % at {int(gr.argmin())}')
    for s, e in ((52, 150), (164, 212), (248, 290), (360, 385), (524, 562), (696, 754), (941, 963), (1037, 1064), (1069, 1096), (1102, 1162), (1198, 1223)):
        print(f'  {s}-{e}: left side higher by {bank[s:e].mean():+.1f} % on average ({bank[s:e].min():+.1f} to {bank[s:e].max():+.1f})')


if __name__ == '__main__':
    main()
