"""The galaxy skies of Riga (src/sky/dreamclouds.js, GALAXY), after two pictures of Martin's, grown as dreams.py's are:

    python3 tools/sky/galaxies.py [--draft] [--only wall0,veil] [--sheet out.png] [--pack]        (numpy, scipy, numba, pillow; some 15 minutes)
    python3 tools/sky/galaxies.py --large        (the same once more, twice as fine each way, for computers: galaxy-l.bin; half an hour a heap)

Martin, 30 Dec 2026: "galaxy looks nuts. lets build on it further ... change up the clouds. have some movement within the cloud formations, let
them do cloudy stuff ... try to recreate these. also combine elements of them to your own look, a more iterated even more stunning and ethereal".

    wall     a wall of heaped cloud, high on one side and down in steps to the other, its lower half in shelves
    bank     a long bank that climbs from nothing to a summit
    veil     silk: ribbons of thin cloud carried through whirls until they fold over one another, bright where they fold
    plume    the same drawn out into long curling locks
    river    the Milky Way, near: clouds of stars either side of a dark rift, a glow at its foot

The heaps are walked by the light as all clouds here are. The silk and the river are laid out, and what they do not need of the six ways of the light says
something else: for the silk "eye" and "behind" are the way it flows (right and up, a half is none), which the game moves it by (greatclouds.js).
Out: public/data/sky/galaxy.bin and galaxy-s.bin for phones.
"""
import math, sys, time, zlib
import numpy as np
from numba import njit, prange
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.interpolate import CubicSpline, PchipInterpolator
import dreams
from dreams import many
from volume import billow, fbm
from wonders import border, flat, frame, grown, noise2, sm

dreams.S, dreams.FILE = 2048, 'galaxy'
dreams.CELLS = {
    'wall0': dict(at=(0, 0, 832, 1024), up=8), 'river0': dict(at=(832, 0, 1216, 512)), 'bank0': dict(at=(832, 512, 1216, 512), up=8),
    'veil0': dict(at=(0, 1024, 1152, 768)), 'plume0': dict(at=(1152, 1024, 896, 768)),
}


# (Martin, 30 Dec 2026: "make all it (so basically hole sky) sharper, with better reso": twice the dots each way. A heap's own cells are only GRID times as
# many each way, as they have to fit into the machine; Blender draws the finer picture of them)
LARGE = '--large' in sys.argv; GRID = {'wall': 1.25, 'bank': 1.35}
if LARGE:
    sys.argv.remove('--large'); dreams.S, dreams.FILE, dreams.LARGE, dreams.KEEP = 4096, 'galaxy', True, '/tmp/sky/large'
    for c in dreams.CELLS.values(): c['at'] = tuple(2 * v for v in c['at'])


