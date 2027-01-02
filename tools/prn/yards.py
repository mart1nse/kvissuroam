"""The fences and hedges of Pärnu's gardens, measured (22 Dec 2026, Martin: "house fronts, real color, texture, 3d depth ...
greenery aswell, make it rich").

    python tools/prn/yards.py lines <dir of *_madal.laz> [sheet ...]      # two minutes a 1 km sheet: OUT/yards_<sheet>.npz
    python tools/prn/yards.py write                                       # tools/prn/town/<city>-yards.bin from all of them, and the squares' files (greensquares.py)
    CITY=tartu python tools/prn/yards.py write 13_5 14_5 ...              # a map that grew: these squares' lines anew from the sheets at hand, all others as they stand in the file
    CITY=tartu python tools/prn/yards.py clear                            # after a new hand-made place, without the sheets
    (Rapla's the same with CITY=rapla and the 2021 flight, tools/rpl/README.md; Tartu's and its villages' with CITY=tartu and that of 2024)

The map had none: its bake looked for them only round Kvissentali in Tartu (eight squares, which take these since 24 Dec 2026). The Land Board's low flight of 2023 (`<sheet>_2023_madal.laz`, some
20 points a square metre; tools/tartu/README.md has the address) sees a fence mostly from above, as a thin row of points along
its top between knee and head height, some four a metre, and a hedge as a wider one. A row is found by the ways through each
point, traced both ways from there and its line laid through the points round it, till they end: so a fence stands where it
stands, as high as it is, and has its gate where the row has a gap. The flight's own classes only cut at 1.5 m over the ground.
What a fence is made of the flight cannot say, so that is picked here, one kind and colour for a run of fences that join (a
garden's), by its height and by the land it stands on (greens_zones.py: a home, a park, a works' yard), as Pärnu's gardens have them.
Writes the town's file, gzip: 'PYD1', count; a line: Int32 x, z (cm), Uint16 points, Uint8 kind (KINDS; 9 a hedge), Uint8 its colour
(COLOURS) or the hedge's width (2 cm); a point: Int16 dx, dz (cm from the last), Uint8 height (cm / 2).
"""
import glob
import gzip
import json
import math
import os
import struct
import sys

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('OUT', '/tmp/yards')
os.environ.setdefault('CITY', 'parnu')
sys.path.insert(0, os.path.join(HERE, '..', 'tartu'))
import frame                                                  # noqa: E402
if frame.CITY == 'tartu':
    import handmade                                           # noqa: E402  (tools/tartu)
from greensquares import CITY, TOWN, cut                     # noqa: E402
E0, N0 = frame.E0, frame.N0
G = 0.25                                                      # a cell of the grids, m


def points(path):
    """x, z (the game's), height over the ground and class of what stands between 0.3 and 3.3 m; the crowns' and houses' grids."""
    import laspy
    with laspy.open(path) as f:
        h = f.header
        x0, y0 = round(h.mins[0] / 1000) * 1000, round(h.mins[1] / 1000) * 1000
        n = 1000
        low = np.full(n * n, 1e9, 'float32')
        keep = []
        for c in f.chunk_iterator(6_000_000):
            x, y, z, k = np.asarray(c.x) - x0, np.asarray(c.y) - y0, np.asarray(c.z, 'float32'), np.asarray(c.classification)
            ok = (x >= 0) & (x < n) & (y >= 0) & (y < n)
            x, y, z, k = x[ok].astype('float32'), y[ok].astype('float32'), z[ok], k[ok]
            g = k == 2
            np.minimum.at(low, y[g].astype(int) * n + x[g].astype(int), z[g])
            u = ~g & (k != 7) & (k != 18)
            keep.append((x[u], y[u], z[u], k[u]))
    low = low.reshape(n, n)
    hole = low > 1e8
    i = ndimage.distance_transform_edt(hole, return_distances=False, return_indices=True)
    low = ndimage.uniform_filter(low[tuple(i)], 3)
    x, y, z, k = (np.concatenate(a) for a in zip(*keep))
    h = z - ndimage.map_coordinates(low, [y - 0.5, x - 0.5], order=1, mode='nearest')
    m = int(n / G)
    cell = (y / G).astype(int) * m + (x / G).astype(int)
    house = np.bincount(cell[k == 6], minlength=m * m).reshape(m, m) > 0
    crown = np.bincount(cell[(h > 3.6) & (k != 6)], minlength=m * m).reshape(m, m)
    ok = (h > 0.3) & (h < 3.3) & (k != 6) & (k != 9)
    return x0, y0, x[ok], y[ok], h[ok], k[ok], house, crown


