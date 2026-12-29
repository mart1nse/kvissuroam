"""The second set of Riga's skies out of this world, after eleven pictures of Martin's (src/sky/dreamclouds.js, VISION), grown as dreams.py's are:

    python3 tools/sky/visions.py [--draft] [--only tower0,wisp] [--sheet out.png] [--pack]        (numpy, scipy, numba, pillow; some 10 minutes)

Martin, 29 Dec 2026: "try a few more * ethereal (but somewhat real) cloud types * sky themes and colors (perhaps some can be a touch darker too and also
perhaps try one to be "teal and orange")".

    tower    a cumulus as high as weather goes, heads on heads, rain falling from its flat foot
    massif   a mountain range of heaped cloud, summits and valleys
    wisp     threads of high cloud curled into one another as smoke is
    river    the Milky Way: light in three colours, and the dust before it (no cloud: its own lines in greatclouds.js colour it)
    bolt     lightning, forked

Out: public/data/sky/vision.bin and vision-s.bin for phones.
"""
import math
import numpy as np
from numba import njit, prange
from scipy.ndimage import gaussian_filter, map_coordinates
import dreams
from dreams import lay, many
from volume import billow, fbm
from wonders import border, flat, frame, grown, noise2, sm

dreams.FILE = 'vision'
dreams.CELLS = {
    'tower0': dict(at=(0, 0, 640, 1024), up=8), 'tower1': dict(at=(640, 0, 640, 1024), up=8),
    'massif0': dict(at=(0, 1024, 1024, 768), up=8), 'massif1': dict(at=(1024, 1024, 1024, 768), up=8),
    'wisp0': dict(at=(1280, 0, 768, 480)), 'river0': dict(at=(1280, 480, 768, 352)),
    'bolt0': dict(at=(1280, 832, 384, 192)), 'bolt1': dict(at=(1664, 832, 384, 192)),
}


# ---- heaped cloud, its foot flat, rain under it
@njit(parallel=True, cache=True, fastmath=True)
def heap_water(sd, x0, y0, z0, cell, ca, sa, seed, yb, rain):
    nz, ny, nx = sd.shape
    out = np.zeros((nz, ny, nx), np.float32)
    for iz in prange(nz):
        for iy in range(ny):
            for ix in range(nx):
                x, Y, Z = x0 + ix * cell, y0 + iy * cell, z0 + iz * cell
                y, z = Y * ca + Z * sa, -Y * sa + Z * ca
                d = sd[iz, iy, ix]; v = 0.0
                if d < 0.20 and y > yb - 0.12:
                    w = 0.10 * (fbm(x * 3, y * 3, z * 3, seed + 40, 3) - 0.5)
                    a = billow(x * 2.9 + w, y * 2.9, z * 2.9, seed, 2); b = billow(x * 7 + w, y * 7, z * 7, seed + 3, 3); c = billow(x * 18, y * 18, z * 18, seed + 6, 3)
                    f = fbm(x * 42, y * 42, z * 42, seed + 9, 4) - 0.5
                    dry = fbm(x * 1.9, y * 2.3, z * 1.9, seed + 12, 4)                      # (some sides are drying out: soft and torn there)
                    m = d - 0.17 * (a - 0.42) - 0.10 * (b - 0.43) - 0.045 * (c - 0.4) + 0.018 * f + 0.10 * max(0.0, dry - 0.56)
                    foot = yb + 0.05 * (fbm(x * 3.5, 1.0, z * 3.5, seed + 15, 4) - 0.5) + 0.02 * f - y
                    m = max(m, foot)
                    if m < 0: v = min(1.0, -m / (0.012 + 0.11 * max(0.0, dry - 0.5)))
                if rain > 0 and y < yb + 0.04 and v < 0.05:
                    s = x + 0.22 * (yb - y)
                    r = sm(0.44, 0.10, abs(s + 0.05)) * sm(0.40, 0.1, abs(z))
                    if r > 0: v = max(v, rain * r * sm(0.30, 0.70, fbm(s * 11, y * 0.9, z * 6, seed + 18, 4)) * sm(-0.02, 0.10, y))
                out[iz, iy, ix] = v
    return out


