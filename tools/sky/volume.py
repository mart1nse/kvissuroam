"""Clouds as volumes: how one is shaped and how the light goes through it (tools/sky/clouds.py makes the pictures).

A cloud is a grid of water density in the frame of the camera that looks at it (x right, y up, z away from the eye), so the six
ways the light may come from (right, left, above, below, the eye's side, behind) are the grid's own axes and how much light
reaches each cell from each of them is one running sum along the grid. A path tracer then walks the light's way through the
cloud backwards from the eye, bend by bend, as the droplets scatter it: up to a hundred times in a thick one, which is what makes
a cloud white and soft and its thin edges bright against the sun. Nothing of it is guessed by a formula at run time: the game
picks from the six pictures by where the sun stands (src/world/realclouds.js).
"""
import math
import numpy as np
from numba import njit, prange


@njit(cache=True, fastmath=True)
def _h(ix, iy, iz, s):
    n = (ix * 374761393 + iy * 668265263 + iz * 2147483647 + s * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFF) / 16777216.0


@njit(cache=True, fastmath=True)
def vnoise(x, y, z, s):
    ix, iy, iz = math.floor(x), math.floor(y), math.floor(z)
    fx, fy, fz = x - ix, y - iy, z - iz
    fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); fz = fz * fz * (3 - 2 * fz)
    ix, iy, iz = int(ix), int(iy), int(iz)
    a = _h(ix, iy, iz, s) * (1 - fx) + _h(ix + 1, iy, iz, s) * fx
    b = _h(ix, iy + 1, iz, s) * (1 - fx) + _h(ix + 1, iy + 1, iz, s) * fx
    c = _h(ix, iy, iz + 1, s) * (1 - fx) + _h(ix + 1, iy, iz + 1, s) * fx
    d = _h(ix, iy + 1, iz + 1, s) * (1 - fx) + _h(ix + 1, iy + 1, iz + 1, s) * fx
    return (a * (1 - fy) + b * fy) * (1 - fz) + (c * (1 - fy) + d * fy) * fz


@njit(cache=True, fastmath=True)
def fbm(x, y, z, s, octaves):
    v, a, t = 0.0, 0.5, 0.0
    for o in range(octaves):
        v += a * vnoise(x, y, z, s + o); t += a
        x, y, z, a = x * 2.03 + 3.1, y * 2.03 + 1.7, z * 2.03 + 5.3, a * 0.5
    return v / t


@njit(cache=True, fastmath=True)
def worley(x, y, z, s):
    """How far the nearest point is (0 at it), one point a cell."""
    ix, iy, iz = int(math.floor(x)), int(math.floor(y)), int(math.floor(z))
    best = 9.0
    for a in range(-1, 2):
        for b in range(-1, 2):
            for c in range(-1, 2):
                jx, jy, jz = ix + a, iy + b, iz + c
                dx = jx + _h(jx, jy, jz, s) - x
                dy = jy + _h(jx, jy, jz, s + 71) - y
                dz = jz + _h(jx, jy, jz, s + 143) - z
                d = dx * dx + dy * dy + dz * dz
                if d < best: best = d
    return math.sqrt(best)


@njit(cache=True, fastmath=True)
def billow(x, y, z, s, octaves):
    """Round heads pressed together at every size, 1 on a head and 0 in the creases: a cauliflower's skin."""
    v, a, t = 0.0, 0.6, 0.0
    for o in range(octaves):
        v += a * max(0.0, 1.0 - worley(x, y, z, s + 17 * o)); t += a
        x, y, z, a = x * 2.1 + 1.3, y * 2.1 + 4.1, z * 2.1 + 2.7, a * 0.5
    return v / t


@njit(parallel=True, cache=True, fastmath=True)
def splat(sd, balls, x0, y0, z0, cell, k):
    """The distance to a heap of balls (x, y, z, r), melted into one another over k."""
    nz, ny, nx = sd.shape
    for iz in prange(nz):
        z = z0 + iz * cell
        for b in range(balls.shape[0]):
            bx, by, bz, br = balls[b]
            R = br + 4 * k
            if abs(z - bz) > R: continue
            ya, yb = max(0, int((by - R - y0) / cell)), min(ny, int((by + R - y0) / cell) + 2)
            xa, xb = max(0, int((bx - R - x0) / cell)), min(nx, int((bx + R - x0) / cell) + 2)
            kk = min(k, br * 0.35)
            for iy in range(ya, yb):
                y = y0 + iy * cell
                for ix in range(xa, xb):
                    x = x0 + ix * cell
                    d = math.sqrt((x - bx) ** 2 + (y - by) ** 2 + (z - bz) ** 2) - br
                    c = sd[iz, iy, ix]
                    h = max(kk - abs(d - c), 0.0) / kk
                    sd[iz, iy, ix] = min(d, c) - h * h * kk * 0.25