# ---- heaps with shelves at their foot
@njit(parallel=True, cache=True, fastmath=True)
def heap_water(sd, x0, y0, z0, cell, ca, sa, seed, yb, wide, shelf, foot):
    nz, ny, nx = sd.shape
    out = np.zeros((nz, ny, nx), np.float32)
    for iz in prange(nz):
        for iy in range(ny):
            for ix in range(nx):
                x, Y, Z = x0 + ix * cell, y0 + iy * cell, z0 + iz * cell
                y, z = Y * ca + Z * sa, -Y * sa + Z * ca
                # (the grown balls are bent out of round first, or every head is one)
                e1, e2, e3 = fbm(x * 2.2, y * 2.2, z * 2.2, seed + 50, 4) - 0.5, fbm(x * 2.2 + 7, y * 2.2, z * 2.2, seed + 51, 4) - 0.5, fbm(x * 2.2, y * 2.2 + 9, z * 2.2, seed + 52, 4) - 0.5
                jx, jy, jz = min(nx - 1, max(0, int(ix + 0.26 * e1 / cell))), min(ny - 1, max(0, int(iy + 0.26 * e2 / cell))), min(nz - 1, max(0, int(iz + 0.26 * e3 / cell)))
                d = sd[jz, jy, jx]; v = 0.0
                if d < 0.24 and y > yb - 0.1:
                    w = 0.12 * (fbm(x * 3, y * 3, z * 3, seed + 40, 3) - 0.5)
                    a = billow(x * 2.4 + w, y * 2.6, z * 2.4, seed, 2); b = billow(x * 6 + w, y * 6.4, z * 6, seed + 3, 3); c = billow(x * 16 + w, y * 17, z * 16, seed + 6, 3)
                    f = fbm(x * 38, y * 38, z * 38, seed + 9, 4) - 0.5
                    dry = sm(0.50, 0.68, fbm(x * 1.7, y * 2.0, z * 1.7, seed + 12, 4))
                    low = sm(yb + 0.75, yb + 0.15, y)
                    m = d - 0.18 * (a - 0.42) - (0.11 - 0.05 * low) * (b - 0.43) - (0.050 - 0.02 * low) * (c - 0.4) * (1 - 0.7 * dry) + (0.020 + 0.05 * dry) * f + 0.06 * dry
                    if m < 0: v = min(1.0, -m / (0.016 + 0.10 * dry + 0.07 * low))
                    # (no foot: lower down it thins out into torn haze, never a straight line)
                    v *= sm(yb - 0.04, yb + foot, y + 0.68 * foot * (fbm(x * 1.6, y * 3.0, z * 1.6, seed + 15, 5) - 0.5)) ** 1.5
                # (shelves: flat torn cloud before and under the heaps, thin where they end)
                if shelf > 0 and y < yb + shelf and v < 0.6:
                    q = fbm(x * 1.25 + 0.6 * y, y * 5.2 - 0.9 * x * 0.2, z * 1.6, seed + 60, 6); t = fbm(x * 5, y * 13, z * 6, seed + 61, 4) - 0.5
                    edge = sm(wide, wide * 0.55, abs(x) + 0.5 * t) * sm(yb + shelf, yb + 0.35 * shelf, y + 0.1 * t) * sm(yb - 0.16, yb + 0.16, y + 0.06 * t)
                    v = max(v, sm(0.47, 0.64, q + 0.16 * t) * edge * 0.20)
                out[iz, iy, ix] = v
    return out


def climb(rng, places, yb):
    b = []
    for x0, z0, top, r0 in places:
        x, z, y, r = x0, z0, yb, r0
        while y + r * 0.8 < top:
            b.append((x, y, z, r)); y += r * 0.5; x += rng.normal(0.0, 0.035); z += rng.normal(0, 0.03)
            t = (y - yb) / max(top - yb, 1e-3); r = r0 * (1.0 - 0.36 * t) * rng.uniform(0.75, 1.2)
            for _ in range(3):
                w, u = r * rng.uniform(0.35, 0.8), rng.uniform(0, 2 * math.pi)
                b.append((x + math.cos(u) * r * 0.95, y + rng.uniform(-0.35, 0.35) * r, z + math.sin(u) * r * 0.9, w))
    return b


def wall(name, W, H, a, rng, seed):
    f = frame(W, H, 2.5, -0.28, 0.60, a); yb = 0.0
    places = [(-0.34, 0, 2.55, 0.33), (-0.58, 0.05, 2.10, 0.27), (-0.12, -0.08, 2.02, 0.30), (0.06, 0.03, 1.58, 0.27), (0.27, -0.05, 1.22, 0.24), (0.48, 0.02, 0.92, 0.21), (0.68, -0.04, 0.60, 0.17), (0.88, 0.02, 0.40, 0.13), (-0.78, -0.03, 1.46, 0.18), (-0.93, 0.02, 0.8, 0.12)]
    sd = grown(climb(rng, places, yb), rng, f, k=0.025, gens=((9, 0.46), (6, 0.42)))
    return heap_water(sd, f['x0'], f['y0'], f['z0'], f['cell'], f['ca'], f['sa'], seed, yb, 1.1, 0.8, 0.62), 70.0, f['cell']