def climb(rng, places, yb):
    b = []
    for x0, z0, top, r0 in places:
        x, z, y, r = x0, z0, yb, r0
        while y + r * 0.8 < top:
            b.append((x, y, z, r)); y += r * 0.55; x += rng.normal(0.006, 0.022); z += rng.normal(0, 0.02)
            t = (y - yb) / max(top - yb, 1e-3); r = r0 * (1.0 - 0.30 * math.sin(math.pi * min(1, t * 1.1)) + 0.10 * t) * rng.uniform(0.82, 1.16)
            for _ in range(3):
                w, u = r * rng.uniform(0.40, 0.72), rng.uniform(0, 2 * math.pi)
                b.append((x + math.cos(u) * r * 0.85, y + rng.uniform(-0.3, 0.3) * r, z + math.sin(u) * r * 0.85, w))
            if rng.uniform() < 0.55: b.append((x + rng.uniform(-0.7, 0.7) * r, y + rng.uniform(-0.2, 0.5) * r, z - r * rng.uniform(0.7, 1.05), r * rng.uniform(0.45, 0.75)))
    return b


def tower(name, W, H, a, rng, seed):
    f = frame(W, H, 2.0, -0.06, 0.62, a); yb = 0.42
    if name.endswith('0'): places = [(-0.10, 0, 2.95, 0.36), (0.12, -0.10, 2.35, 0.30), (0.36, -0.05, 1.62, 0.25), (-0.42, 0.04, 1.75, 0.24), (0.58, 0.04, 1.10, 0.18), (-0.64, -0.04, 1.05, 0.17), (0.76, -0.02, 0.76, 0.11), (-0.80, 0.02, 0.72, 0.10)]
    else: places = [(0.16, 0, 2.70, 0.34), (-0.14, -0.10, 2.92, 0.27), (-0.40, 0.02, 1.95, 0.26), (0.50, -0.05, 1.50, 0.23), (-0.62, -0.05, 1.20, 0.18), (0.70, 0.03, 0.96, 0.14), (-0.80, 0.0, 0.78, 0.10)]
    sd = grown(climb(rng, places, yb), rng, f, k=0.02, gens=((9, 0.44), (6, 0.42)))
    return heap_water(sd, f['x0'], f['y0'], f['z0'], f['cell'], f['ca'], f['sa'], seed, yb, 0.005), 130.0, f['cell']


def rain(im, A):
    """The rain as one sees it from forty kilometres: soft shafts, slanted, let out to nothing before the ground."""
    H, W = A.shape; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); y0 = 0.858 * H
    t = np.clip((yy - y0) / (H - y0), 0, 1); s = xx / W + 0.10 * t
    shafts = noise2(H, W, 5.0 / W, 0.35 / H, 77, 4); shafts = map_coordinates(shafts, (yy, np.clip(xx + 0.10 * t * W, 0, W - 1)), order=1)
    want = 0.62 * np.exp(-((s - 0.44) / 0.24) ** 2) * np.clip((shafts - 0.30) * 2.4, 0, 1) * (1 - t) ** 0.8 * np.clip(1.15 - t, 0, 1)
    low = yy > y0; solid = np.clip((A - 0.5) * 4, 0, 1); a = np.where(low, np.maximum(want * (1 - solid), A * solid), A)
    own = np.array((0.42, 0.42, 0.30, 0.25, 0.40, 1.1), np.float32)
    im = np.where(low[..., None], im * solid[..., None] + (want * (1 - solid))[..., None] * own, im)
    return im.astype(np.float32), a.astype(np.float32)


def massif(name, W, H, a, rng, seed):
    f = frame(W, H, 2.8, -0.10, 0.52, a); yb = 0.10
    if name.endswith('0'): places = [(-0.66, 0, 1.40, 0.29), (-0.38, -0.06, 1.20, 0.25), (-0.96, 0.03, 0.98, 0.20), (-0.10, 0.02, 1.08, 0.23), (0.20, -0.05, 0.78, 0.20), (0.48, 0.02, 0.98, 0.19), (0.74, -0.04, 0.62, 0.17), (0.98, 0.02, 0.44, 0.13), (1.18, 0, 0.30, 0.09), (-1.14, -0.02, 0.60, 0.12)]
    else: places = [(0.30, 0, 1.46, 0.28), (0.02, -0.07, 1.12, 0.24), (0.60, -0.04, 1.20, 0.24), (-0.30, 0.03, 1.02, 0.22), (-0.62, -0.03, 1.22, 0.21), (-0.90, 0.03, 0.74, 0.18), (0.92, 0.03, 0.82, 0.18), (-1.12, 0, 0.42, 0.13), (1.16, -0.02, 0.42, 0.12)]
    sd = grown(climb(rng, places, yb - 0.05), rng, f, k=0.02, gens=((9, 0.44), (6, 0.42)))
    return heap_water(sd, f['x0'], f['y0'], f['z0'], f['cell'], f['ca'], f['sa'], seed, yb, 0.0), 130.0, f['cell']


