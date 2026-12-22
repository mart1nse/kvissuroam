"""Hämeenlinna's street lamps, wooden poles, letter boxes, bins, benches and cabinets, where street photographs show them
(22 Dec 2026; Martin: "go all in on the city aswell and start doing the whole city").

    python tools/fin/furniture.py fetch      # once: the marks, from graph.mapillary.com -> tools/fin/furniture-marks.json
    python tools/fin/furniture.py            # 20 s: lays them into public/data/hml/props.json (after signs.py, walks.py)

The marks are Mapillary's own map features (what its photographs show, placed by it; positions only, no picture), those of
one thing within a few metres taken as one. A mark is good to a metre or two, so each thing is set where it can stand: off
every carriageway, clear of the houses, at the kerb or behind the walk and never in the middle of it, turned to its street.
A lamp by a wooden pole hangs on that pole. Streets that nobody photographed get lamps by rule: one side, every 38 m, as the
photographed streets round them have (`rule` below; about a third of all).
It can run again as it is: its own kinds in props.json go first and the signs stay.
"""
import json
import math
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import shapely
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point, Polygon
from shapely.strtree import STRtree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
DATA = os.path.join(HERE, '..', '..', 'public', 'data', 'hml')
MARKS = os.path.join(HERE, 'furniture-marks.json')
E0, N0 = 360365.0, 6765950.0
# what is asked for: our letter, how near two marks are one thing (m)
ASK = {'object--street-light': ('l', 6.0), 'object--support--utility-pole': ('p', 5.0), 'object--mailbox': ('m', 4.0), 'object--trash-can': ('t', 3.0),
       'object--bench': ('b', 3.5), 'object--junction-box': ('j', 4.0)}
# the game's kinds (src/world/props.js)
LIGHT, POLE, BENCH, BIN, BOX, ROADLAMP, WOODLAMP, LETTERS, LETTERROW, WHEELIE = 0, 1, 3, 4, 6, 43, 60, 61, 62, 63
MINE = {LIGHT, POLE, BENCH, BIN, BOX, ROADLAMP, WOODLAMP, LETTERS, LETTERROW, WHEELIE}
NOT = ('Rada', 'Kergliiklustee', 'Muu tee')
CENTRE = (2560.0, 930.0)


def fetch():
    from pyproj import Transformer
    to = Transformer.from_crs(4326, 3067, always_xy=True)

    def ask(a):
        la, lo, k = a
        u = (f'https://graph.mapillary.com/map_features?bbox={lo:.4f},{la:.4f},{lo + 0.015:.4f},{la + 0.008:.4f}'
             f'&object_values={k}&fields=id,geometry&limit=2000')
        for _ in range(4):
            try:
                return k, json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'Authorization': 'OAuth MLY|x'}), timeout=60))['data']
            except Exception:
                time.sleep(3)
        print('no answer', a)
        return k, []
    jobs = [(la, lo, k) for k in ASK for la in np.arange(60.957, 61.025, 0.008) for lo in np.arange(24.359, 24.556, 0.015)]
    got = {}
    with ThreadPoolExecutor(12) as ex:
        for k, d in ex.map(ask, jobs):
            for e in d:
                E, N = to.transform(*e['geometry']['coordinates'])
                got.setdefault(k, {})[e['id']] = (E - E0, N0 - N)
    out = []
    for k, (c, near) in ASK.items():
        P = np.array(sorted(got.get(k, {}).values()))
        g = fcluster(linkage(P, 'average'), near, 'distance')
        for i in range(1, g.max() + 1):
            q = P[g == i]
            out.append([round(float(q[:, 0].mean()), 1), round(float(q[:, 1].mean()), 1), c, len(q)])
        print(k, len(P), 'marks ->', g.max())
    json.dump(out, open(MARKS, 'w'), separators=(',', ':'))


