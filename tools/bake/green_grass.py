#!/usr/bin/env python3
"""Pärnu's air photo was flown in early spring: every lawn and field is straw. Martin, 5 Dec 2026, on the Audru circuit:
"use some proper looking grass", then "no often repeating patterns on the ground ... complex and real looking". So the
grass is the photo itself, only its colour turned: straw to green, its light and dark kept (the mowing lines, the wet
and dry places stay as they are), the brighter dry straw a yellower green and the darker a deeper one. Only what has
straw's own colour is turned: sand (paler, greyer), tarmac and gravel (grey), the pit lane's orange stripe and tiled
roofs (redder) stay.

  python3 tools/bake/green_grass.py        (once, on the pictures as tools/bake/ortho.py and unstamp.py leave them:
                                            a second run over green pictures changes next to nothing)
"""
import glob, os, sys
import numpy as np
from PIL import Image

d = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/data/prn/ortho')
# (names given: only those pictures; OUT=<dir> writes there instead of over them)
names = sys.argv[1:]
OUT = os.environ.get('OUT')
# The town (5 Dec 2026): its beach is sand of straw's own colour, and went green with the fields. MASK=<etak_bbox.json>
# turns only what the topographic database calls green ground (lawns and parks, fields, gardens, grassland, yards,
# woods and scrub, other open land), and nothing on its sandy areas or within 4 m of them.
MASK = os.environ.get('MASK')
if MASK:
    import json
    from PIL import ImageDraw
    from shapely.geometry import shape, box
    from shapely.strtree import STRtree
    E0, N0 = 526300.0, 6473800.0
    et = json.load(open(MASK))
    green = [shape(f['g']).buffer(0) for k in ('E_301_muu_kolvik_a', 'E_302_ou_a', 'E_303_haritav_maa_a', 'E_304_lage_a', 'E_305_puittaimestik_a')
             for f in et[k] if f['p'].get('tyyp_t') not in ('Liivane ala', 'Klibune ala', 'Jäätmaa')]
    sand = [shape(f['g']).buffer(4) for f in et['E_304_lage_a'] if f['p'].get('tyyp_t') in ('Liivane ala', 'Klibune ala')]
    gt, st = STRtree(green), STRtree(sand)
    div = {(a, b): c for a, b, c in json.load(open(os.path.join(d, '..', 'meta.json')))['sector']['list']}

    def mask(name, n):
        if name == 'overview':          # the far picture: the whole far rectangle (config.py), as wide as it is
            x0, z0, t, tz, n, nz = -5920.0, -7200.0, 18560.0, 19840.0, n[1], n[0]
        else:
            sx, sz, i, j = map(int, name.split('_'))
            t = tz = 640 / div[(sx, sz)]
            x0, z0 = -800 + sx * 640 + i * t, -800 + sz * 640 + j * t
            n = nz = n[0]
        bb = box(E0 + x0, N0 - z0 - tz, E0 + x0 + t, N0 - z0)
        im = Image.new('L', (n, nz), 255 if name == 'overview' else 0); dr = ImageDraw.Draw(im)
        if name == 'overview':          # (past the map's own rectangle the database was not read: all straw turns there)
            dr.rectangle([(-2920 - x0) / t * n, (-4200 - z0) / tz * nz, (9640 - x0) / t * n, (9640 - z0) / tz * nz], fill=0)
        for tree, src, v in ((gt, green, 255), (st, sand, 0)):
            for k in tree.query(bb):
                g = src[k].intersection(bb)
                for q in (g.geoms if hasattr(g, 'geoms') else [g]):
                    if q.geom_type != 'Polygon' or q.is_empty: continue
                    dr.polygon([((x - E0 - x0) / t * n, (N0 - y - z0) / tz * nz) for x, y, *_ in q.exterior.coords], fill=v)
                    for h in q.interiors: dr.polygon([((x - E0 - x0) / t * n, (N0 - y - z0) / tz * nz) for x, y, *_ in h.coords], fill=0)
        from PIL import ImageFilter
        return np.asarray(im.filter(ImageFilter.GaussianBlur(2)), np.float32) / 255
n = 0
for f in ([os.path.join(d, n_ + '.jpg') for n_ in names] if names else sorted(glob.glob(os.path.join(d, '*.jpg')))):
    a = np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # straw: red over green over blue, well off grey, not as red as orange paint or a tiled roof
    w = np.clip((r - b - 30) / 18, 0, 1) * np.clip((r - g + 4) / 8, 0, 1) * np.clip((34 - (r - g)) / 10, 0, 1)
    if MASK: w = w * mask(os.path.basename(f)[:-4], a.shape)
    lum = 0.3 * r + 0.55 * g + 0.15 * b
    dry = np.clip((lum - 150) / 50, 0, 1)[..., None]
    # (grass is darker than straw: 0.82 of the photo's light; a soft green, not a lime)
    out = lum[..., None] * 0.82 * (np.array([0.79, 1.0, 0.50], np.float32) + dry * np.array([0.09, 0.0, 0.10], np.float32))
    a = a * (1 - w[..., None]) + out * w[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, os.path.basename(f)) if OUT else f, quality=86)
    n += 1
print(n, 'pictures')
