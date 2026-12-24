"""The clouds high over the ones that stand on their own (clouds.py), as they are seen from the ground, one square that repeats:

    python3 tools/sky/layers.py [--sheet out.png]

Altocumulus stratiformis (the WMO's middle level, 2 to 7 km up): rounded heads in rows and flocks, each one to five degrees across
seen from below, the size that tells it from the low clouds and the high ones; a square of 8 km. Its light is walked through its
water as in volume.py's clouds, once for the low sun from one side (the game turns the square to where the sun stands) and once
for the sky. Cirrus fibratus and uncinus (the high level, 5 to 13 km): ice falling out of small heads and drawn into long hooked
threads by the wind; a square of 24 km. Out: public/data/sky/layers.bin (pack.py), 1024 x 1024: the sun's light on the altocumulus and how
solid it is, the sky's light on it and the cirrus; and layers-s.bin, half the size, for phones.
"""
import argparse, math, os, time
import numpy as np
from numba import njit, prange
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from pack import write

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
N = 1024
G = 0.82


def pnoise(n, cells, seed, octaves=4, gain=0.5):
    """A smooth noise that repeats: `cells` across the square, each octave twice as fine."""
    rng = np.random.default_rng(seed)
    out, amp, tot = np.zeros((n, n), np.float32), 1.0, 0.0
    for o in range(octaves):
        c = cells * 2 ** o
        if c > n // 2: break
        g = rng.random((c, c)).astype(np.float32)
        u = (np.arange(n) + 0.5) / n * c - 0.5
        yy, xx = np.meshgrid(u, u, indexing='ij')
        out += amp * map_coordinates(g, [yy, xx], order=3, mode='grid-wrap'); tot += amp; amp *= gain
    out /= tot
    return (out - out.mean()) / out.std()


@njit(cache=True, fastmath=True)
def heaped(n, balls):
    """Soft round heaps laid over one another, the square repeating: x, y, how wide, how high."""
    out = np.zeros((n, n), np.float32)
    for x, y, r, a in balls:
        m = int(2.6 * r) + 1
        for j in range(int(y) - m, int(y) + m + 1):
            for i in range(int(x) - m, int(x) + m + 1):
                d = ((i + 0.5 - x) ** 2 + (j + 0.5 - y) ** 2) / (r * r)
                if d < 6.5: out[j % n, i % n] += a * math.exp(-d)
    return out


@njit(parallel=True, cache=True, fastmath=True)
def reach(rho, sigma, sx, sy, sz, step):
    """How much of the light from (sx, sy, sz) comes to each cell (z up, the square repeating to all sides)."""
    nz, ny, nx = rho.shape
    out = np.zeros((nz, ny, nx), np.float32)
    for iy in prange(ny):
        for ix in range(nx):
            for iz in range(nz):
                x, y, z, t = ix + 0.5, iy + 0.5, iz + 0.5, 0.0
                while True:
                    x += sx * step; y += sy * step; z += sz * step
                    if z >= nz or z < 0: break
                    t += rho[int(z), int(y) % ny, int(x) % nx]
                out[iz, iy, ix] = math.exp(-sigma * step * t)
    return out


@njit(cache=True, fastmath=True)
def hg(c, g):
    d = 1 + g * g - 2 * g * c
    return (1 - g * g) / (4 * math.pi * d * math.sqrt(d))


