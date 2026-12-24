"""Helsinki's open data into HEL_SRC, as the other tools read it (tools/hel/README.md has each source and its licence). Never into the repository.

    HEL_SRC=/tmp/hel python3 tools/hel/fetch.py [cities] [photo] [dem] [scan] [maps] [roads] [osm]     (no word: all of it, some two hours and 9 GB)

What is there already is not fetched again. Needs curl; numpy and shapely for the squares, pyogrio for the laser sheets' index.
"""
import gzip
import json
import os
import subprocess
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

HEL, HSY, VAN = 'https://kartta.hel.fi/ws/geoserver/avoindata/wfs', 'https://kartta.hsy.fi/geoserver/wfs', 'https://gis.vantaa.fi/geoserver/wfs'
USE = 'asuminen_ja_maankaytto:'
# (our name of it, where, its layer there, how wide a box is asked for at a time)
LAYERS = [
    ('ylre', HEL, 'avoindata:YLRE_Katu_ja_viherosat_kaikki_alue', 1000), ('ylre_kv', HEL, 'avoindata:YLRE_Katuosat_viiva', 2000), ('ylre_vv', HEL, 'avoindata:YLRE_Viherosat_viiva', 2000),
    ('ylre_kp', HEL, 'avoindata:YLRE_Katuosat_piste', 2000), ('ylre_vp', HEL, 'avoindata:YLRE_Viherosat_piste', 2000), ('puut', HEL, 'avoindata:Puurekisteri_piste', 2000),
    ('rak_hel', HEL, 'avoindata:Rakennukset_alue_rekisteritiedot', 1000), ('rak_pks', HSY, USE + 'pks_rakennukset_paivittyva', 1000),
    *[('mp_' + k, HSY, f'{USE}maanpeite_{k}_2024', 1000) for k in ('paallystetty_tie', 'muu_vetta_lapaisematon_pinta', 'paallystamaton_tie', 'rakennus', 'vesi', 'merialue', 'avokalliot', 'paljas_maa', 'pellot',
                                                                   'muu_avoin_matala_kasvillisuus', 'puusto_2_10m', 'puusto_10_15m', 'puusto_15_20m', 'puusto_yli20m')],
    ('rak_van', VAN, 'gis:rakennukset', 1000), ('van_kevyt', VAN, 'liikenne:kevytliikenne', 2000), ('van_keski', VAN, 'liikenne:keskilinjat', 2000),
    ('van_kartta', VAN, 'taustakartta:kaupunkikartta_yleistetty', 1000), ('van_park', VAN, 'gis:pysakointialueet', 2000),
]
MML, VAYLA = 'https://mirrors.nic.funet.fi/index/geodata/mml', 'https://mirrors.nic.funet.fi/index/geodata/vayla/digiroad/2025/Digiroad_K/shp/UUSIMAA_2'
SHEETS = ['L4131G', 'L4131H', 'L4132G', 'L4132H', 'L4141G', *[f'L4133{q}' for q in 'ABCDEF'], *[f'L4134{q}' for q in 'ABCDEF'], *[f'L4143{q}' for q in 'ACE']]      # the ground's, 6 km a side
MAPS = ['L4131R', 'L4132R', 'L4141R', 'L4133L', 'L4133R', 'L4134L', 'L4134R', 'L4143L', 'L4143R']                                                               # the topographic map's
DIGIROAD = ['DR_JOUKKOLIIKENNEKAISTA_K', 'DR_KAISTOJEN_LUKUMAARA_K', 'DR_LEVEYS_K', 'DR_LIIKENNEMERKIT', 'DR_LIIKENNEVALO', 'DR_LINKKI_K', 'DR_PAALLYSTETTY_TIE_K', 'DR_SUOJATIE', 'DR_VALAISTU_TIE_K']
WMS = 'https://kartta.hsy.fi/geoserver/wms?service=WMS&version=1.1.1&request=GetMap&styles=&srs=EPSG:3067&format=image/jpeg&layers=taustakartat_ja_aluejaot:'


def path(*p):
    f = os.path.join(C.SRC, *p)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    return f


def get(url, f, ok=lambda kind: 'html' not in kind, tries=5):
    """A file as it is; False where it would not come."""
    if os.path.exists(f):
        return True
    for k in range(tries):
        r = subprocess.run(['curl', '-sS', '-f', '-m', '900', '-o', f + '.part', '-w', '%{content_type}', url], capture_output=True, text=True)
        if r.returncode == 0 and ok(r.stdout):
            os.rename(f + '.part', f)
            return True
        time.sleep(2 + 4 * k)
    print('did not come:', url, r.stderr.strip()[:120])
    return False


