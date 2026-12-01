"""Invisible walls out of the obstacle field: CITY=tallinn python3 tools/bake/free_field.py DATA ETAK_DIR [--write] [--near=x,z,r]

Martin, 1 Dec 2026 ("make sure all other overpasses on the big junctions ... are smooth when you drive on them"): a test
drive along every road found 143 roads in Tallinn that run into a wall nobody can see, Laagna tee under Smuuli tee for a
kilometre. The map's squares keep the obstacle field of the bake that made them, and in that bake the land outside the
map's edge of the day was solid (bake.py: `outside = wb.difference(poly_en)`). The edge has since moved out (the
lilac land, the gap fill, the ring) and some squares were never baked again: their field still holds the old outside
as a block, straight-edged, with no house in it.

Here a solid patch of the field that lies inside today's edge, is not under any ETAK building or wall (the bake's own
solids, surface.solid_shapes) and is bigger than 1000 m2 is such a block: the field there is made again from what the
bake would put there today (ETAK buildings and walls, the square's tree trunks, the edge as it is now) and taken over
12 m round the block, where the old field still counted from it. The rest of the square is kept as it is.
"""
import gzip
import json
import os
import struct
import sys

import numpy as np
import shapefile
from scipy import ndimage
from shapely.geometry import LineString, Polygon, box, shape
from shapely.ops import unary_union
from shapely.strtree import STRtree
import shapely.affinity

from config import E0, N0
import surface as SF
import terrain as T

DATA, ETAK = sys.argv[1], sys.argv[2]
WRITE = '--write' in sys.argv
NEAR = next(([float(v) for v in a[7:].split(',')] for a in sys.argv if a.startswith('--near=')), None)
meta = json.load(open(f'{DATA}/meta.json'))
S, G0 = meta['sector']['size'], meta['sector']['grid0']
DN, RES = meta['sdf']['n'], meta['sdf']['res']
DMIN, DSPAN = meta['sdf']['min'], meta['sdf']['max'] - meta['sdf']['min']
MARGIN, FINE = 16.0, 0.25
MIN_AREA = 1000.0       # m2: a solid patch with no house under it and smaller than this is left alone (a house the 3D map has and ETAK no longer)
REACH = 12.0            # m round a block where the old field still counted from it (the field's top is 12 m)

edge_en = Polygon([(E0 + x, N0 - z) for x, z in meta['boundary']]).buffer(0)
xs = [p[0] for p in meta['boundary']]
zs = [p[1] for p in meta['boundary']]
bb_en = (E0 + min(xs) - 100, N0 - max(zs) - 100, E0 + max(xs) + 100, N0 - min(zs) + 100)


def read_solids():
    """ETAK's buildings and walls, as surface.solid_shapes takes them from the bake's features"""
    out = []
    for name, keep in (('E_401_hoone_ka', lambda p: p.get('tyyp_t') != 'Vundament'),
                       ('E_405_piire_j', lambda p: p.get('tyyp_t') in SF.WALLS)):
        r = shapefile.Reader(f'{ETAK}/{name}.shp', encoding='utf-8')
        flds = [f[0] for f in r.fields[1:]]
        for sr in r.iterShapeRecords():
            b = sr.shape.bbox
            if b[2] < bb_en[0] or b[0] > bb_en[2] or b[3] < bb_en[1] or b[1] > bb_en[3]:
                continue
            p = dict(zip(flds, sr.record))
            if not keep(p):
                continue
            g = shape(sr.shape.__geo_interface__)
            out.append(g.buffer(0.3) if name == 'E_405_piire_j' else g)
    return out


