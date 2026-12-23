#!/usr/bin/env python3
"""The attached town's ground photos: tiles for its map squares, the working mosaic and the far ground's picture.

  ATTACH=rongu CITY=tartu python3 tools/attach/ortho.py public/data public/data/rongu SRC_DIR

- Each square's tiles are asked from the Land Board's photo of ONE summer flight (`photo` in the town's json; the board's
  own newest picture was made of three flights there, spring brown beside summer green), the town's from its real place, the
  highway's from its own, in the colours of the city's tiles (measured where the city has both, `like`).
- Along the join the two photos run into one another over 40 m each side, and along the old map's edge the flight runs into
  the city's own photo, so no tile stands beside another with a cut between them.
- No stamp: the server writes its name on every reply at fixed places. Each tile is asked twice, the second time 100 px to the
  side and 40 px up, and the second's pixels stand in the first's stamps.
Then `python3 tools/bake/overview-small.py` and `node tools/bake/ortho-ktx2.mjs` for both folders.
"""
import io
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'bake'))
sys.path.insert(0, HERE)
from config import *  # noqa
import town  # noqa

CITY_DIR, OWN_DIR, SRC = sys.argv[1:4]
T = town.load()
OUT, OWN = f'{CITY_DIR}/ortho', f'{OWN_DIR}/ortho'
KEEP = f'{SRC}/photo'
for d in (OUT, OWN, KEEP):
    os.makedirs(d, exist_ok=True)
BOARD = 'https://kaart.maaamet.ee/wms/fotokaart?layers=EESTIFOTO'
FLIGHT = 'https://kaart.maaamet.ee/wms/ajalooline?layers=' + T['photo'] if T['photo'] else BOARD      # (none: the board's own newest, untouched)
JX, JB = T['join']['x'], 40.0


def ask(base, e0, n0, x0, z0, m, w, h):
    url = (f'{base}&service=WMS&version=1.1.1&request=GetMap&styles=&srs=EPSG:3301&format=image/png'
           f'&bbox={e0 + x0},{n0 - z0 - h * m},{e0 + x0 + w * m},{n0 - z0}&width={w}&height={h}')
    for k in range(6):
        p = subprocess.run(['curl', '-s', '-f', '--max-time', '120', url], capture_output=True)
        if p.returncode == 0 and p.stdout:
            try:
                return np.asarray(Image.open(io.BytesIO(p.stdout)).convert('RGB'))
            except Exception:  # noqa
                pass
        time.sleep(1 + 3 * k)
    raise SystemExit('no reply: ' + url)


def photo(base, frame, x0, z0, size, px):
    """A square of the photo without the server's stamps. frame: 'town' or 'city', whose real place it is asked from."""
    e0, n0 = (T['E0'], T['N0']) if frame == 'town' else (E0, N0)
    m = size / px
    a = ask(base, e0, n0, x0, z0, m, px, px).copy()
    b = ask(base, e0, n0, x0 - 100 * m, z0 - 40 * m, m, px + 100, px + 80)
    boxes = [(48, px - 18, 109, 13)] + [(48 + 400 * i, 96 + 400 * j, 106, 10) for j in range(4) for i in (j, j + 1) if 48 + 400 * i < px and 96 + 400 * j < px]
    for lx, ly, lw, lh in boxes:
        y0, y1, xa, xb = max(0, ly - 5), min(px, ly + lh + 5), lx - 5, min(px, lx + lw + 5)
        a[y0:y1, xa:xb] = b[y0 + 40:y1 + 40, xa + 100:xb + 100]
    return a


