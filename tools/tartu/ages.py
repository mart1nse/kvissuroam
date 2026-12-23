"""When a city's houses were built, into its ages.json.gz (Tartu's in tools/tartu, frame.py OWN): five lists of the Land Board's house numbers (etak_id), before 1950,
1950 to 1980, 1980 to 2003, 2003 to 2009, after (23 Dec 2026; Martin: "check perhaps detailplaneerings ofr tartu areas and let
that guide the architecture"). A house stands in a list by the first of the Land Board's old maps its footprint is on: the Soviet
1 : 25 000 of about 1950 and 1963, the base map of about 2003, the 1 : 10 000 of 2009 and today's.

    TT=/tmp/tt python3 tools/tartu/ages.py      (sources.py first; five maps of 240 pieces each into $TT/maps, some minutes)
    CITY=parnu TT=/tmp/pt python3 tools/tartu/ages.py      (another city: look at a few of its pieces first, whether its sheets have the same greys)

Two maps say a house's age with an error of a street's width, so an old house is asked for twice: on the 1950 sheet, or in a
quarter thick with houses there, and on the 1963 one too."""
import gzip
import json
import os
import time
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from frame import E0, N0, OWN, TT as TMP, etak
SIZE, PX = 1280, 1.25                                  # (a piece of map: metres, pixels a metre)
MAPS = ('pk_vr2026', 'pohi_vr', 'pk_vr2009', 'nltopo_c63_25T_uuem', 'nltopo_vanem_25T')


def fetch(job):
    (i, k), layer = job
    f = f'{TMP}/maps/{layer}_{i}_{k}.png'
    x, z = i * SIZE - 800, k * SIZE - 800
    url = (f'https://kaart.maaamet.ee/wms/ajalooline?service=WMS&version=1.1.1&request=GetMap&styles=&srs=EPSG:3301&format=image/png&layers={layer}'
           f'&bbox={E0 + x},{N0 - z - SIZE},{E0 + x + SIZE},{N0 - z}&width=1600&height=1600')
    for wait in range(5):
        if os.path.exists(f):
            return
        try:
            b = urllib.request.urlopen(url, timeout=90).read()
            if b[:4] == b'\x89PNG':
                open(f, 'wb').write(b)
        except OSError:
            time.sleep(1 + wait)
    raise SystemExit(f'no {f}')


def era(now, c09, c03, c63, c50, thick):
    """The shares of a footprint that are house on each map; thick: how much of the 1950 sheet is ink round it."""
    if max(c03, c09) <= 0.3:
        return 4
    if c03 <= 0.3 and c63 < 0.8:
        return 3
    if (c50 > 0.55 or thick > 0.42) and c63 > 0.5 or c63 > 0.25 and thick > 0.4 and c50 > 0.4:
        return 0
    return 1 if c63 > 0.5 else 2 if c03 > 0.38 else 3 if c09 > 0.38 else 4


def main():
    rows = etak()
    by = defaultdict(list)
    for q in rows:
        r = np.array(q['ring'], float)
        c = (r.min(0) + r.max(0)) / 2
        by[(int((c[0] + 800) // SIZE), int((c[1] + 800) // SIZE))].append((q['etak_id'], r))
    os.makedirs(f'{TMP}/maps', exist_ok=True)
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(fetch, [(b, m) for m in MAPS for b in sorted(by)]))
    near = lambda a, c, t: np.abs(a.astype(int) - c).max(2) <= t
    out = [[] for _ in range(5)]
    for (i, k), houses in sorted(by.items()):
        now, m03, m09, m63, m50 = [np.asarray(Image.open(f'{TMP}/maps/{m}_{i}_{k}.png').convert('RGB')) for m in MAPS]
        grey = lambda a: near(a, (130, 130, 130), 4) | near(a, (180, 180, 180), 3)
        ink63 = m63.astype(int)
        ink63 = (ink63.max(2) < 135) & (ink63.max(2) - ink63.min(2) < 45)
        ink50 = m50.max(2) < 110
        thick = nd.uniform_filter(ink50.astype(np.float32), 41)
        # (solid ink alone: a street's line or a contour is thinner than a house)
        sheets = ((grey(now), 0), (grey(m09), 0), (near(m03, (80, 80, 80), 6) | near(m03, (208, 0, 112), 8) | near(m03, (64, 64, 64), 5), 0),
                  (nd.binary_opening(ink63, iterations=3), 12), (nd.binary_opening(ink50, iterations=4), 12))
        for name, r in houses:
            p = (r - [i * SIZE - 800, k * SIZE - 800]) * PX
            x0, y0 = np.floor(p.min(0)).astype(int) - 14
            x1, y1 = np.ceil(p.max(0)).astype(int) + 14
            if min(x1, 1600) - max(x0, 0) < 4 or min(y1, 1600) - max(y0, 0) < 4:
                continue
            m = Image.new('L', (x1 - x0, y1 - y0))
            ImageDraw.Draw(m).polygon([tuple(v) for v in p - [x0, y0]], fill=1)
            m = np.asarray(m).astype(bool)
            e = nd.binary_erosion(m)
            ys, xs = np.nonzero(e if e.sum() > 6 else m)

            def share(sheet, stray):                   # (the old sheets lie up to 10 m off)
                best = 0
                for dx in range(-stray, stray + 1, 3):
                    for dy in range(-stray, stray + 1, 3):
                        a, b = ys + y0 + dy, xs + x0 + dx
                        ok = (a >= 0) & (a < 1600) & (b >= 0) & (b < 1600)
                        if ok.any():
                            best = max(best, sheet[a[ok], b[ok]].mean())
                return round(float(best), 2)
            cx, cy = [int(np.clip(v, 0, 1599)) for v in p.mean(0)]
            out[era(*[share(*s) for s in sheets], round(float(thick[cy, cx]), 2))].append(name)
    with open(os.path.join(OWN, 'ages.json.gz'), 'wb') as f:
        f.write(gzip.compress(json.dumps([sorted(l) for l in out], separators=(',', ':')).encode(), 9, mtime=0))
    print('before 1950, to 1980, to 2003, to 2009, after:', [len(l) for l in out])


if __name__ == '__main__':
    main()
