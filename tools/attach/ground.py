"""The attached town's yards, and its ground photo without the flight's shadows and glare (23 Dec 2026, Rõngu).

    CITY=tartu python tools/attach/ground.py GRIDS TOWN.json public/data public/data/<town> [--from DIR] [--dry DIR] [--skip 21_5,21_6]

GRIDS: the laser grids of laser_trees.py. The summer flight at midday has its yards nearly white and black shadows beside every house and
tree; the game took the first for sand and the second for hard ground, so lawns had pale and purple blotches. In the new squares:
- open ground in a shadow takes the colour of the lit ground round it, lawn or yard by which there is more of, with the photo's own
  unevenness; pale ground comes down to a lit yard's brightness; crowns' black gaps are filled the same way.
- what the wheels feel (and the ground's paint): the bake knows the roads and the greyest car parks alone. Yards of concrete are paved,
  sandy ones gravel, bare soil earth, told from the cleared photo; nothing under a crown, a house or water, and no road changes.
The town's far picture takes the same colours. Then `node tools/bake/ortho-ktx2.mjs public/data/ortho public/data/<town>/ortho` and
`python3 tools/bake/overview-small.py public/data/<town>/ortho`. Once only (`ortho.calm` in the town's meta.json): again with --from,
a folder with the tiles as ortho.py wrote them (sec/ as the bake wrote them beside it). --skip: squares somebody has dressed by hand. --photo: the photos alone, and of those only the tiles that look different
from the ones that stand there (the squares' surfaces as they are).
"""
import gzip
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import laser_trees  # noqa: E402

R, RIM = 0.625, 96                                            # m a cell, cells round a square that are read with it
LUM = np.array([0.2126, 0.7152, 0.0722], 'float32')
GRASS, PAVED, GRAVEL, DIRT, WATER = range(5)
WOOD = (np.array([88, 99, 66], 'float32') / 255) ** 2.2
G = lambda a, s: ndimage.gaussian_filter(a, s if a.ndim == 2 else (s, s, 0), mode='nearest', truncate=2.5)  # noqa: E731


def clear(rgb, h, roof, surf):
    """The photo's colours (uint8) to the cleared ones, and where its ground is hard. h: crowns' height, surf: the map's surface."""
    lin = (rgb.astype('float32') / 255) ** 2.2
    L = lin @ LUM + 1e-4
    green = (lin[..., 1] - 0.5 * (lin[..., 0] + lin[..., 2])) / L
    crown, land = h > 1.4, (surf != WATER) & ~roof
    dark = (L < 0.05) | ((L < 0.1) & (lin[..., 2] > lin[..., 1] * 0.96))
    dark = ndimage.binary_closing(dark, iterations=1)
    dark |= ndimage.binary_dilation(dark, iterations=2) & (L < 0.11)      # (its half lit rim)
    lit = land & ~crown & ~ndimage.binary_dilation(dark, iterations=1) & (surf != PAVED)
    lawn, hard = lit & (green > 0.03), lit & (green <= 0.03) & (L > 0.12)       # (greyish and darker: a half lit crown)
    leaf = crown & land & (L > 0.045) & (green > 0.05)
    fill, sure = np.zeros_like(lin), np.zeros(L.shape, 'float32')
    for m, s, w0 in ((lawn, 7, 1.0), (hard, 7, 1.0), (lawn, 28, 0.01), (leaf, 20, 0.002)):
        w = G(m.astype('float32'), s)
        c = G(lin * m[..., None], s) / np.maximum(w, 1e-4)[..., None]
        k = (w * w0) ** 3                                     # (whichever there is more of, not a mud of the two)
        if m is hard:
            k *= np.where(crown, 0.1, 1)                      # (under a tree it is grass before it is paving)
        fill += c * k[..., None]
        sure += k
    fill /= np.maximum(sure, 1e-30)[..., None]
    uneven = np.clip(L / np.maximum(G(L, 2.0), 1e-3), 0.6, 1.5) ** 0.5
    soft = G((dark & land & (surf != PAVED) & (sure > 1e-20)).astype('float32'), 1.0)[..., None]
    out = lin * (1 - soft) + fill * uneven[..., None] * soft
    # (a closed wood has hardly a lit spot of ground to take a colour from, and the few made it blue and grey in blotches: its own floor's
    # green, lighter and darker as the wood is over some 15 m, with a little of the crowns' own unevenness)
    wood = np.clip((np.maximum(G(crown.astype('float32'), 9), G((dark & (surf == GRASS)).astype('float32'), 9) * 1.25) - 0.45) / 0.25, 0, 1) * (land & (surf != PAVED))
    broad = np.clip(G(L, 12) / 0.085, 0.45, 1.9) ** 0.45
    floor = WOOD * (broad * (0.45 + 0.55 * uneven))[..., None]
    wood = G(wood, 1.0)[..., None]
    out = out * (1 - wood) + floor * wood
    L2 = out @ LUM + 1e-4
    g2 = (out[..., 1] - 0.5 * (out[..., 0] + out[..., 2])) / L2
    pale = np.clip(L2 - 0.17, 0, None)
    down = np.where(L2 > 0.17, (0.17 + 0.35 * pale / (1 + 1.2 * pale)) / L2, 1)
    k = np.clip((0.16 - G(g2, 2.5)) / 0.1, 0, 1)              # (over 1.5 m: the photo's colour comes in blocks of that)
    # (and so a yard's last metre and a half before a lawn read as lawn and stayed white: a pale line along every street. What is bright
    # there belongs to the yard beside it)
    k = np.maximum(k, G(ndimage.maximum_filter(k, 7) * np.clip((L2 - 0.19) / 0.05, 0, 1), 0.6))
    k = np.maximum(k, G(np.clip((L2 - 0.3) / 0.12, 0, 0.85), 0.6))         # (no lawn is so bright: a path too narrow for either)
    out *= (1 - k + k * down)[..., None]
    out = np.clip(out, 0, 1)
    return (out ** (1 / 2.2) * 255 + 0.5).astype('uint8'), g2, L2, out


