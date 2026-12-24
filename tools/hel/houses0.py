"""Every house of the map from the cities' registers: its walls' line, storeys, year, use and facade material, and how high its walls
stand (until the roofs are measured, tools/hel/houses.py).

    python3 -I tools/hel/houses0.py        (1 minute; after ground.py; writes HEL_SRC/work/houses.pkl)

Helsinki's and Vantaa's own registers, the region's shared one for the strip of Espoo.
"""
import os
import pickle
import re
import sys

import numpy as np
import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import ground  # noqa: E402

# (tents over the Helsinki Thunder lap, in the register without a year)
GONE = [(1331, 8315), (1366, 8313), (1343, 8335)]
CONCRETE, BRICK, METAL, STONE, WOOD, GLASS, OTHER = 1, 2, 3, 4, 5, 6, 7
VAN = {'puu': WOOD, 'tiili': BRICK, 'betoni': CONCRETE, 'metallilevy': METAL, 'kivi': STONE, 'lasi': GLASS}
# Helsinki's older use codes in the building classification of 2018 (0110 a detached house ... 1911 an outbuilding)
USE = {'011': 110, '012': 111, '013': 110, '021': 112, '022': 112, '032': 121, '039': 121, '941': 1911, '931': 1910, '111': 310, '112': 311, '119': 319, '121': 320, '131': 320,
       '141': 330, '151': 400, '161': 500, '162': 511, '163': 512, '164': 513, '169': 590, '211': 610, '213': 610, '214': 610, '215': 610, '219': 610, '221': 620, '231': 810, '239': 620, '241': 640, '311': 710, '312': 710, '322': 712,
       '323': 713, '331': 720, '341': 730, '342': 730, '349': 730, '351': 740, '352': 740, '353': 741, '354': 744, '359': 749, '369': 790, '511': 820, '521': 830, '531': 840, '532': 841, '541': 890, '549': 890,
       '611': 1010, '613': 1011, '691': 910, '692': 920, '699': 919, '711': 1211, '712': 1211, '719': 1210, '721': 1310, '722': 1311, '729': 1319, '811': 1410, '819': 1419, '891': 1499, '892': 1490, '893': 1490, '899': 1499, '999': 1919}
KIND = {'Asuinrakennus': 0, 'Asuin- ja liikerakennus': 121, 'Liikerakennus': 319, 'Toimistorakennus': 400, 'Tehdas': 919, 'Pienteollisuusrakennus': 920, 'Opetusrakennus': 820, 'Päiväkoti': 810, 'Kirkko': 730,
        'Sairaala': 610, 'Palvelutalo': 620, 'Halli': 1210, 'Paikoitustalo': 513, 'Kauppa tai kioski': 319, 'Autotalli': 511}
SMALL = {'Varastorakennus', 'Vaja', 'Talousrakennus', 'Autotalli', 'Sauna', 'Muuntamo', 'Parakki', 'Käymälä', 'Vartiorakennus', 'Pukusuoja', 'Pumppaamo'}


def high(use, floors, area):
    """The walls' height for so many storeys of such a use."""
    n = floors or 0
    if use in (110, 111, 112, 210, 211):
        return (n or 1) * 2.8 + 0.5
    if use in (120, 121, 130, 620):
        return (n or 3) * 2.95 + 0.9
    if 310 <= use < 320 or 910 <= use < 1000 or 1210 <= use < 1300 or use in (512, 740, 741, 744, 749):
        return max(5.0 if area > 400 else 3.4, (n or 1) * 3.8 + (1.6 if area > 1500 else 0.4))
    if use == 730:
        return 9.0 if area > 250 else 6.0
    if use in (1910, 1911, 511, 1919):
        return 2.6 if area < 90 else 3.4
    return (n or (2 if area > 500 else 1)) * 3.5 + 0.8


