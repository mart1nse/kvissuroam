"""Which city the tools of this folder work on: `CITY=parnu python tools/tartu/houses.py`, Tartu without it. Its frame in the
national grid (E, N in EPSG:3301, heights in EH2000), its map's folder, the squares whose houses and kerbs are made, the laser
flight's sheets, and the laps nothing of it comes near."""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
PUBLIC = os.path.join(ROOT, 'public', 'data')
CITY = os.environ.get('CITY', 'tartu')
TT = os.environ.get('TT', '/tmp/tt')
S, GRID0 = 640.0, -800.0


def squares_of(folder, x, z):
    """The map's own squares from x to x, z to z."""
    return [k for k in sorted(tuple(int(v) for v in f[:-4].split('_')) for f in os.listdir(os.path.join(folder, 'sec')) if f.endswith('.kvs')) if x[0] <= k[0] <= x[1] and z[0] <= k[1] <= z[1]]


if CITY == 'parnu':
    E0, N0, H0 = 526300.0, 6473800.0, 0.0
    DATA = os.path.join(PUBLIC, 'prn')
    OUT = os.path.join(DATA, 'town')
    LAPS = ['audru.json', 'audrurx.json']
    SQUARES = [k for k in squares_of(DATA, (-3, 15), (-5, 15)) if not (k[0] <= 2 and k[1] <= 1)]       # (all but Audru's own)
    SHEETS = [f'{n}{e}' for n in (470, 471, 472, 473) for e in (528, 529, 530, 531) if (n, e) != (473, 531)]
    YEAR = 2023
    KERBS = (1760.0, 160.0, 4960.0, 3760.0)                        # the town between the river's mouth and Papiniidu, both banks
    KERB_FILE = os.path.join(HERE, '..', 'prn', 'kerbs.npz')
    LOOKS = os.path.join(HERE, '..', 'prn', 'looks.txt')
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
    PAINTED, LAID = None, []
    LAP_HOUSES = False
    OLD = (-2790.0, 1960.0, 330.0)                                 # Tallinna mnt from the church to the central square
    HAND = []
    MIX = dict(old=(-3080.0, 1500.0, -2380.0, 2400.0),
               low=[(('cottage', 0.6), ('plaster', 0.9), ('modern', 1)), (('cottage', 0.36), ('plaster', 0.64), ('silicate', 0.82), ('modern', 0.94), ('modernwood', 1))],
               mid=[(('timber', 0.5), ('plaster', 0.92), ('modern', 1)), (('plaster', 0.5), ('silicate', 0.74), ('timber', 0.86), ('modern', 1))],
               tall=[(('silicate', 0.7), ('element', 1)), (('silicate', 0.7), ('plaster', 0.9), ('modern', 1))])
    GREEN = (-5280.0, -160.0, 1760.0, 5600.0)
else:
    E0, N0, H0 = 657800.0, 6477150.0, 34.0
    DATA = PUBLIC
    OUT = os.path.join(DATA, 'tartu')
    LAPS = ['track.json']
    SQUARES = [(2, 4), (2, 5), (2, 6), (3, 4), (3, 5), (3, 6), (3, 7), (3, 8), (4, 6), (4, 7), (4, 8)]
    SHEETS = '472658 472659 472660 473658 473659 473660 474658 474659 474660'.split()
    YEAR = 2024
    KERBS = (1120.0, 2400.0, 2400.0, 4960.0)
    KERB_FILE = os.path.join(HERE, 'kerbs.npz')
    LOOKS = os.path.join(HERE, 'looks.txt')
    PAINTED = os.path.join(HERE, 'painted.txt')                    # what the houses painted by hand are painted as (painted.mjs)
    LAID = ['vallistreet', 'baeristreet']                          # places that hang fronts of their own height before the houses (src/race)
    LAP_HOUSES = True                                              # the lap's houses are recipes too
    HAND = []
    OLD = (1590.0, 2790.0, 430.0)                                  # the old town (the town hall square's middle), its pavements slabs where nothing says

# what sources.py takes of the country: the squares and a street more round them, W, S, E, N
_x, _z = [k[0] for k in SQUARES], [k[1] for k in SQUARES]
BOX = (658150, 6472100, 660750, 6475500) if CITY == 'tartu' else (E0 + GRID0 + S * min(_x) - 100, N0 - GRID0 - S * (max(_z) + 1) - 100, E0 + GRID0 + S * (max(_x) + 1) + 100, N0 - GRID0 - S * min(_z) + 100)


def lap():
    """The laps' points, (n, 2)."""
    return np.concatenate([np.array([p[:2] for p in json.load(open(os.path.join(ROOT, 'src', 'race', f)))['pts']], float) for f in LAPS])