# ---- threads curled by the air they hang in: carried through a field of whirls of three sizes
def wisp(name, W, H, rng, seed, k):
    A = np.zeros((H, W), np.float64); asp = W / H
    for j in range(6):
        n = many(k) // 6; gy = rng.uniform(0.25, 0.75); s = rng.uniform(0, 1, n); lane = np.round(rng.uniform(0, 1, n) ** 1.0 * 40) / 40
        x = (0.10 + 0.80 * s) * asp; y = gy + 0.16 * np.sin(3.1 * s + j * 1.9) + (lane - 0.5) * (0.10 + 0.16 * np.sin(np.pi * s)) + rng.normal(0, 0.0045, n)
        w = np.sin(np.pi * s) ** 0.7 * (0.35 + 0.65 * np.sin(17 * lane + 5 * s + j) ** 2) * (0.5 + 0.5 * np.sin(9 * s + 23 * lane))**0.8
        whirls = [(rng.uniform(0.1, 0.9) * asp, rng.uniform(0.15, 0.85), r * rng.uniform(0.7, 1.3), rng.choice((-1, 1)) * v) for r, v, m in ((0.30, 1.5, 4), (0.14, 2.2, 6), (0.06, 2.6, 7)) for _ in range(m)]
        for step in range(14):
            dx, dy = np.zeros(n), np.zeros(n)
            for cx, cy, r, v in whirls:
                ex, ey = x - cx, y - cy; g = v / 14 * np.exp(-(ex * ex + ey * ey) / (r * r)); dx -= ey * g; dy += ex * g
            x += dx; y += dy
        lay(A, x / asp * W, y * H, np.nan_to_num(w))
    A *= W * H / many(k); f = noise2(H, W, 0.007 * k, 0.010 * k, seed, 5)
    A = 0.62 * gaussian_filter(A, 0.8 / k) + 0.38 * gaussian_filter(A, 6 / k) + 0.10 * gaussian_filter(A, 26 / k)
    A = (1 - np.exp(-0.62 * A * np.clip(2.2 * (f - 0.22), 0.1, 1.6))).astype(np.float32) * border(H, W, 0.14)
    return flat(A, 0.9 + 0.3 * f), A


