#!/usr/bin/env python3
"""The house walls that face Rapla's main roads and the streets of its centre, for src/world/prn/roadfronts.js (which
reads the city's own fronts.json): python3 tools/rpl/roadfronts.py OSM.json [OUT=public/data/rpl/fronts.json]

Rapla's copy of tools/prn/roadfronts.py (see there for the rules). OSM.json: {'ways': [{'p': [[x, z]...], 't': tags}]}
in game metres (tools/rpl/plan.py reads the same file). Roads: secondary/tertiary on the whole map (Tallinna mnt,
Viljandi mnt, the roads out), every street in the centre (church to Okta Centrum) and round the station (Jaama).
Different from Pärnu's: a base number is used by several separate blocks of a map square here, so a base's fronts
are split into houses by where they stand (walls within 14 m of each other), each with its own colour.
Left out: the blocks a hand-made place paints (every `'sx_sz', base` in src/world/rpl/*.js), store and fuel station
buildings, walls under 3 m long or 2.4 m high or over 45 m long, blocks over 13.5 m high off the shop street.
Each house: [sec, base, x, z, r, colour 0xRRGGBB, eaves, style, [[mx, mz, nx*100, nz*100] per front wall]]
style: 0 town plaster, 1 shop street (glass ground floor), 2 board house, 3 brick."""
import json, math, os, re, sys, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'realism'))
os.environ['CITY'] = 'rapla'
import world  # noqa

ROOT = os.path.join(HERE, '..', '..')
osm = json.load(open(sys.argv[1]))
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'public/data/rpl/fronts.json')
G0, S = world.G0, world.S

CENTRE = (-3100, -2350, 1300, 2900)          # x0 x1 z0 z1: Tallinna mnt from the shops in the north to Okta Centrum
RESORT = (-750, -250, 3150, 3750)            # round the station (Jaama)
SHOPS = (-2900, -2650, 1450, 2250)           # Tallinna mnt through the centre: glass ground floors
TOWN = (-4000, 2000, 0, 5000)
inside = lambda b, x, z: b[0] < x < b[1] and b[2] < z < b[3]
MAIN = {'trunk', 'primary', 'secondary', 'tertiary', 'trunk_link', 'primary_link', 'secondary_link', 'tertiary_link'}
STREET = {'residential', 'living_street', 'pedestrian', 'unclassified'}

segs, shopseg = [], []
for w in osm['ways']:
    t = w.get('t', {}); h = t.get('highway')
    if not h or t.get('tunnel') or t.get('bridge'): continue
    p = w['p']
    for a, b in zip(p, p[1:]):
        mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if not inside(TOWN, mx, mz): continue
        if h in MAIN or (h in STREET and (inside(CENTRE, mx, mz) or inside(RESORT, mx, mz))):
            segs.append((a[0], a[1], b[0], b[1]))
            shopseg.append(inside(SHOPS, mx, mz) and (h in MAIN or h == 'pedestrian'))
segs = np.array(segs); shopseg = np.array(shopseg)
print('road pieces', len(segs))

# blocks a hand-made place paints or colours: every base after its square key in src/world/rpl/*.js
hand = set()
for f in glob.glob(os.path.join(ROOT, 'src/world/rpl/*.js')):
    if f.endswith('roadfronts.js'): continue
    src = open(f).read(); key = None
    for m in re.finditer(r"'(-?\d+_-?\d+)'(\s*,\s*(-?\d+))?|base:\s*(-?\d+)", src):
        if m.group(1):
            key = m.group(1)
            if m.group(3): hand.add((key, int(m.group(3))))
        elif key: hand.add((key, int(m.group(4))))
print('hand-made blocks left out', len(hand))

boxes = []                                    # store and fuel station buildings
for name in ('stores', 'fuel'):
    try: d = json.load(open(os.path.join(ROOT, f'public/data/rpl/{name}.json')))
    except FileNotFoundError: continue
    for s in d.get('st', []):
        ws = s.get('w') or (s.get('s') or {}).get('w') or []
        if not ws: continue
        xs = [v for q in ws for v in (q[0], q[2])]; zs = [v for q in ws for v in (q[1], q[3])]
        boxes.append((min(xs) - 3, max(xs) + 3, min(zs) - 3, max(zs) + 3))

walls = json.load(open(os.path.join(ROOT, 'public/data/rpl/walls.json')))['sectors']

def road_in_front(mx, mz, nx, nz):
    """distance to the nearest road piece in front of a wall's middle, and whether it is a shop street"""
    ax, az, bx, bz = segs[:, 0], segs[:, 1], segs[:, 2], segs[:, 3]
    dx, dz = bx - ax, bz - az; L2 = dx * dx + dz * dz + 1e-9
    t = np.clip(((mx - ax) * dx + (mz - az) * dz) / L2, 0, 1)
    px, pz = ax + t * dx - mx, az + t * dz - mz
    d = np.hypot(px, pz) + 1e-9
    ok = (d > 3) & (d < 32) & ((px * nx + pz * nz) / d > 0.7)
    if not ok.any(): return None
    i = np.flatnonzero(ok)[np.argmin(d[ok])]
    return float(d[i]), bool(shopseg[i])

