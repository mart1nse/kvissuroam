#!/usr/bin/env python3
"""Lift the trees' shadows out of the air photo round Rapla's tracks, once, in the tiles themselves.

Martin, 16 Dec 2026: "the bottom layer picture has the tree shades as dark patches on the ground. this makes sense as
this is how light and shadows in photos work but in rapla track at least they were fairly pronounced. anything to be
done there? make sure everything is compressed etc with the new perf finds of course".

The photo was flown at midday with the sun in the south: the woods throw dark bands north of every edge onto the
clearing, the paddock and the gravel loop, and lone trees a dark blot each. The game lights the ground itself and its
own sun casts the trees' shadows another way, so the photo's ones are doubled shade that points the wrong way.

What it does, on the tiles within REACH m of either lap (KART src/race/rapla.json, SUPERMOTO src/race/raplasm.json):
- canopy (the crowns themselves, rough and dark green) is told from open ground (lawn, tarmac, gravel, earth: smooth)
  by the photo's own texture over a metre and a half; only open ground is touched;
- a shadow is open ground darker than the lit open ground round it (its brightness against the bright part of the
  open ground within some 30 m) and bluer than it (a shadow is lit by the sky alone);
- a shadow is given back the sun's light it lacks: lit over shade, one figure a channel for the whole place (the sun is
  the same everywhere), read across the shadows' own edges, by LIFT of the way, the mask's edge softened to a penumbra.
Nothing is done at run time: the tiles change, and then `node tools/bake/ortho-ktx2.mjs public/data/rpl/ortho` packs
them again (the KTX2 copies a page reads; it packs only tiles whose JPG is newer).

  pip install scipy
  python3 tools/race/rapla-shadows.py --dry /tmp/out     # pictures of the masks and before/after, nothing written
  python3 tools/race/rapla-shadows.py                    # writes the tiles (refuses a second run: meta.json `deshadow`)

Order after any re-fetch of Rapla's ortho: after tone_blocks.py and rapla-grass.py, before ortho-ktx2.mjs.
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
DATA = os.path.join(ROOT, 'public', 'data', 'rpl')
ORTHO = os.path.join(DATA, 'ortho')
REACH = 220.0          # m from either lap
LIFT = 0.9             # how much of the way to the lit ground's colour
PX = 1024              # a tile's pixels
TILE = 160.0           # a tile's metres (sector 640 m in 4)
GRID0, SECT = -800.0, 640.0
M = PX / TILE          # pixels a metre (6.4)


def tiles_in_reach(pts):
    lo, hi = pts.min(0) - REACH, pts.max(0) + REACH
    out = []
    for gx in range(int(np.floor((lo[0] - GRID0) / TILE)), int(np.floor((hi[0] - GRID0) / TILE)) + 1):
        for gz in range(int(np.floor((lo[1] - GRID0) / TILE)), int(np.floor((hi[1] - GRID0) / TILE)) + 1):
            x0, z0 = GRID0 + gx * TILE, GRID0 + gz * TILE
            # nearest lap point to the tile's square
            cx = np.clip(pts[:, 0], x0, x0 + TILE); cz = np.clip(pts[:, 1], z0, z0 + TILE)
            if np.min(np.hypot(pts[:, 0] - cx, pts[:, 1] - cz)) > REACH:
                continue
            sx, sz = gx // 4, gz // 4
            out.append((gx, gz, f'{sx}_{sz}_{gx - sx * 4}_{gz - sz * 4}'))
    return out


def main():
    dry = sys.argv[sys.argv.index('--dry') + 1] if '--dry' in sys.argv else None
    meta_p = os.path.join(DATA, 'meta.json')
    meta = json.load(open(meta_p))
    if not dry and meta.get('deshadow'):
        sys.exit('already done (meta.json deshadow): run it on fresh tiles only')
    laps = [json.load(open(os.path.join(ROOT, 'src', 'race', f)))['pts'] for f in ('rapla.json', 'raplasm.json')]
    pts = np.array([p[:2] for L in laps for p in L], dtype=np.float64)
    tl = tiles_in_reach(pts)
    gxs = [t[0] for t in tl]; gzs = [t[1] for t in tl]
    gx0, gz0 = min(gxs), min(gzs)
    W, H = (max(gxs) - gx0 + 1) * PX, (max(gzs) - gz0 + 1) * PX
    img = np.zeros((H, W, 3), np.uint8)
    have = np.zeros((H, W), bool)
    for gx, gz, tid in tl:
        a = np.asarray(Image.open(os.path.join(ORTHO, tid + '.jpg')).convert('RGB'))
        y, x = (gz - gz0) * PX, (gx - gx0) * PX
        img[y:y + PX, x:x + PX] = a; have[y:y + PX, x:x + PX] = True
    print(f'{len(tl)} tiles, {W}x{H} px')

    # work at a quarter (0.625 m a pixel) for the masks and the colours round each place
    q = 4
    sm = img.reshape(H // q, q, W // q, q, 3).mean((1, 3)).astype(np.float32) / 255.0
    lin = sm ** 2.2
    L = lin @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    # in reach of the laps (in quarter pixels)
    yy, xx = np.mgrid[0:H // q, 0:W // q]
    wx = (gx0 * TILE + GRID0 - GRID0) + 0  # (keep the arithmetic plain below)
    X = GRID0 + gx0 * TILE + (xx + 0.5) * q / M
    Z = GRID0 + gz0 * TILE + (yy + 0.5) * q / M
    near = np.full(X.shape, np.inf, np.float32)
    for p in pts[::2]:
        near = np.minimum(near, np.hypot(X - p[0], Z - p[1]).astype(np.float32))
    reach = np.clip((REACH - near) / 30.0, 0, 1)

    # canopy: rough (the local spread of brightness over ~1.5 m, against its mean) and green; open = the rest
    Lg = np.log(L + 0.012)          # (an offset, or the dark shadows' grain reads as rough as a crown)
    mu = ndi.uniform_filter(Lg, 3); var = ndi.uniform_filter(Lg * Lg, 3) - mu * mu
    rough = np.sqrt(np.maximum(var, 0))
    rough = ndi.uniform_filter(rough, 5)
    green = sm[..., 1] - np.maximum(sm[..., 0], sm[..., 2])
    canopy = (rough > 0.16) & (green > 0.02)
    canopy = ndi.binary_closing(canopy, iterations=2)
    canopy = ndi.binary_opening(canopy, iterations=2)      # a crown, not a speck of rough grass
    canopy = ndi.binary_dilation(canopy, iterations=1)
    opn = (~canopy).astype(np.float32)

    # the lit open ground round each place: its bright part (a high mean: the open pixels over 30 m brighter than
    # their own 30 m mean), then the shadow's score
    def nmean(v, w, s):
        return ndi.gaussian_filter(v * w, s) / np.maximum(ndi.gaussian_filter(w, s), 1e-4)
    S30 = 30 * M / q / 2.5
    m30 = nmean(L, opn, S30)
    lit = opn * (L > 0.6 * m30)
    Llit = nmean(L, lit, S30)
    blue = sm[..., 2] / np.maximum(sm.sum(-1), 1e-3)
    bl_lit = nmean(blue, lit, S30)
    dark = np.clip((0.5 - L / np.maximum(Llit, 1e-4)) / 0.2, 0, 1)
    bluer = np.clip((blue - bl_lit + 0.005) / 0.02, 0, 1)
    shade = dark * np.maximum(bluer, 0.35) * opn * reach
    shade = ndi.binary_opening(shade > 0.25, iterations=2) * shade      # (lone dark specks stay)
    shade = ndi.gaussian_filter(shade, 1.2)                              # a penumbra of about a metre
    shade = np.clip(shade * 1.3, 0, 1)

    # what a shadow lacks is the sun's light, the same everywhere: the light in the shade is the sky's alone, so lit over
    # shade is one figure a channel for the whole place, whatever lies there. It is read where a shadow's edge crosses
    # one kind of ground: a ring of lit ground just outside every shadow against a ring of shadow just inside it
    # (taking the colours round a place instead mixed lit tarmac with shaded grass: the grass came out grey)
    core = shade > 0.6
    ring = int(round(2.5 * M / q))
    ring_lit = (lit > 0.5) & ndi.binary_dilation(core, iterations=ring) & ~ndi.binary_dilation(core, iterations=2)
    ring_sh = ndi.binary_erosion(core, iterations=2) & ndi.binary_dilation(lit > 0.5, iterations=ring + 4) & ~ndi.binary_dilation(lit > 0.5, iterations=4)
    # (on grass alone: lit tarmac beside a shadow on grass is a pair of two kinds)
    gfrac = sm[..., 1] / np.maximum(sm.sum(-1), 1e-3)
    kg = (gfrac > 0.36).astype(np.float32)
    kgs = nmean(kg, lit, 3 * M / q / 2.5)
    ring_lit &= kg > 0.5
    ring_sh &= kgs > 0.7
    gain = np.array([np.median(lin[..., c][ring_lit]) / max(np.median(lin[..., c][ring_sh]), 1e-4) for c in range(3)], np.float32)
    print(f'shaded open ground: {float(core.sum()) * (q / M) ** 2:.0f} m2; light lit/shade by channel {np.round(gain, 2)} '
          f'(from {int(ring_lit.sum())} and {int(ring_sh.sum())} px)')
    gain = np.clip(gain, 1, 8)
    amt = shade * LIFT

    def lifted(linpx, a):
        return linpx * (1 + (gain - 1) * a[..., None])

    if dry:
        os.makedirs(dry, exist_ok=True)
        prev = (np.clip(lifted(lin, amt) ** (1 / 2.2), 0, 1) * 255).astype(np.uint8)
        Image.fromarray(np.concatenate([(sm * 255).astype(np.uint8), prev], 1)).resize((W // q // 2 * 2 // 2, H // q // 2)).save(os.path.join(dry, 'before-after.jpg'), quality=85)
        if '--crop' in sys.argv:          # x,y,w,h in quarter pixels: a close look at 2x
            x, y, w, h = map(int, sys.argv[sys.argv.index('--crop') + 1].split(','))
            a, b = (sm[y:y + h, x:x + w] * 255).astype(np.uint8), prev[y:y + h, x:x + w]
            Image.fromarray(np.concatenate([a, b], 1)).resize((w * 4, h * 2)).save(os.path.join(dry, 'crop.jpg'), quality=88)
        mk = np.stack([shade, opn * 0.5, reach * 0.3], -1)
        Image.fromarray((mk * 255).astype(np.uint8)).resize((W // q // 2, H // q // 2)).save(os.path.join(dry, 'mask.jpg'), quality=85)
        return
    # full size: the target, the shadow's mean and the amount drawn up smoothly, the texture the photo's own
    up = lambda v: ndi.zoom(v, q, order=1)
    for gx, gz, tid in tl:
        y, x = (gz - gz0) * PX, (gx - gx0) * PX
        sl = (slice(y // q, (y + PX) // q), slice(x // q, (x + PX) // q))
        if amt[sl].max() < 0.01:
            continue
        a = (img[y:y + PX, x:x + PX].astype(np.float32) / 255.0) ** 2.2
        out = lifted(a, np.clip(up(amt[sl]), 0, 1))
        Image.fromarray((np.clip(out, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype(np.uint8)).save(os.path.join(ORTHO, tid + '.jpg'), quality=86, optimize=True)
        print('wrote', tid)
    meta['deshadow'] = {'reach': REACH, 'lift': LIFT, 'by': 'tools/race/rapla-shadows.py'}
    json.dump(meta, open(meta_p, 'w'))


if __name__ == '__main__':
    main()
