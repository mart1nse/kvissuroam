#!/usr/bin/env python3
"""A wall as a street photo shows it, drawn square on with a metre grid: windows, doors and cornices are read off it to about
10 cm for a front's recipe (blender/fronts.py). For measuring only: no photo, and nothing cut from one, goes into the repo or
the build (they are written to --work, outside the repo).

Usage (the Blender venv's python, it has shapely; graph.mapillary.com wants a token, which the cloud's proxy adds by itself):
  elevation.py list AX AZ BX BZ [--years 2021,2022] [-n 8]     the photos that see the wall best, best first
  elevation.py draw OUT.jpg PHOTO AX AZ BX BZ Y0 Y1 [--ppm 24] [--big] [--plain] [S,Y=X,Z,Y | S,Y=S,Y ...]

A wall is its two ends in the game's metres, the left one (seen from the street) first; Y0 to Y1 are heights as the game has
them. Mapillary knows a camera's place to a metre or three, so a first drawing is off by as much: over it stand, in pink, the
outlines of the map's own walls and roofs. Give three or more ties, a point as read off that drawing (S metres along the wall,
Y its height) = the same point as it is (X,Z,Y in the game, or S,Y on the wall's own plane), and the camera's place and turn are
fitted to them. Four ties well spread leave a front a few cm out.
"""
import argparse
import json
import math
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blender'))
import mapdata as MD  # noqa: E402

FIELDS = 'id,computed_rotation,computed_geometry,geometry,camera_type,camera_parameters,captured_at,is_pano,computed_compass_angle,compass_angle,thumb_2048_url,thumb_original_url'

# ---- Estonia's map grid (EPSG:3301, Lambert on two parallels) and back; the game's x = E - 548000, z = 6592000 - N
_a, _f = 6378137.0, 1 / 298.257222101
_e = math.sqrt(2 * _f - _f * _f)
_m = lambda p: math.cos(p) / math.sqrt(1 - (_e * math.sin(p)) ** 2)
_t = lambda p: math.tan(math.pi / 4 - p / 2) / ((1 - _e * math.sin(p)) / (1 + _e * math.sin(p))) ** (_e / 2)
_p1, _p2, _p0, _l0 = (math.radians(v) for v in (59 + 1 / 3, 58, 57.51755393055556, 24))
_n = (math.log(_m(_p1)) - math.log(_m(_p2))) / (math.log(_t(_p1)) - math.log(_t(_p2)))
_F = _m(_p1) / (_n * _t(_p1) ** _n)
_r0 = _a * _F * _t(_p0) ** _n


def world(lon, lat):
    r, th = _a * _F * _t(math.radians(lat)) ** _n, _n * (math.radians(lon) - _l0)
    return 500000 + r * math.sin(th) - 548000, 6592000 - (6375000 + _r0 - r * math.cos(th))


def lonlat(x, z):
    X, Y = 548000 + x - 500000, _r0 - (6592000 - z - 6375000)
    r, th = math.hypot(X, Y), math.atan2(X, Y)
    t = (r / (_a * _F)) ** (1 / _n)
    p = math.pi / 2 - 2 * math.atan(t)
    for _ in range(8):
        p = math.pi / 2 - 2 * math.atan(t * ((1 - _e * math.sin(p)) / (1 + _e * math.sin(p))) ** (_e / 2))
    return math.degrees(th / _n + _l0), math.degrees(p)


if os.environ.get('CITY') == 'riga':                      # (Latvia's grid, EPSG:3059, a plain transverse Mercator; the game's x = E - 506000, z = 312000 - N: tools/riga)
    MD.SEC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'data', 'riga', 'sec')
    _k, _q = 0.9996, _e * _e / (1 - _e * _e)

    def _arc(p):
        e2, e4, e6 = _e ** 2, _e ** 4, _e ** 6
        return _a * ((1 - e2 / 4 - 3 * e4 / 64 - 5 * e6 / 256) * p - (3 * e2 / 8 + 3 * e4 / 32 + 45 * e6 / 1024) * math.sin(2 * p) + (15 * e4 / 256 + 45 * e6 / 1024) * math.sin(4 * p) - 35 * e6 / 3072 * math.sin(6 * p))

    def world(lon, lat):
        p, l = math.radians(lat), math.radians(lon - 24)
        n, t, c, A = _a / math.sqrt(1 - (_e * math.sin(p)) ** 2), math.tan(p) ** 2, _q * math.cos(p) ** 2, l * math.cos(p)
        E = 500000 + _k * n * (A + (1 - t + c) * A ** 3 / 6 + (5 - 18 * t + t * t + 72 * c - 58 * _q) * A ** 5 / 120)
        N = -6000000 + _k * (_arc(p) + n * math.tan(p) * (A * A / 2 + (5 - t + 9 * c + 4 * c * c) * A ** 4 / 24 + (61 - 58 * t + t * t + 600 * c - 330 * _q) * A ** 6 / 720))
        return E - 506000, 312000 - N

    def lonlat(x, z):
        lon, lat = 24.1, 56.95
        for _ in range(12):
            X, Z = world(lon, lat); lon += (x - X) / (111320 * math.cos(math.radians(lat))); lat -= (z - Z) / 111320
        return lon, lat


