#!/usr/bin/env python3
"""Put a whole new bake of a map into its folder while the squares named stay as they are (Pärnu, 5 Dec 2026: the town
baked round the Audru circuit, whose 16 squares were dressed by hand and keep their ground, heights, houses and trees).

  python3 tools/bake/merge_town.py NEW_BAKE public/data/prn keep.json      keep.json: [[sx, sz], ...]

A kept square takes only the new bake's obstacle field (the old one had the old map's edge as a wall). The map's list
of squares, its outline, far grid, roads, areas and water are the new bake's. Run sea.py and street_labels.py after.
"""
import gzip, json, shutil, struct, sys

NEW, OUT, KEEP = sys.argv[1], sys.argv[2], {tuple(s) for s in json.load(open(sys.argv[3]))}


def parts(blob):
    raw = gzip.decompress(blob)
    magic, hn, sn, nd, nv, nt, nb, nf = struct.unpack('<4s7I', raw[:32])
    b = 32 + hn * hn * 2 + sn * sn
    return raw, b, b + nd * nd


mn = json.load(open(f'{NEW}/meta.json'))
n = 0
for sx, sz, _ in mn['sector']['list']:
    f = f'sec/{sx}_{sz}.kvs'
    if (sx, sz) in KEEP:
        ro, bo, co = parts(open(f'{OUT}/{f}', 'rb').read())
        rn, bn, cn = parts(open(f'{NEW}/{f}', 'rb').read())
        assert co - bo == cn - bn
        open(f'{OUT}/{f}', 'wb').write(gzip.compress(ro[:bo] + rn[bn:cn] + ro[co:], 6))
        n += 1
    else:
        shutil.copy(f'{NEW}/{f}', f'{OUT}/{f}')
for f in ('meta.json', 'vectors.json', 'coarse.bin'):
    shutil.copy(f'{NEW}/{f}', f'{OUT}/{f}')
print('squares', len(mn['sector']['list']), 'kept', n)
