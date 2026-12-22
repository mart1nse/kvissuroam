"""The kit the Pärnu preview's Blender bakes are made with (Martin, 22 Dec 2026: "start pärnu blender realism revamp
aswell ... real color, texture, 3d depth ... use blender in all steps if possible and makes sense").

A page of units (a 2 m piece of a barrier, a tyre stack, a garage door, a hut) shares ONE picture. Every face of a unit
has its own place in that picture at a true size in metres, painted here in numpy from the face's own points (concrete
with its pores and streaks, steel with its spangle and rust, rubber, wood, cloth: `PAINT` below), and Blender's Cycles
bakes the contact shade of the same faces over it (ambient occlusion, what stands beside a unit throwing its shade too).
So the game draws each kind with one plain material and no grain, and a repeated unit costs a matrix.

    from kit import Unit, bake_page
    u = Unit('belt-a'); u.box('steel', ...); u.grid('rubber', points, colour, out=(0, 0, 1))
    bake_page('audru', [u, ...], size=2048)

A unit's frame is the game's: x along (u), y up from the ground, z across, +z its front. Writes
public/data/prn/bake/<page>.bin (a JSON head and every unit's corners and triangles), <page>.png's KTX2 at full size (a
computer's) and half size (a phone's), the half size as a JPG for a card that takes no KTX2, and <page>-m.ktx2, how rough
and how metal each place is (a computer's glass, steel and paint give the sky back each its own way). Seeded: the same input
gives the same files. Needs bpy 5.3 (`pip install bpy==5.3.1` in a Python 3.13 venv), numpy, pillow, and basisu (see
tools/bake/ortho-ktx2.mjs) at $BASISU.
"""
import hashlib
import json
import math
import os
import struct
import subprocess
import sys

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
OUT = os.path.join(ROOT, 'public', 'data', 'prn', 'bake')
PAD = 3                         # pixels of a face's own edge colour round it (a mipmap or two without its neighbours)


# ---------------------------------------------------------------- noise
def _lat(ix, iy, seed):
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + seed * 974634777) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    h = h ^ (h >> 16)
    return (h & 0xffffff) / 16777216.0


def vn(x, y, seed=0, px=None):
    """Value noise, 0..1, a cell a unit; px: its period along x (whole cells), so a run's pieces meet."""
    x0, y0 = np.floor(x), np.floor(y)
    fx, fy = x - x0, y - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    x1 = x0 + 1
    if px: x0, x1 = np.mod(x0, px), np.mod(x1, px)
    a, b, c, d = _lat(x0, y0, seed), _lat(x1, y0, seed), _lat(x0, y0 + 1, seed), _lat(x1, y0 + 1, seed)
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(x, y, seed=0, n=4, px=None):
    t, w, s = 0.0, 0.5, 0.0
    for k in range(n):
        t = t + vn(x * 2 ** k, y * 2 ** k, seed + k * 31, px * 2 ** k if px else None) * w; s += w; w *= 0.5
    return t / s


def cells(x, y, seed=0):
    """Worley: (distance to the nearest point, that point's own number 0..1)."""
    x0, y0 = np.floor(x), np.floor(y)
    best = np.full(np.shape(x), 9.0); idn = np.zeros(np.shape(x))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            cx, cy = x0 + dx, y0 + dy
            px, py = cx + _lat(cx, cy, seed), cy + _lat(cx, cy, seed + 7)
            d = np.hypot(px - x, py - y); near = d < best
            best = np.where(near, d, best); idn = np.where(near, _lat(cx, cy, seed + 13), idn)
    return best, idn


def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def rgb(h): return np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255], float) / 255
def mix(a, b, k): return a + (b - a) * (k[..., None] if np.ndim(k) else k)


# ---------------------------------------------------------------- the paints: f(face) -> colour (sRGB 0..1), height (m)
# a face hands over: X, Y, Z (its points), S, T (metres along and across it), base (its colour), seed, o (its options)
class Face: pass


def _top(f, d=0.5):
    """0..1 how near under the unit's top edge (o['top'], m)."""
    return sm(d, 0, f.o.get('top', 1.0) - f.Y)


def _bolts(f, c, h, rust=0.5):
    """Bolt heads at o['bolts'] [(x, y, r), ...], each with a washer's ring, a lit upper rim, and rust run down from it."""
    for x, y, r in f.o.get('bolts', ()):
        dx, dy = f.X - x, f.Y - y
        d = np.hypot(dx, dy)
        run = np.exp(-(dx / (r * 0.8)) ** 2) * sm(0.0, -r, dy) * sm(-r * 13, -r * 1.5, dy) * (0.6 + 0.4 * vn(f.X * 90, f.Y * 9, f.seed))
        c = mix(c, rgb(0x7a4c38), np.clip(run * rust, 0, 1))
        c = mix(c, c * 0.45, sm(r * 1.7, r * 1.15, d) * 0.8)
        c = mix(c, mix(rgb(0x8b8886), rgb(0x6f5145), min(1, rust)) * (1.0 + 0.35 * np.clip(dy / r, -1, 1))[..., None], sm(r * 1.05, r * 0.9, d))
        h = h + 0.008 * sm(r * 1.1, r * 0.7, d)
    return c, h


def _mud(f, c, k=0.7, high=0.32, col=0x6f6458):
    """The foot's dirt: thrown up from the ground, thinning upwards, in splashes."""
    e = high * (0.45 + 1.1 * fbm(f.X * 3 + 11, f.Z * 3, f.seed + 5, 3, f.o.get('per3')))
    m = sm(e, 0.0, f.Y) * k
    sp = sm(0.62, 0.8, vn(f.X * 38, f.Y * 38 + f.Z * 38, f.seed + 9)) * sm(high * 2.4, 0.0, f.Y) * 0.5
    return mix(c, rgb(col) * (0.9 + 0.25 * vn(f.X * 60, f.Y * 60, f.seed + 3))[..., None], np.clip(m + sp * k, 0, 1))


