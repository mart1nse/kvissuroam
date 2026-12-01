"""Roads through tunnels and under bridges laid smooth: CITY=tallinn python3 tools/bake/smooth_levels.py GRIDS DATA [--osm=OSM.json] [--write] [--near=x,z,r]

Run AFTER lidar_decks.py (and under_decks.py), on the map as committed. GRIDS: the lidar grids of lidar_grid.py (one npz
per 1 km sheet), OSM: osm_bridges.py's list (its tunnel=* ways), both as for lidar_decks.py.

Martin, 1 Dec 2026: the Ülemiste junction (Peterburi tee under Järvevana tee and the railway) "very lumpy, bumpy and
with some cuts in the ground", and the road under the Pärnu mnt viaduct on A. H. Tammsaare tee humped. Two causes:

- Tunnels. lidar_decks.py repair_trenches() takes the scan's ground as the floor where it does not stand well above the
  floor round it, and finds the roof by an opening 151 m wide: under the 280 m Ülemiste tunnel the scan sees only the
  roof, so the floor was laid up to the street on top (34 m, where the portals are at 28 and 23.6 m), humped, and the
  lids over it lay on that ground in steps. Here a tunnel's covered stretch is where OpenStreetMap has the road as a
  tunnel, or where the scan's ground stands over a floor that climbs no steeper than 4 % from the open parts; the floor
  runs straight from portal to portal under it. The covered stretch gets one lid (k: 0) per carriageway end to end, its
  top the ground the scan saw over the tunnel and its two edges the terrain beside it (no step onto the grass); older
  lids under it are cut back.
- Roads under a bridge. repair_lower() laid the road under a deck from the scan 40 m each way, but only along the one
  piece of road that crosses (a street is cut into pieces at every junction): a short piece under the Pärnu viaduct had
  no scan beyond the deck and was left with the 1.1 m hump of the terrain model. Here the road is followed on through
  its junctions (the straightest way on) before it is laid.

Only the carriageway and a metre each side are laid; the terrain beside it, the decks over it and the map data are kept.
"""
import gzip
import json
import os
import sys

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
import shapely
from shapely.geometry import LineString, Point
from shapely.ops import linemerge, unary_union
from shapely.strtree import STRtree

from config import E0, N0, H0

GRIDS, DATA = sys.argv[1], sys.argv[2]
WRITE = '--write' in sys.argv
OSM = next((a[6:] for a in sys.argv if a.startswith('--osm=')), None)
NEAR = next(([float(v) for v in a[7:].split(',')] for a in sys.argv if a.startswith('--near=')), None)
meta = json.load(open(f'{DATA}/meta.json'))
vec = json.load(open(f'{DATA}/vectors.json'))
S, G0 = meta['sector']['size'], meta['sector']['grid0']
HN = meta['height']['n']
GRADE = 0.04            # the steepest a tunnel's floor climbs out of it (the scan's roof is found against this)
ROOF = 1.5              # the scan's ground this far over that floor is a roof
CLEAR = 4.2             # a covered floor under less headroom than this is not dug (a scan that saw a lorry, not a roof)


def near(x, z):
    return NEAR is None or np.hypot(x - NEAR[0], z - NEAR[1]) < NEAR[2]


# ---- the game's terrain and the lidar grids (as in lidar_decks.py)
_sec, _lid = {}, {}


def sector(sx, sz):
    k = (sx, sz)
    if k not in _sec:
        p = f'{DATA}/sec/{sx}_{sz}.kvs'
        if not os.path.exists(p):
            _sec[k] = None
        else:
            b = open(p, 'rb').read()
            if b[:2] == b'\x1f\x8b':
                b = gzip.decompress(b)
            _sec[k] = (np.frombuffer(b, '<u2', HN * HN, 32).reshape(HN, HN) * meta['height']['scale'] + meta['height']['offset']).copy()
    return _sec[k]


