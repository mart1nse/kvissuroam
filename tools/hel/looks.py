"""What Helsinki's and Vantaa's houses look like: the kind and the colours of a house no street photograph shows, from what the
cities' registers say of it (its use, year, storeys and what its walls are made of). tools/tartu/houses.py asks this for
CITY=helsinki; the kinds are that tool's (src/world/tartu/houses.js draws them).

    python3 tools/hel/looks.py          (seconds; after houses0.py): etak.json and osm.json for it, into TT (default HEL_SRC/tt)

How the city was built, which is what the rules follow: the Empire centre in pale yellow and grey plaster (Engel, 1816 to 1850);
tenements of the neo-renaissance and the Jugend style in ochre, grey-green and pink plaster or red brick with granite feet (1880 to
1917); the plain classicism and functionalism of Toolo, Vallila and Kallio in light plaster (1920 to 1950); wooden Kapyla in red
ochre and yellow; the plastered flats and light brick of the first suburbs (1950s, 60s), concrete elements in white and grey with
bands of windows (1963 to 1980), brown and red brick (1975 to 1995), then light plaster, and dark and red brick again since 2005.
"""
import json
import os
import pickle
import sys

DETACHED, OUTSIDE = (110, 111, 210, 211), (1910, 1911, 1919, 511)
FLATS = (120, 121, 130, 620)
CONCRETE, BRICK, METAL, STONE, WOOD, GLASS, OTHER = 1, 2, 3, 4, 5, 6, 7
# what the walls are finished with, in the words tools/tartu/funkis.py knows
WORDS = {CONCRETE: ['krohv'], BRICK: ['keraamiline tellis'], METAL: ['plekk'], STONE: ['plaat'], WOOD: ['puit'], GLASS: ['plaat', 'krohv'], OTHER: ['krohv']}
NOBODY = {'use': 990, 'year': 1970, 'mat': 0, 'n': 0}      # (a house neither register knows)
SENATE = (300.0, 9900.0, 620.0)          # the Empire town round the Senate Square (x, z, radius)

PAL = {
    'empire': ['e6cf96', 'e2d2a4', 'dcc48e', 'e8dcc0', 'cfc8ba', 'ddd0b4'],
    'jugend': ['d8c096', 'cdbf9f', 'b9b394', 'd9b89a', 'c4a98a', 'a9ab98', 'dcc9a6', 'c99f82', 'cbb9a6', 'b7a58e', 'd6cdb8', 'c7b07c'],
    'twenties': ['dcbf92', 'd2a784', 'c98f72', 'd9c9a0', 'c8b48c', 'd6b48c', 'cbb8a0', 'e0d0a8', 'b98a6c'],
    'functional': ['e8e0cc', 'e4d6b2', 'ddd3c0', 'd9c6a4', 'e6dccc', 'd3cbb8', 'dcc7ae', 'e8e4d8', 'cfd0c2'],
    'fifties': ['e2d2aa', 'd8bf98', 'd9c8b2', 'ccc6b4', 'dfd6c4', 'd0ad8c', 'c8ccbc', 'e4dcc8', 'd6b7a0'],
    'element': ['d9d6cc', 'cfccc2', 'e2dfd6', 'c4c1b8', 'd8cdb8', 'dcd8d0', 'c9b9a2', 'bfbdb6'],
    'whitebrick': ['dedad0', 'd6d0c2', 'e2ded2', 'd0c8b6'],
    'redbrick': ['9c5a45', 'a5654c', '8f4f3d', 'ad7258', '94574a', 'a86a52'],
    'brownbrick': ['7d5344', '8a5b48', '6f4c40', '96684f'],
    'yellowbrick': ['c9a878', 'd0b388', 'bf9c70', 'd6bf98'],
    'darkbrick': ['5c4a44', '6a5148', '4c4644', '7a5a4c'],
    'eighties': ['e0d8c8', 'd8c8ae', 'e4d2b8', 'd9c2b0', 'e6e0d4', 'cfc4b4'],
    'wood': ['9a4a38', 'a35440', 'd8bc7c', 'e0cc98', 'dcd2b8', 'b7bfae', 'c8cdc8', 'cfa878', 'e4ddcc', '8f9b8c'],
    'cottage': ['e6dfcc', 'dfd0a4', 'd9c08c', 'cfd2c4', 'c4ccd0', 'e2dcd0', 'd8b898', 'a85a46', 'c9cfb8', 'dad4c4'],
    'hall': ['c4c8ca', 'b4babd', 'd2d0c8', 'a9aeb0', 'bfc6cc', 'd8d6ce'],
    'office': ['8f9a9f', 'a7aeb0', '76848c', 'b8bcba', '8a8f90', 'c2c0b8'],
    'granite': ['a8a098', '9d968e', 'b0a79c', 'a39488'],
}