def concrete(f):
    X, Y, sd = f.X + f.Z * 0.37, f.Y + f.Z * 0.61, f.seed
    per = f.o.get('per')
    c = np.broadcast_to(f.base, X.shape + (3,)).copy()
    big = fbm(X * 1.5, Y * 2.1, sd, 4, per and int(per * 1.5)) - 0.5
    c *= (1 + 0.30 * big + 0.07 * (fbm(X * 40, Y * 40, sd + 2, 2) - 0.5))[..., None]
    c = mix(c, c * rgb(0xf1e4d2) * 1.04, sm(0.45, 0.7, fbm(X * 0.9 + 3, Y * 1.3, sd + 21, 3)) * 0.6)      # a warmer pour
    d, n = cells(X * 21, Y * 21, sd)                                                                         # pores
    pore = sm(0.10 + 0.16 * n, 0.03, d) * (n > 0.55)
    c = mix(c, c * 0.62, pore * 0.8); h = -0.004 * pore
    st = sm(0.52, 0.85, vn(X * 26, Y * 0.7, sd + 4)) * _top(f, 0.9) * (0.4 + 0.6 * vn(X * 3, Y * 0, sd + 6))      # rain's streaks
    c = mix(c, c * rgb(0xb9b4ae), st * 0.75)
    paint = f.o.get('paint')
    if paint:
        p = rgb(paint) * (1 + 0.05 * (fbm(X * 7, Y * 30, sd + 12, 3) - 0.5))[..., None]
        bare = sm(0.70, 0.74, fbm(X * 15, Y * 17, sd + 14, 5) + 0.17 * sm(0.20, 0.06, Y) + 0.14 * sm(0.035, 0.0, f.o.get('top', 1.0) - Y) + 0.10 * (fbm(X * 1.3, Y * 2, sd + 15, 2) - 0.5))
        c = mix(mix(p, p * rgb(0xc3bdb4), st * 0.8), c * 0.92, bare); h = h * bare + 0.0015 * (1 - bare)
    for x in f.o.get('joints', ()):                                                                          # panels' joints
        j = sm(0.012, 0.004, np.abs(f.X - x)); c = mix(c, c * 0.38, j); h = h - 0.012 * j
        c = mix(c, c * 0.8, sm(0.07, 0.0, np.abs(f.X - x)) * (0.35 + 0.5 * vn(X * 30, Y * 5, sd + 8)) * 0.6)
    for y, x0, x1, k in f.o.get('scuffs', ()):                                                               # rubber left by a car
        w = 0.012 + 0.035 * vn(X * 4, X * 0, sd + int(y * 1000)); yy = y + 0.04 * (vn(X * 1.7, X * 0 + y * 9, sd + 3) - 0.5)
        m = sm(w, w * 0.2, np.abs(Y - yy)) * sm(x0, x0 + 0.2, f.X) * sm(x1, x1 - 0.35, f.X) * sm(0.3, 0.6, vn(X * 14, Y * 90, sd + 17))
        c = mix(c, rgb(0x3d3a3b), m * k)
    c = _mud(f, c, f.o.get('mud', 0.55), 0.22)
    green = sm(0.5, 0.75, fbm(X * 4, Y * 7, sd + 31, 3)) * sm(0.30, 0.02, Y) * f.o.get('moss', 0.35)
    c = mix(c, rgb(0x6d7355), green)
    return _bolts(f, c, h)


def steel(f):
    X, Y, sd = f.X, f.Y + f.Z * 0.7, f.seed
    d, n = cells(X * 34, Y * 34, sd)                                                                         # the zinc's spangle
    c = f.base * (1 + 0.09 * (n - 0.5) + 0.12 * (fbm(X * 2, Y * 5, sd + 1, 3, f.o.get('per') and int(f.o['per'] * 2)) - 0.5))[..., None]
    w = sm(0.5, 0.8, vn(X * 32, Y * 1.1, sd + 2)) * 0.35
    c = mix(c, c * rgb(0xcfc7bd), w)
    white = sm(0.62, 0.8, fbm(X * 6, Y * 9, sd + 5, 4)) * 0.4                                                # white rust
    c = mix(c, rgb(0xd5d6d6), white)
    r = sm(0.66, 0.8, fbm(X * 9, Y * 11, sd + 8, 4)) * f.o.get('rust', 0.25)
    c = mix(c, rgb(0x8a5a40), r)
    c = _mud(f, c, f.o.get('mud', 0.35), 0.35)
    return _bolts(f, c, np.zeros(X.shape), f.o.get('boltrust', 0.45))


def rubber(f):
    """Conveyor belt: faded black in long strips, scuffed along, dust lying on it, bolts through it."""
    X, Y, sd = f.X, f.Y + f.Z * 0.5, f.seed
    per = f.o.get('per', 2.0)
    c = np.broadcast_to(f.base, X.shape + (3,)).copy()
    row = np.zeros(X.shape)
    for k, y in enumerate(f.o.get('rows', ())): row = np.where(f.Y >= y, k + 1, row)
    c *= (0.86 + 0.28 * _lat(row, row * 0 + 3, f.o.get('rowseed', 1)))[..., None]                            # each strip its own shade, the same all along
    c *= (1 + 0.26 * (fbm(X * 1.5, f.Y * 5 + row * 7, 5, 4, int(per * 1.5)) - 0.5))[..., None]
    sc = sm(0.70, 0.95, vn(X * 2.5, f.Y * 150 + row * 13, sd + 2, int(per * 2.5))) * (0.35 + 0.65 * vn(X * 5, f.Y * 4, sd + 3))       # scuffs along it
    c = mix(c, c * 1.55 + 0.03, sc * 0.55)
    fine = vn(X * 160, f.Y * 160, sd + 6); c *= (0.96 + 0.08 * fine)[..., None]
    dust = sm(0.42, 0.8, fbm(X * 3, f.Y * 4, sd + 10, 4)) * 0.30
    c = mix(c, rgb(0x8f877e), dust)
    wt = sm(0.55, 0.9, vn(X * 30, f.Y * 0.8, sd + 4)) * _top(f, 1.0) * 0.3
    c = mix(c, c * 0.72, wt)
    c = _mud(f, c, f.o.get('mud', 0.5), 0.17, 0x7a6c5c)
    return _bolts(f, c, np.zeros(X.shape), 0.8)


