"""The road network with real widths, lanes and bridge decks: Digiroad 2025's links over the city's own street polygons.

    python3 -I tools/hel/roads.py          (1 minute; writes HEL_SRC/work/roads.pkl)

A link is a road's centre line between two junctions, with its name, class, direction and its real height along it. The register of
public areas (YLRE, Helsinki) has every street's carriageway as a polygon with the real kerbs for edges: a link inside one gets that
polygon's width, and its line is moved to the polygon's middle, so what is painted down the middle of a street stands in its middle.
Elsewhere the width is Digiroad's own class of widths (3 to 5 m, 5 to 8 m, over 8 m).

The bridges (`decks`) take their height from the links' own, brought level with the ground at each end; tools/hel/ground.py lays the
approaches to them.
"""
import os
import pickle
import sys

import numpy as np
import pyogrio
import rasterio.features
import shapely
from affine import Affine
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

DR = os.path.join(C.SRC, 'dr')
WORK = os.path.join(C.SRC, 'work')
FOOT = {8, 9}
SKIP = {13, 14, 15, 21, 22}             # openings in a motorway's median, detours for abnormal loads, ferries
MOTORWAY, DUAL, ROUND, RAMP, SERVICE, TRACK = 1, 2, 5, 6, 10, 12


def read(layer, columns=None):
    a = C.outline().buffer(700).bounds
    m, _, g, d = pyogrio.raw.read(f'{DR}/{layer}.shp', columns=columns, bbox=(a[0] + C.E0, C.N0 - a[3], a[2] + C.E0, C.N0 - a[1]))
    return shapely.from_wkb(g), dict(zip(m['fields'], d))


def kind(link, cls):
    if link == MOTORWAY or cls == 1:
        return 'Põhimaantee'
    if link == RAMP:
        return 'Ramp või ühenduste'
    if cls in (2, 3):
        return 'Tugimaantee'
    if link in (SERVICE, 11, 7):
        return 'Muu tee'
    if link == TRACK or cls == 7:
        return 'Muu tee'
    return 'Tänav'


def widths(P, ids, W):
    """How wide the street polygons are across each station of each line, and how far off the line their middle lies."""
    sq = np.floor((P[:, :2] - C.G0) / C.S).astype(int)
    key = sq[:, 0] * 1000 + sq[:, 1]
    left, right = np.full(len(P), np.nan), np.full(len(P), np.nan)
    drive = C.layer('ylre')
    is_road = np.array([a == 'Ajorata' and b in ('Ajorata', 'Ajorata muu') for a, b in zip(drive.p['paatyyppi'], drive.p['alatyyppi'])])
    van = C.layer('van_drive')                       # (Vantaa's, tools/hel/vantaa.py)
    R, PAD = 0.25, 20.0
    t = np.arange(0, 15, R)
    for k in np.unique(key):
        m = np.flatnonzero(key == k)
        sx, sz = sq[m[0]]
        b = C.box(sx, sz, PAD)
        j = drive.at(b)
        shapes = [*drive.g[j[is_road[j]]], *van.g[van.at(b)]]
        if not shapes:
            continue
        n = int((C.S + 2 * PAD) / R)
        x0, z0 = C.G0 + sx * C.S - PAD, C.G0 + sz * C.S - PAD
        a = rasterio.features.rasterize([(g, 1) for g in shapes], out_shape=(n, n), transform=Affine(R, 0, x0, 0, R, z0), dtype='uint8')
        for side, out in ((1, left), (-1, right)):
            x = P[m, 0, None] - side * P[m, 3, None] * t
            z = P[m, 1, None] + side * P[m, 2, None] * t
            v = a[np.clip(((z - z0) / R).astype(int), 0, n - 1), np.clip(((x - x0) / R).astype(int), 0, n - 1)] > 0
            out[m] = np.where(v[:, 0], np.argmin(np.c_[v, np.zeros(len(m), bool)], 1) * R, np.nan)
    return left, right


def line(p):
    return shapely.LineString(p)


