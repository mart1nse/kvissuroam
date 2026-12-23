"""Shared constants for the LINNARING map bake.

World frame: x = east - E0, z = -(north - N0), y = height - H0 (metres).
Projection: L-EST97 (EPSG:3301).

The drivable area is the polygon in boundary.json (L-EST97 coordinates). It is
cut into square sectors that the game streams in around the car.
"""
import json
import os

# Which city's map is baked (Tallinn since 28 Nov 2026, Martin: "lets start"): CITY=tallinn python3 tools/bake/...
# Each city has its own origin, far-scenery rectangle, start and drivable outline (boundary<_city>.json); the
# game reads Tartu's map from public/data/ and Tallinn's from public/data/tln/.
CITY = os.environ.get('CITY', 'tartu')
SFX = '' if CITY == 'tartu' else '_' + CITY
E0, N0, H0 = 657800.0, 6477150.0, 34.0
SECTOR = 640.0         # sector size (m)
GRID0 = -800.0         # sector (0,0) starts at x = z = GRID0
HM_RES = 2.0           # sector heightmap resolution (m)
SURF_RES = 1.0         # surface-class mask resolution (m)
SDF_RES = 0.5          # obstacle distance field resolution (m)
TILE_PX = 1024         # orthophoto tile size in pixels
XTILE_PX = 1536        # extra-sharp tiles (0.10 m/px) inside detail_area.json, shown close to the car
BUSH_RES = 0.5         # lidar bush/hedge grid (m)
# coarse far-scenery grid (world x/z, metres)
CX0, CX1, CZ0, CZ1 = -9760.0, 10080.0, -14240.0, 13920.0     # (CZ0 was -12960 before the 2026-11-17 northern extension)
COARSE_RES = 32.0
OVERVIEW_PX = (3024, 4292)
MOSAIC_RES = 1.25      # working orthophoto mosaic for roof colours / driveway detection
# start: driveway of Kvissentali tee 8, facing the street (north)
START_E, START_N = 657870.0, 6477151.0
if CITY == 'tallinn':
    # Pirita, Kose and Kloostrimetsa (Martin's first area, 27 Nov 2026): the origin by the Pirita velodrome, sea level 0
    E0, N0, H0 = 548000.0, 6592000.0, 0.0
    # the terrain model sheets 6384, 6385, 6394, 6395, and west to Kopli and Õismäe since the lilac area (28 Nov 2026,
    # CX0 was -8000): the overview keeps its number of pixels
    # (was -13760, 12000, -8000, 12000 at 32 m) and the suburbs (Martin 29 Nov 2026: Tabasalu, Harku and Laagri;
    # Peetri, Rae, Jüri, Kiili and the strip to Maardu; Viimsi and Muuga): 34.6 x 36.5 km with 3 km round the map,
    # the far grid at 48 m so it has about as many points as before, made by coarse.py
    CX0, CX1, CZ0, CZ1 = -21760.0, 12800.0, -15120.0, 21360.0
    COARSE_RES = 48.0
    OVERVIEW_PX = (2976, 3136)
    START_E, START_N = 547300.0, 6592300.0
if CITY == 'parnu':
    # Audru Circuit (Porsche Ring) at Papsaare by Pärnu (Martin 5 Dec 2026: "Audru Circuit under city Pärnu"): the origin
    # by the pit straight, sea level 0; 16 squares round the circuit at first, the far scenery 5.8 km each way.
    # The town itself since (Martin 5 Dec 2026: "add pärnu itself aswell to the map", his cyan outline: Papsaare and
    # Audru's road end, Sauga and the airport, the bog's edge, the E67 down to Reiu, the whole beach; the bay's open
    # water past 350 m from the shore is left to the far scenery): 178 squares, the far scenery 3.2 km round them
    # (terrain sheets 5362-5383)
    E0, N0, H0 = 526300.0, 6473800.0, 0.0
    CX0, CX1, CZ0, CZ1 = -5920.0, 12640.0, -7200.0, 12640.0
    COARSE_RES = 32.0
    OVERVIEW_PX = (2320, 2480)
    START_E, START_N = 526330.0, 6473560.0
if CITY == 'rapla':
    # Rapla, the fourth city (Martin 12 Dec 2026: Rapla kardirada first, the town in later batches): the origin by the
    # EST1 Karting kart track at Ridaküla, north-east of the town, sea level 0; the town's built-up outline and the
    # track joined along the Ülejõe-Ridaküla road (boundary_rapla.json, from ETAK's houses), the far scenery about
    # 3.2 km round it (terrain sheets 6333-6345)
    E0, N0, H0 = 548400.0, 6543000.0, 0.0
    CX0, CX1, CZ0, CZ1 = -8160.0, 4640.0, -4000.0, 9120.0
    COARSE_RES = 32.0
    OVERVIEW_PX = (1600, 1640)
    START_E, START_N = 548330.0, 6543120.0
if CITY == 'hameenlinna':
    # Hämeenlinna, Finland, the fifth city (Martin 20 Dec 2026: the Ahvenisto circuit first, the town after). The frame is
    # ETRS-TM35FIN (EPSG:3067) and N2000 heights, not L-EST97: the origin by the circuit's paddock, y = H - 100 (the
    # track runs 92 to 124 m). Baked by tools/fin/bake.py from the National Land Survey of Finland's open data, not by
    # this folder's bake.py; only the frame and the buildings' packing are shared.
    E0, N0, H0 = 360365.0, 6765950.0, 100.0
    CX0, CX1, CZ0, CZ1 = -2720.0, 2400.0, -2720.0, 2400.0
    COARSE_RES = 32.0
    OVERVIEW_PX = (1024, 1024)
    START_E, START_N = 360390.0, 6766010.0

