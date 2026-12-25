"""How the game draws the houses of Tartu's centre and Karlova under ?city=tartu&fin=1 (22 Dec 2026, Martin: "perhaps try the
city centre streets and houses lika kuuni, ruutli magasiini and all the neghbourhood, also do karlova aswell"), and along the
Toomemagi lap (the same day: "essentially all of it. start with the toomemagi lap").

    python tools/tartu/houses.py             # all squares, four side by side; TT (/tmp/tt) has etak.json and osm.json (README)
    python tools/tartu/houses.py 4_8         # one of them, the others' rows of looks.bin as they are there

The Land Board's houses are already on the map (public/data/sec), real roofs and all, but as bare triangles: a wall did not
know where it begins and ends, so the generic windows ran on through the corners. Here each house gets a recipe (its kind,
storeys, colours: read off street photographs for 980 of them, looks.txt; by its neighbours, its size and its use for the
rest) and each wall that stands on the ground its ends, its top line, its windows' columns, its door. The roofs' own edges
get eaves. Nothing solid: the world's walls and roofs are the map's as before.
Writes public/data/tartu/houses/<square>.bin and looks.bin (src/world/tartu/houses.js reads them), gzipped:
  'TTH1', u32 triangles, houses, walls, points, eaves, chimneys; then
  u8  a triangle: 0 drawn as before, 1 a roof, 2 left out (a wall made anew here), 3 a wall of no windows
  i32 a house: first triangle, triangles, its row in looks.bin (from its square's first); i16 its floor line, its foot (cm), the middle x, z (5 cm, from the square's corner)
  i16 a wall: x, z, ends x, z (1.25 cm, from the square's middle), eaves (cm over the floor), house, foot (cm over the floor)
  u8  a wall: columns, storeys, door's column (255 none), style, points
  i16 a point of its top line: along it, over the floor (cm)
  i16 an eave: house, then x, y, z of its inner left, inner right, outer left, outer right (1.25 cm)
  i16 a chimney: house, x, z (1.25 cm), foot, top (cm over the floor), halves (cm), turn (thousandths)
  and, where the square has new houses (funkis.py), from the next fourth byte: u32 plates; i16 a plate: along its wall from, to, over the floor from, to (cm), its wall; u8 its code, a seed
  looks.bin: 'TTL1', u32 squares; each i32 square x, z, u32 its first row; u32 rows; 32 bytes a row: wall rgb, kind; trim rgb, storeys; roof rgb, roof's kind; ground rgb,
  plinth (2 cm); door rgb, seed; of a new house (funkis) its second stuff's rgb and kind, its window frames' rgb and the walls' own stuff; 4 spare
"""
import bisect
import functools
import gzip
import json
import math
import os
import re
import struct
import sys
import zlib
from multiprocessing import Pool

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import walls as W                                 # noqa: E402
import funkis as F                                # noqa: E402

TT = W.frame.TT
OUT = os.path.join(W.frame.OUT, 'houses')
SQUARES = W.frame.SQUARES
KIND = {k: i for i, k in enumerate('shed timber cottage stonetimber classic plaster block silicate redbrick element modern modernwood hall office funkis'.split())}
WOOD = {'shed', 'timber', 'cottage', 'stonetimber', 'modernwood'}
#          storey, plinth lo/hi, eave, rake, pitch of windows
SPEC = {
    'shed': (2.6, .08, .15, .25, .2, 3.0), 'timber': (3.25, .45, .85, .55, .45, 2.25), 'cottage': (3.3, .4, .7, .5, .42, 2.3),
    'stonetimber': (3.3, .3, .5, .55, .45, 2.3), 'classic': (3.9, .2, .55, .42, .12, 2.6), 'plaster': (3.1, .4, .75, .5, .4, 2.7),
    'block': (3.05, .7, 1.0, .5, .2, 2.75), 'silicate': (2.85, .6, .9, .4, .2, 2.9), 'redbrick': (3.7, .5, .8, .4, .2, 2.6),
    'element': (2.8, .6, .9, .12, .08, 3.0), 'modern': (3.0, .15, .3, .25, .2, 3.0), 'modernwood': (3.0, .15, .3, .2, .15, 2.8),
    'hall': (4.8, .1, .2, .15, .1, 5.0), 'office': (3.5, .15, .3, .08, .08, 1.9), 'funkis': (3.0, .1, .22, .32, .25, 3.0)}
WINDOWLESS, SPARSE, FIREWALL, SHOP, TWODOORS, DORMER, FRONT = 1, 2, 3, 4, 8, 64, 128       # a wall's style: the first two bits, then flags; bits 16, 32: attic windows; FRONT: it faces a street


def hexrgb(h):
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def read_looks():
    out = {}
    key = None
    for ln in (q for f in [W.frame.LOOKS, *W.frame.KINDS] if os.path.exists(f) for q in open(f)):
        ln = ln.split('#')[0].strip()
        if not ln:
            continue
        if ln[0] == '[':
            key = tuple(int(v) for v in ln[1:-1].split('_'))
            continue
        f = ln.split()
        out.setdefault(key, []).append(dict(x=float(f[0]), z=float(f[1]), kind=f[2], n=None if f[3] == '-' else int(f[3]), wall=None if f[4] == '-' else hexrgb(f[4]), **{k: v if k in 'fw' else float(v) if k == 'p' else hexrgb(v) for k, v in (q.split('=') for q in f[5:])}))      # (f: Riga's fronts, tools/riga/tenements.py; w=0 walls of no windows, p= how high its foot stands, metres: an old tower)
    return out


def read_painted():
    """What the houses painted by hand are painted as (tools/tartu/painted.mjs), by their square."""
    out = {}
    kinds = dict(wood='timber', boards='timber', plaster='plaster', brick='redbrick', stone='classic', smooth='modern', glass='office')
    f = W.frame.PAINTED
    for ln in open(f) if f else []:
        q = ln.split()
        if not q or q[0][0] == '#':
            continue
        c = lambda v: None if v == '-' else hexrgb(v)
        kind = kinds[q[5]]
        out.setdefault(tuple(int(v) for v in q[0].split('_')), []).append(dict(base=int(q[1]), x=float(q[2]), z=float(q[3]), r=float(q[4]), kind='stonetimber' if q[6] == 'wood' and kind != 'timber' else kind, wall=c(q[7]), t=c(q[8]), g=c(q[9]), n=int(q[10]) or None))
    return out


def laid_fronts():
    """The fronts two places on the lap hang before their houses by hand, up to a height of their own (world metres): an
    eave of the map's roof under that height would cut through the paint."""
    out = []
    for f in W.frame.LAID:
        text = open(os.path.join(HERE, '..', '..', 'src', 'race', f + '.js')).read()
        skip = set(re.findall(r"'(\w+)'", (re.search(r'const GUESSED = new Set\(\[(.*?)\]\)', text, re.S) or [0, ''])[1]))
        for m in re.finditer(r'^  (\w+): \{ a: \[([\d.]+), ([\d.]+)\], b: \[([\d.]+), ([\d.]+)\],(?: y: [\d.]+,)? top: ([\d.]+) \}', text, re.M):
            if m[1] not in skip:
                out.append((m[1], *(float(v) for v in m.groups()[1:])))
    return out


def under_front(laid, x, z, y):
    for name, ax, az, bx, bz, top in laid:
        l = math.hypot(bx - ax, bz - az)
        ux, uz = (bx - ax) / l, (bz - az) / l
        t = (x - ax) * ux + (z - az) * uz
        if -0.2 < t < l + 0.2 and abs((x - ax) * uz - (z - az) * ux) < 0.8 and y < top - 0.35:
            return name
    return None


WHOLE = W.frame.CITY in ('parnu', 'rapla') or W.frame.TOWN      # (a whole town, most of its houses on no photograph)
TALLINN = W.frame.CITY == 'tallinn'
HELSINKI = W.frame.CITY in ('helsinki', 'riga')   # (its registers say what each house is: tools/hel/looks.py, tools/riga/looks.py)
if HELSINKI:
    sys.path.insert(0, W.frame.OWN)
    import looks as HL
RIGA = W.frame.CITY == 'riga'
if RIGA:
    import tenements as TM                         # (oriels, gables, corner turrets: tools/riga/tenements.py)
# Three towers of Tallinn's town wall that the map has as a part of the house beside them: Blender's stand there (tools/tln/blender/citywall.py),
# so what of that house stands within r of x, z and rises over y is left out here (x, z, r, y)
STANDS = [(-5830.7, 2575.9, 7.2, 37.0), (-5475.5, 2398.5, 6.2, 34.0), (-5497.3, 2704.6, 6.4, 23.7)] if TALLINN else []


def stood(P):
    """Whether these corners (n, 3) are such a tower's."""
    return any(np.hypot(P[:, 0] - x, P[:, 2] - z).max() < r and P[:, 1].max() > y for x, z, r, y in STANDS)

# (colours where no photograph of a kind has been read yet)
PLAIN = {'plaster': [[222, 205, 170], [226, 219, 205], [212, 186, 150], [205, 208, 200], [224, 200, 190]], 'cottage': [[214, 190, 128], [150, 118, 88], [176, 190, 168], [222, 214, 196], [128, 142, 128]],
         'timber': [[218, 198, 142], [206, 212, 196], [160, 128, 98], [226, 220, 206]], 'silicate': [[204, 200, 190], [196, 190, 178]], 'element': [[206, 202, 194], [214, 200, 178]], 'modern': [[228, 226, 220], [170, 166, 160]],
         'hall': [[190, 192, 194], [168, 172, 178]], 'office': [[150, 158, 166]], 'redbrick': [[156, 92, 76]], 'block': [[214, 200, 172]], 'classic': [[226, 206, 160], [222, 216, 200]],
         'modernwood': [[122, 108, 96], [168, 148, 124], [92, 92, 94]], 'stonetimber': [[206, 196, 160], [168, 146, 118], [196, 204, 190]]}


def town_rule(h, read, e, A, r):
    """A whole town's houses no photograph shows (frame.MIX has each town's shares): by what the register and the open map say, by the part of the town, and
    like the read ones round them. The old town and the resort have timber villas and plaster; Raama and Ulejoe cottages;
    Mai and the edge of Ulejoe flats of concrete elements and silicate brick; past them private houses of all kinds. Rapla's old
    street by the church has timber and plaster, its flats are silicate brick, its private houses plaster, brick and wood."""
    X = W.frame.MIX
    x, z, use, lv = h['c'].x, h['c'].y, h['use'], h['levels'] or 0
    if use in ('garage', 'garages', 'shed', 'greenhouse', 'roof', 'carport', 'hut') or A < 45 or (h['tyyp'] == '20' and A < 130 and e < 4.4):
        return 'shed'
    if h['tyyp'] == '20' and A > 260 or use in ('industrial', 'warehouse', 'hangar', 'service'):
        return 'hall'
    if use in ('retail', 'supermarket', 'commercial') and A > 500:
        return 'modern' if e > 5.5 or r < 0.5 else 'hall'
    old = X['old'][0] < x < X['old'][2] and X['old'][1] < z < X['old'][3]
    near = [q for d, q in sorted(((h['c'].distance(q['c']), q) for q in read if abs(q['eaves'] - e) < max(1.6, e * 0.25) and q['look']['kind'] not in ('hall', 'office', 'shed')), key=lambda v: v[0])[:6] if d < 300]
    k = near[int(r * len(near))]['look']['kind'] if near else None
    if e < 4.7:
        if k in ('cottage', 'plaster', 'silicate', 'redbrick', 'modern', 'modernwood'):
            return k
        row = X['low'][0 if old else 1]
    elif e < 9.4:
        if A > 700:
            return 'silicate' if r < 0.4 else 'plaster' if r < 0.75 else 'modern'
        if k and not (k == 'classic' and not old):
            return k
        row = X['mid'][0 if old else 1]
    else:
        if k and k not in ('cottage', 'shed', 'timber'):
            return k
        if A < 260:
            return 'plaster' if r < 0.5 else 'modern'
        row = X['tall'][0 if lv >= 5 or e > 13.5 else 1]
    return next(k for k, p in row if r < p or p == 1)


def read_plans():
    """What the detailed plans ask for, street by street (plans.txt): {street: ({kind: share}, all of it young)}. A city whose
    villages have streets of one name says whose: `Männi tee @ Järveküla`, and `@ Järveküla` for the rest of that place."""
    out = {}
    f = os.path.join(W.frame.OWN, 'plans.txt')
    for ln in open(f) if os.path.exists(f) else []:
        ln = ln.split('#')[0].strip()
        if ln:
            streets, shares = ln.split(':')
            streets, _, places = streets.partition('@')
            v = shares.split()
            young = v[0] == 'all'
            for q in streets.split(','):
                for at in places.split(','):
                    out[f'{q.strip()} @ {at.strip()}'.strip() if places else q.strip()] = ({k: int(n) for k, n in zip(v[young::2], v[young + 1::2])}, young)
    return out


def plan_of(h, plans):
    street, place = re.sub(r'\s+\d.*$', '', h['adr'].split(',')[0].strip()), f"@ {h.get('place')}"
    return next((plans[k] for k in (f'{street} {place}', street, place) if k in plans), None)


def pick(shares, r):
    r *= sum(shares.values())
    for k, n in shares.items():
        r -= n
        if r < 0:
            return k
    return k


