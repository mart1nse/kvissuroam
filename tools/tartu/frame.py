"""Which city the tools of this folder work on: `CITY=parnu python tools/tartu/houses.py`, Tartu without it. Its frame in the
national grid (E, N in EPSG:3301, heights in EH2000), its map's folder, the squares whose houses and kerbs are made, the laser
flight's sheets, and the laps nothing of it comes near. A town at the end of a city's road (TOWNS) is a CITY of its own here:
CITY=rongu, CITY=tapa."""
import json
import os

import numpy as np
import shapely

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
PUBLIC = os.path.join(ROOT, 'public', 'data')
CITY = os.environ.get('CITY', 'tartu')
TT = os.environ.get('TT', '/tmp/tt')
S, GRID0 = 640.0, -800.0

# Towns further off, moved to the end of a city's own road (23 Dec 2026, Martin, of Rõngu: "it can essentially just be dropepd in the
# tartu map right next to tartu"; tools/attach): the city, and the squares of its map they lie in, sx from and to, sz from and to.
# Moved by whole metres and never turned, so with an origin of its own such a town's x and z are the city map's, and every tool here
# works on it as on a city. Its files lie in the city's folders beside the city's own: whoever writes there leaves the others be (mine)
TOWNS = dict(rongu=('tartu', (-15, -11), (20, 25)), tapa=('tallinn', (19, 31), (0, 13)))
TOWN = CITY in TOWNS
HOME = TOWNS[CITY][0] if TOWN else CITY                               # (whose map it is)


def mine(k):
    """Is a square of the map this city's, and no town's at the end of its road; or, of a town, the town's own?"""
    within = lambda t: t[1][0] <= k[0] <= t[1][1] and t[2][0] <= k[1] <= t[2][1]
    return within(TOWNS[CITY]) if TOWN else not any(t[0] == CITY and within(t) for t in TOWNS.values())


def squares_of(folder, x, z):
    """The map's own squares from x to x, z to z."""
    return [k for k in sorted(tuple(int(v) for v in f[:-4].split('_')) for f in os.listdir(os.path.join(folder, 'sec')) if f.endswith('.kvs')) if x[0] <= k[0] <= x[1] and z[0] <= k[1] <= z[1] and mine(k)]


# the kinds of a small town's houses that nobody has looked at (MIX, under Pärnu): Rapla's, past its old street
SMALL = dict(old=(0.0, 0.0, 0.0, 0.0),
             low=[(('cottage', 1),), (('cottage', 0.36), ('plaster', 0.64), ('silicate', 0.82), ('modern', 0.94), ('modernwood', 1))],
             mid=[(('timber', 1),), (('plaster', 0.5), ('silicate', 0.74), ('timber', 0.86), ('modern', 1))],
             tall=[(('silicate', 0.7), ('element', 1)), (('silicate', 0.7), ('plaster', 0.9), ('modern', 1))])

if CITY == 'parnu':
    E0, N0, H0 = 526300.0, 6473800.0, 0.0
    DATA = os.path.join(PUBLIC, 'prn')
    OUT = os.path.join(DATA, 'town')
    LAPS = ['audru.json', 'audrurx.json']
    SQUARES = squares_of(DATA, (-3, 15), (-5, 15))                    # (Audru's too: LAP_HOUSES)
    # (the town, then Papsaare, Raeküla, Sauga and Papiniidu's far side; none over the Audru laps)
    SHEETS = [f'{n}{e}' for n in (470, 471, 472, 473) for e in (528, 529, 530, 531) if (n, e) != (473, 531)] + '''471527 472527 473527 474528 474529 475529 476529
        469531 469532 469533 470532 470533 471532 471533 468532 468533 467533 467534'''.split()
    YEAR = 2023
    KERBS = (704.0, -3200.0, 8680.0, 6780.0)                       # from Papsaare to the end of Raeküla, Sauga in the north
    KERB_FILE = os.path.join(HERE, '..', 'prn', 'kerbs.npz')
    LOOKS = os.path.join(HERE, '..', 'prn', 'looks.txt')
    KINDS, FIRST = [], []                                          # (Tartu's below)
    PAINTED, LAID = None, []                                       # (Tartu's below)
    LAP_HOUSES = False                                             # (a house within 45 m of a lap stays the map's)
    OLD = (2990.0, 2080.0, 330.0)                                  # the old town: Ruutli and the streets round it
    HAND = [(2752.0, 3056.0, 44.0), (2722.0, 3100.0, 40.0)]        # places whose kerbs and walks are made by hand (x, z, radius): the Mud Baths' garden
    # the kinds of the houses no photograph shows, by their height (houses.py town_rule): shares that add up, first in the old town's box, then past it
    MIX = dict(old=(1700.0, 700.0, 3750.0, 3500.0),
               low=[(('cottage', 0.66), ('plaster', 0.9), ('modern', 1)), (('cottage', 0.34), ('plaster', 0.6), ('silicate', 0.76), ('modern', 0.92), ('modernwood', 1))],
               mid=[(('timber', 0.62), ('plaster', 0.92), ('modern', 1)), (('plaster', 0.4), ('silicate', 0.6), ('timber', 0.78), ('modern', 1))],
               tall=[(('element', 0.75), ('silicate', 1)), (('silicate', 0.5), ('block', 0.75), ('modern', 1))])            # (five storeys and more; under that)
    GREEN = (560.0, -2400.0, 8160.0, 6000.0)                       # the land whose kinds are told apart (tools/prn/greens_zones.py; src/world/prn/greens.js reads the same frame)
