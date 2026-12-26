#!/usr/bin/env python3
"""Ahvenisto's drift layout, beside the circuit in its stadium: src/world/hml/ahvenisto-drift.json, and the ground it needs.

Martin, 23 Dec 2026: "In ahvenisto there is also a drift layout in the stadium area ... perhaps open the barrier to allow for
the drift layout too be driven in parallel as well. There was at least one drift event there this year, can you teach the
track layout and details for it". The event was round 4 of the Drift Masters (11 and 12 July 2026, layout by Juha Rintanen);
the National Land Survey's orthophoto of 2026 (sheet M4131A, half a metre a pixel, the pack's rgb26.tif) shows its paint, walls
and barriers still there, and its judges' briefing names them in the order they are driven
(dm.gp, "dm26-rd4-finland-qualifying-battle-briefing"):
  the start boxes on the main straight, the initiation past a cone on the left, outside zone 1, inside zone 2 and outside
  zone 3 in the climb of the paddock's hairpin, inside zone 4 at its top, outside zone 5 down the hill, outside zone 6 on the
  right, inside zone 7 at the left bend, outside zone 8 along the wall of the west loop, the finish line, and the link back to
  the main straight.
Up to the end of the hill it is the lap's own road; the loop and the link are the paddock's apron. The points below were read
by eye off that photo in the game's frame (common.py E0, N0), a point every 3 to 6 m, and are drawn round here.

Where the event stood in the circuit's way it gives way to the lap, which is driven at the same time: the west wall ends
WALL_CLEAR m short of the lap's left edge (the event's went across the lap's road and shut it), the red and white barrier
outside the left bend begins where the loop has left the lap, and no wall stands within 3 m of it: the link's outside blocks,
which did, are left out.

What it writes:
- the json: `lines` [[width, points]], `boxes` (outlines, w the paint's width), `squares` [x, z, yaw, number], `dashes`, `cone`,
  `runs` (walls as ahvenisto-rails.json has them; `tone` pale: bare concrete now and then between white; `paint` bare: unpainted), `fence`, `mid` (the course's own line from the
  start boxes round to them again, every 4 m: the test's robot), `lane` (the loop's outline: src/race/ahvdrift.js), `fresh` (the
  course's own newer, darker tarmac over the loop and the link, laid in the ground's tone by src/world/hml/drift.js);
- public/data/hml/vectors.json: the loop's tarmac out to the wall's foot (`c` WALLSIDE, by which a second run knows and
  replaces it);
- public/data/hml/sec/*.kvs: tarmac under the wheels in all of the loop (the photo had read lone cells of it as grass).
The heights are ahvenisto-drift-ground.py's, run after this (the 2026 scan's own ground); nothing is levelled here.

  python3 tools/fin/ahvenisto-drift.py [--look out.jpg] [--judge]     (--judge: the json alone; after bake.py and ahvenisto-aprons.py; --look, with FIN_SRC: drawn
                                                              over the photo, nothing written)
"""
import gzip, json, os, struct, sys
import numpy as np
from scipy.interpolate import splprep, splev
from shapely.geometry import MultiLineString, LineString, Point, Polygon
from shapely.ops import unary_union
from shapely import prepared

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
HML = os.path.join(ROOT, 'public/data/hml')
WALL_CLEAR = 3.2
WALLSIDE = [173, 168, 170]
GRASS, PAVED, WATER = 0, 1, 4

# ---- read off the photo
INNER = [(14, 95.5), (13, 92.7), (11.3, 88), (9.3, 82.7), (6.7, 77.3), (3.7, 72.8), (0, 68.3), (-4, 64.2), (-8, 60.7), (-12, 57.3), (-16, 54.8), (-20, 52.3),
         (-24, 50.2), (-28, 48.3), (-32, 46.5), (-36, 44.8), (-40, 43), (-43.3, 41.2), (-46.7, 39.2), (-50, 37), (-53.3, 35), (-56.7, 32.3), (-59.3, 29),
         (-61, 25.9), (-62.1, 22.4), (-62.6, 19.3), (-62.7, 15.7), (-62.3, 11.7), (-61.5, 7.3), (-60, 3.3), (-57.3, -1), (-54.7, -4.3), (-51.8, -8.2)]
