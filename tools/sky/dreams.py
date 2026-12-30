"""The dream clouds: formations no weather makes, for Riga's skies out of this world (src/sky/dreamclouds.js), grown as wonders.py's are:

    python3 tools/sky/dreams.py [--draft] [--only pillar0] [--sheet out.png] [--pack]        (numpy, scipy, numba, pillow; some 3 minutes)

Martin, 29 Dec 2026: "for riga, draw some alternative stunningly beautiful, ethereal and a bit out of this world cloud formations and sky
color theme. think of something absolutely brathtaking and wow effect."

    pillar   columns of cloud that stand up as a nebula's do, their heads streaming off

(A gate round the sun, wings, silk and floating islands stood here for a day: Martin, 30 Dec 2026, "delete other riga presets".)

Out: public/data/sky/dream.bin and dream-s.bin for phones. Its lowest eighth is great.bin's own torn scraps, taken out of that file.
"""
import argparse, io, json, math, os, struct, time, zlib
import numpy as np
from numba import njit, prange
from PIL import Image
from scipy.ndimage import gaussian_filter
from clouds import G, MOST, ROOT, calm, lit
from pack import write
from volume import DIRS, billow, fbm, lights, trace, vnoise
from wonders import border, flat, frame, grown, noise2, sm, threads

S = 1024
CELLS = {'pillar0': dict(at=(0, 0, 512, 768), up=5), 'pillar1': dict(at=(512, 0, 512, 768), up=5)}


# ---- a pillar (one unit two thirds of the picture's height)
@njit(parallel=True, cache=True, fastmath=True)
def pillar_water(sd, x0, y0, z0, cell, ca, sa, seed, tops):
    nz, ny, nx = sd.shape
    out = np.zeros((nz, ny, nx), np.float32)
    for iz in prange(nz):
        for iy in range(ny):
            for ix in range(nx):
                x, Y, Z = x0 + ix * cell, y0 + iy * cell, z0 + iz * cell
                y, z = Y * ca + Z * sa, -Y * sa + Z * ca
                e1, e2, e3 = fbm(x * 2.6, y * 2.0, z * 2.6, seed + 50, 5) - 0.5, fbm(x * 2.6 + 7, y * 2.0, z * 2.6, seed + 51, 5) - 0.5, fbm(x * 3.1, y * 2.2 + 5, z * 3.1, seed + 52, 5) - 0.5
                jx, jy, jz = int(ix + 0.42 * e1 / cell), int(iy + 0.40 * e2 / cell), int(iz + 0.36 * e3 / cell)
                d = sd[min(nz - 1, max(0, jz)), min(ny - 1, max(0, jy)), min(nx - 1, max(0, jx))]; v = 0.0
                if d < 0.22:
                    w = fbm(x * 3.0, y * 1.6, z * 3.0, seed, 3) - 0.5
                    b = billow(x * 7 + w, y * 5.2, z * 7, seed + 3, 3); c = billow(x * 17 + w, y * 13, z * 17, seed + 6, 4)
                    rid = 1 - abs(2 * fbm(x * 9 + 1.6 * w, y * 2.4, z * 9, seed + 9, 4) - 1)          # (gullies down its sides)
                    f = fbm(x * 40, y * 36, z * 40, seed + 12, 4) - 0.5
                    m = d - 0.09 * (b - 0.42) - 0.04 * (c - 0.4) + 0.13 * (rid - 0.75) + 0.018 * f
                    if m < 0: v = min(1.0, -m / 0.014)
                # what streams off its heads and hangs along its sides
                if v < 0.1 and d < 0.13:
                    w = fbm(x * 2.2, y * 1.6, z * 2.2, seed + 30, 4) - 0.5
                    fib = fbm(x * 9 + 2.2 * y + 3.5 * w, y * 2.6 - 1.5 * x, z * 8, seed + 31, 5)
                    v = max(v, 0.09 * sm(0.125, 0.0, d) ** 2 * sm(0.42, 0.72, fib) * sm(-0.1, 0.5, y))
                # its foot is lost in a bank
                foot = (0.06 + 0.42 * fbm(x * 3.2, 0.3, z * 3.2, seed + 40, 4)) * sm(0.60, 0.10, abs(x)) * sm(0.38, 0.05, abs(z))
                if y < foot + 0.1:
                    b = billow(x * 8, y * 8, z * 8, seed + 41, 4)
                    m = y - foot - 0.13 * (b - 0.4) * sm(0.62, 0.3, abs(x))
                    if m < 0: v = max(v, min(1.0, -m / 0.05) * 0.55 * sm(0.60, 0.25, abs(x) + 0.12 * (b - 0.5)) * sm(0.38, 0.2, abs(z)))
                out[iz, iy, ix] = v * sm(-0.02, 0.12, y)
    return out