def rowed(P, H, fence):
    """Which of the points P (n, 2) with heights H stand in a row, and that row's way. A row: of the ways through the point the one
    with the most neighbours of its own height on it, all along 1.6 m to each side, and little beside it."""
    R = 1.6 if fence else 2.0
    on, clear = (0.11, (0.2, 0.75)) if fence else (0.62, (0.85, 1.7))
    way = np.linspace(0, math.pi, 36, endpoint=False)
    C, S = np.cos(way).astype('float32'), np.sin(way).astype('float32')
    tree, k = cKDTree(P), 48 if fence else 110
    ok, ang = np.zeros(len(P), bool), np.zeros(len(P), 'float32')
    for a in range(0, len(P), 20000):
        d, i = tree.query(P[a:a + 20000], k=k, distance_upper_bound=R)
        has = np.isfinite(d)
        i = np.where(has, i, 0)
        v = np.where(has[..., None], P[i] - P[a:a + 20000, None], 99).astype('float32')
        same = has & (np.abs(H[i] - H[a:a + 20000, None]) < 0.32)
        best = np.zeros(len(d), 'float32'); at = np.zeros(len(d), int)
        for j in range(36):
            n = (same & (np.abs(v[..., 1] * C[j] - v[..., 0] * S[j]) < on)).sum(1).astype('float32')
            u = n > best
            best[u], at[u] = n[u], j
        off = np.abs(v[..., 1] * C[at][:, None] - v[..., 0] * S[at][:, None])
        t = v[..., 0] * C[at][:, None] + v[..., 1] * S[at][:, None]
        q = same & (off < on)
        bins = np.floor((t + R) / 0.4).astype(int)
        nb = round(2 * R / 0.4)
        full = np.zeros((len(d), nb), bool)
        r, c = np.nonzero(q)
        full[r, np.clip(bins[r, c], 0, nb - 1)] = True
        half = nb // 2
        run = np.maximum(full.sum(1) / nb, np.maximum(full[:, :half].mean(1), full[:, half:].mean(1)) * 0.98)       # (a row's end counts too)
        beside = (has & (off > clear[0]) & (off < clear[1])).sum(1)
        n = q.sum(1)
        ok[a:a + 20000] = (run >= (0.62 if fence else 0.85)) & (n >= (6 if fence else 15)) & (beside <= (0.6 if fence else 0.42) * n)
        ang[a:a + 20000] = way[at]
    return ok, ang