OUTER = [(5.3, 100), (4.3, 95.7), (2.8, 90.3), (1.3, 86.8), (-0.3, 83.7), (-3.3, 79.7), (-6, 76.7), (-8.7, 73.8), (-11.8, 70.8), (-15.3, 68.2), (-19, 65.4),
         (-22.9, 63), (-26.7, 60.8), (-31.7, 58.3), (-36.7, 55.7), (-40, 54.3), (-44, 52.5)]
WALL = [(-35.7, 57.8), (-40, 55.5), (-44, 53.3), (-48, 51.2), (-52, 48.8), (-56, 46.3), (-60, 44), (-63, 41.7), (-65.7, 39), (-68.7, 35.3), (-71, 31.3),
        (-72.6, 27), (-73.4, 23), (-73.8, 20), (-74, 16), (-73.9, 13.3), (-73.5, 8.3), (-72.6, 4.3), (-71.6, 0.7), (-69.9, -4), (-67.9, -8.3), (-65.6, -12), (-62.8, -16)]
FENCE = [(2.2, 99.3), (-0.6, 95), (-4, 90), (-8, 84.8), (-12, 80), (-16, 75.4), (-20.7, 70.7), (-24, 67.3), (-27.3, 64.5), (-31.7, 60.7), (-35.7, 57.8)]
LAST = [(-71.7, 4.5), (-70, 0), (-67, -5.6), (-64, -10), (-59.3, -16)]           # the left line from zone 8's end to the west wall's
ZONE8 = [(-62, 39.6), (-64, 37), (-66.3, 34), (-68.5, 30.3), (-70, 26.5), (-70.9, 22.5), (-71.2, 19), (-71.3, 14), (-71.2, 10), (-70.7, 7), (-70.3, 5.2)]
WALL_END = [(-59.3, -16), (-51.8, -8.2)]                                         # across the loop where the west wall ends
PADDOCK = [(8.5, 42), (0, 33.5), (-5, 27), (-12, 18), (-18, 11), (-24, 4), (-30, -2), (-36, -9), (-41, -14), (-45, -18)]     # the paddock's wall, where it stands
LINK_IN = [(-44.4, -18.2), (-34.4, -21.9), (-25.6, -24.9), (-18.3, -28)]                          # the blocks on the link's inside
LINK = [(-57.2, -14.5), (-51.7, -22), (-45, -27.3), (-36.7, -32.2), (-27.8, -34.7), (-20, -36.1), (-11.7, -35.8), (-4.4, -33.9), (3.9, -30.2), (10, -25.4), (16.4, -19.3), (22.2, -12.7)]
FINISH = [(21.4, -18.1), (12.3, -10.6)]                                          # the finish: a white line right across the straight where its outer kerb begins
BOXES = [[(160.9, 188.9), (163.0, 191.8), (161.5, 192.6), (159.7, 190.1)],                       # outside zone 1
         [(106.3, 286.2), (111.6, 285.2), (112.3, 287.3), (106.8, 288.3)],                       # 3
         [(6.3, 192.4), (8.4, 192.4), (8.4, 200.1), (6.3, 200.1)],                               # 5
         [(14.2, 114.3), (16.2, 114.2), (16.4, 120.7), (14.3, 120.7)]]                           # 6
SQUARES = [(166.1, 237.6, 2), (36.2, 265.3, 4), (2.1, 80.7, 7),                                  # the inside zones, 2 m white squares with their number
           (-19.4, -30.6, 9)]                                                                    # (9 is on the event's own map alone: over the loop's top, by the end of the blocks on its inside)
ACROSS = [[(60.2, 55.7), (67.6, 51.0)], [(56.4, 50.0), (59.8, 47.6)],                            # the start boxes: the leading car's line, the chasing one's
          [(141.5, 184.8), (153.3, 176.8)], [(149.2, 195.9), (160.8, 188.6)]]                    # where the slide is to begin, and where it must have
DASHES = [(123, 150), (151.5, 191.5)]                                                            # the lead-in's middle line, 2 m on and 1.4 off
CONE = (153.9, 176.0)                                                                            # the initiation's cone, 1.2 m outside the lap's left edge

LAP = json.load(open(f'{ROOT}/src/race/ahvenisto.json'))
S = json.load(open(f'{ROOT}/src/world/hml/ahvenisto-shape.json'))
P, L_, R_ = np.array([p[:2] for p in LAP['pts']], float), S['L'], S['R']
N = len(P)


