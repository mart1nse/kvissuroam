"""How the roads run onto Riga's bridges and off them (Martin, 24 Dec 2026: "also roads going smoothly onto bridge and back"). Called by ends.py, last of all.

A bridge's end lay as high as the ground or the next bridge there in its middle alone, on level from side to side: the edges of the roadway stood some centimetres over or
under what goes on, and a ramp's slope began at once. Here every bridge has its height at five places across, and near its ends (and where another runs into it from the
side) those are laid so that what comes before and after goes on: the same height on the joint and the same slope, eased over some 8 m, by the evenest surface through
all of it (least squares: bend as little as may be, stay with the scan). The widest bridges are laid first, the narrower ones to them.

    joints.smooth(decks, G)         puts d['H'] (stations by five heights, left to right) to those that changed; ends.row() writes them
"""
import numpy as np
import shapely
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

V = FIVE = np.array([1.0, 0.5, 0.0, -0.5, -1.0])           # (left to right, as vectors.json has a station's heights)
NEAR, STEP = 14.0, 1.5                                     # m from an end where it has a station every STEP
SOFT = 5.0                                                 # m: how far a joint is eased is some twice this
SAME = 0.75                                                # m: what is further off in height is another way
KINK = 0.08                                                # a joint is eased on the bridge up to this change of slope; what is steeper is the ground's to give (lower.py, feet)
OUT = np.array([0.35, 1.6, 3.2, 4.8])                      # m past an end where it is asked what goes on there


def frame(P):
    t = np.gradient(P, axis=0) if len(P) > 1 else np.array([[1.0, 0.0]])
    t = t / np.maximum(np.hypot(*t.T), 1e-9)[:, None]
    return t, np.c_[-t[:, 1], t[:, 0]]


def on(d, q):
    """How high a car stands on bridge d at the points q (NaN beside it): src/world/data.js, onDeck."""
    P, W, H = d['P'], d['W'], d['H']
    a, e = P[:-1], np.diff(P, axis=0)
    l2 = np.maximum((e * e).sum(1), 1e-9)
    l = np.sqrt(l2)[:, None]
    x, z = q[:, 0][None] - a[:, 0][:, None], q[:, 1][None] - a[:, 1][:, None]
    t = (x * e[:, 0][:, None] + z * e[:, 1][:, None]) / l2[:, None]
    lat = (x * -e[:, 1][:, None] + z * e[:, 0][:, None]) / l
    n = len(e)
    i = np.arange(n)[:, None]
    wedge = np.where(l2 < 156, 2.5 / l[:, 0], 0.2)[:, None]
    lo, hi = np.where(i > 0, -wedge, -0.15), np.where(i < n - 1, 1 + wedge, 1.15)
    ok = (t >= lo) & (t <= hi)
    if n > 1:                                              # (the next piece's own, and the one's before)
        b = (q[:, 0][None] - P[1:-1, 0][:, None]) * e[1:, 0][:, None] + (q[:, 1][None] - P[1:-1, 1][:, None]) * e[1:, 1][:, None] >= 0
        ok[:-1] &= ~(b & (t[:-1] > 1))
        c = (q[:, 0][None] - P[1:-1, 0][:, None]) * e[:-1, 0][:, None] + (q[:, 1][None] - P[1:-1, 1][:, None]) * e[:-1, 1][:, None] <= 0
        ok[1:] &= ~(c & (t[1:] < 0))
    along = t * l
    t = np.clip(t, 0, 1)
    hw = W[:-1, None] + np.diff(W)[:, None] * t
    ok &= np.abs(lat) <= hw
    if n > 1:                                              # (at a bend two pieces meet on the line that halves it: `mitres` there)
        d0, d1 = e[:-1] / l[:-1], e[1:] / l[1:]
        c = (d0 * d1).sum(1)
        k = np.zeros(n + 1)
        k[1:-1] = np.where((c < 0.9995) & (c > -0.2), (d0[:, 0] * d1[:, 1] - d0[:, 1] * d1[:, 0]) / np.maximum(1 + c, 0.1), 0)
        s = l - lat * (k[:-1] + k[1:])[:, None]
        bent = ((k[:-1] != 0) | (k[1:] != 0))[:, None] & (s > 0.2 * l)
        tm = np.where(bent, (along - lat * k[:-1, None]) / np.where(bent, s, 1), t)
        past = ok[:-1] & ok[1:] & (tm[:-1] > 1)
        ok[1:] &= ~(ok[:-1] & (tm[1:] < 0) & ~past)
        ok[:-1] &= ~past
        t = np.clip(tm, 0, 1)
    m = H.shape[1] - 1
    f = np.clip((hw - lat) / (2 * hw), 0, 1 - 1e-9) * m
    j = f.astype(int)
    u = f - j
    ya = H[i, j] * (1 - u) + H[i, j + 1] * u
    yb = H[i + 1, j] * (1 - u) + H[i + 1, j + 1] * u
    y = np.where(ok, ya + (yb - ya) * t, -np.inf).max(0)
    return np.where(np.isfinite(y), y, np.nan)