def old_tile(sx, sz, x0, z0, size, px):
    """The city's own tile over the same box, whatever its grid (None: no square there)."""
    div = 4 if os.path.exists(f'{OUT}/{sx}_{sz}_3_3.jpg') else 2 if os.path.exists(f'{OUT}/{sx}_{sz}_1_1.jpg') else 1
    t = SECTOR / div
    i, j = int((x0 - (GRID0 + sx * SECTOR)) // t), int((z0 - (GRID0 + sz * SECTOR)) // t)
    p = f'{OUT}/{sx}_{sz}_{i}_{j}.jpg'
    if not os.path.exists(p):
        return None
    im = Image.open(p).convert('RGB')
    k = im.width / t
    u, v = x0 - (GRID0 + sx * SECTOR + i * t), z0 - (GRID0 + sz * SECTOR + j * t)
    return np.asarray(im.resize((px, px), Image.BILINEAR, box=(u * k, v * k, (u + size) * k, (v + size) * k)))


# the flight's colours made the city's: what tarmac, what grows and what lies in deep shade look like in both photos over some of
# the city's streets (`like`: square and quarter), and the one mix of the three channels that takes each to its own, white to white
def colours():
    roads = [r['pts'] for r in json.load(open(f'{CITY_DIR}/vectors.json'))['roads'] if r['w'] >= 5 and r['type'] in ('Tänav', 'Põhimaantee', 'Kõrvalmaantee', 'Tugimaantee')]

    def at(q):
        x0, z0 = GRID0 + q[0] * SECTOR + q[2] * 320, GRID0 + q[1] * SECTOR + q[3] * 320
        a, b = photo(FLIGHT, 'city', x0, z0, 320.0, 512), old_tile(q[0], q[1], x0, z0, 320.0, 512)
        m = Image.new('L', (512, 512))
        for r in roads:
            p = [((c[0] - x0) * 1.6, (c[1] - z0) * 1.6) for c in r]
            if any(-200 < u < 712 and -200 < v < 712 for u, v in p):
                ImageDraw.Draw(m).line(p, fill=255, width=4)
        m = np.asarray(m) > 0
        la, lb = a.astype('float32').sum(2), b.astype('float32').sum(2)
        sat = lambda c: c.max(2).astype(int) - c.min(2)  # noqa
        tar, grown = m & (sat(a) < 40) & (sat(b) < 45), (sat(a) > 40) & (la > np.percentile(la, 40)) & ~m
        return [[np.median(a[k], 0) for k in (tar, grown, la < np.percentile(la, 8))], [np.median(b[k], 0) for k in (tar, grown, lb < np.percentile(lb, 8))]]

    with ThreadPoolExecutor(5) as ex:
        got = np.nanmedian(np.array(list(ex.map(at, T['like']))), 0)
    A, B = np.vstack([got[0], [245, 250, 245]]), np.vstack([got[1], [246, 242, 238]])
    A = np.c_[A, np.full(4, 100.0)]
    near = np.c_[np.eye(3), np.zeros(3)]
    M = np.linalg.solve(A.T @ A + 400 * np.eye(4), A.T @ B + 400 * near.T).T
    print('colours: tarmac, green, shade', got[0].round().tolist(), 'to', got[1].round().tolist(), flush=True)
    return M


MIX = colours() if T['photo'] else None


def toned(a):
    if MIX is None:
        return a.astype('float32')
    return np.clip(a.astype('float32') @ MIX[:, :3].T.astype('float32') + 100 * MIX[:, 3].astype('float32'), 0, 255)


OLD = {tuple(s[:2]) for s in json.load(open(f'{CITY_DIR}/meta.json'))['sector']['list']}
NEW = [tuple(s) for s in T['new']]


def to_old(x, z):
    """How far a point lies from the squares the city has (m)."""
    d = np.full(np.broadcast(x, z).shape, 1e9, 'float32')
    for sx, sz in OLD:
        cx, cz = GRID0 + (sx + .5) * SECTOR, GRID0 + (sz + .5) * SECTOR
        if abs(cx - float(np.mean(x))) > 1500 or abs(cz - float(np.mean(z))) > 1500:
            continue
        d = np.minimum(d, np.hypot(np.maximum(np.abs(x - cx) - 320, 0), np.maximum(np.abs(z - cz) - 320, 0)))
    return d


def carriageways():
    """The two carriageways the highway has in the photo past join.merge, where the map has them drawn together (sources.py): [z at each x], north first."""
    got = {}
    for f in json.load(open(f'{SRC}/ways.json')):
        got.setdefault(f[0], []).extend(f[1])
    return sorted((np.array(sorted(v)) for v in got.values()), key=lambda p: p[:, 1].mean())


MERGE = T['join'].get('merge')
WAYS = carriageways() if MERGE else []


def cleared(a, x0, z0, t, X, Z):
    """The old carriageways taken out of the photo there: the ground beside the northern one stands in their place."""
    if not (x0 < JX and x0 + t > MERGE['x0'] and z0 < WAYS[1][:, 1].max() + 20 and z0 + t > WAYS[0][:, 1].min() - 20):
        return a
    for k, up in ((0, 19.0), (1, 41.0)):
        d = np.abs(Z - np.interp(X, WAYS[k][:, 0], WAYS[k][:, 1])[None, :])
        w = np.clip((9.5 - d) / 2, 0, 1) * np.clip((X - MERGE['x0'] - 20) / 80, 0, 1)[None, :]
        a = a * (1 - w[..., None]) + toned(photo(FLIGHT, 'city', x0, z0 - up, t, TILE_PX)) * w[..., None]
    return a


def tile(job):
    sx, sz, i, j, x0, z0, t = job
    path = f'{OUT}/{sx}_{sz}_{i}_{j}.jpg'
    here = 'town' if town.square_is_town(T, sx, sz) else 'city'
    keep = f'{KEEP}/{sx}_{sz}_{i}_{j}.npy'
    if os.path.exists(keep):
        a = np.load(keep)
    else:
        a = photo(FLIGHT, here, x0, z0, t, TILE_PX)
        np.save(keep, a)
    a = toned(a)
    m = t / TILE_PX
    X = x0 + (np.arange(TILE_PX, dtype='float32') + .5) * m
    Z = (z0 + (np.arange(TILE_PX, dtype='float32') + .5) * m)[:, None]
    if MERGE and here == 'city':
        a = cleared(a, x0, z0, t, X, Z)
    if min(abs(x0 - JX), abs(x0 + t - JX)) < 1 and z0 + t > T['join']['z0'] and z0 < T['join'].get('z1', 1e9):
        b = toned(photo(FLIGHT, 'city' if here == 'town' else 'town', x0, z0, t, TILE_PX))
        w = np.clip(.5 - np.abs(X - JX) / (2 * JB), 0, .5)[None, :, None]
        a = a * (1 - w) + b * w
    if here == 'city' and T['photo']:
        d = to_old(X[None, :], Z)
        if d.min() < 260:
            w = np.clip(1 - d / 260, 0, 1)
            w = (w * w * (3 - 2 * w))[..., None]
            a = a * (1 - w) + photo(BOARD, 'city', x0, z0, t, TILE_PX) * w
    Image.fromarray(np.clip(a + .5, 0, 255).astype('uint8')).save(path, quality=80)
    return path


jobs = []
for sx, sz in NEW:
    div = tile_div(sx, sz)
    t = SECTOR / div
    jobs += [(sx, sz, i, j, GRID0 + sx * SECTOR + i * t, GRID0 + sz * SECTOR + j * t, t) for j in range(div) for i in range(div)]
t0 = time.time()
with ThreadPoolExecutor(6) as ex:
    n = len(list(ex.map(tile, jobs)))
print(n, 'tiles', round(time.time() - t0), 's', flush=True)

# the bake's working mosaic, over the squares it is to make
x0, z0, x1, z1 = detail_rect()
mos = np.zeros((int((z1 - z0) / MOSAIC_RES), int((x1 - x0) / MOSAIC_RES), 3), 'uint8')
px = int(SECTOR / MOSAIC_RES)
for sx, sz in NEW + [tuple(s) for s in T['touched']]:
    r, c = int((GRID0 + sz * SECTOR - z0) / MOSAIC_RES), int((GRID0 + sx * SECTOR - x0) / MOSAIC_RES)
    mos[r:r + px, c:c + px] = old_tile(sx, sz, GRID0 + sx * SECTOR, GRID0 + sz * SECTOR, SECTOR, px) if tile_div(sx, sz) == 1 else np.vstack([np.hstack([
        old_tile(sx, sz, GRID0 + sx * SECTOR + i * 320, GRID0 + sz * SECTOR + j * 320, 320., px // 2) for i in range(2)]) for j in range(2)])
np.save(f'{SRC}/ortho_mosaic.npy', mos)

# the far ground's picture: the city's own where it reaches, the board's photo in the strips the bigger rectangle adds (west, south,
# east), the town's flight on the town's side
old = Image.open(f'{OUT}/overview.jpg').convert('RGB')
om = json.load(open(f'{CITY_DIR}/meta.json'))['coarse']
W, H = OVERVIEW_PX
mx, mz = (CX1 - CX0) / W, (CZ1 - CZ0) / H
ov = np.zeros((H, W, 3), 'float32')


def far(base, frame, xa, za, xb, zb, tone):
    """A box of the far picture (its own pixels) from the server, in pieces, without the stamps."""
    c0, c1, r0, r1 = [int(round(v)) for v in ((xa - CX0) / mx, (xb - CX0) / mx, (za - CZ0) / mz, (zb - CZ0) / mz)]
    e0, n0 = (T['E0'], T['N0']) if frame == 'town' else (E0, N0)
    out = np.zeros((r1 - r0, c1 - c0, 3), 'uint8')
    S = 700
    todo = [(r, c) for r in range(0, r1 - r0, S) for c in range(0, c1 - c0, S)]

    def piece(rc):
        # (asked with a rim all round that is cut off, and the inner stamps from a second reply set over by 100 and 40 px)
        r, c = rc
        h, w = min(S, r1 - r0 - r), min(S, c1 - c0 - c)
        url = lambda dx, dy: f'&bbox={e0 + CX0 + (c0 + c - dx) * mx},{n0 - CZ0 - (r0 + r - dy + h + 160) * mz},{e0 + CX0 + (c0 + c - dx + w + 160) * mx},{n0 - CZ0 - (r0 + r - dy) * mz}&width={w + 160}&height={h + 160}'  # noqa
        im = []
        for dx, dy in ((40, 40), (140, 80)):
            for k in range(6):
                p = subprocess.run(['curl', '-s', '-f', '--max-time', '120', f'{base}&service=WMS&version=1.1.1&request=GetMap&styles=&srs=EPSG:3301&format=image/png' + url(dx, dy)], capture_output=True)
                try:
                    im.append(np.asarray(Image.open(io.BytesIO(p.stdout)).convert('RGB')))
                    break
                except Exception:  # noqa
                    time.sleep(1 + 3 * k)
        a, b = im[0].copy(), im[1]
        for j in range(3):
            for i in (j, j + 1):
                X0, Y0 = 43 + 400 * i, 91 + 400 * j
                X1, Y1 = min(a.shape[1], X0 + 116, b.shape[1] - 100), min(a.shape[0], Y0 + 20, b.shape[0] - 40)
                if X0 < X1 and Y0 < Y1:
                    a[Y0:Y1, X0:X1] = b[Y0 + 40:Y1 + 40, X0 + 100:X1 + 100]
        out[r:r + h, c:c + w] = a[40:40 + h, 40:40 + w]

    with ThreadPoolExecutor(6) as ex:
        list(ex.map(piece, todo))
    q = toned(out) if tone else out.astype('float32')
    ov[r0:r1, c0:c1] = q


for strip in ((CX0, CZ0, om['x0'], CZ1), (om['x0'], om['z1'], CX1, CZ1), (om['x1'], CZ0, CX1, om['z1'])):
    if strip[2] > strip[0] and strip[3] > strip[1]:
        far(BOARD, 'city', *strip, False)
c0, r0 = int(round((om['x0'] - CX0) / mx)), int(round((om['z0'] - CZ0) / mz))
c1, r1 = int(round((om['x1'] - CX0) / mx)), int(round((om['z1'] - CZ0) / mz))
ov[r0:r1, c0:c1] = np.asarray(old.resize((c1 - c0, r1 - r0), Image.LANCZOS))
# (the added strips in the old picture's own tone: the board's photo there against the same photo's old rendering, by their spread)
if T['photo']:
    strip = np.concatenate([ov[:, :c0].reshape(-1, 3)[::37], ov[r1:, c0:].reshape(-1, 3)[::37]])
    rim = np.concatenate([ov[r0:r1, c0:c0 + 300].reshape(-1, 3)[::37], ov[r1 - 300:r1, c0:].reshape(-1, 3)[::37]])
    for part in (np.s_[:, :c0], np.s_[r1:, c0:]):
        for c in range(3):
            k, b = np.polyfit(np.percentile(strip[:, c], np.arange(5, 96, 5)), np.percentile(rim[:, c], np.arange(5, 96, 5)), 1)
            ov[part][..., c] = np.clip(ov[part][..., c] * k + b, 0, 255)
east = T['join'].get('side') == 'east'
far(FLIGHT, 'town', JX if east else CX0, T['join']['z0'], CX1 if east else JX, min(CZ1, T['join'].get('z1', 1e9)), True)
Image.fromarray(np.clip(ov + .5, 0, 255).astype('uint8')).save(f'{OWN}/overview.jpg', quality=84)
print('far picture', W, H, round(time.time() - t0), 's')