_here = os.path.dirname(os.path.abspath(__file__))
BOUNDARY = json.load(open(os.path.join(_here, f'boundary{SFX}.json')))
_da = os.path.join(_here, f'detail_area{SFX}.json')
DETAIL_AREA = json.load(open(_da)) if os.path.exists(_da) else None      # extra-detail zone (Kvissentali; none in Tallinn)


def _detail():
    from shapely.geometry import Polygon, box
    if not DETAIL_AREA:
        return set(), []
    poly = Polygon(DETAIL_AREA)
    hi, xt = set(), []
    minx, miny, maxx, maxy = poly.bounds
    for sz in range(int((-(maxy - N0) - GRID0) // SECTOR), int((-(miny - N0) - GRID0) // SECTOR) + 1):
        for sx in range(int((minx - E0 - GRID0) // SECTOR), int((maxx - E0 - GRID0) // SECTOR) + 1):
            x0 = GRID0 + sx * SECTOR; z0 = GRID0 + sz * SECTOR
            if poly.intersection(box(E0 + x0, N0 - z0 - SECTOR, E0 + x0 + SECTOR, N0 - z0)).area < 4000:
                continue
            hi.add((sx, sz))
            t = SECTOR / 4
            for j in range(4):
                for i in range(4):
                    if poly.intersects(box(E0 + x0 + i * t, N0 - z0 - (j + 1) * t, E0 + x0 + (i + 1) * t, N0 - z0 - j * t)):
                        xt.append((sx, sz, i, j))
    return hi, xt


# sectors with 4x4 orthophoto tiles (0.16 m/px) instead of 2x2 (0.31 m/px), and the extra-sharp tiles
HI_SECTORS, XTILES = _detail()
if CITY == 'tartu':
    HI_SECTORS |= {(0, 0), (1, 0), (0, 1), (1, 1)}
if CITY == 'parnu':
    HI_SECTORS |= {(sx, sz) for sx in (0, 1) for sz in (0, 1, 2)}      # the circuit's six squares
if CITY == 'rapla':
    HI_SECTORS |= {(sx, sz) for sx in (0, 1) for sz in (0, 1)}         # the kart track's four squares
# open-country sectors (hardly any buildings) get a single tile (0.63 m/px); written by rural.py
_rural = os.path.join(_here, f'rural_sectors{SFX}.json')
RURAL_SECTORS = {tuple(s) for s in json.load(open(_rural))} if os.path.exists(_rural) else set()

# ATTACH=<name>: the bake is of a town attached to the city's map (tools/attach/town.py): its squares, the outline with it, the
# far ground's bigger rectangle
ATTACHED = None
if os.environ.get('ATTACH'):
    from shapely.geometry import Polygon as _P
    from shapely.affinity import translate as _move
    from shapely.ops import unary_union as _all
    ATTACHED = json.load(open(os.path.join(_here, '..', 'attach', os.environ['ATTACH'] + '.json')))
    _s = ATTACHED['shift']
    _u = _all([_P(BOUNDARY), _P(ATTACHED['way']), _move(_P(ATTACHED['town']), _s['dE'], _s['dN'])]).buffer(3).buffer(-3)
    assert _u.geom_type == 'Polygon'
    BOUNDARY = [list(c) for c in _u.exterior.coords]
    CX0, CX1, CZ0, CZ1 = ATTACHED['coarse']
    OVERVIEW_PX = tuple(ATTACHED['overview'])
    RURAL_SECTORS |= {tuple(k) for k in ATTACHED.get('rural', [])}


def tile_div(sx, sz):
    """Orthophoto tiles per sector side."""
    return 4 if (sx, sz) in HI_SECTORS else 1 if (sx, sz) in RURAL_SECTORS else 2


def sectors():
    """Sector indices (sx, sz) that touch the drivable polygon.

    BAKE_ONLY=<json file with a list of [sx, sz]> limits the bake to those sectors (used to add an
    extension to the map without re-baking the rest; see merge_extension.py)."""
    from shapely.geometry import Polygon, box
    if os.environ.get('BAKE_ONLY'):
        return [tuple(s) for s in json.load(open(os.environ['BAKE_ONLY']))]
    if ATTACHED:
        return [tuple(s) for s in ATTACHED['new'] + ATTACHED['touched']]
    poly = Polygon(BOUNDARY)
    minx, miny, maxx, maxy = poly.bounds
    out = []
    sx0 = int((minx - E0 - GRID0) // SECTOR); sx1 = int((maxx - E0 - GRID0) // SECTOR)
    sz0 = int((-(maxy - N0) - GRID0) // SECTOR); sz1 = int((-(miny - N0) - GRID0) // SECTOR)
    for sz in range(sz0, sz1 + 1):
        for sx in range(sx0, sx1 + 1):
            x0 = GRID0 + sx * SECTOR; z0 = GRID0 + sz * SECTOR
            if poly.intersects(box(E0 + x0, N0 - z0 - SECTOR, E0 + x0 + SECTOR, N0 - z0)):
                out.append((sx, sz))
    return out


def detail_rect():
    """World-space rectangle (x0, z0, x1, z1) covering all sectors."""
    s = sectors()
    xs = [a for a, _ in s]; zs = [b for _, b in s]
    return (GRID0 + min(xs) * SECTOR, GRID0 + min(zs) * SECTOR,
            GRID0 + (max(xs) + 1) * SECTOR, GRID0 + (max(zs) + 1) * SECTOR)