def of(name, r):
    c = PAL[name][int(r * len(PAL[name])) % len(PAL[name])]
    return [int(c[i:i + 2], 16) for i in (0, 2, 4)]


def bare(q, seen, r):
    """Whether the wall of an old house in the register's "brick" is bare brick: the register says so of the plastered tenements too, so the
    street photograph decides where one shows the wall, and without one it is a house in seven."""
    if seen and 45 < max(seen) and min(seen) < 240:
        return seen[0] > 1.22 * seen[1] and seen[0] > 1.3 * seen[2]
    return r('b') < 0.14


def kind(q, e, A, flat, r, seen=None):
    """The kind of a house: q its register's row, e its eaves over the ground, A its ground, r(name) its own lots, seen its wall's colour on a street photograph."""
    u, y, m = q['use'], q['year'], q['mat']
    if u in OUTSIDE:
        return 'hall' if A > 260 or e > 6 else 'shed'
    if u in DETACHED or u == 112 and A < 260:
        if y and y < 1940:
            return 'plaster' if m in (CONCRETE, STONE) else 'redbrick' if m == BRICK else 'timber' if e > 4.9 and y < 1928 else 'cottage'
        if y > 2003:
            return 'modernwood' if m == WOOD and not flat and r('new') < 0.45 else 'funkis'
        if m == BRICK or not m and 1963 < y < 1985 and r('brick') < 0.45:
            return 'silicate' if r('white') < 0.42 else 'redbrick'
        if m in (CONCRETE, STONE):
            return 'plaster'
        return 'cottage' if y < 1990 or r('mw') < 0.7 else 'modernwood'
    if u == 112 or u in FLATS:
        if y and y < 1918:
            return 'redbrick' if m == BRICK and bare(q, seen, r) else 'timber' if m == WOOD and e < 8.5 else 'classic'
        if y and y < 1946:
            return 'timber' if m == WOOD and e < 8.5 else 'redbrick' if m == BRICK and bare(q, seen, r) else 'classic' if y < 1930 and e > 12 and r('c') < 0.5 else 'block'
        if y and y < 1963:
            return 'silicate' if m == BRICK and r('b') < 0.55 else 'redbrick' if m == BRICK else 'cottage' if m == WOOD and e < 5 else 'block'
        if y and y < 1983 or not y:
            return ('silicate' if r('b') < 0.5 else 'redbrick') if m == BRICK else 'cottage' if m == WOOD and e < 6.5 else 'element' if e > 5.5 and A > 180 else 'plaster'
        if y < 2004:
            return 'redbrick' if m == BRICK and r('b') < 0.75 else 'silicate' if m == BRICK else 'cottage' if m == WOOD and e < 7 else 'modern' if e > 5 else 'plaster'
        return 'funkis'
    if 910 <= u < 1000 or 1210 <= u < 1300 or u in (512, 744, 1090, 1010, 1011):
        if m == BRICK and y and y < 1965:
            return 'redbrick'
        return 'office' if u in (512,) and y > 1990 else 'hall'
    if u == 730:
        return 'redbrick' if m == BRICK and (not y or y >= 1930 or bare(q, seen, r)) else 'classic' if y and y < 1930 else 'modern'
    if u == 400 or 310 <= u < 400 or u in (590,):
        if y and y < 1932:
            return 'redbrick' if m == BRICK and bare(q, seen, r) else 'classic'
        if y and y < 1960:
            return 'redbrick' if m == BRICK and bare(q, seen, r) else 'block'
        if u != 400 and e < 7.5 and A > 600:
            return 'hall' if r('h') < 0.5 else 'modern'
        return 'office' if m in (GLASS, METAL) or r('o') < 0.6 and e > 7 else 'redbrick' if m == BRICK else 'modern'
    if y and y < 1932:
        return 'redbrick' if m == BRICK and bare(q, seen, r) else 'timber' if m == WOOD and e < 9 else 'classic'
    if y and y < 1963:
        return 'redbrick' if m == BRICK else 'block' if e > 6 else 'plaster'
    if m == BRICK:
        return 'redbrick' if r('b') < 0.65 else 'silicate'
    if m == WOOD:
        return 'modernwood'
    return 'office' if m in (GLASS, METAL) and e > 6 else 'modern'