def bridged(links):
    """The bridges the register has not, or has as a street under another one: OpenStreetMap's, their stretch of a link cut out as one."""
    O = pickle.load(open(os.path.join(C.SRC, 'osm', 'hel.pkl'), 'rb'))
    no = {'footway', 'path', 'cycleway', 'pedestrian', 'corridor', 'platform', 'steps', 'construction', 'proposed', 'track', 'bridleway'}
    B = [shapely.LineString(q) for q, t in O['w'] if t.get('bridge', 'no') != 'no' and t.get('highway') and t['highway'] not in no and len(q) > 1]
    B = [b for b in B if b.length >= 14]
    cut, lens = {}, 0.0
    flat = [shapely.LineString(r['pts'][:, :2]) for r in links]
    ids = np.array([i for i, r in enumerate(links) if not r['foot']])
    tree = shapely.STRtree([flat[i] for i in ids])
    up = np.array([links[i]['lvl'] >= 1 for i in ids])
    for b in B:
        k = tree.query(b.buffer(5.0, cap_style='flat'), predicate='intersects')
        on = {}
        for j in k:
            i, l = int(ids[j]), flat[ids[j]]
            c = shapely.get_coordinates(shapely.segmentize(b, 2.0))
            d = shapely.distance(l, shapely.points(c))
            near = c[d < 3.4]
            if len(near) < 3:
                continue
            m = shapely.line_locate_point(l, shapely.points(near))
            if m.max() - m.min() > 0.8 * np.hypot(*(near[-1] - near[0])) and m.max() - m.min() > 4:
                on[j] = (i, float(m.min()), float(m.max()))
        if not on or sum(v[2] - v[1] for j, v in on.items() if up[j]) > 0.5 * b.length:
            continue
        for j, (i, a, e) in on.items():
            if not up[j]:
                cut.setdefault(i, []).append((a, e))
                lens += e - a
    out = []
    for i, r in enumerate(links):
        if i not in cut:
            out.append(r)
            continue
        L, p = flat[i].length, r['pts']
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]
        a, e = min(c[0] for c in cut[i]), max(c[1] for c in cut[i])
        a, e = 0.0 if a < 6 else a, L if e > L - 6 else e
        at = [0.0] + ([a] if a > 0 else []) + ([e] if e < L else []) + [L]
        for u, v in zip(at[:-1], at[1:]):
            d = np.r_[u, s[(s > u + 0.05) & (s < v - 0.05)], v]
            q = dict(r)
            q['pts'] = np.c_[tuple(np.interp(d, s, p[:, c]) for c in range(3))]
            if u >= a and v <= e:
                q['lvl'] = 1
            out.append(q)
    print(len(cut), 'links bridged after OpenStreetMap,', round(lens), 'm')
    return out


