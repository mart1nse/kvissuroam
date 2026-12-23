"""Where what grows in Pärnu (and in Rapla, CITY=rapla before it): tools/prn/town/<city>-greens.bin, a cell of 4 m a dot, one of the
ZONES below each, and the map squares' files cut from it (greensquares.py), for src/world/prn/greens.js (Martin, 22 Dec 2026: "greenery aswell, make it rich").

    python tools/prn/greens_zones.py <estonia.osm.pbf>          # half a minute; needs osmium pyproj numpy scipy pillow

The land's kinds are OpenStreetMap's areas (© OpenStreetMap contributors, ODbL, as the rest of the map's): the beach, the
coastal meadow and the banks' marshes, unmown plots, homes, parks, allotments, cemeteries. The dunes' strip (2) is the
beach within 26 m of its inland edge, a bank (9) the land within 8 m of the river or a pond. The game asks its own ground
as well: nothing grows but on grass."""
import gzip, struct, os, sys
import numpy as np
import osmium
from PIL import Image, ImageDraw
from pyproj import Transformer
from scipy.ndimage import distance_transform_edt

os.environ.setdefault('CITY', 'parnu')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tartu'))
import frame                                                      # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from greensquares import CITY, TOWN, cut                          # noqa: E402
E0, N0 = frame.E0, frame.N0
(X0, Z0, X1, Z1), C = frame.GREEN, 4.0                            # (src/world/townfine.js `from`: the same corner)
OUT = os.path.join(TOWN, f'{CITY}-greens.bin')
WET, DUNE, SAND, WILD, HOME, PARK, WOOD, PLOTS, BANK, WATER, GRAVES = 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11
KIND = {('landuse', 'residential'): HOME, ('landuse', 'grass'): PARK, ('leisure', 'park'): PARK, ('leisure', 'garden'): HOME, ('landuse', 'village_green'): PARK,
        ('natural', 'scrub'): WILD, ('natural', 'grassland'): WILD, ('landuse', 'meadow'): WILD, ('landuse', 'brownfield'): WILD, ('natural', 'heath'): WILD,
        ('natural', 'wood'): WOOD, ('landuse', 'forest'): WOOD, ('landuse', 'allotments'): PLOTS, ('landuse', 'orchard'): PLOTS, ('landuse', 'cemetery'): GRAVES,
        ('natural', 'wetland'): WET, ('natural', 'beach'): SAND, ('natural', 'water'): WATER, **({('landuse', 'military'): 15} if frame.CITY == 'tapa' else {})}          # (15: left as it is, no plants and no fences)

to, back = Transformer.from_crs(4326, 3301, always_xy=True), Transformer.from_crs(3301, 4326, always_xy=True)
(w, s), (e, n) = back.transform(X0 + E0 - 400, N0 - Z1 - 400), back.transform(X1 + E0 + 400, N0 - Z0 + 400)
w -= 0.01; e += 0.01; s -= 0.005; n += 0.005
found = []
for o in osmium.FileProcessor(sys.argv[1]).with_areas().with_filter(osmium.filter.KeyFilter('natural', 'landuse', 'leisure')):
    if not o.is_area(): continue
    z = next((KIND[(k, o.tags[k])] for k in ('natural', 'landuse', 'leisure') if k in o.tags and (k, o.tags[k]) in KIND), None)
    if z is None: continue
    for r in o.outer_rings():
        q = [(c.lon, c.lat) for c in r]
        if not any(w < a < e and s < b < n for a, b in q): continue
        dots = lambda ring: [((p[0] - E0 - X0) / C, (N0 - p[1] - Z0) / C) for p in (to.transform(c.lon, c.lat) for c in ring)]
        ring = dots(r); area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:])))
        found.append((area, z, ring, [dots(h) for h in o.inner_rings(r)]))
W, H = int((X1 - X0) / C), int((Z1 - Z0) / C); grid = np.zeros((H, W), np.uint8)
for area, z, ring, holes in sorted(found, key=lambda f: -f[0]):       # (a small area lies over the large one it is in)
    m = Image.new('1', (W, H)); d = ImageDraw.Draw(m); d.polygon(ring, fill=1)
    for h in holes: d.polygon(h, fill=0)
    m = np.asarray(m)
    if z == PARK: m = m & ~np.isin(grid, (WET, WILD, WOOD, SAND))      # (a park's own wood, a marsh in a reserve)
    grid[m & (grid != 15)] = z
sea = np.zeros_like(grid, bool); sand = grid == SAND
# (the sea is no area here: the empty cells the beach and the marshes look out on, south of them)
land = ~np.isin(grid, (SAND, 0)); inland = distance_transform_edt(~land) * C
grid[sand & (inland < 26)] = DUNE
near = distance_transform_edt(grid != WATER) * C
grid[(near < 9) & np.isin(grid, (0, HOME, PARK, WILD, WOOD))] = BANK
if frame.CITY == 'tapa': grid[grid == WET] = 14              # (no coast there: Tallinn's bogs, `BOG` of the game's greens.js)
open(OUT, 'wb').write(gzip.compress(struct.pack('<2H', grid.shape[1], grid.shape[0]) + grid.astype(np.uint8).tobytes(), 9))          # (its width and height, then a byte a cell)
print(OUT, W, 'x', H, os.path.getsize(OUT) // 1024, 'KB', {int(k): int(v) for k, v in zip(*np.unique(grid, return_counts=True))})
cut()                                                             # (the map squares' own files)
