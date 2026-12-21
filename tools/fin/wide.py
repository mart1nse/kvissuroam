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
  For Martin's whole outline (tools/fin/outline.json, 21 Dec 2026) also: lid08_A1, A2, C3, C4 (M413/2, C3 in M413/1);
  south of N 6 762 000 sheet L4242: lid08_LB2, LB4, LD2, LD4 (laserkeilaus/2008_latest/2008/L424/1/L4242{B,D}{2,4}.laz),
             dem2m_LB.tif, dem2m_LD.tif (dem2m/2008_latest/L4/L42/L4242{B,D}.tif), rgbLB26 / cirLB26 (2026 flight of
             L4242B), rgbLD23 / cirLD23 (2023 flight of L4242D), and mtk/ the L4242L sheet's shapefiles unzipped beside
             M4131L's (maastotietokanta/2025/shp/L4/L42/L4242L.shp.zip).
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
from rasterio.windows import from_bounds, Window

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import E0, N0, src_dir

SRC, OUT = sys.argv[1], sys.argv[2]
# the box: Martin's outline of the city (tools/fin/outline.json, 21 Dec 2026) in whole squares of 640 m, x from -3360 to
# 7520 and z from -2080 to 4960, its north edge cut at the sheets' (N 6 768 000: the outline stays 150 m inside it).
# (The circuit's 3 x 3 squares to 20 Dec, x and z -800 to 1120; the town to x 3680, z 1760 the morning of 21 Dec.)
BE0, BE1, BN0, BN1 = E0 - 3360, E0 + 7520, N0 - 4960, min(N0 + 2080, 6768000.0)
PE0, PN1 = 359780.0, 6766180.0                      # the pack's box, 900 x 700 m
PACK = (PE0, PN1 - 700, PE0 + 900, PN1)
geo = f'{OUT}/Ahvenisto/geo'
os.makedirs(geo, exist_ok=True)
for f in ('lidar20.laz', 'lidar26.laz', 'terrain.tif'):
    t = f'{geo}/{f}'
    if not os.path.exists(t):
        os.symlink(f'{src_dir()}/Ahvenisto/geo/{f}', t)

# ---- the photos, cut to the box (north up, 0.5 m), from the sheets in SHEETS: each sheet's newest open flight. The 2023
# column east of E 362 000 (sheets M4131C and L4242D) is brought to the 2026 column's tone by each band's mean and spread
# in 300 m either side of that seam on M4131A / M4131C.
from rasterio.transform import from_origin
SEAM = 362000.0
# (name of the 2026 file, name of the 2023 file, sheet box E0, N0): rgb then cir
SHEETS = [((356000.0, 6762000.0), 'rgb26', 'cir26'), ((362000.0, 6762000.0), 'rgbC23', 'cirC23'),
          ((356000.0, 6756000.0), 'rgbLB26', 'cirLB26'), ((362000.0, 6756000.0), 'rgbLD23', 'cirLD23')]
nx, ny = int((BE1 - BE0) * 2), int((BN1 - BN0) * 2)
for band in (0, 1):
    name = ('rgb26', 'cir26')[band]
    canvas, crs, fit = None, None, None
    for (se, sn), *files in SHEETS:
        f = files[band]
        if not os.path.exists(f'{SRC}/{f}.jp2'):
            print('  (no', f, ')'); continue
        e0, e1, n0, n1 = max(BE0, se), min(BE1, se + 6000), max(BN0, sn), min(BN1, sn + 6000)
        if e1 <= e0 or n1 <= n0:
            continue
        with rasterio.open(f'{SRC}/{f}.jp2') as d:
            a = d.read(window=from_bounds(e0, n0, e1, n1, d.transform)); crs = d.crs
        if canvas is None:
            canvas = np.zeros((a.shape[0], ny, nx), a.dtype)
        c0, r0 = int(round((e0 - BE0) * 2)), int(round((BN1 - n1) * 2))
        h, w = min(a.shape[1], ny - r0), min(a.shape[2], nx - c0)
        canvas[:, r0:r0 + h, c0:c0 + w] = a[:, :h, :w]
        print(' ', f, a.shape)
    # the 2023 column to the 2026 one's tone, measured on the seam's 300 m either side within the M4131 row
    k = 600
    cs = int(round((SEAM - BE0) * 2)); rows = slice(0, int(round((BN1 - 6762000.0) * 2)))
    east = canvas[:, :, cs:].astype(np.float32)
    for i in range(canvas.shape[0]):
        la, lb = canvas[i, rows, cs - k:cs].astype(np.float32), canvas[i, rows, cs:cs + k].astype(np.float32)
        ma, sa, mb, sb = la.mean(), la.std() + 1e-3, lb.mean(), lb.std() + 1e-3
        east[i] = (east[i] - mb) * (sa / sb) + ma
        print(name, 'band', i, '2023', round(float(mb), 1), round(float(sb), 1), '-> 2026', round(float(ma), 1), round(float(sa), 1))
    canvas[:, :, cs:] = np.clip(east, 0, 255).astype(canvas.dtype); del east
    prof = {'driver': 'GTiff', 'height': ny, 'width': nx, 'count': canvas.shape[0], 'dtype': canvas.dtype,
            'crs': crs, 'transform': from_origin(BE0, BN1, 0.5, 0.5), 'compress': 'deflate', 'tiled': True, 'BIGTIFF': 'YES'}
    with rasterio.open(f'{geo}/{name}.tif', 'w', **prof) as o:
        o.write(canvas)
    print(name, canvas.shape); del canvas

