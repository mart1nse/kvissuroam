#!/usr/bin/env python3
"""The Land Board's sheets of a city's edge and of the town attached to it, as one set of sources in the city's frame.

  ATTACH=rongu python3 -I tools/attach/sources.py RAW OUT

RAW: dtm/<sheet>_dtm_1m.tif (both places), etak/*.shp and etak_e/*.shp (the whole country's), b3/**/*.obj (+ .fwt; houses and
roofed areas of every municipality of both places) and veg/**/*.gpkg. OUT gets what tools/bake/bake.py reads: dtm_*.tif,
etak_bbox.json, hooned_lod2-*.obj, katusealused_lod1-*.obj, vegetatsioon-*.gpkg. The town's are moved by its shift and kept on
its own side of the join; the two grounds run into one another over `blend` metres each side of it, and the highway's two ends
meet in one point.
"""
import glob
import json
import os
import sys

import fiona
import numpy as np
import rasterio
from rasterio.transform import from_origin
from scipy import ndimage
from shapely.affinity import translate
from shapely.geometry import LineString, box, mapping, shape

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bake')]
from town import E0, GRID0, N0, SECTOR, is_town, load  # noqa

T = load()
RAW, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
dE, dN, dH = T['shift']['dE'], T['shift']['dN'], T['shift']['dH']
J = T['join']
sq = T['new'] + T['touched']
PAD = 300.0
X0, X1 = GRID0 + min(a for a, _ in sq) * SECTOR - PAD, GRID0 + (max(a for a, _ in sq) + 1) * SECTOR + PAD
Z0, Z1 = GRID0 + min(b for _, b in sq) * SECTOR - PAD, GRID0 + (max(b for _, b in sq) + 1) * SECTOR + PAD
EAST = J.get('side') == 'east'
TZ1 = min(Z1, J.get('z1', 1e9))
TOWN = box(E0 + J['x'], N0 - TZ1, E0 + X1, N0 - J['z0']) if EAST else box(E0 + X0, N0 - TZ1, E0 + J['x'], N0 - J['z0'])   # the town's side, in the city's coordinates
CITY = box(E0 + X0, N0 - Z1, E0 + X1, N0 - Z0).difference(TOWN)


# ---------------------------------------------------------------- the ground
def ground(de, dn, dh):
    """The 1 m terrain over the rectangle, read `de`, `dn` away from where it is to lie."""
    w, h = int(X1 - X0), int(Z1 - Z0)
    D = np.full((h, w), np.nan, 'float32')
    left, top = E0 + X0 - de, N0 - Z0 - dn
    for path in sorted(glob.glob(f'{RAW}/dtm/*_dtm_1m.tif')):
        with rasterio.open(path) as ds:
            b = ds.bounds
            xa, xb, ya, yb = max(left, b.left), min(left + w, b.right), max(top - h, b.bottom), min(top, b.top)
            if xa >= xb or ya >= yb:
                continue
            a = ds.read(1, window=rasterio.windows.from_bounds(xa, ya, xb, yb, ds.transform)).astype('float32')
            a[a < -100] = np.nan
            r, c = int(round(top - yb)), int(round(xa - left))
            D[r:r + a.shape[0], c:c + a.shape[1]] = a + dh
    return D


city, town = ground(0, 0, 0), ground(dE, dN, dH)
xs, zs = np.arange(X0, X1) + 0.5, np.arange(Z0, Z1) + 0.5
wx = np.clip((J['blend'] + (xs - J['x'] if EAST else J['x'] - xs)) / (2 * J['blend']), 0, 1)            # 1 the town's, 0 the city's
wz = np.clip((zs - (J['z0'] - 200)) / 400, 0, 1) * np.clip((J.get('z1', 1e9) + 200 - zs) / 400, 0, 1)
W = ((wx * wx * (3 - 2 * wx))[None, :] * (wz * wz * (3 - 2 * wz))[:, None]).astype('float32')
k = int(np.argmin(np.abs(xs - J['x'])))
print('missing', np.isnan(city[W < 1]).sum(), np.isnan(town[W > 0]).sum())
D = np.where(W <= 0, city, np.where(W >= 1, town, np.nan_to_num(city, nan=0) * (1 - W) + np.nan_to_num(town, nan=0) * W))
D[(W > 0) & (W < 1) & (np.isnan(city) | np.isnan(town))] = np.nan