elif CITY == 'rapla':
    E0, N0, H0 = 548400.0, 6543000.0, 0.0
    DATA = os.path.join(PUBLIC, 'rpl')
    OUT = os.path.join(DATA, 'town')
    LAPS = ['rapla.json', 'raplasm.json']
    SQUARES = [k for k in squares_of(DATA, (-7, 2), (0, 9)) if not (0 <= k[0] <= 1 and k[1] <= 1)]       # (all but the kart track's own)
    SHEETS = [f'{n}{e}' for n in (538, 539, 540, 541) for e in (544, 545, 546, 547, 548)]
    YEAR = 2021
    KERBS = (-4000.0, 1120.0, 480.0, 4960.0)                       # the town from Tallinna mnt's north end to the railway station
    KERB_FILE = os.path.join(HERE, '..', 'rpl', 'kerbs.npz')
    LOOKS = os.path.join(HERE, '..', 'rpl', 'looks.txt')
    KINDS, FIRST = [], []
    PAINTED, LAID = None, []
    LAP_HOUSES = False
    OLD = (-2790.0, 1960.0, 330.0)                                 # Tallinna mnt from the church to the central square
    HAND = []
    MIX = dict(old=(-3080.0, 1500.0, -2380.0, 2400.0),
               low=[(('cottage', 0.6), ('plaster', 0.9), ('modern', 1)), (('cottage', 0.36), ('plaster', 0.64), ('silicate', 0.82), ('modern', 0.94), ('modernwood', 1))],
               mid=[(('timber', 0.5), ('plaster', 0.92), ('modern', 1)), (('plaster', 0.5), ('silicate', 0.74), ('timber', 0.86), ('modern', 1))],
               tall=[(('silicate', 0.7), ('element', 1)), (('silicate', 0.7), ('plaster', 0.9), ('modern', 1))])
    GREEN = (-5280.0, -160.0, 1760.0, 5600.0)
elif CITY == 'helsinki':
    E0, N0, H0 = 386000.0, 6682000.0, 0.0                          # (EPSG:3067 and N2000 there: tools/hel)
    DATA = os.path.join(PUBLIC, 'hel')
    OUT = os.path.join(DATA, 'town')
    LAPS = ['thunder.json']
    SQUARES = squares_of(DATA, (-12, 17), (-19, 21))
    SHEETS, YEAR = [], 2008                                        # (its kerbs and pavements are the cities' own maps': tools/hel/pave.py)
    KERBS = None
    KERB_FILE = None
    LOOKS = os.path.join(HERE, '..', 'hel', 'looks.txt')
    KINDS, FIRST = [], []
    PAINTED, LAID = None, []
    SEEN = os.path.join(HERE, '..', 'hel', 'seen.json')
    LAP_HOUSES = True                                              # (the Thunder course stands among them; nobody had driven a lap yet)
    OLD = (300.0, 9900.0, 620.0)                                   # the Empire town round the Senate Square
    HAND = []
    KEEP = [(-450.0, -8800.0, 550.0, -8000.0)]                     # what its own thread sets down: the kart track (x, z from and to)
    MIX = None                                                     # (tools/hel/looks.py: both cities' registers say what a house is)
elif CITY == 'riga':
    E0, N0, H0 = 506000.0, 312000.0, 0.0                           # (EPSG:3059 and LAS-2000.5 there: tools/riga)
    DATA = os.environ.get('RIGA_OUT') or os.path.join(PUBLIC, 'riga')      # (a trial map elsewhere: tools/riga/common.py)
    OUT = os.path.join(DATA, 'town')
    LAPS = ['bikernieki.json']
    SQUARES = squares_of(DATA, (-17, 23), (-12, 12))
    SHEETS, YEAR = [], 2017                                        # (its kerbs and pavements: tools/riga/pave.py)
    KERBS = None
    KERB_FILE = None
    LOOKS = os.path.join(HERE, '..', 'riga', 'looks.txt')
    KINDS, FIRST = [], []
    PAINTED, LAID = None, []
    SEEN = os.path.join(HERE, '..', 'riga', 'seen.json')
    LAP_HOUSES = True
    OLD = (450.0, 460.0, 520.0)                                    # the Old Town inside its boulevards
    HAND = []
    KEEP = []                                                      # (the race track's grounds are a line of their own: kept)
    MIX = None                                                     # (tools/riga/looks.py: the land register says what a house is)
