#!/usr/bin/env python3
"""Tallinn's own base map (Tallinna aluskaart, Tallinna Strateegiakeskus, 27 Oct 2026) on the Tallinn map (Martin 1 Dec 2026).

Usage:  python3 tools/tln/basemap.py TAR_aluskaart_gdb_20261027.gdb [--write]

The base map is a survey of the city's ground at the kerb: every carriageway, footway, lawn and street lamp as it
stands. Two things from it go into the game, in every map square the city's map covers, except the squares of the
race tracks (RACES: the Pirita-Kose lap, the velodrome, the kart tracks, the TV tower's terrace; Martin 1 Dec: "do not
modify the racetracks and do not impact their perf"), nor any square within 1.2 km of one, so what a lap loads,
paints and builds stays as it was:

- the streets' real outline: per map square, `bm/{sx}_{sz}.json` holds the carriageways and the drivable areas that
  join them (car parks, bus bays) as one shape, and the lawns, verges and houses beside them as another.
  src/world/roadtex.js paints them in place of the streets drawn from the national road lines (paths and squares
  stay), so a street is as wide as it is, its traffic islands are where they are, and the painted kerb stone runs
  along the real kerb. No geometry, no pictures: the same road picture of the square, painted from better lines.
  Shapes in decimetres from the square's corner. A square the base map covers only in part (the city's edge) says
  where (`cov`): the national road lines stay outside it. Nothing is painted where a deck (a bridge, a viaduct)
  passes over.
- the street lamps OpenStreetMap and Mapillary missed (the centre had about one in six): in the same file (`lamps`,
  as props.json's lists), built by src/world/props.js after the square's own (so the ids of what was there stay)
  and only while the square is loaded, turned with the arm over the nearest
  carriageway. Street lamps and lamps of unknown kind 6 m or taller are the map's road lamp (LIGHT), park lamps and
  the lower ones the slim park lamp (PARK), the Old Town's post lanterns LANTERN. Its wall lanterns are left out
  (the houses carry none), and none goes where a hand-made place puts its own (KEEP_OUT, HAND outside the centre's
  BOX) or within 4 m of a lamp already there.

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
BOX = (-6700.0, 1500.0, -2600.0, 4300.0)            # the centre (the first batch, 1 Dec): game x0, z0, x1, z1
LIGHT, LANTERN, PARK = 0, 9, 41
LAMP_KINDS = {0, 9, 41, 42, 43, 44, 45, 57}
# hand-made places that light themselves (game x, z, radius): Kadriorg's palace garden (kadripalace.js), Linnahall, its
# square and car parks (linnahall*.js), the Kopli promenade (kopliliinid.js)
KEEP_OUT = [(-3114, 2771, 130), (-5245, 2000, 240), (-9526, 22, 400)]
# outside the centre, no lamp inside the boxes of the hand-made places of src/world/tln (x0, z0, x1, z1: the spread of
# the places' own coordinates and 60 m round it)
HAND = [
    (-2849, 4970, -2396, 5454),    # airport, airportdeck
    (-3942, 4019, -3463, 4370),    # fahle
    (-11515, 3999, -10696, 4515),  # haabersti
    (-6513, 1054, -6271, 1255),    # iglupark
    (-3482, 4203, -3290, 4511),    # jarvevana
    (-2916, 2904, -2659, 3110),    # kumu
    (-1202, 7645, -996, 7850),     # laike
    (-2305, 1973, -2124, 2205),    # lauluvaljak
    (-6770, 946, -5758, 1626),     # lennusadam, marinas, noblessner, patarei
    (-9250, 8226, -9120, 8390),    # nommeturg
    (-7898, -1005, -7325, -472),   # paljassaareyard
    (-2705, 7702, -2502, 7889),    # peetrikopli
    (-2069, 6540, -1491, 7074),    # peetri east, north, row, selver, south
    (-7243, -1100, -7020, -782),   # pikakari
    (-12306, 2942, -11489, 3357),  # rocca
    (-3664, 4093, -3463, 4306),    # sikupilli
    (-2731, 5362, -1022, 7972),    # tartumntside (the median's twin lamps)
    (-3264, 4214, -2620, 4801),    # ulemistekeskus, ulemistet1
    (-2985, -1168, 2756, 2778),    # Pirita: the lap's places, the seaside, Pirita tee, the TV tower
]
# and nowhere: the Tartu mnt / Pronksi junction, rebuilt by hand with its islands (tartupronksi.js)
HAND_ALL = [(-4822, 3305, -4577, 3567)]
CREDIT = 'Tallinna aluskaart: Tallinna Strateegiakeskus 2026'

GDB = sys.argv[1]
WRITE = '--write' in sys.argv


def read(layer):
    meta, _, geom, fields = pyogrio.raw.read(GDB, layer=layer)
    g = shapely.from_wkb(geom)
    g = shapely.force_2d(g)
    # to game metres: x = E - E0, z = N0 - N
    g = shapely.transform(g, lambda c: np.c_[c[:, 0] - E0, N0 - c[:, 1]])
    return g, dict(zip(meta['fields'], fields))


def sec(x, z): return f'{int((x - G0) // S)}_{int((z - G0) // S)}'


def in_box(x, z, b): return b[0] < x < b[2] and b[1] < z < b[3]


meta = json.load(open(os.path.join(DATA, 'meta.json')))
vectors = json.load(open(os.path.join(DATA, 'vectors.json')))
squares = [(sx, sz) for sx, sz, _ in meta['sector']['list']]

# ---------------------------------------------------------------- the race tracks' squares: left alone
lap = np.array(json.load(open(os.path.join(ROOT, 'src', 'race', 'pirita.json')))['pts'])[:, :2]
RACES = [(-849.7, -10.0, 300),        # the velodrome (velodroom.js)
         (-12560, 6378, 320),         # FK Keskus kart track (fkkart.js)
         (-12987, 13419, 260),        # Laagri kart on the Rimi roof (laagrideck.js)
         (2274, -1130, 260)]          # the TV tower's terrace lap (teletorn*.js)
# (1.2 km, 2 Dec: with the street outlines in the squares just past 150 m of the lap, four perf checks in a row read one
# lap figure or another just over its budget; main read none)
race = set()
for sx, sz in squares:
    x0, z0 = G0 + sx * S, G0 + sz * S
    nx = np.clip(lap[:, 0], x0, x0 + S) - lap[:, 0]
    nz = np.clip(lap[:, 1], z0, z0 + S) - lap[:, 1]
    if np.min(np.hypot(nx, nz)) < 1200: race.add((sx, sz)); continue
    for cx, cz, r in RACES:
        if math.hypot(min(max(cx, x0), x0 + S) - cx, min(max(cz, z0), z0 + S) - cz) < 1200: race.add((sx, sz))
print('race squares left alone', len(race))
# and no new lamp within 1200 m of a track: what is built and drawn round a lap stays as it was
lap_tree = cKDTree(lap)
def near_race(x, z):
    return lap_tree.query((x, z))[0] < 1200 or any(math.hypot(x - cx, z - cz) < 1200 for cx, cz, _ in RACES)

# ---------------------------------------------------------------- the ground
g, f = read('t02_51_maakate')
ty, kate = f['tyyp_id'], f['kate']
g = np.where(shapely.is_valid(g), g, shapely.make_valid(g))
# drive: carriageways (110), roads of no kind (100), drivable areas (310) other than gravel ones
drive = (ty == 110) | (ty == 100) | ((ty == 310) & (kate != 'Kr'))
# beside: what is never paved for cars: lawns, flower beds, verges, the ground under buildings (footways and squares
# keep what the map paints there: their stone and paving)
beside = np.isin(ty, [320, 11, 12, 13, 14, 15])
print('drive', drive.sum(), 'beside', beside.sum())

# the decks (bridges, viaducts) with 1 m round them: nothing painted under them
decks = []
for d in vectors.get('decks', []):
    if len(d['pts']) > 1: decks.append(shapely.LineString([p[:2] for p in d['pts']]).buffer(d.get('hw', 4) + 1, cap_style='flat'))
decks = shapely.union_all(decks) if decks else None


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


tree_all = shapely.STRtree(g)
gd, gb = g[drive], g[beside]
tree_d, tree_b = shapely.STRtree(gd), shapely.STRtree(gb)
files, part = {}, 0
for sx, sz in squares:
    if (sx, sz) in race: continue
    x0, z0 = G0 + sx * S, G0 + sz * S
    # (the square and 2 m round it, so the edges of two squares' pictures meet)
    clip = sbox(x0 - 2, z0 - 2, x0 + S + 2, z0 + S + 2)
    if decks is not None: clip = clip.difference(decks)
    out = {}
    for name, tr, gg in (('drive', tree_d, gd), ('beside', tree_b, gb)):
        idx = tr.query(clip)
        if not len(idx): continue
        u = shapely.union_all(shapely.intersection(gg[idx], clip))
        u = shapely.simplify(u, 0.08)
        r = rings(u, x0, z0)
        if r: out[name] = r
    if 'drive' not in out: continue
    # how much of the square the base map covers (it tells every bit of the city what it is; past the city's edge
    # it has nothing)
    sq = sbox(x0, z0, x0 + S, z0 + S)
    cov = shapely.union_all(shapely.intersection(g[tree_all.query(sq)], sq))
    if cov.area < S * S * 0.995:
        cov = shapely.simplify(cov.buffer(-3), 2)
        out['cov'] = rings(cov, x0, z0)
        part += 1
    files[f'{sx}_{sz}'] = out
print('squares', len(files), 'of them only in part', part)

# ---------------------------------------------------------------- the lamps
lp, lf = read('t02_72_seadeldis')
P = shapely.get_coordinates(lp)
liik, hgt, typ = lf['liik'], lf['k6rgus'], lf['tyyp_id']
props = json.load(open(os.path.join(DATA, 'props.json')))
st = props['stride']
have = []
lists = list(props['sectors'].values())
for name in os.listdir(os.path.join(DATA, 'sv')):              # (the suburbs ring's squares bring their own)
    lists.append(json.load(open(os.path.join(DATA, 'sv', name))).get('props') or [])
for a in lists:
    for i in range(0, len(a), st):
        if a[i] in LAMP_KINDS: have.append((a[i + 1], a[i + 2]))
kt = cKDTree(np.array(have))
# the carriageways' edges, for the arm's way
edge = shapely.boundary(shapely.union_all(g[(ty == 110) | (ty == 100)]))
shapely.prepare(edge)
keys = {f'{sx}_{sz}' for sx, sz in squares if (sx, sz) not in race}
added, kinds, per = 0, {}, {}
taken = {}
for (x, z), lk, h, t in zip(P, liik, hgt, typ):
    if t != 1 or lk in (103, 107, 999): continue                     # floodlights, masts, the Old Town's wall lanterns
    key = sec(x, z)
    if key not in keys: continue
    if any(math.hypot(x - kx, z - kz) < r for kx, kz, r in KEEP_OUT): continue
    if not in_box(x, z, BOX) and any(in_box(x, z, b) for b in HAND): continue
    if any(in_box(x, z, b) for b in HAND_ALL): continue
    if near_race(x, z): continue
    if kt.query((x, z))[0] < 4: continue
    c = (round(x / 5), round(z / 5))
    if any((c[0] + i, c[1] + j) in taken and math.hypot(*(np.subtract(taken[(c[0] + i, c[1] + j)], (x, z)))) < 2.5
           for i in (-1, 0, 1) for j in (-1, 0, 1)): continue      # (two heads on one pole)
    if lk in (104, 105, 106): kind = LANTERN
    elif lk == 102 or (lk in (0, 998) and h in (2, 4)): kind = PARK
    else: kind = LIGHT
    yaw = 0
    p = shapely.Point(x, z)
    if edge.distance(p) < 30:
        q = nearest_points(edge, p)[0]
        yaw = round(math.degrees(math.atan2(q.x - x, -(q.y - z))) % 360)
    files.setdefault(key, {}).setdefault('lamps', []).extend([kind, round(float(x), 1), round(float(z), 1), yaw, 0])
    per[key] = per.get(key, 0) + 1
    kinds[kind] = kinds.get(kind, 0) + 1
    taken[c] = (x, z)
    added += 1
print('lamps added', added, kinds, 'in', len(per), 'squares; lamps there before', len(have))

total = sum(len(json.dumps(v, separators=(',', ':'))) for v in files.values())
print('files', len(files), 'bytes', total, 'biggest', max(len(json.dumps(v, separators=(',', ':'))) for v in files.values()))
if WRITE:
    os.makedirs(os.path.join(DATA, 'bm'), exist_ok=True)
    for name in os.listdir(os.path.join(DATA, 'bm')): os.remove(os.path.join(DATA, 'bm', name))
    for key, v in files.items(): open(os.path.join(DATA, 'bm', f'{key}.json'), 'w').write(json.dumps(v, separators=(',', ':')))
    meta['sector']['bm'] = sorted(files)
    if CREDIT not in meta.get('attribution', ''): meta['attribution'] = meta.get('attribution', '') + '; ' + CREDIT
    json.dump(meta, open(os.path.join(DATA, 'meta.json'), 'w'), separators=(',', ':'))
    print('written')