def curve(p, step, soft=0.15):
    """the points as one even line, a point every `step` m (it may leave a read point by some `soft` m)"""
    p = np.array(p, float)
    if len(p) < 4:
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, d[-1], max(2, int(round(d[-1] / step)) + 1))
        return np.c_[np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])]
    t, _ = splprep(p.T, s=soft * soft * len(p), k=3)
    q = np.array(splev(np.linspace(0, 1, 2000), t)).T; d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    u = np.linspace(0, d[-1], max(2, int(round(d[-1] / step)) + 1))
    return np.c_[np.interp(u, d, q[:, 0]), np.interp(u, d, q[:, 1])]


def r2(p): return [[round(float(x), 2), round(float(z), 2)] for x, z in p]


strip = [Polygon([L_[i], L_[(i + 1) % N], R_[(i + 1) % N], R_[i]]).buffer(0.02) for i in range(N)]
near = [g for g in strip if g.distance(Point(-30, 20)) < 130]
lap = unary_union(near)
# the west wall as far as the lap leaves it room
wall = curve(WALL, 0.5)
k = next(i for i, q in enumerate(wall) if i > len(wall) // 2 and lap.distance(Point(q)) < WALL_CLEAR)
wall = curve(wall[:k:4], 3.0, 0.02)
fence, inner, outer = curve(FENCE, 1.4), curve(INNER, 1.0), curve(OUTER, 1.0)
last, zone = curve(LAST, 1.0), curve(ZONE8, 1.0)
# zone 8: from its inside line out to WIDE m nearer the wall
WIDE = 1.8
t_ = np.gradient(zone, axis=0); t_ /= np.hypot(*t_.T)[:, None]
back = zone + np.c_[-t_[:, 1], t_[:, 0]] * WIDE
if np.hypot(*(back[len(back) // 2] - [-30, 20])) < np.hypot(*(zone[len(zone) // 2] - [-30, 20])): back = zone - np.c_[-t_[:, 1], t_[:, 0]] * WIDE

near_i = lambda q: int(np.argmin(np.hypot(P[:, 0] - q[0], P[:, 1] - q[1])))
walls = [('wall', -1, wall, 'pale'), ('wall', 1, curve(PADDOCK, 3.0), None), ('wall', 1, curve(LINK_IN, 3.0), 'bare')]
runs = []
for kind, side, pts, tone in walls:
    r = {'by': 'drift', 'kind': kind, 'side': side, 'from': near_i(pts[0]), 'pts': r2(pts)}
    if tone: r['paint' if tone == 'bare' else 'tone'] = tone
    runs.append(r)
    print(f'  {kind} {np.hypot(*np.diff(pts, axis=0).T).sum():.0f} m, {min(lap.distance(Point(q)) for q in pts):.1f} m from the lap at the nearest')

# the course's own line: the lap's from the start boxes to the hill's foot, the loop's middle, the link, and the straight again
i0, i1 = near_i((62, 50)), near_i((10.5, 104))
loop = []
for q in curve(INNER, 4.0)[1:]:
    o = np.r_[outer, wall]; b = o[np.argmin(np.hypot(*(o - q).T))]
    d = np.hypot(*(b - q)); loop.append(q + (b - q) / d * min(d / 2, 5.0))
link = curve(LINK, 4.0)
way = lambda a, b, n=2: [P[(a + j) % N] for j in range(0, (b - a) % N, n)]
i2 = near_i(link[-1])
mid = curve(np.r_[way(i0, i1), loop[:-1], link[1:], way(i2 + 6, i0)], 4.0, 0.35)
print(f'  the course {np.hypot(*np.diff(np.r_[mid, mid[:1]], axis=0).T).sum():.0f} m round')

yaw = lambda x, z: (lambda q: float(np.arctan2(q[0], -q[1])))(mid[min(len(mid) - 1, int(np.argmin(np.hypot(*(mid - [x, z]).T))) + 1)] - mid[int(np.argmin(np.hypot(*(mid - [x, z]).T)))])
lane = Polygon(np.r_[fence, wall[1:], [WALL_END[1]], inner[::-1]]).buffer(0).difference(lap.buffer(0.5))
lane = max(getattr(lane, 'geoms', [lane]), key=lambda g: g.area).simplify(0.25)
# the course's own band of newer tarmac (Martin of the air photo, 21 Dec 2026: "the darker other loop is for drift")
band = Polygon(np.r_[outer, zone, last[2:], [WALL_END[1]], inner[::-1]]).buffer(0)
road = LineString(np.r_[[(-55.5, -12.1)], link[1:]]).buffer(4.6, cap_style=2).buffer(0)
band = unary_union([band.buffer(0.3), road]).buffer(1.5).buffer(-3.0).buffer(1.5).simplify(0.12)
band = max(getattr(band, 'geoms', [band]), key=lambda g: g.area)
out = {
    'fresh': r2(band.exterior.coords[:-1]),
    'lines': [[0.15, r2(inner)], [0.15, r2(outer)], [0.15, r2(last)], [0.3, r2(curve(FINISH, 1.0))]] + [[0.2, r2(curve(a, 1.0))] for a in ACROSS],
    'boxes': [r2(b) for b in BOXES] + [r2(np.r_[zone, back[::-1]])],
    'squares': [[x, z, round(yaw(x, z), 2), n] for x, z, n in SQUARES],
    'dashes': r2(DASHES), 'cone': list(CONE), 'runs': runs, 'fence': r2(fence), 'mid': r2(mid), 'lane': r2(lane.exterior.coords[:-1]),
}
# ---- what a run is judged by (src/race/ahvdriftrun.js): how far the course's road reaches to the left and to the right of `mid` at each
# of its points up to the finish (the lap's own edges, the loop's side lines and zone 8's outline, and over the loop's top the blocks on the
# inside and then the lap's own edges again; 9: none near), and where along it the slide is to begin, where it must have, the event's own finish
# and the circuit's start and finish line, where the run ends (`home`: the road's reach from the one to the other)
turn = np.gradient(mid, axis=0); turn /= np.hypot(*turn.T)[:, None]
left_ = np.r_[outer, back[::-1] if np.hypot(*(back[0] - outer[-1])) > np.hypot(*(back[-1] - outer[-1])) else back, last]
at_ = np.r_[0, np.cumsum(np.hypot(*np.diff(mid, axis=0).T))]
station = lambda q: float(at_[int(np.argmin(np.hypot(*(mid - q).T)))] + (np.array(q) - mid[int(np.argmin(np.hypot(*(mid - q).T)))]) @ turn[int(np.argmin(np.hypot(*(mid - q).T)))])
lap_edge = lambda side, a, b: LineString(np.array(R_ if side > 0 else L_, float)[[k % N for k in range(a, b)]])
foot, top = station((10.5, 104)), station(np.mean(WALL_END, axis=0))
def reach(j, side):
    m, t = mid[j], turn[j]; o = np.array([-t[1], t[0]]) * side; ray = LineString([m, m + o * 14])
    if at_[j] < foot: g = lap_edge(side, i0 - 3, i0 + (i1 - i0) % N + 9)
    elif at_[j] < top: g = LineString(inner if side > 0 else left_)
    elif at_[j] < end + 8: g = lap_edge(side, 1318, 1378) if side < 0 else MultiLineString([curve(LINK_IN, 1.0), lap_edge(side, 1352, 1378)])
    else: g = lap_edge(side, 1360, N + 12)
    q = ray.intersection(g)
    return 9.0 if q.is_empty else min(Point(m).distance(p) for p in getattr(q, 'geoms', [q]))
end = station(np.mean(FINISH, axis=0))
line = float(at_[-1] + np.hypot(*(mid[0] - mid[-1])) + (np.array(LAP['pts'][0]) - mid[0]) @ turn[0])         # the start and finish line, the course once round
out['edge'] = [[round(reach(j, -1), 2), round(reach(j, 1), 2)] for j in range(len(mid)) if at_[j] < end + 8]
out['home'] = [[round(reach(j, -1), 2), round(reach(j, 1), 2)] for j in range(len(out['edge']), len(mid))]      # and on from there down the straight
out['marks'] = [round(station(np.mean(a, axis=0)), 1) for a in ACROSS[2:]] + [round(end, 1), round(line, 1)]
print('  judged:', out['marks'], 'edges', min(out['edge']), max(out['edge']), 'home', min(out['home']), max(out['home']))
if '--judge' in sys.argv:                            # (the json alone: the ground and the map stay)
    json.dump(out, open(f'{ROOT}/src/world/hml/ahvenisto-drift.json', 'w'), separators=(',', ':'))
    sys.exit()

# ---- the tarmac out to the wall's foot
paved = Polygon(np.r_[curve(FENCE, 1.0), curve(WALL, 1.0)[1:-3], [(-61, -15), WALL_END[1]], inner[::-1]]).buffer(0)
if '--look' in sys.argv:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import rasterio
    from PIL import Image, ImageDraw
    from common import E0, N0, src_dir
    X0, Z0, X1, Z1, K = -90, -55, 180, 300, 6
    with rasterio.open(f'{src_dir()}/Ahvenisto/geo/rgb26.tif') as d:
        w = rasterio.windows.from_bounds(X0 + E0, N0 - Z1, X1 + E0, N0 - Z0, d.transform)
        im = Image.fromarray(d.read([1, 2, 3], window=w, boundless=True).transpose(1, 2, 0)).resize(((X1 - X0) * K, (Z1 - Z0) * K), Image.BICUBIC)
    D = ImageDraw.Draw(im); T = lambda p: [((x - X0) * K, (z - Z0) * K) for x, z in p]
    for g in getattr(band, 'geoms', [band]): D.line(T(g.exterior.coords), fill=(120, 80, 255), width=2)
    D.line(T(out['mid'] + out['mid'][:1]), fill=(255, 0, 255), width=1)
    for _, q in out['lines']: D.line(T(q), fill=(0, 255, 0), width=2)
    for q in out['boxes']: D.line(T(q + q[:1]), fill=(0, 220, 255), width=2)
    for r in runs: D.line(T(r['pts']), fill=(255, 50, 40), width=3)
    D.line(T(out['fence']), fill=(255, 150, 0), width=3); D.line(T(out['lane'] + out['lane'][:1]), fill=(255, 255, 0), width=1)
    im.save(sys.argv[sys.argv.index('--look') + 1], quality=88)
    sys.exit()
json.dump(out, open(f'{ROOT}/src/world/hml/ahvenisto-drift.json', 'w'), separators=(',', ':'))

V = json.load(open(f'{HML}/vectors.json'))
V['areas'] = [a for a in V['areas'] if a.get('c') != WALLSIDE]
had = unary_union([Polygon(a['outer'], a.get('holes', [])).buffer(0) for a in V['areas'] if a['t'] == 1 and len(a['outer']) > 3 and Polygon(a['outer']).distance(Point(-30, 20)) < 80])
side = paved.difference(had.buffer(-0.3)).buffer(0.4).intersection(paved.buffer(0.2))
for q in getattr(side, 'geoms', [side]):
    if q.geom_type == 'Polygon' and q.area > 1.5: V['areas'].append({'t': 1, 'c': WALLSIDE, 'outer': [[round(x, 1), round(z, 1)] for x, z in q.simplify(0.05).exterior.coords[:-1]]})
json.dump(V, open(f'{HML}/vectors.json', 'w'), separators=(',', ':'))
print(f'  tarmac by the wall {side.area:.0f} m2, the course\'s own {band.area:.0f} m2')

meta = json.load(open(f'{HML}/meta.json')); G0, SIZE = meta['sector']['grid0'], meta['sector']['size']
under = prepared.prep(unary_union([paved, band]).buffer(-0.1)); x0, z0, x1, z1 = unary_union([paved, band]).bounds
for sx in range(int((x0 - G0) // SIZE), int((x1 - G0) // SIZE) + 1):
    for sz in range(int((z0 - G0) // SIZE), int((z1 - G0) // SIZE) + 1):
        f = f'{HML}/sec/{sx}_{sz}.kvs'
        raw = bytearray(gzip.decompress(open(f, 'rb').read())); hn, sn = struct.unpack('<2I', raw[4:12]); o = 32 + hn * hn * 2; m = SIZE / sn; n = 0
        ox, oz = G0 + sx * SIZE, G0 + sz * SIZE
        for r in range(max(0, int((z0 - oz) / m)), min(sn, int((z1 - oz) / m) + 1)):
            for c in range(max(0, int((x0 - ox) / m)), min(sn, int((x1 - ox) / m) + 1)):
                q = o + r * sn + c
                if raw[q] not in (PAVED, WATER) and under.contains(Point(ox + (c + 0.5) * m, oz + (r + 0.5) * m)): raw[q] = PAVED; n += 1
        if n:
            open(f, 'wb').write(gzip.compress(bytes(raw), 6)); print(f'  square {sx}_{sz}: {n} cells made tarmac')