def tyre(f):
    """A stack's side: S round it, Y up it; o['h'] a tyre's height, o['n'] how many. Each its own pattern of tread."""
    sd, H = f.seed, f.o['h']
    k = np.clip(np.floor(f.Y / H), 0, f.o['n'] - 1); y = f.Y / H - k                                         # which tyre, 0..1 up it
    kind = _lat(k, k * 0 + 2, sd); worn = _lat(k, k * 0 + 5, sd)
    c = np.broadcast_to(f.base, f.X.shape + (3,)) * (0.8 + 0.55 * worn)[..., None]
    tread = sm(0.17, 0.21, y) * sm(0.83, 0.79, y)
    ribs = np.minimum(np.abs(y - 0.36), np.abs(y - 0.64)); mid = np.abs(y - 0.5)
    g = np.maximum(sm(0.035, 0.018, ribs), np.where(kind > 0.5, sm(0.03, 0.015, mid), 0))                    # grooves round it
    pitch = 0.045 + 0.02 * kind; lean = np.where(kind > 0.66, 0.9, np.where(kind > 0.33, 0.0, -0.6))
    s = (f.S + lean * np.abs(y - 0.5) * 0.12) / pitch; s = np.abs(s - np.floor(s) - 0.5)
    lug = np.where((y < 0.36) | (y > 0.64), sm(0.40, 0.46, s), sm(0.43, 0.47, s) * (kind > 0.4))            # blocks across it
    g = np.maximum(g, lug) * tread * (1 - 0.75 * sm(0.55, 0.95, worn))
    c = mix(c, c * 0.42, g); h = -0.008 * g
    side = 1 - tread
    ring = sm(0.02, 0.0, np.abs(np.minimum(y, 1 - y) - 0.115)); c = mix(c, c * 1.35, ring * side * 0.6)
    word = side * sm(0.045, 0.02, np.abs(np.minimum(y, 1 - y) - 0.07)) * (vn(f.S * 55, k * 7, sd + 4) > 0.55) * (vn(f.S * 2.2, k * 3, sd + 6) > 0.58)
    c = mix(c, c * 1.5, word * 0.5)
    dust = sm(0.4, 0.8, fbm(f.X * 5 + f.Z * 4, f.Y * 9, sd + 3, 4)) * 0.38 + 0.25 * side
    c = mix(c, rgb(0x8a8079), dust * 0.7)
    c *= (0.95 + 0.1 * vn(f.S * 120, f.Y * 120, sd + 8))[..., None]
    if f.o.get('band') is not None:                                                                          # painted stacks: the colour worn off the treads
        p = rgb(f.o['band']); keep = sm(0.32, 0.5, fbm(f.S * 7, f.Y * 9, sd + 12, 4) + 0.18 * (1 - g))
        c = mix(c, p * (0.9 + 0.12 * vn(f.S * 30, f.Y * 30, sd + 2))[..., None] * (1 - 0.45 * g)[..., None], keep * 0.95)
    return _mud(f, c, 0.6, 0.28), h


def painted(f):
    """Painted steel or sheet: an even coat, rain's dirt under its top, chips to the metal with a rusty rim."""
    X, Y, sd = f.X + f.Z, f.Y + f.Z * 0.3, f.seed
    c = f.base * (1 + 0.10 * (fbm(X * 1.4, Y * 1.9, sd, 3) - 0.5) + 0.03 * (vn(X * 60, Y * 60, sd + 1) - 0.5))[..., None]
    st = sm(0.5, 0.9, vn(X * 22, Y * 0.6, sd + 2)) * (0.35 + 0.65 * _top(f, 1.2))
    c = mix(c, c * rgb(0xb8b0a6), st * f.o.get('dirt', 0.38))
    n = fbm(X * 26, Y * 26, sd + 5, 4) + 0.12 * (fbm(X * 2, Y * 2, sd + 6, 2) - 0.5); th = f.o.get('chips', 0.76)
    c = mix(c, rgb(0x7d4f3b), sm(th - 0.03, th, n) * 0.8); c = mix(c, rgb(0x8f8d8c), sm(th, th + 0.03, n) * 0.8)
    c = _mud(f, c, f.o.get('mud', 0.4), 0.35)
    return _bolts(f, c, np.zeros(X.shape), 0.5)