def stations(d, more):
    """The bridge with a station every STEP near its ends, every 3 m where another lies beside it (more: metres along)."""
    P = d['P']
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    want = [s]
    for a, b in ((0, min(NEAR, s[-1])), (max(0, s[-1] - NEAR), s[-1])):
        want.append(np.arange(a, b, STEP) if a == 0 else s[-1] - np.arange(0, s[-1] - a, STEP))
    want.append(more)
    new = np.concatenate(want[1:])
    new = new[(np.abs(new[:, None] - s[None]).min(1) > 0.6) & (new > 0.3) & (new < s[-1] - 0.3)]
    new = np.unique(np.round(new, 1))
    new = new[np.r_[True, np.diff(new) > 0.7]] if len(new) else new
    x = np.sort(np.r_[s, new])
    if len(new) == 0:
        return
    i = np.clip(np.searchsorted(s, x, side='right') - 1, 0, len(s) - 2)
    own = np.isin(x, s)
    r = np.asarray(d['rs'], int)
    j = np.searchsorted(s, x)
    rs = np.where(own, r[np.minimum(j, len(r) - 1)], r[i] & r[i + 1])
    W = np.interp(x, s, d['W'])
    H = np.stack([np.interp(x, s, d['H'][:, c]) for c in range(d['H'].shape[1])], 1)
    if 'fix' in d:
        d['fix'] = own & d['fix'][np.minimum(j, len(r) - 1)]
    d.update(P=np.c_[np.interp(x, s, P[:, 0]), np.interp(x, s, P[:, 1])], W=W, H=H, rs=rs)


def fewer(d):
    """The same without the stations nothing needs."""
    P, W, H, r = d['P'], d['W'], d['H'], np.asarray(d['rs'])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    keep = [0]
    for i in range(1, len(P) - 1):
        j = keep[-1]
        f = ((s[j + 1:i + 1] - s[j]) / max(s[i + 1] - s[j], 1e-6))[:, None]
        off = lambda a: np.abs(a[j + 1:i + 1] - (a[j] + (a[i + 1] - a[j]) * f)).max()
        if 'fix' in d and d['fix'][i] or off(P) > 0.05 or off(H) > 0.008 or off(W[:, None]) > 0.1 or s[i + 1] - s[j] > 12 or r[i] != r[i + 1] or r[i] != r[i - 1]:
            keep.append(i)
    keep.append(len(P) - 1)
    d.update(P=P[keep], W=W[keep], H=H[keep], rs=r[keep])


def once(decks):
    """The bridges without those that lie there twice."""
    out, keys = [], set()
    for d in decks:
        P = np.asarray(d['P'], float)
        k = tuple(np.round(np.r_[P[0], P[-1]] * 2).astype(int)) + (round(float(np.hypot(*np.diff(P, axis=0).T).sum())), round(float(np.median(d['W'])) * 4))
        if k in keys:
            continue
        keys.add(k)
        out.append(d)
    # (and the short pieces that lie wholly on a longer one, at its height: two tops a centimetre apart flicker)
    way = lambda d: float(np.hypot(*np.diff(np.asarray(d['P'], float), axis=0).T).sum())
    size = [way(d) * float(np.mean(d['W'])) for d in out]
    flat = [dict(P=np.asarray(d['P'], float), H=np.repeat(np.asarray(d['Y'], float)[:, None], 2, 1), W=np.asarray(d['W'], float)) for d in out]
    T = shapely.STRtree([shapely.LineString(d['P']).buffer(float(d['W'].max())) for d in flat])
    gone = set()
    for k in sorted(range(len(out)), key=lambda k: size[k]):
        d = flat[k]
        if way(d) > 20 or out[k]['q'].get('tube'):
            continue
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(d['P'], axis=0).T))]
        a = np.linspace(0, s[-1], max(3, int(s[-1]) + 1))
        p, w = np.c_[np.interp(a, s, d['P'][:, 0]), np.interp(a, s, d['P'][:, 1])], np.interp(a, s, d['W'])
        q = (p[:, None] + frame(p)[1][:, None] * (V * 0.85)[None, :, None] * w[:, None, None]).reshape(-1, 2)
        own = on(d, q)
        for j in T.query(shapely.LineString(d['P'])):
            if j == k or j in gone or size[j] < size[k] or out[j]['q'].get('tube'):
                continue
            with np.errstate(invalid='ignore'):
                off = np.abs(on(flat[j], q) - own)
            if np.isfinite(off).mean() > 0.93 and np.nanmax(off) < 0.12:
                gone.add(k)
                break
    if gone:
        print('joints:', len(gone), 'pieces that lay on a longer one left out')
    return [d for k, d in enumerate(out) if k not in gone]


