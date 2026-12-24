"""The great clouds of a page with the new sky (src/sky/greatclouds.js), the ones people stop for, out of clouds modelled as volumes:

    python3 tools/sky/wonders.py [--draft] [--only lens,storm0] [--sheet out.png] [--pack]        (numpy, scipy, numba, pillow; some 15 minutes)

Martin, 24 Dec 2026: "research some of the most beautiful and stunning kinds of clouds and cloud formations and try to put them
into the game (low medium high etc)". What each is, from the WMO's cloud atlas (https://cloudatlas.wmo.int):

    storm    cumulonimbus capillatus incus, a storm 12 km high with its anvil spread along the wind and mamma hanging under it
    mother   a supercell: the turning updraught as a pile of plates, a wall cloud under it, its tower and anvil over it
    lens     altocumulus lenticularis, smooth lenses standing in the waves of the wind, one over another
    wave     fluctus: a layer's top rolled up into breaking waves where one wind slides over another (Kelvin and Helmholtz)
    roll     volutus: a long low roll of cloud turning about its own length
    jelly    altocumulus floccus virga: small heads whose snow falls out in long threads and dries up on the way
    mares    cirrus uncinus, mares' tails: hooks of falling ice drawn out by the wind
    nacre    a polar stratospheric cloud, mother of pearl, 20 km up (the game gives it its colours by how thick it is)

They are made as clouds.py's are: the light's way through the water is walked for the five ways the sun may stand from it. The
threads of ice (mares, nacre) are so thin that light goes through them once: those are only laid out. Out: public/data/sky/great.bin
and great-s.bin for phones, the picture's lowest eighth clouds.bin's own torn scraps (what the program frays an edge with).
"""
import argparse, math, os, time, zlib
import numpy as np
from numba import njit, prange
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from clouds import CELLS as LOW_CELLS, G, MOST, ROOT, calm, grow, lit
from pack import write
from volume import DIRS, billow, fbm, lights, splat, trace, vnoise, worley

S = 2048
CELLS = {
    'mother0': dict(at=(0, 0, 1024, 512), up=9), 'mares0': dict(at=(1024, 0, 1024, 512)),
    'jelly0': dict(at=(0, 512, 512, 512), up=18), 'jelly1': dict(at=(512, 512, 512, 512), up=18),
    'mares1': dict(at=(1024, 512, 1024, 256)), 'wave0': dict(at=(1024, 768, 1024, 256), up=10),
    **{f'lens{i}': dict(at=(512 * i, 1024, 512, 256), up=14) for i in range(4)},
    'storm0': dict(at=(0, 1280, 1024, 384), up=11), 'storm1': dict(at=(1024, 1280, 1024, 384), up=11),
    'roll0': dict(at=(0, 1664, 1024, 128), up=6), 'nacre0': dict(at=(1024, 1664, 1024, 128)),
}


def frame(W, H, wide, y0, zr, a):
    """A grid of cells `wide` across, its lowest row at y0 (the picture's own up), zr deep to each side."""
    cell = wide / W
    return dict(cell=cell, x0=-wide / 2, y0=y0, z0=-zr, nz=int(2 * zr / cell), ny=H, nx=W, ca=math.cos(a), sa=math.sin(a))