def terrain(x, z):
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float))
    out = np.full(x.shape, np.nan)
    sx, sz = np.floor((x - G0) / S).astype(int), np.floor((z - G0) / S).astype(int)
    for k in set(zip(sx.ravel().tolist(), sz.ravel().tolist())):
        H = sector(*k)
        if H is None:
            continue
        m = (sx == k[0]) & (sz == k[1])
        fx, fz = (x[m] - G0 - k[0] * S) / 2, (z[m] - G0 - k[1] * S) / 2
        c, r = np.minimum(fx.astype(int), HN - 2), np.minimum(fz.astype(int), HN - 2)
        fx, fz = fx - c, fz - r
        out[m] = (H[r, c] * (1 - fx) + H[r, c + 1] * fx) * (1 - fz) + (H[r + 1, c] * (1 - fx) + H[r + 1, c + 1] * fx) * fz
    return out


def lidar(name, x, z):
    x, z = np.asarray(x, float), np.asarray(z, float)
    e, n = E0 + x, N0 - z
    out = np.full(x.shape, np.nan)
    ke, kn = np.floor(e / 1000).astype(int), np.floor(n / 1000).astype(int)
    for k in set(zip(kn.ravel().tolist(), ke.ravel().tolist())):
        sheet = (k[0] - 6000) * 1000 + k[1]
        if sheet not in _lid:
            p = f'{GRIDS}/{sheet}.npz'
            _lid[sheet] = dict(np.load(p)) if os.path.exists(p) else None
        g = _lid[sheet]
        if g is None:
            continue
        m = (kn == k[0]) & (ke == k[1])
        col = np.clip((e[m] - k[1] * 1000).astype(int), 0, 999)
        row = np.clip(((k[0] + 1) * 1000 - n[m]).astype(int), 0, 999)
        out[m] = g[name][row, col] - H0
    return out


def ground_at(x, z, names=('g', 'u', 'b')):
    """The ground the scan saw, a 3 x 3 m median: ground class, else unclassified, else bridge deck."""
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float))
    out = np.full(x.shape, np.nan)
    for name in names:
        v = np.stack([lidar(name, x + i, z + j) for i in (-1, 0, 1) for j in (-1, 0, 1)])
        with np.errstate(all='ignore'):
            m = np.where(np.isfinite(v).sum(0) >= 3, np.nanmedian(v, 0), np.nan)
        out = np.where(np.isfinite(out), out, m)
    return out


changed = {}


def set_node(x, z, h):
    changed[(float(x), float(z))] = float(h)
    fx, fz = (x - G0) / S, (z - G0) / S
    for sx in {int(np.floor(fx)), int(np.floor(fx - 1e-9))}:
        for sz in {int(np.floor(fz)), int(np.floor(fz - 1e-9))}:
            H = sector(sx, sz)
            c, r = int(round((x - G0 - sx * S) / 2)), int(round((z - G0 - sz * S) / 2))
            if H is not None and 0 <= c < HN and 0 <= r < HN:
                H[r, c] = h


def write_heights():
    per = {}
    for (x, z), h in changed.items():
        fx, fz = (x - G0) / S, (z - G0) / S
        for sx in {int(np.floor(fx)), int(np.floor(fx - 1e-9))}:
            for sz in {int(np.floor(fz)), int(np.floor(fz - 1e-9))}:
                c, r = int(round((x - G0 - sx * S) / 2)), int(round((z - G0 - sz * S) / 2))
                if 0 <= c < HN and 0 <= r < HN:
                    per.setdefault((sx, sz), []).append((r, c, h))
    for (sx, sz), lst in per.items():
        p = f'{DATA}/sec/{sx}_{sz}.kvs'
        if not os.path.exists(p):
            continue
        raw = open(p, 'rb').read()
        b = bytearray(gzip.decompress(raw) if raw[:2] == b'\x1f\x8b' else raw)
        H = np.frombuffer(b, '<u2', HN * HN, 32).reshape(HN, HN)
        for r, c, h in lst:
            H[r, c] = int(np.clip(round((h - meta['height']['offset']) / meta['height']['scale']), 0, 65535))
        open(p, 'wb').write(gzip.compress(bytes(b), 6))
    return sorted(per)