def wood(f):
    """Boards: o['along'] 's' or 't' the way of the grain, o['w'] a board's width; greyed, knots, gaps between boards."""
    a, b = (f.S, f.T) if f.o.get('along', 's') == 's' else (f.T, f.S)
    w, sd = f.o.get('w', 0.14), f.seed
    k = np.floor(b / w); y = b / w - k
    tone = _lat(k, k * 0, sd)
    c = np.broadcast_to(f.base, a.shape + (3,)) * (0.86 + 0.28 * tone)[..., None]
    wob = fbm(a * 1.6 + k * 9, b * 3, sd + 2, 3) * 0.5
    g = 0.5 + 0.5 * np.sin((y * 5 + wob * 7 + tone * 9) * 6.283)
    c *= (0.90 + 0.13 * g + 0.07 * (vn(a * 9, b * 260, sd + 3) - 0.5))[..., None]
    kx = a * 0.9 + k * 3.7; kd = np.hypot((kx - np.floor(kx) - 0.5) / 0.9, (y - 0.3 - 0.4 * _lat(np.floor(kx), k, sd + 4)) * w)
    kn = sm(0.020, 0.012, kd) * (_lat(np.floor(kx), k, sd + 5) > 0.45); c = mix(c, c * 0.5, kn * 0.8)
    c = mix(c, rgb(0xa39c95) * (0.9 + 0.2 * g)[..., None], sm(0.35, 0.75, fbm(a * 2, b * 4, sd + 9, 3)) * f.o.get('grey', 0.35))
    e = np.minimum(y, 1 - y) * w; gap = sm(0.006, 0.002, e); c = mix(c, c * 0.28, gap)
    c = _mud(f, c, f.o.get('mud', 0.35), 0.3)
    return _bolts(f, c, -0.008 * gap, 0.6)


def cloth(f):
    X, Y, sd = f.X, f.Y, f.seed
    fold = np.sin((f.S * 9 + 1.6 * vn(f.S * 2, Y * 0.8, sd)) * 1.0 + Y * 1.3)
    c = f.base * (1 + 0.05 * fold + 0.05 * (fbm(f.S * 2.4, Y * 1.1, sd + 1, 3) - 0.5) + 0.03 * (vn(f.S * 180, Y * 180, sd + 3) - 0.5))[..., None]
    word = f.o.get('word')
    if word is not None:                                                                                      # (a mask 0..1 read at the face's own s, t)
        m, x0, x1, y0, y1 = word
        i = np.clip(((f.S - x0) / (x1 - x0) * m.shape[1]).astype(int), 0, m.shape[1] - 1); j = np.clip(((y1 - f.Y) / (y1 - y0) * m.shape[0]).astype(int), 0, m.shape[0] - 1)
        k = m[j, i] * (f.S > x0) * (f.S < x1) * (f.Y > y0) * (f.Y < y1)
        c = mix(c, rgb(f.o.get('ink', 0x5a5866)), k * 0.92)
    e = np.minimum(f.S, f.o.get('wide', 9) - f.S); c = mix(c, c * 0.86, sm(0.03, 0.02, np.abs(e - 0.0)) * 0.6)   # its hem
    c = mix(c, c * rgb(0xd9d2c8), sm(0.45, 0.8, fbm(f.S * 3, Y * 2, sd + 7, 3)) * 0.4)
    return c, 0.004 * fold


def glass(f):
    """A dark pane: the sky's light at its top, a slanted sheen, dust in the lower corners."""
    t = f.T / max(1e-6, f.h); s = f.S / max(1e-6, f.w)
    c = f.base * (0.72 + 0.62 * t)[..., None]
    c = mix(c, rgb(0xb9a9c4), sm(0.10, 0.0, np.abs(np.mod(s * f.w / max(f.h, 0.3) * 0.55 - t * 0.35 + 0.13 * f.seed, 1.1) - 0.5)) * 0.16)
    c = mix(c, rgb(0x9a938c), sm(0.10, 0.0, t) * 0.35 + 0.06 * fbm(f.S * 6, f.T * 6, f.seed, 3))
    return c, np.zeros(f.S.shape)


def sheet(f):
    """Ribbed sheet (a container's side, a trapezoid wall, a roof): o['rib'] m between ribs, o['axis'] 's' or 't', o['deep'] m."""
    a = f.S if f.o.get('axis', 's') == 's' else f.T
    r = f.o.get('rib', 0.28); q = a / r - np.floor(a / r)
    up = sm(0.08, 0.20, q) * sm(0.92, 0.80, q)
    c, h = painted(f)
    side = np.maximum(sm(0.05, 0.0, np.abs(q - 0.14)), sm(0.05, 0.0, np.abs(q - 0.86)))
    c = c * (1 - 0.22 * (1 - up) - 0.16 * side + 0.05 * sm(0.03, 0.0, np.abs(q - 0.22)))[..., None]
    return c, h


def flat(f):
    X, Y, sd = f.X + f.Z, f.Y + f.Z * 0.3, f.seed
    return f.base * (1 + 0.07 * (fbm(X * 6, Y * 6, sd, 3) - 0.5))[..., None], np.zeros(X.shape)


PAINT = {'concrete': concrete, 'steel': steel, 'rubber': rubber, 'tyre': tyre, 'painted': painted, 'wood': wood, 'cloth': cloth, 'glass': glass, 'sheet': sheet, 'flat': flat}


# how rough each is, and how much of a metal (a paint may say its own, `f.r` and `f.m`, a number or a picture)
ROUGH = {'concrete': 0.92, 'steel': 0.48, 'rubber': 0.78, 'tyre': 0.82, 'painted': 0.42, 'wood': 0.85, 'cloth': 0.95, 'glass': 0.06, 'sheet': 0.45, 'flat': 0.8}
METAL = {'steel': 0.35}