@njit(cache=True, fastmath=True)
def sm(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


@njit(cache=True, fastmath=True)
def pouch(x, z, s):
    """Round pouches side by side, 1 in the middle of one and 0 between them."""
    d = worley(x, 0.5, z, s)
    return math.sqrt(max(0.0, 1 - (d / 0.72) ** 2))


# ---- a storm and its anvil (one unit 10 km)
@njit(parallel=True, cache=True, fastmath=True)
def storm_water(sd, x0, y0, z0, cell, ca, sa, seed, xt, down, up, top):
    nz, ny, nx = sd.shape
    out = np.zeros((nz, ny, nx), np.float32)
    for iz in prange(nz):
        for iy in range(ny):
            for ix in range(nx):
                x, Y, Z = x0 + ix * cell, y0 + iy * cell, z0 + iz * cell
                y, z = Y * ca + Z * sa, -Y * sa + Z * ca
                if y < -0.01 or y > top + 0.2: continue
                v = 0.0
                d = sd[iz, iy, ix]
                if d < 0.13 and y > 0.075:
                    b = billow(x * 7, y * 7, z * 7, seed, 3); c = billow(x * 17, y * 17, z * 17, seed + 3, 4); f = fbm(x * 40, y * 40, z * 40, seed + 5, 4)
                    m = max(d - 0.10 * (b - 0.45) - 0.05 * (c - 0.4) + 0.014 * (f - 0.5), 0.105 + 0.03 * (fbm(x * 6, 1.0, z * 6, seed + 9, 4) - 0.5) - y)
                    if m < 0: v = min(1.0, -m / 0.007)
                # the anvil: out along the wind, thick over the tower and thin at its far end, its ends torn into fibres
                l = x - xt
                if y > 0.5:
                    ext = down if l > 0 else up
                    zw = 0.42 + 0.34 * sm(0.0, 1.2, abs(l))
                    q = math.sqrt((l / ext) ** 2 + (z / zw) ** 2)
                    n1 = fbm(x * 1.9, y * 2.0, z * 2.3, seed + 20, 4) - 0.5
                    fib = fbm(x * 2.4 + 0.3 * n1, y * 9, z * 15, seed + 21, 5)          # (threads along the wind)
                    q += 0.55 * n1 + 0.75 * (fib - 0.5) * sm(0.25, 0.9, q)
                    if q < 1:
                        e = 1 - q
                        roof = top - 0.02 + 0.05 * q * q - 0.05 * sm(0.0, 0.5, abs(l)) + 0.025 * l + 0.014 * (fbm(x * 9, 3.0, z * 9, seed + 22, 4) - 0.5)
                        thick = 0.012 + 0.11 * e ** 0.9 + 0.62 * math.exp(-math.sqrt(l * l + z * z) / 0.17)       # (flared out of the tower)
                        mam = sm(0.12, 0.35, l) * sm(1.0, 0.75, l / ext) * sm(0.04, 0.30, e) * (0.5 + 0.9 * vnoise(x * 2.6, 0.0, z * 2.6, seed + 30))
                        wx, wz = x + 0.05 * (vnoise(x * 7, y * 4, z * 7, seed + 31) - 0.5), z + 0.05 * (vnoise(x * 7 + 5, y * 4, z * 7, seed + 32) - 0.5)
                        foot = roof - thick - mam * (0.085 * pouch(wx * 7.5, wz * 8.5, seed + 33) + 0.022 * pouch(wx * 18, wz * 20, seed + 34))
                        a = sm(0.0, 0.010 + 0.05 * max(0.0, 1 - mam) * max(0.0, 1 - e), y - foot) * sm(0.0, 0.035, roof - y)
                        a *= sm(0.0, 0.42, e) * (0.12 + 0.88 * sm(0.34, 0.66, fib + 0.45 * e))
                        if a * 0.42 > v: v = a * 0.42
                # rain under the base, falling in slanted veils
                if y < 0.13 and v < 0.05:
                    r = sm(0.30, 0.05, abs(x - xt + 0.06 + 0.35 * (0.13 - y))) * sm(0.34, 0.1, abs(z))
                    if r > 0:
                        veil = fbm((x + 0.35 * (0.13 - y)) * 22, y * 1.5, z * 9, seed + 40, 4)
                        v = max(v, 0.018 * r * sm(0.35, 0.65, veil) * sm(-0.01, 0.05, y))
                out[iz, iy, ix] = v
    return out


def tower_balls(rng, places):
    b = []
    for x0, z0, top, r0 in places:
        x, z, y, r = x0, z0, 0.12, r0
        while y + r * 0.7 < top:
            b.append((x, y, z, r)); y += r * 0.55; x += rng.normal(0.004, 0.012); z += rng.normal(0, 0.012)
            r = min(r * rng.uniform(0.93, 1.08), r0 * 1.25)
            for _ in range(2):
                w, u = r * rng.uniform(0.45, 0.7), rng.uniform(0, 2 * math.pi)
                b.append((x + math.cos(u) * r * 0.75, y + rng.uniform(-0.3, 0.3) * r, z + math.sin(u) * r * 0.75, w))
    return b


def grown(b, rng, f, k=0.01, gens=((11, 0.42), (8, 0.42))):
    b = grow(rng, b, gens=gens)
    B = b.copy(); B[:, 1] = b[:, 1] * f['ca'] - b[:, 2] * f['sa']; B[:, 2] = b[:, 1] * f['sa'] + b[:, 2] * f['ca']
    sd = np.full((f['nz'], f['ny'], f['nx']), 9.0, np.float32)
    splat(sd, B.astype(np.float64), f['x0'], f['y0'], f['z0'], f['cell'], k)
    return sd


def storm(name, W, H, a, rng, seed):
    f = frame(W, H, 4.3, -0.14, 0.86, a)
    if name.endswith('0'):
        xt, down, up, top = -0.95, 2.6, 0.62, 1.04
        places = [(-0.95, 0, 1.12, 0.17), (-0.82, 0.05, 0.90, 0.17), (-1.08, -0.10, 0.80, 0.15), (-0.62, -0.10, 0.66, 0.15), (-0.40, 0.03, 0.47, 0.13), (-0.18, -0.06, 0.36, 0.11), (0.05, 0.02, 0.24, 0.08), (-1.27, 0.02, 0.56, 0.13), (-1.47, -0.05, 0.40, 0.11), (-1.66, 0.03, 0.27, 0.085), (-1.84, -0.02, 0.20, 0.065)]
    else:
        xt, down, up, top = 0.25, 1.55, 1.30, 1.0
        places = [(0.25, 0, 1.10, 0.18), (0.08, 0.05, 0.86, 0.17), (0.42, -0.06, 0.80, 0.16), (0.62, 0.0, 0.54, 0.14), (0.84, -0.04, 0.38, 0.11), (1.05, 0.03, 0.25, 0.08), (-0.14, -0.08, 0.62, 0.15), (-0.36, 0.03, 0.72, 0.14), (-0.58, -0.05, 0.44, 0.13), (-0.80, 0.02, 0.50, 0.11), (-1.02, -0.03, 0.30, 0.09), (-1.22, 0.02, 0.21, 0.07)]
    sd = grown(tower_balls(rng, places), rng, f)
    return storm_water(sd, f['x0'], f['y0'], f['z0'], f['cell'], f['ca'], f['sa'], seed, xt, down, up, top), 130.0, f['cell']


# ---- a supercell (one unit 10 km)
@njit(parallel=True, cache=True, fastmath=True)
def mother_water(sd, x0, y0, z0, cell, ca, sa, seed):
    nz, ny, nx = sd.shape
    out = np.zeros((nz, ny, nx), np.float32)
    # how wide the turning cloud is at each height: a wall cloud, saucers over it, a waist, then out again into the anvil as a spinning top
    hs = np.array([0.035, 0.05, 0.10, 0.125, 0.17, 0.25, 0.33, 0.44, 0.56, 0.68, 0.78, 0.88]); rs = np.array([0.07, 0.13, 0.17, 0.32, 0.47, 0.54, 0.50, 0.46, 0.50, 0.60, 0.76, 0.95])
    for iz in prange(nz):
        for iy in range(ny):
            for ix in range(nx):
                x, Y, Z = x0 + ix * cell, y0 + iy * cell, z0 + iz * cell
                y, z = Y * ca + Z * sa, -Y * sa + Z * ca
                if y < -0.01 or y > 1.2: continue
                v = 0.0
                xc = 0.05 * (y - 0.2)                       # (it leans)
                r, th = math.sqrt((x - xc) ** 2 + z * z), math.atan2(z, x - xc)
                if 0.03 < y < 0.88 and r < 1.2:
                    R = np.interp(y, hs, rs)
                    # the plates: ridges that climb as they go round, some deeper than others, silky along the way they turn
                    w = fbm(math.cos(th) * 1.6, y * 3, math.sin(th) * 1.6, seed, 3) - 0.5
                    u = y * 10 + 2.6 * vnoise(y * 5.5, 0.0, 0.0, seed + 2) + 0.5 * th / math.pi + 1.7 * w
                    k = u - math.floor(u); ridge = (k ** 0.6) if k < 0.82 else (1 - k) / 0.18 * 0.82 ** 0.6
                    deep = 0.5 + vnoise(math.floor(u) * 3.7, 0.0, 0.0, seed + 3)
                    silk = fbm(math.cos(th + 9 * w) * 2.2, y * 60, math.sin(th + 9 * w) * 2.2, seed + 4, 4) - 0.5
                    smooth = 1 - 0.55 * sm(0.45, 0.85, y)
                    R *= 1 + smooth * (0.62 * deep * (ridge - 0.55) + 0.10 * ((u * 3.0) % 1.0 - 0.5) + 0.08 * silk) + 0.22 * w
                    m = r - R
                    if y < 0.12: m += 0.05 * (fbm(x * 12, y * 12, z * 12, seed + 6, 4) - 0.5)
                    if m < 0: v = min(1.0, -m / 0.012) * sm(0.03, 0.055, y)
                d = sd[iz, iy, ix]
                if d < 0.13 and y > 0.10:
                    b = billow(x * 7, y * 7, z * 7, seed + 50, 3); c = billow(x * 17, y * 17, z * 17, seed + 53, 4); f = fbm(x * 40, y * 40, z * 40, seed + 55, 4)
                    m = d - 0.10 * (b - 0.45) - 0.05 * (c - 0.4) + 0.014 * (f - 0.5)
                    if m < 0: v = max(v, min(1.0, -m / 0.007))
                # the anvil, wide to both sides
                if y > 0.62:
                    q = math.sqrt((x / 1.45) ** 2 + (z / 0.72) ** 2); n1 = fbm(x * 2.0, y * 2.0, z * 2.4, seed + 20, 4) - 0.5
                    fib = fbm(x * 2.6 + 0.3 * n1, y * 9, z * 15, seed + 21, 5)
                    q += 0.55 * n1 + 0.75 * (fib - 0.5) * sm(0.25, 0.9, q)
                    if q < 1:
                        e = 1 - q; roof = 0.97 + 0.05 * q * q
                        foot = roof - 0.012 - 0.11 * e ** 0.9 - 0.075 * pouch(x * 7.5, z * 8.5, seed + 33) * sm(0.6, 0.9, r) * sm(0.05, 0.3, e)
                        a = sm(0.0, 0.03, y - foot) * sm(0.0, 0.035, roof - y) * sm(0.0, 0.42, e) * (0.12 + 0.88 * sm(0.34, 0.66, fib + 0.45 * e))
                        v = max(v, 0.42 * a)
                # the beaver's tail: a low band of cloud drawn in from the side
                if 0.09 < y < 0.24 and x > 0.2:
                    c = 0.165 + 0.02 * math.sin(x * 5); t = 0.05 * sm(1.35, 0.4, x) * (0.6 + 0.8 * vnoise(x * 6, 0.0, z * 4, seed + 61))
                    q = ((y - c) / (t + 1e-4)) ** 2 + ((z + 0.10 * x) / 0.16) ** 2
                    m = q - 1 + 1.1 * (fbm(x * 7, y * 20, z * 9, seed + 60, 4) - 0.5)
                    if t > 0.002 and m < 0: v = max(v, min(1.0, -m / 0.5) * sm(1.22, 0.75, x + 0.15 * (vnoise(x * 9, y * 14, z * 9, seed + 62) - 0.5)))
                if y < 0.10 and v < 0.05:
                    l = x - 0.75; r2 = sm(0.5, 0.1, abs(l + 0.3 * y)) * sm(0.4, 0.1, abs(z - 0.1))
                    if r2 > 0: v = max(v, 0.009 * r2 * sm(0.32, 0.65, fbm((x + 0.3 * y) * 20, y * 1.5, z * 8, seed + 40, 4)) * sm(-0.01, 0.05, y))
                out[iz, iy, ix] = v
    return out


def mother(name, W, H, a, rng, seed):
    f = frame(W, H, 3.1, -0.13, 0.76, a)
    sd = grown(tower_balls(rng, [(0.05, 0, 1.13, 0.14), (-0.09, 0.05, 1.07, 0.12), (0.19, -0.03, 1.05, 0.11), (-0.70, 0.12, 0.60, 0.14), (-0.88, 0.04, 0.45, 0.12), (-1.04, 0.10, 0.33, 0.10), (-1.19, 0.05, 0.23, 0.07), (-1.32, 0.08, 0.18, 0.055)]), rng, f)
    # (the towers' feet stand in the plates)
    return mother_water(sd, f['x0'], f['y0'], f['z0'], f['cell'], f['ca'], f['sa'], seed), 130.0, f['cell']


# ---- lenses (one unit half the widest)
@njit(parallel=True, cache=True, fastmath=True)
def lens_water(plates, nz, ny, nx, x0, y0, z0, cell, ca, sa, seed):
    out = np.zeros((nz, ny, nx), np.float32)
    for iz in prange(nz):
        for iy in range(ny):
            for ix in range(nx):
                X, Y, Z = x0 + ix * cell, y0 + iy * cell, z0 + iz * cell
                Yw, Zw = Y * ca + Z * sa, -Y * sa + Z * ca
                # (the wind's waves bend the whole pile a little)
                wx = fbm(X * 1.1, Yw * 2.0, Zw * 1.1, seed, 3) - 0.5; wy = fbm(X * 1.3 + 7, Yw * 1.0, Zw * 1.3, seed + 7, 3) - 0.5
                x, y, z = X + 0.10 * wx, Yw + 0.045 * wy, Zw + 0.08 * wy
                v = 0.0
                for p in range(plates.shape[0]):
                    px, py, rx, ry, rz = plates[p]
                    q2 = ((x - px) / rx) ** 2 + (z / rz) ** 2
                    if q2 > 1.35: continue
                    q = math.sqrt(q2)
                    # silk: lines round the lens, and the wind's own threads along its rim
                    line = fbm(q * 9.0, 0.5, math.atan2(z / rz, (x - px) / rx) * 0.7, seed + 11 + p, 3) - 0.5
                    thr = fbm(x * 3.0, y * 40, z * 5.0, seed + 12 + p, 4) - 0.5
                    q += 0.05 * line + 0.05 * thr * sm(0.6, 1.0, q)
                    if q >= 1: continue
                    h = ry * (1 - q * q) ** 0.85
                    hi, lo = py + h * (1 + 0.10 * line), py - 0.42 * h * (1 + 0.25 * line)
                    e = 0.012 + 0.03 * sm(0.7, 1.0, q)
                    a = sm(0.0, e, hi - y) * sm(0.0, e, y - lo) * (0.35 + 0.65 * sm(1.0, 0.72, q))
                    if a > v: v = a
                out[iz, iy, ix] = v
    return out


LENS = {
    'lens0': [(0.00, 0.00, 0.98, 0.075, 0.62), (0.03, 0.125, 0.90, 0.085, 0.58), (0.00, 0.26, 0.74, 0.09, 0.50), (-0.04, 0.395, 0.50, 0.085, 0.36)],
    'lens1': [(0.00, 0.06, 0.98, 0.20, 0.60), (0.07, 0.315, 0.62, 0.055, 0.42), (0.10, 0.405, 0.36, 0.045, 0.26)],
    'lens2': [(-0.30, 0.10, 0.66, 0.115, 0.46), (-0.20, 0.275, 0.52, 0.07, 0.38), (0.46, -0.08, 0.50, 0.085, 0.38), (0.36, 0.39, 0.30, 0.045, 0.22)],
    'lens3': [(0.0, -0.05, 0.66, 0.045, 0.48), (0.02, 0.03, 0.82, 0.05, 0.54), (0.03, 0.115, 0.95, 0.055, 0.58), (0.0, 0.205, 0.88, 0.06, 0.56), (-0.02, 0.30, 0.74, 0.06, 0.50), (-0.02, 0.395, 0.56, 0.06, 0.40), (0.0, 0.485, 0.34, 0.055, 0.26)],
}


def lens(name, W, H, a, rng, seed):
    f = frame(W, H, 2.16, -0.33, 0.72, a)
    return lens_water(np.array(LENS[name], float), f['nz'], H, W, f['x0'], f['y0'], f['z0'], f['cell'], f['ca'], f['sa'], seed), 15.0, f['cell']


# ---- breaking waves: a layer's flat top carried round by a row of whirls (Stuart's cat's eyes), one wave 2 pi long
@njit(parallel=True, cache=True, fastmath=True)
def wave_water(nz, ny, nx, x0, y0, z0, cell, ca, sa, seed, half):
    out = np.zeros((nz, ny, nx), np.float32)
    for iz in prange(nz):
        for iy in range(ny):
            for ix in range(nx):
                X, Y, Z = x0 + ix * cell, y0 + iy * cell, z0 + iz * cell
                y, z = Y * ca + Z * sa, -Y * sa + Z * ca
                if y > 2.2 or y < -4.0: continue
                along = X / half
                age = 3.0 + 3.6 * sm(-0.95, 0.35, along) - 2.4 * sm(0.45, 1.0, along) + 2.4 * (vnoise(X * 0.23, 0.0, z * 0.12, seed) - 0.5)      # (young at one end, breaking in the middle)
                big = 1 + 0.35 * math.cos(0.27 * X + 0.9) + 0.13 * math.cos(0.13 * X + 2)            # (no two as far apart or as high)
                x, yy = X + 1.3 * math.sin(0.27 * X + 0.9) + math.sin(0.13 * X + 2) + 1.2 * (vnoise(z * 0.28, 1.5, 0.0, seed + 1) - 0.5) + 0.14 * z, (y - 0.7 * (vnoise(X * 0.13, 7.5, 0.0, seed + 3) - 0.5)) * big
                eps = 0.62; dt = age / 26; core = math.log(math.cosh(yy) - eps * math.cos(x))
                for n in range(26):
                    den = math.cosh(yy) - eps * math.cos(x); u, w = math.sinh(yy) / den, -eps * math.sin(x) / den
                    xm, ym = x - 0.5 * dt * u, yy - 0.5 * dt * w
                    den = math.cosh(ym) - eps * math.cos(xm); x -= dt * math.sinh(ym) / den; yy -= dt * (-eps * math.sin(xm) / den)
                f = fbm(X * 1.5, y * 2.4, z * 1.5, seed + 5, 5) - 0.5; b = billow(X * 1.1, y * 1.6, z * 1.1, seed + 6, 4) - 0.4
                m = yy + 0.62 * f - 0.30 * b                 # (cloud where the air came from under the layer's top)
                foot = -2.7 - 1.6 * (fbm(X * 0.4, 2.0, z * 0.5, seed + 8, 4) - 0.4) + 1.1 * f - y         # (a bank of cloud under them, torn at its foot)
                m = max(m, foot)
                ends = sm(1.0, 0.72, abs(along) + 0.25 * (fbm(X * 0.4, y * 0.8, z * 0.5, seed + 9, 3) - 0.5)) * sm(3.4, 2.2, abs(z) + 1.5 * f)
                if ends <= 0: continue
                # (in the eye of a wave the turns are mixed into one another: a milky knot, not a clean spiral)
                milk = 0.55 * sm(0.05, -0.60, core) * sm(0.28, 0.62, fbm(X * 1.9, y * 2.2, z * 1.9, seed + 11, 5))
                if m >= 0 and milk <= 0: continue
                w = min(1.0, max(0.0, -m) / (0.14 + 0.6 * sm(-1.4, -3.0, y))) * (0.65 + 0.35 * sm(-3.0, -0.6, y))
                out[iz, iy, ix] = max(w, milk) * ends
    return out


def wave(name, W, H, a, rng, seed):
    wide = 2 * math.pi * 5.6
    f = frame(W, H, wide, -4.7, 3.4, a)
    return wave_water(f['nz'], H, W, f['x0'], f['y0'], f['z0'], f['cell'], f['ca'], f['sa'], seed, wide / 2), 2.6, f['cell']


# ---- a roll, turning about its own length (one unit its thickness)
@njit(parallel=True, cache=True, fastmath=True)
def roll_water(nz, ny, nx, x0, y0, z0, cell, ca, sa, seed, half):
    out = np.zeros((nz, ny, nx), np.float32)
    for iz in prange(nz):
        for iy in range(ny):
            for ix in range(nx):
                X, Y, Z = x0 + ix * cell, y0 + iy * cell, z0 + iz * cell
                y, z = Y * ca + Z * sa, -Y * sa + Z * ca
                s = X / half
                cy, cz = 0.02 + 0.10 * math.sin(X * 0.9 + 1) + 0.05 * math.sin(X * 2.3), 0.35 * s * s
                dy, dz = (y - cy) / 0.80, z - cz
                r = math.sqrt(dy * dy + dz * dz)
                if r > 0.75: continue
                th = math.atan2(dy, dz)
                # (ridges wound round it, smooth in front and torn at its foot and behind)
                rid = fbm(X * 1.7 + 0.9 * th, math.cos(th) * 1.2, math.sin(th) * 1.2, seed, 4) - 0.5
                rid = 0.75 * rid + 0.10 * math.sin(4 * th + 0.9 * X + 7 * rid) + 0.07 * math.sin(9 * th - 1.3 * X + 11 * rid)
                fine = fbm(X * 6 + 2.0 * th, y * 9, z * 9, seed + 4, 4) - 0.5
                torn = sm(0.1, -0.35, dy) + 0.6 * sm(0.0, 0.4, dz)
                R = 0.41 * (1 - 0.35 * s * s) * (1 + 0.95 * rid) + 0.09 * fine + 0.34 * torn * (fbm(X * 3, y * 4, z * 4, seed + 8, 4) - 0.55)
                end = abs(s) + 0.45 * (fbm(X * 1.3, y * 2.5, z * 2.0, seed + 9, 4) - 0.5); R *= 0.55 + 0.45 * sm(1.0, 0.55, end)
                m = r - R
                if m < 0: out[iz, iy, ix] = min(1.0, -m / 0.06) * sm(0.98, 0.62, end)
    return out


def roll(name, W, H, a, rng, seed):
    f = frame(W, H, 9.6, -0.58, 0.95, a)
    return roll_water(f['nz'], H, W, f['x0'], f['y0'], f['z0'], f['cell'], f['ca'], f['sa'], seed, 4.75), 22.0, f['cell']


# ---- small heads with their snow falling out of them (one unit half the picture)
@njit(cache=True, fastmath=True)
def threads(out, lines, x0, y0, z0, cell):
    """Soft threads: each (x, y, z, how far it falls, how far it is drawn aside, its width at the head and the end, how thick)."""
    nz, ny, nx = out.shape
    for x, y, z, fall, aside, w0, w1, d, bend in lines:
        n = int(fall / cell * 1.1) + 1
        for i in range(n):
            t = i / n
            # (snow falls straight at first and hangs back as the wind lessens under it)
            px, py, pz = x - aside * t ** bend, y - fall * t, z
            w = w0 + (w1 - w0) * t; a = d * min(1.0, t * 9 + 0.35) * (1 - t) ** 1.25
            r = int(2.2 * w / cell) + 1
            cx, cy, cz = (px - x0) / cell, (py - y0) / cell, (pz - z0) / cell
            iy = int(cy)
            if iy < 0 or iy >= ny: continue
            for iz in range(max(0, int(cz) - r), min(nz, int(cz) + r + 1)):
                for ix in range(max(0, int(cx) - r), min(nx, int(cx) + r + 1)):
                    q = ((ix - cx) ** 2 + (iz - cz) ** 2) * (cell / w) ** 2
                    if q < 5: out[iz, iy, ix] += a * math.exp(-q)


@njit(parallel=True, cache=True, fastmath=True)
def head_water(sd, x0, y0, z0, cell, seed):
    nz, ny, nx = sd.shape
    out = np.zeros((nz, ny, nx), np.float32)
    for iz in prange(nz):
        for iy in range(ny):
            for ix in range(nx):
                d = sd[iz, iy, ix]
                if d > 0.06: continue
                x, y, z = x0 + ix * cell, y0 + iy * cell, z0 + iz * cell
                b = billow(x * 16, y * 16, z * 16, seed, 4); f = fbm(x * 30, y * 30, z * 30, seed + 5, 4)
                m = d - 0.05 * (b - 0.4) + 0.05 * (f - 0.5)
                if m < 0: out[iz, iy, ix] = min(1.0, -m / 0.022) * 0.8
    return out


def jelly(name, W, H, a, rng, seed):
    f = frame(W, H, 2.0, -1.0, 0.42, a)
    heads = [(0.46, 0.58, 0.0, 0.21, 1.35), (-0.08, 0.72, 0.1, 0.13, 1.0)] if name.endswith('0') else [(0.34, 0.60, 0.0, 0.26, 1.45)]
    b, lines = [], []
    for x, y, z, r, fall in heads:
        for _ in range(16):
            b.append((x + rng.normal(0, r * 0.75), y + abs(rng.normal(0, r * 0.26)), z + rng.normal(0, r * 0.45), r * rng.uniform(0.18, 0.44)))
        lean = 0.72 * fall
        for i in range(90):
            u, w = rng.normal(0, r * 0.80), rng.normal(0, r * 0.4)
            near = math.exp(-0.5 * (u / r) ** 2)
            lines.append((x + u, y + r * rng.uniform(-0.1, 0.25), z + w, fall * near * rng.uniform(0.5, 1.0), lean * near * rng.uniform(0.85, 1.15), rng.uniform(0.006, 0.014), rng.uniform(0.014, 0.034), rng.uniform(0.08, 0.30), rng.uniform(1.7, 2.1)))
    sd = grown(b, rng, f, gens=((9, 0.45), (7, 0.42)))
    v = head_water(sd, f['x0'], f['y0'], f['z0'], f['cell'], seed)
    t = np.zeros_like(v); threads(t, np.array(lines), f['x0'], f['y0'], f['z0'], f['cell'])
    return np.minimum(1, np.maximum(v, np.minimum(t, 0.5))), 46.0, f['cell']


# ---- mares' tails: threads of ice, laid out flat
@njit(cache=True, fastmath=True)
def strokes(out, lines):
    """Threads as rows of soft dots: x, y, how far back and up the hook goes, how far the tail, its fall, its width, how much."""
    ny, nx = out.shape
    for x, y, hx, hy, tail, fall, w0, w1, a, wob, ph in lines:
        n = int(tail + abs(hx) + abs(hy)) * 2
        for i in range(n):
            t = i / n
            # (the hook: a turn up into the head; the tail: long and nearly level, falling ever less)
            if t < 0.16:
                k = 1 - t / 0.16; px, py = x + hx * k * k, y - hy * (1 - (1 - k) ** 2)
            else:
                k = (t - 0.16) / 0.84; px, py = x - tail * k, y + fall * (1 - (1 - k) ** 2.2) + wob * math.sin(ph + 5 * k)
            w = w0 + (w1 - w0) * t; d = a * min(1.0, t * 14 + 0.2) * (1 - t) ** 1.15
            r = int(2.2 * w) + 1
            for j in range(max(0, int(py) - r), min(ny, int(py) + r + 1)):
                for q in range(max(0, int(px) - r), min(nx, int(px) + r + 1)):
                    out[j, q] += d / w * math.exp(-((q - px) ** 2 + (j - py) ** 2) / (w * w))


def noise2(H, W, fx, fy, seed, oct=5):
    return plane(H, W, fx, fy, seed, oct)


@njit(parallel=True, cache=True, fastmath=True)
def plane(H, W, fx, fy, seed, oct):
    out = np.zeros((H, W), np.float32)
    for j in prange(H):
        for i in range(W): out[j, i] = fbm(i * fx, j * fy, 0.5, seed, oct)
    return out


def flat(A, own):
    """A thin cloud's six lights: the same all over, but for a breath of its own, and bright with the sun behind it."""
    im = np.zeros((*A.shape, 6), np.float32)
    for l, k in enumerate((0.62, 0.62, 0.74, 0.4, 0.60, 2.0)): im[..., l] = k * own * A
    return im


def mares(name, W, H, rng, seed, k):
    """k: how many pixels of the drawing a pixel here is (a draft's is two)."""
    A = np.zeros((H, W), np.float32); lines = []
    bands = [(0.50, 11, 1.0), (0.80, 7, 0.7)] if name.endswith('0') else [(0.52, 8, 1.2), (0.78, 6, 0.9)]
    for at, n, big in bands:
        for i in range(n):
            x = W * (0.30 + 0.66 * (i + rng.uniform(0.1, 0.9)) / n); y = H * at - 0.30 * H * (x / W - 0.5) * (1 if name.endswith('0') else 0.4) + rng.normal(0, H * 0.05)
            s = big * rng.uniform(0.55, 1.15) * H
            hx, hy, tail, fall = rng.uniform(0.10, 0.22) * s, rng.uniform(0.16, 0.34) * s, rng.uniform(0.7, 1.5) * s, rng.uniform(0.08, 0.24) * s
            strength = rng.uniform(0.5, 1.0)
            for _ in range(70):
                u = abs(rng.normal(0, 1)) * 0.10 * s; f = rng.uniform(0.7, 1.1)
                lines.append((x + rng.normal(0, 0.028 * s) + 0.4 * u, y - u * 0.9 + rng.normal(0, 0.012 * s), hx * f, hy * f * rng.uniform(0.75, 1.1), tail * rng.uniform(0.35, 1.05), fall * rng.uniform(0.7, 1.25) + 0.5 * u, rng.uniform(0.7, 1.3) / k, rng.uniform(1.6, 4.5) / k, 0.085 * strength * rng.uniform(0.3, 1.2) / k ** 0.5, rng.normal(0, 0.008 * s), rng.uniform(0, 6.3)))
    strokes(A, np.array(lines))
    n = noise2(H, W, 0.010 * k, 0.026 * k, seed); f = noise2(H, W, 0.05 * k, 0.16 * k, seed + 7)
    veil = gaussian_filter(A, 9 / k) * 0.6                     # (the haze of ice the threads hang in)
    A = (A * (0.5 + 1.0 * f) + veil * 0.55) * np.clip(0.35 + 1.5 * (n - 0.22), 0.25, 1.4)
    A = 1 - np.exp(-1.35 * A)
    return flat(A * border(H, W, 0.10), 0.86 + 0.28 * f), A * border(H, W, 0.10)


def border(H, W, k):
    yy, xx = np.mgrid[0:H, 0:W]
    e = np.minimum(np.minimum(xx, W - 1 - xx) / (H * 1.2), np.minimum(yy, H - 1 - yy) / (H * k)).clip(0, 1)
    return (e * e * (3 - 2 * e)).astype(np.float32)


def nacre(name, W, H, rng, seed, k):
    """Lens over lens with fine waves across them; how thick it is goes smoothly, as its colours go by that."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); u, v = x / W * 2 - 1, y / H * 2 - 1
    n = noise2(H, W, 0.006 * k, 0.012 * k, seed, 3) - 0.5; m = noise2(H, W, 0.012 * k, 0.05 * k, seed + 5, 3) - 0.5
    T = np.zeros((H, W), np.float32)
    for cx, cy, rx, ry, t in ((-0.40, 0.10, 0.50, 0.42, 1.0), (0.22, -0.18, 0.62, 0.40, 0.9), (0.62, 0.26, 0.34, 0.30, 0.8), (-0.72, -0.30, 0.24, 0.22, 0.6)):
        q = ((u - cx + 0.10 * n) / rx) ** 2 + ((v - cy + 0.45 * n + 0.10 * np.sin(6 * u)) / ry) ** 2
        T += t * np.clip(1 - q, 0, 1) ** 0.8
    ph = (u * 58 + 30 * n + 9 * v + 6 * m)
    T *= 0.80 + 0.20 * np.sin(ph) * np.clip(0.5 + 2.5 * m, 0, 1)
    T = gaussian_filter(T, 1.2 / k)
    A = (1 - np.exp(-1.25 * T)) * border(H, W, 0.14)
    return flat(A, np.ones_like(A)), A


def make(name, c, draft=False, spp=None):
    t0 = time.time()
    x, y, W, H = c['at']
    if draft: W, H = W // 2, H // 2
    rng = np.random.default_rng(zlib.crc32(name.encode())); seed = int(rng.integers(1, 9999))
    kind = name[:-1]
    if kind in ('mares', 'nacre'):
        im, A = globals()[kind](name, W, H, rng, seed, 2 if draft else 1)
        print(f'{name}: {time.time() - t0:.0f} s', flush=True)
        return im, A
    rho, unit, cell = globals()[kind](name, W, H, math.radians(c['up']), rng, seed)
    yy, xx = np.mgrid[0:H, 0:W]
    rho *= np.clip(np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)) / (H * 0.05), 0, 1).astype(np.float32)[None]
    t1 = time.time(); sig = unit * cell
    h = rho[: rho.shape[0] // 2 * 2, : H // 2 * 2, : W // 2 * 2]
    h = (h[::2] + h[1::2]) / 2; h = (h[:, ::2] + h[:, 1::2]) / 2; h = (h[..., ::2] + h[..., 1::2]) / 2
    T, Q = lights(h, sig * 2, G)
    im = trace(rho, T, Q, sig, G, H, W, 1.0, spp or (28 if draft else 110), 150, DIRS)
    A = 1 - np.exp(-sig * rho.sum(0))
    for l in range(6): im[..., l] = calm(im[..., l], A, (0.8 if draft else 1.0) * (1.8 if kind in ('lens', 'wave', 'jelly') else 1.0))      # (the smooth ones have no grain at all)
    print(f'{name}: {W}x{H}x{rho.shape[0]}, shape {t1 - t0:.0f} s, light {time.time() - t1:.0f} s, a cell {sig:.2f}', flush=True)
    return im[::-1], A[::-1]


KEEP = '/tmp/sky/parts'


def pack(out):
    """All of them in six pictures as clouds.py's `pack` has it; the lowest eighth is the torn scraps of clouds.bin."""
    six = np.zeros((S, S, 6), np.float32); cov = np.zeros((S, S), np.float32)
    cells = {**CELLS, **{n: c for n, c in LOW_CELLS.items() if n.startswith('shred')}}
    for n, c in cells.items():
        x, y, w, h = c['at']; f = np.load(f'{KEEP}/{n}.npz')
        im, A = f['im'].astype(np.float32), f['A'].astype(np.float32)
        g = np.zeros_like(im)
        k0, k1 = np.clip((A - 0.45) / 0.4, 0, 1), np.clip(gaussian_filter(A, 2.5) * 6, 0, 1)
        nA, wA = np.maximum(gaussian_filter(A, 2.2), 1e-4), np.maximum(gaussian_filter(A, 10), 1e-4)
        for l in range(6):
            near, wide = gaussian_filter(im[..., l], 2.2) / nA, gaussian_filter(im[..., l], 10) / wA
            g[..., l] = im[..., l] / np.maximum(A, 0.4) * k0 + (near * k1 + wide * (1 - k1)) * (1 - k0)
        six[y:y + h, x:x + w], cov[y:y + h, x:x + w] = g, A
    way = ['right', 'left', 'above', 'below', 'eye', 'behind']
    pics = {'cover': cov, **{k: np.sqrt(np.clip(six[..., way.index(k)] / m, 0, 1)) for k, m in MOST.items()}}
    write(f'{out}/great', pics, [('A', 'cover', 'above'), ('B', 'right', 'left'), ('C', 'eye', 'behind')],
          {'most': MOST, 'cells': {n: list(c['at']) for n, c in CELLS.items()}, 'size': S})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--draft', action='store_true'); ap.add_argument('--only', default=''); ap.add_argument('--sheet', default='')
    ap.add_argument('--out', default=os.path.join(ROOT, 'public/data/sky')); ap.add_argument('--pack', action='store_true', help='only pack what was traced before')
    a = ap.parse_args()
    if a.pack: pack(a.out); return
    names = [n for n in CELLS if not a.only or any(n.startswith(o) for o in a.only.split(','))]
    k = 2 if a.draft else 1; os.makedirs(KEEP, exist_ok=True)
    six = np.zeros((S // k, S // k, 6), np.float32); cov = np.zeros((S // k, S // k), np.float32)
    for n in names:
        x, y, w, h = [v // k for v in CELLS[n]['at']]
        im, A = make(n, CELLS[n], a.draft)
        np.savez_compressed(f'{KEEP}/{n}{"-d" if a.draft else ""}.npz', im=im.astype(np.float16), A=A.astype(np.float16))
        six[y:y + h, x:x + w], cov[y:y + h, x:x + w] = im, A
    if a.sheet:
        ys = [CELLS[n]['at'][1] // k for n in names]; ye = [(CELLS[n]['at'][1] + CELLS[n]['at'][3]) // k for n in names]; q = slice(min(ys), max(ye))
        pics = [lit(six[q], cov[q], *v) for v in (((0.75, 0.35, 0.55), (1.5, 1.05, 0.72), (0.22, 0.26, 0.42), (0.16, 0.11, 0.10), (0.20, 0.24, 0.48)),
                                                  ((-0.45, 0.35, -0.8), (1.5, 1.05, 0.68), (0.24, 0.26, 0.42), (0.16, 0.11, 0.10), (0.42, 0.36, 0.46)))]
        Image.fromarray((np.concatenate(pics, 0) * 255).astype(np.uint8)).save(a.sheet)
    if not a.draft and all(os.path.exists(f'{KEEP}/{n}.npz') for n in CELLS): pack(a.out)


if __name__ == '__main__': main()
