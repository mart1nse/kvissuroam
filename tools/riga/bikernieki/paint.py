"""The ground picture round the Biķernieki track (tools/riga/bikernieki/README.md, step 6).

The air photo there (LGIA's, CC0, a quarter of a metre a pixel, a morning in May) is crowns and black shadows for nine tenths of it: laid on
the ground under trees that stand there themselves it is a dark carpet. So it is only a guide here to what lies where, and the picture is made
anew at 0.31 m a pixel, four tiles a square:
 - 100 m outside the lap's box (CALM_BOX in src/world/terrain.js: inside it the game takes the picture as it is) the city's own tiles stay;
 - under the pines (the laser's plants over 3 m) a floor of moss, needles and bilberry in stretches, lighter where the crowns stand open;
 - open ground by its colour in the photo where the sun fell on it: grass, dry grass, sand and trodden earth, paving; what a shadow hides is
   filled from the lit ground nearest to it;
 - the verge from the white line or a kerb's back to the first wall or fence: a mown lawn, as both videos have it nearly everywhere (`verge`);
 - on it what the survey says lies there (areas of the plan: gravel, sand, earth, mown grass, last year's leaves), its edges frayed.
The ground's program lays stones and crumbs where the picture is bare (FIN_EARTH in src/world/terrain.js) and its litter in the woods.
Writes public/data/riga/ortho/<sx>_<sz>_<i>_<j>.jpg for the five squares, 2 tiles a side for them in meta.json, and
public/data/riga/bikernieki-grass.jpg, what colour the tall grass takes. Then the packed pictures (tools/bake/ortho-ktx2.mjs).
Run after every bake of these squares, after ground.py.

  python3 tools/riga/bikernieki/paint.py heights.npz rgb.tif [look.jpg]          (with a name: only a picture to look at)
"""
import json
import os
import sys

import numpy as np
import rasterio
from PIL import Image, ImageDraw
from rasterio.windows import Window
from scipy import ndimage as ndi

import frame as F

PLAN = f'{F.ROOT}/src/world/riga/bikernieki-plan.json'
TIF_X, TIF_Z = 6500.0, -3000.0                                           # the north-west corner of the photo's four sheets in game metres
X0, Z0, X1, Z1 = 6880.0, -2720.0, 8160.0, -800.0                         # the squares 12 and 13 by -3 to -1
BOX = (7609, -1751, 455, 735)                                              # the lap's box, its middle and half its sides (townfine.js)
R, K = 0.3125, 2                                                          # m a pixel; what lies where is worked out at twice that
W, H = int((X1 - X0) / R), int((Z1 - Z0) / R)
w, h, r = W // K, H // K, R * K
rng = np.random.default_rng(1966)
step = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
col = lambda *c: np.float32(c)
big = lambda a, s=(W, H): np.asarray(Image.fromarray(a.astype('float32')).resize(s, Image.BILINEAR))


def noise(cell, octaves=3, s=(w, h), px=r):
    """smooth noise about 0, -1 to 1, its broadest lumps `cell` metres"""
    out, amp, c = np.zeros(s[::-1], 'float32'), 1.0, cell / px
    for _ in range(octaves):
        g = rng.random((max(2, int(s[1] / c) + 2), max(2, int(s[0] / c) + 2)), 'float32') * 2 - 1
        out += amp * np.asarray(Image.fromarray(g).resize(s, Image.BICUBIC))
        amp, c = amp * 0.5, max(1, c / 2)
    return out / 1.4


