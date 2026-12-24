"""The bridges at their real height: the national road register has none for many of them (footbridges over a main road lay on it),
the laser scan of 2008 has returns off every slab (scan.py's sheets).

`heights()` is a step of ground.py (a minute the first time, the returns over the slabs are kept in HEL_SRC/work).

Every two metres along a bridge the returns over it are looked at: a slab is a tight layer of them, a tree's crown or a passing lorry
is not. The slab's line is that layer, eased and no steeper than a street or a path is, never under what the register gave it. An end
that stands on the ground is at the ground's height, or at the slab's own where the ground some metres off comes up to that (the
model of the ground has the abutment's edge cut away with the bridge; ground.py's `approaches` lays it again). A bridge younger than
the scan keeps the register's line, but is brought up to 5.2 m over a road it crosses where its ends leave it the room, and over the
sea to what the city says of it (OVER_SEA).
"""
import glob
import os
import sys
import zlib
from multiprocessing import get_context

import laspy
import numpy as np
import shapely
from rasterio.features import rasterize
from rasterio.transform import Affine
from scipy import ndimage
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import ground  # noqa: E402

R = 0.5
SLABS = TREE = None


def sheet(f):
    with laspy.open(f) as q:
        h = q.header
        x0, x1, z0, z1 = h.mins[0] - C.E0, h.maxs[0] - C.E0, C.N0 - h.maxs[1], C.N0 - h.mins[1]
        near = TREE.query(shapely.box(x0, z0, x1, z1))
        if not len(near):
            return None
        w, d = int((x1 - x0) / R) + 2, int((z1 - z0) / R) + 2
        on = rasterize(((SLABS[i], 1) for i in near), (d, w), transform=Affine(R, 0, x0, 0, R, z0), dtype='uint8')
        out = []
        for p in q.chunk_iterator(4_000_000):
            x, z = np.asarray(p.x) - C.E0, C.N0 - np.asarray(p.y)
            i, j = ((z - z0) / R).astype(int).clip(0, d - 1), ((x - x0) / R).astype(int).clip(0, w - 1)
            m = (on[i, j] > 0) & (np.asarray(p.classification) != 7)
            out.append(np.stack([x[m], z[m], np.asarray(p.z)[m]], 1))
    return np.concatenate(out)


def layer_of(y, low):
    """The slab's height among some returns: the highest tight layer of them that is over `low`, else nothing."""
    y = np.sort(y[y > low])
    if len(y) < 3:
        return np.nan
    n = np.searchsorted(y, y + 0.35) - np.arange(len(y))
    if n.max() < 3:
        return np.nan
    ok = np.flatnonzero(n >= max(3, 0.45 * n.max()))
    k = ok[-1]
    return float(np.median(y[k:k + n[k]]))


# the water's clearance under the bridges younger than the scan and 1.5 m of slab (the city's notices to boats, 2023: 20 m, 6.9 m, 2.5 m)
OVER_SEA = {'Kruunuvuorensilta': 21.5, 'Finkensilta': 8.4, 'Merihaansilta': 4.2, 'Isoisänsilta': 6.5, 'Crusellinsilta': 6.5, 'Atlantinkatu': 4.2}
STEEP = {False: 0.085, True: 0.16}          # a street's steepest slab, a footway's


def returns(slabs, workers):
    """The scan's returns over the bridges."""
    global SLABS, TREE
    SLABS, TREE = slabs, shapely.STRtree(slabs)
    key = '%08x' % zlib.crc32(b''.join(shapely.to_wkb(slabs)))
    f = f'{ground.WORK}/deckpts-{key}.npy'
    if not os.path.exists(f):
        files = sorted(glob.glob(os.path.join(C.SRC, 'laz', '*.laz')), key=lambda q: -os.path.getsize(q))
        with get_context('fork').Pool(workers) as pool:
            np.save(f, np.concatenate([r for r in pool.imap_unordered(sheet, files) if r is not None]))
    return np.load(f)


def no_steeper(s, y, k):
    """The line under `y` that is nowhere steeper than k."""
    y = y.copy()
    for i in range(1, len(y)):
        y[i] = min(y[i], y[i - 1] + k * (s[i] - s[i - 1]))
    for i in range(len(y) - 2, -1, -1):
        y[i] = min(y[i], y[i + 1] + k * (s[i + 1] - s[i]))
    return y