# ---------------------------------------------------------------- two carriageways into one road
def at_x(line, x):
    """The z of a line (points in the city's frame, x rising) at each x."""
    p = np.array(line)
    return np.interp(x, p[:, 0], p[:, 1])


def carriageways():
    """Each carriageway of the highway as one line by its number (soidutee), in the city's frame, x rising, with its width."""
    got = {}
    with fiona.open(next(p for p in glob.glob(f'{RAW}/etak/**/E_501_tee_j.shp', recursive=True))) as src:
        for f in src.filter(bbox=(E0 + J['merge']['x0'] - 900, N0 - Z1, E0 + J['x'] + 900, N0 - Z0)):
            if f['properties'].get('tee') == J['merge']['tee']:
                got.setdefault(f['properties']['soidutee'], []).extend((c[0] - E0, N0 - c[1]) for c in f['geometry']['coordinates'])
    return {k: sorted(v) for k, v in got.items()}


if J.get('merge'):
    M, WAYS = J['merge'], carriageways()
    json.dump([[k, v] for k, v in WAYS.items()], open(f'{OUT}/ways.json', 'w'))                # (ortho.py takes them out of the photo)
    lo, hi = sorted(WAYS.values(), key=lambda p: float(at_x(p, M['x0'])))
    EDGE = 7.0
    c0, c1 = int(M['x0'] - 60 - X0), int(J['x'] - X0)
    za, zb = at_x(lo, xs[c0:c1]), at_x(hi, xs[c0:c1])
    for i, c in enumerate(range(c0, c1)):                        # (the ditch between them filled: level from the one to the other)
        r0, r1 = int(za[i] - EDGE - Z0), int(zb[i] + EDGE - Z0)
        ha, hb = (np.median(D[int(z - Z0) - 2:int(z - Z0) + 3, max(c - 3, 0):c + 4]) for z in (za[i], zb[i]))
        full = np.linspace(ha, hb, r1 - r0)
        k = min(1.0, (c - c0) / 60)
        D[r0:r1, c] = D[r0:r1, c] * (1 - k) + full * k


def merged(got):
    """The highway past merge.x0: its two carriageways drawn together piece by piece, then one road to the join."""
    kept, like = [], {}
    cut = box(E0 + X0, N0 - Z1, E0 + M['x0'], N0 - Z0)
    for p, g, tw in got:
        if tw or p.get('tee') != M['tee']:
            kept.append([p, g, tw])
            continue
        like[p['soidutee']] = p
        g = g.intersection(cut)
        kept += [[p, q, tw] for q in getattr(g, 'geoms', [g]) if q.geom_type == 'LineString' and q.length > 0.5]
    n = 10
    X = np.linspace(M['x0'], M['x1'], n + 1)
    mid = lambda x: (at_x(lo, x) + at_x(hi, x)) / 2  # noqa
    for no, line in WAYS.items():
        side, w0 = np.sign(at_x(line, M['x0']) - mid(M['x0'])), like[no]['laius']
        for a, b in zip(X, X[1:]):
            x = np.linspace(a, b, 4)
            u = np.clip((x - M['x0']) / (M['x1'] - M['x0']), 0, 1)
            u = u * u * (3 - 2 * u)
            z = mid(x) + (at_x(line, x) - mid(x)) * (1 - u) + side * M['w'] / 4 * u
            um = float(u[1] + u[2]) / 2
            kept.append([dict(like[no], laius=round(w0 * (1 - um) + M['w'] / 2 * um, 1)), LineString(list(zip(E0 + x, N0 - z))), False])
    x = np.linspace(M['x1'], J['x'], 5)
    kept.append([dict(like[min(like)], laius=M['w'], liiklus=10, liiklus_t='Kahesuunaline'), LineString(list(zip(E0 + x, N0 - mid(x)))), False])
    return kept


