"""The ground round the pack: a wider copy of the pack for tools/fin/bake.py (Martin, 21 Dec 2026, of the list "the ground
past the 900 x 700 m patch": "Do them all as much as possible").

    python3 tools/fin/wide.py <scratch with the sheets> <out folder>
    FIN_SRC=<out folder> python3 tools/fin/bake.py <track.json> public/data/hml

The pack covers 900 x 700 m; the game's squares round the circuit are 1.92 km a side. National Land Survey of Finland
open data (CC BY 4.0) from https://mirrors.nic.funet.fi/index/geodata/mml/, fetched by hand into <scratch>:
  rgb26.jp2  orto/normal_color_3067/smk_v_15000_50/2026/M41/02m/1/M4131A.jp2   (the pack's own 2026 flight)
  cir26.jp2  orto/infrared_3067/smk_vv_15000_50/2026/M41/02m/1/M4131A.jp2
  lid08_A3.laz, lid08_A4.laz  laserkeilaus/2008_latest/2008/M413/{1,2}/M4131A{3,4}.laz  (0.5 p, the only open scan there)
  mtk/       maastotietokanta/2025/shp/M4/M41/M4131L.shp.zip unzipped (the Topographic Database 2025, the pack's own sheet)
The out folder is the pack's layout (Ahvenisto/geo/...): the 2020 and 2026 scans and the terrain linked from the pack,
the photos cut to the squares' box, the 2008 scan cut to it as lidar08.npz (bake.py takes it only outside the pack's
scans), and circuit.gpkg the pack's with the database's features that do not touch the pack's box added (FIDs from 90 000 000, so the
pack's FIDs, which bake.py's HAND names, stay as they are). Scratch only: nothing of it ships.
"""
import os
import shutil
import sqlite3
import struct
import sys

import numpy as np
import rasterio
from rasterio.windows import from_bounds

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import E0, N0, src_dir

SRC, OUT = sys.argv[1], sys.argv[2]
# the bake's squares: x, z from -800 to 1120 (tools/fin/bake.py SECS)
BE0, BE1, BN0, BN1 = E0 - 800, E0 + 1120, N0 - 1120, N0 + 800
PE0, PN1 = 359780.0, 6766180.0                      # the pack's box, 900 x 700 m
PACK = (PE0, PN1 - 700, PE0 + 900, PN1)
geo = f'{OUT}/Ahvenisto/geo'
os.makedirs(geo, exist_ok=True)
for f in ('lidar20.laz', 'lidar26.laz', 'terrain.tif'):
    t = f'{geo}/{f}'
    if not os.path.exists(t):
        os.symlink(f'{src_dir()}/Ahvenisto/geo/{f}', t)

# ---- the photos, cut to the box (north up, 0.5 m)
for name in ('rgb26', 'cir26'):
    with rasterio.open(f'{SRC}/{name}.jp2') as d:
        w = from_bounds(BE0, BN0, BE1, BN1, d.transform)
        a = d.read(window=w, boundless=False)
        prof = {'driver': 'GTiff', 'height': a.shape[1], 'width': a.shape[2], 'count': a.shape[0], 'dtype': a.dtype,
                'crs': d.crs, 'transform': d.window_transform(w), 'compress': 'deflate'}
    with rasterio.open(f'{geo}/{name}.tif', 'w', **prof) as o:
        o.write(a)
    print(name, a.shape)

# ---- the 2008 scan, cut to the box (LAS 1.0, which laspy reads and will not write: kept as numbers)
import laspy
xyz, cls = [], []
for f in ('lid08_A3.laz', 'lid08_A4.laz'):
    l = laspy.read(f'{SRC}/{f}')
    m = (l.x >= BE0) & (l.x <= BE1) & (l.y >= BN0) & (l.y <= BN1) & np.isin(l.classification, (1, 2, 3, 4, 5))
    xyz.append(np.c_[l.x[m], l.y[m], l.z[m]]); cls.append(np.asarray(l.classification[m]))
np.savez_compressed(f'{geo}/lidar08.npz', xyz=np.concatenate(xyz), cls=np.concatenate(cls).astype('uint8'))
print('lidar08', sum(len(c_) for c_ in cls))

# ---- the Topographic Database: the pack's own, and the sheet's features outside the pack's box
import shapefile
from shapely.geometry import shape, box
gp = f'{geo}/circuit.gpkg'
shutil.copy(f'{src_dir()}/Ahvenisto/geo/circuit.gpkg', gp)
c = sqlite3.connect(gp)
for (t,) in c.execute("select name from sqlite_master where type = 'trigger'").fetchall():
    c.execute(f'drop trigger "{t}"')          # (the spatial index's triggers want SpatiaLite; bake.py reads the rows alone)
pack, bb = box(*PACK), box(BE0, BN0, BE1, BN1)
fid = 90_000_000
for table in [r[0] for r in c.execute('select table_name from gpkg_contents')]:
    r = shapefile.Reader(f'{SRC}/mtk/{table}')
    names = [f[0] for f in r.fields[1:]]
    li, ti = names.index('LUOKKA'), names.index('TASTAR')
    n = 0
    for sr in r.iterShapeRecords():
        if not sr.shape.points:
            continue
        g = shape(sr.shape.__geo_interface__)
        if not g.intersects(bb) or g.intersects(pack):           # (the pack holds every feature that touches its box, whole)
            continue
        blob = b'GP' + bytes([0, 1]) + struct.pack('<i', 3067) + g.wkb
        c.execute(f'insert into "{table}" (fid, geom, LUOKKA, TASTAR) values (?, ?, ?, ?)', (fid, blob, sr.record[li], sr.record[ti]))
        fid += 1; n += 1
    print(table, '+', n)
c.commit()
