#!/usr/bin/env python3
"""The houses' real roofs, in place of the bake's flat blocks: walls up to their eaves, gables, hips, valleys between the wings.

    python3 tools/hel/roofs.py [sx_sz ...]      (some minutes; after bake.py, houses0.py, scan.py; four squares side by side)

It rewrites only the houses of public/data/hel/sec/*.kvs (the ground, the surfaces and the trees stay as they are, byte for
byte) and can be run again as often as wanted. What a roof is like:
  - the 2008 laser scan's returns over the house (scan.npz): its ground is cut into the rectangles it is made of, each with the
    roof that fits best (tools/fin/houses.py `rects` and `fit`: flat, a gable along or across, a hip, one slope); a house that is
    no rectangles (the old blocks round their yards, wedges at a corner) has slopes in from its own edges up to a flat top, its
    walls against a neighbour standing as gables
  - a house the scan does not know (built since, or under trees): by its use, year and storeys
Every roof is a set of flat pieces that lie side by side over the house's ground; the walls stand under their edges, so there is no
gap and nothing inside. The eaves, the chimneys and the windows are tools/tartu/houses.py's (CITY=helsinki).
"""
import gzip
import importlib.util
import math
import os
import pickle
import struct
import sys
import zlib
from multiprocessing import get_context

import mapbox_earcut as earcut
import numpy as np
import shapely
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import ground  # noqa: E402

_s = importlib.util.spec_from_file_location('finhouses', os.path.join(C.HERE, '..', 'fin', 'houses.py'))
FIN = importlib.util.module_from_spec(_s)
_s.loader.exec_module(FIN)

DETACHED = (110, 111, 210, 211)
OUTSIDE = (1910, 1911, 1919, 511)
FLATTISH = lambda u: 310 <= u < 710 or 740 <= u < 1300
WALL = {0: (205, 197, 182), 1: (208, 205, 198), 2: (168, 112, 88), 3: (196, 200, 202), 4: (176, 170, 160), 5: (206, 192, 150), 6: (120, 132, 144), 7: (205, 197, 182)}
H = TREE = SCAN = None


# ---------------------------------------------------------------- flat pieces: [(shape, (a, b, c))], y = a x + b z + c
def plane(p, n2, slope, y):
    """The plane that rises `slope` a metre along n2 from the height y at p."""
    a, b = n2[0] * slope, n2[1] * slope
    return a, b, y - a * p[0] - b * p[1]


def over(pl, x, z):
    return pl[0] * x + pl[1] * z + pl[2]


def half(p, q, big=400.0):
    """What lies to the left of p -> q (z down: on the side of (q-p) turned)."""
    d = np.subtract(q, p)
    d = d / (np.hypot(*d) or 1)
    n = np.array([-d[1], d[0]])
    a, b = p - d * big, p + d * big
    return shapely.Polygon([a, b, b + n * big, a + n * big])


def above(f, g):
    """Where the plane f lies over the plane g, or None for everywhere, False for nowhere."""
    a, b, c = f[0] - g[0], f[1] - g[1], f[2] - g[2]
    l = math.hypot(a, b)
    if l < 1e-4:
        return None if c > 0 else False
    n = np.array([a, b]) / l
    return half(-n * c / l, -n * c / l + np.array([n[1], -n[0]]), 3000.0)


def polys(g, least=0.05):
    return [q for q in shapely.get_parts(g) if q.geom_type == 'Polygon' and q.area > least] if not g.is_empty else []