def over_slits(decks, G):
    """The ends of streets' bridges taken on, 3 m at most, over a slit between them and firm ground (the ground has a height every two metres: the drop beside a
    slanting end reaches up to two metres back into the roadway; Salu tilts, Slavu iela's ramp)."""
    X = np.arange(0.2, 5.0, 0.2)
    n = []
    flat = [dict(P=np.asarray(d['P'], float), H=np.repeat(np.asarray(d['Y'], float)[:, None], 2, 1), W=np.asarray(d['W'], float)) for d in decks]
    T = shapely.STRtree([shapely.LineString(d['P'] if len(d['P']) > 1 else np.tile(d['P'], (2, 1))).buffer(float(d['W'].max())) for d in flat])
    for k, d in enumerate(decks):
        if d['foot'] or d['q'].get('tube') or len(d['P']) < 2:
            continue
        for e, r in ((0, 1), (-1, -2)):
            P, W, y = d['P'], float(d['W'][e]), float(np.asarray(d['Y'])[e])
            u = P[e] - P[r]
            u = u / max(float(np.hypot(*u)), 1e-9)
            c = np.linspace(-0.93, 0.93, max(5, int(W * 2 / 0.8)) | 1) * W
            q = P[e] + u * X[:, None, None] + np.array([-u[1], u[0]]) * c[None, :, None]
            low = np.asarray(G.at(q.reshape(-1, 2)), float).reshape(len(X), len(c)) < y - 0.16 - 0.06 * X[:, None]
            for j in T.query(shapely.LineString(q[:, len(c) // 2]).buffer(W)):       # (nor where another bridge goes on)
                if j != k and len(flat[j]['P']) > 1:
                    with np.errstate(invalid='ignore'):
                        low &= ~(np.abs(on(flat[j], q.reshape(-1, 2)).reshape(low.shape) - y) < 0.6)
            firm = ~low[-9:].any(0)                        # (what stays low is the bank beside the road, or water)
            if firm.mean() < 0.6 or not (low & firm).any():
                continue
            far = float(X[np.flatnonzero((low & firm).any(1))[-1]]) + 0.3
            if far < 3.4:
                d['P'] = P.copy()
                d['P'][e] = P[e] + u * far
                n.append((round(far, 1), d['P'][e].round().astype(int).tolist()))
    print('joints:', len(n), 'ends taken on over a slit:', sorted(n, reverse=True)[:14])


def seams(use):
    """No slit between two bridges that lie side by side (a roadway cut in strips: each keeps the stations it needs, so their edges ran up to 30 cm apart for some metres, and a
    wheel fell through onto the river's bed, Mukusalas iela): the edge is taken over to the other, the bridge's far edge stays where it is."""
    T = shapely.STRtree([shapely.LineString(d['P']).buffer(float(np.max(d['W'])) + 2) for d in use])
    OFF = np.array([0.03, 0.08, 0.15, 0.25, 0.35, 0.5])
    n = []
    for k, d in enumerate(use):
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(d['P'], axis=0).T))]
        if s[-1] < 1:
            continue
        by = [j for j in T.query(shapely.LineString(d['P']).buffer(float(np.max(d['W']))), predicate='intersects') if j != k]
        if not by:
            continue
        a = np.linspace(0.05, s[-1] - 0.05, max(3, int(s[-1] / 0.4)))
        i = np.clip(np.searchsorted(s, a, side='right') - 1, 0, len(s) - 2)
        f = ((a - s[i]) / np.maximum(s[i + 1] - s[i], 1e-6))[:, None]
        e = np.diff(d['P'], axis=0)[i]
        nn = np.c_[-e[:, 1], e[:, 0]] / np.maximum(np.hypot(*e.T), 1e-9)[:, None]
        p = d['P'][i] + (d['P'][i + 1] - d['P'][i]) * f
        w = d['W'][i] + (d['W'][i + 1] - d['W'][i]) * f[:, 0]
        for side, c in ((1, 0), (-1, -1)):
            y = d['H'][i, c] + (d['H'][i + 1, c] - d['H'][i, c]) * f[:, 0]
            q = (p[:, None] + (nn * side)[:, None] * (w[:, None] + OFF[None])[:, :, None]).reshape(-1, 2)
            top = np.zeros((len(a), len(OFF)), bool)
            for j in by:
                with np.errstate(invalid='ignore'):
                    top |= np.abs(on(use[j], q).reshape(top.shape) - y[:, None]) < 0.4
            own = np.isfinite(on(d, q)).reshape(top.shape)       # (its own next piece, round a bend)
            slit = ~(top | own)[:, :-1] & (np.cumsum(top[:, ::-1], 1)[:, ::-1] > 0)[:, 1:]
            if not slit.any():
                continue
            far = np.where(slit.any(1), OFF[np.minimum(slit.shape[1] - np.argmax(slit[:, ::-1], 1), len(OFF) - 1)] + 0.03, 0.0)
            m = np.zeros(len(s))
            np.maximum.at(m, i, far)
            np.maximum.at(m, i + 1, far)
            t_, n_ = frame(d['P'])
            d['P'] = d['P'] + n_ * (side * m / 2)[:, None]
            d['W'] = d['W'] + m / 2
            n.append((round(float(far.max()), 2), d['P'][int(m.argmax())].round().astype(int).tolist()))
    print('joints:', len(n), 'slits between two bridges side by side closed:', sorted(n, reverse=True)[:12])


