#!/usr/bin/env python3
"""The baked town put into the city's data so that only a page that asks for it reads it.

  ATTACH=rongu CITY=tartu python3 tools/attach/publish.py WORK public/data public/data/rongu DTM_25m_eesti.tif

WORK is what bake.py and the tools after it wrote (meta.json, vectors.json, sec/, props.json, signs.json, busstops.json, fuel.json,
stores.json); the last is the country's 25 m terrain model (geoportaal.maaruum.ee, page_id=614, mp_korgusmudelid). The new squares' own files go beside the city's (sec/, sv/: no page asks for a square its meta.json does not list);
what is the whole map's goes into the town's folder: meta.json (every square, the outline, what brings its own roads), the few
vectors that are made once for the whole map (water, walls, decks, wide areas), the squares the old edge ran through made again
(sec/), the far ground's heights (coarse.bin), svmap.json, bus stops, fuel stations and stores.
The ground of the city's own squares stays what it was, and runs into the new over 60 m past the old edge.
"""
import gzip
import json
import math
import os
import struct
import sys

import numpy as np
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
from town import E0, GRID0, H0, N0, SECTOR, is_town, load  # noqa

WORK, CITY, OWN, FAR = sys.argv[1:5]
T = load()
read = lambda d, f: json.load(open(f'{d}/{f}')) if os.path.exists(f'{d}/{f}') else None  # noqa


def write(d, f, v):
    os.makedirs(os.path.dirname(f'{d}/{f}'), exist_ok=True)
    with open(f'{d}/{f}', 'w') as fh:
        json.dump(v, fh, separators=(',', ':'), ensure_ascii=False)
    return os.path.getsize(f'{d}/{f}')


meta, was = read(WORK, 'meta.json'), read(CITY, 'meta.json')
NEW, TOUCHED = {tuple(s) for s in T['new']}, {tuple(s) for s in T['touched']}
MADE = NEW | TOUCHED
HAD = {tuple(s[:2]) for s in was['sector']['list']}
sq = lambda x, z: (math.floor((x - GRID0) / SECTOR), math.floor((z - GRID0) / SECTOR))  # noqa
name = lambda s: f'{s[0]}_{s[1]}'  # noqa
HN, Q, OFF = meta['height']['n'], meta['height']['scale'], meta['height']['offset']
STEP = SECTOR / (HN - 1)

# ---------------------------------------------------------------- the ground: the old map's own where it had one
sx0, sz0 = min(a for a, _ in MADE) - 1, min(b for _, b in MADE) - 1
nx, nz = max(a for a, _ in MADE) - sx0 + 2, max(b for _, b in MADE) - sz0 + 2
G = lambda: np.full((nz * (HN - 1) + 1, nx * (HN - 1) + 1), np.nan, 'float32')  # noqa
fresh, old = G(), G()
blob = {}


def heights(path):
    d = gzip.open(path).read()
    return d, np.frombuffer(d, '<u2', HN * HN, 32).reshape(HN, HN) * Q + OFF


at = lambda s: np.s_[(s[1] - sz0) * (HN - 1):(s[1] - sz0) * (HN - 1) + HN, (s[0] - sx0) * (HN - 1):(s[0] - sx0) * (HN - 1) + HN]  # noqa
for s in MADE:
    blob[s], h = heights(f'{WORK}/sec/{name(s)}.kvs')
    fresh[at(s)] = h
near = {s for s in HAD if sx0 <= s[0] < sx0 + nx and sz0 <= s[1] < sz0 + nz}
for s in near:
    old[at(s)] = heights(f'{CITY}/sec/{name(s)}.kvs')[1]
xs, zs = GRID0 + sx0 * SECTOR + np.arange(fresh.shape[1]) * STEP, GRID0 + sz0 * SECTOR + np.arange(fresh.shape[0]) * STEP
from PIL import Image, ImageDraw  # noqa: E402
im = Image.new('L', (len(xs), len(zs)))
ImageDraw.Draw(im).polygon([((x - xs[0]) / STEP, (z - zs[0]) / STEP) for x, z in was['boundary']], fill=1)
kept = np.asarray(im) > 0                                    # the old map's drivable ground, and every square that stays as it was
for s in near - TOUCHED:
    kept[at(s)] = True
