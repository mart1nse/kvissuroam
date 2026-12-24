"""The pictures of the clouds of a page with the new sky (src/world/realclouds.js), out of clouds modelled as volumes:

    python3 tools/sky/clouds.py [--draft] [--only heap0,shred1] [--sheet out.png] [--pack]        (numpy, scipy, numba, pillow; half an hour)

Each cloud is a heap of water grown as a real one of its kind is (the WMO's genera: cumulus humilis, mediocris and congestus,
stratocumulus, the torn stratus fractus that hangs at the treetops), and the light's way through it is walked for the six ways the
sun may stand from it (volume.py). Out: public/data/sky/clouds.bin (pack.py: how solid each is and its light from above, from the
right, the left, the eye's side and from behind, 2048 x 2048, square roots of the light, and where each cloud stands in them)
and clouds-s.bin, half the size, for phones.
"""
import argparse, json, math, os, time, zlib
import numpy as np
from numba import njit, prange
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
from pack import write
from volume import DIRS, billow, fbm, lights, splat, trace, vnoise

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
G = 0.82                 # how much droplets throw light on ahead
# name: kind, cell in the picture (x, y, w, h), how far up the eye looks at it (degrees), its own figures
CELLS = {}
for i in range(4): CELLS[f'tower{i}'] = dict(kind='tower', at=(512 * i, 0, 512, 512), up=7)
for i in range(4): CELLS[f'heap{i}'] = dict(kind='heap', at=(512 * i, 512, 512, 256), up=8)
for i in range(4): CELLS[f'flat{i}'] = dict(kind='flat', at=(512 * i, 768, 512, 256), up=9)
for i in range(4): CELLS[f'bank{i}'] = dict(kind='bank', at=(1024 * (i % 2), 1024 + 256 * (i // 2), 1024, 256), up=9)
for i in range(4): CELLS[f'under{i}'] = dict(kind='under', at=(512 * i, 1536, 512, 256), up=38)
for i in range(4): CELLS[f'shred{i}'] = dict(kind='shred', at=(512 * i, 1792, 512, 256), up=14)


def grow(rng, thermals, gens=((15, 0.46), (9, 0.44)), up=0.75, flat=1.0):
    """Balls budding out of balls: bubbles of rising air, each with smaller ones on its upper skin."""
    out, gen = list(thermals), list(thermals)
    for n, k in gens:
        nxt = []
        for x, y, z, r in gen:
            for _ in range(n):
                u = rng.normal(size=3)
                if rng.random() < up: u[1] = abs(u[1])
                u /= np.linalg.norm(u)
                rr = r * k * rng.uniform(0.6, 1.35)
                nxt.append((x + u[0] * r * 1.02, y + u[1] * r * 1.02 * flat, z + u[2] * r * 1.02, rr))
        out += nxt; gen = nxt
    return np.array(out)


def body(kind, rng):
    """The thermals of a cloud of this kind, a cloud a unit or so to each side of its middle, its base at y 0."""
    b = []
    if kind == 'tower':
        for i in range(9):                               # the foot: low heaps side by side
            x, z = rng.uniform(-0.8, 0.8), rng.uniform(-0.45, 0.45)
            r = rng.uniform(0.16, 0.27) * (1 - 0.35 * abs(x))
            b.append((x, r * 0.45, z, r))
        for i in range(4):                               # the towers: bubbles one over another, the middle one tallest
            x, z = rng.normal(0, 0.3), rng.normal(0, 0.18)
            top = (1.25 if i == 0 else rng.uniform(0.5, 1.0)) * (1 - 0.35 * abs(x)); y, r = 0.12, rng.uniform(0.24, 0.32)
            lean = rng.normal(0.05, 0.06)
            while y + r < top:
                b.append((x, y, z, r)); y += r * 0.62; x += lean * r + rng.normal(0, 0.05); z += rng.normal(0, 0.04)
                r *= rng.uniform(0.9, 1.04) if y < top * 0.6 else 0.86
    elif kind in ('heap', 'under'):
        mid = rng.normal(0, 0.2)
        for i in range(16):
            x, z = rng.uniform(-0.95, 0.95), rng.uniform(-0.5, 0.5)
            hgt = math.exp(-((x - mid) / 0.5) ** 2)
            r = rng.uniform(0.13, 0.2) + 0.1 * hgt
            b.append((x, r * 0.4 + rng.uniform(0, 0.12) * hgt, z, r))
        for i in range(3):
            x, z, y, r = mid + rng.normal(0, 0.26), rng.normal(0, 0.15), 0.12, rng.uniform(0.2, 0.27)
            for _ in range(rng.integers(1, 4)):
                b.append((x, y, z, r)); y += r * 0.6; x += rng.normal(0.03, 0.05); r *= 0.86
    elif kind == 'flat':
        for i in range(20):
            x, z = rng.uniform(-0.95, 0.95), rng.uniform(-0.45, 0.45)
            r = rng.uniform(0.11, 0.19) * (1.2 - 0.6 * abs(x))
            b.append((x, r * 0.35 + rng.uniform(0, 0.05), z, r))
    elif kind == 'bank':
        for row in range(4):                             # rolls lying across, each a string of low heaps
            z = -0.75 + row * 0.5 + rng.uniform(-0.08, 0.08)
            for i in range(22):
                x = -1.95 + 3.9 * (i + rng.random()) / 22
                if rng.random() < 0.14: continue
                r = rng.uniform(0.15, 0.25) * (1.1 - 0.25 * abs(x) / 2)
                b.append((x, r * 0.35 + rng.uniform(0, 0.05), z + rng.normal(0, 0.09), r))
    return b


@njit(parallel=True, cache=True, fastmath=True)
def water(sd, x0, y0, z0, cell, a, seed, puff, fray, soft):
    """The water in each cell: the heap's own inside, its skin cut into heads and creases, its base flat and its foot frayed."""
    nz, ny, nx = sd.shape
    out = np.zeros((nz, ny, nx), np.float32)
    ca, sa = math.cos(a), math.sin(a)
    for iz in prange(nz):
        for iy in range(ny):
            for ix in range(nx):
                d = sd[iz, iy, ix]
                if d > 0.1: continue
                x, Y, Z = x0 + ix * cell, y0 + iy * cell, z0 + iz * cell
                y, z = Y * ca + Z * sa, -Y * sa + Z * ca          # (the world's height over the base)
                up = min(1.0, max(0.0, y / 0.22))
                b = billow(x * 5.5, y * 5.5, z * 5.5, seed, 5)
                f = fbm(x * 14, y * 14, z * 14, seed + 5, 5)
                w = fbm(x * 3.1, y * 3.1, z * 3.1, seed + 31, 3)
                d2 = d - puff * (b - 0.4) + fray * (f - 0.5) * (1.6 - up)
                # (some sides come apart: the air dries them out)
                d2 += 0.09 * max(0.0, w - 0.56) * (1.4 - up)
                base = (0.02 + 0.05 * (fbm(x * 2.6, 1.0, z * 2.6, seed + 9, 4) - 0.5) + 0.03 * (f - 0.5)) - y
                m = max(d2, base)
                if m >= 0: continue
                e = soft * (1.0 + 2.6 * (1 - up) + 3.0 * max(0.0, w - 0.5))
                v = min(1.0, -m / e)
                out[iz, iy, ix] = v * v * (3 - 2 * v) * (0.4 + 0.6 * up)
    return out


@njit(parallel=True, cache=True, fastmath=True)
def shred(nz, ny, nx, x0, y0, z0, cell, seed):
    """Torn low cloud: no heads, streamers drawn along the wind and rolled over one another, holes all through, thin everywhere."""
    out = np.zeros((nz, ny, nx), np.float32)
    for iz in prange(nz):
        for iy in range(ny):
            for ix in range(nx):
                x, y, z = x0 + ix * cell, y0 + iy * cell, z0 + iz * cell
                # (its middle line wanders, and it is thick here and thin there)
                mid = 0.42 * (fbm(x * 1.7 + 3.1, 0.5, z * 1.2, seed + 60, 3) - 0.5); thick = 0.16 + 0.42 * fbm(x * 2.3, 7.5, z * 1.5, seed + 61, 3)
                q = 1 - (x / 0.97) ** 2 - ((y - mid) / thick) ** 2 - (z / 0.3) ** 2
                if q <= 0: continue
                wx = 0.5 * (fbm(x * 2.0, y * 2.4, z * 2.0, seed + 40, 4) - 0.5); wy = 0.42 * (fbm(x * 2.0 + 9, y * 2.4, z * 2.0, seed + 50, 4) - 0.5)
                n = fbm((x + wx) * 2.6 + y * 1.6, (y + wy) * 6.5, z * 3.4, seed, 6)
                r = 1 - abs(2 * fbm((x + wx) * 3.4 + y * 2.2, (y + wy) * 9.0, z * 4.4 + wy * 3, seed + 3, 5) - 1)
                t = 3.4 * (n - 0.52) + 1.9 * (r - 0.84) + 0.50 * min(1.0, q * 1.1) - 0.26
                if t <= 0: continue
                out[iz, iy, ix] = min(1.0, t * 1.9) ** 1.5 * min(1.0, q * 2.5)
    return out


def shape(name, c, draft):
    kind, a = c['kind'], math.radians(c['up'])
    x, y, W, H = c['at']
    if draft: W, H = W // 2, H // 2
    rng = np.random.default_rng(zlib.crc32((name + c.get('seed', '')).encode()))
    seed = int(rng.integers(1, 9999))
    if kind == 'shred':
        cell = 2.0 / W; nz = int(0.6 / cell)
        return shred(nz, H, W, -1.0, -H * cell / 2, -0.3, cell, seed), 13.0 * cell, cell
    b = grow(rng, body(kind, rng), gens=((11, 0.44), (9, 0.42)) if kind != 'bank' else ((9, 0.5), (6, 0.46)), flat=1.0 if kind in ('tower', 'heap', 'under') else 0.8)
    B = b.copy(); B[:, 1] = b[:, 1] * math.cos(a) - b[:, 2] * math.sin(a); B[:, 2] = b[:, 1] * math.sin(a) + b[:, 2] * math.cos(a)
    # (only what stands over the base counts for the frame: the balls' lower halves are cut off)
    R = b[:, 3]
    foot = np.where(b[:, 1] - R < 0, 0, b[:, 1] - R)
    xa, xb = (b[:, 0] - R).min(), (b[:, 0] + R).max()
    ya = (foot * math.cos(a) - (b[:, 2] + R) * math.sin(a)).min(); yb = (B[:, 1] + R).max()
    cell = max((xb - xa) / (W * 0.95), (yb - ya) / (H * 0.94))
    x0, y0 = (xa + xb) / 2 - W * cell / 2, (ya + yb) / 2 - H * cell / 2
    za, zb = (B[:, 2] - R).min() - 0.03, (B[:, 2] + R).max() + 0.03
    nz = int((zb - za) / cell)
    sd = np.full((nz, H, W), 9.0, np.float32)
    splat(sd, B.astype(np.float64), x0, y0, za, cell, 0.012)
    p = dict(tower=(0.19, 0.035, 0.011), heap=(0.17, 0.04, 0.012), under=(0.17, 0.045, 0.014), flat=(0.12, 0.05, 0.018), bank=(0.13, 0.05, 0.028))[kind]
    rho = water(sd, x0, y0, za, cell, a, seed, *p)
    return rho, dict(tower=120, heap=100, under=80, flat=80, bank=45)[kind] * cell, cell


def make(name, c, draft=False, spp=None):
    t0 = time.time()
    rho, sig, cell = shape(name, c, draft)
    nz, H, W = rho.shape
    # (nothing at the cell's own sides, whatever grew there)
    yy, xx = np.mgrid[0:H, 0:W]
    e = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)) / (H * 0.05)
    rho *= np.clip(e, 0, 1).astype(np.float32)[None]
    # (the light that reaches a place changes slower than the water does: half as fine)
    h = rho[: nz // 2 * 2, : H // 2 * 2, : W // 2 * 2]
    h = (h[::2] + h[1::2]) / 2; h = (h[:, ::2] + h[:, 1::2]) / 2; h = (h[..., ::2] + h[..., 1::2]) / 2
    T, Q = lights(h, sig * 2, G)
    im = trace(rho, T, Q, sig, G, H, W, 1.0, spp or (32 if draft else 128), 160, DIRS)
    A = 1 - np.exp(-sig * rho.sum(0))
    # smooth what the walks' chance left, by the light each pixel's neighbours of like solidity have
    for l in range(6): im[..., l] = calm(im[..., l], A, 0.8 if draft else 1.0)
    print(f'{name}: {W}x{H}x{nz}, {time.time() - t0:.0f} s, front {np.percentile(im[..., 4][A > .9], 70) if (A > .9).any() else 0:.2f}', flush=True)
    return im[::-1], A[::-1]


def calm(v, A, s):
    """A blur that keeps to its own side of an edge: weighted by the cover, and by the light itself roughly known."""
    w = A + 1e-4
    rough = gaussian_filter(v * w, s * 1.6) / gaussian_filter(w, s * 1.6)
    v = np.minimum(v, rough * 2.2 + 0.02)              # (fireflies)
    out = np.zeros_like(v); tot = np.zeros_like(v)
    r = int(2 * s + 1)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            q, qr, qa = np.roll(v, (dy, dx), (0, 1)), np.roll(rough, (dy, dx), (0, 1)), np.roll(A, (dy, dx), (0, 1))
            k = math.exp(-(dx * dx + dy * dy) / (2 * s * s)) * np.exp(-((qr - rough) / (0.06 + 0.12 * rough)) ** 2) * (qa + 1e-3)
            out += q * k; tot += k
    return out / np.maximum(tot, 1e-6)


def lit(im, A, sun, suncol, top, under, bg):
    s = np.array(sun, float); s /= np.linalg.norm(s)
    w = [max(s[0], 0), max(-s[0], 0), max(s[1], 0), max(-s[1], 0), max(-s[2], 0), max(s[2], 0)]
    c = sum((w[l] ** 2) * im[..., l] for l in range(6))[..., None] * np.array(suncol)
    side = im[..., 0] + im[..., 1] + im[..., 4]
    c = c + im[..., 2][..., None] * np.array(top) + im[..., 3][..., None] * np.array(under) + side[..., None] * (np.array(top) + np.array(under)) * 0.25
    c = c + np.array(bg) * (1 - A[..., None])
    return np.power(np.clip(1 - np.exp(-1.1 * c), 0, 1), 1 / 2.2)


# the brightest a picture can say, for each way (from behind, the rim that lets the sun through is several times as bright)
MOST = dict(right=1.2, left=1.2, above=1.2, eye=1.0, behind=3.0)


def pack(keep, out):
    """All the clouds in six pictures, two and two. The light is stored as the cloud's own, not thinned by its cover (the card
    thins it), and grown out over the clear cells round it, so a smaller copy of the picture mixes no black into an edge."""
    six = np.zeros((2048, 2048, 6), np.float32); cov = np.zeros((2048, 2048), np.float32)
    for n, c in CELLS.items():
        x, y, w, h = c['at']; f = np.load(f'{keep}/{n}.npz')
        im, A = f['im'].astype(np.float32), f['A'].astype(np.float32)
        # (where it is thin its own light is a small number over a small number: there the light is that of all that stands
        # round, each as solid as it is, and further out, where nothing is, of a wider round)
        g = np.zeros_like(im)
        k0, k1 = np.clip((A - 0.45) / 0.4, 0, 1), np.clip(gaussian_filter(A, 2.5) * 6, 0, 1)
        nA, wA = np.maximum(gaussian_filter(A, 2.2), 1e-4), np.maximum(gaussian_filter(A, 10), 1e-4)
        for l in range(6):
            near, wide = gaussian_filter(im[..., l], 2.2) / nA, gaussian_filter(im[..., l], 10) / wA
            g[..., l] = im[..., l] / np.maximum(A, 0.4) * k0 + (near * k1 + wide * (1 - k1)) * (1 - k0)
        six[y:y + h, x:x + w], cov[y:y + h, x:x + w] = g, A
    way = ['right', 'left', 'above', 'below', 'eye', 'behind']          # (volume.py's order; the light from below is not kept: no sun stands there)
    pics = {k: np.sqrt(np.clip(six[..., way.index(k)] / m, 0, 1)) for k, m in MOST.items()}
    pics = {'cover': cov, **pics}
    write(f'{out}/clouds', pics, [('A', 'cover', 'above'), ('B', 'right', 'left'), ('C', 'eye', 'behind')],
          {'most': MOST, 'cells': {n: list(c['at']) for n, c in CELLS.items()}, 'size': 2048})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--draft', action='store_true'); ap.add_argument('--only', default=''); ap.add_argument('--sheet', default=''); ap.add_argument('--out', default=os.path.join(ROOT, 'public/data/sky'))
    ap.add_argument('--pack', action='store_true', help='only pack what was traced before')
    a = ap.parse_args()
    if a.pack: pack('/tmp/sky/parts', a.out); return
    names = [n for n in CELLS if not a.only or any(n.startswith(o) for o in a.only.split(','))]
    k = 2 if a.draft else 1
    six = np.zeros((2048 // k, 2048 // k, 6), np.float32); cov = np.zeros((2048 // k, 2048 // k), np.float32)
    keep = os.path.join(a.out, 'parts') if a.draft else '/tmp/sky/parts'
    os.makedirs(keep, exist_ok=True)
    for n in names:
        x, y, w, h = [v // k for v in CELLS[n]['at']]
        im, A = make(n, CELLS[n], a.draft)
        np.savez_compressed(f'{keep}/{n}{"-d" if a.draft else ""}.npz', im=im.astype(np.float16), A=A.astype(np.float16))
        six[y:y + h, x:x + w], cov[y:y + h, x:x + w] = im, A
    if not a.draft and all(os.path.exists(f'{keep}/{n}.npz') for n in CELLS): pack(keep, a.out)
    if a.sheet:
        pics = [lit(six, cov, *v) for v in (((0.85, 0.35, -0.4), (1.5, 1.12, 0.78), (0.22, 0.26, 0.42), (0.16, 0.11, 0.10), (0.20, 0.27, 0.50)),
                                            ((-0.3, 0.35, 0.9), (1.5, 1.05, 0.68), (0.24, 0.26, 0.42), (0.16, 0.11, 0.10), (0.42, 0.36, 0.46)))]
        Image.fromarray((np.concatenate(pics, 1) * 255).astype(np.uint8)).save(a.sheet)


if __name__ == '__main__': main()
