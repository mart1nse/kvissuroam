"""What stands in the Audru circuit's paddock and round it, for the Pärnu preview (?city=parnu&fin=1), a page of the
picture: the service yard's containers, tents, the pit lane's trolleys and chests, the marshals' posts, the way in.

    python tools/prn/blender/yard.py [--nopack] [--keepao] [--flat]

Looked at while modelling (never copied): the Land Board's oblique photos of the paddock, Martin's onboard video and his
street views of the way in. Each unit stands where, and as big as, the plain boxes of src/world/prn/audrupaddock.js,
audrumarshal.js and audruentry.js had it, so what stops a car is the same; a thing that comes in several colours is painted
in a light grey and takes its colour in the game."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Unit, bake_page, vn, fbm, cells, sm, rgb, mix, _lat, _mud, _bolts

U = []
def unit(*a, **k): u = Unit(*a, **k); U.append(u); return u
PI = math.pi
ZINC, DARK, TINT = 0x9a9fa6, 0x2e3035, 0xd6d5d3


# ---- paints of this page
def wtyre(f):
    """A race tyre standing or lying: T goes over it from bead to bead; o['side'] m of sidewall at each end. A slick: worn
    grey tread with a few grooves of wear, sidewalls with a pale ring of letters."""
    t = np.minimum(f.T, f.h - f.T); side = f.o['side']; sd = f.seed
    c = np.broadcast_to(f.base, f.S.shape + (3,)) * (0.95 + 0.12 * (vn(f.S * 90, f.T * 90, sd) - 0.5))[..., None]
    tread = sm(side - 0.004, side + 0.006, t)
    c = mix(c, c * 1.32 + 0.02, tread * (0.55 + 0.45 * vn(f.S * 3, f.T * 40, sd + 1)))
    gr = sm(0.5, 0.8, vn(f.S * 2.2, f.T * 260, sd + 2)) * tread; c = mix(c, c * 0.8, gr * 0.6)
    pick = sm(0.70, 0.78, fbm(f.S * 24, f.T * 24, sd + 3, 3)) * tread; c = mix(c, c * 0.62, pick)                    # rubber picked up
    ring = (1 - tread) * sm(0.018, 0.012, np.abs(t - side * 0.52)) * (vn(f.S * 46, f.S * 0 + 2, sd + 4) > 0.42) * (vn(f.S * 2.6, f.S * 0, sd + 5) > 0.5)
    c = mix(c, rgb(0xb9b6ae), ring * 0.75)
    c = mix(c, c * 1.5, (1 - tread) * sm(0.004, 0.0, np.abs(t - side * 0.85)) * 0.5)
    c = mix(c, rgb(0x86807a), 0.10 + 0.16 * fbm(f.S * 6, f.T * 9, sd + 6, 3))
    f.r = 0.72 + 0.12 * tread; return c, np.zeros(f.S.shape)
def rim(f):
    """A wheel's face: S round it, T from its rim in to the hub; o['n'] spokes."""
    a = f.S / f.w * f.o.get('n', 5); a = np.abs(a - np.floor(a) - 0.5); q = f.T / f.h
    sp = sm(0.24, 0.30, 0.5 - a + 0.10 * q) ; sp = np.maximum(sp, np.maximum(sm(0.14, 0.10, q), sm(0.72, 0.76, q)))
    c = mix(rgb(0x1f2023) * np.ones(f.S.shape + (3,)), f.base * (0.92 + 0.14 * vn(f.S * 30, f.T * 30, f.seed))[..., None], sp)
    c = mix(c, rgb(0x55534f), 0.18 + 0.2 * fbm(f.S * 9, f.T * 9, f.seed + 2, 3)); hub = sm(0.90, 0.93, q); c = mix(c, rgb(0x3b3d42), hub)
    f.r = 0.35 + 0.5 * (1 - sp); f.m = 0.5 * sp; return c, np.zeros(f.S.shape)
def window(f):
    """A dark window seen from outside: the sky's light in its upper part, half drawn curtains."""
    s, t = f.S / f.w, f.T / f.h; c = rgb(0x2c3440) * (0.75 + 0.7 * t)[..., None]
    k = f.o.get('curtain', 0.0)
    if k: e = np.minimum(s, 1 - s); fold = 0.5 + 0.5 * np.sin(f.S * 95); c = mix(c, rgb(0x8f8a86) * (0.55 + 0.3 * fold)[..., None], sm(k, k - 0.02, e) * 0.85)
    c = mix(c, rgb(0x8f8d92), sm(0.07, 0.0, np.abs((s * f.w / f.h) * 0.8 - t * 0.4 - 0.35)) * 0.18); f.r = 0.08; return c, np.zeros(s.shape)
def canopy(f):
    """A pop-up's cloth: seams along its hips, dirt washed down to the valance, folds."""
    c = f.base * (1 + 0.07 * (fbm(f.X * 1.6, f.Z * 1.6 + f.Y, f.seed, 4) - 0.5) + 0.025 * (vn(f.X * 150, (f.Z + f.Y) * 150, f.seed + 1) - 0.5))[..., None]
    if f.o.get('hips'):
        d = np.abs(np.abs(f.X) - np.abs(f.Z)) / 1.414; c = mix(c, c * 0.80, sm(0.016, 0.008, d)); c = mix(c, c * 0.93, sm(0.06, 0.0, d) * 0.6)
        e = 1.5 - np.maximum(np.abs(f.X), np.abs(f.Z)); c = mix(c, c * rgb(0xcfc8bf), sm(0.5, 0.0, e) * sm(0.35, 0.8, fbm(f.X * 3, f.Z * 3, f.seed + 4, 3)) * 0.8)
        p = sm(0.52, 0.8, fbm(f.X * 0.8 + 3, f.Z * 0.8, f.seed + 7, 2)); c = mix(c, c * 0.92, p * 0.6)                   # water that stood in it
    else:
        c = mix(c, c * 0.86, sm(0.010, 0.004, np.abs(f.Y - f.o.get('hem', -9)))); c = mix(c, c * rgb(0xdedad4), sm(0.55, 0.95, vn(f.S * 5, f.Y * 0.9, f.seed + 3)) * 0.3)
        c = _mud(f, c, f.o.get('mud', 0.0), 0.18)
    f.r = 0.7; return c, 0.003 * np.sin(f.S * 11 + 3 * vn(f.S * 2, f.Y * 2, f.seed))
def marq(f):
    """The marquee's walls: white sheets between its frames, arched clear windows with cross bars, mud on the skirt."""
    c, h = canopy(f); x = np.mod(f.X + 90 + f.o.get('off', 1.5), 3.0) - 1.5; y = f.Y
    if f.o.get('win', 1):
        half = 0.92; top = 1.75 + 0.35 * np.sqrt(np.clip(1 - (x / half) ** 2, 0, 1)); d = np.minimum(half - np.abs(x), np.minimum(y - 1.05, top - y))
        c = mix(c, c * 0.88, sm(-0.05, -0.02, d)); gl = sm(0.0, 0.012, d)
        c = mix(c, rgb(0x93a2b2) * (0.75 + 0.3 * (y - 1))[..., None], gl); f.r = 0.7 - 0.55 * gl
        bars = np.minimum(np.abs(np.mod(x + 9.0, 0.46) - 0.23), np.abs(np.mod(y - 1.05, 0.40) - 0.20)); c = mix(c, rgb(0xe6e5e1), sm(0.017, 0.010, bars) * gl)
    fr = np.abs(np.abs(x) - 1.5); c = mix(c, c * 0.84, sm(0.09, 0.05, fr) * 0.8); c = mix(c, c * 0.72, sm(0.012, 0.0, fr))
    return _mud(f, c, 0.6, 0.2), h
def stone(f):
    P = f.X * 1.0, f.Y * 1.0 + f.Z * 0.8
    c = f.base * (1 + 0.45 * (fbm(P[0] * 3, P[1] * 3, f.seed, 5) - 0.5) + 0.22 * (vn(P[0] * 55, P[1] * 55, f.seed + 1) - 0.5))[..., None]
    v = sm(0.03, 0.0, np.abs(fbm(P[0] * 2.4, P[1] * 2.4, f.seed + 4, 4) - 0.5)); c = mix(c, c * 0.6, v * 0.6)
    li = sm(0.60, 0.70, fbm(P[0] * 7, P[1] * 7, f.seed + 9, 4)) * sm(0.1, 0.5, f.Y); c = mix(c, rgb(0xa8a78c), li * 0.65)
    return _mud(f, c, 0.6, 0.18, 0x6a6a50), np.zeros(f.S.shape)
kit.PAINT.update(wtyre=wtyre, rim=rim, window=window, canopy=canopy, marq=marq, stone=stone)
kit.ROUGH.update(wtyre=0.8, rim=0.4, window=0.08, canopy=0.75, marq=0.75, stone=0.95)


# ---- shapes shared by several
def turned(u, n0, M, at):
    """The faces made since n0 turned by M (rows: where x, y, z go) and moved to `at`."""
    for g in u.g[n0:]:
        if 'of' in g: continue
        g['P'] = g['P'] @ np.array(M, float) + np.array(at, float)
AX = {'y': np.eye(3), 'z': [[1, 0, 0], [0, 0, 1], [0, -1, 0]], 'x': [[0, -1, 0], [1, 0, 0], [0, 0, 1]]}
def wheel(u, at, axis='z', R=0.33, W=0.27, r=0.215, col=0xb4b8be, key='slick', faces=1, seg=14, n=5, tyrecol=0x3a393d, dens=0.8, deep=0.03, simple=False):
    """A tyre with its wheel, its axle along `axis`, its middle at `at`; faces: 1 the wheel's outer side only, 2 both."""
    n0 = len(u.g); w = W / 2
    prof = [(r, -w + 0.015), (R - 0.03, -w), (R, -w + 0.035), (R, w - 0.035), (R - 0.03, w), (r, w - 0.015)] if not simple else [(r, -w), (R, -w * 0.9), (R, w * 0.9), (r, w)]
    A = [2 * PI * i / seg for i in range(seg + 1)]
    P = np.array([[(q * math.cos(a), y, q * math.sin(a)) for a in A] for q, y in prof])
    u.grid('wtyre', P, tyrecol, smooth=True, key=key + 't', dens=dens, o=dict(side=R - r)); g = u.g[-1]; g['closed'] = True
    nrm = np.cross(P[:-1, 1:] - P[:-1, :-1], P[1:, :-1] - P[:-1, :-1]); mid = (P[:-1, :-1] + P[1:, 1:]) / 2; mid[..., 1] *= 3; g['flip'] = bool(np.sum(nrm * mid) < 0)
    for sg in ((1,) if faces == 1 else (1, -1)):
        D = [[(q * math.cos(a), sg * (w - 0.015 - dp), q * math.sin(a)) for a in A] for q, dp in (((r, 0.0), (r * 0.93, deep), (0.04, deep * 0.6), (0.001, deep * 0.6)) if not simple else ((r, 0.0), (0.001, deep)))]
        u.grid('rim', D, col, (0, sg, 0), key=key + 'r', dens=dens, o=dict(n=n))
    turned(u, n0, AX[axis], at)
def cylinder(u, kind, a, b, R, seg, col, o=None, dens=1.0, caps=True, key=None):
    u.tube(kind, [a, b], R, seg, col, o=o, dens=dens)
    if caps:
        a, b = np.array(a, float), np.array(b, float); t = (b - a) / np.linalg.norm(b - a); up = np.array([0, 1, 0.0]) if abs(t[1]) < 0.9 else np.array([1.0, 0, 0])
        s = np.cross(t, up); s /= np.linalg.norm(s); q = np.cross(s, t)
        for e, w in ((a, -1), (b, 1)): u.grid(kind, [[e + R * (math.cos(k) * s + math.sin(k) * q) for k in [2 * PI * i / seg for i in range(seg + 1)]], [e + w * t * 0.0 for _ in range(seg + 1)]], col, t * w, dens=dens * 0.7, o=o)