def chained(use):
    """The pieces one bridge was cut in (a dam between two walls, then the span: ends.py) laid as one: by itself the last piece of three metres had to come down all of the way."""
    at = {}
    for k, d in enumerate(use):
        for e in (0, -1):
            at.setdefault(tuple(np.round(d['P'][e] * 20).astype(int)), []).append((k, e))
    after = {}
    for q in at.values():
        if len(q) == 2 and {e for _, e in q} == {0, -1} and q[0][0] != q[1][0]:
            a, b = (q[0][0], q[1][0]) if q[0][1] == -1 else (q[1][0], q[0][0])
            A, B = use[a], use[b]
            u, v = A['P'][-1] - A['P'][-2], B['P'][1] - B['P'][0]
            if min(np.hypot(*np.diff(D['P'], axis=0).T).sum() for D in (A, B)) > 0.5 and u @ v > 0.96 * np.hypot(*u) * np.hypot(*v) and abs(A['W'][-1] - B['W'][0]) < 1 and np.abs(A['H'][-1] - B['H'][0]).max() < 0.5 and bool(A['foot']) == bool(B['foot']) and A['H'].shape == (len(A['P']), B['H'].shape[1]):
                after[a] = b
    out, inside = [], set(after.values())
    for k, d in enumerate(use):
        if k in inside:
            continue
        row = [k]
        while row[-1] in after and after[row[-1]] not in row:
            row.append(after[row[-1]])
        if len(row) == 1:
            out.append(d)
            continue
        for j in row:
            use[j].setdefault('fix', np.zeros(len(use[j]['P']), bool))
            use[j]['fix'] = use[j]['fix'].copy()
            use[j]['fix'][[0, -1]] = True
        g = [use[j] for j in row]
        join = lambda n: np.concatenate([g[0][n]] + [q[n][1:] for q in g[1:]])
        out.append(dict(P=join('P'), H=join('H'), W=join('W'), rs=join('rs'), fix=join('fix'), q=g[0]['q'], foot=g[0]['foot'], parts=g))
    return out if sum(len(d.get('parts', [0])) for d in out) == len(use) else use      # (a ring of them: each by itself)


def parted(d):
    """The heights of a row of pieces back to each of them, with the stations it needs."""
    b = 0
    for q in d['parts']:
        P, W, r = q['P'], q['W'], np.asarray(q['rs'], int)
        e = b + 1 + int(np.argmin(np.hypot(*(d['P'][b + 1:] - P[-1]).T)))
        k = np.arange(b, e + 1)
        line = shapely.LineString(P)
        o = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        x = np.asarray(shapely.line_locate_point(line, shapely.points(d['P'][k])), float)
        x[0], x[-1] = 0, o[-1]
        i = np.abs(o[:, None] - x[None]).argmin(0)
        own = np.abs(o[i] - x) < 1e-3
        a = np.clip(np.searchsorted(o, x, side='right') - 1, 0, len(o) - 2)
        q.update(H=d['H'][k], P=d['P'][k].copy(), W=np.interp(x, o, W), rs=np.where(own, r[i], r[a] & r[a + 1]))
        b = e
    assert b == len(d['P']) - 1


# Slits in a street a wheel fell through: the tip of the V between two pieces that part, and a trench beside a slanting end. The middle line of the piece laid over
# each (x, z and about how high at both ends) and its half width; its own heights are what lies beside it.
WEBS = [((4760.6, 2567.3, 17.9), (4763.2, 2562.6, 17.8), 1.3),        # Slavu tilts
        ((4318.5, 3141.1, 14.15), (4321.9, 3143.4, 14.0), 1.3),        # Dienvidu tilts, its ramp from Krasta iela
        ((4200.5, 3249.6, 12.5), (4199.3, 3253.4, 12.44), 1.0),       # Dienvidu tilts, the other way (its railing had a gap of 2 m here)
        ((2143.9, 5629.5, 16.55), (2138.7, 5620.9, 16.65), 1.6)]      # Ziepniekkalna iela, before the bridge


def is_web(P):
    """Whether these are the points of such a piece."""
    return any(np.hypot(*(np.asarray(P[0][:2]) - a[:2])) < 0.5 and np.hypot(*(np.asarray(P[-1][:2]) - b[:2])) < 0.5 for a, b, _ in WEBS)


def webs(decks, G):
    """The pieces over those slits that are not there yet."""
    use, out = [d for d in decks if len(d['P']) > 1], []
    for a, b, w in WEBS:
        if any(np.hypot(*(d['P'][0] - a[:2])) < 0.5 and np.hypot(*(d['P'][-1] - b[:2])) < 0.5 for d in use):
            continue
        t = np.linspace(0, 1, max(3, int(np.hypot(b[0] - a[0], b[1] - a[1]) / 1.2) + 1))
        P = np.array(a[:2]) + t[:, None] * (np.array(b[:2]) - np.array(a[:2]))
        n, off, H = frame(P)[1], np.arange(-w - 1.2, w + 1.21, 0.2), []
        for p, m, ref in zip(P, n, a[2] + t * (b[2] - a[2])):
            q = p + off[:, None] * m
            h = np.stack([G.at(q)] + [on(d, q) for d in use if np.hypot(*(d['P'] - p).T).min() < 40])
            h = np.nanmax(np.where((h > ref - 0.15) & (h < ref + 0.5), h, np.nan), axis=0, initial=-99)      # (the edges beside it; the bank in the slit lies lower)
            ok = h > -90
            H.append(np.interp(np.linspace(w, -w, 5), off[ok], h[ok]) if ok.any() else np.full(5, ref))
        H = np.array(H)
        out.append(dict(P=P, H=H, Y=H[:, 2].copy(), W=np.full(len(P), w), rs=np.zeros(len(P), int), foot=False, cut=[True, True], q={'k': 1, 'n': 'tilts', 'b': 'girder', 'land': 1}))
    return out


