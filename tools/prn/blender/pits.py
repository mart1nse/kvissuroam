"""The Audru circuit's pit buildings for the Pärnu preview (?city=parnu&fin=1), a page of the picture: the garage rows'
walls and doors, the workshops inside with their own lamps' light, the race control tower, its stairs and railings, what
stands on the roofs, the paddock's lamp posts.

    python tools/prn/blender/pits.py [--nopack] [--keepao] [--flat]

Looked at while modelling (never copied): Martin's two paddock photos. The tower has four columns of squares on a face, the
corner ones the same colour on both its faces, white boards two by two and grey brown ones in narrow strips with a window
right across; the red stairs go up in two flights with a landing between, four boards on their side and on the terrace.
No crest and no name. A wall's front is 15 cm out from the map's own wall behind it, so a door can lie in it."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Unit, bake_page, vn, fbm, cells, sm, rgb, mix, _lat, _mud, _bolts

U = []
def unit(*a, **k): u = Unit(*a, **k); U.append(u); return u


# ---- paints of this page
def panel(f):
    """Smooth boards or sandwich panels: joints at o['jx'], o['jy'] (m), each board a shade of its own, rain's thin grey
    streaks from its top and joints, road dirt thrown up its foot (o['foot'] m), small screws by the joints."""
    X, Y, sd = f.X + f.Z, f.Y, f.seed
    jx, jy = np.array(f.o.get('jx', ())), np.array(f.o.get('jy', ()))
    bx = np.searchsorted(jx, X) if len(jx) else np.zeros(X.shape); by = np.searchsorted(jy, Y) if len(jy) else np.zeros(X.shape)
    c = f.base * (1 + 0.055 * (_lat(np.floor(bx), np.floor(by), sd) - 0.5) + 0.05 * (fbm(X * 0.8, Y * 0.9, sd, 3) - 0.5) + 0.018 * (vn(X * 70, Y * 70, sd + 1) - 0.5))[..., None]
    top = f.o.get('top', 9.0); k = f.o.get('dirt', 0.5)
    fall = sm(1.7, 0.0, top - Y)                                                                             # under the eaves
    for y in jy: fall = np.maximum(fall, 0.55 * sm(0.75, 0.0, y - Y) * (Y < y))
    st = sm(0.56, 0.92, vn(X * 24, Y * 0.55, sd + 2)) * fall + 0.45 * sm(0.5, 0.85, vn(X * 7, Y * 0.35, sd + 3)) * fall
    c = mix(c, c * rgb(0xc2bcb4), np.clip(st * k, 0, 0.7))
    d = np.full(X.shape, 9.0)
    for x in jx: d = np.minimum(d, np.abs(X - x))
    for y in jy: d = np.minimum(d, np.abs(Y - y))
    w = f.o.get('jw', 0.006)
    c = mix(c, c * 0.40, sm(w, w * 0.45, d)); c = mix(c, c * 1.05, sm(w * 2.6, w * 1.4, d) * (1 - sm(w * 1.3, w, d)) * 0.6)
    c = mix(c, c * rgb(0xc9c2b9), sm(0.05, 0.0, d) * vn(X * 11, Y * 11, sd + 5) * 0.35 * k)
    foot = f.o.get('foot', 0.9)
    if foot:
        e = sm(foot * (0.35 + 0.9 * fbm(X * 1.7, Y * 0.4, sd + 9, 3)), 0.0, Y - f.o.get('y0', 0.0))
        c = mix(c, rgb(0x958b80) * (0.92 + 0.2 * vn(X * 40, Y * 40, sd + 8))[..., None], e * 0.52)
        sp = sm(0.70, 0.86, vn(X * 34, Y * 34, sd + 11)) * sm(foot * 1.7, 0.0, Y) * 0.35
        c = mix(c, rgb(0x7d7266), sp)
    for x, y, l, k2 in f.o.get('scuffs', ()):                                                                # knocks and black rubber
        m = sm(0.02, 0.006, np.abs(Y - y - 0.03 * np.sin(X * 9))) * sm(x, x + 0.05, X) * sm(x + l, x + l * 0.6, X) * (0.4 + 0.6 * vn(X * 30, Y * 60, sd))
        c = mix(c, rgb(0x46433f), m * k2)
    f.r = np.clip(0.44 + 0.35 * sm(foot or 0.1, 0.0, Y) + 0.2 * st, 0, 1)
    return _bolts(f, c, np.zeros(X.shape), 0.35)


def pane(f):
    """A window's glass seen from outside: dark, what is inside half seen, a blind here and there, dust at its foot."""
    sd = f.seed; t = f.T / max(1e-6, f.h); jx = np.array(f.o.get('jx', ())); k = np.searchsorted(jx, f.X) if len(jx) else np.zeros(f.X.shape)
    one = _lat(np.floor(k), k * 0 + 1, sd)
    c = f.base * (0.66 + 0.55 * t + 0.18 * (one - 0.5))[..., None]
    sil = sm(0.02, -0.02, t - 0.20 - 0.16 * fbm(f.S * 3.2, f.S * 0, sd + 3, 3))                              # desks, chairs, a sill's things
    c = mix(c, c * 0.55, sil * 0.8)
    lamp = sm(0.030, 0.012, np.abs(t - 0.86)) * sm(0.35, 0.5, vn(f.S * 0.9, k, sd + 4))                      # a ceiling's strip light far inside
    c = mix(c, rgb(0xb9b3a4), lamp * 0.28)
    blind = (one > f.o.get('blinds', 0.72)) * sm(0.0, 0.01, t - (0.35 + 0.4 * _lat(np.floor(k), k * 0 + 5, sd)))
    slat = 0.86 + 0.14 * np.sin(f.T * 6.283 / 0.05)
    c = mix(c, rgb(0xb7b2a8) * slat[..., None], blind * 0.62)
    c = mix(c, rgb(0xa49c92), sm(0.09, 0.0, t) * 0.35 + 0.05 * fbm(f.S * 5, f.T * 5, sd, 3))
    f.r = 0.06 + 0.25 * sm(0.10, 0.0, t) + 0.05 * vn(f.S * 3, f.T * 3, sd)
    return c, np.zeros(f.S.shape)


def leafpaint(f):
    """A sectional door: sections o['sec'] m high, fine ribs pressed into them, a wicket door's outline, dirt at the foot."""
    X, Y, sd, H = f.X, f.Y, f.seed, f.o.get('sec', 0.4875)
    c = f.base * (1 + 0.06 * (_lat(np.floor(Y / H), Y * 0 + 3, sd) - 0.5) + 0.07 * (fbm(X * 1.1, Y * 1.6, sd, 3) - 0.5) + 0.03 * (vn(X * 90, Y * 90, sd + 1) - 0.5))[..., None]
    y = Y / H - np.floor(Y / H); d = np.minimum(y, 1 - y) * H
    rib = np.abs(((y * H) / 0.0975) % 1.0 - 0.5); line = sm(0.42, 0.48, rib)
    h = -0.003 * line
    c = mix(c, c * 0.80, line * 0.75); c = mix(c, c * 0.34, sm(0.010, 0.004, d))
    st = sm(0.55, 0.9, vn(X * 21, Y * 0.5, sd + 2)) * 0.5; c = mix(c, c * rgb(0xc2bab0), st * 0.8)
    w = f.o.get('wicket')
    if w:
        x0, x1, y1 = w
        e = np.minimum(np.minimum(np.abs(X - x0), np.abs(X - x1)) + 9 * (Y > y1), np.abs(Y - y1) + 9 * ((X < x0) | (X > x1)))
        c = mix(c, c * 0.30, sm(0.016, 0.008, e)); c = mix(c, c * 1.22, sm(0.045, 0.03, e) * (1 - sm(0.018, 0.012, e)) * 0.7)
        hx, hy = x0 + 0.13, 1.02                                                                             # its handle on a plate
        plate = sm(0.004, 0.0, np.maximum(np.abs(X - hx) - 0.022, np.abs(Y - hy) - 0.11)); c = mix(c, rgb(0xb9bcc0), plate)
        lever = sm(0.004, 0.0, np.maximum(np.abs(X - hx - 0.055) - 0.075, np.abs(Y - hy - 0.03) - 0.011)); c = mix(c, rgb(0x5d6066), lever)
        hand = sm(0.32, 0.05, np.hypot(X - hx, (Y - hy) * 0.7)) * sm(0.35, 0.7, vn(X * 13, Y * 13, sd + 7)); c = mix(c, c * 0.8, hand * 0.5)
    for x, yy, l, k in f.o.get('scuffs', ()):
        m = sm(0.03, 0.008, np.abs(Y - yy - 0.02 * np.sin(X * 11))) * sm(x, x + 0.06, X) * sm(x + l, x + l * 0.5, X); c = mix(c, rgb(0x2f3034), m * k)
    c = _mud(f, c, 0.75, 0.42, 0x7d746a)
    f.r = 0.5 + 0.3 * sm(0.5, 0.0, Y)
    return c, h


