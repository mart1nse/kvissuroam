"""The bridges' ends brought to the street they come down to. vectors.py calls it on its list of bridges; `python3 -I tools/riga/bridgecheck.py` says what is left.

    python3 -I tools/riga/ends.py          (ten minutes, 0.5 GB; after ground.py: the laser scan past every street bridge's ends -> work/ends.pkl)
    python3 -I tools/riga/ends.py further  (three minutes: only those ends anew whose street is still up in the air there, 900 m on)
    python3 -I tools/riga/ends.py write    (90 s: the bridges alone put anew into vectors.json)
    python3 -I tools/riga/ends.py settle   (20 s: the bridges as they are, their ends once more laid to the ground, after `lower.py feet`)
    python3 -I tools/riga/ends.py lamps    (2 s, after furniture.py: the lamps at a dam's foot set up on it)

A bridge of the net has its height from the laser scan and the ground is laid up to its end every 2 m, so a deck met its street with a lip of 5 to 40 cm, and
a third of them stopped a metre or two short, over the slope under them. Here each end of a street's bridge goes on along its way (14 m at most) until the
ground or another deck is level with it, and what is left between the two is eased out over its last metres. A small footbridge that hangs in the air with
both its ends (a door's step on the map, a piece of stairs) is left out.
The scan calls a bridge's ramp "low plants" or "water" as often as ground, and then the ground under it was filled in from beside it, metres too low (Akmens
tilts' west end dipped 4 m, Salu tilts' 3). So the scan is read again along the street past each end, every return but trees' and houses', and as long as it
stands over the ground the bridge goes on there, at the scan's height and as wide as the scan has the roadway, on a dam between two walls (`wall`: drawn by
decks.js, solid by data.js), open where another street runs through under it. Between Dienvidu tilts and Slavu tilts that is 700 m of highway 5 to 8 m up.
Deck fields that are Riga's own: `wall` 1 is such a dam between two walls; `tube` 1 the lid of a street's tunnel through a dam (tubes.py: the ground under it is
the tunnel's floor, src/world/riga/damwall.js draws its walls and ceiling, what goes over it is a street on a bridge to every tool). A point of `pts` has two heights
(left, right) or five, evenly from left to right (joints.py), all points of one deck the same number.
"""
import math
import os
import pickle
import sys

import numpy as np
import shapely
import shapely.ops
from scipy import ndimage

LIP, JOINT = 0.62, 3.2
LEFT = 1                                                   # (a deck's left edge lies at P + (-tz, tx) * width, as src/world/decks.js has it)
GONE = [(1783, -6569), (2024, 5653)]                       # (bridges newer than the scan and the air photo: their height was the treetops' or none)


BANKS = []                                                 # (what went_on carried on: [points, heights, half widths, directions], from the bridge outwards; lower.py lays the ground by it)


def over(d, x, z):
    P, W, Y = d['P'], d['W'], d['Y']
    a, e = P[:-1], P[1:] - P[:-1]
    l2 = np.maximum((e * e).sum(1), 1e-9)
    l = np.sqrt(l2)
    t = ((x - a[:, 0]) * e[:, 0] + (z - a[:, 1]) * e[:, 1]) / l2
    lat = np.abs((x - a[:, 0]) * -e[:, 1] + (z - a[:, 1]) * e[:, 0]) / l
    tc = np.clip(t, 0, 1)
    ok = np.flatnonzero((lat <= W[:-1] + (W[1:] - W[:-1]) * tc) & (t >= -0.02) & (t <= 1.02))
    return None if not len(ok) else [float(Y[k] + (Y[k + 1] - Y[k]) * tc[k]) for k in ok]


def onward(P, e, links, T, far=170.0):
    """The way a street goes on from a bridge's end: points every 2 m."""
    u = P[e] - P[1 if e == 0 else -2]
    u = u / max(np.hypot(*u), 1e-6)
    out, at, left, off = [P[e]], P[e], far, None
    for _ in range(9 if far < 200 else 50):
        best, reach = None, 9.0 if off is None else 2.5     # (a bridge's middle is the scan's, the street's its map line's: up to 7 m apart)
        for j in T.query(shapely.Point(at).buffer(reach), predicate='intersects'):
            g = links[j]
            s0 = g.project(shapely.Point(at))
            away = g.distance(shapely.Point(at))
            for sg in (1, -1):                             # (from here to the link's one end, and to its other)
                more = g.length - s0 if sg > 0 else s0
                if more < 2:
                    continue
                q = shapely.get_coordinates(shapely.line_interpolate_point(g, [s0, s0 + sg * min(6.0, more)]))
                m = q[1] - q[0]
                c = float(m @ u / max(np.hypot(*m), 1e-6))
                if c > (0.96 if off is None else 0.85) and (best is None or c - away * 0.01 > best[0]):
                    best = c - away * 0.01, g, s0, sg, more
        if best is None:
            break
        _, g, s0, sg, more = best
        way = shapely.get_coordinates(shapely.line_interpolate_point(g, s0 + sg * np.arange(2.0, min(more, left) + 0.1, 2.0)))
        end = shapely.get_coordinates(shapely.line_interpolate_point(g, [s0 + sg * (more - min(4.0, more)), s0 + sg * more]))
        if off is None:
            off = at - shapely.get_coordinates(g.interpolate(s0))[0]
        gone = far - left + 2.0 * np.arange(1, len(way) + 1)
        out += list(way + off * np.clip(1 - gone / 80, 0, 1)[:, None])
        left -= more
        if left < 2:
            break
        at = end[1]
        u = (end[1] - end[0]) / max(np.hypot(*(end[1] - end[0])), 1e-6)
    if len(out) < 3:                                       # (no street there: a little way straight on)
        out = [P[e] + u * k * 2.0 for k in range(6)]
    return np.array(out)


