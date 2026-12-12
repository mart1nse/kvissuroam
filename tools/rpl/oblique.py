#!/usr/bin/env python3
"""Land Board oblique air photos (kaldaerofotod) of a spot in Rapla, cut out round it: for modelling by eye only.

  python3 tools/rpl/oblique.py X Z [RADIUS_M=90] OUT_DIR [YEARS=2026,...,2021]

X, Z: game coordinates (x = E - 548400, z = 6543000 - N). Lists the frames over the spot (fotoladu.maaruum.ee
api.php), takes the newest of each of the four looking directions, maps the spot into each frame with the homography
of the frame's four ground corners (ground level only: good to a few metres) and saves the full-resolution cut-out
as OUT_DIR/<N|E|S|W>_<frame>.jpg (the letter: which way the camera looks). Plain curl works from the cloud.
"""
import io, math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from pyproj import Transformer

E0, N0 = 548400.0, 6543000.0
x, z = float(sys.argv[1]), float(sys.argv[2])
rad = float(sys.argv[3]) if len(sys.argv) > 4 else 90.0
out = sys.argv[4] if len(sys.argv) > 4 else sys.argv[3]
years = (sys.argv[5] if len(sys.argv) > 5 else '2026,2025,2024,2023,2022,2021').split(',')
os.makedirs(out, exist_ok=True)
T = Transformer.from_crs(3301, 4326, always_xy=True)
TB = Transformer.from_crs(4326, 3301, always_xy=True)
lon, lat = T.transform(E0 + x, N0 - z)
HOST = 'https://fotoladu.maaruum.ee/'


def curl(url):
    for k in range(4):
        p = subprocess.run(['curl', '-s', '-f', '-L', '--max-time', '60', url], capture_output=True)
        if p.returncode == 0 and p.stdout: return p.stdout
    return b''


html = curl(f'{HOST}api.php?B={lat}&L={lon}&azimuthmin=0&azimuthmax=360&div=X').decode('utf8', 'replace')
frames = []
for m in re.finditer(r"pilt\('(\d+)','([^']+)','\d','[^']*','(\d+)',(\d+),[\d.]+,[\d.]+,([\d.,]+?),(\d+),", html):
    c = [float(v) for v in m[5].split(',')]
    if len(c) != 8 or m[2][:4] not in years: continue
    g = [TB.transform(c[i], c[i + 1]) for i in (0, 2, 4, 6)]          # BR, TR, TL, BL on the ground
    fw, fh = int(m[3]), int(m[4])
    px = [(fw, fh), (fw, 0), (0, 0), (0, fh)]
    A = []
    for (X, Y), (u, v) in zip(g, px):
        X -= E0 + x; Y -= N0 - z
        A += [[X, Y, 1, 0, 0, 0, -u * X, -u * Y, -u], [0, 0, 0, X, Y, 1, -v * X, -v * Y, -v]]
    H = np.linalg.svd(np.array(A))[2][-1].reshape(3, 3)
    q = H @ [0, 0, 1]; u, v = q[0] / q[2], q[1] / q[2]
    if not (300 < u < fw - 300 and 300 < v < fh - 300): continue
    bx, by = (g[0][0] + g[3][0]) / 2, (g[0][1] + g[3][1]) / 2
    tx, ty = (g[1][0] + g[2][0]) / 2, (g[1][1] + g[2][1]) / 2
    az = math.degrees(math.atan2(tx - bx, ty - by)) % 360
    depth = math.hypot(tx - bx, ty - by)
    mpp = math.hypot(g[0][0] - g[3][0], g[0][1] - g[3][1]) / fw       # metres a pixel along the near edge
    frames.append(dict(name=m[2], fw=fw, fh=fh, u=u, v=v, az=az, mpp=mpp, depth=depth, nadir=depth < 0.75 * fh * mpp * 1.2))
print(len(frames), 'frames of', years, 'hold the spot')
best = {}
for f in sorted(frames, key=lambda f: f['name'], reverse=True):
    d = 'NESW'[int(((f['az'] + 45) % 360) // 90)]
    # the spot well inside the frame beats one at its edge
    score = min(f['u'], f['fw'] - f['u'], f['v'], f['fh'] - f['v'])
    if d not in best or score > best[d][0] + 800: best[d] = (score, f)
for d, (_, f) in sorted(best.items()):
    r = int(rad / f['mpp'])
    x0, y0, x1, y1 = [int(v) for v in (max(0, f['u'] - r), max(0, f['v'] - r * 1.2), min(f['fw'], f['u'] + r), min(f['fh'], f['v'] + r * 0.8))]
    lvl = math.ceil(math.log2(max(f['fw'], f['fh'])))
    im = Image.new('RGB', (x1 - x0, y1 - y0))
    jobs = [(c, rr) for c in range(x0 // 256, (x1 - 1) // 256 + 1) for rr in range(y0 // 256, (y1 - 1) // 256 + 1)]

    def tile(j):
        b = curl(f"{HOST}read_tiles.php?{f['name']}/{lvl}/{j[0]}_{j[1]}.jpg")
        return j, (Image.open(io.BytesIO(b)).convert('RGB') if b else None)
    with ThreadPoolExecutor(8) as ex:
        for (c, rr), t in ex.map(tile, jobs):
            if t: im.paste(t, (c * 256 - x0, rr * 256 - y0))
    p = f"{out}/{d}_{f['name']}.jpg"
    im.save(p, quality=88)
    print(d, f['name'], im.size, 'az %.0f' % f['az'], 'm/px %.3f' % f['mpp'], p)
