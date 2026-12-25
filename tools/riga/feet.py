"""The ground at the feet of Riga's bridges (Martin, 24 Dec 2026: "also roads going smoothly onto bridge and back"). Called by lower.py, last of all.

Where a street comes off a bridge the ground met it in a step, tilted another way or began its slope at once: the map's ground has a height every two metres, and half
of those there are the bank's beside the road. Here the roadway and a metre to each side of it are laid as one even surface from the bridge's end to where the ground is
as it was, some 12 m out: the bridge's own height, tilt and slope at its end, bent as little as may be from there. joints.py lays the bridges' ends to it in turn.

    feet.level(decks, links, G, on)         {(row, column): height} for lower.lay()
    feet.through(decks, h)                  the same: the ground where it came up through a bridge's roadway
"""
import os

import numpy as np
import shapely
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree

import ground as U
import joints as J
from joints import on

FAR, BACK, STEP = 14.0, 7.0, 0.7                           # m: out over the ground, back over the bridge, between stations
SAME = 0.9                                                 # m: what the ground and the bridge's end may be apart
DEBUG = np.array([[float(v) for v in q.split(',')] for q in os.environ['FEET'].split()]) if 'FEET' in os.environ else None      # ("x,z x,z")
SIDE = 1.0                                                 # m past the roadway's edges


def surface(x, F, w0, soft=J.SOFT):
    """The evenest surface through the heights F (stations by five across) with the weights w0."""
    n, M = F.shape
    I, K, A, B = [], [], [], []
    r = 0

    def eq(c, v, b, w):
        nonlocal r
        I.extend([r] * len(c)), K.extend(c), A.extend([w * q for q in v]), B.append(w * b)
        r += 1
    ds = np.gradient(x)
    for i in range(n):
        for c in range(M):
            a = i * M + c
            if np.isfinite(F[i, c]) and w0[i, c] > 0:
                eq([a], [1], F[i, c], w0[i, c])
            else:
                eq([a], [1], np.nanmean(F[i]) if np.isfinite(F[i]).any() else np.nanmean(F), 1e-3)
            if 0 < i < n - 1:
                eq([a - M, a, a + M], [1, -2, 1], 0, soft ** 2 / ds[i] ** 1.5)
            if 0 < c < M - 1:
                eq([a - 1, a, a + 1], [1, -2, 1], 0, 3.0)
    Q = coo_matrix((A, (I, K)), (r, n * M)).tocsr()
    return spsolve((Q.T @ Q).tocsc(), Q.T @ np.array(B)).reshape(n, M)


def way(both, z):
    """Which of the heights at every point of a street (the bridges' tops, last the ground's) a car goes along: the way with the fewest jumps, near the street's own height."""
    n, m = both.shape
    y = np.where(np.isfinite(both), both, 1e4)
    here = 0.02 * np.minimum(np.abs(y - z[None]), 20) + np.where(np.isfinite(both), 0, 1e3)
    cost, back = here[:, 0].copy(), np.zeros((n, m), int)
    for i in range(1, m):
        c = cost[None] + np.minimum(np.abs(y[:, i][:, None] - y[:, i - 1][None]), 30) + 0.05 * (1 - np.eye(n))
        back[:, i] = c.argmin(1)
        cost = c.min(1) + here[:, i]
    own = np.zeros(m, int)
    own[-1] = int(cost.argmin())
    for i in range(m - 1, 0, -1):
        own[i - 1] = back[own[i], i]
    return own