def wall(q, k, at, r):
    """The colour of its walls."""
    y, m = q['year'], q['mat']
    x = r('hue')
    if k in ('timber', 'cottage', 'modernwood', 'stonetimber'):
        return of('wood' if k == 'timber' else 'cottage', x)
    if k == 'redbrick':
        if y and y > 2003:
            return of('darkbrick' if r('d') < 0.4 else 'redbrick' if r('d') < 0.75 else 'yellowbrick', x)
        return of('brownbrick' if 1968 < y < 1990 and r('d') < 0.5 else 'redbrick', x)
    if k == 'silicate':
        return of('yellowbrick' if r('d') < 0.3 else 'whitebrick', x)
    if k == 'classic':
        return of('granite' if m == STONE else 'empire' if (at[0] - SENATE[0]) ** 2 + (at[1] - SENATE[1]) ** 2 < SENATE[2] ** 2 and y < 1880 else 'jugend', x)
    if k == 'block':
        return of('twenties' if y < 1932 else 'functional' if y < 1948 else 'fifties', x)
    if k == 'plaster':
        return of('cottage' if y < 1980 else 'eighties', x)
    if k in ('hall', 'office', 'element'):
        return of(k, x)
    return of('eighties' if y < 2004 else 'functional', x)


def street(c, k):
    """What a street photograph says of a wall (tools/tartu/seen.py), as the wall is on a bright day: a car's dull sky leaves it dark and
    bluish. None where it was a tree, the sky or the sun's own glare, or where a brick wall came out grey."""
    if not c or k in ('shed', 'hall', 'office', 'timber', 'cottage', 'modernwood', 'stonetimber'):
        return None
    r, g, b = c
    if min(c) > 246 or max(c) < 45 or g > r + 5 and g > b + 5 or b > 1.14 * r:
        return None
    m = max(c)
    if k == 'redbrick':
        return [int(v * max(m, 158) / m) for v in c] if r > 1.22 * g and r > 1.3 * b and m < 215 else None
    top = max(m, 206 if r < 1.25 * b else 196)
    return [int(min(236, v * top / m * w)) for v, w in zip(c, (1.03, 1, 0.94) if m < 190 else (1, 1, 1))]


def main():
    src = os.environ.get('HEL_SRC', '/tmp/hel')
    out = os.environ.get('TT', os.path.join(src, 'tt'))
    os.makedirs(out, exist_ok=True)
    H = pickle.load(open(os.path.join(src, 'work', 'houses.pkl'), 'rb'))
    rows = []
    for i, h in enumerate(H):
        rows.append({'ring': [[round(x, 2), round(z, 2)] for x, z in h['g'].exterior.coords], 'etak_id': str(i), 'tyyp': '20' if h['use'] in OUTSIDE or 910 <= h['use'] < 1000 or 1210 <= h['use'] < 1300 else '10',
                     'ads_lahiaa': f"{h['road']} {h['no']}".strip(), 'use': h['use'], 'year': h['year'], 'mat': h['mat'], 'n': min(h['n'] or 0, 40)})
    json.dump(rows, open(os.path.join(out, 'etak.json'), 'w'))
    f = os.path.join(out, 'osm.json')
    if not os.path.exists(f):
        json.dump({'b': [], 'p': []}, open(f, 'w'))
    print(len(rows), 'houses for tools/tartu/houses.py')


if __name__ == '__main__':
    main()