kept &= np.isfinite(old)
far, (r, c) = ndimage.distance_transform_edt(~kept, sampling=STEP, return_indices=True)
diff = np.where(np.isfinite(old) & np.isfinite(fresh), old - fresh, np.nan)
known = np.isfinite(diff)
rr, cc = ndimage.distance_transform_edt(~known, return_distances=False, return_indices=True)
diff = diff[rr, cc]
w = np.clip(1 - far / 60, 0, 1)
w = w * w * (3 - 2 * w)
out = fresh + diff * w
print('ground at the old edge: moved by', np.round(np.nanpercentile(np.abs(diff[kept & np.isfinite(fresh)]), [50, 95, 99.5]), 3).tolist(), 'm (median, 95 %, 99.5 %)')
DN, SN = meta['sdf']['n'], meta['surface']['n']
size = 0
for s in sorted(MADE):
    d, h = blob[s], out[at(s)]
    hq = np.ascontiguousarray(np.clip(np.round((h - OFF) / Q), 0, 65535).astype('<u2')).tobytes()
    new = d[:32] + hq + d[32 + len(hq):]
    nv, nt = struct.unpack_from('<2I', d, 16)
    o = 32 + len(hq) + SN * SN + DN * DN + nv * 15
    if nt:                                                    # trees go with the ground
        tr = np.frombuffer(d, '<f4', nt * 6, o).reshape(-1, 6).copy()
        u, v = (tr[:, 0] - (GRID0 + s[0] * SECTOR)) / STEP, (tr[:, 2] - (GRID0 + s[1] * SECTOR)) / STEP
        ok = (u >= 0) & (v >= 0) & (u <= HN - 1) & (v <= HN - 1)
        mv = h - fresh[at(s)]
        tr[ok, 1] += mv[np.round(v[ok]).astype(int), np.round(u[ok]).astype(int)]
        new = new[:o] + tr.astype('<f4').tobytes() + new[o + nt * 24:]
    p = f'{CITY if s in NEW else OWN}/sec/{name(s)}.kvs'
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'wb').write(gzip.compress(new, 9))
    size += os.path.getsize(p)
print(len(MADE), 'squares', round(size / 1e6, 1), 'MB')

# ---------------------------------------------------------------- the far ground: the old map's heights where it had them
co, cw = meta['coarse'], was['coarse']
O = np.fromfile(f'{CITY}/coarse.bin', '<u2').reshape(cw['nz'], cw['nx'])
assert co['res'] == cw['res']
cx, cz = co['x0'] + np.arange(co['nx']) * co['res'], co['z0'] + np.arange(co['nz']) * co['res']
i0, j0 = round((cw['x0'] - co['x0']) / co['res']), round((cw['z0'] - co['z0']) / co['res'])
own = np.zeros((co['nz'], co['nx']), bool)
own[j0:j0 + cw['nz'], i0:i0 + cw['nx']] = True
own &= ~is_town(T, cx[None, :], cz[:, None])


def land(e0, n0, h0):
    """The country's 25 m terrain model at the far grid's points, for a frame."""
    import rasterio
    from rasterio.windows import from_bounds
    with rasterio.open(FAR) as ds:
        a = ds.read(1, window=from_bounds(e0 + cx[0] - 60, n0 - cz[-1] - 60, e0 + cx[-1] + 60, n0 - cz[0] + 60, ds.transform), boundless=True, fill_value=-9999)
        t = ds.window_transform(from_bounds(e0 + cx[0] - 60, n0 - cz[-1] - 60, e0 + cx[-1] + 60, n0 - cz[0] + 60, ds.transform))
    a = a.astype('float32')
    a[a < -100] = 0
    cc, rr = np.meshgrid((e0 + cx - t.c) / t.a - 0.5, (n0 - cz - t.f) / t.e - 0.5)
    return ndimage.map_coordinates(a, [rr, cc], order=1, mode='nearest') - h0


J = T['join']                                                 # (the two grounds run into one another at the join, as sources.py has the near one)
wt = np.clip((J['blend'] + (cx - J['x'] if J.get('side') == 'east' else J['x'] - cx)) / (2 * J['blend']), 0, 1)[None, :] * ((cz > J['z0']) & (cz < J.get('z1', 1e9)))[:, None]
C = land(E0, N0, H0) * (1 - wt) + land(T['E0'], T['N0'], T['H0']) * wt
# where the sharp ground is, its own mean round each point
fine = ndimage.uniform_filter(np.where(np.isfinite(out), out, 0), 9) / np.maximum(ndimage.uniform_filter(np.isfinite(out).astype('float32'), 9), 1e-6)
for j, z in enumerate(cz):
    r = int(round((z - zs[0]) / STEP))
    if 0 <= r < len(zs):
        c = np.round((cx - xs[0]) / STEP).astype(int)
        ok = (c >= 0) & (c < len(xs))
        ok[ok] &= np.isfinite(out[r, c[ok]])
        C[j, ok] = fine[r, c[ok]]