# ---- the Milky Way, laid level: right: rose, left: blue, above: gold; what covers and gives no light is dust
def river(name, W, H, rng, seed, k):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u, v = xx / W, yy / H
    plain = lambda a, b, s, o=7: noise2(H, W, a * k, b * k, seed + s, o)
    wx, wy = plain(0.010, 0.016, 21, 5) - 0.5, plain(0.010, 0.016, 22, 5) - 0.5
    def n(a, b, s, o=7, much=0.16): return map_coordinates(plain(a, b, s, o), (np.clip(yy + much * H * wy, 0, H - 1), np.clip(xx + much * H * wx * 2.2, 0, W - 1)), order=1)
    q = (v - 0.5 - 0.10 * (plain(0.004, 0.004, 1, 3) - 0.5)) / 0.27
    bulge = np.exp(-((u - 0.40) / 0.17) ** 2); wide = 0.75 + 0.45 * bulge
    band = np.exp(-(q / wide) ** 2); core = np.exp(-(q / (0.46 * wide)) ** 2)
    c1, c2, c3 = n(0.007, 0.015, 2), n(0.020, 0.036, 3), n(0.060, 0.085, 4, 5)
    light = band * np.clip(0.30 + 2.1 * (c1 - 0.36) + 0.9 * (c2 - 0.42), 0.05, 1.5) * (0.80 + 0.9 * (c3 - 0.42))
    # (the dust: how much of it lies on each way, its light falls off with that. A rift along the middle, forked, and threads that lead out of it)
    rid = lambda a, b, s: (1 - np.abs(2 * n(a, b, s, 7, 0.24) - 1)) ** 3
    big, mid, fine = n(0.006, 0.020, 6, 7, 0.24), rid(0.012, 0.030, 7), rid(0.030, 0.060, 8)
    rift = np.exp(-((q + 0.22 * np.sin(5 * u + 1) + 0.9 * wy) / 0.30) ** 2)
    tau = rift * np.clip(6.0 * (big - 0.40), 0, 3.0) + 1.5 * mid * np.exp(-(q / 0.62) ** 2) + 0.8 * fine * np.exp(-(q / 0.72) ** 2)
    dim = np.exp(-1.15 * tau); dust = 1 - dim
    rose = light * (0.50 + 0.80 * core); blue = light * (1.0 - 0.55 * core) + 0.22 * np.exp(-(q / 1.1) ** 2) * c1; gold = light * core * (0.45 + 1.2 * bulge)
    A = (np.clip(np.clip(1.25 * rose + 0.8 * blue, 0, 1) * dim + 0.72 * dust * band ** 0.5, 0, 1) * np.clip(np.minimum(u, 1 - u) / 0.12, 0, 1) ** 1.5 * np.clip(np.minimum(v, 1 - v) / 0.10, 0, 1)).astype(np.float32)
    im = np.zeros((H, W, 6), np.float32)
    warm = np.exp(-0.75 * tau); cold = np.exp(-1.5 * tau)          # (dust lets the red through first)
    for i, c in ((0, rose * warm), (1, blue * cold), (2, gold * warm)): im[..., i] = np.clip(c, 0, 1.15) * A
    return im, A


def bolt(name, W, H, rng, seed, k):
    A = np.zeros((H, W), np.float64)
    def arc(p, q, w, deep):
        pts = np.array([p, q], np.float64); d = 0.16 * np.hypot(*(np.array(q) - p))
        for _ in range(7):
            m = (pts[1:] + pts[:-1]) / 2 + rng.normal(0, d, (len(pts) - 1, 2)); o = np.empty((2 * len(pts) - 1, 2)); o[::2] = pts; o[1::2] = m; pts = o; d *= 0.50
        for a, b in zip(pts[:-1], pts[1:]):
            m = max(2, int(np.hypot((b[0] - a[0]) * W, (b[1] - a[1]) * H) * 3)); t = np.linspace(0, 1, m)
            lay(A, (a[0] + (b[0] - a[0]) * t) * W, (a[1] + (b[1] - a[1]) * t) * H, np.full(m, w / 3))
        if deep:
            for i in rng.integers(10, len(pts) - 12, 6 if deep > 1 else 3):
                way = pts[min(len(pts) - 1, i + 12)] - pts[i]; an = math.atan2(way[1] * H, way[0] * W) + rng.choice((-1, 1)) * rng.uniform(0.4, 0.95); ln = rng.uniform(0.10, 0.26) * (1 if deep > 1 else 0.55)
                arc(pts[i], pts[i] + ln * np.array((math.cos(an), math.sin(an) * W / H)), w * 0.45, deep - 1)
    if name.endswith('0'): arc((0.10, 0.62), (0.90, 0.40), 1.0, 2); arc((0.16, 0.40), (0.46, 0.60), 0.6, 1)
    else: arc((0.16, 0.22), (0.80, 0.80), 1.0, 2)
    A = np.clip(1.5 * gaussian_filter(A, 0.6 / k), 0, 1) + 0.55 * np.clip(gaussian_filter(A, 3 / k) * 2.4, 0, 1) + 0.35 * np.clip(gaussian_filter(A, 11 / k) * 4, 0, 1)
    A = np.clip(A, 0, 1).astype(np.float32) * border(H, W, 0.10)
    return flat(A, np.ones_like(A)), A


dreams.THIN = {'wisp': wisp, 'river': river, 'bolt': bolt}
dreams.SHAPES = {'tower': tower, 'massif': massif}
dreams.AFTER = {'tower': rain}
dreams.LOOSE, dreams.CARVE = set(), {'tower': 1.0, 'massif': 1.0}

if __name__ == '__main__': dreams.main()
