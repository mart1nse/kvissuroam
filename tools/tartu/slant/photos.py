"""The Land Board's slanted air photographs (fotoladu.maaruum.ee, flights of 2023 and 2024, 4 to 8 cm a pixel), each with
its camera: solved from the four ground corners the site gives, on the map's own ground, for the lens it was taken with (LENS). The
photographs are read a tile at a time into $TT/slant and never go into the build. Used by walls.py and read.py here."""

import functools
import json
import math
import os
import re
import subprocess
import sys
import numpy as np
from PIL import Image
from pyproj import Transformer
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import walls as W  # noqa: E402

E0, N0 = W.frame.E0, W.frame.N0  # (the game's zero, L-EST97: the city's, CITY)
TMP = os.path.join(W.frame.TT, 'slant')
T = Transformer.from_crs(3301, 4326, always_xy=True)
TB = Transformer.from_crs(4326, 3301, always_xy=True)
HOST = 'https://fotoladu.maaruum.ee/'


def curl(url):
    for k in range(4):
        p = subprocess.run(['curl', '-s', '-f', '-L', '--max-time', '60', url], capture_output=True)
        if p.returncode == 0 and p.stdout:
            return p.stdout
    return b''


LENS, LENS_BIG = 18843.0, 38831.0 / 2  # (px; the same in every flight of 2023 and 2024 looked at, in Tartu, Parnu, Rapla and Tallinn)


def frames(x, z):
    lon, lat = T.transform(E0 + x, N0 - z)
    h = curl(f'{HOST}api.php?B={lat}&L={lon}&azimuthmin=0&azimuthmax=360&div=X').decode('utf8', 'replace')
    out = []
    for m in re.finditer(r"pilt\('(\d+)','([^']+)','\d','[^']*','(\d+)',(\d+),[\d.]+,[\d.]+,([\d.,]+?),(\d+),", h):
        c = [float(v) for v in m[5].split(',')]
        if len(c) == 8:
            w, h, lens = int(m[3]), int(m[4]), LENS
            if w > 10000:  # (Tallinn's flight of May 2024 with a camera of 150 megapixels: taken at half its size, as sharp as the others)
                w, h, lens = w // 2, h // 2, LENS_BIG
            out.append(dict(name=m[2], w=w, h=h, F=lens, g=[TB.transform(c[i], c[i + 1]) for i in (0, 2, 4, 6)], alt=int(m[6])))
    return out


def solve_flat(f):
    """Game frame x east, y up, z south; the ground plane at y 0. Returns focal (px), R (world to camera), C."""
    w, h = f['w'], f['h']
    P = np.array([[X - E0, 0, N0 - Y] for X, Y in f['g']])  # BR TR TL BL
    px = np.array([(w, h), (w, 0), (0, 0), (0, h)], float) - [w / 2, h / 2]
    near = (P[0] + P[3]) / 2
    far = (P[1] + P[2]) / 2
    d = far - near
    d /= np.linalg.norm(d)
    best = None
    for tilt in (0.3, 0.75, 1.1):
        for foc in (6000.0, 9000.0, 12000.0):
            H = 1200.0
            c = (near + far) / 2 - d * H * math.tan(tilt)
            c[1] = H
            fwd = d * math.sin(tilt) + np.array([0, -1, 0]) * math.cos(tilt)
            right = np.cross(fwd, [0, 1, 0])
            right /= np.linalg.norm(right)
            dn = np.cross(fwd, right)
            R0 = np.stack([right, dn, fwd])
            v0 = Ro.from_matrix(R0).as_rotvec()

            def res(q):
                R = Ro.from_rotvec(q[:3]).as_matrix()
                p = (P - q[3:6]) @ R.T
                return (p[:, :2] / p[:, 2:] * q[6] - px).ravel()

            try:
                s = least_squares(res, [*v0, *c, foc], x_scale=[0.01, 0.01, 0.01, 100, 100, 100, 1000])
            except Exception:
                continue
            if s.x[4] > 0 and (best is None or s.cost < best.cost):
                best = s
    q = best.x
    return dict(R=Ro.from_rotvec(q[:3]).as_matrix().tolist(), C=q[3:6].tolist(), f=q[6], err=math.sqrt(2 * best.cost / 8))


TD = os.path.join(TMP, 'tiles')
sec = functools.lru_cache(40)(W.load)


