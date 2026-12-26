"""What hangs along the lanes of Tartu's, Tallinn's and Pärnu's old towns (26 Dec 2026, Martin, picking from the table of what the other cities have: "27(rt, tln pärnu)"):
iron signs, a small neon here and there, lines of lights from house to house over the lanes people sit in, gateways that stand open on a lit courtyard.

    CITY=tartu|tallinn|parnu LANES_SRC=... python3 tools/tartu/lanes.py        (some seconds each; after houses.py or a landmark's recipe there)

The rules are Riga's (tools/riga/oldtown.py); here are only each town's outline, its lanes, and what is not to be touched: no line of lights within 16 m of a timed lap, nothing on a wall that
a landmark's recipe has taken away, no word in Latvian. Ivy is not among them (creeper grows on the old walls of these towns already: src/world/fin/creeper.js), nor
anything on the pavement. It writes public/data/ee/lanes-<city>.json, which src/world/ee/lanes.js asks for when a car comes near. No name of a firm is on any of it. What is
where is OpenStreetMap's (c OpenStreetMap contributors, ODbL), its raw answer in LANES_SRC, never in the repository.
"""
import json
import math
import os
import sys
import types

import numpy as np
import shapely

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import frame as F  # noqa: E402

SRC = os.environ.get('LANES_SRC', '/tmp/lanes')
sys.modules['common'] = types.SimpleNamespace(ROOT=os.path.normpath(F.ROOT), SRC=os.path.join(SRC, F.CITY), OUT=F.DATA, EPSG=3301, E0=F.E0, N0=F.N0, S=int(F.S), G0=int(F.GRID0))
sys.path.insert(0, os.path.join(HERE, '..', 'riga'))
import oldtown as R  # noqa: E402

# a town's outline, its lanes (3: a line of lights every 5 m, 2: every 7.5, 1: every 11), houses made by hand (x, z, reach)
TOWN = dict(
    tartu=(1590, 2790, 430, {'Rüütli': 2, 'Küüni': 1, 'Gildi': 2, 'Küütri': 2, 'Poe': 2, 'Kompanii': 1, 'Lutsu': 2, 'Magasini': 1, 'Ülikooli': 1, 'Munga': 1, 'Raekoja plats': 0, 'Uueturu': 1, 'Pikk': 0}, []),
    tallinn=(-5700, 2900, 520, {'Viru': 2, 'Müürivahe': 2, 'Katariina käik': 3, 'Pikk': 1, 'Vene': 1, 'Pühavaimu': 2, 'Saiakang': 3, 'Mündi': 3, 'Kinga': 3, 'Vanaturu kael': 3, 'Dunkri': 2, 'Rataskaevu': 2, 'Kuninga': 2,
                                'Voorimehe': 3, 'Raekoja': 3, 'Suur-Karja': 2, 'Väike-Karja': 2, 'Sauna': 3, 'Apteegi': 2, 'Lühike jalg': 3, 'Trepi': 3, 'Munga': 2, 'Vana turg': 0, 'Harju': 1, 'Olevimägi': 1, 'Kullassepa': 2, 'Nunne': 1}, []),
    parnu=(2990, 2080, 330, {'Rüütli': 2, 'Hommiku': 2, 'Nikolai': 1, 'Kuninga': 1, 'Pühavaimu': 1, 'Vee': 1, 'Malmö': 1, 'Munga': 1, 'Hospidali': 1, 'Uus': 1}, []),
)[F.CITY]
x, z, r, lanes, hand = TOWN
R.TOWN = shapely.Point(x, z).buffer(r, quad_segs=6)
R.BOX = R.TOWN.bounds
R.RAW = os.path.join(SRC, F.CITY, 'osm.json')
R.OUT = os.path.join(F.PUBLIC, 'ee', f'lanes-{F.CITY}.json')
R.HOUSES, R.SHOPSIGNS = os.path.join(F.OUT, 'houses'), os.path.join(F.DATA, 'signs.json')
R.LANES, R.LANES_ONLY = lanes, True
bar, cafe = ('nGlass', 'nMoon', 'nNote'), ('nCup',)
R.NEON = {'bar': bar, 'pub': ('nGlass', 'nNote'), 'nightclub': ('nMoon', 'nNote'), 'cafe': cafe, 'restaurant': ('nGlass', 'nHeart'), 'ice_cream': ('nHeart',), 'alcohol': ('nGlass',)}

R.SHOPS['gift'] = ('cat', 'sun', 'ship', 'rooster', 'boot')        # (Tallinn's old town has a hundred of them)


def taken():
    if F.CITY != 'tallinn': return hand
    with open(os.path.join(F.ROOT, 'src', 'world', 'tln', 'remaster.json')) as f:
        return [(h['base'], h['x'], h['z'], h.get('reach', 45)) for A in json.load(f).values() for h in A.get('houses', [])]


R.taken = taken
R.main()

# what stays clear of the laps, and of the shops' own signs, whose neon src/world/alive.js hangs beside them
with open(R.OUT) as f: P = json.load(f)
L = shapely.LineString(F.lap()[:, :2])
near = lambda x, z, d: shapely.dwithin(L, shapely.Point(x, z), d)
P['strings'] = [q for q in P['strings'] if not near((q[0] + q[3]) / 2, (q[1] + q[4]) / 2, 16)]
with open(R.SHOPSIGNS) as f: d = json.load(f)
own = np.array([v[k + 1:k + 4:2] for v in d['sectors'].values() for k in range(0, len(v), d['stride'])], float)
P['neon'] = [q for q in P['neon'] if np.hypot(own[:, 0] - q[1], own[:, 1] - q[2]).min() > 9]
# (no sign twice within sight of itself: two jewellers across a street are a clock and a sun; a street with all of them already goes without)
POOL, hung = ('sun', 'rooster', 'ship', 'key', 'cat', 'grapes', 'fish', 'boot'), []
for q in P['signs']:
    close = {h[0] for h in hung if (h[1] - q[1]) ** 2 + (h[2] - q[2]) ** 2 < 55 ** 2}
    if q[0] in close:
        k = int(abs(q[1] * 7 + q[2] * 13)) % len(POOL)
        q[0] = next((c for c in POOL[k:] + POOL[:k] if c not in close), None)
    if q[0]: hung.append(q)
P['signs'] = hung
with open(R.OUT, 'w') as f:
    json.dump(P, f, separators=(',', ':'))
print(F.CITY, {k: len(v) for k, v in P.items()}, os.path.getsize(R.OUT), 'bytes')