elif TOWN:
    # (E0, N0, H0: the city's own less what the town was moved by; the laser flight's sheets there, and its year)
    E0, N0, H0, SHEETS, YEAR = dict(
        rongu=(640741.0, 6461043.0, 48.2, [f'{n}{e}' for n in range(445, 449) for e in range(630, 634)], 2022),
        tapa=(596193.0, 6573785.0, 47.25, [f'{n}{e}' for n in range(566, 573) for e in range(607, 616)], 2021))[CITY]
    DATA, OUT, LAPS = dict(tartu=(PUBLIC, os.path.join(PUBLIC, 'tartu'), ['track.json']), tallinn=(os.path.join(PUBLIC, 'tln'), os.path.join(PUBLIC, 'tln', 'town'), ['pirita.json']))[HOME]
    _x, _z = TOWNS[CITY][1:]
    SQUARES = squares_of(DATA, _x, _z)                             # (none before the town is baked; sources.py, ages.py and ehr.py need none)
    KERBS = GREEN = (GRID0 + S * _x[0], GRID0 + S * _z[0], GRID0 + S * (_x[1] + 1), GRID0 + S * (_z[1] + 1))
    KERB_FILE = os.path.join(HERE, '..', CITY, 'kerbs.npz')
    LOOKS = os.path.join(HERE, '..', CITY, 'looks.txt')
    KINDS, FIRST = [], []
    PAINTED, LAID = None, []
    LAP_HOUSES = False
    OLD = (0.0, 0.0, 0.0)
    HAND = [(13350.0, 3450.0, 336.0)] if CITY == 'tapa' else []    # (Tapa's autocross track and 60 m round it: src/race's own ground)
    MIX = SMALL
elif CITY == 'tallinn':
    E0, N0, H0 = 548000.0, 6592000.0, 0.0
    DATA = os.path.join(PUBLIC, 'tln')
    OUT = os.path.join(DATA, 'town')
    LAPS = ['pirita.json']                                         # (and the velodrome inside it)
    SQUARES = squares_of(DATA, (-29, 18), (-18, 29))                  # (18: the road's own last squares before Tapa)
    LOOKS = os.path.join(HERE, '..', 'tln', 'looks.txt')
    KINDS, FIRST = [], []
    PAINTED, LAID = os.path.join(HERE, '..', 'tln', 'painted.txt'), []
    PAINTED = PAINTED if os.path.exists(PAINTED) else None
    LAP_HOUSES = True                                              # (the Pirita-Kose lap's too since 27 Dec 2026)
    OLD = (-5700.0, 2900.0, 520.0)                                 # the walled town and Toompea
    HAND = []                                                      # (its kerbs and walks are the city's own base map's: tools/tln/pave.py)