def lights(rho, sigma, g):
    """How much light reaches each cell from the six ways: right, left, above, below, the eye's side, behind."""
    out, thin = [], []
    for ax, rev in ((2, True), (2, False), (1, True), (1, False), (0, False), (0, True)):
        r = np.flip(rho, ax) if rev else rho
        c = np.cumsum(r, axis=ax, dtype=np.float32) - 0.5 * r
        c = np.flip(c, ax) if rev else c
        out.append(np.exp(-sigma * c).astype(np.float16)); thin.append(np.exp(-sigma * (1 - g) * c).astype(np.float16))
    return np.stack(out).astype(np.float32), np.stack(thin).astype(np.float32)


@njit(cache=True, fastmath=True)
def _hg(c, g):
    d = 1 + g * g - 2 * g * c
    return (1 - g * g) / (4 * math.pi * d * math.sqrt(d))


DIRS = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, -1], [0, 0, 1]], dtype=np.float64)


@njit(parallel=True, cache=True, fastmath=True)
def trace(rho, T, Q, sigma, g, H, W, sub, spp, bends, L):
    """The six pictures: a walk of light through the cloud a sample, seen along z from its near side. `sub` cells a pixel.
    T: the light that reaches a cell (`lights`, on a grid half as fine), Q the same through the thinner water of the late bends."""
    nz, ny, nx = rho.shape
    out = np.zeros((H, W, 6), np.float32)
    for py in prange(H):
        np.random.seed(py * 7919 + 13)
        for px in range(W):
            acc = np.zeros(6)
            # (the first cell with anything in it along this way: empty air is not walked)
            cx, cy = min(nx - 1, int((px + 0.5) * sub)), min(ny - 1, int((py + 0.5) * sub))
            z0 = -1
            for iz in range(nz):
                if rho[iz, cy, cx] > 0.002:
                    z0 = iz; break
            if z0 < 0: continue
            for s in range(spp):
                x, y, z = (px + np.random.random()) * sub, (py + np.random.random()) * sub, float(z0)
                dx, dy, dz = 0.0, 0.0, 1.0
                gg, sg = g, sigma
                for n in range(bends):
                    hit = False
                    while True:
                        t = -math.log(1 - np.random.random()) / sg
                        x += dx * t; y += dy * t; z += dz * t
                        if x < 0 or y < 0 or z < 0 or x >= nx or y >= ny or z >= nz: break
                        r = rho[int(z), int(y), int(x)]
                        if np.random.random() < r:
                            hit = True; break
                    if not hit: break
                    ix, iy, iz = min(int(x) >> 1, T.shape[3] - 1), min(int(y) >> 1, T.shape[2] - 1), min(int(z) >> 1, T.shape[1] - 1)
                    for l in range(6):
                        c = dx * L[l, 0] + dy * L[l, 1] + dz * L[l, 2]
                        acc[l] += (T[l, iz, iy, ix] * _hg(c, gg)) if n < 6 else Q[l, iz, iy, ix] * 0.0795774715
                    # (after a few bends the way is as good as lost: even scattering in thinner water is the same light, sooner)
                    if n == 5: sg, gg = sigma * (1 - g), 0.0      # (T turns to Q with it)
                    if gg == 0.0: c = 2 * np.random.random() - 1
                    else:
                        q = (1 - gg * gg) / (1 - gg + 2 * gg * np.random.random())
                        c = (1 + gg * gg - q * q) / (2 * gg)
                    si, ph = math.sqrt(max(0.0, 1 - c * c)), 2 * math.pi * np.random.random()
                    # (turned by that angle)
                    if abs(dz) > 0.99999:
                        nx_, ny_, nz_ = si * math.cos(ph), si * math.sin(ph), c * (1 if dz > 0 else -1)
                    else:
                        r_ = math.sqrt(1 - dz * dz)
                        nx_ = si * (dx * dz * math.cos(ph) - dy * math.sin(ph)) / r_ + dx * c
                        ny_ = si * (dy * dz * math.cos(ph) + dx * math.sin(ph)) / r_ + dy * c
                        nz_ = -si * math.cos(ph) * r_ + dz * c
                    m = 1.0 / math.sqrt(nx_ * nx_ + ny_ * ny_ + nz_ * nz_)
                    dx, dy, dz = nx_ * m, ny_ * m, nz_ * m
            for l in range(6): out[py, px, l] = acc[l] / spp * math.pi
    return out