def open_lanes(decks, G, least=1.0):
    """No railing where it stands in a carriageway with the ground at its own height beyond it: a footbridge beside a highway was made as wide as road and path
    together, and its inner railing shut a lane of Karla Ulmana gatve off for 270 m. Back come the bridges that lost one."""
    import json
    import os
    import common as C
    R = [r for r in json.load(open(os.path.join(C.OUT, 'vectors.json')))['roads'] if r['type'] not in ('Rada', 'Kergliiklustee') and len(r['pts']) > 1]
    lines = [shapely.LineString([p[:2] for p in r['pts']]) for r in R]
    T, half = shapely.STRtree(lines), np.array([r['w'] / 2 for r in R])
    use = [d for d in decks if len(d['P']) > 1 and not d['q'].get('tube') and not d['q'].get('wall')]
    D = shapely.STRtree([shapely.LineString(d['P']).buffer(float(np.max(d['W'])) + 2) for d in use])
    got, long = [], 0.0
    for k, d in enumerate(use):
        s, n = np.r_[0, np.cumsum(np.hypot(*np.diff(d['P'], axis=0).T))], frame(d['P'])[1]
        x = np.linspace(0, s[-1], max(3, int(s[-1] / 0.5) + 1))
        i = np.clip(np.searchsorted(s, x, side='right') - 1, 0, len(s) - 2)
        r = np.asarray(d['rs'], int)
        by = [use[j] for j in D.query(shapely.LineString(d['P']).buffer(float(np.max(d['W'])) + 2), predicate='intersects') if j != k]
        runs = []
        for bit, sg, col in ((1, 1, 0), (2, -1, -1)):
            edge = d['P'] + n * (sg * d['W'])[:, None]
            e = np.c_[np.interp(x, s, edge[:, 0]), np.interp(x, s, edge[:, 1])]
            o = sg * (n[i] + (n[i + 1] - n[i]) * ((x - s[i]) / np.maximum(s[i + 1] - s[i], 1e-9))[:, None])
            y, free = np.interp(x, s, d['H'][:, col]), (r[i] & r[i + 1] & bit) > 0
            for far in (0.3, 0.7, 1.3):
                q = e + o * far
                free &= np.abs(G.at(q) - y) < 0.2
                for b in by:
                    free &= np.isnan(on(b, q))             # (between two bridges the railings stay)
            for m in np.flatnonzero(free):
                p = shapely.Point(e[m])
                J = T.query(p.buffer(12))
                far = [half[j] - lines[j].distance(p) for j in J if 0 < lines[j].project(p) < lines[j].length]
                free[m] = bool(far) and max(far) > 0.9
            f = np.flatnonzero(np.diff(np.r_[0, free.astype(int), 0]))
            runs += [(bit, float(x[a]), float(x[b - 1])) for a, b in zip(f[::2], f[1::2]) if x[b - 1] - x[a] >= least]
        if not runs:
            continue
        new = np.unique(np.round([v for _, a, b in runs for v in (a, (a + b) / 2, b)], 2))
        put(d, new[np.abs(new[:, None] - s[None]).min(1) > 0.2])
        s, rs = np.r_[0, np.cumsum(np.hypot(*np.diff(d['P'], axis=0).T))], np.asarray(d['rs'], int).copy()
        for bit, a, b in runs:                             # (a railing stands between two stations that both have it: the ends of what goes keep theirs for what goes on)
            rs[(s > a + 0.2) & (s < b - 0.2)] &= ~bit
            long += b - a
        d['rs'] = rs
        got.append(d)
    print('joints:', len(got), 'bridges with no more railing in a level carriageway,', round(long), 'm')
    return got


