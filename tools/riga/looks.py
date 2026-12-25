"""What Riga's houses look like: the kind and the colours of a house no street photograph shows, from what the land register says of it (its use,
year, storeys, what its walls and its roof are of). tools/tartu/houses.py asks this for CITY=riga; the kinds are that tool's.

    python3 -I tools/riga/looks.py          (a minute; after houses0.py): etak.json and osm.json for it, into TT (default RIGA_SRC/tt)

How the city was built, which is what the rules follow: the Old Town's merchants' houses in light plaster (ochre, rose, pale green, grey-blue, white) under
steep tiles; the boulevards' and the centre's tenements of five and six storeys, eclectic (1870 to 1903) and Art Nouveau (1899 to 1914), in cream, pale
yellow, grey-green, sky blue and terracotta plaster, a few in bare brick; the wooden houses of Agenskalns, Grizinkalns, Tornakalns and Ciekurkalns in ochre, olive,
grey-blue and brown boards; Mezaparks' villas; plain plaster of the 1930s; the ochre blocks of the 1950s; white and grey lime brick (1958 to 1975); concrete
panels in pale grey, sand and white (1965 to 1992); light plaster, dark panels and glass since.
Martin asked for a clean, slightly artsy city (24 Dec 2026), so the plasters are the fresh ones of a house just repainted, and pastel.
"""
import importlib.util
import json
import os
import pickle
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_q = importlib.util.spec_from_file_location('hel_looks', os.path.join(HERE, '..', 'hel', 'looks.py'))
HEL = importlib.util.module_from_spec(_q)
_q.loader.exec_module(HEL)
DETACHED, OUTSIDE, FLATS = HEL.DETACHED, HEL.OUTSIDE, HEL.FLATS
CONCRETE, BRICK, METAL, STONE, WOOD, GLASS, OTHER = 1, 2, 3, 4, 5, 6, 7
WORDS, NOBODY = HEL.WORDS, HEL.NOBODY
OLD = (450.0, 460.0, 480.0)              # the Old Town (x, z, radius)
PANEL = 8                                # the register's own word: reinforced concrete panels

PAL = {
    'old': ['ecd9b0', 'e8cfa0', 'e6c4b0', 'd9dcc4', 'cfd8dc', 'f0e8d8', 'e4d3c2', 'dfc99c', 'e9b99c', 'd3d6cc', 'eee2c6', 'c9d3c4'],
    'eclectic': ['ecdcb8', 'e6d2a6', 'dccfb8', 'e9e1cf', 'd8c4a8', 'e2c6a4', 'd2cdbe', 'e8d4be', 'cfc8b4', 'dfd8c8'],
    'jugend': ['efe4c8', 'e8d6ac', 'dfe2d2', 'cdd9dc', 'e6cdb8', 'd9d2c0', 'f0e6d6', 'c8d2c4', 'e3c0a4', 'd6dde0', 'e9dcc0', 'dcc9b4'],
    'wood': ['cfa860', 'b98a58', 'a9ad88', '9fb0b4', 'd9c790', '8f6f52', 'c4b48c', 'b7c2ac', 'a86a50', 'dcd0b0', '9aa690', '7f8f94'],
    'thirties': ['ebe2cc', 'e4d4ac', 'ddd6c4', 'e0c8a8', 'd4d6c8', 'e8dfd0', 'd8ccb0'],
    'fifties': ['ead6a4', 'e4c892', 'e8dcc0', 'dfc8a0', 'e6cdb0', 'd8d0b8'],
    'element': ['dcd9d0', 'd2cfc6', 'e6e2d8', 'd8ccb6', 'cdccc6', 'e0d6c4', 'd6cdc0', 'c9c8c4'],
    'renovated': ['ece4d2', 'e6d8b4', 'dfe0d4', 'e8d2be', 'd4dcd8', 'efe9dc', 'd9cfba'],
    'limebrick': ['e4e0d6', 'dcd7ca', 'e8e3d6', 'd6d0c0'],
    'redbrick': ['b0644c', 'a85c46', 'b87058', 'a05844', 'bc7a60', 'aa6650'],
    'cottage': ['ece4d0', 'e6d6a8', 'e2c898', 'd6dacc', 'ccd6da', 'eae4d8', 'e0c4a4', 'b87a5c', 'd2d8c2', 'e4ddcc'],
    'new': ['efece4', 'e6e2d8', 'e8dcc6', 'd6d8d4', 'dfd2be', 'ebe6da'],
    'hall': ['cbd0d3', 'bcc4c8', 'dcdad2', 'b2babd', 'c6ced4', 'e0ded6'],
    'office': ['98a6ae', 'b0bac0', '8494a0', 'c0c6c8', '949ca2', 'cac8c0'],
}
HEL.PAL.update(PAL)
of = HEL.of


def old_town(at):
    return (at[0] - OLD[0]) ** 2 + (at[1] - OLD[1]) ** 2 < OLD[2] ** 2


