"""Riga's open data into RIGA_SRC, as the other tools read it (tools/riga/README.md has each source and its licence). Never into the repository.

    RIGA_SRC=/tmp/riga python3 -I tools/riga/fetch.py [houses] [small] [register] [photo] [scan]      (no word: all of it, an hour or two and 12 GB)

What is there already is not fetched again. LGIA's sheets of 25 km are named by the quarter of a 100 km square and the quarter of that (4311: E 500-525, N 300-325);
in one, `-RC` is its square of 5 km counted from the south-west corner (row, column) and `-rc` that one's of 1 km; the air photo's are quarters of the 5 km square.
"""
import json
import os
import subprocess
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

LGIA = 'https://s3.storage.pub.lvdc.gov.lv/lgia-opendata'
CKAN = 'https://data.gov.lv/dati/api/3/action/package_show?id='


def path(*p):
    f = os.path.join(C.SRC, *p)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    return f


def get(url, f, tries=5):
    if os.path.exists(f):
        return True
    for k in range(tries):
        r = subprocess.run(['curl', '-sS', '-f', '-m', '900', '-o', f + '.part', url], capture_output=True, text=True)
        if r.returncode == 0:
            os.rename(f + '.part', f)
            return True
        if '404' in r.stderr or '403' in r.stderr:
            break
        time.sleep(2 + 4 * k)
    print('did not come:', url, r.stderr.strip()[:120], flush=True)
    return False