# ---------------------------------------------------------------- the service yard
CR = 0.278
def container(name, L, seed):
    u = unit(name, seed, dens=0.5); W, H = 1.22, 2.59; x0, x1 = -L / 2, L / 2; o = dict(chips=0.80, dirt=0.45, top=H, mud=0.5)
    pts = [(x0 + 0.13, 0)]; n = int((L - 0.34) / CR); s = x0 + 0.17 + (L - 0.34 - n * CR) / 2
    for k in range(n): pts += [(s + k * CR + 0.034, 0), (s + k * CR + 0.072, 0.034), (s + k * CR + 0.142, 0.034), (s + k * CR + 0.18, 0)]
    pts += [(x1 - 0.13, 0)]
    for sg in (1, -1): u.grid('painted', [[(x, y, sg * (W - 0.02 - d)) for x, d in pts] for y in (0.15, H - 0.10)], TINT, (0, 0, sg), key=name + 'side', o=o)
    e = [(z, 0) for z in (-W + 0.13,)] + [q for k in range(7) for q in ((-0.97 + k * CR + 0.034, 0), (-0.97 + k * CR + 0.072, 0.03), (-0.97 + k * CR + 0.142, 0.03), (-0.97 + k * CR + 0.18, 0))] + [(W - 0.13, 0)]
    u.grid('painted', [[(x0 + 0.03 + d, y, z) for z, d in e] for y in (0.15, H - 0.10)], TINT, (-1, 0, 0), o=o)
    u.grid('sheet', [[(x0 + 0.05, H - 0.03, z), (x1 - 0.05, H - 0.03, z)] for z in (W - 0.05, -W + 0.05)], TINT, (0, 1, 0), dens=0.7, o=dict(rib=CR, mud=0, chips=0.76, dirt=0, top=9))
    for sx in (x0, x1):                                              # the corner posts with their cast corners, the rails between
        for sz in (-1, 1):
            u.box('painted', sx, sx - math.copysign(0.13, sx), 0.11, H - 0.11, sz * (W - 0.12), sz * W, TINT, skip='ud', o=o, dens=0.8)
            for y in (0.0, H - 0.115): u.box('painted', sx + math.copysign(0.005, sx), sx - math.copysign(0.178, sx), y, y + 0.118, sz * (W - 0.162), sz * (W + 0.004), TINT, o=dict(chips=0.60, mud=0.4, top=9), dens=0.8)
        for y0, y1 in ((0.03, 0.15), (H - 0.11, H - 0.01)): u.box('painted', sx, sx - math.copysign(0.06, sx), y0, y1, -W + 0.12, W - 0.12, TINT, skip='fb', o=o, dens=0.7)
    for sz in (-1, 1):
        for y0, y1 in ((0.02, 0.15), (H - 0.10, H - 0.02)): u.box('painted', x0 + 0.13, x1 - 0.13, y0, y1, sz * (W - 0.05), sz * W, TINT, skip='lr', o=o, dens=0.7)
    X = x1 - 0.045                                                   # the doors: two leaves, each pressed in five fields, four bars with their keepers
    for sz in (-1, 1):
        rows = [(0.16, 0), (0.30, 0), (0.33, 0.028)] ; y = 0.33
        for k in range(5): rows += [(y + 0.34, 0.028), (y + 0.37, 0), (y + 0.42, 0), (y + 0.45, 0.028)]; y += 0.45
        rows = [r for r in rows if r[0] < H - 0.24] + [(H - 0.24, 0.0), (H - 0.115, 0)]
        u.grid('painted', [[(X - d, y, z) for z in ((0.012, 1.09) if sz > 0 else (-1.09, -0.012))] for y, d in rows], TINT, (1, 0, 0), o=dict(chips=0.80, dirt=0.5, top=H, mud=0.5))
        for z in (0.24, 0.74):
            u.tube('steel', [(X + 0.045, 0.10, sz * z), (X + 0.045, H - 0.09, sz * z)], 0.017, 6, 0xb6bac0, dens=0.8, o=dict(rust=0.5))
            for y in (0.12, 0.62, 1.42, 2.02, H - 0.13): u.box('steel', X, X + 0.066, y - 0.035, y + 0.035, sz * z - 0.045, sz * z + 0.045, 0xa7abb1, dens=0.6, o=dict(rust=0.6, mud=0))
            u.box('steel', X + 0.05, X + 0.075, 1.02, 1.055, sz * z - 0.02, sz * z + 0.36 * (1 if z < 0.5 else -1) * sz, 0xb6bac0, dens=0.8, o=dict(rust=0.4, mud=0))
        for y in (0.42, 1.02, 1.62, 2.22): u.box('steel', X - 0.01, X + 0.03, y - 0.06, y + 0.06, sz * 1.05, sz * 1.14, 0x9da1a8, dens=0.5, o=dict(rust=0.6, mud=0))
    u.box('rubber', X - 0.01, X + 0.012, 0.16, H - 0.12, -0.012, 0.012, 0x35353a, skip='l', dens=0.4, o=dict(mud=0))
    lo = unit(name + '.lo', ground=False)
    for sg in (1, -1): lo.quad('painted', (x0, 0.02, sg * W), (x1, 0.02, sg * W), (x1, H, sg * W), (x0, H, sg * W), TINT, (0, 0, sg), key=name + 'side')
    lo.quad('painted', (x0, 0.02, W), (x0, 0.02, -W), (x0, H, -W), (x0, H, W), TINT, (-1, 0, 0), key=name + 'loe', dens=0.2); lo.quad('painted', (x1, 0.02, W), (x1, 0.02, -W), (x1, H, -W), (x1, H, W), TINT, (1, 0, 0), key=name + 'loe', dens=0.2)
    lo.quad('painted', (x0, H, W), (x1, H, W), (x1, H, -W), (x0, H, -W), TINT, (0, 1, 0), key=name + 'lot', dens=0.1)
container('cont40', 12.19, 11); container('cont20', 6.06, 12)

# the glass roofed shed, 3 by 4.1 m (x along r, z across): a white frame, panes, a roof of clear sheet
u = unit('shed', 21, dens=0.6); o = dict(chips=0.80, dirt=0.5, top=2.55)
u.box('concrete', -1.55, 1.55, -0.1, 0.12, -2.1, 2.1, 0xaeaaa2, o=dict(mud=0.7, top=9))
for x in (-1.45, 0, 1.45):
    for z in (-2.0, -0.67, 0.67, 2.0):
        if abs(x) < 1 and abs(z) < 1: continue
        u.box('painted', x - 0.05, x + 0.05, 0.12, 2.45, z - 0.05, z + 0.05, 0xe9eaea, skip='ud', o=o, dens=0.6)
for sg in (-1, 1):
    for y in (0.12, 1.05, 2.40): u.box('painted', -1.5, 1.5, y, y + 0.07, sg * 2.0 - 0.04, sg * 2.0 + 0.04, 0xe9eaea, o=o, dens=0.6); u.box('painted', sg * 1.45 - 0.04, sg * 1.45 + 0.04, y, y + 0.07, -2.0, 2.0, 0xe9eaea, o=o, dens=0.6)
    for y0, y1 in ((0.19, 1.05), (1.12, 2.40)):
        for k in range(2): u.quad('window', (-1.40 + k * 1.45, y0, sg * 1.99), (-0.05 + k * 1.45, y0, sg * 1.99), (-0.05 + k * 1.45, y1, sg * 1.99), (-1.40 + k * 1.45, y1, sg * 1.99), 0x5d7182, (0, 0, sg), key=f'shedg{int(y1 > 2)}{k}', dens=0.7)
        for k in range(3): u.quad('window', (sg * 1.44, y0, -1.95 + k * 1.33), (sg * 1.44, y0, -0.72 + k * 1.33), (sg * 1.44, y1, -0.72 + k * 1.33), (sg * 1.44, y1, -1.95 + k * 1.33), 0x5d7182, (sg, 0, 0), key=f'shedg{int(y1 > 2)}{k % 2}', dens=0.7)
u.grid('sheet', [[(x, 2.62 - 0.10 * abs(z) / 2.15, z) for x in (-1.62, 1.62)] for z in (2.15, 0, -2.15)], 0x9fb0bd, (0, 1, 0), o=dict(rib=0.16, mud=0, chips=9, dirt=0.4, top=9, rough=0.25))
u.box('painted', -1.62, 1.62, 2.47, 2.56, -2.15, 2.15, 0xe9eaea, skip='u', o=o, dens=0.5)

# the water tank in its cage on a pallet
def pallet(u, y=0.0, key='pal'):
    for k in range(7): u.box('wood', -0.6, 0.6, y + 0.122, y + 0.144, -0.4 + k * 0.1165, -0.4 + k * 0.1165 + 0.092, 0xa9926f, skip='d', o=dict(w=0.2, grey=0.6, mud=0), dens=0.6)
    for z in (-0.35, 0.0, 0.35):
        for x in (-0.53, 0.0, 0.53): u.box('wood', x - 0.07, x + 0.07, y + 0.022, y + 0.122, z - 0.05, z + 0.05, 0x9a8464, skip='ud', o=dict(w=0.2, mud=0.5), dens=0.35)
        u.box('wood', -0.6, 0.6, y + 0.0, y + 0.022, z - 0.05, z + 0.05, 0x9a8464, skip='du', o=dict(w=0.2, mud=0.5), dens=0.35)
u = unit('ibc', 22, dens=0.9); pallet(u)
def bag(f):
    c = f.base * (1 + 0.10 * (fbm(f.X * 2 + f.Z, f.Y * 2, f.seed, 3) - 0.5))[..., None]; wet = sm(0.92, 0.88, f.Y); c = mix(c, c * rgb(0xb7c3c6), wet * 0.8); c = mix(c, c * 0.8, sm(0.02, 0.0, np.abs(f.Y - 0.90)) * 0.7)
    f.r = 0.35; return _mud(f, c, 0.0), np.zeros(f.S.shape)
kit.PAINT['bag'] = bag
u.box('bag', -0.52, 0.52, 0.17, 1.24, -0.52, 0.52, 0xdcdeda, dens=0.7); u.lathe('painted', 0, 0, [(0.11, 1.24), (0.11, 1.29), (0.0, 1.30)], 8, 0x2f3136, o=dict(mud=0, chips=9), dens=0.6)
for y in (0.20, 0.46, 0.72, 0.98, 1.24):
    for sg in (-1, 1): u.box('steel', -0.57, 0.57, y, y + 0.022, sg * 0.555, sg * 0.577, 0xaeb3ba, dens=0.3, o=dict(rust=0.3, mud=0)); u.box('steel', sg * 0.555, sg * 0.577, y, y + 0.022, -0.57, 0.57, 0xaeb3ba, dens=0.3, o=dict(rust=0.3, mud=0))
for k in range(5):
    q = -0.555 + k * 0.2775
    for sg in (-1, 1): u.box('steel', q - 0.011, q + 0.011, 0.16, 1.26, sg * 0.577, sg * 0.595, 0xaeb3ba, skip='ud', dens=0.3, o=dict(rust=0.3, mud=0)); u.box('steel', sg * 0.577, sg * 0.595, 0.16, 1.26, q - 0.011, q + 0.011, 0xaeb3ba, skip='ud', dens=0.3, o=dict(rust=0.3, mud=0))
u.box('painted', -0.08, 0.08, 0.16, 0.34, 0.58, 0.72, 0x3a5f94, o=dict(mud=0.4), dens=0.8)
u = unit('pallet', 23, dens=0.8); pallet(u)
u = unit('load', 24, dens=0.8, ground=False)                         # (a metre high: the game sets how high)
def wrap(f):
    c = np.broadcast_to(f.base, f.S.shape + (3,)) * (0.85 + 0.3 * _lat(np.floor(f.S / 0.34), np.floor(f.Y / 0.25), f.seed))[..., None]; e = np.minimum(np.abs(np.mod(f.S, 0.34)), np.abs(np.mod(f.Y, 0.25)))
    c = mix(c, c * 0.5, sm(0.012, 0.004, e)); film = sm(0.45, 0.8, vn(f.S * 3 + f.Y * 9, f.Y * 26, f.seed + 3)); c = mix(c, rgb(0xd7dadd), 0.18 + film * 0.3); f.r = 0.35; return c, np.zeros(f.S.shape)
