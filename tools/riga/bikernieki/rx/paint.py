"""The ground picture round the rallycross track (tools/riga/bikernieki/README.md, "The rallycross track").

The circuit's picture (../paint.py) has the building site of 2016 here: yellow sand where the road was being graded. Ten years on it is grass with
trodden earth behind the walls, and the road's own mix of minerals and cement thrown over its verges. So inside this track's outline, and on
that sand, the picture is laid anew over the commit's own (rxframe.BASE), never over itself; everything else keeps its pixels.
Writes the tiles of 13_-2 and 13_-1 that it touches; then their packed pictures: rm those .ktx2, BASISU=... node tools/bake/ortho-ktx2.mjs public/data/riga/ortho

    python tools/riga/bikernieki/rx/paint.py [look.jpg]
"""
import io
import sys

import numpy as np
import shapely
from PIL import Image, ImageDraw
from rxframe import F, RX, SQUARES, base, plan, smooth, speedway
from scipy import ndimage as ndi

X0, Z0, S = 7520.0, -2080.0, 0.3125
W, H, T = 2048, 4096, 1024
rng = np.random.default_rng(2026)
col = lambda *c: np.float32(c)
step = lambda a, b, v: smooth((v - a) / (b - a)).astype('float32')
SITE = [(7650, -1700), (7735, -1688), (7780, -1560), (7862, -1530), (7905, -1470), (7930, -1385), (7880, -1372), (7650, -1372)]       # where the yellow sand is this track's own
TRAP = [('R', 484, 541, 2.2, 9.0)]                                       # gravel to stop in: side, from, to, metres past the border
LANE = [(7747, -1541), (7775, -1536), (7812, -1526), (7850, -1515), (7862, -1512), (7860, -1505), (7840, -1508), (7800, -1517), (7776, -1521), (7760, -1519), (7750, -1524)]     # the other lane, shut at both ends


def noise(m, octaves=3):
    out, amp, c = np.zeros((H, W), 'float32'), 1.0, m / S
    for _ in range(octaves):
        g = rng.random((int(H / c) + 2, int(W / c) + 2), 'float32') * 2 - 1
        out += amp * np.asarray(Image.fromarray(g).resize((W, H), Image.BICUBIC))
        amp, c = amp / 2, max(1, c / 2)
    return out / 1.4


def rast(shape):
    im = Image.new('L', (W, H))
    d = ImageDraw.Draw(im)
    for g in getattr(shape, 'geoms', [shape]):
        for ring, v in [(g.exterior, 255)] + [(q, 0) for q in g.interiors]:
            d.polygon([((x - X0) / S - 0.5, (z - Z0) / S - 0.5) for x, z in ring.coords], fill=v)
    return np.asarray(im) > 127


def band(side, m0, m1, d0, d1):
    m = np.arange(m0, m1 + 1, 2.0)
    s = 1 if side == 'R' else -1
    h = np.interp(m, np.arange(RX.N) * RX.STEP, RX.W) / 2
    return shapely.Polygon(np.r_[RX.at(m, s * (h + d0)), RX.at(m, s * (h + d1))[::-1]]).buffer(0)


