#!/usr/bin/env python3
"""Tallinn's pavements as they lie: shape, what each is laid of, and where its kerb stands (Martin, 22 Dec 2026: "real life
location of and shape and size and visuals of sidewalk kerbs and streets").

Usage:  python3 tools/tln/pave.py TAR_aluskaart_gdb_20261027.gdb [--write] [--at x,z]     (--at: the 2.5 km block round a place alone)

From the city's own base map (Tallinna aluskaart, see basemap.py): every footway and square with its surface (concrete
slabs, setts, limestone, tarmac, gravel) and every road edge that has a kerb of over 5 cm (`servajoon` 31: a kerb let down at a
crossing or a drive is not one). For every square of the map in the city, less the race tracks' (basemap.py's rule: nothing within
1.2 km of a lap) and what the hand-made places paint and kerb themselves (HAND, tools/tln/handground.json), it writes

  public/data/tln/pave/{sx}_{sz}.bin   a map square: its setts' outlines (streets laid in stone: the ground's own picture draws
                                       them, src/world/roadtex.js) and, for each 160 m tile, its pavements and kerbs
  src/world/tln/pavelist.json          the squares that have one

which src/world/tln/pave.js draws and lifts the wheels by. A tile's record (little-endian, points int16 cm from its corner):
  u8 tx, u8 tz, u16 pavements, u16 kerb lines, u16 ramps, u16 guides, u32 bytes of the record's rest
  41 x 41 bytes   how much of the kerb's height the ground beside it keeps, a node each 4 m (255 within 6 m of a kerb, 0 from 12)
  pavements       u8 kind, u8 shade, u16 rings; a ring: u16 n, n points, n bytes (the edge that starts at the point: 0 level with
                  the road, 1 kerb, 2 house, 3 open ground, 4 another pavement), a byte more when n is odd
  kerb lines      u16 n, u8 ends (1 its start, 2 its end lets the kerb down), u8 0; n points, n bytes (what lies behind: 0 a
                  pavement, 1 open ground, 2 a house); the road on the line's right; a byte more when n is odd
  ramps           two points each: edges level with the road; a pavement comes down to them over a metre
  guides          two points each: the straight edges the stones are laid along
"""
import json
import math
import os
import struct
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pyogrio
import shapely
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
DATA = os.path.join(ROOT, 'public', 'data', 'tln')
E0, N0 = 548000.0, 6592000.0
S, G0, T = 640.0, -800.0, 160.0
# the ground that hand-made places paint and kerb themselves, polygons in game metres (tools/tln/handground.py)
_hand = os.path.join(ROOT, 'tools', 'tln', 'handground.json')
HAND = [Polygon(p[0], p[1:]).buffer(0) for p in json.load(open(_hand))] if os.path.exists(_hand) else []
BLOCK = 4                                                                   # squares a side, worked out at once
KINDS = {'B': 0, 'pavers': 1, 'Mk': 2, 'Pk': 3, 'A': 4, 'Kr': 5}           # (the layers of pave.js)
WALK, DRIVE = (410, 330, 320), (100, 110, 310)
HOUSE = 15

# (the song festival grounds' arena: paving stones in the base map, asphalt in the air photos of May 2024)
HAND.append(Polygon([(-2160.6, 2039.8), (-2211.3, 2161.7), (-2250.1, 2145.5), (-2269.0, 2118.1), (-2282.6, 2103.8), (-2251.8, 2030.0), (-2232.1, 2029.5), (-2199.4, 2023.7)]))
# (Vabaduse väljak: the floors of its own, src/world/tln/vabaplan.json)
_vaba = os.path.join(ROOT, 'src', 'world', 'tln', 'vabaplan.json')
if os.path.exists(_vaba): HAND.append(unary_union([Polygon(r['p']).buffer(0.25) for r in json.load(open(_vaba))['reg']]).buffer(0.6).buffer(-0.8))
GDB = sys.argv[1]
WRITE = '--write' in sys.argv
AT = next((tuple(float(v) for v in a.split(',')) for k, a in zip(sys.argv, sys.argv[1:]) if k == '--at'), None)


def read(layer, bbox, where=None):
    m, _, ge, f = pyogrio.raw.read(GDB, layer=layer, bbox=(E0 + bbox[0], N0 - bbox[3], E0 + bbox[2], N0 - bbox[1]), where=where)
    g = shapely.force_2d(shapely.from_wkb(ge))
    return shapely.transform(g, lambda c: np.c_[c[:, 0] - E0, N0 - c[:, 1]]), dict(zip(m['fields'], f))


