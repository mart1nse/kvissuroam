#!/usr/bin/env python3
"""Move map squares' own vectors out of a city's whole-map files into one file per square (sv/{sx}_{sz}.json).

The page then reads a square's roads, paved areas, props, signs and wall colours only while that square is loaded
(src/world/data.js), so what it holds at start grows with the squares round the car and not with the map (the
Tallinn suburbs ring, 28 Nov 2026: ten times Tallinn's land).

  python3 tools/bake/split_sv.py DATA_DIR OUT_DIR SQUARES

DATA_DIR  a baked data folder (public/data/tln)
OUT_DIR   where the split copy goes (may be DATA_DIR itself); sec/ and ortho/ are linked, not copied, when they differ
SQUARES   "all" (every square), or a box "sx0:sx1,sz0:sz1" (inclusive), or a file with one "sx_sz" per line

What moves: a road whose whole line lies in the chosen squares or off the map (it is put, whole, in every square it crosses, with
an id; roads that also reach other squares stay where they are), an area wholly inside them, and the squares'
props, signs, wall colours, lids and grates, measured lines and arrows (as the square's own markings) and what
its houses are built of. (Hedges and shrubs belong in the squares' baked bushes.) Water stays. Tallinn's centre rules for its streets' lines (src/world/tln/centre.js
centreVectors: setts and cobbles carry no lines, streets whose lines were measured) are applied here to the roads
that move, since the page applies them only to vectors.json. Also writes svmap.json, a lighter copy of the moved
roads for the big map, and lists the squares in meta.json (sector.sv, sector.svmap).
"""
import json
import math
import os
import sys

PAD = 6.0          # metres past a road's or an area's edge that its paint may reach (kerbs, verges)
CLEAR = 0.45       # as in centre.js
AREA_MAX = 6       # an area over more squares than this stays in the whole-map file (a big wood or field: one copy
                   # there weighs less than one in each square round the car; 29 Nov, 32 MB of copies of 1.5 MB)


def load(d, f):
    p = os.path.join(d, f)
    return json.load(open(p)) if os.path.exists(p) else None


def dump(d, f, v):
    with open(os.path.join(d, f), 'w') as fh:
        json.dump(v, fh, separators=(',', ':'))


def simplify(pts, tol):
    """Douglas-Peucker."""
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop()
        ax, az = pts[i]
        bx, bz = pts[j]
        dx, dz = bx - ax, bz - az
        l2 = dx * dx + dz * dz or 1e-9
        best, bk = -1, -1
        for k in range(i + 1, j):
            px, pz = pts[k]
            t = max(0, min(1, ((px - ax) * dx + (pz - az) * dz) / l2))
            d = math.hypot(ax + dx * t - px, az + dz * t - pz)
            if d > best:
                best, bk = d, k
        if best > tol:
            keep[bk] = True
            stack += [(i, bk), (bk, j)]
    return [p for p, k in zip(pts, keep) if k]