def cap(c):
    """One rectangle's roof: dict(t, a, b (halves, along the ridge and across), mu, mv, turn, eav, s, ty) -> its pieces, and its outline."""
    ct, st = math.cos(c['t']), math.sin(c['t'])
    a, b, s, eav, ty = c['a'], c['b'], abs(c['s']), c['eav'], c['ty']

    def W(p, q):
        u, v = (c['mu'] - q, c['mv'] + p) if c['turn'] else (c['mu'] + p, c['mv'] + q)
        return np.array([u * ct - v * st, u * st + v * ct])
    box = shapely.Polygon([W(-a, -b), W(a, -b), W(a, b), W(-a, b)])
    if ty == 'flat' or s < 0.03:
        return [(box, (0.0, 0.0, eav))], box
    up = W(0, 1) - W(0, 0)
    al = W(1, 0) - W(0, 0)
    if ty == 'shed':                                       # (rises along +q by its sign)
        k = 1 if c['s'] > 0 else -1
        return [(box, plane(W(0, -b * k), up * k, s, eav))], box
    if ty == 'gable':
        return [(shapely.Polygon([W(-a, -b), W(a, -b), W(a, 0), W(-a, 0)]), plane(W(0, -b), up, s, eav)),
                (shapely.Polygon([W(-a, 0), W(a, 0), W(a, b), W(-a, b)]), plane(W(0, b), -up, s, eav))], box
    r = max(0.0, a - b)
    return [(shapely.Polygon([W(-a, -b), W(a, -b), W(r, 0), W(-r, 0)] if r > 0.05 else [W(-a, -b), W(a, -b), W(0, 0)]), plane(W(0, -b), up, s, eav)),
            (shapely.Polygon([W(a, b), W(-a, b), W(-r, 0), W(r, 0)] if r > 0.05 else [W(a, b), W(-a, b), W(0, 0)]), plane(W(0, b), -up, s, eav)),
            (shapely.Polygon([W(a, -b), W(a, b), W(r, 0)]), plane(W(a, 0), -al, s, eav)),
            (shapely.Polygon([W(-a, b), W(-a, -b), W(-r, 0)]), plane(W(-a, 0), al, s, eav))], box


def lay(ground_, caps, rest):
    """The pieces of all the rectangles' roofs over a house's ground, each spot one piece: the first rectangle's, but where a wing's
    roof runs on into it and lies higher."""
    done, left = [], ground_
    for i, c in enumerate(caps):
        fs, box = cap(c)
        if i and c['ty'] == 'gable':
            # the wing's ridge goes on into the roof it stands against, up to that one's middle
            for e in caps[:i]:
                if e['ty'] == 'flat' or abs(e['eav'] - c['eav']) > 1.2:
                    continue
                far = dict(c, a=c['a'] + 2 * max(e['a'], e['b']))
                eb = cap(e)[1]
                for f, pl in cap(far)[0]:
                    f = shapely.intersection(f, shapely.intersection(eb, ground_))
                    if f.area < 0.3:
                        continue
                    new = []
                    for g, pg, own in done:
                        if own != id(e):
                            new.append((g, pg, own))
                            continue
                        w = above(pl, pg)
                        m = shapely.intersection(f, g) if w is None else None if w is False else shapely.intersection(shapely.intersection(f, g), w)
                        # (only what hangs together with the wing itself: not the far side of the ridge)
                        m = [q for q in polys(m, 0.2) if q.distance(box) < 0.05] if m is not None else []
                        if m:
                            m = shapely.union_all(m)
                            new += [(q, pg, own) for q in polys(shapely.difference(g, m))] + [(q, pl, id(c)) for q in polys(m)]
                        else:
                            new.append((g, pg, own))
                    done = new
        for f, pl in fs:
            done += [(q, pl, id(c)) for q in polys(shapely.intersection(f, left))]
        left = shapely.difference(left, box.buffer(0.01, join_style='mitre'))
    done += [(q, (0.0, 0.0, rest), 0) for q in polys(left, 0.3)]
    return [(q, pl) for q, pl, _ in done]


# ---------------------------------------------------------------- slopes in from a house's own edges
def calm(ring, least):
    """A ring without its short steps (bays, the zigzag of a stair): corners closer to the straight than `least` left out."""
    q = shapely.simplify(shapely.Polygon(ring), least, preserve_topology=True)
    return np.asarray(q.exterior.coords)[:-1] if q.geom_type == 'Polygon' and q.area > 1 else ring


