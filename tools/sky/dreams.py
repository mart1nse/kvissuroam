"""The dream clouds: formations no weather makes, for Riga's skies out of this world (src/sky/dreamclouds.js), grown as wonders.py's are:

    python3 tools/sky/dreams.py [--draft] [--only gate,isle0] [--sheet out.png] [--pack]        (numpy, scipy, numba, pillow; some 10 minutes)

Martin, 29 Dec 2026: "for riga, draw some alternative stunningly beautiful, ethereal and a bit out of this world cloud formations and sky
color theme. think of something absolutely brathtaking and wow effect."

    gate     a ring of cloud as wide as a county, turning round the sun, silk drawn into its open eye
    wing     one wing of feathered ice, a second one its mirror picture (the threads are thin: laid out, not walked)
    silk     veils that fold over one another as smoke does, mother of pearl by the game's own rule
    pillar   columns of cloud that stand up as a nebula's do, their heads streaming off
    isle     an island of heaped cloud afloat, its mist falling from the rim in long falls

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

S = 2048
CELLS = {
    'gate0': dict(at=(0, 0, 1024, 1024), up=16),
    'silk0': dict(at=(1024, 0, 1024, 512)), 'wing0': dict(at=(1024, 512, 1024, 512)),
    'pillar0': dict(at=(0, 1024, 512, 768), up=5), 'pillar1': dict(at=(512, 1024, 512, 768), up=5),
    'isle0': dict(at=(1024, 1024, 512, 768), up=7), 'isle1': dict(at=(1536, 1024, 512, 768), up=7),
}


# ---- the gate (one unit the ring's own radius)
@njit(parallel=True, cache=True, fastmath=True)
def gate_water(nz, ny, nx, x0, y0, z0, cell, ca, sa, seed):
    out = np.zeros((nz, ny, nx), np.float32)
    for iz in prange(nz):
        for iy in range(ny):
            for ix in range(nx):
                x, Y, Z = x0 + ix * cell, y0 + iy * cell, z0 + iz * cell
                y, z = Y * ca + Z * sa, -Y * sa + Z * ca
                r = math.sqrt(x * x + y * y)
                if r < 0.30 or r > 1.68: continue
                th = math.atan2(y, x); lr = math.log(r)
                ph = th - 1.9 * lr                          # (constant along an arm that winds in)
                c, s = math.cos(ph), math.sin(ph)
                low = 0.5 - 0.5 * math.sin(th + 0.35)        # (heavy at its foot, light at its head)
                n = fbm(c * 1.7, s * 1.7, lr * 3.2 + z * 1.5, seed, 5) - 0.5
                fib = fbm(c * 3.0, s * 3.0, lr * 26 + z * 8, seed + 7, 5) - 0.5          # (silk along the way it turns)
                R = 0.98 + 0.10 * math.cos(2 * ph + 0.7) + 0.16 * n
                tube = (0.13 + 0.17 * low) * (1 + 0.45 * math.cos(3 * ph + 1.0) * (0.4 + low))
                dz = (z - 0.10 * n) / 1.05
                inner = sm(0.10, -0.10, r - R)
                d = math.sqrt(((r - R) * (1.0 - 0.38 * inner)) ** 2 + dz * dz) - tube
                v = 0.0
                if d < 0.24:
                    b = billow(x * 3.2, y * 3.2, z * 3.2, seed + 20, 3); b2 = billow(x * 8.5, y * 8.5, z * 8.5, seed + 23, 4)
                    f = fbm(x * 24, y * 24, z * 24, seed + 26, 4) - 0.5
                    m = d - (1 - 0.85 * inner) * (0.30 * (b - 0.46) + 0.12 * (b2 - 0.4)) + 0.03 * f + 0.20 * fib * (0.35 + inner)
                    if m < 0: v = min(1.0, -m / (0.030 + 0.12 * inner))
                # the arms and the silk: thin cloud wound in from far out and on into the eye
                arm = 0.5 + 0.5 * math.cos(3 * ph + 2.5 * n)
                q = abs(z - 0.08 * n) / (0.09 + 0.05 * low)
                if q < 2.6:
                    fall = sm(1.66, 1.00, r) * sm(0.32, 0.72, r)
                    a = fall * math.exp(-q * q) * (0.15 + 0.85 * arm) * sm(0.02, 0.30, fib + 0.6 * n + 0.13)
                    v = max(v, 0.30 * a)
                out[iz, iy, ix] = v
    return out


def gate(name, W, H, a, rng, seed):
    f = frame(W, H, 3.4, -1.7, 0.52, a)
    return gate_water(f['nz'], H, W, f['x0'], f['y0'], f['z0'], f['cell'], f['ca'], f['sa'], seed), 34.0, f['cell']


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


# ---- an island with its falls (one unit half the picture's width)
@njit(parallel=True, cache=True, fastmath=True)
def isle_water(sd, x0, y0, z0, cell, ca, sa, seed, yb):
    nz, ny, nx = sd.shape
    out = np.zeros((nz, ny, nx), np.float32)
    for iz in prange(nz):
        for iy in range(ny):
            for ix in range(nx):
                d = sd[iz, iy, ix]
                if d > 0.13: continue
                x, Y, Z = x0 + ix * cell, y0 + iy * cell, z0 + iz * cell
                y, z = Y * ca + Z * sa, -Y * sa + Z * ca
                under = sm(yb + 0.10, yb - 0.10, y)
                b = billow(x * 6, y * 6, z * 6, seed, 3); c = billow(x * 15, y * 15, z * 15, seed + 3, 4); f = fbm(x * 34, y * 34, z * 34, seed + 5, 4) - 0.5
                hang = fbm(x * 9, y * 2.2, z * 9, seed + 8, 5) - 0.5
                m = d - (1 - 0.6 * under) * (0.10 * (b - 0.44) + 0.05 * (c - 0.4)) + 0.016 * f + under * 0.30 * hang
                if m < 0: out[iz, iy, ix] = min(1.0, -m / (0.012 + 0.07 * under))
    return out


def isle(name, W, H, a, rng, seed):
    f = frame(W, H, 2.0, -1.62, 0.62, a)
    one = name.endswith('0'); yb, b, lines = 0.52, [], []
    if one: heads = [(-0.12, 0.02, 0.72, 0.20), (0.10, -0.05, 0.52, 0.19), (-0.34, 0.05, 0.50, 0.15), (0.30, 0.03, 0.30, 0.15), (0.47, 0.0, 0.44, 0.10), (-0.54, 0.0, 0.20, 0.12), (0.62, 0.03, 0.18, 0.10), (-0.72, 0.03, 0.10, 0.06), (0.76, 0.0, 0.09, 0.05)]
    else: heads = [(0.20, 0.0, 0.70, 0.21), (-0.06, 0.05, 0.44, 0.18), (-0.30, -0.03, 0.60, 0.14), (0.44, 0.03, 0.42, 0.15), (-0.50, 0.02, 0.26, 0.13), (0.64, 0.0, 0.16, 0.10), (-0.70, 0.0, 0.10, 0.06)]
    for x, z, h, r in heads:
        y, w = yb, r
        while y < yb + h - w * 0.5:
            b.append((x + rng.normal(0, 0.015), y, z + rng.normal(0, 0.02), w)); y += w * 0.5; w = min(w * rng.uniform(0.9, 1.05), r * 1.1)
        # (its root under the rim, as a floating rock's)
        b.append((x * 0.72, yb - 0.10 - 0.16 * max(0, 1 - abs(x) / 0.5), z * 0.6, r * 0.75))
    # the falls: bundles of thread, straight and even at the rim, opening to spray on the way down
    for i in range(1500):
        x = rng.uniform(-0.74, 0.74); k = fbm(x * 5.5 + (0 if one else 40), 0.5, 0.5, seed + 60, 3); k = min(1.0, max(0.0, (k - 0.36) / 0.30)) * (1 - (abs(x) / 0.80) ** 4)
        if k > 0.02: lines.append((x, yb + rng.uniform(-0.10, 0.04), rng.normal(-0.05, 0.12), (0.45 + 1.4 * k) * rng.uniform(0.5, 1.05), rng.normal(0, 0.03) - 0.10 * x, rng.uniform(0.004, 0.008), rng.uniform(0.014, 0.045), 0.24 * k * rng.uniform(0.3, 1.3), 1.6))
    for x, wide, fall, much in ([(-0.50, 0.050, 1.45, 0.8), (-0.24, 0.085, 1.85, 1.0), (0.12, 0.050, 1.55, 0.7), (0.33, 0.10, 1.90, 1.1), (0.58, 0.035, 1.15, 0.6)] if one else [(-0.48, 0.095, 1.85, 1.1), (-0.16, 0.040, 1.35, 0.6), (0.14, 0.075, 1.75, 0.9), (0.44, 0.060, 1.55, 0.8)]):
        zc = rng.uniform(-0.16, 0.0)
        for i in range(int(90 * wide / 0.06)):
            u = rng.normal(0, 0.55) * wide
            lines.append((x + u, yb + rng.uniform(-0.12, 0.05), zc + rng.normal(0, 0.05), fall * rng.uniform(0.6, 1.08), -(u * rng.uniform(0.3, 1.5) + rng.normal(0, 0.015)), rng.uniform(0.005, 0.011), rng.uniform(0.022, 0.060), much * rng.uniform(0.05, 0.30), 1.7))
    sd = grown(b, rng, f, k=0.03, gens=((10, 0.42), (7, 0.42)))
    v = isle_water(sd, f['x0'], f['y0'], f['z0'], f['cell'], f['ca'], f['sa'], seed, yb)
    t = np.zeros_like(v); threads(t, np.array(lines), f['x0'], f['y0'], f['z0'], f['cell'])
    return np.minimum(1, np.maximum(v, np.minimum(t, 1.0))), 40.0, f['cell']


# ---- silk and feathers: thin sheets seen edge on and flat, laid down point by point
@njit(cache=True, fastmath=True)
def lay(out, xs, ys, ws):
    H, W = out.shape
    for i in range(xs.size):
        x, y = xs[i] - 0.5, ys[i] - 0.5; a, b = math.floor(x), math.floor(y); fx, fy = x - a, y - b; a, b = int(a), int(b)
        if a < 0 or b < 0 or a >= W - 1 or b >= H - 1: continue
        w = ws[i]
        out[b, a] += w * (1 - fx) * (1 - fy); out[b, a + 1] += w * fx * (1 - fy); out[b + 1, a] += w * (1 - fx) * fy; out[b + 1, a + 1] += w * fx * fy


def many(k): return int(9e6 / k ** 2)


def silk(name, W, H, rng, seed, k):
    """Curtains whose folds go over themselves: where a sheet is seen along itself it is thick, and that line is the fold's edge."""
    A = np.zeros((H, W), np.float64)
    for j, (yc, tall, big, much) in enumerate(((0.36, 0.46, 1.0, 1.0), (0.58, 0.36, 0.8, 0.8), (0.24, 0.26, 0.6, 0.45))):
        n = many(k); s, t = rng.uniform(0, 1, n), rng.uniform(0, 1, n) ** 0.85
        p = rng.uniform(0, 6.3, 8)
        env = np.sin(np.pi * s) ** 0.6
        x = s + big * (0.050 * np.sin(11 * s + p[0] + 1.7 * t) + 0.030 * np.sin(23 * s + p[1] - 2.3 * t) + 0.016 * np.sin(47 * s + p[2] + 3.1 * t + 2 * np.sin(5 * s))) + 0.10 * (t - 0.5) * np.sin(4 * s + p[3])
        y = yc + 0.15 * np.sin(4.6 * s + p[4]) + 0.05 * np.sin(12 * s + p[5]) + (t - 0.35) * tall * (0.55 + 0.45 * np.sin(6 * s + p[6])) + 0.030 * np.sin(19 * s + p[7] + 2 * t)
        w = much * env * np.clip(t / 0.06, 0, 1) * (1 - t) ** 1.3 * (0.55 + 0.45 * np.sin(150 * s + 9 * np.sin(8 * s) + 1.5 * t) * np.sin(61 * s))
        lay(A, x * W, y * H, w.astype(np.float64))
    A *= W * H / many(k)
    f = noise2(H, W, 0.006 * k, 0.010 * k, seed, 4)
    A = gaussian_filter(A, 0.7 / k) * 0.75 + gaussian_filter(A, 5 / k) * 0.25
    A = (1 - np.exp(-0.50 * A * (0.5 + 1.1 * f))).astype(np.float32) * border(H, W, 0.12)
    return flat(A, 0.9 + 0.25 * f), A