def scanned(again=True):
    """work/ends.pkl: along the street past every street bridge's end, how high the scan has it: {(x, z) of the end, in whole metres: [x, z, y or NaN, ...]}.
    170 m of it, and 900 where the street is still up in the air there (Dienvidu tilts' way to Slavu tilts is 700 m of it). again=False: those alone anew."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import common as C
    import ground as U
    W = os.path.join(C.SRC, 'work')
    net = pickle.load(open(f'{W}/net.pkl', 'rb'))
    links = [np.asarray(q['pts'])[:, :2] for q in pickle.load(open(f'{W}/links.pkl', 'rb')) if not q['foot'] and len(q['pts']) > 1]
    links = [shapely.LineString(q) for q in links]
    T = shapely.STRtree(links)
    ends = {}
    for d in net['decks']:
        if not d['foot']:
            P = np.asarray(d['pts'])[:, :2]
            for e in (0, -1):
                ends[tuple(np.round(P[e]).astype(int).tolist())] = P, e
    old = {} if again else beyond(W)
    out = {k: way_from(old, P, e) for k, (P, e) in ends.items()}
    none = [k for k in ends if out[k] is None]
    if none:
        out.update(read(C, {k: onward(*ends[k], links, T) for k in none}))
    G = U.Ground(np.load(f'{W}/ground.npy', mmap_mode='r'))
    up = []
    for k in ends:
        b = out[k][-12:]
        low = b[:, 2] - G.at(b[:, :2])
        a = out[k][:8]
        near = a[:, 2] - G.at(a[:, :2])
        if (len(out[k]) > 60 and np.isfinite(low).sum() > 5 and 1.2 < np.nanmedian(low) < 12) or (np.isfinite(near).sum() > 3 and 0.4 < np.nanmedian(near) < 14):
            up.append(k)
    out.update(read(C, {k: onward(*ends[k], links, T, 900.0) for k in up}, wide=G))
    out['steps'] = flights()
    pickle.dump(out, open(f'{W}/ends.pkl', 'wb'))


def read(C, ways, wide=None):
    """How high the scan has each point of these ways; with the ground for wide also how far the roadway goes on level to its left and to its right (x, z, y, left, right)."""
    import laspy
    from scipy.spatial import cKDTree
    key = list(ways)
    mid = np.concatenate([ways[k] for k in key])
    off = np.arange(-24, 25) if wide is not None else np.zeros(1)
    n = []
    for k in key:
        q = np.gradient(ways[k], axis=0)
        q = ndimage.gaussian_filter1d(q, 2, axis=0, mode='nearest')
        n.append(np.c_[-q[:, 1], q[:, 0]] / np.maximum(np.hypot(*q.T), 1e-9)[:, None])
    n = np.concatenate(n)
    p = (mid[:, None] + n[:, None] * off[None, :, None]).reshape(-1, 2)
    y = np.full(len(p), np.nan)
    tile = np.c_[(p[:, 0] + C.E0) // 1000, (C.N0 - p[:, 1]) // 1000].astype(int)
    todo = sorted({tuple(t) for t in tile.tolist()})
    print(len(key), 'ends,', len(todo), 'sheets of the scan', flush=True)
    cell = lambda a, b: np.floor(a / 8).astype(np.int64) * 100003 + np.floor(b / 8).astype(np.int64)
    far = 0.6 if wide is not None else 1.2
    for t in todo:
        f = os.path.join(C.SRC, 'laz', '%d_%d.laz' % t)
        if not os.path.exists(f):
            continue
        i = np.flatnonzero((tile == t).all(1))
        K = cKDTree(p[i])
        who, high = [], []
        want = np.unique(np.concatenate([cell(p[i, 0] + a, p[i, 1] + b) for a in (-1.5, 0, 1.5) for b in (-1.5, 0, 1.5)]))
        with laspy.open(f) as r:
            for c in r.chunk_iterator(1_500_000):
                k = np.asarray(c.classification)
                x, z = np.asarray(c.x) - C.E0, C.N0 - np.asarray(c.y)
                near = np.isin(cell(x, z), want) & (k != 5) & (k != 6) & (k != 7)      # (first the 8 m cells the ways run through)
                if not near.any():
                    continue
                h = (np.asarray(c.z)[near] - C.H0).astype(np.float32)
                q = np.c_[x[near], z[near]]
                for dist, j in ([K.query(q, distance_upper_bound=far)] if wide is None else zip(*(a.T for a in K.query(q, 14, distance_upper_bound=far)))):
                    ok = np.isfinite(dist)
                    who.append(j[ok].astype(np.int32)), high.append(h[ok])
        if not who:
            continue
        who, high = np.concatenate(who), np.concatenate(high)
        o = np.lexsort((high, who))
        who, high = who[o], high[o]
        a = np.flatnonzero(np.r_[True, np.diff(who) > 0])
        m = np.diff(np.r_[a, len(who)])
        g = m > (2 if wide is not None else 4)
        y[i[who[a[g]]]] = high[a[g] + (m[g] * 0.3).astype(int)]                        # (a car on it stands over the road)
    y = y.reshape(-1, len(off))
    c = len(off) // 2
    rows = [mid[:, 0], mid[:, 1], y[:, c]]
    if wide is not None:
        up = y - wide.at(p).reshape(y.shape) > 0.4
        rows[2] = np.where(np.isfinite(y[:, c - 1:c + 2]).any(1), np.nanmedian(np.where(np.isfinite(y[:, c - 1:c + 2]).any(1)[:, None], y[:, c - 1:c + 2], 0), axis=1), np.nan)
        for sg in (1, -1):                                 # (left is + the way's own (-tz, tx))
            e = np.zeros(len(y))
            for i, (h, at, u) in enumerate(zip(y, rows[2], up)):
                bad = 0
                for j in range(1, c + 1):
                    v = h[c + sg * j]
                    if np.isfinite(v) and np.isfinite(at) and abs(v - at) < 0.22 + 0.06 * bad:
                        at, e[i], bad = v, j, 0
                    else:
                        bad += 1                           # (a barrier between two carriageways, or a strip of grass where the ground is wrong too)
                        if bad > (8 if u[c + sg * min(j + 2, c)] else 3):
                            break
            rows.append(np.where(np.isfinite(rows[2]), e + 0.5, np.nan))
    q = np.stack(rows, 1)
    print(int(np.isfinite(rows[2]).sum()), 'of', len(q), 'points of street with a height', flush=True)
    out, at = {}, 0
    for k in key:
        out[k] = q[at:at + len(ways[k])]
        at += len(ways[k])
    return out


def flights():
    """OpenStreetMap's flights of steps out of doors, as lines."""
    import osm
    return [np.array([q[:2] for q in p], float) for p, t, _ in osm.read()['w'] if t.get('highway') == 'steps' and len(p) > 1 and t.get('tunnel', 'no') == 'no' and t.get('indoor', 'no') == 'no']


def beyond(work):
    f = os.path.join(work, 'ends.pkl')
    return pickle.load(open(f, 'rb')) if os.path.exists(f) else None


def drawn(d, e, y0):
    """A bridge whose end the ground had drawn down (a tenth and more for its last 50 m, where the street really goes on at the bridge's height): its heights again
    from the scan's at the end, y0, to where the pull began."""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(d['P'], axis=0).T))]
    Y = d['Y']
    if e:
        s, Y = s[-1] - s[::-1], Y[::-1]
    top = np.interp(s + 8, s, Y)
    on = np.flatnonzero((s > 5) & ((top - Y) / np.maximum(np.minimum(s + 8, s[-1]) - s, 1) < 0.085))
    k = on[0] if len(on) else len(s) - 1
    if s[k] < 9:                                           # (no such pull)
        out = Y + (y0 - Y[0]) * np.clip(1 - s / max(20.0, abs(y0 - Y[0]) * 14), 0, 1)
    else:
        out = np.where(s < s[k], y0 + (Y[k] - y0) * s / s[k], Y)
    return out[::-1] if e else out


def way_from(beyond, P, e, off=5.0):
    """The scan's way on from this end; after a bake with other streets' widths an end lies some metres beside where the scan was read from."""
    u = P[e] - P[1 if e == 0 else -2]
    u = u / max(np.hypot(*u), 1e-6)
    best = None
    for k, b in beyond.items():
        if k == 'steps' or abs(k[0] - P[e][0]) > off + 1 or abs(k[1] - P[e][1]) > off + 1 or len(b) < 4:
            continue
        v = b[3, :2] - b[0, :2]
        c = float(v @ u) / max(float(np.hypot(*v)), 1e-6)
        m = float(np.hypot(*(b[0, :2] - P[e])))
        if c > 0.9 and m < off and (best is None or m < best[0]):
            best = m, b
    return best and best[1]


def crossed():
    """The streets, paths and tracks on the ground: (tree, lines)."""
    import common as C
    import osm
    g = [shapely.LineString(np.asarray(q['pts'])[:, :2]) for q in pickle.load(open(C.work('links.pkl'), 'rb')) if q['lvl'] <= 0 and len(q['pts']) > 1]
    g += [shapely.LineString(p) for p, t, _ in osm.read()['w'] if t.get('railway') in ('rail', 'tram') and len(p) > 1 and not t.get('bridge') and not t.get('tunnel')]
    return shapely.STRtree(g), g


