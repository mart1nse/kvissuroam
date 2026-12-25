#!/usr/bin/env python3
"""Selver and Coop stores dressed in their brand's look (Martin, 2 Dec 2026: "Perhaps the gas station trick can be also
done with all the coop and selver stores? so you can take existing layout and add them to all coop and selvers, which do
not have a custom facade yet").

Usage:  CITY=tallinn python3 tools/realism/stores.py      (or CITY=tartu, the default)

Reads the store signs signs.py put on the map's buildings (public/data[/tln]/signs.json and the suburbs' sv/*.json:
kind 0, style 1 Selver, style 2 Coop / Konsum / Maksimarket; OpenStreetMap's shops), finds the building each is on and
writes public/data[/tln]/stores.json:
  st: [{ b: 0 Selver | 1 Coop, t: the sign's text, p: [x, y, z, yaw (deg), w, h] the sign,
         y0: the building's foot, w: [[ax, az, bx, bz, nx, nz, top], ...] its walls (outward normals, top in world y),
         f: the wall the sign is on (index into w), q: [x, z, yaw (deg)] or absent: the store's pylon by the road }]
src/world/stores.js builds the kit on approach and signs.js leaves out the plain sign and pylon where a kit stands.
Left out: stores in a building that holds other shops' signs too or is no store's size (a shopping centre, a block of
flats with a shop downstairs), stores dressed by hand (HAND below). A store near a race line (the Pirita-Kose lap by
900 m, the Audru circuit too since 9 Dec 2026, the other lines by 300 m) is marked `lap: 1`: stores.js builds it only while no lap or race runs and keeps it
while lapping. Run it again after signs.py.
"""
import glob, json, math, os, re, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world

ROOT = world.ROOT
S, G0 = world.S, world.G0
# (a word before the name is a store's own name: 'Mai Selver', 'Ranna Selver ABC'; 'Selveri apteek' is not a Selver)
BRAND = [(re.compile(r'^([\w-]+ )?selver(?!i)', re.I), 0), (re.compile(r'^([\w-]+ )?(coop|konsum|maksimarket)', re.I), 1)]
BRANDS, PYLON = ['selver', 'coop'], (1, 2)
RIGA = world.CITY == 'riga'
if RIGA:                    # (24 Dec 2026: Rimi, Maxima and Lidl; no kit on a house of flats, in the Old Town or in a shopping centre)
    BRAND = [(re.compile(r'^rimi', re.I), 2), (re.compile(r'^maxima', re.I), 3), (re.compile(r'^lidl', re.I), 4)]
    BRANDS, PYLON = ['selver', 'coop', 'rimi', 'maxima', 'lidl'], (4, 5, 6)
OTHERS = r'centrs|akropole|domina|alfa|spice|origo|galerija|molls?\b|depo|jysk|euronics|sportland|k-?senukai|kurši' if RIGA else r'keskus|park|lidl|rimi|maxima|prisma|decathlon|sportland|euronics|rademar|hemtex|sinsay'

# dressed by hand already: [x, z] of the store
HAND = {
    'riga': [],
    'rapla': [
        [-369.0, 3664.0],      # Konsum Ehituskeskus on Jaama (src/world/rpl/jaama.js)
    ],
    'parnu': [],
    'tallinn': [
        [-1090.0, 90.0],       # Pirita Selver (selver.js)
        [-1950.0, 6850.0],     # Peetri Selver (peetriselver.js)
    ],
    'tartu': [
        [550.0, 500.0],        # Coop Konsum Kvissentali (coop.js)
    ],
}
# stores the map has no wall sign for: [x, y, z, yaw (deg), w, h, text], the sign as signs.py would put it
EXTRA = {
    'parnu': [[5664.2, 9.0, 3878.9, -134.2, 6.0, 1.4, 'Mai Selver']],       # Mai Selver, its front to the car park
}
LINES = {'riga': [('bikernieki.json', 300)], 'rapla': [('rapla.json', 300)], 'parnu': [('audru.json', 900)], 'tallinn': [('pirita.json', 900)], 'tartu': [('track.json', 300), ('raadi.json', 300)]}


def brand_of(text):
    for rx, b in BRAND:
        if rx.search(text): return b
    return None


bcache = {}
def houses(sx, sz):
    if (sx, sz) not in bcache:
        try: bcache[(sx, sz)] = world.buildings(sx, sz)[0]
        except FileNotFoundError: bcache[(sx, sz)] = []
    return bcache[(sx, sz)]