def inset(ring, w, d):
    """Every edge of a ring moved in by w[i] * d (the ring runs with the house on its left side by `half`), or None where an edge would vanish."""
    n = len(ring)
    nx = np.roll(ring, -1, 0)
    e = nx - ring
    l = np.hypot(e[:, 0], e[:, 1])
    e = e / l[:, None]
    m = np.stack([-e[:, 1], e[:, 0]], 1)
    p = ring + m * (w * d)[:, None]
    out = np.zeros_like(ring)
    for i in range(n):
        j = i - 1
        cr = e[j, 0] * e[i, 1] - e[j, 1] * e[i, 0]
        if abs(cr) < 0.06:                                 # (nearly one line: both moved alike, or a step between them)
            out[i] = ring[i] + (m[i] * w[i] + m[j] * w[j]) / 2 * d
            continue
        t = ((p[i, 0] - p[j, 0]) * e[i, 1] - (p[i, 1] - p[j, 1]) * e[i, 0]) / cr
        out[i] = p[j] + e[j] * t
    if ((np.roll(out, -1, 0) - out) * e).sum(1).min() < 0.02:
        return None
    return out


def rings_in(p, step):
    """The rings of a shape, each running with the house on the side `inset` moves to."""
    r = []
    for k, q in enumerate([p.exterior, *p.interiors]):
        c = calm(np.asarray(q.coords)[:-1], step)
        ccw = shapely.LinearRing(c).is_ccw
        r.append(c if ccw == (k == 0) else c[::-1])
    return r


def sloped(p, near, deep, s, eav):
    """The pieces of a roof with slopes from the edges up to a flat top `deep` in, or the deepest that goes; how deep it is."""
    rs = rings_in(p, 1.1)
    ws = []
    for r in rs:
        m = (r + np.roll(r, -1, 0)) / 2
        e = np.roll(r, -1, 0) - r
        l = np.hypot(e[:, 0], e[:, 1])
        out = m + np.stack([e[:, 1], -e[:, 0]], 1) / l[:, None] * 0.7
        touch = near is not None and shapely.intersects_xy(near, out[:, 0], out[:, 1])
        ws.append(np.where(touch, 0.0, 1.0) if near is not None else np.ones(len(r)))
    while deep > 1.2:
        got = [inset(r, w, deep) for r, w in zip(rs, ws)]
        if all(g is not None for g in got):
            top = shapely.Polygon(got[0], got[1:])
            if top.is_valid and top.area > 0.5:
                break
        deep *= 0.86
    else:
        return None
    fs = [(top, (0.0, 0.0, eav + s * deep))]
    for r, w, g in zip(rs, ws, got):
        n = len(r)
        for i in range(n):
            if w[i]:
                q = shapely.Polygon([r[i], r[(i + 1) % n], g[(i + 1) % n], g[i]])
                e = r[(i + 1) % n] - r[i]
                e = e / np.hypot(*e)
                if not q.is_valid:
                    return None
                fs.append((q, plane(r[i], (-e[1], e[0]), s, eav)))
    out, left = [], p
    for f, pl in fs:
        out += [(q, pl) for q in polys(shapely.intersection(f, p))]
        left = shapely.difference(left, f.buffer(0.01, join_style='mitre'))
    return out + [(q, (0.0, 0.0, eav)) for q in polys(left, 0.05)], deep


# ---------------------------------------------------------------- one house
def kind_of(h):
    """How its roof is where nobody measured: (type, slope)."""
    u, y, n, a = h['use'], h['year'] or 1975, h['n'] or 0, h['g'].area
    r = (zlib.crc32(h['key'].encode()) & 0xffff) / 65536
    if u in OUTSIDE:
        return ('flat', 0) if a > 120 or r < 0.3 else ('gable', 0.4) if r < 0.75 else ('shed', 0.14)
    if u in DETACHED or a < 260 and u in (112, 210, 211):
        if y < 1960:
            return 'gable', 0.75 if n and n < 2 else 0.55
        if y < 1980:
            return ('gable', 0.32) if r < 0.6 else ('flat', 0)
        if y < 2003:
            return 'gable', 0.45 + 0.2 * r
        return ('gable', 0.4) if r < 0.45 else ('shed', 0.16) if r < 0.7 else ('flat', 0)
    if u == 112:
        return ('flat', 0) if 1963 < y < 1980 and r < 0.5 else ('gable', 0.38)
    if u == 730:
        return 'gable', 0.9 if y < 1940 else 0.2
    if FLATTISH(u) and y > 1935 or y > 1958 and r < 0.8 or a > 1500 and y > 1930:
        return 'flat', 0
    return ('slope', 0.5) if a > 260 else ('gable', 0.5)


