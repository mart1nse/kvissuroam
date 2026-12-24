"""Tapa's railway for src/world/tapa/rails.js: public/data/tapa/rails.json.

    python3 tools/tapa/rails.py rail.json          # {'w': [[tags, [[x, z] ...]] ...]}: OpenStreetMap's railway=rail ways in the game's metres

(© OpenStreetMap contributors, ODbL.) What it writes: `t`, a track a line: 1 a main line, 2 a siding, + 4 under the wire; its points in
decimetres, each from the one before. `m`, the wire's supports every 56 m along the electrified lines (the wires went up in 2024, after the
laser flight, so where each mast stands is a rule here; the portals over the station stand where the air photo of 2025 has them):
x, z (dm), its way along the tracks (thousandths of a radian), how far it reaches to the left and to the right (dm), the tracks it carries
(dm from its middle). `c`, the wire from one support to the next: x, z (dm) and how far the next is. `w`, the wagons standing on the
sidings: x, z (dm), the way, which. `x`, where a road (1) or a path (0) goes over a track: x, z (dm), half its width along the track (dm).
`b`, the half barriers at a road's crossing: x, z (dm), the way a driver before it looks.
"""
import json
import math
import os
import sys

import numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point, box
from shapely.ops import linemerge, unary_union

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
T = json.load(open(os.path.join(ROOT, 'tools/attach/tapa.json')))
S, G = 640, -800
land = unary_union([box(G + a * S, G + b * S, G + (a + 1) * S, G + (b + 1) * S) for a, b in T['new']]).buffer(-2)
# (the portals over the station as the air photo has them: one end and the other)
SEEN = [((15438, 2466), (15445, 2482)), ((15483, 2452), (15488, 2472)), ((15521, 2441), (15527, 2466)), ((15731, 2403), (15734, 2420)), ((15782, 2384), (15790, 2413)), ((15850, 2380), (15853, 2403)), ((15901, 2372), (15903, 2388)),
        ((15583.6, 2478), (15586, 2491)), ((15650, 2464), (15652, 2478)), ((15691, 2457), (15694, 2470)), ((15760, 2442), (15762, 2456)), ((15797, 2431), (15801, 2448))]

raw = json.load(open(sys.argv[1]))
kinds = {}
for t, p in raw['w']:
    if t.get('railway') != 'rail' or len(p) < 2: continue
    k = (1 if t.get('usage') == 'main' else 2) + (4 if t.get('electrified') == 'contact_line' else 0)
    q = LineString(p).intersection(land)
    kinds.setdefault(k, []).extend(g for g in getattr(q, 'geoms', [q]) if g.geom_type == 'LineString' and g.length > 6)
tracks = []
for k, l in sorted(kinds.items()):
    m = linemerge(unary_union(l)) if len(l) > 1 else l[0]
    tracks += [(k, g.simplify(0.04)) for g in getattr(m, 'geoms', [m])]
print(len(tracks), 'tracks', round(sum(g.length for _, g in tracks) / 1000, 1), 'km')

# ------------------------------------------------------------------ the wire's supports
wire = [g for k, g in tracks if k & 4]
main = sorted((g for k, g in tracks if k == 5), key=lambda g: -g.length)
every = [(i, g) for i, (_, g) in enumerate(tracks)]
masts, done = [], []


def across(x, z, yaw, reach=34):
    """The tracks a line across the way `yaw` meets: (metres to the right, under the wire)."""
    n = (-math.sin(yaw), math.cos(yaw)); L = LineString([(x - n[0] * reach, z - n[1] * reach), (x + n[0] * reach, z + n[1] * reach)]); out = []
    for k, g in tracks:
        if not g.intersects(L): continue
        p = g.intersection(L)
        for q in getattr(p, 'geoms', [p]):
            if q.geom_type == 'Point': out.append(((q.x - x) * n[0] + (q.y - z) * n[1], bool(k & 4)))
    return sorted(out)


