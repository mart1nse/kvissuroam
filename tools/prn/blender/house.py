"""House parts for the Pärnu preview's Blender units (kit.py): walls of plaster, boards or brick with their windows and doors
set in, arches, cornices, columns, tin and tile roofs, steps (Martin, 22 Dec 2026: "house fronts, real color, texture, 3d
depth").

    from house import House
    h = House('mw', seed=1)                                 # the fine unit 'mw' and its simple far form 'mw.lo', built together
    h.wall('plaster', 0, 2.86, 0, 4.1, 0, PEACH, wins=[Win(0.8, 2.06, 1.52, 3.72)])
    h.turn(x, z, 90)                                        # what follows is laid in a frame turned about the upright axis
    units += h.units()

A wall is one face with its openings left out, each opening with its reveals, its frame and its pane behind; the same
openings are painted on the wall's own place in the picture, so the far form is that one face whole, its windows on it.
Paint of a wall is told by the metres along and up it (f.S, f.T), whichever way it stands."""
import math

import numpy as np

import kit
from kit import Unit, cells, fbm, mix, rgb, sm, vn, _lat

PI = math.pi


# ---------------------------------------------------------------- paints
def _weather(f, c, k=1.0, foot=0.35):
    """Rain and dirt on a wall: streaks from its top and from under every sill, a darker foot, a broad unevenness."""
    S, T, sd = f.S + f.o.get('sx', 0.0), f.T, f.seed
    top = f.h
    c = c * (1 + 0.10 * (fbm(S * 0.7, T * 0.8, sd, 4) - 0.5) + 0.05 * (fbm(S * 5, T * 6, sd + 2, 3) - 0.5))[..., None]
    fall = sm(1.5, 0.0, top - T) * 0.7
    for a in f.o.get('wins', ()):
        x0, x1, y0 = a[0], a[1], a[2]
        fall = np.maximum(fall, sm(1.1, 0.0, y0 - T) * (T < y0) * sm(x0 - 0.12, x0, f.S) * sm(x1 + 0.12, x1, f.S) * 0.9)
    st = sm(0.5, 0.92, vn(S * 17, T * 0.45, sd + 4)) * fall + 0.4 * sm(0.5, 0.85, vn(S * 5, T * 0.3, sd + 5)) * fall
    c = mix(c, c * rgb(0xb7afa6), np.clip(st * 0.55 * k, 0, 0.6))
    d = sm(foot * (0.5 + 1.0 * fbm(S * 2.2, T * 0 + 3, sd + 6, 3)), 0.0, T - f.o.get('foot', 0.0)) * f.o.get('mud', 0.5)
    return mix(c, c * rgb(0x9d9286), np.clip(d * k, 0, 0.8))


def _opening(f, c, h):
    """The wall's openings painted on it (the far form shows these): the reveal's shade, the frame, its bars, the pane."""
    for w in f.o.get('wins', ()):
        x0, x1, y0, y1, o = w
        S, T = f.S, f.T
        if o.get('arch'):
            r = (x1 - x0) / 2; cx, cy = (x0 + x1) / 2, y1
            dd = np.where(T > cy, r - np.hypot(S - cx, T - cy), np.minimum(np.minimum(S - x0, x1 - S), T - y0))
        else: dd = np.minimum(np.minimum(S - x0, x1 - S), np.minimum(T - y0, y1 - T))
        inn = dd > 0
        if not np.any(inn): continue
        cc, _ = _panepaint(f, S - x0, T - y0, x1 - x0, y1 - y0 + ((x1 - x0) / 2 if o.get('arch') else 0), o)
        fr = rgb(o.get('frame', 0xe9e7e2)); fw = o.get('fw', 0.07)
        cc = mix(cc, fr * 0.95, sm(fw, fw - 0.01, dd))
        for x in o.get('mull', ()): cc = mix(cc, fr * 0.95, sm(0.05, 0.04, np.abs(S - x0 - x)))
        for y in o.get('trans', ()): cc = mix(cc, fr * 0.9, sm(0.05, 0.04, np.abs(T - y0 - y)))
        cc = cc * (1 - 0.45 * sm(0.22, 0.0, (y1 - T) if not o.get('arch') else dd))[..., None]
        c = np.where(inn[..., None], cc, c)
        f.r = np.where(inn, np.where(dd > fw, 0.16, 0.5), f.r)
    return c, h