def race_squares(squares):
    lap = np.array(json.load(open(os.path.join(ROOT, 'src', 'race', 'pirita.json')))['pts'])[:, :2]
    pts = np.r_[lap, [(-849.7, -10.0), (-12560, 6378), (-12987, 13419), (2274, -1130)]]
    out = set()
    for sx, sz in squares:
        x0, z0 = G0 + sx * S, G0 + sz * S
        if np.min(np.hypot(np.clip(pts[:, 0], x0, x0 + S) - pts[:, 0], np.clip(pts[:, 1], z0, z0 + S) - pts[:, 1])) < 1200: out.add((sx, sz))
    return out


def rings_of(g):
    """A shape's rings, each turned so that its inside lies on the right (x goes east, z south)."""
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type != 'Polygon' or p.area < 0.6: continue
        out = []
        for i, r in enumerate([p.exterior, *p.interiors]):
            c = np.asarray(r.coords)[:-1]
            if len(c) < 3: continue
            a = np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1]) / 2
            out.append(c if (a > 0) == (i == 0) else c[::-1])
        if out: yield out


def main():
    meta = json.load(open(os.path.join(DATA, 'meta.json')))
    squares = [(q[0], q[1]) for q in meta['sector']['list']]
    race = race_squares(squares)
    todo = [q for q in squares if q not in race]
    blocks = {}
    for q in todo: blocks.setdefault((q[0] // BLOCK, q[1] // BLOCK), []).append(q)
    if AT:
        k = tuple(math.floor((v - G0) / S) // BLOCK for v in AT)
        blocks = {k: blocks[k]}
    out = os.path.join(DATA, 'pave')
    if WRITE and not AT and os.path.isdir(out):
        for f in os.listdir(out): os.remove(os.path.join(out, f))
    files, total, km = [], 0, 0.0
    with ProcessPoolExecutor(int(os.environ.get('JOBS', 3))) as ex:
        for name, (got, size, k) in zip(blocks, ex.map(block, blocks.values(), [set(todo)] * len(blocks))):
            files += got; total += size; km += k
            print(name, len(got), 'squares', size // 1024, 'KB', round(k, 1), 'km of kerbs', flush=True)
    print('squares', len(files), total // 1024, 'KB,', round(km), 'km of kerbs')
    if WRITE and not AT: open(os.path.join(ROOT, 'src', 'world', 'tln', 'pavelist.json'), 'w').write(json.dumps(sorted(files), separators=(',', ':')) + '\n')


def block(todo, everywhere):
    """The squares of one block: its files' names, their size, its kerbs' length in km."""
    here = {(a + i, b + j) for a, b in todo for i in (-1, 0, 1) for j in (-1, 0, 1)} & everywhere
    square = lambda q: sbox(G0 + q[0] * S, G0 + q[1] * S, G0 + (q[0] + 1) * S, G0 + (q[1] + 1) * S)
    mine = shapely.union_all([square(q) for q in todo])
    # (40 m past the block, so that nothing ends at its border)
    area = shapely.union_all([square(q) for q in here]).intersection(mine.buffer(40, join_style='mitre'))
    for h in HAND:
        if h.intersects(area): area = area.difference(h)
    x0, z0, x1, z1 = area.bounds
    g, f = read('t02_51_maakate', (x0 - 60, z0 - 60, x1 + 60, z1 + 60))
    ty = f['tyyp_id'].astype(int); kate = np.array([str(k) for k in f['kate']])
    bad = ~shapely.is_valid(g); g[bad] = shapely.make_valid(g[bad])
    kl, _ = read('t02_22_servajoon', (x0 - 60, z0 - 60, x1 + 60, z1 + 60), 'tyyp_id = 31')
    if not len(g) or not len(kl): return [], 0, 0.0
    # pavements under a bridge's deck stay the ground they are
    vec = json.load(open(os.path.join(DATA, 'vectors.json')))
    decks = [LineString([p[:2] for p in d['pts']]).buffer(d.get('hw', 4) + 1, cap_style='flat') for d in vec.get('decks', []) if len(d['pts']) > 1]
    decks = shapely.union_all([d for d in decks if d.intersects(area)]) if decks else None
    if decks is not None and not decks.is_empty: area = area.difference(decks)
    tree = shapely.STRtree(g)
    code = np.select([np.isin(ty, WALK) & np.isin(kate, list(KINDS)), np.isin(ty, DRIVE), ty == HOUSE], [4, 0, 2], 3)     # what a neighbour is

    def beside(P):
        """What lies at points: 4 a pavement, 0 a road, 2 a house, 3 open ground."""
        out = np.full(len(P), 3)
        pt = shapely.points(P)
        i, j = tree.query(pt, predicate='within')
        out[i] = code[j]
        return out

    # ---- the kerbs: pieces with a road on one side and none on the other, the road put on the right
    ktree = shapely.STRtree(kl)
    A, B = [], []
    for ln in kl:
        for p in getattr(ln, 'geoms', [ln]):
            c = np.asarray(p.coords); A.append(c[:-1]); B.append(c[1:])
    A, B = np.concatenate(A), np.concatenate(B)
    ln = np.hypot(*(B - A).T); ok = ln > 0.02; A, B, ln = A[ok], B[ok], ln[ok]
    d = (B - A) / ln[:, None]; M = (A + B) / 2; nR = np.c_[-d[:, 1], d[:, 0]]            # (x east, z south: the right-hand side)
    r, l = beside(M + 0.14 * nR), beside(M - 0.14 * nR)
    flip = (l == 0) & (r != 0); keep = (r == 0) != (l == 0)
    A2, B2 = np.where(flip[:, None], B, A), np.where(flip[:, None], A, B); back = np.where(flip, r, l)
    A2, B2, back, M = A2[keep], B2[keep], back[keep], M[keep]
    inside = shapely.contains(area, shapely.points(M))
    A2, B2, back = A2[inside], B2[inside], back[inside]
    if not len(A2): return [], 0, 0.0
    km = float(np.hypot(*(B2 - A2).T)[shapely.contains(mine, shapely.points(A2))].sum()) / 1000
    key = lambda p: (round(float(p[0]) * 50), round(float(p[1]) * 50))
    start = {}
    for i, p in enumerate(A2): start.setdefault(key(p), []).append(i)
    ends = {}
    for i, p in enumerate(B2): ends.setdefault(key(p), []).append(i)
    used = np.zeros(len(A2), bool); chains = []
    def follow(i):
        out = [i]; used[i] = True
        while True:
            k = key(B2[out[-1]]); n = [j for j in start.get(k, []) if not used[j]]
            if len(start.get(k, [])) != 1 or len(ends.get(k, [])) != 1 or not n: return out
            used[n[0]] = True; out.append(n[0])
    order = [i for i in range(len(A2)) if len(ends.get(key(A2[i]), [])) != 1 or len(start.get(key(A2[i]), [])) != 1] + list(range(len(A2)))
    for i in order:
        if used[i]: continue
        c = follow(i)
        pts = np.r_[A2[c], B2[c[-1]][None]]; bk = np.r_[back[c], back[c[-1]]]
        shut = key(pts[0]) == key(pts[-1])
        # (a line of nearly straight pieces drawn with fewer points)
        kp = [0]
        for j in range(1, len(pts) - 1):
            a, b = pts[kp[-1]], pts[j + 1]; e = b - a; L = math.hypot(*e) or 1
            off = max(abs((q[0] - a[0]) * e[1] - (q[1] - a[1]) * e[0]) / L for q in pts[kp[-1] + 1:j + 1])
            if off > 0.03 or bk[j] != bk[j - 1]: kp.append(j)
        kp.append(len(pts) - 1)
        P, K = pts[kp], bk[kp]
        if np.hypot(*(P[1:] - P[:-1]).T).sum() < 0.6: continue
        s0 = 0 if shut or len(ends.get(key(P[0]), [])) else 1; s1 = 0 if shut or len(start.get(key(P[-1]), [])) else 1
        chains.append((P, K, s0, s1))
    kseg = np.concatenate([np.c_[P[:-1], P[1:]] for P, *_ in chains])
    kg = shapely.linestrings(kseg.reshape(-1, 2, 2)); ksegs = shapely.STRtree(kg)

    # ---- the pavements, cut by the area and by the tiles; each edge asked what it meets
    tiles = {}
    tile = lambda i, j: tiles.setdefault((i, j), {'walks': [], 'kerbs': [], 'ramps': [], 'guides': []})
    edge = shapely.boundary(area); cutlines = shapely.STRtree([p for q in getattr(edge, 'geoms', [edge]) for c in [np.asarray(q.coords)] for p in shapely.linestrings(np.stack([c[:-1], c[1:]], 1))])
    want = set(todo)
    near_cut = lambda P: np.isin(np.arange(len(P)), cutlines.query(shapely.points(P), predicate='dwithin', distance=0.02)[0])
    for i in np.flatnonzero(code == 4):
        w = shapely.intersection(g[i], area) if not shapely.contains(area, g[i]) else g[i]
        if w.is_empty: continue
        kind = KINDS[kate[i]]; shade = 118 + (int(f['tar_id'][i]) * 7919 % 21) if 'tar_id' in f else 128
        bx = w.bounds
        for tx in range(math.floor((bx[0] - G0) / T), math.floor((bx[2] - G0) / T) + 1):
            for tz in range(math.floor((bx[1] - G0) / T), math.floor((bx[3] - G0) / T) + 1):
                ox, oz = G0 + tx * T, G0 + tz * T
                if (tx // 4, tz // 4) not in want: continue
                q = shapely.intersection(w, sbox(ox, oz, ox + T, oz + T))
                if q.is_empty: continue
                q = shapely.simplify(q, 0.03)
                for rings in rings_of(q):
                    out = []
                    for c in rings:
                        a, b = c, np.roll(c, -1, 0); e = b - a; L = np.hypot(*e.T); L[L == 0] = 1; mid = (a + b) / 2
                        out_n = np.c_[e[:, 1], -e[:, 0]] / L[:, None]                 # (away from the inside, which lies on the right)
                        side = beside(mid + 0.14 * out_n)
                        ks = ksegs.query(shapely.points(mid), predicate='dwithin', distance=0.09)
                        kb = np.zeros(len(c), bool); kb[ks[0]] = True
                        fl = np.where(side == 0, np.where(kb, 1, 0), side)
                        # (the tile's own border and the area's: the next tile goes on, the area's edge comes down to the ground)
                        near = 0.02
                        rim = ((np.abs(a[:, 0] - ox) < near) & (np.abs(b[:, 0] - ox) < near)) | ((np.abs(a[:, 0] - ox - T) < near) & (np.abs(b[:, 0] - ox - T) < near)) | ((np.abs(a[:, 1] - oz) < near) & (np.abs(b[:, 1] - oz) < near)) | ((np.abs(a[:, 1] - oz - T) < near) & (np.abs(b[:, 1] - oz - T) < near))
                        fl = np.where(rim, 4, fl)
                        fl = np.where(near_cut(mid), 0, fl)
                        out.append((c, fl))
                        for k in np.flatnonzero(fl == 0):
                            if L[k] > 0.05: ramp(tiles, tile, a[k], b[k])
                        # the straight edges its stones are laid along: the kerbs and the house walls
                        guide(tile(tx, tz), c, fl)
                    tile(tx, tz)['walks'].append((kind, shade, out))
    for P, K, s0, s1 in chains:
        for (tx, tz), p, k, a, b in cut_line(P, K):
            if (tx // 4, tz // 4) in want: tile(tx, tz)['kerbs'].append((p, k, (s0 if a else 0) | (2 * s1 if b else 0)))

    # ---- the streets laid in stone
    stone = (np.isin(ty, DRIVE)) & (kate == 'Mk')
    files, total = [], 0
    for sx, sz in todo:
        X0, Z0 = G0 + sx * S, G0 + sz * S
        ids = np.flatnonzero(stone); clip = sbox(X0 - 2, Z0 - 2, X0 + S + 2, Z0 + S + 2)
        u = shapely.union_all(shapely.intersection(g[ids], shapely.intersection(clip, area))) if len(ids) else None
        rs = [r for rr in rings_of(shapely.simplify(u, 0.08)) for r in rr] if u is not None and not u.is_empty else []
        body = struct.pack('<HH', len(rs), 0)
        for r in rs: body += struct.pack('<H', len(r)) + np.clip(np.round((r - [X0, Z0]) * 50), -32768, 32767).astype('<i2').tobytes()
        mine = sorted(k for k in tiles if (k[0] // 4, k[1] // 4) == (sx, sz) and (tiles[k]['walks'] or tiles[k]['kerbs']))
        body += struct.pack('<H', len(mine))
        for tx, tz in mine: body += pack_tile(tiles[(tx, tz)], tx, tz, kg, ksegs)
        if not mine and not rs: continue
        files.append(f'{sx}_{sz}'); total += len(body)
        if WRITE:
            os.makedirs(os.path.join(DATA, 'pave'), exist_ok=True)
            open(os.path.join(DATA, 'pave', f'{sx}_{sz}.bin'), 'wb').write(body)
    return files, total, km


def ramp(tiles, tile, a, b):
    """An edge level with the road, given to every tile within 1.2 m of it."""
    for tx in range(math.floor((min(a[0], b[0]) - 1.2 - G0) / T), math.floor((max(a[0], b[0]) + 1.2 - G0) / T) + 1):
        for tz in range(math.floor((min(a[1], b[1]) - 1.2 - G0) / T), math.floor((max(a[1], b[1]) + 1.2 - G0) / T) + 1):
            tile(tx, tz)['ramps'].append((*a, *b))


def guide(t, c, fl):
    k = 0; n = len(c)
    run = shapely.simplify(LineString(np.r_[c, c[:1]]), 0.2)
    q = np.asarray(run.coords)
    for a, b in zip(q[:-1], q[1:]):
        if math.hypot(*(b - a)) < 2.5: continue
        # (only along a kerb or a house: what lies next to its middle)
        m = (a + b) / 2; e = np.roll(c, -1, 0) - c; L2 = np.maximum((e ** 2).sum(1), 1e-9)
        s = np.clip(((m - c) * e).sum(1) / L2, 0, 1); d = np.hypot(*(c + e * s[:, None] - m).T); j = int(np.argmin(d))
        if fl[j] in (1, 2, 3): t['guides'].append((*a, *b)); k += 1
    return k


def cut_line(P, K):
    """A kerb line in the tiles it runs through: (tile, points, what is behind, is its start the line's, is its end)."""
    out, cur, ck, at, first = [], [P[0]], [K[0]], None, True
    where = lambda m: (math.floor((m[0] - G0) / T), math.floor((m[1] - G0) / T))
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; ts = [0.0, 1.0]
        for ax in (0, 1):
            lo, hi = sorted((a[ax], b[ax]))
            for k in range(math.ceil((lo - G0) / T), math.floor((hi - G0) / T) + 1):
                v = G0 + k * T
                if lo < v < hi: ts.append((v - a[ax]) / (b[ax] - a[ax]))
        ts = sorted(set(ts))
        for t0, t1 in zip(ts[:-1], ts[1:]):
            p, q = a + (b - a) * t0, a + (b - a) * t1; w = where((p + q) / 2)
            if at is None: at = w
            if w != at:
                out.append((at, np.array(cur), np.array(ck), first, False)); cur, ck, at, first = [p], [K[i]], w, False
            ck[-1] = K[i]; cur.append(q); ck.append(K[i])
    out.append((at, np.array(cur), np.array(ck), first, True))
    return [q for q in out if len(q[1]) > 1]


def pack_tile(t, tx, tz, kg, ksegs):
    ox, oz = G0 + tx * T, G0 + tz * T
    cm = lambda p: np.clip(np.round((np.asarray(p).reshape(-1, 2) - [ox, oz]) * 100), -32768, 32767).astype('<i2').tobytes()
    nx = np.linspace(0, T, 41); P = np.stack(np.meshgrid(ox + nx, oz + nx), -1).reshape(-1, 2)
    i, d = ksegs.query_nearest(shapely.points(P), max_distance=13, return_distance=True, all_matches=False)
    D = np.full(len(P), 99.0); D[i[0]] = d
    b = (np.clip((12 - D) / 6, 0, 1) * 255).round().astype('u1').tobytes() + b'\0'                   # (1681 bytes and one more)
    for kind, shade, rings in t['walks']:
        b += struct.pack('<BBH', kind, shade, len(rings))
        for c, fl in rings: b += struct.pack('<H', len(c)) + cm(c) + fl.astype('u1').tobytes() + (b'\0' if len(c) % 2 else b'')
    for p, k, e in t['kerbs']:
        bk = np.where(k == 4, 0, np.where(k == 2, 2, 1))
        b += struct.pack('<HBB', len(p), e, 0) + cm(p) + bk.astype('u1').tobytes() + (b'\0' if len(p) % 2 else b'')
    for name in ('ramps', 'guides'):
        if t[name]: b += cm(np.array(t[name]).reshape(-1, 2))
    return struct.pack('<BBHHHHI', tx % 4, tz % 4, len(t['walks']), len(t['kerbs']), len(t['ramps']), len(t['guides']), len(b)) + b


if __name__ == '__main__': main()