def trace(P, H, ok, ang, fence):
    """The points P in a row (ok, with its way ang) joined into lines, over a bush or a thin place where every point P helps too:
    a list of (m, 5): x, y, height, points a metre, half width."""
    tree, lines, used = cKDTree(P), [], np.zeros(len(P), bool)
    wide, few, step = (0.24, 4, 0.5) if fence else (0.85, 9, 0.5)
    tight = 0.1 if fence else 0.62

    def fit(c, u, hh):
        i = np.asarray(tree.query_ball_point(c, 1.1), int)
        if len(i) < few:
            return None
        i = i[(np.abs(H[i] - hh) < 0.3) & ~used[i]]
        for r in (wide, tight):
            if len(i) < few:
                return None
            a = P[i] - c
            i = i[np.abs(a[:, 1] * u[0] - a[:, 0] * u[1]) < r]
            if len(i) < few:
                return None
            a = P[i] - c
            m = a.mean(0)
            w, e = np.linalg.eigh(np.cov((a - m).T))
            e = e[:, 1] if e[:, 1] @ u > 0 else -e[:, 1]
            c, u = c + m - e * (m @ e), e
        if math.sqrt(max(w[1], 0)) < 0.35 or len(np.unique(np.floor((P[i] - c) @ u / 0.45))) < 3:
            return None
        return c, u, len(i) / 2.2, math.sqrt(max(w[0], 0)), i, float(np.median(H[i])) if fence else float(np.percentile(H[i], 75))

    for s in np.random.default_rng(1).permutation(np.flatnonzero(ok)):
        if used[s]:
            continue
        r = fit(P[s], np.array([math.cos(ang[s]), math.sin(ang[s])]), H[s])
        if r is None:
            continue
        ends, took = [], [r[4]]
        for way in (1, -1):
            pts, c, u, hh, miss, sure = [], r[0], r[1] * way, r[5], 0, 0
            for _ in range(800):
                q = c + u * step
                if not (0 < q[0] < 1000 and 0 < q[1] < 1000):
                    break
                f = fit(q, u, hh)
                if f is None or f[1] @ u < 0.9:
                    miss += 1
                    if miss > (3 if fence else 1):            # (a gap of under two metres is no gate)
                        break
                    c = q
                    continue
                if len(pts) - sure > 14:                      # (seven metres with nothing but a bush's points on them)
                    break
                miss = 0
                c, u, hh = f[0], f[1], 0.7 * hh + 0.3 * f[5]
                pts.append((c[0], c[1], f[5], f[2], f[3]))
                took.append(f[4])
                if ok[f[4]].mean() > 0.5:
                    sure = len(pts)
            ends.append(pts[:sure + 1])
        L = np.array(ends[1][::-1] + [(r[0][0], r[0][1], r[5], r[2], r[3])] + ends[0])
        near = cKDTree(L[:, :2])
        t = np.concatenate(took)
        used[t[near.query(P[t])[0] < 0.9]] = True
        if len(L) < 3:
            continue
        u = np.diff(L[:, :2], axis=0)
        far = np.hypot(*u.T)
        turn = np.abs(np.diff(np.unwrap(np.arctan2(u[:, 1], u[:, 0])))).sum() / far.sum()
        L[:, 2] = ndimage.median_filter(L[:, 2], 5, mode='nearest')
        wd = np.median(L[:, 4])
        if far.sum() < (3.5 if fence else 5.0) or turn > (0.25 if fence else 0.3) or (not fence and not 0.1 < wd < 0.42) or np.std(L[:, 2]) > 0.4:
            continue
        lines.append(L)
    return lines


_homes = []


def beside(x0, z0, n=250, c=4.0):
    """Where a Tartu sheet is looked at, by cells of 4 m from its south west corner: within 45 m of a house or 14 m of a street's
    middle (its map is 300 km2, most of it fields and woods, whose undergrowth is what takes the time)."""
    if not _homes:
        walk = lambda p: [(a[0] + (b[0] - a[0]) * k / m, a[1] + (b[1] - a[1]) * k / m) for a, b in zip(p, p[1:]) for m in [max(1, int(math.dist(a[:2], b[:2]) / 5))] for k in range(m)]
        _homes.append(cKDTree([q for h in frame.etak() for q in walk(h['ring'])]))
        _homes.append(cKDTree([q for r in frame.vectors()['roads'] for q in walk(r['pts'])]))
    z, x = np.mgrid[0:n, 0:n]
    q = np.c_[x0 + (x.ravel() + 0.5) * c, z0 - (z.ravel() + 0.5) * c]
    return (np.isfinite(_homes[0].query(q, distance_upper_bound=45)[0]) | np.isfinite(_homes[1].query(q, distance_upper_bound=14)[0])).reshape(n, n)


def lines(args):
    os.makedirs(OUT, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(args[0], '*_madal.laz'))):
        name = os.path.basename(f).split('_')[0]
        if args[1:] and name not in args[1:]:
            continue
        x0, y0, x, y, h, k, house, crown = points(f)
        P = np.c_[x, y].astype('float64')
        # (the flight sees a fence mostly from above: a row of its top's points, some four a metre. The flight's own classes only
        # cut at 1.5 m over the ground, so what is which goes by how a row stands.) The highest point of each 15 cm
        n = int(1000 / G)
        near = ndimage.binary_dilation(house, iterations=2)
        low = (h > 0.4) & (h < 2.7) & ~near[(y / G).astype(int), (x / G).astype(int)]
        if frame.CITY == 'tartu':
            low &= beside(x0 - E0, N0 - y0)[(y / 4).astype(int), (x / 4).astype(int)]
        q, zz = P[low], h[low]
        o = np.lexsort((-zz, np.floor(q[:, 0] / 0.15) * 1e5 + np.floor(q[:, 1] / 0.15)))
        key = (np.floor(q[:, 0] / 0.15) * 1e5 + np.floor(q[:, 1] / 0.15))[o]
        first = np.r_[True, key[1:] != key[:-1]][:len(key)]               # (a sheet of fields may have no point at all)
        q, zz = q[o][first], zz[o][first]
        F = trace(q, zz, *rowed(q, zz, True), True)
        if F:
            keep = cKDTree(np.concatenate(F)[:, :2]).query(q, distance_upper_bound=0.4)[0] > 0.4
            q, zz = q[keep], zz[keep]
        B = trace(q, zz, *rowed(q, zz, False), False)
        out = {'x0': x0 - E0, 'z0': N0 - y0}
        for t, L in (('f', F), ('b', B)):
            out[t] = np.concatenate(L) if L else np.zeros((0, 5))
            out[t + 'n'] = np.array([len(q) for q in L], int)
        np.savez_compressed(f'{OUT}/yards_{name}.npz', **out)
        print(name, 'fences', len(F), round(out['f'].shape[0] * 0.5), 'm; hedges', len(B), round(out['b'].shape[0] * 0.5), 'm', flush=True)


