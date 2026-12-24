"""How wide each street really is, where its kerbs stand and how high they are: measured on the laser scan, since no register says it.

    python3 -I tools/riga/widths.py --read         (some 10 minutes, 3 GB of disk; after fetch.py scan and roads.py; again only when either has changed)
    python3 -I tools/riga/widths.py                (some 6 minutes; writes RIGA_SRC/work/widths.pkl)
    python3 -I tools/riga/widths.py x0,z0,x1,z1    (a trial: that box alone, into widths-part.pkl)
    python3 -I tools/riga/widths.py --see x,z ...  (pictures of the scan's relief with the edges drawn on it, 200 m a side, into work/see; --part those of a trial)

--read: the ground's returns to each side of every road's middle line, 4 m of road by 0.2 m of distance from it: how many, their height, how bright they are
(work/lines.npz, sums.bin; the footways' the same to 5 m, foot.npz, foot.bin), and the ground's relief beside the streets, 0.25 m a cell (work/relief).
A bin of 20 m of street has some 25 returns, whose mean is good to a centimetre: a kerb is a step of 5 to 18 cm in it, tarmac against grass or stones a step in brightness.

The second run finds on each side the nearest such step that goes on along the street (the cheapest way through all of a street's cross sections at once, so
a row of parked cars or a junction is gone past in a line), near what the map says of its lanes where the scan is silent, then moves the middle line between the two.

widths.pkl is a dict:
  links    a list as long as links.pkl; None for one that was not measured (a footpath, a bridge, a tunnel), else a dict
           pts   the link's own points moved to the carriageway's middle (x, z), every link of a junction still meeting in one point
           l, r  at each of its points: from there to the left and the right edge (left and right of the way the points go), m
           kl, kr  the kerb's height there (0: none); al, wl, ar, wr  the paved strip beside it, from al to wl metres past the edge (wl 0: none told; a house wall ends it)
           s, S  the same along the line each 4 m: s the metres from its start, S rows of x, z, l, r, kl, kr, al, ar, wl, wr, ql, qr (q: 0 the map's word, 1 seen as brightness, 2 a kerb)
  foot     the same for footways and cycle ways: dict link's number -> (moved points, width, how sure)
"""
import functools
import gc
import os
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from concurrent.futures.process import BrokenProcessPool
from multiprocessing import get_context

import numpy as np
import shapely
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

STEP, DT, SUB = 4.0, 0.2, 0.25                              # m: a cross section's length, a bin, the rows it is read in
REACH, FREACH = 16.0, 5.0                                   # m to each side: of a road, of a footway
NCH = 6                                                     # returns, their height, their place along, brightness; low things (cars), their height
CELL = 0.25
JOBS = int(os.environ.get('JOBS', 2))
OUT, PART, LINKS = C.work('widths.pkl'), C.work('widths-part.pkl'), C.work('widths-links.pkl')   # (the lines as they were read: ground.py moves those in links.pkl by what is found here)


# ------------------------------------------------------------------ the lines, and the rows across them
def spread(f, todo, lot=1):
    """Every answer of f over a list, from JOBS processes, as they come. A process the machine has stopped for want of memory takes its part again, three times at most."""
    todo = list(todo)
    left = {a: todo[a:a + lot] for a in range(0, len(todo), lot)}
    gc.collect(); gc.freeze()                                      # (what is read already stays shared between the processes)
    for turn in range(4):
        try:
            with ProcessPoolExecutor(JOBS, mp_context=get_context('fork')) as ex:
                asked = {ex.submit(several, f, v): a for a, v in left.items()}
                for q in as_completed(asked):
                    got = q.result()
                    del left[asked[q]]
                    yield from got
            return
        except BrokenProcessPool:
            print('a process was stopped;', len(left), 'parts left', flush=True)
    raise SystemExit('not enough memory: run it with JOBS=1')


def several(f, v):
    return [f(q) for q in v]


def rows(P):
    """A line's rows each SUB metres: where, which way is left, the cross section each belongs to. The way is evened over some metres, as a street bends."""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    n = max(int(round(d[-1] / SUB)), 2)
    s = (np.arange(n) + 0.5) * d[-1] / n
    p = np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])]
    a, b = np.clip(s - 2.5, 0, d[-1]), np.clip(s + 2.5, 0, d[-1])
    t = np.c_[np.interp(b, d, P[:, 0]) - np.interp(a, d, P[:, 0]), np.interp(b, d, P[:, 1]) - np.interp(a, d, P[:, 1])]
    t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
    m = max(int(round(d[-1] / STEP)), 1)
    return s, p, np.c_[t[:, 1], -t[:, 0]], np.minimum((s / d[-1] * m).astype(int), m - 1), m


def table(links, want):
    """All wanted links' rows in one list."""
    P, N, K, S0, first, L = [], [], [], [], np.zeros(len(links) + 1, int), []
    at = 0
    for i, r in enumerate(links):
        first[i] = at
        if want(r):
            s, p, n, k, m = rows(r['pts'][:, :2])
            len_ = s[-1] + s[0]
            mid = (np.arange(m) + 0.5) * len_ / m
            P.append(p); N.append(n); K.append(k + at); S0.append(s - mid[k])
            L.append(np.full(m, i))
            at += m
    first[-1] = at
    cat = lambda q, t: np.concatenate(q).astype(t)
    return dict(p=cat(P, 'float32'), n=cat(N, 'float32'), k=cat(K, 'int32'), ds=cat(S0, 'float32'), first=first, link=cat(L, 'int32'))


def is_drive(r):
    return not r['foot'] and r['lvl'] == 0 and r['h'] != 'track'


def is_foot(r):
    return r['foot'] and r['lvl'] == 0 and r['h'] in ('footway', 'cycleway') and r['tags'].get('footway') not in ('crossing', 'access_aisle', 'link')