def sheet25(e, n):
    """The sheet of 25 km a place (km) lies in, and that sheet's corner."""
    a, b = int(n // 100), int(e // 100)
    qe, qn = int(e % 100 // 50), int(n % 100 // 50)
    re, rn = int(e % 50 // 25), int(n % 50 // 25)
    return f'{a + 1}{b - 2}{1 + qe + 2 * qn}{1 + re + 2 * rn}', int(e // 25 * 25), int(n // 25 * 25)


def tiles():
    """The scan's squares of 1 km (their SW corner in km) that a map square, 30 m wider, lies on."""
    out = set()
    for q in C.squares():
        x0, z0, x1, z1 = C.box(*q, pad=30).bounds
        for e in range(int((C.E0 + x0) // 1000), int((C.E0 + x1) // 1000) + 1):
            for n in range(int((C.N0 - z1) // 1000), int((C.N0 - z0) // 1000) + 1):
                out.add((e, n))
    return sorted(out)


def las(e, n):
    s, e0, n0 = sheet25(e, n)
    a, b = e - e0, n - n0
    return f'{s}/{s}-{b // 5 + 1}{a // 5 + 1}-{b % 5 + 1}{a % 5 + 1}'


def scan():
    """The laser scan, a square of 1 km at a time: 180 MB each as it comes, kept packed (LAZ), a sixth of that."""
    import laspy

    def one(t):
        f = path('laz', f'{t[0]}_{t[1]}.laz')
        if os.path.exists(f):
            return True
        raw = path('laz', f'{t[0]}_{t[1]}.las')
        if not get(f'{LGIA}/las/{las(*t)}.las', raw):
            return False
        q = laspy.read(raw)
        if abs(q.header.mins[0] - t[0] * 1000) > 1000 or abs(q.header.mins[1] - t[1] * 1000) > 1000:
            print('not where it should lie:', t, q.header.mins, flush=True)
        q.write(f + '.part.laz')
        os.rename(f + '.part.laz', f)
        os.remove(raw)
        return True

    T = tiles()
    with ThreadPoolExecutor(5) as ex:
        n = 0
        for k, ok in enumerate(ex.map(one, T)):
            n += bool(ok)
            if k % 20 == 19:
                print('scan', k + 1, 'of', len(T), flush=True)
    print(n, 'of', len(T), 'squares of the scan')


def photo():
    """The air photo of 2016 to 2018 (0.25 m, true colour and infrared): quarters of 5 km, 2.5 km a side, 300 MB each, packed as they come."""
    import numpy as np
    import rasterio
    Q = sorted({((C.E0 + x) // 2500, (C.N0 - z) // 2500) for q in C.squares() for b in [C.box(*q, pad=30).bounds] for x in (b[0], b[2]) for z in (b[1], b[3])})

    def one(t):
        kind, qe, qn = t
        f = path('orto', f'{kind}_{int(qe)}_{int(qn)}.tif')
        if os.path.exists(f):
            return True
        s, e0, n0 = sheet25(qe * 2.5 + 1, qn * 2.5 + 1)
        a, b = int(qe * 2.5 + 1 - e0), int(qn * 2.5 + 1 - n0)
        # (1 north-west, 2 north-east, 3 south-west, 4 south-east: held against each sheet's own corner below)
        for k in (1, 2, 3, 4):
            name = f'{s}/{s}-{b // 5 + 1}{a // 5 + 1}_{k}'
            w = path('orto', 'tfw', name.replace('/', '_') + '.tfw')
            if not get(f'{LGIA}/ortofoto_{kind}_v6/{name}.tfw', w):
                return False
            v = [float(x) for x in open(w).read().split()]
            if abs(v[4] - qe * 2500) < 5 and abs(v[5] - (qn + 1) * 2500) < 5:
                break
        else:
            print('no sheet for', t, flush=True)
            return False
        raw = path('orto', f'raw_{kind}_{int(qe)}_{int(qn)}.tif')
        if not get(f'{LGIA}/ortofoto_{kind}_v6/{name}.tif', raw):
            return False
        with rasterio.open(raw) as q:
            step = 1 if kind == 'rgb' else 4                         # (the infrared only says what grows: 1 m is enough)
            a = q.read((1, 2, 3), out_shape=(3, q.height // step, q.width // step), resampling=rasterio.enums.Resampling.average if step > 1 else rasterio.enums.Resampling.nearest)
        prof = dict(driver='GTiff', width=a.shape[2], height=a.shape[1], count=3, dtype='uint8', compress='jpeg', jpeg_quality=92, photometric='ycbcr', tiled=True, blockxsize=512, blockysize=512, crs='EPSG:3059',
                    transform=rasterio.transform.from_origin(qe * 2500, (qn + 1) * 2500, 0.25 * step, 0.25 * step))
        with rasterio.open(f + '.part', 'w', **prof) as o:
            o.write(np.asarray(a))
        os.rename(f + '.part', f)
        os.remove(raw)
        return True

    Q.sort(key=lambda q: (q[0] - 202) ** 2 + (q[1] - 124.5) ** 2)              # (the centre first)
    jobs = [(k, *q) for q in Q for k in ('rgb', 'cir')]
    with ThreadPoolExecutor(3) as ex:
        print(sum(map(bool, ex.map(one, jobs))), 'of', len(jobs), 'photos')


def unzip(f, to):
    """An archive into a folder of its own, no name in it let out of that."""
    root = os.path.realpath(to)
    with zipfile.ZipFile(f) as z:
        for q in z.infolist():
            g = os.path.realpath(os.path.join(root, q.filename))
            if q.is_dir() or not g.startswith(root + os.sep):
                continue
            os.makedirs(os.path.dirname(g), exist_ok=True)
            with z.open(q) as a, open(g, 'wb') as b:
                b.write(a.read())


def package(name):
    f = path('ckan', name + '.json')
    get(CKAN + name, f)
    return json.load(open(f))['result']['resources']


def houses():
    """The city's 3D houses (LOD2: walls and roofs), a quarter of the city a file."""
    for r in package('rigas-apkaimju-lod2-modeli'):
        if r['format'] == 'GDB':
            name = os.path.basename(r['url']).split('.')[0]
            f = path('lod2', name + '.zip')
            if get(r['url'], f) and not os.path.isdir(path('lod2', name)):
                unzip(f, path('lod2', name))



def small():
    """The city's small lists: its old trees, streets, public art, monuments, poster stands and the buildings' register."""
    for name in ('rigas_apkaimes', 'rigas-dizkoku-datubaze', 'rigas-ielas-un-adreses', 'buves-rigas-administrativaja-teritorija', 'publiska-maksla', 'rigas-pieminekli', 'afisu-stendi'):
        try:
            for r in package(name):
                if r['format'] == 'GPKG' or r['url'].endswith('.gpkg'):
                    get(r['url'], path('small', os.path.basename(r['url'])))
        except (KeyError, ValueError, OSError):
            print('no such list:', name)


# (the municipalities the outline reaches into)
AROUND = ('Rīga', 'Mārupes', 'Ādažu', 'Ropažu', 'Ķekavas', 'Salaspils', 'Jūrmala')


def register():
    """The land register (VZD): every building's outline with its number, and what each is: use, storeys, year, what its walls are of."""
    for r in package('kadastra-informacijas-sistemas-atverti-telpiskie-dati'):
        if any(k in r['name'] for k in AROUND):
            f = path('kad', os.path.basename(r['url']))
            if get(r['url'], f):
                unzip(f, f[:-4])
    for r in package('kadastra-informacijas-sistemas-atvertie-dati'):
        if os.path.basename(r['url']) in ('building.zip', 'address.zip'):
            f = path('kad', os.path.basename(r['url']))
            if get(r['url'], f):
                unzip(f, f[:-4])


PARTS = dict(houses=houses, small=small, register=register, photo=photo, scan=scan)

if __name__ == '__main__':
    for q in sys.argv[1:] or PARTS:
        PARTS[q]()
