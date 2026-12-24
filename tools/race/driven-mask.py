#!/usr/bin/env python3
"""The most-driven squares of each city as a small picture the ground reads (the richer look, ?rich=1).

Martin, 17 Dec 2026, of the open fields' litter: "perhaps consult the heatmap. check the most driven roads and at least
make the edges of these roads get the nice grass?". The live /stats heat map (250 m squares, seconds driven, all days)
says where players drive; the squares that hold most of it get the field litter on their grass (the road verges, the
lawns and fields beside them), the laps' areas and the map spots keep their own masks on top.

  python3 tools/race/driven-mask.py            fetch the live stats and bake all three cities
  python3 tools/race/driven-mask.py FILE.json  bake from a saved /api/stats?days=all answer
  python3 tools/race/driven-mask.py hameenlinna | helsinki   the hidden cities: their whole map, no heat map

Writes <city data>/driven.png (R: how much litter, G: how wild: no bare earth, molehills or flowers towards the town
centre, where the grass is a kept lawn) and driven.json (its frame). Two pixels a square (125 m), a few KB. Run it again
now and then: the players' roads move as new places come.
"""
import json, os, sys, urllib.request
import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
HEAT = 250.0
PX = 2                                    # pixels a square
# city: (data dir, stats key, squares kept, town centre (x, z), centre's lawn radius, wild from)
CITIES = {
    'tartu': ('public/data', ('total', 'heat'), 300, (1430.0, 2860.0), 1300.0, 3000.0),
    'tallinn': ('public/data/tln', ('heatTln',), 300, (-5694.0, 2905.0), 1500.0, 4000.0),
    'parnu': ('public/data/prn', ('heatPrn',), 150, (2729.5, 1796.0), 800.0, 2200.0),
}
# and the grass round the big map's spots whole out to 350 m (Martin, 17 Dec 2026, of the lawn behind Tallinn's TV
# tower: "extend nice grass behind the tv tower"); their own areas (SPOTS in src/world/trackwoods.js) reach 160 m
SPOTS = {
    'tartu': [(3426.2, 749.1)],
    'tallinn': [(-5694, 2905), (-6098, 1238), (-3060, 2790.5), (-2135, 2124), (2274, -1130), (-2650, 5395), (-9526, 22.2),
                (-9157.8, 8413.2), (-12498.7, 6370.1), (-5238.9, 1863.2), (-4618, 3460)],
    'parnu': [(2726.5, 3051), (2729.5, 1796)],
}
SPOT_R = (350.0, 550.0)
# (data dir, town centre, centre's lawn radius, wild from)
WHOLE = {'hameenlinna': ('public/data/hml', (2560.0, 930.0), 900.0, 2200.0), 'helsinki': ('public/data/hel', (100.0, 9900.0), 2600.0, 5200.0)}


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bake(city, stats):
    data, key, keep, centre, r0, r1 = CITIES[city]
    h = stats
    for k in key:
        h = h[k]
    meta = json.load(open(os.path.join(ROOT, data, 'meta.json')))
    co = meta['coarse']
    cells = {}
    for k, s in h.items():
        cx, cz = map(int, k.split(','))
        x, z = cx * HEAT, cz * HEAT
        if x < co['x0'] or z < co['z0'] or x + HEAT > co['x1'] or z + HEAT > co['z1']:
            continue                       # (outside the map: nothing there to lay it on)
        cells[(cx, cz)] = s
    v = sorted(cells.values(), reverse=True)
    T = v[min(keep, len(v)) - 1]
    pick = {c: smooth(T / 3, T, s) for c, s in cells.items() if s >= T / 3}
    total = sum(cells.values())
    print(f'{city}: {len(pick)} squares, {sum(cells[c] for c in pick) / total:.0%} of the driving ({total / 3600:.0f} h)')
    xs = [c[0] for c in pick]; zs = [c[1] for c in pick]
    for x, z in SPOTS[city]:
        xs += [int((x - SPOT_R[1]) // HEAT), int((x + SPOT_R[1]) // HEAT)]
        zs += [int((z - SPOT_R[1]) // HEAT), int((z + SPOT_R[1]) // HEAT)]
    c0, c1, r0c, r1c = min(xs) - 1, max(xs) + 2, min(zs) - 1, max(zs) + 2
    W, H = (c1 - c0) * PX, (r1c - r0c) * PX
    w = np.zeros((H, W), np.float32)
    for (cx, cz), a in pick.items():
        x, z = (cx - c0) * PX, (cz - r0c) * PX
        w[z:z + PX, x:x + PX] = max(w[z, x], a)
    # (soft edges: a 3 x 3 mean, a square's full weight kept inside)
    p = np.pad(w, 1)
    w = np.maximum(w * 0.85, sum(p[1 + dz:1 + dz + H, 1 + dx:1 + dx + W] for dz in (-1, 0, 1) for dx in (-1, 0, 1)) / 9)
    # towards the town centre less of it and no wildness: a park's lawn, not a field
    gx = (c0 * HEAT) + (np.arange(W) + 0.5) * HEAT / PX
    gz = (r0c * HEAT) + (np.arange(H) + 0.5) * HEAT / PX
    d = np.hypot(gx[None, :] - centre[0], gz[:, None] - centre[1])
    w *= 0.5 + 0.5 * smooth(r0 * 0.6, r1, d)
    wild = smooth(r0, r1, d)
    for x, z in SPOTS[city]:
        ds = np.hypot(gx[None, :] - x, gz[:, None] - z)
        w = np.maximum(w, 1 - smooth(SPOT_R[0], SPOT_R[1], ds))
    img = np.zeros((H, W, 3), np.uint8)
    img[..., 0] = np.round(np.clip(w, 0, 1) * 255)
    img[..., 1] = np.round(wild * 255)
    Image.fromarray(img).save(os.path.join(ROOT, data, 'driven.png'))
    json.dump({'x0': c0 * HEAT, 'z0': r0c * HEAT, 'w': W * HEAT / PX, 'h': H * HEAT / PX, 'n': [W, H], 'squares': len(pick)},
              open(os.path.join(ROOT, data, 'driven.json'), 'w'))
    print(f'  {W} x {H} px over {W * HEAT / PX / 1000:.1f} x {H * HEAT / PX / 1000:.1f} km')


def whole(data, centre, r0, r1):
    """A city with no heat map yet (Hämeenlinna, hidden behind ?fin=1 and sending no stats): the field's litter on the
    grass of the whole map (Martin, 21 Dec 2026: "Regular land needs perhaps some realism all over?"), a kept lawn's
    share of it and no wildness round the town centre, as the other cities have towards theirs."""
    co = json.load(open(os.path.join(ROOT, data, 'meta.json')))['coarse']
    c0, c1 = int(co['x0'] // HEAT), int(-(-co['x1'] // HEAT)); r0c, r1c = int(co['z0'] // HEAT), int(-(-co['z1'] // HEAT))
    W, H = (c1 - c0) * PX, (r1c - r0c) * PX
    gx = (c0 * HEAT) + (np.arange(W) + 0.5) * HEAT / PX
    gz = (r0c * HEAT) + (np.arange(H) + 0.5) * HEAT / PX
    d = np.hypot(gx[None, :] - centre[0], gz[:, None] - centre[1])
    img = np.zeros((H, W, 3), np.uint8)
    img[..., 0] = np.round((0.5 + 0.5 * smooth(r0 * 0.6, r1, d)) * 255)
    img[..., 1] = np.round(smooth(r0, r1, d) * 255)
    Image.fromarray(img).save(os.path.join(ROOT, data, 'driven.png'))
    json.dump({'x0': c0 * HEAT, 'z0': r0c * HEAT, 'w': W * HEAT / PX, 'h': H * HEAT / PX, 'n': [W, H], 'squares': 0},
              open(os.path.join(ROOT, data, 'driven.json'), 'w'))
    print(f'{data}: whole map, {W} x {H} px')


def main():
    if sys.argv[1:] and sys.argv[1] in WHOLE:
        return whole(*WHOLE[sys.argv[1]])
    if len(sys.argv) > 1:
        stats = json.load(open(sys.argv[1]))
    else:
        req = urllib.request.Request('https://www.linnaring.com/api/stats?days=all', headers={'User-Agent': 'linnaring-bake'})
        stats = json.load(urllib.request.urlopen(req, timeout=60))
    for city in CITIES:
        bake(city, stats)


if __name__ == '__main__':
    main()
