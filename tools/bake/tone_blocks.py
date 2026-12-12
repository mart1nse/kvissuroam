#!/usr/bin/env python3
"""One tone over a map whose air photo is two flights (Rapla, 12 Dec 2026).

The Land Board's photo of a town is a block of its own inside the countrywide one (Rapla: E 543400..550000,
N 6538000..6543000), flown or worked up darker and duller than the summer photo round it, and the block's edge is a
straight line across the map: Rapla's north edge ran over the kart track's infield, bright straw grass on one side
and dull green on the other. The country's side of each edge is given the town's tone here (the town is most of the
map and what its streets are dressed on): for each side of the block a curve per colour channel, fitted so that the
40 m strip outside the edge reads as the 40 m strip inside it (the same land lies on both), and laid over every
picture tile and the far picture outside that edge, in full at the edge and less and less over the next 1200 m
(the block is not one tone itself: dark along its north edge, hazy along its south one, the country's own along its
east one, so the country keeps its summer look far out and no new step shows where two sides' curves would meet;
round a corner of the block the two sides' curves are mixed by how far past each edge a point is). The far picture's
east side, where the map has no tiles, is fitted on the far picture itself.

  CITY=rapla python3 tools/bake/tone_blocks.py public/data/rpl [--dry out_dir]

Run ONCE, after fetch_ortho.py, unstamp.py and overview_clean.py and before anything paints on the tiles: a second
run would tone the toned tiles again, so it notes itself in meta.json ('toned') and refuses. --dry writes nothing
into the map: a small before/after picture of each edge goes to out_dir instead.
"""
import json, os, sys
import numpy as np
from PIL import Image, JpegImagePlugin

CITY = os.environ.get('CITY', 'rapla')
# the town's block in game metres (x0, z0, x1, z1): found as the steps in the tiles' mean colour
BLOCKS = {'rapla': (-5000.0, 0.0, 1600.0, 5000.0)}
if CITY not in BLOCKS:
    raise SystemExit(f'no photo block known for {CITY}')
BX0, BZ0, BX1, BZ1 = BLOCKS[CITY]
OUT = sys.argv[1]
DRY = sys.argv[sys.argv.index('--dry') + 1] if '--dry' in sys.argv else None
STRIP, GAP = 40.0, 1.5          # metres of each side read for the fit, and left out right at the edge
FADE = 1200.0                   # metres past an edge over which the curve lets go

meta = json.load(open(f'{OUT}/meta.json'))
if meta.get('toned') and not DRY:
    raise SystemExit('these tiles are toned already (meta.json toned): a second run would darken them again')
SIZE, G0 = meta['sector']['size'], meta['sector']['grid0']
PX = meta['ortho']['px']
C = meta['coarse']


def tiles():
    """Every picture tile: (file, x0, z0, metres across)."""
    for sx, sz, n in meta['sector']['list']:
        m = SIZE / n
        for a in range(n):
            for b in range(n):
                f = f'{OUT}/ortho/{sx}_{sz}_{a}_{b}.jpg'
                if os.path.exists(f):
                    yield f, G0 + sx * SIZE + a * m, G0 + sz * SIZE + b * m, m


def strips(pic, x0, z0, m, side):
    """The pixels of a picture (metres m across, top left at x0, z0) in the strip outside and inside an edge."""
    h, w = pic.shape[:2]
    xs = x0 + (np.arange(w) + 0.5) * m / w
    zs = z0 + (np.arange(h) + 0.5) * m / h
    if side in (1, 2):
        e, sgn = (BZ0, -1) if side == 1 else (BZ1, 1)
        d = (zs - e) * sgn                       # metres outside the edge
        cols = (xs >= BX0) & (xs <= BX1)
        return pic[(d > GAP) & (d < STRIP)][:, cols].reshape(-1, 3), pic[(d < -GAP) & (d > -STRIP)][:, cols].reshape(-1, 3)
    e, sgn = (BX0, -1) if side == 3 else (BX1, 1)
    d = (xs - e) * sgn
    rows = (zs >= BZ0) & (zs <= BZ1)
    return pic[rows][:, (d > GAP) & (d < STRIP)].reshape(-1, 3), pic[rows][:, (d < -GAP) & (d > -STRIP)].reshape(-1, 3)


