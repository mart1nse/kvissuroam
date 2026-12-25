"""Street photographs of a place in Riga, for looking at only: never in the repository or the build (they go to --out, outside it).

    python3 -I tools/riga/see.py X Z [--from X0 Z0] [-n 6] [--fov 80] [--up 12] [--r 90] [--years 2023,2025] --out DIR

X Z is what one wants to see (the game's metres), --from about where to stand (else all round it). The best n photographs on Mapillary
((c) their takers, CC BY-SA) that look at it, newest first; one taken all round is cut to the view towards the place,
`--up` degrees over the horizon at its middle. Prints for each where it was taken, when, and how far it stands. graph.mapillary.com wants a token, which the proxy adds.
"""
import argparse
import json
import math
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np
from pyproj import Transformer

ap = argparse.ArgumentParser()
ap.add_argument('x', type=float); ap.add_argument('z', type=float); ap.add_argument('--from', dest='at', type=float, nargs=2); ap.add_argument('-n', type=int, default=6)
ap.add_argument('--fov', type=float, default=80); ap.add_argument('--up', type=float, default=12); ap.add_argument('--r', type=float, default=90); ap.add_argument('--years'); ap.add_argument('--out', required=True)
a = ap.parse_args()
TO, BACK = Transformer.from_crs(4326, 3059, always_xy=True), Transformer.from_crs(3059, 4326, always_xy=True)


def ask(url):
    return json.loads(subprocess.run(['curl', '-sS', '-m', '60', url], capture_output=True, check=True).stdout)


def near(i, j, h=50):
    """The photographs of one square of 2 h m."""
    e, n = 506000 + a.x + i * 2 * h, 312000 - a.z - j * 2 * h
    (w, s), (o, u) = BACK.transform(e - h, n - h), BACK.transform(e + h, n + h)
    return ask(f'https://graph.mapillary.com/images?fields=id,computed_geometry,geometry,computed_compass_angle,compass_angle,captured_at,is_pano&limit=2000&bbox={w:.6f},{s:.6f},{o:.6f},{u:.6f}').get('data', [])


k = max(0, math.ceil((a.r - 50) / 100))
with ThreadPoolExecutor(6) as pool:
    rows = [r for q in pool.map(lambda c: near(*c), [(i, j) for i in range(-k, k + 1) for j in range(-k, k + 1)]) for r in q]
if not rows:
    sys.exit('no photographs there')
place = [(r.get('computed_geometry') or r['geometry'])['coordinates'] for r in rows]
E, N = TO.transform([p[0] for p in place], [p[1] for p in place])
X, Z = np.asarray(E) - 506000, 312000 - np.asarray(N)
way = np.array([r.get('computed_compass_angle', r.get('compass_angle', np.nan)) for r in rows], float); pano = np.array([bool(r.get('is_pano')) for r in rows]); year = np.array([1970 + r['captured_at'] / 31556952000 for r in rows])
dx, dz = a.x - X, a.z - Z
d = np.hypot(dx, dz); to = np.degrees(np.arctan2(dx, -dz)) % 360
off = np.abs((to - way + 180) % 360 - 180)
ok = (d < a.r) & (d > 4) & ~np.isnan(way) & (pano | (off < 28))
if a.years:
    y0, y1 = map(float, a.years.split(',')); ok &= (year >= y0) & (year < y1 + 1)
score = year * 1.5 + pano * 3 - off * ~pano * 0.1
if a.at:
    score = score - np.hypot(X - a.at[0], Z - a.at[1]) * 0.8
i = np.nonzero(ok)[0]; i = i[np.argsort(-score[i])]
picks = []
for k in i:                                      # (from different places)
    if all(math.hypot(X[k] - X[j], Z[k] - Z[j]) > (3 if a.at else 9) for j in picks):
        picks.append(k)
    if len(picks) == a.n:
        break
os.makedirs(a.out, exist_ok=True)


def one(k):
    r = rows[k]['id']; f = f'{a.out}/{r}.src.jpg'
    if not os.path.exists(f):
        q = ask(f'https://graph.mapillary.com/{r}?fields=thumb_original_url,thumb_2048_url')
        u = q.get('thumb_original_url' if pano[k] else 'thumb_2048_url')
        if not u:
            return print(r, 'no picture', str(q)[:100])
        subprocess.run(['curl', '-sS', '-m', '120', '-o', f, u], check=True)
    im = cv2.imread(f)
    if im is None:
        return print(r, 'not a picture')
    if pano[k]:
        w, h = 1400, 1000; H, W = im.shape[:2]; t = math.tan(math.radians(a.fov / 2))
        u, v = np.meshgrid((np.arange(w) + 0.5 - w / 2) / (w / 2) * t, (np.arange(h) + 0.5 - h / 2) / (w / 2) * t)
        p = math.radians(a.up); y = -v * math.cos(p) + math.sin(p); f1 = math.cos(p) + v * math.sin(p)
        yaw = np.arctan2(u, f1) + math.radians(to[k] - way[k]); el = np.arctan2(y, np.hypot(u, f1))
        im = cv2.remap(im, (((yaw / (2 * math.pi) + 0.5) % 1) * W).astype(np.float32), ((0.5 - el / math.pi) * H).astype(np.float32), cv2.INTER_AREA if W > 4 * w else cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    elif im.shape[1] > 1400:
        im = cv2.resize(im, (1400, round(im.shape[0] * 1400 / im.shape[1])), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{a.out}/{r}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(f'{a.out}/{r}.jpg', 'round' if pano[k] else 'flat', f'{year[k]:.1f}', f'from {X[k]:.0f} {Z[k]:.0f}, {d[k]:.0f} m, looking {to[k] if pano[k] else way[k]:.0f} deg')


if not picks:
    sys.exit('none')
with ThreadPoolExecutor(4) as pool:
    list(pool.map(one, picks))
