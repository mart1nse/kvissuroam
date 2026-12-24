"""Every bridge's roadway at its own height and as wide as it is, where bridges lie over one another.

    python3 -I tools/riga/spans.py         (a minute, 0.6 GB; after ground.py: the laser scan's returns over the bridges -> work/spans.pkl, which ends.py takes up)

tools/hel/deckscan.py takes the highest slab over a bridge's whole breadth for the bridge: right for Helsinki's, but at Dienvidu tilts, Slavu tilts and Zemgala gatve's
two viaducts a ramp runs under or close beside the next deck, and got that one's height for some of its way: 7 m up within 60 m and down again, through the other roadway.
Here a bridge is gone along its own line (the street's, not the slab's middle), and of all the layers that the scan has within 1.3 m of it the ones are taken that make
the evenest way from end to end (as through.py picks a street's way over the decks). From that line it goes to both sides for as long as there is something level beside it.
"""
import glob
import os
import pickle
import sys

import numpy as np
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import young  # noqa: E402

BACK, FAR = 25, 17.0                                       # (so many stations of 2 m under something else, where the scan does not see it)


def layers(y):
    """The tight layers among some returns: their heights."""
    if len(y) < 3:
        return []
    y = np.sort(y)
    n = np.searchsorted(y, y + 0.22) - np.arange(len(y))
    out = []
    left = np.ones(len(y), bool)
    while True:
        k = int(np.argmax(np.where(left, n, 0)))
        if not left[k] or n[k] < max(3, 0.1 * n.max()):
            return sorted(out)
        m = float(np.median(y[k:k + n[k]]))
        out.append(m)
        left &= np.abs(y - m) > 0.75


