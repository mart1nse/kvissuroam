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
    KINDS, FIRST = [], []                                          # (Tartu's below)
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
    KINDS, FIRST = [], []
    PAINTED, LAID = os.path.join(HERE, '..', 'tln', 'painted.txt'), []
    PAINTED = PAINTED if os.path.exists(PAINTED) else None
    LAP_HOUSES = False
    OLD = (-5700.0, 2900.0, 520.0)                                 # the walled town and Toompea
    HAND = []                                                      # (its kerbs and walks are the city's own base map's: tools/tln/pave.py)
else:
    E0, N0, H0 = 657800.0, 6477150.0, 34.0
    DATA = PUBLIC
    OUT = os.path.join(DATA, 'tartu')
    LAPS = ['track.json', 'raadi.json', 'dragpath.json', 'ermland.json']      # (Toomemagi, Majoraadi, the drag strip, where the ERM's jump lands)
    FIRST = [(2, 4), (2, 5), (2, 6), (3, 4), (3, 5), (3, 6), (3, 7), (3, 8), (4, 6), (4, 7), (4, 8)]      # the centre, Karlova and the lap, made first
    SQUARES = FIRST + [k for k in squares_of(DATA, (-11, 13), (-20, 20)) if k not in FIRST]              # and since the same evening the whole map ("feel free to tackle all the rest of the city too")
    SHEETS = [f'{n}6{e}' for n, es in {466: '52 58 59', 467: '52 53 58 59', 468: '52 57 58 59', 469: '57 58 59', 470: '55 56 57 58 59 60 62 63', 471: '52 54 55 56 57 58 59 60 61 62 63', 472: '55 56 57 58 59 60 61 62 63', 473: '56 57 58 59 60 61 62 63', 474: '56 57 58 59 60 61 62', 475: '56 57 58 59 60', 476: '56 58 59 60', 477: '54 57 58 59 60', 478: '57 60 61', 479: '60 61 62'}.items() for e in es.split()]        # (every sheet with 2 km of streets on it, 21 GB)
    YEAR = 2024
    KERBS = (-7000.0, -3500.0, 8000.0, 12000.0)
    KERB_FILE = os.path.join(HERE, 'kerbs.npz')
    LOOKS = os.path.join(HERE, 'looks.txt')
    KINDS = [os.path.join(HERE, 'looks-city.txt')]                 # the same for the rest of the town: kinds read by eye, colours sampled (kinds.py)
    SEEN = os.path.join(HERE, 'seen.json')                         # walls' colours the photographs show (seen.py)
    PAINTED = os.path.join(HERE, 'painted.txt')                    # what the houses painted by hand are painted as (painted.mjs)
    LAID = ['vallistreet', 'baeristreet']                          # places that hang fronts of their own height before the houses (src/race)
    LAP_HOUSES = True                                              # the lap's houses are recipes too
    HAND = []
    OLD = (1590.0, 2790.0, 430.0)                                  # the old town (the town hall square's middle), its pavements slabs where nothing says

# what sources.py takes of the country: the squares and a street more round them, W, S, E, N
_x, _z = [k[0] for k in SQUARES], [k[1] for k in SQUARES]
BOX = (E0 + GRID0 + S * min(_x) - 100, N0 - GRID0 - S * (max(_z) + 1) - 100, E0 + GRID0 + S * (max(_x) + 1) + 100, N0 - GRID0 - S * min(_z) + 100)


def lap():
    """The laps' points, (n, 2)."""
    return np.concatenate([np.array([p[:2] for p in json.load(open(os.path.join(ROOT, 'src', 'race', f)))['pts']], float) for f in LAPS])