def plaster(f):
    """Painted stucco: a fine grain, patches mended in a slightly other shade, hairline cracks from the corners."""
    S, T, sd = f.S + f.o.get('sx', 0.0), f.T, f.seed
    c = np.broadcast_to(f.base, S.shape + (3,)).copy()
    c = c * (0.985 + 0.03 * vn(S * 85, T * 85, sd + 1) + 0.03 * (fbm(S * 14, T * 14, sd + 8, 3) - 0.5))[..., None]
    mend = sm(0.66, 0.70, fbm(S * 0.9 + 7, T * 0.9, sd + 11, 3)); c = mix(c, c * 1.045, mend * f.o.get('mend', 0.8))
    crack = sm(0.012, 0.003, np.abs(fbm(S * 1.1, T * 1.1, sd + 13, 5) - 0.5)) * sm(0.55, 0.75, fbm(S * 0.6, T * 0.6, sd + 14, 2)); c = mix(c, c * 0.78, crack * f.o.get('crack', 0.32))
    for x0, x1, y0, y1, col in f.o.get('fields', ()):                       # a panel of another colour, its edge a thin shade
        e = np.minimum(np.minimum(f.S - x0, x1 - f.S), np.minimum(T - y0, y1 - T)); k = sm(0.0, 0.006, e)
        c = mix(c, rgb(col) * (c / np.maximum(f.base, 1e-3)), k); c = mix(c, c * 0.86, sm(0.012, 0.002, np.abs(e)) * 0.8)
    joint = f.o.get('ashlar')                                               # drawn as blocks: (long, high)
    if joint:
        L, H = joint; row = np.floor(T / H); y = T / H - row; x = (S / L + 0.5 * np.mod(row, 2)); xx = x - np.floor(x)
        d = np.minimum(np.minimum(y, 1 - y) * H, np.minimum(xx, 1 - xx) * L)
        c = c * (0.965 + 0.07 * _lat(np.floor(x), row, sd))[..., None]; c = mix(c, c * 0.62, sm(0.012, 0.004, d))
    c = _weather(f, c, f.o.get('dirt', 1.0))
    if f.o.get('base'):                                                     # a painted plinth, o['base'] = (height, colour)
        y, col = f.o['base']; p = rgb(col) * (1 + 0.12 * (fbm(S * 6, T * 7, sd + 21, 4) - 0.5))[..., None]
        c = mix(c, p, sm(y + 0.004, y - 0.004, T)); c = mix(c, c * 0.8, sm(0.02, 0.0, np.abs(T - y)) * 0.5)
    return _opening(f, c, np.zeros(S.shape))


def boards(f):
    """Weather boards: lying ('s') or standing ('t'), each a shade of its own, a shade under its lap, paint flaking at its foot."""
    S, T, sd = f.S + f.o.get('sx', 0.0), f.T, f.seed
    a, b = (S, T) if f.o.get('along', 's') == 's' else (T, S)
    w = f.o.get('w', 0.14); k = np.floor(b / w); y = b / w - k
    c = np.broadcast_to(f.base, S.shape + (3,)) * (0.95 + 0.10 * _lat(k, np.floor(a / 3.7 + _lat(k, k * 0 + 2, sd)), sd))[..., None]
    c = c * (0.98 + 0.04 * (vn(a * 5, b * 190, sd + 3) - 0.5) * 2)[..., None]
    lap = sm(0.10, 0.0, y) if f.o.get('along', 's') == 't' else sm(0.16, 0.0, 1 - y)
    c = c * (1 - 0.34 * lap + 0.06 * sm(0.2, 0.05, y))[..., None]
    seam = a / 3.7 + _lat(k, k * 0 + 2, sd); c = mix(c, c * 0.55, sm(0.004 / 3.7, 0.0015 / 3.7, np.abs(seam - np.round(seam))))
    fl = sm(0.70, 0.78, fbm(a * 5, b * 16, sd + 7, 4) + 0.10 * sm(0.6, 0.0, T)) * f.o.get('flake', 0.5); c = mix(c, rgb(0x9d948a), fl)
    c = _weather(f, c, f.o.get('dirt', 0.7))
    return _opening(f, c, np.zeros(S.shape))