def open_sector(sx, sz):
    raw = open(f'{DATA}/sec/{sx}_{sz}.kvs', 'rb').read()
    b = bytearray(gzip.decompress(raw) if raw[:2] == b'\x1f\x8b' else raw)
    _, hn, sn, dn, nv, nt, *_ = struct.unpack('<4s7I', bytes(b[:32]))
    assert dn == DN
    od = 32 + hn * hn * 2 + sn * sn
    ot = od + dn * dn + nv * 15
    trees = np.frombuffer(bytes(b[ot:ot + nt * 24]), '<f4').reshape(-1, 6) if nt else np.zeros((0, 6), '<f4')
    return b, od, trees


ZB = round(-DMIN / DSPAN * 255)       # a byte under this: under 0 m, inside an obstacle

# ---- tunnels and cuttings: a wall across the road in one (the portal's wall over the way in: the Ülemiste junction's
# access road at (-3052, 4294), 1 Dec 2026) stands on the roof, not on the road under it, so the middle of every such
# road (e: -1) is kept free; the walls along its sides (more than 0.8 m in from the edge) stay
_cut = []
_sv = sorted(os.listdir(f'{DATA}/sv')) if os.path.isdir(f'{DATA}/sv') else []
for r in json.load(open(f'{DATA}/vectors.json'))['roads'] + [r for f in _sv for r in json.load(open(f'{DATA}/sv/{f}')).get('roads', [])]:
    if r.get('e') == -1 and r.get('type') != 'Rada' and len(r['pts']) > 1:
        _cut.append(LineString([(E0 + p[0], N0 - p[1]) for p in r['pts']]).buffer(max(1.2, r.get('w', 4) / 2 - 0.8), cap_style=2))
_cut_tree = STRtree(_cut)