def curve(src, dst):
    """256 values per channel that give src's pixels dst's spread of values (the same share of pixels under each)."""
    lut = np.zeros((3, 256), np.float32)
    q = np.linspace(0.003, 0.997, 300)
    v = np.arange(256, dtype=np.float32)
    for c in range(3):
        s, d = np.quantile(src[:, c], q), np.quantile(dst[:, c], q)
        us, i = np.unique(s, return_index=True)
        ud = d[i]
        y = np.interp(v, us, ud)
        # (past the strips' darkest and lightest: on along the ends' slopes, not flat)
        k = min(12, len(us) - 1)
        lo = (ud[k] - ud[0]) / max(us[k] - us[0], 1e-3)
        hi = (ud[-1] - ud[-1 - k]) / max(us[-1] - us[-1 - k], 1e-3)
        y = np.where(v < us[0], ud[0] + (v - us[0]) * lo, y)
        y = np.where(v > us[-1], ud[-1] + (v - us[-1]) * hi, y)
        y = np.convolve(np.pad(y, 3, mode='edge'), np.ones(7) / 7, mode='valid')
        lut[c] = np.clip(np.maximum.accumulate(y), 0, 255)
    return lut


def lay(pic, lut):
    return np.stack([lut[c][pic[..., c]] for c in range(3)], -1)


NAMES = {1: 'north', 2: 'south', 3: 'west', 4: 'east'}
got = {s: ([], []) for s in NAMES}
for f, x0, z0, m in tiles():
    for s in (1, 2, 3):
        e = BZ0 if s == 1 else BZ1 if s == 2 else BX0
        lo = z0 if s < 3 else x0
        if lo - STRIP < e < lo + m + STRIP:
            pic = np.asarray(Image.open(f).convert('RGB'))
            a, b = strips(pic, x0, z0, m, s)
            if len(a):
                got[s][0].append(a)
            if len(b):
                got[s][1].append(b)
# the far picture: its east side from itself (and the other sides where the map has no tiles at an edge)
ov_file = f'{OUT}/ortho/overview.jpg'
ov_im = Image.open(ov_file)
ov = np.asarray(ov_im.convert('RGB'))
OH, OW = ov.shape[:2]
ox = C['x0'] + (np.arange(OW) + 0.5) * (C['x1'] - C['x0']) / OW
oz = C['z0'] + (np.arange(OH) + 0.5) * (C['z1'] - C['z0']) / OH
LUT = {}
for s in NAMES:
    out_px, in_px = got[s]
    if out_px and in_px and sum(map(len, out_px)) > 20000 and sum(map(len, in_px)) > 20000:
        a, b, frm = np.concatenate(out_px), np.concatenate(in_px), 'tiles'
    else:
        # (the far picture is 8 m a pixel: a wider strip of it, 10 pixels each side)
        px = (C['x1'] - C['x0']) / OW
        e, sgn, along, d = {1: (BZ0, -1, 0, oz), 2: (BZ1, 1, 0, oz), 3: (BX0, -1, 1, ox), 4: (BX1, 1, 1, ox)}[s]
        d = (d - e) * sgn
        o, i = (d > px) & (d < 11 * px), (d < -px) & (d > -11 * px)
        if along == 0:
            cols = (ox >= BX0) & (ox <= BX1)
            a, b = ov[o][:, cols].reshape(-1, 3), ov[i][:, cols].reshape(-1, 3)
        else:
            rows = (oz >= BZ0) & (oz <= BZ1)
            a, b = ov[rows][:, o].reshape(-1, 3), ov[rows][:, i].reshape(-1, 3)
        frm = 'the far picture'
    LUT[s] = curve(a, b)
    after = lay(a, LUT[s])
    print(f'{NAMES[s]} edge, from {frm}: {len(a)} and {len(b)} pixels; outside mean {a.mean(0).round(1)}, inside {b.mean(0).round(1)}, '
          f'outside after {after.mean(0).round(1)}; middle values {np.median(a, 0)} -> {np.median(after, 0).round(0)} against {np.median(b, 0)}', flush=True)