kit.PAINT['wrap'] = wrap; u.box('wrap', -0.52, 0.52, 0.144, 1.144, -0.36, 0.36, 0x9b8768, dens=0.9)

# race tyres: one lying (stacks), one standing with its wheel (trolleys, heaps)
u = unit('tyrelow', 31, dens=1.1, ground=False); u.near = []
wheel(u, (0, 0.135, 0), 'y', faces=2)
u.box('rubber', -0.0, 0.001, 0.0, 0.001, 0, 0.001, 0x222222, skip='lrdubf')
lo = unit('tyrelow.lo', ground=False); wheel(lo, (0, 0.135, 0), 'y', faces=1, seg=8, simple=True)
u = unit('tyreup', 32, dens=1.1); wheel(u, (0, 0.33, 0), 'z', faces=2)
lo = unit('tyreup.lo', ground=False); wheel(lo, (0, 0.33, 0), 'z', faces=2, seg=8, simple=True)

# the flat trailer: x along it, the drawbar at +x
u = unit('trailer', 41, dens=0.6); o = dict(chips=0.72, dirt=0.4, top=9)
u.box('wood', -2.4, 2.4, 0.56, 0.61, -0.98, 0.98, 0x96836a, o=dict(w=0.16, grey=0.7, mud=0), dens=0.9)
for z in (-1.0, 1.0): u.box('painted', -2.42, 2.42, 0.44, 0.63, z - 0.025, z + 0.025, 0x5b636d, o=o)
for x in (-2.42, 2.42): u.box('painted', x - 0.025, x + 0.025, 0.44, 0.63, -1.0, 1.0, 0x5b636d, o=o)
for sg in (-1, 1): u.bar('painted', (2.4, 0.48, sg * 0.75), (3.45, 0.46, sg * 0.05), 0.08, 0x5b636d, o=o, dens=0.7)
u.box('steel', 3.40, 3.62, 0.42, 0.50, -0.06, 0.06, 0x8d929b, o=dict(rust=0.6, mud=0)); u.tube('steel', [(3.25, 0.0, 0.0), (3.25, 0.75, 0.0)], 0.03, 6, 0x9a9fa6, o=dict(rust=0.4)); u.box('steel', -0.05, 0.05, 0.26, 0.34, -1.0, 1.0, 0x70757c, dens=0.4)
for sg in (-1, 1):
    for x in (-0.38, 0.38): wheel(u, (x, 0.30, sg * 1.10), 'z', R=0.30, W=0.2, r=0.17, key='trw', faces=2, seg=12, col=0xb9bcc2, tyrecol=0x38373b)
    u.grid('painted', [[(x, y, z) for x, y in ((-0.78, 0.42), (-0.70, 0.64), (-0.38, 0.72), (0.38, 0.72), (0.70, 0.64), (0.78, 0.42))] for z in (sg * 1.02, sg * 1.22)], 0x2f3237, (0, 1, 0), o=dict(mud=0.3, chips=9), back=True, dens=0.5)
for sg in (-1, 1): u.box('painted', -2.46, -2.44, 0.47, 0.59, sg * 0.72, sg * 0.94, 0xa8423a, skip='r', o=dict(mud=0.2, chips=9))

# the small blue tractor: x along it, its nose at -x
u = unit('tractor', 42, dens=0.9); BL = 0x546d99; o = dict(chips=0.76, dirt=0.4, top=9, mud=0.3)
hood = [(0.62, 0.40), (0.95, 0.43), (1.22, 0.40), (1.34, 0.28), (1.37, 0.0), (1.34, -0.28), (1.22, -0.40), (0.95, -0.43), (0.62, -0.40)]
u.grid('painted', [[(x, y, z * k) for y, z in hood] for x, k in ((-1.46, 0.90), (-1.36, 1.0), (0.12, 1.05))], BL, about=(-0.6, 0.6, 0), smooth=True, o=o)
u.box('painted', -1.49, -1.42, 0.62, 1.28, -0.34, 0.34, 0x23262b, o=dict(mud=0, shade=lambda f: 1 - 0.5 * sm(0.4, 0.5, np.abs(np.mod(f.Y * 28, 1) - 0.5) * 2)))
for sg in (-1, 1): u.box('glass', -1.505, -1.47, 1.05, 1.18, sg * 0.30, sg * 0.14, 0xb9bec4); u.box('painted', -1.2, -0.2, 0.86, 1.10, sg * 0.43, sg * 0.445, 0x2b2f35, dens=0.6, o=dict(mud=0, shade=lambda f: 1 - 0.5 * sm(0.4, 0.5, np.abs(np.mod(f.X * 22, 1) - 0.5) * 2)))
u.box('steel', -1.3, 0.9, 0.42, 0.66, -0.24, 0.24, 0x4b4e54, o=dict(mud=0.7, rust=0.3)); u.tube('steel', [(-0.95, 1.3, 0.22), (-0.95, 2.05, 0.22)], 0.035, 8, 0x55585d, o=dict(rust=0.8, mud=0))
u.box('painted', 0.10, 1.22, 1.02, 1.42, -0.62, 0.62, BL, o=o)                                                  # under the cab
for sg in (-1, 1):
    arc = [(0.70 + 0.82 * math.cos(a), 0.72 + 0.82 * math.sin(a)) for a in [PI * (1.02 - 0.17 * k) for k in range(7)]]
    u.grid('painted', [[(x, y, z) for x, y in arc] for z in (sg * 0.58, sg * 1.06)], BL, about=(0.7, 0.72, sg * 0.8), o=o, smooth=True, back=True, dens=0.7)
    for x0, x1 in ((0.10, 0.18), (1.12, 1.24)): u.bar('painted', (x0, 1.42, sg * 0.60), (x1 if x0 > 1 else 0.24, 2.62, sg * 0.56), 0.06, 0x26292e, o=dict(mud=0, chips=9))
    u.quad('window', (0.20, 1.42, sg * 0.595), (1.16, 1.42, sg * 0.595), (1.18, 2.60, sg * 0.555), (0.26, 2.60, sg * 0.555), 0x445566, (0, 0, sg), dens=0.7)
u.quad('window', (0.12, 1.42, 0.56), (0.12, 1.42, -0.56), (0.24, 2.60, -0.53), (0.24, 2.60, 0.53), 0x445566, (-1, 0, 0), dens=0.7); u.quad('window', (1.20, 1.42, -0.56), (1.20, 1.42, 0.56), (1.22, 2.60, 0.53), (1.22, 2.60, -0.53), 0x445566, (1, 0, 0), dens=0.7)
u.box('painted', 0.02, 1.36, 2.62, 2.74, -0.68, 0.68, BL, o=o); u.lathe('glass', 1.1, 0.45, [(0.05, 2.74), (0.05, 2.86), (0.0, 2.88)], 8, 0xe09a3c, dens=0.6)
def lugs(f):
    c, h = wtyre(f); a = np.abs(np.mod(f.S * 5.2 + np.abs(f.T - f.h / 2) * 2.2, 1) - 0.5); t = np.minimum(f.T, f.h - f.T); g = sm(0.22, 0.28, a) * sm(f.o['side'] - 0.05, f.o['side'], t); return mix(c, c * 0.40, g), h
kit.PAINT['lugs'] = lugs; kit.ROUGH['lugs'] = 0.9
for sg in (-1, 1):
    for x, R, w, k in ((0.70, 0.72, 0.42, 'big'), (-0.90, 0.42, 0.28, 'sml')):
        wheel(u, (x, R, sg * (0.82 if R > 0.5 else 0.68)), 'z' if sg > 0 else 'z', R=R, W=w, r=R * 0.56, key='tr' + k, faces=2, seg=16, col=0xcdb94e, n=8, tyrecol=0x37363a)
        for g in u.g[-3:]:
            if g['kind'] == 'wtyre': g['kind'] = 'lugs'

# the blue hut, 6 by 3 m (its front, with the door, at +z)
u = unit('hut6', 43, dens=0.55); BLU = 0x5a6e92; o = dict(rib=0.2, mud=0.6, chips=0.78, dirt=0.6, top=2.5)
def wallholes(u, w, h, z, xs, ys, holes, col, o, n=(0, 0, 1), **k):
    u.grid('sheet', [[(x, y, z) for x in xs] for y in ys], col, n, o=o, holes=holes, **k)
xs, ys = [-3.0, -2.2, -1.25, -0.4, 1.2, 3.0], [0.12, 0.95, 1.95, 2.10, 2.55]
wallholes(u, 6, 2.55, 1.5, xs, ys, [(1, 1, 0, 2), (3, 3, 1, 1)], BLU, o)
u.quad('sheet', (3.0, 0.12, -1.5), (-3.0, 0.12, -1.5), (-3.0, 2.55, -1.5), (3.0, 2.55, -1.5), BLU, (0, 0, -1), o=o, dens=0.7)
for sg in (-1, 1): u.quad('sheet', (sg * 3.0, 0.12, sg * 1.5), (sg * 3.0, 0.12, -sg * 1.5), (sg * 3.0, 2.55, -sg * 1.5), (sg * 3.0, 2.55, sg * 1.5), BLU, (sg, 0, 0), o=o, key='hute', dens=0.8)
u.box('concrete', -3.05, 3.05, -0.1, 0.12, -1.55, 1.55, 0x9c978e, o=dict(top=9, mud=0.8), dens=0.7)
u.quad('painted', (-2.2, 0.12, 1.44), (-1.25, 0.12, 1.44), (-1.25, 2.10, 1.44), (-2.2, 2.10, 1.44), 0xd3d5d6, (0, 0, 1), o=dict(mud=0.6, top=2.1), dens=1.2)
for x0, x1, y0, y1 in ((-2.2, -2.2, 0.12, 2.1), (-1.25, -1.25, 0.12, 2.1), (-0.4, -0.4, 0.95, 1.95), (1.2, 1.2, 0.95, 1.95)): u.box('painted', x0 - 0.04, x1 + 0.04, y0, y1 + 0.04, 1.42, 1.53, 0xe6e6e3, o=dict(mud=0.3, chips=0.8), dens=0.6)
u.box('painted', -2.24, -1.21, 2.10, 2.15, 1.42, 1.53, 0xe6e6e3, o=dict(mud=0), dens=0.6); u.box('painted', -0.44, 1.24, 1.95, 2.0, 1.42, 1.53, 0xe6e6e3, o=dict(mud=0), dens=0.6); u.box('painted', -0.46, 1.26, 0.90, 0.95, 1.42, 1.57, 0xe6e6e3, o=dict(mud=0), dens=0.6)
u.quad('window', (-0.36, 0.95, 1.45), (1.16, 0.95, 1.45), (1.16, 1.95, 1.45), (-0.36, 1.95, 1.45), 0x445566, (0, 0, 1), o=dict(curtain=0.18), dens=1.2); u.box('painted', 0.38, 0.42, 0.95, 1.95, 1.45, 1.50, 0xe6e6e3, skip='ud', o=dict(mud=0), dens=0.6)
u.box('steel', -1.42, -1.34, 1.06, 1.12, 1.44, 1.50, 0x3a3c40, dens=0.8, o=dict(mud=0)); u.box('wood', -2.35, -1.1, 0.0, 0.14, 1.55, 2.1, 0x8f7c62, o=dict(w=0.14, grey=0.7), dens=0.7); u.box('painted', 2.0, 2.5, 1.5, 1.85, 1.5, 1.56, 0xd9dad8, o=dict(mud=0.1), dens=0.7)
u.grid('sheet', [[(x, 2.78 - 0.20 * abs(z) / 1.75, z) for x in (-3.2, 3.2)] for z in (1.75, 0, -1.75)], 0x7d8186, (0, 1, 0), o=dict(rib=0.2, mud=0, chips=0.72, dirt=0, top=9))
for sg in (-1, 1): u.box('painted', -3.2, 3.2, 2.48, 2.60, sg * 1.75, sg * 1.71, 0x5f6368, skip='', o=dict(mud=0), dens=0.5)
u.box('flat', -3.2, 3.2, 2.52, 2.55, -1.72, 1.72, 0x6d6f73, skip='u', dens=0.2)
for sg in (-1, 1): u.grid('painted', [[(sg * 3.2, 2.52, 1.75), (sg * 3.2, 2.52, 0), (sg * 3.2, 2.52, -1.75)], [(sg * 3.2, 2.58, 1.75), (sg * 3.2, 2.78, 0), (sg * 3.2, 2.58, -1.75)]], 0x5f6368, (sg, 0, 0), o=dict(mud=0), dens=0.5)