# ------------------------------------------------------------------ the scan, a square kilometre at a time
def one(t):
    f = os.path.join(C.SRC, 'laz', '%d_%d.laz' % t)
    if not os.path.exists(f):
        return t, None
    import cv2
    import laspy
    q = laspy.read(f)
    x0, z0 = t[0] * 1000 - C.E0, C.N0 - (t[1] + 1) * 1000
    x, z, y = np.asarray(q.x) - C.E0 - x0, C.N0 - np.asarray(q.y) - z0, np.asarray(q.z, 'float64')
    c, light = np.asarray(q.classification), np.minimum(np.asarray(q.intensity), 400)
    n = int(1000 / CELL)
    inside = (x >= 0) & (x < 1000) & (z >= 0) & (z < 1000)

    def grid(m):
        m = np.flatnonzero(m & inside)
        i = (z[m] / CELL).astype(int) * n + (x[m] / CELL).astype(int)
        k = np.bincount(i, minlength=n * n)
        o = np.maximum(k, 1)
        return m, i, k, o
    # (the scan's own sorting calls every other return off a road "low plants", up to a hand's width over the rest: those are the ground too)
    import scan
    g2 = ((c == 2) | (c == 8)) & inside
    i1 = z.astype(int).clip(0, 999) * 1000 + x.astype(int).clip(0, 999)
    k1 = np.bincount(i1[g2], minlength=1000000)
    low = scan.filled((np.bincount(i1[g2], y[g2], 1000000) / np.maximum(k1, 1)).reshape(1000, 1000), k1.reshape(1000, 1000)).ravel()
    up = y - low[i1]
    m, i, k, o = grid(g2 | (c == 3) & (np.abs(up) < 0.2))
    f32 = lambda w: (np.bincount(i, w, n * n) / o).astype('float32')
    cx, cz, cy, ci = f32(x[m]), f32(z[m]), f32(y[m]), f32(light[m])
    gk = k.astype('uint8')
    m, i, k, o = grid((c >= 3) & (c <= 5) & (up > 0.4) & (up < 2.7))
    hk, hy = k.astype('uint8'), f32(y[m])
    out = []
    for T, reach in ((TD, REACH), (TF, FREACH)):
        nb = int(round(2 * reach / DT))
        p = T['p']
        w = np.flatnonzero((p[:, 0] > x0 - reach) & (p[:, 0] < x0 + 1000 + reach) & (p[:, 1] > z0 - reach) & (p[:, 1] < z0 + 1000 + reach))
        if not len(w):
            out.append(None)
            continue
        ids = np.unique(T['k'][w])
        S = np.zeros((len(ids), nb, NCH), 'float32')
        off = ((np.arange(nb) + 0.5) * DT - reach).astype('float32')
        for a in range(0, len(w), 40000):
            j = w[a:a + 40000]
            pj, nj = p[j] - np.array([x0, z0], 'float32'), T['n'][j]
            X, Z = pj[:, :1] + nj[:, :1] * off, pj[:, 1:] + nj[:, 1:] * off
            ok = (X >= 0) & (X < 1000) & (Z >= 0) & (Z < 1000)
            e = np.where(ok, (Z / CELL).astype(int) * n + (X / CELL).astype(int), 0)
            row = np.broadcast_to(np.searchsorted(ids, T['k'][j])[:, None], e.shape)
            g = ok & (gk.ravel()[e] > 0)
            eg, (r, _) = e[g], np.nonzero(g)
            # (each cell's own mean place, so the bin is true to a few centimetres)
            dx, dz = cx[eg] - X[g], cz[eg] - Z[g]
            tt = np.broadcast_to(off, e.shape)[g] + dx * nj[r, 0] + dz * nj[r, 1]
            al = T['ds'][j][r] + dx * -nj[r, 1] + dz * nj[r, 0]
            b = np.floor((tt + reach) / DT).astype(int)
            u = (b >= 0) & (b < nb)
            key, wt = (row[g] * nb + b)[u], gk.ravel()[eg][u].astype('float32')
            size = len(ids) * nb
            for ch, v in ((0, wt), (1, wt * cy[eg][u]), (2, wt * al[u]), (3, wt * ci[eg][u])):
                S[..., ch] += np.bincount(key, v, size).reshape(len(ids), nb)
            h = ok & (hk.ravel()[e] > 0)
            eh = e[h]
            key = (row * nb + np.arange(nb))[h]
            S[..., 4] += np.bincount(key, hk.ravel()[eh], size).reshape(len(ids), nb)
            S[..., 5] += np.bincount(key, hk.ravel()[eh] * hy[eh], size).reshape(len(ids), nb)
        out.append((ids, S))
    # the relief: a little evened, in steps of 5 mm over -10 m (0: no return near)
    G = lambda a: ndimage.gaussian_filter(a.reshape(n, n).astype('float32'), 1.0, truncate=2.5)
    wn = G(gk)
    h = G(gk * cy) / np.maximum(wn, 1e-6)
    b = G(gk * ci) / np.maximum(wn, 1e-6)
    seen = wn > 0.02
    cv2.imwrite(C.work('relief', '%d_%d_h.png' % t), np.where(seen, np.clip((h + 10) * 200, 1, 65535), 0).astype('uint16'), [cv2.IMWRITE_PNG_COMPRESSION, 2])
    cv2.imwrite(C.work('relief', '%d_%d_i.png' % t), np.where(seen, np.clip(b, 1, 255), 0).astype('uint8'), [cv2.IMWRITE_PNG_COMPRESSION, 2])
    return t, out


TD = TF = None


def read_scan(only=None):
    global TD, TF
    import fetch
    links = pickle.load(open(C.work('links.pkl'), 'rb'))
    pickle.dump(links, open(LINKS, 'wb'), 5)
    TD, TF = table(links, is_drive), table(links, is_foot)
    if os.path.exists(C.work('veg.npy')):
        os.remove(C.work('veg.npy'))
    M = []
    for T, name, reach in ((TD, 'sums.bin', REACH), (TF, 'foot.bin', FREACH)):
        nb = int(round(2 * reach / DT))
        M.append(np.lib.format.open_memmap(C.work(name), 'w+', 'float32', (len(T['link']), nb, NCH)))
        np.savez(C.work('lines.npz' if T is TD else 'foot.npz'), first=T['first'], link=T['link'])
        print(name, M[-1].shape, round(M[-1].nbytes / 1e9, 2), 'GB', flush=True)
    todo = [t for t in fetch.tiles() if not only or t in only]
    none, t0 = [], time.time()
    for q, (t, out) in enumerate(spread(one, todo), 1):
        if out is None:
            none.append(t)
            continue
        for m, o in zip(M, out):
            if o is not None:
                m[o[0]] += o[1]
        if q % 20 == 0:
            print(q, 'of', len(todo), round(time.time() - t0), 's', flush=True)
    for m in M:
        m.flush()
    print('sheets not there', none)