def shape_of(i):
    """A house's roof: its pieces, and what it is: dict(ty, eav, top, err, seen)."""
    h = H[i]
    p, low = h['g'], h['y'] + 1.9
    a0 = p.area
    pt = np.stack([SCAN['x'][SCAN['at'][i]:SCAN['at'][i + 1]], SCAN['z'][SCAN['at'][i]:SCAN['at'][i + 1]], SCAN['y'][SCAN['at'][i]:SCAN['at'][i + 1]]], 1).astype('f8')
    small = h['use'] in DETACHED or h['use'] in OUTSIDE or a0 < 60
    want = h['h']
    n = h['n'] or 0
    seen = len(pt) >= max(6, 0.15 * a0) and h['year'] < 2008
    if seen:
        up = pt[pt[:, 2] > low]
        # (a roof lies over most of the house: bare ground there then, or the crowns over a shed, are no roof)
        seen = len(up) >= max(6, 0.6 * len(pt))
        if seen:
            mid = float(np.median(up[:, 2])) - h['y']
            most = 5.2 if h['use'] in OUTSIDE and a0 < 120 else (n or 2) * 3.6 + 3.4 if h['use'] in DETACHED else (n or 60) * 4.6 + 7
            # (a big house whose returns nearly all lie up there is that high, whatever its storeys say: churches, halls, power stations)
            seen = 2.0 < mid < (90 if a0 > 230 and len(up) > 0.85 * len(pt) else most)
            pt = up
    near = [H[j]['g'] for j in TREE.query(p.buffer(1.0)) if j != i]
    near = shapely.union_all(near) if near else None
    ring = np.asarray(p.exterior.coords)[:-1]
    t, rs, iou = FIN.rects(ring, shapely.Polygon(ring).area)
    if len(p.interiors) and iou:
        iou *= a0 / shapely.Polygon(ring).area
    ct, st = math.cos(t), math.sin(t)
    ty0, s0 = kind_of(h)
    info = dict(seen=bool(seen))
    caps = []
    err = 9.0
    if rs and iou > 0.72:
        if seen:
            pu, pv = pt[:, 0] * ct + pt[:, 1] * st, -pt[:, 0] * st + pt[:, 1] * ct
            used = np.zeros(len(pt), bool)
        es = []
        for k, (u0, u1, v0, v1) in enumerate(rs):
            sw = (v1 - v0) > (u1 - u0)
            a, b = max(u1 - u0, v1 - v0) / 2, min(u1 - u0, v1 - v0) / 2
            c = dict(t=t, a=a, b=b, mu=(u0 + u1) / 2, mv=(v0 + v1) / 2, turn=sw)
            got = None
            if seen:
                m = (pu > u0 + 0.15) & (pu < u1 - 0.15) & (pv > v0 + 0.15) & (pv < v1 - 0.15)
                q = m & ~used if k else m
                used |= m
                if q.sum() >= 6:
                    du, dv = pu[q] - c['mu'], pv[q] - c['mv']
                    if sw:
                        du, dv = dv, -du
                    y = pt[q, 2]
                    ty, (e, ridge, s) = FIN.fit(du, dv, y, a, b)
                    if k and s > 1.4:
                        ty, e, ridge, s = 'flat', 1.0, float(np.median(y)), 0.0
                    got = ty, ridge, s, e
                    es.append((e, q.sum()))
            if got:
                ty, ridge, s, e = got
                if ty == 'cross':
                    c.update(a=b, b=a, turn=not sw)
                    if sw:
                        c.update(turn=False)
                    ty = 'gable'
                elif ty == 'shedu':
                    # (-f with f = u: falls along +u; the piece rises along its own +q)
                    c.update(a=b, b=a, turn=not sw)
                    s = s if not sw else -s
                    ty = 'shed'
                elif ty == 'shedv':
                    s, ty = -s, 'shed'
                c.update(ty=ty, s=s, eav=ridge - abs(s) * (c['b'] if ty != 'flat' else 0))
            elif caps:
                m0 = caps[0]
                c.update(ty='flat' if m0['ty'] == 'flat' else 'gable', s=0.0 if m0['ty'] == 'flat' else max(0.25, min(1.0, abs(m0['s']))), eav=m0['eav'])
            else:
                ty, s = ('gable', s0) if ty0 == 'slope' else (ty0, s0)
                s = min(s, 6.5 / b)
                if ty == 'shed' and zlib.crc32(h['key'].encode()) & 1:
                    s = -s
                c.update(ty=ty, s=s, eav=h['y'] + max(want - (abs(s) * b * 0.5 if a0 > 40 else 0), 2.3))
            # no eaves under a door's height
            lo = h['y'] + (2.0 if h['use'] in OUTSIDE else 2.4)
            if c['eav'] < lo:
                rise = abs(c['s']) * c['b'] * (2 if c['ty'] == 'shed' else 1)
                over_ = c['eav'] + rise - lo
                c['s'] = math.copysign(max(0.0, over_) / (c['b'] * (2 if c['ty'] == 'shed' else 1)), c['s'])
                c['eav'] = lo
            caps.append(c)
        for c in caps[1:]:                                 # (wings level with the main house where the scan is within reach of it)
            if abs(c['eav'] - caps[0]['eav']) < 0.6:
                c['eav'] = caps[0]['eav']
        if es:
            err = sum(e * w for e, w in es) / sum(w for _, w in es)
    # slopes in from the edges, where the rectangles say little
    ring_roof = None
    if a0 > 140 and (seen and (err > 0.45 or not caps) or not seen and ty0 == 'slope' and (not caps or len(caps) > 1)):
        deep = 7.5
        if seen:
            free = shapely.boundary(p)
            if near is not None:
                free = shapely.difference(free, near.buffer(0.7))
            if not free.is_empty:
                d = shapely.distance(shapely.points(pt[:, 0], pt[:, 1]), free)
                got = sloped(p, near, deep, 0.4, 0.0)
                best = None
                for D in ((got[1], got[1] * 0.6, got[1] * 0.35) if got else ()):
                    x, e = FIN.irls(np.stack([np.ones(len(d)), np.minimum(d, D)], 1), pt[:, 2])
                    if x is not None and 0.08 < x[1] < 2.6 and (best is None or e < best[0]):
                        best = e, D, float(x[0]), float(x[1])
                lvl, flat = FIN.irls(np.ones((len(d), 1)), pt[:, 2])
                if best and best[0] < err - 0.05 and best[0] < flat - 0.05:
                    r = sloped(p, near, best[1], best[3], max(best[2], h['y'] + 2.6))
                    if r:
                        ring_roof, err = r[0], best[0]
                        info.update(ty='slope', eav=max(best[2], h['y'] + 2.6), s=best[3])
        else:
            r = sloped(p, near, deep, s0, h['y'] + want)
            if r:
                ring_roof = r[0]
                info.update(ty='slope', eav=h['y'] + want, s=s0)
    if ring_roof:
        fs = ring_roof
    elif caps:
        fs = lay(p, caps, max(h['y'] + 2.2, min(c['eav'] for c in caps)))
        info.update(ty=caps[0]['ty'], eav=caps[0]['eav'], s=abs(caps[0]['s']))
    else:
        y = max(h['y'] + 2.3, float(np.percentile(pt[:, 2], 55))) if seen else h['y'] + want
        fs = [(p, (0.0, 0.0, y))]
        info.update(ty='flat', eav=y, s=0.0)
    info.update(err=round(err, 2), n=len(rs), iou=round(iou, 2))
    return fs, info