def even(cand, ends):
    """Of each station's heights the one on the evenest way; NaN where there is none. ends: the ground's height at an end that comes down to it, or None."""
    n, K = len(cand), max([len(c) for c in cand] + [1])
    H, B = np.full((n, K), 1e6), np.full((n, K), 1e9)
    for i, c in enumerate(cand):
        H[i, :len(c)] = [q[0] for q in c]
    own = np.full((n, K), 1e9)
    for i, c in enumerate(cand):
        own[i, :len(c)] = [q[1] for q in c]
    came = np.zeros((n, K, 2), int) - 1
    skip = 0.3
    for i in range(n):
        first = own[i] + skip * i + (0 if ends[0] is None else 0.5 * np.maximum(0, np.abs(H[i] - ends[0]) - 0.2 - 0.17 * i))
        B[i] = first
        a = max(0, i - BACK)
        if i > a:
            g = np.arange(i - a, 0, -1)[:, None, None]
            c = B[a:i, :, None] + 5.0 * np.maximum(0, np.abs(H[a:i, :, None] - H[i][None, None]) - 0.15 * g - 0.03) + 0.4 * np.abs(H[a:i, :, None] - H[i][None, None]) + skip * (g - 1)
            c = c.reshape(-1, K)
            m = c.argmin(0)
            v = c[m, np.arange(K)] + own[i]
            b = v < first
            B[i] = np.where(b, v, first)
            came[i, :, 0], came[i, :, 1] = np.where(b, a + m // K, -1), np.where(b, m % K, 0)
    last = B + skip * np.arange(n - 1, -1, -1)[:, None] + (0 if ends[1] is None else 0.5 * np.maximum(0, np.abs(H - ends[1]) - 0.2 - 0.17 * np.arange(n - 1, -1, -1)[:, None]))
    i, k = np.unravel_index(int(np.argmin(np.where(H < 1e5, last, 1e9))), last.shape)
    out = np.full(n, np.nan)
    while i >= 0 and H[i, k] < 1e5:
        out[i] = H[i, k]
        i, k = came[i, k]
    return out


def side(prof, y0, sg, c0):
    """How far a roadway goes on level to one side, over a barrier of up to 2 m too, and the heights on that way: prof[bin] the returns' heights there (0.5 m bins from -FAR)."""
    at, miss, got, reach = y0, 0, [y0], 0.25
    for j in range(1, int(FAR / 0.5)):
        v = prof[c0 + sg * j] if 0 <= c0 + sg * j < len(prof) else ()
        if len(v) and np.abs(v - at).min() < 0.27:
            at, reach, miss = float(np.median(v[np.abs(v - at) < 0.3])), 0.5 * j + 0.25, 0
            got.append(at)
        else:
            miss += 1
            if miss > 4:
                break
    return reach, got


def straight(p, t):
    """A long bridge's last steps where its street already turns off into the next one (Akmens tilts' left bank): straight on, or its slab turned with it and left a
    corner of the roadway open."""
    p, t = p.copy(), t.copy()
    if len(p) < 30:
        return p, t
    for q, w, sg in ((p, t, -1), (p[::-1], t[::-1], 1)):   # (views: the second from the other end)
        u = q[3, :2] - q[6, :2]
        u /= np.hypot(*u)
        v = q[0, :2] - q[1, :2]
        if v @ u < 0.98 * np.hypot(*v):
            for i in (2, 1, 0):
                q[i, :2] = q[3, :2] + u * 2.0 * (3 - i)
                w[i] = u * sg
    return p, t


def shared(out):
    """Two streets side by side at one height: the line half way between them is where the one's bridge ends and the other's begins."""
    use = [o for o in out if o is not None and not o['foot']]
    P, N = np.concatenate([o['pts'] for o in use]), np.concatenate([o['n'] for o in use])
    who = np.concatenate([np.full(len(o['pts']), k) for k, o in enumerate(use)])
    from scipy.spatial import cKDTree
    T = cKDTree(P[:, :2])
    for k, o in enumerate(use):
        n, met = o['n'], {'l': [], 'r': []}
        for i, p in enumerate(o['pts']):
            j = np.array(T.query_ball_point(p[:2], 2 * FAR))
            j = j[(who[j] != k) & (np.abs(N[j] @ n[i]) > 0.8)]      # (not a way that comes out onto the bridge from the side: Eksporta iela)
            if not len(j):
                continue
            q = P[j]
            a, c = (q[:, :2] - p[:2]) @ np.array([n[i, 1], -n[i, 0]]), (q[:, :2] - p[:2]) @ n[i]
            m = (np.abs(a) < 1.3) & (np.abs(q[:, 2] - p[2]) < 0.8)
            for key, sg in (('l', 1), ('r', -1)):
                e = c[m] * sg
                e = e[e > 0.3]
                if len(e):
                    o[key][i] = min(o[key][i], e.min() / 2 + 0.12)
                    met[key].append(i)
        for key, at in met.items():                        # (the last steps, where the other has none beside it any more: no wider, or the slab's end swings out over the other's)
            for i in set(range(len(o['pts']))) - set(at) if at else ():
                j = min(at, key=lambda v: abs(v - i))
                if abs(i - j) <= 4:
                    o[key][i] = min(o[key][i], o[key][j])
    return out


def laid(decks, foot):
    """The bridges as hel's vectors.decks() has them (one a bridge of work/net.pkl, in its order) and which are footbridges: those that were read again with their own line,
    height and width, and the carriageways that had none of their own."""
    f = C.work('spans.pkl')
    if not os.path.exists(f):
        print('no spans.pkl: the bridges have the scan\'s highest slab')
        return decks, foot
    S = pickle.load(open(f, 'rb'))
    if len(S) < len(decks) or any(o is not None and (o['first'] is None or np.hypot(*(np.array(d['pts'][0][:2]) - o['first'])) > 0.1) for d, o in zip(decks, S)):
        raise SystemExit('spans.pkl is of another bake: python3 -I tools/riga/spans.py')
    out = []
    for k, o in enumerate(S):
        d = decks[k] if k < len(decks) else None
        if o is None:
            out += [d] if d else []
            continue
        P, W = o['pts'].copy(), (o['l'] + o['r']) / 2
        P[:, :2] += o['n'] * ((o['l'] - o['r']) / 2)[:, None]
        if d is None:                                      # (over water as the bridge beside it is)
            m = P[len(P) // 2, :2]
            w = min((q for q in decks[:len(foot)]), key=lambda q: min(np.hypot(p[0] - m[0], p[1] - m[1]) for p in q['pts']))
            d = {'k': 1, 'n': o['name'] or w['n'], 'b': 'girder', **({'w': 1} if w.get('w') else {'land': 1})}
        out.append({**{k: v for k, v in d.items() if k not in ('ws', 'fw')}, 'hw': float(np.median(W)), 'ws': W.tolist(), 'pts': [[*p, p[2]] for p in P.tolist()], 'rs': [3] * len(P)})
    return cut(out, [*foot, *[False] * (len(out) - len(foot))])


def cut(decks, foot):
    """Two carriageways that come together at a bridge's end are one chain of streets to tools/hel/ground.py, there and back: a bridge each (Zemgala gatve)."""
    out, foot_ = [], []
    for d, f in zip(decks, foot):
        P = np.array([p[:2] for p in d['pts']])
        E = np.diff(P, axis=0)
        back = np.flatnonzero((E[1:] * E[:-1]).sum(1) < 0) + 1 if len(E) > 1 else []
        if f or not len(back):
            out.append(d)
            foot_.append(f)
            continue
        new = any(np.hypot(*(P - n).T).min() < 12 for n in young.NEW)
        for a, b in zip([0, *(back + 1)], [*(back + 1), len(P)]):
            if b - a > 1 and np.hypot(*np.diff(P[a:b], axis=0).T).sum() > 20:
                out.append({**d, **{k: d[k][a:b] for k in ('pts', 'ws', 'rs') if d.get(k)}, **({'new': 1} if new else {})})
                foot_.append(f)
    return out, foot_


def main():
    from scipy.spatial import cKDTree
    hel = C.hel('ground')
    import ground as U
    net = pickle.load(open(C.work('net.pkl'), 'rb'))
    links = pickle.load(open(C.work('links.pkl'), 'rb'))
    G = U.Ground(np.load(C.work('ground.npy'), mmap_mode='r'))
    B = [r for r in links if r['lvl'] >= 1 and len(r['pts']) > 1]
    runs = [(*hel.along(pts, 2.0), B[ks[0]]) for ks, pts in hel.chains(B, lambda a, b: a['foot'] == b['foot'] and a['lvl'] == b['lvl'] and (a['foot'] or abs(a['w'] - b['w']) < 2.5))]
    R = np.load(max(glob.glob(C.work('deckpts-*.npy')), key=os.path.getmtime))
    T = cKDTree(R[:, :2])
    out, n, had = [], 0, set()
    todo = []

    def every():
        yield from net['decks']
        node = {tuple(np.round(r['pts'][e][:2] * 5).astype(int).tolist()) for r in links if r['lvl'] < 1 for e in (0, -1) if len(r['pts'])}
        for k, (s, p, t, r) in enumerate(runs):            # (the other carriageway, which tools/hel/ground.py takes for a part of its neighbour's bridge)
            if k not in had and not r['foot'] and s[-1] >= 6:
                yield {'pts': np.c_[p[:, :2], G.at(p[:, :2])], 'hw': np.full(len(p), r['w'] / 2), 'len': s[-1], 'foot': False, 'name': r['name'], 'joint': [tuple(np.round(p[e, :2] * 5).astype(int).tolist()) in node for e in (0, -1)], 'more': 1}

    for d in every():
        todo.append(d)
        P = d['pts']
        q = [(float(np.abs(np.hypot(*(p[:, :2] - P[:, :2]).T)).mean()), k) for k, (s, p, t, r) in enumerate(runs) if len(p) == len(P) and abs(s[-1] - d['len']) < 1.5 and bool(r['foot']) == bool(d['foot'])]
        if not q or min(q)[0] > 10:
            out.append(None)
            continue
        s, p, t, _ = runs[min(q)[1]]
        had.add(min(q)[1])
        p, t = straight(p, t)
        t = ndimage.gaussian_filter1d(t, 1.0, axis=0, mode='nearest') if len(t) > 5 else t
        t = t / np.maximum(np.hypot(*t.T), 1e-9)[:, None]
        nn = np.c_[-t[:, 1], t[:, 0]]
        g = G.at(p[:, :2])
        near = np.minimum(s if d['joint'][0] else s + 99, s[-1] - s if d['joint'][1] else s[-1] - s + 99)
        cand, prof = [], []
        for i in range(len(p)):
            k = T.query_ball_point(p[i, :2], FAR + 1 if not d['foot'] else 4.0)
            v = R[k][:, :2] - p[i, :2]
            a, c, y = v @ t[i], v @ nn[i], R[k][:, 2]
            m = np.abs(a) < 1.6
            c, y = c[m], y[m]
            b = np.floor((c + FAR) / 0.5).astype(int)
            o = np.argsort(b, kind='stable')
            b, y_ = b[o], y[o]
            e = np.searchsorted(b, np.arange(int(2 * FAR / 0.5) + 1))
            prof.append([y_[e[j]:e[j + 1]] for j in range(len(e) - 1)])
            for r in (1.3, 2.2):
                L = layers(y[np.abs(c) < r])
                if L:
                    break
            cand.append([(h, 0.0 if h > g[i] + 0.6 or near[i] < 25 else 0.2) for h in L])
        Y = even(cand, [float(g[e]) if d['joint'][k] else None for k, e in ((0, 0), (1, -1))])
        ok = np.isfinite(Y)
        if ok.mean() < 0.45 or ok.sum() < 3 or np.median((Y - g)[ok]) < 0.5 and s[-1] > 25:       # (not in the scan: newer than it)
            m = P[len(P) // 2]
            new = not d['foot'] and any(np.hypot(m[0] - x, m[1] - z) < 12 for x, z in young.NEW)                           # (its height: young.py)
            half = np.full(len(p), runs[min(q)[1]][3]['w'] / 2 + 0.5)
            out.append(dict(pts=np.c_[p[:, :2], g], l=half, r=half.copy(), n=nn, ok=0.0, was=P[:, 2].copy(), first=None if d.get('more') else P[0, :2].copy(), foot=False, name=d['name'], w=2 * float(half[0])) if new else None)
            continue
        lr = np.full((len(p), 2), np.nan)
        for i in np.flatnonzero(ok):
            c0 = int(FAR / 0.5)
            (lr[i, 0], a), (lr[i, 1], b) = side(prof[i], Y[i], 1, c0), side(prof[i], Y[i], -1, c0)
            Y[i] = float(np.median(a + b))
        x = np.arange(len(p))
        y = np.interp(x, x[ok], Y[ok])
        k = min(5, len(y) // 2 * 2 - 1)
        y = ndimage.gaussian_filter1d(ndimage.median_filter(y, max(k, 1), mode='nearest'), 1.2, mode='nearest')
        lr = np.stack([ndimage.gaussian_filter1d(ndimage.median_filter(np.interp(x, x[ok], lr[ok, j]), 9, mode='nearest'), 2.5, mode='nearest') for j in (0, 1)], 1)
        if len(p) > 200:                                   # (over the river: as wide as for most of it wherever the laser missed an edge for a hundred metres)
            most = ndimage.median_filter(lr, (151, 1), mode='nearest')
            lr = np.where((most - lr > 0.25) & (most - lr < 2.5), most, lr)
        out.append(dict(pts=np.c_[p[:, :2], y], l=lr[:, 0], r=lr[:, 1], n=nn, ok=float(ok.mean()), was=P[:, 2].copy(), first=None if d.get('more') else P[0, :2].copy(), foot=d['foot'], name=d['name'], w=2 * float(np.median(d['hw']))))
        n += 1
    shared(out)
    pickle.dump(out, open(C.work('spans.pkl'), 'wb'))
    print(n, 'of', len(net['decks']), 'bridges read again and', len(out) - len(net['decks']), 'carriageways')
    for i, o in enumerate(out):
        if o is not None and not o['foot']:
            e = o['pts'][:, 2] - o['was']
            print(i, o['name'], np.round(o['pts'][len(e) // 2, :2]).astype(int).tolist(), 'len', 2 * len(e), 'seen %.2f' % o['ok'], 'height moved %.2f .. %.2f' % (e.min(), e.max()), 'l %.1f r %.1f was %.1f' % (np.median(o['l']), np.median(o['r']), o['w']))
    for i, (o, d) in enumerate(zip(out, todo)):
        if o is None and not d['foot']:
            print(i, d['name'], 'NOT', 'MORE' if d.get('more') else '', np.round(d['pts'][len(d['pts']) // 2, :2]).astype(int).tolist(), round(d['len']))


if __name__ == '__main__':
    main()