houses = []
for sx in range(int((TOWN[0] - G0) // S), int((TOWN[1] - G0) // S) + 1):
    for sz in range(int((TOWN[2] - G0) // S), int((TOWN[3] - G0) // S) + 1):
        try: H, pq, nq, cq, kind, base = world.read_sector(sx, sz)
        except FileNotFoundError: continue
        key = f'{sx}_{sz}'; ox, oz = G0 + sx * S, G0 + sz * S
        P = np.stack([pq[:, 0] * 0.05 + ox, pq[:, 1] * 0.01, pq[:, 2] * 0.05 + oz], 1).reshape(-1, 3, 3)
        k = kind.reshape(-1, 3)[:, 0]; b = base.reshape(-1, 3)[:, 0]; n = nq.reshape(-1, 3, 3)[:, 0] / 127.0
        upright = (k != 1) & (np.abs(n[:, 1]) < 0.3)
        cols = walls.get(key, [])
        for bb in sorted(set(b[upright].tolist())):
            if (key, bb) in hand: continue
            ids = np.flatnonzero(upright & (b == bb))
            # planes as the game finds them (houseskin.js wallPlanes)
            groups = []
            for i in ids:
                nx, nz = n[i, 0], n[i, 2]; l = math.hypot(nx, nz) or 1; nx /= l; nz /= l
                d = P[i, 0, 0] * nx + P[i, 0, 2] * nz
                for g in groups:
                    if g[0] * nx + g[1] * nz > 0.996 and abs(g[2] - d) < 0.3: g[3].append(i); break
                else: groups.append([nx, nz, d, [i]])
            fronts, shop, ylo, yhi = [], 0, 1e9, -1e9
            for nx, nz, d, tl in groups:
                ux, uz = nz, -nx
                pts = P[tl].reshape(-1, 3)
                s = pts[:, 0] * ux + pts[:, 2] * uz
                L = s.max() - s.min()
                h = pts[:, 1].max() - pts[:, 1].min()
                if L < 3 or h < 2.4 or L > 45: continue
                sm = (s.max() + s.min()) / 2
                mx, mz = nx * d + ux * sm, nz * d + uz * sm
                if any(bx0 < mx < bx1 and bz0 < mz < bz1 for bx0, bx1, bz0, bz1 in boxes): continue
                r = road_in_front(mx, mz, nx, nz)
                if not r: continue
                fronts.append((mx, mz, nx, nz, L, float(pts[:, 1].min()), float(pts[:, 1].max()), int(r[1])))
            if not fronts: continue
            # one base number, several blocks: fronts within 14 m of each other are one house
            left = list(range(len(fronts))); clusters = []
            while left:
                grp = [left.pop()]
                grew = True
                while grew:
                    grew = False
                    for j in left[:]:
                        if any(math.hypot(fronts[j][0] - fronts[g][0], fronts[j][1] - fronts[g][1]) < 14 + (fronts[j][4] + fronts[g][4]) / 2 for g in grp):
                            grp.append(j); left.remove(j); grew = True
                clusters.append([fronts[g] for g in grp])
            for fr in clusters:
                cx = sum(f[0] * f[4] for f in fr) / sum(f[4] for f in fr); cz = sum(f[1] * f[4] for f in fr) / sum(f[4] for f in fr)
                rad = max(math.hypot(f[0] - cx, f[1] - cz) + f[4] / 2 for f in fr) + 2
                # the block's colour: the survey's entry for this base nearest the fronts
                col, best = 0xd8d4cc, 1e9
                for j in range(0, len(cols), 4):
                    if cols[j] != bb: continue
                    dd = math.hypot(cols[j + 1] / 10 + ox - cx, cols[j + 2] / 10 + oz - cz)
                    if dd < best: best, col = dd, cols[j + 3] & 0xffffff
                eaves = max(f[6] for f in fr) - min(f[5] for f in fr)
                shop = sum(f[7] for f in fr)
                rr, gg, bl = col >> 16, (col >> 8) & 255, col & 255
                if rr > gg + 25 and rr > bl + 35 and rr + gg + bl < 420: style = 3
                elif shop and eaves > 5.5: style = 1
                elif eaves < 7.5 and not inside(SHOPS, cx, cz): style = 2
                else: style = 0
                if style in (0, 3) and eaves > 13.5: continue      # panel blocks: the map's own windows are near enough, and their walls are big pictures
                houses.append([key, int(bb), round(cx, 1), round(cz, 1), round(rad, 1), col, round(eaves, 1), style,
                               [[round(f[0], 1), round(f[1], 1), round(f[2] * 100), round(f[3] * 100)] for f in fr]])
print('houses', len(houses), 'front walls', sum(len(h[8]) for h in houses), 'styles', [sum(h[7] == s for h in houses) for s in range(4)])
json.dump({'credit': 'house blocks: Maa- ja Ruumiamet LOD2; roads: OpenStreetMap contributors', 'h': houses}, open(OUT, 'w'), separators=(',', ':'))
print('wrote', OUT, os.path.getsize(OUT) // 1024, 'kB')