# ------------------------------------------------------------------ streets out of links
def chains(links, want):
    """Links end to end as one street where they go on straight: lists of (link, turned round), so a short link is judged with its neighbours."""
    key = lambda p: (round(float(p[0]) * 5), round(float(p[1]) * 5))
    ends = {}
    for i in want:
        P = links[i]['pts'][:, :2]
        for e in (0, 1):
            Q = P if e == 0 else P[::-1]
            d = np.hypot(*(Q - Q[0]).T)
            k = min(int(np.argmax(d > 8)) or len(Q) - 1, len(Q) - 1)
            ends.setdefault(key(Q[0]), []).append((i, e, (Q[k] - Q[0]) / max(d[k], 1e-6)))
    mate = {}
    for v in ends.values():
        c = []
        for a in range(len(v)):
            for b in range(a + 1, len(v)):
                p, q = links[v[a][0]], links[v[b][0]]
                turn = float(v[a][2] @ v[b][2])                    # (-1: straight on)
                if v[a][0] == v[b][0] or turn > -0.8 or p['one'] != q['one'] and p['name'] != q['name'] or (p['h'] == 'service') != (q['h'] == 'service') or p['foot'] != q['foot']:
                    continue
                c.append((turn - 0.5 * (p['name'] == q['name']) - 0.2 * (p['h'] == q['h']), a, b))
        used = set()
        for _, a, b in sorted(c):
            if a not in used and b not in used:
                used |= {a, b}
                mate[v[a][:2]], mate[v[b][:2]] = v[b][:2], v[a][:2]
    out, seen = [], set()
    for i in want:
        if i in seen:
            continue
        # back to the street's start, then all along it
        at, e, n = i, 0, 0
        while (at, e) in mate and n < 400:
            at2, e2 = mate[(at, e)]
            if at2 == i:
                break
            at, e, n = at2, 1 - e2, n + 1
        q, c = (at, e), []
        while q is not None and q[0] not in seen:
            seen.add(q[0])
            c.append((q[0], q[1] == 1))
            q = mate.get((q[0], 1 - q[1]))
        out.append(c)
    return out


def section(M, first, c, nb):
    """A street's cross sections, one after another: returns, height over the road's middle, brightness, low things over the road."""
    P = []
    for i, turned in c:
        S = np.array(M[first[i]:first[i + 1]])
        if turned:
            S = S[::-1, ::-1].copy()
            S[..., 2] *= -1
        P.append(S)
    S = np.concatenate(P)
    n = S[..., 0]
    t = (np.arange(nb) + 0.5) * DT - nb * DT / 2
    m = np.abs(t) < 1.6
    k = n[:, m].sum(1)
    hc = S[:, m, 1].sum(1) / np.maximum(k, 1)
    x = np.arange(len(hc))
    good = k > 5
    if good.sum() < 1:
        return None
    hc = np.interp(x, x[good], hc[good])
    slope = np.gradient(hc) / STEP if len(hc) > 1 else np.zeros(1)
    return n, S[..., 1] - n * hc[:, None] - slope[:, None] * S[..., 2], S[..., 3], S[..., 4], hc


def even(a, sig):
    """Evened along the street."""
    return ndimage.gaussian_filter1d(a, sig, axis=0, mode='nearest', truncate=2.5) if len(a) > 1 else a


def window(n, v, a, b):
    """The mean of bins a to b past each border between two bins, and how many returns it is out of."""
    c0, c1 = (np.concatenate([np.zeros((len(n), 1)), np.cumsum(q, 1)], 1) for q in (n, v))
    e = np.arange(n.shape[1] + 1)
    i, j = np.clip(e + a, 0, n.shape[1]), np.clip(e + b, 0, n.shape[1])
    k = c0[:, j] - c0[:, i]
    return np.where(k > 0.8, (c1[:, j] - c1[:, i]) / np.maximum(k, 1e-6), np.nan), k


def path(U, bend, most):
    """The way through all cross sections that scores best: U a score a row and a place; `bend` what a step aside costs a bin, `most` at the most."""
    m, k = U.shape
    d = np.abs(np.arange(k)[:, None] - np.arange(k)[None])
    J = np.minimum(d * bend, most)
    A = U[0].copy()
    back = np.zeros((m, k), 'int16')
    for r in range(1, m):
        Q = A[None] - J
        back[r] = Q.argmax(1)
        A = Q[np.arange(k), back[r]] + U[r]
    o = np.zeros(m, int)
    o[-1] = A.argmax()
    for r in range(m - 1, 0, -1):
        o[r - 1] = back[r, o[r]]
    return o