def ask(url):
    return json.loads(subprocess.run(['curl', '-sS', '-m', '60', url], capture_output=True, check=True).stdout)


def photos(x0, z0, x1, z1):
    (a, b), (c, d) = lonlat(x0, z1), lonlat(x1, z0)
    q = ask(f'https://graph.mapillary.com/images?fields=id,computed_geometry,geometry,computed_compass_angle,compass_angle,captured_at,is_pano&limit=2000&bbox={min(a, c):.6f},{min(b, d):.6f},{max(a, c):.6f},{max(b, d):.6f}')
    if 'data' not in q: sys.exit(str(q)[:300])
    out = []
    for p in q['data']:
        x, z = world(*(p.get('computed_geometry') or p['geometry'])['coordinates'])
        out.append(dict(id=p['id'], x=x, z=z, way=p.get('computed_compass_angle', p.get('compass_angle')) or 0, year=1970 + int(p['captured_at'] / 1000 / 31556952), pano=bool(p.get('is_pano'))))
    return out


def best(wall, n, years):
    """The photos taken square on, from a good way off, newest first."""
    (ax, az), (bx, bz) = wall
    L = math.hypot(bx - ax, bz - az)
    ux, uz, mx, mz = (bx - ax) / L, (bz - az) / L, (ax + bx) / 2, (az + bz) / 2
    c = []
    for p in photos(mx - 60, mz - 60, mx + 60, mz + 60):
        dx, dz = p['x'] - mx, p['z'] - mz
        d, s = -dx * uz + dz * ux, dx * ux + dz * uz
        if not 6 < d < 45 or abs(s) > L * 0.6 + d * 0.5 or (years and p['year'] not in years): continue
        if not p['pano'] and abs((p['way'] - math.degrees(math.atan2(-dx, dz)) + 180) % 360 - 180) > 28: continue
        c.append((abs(s) / d + abs(d - max(14, L * 0.8)) / 30 - (p['year'] - 2016) * 0.02, round(d, 1), round(s, 1), p))
    c.sort(key=lambda t: t[0])
    out = []
    for q in c:
        if all(math.hypot(q[3]['x'] - o[3]['x'], q[3]['z'] - o[3]['z']) > 3 for o in out): out.append(q)
        if len(out) == n: break
    return out


def turn(v):
    t = float(np.linalg.norm(v))
    if t < 1e-9: return np.eye(3)
    k = np.asarray(v, float) / t
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K


def fit(C, a, u, ties):
    """The camera's place and turn from the ties: what was read off a drawing made from C, and where it is."""
    from scipy.optimize import least_squares
    D = np.array([[a[0] + u[0] * s - C[0], -(a[1] + u[1] * s - C[1]), y - C[2]] for (s, y), _ in ties])
    D /= np.linalg.norm(D, axis=1)[:, None]
    T = np.array([t for _, t in ties])

    def off(v):
        q = T - (C + v[:3])
        q = np.stack([q[:, 0], -q[:, 1], q[:, 2]], 1)
        q /= np.linalg.norm(q, axis=1)[:, None]
        return np.concatenate([((q - D @ turn(v[3:]).T) * 25).ravel(), v[:3] * 0.02, v[3:] * np.array([3, 3, 1])])
    r = least_squares(off, np.zeros(6)).x
    return C + r[:3], r[3:]