def wing(name, W, H, rng, seed, k):
    """The arm goes up and out from the left corner; three rows of feathers hang from it, fanned from straight down to straight out."""
    A = np.zeros((H, W), np.float64); L = np.zeros((H, W), np.float64)
    arm = lambda t: (0.03 + 0.62 * t ** 0.92, 0.70 - 0.60 * np.sin(1.75 * t) ** 1.05 + 0.10 * t ** 3)
    asp = W / H; rows = ((34, 0.20, 0.052, 0.55), (30, 0.42, 0.060, 0.75), (26, 0.78, 0.066, 1.0))          # feathers, how long, how wide, how much
    for ri, (n, long, wide, much) in enumerate(rows):
        for i in range(n):
            t0 = (i + rng.uniform(-0.2, 0.2) + 0.5) / n; x0, y0 = arm(np.clip(t0, 0, 1))
            ang = math.radians(100 - 104 * t0 ** 1.25 + rng.normal(0, 2.0))           # (from down to out)
            ln = long * (0.50 + 0.75 * t0 ** 0.8 - 0.25 * t0 ** 6) * rng.uniform(0.9, 1.08); wd = wide * rng.uniform(0.85, 1.15)
            m = int(many(k) / 60 * (0.5 + long)); u = rng.uniform(0, 1, m); c = rng.uniform(-1, 1, m); hair = np.round(c * 17) / 17
            vane = np.sqrt(np.clip(np.sin(np.pi * np.clip(u * 0.93 + 0.05, 0, 1)), 0, 1)) * (1 - 0.35 * u)
            curl = 0.32 * u * u * (1 - 0.4 * t0)
            g = ang + curl
            px = x0 * asp + ln * u * np.cos(g) - c * wd * vane * np.sin(g) + 0.022 * ln * u * np.sin(9 * hair + i)
            py = y0 + ln * u * np.sin(g) + c * wd * vane * np.cos(g)
            w = much * (0.30 + 0.70 * np.clip(-c * 0.5 + 0.5, 0, 1) ** 2.2 + 0.9 * np.exp(-(c / 0.05) ** 2) * (1 - u)) * np.clip((1 - u) * 2.4, 0, 1) ** 0.8 * (0.6 + 0.4 * np.sin(51 * hair + 3 * i))
            w = w * ln * wd / m * W * H / asp
            lay(A, px / asp * W, py * H, w)
    # (a cloud in the shape of a wing: carried a little by the wind, combed by it, with haze hanging in it)
    from scipy.ndimage import map_coordinates
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d1, d2 = noise2(H, W, 0.007 * k, 0.007 * k, seed, 5) - 0.5, noise2(H, W, 0.007 * k, 0.007 * k, seed + 9, 5) - 0.5
    A = map_coordinates(A, [yy + 46 / k * d1, xx + 46 / k * d2], order=1)
    f = noise2(H, W, 0.011 * k, 0.018 * k, seed + 3, 6)
    A = 0.62 * gaussian_filter(A, 0.8 / k) + 0.38 * gaussian_filter(A, 9 / k) + 0.16 * gaussian_filter(A, 34 / k)
    A = (1 - np.exp(-4.2 * A * np.clip(0.12 + 1.9 * (f - 0.18), 0.08, 1.5))).astype(np.float32) * border(H, W, 0.08)
    gy, gx = np.gradient(gaussian_filter(A, 1.6 / k)); own = np.clip(1 + 5.0 * k ** -1 * (gy - 0.4 * gx), 0.55, 1.5)
    return flat(A, own.astype(np.float32)), A


