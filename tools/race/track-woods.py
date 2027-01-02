"""Where the woods along a lap are, for Rapla's wood floor there (src/world/trackwoods.js; Martin, 16 Dec 2026: "the nice
rapla grass to velodrome and new trees and undergrowth to the forest parts of the race track", "possible to preload when
city is being loaded ... waiting 2 sec more behind the loading bar is better than issue later on", and that evening "could
you add the beautiful undergrowth layer that we added to rapla and pirita kose, also to: tartu toomemägi and majoraadi and
ülenurma sides and ends of airstrip. tallinn velodrome. pärnu both tracks aswell").

  python3 tools/race/track-woods.py <area> [preview.png]      area: pirita, toome, raadi, audru, drag (AREAS below), or
                                                              spot-<id> (SPOTS below), or `spots` for all of those

The big map's named spots that no lap's area covers are areas of their own, round one point (Martin, 17 Dec 2026: "adding
the nice grass with litter to the grass around all the spawn spot on every map"): the page builds their floor's mask and
no plants (trackwoods.js SPOTS), so the field's litter lies round them and the wood's litter under any wood near them.

The plants are made on the page at its start, before DRIVE, so they need the woods and the ground's height along the whole
lap before its map squares are loaded. So they are read here from the squares' files (<city data>/sec/*.kvs) once, and
written as one picture, <city data>/<area>-woods.png, 4 m a pixel over the box of the area's laps and FIELD m round (Pirita: a fixed box):
  red   255 where a wood's floor is: trees standing close (at least DENSE stems in 20 by 20 m), no house within HOUSE m (a
        garden's trees are not a wood: Kose and Merivälja are lived in under their pines), and no road, path or water in
        the cell (the map's surface); the ground's program reads it as the floor's mask (WOOD in src/world/terrain.js)
  green, blue  the ground's height in the cell's middle, centimetres + 10000, high byte in green, wherever a lap is
        within REACH m (0 elsewhere)
  alpha 255 (a browser would change the colours of a pixel that is not wholly opaque).
And <city data>/<area>-woods.json: the stems within REACH of a lap that stand in a wood, [x, z] at a decimetre, for the
young trees beside them. Run it again after a new bake of the squares along the area's laps.
"""
import gzip, json, os, struct, sys
import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../')
# area: (the city's data folder, its laps' files in src/race, a fixed box or None for the laps' own, and the stems a wood
# wants in 20 by 20 m and the metres it keeps from a house: a town's park is a wood of fewer stems between its buildings)
AREAS = {
    'pirita': ('tln/', ['pirita', 'velopath'], (-1250.0, -1258.0, 2560.0), 6, 22.0),      # Pirita-Kose and the velodrome
    'toome': ('', ['track'], None, 3, 8.0),                                            # Tartu: Toomemägi
    'raadi': ('', ['raadi'], None, 3, 10.0),                                            # Tartu: Majoraadi
    'audru': ('prn/', ['audru', 'audrurx'], None, 6, 22.0),                             # Pärnu: the circuit and its rallycross
    'ermland': ('', ['ermland'], None, 3, 8.0),                                       # Tartu: the ERM jump's landing ground
    'vanamoisa': ('', ['vanamoisa'], None, 3, 8.0),                                   # Tartu: the Vanamõisa ringrada (its floor alone, no plants)
    'ahvenisto': ('hml/', ['ahvenisto'], None, 6, 22.0),                               # Hämeenlinna: the Ahvenisto circuit
    'tapacross': ('tln/', ['tapacross'], None, 6, 12.0),                               # Tapa's autocross track (its floor alone, no plants)
    'thunder': ('hel/', ['thunder'], None, 3, 8.0),                                   # Helsinki: the Thunder circuit (its floor alone, no plants)
    'vantaa': ('hel/', ['vantaa'], None, 6, 12.0),                                     # Helsinki: Vantaa's kart track beside the airport
    'bikernieki': ('riga/', ['bikernieki'], None, 6, 12.0),                            # Riga: the Biķernieki circuit in its pine forest
    'drag': ('', ['dragpath'], None, 6, 22.0),                                         # Tartu: the Ülenurme drag strip (open
                                                                                       # airfield: no wood, the field litter alone)
}
# the spots (their places as the big map has them: src/world/spots.js, tln/spots.js, prn/spots.js, rpl/spots.js; keep both
# lists in step with SPOTS in src/world/trackwoods.js)
SPOTS = {
    'erm': ('', (3426.2, 749.1)), 'tigutorn': ('', (2167, 3127)), 'vaksal': ('', (534.8, 3560.6)), 'kaarsild': ('', (1580.8, 2787.7)), 'tamme': ('', (985.4, 4463.1)), 'lodjakoda': ('', (880.4, 1655)), 'pauluse': ('', (1101.5, 3837)), 'tagurpidi': ('', (2517.5, 1308.5)),
    'oldtown': ('tln/', (-5694, 2905)), 'lennusadam': ('tln/', (-6098, 1238)), 'kadriorg': ('tln/', (-3060, 2790.5)),
    'lauluvaljak': ('tln/', (-2135, 2124)), 'teletorn': ('tln/', (2274, -1130)), 'airport': ('tln/', (-2650, 5395)),
    'kopli': ('tln/', (-9526, 22.2)), 'nomme': ('tln/', (-9157.8, 8413.2)), 'fkkart': ('tln/', (-12498.7, 6370.1)),
    'linnahall': ('tln/', (-5238.9, 1863.2)), 'tartumnt': ('tln/', (-4618, 3460)),
    'prnmud': ('prn/', (2726.5, 3051)), 'endla': ('prn/', (2729.5, 1796)),
    'raplakirik': ('rpl/', (-2756, 1832)), 'raplajaam': ('rpl/', (-562, 3344)),
    'raplaloko': ('rpl/', (-2669, 1512)),
}
for k, (dd, xz) in SPOTS.items():
    AREAS['spot-' + k] = (dd, [xz], None, 3, 8.0)