def side(n, z, b, half, spread, reach):
    """One side of a street, its bins counted outward from the middle line: the edge at each cross section (m), the kerb's height, how sure (0, 1, 2)."""
    I, kI = window(n, z, -5, -1)
    O, kO = window(n, z, 1, 5)
    noise = 0.035 * np.sqrt(1 / np.maximum(kI, 1) + 1 / np.maximum(kO, 1))
    up = np.nan_to_num(O - I)
    # (a slope is no kerb: what the ground does over the next metre each way is taken off)
    I2, _ = window(n, z, -10, -5)
    O2, _ = window(n, z, 5, 10)
    lean = np.nan_to_num(np.clip(np.fmax(np.fmax(I - I2, O2 - O), 0), 0, 0.2)) * 0.8
    K = np.clip((up - lean - 0.02 - noise) / 0.018, 0, 6) * (np.minimum(kI, kO) > 2)
    # brightness, with the painted lines taken out
    g = np.where(n > 0.4, b / np.maximum(n, 1e-6), np.nan)
    g = med5(g)
    ng = np.isfinite(g).astype(float)
    gi, ki = window(ng, np.nan_to_num(g), -6, -1)
    go, ko = window(ng, np.nan_to_num(g), 1, 6)
    dg = np.nan_to_num(go - gi)
    mid = np.nanmedian(g[:, 2:12]) if np.isfinite(g[:, 2:12]).any() else 45.0
    B = np.clip(np.abs(dg) / 7.0 - 0.5, 0, 3) * np.where(dg > 0, 1.0, 0.6) * (np.minimum(ki, ko) > 1.5)
    e = np.arange(n.shape[1] + 1) * DT
    lo, hi = int(round(0.8 / DT)), int(round(reach / DT))
    # a kerb nearer in is the street's: one gone past costs what it is worth
    past = np.maximum.accumulate(np.concatenate([np.zeros((len(K), 4)), K[:, :-4]], 1) * (e >= 0.8 + 4 * DT - 1e-6), 1)
    pastb = np.maximum.accumulate(np.concatenate([np.zeros((len(K), 6)), B[:, :-6]], 1), 1)
    U = K + 0.8 * B - 0.8 * past - 0.35 * pastb - np.minimum(((e[None] - half[:, None]) / spread[:, None]) ** 2, 5.0)
    U = U[:, lo:hi]
    o = path(U, 0.55, 5.0) + lo
    r = np.arange(len(o))
    near = lambda A: np.max(np.stack([A[r, np.clip(o + q, 0, A.shape[1] - 1)] for q in (-1, 0, 1)]), 0)
    k, bb = near(K), near(B)
    height = near(np.nan_to_num(up - lean))
    sure = np.where(k > 1.0, 2, np.where(bb > 0.6, 1, 0))
    return o * DT, np.where(sure == 2, height, 0.0), sure