def around(x, z, fn):
    sx, sz = int((x - G0) // S), int((z - G0) // S)
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            yield from fn(sx + dx, sz + dz)


def seg_d(px, pz, w):
    ax, az, bx, bz = w[0], w[1], w[2], w[3]
    dx, dz = bx - ax, bz - az
    L2 = dx * dx + dz * dz
    t = 0 if L2 < 1e-9 else max(0, min(1, ((px - ax) * dx + (pz - az) * dz) / L2))
    return math.hypot(ax + dx * t - px, az + dz * t - pz)


def main():
    sg = json.load(open(os.path.join(world.DATA, 'signs.json')))
    st = sg.get('stride', 9)
    lists = [(a, sg['texts']) for a in sg['sectors'].values()]
    for f in sorted(glob.glob(os.path.join(world.DATA, 'sv', '*.json'))):
        own = json.load(open(f)).get('signs')
        if own: lists.append((own['list'], own['texts']))
    walls_signs, pylons, stores = [], [], []
    for e in EXTRA.get(world.CITY, []): walls_signs.append((e[0], e[2], e[6], [0] + e[:6]))
    for a, T in lists:
        for i in range(0, len(a), st):
            text = T[a[i + 7]]
            if a[i] == 0: walls_signs.append((a[i + 1], a[i + 3], text, a[i:i + 7]))
            if a[i] == 1 and a[i + 8] in PYLON and brand_of(text) is not None: pylons.append((a[i + 1], a[i + 3], a[i + 4], brand_of(text)))
    lines = []
    for f, r in LINES[world.CITY]:
        lines.append((np.array(json.load(open(os.path.join(ROOT, 'src', 'race', f)))['pts'], float), r))
    hand = np.array(HAND[world.CITY], float)
    # each sign's building: the one with a wall nearest the sign
    def building_of(x, z):
        best = None
        for B in around(x, z, houses):
            if not (B['x0'] - 2 < x < B['x1'] + 2 and B['z0'] - 2 < z < B['z1'] + 2): continue
            for k, w in enumerate(B['walls']):
                d = seg_d(x, z, w)
                if best is None or d < best[0]: best = (d, B, k)
        if best and best[0] < 1.5 and best[1]['area'] >= 150: return best
        # (the sign on a small part of the store, a porch or a raised roof light: the big part beside it)
        big = None
        for B in around(x, z, houses):
            if B['area'] < 150 or not (B['x0'] - 8 < x < B['x1'] + 8 and B['z0'] - 8 < z < B['z1'] + 8): continue
            for k, w in enumerate(B['walls']):
                d = seg_d(x, z, w)
                if d < 6 and (big is None or d < big[0]): big = (d, B, k)
        return big
    by_building = {}
    for x, z, text, raw in walls_signs:
        r = building_of(x, z)
        if not r: continue
        key = (r[1]['sx'], r[1]['sz'], r[1]['bq'], round(r[1]['x0'], 1), round(r[1]['z0'], 1))
        by_building.setdefault(key, (r[1], []))[1].append((x, z, text, raw, r[2]))
    skipped = {'shared': 0, 'size': 0, 'hand': 0, 'twice': 0}
    out = []
    for key, (B, signs) in by_building.items():
        mine = [s for s in signs if brand_of(s[2]) is not None]
        if not mine: continue
        others = {s[2].lower() for s in signs if brand_of(s[2]) is None and s[2].lower() not in ('benu', 'apotheka', 'südameapteek', 'euroapteek')}
        if os.environ.get('WHY'): print('WHY', mine[0][2], round(B['h'], 1), round(B['area']), len(B['walls']), sorted(others)[:6])
        # (a café or a pizza kiosk inside is fine; a shopping centre or a row of shops is not)
        if len(others) > 2 or any(re.search(OTHERS, o) for o in others):
            skipped['shared'] += 1; continue
        # (a low hall whose flat roof reads its eaves a little low counts too: two Konsums in Pärnu, 5 Dec)
        if not ((2.8 <= B['eaves'] <= 12 or (2.2 <= B['eaves'] and B['h'] <= 8)) and 150 <= B['area'] <= 12000) or len(B['walls']) > 80: skipped['size'] += 1; continue
        if RIGA and (B['h'] > 14 or B['area'] < 500 or math.hypot((B['x0'] + B['x1']) / 2 - 500, (B['z0'] + B['z1']) / 2 - 300) < 1100): skipped['size'] += 1; continue      # (its foot is 2 m under the ground)
        x, z, text, raw, k = max(mine, key=lambda s: s[3][5])          # the biggest of its signs
        cx, cz = (B['x0'] + B['x1']) / 2, (B['z0'] + B['z1']) / 2
        if len(hand) and np.hypot(hand[:, 0] - cx, hand[:, 1] - cz).min() < 120: skipped['hand'] += 1; continue
        b = brand_of(text)
        e = {'b': b, 't': text, 'p': [round(v, 2) for v in raw[1:7]], 'y0': round(float(B['base']), 2),
             'w': [[round(float(w[0]), 2), round(float(w[1]), 2), round(float(w[2]), 2), round(float(w[3]), 2), round(float(w[4]), 3), round(float(w[5]), 3),
                    round(float(B['base'] + min(w[6], B['eaves'] + 0.3 if B['eaves'] > 0.6 * B['h'] else w[6])), 2)] for w in B['walls']],
             'f': int(k)}
        q = [p for p in pylons if p[3] == b and math.hypot(p[0] - cx, p[1] - cz) < 120]
        if q:
            p = min(q, key=lambda p: math.hypot(p[0] - cx, p[1] - cz))
            e['q'] = [round(p[0], 2), round(p[1], 2), round(p[2], 1)]
        if any(np.hypot(L[:, 0] - cx, L[:, 1] - cz).min() < r for L, r in lines): e['lap'] = 1
        e['c'] = [round(cx, 1), round(cz, 1)]
        out.append(e)
    path = os.path.join(world.DATA, 'stores.json')
    json.dump({'brands': BRANDS, 'st': out}, open(path, 'w'), ensure_ascii=False, separators=(',', ':'))
    many = ', '.join(f'{n} {b}' for b, n in ((b, sum(e['b'] == i for e in out)) for i, b in enumerate(BRANDS)) if n)
    print(f"{world.CITY}: {len(out)} stores ({many}, "
          f"{sum(1 for e in out if 'q' in e)} with a pylon, {sum(1 for e in out if e.get('lap'))} by a lap), left out {skipped}; {os.path.getsize(path)} bytes")
    for e in out: print('   ', e['t'], e['c'], len(e['w']), 'walls', 'lap' if e.get('lap') else '')


if __name__ == '__main__':
    main()
