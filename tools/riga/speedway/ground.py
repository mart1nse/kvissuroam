"""The Biķernieki speedway's own ground in the map's two squares (tools/riga/speedway/README.md, step 2).

    python3 tools/riga/speedway/ground.py heights.npz          (the laser flight at half a metre, tools/riga/bikernieki/README.md)

 - the shale across at each metre is one even slope from the white line up to the fence, its foot fitted to the laser's points and evened along
   the lap. How steep: 3 % on the straights and 7 in the bends (BANK), as the track was built up for the Grand Prix of late; the laser flight is
   older and has 1.5 to 2 and 3.5 to 4 (the organisers' own picture, sent by Martin on 27 Dec 2026, says 1.5 and 4 before);
 - the concrete inside it is the laser's, its puddles and weeds evened; behind the fence the laser's, evened a little;
 - a wheel is on gravel on the shale, on tarmac on the concrete, the walk behind the fence and the yard under the stands;
 - no tree stands on any of that; the plain blocks of the stands, which are models, go; the obstacle field is made again;
 - it eases into the ground round it over the outline's last RIM metres (oval.py OUTLINE). Safe to run again.
Then paint.py.
"""
import gzip
import importlib.util
import os
import struct
import sys

import numpy as np
import shapely
from scipy import ndimage

import oval as O
import frame as F                                                       # (tools/riga/bikernieki)

_s = importlib.util.spec_from_file_location('circuit_ground', os.path.join(O.ROOT, 'tools', 'riga', 'bikernieki', 'ground.py'))
G = importlib.util.module_from_spec(_s); _s.loader.exec_module(G)       # (the circuit's own tool: how nodes are fitted and a square is written)


BANK = (3.0, 7.0)                                                       # % on the straights, in the bends
TURN = 26.0                                                             # m of the lap over which a bend's tilt comes in and goes


def banked(A):
    """the measured slopes with the track's banking of today, the foot at the white line where it was"""
    t = np.stack([-O.U[:, 1], O.U[:, 0]], 1); a = np.unwrap(np.arctan2(t[:, 1], t[:, 0])); c = np.abs(np.gradient(np.r_[a, a[:1] + np.sign(a[-1] - a[0]) * 2 * np.pi])[:O.N])
    w = ndimage.gaussian_filter1d((ndimage.gaussian_filter1d(c, 5, mode='wrap') > .012).astype(float), TURN / 3, mode='wrap')
    k = (BANK[0] + (BANK[1] - BANK[0]) * w) / 100 * np.sign(np.median(A[:, 0]))
    return np.stack([k, A[:, 1] + (k - A[:, 0]) * O.WL], 1)


def even_ground(path):
    g, x0, z0, st, read = F.laser(path)
    h = g['h'].astype(float)
    j0, j1, i0, i1 = (int((v - o) / st) for v, o in ((-1660, z0), (-1370, z0), (7900, x0), (8159, x0)))
    h = h[j0:j1, i0:i1].copy(); x0 += i0 * st; z0 += j0 * st
    look = lambda x, z: ndimage.map_coordinates(h, [(z - z0) / st, (x - x0) / st], order=1)
    # the slope across, metre by metre, then evened along the lap
    A = []
    for s in range(O.N):
        q = np.linspace(-O.WL[s] + .6, O.WR[s] - .9, 25); p = O.P[s] + O.U[s] * q[:, None]; y = look(*p.T)
        k = np.polyfit(q, y, 1); r = y - np.polyval(k, q); ok = np.abs(r) < .12
        A.append(np.polyfit(q[ok], y[ok], 1) if ok.sum() > 8 else k)
    A = banked(ndimage.gaussian_filter1d(np.array(A), 7, axis=0, mode='wrap'))
    X, Z = np.meshgrid(x0 + np.arange(h.shape[1]) * st, z0 + np.arange(h.shape[0]) * st)
    s, q = O.of(X, Z); a = np.floor(s).astype(int) % O.N; e = s - np.floor(s)
    to = lambda v: v[a] * (1 - e) + v[(a + 1) % O.N] * e
    wl, wr = to(O.WL), to(O.WR)
    shale = to(A[:, 1]) + to(A[:, 0]) * np.clip(q, -wl - 1, wr + 1)
    inside = shapely.contains_xy(O.INNER, X, Z)
    # the concrete: its own even level (weeds, puddles, the things that stood on it that day taken off), one with the shale's foot at the white line
    flat = ndimage.gaussian_filter(ndimage.median_filter(h, 15), 6)
    dl = -wl - q
    y = np.where(inside, shale + G.smooth(np.clip((dl - .5) / 6, 0, 1)) * (flat - shale), h)
    walk = ndimage.gaussian_filter(ndimage.median_filter(h, 9), 2.5)
    dr = q - wr
    y = np.where(~inside & (dr <= 1.0), shale, y)
    k = G.smooth(np.clip((dr - 1.0) / 3.5, 0, 1)); y = np.where(~inside & (dr > 1.0), shale * (1 - k) + walk * k, y)
    tilt = A[:, 0] * 100
    print(f'the shale rises to the fence by {tilt.min():.1f} to {tilt.max():.1f} %, its middle at {A[:, 1].min():.2f} to {A[:, 1].max():.2f} m')
    return y, x0, z0, st