# ---- the 2008 scan, cut to the box (LAS 1.0, which laspy reads and will not write: kept as numbers)
import laspy
xyz, cls = [], []
for f in [f'lid08_{q}.laz' for q in ('A1', 'A2', 'A3', 'A4', 'C1', 'C2', 'C3', 'C4', 'LB2', 'LB4', 'LD2', 'LD4')]:
    if not os.path.exists(f'{SRC}/{f}'):
        print('  (no', f, ')'); continue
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
for f in ('dem2m_A.tif', 'dem2m_C.tif', 'dem2m_LB.tif', 'dem2m_LD.tif'):
    with rasterio.open(f'{SRC}/{f}') as d:
        # (in whole cells: the box's west edge, E0 - 3360, is an odd metre, and a window cut there began half a cell in,
        # which put sheets A and LB's cells 1 m east of their places and off the lattice of C and LD, whose cells
        # bake.py then lost in its lattice; the east of the town was the nearest kept ground drawn out, 21 Dec 2026)
        c0 = int(np.floor((max(BE0, d.bounds.left) - d.bounds.left) / d.res[0])); c1 = int(np.ceil((min(BE1, d.bounds.right) - d.bounds.left) / d.res[0]))
        r0 = int(np.floor((d.bounds.top - min(BN1, d.bounds.top)) / d.res[1])); r1 = int(np.ceil((d.bounds.top - max(BN0, d.bounds.bottom)) / d.res[1]))
        w = Window(c0, r0, c1 - c0, r1 - r0)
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
    for sheet in ('M4131L', 'L4242L'):            # (the sheet south of it holds the outline's south end)
        if not os.path.exists(f'{SRC}/mtk/{table.replace("M4131L", sheet)}.shp'):
            continue
        r = shapefile.Reader(f'{SRC}/mtk/{table.replace("M4131L", sheet)}')
        names = [f[0] for f in r.fields[1:]]
        li, ti = names.index('LUOKKA'), names.index('TASTAR')
        # (a road's level: 1 on a bridge, -1 under one, -11 in a tunnel; PAALLY 1 unpaved, 2 paved; YKSSUU one way
        # (1 along its line, 2 against): the pack's own rows keep none, read as 0)
        xs = [x for x in ('VERSUH', 'PAALLY', 'YKSSUU') if x in names]
        have = [x[1] for x in c.execute(f'pragma table_info("{table}")')]
        for x in xs:
            if x not in have:
                c.execute(f'alter table "{table}" add column {x} integer')
        n = 0
        for sr in r.iterShapeRecords():
            if not sr.shape.points:
                continue
            g = shape(sr.shape.__geo_interface__)
            if not g.intersects(bb) or g.intersects(pack):           # (the pack holds every feature that touches its box, whole)
                continue
            blob = b'GP' + bytes([0, 1]) + struct.pack('<i', 3067) + g.wkb
            cols = ['fid', 'geom', 'LUOKKA', 'TASTAR'] + xs
            vals = [fid, blob, sr.record[li], sr.record[ti]] + [int(sr.record[names.index(x)] or 0) for x in xs]
            c.execute(f'insert into "{table}" ({", ".join(cols)}) values ({", ".join("?" * len(cols))})', vals)
            fid += 1; n += 1
        print(table, '+', n)
c.commit()
