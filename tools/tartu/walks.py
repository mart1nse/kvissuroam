"""The kerbs and raised pavements of Tartu (22 Dec 2026, Martin: "include in these areas real life
pavement, kerbs, with correct heights etc. do not change any kerbs in the track").

    python tools/tartu/walks.py              # some minutes; kerbs.npz (tools/tartu/kerbs.py) and TT (/tmp/tt)/osmroads.json
    AT='1863,4169,60' PNG=/tmp/tt/walks python tools/tartu/walks.py       # and a picture over the air photo

Everything about a kerb is measured (kerbs.py, the Land Board's low flight of 2024): where it stands to 10 cm, how high it
is, where it dips at a drive or a crossing, the grass strip behind it, the pavement's width and how high its back lies. This
makes lines of it: short holes closed (a parked car stood there), the figures evened along the street, a pavement stopped at
the house fronts, its paving from OpenStreetMap (slabs, setts, asphalt), the ground's rise set against the map's own ground.
The town's flat streets (Rüütli, Küüni, the town hall square) have no step in the flight and get none.
Writes public/data/tartu/walks/, a file a map square (`squares`), or a smaller town's one walks.bin (src/world/hml/walks.js
draws it and lifts the car by it):
  'TWK1', count; a line: Int32 x, z (cm), Uint16 points, Uint8 kind (1 a pavement, 2 a kerb with grass behind), Uint8 paving
  (0 asphalt, 1 slabs, 2 setts), Uint8 r, g, b of the ground behind, 1 where it is a neighbour square's (felt, not drawn); then a point: Int16 dx, dz (cm from the last), Uint8
  the whole width (5 cm), kerb height (mm), grass strip's width (5 cm), the back's rise (2 mm). The carriageway lies on the
  left of a line's direction.
"""
import gzip
import importlib.util
import json
import math
import os
import struct
import sys
from multiprocessing import Pool

import numpy as np
import shapely
from scipy.ndimage import gaussian_filter1d, median_filter, uniform_filter1d
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from shapely.strtree import STRtree

HERE = os.path.dirname(os.path.abspath(__file__))


def tool(name, path):
    s = importlib.util.spec_from_file_location(name, os.path.join(HERE, path))
    m = importlib.util.module_from_spec(s)
    sys.modules[name] = m                                     # (a pool's processes find its functions by it)
    s.loader.exec_module(m)
    return m


W = tool('walls', 'walls.py')
DATA = W.DATA
frame, TT = W.frame, W.frame.TT
STONE = 0.15                                                 # (the kerb stone's own width)
SEEN, LOW = 0.045, 0.02                                      # a kerb is seen from this height on; what is lower is a dip in one
OLD = frame.OLD


def edge():
    """kerbs.npz by point: x, z, the way out, its ring, and what was measured there."""
    k = np.load(frame.KERB_FILE)
    ring = k['ring'].astype(int)
    st = np.r_[0, np.flatnonzero(np.diff(ring)) + 1]
    q = np.cumsum(np.c_[k['x'], k['z']].astype(np.int64), 0)
    at = np.searchsorted(st, np.arange(len(ring)), 'right') - 1
    P = (q - q[st][at] + k['first'][at]) / 100
    w = k['way'] / 40.0
    none = lambda a, s: np.where(a == -99, np.nan, a / s)
    return dict(P=P, out=np.c_[np.cos(w), np.sin(w)], cut=list(zip(st, np.r_[st[1:], len(ring)])), own=k['own'], kerb=none(k['kerb'].astype(float), 200.0),
                verge=k['verge'] / 10.0, width=k['width'] / 10.0, back=none(k['back'].astype(float), 100.0))


def filled(v, wrap=True):
    ok = np.isfinite(v)
    if not ok.any():
        return np.zeros(len(v))
    x = np.arange(len(v))
    return np.interp(x, x[ok], v[ok], period=len(v) if wrap else None)


