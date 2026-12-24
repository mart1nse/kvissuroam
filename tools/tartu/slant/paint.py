"""The paint of a whole town's houses, read off the site's own small copies of the slanted air photographs (a megabyte each, 0.3 m a
pixel, some 300 houses in one), so a town takes a few hundred requests and half an hour. For the houses straight.py
is too dear for: their colour alone, no windows. Every wall of a house is looked at in up to eight photographs, its place taken from the
map's own house laid on the picture's edges; a photograph's light is made even by its own white walls, those in the sun and
those in the shade apart; the colour is the one most of a house's walls agree on.

    CITY=parnu TT=/tmp/pt python3 tools/tartu/slant/paint.py choose          (which photographs: a big town's 35,000 take six minutes)
    CITY=parnu TT=/tmp/pt python3 tools/tartu/slant/paint.py read 0 3        (process 0 of 3)
    CITY=parnu TT=/tmp/pt python3 tools/tartu/slant/paint.py pack            (into <city>/paint.json.gz, frame.py OWN, for houses.py)

A house in the file: its square, its base (cm), its middle x and z (m), the colour, how much of what shows agrees on it (of a
hundred), the m2 of it seen in the sun."""

import functools
import glob
import gzip
import json
import math
import os
import pickle
import struct
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from photos import TMP, W, frames, height, proj, small, solve
from read import sun
from straight import edges_of, match, near_houses, outline, zbuf

CELL, OUT = 300, os.path.join(TMP, 'paint')
FILE = os.path.join(W.frame.OWN, 'paint.json.gz')
STEP = 0.15  # (m between the points looked at on a wall)


def listed(c):
    """The photographs with a cell's middle in them, of the years the city's flights are read from."""
    f = f'{OUT}/list/{c[0]}_{c[1]}.json'
    if not os.path.exists(f):
        q = frames((c[0] + 0.5) * CELL, (c[1] + 0.5) * CELL)
        if not q:
            return []
        with open(f + '.t', 'w') as h:
            json.dump(q, h)
        os.replace(f + '.t', f)
    return list({q['name']: q for q in json.load(open(f)) if q['name'][:4] in W.frame.FLIGHTS}.values())


def camera(f):
    try:
        return solve(f)
    except AttributeError:  # (four corners no camera has)
        return None


def sunlit(s):
    """How much the sun is on the walls a photograph looks at, -1 to 1."""
    S, a = sun(s['name']), math.radians(s['az'])
    return S[2] * math.cos(a) - S[0] * math.sin(a)