# ---------------------------------------------------------------- the shapes
class Unit:
    """One thing: its faces as grids of points, each grid one chart in the picture."""
    def __init__(self, name, seed=1, dens=1.0, near=(), reach=0.8, ground=True):
        self.name, self.seed, self.dens, self.near, self.ground = name, seed, dens, near, ground
        self.g = []

    def grid(self, kind, P, col, out=None, smooth=False, dens=1.0, key=None, o=None, back=False, about=None, holes=()):
        """P: rows of points [[(x, y, z), ...], ...]; out: a way its faces look (or `about`, a point they look away from);
        key: a chart by that name (of any unit) is used again; back: the same faces once more, seen from behind;
        holes: cells left out, (column, row) or (first column, last, first row, last)."""
        P = np.array(P, float)
        n = np.cross(P[:-1, 1:] - P[:-1, :-1], P[1:, :-1] - P[:-1, :-1])
        if about is not None: o_ = (P[:-1, :-1] + P[1:, 1:]) / 2 - np.array(about, float); s = np.sum(n * o_)
        else: s = np.sum(n @ np.array(out, float)) if out is not None else 1
        gone = {(j, i) for q in holes for i in range(q[0], (q[1] if len(q) > 2 else q[0]) + 1) for j in range(q[2] if len(q) > 2 else q[1], (q[3] if len(q) > 2 else q[1]) + 1)}
        self.g.append(dict(kind=kind, P=P, base=rgb(col), flip=s < 0, smooth=smooth, dens=dens, key=key, o=o or {}, gone=gone, seed=self.seed * 101 + len(self.g) * 17))
        if back:
            b = dict(self.g[-1]); b['flip'] = not b['flip']; b['of'] = len(self.g) - 1; self.g.append(b)
        return self

    def quad(self, kind, a, b, c, d, col, out, **k):
        """a, b along the foot, d, c over them."""
        return self.grid(kind, [[a, b], [d, c]], col, out, **k)

    def box(self, kind, x0, x1, y0, y1, z0, z1, col, skip='', o=None, dens=1.0):
        """skip: faces left out, of l r (ends along x), d u (down, up), b f (back, front)."""
        x0, x1, y0, y1, z0, z1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)
        F = {'f': ([[(x0, y0, z1), (x1, y0, z1)], [(x0, y1, z1), (x1, y1, z1)]], (0, 0, 1)), 'b': ([[(x1, y0, z0), (x0, y0, z0)], [(x1, y1, z0), (x0, y1, z0)]], (0, 0, -1)),
             'l': ([[(x0, y0, z0), (x0, y0, z1)], [(x0, y1, z0), (x0, y1, z1)]], (-1, 0, 0)), 'r': ([[(x1, y0, z1), (x1, y0, z0)], [(x1, y1, z1), (x1, y1, z0)]], (1, 0, 0)),
             'u': ([[(x0, y1, z1), (x1, y1, z1)], [(x0, y1, z0), (x1, y1, z0)]], (0, 1, 0)), 'd': ([[(x0, y0, z0), (x1, y0, z0)], [(x0, y0, z1), (x1, y0, z1)]], (0, -1, 0))}
        for k, (P, n) in F.items():
            if k in skip or (k == 'd' and y0 <= 0.02): continue
            self.grid(kind, P, col, n, o=o, dens=dens * (0.5 if k in 'd' else 1))
        return self

    def lathe(self, kind, cx, cz, prof, n, col, o=None, dens=1.0, smooth=True, turn=0.0):
        """Round about an upright axis: prof (radius, height) from the foot up."""
        A = [turn + 2 * math.pi * i / n for i in range(n + 1)]
        P = [[(cx + r * math.cos(a), y, cz + r * math.sin(a)) for a in A] for r, y in prof]
        g = self.grid(kind, P, col, smooth=smooth, dens=dens, o=o)
        # (outwards: the way the profile's own normal points on the first cell with a height)
        q = self.g[-1]; p = q['P']; nrm = np.cross(p[:-1, 1:] - p[:-1, :-1], p[1:, :-1] - p[:-1, :-1])
        mid = (p[:-1, :-1] + p[1:, 1:]) / 2; dr = np.array([[prof[j + 1][1] - prof[j][1], prof[j][0] - prof[j + 1][0]] for j in range(len(prof) - 1)])
        want = np.stack([(mid[..., 0] - cx), np.zeros(mid.shape[:2]), (mid[..., 2] - cz)], -1); want /= np.maximum(1e-6, np.linalg.norm(want, axis=-1, keepdims=True))
        want = want * dr[:, None, :1]; want[..., 1] = dr[:, None, 1]
        q['flip'] = bool(np.sum(nrm * want) < 0); q['closed'] = True
        return g

    def tube(self, kind, path, r, n, col, o=None, dens=1.0, caps=False):
        """A round bar along a path of points; r a number or one a point."""
        path = np.array(path, float); R = np.broadcast_to(np.array(r, float), (len(path),))
        rows, up = [], None
        for j in range(len(path)):
            t = path[min(j + 1, len(path) - 1)] - path[max(0, j - 1)]; t /= np.linalg.norm(t)
            if up is None: up = np.array([0, 1, 0.0]) if abs(t[1]) < 0.9 else np.array([1.0, 0, 0])
            a = np.cross(t, up); a /= np.linalg.norm(a); b = np.cross(a, t); up = b
            rows.append([path[j] + R[j] * (math.cos(q) * a + math.sin(q) * b) for q in [2 * math.pi * i / n for i in range(n + 1)]])
        P = np.array(rows)
        self.grid(kind, P, col, smooth=n > 4, dens=dens, o=o)
        q = self.g[-1]; nrm = np.cross(P[:-1, 1:] - P[:-1, :-1], P[1:, :-1] - P[:-1, :-1]); mid = (P[:-1, :-1] + P[1:, 1:]) / 2
        q['flip'] = bool(np.sum(nrm * (mid - ((path[:-1] + path[1:]) / 2)[:, None])) < 0); q['closed'] = True
        return self

    def bar(self, kind, a, b, w, col, o=None, h=None, dens=1.0):
        """A square bar from a to b, w across (h: its other way)."""
        a, b = np.array(a, float), np.array(b, float); t = (b - a) / np.linalg.norm(b - a)
        up = np.array([0, 1, 0.0]) if abs(t[1]) < 0.95 else np.array([1.0, 0, 0])
        s = np.cross(t, up); s /= np.linalg.norm(s); q = np.cross(s, t); h = h or w
        c = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2)]
        P = np.array([[e + s * i + q * j for i, j in c] for e in (a, b)])
        self.grid(kind, P, col, dens=dens, o=o)
        g = self.g[-1]; nrm = np.cross(P[:-1, 1:] - P[:-1, :-1], P[1:, :-1] - P[:-1, :-1]); mid = (P[:-1, :-1] + P[1:, 1:]) / 2
        g['flip'] = bool(np.sum(nrm * (mid - (a + b) / 2)) < 0)
        return self