C = np.clip(np.round((C - OFF) / Q), 0, 65535).astype('<u2')
P = np.zeros_like(C)
P[j0:j0 + cw['nz'], i0:i0 + cw['nx']] = O
C[own] = P[own]
C.astype('<u2').tofile(f'{OWN}/coarse.bin')
print('far ground', C.shape, "of it the old map's", round(own.mean(), 2))

# ---------------------------------------------------------------- roads and areas: what the old map does not have, a file a square
vec, had = read(WORK, 'vectors.json'), read(CITY, 'vectors.json')
end = lambda p: (round(p[0], 1), round(p[1], 1))  # noqa
key = lambda r: tuple(sorted((end(r['pts'][0]), end(r['pts'][-1])))) + (len(r['pts']),)  # noqa
# (a square of the city's may bring its own roads, sv/: those at the edge are the city's too, and a square the edge ran through keeps them)
edge = {s for s in HAD if any(max(abs(s[0] - t[0]), abs(s[1] - t[1])) <= 2 for t in TOUCHED)}
city_sv = {s: read(CITY, f'sv/{name(s)}.json') for s in edge if name(s) in was['sector'].get('sv', [])}
HAVE = {key(r) for v in [had, *city_sv.values()] for r in v.get('roads', []) if len(r.get('pts') or []) > 1}
per = {s: {'roads': [], 'areas': []} for s in MADE}


def squares(pts, pad):
    ks = set()
    for a, b in zip(pts, pts[1:] if len(pts) > 1 else pts):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 10) + 1)
        for k in range(n + 1):
            x, z = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
            ks |= {sq(x + i, z + j) for i in (-pad, 0, pad) for j in (-pad, 0, pad)}
    return ks


def simple(p, tol=3.0):
    from shapely.geometry import LineString
    return [[round(x), round(z)] for x, z in LineString(p).simplify(tol).coords]


base, moved, lost, far_roads = len(had['roads']) + 100000, 0, 0, []
for i, r in enumerate(vec['roads']):
    if len(r.get('pts') or []) < 2 or key(r) in HAVE:
        continue
    ks = squares(r['pts'], r.get('w', 6) / 2 + 6)
    lost += bool(ks & (HAD - TOUCHED))
    for k in ks & MADE:
        per[k]['roads'].append(dict(r, id=base + i))
    moved += 1
    far_roads.append({kk: r[kk] for kk in ('name', 'label', 'type', 'w') if kk in r} | {'pts': simple(r['pts'])})
print('roads', moved, 'new,', lost, 'of them reach into squares left as they were')
add = {'water': [], 'areas': [], 'walls': [], 'decks': []}
ring = lambda a: (end(a['outer'][0]), len(a['outer']))  # noqa
A = {ring(a) for v in [had, *city_sv.values()] for a in v.get('areas', [])}
for a in vec['areas']:
    if ring(a) in A:
        continue
    ks = squares(a['outer'] + a['outer'][:1], 6) & MADE
    if len(ks) > 6:
        add['areas'].append(a)
    else:
        for k in ks:
            per[k]['areas'].append(a)
flat = lambda v: json.dumps(v, sort_keys=True)  # noqa
W = {(p['outer'][0][0], p['outer'][0][1], len(p['outer'])) for w in had['water'] for p in w['polys']}
for w in vec['water']:
    q = [p for p in w['polys'] if (p['outer'][0][0], p['outer'][0][1], len(p['outer'])) not in W]
    if q:
        add['water'].append(dict(w, polys=q))
for k in ('walls', 'decks'):
    S = {flat(v) for v in had[k]}
    pts = {end((v['pts'] if isinstance(v, dict) else v)[0]) for v in had[k]}
    add[k] = [v for v in vec[k] if flat(v) not in S and end((v['pts'] if isinstance(v, dict) else v)[0]) not in pts]
# (what lies inside the city's own outline the city has: the same pond came again 2.5 m higher, a path got a bridge, 23 Dec 2026)
EDGE = read(CITY, 'meta.json')['boundary']
def inside(x, z):  # noqa
    r, j = False, len(EDGE) - 1
    for i, a in enumerate(EDGE):
        b = EDGE[j]
        if (a[1] > z) != (b[1] > z) and x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]:
            r = not r
        j = i
    return r
