"""The streets under Riga's bridges laid at their own height.

    python3 -I tools/riga/lower.py [look]       (20 s; after ground.py, bake.py and vectors.py, then `ends.py write`; look: only says what it would do)
    python3 -I tools/riga/lower.py feet         (40 s: only the ground where streets come off the bridges, feet.py; then `ends.py settle`)
    python3 -I tools/riga/lower.py open         (3 s: only the ways laid by hand, OPEN)
    python3 -I tools/riga/lower.py tubes        (5 s: only the streets in tunnels; then `ends.py rails`)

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
import joints as J  # noqa: E402

ROOM, AWAY, OFF = 2.9, 14.0, 45.0                           # m: from the ground to a bridge's top for a street under it; how far past the bridge the lift reaches; from a bridge's own end
# where a whole piece of an interchange is black tarmac that the scan calls water, and the ground was filled in from beside it: J. Cakstes gatve by Ziepniekkalna iela
BLACK = [[(2300, 5120), (2352, 5120), (2345, 5200), (2262, 5345), (2222, 5400), (2186, 5400), (2192, 5330), (2240, 5215)]]
# (and the ramp of Kugu iela up onto Akmens tilts between its two walls, beside the street in the tunnel)
BLACK.append([(-31, 1012), (-38, 1012), (-44, 990), (-45, 974), (-42, 955), (-33, 955), (-34, 975), (-34, 990)])
# streets over a pipe or a walkers' tunnel, where the ground was dug through from side to side: the canal under 13. janvara iela, a brook under Ranka dambis, Ogres iela's dam
BLACK += [[(1090, 509), (1114, 509), (1126, 505), (1126, 558), (1112, 568), (1090, 576)], [(-801, 902), (-783, 886), (-762, 908), (-779, 928)],
          [(4010, 2786), (4028, 2797), (4055, 2757), (4037, 2745)]]
# ways under a bridge that the scan sees lower than links.pkl has them: points with their heights, half width
OPEN = [([(-2083, 2262, 10.6), (-2091, 2266, 10.15), (-2097, 2269, 10.0), (-2107, 2274, 9.95)], 2.2),
        ([(579, 2841.8, 4.68), (585, 2841.4, 4.65), (588, 2841.1, 4.63), (592, 2840.7, 4.52), (600, 2840.0, 4.15), (612, 2839.0, 3.75), (624, 2838.0, 3.67)], 4.6),       # Mukusalas iela before its new bridge (newer than the scan)
        ([(-570, 143.8, 6.04), (-564, 141.3, 5.93), (-560, 139.7, 5.86), (-556, 138.2, 5.79), (-552, 136.7, 5.70)], 4.2)]      # the ramp by Vansu tilts (feet.py had led the walkers' way up its bank across it)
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


def onward(links, down, far=45.0, up=False):
    """on(k): a street's points and how far each is from a bridge's end, with up to 45 m of the streets that go straight on from both its ends."""
    f = C.work('widths-links.pkl')
    raw = pickle.load(open(f, 'rb')) if os.path.exists(f) else links
    if len(raw) != len(links) or any(len(a['pts']) != len(b['pts']) for a, b in zip(raw, links)):
        raw = links
    at = {}
    for k, q in enumerate(raw):
        if not q['foot'] and (up or links[k]['lvl'] <= 0) and len(q['pts']) > 1:      # (up: over the bridges too)
            for e in (0, -1):
                at.setdefault(node(q['pts'][e]), []).append((k, e))

    def way(k, e):
        """The points on from this end, nearest first."""
        got, d, left, seen = [], [], far, {k}
        while left > 0:
            P = np.asarray(links[k]['pts'], float)
            u = P[e, :2] - P[1 if e == 0 else -2, :2]
            best = None
            for j, f_ in at.get(node(raw[k]['pts'][e]), []):
                Q = np.asarray(links[j]['pts'], float)
                v = Q[1 if f_ == 0 else -2, :2] - Q[f_, :2]
                c = float(u @ v) / max(float(np.hypot(*u) * np.hypot(*v)), 1e-9)
                if j not in seen and c > 0.7 and (best is None or c > best[0]):
                    best = c, j, f_
            if best is None:
                break
            _, k, f_ = best
            seen.add(k)
            Q, D = np.asarray(links[k]['pts'], float), np.asarray(down[k], float)
            Q, D = (Q, D) if f_ == 0 else (Q[::-1], D[::-1])
            s = np.r_[0, np.cumsum(np.hypot(*np.diff(Q[:, :2], axis=0).T))]
            n = max(2, int(np.searchsorted(s, left)) + 1)
            got.append(Q[1:n]), d.append(D[1:n])
            left -= s[-1]
            e = -1 if f_ == 0 else 0
        return got, d

    def on(k):
        a, da = way(k, 0)
        b, db = way(k, -1)
        return np.concatenate([q[::-1] for q in a[::-1]] + [np.asarray(links[k]['pts'], float)] + b), np.concatenate([q[::-1] for q in da[::-1]] + [np.asarray(down[k], float)] + db)
    return on


def rails_over(G):
    """The railway's own bridges (rails.py draws them, vectors.json knows nothing of them) as lows() takes a bridge: from bank to bank, as high as the banks are."""
    import osm
    out = []
    for p, t, _ in osm.read()['w']:
        if t.get('railway') != 'rail' or t.get('bridge', 'no') == 'no' or len(p) < 2:
            continue
        g = shapely.LineString(p)
        a = np.linspace(0, g.length, max(2, int(g.length / 4)) + 1)
        q = shapely.get_coordinates(shapely.line_interpolate_point(g, a))
        out.append(dict(P=q, Y=np.interp(a, [0, g.length], G.at(q[[0, -1]])), W=np.full(len(q), 2.6)))
    return out


