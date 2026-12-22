#!/usr/bin/env python3
"""The tarmac round the Ahvenisto circuit kept to the ground that can carry it: off the banks, in clean shapes.

Martin, 22 Dec 2026, with a picture of the south bend's outside: "also in some places the asphalt is running down the
hill". The bake reads the pack's tarmac off the 2026 photo (grey and not green, tools/fin/bake.py `asph`), and a bank with
dusty stones, dry grass or a paler strip on it is grey too: tongues of tarmac ran from the service road down to the lap.

What it does, in public/data/hml/vectors.json's `areas` (the painter's) and sec/*.kvs's surfaces (the wheels'), inside the
circuit's pack alone and never on the lap itself or a road of the map:
- ground steeper than STEEP on the map's own heights (evened over some 3 m) is no tarmac;
- what is left is opened by OPEN m (a tongue narrower than twice that goes; the lap's own strip counts as tarmac for it, so
  an apron along the lap stays) and closed by CLOSE m, holes under HOLE m2 filled, pieces under SMALL m2 dropped;
- the aprons beside the lap run with it: how far each goes past the painted edge is evened along the lap (he, the same
  hour: "around the stadium area, the edges between grass and tarmac ... they are following heavily to one side then to
  other side"), and every outline is drawn round, so no photo pixel shows as a step.
What goes is grass again, to the look and under the wheels.

  python3 tools/fin/ahvenisto-aprons.py [--dry out.jpg]        (after every tools/fin/bake.py; a second run changes nothing
                                                                but a corner here and there)
"""
import gzip, json, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from shapely.geometry import Polygon, box, LineString
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import YARD

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
HML = os.path.join(ROOT, 'public/data/hml')
STEEP, OPEN, CLOSE, SMALL, HOLE = 0.19, 2.0, 1.5, 70.0, 40.0
BAND, ROUND = 14.0, 2.2                                  # m past the lap's edge an apron is evened in; the outlines' softness
R = 0.5                                                   # m a cell of the working grid
GRASS, PAVED = 0, 1
meta = json.load(open(f'{HML}/meta.json'))
PX0, PZ0, PX1, PZ1 = meta['stage']['pack']
W, H = int((PX1 - PX0) / R), int((PZ1 - PZ0) / R)
G0, SIZE = meta['sector']['grid0'], meta['sector']['size']


def rast(rings, holes=()):
    im = Image.new('L', (W, H)); d = ImageDraw.Draw(im)
    T = lambda ps: [((x - PX0) / R - 0.5, (z - PZ0) / R - 0.5) for x, z in ps]
    for o in rings:
        if len(o) > 2: d.polygon(T(o), fill=1)
    for o in holes:
        if len(o) > 2: d.polygon(T(o), fill=0)
    return np.array(im) > 0


