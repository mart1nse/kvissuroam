"""The land register's buildings (VZD, Kadastra informācijas sistēma, CC BY 4.0) on the map: outline, use, storeys, year, what the walls and the roof are of, address.

    python3 -I tools/riga/register.py            (2 minutes; after fetch.py register; writes RIGA_SRC/work/register.pkl)

A list of dicts: g (outline, game metres), code, name, use (the classifier's four figures: 1110 a house for one family, 1122 flats, 1230 trade ...), n, under
(storeys over and under the ground), year, wall, roof (the register's words), walls (0 what the game's tools know them by: MAT), road, no.
"""
import glob
import os
import pickle
import re
import sys
from collections import Counter
from multiprocessing import get_context

import numpy as np
import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

ITEM = re.compile(r'<BuildingItemData>(.*?)</BuildingItemData>', re.S)
ELEM = re.compile(r'<ConstructionDataList>(.*?)</ConstructionDataList>', re.S)
CONCRETE, BRICK, METAL, STONE, WOOD, GLASS, OTHER = 1, 2, 3, 4, 5, 6, 7
one = lambda t, s: (m.group(1) if (m := re.search(f'<{t}>([^<]*)</{t}>', s)) else '')


def mat(w):
    w = w.lower()
    if 'koka' in w and 'mūr' not in w or 'koks' in w or 'guļb' in w:
        return WOOD
    if 'paneļ' in w or 'betona' in w or 'betons' in w or 'gāzbetona' in w or 'bloku' in w or 'bloki' in w:
        return CONCRETE
    if 'ķieģ' in w or 'mūr' in w:
        return BRICK
    if 'metāl' in w or 'skārd' in w or 'sendviča' in w:
        return METAL
    if 'stikl' in w:
        return GLASS
    if 'akmen' in w or 'dolom' in w:
        return STONE
    return OTHER if w else 0


def words(a):
    """One register file's buildings among the codes wanted."""
    f, want = a
    out = {}
    tail = ''
    with open(f, encoding='utf-8') as fh:
        while True:
            t = fh.read(16_000_000)
            if not t:
                break
            t = tail + t
            end = 0
            for m in ITEM.finditer(t):
                end = m.end()
                s = m.group(1)
                code = one('BuildingCadastreNr', s)
                if code not in want:
                    continue
                e = {}
                for c in ELEM.findall(s):
                    e.setdefault(one('BuildingElementName', c), []).append(', '.join(re.findall(r'<MaterialKindName>([^<]*)<', c)))
                num = lambda v: int(float(v)) if re.fullmatch(r'\d+(\.\d+)?', v) else 0
                wall = next((' / '.join(v) for k, v in e.items() if k.startswith('Sienas') or 'sien' in k.lower()), '')
                roof = next((' / '.join(v) for k, v in e.items() if k.startswith('Jumta segums')), '')
                out[code] = dict(name=one('BuildingName', s), use=one('BuildingUseKindId', s), n=num(one('BuildingGroundFloors', s)), under=num(one('BuildingUndergroundFloors', s)), year=num(one('BuildingExploitYear', s)), wall=wall, roof=roof,
                                 matk=one('BuildingMaterialKindName', s), kind=one('BuildingKindName', s), area=num(one('BuildingConstrArea', s)), gone=bool(one('NotExist', s)))
            tail = t[end:]
    return out


def addresses(a):
    f, want = a
    out = {}
    t = open(f, encoding='utf-8').read()
    for m in re.finditer(r'<AddressItemData>(.*?)</AddressItemData>', t, re.S):
        s = m.group(1)
        code = one('ObjectCadastreNr', s)
        if code in want:
            out[code] = (one('Street', s), one('House', s))
    return out


def main():
    import pyogrio
    b = C.outline().buffer(700).bounds
    box = (b[0] + C.E0, C.N0 - b[3], b[2] + C.E0, C.N0 - b[1])
    G, K, T = [], [], []
    for f in sorted(glob.glob(f'{C.SRC}/kad/*_shp/*/KKBuilding.shp')):
        m, _, g, d = pyogrio.raw.read(f, columns=['CODE', 'OBJECTCODE'], bbox=box)
        if len(g):
            G += list(C.to_game(shapely.from_wkb(g))); K += [str(v) for v in d[0]]; T += [str(v) for v in d[1]]
    print(len(G), 'outlines', Counter(T).most_common(6), flush=True)
    want = set(K)
    muni = sorted({os.path.basename(f)[:7] for f in glob.glob(f'{C.SRC}/kad/*_shp.zip')})
    F = [f for m in muni for f in glob.glob(f'{C.SRC}/kad/building/Building/{m}_*/*.xml')]
    A = [f for m in muni for f in glob.glob(f'{C.SRC}/kad/address/*/{m}_*/*.xml')]
    R, W = {}, {}
    with get_context('fork').Pool(3) as pool:
        for r in pool.imap_unordered(words, [(f, want) for f in sorted(F, key=lambda f: -os.path.getsize(f))]):
            R.update(r)
        for r in pool.imap_unordered(addresses, [(f, want) for f in A]):
            W.update(r)
    out = []
    for g, k in zip(G, K):
        r = R.get(k)
        if r is None or r['gone']:
            continue
        a = W.get(k, ('', ''))
        out.append(dict(g=g if g.is_valid else shapely.make_valid(g), code=k, road=a[0], no=a[1], mat=mat(r['wall'] or r['matk']), **r))
    pickle.dump(out, open(C.work('register.pkl'), 'wb'), 5)
    print(len(out), 'buildings;', sum(r['gone'] for r in R.values()), 'told as gone,', len(want) - len(R), 'without words;', sum(bool(r['road']) for r in out), 'with an address')
    for k in ('use', 'n', 'mat', 'roof', 'wall', 'matk'):
        print(k, Counter(r[k] for r in out).most_common(28))
    print('years', np.percentile([r['year'] for r in out if r['year']], [1, 10, 25, 50, 75, 90, 99]))


if __name__ == '__main__':
    main()