def column(rng, x, z, top, r, lean, bend):
    b, y = [], 0.0
    while y < top:
        t = y / top; w = r * (1.75 - 1.10 * t ** 0.7 + 0.42 * math.exp(-((t - 0.90) / 0.10) ** 2)) * rng.uniform(0.72, 1.18)
        px, pz = x + lean * t + bend * math.sin(3.0 * t), z + 0.04 * math.sin(4 * t + x * 9)
        b.append((px + rng.normal(0, 0.012), y, pz, w))
        if rng.uniform() < 0.55: u = rng.uniform(0, 6.3); b.append((px + math.cos(u) * w * 0.8, y + rng.normal(0, 0.02), pz + math.sin(u) * w * 0.8, w * rng.uniform(0.35, 0.6)))
        if rng.uniform() < 0.10 and 0.15 < t < 0.8:         # (a finger out of its side, bent up to the light)
            s = rng.choice((-1, 1)); q = w * 0.5
            for i in range(7): b.append((px + s * (w * 0.7 + 0.030 * i ** 0.9), y + 0.004 * i ** 2.2, pz, q)); q *= 0.86
        y += w * 0.45
    return b


def pillar(name, W, H, a, rng, seed):
    f = frame(W, H, 1.2, -0.04, 0.40, a)
    if name.endswith('0'): cols = [(-0.10, 0, 1.52, 0.125, 0.10, 0.05), (0.18, 0.08, 1.06, 0.085, 0.06, -0.03), (0.34, -0.06, 0.66, 0.065, 0.05, 0.02), (-0.33, 0.05, 0.80, 0.075, -0.05, 0.03)]
    else: cols = [(0.12, 0, 1.34, 0.115, -0.13, 0.06), (-0.20, 0.06, 1.50, 0.095, -0.04, -0.05), (-0.38, -0.05, 0.72, 0.07, -0.02, 0.0), (0.36, 0.05, 0.86, 0.075, 0.03, 0.04)]
    b = [q for c in cols for q in column(rng, *c)]
    sd = grown(b, rng, f, k=0.03, gens=((6, 0.40),))
    return pillar_water(sd, f['x0'], f['y0'], f['z0'], f['cell'], f['ca'], f['sa'], seed, 1.5), 62.0, f['cell']


# ---- thin things: seen edge on and flat, laid down point by point (visions.py, galaxies.py)
@njit(cache=True, fastmath=True)
def lay(out, xs, ys, ws):
    H, W = out.shape
    for i in range(xs.size):
        x, y = xs[i] - 0.5, ys[i] - 0.5; a, b = math.floor(x), math.floor(y); fx, fy = x - a, y - b; a, b = int(a), int(b)
        if a < 0 or b < 0 or a >= W - 1 or b >= H - 1: continue
        w = ws[i]
        out[b, a] += w * (1 - fx) * (1 - fy); out[b, a + 1] += w * fx * (1 - fy); out[b + 1, a] += w * (1 - fx) * fy; out[b + 1, a + 1] += w * fx * fy


def many(k): return int(9e6 / k ** 2)


THIN = {}
SHAPES = {'pillar': pillar}
CARVE = {}                        # (kind: how strongly its heads stand out)
LOOSE = set()          # (thin parts: the walks' chance is smoothed wider)