def gloom(f):
    """A workshop's dark inside seen through its open door: a warm lamp somewhere, shelves with boxes on them, a floor."""
    X, Y, sd = f.X, f.Y, f.seed
    w, H = f.o['wide'], f.o['high']; x, y = X / w, Y / H
    c = mix(rgb(0x2a2624), rgb(0x4d4337), sm(0.1, 0.9, y) * sm(0.9, 0.2, np.abs(x)))
    lamp = np.exp(-((X - 0.35) ** 2 + (Y - H * 0.80) ** 2) / 0.35); c = mix(c, rgb(0xd8b27a), np.clip(lamp, 0, 1) * 0.65)
    for row, ys in enumerate((1.05, 1.62, 2.18)):
        c = mix(c, rgb(0x6d5f4c), sm(0.03, 0.015, np.abs(Y - ys)))
        k = np.floor(X / 0.23 + row * 0.37); hb = 0.12 + 0.28 * _lat(k, k * 0 + row, sd); on = (Y > ys + 0.02) & (Y < ys + hb) & (_lat(k, k * 0 + row, sd + 2) > 0.25)
        hue = np.stack([_lat(k, k * 0 + row, sd + q) for q in (5, 6, 7)], -1) * 0.35 + 0.18
        c = np.where(on[..., None], hue * rgb(0xe8cfa8), c)
    c = mix(c, rgb(0x2b2c30), sm(0.02, 0.0, np.maximum(np.abs(X + 0.45) - 0.62, np.abs(Y - 0.52) - 0.36)))      # something under a cover
    c = mix(c, rgb(0x5b5148), sm(0.16, 0.0, Y))
    return c * (0.9 + 0.2 * vn(X * 30, Y * 30, sd))[..., None], np.zeros(X.shape)


def number(f):
    """A small plate with a word on it: o['mask'] read over the whole face."""
    m = f.o['mask']; i = np.clip((f.S / f.w * m.shape[1]).astype(int), 0, m.shape[1] - 1); j = np.clip(((1 - f.T / f.h) * m.shape[0]).astype(int), 0, m.shape[0] - 1)
    c = f.base * (1 + 0.08 * (fbm(f.X * 9, f.Y * 9, f.seed, 3) - 0.5))[..., None]
    c = mix(c, rgb(f.o.get('ink', 0xf2efe9)), m[j, i]); e = np.minimum(np.minimum(f.S, f.w - f.S), np.minimum(f.T, f.h - f.T)); c = mix(c, c * 0.75, sm(0.012, 0.005, e))
    return c, np.zeros(f.X.shape)


def louvre(f):
    """A machine's slatted side."""
    c, h = kit.painted(f); q = (f.Y / 0.06) % 1.0
    c = c * (1 - 0.5 * sm(0.45, 0.1, q))[..., None]
    return c, h


def fan(f):
    """A cooler's face: a round grille over dark blades, about o['at'] (x, y, r)."""
    c, h = kit.painted(f)
    for x, y, r in f.o['at']:
        d = np.hypot(f.X - x, f.Y - y); a = np.arctan2(f.Y - y, f.X - x)
        c = mix(c, rgb(0x2b2d31) * (0.7 + 0.8 * sm(0.2, 0.9, np.abs(np.sin(a * 1.5 + d * 6))))[..., None], sm(r, r - 0.008, d))
        ring = sm(0.35, 0.2, np.abs(((d / r * 7) % 1.0) - 0.5)) * (d < r); c = mix(c, f.base * 0.85, ring * 0.65)
        c = mix(c, f.base * 0.7, sm(0.05 * r / 0.2, 0.02, d) * 0.9); c = mix(c, c * 0.5, sm(0.012, 0.004, np.abs(d - r)))
    return c, h


kit.PAINT.update(panel=panel, pane=pane, leaf=leafpaint, gloom=gloom, number=number, louvre=louvre, fan=fan)
kit.ROUGH.update(panel=0.5, pane=0.08, leaf=0.5, gloom=0.9, number=0.5, louvre=0.5, fan=0.5)

WALL, DOOR, FRAME, TRIM, PLINTH, STEEL = 0xe3e1db, 0x59626e, 0xa9adb2, 0x4b4e54, 0xa49a8c, 0x93989f
OUT = 0.15                                                           # a wall's front before the map's own


def face(u, kind, xs, ys, z, col, holes=(), **k):
    """An upright wall at z, its corners at every x and y of the lists, cells left out for what lies in it."""
    return u.grid(kind, [[(x, y, z) for x in xs] for y in ys], col, (0, 0, 1), holes=holes, **k)

def reveal(u, x0, x1, y0, y1, z0, z1, col, sill=True, kind='painted', dens=0.5):
    """The four sides of an opening from the wall's front (z1) in to what lies in it (z0)."""
    o = dict(mud=0, chips=9)
    u.quad(kind, (x0, y0, z1), (x0, y0, z0), (x0, y1, z0), (x0, y1, z1), col, (1, 0, 0), dens=dens, o=o)
    u.quad(kind, (x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0), col, (-1, 0, 0), dens=dens, o=o)
    u.quad(kind, (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), col, (0, -1, 0), dens=dens, o=o)
    if sill: u.quad(kind, (x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0), col, (0, 1, 0), dens=dens, o=o)

def window(u, x0, x1, y0, y1, z, cuts=(), frame=0xd9d9d6, fw=0.06, glass=0x46525f, key=None, sill=None, blinds=0.72, dens=1.0):
    """A window whose frame stands at z, its panes 2 cm behind the frame's face; cuts: where its uprights are."""
    o = dict(mud=0, chips=9, dirt=0.2); xs = [x0, *cuts, x1]
    u.quad('pane', (x0, y0, z - 0.02), (x1, y0, z - 0.02), (x1, y1, z - 0.02), (x0, y1, z - 0.02), glass, (0, 0, 1), key=key, dens=dens, o=dict(jx=list(cuts), blinds=blinds))
    for a, b, c, d in [(x0, x1, y0, y0 + fw), (x0, x1, y1 - fw, y1)] + [((x if i else x + fw / 2) - fw / 2 - (0 if i < len(xs) - 1 else fw / 2), (x if i else x + fw / 2) + fw / 2 - (0 if i < len(xs) - 1 else fw / 2), y0 + fw, y1 - fw) for i, x in enumerate(xs)]:
        u.box('painted', a, b, c, d, z - 0.02, z, frame, skip='b', o=o, dens=0.45)
    if sill is not None: u.box('steel', x0 - 0.04, x1 + 0.04, y0 - 0.03, y0, z - 0.02, z + sill, 0xb5b8bc, skip='b', o=dict(mud=0, rust=0.05), dens=0.6)


# ---- the garage rows' white wall, 4.6 m of it and 4.6 high (the game cuts it to length and height), three kinds
M, H = 4.6, 4.62
JY = [1.33, 2.38, 3.43]
def wall(name, seed, scuffs, jx, extra=None):
    u = unit(name, seed); u.blocks = [(-1, M + 1, H, H + 0.1, -0.1, 0.21)]
    face(u, 'panel', [0, M], [0.27, H], OUT, WALL, key=name, o=dict(jx=jx, jy=JY, top=H, y0=0.27, scuffs=scuffs))
    u.grid('concrete', [[(x, y, z) for x in (0, M)] for y, z in ((-0.45, OUT + 0.03), (0.25, OUT + 0.03), (0.262, OUT + 0.012))], PLINTH, (0, 0, 1), key=name + 'p', dens=0.8, o=dict(top=0.27, mud=0.8, moss=0.5))
    u.grid('steel', [[(x, y, z) for x in (0, M)] for y, z in ((0.262, OUT + 0.036), (0.276, OUT + 0.03), (0.30, OUT))], 0xb9bcc0, (0, 1, 1), key='drip', dens=0.5, o=dict(rust=0.1, mud=0.3))
    if extra: extra(u)
    lo = unit(name + '.lo', ground=False)
    lo.quad('panel', (0, 0.27, OUT), (M, 0.27, OUT), (M, H, OUT), (0, H, OUT), WALL, (0, 0, 1), key=name)
    lo.quad('concrete', (0, -0.45, OUT + 0.02), (M, -0.45, OUT + 0.02), (M, 0.27, OUT + 0.02), (0, 0.27, OUT + 0.02), PLINTH, (0, 0, 1), key=name + 'p')
