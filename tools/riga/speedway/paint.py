"""The ground picture of the Biķernieki speedway (tools/riga/speedway/README.md, step 3), laid into the two photo tiles it lies in.

    python3 tools/riga/speedway/paint.py [look.jpg]        (with a name: only a picture to look at)

The shale as the recordings have it, olive brown, darker where it was watered and worn into lanes that run round with the track, loose and
paler up by the fence and by the white line; the pale sand at its foot; the concrete inside (the green netting on it is a model's, its colour
would read as lawn here); mown weeds along the fence, the tarmac walk behind it on the stands' side and the yard under the stands. The
rest of the tiles stays. The ground's program lays its stones and crumbs where the picture is bare (FIN_EARTH in src/world/terrain.js).
Then BASISU=... node tools/bake/ortho-ktx2.mjs public/data/riga/ortho
"""
import sys

import numpy as np
import shapely
from PIL import Image
from scipy import ndimage as ndi

import oval as O

R, T = 0.3125, 1024
X0, Z0, W, H = 7840.0, -1760.0, 1024, 2048                               # tiles 13_-2_1_1 over 13_-1_1_0
TILES = [('13_-2_1_1', 0), ('13_-1_1_0', 1024)]
rng = np.random.default_rng(1964)
step = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
col = lambda *c: np.float32(c)


def noise(cell, octaves=3):
    out, amp, c = np.zeros((H, W), 'float32'), 1.0, cell / R
    for _ in range(octaves):
        g = rng.random((int(H / c) + 3, int(W / c) + 3), 'float32') * 2 - 1
        out += amp * np.asarray(Image.fromarray(g).resize((W, H), Image.BICUBIC)); amp, c = amp / 2, max(1, c / 2)
    return out / 1.4


def main():
    look = sys.argv[1] if len(sys.argv) > 1 else None
    F = f'{O.ROOT}/public/data/riga/ortho'
    pic = np.concatenate([np.asarray(Image.open(f'{F}/{n}.jpg').convert('RGB')) for n, _ in TILES]).astype('float32')
    X, Z = np.meshgrid(X0 + (np.arange(W) + .5) * R, Z0 + (np.arange(H) + .5) * R)
    ring = lambda poly: np.where(shapely.contains_xy(poly, X, Z), -1, 1) * shapely.distance(poly.exterior, shapely.points(X, Z))
    box = shapely.contains_xy(shapely.box(*O.EDGE.bounds), X, Z)
    j, i = np.nonzero(box); sl = np.s_[j.min():j.max() + 1, i.min():i.max() + 1]
    X, Z, p = X[sl], Z[sl], pic[sl].copy(); keep = p.copy()
    di, do, de = ring(O.INNER), ring(O.FENCE), -ring(O.EDGE)
    A, B, D, E = (noise(c, n)[sl] for c, n in ((24, 3), (7, 3), (1.6, 2), (.7, 1)))
    lay = lambda c, k: p.__iadd__((c - p) * np.asarray(k, 'float32')[..., None])
    s, q = O.of(X, Z)
    t = np.clip(di / np.maximum(di - do, .1), 0, 1)                      # (0 at the white line, 1 at the fence)
    # ---- behind the fence: weeds along it, the walk, the yard under the stands
    # (the walk is the stands' side's: from the first stand round to the last)
    a = np.unwrap(np.arctan2(Z - O.P[:, 1].mean(), X - O.P[:, 0].mean())[..., None], axis=-1)[..., 0]
    side = step(-1.62, -1.5, a) * (1 - step(1.18, 1.32, a))
    dirt, turf, tar = col(128, 119, 99), col(112, 126, 70), col(131, 129, 125)
    lay(dirt + (D * 9 + B * 8)[..., None], step(-.3, .3, do) * (1 - step(4, 6.5, do + B)) * .8)
    lay(turf + (D * 14 + B * 10)[..., None], step(.4, .9, do + .3 * D) * (1 - step(1.9, 2.5, do + .4 * D)) * (.45 + .4 * step(-.3, .4, B)))
    yard = step(1.8, 2.3, do + .3 * D) * side * (1 - step(17, 19, do + .5 * B))
    lay(tar + (B * 7 + D * 4 + A * 5)[..., None], yard)
    # ---- the concrete, evened, its foot of pale sand
    lay(col(186, 181, 172) + (A * 6 + B * 6 + D * 3)[..., None], (1 - step(-1.4, -.6, di)) * .55)
    lay(col(177, 163, 134) + (D * 9 + B * 6)[..., None], step(-2.0, -.9, di + .5 * B) * (1 - step(-.05, .15, di)))
    # ---- the shale: round with the track, lanes a couple of metres wide and hardly any end to them
    on = step(-.05, .15, di) * (1 - step(-.1, .25, do))
    n = O.N; along = rng.random((40, 90)) * 2 - 1
    lane = ndi.map_coordinates(np.concatenate([along[:, -4:], along, along[:, :5]], 1), [t * 32 + 3, 4 + s / n * 90], order=1).astype('float32')
    fine = rng.random((130, 60)) * 2 - 1
    scratch = ndi.map_coordinates(np.concatenate([fine[:, -4:], fine, fine[:, :5]], 1), [t * 118 + 4, 4 + s / n * 60], order=1).astype('float32')
    worn = np.exp(-((t - .30 - .06 * np.sin(s / n * 12.6 + 1)) / .2) ** 2)                         # (where they ride: low in the bends' way out, wide on the way in)
    dark = np.clip(.30 + .42 * worn + .30 * lane + .16 * A, 0, 1)
    sh = col(150, 130, 100) + (col(112, 95, 73) - col(150, 130, 100)) * dark[..., None]
    sh = sh * (1 + .06 * scratch + .05 * D + .05 * E)[..., None]
    loose = np.clip(step(.80, .97, t + .03 * B) + .7 * (1 - step(.015, .06, t + .012 * B)), 0, 1)
    sh = sh + (col(165, 146, 114) * (1 + .07 * D + .05 * E)[..., None] - sh) * (.75 * loose)[..., None]
    lay(sh, on)
    w = step(0, 4, de)[..., None]
    pic[sl] = keep * (1 - w) + p * w
    out = np.clip(pic, 0, 255).astype('uint8')
    if look: return Image.fromarray(out[sl]).resize(((sl[1].stop - sl[1].start) * 2, (sl[0].stop - sl[0].start) * 2)).save(look, quality=88)
    for name, y in TILES: Image.fromarray(out[y:y + T]).save(f'{F}/{name}.jpg', quality=88)
    print('two tiles written; now the packed ones')


if __name__ == '__main__':
    main()