def yards(g2, L2, out, crown, roof, surf):
    """The map's surface with the yards in it (cells of R m)."""
    free = (surf == GRASS) & ~roof
    bare = (G(g2, 1.2) < 0.035) & free & ~crown
    warm = G((out[..., 0] - out[..., 2]) / np.maximum(out[..., 0], 1e-3), 2.0)
    Ls = G(L2, 1.2)
    round_ = ndimage.generate_binary_structure(2, 1)
    near = ndimage.distance_transform_edt(~roof) * R < 30
    new = surf.copy()
    for m, least, kind in ((bare & (Ls > 0.15) & (warm < 0.27), 60, PAVED), (bare & (Ls > 0.13), 45, GRAVEL), (bare & (Ls <= 0.17) & (warm > 0.3), 45, DIRT)):
        m = m & (new == GRASS)
        m = ndimage.binary_closing(ndimage.binary_opening(m, round_, iterations=2), round_, iterations=2) & free & (new == GRASS)
        lab, n = ndimage.label(m)
        if not n:
            continue
        at = np.arange(1, n + 1)
        ok = np.zeros(n + 1, bool)                            # (pale ground out in a field is the field's, not a yard)
        ok[1:] = (ndimage.sum(m, lab, at) * R * R > least) & (ndimage.mean(near, lab, at) > 0.4)
        new[ok[lab]] = kind
    return new


