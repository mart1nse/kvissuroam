"""What the straightened walls (straight.py) show: each house's colours, and wall by wall its windows, glass doors and panels, as
rectangles on the wall. A photograph's light is made even by its own white walls, those in the sun and those in the shade apart; a
wall is `ok` where enough of it shows, no tree stands before it and it is not too dark to tell a window from it.

    python3 tools/tartu/slant/read.py $TT/slant/cells/0_0.pkl sheet.jpg      (the walls of a cell with what was read off each)"""

import datetime
import io
import math
import pickle
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from photos import E0, N0, T
from straight import PX

AT = T.transform(E0, N0)  # (the city's longitude and latitude)


def sun(name):
    """Which way the sun stood when a photograph was taken (its name has the clock's time, UTC+3, Tallinn's own flight's UTC), game frame."""
    if name[4] == '-':
        t = datetime.datetime(*[int(v) for v in name.split('_')[0].split('-')]) - datetime.timedelta(hours=3)
    else:
        t = datetime.datetime.strptime(name[:15], '%Y%m%d_%H%M%S')
    n = (t - datetime.datetime(2000, 1, 1, 12)).total_seconds() / 86400
    L = math.radians((280.46 + 0.9856474 * n) % 360)
    g = math.radians((357.528 + 0.9856003 * n) % 360)
    lam = L + math.radians(1.915) * math.sin(g) + math.radians(0.02) * math.sin(2 * g)
    ep = math.radians(23.439)
    ra = math.atan2(math.cos(ep) * math.sin(lam), math.cos(lam))
    de = math.asin(math.sin(ep) * math.sin(lam))
    gm = (18.697374558 + 24.06570982441908 * n) % 24
    lon, la = AT[0], math.radians(AT[1])
    H = math.radians(gm * 15 + lon) - ra
    alt = math.asin(math.sin(la) * math.sin(de) + math.cos(la) * math.cos(de) * math.cos(H))
    az = math.atan2(-math.sin(H), math.tan(de) * math.cos(la) - math.sin(la) * math.cos(H))
    return np.array([math.sin(az) * math.cos(alt), math.sin(alt), -math.cos(az) * math.cos(alt)])


