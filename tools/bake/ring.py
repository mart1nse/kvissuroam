#!/usr/bin/env python3
"""Bake a big extension of Tallinn's map in pieces (the suburbs ring, Martin 28 Nov 2026: Keila, Saue, Laagri,
Kiili, Jüri, Maardu, Viimsi; ten times the land Tallinn had).

One bake over the whole ring would hold its 1 m grids over 60 x 40 km (tens of GB). This bakes squares of
CHUNK x CHUNK map squares at a time (bake.py with BAKE_ONLY and DTM_DETAIL), each in its own folder, and puts each
into public/data/tln as it is done: the squares' files and air photos, the map's list of squares, and the roads,
areas and walls into a staging file. `finish` then adds the staged vectors to vectors.json, cuts the ring's squares'
own things into sv files (split_sv.py) and makes the far grid and picture for the whole rectangle (coarse.py).

  CITY=tallinn python3 tools/bake/ring.py SRCROOT WORK squares.json [chunk numbers...]   bake the pieces
  CITY=tallinn python3 tools/bake/ring.py SRCROOT WORK squares.json finish                after the last piece

SRCROOT holds the national ETAK themes (etak/, etak_e/), the terrain model sheets (dtm_*.tif), the 3D houses and
roofed areas (hooned_lod2-*, katusealused_lod1-*) and the single trees (vegetatsioon-*.gpkg) of every municipality
the ring touches, unzipped. squares.json is a list of [sx, sz] of the new squares (the outline is already in
boundary_tallinn.json). A square with fewer than 40 houses counts as open country: one air photo tile (rural.py;
Tallinn's own squares 12), so the ring's fields, woods and scattered houses weigh about a third.
"""
import gzip
import json
import os
import shutil
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
PUB = os.path.join(REPO, 'public', 'data', 'tln')
CHUNK = 10
MIN_BUILDINGS = int(os.environ.get('RING_RURAL_MIN', 40))   # fewer houses than this: open country, one air photo tile
# (Tallinn's own map: 12; the low-detail fill between the detailed areas, 29 Nov 2026: RING_RURAL_MIN=1000000, every
# square one tile)

SRCROOT, WORK, SQUARES = sys.argv[1], sys.argv[2], sys.argv[3]
what = sys.argv[4:]
os.makedirs(WORK, exist_ok=True)
squares = [tuple(s) for s in json.load(open(SQUARES))]
# (the roads etc. of all pieces, so a road crossing two batches is kept once; RING_STAGE: one file for several
# batches baked in their own folders)
STAGE = os.environ.get('RING_STAGE') or os.path.join(WORK, 'stage.json')
mine = set(squares)