def main():
    src, out, which = sys.argv[1], sys.argv[2], sys.argv[3]
    meta = load(src, 'meta.json')
    S, G0 = meta['sector']['size'], meta['sector']['grid0']
    have = {f'{a[0]}_{a[1]}' for a in meta['sector']['list']}
    if which == 'all':
        chosen = set(have)
    elif os.path.exists(which):
        chosen = {l.strip() for l in open(which) if l.strip()} & have
    else:
        bx, bz = which.split(',')
        sx0, sx1 = map(int, bx.split(':'))
        sz0, sz1 = map(int, bz.split(':'))
        chosen = {f'{x}_{z}' for x in range(sx0, sx1 + 1) for z in range(sz0, sz1 + 1)} & have
    sq = lambda x, z: f'{math.floor((x - G0) / S)}_{math.floor((z - G0) / S)}'

    def squares_of(pts, pad):
        """the squares a line or ring (with pad metres round it) touches"""
        ks = set()
        for i in range(max(1, len(pts) - 1)):
            a = pts[i]
            b = pts[min(i + 1, len(pts) - 1)]
            l = math.hypot(b[0] - a[0], b[1] - a[1])
            n = max(1, int(l / 10) + 1)
            for k in range(n + 1):
                x = a[0] + (b[0] - a[0]) * k / n
                z = a[1] + (b[1] - a[1]) * k / n
                for ox in (-pad, 0, pad):
                    for oz in (-pad, 0, pad):
                        ks.add(sq(x + ox, z + oz))
        return ks

    def off_map(ks):
        """a line or area that lies in the chosen squares and past the map's edge (squares that are not on the map
        are never loaded, so the edge of the map does not keep a road in the whole-map file)"""
        return bool(ks & chosen) and not (ks & (have - chosen))

    vec = load(src, 'vectors.json')
    props = load(src, 'props.json')
    signs = load(src, 'signs.json')
    walls = load(src, 'walls.json')
    lines = load(src, 'lines.json') or {}
    marks = load(src, 'marks.json') or {}
    facades = load(src, 'facades.json')
    seen = lines.get('seen', {})
    stone = set(marks.get('stone', []))

    per = {k: {'roads': [], 'areas': []} for k in chosen}
    keep_roads, far = [], []
    for i, r in enumerate(vec['roads']):
        pts = r.get('pts') or []
        ks = squares_of(pts, r.get('w', 6) / 2 + PAD) & have if pts else set()
        if not pts or not off_map(ks):
            keep_roads.append(r)
            continue
        r = dict(r, id=i)
        # centre.js centreVectors, for the roads that leave vectors.json
        key = '%.1f,%.1f,%.1f,%.1f' % (pts[0][0], pts[0][1], pts[-1][0], pts[-1][1])
        if stone and not r.get('s') and key in stone:
            r['s'] = 1
        x0, z0 = pts[0]
        if r.get('s') == 1 and (x0 < -2600 or z0 > 1200):
            r['nomark'] = True
        else:
            k = seen.get(key)
            if k and k['clear'] >= CLEAR and (k['lines'] > 0 or (k['lines'] == 0 and k['clear'] >= 0.7 and r['w'] < 9)):
                r['nomark'] = True
        for k in ks:
            per[k]['roads'].append(r)
        far.append({kk: r[kk] for kk in ('name', 'label', 'type', 'w') if kk in r} | {'pts': [[round(x), round(z)] for x, z in simplify(pts, 3.0)]})
    keep_areas = []
    for a in vec['areas']:
        ks = squares_of(a['outer'], PAD) & have
        if not off_map(ks) or len(ks) > AREA_MAX:
            keep_areas.append(a)
            continue
        for k in ks:
            per[k]['areas'].append(a)
    moved_r = len(vec['roads']) - len(keep_roads)
    moved_a = len(vec['areas']) - len(keep_areas)
    vec['roads'], vec['areas'] = keep_roads, keep_areas

    for k in chosen:
        if props and k in props['sectors']:
            per[k]['props'] = props['sectors'].pop(k)
        if signs and k in signs['sectors']:
            # a square's own texts, re-numbered
            a, st, texts, idx = signs['sectors'].pop(k), signs['stride'], [], {}
            a = list(a)
            for i in range(0, len(a), st):
                t = a[i + 7]
                if t not in idx:
                    idx[t] = len(texts)
                    texts.append(signs['texts'][t])
                a[i + 7] = idx[t]
            per[k]['signs'] = {'list': a, 'texts': texts}
        if walls and k in walls['sectors']:
            per[k]['colours'] = walls['sectors'].pop(k)
        if marks.get('holes', {}).get(k):
            per[k]['holes'] = marks['holes'].pop(k)
        if facades and k in facades:
            per[k]['facades'] = facades.pop(k)
        # measured lines and arrows [x1, z1, x2, z2, width, ...] as the square's own road markings (level 0)
        bars = []
        for src_ in (lines.get('sectors', {}), marks.get('bars', {})):
            a = src_.pop(k, None) or []
            for i in range(0, len(a) - 4, 5):
                bars += [a[i], a[i + 1], a[i + 2], a[i + 3], 0, a[i + 4]]
        if bars:
            per[k]['marks'] = bars

    os.makedirs(os.path.join(out, 'sv'), exist_ok=True)
    sv = sorted(k for k, v in per.items() if any(v.values()))
    total = 0
    for k in sv:
        dump(os.path.join(out, 'sv'), f'{k}.json', per[k])
        total += os.path.getsize(os.path.join(out, 'sv', f'{k}.json'))
    meta['sector']['sv'] = sorted(set(meta['sector'].get('sv', [])) | set(sv))
    if far:
        old = load(out, 'svmap.json') or {'roads': []}
        dump(out, 'svmap.json', {'roads': old['roads'] + far})
        meta['sector']['svmap'] = 'svmap.json'
    if os.path.abspath(out) != os.path.abspath(src):
        for f in os.listdir(src):
            p, q = os.path.join(src, f), os.path.join(out, f)
            if not os.path.exists(q) and (os.path.isdir(p) or not f.endswith('.json')):
                os.symlink(os.path.abspath(p), q)
        for f in os.listdir(src):
            if f.endswith('.json') and not os.path.exists(os.path.join(out, f)):
                dump(out, f, load(src, f))
    dump(out, 'meta.json', meta)
    dump(out, 'vectors.json', vec)
    if props:
        dump(out, 'props.json', props)
    if signs:
        dump(out, 'signs.json', signs)
    if walls:
        dump(out, 'walls.json', walls)
    if lines:
        dump(out, 'lines.json', lines)
    if marks:
        dump(out, 'marks.json', marks)
    if facades:
        dump(out, 'facades.json', facades)
    print(f'{len(sv)} squares: {moved_r} roads, {moved_a} areas moved; sv files {total / 1e6:.1f} MB; '
          f'vectors.json now {os.path.getsize(os.path.join(out, "vectors.json")) / 1e6:.1f} MB')


if __name__ == '__main__':
    main()
