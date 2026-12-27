"""The rallycross track's ground in the map's squares 13_-2 and 13_-1 (tools/riga/bikernieki/README.md, "The rallycross track").

    python3 tools/riga/bikernieki/rx/ground.py [check]

The laser flew in 2016, a year before the track was opened: its ground there is the old paddock roads, the sand somebody had begun to lay and an
old bank. Across each station the surface is one even slope from border to border, its height and tilt the laser's, evened along the lap (BANK
metres), with the one jump both recordings fly over put on the long straight (JUMP); it goes on level for BESIDE metres past the borders and
eases into the land over FADE more. On the circuit's own tarmac nothing changes, to the last figure: its laps were driven on that ground.
What a wheel is on is tarmac there (the pale part's lower grip is src/race/bikrxgrip.js), no tree stands within CLEAR metres of it.
Works from the squares as they were before (rxframe.BASE) and writes only inside its own outline into the squares as they are now, so a second run
changes nothing and the neighbours' work stays. Then ground.py's band() is made again. Then paint.py here.
"""
import gzip
import json
import struct
import sys

import numpy as np
import shapely
from scipy import ndimage

import rxframe as X
from rxframe import F, RX, smooth

import ground as G

BESIDE, FADE, CLEAR, BANK = 2.2, 4.0, 4.5, 14.0
JUMP = (692.0, 716.0, 721.0, 752.0, 1.55)        # m along: its foot, its crest from and to, its far foot; how high
HN, SN, DN, Q, OFF, S, G0 = G.HN, G.SN, G.DN, G.Q, G.OFF, G.S, G.G0


def grid(read):
    """One field of the two squares' heights: (heights, x0, z0)."""
    a, b = (np.frombuffer(gzip.decompress(read(n)), '<u2', HN * HN, 32).reshape(HN, HN) * Q + OFF for n in X.SQUARES)
    return np.r_[a, b[1:]], G0 + 13 * S, G0 - 2 * S


def jump(m):
    a, b, c, d, high = JUMP
    up = np.clip((m - a) / (b - a), 0, 1) ** 1.6                      # (steeper towards its brow, so a car leaves it)
    return high * np.where(m < b, up, smooth(1 - (m - c) / (d - c)))


def surface(H, x0, z0):
    """Height and tilt at each station."""
    rd = lambda p: ndimage.map_coordinates(H, [(p[..., 1] - z0) / 2, (p[..., 0] - x0) / 2], order=1)
    t = np.linspace(-0.85, 0.85, 9)
    q = t[None] * RX.W[:, None] / 2
    y = rd(RX.M[:, None] + RX.U[:, None] * q[..., None])
    tilt = ((y - y.mean(1, keepdims=True)) * q).sum(1) / (q * q).sum(1)
    even = lambda v, m: ndimage.gaussian_filter1d(ndimage.median_filter(v, 5, mode='wrap'), m / 2, mode='wrap')
    c, k = even(y.mean(1), BANK / 2), np.clip(even(tilt, BANK / 2), -0.045, 0.045)
    return c + jump(np.arange(RX.N) * 2.0), k * (1 - 0.8 * (jump(np.arange(RX.N) * 2.0) > 0)), y.mean(1)