def chunks():
    by = {}
    for sx, sz in squares:
        by.setdefault((sx // CHUNK, sz // CHUNK), []).append((sx, sz))
    return [by[k] for k in sorted(by)]


def run(cmd, cwd=None, env=None, log=None):
    e = dict(os.environ, CITY='tallinn', **(env or {}))
    with open(log, 'a') if log else open(os.devnull, 'w') as fh:
        r = subprocess.run(cmd, cwd=cwd, env=e, stdout=fh, stderr=subprocess.STDOUT)
    if r.returncode:
        raise SystemExit(f'failed: {" ".join(cmd)} (see {log})')


def parts(blob):
    raw = gzip.decompress(blob)
    magic, hn, sn, nd, nv, nt, nb, nf = struct.unpack('<4s7I', raw[:32])
    a = 32 + hn * hn * 2
    b = a + sn * sn
    c = b + nd * nd
    return raw, b, c, nd


def bake_chunk(k, secs):
    d = os.path.join(WORK, f'c{k:03d}')
    if os.path.exists(os.path.join(d, 'done')):
        print('chunk', k, 'done already')
        return
    src, out = os.path.join(d, 'src'), os.path.join(d, 'out')
    os.makedirs(src, exist_ok=True)
    os.makedirs(os.path.join(out, 'ortho'), exist_ok=True)
    log = os.path.join(d, 'log.txt')
    for f in os.listdir(SRCROOT):
        if f in ('etak', 'etak_e') or f.startswith(('dtm_', 'hooned_lod2-', 'katusealused_lod1-', 'vegetatsioon-')):
            p = os.path.join(src, f)
            if not os.path.lexists(p):
                os.symlink(os.path.join(SRCROOT, f), p)
    meta = json.load(open(os.path.join(PUB, 'meta.json')))
    have = {(s[0], s[1]) for s in meta['sector']['list']}
    # existing squares next to this piece: their obstacle field had the old map edge as a wall
    touched = sorted({(sx + i, sz + j) for sx, sz in secs for i in (-1, 0, 1) for j in (-1, 0, 1)} & (have - mine))
    only = sorted(set(secs) | set(touched))
    json.dump(only, open(os.path.join(d, 'only.json'), 'w'))
    env = {'BAKE_ONLY': os.path.join(d, 'only.json'), 'DTM_DETAIL': '1'}
    if not os.path.exists(os.path.join(src, 'etak_bbox.json')):
        run([sys.executable, os.path.join(HERE, 'extract_etak.py')], cwd=src, env=env, log=log)
    # open country: one air photo tile (rural_sectors_tallinn.json is read by config.py)
    from shapely.geometry import shape
    sys.path.insert(0, HERE)
    import config
    n = {}
    for f in json.load(open(os.path.join(src, 'etak_bbox.json')))['E_401_hoone_ka']:
        c = shape(f['g']).representative_point()
        s = (int((c.x - config.E0 - config.GRID0) // config.SECTOR), int((config.N0 - c.y - config.GRID0) // config.SECTOR))
        n[s] = n.get(s, 0) + 1
    rf = os.path.join(HERE, 'rural_sectors_tallinn.json')
    rural = ({tuple(s) for s in json.load(open(rf))} - set(secs)) | {s for s in secs if n.get(s, 0) < MIN_BUILDINGS}
    json.dump(sorted(rural), open(rf, 'w'))
    # air photos: the touched squares' own tiles are reused
    pre = os.path.join(PUB, 'ortho')
    for sx, sz in touched:
        for i in range(4):
            for j in range(4):
                f = f'{sx}_{sz}_{i}_{j}.jpg'
                if os.path.exists(os.path.join(pre, f)) and not os.path.lexists(os.path.join(out, 'ortho', f)):
                    os.symlink(os.path.join(pre, f), os.path.join(out, 'ortho', f))
    open(os.path.join(out, 'ortho', 'overview.jpg'), 'a').close()        # (the far picture: coarse.py)
    run([sys.executable, os.path.join(HERE, 'fetch_ortho.py'), os.path.join(out, 'ortho'), src], env=env, log=log)
    run([sys.executable, os.path.join(HERE, 'bake.py'), src, out], env=env, log=log)
    put_chunk(out, secs, touched)
    open(os.path.join(d, 'done'), 'w').close()
    shutil.rmtree(os.path.join(out, 'ortho'))                    # (copied; the squares' files stay for a look)
    for f in ('ortho_mosaic.npy', 'etak_bbox.json'):              # (big, and made again if needed)
        p = os.path.join(src, f)
        if os.path.exists(p):
            os.remove(p)
    print('chunk', k, len(secs), 'squares,', len(touched), 'touched', flush=True)


def put_chunk(out, secs, touched):
    """The piece into public/data/tln: squares, air photos, the list; vectors into the staging file."""
    pre = os.path.join(PUB, 'ortho')
    for sx, sz in secs:
        shutil.copy(os.path.join(out, 'sec', f'{sx}_{sz}.kvs'), os.path.join(PUB, 'sec', f'{sx}_{sz}.kvs'))
        for i in range(4):                       # (a piece baked again: its old tiles go)
            for j in range(4):
                p = os.path.join(pre, f'{sx}_{sz}_{i}_{j}.jpg')
                if os.path.exists(p):
                    os.remove(p)
    for f in os.listdir(os.path.join(out, 'ortho')):
        p = os.path.join(out, 'ortho', f)
        if f.endswith('.jpg') and not os.path.islink(p) and f != 'overview.jpg':
            shutil.copy(p, os.path.join(PUB, 'ortho', f))
    for sx, sz in touched:
        ro, bo, co, ndo = parts(open(os.path.join(PUB, 'sec', f'{sx}_{sz}.kvs'), 'rb').read())
        rn, bn, cn, ndn = parts(open(os.path.join(out, 'sec', f'{sx}_{sz}.kvs'), 'rb').read())
        assert ndo == ndn and co - bo == cn - bn
        open(os.path.join(PUB, 'sec', f'{sx}_{sz}.kvs'), 'wb').write(gzip.compress(ro[:bo] + rn[bn:cn] + ro[co:], 6))
    mn = json.load(open(os.path.join(out, 'meta.json')))
    mo = json.load(open(os.path.join(PUB, 'meta.json')))
    have = {(s[0], s[1]) for s in mo['sector']['list']}
    mo['sector']['list'] += [s for s in mn['sector']['list'] if (s[0], s[1]) not in have and (s[0], s[1]) in mine]
    json.dump(mo, open(os.path.join(PUB, 'meta.json'), 'w'), ensure_ascii=False)
    stage = STAGE
    st = json.load(open(stage)) if os.path.exists(stage) else {'roads': [], 'areas': [], 'walls': [], 'decks': [], 'water': []}
    vn = json.load(open(os.path.join(out, 'vectors.json')))
    key = lambda r: json.dumps(r.get('pts', r.get('outer', r.get('polys'))) if isinstance(r, dict) else r, sort_keys=True)
    for k in st:
        seen = {key(r) for r in st[k]}
        st[k] += [r for r in vn[k] if key(r) not in seen and not (k == 'water' and r.get('river'))]
    json.dump(st, open(stage, 'w'), ensure_ascii=False, separators=(',', ':'))


def finish():
    """Staged vectors into vectors.json (those Tallinn has already left out), the ring's squares into sv files,
    the new outline into meta.json."""
    vo = json.load(open(os.path.join(PUB, 'vectors.json')))
    st = json.load(open(STAGE))
    key = lambda r: json.dumps(r.get('pts', r.get('outer', r.get('polys'))) if isinstance(r, dict) else r, sort_keys=True)
    # (and the roads and areas the map's squares already carry in their own files: a piece next to squares split
    # off earlier bakes the same ETAK lines again, 29 Nov 2026)
    own = {'roads': set(), 'areas': set()}
    svd = os.path.join(PUB, 'sv')
    for f in (os.listdir(svd) if os.path.isdir(svd) else []):
        d = json.load(open(os.path.join(svd, f)))
        for k in own:
            own[k] |= {key(r) for r in d.get(k, [])}
    for k in st:
        seen = {key(r) for r in vo[k]} | own.get(k, set())
        add = [r for r in st[k] if key(r) not in seen]
        vo[k] += add
        print(k, 'added', len(add))
    json.dump(vo, open(os.path.join(PUB, 'vectors.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    sys.path.insert(0, HERE)
    import config
    mo = json.load(open(os.path.join(PUB, 'meta.json')))
    mo['boundary'] = [[round(x - config.E0, 1), round(-(y - config.N0), 1)] for x, y in config.BOUNDARY]
    json.dump(mo, open(os.path.join(PUB, 'meta.json'), 'w'), ensure_ascii=False)
    have = {(s[0], s[1]) for s in mo['sector']['list']}
    lst = os.path.join(WORK, 'sv_squares.txt')
    open(lst, 'w').write('\n'.join(f'{a}_{b}' for a, b in sorted(mine & have)) + '\n')
    run([sys.executable, os.path.join(HERE, 'split_sv.py'), PUB, PUB, lst], log=os.path.join(WORK, 'finish.txt'))
    print(open(os.path.join(WORK, 'finish.txt')).read())


if what == ['finish']:
    finish()
else:
    cs = chunks()
    print(len(cs), 'pieces of up to', CHUNK * CHUNK, 'squares')
    for k in (map(int, what) if what else range(len(cs))):
        bake_chunk(k, cs[k])
