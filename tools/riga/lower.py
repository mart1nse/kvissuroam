"""The streets under Riga's bridges laid at their own height.

    python3 -I tools/riga/lower.py [look]       (20 s; after ground.py, bake.py and vectors.py, then `ends.py write`; look: only says what it would do)

ground.py brings the ground up to each bridge's end, as wide as the bridge, and a street that runs through right behind that end (11. novembra krastmala
under Akmens tilts, Maza Krasta iela under Salu tilts) was lifted with it, up to four metres, into a hump under the slab. Here every street, yard way and track on the
ground that has a bridge over it with room for a car (ROOM) goes through at the height it has in work/links.pkl, which is the scan's own from before the bridges, straight on
where the scan could not see it; beside it the ground falls off over two metres. Changed: nodes of work/ground.npy and of the squares they lie in
(public/data/riga/sec), nothing else; a second run finds nothing more to do. The race track's five squares are left alone.
"""
import gzip
import json
import os
import pickle
import sys

import numpy as np
import shapely
from scipy import ndimage
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import ends as E  # noqa: E402
import ground as U  # noqa: E402

ROOM, AWAY, OFF = 2.9, 14.0, 45.0                           # m: from the ground to a bridge's top for a street under it; how far past the bridge the lift reaches; from a bridge's own end
TRACK = {(12, -3), (12, -2), (13, -3), (13, -2), (13, -1)}


node = lambda p: (round(float(p[0]) * 5), round(float(p[1]) * 5))


def from_bridges(links):
    """How far along the streets every point of every street is from the nearest street bridge's end: a list a link. By the map's own points, where the streets
    still meet in one (ground.py moved each to where the scan has its middle)."""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import dijkstra
    f = C.work('widths-links.pkl')
    raw = pickle.load(open(f, 'rb')) if os.path.exists(f) else links
    if len(raw) != len(links) or any(len(a['pts']) != len(b['pts']) for a, b in zip(raw, links)):
        raw = links
    ids, I, J, L, up, of = {}, [], [], [], set(), []
    for q in raw:
        if q['foot'] or len(q['pts']) < 2:
            of.append(None)
            continue
        k = [ids.setdefault(node(p), len(ids)) for p in q['pts']]
        of.append(k)
        if q['lvl'] > 0:
            up |= {k[0], k[-1]}
            continue
        w = np.hypot(*np.diff(np.asarray(q['pts'])[:, :2], axis=0).T)
        I += k[:-1]
        J += k[1:]
        L += np.maximum(w, 0.05).tolist()
    n = len(ids)
    I, J, L = I + [n] * len(up), J + sorted(up), L + [0.05] * len(up)
    d = dijkstra(csr_matrix((L, (I, J)), (n + 1, n + 1)), directed=False, indices=n, limit=200)
    return [None if k is None else np.minimum(d[k], 999) for k in of]


def lows(decks, links, G):
    """[x, z, height, half width] every metre along each street that passes under a bridge and does not lie at its height there."""
    D = [dict(P=np.array([p[:2] for p in d['pts']]), Y=np.array([p[2] for p in d['pts']]), W=np.array(d.get('ws') or [d['hw']] * len(d['pts']))) for d in decks if not d.get('wall')]
    S = [E.ribbon(d) for d in D]
    T = shapely.STRtree(S)
    down = from_bridges(links)
    out, said = [], []
    for q, dn in zip(links, down):
        if q['foot'] or q['lvl'] > 0 or len(q['pts']) < 2:
            continue
        P = np.asarray(q['pts'], float)
        g = shapely.LineString(P[:, :2])
        js = T.query(g, predicate='intersects')
        if not len(js):
            continue
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]
        a = np.linspace(0, s[-1], max(3, int(s[-1])) + 1)
        p = np.c_[np.interp(a, s, P[:, 0]), np.interp(a, s, P[:, 1])]
        z = np.interp(a, s, P[:, 2])
        top = np.full(len(a), np.inf)
        for j in js:
            m = np.flatnonzero(shapely.contains_xy(S[j], *p.T))
            top[m] = np.minimum(top[m], E.height(D[j], p[m]))
        cov = (top - z > ROOM) & np.isfinite(top)
        if not cov.any():
            continue
        # (what the scan could not see under a wide bridge was filled in from the banks: straight through, where it is short)
        lab, n = ndimage.label(cov)
        for k in range(1, n + 1):
            i = np.flatnonzero(lab == k)
            b0, b1 = max(i[0] - 2, 0), min(i[-1] + 2, len(a) - 1)
            line = np.interp(a[b0:b1 + 1], [a[b0], a[b1]], [z[b0], z[b1]])
            if b1 - b0 < 60 and b0 > 0 and b1 < len(a) - 1 and np.abs(z[b0:b1 + 1] - line).max() > 0.35:
                z[b0:b1 + 1] = line
        near = ndimage.distance_transform_edt(~cov) * (a[1] - a[0]) <= AWAY
        # (a street that has just come down from a bridge itself goes by the bridge's end: its height in links.pkl is the bank's beside it)
        far = np.min([dn[i] + np.abs(a - s[i]) for i in range(len(s))], axis=0)
        cov, near = cov & (far > OFF), near & (far > OFF)
        if not cov.any():
            continue
        use = cov | near & ~np.isfinite(top)
        off = G.at(p) - z
        if np.abs(off[use]).max() < 0.12:
            continue
        w = float(q['w']) / 2
        out.append(np.c_[p[use], z[use], np.full(int(use.sum()), w), off[use]])
        i = np.flatnonzero(use)[np.argmax(np.abs(off[use]))]
        if abs(off[i]) > 0.4:
            said.append((round(float(off[i]), 1), p[i].round().astype(int).tolist(), q['type'] + ' ' + q['name'], round(float(far[i]))))
    return np.concatenate(out) if out else np.zeros((0, 5)), sorted(said, key=lambda t: -abs(t[0]))