def new_house(h, plans, e, A, r):
    """A house of this century that no street photograph shows: what the detailed plan of its street asks for, else a
    contemporary house as nearly all plans since 2003 want them (plans.txt). None for a hall, a shop, a shed."""
    use, age = h['use'], h['age']
    flat = h['top'] - h['eaves'] < 1.1
    if use in ('garage', 'garages', 'carport') or A < 45 or h['tyyp'] == '20' and A < 130 and e < 4.4:
        return 'funkis' if A > 21 and e > 2.2 and use not in ('greenhouse', 'roof', 'carport') and (h['tyyp'] == '20' or use) else None
    if h['tyyp'] == '20' or use in ('industrial', 'warehouse', 'hangar', 'service', 'storage_tank', 'slurry_tank', 'silo', 'cowshed', 'greenhouse', 'roof', 'shed', 'farm_auxiliary') or use in ('retail', 'supermarket', 'commercial') and A > 500:
        return None
    if use in ('office', 'commercial', 'hotel', 'university', 'school', 'kindergarten', 'hospital', 'public', 'civic', 'sports_centre', 'sports_hall', 'government') and A > 250:
        return 'office' if e > 6.5 and r < 0.45 else 'funkis' if r < 0.75 else 'modern'
    if TALLINN and h['tags'].get('building:material') == 'wood':
        return 'modernwood'
    q = plan_of(h, plans)
    if q:
        return pick(q[0], r)
    if flat or age == 4 or slope(h) < 19:
        return 'funkis' if flat or r < 0.86 else 'plaster'
    return pick({'plaster': 58, 'funkis': 27, 'modernwood': 15}, r)


FINISH = (('plaster', ('krohv', 'krov', 'fassaadikangas')), ('logs', ('puit (palk)', 'palk')), ('brick', ('keraamiline',)), ('wood', ('puit', 'laud', 'sindel', 'sõrestik')),
          ('block', ('silikaat', 'tellis', 'plokk', 'vuuk', 'marmoro', 'columbia', 'fibo')), ('stone', ('looduslik', 'looduskivi', 'paekivi', 'maakivi')), ('element', ('raudbetoon', 'betoon')),
          ('panel', ('plaat', 'plekk', 'metall', 'plast', 'pvc', 'klaas', 'paneel', 'sandwich', 'fassaad')))


def finish(reg, wall=True):
    """What the building register says a house's walls are finished with (ehr.py), one of FINISH's words, '' where nothing; of a house
    of which only the wall itself is told, what is seen of it anyway: boards, logs and concrete elements."""
    word = lambda w: next((k for k, q in FINISH if any(s in w for s in q)), '')
    if not reg:
        return ''
    got = [k for k in map(word, reg[3]) if k]
    return got[0] if got else next((k for k in map(word, reg[4]) if k in ('wood', 'logs', 'element')), '') if wall else ''


def registered(h, e, A, k):
    """The kind of a house the rules would have k, by the register's own word for its walls. Graded on Rapla's 417 houses that street
    photographs show (23 Dec 2026): the stuff right for 6 in 10, where the rules alone had 4 to 5."""
    s, use, age = finish(h['reg'], k != 'shed'), h['use'], h['age']
    if not h['reg'] or k in ('hall', 'office', None) or A < 22:
        return k
    c = h['seen'] or (h['air'] or {}).get('wall')
    red = c and c[0] > c[1] * 1.3 and c[0] > c[2] * 1.35
    white, light = c and min(c) > 195 and max(c) - min(c) < 30 and not (h['paint'] if TALLINN else WHOLE and h['seen']), c and min(c) > 150 and max(c) - min(c) < 60
    if k == 'shed' or h['tyyp'] == '20':           # (a garage, a store: of brick or plastered, else the boards it had)
        if s in ('brick', 'block', 'plaster') and k != 'funkis' and e > 2 and use not in ('greenhouse', 'roof', 'carport'):
            h['out'] = True
            return 'redbrick' if red and s == 'brick' else 'plaster' if s == 'plaster' or c and not light else 'silicate'
        return k
    if not s:                                      # (a wall of blocks or bricks is no wooden house)
        return 'plaster' if k in WOOD and h['reg'][4] and age != 0 else k
    if h['young']:
        fin = F.finishes(h['reg'][3])
        if (h['air'] or {}).get('wall'):           # (its own walls were read off the photographs: boards or bricks are no plastered villa's)
            return 'funkis' if k == 'plaster' and fin and 'P' not in fin else k
        if s in ('wood', 'logs'):
            return 'modernwood'
        if len(fin) > 1 or fin in ('B', 'S'):
            return 'funkis' if k in ('plaster', 'modernwood') else k
        return ('funkis' if h['top'] - e < 1.1 else 'plaster') if k == 'modernwood' else k
    if h.get('part') in ('old', 'centre', 'wood') and age in (0, None) and e > 6:      # (Tallinn's tenements and town houses from before the war)
        timber = any(q in w for q in ('puit', 'palk', 'laudis') for w in h['reg'][4])
        both = {next((n for n, q in FINISH if any(t in w for t in q)), '') for w in h['reg'][3]}
        if timber and e < 14 and (both >= {'stone', 'wood'} or both >= {'brick', 'wood'} or both >= {'plaster', 'wood'} or s == 'wood' and k == 'stonetimber'):
            return 'stonetimber'
        if s in ('plaster', 'stone') or s == 'brick' and c and not red:
            # (four or five plain storeys whose year nobody knows, or of concrete elements, are no tenement with cornices)
            late = age is None and (h['part'] == 'wood' and e > 9 and A > 330 or any('raudbetoonpaneel' in w for w in h['reg'][4]))
            return 'plaster' if timber else 'block' if late else 'classic'
    if k in WOOD and s in ('plaster', 'brick') and ('W' in F.finishes(h['reg'][3]) or age == 0 and h.get('timbered')):
        return k                                   # (boards over a plastered foot, 11 of 15 in Tartu; and in a street of timber the register's plaster was timber in 9 of 12)
    if s == 'brick':                               # (the register has no word for silicate brick and calls it this too: 28 white ones to one red in Rapla)
        if W.frame.CITY == 'tartu' and not red and k in ('timber', 'cottage', 'stonetimber', 'plaster', 'classic', 'block', 'redbrick') and (age == 0 or rnd(h['id'], 'brick') < 0.55):
            return k                               # (plastered or boarded over there as often: of 33 a third white brick, no more red)
        if W.frame.CITY == 'parnu' and not red and rnd(h['id'], 'brick') < 0.7:
            return 'plaster'                       # (of 25 there that street photographs show 19 are plastered)
        return 'redbrick' if red or not c and age == 0 else 'plaster' if c and not light else 'silicate'      # (a brick wall of another colour has been plastered)
    if s == 'block':
        return 'silicate'
    if s == 'wood' and white and e < 9.4 and (age != 0 or not h['reg'][3]):      # (white all over: more of these were plaster than boards)
        return 'plaster'
    if s in ('wood', 'logs'):
        return 'timber' if age == 0 and e > 4.7 and s == 'wood' else 'cottage' if age != 3 else 'modernwood'
    if e > 8.5 and A > 200 and age in (1, 2) and (s == 'element' or h['top'] - e < 1.6):      # (flats of elements or blocks, plastered over or not)
        return 'element'
    if s == 'panel':
        return 'modern' if age != 0 else k
    if s == 'element':
        return 'element' if e > 5.5 and A > 200 else 'plaster'
    return 'block' if age in (0, 1) and e > 6 and A > 330 else 'classic' if k == 'classic' else 'plaster'


STUFF = dict(timber='wood', cottage='wood', modernwood='wood', stonetimber='wood', plaster='plaster', classic='plaster', block='plaster', funkis='plaster', silicate='brick', redbrick='brick')