def openings(pic, seen, lit):
    """What is darker than the wall round it, as rectangles: [(u0, u1, v0, v1 (m from the wall's left end, from its top), how dark, how full)], the wall's light, how much of it shows."""
    a = pic.astype(np.float32)
    a = nd.gaussian_filter(a, (0.7, 0.7, 0))
    l = a.max(2)
    green = (a[:, :, 1] > a[:, :, 0] * 1.07) & (a[:, :, 1] > a[:, :, 2] * 1.14)
    ok = seen & ~green
    if ok.mean() < 0.4 or min(l.shape) < 20:
        return [], 0, float(ok.mean())
    k = lambda m: max(3, int(m / PX) | 1)
    pad = k(1.0)
    P = np.pad(np.where(ok, l, 0), pad, mode='edge')
    # the wall's own light round each point: the darkest it gets over any 2.7 m up or 4.6 m along
    loc = np.maximum(nd.grey_closing(P, size=(k(2.6), 1)), nd.grey_closing(P, size=(1, k(4.4))))
    loc = nd.median_filter(loc[::2, ::2], 5).repeat(2, 0).repeat(2, 1)[: P.shape[0], : P.shape[1]]
    loc = loc[pad:-pad, pad:-pad]
    wl = float(np.percentile(l[ok], 75))
    floor = max(46, wl * 0.5)
    r = l / np.maximum(loc, 1)
    flat = r[ok & (r > 0.8)]
    th = 1 - min(0.4, max(0.11, 3.2 * float(np.median(np.abs(flat - np.median(flat)))) + 0.06)) if len(flat) > 50 else 0.7
    dark = (r < (min(th, 0.86) if lit and wl > 225 else 0.76 if lit else 0.72 if wl > 105 else 0.62)) & ok & (loc > floor)
    if not lit and wl < 75:
        low = np.minimum(
            nd.grey_opening(np.pad(np.where(ok, l, 255), pad, mode='edge'), size=(k(2.6), 1)),
            nd.grey_opening(np.pad(np.where(ok, l, 255), pad, mode='edge'), size=(1, k(4.4))),
        )[pad:-pad, pad:-pad]
        dark = (l > np.maximum(low, 14) * 1.45 + 9) & ok & (low < 90)
    dark = nd.binary_closing(dark, np.ones((3, 3)))
    dark = nd.binary_opening(dark, np.ones((5, 5)))
    lab, n = nd.label(dark)
    out = []

    def add(m, oy, ox, deep=0):
        if m.sum() < 30:
            return
        rr = np.flatnonzero(m.mean(1) > 0.45 * np.percentile(m.mean(1), 85))
        cc = np.flatnonzero(m.mean(0) > 0.45 * np.percentile(m.mean(0), 85))
        if not len(rr) or not len(cc):
            return
        v0, v1, u0, u1 = rr[0], rr[-1] + 1, cc[0], cc[-1] + 1
        q = m[v0:v1, u0:u1].mean()
        w, h = (u1 - u0) * PX, (v1 - v0) * PX
        if q < 0.78 and deep < 3 and (w > 1.4 or h > 1.4):
            # two that touch: cut where it is thinnest
            c, r_ = m[v0:v1, u0:u1].mean(0), m[v0:v1, u0:u1].mean(1)
            e = 5
            ci = c[e:-e].argmin() + e if len(c) > 2 * e + 2 else 0
            ri = r_[e:-e].argmin() + e if len(r_) > 2 * e + 2 else 0
            if ci and (not ri or c[ci] <= r_[ri]) and c[ci] < 0.55:
                add(m[v0:v1, u0 : u0 + ci], oy + v0, ox + u0, deep + 1)
                add(m[v0:v1, u0 + ci : u1], oy + v0, ox + u0 + ci, deep + 1)
                return
            if ri and r_[ri] < 0.55:
                add(m[v0 : v0 + ri, u0:u1], oy + v0, ox + u0, deep + 1)
                add(m[v0 + ri : v1, u0:u1], oy + v0 + ri, ox + u0, deep + 1)
                return
        if q < 0.7 or w < 0.35 or h < 0.35 or w > 9 or h > 6.5:
            return
        v0, v1, u0, u1 = v0 + oy, v1 + oy, u0 + ox, u1 + ox
        out.append((u0 * PX, u1 * PX, v0 * PX, v1 * PX, float(np.median(r[v0:v1, u0:u1])), float(q)))

    for i, sl in enumerate(nd.find_objects(lab)):
        add(lab[sl] == i + 1, sl[0].start, sl[1].start)
    return out, wl, float(ok.mean())


def unpack(p):
    d, j, s, sh, cs, foot, top = p
    return d, np.asarray(Image.open(io.BytesIO(j)).convert('RGB')), np.unpackbits(s)[: sh[0] * sh[1]].reshape(sh[:2]).astype(bool), cs, foot, top


WHITE = np.array([236.0, 233.0, 227.0])


def under(pts, L, top, sh):
    """Which pixels of a straightened wall lie under its own top line (a gable's)."""
    u = (np.arange(sh[1]) + 0.5) * PX
    y = np.interp(u, [p[0] for p in pts], [p[1] for p in pts])
    v = top - (np.arange(sh[0]) + 0.5) * PX
    return v[:, None] < y[None] - 0.12