def through(decks, h):
    """Where the ground stands up to a metre and a half out of a bridge's top it goes under it (Salu tilts, 13 cm across the whole road some metres in from its end)."""
    put, places = {}, set()
    for k, d in enumerate(decks):
        if d.get('tube') or len(d['pts']) < 2:
            continue
        D = dict(P=np.array([p[:2] for p in d['pts']], float), H=np.array([p[2:] for p in d['pts']], float), W=np.array(d.get('ws') or [d['hw']] * len(d['pts']), float))
        w = float(D['W'].max()) + 3
        lo, hi = D['P'].min(0) - w, D['P'].max(0) + w
        c, r = (v.ravel() for v in np.meshgrid(np.arange(int((lo[0] - U.X0) // 2), int((hi[0] - U.X0) // 2) + 2), np.arange(int((lo[1] - U.Z0) // 2), int((hi[1] - U.Z0) // 2) + 2)))
        ok = (r >= 0) & (c >= 0) & (r < h.shape[0]) & (c < h.shape[1])
        r, c = r[ok], c[ok]
        near = shapely.dwithin(shapely.LineString(D['P']), shapely.points(np.c_[U.X0 + 2.0 * c, U.Z0 + 2.0 * r]), w)
        r, c = r[near], c[near]
        if not len(r):
            continue
        for a in range(0, len(r), 4000):
            R, K = r[a:a + 4000], c[a:a + 4000]
            y, old = on(D, np.c_[U.X0 + 2.0 * K, U.Z0 + 2.0 * R]), np.asarray(h[R, K], float)
            with np.errstate(invalid='ignore'):
                for i in np.flatnonzero((old > y - 0.03) & (old < y + (1.5 if D['W'].max() > 2.9 else 0.6))):
                    at = int(R[i]), int(K[i])
                    put[at] = min(put.get(at, 99.0), float(y[i]) - 0.05)
                    if old[i] > y[i] + 0.05:
                        places.add(k)
    print('the ground came through the roadway of', len(places), 'bridges;', len(put), 'nodes put under')
    return put


def level(decks, links, G, on, wet):
    D = [dict(P=np.array([p[:2] for p in d['pts']], float), H=np.array([p[2:] for p in d['pts']], float), W=np.array(d.get('ws') or [d['hw']] * len(d['pts']), float)) for d in decks if not d.get('tube')]
    box = [shapely.LineString(d['P']).buffer(float(d['W'].max()) + 1.5, cap_style='square') for d in D]
    T = shapely.STRtree(box)
    ways = [(shapely.LineString(np.asarray(q['pts'])[:, :2]), float(q['w']) / 2) for q in links if q['lvl'] <= 0 and not q['foot'] and len(q['pts']) > 1]
    TL = shapely.STRtree([g for g, _ in ways])
    pts, told, places, never, last = [], [], 0, set(), []
    seen = []
    for k, q in enumerate(links):
        if q['foot'] or len(q['pts']) < 2:
            continue
        L = shapely.LineString(np.asarray(q['pts'])[:, :2])
        js = T.query(L.buffer(1), predicate='intersects')
        if not len(js):
            continue
        P, _ = on(k)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]
        a = np.arange(0, s[-1], 0.5)
        p = np.c_[np.interp(a, s, P[:, 0]), np.interp(a, s, P[:, 1])]
        z = np.interp(a, s, P[:, 2])
        js = T.query(shapely.LineString(P[:, :2]).buffer(float(q['w']) / 2 + 2), predicate='intersects')
        g = np.asarray(G.at(p), float)
        tops = np.stack([J.on(D[j], p) for j in js]) if len(js) else np.full((1, len(a)), np.nan)
        both = np.concatenate([tops, g[None]])
        own = way(both, z)
        yy = both[own, np.arange(len(own))]
        with np.errstate(invalid='ignore'):                # (a car stands on the highest there within a step's reach)
            yy = np.maximum(yy, np.where((tops > yy - 0.02) & (tops < yy + 0.4), tops, -np.inf).max(0))
            up = (np.abs(tops - yy) < 1e-9).any(0)
        for i in np.flatnonzero(up[1:] != up[:-1]):
            e, u = (i, 1) if up[i] else (i + 1, -1)       # (the last point on the bridge, and the way out)
            if any((e_ - p[e]) @ (e_ - p[e]) < 9 and u_ @ (p[min(max(e + u * 4, 0), len(a) - 1)] - p[e]) > 0 for e_, u_ in seen):
                continue
            n_out = (len(a) - 1 - e if u > 0 else e) * 0.5
            far_ = FAR
            on_ = yy[e::u][:int(2 * (FAR + 14))]             # (half metres out: the bank laid up to a bridge may break off right where this ends)
            on_ = on_[:next((i_ for i_ in range(8, len(on_)) if up[e + u * i_]), len(on_))]
            if len(on_) > 24:
                steep = np.flatnonzero(np.abs(on_[24:] - on_[20:-4]) > 0.2)
                far_ = FAR if not len(steep) else min(steep[-1] * 0.5 + 12 + 7, FAR + 14)
            out = min(far_, n_out)
            if out < 3.5:
                continue
            x = np.arange(-min(BACK, (e if u > 0 else len(a) - 1 - e) * 0.5), out + 0.01, STEP)
            m = np.c_[np.interp(a[e] + u * x, a, p[:, 0]), np.interp(a[e] + u * x, a, p[:, 1])]
            t, _ = J.frame(m)
            nn = np.c_[-t[:, 1], t[:, 0]]
            w = float(q['w']) / 2 + SIDE
            c = m[:, None] + nn[:, None] * (J.V * w)[None, :, None]
            f = c.reshape(-1, 2)
            y0 = yy[e]
            H = np.asarray(G.at(f), float)
            isdeck = np.zeros(len(f), bool)
            for j in js:
                y = J.on(D[j], f)
                with np.errstate(invalid='ignore'):
                    ok = np.isfinite(y) & (np.abs(y - y0) < 1.3)
                H[ok & (~isdeck | (y > H))] = y[ok & (~isdeck | (y > H))]
                isdeck |= ok
            H, isdeck = H.reshape(len(x), 5), isdeck.reshape(len(x), 5)
            # (the ground that is this street's: not what lies far under or over it; a slit between the bridge's end and the bank behind it is filled)
            mid, top_ = H[:, 2], isdeck[:, 2]
            level_ = np.abs(mid - y0) < 0.6 + 0.09 * np.abs(x)
            slit = np.flatnonzero(~level_ & (x > 0) & (x < 4.5) & ~top_)
            slit = slit if len(slit) and level_[slit[-1] + 1:].any() and not top_[slit[-1] + 1:].all() else slit[:0]
            H[slit] = np.nan
            if top_[(x > 1) & (x < 5)].mean() > 0.8:            # (another bridge goes on)
                continue
            m_ = np.flatnonzero(np.isfinite(mid))
            jump = m_[1:][(np.abs(np.diff(mid[m_])) > SAME) & (x[m_[1:]] > 0)]
            if len(jump):
                if x[jump[0]] < 3.5:
                    continue
                x, H, isdeck, c = x[:jump[0]], H[:jump[0]], isdeck[:jump[0]], c[:jump[0]]
                slit = slit[slit < jump[0]]
            places += 1
            seen.append((p[e], p[min(max(e + u * 4, 0), len(a) - 1)] - p[e]))
            W = np.where(isdeck, 30.0, (np.clip((x - 1) / (x[-1] - 1), 0, 1) ** 2 * 6)[:, None])
            if x[-1] > FAR + 1:
                W = np.where(isdeck, 30.0, np.where(x < x[-1] - 4, 0.02, 3.0)[:, None])
            W[-2:] = np.maximum(W[-2:], 30.0)
            far = np.abs(H - H[:, 2:3]) > 0.10 * w + 0.35      # (the bank beside the road)
            with np.errstate(invalid='ignore'):
                for c_, i_ in ((0, 1), (4, 3)):            # (nor its shoulder: an edge that hangs is the bank's)
                    far[:, c_] |= H[:, c_] < 2 * H[:, i_] - H[:, 2] - 0.12
            H = np.where(far & ~isdeck, np.nan, H)
            Y = surface(x, H, W)
            H0 = np.asarray(G.at(c.reshape(-1, 2)), float).reshape(len(x), 5)
            # (what is further off is beside a wall; but the roadway itself ends at no cliff, and the bank reaches to the bridge's last two metres)
            fill = (Y - H0 > 0) & (Y - H0 < 12) & (((x > 0) & ~isdeck[:, 2])[:, None] | ((x > -2.2) & (x <= 0) & (len(slit) > 0 or (H0[(x > 0) & (x < 4), 2] - y0 > -0.6).any()))[:, None])
            if fill.any():                                 # (nor is a street that lies lower there filled up: under the bridge, or along the bank's foot)
                q_ = shapely.points(c.reshape(-1, 2))
                out_ = shapely.points(c[x > 0, 2])
                for l in TL.query(shapely.MultiPoint(c.reshape(-1, 2)).buffer(6), predicate='intersects'):
                    line, hw = ways[l]
                    if (shapely.distance(line, out_) < 0.6).mean() > 0.4:
                        continue                           # (this street itself)
                    f_ = shapely.line_interpolate_point(line, shapely.line_locate_point(line, q_))
                    low = Y.ravel() - np.asarray(G.at(shapely.get_coordinates(f_)), float) > 1.8
                    fill &= ~(low & (shapely.distance(line, q_) < hw + 0.6)).reshape(fill.shape)
                    # (nor one of the ground's points beside it, whose slope would lie on it: a street that is low on both sides of there, not a slit)
                    o_ = c.reshape(-1, 2)
                    gx, gz = np.meshgrid(np.arange((o_[:, 0].min() - 4 - U.X0) // 2, (o_[:, 0].max() + 4 - U.X0) // 2 + 1), np.arange((o_[:, 1].min() - 4 - U.Z0) // 2, (o_[:, 1].max() + 4 - U.Z0) // 2 + 1))
                    nd = np.c_[U.X0 + 2.0 * gx.ravel(), U.Z0 + 2.0 * gz.ravel()]
                    by_ = shapely.distance(line, shapely.points(nd)) < hw + 1.2
                    if by_.any():
                        nd, gx, gz = nd[by_], gx.ravel()[by_], gz.ravel()[by_]
                        m__ = shapely.line_locate_point(line, shapely.points(nd))
                        st_ = np.max([np.asarray(G.at(shapely.get_coordinates(shapely.line_interpolate_point(line, np.clip(m__ + v_, 0, line.length)))), float) for v_ in (-5, 0, 5)], axis=0)
                        y_ = Y.ravel()[cKDTree(o_).query(nd)[1]]
                        # (but what lies in this street's own roadway, from the bridge's end on, is its own: else a slit stays open before the end)
                        own_ = shapely.contains_xy(shapely.LineString(c[x > -1.1, 2]).buffer(float(q['w']) / 2 + 0.2, cap_style='flat'), *nd.T)
                        never |= {(int(r_), int(c_)) for r_, c_, k_ in zip(gz, gx, (y_ - st_ > 1.8) & ~own_) if k_}
            near_ = np.abs(Y - H0) < 1.5
            if DEBUG is not None and np.hypot(*(p[e] - DEBUG).T).min() < 8:
                np.set_printoptions(precision=2, suppress=True, linewidth=200)
                print(q['name'], 'off at', p[e], 'going', u, 'slit', slit, 'y0', y0)
                for i_ in range(len(x)):
                    print('%.1f' % x[i_], c[i_, 2], 'H', H[i_], 'Y', Y[i_], 'G', H0[i_], 'deck', isdeck[i_].astype(int), 'fill', fill[i_].astype(int))
            use = (x >= -2.8)[:, None] & (near_ | fill)
            last.append((*c[-1, 2], *t[len(x) - 1]))
            told.append((float(np.abs(Y - H0)[use & ~isdeck & (x > 0.3)[:, None]].max(initial=0)), p[e].round().astype(int).tolist(), q['type'] + ' ' + q['name']))
            for i_, x_ in enumerate(x):
                for v in np.flatnonzero(use[i_]):          # (under the bridge's last metres the ground stays a little below it)
                    pts.append((*c[i_, v], Y[i_, v] - (0.05 if isdeck[i_, v] else 0), 0 if near_[i_, v] else 1, len(last) - 1))
                    if v and use[i_, v - 1]:               # (five across a wide road lie up to 4 m apart, and the ground's points between them were left out)
                        b_ = v - 1
                        for f_ in np.linspace(0, 1, int(np.hypot(*(c[i_, v] - c[i_, b_])) / 1.3) + 2)[1:-1]:
                            under = isdeck[i_, v] or isdeck[i_, b_]
                            pts.append((*(c[i_, b_] + (c[i_, v] - c[i_, b_]) * f_), Y[i_, b_] + (Y[i_, v] - Y[i_, b_]) * f_ - (0.05 if under else 0), 0 if near_[i_, v] and near_[i_, b_] else 1, len(last) - 1))
    if not pts:
        return {}
    pts, last = np.array(pts), np.array(last)
    T2 = cKDTree(pts[:, :2])
    lo, hi = pts[:, :2].min(0), pts[:, :2].max(0)
    zone = set()
    for x, z in pts[:, :2]:
        c, r = int((x - U.X0) // 2), int((z - U.Z0) // 2)
        zone |= {(r + dr, c + dc) for dr in range(-1, 3) for dc in range(-1, 3)}
    rc = np.array(sorted(zone))
    xz = np.c_[U.X0 + 2.0 * rc[:, 1], U.Z0 + 2.0 * rc[:, 0]]
    d, i = T2.query(xz, k=10, distance_upper_bound=4.0)
    put = {}
    h = G.h
    for n in range(len(rc)):
        ok = np.isfinite(d[n])
        if ok.sum() < 3 or d[n, 0] > 2.4:
            continue
        q = pts[i[n][ok]]
        l = last[int(q[0, 4])]
        if (xz[n] - l[:2]) @ l[2:] > 0.2:                  # (past the last station the ground is as it was)
            continue
        if wet[rc[n][0], rc[n][1]] and not q[:3, 3].all():      # (the water's edge right under a bridge's end is bank, or the road's edge hangs down into it)
            continue
        k = 1 / (d[n][ok] ** 2 + 0.05)
        A = np.c_[np.ones(len(q)), np.clip(q[:, :2] - xz[n], -4, 4)]
        S = (A * k[:, None]).T @ A + np.diag([1e-6, 0.4, 0.4])
        y = float(np.linalg.solve(S, (A * k[:, None]).T @ q[:, 2])[0])
        y = min(max(y, q[:, 2].min() - 0.15), q[:, 2].max() + 0.15)
        f = float(np.clip((2.4 - d[n, 0]) / 1.2, 0, 1))
        old = float(h[rc[n][0], rc[n][1]])
        if y > old + 0.3 and (int(rc[n][0]), int(rc[n][1])) in never:
            continue
        if abs(y - old) * f > 0.01 and (abs(y - old) < 2.0 or y > old and q[:, 3].any()):
            put[int(rc[n][0]), int(rc[n][1])] = old + (y - old) * f
    told.sort(reverse=True)
    print('feet:', places, 'places where a street comes off a bridge onto the ground laid even;', len(put), 'nodes;', sum(t[0] > 0.15 for t in told), 'of them were off by more than 0.15 m:', [(round(t[0], 2), t[1]) for t in told[:12]])
    return put
