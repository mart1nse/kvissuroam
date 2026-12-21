"""The ground round the pack: a wider copy of the pack for tools/fin/bake.py (Martin, 21 Dec 2026, of the list "the ground
past the 900 x 700 m patch": "Do them all as much as possible").

    python3 tools/fin/wide.py <scratch with the sheets> <out folder>
    FIN_SRC=<out folder> python3 tools/fin/bake.py <track.json> public/data/hml

The pack covers 900 x 700 m; the game's squares round the circuit are 1.92 km a side. National Land Survey of Finland
open data (CC BY 4.0) from https://mirrors.nic.funet.fi/index/geodata/mml/, fetched by hand into <scratch>:
  rgb26.jp2  orto/normal_color_3067/smk_v_15000_50/2026/M41/02m/1/M4131A.jp2   (the pack's own 2026 flight)
  cir26.jp2  orto/infrared_3067/smk_vv_15000_50/2026/M41/02m/1/M4131A.jp2
  lid08_A3.laz, lid08_A4.laz  laserkeilaus/2008_latest/2008/M413/{1,2}/M4131A{3,4}.laz  (0.5 p, the only open scan there)
  rgbC23.jp2, cirC23.jp2  the same for sheet M4131C (the town, east of x 1635) from 2023 (no 2026 flight there):
             orto/normal_color_3067/smk_v_15000_50/2023/M41/02m/1/M4131C.jp2, orto/infrared_3067/smk_vv_15000_50/2023/...
  lid08_C1.laz, lid08_C2.laz  laserkeilaus/2008_latest/2008/M413/{1,2}/M4131C{1,2}.laz
  dem2m_A.tif, dem2m_C.tif  dem2m/2008_latest/M4/M41/M4131{A,C}.tif (the 2 m elevation model: the ground outside the pack)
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
# the bake's squares: x from -800 to 3680 (the town's centre to past the railway station), z from -800 to 1760
# (tools/fin/bake.py SECS; the town added 21 Dec 2026)
BE0, BE1, BN0, BN1 = E0 - 800, E0 + 3680, N0 - 1760, N0 + 800
PE0, PN1 = 359780.0, 6766180.0                      # the pack's box, 900 x 700 m
PACK = (PE0, PN1 - 700, PE0 + 900, PN1)
geo = f'{OUT}/Ahvenisto/geo'
os.makedirs(geo, exist_ok=True)
for f in ('lidar20.laz', 'lidar26.laz', 'terrain.tif'):
    t = f'{geo}/{f}'
    if not os.path.exists(t):
        os.symlink(f'{src_dir()}/Ahvenisto/geo/{f}', t)

# ---- the photos, cut to the box (north up, 0.5 m): sheet A's 2026 flight and sheet C's 2023 one side by side, C's
# brought to A's tone by each band's mean and spread in 300 m either side of their seam (E 362 000)
from rasterio.transform import from_origin
SEAM = 362000.0
for name, east in (('rgb26', 'rgbC23'), ('cir26', 'cirC23')):
    parts = []
    for f, e0, e1 in ((name, BE0, min(BE1, SEAM)), (east, max(BE0, SEAM), BE1)):
        if e1 <= e0:
            continue
        with rasterio.open(f'{SRC}/{f}.jp2') as d:
            parts.append((d.read(window=from_bounds(e0, BN0, e1, BN1, d.transform)), d.crs))
    if len(parts) == 2:
        a, b = parts[0][0].astype(np.float32), parts[1][0].astype(np.float32)
        k = 600                                      # px: 300 m at 0.5 m
        for i in range(b.shape[0]):
            la, lb = a[i, :, -k:], b[i, :, :k]
            ma, sa, mb, sb = la.mean(), la.std() + 1e-3, lb.mean(), lb.std() + 1e-3
            b[i] = (b[i] - mb) * (sa / sb) + ma
            print(name, 'band', i, 'C', round(float(mb), 1), round(float(sb), 1), '-> A', round(float(ma), 1), round(float(sa), 1))
        a = np.concatenate([parts[0][0], np.clip(b, 0, 255).astype(parts[0][0].dtype)], axis=2)
    else:
        a = parts[0][0]
    prof = {'driver': 'GTiff', 'height': a.shape[1], 'width': a.shape[2], 'count': a.shape[0], 'dtype': a.dtype,
            'crs': parts[0][1], 'transform': from_origin(BE0, BN1, 0.5, 0.5), 'compress': 'deflate'}
    with rasterio.open(f'{geo}/{name}.tif', 'w', **prof) as o:
        o.write(a)
    print(name, a.shape)

# ---- the 2008 scan, cut to the box (LAS 1.0, which laspy reads and will not write: kept as numbers)
import laspy
xyz, cls = [], []
for f in ('lid08_A3.laz', 'lid08_A4.laz', 'lid08_C1.laz', 'lid08_C2.laz'):
    l = laspy.read(f'{SRC}/{f}')
    m = (l.x >= BE0) & (l.x <= BE1) & (l.y >= BN0) & (l.y <= BN1) & np.isin(l.classification, (1, 2, 3, 4, 5))
    xyz.append(np.c_[l.x[m], l.y[m], l.z[m]]); cls.append(np.asarray(l.classification[m]))
# the ground outside the pack's scans is the Land Survey's 2 m elevation model (dem2m/2008_latest/M4/M41/M4131{A,C}.tif,
# as dem2m_A.tif and dem2m_C.tif in <scratch>), given as class 2 points at its cells: made from the scans with houses,
# bridges and noise taken out, where the 2008 scan's own few ground points under a town of houses drew bumps across the
# squares. The scan's other classes stay (the canopy and the houses' heights).
xyz = np.concatenate(xyz); cls = np.concatenate(cls).astype('uint8')
keep = cls != 2
xyz, cls = [xyz[keep]], [cls[keep]]
for f in ('dem2m_A.tif', 'dem2m_C.tif'):
    with rasterio.open(f'{SRC}/{f}') as d:
        w = from_bounds(max(BE0, d.bounds.left), max(BN0, d.bounds.bottom), min(BE1, d.bounds.right), min(BN1, d.bounds.top), d.transform)
        a = d.read(1, window=w); t = d.window_transform(w)
        rr, cc = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        ex, ny = t.c + (cc + 0.5) * t.a, t.f + (rr + 0.5) * t.e
        ok = np.isfinite(a) & (a > -100)
        xyz.append(np.c_[ex[ok], ny[ok], a[ok]]); cls.append(np.full(int(ok.sum()), 2, 'uint8'))
        print(f, a.shape, int(ok.sum()))
np.savez_compressed(f'{geo}/lidar08.npz', xyz=np.concatenate(xyz), cls=np.concatenate(cls))
print('lidar08 + dem', sum(len(c_) for c_ in cls))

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
    # (a road's level: 1 on a bridge, -1 under one, -11 in a tunnel; the pack's own rows keep none, read as 0)
    vi = names.index('VERSUH') if 'VERSUH' in names else None
    if vi is not None and 'VERSUH' not in [x[1] for x in c.execute(f'pragma table_info("{table}")')]:
        c.execute(f'alter table "{table}" add column VERSUH integer')
    n = 0
    for sr in r.iterShapeRecords():
        if not sr.shape.points:
            continue
        g = shape(sr.shape.__geo_interface__)
        if not g.intersects(bb) or g.intersects(pack):           # (the pack holds every feature that touches its box, whole)
            continue
        blob = b'GP' + bytes([0, 1]) + struct.pack('<i', 3067) + g.wkb
        if vi is None:
            c.execute(f'insert into "{table}" (fid, geom, LUOKKA, TASTAR) values (?, ?, ?, ?)', (fid, blob, sr.record[li], sr.record[ti]))
        else:
            c.execute(f'insert into "{table}" (fid, geom, LUOKKA, TASTAR, VERSUH) values (?, ?, ?, ?, ?)', (fid, blob, sr.record[li], sr.record[ti], int(sr.record[vi] or 0)))
        fid += 1; n += 1
    print(table, '+', n)
c.commit()