def cut_walls():
    """the map's drawn walls (vectors.json walls, which also collide as exact boxes) cut where they cross such a road"""
    vec = json.load(open(f'{DATA}/vectors.json'))
    game = [shapely.affinity.affine_transform(c, [1, 0, 0, -1, -E0, N0]) for c in _cut]
    gtree = STRtree(game)
    out, n = [], 0
    for w in vec.get('walls', []):
        line = LineString(w) if len(w) > 1 else None
        hit = [game[i] for i in gtree.query(line)] if line is not None else []
        hit = [g for g in hit if g.intersects(line)]
        if not hit or (NEAR and min(np.hypot(p[0] - NEAR[0], p[1] - NEAR[1]) for p in w) > NEAR[2]):
            out.append(w)
            continue
        rest = line.difference(unary_union(hit))
        for part in getattr(rest, 'geoms', [rest]):
            if not part.is_empty and part.length > 0.3:
                out.append([[round(x, 1), round(z, 1)] for x, z in part.coords])
        n += 1
        c = line.intersection(unary_union(hit)).centroid
        print('wall cut where it crosses a tunnel or cutting (round %6.0f, %6.0f)' % (c.x, c.y))
    if n and WRITE:
        vec['walls'] = out
        json.dump(vec, open(f'{DATA}/vectors.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    return n


def under_roofs(d, solid, x0, z0, sx, sz):
    wb = box(E0 + x0, N0 - z0 - S, E0 + x0 + S, N0 - z0)
    here = [_cut[i] for i in _cut_tree.query(wb)]
    if not here:
        return None
    corr = T.rast(here, x0 - RES / 2, z0 - RES / 2, DN, DN, RES, all_touched=True) > 0
    hit = solid & corr & (T.rast([edge_en], x0 - RES / 2, z0 - RES / 2, DN, DN, RES) > 0)      # (the map's edge stays)
    if hit.sum() < 2:
        return None
    occ = solid & ~corr
    sd = (ndimage.distance_transform_edt(~occ) - ndimage.distance_transform_edt(occ)) * RES
    take = ndimage.binary_dilation(hit, iterations=int(REACH / RES))
    nd = d.copy()
    nd[take] = np.clip(np.round((sd[take] - DMIN) / DSPAN * 255), 0, 255).astype('u1')
    r, c = np.nonzero(hit)
    print('square %4d_%-4d %5.0f m2 of wall across a tunnel or cutting cleared (round %6.0f, %6.0f)' % (
        sx, sz, hit.sum() * RES * RES, c.mean() * RES + x0, r.mean() * RES + z0))
    return nd


def main():
    solids = read_solids()
    tree = STRtree(solids)
    print('ETAK solids round the map:', len(solids))
    trunks = {}
    for sx, sz, _ in meta['sector']['list']:
        trunks[(sx, sz)] = open_sector(sx, sz)[2]
    changed = []
    for sx, sz, _ in meta['sector']['list']:
        x0, z0 = G0 + sx * S, G0 + sz * S
        if NEAR and (abs(x0 + S / 2 - NEAR[0]) > S / 2 + NEAR[2] or abs(z0 + S / 2 - NEAR[1]) > S / 2 + NEAR[2]):
            continue
        b, od, _ = open_sector(sx, sz)
        d = np.frombuffer(bytes(b[od:od + DN * DN]), 'u1').reshape(DN, DN)
        solid = d < ZB
        if not solid.any():
            continue
        nd = under_roofs(d, solid, x0, z0, sx, sz)
        if nd is not None:
            changed.append((sx, sz))
            if WRITE:
                b[od:od + DN * DN] = nd.tobytes()
                open(f'{DATA}/sec/{sx}_{sz}.kvs', 'wb').write(gzip.compress(bytes(b), 6))
            d = nd
            solid = d < ZB
        # cell (r, c) of the field is the point x0 + c*RES, z0 + r*RES
        wb = box(E0 + x0 - MARGIN, N0 - z0 - S - MARGIN, E0 + x0 + S + MARGIN, N0 - z0 + MARGIN)
        here = [solids[i] for i in tree.query(wb)]
        inside = T.rast([edge_en], x0 - RES / 2, z0 - RES / 2, DN, DN, RES) > 0
        built = T.rast(here, x0 - RES / 2, z0 - RES / 2, DN, DN, RES, all_touched=True) > 0
        built = ndimage.binary_dilation(built, iterations=4)          # 2 m: ETAK and the old bake's outlines differ a little
        cand = solid & inside & ~built
        lab, n = ndimage.label(cand)
        if n == 0:
            continue
        area = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1)) * RES * RES
        bad = np.isin(lab, 1 + np.nonzero(area > MIN_AREA)[0])
        if not bad.any():
            continue
        # the field as the bake makes it today
        shapes = list(here)
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for t in trunks.get((sx + dx, sz + dz), ()):
                    if x0 - MARGIN - 1 < t[0] < x0 + S + MARGIN + 1 and z0 - MARGIN - 1 < t[2] < z0 + S + MARGIN + 1:
                        shapes.append(SF.trunk(float(t[0]), float(t[2]), float(t[3])))
        out = wb.difference(edge_en)
        if not out.is_empty:
            shapes.append(out)
        fresh = SF.sector_sdf(shapes, x0, z0, MARGIN, FINE)
        take = ndimage.binary_dilation(bad, iterations=int(REACH / RES))
        nd = d.copy()
        nd[take] = fresh[take]
        b[od:od + DN * DN] = nd.tobytes()
        cx, cz = np.nonzero(bad)[1].mean() * RES + x0, np.nonzero(bad)[0].mean() * RES + z0
        if (sx, sz) not in changed:
            changed.append((sx, sz))
        print('square %4d_%-4d %7.0f m2 of old outside cleared (round %6.0f, %6.0f), %d cells taken' % (
            sx, sz, bad.sum() * RES * RES, cx, cz, int(take.sum())))
        if WRITE:
            open(f'{DATA}/sec/{sx}_{sz}.kvs', 'wb').write(gzip.compress(bytes(b), 6))
    print('squares changed:', len(changed), '(written)' if WRITE else '(dry run)')
    print('walls cut:', cut_walls())


if __name__ == '__main__':
    main()