def pipe(u):                                                         # the roof's water: a pipe with its hopper and clips
    x, z = 0.34, OUT + 0.06
    u.tube('painted', [(x, 0.02, z + 0.10), (x, 0.16, z), (x, 4.32, z)], 0.05, 6, 0x6a6e75, dens=0.6, o=dict(mud=0.7, chips=0.8, top=4.4))
    u.box('painted', x - 0.10, x + 0.10, 4.30, 4.56, OUT, OUT + 0.17, 0x6a6e75, skip='b', dens=0.5, o=dict(mud=0))
    for y in (0.9, 2.4, 3.8): u.box('steel', x - 0.07, x + 0.07, y, y + 0.035, OUT, OUT + 0.125, 0x8b9096, skip='b', dens=0.5, o=dict(mud=0, rust=0.7))
def vents(u):                                                        # a louvred vent, a socket box on the wall
    u.box('louvre', 2.0, 2.5, 3.0, 3.36, OUT, OUT + 0.035, 0xb7bac0, skip='b', o=dict(mud=0))
    u.box('painted', 3.5, 3.72, 1.25, 1.55, OUT, OUT + 0.11, 0xb9b6b0, skip='b', o=dict(mud=0.1)); u.tube('painted', [(3.61, 1.55, OUT + 0.04), (3.61, H - 0.02, OUT + 0.04)], 0.014, 4, 0x9a9ca0, dens=0.4, o=dict(mud=0))
def boxes(u):                                                        # a grey switch box, a hose on its reel
    u.box('painted', 2.9, 3.36, 1.05, 1.75, OUT, OUT + 0.17, 0x9ea2a6, skip='b', o=dict(mud=0.2, bolts=[(2.95, 1.7, 0.01), (3.31, 1.7, 0.01), (2.95, 1.1, 0.01), (3.31, 1.1, 0.01)]))
    u.tube('painted', [(3.13, 0.1, OUT + 0.04), (3.13, 1.05, OUT + 0.04)], 0.022, 4, 0x7d8186, dens=0.4)
    A = [2 * math.pi * i / 14 for i in range(15)]
    u.grid('rubber', [[(1.3 + r * math.cos(a), 1.32 + r * math.sin(a), OUT + z) for a in A] for r, z in ((0.10, 0.05), (0.14, 0.12), (0.25, 0.12), (0.28, 0.06), (0.25, 0.0))], 0x5c7f5f, (0, 0, 1), dens=0.8, o=dict(mud=0, top=9))
wall('wall0', 11, [(1.1, 0.62, 0.8, 0.5), (3.0, 0.9, 0.35, 0.4)], [2.3], pipe)
wall('wall1', 12, [(0.5, 0.45, 0.5, 0.5)], [3.9], vents)
wall('wall2', 13, [(2.2, 0.7, 1.1, 0.45), (3.6, 1.1, 0.3, 0.4)], [0.8], boxes)
# (a plain one for ends, narrow strips and over the doors)
wall('wall3', 14, [], [1.6])

# the roof's edge over a wall: a dark folded flashing with a small gutter's lip, 2.4 m
u = unit('cap', 21, ground=False); u.blocks = [(-1, 4, -4, -0.02, -0.1, OUT)]
P = [(0.105, -0.25), (0.125, -0.02), (0.135, 0.17), (0.125, 0.20), (-0.075, 0.205), (-0.085, 0.19), (-0.075, 0.15)]
u.grid('painted', [[(x, y, z) for x in (0, 2.4)] for y, z in P], TRIM, (0, 0, -1) if False else (0, 1, 0.4), o=dict(mud=0, chips=0.86, dirt=0.3, top=0.2), dens=0.8)
for x in (0.0,): u.box('painted', x, x + 0.05, -0.07, 0.138, 0.19, 0.212, TRIM, skip='b', dens=0.4, o=dict(mud=0))


# ---- a garage's door to the pit lane, shut: a steel frame round it, the sectional leaf lying in it; the leaf by itself (it
# rolls up as a car comes) and the leaf half way up; the narrow one with a wicket and its window
LW, LH = 4.8, 3.9
def leaf(u, x0, x1, y0, y1, z, seed_o, key, sections, y_from=0.0):
    ys = []
    n = sections; h = (y1 - y0) / n
    for k in range(n): ys += [(y0 + k * h + 0.004, z), (y0 + k * h + 0.016, z + 0.014), (y0 + (k + 1) * h - 0.016, z + 0.014), (y0 + (k + 1) * h - 0.004, z)]
    u.grid('leaf', [[(x, y, d) for x in (x0, x1)] for y, d in ys], DOOR, (0, 0, 1), key=key, o=seed_o)
    u.box('rubber', x0, x1, y0 - 0.03, y0 + 0.035, z - 0.01, z + 0.022, 0x26272b, skip='b', dens=0.5, o=dict(mud=0.4))
SC = [(-1.9, 0.35, 0.9, 0.5), (-0.6, 0.55, 0.5, 0.35), (0.2, 0.28, 0.6, 0.45)]
def frame(u, w, h, z=0.195):
    o = dict(mud=0.6, chips=0.80, dirt=0.4, top=h)
    for sg in (-1, 1): u.box('painted', sg * w / 2, sg * (w / 2 + 0.10), -0.06, h + 0.10, 0.0, z, FRAME, skip='bd', o=o, dens=0.8)
    u.box('painted', -w / 2, w / 2, h, h + 0.10, 0.0, z, FRAME, skip='blr', o=dict(mud=0, chips=0.8, dirt=0.4), dens=0.8)
