"""The bridges' ends brought to the street they come down to. vectors.py calls it on its list of bridges; `python3 -I tools/riga/bridgecheck.py` says what is left.

    python3 -I tools/riga/ends.py        (some minutes, 0.5 GB; after ground.py: the laser scan past every street bridge's ends -> work/ends.pkl)

A bridge of the net has its height from the laser scan and the ground is laid up to its end every 2 m, so a deck met its street with a lip of 5 to 40 cm, and
a third of them stopped a metre or two short, over the slope under them. Here each end of a street's bridge goes on along its way (14 m at most) until the
ground or another deck is level with it, and what is left between the two is eased out over its last metres. A small footbridge that hangs in the air with
both its ends (a door's step on the map, a piece of stairs) is left out.
The scan calls a bridge's ramp "low plants" or "water" as often as ground, and then the ground under it was filled in from beside it, metres too low (Akmens
tilts' west end dipped 4 m, Salu tilts' 3). So the scan is read again along the street past each end, every return but trees' and houses', and as long as it
stands over the ground the bridge goes on there, at the scan's height.
"""
import math
import os
import pickle
import sys

import numpy as np
import shapely
from scipy import ndimage

LIP, JOINT = 0.62, 3.2
LEFT = 1                                                   # (a deck's left edge lies at P + (-tz, tx) * width, as src/world/decks.js has it)
GONE = [(1783, -6569), (2024, 5653)]                       # (bridges newer than the scan and the air photo: their height was the treetops' or none)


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
    for _ in range(9):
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