def chosen(cells):
    """Which photographs the cells are read from: each cell twice from each side the sun was on (a wall in the shade shows the sky's
    colour, not its own: beside 4,600 of Tallinn's street photographs it said nothing), by as few photographs as do that, the newer flight
    and a cell nearer the picture's middle first. [(photograph, its cells)]"""
    can = defaultdict(dict)
    F = {f['name']: f for c in cells for f in listed(c)}
    with ProcessPoolExecutor() as p:
        S = dict(zip(F, p.map(camera, F.values(), chunksize=32)))
    for c in cells:
        x, z = (c[0] + 0.5) * CELL, (c[1] + 0.5) * CELL
        y = height(x, z)
        for f in listed(c) if y is not None else ():
            s = S[f['name']]
            if not s or s['tilt'] < 30 or sunlit(s) < 0:
                continue
            p = proj(s, [x, y, z])
            m = min(p[0], s['w'] - p[0], p[1], s['h'] - p[1])
            if m > 700:
                can[f['name']][c, 'NESW'[int(((s['az'] + 45) % 360) // 90)]] = (1 + min(m, 1800) / 3600) * (1.15 if s['name'][:4] >= W.frame.NEW else 1)
    left = {k: 2 for q in can.values() for k in q}
    out = {}
    while can:
        n = max(can, key=lambda n: (sum(v for k, v in can[n].items() if left[k]), n))
        q = [k for k in can.pop(n) if left[k]]
        if not q:
            break
        for k in q:
            left[k] -= 1
        out[n] = q
    # (those that show most walls for the first time are read first: a town left half read has every house once from most sides)
    one, order = set(), []
    while out:
        n = max(out, key=lambda n: (sum(k not in one for k in out[n]), len(out[n]), n))
        one.update(out[n])
        order.append((S[n], [c for c, _ in out.pop(n)]))
    return order


def scaled(f, k):
    """The same camera on a picture k times as large."""
    return dict(f, F=f['F'] * k, w=f['w'] * k, h=f['h'] * k)


def laid(f, E, size, H, c):
    """Where the houses of a cell lie in the picture: the shift at a place of it, how many houses say so, how many of them agree."""
    x, z = (c[0] + 0.5) * CELL, (c[1] + 0.5) * CELL
    u, v = proj(f, [x, height(x, z), z])
    R = 1.25 * (CELL / 2 + 20) / 0.31
    x0, y0, x1, y1 = [int(q) for q in (max(0, u - R), max(0, v - R), min(size[0], u + R), min(size[1], v + R))]
    L = [outline(f, q['P'][a:e], q['N'][a:e]) for q, a, e, _ in H]
    im = Image.new('L', (x1 - x0, y1 - y0))
    dx, dy, *_ = match(im, np.concatenate(L) - [x0, y0], 60, 0, [m[y0:y1, x0:x1] for m in E])
    got = []
    k = len(H) // 120 + 1  # (a hundred houses say it as well as three hundred do)
    for (q, a, e, _), l in zip(H[::k], L[::k]):
        P = q['P'][a:e]
        if not len(l) or P[:, 1].max() - P[:, 1].min() < 3.5:
            continue
        g = proj(f, P) + [dx, dy]
        a0, b0 = np.floor(g.min(0)).astype(int) - 14
        a1, b1 = np.ceil(g.max(0)).astype(int) + 14
        if a0 < 0 or b0 < 0 or a1 > size[0] or b1 > size[1]:
            continue
        mx, my, p1, p2 = match(Image.new('L', (a1 - a0, b1 - b0)), l + [dx, dy] - [a0, b0], 11, 0, [m[b0:b1, a0:a1] for m in E])
        got.append(((a0 + a1) / 2 - u, (b0 + b1) / 2 - v, mx, my, max(0.1, p1 - p2)))
    if len(got) < 4:
        return None, len(got), 0
    G = np.array(got)
    A = np.c_[np.ones(len(G)), G[:, :2] / 200]
    B = np.array([[np.median(G[:, 2]), np.median(G[:, 3])], [0, 0], [0, 0]], float)
    reg = np.diag([0.01, 3.0, 3.0])
    for _ in range(12):
        w = G[:, 4] / (1 + (np.hypot(*(G[:, 2:4] - A @ B).T) / 1.3) ** 2) ** 2
        B = np.linalg.solve(A.T @ (A * w[:, None]) + reg * w.sum() / len(G), A.T @ (G[:, 2:4] * w[:, None]))
    e = np.hypot(*(G[:, 2:4] - A @ B).T)
    return (lambda p: np.array([dx, dy]) + np.array([1, (p[0] - u) / 200, (p[1] - v) / 200]) @ B), len(G), float(np.mean(e < 1.8))


def wall_light(px):
    """A wall between its windows: the fullest place of its light, and how much of what shows is in it."""
    lf = np.log(np.maximum(px.max(1), 6))
    n, e = np.histogram(lf, 24, range=(math.log(6), math.log(256)))
    n = nd.uniform_filter1d(n.astype(float), 3)
    k = n.argmax()
    sel = (lf >= e[max(0, k - 1)]) & (lf <= e[min(24, k + 2)])
    return np.median(px[sel], 0), float(sel.mean())


@functools.lru_cache(30)
def grown(k):
    """A map square's trees: x, the ground, z, height, the crown's width, the kind."""
    try:
        d = gzip.open(os.path.join(W.DATA, 'sec', f'{k[0]}_{k[1]}.kvs')).read()
    except FileNotFoundError:
        return np.zeros((0, 6))
    hn, sn, dn, nv, nt = struct.unpack('<4s7I', d[:32])[1:6]
    return np.frombuffer(d, '<f4', nt * 6, 32 + hn * hn * 2 + sn * sn + dn * dn + nv * 15).reshape(-1, 6).astype(float)


def trees(x, z, r):
    """The trees round a place: their crowns' middles and half sizes."""
    ks = {(int((x + a + 800) // 640), int((z + b + 800) // 640)) for a in (-r, r) for b in (-r, r)}
    T = np.concatenate([grown(k) for k in ks])
    T = T[(abs(T[:, 0] - x) < r) & (abs(T[:, 2] - z) < r)]
    h, w = T[:, 3], T[:, 4] * 0.55
    return np.stack([T[:, 0], T[:, 1] + h * 0.57, T[:, 2]], 1), np.stack([w, h * 0.44, w], 1)


def behind(Q, C, T):
    """Which places of a wall stand behind a tree's crown for the camera."""
    c, a = T
    m = Q.mean(0)
    d = C - m
    d /= np.linalg.norm(d)
    p = c - m
    t = p @ d
    out = np.zeros(len(Q), bool)
    for i in np.flatnonzero((t > 0) & (np.linalg.norm(p - t[:, None] * d, axis=1) < a.max(1) + np.linalg.norm(Q[0] - Q[-1]) / 2)):
        q, e = (Q - c[i]) / a[i], d / a[i]
        out |= (q * q).sum(1) - (q @ e) ** 2 / (e @ e) < 1
    return out


def one(f, cells):
    """All walls one photograph shows of its cells' houses."""
    try:
        im = small(f['name'], f['id'])
    except OSError:
        return []
    f = scaled(f, im.width / f['w'])
    f2 = scaled(f, 2)
    A = np.asarray(im).astype(np.float32)
    E = edges_of(im)
    S = sun(f['name'])
    out = []
    for c in cells:
        x, z = (c[0] + 0.5) * CELL, (c[1] + 0.5) * CELL
        H = near_houses(x, z, CELL / 2 + 45)
        if not H:
            continue
        at, n, good = laid(f, E, im.size, H, c)
        # (by chance one house in thirty would. In a garden suburb the crowns hide most houses' edges and only one in six lies right by
        # itself, but a hundred of them together say well enough where they all are)
        if at is None or good * n < 3 or good < 0.2 and good * n < 0.04 * n + 4 * math.sqrt(0.04 * n):
            print('  ', f['name'], c, 'does not lie on it:', n, 'houses, agree %.2f' % good, flush=True)
            continue
        T = trees(x, z, CELL / 2 + 40)
        for q, a, e, m in H:
            if abs(m[0] - x) > CELL / 2 or abs(m[2] - z) > CELL / 2:
                continue
            P = q['P'][a:e]
            if np.prod(np.ptp(P, 0)[[0, 2]]) < 55:  # (a shed)
                continue
            g = proj(f, P)
            sh = at(g.mean(0))
            a0, b0 = np.floor((g + sh).min(0)).astype(int) - 8
            a1, b1 = np.ceil((g + sh).max(0)).astype(int) + 8
            if a0 < 0 or b0 < 0 or a1 > im.width or b1 > im.height:
                continue
            l = outline(f, P, q['N'][a:e])
            if len(l):
                sh = sh + match(Image.new('L', (a1 - a0, b1 - b0)), l + sh - [a0, b0], 4, 2, [m_[b0:b1, a0:a1] for m_ in E])[:2]
            near = [h for h in H if abs(h[3][0] - m[0]) < 45 and abs(h[3][2] - m[2]) < 45]
            Z = zbuf(f2, sh * 2, near, a0 * 2, b0 * 2, int(a1 - a0) * 2, int(b1 - b0) * 2, 1)
            ws, _ = W.walls_of(q, a, e)
            for j, w in enumerate(ws):
                if w['L'] < 2.4:
                    continue
                mid = np.array([w['x'] + w['ux'] * w['L'] / 2, 0, w['z'] + w['uz'] * w['L'] / 2])
                v = f['C'] - mid
                cs = (v[0] * w['nx'] + v[2] * w['nz']) / math.hypot(v[0], v[2])
                if cs < 0.3:
                    continue
                top = max(p[1] for p in w['pts'])
                foot = max(w['foot'], min(height(mid[0] + w['nx'], mid[2] + w['nz']) or w['foot'], top - 2))
                uu, vv = np.meshgrid(np.arange(0.4, w['L'] - 0.35, STEP), np.arange(foot + 0.7, top - 0.35, STEP))
                if uu.size < 40:
                    continue
                in_ = vv < np.interp(uu, [p[0] for p in w['pts']], [p[1] for p in w['pts']]) - 0.4
                Q = np.stack([w['x'] + w['ux'] * uu + w['nx'] * 0.02, vv, w['z'] + w['uz'] * uu + w['nz'] * 0.02], -1)[in_]
                if len(Q) < 40:
                    continue
                p = proj(f, Q) + sh
                far = np.linalg.norm(Q - f['C'], axis=1)
                zz = Z[np.clip(((p[:, 1] - b0) * 2).astype(int), 0, Z.shape[0] - 1), np.clip(((p[:, 0] - a0) * 2).astype(int), 0, Z.shape[1] - 1)]
                seen = zz > far - 0.7
                if seen.mean() < 0.45 or seen.sum() < 40:
                    continue
                seen &= ~behind(Q, f['C'], T)  # (a crown before a wall gave a street of white houses its own olive)
                if seen.mean() < 0.2 or seen.sum() < 40:
                    continue
                px = np.stack([nd.map_coordinates(A[:, :, i], [p[seen, 1], p[seen, 0]], order=1, mode='nearest') for i in range(3)], -1)
                green = float(((px[:, 1] > px[:, 0] * 1.12) & (px[:, 1] > px[:, 2] * 1.2)).mean())
                col, share = wall_light(px)
                lit = float(S[0] * w['nx'] + S[2] * w['nz'])
                out.append((q['key'], int(q['B'][a]), round(float(m[0]), 1), round(float(m[2]), 1), j, f['name'], round(lit, 2), [round(float(t), 1) for t in col], round(float(seen.sum()) * STEP * STEP * cs, 1), round(share, 2), round(green, 2)))
    return out


def town():
    """The cells of 300 m with houses in them, the fullest first."""
    n = defaultdict(int)
    S = set(W.frame.SQUARES)
    for q in W.frame.etak():
        if len(q['ring']) > 3 and q['tyyp'] not in ('20', '30', '40'):
            x, z = np.mean(q['ring'], 0)
            if (int((x + 800) // 640), int((z + 800) // 640)) in S:
                n[(int(x // CELL), int(z // CELL))] += 1
    return sorted((c for c in n if n[c] > 1), key=lambda c: -n[c])


def choose():
    for d in ('list', 'read'):
        os.makedirs(f'{OUT}/{d}', exist_ok=True)
    cells = town()
    print(len(cells), 'cells', flush=True)
    list(ThreadPoolExecutor(8).map(listed, cells))
    P = chosen(cells)
    with open(f'{OUT}/chosen.pkl', 'wb') as f:
        pickle.dump(P, f)
    print(len(P), 'photographs', flush=True)


def read_all(me, of):
    if not os.path.exists(f'{OUT}/chosen.pkl'):
        sys.exit('paint.py choose first')
    P = pickle.load(open(f'{OUT}/chosen.pkl', 'rb'))
    for i, (s, cells) in enumerate(P[me::of]):
        f, t = f"{OUT}/read/{s['name']}.pkl", time.time()
        if os.path.exists(f):
            continue
        q = one(s, cells)
        pickle.dump(q, open(f + '.t', 'wb'))
        os.replace(f + '.t', f)
        print(i, s['name'], len(cells), 'cells', len(q), 'walls', round(time.time() - t, 1), 's', flush=True)


# what the colours are worked out from the light by (the lightness, the hue's strength), graded on Parnu's 700 houses that street
# photographs show too: the air photographs draw light walls together and wash them out in the sun, less so in the shade
SUN, SHADE = (1.4, 3.2), (1.15, 1.6)
DEEP = 58  # (of 255: under this a shaded wall's light is mostly the photograph's own noise and the sky)


def lights(Q):
    """A photograph's own white walls, in the sun and in the shade: {(photograph, in the sun): their light}."""
    D, R = defaultdict(list), {}
    for q in Q:
        if q[10] < 0.12 and q[9] > 0.3 and q[8] > 5:
            D[(q[5], q[6] > 0.12)].append(q[7])
    for k, v in D.items():
        if len(v) > 9:
            C = np.array(v)
            l = C.mean(1)
            t = np.percentile(l, 90)
            m = (l > t * 0.93) & (l < t * 1.1)
            if m.any():
                R[k] = np.median(C[m], 0)
    return R


def wq(x, w, q):
    o = np.argsort(x)
    return float(np.interp(q, (np.cumsum(w[o]) - w[o] / 2) / w.sum(), x[o]))


def paints(Q, R):
    """One house's walls: (its paint, white 1; how much of what shows agrees; how unlike in light those are; m2; m2 of them in the sun),
    or None. A wall in deep shade shows the sky's own blue and violet, not its paint: only what the sun or a fair light falls on counts."""
    r, s, w, in_ = [], [], [], []
    for q in Q:
        k = (q[5], q[6] > 0.12)
        if k not in R or q[10] > 0.2 or q[9] < 0.25 or 0 < q[6] < 0.2:
            continue
        c = np.maximum(q[7], 2)
        if not k[1] and c.max() < DEEP:
            continue
        in_.append(k[1])
        v = np.clip(c / R[k], 0.02, 1.12)
        m = v.max()
        a, b = SUN if k[1] else SHADE
        r.append(m**a * (v / m) ** b)
        s.append(b * 3 / np.maximum(c, 4) * (1 + np.clip((c - 232) / 8, 0, 2)) if k[1] else b * 6 / np.maximum(c, 4) + 0.05)
        w.append(q[8] * q[9] * max(0.1, 1 - q[10] * 4))
    if not r:
        return None
    r, s, w = np.array(r), np.array(s), np.sqrt(np.array(w))
    l = np.log(r @ [0.3, 0.55, 0.15])
    x = np.log(r[:, [0, 2]] / r[:, 1:2])
    e = np.sqrt(s[:, [0, 2]] ** 2 + s[:, 1:2] ** 2 + 0.07**2)
    n = w * np.clip(np.exp(l - wq(l, w, 0.85)), 0.05, 1) ** 0.7 / e.max(1) ** 0.7
    # (the fullest place of light and hue together)
    d = ((x[:, None] - x[None]) ** 2 / (e[:, None] ** 2 + e[None] ** 2 + 0.05**2)).sum(2) + np.clip(l[:, None] - l[None], -0.45, 0.45) ** 2 / 0.25
    k = np.exp(-0.5 * d)
    f = k @ n
    c = k[f.argmax()] * n
    m, L = np.average(x, 0, c / e.max(1)), wq(l, c, 0.6)
    m = [o * max(0.4, min(1, abs(o) / 0.1)) for o in m]
    if m[1] > 0:  # (a wall bluer than white is mostly the sky's own light on it)
        m = [m[0] * 0.6, m[1] * 0.5] if m[1] < 0.2 else m
    rg, bg = np.exp(m)
    g = math.exp(L) / (0.3 * rg + 0.55 + 0.15 * bg)
    return np.array([rg * g, g, bg * g]), float(f.max() / n.sum()), float(np.sqrt(np.average((l - L) ** 2, weights=c))), float((w**2).sum()), float((w**2)[in_].sum())


def houses():
    Q = [q for f in sorted(glob.glob(OUT + '/read/*.pkl')) for q in pickle.load(open(f, 'rb'))]
    R, D = lights(Q), defaultdict(dict)
    for q in Q:
        D[q[:4]][(q[4], q[5])] = q
    out = {}
    for h, v in D.items():
        p = paints(list(v.values()), R)
        if p:
            out[h] = p
    return out, D


# what an air photograph makes of a paint: the strength of its colour (Lab's a and b) and what it was, graded on the 600 houses of Parnu
# that street photographs show too. Without it a street of yellow and green houses came out white.
# Tallinn's own flight has another camera, and more trees and dark evenings: beside 91 of its houses read by eye off street photographs
# half of the lightness and of the colour that came out was not the house's (CALM: the m2 of sunny wall it takes, then what is left of
# the lightness and of the red and the yellow). Under 30 m2 of wall in the sun the colours had nothing to do with the houses.
CALM = (30, 0.55, 0.5, 0.65) if W.frame.CITY == 'tallinn' else None
FADED, TRUE = (0, 2, 3.2, 4.5, 8, 13, 20, 35, 60), (0, 3, 5.5, 10, 15, 22, 28, 42, 62)
# Tartu's, beside 820 of its houses read by eye: the sun washes a pale yellow there to white and lifts every middling wall. Fitted by the
# spread of the two lists, not house by house: a street photograph now and then shows the neighbour, which would pull every colour to grey.
AS_TARTU = W.frame.CITY == 'tartu'
if AS_TARTU:
    TRUE = (0, 3, 7, 14.5, 18.5, 23, 29, 42, 62)
WASHED, WALL = (0, 44, 57, 66, 72, 78, 82, 86, 90, 100), (0, 38, 48, 58, 65, 71.5, 77, 84.5, 90, 100)
M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]) / [[0.9505], [1], [1.089]]


def unfaded(rgb):
    v = np.asarray(rgb) / 255
    x, y, z = np.cbrt(M @ np.where(v > 0.04045, ((v + 0.055) / 1.055) ** 2.4, v / 12.92))
    a, b = 500 * (x - y), 200 * (y - z)
    c = math.hypot(a, b)
    k = float(np.interp(c, FADED, TRUE)) / max(c, 1e-6)
    k = min(k, 1.15) if b < -3 else k  # (the sky puts blue in itself)
    y -= np.interp(c, (2, 8), (0.02, 0.085))  # (and darker than it looks in the sun, a strong paint most)
    a, b = a * k, b * k
    if AS_TARTU:
        y = (float(np.interp(116 * y - 16, WASHED, WALL)) + 16) / 116
    if CALM:
        y = (78 + CALM[1] * (116 * y - 91) + 16) / 116
        a, b = a * CALM[2] if b > -2 else min(0, a), b * CALM[3]  # (nor is a house violet)
    v = np.clip(np.linalg.solve(M, np.maximum([y + a / 500, y, y - b / 200], 0.05) ** 3), 0, 1)
    return np.clip(255 * np.where(v > 0.0031308, 1.055 * v ** (1 / 2.4) - 0.055, v * 12.92), 16, 240)


def pack():
    H, _ = houses()
    out = []
    for (key, base, x, z), (c, share, sl, area, sun_) in sorted(H.items()):
        if sun_ >= CALM[0] and share > 0.55 if CALM else share > 0.5 and (sun_ > 5 or area > 25):
            rgb = np.clip(c * [234, 231, 225], 16, 240)
            grey = rgb.mean() * np.array([1.015, 1.0, 0.985])
            if rgb[2] > rgb[1] * 1.05 and rgb[0] > rgb[1]:  # (nobody paints a house violet: the sky's light on it)
                rgb = grey
            elif rgb[2] > rgb[0] * 1.07 and sun_ < 60:  # (blue on a few metres only: as likely a tin roof's edge)
                rgb = grey * 0.7 + rgb * 0.3
            rgb = unfaded(rgb)
            out.append([key[0], key[1], base, x, z, '%02x%02x%02x' % tuple(rgb.astype(int)), round(share * 100), min(999, round(sun_))])
    with gzip.GzipFile(FILE, 'wb', 9, mtime=0) as f:
        f.write(json.dumps(out, separators=(',', ':')).encode())
    print(len(out), 'of', len(H), 'houses', os.path.getsize(FILE), 'bytes')


if __name__ == '__main__':
    {'choose': choose, 'read': lambda: read_all(int(sys.argv[2]), int(sys.argv[3])), 'pack': pack}[sys.argv[1]]()