# ---- roads (Tallinn's ring keeps its own in its map squares: read here, never written)
R = list(vec['roads'])
seen = {json.dumps(r['pts']) for r in R}
if os.path.isdir(f'{DATA}/sv'):
    for f in sorted(os.listdir(f'{DATA}/sv')):
        for r in json.load(open(f'{DATA}/sv/{f}')).get('roads', []):
            k = json.dumps(r['pts'])
            if k not in seen:
                seen.add(k)
                R.append(r)
R = [r for r in R if len(r['pts']) > 1]
lines = [LineString(r['pts']) for r in R]
nodes = {}
for i, r in enumerate(R):
    for end, a in ((0, r['pts'][0]), (1, r['pts'][-1])):
        nodes.setdefault((round(a[0] * 2) / 2, round(a[1] * 2) / 2), []).append((i, end))


def walk(pt, prev, dist, same=None):
    """Points along the straightest continuation of a road beyond pt (coming from prev); same(r): roads it may take."""
    out, used = [np.array(pt, float)], set()
    d0 = np.array(pt, float) - np.array(prev, float)
    d0 /= np.linalg.norm(d0) + 1e-9
    while dist > 0:
        best = None
        for j, e2 in nodes.get((round(out[-1][0] * 2) / 2, round(out[-1][1] * 2) / 2), []):
            if j in used or (same and not same(R[j])):
                continue
            q = np.array(R[j]['pts'], float)
            q = q if e2 == 0 else q[::-1]
            if np.hypot(*(q[0] - out[-1])) > 0.6 or len(q) < 2:
                continue
            d = q[min(2, len(q) - 1)] - q[0]
            d /= np.linalg.norm(d) + 1e-9
            if best is None or d @ d0 > best[0]:
                best = (d @ d0, j, q)
        if best is None or best[0] < 0.8:
            break
        used.add(best[1])
        out += list(best[2][1:])
        dist -= LineString(best[2]).length
        d0 = best[2][-1] - best[2][-2]
        d0 /= np.linalg.norm(d0) + 1e-9
    return out[1:]


def lay(P, fl, wgt, w, keep_out=None):
    """Terrain nodes along the line P (1 m stations) within w/2 + 1 m of it to fl, by weight wgt (none inside keep_out).
    Returns the most moved."""
    ln = LineString(P)
    cor = ln.buffer(w / 2 + 1.0, cap_style=2)
    if keep_out is not None:
        cor = cor.difference(keep_out)
        if cor.is_empty:
            return 0.0
    x0, z0, x1, z1 = cor.bounds
    nx0, nz0 = np.ceil((x0 - G0) / 2) * 2 + G0, np.ceil((z0 - G0) / 2) * 2 + G0
    NX, NZ = np.meshgrid(np.arange(nx0, x1, 2.0), np.arange(nz0, z1, 2.0))
    NX, NZ = NX.ravel(), NZ.ravel()
    sel = shapely.contains_xy(cor, NX, NZ)
    NX, NZ = NX[sel], NZ[sel]
    if not len(NX):
        return 0.0
    _, j = cKDTree(P).query(np.c_[NX, NZ])
    old = terrain(NX, NZ)
    worst = 0.0
    for x, z, k, o in zip(NX, NZ, j, old):
        if not np.isfinite(o) or wgt[k] <= 0:
            continue
        v = o + (fl[k] - o) * wgt[k]
        if abs(v - o) < 0.05:
            continue
        worst = max(worst, abs(v - o))
        set_node(x, z, v)
    return worst


def runs(mask):
    lab, k = ndimage.label(mask)
    return [np.nonzero(lab == i)[0] for i in range(1, k + 1)]


# ---- OpenStreetMap's tunnels
osm_tun = []
if OSM:
    for w in json.load(open(OSM)):
        if w.get('tu') and w['tu'] != 'no' and w.get('hw') and len(w['pts']) > 1:
            osm_tun.append(LineString([p[:2] for p in w['pts']]))
osm_tree = STRtree(osm_tun) if osm_tun else None