u = unit('gate', 31); u.blocks = [(-3, -2.5, 0, 4.6, -0.2, OUT), (2.5, 3, 0, 4.6, -0.2, OUT), (-3, 3, 4.0, 4.6, -0.2, OUT), (-3, 3, 4.6, 4.72, -0.2, 0.21)]
leaf(u, -LW / 2, LW / 2, 0.0, LH, 0.078, dict(wicket=(0.8, 1.72, 2.12), scuffs=SC), 'leaf', 8); frame(u, LW, LH)
lo = unit('gate.lo', ground=False); lo.quad('leaf', (-LW / 2, 0, 0.09), (LW / 2, 0, 0.09), (LW / 2, LH, 0.09), (-LW / 2, LH, 0.09), DOOR, (0, 0, 1), key='leaf')
u = unit('leaf', 31); leaf(u, -LW / 2, LW / 2, 0.0, LH, 0.0, {}, 'leaf', 8)
u.quad('flat', (LW / 2, 0, -0.01), (-LW / 2, 0, -0.01), (-LW / 2, LH, -0.01), (LW / 2, LH, -0.01), 0x9a9da2, (0, 0, -1), dens=0.15)
u = unit('frame', 32); u.blocks = [(-3, -2.5, 0, 4.6, -0.2, OUT), (2.5, 3, 0, 4.6, -0.2, OUT)]; frame(u, LW, LH)
# (half way up: its lower four sections where the upper four were, the rest gone in under the ceiling)
u = unit('leafhalf', 33); leaf(u, -LW / 2, LW / 2, LH / 2, LH, 0.115, dict(scuffs=[(x, y + LH / 2, l, k) for x, y, l, k in SC]), 'leafhalf', 4)
u.quad('flat', (LW / 2, LH / 2, 0.11), (-LW / 2, LH / 2, 0.11), (-LW / 2, LH, 0.11), (LW / 2, LH, 0.11), 0x9a9da2, (0, 0, -1), dens=0.15)
u = unit('gaten', 34); u.blocks = [(-3, -2.1, 0, 4.6, -0.2, OUT), (2.1, 3, 0, 4.6, -0.2, OUT), (-3, 3, 3.6, 4.6, -0.2, OUT)]
leaf(u, -2.0, 2.0, 0.0, 3.5, 0.078, dict(wicket=(-0.46, 0.46, 2.08), sec=3.5 / 7, scuffs=[(-1.6, 0.4, 0.8, 0.5)]), 'leafn', 7); frame(u, 4.0, 3.5)
window(u, -0.30, 0.30, 1.28, 1.86, 0.125, frame=0xd9dbdd, fw=0.045)
lo = unit('gaten.lo', ground=False); lo.quad('leaf', (-2, 0, 0.09), (2, 0, 0.09), (2, 3.5, 0.09), (-2, 3.5, 0.09), DOOR, (0, 0, 1), key='leafn')
# garage 22 as his photo has it, standing open on its warm lit mess
u = unit('mess', 35); u.blocks = [(-3, -1.6, 0, 4.6, -0.2, OUT), (1.6, 3, 0, 4.6, -0.2, OUT), (-3, 3, 3.4, 4.6, -0.2, OUT)]
u.quad('gloom', (-1.5, 0, -0.065), (1.5, 0, -0.065), (1.5, 3.3, -0.065), (-1.5, 3.3, -0.065), 0x3a332c, (0, 0, 1), key='gloom', o=dict(wide=1.5, high=3.3))
frame(u, 3.0, 3.3)
u.box('painted', -1.5, 1.5, 3.02, 3.3, -0.05, 0.17, 0x8b8f95, skip='bu', o=dict(mud=0))
u.box('wood', -1.42, -0.95, 0.0, 1.25, -0.06, 0.05, 0x9c7a52, skip='bd', o=dict(along='t', w=0.12)); u.box('painted', 0.9, 1.4, 0.0, 0.85, -0.06, 0.06, 0xa35b50, skip='bd')
lo = unit('mess.lo', ground=False); lo.quad('gloom', (-1.5, 0, 0.05), (1.5, 0, 0.05), (1.5, 3.3, 0.05), (-1.5, 3.3, 0.05), 0x3a332c, (0, 0, 1), key='gloom')


# ---- a garage's back to the paddock, 5 m of it: a person's door and a window lying in the wall, a lamp, a cooler
def back(name, seed, ac):
    u = unit(name, seed); u.blocks = [(-4, 4, H, H + 0.1, -0.1, 0.21)]
    xs, ys = [-2.5, -1.74, -0.66, -0.16, 1.36, 2.5], [0.27, 1.0, 2.24, 2.28, H]
    # (0,1,2: the door's columns; the plain wall's paint goes behind)
    face(u, 'panel', xs, ys, OUT, WALL, holes=((1, 1, 0, 1), (3, 1)), key=name, o=dict(jx=[-0.42], jy=JY, top=H, y0=0.27, scuffs=[(-2.3, 0.5, 0.4, 0.4)]))
    for a, b in ((-2.5, -1.74), (-0.66, 2.5)):
        u.grid('concrete', [[(x, y, z) for x in (a, b)] for y, z in ((-0.45, OUT + 0.03), (0.25, OUT + 0.03), (0.27, OUT))], PLINTH, (0, 0, 1), dens=0.7, o=dict(top=0.27, mud=0.8, moss=0.5))
    reveal(u, -1.74, -0.66, -0.02, 2.24, 0.06, OUT, 0xcfcdc7, sill=False)
    # the door: grey steel, a small pane, its lever, hinges, a kick plate
    u.quad('painted', (-1.74, -0.05, 0.075), (-0.66, -0.05, 0.075), (-0.66, 2.24, 0.075), (-1.74, 2.24, 0.075), 0x4c535c, (0, 0, 1), o=dict(chips=0.8, mud=0.6, top=2.24))
    for a, b, c, d in ((-1.74, -1.69, 0, 2.24), (-0.71, -0.66, 0, 2.24), (-1.69, -0.71, 2.19, 2.24)): u.box('painted', a, b, c, d, 0.07, 0.095, 0x7c8087, skip='b', dens=0.5, o=dict(mud=0.2))
    window(u, -1.45, -0.95, 1.38, 1.98, 0.09, frame=0x3c4249, fw=0.04)
    u.box('steel', -1.63, -0.77, 0.02, 0.22, 0.075, 0.08, 0xa2a6ab, skip='b', dens=0.7); u.box('steel', -0.86, -0.74, 1.02, 1.045, 0.075, 0.135, 0xb6babf, skip='b', dens=0.6); u.box('steel', -0.80, -0.76, 0.92, 1.12, 0.075, 0.083, 0xb6babf, skip='b', dens=0.6)
    reveal(u, -0.16, 1.36, 1.0, 2.24, 0.06, OUT, 0xcfcdc7)
    window(u, -0.16, 1.36, 1.0, 2.24, 0.095, cuts=(0.6,), sill=0.10)
    # the lamp over the door
    u.box('painted', -1.33, -1.07, 2.42, 2.54, OUT, OUT + 0.09, 0x4d5157, skip='b', dens=0.7, o=dict(mud=0)); u.box('glass', -1.30, -1.10, 2.40, 2.42, OUT + 0.01, OUT + 0.08, 0xd9cfae, dens=0.7)
    if ac:
        u.box('fan', 0.95, 1.80, 2.62, 3.22, OUT + 0.08, OUT + 0.40, 0xd5d6d4, skip='b', o=dict(at=[(1.24, 2.92, 0.235)], mud=0, chips=0.9, dirt=0.6, top=3.3))
        for x in (1.05, 1.68): u.box('steel', x, x + 0.04, 2.58, 2.62, OUT, OUT + 0.40, 0x8d9298, dens=0.4); u.bar('steel', (x + 0.02, 2.36, OUT), (x + 0.02, 2.60, OUT + 0.3), 0.03, 0x8d9298, dens=0.4)
        u.box('painted', 1.86, 1.93, 0.3, 3.0, OUT, OUT + 0.06, 0xd2d1cc, skip='b', dens=0.5, o=dict(mud=0.5))
    lo = unit(name + '.lo', ground=False); face(lo, 'panel', [-2.5, 2.5], [0.27, H], OUT, WALL, key=name)
    lo.quad('concrete', (-2.5, -0.45, OUT + 0.01), (2.5, -0.45, OUT + 0.01), (2.5, 0.27, OUT + 0.01), (-2.5, 0.27, OUT + 0.01), PLINTH, (0, 0, 1), dens=0.12)
    lo.quad('painted', (-1.74, 0, OUT + 0.01), (-0.66, 0, OUT + 0.01), (-0.66, 2.24, OUT + 0.01), (-1.74, 2.24, OUT + 0.01), 0x4c535c, (0, 0, 1), dens=0.12)
    lo.quad('pane', (-0.16, 1.0, OUT + 0.01), (1.36, 1.0, OUT + 0.01), (1.36, 2.24, OUT + 0.01), (-0.16, 2.24, OUT + 0.01), 0x5a6670, (0, 0, 1), dens=0.12)
back('back0', 41, True); back('back1', 42, False)
u = unit('ac', 43, ground=False); u.blocks = [(-1, 1, -2, 2, -0.1, OUT)]
u.box('fan', -0.46, 0.46, 0.0, 0.68, OUT + 0.08, OUT + 0.44, 0xd5d6d4, skip='b', o=dict(at=[(-0.12, 0.34, 0.27)], mud=0, chips=0.9, dirt=0.6, top=0.7))
for x in (-0.36, 0.30): u.box('steel', x, x + 0.04, -0.04, 0.0, OUT, OUT + 0.44, 0x8d9298, dens=0.4); u.bar('steel', (x + 0.02, -0.26, OUT), (x + 0.02, -0.02, OUT + 0.32), 0.03, 0x8d9298, dens=0.4)