# ------------------------------------------------------------------ the file
PICKET, BOARDS, SLATS, MESH, IRON, SHEET, RAIL, HEDGE = 0, 1, 2, 3, 4, 5, 6, 9           # (src/world/prn/yards.js)
COLOURS = {                                                                            # (how many of each the game has there)
    PICKET: [0, 0, 0, 1, 2, 2, 3, 4], BOARDS: [0, 1, 1, 2, 3, 4], SLATS: [0, 0, 1, 2], MESH: [0, 0, 0, 1, 1, 2, 2], IRON: [0, 0, 1], SHEET: [0, 1, 2]}
HOME, PARK, PLOTS, GRAVES = 5, 6, 8, 11                                                # (tools/prn/greens_zones.py)
# fences the game builds by hand after a photograph: none of the flight's within a metre and a half
BYHAND = [[[-2764.0, 1727.0], [-2763.4, 1736.0], [-2762.0, 1749.2]], [[-2761.6, 1754.6], [-2760.6, 1765.0], [-2757.8, 1777.5]],                              # rpl/centre.js: the churchyard's wall
          [[-2753.8, 1859.1], [-2751.75, 1884.9]], [[-2745.65, 1858.7], [-2743.7, 1884.9]]] if frame.CITY == 'rapla' else [[[15661.2, 2359.4], [15663.3, 2377.2], [15664.5, 2384.3], [15644.9, 2386.5], [15641.4, 2366.4]], [[15221.2, 2773.3], [15216.8, 2767.2], [15307.7, 2701.0]]] if frame.CITY == 'tapa' else [] if frame.CITY != 'parnu' else [[[2760.2, 2287.4], [2767.6, 2287.4]], [[2884.3, 2277.4], [2896.0, 2276.6], [2932.8, 2273.9]],                                  # lounatn.js
          [[4891.0, 2913.7], [4987.2, 2987.2], [5062.4, 3044.7], [5082.8, 3060.3], [5079.0, 3064.8], [5113.9, 3097.1], [5145.5, 3126.3], [5187.7, 3165.3], [5239.7, 3213.3]],   # riianw.js
          [[2568.0, 2821.0], [2601.0, 2826.9]], [[2640.0, 2825.9], [2683.9, 2834.4], [2699.0, 2831.5]], [[2527.8, 2770.0], [2527.8, 2805.0], [2558.0, 2810.4]],          # supeluse.js
          [[3045.6, 2573.1], [3055.9, 2555.9]], [[3069.6, 2496.6], [3073.4, 2517.2]],
          [[2507.2, 2496], [2508.8, 2660]], [[2503.4, 2494.9], [2452.2, 2545.5]]]                                                                         # villas.js
PLACES = frame.HAND                                                                   # (Pärnu's: the Mud Baths' garden)
CIRCUIT = 320.0 if frame.CITY == 'rapla' else 0.0                                      # (m round the middle of Rapla's kart track, which keeps what it has)