def level(D, foot, decks, G):
    """Footbridges that lie on the ground from end to end where a street or a yard's way crosses them (a zebra on a slab, a covered walk by the airport): their railings
    stood across the roadway."""
    import common as C
    L = [shapely.LineString(np.asarray(q['pts'])[:, :2]) for q in pickle.load(open(C.work('links.pkl'), 'rb')) if q['lvl'] <= 0 and not q['foot'] and len(q['pts']) > 1]
    T, out = shapely.STRtree(L), set()
    for k, d in enumerate(D):
        g = shapely.LineString(d['P'])
        if not foot[k] or decks[k].get('w') or g.length < 2 or not len(T.query(g, predicate='crosses')):
            continue
        a = np.arange(0, g.length, 1.0)
        if (np.interp(a, np.r_[0, np.cumsum(np.hypot(*np.diff(d['P'], axis=0).T))], d['Y']) - G.at(shapely.get_coordinates(shapely.line_interpolate_point(g, a)))).max() < 0.65:
            out.add(k)
    if out:
        print(len(out), 'footbridges that lie on the ground across a street left out:', [d['P'][len(d['P']) // 2].round().astype(int).tolist() for k, d in enumerate(D) if k in out])
    return out


def went_on(decks, foot, D, G, beyond):
    """Ends whose street the ground misses (see above) carried on along it, as far as no other piece of the bridge is already there: first the ends' own heights as
    the scan has them, then the street past them, as wide as the scan has it."""
    n = 0
    ways, before = {}, {}
    for k, d in enumerate(D):
        if foot[k]:
            continue
        for e in (0, -1):
            b = way_from(beyond, d['P'], e)
            if b is None or len(b) < 4 or not np.isfinite(b[:4, 2]).any():
                continue
            hole = [i for i in range(len(b) - 5) if not np.isfinite(b[i:i + 6, 2]).any()]
            b = b[:hole[0]] if hole else b                 # (nothing there to be on: water, a drop)
            if len(b) < 4:
                continue
            y = b[:, 2].copy()
            ok = np.isfinite(y)
            y = np.interp(np.arange(len(y)), np.flatnonzero(ok), y[ok])
            y = ndimage.gaussian_filter1d(ndimage.median_filter(y, 7, mode='nearest'), 1.2, mode='nearest')          # (without the cars on it)
            jump = np.flatnonzero(np.abs(np.diff(y)) > 0.5)
            if len(jump):
                b, y = b[:jump[0]], y[:jump[0]]
            if len(y) < 4:
                continue
            low = y - G.at(b[:, :2])
            up = np.flatnonzero(low > 0.55)
            lift = y[0] - d['Y'][e]
            if len(up) and up[-1] <= 1 and len(low) > 6 and low[up[-1] + 1:up[-1] + 6].max() < 0.35:
                continue                                   # (a slit of two or three metres before firm ground: the end itself goes over it, see eased())
            if not len(up) or up[0] > 8 or abs(lift) > 9.5 or (abs(lift) > 4.5 and (len(y) < 25 or b.shape[1] < 5 or y[0] > d['Y'].max() + 1.5)):
                continue
            ways[k, e] = b, y, low
            before[k, e] = d['Y'].copy()
    for (k, e), (b, y, low) in ways.items():
        D[k]['Y'] = drawn(D[k], e, y[0])

    def undo(k, e):
        """This end as it was; the bridge's other end keeps what it got (its heights, and the points it may have gained in front)."""
        d, o = D[k], -1 if e == 0 else 0
        y, n = before[k, e].copy(), d.get('head', 0)
        core = {**d, 'P': d['P'][n:n + len(y)], 'Y': y}
        d['Y'][n:n + len(y)] = drawn(core, o, ways[k, o][1][0]) if (k, o) in ways else y
    old = [dict(d) for d in D]                             # (two carriageways side by side each go on: what the one gained does not stop the other)
    T = shapely.STRtree([shapely.LineString(d['P']).buffer(d['W'].max() + 1) for d in D])
    gained, streets = [], crossed()
    for (k, e), (b, y, low) in sorted(ways.items(), key=lambda q: -D[q[0][0]]['W'][q[0][1]]):
        d, q = D[k], decks[k]
        W0 = d['W'][e]
        t = np.gradient(b[:, :2], axis=0)
        t = ndimage.gaussian_filter1d(t, 2, axis=0, mode='nearest')
        t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
        nn = np.c_[-t[:, 1], t[:, 0]]
        w, c = np.full(len(y), W0), np.zeros(len(y))
        if b.shape[1] > 4 and np.isfinite(b[:, 3]).sum() > 4:
            l, r = (ndimage.gaussian_filter1d(ndimage.median_filter(np.interp(np.arange(len(y)), np.flatnonzero(np.isfinite(v)), v[np.isfinite(v)]), 15, mode='nearest'), 3, mode='nearest') for v in (b[:, 3], b[:, 4]))
            f = np.clip(np.arange(len(y)) / 10, 0, 1)
            w, c = W0 + ((l + r) / 2 - W0) * f, (l - r) / 2 * f
            w = np.clip(w, 2.4, 20)
        mid = b[:, :2] + nn * c[:, None]
        met = None
        # (a carriageway or a path that comes to its end beside this one goes on with it: it is nobody's other shore)
        with_ = {j for (j, f), (a, _, _) in ways.items() if np.hypot(*(a[0, :2] - b[0, :2])) < 16 and (a[3, :2] - a[0, :2]) @ (b[3, :2] - b[0, :2]) > 0}
        for i, p in enumerate(mid):
            if low[i] < 0.08:
                break
            if any(abs(h - y[i]) < 0.9 for j in T.query(shapely.Point(p), predicate='intersects') if j != k and j not in with_ and not foot[j] for h in over(old[j], *p) or []):
                met = i
                break
            if any(g['k'] != k and (g['u'][m := int(np.argmin(np.hypot(*(g['P'] - p).T)))] @ t[i]) < -0.8 and np.hypot(*(g['P'][m] - p)) < g['W'][m] and abs(g['Y'][m] - y[i]) < 0.9 for g in gained):
                met = i                                    # (the other end of the same way has come here already)
                break
        n_ = met if met is not None else len(y)
        up = np.flatnonzero(low[:n_] > 0.55)
        if not len(up) or up[0] > 8:
            if met is None:
                undo(k, e)
            continue
        last = up[0]
        for i in up:
            if i - last > 4:
                break
            last = i
        stop = next((i for i in range(last, n_) if low[i] < 0.08), min(last + 3, n_ - 1))
        if met is not None and stop >= n_ - 4:
            stop = min(met + 1, len(y) - 1)
        elif low[stop] > 0.6:                              # (the scan's street is still up there: down to the ground from here back)
            s = 2.0 * (stop - np.arange(len(y)))
            y = np.where(s >= 0, np.minimum(y, y[stop] - low[stop] + 0.08 * s), y)
        if stop < 2:
            if met is None:
                undo(k, e)
            continue
        i = np.unique(np.r_[np.arange(2, stop, 3), stop])
        BANKS.append((mid[:stop + 1], y[:stop + 1], w[:stop + 1], t[:stop + 1]))
        rs = []
        for j in i:                                        # (a railing where it stands over the ground; nothing where a side street comes in level)
            r = 0
            for bit, sg in ((1, 1), (2, -1)):
                side = mid[j] + nn[j] * sg * (w[j] + 1.0) * (1 if e else -1)
                r |= bit if y[j] - float(G.at(side[None])[0]) > 0.7 else 0
            rs.append(r)
        # (up there the street goes on a dam of earth between two walls, but for where another street runs through under it)
        dam = []
        for j in i:
            a = shapely.LineString([mid[j] + nn[j] * (w[j] + 1), mid[j] - nn[j] * (w[j] + 1)]).buffer(7, cap_style='flat')
            through = False
            for m in streets[0].query(a, predicate='intersects'):
                c = shapely.get_coordinates(shapely.intersection(streets[1][m], a))
                v = c[-1] - c[0] if len(c) > 1 else np.zeros(2)
                through |= abs(v @ nn[j]) > w[j] * 1.5 and abs(v @ nn[j]) > abs(v @ t[j])
            dam.append(not through)
        if e == 0:
            d['dam'] = np.r_[dam[::-1], d.get('dam', np.zeros(len(d['P']), bool))]
            d['head'] = len(i)
            d['P'], d['Y'], d['W'] = np.r_[mid[i[::-1]], d['P']], np.r_[y[i[::-1]], d['Y']], np.r_[w[i[::-1]], d['W']]
            q['rs'] = [*rs[::-1], *q['rs']]
        else:
            d['dam'] = np.r_[d.get('dam', np.zeros(len(d['P']), bool)), dam]
            d['P'], d['Y'], d['W'] = np.r_[d['P'], mid[i]], np.r_[d['Y'], y[i]], np.r_[d['W'], w[i]]
            q['rs'] = [*q['rs'], *rs]
        gained.append(dict(k=k, P=mid[:stop + 1], Y=y[:stop + 1], W=w[:stop + 1], u=t[:stop + 1]))
        n += 1
        print('  ', q.get('n'), 'goes on', int(stop * 2), 'm at', np.round(b[0, :2]).astype(int).tolist(), 'to', np.round(mid[stop]).astype(int).tolist(), 'the ground up to', round(float(low[:stop + 1].max()), 1), 'm too low,', 'to another deck' if met is not None else 'down', round(float(y[stop] - y[stop] + low[stop] if met is None else 0), 1), 'wide', round(float(2 * np.median(w[:stop + 1])), 1))
    return n


def unhooked(decks, foot, D, G):
    """A wide roadway whose middle turns off to the side in its last metres (the map's way goes on into the quay's street, Akmens tilts) ends straight: its edge folded back
    over itself there, a hand's breadth higher. Only down on the ground: up there another bridge goes on from that very end (Slavu tilts)."""
    n = []
    for k, d in enumerate(D):
        for e in (0, -1):
            P, W = d['P'], float(d['W'][e])
            Q = P if e == 0 else P[::-1]
            s = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]
            if foot[k] or W < 4 or s[-1] < 25:
                continue
            t = np.diff(Q, axis=0)
            t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
            near = [j for j in range(1, len(t)) if s[j] <= max(4.0, W * 0.8)]
            on = next((j for j in reversed(near) if t[0] @ t[j] < 0.94), None)
            if on is None:
                continue
            u = -t[on]                                     # (on: the piece it goes straight on from)
            far = float((Q[0] - Q[on]) @ u)
            if far < 0.5 or (np.abs(np.asarray(G.at(np.array([Q[0], Q[on] + u * far])), float) - d['Y'][e]) > 0.9).any():
                continue
            m = slice(on, None) if e == 0 else slice(None, len(P) - on)
            put = (lambda a, v: np.concatenate([[v], a[m]])) if e == 0 else (lambda a, v: np.concatenate([a[m], [v]]))
            q = decks[k]
            if q.get('rs'):
                r = q['rs'][e]
                q['rs'] = [r, *q['rs'][m]] if e == 0 else [*q['rs'][m], r]
            if 'dam' in d:
                d['dam'] = put(d['dam'], d['dam'][e])
            w = min(W, float(d['W'][on if e == 0 else len(P) - 1 - on]))
            d['P'], d['Y'], d['W'] = put(P, Q[on] + u * far), put(d['Y'], d['Y'][e]), put(d['W'], w)
            n.append((q.get('n'), d['P'][e].round().astype(int).tolist()))
    print('bridges whose end turned off to the side, straight now:', n)


def eased(decks, foot, G, beyond=None):
    """decks: vectors.py's; foot: which are footbridges; G: the ground (ground.Ground). Back come those that stay and which of them are footbridges."""
    import spans
    import young
    decks, foot = spans.laid(decks, foot)                  # (each at its own height where several lie over one another)
    stay = [k for k, d in enumerate(decks) if not any(min(np.hypot(p[0] - g[0], p[1] - g[1]) for p in d['pts']) < 30 for g in GONE)]
    # (a path beside a bridge newer than the scan is on that bridge: by itself it lay across the street below, a knee high)
    beside = lambda d: any(np.hypot(d['pts'][len(d['pts']) // 2][0] - x, d['pts'][len(d['pts']) // 2][1] - z) < 14 for x, z in young.NEW)
    stay = [k for k in stay if not (foot[k] and beside(decks[k]))]
    decks, foot = [decks[k] for k in stay], [foot[k] for k in stay]
    D = [{'P': np.array([p[:2] for p in d['pts']], float), 'Y': np.array([p[2] for p in d['pts']], float), 'W': np.array(d.get('ws') or [d['hw']] * len(d['pts']), float)} for d in decks]
    for k, d in enumerate(D):                              # (steps are no wider than 2.6 m: the foot of Kalnciema tilts' stood in Tapesu iela)
        if foot[k] and len(d['P']) > 1 and np.ptp(d['Y']) > 0.28 * float(np.hypot(*np.diff(d['P'], axis=0).T).sum()):
            d['W'] = np.minimum(d['W'], 1.3)
    on_street = level(D, foot, decks, G)
    D, decks, foot = ([v for k, v in enumerate(q) if k not in on_street] for q in (D, decks, foot))
    young.raised(decks, foot, D, G, onward, crossed())     # (those newer than the scan)
    more = went_on(decks, foot, D, G, beyond) if beyond else 0
    unhooked(decks, foot, D, G)
    T = shapely.STRtree([shapely.LineString(d['P']).buffer(d['W'].max() + 1) for d in D])

    def tops(p, k):
        """The ground there and every other street's deck over it."""
        out = [(float(G.at(np.asarray(p, float)[None])[0]), False)]
        for j in T.query(shapely.Point(p), predicate='intersects'):
            if j != k and (foot[k] or not foot[j]):
                out += [(h, True) for h in over(D[j], *p) or []]
        return out
    long = short = hang = 0
    lips, flights = [], []
    for k, d in enumerate(D):
        FAR = 6.0 if foot[k] else 14.0
        for e in (0, -1):
            P, Y = d['P'], d['Y']
            u = P[e] - P[1 if e == 0 else -2]
            u /= max(np.hypot(*u), 1e-6)
            y = Y[e]
            got = None
            for far in np.arange(0, FAR + 0.1, 0.5):
                h = min(tops(P[e] + u * far, k), key=lambda q: abs(q[0] - y))
                if abs(h[0] - y) <= LIP:
                    got = far, h[0]
                    break
            if got is None:                                # (two pieces of one bridge that the scan saw at different heights)
                for far in np.arange(0, FAR + 0.1, 0.5):
                    h = [q[0] for q in tops(P[e] + u * far, k) if q[1] and abs(q[0] - y) <= JOINT]
                    if h:
                        got = far, min(h, key=lambda q: abs(q - y))
                        break
            if got is None:                                # (the ground up to two metres off: the nearest to level of what is there)
                h = [(abs(h[0] - y), far, h[0]) for far in np.arange(0, FAR + 0.1, 0.5) for h in [min(tops(P[e] + u * far, k), key=lambda q: abs(q[0] - y))]]
                if min(h)[0] < (1.3 if foot[k] else 2.8):
                    got = min(h)[1:]
            if got is None:
                way = steps_down(P[e], y, (beyond or {}).get('steps') or [], G) if foot[k] else None
                if way is not None:
                    flights.append((way, k))
                else:
                    hang += 1
                continue
            far, h = got
            if far > 0:
                # (and a metre on, on to firm ground; three on another deck, whose end may lie at a slant)
                far += 3.0 if any(q[1] and abs(q[0] - h) < 0.01 for q in tops(P[e] + u * far, k)) else 1.0
                h2 = min(tops(P[e] + u * far, k), key=lambda q: abs(q[0] - h))[0]
                h = h2 if abs(h2 - h) < 0.4 else h
                P[e] = P[e] + u * far
                long += 1
            lips.append(abs(h - y))
            # (a station 2.5 m inside the end: a deck goes on level past its end by a seventh of its last piece)
            s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
            s = s if e == 0 else s[-1] - s
            q = decks[k]
            if len(s) > 1 and s[1 if e == 0 else -2] > 4:
                i = 1 if e == 0 else len(P) - 1
                f = 2.5 / s[1 if e == 0 else -2]
                a, b = (0, 1) if e == 0 else (len(P) - 1, len(P) - 2)
                P = d['P'] = np.insert(P, i, P[a] + (P[b] - P[a]) * f, 0)
                Y = d['Y'] = np.insert(Y, i, Y[a] + (Y[b] - Y[a]) * f)
                d['W'] = np.insert(d['W'], i, d['W'][a] + (d['W'][b] - d['W'][a]) * f)
                if q.get('rs'):
                    q['rs'] = [*q['rs'][:i], q['rs'][a], *q['rs'][i:]]
                if 'dam' in d:
                    d['dam'] = np.insert(d['dam'], i, d['dam'][a])
                s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
                s = s if e == 0 else s[-1] - s
            soft = max(12.0, abs(h - y) * 28)
            Y += (h - y) * np.clip(1 - s / soft, 0, 1) if s.max() > soft else (h - y) * np.clip(1 - s / s.max(), 0, 1)
            short += 1
    keep, lone = [], 0
    for k, d in enumerate(D):
        P, Y = d['P'], d['Y']
        d['rs'] = np.array(decks[k].get('rs') or [3] * len(P))
        if foot[k] and shapely.LineString(P).length < 12 and not any(q[1] == k for q in flights):
            up = []
            for e, r in ((0, 1), (-1, -2)):
                u = (P[e] - P[r]) / max(np.hypot(*(P[e] - P[r])), 1e-6)
                p = P[e] + u * 2.5
                near = [float(G.at(p[None])[0])] + [h for j in T.query(shapely.Point(p), predicate='intersects') if j != k for h in over(D[j], *p) or []]
                up.append(min(abs(h - Y[e]) for h in near) > 1.0)
            if any(up):
                lone += 1
                continue
        dam = d.pop('dam', None)
        cuts = [0, len(P) - 1] if dam is None else [0, *(np.flatnonzero(np.diff((dam[1:] & dam[:-1]).astype(int))) + 1).tolist(), len(P) - 1]
        for a, b in zip(cuts, cuts[1:]):                   # (a dam is a bridge with walls down to the ground: src/world/decks.js, data.js)
            q = decks[k] if dam is None or not (dam[a] and dam[a + 1]) else {**decks[k], 'wall': 1, 'w': 0, 'land': 1}
            keep.append({**d, **{n: d[n][a:b + 1] for n in ('P', 'Y', 'W', 'rs')}, 'q': q, 'foot': foot[k], **({} if len(cuts) < 3 else {'cut': [a > 0, b < len(P) - 1]})})
    for way, k in flights:
        q = {n: v for n, v in decks[k].items() if n not in ('ws', 'fw', 'w')}
        keep.append(dict(P=way[:, :2], Y=way[:, 2], W=np.full(len(way), 1.7), rs=np.full(len(way), 3), q={**q, 'land': 1, 'b': 'small'}, foot=True))
    import through
    more_, cut = len(keep), side_by_side(keep)
    import tubes
    cut += tubes.lids()                                    # (the streets in tunnels)
    cut, roads = through.mend(cut, G)                      # (every street goes through: no hole, step, railing or pier in it)
    import joints
    cut = [d for d in joints.once(cut) if float(np.max(d['Y'])) > -0.5]        # (a yard way carried on over the harbour's floor, by Eksporta iela)
    joints.smooth(cut, G)                                  # (and runs onto the bridges and off them without a step)
    cut += joints.webs(cut, G)
    joints.open_lanes(cut, G)
    joints.guarded(cut, G)
    for d in cut:
        if d['q'].get('tube'):
            d['H'] = tubes.across(d['P'], d['Y'], d['W'], G)
    stand = piers(cut, G, roads=roads)
    out = [row(d) for d in cut]
    print('bridges:', more, 'ends carried on along the street where the ground was too low;', short, 'ends brought level (', long, 'of them a little further on; the lips were', round(float(np.median(lips)), 2), 'm, a tenth over', round(float(np.percentile(lips, 90)), 2), '),', len(flights), 'flights of steps,', hang, 'end in the air,', lone, 'loose pieces of footbridge left out;', more_, 'bridges became', len(out), 'side by side, with no more railings across a roadway;', stand, 'piers')
    import json
    import common as C
    json.dump([[bool(d['foot']), *map(bool, d.get('cut') or (0, 0))] for d in cut], open(C.work('foot.json'), 'w'))     # (for settle and bridgecheck.py: a footbridge; its start, its end is another bridge's edge)
    return out, [d['foot'] for d in cut]


def row(d):
    """A deck as vectors.json has it."""
    q = {n: v for n, v in d['q'].items() if n not in ('ws', 'fw')}
    H = np.asarray(d.get('H', d['Y']), float).reshape(len(d['P']), -1)      # (at five places across: joints.py)
    H = H if np.abs(H - (H[:, :1] + (H[:, -1:] - H[:, :1]) * np.linspace(0, 1, H.shape[1]))).max() > 0.012 else H[:, [0, -1]]
    across = lambda h: [round(float(y), 2) for y in h]
    q.update(hw=round(float(np.median(d['W'])), 2), pts=[[round(float(a), 2), round(float(b), 2), *across(h)] for (a, b), h in zip(d['P'], H)], rs=[int(r) for r in d['rs']])
    if np.ptp(d['W']) > 0.3:
        q['ws'] = [round(float(w), 2) for w in d['W']]
    if d.get('fw'):
        q['fw'] = d['fw']
    if d.get('pr'):
        q['pr'] = d['pr']
    if d.get('cut'):
        q['cut'] = [bool(c) for c in d['cut']]             # (for bridgecheck.py: an end that is another deck's edge)
    return q


def steps_down(p, y, steps, G):
    """From a footbridge's end down the flights of steps that OpenStreetMap has there: points (x, z, y), or None."""
    way, at, left = [np.asarray(p, float)], np.asarray(p, float), list(steps)
    for _ in range(5):
        best = min(((np.hypot(*(l[e] - at)), i, e) for i, l in enumerate(left) for e in (0, -1)), default=(9, 0, 0))
        if best[0] > 3.0:
            break
        l = left.pop(best[1])
        l = l if best[2] == 0 else l[::-1]
        way += list(l if best[0] > 0.8 else l[1:])
        at = way[-1]
        if y - float(G.at(at[None])[0]) < 0.7:
            break
    way = np.array(way)
    way = way[np.r_[True, np.hypot(*np.diff(way, axis=0).T) > 0.3]]
    foot = float(G.at(way[-1][None])[0])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(way, axis=0).T))]
    if len(way) < 2 or s[-1] < 3 or not 0.4 < (y - foot) / s[-1] < 0.9 and not 0.7 < y - foot < s[-1] * 0.9:
        return None
    return np.c_[way, y + (foot - y) * s / s[-1]]


def ribbon(d):
    """The ground a bridge covers."""
    P, W = d['P'], d['W']
    t = np.gradient(P, axis=0)
    t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
    n = np.c_[-t[:, 1], t[:, 0]] * W[:, None]
    q = [shapely.Polygon([P[i] + n[i], P[i + 1] + n[i + 1], P[i + 1] - n[i + 1], P[i] - n[i]]).buffer(0) for i in range(len(P) - 1)]
    return shapely.union_all(q).buffer(0.1)


def height(d, p):
    """How high a bridge (or a street of through.py) is beside these points."""
    P = d['P'] if 'P' in d else d['p']
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    return np.interp(shapely.line_locate_point(shapely.LineString(P), shapely.points(p)), s, d['Y'])


def dense(d, step=4.0):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(d['P'], axis=0).T))]
    t = np.unique(np.concatenate([np.linspace(a, b, max(1, math.ceil((b - a) / step)) + 1) for a, b in zip(s, s[1:])]).round(3))
    i = np.clip(np.searchsorted(s, t, side='right') - 1, 0, len(s) - 2)
    P = np.c_[np.interp(t, s, d['P'][:, 0]), np.interp(t, s, d['P'][:, 1])]
    return {**d, 'P': P, 'Y': np.interp(t, s, d['Y']), 'W': np.interp(t, s, d['W']), 'rs': d['rs'][i] & d['rs'][np.minimum(i + 1, len(s) - 1)] if len(s) > 1 else d['rs']}