# the garages' number plates
FONT = next((f for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf') if os.path.exists(f)), None)
def mask(text, w, h, share=0.62):
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); s = h
    while True:
        f = ImageFont.truetype(FONT, s) if FONT else ImageFont.load_default(s); b = d.textbbox((0, 0), text, font=f)
        if b[2] - b[0] <= w * 0.8 and b[3] - b[1] <= h * share: break
        s -= 2
    d.text(((w - b[2] - b[0]) / 2, (h - b[3] - b[1]) / 2), text, font=f, fill=255); return np.asarray(im, float) / 255
for n in range(1, 32):
    u = unit(f'n{n}', 300 + n, ground=False, dens=1.1)
    u.quad('number', (-0.22, 0, 0.022), (0.22, 0, 0.022), (0.22, 0.44, 0.022), (-0.22, 0.44, 0.022), 0xb03a36, (0, 0, 1), o=dict(mask=mask(str(n), 128, 128)))
    P = [[(x, y, z) for x, y in ((-0.22, 0), (0.22, 0), (0.22, 0.44), (-0.22, 0.44), (-0.22, 0))] for z in (0.0, 0.022)]
    u.grid('flat', P, 0x7d2f2d, about=(0, 0.22, 0.011), key='nedge', dens=0.4)


# ---- the two storey block's upper floor: 3.05 m of it, two windows in a band under a deep white fascia
UH = 3.27
for i in range(2):
    nm = f'up{i}'; u = unit(nm, 51 + i, ground=False); u.blocks = [(-1, 4, UH, UH + 0.1, -0.1, 0.21)]; w = 3.05
    face(u, 'panel', [0, 0.10, 1.47, 1.58, 2.95, w], [0, 0.42, 2.02, UH], OUT, WALL, holes=((1, 1), (3, 1)), key=nm, o=dict(jx=[0.0, w], jy=[2.12], top=UH, foot=0, dirt=0.6))
    for a, b, q in ((0.10, 1.47, 0), (1.58, 2.95, 1)):
        reveal(u, a, b, 0.42, 2.02, 0.05, OUT, 0xd3d1cb); window(u, a, b, 0.42, 2.02, 0.09, cuts=((a + b) / 2 - 0.15,), sill=0.09, blinds=0.55)
    if i == 0: u.tube('painted', [(0.0, 0, OUT + 0.055), (0.0, UH - 0.1, OUT + 0.055)], 0.045, 6, 0x4b4e54, dens=0.5, o=dict(mud=0, chips=0.86, top=UH))
    lo = unit(nm + '.lo', ground=False); face(lo, 'panel', [0, w], [0, UH], OUT, WALL, key=nm)
    for a, b in ((0.10, 1.47), (1.58, 2.95)): lo.quad('pane', (a, 0.42, OUT + 0.012), (b, 0.42, OUT + 0.012), (b, 2.02, OUT + 0.012), (a, 2.02, OUT + 0.012), 0x5a6670, (0, 0, 1), dens=0.12, key='loup')


# ---- the low block before the tower on the pit lane: 4 m of glass from the knee up between slim dark frames
u = unit('front', 55); u.blocks = [(-1, 5, 4.6, 4.72, -0.1, 0.21)]
face(u, 'panel', [0, 0.12, 3.88, 4.0], [0.0, 0.42, 3.05, 4.62], OUT, WALL, holes=((1, 1),), key='front', o=dict(jx=[0.0], jy=[3.35], top=4.62, foot=0.6))
reveal(u, 0.12, 3.88, 0.42, 3.05, 0.0, OUT, 0xbab8b2); window(u, 0.12, 3.88, 0.42, 3.05, 0.06, cuts=(1.06, 2.94), frame=0x3a3e45, fw=0.07, glass=0x3f4b57, sill=0.12, blinds=0.8)
lo = unit('front.lo', ground=False); face(lo, 'panel', [0, 4.0], [0, 4.62], OUT, WALL, key='front'); lo.quad('pane', (0.12, 0.42, OUT + 0.012), (3.88, 0.42, OUT + 0.012), (3.88, 3.05, OUT + 0.012), (0.12, 3.05, OUT + 0.012), 0x4c5863, (0, 0, 1), dens=0.12)


# ---- the tower's squares, each 3.25 m wide: white boards two by two, grey brown strips with a window right across; the
# ground floor's higher, a blank one and a glass door. Front at 0, a window 12 cm in
CLAD, WHITE, TW, T1, T0 = 0x625d57, 0xe6e6e3, 3.25, 4.35, 5.2
def square(name, seed, high, foot):
    u = unit(name, seed, ground=foot > 0, dens=0.95)
    o = dict(jx=[TW * 0.36 if seed % 2 else TW * 0.52], jy=[high * 0.52], top=high, foot=foot, dirt=0.42, jw=0.008, bolts=[(x, y, 0.007) for x in (0.05, TW - 0.05) for y in np.arange(0.3, high, 0.6)])
    face(u, 'panel', [0, TW], [-0.4 if foot else 0, high], 0, WHITE, key=name, o=o)
    lo = unit(name + '.lo', ground=False); face(lo, 'panel', [0, TW], [-0.4 if foot else 0, high], 0, WHITE, key=name)
square('tw0', 61, T1, 0); square('tw1', 62, T1, 0); square('tw2', 63, T0, 0.7)
def dark(name, seed, cuts):
    u = unit(name, seed, ground=False, dens=0.95); a, b = 0.72, 3.42
    face(u, 'panel', [0, TW], [0, a, b, T1], 0, CLAD, holes=((0, 1),), key=name, o=dict(jx=[TW * k / 4 for k in (1, 2, 3)], jy=[], top=T1, foot=0, dirt=0.35, jw=0.008))
    o = dict(mud=0, chips=9)
    u.quad('painted', (0, a, 0), (TW, a, 0), (TW, a, -0.12), (0, a, -0.12), 0x4b4d50, (0, 1, 0), dens=0.4, o=o); u.quad('painted', (0, b, -0.12), (TW, b, -0.12), (TW, b, 0), (0, b, 0), 0x3c3e41, (0, -1, 0), dens=0.4, o=o)
    window(u, 0.0, TW, a, b, -0.07, cuts=cuts, frame=0x34373c, fw=0.075, glass=0x414d59, sill=0.10, blinds=0.8)
    for x, q in ((0.0, 1), (TW, -1)): u.quad('painted', (x, a, -0.12), (x, a, 0), (x, b, 0), (x, b, -0.12), 0x45474b, (q, 0, 0), dens=0.4, o=o)
    lo = unit(name + '.lo', ground=False); face(lo, 'panel', [0, TW], [0, T1], 0, CLAD, key=name)
    lo.quad('pane', (0, a, 0.012), (TW, a, 0.012), (TW, b, 0.012), (0, b, 0.012), 0x414d59, (0, 0, 1), dens=0.12)
dark('tb0', 64, (0.95, 1.62)); dark('tb1', 65, (1.75, 2.45))
u = unit('tb2', 66, dens=0.95); face(u, 'panel', [0, TW], [-0.4, T0], 0, CLAD, key='tb2', o=dict(jx=[TW * k / 4 for k in (1, 2, 3)], jy=[2.6], top=T0, foot=0.6, dirt=0.35, jw=0.008))
lo = unit('tb2.lo', ground=False); face(lo, 'panel', [0, TW], [-0.4, T0], 0, CLAD, key='tb2')
u = unit('tb3', 67, dens=0.95)                                       # the glass door at its foot, a strip of cladding over it
face(u, 'panel', [0, TW], [3.3, T0], 0, CLAD, key='tb3', o=dict(jx=[TW * k / 4 for k in (1, 2, 3)], jy=[], top=T0, foot=0, dirt=0.35, jw=0.008))
u.quad('painted', (0, 3.3, -0.12), (TW, 3.3, -0.12), (TW, 3.3, 0), (0, 3.3, 0), 0x3c3e41, (0, -1, 0), dens=0.4, o=dict(mud=0, chips=9))
window(u, 0.0, TW, 0.0, 3.3, -0.06, cuts=(1.05, 2.15), frame=0x34373c, fw=0.075, glass=0x47535f, blinds=0.95)
u.box('painted', 0.0, TW, 2.22, 2.30, -0.08, -0.05, 0x34373c, skip='b', dens=0.45, o=dict(mud=0)); u.box('steel', 2.04, 2.07, 0.85, 1.45, -0.06, 0.0, 0xc0c3c7, dens=0.6); u.box('steel', 1.13, 1.16, 0.85, 1.45, -0.06, 0.0, 0xc0c3c7, dens=0.6)
for x, q in ((0.0, 1), (TW, -1)): u.quad('painted', (x, 0, -0.12), (x, 0, 0), (x, 3.3, 0), (x, 3.3, -0.12), 0x45474b, (q, 0, 0), dens=0.4, o=dict(mud=0.3))
lo = unit('tb3.lo', ground=False); face(lo, 'panel', [0, TW], [3.3, T0], 0, CLAD, key='tb3'); lo.quad('pane', (0, 0, 0), (TW, 0, 0), (TW, 3.3, 0), (0, 3.3, 0), 0x47535f, (0, 0, 1), dens=0.12)
# its roof: the coping round it (2 m), grey felt in strips
u = unit('coping', 68, ground=False)
u.grid('steel', [[(x, y, z) for x in (0, 2.0)] for y, z in ((-0.09, 0.03), (0.0, 0.035), (0.03, 0.03), (0.035, -0.28), (-0.16, -0.285))], 0xa9adb1, (0, 1, 0.3), o=dict(rust=0.1, mud=0, per=2), dens=0.6)
u = unit('felt', 69, ground=False, dens=0.4)
u.quad('painted', (0, 0, 4), (4, 0, 4), (4, 0, 0), (0, 0, 0), 0x64666a, (0, 1, 0), o=dict(mud=0, chips=0.83, shade=lambda f: 1 - 0.25 * sm(0.03, 0.01, np.abs((f.X % 1.0) - 0.5)) - 0.12 * sm(0.5, 0.75, fbm(f.X * 0.8, f.Z * 0.8, 5, 3))))


# ---- on the roofs: coolers with their fans, a duct's box, masts with aerials, a dish, vents
u = unit('cooler', 71, ground=True)
u.box('louvre', -1.1, 1.1, 0.16, 1.35, -0.5, 0.5, 0xb9bcbe, skip='fd', o=dict(mud=0, dirt=0.6, top=1.35), dens=0.6)
u.quad('fan', (-1.1, 0.16, 0.5), (1.1, 0.16, 0.5), (1.1, 1.35, 0.5), (-1.1, 1.35, 0.5), 0xb9bcbe, (0, 0, 1), o=dict(at=[(-0.55, 0.77, 0.42), (0.55, 0.77, 0.42)], mud=0, dirt=0.6, top=1.35))
for x in (-0.9, 0.9): u.box('steel', x - 0.06, x + 0.06, 0, 0.16, -0.5, 0.5, 0x8b9096, dens=0.4)
u = unit('duct', 72, ground=True)
u.box('steel', -2.1, 2.1, 0.12, 0.72, -0.6, 0.6, 0xa9aeb2, o=dict(rust=0.12, mud=0, shade=lambda f: 1 - 0.35 * sm(0.02, 0.006, np.abs(((f.X + 9) % 1.05) - 0.5))), dens=0.6)
u.box('steel', 1.3, 2.0, 0.72, 1.35, -0.5, 0.5, 0xa9aeb2, o=dict(rust=0.12, mud=0), dens=0.6)
for x in (-1.6, 0, 1.6): u.box('steel', x - 0.05, x + 0.05, 0, 0.12, -0.55, 0.55, 0x8b9096, dens=0.4)
u = unit('mast', 73, ground=True, dens=0.7)
u.lathe('steel', 0, 0, [(0.055, 0), (0.05, 3.1), (0.0, 3.12)], 6, 0xa4a8ad, dens=0.6)
for a in (0.3, 2.4, 4.5):
    c, s = math.cos(a), math.sin(a)
    u.bar('painted', (0.24 * c, 1.7, 0.24 * s), (0.24 * c, 3.0, 0.24 * s), 0.16, 0xd9dad8, o=dict(mud=0, top=3.0)); u.bar('steel', (0, 2.2, 0), (0.2 * c, 2.2, 0.2 * s), 0.05, 0x8b9096, dens=0.4)
u.box('concrete', -0.45, 0.45, 0, 0.14, -0.45, 0.45, 0xa9a196, dens=0.4)
u = unit('dish', 74, ground=True, dens=0.7)
u.lathe('steel', 0, 0, [(0.035, 0), (0.035, 0.9)], 5, 0x9a9ea3, dens=0.5)
A = [2 * math.pi * i / 12 for i in range(13)]
u.grid('painted', [[(r * math.cos(a), 0.95 + r * math.sin(a) * 0.92 + z * 0.35, 0.10 + z) for a in A] for r, z in ((0.01, 0.0), (0.22, 0.03), (0.42, 0.11))], 0xd2cdbd, (0, 0, 1), smooth=True, back=True, o=dict(mud=0))
u = unit('vent', 75, ground=True, dens=0.6)
u.lathe('steel', 0, 0, [(0.16, 0), (0.16, 0.42), (0.26, 0.44), (0.26, 0.52), (0.02, 0.62)], 8, 0x9ea3a8, smooth=False, o=dict(rust=0.2, mud=0))


# ---- the red railing: four boards on dark posts, 2 m; the stairs along the tower, two flights and a landing
RED = 0xb23b37
BOARDS = [(0.06, 0.29), (0.40, 0.63), (0.74, 0.97), (1.08, 1.31)]
def rail(u, x0, x1, o=None, posts=(1.0,)):
    for k, (a, b) in enumerate(BOARDS):
        u.quad('painted', (x0, a, 0.02), (x1, a, 0.02), (x1, b, 0.02), (x0, b, 0.02), RED, (0, 0, 1), key=f'rb{k % 2}', o=dict(mud=0, chips=0.80, dirt=0.35, top=b, bolts=[(1.0, a + 0.05, 0.009), (1.0, b - 0.05, 0.009)]))
        u.quad('painted', (x1, a, -0.02), (x0, a, -0.02), (x0, b, -0.02), (x1, b, -0.02), RED, (0, 0, -1), key=f'rb{k % 2}')
        u.quad('painted', (x0, b, 0.02), (x1, b, 0.02), (x1, b, -0.02), (x0, b, -0.02), RED, (0, 1, 0), key='rbt', dens=0.6, o=dict(mud=0, chips=0.72))
        u.quad('painted', (x0, a, -0.02), (x1, a, -0.02), (x1, a, 0.02), (x0, a, 0.02), RED, (0, -1, 0), key='rbt')
    for x in posts: u.box('painted', x - 0.03, x + 0.03, -0.1, 1.29, -0.08, -0.02, 0x55302f, dens=0.5, o=dict(mud=0, chips=0.74))
u = unit('rail', 81, ground=True); rail(u, 0, 2.0)
lo = unit('rail.lo', ground=False)
for k, (a, b) in enumerate(BOARDS):
    lo.quad('painted', (0, a, 0), (2, a, 0), (2, b, 0), (0, b, 0), RED, (0, 0, 1), key=f'rb{k % 2}', back=True)
# (the board along the pit lane under the terrace's edge)
u = unit('band', 82, ground=False); u.box('painted', 0, 2.4, 0, 0.53, 0.0, 0.06, RED, skip='blr', o=dict(mud=0, chips=0.80, dirt=0.5, top=0.53, jx=[0.0]))

u = unit('stairs', 83, ground=True)
RUN, RISE, SW = 12.1, 4.44, 1.5
NA, NB = 13, 11; r = RISE / (NA + NB); LA, LL = 4.6, 3.0; ta, tb = LA / NA, (RUN - LA - LL) / NB
path = [(0.0, 0.0), (LA, NA * r), (LA + LL, NA * r), (RUN, RISE)]                                           # where its boards bend
for k in range(NA + NB):
    x = k * ta if k < NA else LA + LL + (k - NA) * tb; t = ta if k < NA else tb; y = (k + 1) * r
    if k == NA - 1: t = ta + LL                                                                             # (the last step of the first flight is the landing)
    P = [[(x - 0.02, y - 0.05, z) for z in (SW / 2, -SW / 2)], [(x - 0.02, y, z) for z in (SW / 2, -SW / 2)], [(x + t, y, z) for z in (SW / 2, -SW / 2)]]
    u.grid('steel', P, 0x8f9397, (-0.3, 1, 0), key='tread' if k != NA - 1 else 'landing', dens=0.7, o=dict(rust=0.35, mud=0, shade=lambda f: 0.82 + 0.18 * (np.abs(((f.Z / 0.04) % 1.0) - 0.5) > 0.2)))
    u.quad('steel', (x, y - 0.05, -SW / 2), (x + t, y - 0.05, -SW / 2), (x + t, y - 0.05, SW / 2), (x, y - 0.05, SW / 2), 0x6f7276, (0, -1, 0), key='under', dens=0.3)
def along(y0, y1, z, front, key, col=RED, o=None, dens=0.8):
    a = [[(x, y + y0, z) for x, y in path], [(x, y + y1, z) for x, y in path]]
    u.grid('painted', a, col, (0, 0, front), key=key, dens=dens, o=o or dict(mud=0, chips=0.80, dirt=0.35, top=9))
for k, (a, b) in enumerate(BOARDS):
    for z, f in ((SW / 2 + 0.05, 1), (SW / 2 + 0.01, -1)): along(a, b, z, f, f'sb{k % 2}')
    u.grid('painted', [[(x, y + b, SW / 2 + 0.05) for x, y in path], [(x, y + b, SW / 2 + 0.01) for x, y in path]], RED, (0, 1, 0), key='sbt', dens=0.5, o=dict(mud=0, chips=0.74))
for z0, z1 in ((SW / 2, SW / 2 + 0.05), (-SW / 2 - 0.05, -SW / 2)):                                         # the steel under each side
    along(-0.30, 0.03, z1, 1, 'str'); along(-0.30, 0.03, z0, -1, 'str')
    u.grid('painted', [[(x, y - 0.30, z0) for x, y in path], [(x, y - 0.30, z1) for x, y in path]], RED, (0, -1, 0), key='sbt')
for f in np.linspace(0.03, 0.99, 9):
    x = f * RUN; y = np.interp(x, [p[0] for p in path], [p[1] for p in path]); u.box('painted', x - 0.03, x + 0.03, y - 0.1, y + 1.28, SW / 2 - 0.05, SW / 2 + 0.01, 0x55302f, skip='d', dens=0.4, o=dict(mud=0))
for x in (LA + 0.1, LA + LL - 0.1, RUN - 0.25):
    y = np.interp(x, [p[0] for p in path], [p[1] for p in path]) - 0.05
    for z in (SW / 2 - 0.06, -SW / 2 + 0.06): u.box('painted', x - 0.05, x + 0.05, 0, y, z - 0.05, z + 0.05, 0x8d3431, skip='ud', dens=0.5, o=dict(mud=0.6, top=y))
u.tube('steel', [(x, y + 1.0, -SW / 2 + 0.03) for x, y in path], 0.022, 5, 0xb5b8bc, dens=0.4)


# ---- the paddock's lamp posts, 9 m, their arm to the front; the pots at the tower's foot
u = unit('lamp', 91, dens=0.5, ground=True)
u.lathe('steel', 0, 0, [(0.10, 0.0), (0.095, 1.1), (0.075, 1.16), (0.05, 8.8), (0.0, 8.82)], 8, 0xa2a6ab, o=dict(rust=0.12, mud=0.6))
u.tube('steel', [(0, 8.6, 0), (0, 8.9, 0.25), (0, 8.98, 0.8)], 0.032, 5, 0xa2a6ab, dens=0.5)
u.box('painted', -0.15, 0.15, 8.93, 9.03, 0.55, 1.20, 0x4f5359, o=dict(mud=0, chips=0.9), dens=1.2); u.quad('glass', (-0.12, 8.925, 0.62), (0.12, 8.925, 0.62), (0.12, 8.925, 1.12), (-0.12, 8.925, 1.12), 0xe6dcc0, (0, -1, 0))
u.box('steel', -0.13, 0.13, 0.0, 0.03, -0.13, 0.13, 0x8b9096, dens=0.6); u.box('painted', -0.05, 0.05, 0.55, 0.85, 0.09, 0.105, 0x85898e, skip='b', dens=0.8)
lo = unit('lamp.lo', ground=False, dens=0.05); lo.lathe('steel', 0, 0, [(0.09, 0.0), (0.05, 8.8)], 4, 0xa2a6ab); lo.box('painted', -0.15, 0.15, 8.93, 9.03, 0.0, 1.2, 0x4f5359)
u = unit('pot', 92, ground=True)
c = 0.29; P = [[(sx * (0.23 + 0.06 * t) , y, sz * (0.23 + 0.06 * t)) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1), (-1, 1))] for y, t in ((0, 0), (0.52, 1))]
u.grid('concrete', P, 0x55575c, about=(0, 0.26, 0), o=dict(mud=0.5, moss=0.2, top=0.52)); u.quad('flat', (-c, 0.48, c), (c, 0.48, c), (c, 0.48, -c), (-c, 0.48, -c), 0x4a3c30, (0, 1, 0), dens=0.5)