def tone(pic, x0, z0, mw, mh):
    """A picture with every pixel outside the block on its side's curve, fading with the distance from the block;
    None when no pixel is near enough to change."""
    h, w = pic.shape[:2]
    xs = (x0 + (np.arange(w) + 0.5) * mw / w)[None, :]
    zs = (z0 + (np.arange(h) + 0.5) * mh / h)[:, None]
    dx = np.maximum(np.maximum(BX0 - xs, xs - BX1), 0)          # metres past the west or east edge
    dz = np.maximum(np.maximum(BZ0 - zs, zs - BZ1), 0)          # ... past the north or south edge
    t = np.clip(1 - np.hypot(dx, dz) / FADE, 0, 1)
    f = np.where((dx > 0) | (dz > 0), t * t * (3 - 2 * t), 0)   # 1 at the edge, 0 from FADE on (and inside the block)
    if not (f > 0.004).any():
        return None
    wz = np.where(dx + dz > 0, dz / np.maximum(dx + dz, 1e-6), 0)   # the north/south curve's share
    src = pic.astype(np.float32)
    out = src.copy()
    for s, k, share in ((1, zs < BZ0, wz), (2, zs > BZ1, wz), (3, xs < BX0, 1 - wz), (4, xs > BX1, 1 - wz)):
        k = np.broadcast_to(k, (h, w)) & (f > 0)
        if k.any():
            g = (f * share)[k][:, None]
            out[k] += (lay(pic[k], LUT[s]) - src[k]) * g
    return out.round().clip(0, 255).astype(np.uint8)


def save_as(src_im, arr, path):
    """A JPEG with the source's own tables (the same quality and size as the tile had)."""
    Image.fromarray(arr).save(path, 'JPEG', qtables=src_im.quantization, subsampling=JpegImagePlugin.get_sampling(src_im))


if DRY:
    os.makedirs(DRY, exist_ok=True)
    # each edge's tiles as they are and toned, side by side, small
    for s in (1, 2, 3):
        e = BZ0 if s == 1 else BZ1 if s == 2 else BX0
        near = [(f, x0, z0, m) for f, x0, z0, m in tiles() if (z0 if s < 3 else x0) - 200 < e < (z0 if s < 3 else x0) + m + 200]
        if not near:
            continue
        xa, za = min(t[1] for t in near), min(t[2] for t in near)
        xb, zb = max(t[1] + t[3] for t in near), max(t[2] + t[3] for t in near)
        sc = 1.25                                 # metres a pixel
        W, H = int((xb - xa) / sc), int((zb - za) / sc)
        A, B = np.zeros((H, W, 3), np.uint8), np.zeros((H, W, 3), np.uint8)
        for f, x0, z0, m in near:
            n = int(round(m / sc))
            pic = np.asarray(Image.open(f).convert('RGB'))
            t = tone(pic, x0, z0, m, m)
            c, r = int(round((x0 - xa) / sc)), int(round((z0 - za) / sc))
            A[r:r + n, c:c + n] = np.asarray(Image.fromarray(pic).resize((n, n), Image.BOX))
            B[r:r + n, c:c + n] = np.asarray(Image.fromarray(pic if t is None else t).resize((n, n), Image.BOX))
        Image.fromarray(np.concatenate([A, B], 0 if W > H else 1)).save(f'{DRY}/{NAMES[s]}.jpg', quality=88)
    t = tone(ov, C['x0'], C['z0'], C['x1'] - C['x0'], C['z1'] - C['z0'])
    Image.fromarray(np.concatenate([ov, t], 1)).resize((OW, OH // 2)).save(f'{DRY}/far.jpg', quality=88)
    print('dry run: pictures in', DRY)
    raise SystemExit(0)

n = 0
for f, x0, z0, m in tiles():
    im = Image.open(f)
    t = tone(np.asarray(im.convert('RGB')), x0, z0, m, m)
    if t is not None:
        save_as(im, t, f)
        n += 1
t = tone(ov, C['x0'], C['z0'], C['x1'] - C['x0'], C['z1'] - C['z0'])
Image.fromarray(t).save(ov_file, quality=84)
meta['toned'] = {'block': [BX0, BZ0, BX1, BZ1], 'by': 'tools/bake/tone_blocks.py'}
json.dump(meta, open(f'{OUT}/meta.json', 'w'), ensure_ascii=False)
print(f'{n} tiles and the far picture toned')
