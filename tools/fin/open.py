"""A piece of the map past Martin's outline opened to the car (24 Dec 2026): the lorry works at Vanaja stand half a kilometre outside the outline of the city
(tools/fin/outline.json, 150 m out), on a map square that was baked whole, so its ground, roads, houses and trees were there and only the map's edge kept
everybody out. The edge goes round the works now: `meta.boundary`, and the distance field of the two squares beside it worked out again as bake.py does.

    python3 tools/fin/open.py [--check]        (after a new bake of 8_5, 9_5 or meta.json; numpy, scipy, shapely, rasterio; --check writes nothing)

Where the old edge was no nearer than 14 m the baked field stays, and the new one must be much like it or the tool stops (the houses are taken as
houses.py drew them, bake.py had their outlines of the database: up to a metre apart)."""
import gzip
import json
import os
import struct
import sys

import numpy as np
from affine import Affine
from rasterio import features
from scipy import ndimage
from shapely.geometry import LineString, Point, Polygon, box, mapping
from shapely.ops import polygonize, unary_union

HERE = os.path.dirname(os.path.abspath(__file__)); HML = os.path.join(HERE, '..', '..', 'public', 'data', 'hml')
S, G, FINE, MARGIN, RES = 640, -800, 0.25, 16.0, 0.5
SQUARES = ((8, 5), (9, 5))
# the edge as it is drawn: along the last baked square's rim, and out round the back of the assembly hall, which stands on past it
PIECE = [(4700, 2408), (5592, 2408), (5592, 2782), (5648, 2759), (5650, 2918), (5592, 2941), (5592, 3032), (4700, 3032)]
RIM = 5592                                                        # (and where a car is held: the ground ends at 5600)


def square(sx, sz):
    b = gzip.decompress(open(f'{HML}/sec/{sx}_{sz}.kvs', 'rb').read()); head = struct.unpack('<8I', b[:32]); hn, sn, dn, nv, nt = head[1:6]
    at = 32 + hn * hn * 2 + sn * sn; o = at + dn * dn
    P = np.frombuffer(b, '<i2', nv * 3, o).reshape(-1, 3); N = np.frombuffer(b, 'i1', nv * 3, o + nv * 6).reshape(-1, 3)
    X = np.stack([P[:, 0] * .05 + G + sx * S, P[:, 2] * .05 + G + sz * S], 1).reshape(-1, 3, 2)
    T = np.frombuffer(b, '<f4', nt * 6, o + nv * 15).reshape(-1, 6)
    return b, at, dn, X, N[::3], T


def field(sx, sz, edge):
    """The distance field of a square as bake.py has it: the houses, the stems and all outside the edge are solid."""
    x0, z0 = G + sx * S, G + sz * S; wb = box(x0 - MARGIN, z0 - MARGIN, x0 + S + MARGIN, z0 + S + MARGIN); shapes = []
    for i in range(sx - 1, sx + 2):
        for j in range(sz - 1, sz + 2):
            if not os.path.exists(f'{HML}/sec/{i}_{j}.kvs'): continue
            _, _, _, X, N, T = square(i, j)
            walls = [LineString(max(((t[a], t[(a + 1) % 3]) for a in range(3)), key=lambda e: abs(e[0] - e[1]).sum())) for t, n in zip(X, N) if abs(n[1]) < 12]
            shapes += [g for g in polygonize(unary_union([w for w in walls if w.length > 0.05 and w.intersects(wb)])) if g.area > 0.5]
            roof = unary_union([Polygon(t).buffer(0.03) for t, n in zip(X, N) if n[1] > 12 and box(*t.min(0), *t.max(0)).intersects(wb)]).buffer(-0.45)      # (walls that do not close)
            if not roof.is_empty: shapes.append(roof)
            for x, _, z, h, *_ in T:
                if wb.contains(Point(x, z)): shapes.append(Point(x, z).buffer(min(0.45, max(0.14, 0.035 * h)), 6))
    out = wb.difference(edge)
    if not out.is_empty: shapes.append(out)
    n = int((S + 2 * MARGIN) / FINE)
    occ = features.rasterize([(mapping(g), 1) for g in shapes], (n, n), transform=Affine(FINE, 0, x0 - MARGIN, 0, FINE, z0 - MARGIN), all_touched=True).astype(bool)
    sd = (ndimage.distance_transform_edt(~occ) - ndimage.distance_transform_edt(occ)) * FINE
    s4 = (sd[:-1, :-1] + sd[1:, :-1] + sd[:-1, 1:] + sd[1:, 1:]) / 4.0; b = int(MARGIN / FINE) - 1; nd = int(S / RES) + 1
    return np.clip(np.round((s4[b:b + 2 * nd - 1:2, b:b + 2 * nd - 1:2] + 4.0) / 16.0 * 255), 0, 255).astype('uint8')


meta = json.load(open(f'{HML}/meta.json')); old = Polygon(meta['boundary']).buffer(0); piece = Polygon(PIECE)
if old.contains(piece.representative_point()) and old.buffer(1).contains(piece): sys.exit('open already')
ring = unary_union([old, piece]); ring = max(getattr(ring, 'geoms', [ring]), key=lambda g: g.area); ring = Polygon(ring.exterior).simplify(0.5)
held = ring.difference(box(RIM, 2000, 6000, 3500))
near = old.exterior.buffer(14)
for sx, sz in SQUARES:
    b, at, dn, *_ = square(sx, sz); was = np.frombuffer(b, 'uint8', dn * dn, at).reshape(dn, dn); now = field(sx, sz, held)
    x0, z0 = G + sx * S, G + sz * S; q = np.arange(dn) * RES
    same = features.rasterize([(mapping(old.difference(near)), 1)], (dn, dn), transform=Affine(RES, 0, x0 - RES / 2, 0, RES, z0 - RES / 2)).astype(bool)
    off = np.abs(now.astype(int) - was)[same]; print(f'{sx}_{sz}: {same.mean() * 100:.0f} % of the square was inside before; there the field is off by {off.mean() * 16 / 255:.3f} m on average, over 0.3 m in {(off > 5).mean() * 100:.2f} %')
    assert not len(off) or off.mean() * 16 / 255 < 0.1 and (off > 5).mean() < 0.1, 'not the field bake.py made'
    new = np.where(same, was, now); print('  open to a car: %.1f to %.1f hectares' % tuple((d > 64).sum() * RES * RES / 1e4 for d in (was, new)))
    if '--check' not in sys.argv: open(f'{HML}/sec/{sx}_{sz}.kvs', 'wb').write(gzip.compress(b[:at] + new.tobytes() + b[at + dn * dn:], 6, mtime=0))
if '--check' not in sys.argv:
    meta['boundary'] = [[round(x, 1), round(z, 1)] for x, z in ring.exterior.coords]; json.dump(meta, open(f'{HML}/meta.json', 'w'), separators=(',', ':') if ', ' not in open(f'{HML}/meta.json').read(200) else None)
print('the edge has', len(ring.exterior.coords), 'points;', round(old.area / 1e6, 2), 'to', round(ring.area / 1e6, 2), 'km2')