# ---- a garage's inside, 6.2 m wide and 6.9 deep, its front to +z at 0: the floor's joints and oil, white walls with a grey
# band, a bench with drawers under a board of tools, shelves, a rack of tyres, chests; two rows of strip lights whose light
# Blender carries round the room (the game stretches it to each garage's own width and depth)
IW, D, RH = 3.1, 6.9, 4.2
u = unit('room', 101, dens=0.62, ground=False); u.lamps = [(x, RH - 0.14, z, 1.2, 0.16, 62) for x in (-1.1, 1.1) for z in (-2.1, -5.0)]
u.blocks = [(-IW - 1, -2.4, 0, 5, -0.28, 0.2), (2.4, IW + 1, 0, 5, -0.28, 0.2), (-IW - 1, IW + 1, 3.9, 5, -0.28, 0.2)]
def floor(f):
    c = f.base * (1 + 0.10 * (fbm(f.X * 0.9, f.Z * 0.9, 3, 4) - 0.5) + 0.04 * (vn(f.X * 60, f.Z * 60, 4) - 0.5))[..., None]
    oil = sm(0.63, 0.80, fbm(f.X * 1.6 + 4, f.Z * 1.3, 8, 4)) * sm(2.4, 0.6, np.abs(f.X)); c = mix(c, c * 0.45, oil * 0.8)
    for x in (-0.86, 0.86): c = mix(c, c * 0.6, sm(0.16, 0.05, np.abs(f.X - x + 0.05 * np.sin(f.Z * 1.3))) * 0.5 * (0.5 + 0.5 * vn(f.X * 20, f.Z * 3, 6)))
    d = np.minimum(np.abs(((f.Z + 20) % 1.725)), np.abs(f.X)); c = mix(c, c * 0.45, sm(0.012, 0.005, d))
    f.r = 0.35 + 0.3 * (1 - oil); return c, np.zeros(f.X.shape)
