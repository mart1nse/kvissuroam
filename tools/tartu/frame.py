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
    SQUARES = squares_of(DATA, (-3, 15), (-5, 15))                    # (Audru's too: LAP_HOUSES)
    # (the town, then Papsaare, Raeküla, Sauga and Papiniidu's far side; none over the Audru laps)
    SHEETS = [f'{n}{e}' for n in (470, 471, 472, 473) for e in (528, 529, 530, 531) if (n, e) != (473, 531)] + '''471527 472527 473527 474528 474529 475529 476529
        469531 469532 469533 470532 470533 471532 471533 468532 468533 467533 467534'''.split()
    YEAR = 2023
    KERBS = (704.0, -3200.0, 8680.0, 6780.0)                       # from Papsaare to the end of Raeküla, Sauga in the north
    KERB_FILE = os.path.join(HERE, '..', 'prn', 'kerbs.npz')
    LOOKS = os.path.join(HERE, '..', 'prn', 'looks.txt')
    PAINTED, LAID = None, []                                       # (Tartu's below)
    LAP_HOUSES = False                                             # (a house within 45 m of a lap stays the map's)
    OLD = (2990.0, 2080.0, 330.0)                                  # the old town: Ruutli and the streets round it
    HAND = [(2752.0, 3056.0, 44.0), (2722.0, 3100.0, 40.0)]        # places whose kerbs and walks are made by hand (x, z, radius): the Mud Baths' garden
elif CITY == 'tallinn':
    E0, N0, H0 = 548000.0, 6592000.0, 0.0
    DATA = os.path.join(PUBLIC, 'tln')
    OUT = os.path.join(DATA, 'town')
    LAPS = ['pirita.json']                                         # (and the velodrome inside it)
    SQUARES = squares_of(DATA, (-29, 17), (-18, 29))
    LOOKS = os.path.join(HERE, '..', 'tln', 'looks.txt')
    PAINTED, LAID = os.path.join(HERE, '..', 'tln', 'painted.txt'), []
    PAINTED = PAINTED if os.path.exists(PAINTED) else None
    LAP_HOUSES = False
    OLD = (-5700.0, 2900.0, 520.0)                                 # the walled town and Toompea
    HAND = []                                                      # (its kerbs and walks are the city's own base map's: tools/tln/pave.py)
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