def layer(name, base, kind, T):
    """One layer over the map's squares, a box at a time, every feature once."""
    f = path('src', name + '.gz')
    if os.path.exists(f):
        return
    boxes = sorted({(int((C.E0 + x) // T), int((C.N0 - z) // T)) for sx, sz in C.squares() for x in (C.G0 + C.S * sx, C.G0 + C.S * (sx + 1) - 1) for z in (C.G0 + C.S * sz, C.G0 + C.S * (sz + 1) - 1)})

    def ask(t):
        e, n = t[0] * T, t[1] * T
        u = f'{base}?service=WFS&version=2.0.0&request=GetFeature&outputFormat=application/json&srsName=EPSG:3067&typeNames={kind}&bbox={e},{n},{e + T},{n + T},EPSG:3067'
        for k in range(5):
            r = subprocess.run(['curl', '-sS', '--compressed', '-m', '170', u], capture_output=True)
            try:
                return json.loads(r.stdout)['features']
            except (ValueError, KeyError):
                time.sleep(2 + 4 * k)
        return None

    seen, bad = set(), 0
    with gzip.open(f + '.part', 'wt', compresslevel=4) as out, ThreadPoolExecutor(3) as ex:
        for fs in ex.map(ask, boxes):
            if fs is None:
                bad += 1
                continue
            for q in fs:
                i = q.get('id') or json.dumps(q['geometry'])[:200]
                if i not in seen:
                    seen.add(i)
                    out.write(json.dumps({'g': q['geometry'], 'p': {k: v for k, v in q['properties'].items() if v is not None}}, separators=(',', ':'), ensure_ascii=False) + '\n')
    print(name, len(seen), 'features,', bad, 'boxes missing')
    if not bad:
        os.rename(f + '.part', f)


def cities():
    for q in LAYERS:
        layer(*q)


def photo():
    """The 2023 flight over every square (2048 px, 0.31 m; the infrared 640) and at 6 m a pixel for the far ground."""
    jobs = []
    for sx, sz in C.squares():
        e, n = C.E0 + C.G0 + C.S * sx, C.N0 - C.G0 - C.S * (sz + 1)
        for kind, name, px in (('rgb', 'Ortoilmakuva_2023', 2048), ('cir', 'Vaaravariortoilmakuva_2023', 640)):
            jobs.append((f'{WMS}{name}&width={px}&height={px}&bbox={e},{n},{e + C.S},{n + C.S}', path('orto', f'{kind}_{sx}_{sz}.jpg')))
    for i in range(4):
        for j in range(5):
            e, n = C.E0 - 12000 + 6000 * i, C.N0 + 14000 - 6000 * (j + 1)
            jobs.append((f'{WMS}Ortoilmakuva_2023&width=1024&height=1024&bbox={e},{n},{e + 6000},{n + 6000}', path('orto', f'far_{i}_{j}.jpg')))
    with ThreadPoolExecutor(4) as ex:
        print(sum(ex.map(lambda q: get(*q, ok=lambda kind: 'jpeg' in kind), jobs)), 'of', len(jobs), 'photos')


def dem():
    for s in SHEETS:
        get(f'{MML}/dem2m/2008_latest/L4/{s[:3]}/{s}.tif', path('dem', s + '.tif'))


def scan():
    """The open laser scan's sheets of 3 km over the squares, by the archive's own index."""
    import pyogrio
    import shapely
    for e in ('shp', 'shx', 'dbf', 'prj', 'cpg'):
        get(f'{MML}/laserkeilaus/2008_latest/2008_latest.{e}', path('dl_lidar', f'2008_latest.{e}'))
    _, _, g, a = pyogrio.raw.read(path('dl_lidar', '2008_latest.shp'))
    z = shapely.union_all([C.box(*q) for q in C.squares()])
    for k, q in enumerate(shapely.intersects(z, C.to_game(shapely.from_wkb(g)))):
        if q:
            f = str(a[2][k])                               # (mml/laserkeilaus/2008_latest/2008/L413/1/L4131H3.laz)
            get(f'https://mirrors.nic.funet.fi/index/geodata/{f}', path('laz', os.path.basename(f)))


def unzip(f, to):
    with zipfile.ZipFile(f) as z:
        for q in z.infolist():                             # (flat, by its own name alone)
            if not q.is_dir():
                with z.open(q) as a, open(path(to, os.path.basename(q.filename)), 'wb') as b:
                    b.write(a.read())


def maps():
    for s in MAPS:
        f = path('mtk', s + '.zip')
        if not os.path.exists(f) and get(f'{MML}/maastotietokanta/2025/shp/L4/{s[:3]}/{s}.shp.zip', f):
            unzip(f, 'mtk/x')


def roads():
    for n in DIGIROAD:
        for e in ('shp', 'shx', 'dbf', 'prj', 'cpg'):
            get(f'{VAYLA}/{n}.{e}', path('dr', f'{n}.{e}'))


def osm():
    f = path('osm', 'uusimaa.osm.pbf')
    if get('https://download.openstreetmap.fr/extracts/europe/finland/uusimaa-latest.osm.pbf', f):
        print('now: python3 tools/hel/osm.py', f)


PARTS = dict(cities=cities, photo=photo, dem=dem, scan=scan, maps=maps, roads=roads, osm=osm)

if __name__ == '__main__':
    for q in sys.argv[1:] or PARTS:
        PARTS[q]()