def lab(c):
    v = [q / 255 for q in c]
    r, g, b = (((q + 0.055) / 1.055) ** 2.4 if q > 0.04045 else q / 12.92 for q in v)
    x, y, z = (q ** (1 / 3) if q > 0.008856 else 7.787 * q + 16 / 116 for q in ((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.9505, 0.2126 * r + 0.7152 * g + 0.0722 * b, (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.089))
    return 116 * y - 16, 500 * (x - y), 200 * (y - z)


def of_lab(l, a, b):
    y = (l + 16) / 116
    x, y, z = (q**3 if q > 0.2069 else (q - 16 / 116) / 7.787 for q in (y + a / 500, y, y - b / 200))
    x, z = x * 0.9505, z * 1.089
    v = (3.2406 * x - 1.5372 * y - 0.4986 * z, -0.9689 * x + 1.8758 * y + 0.0415 * z, 0.0557 * x - 0.204 * y + 1.057 * z)
    return [int(round(255 * min(1, max(0, 1.055 * max(q, 0) ** (1 / 2.4) - 0.055 if q > 0.0031308 else 12.92 * q)))) for q in v]


# Tapa's slanted photographs are of 2019 to 2022, hazier than the cities' and with a green cast. Beside 68 of its houses read by eye off
# street photographs their paint was 21 off (a colour drawn by lot: 31, one grey for all: 21), so put right 18; the walls' own readings 31, and
# their lightness said nothing at all. (what the lightness goes round, how much of it is true, where to; the hue's strength, red, yellow)
AS_SEEN = dict(tapa=dict(paint=(75, 0.7, 66, 0.75, 1.0, 3, 2), slant=(85, 0.0, 68, 1.5, 1.5, 0, 8))).get(W.frame.CITY)


def as_seen(c, how, beside=None):
    """A colour off a slanted photograph as the eye has it from the street; beside: the wall's own, which a second stuff or a gable keeps
    its difference from."""
    l, a, b = lab(c)
    l0, k, to, ka, kb, da, db = AS_SEEN[how]
    l = to + k * (l - l0) if beside is None else min(94, max(14, to + k * (lab(beside)[0] - l0) + l - lab(beside)[0]))
    if math.hypot(a, b) > 22:                      # (a strong colour is strong enough)
        ka = kb = 1
    return of_lab(l, a * ka + da, b * kb + db)


def in_the_shade(c):
    """Dark and blue off an air photograph: on an old house a tree's or the next house's shadow (five of five looked at), on a new one graphite."""
    return sum(c) < 450 and c[2] - c[0] >= 8


def in_the_sun(c):
    """A grey street colour of Tallinn's as the wall is on a bright day (measured against 107 houses there read by eye: under a car's
    dull sky a wall comes out dark and bluish)."""
    return [int(min(255, v * 195 / max(c) * k)) for v, k in zip(c, (1.04, 1, 0.93))] if 0 < max(c) < 195 and max(c) - min(c) < 45 else c


def beside_air(l, paint, reg):
    """A house's look off a street photograph beside its paint off the air ones (slant/paint.py). Those are tied to the house's own corners,
    where a street photograph's heading is some degrees out and now and then shows the neighbour: far from each other, and the
    building register does not know the look's stuff either, it was another house (None). The stuff right and the wall seen broad in the
    sun, the colour is the air's. (Of 15 such houses of Parnu looked at on the photographs the air was right for 12.)"""
    c, share, sunny = paint
    if share < 0.68 or not l['wall'] or l.get('hand') or l['kind'] in ('hall', 'office', 'shed'):
        return l
    a, b = lab(l['wall']), lab(c)
    if math.hypot(0.6 * (a[0] - b[0]), a[1] - b[1], a[2] - b[2]) < 26:
        return l
    word, mine = finish(reg), STUFF.get(l['kind'])
    word = 'wood' if word == 'logs' else 'brick' if word == 'block' else word
    if word and mine and word != mine:
        return None
    if share < 0.75 or sunny < 60 or c[2] > c[0]:
        return l
    return {k: v for k, v in dict(l, wall=c).items() if k != 'g'}


ROOFING = ((3, ('eterniit', 'laine', 'ondu', 'plaatmaterjal')), (2, ('katusekivi',)), (1, ('plekk', 'metall')))      # (houses.js's roofs: 1 metal, 2 tiles, 3 corrugated sheets)


def slope(h):
    """How steep a house's roof is, degrees: the middle one by area."""
    P = h['P'][h['K'] == 1]
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    a = np.linalg.norm(n, axis=1)
    ok = a > 1e-6
    t = np.degrees(np.arccos(np.clip(np.abs(n[ok, 1]) / a[ok], 0, 1)))
    o = np.argsort(t)
    return float(t[o][np.searchsorted(np.cumsum(a[ok][o]), a[ok].sum() / 2)]) if ok.any() else 0.0


def of_its_time(k, age, r):
    """A kind a house of that age cannot be, turned into one it can (ages.py): a wooden house with carved casings is no
    younger than the war, a brick of silicate no older."""
    if age == 0:
        return {'modern': 'plaster', 'modernwood': 'cottage', 'silicate': 'plaster', 'element': 'block'}.get(k, k)
    if age == 1:
        return {'timber': pick({'plaster': 50, 'silicate': 30, 'cottage': 20}, r * 7.3 % 1), 'stonetimber': 'plaster', 'classic': 'plaster', 'modern': 'silicate', 'modernwood': 'plaster'}.get(k, k)
    if age == 2:
        return pick({'silicate': 38, 'plaster': 40, 'redbrick': 22}, r * 7.3 % 1) if k in ('timber', 'stonetimber', 'cottage', 'classic') else 'plaster' if k == 'modernwood' else k
    return k


def tartu_rule(h, read, e, A, r):
    """Tartu past its centre and Karlova, a house no photograph shows: like the read ones of its height round it (a street is of
    one age: Supilinn's timber, Tammelinn's and Tahtvere's plaster villas, Annelinn's elements), else by its size."""
    use, lv = h['use'], h['levels'] or 0
    if use in ('garage', 'garages', 'shed', 'greenhouse', 'roof', 'carport', 'hut', 'allotment_house', 'farm_auxiliary') or A < 45 or (h['tyyp'] == '20' and A < 130 and e < 4.4):
        return 'shed'
    if h['tyyp'] == '20' and (A > 260 or e > 6) or use in ('industrial', 'warehouse', 'hangar', 'service', 'storage_tank', 'slurry_tank', 'silo', 'cowshed'):
        return 'hall'
    if h['tyyp'] == '20':
        return 'shed'
    if use in ('retail', 'supermarket', 'commercial') and A > 500:
        return 'modern' if e > 5.5 or r < 0.5 else 'hall'
    near = [q for d, q in sorted(((h['c'].distance(q['c']), q) for q in read if abs(q['eaves'] - e) < max(1.6, e * 0.25) and q['look']['kind'] not in ('hall', 'office', 'shed')), key=lambda v: v[0])[:6] if d < 340]
    k = of_its_time(near[int(r * len(near))]['look']['kind'], h['age'], r) if near else None
    if e < 4.7:
        if k in ('cottage', 'plaster', 'silicate', 'redbrick', 'modern', 'modernwood'):
            return k
        row = (('cottage', 0.24), ('plaster', 0.5), ('silicate', 0.72), ('modern', 0.88), ('modernwood', 1))
    elif e < 9.4:
        if A > 700:
            return k if k in ('silicate', 'plaster', 'modern', 'redbrick', 'element', 'block') else 'silicate' if r < 0.4 else 'plaster' if r < 0.7 else 'modern'
        if k:
            return k
        # (a two-storey timber house with its carved casings is the old suburbs' alone, where photographs show them)
        row = (('plaster', 0.6), ('silicate', 0.84), ('cottage', 0.92), ('modern', 1))
    else:
        if k and k not in ('cottage', 'shed', 'timber'):
            return k
        if A < 260:
            return 'plaster' if r < 0.5 else 'modern'
        row = (('element', 0.75), ('silicate', 1)) if lv >= 5 or e > 13.5 else (('silicate', 0.5), ('block', 0.75), ('modern', 1))
    return of_its_time(next(k for k, p in row if r < p or p == 1), h['age'], r)


# the parts of Tallinn by what most of their houses are (tools/tln/asum.json has their bounds; the villages round the city are 'new')
PARTS = {'old': 'Vanalinn', 'centre': 'Südalinn Maakri Sadama Kompassi Sibulaküla Tõnismäe',
         'wood': 'Kalamaja Pelgulinn Kelmiküla Kassisaba Karjamaa Kopli Sitsi Kadriorg Raua Keldrimäe Juhkentali Tatari Uus_Maailm Veerenni Kitseküla Torupilli Luite',
         'garden': 'Nõmme Hiiu Kivimäe Pääsküla Rahumäe Vana-Mustamäe Männiku Liiva Raudalu Laagri',
         'panel': 'Mustamäe Sääse Siili Väike-Õismäe Astangu Pae Laagna Katleri Kuristiku Mustakivi Priisle Seli Tondiraba Uuslinn Paevälja Loopealse Sikupilli Pelguranna',
         'works': 'Ülemiste Ülemistejärve Sõjamäe Väo Mustjõe Kadaka Järve Tondi Paljassaare Mäeküla'}
PART = {n.replace('_', ' '): k for k, v in PARTS.items() for n in v.split()}
# in each: what a house no photograph has shown yet is, by its height (one storey; two or three; more), as shares that add up
MIX = {'old': ('classic 55 plaster 45', 'classic 60 plaster 40', 'classic 70 plaster 30'),
       'centre': ('plaster 60 modern 40', 'classic 35 plaster 40 modern 25', 'plaster 30 classic 20 block 15 modern 35'),
       'wood': ('cottage 68 plaster 20 silicate 12', 'timber 62 stonetimber 9 plaster 17 modern 12', 'plaster 34 block 24 modern 27 silicate 15'),
       'garden': ('cottage 50 plaster 28 silicate 8 modern 14', 'timber 32 plaster 38 silicate 8 modern 22', 'modern 60 silicate 40'),
       'panel': ('silicate 45 plaster 30 modern 25', 'silicate 55 plaster 20 modern 25', 'element 84 silicate 16'),
       'works': ('silicate 55 modern 45', 'silicate 50 modern 35 redbrick 15', 'silicate 45 modern 40 office 15'),
       'villa': ('plaster 40 silicate 18 cottage 17 modern 25', 'plaster 42 silicate 18 modern 30 modernwood 10', 'modern 62 silicate 38'),
       'new': ('modern 40 plaster 25 cottage 20 modernwood 15', 'modern 54 plaster 30 modernwood 16', 'modern 76 silicate 24')}


def tallinn_rule(h, e, A):
    """Tallinn's houses (CITY=tallinn): by what the open map says one is built of and used for, else by the part of the city it
    stands in. Flats side by side, and the houses of one row, take the same."""
    use, lv, part = h['use'], h['levels'] or 0, h['part']
    x, z = h['c'].x, h['c'].y
    flats = use in ('apartments', 'dormitory', 'residential', 'terrace', 'semidetached_house') or e > 9.4
    r = rnd('part', int(x // 130), int(z // 130)) if flats else rnd(h['id'])
    if use in ('garage', 'garages', 'shed', 'greenhouse', 'roof', 'carport', 'hut') or A < 45 or (h['tyyp'] == '20' and A < 130 and e < 4.4):
        return 'shed'
    m = h['tags'].get('building:material', '')
    if use in ('industrial', 'warehouse', 'hangar', 'storage_tank', 'livestock', 'stockoffice') or h['tyyp'] == '20' and A > 260 and use not in ('office', 'retail', 'commercial'):
        return 'redbrick' if m == 'brick' and part in ('wood', 'centre') else 'office' if m == 'glass' else 'hall'
    tall = lv >= 5 or e > 13.5
    if m == 'wood' and e < 13:
        return 'modernwood' if part == 'new' else 'cottage' if e < 4.7 else 'timber'
    if m == 'brick':
        return 'redbrick' if part in ('wood', 'centre', 'old') and e < 16 else 'silicate'
    if m == 'glass':
        return 'office'
    if m in ('concrete', 'cement_block'):
        return 'element' if tall else 'modern'
    if m == 'metal':
        return 'hall' if A > 200 else 'shed'
    if m in ('plaster', 'stone', 'limestone'):
        return 'classic' if part == 'old' or part == 'centre' and e > 6 else 'plaster' if e < 9.4 else 'block' if not tall or part != 'panel' else 'element'
    if use in ('church', 'chapel', 'cathedral'):
        return 'classic'
    if use in ('office', 'commercial', 'hotel', 'government') and (e > 12 or A > 900 and e > 7):
        return 'office'
    if use in ('retail', 'supermarket', 'commercial', 'sports_centre', 'sports_hall', 'parking') and A > 500:
        return 'modern' if e > 5.5 or r < 0.5 else 'hall'
    if use in ('school', 'kindergarten', 'hospital', 'university'):
        return 'classic' if part in ('old', 'centre') else 'silicate' if r < 0.55 else 'plaster'
    if e > 24 and part in ('centre', 'works'):
        return 'office'
    if A > 1400 and e < 9.4 and part not in ('old', 'wood'):
        return 'hall' if part in ('works', 'new') and r < 0.6 else 'modern'
    mix = MIX[part][0 if e < 4.7 else 1 if e < 9.4 else 2]
    if part == 'panel' and e > 9.4 and not tall:
        mix = 'silicate 45 modern 35 block 20'
    elif part not in ('panel', 'old', 'centre') and lv >= 5 and e > 13.5 and A < 1600:
        mix = 'element 45 modern 35 silicate 20'
    q = mix.split()
    r *= 100
    for k, share in zip(q[::2], q[1::2]):
        r -= int(share)
        if r < 0:
            return k
    return q[-2]


FILLERS = (1987, 1994, 1995, 2002)                # (years Tallinn's register presumes of whole quarters at once)


def usual(kind, c):
    """Whether a colour seen on one house of a kind may be given to its neighbours too: a silicate brick is pale, a block of flats no strong blue."""
    lum, sat = sum(c) / 3, (max(c) - min(c)) / max(1, max(c))
    if kind == 'silicate':
        return lum > 112 and sat < 0.3 and c[2] < c[0] * 1.06
    return kind == 'redbrick' or kind in WOOD or lum > 84 and sat < (0.34 if kind in ('element', 'block') else 0.45)


def tallinn_age(h):
    """When a house in Tallinn was built: the register's year; the one it presumes where the maps have an old house too; the maps' own word, but
    not in the old quarters, which their sheets draw as one block, and Nomme, whose villas under the pines they hardly draw at all."""
    age, y = h['age'], h['reg'][0] if h['reg'] else 0
    if y > 0 or age is None or age > 2:
        return age
    if y < 0 and -y not in FILLERS:
        return bisect.bisect_right((1950, 1981, 2004), -y)
    if h['part'] in ('old', 'centre', 'wood', 'garden'):
        return 0 if h['reg'] and any(s in w for s in ('puit', 'palk', 'laudis') for w in h['reg'][4]) else None
    return age


def tallinn_word(h):
    """The building register's row of a house, its finish as 4,500 houses the open map has the stuff of say it should be read (23 Dec 2026): the map's
    own word first; `krohv` and `puit` right for nine of ten; `keraamiline tellis` a plastered wall as often as a bare one, of flats more often."""
    reg, m, fin = h['reg'], h['tags'].get('building:material'), F.finishes(h['reg'][3])
    own = {'plaster': ('P', 'krohv'), 'wood': ('W', 'puit'), 'brick': ('B', 'keraamiline tellis')}.get(m)
    if own:
        return reg if own[0] in fin else [*reg[:3], [own[1]], *reg[4:]]
    c = h['seen']
    if fin != 'B' or h['young'] or h['tyyp'] == '20' or c and c[0] > c[1] * 1.3 and c[0] > c[2] * 1.35:
        return reg
    flats, timber = h['area'] > 330 or h['eaves'] > 7.5, any(q in w for q in ('puit', 'palk', 'laudis') for w in reg[4])
    lot = rnd('brick', int(h['c'].x // 130), int(h['c'].y // 130)) if flats else rnd(h['id'], 'brick')
    if lot < (0.34 if timber else 0.36 if flats else 0.53) and not (c and max(c) - min(c) > 0.24 * max(c)):
        return reg
    return [*reg[:3], ['puit' if lot > (0.62 if timber else 1 if flats else 0.91) else 'krohv'], *reg[4:]]


def of_its_size(h, k):
    """The kind of one of Tallinn's older houses once its size is looked at: a works hall, a school or a block is no wooden cottage, whatever its street is."""
    reg, e, A, age = h['reg'] or [0, 0, 0, [], []], h['eaves'], h['area'], h['age']
    if h['young'] or h['tyyp'] == '20' or h['tags'].get('building:material') or k == 'funkis':
        return k
    town = h.get('part') in ('old', 'centre', 'wood')
    timber = any(q in w for q in ('puit', 'palk', 'laudis') for w in reg[4]) and 'P' not in F.finishes(reg[3])
    high = e > (11 if k == 'cottage' or age in (1, 2) else 14.5 if timber else 12.5) and (A > 240 or reg[1] > 3)      # (a small one so high has a tree over it in the scan)
    if k in WOOD and (high or A > (1200 if timber and e < 11 else 650)):
        if A > 1500 and not reg[3] and h['use'] not in ('apartments', 'residential', 'school', 'kindergarten'):
            return 'hall'
        return 'classic' if age in (0, None) and town and e > 7 else 'block' if e > 11 else 'plaster'
    if k == 'cottage' and age in (1, 2) and e > 7.5 and A > 350:
        return 'plaster'
    if k == 'classic' and age in (1, 2) and reg[0] > 1945:
        return 'block'
    if k == 'silicate' and age in (0, None) and town and not any('silika' in w or 'sillika' in w for w in reg[3]):
        return 'classic' if e > 6 else 'plaster'
    if k == 'hall' and h['use'] in ('apartments', 'residential') and reg[1] > 3:
        return 'block'
    return k


def tower(h, e):
    """A new house in Tallinn that is no plain modern box: an office tower, a glass or a metal one (tallinn_rule has them)."""
    use, m = h['use'], h['tags'].get('building:material', '')
    return m in ('glass', 'metal') or e > 12 and use in ('office', 'commercial', 'hotel', 'government') or e > 24 and use not in ('apartments', 'residential', 'dormitory')


def footprint(P, K):
    t = P[K == 1]
    if not len(t):
        return None
    g = [Polygon(q[:, [0, 2]]) for q in t]
    g = [q for q in g if q.is_valid and q.area > 0.01]
    return unary_union([q.buffer(0.02, join_style=2) for q in g]) if g else None


def rnd(*a):
    return (zlib.crc32(repr(a).encode()) & 0xffffff) / 0x1000000


class Roof:
    """A house's roof triangles, asked for the plane over a point."""
    def __init__(self, P, N, K):
        self.P = P[K == 1]
        self.A, self.B, self.C = self.P[:, 0], self.P[:, 1], self.P[:, 2]
        n = np.cross(self.B - self.A, self.C - self.A)
        n[n[:, 1] < 0] *= -1
        self.ok = n[:, 1] > 1e-6
        l = np.linalg.norm(n, axis=1)
        self.n = n / np.where(l < 1e-9, 1, l)[:, None]

    def at(self, x, z, y=None, slack=0.02):
        """(height, normal) of the roof there: nearest to y, or the highest."""
        if not len(self.P):
            return None
        A, B, C = self.A[:, [0, 2]], self.B[:, [0, 2]], self.C[:, [0, 2]]
        p = np.array([x, z])
        c = lambda a, b: (b[:, 0] - a[:, 0]) * (p[1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (p[0] - a[:, 0])
        q = np.stack([c(A, B), c(B, C), c(C, A)], 1)
        i = np.flatnonzero(self.ok & (((q >= -slack).all(1)) | ((q <= slack).all(1))))
        if not len(i):
            return None
        h = self.A[i, 1] - ((x - self.A[i, 0]) * self.n[i, 0] + (z - self.A[i, 2]) * self.n[i, 2]) / self.n[i, 1]
        j = np.abs(h - y).argmin() if y is not None else h.argmax()
        return float(h[j]), self.n[i[j]]


def odd_walls(s, a, e, used):
    """The upright walls that begin on a roof: a dormer's front (it gets windows) or a storey set back."""
    P = s['P'][a:e].reshape(-1, 3, 3)
    N = s['N'][a:e][::3]
    K = s['K'][a:e][::3]
    left = [t for t in np.flatnonzero((K != 1) & (np.abs(N[:, 1]) < 0.12)) if not used[t]]
    out = []
    while left:
        t0 = left.pop(0)
        g = [t0]
        n = np.array([N[t0, 0], N[t0, 2]])
        n /= np.hypot(*n) or 1
        d = float(P[t0, 0, 0] * n[0] + P[t0, 0, 2] * n[1])
        grown = True
        while grown:
            grown = False
            for t in list(left):
                m = np.array([N[t, 0], N[t, 2]])
                m /= np.hypot(*m) or 1
                if m @ n < 0.995 or abs(float(P[t, 0, 0] * n[0] + P[t, 0, 2] * n[1]) - d) > 0.12:
                    continue
                if min(np.abs(P[t][:, None] - P[u][None]).sum(2).min() for u in g) < 0.15:
                    g.append(t)
                    left.remove(t)
                    grown = True
        T = P[g]
        u = np.array([n[1], -n[0]])
        q = T.reshape(-1, 3)[:, [0, 2]] @ u
        L = float(q.max() - q.min())
        if L < 0.8 or L > 60:
            continue
        o = T.reshape(-1, 3)[q.argmin()][[0, 2]]
        sy = np.stack([T[:, :, [0, 2]] @ u - q.min(), T[:, :, 1]], 2)
        try:
            seg = W.line_of(sy, L)
        except Exception:
            continue
        if not seg or any(min(v[2], v[3]) < -1e8 for v in seg):
            continue
        foot, low = min(v[4] for v in seg), max(v[4] for v in seg)
        tops = [(seg[0][0], seg[0][2])] + [(v[1], v[3]) for v in seg]
        jump = max([abs(a2[3] - b2[2]) for a2, b2 in zip(seg[:-1], seg[1:])] + [0])
        hi = max(p[1] for p in tops)
        if jump > 0.35 or low - foot > 0.6 or hi - foot < 0.9:
            continue
        out.append(dict(x=float(o[0]), z=float(o[1]), ux=float(u[0]), uz=float(u[1]), nx=float(n[0]), nz=float(n[1]), L=L, foot=foot, pts=W.simplify(tops), t=g, odd=True))
    return out


def stitched(ws):
    """Each wall moved in to its own deepest corner (`behind`) and then drawn on to where its neighbour stands: moved one by one, two walls of a house no
    longer met, and the sky showed as a bright line down the corner. Where they run on in one line a narrow wall closes the step. (Riga's alone.)"""
    for w in ws:
        back = max(0.0, w.get('behind', 0) - 0.03)
        w['behind'], w['was'] = 0.0, (w['x'], w['z'], w['x'] + w['ux'] * w['L'], w['z'] + w['uz'] * w['L'])
        w['x'] -= w['nx'] * back
        w['z'] -= w['nz'] * back
    more = []
    for w in ws:
        ex, ez = w['was'][2:]
        v = w.get('p1') or min((o for o in ws if o is not w and min(o['pts'][0][1], w['pts'][-1][1]) - max(o['foot'], w['foot']) > 0.4), key=lambda o: math.hypot(o['was'][0] - ex, o['was'][1] - ez), default=None)
        if v is None or math.hypot(v['was'][0] - ex, v['was'][1] - ez) > 0.4:
            continue
        ex, ez = w['x'] + w['ux'] * w['L'], w['z'] + w['uz'] * w['L']
        turn = w['ux'] * v['uz'] - w['uz'] * v['ux']
        if abs(turn) > 0.25:
            dx, dz = v['x'] - ex, v['z'] - ez
            t, b = (dx * v['uz'] - dz * v['ux']) / turn, (dx * w['uz'] - dz * w['ux']) / turn       # (how far along each to where the two lines cross)
            if abs(t) < 0.7 and abs(b) < 0.7 and w['L'] + t > 0.2 and v['L'] - b > 0.2:
                w['L'] += t
                w['pts'] = [q for q in w['pts'][:-1] if q[0] < w['L'] - 0.02] + [(w['L'], w['pts'][-1][1])]
                v['x'], v['z'], v['L'] = v['x'] + v['ux'] * b, v['z'] + v['uz'] * b, v['L'] - b
                v['pts'] = [(0.0, v['pts'][0][1])] + [(q[0] - b, q[1]) for q in v['pts'][1:] if q[0] - b > 0.02]
                continue
        g = math.hypot(v['x'] - ex, v['z'] - ez)
        if g < 0.05 and v['L'] > 1:                 # (some centimetres: it starts where the other one ends)
            fx, fz = v['x'] + v['ux'] * v['L'] - ex, v['z'] + v['uz'] * v['L'] - ez
            l = math.hypot(fx, fz)
            v['pts'] = [(q[0] * l / v['L'], q[1]) for q in v['pts']]
            v['x'], v['z'], v['L'], v['ux'], v['uz'], v['nx'], v['nz'] = ex, ez, l, fx / l, fz / l, -fz / l, fx / l
        elif 1e-6 < g < 0.8:
            ux, uz, y = (v['x'] - ex) / g, (v['z'] - ez) / g, min(w['pts'][-1][1], v['pts'][0][1])
            if y - w['foot'] > 0.5:
                more.append(dict(x=ex, z=ez, ux=ux, uz=uz, nx=-uz, nz=ux, L=g, foot=min(w['foot'], v['foot']), pts=[(0.0, y), (g, y)], p0=w, p1=v, behind=0.0, odd=w.get('odd', False)))
    ws += more


def corners(ws):
    """Which walls meet: for each wall the one that ends where it begins and the one that begins where it ends."""
    ends = {}
    for i, w in enumerate(ws):
        w['p0'], w['p1'] = None, None
        ends[i] = ((w['x'], w['z']), (w['x'] + w['ux'] * w['L'], w['z'] + w['uz'] * w['L']))
    for i, w in enumerate(ws):
        for j, v in enumerate(ws):
            if i == j:
                continue
            if math.dist(ends[i][0], ends[j][1]) < 0.16:
                w['p0'] = v
            if math.dist(ends[i][1], ends[j][0]) < 0.16:
                w['p1'] = v


def build(key, looks, near, etak, osm, shops, streets, table, painted, laid):
    s = W.load(key)
    cut = {}
    H = []
    for a, e in W.houses(s):
        P = s['P'][a:e].reshape(-1, 3, 3)
        K = s['K'][a:e][::3]
        ws, used = W.walls_of(s, a, e)
        fp = footprint(P, K)
        if not ws or fp is None or fp.area < 6:
            continue
        # (carports and canopies on posts, tools/bake/buildings.py: as they are)
        c0 = s['C'][a:e]
        if (((c0 == [70, 70, 74]).all(1)) | ((c0 == [60, 60, 64]).all(1))).mean() > 0.3:
            continue
        H.append(dict(a=a, e=e, P=P, K=K, ws=ws, used=used, fp=fp, lap=not W.frame.LAP_HOUSES and W.by_lap(ws) or HELSINKI and W.frame.kept(fp.centroid.x, fp.centroid.y), base=s['B'][a] * 0.01))
    # (Tartu's first eleven squares by the rule they were first made by, so they stay as they were looked at)
    wide = WHOLE or not TALLINN and key not in W.frame.FIRST
    all_fp = near['fp']
    tree = near['tree']
    for h in H:
        fp = h['fp']
        h['c'] = fp.centroid
        h['area'] = fp.area
        ya = np.concatenate([[p[1] for p in w['pts']] for w in h['ws']])
        h['id'] = (key, int(h['c'].x), int(h['c'].y))
        h['roof'] = Roof(h['P'], None, h['K'])
        g = np.concatenate([W.ground(s, w['x'] + w['ux'] * np.linspace(0, w['L'], 5) + w['nx'] * 0.6, w['z'] + w['uz'] * np.linspace(0, w['L'], 5) + w['nz'] * 0.6) for w in h['ws']])
        lw = np.repeat([w['L'] for w in h['ws']], 5)
        o = np.argsort(g)
        cum = np.cumsum(lw[o]) / lw.sum()
        h['gr'] = float(g[o][np.searchsorted(cum, 0.72)])
        ev = np.array([W.eaves_of(w) for w in h['ws']])
        ln = np.array([w['L'] for w in h['ws']])
        o = np.argsort(ev)
        h['eaves'] = float(ev[o][np.searchsorted(np.cumsum(ln[o]), ln.sum() * 0.5)]) - h['gr']
        h['top'] = float(h['P'][:, :, 1].max()) - h['gr']
        rc = s['C'][h['a']:h['e']][np.repeat(h['K'], 3) == 1]
        h['roofrgb'] = [int(v) for v in np.median(rc, 0)]
        # what the register and the open map say of it
        h['tyyp'], h['adr'], h['levels'], h['use'], h['tags'], h['age'], h['reg'] = None, '', None, '', {}, None, None
        if TALLINN:
            h['part'], h['place'] = next((near['parts']['kind'][i] for i in near['parts']['tree'].query(h['c']) if near['parts']['geo'][i].contains(h['c'])), ('villa', None))
        mine = [i for i in etak['tree'].query(h['c'].buffer(0.5)) if etak['geo'][i].intersects(h['c'])]
        if not mine:                               # (two houses the laser took for one, its middle in the gap between them)
            c = [(etak['geo'][i].intersection(fp).area, i) for i in etak['tree'].query(fp) if etak['geo'][i].intersects(fp)]
            mine = [i for a, i in sorted(c)[-1:] if a > fp.area * 0.2]
        for i in mine:
            h['tyyp'], h['adr'] = etak['rows'][i].get('tyyp'), etak['rows'][i].get('ads_lahiaa') or ''
            h['age'] = near['ages'].get(etak['rows'][i].get('etak_id'))
            h['reg'] = near['reg'].get(str(etak['rows'][i].get('ehr_gid')).split('-')[0])
            if h['reg'] and h['reg'][0] > 0:   # (the register's year before the maps', where a house drawn anew looks new)
                h['age'] = bisect.bisect_right((1950, 1981, 2004, 2010), h['reg'][0])
            h['levels'] = h['reg'] and h['reg'][1] or None
            if HELSINKI:
                q = h['q'] = etak['rows'][i]
                h['reg'], h['levels'] = [q['year'], q['n'], 0, HL.WORDS.get(q['mat'], []), [], q.get('roof', [])], q['n'] or None
                h['age'] = bisect.bisect_right((1950, 1981, 2004, 2010), q['year']) if q['year'] else None
        if TALLINN:
            h['age'] = tallinn_age(h)
        for i in osm['tree'].query(h['c'].buffer(0.5)):
            if osm['geo'][i].intersects(h['c']):
                t = h['tags'] = osm['tags'][i]
                h['use'] = t.get('building', '')
                try:
                    h['levels'] = int(float(t['building:levels']))
                except (KeyError, ValueError):
                    pass
    young = lambda h: h['age'] is not None and (h['age'] > 2 or h['age'] == 2 and (plan_of(h, near['plans']) or (0, 0))[1])
    # the houses read off photographs, by their front's middle
    n_read = n_wrong = n_anew = 0
    for h in H:
        h['seen'] = near['seen'].get((key, int(round(h['base'] * 100))), [])
        h['seen'] = next((rgb for x, z, rgb in h['seen'] if h['c'].distance(Point(x, z)) < 4), None)
        h['paint'] = next((q for x, z, *q in near['paint'].get((key, int(round(h['base'] * 100))), []) if math.hypot(x - h['c'].x, z - h['c'].y) < 6), None)
        if TALLINN:
            q = h['P'][:, :, [0, 2]].reshape(-1, 2)
            mx, mz = (q.min(0) + q.max(0)) / 2
            h['seen'] = h['seen'] or next((rgb for x, z, rgb in near['read'].get((int(mx // 20), int(mz // 20)), []) if math.hypot(x - mx, z - mz) < 1.5), None)
        if RIGA:                                   # (by its place alone: its base moves by some centimetres with each new bake of the ground)
            q = h['P'][:, :, [0, 2]].reshape(-1, 2)
            mx, mz = (q.min(0) + q.max(0)) / 2
            h['seen'] = min(((math.hypot(x - mx, z - mz), rgb) for i in (-1, 0, 1) for j in (-1, 0, 1) for x, z, rgb in near['seen'].get((int(mx // 8) + i, int(mz // 8) + j), ())), default=(9, None), key=lambda a: a[0])
            h['seen'] = h['seen'][1] if h['seen'][0] < 2.5 else None
        if TALLINN and h['paint'] and not young(h) and in_the_shade(h['paint'][0]):
            h['paint'] = None
        if h['paint'] and h['paint'][1] > 0.55:
            # (Tallinn's street and air photographs are each half right: the middle of both was nearest to what the eye saw)
            h['paint'][0] = [(a + b) // 2 for a, b in zip(h['paint'][0], in_the_sun(h['seen']))] if TALLINN and h['seen'] else h['paint'][0]
            h['seen'] = h['paint'][0]
    alike([h for h in H if TALLINN and young(h) and h['tyyp'] != '20'])
    for l in looks.get(key, []):
        best, bh = 2.2, None
        for h in H:
            for w in h['ws']:
                d = math.hypot(w['x'] + w['ux'] * w['L'] / 2 - l['x'], w['z'] + w['uz'] * w['L'] / 2 - l['z'])
                if d < best:
                    best, bh = d, h
        if bh is None and RIGA:                     # (a front cut in several walls there: the one the point lies on)
            best = 1.6
            for h in H:
                for w in h['ws']:
                    t = min(max((l['x'] - w['x']) * w['ux'] + (l['z'] - w['z']) * w['uz'], 0), w['L'])
                    d = math.hypot(w['x'] + w['ux'] * t - l['x'], w['z'] + w['uz'] * t - l['z'])
                    if d < best:
                        best, bh = d, h
        if bh is None:
            print('   nobody at', key, l['x'], l['z'])
            continue
        if 'look' not in bh:
            n_read += 1
        bh['look'] = l
    for h in H:
        if 'look' in h and h['paint'] and not W.frame.TOWN:      # (an attached town's were each looked up by eye at their own number)
            now = beside_air(h['look'], h['paint'], h['reg'])
            n_wrong += now is None
            n_anew += now is not None and now is not h['look']
            h['look'] = now
            if now is None:
                del h['look']
        # (read by eye as boards or plaster, but newer than the kinds those words draw, with their old windows and casings: its own colour on a new house)
        l = h.get('look')
        if (WHOLE or TALLINN) and l and young(h) and l['kind'] in ('timber', 'cottage', 'stonetimber', 'modernwood', 'plaster', 'modern'):
            k = new_house(h, near['plans'], h['eaves'], h['area'], rnd(h['id']))
            if k in ('funkis', 'modernwood'):
                h['look'], h['wood'] = dict(l, kind='funkis'), l['kind'] in WOOD
    # the ones painted by hand: what the paint is, for the sides it leaves
    n_paint = 0
    for l in painted.get(key, []):
        c = [(math.hypot(h['c'].x - l['x'], h['c'].y - l['z']), i) for i, h in enumerate(H) if abs(h['base'] * 100 - l['base']) < 1.5]
        d, i = min(c, default=(99, 0))
        if d > l['r'] + 6:
            continue
        # (drawn stroke by stroke: a new building of its own, the paint says no colour for it)
        if l['wall'] is None:
            if 'look' not in H[i]:
                H[i]['look'] = dict(x=l['x'], z=l['z'], kind='modern', n=None, wall=[120, 116, 112])
            continue
        h = H[i]
        old = h.get('look', {})
        q = dict(x=l['x'], z=l['z'], kind=l['kind'], wall=l['wall'], n=l['n'] or old.get('n'), hand=True)
        # (two storeys of plaster and a flat roof are not a tenement: the photograph's own word stands where it is of the same stuff)
        if old and (old['kind'] in WOOD) == (l['kind'] in WOOD) and (old['kind'] == 'redbrick') == (l['kind'] == 'redbrick'):
            q['kind'] = old['kind']
        elif l['kind'] == 'plaster' and h['eaves'] > 9.6:
            q['kind'] = 'block'
        if young(h) and q['kind'] in ('timber', 'stonetimber', 'cottage'):
            q['kind'] = 'modernwood'
        for k in 'tg':
            if l[k]:
                q[k] = l[k]
        for k in 'rd':
            if k in old:
                q[k] = old[k]
        h['look'] = q
        n_paint += 1
    pool = {}
    read = [h for h in H if 'look' in h]
    for sk, sq in looks.items():
        for l in [q for q in sq if q['wall']] if wide or TALLINN or sk in W.frame.FIRST else ():
            pool.setdefault(l['kind'], []).append(l)

    def shown(h):
        """What the slanted air photographs say of a house (slant.json.gz)."""
        return next((q for q in near['slant'].get((key, int(round(h['base'] * 100))), []) if math.hypot(q['x'] - h['c'].x, q['z'] - h['c'].y) < 6), None)

    own_town = WHOLE and near['slant']             # (Pärnu and Rapla, once their slanted photographs are read)
    if own_town or TALLINN:
        # (what was sampled off a street photograph is a wall in any light, a tree's shade as often: of 264 of Rapla's houses with both, the
        # street's grey was the air photograph's white. The air photograph comes first, and a grey street colour is taken as the wall in the sun)
        for h in H:
            c = h['seen']
            if c and h['paint'] and c is h['paint'][0]:      # (off some four air photographs, its strength given back: it stays)
                continue
            if c and F.out_of_shade((shown(h) or {}).get('wall')):
                h['seen'] = None
            elif c and TALLINN:
                h['seen'] = in_the_sun(c)
            elif c and WHOLE and max(c) < 214 and max(c) - min(c) < 40:
                h['seen'] = [int(v * 214 / max(c)) for v in c]

    def rule(h):
        """A house no photograph shows: what the plans and its neighbours say, then the building register's own word."""
        h['air'], h['young'] = shown(h), young(h)
        if HELSINKI:
            return HL.kind(h.get('q') or HL.NOBODY, h['eaves'], h['area'], h['top'] - h['eaves'] < 1.1, lambda *q: rnd(h['id'], *q), h['seen'])
        by = [q for d, q in sorted(((h['c'].distance(q['c']), q) for q in read if q is not h), key=lambda v: v[0])[:8] if d < 200] if h['reg'] and h['age'] == 0 else []
        h['timbered'] = len(by) > 3 and sum(q['look']['kind'] in WOOD for q in by) > 0.86 * len(by)
        if TALLINN and h['reg']:
            h['reg'] = tallinn_word(h)
        k = guess(h)
        was = 'modernwood' if k == 'funkis' and h.get('wood') else k
        now = registered(h, h['eaves'], h['area'], was)
        if TALLINN:
            now = of_its_size(h, now)
        if now == was:
            return k
        count['by the register'] = count.get('by the register', 0) + 1
        h['wood'] = h['young'] and now == 'modernwood'
        return 'funkis' if h['wood'] else now

    def guess(h):
        """Like its neighbours of about its height; a new one as the plan of its street asks."""
        e, A, r = h['eaves'], h['area'], rnd(h.get('like', h['id']))
        if young(h) and not (TALLINN and tower(h, e)):
            k = new_house(h, near['plans'], e, A, r)
            # (its plain neighbours' windows and porch are no flat roofed box's, nor one's whose own windows a photograph showed)
            if k == 'plaster' and (h['top'] - e < 1.1 or sum(bool(q[2]) for q in (shown(h) or {}).get('w', [])) > 1):
                k = 'funkis'
                count['made modern'] = count.get('made modern', 0) + 1
            if k:
                h['wood'] = k == 'modernwood'
                return 'funkis' if h['wood'] else k
        if WHOLE:
            return of_its_time(town_rule(h, read, e, A, r), h['age'], r)
        if TALLINN:
            k, c = tallinn_rule(h, e, A), h['seen']
            if h['age'] is not None and h['age'] > 2:
                k = {'silicate': 'modern', 'element': 'modern', 'block': 'modern', 'classic': 'modern', 'timber': 'modernwood', 'stonetimber': 'modernwood', 'cottage': 'modernwood'}.get(k, k)
            elif not h['tags'].get('building:material') and h['age'] is not None:
                k = of_its_time(k, h['age'], r)
            red = c and c[0] > c[1] * 1.3 and c[0] > c[2] * 1.35
            # (what the photograph saw of a brick wall says which brick)
            return 'redbrick' if red and k == 'silicate' else 'silicate' if c and not red and k == 'redbrick' else k
        if wide:
            return tartu_rule(h, read, e, A, r)
        if h['use'] in ('garage', 'garages', 'shed', 'greenhouse', 'roof') or A < 45 or (h['tyyp'] == '20' and A < 130 and e < 4.4):
            return 'shed'
        if h['tyyp'] == '20' and A > 260 or h['use'] in ('industrial', 'warehouse'):
            return 'hall'
        c = [(h['c'].distance(q['c']), q) for q in read if abs(q['eaves'] - e) < max(1.6, e * 0.25) and q['look']['kind'] not in ('hall', 'office', 'shed')]
        c = sorted(c, key=lambda v: v[0])[:5]
        c = [q for d, q in c if d < 260]
        if e < 4.7:
            k = c[int(r * len(c))]['look']['kind'] if c else 'cottage'
            return k if k in ('cottage', 'plaster', 'silicate', 'redbrick', 'classic') else 'cottage'
        if e < 9.4:
            if A > 700:
                return 'silicate' if r < 0.5 else 'plaster'
            k = c[int(r * len(c))]['look']['kind'] if c else ('timber' if r < 0.7 else 'plaster')
            return k
        k = c[int(r * len(c))]['look']['kind'] if c else 'block'
        return k if k not in ('cottage', 'shed') else 'block'

    count = dict(read=n_read, painted=n_paint, **{k: n for k, n in (('another house in the photograph', n_wrong), ('its paint off the air', n_anew)) if n})
    if TALLINN:                                    # (the colours read off photographs, by kind: a house none has shown takes one of those round it)
        for h in H:
            h['kind'] = h['look']['kind'] if 'look' in h else rule(h)
            # (a wall photographed in the shade is blue; white brick seen dark is no colour of its own)
            if h['seen'] and h['kind'] not in WOOD:
                h['seen'] = F.out_of_shade(h['seen'])
                if h['kind'] == 'silicate':
                    h['seen'] = [int(v * max(1, 540 / sum(h['seen']))) for v in h['seen']] if usual('silicate', h['seen'] or [0, 0, 0]) else None
            if h['seen'] and h['kind'] != 'shed' and usual(h['kind'], h['seen']):
                pool.setdefault(h['kind'], []).append(dict(x=h['c'].x, z=h['c'].y, wall=h['seen'], kind=h['kind']))
    tri = np.zeros(s['nv'] // 3, np.uint8)
    hs, wl8, wl16, pts, eav, chim, plates = [], [], [], [], [], [], []
    facets, facet8 = [], []                        # (Riga's: what stands out of its tenements' fronts)
    for h in H:
        if h['lap']:
            continue
        # (a hall that reaches further out of its square, or is longer, than the file's figures: as it was)
        if max(max(abs(w['x'] - s['x0'] - 320), abs(w['z'] - s['z0'] - 320)) for w in h['ws']) > 400 or max(w['L'] for w in h['ws']) > 320:
            count['too long'] = count.get('too long', 0) + 1
            continue
        corners(h['ws'])
        if RIGA:
            stitched(h['ws'])
        others = [(all_fp[i], *near['tops'][i]) for i in tree.query(h['fp'].buffer(24)) if all_fp[i].intersection(h['fp']).area < 0.6 * all_fp[i].area]
        front = []
        for w in h['ws']:
            mx, mz = w['x'] + w['ux'] * w['L'] / 2, w['z'] + w['uz'] * w['L'] / 2
            probe = LineString([(mx + w['nx'] * 0.4, mz + w['nz'] * 0.4), (mx + w['nx'] * 26, mz + w['nz'] * 26)])
            # (what hides the wall: no roof on posts before it, no garage half as high. A row of houses with a carport before each had no windows)
            up = w['foot'] + 0.6 * (W.eaves_of(w) - w['foot'])
            solid = [o for o, top, bare in others if not bare and top > up]
            gap = min([Point(mx, mz).distance(probe.intersection(o)) for o in solid if probe.intersects(o)] + [99])
            # a neighbour right against it, all along?
            close = [any(o.distance(Point(w['x'] + w['ux'] * w['L'] * f + w['nx'] * 0.7, w['z'] + w['uz'] * w['L'] * f + w['nz'] * 0.7)) < 0.25 for o in solid) for f in (0.15, 0.5, 0.85)]
            w['party'] = sum(close) >= 2
            d = 99
            for i in streets['tree'].query(probe):
                x = probe.intersection(streets['geo'][i])
                if not x.is_empty and abs(np.dot([w['ux'], w['uz']], streets['dir'](i, x.centroid))) > 0.5:
                    d = min(d, Point(mx, mz).distance(x) - streets['w'][i] / 2)
            w['street'] = d if d < 21 and d < gap else 99
            w['gap'] = gap
            if w['street'] < 99 and not w['party']:
                front.append(w)
        front.sort(key=lambda w: (w['street'] > 9, -w['L']))
        if not front:
            front = sorted([w for w in h['ws'] if not w['party']], key=lambda w: -w['L'])[:1]
        # the floor line: by the ground along its fronts (a street that falls leaves a high foot at its lower end)
        if front:
            fg, fw = [], []
            for w in front:
                u = np.linspace(0.05, 0.95, 6) * w['L']
                fg.append(W.ground(s, w['x'] + w['ux'] * u + w['nx'] * 1.2, w['z'] + w['uz'] * u + w['nz'] * 1.2))
                fw.append(np.full(6, w['L'] * (3 if w is front[0] else 1)))
            fg, fw = np.concatenate(fg), np.concatenate(fw)
            o = np.argsort(fg)
            g1 = float(fg[o][np.searchsorted(np.cumsum(fw[o]) / fw.sum(), 0.66)])
            if g1 > h['base'] - 6 and h['eaves'] + h['gr'] - g1 > 2.4:
                h['eaves'] += h['gr'] - g1
                h['top'] += h['gr'] - g1
                h['gr'] = g1
        l = h.get('look')
        kind = l['kind'] if l else h['kind'] if TALLINN else rule(h)
        count[kind] = count.get(kind, 0) + 1
        st, pl0, pl1, eo, rk, pitch = SPEC[kind]
        r = lambda *q: rnd(h.get('like', h['id']) if kind == 'funkis' else h['id'], *q)
        air = shown(h)
        if kind == 'funkis':
            said = [] if WHOLE and l else (h['reg'] or [0] * 4)[3]      # (the eye has said it already)
            seen = dict(wall=(l or {}).get('wall') or AS_SEEN and (h['paint'] or [None])[0] or F.out_of_shade((air or {}).get('wall')) or TALLINN and h['seen'] or (h['paint'] or [None])[0], second=(air or {}).get('second'), said=said)
            wall, m1, second, m2, frame = F.colours(seen, lambda q: r('c', q), h.get('wood'), h['eaves'] > 7.5 or h['area'] > 330)
            if WHOLE and m1 in (F.PLASTER, F.BRICK) and not F.finishes(said) and (h.get('wood') or finish(h['reg']) == 'wood'):      # (light or brick-brown paint on boards, by the eye, the street's plan or its frame of wood)
                m1 = F.LAID if r('laid') < 0.6 else F.BOARDS
            l = dict(l or {}, n=l and l.get('n'), wall=wall, t=(l or {}).get('t') or frame)
        elif not l or not l['wall']:               # (nobody has looked at it, or its colour could not be seen)
            n_ = l and l['n'] or HELSINKI and h['levels'] or None
            src = pool.get(kind) or [dict(wall=[176, 160, 140])]
            if HELSINKI:
                src = [dict(wall=HL.wall(h.get('q') or HL.NOBODY, kind, (h['c'].x, h['c'].y), lambda *q: rnd(('estate', int(h['c'].x // 130), int(h['c'].y // 130)) if kind in ('element', 'silicate') else h['id'], *q)))]
            elif wide:                               # (a colour of its own part of the town; the old photograph pass's own, where it saw the wall)
                src = sorted(src, key=lambda q: math.hypot(q['x'] - h['c'].x, q['z'] - h['c'].y))[:16] if 'x' in src[0] else [dict(wall=c) for c in PLAIN.get(kind, PLAIN['plaster'])]
            elif TALLINN:                          # (and a few of the kind's own, where only a house or two was seen)
                src = sorted((q for q in pool.get(kind, []) if math.hypot(q['x'] - h['c'].x, q['z'] - h['c'].y) < 910), key=lambda q: math.hypot(q['x'] - h['c'].x, q['z'] - h['c'].y))[:12]
                src = src + [dict(wall=c) for c in PLAIN.get(kind, PLAIN['plaster'])[:max(0, 4 - len(src))]]
            # (the flats of one estate are alike)
            l = dict(src[int((rnd('estate', int(h['c'].x // 130), int(h['c'].y // 130)) if TALLINN and kind in ('element', 'silicate') and h['eaves'] > 9 else r('col')) * len(src))])
            l.pop('d', None); l.pop('g', None); l.pop('r', None)
            if kind == 'shed' and not (air and air['wall'] and W.frame.CITY != 'tartu' and sum(air['wall']) > 180):
                l = dict(n=None, wall=[[107, 87, 71], [122, 101, 71], [88, 78, 68], [123, 58, 50], [140, 130, 116]][int(r('col') * 5)])
            elif HELSINKI:
                l['wall'] = HL.painted(h['seen'], kind, l['wall']) if RIGA else HL.street(h['seen'], kind) or l['wall']
            elif h['seen']:
                l['wall'] = h['seen']
            elif air and air['wall'] and (kind in ('plaster', 'modern') or W.frame.CITY != 'tartu' and sum(air['wall']) > 180):
                l['wall'] = air['wall'] if W.frame.CITY == 'tartu' else F.out_of_shade(air['wall']) or l['wall']
            if n_ or wide:                         # (another's storeys are not its own)
                l['n'] = n_
        if RIGA and kind == 'hall' and (h.get('q') or {}).get('open') and not l.get('hand'):      # (a roof on posts is nobody's plastered wall: pale steel, its posts and its underside; a station's canopy goes round it, src/world/fuel.js)
            l = dict(l, wall=[226, 228, 230], hand=1)
        # (the strongest paint a little calmer: the town is in pastel)
        lum = sum(l['wall']) / 3
        ch = max(l['wall']) - min(l['wall'])
        k = 0.84 * (1 if ch < 80 else (80 + (ch - 80) * 0.45) / ch)
        wall = l['wall'] if l.get('hand') else [int(v * k + (lum * 0.5 + 95) * 0.16 + lum * (0.84 - k)) for v in l['wall']]
        if wide and not WHOLE and kind in ('element', 'block', 'plaster', 'modern', 'hall', 'office') and wall[0] - wall[1] > 34:
            k, lum = 34 / (wall[0] - wall[1]), sum(wall) / 3 * 0.6 + 170 * 0.4      # (a big smooth wall in brick red or deep orange burns under the evening sun: a faded one)
            wall = [int(min(255, lum + (v - sum(wall) / 3) * k)) for v in wall]
        if WHOLE and kind != 'redbrick' and not l.get('hand') and h['eaves'] > 6:      # (a whole block of flats in one strong colour stands out of the town)
            hi_, lo_ = max(wall), min(wall)
            if hi_ - lo_ > 0.32 * hi_:
                wall = [min(255, int((hi_ - (hi_ - v) * (0.32 * hi_) / (hi_ - lo_)) * 1.1)) for v in wall]
        trim = l.get('t') or ([min(255, int(v + (236 - v) * 0.72)) for v in wall] if kind in ('timber', 'cottage', 'stonetimber', 'plaster', 'classic') else [min(255, int(v * 1.12 + 6)) for v in wall])
        # the air photograph's own colour of the roof, a little livened: what it says is grey stays grey
        roof = l.get('r') or [int(min(200, max(45, v))) for v in h['roofrgb']]
        rr, rg, rb = roof
        flat = h['top'] - h['eaves'] < 1.1
        red = rr > rg * 1.22 and rr > rb * 1.15
        rk_ = 0 if flat else (2 if red and (kind in ('classic', 'redbrick') or (kind in ('plaster', 'cottage', 'modern') and r('tile') < 0.55)) else 1 if red or kind in ('modern', 'modernwood', 'hall') or r('roof') < 0.62 else 3)
        said = next((n for n, q in ROOFING if any(s in w for s in q for w in (h['reg'] or [0] * 5 + [[]])[5])), 0)
        if said and not flat and not l.get('r') and not (said == 3 and red):      # (red sheets on the photograph are no grey eternit)
            rk_ = said
        plinth = pl0 + (pl1 - pl0) * r('pl')
        if h['id'] in shops and kind not in WOOD:
            plinth = 0.12
        plinth = l.get('p') or plinth
        y0 = h['gr'] + plinth
        nf = l.get('n') or h['levels'] or max(1, int((h['eaves'] - plinth) / st + (0.5 if kind != 'funkis' else 0.3)))
        nf = max(1, min(nf, max(1, int((h['eaves'] - plinth + 0.5) / 2.35))))
        if h['eaves'] - plinth > nf * st * 1.45:
            nf = max(nf, int((h['eaves'] - plinth) / st + 0.5))
        sh = max(2.3, (h['eaves'] - plinth) / nf)
        church = RIGA and HL.church(h.get('q'), kind, h['eaves'])
        if church:
            nf, sh, kind = 1, h['eaves'] - plinth, 'classic' if kind == 'plaster' else kind
        ground_ = l.get('g') or ([150, 146, 139] if kind not in ('modern', 'modernwood', 'office', 'hall') else [120, 122, 124])
        door = l.get('d')
        if not door:
            dc = [[122, 74, 44], [92, 58, 40], [70, 88, 74], [150, 110, 66], [128, 52, 46], [92, 104, 116], [186, 178, 160]]
            door = dc[int(r('door') * len(dc))]
        seed = int(r('seed') * 255)
        row = len(table)
        # (a gable of boards over plastered or brick walls, as the air photographs show it: its colour, calmed like the wall's, and that there is one)
        over = F.out_of_shade((air or {}).get('g')) if kind not in ('funkis', 'shed') and not flat else None
        if over:
            lum = sum(over) / 3
            over = [int(v * 0.84 + (lum * 0.5 + 95) * 0.16) for v in over]
            count['a gable of boards'] = count.get('a gable of boards', 0) + 1
        spare = bytes([*second, m2, *frame, m1]) + bytes(4) if kind == 'funkis' else bytes([*over, 1]) + bytes(8) if over else bytes(12)
        pieces = None
        if church:
            spare = spare[:4] + bytes([*(max(0, min(255, int(v))) for v in trim), 6 | (8 if kind == 'redbrick' or 1840 < h['q']['year'] < 1912 and r('arch') < 0.6 else 0)]) + bytes(4)
        elif RIGA and kind == 'classic':
            pieces, info = TM.compose(h, front, y0, sh, nf, W.eaves_of, r, l, (h['reg'] or [0])[0], math.hypot(h['c'].x - W.frame.OLD[0], h['c'].y - W.frame.OLD[1]) < W.frame.OLD[2], lambda w: max(1, min(90, int((w['L'] - 1.2) / pitch + 0.5))))
            spare = spare[:4] + bytes([*(max(0, min(255, int(v))) for v in info['second']), info['order']]) + bytes(4)
            for w in pieces.walls:
                count['pieces'] = count.get('pieces', 0) + 1
        table.append(bytes([*wall, KIND[kind], *trim, nf, *roof, rk_, *ground_, min(255, int(plinth * 50 + 0.5)), *door, seed]) + spare)
        me = len(hs)
        hs.append((h['a'] // 3, (h['e'] - h['a']) // 3, row, round(y0 * 100), round(h['base'] * 100), round((h['c'].x - s['x0']) * 20), round((h['c'].y - s['z0']) * 20)))
        K = h['K']
        code = np.where(K == 1, 1, np.where(h['used'], 2, 3)).astype(np.uint8)
        odd = odd_walls(s, h['a'], h['e'], h['used'])
        for w in odd:
            code[w['t']] = 2
        if RIGA:
            stitched(odd)
        if any(h['fp'].distance(Point(q[:2])) < 1 for q in STANDS):
            gone = [stood(q) for q in s['P'][h['a']:h['e']].reshape(-1, 3, 3)]
            code[gone] = 2
            wall_ = lambda w: np.array([(w['x'] + w['ux'] * q[0], q[1], w['z'] + w['uz'] * q[0]) for q in w['pts']])
            h['ws'], odd = [w for w in h['ws'] if not stood(wall_(w))], [w for w in odd if not stood(wall_(w))]
            count['of a tower that is Blender\'s'] = sum(gone)
        t0 = h['a'] // 3
        tri[t0:t0 + len(code)] = code
        # a long block of flats: its stairs along one side (more often the yard's), its balconies along the other
        stairs, rooms = None, None
        if kind in ('block', 'silicate', 'element') and nf > 2:
            long_ = sorted([w for w in h['ws'] if w['L'] > 22 and not w['party']], key=lambda w: -w['L'])
            pair = next(((a_, b_) for i_, a_ in enumerate(long_) for b_ in long_[i_ + 1:] if a_['ux'] * b_['ux'] + a_['uz'] * b_['uz'] < -0.97), None)
            if pair:
                yard, street = sorted(pair, key=lambda w: -w['street'])
                stairs, rooms = (yard, street) if r('stairs') < 0.72 else (street, yard)
        own = new_front(h, h['ws'] + odd, front, y0, sh, nf, flat, air, r) if kind == 'funkis' else {}
        shot = {q[0]: q for q in (air or {}).get('w', [])}
        for wi, w in enumerate(h['ws'] + odd):
            ev = W.eaves_of(w) - y0
            wnf = max(1, int(ev / sh + 0.35))
            n, dcol, style = 0, 255, 0
            L = w['L']
            gable = max(p[1] for p in w['pts']) - y0 - ev
            if kind == 'funkis':                   # (no rows of windows: its plates)
                plates += [(*(max(-32000, min(32000, round(v * 100))) for v in q[:4]), len(wl8), q[4], int(r('q', wi, i) * 255)) for i, q in enumerate(own[wi])]
            elif w.get('odd'):
                hgt = max(p[1] for p in w['pts']) - w['foot']
                if hgt < 3.4 and L < 9:
                    # a dormer: a window every 1.2 m or so, in the middle of what stands over the roof
                    n = max(1, int((L - 0.3) / 1.35)) if L > 0.95 else 0
                    style = DORMER
                    ev = min(p[1] for p in w['pts']) - y0
                else:
                    n = max(1, int((L - 1.2) / pitch + 0.5)) if L > 1.7 else 0
            elif w['party']:
                style = WINDOWLESS
            elif L > 1.7 and ev > 1.9:
                n = max(1, min(90, int((L - 1.2) / pitch + 0.5)))
                isf = w in front
                if kind == 'shed' or h.get('out'):
                    style = WINDOWLESS if not isf and r('w', L) < 0.7 else SPARSE
                    if isf:
                        dcol = int(r('dc') * n)
                elif isf:
                    if w is front[0] or kind in ('block', 'silicate', 'element', 'modern', 'office', 'hall') and L > 14:
                        dcol = n // 2 if r('mid') < 0.45 or n < 4 else min(n - 1, 1 + int(r('dc') * (n - 2)))
                        if L > 19 and kind in ('timber', 'classic', 'stonetimber', 'plaster', 'modern') and n > 6:
                            dcol = max(1, n // 5); style |= TWODOORS
                elif w['L'] > 7 and gable < 1 and r('back', L) < 0.7:
                    dcol = int(r('dc', L) * n)
                    style = SPARSE if r('sp', L) < 0.5 else 0
                else:
                    style = SPARSE if w['gap'] < 7 or kind in ('shed', 'hall') else 0
                    # an old wooden house's end against a neighbour: bare brick or render, as the fire rules had it
                    if kind in ('timber', 'cottage', 'classic') and w['gap'] < 7 and w['street'] > 90 and gable > 1 and r('fire', L) < 0.5:
                        style = FIREWALL
                if w is stairs:
                    dcol, style = max(1, max(3, int(14.0 / ((L - 1.2) / n) + 0.5)) // 2), TWODOORS      # (a stairwell some 14 m: hTwo in src/world/tartu/houses.js)
                elif w is rooms:
                    dcol, style = 255, 0
                if not isf and w['gap'] < 1.6:
                    style = WINDOWLESS
            ap = max(w['pts'], key=lambda p: p[1])[0]
            end = n and not w.get('odd') and gable > 1.9 and abs(ap - L / 2) < L * 0.14
            attic = (2 if gable > 3.2 and L > 9 else 1) if end and style & 3 not in (1, 3) else 0
            # (as many windows as the wall was seen to have. A pale pane in the sun is not found on the photograph, so what it shows is the least there
            # are: one alone, or half of a long front's, is not taken for all. The ends of Rapla's houses have two windows and one over them, not three)
            if own_town and n and kind not in ('funkis', 'hall', 'shed') and not w.get('odd') and style & 3 != FIREWALL and not h.get('out'):
                low, up = seen_windows(shot.get(wi), w, y0, sh, wnf, ev)
                if low > 1 and (L < 16 or low > 0.6 * n):
                    n, style, attic = min(low, int(L / 1.15)), style & ~3, attic or int(bool(end))
                    count['walls with their own windows'] = count.get('walls with their own windows', 0) + 1
                elif end and 6.3 < L < 11.5 and n > 2 and dcol == 255:
                    n = 2
                attic = attic and (min(2, up) or 1)
                dcol = min(dcol, n - 1) if dcol < 255 else 255
            if church and not style & DORMER:          # (no storeys: its tall windows are the paint's; a door in the front that stands highest)
                n, wnf, attic, dcol, style = 0, 1, 0, 1 if w in front and L > 4 and w is max(front, key=lambda v: max(p[1] for p in v['pts']) - 0.02 * v['L']) else 255, 0
            if l.get('w') == '0':
                n, attic, dcol, style = 0, 0, 255, WINDOWLESS
            style |= attic << 4
            for sx, sz in shops.get(h['id'], []) if kind != 'funkis' else ():
                t = (sx - w['x']) * w['ux'] + (sz - w['z']) * w['uz']
                dd = (sx - w['x']) * w['nx'] + (sz - w['z']) * w['nz']
                if w in front and -2 < t < L + 2 and -9 < dd < 3 and not w.get('odd') and L > 4:
                    style |= SHOP
            # (no corner of the map's own wall behind it: a front painted 7 cm off that would sink in, houseskin.js)
            back = max(0.0, w.get('behind', 0) - 0.03)
            w['x'] -= w['nx'] * back
            w['z'] -= w['nz'] * back
            ex, ez = w['x'] + w['ux'] * L, w['z'] + w['uz'] * L
            q = lambda v, o: round((v - o - 320) * 80)
            wl16.append((q(w['x'], s['x0']), q(w['z'], s['z0']), q(ex, s['x0']), q(ez, s['z0']), round(ev * 100), me, max(-32000, round((w['foot'] - y0) * 100))))
            wl8.append((n, wnf, dcol, style | (FRONT if w in front and not w.get('odd') else 0), len(w['pts'])))
            pts += [(round(p * 100), round((y - y0) * 100)) for p, y in w['pts']]
        if pieces:
            q = lambda v, o: round((v - o - 320) * 80)
            for w in pieces.walls:
                up = w.get('tall') or (w['storeys'] * sh if w['storeys'] else w['foot'] - y0)
                wl16.append((q(w['x'], s['x0']), q(w['z'], s['z0']), q(w['x'] + w['ux'] * w['L'], s['x0']), q(w['z'] + w['uz'] * w['L'], s['z0']), round(up * 100), me, round((w['foot'] - y0) * 100)))
                wl8.append((w['n'], max(1, w['storeys']), 255, w['style'], len(w['pts'])))
                pts += [(round(p * 100), round((y - y0) * 100)) for p, y in w['pts']]
            a16, a8 = TM.rows(pieces, me, s['x0'], s['z0'], q)
            facets += a16
            facet8 += a8
        # ---- its roof's edges
        lines = []
        for w in h['ws']:
            if w['party'] or w['L'] < 0.5:
                continue
            for (sa, ya), (sb, yb) in zip(w['pts'][:-1], w['pts'][1:]):
                if sb - sa < 0.3:
                    continue
                sm, ym = (sa + sb) / 2, (ya + yb) / 2
                q = h['roof'].at(w['x'] + w['ux'] * sm - w['nx'] * 0.12, w['z'] + w['uz'] * sm - w['nz'] * 0.12, ym)
                if not q or abs(q[0] - ym) > 0.4 or q[1][1] > 0.996:
                    continue
                nn = q[1]
                g = -(nn[0] * w['nx'] + nn[2] * w['nz']) / nn[1]             # the roof's rise per metre outwards
                if g > 0.12:
                    continue
                along = abs(yb - ya) / (sb - sa)
                o = eo if along < 0.12 else rk
                mid = Point(w['x'] + w['ux'] * sm + w['nx'] * (o + 0.25), w['z'] + w['uz'] * sm + w['nz'] * (o + 0.25))
                if any(top > ym - 0.6 and p.intersects(mid) for p, top, _ in others) or h['fp'].contains(mid):
                    continue
                name = under_front(laid, w['x'] + w['ux'] * sm, w['z'] + w['uz'] * sm, ym)
                if name:
                    cut[name] = cut.get(name, 0) + 1
                    continue
                lines.append(dict(w=w, sa=sa, ya=ya, sb=sb, yb=yb, g=g, o=o))
        for ln in lines:
            w = ln['w']
            ends = []
            for end in (0, 1):
                sv, y = (ln['sa'], ln['ya']) if end == 0 else (ln['sb'], ln['yb'])
                x, z = w['x'] + w['ux'] * sv, w['z'] + w['uz'] * sv
                ox, oz, oy = x + w['nx'] * ln['o'], z + w['nz'] * ln['o'], y + ln['g'] * ln['o']
                v = w['p0'] if end == 0 else w['p1']
                atend = sv < 0.05 if end == 0 else sv > w['L'] - 0.05
                if atend and v is not None:
                    m = next((k for k in lines if k['w'] is v and (k['sb'] > v['L'] - 0.05 if end == 0 else k['sa'] < 0.05)), None)
                    cr = w['nx'] * v['nz'] - w['nz'] * v['nx']
                    if m and abs(cr) > 0.3:
                        # both roofs' edges run on to where they meet
                        a1, b1 = w['nx'] * x + w['nz'] * z + ln['o'], v['nx'] * x + v['nz'] * z + m['o']
                        px, pz = (a1 * v['nz'] - b1 * w['nz']) / cr, (w['nx'] * b1 - v['nx'] * a1) / cr
                        if math.hypot(px - x, pz - z) < 1.6:
                            al = (px - x) * w['ux'] + (pz - z) * w['uz']
                            sl = (ln['yb'] - ln['ya']) / (ln['sb'] - ln['sa'])
                            ox, oz, oy = px, pz, y + ln['g'] * ln['o'] + sl * al
                ends.append(((x, y, z), (ox, oy, oz)))
            (il, ol), (ir, or_) = ends
            c = lambda p: (round((p[0] - s['x0'] - 320) * 80), round(p[1] * 80), round((p[2] - s['z0'] - 320) * 80))
            if not stood(np.array([il, ir])):
                eav.append((me, *c(il), *c(ir), *c(ol), *c(or_)))
        # ---- its chimneys
        if kind in ('timber', 'cottage', 'stonetimber', 'classic', 'plaster', 'redbrick') and not flat or kind == 'plaster' or kind == 'classic' or kind == 'funkis' and nf < 3 and 80 < h['area'] < 330 and h['eaves'] > 2.6 and r('flue') < 0.62:
            want = 1 if h['area'] < 95 or kind == 'funkis' else 2 if h['area'] < 190 else 3 if h['area'] < 330 else 4
            if kind == 'cottage':
                want = min(want, 2)
            core = h['fp'].buffer(-1.1)
            if not core.is_empty:
                x0, z0, x1, z1 = core.bounds
                cand = []
                for i in range(90):
                    x, z = x0 + (x1 - x0) * r('cx', i), z0 + (z1 - z0) * r('cz', i)
                    if core.contains(Point(x, z)):
                        q = h['roof'].at(x, z)
                        if q:
                            cand.append((q[0], x, z))
                if cand:
                    hi = max(c[0] for c in cand)
                    ev = h['eaves'] + h['gr']
                    cand = [c for c in cand if c[0] > ev + (hi - ev) * 0.62] or cand[:1]
                    cand.sort(key=lambda c: -c[0])
                    long = max(h['ws'], key=lambda w: w['L'])
                    turn = math.atan2(-long['uz'], long['ux'])
                    got = []
                    for y, x, z in cand:
                        if len(got) < want and all(math.hypot(x - g[1], z - g[2]) > 4.2 for g in got):
                            got.append((y, x, z))
                    for y, x, z in got:
                        hx, hz = (0.1, 0.1) if kind == 'funkis' else ((0.42 if r('ch', x) < 0.6 else 0.62), 0.3)     # (a new house has a steel pipe)
                        chim.append((me, round((x - s['x0'] - 320) * 80), round((z - s['z0'] - 320) * 80), round((y - 0.7 - y0) * 100), round(((y + 0.12 if kind == 'funkis' else max(y + 0.85, min(hi + 0.55, y + 1.6))) - y0) * 100), round(hx * 100), round(hz * 100), round(turn * 1000)))
    os.makedirs(OUT, exist_ok=True)
    b = b'TTH1' + struct.pack('<6I', len(tri), len(hs), len(wl8), len(pts), len(eav), len(chim))
    b += np.array([v[:3] for v in hs], '<i4').tobytes() + np.array([v[3:] for v in hs], '<i2').tobytes()
    b += np.array(wl16, '<i2').tobytes() + np.array(pts, '<i2').tobytes() + np.array(eav, '<i2').tobytes() + np.array(chim, '<i2').tobytes()
    b += np.array(wl8, 'u1').tobytes() + tri.tobytes()
    if plates or facets:
        b += bytes(-len(b) % 4) + struct.pack('<I', len(plates)) + np.array([q[:5] for q in plates], '<i2').tobytes() + np.array([q[5:] for q in plates], 'u1').tobytes()
    if facets:
        b += bytes(-len(b) % 4) + struct.pack('<I', len(facets)) + np.clip(np.array(facets), -32767, 32767).astype('<i2').tobytes() + bytes(facet8)
    z = gzip.compress(b, 9, mtime=0)
    open(os.path.join(OUT, f'{key[0]}_{key[1]}.bin'), 'wb').write(z)
    print(key, 'houses', len(hs), 'of', len(H), 'walls', len(wl8), 'points', len(pts), 'eaves', len(eav), 'chimneys', len(chim), 'plates', len(plates), f'{len(z) / 1024:.0f} KB', count, 'triangles kept', int((tri == 0).sum()), 'roof', int((tri == 1).sum()), 'dropped', int((tri == 2).sum()), 'odd', int((tri == 3).sum()))
    if cut:
        print('   no eaves behind the laid fronts', ' '.join(sorted(cut)))


def alike(H):
    """The new houses of one builder's row, the same footprint and height a few steps from each other (or the same words and year in the register,
    and nearly the footprint), take one of them's number for what is drawn by lot."""
    def row(q, h):
        said = q['reg'] and h['reg'] and q['reg'][0] and q['reg'][0] == h['reg'][0] and q['reg'][3:] == h['reg'][3:]
        near = 0.2 if said else 0.05
        return (q['c'].distance(h['c']) < 60 and abs(q['area'] - h['area']) < near * h['area'] and abs(q['fp'].length - h['fp'].length) < near * h['fp'].length
                and abs(q['eaves'] - h['eaves']) < 0.5 and abs(q['top'] - h['top']) < 0.5)
    for i, h in enumerate(H):
        h['like'] = next((q['like'] for q in H[:i] if row(q, h)), h['id'])


def new_front(h, ws, front, y0, sh, nf, flat, air, r):
    """The windows, doors and panels of a new house's walls (funkis.py), from the slanted photographs where they show the wall."""
    walls, seen, skins = [], {}, {}
    top_ = max(p[1] for w in ws for p in w['pts'])
    flats = nf > 2 or h['area'] > 330 or h['use'] in ('apartments', 'terrace', 'dormitory') and h['area'] > 150
    shot = {q[0]: q for q in (air or {}).get('w', [])}
    for i, w in enumerate(ws):
        us, ys = [p[0] for p in w['pts']], [p[1] - y0 for p in w['pts']]
        odd = bool(w.get('odd'))
        foot = max(w['foot'] - y0, -0.6) + (0.25 if odd else 0)
        hi = max(ys)
        base = w['foot'] - y0 if odd else 0.0
        n = max(1, min(nf + 1, int((hi - base - 2.45) / sh) + 1))
        sun = 1 if w['nz'] > 0.35 or w['nx'] < -0.75 else -1 if w['nz'] < -0.6 else 0
        is_front = w in front
        walls.append(dict(w=w, y0=y0, nf=n, front=is_front, main=bool(front) and w is front[0] and not odd, sun=min(sun, 0) if is_front and not flats else sun, foot=foot + (0.12 if foot > 0.8 else 0),
                          top=lambda u, us=us, ys=ys: float(np.interp(u, us, ys)), low=hi + y0 < top_ - 2.1 and n == 1, party=w.get('party', False)))
        q = shot.get(i)
        if q and not odd and abs(q[1] - w['L']) < 0.3 and not w.get('party'):
            (seen if q[2] is not None else skins)[i] = dict(ops=[[v / 100 for v in p] for p in q[2] or ()], pan=[[v / 100 for v in p] for p in q[3]])
    out = F.compose(h, walls, sh, r, seen, flats, not flat and slope(h) > 19)
    for i in skins:                                        # (a wall seen to be of the second stuff all over, its windows not)
        out[i] = [(0, ws[i]['L'], -0.6, walls[i]['top'](ws[i]['L'] / 2) - 0.1, F.PANEL)] + [p for p in out[i] if p[4] & 15 != F.PANEL]
    for i, q in enumerate(walls):                          # (an upper storey set back stands on its own floor)
        w = q['w']
        if w.get('odd') and w['foot'] - y0 > 0.5:
            up = w['foot'] - y0
            out[i] = [p for p in out[i] if p[2] > up - 0.05]
            if not out[i] and w['L'] > 1.8 and q['top'](w['L'] / 2) - up > 1.9:
                a = max(0.3, w['L'] * 0.18)
                out[i] = [(a, w['L'] - a, up + 0.12, min(up + 2.25, q['top'](w['L'] / 2) - 0.25), F.GLASS)]
    return out


def seen_windows(q, w, y0, sh, nf, ev):
    """How many windows the slanted photographs show on a wall with rows of them: side by side on its fullest storey, and in the gable
    over it."""
    if not q or q[2] is None or abs(q[1] - w['L']) > 0.3:
        return 0, 0
    side, up = [0] * nf, 0
    for u0, u1, a, b in q[2]:
        y = (a + b) / 200 - y0
        if u1 - u0 < 35 or b - a < 45 or y < 0.3:
            continue
        if y > ev + 0.1:
            up += 1
        else:
            side[min(nf - 1, int(y / sh))] += 1
    return max(side), up


def feet(k):
    """A square's footprints: [(as bytes, the height of its top, whether it is a roof on posts, nothing of it a wall)]."""
    if not os.path.exists(os.path.join(W.DATA, 'sec', f'{k[0]}_{k[1]}.kvs')):
        return []
    s = W.load(k)
    g = ((footprint(s['P'][a:e].reshape(-1, 3, 3), s['K'][a:e][::3]), float(s['P'][a:e, 1].max()), not (s['K'][a:e] == 2).any()) for a, e in W.houses(s)) if s['nv'] else ()
    return [(shapely.to_wkb(q), top, bare) for q, top, bare in g if q is not None and not q.is_empty]


def seen_walls():
    """The walls' colours as street photographs have them (tools/realism/colours.py samples them), by square and base."""
    seen = {}
    if WHOLE or TALLINN:                           # (what tools/realism/colours.py sampled off the walls themselves, marked by 0x1000000)
        sq = dict(json.load(open(os.path.join(W.DATA, 'walls.json')))['sectors'])
        sv = os.path.join(W.DATA, 'sv')            # (Tallinn's outer squares bring theirs)
        for f in sorted(os.listdir(sv)) if os.path.isdir(sv) else []:
            sq[f[:-5]] = json.load(open(os.path.join(sv, f))).get('colours') or []
        for k, v in sq.items():
            k = tuple(int(q) for q in k.split('_'))
            for b, x, z, c in zip(*[iter(v)] * 4):
                # (a bright cyan is the sky beside the wall: of five such houses in Tallinn the photographs show none blue)
                if c >= 0x1000000 and not ((c & 255) > 228 and (c & 255) - (c >> 16 & 255) > 85):
                    seen.setdefault((k, b), []).append((k[0] * 640 - 800 + x / 10, k[1] * 640 - 800 + z / 10, [c >> 16 & 255, c >> 8 & 255, c & 255]))
    elif os.path.exists(W.frame.SEEN):             # (tools/tartu/seen.py)
        for k, v in json.load(open(W.frame.SEEN)).items():
            k = tuple(int(q) for q in k.split('_'))
            for b, x, z, c in zip(*[iter(v)] * 4):
                x, z = k[0] * 640 - 800 + x / 10, k[1] * 640 - 800 + z / 10
                seen.setdefault((int(x // 8), int(z // 8)) if RIGA else (k, b), []).append((x, z, [c >> 16 & 255, c >> 8 & 255, c & 255]))
    return seen


@functools.cache
def given():
    """What every square asks of the town, once a process."""
    looks, painted, laid = read_looks(), read_painted(), laid_fronts()
    fp = [shapely.from_wkb(q) for q, _, _ in given.feet]
    near = dict(fp=fp, tops=[q[1:] for q in given.feet], tree=STRtree(fp), seen=seen_walls(), ages={}, plans=read_plans(), slant={}, reg={})
    has = lambda f: json.load(gzip.open(os.path.join(W.frame.OWN, f))) if os.path.exists(os.path.join(W.frame.OWN, f)) else []
    near['ages'] = {i: a for a, l in enumerate(has('ages.json.gz')) for i in l}      # (when a house was built, ages.py; a city without the file knows no age)
    near['reg'] = dict(has('ehr.json.gz'))          # (the building register's word, ehr.py)
    near['paint'] = {}
    for i, k, b, x, z, c, share, sunny in has('paint.json.gz'):      # (its paint off the slanted photographs, slant/paint.py)
        near['paint'].setdefault(((i, k), b), []).append((x, z, as_seen(hexrgb(c), 'paint') if AS_SEEN else hexrgb(c), share / 100, sunny))
    for q in has('slant.json.gz'):                 # (its real windows, slant/run.py)
        if AS_SEEN and q['wall']:
            wall = F.out_of_shade(q['wall'])        # (blue: a tin roof beside it, or nothing)
            for k in ('second', 'g'):
                if q.get(k) and wall:
                    q[k] = as_seen(q[k], 'slant', wall)
            q['wall'] = wall and as_seen(wall, 'slant')
        near['slant'].setdefault((tuple(q['k']), q['b']), []).append(q)
    if TALLINN:
        own = os.path.join(HERE, '..', 'tln')
        parts = [((PART.get(n, 'villa') if level == 10 else 'new', n), Polygon(r)) for n, (level, rings) in json.load(open(os.path.join(own, 'asum.json'))).items() for r in rings]
        parts.sort(key=lambda p: p[0][0] == 'new')    # (a part of the city before the village it lies in)
        near['parts'] = dict(kind=[p[0] for p in parts], geo=[p[1] if p[1].is_valid else p[1].buffer(0) for p in parts])
        near['parts']['tree'] = STRtree(near['parts']['geo'])
        near['read'] = {}                          # (tools/tln/house-colours.py: houses that pass did not see)
        f = os.path.join(own, 'house-colours.json')
        for x, z, c in json.load(open(f)) if os.path.exists(f) else []:
            for i, j in {(int((x + a) // 20), int((z + b) // 20)) for a in (-2, 2) for b in (-2, 2)}:
                near['read'].setdefault((i, j), []).append((x, z, [c >> 16 & 255, c >> 8 & 255, c & 255]))
    rows = json.load(open(os.path.join(TT, 'etak.json')))
    geo = [Polygon(q['ring']) if len(q['ring']) > 3 else Point(0, 0) for q in rows]
    etak = dict(rows=rows, geo=[g if g.is_valid else g.buffer(0) for g in geo])
    etak['tree'] = STRtree(etak['geo'])
    o = json.load(open(os.path.join(TT, 'osm.json')))
    og = [Polygon(r) if len(r) > 3 else Point(0, 0) for r, t in o['b']]
    osm = dict(tags=[t for r, t in o['b']], geo=[g if g.is_valid else g.buffer(0) for g in og])
    osm['tree'] = STRtree(osm['geo'])
    V = W.frame.vectors()['roads']
    rd = [r for r in V if len(r['pts']) > 1 and r['w'] >= 3.4 and r['type'] not in ('Rada', 'Kergliiklustee')]
    lines = [LineString([p[:2] for p in r['pts']]) for r in rd]

    def direction(i, p):
        q = lines[i]
        d = q.project(p)
        a, b = q.interpolate(max(0, d - 1)), q.interpolate(min(q.length, d + 1))
        l = math.hypot(b.x - a.x, b.y - a.y) or 1
        return [(b.x - a.x) / l, (b.y - a.y) / l]
    streets = dict(geo=lines, w=[r['w'] for r in rd], tree=STRtree(lines), dir=direction)
    shops = {}
    pts = [(x, z) for x, z, t in o['p'] if t.get('shop') or t.get('amenity') in ('cafe', 'restaurant', 'bar', 'pub', 'fast_food', 'pharmacy', 'bank', 'bakery')]
    for x, z in pts:
        for i in near['tree'].query(Point(x, z).buffer(1.5)):
            if fp[i].distance(Point(x, z)) < 1.5:
                c = fp[i].centroid
                shops.setdefault((int(c.x), int(c.y)), []).append((x, z))
    return looks, near, etak, osm, shops, streets, painted, laid


def square(k):
    looks, near, etak, osm, shops, streets, painted, laid = given()
    table = []
    if W.load(k)['nv']:                            # (a square of fields: no file, only no rows of the table)
        build(k, looks, near, etak, osm, {(k, *c): v for c, v in shops.items()}, streets, table, painted, laid)
    return k, b''.join(table)


def start(feet_):
    given.feet = feet_


def rows_now():
    """looks.bin as it stands: every square's rows."""
    f = os.path.join(OUT, 'looks.bin')
    if not os.path.exists(f):
        return {}
    b = gzip.open(f).read()
    n = struct.unpack_from('<I', b, 4)[0]
    at = [struct.unpack_from('<2iI', b, 8 + 12 * i) for i in range(n)]
    many, = struct.unpack_from('<I', b, 8 + 12 * n)
    o, end = 12 + 12 * n, [a[2] for a in at[1:]] + [many]
    return {(x, z): b[o + 32 * a:o + 32 * e] for (x, z, a), e in zip(at, end)}


def main():
    only = {tuple(int(v) for v in a.split('_')) for a in sys.argv[1:]}
    todo = [k for k in SQUARES if not only or k in only]
    side = int(os.environ.get('JOBS', 4))          # (squares side by side)
    with Pool(side) as pool:
        fp = [q for g in pool.map(feet, sorted({(a + i, b + j) for a, b in todo for i in (-1, 0, 1) for j in (-1, 0, 1)}), chunksize=8) for q in g]
    # (a town at the end of the city's road has its rows in the same table)
    rows = {k: v for k, v in rows_now().items() if only or not W.frame.mine(k)}
    other = [k for k in rows if not W.frame.mine(k)]
    every = other + SQUARES if W.frame.TOWN else SQUARES + other
    with Pool(min(side, len(todo)), start, (fp,)) as pool:
        for k, t in pool.imap_unordered(square, sorted(todo, key=lambda k: -os.path.getsize(os.path.join(W.DATA, 'sec', f'{k[0]}_{k[1]}.kvs')))):
            rows[k] = t
    n = [len(rows.get(k, b'')) // 32 for k in every]
    z = b'TTL1' + struct.pack('<I', len(every)) + b''.join(struct.pack('<2iI', *k, sum(n[:i])) for i, k in enumerate(every)) + struct.pack('<I', sum(n)) + b''.join(rows.get(k, b'') for k in every)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'looks.bin'), 'wb') as f:
        f.write(gzip.compress(z, 9, mtime=0))
    print('looks', sum(n), os.path.getsize(f.name) // 1024, 'KB')


if __name__ == '__main__':
    main()