def main():
    arg = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None  # noqa: E731
    grids, town, city, own = sys.argv[1:5]
    src, dry, photo, again = arg('--from'), arg('--dry'), '--photo' in sys.argv, []
    T, e0, n0 = laser_trees.frame(town)
    meta, mine = json.load(open(f'{city}/meta.json')), json.load(open(f'{own}/meta.json'))
    if mine.get('ortho', {}).get('calm') and not src:
        sys.exit('done already (ortho.calm): --from a folder with the first tiles')
    size, g0 = meta['sector']['size'], meta['sector']['grid0']
    HN, SN = meta['height']['n'], meta['surface']['n']
    new = [tuple(s) for s in T['new']]
    mine_not = {tuple(map(int, s.split('_'))) for s in (arg('--skip') or '').split(',') if s}
    ax, az = min(s[0] for s in new), min(s[1] for s in new)
    P = int(size / R)
    W, H = (max(s[0] for s in new) + 1 - ax) * P, (max(s[1] for s in new) + 1 - az) * P
    pic, surf = np.zeros((H, W, 3), 'uint8'), np.zeros((H, W), 'uint8')

    def tiles(q):
        """A square's photo tiles (one in the country, four in the town): corner and side in cells, file."""
        d = 2 if os.path.exists(os.path.join(src or city, 'ortho', f'{q[0]}_{q[1]}_1_1.jpg')) else 1
        return [(i * P // d, j * P // d, P // d, f'{q[0]}_{q[1]}_{i}_{j}.jpg') for i in range(d) for j in range(d)]
    sec = {}
    for s in new:
        c, r = (s[0] - ax) * P, (s[1] - az) * P
        for u, v, d, f in tiles(s):
            pic[r + v:r + v + d, c + u:c + u + d] = np.asarray(Image.open(os.path.join(src or city, 'ortho', f)).convert('RGB').resize((d, d), Image.BOX))
        sec[s] = gzip.open(os.path.join(src or city, 'sec', f'{s[0]}_{s[1]}.kvs')).read()
        q = np.frombuffer(sec[s], 'u1', SN * SN, 32 + HN * HN * 2).reshape(SN, SN)
        k = (np.arange(P) + 0.5) * SN / P
        surf[r:r + P, c:c + P] = q[k.astype(int)][:, k.astype(int)]
    # the laser's crowns and houses on the same cells
    x0, y0, h, house, _ = laser_trees.sheets(grids)
    X, Z = g0 + ax * size + (np.arange(W) + 0.5) * R, g0 + az * size + (np.arange(H) + 0.5) * R
    ci, ri = ((X + e0 - x0) / laser_trees.G).astype(int), ((n0 - Z - y0) / laser_trees.G).astype(int)
    okc, okr = (ci >= 0) & (ci < h.shape[1]), (ri >= 0) & (ri < h.shape[0])
    pick = lambda a: np.where(okr[:, None] & okc[None, :], a[np.clip(ri, 0, h.shape[0] - 1)][:, np.clip(ci, 0, h.shape[1] - 1)], 0)  # noqa: E731
    high, roof = pick(h).astype('uint8'), ndimage.binary_dilation(pick(house) > 2, iterations=2)
    far = Image.open(os.path.join(own if photo else src or own, 'ortho/overview.jpg')).convert('RGB')
    cx0, cz0, cx1, cz1 = (mine['coarse'][k] for k in ('x0', 'z0', 'x1', 'z1'))

    def square(s):
        c, r = (s[0] - ax) * P, (s[1] - az) * P
        a, b = max(0, r - RIM), max(0, c - RIM)
        at = np.s_[a:min(H, r + P + RIM), b:min(W, c + P + RIM)]
        here = pic[at]
        done, g2, L2, out = clear(here, high[at] / 4, roof[at], surf[at])
        kinds = yards(g2, L2, out, high[at] > 6, roof[at], surf[at])
        cut = np.s_[r - a:r - a + P, c - b:c - b + P]
        done, kinds, was = done[cut], kinds[cut], here[cut]
        gain = Image.fromarray(done), Image.fromarray(was)
        # each tile: its own fine grain laid on the cleared colours
        for u, v, e, f in tiles(s):
            t = np.asarray(Image.open(os.path.join(src or city, 'ortho', f)).convert('RGB')).astype('float32')
            d, w = (np.asarray(g.crop((u, v, u + e, v + e)).resize((t.shape[1], t.shape[0]), Image.BILINEAR)).astype('float32') for g in gain)
            t = np.clip(d * np.clip((t + 12) / (w + 12), 0.75, 1.3) + 0.5, 0, 255).astype('uint8')
            to = os.path.join(dry or f'{city}/ortho', f)
            if photo and not dry:
                was_ = np.asarray(Image.open(to).convert('RGB')).astype('int16')
                if (np.abs(t.astype('int16') - was_).max(-1) > 16).mean() < 0.0025:
                    continue
                again.append(f)
            Image.fromarray(t).save(to, quality=80)
        n = SN
        k = ((np.arange(n) + 0.5) * P / n).astype(int)
        q = np.frombuffer(sec[s], 'u1', n * n, 32 + HN * HN * 2).reshape(n, n)
        small = np.where(q == GRASS, kinds[k][:, k], q).astype('u1')
        if dry:
            tint = np.array([[1, 1, 1], [.5, .5, 1], [1, .6, .3], [1, .3, .3], [.3, 1, 1]], 'float32')
            Image.fromarray(np.clip(done * tint[kinds], 0, 255).astype('uint8')).save(f'{dry}/{s[0]}_{s[1]}_kinds.jpg')
        elif not photo:
            o = 32 + HN * HN * 2
            open(f'{city}/sec/{s[0]}_{s[1]}.kvs', 'wb').write(gzip.compress(sec[s][:o] + small.tobytes() + sec[s][o + n * n:], 9, mtime=0))
        # and the far picture
        kx, kz = far.width / (cx1 - cx0), far.height / (cz1 - cz0)
        u, v = round((g0 + s[0] * size - cx0) * kx), round((g0 + s[1] * size - cz0) * kz)
        u1, v1 = round((g0 + (s[0] + 1) * size - cx0) * kx), round((g0 + (s[1] + 1) * size - cz0) * kz)
        return gain[0].resize((u1 - u, v1 - v), Image.BOX), (u, v), np.bincount(small.ravel(), minlength=5)

    count = np.zeros(5, int)
    with ThreadPoolExecutor(4) as ex:
        for im, at, k in ex.map(square, [s for s in new if s not in mine_not]):
            far.paste(im, at)
            count += k
    if photo:
        print(len(again), 'tiles written:', ' '.join(sorted(again)))
    print('cells of 1 m: grass, paved, gravel, earth, water', count.tolist())
    far.save(f'{dry}/overview.jpg' if dry else f'{own}/ortho/overview.jpg', quality=85)
    if not dry:
        mine.setdefault('ortho', {})['calm'] = 1
        json.dump(mine, open(f'{own}/meta.json', 'w'), separators=(',', ':'), ensure_ascii=False)


if __name__ == '__main__':
    main()
