"""What stands on and round the apron, and where (tools/riga/between/README.md, 4) -> src/world/riga/between-plan.json. Every place is (a, c) of between.py:
metres along the apron and across it towards the oval, read off the slanted photograph. A wrong thing is moved here, never in the game.

    python tools/riga/between/plan.py"""
import json
import math
import random

import numpy as np
import shapely

import between as B
import frame as F

IN = math.atan2(-B.ACROSS[0], -B.ACROSS[1])          # (a thing's yaw whose face looks over the apron towards the oval; OUT: from the oval's side back at it)
OUT = IN + math.pi
things, solids, bays, kerbs, grit, weeds, plants = [], [], [], [], [], [], []
R = lambda *v: [round(float(x), 3) for x in v]


def put(name, a, c, yaw, box=None, up=0, xz=None):
    x, z = xz if xz is not None else B.at(a, c); things.append([name, *R(x, z, yaw, up)])
    for du, dv, hu, hv, tall in box or []:            # (its boxes from its own place: along, away, half as long, half as deep, how high)
        k, s = math.cos(yaw), math.sin(yaw); solids.append([*R(x + du * k + dv * s, z - du * s + dv * k, yaw, hu, hv, tall), len(things) - 1])


r = random.Random(17)
west = shapely.LineString(B.WEST)
def west_c(a):
    x = west.intersection(shapely.LineString([B.at(a, -12), B.at(a, 16)])); return float(B.to_ac(x.x, x.y)[1])