def main():
    H, x0, z0 = grid(lambda n: X.base(f'public/data/riga/sec/{n}.kvs'))
    c, k, was = surface(H, x0, z0)
    j, i = np.indices(H.shape)
    gx, gz = x0 + i * 2.0, z0 + j * 2.0
    m, q, out = RX.of(gx, gz, 24.0)
    ok = np.isfinite(out) & (out < BESIDE + FADE)
    f = m[ok] / 2
    a = np.floor(f).astype(int)
    e = f - a
    to = lambda v: v[a % RX.N] * (1 - e) + v[(a + 1) % RX.N] * e
    half = to(RX.W) / 2 + BESIDE
    y = to(c) + to(k) * np.clip(q[ok], -half, half)
    apart = np.where(np.isfinite(d := F.of(gx[ok], gz[ok], 40.0)[2]), d, 40.0)
    w = smooth(1 - (out[ok] - BESIDE) / FADE) * smooth((apart - 1.8) / 4.0) * ~shapely.contains_xy(X.speedway(), gx[ok], gz[ok])
    new = H.copy()
    new[ok] += w * (y - H[ok])
    new = np.round((new - OFF) / Q) * Q + OFF
    rd = lambda A, p: ndimage.map_coordinates(A, [(p[:, 1] - z0) / 2, (p[:, 0] - x0) / 2], order=1)
    up = np.gradient(ndimage.gaussian_filter1d(rd(new, RX.M), 1, mode='wrap')) / 2 * 100
    print(f'{int(ok.sum())} nodes, most moved {np.abs(new - H).max():.2f} m; steepest up {up.max():.1f} % at m {up.argmax() * 2}, down {-up.min():.1f} % at m {up.argmin() * 2}')
    if 'check' in sys.argv[1:]:
        for s in range(0, RX.N, 8):
            e_ = [rd(new, (RX.M + RX.U * (RX.W / 2 * t)[:, None])[s:s + 1])[0] for t in (-1, 0, 1)]
            print(s, 'was %.2f' % was[s], 'left %.2f middle %.2f right %.2f' % tuple(e_), 'tilt %.1f %%' % (k[s] * 100))
        return
    tar, bare, ours = X.outline(0.5), X.outline(CLEAR), X.outline(BESIDE + FADE)
    P = X.plan()
    ground = {n: G.polys(P.get('areas', {}).get(n, [])) for n in ('earth', 'sand', 'gravel', 'paved')}
    for n, off in zip(X.SQUARES, (0, HN - 1)):
        sx, sz = map(int, n.split('_'))
        X0, Z0 = G0 + sx * S, G0 + sz * S
        path = f'{F.RIGA}/sec/{n}.kvs'
        r = gzip.open(path).read()
        b = gzip.decompress(X.base(f'public/data/riga/sec/{n}.kvs'))
        old = np.frombuffer(r, '<u2', HN * HN, 32).reshape(HN, HN)
        mine = new[off:off + HN] != H[off:off + HN]
        hq = np.where(mine, np.round((new[off:off + HN] - OFF) / Q), old).astype('<u2')
        o = 32 + HN * HN * 2
        sur = np.frombuffer(r, 'u1', SN * SN, o).reshape(SN, SN).copy()
        cx, cz = np.meshgrid(X0 + np.arange(SN) + 0.5, Z0 + np.arange(SN) + 0.5)
        apart = (F.of(cx, cz, 30.0)[2] > 0.5) & ~shapely.contains_xy(X.speedway(), cx, cz)
        for kind, v in (('earth', 3), ('sand', 2), ('gravel', 2), ('paved', 1)):
            if not ground[kind].is_empty:
                sur[apart & shapely.contains_xy(ground[kind], cx, cz)] = v
        sur[shapely.contains_xy(tar, cx, cz)] = 1
        o += SN * SN
        nv, nt = struct.unpack_from('<2I', r, 16)
        sdf = np.frombuffer(r, 'u1', DN * DN, o).reshape(DN, DN)
        b0 = o + DN * DN
        walls, V, _ = G.kept(r, b0, nv, X0, Z0, shapely.Polygon())
        tr = np.frombuffer(r, '<f4', nt * 6, b0 + nv * 15).reshape(-1, 6).copy()
        no = shapely.unary_union([bare, *[shapely.Polygon(p).buffer(0) for p in P.get('clear', [])]]).difference(X.speedway())
        gone = shapely.contains_xy(no, tr[:, 0], tr[:, 2])
        tr = tr[~gone]
        near = shapely.contains_xy(ours, tr[:, 0], tr[:, 2])
        tr[near, 1] = ndimage.map_coordinates(hq * Q + OFF, [(tr[near, 2] - Z0) / 2, (tr[near, 0] - X0) / 2], order=1) - 0.05
        # (the obstacle field asks for an outline without holes and answers 13 m past it)
        for g in getattr(no.simplify(0.3), 'geoms', [no.simplify(0.3)]):
            sdf = G.field(sdf, V, tr, X0, Z0, g)
        head = bytearray(r[:32])
        struct.pack_into('<2I', head, 16, len(walls) // 15, len(tr))
        with open(path, 'wb') as f:
            f.write(gzip.compress(bytes(head) + hq.tobytes() + sur.tobytes() + sdf.tobytes() + walls + tr.astype('<f4').tobytes(), 9, mtime=0))
        assert len(b) and len(walls) == nv * 15
        print(f'{n}: {int(mine.sum())} heights, {int(gone.sum())} trees gone')
    s = json.load(open(RX.SHAPE))
    s['y'], s['tilt'] = np.round(rd(new, RX.M), 3).tolist(), np.round(k, 4).tolist()
    json.dump(s, open(RX.SHAPE, 'w'), separators=(',', ':'))
    G.band()


if __name__ == '__main__':
    main()