def bank(name, W, H, a, rng, seed):
    f = frame(W, H, 3.6, -0.22, 0.55, a); yb = 0.0
    # (its summit well inside the picture, and down again to nothing past it: cut there it stood as a cliff)
    places = [(0.62, 0, 0.92, 0.27), (0.36, -0.05, 0.88, 0.22), (0.86, 0.03, 0.84, 0.20), (1.06, -0.03, 0.60, 0.17), (1.25, 0.02, 0.36, 0.13), (1.42, -0.02, 0.22, 0.09), (1.56, 0.01, 0.12, 0.06), (0.10, 0.04, 0.80, 0.24), (-0.16, -0.05, 0.62, 0.22), (-0.40, 0.03, 0.58, 0.20), (-0.64, -0.02, 0.46, 0.18), (-0.88, 0.02, 0.38, 0.15), (-1.12, -0.02, 0.28, 0.12), (-1.36, 0, 0.18, 0.08)]
    sd = grown(climb(rng, places, yb), rng, f, k=0.025, gens=((9, 0.46), (6, 0.42)))
    return heap_water(sd, f['x0'], f['y0'], f['z0'], f['cell'], f['ca'], f['sa'], seed, yb, 1.6, 0.36, 0.40), 70.0, f['cell']


# ---- silk: ribbons laid along curves, folded over themselves across, so that a line of light stands along each fold; hair by hair, never a sheet
def silk(W, H, rng, seed, k, ribbons):
    """ribbons: (places it goes through, how wide it is at each, how much, how often it folds)"""
    A, U, V = (np.zeros((H, W), np.float64) for _ in range(3))
    for j, (way, wide, much, folds) in enumerate(ribbons):
        way = np.array(way, float); g = np.linspace(0, 1, len(way)); cx, cy, cw = CubicSpline(g, way[:, 0]), CubicSpline(g, way[:, 1]), PchipInterpolator(g, wide)
        long = np.hypot(*np.diff(way, axis=0).T).sum(); m = int(many(max(k, 1)) * 0.8 * (0.35 + long * float(np.mean(wide)) * 3)); s, t = rng.uniform(-1, 1, m), rng.uniform(0, 1, m)
        p = rng.uniform(0, 6.3, 9); own = rng.normal(0, 0.012, m); more = np.random.default_rng(seed + j)
        def at(s, t):
            o = s + 0.20 * np.sin(folds * s + 4.2 * t + p[0]) + 0.13 * np.sin(1.9 * folds * s - 6.0 * t + p[1]) + 0.05 * np.sin(4.3 * folds * s + 9 * t + p[2]) + 0.020 * np.sin(10 * folds * s - 13 * t + p[6]) + 0.010 * np.sin(23 * folds * s + 17 * t + p[7])
            o = o + 0.16 * np.sin(5.2 * t + p[3] + 1.4 * s) * t + 0.9 * (t - 0.55).clip(0) * np.sin(7 * s + p[4]) * 0.5
            o = o + own
            q = np.clip(t + 0.045 * np.sin(3 * s + 5 * t + p[5]), 0, 1); dx, dy = cx(q, 1), cy(q, 1); l = np.hypot(dx, dy) + 1e-6; w = cw(q)
            return cx(q) - dy / l * w * o, cy(q) + dx / l * w * o
        # (how thick the hair lies: fine across, long along)
        hair = noise2(512, 4096, 0.045, 0.012, seed + j, 7); mist = noise2(512, 512, 0.010, 0.016, seed + 30 + j, 5)
        for share in range(1 if k >= 1 else 4):          # (four times the dots want four times the points: the shape's own, then others by the same rule)
            if share: s, t, own = more.uniform(-1, 1, m), more.uniform(0, 1, m), more.normal(0, 0.012, m)
            x, y = at(s, t); x2, y2 = at(s, np.minimum(1, t + 0.004)); dx, dy = x2 - x, y2 - y; l = np.hypot(dx, dy) + 1e-7
            iu, iv = (s * 0.5 + 0.5) * 4095, t * 511; h = map_coordinates(hair, (iv, iu), order=1); b = map_coordinates(mist, (iv, (s * 0.5 + 0.5) * 511), order=1)
            w = much * (0.22 + 3.4 * np.clip(h - 0.38, 0, 1) ** 1.4) * np.clip(0.15 + 2.6 * (b - 0.32), 0, 1.6) * (1 - s ** 4) * np.sin(np.pi * t ** 0.8) ** 0.7
            w = w * l / 0.004 * cw(t) / m * W * H / 40
            px, py = x * H, y * H; ok = (px > 1) & (px < W - 2) & (py > 1) & (py < H - 2); px, py, w = px[ok], py[ok], w[ok]; dx, dy = (dx / l)[ok], (dy / l)[ok]
            ix, iy = px.astype(int), py.astype(int); fx, fy = px - ix, py - iy
            for P, c0 in ((A, w), (U, w * dx), (V, w * dy)):
                for ox, oy, c in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)): P += np.bincount((iy + oy) * W + ix + ox, c0 * c, H * W).reshape(H, W)
    A /= np.percentile(A[A > 0], 97); s = 16 / k; wide = gaussian_filter(A, s) + 1e-4; U, V = gaussian_filter(U, s), gaussian_filter(V, s); l = np.hypot(U, V) + 1e-9; U, V = U / l, V / l
    B = 0.62 * gaussian_filter(A, 0.7 / max(k, 0.7)) + 0.42 * gaussian_filter(A, 5 / k) + 0.55 * gaussian_filter(A, 22 / k)
    a = ((1 - np.exp(-1.7 * B)) * border(H, W, 0.14)).astype(np.float32)
    im = np.zeros((H, W, 6), np.float32)
    # (right: how folded it is just there, against its surroundings; left: how much lies round it; above: even; eye, behind: the way it flows, right and up)
    fold = np.clip((gaussian_filter(A, 1.4 / max(k, 0.7)) / (gaussian_filter(A, 20 / k) + 0.06) - 0.7) * 0.55, 0, 1.15)
    for i, c in enumerate((fold, np.clip(gaussian_filter(A, 26 / k) * 1.3, 0, 1.15), 0.9 * np.ones_like(A), np.ones_like(A) * 0.5, 0.5 + 0.5 * U, 0.5 - 0.5 * V)): im[..., i] = c * a
    return im, a