def solid(p, fs, foot):
    """The pieces as triangles, and the walls under them: [(three corners x, y, z)], how many of them are roof."""
    T = []
    edges = []
    for k, (q, pl) in enumerate(fs):
        rings = [np.asarray(r.coords)[:-1] for r in [q.exterior, *q.interiors]]
        v = np.concatenate(rings)
        y = pl[0] * v[:, 0] + pl[1] * v[:, 1] + pl[2]
        for a, b, c in earcut.triangulate_float64(v, np.cumsum([len(r) for r in rings]).astype('uint32')).reshape(-1, 3):
            cr = (v[b, 0] - v[a, 0]) * (v[c, 1] - v[a, 1]) - (v[b, 1] - v[a, 1]) * (v[c, 0] - v[a, 0])
            if abs(cr) < 1e-4:
                continue
            if cr > 0:
                b, c = c, b
            T.append(((v[a, 0], y[a], v[a, 1]), (v[b, 0], y[b], v[b, 1]), (v[c, 0], y[c], v[c, 1])))
        for r in rings:
            for i in range(len(r)):
                a, b = r[i], r[(i + 1) % len(r)]
                if math.hypot(*(b - a)) > 0.03:
                    edges.append((k, a, b))
    nroof = len(T)
    out = shapely.boundary(p)
    mids = np.array([(a + b) / 2 for _, a, b in edges])
    on = shapely.distance(shapely.points(mids), out) < 0.03

    def wall(a, b, ya0, yb0, ya1, yb1, side):
        """An upright piece over a -> b, seen from `side` (a point outside it)."""
        n = np.array([-(b - a)[1], (b - a)[0]])
        if (side - a) @ n < 0:
            a, b, ya0, yb0, ya1, yb1 = b, a, yb0, ya0, yb1, ya1
        # (left foot, right foot, right top, left top as seen from outside)
        A, B, C_, D = (a[0], ya0, a[1]), (b[0], yb0, b[1]), (b[0], yb1, b[1]), (a[0], ya1, a[1])
        if yb1 - yb0 > 0.01:
            T.append((A, B, C_))
        if ya1 - ya0 > 0.01:
            T.append((A, C_, D))
    for (k, a, b), m, o in zip(edges, mids, on):
        pl = fs[k][1]
        ya, yb = over(pl, *a), over(pl, *b)
        d = (b - a) / np.hypot(*(b - a))
        n = np.array([-d[1], d[0]])
        q = fs[k][0]
        s1 = m + n * 0.02
        inside = bool(shapely.intersects_xy(q, *s1))
        out_ = m - n * 0.05 if inside else m + n * 0.05
        if o:
            wall(a, b, foot, foot, ya, yb, out_)
            continue
        # what lies beyond it: a lower piece, and this one stands over it as a wall
        c = [j for j, (g, _) in enumerate(fs) if j != k and shapely.distance(g, shapely.Point(out_)) < 0.02]
        if not c:
            continue
        g = fs[c[0]][1]
        za, zb = over(g, *a), over(g, *b)
        if ya - za > 0.04 or yb - zb > 0.04:
            wall(a, b, min(za, ya), min(zb, yb), ya, yb, out_)
    return T, nroof