# the camper: x along it, its cab at +x, its door side at +z
u = unit('camper', 44, dens=0.7); WH = 0xe8e7e2; o = dict(mud=0.7, chips=9, dirt=0.35, top=2.9)
side = [(-3.1, 0.52), (-3.1, 2.70), (-2.95, 2.92), (0.9, 2.95), (1.85, 2.92), (2.42, 2.35), (2.58, 1.95), (2.62, 1.28), (3.05, 1.05), (3.14, 0.75), (3.12, 0.48)]
def coach(f):
    c, h = painted_(f); X, Y = f.X, f.Y
    c = mix(c, rgb(0xb59bc4) * (1 + 0.03 * vn(X * 30, Y * 30, 2))[..., None], sm(0.012, 0.004, np.abs(Y - (1.22 + 0.10 * np.sin(X * 0.7))) - 0.07) * (X < 2.3)); c = mix(c, rgb(0x6f6d78), sm(0.012, 0.004, np.abs(Y - (1.08 + 0.10 * np.sin(X * 0.7))) - 0.018) * (X < 2.3))
    for x0, x1, y0, y1, k in ((-2.55, -1.35, 1.62, 2.20, 0.2), (-0.15, 0.55, 1.70, 2.20, 0.2), (1.35, 2.30, 1.34, 1.98, 0)):
        d = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y)); g = sm(0.0, 0.015, d); c = mix(c, rgb(0x55585e), sm(-0.045, -0.03, d)); c = mix(c, rgb(0x2b333e) * (0.7 + 0.6 * (Y - y0) / (y1 - y0))[..., None], g); f.r = np.where(g > 0.5, 0.08, f.r)
    if f.o.get('door'):
        for x0, x1, y0, y1 in ((-1.10, -0.42, 0.58, 2.42), (1.28, 2.42, 0.58, 2.06)):
            d = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y)); c = mix(c, c * 0.45, sm(0.012, 0.004, np.abs(d)))
    for x in (-1.9, 2.0): c = mix(c, rgb(0x242528), sm(0.50, 0.485, np.hypot(X - x, Y - 0.36)))
    return c, h
painted_ = kit.painted; kit.PAINT['coach'] = coach; kit.ROUGH['coach'] = 0.35
top = [q for q in side]; bot = [(x, 0.46) for x, _ in side]
xs = sorted({q[0] for q in side}); 
def upper(x):
    best = 0
    for (a, b), (c, d) in zip(side, side[1:]):
        if min(a, c) - 1e-6 <= x <= max(a, c) + 1e-6: best = max(best, b if abs(c - a) < 1e-6 else b + (d - b) * (x - a) / (c - a), d if abs(c - a) < 1e-6 else 0)
    return best
for sg in (1, -1): u.grid('coach', [[(x, 0.46, sg * 1.13) for x in xs], [(x, max(0.46, upper(x) - 0.08), sg * 1.13) for x in xs], [(x, upper(x), sg * 1.06) for x in xs]], WH, (0, 0.2, sg), o=dict(o, door=sg > 0))
u.grid('painted', [[(x, y, z) for x, y in side] for z in (1.06, -1.06)], WH, about=(0, 1.4, 0), o=dict(o, dirt=0.5), dens=0.8)
u.grid('window', [[(x, y, z) for z in (0.98 * k, -0.98 * k)] for x, y, k in ((2.632, 1.33, 1.0), (2.605, 1.95, 1.0), (2.462, 2.30, 0.96))], 0x445566, (1, 0.2, 0), dens=0.8)   # the windscreen
u.box('painted', 3.0, 3.2, 0.40, 0.62, -1.08, 1.08, 0x4a4d52, o=dict(mud=0.6), dens=0.6); u.box('painted', 3.06, 3.15, 0.66, 0.90, -0.55, 0.55, 0x33363b, o=dict(mud=0.2), dens=0.6)
for sg in (-1, 1): u.box('glass', 3.02, 3.13, 0.70, 0.92, sg * 0.66, sg * 1.02, 0xc9ced4); u.box('painted', -3.15, -3.09, 0.75, 1.15, sg * 0.85, sg * 1.02, 0x9c3a34, o=dict(mud=0.3, chips=9)); u.box('painted', 2.32, 2.50, 1.45, 1.80, sg * 1.16, sg * 1.36, 0x2d2f34, o=dict(mud=0, chips=9))
u.box('painted', -2.6, 0.7, 2.78, 2.90, 1.10, 1.22, 0xd3d4d3, o=dict(mud=0, chips=9, dirt=0.6), dens=0.6); u.box('painted', -0.9, 0.0, 2.95, 3.08, -0.4, 0.4, 0xd9d9d6, o=dict(mud=0, chips=9), dens=0.6); u.quad('window', (-3.105, 1.55, -0.6), (-3.105, 1.55, 0.6), (-3.105, 2.25, 0.6), (-3.105, 2.25, -0.6), 0x445566, (-1, 0, 0), o=dict(curtain=0.2))
u.box('flat', -3.0, 3.0, 0.38, 0.47, -1.0, 1.0, 0x2a2b2e, skip='u', dens=0.2)
for x in (-1.9, 2.0):
    for sg in (-1, 1): wheel(u, (x, 0.36, sg * 1.03), 'z', R=0.36, W=0.24, r=0.2, key='camw', faces=2, seg=14, col=0xb9bcc2, n=8)


# ---------------------------------------------------------------- the paddock
# a pop-up tent 3 by 3 m (the game draws each out to its size): its cloth, its frame, a wall
u = unit('tenttop', 51, dens=0.8, ground=False); n = 8; H0, H1 = 2.13, 2.92
def ty(x, z): d = max(abs(x), abs(z)) / 1.5; ridge = 1 - abs(abs(x) - abs(z)) / 1.5; return H0 + (H1 - H0) * (1 - d) ** 0.92 - 0.10 * math.sin(PI * min(1, d)) * (1 - max(0, ridge)) - 0.0
G = [-1.5 + 3 * k / n for k in range(n + 1)]
u.grid('canopy', [[(x, ty(x, z), z) for x in G] for z in reversed(G)], TINT, (0, 1, 0), smooth=True, back=True, o=dict(hips=1))
for ax, sg in (('z', 1), ('z', -1), ('x', 1), ('x', -1)):
    k = [(-1.5, 0), (-0.75, 0.012), (0, 0.0), (0.75, 0.014), (1.5, 0)]
    P = [[((x * sg, y, sg * (1.5 + d * (1 if y < 2 else 0))) if ax == 'z' else (sg * (1.5 + d * (1 if y < 2 else 0)), y, -x * sg)) for x, d in k] for y in (1.88, 2.14)]
    u.grid('canopy', P, TINT, (0, 0, sg) if ax == 'z' else (sg, 0, 0), back=True, key='valance', o=dict(hem=1.90), smooth=True)
u = unit('tentlegs', 52, dens=0.7)
for sx in (-1, 1):
    for sz in (-1, 1):
        u.box('steel', sx * 1.485, sx * 1.44, 0, 2.10, sz * 1.485, sz * 1.44, 0xb9bdc3, skip='ud', o=dict(rust=0.1, mud=0.4)); u.box('steel', sx * 1.53, sx * 1.40, 0, 0.012, sz * 1.53, sz * 1.40, 0x9a9fa6, dens=0.6); u.box('painted', sx * 1.50, sx * 1.425, 1.30, 1.42, sz * 1.50, sz * 1.425, 0x33363b, skip='ud', o=dict(mud=0, chips=9))
        u.box('concrete', sx * 1.62, sx * 1.32, 0.012, 0.11, sz * 1.62, sz * 1.32, 0x77757a, o=dict(mud=0.5, top=9), dens=0.6)                  # a weight round its foot
for sg in (-1, 1):
    for ax in (0, 1):
        for a, b in (((-1.45, 2.06), (0, 1.76)), ((-1.45, 1.76), (0, 2.06)), ((0, 2.06), (1.45, 1.76)), ((0, 1.76), (1.45, 2.06))):
            p = lambda q: (q[0], q[1], sg * 1.455) if ax == 0 else (sg * 1.455, q[1], q[0])
            u.bar('steel', p(a), p(b), 0.022, 0xb9bdc3, dens=0.4, o=dict(rust=0.1, mud=0))
u = unit('tentwall', 53, dens=0.7); u.quad('canopy', (-1.47, 0.03, 0), (1.47, 0.03, 0), (1.47, 1.92, 0), (-1.47, 1.92, 0), TINT, (0, 0, 1), back=True, o=dict(mud=0.7))
u = unit('table', 54, dens=0.9)                                      # a folding table 1.8 m long, two stools before it
u.box('painted', -0.9, 0.9, 0.715, 0.75, -0.36, 0.36, 0xe6e5df, o=dict(mud=0, chips=0.84, dirt=0.2, top=9))
for sx in (-1, 1):
    for sz in (-1, 1): u.tube('steel', [(sx * 0.62, 0.71, sz * 0.27), (sx * 0.74, 0.0, sz * 0.27)], 0.014, 5, 0x6d7177, dens=0.5)
    u.tube('steel', [(sx * 0.71, 0.16, -0.27), (sx * 0.71, 0.16, 0.27)], 0.012, 4, 0x6d7177, dens=0.4)
for x, z in ((-0.5, 0.78), (0.6, 0.74)):
    u.lathe('painted', x, z, [(0.17, 0.43), (0.175, 0.45), (0.16, 0.465), (0.0, 0.468)], 12, 0x4a4e57, o=dict(mud=0, chips=0.84), dens=0.8); u.lathe('painted', x, z, [(0.0, 0.43), (0.17, 0.43)], 12, 0x3a3d44, dens=0.3)
    for a in (0.8, 2.4, 3.9, 5.5): u.tube('steel', [(x + 0.11 * math.cos(a), 0.43, z + 0.11 * math.sin(a)), (x + 0.19 * math.cos(a), 0.0, z + 0.19 * math.sin(a))], 0.011, 4, 0x8d9298, dens=0.4)
u.box('painted', -0.55, -0.2, 0.75, 0.96, -0.2, 0.08, 0x4f6f98, o=dict(mud=0), dens=0.9); u.lathe('painted', 0.35, 0.05, [(0.045, 0.75), (0.045, 0.93), (0.02, 0.97), (0.0, 0.975)], 8, 0xc9b98f, o=dict(mud=0), dens=0.9)