def inwall(f):
    s = f.X + f.Z; c = f.base * (1 + 0.05 * (fbm(s * 1.1, f.Y, f.seed, 3) - 0.5))[..., None]
    c = mix(c, rgb(0x7b8087) * (1 + 0.06 * (vn(s * 9, f.Y * 9, 2) - 0.5))[..., None], sm(1.03, 1.02, f.Y)); c = mix(c, rgb(0xb0554c), sm(0.02, 0.014, np.abs(f.Y - 1.05)))
    c = mix(c, c * 0.6, sm(0.006, 0.002, np.abs(((s + 30) % 1.15) - 0.5)) * 0.6); return mix(c, c * 0.7, sm(0.4, 0.0, f.Y) * sm(0.3, 0.8, fbm(s * 4, f.Y * 5, 7, 3)) * 0.8), np.zeros(f.X.shape)
kit.PAINT.update(floor=floor, inwall=inwall); kit.ROUGH.update(floor=0.5, inwall=0.8)
FZ = 0.2                                                             # (the reveal comes out to the wall's front)
u.quad('floor', (-IW, 0, -0.3), (IW, 0, -0.3), (IW, 0, -D), (-IW, 0, -D), 0x8b8c8f, (0, 1, 0)); u.quad('floor', (-2.4, 0, FZ), (2.4, 0, FZ), (2.4, 0, -0.3), (-2.4, 0, -0.3), 0x85868a, (0, 1, 0), dens=0.6)
IN = 0xd9dad8
u.quad('inwall', (-IW, 0, -D), (IW, 0, -D), (IW, RH, -D), (-IW, RH, -D), IN, (0, 0, 1)); u.quad('inwall', (-IW, 0, -0.3), (-IW, 0, -D), (-IW, RH, -D), (-IW, RH, -0.3), IN, (1, 0, 0), dens=0.8); u.quad('inwall', (IW, 0, -D), (IW, 0, -0.3), (IW, RH, -0.3), (IW, RH, -D), IN, (-1, 0, 0), dens=0.8)
u.quad('sheet', (-IW, RH, -D), (IW, RH, -D), (IW, RH, -0.3), (-IW, RH, -0.3), 0xc3c5c6, (0, -1, 0), dens=0.4, o=dict(rib=0.33, mud=0, chips=9))
for a, b in ((-IW, -2.4), (2.4, IW)): u.quad('inwall', (b, 0, -0.3), (a, 0, -0.3), (a, RH, -0.3), (b, RH, -0.3), IN, (0, 0, -1), dens=0.3)
u.quad('inwall', (2.4, 3.9, -0.3), (-2.4, 3.9, -0.3), (-2.4, RH, -0.3), (2.4, RH, -0.3), IN, (0, 0, -1), dens=0.3)
for sg in (-1, 1): u.quad('painted', (sg * 2.4, 0, FZ), (sg * 2.4, 0, -0.3), (sg * 2.4, 3.9, -0.3), (sg * 2.4, 3.9, FZ), FRAME, (-sg, 0, 0), dens=0.6, o=dict(mud=0.4))
u.quad('painted', (-2.4, 3.9, -0.3), (2.4, 3.9, -0.3), (2.4, 3.9, FZ), (-2.4, 3.9, FZ), FRAME, (0, -1, 0), dens=0.4, o=dict(mud=0))
for x in (-1.1, 1.1):                                                # the strip lights in their trays, the door's rails under the ceiling
    for z in (-2.1, -5.0): u.box('painted', x - 0.66, x + 0.66, RH - 0.10, RH - 0.03, z - 0.13, z + 0.13, 0xe8e6de, skip='d', dens=0.4, o=dict(mud=0, chips=9)); u.quad('flat', (x - 0.6, RH - 0.105, z - 0.08), (x + 0.6, RH - 0.105, z - 0.08), (x + 0.6, RH - 0.105, z + 0.08), (x - 0.6, RH - 0.105, z + 0.08), 0xfffdf2, (0, -1, 0), dens=0.4, key='tubes')