with rasterio.open(f'{OUT}/dtm_{T["name"]}.tif', 'w', driver='GTiff', width=D.shape[1], height=D.shape[0], count=1, dtype='float32', crs='EPSG:3301', nodata=-9999,
                   transform=from_origin(E0 + X0, N0 - Z0, 1, 1), compress='deflate', tiled=True) as ds:
    ds.write(np.where(np.isnan(D), -9999, D).astype('float32'), 1)
print('ground', D.shape)

# ---------------------------------------------------------------- roads, water, land, buildings
bb = CITY.union(TOWN).bounds
out, ends = {}, []
for path in sorted(glob.glob(f'{RAW}/etak/**/*.shp', recursive=True) + glob.glob(f'{RAW}/etak_e/**/*.shp', recursive=True)):
    key = os.path.basename(path)[:-4]
    got = []
    with fiona.open(path) as src:
        for where, de, dn, side in ((bb, 0, 0, CITY), ((TOWN.bounds[0] - dE, TOWN.bounds[1] - dN, TOWN.bounds[2] - dE, TOWN.bounds[3] - dN), dE, dN, TOWN)):
            for f in src.filter(bbox=where):
                g = translate(shape(f['geometry']), de, dn) if de or dn else shape(f['geometry'])
                if not g.is_valid:
                    g = g.buffer(0)
                if not g.within(side):
                    if key == 'E_401_hoone_ka' and not side.contains(g.representative_point()):
                        continue                                                  # (a house is on one side or the other)
                    g = g if key == 'E_401_hoone_ka' else g.intersection(side)
                if g.is_empty or (g.geom_type == 'GeometryCollection' and not [q for q in g.geoms if q.geom_type.split('Multi')[-1] == shape(f['geometry']).geom_type.split('Multi')[-1]]):
                    continue
                for q in (getattr(g, 'geoms', [g]) if g.geom_type.startswith('Multi') or g.geom_type == 'GeometryCollection' else [g]):
                    if q.geom_type in ('LineString', 'Polygon', 'Point'):
                        got.append([dict(f['properties']), q, bool(de)])
    if key == 'E_501_tee_j':
        # the highway: its two ends at the join put into one point, the town's drawn over to it within 60 m
        if J.get('merge'):
            got = merged(got)
        at = lambda c: abs(c[0] - (E0 + J['x'])) < 0.01
        mine = [(i, e) for i, (p, g, tw) in enumerate(got) if p.get('nimetus') == (J.get('town_road', J['road']) if tw else J['road']) for e in (0, -1) if at(g.coords[e])]
        a, b = [m for m in mine if not got[m[0]][2]][0], [m for m in mine if got[m[0]][2]][0]
        pa, pb = got[a[0]][1].coords[a[1]], got[b[0]][1].coords[b[1]]
        print('the highway at the join: x', J['x'], 'z', round(N0 - pa[1], 2), 'and', round(N0 - pb[1], 2), 'widths', got[a[0]][0]['laius'], got[b[0]][0]['laius'])
        g = got[b[0]][1]
        cs = []
        for c in g.coords:
            d = np.hypot(c[0] - pb[0], c[1] - pb[1])
            cs.append((c[0], c[1] + (pa[1] - pb[1]) * max(0.0, 1 - d / 60)))
        got[b[0]][1] = LineString(cs)
        out['join'] = {'x': J['x'], 'z': round(N0 - pa[1], 2)}
    out[key] = [{'p': p, 'g': mapping(g), **({'t': 1} if tw else {})} for p, g, tw in got]
    print(key, len(got), 'of the town', sum(tw for _, _, tw in got))