# the map's heights and surfaces over the pack
secs = {}
hx = np.zeros((H, W), 'float32')
gx, gz = PX0 + (np.arange(W) + 0.5) * R, PZ0 + (np.arange(H) + 0.5) * R
for sx in range(int((PX0 - G0) // SIZE), int((PX1 - G0) // SIZE) + 1):
    for sz in range(int((PZ0 - G0) // SIZE), int((PZ1 - G0) // SIZE) + 1):
        raw = bytearray(gzip.decompress(open(f'{HML}/sec/{sx}_{sz}.kvs', 'rb').read()))
        hn, sn = struct.unpack('<2I', raw[4:12])
        secs[sx, sz] = (raw, hn, sn)
        h = np.frombuffer(bytes(raw[32:32 + hn * hn * 2]), '<u2').reshape(hn, hn) * meta['height']['scale'] + meta['height']['offset']
        c = np.where((gx >= G0 + sx * SIZE) & (gx < G0 + (sx + 1) * SIZE))[0]; r = np.where((gz >= G0 + sz * SIZE) & (gz < G0 + (sz + 1) * SIZE))[0]
        if len(c) and len(r):
            q = np.meshgrid((gz[r] - G0 - sz * SIZE) / meta['height']['res'], (gx[c] - G0 - sx * SIZE) / meta['height']['res'], indexing='ij')
            hx[r[0]:r[-1] + 1, c[0]:c[-1] + 1] = ndi.map_coordinates(h, q, order=1)
hs = ndi.gaussian_filter(hx, 3.0)                          # (1.5 m: the grid's own creases and the evened look of 3 m)
dz_, dx_ = np.gradient(hs, R)
slope = np.hypot(dx_, dz_)

V = json.load(open(f'{HML}/vectors.json'))
S = json.load(open(f'{ROOT}/src/world/hml/ahvenisto-shape.json'))
L_, R_ = S['L'], S['R']
lap = rast([[L_[i], L_[(i + 1) % len(L_)], R_[(i + 1) % len(L_)], R_[i]] for i in range(len(L_))])
lap_poly = unary_union([Polygon([L_[i], L_[(i + 1) % len(L_)], R_[(i + 1) % len(L_)], R_[i]]).buffer(0.05) for i in range(len(L_))])
pack = box(PX0, PZ0, PX1, PZ1)
mine, rest = [], []
for a in V['areas']:
    p = Polygon(a['outer'], a.get('holes', [])).buffer(0) if len(a['outer']) > 2 else Polygon()
    # (the pack's own pieces: tarmac of the photo's, wholly inside it, and not one of the lap's own strips)
    if a['t'] == 1 and not p.is_empty and pack.contains(p) and p.intersection(lap_poly).area < 0.6 * p.area: mine.append((a, p))
    else: rest.append(a)
old = rast([a['outer'] for a, _ in mine], [h for a, _ in mine for h in a.get('holes', [])])
extra = rast([YARD])
road = rast([list(LineString(r['pts']).buffer(r['w'] / 2 + 0.3, cap_style=2).exterior.coords) for r in V['roads'] if len(r['pts']) > 1 and LineString(r['pts']).intersects(pack)])


def disc(m):
    n = int(round(m / R)); y, x = np.mgrid[-n:n + 1, -n:n + 1]
    return x * x + y * y <= n * n + 0.5


flat = (old | extra) & (slope < STEEP)
m = ndi.binary_opening(flat | lap, disc(OPEN)) & flat
m = ndi.binary_closing(m | lap, disc(CLOSE)) & (slope < STEEP) & ~lap
hl, n = ndi.label(~(m | lap))
sz_ = ndi.sum(np.ones_like(hl), hl, np.arange(1, n + 1)) * R * R
m |= np.isin(hl, np.arange(1, n + 1)[sz_ < HOLE]) & (slope < STEEP * 1.3)

# the aprons along the lap: how far the tarmac goes on past the painted edge, station by station, evened along the lap (the
# middle one of 22 m, then a soft 6 m), so an apron's edge runs with the track and does not wander from side to side
LA, RA = np.array(L_, float), np.array(R_, float); NL = len(LA)
UP = 4                                                     # (stations worked four times as close as the lap's own points)
idx = np.arange(NL * UP) / UP; i0 = idx.astype(int); f_ = (idx - i0)[:, None]; i1 = (i0 + 1) % NL
D = np.arange(0.25, BAND, R / 2)
both = m | lap
for e, o_ in ((LA, RA), (RA, LA)):
    E = e[i0] * (1 - f_) + e[i1] * f_; O = o_[i0] * (1 - f_) + o_[i1] * f_
    nrm = (E - O) / np.linalg.norm(E - O, axis=1)[:, None]
    P = E[:, None] + nrm[:, None] * D[None, :, None]
    c = np.clip(((P[..., 0] - PX0) / R).astype(int), 0, W - 1); r = np.clip(((P[..., 1] - PZ0) / R).astype(int), 0, H - 1)
    on = both[r, c]
    miss = ~on; miss[:, :-1] &= ~on[:, 1:]                 # (two in a row: a lone cell is no edge)
    ext = np.where(miss.any(1), D[miss.argmax(1)] - R / 4, BAND); ext[miss[:, 0]] = 0
    ev = ndi.gaussian_filter1d(ndi.median_filter(ext, size=11 * UP + 1, mode='wrap'), 3 * UP, mode='wrap')
    ev[ev < 1.0] = 0
    inn, out_ = D[None] < ext[:, None], D[None] < ev[:, None]
    # (where the strip was: gone; where it is now: tarmac, never up a bank)
    m[r[inn & ~out_], c[inn & ~out_]] = False
    add = out_ & ~inn; ok = slope[r[add], c[add]] < STEEP * 1.15
    m[r[add][ok], c[add][ok]] = True
m &= ~lap
# and every outline drawn round: the mask as a soft field, cut at its middle
F = ndi.gaussian_filter((m | lap).astype('float32'), ROUND / R)
m = (F > 0.5) & ~lap
lb, n = ndi.label(m)
sz_ = ndi.sum(m, lb, np.arange(1, n + 1)) * R * R
keep = np.isin(lb, np.arange(1, n + 1)[sz_ >= SMALL])

import rasterio.features
col = np.zeros((H, W, 3), 'float32')                       # (each spot's own piece's tone, for the new pieces' mean)
for a, _ in mine: col[rast([a['outer']])] = a['c']
col[extra & (col.sum(-1) == 0)] = np.median(col[ndi.binary_dilation(extra, iterations=40) & (col.sum(-1) > 0)], 0)
lb, n = ndi.label(keep)


def calm(ring):                                            # a ring of cell steps as an even line: a point every 0.5 m, softened over 1.2 m
    p = np.array(ring[:-1], float); q = np.r_[p, p[:1]]
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = max(8, int(d[-1] / 0.5)); t = np.linspace(0, d[-1], n, endpoint=False)
    xy = np.c_[np.interp(t, d, q[:, 0]), np.interp(t, d, q[:, 1])]
    return ndi.gaussian_filter1d(xy, 2.4, axis=0, mode='wrap')


new = []
for geom, v in rasterio.features.shapes(lb.astype('int32'), mask=lb > 0, transform=(R, 0, PX0, 0, R, PZ0)):
    g = Polygon(calm(geom['coordinates'][0]), [calm(h) for h in geom['coordinates'][1:] if Polygon(h).area > HOLE * 0.6]).buffer(0)
    # (under the lap's own strip a touch, so no grass shows between the two)
    g = unary_union([g, g.buffer(1.5).intersection(lap_poly.buffer(0.3)).buffer(0)]).buffer(0.4).buffer(-0.4).simplify(0.06)
    c = col[(lb == int(v)) & (col.sum(-1) > 0)].mean(0)
    for part in getattr(g, 'geoms', [g]):
        if part.geom_type != 'Polygon' or part.area < SMALL * 0.7: continue
        a = {'t': 1, 'c': [int(q) for q in c], 'outer': [[round(x, 1), round(z, 1)] for x, z in part.exterior.coords[:-1]]}
        hl_ = [[[round(x, 1), round(z, 1)] for x, z in h.coords[:-1]] for h in part.interiors if Polygon(h).area > 6]
        if hl_: a['holes'] = hl_
        new.append(a)
now = rast([a['outer'] for a in new], [h for a in new for h in a.get('holes', [])])
print(f'{len(mine)} pieces, {old.sum() * R * R:.0f} m2 ({(old & (slope >= STEEP)).sum() * R * R:.0f} on a bank) -> {len(new)} pieces, {now.sum() * R * R:.0f} m2 ({(now & (slope >= STEEP * 1.15)).sum() * R * R:.0f} on a bank)')

if '--dry' in sys.argv:
    im = np.stack([np.clip(60 + 400 * slope, 0, 255)] * 3, -1).astype('uint8')
    im[lap] = (200, 60, 170); im[now] = (230, 200, 60); im[old & ~now & ~lap] = (220, 60, 50); im[now & ~old] = (60, 200, 90)
    im[road & ~now & ~lap] = (90, 140, 230)
    Image.fromarray(im).save(sys.argv[sys.argv.index('--dry') + 1], quality=90)
    sys.exit()
# the areas where the pack's were, before the lap's strips; the surfaces with them (1 m cells)
at = min(i for i, a in enumerate(V['areas']) if a is mine[0][0])
V['areas'] = rest[:at] + new + rest[at:]
json.dump(V, open(f'{HML}/vectors.json', 'w'), separators=(',', ':'))
half = lambda b: b.reshape(H // 2, 2, W // 2, 2).sum((1, 3)) >= 2
gone, come = half(old & ~now & ~lap & ~road), half(now & ~lap)
for (sx, sz), (raw, hn, sn) in secs.items():
    o = 32 + hn * hn * 2
    sf = np.frombuffer(bytes(raw[o:o + sn * sn]), 'uint8').reshape(sn, sn).copy(); was = sf.copy()
    x0, z0 = int(PX0 - G0 - sx * SIZE), int(PZ0 - G0 - sz * SIZE)      # (the pack's corner in this square's cells)
    r0, r1, c0, c1 = max(0, z0), min(sn, z0 + H // 2), max(0, x0), min(sn, x0 + W // 2)
    if r1 <= r0 or c1 <= c0: continue
    v = sf[r0:r1, c0:c1]; g, k = gone[r0 - z0:r1 - z0, c0 - x0:c1 - x0], come[r0 - z0:r1 - z0, c0 - x0:c1 - x0]
    v[g & (v == PAVED)] = GRASS; v[k & (v != 4)] = PAVED
    if (sf != was).any():
        raw[o:o + sn * sn] = sf.tobytes()
        open(f'{HML}/sec/{sx}_{sz}.kvs', 'wb').write(gzip.compress(bytes(raw), 6))
        print(f'  square {sx}_{sz}: {(sf != was).sum()} m2 of surface changed')