def guarded(decks, G, least=1.2):
    """A railing wherever an edge has none and there is nothing to drive onto beside it: 1.2 m down and more, for 0.7 m out (a railing that stood across a merging
    lane was taken off a few metres too far: by Slavu tilts a car could drive off a ramp's edge, 10 m down), or another bridge over 0.35 m higher or lower for 2 m
    along (a wheel went into the slit between the two). Back come the bridges that got one."""
    use = [d for d in decks if len(d['P']) > 1 and not d['q'].get('tube')]
    T = shapely.STRtree([shapely.LineString(d['P']).buffer(float(np.max(d['W'])) + 3) for d in use])
    got, long = [], 0.0
    for k, d in enumerate(use):
        P, s = d['P'], np.r_[0, np.cumsum(np.hypot(*np.diff(d['P'], axis=0).T))]
        n = frame(P)[1]
        r = np.asarray(d['rs'], int)
        x = np.linspace(0, s[-1], max(3, int(s[-1] / 0.75) + 1))
        i = np.clip(np.searchsorted(s, x, side='right') - 1, 0, len(s) - 2)
        by = [use[j] for j in T.query(shapely.LineString(P).buffer(float(np.max(d['W'])) + 3), predicate='intersects') if j != k]
        runs = []
        for bit, sg, col in ((1, 1, 0), (2, -1, -1)):
            edge = P + n * (sg * d['W'])[:, None]
            e = np.c_[np.interp(x, s, edge[:, 0]), np.interp(x, s, edge[:, 1])]
            o = sg * (n[i] + (n[i + 1] - n[i]) * ((x - s[i]) / np.maximum(s[i + 1] - s[i], 1e-9))[:, None])
            y = np.interp(x, s, d['H'][:, col])
            free = (r[i] & r[i + 1] & bit) == 0
            free &= (np.gradient(e, axis=0) * np.gradient(np.c_[np.interp(x, s, P[:, 0]), np.interp(x, s, P[:, 1])], axis=0)).sum(1) > 0      # (not where the inner edge of a tight bend turns back)
            slit = free.copy()
            for far in (0.3, 0.7):                         # (not at the edge itself: of two pieces side by side whose edges are a hand apart neither got one)
                q = e + o * far
                h, other = G.at(q), np.zeros(len(q), bool)
                for b in by:
                    with np.errstate(invalid='ignore'):
                        v = on(b, q)
                        up = (v < y + 1.1) & (v > h)
                    h, other = np.where(up, v, h), other | up
                free &= h < y - 1.2
                slit &= (h < y - 1.2) | (other & (np.abs(h - y) > 0.35))
            for free, most in ((free, least), (slit, 2.0)):
                f = np.flatnonzero(np.diff(np.r_[0, free.astype(int), 0]))
                runs += [(bit, float(x[a]), float(x[b - 1])) for a, b in zip(f[::2], f[1::2]) if x[b - 1] - x[a] >= most]
        if not runs:
            continue
        new = np.array([v for _, a, b in runs for v in (a, b)])
        new = np.unique(np.round(new[np.abs(new[:, None] - s[None]).min(1) > 0.4], 2))
        new = new[np.r_[True, np.diff(new) > 0.4]] if len(new) else new
        put(d, new)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(d['P'], axis=0).T))]
        was, rs = np.asarray(d['rs'], int), np.asarray(d['rs'], int).copy()
        for bit, a, b in runs:
            rs[(s > a - 0.45) & (s < b + 0.45)] |= bit
            long += b - a
        # (a piece between two railings that has none itself: a station more in its middle, or it would get one)
        d['rs'] = rs
        mid = []
        for m in range(len(s) - 1):
            c = (s[m] + s[m + 1]) / 2
            if any(rs[m] & rs[m + 1] & bit and not was[m] & was[m + 1] & bit and not any(q == bit and a - 0.45 < c < b + 0.45 for q, a, b in runs) for bit in (1, 2)):
                mid.append(c)
        put(d, np.array(mid), {round(c, 3): was[np.searchsorted(s, c) - 1] & was[np.searchsorted(s, c)] for c in mid})
        got.append(d)
    print('joints:', len(got), 'bridges with a railing where there was none and a drop beside it,', round(long), 'm')
    return got