# two of the bridges over the Daugava stand on fewer piers than others: by Vansu tilts' pylon (tools/riga/river.py) 312 m are held by cables, and Dienvidu tilts
# has a pier under each of its six pylons
VANSU, ORANGE = ((-382.3, 112.6), 312.0), ((3757.9, 3774.1), (3384.4, 4177.6))


def known(g, L, P):
    """Where the piers of those two stand along the bridge, or None."""
    away = lambda p: g.interpolate(g.project(shapely.Point(p))).distance(shapely.Point(p))
    if L > 500 and away(VANSU[0]) < 6:
        a, on, end = g.project(shapely.Point(VANSU[0])), 1 if P[-1][0] > P[0][0] else -1, L if P[-1][0] > P[0][0] else 0
        return np.array([*np.arange(a + on * VANSU[1], end, on * 52.0), *np.arange(a - on * 46.0, L - end, -on * 46.0)])
    if L > 500 and max(away(p) for p in ORANGE) < 9:
        a, b = sorted(g.project(shapely.Point(p)) for p in ORANGE)
        return np.r_[a - 77, np.linspace(a, b, 6), b + 77]
    return None


def piers(decks, G, least=3.0, roads=()):
    """Where a bridge stands on a pier: a wall across under it, clear of the streets, the tracks and the bridges below. A strip beside another stands on that one's."""
    import common as C
    import osm
    below = []
    for r in pickle.load(open(C.work('links.pkl'), 'rb')):
        if r['lvl'] <= 0 and len(r['pts']) > 1:
            below.append((shapely.LineString(np.asarray(r['pts'])[:, :2]), r['w'] / 2 + 1.4, None))
    for p, t, _ in osm.read()['w']:
        if t.get('railway') in ('rail', 'tram') and len(p) > 1 and not t.get('bridge') and not t.get('tunnel'):
            below.append((shapely.LineString(p), 3.0, None))
    for d in decks:
        below.append((shapely.LineString(d['P']), float(np.median(d['W'])) + 1.0, d))
    for r in roads:                                        # (the streets as they really go there: through.py)
        if len(r['p']) > 4:
            below.append((shapely.LineString(r['p']), r['w'] / 2 + 1.4, r))
    T = shapely.STRtree([b[0] for b in below])

    def blocked(wall, y, own=None, more=2.0):
        """Whether a street, a track or a bridge below runs there."""
        for j in T.query(wall.buffer(16)):
            line, room, o = below[j]
            if o is own or wall.distance(line) > room:
                continue
            if o is None or float(height(o, shapely.get_coordinates(shapely.ops.nearest_points(line, wall)[0]))[0]) < y - more:
                return True
        return False
    shapes = [ribbon(d) for d in decks]
    S = shapely.STRtree(shapes)
    n = 0
    for k, d in enumerate(decks):
        P, Y, W = d['P'], d['Y'], d['W']
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        L = float(s[-1])
        if d['q'].get('tube'):                             # (its columns: tubes.py)
            continue
        if d['q'].get('wall'):                             # (a dam: a wall across at each end that stands up)
            d['pr'] = []
            for v, e, i in ((0.6, 0, 1), (L - 0.6, -1, -2)):
                if L > 4 and Y[e] - float(G.at(P[e][None])[0]) > 1.4:
                    c, u = np.array([np.interp(v, s, P[:, 0]), np.interp(v, s, P[:, 1])]), P[e] - P[i]
                    u = np.array([-u[1], u[0]]) / max(np.hypot(*u), 1e-6) * W[e]
                    wall = shapely.LineString([c + u, c - u])
                    if not any(wall.distance(shapely.LineString(r['p'])) < r['w'] / 2 + 0.6 and height(r, shapely.get_coordinates(shapely.ops.nearest_points(shapely.LineString(r['p']), wall)[0]))[0] < Y[e] - 1.4 for r in roads if len(r['p']) > 4):
                        d['pr'].append(np.round(c, 1).tolist())
            continue
        if L < 16 or np.median(W) < 1.0:
            continue
        t = np.gradient(P, axis=0)
        t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
        side = np.zeros(len(P), bool)                      # (is it the strip of a wider one there?)
        for sg in (1, -1):
            q = P + np.c_[-t[:, 1], t[:, 0]] * (sg * (W + 0.8))[:, None]
            for j in S.query(shapely.MultiPoint(q), predicate='intersects'):
                if j != k and np.median(decks[j]['W']) > np.median(W):
                    i = np.flatnonzero(shapely.contains_xy(shapes[j], *q.T))
                    side[i[np.abs(height(decks[j], q[i]) - Y[i]) < 1.0]] = True
        step = 60.0 if L > 300 and d['q'].get('w') else 28.0 if L > 60 else 20.0
        at = np.arange(1, max(1, round(L / step))) * L / max(1, round(L / step)) if L > step else np.array([])
        g = shapely.LineString(P)
        own = known(g, L, P)
        at = at if own is None else own[(own > 5) & (own < L - 5)]
        out = []
        for m in at:
            for shift in (0, 4, -4, 8, -8, 12, -12):
                v = float(np.clip(m + shift, 5, L - 5))
                c = np.array([np.interp(v, s, P[:, 0]), np.interp(v, s, P[:, 1])])
                u = np.array([np.interp(v, s, t[:, 0]), np.interp(v, s, t[:, 1])])
                y, w = float(np.interp(v, s, Y)), float(np.interp(v, s, W)) * 0.8
                if np.interp(v, s, side) > 0.5 or y - float(G.at(c[None])[0]) < least:
                    break
                wall = shapely.LineString([c + np.array([-u[1], u[0]]) * w, c - np.array([-u[1], u[0]]) * w])
                if not blocked(wall, y, d):
                    out.append([round(float(c[0]), 1), round(float(c[1]), 1)])
                    break
        if out:
            d['pr'] = out
            n += len(out)
    return n


