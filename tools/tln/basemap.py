#!/usr/bin/env python3
"""Tallinn's own base map (Tallinna aluskaart, Tallinna Strateegiakeskus, 27 Oct 2026) in the city centre (Martin 1 Dec 2026).

Usage:  python3 tools/tln/basemap.py TAR_aluskaart_gdb_20261027.gdb [--write]

The base map is a survey of the city's ground at the kerb: every carriageway, footway, lawn and street lamp as it
stands. Two things from it go into the game, both inside BOX (the Old Town, Kesklinn to Liivalaia and Tartu mnt's
towers, the port, Kadriorg's west end):

- the streets' real outline: per map square, `bm/{sx}_{sz}.json` holds the carriageways and the drivable areas that
  join them (car parks, bus bays) as one shape, and the lawns, verges and houses beside them as another. src/world/roadtex.js
  paints them in place of the streets drawn from the national road lines (paths and squares stay), so a street is as
  wide as it is, its traffic islands are where they are, and the painted kerb stone runs along the real kerb. No geometry, no pictures: the same
  road picture of the square, painted from better lines. Shapes in decimetres from the square's corner.
- the street lamps OpenStreetMap and Mapillary missed (the centre had about one in six): appended to each square's
  list in props.json (after its own, so the ids of what was there stay), turned with the arm over the nearest
  carriageway. Street lamps and lamps of unknown kind 6 m or taller are the map's road lamp (LIGHT), park lamps and
  the lower ones the slim park lamp (PARK), the Old Town's post lanterns LANTERN. Its wall lanterns are left out
  (the houses carry none), and none goes where a hand-made place puts its own (KEEP_OUT) or within 4 m of a lamp
  already there. Run it again after tools/mapillary/features.py rewrites props.json.

Needs pyogrio, shapely 2, numpy, scipy. The base map's licence (Tallinna avatud ruumiandmete lihtlitsents) allows use
and changes with credit: meta.json's attribution names it.
"""
import json, math, os, sys
import numpy as np
import pyogrio
import shapely
from shapely.geometry import box as sbox
from shapely.ops import nearest_points
from scipy.spatial import cKDTree

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
DATA = os.path.join(ROOT, 'public', 'data', 'tln')
E0, N0 = 548000.0, 6592000.0
S, G0 = 640.0, -800.0
BOX = (-6700.0, 1500.0, -2600.0, 4300.0)            # game x0, z0, x1, z1
LIGHT, LANTERN, PARK = 0, 9, 41
LAMP_KINDS = {0, 9, 41, 42, 43, 44, 45, 57}
# hand-made places that light themselves (game x, z, radius): Kadriorg's palace garden (kadripalace.js), Linnahall, its
# square and car parks (linnahall*.js)
KEEP_OUT = [(-3114, 2771, 130), (-5245, 2000, 240)]
CREDIT = 'Tallinna aluskaart: Tallinna Strateegiakeskus 2026'

GDB = sys.argv[1]
WRITE = '--write' in sys.argv
bb = (E0 + BOX[0], N0 - BOX[3], E0 + BOX[2], N0 - BOX[1])


def read(layer):
    meta, _, geom, fields = pyogrio.raw.read(GDB, layer=layer, bbox=bb)
    g = shapely.from_wkb(geom)
    g = shapely.force_2d(g)
    # to game metres: x = E - E0, z = N0 - N
    g = shapely.transform(g, lambda c: np.c_[c[:, 0] - E0, N0 - c[:, 1]])
    return g, dict(zip(meta['fields'], fields))


def sec(x, z): return f'{int((x - G0) // S)}_{int((z - G0) // S)}'


# ---------------------------------------------------------------- the ground
g, f = read('t02_51_maakate')
ty, kate = f['tyyp_id'], f['kate']
valid = shapely.is_valid(g)
g = np.where(valid, g, shapely.make_valid(g))
# drive: carriageways (110), roads of no kind (100), drivable areas (310) other than gravel ones
drive = (ty == 110) | (ty == 100) | ((ty == 310) & (kate != 'Kr'))
# beside: what is never paved for cars: lawns, flower beds, verges, the ground under buildings (footways and squares
# keep what the map paints there: their stone and paving)
beside = np.isin(ty, [320, 11, 12, 13, 14, 15])
print('drive', drive.sum(), 'beside', beside.sum())


def rings(geom, x0, z0):
    """A (multi)polygon as rings of decimetres from the square's corner, flat [x, z, x, z ...]."""
    out = []
    for p in getattr(geom, 'geoms', [geom]):
        if p.geom_type != 'Polygon' or p.area < 0.5: continue
        for r in [p.exterior, *p.interiors]:
            c = np.asarray(r.coords)[:-1]
            if len(c) < 3: continue
            q = np.round((c - [x0, z0]) * 10).astype(int)
            keep = np.r_[True, np.any(q[1:] != q[:-1], axis=1)]
            q = q[keep]
            if len(q) >= 3: out.append(q.ravel().tolist())
    return out