def bare(q, seen, r):
    """Is an old brick house's wall bare brick? By the street photograph where one shows it; else one in eleven: the city's tenements are plastered."""
    if seen and 45 < max(seen) and min(seen) < 240:
        return seen[0] > 1.25 * seen[1] and seen[0] > 1.35 * seen[2]
    return r('b') < 0.09


def kind(q, e, A, flat, r, seen=None):
    """The kind of a house: q its row, e its eaves over the ground, A its ground, r(name) its own lots, seen its wall's colour on a street photograph."""
    u, y, m, panel = q['use'], q['year'], q['mat'], q.get('panel')
    if q.get('glass'):
        return 'office' if e > 5 else 'hall'
    if q.get('open') and A >= 40:                       # (a roof on posts: painted steel; a garden's little one is boards)
        return 'hall'
    if u in OUTSIDE:
        return 'hall' if A > 260 or e > 6 else 'shed'
    if u in DETACHED or u == 112 and A < 260 and (not y or y > 1945):
        if y and y < 1941:
            return 'timber' if m == WOOD and (e > 5 or y < 1920 and r('t') < 0.6) else 'cottage' if m == WOOD else 'redbrick' if m == BRICK and bare(q, seen, r) else 'plaster'
        if y > 2003:
            return 'modernwood' if m == WOOD and not flat and r('new') < 0.35 else 'funkis'
        if m == BRICK:
            return 'silicate' if r('white') < 0.5 else 'redbrick' if r('white') < 0.66 else 'plaster'
        if m == WOOD:
            return 'cottage'
        return 'plaster' if y > 1955 or r('p') < 0.6 else 'cottage'
    if u == 112 or u in FLATS:
        if y and y < 1919:
            return 'timber' if m == WOOD and e < 10.5 else 'redbrick' if m == BRICK and bare(q, seen, r) else 'classic'
        if y and y < 1941:
            return 'timber' if m == WOOD and e < 9 else 'redbrick' if m == BRICK and r('b') < 0.05 else 'block' if y > 1925 or e < 12 else 'classic'
        if y and y < 1958:
            return 'timber' if m == WOOD else 'classic' if e > 13 and r('st') < 0.5 else 'block'
        if panel or m == CONCRETE and y < 1995 and e > 7:
            return 'element'
        if y and y < 1992 or not y:
            return ('silicate' if r('b') < 0.82 else 'redbrick') if m in (BRICK, OTHER, 0) and e > 6 else 'cottage' if m == WOOD else 'plaster'
        if y < 2004:
            return 'redbrick' if m == BRICK and r('b') < 0.4 else 'modern' if e > 5 else 'plaster'
        return 'funkis'
    if 910 <= u < 1000 or 1210 <= u < 1300 or u in (512, 744, 1090):
        if m == BRICK and y and y < 1941:
            return 'redbrick'
        if e > 9 and A < 1500 and y and y < 1992 and m in (BRICK, CONCRETE):
            return 'silicate' if m == BRICK else 'element'
        return 'hall'
    if u == 730:
        return 'redbrick' if m == BRICK and y and y < 1920 and r('g') < 0.55 else 'classic' if not y or y < 1941 else 'modern'
    if m == WOOD and e < 9:
        return 'timber' if not y or y < 1941 else 'cottage' if y < 2000 else 'modernwood'
    if not y or y < 1920:
        return 'redbrick' if m == BRICK and bare(q, seen, r) else 'classic' if y or m == BRICK else 'plaster'
    if y < 1958:
        return 'redbrick' if m == BRICK and bare(q, seen, r) else 'block' if e > 6 else 'plaster'
    if u == 319 and A > 500 and (e < 8.5 or y > 1992 and A > 900 and e < 13.5):         # (a supermarket or a shopping centre: clad halls, not offices of two floors)
        return 'hall' if y > 1992 else 'modern'
    if m in (GLASS, METAL):
        return 'office' if e > 6 else 'hall' if A > 300 else 'modern'
    if y < 1992:
        return 'element' if panel or m == CONCRETE and e > 7 else 'silicate' if m == BRICK and r('b') < 0.75 else 'redbrick' if m == BRICK else 'modern'
    return 'office' if e > 9 and r('o') < 0.6 else 'modern'


def church(q, k, e):
    """An old church: tall windows with pointed or round heads from end to end of its walls (houses.js, RIGA_CHURCH), no storeys."""
    return bool(q) and q['use'] == 730 and k in ('classic', 'redbrick', 'plaster') and (not q['year'] or q['year'] < 1941) and e > 4.5


def wall(q, k, at, r):
    """The colour of its walls."""
    y, x = q['year'], r('hue')
    if k in ('timber', 'stonetimber'):
        return of('wood', x)
    if k in ('cottage', 'modernwood'):
        return of('wood' if q['mat'] == WOOD and y and y < 1958 and r('d') < 0.6 else 'cottage', x)
    if k == 'redbrick':
        return of('redbrick', x)
    if k == 'silicate':
        return of('limebrick', x)
    if k == 'classic':
        return of('old' if old_town(at) else 'jugend' if y >= 1899 or not y and r('d') < 0.4 else 'eclectic', x)
    if k == 'block':
        return of('old' if old_town(at) else 'thirties' if y < 1941 else 'fifties', x)
    if k == 'plaster':
        return of('old' if old_town(at) else 'cottage', x)
    if k == 'element':                      # (one estate in three has been insulated and painted since)
        return of('renovated' if r('d') < 0.3 else 'element', x)
    if k in ('hall', 'office'):
        return of(k, x)
    return of('old' if old_town(at) else 'new', x)