else:
    E0, N0, H0 = 657800.0, 6477150.0, 34.0
    DATA = PUBLIC
    OUT = os.path.join(DATA, 'tartu')
    LAPS = ['track.json', 'raadi.json', 'dragpath.json', 'ermland.json', 'vanamoisa.json']      # (Toomemagi, Majoraadi, the drag strip, where the ERM's jump lands, the Vanamõisa ringrada)
    FIRST = [(2, 4), (2, 5), (2, 6), (3, 4), (3, 5), (3, 6), (3, 7), (3, 8), (4, 6), (4, 7), (4, 8)]      # the centre, Karlova and the lap, made first
    SQUARES = FIRST + [k for k in squares_of(DATA, (-11, 15), (-20, 25)) if k not in FIRST]              # and since the same evening the whole map ("feel free to tackle all the rest of the city too")
    SHEETS = [f'{n}6{e}' for n, es in {465: '59', 466: '51 52 53 54 55 56 57 58 59 60', 467: '51 52 53 54 56 57 58 59 60', 468: '52 53 54 55 56 57 58 59 60', 469: '51 52 53 54 55 56 57 58 59 62 63',
                                       470: '52 54 55 56 57 58 59 60 61 62 63 64', 471: '52 53 54 55 56 57 58 59 60 61 62 63 64', 472: '53 54 55 56 57 58 59 60 61 62 63 64 65 66 67',
                                       473: '53 54 55 56 57 58 59 60 61 62 63 64 65 66 67', 474: '53 54 55 56 57 58 59 60 61 62 63 64 65 66 67', 475: '54 56 57 58 59 60 64 65 66 67', 476: '55 56 57 58 59 60', 477: '54 55 57 58 59 60 61',
                                       478: '57 58 59 60 61', 479: '56 57 59 60 61 62 63', 480: '56 61 62 64 65', 481: '56 59', 482: '55 59 64', 483: '51 53 54 55 56', 484: '52 53 57 59', 485: '56',
                                       486: '54 55 56 57', 487: '55 56'}.items() for e in es.split()]        # (every sheet with 8 houses or 2 km of streets on it, 42 GB)
    YEAR = 2024                                                    # (from sheet 480 on, Vahi's fields to Äksi, the flight is of 2022: flown)
    KERBS = (-8200.0, -13500.0, 9440.0, 12800.0)                   # the whole map, the villages round the city too (24 Dec 2026; out to Ringraja tee 2 Jan 2027)
    GREEN = (-7840.0, -13600.0, 9440.0, 12640.0)                   # the land whose kinds are told apart: all the map's own squares (tools/prn/greens_zones.py)
    KERB_FILE = os.path.join(HERE, 'kerbs.npz')
    LOOKS = os.path.join(HERE, 'looks.txt')
    KINDS = [os.path.join(HERE, 'looks-city.txt')]                 # the same for the rest of the town: kinds read by eye, colours sampled (kinds.py)
    SEEN = os.path.join(HERE, 'seen.json')                         # walls' colours the photographs show (seen.py)
    PAINTED = os.path.join(HERE, 'painted.txt')                    # what the houses painted by hand are painted as (painted.mjs)
    LAID = ['vallistreet', 'baeristreet']                          # places that hang fronts of their own height before the houses (src/race)
    LAP_HOUSES = True                                              # the lap's houses are recipes too
    HAND = []
    OLD = (1590.0, 2790.0, 430.0)                                  # the old town (the town hall square's middle), its pavements slabs where nothing says

# what a city knows of its new houses (README, "New houses"): ages.json.gz, plans.txt, slant.json.gz. A file that is not there is not asked
OWN = os.path.join(HERE, '..', dict(parnu='prn', rapla='rpl', tallinn='tln', helsinki='hel', riga='riga').get(CITY, CITY)) if CITY != 'tartu' else HERE
# the slanted photographs (slant/straight.py): which years' flights, how much a lower flight counts (points a metre: 7 cm a pixel from
# 900 m, 19 from 2500), one before the leaves, from which year on it counts as new, and whether to look 300 m round a cell for them
# (Rapla: low flights in the Aprils of 2021 and 2022, its centre on those of 2019 alone; the towns by the road the same)
FLIGHTS, LOW, BARE, NEW, WIDE = (('2019', '2020', '2021', '2022', '2023', '2024'), 2.0, 500, '2021', True) if CITY == 'rapla' or TOWN else (('2023', '2024'), 0, 0, '2024', False)

# what sources.py takes of the country: the squares and a street more round them, W, S, E, N
_x, _z = TOWNS[CITY][1:] if TOWN else ([k[0] for k in SQUARES], [k[1] for k in SQUARES])
BOX = (E0 + GRID0 + S * min(_x) - 100, N0 - GRID0 - S * (max(_z) + 1) - 100, E0 + GRID0 + S * (max(_x) + 1) + 100, N0 - GRID0 - S * min(_z) + 100)


def kept(x, z):
    """Is a place another thread's own, whose houses it sets down by itself? (Helsinki: KEEP; Riga: the grounds of the Bikernieki track)"""
    if CITY == 'riga':
        return shapely.contains_xy(shapely.Polygon(json.load(open(os.path.join(OWN, 'track.json')))), x, z)
    return any(a <= x <= c and b <= z <= d for a, b, c, d in globals().get('KEEP', []))


def etak():
    """The Land Board's houses as sources.py wrote them (in TT itself, or in its folder w)."""
    f = os.path.join(TT, 'etak.json')
    return json.load(open(f if os.path.exists(f) else os.path.join(TT, 'w', 'etak.json')))


def vectors():
    """The map's lines (vectors.json), with the roads of the outer squares that bring their own (sv/, each road in every square
    it crosses). A town has nothing but those."""
    v = dict(roads=[], decks=[]) if TOWN else json.load(open(os.path.join(DATA, 'vectors.json')))
    d = os.path.join(DATA, 'sv')
    more = {}
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if mine(tuple(int(q) for q in f[:-5].split('_'))):
            q = json.load(open(os.path.join(d, f)))
            more.update((r['id'], r) for r in q.get('roads', []))
            v['decks'] += q.get('decks', [])
    v['roads'] += more.values()
    return v


def lap():
    """The laps' points, (n, 2)."""
    return np.concatenate([np.array([p[:2] for p in json.load(open(os.path.join(ROOT, 'src', 'race', f)))['pts']], float) for f in LAPS])