def main():
    g, F = read('DR_LINKKI_K')
    zone = shapely.union_all([C.box(i, j) for i, j in C.squares()]).buffer(-0.01)
    shapely.prepare(zone)
    flat = C.to_game(g)
    keep = shapely.intersects(zone, flat) & ~np.isin(F['LINKKITYYP'], list(SKIP))
    g, flat = g[keep], flat[keep]
    F = {k: v[keep] for k, v in F.items()}
    ids = {k: i for i, k in enumerate(F['LINK_ID'])}
    print(len(g), 'links')

    def by_link(layer, pick=np.median):
        _, q = read(layer, ['LINK_ID', 'ARVO'] + (['VAIK_SUUNT'] if 'LUKU' in layer else []))
        out = {}
        for a, b, *c in zip(q['LINK_ID'], q['ARVO'], *([q['VAIK_SUUNT']] if 'VAIK_SUUNT' in q else [])):
            if a in ids:
                out.setdefault(ids[a], []).append((b, *c) if c else b)
        return out
    W, LN = by_link('DR_LEVEYS_K'), by_link('DR_KAISTOJEN_LUKUMAARA_K')

    # stations every 4 m of every drivable link: x, z and the way it runs
    st, own = [], []
    for i, l in enumerate(flat):
        if F['LINKKITYYP'][i] in FOOT:
            continue
        L = l.length
        d = np.arange(min(2.0, L / 2), L, 4.0)
        p = shapely.get_coordinates(shapely.line_interpolate_point(l, d))
        q = shapely.get_coordinates(shapely.line_interpolate_point(l, np.minimum(d + 0.5, L))) - shapely.get_coordinates(shapely.line_interpolate_point(l, np.maximum(d - 0.5, 0)))
        q /= np.maximum(np.hypot(q[:, 0], q[:, 1]), 1e-9)[:, None]
        st.append(np.c_[p, q, d])
        own.append(np.full(len(d), i))
    st, own = np.concatenate(st), np.concatenate(own)
    left, right = widths(st, own, None)
    # what is gravel: the region's land cover has a class of its own for an unpaved road (Digiroad's surface says only 'paved')
    soft = C.layer('mp_paallystamaton_tie')
    hit = np.zeros(len(st), bool)
    hit[np.unique(soft.tree.query(shapely.points(st[:, :2]), predicate='within')[0])] = True
    loose = np.bincount(own, hit, len(g)) > 0.5 * np.maximum(1, np.bincount(own, minlength=len(g)))
    print(len(st), 'stations,', np.isfinite(left).sum(), 'on a street polygon')

    links, first = [], np.searchsorted(own, np.arange(len(g) + 1))
    measured = 0
    for i in range(len(g)):
        ty, cls = int(F['LINKKITYYP'][i]), int(F['TOIMINN_LK'][i])
        xyz = shapely.get_coordinates(g[i], include_z=True)
        pts = np.c_[xyz[:, 0] - C.E0, C.N0 - xyz[:, 1], xyz[:, 2]]
        way = int(F['AJOSUUNTA'][i])
        if way == 3:
            pts = pts[::-1]
        r = {'name': F['TIENIMI_SU'][i] or '', 'sv': F['TIENIMI_RU'][i] or '', 'ty': ty, 'cls': cls, 'lvl': int(F['SILTA_ALIK'][i]), 'one': way != 2, 'town': int(F['KUNTAKOODI'][i]),
             'mtk': int(F['MTK_TIE_LK'][i]), 'foot': ty in FOOT, 'gravel': bool(loose[i])}
        if not r['foot']:
            r['type'] = kind(ty, cls)
            c = [v / 100 for v in W.get(i, []) if v not in (250,)]
            w = float(np.median(c)) if c else {1: 11.0, 2: 8.0, 3: 6.5, 4: 6.5}.get(cls, 5.0 if ty != TRACK else 3.5)
            if ty == RAMP:
                w = min(max(w, 5.5), 7.0)
            if ty == TRACK:
                w = min(w, 3.5)
            a, b = first[i], first[i + 1]
            l, q = left[a:b], right[a:b]
            ok = np.isfinite(l)
            r['real'] = False
            if ok.sum() >= 2 and ok.mean() > 0.5:
                full = l + q
                med = float(np.nanpercentile(full, 35))                       # (a junction's mouth reads wide: the lower part of them)
                good = ok & (np.abs(full - med) < max(1.0, 0.18 * med)) & (full < 28)
                if good.sum() >= 2 and 2.4 <= med <= 26:
                    w = float(np.median(full[good]))
                    r['real'] = True
                    measured += 1
                    off = np.interp(st[a:b, 4], st[a:b, 4][good], ((l - q) / 2)[good])
                    if len(off) >= 5:
                        off = ndimage.uniform_filter1d(ndimage.median_filter(off, 5, mode='nearest'), 5, mode='nearest')
                    if np.abs(off).max() < 5.0:
                        L = flat[i].length
                        fade = np.clip(np.minimum(st[a:b, 4], L - st[a:b, 4]) / 8.0, 0, 1)
                        x = st[a:b, 0] - st[a:b, 3] * off * fade
                        z = st[a:b, 1] + st[a:b, 2] * off * fade
                        c0 = shapely.get_coordinates(flat[i])
                        dz = np.r_[0, np.cumsum(np.hypot(*np.diff(c0, axis=0).T))]
                        y = np.interp(st[a:b, 4], dz, xyz[:, 2])
                        mid = np.c_[x, z, y]
                        pts = np.r_[[np.r_[c0[0], xyz[0, 2]]], mid, [np.r_[c0[-1], xyz[-1, 2]]]]
                        s2 = shapely.simplify(line(pts[:, :2]), 0.15)
                        cc = shapely.get_coordinates(s2)
                        dd = np.r_[0, np.cumsum(np.hypot(*np.diff(pts[:, :2], axis=0).T))]
                        at = shapely.line_locate_point(line(pts[:, :2]), shapely.points(cc))
                        pts = np.c_[cc, np.interp(at, dd, pts[:, 2])]
                        if way == 3:
                            pts = pts[::-1]
            r['w'] = w
            ln = LN.get(i)
            if ln:
                both = [v for v, s in ln if s == 1]
                r['lanes'] = int(max(both)) if both else int(max([v for v, s in ln if s == 2] or [1]) + max([v for v, s in ln if s == 3] or [1])) if way == 2 else int(max(v for v, s in ln))
        r['pts'] = pts
        links.append(r)
    print(measured, 'drivable links with a real width; the others by class')
    os.makedirs(WORK, exist_ok=True)
    links = bridged(links)
    pickle.dump(links, open(f'{WORK}/links.pkl', 'wb'))


if __name__ == '__main__':
    main()