def lows(decks, links, G):
    """[x, z, height, half width] every metre along each street that passes under a bridge and does not lie at its height there."""
    D = [dict(P=np.array([p[:2] for p in d['pts']]), Y=np.array([p[2] for p in d['pts']]), W=np.array(d.get('ws') or [d['hw']] * len(d['pts']))) for d in decks if not d.get('wall')]
    own_decks = len(D)
    D += rails_over(G)
    S = [E.ribbon(d) for d in D]
    T = shapely.STRtree(S)
    down = from_bridges(links)
    out, said = [], []
    import tubes
    own = tubes.room()                                     # (the streets in tunnels have their heights from tubes.py)
    shapely.prepare(own)
    import osm
    ways = osm.read()['w']
    tracks = [(g, k) for k in ('rail', 'tram') for m in [shapely.line_merge(shapely.MultiLineString([p for p, t, _ in ways if t.get('railway') == k and len(p) > 1 and not t.get('bridge') and not t.get('tunnel')]))]
              for g in shapely.get_parts(m)]               # (a track is cut where a bridge begins over it)
    for g, kind in tracks:                                 # (the tracks: straight on under a bridge from 16 m before it to 16 m past it, as the ground is there)
        js = T.query(g, predicate='intersects')
        js = js[js < own_decks]
        if not len(js):
            continue
        a = np.arange(0, g.length, 1.0)
        p = shapely.get_coordinates(shapely.line_interpolate_point(g, a))
        z = G.at(p)
        on = np.zeros(len(a), bool)
        for j in js:
            m = np.flatnonzero(shapely.contains_xy(S[j], *p.T))
            on[m] |= E.height(D[j], p[m]) > z[m] - 0.5
        lab, n = ndimage.label(ndimage.binary_closing(np.pad(on, 40), iterations=20)[40:-40] | on)
        for k in range(1, n + 1):
            i = np.flatnonzero(lab == k)
            b0, b1 = i[0] - 16, i[-1] + 16
            if b0 < 0 or b1 >= len(a) or b1 - b0 > 130:
                continue
            line = np.interp(a[b0:b1 + 1], [a[b0], a[b1]], [np.median(z[max(0, b0 - 6):b0 + 1]), np.median(z[b1:b1 + 7])])
            off = z[b0:b1 + 1] - line
            if np.abs(line[-1] - line[0]) > 2.5 or off.max() < 0.35 or off.min() < -1.5:
                continue
            m = np.arange(b0, b1 + 1)
            out.append(np.c_[p[m], line, np.full(len(m), 1.9), off])
            said.append((round(float(off.max()), 1), p[m[int(np.argmax(off))]].round().astype(int).tolist(), kind + ' track', 99))
    on = onward(links, down)
    for k_, q in enumerate(links):
        if q['foot'] or q['lvl'] > 0 or len(q['pts']) < 2 or not len(T.query(shapely.LineString(np.asarray(q['pts'])[:, :2]), predicate='intersects')):
            continue
        P, dn = on(k_)                                     # (a street is cut in pieces of a few metres where others join it: with what goes on from both its ends)
        g = shapely.LineString(P[:, :2])
        js = T.query(g, predicate='intersects')
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]
        a = np.linspace(0, s[-1], max(3, int(s[-1])) + 1)
        p = np.c_[np.interp(a, s, P[:, 0]), np.interp(a, s, P[:, 1])]
        z = np.interp(a, s, P[:, 2])
        top = np.full(len(a), np.inf)
        for j in js:
            m = np.flatnonzero(shapely.contains_xy(S[j], *p.T))
            top[m] = np.minimum(top[m], E.height(D[j], p[m]))
        cov = (top - z > ROOM) & np.isfinite(top) & ~shapely.contains_xy(own, *p.T)
        if not cov.any():
            continue
        # (what the scan could not see under a wide bridge was filled in from the banks: straight through, where it is short)
        lab, n = ndimage.label(ndimage.binary_closing(np.pad(cov, 40), iterations=18)[40:-40] | cov)      # (two bridges close behind one another: one stretch)
        for k in range(1, n + 1):
            i = np.flatnonzero(lab == k)
            b0, b1 = max(i[0] - 2, 0), min(i[-1] + 2, len(a) - 1)
            line = np.interp(a[b0:b1 + 1], [a[b0], a[b1]], [z[b0], z[b1]])
            bent = z[b0:b1 + 1] - line                     # (under two bridges one behind the other up to 100 m, if it only goes up there: a street that goes down under them does)
            if b0 > 0 and b1 < len(a) - 1 and np.abs(bent).max() > 0.35 and (b1 - b0 < 60 or b1 - b0 < 100 and bent.min() > -0.35):
                z[b0:b1 + 1] = line
            # (or was lifted with the bank beside the bridge's end: a hump no street has)
            b0, b1 = max(i[0] - 18, 0), min(i[-1] + 18, len(a) - 1)
            g_ = G.at(p[[b0, b1]])
            line = np.interp(a[b0:b1 + 1], [a[b0], a[b1]], g_)
            if b1 - b0 < 110 and b0 > 0 and b1 < len(a) - 1 and (z[b0:b1 + 1] - line).max() > 0.6 and not (top[[b0, b1]] < 1e3).any():
                z[b0:b1 + 1] = np.minimum(z[b0:b1 + 1], line)
                top[b0:b1 + 1] = np.where(np.isfinite(top[b0:b1 + 1]), top[b0:b1 + 1], 999.0)      # (all of it laid, not only AWAY of it)
        near = ndimage.distance_transform_edt(~cov) * (a[1] - a[0]) <= AWAY
        # (a street that has just come down from a bridge itself goes by the bridge's end: its height in links.pkl is the bank's beside it)
        far = np.min([dn[i] + np.abs(a - s[i]) for i in range(len(s))], axis=0)
        cov, near = cov & (far > OFF), near & (far > OFF)
        if not cov.any():
            continue
        off = G.at(p) - z
        _, nn = J.frame(p)                                 # (the bank beside a bridge's end reaches in over the roadway's edge)
        side = np.max([G.at(p + nn * v * 0.35 * float(q['w'])) for v in (-1, 1)], axis=0) - z
        off = np.where((off > -0.1) & (off < 0.4) & (side > 0.4), side, off)
        near &= ~shapely.contains_xy(own, *p.T)
        use = cov | near & ~np.isfinite(top) & (off > 0) | (top == 999.0) & (far > OFF)      # (past the bridge only what was lifted there: links.pkl may be too high itself)
        lab, n = ndimage.label(near & ~np.isfinite(top) & (off < -0.1))
        dip = np.zeros(len(a), bool)
        for k in range(1, n + 1):                          # (but a short ditch beside or between bridges, right at its height before and after: the water the scan saw there)
            i = np.flatnonzero(lab == k)
            if i[0] > 0 and i[-1] < len(a) - 1 and i[-1] - i[0] < 14 and all(cov[j] or abs(off[j]) < 0.2 for j in (i[0] - 1, i[-1] + 1)):
                use[i] = dip[i] = True
        if np.abs(off[use]).max() < 0.12:
            continue
        w = float(q['w']) / 2
        out.append(np.c_[p[use], z[use], np.full(int(use.sum()), w), np.where(dip, 0, off)[use]])      # (0: such a ditch is no guess, below)
        i = np.flatnonzero(use)[np.argmax(np.abs(off[use]))]
        if abs(off[i]) > 0.4:
            said.append((round(float(off[i]), 1), p[i].round().astype(int).tolist(), q['type'] + ' ' + q['name'], round(float(far[i]))))
    st = np.concatenate(out) if out else np.zeros((0, 5))
    down_ = st[:, 4] > 0.6
    if down_.any():                                        # (a piece that was looked at alone takes a hump for the street: not where the way through it is known)
        d, _ = cKDTree(st[down_, :2]).query(st[:, :2], distance_upper_bound=6)
        st = st[~(np.isfinite(d) & (st[:, 4] < -0.05))]
    if len(st):                                            # (and of two that say different heights for one place the lower)
        a, b = cKDTree(st[:, :2]).query_pairs(2.5, output_type='ndarray').T
        up = st[a, 2] - st[b, 2]
        gone = np.zeros(len(st), bool)
        gone[a[up > 0.35]] = gone[b[up < -0.35]] = True
        st = st[~gone]
    return st, sorted(said, key=lambda t: -abs(t[0]))