def height(x, z):
    k = (int((x + 800) // 640), int((z + 800) // 640))
    try:
        return float(W.ground(sec(k), x, z))
    except FileNotFoundError:
        return None


def solve(f):
    w, h = f['w'], f['h']
    s = solve_flat(f)
    C0 = np.array(s['C'])
    P = np.array([[X - E0, 0, N0 - Y] for X, Y in f['g']])
    hs = [height(p[0], p[2]) for p in P]
    ok = [v for v in hs if v is not None]
    m = float(np.median(ok)) if ok else 5.0
    P[:, 1] = [m if v is None else v for v in hs]
    px = np.array([(w, h), (w, 0), (0, 0), (0, h)], float) - [w / 2, h / 2]
    C0 = C0 + [0, m, 0]
    v0 = Ro.from_matrix(np.array(s['R'])).as_rotvec()

    def res(q):
        p = (P - q[3:6]) @ Ro.from_rotvec(q[:3]).as_matrix().T
        return (p[:, :2] / p[:, 2:] * f['F'] - px).ravel()

    r = least_squares(res, [*v0, *C0], x_scale=[0.01, 0.01, 0.01, 100, 100, 100])
    R = Ro.from_rotvec(r.x[:3]).as_matrix()
    return dict(
        f,
        R=R,
        C=r.x[3:6],
        err=math.sqrt(2 * r.cost / 8),
        az=math.degrees(math.atan2(R[2][0], -R[2][2])) % 360,
        tilt=math.degrees(math.acos(-R[2][1])),
        dalt=f['alt'] - r.x[4],
    )


def proj(f, P):
    p = (np.asarray(P, float) - f['C']) @ f['R'].T
    return np.stack([p[..., 0] / p[..., 2] * f['F'] + f['w'] / 2, p[..., 1] / p[..., 2] * f['F'] + f['h'] / 2], -1)


def tiles(f, boxes, down):
    """What is missing of these cut-outs' tiles, fetched over a few kept connections."""
    k = 2**down
    lvl = math.ceil(math.log2(max(f['w'], f['h']))) - down
    want = set()
    for x0, y0, x1, y1 in boxes:
        X0, Y0, X1, Y1 = [int(v // k) for v in (max(0, x0), max(0, y0), min(f['w'], x1), min(f['h'], y1))]
        want |= {(c, r) for c in range(X0 // 256, (X1 - 1) // 256 + 1) for r in range(Y0 // 256, (Y1 - 1) // 256 + 1)}
    d = f"{TD}/{f['name']}"
    want = [j for j in want if not os.path.exists(f'{d}/{lvl}_{j[0]}_{j[1]}.jpg')]
    if not want:
        return
    os.makedirs(d, exist_ok=True)
    t = '.t%d' % os.getpid()
    for _ in range(3):
        cfg = ''.join(f'url = "{HOST}read_tiles.php?{f["name"]}/{lvl}/{c}_{r}.jpg"\noutput = "{d}/{lvl}_{c}_{r}.jpg{t}"\n' for c, r in want)
        subprocess.run(['curl', '-s', '-L', '--max-time', '90', '-Z', '--parallel-max', '10', '-K', '-'], input=cfg.encode(), capture_output=True)
        for c, r in want:
            p = f'{d}/{lvl}_{c}_{r}.jpg'
            try:
                if os.path.getsize(p + t) > 200 and open(p + t, 'rb').read(2) == b'\xff\xd8':
                    os.replace(p + t, p)
                else:
                    os.remove(p + t)
            except FileNotFoundError:
                pass
        want = [j for j in want if not os.path.exists(f'{d}/{lvl}_{j[0]}_{j[1]}.jpg')]
        if not want:
            return


def crop(f, x0, y0, x1, y1, down=0):
    """The photograph's cut-out (full-size pixels), 2^down smaller."""
    k = 2**down
    lvl = math.ceil(math.log2(max(f['w'], f['h']))) - down
    X0, Y0, X1, Y1 = [int(v // k) for v in (max(0, x0), max(0, y0), min(f['w'], x1), min(f['h'], y1))]
    im = Image.new('RGB', (max(1, X1 - X0), max(1, Y1 - Y0)))
    tiles(f, [(x0, y0, x1, y1)], down)

    def tile(j):
        try:
            return j, Image.open(f"{TD}/{f['name']}/{lvl}_{j[0]}_{j[1]}.jpg").convert('RGB')
        except Exception:
            return j, None

    jobs = [(c, r) for c in range(X0 // 256, (X1 - 1) // 256 + 1) for r in range(Y0 // 256, (Y1 - 1) // 256 + 1)]
    for (c, r), t in map(tile, jobs):
        if t:
            im.paste(t, (c * 256 - X0, r * 256 - Y0))
    return im, X0 * k, Y0 * k