# ---- the green fence in the strip of grass by the circuit's wall, a third of it under creeper, two cloths left hanging on it
line = [B.at(a, min(1.4, west_c(a) - 1.35)) for a in np.arange(21, 146, 1.0)]
line = shapely.LineString(line); n = int(line.length // 2.5)
GROWN = {3: 2, 4: 1, 5: 3, 9: 3, 10: 1, 11: 1, 12: 2, 13: 3, 18: 3, 19: 2, 20: 1, 21: 1, 22: 3, 27: 2, 28: 3, 33: 3, 34: 1, 35: 2, 36: 1, 37: 3, 42: 2, 43: 1, 44: 3}
for i in range(n):
    p, q = line.interpolate(i * 2.5), line.interpolate(i * 2.5 + 2.5); dx, dz = q.x - p.x, q.y - p.y
    yaw = math.atan2(-dz, dx); m = f'gcreep{GROWN[i]}' if i in GROWN else 'gcloth' if i in (15, 31) else 'gfence'
    bays.append([m, *R((p.x + q.x) / 2, (p.y + q.y) / 2, yaw + r.uniform(-.008, .008), r.uniform(-.015, .015))])
end = line.interpolate(n * 2.5); things.append(['gend', *R(end.x, end.y, IN, 0)])

# ---- at the road's mouth onto the circuit, and by the riders' gate
put('mblock1', 0, 0, IN, [(0, .31, 1.2, .31, .86)], xz=(7933.2, -1539.0))        # (at the end of the terrace's wall, out of the way through)
put('mblock2', 16.5, 1.2, IN - .5, [(0, .31, .75, .31, .86)])
put('mblock2', 15.6, -.9, IN + .9, [(0, .31, .75, .31, .86)])
put('ycab', 29.5, 30.4, OUT + .05, [(0, .3, 1.0, .35, 1.5)])
put('bagheap', 33.0, 27.2, OUT + .8, [(0, 0, .75, .6, .5)])
put('lid', 39.5, 24.6, .3); put('lid', 101.0, 27.4, 1.1)
put('whitepost', 61.5, 23.3, OUT); put('whitepost', 64.5, 23.2, OUT); put('whitepost', 31.0, 24.9, OUT)
# ---- the timekeepers' hut on its legs at the oval's fence, white cubes and a lamp beside it
hut = 96.0
put('deckhut', hut, 32.6, IN, [(0, 1.15, 1.75, 1.2, 3.5), (-2.8, 1.0, 1.05, .5, 1.2)])
put('ycube1', 104.0, 31.2, IN + .1, [(0, .4, .55, .5, 1.2)]); put('ycube2', 105.7, 31.0, IN - .12, [(0, .4, .55, .5, 1.1)])
put('ylamp', 102.0, 29.3, OUT, [(0, 0, .12, .12, 6)]); put('ylamp', 27.0, 28.6, OUT, [(0, 0, .12, .12, 6)])
put('leanboard', 88.2, 34.6, OUT); put('pallets', 89.5, 31.6, IN + .2, [(0, 0, .65, .45, .5)])
# ---- the flagpoles at the oval's far end, and the containers under the trees
for i in range(8): put('slimpole', 0, 0, IN, [(0, 0, .07, .07, 7)], xz=(8016.6 + .46 * 1.9 * i + r.uniform(-.1, .1), -1436.6 + .89 * 1.9 * i))
row = math.atan2(-.966, .259) + math.pi
put('ybox1', 0, 0, row, [(0, 1.22, 3.03, 1.22, 2.7)], xz=(8020.2, -1411.2)); put('ybox2', 0, 0, row + .03, [(0, 1.22, 3.03, 1.22, 2.7)], xz=(8022.1, -1404.3))
put('portaloo', 0, 0, row, [(0, .57, .58, .58, 2.3)], xz=(8018.6, -1416.0)); put('drum', 0, 0, .4, [(0, 0, .55, .55, .8)], xz=(8017.6, -1418.0)); put('pallets', 0, 0, row + .1, [(0, 0, .65, .45, .5)], xz=(8017.9, -1419.9))

# ---- kerbs: a low edge of stones along the apron's two sides and round the island, none where one drives over
openings = shapely.unary_union([B.RAMP.buffer(.4), shapely.box(7915, -1561, 7937.5, -1534)] + [b.buffer(.3) for b in B.BEDS] + [p.buffer(.3) for p in B.PADS])
def edge(l, flip=False):
    l = shapely.LineString(l); k = int(l.length)
    for i in range(k):
        p, q = l.interpolate(i), l.interpolate(i + 1); m = ((p.x + q.x) / 2, (p.y + q.y) / 2)
        if openings.contains(shapely.Point(m)) or r.random() < .035: continue
        dx, dz = (q.x - p.x, q.y - p.y) if not flip else (p.x - q.x, p.y - q.y)
        kerbs.append([1 + (i * 7 + i // 5) % 4, *R(*m, math.atan2(-dz, dx) + r.uniform(-.012, .012))])
edge(B.WEST); edge(B.EAST, True); edge(B.ISLAND.exterior.coords)

# ---- loose stones and weeds
pads = [(B.RAMP, 5.0), (B.SAND, 9.0), (B.BEDS[0], 1.5), (B.BEDS[1], 1.5), (B.PADS[0], 7.0), (B.PADS[1], 7.0)]
for area, each in pads:
    x0, z0, x1, z1 = area.bounds; n, tries = int(area.area / each), 0
    while n and tries < 9000:
        tries += 1; x, z = r.uniform(x0, x1), r.uniform(z0, z1)
        if area.contains(shapely.Point(x, z)): grit.append([r.randint(1, 3), *R(x, z, r.uniform(0, 6.28), r.uniform(.8, 1.35))]); n -= 1
for x, z in json.load(open(f'{B.HERE}/tufts.json')): weeds.append([r.choice((1, 1, 2, 2, 3, 4)), *R(x, z, r.uniform(0, 6.28), r.uniform(.7, 1.3))])
for area, each in ((B.WESTSIDE, 5.0), (B.EASTSIDE, 8.0)):
    x0, z0, x1, z1 = area.bounds; n = int(area.area / each)
    while n:
        x, z = r.uniform(x0, x1), r.uniform(z0, z1)
        if area.contains(shapely.Point(x, z)) and not openings.contains(shapely.Point(x, z)) and not B.SAND.contains(shapely.Point(x, z)): weeds.append([r.choice((1, 2, 3, 4)), *R(x, z, r.uniform(0, 6.28), r.uniform(1.0, 1.9))]); n -= 1

# ---- bushes: a row of thujas north of the riders' gate, what grows by the hut, the fence and the containers
def bush(t, a, c, w, h, d=None): x, z = B.at(a, c); plants.append([t, *R(x, z, w, h, d or w, r.uniform(0, 3), 0)])
for i in range(6): bush('thuja', -25 + i * 2.1, 30.4 + .3 * math.sin(i * 2), 1.2, 3.6 + .5 * math.sin(i * 1.7))
for a, c, t, w, h in ((92.0, 34.4, 'green', 1.9, 1.5), (100.5, 34.6, 'yellow', 1.6, 1.3), (80.5, 34.9, 'yellow', 1.5, 1.2), (26.5, 33.4, 'yellow', 1.8, 1.6), (24.6, 32.2, 'green', 1.3, 1.1),
                      (34.5, .2, 'green', 1.3, 1.1), (66.0, .1, 'yellow', 1.5, 1.2), (77.5, .4, 'dry', 1.2, .9), (105.0, .2, 'green', 1.4, 1.3), (124.0, .3, 'green', 1.5, 1.2), (139.0, .2, 'yellow', 1.7, 1.4)): bush(t, a, c, w, h)

json.dump(dict(things=things, solids=solids, bays=bays, kerbs=kerbs, grit=grit, weeds=weeds, plants=plants, tar=[[R(*p) for p in g.exterior.coords[:-1]] for g in getattr(B.TAR, 'geoms', [B.TAR])],
               island=[R(*p) for p in B.ISLAND.exterior.coords[:-1]], gravel=[[R(*p) for p in g.exterior.coords[:-1]] for g in [B.RAMP, B.SAND] + B.BEDS], concrete=[[R(*p) for p in g.exterior.coords[:-1]] for g in B.PADS],
               frame=[*B.O0.tolist(), *B.ALONG.tolist(), -10, 174, -3, 29]), open(f'{B.ROOT}/src/world/riga/between-plan.json', 'w'), separators=(',', ':'))
print({k: len(v) for k, v in dict(things=things, solids=solids, bays=bays, kerbs=kerbs, grit=grit, weeds=weeds, plants=plants).items()}, [len(list(g.interiors)) for g in getattr(B.TAR, 'geoms', [B.TAR])])