def draw(o):
    a, b = (o.wall[0], o.wall[1]), (o.wall[2], o.wall[3])
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    u, y0, y1, ppm = ((b[0] - a[0]) / L, (b[1] - a[1]) / L), o.wall[4], o.wall[5], o.ppm
    m = ask(f'https://graph.mapillary.com/{o.photo}?fields={FIELDS}')
    os.makedirs(o.work, exist_ok=True)
    f = os.path.join(o.work, f"{o.photo}{'_big' if o.big else ''}.jpg")
    if not os.path.exists(f):
        subprocess.run(['curl', '-sS', '-m', '90', '-o', f + '.part', m['thumb_original_url' if o.big else 'thumb_2048_url']], check=True)
        os.replace(f + '.part', f)
    im = np.asarray(Image.open(f).convert('RGB'))
    h, w = im.shape[:2]
    x, z = world(*(m.get('computed_geometry') or m['geometry'])['coordinates'])
    C0 = C = np.array([x, z, MD.ground(x, z) + 2.0])
    v = np.zeros(3)
    ties = []
    for t in o.ties:
        s, r = ([float(k) for k in part.split(',')] for part in t.split('='))
        ties.append((s, r if len(r) == 3 else (a[0] + u[0] * r[0], a[1] + u[1] * r[0], r[1])))
    if ties: C, v = fit(C, a, u, ties)
    W, H = int(L * ppm), int((y1 - y0) * ppm)
    S, Y = np.meshgrid((np.arange(W) + 0.5) / ppm, y1 - (np.arange(H) + 0.5) / ppm)
    q = np.stack([a[0] + u[0] * S - C[0], -(a[1] + u[1] * S - C[1]), Y - C[2]], -1) @ turn(v) @ turn(m['computed_rotation']).T
    if m['camera_type'] in ('spherical', 'equirectangular'):
        px = (np.arctan2(q[..., 0], q[..., 2]) / (2 * math.pi) + 0.5) * w
        py = (0.5 - np.arctan2(-q[..., 1], np.hypot(q[..., 0], q[..., 2])) / math.pi) * h
        ok = np.ones_like(px, bool)
    else:
        fo, k1, k2 = (list(m['camera_parameters']) + [0, 0])[:3]
        ok = q[..., 2] > 0.1
        d = np.where(ok, q[..., 2], 1)
        xn, yn = q[..., 0] / d, q[..., 1] / d
        r = np.hypot(xn, yn)
        if m['camera_type'] == 'fisheye':
            th = np.arctan(r)
            k = th * (1 + th ** 2 * (k1 + th ** 2 * k2)) / np.maximum(r, 1e-9)
        else:
            k = 1 + r * r * (k1 + k2 * r * r)
            ok &= r < 2
        px, py = fo * k * xn * max(w, h) + w / 2, fo * k * yn * max(w, h) + h / 2
    ok &= (px >= 0) & (px < w - 1) & (py >= 0) & (py < h - 1)
    xi, yi = np.clip(px, 0, w - 2), np.clip(py, 0, h - 2)
    i, j = xi.astype(int), yi.astype(int)
    fx, fy = (xi - i)[..., None], (yi - j)[..., None]
    p = (im[j, i] * (1 - fx) + im[j, i + 1] * fx) * (1 - fy) + (im[j + 1, i] * (1 - fx) + im[j + 1, i + 1] * fx) * fy
    p[~ok] = 40
    I = Image.fromarray(p.astype(np.uint8))
    g, F = ImageDraw.Draw(I, 'RGBA'), ImageFont.load_default(13)
    if not o.plain:
        # the map's own walls that look this way and stand near the plane, as the camera sees them
        nrm = np.array([-u[1], u[0]])
        D0 = (C[0] - a[0]) * nrm[0] + (C[1] - a[1]) * nrm[1]

        def at(P):
            e = np.array([P[0] - C[0], P[2] - C[1]])
            dn = -(e @ nrm)
            if dn < 1: return None
            t = D0 / dn
            return (((C[0] + e[0] * t - a[0]) * u[0] + (C[1] + e[1] * t - a[1]) * u[1]) * ppm, (y1 - (C[2] + (P[1] - C[2]) * t)) * ppm)
        for A, B in MD.wall_edges((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, L / 2 + 10, nrm, a):
            A, B = at(A), at(B)
            if A and B: g.line([A, B], fill=(255, 60, 255, 170), width=1)
    for s in range(int(L) + 1):
        g.line([(s * ppm, 0), (s * ppm, H)], fill=(255, 255, 0, 90 if s % 5 else 200), width=1)
        g.text((s * ppm + 2, 2), str(s), fill=(255, 255, 0, 255), font=F)
    for y in range(math.ceil(y0), math.floor(y1) + 1):
        Yp = (y1 - y) * ppm
        g.line([(0, Yp), (W, Yp)], fill=(0, 255, 255, 80 if y % 5 else 200), width=1)
        g.text((2, Yp - 14), str(y), fill=(0, 255, 255, 255), font=F)
    I.save(o.out, quality=90)
    print(o.out, I.size, 'camera moved', (C - C0).round(2), 'turned', np.degrees(v).round(2))


if __name__ == '__main__':
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    P.add_argument('--work', default=os.path.join(os.environ.get('TMPDIR', '/tmp'), 'elevation'))
    Q = P.add_subparsers(dest='do', required=True)
    p = Q.add_parser('list')
    p.add_argument('wall', type=float, nargs=4); p.add_argument('--years'); p.add_argument('-n', type=int, default=8)
    p = Q.add_parser('draw')
    p.add_argument('out'); p.add_argument('photo'); p.add_argument('wall', type=float, nargs=6); p.add_argument('ties', nargs='*')
    p.add_argument('--ppm', type=float, default=24); p.add_argument('--big', action='store_true'); p.add_argument('--plain', action='store_true')
    o = P.parse_args()
    if o.do == 'list':
        for _, d, s, q in best((o.wall[:2], o.wall[2:]), o.n, o.years and [int(y) for y in o.years.split(',')]):
            print(q['id'], q['year'], 'pano' if q['pano'] else 'photo', f'{d} m off, {s} m along from the middle')
    else:
        draw(o)