if sys.argv[1] == 'spots':
    import subprocess
    for k in SPOTS:
        subprocess.run([sys.executable, __file__, 'spot-' + k], check=True)
    sys.exit(0)
AREA = sys.argv[1]
DATA, LAPS, BOX, DENSE, HOUSE = AREAS[AREA]
C = 4.0
REACH = 80.0
FIELD = 170.0                               # the open fields' litter reaches 160 m (fieldReach in woodfloor.js)
P = np.concatenate([np.array([f], float) if isinstance(f, tuple) else np.array(json.load(open(ROOT + f'src/race/{f}.json'))['pts'], float)[:, :2] for f in LAPS])
if BOX:
    X0, Z0, W = BOX
else:
    lo, hi = P.min(0) - FIELD, P.max(0) + FIELD
    W = float(np.ceil(max(hi - lo) / 64) * 64)
    X0, Z0 = float(np.floor((lo[0] + hi[0] - W) / 2 / C) * C), float(np.floor((lo[1] + hi[1] - W) / 2 / C) * C)
NC = int(W / C)
meta = json.load(open(ROOT + f'public/data/{DATA}meta.json'))
S, G0 = meta['sector']['size'], meta['sector']['grid0']
hn, hres, hs, hoff = meta['height']['n'], meta['height']['res'], meta['height']['scale'], meta['height']['offset']
sn, sres, dn = meta['surface']['n'], meta['surface']['res'], meta['sdf']['n']