THIN = {'silk': silk, 'wing': wing}
SHAPES = {'gate': gate, 'pillar': pillar, 'isle': isle}
CARVE = {}                        # (kind: how strongly its heads stand out)
LOOSE = {'gate', 'isle'}          # (thin parts: the walks' chance is smoothed wider)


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
        im, A = THIN[kind](name, W, H, rng, seed, 2 if draft else 1)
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
    if kind == 'isle':       # (its falls are threads: what little light stays in one is lost beside the cloud's, so they get what its body gives back)
        thin = np.clip((np.arange(H)[::-1] / H - 0.44) * 12, 0, 1)[:, None].astype(np.float32)
        for l in range(6):
            body = np.percentile(im[..., l][A > 0.98], 60)
            im[..., l] = np.maximum(im[..., l], thin * A * body)
    print(f'{name}: {W}x{H}x{rho.shape[0]}, shape {t1 - t0:.0f} s, light {time.time() - t1:.0f} s, a cell {sig:.2f}', flush=True)
    im, A = im[::-1], A[::-1]
    return AFTER[kind](im, A) if kind in AFTER else (im, A)


AFTER = {}                        # (kind: what is done to its finished picture)
KEEP, FILE = '/tmp/sky/parts', 'dream'          # (visions.py grows a second set with all of this)


