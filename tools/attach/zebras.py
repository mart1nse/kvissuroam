"""White paint on a town's streets that the game's own rule (src/world/roads.js, lines along the middle) does not know: zebra crossings
and the lines of parking bays, as `marks` of the map squares (sv/<square>.json: [x0, z0, x1, z1, level, width] a stroke).

    python3 tools/attach/zebras.py tapa [nodes.json] [--skip 21_5,21_6]

nodes.json: places.py's list of OpenStreetMap's points ((c) OpenStreetMap contributors, ODbL); the crossings found in it are kept in
tools/<town>/crossings.json (with the road register's from the bake), so a later run needs nothing; tools/<town>/crossings.txt has those read off the air photo by eye (`x z` a line). A zebra lies across the road its point is on: bars of half a metre
and 3 m along the road, over the tarmac's width. tools/<town>/bays.txt, read off the air photo by eye, a row of bays a line:
`ax az bx bz lines length turn`: the first line's and the last one's beginning, how many, how long, and which way they go (degrees from
the row's own way, clockwise as the map lies). Run again after a road's width changes; what it wrote before is taken out first."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
args = [a for a in sys.argv[1:] if not a.startswith('--')]
skip = set(sys.argv[sys.argv.index('--skip') + 1].split(',')) if '--skip' in sys.argv else set()
args = [a for a in args if a not in skip and ',' not in a]
town = args[0]
T = json.load(open(f'{HERE}/{town}.json'))
ROOT = os.path.join(HERE, '..', '..')
CITY = os.path.join(ROOT, 'public/data', {'tallinn': 'tln', 'tartu': ''}[T['city']])
S, G = 640, -800
KEPT = f'{HERE}/../{town}/crossings.json'
WAYS = {'Tänav', 'Põhimaantee', 'Tugimaantee', 'Kõrvalmaantee', 'Ramp või ühenduste', 'Muu tee'}
MARK = 0.501                                                   # (a bar's width, and a bay line's: how this tool knows its own strokes again)
LINE = 0.121

def inside(ring, x, z):
    o = False
    for (ax, az), (bx, bz) in zip(ring, ring[1:] + ring[:1]):
        if (az > z) != (bz > z) and x < (bx - ax) * (z - az) / (bz - az) + ax:
            o = not o
    return o


squares = {}
for sx, sz in T['new']:
    f = f'{CITY}/sv/{sx}_{sz}.json'
    if os.path.exists(f) and f'{sx}_{sz}' not in skip:
        squares[sx, sz] = json.load(open(f))
if len(args) > 1:
    from pyproj import Transformer
    from town import E0, N0  # noqa
    to = Transformer.from_crs(4326, 3301, always_xy=True)
    out = []
    for q in json.load(open(args[1]))['nodes']:
        t = q['t']
        if t.get('highway') != 'crossing' or t.get('crossing') == 'unmarked' or t.get('crossing:markings') == 'no':
            continue
        if t.get('crossing') in ('uncontrolled', 'marked', 'zebra', 'traffic_signals') or t.get('crossing:markings') in ('zebra', 'yes') or t.get('crossing_ref') == 'zebra':
            e, n = to.transform(*q['ll'])
            if (int((e - E0 - G) // S), int((N0 - n - G) // S)) in {tuple(s) for s in T['new']}:
                out.append([round(e - E0, 1), round(N0 - n, 1)])
    json.dump(sorted(out), open(KEPT, 'w'), separators=(',', ':'))

for q in squares.values():
    m = q.get('marks') or []
    q['marks'] = [v for i in range(0, len(m), 6) if m[i + 5] not in (MARK, LINE) for v in m[i:i + 6]]
# (the bake set the road register's own crossings down as things of the street, src/world/props.js kind 7, as wide as the map's road: taken over here,
# or a zebra seen twice was painted twice, half a metre apart)
known = json.load(open(KEPT)) if os.path.exists(KEPT) else []
was = len(known)
for q in squares.values():
    p = q.get('props') or []
    if 7 in p[::5]:
        known += [p[i + 1:i + 3] for i in range(0, len(p), 5) if p[i] == 7 and all(math.hypot(p[i + 1] - x, p[i + 2] - z) > 7 for x, z in known)]
        q['props'] = [v for i in range(0, len(p), 5) if p[i] != 7 for v in p[i:i + 5]]
if len(known) > was:
    json.dump(known, open(KEPT, 'w'), separators=(',', ':'))
wide = {k: list({tuple(map(tuple, r['pts'])): r for r in q['roads'] if r['type'] in WAYS and r['w'] >= 4}.values()) for k, q in squares.items()}


def put(x0, z0, x1, z1, w):
    q = squares.get((int(((x0 + x1) / 2 - G) // S), int(((z0 + z1) / 2 - G) // S)))
    if q is None:
        return 0
    q['marks'] += [round(x0, 2), round(z0, 2), round(x1, 2), round(z1, 2), 0, w]
    return 1


zebras = bars = 0
f = f'{HERE}/../{town}/crossings.txt'
known += [list(map(float, r.split('#')[0].split()[:2])) for r in (open(f) if os.path.exists(f) else []) if r.split('#')[0].strip()]
clear = []
f = f'{HERE}/../{town}/street.json'                            # (street.py's list by hand: what the register has and the road has not, and the other way round)
if os.path.exists(f):
    f = json.load(open(f))
    known = [p for p in known if all(math.hypot(p[0] - x, p[1] - z) > 4 for x, z in f['not'])] + f['zebras']
    clear = f.get('clear', [])
for x, z in known:
    best = None
    for r in wide.get((int((x - G) // S), int((z - G) // S)), []):
        for (ax, az), (bx, bz) in zip(r['pts'], r['pts'][1:]):
            dx, dz = bx - ax, bz - az
            L = math.hypot(dx, dz)
            if L < 0.5:
                continue
            f = max(0, min(1, ((x - ax) * dx + (z - az) * dz) / L / L))
            d = math.hypot(ax + dx * f - x, az + dz * f - z)
            if d < 2.5 and (best is None or d < best[0] - 0.3 or (d < best[0] + 0.3 and r['w'] > best[4])):
                best = (d, dx / L, dz / L, (ax + dx * f, az + dz * f), r['w'], r.get('e', 0))
    if not best or best[5]:
        continue
    _, tx, tz, (px, pz), w, _ = best
    n = max(3, round((w - 1.1 + 0.5) / 1.0))                  # (the map's width has some half a metre of edge on each side)
    zebras += 1
    for i in range(n):
        o = (i - (n - 1) / 2) * 1.0
        cx, cz = px - tz * o, pz + tx * o
        if any(inside(r, cx, cz) for r in clear):
            continue                                          # (an island's own paving)
        bars += put(cx - tx * 1.5, cz - tz * 1.5, cx + tx * 1.5, cz + tz * 1.5, MARK)
bays = 0
f = f'{HERE}/../{town}/bays.txt'
for row in open(f) if os.path.exists(f) else []:
    row = row.split('#')[0].split()
    if not row:
        continue
    ax, az, bx, bz, n, long, turn = map(float, row)
    a = math.atan2(bz - az, bx - ax) + math.radians(turn)
    for i in range(int(n)):
        x, z = ax + (bx - ax) * i / (n - 1), az + (bz - az) * i / (n - 1)
        bays += put(x, z, x + math.cos(a) * long, z + math.sin(a) * long, LINE)
for (sx, sz), q in squares.items():
    if not q['marks']:
        del q['marks']
    with open(f'{CITY}/sv/{sx}_{sz}.json') as fh:
        was = fh.read()
    now = json.dumps(q, separators=(',', ':'), ensure_ascii=False) + ('\n' if was.endswith('\n') else '')
    if json.loads(was) != q:
        open(f'{CITY}/sv/{sx}_{sz}.json', 'w').write(now)
print(town, zebras, 'zebra crossings,', bars, 'bars;', bays, 'lines of bays')