# the white marquee, 15 by 10 m: five bays, a door in the middle of its front (+z), walls 2.6 m, a ridge at 4.2
u = unit('marquee', 55, dens=0.42); L, Wd, Hw, Hr = 15.0, 5.0, 2.6, 4.2; WHI = 0xe9e8e3
u.grid('marq', [[(x, y, Wd) for x in (-7.5, -1.2, 1.2, 7.5)] for y in (0.0, 2.3, Hw)], WHI, (0, 0, 1), holes=[(1, 0)], o=dict(off=1.5)); u.quad('marq', (7.5, 0, -Wd), (-7.5, 0, -Wd), (-7.5, Hw, -Wd), (7.5, Hw, -Wd), WHI, (0, 0, -1), o=dict(off=1.5))
u.quad('flat', (-1.2, 0, Wd - 0.35), (1.2, 0, Wd - 0.35), (1.2, 2.3, Wd - 0.35), (-1.2, 2.3, Wd - 0.35), 0x4b4850, (0, 0, 1), dens=0.4)
for sg in (-1, 1): u.tube('canopy', [(sg * 1.27, 0.05, Wd + 0.05), (sg * 1.24, 2.3, Wd + 0.03)], [0.13, 0.09], 8, WHI, dens=0.8, o=dict(mud=0.8)); u.quad('canopy', (sg * 1.2, 0, Wd), (sg * 1.2, 0, Wd - 0.35), (sg * 1.2, 2.3, Wd - 0.35), (sg * 1.2, 2.3, Wd), WHI, (-sg, 0, 0), dens=0.4)
for sg in (-1, 1): u.grid('marq', [[(sg * 7.5, 0, -z * sg) for z in (-5.0, 0, 5.0)], [(sg * 7.5, Hw, -z * sg) for z in (-5.0, 0, 5.0)], [(sg * 7.5, y, -z * sg) for z, y in ((-5.0, Hw), (0, Hr), (5.0, Hw))]], WHI, (sg, 0, 0), key='gable', o=dict(win=0))
sag = lambda x: 0.07 * math.sin(PI * (((x + 7.5) / 3.0) % 1.0)) ** 2
rx = [-7.65] + [-7.5 + 0.75 * k for k in range(21)] + [7.65]
def roof(f):
    c, h = canopy(f); x = np.mod(f.X + 90 + 1.5, 3.0) - 1.5; fr = np.abs(np.abs(x) - 1.5); c = mix(c, c * 0.86, sm(0.10, 0.05, fr) * 0.7); c = mix(c, c * rgb(0xcfcac2), sm(0.5, 0.85, vn(f.X * 7, f.Z * 0.5, 5)) * sm(1.0, 5.2, np.abs(f.Z)) * 0.7); return c, h
kit.PAINT['roof'] = roof; kit.ROUGH['roof'] = 0.7
u.grid('roof', [[(x, Hr + 0.02 - (Hr - Hw) * abs(z) / 5.15 - (sag(x) * (1 if 0 < abs(z) < 5.1 else 0.0)), z) for x in rx] for z in (5.15, 3.4, 1.7, 0, -1.7, -3.4, -5.15)], WHI, (0, 1, 0), smooth=True)
for sg in (-1, 1): u.grid('canopy', [[(x, y, sg * 5.16) for x in (-7.65, 7.65)] for y in (Hw - 0.24, Hw + 0.02)], WHI, (0, 0, sg), dens=0.6, o=dict(hem=Hw - 0.21))
for k in range(6):
    for sg in (-1, 1): x = -7.5 + 3 * k; u.bar('steel', (x, 2.3, sg * 5.05), (x, 0.0, sg * 6.0), 0.025, 0xb9bdc3, dens=0.3, o=dict(mud=0)); u.box('concrete', x - 0.18, x + 0.18, 0, 0.34, sg * 5.05, sg * 5.35, 0x8b8a8c, dens=0.5, o=dict(top=9))
lo = unit('marquee.lo', ground=False)
for sg in (-1, 1): lo.quad('marq', (-7.5 * sg, 0, Wd * sg), (7.5 * sg, 0, Wd * sg), (7.5 * sg, Hw, Wd * sg), (-7.5 * sg, Hw, Wd * sg), WHI, (0, 0, sg), key='mqlo', dens=0.5); lo.grid('marq', [[(sg * 7.5, 0, -z * sg) for z in (-5.0, 0, 5.0)], [(sg * 7.5, Hw, -z * sg) for z in (-5.0, 0, 5.0)], [(sg * 7.5, y, -z * sg) for z, y in ((-5.0, Hw), (0, Hr), (5.0, Hw))]], WHI, (sg, 0, 0), key='gable')
lo.grid('roof', [[(x, y, z) for x in (-7.65, 7.65)] for z, y in ((5.15, Hw), (0, Hr), (-5.15, Hw))], WHI, (0, 1, 0), key='mqlor', dens=0.4)


# ---------------------------------------------------------------- the pit lane's things (their front at +z)
u = unit('trolley', 61, dens=0.9)                                    # two rows of tyres on a rack with castors
for z in (-0.24, 0.24):
    for y in (0.24, 0.93): u.tube('painted', [(-0.7, y, z), (0.7, y, z)], 0.02, 6, 0x5c6168, dens=0.5, o=dict(mud=0))
for sx in (-0.7, 0.7):
    for z in (-0.24, 0.24): u.box('painted', sx - 0.02, sx + 0.02, 0.14, 1.62, z - 0.02, z + 0.02, 0x5c6168, skip='d', dens=0.5, o=dict(mud=0.2)); u.box('rubber', sx - 0.02, sx + 0.02, 0, 0.12, z - 0.055, z + 0.055, 0x2a2b2e, dens=0.5, o=dict(mud=0.4))
    u.box('painted', sx - 0.02, sx + 0.02, 1.58, 1.62, -0.24, 0.24, 0x5c6168, dens=0.4, o=dict(mud=0)); u.box('painted', sx - 0.02, sx + 0.02, 0.14, 0.18, -0.24, 0.24, 0x5c6168, dens=0.4, o=dict(mud=0))
for i in range(4):
    for y in (0.58, 1.27): wheel(u, (-0.48 + i * 0.32, y, 0), 'x', faces=2, key='slick')
lo = unit('trolley.lo', ground=False)
for sx in (-0.7, 0.7):
    for z in (-0.24, 0.24): lo.box('painted', sx - 0.02, sx + 0.02, 0.0, 1.62, z - 0.02, z + 0.02, 0x5c6168, skip='ud', dens=0.3)
for i in range(4):
    for y in (0.58, 1.27): wheel(lo, (-0.48 + i * 0.32, y, 0), 'x', faces=1 if i < 3 else 2, seg=8, simple=True, key='slicklo')
def chest(name, seed):
    u = unit(name, seed, dens=1.1); x, z = 0.525, 0.25; o = dict(mud=0, chips=0.80, dirt=0.2, top=9)
    ys = [0.13, 0.36, 0.55, 0.70, 0.83, 0.96]
    def drawers(f):
        c, h = kit.painted(f); d = np.full(f.Y.shape, 9.0)
        for y in ys: d = np.minimum(d, np.abs(f.Y - y))
        c = mix(c, c * 0.35, sm(0.006, 0.003, d)); lip = np.zeros(f.Y.shape)
        for y in ys[1:]: lip = np.maximum(lip, sm(0.022, 0.018, np.abs(f.Y - (y - 0.032))))
        c = mix(c, rgb(0xc9cdd2), lip * sm(0.50, 0.49, np.abs(f.X)) * 0.9); c = mix(c, c * 0.4, sm(0.004, 0.0, np.abs(f.Y - 0)) * 0); return c, h
    kit.PAINT['drawers'] = drawers; kit.ROUGH['drawers'] = 0.32
    u.quad('drawers', (-x, 0.12, z), (x, 0.12, z), (x, 0.99, z), (-x, 0.99, z), TINT, (0, 0, 1), o=o); u.box('painted', -x, x, 0.12, 0.99, -z, z, TINT, skip='fud', o=o, dens=0.6)
    u.box('rubber', -x - 0.01, x + 0.01, 0.99, 1.03, -z - 0.01, z + 0.01, 0x33353a, skip='', o=dict(mud=0), dens=0.7); u.tube('steel', [(x + 0.01, 0.80, -0.19), (x + 0.07, 0.80, -0.17), (x + 0.07, 0.80, 0.17), (x + 0.01, 0.80, 0.19)], 0.013, 5, 0xb9bdc3, o=dict(mud=0), dens=0.6)
    for sx in (-0.43, 0.43):
        for sz in (-0.18, 0.18): u.box('rubber', sx - 0.02, sx + 0.02, 0.0, 0.10, sz - 0.05, sz + 0.05, 0x2a2b2e, o=dict(mud=0.2), dens=0.5); u.box('steel', sx - 0.035, sx + 0.035, 0.09, 0.12, sz - 0.05, sz + 0.05, 0x8d929b, dens=0.4)
    u.box('painted', -0.35, -0.05, 1.03, 1.06, -0.08, 0.12, 0x6d7177, o=dict(mud=0), dens=0.8); u.lathe('painted', 0.25, -0.05, [(0.035, 1.03), (0.035, 1.16), (0.012, 1.20), (0.0, 1.205)], 7, 0xc4b27c, o=dict(mud=0), dens=0.9)
chest('chest', 62)
u = unit('jack', 63, dens=1.3); RD = 0xa9473c; o = dict(chips=0.72, mud=0.2, top=9)   # a low trolley jack, its handle towards +z
for sx in (-0.13, 0.13): u.grid('painted', [[(sx + d, 0.045, z) for z in (-0.42, 0.40)] for d in (0,)] + [[(sx, 0.155, -0.30), (sx, 0.135, 0.36)]], RD, (math.copysign(1, sx), 0, 0), back=True, o=o)
u.box('painted', -0.13, 0.13, 0.09, 0.14, -0.05, 0.36, RD, o=o); u.bar('painted', (0, 0.12, 0.10), (0, 0.17, -0.34), 0.09, RD, o=o, h=0.05); u.lathe('steel', 0, -0.34, [(0.065, 0.165), (0.07, 0.19), (0.05, 0.195), (0, 0.19)], 10, 0x8d929b, dens=0.7)
for z, x in ((-0.38, 0.17), (0.36, 0.15)):
    for sg in (-1, 1): cylinder(u, 'steel', (sg * (x - 0.03), 0.055, z), (sg * (x + 0.02), 0.055, z), 0.055, 8, 0x7b8088, dens=0.6, o=dict(mud=0.3))
u.tube('steel', [(0, 0.14, 0.34), (0, 0.62, 0.92)], 0.016, 6, 0xc3c7cc, o=dict(mud=0, rust=0.1)); u.tube('rubber', [(0, 0.60, 0.90), (0, 0.75, 1.08)], 0.021, 6, 0x2f3034, o=dict(mud=0), dens=0.7)
u = unit('can', 64, dens=1.5); o = dict(mud=0.2, chips=9, dirt=0.3, top=0.42)    # a fuel can
u.grid('painted', [[(x * k, y, z) for x, z in ((-0.17, 0.085), (0.17, 0.085), (0.18, 0.05), (0.18, -0.05), (0.17, -0.085), (-0.17, -0.085), (-0.18, -0.05), (-0.18, 0.05), (-0.17, 0.085))] for y, k in ((0.0, 0.98), (0.02, 1.0), (0.34, 1.0), (0.38, 0.95))], TINT, about=(0, 0.2, 0), smooth=False, o=o)
u.quad('painted', (-0.161, 0.38, 0.085), (0.161, 0.38, 0.085), (0.161, 0.38, -0.085), (-0.161, 0.38, -0.085), TINT, (0, 1, 0), o=dict(mud=0, chips=9)); u.tube('painted', [(-0.11, 0.38, 0), (-0.09, 0.45, 0), (0.05, 0.45, 0), (0.07, 0.38, 0)], 0.016, 6, TINT, o=dict(mud=0, chips=9)); u.lathe('painted', 0.13, 0, [(0.028, 0.38), (0.028, 0.43), (0, 0.435)], 8, 0x35373c, o=dict(mud=0))
u = unit('ext', 65, dens=1.6); u.lathe('painted', 0, 0, [(0.075, 0.0), (0.085, 0.02), (0.085, 0.44), (0.07, 0.50), (0.03, 0.54), (0.022, 0.57)], 10, 0xb23c33, o=dict(mud=0.3, chips=0.8, top=9))
u.box('painted', -0.03, 0.08, 0.57, 0.60, -0.018, 0.018, 0x2a2b2e, o=dict(mud=0)); u.box('painted', -0.03, 0.09, 0.615, 0.635, -0.014, 0.014, 0x2a2b2e, o=dict(mud=0)); u.tube('rubber', [(-0.03, 0.585, 0), (-0.11, 0.52, 0), (-0.115, 0.20, 0), (-0.10, 0.12, 0)], 0.012, 5, 0x26272a, o=dict(mud=0)); u.quad('painted', (-0.04, 0.22, 0.086), (0.04, 0.22, 0.086), (0.04, 0.38, 0.086), (-0.04, 0.38, 0.086), 0xe6e3da, (0, 0, 1), o=dict(mud=0, chips=9))
# the scissor lift: platforms 1.05 m up, the car lengthways along x
u = unit('lift', 66, dens=0.8); UP = 1.05; BLL = 0x5f7698; o = dict(chips=0.72, mud=0.25, top=9)
for sg in (-1, 1):
    z = sg * 0.62; u.box('painted', -0.95, 0.95, 0.0, 0.075, z - 0.26, z + 0.26, 0x565f6d, o=o); u.box('painted', -0.95, 0.95, UP - 0.09, UP, z - 0.275, z + 0.275, BLL, o=o)
    for k in range(3): u.box('rubber', -0.8 + k * 0.62, -0.5 + k * 0.62, UP, UP + 0.02, z - 0.14, z + 0.14, 0x2f3034, skip='d', o=dict(mud=0))
    for x0, x1 in ((-0.82, 0.82), (0.82, -0.82)): u.bar('painted', (x0, 0.10, z + (0.12 if x0 < 0 else -0.12)), (x1, UP - 0.12, z + (0.12 if x0 < 0 else -0.12)), 0.075, 0x8595ab, o=o, h=0.09, dens=0.8)
    cylinder(u, 'steel', (0, (UP) / 2, z - 0.2), (0, UP / 2, z + 0.2), 0.03, 8, 0x9a9fa6, dens=0.6, o=dict(mud=0)); u.tube('steel', [(-0.45, 0.16, z), (0.22, 0.70, z)], 0.032, 8, 0xb9bdc3, dens=0.6, o=dict(mud=0, rust=0.1))
    for x in (-0.98, 0.98): u.quad('painted', (x, UP - 0.09, z + 0.275 * math.copysign(1, x)), (x, UP - 0.09, z - 0.275 * math.copysign(1, x)), (x * 1.16, UP - 0.16, z - 0.275 * math.copysign(1, x)), (x * 1.16, UP - 0.16, z + 0.275 * math.copysign(1, x)), BLL, (0, -1, 0), back=True, o=o, dens=0.5)