def med5(g):
    """The middle one of five bins, over what holes there are."""
    p = np.pad(g, ((0, 0), (2, 2)), constant_values=np.nan)
    s = np.sort(np.stack([p[:, q:q + g.shape[1]] for q in range(5)]), 0)          # (holes last)
    k = np.isfinite(s).sum(0)
    i = np.clip((k - 1) // 2, 0, 4)
    return np.where(k > 0, np.take_along_axis(s, i[None], 0)[0], np.nan)


def smooth(v, w, sig=1.2):
    """Evened along the street, what is surer counting for more."""
    if len(v) < 3:
        return v
    # (first the odd one out)
    m = ndimage.median_filter(v, 3, mode='nearest')
    a = ndimage.gaussian_filter1d(m * w, sig, mode='nearest') / ndimage.gaussian_filter1d(w, sig, mode='nearest')
    return np.where(np.abs(a - m) < 0.5, a, m)                                     # (a step in the street's width stays a step)


def fit(links, c, M, first, nb):
    q = section(M, first, c, nb)
    if q is None:
        return None
    n, z, b, low, hc = q
    n, z, b = even(n, 1.3), even(z, 1.3), even(b, 1.3)
    half = np.concatenate([np.full(first[i + 1] - first[i], links[i]['w'] / 2) for i, _ in c])
    spread = np.concatenate([np.full(first[i + 1] - first[i], 2.2 if links[i]['h'] != 'service' else 1.5) for i, _ in c])
    reach = 15.0 if any(links[i]['cls'] <= 4 for i, _ in c) else 11.0 if links[c[0][0]]['h'] != 'service' else 8.0
    h = nb // 2
    # (bin 0 is the far left... the rows run from -reach to +reach to the left of the line)
    L = side(n[:, h:], z[:, h:], b[:, h:], half, spread, reach)
    R = side(n[:, :h][:, ::-1], z[:, :h][:, ::-1], b[:, :h][:, ::-1], half, spread, reach)
    out = []
    for e, k, s in (L, R):
        w = np.array([0.15, 0.6, 1.0])[s]
        e = smooth(e, w)
        if len(e) > 8:                                             # (a street no kerb is seen of does not swell for a few metres: a drive's mouth, a worn verge)
            e = np.where(s < 2, np.minimum(e, ndimage.median_filter(e, 13, mode='nearest') + 0.3), e)
        out += [e, k, s]
    return out


VB = 0.4                                                    # m, a bin of the photo's cross sections


def green(P, N, first, want):
    """How green the air photo is across every road, a byte a bin of VB metres (128: neither), from its infrared at a metre and its colour at 0.25 m; 0 where there is no photo."""
    f = C.work('veg.npy')
    if os.path.exists(f) and '--photo' not in sys.argv:                  # (made once: again with --photo, or after --read)
        return np.load(f, mmap_mode='r')
    import warnings
    warnings.filterwarnings('ignore')
    import photo
    nb = int(round(2 * REACH / VB))
    out = np.zeros((len(P), nb), 'uint8')
    off = (np.arange(nb) + 0.5) * VB - REACH
    side = 1000
    cell = np.floor(P / side).astype(int)
    for c in np.unique(cell, axis=0):
        x0, z0 = c * side - 20
        n = side + 40
        rgb = photo.crop('rgb', x0, z0, x0 + n, z0 + n, n * 2).astype('float32')
        cir = photo.crop('cir', x0, z0, x0 + n, z0 + n, n).astype('float32')
        if not rgb.any() and not cir.any():
            continue
        ex = (2 * rgb[..., 1] - rgb[..., 0] - rgb[..., 2]) / (rgb.sum(2) + 24)
        nd = (cir[..., 0] - cir[..., 1]) / (cir[..., 0] + cir[..., 1] + 8)
        k = np.flatnonzero((cell == c).all(1) & (N != 0).any(1))
        a = np.zeros((len(k), nb), 'float32')
        for al in (-1.3, 0, 1.3):
            q = P[k] + np.c_[-N[k, 1], N[k, 0]] * al - [x0, z0]
            X, Z = q[:, :1] + N[k, :1] * off, q[:, 1:] + N[k, 1:] * off
            j, i = (X * 2).astype(int).clip(0, 2 * n - 1), (Z * 2).astype(int).clip(0, 2 * n - 1)
            u = ex[i, j]
            v = nd[(i // 2).clip(0, n - 1), (j // 2).clip(0, n - 1)]
            a += np.clip((v - 0.07) * 5, -1, 1) * 0.6 + np.clip((u - 0.035) * 14, -1, 1) * 0.4
        out[k] = np.clip(128 + a / 3 * 126, 1, 255)
    if not any(a.count(',') == 3 for a in sys.argv):
        np.save(f, out)
    return out


def hard(v, n, b, e, wall, sure):
    """The paved strip beside a street on one side: from and to which metre past the edge (0, 0: none told), and how paved the ground looks there.
    Read off the photo's green and, where a crown hides the ground, off how bright the scan's returns are against the road's (grass throws back twice as much)."""
    m = len(e)
    d = np.arange(0.2, 8.0, 0.2) + 0.1                           # (past the edge)
    r = np.arange(m)[:, None]
    t = e[:, None] + d[None]
    j = (t / VB).astype(int)
    V = np.where(j < v.shape[1], v[r, np.minimum(j, v.shape[1] - 1)], 0).astype(float)
    V = np.where(V > 0, (128 - V) / 127, 0)                       # (1 paved, -1 green)
    g = np.where(n > 0.4, b / np.maximum(n, 1e-6), np.nan)
    j = np.minimum((t / DT).astype(int), g.shape[1] - 1)
    E = (np.arange(g.shape[1]) + 0.5) * DT
    with np.errstate(all='ignore'):
        road = np.nanmedian(np.where((E > 0.4) & (E < e[:, None] - 0.6), g, np.nan), 1)
    road = np.where(np.isfinite(road), road, 45)
    ratio = np.nan_to_num(g[r, j] / np.maximum(road, 8)[:, None], nan=1.5)
    I = np.clip((1.62 - ratio) / 0.35, -1, 1) * (t < REACH - 0.3) * (n[r, j] > 0.4)
    H = np.where(np.abs(V) > 0.55, V + 0.35 * I, 0.5 * V + 0.7 * I)
    H = np.where(d[None] > (wall - e)[:, None] - 0.1, 0, H)
    H = even(np.clip(H, -1, 1), 2.5)
    # the strip that has most of the paved ground and least of the green
    c = np.concatenate([np.zeros((m, 1)), np.cumsum(H - 0.12, 1)], 1) * 0.2
    k = len(d) + 1
    best, ab = np.full(m, 0.0), np.zeros((m, 2))
    for a in range(0, 23):                                       # (it begins at the kerb or up to 4.4 m from it)
        z = np.arange(a + 5, k)
        s = c[:, z] - c[:, [a]] - (0.12 if a else 0.0) - 0.02 * a
        q = s.argmax(1)
        w = s[np.arange(m), q]
        up = w > best + 0.02
        best = np.where(up, w, best)
        ab[up] = np.c_[np.full(m, a), z[q]][up] * 0.2
    on = best > 0.35
    wide = np.where(ab[:, 1] > np.minimum(wall - e, 9) - 0.7, np.minimum(wall - e, 9), ab[:, 1] + 0.1)
    return np.where(on, ab[:, 0], 0), np.where(on, wide, 0), best


# ------------------------------------------------------------------ all of them
def job(k):
    """One street: for each of its links the rows l, r, kl, kr, al, ar, wl, wr, ql, qr (moved() turns them into the file's)."""
    c = CH[k]
    nb = int(round(2 * REACH / DT))
    q = section(G.M, G.first, c, nb)
    if q is None:
        return k, None
    f = fit(G.links, c, G.M, G.first, nb)
    n, z, b, low, hc = q
    n, b = even(n, 1.3), even(b, 1.3)
    h = nb // 2
    w = [np.concatenate([G.wall[j][G.first[i]:G.first[i + 1]][::-1 if t else 1] if not t else G.wall[1 - j][G.first[i]:G.first[i + 1]][::-1] for i, t in c]) for j in (0, 1)]
    v = np.concatenate([G.veg[G.first[i]:G.first[i + 1]][::-1, ::-1] if t else G.veg[G.first[i]:G.first[i + 1]] for i, t in c])
    hv = v.shape[1] // 2
    al, wl, bl = hard(v[:, hv:], n[:, h:], b[:, h:], f[0], w[0], f[2])
    ar, wr, br = hard(v[:, :hv][:, ::-1], n[:, :h][:, ::-1], b[:, :h][:, ::-1], f[3], w[1], f[5])
    A = np.c_[f[0], f[3], f[1], f[4], al, ar, wl, wr, f[2], f[5]].astype('float32')
    out, at = {}, 0
    for i, t in c:
        m = G.first[i + 1] - G.first[i]
        B = A[at:at + m]
        at += m
        out[i] = B[::-1][:, [1, 0, 3, 2, 5, 4, 7, 6, 9, 8]] if t else B
    return k, out


def footjob(k):
    """One footway's middle and width: (its links' rows: how far left its middle is, its width, how sure)."""
    c = CH[k]
    nb = int(round(2 * FREACH / DT))
    q = section(G.M, G.first, c, nb)
    if q is None:
        return k, None
    n, z, b, low, hc = q
    n, z, b = even(n, 2.0), even(z, 2.0), even(b, 2.0)
    g = med3(np.where(n > 0.4, b / np.maximum(n, 1e-6), np.nan))
    ng = np.isfinite(g).astype(float)
    h = nb // 2
    half = np.concatenate([np.full(G.first[i + 1] - G.first[i], np.clip(G.links[i]['w'] / 2, 0.8, 1.6)) for i, _ in c])
    e = []
    for sg in (1, -1):
        y, w, zz = ((a[:, h:] if sg > 0 else a[:, :h][:, ::-1]) for a in (np.nan_to_num(g) * ng, ng, z))
        nn = n[:, h:] if sg > 0 else n[:, :h][:, ::-1]
        gi, ki = window(w, y, -4, -1)
        go, ko = window(w, y, 1, 4)
        si, _ = window(nn, zz, -4, -1)
        so, _ = window(nn, zz, 1, 4)
        B = np.clip(np.abs(np.nan_to_num(go - gi)) / 6.0 - 0.5, 0, 3) * (np.minimum(ki, ko) > 1) + np.clip(np.abs(np.nan_to_num(so - si)) / 0.03 - 1, 0, 2)
        E = np.arange(h + 1) * DT
        past = np.maximum.accumulate(np.concatenate([np.zeros((len(B), 4)), B[:, :-4]], 1), 1)
        U = B - 0.5 * past - np.minimum(((E[None] - half[:, None]) / 0.9) ** 2, 5)
        U[:, E < 0.3] = -9
        U[:, E > 3.6] = -9
        o = path(U, 0.6, 3.0)
        r = np.arange(len(o))
        sure = np.max(np.stack([B[r, np.clip(o + q, 0, h)] for q in (-1, 0, 1)]), 0)
        e.append((smooth(o * DT, 0.2 + np.minimum(sure, 2), 2.0), sure))
    A = np.c_[(e[0][0] - e[1][0]) / 2, np.clip(e[0][0] + e[1][0], 1.0, 6.0), np.minimum(e[0][1], e[1][1])]
    out, at = {}, 0
    for i, t in c:
        m = G.first[i + 1] - G.first[i]
        B = A[at:at + m]
        at += m
        out[i] = B[::-1] * [-1, 1, 1] if t else B
    return k, out


def med3(g):
    p = np.pad(g, ((0, 0), (1, 1)), constant_values=np.nan)
    s = np.sort(np.stack([p[:, q:q + g.shape[1]] for q in range(3)]), 0)
    k = np.isfinite(s).sum(0)
    return np.where(k > 0, np.take_along_axis(s, np.clip((k - 1) // 2, 0, 2)[None], 0)[0], np.nan)


class G:
    pass


def places(links, first, want):
    """Where each cross section stands and which way is left there."""
    P, N = np.zeros((first[-1], 2)), np.zeros((first[-1], 2))
    for i in want:
        _, p, n, k, m = rows(links[i]['pts'][:, :2])
        c = np.maximum(np.bincount(k, minlength=m), 1)
        P[first[i]:first[i + 1]] = np.c_[np.bincount(k, p[:, 0], m), np.bincount(k, p[:, 1], m)] / c[:, None]
        v = np.c_[np.bincount(k, n[:, 0], m), np.bincount(k, n[:, 1], m)]
        N[first[i]:first[i + 1]] = v / np.maximum(np.hypot(*v.T), 1e-9)[:, None]
    return P, N


def houses():
    """The outlines of the houses that stand in a street's way: none under the ground, no roof on posts, no booth."""
    f = C.work('houses.pkl')                                       # (houses0.py's list, once there is one; before that the land register's)
    if os.path.exists(f):
        H = [h['g'] for h in pickle.load(open(f, 'rb')) if not h.get('open')]
    else:
        H = [h['g'] for h in pickle.load(open(C.work('register.pkl'), 'rb')) if not (h['n'] < 1 and any(w in h['name'].lower() for w in ('pagrab', 'tunel', 'bunkur', 'patvertn', 'pazem')) or 'nojume' in h['name'].lower())]
    H = np.array([g if shapely.is_valid(g) else shapely.make_valid(g) for g in H] + [None], object)[:-1]
    return H[shapely.area(H) > 12]


def walls(P, N, reach):
    """How far the first house wall stands to the left and to the right of each place (inf: none)."""
    H = houses()
    T = shapely.STRtree(H)
    out = []
    for sg in (1, -1):
        w = np.full(len(P), np.inf)
        for a in range(0, len(P), 100000):
            p, n = P[a:a + 100000], N[a:a + 100000] * sg
            ray = shapely.linestrings(np.stack([p, p + n * reach], 1))
            i, j = T.query(ray, predicate='intersects')
            if len(i):
                np.minimum.at(w, a + i, shapely.distance(shapely.points(p[i]), shapely.intersection(ray[i], H[j])))
        out.append(w)
    return out


def moved(links, R, P, N, first, drive):
    """The middle lines moved between the edges: at a junction to the one place that suits all its streets best, back to each street's own over some metres."""
    key = lambda p: (round(float(p[0]) * 5), round(float(p[1]) * 5))
    node = {}
    for i in drive:
        r = links[i]
        for j, p in enumerate(r['pts'][:, :2]):
            node.setdefault(key(p), []).append((i, j))
    node = {k: v for k, v in node.items() if len(v) > 1 or v[0][1] in (0, len(links[v[0][0]]['pts']) - 1)}
    own = {}                                                       # a link's own points: how far along, the offset wanted there, which way is left
    for i in drive:
        p = links[i]['pts'][:, :2]
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        if i in R:
            m = first[i + 1] - first[i]
            s = (np.arange(m) + 0.5) * d[-1] / m
            o = (R[i][:, 0] - R[i][:, 1]) / 2
            sure = np.minimum(R[i][:, 8], R[i][:, 9])
            v = np.interp(d, s, o)
            n = N[first[i]:first[i + 1]]
            n = np.c_[np.interp(d, s, n[:, 0]), np.interp(d, s, n[:, 1])]
            n /= np.maximum(np.hypot(*n.T), 1e-9)[:, None]
            own[i] = d, v, n, np.interp(d, s, sure)
    D = {}
    for k, v in node.items():
        A, b, w = [], [], []
        for i, j in v:
            if i in own:
                d, o, n, q = own[i]
                A.append(n[j]); b.append(o[j]); w.append((0.3 + q[j]) * (2 if 0 < j < len(d) - 1 else 1) * (0.3 if links[i]['h'] == 'service' else 1))
        if not A:
            D[k] = np.zeros(2)
            continue
        A, b, w = np.array(A), np.array(b), np.array(w)
        x = np.linalg.solve((A * w[:, None]).T @ A + 0.15 * np.eye(2), (A * w[:, None]).T @ b)
        D[k] = x * min(1.0, 3.0 / max(np.hypot(*x), 1e-9))
    out = [None] * len(links)
    for i in drive:
        p = links[i]['pts'][:, :2]
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        at = [(d[j], key(q)) for j, q in enumerate(p) if key(q) in D]
        ns, nv = np.array([a for a, _ in at]), np.array([D[k] for _, k in at])
        if i in own:
            m = first[i + 1] - first[i]
            s = (np.arange(m) + 0.5) * d[-1] / m
            s2 = np.unique(np.r_[0, d, s, d[-1]].round(2))
            pp = np.c_[np.interp(s2, d, p[:, 0]), np.interp(s2, d, p[:, 1])]
            n = N[first[i]:first[i + 1]]
            n = np.c_[np.interp(s2, s, n[:, 0]), np.interp(s2, s, n[:, 1])]
            n /= np.maximum(np.hypot(*n.T), 1e-9)[:, None]
            f = lambda c: np.interp(s2, s, R[i][:, c])
            near = lambda c: R[i][np.clip(np.searchsorted(s, s2 - 2.0), 0, m - 1), c]
            l, r = f(0), f(1)
            o = n * ((l - r) / 2)[:, None]
            if len(ns):
                # what each junction asks beyond it, dying away over 14 m (or half way to the next one)
                res = nv - np.c_[np.interp(ns, s2, o[:, 0]), np.interp(ns, s2, o[:, 1])]
                gap = np.diff(np.r_[-1e3, ns, 1e3])
                a = np.minimum(14.0, np.where(gap > 900, 14.0, gap))
                for q in range(len(ns)):
                    k = np.where(s2 < ns[q], 1 - (ns[q] - s2) / max(a[q], 0.1), 1 - (s2 - ns[q]) / max(a[q + 1], 0.1))
                    o = o + res[q] * np.clip(k, 0, 1)[:, None]
            c = (o * n).sum(1)
            S = np.c_[pp + o, l - c, r + c, near(2), near(3), f(4), f(5), near(6), near(7), near(8), near(9)]
            S[:, 2:4] = np.maximum(S[:, 2:4], 0.6)
            k = np.searchsorted(s2, d.round(2)).clip(0, len(s2) - 1)
            keep = np.unique(np.r_[k, np.searchsorted(s2, s.round(2)).clip(0, len(s2) - 1)])
            out[i] = dict(pts=S[k, :2], l=S[k, 2], r=S[k, 3], kl=S[k, 4], kr=S[k, 5], al=S[k, 6], ar=S[k, 7], wl=S[k, 8], wr=S[k, 9], s=s2[keep], S=S[keep].astype('float32'))
        elif len(ns):
            o = np.c_[np.interp(d, ns, nv[:, 0]), np.interp(d, ns, nv[:, 1])]
            out[i] = dict(pts=p + o)
    return out


def main():
    global CH
    t0 = time.time()
    links = pickle.load(open(LINKS, 'rb'))
    q = np.load(C.work('lines.npz'))
    G.links, G.first, G.M = links, q['first'], np.load(C.work('sums.bin'), mmap_mode='r')
    b = [float(v) for a in sys.argv[1:] if a.count(',') == 3 for v in a.split(',')]      # (a trial: x0,z0,x1,z1)
    to = PART if b else OUT
    inside = lambda r: not b or bool(((r['pts'][:, :2] > b[:2]) & (r['pts'][:, :2] < b[2:])).all(1).any())
    want = [i for i, r in enumerate(links) if is_drive(r) and inside(r)]
    P, N = places(links, G.first, want)
    G.wall = walls(P, N, REACH)
    G.veg = green(P, N, G.first, want)
    print('walls', round(time.time() - t0), 's', flush=True)
    CH = chains(links, want)
    R = {}
    for k, o in spread(job, range(len(CH)), 64):
        R.update(o or {})
    print(len(R), 'links in', len(CH), 'streets', round(time.time() - t0), 's', flush=True)
    drive = [i for i, r in enumerate(links) if not r['foot'] and r['h'] != 'track' and r['lvl'] >= 0 and inside(r)]
    out = moved(links, R, P, N, G.first, drive)
    ends(links, out, drive)
    print('lines moved', round(time.time() - t0), 's', flush=True)
    # the footways
    q = np.load(C.work('foot.npz'))
    G.first, G.M = q['first'], np.load(C.work('foot.bin'), mmap_mode='r')
    want = [i for i, r in enumerate(links) if is_foot(r) and inside(r)]
    CH = chains(links, want)
    F = {}
    for k, o in spread(footjob, range(len(CH)), 64):
        F.update(o or {})
    foot = {}
    PF, NF = places(links, G.first, want)
    for i, A in F.items():
        p, a, b = links[i]['pts'][:, :2], G.first[i], G.first[i + 1]
        sure = float(np.median(A[:, 2]))
        w = float(np.median(A[:, 1])) if sure > 0.7 else 0.0
        if b - a < 2 or sure <= 0.7:
            foot[i] = p, w, sure
            continue
        foot[i] = np.r_[p[:1], PF[a:b] + NF[a:b] * A[:, :1], p[-1:]], w, sure
    pickle.dump(dict(links=out, foot=foot), open(to + '.new', 'wb'), 5)
    os.replace(to + '.new', to)
    print(len(foot), 'footways', round(time.time() - t0), 's')
    told(links, out, foot)


def ends(links, out, drive):
    """A bridge is as wide as the streets at its ends (the scan's returns off it are not the ground's), from one evenly to the other."""
    key = lambda p: (round(float(p[0]) * 5), round(float(p[1]) * 5))
    at = {}
    for i in drive:
        o = out[i]
        if o is not None and 'S' in o:
            for e in (0, -1):
                at.setdefault(key(links[i]['pts'][e]), []).append((i, o['l'][e] + o['r'][e], links[i]))
    for i in drive:
        o, r = out[i], links[i]
        if o is None or 'S' in o:
            continue
        w = []
        for e in (0, -1):
            v = [q for j, q, s in at.get(key(r['pts'][e]), []) if s['name'] == r['name'] and s['h'] == r['h'] and abs(q - r['w']) < 5]
            w.append(np.median(v) if v else np.nan)
        w = np.where(np.isfinite(w), w, np.nanmean(w) if np.isfinite(w).any() else r['w'])
        P = o['pts']
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        v = np.interp(d, [0, max(d[-1], 1e-3)], w) / 2
        z = np.zeros(len(P))
        o.update(l=v, r=v, kl=z, kr=z, al=z, ar=z, wl=z, wr=z)


def told(links, out, foot):
    """How much of it was seen, by kind of street."""
    print('kind             km   both edges seen  one  none | width measured 10 50 90, the map\'s 50 | middle moved by 50 90 | kerb 10 50 90 cm')
    by = {}
    for i, o in enumerate(out):
        if o is not None and 'S' in o:
            by.setdefault(links[i]['h'], []).append(i)
    for h, I in sorted(by.items(), key=lambda t: -len(t[1])):
        S = np.concatenate([out[i]['S'] for i in I])
        w0 = np.concatenate([np.full(len(out[i]['S']), links[i]['w']) for i in I])
        mv = np.concatenate([np.hypot(*(out[i]['pts'] - links[i]['pts'][:, :2]).T) for i in I])
        q = (S[:, 10:12] > 0).sum(1)
        k = S[:, 4:6][S[:, 10:12] == 2]
        m = q == 2
        w = (S[:, 2] + S[:, 3])[m]
        if m.sum() < 5 or len(k) < 5:
            continue
        print(f"{h:15s} {len(S) * 4 / 1000:6.0f}   {(q == 2).mean():.2f} {(q == 1).mean():.2f} {(q == 0).mean():.2f} |", np.percentile(w, [10, 50, 90]).round(1), round(float(np.median(w0[m])), 1), '|', np.percentile(mv, [50, 90]).round(2), '|', (np.percentile(k, [10, 50, 90]) * 100).round(0), f'{(S[:, 10:12] == 2).mean():.2f} of the sides')
    v = np.array([(w, s) for _, w, s in foot.values()])
    print('footways', len(v), 'measured', round(float((v[:, 1] > 0.7).mean()), 2), 'widths', np.percentile(v[v[:, 1] > 0.7, 0], [10, 50, 90]).round(1) if len(v) else '')


@functools.lru_cache(6)
def sheet(e, n, kind):
    import cv2
    f = C.work('relief', '%d_%d_%s.png' % (e, n, kind))
    return cv2.imread(f, -1) if os.path.exists(f) else None


def relief(x, z, kind='h'):
    """The scan's ground (m; nan where no return came near) at places, off the pictures widths.py --read left; kind 'i': how bright."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    e, n = np.floor((x + C.E0) / 1000).astype(int), np.ceil((C.N0 - z) / 1000).astype(int) - 1
    out = np.full(x.shape, np.nan, 'float32')
    for t in np.unique(e * 10000 + n):
        a = sheet(t // 10000, t % 10000, kind)
        if a is None:
            continue
        k = e * 10000 + n == t
        c = ((x[k] + C.E0 - t // 10000 * 1000) * 4).astype(int).clip(0, 3999)
        r = ((z[k] - (C.N0 - (t % 10000 + 1) * 1000)) * 4).astype(int).clip(0, 3999)
        v = a[r, c]
        out[k] = np.where(v > 0, v / 200.0 - 10 if kind == 'h' else v, np.nan)
    return out


def picture(x, z, half=100, px=5):
    """A picture of the scan's relief, lit from the north west and a little by how bright its returns are: the pixels (bgr), and what turns a place into one of them."""
    n = int(2 * half * px)
    v = (np.arange(n) + 0.5) / px - half
    X, Z = np.meshgrid(x + v, z + v)
    h = relief(X, Z)
    hole = ~np.isfinite(h)
    if hole.any() and not hole.all():
        j = ndimage.distance_transform_edt(hole, return_distances=False, return_indices=True)
        h = h[tuple(j)]
    gz, gx = np.gradient(ndimage.gaussian_filter(np.nan_to_num(h), 1.2), 1 / px)
    b = np.nan_to_num(relief(X, Z, 'i'), nan=30)
    a = np.clip(128 - (gx + gz) * 330 + (b - 60) * 0.5, 0, 255)
    a = np.where(ndimage.minimum_filter(hole, 5), a * 0.5, a).astype('uint8')
    return np.repeat(a[..., None], 3, 2).copy(), lambda p: np.round((np.asarray(p, float) - [x - half, z - half]) * px).astype(int)


def see(at):
    """The edges over the relief: green a kerb seen, orange a step in brightness, red the map's word; the paved strips' far edge blue."""
    import cv2
    links, W = pickle.load(open(LINKS, 'rb')), pickle.load(open(PART if '--part' in sys.argv else OUT, 'rb'))
    os.makedirs(C.work('see'), exist_ok=True)
    for x, z in at:
        img, px = picture(x, z)
        for i, o in enumerate(W['links']):
            if o is None or 'S' not in o or not (np.abs(o['pts'] - [x, z]).max(1) < 140).any():
                continue
            S = o['S'].astype(float)
            t = np.gradient(S[:, :2], axis=0)
            n = np.c_[t[:, 1], -t[:, 0]] / np.maximum(np.hypot(*t.T), 1e-9)[:, None]
            for sg, e, w, q in ((1, S[:, 2], S[:, 8], S[:, 10]), (-1, S[:, 3], S[:, 9], S[:, 11])):
                p, f = px(S[:, :2] + sg * n * e[:, None]), px(S[:, :2] + sg * n * (e + w)[:, None])
                for a in range(len(S) - 1):
                    cv2.line(img, p[a].tolist(), p[a + 1].tolist(), ((60, 60, 255), (0, 160, 255), (60, 230, 60))[int(min(q[a], q[a + 1]))], 1, cv2.LINE_AA)
                    if w[a] > 0 and w[a + 1] > 0:
                        cv2.line(img, f[a].tolist(), f[a + 1].tolist(), (255, 150, 60), 1, cv2.LINE_AA)
        cv2.imwrite(C.work('see', 'widths_%d_%d.png' % (x, z)), img)


CH = None


def try_out(names):
    links = pickle.load(open(LINKS, 'rb'))
    q = np.load(C.work('lines.npz'))
    M = np.load(C.work('sums.bin'), mmap_mode='r')
    return links, q['first'], M


if __name__ == '__main__':
    if '--read' in sys.argv:
        read_scan({tuple(int(v) for v in a.split('_')) for a in sys.argv if '_' in a and a[0].isdigit()})
    elif '--see' in sys.argv:
        see([tuple(float(v) for v in a.split(',')) for a in sys.argv if ',' in a])
    else:
        main()