def support(x, z, yaw):
    A = across(x, z, yaw); at = min((abs(o) for o, e in A if e), default=9e9)
    if at > 3: return
    own = [o for o, e in A if e]
    # (the wired tracks that lie together round this one, none more than 9 m from the next)
    i = min(range(len(own)), key=lambda i: abs(own[i])); a = b = i
    while a > 0 and own[a] - own[a - 1] < 9: a -= 1
    while b + 1 < len(own) and own[b + 1] - own[b] < 9: b += 1
    grp = own[a:b + 1]; n = (-math.sin(yaw), math.cos(yaw)); all_ = [o for o, _ in A]
    def leg(o, way):                                                  # (a mast's place outside the track at o: 2.9 m off it, clear of the others)
        s = o + way * 2.9
        for _ in range(8):
            if all(abs(s - q) > 2.2 for q in all_): return s
            s += way * 0.6
        return None
    if len(grp) == 1:
        s = leg(grp[0], 1); s2 = leg(grp[0], -1); s = s if s is not None and (s2 is None or abs(s - grp[0]) <= abs(s2 - grp[0])) else s2
        if s is None: return
        lo, hi = (s, None)
    else: lo, hi = leg(grp[0], -1), leg(grp[-1], 1)
    if lo is None or (len(grp) > 1 and hi is None): return
    P = lambda o: (x + n[0] * o, z + n[1] * o)
    if any(math.dist(P(q), d) < 42 for q in grp for d in done): return
    done.extend(P(q) for q in grp)
    masts.append([round(x * 10), round(z * 10), round(yaw * 1000), round(lo * 10), None if hi is None else round(hi * 10), [round(q * 10) for q in grp]])


yaw_at = lambda g, s: (lambda a, b: math.atan2(b.y - a.y, b.x - a.x))(g.interpolate(max(0, s - 2)), g.interpolate(min(g.length, s + 2)))
for a, b in SEEN:
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); g = min(wire, key=lambda g: g.distance(Point(m))); s = g.project(Point(m)); p = g.interpolate(s); support(p.x, p.y, yaw_at(g, s))
for g in main + [g for k, g in tracks if k & 4 and k != 5 and g.length > 80]:
    n = max(1, round(g.length / 56))
    for i in range(n + 1): s = min(g.length - 1, max(1, g.length * i / n)); p = g.interpolate(s); support(p.x, p.y, yaw_at(g, s))
print(len(masts), 'supports', sum(m[4] is not None for m in masts), 'of them over two tracks and more')

spans = []
for g in wire:
    at = sorted({round(g.project(Point(*d)), 1) for d in done if g.distance(Point(*d)) < 0.6}); at = [0.0] * (bool(at) and 5 < at[0] < 95) + at + [g.length] * (bool(at) and 5 < g.length - at[-1] < 95)
    for s0, s1 in zip(at, at[1:]):
        n = max(1, math.ceil((s1 - s0) / 95))
        for i in range(n): p, q = (g.interpolate(s0 + (s1 - s0) * j / n) for j in (i, i + 1)); spans.append([round(p.x * 10), round(p.y * 10), round((q.x - p.x) * 10), round((q.y - p.y) * 10)])
print(len(spans), 'lengths of wire', round(sum(math.hypot(*s[2:]) for s in spans) / 1e4, 1), 'km')

# ------------------------------------------------------------------ roads and paths over the tracks, and the half barriers before them
over, bars = [], []
half = [(x, z) for x, z, t in raw['n'] if t.get('crossing:barrier') == 'half' and land.contains(Point(x, z))]
for x, z, t in raw['n']:
    k = t.get('railway')
    if k not in ('level_crossing', 'crossing'): continue
    g = min((g for _, g in tracks), key=lambda g: g.distance(Point(x, z)))
    if g.distance(Point(x, z)) < 1.5: over.append([round(x * 10), round(z * 10), (48 if (x, z) in half else 30) if k == 'level_crossing' else 14, int(k == 'level_crossing')])