def spare(d):
    """The same without the points nothing needs."""
    P, Y, W, r = d['P'], d['Y'], d['W'], d['rs']
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    keep = [0]
    for i in range(1, len(P) - 1):
        j = keep[-1]
        f = (s[j + 1:i + 1] - s[j]) / max(s[i + 1] - s[j], 1e-6)
        e = lambda a: np.abs(a[j + 1:i + 1] - (a[j] + (a[i + 1] - a[j]) * f)).max()
        if max(e(P[:, 0]), e(P[:, 1])) > 0.05 or e(Y) > 0.02 or e(W) > 0.12 or s[i + 1] - s[j] > 12 or r[i] != r[i + 1] or r[i] != r[i - 1]:
            keep.append(i)
    keep.append(len(P) - 1)
    return {**d, 'P': P[keep], 'Y': Y[keep], 'W': W[keep], 'rs': r[keep]}


def strip(d, n, a, b, l, h, jump):
    """What is left of a bridge from its point a to b, from l to h beside its middle. It goes on to the next point too: running out there at the bridge's edge, or
    a hole of four metres was left, or as wide as it was where the next piece takes over (jump)."""
    P, Y, W = d['P'], d['Y'], d['W']
    a0, b0 = max(a - 1, 0), min(b + 1, len(P))
    r = np.array(d['rs'][a0:b0])
    for at, e, more in ((0, a0, a0 < a), (-1, b0 - 1, b0 > b)):
        if not more:
            continue
        if jump[at]:
            x0, x1 = l[at], h[at]
        elif l[at] + h[at] > 0:
            x0, x1 = W[e] - 0.3, W[e]
            r[at] &= ~2
        else:
            x0, x1 = -W[e], 0.3 - W[e]
            r[at] &= ~1
        l, h = (np.r_[x0, l], np.r_[x1, h]) if at == 0 else (np.r_[l, x0], np.r_[h, x1])
    i = slice(a0, b0)
    was = d.get('cut') or [False, False]
    return {**d, 'cut': [a0 > 0 or a > 0 or was[0], b0 < len(P) or b < len(P) or was[1]], 'P': P[i] + n[i] * ((l + h) / 2)[:, None], 'Y': Y[i], 'W': (h - l) / 2, 'rs': r}