@njit(parallel=True, cache=True, fastmath=True)
def below(rho, Ts, Qs, Tu, Qu, sigma, S, spp):
    """The square as an eye straight below sees it: the sun's light and the sky's, each a walk through the water a sample."""
    nz, ny, nx = rho.shape
    out = np.zeros((ny, nx, 2), np.float32)
    for py in prange(ny):
        np.random.seed(py * 5167 + 3)
        for px in range(nx):
            a0 = a1 = 0.0
            for s in range(spp):
                x, y, z = px + np.random.random(), py + np.random.random(), 0.0
                dx, dy, dz, g, sg = 0.0, 0.0, 1.0, G, sigma
                for n in range(140):
                    hit = False
                    while True:
                        t = -math.log(1 - np.random.random()) / sg
                        x += dx * t; y += dy * t; z += dz * t
                        if z < 0 or z >= nz: break
                        if np.random.random() < rho[int(z), int(y) % ny, int(x) % nx]:
                            hit = True; break
                    if not hit: break
                    iz, iy, ix = int(z), int(y) % ny, int(x) % nx
                    if n < 6:
                        a0 += Ts[iz, iy, ix] * hg(dx * S[0] + dy * S[1] + dz * S[2], G); a1 += Tu[iz, iy, ix] * 0.5 * (hg(dz, G) + 0.0796)
                    else:
                        a0 += Qs[iz, iy, ix] * 0.0796; a1 += Qu[iz, iy, ix] * 0.0796
                    if n == 5: sg, g = sigma * (1 - G), 0.0
                    c = 2 * np.random.random() - 1
                    if g > 0:
                        q = (1 - g * g) / (1 - g + 2 * g * np.random.random()); c = (1 + g * g - q * q) / (2 * g)
                    si, ph = math.sqrt(max(0.0, 1 - c * c)), 2 * math.pi * np.random.random()
                    if abs(dz) > 0.99999: ex, ey, ez = si * math.cos(ph), si * math.sin(ph), c * (1 if dz > 0 else -1)
                    else:
                        r = math.sqrt(1 - dz * dz)
                        ex = si * (dx * dz * math.cos(ph) - dy * math.sin(ph)) / r + dx * c
                        ey = si * (dy * dz * math.cos(ph) + dx * math.sin(ph)) / r + dy * c
                        ez = -si * math.cos(ph) * r + dz * c
                    m = 1 / math.sqrt(ex * ex + ey * ey + ez * ez); dx, dy, dz = ex * m, ey * m, ez * m
            out[py, px, 0], out[py, px, 1] = a0 / spp * math.pi, a1 / spp * math.pi
    return out


def altocumulus():
    # the heads: each a soft heap with smaller ones on it, some 200 to 400 m across, in rows here and there (undulatus), small and
    # apart where a flock thins out, side by side in its middle
    rng = np.random.default_rng(77)
    patch, size, rows = pnoise(N, 3, 9, 4, 0.55), pnoise(N, 4, 21, 2), pnoise(N, 3, 22, 2)
    wx, wy = [13 * pnoise(N, 6, q, 4, 0.55) for q in (1, 2)]
    balls = []
    across = 30                                                # (rows 34 px apart, their heads 30)
    for j in range(across):
        for i in range(across + 4):
            u, v = (i + rng.uniform(-0.36, 0.36) + 0.5 * (j % 2)) / (across + 4) * N, (j + rng.uniform(-0.3, 0.3)) / across * N
            a, b = int(v) % N, int(u) % N
            x, y, p = u + wx[a, b], v + wy[a, b], patch[a, b]
            if p < -0.9 + 0.5 * rng.random(): continue
            r = (12.5 + 3.5 * size[a, b] + rng.uniform(-4.5, 4)) * min(1.12, max(0.45, 0.92 + 0.22 * p))
            t = rng.uniform(0.7, 1.15)
            balls.append((x, y, r, t))
            for _ in range(6):
                q, w = rng.uniform(0, 2 * math.pi), rng.uniform(0.45, 1.0) * r
                balls.append((x + math.cos(q) * w * 1.1, y + math.sin(q) * w * 0.9, r * rng.uniform(0.3, 0.55), t * rng.uniform(0.2, 0.5)))
    f = heaped(N, np.array(balls)) - 0.42 + 0.10 * np.clip(patch, -1, 1.5)
    top = np.where(f > 0, np.power(np.maximum(f, 1e-6), 0.7) * 11.0, f * 14.0)
    # the water: soft all through, more over than under the middle, its skin of cotton: a fine noise that changes with the height
    nz = 34
    cotton = 0.62 * pnoise(N, 70, 41, 4, 0.6) + 0.38 * pnoise(N, 28, 42, 3)
    rho = np.zeros((nz, N, N), np.float32)
    for z in range(nz):
        h = z + 0.5 - nz * 0.36
        c = np.roll(cotton, (5 * z, 3 * z), (0, 1))
        rho[z] = np.clip((top - abs(h) * (1.4 if h < 0 else 0.7) + 5.2 * c) / 13.0, 0, 1)
    sig = 0.30
    el = math.radians(20)
    S = np.array([math.cos(el), 0.0, math.sin(el)])
    t = time.time()
    Ts = reach(rho, sig, S[0], S[1], S[2], 1.0); Tu = reach(rho, sig, 0.0, 0.0, 1.0, 1.0)
    im = below(rho, Ts, Ts ** (1 - G), Tu, Tu ** (1 - G), sig, S, 40)
    A = 1 - np.exp(-sig * rho.sum(0))
    print('altocumulus', time.time() - t, 's, solid', (A > .5).mean(), [float(np.percentile(im[..., i][A > .6], p)) for i in (0, 1) for p in (10, 90)])
    own = im / np.maximum(A, 0.03)[..., None]
    own[..., 1] /= 3.2                      # (thin cloud under an evening sky is as bright as this)
    s = np.clip(A * 6, 0, 1)
    for i in (0, 1):
        v = own[..., i]; wide = gaussian_filter(v * s, 5, mode='wrap') / np.maximum(gaussian_filter(s, 5, mode='wrap'), 1e-2)
        v = np.minimum(v, wide * 2.5 + 0.05)
        near = gaussian_filter(v * s, 0.9, mode='wrap') / np.maximum(gaussian_filter(s, 0.9, mode='wrap'), 1e-3)
        own[..., i] = near * s + wide * (1 - s)
    return own, A