def brick(f):
    """Bricks in running bond, 25 cm by 7.5 (o['size']), each its own shade, pale joints, soot and lime."""
    S, T, sd = f.S + f.o.get('sx', 0.0), f.T, f.seed
    L, H = f.o.get('size', (0.26, 0.077)); row = np.floor(T / H); y = T / H - row; x = S / L + 0.5 * np.mod(row, 2); i = np.floor(x); xx = x - i
    d = np.minimum(np.minimum(y, 1 - y) * H, np.minimum(xx, 1 - xx) * L) + 0.002 * (vn(S * 60, T * 60, sd + 2) - 0.5)
    n = _lat(i, row, sd); m = _lat(i, row, sd + 4)
    c = f.base * (0.80 + 0.36 * n)[..., None] * (1 + 0.12 * (fbm(S * 40, T * 40, sd + 1, 2) - 0.5))[..., None]
    c = mix(c, c * rgb(0x8f8691), (m > 0.86) * 0.6)
    g = sm(0.0055, 0.0025, d); c = mix(c, rgb(f.o.get('joint', 0xb3aaa0)) * (0.92 + 0.1 * vn(S * 30, T * 30, sd + 9))[..., None], g)
    c = _weather(f, c, f.o.get('dirt', 0.8))
    return _opening(f, c, -0.004 * g)


def tin(f):
    """A sheet metal roof: standing seams o['seam'] m apart up the slope, the sheets' lying joints o['sheet'] m apart and
    stepped, each sheet a shade of its own, streaks down it, moss and rust where it is old."""
    S, T, sd = f.S + f.o.get('sx', 0.0), f.T, f.seed
    w = f.o.get('seam', 0.6); L = f.o.get('sheet', 1.9); k = np.floor(S / w); x = S / w - k; t = T / L + 0.5 * np.mod(k, 2); j = np.floor(t); y = t - j
    n = _lat(k, j, sd)
    c = f.base * (0.93 + 0.13 * n)[..., None] * (1 + 0.07 * (fbm(S * 1.5, T * 0.9, sd + 1, 4) - 0.5))[..., None]
    st = sm(0.55, 0.9, vn(S * 21, T * 0.5, sd + 3)); c = mix(c, c * rgb(0xc6c0b8), st * 0.4)
    ds = np.minimum(x, 1 - x) * w; c = mix(c, c * 1.10, sm(0.030, 0.018, ds)); c = mix(c, c * 0.52, sm(0.010, 0.004, np.abs(ds - 0.024)) * (x < 0.5) + sm(0.006, 0.002, ds) * 0.4)
    dl = np.minimum(y, 1 - y) * L; c = mix(c, c * 0.66, sm(0.014, 0.004, dl)); c = mix(c, c * 1.06, sm(0.05, 0.02, y * L) * 0.7)
    old = f.o.get('old', 0.25)
    m = sm(0.62, 0.76, fbm(S * 2.2, T * 1.4, sd + 6, 5)) * old; c = mix(c, rgb(0x7d7f6a), m * 0.6)
    r = sm(0.72, 0.8, fbm(S * 9, T * 5, sd + 7, 4)) * old; c = mix(c, rgb(0x8a6250), r * 0.7)
    f.r = 0.42 + 0.2 * m; f.m = 0.25
    return c, np.zeros(S.shape)


def tiles(f):
    """Clay pantiles: rows o['row'] m, tiles o['w'] m wide, each its own shade, a shade under each row's lip."""
    S, T, sd = f.S + f.o.get('sx', 0.0), f.T, f.seed
    H, W = f.o.get('row', 0.33), f.o.get('w', 0.22); r = np.floor(T / H); y = T / H - r; x = S / W; i = np.floor(x); xx = x - i
    n = _lat(i, r, sd)
    c = f.base * (0.78 + 0.38 * n)[..., None]
    c = c * (0.80 + 0.36 * np.sin(PI * np.clip(xx * 1.12, 0, 1)))[..., None]
    c = c * (1 - 0.42 * sm(0.20, 0.0, y))[..., None]
    c = mix(c, rgb(0x6f7560), sm(0.60, 0.78, fbm(S * 1.8, T * 2.2, sd + 6, 5)) * f.o.get('old', 0.4))
    return c, np.zeros(S.shape)


def stone(f):
    """Dressed stone or cast steps: a fine speckle, joints o['w'] m apart, a worn pale lip, green in the corners."""
    S, T, sd = f.S + f.o.get('sx', 0.0), f.T, f.seed; q = f.X + f.Y * 1.7 + f.Z * 1.3
    c = f.base * (1 + 0.16 * (fbm(S * 3, T * 3 + q * 0.3, sd, 4) - 0.5) + 0.10 * (vn(S * 95, T * 95, sd + 1) - 0.5))[..., None]
    c = mix(c, c * 0.72, sm(0.72, 0.86, vn(S * 48, T * 48, sd + 3)) * 0.5)
    w = f.o.get('w')
    if w: x = S / w; c = c * (0.94 + 0.12 * _lat(np.floor(x), np.floor(x) * 0 + 1, sd))[..., None]; c = mix(c, c * 0.45, sm(0.010, 0.003, np.abs(x - np.round(x)) * w))
    c = mix(c, c * 1.08, sm(0.05, 0.0, f.h - T) * 0.6)
    c = mix(c, rgb(0x737a5c), sm(0.52, 0.76, fbm(S * 4, T * 5 + q, sd + 5, 4)) * f.o.get('moss', 0.25))
    return _weather(f, c, f.o.get('dirt', 0.6), 0.15), np.zeros(S.shape)