meta = json.load(open(os.path.join(DATA, 'meta.json')))
squares = [(sx, sz) for sx, sz, _ in meta['sector']['list']]
tree_d, tree_b = shapely.STRtree(g[drive]), shapely.STRtree(g[beside])
gd, gb = g[drive], g[beside]
bm, total = [], 0
os.makedirs(os.path.join(DATA, 'bm'), exist_ok=True)
for sx, sz in squares:
    x0, z0 = G0 + sx * S, G0 + sz * S
    if x0 + S <= BOX[0] or x0 >= BOX[2] or z0 + S <= BOX[1] or z0 >= BOX[3]: continue
    # (the square and 2 m round it, so the edges of two squares' pictures meet; within BOX only)
    clip = sbox(max(x0 - 2, BOX[0]), max(z0 - 2, BOX[1]), min(x0 + S + 2, BOX[2]), min(z0 + S + 2, BOX[3]))
    out = {}
    for name, tr, gg in (('drive', tree_d, gd), ('beside', tree_b, gb)):
        idx = tr.query(clip)
        if not len(idx): continue
        u = shapely.union_all(shapely.intersection(gg[idx], clip))
        u = shapely.simplify(u, 0.08)
        r = rings(u, x0, z0)
        if r: out[name] = r
    if 'drive' not in out: continue
    out['box'] = [round((v - o) * 10) for v, o in zip(clip.bounds, (x0, z0, x0, z0))]
    s = json.dumps(out, separators=(',', ':'))
    total += len(s)
    bm.append(f'{sx}_{sz}')
    if WRITE: open(os.path.join(DATA, 'bm', f'{sx}_{sz}.json'), 'w').write(s)
print('squares', len(bm), 'bytes', total)

# ---------------------------------------------------------------- the lamps
lp, lf = read('t02_72_seadeldis')
P = shapely.get_coordinates(lp)
liik, hgt, typ = lf['liik'], lf['k6rgus'], lf['tyyp_id']
props = json.load(open(os.path.join(DATA, 'props.json')))
st = props['stride']
# lamps appended by an earlier run come off first (props.json keeps how many each square got)
for key, n in (props.get('basemap') or {}).items():
    if n: props['sectors'][key] = props['sectors'][key][:-n * st]
have = []
for a in props['sectors'].values():
    for i in range(0, len(a), st):
        if a[i] in LAMP_KINDS: have.append((a[i + 1], a[i + 2]))
kt = cKDTree(np.array(have))
# the carriageways' edges, for the arm's way
edge = shapely.boundary(shapely.union_all(g[(ty == 110) | (ty == 100)]))
added, kinds, per = 0, {}, {}
taken = []
for (x, z), lk, h, t in zip(P, liik, hgt, typ):
    if t != 1 or lk in (103, 107, 999): continue                     # floodlights, masts, the Old Town's wall lanterns
    if not (BOX[0] < x < BOX[2] and BOX[1] < z < BOX[3]): continue
    if any(math.hypot(x - kx, z - kz) < r for kx, kz, r in KEEP_OUT): continue
    if kt.query((x, z))[0] < 4: continue
    if any(abs(x - a) < 2.5 and abs(z - b) < 2.5 for a, b in taken[-40:]): continue     # (two heads on one pole)
    if lk in (104, 105, 106): kind = LANTERN
    elif lk == 102 or (lk in (0, 998) and h in (2, 4)): kind = PARK
    else: kind = LIGHT
    yaw = 0
    p = shapely.Point(x, z)
    d = edge.distance(p) if not edge.is_empty else 1e9
    if d < 30:
        q = nearest_points(edge, p)[0]
        yaw = round(math.degrees(math.atan2(q.x - x, -(q.y - z))) % 360)
    key = sec(x, z)
    props['sectors'].setdefault(key, []).extend([kind, round(float(x), 1), round(float(z), 1), yaw, 0])
    per[key] = per.get(key, 0) + 1
    kinds[kind] = kinds.get(kind, 0) + 1
    taken.append((x, z))
    added += 1
props['basemap'] = per
print('lamps added', added, kinds, 'in', len(per), 'squares; lamps there before', len(have))

if WRITE:
    json.dump(props, open(os.path.join(DATA, 'props.json'), 'w'), separators=(',', ':'))
    meta['sector']['bm'] = bm
    if CREDIT not in meta.get('attribution', ''): meta['attribution'] = meta.get('attribution', '') + '; ' + CREDIT
    json.dump(meta, open(os.path.join(DATA, 'meta.json'), 'w'), separators=(',', ':'))
    print('written')