@njit(parallel=True, cache=True, fastmath=True)
def combed(src, vx, vy, back, ahead):
    """A picture drawn out along the wind: each point the mean of what lies up the stream from it, thinning with the way."""
    n = src.shape[0]
    out = np.zeros((n, n), np.float32)
    for iy in prange(n):
        for ix in range(n):
            tot = acc = 0.0
            for sign, L in ((-1.0, back), (1.0, ahead)):
                x, y = ix + 0.5, iy + 0.5
                for k in range(int(L * 3)):
                    i, j = int(y) % n, int(x) % n
                    w = math.exp(-k / L)
                    acc += w * src[i, j]; tot += w
                    x += sign * vx[i, j]; y += sign * vy[i, j]
            out[iy, ix] = acc / tot
    return out


def cirrus():
    rng = np.random.default_rng(31)
    # the wind up there: mostly one way, bending slowly
    a = 0.15 * pnoise(N, 2, 11, 2) + 0.06 * pnoise(N, 5, 12, 3)
    vx, vy = np.cos(a).astype(np.float32), np.sin(a).astype(np.float32)
    patch = pnoise(N, 2, 13, 4, 0.6)
    grain = gaussian_filter(rng.random((N, N)), 1.5, mode='wrap').astype(np.float32)
    seeds = (rng.random((N, N)) < 0.004 * np.clip(0.4 + patch, 0, 2)).astype(np.float32)          # (the heads the ice falls from)
    seeds = gaussian_filter(seeds, 1.2, mode='wrap') * 60
    long = combed(grain, vx, vy, 150, 40); long = (long - long.mean()) / long.std()
    mid = combed(gaussian_filter(grain, 3.5, mode='wrap'), vx, vy, 45, 20); mid = (mid - mid.mean()) / mid.std()
    tails = combed(seeds, vx, vy, 90, 3)
    haze = 0.5 + 0.5 * np.tanh(0.9 * patch + 0.65 * pnoise(N, 5, 14, 5, 0.6))
    # (ice is not combed hair: a cotton of its own sizes lies over the threads, and they are faint in it)
    cotton = pnoise(N, 14, 15, 6, 0.62); cotton = combed(cotton, vx, vy, 14, 8); cotton = (cotton - cotton.mean()) / cotton.std()
    v = haze ** 1.9 * np.clip(0.34 + 0.045 * long + 0.10 * mid + 0.13 * cotton, 0, None) + 0.42 * tails * np.clip(0.8 + 0.2 * long, 0, 2)
    v = gaussian_filter(v, 0.7, mode='wrap') - 0.07
    return np.clip(v * 1.15, 0, 1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--sheet', default=''); ap.add_argument('--out', default=os.path.join(ROOT, 'public/data/sky'))
    a = ap.parse_args()
    ci = cirrus()
    own, A = altocumulus()
    os.makedirs(a.out, exist_ok=True)
    write(f'{a.out}/layers', dict(cover=A, sun=np.sqrt(np.clip(own[..., 0] / 0.6, 0, 1)), sky=np.sqrt(np.clip(own[..., 1], 0, 1)), ice=np.sqrt(ci)),
          [('L', 'cover', 'sun'), ('M', 'ice', 'sky')], {'puffs': 8000, 'threads': 24000})
    if a.sheet:
        bg = np.array((0.16, 0.24, 0.5))
        c = own[..., 0:1] * np.array((3.2, 2.2, 1.5)) + own[..., 1:2] * np.array((0.75, 0.74, 0.95)); c = c * A[..., None] + bg * (1 - A[..., None])
        d = bg + (np.array((1.0, 0.86, 0.75)) - bg) * ci[..., None]
        Image.fromarray((np.power(np.clip(1 - np.exp(-1.3 * np.concatenate([c, d], 1)), 0, 1), 1 / 2.2) * 255).astype(np.uint8)).save(a.sheet)


if __name__ == '__main__': main()