def side_by_side(decks):
    """A bridge's carriageways and paths come each with a deck of its own, as wide as the scan has the whole bridge there, so on Vansu tilts five lay over one
    another, each with railings along both its edges: across the roadway. What one deck covers is taken off the next (the widest stays whole), and no railing
    is left inside another deck. fw: a path that is gone that way leaves its pavement along the bridge's edge."""
    decks = [dense(d) for d in decks]
    for d in decks:                                        # (where another street crosses at the same height the scan had it three times as wide)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(d['P'], axis=0).T))]
        a = np.arange(0, s[-1] + 2, 2.0)
        m = np.interp(s, a, ndimage.median_filter(np.interp(a, s, d['W']), 51, mode='nearest'))
        w = np.interp(a, s, np.where(d['W'] > m * 1.25 + 0.8, m, d['W']))
        d['W'] = np.interp(s, a, np.minimum(w, ndimage.grey_opening(w, 25, mode='nearest') + 0.4))
    size = [2 * float(np.hypot(*np.diff(d['P'], axis=0).T) @ d['W'][1:]) for d in decks]
    first = sorted(range(len(decks)), key=lambda k: (decks[k]['foot'], -size[k]))
    laid, shape, paths = [], [], []
    for k in first:
        d = decks[k]
        P, Y, W = d['P'], d['Y'], d['W']
        g = ribbon(d)
        near = [j for j in range(len(laid)) if shape[j].intersects(g) and shape[j].intersection(g).area > 6]
        if near and len(P) > 1:
            t = np.gradient(P, axis=0)
            t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
            n = np.c_[-t[:, 1], t[:, 0]]
            m = 41
            v = np.linspace(-1, 1, m)[None] * (W[:, None] - 0.05)
            q = (P[:, None] + n[:, None] * v[..., None]).reshape(-1, 2)
            y = np.repeat(Y, m)
            over_ = np.zeros(len(q), bool)
            for j in near:
                i = np.flatnonzero(shapely.contains_xy(shape[j], *q.T))
                if len(i):
                    over_[i[np.abs(height(laid[j], q[i]) - y[i]) < 0.6]] = True
            over_ = over_.reshape(-1, m)
            lo, hi, state = np.full(len(P), 0.0), np.full(len(P), 0.0), np.zeros(len(P), int)      # (0 as it was, 1 a strip of it, 2 gone)
            for i, c in enumerate(over_):
                if c.mean() < 0.06:
                    lo[i], hi[i] = -W[i], W[i]
                    continue
                e = np.flatnonzero(np.diff(np.r_[1, c.astype(int), 1]))
                runs = sorted(((b - a, a, b) for a, b in zip(e[::2], e[1::2])), reverse=True)
                if not runs or runs[0][0] * 2 * W[i] / m < 0.8:
                    state[i] = 2
                elif len(runs) > 1 and (runs[1][0] > runs[0][0] * 0.3 or runs[1][0] * 2 * W[i] / m > 1.0):
                    lo[i], hi[i] = -W[i], W[i]
                else:
                    _, a, b = runs[0]
                    state[i] = 1
                    lo[i] = -W[i] if a == 0 else max(-W[i], v[i, a] - 0.3)
                    hi[i] = W[i] if b == m else min(W[i], v[i, b - 1] + 0.3)
            if state.any():
                if d['foot'] and (state > 0).mean() > 0.4:
                    paths.append(g)
                e = np.flatnonzero(np.diff(np.r_[1, (state == 2).astype(int), 1]))
                for a, b in zip(e[::2], e[1::2]):
                    if np.hypot(*np.diff(P[max(a - 1, 0):b + 1], axis=0).T).sum() < 3:
                        continue
                    L, H = (ndimage.median_filter(q[a:b], 3, mode='nearest') for q in (lo, hi))
                    turns = [0, *(np.flatnonzero(np.abs(np.diff(L + H)) > 3.0) + 1), b - a]      # (from one side of the bridge to the other: another piece)
                    for i0, i1 in zip(turns, turns[1:]):
                        c = strip(d, n, a + i0, a + i1, L[i0:i1], H[i0:i1], (i0 > 0, i1 < b - a))
                        laid.append(c), shape.append(ribbon(c))
                continue
        laid.append(d), shape.append(g)
    T = shapely.STRtree(shape)
    for k, d in enumerate(laid):
        P, Y, W = d['P'], d['Y'], d['W']
        t = np.gradient(P, axis=0)
        t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
        n = np.c_[-t[:, 1], t[:, 0]]
        rs, pave = np.array(d['rs']), [0, 0]
        for b, bit in enumerate((1, 2)):                   # (1 on the left of the way and 2 on the right, as src/world/data.js has them)
            sg = LEFT if bit == 1 else -LEFT
            for out_ in (0.4, 1.2):
                q = P + n * (sg * (W + out_))[:, None]
                for j in T.query(shapely.MultiPoint(q), predicate='intersects'):
                    if j != k:
                        i = np.flatnonzero(shapely.contains_xy(shape[j], *q.T))
                        if len(i):
                            i = i[np.abs(height(laid[j], q[i]) - Y[i]) < 0.9]
                            rs[i] &= ~bit
            q = P + n * (sg * (W - 1.0))[:, None]
            if not d['foot'] and np.median(W) > 2.2 and paths:
                on = np.zeros(len(P), bool)
                for g in paths:
                    on |= shapely.contains_xy(g, *q.T)
                if (on & (rs & bit > 0)).mean() > 0.5:
                    pave[b] = 2.6
        d['rs'] = rs
        if any(pave):
            d['fw'] = pave
    alone(laid)
    return [spare(d) for d in laid]


