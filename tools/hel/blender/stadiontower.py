"""The deck round the head of the Olympic Stadium's tower, for the cars that come up by the lift (src/world/hel/stadiontower.js): not the real tower's, whose
open platform is 7.5 by 4.6 m. A white saucer after the stadium's own white plaster and wooden bands: its underside ribbed, its floor of boards, a white rail one looks
through. The rail runs where src/world/hel/stadiontowersite.js has it, which node is asked for.
    <Blender python> tools/hel/blender/stadiontower.py"""
import json
import math
import os
import subprocess
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hel import Kit, Site, dim  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
Q = json.loads(subprocess.run(['node', '--input-type=module', '-e', "import { SITE as S } from './src/world/hel/stadiontowersite.js'; console.log(JSON.stringify({ at: S.at, top: S.topY, out: S.out, "
                               "ang: S.ang, jump: S.jumpAng, lift: S.lift, rail: S.railPieces(S.out + 0.12) }))"], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
AT, TOP, OUT = Q['at'], Q['top'], Q['out']
S = Site('stadiontower', tuple(AT), 10.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, S.o, 0.0, f); F = T.small()
WHITE, WOOD, NEON, NEON2 = 0xf0ede6, 0x9a7f60, 0x2ff3ff, 0xff2bd6
pol = lambda r, a: (r * math.cos(a), r * math.sin(a))

# ---- its floor: inside the rail and out to the lift's bridge and the board (which lie a finger over it), in boards round the tower
ring = [p for P in Q['rail'] for p in P]; floor = Polygon(ring).buffer(0.32, 4); Y = TOP - 0.025; n = 48
for i in range(n):
    a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
    for j, (r0, r1) in enumerate(((2.2, 5.0), (5.0, 7.5), (7.5, 10.0), (10.0, 12.5), (12.5, 15.0), (15.0, 18.5))):
        g = Polygon([pol(r0, a0), pol(r1, a0), pol(r1, a1), pol(r0, a1)]).intersection(floor)
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type != 'Polygon' or q.area < 0.01: continue
            P = list(q.exterior.coords)[:-1]; T.face('wood', [(*p, Y) for p in P], dim(WOOD, 0.94 + 0.1 * (((i * 7 + j * 5) % 9) / 8)), (0, 0, 1))
            if r1 > 15.0: T.face('plaster', [(*p, TOP - 0.55) for p in P], dim(WHITE, 0.92), (0, 0, -1))
# its rim, and a line of light along it
E = list(floor.exterior.simplify(0.02).coords); s = 1 if floor.exterior.is_ccw else -1
for a, b in zip(E, E[1:]):
    l = math.hypot(b[0] - a[0], b[1] - a[1])
    if l < 1e-4: continue
    o = ((b[1] - a[1]) / l * s, -(b[0] - a[0]) / l * s, 0)
    T.face('plaster', [(*a, TOP - 0.55), (*b, TOP - 0.55), (*b, Y), (*a, Y)], WHITE, o)
    w = lambda p, y: (p[0] + o[0] * 0.03, p[1] + o[1] * 0.03, y); T.face('lamp', [w(a, TOP - 0.2), w(b, TOP - 0.2), w(b, TOP - 0.12), w(a, TOP - 0.12)], NEON, o, lit=True)

# ---- its underside: a shallow bowl that comes out of the shaft, ribs under it, a ring of light where they meet the shaft
BOWL = [(4.75, 74.8), (4.9, 76.6), (5.5, 77.9), (7.2, 78.9), (10.0, 79.55), (13.0, 79.9), (15.0, TOP - 0.55)]
T.lathe('plaster', 0, 0, BOWL, dim(WHITE, 0.97), 48, False)
for i in range(24):
    a0, a1 = 2 * math.pi * i / 24, 2 * math.pi * (i + 1) / 24; T.face('plaster', [(*pol(2.0, a0), 74.8), (*pol(4.75, a0), 74.8), (*pol(4.75, a1), 74.8), (*pol(2.0, a1), 74.8)], dim(WHITE, 0.8), (0, 0, -1))
for i in range(24):
    a = 2 * math.pi * (i + 0.5) / 24
    for (r0, y0), (r1, y1) in zip(BOWL[2:], BOWL[3:]): T.bar('plaster', (*pol(r0, a), y0 - 0.1), (*pol(r1, a), y1 - 0.1), 0.24, 0.34, WHITE)
T.lathe('lamp', 0, 0, [(4.86, 75.5), (4.9, 75.55), (4.9, 75.75), (4.86, 75.8)], NEON2, 48, False)

# ---- the rail: posts, a broad white top bar, thin ones under it, a foot's board
for P in Q['rail']:
    d = [0.0]
    for a, b in zip(P, P[1:]): d.append(d[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    for a, b in zip(P, P[1:]):
        T.bar('paint', (*a, TOP + 1.1), (*b, TOP + 1.1), 0.16, 0.09, WHITE); T.bar('paint', (*a, TOP + 0.1), (*b, TOP + 0.1), 0.05, 0.2, WHITE)
        for y in (0.34, 0.53, 0.72, 0.91): F.bar('paint', (*a, TOP + y), (*b, TOP + y), 0.035, 0.035, WHITE)
    m = max(2, round(d[-1] / 1.9))
    for i in range(m + 1):
        x = d[-1] * i / m; j = max(0, min(len(P) - 2, sum(1 for q in d if q <= x) - 1)); t = (x - d[j]) / (d[j + 1] - d[j])
        q = (P[j][0] + (P[j + 1][0] - P[j][0]) * t, P[j][1] + (P[j + 1][1] - P[j][1]) * t); T.box('paint', q[0] - 0.045, q[0] + 0.045, q[1] - 0.045, q[1] + 0.045, TOP - 0.03, TOP + 1.08, WHITE, 'bt')

# (no tree or lamp of the map's where the lift stands and one drives onto it)
c, sn = math.cos(Q['ang']), math.sin(Q['ang']); L = Q['lift']
S.clear(*[(L[0] + c * a - sn * b, L[1] + sn * a + c * b) for a, b in ((-13, -6.5), (16, -6.5), (16, 6.5), (-13, 6.5))])
k.shade(2.0, 26, 0.6, others=[f]); f.shade(0.6, 14, 0.5, others=[k])
S.save({'main': k, 'fine': f})