def cell(hs):
    """All walls of a cell with one best picture each, the light of each photograph made even."""
    W_ = []
    refs = {}
    for i, h in enumerate(hs):
        names = {d[0]: d[1] for d in h['d']}
        for j, w in enumerate(h['ws']):
            if w['L'] < 1.6 or not w['pics']:
                continue
            best = None
            for p in w['pics']:
                d, a, s, cs, foot, top = unpack(p)
                if min(a.shape[:2]) < 16:
                    continue
                m = under(w['pts'], w['L'], top, a.shape)
                s = s & m
                sc = cs * s.sum() / max(1, m.sum())
                S = sun(names[d])
                lit = S[0] * w['nx'] + S[2] * w['nz']
                sc *= 1.12 if lit < 0.1 else 1
                if best is None or sc > best[0]:
                    best = (sc, d, a, s, m, cs, foot, top, lit, names[d])
            if best is None:
                continue
            sc, d, a, s, m, cs, foot, top, lit, name = best
            if s.sum() / max(1, m.sum()) < 0.35:
                continue
            l = a[s]
            med = np.median(l, 0)
            q = dict(i=i, j=j, d=d, a=a, s=s, m=m, cs=cs, foot=foot, top=top, lit=lit, name=name, w=w)
            # (its light side: the upper half of what shows)
            lum = l.max(1)
            up = l[lum >= np.percentile(lum, 60)]
            q['bright'] = np.median(up, 0)
            W_.append(q)
            refs.setdefault((name, lit > 0.12), []).append((q['bright'], w['L']))
    white = {}
    for k, v in refs.items():
        b = np.array([q[0] for q in v])
        lum = b.mean(1)
        t = np.percentile(lum, 88) if len(v) > 5 else lum.max()
        near = b[(lum >= t * 0.93)]
        r = np.median(near, 0)
        # (whatever the photograph, a white wall in the sun is over 200 and one in the shade over 95 and bluish)
        lo = np.array([225.0, 222.0, 215.0]) if k[1] else np.array([92.0, 108.0, 130.0])
        white[k] = np.maximum(r, lo * 0.92)
    for q in W_:
        q['white'] = white[(q['name'], q['lit'] > 0.12)]
    return W_


def merge(R, gap=0.18):
    """Rectangles that lie on one another or side by side at one height: one."""
    R = [list(r[:4]) for r in R]
    go = True
    while go:
        go = False
        for a in range(len(R)):
            for b in range(a + 1, len(R)):
                p, q = R[a], R[b]
                ox = min(p[1], q[1]) - max(p[0], q[0])
                oy = min(p[3], q[3]) - max(p[2], q[2])
                same = abs(p[2] - q[2]) < 0.3 and abs(p[3] - q[3]) < 0.3 and ox > -gap
                col = abs(p[0] - q[0]) < 0.25 and abs(p[1] - q[1]) < 0.25 and oy > -gap
                inside = ox > 0 and oy > 0 and ox * oy > 0.35 * min((p[1] - p[0]) * (p[3] - p[2]), (q[1] - q[0]) * (q[3] - q[2]))
                if same or col or inside:
                    R[a] = [min(p[0], q[0]), max(p[1], q[1]), min(p[2], q[2]), max(p[3], q[3])]
                    R.pop(b)
                    go = True
                    break
            if go:
                break
    return R