def scanned():
    """work/ends.pkl: along the street past every street bridge's end, how high the scan has it: {(x, z) of the end, in whole metres: [x, z, y or NaN, ...]}."""
    import laspy
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import common as C
    W = os.path.join(C.SRC, 'work')
    net = pickle.load(open(f'{W}/net.pkl', 'rb'))
    links = [np.asarray(q['pts'])[:, :2] for q in pickle.load(open(f'{W}/links.pkl', 'rb')) if not q['foot'] and len(q['pts']) > 1]
    links = [shapely.LineString(q) for q in links]
    T = shapely.STRtree(links)
    ways = {}
    for d in net['decks']:
        if not d['foot']:
            P = np.asarray(d['pts'])[:, :2]
            for e in (0, -1):
                ways[tuple(np.round(P[e]).astype(int).tolist())] = onward(P, e, links, T)
    key = list(ways)
    p = np.concatenate([ways[k] for k in key])
    y = np.full(len(p), np.nan)
    tile = np.c_[(p[:, 0] + C.E0) // 1000, (C.N0 - p[:, 1]) // 1000].astype(int)
    todo = sorted({tuple(t) for t in tile.tolist()})
    print(len(key), 'ends,', len(todo), 'sheets of the scan')
    from scipy.spatial import cKDTree
    for t in todo:
        f = os.path.join(C.SRC, 'laz', '%d_%d.laz' % t)
        if not os.path.exists(f):
            continue
        i = np.flatnonzero((tile == t).all(1))
        K = cKDTree(p[i])
        got = [[] for _ in i]
        with laspy.open(f) as r:
            for c in r.chunk_iterator(1_500_000):
                k = np.asarray(c.classification)
                x, z = np.asarray(c.x) - C.E0, C.N0 - np.asarray(c.y)
                near = np.zeros(len(x), bool)
                # (first the 8 m cells the ways run through)
                cell = lambda a, b: np.floor(a / 8).astype(np.int64) * 100003 + np.floor(b / 8).astype(np.int64)
                want = np.unique(np.concatenate([cell(p[i, 0] + a, p[i, 1] + b) for a in (-1.5, 0, 1.5) for b in (-1.5, 0, 1.5)]))
                near = np.isin(cell(x, z), want) & (k != 5) & (k != 6) & (k != 7)
                if not near.any():
                    continue
                h = np.asarray(c.z)[near] - C.H0
                dist, j = K.query(np.c_[x[near], z[near]], distance_upper_bound=1.2)
                for a, b in zip(j[np.isfinite(dist)], h[np.isfinite(dist)]):
                    got[a].append(b)
        for a, b in zip(i, got):
            if len(b) > 4:
                y[a] = np.percentile(b, 30)                # (a car on it stands over the road)
    out, n = {}, 0
    for k in key:
        out[k] = np.c_[ways[k], y[n:n + len(ways[k])]]
        n += len(ways[k])
    out['steps'] = flights()
    pickle.dump(out, open(f'{W}/ends.pkl', 'wb'))
    print(int(np.isfinite(y).sum()), 'of', len(y), 'points of street with a height')


def flights():
    """OpenStreetMap's flights of steps out of doors, as lines."""
    import osm
    return [np.array([q[:2] for q in p], float) for p, t, _ in osm.read()['w'] if t.get('highway') == 'steps' and len(p) > 1 and t.get('tunnel', 'no') == 'no' and t.get('indoor', 'no') == 'no']


def beyond(work):
    f = os.path.join(work, 'ends.pkl')
    return pickle.load(open(f, 'rb')) if os.path.exists(f) else None


def went_on(decks, foot, D, G, beyond):
    """Ends whose street the ground misses (see above) carried on along it, as far as no other piece of the bridge is already there."""
    n = 0
    T = shapely.STRtree([shapely.LineString(d['P']).buffer(d['W'].max() + 1) for d in D])
    old = [dict(d) for d in D]                             # (two carriageways side by side each go on: what the one gained does not stop the other)
    for k, d in enumerate(D):
        if foot[k]:
            continue
        for e in (0, -1):
            b = beyond.get(tuple(np.round(d['P'][e]).astype(int).tolist()))
            if b is None or len(b) < 4 or not np.isfinite(b[:4, 2]).any():
                continue
            hole = [i for i in range(len(b) - 2) if not np.isfinite(b[i:i + 3, 2]).any()]
            b = b[:hole[0]] if hole else b                 # (nothing there to be on: water, a drop)
            if len(b) < 4:
                continue
            y = b[:, 2].copy()
            ok = np.isfinite(y)
            y = np.interp(np.arange(len(y)), np.flatnonzero(ok), y[ok])
            y = ndimage.gaussian_filter1d(ndimage.median_filter(y, 7, mode='nearest'), 1.2, mode='nearest')          # (without the cars on it)
            low = y - G.at(b[:, :2])
            for i, p in enumerate(b[:, :2]):
                if any(abs(h - y[i]) < 0.9 for j in T.query(shapely.Point(p), predicate='intersects') if j != k and not foot[j] for h in over(old[j], *p) or []):
                    low[i:] = 0
                    break
            # (as far as the street stands clear of the ground, and from there to where the two are one)
            up = np.flatnonzero(low > 0.55)
            if not len(up) or up[0] > 8 or abs(y[0] - d['Y'][e]) > 4.5:
                continue
            last = up[0]
            for i in up:
                if i - last > 4:
                    break
                last = i
            stop = next((i for i in range(last, len(y)) if low[i] < 0.08), min(last + 3, len(y) - 1))
            if stop < 2 or np.abs(np.diff(y[:stop + 1])).max() > 0.5:
                continue
            i = np.unique(np.r_[np.arange(2, stop, 3), stop])
            # (the bridge's own last metres are the scan's too, where the ground had drawn them down)
            s = np.r_[0, np.cumsum(np.hypot(*np.diff(d['P'], axis=0).T))]
            s = s if e == 0 else s[-1] - s
            d['Y'] = d['Y'] + (y[0] - d['Y'][e]) * np.clip(1 - s / max(20.0, abs(y[0] - d['Y'][e]) * 14), 0, 1)
            w = d['W'][e]
            q = decks[k]
            t = np.gradient(b[:, :2], axis=0)
            t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
            rs = []
            for j in i:                                    # (a railing where it stands over the ground; nothing where a side street comes in level)
                r = 0
                for bit, sg in ((1, 1), (2, -1)):
                    side = b[j, :2] + np.array([-t[j, 1], t[j, 0]]) * sg * (w + 1.0) * (1 if e else -1)
                    r |= bit if y[j] - float(G.at(side[None])[0]) > 1.0 else 0
                rs.append(r)
            if e == 0:
                d['P'], d['Y'], d['W'] = np.r_[b[i[::-1], :2], d['P']], np.r_[y[i[::-1]], d['Y']], np.r_[np.full(len(i), w), d['W']]
                q['rs'] = [*rs[::-1], *q['rs']]
            else:
                d['P'], d['Y'], d['W'] = np.r_[d['P'], b[i, :2]], np.r_[d['Y'], y[i]], np.r_[d['W'], np.full(len(i), w)]
                q['rs'] = [*q['rs'], *rs]
            n += 1
            print('  ', q.get('n'), 'goes on', int(stop * 2), 'm at', np.round(b[0, :2]).astype(int).tolist(), 'the ground up to', round(float(low[:stop + 1].max()), 1), 'm too low')
    return n


def eased(decks, foot, G, beyond=None):
    """decks: vectors.py's; foot: which are footbridges; G: the ground (ground.Ground). Back come those that stay and which of them are footbridges."""
    stay = [k for k, d in enumerate(decks) if not any(min(np.hypot(p[0] - g[0], p[1] - g[1]) for p in d['pts']) < 30 for g in GONE)]
    decks, foot = [decks[k] for k in stay], [foot[k] for k in stay]
    D = [{'P': np.array([p[:2] for p in d['pts']], float), 'Y': np.array([p[2] for p in d['pts']], float), 'W': np.array(d.get('ws') or [d['hw']] * len(d['pts']), float)} for d in decks]
    more = went_on(decks, foot, D, G, beyond) if beyond else 0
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
        keep.append({**d, 'q': decks[k], 'foot': foot[k]})
    for way, k in flights:
        q = {n: v for n, v in decks[k].items() if n not in ('ws', 'fw', 'w')}
        keep.append(dict(P=way[:, :2], Y=way[:, 2], W=np.full(len(way), 1.7), rs=np.full(len(way), 3), q={**q, 'land': 1, 'b': 'small'}, foot=True))
    more_, cut = len(keep), side_by_side(keep)
    out = []
    for d in cut:
        q = {n: v for n, v in d['q'].items() if n not in ('ws', 'fw')}
        q.update(hw=round(float(np.median(d['W'])), 2), pts=[[round(float(a), 2), round(float(b), 2), round(float(y), 2), round(float(y), 2)] for (a, b), y in zip(d['P'], d['Y'])], rs=[int(r) for r in d['rs']])
        if np.ptp(d['W']) > 0.3:
            q['ws'] = [round(float(w), 2) for w in d['W']]
        if d.get('fw'):
            q['fw'] = d['fw']
        if d.get('cut'):
            q['cut'] = d['cut']                            # (for bridgecheck.py: an end that is another deck's edge)
        out.append(q)
    print('bridges:', more, 'ends carried on along the street where the ground was too low;', short, 'ends brought level (', long, 'of them a little further on; the lips were', round(float(np.median(lips)), 2), 'm, a tenth over', round(float(np.percentile(lips, 90)), 2), '),', len(flights), 'flights of steps,', hang, 'end in the air,', lone, 'loose pieces of footbridge left out;', more_, 'bridges became', len(out), 'side by side, with no more railings across a roadway')
    return out, [d['foot'] for d in cut]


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
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(d['P'], axis=0).T))]
    return np.interp(shapely.line_locate_point(shapely.LineString(d['P']), shapely.points(p)), s, d['Y'])


def dense(d, step=4.0):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(d['P'], axis=0).T))]
    t = np.unique(np.concatenate([np.linspace(a, b, max(1, math.ceil((b - a) / step)) + 1) for a, b in zip(s, s[1:])]).round(3))
    i = np.clip(np.searchsorted(s, t, side='right') - 1, 0, len(s) - 2)
    P = np.c_[np.interp(t, s, d['P'][:, 0]), np.interp(t, s, d['P'][:, 1])]
    return {**d, 'P': P, 'Y': np.interp(t, s, d['Y']), 'W': np.interp(t, s, d['W']), 'rs': d['rs'][i] & d['rs'][np.minimum(i + 1, len(s) - 1)] if len(s) > 1 else d['rs']}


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
    return {**d, 'cut': [a0 > 0 or a > 0, b0 < len(P) or b < len(P)], 'P': P[i] + n[i] * ((l + h) / 2)[:, None], 'Y': Y[i], 'W': (h - l) / 2, 'rs': r}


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


if __name__ == '__main__':
    scanned()
