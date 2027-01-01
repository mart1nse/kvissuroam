"""The ground photo between Biķernieki's circuit and the speedway painted anew (tools/riga/between/README.md, 2): what its own flight saw there is the apron
under its crowns' shade. Old grey concrete and its browner strip, the verge's mown grass, the weeds, sand and gravel before the oval's fence. Two tiles,
only inside B.OUTLINE; LAST of all that writes them. Then their packed twins:  rm <tile>.ktx2; BASISU=... node tools/bake/ortho-ktx2.mjs public/data/riga/ortho

    python tools/riga/between/paint.py [look.jpg]"""
import sys

import numpy as np
import shapely
from PIL import Image

import between as B

F = f'{B.ROOT}/public/data/riga/ortho'; X0, Z0, W, H, R = 7840.0, -1760.0, 1024, 2048, .3125
TILES = [('13_-2_1_1', 0), ('13_-1_1_0', 1024)]
rng = np.random.default_rng(11)
step = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
col = lambda *c: np.float32(c)


def noise(cell, octaves=3):
    out, amp, c = np.zeros((H, W), 'f4'), 1.0, cell / R
    for _ in range(octaves):
        g = rng.random((int(H / c) + 3, int(W / c) + 3), 'f4') * 2 - 1
        out += amp * np.asarray(Image.fromarray(g).resize((W, H), Image.BICUBIC)); amp, c = amp / 2, max(1, c / 2)
    return out / 1.4


def main():
    look = sys.argv[1] if len(sys.argv) > 1 else None
    pic = np.concatenate([np.asarray(Image.open(f'{F}/{n}.jpg').convert('RGB')) for n, _ in TILES]).astype('f4')
    X, Z = np.meshgrid(X0 + (np.arange(W) + .5) * R, Z0 + (np.arange(H) + .5) * R)
    x0, z0, x1, z1 = B.OUTLINE.bounds; i0, i1, j0, j1 = int((x0 - X0) / R) - 2, int((x1 - X0) / R) + 3, int((z0 - Z0) / R) - 2, int((z1 - Z0) / R) + 3
    sl = np.s_[j0:j1, i0:i1]; X, Z, p = X[sl], Z[sl], pic[sl].copy(); keep = p.copy(); pt = shapely.points(X, Z)
    ins = lambda g: np.where(shapely.contains_xy(g, X, Z), 1, -1) * shapely.distance(g.boundary, pt)          # (m inside an outline)
    A, M, D, E = (noise(c, n)[sl] for c, n in ((24, 3), (7, 3), (1.6, 2), (.7, 1)))
    lay = lambda c, k: p.__iadd__((c - p) * np.asarray(k, 'f4')[..., None])
    a, c = B.to_ac(X, Z)
    fray = lambda g, by=.35, soft=.3: step(-soft, soft, ins(g) + by * D + .5 * by * E)
    east, west, tar = ins(B.EASTSIDE), ins(B.WESTSIDE), ins(B.TAR)
    # ---- the two strips of green: mown by the circuit, left to itself by the oval
    lay(col(112, 128, 66) + (A * 10 + M * 9 + D * 9 + E * 5)[..., None] + np.clip(M - .3, 0, 1)[..., None] * col(40, 22, 14), step(-.3, .3, np.maximum(west, ins(B.ISLAND))))
    lay(col(108, 124, 66) + (M * 12 + D * 15 + E * 8)[..., None], step(-.3, .3, east))
    lay(col(150, 138, 110) + (D * 10 + E * 6)[..., None], step(-.3, .3, east) * step(-.05, .45, M + .5 * A) * .8)                     # (trodden and sandy between the weeds)
    # ---- the paving
    conc = col(141, 138, 133) + (A * 7 + M * 6 + D * 3.5)[..., None]
    lay(conc, step(-.25, .2, tar + .22 * D + .1 * E))
    lay(col(126, 123, 120) + (M * 7 + D * 4)[..., None], step(-.25, .2, tar + .2 * D) * step(-2, -16, a + 3 * M) * .8)                         # (the yard is tarmac, darker)
    lay(col(150, 139, 127) + (M * 7 + D * 5)[..., None], fray(B.STRIP, .08, .15))
    lay(col(152, 142, 120) + (D * 8)[..., None], step(1.2, .0, tar + .7 * D) * step(-.3, .1, tar) * step(-.2, .5, M + .2) * .6)           # (earth blown over its edges)
    # ---- loose ground
    lay(col(186, 172, 143) + (M * 8 + D * 8 + E * 6)[..., None], fray(B.SAND, 1.1, .6))
    for g in B.PADS: lay(col(172, 168, 158) + (M * 7 + D * 5)[..., None], fray(g, .45) * .94)
    lay(col(178, 166, 140) + (M * 9 + D * 9 + E * 7)[..., None], fray(B.RAMP, .6, .4))
    for g in B.BEDS: lay(col(160, 153, 139) + (D * 12 + E * 16)[..., None], fray(g, .5, .35))
    w = step(0, .5, ins(B.OUTLINE))[..., None]; pic[sl] = keep * (1 - w) + p * w
    out = np.clip(pic, 0, 255).astype('u1')
    if look: return Image.fromarray(out[sl]).resize(((i1 - i0) * 3, (j1 - j0) * 3)).save(look, quality=88)
    for n, y in TILES: Image.fromarray(out[y:y + 1024]).save(f'{F}/{n}.jpg', quality=88)
    print('two tiles written; now the packed ones')


if __name__ == '__main__':
    main()