def main():
    import houses as HS
    from walks import stations
    v = json.load(open(os.path.join(DATA, 'vectors.json')))
    R = v['roads']
    drive = [(i, q) for i, q in enumerate(R) if len(q['pts']) > 1 and not q.get('e') and q['type'] not in NOT and q.get('s') not in (2, 3)]
    S = stations(drive, 3.0)
    near = cKDTree(S[:, :2])
    lines = [LineString(q['pts']).buffer(q['w'] / 2, cap_style=2) for q in R if len(q['pts']) > 1 and q['type'] not in ('Rada',)]
    ways = STRtree(lines)
    feet = [g for g, lk in HS.footprints()]
    walls = STRtree(feet)
    lap = json.load(open(os.path.join(HERE, '..', '..', 'src', 'race', 'ahvenisto.json')))
    circuit = LineString([p[:2] for p in lap['pts']]).buffer(60)
    pilot = LineString([[2671.8, 1000.9], [2732.9, 977.1], [2778.5, 960.6]]).buffer(14, cap_style=2)      # (its lamps hang over the street)
    outline = Polygon(json.load(open(os.path.join(HERE, 'outline.json')))) if isinstance(json.load(open(os.path.join(HERE, 'outline.json'))), list) else None
    info = json.load(open(os.path.join(HS.SRC, 'houses-info.json')))
    hx, small = np.array([[q['x'], q['z']] for q in info]), np.array([q['rec'] in ('villa', 'rinta', 'brick', 'modern') for q in info])
    homes = cKDTree(hx[small])
    big = cKDTree(hx[~small & np.array([q['rec'] != 'shed' for q in info])])
    walkw = widths()
    put, taken = [], []

    def free(x, z, r):
        p = Point(x, z)
        if circuit.contains(p) or pilot.contains(p):
            return False
        if len(ways.query(p.buffer(0.3), predicate='intersects')):
            return False
        return not len(walls.query(p.buffer(r), predicate='intersects'))

    def stand(x, z, lo, hi, r, side=None):
        """Where a thing marked at x, z can stand by its street: x, z, bearing towards the street, the street, the station."""
        d, i = near.query([x, z])
        if d > 26:
            return None
        sx, sz, ux, uz, hw, ri, _ = S[i]
        along = (x - sx) * ux + (z - sz) * uz
        sx, sz = sx + ux * along, sz + uz * along
        o = (x - sx) * -uz + (z - sz) * ux                       # across the street, + to its right hand (x east, z south)
        s = side or (1 if o >= 0 else -1)
        off = min(max(abs(o) - hw, lo), hi)
        w = walkw(sx - uz * s * (hw + 0.3), sz + ux * s * (hw + 0.3))
        if w > 1.2 and 0.6 < off < w + 0.1:                      # (not in the middle of the walk: at the kerb or behind it)
            off = 0.5 if off < w / 2 or w > 3.2 else w + 0.25
        for t in (off, 0.55, off + 0.6, off + 1.2, 0.4):
            px, pz = sx - uz * s * (hw + t), sz + ux * s * (hw + t)
            if free(px, pz, r):
                return px, pz, math.degrees(math.atan2(uz * s, ux * s)) % 360, R[int(ri)], i      # (bearing: 0 north = -z; towards the street)
        return None

    def lay(kind, x, z, yaw, gap, extra=0):
        """Not within `gap` of a thing already there."""
        for q in taken:
            if abs(q[0] - x) < gap and abs(q[1] - z) < gap and math.hypot(q[0] - x, q[1] - z) < gap:
                return False
        taken.append((x, z))
        put.append((kind, x, z, yaw, extra))
        return True

    M = json.load(open(MARKS))
    at = lambda c: [m for m in M if m[2] == c]
    n = {}
    count = lambda k: n.__setitem__(k, n.get(k, 0) + 1)
    # the signs' posts, so nothing stands in one
    props = json.load(open(os.path.join(DATA, 'props.json')))
    st = props['stride']
    for a in props['sectors'].values():
        for k in range(0, len(a), st):
            if a[k] not in MINE:
                taken.append((a[k + 1], a[k + 2]))
    signs = len(taken)
    taken_at = lambda: cKDTree(taken)
    # --- lamps and wooden poles
    poles = [[m[0], m[1], False] for m in at('p')]
    pk = cKDTree([p[:2] for p in poles])
    lamps = []
    for x, z, _, k in at('l'):
        d, i = pk.query([x, z])
        wood = d < 5.0
        if wood:
            if poles[i][2]:
                continue
            poles[i][2] = True
        q = stand(x, z, 0.5, 6.0, 0.35)
        if q:
            lamps.append((q, wood, k))
    lit = np.zeros(len(S), bool)

    def kind_of(road, wood, x, z):
        if wood and math.dist((x, z), CENTRE) > 450:
            return WOODLAMP
        return ROADLAMP if road['w'] >= 7.0 or road['type'] in ('Tugimaantee', 'Põhimaantee') else LIGHT
    # (one lamp is often two or three marks some metres apart: on one side of a street the next stands 15 m off at least,
    # the one most photographs saw staying)
    up = []
    for (x, z, yaw, road, i), wood, k in sorted(lamps, key=lambda q: -q[2]):
        if any(abs(a - x) < 15 and math.hypot(a - x, b - z) < 15 and abs((c - yaw + 180) % 360 - 180) < 50 for a, b, c in up):
            continue
        up.append((x, z, yaw))
        if lay(kind_of(road, wood, x, z), x, z, yaw, 3.0):
            count('lamps from photos')
    done = [(p[1], p[2]) for p in put]
    lk = cKDTree(done)
    # the streets nobody photographed, by rule
    seen = np.array([len(q) > 0 for q in lk.query_ball_point(S[:, :2], 60.0)])
    built = np.array([len(q) for q in homes.query_ball_point(S[:, :2], 60)]) + 3 * np.array([len(q) for q in big.query_ball_point(S[:, :2], 60)])
    woodk = cKDTree([(p[1], p[2]) for p in put if p[0] == WOODLAMP] or [(1e6, 1e6)])
    cuts = np.flatnonzero(np.diff(S[:, 5])) + 1
    for a, b in zip(np.r_[0, cuts], np.r_[cuts, len(S)]):
        road = R[int(S[a, 5])]
        if road.get('s') == 1 or road['type'] == 'Põhimaantee':        # (a gravel lane has none; the motorway its own, unlit out here)
            continue
        side = 1 if (int(S[a, 5]) * 7919) % 13 < 7 else -1
        next_ = 6 + (int(S[a, 5]) * 31) % 9
        for j in range(a, b):
            m = S[j, 6]
            if m < next_:
                continue
            if seen[j] or built[j] < 3:
                continue
            q = stand(S[j, 0] - S[j, 3] * side, S[j, 1] + S[j, 2] * side, 0.7, 6.0, 0.35, side)
            if not q:
                continue
            x, z, yaw, _, i = q
            wood = woodk.query([x, z])[0] < 260
            if lay(kind_of(road, wood, x, z), x, z, yaw, 12.0):
                count('lamps by rule')
                next_ = m + 38
    for x, z, used in poles:
        if not used:
            q = stand(x, z, 0.7, 9.0, 0.4)
            if q and lay(POLE, q[0], q[1], q[2], 2.5):
                count('wooden poles')
    # --- the small things
    for x, z, _, k in at('m'):
        q = stand(x, z, 0.6, 2.4, 0.6)
        if q and lay(LETTERROW if k >= 3 or (int(x * 10) + int(z * 10)) % 3 == 0 else LETTERS, q[0], q[1], q[2], 1.6, 0):
            count('letter boxes')
    for x, z, _, k in at('t'):
        q = stand(x, z, 0.7, 7.0, 0.5)
        if not q:
            continue
        home = homes.query([x, z])[0] < 30 and big.query([x, z])[0] > 25
        if lay(WHEELIE if home else BIN, q[0], q[1], q[2], 1.4):
            count('bins')
    for x, z, _, k in at('b'):
        q = stand(x, z, 1.0, 14.0, 0.7)
        if q and lay(BENCH, q[0], q[1], q[2], 1.6):
            count('benches')
    for x, z, _, k in at('j'):
        q = stand(x, z, 0.6, 7.0, 0.3)
        if q and lay(BOX, q[0], q[1], q[2], 1.3):
            count('cabinets')
    # --- into props.json
    out = {}
    for key, a in props['sectors'].items():
        keep = [t for k in range(0, len(a), st) if a[k] not in MINE for t in a[k:k + st]]
        if keep:
            out[key] = keep
    for kind, x, z, yaw, extra in put:
        key = f'{math.floor((x + 800) / 640)}_{math.floor((z + 800) / 640)}'
        out.setdefault(key, []).extend([kind, round(x, 2), round(z, 2), round(yaw), extra])
    props['sectors'] = out
    json.dump(props, open(os.path.join(DATA, 'props.json'), 'w'), separators=(',', ':'))
    print(n, 'beside', signs, 'signs and signals;', len(put), 'things,', os.path.getsize(os.path.join(DATA, 'props.json')) // 1024, 'KB')


def widths():
    """How wide the raised walk is that begins at a point by the kerb (public/data/hml/walks.bin), 0 where there is none."""
    import struct
    b = open(os.path.join(DATA, 'walks.bin'), 'rb').read()
    n, o = struct.unpack_from('<I', b, 4)[0], 8
    P, W = [], []
    for _ in range(n):
        x, z, k, kind, pav, r, g, bl, _z = struct.unpack_from('<iiHBBBBBB', b, o)
        o += 16
        for i in range(k):
            dx, dz, w, h = struct.unpack_from('<hhBB', b, o)
            o += 6
            x, z = x + dx, z + dz
            if kind == 1:
                P.append((x / 100, z / 100)); W.append(w * 0.05)
    t = cKDTree(P)

    def at(x, z):
        d, i = t.query([x, z])
        return W[i] if d < 5.0 else 0.0
    return at


if __name__ == '__main__':
    fetch() if 'fetch' in sys.argv else main()