def ring_kinds(kerb, width, own):
    """Along one ring: 1 a kerb with a pavement, 2 one with grass, 0 none."""
    m = len(kerb)
    f = lambda a, k: uniform_filter1d(a.astype(float), min(k, m), mode='wrap')
    known = np.isfinite(kerb)
    h = np.where(known, kerb, 0)
    # a stretch has a kerb where half of what was seen of some 15 m of it is a step
    seen, step = f(known, 15), f(known & (h > SEEN), 15)
    k = step > 0.5 * np.maximum(seen, 0.2)
    # (an old street's worn kerb, two or three centimetres all along with a pavement behind it: Kuu, Salme, Linda)
    low = median_filter(filled(kerb), min(31, m), mode='wrap')
    k |= (low > 0.022) & (seen > 0.3) & (f(width >= 0.7, 31) > 0.6)
    k = closed(k, 26)                                        # (a corner's crossings, a row of drives: the pavement goes on, its kerb as low as it was measured)
    walk = f(width >= 0.5, 21) > 0.5
    t = np.where(k, np.where(walk, 1, 2), 0)
    t[~own] = 0
    return t


def closed(k, g):
    """holes up to g points closed, stretches under 9 left out"""
    for want, n in ((False, g), (True, 9)):
        if k.all() or not k.any():
            return k
        s = int(np.flatnonzero(k != np.roll(k, 1))[0])
        r = np.roll(k, -s)
        c = np.r_[0, np.flatnonzero(np.diff(r.astype(int))) + 1, len(r)]
        for a, b in zip(c, c[1:]):
            if r[a] == want and b - a < n:
                r[a:b] = not want
        k = np.roll(r, s)
    return k


class Ground:
    """The map's own ground, as the game has it (2 m nodes, between them by the four round a point)."""
    def __init__(self):
        self.s = {}

    def at(self, x, z):
        o = np.zeros(len(x))
        i, j = np.floor((x - W.GRID0) / W.S).astype(int), np.floor((z - W.GRID0) / W.S).astype(int)
        for k in set(zip(i, j)):
            if k not in self.s:
                try:
                    self.s[k] = W.load((int(k[0]), int(k[1])))
                except FileNotFoundError:                    # (past the map's edge)
                    self.s[k] = None
            s = self.s[k]
            if s is None:
                continue
            m = (i == k[0]) & (j == k[1])
            H, n = s['H'], s['H'].shape[0]
            fx, fz = (x[m] - s['x0']) / 2.0, (z[m] - s['z0']) / 2.0
            c, r = np.clip(np.floor(fx).astype(int), 0, n - 2), np.clip(np.floor(fz).astype(int), 0, n - 2)
            fx, fz = fx - c, fz - r
            o[m] = (H[r, c] * (1 - fx) + H[r, c + 1] * fx) * (1 - fz) + (H[r + 1, c] * (1 - fx) + H[r + 1, c + 1] * fx) * fz
        return o