while half:                                                            # (a road's crossing of some tracks is one place; the road's way: across its tracks)
    grp = [half.pop()]
    for q in half[:]:
        if math.dist(q, grp[0]) < 45: grp.append(q); half.remove(q)
    g = min((g for _, g in tracks), key=lambda g: g.distance(Point(*grp[0]))); w = yaw_at(g, g.project(Point(*grp[0]))) + math.pi / 2
    if len(grp) > 1: a, b = max(((p, q) for p in grp for q in grp), key=lambda q: math.dist(*q)); w = math.atan2(b[1] - a[1], b[0] - a[0])
    d = (math.cos(w), math.sin(w)); s = [p[0] * d[0] + p[1] * d[1] for p in grp]; m = np.mean(grp, axis=0); c = m[0] * d[0] + m[1] * d[1]
    for o, e in ((1, min(s) - 5.2), (-1, max(s) + 5.2)):                 # (o: the way its driver goes; the post on the driver's right, clear of the pavement's edge)
        bars.append([round((m[0] + d[0] * (e - c) - d[1] * o * 6.6) * 10), round((m[1] + d[1] * (e - c) + d[0] * o * 6.6) * 10), round((w if o > 0 else w + math.pi) * 1000)])
print(len(over), 'crossings', len(bars), 'half barriers')

# ------------------------------------------------------------------ wagons on the sidings, in rows, clear of the switches, the crossings and the wire
rng = np.random.default_rng(5); wagons = []
roads = [Point(x, z) for x, z, t in raw['n'] if t.get('railway') in ('level_crossing', 'crossing')]
side = [g for k, g in tracks if k == 2 and g.length > 170 and 14950 < g.interpolate(0.5, normalized=True).x < 16500]
rest = [(g, unary_union([h for _, h in tracks if h is not g])) for g in side]
for g, others in sorted(rest, key=lambda q: -q[0].length)[:14]:
    if rng.random() < 0.3: continue
    row, kind = int(rng.integers(4, 11)), int(rng.integers(0, 3)); s0 = rng.uniform(0.25, 0.6) * g.length
    for i in range(row):
        s = s0 + 14.6 * i
        if s > g.length - 40: break
        p = g.interpolate(s)
        if p.distance(others) < 3.9 or any(p.distance(r) < 22 for r in roads): continue
        wagons.append([round(p.x * 10), round(p.y * 10), round(yaw_at(g, s) * 1000), kind if rng.random() < 0.85 else int(rng.integers(0, 3))])
# the electric train at the platform, two of four cars one behind the other, as the air photo has them (3 an end car, its nose along its yaw; 4 a middle one)
g = min((g for _, g in tracks), key=lambda g: g.distance(Point(15640, 2437.6))); s = g.project(Point(15709.4, 2424.5)); on = 1 if g.interpolate(s + 5).x < g.interpolate(s - 5).x else -1
for _ in range(2):
    for i, (kind, half) in enumerate(((3, 10.1), (4, 8.6), (4, 8.6), (3, 10.1))):
        s += on * (half + (0.0 if i else 0.4)); p = g.interpolate(s); w = yaw_at(g, s); w = w if math.cos(w) > 0 else w + math.pi
        wagons.append([round(p.x * 10), round(p.y * 10), round((w if i < 2 else w + math.pi) * 1000), kind]); s += on * (half + 0.3)
print(len(wagons), 'wagons')

out = dict(t=[], m=masts, c=spans, w=wagons, x=over, b=bars)
for k, g in tracks:
    p = np.round(np.array(g.coords) * 10).astype(int); d = np.diff(p, axis=0, prepend=np.zeros((1, 2), int)); out['t'].append([k, *map(int, d.ravel())])
f = os.path.join(ROOT, 'public/data/tapa/rails.json'); open(f, 'w').write(json.dumps(out, separators=(',', ':')) + '\n'); print(f, os.path.getsize(f) // 1024, 'KB')