def main(look):
    decks = json.load(open(f'{C.OUT}/vectors.json'))['decks']
    links = pickle.load(open(C.work('links.pkl'), 'rb'))
    h = np.load(f'{U.WORK}/ground.npy', mmap_mode='r' if look else 'r+')
    wet = np.load(f'{U.WORK}/wet.npy', mmap_mode='r')
    G = U.Ground(h)
    st, said = lows(decks, links, G)
    for q in said:
        print('  the ground', q[0], 'm off at', q[1], q[2], f'({q[3]} m along the streets from a bridge\'s end)')
    print(len(said), 'streets under bridges lay more than 0.4 m off their height')
    if look or not len(st):
        return
    zone = {}
    for x, z, _, w, _ in st:
        c, r, n = int((x - U.X0) // 2), int((z - U.Z0) // 2), int((w + 3) // 2) + 1
        for R in range(r - n, r + n + 2):
            for K in range(c - n, c + n + 2):
                zone[R, K] = 1
    rc = np.array(sorted(zone))
    T = cKDTree(st[:, :2])
    xz = np.c_[U.X0 + 2.0 * rc[:, 1], U.Z0 + 2.0 * rc[:, 0]]
    d, i = T.query(xz, k=6, distance_upper_bound=16)
    i = np.minimum(i, len(st) - 1)
    f = np.clip((st[i, 3] + 2.6 - d) / 1.6, 0, 1) * np.isfinite(d)      # (whole to a metre past the street's edge)
    k = np.where(np.isfinite(d), f / (np.where(np.isfinite(d), d, 1) + 0.5) ** 2, 0)
    y = (st[i, 2] * k).sum(1) / np.maximum(k.sum(1), 1e-9)
    f = f.max(1)
    old = np.array([h[r, c] for r, c in rc])
    new = np.where(f > 0, old + (y - old) * f, old)
    ok = (np.abs(new - old) > 0.01) & ~np.array([bool(wet[r, c]) for r, c in rc])
    squares = {}
    for (R, K), v in zip(rc[ok], new[ok]):
        x, z = U.X0 + 2 * K, U.Z0 + 2 * R
        at = [(int(sx), int(sz)) for sx in {(x + 800) // 640, (x + 799) // 640} for sz in {(z + 800) // 640, (z + 799) // 640}]
        if any(q in TRACK for q in at):
            continue
        h[R, K] = v
        for sx, sz in at:
            squares.setdefault((sx, sz), []).append((int(z + 800 - 640 * sz) // 2, int(x + 800 - 640 * sx) // 2, R, K))
    h.flush()
    for (sx, sz), P in sorted(squares.items()):
        f = f'{C.OUT}/sec/{sx}_{sz}.kvs'
        if not os.path.exists(f):
            continue
        d = bytearray(gzip.open(f).read())
        a = np.frombuffer(d, '<u2', 321 * 321, 32).reshape(321, 321)
        for r, c, R, K in P:
            a[r, c] = round((float(h[R, K]) + 100) / 0.01)
        open(f + '.new', 'wb').write(gzip.compress(bytes(d), 6, mtime=0))
        os.replace(f + '.new', f)
    print(sum(map(len, squares.values())), 'nodes in', len(squares), 'squares:', ' '.join('%d_%d' % q for q in sorted(squares)))


if __name__ == '__main__':
    main('look' in sys.argv)