def main():
    G = ground.Ground(np.load(f'{ground.WORK}/ground.npy', mmap_mode='r'))
    out = []

    def add(g, use, floors, year, mat, src, key, **more):
        for p in shapely.get_parts(shapely.make_valid(g)):
            if p.geom_type != 'Polygon' or p.area < 5:
                continue
            p = shapely.simplify(shapely.orient_polygons(p), 0.05)
            c = p.representative_point()
            if any(shapely.distance(p, shapely.Point(q)) < 1.0 for q in GONE):
                continue
            out.append({'g': p, 'use': use, 'n': floors, 'year': year, 'mat': mat, 'src': src, 'key': key, 'at': (c.x, c.y), **more})
    H = C.layer('rak_hel')
    for i, g in enumerate(H.g):
        p = {k: v[i] for k, v in H.p.items()}
        if p['tyyppi'] in ('Räystäs (stereo)', 'Maanalainen tila') or 'aanalai' in (p['tyyppi'] or ''):
            continue
        new = p.get('c_rakennusluokka')
        use = int(new) if new and new.isdigit() else USE.get(p.get('c_kayttark') or '', None)
        a = g.area
        if use is None:
            use = KIND.get(p['tyyppi'], 1911 if p['tyyppi'] in SMALL or a < 40 else 1919) or (110 if a < 260 else 121)
        y = (p.get('c_valmpvm') or '')[:4]
        add(g, use, p.get('i_kerrlkm') or 0, int(y) if y.isdigit() and int(y) > 1500 else 0, int(p['c_julkisivu']) if (p.get('c_julkisivu') or '').isdigit() else 0, 'H', p.get('vtj_prt') or str(p['id']), kind=p['tyyppi'], road=p.get('katunimi_suomi') or '', no=p.get('osoitenumero') or '')
    n = len(out)
    V = C.layer('rak_van')
    for i, g in enumerate(V.g):
        t, s = V.p['tyyppi'][i], V.p['tila'][i]
        if t not in ('rakennus', 'varasto', 'talousrakennelma', 'autotalli', 'muuntamo') or s == 'purettu':
            continue
        q = V.p['kayttotarkoitus'][i] or ''
        use = int(q[:4]) if q[:4].isdigit() else 1911 if t != 'rakennus' or g.area < 45 else 110 if g.area < 260 else 1919
        fl = V.p['kerrosluku'][i]
        y = (V.p['valmistumis_pvm'][i] or '')[:4]
        add(g, use, int(fl) if fl and fl.isdigit() else 0, int(y) if y.isdigit() else 0, VAN.get(V.p['julkisivumateriaali'][i], 0), 'V', V.p['vtj_prt'][i] or V.p['uuid'][i], kind=t, road=V.p['kadunnimi'][i] or '', no=V.p['osoitenumero'][i] or '',
            vol=float(V.p['tilavuus'][i] or 0), floor=float(V.p['kerrosala'][i] or 0))
    m = len(out)
    E = C.layer('rak_pks')
    for i, g in enumerate(E.g):
        if E.p['kunta'][i] in ('091', '092'):
            continue
        fl, y, a = E.p['kerrosten_lkm'][i], E.p['kavu'][i], g.area
        t = E.p['kayttarks'][i]
        use = {'Asuinrakennus': 110 if a < 260 else 121, 'Talousrakennus': 1911, 'Liikerakennus': 319, 'Yleinen rakennus': 820, 'Teollisuusrakennus': 920}.get(t, 1919)
        add(g, use, fl if fl and fl < 60 else 0, y if y and 1500 < y < 2030 else 0, E.p['julkisivu'][i] if E.p['julkisivu'][i] and E.p['julkisivu'][i] < 8 else 0, 'E', E.p['vtj_prt'][i] or '', kind=t, road=E.p['katu'][i] or '', no=str(E.p['osno1'][i] or ''))
    zone = shapely.union_all([C.box(i, j) for i, j in C.squares()])
    shapely.prepare(zone)
    out = [h for h in out if zone.intersects(h['g'])]
    for h in out:
        c = shapely.get_coordinates(h['g'])
        y = G.at(c)
        h['y'] = float(np.percentile(y, 15))
        h['low'] = float(y.min())
        area = h['g'].area
        h['h'] = high(h['use'], h['n'], area)
        if h.get('vol') and area > 20 and h['use'] not in (1911,):
            v = h['vol'] / area                                   # (the register's volume over the walls' own ground)
            if 0.75 * h['h'] < v < 1.6 * h['h']:
                h['h'] = max(2.4, v)
    pickle.dump(out, open(f'{ground.WORK}/houses.pkl', 'wb'))
    print(len(out), 'houses;', n, 'Helsinki,', m - n, 'Vantaa,', 'tallest', sorted([round(h['h']) for h in out])[-5:])


if __name__ == '__main__':
    main()