# ---------------------------------------------------------------- the picture: a place for every chart
def _lens(P):
    """Metres along the columns and along the rows, from the grid's own points (means), as running sums."""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).max(axis=0))])
    t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).max(axis=1))])
    return s, t


def _pack(rects, W):
    """Shelves, tallest first; None when they do not fit in W by W."""
    order = sorted(range(len(rects)), key=lambda i: (-rects[i][1], -rects[i][0], i))
    x = y = row = 0; at = [None] * len(rects)
    for i in order:
        w, h = rects[i]
        if w > W: return None
        if x + w > W: x = 0; y += row; row = 0
        if y + h > W: return None
        at[i] = (x, y); x += w; row = max(row, h)
    return at


def layout(units, size):
    charts, by = [], {}
    for u in units:
        for g in u.g:
            if 'of' in g: g['chart'] = u.g[g['of']]['chart']; continue
            if g['key'] in by and g['key'] is not None: g['chart'] = by[g['key']]; g['shared'] = True; continue
            s, t = _lens(g['P'])
            c = dict(g=g, unit=u, s=s, t=t, w=max(s[-1], 1e-4), h=max(t[-1], 1e-4), dens=g['dens'] * u.dens)
            c['turn'] = c['h'] > c['w']                                   # (laid on its side: shelves pack best with long low charts)
            g['chart'] = c; charts.append(c)
            if g['key'] is not None: by[g['key']] = c
    lo, hi, best = 10.0, 2000.0, None
    for _ in range(18):
        d = (lo + hi) / 2
        rects = []
        for c in charts:
            w, h = max(2, round(c['w'] * d * c['dens'])), max(2, round(c['h'] * d * c['dens']))
            if c['turn']: w, h = h, w
            rects.append((min(w, size - 2 * PAD) + 2 * PAD, h + 2 * PAD))
        at = _pack(rects, size)
        if at: lo, best = d, (at, rects)
        else: hi = d
    at, rects = best
    for c, p, r in zip(charts, at, rects): c['at'] = p; c['px'] = (r[0] - 2 * PAD, r[1] - 2 * PAD)
    print(f'{len(charts)} charts, {lo:.0f} pixels a metre, {sum(r[0] * r[1] for r in rects) / size / size:.0%} of {size} used', flush=True)
    return charts


def chart_uv(c, P):
    """A face's points in the picture, pixels from its upper left (a simpler form of the chart's own face: each point by
    its share of the way along and up)."""
    pw, ph = c['px']; x0, y0 = c['at'][0] + PAD, c['at'][1] + PAD
    s, t = _lens(P); s, t = s / max(s[-1], 1e-9), t / max(t[-1], 1e-9)
    a, b = (t, s) if c['turn'] else (s, t)                 # a: along the picture's x
    # (pixel centres of the first and last pixel on the grid's own edges)
    ax, by = x0 + 0.5 + a * (pw - 1), y0 + 0.5 + b * (ph - 1)
    n, m = len(s), len(t)
    U = np.zeros((m, n, 2))
    for j in range(m):
        for i in range(n): U[j, i] = (ax[j], by[i]) if c['turn'] else (ax[i], by[j])
    return U


def paint(charts, size):
    img = np.full((size, size, 3), 0.35, np.float32); gloss = np.full((size, size, 2), (0.8, 0.0), np.float32)
    for c in charts:
        g = c['g']; pw, ph = c['px']
        xs = np.clip((np.arange(-PAD, pw + PAD)) / max(1, pw - 1), 0, 1); ys = np.clip((np.arange(-PAD, ph + PAD)) / max(1, ph - 1), 0, 1)
        A, B = np.meshgrid(xs, ys)
        s, t = (B, A) if c['turn'] else (A, B)
        S, T = s * c['w'], t * c['h']
        i = np.clip(np.searchsorted(c['s'], S, 'right') - 1, 0, len(c['s']) - 2); j = np.clip(np.searchsorted(c['t'], T, 'right') - 1, 0, len(c['t']) - 2)
        fs = (S - c['s'][i]) / np.maximum(1e-9, c['s'][i + 1] - c['s'][i]); ft = (T - c['t'][j]) / np.maximum(1e-9, c['t'][j + 1] - c['t'][j])
        P = g['P']; Q = (P[j, i] * (1 - fs)[..., None] + P[j, i + 1] * fs[..., None]) * (1 - ft)[..., None] + (P[j + 1, i] * (1 - fs)[..., None] + P[j + 1, i + 1] * fs[..., None]) * ft[..., None]
        f = Face(); f.X, f.Y, f.Z = Q[..., 0], Q[..., 1], Q[..., 2]; f.S, f.T, f.w, f.h = S, T, c['w'], c['h']; f.base, f.seed, f.o = g['base'], g['seed'], g['o']
        f.r, f.m = ROUGH.get(g['kind'], 0.8), METAL.get(g['kind'], 0.0)
        rgbs, h = PAINT[g['kind']](f)
        # (what stands out of the face catches the light from above on its upper side and is dark under it)
        if np.any(h):
            axis = 1 if c['turn'] else 0
            dY = np.gradient(f.Y, axis=axis); dh = np.gradient(h, axis=axis)
            slope = np.where(np.abs(dY) > 1e-5, dh / np.where(np.abs(dY) > 1e-5, dY, 1), 0)
            rgbs = rgbs * (1 + np.clip(-slope * 0.45, -0.45, 0.35))[..., None]
        if g['o'].get('shade') is not None: rgbs = rgbs * g['o']['shade'](f)[..., None]
        x, y = c['at']; img[y:y + rgbs.shape[0], x:x + rgbs.shape[1]] = np.clip(rgbs, 0, 1)
        gloss[y:y + rgbs.shape[0], x:x + rgbs.shape[1], 0] = np.clip(g['o'].get('rough', f.r), 0.03, 1); gloss[y:y + rgbs.shape[0], x:x + rgbs.shape[1], 1] = np.clip(g['o'].get('metal', f.m), 0, 1)
    return img, gloss