def main():
    h, x0, z0, st = even_ground(sys.argv[1])
    n0, m0 = (h.shape[0] - 1) // 4 * 4 + 1, (h.shape[1] - 1) // 4 * 4 + 1
    Nn = G.nodes(h[:n0, :m0], st)
    rd = lambda x, z: ndimage.map_coordinates(Nn, [(np.asarray(z) - z0) / 2, (np.asarray(x) - x0) / 2], order=1, mode='nearest')
    edge = O.EDGE
    shale = O.FENCE.buffer(.4).difference(O.INNER)
    stands = shapely.unary_union([shapely.Polygon(O.stand_ring(k, .4)) for k in range(8)])
    walk = O.FENCE.buffer(6.5).difference(O.FENCE.buffer(1.4)).intersection(shapely.Polygon([(8020, -1620), (8130, -1620), (8130, -1400), (8052, -1400), (8052, -1500)]))
    free = shapely.unary_union([O.FENCE.buffer(4.5), stands.buffer(1.5)])
    for name in O.SQUARES:
        sx, sz = map(int, name.split('_')); X0, Z0 = G.G0 + sx * G.S, G.G0 + sz * G.S
        path = f'{F.RIGA}/sec/{name}.kvs'; r = gzip.open(path).read()
        old = np.frombuffer(r, '<u2', G.HN * G.HN, 32).reshape(G.HN, G.HN) * G.Q + G.OFF
        X, Z = np.meshgrid(X0 + np.arange(G.HN) * 2.0, Z0 + np.arange(G.HN) * 2.0)
        w = G.smooth(np.where(shapely.contains_xy(edge, X, Z), shapely.distance(edge.exterior, shapely.points(X, Z)), 0) / 6.0)
        hq = np.clip(np.round((old + w * (rd(X, Z) - old) - G.OFF) / G.Q), 0, 65535).astype('<u2'); new = hq * G.Q + G.OFF; ch = np.abs(new - old)
        o = 32 + G.HN * G.HN * 2
        sur = np.frombuffer(r, 'u1', G.SN * G.SN, o).reshape(G.SN, G.SN).copy()
        gx, gz = np.meshgrid(X0 + np.arange(G.SN) + .5, Z0 + np.arange(G.SN) + .5)
        for area, v in ((stands.buffer(.5), 1), (walk, 1), (shale, 2), (O.INNER, 1)): sur[shapely.contains_xy(area.intersection(edge), gx, gz)] = v
        o += G.SN * G.SN
        nv, nt = struct.unpack_from('<2I', r, 16)
        sdf = np.frombuffer(r, 'u1', G.DN * G.DN, o).reshape(G.DN, G.DN); b0 = o + G.DN * G.DN
        walls, V, gone = G.kept(r, b0, nv, X0, Z0, stands.intersection(edge))
        tr = np.frombuffer(r, '<f4', nt * 6, b0 + nv * 15).reshape(-1, 6).copy()
        bad = shapely.contains_xy(free, tr[:, 0], tr[:, 2])
        tr = tr[~bad]
        read = lambda A: ndimage.map_coordinates(A, [(tr[:, 2] - Z0) / 2, (tr[:, 0] - X0) / 2], order=1, mode='nearest')
        tr[:, 1] += read(new) - read(old)
        sdf = G.field(sdf, V, tr, X0, Z0, edge)
        head = bytearray(r[:32]); struct.pack_into('<2I', head, 16, len(walls) // 15, len(tr))
        with open(path, 'wb') as f: f.write(gzip.compress(bytes(head) + hq.tobytes() + sur.tobytes() + sdf.tobytes() + walls + tr.astype('<f4').tobytes(), 9, mtime=0))
        print(f'{name}: {int((ch > .05).sum())} nodes change by over 5 cm, most {ch.max():.2f} m; {int(bad.sum())} trees and {gone} triangles of plain houses go; {os.path.getsize(path) / 1e6:.2f} MB')


if __name__ == '__main__':
    main()