def _panepaint(f, S, T, w, h, o):
    """Glass from outside: dark, the sky at its top, a curtain at each side or a blind, thin glazing bars (o['bars']: [x...],
    [y...]), a room half seen."""
    sd = f.seed + int(o.get('n', 0)) * 7; t = T / max(h, 1e-6)
    c = rgb(o.get('glass', 0x4a5663)) * (0.62 + 0.62 * t)[..., None]
    sil = sm(0.03, -0.03, t - 0.16 - 0.14 * fbm(S * 2.6 + sd, S * 0, sd + 3, 3)); c = mix(c, c * 0.6, sil * 0.7)
    kind = (o.get('curtain', 1) * (1 + (sd % 3)))
    if o.get('curtain', 1):
        e = np.minimum(S, w - S); wide = w * (0.13 + 0.10 * ((sd * 37) % 10) / 10)
        fold = 0.82 + 0.18 * np.sin((S + 0.02 * np.sin(T * 2)) * 62)
        cloth = rgb((0xcfc8bd, 0xd6d3cd, 0xc4b9ab)[sd % 3]) * fold[..., None] * 0.62
        c = mix(c, cloth, sm(wide + 0.02, wide - 0.02, e + 0.04 * np.sin(T * 1.3)) * 0.75)
        if sd % 4 == 1: c = mix(c, rgb(0xcac6bd) * 0.66 * (0.9 + 0.1 * np.sin(S * 74))[..., None], sm(0.44, 0.40, t) * 0.6)      # a half curtain
    c = mix(c, rgb(0xb7b9c6), sm(0.10, 0.0, np.abs(np.mod(S * 0.55 / max(h, 0.4) - t * 0.35 + 0.13 * sd, 1.2) - 0.5)) * 0.13)
    c = mix(c, rgb(0x9a938c), sm(0.12, 0.0, T) * 0.35)
    fr = rgb(o.get('frame', 0xe9e7e2)); bw = o.get('bw', 0.014)
    bx, by = o.get('bars', ((), ()))
    for x in bx: d = np.abs(S - x); c = mix(c, c * 0.5, sm(bw * 1.9, bw, d)); c = mix(c, fr, sm(bw, bw * 0.6, d))
    for y in by: d = np.abs(T - y); c = mix(c, c * 0.5, sm(bw * 1.9, bw, d + 0.004)); c = mix(c, fr, sm(bw, bw * 0.6, d))
    for x0, y0, x1, y1 in o.get('cross', ()):
        L = math.hypot(x1 - x0, y1 - y0); d = np.abs((S - x0) * (y1 - y0) - (T - y0) * (x1 - x0)) / L; c = mix(c, fr, sm(bw, bw * 0.6, d))
    return c, None


def paneface(f):
    S, T = (f.S, f.T) if 'xy' not in f.o else (f.X - f.o['xy'][0], f.Y - f.o['xy'][1])       # (a round pane: its own metres, not its rim's)
    c, _ = _panepaint(f, S, T, f.o['xy'][2] if 'xy' in f.o else f.w, f.h, f.o.get('win', {})); f.r = 0.07 + 0.22 * sm(0.12, 0.0, f.T)
    return c, np.zeros(f.S.shape)


def relief(f):
    """A carved field: o['blobs'] = [(x, y, rx, ry, turn, high), ...] from o['at'], lit from the upper left."""
    S, T, sd = f.X - f.o['at'][0], f.Y - f.o['at'][1], f.seed; H = np.zeros(S.shape)
    for x, y, rx, ry, a, hi in f.o['blobs']:
        ca, sa = math.cos(a), math.sin(a); u = ((S - x) * ca + (T - y) * sa) / rx; v = (-(S - x) * sa + (T - y) * ca) / ry
        H = np.maximum(H, hi * np.sqrt(np.clip(1 - u * u - v * v, 0, 1)))
    H = H + 0.012 * (fbm(S * 14, T * 14, sd, 3) - 0.5) * (H > 0.01)
    gy, gx = np.gradient(H); px = max(1e-6, abs(S[0, -1] - S[0, 0]) / max(1, S.shape[1] - 1) + abs(S[-1, 0] - S[0, 0]) / max(1, S.shape[0] - 1))
    dS, dT = (gx, gy) if abs(S[0, -1] - S[0, 0]) > 1e-6 else (gy, gx)
    lit = 1 + np.clip((dS - dT) / px * 0.32, -0.45, 0.22)
    on = sm(0.004, 0.02, H)
    c = mix(rgb(f.o.get('ground', 0xaeb2b4)) * (1 + 0.1 * (fbm(S * 5, T * 5, sd + 3, 3) - 0.5))[..., None], np.broadcast_to(f.base, S.shape + (3,)), on) * lit[..., None]
    return c, np.zeros(S.shape)