json.dump({k: v for k, v in out.items() if k != 'join'}, open(f'{OUT}/etak_bbox.json', 'w'), default=str)

# ---------------------------------------------------------------- houses
for path in sorted(glob.glob(f'{RAW}/b3/**/*.obj', recursive=True)):
    name = os.path.basename(path)[:-4]
    mun = name.split('-', 1)[1]
    off = [float(l.split()[3]) for l in open(path[:-4] + '.fwt').read().strip().splitlines()]
    V, groups, cur = [], {}, None
    for line in open(path):
        if line.startswith('v '):
            V.append([float(q) for q in line.split()[1:4]])
        elif line.startswith('usemtl'):
            cur = groups.setdefault(line.split()[1], [])
        elif line.startswith('f '):
            cur.append([int(q.split('/')[0]) - 1 for q in line.split()[1:]])
    V = np.array(V) + off
    for tw in (False, True):
        if tw and mun not in T['files']:
            continue
        P = V + (dE, dN, dH) if tw else V
        lines, n = [], 0
        for m, faces in groups.items():
            if not faces:
                continue
            ids = sorted({i for f in faces for i in f})
            c = P[ids].mean(0)
            x, z = c[0] - E0, N0 - c[1]
            if not (X0 < x < X1 and Z0 < z < Z1) or bool(is_town(T, x, z)) != tw:
                continue
            at = {i: n + k + 1 for k, i in enumerate(ids)}
            lines += [f'v {P[i][0] - E0:.4f} {P[i][1] - N0:.4f} {P[i][2]:.4f}' for i in ids] + [f'usemtl {m}'] + ['f ' + ' '.join(str(at[i]) for i in f) for f in faces]
            n += len(ids)
        if not lines:
            continue
        o = f'{OUT}/{name}{"_town" if tw else ""}'
        open(o + '.obj', 'w').write('\n'.join(lines) + '\n')
        open(o + '.fwt', 'w').write(f'1 0 0 {E0}\n0 1 0 {N0}\n0 0 1 0.0\n')
        print(os.path.basename(o), sum(l.startswith('usemtl') for l in lines))

# ---------------------------------------------------------------- single trees
for path in sorted(glob.glob(f'{RAW}/veg/**/*.gpkg', recursive=True)):
    mun = os.path.basename(path)[:-5].split('-', 1)[1]
    for tw in (False, True):
        if tw and not any(mun.startswith(f) for f in T['files']):
            continue
        de, dn = (dE, dN) if tw else (0, 0)
        with fiona.open(path, layer='yksikpuud_keskpunkt') as src:
            schema = {'geometry': 'Point', 'properties': {'puu_id': 'int', 'korgus': 'float', 'puukroon': 'float', 'puutyyp': 'str'}}
            recs = []
            for f in src.filter(bbox=(E0 + X0 - de, N0 - Z1 - dn, E0 + X1 - de, N0 - Z0 - dn)):
                x, y = f['geometry']['coordinates'][:2]
                if bool(is_town(T, x + de - E0, N0 - y - dn)) != tw:
                    continue
                p = f['properties']
                recs.append({'geometry': {'type': 'Point', 'coordinates': (x + de, y + dn)}, 'properties': {'puu_id': int(p['puu_id']), 'korgus': float(p['korgus'] or 8), 'puukroon': float(p['puukroon'] or 4), 'puutyyp': p['puutyyp']}})
        if recs:
            o = f'{OUT}/vegetatsioon-{mun}{"_town" if tw else ""}.gpkg'
            if os.path.exists(o):
                os.remove(o)
            with fiona.open(o, 'w', driver='GPKG', layer='yksikpuud_keskpunkt', crs='EPSG:3301', schema=schema) as dst:
                dst.writerecords(recs)
        print(mun, 'town' if tw else 'city', 'trees', len(recs))
