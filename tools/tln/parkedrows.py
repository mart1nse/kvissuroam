"""Rows of parked cars on Tallinn's car parks (src/world/tln/parkedtln.js), 30 Nov 2026.

python3 tools/tln/parkedrows.py /path/to/estonia.osm.pbf  ->  prints the TLN_ROWS lines

From OpenStreetMap: along each side of every parking aisle (service=parking_aisle), 5.6 m out, a row of bays 2.6 m
apart, kept only where nine in ten bays lie, nose and tail, inside a surface car park's outline (amenity=parking, not
underground, multi-storey, rooftop or street side) and the row is inside the drivable map (tools/bake/
boundary_tallinn.json). Then up to 55 bays round each of the big map's spots (src/world/tln/spots.js) and single rows
of at most 22 bays here and there, 250 m apart, to about 700 bays. The Läike tee dealers are left out (laike.js).
Needs: pip install osmium shapely
"""
import json, math, random, sys
import osmium
from shapely.geometry import Polygon, Point
from shapely.strtree import STRtree

# L-EST97 (EPSG:3301) and the Tallinn map's frame: x = E - 548000, z = 6592000 - N
a = 6378137.0; f = 1 / 298.257222101; e = math.sqrt(2 * f - f * f)
p1 = math.radians(59 + 20 / 60); p2 = math.radians(58); p0 = math.radians(57.51755393055556); l0 = math.radians(24)
m = lambda p: math.cos(p) / math.sqrt(1 - (e * math.sin(p)) ** 2)
t = lambda p: math.tan(math.pi / 4 - p / 2) / ((1 - e * math.sin(p)) / (1 + e * math.sin(p))) ** (e / 2)
n = (math.log(m(p1)) - math.log(m(p2))) / (math.log(t(p1)) - math.log(t(p2))); F = m(p1) / (n * t(p1) ** n); r0 = a * F * t(p0) ** n
def xz(lat, lon):
    r = a * F * t(math.radians(lat)) ** n; th = n * (math.radians(lon) - l0)
    return 500000 + r * math.sin(th) - 548000, 6592000 - (6375000 + r0 - r * math.cos(th))

BOX = (24.55, 59.33, 24.95, 59.48)
class H(osmium.SimpleHandler):
    def __init__(s): super().__init__(); s.out = []
    def way(s, w):
        tg = dict(w.tags)
        if not (tg.get('service') == 'parking_aisle' or tg.get('amenity') == 'parking'): return
        try: pts = [(nd.lat, nd.lon) for nd in w.nodes]
        except Exception: return
        if not pts or not (BOX[1] < pts[0][0] < BOX[3] and BOX[0] < pts[0][1] < BOX[2]): return
        s.out.append({'id': w.id, 't': tg, 'p': [xz(la, lo) for la, lo in pts]})
h = H(); h.apply_file(sys.argv[1], locations=True)

polys = []
for o in h.out:
    tg = o['t']
    if tg.get('amenity') == 'parking' and len(o['p']) >= 4 and o['p'][0] == o['p'][-1]:
        if tg.get('parking') in ('underground', 'multi-storey', 'rooftop', 'garage_boxes', 'carports', 'street_side', 'lane'): continue
        try:
            P = Polygon(o['p']).buffer(0)
            if P.area > 150: polys.append(P)
        except Exception: pass
tree = STRtree(polys)
B = json.load(open('tools/bake/boundary_tallinn.json'))
inside = Polygon([(x - 548000, 6592000 - y) for x, y in B]).buffer(0)

rows = []
for o in h.out:
    if o['t'].get('service') != 'parking_aisle': continue
    P = o['p']
    for i in range(len(P) - 1):
        A, Bp = P[i], P[i + 1]; L = math.hypot(Bp[0] - A[0], Bp[1] - A[1])
        if L < 8: continue
        ux, uz = (Bp[0] - A[0]) / L, (Bp[1] - A[1]) / L; nx, nz = -uz, ux
        for side in (-1, 1):
            off = 5.6 * side
            a2 = (A[0] + nx * off + ux * 1.5, A[1] + nz * off + uz * 1.5); b2 = (Bp[0] + nx * off - ux * 1.5, Bp[1] + nz * off - uz * 1.5)
            k = int((L - 3) / 2.6)
            if k < 3: continue
            ok = 0
            for j in range(k):
                q = (j + 0.5) / k; x = a2[0] + (b2[0] - a2[0]) * q; z = a2[1] + (b2[1] - a2[1]) * q
                pt = Point(x, z)
                if any(polys[c].contains(pt) and polys[c].contains(Point(x + nx * 2.2 * side, z + nz * 2.2 * side)) for c in tree.query(pt)): ok += 1
            c = ((a2[0] + b2[0]) / 2, (a2[1] + b2[1]) / 2)
            if ok >= k * 0.9 and inside.contains(Point(c)):
                rows.append({'a': a2, 'b': b2, 'n': k, 'c': c, 'w': o['id']})

SPOTS = [(-5694, 2905), (-6098, 1238), (-3180, 2838), (-2135, 2124), (-460, 336), (2274, -1130), (-2650, 5395), (-9868, 527), (-12048, 3100), (-9101, 8558)]
DEALERS = (-1060, 7775)
d = lambda r, x, z: math.hypot(r['c'][0] - x, r['c'][1] - z)
out, used = [], set()
for x, z in SPOTS:
    tot = 0
    for r in sorted([r for r in rows if d(r, x, z) < 500], key=lambda r: d(r, x, z)):
        if r['w'] in used or r['n'] > 22: continue
        out.append(r); used.add(r['w']); tot += r['n']
        if tot >= 55: break
random.seed(11)
rest = [r for r in rows if r['w'] not in used and r['n'] <= 22 and d(r, *DEALERS) > 150]
random.shuffle(rest)
tot = sum(r['n'] for r in out)
for r in rest:
    if tot >= 700: break
    if any(d(r, *q['c']) < 250 for q in out): continue
    out.append(r); tot += r['n']
print(f'// {len(out)} rows, {tot} bays', file=sys.stderr)
for r in out: print('[%g, %g, %g, %g, %d],' % (round(r['a'][0], 1), round(r['a'][1], 1), round(r['b'][0], 1), round(r['b'][1], 1), r['n']))