def alone(decks, short=9.0):
    """A scrap of railing with nothing at either of its ends stood in the middle of a roadway where two bridges run together: away with it."""
    runs = []
    for d in decks:
        P, W = d['P'], d['W']
        t = np.gradient(P, axis=0)
        t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
        n = np.c_[-t[:, 1], t[:, 0]]
        for bit in (1, 2):
            on = np.flatnonzero(np.diff(np.r_[0, (d['rs'] & bit > 0).astype(int), 0]))
            e = P + n * ((LEFT if bit == 1 else -LEFT) * W)[:, None]
            for a, b in zip(on[::2], on[1::2]):
                if b - a > 1:
                    runs.append((d, bit, a, b, shapely.LineString(e[a:b])))
    T = shapely.STRtree([r[4] for r in runs])
    for k, (d, bit, a, b, g) in enumerate(runs):
        if g.length < short and a > 0 and b < len(d['P']) and not any(len([j for j in T.query(shapely.Point(p).buffer(1.5), predicate='intersects') if j != k]) for p in (g.coords[0], g.coords[-1])):
            d['rs'][a:b] &= ~bit


def write(to=None):
    """The bridges of vectors.json made anew, the rest of it left as it is (vectors.py writes them too). to: another file to write it into, to look at first."""
    import json
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import common as C
    import vectors as V
    f = os.path.join(C.OUT, 'vectors.json')
    v = json.load(open(f))
    v['decks'] = [{**d, 'n': 'tilts'} if d['n'] == 'silta' else d for d in V.bridges(pickle.load(open(C.work('net.pkl'), 'rb')))]
    f = to or f
    json.dump(v, open(f + '.new', 'w'), ensure_ascii=False, separators=(',', ':'))
    os.replace(f + '.new', f)