def carried():
    """The ways on past the bridges' ends where ends.py finds the ground too low: E.BANKS."""
    import through
    import vectors as V

    class Enough(Exception):
        pass

    def enough(*a, **k):
        raise Enough
    E.BANKS.clear()
    was, through.mend = through.mend, enough
    try:
        V.bridges(pickle.load(open(C.work('net.pkl'), 'rb')))
    except Enough:
        pass
    through.mend = was
    return E.BANKS


def embanked(links, h):
    """{(row, column): height}: the embankments a highway comes down on, with the ramps beside it, where the scan calls the whole of it a bridge or water and the ground
    was filled in from beside it, 5 to 8 m too low (Slavu tilts to Dienvidu tilts, Kalnciema tilts, Lubanas iela, Krasta iela's interchange): the scan's own lowest
    layer there, as far as it hangs together with the street, but for what OpenStreetMap has as a bridge, and for the streets that run through under it."""
    S = [o for o in pickle.load(open(C.work('spans.pkl'), 'rb')) if o is not None and len(o['pts']) > 1]
    spans = [shapely.Polygon(np.r_[o['pts'][:, :2] + o['n'] * o['l'][:, None], (o['pts'][:, :2] - o['n'] * o['r'][:, None])[::-1]]).buffer(0) for o in S]
    B = shapely.STRtree(spans)
    L = [(shapely.LineString(np.asarray(q['pts'])[:, :2]), q['w'] / 2, q) for q in links if q['lvl'] <= 0 and not q['foot'] and q['ty'] != 10 and len(q['pts']) > 1]
    T = shapely.STRtree([g for g, _, _ in L])
    put, G = {}, U.Ground(h)
    for P, Y, W, t in carried():
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        low = Y - G.at(P)
        if s[-1] < 20 or low.max() < 1.0:
            continue
        i = max(2, np.flatnonzero(low > 0.3)[-1] + 1)
        g = shapely.LineString(np.r_[P[:i], [P[i - 1] + (P[i - 1] - P[i - 2]) / max(float(np.hypot(*(P[i - 1] - P[i - 2]))), 1e-6) * 8]])      # (and 8 m on, where the ground is good again)
        ring = g.buffer(float(W.max()) + 24, cap_style='flat')
        r, c, y = scanned(shapely.get_coordinates(ring.exterior if ring.geom_type == 'Polygon' else max(ring.geoms, key=lambda q: q.area).exterior))
        old = h[r, c]
        ok = y > old + 0.12
        r, c, y = r[ok], c[ok], y[ok]
        if not len(r):
            continue
        p = np.c_[U.X0 + 2.0 * c, U.Z0 + 2.0 * r]
        out = np.zeros(len(p), bool)
        for j in B.query(ring, predicate='intersects'):
            out |= shapely.contains_xy(spans[j], *p.T)
        for j in T.query(ring, predicate='intersects'):    # (a street through under it: across, and as low as the ground beside)
            q, w, q_ = L[j]
            a = shapely.get_coordinates(shapely.intersection(q, g.buffer(float(W.max()), cap_style='flat')))
            if len(a) < 2 or np.hypot(*(a[-1] - a[0])) < 6 or abs(float((a[-1] - a[0]) @ t[len(t) // 2])) > 0.75 * np.hypot(*(a[-1] - a[0])):
                continue
            m = g.project(shapely.Point(a.mean(0)))
            print('   crossed by', q_['name'], q_['type'], q_['lvl'], a.mean(0).round().astype(int).tolist(), round(m), 'm on, the ground', round(float(G.at(a.mean(0)[None])[0]), 1), 'under', round(float(np.interp(m, s, Y)), 1))
            if q_['lvl'] < 0:                              # (from there on; what lies between the bridge's end and that street stays the bridge's)
                out |= shapely.line_locate_point(g, shapely.points(p)) < m + w + 2.5
            elif m < 14:
                out |= shapely.distance(q, shapely.points(p)) < w + 2.5
        r, c, y, p = r[~out], c[~out], y[~out], p[~out]
        if not len(r):
            continue
        a = np.zeros((r.max() - r.min() + 1, c.max() - c.min() + 1), int)
        a[r - r.min(), c - c.min()] = 1
        lab, _ = ndimage.label(a, np.ones((3, 3)))
        lab = lab[r - r.min(), c - c.min()]
        mine = np.isin(lab, np.unique(lab[shapely.distance(g, shapely.points(p)) < 4]))
        if not mine.any():
            continue
        # (a street at the dam's foot, or one that goes in under its edge, keeps its roadway: told by how much of that the dam would cover)
        full, foot_, keeps = cKDTree(p[mine]), {}, []
        for j in T.query(ring, predicate='intersects'):
            q, w, q_ = L[j]
            m = np.arange(0, q.length, 1.0)
            a = shapely.get_coordinates(shapely.line_interpolate_point(q, m))
            if len(a) < 4:
                continue
            _, nn = J.frame(a)
            on_ = np.mean([np.isfinite(full.query(a + nn * w * v, distance_upper_bound=1.5)[0]) for v in (-0.9, -0.45, 0, 0.45, 0.9)], axis=0)
            on_ = ndimage.uniform_filter1d(on_, 31, mode='nearest')
            foot_[j] = on_
            low_ = (ndimage.maximum_filter1d(on_, 81, mode='nearest') < 0.6) & shapely.contains_xy(ring, *a.T)      # (a street that comes down off the dam is covered at one end)
            if low_.sum() > 8 and shapely.distance(g, shapely.points(a[low_])).min() > 4:
                keeps.append((cKDTree(a[low_]), w + 0.4))
            low_ &= on_ > 0
            if low_.sum() > 8 and shapely.distance(g, shapely.points(a[low_])).min() > 4:      # (not the way the dam is there for)
                near_ = np.isfinite(cKDTree(a[low_]).query(p, distance_upper_bound=w + 0.8)[0]) & (y - h[r, c] > 0.6)
                n_ = int((mine & near_).sum())
                mine &= ~near_
                if n_ > 3:
                    print('   beside', q_['name'], q_['type'], a[low_][0].round().astype(int).tolist(), 'to', a[low_][-1].round().astype(int).tolist(), n_, 'nodes left to it')
        if not mine.any():
            continue
        for R, K, v in zip(r[mine], c[mine], y[mine]):
            put[int(R), int(K)] = float(v)
        # (a street up there by the map's line has its whole roadway on it: the line lies up to two metres off, and the bank's edge would run under a wheel)
        top = cKDTree(p[mine])
        wide = 0
        for j in T.query(ring, predicate='intersects'):
            q, w, q_ = L[j]
            a = shapely.get_coordinates(shapely.line_interpolate_point(q, np.arange(0, q.length, 1.0)))
            a = a[shapely.contains_xy(ring, *a.T) & (foot_[j] >= 0.55 if j in foot_ else True)]
            if len(a) < 10:
                continue
            on_ = top.query(a, distance_upper_bound=1.6)
            a, i_ = a[np.isfinite(on_[0])], on_[1][np.isfinite(on_[0])]
            if len(a) < 10:
                continue
            for x, z in a:
                for K in range(int((x - w - 1.2 - U.X0) // 2) + 1, int((x + w + 1.2 - U.X0) // 2) + 1):
                    for R in range(int((z - w - 1.2 - U.Z0) // 2) + 1, int((z + w + 1.2 - U.Z0) // 2) + 1):
                        n = np.array([U.X0 + 2.0 * K, U.Z0 + 2.0 * R])
                        if (R, K) in put or np.hypot(*(n - (x, z))) > w + 1.2 or any(spans[k].contains(shapely.Point(n)) for k in B.query(shapely.Point(n))):
                            continue
                        if any(t_.query(n)[0] < w_ for t_, w_ in keeps):       # (a ramp's drawn width reaches over the street at its foot)
                            continue
                        d, k = top.query(n)
                        v = float(y[mine][k])
                        if d < w + 4 and v - 1.0 > h[R, K]:
                            put[R, K], wide = v, wide + 1
        print('  an embankment at', P[0].round().astype(int).tolist(), 'to', P[-1].round().astype(int).tolist(), int(mine.sum()), 'nodes and', wide, 'at its edges, up to', round(float((y - h[r, c])[mine].max()), 1), 'm up')
    return put


def banks(links, G):
    """{(row, column): height}: the nodes along the streets that ends.py has to carry on past a bridge's end because the ground is too low there (black tarmac that the
    scan calls water, and the streets that are newer than the scan): the ground is laid up under them instead, a bank for a dam, from the far end up to where another street
    runs through under it or close beside it; there the dam between two walls stays."""
    import osm
    carried()
    L = [(shapely.LineString(np.asarray(q['pts'])[:, :2]), 1.2 if q['foot'] else q['w'] / 2) for q in links if q['lvl'] <= 0 and len(q['pts']) > 1]
    L += [(shapely.LineString(p), 1.8) for p, t, _ in osm.read()['w'] if t.get('railway') in ('rail', 'tram') and len(p) > 1 and not t.get('bridge') and not t.get('tunnel')]
    T = shapely.STRtree([g for g, _ in L])
    put, all_, laid = {}, 0, 0
    for P, Y, W, t in E.BANKS:
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        a = np.arange(0, s[-1] + 0.5, 1.0)
        p, y, w = np.c_[np.interp(a, s, P[:, 0]), np.interp(a, s, P[:, 1])], np.interp(a, s, Y), np.interp(a, s, W)
        u = np.c_[np.interp(a, s, t[:, 0]), np.interp(a, s, t[:, 1])]
        n = np.c_[-u[:, 1], u[:, 0]]
        bad = np.zeros(len(a), bool)
        for i in np.flatnonzero(y - G.at(p) > 0.4):
            c = shapely.LineString([p[i] - n[i] * (w[i] + 12), p[i] + n[i] * (w[i] + 12)])
            for j in T.query(c, predicate='intersects'):
                g, r = L[j]
                q = shapely.get_coordinates(shapely.intersection(g, c))[0]
                lat = abs(float((q - p[i]) @ n[i]))
                d = shapely.get_coordinates(shapely.line_interpolate_point(g, [max(0, (v := g.project(shapely.Point(q))) - 2), min(g.length, v + 2)]))
                d = d[1] - d[0]
                along = abs(float(d @ u[i])) / max(float(np.hypot(*d)), 1e-6)
                if (lat > w[i] - 0.5 or along < 0.8) and lat < w[i] + r + 2.0 and float(G.at(q[None])[0]) < y[i] - 0.9:
                    bad[max(0, i - 4):i + 5] = True
        k = np.flatnonzero(bad)
        i0 = k[-1] + 1 if len(k) else 0
        low = y - G.at(p)
        all_ += len(a)
        if len(a) - i0 < 6 or low[-1] > 0.6 or low[i0:].max() < 0.3:      # (or it goes on to another bridge)
            continue
        laid += len(a) - i0
        print('  a bank at', P[0].round().astype(int).tolist(), 'to', P[-1].round().astype(int).tolist(), round(float(low[i0:].max()), 1), 'm up at most,', len(a) - i0, 'of its', len(a), 'm')
        p, y, w, u = p[i0:], y[i0:], w[i0:], u[i0:]
        c = np.arange(int((p[:, 0].min() - 25 - U.X0) // 2), int((p[:, 0].max() + 25 - U.X0) // 2) + 2)
        r = np.arange(int((p[:, 1].min() - 25 - U.Z0) // 2), int((p[:, 1].max() + 25 - U.Z0) // 2) + 2)
        C_, R_ = (v.ravel() for v in np.meshgrid(c, r))
        q = np.c_[U.X0 + 2.0 * C_, U.Z0 + 2.0 * R_]
        d, i = cKDTree(p).query(q)
        v = q - p[i]
        ok = ((i > 0) | ((v * u[0]).sum(1) > -0.6)) & (d < w[i] + 2.6)     # (not on under the bridge)
        f = np.clip((w[i] + 2.6 - d) / 1.6, 0, 1)
        for R, K, y_, f_ in zip(R_[ok], C_[ok], y[i[ok]] - 0.03, f[ok]):
            old = float(G.h[R, K]) if hasattr(G, 'h') else float(G.at(np.array([[U.X0 + 2.0 * K, U.Z0 + 2.0 * R]]))[0])
            new = old + (y_ - old) * f_
            if new > max(old + 0.02, put.get((int(R), int(K)), -99)):
                put[int(R), int(K)] = new
    print(laid, 'm of the', all_, 'm that go on past a bridge lie on the ground now')
    return put




def scanned(ring):
    """The nodes of a piece of ground whose black tarmac the scan calls water, at the lowest layer the scan has there: (row, column, height)."""
    import laspy
    g = shapely.Polygon(ring)
    x0, z0, x1, z1 = g.bounds
    R = []
    for e in range(int((x0 + C.E0) // 1000), int((x1 + C.E0) // 1000) + 1):
        for n in range(int((C.N0 - z1) // 1000), int((C.N0 - z0) // 1000) + 1):
            f = os.path.join(C.SRC, 'laz', f'{e}_{n}.laz')
            if not os.path.exists(f):
                continue
            with laspy.open(f) as r:
                for c in r.chunk_iterator(2_000_000):
                    x, z = np.asarray(c.x) - C.E0, C.N0 - np.asarray(c.y)
                    m = (x > x0 - 1) & (x < x1 + 1) & (z > z0 - 1) & (z < z1 + 1) & ~np.isin(np.asarray(c.classification), [3, 4, 5, 6, 7, 18])
                    R.append(np.c_[x[m], z[m], np.asarray(c.z)[m]])
    R = np.concatenate(R)
    c, r = np.round((R[:, 0] - U.X0) / 2).astype(int), np.round((R[:, 1] - U.Z0) / 2).astype(int)
    c0, r0 = c.min(), r.min()
    a = np.full((r.max() - r0 + 1, c.max() - c0 + 1), np.nan)
    key = (r - r0) * a.shape[1] + c - c0
    o = np.lexsort((R[:, 2], key))
    key, y = key[o], R[o, 2]
    b = np.r_[0, np.flatnonzero(np.diff(key)) + 1, len(key)]
    for i, j in zip(b, b[1:]):
        q = y[i:j]
        n = np.searchsorted(q, q + 0.35) - np.arange(j - i)
        f = np.flatnonzero(n >= max(3, 0.15 * (j - i)))
        if len(f):
            a.flat[key[i]] = np.median(q[f[0]:f[0] + n[f[0]]])
    a = ndimage.generic_filter(a, lambda v: np.nanmedian(v) if np.isfinite(v).any() else np.nan, 3)
    rr, cc = np.nonzero(np.isfinite(a))
    m = shapely.contains_xy(g, U.X0 + 2.0 * (cc + c0), U.Z0 + 2.0 * (rr + r0))
    return (rr + r0)[m], (cc + c0)[m], a[rr, cc][m]


def lay(h, put):
    """Nodes of the ground put at a height, in work/ground.npy and in the squares they lie in."""
    squares = {}
    for (R, K), v in put.items():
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


def at_feet(h, G, links, wet, look):
    """The ground where the streets come off the bridges (feet.py)."""
    import feet
    put = feet.level(json.load(open(f'{C.OUT}/vectors.json'))['decks'], links, G, onward(links, from_bridges(links), far=22.0, up=True), wet)
    if put and not look:
        lay(h, put)
    put = feet.through(json.load(open(f'{C.OUT}/vectors.json'))['decks'], h)
    if put and not look:
        lay(h, put)


def main(look, bank):
    links = pickle.load(open(C.work('links.pkl'), 'rb'))
    h = np.load(f'{U.WORK}/ground.npy', mmap_mode='c' if look else 'r+')
    wet = np.load(f'{U.WORK}/wet.npy', mmap_mode='r')
    G = U.Ground(h)
    if 'feet' in sys.argv:                                 # (nothing but those and OPEN's: with ends.py settle)
        at_feet(h, G, links, wet, look)
        if look:
            return
    if 'tubes' in sys.argv:                                # (nothing but the streets in tunnels: with ends.py rails)
        import tubes
        put = tubes.dig(h, links)
        return lay(h, put) if put and not look else None
    only = 'open' in sys.argv or 'feet' in sys.argv                              # (nothing but OPEN's own ways)
    if bank:
        put = {(int(r), int(c)): float(y) for ring in BLACK for r, c, y in zip(*scanned(ring)) if y > h[r, c] + 0.12}
        print(len(put), 'nodes of black tarmac up')
        if put:
            lay(h, put) if not look else [h.__setitem__(k, v) for k, v in put.items()]
        put = embanked(links, h)
        if put:
            lay(h, put) if not look else [h.__setitem__(k, v) for k, v in put.items()]
        put = banks(links, G)
        if put and not look:
            lay(h, put)
        import tubes
        put = tubes.dig(h, links)                          # (the streets in tunnels)
        if put and not look:
            lay(h, put)
        return
    st, said = (np.zeros((0, 5)), []) if only else lows(json.load(open(f'{C.OUT}/vectors.json'))['decks'], links, G)
    for q in said:
        print('  the ground', q[0], 'm off at', q[1], q[2], f'({q[3]} m along the streets from a bridge\'s end)')
    print(len(said), 'streets under bridges lay more than 0.4 m off their height')
    for P, w in OPEN:
        P = np.array(P, float)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]
        a = np.arange(0, s[-1] + 0.1, 1.0)
        p = np.stack([np.interp(a, s, P[:, c]) for c in range(3)], 1)
        if only and np.abs(G.at(p[:, :2]) - p[:, 2]).max() < 0.06:      # (it lies there already)
            continue
        st = np.concatenate([st, np.c_[p, np.full(len(a), w), G.at(p[:, :2]) - p[:, 2]]])
    if look or not len(st):
        return at_feet(h, G, links, wet, look)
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
    lay(h, {(int(R), int(K)): float(v) for (R, K), v in zip(rc[ok], new[ok])})
    if not only:
        at_feet(h, G, links, wet, look)


if __name__ == '__main__':
    main('look' in sys.argv, 'banks' in sys.argv)