def main():
    pic = np.zeros((H, W, 3), 'float32')
    for k, sq in enumerate(SQUARES):
        for i in range(2):
            for j in range(2):
                pic[k * 2 * T + j * T:(k * 2 + 1) * T + j * T, i * T:(i + 1) * T] = np.asarray(Image.open(io.BytesIO(base(f'public/data/riga/ortho/{sq}_{i}_{j}.jpg'))).convert('RGB'))
    was = pic.copy()
    gx, gz = np.meshgrid(X0 + (np.arange(W) + 0.5) * S, Z0 + (np.arange(H) + 0.5) * S)
    m, q, out = (np.full((H, W), v, 'float32') for v in (0, 0, 99))
    circ = np.full((H, W), 99, 'float32')
    ok = (gx > 7600) & (gx < 8010) & (gz > -1790) & (gz < -1350)
    for a, b, c in [(m, q, out)]:
        r = RX.of(gx[ok], gz[ok], 30.0)
        a[ok], b[ok], c[ok] = r[0], r[1], np.where(np.isfinite(r[2]), r[2], 99)
    r = F.of(gx[ok], gz[ok], 30.0)[2]
    circ[ok] = np.where(np.isfinite(r), r, 99)
    A, B, C = noise(30), noise(9), noise(2.6, 2)
    fine = 1 + noise(0.9, 2) * 0.075 + noise(0.45, 1) * 0.06
    P = plan()
    dry = np.clip(0.42 + 0.34 * A + 0.34 * B + 0.14 * C, 0, 1)[..., None]
    grass = col(98, 124, 54) + (col(152, 150, 88) - col(98, 124, 54)) * dry
    lawn = (col(102, 144, 54) + (col(124, 154, 66) - col(102, 144, 54)) * np.clip(0.5 + 0.5 * A + 0.4 * C, 0, 1)[..., None]) * (1 + 0.07 * B)[..., None]
    earth = col(143, 128, 98) * (1 + 0.1 * B + 0.07 * C)[..., None]
    mix = col(190, 179, 158) * (1 + 0.05 * A + 0.06 * C)[..., None]
    lay = lambda t, k: pic + (t - pic) * np.clip(k, 0, 1)[..., None]
    # ---- the building site's sand under ten years of grass, worn through in patches
    sand = (was[..., 0] - was[..., 2] > 52) & (was[..., 0] > 150) & rast(shapely.Polygon(SITE))
    sand = ndi.binary_opening(ndi.binary_closing(sand, iterations=6), iterations=3)
    k = np.clip(ndi.gaussian_filter(ndi.binary_dilation(sand, iterations=4).astype('float32'), 2.2) * 1.15, 0, 1)
    pic = lay(grass, k)
    pic = lay(earth, k * step(0.15, 0.75, B + 0.6 * C + 0.35 * A) * 0.8)
    # ---- the verge: mown for some four metres, then trodden earth where the walls stand
    hard = ndi.gaussian_filter(((np.ptp(was, axis=2) < 34) & (was.mean(2) > 118)).astype('float32'), 1.5) * (1 - k)            # (paving that lies there)
    away = step(0.5, 1.6, circ)
    v = (1 - step(3.4, 5.2, out + 0.8 * B)) * away * (1 - step(0.25, 0.6, hard))
    pic = lay(lawn, v * 0.92)
    pale = np.zeros((H, W), 'float32')
    for a, b in P['pale']:
        pale = np.maximum(pale, step(a - 1.5, a + 1.5, m) * (1 - step(b - 1.5, b + 1.5, m)))
    pic = lay(earth, away * (1 - step(0.2, 0.9, np.abs(out - 2.6 - 0.7 * B) - 0.5)) * step(-0.1, 0.6, A + 0.5 * C) * 0.6 * (1 - hard))
    # ---- what the wheels throw out along the pale part: thick at the border, gone after some three metres, further out in the bends
    thrown = np.zeros((H, W), 'float32')
    for ring in P['areas']['dust']:
        d = rast(shapely.Polygon(ring))
        e = ndi.distance_transform_edt(~d) * S - ndi.distance_transform_edt(d) * S
        thrown = np.maximum(thrown, 1 - step(-0.7, 1.6, e + 0.9 * B + 0.7 * C))
    pic = lay(mix * 0.97, thrown * away * (0.9 - 0.35 * step(0.2, 0.9, C - 0.4 * B)))
    for t in TRAP:
        d = rast(band(*t))
        e = ndi.distance_transform_edt(~d) * S - ndi.distance_transform_edt(d) * S
        pic = lay(col(208, 200, 180) * (1 + 0.06 * C)[..., None], (1 - step(-0.3, 0.7, e + 0.3 * C)) * away)
    d = rast(shapely.Polygon(LANE))
    e = ndi.distance_transform_edt(~d) * S - ndi.distance_transform_edt(d) * S
    pic = lay(mix * (0.96 + 0.05 * B)[..., None], (1 - step(-0.4, 1.0, e + 0.6 * C)) * (0.95 - 0.4 * step(0.1, 0.8, A + 0.6 * B)))
    # ---- under the road its own colour, so no green shows at its edges from afar
    on = (1 - step(0.0, 0.55, out)) * step(0.0, 0.5, circ)
    pic = lay(mix * pale[..., None] + col(128, 125, 122) * (1 - pale)[..., None], on)
    touched = (np.abs(pic - was).max(2) > 0.5) & ~rast(speedway())
    pic = np.where(touched[..., None], pic * fine[..., None], was)
    pic = np.clip(pic, 0, 255).astype('uint8')
    if len(sys.argv) > 1:
        Image.fromarray(pic[int(300 / S):int(730 / S), int(80 / S):int(500 / S)]).save(sys.argv[1], quality=86)
        return
    for k, sq in enumerate(SQUARES):
        for i in range(2):
            for j in range(2):
                cut = np.s_[k * 2 * T + j * T:(k * 2 + 1) * T + j * T, i * T:(i + 1) * T]
                if touched[cut].any():
                    Image.fromarray(pic[cut]).save(f'{F.RIGA}/ortho/{sq}_{i}_{j}.jpg', quality=84)
                    print(sq, i, j, f'{touched[cut].mean():.3f}')


if __name__ == '__main__':
    main()