def carved(im, rho, sig, A, much, W):
    """Heads that stand out as they do in life, where a cloud ten kilometres high has creases a kilometre deep and the grid's few hundred cells have not:
    each light goes by which way the skin faces it, at three sizes, and what lies deeper than its surroundings gets less of all of them."""
    t = np.cumsum(rho, 0, dtype=np.float32) * sig
    z = np.where(t[-1] > 0.7, (t > 0.7).argmax(0), np.nan).astype(np.float32); ok = np.isfinite(z); w = ok.astype(np.float32); z = np.nan_to_num(z)
    soft = lambda s: gaussian_filter(z * w, s) / np.maximum(gaussian_filter(w, s), 1e-3)
    k = W / 640; nx, ny, deep = 0, 0, 0
    for s, m in ((1.2, 0.30), (4.0, 0.5), (11.0, 0.5)):
        q = soft(s * k); gy, gx = np.gradient(q); nx, ny = nx + m * gx, ny + m * gy
        deep = deep + m * (q - soft(s * k * 3.5)) / (s * k * 2.2)
    n = np.sqrt(1 + nx * nx + ny * ny); nx, ny, nz = nx / n, ny / n, 1 / n; body = w * np.clip(A, 0, 1) ** 2
    pit = 0.42 + 0.58 * np.exp(-0.9 * np.clip(deep, -0.4, 2.0))
    for l, d in enumerate((nx, -nx, ny, -ny, nz, nz)):
        # (the grid's rows go up: z grows away from the eye, so where it grows to the right the skin faces right)
        face = 0.34 + 1.15 * np.clip(d, 0, 1) if l < 4 else 0.45 + 0.65 * d
        im[..., l] *= 1 + much * body * (face * pit - 1)


