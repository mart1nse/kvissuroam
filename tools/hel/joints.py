"""Where one length of a railway, metro or tram line goes on as the next, both lie equally high (public/data/hel/rails.json). Helsinki's last step for its
tracks, after rails.py, mend.py and tools/bake/bridges.sh, as it reads the ground and the bridges they leave:

    python3 tools/hel/joints.py [look]

rails.py cuts every line where another crosses it, over it or under it, and then asks each length by itself what it lies on. So
  - a length a metre or two long between two crossings, or one right under a street's bridge, took the bridge that passes over it for its own: three
    railway tracks lay across the top of Hakamäentie (1);
  - a tram's rails went down to the ground under a bridge for the last metre or two before its edge (2);
  - a railway's own bridge that ends at a switch had nothing to tell it how high the next track lies: the Ring Rail Line came to Hiekkaharju 10 m over the main
    line it joins there, and the metro's switches by Kulosaari lay on the shore, 11 m under their bridge (3).
A second run changes nothing. (Martin, 24 Dec 2026: "the usual underpass and overpass audit")"""
import json
import math
import os
import sys

import numpy as np
import shapely

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'bake'))
LOOK = 'look' in sys.argv
sys.argv = [sys.argv[0], 'city=hel', 'look']
import bridge_ends as B                                    # noqa: E402

FILE = os.path.join(HERE, '..', '..', 'public', 'data', 'hel', 'rails.json')
DECK, HEAVY = 16, (1, 2, 3)
WIRE = 5.5                                                 # (the trams' wire over their rails: rails.py)
EAST = (1858, 12.15)                                       # (where Thunder's own piece of the metro hands over to the city's, and how high: src/world/hel/metro.js)


def follow(P, kind, heavy):
    """The lines whole: lists of (length, whether it is gone along from its beginning), each the straight continuation of the one before."""
    ids = [i for i in range(len(P)) if (kind[i] in HEAVY) == heavy]
    E = [(i, e) for i in ids for e in (0, 1)]
    at = np.array([P[i][-e] for i, e in E])
    tree, no = shapely.STRtree(shapely.points(at)), {q: j for j, q in enumerate(E)}

    def out(i, e):
        l = shapely.LineString(P[i])
        q = l.interpolate(min(6, l.length) if e == 0 else max(l.length - 6, 0))
        v = np.array([q.x, q.y]) - P[i][-e]
        return v / (np.hypot(*v) or 1)
    D = [out(*q) for q in E]

    def on(i, e):
        j = no[(i, e)]
        m = [k for k in tree.query(shapely.Point(at[j]), 'dwithin', distance=0.6) if E[k][0] != i and D[j] @ D[k] < -0.9]
        k = min(m, key=lambda k: D[j] @ D[k], default=None)
        return None if k is None or min((q for q in tree.query(shapely.Point(at[k]), 'dwithin', distance=0.6) if E[q][0] != E[k][0]), key=lambda q: D[k] @ D[q]) != j else E[k]
    used, lines = set(), []
    for i in ids:
        if i in used:
            continue
        a, seen = (i, 0), {i}
        while (n := on(*a)) and n[0] not in seen:
            a = (n[0], 1 - n[1])
            seen.add(n[0])
        l, a = [], (a[0], a[1])
        while a and a[0] not in used:
            used.add(a[0])
            l.append((a[0], a[1] == 0))
            a = on(a[0], 1 - a[1])
        lines.append(l)
    return lines


def closed(h, w):
    """The least line over a line of heights a metre apart that does not lie down between two of its points up to w metres from one another."""
    out, n = h.copy(), len(h)
    for a in range(1, w):
        p = np.concatenate([np.full(min(a, n), -1e9), h[:-a]])[:n]
        for b in range(1, w - a + 1, 1 if w < 40 else 2):
            q = np.concatenate([h[b:], np.full(min(b, n), -1e9)])[:n]
            out = np.maximum(out, (p * b + q * a) / (a + b))
    return out