def thinned(L, plan, tall):
    """A line (n, 3: x, z, height) with only the points it needs: none further than `plan` m off in plan or `tall` in height."""
    keep, todo = {0, len(L) - 1}, [(0, len(L) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2:
            continue
        u = L[b, :2] - L[a, :2]
        n = math.hypot(*u) or 1e-6
        q = L[a + 1:b]
        t = np.clip(((q[:, :2] - L[a, :2]) @ u) / (n * n), 0, 1)
        off = np.maximum(np.hypot(*(q[:, :2] - L[a, :2] - t[:, None] * u).T) / plan, np.abs(q[:, 2] - L[a, 2] - t * (L[b, 2] - L[a, 2])) / tall)
        k = int(np.argmax(off))
        if off[k] > 1:
            keep.add(a + 1 + k); todo += [(a, a + 1 + k), (a + 1 + k, b)]
    return L[sorted(keep)]


_streets = []


def in_street(P):
    """Which places lie on a street's or a road's own tarmac: a gate that stood shut, a lorry's side, the works on a road that day."""
    if not _streets:
        A = np.array([(a[0] + (b[0] - a[0]) * k / m, a[1] + (b[1] - a[1]) * k / m, r['w'] / 2 - 0.2) for r in frame.vectors()['roads'] if r['type'] not in ('Rada', 'Kergliiklustee', 'Muu tee')
                      for a, b in zip(r['pts'], r['pts'][1:]) for m in [max(1, int(math.dist(a[:2], b[:2])))] for k in range(m)])
        _streets.extend((cKDTree(A[:, :2]), A[:, 2]))
    d, i = _streets[0].query(P)
    return d < _streets[1][i]


def kept(q):
    """The runs of a Tartu line that are the town's: a metre and a half clear of what a hand-made place built (its own fences among
    it), 50 m of a timed lap (tools/tartu/handmade.py) and off the streets. A stretch under three metres is none."""
    ok = ~(handmade.near(q[:, :2], 1.5) | handmade.laps(q[:, :2], 50) | in_street(q[:, :2]))
    a = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0]))
    return [q[i:j] for i, j in a.reshape(-1, 2) if j - i > 6]


_walls = []


def at_walls(q):
    """Whether a line runs along a house's own walls for most of its way (today's map, TT/etak.json): the house was being built when the
    flight went over, which gives no house there yet, so its footings, its scaffolding and its first boards stood as rows."""
    if not _walls:
        _walls.append(cKDTree([(a[0] + (b[0] - a[0]) * k / m, a[1] + (b[1] - a[1]) * k / m) for h in frame.etak() for a, b in zip(h['ring'], h['ring'][1:]) for m in [max(1, int(math.dist(a, b) / 0.5))] for k in range(m)]))
    return np.isfinite(_walls[0].query(q[:, :2], distance_upper_bound=1.5)[0]).mean() > 0.6


def clear(_):
    """After a new hand-made place in Tartu, without the flight's sheets: what of the town's two files stands in it goes, all else stays as it is."""
    at = lambda what: os.path.join(TOWN, f'{CITY}-{what}.bin')
    raw = gzip.decompress(open(at('greens'), 'rb').read()); X0, Z0 = frame.GREEN[:2]; w, h = struct.unpack('<2H', raw[:4]); zone = np.frombuffer(raw[4:], 'uint8').reshape(h, w).copy()
    q = np.stack(np.meshgrid(X0 + 4 * np.arange(w) + 2.0, Z0 + 4 * np.arange(h) + 2.0), -1).reshape(-1, 2); gone = handmade.near(q, 2.5).reshape(h, w) & (zone != 16); zone[gone] = 16
    open(at('greens'), 'wb').write(gzip.compress(raw[:4] + zone.tobytes(), 9, mtime=0))
    raw = gzip.decompress(open(at('yards'), 'rb').read()); o, out, count, took = 8, bytearray(), 0, 0
    for _ in range(struct.unpack('<I', raw[4:8])[0]):
        x, z, n, kind, v = struct.unpack('<2iH2B', raw[o:o + 12]); end = o + 12 + n * 5; p = np.frombuffer(raw[o + 12:end], np.dtype([('x', '<i2'), ('z', '<i2'), ('h', 'u1')]))
        c = np.c_[x + np.cumsum(p['x'].astype(int)), z + np.cumsum(p['z'].astype(int))]; ok = ~handmade.near(c / 100, 1.5)
        if ok.all(): out += raw[o:end]; count += 1; o = end; continue
        for run in np.split(np.arange(n), np.nonzero(np.diff(ok))[0] + 1):
            if not ok[run[0]] or len(run) < 2 or np.hypot(*(c[run[-1]] - c[run[0]])) < 300: continue
            d = np.diff(c[run], axis=0, prepend=c[run[:1]]); out += struct.pack('<2iH2B', *map(int, c[run[0]]), len(run), kind, v) + b''.join(struct.pack('<2hB', int(a), int(b), int(e)) for (a, b), e in zip(d, p['h'][run])); count += 1
        took += 1; o = end
    open(at('yards'), 'wb').write(gzip.compress(raw[:4] + struct.pack('<I', count) + bytes(out), 9, mtime=0)); print(int(gone.sum()), 'cells and', took, 'lines cleared'); cut()