def rails():
    """A railing wherever a car could drive off a bridge's edge, and the pieces of through.BY_HAND that are not there yet: for the bridges as vectors.json has them, the rest of them untouched."""
    import json
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import common as C
    import ground as U
    import joints
    import shapely
    import through
    f = os.path.join(C.OUT, 'vectors.json')
    v, foot = json.load(open(f)), json.load(open(C.work('foot.json')))
    assert len(foot) == len(v['decks']), 'ends.py write first'
    for pts, w, what, off in through.BY_HAND:
        a, b = np.array(pts[0][:2]), np.array(pts[-1][:2])
        if any(np.abs(np.array(d['pts'][0][:2]) - a).max() < 2 and np.abs(np.array(d['pts'][-1][:2]) - b).max() < 2 for d in v['decks']):
            continue
        stay = [not (off and shapely.contains_xy(shapely.box(*off), *np.array([p[:2] for p in d['pts']], float).T).all()) for d in v['decks']]
        print('by hand:', a, 'in place of', len(stay) - sum(stay), 'pieces')
        v['decks'], foot = [d for d, s in zip(v['decks'], stay) if s], [g for g, s in zip(foot, stay) if s]
        v['decks'].append({'k': 1, 'n': 'tilts', 'b': 'girder', **what, 'hw': w, 'pts': [list(p) if len(p) > 3 else [*p, p[2]] for p in pts], 'rs': [0] * len(pts)})
        foot.append([False, True, True])
    import tubes
    G = U.Ground(np.load(f'{U.WORK}/ground.npy', mmap_mode='r'))
    for k, d in enumerate(v['decks']):                     # (the lids over the streets in tunnels: as wide as tubes.py has them now, their edges at the ground's height)
        if d.get('tube'):
            t = next(t for t in tubes.lids() if np.hypot(*(t['P'].mean(0) - np.mean([p[:2] for p in d['pts']], axis=0))) < 8)
            t['H'] = tubes.across(t['P'], t['Y'], t['W'], G)
            v['decks'][k] = row(t)
    stay = [not joints.is_web(d['pts']) for d in v['decks']]      # (the pieces over slits are made anew)
    v['decks'], foot = [d for d, s in zip(v['decks'], stay) if s], [g for g, s in zip(foot, stay) if s]
    use = [dict(P=np.array([p[:2] for p in d['pts']], float), H=np.array([p[2:] for p in d['pts']], float), W=np.array(d.get('ws') or [d['hw']] * len(d['pts']), float), rs=np.array(d['rs'], int), q=d) for d in v['decks']]
    for d in joints.webs(use, G):
        d['q'] = {**d['q'], 'hw': float(d['W'][0]), 'new': 1}
        use.append(d)
        foot.append([False, True, True])
        print('a slit covered at', d['P'][0])
    got = {id(d['q']) for d in joints.open_lanes(use, G)} | {id(d['q']) for d in joints.guarded(use, G)} | {id(d['q']) for d in use if d['q'].pop('new', 0)}
    v['decks'] = [{**d['q'], 'pts': [[round(float(a), 2), round(float(b), 2), *(round(float(y), 2) for y in h)] for (a, b), h in zip(d['P'], d['H'])], 'rs': [int(r) for r in d['rs']],
                   **({'ws': [round(float(w), 2) for w in d['W']]} if 'ws' in d['q'] else {})} if id(d['q']) in got else d['q'] for d in use]
    json.dump(v, open(f + '.new', 'w'), ensure_ascii=False, separators=(',', ':'))
    os.replace(f + '.new', f)
    json.dump(foot, open(C.work('foot.json'), 'w'))


def settle():
    """The bridges as vectors.json has them, their ends laid once more to the ground lower.py feet has laid at their feet: nothing is made longer, shorter or anew, so that the two
    come to rest (each whole `write` finds its own ends again, and a place that was good may break)."""
    import json
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import common as C
    import ground as U
    import joints
    f = os.path.join(C.OUT, 'vectors.json')
    v = json.load(open(f))
    foot = json.load(open(C.work('foot.json')))
    assert len(foot) == len(v['decks']), 'ends.py write first'
    use = []
    for d, w in zip(v['decks'], foot):
        H = np.array([p[2:] for p in d['pts']], float)
        at = np.linspace(0, H.shape[1] - 1, joints.places(d.get('ws') or [d['hw']]))
        i = np.minimum(at.astype(int), H.shape[1] - 2)
        H = H[:, i] + (H[:, i + 1] - H[:, i]) * (at - i)
        use.append(dict(P=np.array([p[:2] for p in d['pts']], float), H=H, Y=H[:, H.shape[1] // 2].copy(), W=np.array(d.get('ws') or [d['hw']] * len(d['pts']), float), rs=np.array(d['rs'], int), q=d, fw=d.get('fw'), foot=w[0]))
    joints.smooth(use, U.Ground(np.load(f'{U.WORK}/ground.npy', mmap_mode='r')), again=True)
    joints.open_lanes(use, U.Ground(np.load(f'{U.WORK}/ground.npy', mmap_mode='r')))
    joints.guarded(use, U.Ground(np.load(f'{U.WORK}/ground.npy', mmap_mode='r')))
    v['decks'] = [d['q'] if d['q'].get('tube') else row(d) for d in use]
    json.dump(v, open(f + '.new', 'w'), ensure_ascii=False, separators=(',', ':'))
    os.replace(f + '.new', f)


def lamps():
    """The street lamps that furniture.py set just outside a dam's walls, down on the ground there, stand up on the dam behind its parapet (after furniture.py; again any time)."""
    import json
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import common as C
    dams = [d for d in json.load(open(os.path.join(C.OUT, 'vectors.json')))['decks'] if d.get('wall')]
    ways = [shapely.LineString([p[:2] for p in d['pts']]) for d in dams]
    along = [np.r_[0, np.cumsum(np.hypot(*np.diff(shapely.get_coordinates(g), axis=0).T))] for g in ways]
    T, moved = shapely.STRtree([g.buffer(d['hw'] + 3, cap_style='flat') for g, d in zip(ways, dams)]), 0
    for f in sorted(os.listdir(os.path.join(C.OUT, 'bm'))):
        f = os.path.join(C.OUT, 'bm', f)
        b, had = json.load(open(f)), moved
        L = b.get('lamps') or []
        for i in range(0, len(L), 5):
            if L[i] not in (0, 43):                        # (a lamp on a post of its own: LAMP and ROADLAMP of src/world/props.js)
                continue
            p = shapely.Point(L[i + 1], L[i + 2])
            for k in T.query(p, predicate='intersects'):
                s = ways[k].project(p)
                w = float(np.interp(s, along[k], dams[k].get('ws') or [dams[k]['hw']] * len(along[k])))
                r, q = ways[k].distance(p), ways[k].interpolate(s)
                if w - 0.45 < r < w + 2:
                    L[i + 1], L[i + 2] = round(q.x + (p.x - q.x) * (w - 0.5) / r, 1), round(q.y + (p.y - q.y) * (w - 0.5) / r, 1)
                    moved += 1
                    break
        if moved > had:
            json.dump(b, open(f + '.new', 'w'), separators=(',', ':'))
            os.replace(f + '.new', f)
    print(moved, 'lamps set up on the dams')


if __name__ == '__main__':
    settle() if 'settle' in sys.argv else rails() if 'rails' in sys.argv else lamps() if 'lamps' in sys.argv else write(*sys.argv[2:3]) if 'write' in sys.argv else scanned('further' not in sys.argv)