def blur(a, m):
    """a blur of m metres, a wide one worked on a smaller picture"""
    k = max(1, int(m / r / 2.5))
    if k == 1:
        return ndi.gaussian_filter(a.astype('float32'), m / r)
    q = np.asarray(Image.fromarray(a.astype('float32')).resize((w // k, h // k), Image.BOX))
    return np.asarray(Image.fromarray(ndi.gaussian_filter(q, m / r / k)).resize((w, h), Image.BILINEAR))


def spread(v, ok, scales):
    """v where it is known, elsewhere from what is known nearest to it"""
    out = None
    for m in scales[::-1]:
        g = blur(ok, m)
        q = np.stack([blur(v[..., k] * ok, m) for k in range(v.shape[-1])], -1) / np.maximum(g, 1e-5)[..., None]
        if out is None:
            out = q
            continue
        t = step(0.1, 0.5, g)[..., None]
        out = out + (q - out) * t
    return out


def rast(rings, holes=()):
    im = Image.new('L', (w * 2, h * 2))
    d = ImageDraw.Draw(im)
    for ps, v in [(p, 255) for p in rings] + [(p, 0) for p in holes]:
        d.polygon([((x - X0) / r * 2 - 0.5, (z - Z0) / r * 2 - 0.5) for x, z in ps], fill=v)
    return np.asarray(im.resize((w, h), Image.BOX)).astype('float32') / 255


def past(mask):
    """metres past a mask's edge, under 0 inside it"""
    m = mask > 0.5
    if not m.any():
        return np.full(m.shape, 99.0, 'float32')
    return ((ndi.distance_transform_edt(~m) - ndi.distance_transform_edt(m)) * r).astype('float32')


def lap():
    """at each pixel within 60 m of the lap: metres past its nearer border (99 elsewhere), the side, metres along it"""
    q = 4
    gx, gz = np.meshgrid(X0 + (np.arange(w // q) + 0.5) * r * q, Z0 + (np.arange(h // q) + 0.5) * r * q)
    m, _, out = F.of(gx, gz, 60.0)
    out = np.where(np.isfinite(out), out, 99.0).astype('float32')
    ring = rast([F.L], []), rast([F.R], [])
    a, b = sorted(ring, key=lambda v: v.sum())
    on = np.clip(b - a, 0, 1)
    near = past(on)
    return np.where(near < 14, near, big(out, (w, h))), on


def verge(P):
    """how much of a pixel is the mown verge: from the border to the foot of the first wall, fence or rail within 16 m of it, 4 to 5 m where none stands"""
    n = int(F.LEN)
    near = {-1: np.full(n, 99.0), 1: np.full(n, 99.0)}
    for row in P['runs']:
        if row[0] in ('edging',):
            continue
        s, line = row[1], np.array(row[2], float).reshape(-1, 2)
        if len(row) > 4 and row[4]:                                # (laid on the map itself, as a wall that gives is)
            m, q, _ = F.of(line[:, 0], line[:, 1], 24.0)
            line = np.c_[m, q]
        for (m0, q0), (m1, q1) in zip(line, line[1:]):
            t = np.linspace(0, 1, max(2, int(abs(m1 - m0) * 2)))
            m = (m0 + (m1 - m0) * t) % F.LEN
            d = (q0 + (q1 - q0) * t) * s - np.interp(m, np.arange(F.N + 1) * F.STEP, np.r_[F.W, F.W[:1]]) / 2
            ok = (d > 0.8) & (d < 16)
            np.minimum.at(near[s], np.floor(m).astype(int)[ok] % n, d[ok])
    gx, gz = np.meshgrid(X0 + (np.arange(w) + 0.5) * r, Z0 + (np.arange(h) + 0.5) * r)
    pick = np.abs(gx - BOX[0]) < BOX[2] + 40
    k = np.zeros((h, w), 'float32')
    for b in range(0, h, 256):                                              # (a strip at a time)
        m, q, out = F.of(gx[b:b + 256], gz[b:b + 256], 26.0)
        i = np.floor(np.where(np.isfinite(out), m, 0)).astype(int) % n
        to = np.where(q > 0, near[1][i], near[-1][i])
        wall = to < 20
        edge = np.where(wall, to + 0.15, 4.6)
        soft = np.where(wall, 0.35, 1.6)
        d = np.where(np.isfinite(out), out, 99.0)
        k[b:b + 256] = (1 - step(-0.5, 0.5, (d - edge) / soft)) * pick[b:b + 256]
    return k


def main():
    heights, tif = sys.argv[1:3]
    look = sys.argv[3] if len(sys.argv) > 3 else None
    P = json.load(open(PLAN))
    # ---- the photo and the laser's plants on the working grid
    with rasterio.open(tif) as f:
        a = f.read([1, 2, 3], window=Window((X0 - TIF_X) * 4, (Z0 - TIF_Z) * 4, (X1 - X0) * 4, (Z1 - Z0) * 4), out_shape=(3, h, w), resampling=rasterio.enums.Resampling.average)
    p = np.moveaxis(a, 0, 2).astype('float32')
    g = np.load(heights)
    st, gx0, gz0 = float(g['step']), float(g['x0']), float(g['z0'])
    tall = (g['veg'] - g['h']).astype('float32')
    jj, ii = np.clip(((Z0 + (np.arange(h) + 0.5) * r - gz0) / st).astype(int), 0, tall.shape[0] - 1), np.clip(((X0 + (np.arange(w) + 0.5) * r - gx0) / st).astype(int), 0, tall.shape[1] - 1)
    crown = ndi.maximum_filter(tall, 3)[np.ix_(jj, ii)] > 3.0
    y = p @ col(0.2126, 0.7152, 0.0722)
    warm = (p[..., 0] - p[..., 2]) / np.maximum(y, 24)
    green = (p[..., 1] - (p[..., 0] + p[..., 2]) / 2) / np.maximum(y, 24)
    out_, on = lap()
    A, B, C, D = noise(38), noise(11), noise(3.2, 2), noise(90, 2)
    # ---- what is what: lit and off the crowns only
    lit = (y > 78) & ~ndi.binary_dilation(crown, iterations=2) & (on < 0.1)
    hard = lit & (np.abs(warm) < 0.13) & (green < 0.05) & (y > 105)                                # paving, roofs, cars
    bare = lit & ~hard & (warm > 0.13) & (green < 0.075)
    turf = lit & ~hard & ~bare
    print('lit %.3f hard %.3f bare %.3f turf %.3f crowns %.3f' % tuple(v.mean() for v in (lit, hard, bare, turf, crown)))
    known = np.maximum(blur(lit, 2.5), 1e-3)
    k_hard, k_bare = blur(hard, 1.2) / np.maximum(blur(lit, 1.2), 0.02), blur(bare, 1.5) / np.maximum(blur(lit, 1.5), 0.02)
    k_hard, k_bare = step(0.35, 0.65, k_hard) * step(0.0, 0.12, known), step(0.3, 0.7, k_bare + 0.12 * C) * step(0.0, 0.12, known)
    # (beside the lap only what the survey has is paved: the white line, a wall's top and pale leaves read as paving in the photo)
    k_hard = k_hard * np.maximum(step(10, 14, out_), step(0.2, 0.6, rast(P['areas'].get('paved') or [])))
    wood = step(0.3, 0.62, blur(ndi.binary_closing(crown, iterations=3), 3.0) + 0.1 * B) * (1 - step(0.5, 0.9, k_hard))
    # ---- grass: how green and how dry from the photo, its colours the game's
    gl = blur(green * turf, 5) / np.maximum(blur(turf, 5), 0.02)
    yl = blur(y * turf, 5) / np.maximum(blur(turf, 5), 0.02)
    dry = np.clip(0.34 + 0.34 * A + 0.3 * B + 0.12 * C - 2.2 * np.clip(gl - 0.09, -0.1, 0.2) * step(0.02, 0.15, blur(turf, 5)), 0, 1)[..., None]
    lush = np.clip(0.42 + 0.5 * D - 0.35 * B, 0, 1)[..., None]
    grass = col(112, 134, 62) * (1 - lush) + col(86, 116, 46) * lush
    grass = grass + (col(158, 154, 90) - grass) * dry
    # ---- the pines' floor: moss, needles, bilberry
    open_ = np.clip(1 - blur(crown, 5), 0, 1)
    moss, need, bil = step(-0.6, 0.7, B + 0.5 * C - 0.2 * D), step(-0.1, 1.0, 0.5 * A + 0.7 * B - 0.4 * C), step(0.0, 0.9, D * 0.6 - 0.5 * B + 0.4 * C)
    floor = col(118, 120, 62) * (1 - moss)[..., None] + col(98, 116, 52) * moss[..., None]
    floor = floor + (col(140, 124, 72) - floor) * (0.75 * need)[..., None]
    floor = floor + (col(80, 100, 46) - floor) * (0.6 * bil * (1 - need))[..., None]
    floor = floor * (0.9 + 0.22 * open_ + 0.05 * A)[..., None]
    # ---- bare ground: the photo's own sand, a touch warmer; soil where it is dark
    sand = spread(p, bare, [1.0, 3.0, 12.0])
    ys = np.maximum(sand @ col(0.2126, 0.7152, 0.0722), 40)
    s_ = step(105, 165, ys)[..., None]
    sand = (col(134, 111, 78) * (1 - s_) + col(196, 171, 127) * s_) * np.clip(ys[..., None] / (col(134, 111, 78) * (1 - s_) + col(196, 171, 127) * s_) @ col(0.2126, 0.7152, 0.0722)[:, None], 0.85, 1.12)
    stone = spread(p, hard, [0.8, 3.0, 12.0]) * col(1.02, 1.0, 0.95)
    # ---- laid together: grass, the bare and the paved, the wood
    out = grass + (sand - grass) * (k_bare * (1 - wood))[..., None]
    out = out + (floor - out) * wood[..., None]
    out = out + (stone - out) * (k_hard * (1 - wood))[..., None]
    # ---- the mown verge to the walls' foot: greener than any moss (the ground's program knows a lawn by that, feLawn in src/world/terrain.js),
    # paler and a little yellower in stretches, some yellow leaves blown on it
    lawn = col(100, 148, 52) + (col(118, 156, 62) - col(100, 148, 52)) * np.clip(0.5 + 0.5 * A + 0.35 * C, 0, 1)[..., None]
    lawn = lawn * (0.96 + 0.09 * B + 0.05 * C)[..., None]
    leaf = (rng.random((h, w)) < 0.012 + 0.02 * np.clip(B, 0, 1)).astype('float32')
    lawn = lawn + (col(176, 150, 62) - lawn) * (0.55 * leaf)[..., None]
    out = out + (lawn - out) * (verge(P) * (1 - step(0.05, 0.4, rast(P['areas'].get('paved') or []))))[..., None]
    # ---- and what the survey has there
    beside = {'mown': (None, 0.35), 'leaves': (col(150, 122, 62), 0.9), 'earth': (col(141, 126, 96), 0.7), 'dust': (col(170, 164, 136), 0.6), 'sand': (col(196, 170, 125), 0.6), 'gravel': (col(216, 210, 190), 0.3)}
    for kind, (c, fray) in beside.items():
        rings = P['areas'].get(kind) or []
        if not rings:
            continue
        e = past(rast(rings)) + fray * (0.8 * C + 0.7 * B)
        k = 1 - step(-0.35, 0.55, e)
        t = lawn if c is None else c * (1 + 0.1 * B + 0.07 * C)[..., None]
        if kind in ('leaves', 'earth', 'dust'):                                                            # (grass comes through in tufts)
            k = k * (1 - 0.55 * step(0.25, 0.8, B - 0.6 * C))
        out = out + (t - out) * k[..., None]
    rim = (1 - step(0.05, 0.5, out_ + 0.3 * B + 0.25 * C)) * step(-0.2, 0.5, A + 0.6 * C)
    out = out + (col(150, 138, 100) - out) * (0.5 * rim)[..., None]
    # (under the lap itself the colour of its tarmac, so no green shows at its edges from afar)
    out = out + (col(128, 125, 122) - out) * step(0.3, 0.8, on)[..., None]
    if look:
        Image.fromarray(np.clip(out, 0, 255).astype('uint8')).save(look, quality=88)
    if look:
        return
    blades(out, on, k_hard)
    # ---- away from the lap the city's own picture, as it lies there now
    gx, gz = np.meshgrid(X0 + (np.arange(w) + 0.5) * r, Z0 + (np.arange(h) + 0.5) * r)
    ours = 1 - step(40, 100, np.hypot(np.maximum(np.abs(gx - BOX[0]) - BOX[2], 0), np.maximum(np.abs(gz - BOX[1]) - BOX[3], 0)))
    meta = json.load(open(f'{F.RIGA}/meta.json'))
    F_ORTHO = f'{F.RIGA}/ortho'
    was = {}
    for sx, sz, n, *_ in meta['sector']['list']:
        if f'{sx}_{sz}' in F.SQUARES:
            im = Image.new('RGB', (2048, 2048))
            for i in range(n):
                for j in range(n):
                    im.paste(Image.open(f'{F_ORTHO}/{sx}_{sz}_{i}_{j}.jpg').convert('RGB').resize((2048 // n, 2048 // n), Image.LANCZOS), (i * 2048 // n, j * 2048 // n))
            was[sx, sz] = im
    # ---- the tiles, with the small unevenness of tufts, twigs and grains
    fine = noise(1.0, 2, (W, H), R) * 0.075 + noise(0.4, 1, (W, H), R) * 0.06
    t = 1024
    for q in meta['sector']['list']:
        sx, sz = q[0], q[1]
        if f'{sx}_{sz}' not in F.SQUARES:
            continue
        for old in os.listdir(F_ORTHO):
            if old.startswith(f'{sx}_{sz}_') and old.endswith('.jpg'):
                os.remove(f'{F_ORTHO}/{old}')
        for i in range(2):
            for j in range(2):
                a, b = (sx - 12) * 2 + i, (sz + 3) * 2 + j
                big_ = np.stack([np.asarray(Image.fromarray(out[..., k]).resize((t, t), Image.BICUBIC, box=(a * t / K, b * t / K, (a + 1) * t / K, (b + 1) * t / K))) for k in range(3)], -1)
                big_ = big_ * (1 + fine[b * t:(b + 1) * t, a * t:(a + 1) * t])[..., None]
                k = np.asarray(Image.fromarray(ours).resize((t, t), Image.BILINEAR, box=(a * t / K, b * t / K, (a + 1) * t / K, (b + 1) * t / K)))[..., None]
                big_ = big_ * k + np.asarray(was[sx, sz].crop((i * t, j * t, i * t + t, j * t + t)), 'float32') * (1 - k)
                Image.fromarray(np.clip(big_, 0, 255).astype('uint8')).save(f'{F_ORTHO}/{sx}_{sz}_{i}_{j}.jpg', quality=84)
        q[2] = 2
    json.dump(meta, open(f'{F.RIGA}/meta.json', 'w'), separators=(',', ':'))
    print('tiles written; now BASISU=... node tools/bake/ortho-ktx2.mjs public/data/riga/ortho')


def blades(out, on, hard):
    """what colour the blades take, two metres a pixel over the lap's box (BOX in src/world/riga/biktrack.js): the ground's where it is
    green, elsewhere from the green nearest to it"""
    g = (out[..., 1] - (out[..., 0] + out[..., 2]) / 2) / np.maximum(out.mean(-1), 24)
    c = spread(out, ((g > 0.13) & (on < 0.05) & (hard < 0.2)).astype('float32'), [1.5, 5.0, 20.0, 60.0])
    x0, z0 = F.M.min(0) - 60
    x1, z1 = F.M.max(0) + 60
    s = int(np.ceil((x1 - x0) / 2)), int(np.ceil((z1 - z0) / 2))
    at = (x0 - X0) / r, (z0 - Z0) / r
    pic = np.stack([ndi.map_coordinates(c[..., k], np.meshgrid(at[1] + (np.arange(s[1]) + 0.5) * 2 / r - 0.5, at[0] + (np.arange(s[0]) + 0.5) * 2 / r - 0.5, indexing='ij'), order=1, mode='nearest') for k in range(3)], -1)
    Image.fromarray(np.clip(pic, 0, 255).astype('uint8')).save(f'{F.RIGA}/bikernieki-grass.jpg', quality=82)


if __name__ == '__main__':
    main()