def others(new, square):
    """The town's lines as they stand in its file, but for those whose middle is in one of the squares `new`: how many, and their bytes."""
    raw = gzip.decompress(open(os.path.join(TOWN, f'{CITY}-yards.bin'), 'rb').read())
    o, out, count = 8, bytearray(), 0
    for _ in range(struct.unpack('<I', raw[4:8])[0]):
        x, z, n = struct.unpack('<2iH', raw[o:o + 10]); end = o + 12 + n * 5
        p = np.frombuffer(raw[o + 12:end], np.dtype([('x', '<i2'), ('z', '<i2'), ('h', 'u1')]))[:n // 2 + 1]
        if square((x + p['x'].sum(dtype=int)) / 100, (z + p['z'].sum(dtype=int)) / 100) not in new: out += raw[o:end]; count += 1
        o = end
    return count, out


def write(args):
    new, G0 = {tuple(map(int, a.split('_'))) for a in args}, json.load(open(os.path.join(frame.DATA, 'meta.json')))['sector']['grid0']
    square = lambda x, z: (int((x - G0) // 640), int((z - G0) // 640))
    raw = gzip.decompress(open(os.path.join(TOWN, f'{CITY}-greens.bin'), 'rb').read())
    X0, Z0 = frame.GREEN[:2]
    w, h = struct.unpack('<2H', raw[:4])
    zone = np.frombuffer(raw[4:], 'uint8').reshape(h, w)
    zone_at = lambda x, z: int(zone[min(h - 1, max(0, int((z - Z0) // 4))), min(w - 1, max(0, int((x - X0) // 4)))])
    hand = np.concatenate([np.full((1, 2), 1e9)] + [np.linspace(a, b, max(2, int(math.dist(a, b) / 0.4))) for r in BYHAND for a, b in zip(r, r[1:])])
    hand = cKDTree(hand)
    fences, hedges = [], []
    for f in sorted(glob.glob(f'{OUT}/yards_*.npz')):
        d = np.load(f)
        for t, to in (('f', fences), ('b', hedges)):
            for L in np.split(d[t], np.cumsum(d[t + 'n'])[:-1]):
                if not len(L):
                    continue
                q = np.c_[d['x0'] + L[:, 0], d['z0'] - L[:, 1], L[:, 2], L[:, 4]]
                if new and (square(*q[len(q) // 2, :2]) not in new or at_walls(q)):
                    continue
                if hand.query(q[:, :2])[0].min() < 1.5 or zone_at(*q[len(q) // 2, :2]) == 15 or np.hypot(q[:, 0] - 20, q[:, 1]).min() < CIRCUIT or any(np.hypot(q[:, 0] - x, q[:, 1] - z).min() < r for x, z, r in PLACES):
                    continue
                to.extend(kept(q) if frame.CITY == 'tartu' else [q])
    # (one fence found twice, at its foot and at its top or on both of its faces: the longer line stays)
    fences.sort(key=lambda L: -len(L))
    P, of = np.concatenate([L[:, :2] for L in fences]), np.concatenate([np.full(len(L), i) for i, L in enumerate(fences)])
    tree, gone = cKDTree(P), np.zeros(len(fences), bool)
    for i, L in enumerate(fences):
        by = [any(of[j] < i and not gone[of[j]] for j in near) for near in tree.query_ball_point(L[:, :2], 0.9)]
        gone[i] = np.mean(by) > 0.6
    fences = [L for i, L in enumerate(fences) if not gone[i]]
    # a garden's fences: those whose ends meet, or go on past a gate in the same way and height
    ends = np.array([L[k, :3] for L in fences for k in (0, -1)])
    ways = np.array([(L[0, :2] - L[min(4, len(L) - 1), :2]) if k == 0 else (L[-1, :2] - L[-min(5, len(L)), :2]) for L in fences for k in (0, -1)])
    ways /= np.hypot(*ways.T)[:, None] + 1e-9
    of = list(range(len(fences)))

    def root(i):
        while of[i] != i:
            of[i] = of[of[i]]; i = of[i]
        return i
    for a, b in cKDTree(ends[:, :2]).query_pairs(6.0):
        d = ends[b, :2] - ends[a, :2]
        n = math.hypot(*d)
        if a // 2 != b // 2 and abs(ends[a, 2] - ends[b, 2]) < 0.2 and (n < 1.2 or (ways[a] @ ways[b] < -0.96 and ways[a] @ d / n > 0.96)):
            of[root(a // 2)] = root(b // 2)
    size = {}
    for i, L in enumerate(fences):
        size.setdefault(root(i), []).append(i)
    out, count, sums = bytearray(), 0, {}
    if new:
        count, out = others(new, square)

    def line(L, kind, x):
        nonlocal count
        p = np.round(L[:, :2] * 100).astype(int)
        out.extend(struct.pack('<iiHBB', *p[0], len(p), kind, x))
        for k in range(len(p)):
            dx, dz = p[k] - p[max(0, k - 1)]
            out.extend(struct.pack('<hhB', dx, dz, min(255, max(1, round(L[k, 2] * 50)))))
        count += 1
        s = sums.setdefault(kind, [0, 0, 0]); s[0] += 1; s[1] += np.hypot(*np.diff(L[:, :2], axis=0).T).sum(); s[2] += len(p)

    for r, l in size.items():
        A = np.concatenate([fences[i] for i in l])
        tall, m = float(np.median(A[:, 2])), A[np.argmin(np.hypot(*(A[:, :2] - A[:, :2].mean(0)).T)), :2]
        rng = np.random.default_rng(int(abs(m[0]) * 100) * 7919 + int(abs(m[1]) * 100))
        near = [zone_at(m[0] + a, m[1] + b) for a in (-14, 0, 14) for b in (-14, 0, 14)]
        home, plots, graves = near.count(HOME) > 2, near.count(PLOTS) > 2, near.count(GRAVES) > 1
        kinds = {PICKET: 0.0, BOARDS: 0.0, SLATS: 0.0, MESH: 0.0, IRON: 0.0, SHEET: 0.0}
        if graves:
            kinds.update({IRON: 0.6, MESH: 0.4})
        elif home or plots:
            kinds.update({PICKET: 0.62, MESH: 0.2, SLATS: 0.08, IRON: 0.1} if tall < 1.28 else {PICKET: 0.36, BOARDS: 0.2, MESH: 0.27, SLATS: 0.17} if tall < 1.55 else {BOARDS: 0.44, MESH: 0.32, SLATS: 0.24} if tall < 2.0 else {BOARDS: 0.6, SLATS: 0.15, SHEET: 0.25})
            if plots:
                kinds[MESH] += 0.4
        else:
            kinds.update({PICKET: 0.3, MESH: 0.45, IRON: 0.25} if tall < 1.28 else {MESH: 0.7, BOARDS: 0.2, IRON: 0.1} if tall < 1.7 else {MESH: 0.66, BOARDS: 0.16, SHEET: 0.18})
        kind = int(rng.choice(list(kinds), p=np.array(list(kinds.values())) / sum(kinds.values())))
        if tall < 0.92 and not home and sum(len(fences[i]) for i in l) * 0.5 > 18:
            kind = RAIL                                                                # (long, knee-high and no garden's: a road's guard rail)
        colour = 0 if kind == RAIL else int(rng.choice(COLOURS[kind]))
        for i in l:
            L = fences[i][:, :3].copy()
            L[:, 2] = ndimage.uniform_filter1d(L[:, 2], 9, mode='nearest')
            line(thinned(L, 0.07, 0.12), kind, colour)
    for L in hedges:
        # (a hedge's half width is its points' spread: some 1.7 of it to each side)
        L = L.copy(); L[:, 2] = ndimage.uniform_filter1d(L[:, 2], 5, mode='nearest')
        line(thinned(L[:, :3], 0.15, 0.2), HEDGE, int(min(255, max(25, np.median(L[:, 3]) * 3.4 * 50))))
    to = os.path.join(TOWN, f'{CITY}-yards.bin')
    data = gzip.compress(b'PYD1' + struct.pack('<I', count) + bytes(out), 9, mtime=0)
    open(to, 'wb').write(data)
    print(len(data) // 1024, 'KB;', {k: (a, round(b), c) for k, (a, b, c) in sorted(sums.items())}, '(lines, metres, points)')
    cut()


if __name__ == '__main__':
    {'lines': lines, 'write': write, 'clear': clear}[sys.argv[1]](sys.argv[2:])