trees, houses = [], []
H = np.zeros((NC, NC), np.float32)          # ground height at each cell's middle
road = np.zeros((NC, NC), bool)             # a road, path or water anywhere in the cell
cx = X0 + (np.arange(NC) + 0.5) * C
for sx in range(int((X0 - G0) // S), int((X0 + W - G0) // S) + 1):
    for sz in range(int((Z0 - G0) // S), int((Z0 + W - G0) // S) + 1):
        f = ROOT + f'public/data/{DATA}sec/{sx}_{sz}.kvs'
        if not os.path.exists(f):
            continue
        b = open(f, 'rb').read()
        if b[:2] == b'\x1f\x8b':
            b = gzip.decompress(b)
        h = struct.unpack('8I', b[:32]); nv, nt = h[4], h[5]
        o = 32
        Hs = np.frombuffer(b[o:o + hn * hn * 2], np.uint16).reshape(hn, hn).astype(np.float32) * hs + hoff; o += hn * hn * 2
        Ss = np.frombuffer(b[o:o + sn * sn], np.uint8).reshape(sn, sn); o += sn * sn
        o += dn * dn
        pq = np.frombuffer(b[o:o + nv * 6], np.int16).reshape(-1, 3); o += nv * 15
        trees.append(np.frombuffer(b[o:o + nt * 24], np.float32).reshape(-1, 6))
        sx0, sz0 = G0 + sx * S, G0 + sz * S
        if nv:
            houses.append(np.stack([sx0 + pq[:, 0] * 0.05, sz0 + pq[:, 2] * 0.05], 1))
        # the cells whose middle is in this square: height (bilinear, as heightAt), and the surface over the cell
        ix = np.nonzero((cx >= sx0) & (cx < sx0 + S))[0]
        iz = np.nonzero((cx - X0 + Z0 >= sz0) & (cx - X0 + Z0 < sz0 + S))[0]
        if not len(ix) or not len(iz):
            continue
        fx = (cx[ix] - sx0) / hres; fz = (Z0 + (iz + 0.5) * C - sz0) / hres
        c0 = np.minimum(fx.astype(int), hn - 2); r0 = np.minimum(fz.astype(int), hn - 2)
        tx = (fx - c0)[None, :]; tz = (fz - r0)[:, None]
        R, Cc = r0[:, None], c0[None, :]
        H[np.ix_(iz, ix)] = (Hs[R, Cc] * (1 - tx) + Hs[R, Cc + 1] * tx) * (1 - tz) + (Hs[R + 1, Cc] * (1 - tx) + Hs[R + 1, Cc + 1] * tx) * tz
        k = int(C / sres)
        for dz in range(k):
            for dx in range(k):
                px = np.minimum(((cx[ix] - C / 2 - sx0) / sres).astype(int) + dx, sn - 1)
                pz = np.minimum(((Z0 + iz * C - sz0) / sres).astype(int) + dz, sn - 1)
                road[np.ix_(iz, ix)] |= Ss[pz[:, None], px[None, :]] != 0
T = np.concatenate(trees)
HO = np.concatenate(houses) if houses else np.zeros((0, 2))

def grid(xz):
    ix = ((xz[:, 0] - X0) / C).astype(int); iz = ((xz[:, 1] - Z0) / C).astype(int)
    ok = (ix >= 0) & (iz >= 0) & (ix < NC) & (iz < NC)
    g = np.zeros((NC, NC), np.float32); np.add.at(g, (iz[ok], ix[ok]), 1)
    return g

def box(a, k):
    p = np.pad(a, k // 2); c = np.pad(np.cumsum(np.cumsum(p, 0), 1), ((1, 0), (1, 0)))
    return c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]

def near(mask, r):
    """cells within r cells of a set cell (a disc)"""
    out = np.zeros_like(mask)
    for dz in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dz * dz <= r * r:
                out |= np.roll(np.roll(mask, dz, 0), dx, 1)
    return out

# Yards that somebody measured since (Martin, 2 Jan 2027, of the houses on the left after the Bikernieki spawn): the survey's trees in there stood on the roofs. No wood, no young trees.
BARE = {'bikernieki': [[(7857.2, -2031.0), (7860.4, -2045.4), (7882.2, -2054.6), (7896.7, -2071.6), (7943.0, -2067.2), (7934.9, -2037.7), (7969.1, -1956.7), (7913.8, -1933.3), (7898.6, -1955.1), (7878.5, -1993.3), (7875.0, -2000.5), (7871.7, -2000.7)]]}
def inside(P, x, z):
    r = np.zeros(np.shape(x), bool)
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]):
        r ^= ((b > z) != (d > z)) & (x < (c - a) * (z - b) / (d - b if d != b else 1e-9) + a)
    return r

dense = box(grid(T[:, [0, 2]]), 5) >= DENSE
house = near(grid(HO) > 0, int(HOUSE / C))
stem = near(grid(T[:, [0, 2]]) > 0, 2)                  # within about 7 m of a stem, as Rapla's floor
# metres from each cell to the lap's middle
d = np.full((NC, NC), 1e9, np.float32)
gx, gz = np.meshgrid(cx, Z0 + (np.arange(NC) + 0.5) * C)
for i in range(0, len(P), 3):
    x, z = P[i]
    a0, a1 = max(0, int((x - X0 - REACH - 10) / C)), min(NC, int((x - X0 + REACH + 10) / C) + 1)
    b0, b1 = max(0, int((z - Z0 - REACH - 10) / C)), min(NC, int((z - Z0 + REACH + 10) / C) + 1)
    sub = np.hypot(gx[b0:b1, a0:a1] - x, gz[b0:b1, a0:a1] - z)
    d[b0:b1, a0:a1] = np.minimum(d[b0:b1, a0:a1], sub)
lapnear = d <= REACH
wood = dense & stem & ~house & ~road & lapnear
for Q in BARE.get(AREA, []): wood &= ~inside(Q, gx, gz)
# (a lone cell or two of wood between gardens is no wood: keep cells with wood round them)
wood &= box(wood.astype(np.float32), 5) >= 8
OUT = ROOT + f'public/data/{DATA}{AREA}-woods'
hc = np.where(d <= REACH + 8, np.clip(np.round(H * 100) + 10000, 1, 65535), 0).astype(np.uint16)
img = np.zeros((NC, NC, 4), np.uint8)
img[..., 0] = wood * 255
img[..., 1] = hc >> 8
img[..., 2] = hc & 255
img[..., 3] = 255
Image.fromarray(img, 'RGBA').save(OUT + '.png', optimize=True)
tw = T[:, [0, 2]]
ti = ((tw - [X0, Z0]) / C).astype(int)
ok = (ti[:, 0] >= 0) & (ti[:, 1] >= 0) & (ti[:, 0] < NC) & (ti[:, 1] < NC)
tw, ti = tw[ok], ti[ok]
inw = wood[ti[:, 1], ti[:, 0]] | near(wood, 1)[ti[:, 1], ti[:, 0]]
inw &= d[ti[:, 1], ti[:, 0]] <= 60
for Q in BARE.get(AREA, []): inw &= ~inside(Q, tw[:, 0], tw[:, 1])
keep = tw[inw]
json.dump({'x0': X0, 'z0': Z0, 'cell': C, 'n': NC, 'reach': REACH, 'trees': [round(float(v), 1) for v in keep.ravel()]},
          open(OUT + '.json', 'w'), separators=(',', ':'))
print(f'{AREA}: {NC} cells a side from {X0}, {Z0}; wood cells {int(wood.sum())} ({wood.sum() * C * C / 1e4:.1f} ha), stems kept {len(keep)}, png {os.path.getsize(OUT + '.png')} B, json {os.path.getsize(OUT + '.json')} B')
if len(sys.argv) > 2:
    pv = np.zeros((NC, NC, 3), np.uint8)
    pv[..., 1] = np.where(dense, 70, 0); pv[..., 2] = np.where(house, 120, 0); pv[..., 0] = np.where(road, 60, 0)
    pv[wood] = (60, 230, 60)
    for x, z in P[::2]:
        pv[int((z - Z0) / C), int((x - X0) / C)] = (255, 255, 255)
    Image.fromarray(pv).save(sys.argv[2])
