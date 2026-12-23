"""The ground picture of Tapa's autocross track as on a race day in the summer of 2023 (tools/tapa/cross/README.md).

The town's own picture there is a flight of 2025: the course half grown over, 0.6 m a pixel. Here the two squares of the
track (21_6, 22_6) are laid again from that flight at 16 tiles a square, 0.16 m a pixel over the track and half that
beside it, and on it, by the traced course (src/race/tapacross.json) and the lanes of lanes.json:
 - the course: brown damp clay, the driven line darker and smoother, tyre streaks along it, dry pale crumbs thrown to
   the edges, wetter in the hollows and drier over the crests (the laser's ground says where those are);
 - the banks beside it: pale sand and limestone where the ground is steep, washed down in streaks;
 - the lanes the race did not use: dry sand, the grass coming back over them;
 - the diggers' and wheels' own marks out of the spring picture of 2022, when all of it was bare, as light and shade.
The meadow round it is painted from what the summer flight has growing where (`meadow`), without its black shadows. The videos and the slanted photos of 2023 were only looked at: nothing here is made of them.

The ground's program reads what is bare from the colour (FIN_EARTH in src/world/terrain.js) and lays its stones there.
Writes public/data/tln/ortho/2{1,2}_6_*.jpg and .ktx2 (BASISU=/path/to/basisu, tools/bake/ortho-ktx2.mjs says how to get
it), the squares' tiles in public/data/tapa/meta.json, and the mask of bare ground for ground.py (run that after this).

  python3 tools/tapa/cross/paint.py [look.jpg]        (with a name: only the picture, to look at)
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lidar  # noqa: E402
import ortho  # noqa: E402

ROOT = os.path.join(HERE, '..', '..', '..')
X0, Z0, W, PX = 13120, 3200, 480, 3072          # nine tiles of 160 m, 1024 pixels each
R = W / PX
rng = np.random.default_rng(2023)
step = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))


def noise(shape, cell, octaves=3):
    """smooth noise about 0, -1 to 1, its broadest lumps `cell` pixels (one figure, or one a side)"""
    cy, cx = cell if isinstance(cell, tuple) else (cell, cell)
    out, amp = np.zeros(shape, 'float32'), 1.0
    for _ in range(octaves):
        g = rng.random((max(2, int(shape[0] / cy) + 2), max(2, int(shape[1] / cx) + 2)), 'float32') * 2 - 1
        out += amp * np.asarray(Image.fromarray(g).resize((shape[1], shape[0]), Image.BICUBIC))
        amp *= 0.5
        cy, cx = max(1, cy / 2), max(1, cx / 2)
    return out / 1.4


def blur(a, px):
    """a wide blur, worked at a quarter of the size"""
    h, w = a.shape
    s = np.asarray(Image.fromarray(a.astype('float32')).resize((w // 4, h // 4), Image.BOX))
    return np.asarray(Image.fromarray(ndimage.gaussian_filter(s, px / 4)).resize((w, h), Image.BILINEAR))


def meadow(photo, r):
    """the open ground as it stood on race day: a summer meadow, green with dry stretches and yellow flowers in it, where the
    flight has pale spring-like turf and black shadows of its own sun. What grew where is the flight's (its green, read broadly)
    and so are the tufts (its fine light and shade, kept small). Gives the picture and how much of each pixel is open ground
    (a roof, a yard or a road stays as it is)."""
    p, sh = photo.astype('float32'), photo.shape[:2]
    m = lambda metres: metres / r
    y = p @ np.float32([0.2126, 0.7152, 0.0722])
    g = (p[..., 1] - (p[..., 0] + p[..., 2]) / 2) / np.maximum(y, 24)
    dark = 1 - step(46, 84, blur(y, m(0.6)))
    lit = 1 - dark
    share = np.maximum(blur(lit, m(7)), 0.03)
    gl = blur(g * lit, m(7)) / share                                             # how green it is round here, the shadows left out
    open_ = np.maximum(step(0.015, 0.06, blur(g * lit, m(1.6)) / np.maximum(blur(lit, m(1.6)), 0.05)), dark)
    a, b, c = noise(sh, m(26)), noise(sh, m(6)), noise(sh, m(1.1), 2)
    dry = np.clip(0.95 - 3.0 * gl + 0.4 * a + 0.3 * b, 0, 1)[..., None]
    lush = np.clip(0.35 + 0.5 * a - 0.35 * b, 0, 1)[..., None]
    col = np.float32([132, 140, 78]) * (1 - lush) + np.float32([108, 126, 60]) * lush
    col = col + (np.float32([174, 164, 108]) - col) * dry
    tuft = np.clip(blur(y, max(4, m(0.25))) / np.maximum(blur(y, m(1.8)), 20), 0.72, 1.3)
    col = col * (0.5 + 0.5 * (tuft * lit + dark))[..., None] * (1 + 0.1 * c + 0.05 * b)[..., None]
    # (buttercups and hawkbit in some stretches, a few pixels each)
    fl = (rng.random(sh, 'float32') < 0.05 * r / R * step(0.35, 0.9, noise(sh, m(15)) + 0.4 * b)) & (dry[..., 0] < 0.6)
    col[fl] = col[fl] * 0.35 + np.float32([232, 208, 56]) * 0.65
    return col, open_


def lanes():
    """0 to 1: how much of a lane is left at each pixel"""
    d = json.load(open(f'{HERE}/lanes.json'))
    out = np.zeros((PX, PX), 'float32')
    for q in d['lanes']:
        im = Image.new('L', (PX // 2, PX // 2))
        p = [((x - X0) / R / 2, (z - Z0) / R / 2) for x, z in q['pts']]
        w = q['w'] / R / 2
        dr = ImageDraw.Draw(im)
        dr.line(p, fill=255, width=int(round(w)), joint='curve')
        for x, z in p:
            dr.ellipse((x - w / 2, z - w / 2, x + w / 2, z + w / 2), fill=255)
        a = ndimage.gaussian_filter(np.asarray(im).astype('float32') / 255, 0.9 / R / 2)
        out = np.maximum(out, q.get('left', 0.7) * np.asarray(Image.fromarray(a).resize((PX, PX), Image.BILINEAR)))
    return out


def course():
    """each pixel near the course: metres along it, metres to the left of its middle, half its width there, the line's place"""
    d = json.load(open(f'{ROOT}/src/race/tapacross.json'))
    L, Rr = np.array(d['L'], float), np.array(d['R'], float)
    M, n = (L + Rr) / 2, len(L)
    w = np.hypot(*(L - Rr).T)
    u = (L - Rr) / w[:, None]
    t = np.roll(M, -1, 0) - np.roll(M, 1, 0)
    ang = np.unwrap(np.arctan2(t[:, 1], t[:, 0]))
    turn = ndimage.gaussian_filter1d(np.roll(ang, -3) - np.roll(ang, 3), 6, mode='wrap') / 6          # radians a metre, to the right positive
    turn[np.abs(turn) > 0.5] = 0
    # (the driven line: to the inside of a bend, a little out before it and after it)
    line = -np.clip(ndimage.gaussian_filter1d(turn, 5, mode='wrap') * 26, -0.55, 0.55) + 0.25 * np.clip(ndimage.gaussian_filter1d(turn, 30, mode='wrap') * 26, -1, 1)
    t /= np.hypot(*t.T)[:, None]
    gz, gx = np.mgrid[0:PX, 0:PX]
    xy = np.stack([X0 + (gx.ravel() + 0.5) * R, Z0 + (gz.ravel() + 0.5) * R], 1).astype('float32')
    near = np.zeros((PX // 8, PX // 8), bool)
    c = ((M - [X0, Z0]) / R / 8).astype(int)
    ok = (c >= 0).all(1) & (c < PX // 8).all(1)
    near[c[ok, 1], c[ok, 0]] = True
    near = ndimage.distance_transform_edt(~near) * 8 * R < 17
    near = np.repeat(np.repeat(near, 8, 0), 8, 1).ravel()
    i = np.nonzero(near)[0]
    _, k = cKDTree(M).query(xy[i], workers=-1)
    e = np.clip(((xy[i] - M[k]) * t[k]).sum(1), -0.75, 0.75)
    f = k + e
    a = np.floor(f).astype(int)
    e = f - a
    at = lambda v: v[a % n] * (1 - e) + v[(a + 1) % n] * e
    q = (xy[i, 0] - at(M[:, 0])) * at(u[:, 0]) + (xy[i, 1] - at(M[:, 1])) * at(u[:, 1])
    return i, f % n, q, at(w) / 2, at(line)


def main():
    J = [('of2025pria', X0, Z0, W, W, PX), ('of2022aero', X0, Z0, W, W, PX)]
    with ThreadPoolExecutor(2) as p:
        summer, spring = p.map(lambda j: ortho.photo(*j), J)
    g = lidar.ground()
    # (the ground: how steep, and how it lies against what is round it)
    sm = ndimage.gaussian_filter(g, 1.5)
    gz, gx = np.gradient(sm, lidar.R)
    steep, lie = np.hypot(gx, gz), sm - ndimage.gaussian_filter(sm, 9 / lidar.R)
    jj, ii = np.mgrid[0:PX // 2, 0:PX // 2]
    c = [(Z0 + (jj + 0.5) * R * 2 - lidar.Z0) / lidar.R - 0.5, (X0 + (ii + 0.5) * R * 2 - lidar.X0) / lidar.R - 0.5]
    up = lambda a: np.asarray(Image.fromarray(ndimage.map_coordinates(a, c, order=1, mode='nearest').astype('float32')).resize((PX, PX), Image.BILINEAR))
    steep, lie, shade = up(steep), up(lie), up(np.clip(1 + 0.35 * (gx * 0.8 + gz * 0.6), 0.75, 1.2))
    Y = summer.astype('float32') @ np.float32([0.2126, 0.7152, 0.0722])
    green = (summer[..., 1].astype('float32') - (summer[..., 0].astype('float32') + summer[..., 2]) / 2) / np.maximum(Y, 8)
    leafy = step(0.1, 0.24, blur(green, 5)) * 0.7 + 0.3 * step(0.08, 0.25, green)          # 0 bare or dry in 2025, 1 grass
    Ys = spring.astype('float32') @ np.float32([0.2126, 0.7152, 0.0722])
    marks = np.clip(Ys / np.maximum(blur(Ys, 14), 20), 0.7, 1.25)                           # the diggers' marks as light and shade
    pale = step(150, 200, blur(Ys, 5))
    A, B, C = noise((PX, PX), 170), noise((PX, PX), 44), noise((PX, PX), 9, 2)
    fine = rng.random((PX, PX), 'float32') * 2 - 1

    lane = lanes() * (0.72 + 0.4 * B)
    i, s, q, half, line = course()
    n = 1416
    # (streaks along it: noise on a sheet as long as the course, a pixel 0.5 m along and 0.08 m across)
    sheet = noise((n * 2, 400), (26, 5), 3) * 0.6 + noise((n * 2, 400), (9, 2.2), 2) * 0.55
    v = np.clip((q * 12.5 + 200), 0, 399).astype(int)
    st = sheet[np.clip((s * 2).astype(int), 0, n * 2 - 1), v]
    e = np.abs(q) / half                                                                   # 1 at the border
    on, streak, worn, crumbs, past = (np.zeros(PX * PX, 'float32') for _ in range(5))
    past[:] = 99
    past[i] = np.abs(q) - half
    wob = B.ravel()[i] * 0.8 + C.ravel()[i] * 0.35
    on[i] = 1 - step(-0.7, 0.6, np.abs(q) - half + wob)
    streak[i] = st
    lq = (q - line * half) / 2.3
    worn[i] = np.exp(-lq * lq) + 0.45 * np.exp(-((lq - 1.35) ** 2) * 4) + 0.45 * np.exp(-((lq + 1.35) ** 2) * 4)
    crumbs[i] = step(0.62, 0.98, e) * (1 - step(1.0, 1.35, e))
    on, streak, worn, crumbs, past = (a.reshape(PX, PX) for a in (on, streak, worn, crumbs, past))
    bank = (1 - step(2.4, 7.5, past + 1.5 * A)) * step(0.08, 0.3, blur(steep, 6)) * step(-0.8, 0.0, A * 0.5 + B * 0.7 + 0.4 * pale) * (1 - on)
    bank = np.maximum(bank, (1 - step(0.4, 3.8, past + 1.6 * B + 1.2 * A)) * (1 - on) * 0.95 * (1 - 0.3 * leafy))
    dry = pale * (1 - leafy) * np.maximum(step(0.12, 0.32, steep) * 0.7, 0.45 * step(-0.1, 0.5, A + 0.5 * B))                                # bare slopes further off
    sand = np.clip(np.maximum(np.maximum(lane * (0.98 - 0.5 * leafy + 0.3 * B), bank), dry * (1 - on)), 0, 1)

    # (how wet: the hollows, the line, broad patches; a crest dries first)
    wet = np.clip(0.36 - 0.55 * np.clip(lie, -0.8, 0.8) + 0.42 * A + 0.26 * B + 0.24 * worn - 0.5 * crumbs, 0, 1)[..., None]
    col = lambda *c: np.float32(c)
    # (little blue in all of it: the evening's violet sky light adds plenty, and with a photo's own share the clay read lilac)
    clay = col(184, 164, 112) * (1 - wet) + col(133, 114, 72) * wet
    clay = clay * (1 + 0.17 * streak * (1 - 0.3 * worn) + 0.07 * C + 0.045 * fine)[..., None] * (0.55 + 0.45 * marks)[..., None]
    clay = clay + (col(198, 176, 128) - clay) * (0.7 * crumbs * step(-0.35, 0.5, B + 0.6 * C))[..., None]
    lime = col(203, 182, 131) * (1 + 0.1 * A + 0.07 * B)[..., None] + col(6, 8, 14) * (C * 2)[..., None]
    lime = lime * np.maximum(0.4 + 0.6 * marks, 0.93)[..., None] * (1 + 0.05 * fine)[..., None]
    grass, _ = meadow(summer, R)
    out = grass + (lime - grass) * sand[..., None]
    out = out + (clay - out) * on[..., None]
    # (single stones and clods, limestone mostly: on the banks and along the borders)
    stone = (rng.random((PX, PX), 'float32') < 0.012 * np.clip(crumbs * 1.2 + bank * 1.5 + 0.35 * dry + 0.25 * lane, 0, 1.6))
    fat = ndimage.maximum_filter(stone & (rng.random((PX, PX), 'float32') < 0.4), 2) | stone
    out[fat] = out[fat] * 0.35 + np.float32([222, 209, 170]) * 0.65 * (0.8 + 0.3 * rng.random((int(fat.sum()), 1), 'float32'))
    out = out * (1 + (shade - 1) * np.clip(on + sand, 0, 1))[..., None]
    pic = np.clip(out, 0, 255).astype('uint8')
    if len(sys.argv) > 1:
        Image.fromarray(pic).save(sys.argv[1], quality=90)
        return

    # ---- the tiles: sixteen a square, those off the track at half size from the same flight
    sectors = []
    with ThreadPoolExecutor(2) as p:
        wide = dict(zip((21, 22), p.map(lambda sx: ortho.photo('of2025pria', -800 + sx * 640, 3040, 640, 640, 2048), (21, 22))))
    for sx in wide:
        field, open_ = meadow(wide[sx], 640 / 2048)
        p = wide[sx].astype('float32')
        wide[sx] = np.clip(p + (field - p) * open_[..., None], 0, 255).astype('uint8')
    bare = np.zeros((640, 1280), bool)
    hard = np.asarray(Image.fromarray(((np.clip(on + sand, 0, 1)) * 255).astype('uint8')).resize((W, W), Image.BOX)) > 118
    bare[Z0 - 3040:Z0 - 3040 + W, X0 - 12640:X0 - 12640 + W] = hard
    np.save(f'{lidar.CACHE}/tapa-bare.npy', bare)
    for sx in (21, 22):
        x0 = -800 + sx * 640
        for tz in range(4):
            for tx in range(4):
                a, b = x0 + tx * 160 - X0, 3040 + tz * 160 - Z0
                f = f'{ROOT}/public/data/tln/ortho/{sx}_6_{tx}_{tz}.jpg'
                if 0 <= a < W and 0 <= b < W:
                    a, b = int(a / R), int(b / R)
                    im = pic[b:b + 1024, a:a + 1024]
                else:
                    im = wide[sx][tz * 512:tz * 512 + 512, tx * 512:tx * 512 + 512]
                Image.fromarray(im).save(f, quality=84)
                sectors.append(f)
    meta = f'{ROOT}/public/data/tapa/meta.json'
    text = open(meta).read()
    d = json.loads(text)
    for q in d['sector']['list']:
        if q[1] == 6 and q[0] in (21, 22):
            q[2] = 4
    json.dump(d, open(meta, 'w'), separators=(',', ':') if ', ' not in text[:200] else (', ', ': '))
    basisu = os.environ.get('BASISU', 'basisu')
    if basisu == 'none':
        return print('the JPGs alone, to look at with ?ktx2=0')
    with ThreadPoolExecutor(4) as p:
        list(p.map(lambda f: subprocess.run([basisu, '-ktx2', '-mipmap', '-y_flip', '-q', '255', '-comp_level', '2', f, '-output_file', f[:-4] + '.ktx2'],
                                            check=True, stdout=subprocess.DEVNULL), sectors))
    print(len(sectors), 'tiles', round(sum(os.path.getsize(f) + os.path.getsize(f[:-4] + '.ktx2') for f in sectors) / 1e6, 1), 'MB')


if __name__ == '__main__':
    main()
