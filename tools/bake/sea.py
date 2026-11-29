#!/usr/bin/env python3
"""The sea as one water over the whole of a city's far-scenery rectangle (Tallinn, 29 Nov 2026).

The first Tallinn bake laid the sea (with the Pirita river's mouth, one water at sea level) only over its own
rectangle; the bakes after it (the lilac area, the suburbs ring, the fill between them) dug the sea bed but drew no
water over it, so the sea west of x -7840 and north of z -3000 was bare bed with a straight edge where the water
began, and the big map showed only that rectangle as sea. This replaces the map's sea-level water (vectors.json's
`river` water) with the old one joined to ETAK's sea (E_201_meri_a) over the whole coarse rectangle, cut into
squares of TILE metres so the minimap only draws the pieces round the car.

The big map draws the sea only so far out from the map's edge (`halo`: the edge pushed out HALO metres, in steps that
fade), so the coast is read where the map is and the sea does not end at the rectangle's straight sides. Run it
again when the map's outline (boundary_<city>.json) changes.

  CITY=tallinn python3 tools/bake/sea.py ETAK_DIR public/data/tln

ETAK_DIR holds E_201_meri_a.shp (ETAK_Eesti_SHP_veekogud.zip, unzipped).
"""
import json
import os
import sys

import fiona
from shapely.geometry import Polygon, box, shape
from shapely.affinity import affine_transform
from shapely.ops import unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import CX0, CX1, CZ0, CZ1, E0, N0  # noqa

TILE = 4000.0
HALO = ((3000.0, 0.15), (2500.0, 0.35), (2000.0, 0.6), (1500.0, 0.85), (1100.0, 1.0))    # (metres past the map's edge, how much of the sea shows; outermost first)
TOL = 1.5          # metres the coast may be simplified by

ETAK, PUB = sys.argv[1], sys.argv[2]
vp = os.path.join(PUB, 'vectors.json')
vec = json.load(open(vp))
old = [w for w in vec['water'] if w.get('river')]
assert len(old) == 1, 'one sea-level water expected'
level = old[0]['level']

# (shapes are made in world metres: x = E - E0, z = N0 - N)
parts = [Polygon(p['outer'], [h for h in p.get('holes', [])]).buffer(0) for p in old[0]['polys']]
rect = box(CX0, CZ0, CX1, CZ1)
seas = []
with fiona.open(os.path.join(ETAK, 'E_201_meri_a.shp')) as src:
    for f in src.filter(bbox=(E0 + CX0, N0 - CZ1, E0 + CX1, N0 - CZ0)):
        g = shape(f['geometry']).buffer(0)
        seas.append(affine_transform(g, [1, 0, 0, -1, -E0, N0]).intersection(rect))
sea = unary_union(parts + seas).buffer(0)


def rings(g):
    out = []
    for p in (g.geoms if hasattr(g, 'geoms') else [g]):
        if p.geom_type != 'Polygon' or p.is_empty or p.area < 20:
            continue
        p = p.simplify(TOL)
        if p.is_empty or p.area < 20:
            continue
        out.append({
            'outer': [[round(x, 1), round(z, 1)] for x, z, *_ in p.exterior.coords],
            'holes': [[[round(x, 1), round(z, 1)] for x, z, *_ in r.coords] for r in p.interiors if Polygon(r).area > 400],
        })
    return out


polys = []
x = CX0
while x < CX1:
    z = CZ0
    while z < CZ1:
        polys += rings(sea.intersection(box(x, z, min(x + TILE, CX1), min(z + TILE, CZ1))))
        z += TILE
    x += TILE
from config import BOUNDARY  # noqa
bnd = affine_transform(Polygon(BOUNDARY).buffer(0), [1, 0, 0, -1, -E0, N0])
halo = []
for d, a in HALO:
    h = bnd.buffer(d, 8).simplify(20)
    h = max(h.geoms, key=lambda g: g.area) if hasattr(h, 'geoms') else h
    halo.append({'a': a, 'ring': [[round(x), round(z)] for x, z, *_ in h.exterior.coords]})
vec['water'] = [w for w in vec['water'] if not w.get('river')] + [{'level': level, 'river': True, 'halo': halo, 'polys': polys}]
before = os.path.getsize(vp)
json.dump(vec, open(vp, 'w'), ensure_ascii=False, separators=(',', ':'))
n = sum(len(p['outer']) + sum(len(h) for h in p['holes']) for p in polys)
print(f'sea: {len(polys)} pieces, {n} points, {sea.area / 1e6:.0f} km2; vectors.json {before / 1e6:.2f} -> {os.path.getsize(vp) / 1e6:.2f} MB')