corners = lambda v: v if isinstance(v, list) else v['pts'] if 'pts' in v else v['outer'] if 'outer' in v else [q for p in v['polys'] for q in p['outer']]  # noqa
for k in add:
    had_at = {(round(q[0]), round(q[1])) for v in had.get(k) or [] for q in corners(v)}      # (a wide area cut at another window: most of its corners are the city's)
    add[k] = [v for v in add[k] if sum(inside(q[0], q[1]) for q in corners(v)) < 0.9 * len(corners(v)) and sum((round(q[0]), round(q[1])) in had_at for q in corners(v)) < 0.7 * len(corners(v))]
print({k: len(v) for k, v in add.items()}, 'for the whole map', write(OWN, 'vectors.json', add) // 1024, 'KB')

# ---------------------------------------------------------------- props, signs, wall colours into the squares' files
props, signs, walls = read(WORK, 'props.json'), read(WORK, 'signs.json'), read(WORK, 'walls.json')
here = read(CITY, 'props.json')['sectors']
for s in MADE:
    k = name(s)
    if props and k in props['sectors']:
        a, n = props['sectors'][k], props['stride']
        q = here.get(k, [])                                   # (a touched square's own stay; what is new comes where none of its kind stands)
        P = [(q[i], q[i + 1], q[i + 2]) for i in range(0, len(q), n)]
        per[s]['props'] = [v for i in range(0, len(a), n) if not any(p[0] == a[i] and math.hypot(p[1] - a[i + 1], p[2] - a[i + 2]) < 12 for p in P) for v in a[i:i + n]]
    if signs and k in signs['sectors']:
        a, st, texts, idx = list(signs['sectors'][k]), signs['stride'], [], {}
        for i in range(0, len(a), st):
            if a[i + 7] not in idx:
                idx[a[i + 7]] = len(texts)
                texts.append(signs['texts'][a[i + 7]])
            a[i + 7] = idx[a[i + 7]]
        per[s]['signs'] = {'list': a, 'texts': texts}
    if walls and k in walls['sectors']:
        per[s]['colours'] = walls['sectors'][k]
sv = sorted(name(s) for s, v in per.items() if any(v.values()))
both = [name(s) for s in sorted(TOUCHED) if s in city_sv]     # (these stand in the town's folder with the city's own in them; the city's file stays as it is)
for s in TOUCHED & set(city_sv):
    for k, v in city_sv[s].items():
        q = per[s].get(k)
        if k == 'signs' and q:
            n = len(v['texts'])
            q = {'list': v['list'] + [t + n if i % signs['stride'] == 7 else t for i, t in enumerate(q['list'])], 'texts': v['texts'] + q['texts']}
        elif isinstance(v, list):
            q = v + (q or [])
        per[s][k] = q or v
size = sum(write(OWN if name(s) in both else CITY, f'sv/{name(s)}.json', v) for s, v in per.items() if any(v.values()))
print(len(sv), 'squares with roads of their own', round(size / 1024), 'KB; the big map', write(OWN, 'svmap.json', {'roads': far_roads + ((read(CITY, was['sector']['svmap']) or {}).get('roads', []) if was['sector'].get('svmap') else [])}) // 1024, 'KB')

# ---------------------------------------------------------------- the lists
stops = read(WORK, 'busstops.json')
if stops:                                                     # (none where the city has one already)
    q = read(os.path.join(HERE, '..', '..', 'src', 'world'), 'busstops.json') if T['city'] == 'tartu' else read(CITY, 'busstops.json')
    stops['stops'] = [s for s in stops['stops'] if not any(math.hypot(s[0] - o[0], s[1] - o[1]) < 40 for o in q['stops'])]
    stops['stops'] = [s for s in stops['stops'] if not any(math.hypot(s[0] - x, s[1] - z) < 3 for x, z in T.get('nostops', []))]              # (one the register has in a park where no bus goes)
    write(OWN, 'busstops.json', stops)
for f in ('fuel.json', 'stores.json'):
    if read(WORK, f):
        write(OWN, f, read(WORK, f))
m = json.loads(json.dumps(was))
m['sector']['list'] = was['sector']['list'] + [s for s in meta['sector']['list'] if tuple(s[:2]) in NEW]
m['sector']['sv'] = sorted(set(was['sector'].get('sv', [])) | set(sv))
m['sector']['svmap'] = 'svmap.json'
m['sector']['own'] = sorted(name(s) for s in TOUCHED)         # the squares whose ground is in the town's folder
if both:
    m['sector']['ownsv'] = both                               # (and those whose roads are)
m['coarse'], m['boundary'] = meta['coarse'], meta['boundary']
print('meta.json', write(OWN, 'meta.json', m) // 1024, 'KB')