# ---------------------------------------------------------------- the squares
def roof_colour(im, x0, z0, p):
    """The photo's colour over the middle of a roof (512 px a square)."""
    q = p.buffer(-1.2)
    q = q if q.area > 4 else p
    x, z, X, Z = q.bounds
    k = im.shape[0] / C.S
    i = np.arange(int((x - x0) * k), int((X - x0) * k) + 1)
    j = np.arange(int((z - z0) * k), int((Z - z0) * k) + 1)
    gx, gz = np.meshgrid((i + 0.5) / k + x0, (j + 0.5) / k + z0)
    m = shapely.contains_xy(q, gx, gz)
    if m.sum() < 3:
        m[:] = True
    v = im[j.clip(0, im.shape[0] - 1)][:, i.clip(0, im.shape[1] - 1)][m]
    return np.median(v, 0)


def square(k):
    f = f'{C.OUT}/sec/{k[0]}_{k[1]}.kvs'
    d = gzip.open(f).read()
    hn, S, nd, nv, nt = struct.unpack('<4s7I', d[:32])[1:6]
    o = 32 + hn * hn * 2 + S * S + nd * nd
    x0, z0 = C.G0 + k[0] * C.S, C.G0 + k[1] * C.S
    im = np.asarray(Image.open(f'{C.SRC}/orto/rgb_{k[0]}_{k[1]}.jpg').convert('RGB').resize((640, 640), Image.BILINEAR), 'float32')
    P, N, K, R, B, told = [], [], [], [], [], []
    base0 = None
    for i in MINE.get(k, ()):
        h = H[i]
        try:
            fs, info = shape_of(i)
        except (shapely.errors.GEOSException, np.linalg.LinAlgError) as e:
            fs, info = [(h['g'], (0.0, 0.0, h['y'] + h['h']))], dict(ty='flat', eav=h['y'] + h['h'], s=0, err=9, seen=False, bad=str(e)[:60])
        base = round(h['low'], 2)
        if base == base0:                                  # (houses side by side are told apart by it: tools/tartu/walls.py)
            base = round(base - 0.01, 2)
        base0 = base
        T, nr = solid(h['g'], fs, base - 2.0)
        T = np.array(T, 'float64')
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        l = np.linalg.norm(n, axis=1)
        roof = np.arange(len(T)) < nr
        ok = l > 1e-3
        tall = T[:, :, 1].max() - base
        T, n, roof = T[ok], n[ok] / l[ok, None], roof[ok]
        v = (zlib.crc32(h['key'].encode()) % 1000) / 1000
        wall = np.clip(np.array(WALL.get(h['mat'], WALL[0])) * (0.92 + 0.14 * v), 0, 255)
        P.append(T); N.append(n); B.append(np.full(len(T), base))
        K.append(np.where(roof, 1, 2 if tall > 3.3 and h['g'].area > 45 else 0))
        R.append(np.where(roof[:, None], roof_colour(im, x0, z0, h['g']), wall))
        told.append((i, dict(info, top=float(T[:, :, 1].max()), base=base)))
    if P:
        P, N, K, R, B = (np.concatenate(v) for v in (P, N, K, R, B))
        m = len(P) * 3
        p = P.reshape(-1, 3)
        pq = np.clip(np.round(np.stack([(p[:, 0] - x0) / 0.05, p[:, 1] / 0.01, (p[:, 2] - z0) / 0.05], 1)), -32767, 32767).astype('<i2')
        r3 = lambda a: np.repeat(a, 3, 0)
        bb = pq.tobytes() + np.clip(np.round(r3(N) * 127), -127, 127).astype('i1').tobytes() + np.clip(r3(R), 0, 255).astype('u1').tobytes() + r3(K).astype('u1').tobytes() + np.round(r3(B) / 0.01).astype('<i2').tobytes()
    else:
        m, bb = 0, b''
    z = d[:16] + struct.pack('<I', m) + d[20:o] + bb + d[o + nv * 15:]
    with open(f, 'wb') as q:
        q.write(gzip.compress(z, 6, mtime=0))
    return k, m // 3, told