def put(d, x, rs=None):
    """Stations at x metres along. rs: their railings, else those of the piece they lie in."""
    if not len(x):
        return
    P, r = d['P'], np.asarray(d['rs'], int)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    i = np.clip(np.searchsorted(s, x, side='right') - 1, 0, len(s) - 2)
    new = [int(rs[round(float(c), 3)]) if rs else int(r[j] & r[j + 1]) for c, j in zip(x, i)]
    H = np.asarray(d['H'], float)
    a = np.r_[s, x]
    o = np.argsort(a, kind='stable')
    a = a[o]
    d.update(P=np.c_[np.interp(a, s, P[:, 0]), np.interp(a, s, P[:, 1])], W=np.interp(a, s, d['W']), H=np.stack([np.interp(a, s, H[:, c]) for c in range(H.shape[1])], 1), rs=np.r_[r, new][o])
    d['Y'] = d['H'][:, d['H'].shape[1] // 2].copy()


def ends_short(d, most=0.025):
    """A bridge goes on level a seventh of its last piece past its end (src/world/data.js, onDeck): on a slope that was a step of up to 13 cm down to what goes on, so the last piece there is short."""
    for e in (0, -1):
        i, j = (0, 1) if e == 0 else (len(d['P']) - 1, len(d['P']) - 2)
        l = float(np.hypot(*(d['P'][i] - d['P'][j])))
        slope = float(np.abs(d['H'][i] - d['H'][j]).max()) / max(l, 1e-6)
        far = max(1.0, most / 0.15 / max(slope, 1e-6))
        if l < far * 1.3:
            continue
        f, k = far / l, 1 if e == 0 else len(d['P']) - 1
        put = lambda a: np.insert(a, k, a[i] + (a[j] - a[i]) * f, 0)
        r = np.asarray(d['rs'], int)
        d.update(P=put(d['P']), W=put(d['W']), H=put(d['H']), rs=np.insert(r, k, r[i] & r[j]))


places = lambda W: 5 if max(W) < 8 else 9 if max(W) < 14 else 13          # (how many heights a bridge has across: every 4 m at most, or a wheel feels its end on another's top)


def smooth(decks, G, again=False):
    """again: the bridges have their heights at five places across already and stay where they are (ends.py settle)."""
    if not again:
        over_slits(decks, G)
    use = [d for d in decks if not d['q'].get('tube') and len(d['P']) > 1]
    for d in use:
        if again:
            d['fix'] = np.ones(len(d['P']), bool)          # (the stations it has stay, or its edges would wander)
        else:
            d['H'] = np.repeat(np.asarray(d['Y'], float)[:, None], places(d['W']), 1)
    single, use = use, chained(use)
    box = lambda d: shapely.LineString(d['P']).buffer(float(np.max(d['W'])) + 6)
    T = shapely.STRtree([box(d) for d in use])
    size = [float(np.hypot(*np.diff(d['P'], axis=0).T) @ d['W'][1:]) for d in use]
    first = sorted(range(len(use)), key=lambda k: (bool(use[k]['foot']), -size[k]))
    rank = np.empty(len(use), int)
    rank[first] = np.arange(len(use))
    moved = []
    for second in (False, True):
        for k in first:
            d = use[k]
            L = float(np.hypot(*np.diff(d['P'], axis=0).T).sum())
            if L < 0.8:
                continue
            by = [j for j in T.query(shapely.LineString(d['P']).buffer(float(np.max(d['W'])) + 6), predicate='intersects') if j != k]
            over = [j for j in by if rank[j] < rank[k]]    # (laid before it: it goes by them)
            # where another lies beside it or under its edges
            if over and not second:
                s = np.r_[0, np.cumsum(np.hypot(*np.diff(d['P'], axis=0).T))]
                a = np.arange(0, L, 3.0)
                p = np.c_[np.interp(a, s, d['P'][:, 0]), np.interp(a, s, d['P'][:, 1])]
                t, n = frame(p)
                w, y = np.interp(a, s, d['W']), np.interp(a, s, d['H'][:, d['H'].shape[1] // 2])
                hit = np.zeros(len(a), bool)
                for v in (*FIVE, 'l', 'r'):
                    q = p + n * ((w * v) if not isinstance(v, str) else (w + 0.4) * (1 if v == 'l' else -1))[:, None]
                    for j in over:
                        with np.errstate(invalid='ignore'):
                            hit |= np.abs(on(use[j], q) - y) < SAME
                stations(d, a[hit])
            elif not second:
                stations(d, np.zeros(0))
            P, W, H0 = d['P'], d['W'], d['H']
            t, n = frame(P)
            V = np.linspace(1, -1, H0.shape[1])
            N, M = len(P), len(V)
            want, held = np.full((N, M), np.nan), np.zeros((N, M), bool)
            for c, v in enumerate(V):
                for inside, q in ((True, P + n * (W * v * 0.985)[:, None]), (False, P + n * ((W + 0.4) * v)[:, None])):
                    if not inside and abs(v) < 1:
                        continue
                    for j in over:
                        y = on(use[j], q)
                        with np.errstate(invalid='ignore'):
                            ok = (np.abs(y - H0[:, c]) < SAME) & ~held[:, c]
                        want[ok, c], held[ok, c] = y[ok], True
            # (one whose edge alone lies beside another somewhat higher or lower is no joint: it would be tilted to it)
            n_ = held.sum(1)
            with np.errstate(invalid='ignore'):
                want[(n_ < 3)[:, None] & (np.abs(want - H0) > 0.25)] = np.nan
                # (nor one that leaves it to the side and goes down while the other climbs: its outer edge lay 2 m under its inner one, Ziepniekkalna iela)
                m_ = np.where(np.isfinite(want[:, M // 2]), want[:, M // 2], H0[:, M // 2])
                want[np.abs(want - m_[:, None]) > 0.09 * W[:, None] * np.abs(V)[None] + 0.05] = np.nan
            # past its ends
            s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
            ext = []
            for e, r in ((0, 1), (-1, -2)):
                u = P[e] - P[r]
                u /= max(float(np.hypot(*u)), 1e-9)
                q = P[e] + u * OUT[:, None, None] + (n[e] * W[e] * 0.97 * V[:, None])[None]
                q = q.reshape(-1, 2)
                y0 = np.tile(H0[e], len(OUT))
                best = np.asarray(G.at(q), float)
                for j in by:
                    y = on(use[j], q)
                    with np.errstate(invalid='ignore'):
                        ok = np.isfinite(y) & ((np.abs(y - y0) < np.abs(best - y0)) | (y > best) & (np.abs(y - y0) < 0.4))
                    best[ok] = y[ok]
                best[np.abs(best - y0) > SAME] = np.nan
                best = best.reshape(len(OUT), M)
                with np.errstate(invalid='ignore'):        # (an edge that hangs is the bank's shoulder: the bridge would be tilted to it)
                    for c, i in ((0, 1), (M - 1, M - 2)):
                        best[best[:, c] < best[:, M // 2] + (best[:, i] - best[:, M // 2]) * V[c] / V[i] - 0.12, c] = np.nan
                # (nor a tilt no road has: the ground laid to the bridge and the bridge to the ground tilted one another a little more with every run)
                with np.errstate(invalid='ignore'):
                    best[np.abs(best - best[:, M // 2][:, None]) > 0.05 * W[e] * np.abs(V)[None] + 0.03] = np.nan
                # only as far as it hangs together, and no steeper than a car would take
                own = (H0[e] - H0[int(np.argmin(np.abs(s - (s[e] - np.sign(s[e] - s[r]) * 6))))]) / 6 if s[-1] > 6 else np.zeros(M)
                mid = np.nanmedian((best[2] - best[0]) / (OUT[2] - OUT[0])) if np.isfinite(best[2] - best[0]).any() else np.nan
                for i in range(1, len(OUT)):
                    with np.errstate(invalid='ignore'):
                        g = (best[i] - best[0]) / (OUT[i] - OUT[0])
                        best[i, ~np.isfinite(best[i - 1]) | ~(np.abs(g - own) < KINK) | ~(np.abs(g - mid) < 0.05)] = np.nan
                if d['foot']:
                    best[1:] = np.nan
                ext.append(best)
            if not np.isfinite(want).any() and not any(np.isfinite(x).any() for x in ext):
                continue
            K = len(OUT)
            x = np.r_[-OUT[::-1], s, s[-1] + OUT]
            F = np.concatenate([ext[0][::-1], want, ext[1]])
            Y0 = np.concatenate([np.tile(H0[0], (K, 1)), H0, np.tile(H0[-1], (K, 1))])
            nn = len(x)
            # (each of the heights across along its own line: on the inner side of a bend that is shorter, and a slope even along the middle was a step there)
            C = P[:, None] + n[:, None] * (W[:, None] * V[None])[..., None]
            C = np.r_[np.zeros((1, M)), np.cumsum(np.maximum(np.hypot(*np.moveaxis(np.diff(C, axis=0), 2, 0)), 0.15), 0)]
            X = np.concatenate([np.tile(-OUT[::-1, None], (1, M)), C, C[-1] + OUT[:, None]])
            ds = np.gradient(x)
            ds[:K] = ds[-K:] = 0                           # (what is not the bridge has no height of its own)
            I, J, A, B = [], [], [], []
            row = 0

            def eq(cols, vals, b, w):
                nonlocal row
                I.extend([row] * len(cols)), J.extend(cols), A.extend([w * v for v in vals]), B.append(w * b)
                row += 1
            at = lambda i, c: i * M + c
            for i in range(nn):
                for c in range(M):
                    eq([at(i, c)], [1], Y0[i, c], np.sqrt(ds[i]) if ds[i] > 0 else 1e-3)
                    if np.isfinite(F[i, c]):
                        eq([at(i, c)], [1], F[i, c], 60.0)
                    if 0 < i < nn - 1:
                        a, b = X[i, c] - X[i - 1, c], X[i + 1, c] - X[i, c]
                        w = SOFT ** 2 / np.sqrt((a + b) / 2)
                        if not (i <= K and not np.isfinite(F[:K, c]).any()) and not (i >= nn - K - 1 and not np.isfinite(F[-K:, c]).any()):
                            eq([at(i - 1, c), at(i, c), at(i + 1, c)], [1 / a, -1 / a - 1 / b, 1 / b], 0, w)
                    if 0 < c < M - 1:
                        eq([at(i, c - 1), at(i, c), at(i, c + 1)], [1, -2, 1], 0, 2.0)
            Q = coo_matrix((A, (I, J)), (row, nn * M)).tocsr()
            h = spsolve((Q.T @ Q).tocsc(), Q.T @ np.array(B)).reshape(nn, M)[K:-K]
            moved.append(float(np.abs(h - H0).max()))
            if moved[-1] > 1.0:
                print('   joints:', d['q'].get('n') or ('foot' if d['foot'] else 'way'), np.round(P[0]).astype(int).tolist(), np.round(P[-1]).astype(int).tolist(), 'moved', round(moved[-1], 2), 'at', int(np.abs(h - H0).max(1).argmax()), 'of', N)
            if moved[-1] > 1.2:                            # (something else is wrong there: as it was)
                continue
            d['H'] = h
    for d in use:
        fewer(d)
        if 'parts' in d:
            parted(d)
    use = single
    for d in use:
        ends_short(d)
        d['Y'] = d['H'][:, d['H'].shape[1] // 2].copy()
        if 'dam' in d:
            d.pop('dam')
        d.pop('fix', None)
    seams(use)
    for d in use:
        d['Y'] = d['H'][:, d['H'].shape[1] // 2].copy()
    if moved:
        print('joints:', len(use), 'bridges laid to what goes on at their ends; moved by', round(float(np.median(moved)), 3), 'm at most in the middle one, a tenth over', round(float(np.percentile(moved, 90)), 2), ', at most', round(max(moved), 2))