# ---------------------------------------------------------------- Blender: the contact shade
def shade(units, size, samples, reach):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.seed = 42
    sc.world = bpy.data.worlds.new('w'); sc.world.light_settings.distance = reach
    img = bpy.data.images.new('ao', size, size, alpha=False, float_buffer=False); img.colorspace_settings.name = 'Non-Color'
    img.generated_color = (1, 1, 1, 1)
    mat = bpy.data.materials.new('m'); mat.use_nodes = True
    node = mat.node_tree.nodes.new('ShaderNodeTexImage'); node.image = img; mat.node_tree.nodes.active = node
    # (units stand apart on one floor, a square each, so none shades another; all of them one mesh, as Blender goes over the
    # whole picture once for every thing it bakes; a room with lamps of its own is a second one)
    side = math.ceil(math.sqrt(len(units))); STEP = 60.0
    def mesh(name, part):
        V, F, UV = [], [], []
        for u, ox, oy in part:
            for g in u.g:
                if 'of' in g or g.get('shared'): continue
                P = g['P']; U = chart_uv(g['chart'], P); m, n = P.shape[:2]; b = len(V)
                V += [(p[0] + ox, -p[2] + oy, p[1]) for row in P for p in row]
                for j in range(m - 1):
                    for i in range(n - 1):
                        if (j, i) in g['gone']: continue
                        q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
                        if g['flip']: q.reverse()
                        if len({tuple(np.round(P[a], 5)) for a in q}) < 3: continue
                        F.append([b + a * n + c for a, c in q]); UV += [U[a] for a in q]
        me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
        lay = me.uv_layers.new(name='bake')
        lay.data.foreach_set('uv', np.array([(x / size, 1 - y / size) for x, y in UV], np.float32).ravel())
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
        return ob
    at = [(u, (k % side) * STEP, (k // side) * STEP) for k, u in enumerate(units) if any('of' not in g and not g.get('shared') for g in u.g)]
    lit = [q for q in at if getattr(q[0], 'lamps', None)]
    plain = mesh('units', [q for q in at if q not in lit]); rooms = mesh('rooms', lit) if lit else None
    # what only throws shade: the floor under each, the cylinders and boxes beside it
    V, F = [], []
    def add(v, f): b = len(V); V.extend(v); F.extend([[b + i for i in q] for q in f])
    for u, ox, oy in at:
        if u.ground: h = STEP * 0.49; add([(ox - h, oy - h, 0), (ox + h, oy - h, 0), (ox + h, oy + h, 0), (ox - h, oy + h, 0)], [(0, 1, 2, 3)])
        for (x, z, r, h) in u.near:
            c = [(x + ox + r * math.cos(k * math.pi / 6), -z + oy + r * math.sin(k * math.pi / 6)) for k in range(12)]
            add([(*p, 0) for p in c] + [(*p, h) for p in c], [(k, (k + 1) % 12, (k + 1) % 12 + 12, k + 12) for k in range(12)] + [tuple(range(12, 24))])
        for b in getattr(u, 'blocks', ()):                    # x0 x1 y0 y1 z0 z1
            c = [(b[i] + ox, -b[4 + k] + oy, b[2 + j]) for j in (0, 1) for i, k in ((0, 0), (1, 0), (1, 1), (0, 1))]
            add(c, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    if V: me = bpy.data.meshes.new('shades'); me.from_pydata(V, [], F); sc.collection.objects.link(bpy.data.objects.new('shades', me))
    def bake(ob, **k):
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        sc.render.bake.margin = PAD; sc.render.bake.use_clear = False
        bpy.ops.object.bake(**k)
    if rooms: rooms.hide_render = True
    bake(plain, type='AO')
    if rooms:                                                 # their lamps' light, once it has gone round the walls, in place of the plain shade
        rooms.hide_render = False; plain.hide_render = True
        sc.world.color = (0, 0, 0); sc.cycles.samples = samples * 3; sc.cycles.max_bounces = 5
        for u, ox, oy in lit:
            for x, y, z, w, l, power in u.lamps:
                li = bpy.data.lights.new('l', 'AREA'); li.shape = 'RECTANGLE'; li.size = w; li.size_y = l; li.energy = power
                o = bpy.data.objects.new('l', li); o.location = (ox + x, oy - z, y); sc.collection.objects.link(o)
        bake(rooms, type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'})
    px = np.empty(size * size * 4, np.float32); img.pixels.foreach_get(px)
    return px.reshape(size, size, 4)[::-1, :, 0].copy()


# ---------------------------------------------------------------- the file the game reads
def mesh_of(u, size):
    """A unit's corners once each (position, normal, place in the picture) and its triangles."""
    seen, V, N, T, I = {}, [], [], [], []
    for g in u.g:
        P = g['P']; U = chart_uv(g['chart'], P); m, n = P.shape[:2]
        fl = -1 if g['flip'] else 1
        fn = np.cross(P[:-1, 1:] - P[:-1, :-1], P[1:, :-1] - P[:-1, :-1]) * fl
        # (a cell with one side nothing long: the other corner's cross)
        fn2 = np.cross(P[1:, 1:] - P[1:, :-1], P[1:, 1:] - P[:-1, 1:]) * fl
        fn = np.where(np.linalg.norm(fn, axis=2, keepdims=True) > 1e-9, fn, fn2)
        l = np.linalg.norm(fn, axis=2, keepdims=True); fn = fn / np.maximum(l, 1e-12)
        if g['smooth']:
            vn_ = np.zeros(P.shape)
            for dj in (0, 1):
                for di in (0, 1): vn_[dj:m - 1 + dj, di:n - 1 + di] += fn
            if g.get('closed'): e = vn_[:, 0] + vn_[:, -1]; vn_[:, 0] = e; vn_[:, -1] = e
            vn_ /= np.maximum(np.linalg.norm(vn_, axis=2, keepdims=True), 1e-12)
        def corner(j, i, nn):
            key = (tuple(np.round(P[j, i], 4)), tuple(np.round(nn, 2)), tuple(np.round(U[j, i], 2)))
            k = seen.get(key)
            if k is None: k = seen[key] = len(V); V.append(P[j, i]); N.append(nn); T.append(U[j, i] / size)
            return k
        for j in range(m - 1):
            for i in range(n - 1):
                if (j, i) in g['gone']: continue
                q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
                if g['flip']: q.reverse()
                ks = [corner(a, b, vn_[a, b] if g['smooth'] else fn[j, i]) for a, b in q]
                for tri in ((0, 1, 2), (0, 2, 3)):
                    p = [P[q[x]] for x in tri]
                    if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) > 1e-9: I += [ks[x] for x in tri]
    return np.array(V), np.array(N), np.array(T), np.array(I)


def write(page, units, size, extra=None):
    head = {'size': size, 'units': {}, **(extra or {})}
    body = bytearray(); tris = 0
    for u in units:
        V, N, T, I = mesh_of(u, size)
        q = max(1e-6, np.abs(V).max()) / 32000                       # metres a step of this unit
        assert len(V) < 65536, u.name
        off = len(body)
        body += np.round(V / q).astype('<i2').tobytes(); body += b'\0' * (-len(body) % 4)
        n8 = np.zeros((len(V), 4), 'i1'); n8[:, :3] = np.round(N * 127); body += n8.tobytes()
        body += np.round(np.clip(T, 0, 1) * 65535).astype('<u2').tobytes()
        body += I.astype('<u2').tobytes(); body += b'\0' * (-len(body) % 4)
        head['units'][u.name] = {'at': off, 'v': len(V), 'i': len(I), 'q': q}
        tris += len(I) // 3
    h = json.dumps(head, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4)
    path = os.path.join(OUT, page + '.bin')
    open(path, 'wb').write(struct.pack('<I', len(h)) + h + bytes(body))
    print(f'{page}: {len(units)} units, {tris} triangles, {os.path.getsize(path) // 1024} KB', flush=True)


def bake_page(page, units, size=2048, samples=48, reach=0.8, ao=1.0, extra=None):
    os.makedirs(OUT, exist_ok=True)
    charts = layout(units, size)
    img, gloss = paint(charts, size)
    cache = os.path.join('/tmp', f'ao-{page}-{size}.npy')
    if '--flat' in sys.argv: a = np.ones((size, size), np.float32)
    elif '--keepao' in sys.argv and os.path.exists(cache): a = np.load(cache)
    else: a = shade(units, size, samples, reach); np.save(cache, a)
    lin = np.where(img <= 0.04045, img / 12.92, ((img + 0.055) / 1.055) ** 2.4)
    lin = lin * (0.12 + 0.88 * np.clip(a, 0, 1) ** ao)[..., None]
    out = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.maximum(lin, 1e-9) ** (1 / 2.4) - 0.055)
    pic = Image.fromarray(np.round(np.clip(out, 0, 1) * 255).astype(np.uint8))
    write(page, units, size, extra)
    tmp = os.path.join('/tmp', f'{page}.png'); pic.save(tmp)
    half = pic.resize((size // 2, size // 2), Image.BOX); tmp2 = os.path.join('/tmp', f'{page}-s.png'); half.save(tmp2)
    half.save(os.path.join(OUT, page + '-s.jpg'), quality=86)
    basisu = os.environ.get('BASISU') or 'basisu'
    if '--nopack' not in sys.argv:
        for src, dst in ((tmp, page + '.ktx2'), (tmp2, page + '-s.ktx2')):
            subprocess.run([basisu, '-ktx2', '-mipmap', '-q', '255', '-comp_level', '2', src, '-output_file', os.path.join(OUT, dst)], check=True, stdout=subprocess.DEVNULL)
            print(dst, os.path.getsize(os.path.join(OUT, dst)) // 1024, 'KB', flush=True)
        # (a computer's gloss: three.js reads the roughness in green and the metal in blue)
        g = np.zeros((size, size, 3), np.float32); g[..., 1:] = gloss
        tmp3 = os.path.join('/tmp', f'{page}-m.png'); Image.fromarray(np.round(g * 255).astype(np.uint8)).resize((size // 2, size // 2), Image.BOX).save(tmp3)
        subprocess.run([basisu, '-ktx2', '-linear', '-mipmap', '-q', '200', '-comp_level', '2', tmp3, '-output_file', os.path.join(OUT, page + '-m.ktx2')], check=True, stdout=subprocess.DEVNULL)
    man = os.path.join(OUT, 'manifest.json'); m = json.load(open(man)) if os.path.exists(man) else {}
    m[page] = {'hash': hashlib.sha1(open(os.path.join(OUT, page + '.bin'), 'rb').read() + pic.tobytes()).hexdigest()[:12], 'units': len(units), 'size': size, 'samples': samples}
    json.dump(m, open(man, 'w'), indent=1, sort_keys=True)