kit.PAINT.update(plaster=plaster, boards=boards, brick=brick, tin=tin, tiles=tiles, stone_=stone, pane=paneface, relief=relief)
kit.ROUGH.update(plaster=0.9, boards=0.62, brick=0.9, tin=0.45, tiles=0.8, stone_=0.85, pane=0.08, relief=0.85)


# ---------------------------------------------------------------- the shapes
def Win(x0, x1, y0, y1, arch=False, depth=0.14, frame=0xe9e7e2, **o):
    """An opening: x0..x1, y0..y1 (an arch: y1 its springing, the round over it). mull, trans: where its bars stand (metres
    from its own lower left corner), bars: thin ones painted on the pane, panel: a door's closed foot (m), blank: no glass, a
    plain face of that colour."""
    return dict(x0=x0, x1=x1, y0=y0, y1=y1, arch=arch, depth=depth, frame=frame, **o)


class House:
    def __init__(self, name, seed=1, dens=1.0, reach=1.2, ground=False, far=True, near=()):
        self.a = Unit(name, seed, dens, near, reach, ground); self.b = Unit(name + '.lo', seed, dens, near, reach, ground) if far else None
        self.name, self.k = name, 0; self.M = (0.0, 0.0, 0)

    def units(self): return [self.a] + ([self.b] if self.b and self.b.g else [])

    def turn(self, x=0.0, z=0.0, deg=0):
        """Lay what follows with its origin at (x, z), its front turned deg to the left seen from above (90: +z now looks to +x)."""
        self.M = (x, z, deg); return self

    def _p(self, P):
        P = np.array(P, float); x0, z0, d = self.M; a = math.radians(d); c, s = round(math.cos(a), 9), round(math.sin(a), 9)
        Q = P.copy(); Q[..., 0] = x0 + P[..., 0] * c + P[..., 2] * s; Q[..., 2] = z0 - P[..., 0] * s + P[..., 2] * c
        return Q

    def _d(self, v):
        d = math.radians(self.M[2]); c, s = math.cos(d), math.sin(d); return (v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c)

    def grid(self, kind, P, col, out, lo='same', name=None, **k):
        """lo: 'same' (in the far form too), None (left out), or the simpler grid of points standing for it there."""
        key = name or f'{self.name}#{self.k}'; self.k += 1
        self.a.grid(kind, self._p(P), col, self._d(out), key=key, **k)
        if self.b is not None and lo is not None:
            k2 = {q: v for q, v in k.items() if q != 'holes' or isinstance(lo, str)}
            self.b.grid(kind, self._p(P if isinstance(lo, str) else lo), col, self._d(out), key=key, **k2)
        return self

    def box(self, kind, x0, x1, y0, y1, z0, z1, col, skip='', lo='same', dens=1.0, o=None, name=None):
        """A box; the far form keeps its front alone (lo='front'), all of it ('same') or nothing (None)."""
        F = {'f': ([[(x0, y0, z1), (x1, y0, z1)], [(x0, y1, z1), (x1, y1, z1)]], (0, 0, 1)), 'b': ([[(x1, y0, z0), (x0, y0, z0)], [(x1, y1, z0), (x0, y1, z0)]], (0, 0, -1)),
             'l': ([[(x0, y0, z0), (x0, y0, z1)], [(x0, y1, z0), (x0, y1, z1)]], (-1, 0, 0)), 'r': ([[(x1, y0, z1), (x1, y0, z0)], [(x1, y1, z1), (x1, y1, z0)]], (1, 0, 0)),
             'u': ([[(x0, y1, z1), (x1, y1, z1)], [(x0, y1, z0), (x1, y1, z0)]], (0, 1, 0)), 'd': ([[(x0, y0, z0), (x1, y0, z0)], [(x0, y0, z1), (x1, y0, z1)]], (0, -1, 0))}
        for q, (P, n) in F.items():
            if q in skip: continue
            self.grid(kind, P, col, n, lo='same' if lo == 'same' or (lo == 'front' and q in 'f') else None, dens=dens * (0.6 if q == 'd' else 1), o=o, name=name and f'{name}.{q}')
        return self

    def wall(self, kind, x0, x1, y0, y1, z, col, wins=(), o=None, dens=1.0, reveal=None, sill=None, name=None):
        """An upright face looking to +z with its openings (Win). sill: (colour, how far out, how high, how much wider)."""
        o = dict(o or {}); xs, ys = {x0, x1}, {y0, y1}; marks = []
        for w in wins:
            top = w['y1'] + (w['x1'] - w['x0']) / 2 if w['arch'] else w['y1']
            xs |= {w['x0'], w['x1']}; ys |= {w['y0'], top}
            q = {k: v for k, v in w.items() if k not in ('x0', 'x1', 'y0', 'y1')}
            marks.append((w['x0'] - x0, w['x1'] - x0, w['y0'] - y0, w['y1'] - y0, q))
        X, Y = sorted(xs), sorted(ys); holes = []
        for w in wins:
            top = w['y1'] + (w['x1'] - w['x0']) / 2 if w['arch'] else w['y1']
            holes.append((X.index(w['x0']), X.index(w['x1']) - 1, Y.index(w['y0']), Y.index(top) - 1))
        # (the paints tell their place from f.S, f.T: a face's own running sums, so a grid's lines may stand anywhere)
        o['wins'] = tuple(marks)
        P = [[(x, y, z) for x in X] for y in Y]
        self.grid(kind, P, col, (0, 0, 1), lo=[[(x0, y0, z), (x1, y0, z)], [(x0, y1, z), (x1, y1, z)]], holes=holes, o=o, dens=dens, name=name)
        for k, w in enumerate(wins): self.opening(w, z, reveal if reveal is not None else col, kind, sill, k)
        return self

    def opening(self, w, z, col, kind='plaster', sill=None, n=0):
        x0, x1, y0, y1, d = w['x0'], w['x1'], w['y0'], w['y1'], w['depth']; b = z - d; W, H = x1 - x0, y1 - y0
        ro = dict(dirt=0.4, mud=0.0); fr = w['frame']; fw = w.get('fw', 0.07); q = dict(w); q['n'] = w.get('n', n); lo = None
        side = lambda P, nrm: self.grid('plaster', P, col, nrm, lo=lo, o=ro, dens=0.7)
        side([[(x0, y0, z), (x0, y0, b)], [(x0, y1, z), (x0, y1, b)]], (1, 0, 0)); side([[(x1, y0, b), (x1, y0, z)], [(x1, y1, b), (x1, y1, z)]], (-1, 0, 0))
        side([[(x0, y0, z), (x1, y0, z)], [(x0, y0, b), (x1, y0, b)]], (0, 1, 0))
        if w['arch']:
            r, cx, N = W / 2, (x0 + x1) / 2, w.get('seg', 12); A = [PI - PI * i / N for i in range(N + 1)]
            arc = [(cx + r * math.cos(a), y1 + r * math.sin(a)) for a in A]
            self.grid('plaster', [[(x, y, z) for x, y in arc], [(x, y, b) for x, y in arc]], col, (0, -1, 0), lo=lo, o=ro, dens=0.7, smooth=True)
            top = y1 + r                                                    # the corners between the round and its square hole
            self.grid(kind, [[(x, y, z) for x, y in arc], [(x, top, z) for x, y in arc]], col, (0, 0, 1), lo=lo, o=dict(dirt=0.6, mud=0))
        else: side([[(x0, y1, b), (x1, y1, b)], [(x0, y1, z), (x1, y1, z)]], (0, -1, 0))
        if w.get('open'): return self
        if w.get('blank') is not None:
            if w['arch']: self.grid('plaster', [[(x0, y0, b), (x1, y0, b)], [(x0, y1, b), (x1, y1, b)]], w['blank'], (0, 0, 1), lo=lo, o=ro); self.grid('plaster', [[(x, y1, b) for x, y in arc], [(x, y, b) for x, y in arc]], w['blank'], (0, 0, 1), lo=lo, o=ro)
            else: self.grid('plaster', [[(x0, y0, b), (x1, y0, b)], [(x0, y1, b), (x1, y1, b)]], w['blank'], (0, 0, 1), lo=lo, o=ro)
            return self
        pz = b + 0.02; foot = w.get('panel', 0.0)
        # the pane, a whole sheet behind the frame's bars (an arch's: the round over it from its own middle)
        self.grid('pane', [[(x0, y0 + foot, pz), (x1, y0 + foot, pz)], [(x0, y1, pz), (x1, y1, pz)]], 0xffffff, (0, 0, 1), lo=lo, o=dict(win=q))
        m = b + 0.075; po = dict(chips=0.9, dirt=0.25, mud=0, top=y1)
        def bar(ax0, ax1, ay0, ay1, front=m, skip='b'): self.box('painted', ax0, ax1, ay0, ay1, pz, front, fr, skip=skip, lo=None, o=po)
        if foot: bar(x0, x1, y0, y0 + foot, skip='bdlr')
        bar(x0, x0 + fw, y0 + foot, y1, skip='bdul'); bar(x1 - fw, x1, y0 + foot, y1, skip='bdur')
        bar(x0 + fw, x1 - fw, y0 + foot, y0 + foot + fw, skip='bdlr')
        if not w['arch']: bar(x0 + fw, x1 - fw, y1 - fw, y1, skip='bulr')
        for x in w.get('mull', ()): bar(x0 + x - 0.045, x0 + x + 0.045, y0 + foot, y1, m + 0.012, skip='bdu')
        for y in w.get('trans', ()): bar(x0 + fw, x1 - fw, y0 + y - 0.045, y0 + y + 0.045, m + 0.006, skip='blr')
        if w['arch']:
            q2 = dict(q); q2.pop('bars', None); q2['curtain'] = 0; q2['fan'] = w.get('fan', 4)
            self.grid('pane', [[(x, y1, pz) for x, y in arc], [(x, y, pz) for x, y in arc]], 0xffffff, (0, 0, 1), lo=lo, o=dict(win=q2))
            self.grid('painted', [[(cx + r * math.cos(a), y1 + r * math.sin(a), m) for a in A], [(cx + (r - fw) * math.cos(a), y1 + (r - fw) * math.sin(a), m) for a in A]], fr, (0, 0, 1), lo=lo, o=po)
            for i in range(1, w.get('fan', 4)):
                a = PI * i / w.get('fan', 4); ca, sa, t = math.cos(a), math.sin(a), 0.018
                self.grid('painted', [[(cx - sa * t, y1 + ca * t, m - 0.02), (cx + sa * t, y1 - ca * t, m - 0.02)], [(cx - sa * t + ca * r, y1 + ca * t + sa * r, m - 0.02), (cx + sa * t + ca * r, y1 - ca * t + sa * r, m - 0.02)]], fr, (0, 0, 1), lo=lo, o=po)
            bar(x0 + fw, x1 - fw, y1 - 0.045, y1 + 0.045, m + 0.006, skip='blr')
        if sill:
            c, out, hi, wide = sill
            self.box('stone_', x0 - wide, x1 + wide, y0 - hi, y0, z, z + out, c, skip='b', lo=None, o=dict(moss=0.1, dirt=0.3))
        return self

    def sweep(self, kind, prof, x0, x1, z, col, ends='', o=None, dens=1.0, lo='same', mitre=(0, 0), far=None):
        """A moulding along x: prof [(out, y), ...] from its foot up; ends: 'l', 'r' closed there; mitre: 1 where the
        moulding goes round a corner that stands out (each point goes on by its own way out). far: the simple form's faces,
        [(i, j), ...], each from the profile's point i to its point j, in the paint of the widest step between them; its
        ends open and what looks down left out (a face of a few cm seen from below is a row of dark dashes)."""
        P = [[(x0 - p * mitre[0], y, z + p), (x1 + p * mitre[1], y, z + p)] for p, y in prof]
        # (each step of the profile a face of its own, or the light would run round its edges)
        simple = {max(range(i, j), key=lambda k: math.dist(prof[k], prof[k + 1])): [P[i], P[j]] for i, j in far or ()}
        for j in range(len(prof) - 1): self.grid(kind, [P[j], P[j + 1]], col, (0, prof[j][0] - prof[j + 1][0], prof[j + 1][1] - prof[j][1]), lo=simple.get(j) if far else lo, o=o, dens=dens)
        for e, x, nx in (('l', x0, -1), ('r', x1, 1)):
            if e in ends:
                ys0 = [(x, y, z) for p, y in prof]; ys1 = [(x, y, z + p) for p, y in prof]
                self.grid(kind, [ys0, ys1], col, (nx, 0, 0), lo=None if far else lo, o=o, dens=dens)
        return self

    def lathe(self, kind, cx, cz, prof, n, col, lo_n=None, o=None, dens=1.0, smooth=True, lo_prof=None, name=None):
        x, _, z = self._p([(cx, 0, cz)])[0]; key = name or f'{self.name}#{self.k}'; self.k += 1
        self.a.lathe(kind, x, z, prof, n, col, o=o, dens=dens, smooth=smooth); self.a.g[-1]['key'] = key
        if self.b is not None and lo_n: self.b.lathe(kind, x, z, lo_prof or prof, lo_n, col, o=o, dens=dens, smooth=smooth); self.b.g[-1]['key'] = key
        return self

    def rake(self, kind, a, b, prof, z, col, o=None, lo='same', dens=1.0):
        """A moulding up a gable's slope, from a = (x, y) to b: prof [(out, up), ...], its ends upright."""
        for p, q in zip(prof, prof[1:]):
            P = [[(a[0], a[1] + u, z + d), (b[0], b[1] + u, z + d)] for d, u in (p, q)]
            self.grid(kind, P, col, (0, p[0] - q[0], q[1] - p[1]), lo=lo, o=o, dens=dens)
        return self

    def dentils(self, kind, x0, x1, step, w, y0, y1, z0, z1, col, slope=None, o=None):
        """Small blocks under a cornice, step apart (slope: y as a function of x, added): front, sides and foot, near form alone."""
        n = max(1, round((x1 - x0) / step)); f = slope or (lambda x: 0.0); key = f'{self.name}#{self.k}.dent'; self.k += 1
        for i in range(n):
            c = x0 + (x1 - x0) * (i + 0.5) / n; a, b = c - w / 2, c + w / 2; ya, yb = f(a), f(b)
            self.grid(kind, [[(a, y0 + ya, z1), (b, y0 + yb, z1)], [(a, y1 + ya, z1), (b, y1 + yb, z1)]], col, (0, 0, 1), lo=None, o=o, name=key + 'f')
            self.grid(kind, [[(a, y0 + ya, z0), (b, y0 + yb, z0)], [(a, y0 + ya, z1), (b, y0 + yb, z1)]], col, (0, -1, 0), lo=None, o=o, name=key + 'd', dens=0.6)
            self.grid(kind, [[(a, y0 + ya, z0), (a, y0 + ya, z1)], [(a, y1 + ya, z0), (a, y1 + ya, z1)]], col, (-1, 0, 0), lo=None, o=o, name=key + 's')
            self.grid(kind, [[(b, y0 + yb, z0), (b, y0 + yb, z1)], [(b, y1 + yb, z0), (b, y1 + yb, z1)]], col, (1, 0, 0), lo=None, o=o, name=key + 's')
        return self

    def disc(self, kind, cx, cy, r, z, col, n=16, out=0.03, o=None, lo='same', r0=0.0):
        """A round plate on a wall, its rim standing out."""
        A = [2 * PI * i / n for i in range(n + 1)]; ring = lambda q, zz: [(cx + q * math.cos(a), cy + q * math.sin(a), zz) for a in A]
        self.grid(kind, [ring(max(r0, r * 0.02), z + out), ring(r * 0.55, z + out), ring(r, z + out)], col, (0, 0, 1), lo=[ring(r0, z + out), ring(r, z + out)] if lo else None, o=o)
        if out > 0: P = [ring(r, z), ring(r, z + out)]; self.a.grid(kind, self._p(P), col, about=tuple(self._p([(cx, cy, z)])[0]), key=f'{self.name}#{self.k}r', o=o, dens=0.7); self.k += 1
        return self

    def wedge(self, kind, cx, cy, r0, r1, a0, a1, z0, z1, col, o=None, lo=None):
        """A block of an arch's ring: from r0 to r1, a0 to a1 (radians, 0 to the right), standing out from z0 to z1."""
        c = lambda r, a: (cx + r * math.cos(a), cy + r * math.sin(a)); q = [c(r0, a0), c(r0, a1), c(r1, a1), c(r1, a0)]
        self.grid(kind, [[(*q[0], z1), (*q[1], z1)], [(*q[3], z1), (*q[2], z1)]], col, (0, 0, 1), lo=lo, o=o)
        mx, my = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]; nx, ny = (a[0] + b[0]) / 2 - mx, (a[1] + b[1]) / 2 - my
            self.grid(kind, [[(*a, z0), (*b, z0)], [(*a, z1), (*b, z1)]], col, (nx, ny, 0), lo=None, o=o, dens=0.7)
        return self
