"""Trees of the map that the newest air photo does not show, taken out of the squares of Tartu's east.

The list of single trees there has crowns of 8 to 16 m standing in new gardens and mown meadows, where the photo (the
game's own, public/data/ortho) has plain lawn. A crown is darker than lawn and uneven; a tall one leans to the north
on that photo, by up to two thirds of its height. So each tree is looked for along that way, and one that is nowhere
darker and rougher than a lawn goes. Low ones (under 4 m) stay: a young tree is a dot there.

  python3 tools/tartu/nocrown.py [show=x0,z0,x1,z1,out.jpg]     writes the squares; show= only draws (red = goes)
"""
import glob, gzip, math, os, re, struct, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

D = 'public/data/'
SQUARES = [(a, b) for a in range(11, 16) for b in range(4, 9)]
TREE = np.dtype([('x', '<f4'), ('y', '<f4'), ('z', '<f4'), ('h', '<f4'), ('c', '<f4'), ('k', '<f4')])
K = 3.2                       # the photo's dots a metre (1024 over 320 m)
DARK, ROUGH = 78, 7.0         # a crown's mean brightness is under the first, its unevenness over the second

HOMES = np.array([[float(v) for v in m.groups()] for f in glob.glob('tools/tartu/blender/*.py')
                  if re.match('(ratsu|kaariku|vankri|hobu|toone)[0-9]', os.path.basename(f))
                  for m in re.finditer(r'E\.home\([-0-9.]+, ([0-9.]+), ([0-9.]+)', open(f).read())])


def photo(x0, z0, x1, z1):
    n, m = int((x1 - x0) * K), int((z1 - z0) * K)
    out = Image.new('RGB', (n, m), (40, 60, 40))
    for a in range(math.floor((x0 + 800) / 320), math.floor((x1 + 800) / 320) + 1):
        for b in range(math.floor((z0 + 800) / 320), math.floor((z1 + 800) / 320) + 1):
            whole = not os.path.exists(f'{D}ortho/{a // 2}_{b // 2}_1_1.jpg')     # far squares: one picture for all 640 m
            if whole and os.path.exists(f'{D}ortho/{a // 2}_{b // 2}_0_0.jpg'):
                im = Image.open(f'{D}ortho/{a // 2}_{b // 2}_0_0.jpg').convert('RGB').resize((2048, 2048))
                im = im.crop((a % 2 * 1024, b % 2 * 1024, a % 2 * 1024 + 1024, b % 2 * 1024 + 1024))
                out.paste(im, (round((a * 320 - 800 - x0) * K), round((b * 320 - 800 - z0) * K)))
                continue
            try:
                im = Image.open(f'{D}ortho/{a // 2}_{b // 2}_{a % 2}_{b % 2}.jpg').convert('RGB').resize((1024, 1024))
            except FileNotFoundError:
                continue
            out.paste(im, (round((a * 320 - 800 - x0) * K), round((b * 320 - 800 - z0) * K)))
    return out


def judge(T, im, x0, z0):
    """True for a tree the photo shows."""
    g = np.asarray(im.convert('L'), float)
    mean = {r: ndimage.uniform_filter(g, 2 * r + 1) for r in (3, 5, 8)}
    sq = {r: np.sqrt(np.maximum(0, ndimage.uniform_filter(g * g, 2 * r + 1) - mean[r] ** 2)) for r in mean}
    keep = np.ones(len(T), bool)
    for i, t in enumerate(T):
        if t['h'] < 4:
            continue
        r = 3 if t['c'] < 3 else 5 if t['c'] < 5 else 8
        hit = False
        for f in (0, .16, .32, .48, .64):
            for dx in (-1.2, 0, 1.2):
                c = int((t['x'] + dx - x0) * K); q = int((t['z'] - f * t['h'] - z0) * K)
                if 0 <= c < g.shape[1] and 0 <= q < g.shape[0] and mean[r][q, c] < DARK and sq[r][q, c] > ROUGH:
                    hit = True
        keep[i] = hit
    # a row's or a wood's trees stand for one another; a tall one within 10 m of a new house was never there
    for i, t in enumerate(T):
        near = np.hypot(T['x'] - t['x'], T['z'] - t['z'])
        if not keep[i] and (keep & (T['h'] >= 4) & (near < 11)).sum() >= 4:
            keep[i] = True
        if t['h'] >= 4 and len(HOMES) and np.hypot(HOMES[:, 0] - t['x'], HOMES[:, 1] - t['z']).min() < 10:
            keep[i] = False
    return keep


def split(a, b):
    raw = gzip.decompress(open(f'{D}sec/{a}_{b}.kvs', 'rb').read())
    _, hn, sn, nd, nv, nt, nb, nf = struct.unpack('<4s7I', raw[:32])
    o = 32 + hn * hn * 2 + sn * sn + nd * nd + nv * 15
    return raw, o, nt, np.frombuffer(raw, TREE, nt, o)


def main():
    show = next((a[5:].split(',') for a in sys.argv[1:] if a.startswith('show=')), None)
    if show:
        x0, z0, x1, z1 = map(float, show[:4]); im = photo(x0, z0, x1, z1); d = ImageDraw.Draw(im)
    for a, b in SQUARES:
        try:
            raw, o, nt, T = split(a, b)
        except FileNotFoundError:
            continue
        sx, sz = a * 640 - 800, b * 640 - 800
        if show:
            T = T[(T['x'] > x0) & (T['x'] < x1) & (T['z'] > z0) & (T['z'] < z1)]
            if not len(T):
                continue
            keep = judge(T, photo(x0, z0, x1, z1), x0, z0)
            for t, k in zip(T, keep):
                r = max(.6, t['c'] / 2) * K; c, q = (t['x'] - x0) * K, (t['z'] - z0) * K
                d.ellipse([c - r, q - r, c + r, q + r], outline=(90, 255, 255) if k else (255, 40, 40), width=2)
            print(a, b, 'goes', int((~keep).sum()), 'of', len(T)); continue
        keep = judge(T, photo(sx - 4, sz - 24, sx + 644, sz + 644), sx - 4, sz - 24)
        print(a, b, 'goes', int((~keep).sum()), 'of', nt)
        if not keep.all():
            out = bytearray(raw[:o] + T[keep].tobytes() + raw[o + nt * 24:]); struct.pack_into('<I', out, 20, int(keep.sum()))
            open(f'{D}sec/{a}_{b}.kvs', 'wb').write(gzip.compress(bytes(out), 9, mtime=0))
    if show:
        im.save(show[4])


if __name__ == "__main__":
    main()
