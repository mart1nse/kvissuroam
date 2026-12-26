"""Tallinn's trams as they drive: Riga's tool (tools/riga/lines.py, which says how) on Tallinn's lines T1 to T6: public/data/tln/tramlines.json.

    python3 -I tools/tln/rails.py                                 (first: the drawn tracks)
    python3 -I tools/tln/tramlines.py ways, apart, ways, gaps, ways     (once after rails.py)
    node tools/riga/lines-heights.mjs city=tln
    python3 -I tools/tln/tramlines.py times
    node tools/riga/lines-clear.mjs city=tln <finds.json>         (dev server: goes along each line in the game; then, with what it found:)
    python3 -I tools/tln/tramlines.py clear,greens <finds.json>   (posts, shelters, trees and what grows out of a tram's way)
    node tools/riga/lines-test.mjs city=tln
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import railframe as C  # noqa: E402

sys.modules['common'] = C
L = C.tool('riga', 'lines')
L.NAME = 'tramlines.json'
# each line's two relations, there and back (December 2026's net, without the runs to a depot)
L.TRAMS = {1: (1774092, 1774093), 2: (1774094, 1774095), 3: (1773625, 1773765), 4: (1773626, 1774074), 5: (18386252, 18386410), 6: (17475113, 17475114)}
L.TRAINS = {}
KADRIORG, KOPLI, TONDI, AIRPORT, LOUNA, PAALA = (-3504, 2758), (-10054, 311), (-6304, 5832), (-2619, 5033), (-5776, 4680), (-1781, 4053)
L.ENDS = {1: [KADRIORG, KOPLI], 2: [KOPLI, AIRPORT], 3: [TONDI, KADRIORG], 4: [TONDI, AIRPORT], 5: [KOPLI, LOUNA], 6: [PAALA, TONDI]}
L.PASS, L.EVERYS = {}, {}
L.ROUND = 900
L.HEADWAY = 300                                 # s from one tram to the next on each line
L.BESIDE = 2.8                                  # (its trams are 2.3 to 2.4 m wide)

NEAR, FAR = 1.7, 2.5                            # (m from a tram's middle to that of a post: it is 1.2 m to its side, and its ends reach out in a bend; how far a tree is moved)
RAILWAY = 4                                     # (kinds of track under this are the railway's: tools/hel/rails.py)
TRAIN = 0.6                                     # (a train needs so much more of each, to each side)
ZEBRA = 7


def greens():
    """Nothing grows and no fence stands on a tram's or a train's track (public/data/tln/green, tools/tln/green.py: run this again after it): the land's kind there none, bushes gone,
    hedges, fences and beds cut at its edge."""
    import gzip
    import struct
    import numpy as np
    import shapely
    t = json.load(open(os.path.join(C.OUT, 'rails.json')))['t']

    def beside(m):
        return shapely.union_all([shapely.LineString(np.cumsum(np.reshape(q[1:], (-1, 2)), 0) / 10).buffer(m + TRAIN * ((q[0] & 15) < RAILWAY)) for q in t if len(q) > 4])
    strip, wide, touched = beside(1.5), beside(3.4), 0
    shapely.prepare(strip)
    shapely.prepare(wide)
    for name in sorted(os.listdir(os.path.join(C.OUT, 'green'))):
        if not name.endswith('.bin'):
            continue
        x0, z0 = (C.G0 + int(v) * C.S for v in name[:-4].split('_'))
        if not strip.intersects(shapely.box(x0, z0, x0 + C.S, z0 + C.S)):
            continue
        f = os.path.join(C.OUT, 'green', name)
        b = gzip.decompress(open(f, 'rb').read())
        nl, nb, nf, how = struct.unpack_from('<4H', b)
        assert how == 0, name
        z, o = np.frombuffer(b, 'u1', 160 * 160, 8).reshape(160, 160).copy(), 8 + 160 * 160
        c = np.arange(160) * 4 + 2
        z[shapely.contains_xy(wide, x0 + c[None, :], z0 + c[:, None])] = 0

        def pieces(g, what, least):
            return [q for q in shapely.get_parts(shapely.difference(g, strip)) if q.geom_type == what and (q.length if what == 'LineString' else q.area) > least]

        def cm(q):
            return np.clip(np.round((np.asarray(q) - (x0, z0)) * 100), 0, 64000).astype('<u2')
        L, B, F = [], [], []
        for _ in range(nl):
            head, n = b[o:o + 2] + b[o + 3:o + 4], b[o + 2]
            p = np.frombuffer(b, '<u2', 2 * n, o + 4).reshape(-1, 2)
            o += 4 + 4 * n
            g = shapely.LineString(p / 100 + (x0, z0))
            L += [(head, cm(q.coords)) for q in pieces(g, 'LineString', 0.6)] if strip.intersects(g) else [(head, p)]
        for _ in range(nb):
            x, y = struct.unpack_from('<2H', b, o)
            if not strip.contains(shapely.Point(x0 + x / 100, z0 + y / 100)):
                B.append(b[o:o + 6])
            o += 6
        for _ in range(nf):
            n, look = b[o], b[o + 1]
            p = np.frombuffer(b, '<u2', 2 * n, o + 2).reshape(-1, 2)
            o += 2 + 4 * n
            g = shapely.make_valid(shapely.Polygon(p / 100 + (x0, z0)))
            F += [(look, q) for q in (cm(q.exterior.coords[:-1]) for q in pieces(g, 'Polygon', 0.8)) if 2 < len(q) < 251] if strip.intersects(g) else [(look, p)]
        out = struct.pack('<4H', len(L), len(B), len(F), 0) + z.tobytes()
        out += b''.join(h[:2] + bytes([len(p)]) + h[2:] + p.tobytes() for h, p in L) + b''.join(B) + b''.join(bytes([len(p), k]) + p.tobytes() for k, p in F)
        if out != b:
            open(f, 'wb').write(gzip.compress(out, 9, mtime=0))
            touched += 1
    print(touched, 'squares with something growing or a fence on a track: cut')


def clear():
    """No post, sign or bin where a tram or a train drives: each such one's kind is -1 (its number is its name, so it stays in the list). A bus shelter that reaches over the track
    is moved off it, a tree too (src/world/tln/tramtrees.json, for treemoves.js), by the shortest way."""
    import numpy as np
    from scipy.spatial import cKDTree
    way, extra = [], []
    for l in json.load(open(os.path.join(C.OUT, L.NAME))):
        p = np.array(l['p'], float).reshape(-1, 2).cumsum(0).cumsum(0) / 100
        k = np.arange(0, len(p) - 1, 0.05)
        way.append(np.c_[np.interp(k, np.arange(len(p)), p[:, 0]), np.interp(k, np.arange(len(p)), p[:, 1])])
        extra.append(np.full(len(k), 0 if l.get('tram') else TRAIN))
    trams, trains = (cKDTree(np.vstack([w for w, e in zip(way, extra) if (e[0] > 0) == t])) for t in (False, True))

    def room(p):                                # (m from the nearest tram's middle, or a train's less what it is wider)
        return np.minimum(trams.query(p)[0], trains.query(p)[0] - TRAIN)

    def write(f, d):
        open(f + '.new', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))
        os.replace(f + '.new', f)
    f = os.path.join(C.OUT, 'props.json')
    d = json.load(open(f))
    k, n = d['stride'], 0
    for v in d['sectors'].values():
        a = np.array(v, float).reshape(-1, k)
        for i in np.flatnonzero((room(a[:, 1:3]) < NEAR) & (a[:, 0] >= 0) & (a[:, 0] != ZEBRA)):
            v[int(i) * k], n = -1, n + 1
    write(f, d)
    print(n, 'posts, signs and bins in the way of a tram or a train left out')
    f = os.path.join(C.OUT, 'busstops.json')
    d = json.load(open(f))
    for i, s in enumerate(d['stops']):
        x, z, yaw, long = s[:4]
        if not long or room([x, z]) > 6:
            continue
        u, v = np.array([np.cos(yaw), -np.sin(yaw)]), np.array([np.sin(yaw), np.cos(yaw)])

        def off(o):
            return room([np.array([x, z]) + u * a + v * (b + o) for a in np.linspace(-long / 2, long / 2, 15) for b in (-0.8, -0.4, 0, 0.4, 0.8)]).min()
        if off(0) < 1.6:
            o = next((o for o in sorted(np.arange(-3, 3.01, 0.1), key=abs) if off(o) >= 1.6), None)
            print('shelter', i, d['names'][s[7]], (x, z), round(float(off(0)), 2), 'm from a tram:', 'left out' if o is None else f'moved {o:.1f} m')
            if o is None:
                s[3] = 0
            else:
                s[0], s[1] = round(float(x + v[0] * o), 2), round(float(z + v[1] * o), 2)
    write(f, d)
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src', 'world', 'tln', 'tramtrees.json')
    had = json.load(open(f)) if os.path.exists(f) else []
    for x, z in sorted({tuple(q[4]) for q in json.load(open(sys.argv[2])) if q[0] == 'tree'}):
        if room([x, z]) < NEAR and not any(q[:2] == [x, z] for q in had):
            a = np.linspace(0, 2 * np.pi, 33)[:-1]
            q = next(p for r in np.arange(0.3, 9, 0.3) for p in np.c_[x + r * np.cos(a), z + r * np.sin(a)] if room(p) >= FAR)
            had.append([x, z, round(float(q[0]), 1), round(float(q[1]), 1)])
    write(f, had)
    print(len(had), 'trees beside a track moved off it, at most', max(round(float(np.hypot(a - c, b - e)), 1) for a, b, c, e in had), 'm')


if __name__ == '__main__':
    for step in sys.argv[1].split(','):
        print('----', step, flush=True)
        {'clear': clear, 'greens': greens, 'ways': L.ways, 'apart': L.apart, 'gaps': L.gaps, 'times': L.times}[step]()