def make(name, c, draft=False):
    t0 = time.time(); x, y, W, H = c['at']
    if draft: W, H = W // 2, H // 2
    rng = np.random.default_rng(zlib.crc32(name.encode())); seed = int(rng.integers(1, 9999)); kind = name[:-1]
    if kind in THIN:
        im, A = THIN[kind](name, W, H, rng, seed, 2 if draft else 0.5 if LARGE else 1)
        print(f'{name}: {time.time() - t0:.0f} s', flush=True); return im, A
    rho, unit, cell = SHAPES[kind](name, W, H, math.radians(c['up']), rng, seed)
    yy, xx = np.mgrid[0:H, 0:W]
    rho *= np.clip(np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)) / (min(H, W) * 0.05), 0, 1).astype(np.float32)[None]
    t1 = time.time(); sig = unit * cell
    h = rho[: rho.shape[0] // 2 * 2, : H // 2 * 2, : W // 2 * 2]
    h = (h[::2] + h[1::2]) / 2; h = (h[:, ::2] + h[:, 1::2]) / 2; h = (h[..., ::2] + h[..., 1::2]) / 2
    T, Q = lights(h, sig * 2, G)
    im = trace(rho, T, Q, sig, G, H, W, 1.0, 24 if draft else 90, 150, DIRS)
    A = 1 - np.exp(-sig * rho.sum(0))
    for l in range(6): im[..., l] = calm(im[..., l], A, (0.8 if draft else 1.0) * (1.5 if kind in LOOSE else 1.0))
    if kind in CARVE: carved(im, rho, sig, A, CARVE[kind], W)
    print(f'{name}: {W}x{H}x{rho.shape[0]}, shape {t1 - t0:.0f} s, light {time.time() - t1:.0f} s, a cell {sig:.2f}', flush=True)
    im, A = im[::-1], A[::-1]
    return AFTER[kind](im, A) if kind in AFTER else (im, A)


AFTER = {}                        # (kind: what is done to its finished picture)
LARGE = False                     # (galaxies.py --large: cells twice as large, the computers' own file)
KEEP, FILE = '/tmp/sky/parts', 'dream'          # (visions.py grows a second set with all of this)


def scraps(path):
    """great.bin's lowest eighth, picture by picture (what the program frays an edge with)."""
    raw = open(path, 'rb').read(); n = struct.unpack('<I', raw[:4])[0]; head = json.loads(raw[4:4 + n]); at, out = 4 + n, {}
    for name, size in head['pics']:
        pic = Image.open(io.BytesIO(raw[at:at + size])).convert('L'); at += size
        out[name] = np.asarray(pic if pic.width == S else pic.resize((S, S), Image.LANCZOS), np.float32) / 255
    return {k: v[S * 7 // 8:] for k, v in out.items()}


PAIRS = [('A', 'cover', 'above'), ('B', 'right', 'left'), ('C', 'eye', 'behind')]


def pack(out, d=''):
    six = np.zeros((S, S, 6), np.float32); cov = np.zeros((S, S), np.float32)
    e = 2 if LARGE else 1
    for n, c in CELLS.items():
        x, y, w, h = c['at']; f = np.load(f'{KEEP}/{n}{d}.npz'); im, A = f['im'].astype(np.float32), f['A'].astype(np.float32)
        if d: im, A = im.repeat(2, 0).repeat(2, 1), A.repeat(2, 0).repeat(2, 1)
        g = np.zeros_like(im)
        k0, k1 = np.clip((A - 0.45) / 0.4, 0, 1), np.clip(gaussian_filter(A, 2.5 * e) * 6, 0, 1)
        nA, wA = np.maximum(gaussian_filter(A, 2.2 * e), 1e-4), np.maximum(gaussian_filter(A, 10 * e), 1e-4)
        for l in range(6):
            near, wide = gaussian_filter(im[..., l], 2.2 * e) / nA, gaussian_filter(im[..., l], 10 * e) / wA
            g[..., l] = im[..., l] / np.maximum(A, 0.4) * k0 + (near * k1 + wide * (1 - k1)) * (1 - k0)
        six[y:y + h, x:x + w], cov[y:y + h, x:x + w] = g, A
    way = ['right', 'left', 'above', 'below', 'eye', 'behind']
    pics = {'cover': cov, **{k: np.sqrt(np.clip(six[..., way.index(k)] / m, 0, 1)) for k, m in MOST.items()}}
    if LARGE:          # (nothing here is frayed by great.bin's scraps; the last two lights at half the size: which way the silk flows, a heap's front and its silver)
        for k in ('eye', 'behind'): pics[k] = (pics[k][::2, ::2] + pics[k][1::2, ::2] + pics[k][::2, 1::2] + pics[k][1::2, 1::2]) / 4
        write(f'{out}/{FILE}-l', pics, PAIRS, {'most': MOST, 'cells': {n: list(c['at']) for n, c in CELLS.items()}, 'size': S}, small=False); return
    for k, v in scraps(os.path.join(ROOT, 'public/data/sky/great.bin')).items(): pics[k][S * 7 // 8:] = v
    write(f'{out}/{FILE}', pics, PAIRS,
          {'most': MOST, 'cells': {n: list(c['at']) for n, c in CELLS.items()}, 'size': S})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--draft', action='store_true'); ap.add_argument('--only', default=''); ap.add_argument('--sheet', default='')
    ap.add_argument('--out', default=os.path.join(ROOT, 'public/data/sky')); ap.add_argument('--pack', action='store_true', help='only pack what was traced before')
    a = ap.parse_args()
    if a.pack: pack(a.out, '-d' if a.draft else ''); return
    names = [n for n in CELLS if not a.only or any(n.startswith(o) for o in a.only.split(','))]; os.makedirs(KEEP, exist_ok=True)
    for n in names:
        im, A = make(n, CELLS[n], a.draft)
        np.savez_compressed(f'{KEEP}/{n}{"-d" if a.draft else ""}.npz', im=im.astype(np.float16), A=A.astype(np.float16))
        if a.sheet:
            p = [lit(im, A, *v) for v in (((0.75, 0.35, 0.55), (1.5, 1.05, 0.72), (0.22, 0.26, 0.42), (0.16, 0.11, 0.10), (0.20, 0.24, 0.48)), ((-0.25, 0.35, -0.9), (1.5, 1.05, 0.68), (0.24, 0.26, 0.42), (0.16, 0.11, 0.10), (0.42, 0.36, 0.46)))]
            Image.fromarray((np.concatenate(p, 1) * 255).astype(np.uint8)).save(a.sheet.replace('.png', f'-{n}.png'))
    if not a.draft and all(os.path.exists(f'{KEEP}/{n}.npz') for n in CELLS): pack(a.out)


if __name__ == '__main__': main()