def span(c, d, P, kind, up):
    """(4), in place: `up`, the lengths of track, and the bridges of their own."""
    V = c.D
    laid = new = 0
    # (a length of tram line that had the bridge over it for its own: metres over the track on both sides)
    for b in list(d['b']):
        l = shapely.LineString(P[b[0]])
        y = [q / 100 - B.height(*l.interpolate(np.clip(a / 10 + o, 0, l.length)).coords[0]) for q, a, o in ((b[5], b[1], -3), (b[-1], b[2], 3))]
        if kind[b[0]] not in HEAVY and b[2] - b[1] < 250 and min(y) > 3 and 20 < b[1] and b[2] < l.length * 10 - 20:
            d['b'].remove(b)
            print('   no bridge of its own: track', b[0], 'at', np.round(l.interpolate((b[1] + b[2]) / 20).coords[0]).tolist())
    ways = []
    for heavy in (False, True):
        W, least = (60, 1.5) if heavy else (40, 0.99)
        for line in follow(P, kind, heavy):
            X = []
            for i, fore in line:
                l = shapely.LineString(P[i])
                a = np.linspace(0, l.length, max(2, math.ceil(l.length) + 1))
                a = a if fore else a[::-1]
                p = shapely.get_coordinates(shapely.line_interpolate_point(l, a))
                own = [b for b in d['b'] if b[0] == i]
                q, j = c.dt.query(shapely.points(p), 'intersects')
                for m in range(len(a)):
                    t = [float(V[k].top(*p[m])) for k in j[q == m]]
                    g = B.height(*p[m])
                    y = max([float(np.interp(a[m] * 10, np.linspace(b[1], b[2], len(b) - 5), b[5:])) / 100 for b in own if b[1] / 10 <= a[m] <= b[2] / 10], default=None)
                    X.append((i, a[m], *p[m], g, max(t, default=np.nan), y if y is not None else max([g, *t]) if up[i] else g, y is not None))
            if len(X) < 8:
                continue
            X = np.array(X, float)
            h, top, ids = X[:, 6].copy(), X[:, 5], X[:, 0].astype(int)
            full = closed(h, W)
            # on the street's bridge that lies where the track would
            lies = ~np.isnan(top) & (np.abs(np.nan_to_num(top, nan=-99) - full) < 0.9) & (full - h > 0.35)
            for i in dict.fromkeys(ids[lies]):
                m = ids == i
                if up[i] or kind[i] in HEAVY:
                    continue
                t = top[m] - full[m]
                if np.nanmax(t) < 0.9:                     # (nowhere under a bridge: the whole length says so)
                    up[i] = True
                    laid += 1
                    h[m] = np.fmax(h[m], top[m])
                else:
                    print('   a tram that lies on a bridge and goes under another:', i, P[i][len(P[i]) // 2].round().tolist())
            full = closed(h, W)
            deep = full - h
            left = deep.copy()
            while left.max() > least:
                m = int(left.argmax())
                a = b = m
                while a > 0 and deep[a] > 0.12:
                    a -= 1
                while b < len(h) - 1 and deep[b] > 0.12:
                    b += 1
                left[a:b + 1] = 0
                x, z = X[m, 2:4]
                y = np.interp(np.arange(a, b + 1), [a, b], [h[a], h[b]])
                over = top[a:b + 1] - y
                here = shapely.LineString(X[a:b + 1, 2:4])
                by = X[a:b + 1, 4].min() < -0.5 or any(c.under[k][0].crosses(here) for k in c.ut.query(here, 'intersects'))
                if not heavy:                              # (by a bridge's end the ground beside its bank; and a tram in its street goes as the street goes)
                    by = by or len(c.dt.query(shapely.Point(x, z), 'dwithin', distance=12)) > 0
                    if sum(c.under[k][0].intersection(here.buffer(c.under[k][1] / 2)).length for k in c.ut.query(here.buffer(12), 'intersects') if (g := c.under[k][0].intersection(here.buffer(c.under[k][1] / 2))).length > 0.6 * here.length) > 0:
                        by = False
                why = 'nothing under it' if not by or b - a < 7 else 'its end' if deep[a] > 0.12 or deep[b] > 0.12 else 'too long' if b - a > (110 if heavy else 60) else 'steep' if abs(h[b] - h[a]) / (b - a) > (0.05 if heavy else 0.09) else 'a bridge in its way' if np.nansum((over > 0.5) & (over < 4.6)) > 0 else ''
                if why:
                    if by:
                        print('   left:', why, 'track', ids[m], 'kind', kind[ids[m]], [round(x), round(z)], round(deep[m], 1), 'm deep,', b - a, 'm long')
                    continue
                cut = []
                for i in dict.fromkeys(ids[a:b + 1]):
                    q = np.flatnonzero(ids[a:b + 1] == i)
                    s = X[a:b + 1, 1][q]
                    if abs(s[-1] - s[0]) < 0.8:
                        continue
                    v = y[q] if s[0] < s[-1] else y[q][::-1]
                    lo, hi = min(s[0], s[-1]), max(s[0], s[-1])
                    cut.append((i, lo, hi, v))
                for i, lo, hi, v in cut:
                    d['b'] = [e for e in d['b'] if not (e[0] == i and e[1] / 10 > lo - 1.5 and e[2] / 10 < hi + 1.5)]
                    n = max(1, math.ceil((hi - lo) / 10))
                    l = shapely.LineString(P[i])
                    rail = 0
                    for bit, w in ((1, 1), (2, -1)):       # (no railing where another track or the street's own bridge lies beside it)
                        k = 0
                        for s in np.linspace(lo, hi, 9)[1:-1]:
                            e, f = l.interpolate(max(s - 0.5, 0)), l.interpolate(min(s + 0.5, l.length))
                            o = np.array([e.y - f.y, f.x - e.x]) * w / max(e.distance(f), 1e-6)
                            g = shapely.LineString([(e.x + o[0] * 1.4, e.y + o[1] * 1.4), (e.x + o[0] * 5, e.y + o[1] * 5)])
                            k += any(j != i and shapely.LineString(P[j]).intersects(g) for j in range(len(P)) if abs(P[j][0][0] - e.x) < 9000 and P[j][:, 0].min() < e.x + 6 and P[j][:, 0].max() > e.x - 6 and P[j][:, 1].min() < e.y + 6 and P[j][:, 1].max() > e.y - 6) or len(c.dt.query(g, 'intersects')) > 0
                        rail |= bit if k < 3 else 0
                    d['b'].append([i, round(lo * 10), round(hi * 10), rail, [], *[round(float(q) * 100) for q in np.interp(np.linspace(0, 1, n + 1), np.linspace(0, 1, len(v)), v)]])
                    ways.append((l, lo, hi, v[0], v[-1]))
                    new += 1
                print('   a bridge of its own: track', ids[m], 'kind', kind[ids[m]], [round(x), round(z)], round(deep[m], 1), 'm deep,', b - a, 'm long, a grade of', round(100 * abs(h[b] - h[a]) / (b - a), 1), '%')
    print(laid, 'lengths of tram line lie on the street\'s bridge they lay down under;', new, 'bridges of their own')
    return ways


def wires(d, ways):
    """The wires over a new bridge, which hung as low as its track lay, go up with it."""
    if not ways:
        return
    tree = shapely.STRtree([shapely.ops.substring(l, a, b) for l, a, b, _, _ in ways])

    def y(x, z):
        q = shapely.Point(x / 10, z / 10)
        for j in tree.query(q, 'dwithin', distance=0.5):
            l, a, b, ya, yb = ways[j]
            return ya + (yb - ya) * (np.clip(l.project(q), a, b) - a) / (b - a)
        return None
    raised = 0
    for key, over in (('c', 0.0), ('s', WIRE)):
        for w in d[key]:
            for e in (0, 1):
                v = y(w[0] + e * w[3], w[1] + e * w[4])
                if v is None or w[2] + e * w[5] >= (v + over) * 100 - 20:
                    continue
                v = round((v + over) * 100)
                w[2], w[5] = (v, w[5] + w[2] - v) if e == 0 else (w[2], v - w[2])
                raised += 1
    for m in d['m']:
        w = m[2] / 1000
        v = [q for o in m[6] if (q := y(m[0] - math.sin(w) * o, m[1] + math.cos(w) * o)) is not None]
        if v and max(v) * 100 > m[3]:
            m[3] = round(float(max(v)) * 100)
    print(raised, 'ends of wire raised')


def hung(c, d, P, up):
    """A wire with no track at its height is hung over the one it follows: those of the lengths that had a bridge over them for their own hung over that bridge."""
    L = [shapely.LineString(p) for p in P]
    tree, own, n = shapely.STRtree(L), {}, 0
    for b in d['b']:
        own.setdefault(b[0], []).append(b)

    def high(i, q):
        a = L[i].project(q) * 10
        y = [float(np.interp(a, np.linspace(b[1], b[2], len(b) - 5), b[5:])) / 100 for b in own.get(i, []) if b[1] - 5 <= a <= b[2] + 5]
        t = y or ([float(c.D[k].top(q.x, q.y)) for k in c.dt.query(q, 'intersects')] if up[i] else [])
        return max(t) if t else B.height(q.x, q.y), bool(t)
    for key, over in (('c', 0.0), ('s', WIRE)):
        for w in d[key]:
            was = np.array([w[2], w[2] + w[5]]) / 100
            q = [shapely.Point((w[0] + e * w[3]) / 10, (w[1] + e * w[4]) / 10) for e in (0, 1)]
            on = [set(tree.query(k, 'dwithin', distance=0.6).tolist()) for k in q]
            # (the track both its ends lie over, or else each its own; and no wire goes up a hill its track has a tunnel through)
            y = [[high(i, k) for k in q] for i in on[0] & on[1]] or [[min((high(i, k) for i in o), key=lambda v: abs(v[0] + over - z), default=(z - over, True)) for k, o, z in zip(q, on, was)]]
            y = min(y, key=lambda v: abs(v[0][0] + over - was[0]) + abs(v[1][0] + over - was[1]))
            if any(not u and v + over > z + 4 for (v, u), z in zip(y, was)):
                continue
            y = [v + over for v, _ in y]
            if max(abs(y[0] - w[2] / 100), abs(y[1] - (w[2] + w[5]) / 100)) > 4:
                w[2], w[5] = round(y[0] * 100), round(y[1] * 100) - round(y[0] * 100)
                n += 1
                if LOOK:
                    print('   a wire', key, w[:6])
    print(n, 'lengths of wire hung over the track they follow')


def one(d):
    """Two bridges of one track that lie over the same stretch (a new one across a dip the old one's end was led down into) are one, drawn tight over the higher."""
    of, gone = {}, 0
    for b in sorted(d['b'], key=lambda b: (b[0], b[1])):
        have = of.setdefault(b[0], [])
        if not have or b[1] > have[-1][2] - 5:
            have.append(b)
            continue
        a = have[-1]
        lo, hi = a[1], max(a[2], b[2])
        s = np.linspace(lo, hi, max(int(round((hi - lo) / 60)), 2) + 1)
        high = [np.interp(s, np.linspace(q[1], q[2], len(q) - 5), q[5:], left=-1e6, right=-1e6) for q in (a, b)]
        last = b if b[2] >= a[2] else a
        have[-1] = [a[0], lo, hi, (a[3] | b[3]) & 3 | a[3] & 4 | last[3] & 8, sorted({*a[4], *b[4]}), *(int(round(v)) for v in taut(s, np.maximum(*high)))]
        gone += 1
    if gone:
        d['b'][:] = [b for q in of.values() for b in q]
        print(gone, 'bridges over the same stretch as another made one with it')


def taut(s, h):
    """A line drawn tight over the heights h at s: no dip left in it."""
    k = [0]
    for i in range(1, len(s)):
        while len(k) > 1 and (h[k[-1]] - h[k[-2]]) * (s[i] - s[k[-2]]) <= (h[i] - h[k[-2]]) * (s[k[-1]] - s[k[-2]]):
            k.pop()
        k.append(i)
    return np.interp(s, s[k], h[k])


def main():
    c = B.City()
    d = json.load(open(FILE))
    P = [np.cumsum(np.asarray(t[1:], float).reshape(-1, 2), axis=0) / 10 for t in d['t']]
    kind = [t[0] & 15 for t in d['t']]
    up = [t[0] >= DECK for t in d['t']]
    was = list(up)
    own = {}
    for b in d['b']:
        own.setdefault(b[0], []).append(b)
    L = [shapely.LineString(p) for p in P]

    def top(p):
        """The bridges' tops at a point, or nothing."""
        return [float(c.D[k].top(*p)) for k in c.dt.query(shapely.Point(p), 'intersects')]

    # the ends that meet, and which goes on as which: the straightest
    E = [(i, e) for i in range(len(P)) for e in (0, 1)]
    at = np.array([P[i][-e] for i, e in E])
    tree = shapely.STRtree(shapely.points(at))
    out = []
    for i, e in E:
        q = L[i].interpolate(min(6, L[i].length) if e == 0 else max(L[i].length - 6, 0))
        v = np.array([q.x, q.y]) - P[i][-e]
        out.append(v / (np.hypot(*v) or 1))
    meets = {}
    for j in range(len(E)):
        near = [k for k in tree.query(shapely.Point(at[j]), 'dwithin', distance=0.6) if E[k][0] != E[j][0] and (kind[E[k][0]] in HEAVY) == (kind[E[j][0]] in HEAVY)]
        meets[j] = near
    on = {j: min(m, key=lambda k: out[j] @ out[k], default=None) for j, m in meets.items()}
    on = {j: k if k is not None and out[j] @ out[k] < -0.9 else None for j, k in on.items()}

    # (1) over or under: a length with a bridge high over its ground goes by what it is the straight continuation of. The long ones with no bridge at their middle know.
    def over(i):
        p = np.array(L[i].interpolate(0.5, normalized=True).coords[0])
        t = top(p)
        return max(t) - B.height(*p) if t else 0.0
    high = [over(i) for i in range(len(P))]
    sure = [abs(h) < 1.5 or (up[i] and L[i].length > 25 and kind[i] not in HEAVY) for i, h in enumerate(high)]
    for _ in range(12):
        for i in range(len(P)):
            if sure[i]:
                continue
            said = [up[E[k][0]] if high[E[k][0]] > 1.5 or up[E[k][0]] else False for k in (on[2 * i], on[2 * i + 1]) if k is not None and sure[E[k][0]]]
            deck = high[i] + B.height(*L[i].interpolate(0.5, normalized=True).coords[0])
            ground = [deck - B.height(*at[k]) > 1.5 for k in (2 * i, 2 * i + 1)]
            if said and all(s == said[0] for s in said) and (said[0] or all(ground)):
                up[i], sure[i] = said[0], True
    changed = [i for i in range(len(P)) if up[i] != was[i]]
    for i in changed:
        print('  ', 'onto the bridge' if up[i] else 'under the bridge', i, 'kind', kind[i], round(L[i].length), 'm at', P[i][len(P[i]) // 2].round().astype(int).tolist(), 'bridge', round(high[i], 1), 'm over the ground')
    if LOOK:
        for i in range(len(P)):
            if not sure[i]:
                print('  ', 'not told:', i, 'kind', kind[i], 'up' if up[i] else 'down', round(L[i].length), 'm at', P[i][len(P[i]) // 2].round().astype(int).tolist(), round(high[i], 1))
    print(len(changed), 'lengths of track over or under a bridge put right;', sum(not s for s in sure), 'left as they were')

    # (2) the last metres before a bridge, under its edge already: handed to the length that lies on it
    moved = 0
    for j, (i, e) in enumerate(E):
        k = on[j]
        if up[i] or k is None or not up[E[k][0]] or i in own or E[k][0] in own or kind[i] in HEAVY:
            continue
        n, s = E[k][0], 0.0
        while s < min(8, L[i].length - 1):
            p = np.array(L[i].interpolate(s if e == 0 else L[i].length - s).coords[0])
            t = top(p)
            if not t or max(t) - B.height(*p) < 0.05:
                break
            s += 0.5
        if s < 0.5:
            continue
        s = min(s + 0.5, L[i].length - 0.6)
        cut = shapely.ops.substring(L[i], 0, s) if e == 0 else shapely.ops.substring(L[i], L[i].length - s, L[i].length)
        rest = shapely.ops.substring(L[i], s, L[i].length) if e == 0 else shapely.ops.substring(L[i], 0, L[i].length - s)
        a = np.array(cut.coords) if e == 1 else np.array(cut.coords)[::-1]            # (from the ground to the bridge)
        far = P[n] if E[k][1] == 0 else P[n][::-1]
        whole = np.concatenate([a[:-1], far])
        P[n] = whole if E[k][1] == 0 else whole[::-1]
        P[i] = np.array(rest.coords)
        L[i], L[n] = shapely.LineString(P[i]), shapely.LineString(P[n])
        moved += 1
    print(moved, 'lengths of a tram line led on to the ground past their bridge')

    # (3) a bridge of the railway's own that ends where its track does: as high as what it goes on as
    node, nodes = {}, []
    for j, (i, e) in enumerate(E):
        if kind[i] not in HEAVY or j in node:
            continue
        todo, nodes = [j], nodes + [[]]
        while todo:
            q = todo.pop()
            if q in node:
                continue
            node[q] = len(nodes) - 1
            nodes[-1].append(q)
            todo += [k for k in meets[q] if k not in node]
    ends = {}                                              # (which bridge a track's end lies on)
    rail = [(n, b) for n, b in enumerate(d['b']) if kind[b[0]] in HEAVY]
    for n, b in rail:
        long = L[b[0]].length * 10
        for e, on_it in ((0, b[1] < 30), (1, b[2] > long - 30)):
            if on_it:
                ends[2 * b[0] + e] = n
    y, fixed = np.zeros(len(nodes)), np.zeros(len(nodes), bool)
    for n, m in enumerate(nodes):
        low = [q for q in m if q not in ends]
        x, z = at[m[0]]
        if abs(x - EAST[0]) < 1 and kind[E[m[0]][0]] == 3:
            y[n], fixed[n] = EAST[1], True
        elif low and len(m) > 1:
            y[n], fixed[n] = B.height(x, z), True
    pull = [[] for _ in nodes]                             # (each bridge draws its ends to its own height where the ground tells it, and a bridge from end to end ties two ends together)
    for n, b in rail:
        a, z = 2 * b[0] in ends and ends[2 * b[0]] == n, 2 * b[0] + 1 in ends and ends[2 * b[0] + 1] == n
        w = 1 / max((b[2] - b[1]) / 10, 1)
        if a and z:
            pull[node[2 * b[0]]].append((node[2 * b[0] + 1], w))
            pull[node[2 * b[0] + 1]].append((node[2 * b[0]], w))
        elif a or z:
            pull[node[2 * b[0] + (0 if a else 1)]].append((b[5 if a else -1] / 100, 1.0, 'own'))
    y0 = y.copy()
    for n, m in enumerate(nodes):
        if not fixed[n]:
            v = [d['b'][ends[q]][5 if E[q][1] == 0 else -1] / 100 for q in m if q in ends]
            y0[n] = y[n] = np.mean(v) if v else 0
    for _ in range(400):
        for n in range(len(nodes)):
            if not fixed[n] and pull[n]:
                y[n] = sum((y[q[0]] if len(q) == 2 else q[0]) * q[1] for q in pull[n]) / sum(q[1] for q in pull[n])
    bent = 0
    for n, b in rail:
        v = np.array(b[5:], float)
        e = [0.0, 0.0]
        for k in (0, 1):
            q = 2 * b[0] + k
            if ends.get(q) == n and (fixed[node[q]] or len(nodes[node[q]]) > 1):
                e[k] = y[node[q]] * 100 - v[-k]
        if max(abs(e[0]), abs(e[1])) < 8:
            continue
        f = np.linspace(0, 1, len(v))
        b[5:] = [int(round(q)) for q in v + e[0] * (1 - f) + e[1] * f]
        bent += 1
        print('  ', 'bridge of track', b[0], 'kind', kind[b[0]], round((b[2] - b[1]) / 10), 'm at', L[b[0]].interpolate((b[1] + b[2]) / 20).coords[0][0].__round__(), L[b[0]].interpolate((b[1] + b[2]) / 20).coords[0][1].__round__(), 'its ends by', round(e[0] / 100, 1), round(e[1] / 100, 1), 'm: a grade of', round(100 * abs(b[-1] - b[5]) / 100 / ((b[2] - b[1]) / 10), 1), '%')
    print(bent, 'railway bridges led to the track they go on as')
    ways = span(c, d, P, kind, up)
    one(d)
    wires(d, ways)
    hung(c, d, P, up)

    if LOOK:
        return 0
    for i, p in enumerate(P):
        q = np.round(p * 10).astype(int)
        d['t'][i] = [kind[i] + (DECK if up[i] else 0), *map(int, np.diff(q, axis=0, prepend=np.zeros((1, 2), int)).ravel())]
    text = json.dumps(d, separators=(',', ':'), default=lambda v: v.item()) + '\n'
    open(FILE, 'w').write(text)
    return len(ways)


if __name__ == '__main__':
    import shapely.ops                                     # noqa: F401
    for _ in range(6):                                     # (what one round moves the next may still have to meet)
        if not main():
            break