def veil(name, W, H, rng, seed, k):
    r = [(((0.04, 0.95), (0.45, 0.86), (0.78, 0.64), (1.00, 0.42), (1.46, 0.12)), (0.015, 0.09, 0.20, 0.27, 0.33), 1.25, 5.0),
         (((0.10, 0.97), (0.58, 0.94), (0.98, 0.79), (1.47, 0.52)), (0.012, 0.07, 0.14, 0.20), 1.1, 5.5),
         (((0.22, 0.80), (0.55, 0.62), (0.74, 0.38), (1.08, 0.22), (1.32, 0.03)), (0.010, 0.035, 0.045, 0.075, 0.10), 0.7, 4.0),
         (((0.02, 0.66), (0.36, 0.50), (0.70, 0.55), (1.05, 0.38), (1.45, 0.30)), (0.006, 0.020, 0.026, 0.04, 0.06), 0.6, 3.5),
         (((0.30, 0.92), (0.72, 0.80), (0.90, 0.58), (1.22, 0.50), (1.47, 0.36)), (0.010, 0.05, 0.08, 0.10, 0.12), 0.7, 4.5)]
    return silk(W, H, rng, seed, k, r)


def plume(name, W, H, rng, seed, k):
    r = [(((0.27, 0.97), (0.13, 0.70), (0.27, 0.42), (0.55, 0.24), (0.98, 0.04)), (0.020, 0.06, 0.11, 0.12, 0.14), 1.3, 4.5),
         (((0.28, 0.97), (0.30, 0.74), (0.48, 0.53), (0.82, 0.45), (1.12, 0.28)), (0.012, 0.030, 0.045, 0.045, 0.07), 0.7, 3.8),
         (((0.25, 0.96), (0.08, 0.60), (0.12, 0.32), (0.36, 0.04)), (0.015, 0.045, 0.07, 0.10), 0.8, 4.5),
         (((0.29, 0.97), (0.50, 0.82), (0.80, 0.76), (1.12, 0.62)), (0.010, 0.022, 0.030, 0.05), 0.5, 3.5),
         (((0.16, 0.62), (0.34, 0.60), (0.48, 0.38), (0.80, 0.20), (0.78, 0.05)), (0.006, 0.022, 0.030, 0.035, 0.05), 0.6, 3.5)]
    return silk(W, H, rng, seed, k, r)