u = unit('power', 67, dens=1.0); u.box('painted', -0.2, 0.2, 0.05, 1.0, -0.18, 0.18, 0x5f7698, o=dict(mud=0.3, chips=0.76, top=1.0)); u.box('painted', -0.15, 0.15, 0.68, 0.90, 0.18, 0.20, 0x2f3237, o=dict(mud=0))
for x, c in ((-0.09, 0x4f9a63), (0.0, 0xc2a13b), (0.09, 0xa9473c)): u.box('painted', x - 0.025, x + 0.025, 0.76, 0.81, 0.20, 0.215, c, o=dict(mud=0, chips=9))
u.tube('rubber', [(0.0, 0.2, 0.17), (0.03, 0.03, 0.4), (-0.05, 0.03, 1.05)], 0.02, 5, 0x26272a, o=dict(mud=0), dens=0.5)
u = unit('pitboard', 68, dens=1.2)
u.tube('steel', [(0, 0.05, 0), (0, 1.25, 0)], 0.018, 6, 0x9a9fa6, o=dict(mud=0))
for a in (0.5, 2.6, 4.7): u.tube('steel', [(0, 0.30, 0), (0.32 * math.cos(a), 0.0, 0.32 * math.sin(a))], 0.013, 5, 0x9a9fa6, dens=0.6, o=dict(mud=0))
def lap(f):
    c = np.broadcast_to(rgb(0x26282d), f.S.shape + (3,)) * (0.95 + 0.1 * vn(f.S * 40, f.T * 40, 3))[..., None]
    row = np.floor(f.T / 0.205); y = f.T / 0.205 - row; k = np.floor(f.S / 0.128); x = f.S / 0.128 - k                     # figures hung on three rails
    lit = (_lat(k, row, 5) > 0.30) & (x > 0.14) & (x < 0.86) & (y > 0.13) & (y < 0.87); seg = (np.abs(y - 0.5) < 0.09) * (_lat(k, row, 7) > 0.4) + (y > 0.75) * (_lat(k, row, 8) > 0.35) + (y < 0.25) * (_lat(k, row, 9) > 0.35) + (x < 0.34) * (_lat(k, row, 10) > 0.4) + (x > 0.66)
    c = np.where((lit & (seg > 0))[..., None], np.where((row == 1)[..., None], rgb(0xe3c45a), rgb(0xe6e3da)), c); c = mix(c, c * 0.5, sm(0.012, 0.004, np.abs(np.mod(f.T, 0.205)))); return c, np.zeros(f.S.shape)
kit.PAINT['lap'] = lap; u.quad('lap', (-0.45, 1.24, 0.02), (0.45, 1.24, 0.02), (0.45, 1.86, 0.02), (-0.45, 1.86, 0.02), 0x26282d, (0, 0, 1)); u.box('painted', -0.46, 0.46, 1.23, 1.87, -0.02, 0.018, 0x3a3d42, skip='f', o=dict(mud=0), dens=0.6)
u = unit('chair', 69, dens=1.1); CH = 0x46506a                      # a folding chair, looking to +z
u.grid('cloth', [[(-0.24, 0.44, 0.24), (0, 0.41, 0.24), (0.24, 0.44, 0.24)], [(-0.24, 0.43, 0), (0, 0.38, 0), (0.24, 0.43, 0)], [(-0.24, 0.42, -0.2), (0, 0.38, -0.2), (0.24, 0.42, -0.2)]], CH, (0, 1, 0), back=True, smooth=True, o=dict(wide=0.5)); u.grid('cloth', [[(-0.24, 0.62, -0.23), (0, 0.61, -0.26), (0.24, 0.62, -0.23)], [(-0.24, 0.94, -0.30), (0, 0.93, -0.33), (0.24, 0.94, -0.30)]], CH, (0, 0, 1), back=True, smooth=True, o=dict(wide=0.5))
for sg in (-1, 1): u.tube('steel', [(sg * 0.25, 0.0, 0.26), (sg * 0.25, 0.44, -0.18), (sg * 0.25, 0.96, -0.31)], 0.012, 5, 0x9aa0a6, dens=0.6, o=dict(mud=0)); u.tube('steel', [(sg * 0.25, 0.0, -0.26), (sg * 0.25, 0.45, 0.24), (sg * 0.25, 0.64, 0.24)], 0.012, 5, 0x9aa0a6, dens=0.6, o=dict(mud=0)); u.box('painted', sg * 0.27, sg * 0.22, 0.64, 0.665, -0.22, 0.26, 0x33363b, o=dict(mud=0), dens=0.6)


# ---------------------------------------------------------------- the marshals' posts (their front to the track at +z, along it x)
HUT, HL, HD, HH, SILL, LINT, T = 0x8d5d62, 0.95, 0.70, 2.25, 1.05, 1.95, 0.06
def planks(u, a, b, y0, y1, n, dx, dz, o=None):
    """Boards laid flat one over another from a to b (x, z), y0 to y1, each a little off the next; n: the way they look."""
    k, y = 0, y0; sd = u.seed
    while y < y1 - 0.03:
        h = min(0.15, y1 - y); t = 0.010 + 0.007 * float(_lat(np.array([k * 1.0]), np.array([dx * 3.0 + dz]), sd)[0])
        p = lambda q, d, yy: (q[0] + n[0] * d, yy, q[1] + n[1] * d)
        u.grid('wood', [[p(a, 0, y + 0.004), p(b, 0, y + 0.004)], [p(a, t, y + 0.006), p(b, t, y + 0.006)], [p(a, t, y + h - 0.012), p(b, t, y + h - 0.012)], [p(a, 0, y + h - 0.008), p(b, 0, y + h - 0.008)]], HUT, (n[0], 0, n[1]), dens=1.0, o=dict(w=0.4, grey=0.12, mud=0.35, **(o or {})))
        y += h; k += 1
u = unit('mhut', 71, dens=0.9); FR = 0xe3e0d8; F0 = 0.17
u.box('concrete', -HL - 0.45, HL + 0.45, -0.1, F0, -HD - 0.3, HD + 0.3, 0xa9a69f, o=dict(top=9, mud=0.6), dens=0.8)
f0 = F0
planks(u, (HL - T, -HD), (-HL + T, -HD), f0, f0 + HH, (0, -1), 1, 0)
for sg in (-1, 1): planks(u, (sg * HL, sg * (HD - T)), (sg * HL, -sg * (HD - T)), f0, f0 + HH, (sg, 0), 2, sg)
planks(u, (-HL + T, HD), (HL - T, HD), f0, f0 + SILL, (0, 1), 3, 0); planks(u, (-HL + T, HD), (HL - T, HD), f0 + LINT, f0 + HH, (0, 1), 4, 0)
# (inside: dark boards, a bench, a radio and a flag against the back)
u.quad('wood', (-HL + 0.05, f0, -HD + 0.05), (HL - 0.05, f0, -HD + 0.05), (HL - 0.05, f0 + HH, -HD + 0.05), (-HL + 0.05, f0 + HH, -HD + 0.05), 0x6d5550, (0, 0, 1), dens=0.6, o=dict(w=0.15, mud=0))
for sg in (-1, 1): u.quad('wood', (sg * (HL - 0.05), f0, -HD), (sg * (HL - 0.05), f0, HD), (sg * (HL - 0.05), f0 + HH, HD), (sg * (HL - 0.05), f0 + HH, -HD), 0x6d5550, (-sg, 0, 0), dens=0.5, o=dict(w=0.15, mud=0))
u.quad('wood', (-HL + T, f0, HD - 0.05), (HL - T, f0, HD - 0.05), (HL - T, f0 + SILL, HD - 0.05), (-HL + T, f0 + SILL, HD - 0.05), 0x6d5550, (0, 0, -1), dens=0.3, o=dict(w=0.15, mud=0)); u.quad('flat', (-HL, f0 + 0.005, HD), (HL, f0 + 0.005, HD), (HL, f0 + 0.005, -HD), (-HL, f0 + 0.005, -HD), 0x5a5048, (0, 1, 0), dens=0.3)
u.box('wood', -HL + 0.06, HL - 0.06, f0 + 0.92, f0 + 0.95, HD - 0.40, HD - 0.06, 0x8b7358, o=dict(mud=0), dens=0.6); u.box('painted', -0.55, -0.40, f0 + 0.95, f0 + 1.18, HD - 0.30, HD - 0.20, 0x2c2e33, o=dict(mud=0), dens=0.8); u.box('cloth', 0.30, 0.75, f0 + 1.25, f0 + 1.75, -HD + 0.06, -HD + 0.08, 0xc9b356, dens=0.8, o=dict(wide=0.5))
for sx in (-1, 1):
    for sz in (-1, 1): u.box('painted', sx * (HL + 0.02), sx * (HL - 0.10), f0, f0 + HH, sz * (HD + 0.02), sz * (HD - 0.10), FR, skip='ud', o=dict(mud=0.35, chips=0.74, top=f0 + HH))