def street(c, k):
    """What a street photograph says of a wall (tools/tartu/seen.py), as the wall stands freshly washed on a bright day; None where it was no wall."""
    if k in ('timber', 'stonetimber') and c:                    # (boards: the photograph's own hue, no brighter than such paint is)
        r, g, b = c
        if min(c) > 236 or max(c) < 45 or b > 1.16 * r or g > 1.08 * r and g > 1.08 * b:
            return None
        m = max(c)
        return [int(min(228, v * max(m, 150) / m)) for v in c]
    v = HEL.street(c, k)
    return v and [int(min(240, q * 1.03)) for q in v]



def boards(v, rule):
    """A wooden wall whose photograph was dark (`street` lifts such a one to 150 at the most): it was taken under the garden's trees, which take the paint's own colour
    away. The greyer it reads, the more of the rule's paint stands in for it. None where the photograph saw the wall in the light."""
    m = max(v)
    if m > 153 or not rule:
        return None
    grey = max(0.0, min(1.0, 1.3 - 2.6 * (m - min(v)) / m))
    a = 0.3 + 0.45 * grey
    w = [q * 168 / m * (1 - a) + p * a for q, p in zip(v, rule)]
    return [int(min(236, q * max(1.0, 162 / max(w)))) for q in w]


def painted(c, k, rule):
    """The wall's colour from what a photograph says (`street`) and the rule's own. A nearly grey reading is as often a dull day or the street's own
    shade as grey paint: it takes half of the rule's colour, so a street seen on such a day is not a grey one."""
    v = street(c, k)
    if not v or k in ('element', 'silicate', 'office', 'hall'):
        return v or rule
    if k in ('timber', 'stonetimber') and boards(v, rule):
        return boards(v, rule)
    grey = max(0.0, min(1.0, 1.6 - 10.0 * (max(v) - min(v)) / max(v))) if v[2] < 1.02 * v[0] else 0.8
    lum = sum(v) / sum(rule)
    return [int(min(240, a * (1 - grey * 0.55) + b * (0.5 + 0.5 * lum) * grey * 0.55)) for a, b in zip(v, rule)]


ROOF = (('mal', ['katusekivi']), ('kārniņi', ['katusekivi']), ('zbestcement', ['eterniit']), ('ķiedrcement', ['eterniit']), ('etāla', ['plekk']), ('ērauda', ['plekk']))


def main():
    src = os.environ.get('RIGA_SRC', '/tmp/riga')
    out = os.environ.get('TT', os.path.join(src, 'tt'))
    os.makedirs(out, exist_ok=True)
    H = pickle.load(open(os.path.join(src, 'work', 'houses.pkl'), 'rb'))
    rows = []
    for i, h in enumerate(H):
        q = {'ring': [[round(x, 2), round(z, 2)] for x, z in h['g'].exterior.coords], 'etak_id': str(i), 'tyyp': '20' if h['use'] in OUTSIDE or 910 <= h['use'] < 1000 or 1210 <= h['use'] < 1300 else '10',
             'ads_lahiaa': f"{h['road']} {h['no']}".strip(), 'use': h['use'], 'year': h['year'], 'mat': h['mat'], 'n': min(h['n'] or 0, 40)}
        roof = (h.get('roof') or '').split(',')[0]
        w = next((v for s, v in ROOF if s in roof), None)
        if w:
            q['roof'] = w
        if 'zelzsbetona paneļi' in (h.get('wall') or ''):
            q['panel'] = 1
        if q['mat'] == WOOD and q['n'] > 2 and q['year'] > 1940 and 'beton' in (h.get('wall') or ''):
            q['mat'] = CONCRETE                         # (three floors and more since the war of concrete, its register row naming boards too: no timber house)
        if h.get('glass'):
            q['glass'] = 1
        if h.get('open'):
            q['open'] = 1
        rows.append(q)
    json.dump(rows, open(os.path.join(out, 'etak.json'), 'w'))
    # (OpenStreetMap's shops, cafés and banks: the ground floor of the front they are in has shop windows)
    sys.path.insert(0, HERE)
    import osm
    EAT = ('cafe', 'restaurant', 'bar', 'pub', 'fast_food', 'pharmacy', 'bank', 'bakery', 'ice_cream', 'post_office')
    p = [(round(x, 1), round(z, 1), {k: t[k] for k in ('shop', 'amenity') if k in t}) for x, z, t in osm.read()['n'] if t.get('shop') or t.get('amenity') in EAT]
    json.dump({'b': [], 'p': p}, open(os.path.join(out, 'osm.json'), 'w'))
    print(len(rows), 'houses for tools/tartu/houses.py,', len(p), 'shops')


if __name__ == '__main__':
    main()