def in_osm_tunnel(P):
    """Stations of P that run along one of OpenStreetMap's road tunnels (within 5 m, and the same way)."""
    out = np.zeros(len(P), bool)
    if osm_tree is None:
        return out
    ln = LineString(P)
    for j in osm_tree.query(ln.buffer(6)):
        t = osm_tun[j]
        d = shapely.distance(shapely.points(P), t)
        for i in np.nonzero(d < 5)[0]:
            a, b = P[max(i - 2, 0)], P[min(i + 2, len(P) - 1)]
            s = t.project(Point(P[i]))
            c, e = t.interpolate(max(s - 2, 0)), t.interpolate(min(s + 2, t.length))
            u, v = b - a, np.array([e.x - c.x, e.y - c.y])
            if abs(u @ v) > 0.8 * (np.linalg.norm(u) * np.linalg.norm(v) + 1e-9):
                out[i] = True
    return out


def envelope(f, grade):
    """The lowest line under f that climbs no steeper than grade (per station)."""
    e = f.copy()
    for i in range(1, len(e)):
        e[i] = min(e[i], e[i - 1] + grade)
    for i in range(len(e) - 2, -1, -1):
        e[i] = min(e[i], e[i + 1] + grade)
    return e


# ---- part 1: tunnels
def tunnels():
    tun = [i for i, r in enumerate(R) if r.get('e') == -1 and r['type'] != 'Rada']
    if not tun:
        return [], []
    # (a footpath's ramp beside a road in a cutting, the Juhkentali tunnel's at Ülemiste: the road's floor wins)
    foot = lambda i: R[i]['type'] == 'Kergliiklustee'
    roads_cut = unary_union([lines[i].buffer(R[i]['w'] / 2 + 1.5, cap_style=2) for i in tun if not foot(i)])
    merged = linemerge([lines[i] for i in tun])
    lids, report = [], []
    chs = list(merged.geoms if hasattr(merged, 'geoms') else [merged])
    for ch in chs:
        if ch.length < 8:
            continue
        mine = [i for i in tun if lines[i].distance(ch) < 0.01 and ch.buffer(0.05).contains(lines[i])]
        if not mine:
            continue
        w = max(R[i]['w'] for i in mine)
        name = max((R[i].get('name') or '' for i in mine), key=len)
        c = [np.array(q[:2], float) for q in ch.coords]
        pre, post = walk(c[0], c[1], 15)[::-1], walk(c[-1], c[-2], 15)
        ln = LineString(pre + c + post)
        P = np.array([ln.interpolate(t).coords[0] for t in np.arange(0, ln.length, 1.0)])
        if len(P) < 8 or not any(near(*p) for p in P):
            continue
        s0 = LineString(pre + [c[0]]).length if pre else 0.0
        a, b = s0, s0 + ch.length
        f = ground_at(P[:, 0], P[:, 1])
        fin = np.isfinite(f)
        if fin.mean() < 0.4:
            continue
        f = np.interp(np.arange(len(P)), np.nonzero(fin)[0], f[fin])
        cov = in_osm_tunnel(P) | (f - envelope(f, GRADE) > ROOF)
        cov = ndimage.binary_closing(cov, iterations=4)
        cov = ndimage.binary_dilation(cov, iterations=3)
        st = np.arange(len(P), dtype=float)
        cov &= (st > a - 2) & (st < b + 2)
        good = ~cov & fin
        if good.sum() < 4:
            continue
        fl = np.interp(st, np.nonzero(good)[0], f[good])
        fl = ndimage.uniform_filter1d(ndimage.median_filter(fl, 5, mode='nearest'), 7, mode='nearest')
        # a covered run whose roof is too low over the floor laid under it, or that reaches an end of the line with no
        # open floor beyond it to lay from, keeps its terrain
        keep = np.zeros(len(P), bool)
        for m in runs(cov):
            if m[0] == 0 or m[-1] == len(P) - 1 or np.percentile(f[m] - fl[m], 25) < CLEAR:
                keep[m] = True
        t = terrain(P[:, 0], P[:, 1])
        wgt = np.clip(1 - np.maximum(a - st, st - b) / 15.0, 0, 1)
        wgt[keep] = 0
        dev = np.abs(fl - t) * wgt
        on_foot = all(foot(i) for i in mine)
        moved = lay(P, fl, wgt, w, roads_cut if on_foot else None) if np.nanmax(dev) >= 0.1 else 0.0
        covered = [m for m in runs(cov & ~keep) if len(m) >= 3]
        # where the scan sees the floor itself the trench is open to the sky: no lid there (terrain.py laid some along
        # open cuttings, Järvevana tee south of Ülemiste: their ends stood 1.3 m over the road in the cutting)
        op = good & (np.abs(f - fl) < 0.6) & (st > a) & (st < b)
        for m in runs(op):
            if len(m) >= 4:
                opens.append(LineString(P[m]).buffer(w / 2 + 1.0, cap_style=2))
        report.append('tunnel %-28s (%6.0f, %6.0f) %4.0f m, covered %4.0f m, floor %5.1f..%5.1f, moved up to %.1f m' % (
            name[:28], P[len(P) // 2, 0], P[len(P) // 2, 1], ch.length, sum(len(m) for m in covered), fl[int(a):int(b)].min(), fl[int(a):int(b)].max(), moved))
        for m in covered:
            # (the lid from portal to portal: not out over the open trench that the run was widened onto)
            roof = np.nonzero(f[m] - fl[m] >= CLEAR - 0.5)[0]
            if len(roof) >= 3:
                k = m[roof[0]:roof[-1] + 1]
                lids.append((P[k], w, fl[k]))
    return lids, report


opens = []              # the open stretches of the trenches


def lay_lids(lids, before):
    """One lid along each covered stretch: across, the scan's ground over the tunnel, its edges on the terrain beside."""
    corr = unary_union([LineString(P).buffer(w / 2 + 3.5, cap_style=2) for P, w, _ in lids]) if lids else None   # (dug, and the 2 m grid beside)
    new = []
    for P, w, fl in lids:
        half = (w + 1.0) / 2 + 5.2
        k = np.arange(0, len(P), 2)
        if k[-1] != len(P) - 1:
            k = np.r_[k, len(P) - 1]
        Q = P[k]
        g = np.gradient(Q, axis=0)
        g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9
        n = np.c_[-g[:, 1], g[:, 0]]
        u = np.linspace(1, -1, 9)                               # left edge to right edge
        X, Z = Q[:, 0, None] + n[:, 0, None] * half * u[None, :], Q[:, 1, None] + n[:, 1, None] * half * u[None, :]
        top = ground_at(X.ravel(), Z.ravel(), ('g', 'u')).reshape(X.shape)
        ter = before(X.ravel(), Z.ravel()).reshape(X.shape)
        dug = shapely.contains_xy(corr, X.ravel(), Z.ravel()).reshape(X.shape)
        Y = np.where(dug, top, ter)                             # (the terrain beside the trench is the ground on top)
        # where the scan looks down into an open trench beside (the other carriageway's portal is further on), the
        # lid goes straight across from the ground on both sides of it instead
        for i in range(len(Q)):
            ok = ~dug[i] & np.isfinite(ter[i])
            if ok.sum() >= 2:
                line = np.interp(np.arange(9), np.nonzero(ok)[0], ter[i][ok])
                low = dug[i] & ~(Y[i] > line - 1.0)
                Y[i][low] = line[low]
        for i in range(len(Q)):                                 # holes in the scan: straight across
            row, ok = Y[i], np.isfinite(Y[i])
            if ok.sum() >= 2:
                Y[i] = np.interp(np.arange(9), np.nonzero(ok)[0], row[ok])
            else:
                Y[i] = np.nan
        for j in range(9):
            col, ok = Y[:, j], np.isfinite(Y[:, j])
            if ok.sum() >= 2:
                Y[:, j] = ndimage.uniform_filter1d(ndimage.median_filter(np.interp(np.arange(len(Q)), np.nonzero(ok)[0], col[ok]), 5, mode='nearest'), 3, mode='nearest')
        for j in (0, 8):                                        # the edges on the terrain beside, where it is not dug
            Y[:, j] = np.where(np.isfinite(ter[:, j]) & ~dug[:, j], ter[:, j], Y[:, j])
        # its ends only where the whole width stands well over the floor (no lid lying down in the open trench)
        ok = np.nonzero(np.nanmin(Y[:, 2:7], axis=1) - fl[k] >= CLEAR - 1.0)[0]
        if len(ok) < 2:
            continue
        Q, Y = Q[ok[0]:ok[-1] + 1], Y[ok[0]:ok[-1] + 1]
        for i in range(min(4, len(Y) - 1) - 1, -1, -1):          # (the portal's last metres level with the roof behind)
            Y[i] = np.maximum(Y[i], Y[i + 1] - 0.3)
        for i in range(max(len(Y) - 4, 1), len(Y)):
            Y[i] = np.maximum(Y[i], Y[i - 1] - 0.3)
        if not np.isfinite(Y).all():
            continue
        new.append({'k': 0, 'hw': round(float(half), 2),
                    'pts': [[round(float(Q[i, 0]), 2), round(float(Q[i, 1]), 2)] + [round(float(v), 2) for v in Y[i]] for i in range(len(Q))]})
    # older lids under the new ones, or over an open trench where no road or path crosses it: cut back to the rest
    cover = [LineString([p[:2] for p in d['pts']]).buffer(d['hw'] - 1.0, cap_style=2) for d in new]
    if opens:
        op = unary_union(opens)
        cross = [lines[i].buffer(R[i]['w'] / 2 + 2.0) for i in STRtree(lines).query(op, 'intersects')
                 if R[i].get('e') != -1 and R[i]['type'] != 'Rada']
        cover.append(op.difference(unary_union(cross)) if cross else op)
    cover = unary_union(cover) if cover else None
    kept, cut = [], 0
    for d in vec['decks']:
        if d['k'] != 0 or cover is None:
            kept.append(d)
            continue
        Pp = np.array([p[:2] for p in d['pts']])
        inside = shapely.contains_xy(cover, Pp[:, 0], Pp[:, 1])
        if not inside.any():
            kept.append(d)
            continue
        cut += 1
        for m in runs(~inside):
            if len(m) >= 2 and LineString(Pp[m]).length >= 3:
                kept.append(dict(d, pts=[d['pts'][i] for i in m]))
    # an older lid's end that slopes down into the trench (terrain.py laid them to the ground they ended on: the Loo
    # cutting's footpath lid came down to the road at both ends, a ramp up onto its top): only what stands at least
    # 2 m over the floor of a road or path in the cutting stays
    cuts = unary_union([lines[i].buffer(R[i]['w'] / 2 + 1.0, cap_style=2) for i, r in enumerate(R) if r.get('e') == -1 and r['type'] != 'Rada'])
    out = []
    for d in kept:
        if d['k'] != 0 or not any(near(*p[:2]) for p in d['pts']):
            out.append(d)
            continue
        Pp = np.array([p[:2] for p in d['pts']])
        c = np.array([p[2 + (len(p) - 3) // 2] for p in d['pts']])
        bad = shapely.contains_xy(cuts, Pp[:, 0], Pp[:, 1]) & (c - terrain(Pp[:, 0], Pp[:, 1]) < 2.0)
        if not bad.any():
            out.append(d)
            continue
        cut += 1
        for m in runs(~bad):
            if len(m) >= 2 and LineString(Pp[m]).length >= 3:
                out.append(dict(d, pts=[d['pts'][i] for i in m]))
    vec['decks'] = out + new
    return len(new), cut


# ---- part 2: roads under bridges
def under_decks():
    decks = [d for d in vec['decks'] if d['k'] == 1 and not d.get('wall')]
    polys, hcs = [], []
    for d in decks:
        Pp = np.array([p[:2] for p in d['pts']])
        if len(Pp) < 2:
            continue
        hw = np.array(d['ws']) if d.get('ws') else np.full(len(Pp), d['hw'])
        g = np.gradient(Pp, axis=0)
        g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9
        nrm = np.c_[-g[:, 1], g[:, 0]] * hw[:, None]
        from shapely.geometry import Polygon
        poly = Polygon(np.r_[Pp + nrm, (Pp - nrm)[::-1]]).buffer(0)
        if poly.is_empty:
            continue
        polys.append(poly)
        top = np.array([min(p[2:]) for p in d['pts']])
        tr = cKDTree(Pp)
        hcs.append(lambda x, z, tr=tr, top=top: top[tr.query(np.c_[x, z])[1]])
    dt = STRtree(polys)
    # (a road over a cutting that a higher deck crosses too, Narva mnt over the Loo road under a footbridge: laid
    # to the scan it would fill the cutting up to itself, so the cuttings and tunnels keep their floors)
    cut_all = unary_union([lines[i].buffer(R[i]['w'] / 2 + 1.5, cap_style=2) for i, r in enumerate(R)
                           if r.get('e') == -1 and r['type'] != 'Rada'])
    done, report = set(), []
    for i, r in enumerate(R):
        if r.get('e') in (1, -1) or r['type'] in ('Rada', 'Kergliiklustee') or not any(near(*p) for p in r['pts']):
            continue
        g = lines[i]
        for j in dt.query(g):
            poly, hc = polys[j], hcs[j]
            x = g.intersection(poly)
            if x.is_empty or x.length < 1:
                continue
            m = x.interpolate(0.5, normalized=True)
            if float(hc([m.x], [m.y])[0]) - float(terrain(m.x, m.y)[0]) < 2.5:
                continue                                        # no room under it: this road goes onto the deck
            key = (j, round(m.x / 4), round(m.y / 4))
            if key in done:
                continue
            done.add(key)
            # the road on through its junctions, 60 m each way (the straightest way on, never up onto a bridge)
            c = [np.array(q, float) for q in g.coords]
            low = lambda rr: rr.get('e') != 1
            ln = LineString(walk(c[0], c[1], 60, low)[::-1] + c + walk(c[-1], c[-2], 60, low))
            s = ln.project(m)
            a, b = max(s - 45, 0), min(s + 45, ln.length)
            P = np.array([ln.interpolate(t).coords[0] for t in np.arange(a, b, 1.0)])
            if len(P) < 20:
                continue
            under = shapely.contains_xy(poly.buffer(0.5), P[:, 0], P[:, 1])
            gv = np.stack([lidar(nm, P[:, 0] + dx, P[:, 1] + dz) for nm in ('g', 'u') for dx in (-1, 0, 1) for dz in (-1, 0, 1)])
            with np.errstate(all='ignore'):
                f = np.where(np.isfinite(gv).sum(0) >= 2, np.nanmedian(gv, 0), np.nan)
            hd = hc(P[:, 0], P[:, 1])
            f[under & (f > hd - 2.5)] = np.nan                   # the deck's own points
            # (a lorry, a pier or the underside of the bridge seen from the side: the road is the lowest surface, so
            # what stands over a line that climbs no steeper than 8 % from the rest of it is not road)
            fin = np.isfinite(f)
            if fin.sum() >= 2:
                e = envelope(np.interp(np.arange(len(P)), np.nonzero(fin)[0], f[fin]), 0.08)
                f[fin & (f - e > 0.4)] = np.nan
            fin = np.isfinite(f)
            # (also the road's own points under the deck where the scan saw them: the bridge only hides some)
            if fin.sum() < 10 or not fin[:np.argmax(under)].any() or not fin[len(P) - np.argmax(under[::-1]):].any():
                continue
            st = np.arange(len(P), dtype=float)
            fl = np.interp(st, np.nonzero(fin)[0], f[fin])
            fl = ndimage.uniform_filter1d(ndimage.median_filter(fl, 5, mode='nearest'), 5, mode='nearest')
            if (hd - fl)[under].min() < 2.5:
                continue
            t = terrain(P[:, 0], P[:, 1])
            if np.nanmax(np.abs(fl - t)) < 0.15:
                continue
            k0, k1 = np.nonzero(under)[0][[0, -1]]
            wgt = np.clip(1 - np.maximum(k0 - st, st - k1) / 15.0, 0, 1)
            moved = lay(P, fl, wgt, r['w'], cut_all)
            if moved > 0.3:
                report.append('road under a deck laid: %-30s (%6.0f, %6.0f) up to %.1f m' % ((r.get('name') or r['type'])[:30], m.x, m.y, moved))
    return report


# ---- part 3: a deck that dips onto what it crosses
def mend_decks():
    """A deck that lidar_decks.py laid partly on another structure's points: the bridge it crosses over, a lower
    road's bridge under a ramp (Muuga, Iru, Kadriorg, Paljassaare, Tallinn), so its top dropped 2 to 7 m for a few
    metres and a car flew off it. Where the top steps more than 0.5 m at over 15 %, it is laid to the highest of the
    deck, the scan's bridge and unclassified points (the top of a ramp), median over 15 stations (no lamp post or lorry,
    and a hole up to 7 stations long, Kroodi),
    wherever the deck is more than 0.6 m below that."""
    out = []
    for d in vec['decks']:
        if d['k'] != 1 or not any(near(*p[:2]) for p in d['pts']):
            continue
        P = d['pts']
        c = np.array([p[2 + (len(p) - 3) // 2] for p in P])
        xz = np.array([p[:2] for p in P])
        ds = np.r_[np.hypot(*np.diff(xz, axis=0).T), 0]
        dc = np.abs(np.diff(c))
        if not ((dc > 0.5) & (dc / np.maximum(ds[:-1], 1e-6) > 0.15)).any():
            continue
        b, u = lidar('b', xz[:, 0], xz[:, 1]), lidar('u', xz[:, 0], xz[:, 1])
        top = np.nanmax(np.stack([c, b, u]), axis=0)
        rob = ndimage.median_filter(top, min(15, len(c) // 2 * 2 - 1), mode='nearest')
        low = c < rob - 0.6
        if not low.any():
            continue
        new = np.where(low, rob, c)
        near_low = ndimage.binary_dilation(low, iterations=2)     # (eased in over a station or two each side)
        new = np.where(near_low, ndimage.uniform_filter1d(new, 3, mode='nearest'), c)
        delta = np.maximum(new - c, 0.0)
        for i, p in enumerate(P):
            if delta[i] > 0.05:
                for j in range(2, len(p)):
                    p[j] = round(p[j] + float(delta[i]), 2)
        # (its heights along each line across were taken from those points too: each laid smooth along the deck)
        H = np.array([p[2:] for p in P], float)
        if len(H) >= 5:
            H = ndimage.uniform_filter1d(ndimage.median_filter(H, size=(5, 1), mode='nearest'), 3, axis=0, mode='nearest')
            for i, p in enumerate(P):
                p[2:] = [round(float(v), 2) for v in H[i]]
        c2 = np.array([p[2 + (len(p) - 3) // 2] for p in P])
        out.append('deck mended: %-20s (%6.0f, %6.0f) %d stations raised up to %.1f m, worst step now %.2f m' % (
            (d.get('n') or '')[:20], xz[len(xz) // 2, 0], xz[len(xz) // 2, 1], int((delta > 0.05).sum()), delta.max(), np.abs(np.diff(c2)).max()))
    return out


if __name__ == '__main__':
    print('\n'.join(mend_decks()))
    lids, rep = tunnels()
    print('\n'.join(rep))
    # (the terrain beside a trench is not dug, only the carriageway and a metre each side: it is the ground on top)
    print('lids (new, older ones cut back):', lay_lids(lids, terrain))
    print('\n'.join(under_decks()))
    print('terrain nodes changed:', len(changed))
    if WRITE:
        secs = write_heights()
        json.dump(vec, open(f'{DATA}/vectors.json', 'w'), ensure_ascii=False, separators=(',', ':'))
        print('written; sectors changed:', ' '.join(f'{a}_{b}' for a, b in secs))