# ---- the Milky Way, laid level, its foot at the left. right: rose, left: blue, above: gold, below: a few knots of pink; behind: how thick the stars lie
def river(name, W, H, rng, seed, k):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u, v = xx / W, yy / H
    plain = lambda a, b, s, o=7: noise2(H, W, a * k, b * k, seed + s, o + (k < 1))
    wx, wy = plain(0.006, 0.009, 21, 5) - 0.5, plain(0.006, 0.009, 22, 5) - 0.5
    def n(a, b, s, o=8, much=0.20): return map_coordinates(plain(a, b, s, o), (np.clip(yy + much * H * wy, 0, H - 1), np.clip(xx + much * H * wx * 2.0, 0, W - 1)), order=1)
    q = (v - 0.5 - 0.10 * np.sin(3.4 * u + 0.4) * 0.6 - 0.12 * (plain(0.0025, 0.0025, 1, 3) - 0.5)) / 0.25
    foot = np.exp(-((u - 0.14) / 0.17) ** 2); mid = np.exp(-((u - 0.45) / 0.22) ** 2); wide = 0.70 + 0.22 * foot + 0.35 * mid
    band = np.exp(-np.abs(q / wide) ** 2.2); core = np.exp(-(q / (0.62 * wide)) ** 2)
    c1, c2, c3 = n(0.0045, 0.0085, 2), n(0.013, 0.020, 3), n(0.042, 0.055, 4, 6)
    puff = np.clip(0.18 + 2.7 * (c1 - 0.38) + 1.5 * (c2 - 0.42), 0.0, 1.7) * (0.75 + 1.5 * (c3 - 0.42))
    light = band * np.clip(puff, 0.02, 1.8)
    rid = lambda a, b, s: (1 - np.abs(2 * n(a, b, s, 7, 0.30) - 1)) ** 3
    big, m2, fine = n(0.0050, 0.013, 6, 7, 0.14), rid(0.008, 0.016, 7), rid(0.022, 0.036, 8)
    torn = 1.1 * (n(0.010, 0.022, 31, 7) - 0.5) + 0.7 * (n(0.03, 0.05, 32, 6) - 0.5)
    way = q + 0.13 * np.sin(6.3 * u + 0.6) + 0.9 * wy + 0.05 + torn; fork = q - 0.40 + 1.1 * (u - 0.35) + 0.8 * wx + torn
    rift = np.exp(-np.abs(way / (0.25 + 0.05 * np.sin(9 * u))) ** 2.6) * np.clip((u - 0.03) / 0.12, 0, 1) + 0.55 * np.exp(-(fork / 0.13) ** 2) * np.exp(-((u - 0.52) / 0.2) ** 2)
    # (clouds of stars stand brightest along the lane's own edges)
    light = light * (0.75 + 1.1 * np.exp(-((np.abs(way) - 0.44) / 0.17) ** 2) * np.clip(0.3 + 3.0 * (c2 - 0.38), 0, 1.6))
    tau = 1.9 * rift * np.clip(0.75 + 2.6 * (big - 0.42), 0.2, 1.7) + 1.1 * m2 * np.exp(-(q / 0.75) ** 2) * np.clip(2.2 * (big - 0.2), 0, 1.2) + 0.6 * fine * np.exp(-(q / 0.85) ** 2)
    side = 0.5 + 0.5 * np.tanh(-1.6 * (q + 0.1)); knots = np.clip(n(0.018, 0.024, 12, 5) - 0.60, 0, 1) * 9 * np.exp(-((way - 0.1) / 0.4) ** 2) * np.exp(-((u - 0.50) / 0.09) ** 2)
    rose = light * (0.42 + 0.70 * core); gold = light * (0.25 + 0.95 * core) * (0.30 + 1.25 * foot + 0.75 * mid); blue = light * (0.75 - 0.35 * core) + 0.30 * np.exp(-(q / 1.25) ** 2) * (0.3 + c1) * (0.35 + 0.9 * side)
    warm, cold, dust = np.exp(-0.95 * tau), np.exp(-1.7 * tau), 1 - np.exp(-1.2 * tau)
    ends = np.clip(np.minimum(u / 0.05, (1 - u) / 0.22), 0, 1) ** 1.4 * np.clip(np.minimum(v, 1 - v) / 0.10, 0, 1)
    A = (np.clip(np.clip(1.15 * rose + 0.9 * blue + 0.4 * gold, 0, 1) * warm + 0.80 * dust * band ** 0.4, 0, 1) * ends).astype(np.float32)
    im = np.zeros((H, W, 6), np.float32)
    for i, c in enumerate((rose * warm, blue * cold, gold * warm, knots * np.exp(-0.5 * tau), 0.5 * band, np.clip((0.35 + light) * np.exp(-0.7 * tau) * band ** 0.5, 0, 1))): im[..., i] = np.clip(c, 0, 1.15) * A
    return im, A