def heights(D, links, G, workers=3):
    line = [shapely.LineString(o['pts'][:, :2]) for o in D]
    P = returns(np.array([g.buffer(float(np.median(o['hw'])), cap_style='flat') for g, o in zip(line, D)], object), workers)
    pts = cKDTree(P[:, :2])
    under = [r for r in links if r['lvl'] < 1 and not r['foot'] and r['w'] >= 3]
    ug = np.array([shapely.LineString(r['pts'][:, :2]) for r in under], object)
    ut = shapely.STRtree(ug)
    n_scan = n_new = 0
    rise = []
    for o, g in zip(D, line):
        p, t, hw, was = o['pts'], o['t'], o['hw'], o['pts'][:, 2].copy()
        steep = STEEP[bool(o['foot'])]
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]
        got = np.full(len(p), np.nan)
        for i in range(len(p)):
            k = pts.query_ball_point(p[i, :2], 3.2 + hw[i])
            if k:
                q = P[k]
                v = q[:, :2] - p[i, :2]
                a, c = v @ t[i], v[:, 0] * -t[i, 1] + v[:, 1] * t[i, 0]
                got[i] = layer_of(q[(np.abs(a) < 3) & (np.abs(c) < hw[i] - 0.3), 2], was[i] - 0.7)
        ok = np.isfinite(got)
        # (over open ground a slab that is not in the scan reads as the ground under it: only what stands clear of that counts there)
        flat = np.abs(got - G.at(p[:, :2])) < 0.5
        end = [None, None]
        if (ok & ~flat).sum() >= max(2, (0.5 if len(p) > 12 else 0.3) * len(p)) and o['name'] not in OVER_SEA:
            n_scan += 1
            use = np.flatnonzero(ok & (~flat | (np.minimum(s, s[-1] - s) < 6)))
            y = np.interp(s, s[use], got[use])
            y = no_steeper(s, ndimage.median_filter(y, 5, mode='nearest'), steep if s[-1] > 12 else 0.05)
            y = np.maximum(y, was - 0.4)
            for e, i0, u in ((0, 0, -t[0]), (1, len(p) - 1, t[-1])):
                near = np.abs(s - s[i0]) < 7
                if o['joint'][e] and (ok & near).any():
                    top = float(np.median(got[ok & near]))
                    off = G.at(p[i0, :2] + u * np.arange(8, 27, 3.0)[:, None])
                    if top > was[i0] + 0.3 and off.max() > top - 1.5:
                        end[e] = min(top, float(off.max()) + 1.0)
        else:
            y = was.copy()
            if o['name'] in OVER_SEA and o['wet']:
                # (a long low arch: a hundredth and more up from each end to the middle)
                a, b = max(was[0], 1.8), max(was[-1], 1.8)
                f = s / s[-1]
                y = a + (b - a) * f + (OVER_SEA[o['name']] - (a + b) / 2) * np.sin(np.pi * f) ** (0.8 if s[-1] > 600 else 1.0)
                end = [float(a) if o['joint'][0] else None, float(b) if o['joint'][1] else None]
            need = np.full(len(p), -99.0)
            for j in ut.query(g, predicate='intersects'):
                q = g.intersection(ug[j])
                for m in getattr(q, 'geoms', [q]):
                    if m.is_empty:
                        continue
                    at = g.project(m.centroid)
                    if min(at, s[-1] - at) > 6:
                        clear = float(G.at(np.array([m.centroid.coords[0]]))[0]) + 5.2
                        need = np.maximum(need, np.where(np.abs(s - at) < under[j]['w'] / 2 + 1.5, clear, -99))
            lift = (need - y).max()
            if lift > 0.3:
                k = int(np.argmax(need - y))
                reach = [s[k], s[-1] - s[k]]
                lift = min([lift] + [r * steep for r, joint in zip(reach, o['joint']) if joint])
                f = np.ones(len(p))
                if o['joint'][0]:
                    f = np.minimum(f, s / max(reach[0], 1))
                if o['joint'][1]:
                    f = np.minimum(f, (s[-1] - s) / max(reach[1], 1))
                f = f.clip(0, 1)
                y = y + lift * (3 * f ** 2 - 2 * f ** 3)
                n_new += 1
        # down to the ground at the ends that stand on it: as steep as a flight of steps for a footbridge, as a ramp for a street
        for e, i0 in ((0, 0), (1, len(p) - 1)):
            if o['joint'][e]:
                d = np.abs(s - s[i0])
                y0 = was[i0] if end[e] is None else end[e]
                most = steep if end[e] is not None else 0.5 if o['foot'] else 0.12
                y = np.minimum(y, y0 + 0.05 + d * most)
                w = np.clip(1 - d / 5, 0, 1)
                y = y * (1 - w) + (y0 + np.clip(y - y0, -0.15, d * most)) * w
        if len(y) > 6:
            e = np.clip(np.minimum(s, s[-1] - s) / 6, 0, 1)
            y = y * (1 - e) + ndimage.gaussian_filter1d(y, 1.6, mode='nearest') * e
        rise.append(float((y - was).max()))
        p[:, 2] = y
        o['was'] = was
    # two bridges that go on in one another meet at one height
    ends = {}
    for i, o in enumerate(D):
        for e in (0, -1):
            if not o['joint'][e]:
                ends.setdefault(tuple(np.round(o['pts'][e, :2] / 1.5).astype(int)), []).append((i, e))
    for q in ends.values():
        if len(q) < 2:
            continue
        v = float(np.mean([D[i]['pts'][e, 2] for i, e in q]))
        for i, e in q:
            p = D[i]['pts']
            s = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]
            d = s if e == 0 else s[-1] - s
            p[:, 2] += (v - p[e, 2]) * np.clip(1 - d / max(12, abs(v - p[e, 2]) / 0.06), 0, 1)
    print(len(D), 'bridges,', len(P), 'returns;', n_scan, 'by the scan,', n_new, 'younger ones lifted over a road; raised by',
          np.percentile(rise, [50, 75, 90, 99]).round(2), 'm at their highest')