u.box('painted', -HL, HL, f0 + SILL - 0.03, f0 + SILL + 0.02, HD - 0.06, HD + 0.08, FR, o=dict(mud=0, chips=0.74, top=9)); u.box('painted', -HL + 0.1, HL - 0.1, f0 + LINT - 0.05, f0 + LINT, HD - 0.05, HD + 0.03, FR, o=dict(mud=0, chips=0.74, top=9), dens=0.8)
u.grid('rubber', [[(x, f0 + HH + 0.02 + 0.09 * (z + HD + 0.28) / (2 * HD + 0.66), z) for x in (-HL - 0.18, HL + 0.18)] for z in (HD + 0.38, -HD - 0.28)], 0x55565b, (0, 1, 0), o=dict(mud=0, rows=(), top=9), dens=0.7)
for z, y in ((HD + 0.38, 0.11), (-HD - 0.28, 0.02)): u.box('painted', -HL - 0.19, HL + 0.19, f0 + HH + y - 0.09, f0 + HH + y + 0.012, z - 0.012, z + 0.012, FR, o=dict(mud=0, chips=0.74, top=9), dens=0.8)
for sg in (-1, 1): u.grid('painted', [[(sg * (HL + 0.18), f0 + HH + y - 0.09, z) for z, y in ((HD + 0.38, 0.11), (-HD - 0.28, 0.02))], [(sg * (HL + 0.18), f0 + HH + y + 0.012, z) for z, y in ((HD + 0.38, 0.11), (-HD - 0.28, 0.02))]], FR, (sg, 0, 0), o=dict(mud=0, chips=0.74, top=9), dens=0.8)
u.grid('wood', [[(x, f0 + HH - 0.06 + 0.09 * (z + HD + 0.28) / (2 * HD + 0.66), z) for x in (-HL - 0.17, HL + 0.17)] for z in (HD + 0.37, -HD - 0.27)], 0x8b7a68, (0, -1, 0), o=dict(mud=0), dens=0.4)
lo = unit('mhut.lo', ground=False)
lo.box('wood', -HL, HL, f0, f0 + SILL, -HD, HD, HUT, skip='ud', dens=0.3, o=dict(w=0.15)); lo.box('wood', -HL, HL, f0 + SILL, f0 + LINT, -HD, HD - 0.3, 0x59423f, skip='ud', dens=0.2, o=dict(w=0.15)); lo.box('wood', -HL, HL, f0 + LINT, f0 + HH, -HD, HD, HUT, skip='ud', dens=0.3, o=dict(w=0.15)); lo.box('painted', -HL - 0.18, HL + 0.18, f0 + HH - 0.03, f0 + HH + 0.1, -HD - 0.28, HD + 0.38, 0x77757a, dens=0.2); lo.box('concrete', -HL - 0.45, HL + 0.45, 0, F0, -HD - 0.3, HD + 0.3, 0xa9a69f, dens=0.2)
for sx in (-1, 1): lo.box('painted', sx * (HL + 0.02), sx * (HL - 0.10), f0, f0 + HH, HD - 0.10, HD + 0.02, FR, skip='udb', dens=0.2)
# the open shelter
u = unit('mopen', 72, dens=0.9); o = dict(rust=0.35, mud=0.4)
u.box('concrete', -HL - 0.45, HL + 0.45, -0.1, F0, -HD - 0.3, HD + 0.3, 0xa9a69f, o=dict(top=9, mud=0.6), dens=0.8)
for sx in (-1, 1):
    for sz in (-1, 1): x, z = sx * (HL - 0.05), sz * (HD - 0.05); u.box('steel', x - 0.035, x + 0.035, f0, f0 + HH, z - 0.035, z + 0.035, 0x8d929b, skip='ud', o=o, dens=0.8); u.box('steel', x - 0.08, x + 0.08, f0, f0 + 0.012, z - 0.08, z + 0.08, 0x858a92, dens=0.6, o=o)
planks(u, (HL - 0.09, -HD + 0.02), (-HL + 0.09, -HD + 0.02), f0 + 0.05, f0 + 1.10, (0, -1), 1, 0); planks(u, (-HL + 0.09, -HD + 0.06), (HL - 0.09, -HD + 0.06), f0 + 0.05, f0 + 1.10, (0, 1), 2, 0)
for y in (0.5, 1.0): u.tube('steel', [(-HL + 0.05, f0 + y, HD - 0.05), (HL - 0.05, f0 + y, HD - 0.05)], 0.021, 6, 0x9a9fa6, o=dict(rust=0.3, mud=0))
u.box('wood', -HL + 0.12, HL - 0.12, f0 + 0.42, f0 + 0.46, -HD + 0.10, -HD + 0.42, 0x8b7358, o=dict(mud=0), dens=0.7)
for x in (-0.6, 0.6): u.box('wood', x - 0.03, x + 0.03, f0, f0 + 0.42, -HD + 0.14, -HD + 0.38, 0x8b7358, skip='ud', o=dict(mud=0.3), dens=0.5)
u.box('painted', -HL - 0.2, HL + 0.2, f0 + HH, f0 + HH + 0.09, -HD - 0.18, HD + 0.42, 0x9c5a58, skip='ud', o=dict(mud=0, chips=0.70, top=f0 + HH + 0.09)); u.quad('sheet', (-HL - 0.2, f0 + HH + 0.085, HD + 0.42), (HL + 0.2, f0 + HH + 0.085, HD + 0.42), (HL + 0.2, f0 + HH + 0.085, -HD - 0.18), (-HL - 0.2, f0 + HH + 0.085, -HD - 0.18), 0xb3b6ba, (0, 1, 0), o=dict(rib=0.2, axis='s', mud=0, dirt=0, top=9), dens=0.7); u.quad('sheet', (-HL - 0.2, f0 + HH + 0.02, HD + 0.42), (HL + 0.2, f0 + HH + 0.02, HD + 0.42), (HL + 0.2, f0 + HH + 0.02, -HD - 0.18), (-HL - 0.2, f0 + HH + 0.02, -HD - 0.18), 0x9da1a6, (0, -1, 0), o=dict(rib=0.2, axis='s', mud=0, dirt=0, top=9), dens=0.4)
for z in (-HD + 0.05, HD - 0.05): u.box('steel', -HL - 0.15, HL + 0.15, f0 + HH - 0.07, f0 + HH, z - 0.03, z + 0.03, 0x8d929b, skip='', o=dict(rust=0.3, mud=0), dens=0.6)
# the pole and the panel's housing (the lamps' face is the game's, 6 mm before it)
u = unit('mpole', 73, dens=1.0)
u.box('steel', -0.045, 0.045, 0.0, 3.75, -0.045, 0.045, 0x9a9fa6, skip='d', o=dict(rust=0.25, mud=0.5)); u.box('steel', -0.13, 0.13, 0.17, 0.19, -0.13, 0.13, 0x8d929b, o=dict(rust=0.6, mud=0.5), dens=0.7)
y = 0.17 + 3.0; u.box('painted', -0.53, 0.53, y - 0.49, y + 0.49, 0.02, 0.16, 0x25262b, o=dict(mud=0, chips=0.82, dirt=0.2, top=y + 0.49)); u.box('painted', -0.56, 0.56, y + 0.47, y + 0.49, 0.02, 0.30, 0x25262b, o=dict(mud=0, chips=0.82), dens=0.8)
for sg in (-1, 1): u.grid('painted', [[(sg * 0.55, y - 0.30, 0.16), (sg * 0.55, y - 0.30, 0.161)], [(sg * 0.55, y + 0.48, 0.16), (sg * 0.55, y + 0.48, 0.30)]], 0x25262b, (sg, 0, 0), back=True, o=dict(mud=0), dens=0.6)
for k in range(5): u.box('steel', -0.40, 0.40, y - 0.32 + k * 0.15, y - 0.27 + k * 0.15, -0.005, 0.02, 0x3a3c41, dens=0.5, o=dict(mud=0, rust=0))
for q in (y - 0.3, y + 0.3): u.box('steel', -0.09, 0.09, q - 0.04, q + 0.04, -0.06, 0.03, 0x8d929b, dens=0.6, o=dict(mud=0, rust=0.4))
u.tube('rubber', [(0.05, y - 0.2, -0.03), (0.06, 1.3, -0.05), (0.05, 0.95, -0.05)], 0.012, 5, 0x26272a, o=dict(mud=0), dens=0.5); u.box('painted', -0.13, 0.13, 0.95, 1.35, -0.19, -0.045, 0xb9bcc0, o=dict(mud=0.1, chips=0.78, top=1.35))
lo = unit('mpole.lo', ground=False); lo.box('steel', -0.045, 0.045, 0.0, 3.75, -0.045, 0.045, 0x9a9fa6, skip='d', dens=0.2); lo.box('painted', -0.53, 0.53, y - 0.49, y + 0.49, 0.02, 0.16, 0x25262b, dens=0.2)


# ---------------------------------------------------------------- the way in and the first hairpin
WOOD = 0x9c9187
for nm, H1, sd in (('plank0', 1.66, 81), ('plank1', 1.66, 82), ('plankh0', 2.36, 83), ('plankh1', 2.36, 84)):   # 2.64 m of planks between two posts, a unit's front to the tyres
    u = unit(nm, sd, dens=0.8, near=[(0, 0, 0.06, H1), (2.64, 0, 0.06, H1)]); rnd = np.random.default_rng(sd); y = 0.05; k = 0
    while y < H1 - 0.05:
        h = min(rnd.uniform(0.20, 0.29), H1 - y); a, b = rnd.uniform(-0.012, 0.012, 2); t = 0.045; d = rnd.uniform(-0.008, 0.01); c = int(rgb(WOOD)[0] * 255); tone = rnd.uniform(0.80, 1.08); col = tuple(min(255, int(v * tone * 255)) for v in rgb(WOOD)); hx = (col[0] << 16) | (col[1] << 8) | col[2]
        for sg in (1, -1): u.quad('wood', (0.0, y + a, sg * t / 2 + d), (2.64, y + b, sg * t / 2 + d), (2.64, y + b + h - 0.025, sg * t / 2 + d), (0.0, y + a + h - 0.025, sg * t / 2 + d), hx, (0, 0, sg), o=dict(w=0.6, grey=0.75, mud=0.5, bolts=[(0.05, y + h * 0.3, 0.006), (0.05, y + h * 0.7, 0.006), (2.59, y + h * 0.3, 0.006), (2.59, y + h * 0.7, 0.006)]))
        u.quad('wood', (0.0, y + a + h - 0.025, t / 2 + d), (2.64, y + b + h - 0.025, t / 2 + d), (2.64, y + b + h - 0.025, -t / 2 + d), (0.0, y + a + h - 0.025, -t / 2 + d), hx, (0, 1, 0), dens=0.5, o=dict(w=0.6, grey=0.85, mud=0))
        y += h; k += 1
    lo = unit(nm + '.lo', ground=False)
    for sg in (1, -1): lo.quad('wood', (0, 0.05, 0.02 * sg), (2.64, 0.05, 0.02 * sg), (2.64, H1, 0.02 * sg), (0, H1, 0.02 * sg), WOOD, (0, 0, sg), key='planklo' + ('h' if H1 > 2 else ''), dens=0.5, o=dict(w=0.27, grey=0.75))
u = unit('ppost', 85, dens=0.8); u.box('wood', -0.065, 0.065, -0.25, 1.0, -0.065, 0.065, 0x857a70, o=dict(w=0.4, along='t', grey=0.8, mud=0.6))     # (a metre high: the game sets how high)
u.g[-1]['o'] = dict(w=0.4, along='s', grey=0.8, mud=0)
# the direction pylon: white, its slanted top red (high to the left as one stands before it), on two feet
PW, PT, LO, HI, RD0 = 1.1, 0.16, 5.9, 6.75, 5.4; F = 0.25
u = unit('pylon', 86, dens=0.6)
def pyl(f):
    c, h = kit.painted(f); y = f.Y - F
    c = mix(c, rgb(0xb9524a) * (1 + 0.06 * (fbm(f.X * 3, f.Y * 3, 3, 3) - 0.5))[..., None], sm(RD0 - 0.004, RD0 + 0.004, y)); 
    for q in (1.35, 2.7, 4.05): c = mix(c, c * 0.55, sm(0.006, 0.003, np.abs(y - q)))
    return c, h
