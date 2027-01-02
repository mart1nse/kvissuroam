"""The rallycross track's ground in the map's squares 13_-2 and 13_-1 (tools/riga/bikernieki/README.md, "The rallycross track").

    python3 tools/riga/bikernieki/rx/ground.py [check]

The laser flew in 2016, a year before the track was opened: its ground there is the old paddock roads, the sand somebody had begun to lay and an
old bank. Across each station the surface is one even slope from border to border, its height and tilt the laser's, evened along the lap (BANK
metres), with the one jump both recordings fly over put on the long straight (JUMP); it goes on level for BESIDE metres past the borders and
eases into the land over FADE more. On the circuit's own tarmac nothing changes, to the last figure: its laps were driven on that ground. But for one place,
where the circuit's start straight, this course and the drift's loop lie in one another (../corner.py): a gutter ran there at the foot of the old pit wall, which is out of the way
now for all but a timed lap of the circuit, and cars cross it at speed. The tarmac between them is evened as one (`corner`), some centimetres of the straight's last
two metres with it.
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

import corner as C
import ground as G

BESIDE, FADE, CLEAR, BANK = 2.2, 4.0, 4.5, 14.0
JUMP = (722.0, 746.0, 751.0, 782.0, 1.55)        # m along: its foot, its crest from and to, its far foot; how high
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


OPEN = [(3467.0, 3512.0), (3566.0, 3598.0)]      # m along the circuit: where no wall stands between it and the corner's other tracks for good, over the access road and the old pit wall's first bays
GUTTER = [(7893.6, -1552.0), (7902.6, -1529.0)]  # the low line at that wall's foot
BACK = [(7838, -1662), (7860, -1662), (7899, -1580), (7899, -1520), (7890, -1500), (7838, -1500)]      # where the squares first go back to what they were: until 2 Jan 2027 the course went over the short link between the greens (the stands' side past it is ../../between's)


def corner(new, gx, gz):
    """The tarmac that the three tracks share, evened as one: the smallest bends (second differences both ways and across) for the least change."""
    from scipy import sparse
    from scipy.sparse import linalg
    floor = shapely.Polygon(C.FLOOR).buffer(0).union(X.outline(1.0).intersection(shapely.Polygon(C.FLOOR).buffer(6).buffer(0)))
    m, _, out = F.of(gx, gz, 40.0)
    out = np.where(np.isfinite(out), out, 40.0)
    apart = np.zeros(gx.shape, bool)
    for a, b in OPEN:
        apart |= (m > a) & (m < b) & (out > -2.5)
    free = shapely.contains_xy(floor.buffer(1.5), gx, gz) & ((out > 1.8) | apart)
    line = shapely.LineString(GUTTER)
    low = np.array([line.distance(shapely.Point(x, z)) if f else 99.0 for x, z, f in zip(gx.ravel(), gz.ravel(), free.ravel())]).reshape(gx.shape)
    keep = np.where(free, 0.12 + 0.88 * smooth((low - 2.5) / 3.0), 0)
    at = np.full(gx.shape, -1)
    at[free] = np.arange(free.sum())
    R, K, V, rhs, n = [], [], [], [], 0
    for rows, cols, f in (((0, 0, 0), (-1, 0, 1), (1, -2, 1)), ((-1, 0, 1), (0, 0, 0), (1, -2, 1)), ((0, 0, 1, 1), (0, 1, 0, 1), (1.4, -1.4, -1.4, 1.4))):
        j, i = np.nonzero(ndimage.binary_dilation(free, iterations=1))
        ids = np.array([at[j + a, i + b] for a, b in zip(rows, cols)])
        known = np.array([np.where(free[j + a, i + b], 0, new[j + a, i + b]) * c for a, b, c in zip(rows, cols, f)]).sum(0)
        some = (ids >= 0).any(0)
        ids, known = ids[:, some], known[some]
        for k, c in zip(ids, f):
            o = k >= 0
            R.append(n + np.nonzero(o)[0])
            K.append(k[o])
            V.append(np.full(o.sum(), float(c)))
        rhs.append(-known)
        n += ids.shape[1]
    w = np.sqrt(keep[free])
    R.append(n + np.arange(len(w)))
    K.append(np.arange(len(w)))
    V.append(w)
    rhs.append(w * new[free])
    A = sparse.csr_matrix((np.concatenate(V), (np.concatenate(R), np.concatenate(K))), shape=(n + len(w), len(w)))
    b = np.concatenate(rhs)
    done = new.copy()
    done[free] = linalg.spsolve((A.T @ A).tocsc(), A.T @ b)
    on = free & (out < 0)
    print(f'corner: {int(free.sum())} nodes, most moved {np.abs(done - new).max() * 100:.0f} cm; on the circuit\'s own tarmac {int(on.sum())}, most {np.abs(done - new)[on].max() * 100:.0f} cm')
    return done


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
    new = corner(new, gx, gz)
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
        old, first = (np.frombuffer(a, '<u2', HN * HN, 32).reshape(HN, HN) for a in (r, b))
        mine = new[off:off + HN] != H[off:off + HN]
        hq = np.where(mine, np.round((new[off:off + HN] - OFF) / Q), np.where(shapely.contains_xy(shapely.Polygon(BACK), gx[off:off + HN], gz[off:off + HN]), first, old)).astype('<u2')
        o = 32 + HN * HN * 2
        sur, was_ = (np.frombuffer(a, 'u1', SN * SN, o).reshape(SN, SN).copy() for a in (r, b))
        cx, cz = np.meshgrid(X0 + np.arange(SN) + 0.5, Z0 + np.arange(SN) + 0.5)
        apart = (F.of(cx, cz, 30.0)[2] > 0.5) & ~shapely.contains_xy(X.speedway(), cx, cz)
        back = shapely.contains_xy(shapely.Polygon(BACK), cx, cz)
        sur[back] = was_[back]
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