for sg in (-1, 1): u.box('steel', sg * 2.44, sg * 2.50, 3.78, 3.86, -3.6, -0.32, 0x8b9096, skip='fb', dens=0.3, o=dict(mud=0))
# the bench, its drawers, the board of tools over it
u.box('painted', -1.45, 1.45, 0.0, 0.86, -D + 0.02, -D + 0.68, 0x5f6f85, skip='bd', o=dict(mud=0.2, shade=lambda f: 1 - 0.55 * sm(0.012, 0.004, np.minimum(np.abs(((f.X + 1.45) % 0.725)), np.abs(((f.Y + 0.06) % 0.23)))))); u.box('wood', -1.52, 1.52, 0.86, 0.92, -D + 0.02, -D + 0.74, 0xa98a62, skip='bd', o=dict(mud=0, w=0.18, grey=0.2))
def tools(f):
    c = f.base * (1 - 0.35 * sm(0.006, 0.003, np.hypot(((f.X + 9) % 0.05) - 0.025, (f.Y % 0.05) - 0.025)))[..., None]
    k = np.floor((f.X + 9) / 0.21); a = (f.X + 9) / 0.21 - k; ln = 0.18 + 0.34 * _lat(k, k * 0, 3); y0 = 1.62 - 0.0 * k
    body = (np.abs(a - 0.5) < 0.05 + 0.05 * _lat(k, k * 0, 5)) & (f.Y < 2.06) & (f.Y > 2.06 - ln); head = (np.abs(a - 0.5) < 0.18 + 0.14 * _lat(k, k * 0, 6)) & (f.Y < 2.06) & (f.Y > 2.06 - 0.09)
    hue = mix(rgb(0xb9bec4), rgb(0xb0554c), (_lat(k, k * 0, 9) > 0.6) * 0.9); c = np.where(body[..., None], hue * 0.95, c); c = np.where(head[..., None], rgb(0xc9ced3), c); return c, np.zeros(f.X.shape)
kit.PAINT.update(tools=tools); u.quad('tools', (-1.4, 1.25, -D + 0.05), (1.4, 1.25, -D + 0.05), (1.4, 2.15, -D + 0.05), (-1.4, 2.15, -D + 0.05), 0x6b7078, (0, 0, 1), dens=1.2)
u.box('painted', -0.35, 0.05, 0.92, 1.12, -D + 0.25, -D + 0.5, 0xb0554c, skip='d', dens=0.8, o=dict(mud=0)); u.box('painted', 0.75, 0.98, 0.92, 1.18, -D + 0.3, -D + 0.55, 0x3a3d42, skip='d', dens=0.8, o=dict(mud=0))
# shelves on the left wall with boxes and cans; a chest of drawers; a red one across from it
for y in (0.5, 1.15, 1.8): u.box('steel', -IW + 0.02, -IW + 0.5, y, y + 0.03, -D + 1.0, -D + 3.3, 0x9a9ea3, dens=0.4, o=dict(mud=0))
rnd = np.random.default_rng(5)
for y in (0.53, 1.18, 1.83):
    z = -D + 1.05
    while z < -D + 3.0: w = rnd.uniform(0.2, 0.5); h = rnd.uniform(0.18, 0.42); u.box('painted', -IW + 0.06, -IW + rnd.uniform(0.34, 0.46), y, y + h, z, z + w, [0xb98d5e, 0x5f7f9a, 0xc9b98f, 0x8a8f95, 0x9a5b52, 0x6d8a6d][rnd.integers(6)], skip='dl', dens=0.5, o=dict(mud=0, chips=9)); z += w + rnd.uniform(0.02, 0.2)
for x0, x1, z0, z1, h, col in ((-IW + 0.05, -IW + 0.6, -2.6, -1.5, 1.0, 0x9d8fbd), (IW - 0.62, IW - 0.05, -D + 0.9, -D + 1.9, 1.15, 0xa3483f)):
    u.box('painted', x0, x1, 0.12, h, z0, z1, col, skip='d', dens=0.9, o=dict(mud=0, shade=lambda f: 1 - 0.55 * sm(0.012, 0.004, np.abs((f.Y % 0.17) - 0.02)))); u.box('rubber', x0 - 0.01, x1 + 0.01, h, h + 0.03, z0 - 0.01, z1 + 0.01, 0x2f3034, skip='d', dens=0.5, o=dict(mud=0))
    for x in (x0 + 0.06, x1 - 0.06):
        for z in (z0 + 0.08, z1 - 0.08): u.box('rubber', x - 0.03, x + 0.03, 0, 0.12, z - 0.05, z + 0.05, 0x2a2b2e, dens=0.3, o=dict(mud=0))
# the rack of tyres on the right wall
for y in (0.30, 1.12):
    for x in (IW - 0.60, IW - 0.14): u.box('steel', x - 0.02, x + 0.02, y, y + 0.04, -3.4, -0.9, 0x6d7177, skip='', dens=0.3, o=dict(mud=0))
    for k in range(7):
        z = -1.1 - k * 0.33; A = [2 * math.pi * i / 14 for i in range(15)]
        P = [[(IW - 0.37 + r_ * math.cos(a), y + 0.33 + r_ * math.sin(a), z + d) for a in A] for r_, d in ((0.19, 0.10), (0.21, 0.135), (0.30, 0.135), (0.325, 0.09), (0.325, -0.09), (0.30, -0.135), (0.21, -0.135), (0.19, -0.10))]
        u.grid('rubber', P, 0x3a393c, smooth=True, key='racktyre', o=dict(mud=0, top=9), dens=0.8); g = u.g[-1]; g['closed'] = True; Pn = np.array(P); nr = np.cross(Pn[:-1, 1:] - Pn[:-1, :-1], Pn[1:, :-1] - Pn[:-1, :-1]); g['flip'] = bool(nr[3, 0, 0] < 0)
for z in (-0.95, -3.35):
    for x in (IW - 0.60, IW - 0.14): u.box('steel', x - 0.02, x + 0.02, 0, 1.75, z - 0.02, z + 0.02, 0x6d7177, dens=0.3, o=dict(mud=0))


if __name__ == '__main__':
    bake_page('pits', U, size=2048, samples=48, reach=0.8)