kit.PAINT['pyl'] = pyl; kit.ROUGH['pyl'] = 0.4; o = dict(chips=0.88, dirt=0.25, top=F + LO, mud=0.4)
u.grid('pyl', [[(-PW, F, PT), (PW, F, PT)], [(-PW, F + LO, PT), (PW, F + LO, PT)], [(-PW, F + HI, PT), (PW, F + LO + 0.001, PT)]], 0xf6f5f1, (0, 0, 1), o=o); u.grid('pyl', [[(PW, F, -PT), (-PW, F, -PT)], [(PW, F + LO, -PT), (-PW, F + LO, -PT)], [(PW, F + LO + 0.001, -PT), (-PW, F + HI, -PT)]], 0xf6f5f1, (0, 0, -1), o=o)
u.quad('pyl', (-PW, F, -PT), (-PW, F, PT), (-PW, F + HI, PT), (-PW, F + HI, -PT), 0xf0efea, (-1, 0, 0), o=o); u.quad('pyl', (PW, F, PT), (PW, F, -PT), (PW, F + LO, -PT), (PW, F + LO, PT), 0xf0efea, (1, 0, 0), o=o); u.quad('pyl', (-PW, F + HI, PT), (PW, F + LO, PT), (PW, F + LO, -PT), (-PW, F + HI, -PT), 0xf0efea, (0, 1, 0), o=o, dens=0.5); u.quad('flat', (-PW, F, PT), (PW, F, PT), (PW, F, -PT), (-PW, F, -PT), 0x6d6f73, (0, -1, 0), dens=0.3)
for x in (-0.75, 0.75): u.box('steel', x - 0.07, x + 0.07, 0.05, F + 0.02, -0.11, 0.11, 0x8d929b, o=dict(rust=0.5))
u.box('concrete', -1.35, 1.35, -0.1, 0.09, -0.4, 0.4, 0xa9a69f, o=dict(top=9, mud=0.7))
for k in range(3):                                                   # boulders
    u = unit(f'rock{k}', 87 + k, dens=0.9); rnd = np.random.default_rng(87 + k); n, m = 14, 9; rows = []
    amp = [(rnd.uniform(0.05, 0.13), rnd.integers(1, 5), rnd.integers(1, 4), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)) for _ in range(6)]
    for j in range(m + 1):
        v = -0.42 * PI + (0.92 * PI) * j / m; r = []
        for i in range(n + 1):
            a = 2 * PI * (i % n) / n; q = 1 + sum(p * math.sin(A * a + s) * math.cos(B * v + t) for p, A, B, s, t in amp) * math.cos(v); q = round(q * 9) / 9 * 0.35 + q * 0.65
            r.append((1.15 * q * math.cos(v) * math.cos(a), 0.40 + 0.72 * q * math.sin(v), q * math.cos(v) * math.sin(a)))
        rows.append(r)
    u.grid('stone', rows, (0x8e8378, 0x7d7a77, 0x998c80)[k], about=(0, 0.35, 0), smooth=k == 1)
# a sliding gate, 7.45 m, from x 0; its posts, the motor and the camera's post are units of their own
u = unit('gate', 91, dens=0.6); o = dict(rust=0.2, mud=0.3); GL, GH = 7.45, 1.9
for y in (0.12, GH - 0.05): u.box('steel', 0, GL, y - 0.035, y + 0.035, -0.035, 0.035, 0xb4b9c0, o=o)
for k in range(5): u.box('steel', GL * k / 4 - 0.03, GL * k / 4 + 0.03, 0.15, GH - 0.08, -0.03, 0.03, 0xb4b9c0, skip='ud', o=o)
for k in range(4): u.bar('steel', (GL * k / 4, 0.14, 0), (GL * (k + 1) / 4, GH - 0.07, 0), 0.035, 0xb4b9c0, o=o, dens=0.7)
for x in (0.6, GL - 0.6): cylinder(u, 'steel', (x, 0.07, -0.04), (x, 0.07, 0.04), 0.075, 10, 0x4a4c51, dens=0.7)
u.box('painted', GL * 0.42, GL * 0.58, 0.9, 1.25, 0.04, 0.05, 0xe4e2da, o=dict(mud=0, chips=0.8), dens=1.2)
u = unit('gpost', 92, dens=0.8); u.box('steel', -0.05, 0.05, -0.1, 2.0, -0.05, 0.05, 0x9a9fa6, o=dict(rust=0.3, mud=0.5)); u.box('painted', -0.056, 0.056, 2.0, 2.02, -0.056, 0.056, 0x33363b, o=dict(mud=0)); u.box('steel', 0.05, 0.10, 1.0, 1.16, -0.04, 0.04, 0x7b8088, dens=0.7)
u = unit('gcam', 93, dens=0.8); u.tube('steel', [(0, -0.05, 0), (0, 3.1, 0)], 0.05, 8, 0x9a9fa6, o=dict(rust=0.2, mud=0.5)); u.box('painted', -0.09, 0.09, 3.02, 3.18, -0.12, 0.26, 0xdfe0de, o=dict(mud=0, chips=9)); u.box('glass', -0.06, 0.06, 3.05, 3.15, 0.26, 0.275, 0x22252b); u.box('painted', -0.11, 0.11, 3.18, 3.195, -0.12, 0.32, 0xdfe0de, o=dict(mud=0, chips=9)); u.box('painted', -0.19, 0.19, 0.9, 1.42, 0.05, 0.30, 0xcfd0cc, o=dict(mud=0.2, chips=0.78, top=1.42)); u.box('window', -0.10, 0.10, 1.22, 1.34, 0.30, 0.305, 0x445566)
u = unit('gmotor', 94, dens=0.9); u.box('painted', -0.24, 0.24, 0.06, 0.42, -0.18, 0.18, 0xb9bcc0, o=dict(mud=0.6, chips=0.78, top=0.42)); u.box('concrete', -0.32, 0.32, -0.1, 0.06, -0.26, 0.26, 0x9c978e, dens=0.6, o=dict(top=9))
# a chain link fence's 3 m: a post at x 0, tubes at top and foot (its mesh is the game's); an end post's stay
u = unit('fbay', 95, dens=0.7); u.tube('steel', [(0, -0.05, 0), (0, 1.97, 0)], 0.028, 6, 0x9a9fa6, o=dict(rust=0.3, mud=0.6)); u.lathe('steel', 0, 0, [(0.036, 1.97), (0.03, 2.0), (0, 2.015)], 6, 0x8d929b, dens=0.6); u.tube('steel', [(0, 1.88, 0), (3.0, 1.88, 0)], 0.021, 6, 0x9a9fa6, o=dict(rust=0.25, mud=0)); u.tube('steel', [(0, 0.10, 0.02), (3.0, 0.10, 0.02)], 0.005, 3, 0x9a9fa6, dens=0.3); u.box('concrete', -0.13, 0.13, -0.1, 0.03, -0.13, 0.13, 0x9c978e, dens=0.5, o=dict(top=9))
u = unit('fstay', 96, dens=0.6); u.tube('steel', [(0, 1.80, 0), (1.5, 0.0, 0)], 0.022, 6, 0x9a9fa6, o=dict(rust=0.3))
u = unit('ibody', 97, dens=0.9)                                      # the information board's posts, back and small roof
for x in (-0.86, 0.86): u.box('wood', x - 0.05, x + 0.05, -0.05, 2.1, -0.05, 0.05, 0x8b7a66, o=dict(w=0.4, along='t', grey=0.5, mud=0.5))
u.box('painted', -0.84, 0.84, 0.94, 1.96, -0.02, 0.02, 0xcfcdc7, skip='', o=dict(mud=0, chips=0.80)); u.grid('wood', [[(x, y, z) for x in (-1.0, 1.0)] for z, y in ((0.30, 2.06), (0, 2.22), (-0.30, 2.06))], 0x7d6c5a, (0, 1, 0), back=True, o=dict(w=0.12, grey=0.5, mud=0))
# the arch's leg (a metre high: the game sets how high) and beam
u = unit('archleg', 98, dens=0.5, ground=False); u.box('painted', -0.2, 0.2, 0.0, 1.0, -0.2, 0.2, 0xb4b8bd, skip='ud', o=dict(mud=0, chips=0.78, dirt=0.3, top=9))
u = unit('archfoot', 99, dens=0.8); u.box('concrete', -0.45, 0.45, -0.1, 0.15, -0.45, 0.45, 0xa9a69f, o=dict(top=9, mud=0.6)); u.box('steel', -0.3, 0.3, 0.15, 0.175, -0.3, 0.3, 0x8d929b, o=dict(rust=0.5))
for x in (-0.25, 0.25):
    for z in (-0.25, 0.25): u.lathe('steel', x, z, [(0.022, 0.175), (0.022, 0.215), (0, 0.22)], 6, 0x6f747b, dens=0.7, o=dict(rust=0.8))
u = unit('archbeam', 100, dens=0.5, ground=False); A = 5.6
u.box('painted', -A, A, 0, 1.3, -0.148, 0.148, 0xe4e3de, o=dict(mud=0, chips=0.82, dirt=0.5, top=1.3))
for y in (0.0, 1.24): u.box('steel', -A - 0.02, A + 0.02, y, y + 0.06, -0.175, 0.175, 0xa9aeb5, o=dict(rust=0.25, mud=0), dens=0.7)
# a white tank lying on its saddles, along x; its valve and its manhole
u = unit('tank', 101, dens=0.7); y = 1.2; R = 0.85; prof = [(-1.86, 0.0), (-1.84, 0.30), (-1.75, 0.60), (-1.55, 0.80), (-1.35, R), (1.35, R), (1.55, 0.80), (1.75, 0.60), (1.84, 0.30), (1.86, 0.0)]; A_ = [2 * PI * k / 18 for k in range(19)]
def tankp(f):
    c, h = kit.painted(f); 
    for x in (-1.35, 0.0, 1.35): c = mix(c, c * 0.72, sm(0.012, 0.004, np.abs(f.X - x)))
    a = sm(0.52, 0.9, vn(f.X * 9, f.Y * 0.8, 7)) * sm(1.9, 0.6, f.Y); c = mix(c, c * rgb(0xb5a898), a * 0.7); return c, h
kit.PAINT['tankp'] = tankp; kit.ROUGH['tankp'] = 0.4
u.grid('tankp', [[(x, y + r * math.sin(a), r * math.cos(a)) for a in A_] for x, r in prof], 0xe4e4df, about=(0, y, 0), smooth=True, o=dict(mud=0, chips=0.80, dirt=0.2, top=9)); u.g[-1]['closed'] = True
for x in (-1.1, 1.1): u.box('concrete', x - 0.15, x + 0.15, -0.1, 0.62, -0.65, 0.65, 0xa9a69f, o=dict(top=0.62, mud=0.6))
u.lathe('painted', 0, 0, [(0.28, y + R - 0.05), (0.28, y + R + 0.07), (0.32, y + R + 0.08), (0.32, y + R + 0.11), (0.0, y + R + 0.12)], 12, 0xd3d4d0, o=dict(mud=0), dens=0.8); u.tube('steel', [(1.2, y - R + 0.03, 0.2), (1.2, 0.16, 0.2), (1.2, 0.14, 0.85)], 0.035, 6, 0x8d929b, dens=0.7); u.box('painted', 1.12, 1.28, 0.08, 0.22, 0.80, 0.92, 0xa9473c, o=dict(mud=0))
u = unit('aboard', 102, dens=0.8)                                    # the sandwich board's skid, legs and back
u.box('wood', -1.15, 1.15, -0.02, 0.19, -0.16, 0.16, 0x6d6056, o=dict(w=0.4, grey=0.4, mud=0.7)); u.box('painted', -1.02, 1.02, 0.60, 1.54, -0.025, 0.025, 0xcfcec8, o=dict(mud=0.1, chips=0.78))
for x in (-0.85, 0.85): u.box('wood', x - 0.04, x + 0.04, 0.19, 0.72, -0.06, -0.025, 0x6d6056, o=dict(w=0.4, along='t', mud=0)); u.bar('wood', (x, 0.60, -0.04), (x, 0.17, -0.15), 0.05, 0x6d6056, dens=0.6)
u = unit('bell', 103, dens=1.0); u.lathe('concrete', 0, 0, [(0.31, -0.04), (0.30, 0.05), (0.25, 0.14), (0.175, 0.24), (0.14, 0.30), (0.12, 0.345), (0.07, 0.365), (0, 0.37)], 14, 0xb3aea4, o=dict(mud=0.7, top=9, moss=0.5))
u = unit('bpost', 104, dens=0.8, ground=False); u.tube('steel', [(0, 0.34, 0), (0, 1.06, 0)], 0.03, 7, 0xaeb3ba, o=dict(rust=0.2, mud=0))
u = unit('bpipe', 105, dens=0.6, ground=False); u.tube('steel', [(0, 1.03, 0), (1.0, 1.03, 0)], 0.034, 7, 0xaeb3ba, o=dict(rust=0.25, mud=0))


if __name__ == '__main__':
    bake_page('yard', U, size=2048, samples=48, reach=0.7)
