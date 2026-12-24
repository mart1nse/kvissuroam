"""The ground picture of the kart track's square (tools/hel/vantaa/README.md).

The map's own picture there is the Helsinki region's flight of June 2023: a dry summer, the verges straw yellow, the sheds' and
masts' shadows black across the grass, the tyre walls a dark line. The track stands as in September 2026 in the game, green after rain. Here
the square 1_-12 is laid again from that flight at sixteen tiles a square, 0.16 m a pixel, and on it:
 - the grass green again with yellow and thin stretches in it; what is thin and what is thick is the flight's, and so are its tufts;
 - a narrow pale worn verge along the course, as in the video of September 2026 (the flight's is three metres of straw);
 - no shadows and no walls: the game has its own sun and the walls stand there themselves;
 - gravel and rock as the flight has them, a little warmer.
The tarmac's look is the game's own (src/world/hel/vantaa.js paints it by its real outlines).
Writes public/data/hel/ortho/1_-12_*.jpg and .ktx2 (BASISU=/path/to/basisu; `none` the JPGs alone), and 4 tiles a side in meta.json.
Tiles south of N 6690000 are cut from the map's own picture.

  python3 tools/hel/vantaa/paint.py [look.jpg]        (with a name: only the picture, to look at)
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

from common import E0, HERE, N1, NEAR, ROOT, VK
from ground import bare, course, mask, surfaces  # noqa: F401

HEL = f'{ROOT}/public/data/hel'
X0, X1, B0, B1 = -160.0, 480.0, 0.0, 480.0      # the picture: local metres
R = 640 / 4096
SH = (int((B1 - B0) / R), int((X1 - X0) / R))
rng = np.random.default_rng(2026)
step = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
col = lambda *c: np.float32(c)


def noise(cell, octaves=3):
    """smooth noise about 0, -1 to 1, its broadest lumps `cell` metres"""
    out, amp, c = np.zeros(SH, 'float32'), 1.0, cell / R
    for _ in range(octaves):
        g = rng.random((max(2, int(SH[0] / c) + 2), max(2, int(SH[1] / c) + 2)), 'float32') * 2 - 1
        out += amp * cv2.resize(g, SH[::-1], interpolation=cv2.INTER_CUBIC)
        amp, c = amp * 0.5, max(1, c / 2)
    return out / 1.4


def blur(a, m):
    """a blur of m metres, a wide one worked at a quarter of the size"""
    s = m / R
    if s < 5:
        return cv2.GaussianBlur(a.astype('float32'), (0, 0), s)
    q = cv2.resize(a.astype('float32'), None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(q, (0, 0), s / 4), SH[::-1], interpolation=cv2.INTER_LINEAR)


def flight():
    """the flight of 2023 over the picture's box, the fine photo round the track let into the wide one"""
    e, n = np.meshgrid(X0 + (np.arange(SH[1]) + 0.5) * R, B1 - (np.arange(SH[0]) + 0.5) * R)
    out = None
    for name, box, px in ((f'{VK}/w23hd.jpg', (E0, N1), 0.2), (f'{VK}/k23hd.jpg', (NEAR[0], NEAR[3]), 0.05)):
        im = cv2.imread(name)
        if px < R / 2:
            im, px = cv2.resize(im, None, fx=1 / 3, fy=1 / 3, interpolation=cv2.INTER_AREA), px * 3
        p = cv2.remap(im, ((e - box[0]) / px - 0.5).astype('float32'), ((box[1] - n) / px - 0.5).astype('float32'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[:, :, ::-1].astype('float32')
        if out is None:
            out = p
        else:
            w = np.minimum(np.minimum(e - NEAR[0], NEAR[1] - e), np.minimum(n - NEAR[2], NEAR[3] - n))
            w = np.clip(w / 4, 0, 1)[..., None].astype('float32')
            out += (p - out) * w
    return out


def cut(m, px):
    """a mask of the whole box (row 0 the northmost) on the picture"""
    r, c = int((N1 - B1) / px), int((X0 - E0) / px)
    a = m[r:r + int((B1 - B0) / px), c:c + int((X1 - X0) / px)].astype('float32')
    return cv2.resize(a, SH[::-1], interpolation=cv2.INTER_LINEAR)


def past():
    """metres past the course's edges at each pixel (under 0 on it), 99 far off"""
    _, L, Rr = course()
    M, w = (L + Rr) / 2, np.hypot(*(L - Rr).T)
    k = 4
    e, n = np.meshgrid(X0 + (np.arange(SH[1] // k) + 0.5) * R * k, B1 - (np.arange(SH[0] // k) + 0.5) * R * k)
    d, i = cKDTree(M).query(np.stack([e.ravel(), n.ravel()], 1), distance_upper_bound=16)
    ok = np.isfinite(d)
    out = np.full(d.shape, 99.0, 'float32')
    out[ok] = d[ok] - w[i[ok]] / 2
    return cv2.resize(out.reshape(e.shape), SH[::-1], interpolation=cv2.INTER_LINEAR)


def main():
    p = flight()
    y = p @ col(0.2126, 0.7152, 0.0722)
    hi, lo = p.max(-1), p.min(-1)
    warm = (p[..., 0] - p[..., 2]) / np.maximum(y, 24)                                   # straw 0.3 and over, gravel and tarmac under 0.12
    green = (p[..., 1] - (p[..., 0] + p[..., 2]) / 2) / np.maximum(y, 24)
    dark = 1 - step(64, 100, blur(y, 0.35))                                              # shadows, tyres, black film
    lit = 1 - dark
    s, ours, _ = surfaces(0.5)
    hard, grav = cut(s == 1, 0.5), cut(s == 2, 0.5)
    G = json.load(open(f'{HERE}/ground.json'))
    past_ = past()
    P = course()[0]
    near = ((past_ < 9) | (cut(mask([P], 0.5), 0.5) > 0.5)).astype('float32')                # the mown ground: inside the course's ring and some 9 m round it
    site = np.clip(blur(near * cut(mask([G['site']], 0.5), 0.5), 1.8) * 1.4 - 0.2, 0, 1)
    # crowns: dark, green and rough; they stay as they are
    rough = blur(np.abs(y - blur(y, 0.6)), 1.6)
    wood = step(0.2, 0.4, blur(((y < 104) & (green > 0.0)).astype('float32') * step(4, 8, rough), 3.5)) * (1 - 0.95 * site)
    share = np.maximum(blur(lit, 3.5), 0.03)
    thin = blur(step(0.24, 0.08, warm) * lit * (1 - np.clip(hard + grav, 0, 1)), 2.0) / np.maximum(blur(lit * (1 - np.clip(hard + grav, 0, 1)), 2.0), 0.05)      # bare, pale ground between the grass
    thin = np.clip(thin, 0, 1)
    pale = np.clip(blur(y * lit, 1.2) / np.maximum(blur(lit, 1.2), 0.05), 60, 230)
    a, b, c, f = noise(24), noise(6), noise(1.3, 2), noise(0.35, 1)
    dry = np.clip(0.26 + 0.42 * a + 0.36 * b + 0.18 * c, 0, 1)[..., None]
    lush = np.clip(0.4 + 0.5 * noise(17) - 0.35 * b, 0, 1)[..., None]
    grass = col(116, 132, 70) * (1 - lush) + col(92, 114, 58) * lush
    grass = grass + (col(166, 158, 96) - grass) * dry * 0.8
    tuft = np.clip(blur(y, 0.2) / np.maximum(blur(y, 1.4), 20), 0.74, 1.28)
    grass = grass * (0.45 + 0.55 * (tuft * lit + dark))[..., None] * (1 + 0.07 * c + 0.05 * f)[..., None]
    earth = col(182, 172, 146) * (0.72 + 0.28 * pale / 175)[..., None] * (1 + 0.08 * b + 0.06 * c + 0.05 * f)[..., None]
    # where the flight has it bare the grass is thin and yellow today; worn to the earth only along the tarmac's very edge, in places
    grass = grass + (col(170, 160, 94) * (tuft * 0.5 + 0.5)[..., None] - grass) * (step(0.4, 0.9, thin + 0.25 * b) * 0.5)[..., None]
    verge = (1 - step(0.1, 1.0, past_ + 0.7 * b + 0.4 * a + 0.35 * c)) * 0.7
    wear = np.clip(np.maximum(verge, step(0.75, 1.15, thin + 0.3 * b) * 0.6), 0, 1)
    turf = grass + (earth - grass) * wear[..., None]
    stone = (rng.random(SH, 'float32') < 0.014 * wear)
    turf[stone] = turf[stone] * 0.45 + col(214, 206, 184) * 0.55
    soft = (1 - np.clip(hard, 0, 1)) * (1 - wood)
    # gravel and rock: the flight's, its shadows lifted, warmer
    bright = y + (np.maximum(y, blur(y * lit, 3) / share * 0.86) - y) * dark
    tint = blur(p[..., 0] * lit, 3) / share, blur(p[..., 1] * lit, 3) / share, blur(p[..., 2] * lit, 3) / share
    p2 = p + (np.stack(tint, -1) * 0.86 - p) * dark[..., None]
    rock = p2 * (bright / np.maximum(p2 @ col(0.2126, 0.7152, 0.0722), 12))[..., None] * col(1.03, 1.0, 0.94)
    keep = p * col(1.02, 1.0, 0.96)
    # past the site the straw is only half as green, and what is no grass stays
    open_ = step(0.13, 0.24, blur(np.maximum(warm, green * 3) * lit, 0.8) / np.maximum(blur(lit, 0.8), 0.05))
    out = keep + (keep * 0.45 + grass * 0.55 - keep) * (open_ * (1 - wood) * (1 - site))[..., None]
    out = out + (turf - out) * (soft * site)[..., None]
    out = out + (rock - out) * (step(0.3, 0.7, blur(grav, 0.7) + 0.25 * c + 0.12 * b) * (1 - np.clip(hard, 0, 1)) * site)[..., None]
    pic = np.clip(out, 0, 255).astype('uint8')
    if len(sys.argv) > 1:
        cv2.imwrite(sys.argv[1], pic[:, :, ::-1], [1, 90])
        return
    files, old = [], {}
    meta = json.load(open(f'{HEL}/meta.json'))
    mine = next(q for q in meta['sector']['list'] if q[0] == 1 and q[1] == -12)
    k = mine[2]
    if k != 4:                                                                           # (the row south of the photo: the map's own picture, cut finer)
        for tx in range(4):
            im = cv2.imread(f'{HEL}/ortho/1_-12_{tx * k // 4}_{k - 1}.jpg')
            w = im.shape[0] * k // 4
            x, z = tx % (4 // k) * w, (3 % (4 // k)) * w
            old[tx] = cv2.resize(im[z:z + w, x:x + w], (min(1024, w * 2),) * 2, interpolation=cv2.INTER_CUBIC)
    for tz in range(3):
        for tx in range(4):
            files.append(f'{HEL}/ortho/1_-12_{tx}_{tz}.jpg')
            cv2.imwrite(files[-1], pic[tz * 1024:tz * 1024 + 1024, tx * 1024:tx * 1024 + 1024, ::-1], [1, 84])
    for tx, im in old.items():
        files.append(f'{HEL}/ortho/1_-12_{tx}_3.jpg')
        cv2.imwrite(files[-1], im, [1, 84])
    if k != 4:
        text = open(f'{HEL}/meta.json').read()
        mine[2] = 4
        json.dump(meta, open(f'{HEL}/meta.json', 'w'), separators=(',', ':') if ', ' not in text[:200] else (', ', ': '))
    basisu = os.environ.get('BASISU', 'basisu')
    if basisu == 'none':
        return print('the JPGs alone, to look at with ?ktx2=0')
    with ThreadPoolExecutor(4) as t:
        list(t.map(lambda f: subprocess.run([basisu, '-ktx2', '-mipmap', '-y_flip', '-q', '255', '-comp_level', '2', f, '-output_file', f[:-4] + '.ktx2'],
                                            check=True, stdout=subprocess.DEVNULL), files))
    print(len(files), 'tiles', round(sum(os.path.getsize(f) + os.path.getsize(f[:-4] + '.ktx2') for f in files) / 1e6, 1), 'MB')


if __name__ == '__main__':
    main()