def fronts():
    """Every house's footprint in these squares and round them."""
    H = tool('tartuhouses', 'houses.py')
    with Pool(4) as pool:
        got = pool.map(H.feet, sorted({(a + i, b + j) for a, b in H.SQUARES for i in (-1, 0, 1) for j in (-1, 0, 1)}), chunksize=8)
    fp = [shapely.from_wkb(q) for g in got for q in g]
    return [q for g in fp for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon']


def wall_ahead(fp, P, out, far=9.0):
    """How far out from each point the first house stands."""
    T = STRtree(fp)
    L = shapely.linestrings(np.stack([P, P + out * far], 1))
    r = np.full(len(P), far)
    a, b = T.query(L, predicate='intersects')
    d = shapely.distance(shapely.points(P[a]), shapely.intersection(L[a], np.array(fp, object)[b]))
    np.minimum.at(r, a, d)
    return r


def pavings():
    """[(line, how far it speaks, paving)] from OpenStreetMap's pavements and the streets' own words for them."""
    say = dict(paving_stones=1, concrete=1, **{'concrete:plates': 1}, sett=2, pebblestone=2, unhewn_cobblestone=2, asphalt=0)
    o, walk, street = json.load(open(os.path.join(TT, 'osmroads.json'))), [], []
    for _, p, t in o['w']:
        if len(p) < 2:
            continue
        s = t.get('surface')
        if t.get('footway') == 'sidewalk' or (t.get('highway') in ('footway', 'cycleway', 'pedestrian') and t.get('footway') != 'crossing'):
            if s in say:
                walk.append((LineString(p), say[s]))
        for k, v in t.items():
            if k.startswith('sidewalk') and k.endswith('surface') and v in say:
                street.append((LineString(p), say[v], 'left' if ':left:' in k else 'right' if ':right:' in k else 'both'))
    return walk, street


def main():
    X = tool('finwalks', os.path.join('..', 'fin', 'walks.py'))        # (stretches, thin: the same lines as Hämeenlinna's)
    E = edge()
    P, out, n = E['P'], E['out'], len(E['P'])
    fp, G = fronts(), Ground()
    wall = wall_ahead(fp, P, out)
    v = json.load(open(os.path.join(DATA, 'vectors.json')))
    decks = unary_union([LineString([p[:2] for p in d['pts']]).buffer(d['hw'] + 1.5, cap_style=2) for d in v['decks']])
    decks = unary_union([decks] + [Point(x, z).buffer(r) for x, z, r in frame.HAND])
    shapely.prepare(decks)
    E['own'] &= ~shapely.contains_xy(decks, P[:, 0], P[:, 1])
    walk, street = pavings()
    TW, TS = STRtree([g for g, _ in walk]), STRtree([g for g, *_ in street])
    photo = tone()
    keep, km = [], [0, 0]
    for a, b in E['cut']:
        t = ring_kinds(E['kerb'][a:b], E['width'][a:b], E['own'][a:b])
        if not t.any():
            continue
        t = X.gaps(t, 9)
        m = b - a
        p, o = P[a:b], out[a:b]
        # the kerb's height metre by metre, evened over three; a hole filled from what is beside it
        h = np.where(np.isfinite(E['kerb'][a:b]), np.clip(E['kerb'][a:b], 0, 0.2), np.nan)
        h = median_filter(filled(h), 3, mode='wrap')
        h = gaussian_filter1d(h, 0.7, mode='wrap')
        usual = median_filter(h, min(41, m), mode='wrap')
        h = np.clip(np.where(h > usual + 0.04, usual + 0.04, h), 0, 0.17)
        ev = lambda q, k, g: gaussian_filter1d(median_filter(q, min(k, m), mode='wrap'), g, mode='wrap')
        w = np.where(E['width'][a:b] >= 0.5, E['width'][a:b], np.nan)
        vg = np.where(np.isfinite(w), E['verge'][a:b], np.nan)
        whole = ev(filled(np.where(np.isfinite(w), np.minimum(w + vg, 9), np.nan)), 27, 4)
        vg = ev(filled(vg), 21, 2.5)
        vg = np.where(vg < 0.35, 0, vg)
        for s0, s1, k in X.stretches(t):
            sel = np.arange(s0, s1 + 1) % m
            if len(sel) < 9:
                continue
            q, oo, hh = p[sel], o[sel], h[sel].copy()
            house = wall[a:b][sel]
            if k == 1:
                # to the house where one stands by it, else the hard ground as far as it goes, 3.4 m of it at most
                ww, vv = whole[sel], vg[sel]
                ww = np.minimum(ww, vv + 3.4)
                close = house < np.maximum(ww, vv + 2.0) + 1.0
                ww = np.where(close, house + 0.04, ww)
                ww = gaussian_filter1d(median_filter(ww, 9, mode='nearest') if frame.CITY == 'parnu' else ww, 1.0, mode='nearest')      # (a tongue of tarmac or a tuft of grass in it is no walk's edge)
                ww = np.where(house < 8.9, np.minimum(ww, house + 0.04), ww)
                vv = np.minimum(vv, np.maximum(0, ww - 0.8))
            else:
                ww = np.minimum(np.full(len(sel), 1.1), house + 0.04)
                vv = ww.copy()
            ww = np.maximum(ww, STONE + 0.02)
            # the back's rise over the map's own ground there: what the flight has over the gutter less what the map has
            rb = E['back'][a:b][sel]
            rb = gaussian_filter1d(median_filter(np.where(np.isfinite(rb), rb, np.nan) if np.isfinite(rb).all() else np.nan_to_num(filled(rb, False)), 15, mode='nearest'), 2, mode='nearest') if np.isfinite(rb).any() else hh
            own = G.at(*(q + oo * ww[:, None]).T) - G.at(*q.T)
            low = 0.045 if k == 1 else 0.0      # (a paved walk stands some centimetres over the map's ground, or humps of that come through it)
            bk = np.clip(rb - own, low, np.maximum(hh + 0.06, low))
            bk = gaussian_filter1d(bk, 1.5, mode='nearest')
            ring = s1 - s0 + 1 >= m
            if not ring:
                hh[0] = hh[-1] = 0.0
                bk[0] = bk[-1] = 0.0
            pts = np.c_[q, ww, hh, vv, bk]
            if ring:
                pts = np.r_[pts, pts[:1]]
            # which way: the carriageway on the line's left as the game reads it
            d = q[1] - q[0]
            if d[0] * oo[0, 1] - d[1] * oo[0, 0] > 0:
                pts = pts[::-1]
            km[k - 1] += len(sel)
            for piece, pav in paved(pts, k, walk, TW, street, TS):
                keep.append((k, pav, photo(piece), thin(piece)))
    print('lines', len(keep), 'pavements km', round(km[0] / 1000, 1), 'kerbs with grass km', round(km[1] / 1000, 1), 'points', sum(len(q) for *_, q in keep))
    hh = np.concatenate([q[:, 3] for *_, q in keep])
    print('kerb heights, cm: a tenth under', round(np.percentile(hh, 10) * 100, 1), 'the middle', round(np.median(hh) * 100, 1), 'a tenth over', round(np.percentile(hh, 90) * 100, 1))
    if frame.CITY == 'tartu':
        squares([(k, pav, rgb, q, 0) for k, pav, rgb, q in keep])
    else:
        blob = packed([(k, pav, rgb, q, 0) for k, pav, rgb, q in keep])
        if len(blob) > 600000:                                   # (a whole city's goes packed, walks.js unpacks it)
            print(len(blob) // 1024, 'KB before it is packed')
            blob = gzip.compress(blob, 9, mtime=0)
        open(os.path.join(frame.OUT, 'walks.bin'), 'wb').write(blob)
        print('walks.bin', len(blob) // 1024, 'KB')
    for i, at in enumerate(os.environ.get('AT', '').split(';') if os.environ.get('AT') else []):
        picture(keep, at, f"{os.environ.get('PNG', '/tmp/tt/walks')}{i}.png")


def packed(lines):
    """Lines [(kind, paving, colour, points, felt alone)] as src/world/hml/walks.js reads them."""
    o = [struct.pack('<4sI', b'TWK1', len(lines))]
    for k, pav, rgb, q, felt in lines:
        c = np.round(q[:, :2] * 100).astype(int)
        o.append(struct.pack('<iiHBBBBBB', c[0, 0], c[0, 1], len(q), k, pav, *rgb, felt))
        d = np.diff(c, axis=0, prepend=c[:1])
        r = np.zeros(len(q), [('x', '<i2'), ('z', '<i2'), ('w', 'u1'), ('h', 'u1'), ('v', 'u1'), ('b', 'u1')])
        r['x'], r['z'] = d[:, 0], d[:, 1]
        r['w'], r['h'], r['v'], r['b'] = np.clip(np.round(q[:, 2] / 0.05), 0, 255), np.round(q[:, 3] * 1000), np.clip(np.round(q[:, 4] / 0.05), 0, 255), np.clip(np.round(q[:, 5] * 500), 0, 255)
        o.append(r.tobytes())
    return b''.join(o)


def squares(lines, near=11.0, reach=8.0):
    """A file a map square (walks/<x>_<z>.bin, packed, and list.json), so a page holds the kerbs of the squares it has. A line
    that leaves its square is cut in the middle of one of its longer straight pieces by the border (its two parts then turn
    alike there, and meet without a gap); the square it belongs to draws it, and the squares within `near` m of it have it
    too, marked: felt by the wheels where it reaches in, never drawn."""
    of = lambda q: np.floor((q - W.GRID0) / W.S).astype(int)
    out = {}
    for k, pav, rgb, p, _ in lines:
        ring = len(p) > 3 and np.hypot(*(p[0, :2] - p[-1, :2])) < 0.005
        m = (p[:-1, :2] + p[1:, :2]) / 2
        own = of(m)
        at = np.flatnonzero((own[1:] != own[:-1]).any(1)) + 1                  # (the piece of line that is the next square's first)
        if len(at):
            l = np.hypot(*(p[1:, :2] - p[:-1, :2]).T)
            s = np.r_[0, np.cumsum(l)]
            cuts = set()
            for i in at:
                c = [j for j in range(max(0, i - 40), min(len(l), i + 40)) if abs(s[j] + l[j] / 2 - s[i]) < reach]
                cuts.add(max(c or [i], key=lambda j: min(l[j] / 2, 1.5) - 0.05 * abs(s[j] + l[j] / 2 - s[i])))
            cuts = sorted(cuts)
            mid = [(p[j] + p[j + 1]) / 2 for j in cuts]
            parts = [np.vstack([a[None], p[i + 1:j + 1], b[None]]) for (i, a), (j, b) in zip(zip(cuts, mid), zip(cuts[1:], mid[1:]))]
            if ring:                                          # (begun at its first cut, not at its seam)
                parts.append(np.vstack([mid[-1][None], p[cuts[-1] + 1:-1], p[:cuts[0] + 1], mid[0][None]]))
            else:
                parts = [np.vstack([p[:cuts[0] + 1], mid[0][None]]), *parts, np.vstack([mid[-1][None], p[cuts[-1] + 1:]])]
        else:
            parts = [p]
        for q in parts:
            l = np.hypot(*(q[1:, :2] - q[:-1, :2]).T)
            c = of((q[:-1, :2] + q[1:, :2]) / 2)
            u, n = np.unique(c, axis=0, return_inverse=True)
            home = tuple(int(v) for v in u[np.argmax(np.bincount(n.ravel(), l))])
            out.setdefault(home, []).append((k, pav, rgb, q, 0))
            lo, hi = of(q[:, :2].min(0) - near), of(q[:, :2].max(0) + near)
            for a in range(lo[0], hi[0] + 1):
                for b in range(lo[1], hi[1] + 1):
                    if (a, b) == home:
                        continue
                    x0, z0 = W.GRID0 + a * W.S - near, W.GRID0 + b * W.S - near
                    e0, e1 = np.minimum(q[:-1, :2], q[1:, :2]), np.maximum(q[:-1, :2], q[1:, :2])
                    f = (e0[:, 0] < x0 + W.S + 2 * near) & (e1[:, 0] > x0) & (e0[:, 1] < z0 + W.S + 2 * near) & (e1[:, 1] > z0)
                    f = np.flatnonzero(f | np.r_[f[1:], False] | np.r_[False, f[:-1]]) if f.any() else ()
                    for g in np.split(f, np.flatnonzero(np.diff(f) > 1) + 1) if len(f) else ():
                        out.setdefault((a, b), []).append((k, pav, rgb, q[g[0]:g[-1] + 2], 1))
    d = os.path.join(frame.OUT, 'walks')
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        os.remove(os.path.join(d, f))
    size, most = 0, (0, None)
    for key in sorted(out):
        b = gzip.compress(packed(out[key]), 9, mtime=0)
        size += len(b)
        most = max(most, (len(b), key))
        open(os.path.join(d, f'{key[0]}_{key[1]}.bin'), 'wb').write(b)
    json.dump([f'{a}_{b}' for a, b in sorted(out)], open(os.path.join(d, 'list.json'), 'w'), separators=(',', ':'))
    print('walks/', len(out), 'squares', size // 1024, 'KB, the biggest', most)


def paved(p, k, walk, TW, street, TS):
    """The line in pieces of one paving each: [(points, paving)]."""
    if k == 2:
        return [(p, 0)]
    t = np.gradient(p[:, :2], axis=0)
    t /= np.maximum(1e-6, np.hypot(*t.T))[:, None]
    mid = p[:, :2] + np.c_[t[:, 1], -t[:, 0]] * ((p[:, 2] + p[:, 4]) / 2)[:, None]      # (the way out, as src/world/hml/walks.js reads a line)
    n = len(p)
    say = np.where(np.hypot(p[:, 0] - OLD[0], p[:, 1] - OLD[1]) < OLD[2], 1, 0)
    q = shapely.points(p[:, :2])
    if street:
        a, b = TS.query(q, predicate='dwithin', distance=9)
        best = {}
        for i, j in zip(a, b):
            g, v, side = street[j]
            d = q[i].distance(g)
            if d < best.get(i, (99,))[0]:
                s = g.project(q[i])
                c, e = g.interpolate(max(0, s - 1)), g.interpolate(min(g.length, s + 1))
                right = (e.x - c.x) * (q[i].y - c.y) - (e.y - c.y) * (q[i].x - c.x) > 0      # (x east, z south)
                if side == 'both' or (side == 'right') == right:
                    best[i] = (d, v)
        for i, (d, v) in best.items():
            say[i] = v
    a, b = TW.query(shapely.points(mid), predicate='dwithin', distance=2.2)
    best = {}
    for i, j in zip(a, b):
        d = Point(mid[i]).distance(walk[j][0])
        if d < best.get(i, (99,))[0]:
            best[i] = (d, walk[j][1])
    for i, (d, v) in best.items():
        say[i] = v
    # one paving for 25 m and more of it
    m = min(25, n)
    votes = np.stack([uniform_filter1d((say == c).astype(float), m, mode='nearest') for c in range(3)])
    say = votes.argmax(0)
    c = np.r_[0, np.flatnonzero(np.diff(say)) + 1, n]
    if len(c) > 2 and np.diff(c).min() < 12:
        return [(p, int(np.bincount(say).argmax()))]
    return [(p[max(0, a - 1):b], int(say[a])) for a, b in zip(c, c[1:])]


def thin(p):
    """the points that matter: 2 cm of the line, 7 cm of its widths, 6 mm of its heights"""
    q = p / np.array([0.02, 0.02, 0.07, 0.006, 0.07, 0.009])
    keep = np.zeros(len(p), bool)
    keep[0] = keep[-1] = True
    todo = [(0, len(p) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2:
            continue
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p[a:b + 1, :2], axis=0).T))]
        u = (s / max(1e-9, s[-1]))[:, None]
        d = np.linalg.norm(q[a:b + 1] - (q[a] + (q[b] - q[a]) * u), axis=1)
        j = int(d.argmax())
        if d[j] > 1.4 or s[-1] > 40:
            j = j if d[j] > 1.4 and 0 < j < b - a else (b - a) // 2
            keep[a + j] = True
            todo += [(a, a + j), (a + j, b)]
    return p[keep]


_tiles = {}


def ortho(x, z):
    """The air photo's tile over a point, small: its picture, its corner, its size (a square has 2 by 2 of them, or 4 by 4)."""
    from PIL import Image
    i, j = int((x - W.GRID0) // W.S), int((z - W.GRID0) // W.S)
    f = lambda *k: os.path.join(DATA, 'ortho', '_'.join(map(str, k)) + '.jpg')
    if (i, j) not in _tiles:
        _tiles[i, j] = 4 if os.path.exists(f(i, j, 2, 0)) else 2
    size = W.S / _tiles[i, j]
    a, b = int((x - W.GRID0 - i * W.S) // size), int((z - W.GRID0 - j * W.S) // size)
    k = (i, j, a, b)
    if k not in _tiles:
        _tiles[k] = Image.open(f(*k)).convert('RGB').resize((640, 640)) if os.path.exists(f(*k)) else None
    return _tiles[k], W.GRID0 + i * W.S + a * size, W.GRID0 + j * W.S + b * size, size


def tone():
    """the air photo's colour just behind a line"""
    def at(p):
        t = np.gradient(p[:, :2], axis=0)
        t /= np.maximum(1e-6, np.hypot(*t.T))[:, None]
        # (the grass strip's own middle where there is one, else past the pavement's back)
        o = np.where(p[:, 4] > 0.3, STONE + p[:, 4] / 2, p[:, 2] + 0.5)
        q = p[:, :2] + np.c_[t[:, 1], -t[:, 0]] * o[:, None]
        c = []
        for x, z in q[::3]:
            im, x0, z0, size = ortho(x, z)
            if im is not None:
                c.append(im.getpixel((min(639, int((x - x0) / size * 640)), min(639, int((z - z0) / size * 640)))))
        # (a house's or a tree's shade in the photo is no colour of the ground: sunlit points alone, and a lawn's where there are none)
        c = [q for q in c if sum(q) > 200]
        c = np.median(np.array(c), 0) if len(c) > 2 else np.array([112, 118, 88])
        c = 0.6 * c + 0.4 * np.array([112, 118, 88])
        return tuple(int(v) for v in c)
    return at


def picture(keep, at, path):
    from PIL import Image, ImageDraw
    x0, z0, r = map(float, at.split(','))
    n = 1200
    k = n / (2 * r)
    im = Image.new('RGB', (n, n), (40, 60, 40))
    done = set()
    for x in np.arange(x0 - r, x0 + r + 40, 40):
        for z in np.arange(z0 - r, z0 + r + 40, 40):
            t, a, b, size = ortho(x, z)
            if t is not None and (a, b) not in done:
                done.add((a, b))
                im.paste(t.resize((int(size * k) + 1,) * 2), (int((a - x0 + r) * k), int((b - z0 + r) * k)))
    d = ImageDraw.Draw(im)
    for kind, pav, rgb, p in keep:
        if not (np.abs(p[:, :2] - [x0, z0]) < r + 5).all(1).any():
            continue
        t = np.gradient(p[:, :2], axis=0)
        t /= np.maximum(1e-6, np.hypot(*t.T))[:, None]
        o = np.c_[t[:, 1], -t[:, 0]]
        f = lambda q: [tuple(v) for v in (q - [x0 - r, z0 - r]) * k]
        l, g, e = f(p[:, :2]), f(p[:, :2] + o * p[:, 4:5]), f(p[:, :2] + o * p[:, 2:3])
        for i in range(len(p) - 1):
            d.polygon([g[i], g[i + 1], e[i + 1], e[i]], fill=((255, 120, 190), (120, 190, 255), (255, 190, 90))[pav])
            if p[i, 4] + p[i + 1, 4] > 0:
                d.polygon([l[i], l[i + 1], g[i + 1], g[i]], fill=(90, 220, 90))
            d.line([l[i], l[i + 1]], fill=(255, 255, 0) if p[i, 3] > SEEN else (0, 255, 255), width=2)
    im.save(path)


if __name__ == '__main__':
    main()