def scraps(path):
    """great.bin's lowest eighth, picture by picture (what the program frays an edge with)."""
    raw = open(path, 'rb').read(); n = struct.unpack('<I', raw[:4])[0]; head = json.loads(raw[4:4 + n]); at, out = 4 + n, {}
    for name, size in head['pics']:
        out[name] = np.asarray(Image.open(io.BytesIO(raw[at:at + size])).convert('L'), np.float32) / 255; at += size
    return {k: v[S * 7 // 8:] for k, v in out.items()}


def pack(out, d=''):
    six = np.zeros((S, S, 6), np.float32); cov = np.zeros((S, S), np.float32)
    for n, c in CELLS.items():
        x, y, w, h = c['at']; f = np.load(f'{KEEP}/{n}{d}.npz'); im, A = f['im'].astype(np.float32), f['A'].astype(np.float32)
        if d: im, A = im.repeat(2, 0).repeat(2, 1), A.repeat(2, 0).repeat(2, 1)
        g = np.zeros_like(im)
        k0, k1 = np.clip((A - 0.45) / 0.4, 0, 1), np.clip(gaussian_filter(A, 2.5) * 6, 0, 1)
        nA, wA = np.maximum(gaussian_filter(A, 2.2), 1e-4), np.maximum(gaussian_filter(A, 10), 1e-4)
        for l in range(6):
            near, wide = gaussian_filter(im[..., l], 2.2) / nA, gaussian_filter(im[..., l], 10) / wA
            g[..., l] = im[..., l] / np.maximum(A, 0.4) * k0 + (near * k1 + wide * (1 - k1)) * (1 - k0)
        six[y:y + h, x:x + w], cov[y:y + h, x:x + w] = g, A
    way = ['right', 'left', 'above', 'below', 'eye', 'behind']
    pics = {'cover': cov, **{k: np.sqrt(np.clip(six[..., way.index(k)] / m, 0, 1)) for k, m in MOST.items()}}
    for k, v in scraps(os.path.join(ROOT, 'public/data/sky/great.bin')).items(): pics[k][S * 7 // 8:] = v
    write(f'{out}/{FILE}', pics, [('A', 'cover', 'above'), ('B', 'right', 'left'), ('C', 'eye', 'behind')],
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