def lab(c):
    c = np.clip(np.asarray(c, float), 0, 255) / 255
    g = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    x = g @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]]) / [0.9505, 1, 1.089]
    f = np.where(x > 0.008856, np.cbrt(np.maximum(x, 1e-9)), 7.787 * x + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def wall_of(q):
    """Openings, their heights over the ground, and the colour of what is between them, made even."""
    a, s, w = q['a'], q['s'], q['w']
    ops, wl, ok = openings(a, s & q['m'], q['lit'] > 0.12)
    L = w['L']
    H = q['top'] - q['foot']
    R = [r for r in ops if r[1] - r[0] >= 0.4 and r[3] - r[2] >= 0.4]
    R = [r for r in merge(R) if r[1] - r[0] >= 0.45 and r[3] - r[2] >= 0.45]
    # what lies over the wall's line or in a tree's shade along the ground is none
    q['ops'] = []
    for u0, u1, v0, v1 in R:
        y0, y1 = q['top'] - v1, q['top'] - v0
        t = np.interp((u0 + u1) / 2, [p[0] for p in w['pts']], [p[1] for p in w['pts']])
        if y1 > t - 0.12:
            y1 = t - 0.15
        if y1 - y0 < 0.45 or u0 < 0.1 and u1 - u0 < 0.7 or u1 > L - 0.1 and u1 - u0 < 0.7:
            continue
        q['ops'].append([max(u0, 0.12), min(u1, L - 0.12), y0 - q['foot'], y1 - q['foot']])
    m = s & q['m']
    mk = np.ones(a.shape[:2], bool)
    for u0, u1, v0, v1 in R:
        mk[max(0, int(v0 / PX) - 3) : int(v1 / PX) + 3, max(0, int(u0 / PX) - 3) : int(u1 / PX) + 3] = False
    q['mask'] = m & mk
    l = a.max(2).astype(np.float32)
    f = nd.gaussian_filter(l, 1.2)
    base = nd.median_filter(f[::3, ::3], 9).repeat(3, 0).repeat(3, 1)
    base = np.pad(base, ((0, max(0, l.shape[0] - base.shape[0])), (0, max(0, l.shape[1] - base.shape[1]))), mode='edge')[: l.shape[0], : l.shape[1]]
    g = q['mask']
    green = (a[:, :, 1] > a[:, :, 0] * 1.05) & (a[:, :, 1] > a[:, :, 2] * 1.1)
    q['green'] = float(green[m].mean()) if m.any() else 1.0
    q['noise'] = float(np.percentile(np.abs(f - base)[g], 80) / max(60, wl)) if g.sum() > 50 else 9.0
    ar = sum((o[1] - o[0]) * (o[3] - o[2]) for o in q['ops'])
    full = m.sum() * PX * PX
    q['share'] = ar / max(1, full)
    q['seen'] = float(s[q['m']].mean())
    q['n'] = len(q['ops']) / max(1, full / 9)
    q['ok'] = wl > 75 and q['seen'] > 0.72 and q['green'] < 0.12 and q['noise'] < (0.085 if wl > 75 else 0.13) and q['share'] < 0.5 and q['n'] < 1.6
    q['even'] = np.clip(nd.gaussian_filter(a.astype(np.float32), (1.6, 1.6, 0)) / q['white'] * WHITE, 0, 255)
    return q


def house(ws):
    """A house's colours: the one of most of its wall, and a second one where there is enough of it."""
    P = []
    Wt = []
    G = []
    painted = lambda q: q['green'] > 0.8 and np.median(lab(q['even'][::4, ::4][q['mask'][::4, ::4]])[:, 1]) < -21      # (greener than leaves in early spring: paint)
    good = lambda q: q['noise'] < 0.2 and q['green'] < 0.3 or painted(q)
    ws = [q for q in ws if good(q)] or ws
    bright = lambda q: q['bright'].mean() > 0.72 * q['white'].mean()
    al = sum(q['mask'].sum() for q in ws if q['lit'] > 0.12 or bright(q))
    # (walls in the shade say little of a colour: next to nothing beside a lit wall, never more than half as much as the little that is lit)
    dark = sum(q['mask'].sum() for q in ws if not (q['lit'] > 0.12 or bright(q)))
    sh = 0.06 if al * PX * PX > 12 else min(0.9, 0.5 * al / max(1, dark)) if al * PX * PX > 2.5 else 0.9
    for q in ws:
        e = q['even'][::4, ::4][q['mask'][::4, ::4]]
        if len(e) < 20:
            continue
        P.append(e)
        G.append(np.full(len(e), painted(q)))
        Wt.append(np.full(len(e), q['cs'] * ((1.0 if q['ok'] else 0.3) if q['lit'] > 0.12 or bright(q) else sh)))
    if not P:
        return None
    P = np.concatenate(P)
    Wt = np.concatenate(Wt)
    A = lab(P)
    g = (A[:, 1] < -9) & (A[:, 2] > 4) & ~np.concatenate(G)
    A, P, Wt = A[~g], P[~g], Wt[~g]
    if len(A) < 60:
        return None
    # the fullest place in colour space, then the next one far enough from it
    bins = np.round(A / [7, 6, 6]).astype(int)
    key, inv = np.unique(bins, axis=0, return_inverse=True)
    n = np.bincount(inv.ravel(), Wt)
    c0 = key[n.argmax()] * [7, 6, 6]
    d = np.linalg.norm((A - c0) * [0.8, 1.2, 1.2], axis=1)
    near = d < 13
    first = np.median(P[near], 0)
    f1 = Wt[near].sum() / Wt.sum()
    c1 = lab(first)
    d = np.linalg.norm((A - c1) * [0.8, 1.2, 1.2], axis=1)
    rest = d > 24
    second = None
    f2 = 0
    if rest.sum() > 40:
        B = A[rest]
        bins = np.round(B / [8, 6, 6]).astype(int)
        key, inv = np.unique(bins, axis=0, return_inverse=True)
        n = np.bincount(inv.ravel(), Wt[rest])
        c2 = key[n.argmax()] * [8, 6, 6]
        near2 = np.linalg.norm((A - c2) * [0.8, 1.2, 1.2], axis=1) < 14
        near2 &= rest
        second = np.median(P[near2], 0)
        f2 = Wt[near2].sum() / Wt.sum()
        if c1[0] < 26 and lab(second)[0] > 46:     # (a black wall is a shade, not a paint)
            first, f1, second, f2 = second, f2, first, 0
    if lab(first)[0] < 12:
        return None
    return dict(wall=first, f1=float(f1), second=second, f2=float(f2))


def panels(q, col):
    """Where a wall is of the second colour: rectangles (u0, u1, y0, y1 over the foot), at least a metre and a half square metre."""
    if col is None or col['second'] is None or col['f2'] < 0.045:
        return []
    A = lab(q['even'][::2, ::2])
    m = (q['s'] & q['m'])[::2, ::2]
    a1, a2 = lab(col['wall']), lab(col['second'])
    k = np.array([0.8, 1.2, 1.2])
    d1, d2 = np.linalg.norm((A - a1) * k, axis=-1), np.linalg.norm((A - a2) * k, axis=-1)
    p = PX * 2
    y = (d2 < d1) & (d2 < 22) & m
    hole = ~q['mask'][::2, ::2] & m
    for _ in range(1):
        y = nd.binary_closing(y | (hole & nd.binary_dilation(y, iterations=5)), np.ones((5, 5)))
        y = nd.binary_opening(y, np.ones((9, 9)))
    l, n = nd.label(y)
    out = []
    for sl in nd.find_objects(l):
        i = l[sl].max()
        mm = l[sl] == i
        v0, u0 = sl[0].start, sl[1].start
        rr = np.flatnonzero(mm.mean(1) > 0.5 * mm.mean(1).max())
        cc = np.flatnonzero(mm.mean(0) > 0.5 * mm.mean(0).max())
        if not len(rr) or not len(cc):
            continue
        a0, a1_, b0, b1 = rr[0], rr[-1] + 1, cc[0], cc[-1] + 1
        fill = mm[a0:a1_, b0:b1].mean()
        w, h = (b1 - b0) * p, (a1_ - a0) * p
        if fill < 0.72 or w < 0.8 or h < 0.8 or w * h < 1.5:
            continue
        out.append([(b0 + u0) * p, (b1 + u0) * p, q['top'] - (a1_ + v0) * p - q['foot'], q['top'] - (a0 + v0) * p - q['foot']])
    return out


def read(f):
    hs = pickle.load(open(f, 'rb'))
    Q = [wall_of(q) for q in cell(hs)]
    out = []
    for i, h in enumerate(hs):
        ws = [q for q in Q if q['i'] == i]
        col = house(ws)
        for q in ws:
            q['pan'] = panels(q, col) if q['ok'] and q['lit'] > 0.12 else []
            # a dark wall in the shade on a light house: of the second stuff whole
            if q['lit'] <= 0.12 and col is not None and lab(col['wall'])[0] > 72 and q['bright'].mean() < 0.5 * q['white'].mean():
                q['pan'] = [[0, q['w']['L'], 0, q['top'] - q['foot']]]
            if q['lit'] > 0.12 and col is not None and col['second'] is not None and q['mask'].any():
                e = lab(np.median(q['even'][q['mask']], 0))
                k = np.array([0.8, 1.2, 1.2])
                if np.linalg.norm((e - lab(col['second'])) * k) < 12 < np.linalg.norm((e - lab(col['wall'])) * k):
                    q['pan'] = [[0, q['w']['L'], 0, q['top'] - q['foot']]]
        out.append((h, col, ws))
    return out


def sheet(res, f, W0=2400):
    from PIL import ImageDraw

    cells = []
    for n, (h, col, ws) in enumerate(res):
        for q in sorted(ws, key=lambda q: -q['w']['L']):
            a = np.clip(q['a'].astype(float) / q['white'] * WHITE, 0, 255)
            a[~q['s']] = a[~q['s']] / 3 + [90, 0, 90]
            a[~q['m']] = [40, 60, 90]
            im = Image.fromarray(a.astype(np.uint8))
            b = Image.new('RGB', im.size, (40, 60, 90))
            d = ImageDraw.Draw(b)
            H = q['top'] - q['foot']
            t = [(p[0] / PX, (q['top'] - p[1]) / PX) for p in q['w']['pts']]
            d.polygon([(0, im.height), *t, (im.width, im.height)], fill=tuple(int(v) for v in (col['wall'] if col else (128, 128, 128))))
            R = lambda r: (r[0] / PX, (H - r[3]) / PX, r[1] / PX, (H - r[2]) / PX)
            for r in q['pan']:
                d.rectangle(R(r), fill=tuple(int(v) for v in col['second']))
            for r in q['ops']:
                d.rectangle(R(r), fill=(25, 30, 40), outline=(90, 90, 90))
            cells.append(
                (f"{n}.{q['j']}{q['d']}{'*' if q['lit'] > .12 else ''}{'' if q['ok'] else ' X'} {q['noise']*100:.0f} {q['green']*100:.0f} {q['n']:.1f}", im, b)
            )
        cells.append(None)
    rows, cur, x = [], [], 0
    for c in cells:
        if c is None:
            x += 14
            continue
        if x + c[1].width > W0 and cur:
            rows.append(cur)
            cur, x = [], 0
        cur.append((x, *c))
        x += c[1].width + 6
    rows.append(cur)
    hh = [max(c[2].height for c in r) * 2 + 18 for r in rows]
    S = Image.new('RGB', (W0, sum(hh)), (18, 18, 18))
    d = ImageDraw.Draw(S)
    y = 0
    for r, h in zip(rows, hh):
        for x, t, im, b in r:
            S.paste(im, (x, y + 12))
            S.paste(b, (x, y + 14 + im.height))
            d.text((x + 1, y), t, fill=(255, 255, 0) if ' X' not in t else (255, 70, 70))
        y += h
    S.save(f, quality=88)
    print(S.size)


if __name__ == '__main__':
    got = read(sys.argv[1])
    for i, (h, col, ws) in enumerate(got):
        print(
            i,
            h['key'],
            h['base'],
            [round(float(v)) for v in h['c']],
            col and [[int(v) for v in col[k]] for k in ('wall', 'second') if col[k] is not None],
            sum(len(q['ops']) for q in ws),
        )
    if len(sys.argv) > 2:
        sheet(got, sys.argv[2])