dreams.THIN = {'veil': veil, 'plume': plume, 'river': river}
dreams.SHAPES = {'wall': wall, 'bank': bank}


def make(name, c, draft=False):
    """The heaps are lit by Blender itself (blendclouds.py): its light goes on from bounce to bounce inside a cloud, and an edge with the sun behind it is a
    thin line of silver as it is in life; the walks the other clouds are lit by left that edge broad and even. Some 6 minutes each."""
    if name[:-1] not in dreams.SHAPES: return plainly(name, c, draft)
    from blendclouds import render
    t0 = time.time(); W, H = c['at'][2:]; W, H = (W // 2, H // 2) if draft else (W, H)
    rng = np.random.default_rng(zlib.crc32(name.encode())); g = GRID[name[:-1]] / 2 if LARGE else 1
    rho, unit, cell = dreams.SHAPES[name[:-1]](name, int(W * g), int(H * g), math.radians(c['up']), rng, int(rng.integers(1, 9999)))
    im, A = render(rho, unit * cell, W, H, 12 if draft else 24 if LARGE else 40)
    # (its foot goes into the haze, and the light behind it does not come through there: a thin shelf would stand as a white slab)
    xx, yy = np.linspace(0, 1, W)[None], np.linspace(1, 0, H)[:, None]; ease = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    fade = ease(0, 0.05, np.minimum(xx, 1 - xx)) * ease(0, 0.03, 1 - yy) * ease(0.02, 0.20, yy + 0.05 * np.sin(9 * xx + 1.3))
    im = im * fade[..., None]; im[..., 5] *= 0.10 + 0.90 * (ease(0.16, 0.46, yy) if name[:4] == 'wall' else ease(0.20, 0.42, yy + 0.10 * xx)); A = A * fade
    print(f'{name}: {W}x{H}x{rho.shape[0]}, {time.time() - t0:.0f} s', flush=True); return im, A


plainly, dreams.make = dreams.make, make

if __name__ == '__main__': dreams.main()