MINE = {}


def main():
    global H, TREE, SCAN
    H = pickle.load(open(f'{ground.WORK}/houses.pkl', 'rb'))
    for h in H:
        h['g'] = shapely.simplify(h['g'], 0.15)
    TREE = shapely.STRtree([h['g'] for h in H])
    q = np.load(f'{ground.WORK}/scan.npz')
    SCAN = {k: q[k] for k in q.files}
    for i, h in enumerate(H):
        MINE.setdefault((int((h['at'][0] - C.G0) // C.S), int((h['at'][1] - C.G0) // C.S)), []).append(i)
    only = {tuple(int(v) for v in a.split('_')) for a in sys.argv[1:]}
    todo = sorted((k for k in C.squares() if not only or k in only), key=lambda k: -len(MINE.get(k, ())))
    f = f'{ground.WORK}/roofs.pkl'
    told = pickle.load(open(f, 'rb')) if only and os.path.exists(f) else {}
    tris = 0
    with get_context('fork').Pool(min(4, len(todo))) as pool:
        for n, (k, t, q) in enumerate(pool.imap_unordered(square, todo), 1):
            tris += t
            told.update(q)
            if n % 100 == 0 or n == len(todo):
                print(n, 'of', len(todo), tris, 'triangles', flush=True)
    pickle.dump(told, open(f, 'wb'))
    v = [told[i] for k in todo for i in MINE.get(k, ()) if i in told]
    by = {}
    for t in v:
        by[t['ty'], t['seen']] = by.get((t['ty'], t['seen']), 0) + 1
    print(len(v), 'houses', by, 'the scan\'s mean miss', np.round(np.percentile([t['err'] for t in v if t['seen'] and t['err'] < 9] or [0], [50, 90]), 2), 'bad', sum('bad' in t for t in v))


if __name__ == '__main__':
    main()
