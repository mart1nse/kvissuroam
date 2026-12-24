"""What each polygon of Helsinki's register of public areas (YLRE) is to the game: carriageway, pavement, lawn, a bed of shrubs, rock ...

`classes()` gives three lists as long as the layer: the role, what a wheel meets there (0 grass, 1 paved, 2 gravel, 3 earth, 4 water)
and, for what is paved, what it is laid of (src/world/tln/pave.js: 0 slabs, 1 pavers, 2 setts, 3 large stone slabs, 4 tarmac, 5 gravel).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

GRASS, PAVED, GRAVEL, EARTH, WATER = 0, 1, 2, 3, 4
SLABS, PAVERS, SETTS, STONE, TARMAC, LOOSE = 0, 1, 2, 3, 4, 5

LAID = {TARMAC: ('Asfalttibetoni', 'Valuasfaltti', 'Sirotepintaus', 'Kumi', 'Kumigranulaattavalu', 'Katso lisätieto kenttä'),
        PAVERS: ('Betonikivi', 'Betoni - valettu', 'Maatiili', 'Reikäkivi', 'Nurmikivi'),
        SLABS: ('Betonilaatta', 'Betonielementti'),
        STONE: ('Graniittilaatta', 'Luonnonkivilaatta', 'Kalkkikivi'),
        SETTS: ('Noppakivi', 'Nupukivi', 'Kenttäkivi', 'Mukulakivi', 'Luonnonkivi', 'Seulanpääkivi', 'Graniittikivi'),
        LOOSE: ('Kivituhka', 'Sora', 'Hiekka', 'Sepeli', 'Murske', 'Makadami', 'Kuorikate', 'Turvahake', 'Pururata', 'Kivi, murske')}


def laid(m):
    m = m or ''
    for k, names in LAID.items():
        if any(m == n or m.startswith(n + ',') or m.startswith(n + ' -') for n in names):
            return k
    return None


# (main kind, kind) -> role; None: the main kind alone
ROLE = {
    ('Ajorata', 'Ajorata'): 'drive', ('Ajorata', 'Ajorata, muu'): 'drive', ('Ajorata', 'Pysäköintialue'): 'lot', ('Ajorata', 'Tonttiliittymä'): 'drop',
    ('Ajorata', 'Koroke'): 'isle', ('Ajorata', None): 'isle',
    ('Kevyt liikenne', 'Puistokäytävät'): 'path', ('Kevyt liikenne', 'Polku'): 'trail', ('Kevyt liikenne', 'Ratsastusreitit'): 'trail',
    ('Kevyt liikenne', 'Portaat'): 'stairs', ('Kevyt liikenne', None): 'walk',
    ('Muu rakenneosa', None): 'strip', ('Muu rakenneosa', 'Juuristoritilä'): 'walk',
    ('Nurmikot ja niityt', 'Nurmikko'): 'lawn', ('Nurmikot ja niityt', 'Ruovikko'): 'reed', ('Nurmikot ja niityt', None): 'meadow',
    ('Puut, pensaat ja köynnökset', None): 'bed', ('Kukkakasvit', None): 'bed',
    ('Muut alueet', 'Metsä'): 'wood', ('Muut alueet', 'Avokallio'): 'rock', ('Muut alueet', 'Pelto'): 'field', ('Muut alueet', 'Viljelyspalstat'): 'plots',
    ('Muut alueet', 'Hiekkaranta'): 'sand', ('Muut alueet', 'Merivesi-alue'): 'water', ('Muut alueet', 'Joki/puro'): 'water', ('Muut alueet', 'Lammikko'): 'water',
    ('Muut alueet', None): 'rough',
    ('Kentät', None): 'play', ('Silta', None): 'deck', ('Varusteet', 'Tukimuuri'): 'wall', ('Varusteet', 'Rantamuurit'): 'wall', ('Varusteet', 'Melumuuri'): 'wall',
    ('Varusteet', 'Rantakiveys'): 'rock', ('Varusteet', 'Laiturit, aallonmurtajat'): 'pier',
}


def classes():
    L = C.layer('ylre')
    role, surf, pav = [], [], []
    for a, b, m in zip(L.p['paatyyppi'], L.p['alatyyppi'], L.p['materiaali']):
        r = 'deck' if 'Silta' in (b or '') else ROLE.get((a, b)) or ROLE.get((a, None)) or 'other'
        k = laid(m)
        if r in ('drive', 'lot', 'drop', 'walk', 'stairs'):
            k = TARMAC if k is None else k
            s = GRAVEL if k == LOOSE else PAVED
        elif r in ('path', 'trail', 'play'):
            k = LOOSE if k is None and (r != 'play' or m in (None, 'Ei tiedossa')) else k
            s = GRASS if k is None else GRAVEL if k == LOOSE else PAVED
        elif r in ('isle', 'strip'):
            k = SETTS if k is None and m in (None, 'Ei tiedossa') and r == 'isle' else k
            s = GRASS if k is None else GRAVEL if k == LOOSE else PAVED
        elif r == 'sand':
            s = EARTH
        elif r == 'rock':
            s = EARTH
        elif r == 'water':
            s = WATER
        elif r == 'pier':
            s, k = PAVED, k or TARMAC
        else:
            s, k = GRASS, None
        role.append(r)
        surf.append(s)
        pav.append(-1 if k is None else k)
    return np.array(role), np.array(surf, 'uint8'), np.array(pav, 'int8')
