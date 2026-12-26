"""What is painted on Riga's two trains, and the shade where their shapes meet (trains.py says how the bodies lie in the picture and how to run this;
tools/hel/blender/carpaint.py how paint is worked out)."""
import os

import numpy as np

import trains as C
import carpaint as K
from carpaint import dirt
from trampaint import ramp, street

OUT = os.path.join(C.HERE, '..', '..', '..', 'public', 'data', 'riga', 'bake', 'trains.webp')
INK, SEAM = C.INK, 0x23272b


def curve(x, pts):
    from scipy.interpolate import PchipInterpolator
    f = PchipInterpolator(*zip(*pts))
    return f(np.clip(x, pts[0][0], pts[-1][0]))


def poly(s, pts, r=0.0):
    """How far each dot is outside a shape with these corners (u, y), its corners rounded by r (under 0 inside)."""
    d, inside = np.full_like(s.y, 9.0), np.zeros(s.y.shape, bool)
    for (a, b), (c, e) in zip(pts, [*pts[1:], pts[0]]):
        x, y = c - a, e - b
        t = np.clip(((s.a - a) * x + (s.y - b) * y) / (x * x + y * y), 0, 1)
        d = np.minimum(d, np.hypot(s.a - a - t * x, s.y - b - t * y))
        if b != e:
            inside ^= ((b > s.y) != (e > s.y)) & (s.a < (c - a) * (s.y - b) / (e - b) + a)
    return np.where(inside, -d, d) - r


# ---------------------------------------------------------------- the train of 2023
# (low: small windows between its doors; high, over the wheels: larger ones, every other with a flap to open. from, to, foot, head, a flap)
def high(us): return [(a, b, 2.03, 2.96, f) for a, b, f in us]
def low(us): return [(a, b, 1.52, 2.36, f) for a, b, f in us]


VWIN = {'VE': high([(-13.25, -11.95, 0), (-11.45, -10.15, 1), (-9.65, -8.35, 1), (-7.85, -6.55, 0), (-6.05, -4.85, 0), (-4.35, -3.15, 0)]) + low([(-0.05, 0.90, 0), (1.50, 2.45, 1), (3.05, 4.00, 1), (4.60, 5.55, 0), (6.00, 6.90, 0)]) + [(9.40, 10.08, 1.56, 2.40, 0)],
        'VM': high([(q * a, q * b, f) for q in (-1, 1) for a, b, f in ((12.10, 11.10, 0), (10.65, 9.55, 1), (9.10, 7.90, 0), (7.40, 6.50, 0))]) + low([(-3.50, -2.55, 0), (-2.00, -1.05, 1), (-0.48, 0.48, 0), (1.05, 2.00, 1), (2.55, 3.50, 0)])}


def swoosh(s, d, w):
    """The yellow of the roof's edge that comes down beside a door at u d, going `w` away from it, to the band under the high windows: how far each dot is outside."""
    t = (s.a - d) * w
    lo = curve(t, [(-1.6, 3.30), (-0.9, 3.26), (-0.2, 3.13), (0.72, 2.80), (1.4, 2.28), (2.1, 1.74), (2.9, 1.41), (3.7, 1.30), (4.4, 1.30)])
    hi = curve(t, [(-1.6, 3.60), (0.4, 3.60), (0.72, 3.36), (1.5, 2.72), (2.3, 2.20), (3.1, 1.91), (4.0, 1.80), (4.6, 1.80)])
    k = np.where((t > 0.4) & (t < 3.2), 0.80, 1.0)        # (it falls some 40 degrees there)
    return np.maximum(np.maximum(lo - s.y, s.y - hi) * k, -1.3 - t)


def yellow(s):
    """All that is yellow on a side: how far each dot is outside of it."""
    d = 3.26 - s.y                                        # (the roof's edge)
    if s.body is C.B_VM:
        for q in (-1, 1): d = np.minimum(d, swoosh(s, q * 4.6, q))
        return d
    d = np.minimum(d, swoosh(s, -1.2, -1))
    # by the cab: its cheek with a slanting back edge, the hook over the wheels, the bolt that comes down from the roof to the first door
    d = np.minimum(d, poly(s, [(11.60, 3.40), (11.72, 3.02), (12.10, 2.92), (12.04, 2.44), (12.86, 1.42), (12.80, 0.95), (12.72, 0.30), (15.0, 0.30), (15.0, 3.40)]))
    d = np.minimum(d, poly(s, [(12.42, 1.32), (10.36, 1.32), (10.28, 1.80), (11.62, 1.80), (11.34, 2.18), (11.38, 2.62)]))
    d = np.minimum(d, poly(s, [(8.60, 2.78), (9.26, 2.24), (9.44, 2.62), (8.42, 3.40), (6.6, 3.40), (7.18, 3.12), (7.6, 2.98)]))
    return d


def vpaint(s):
    y, x = s.y, s.x
    s.fill(np.ones_like(y), C.SLATE)
    if s.front:                                           # (black under the glass, its cheeks yellow, the lamps in dark corners)
        s.fill(s.cov(0.80 + 0.07 * (1.25 - y) - x), C.YELLOW)
        s.fill(s.cov(cluster(s)), 0x1a1b1f)
        s.fill(s.cov(x - 0.80 - 0.07 * (1.25 - y)), 0x1c1e22)
        s.fill(s.cov(y - 0.96), 0x2b2e33)
        street(s, 0.42, 1.0, 0.8)
        return
    s.fill(s.cov(yellow(s)), C.YELLOW)
    us = [-13.0, -8.1, -3.0, 0.2, 3.5, 9.55, 12.62] if s.body is C.B_VE else [-11.9, -7.6, -2.3, 2.3, 7.6, 11.9]
    s.seams(us, SEAM, 0.10)
    s.line(y - 0.70, 0.010, SEAM, 0.5)                    # (the skirt's lids)
    for a, b in ([(0.6, 1.5), (2.2, 3.1), (4.6, 5.5)] if s.body is C.B_VE else [(-2.9, -2.0), (-0.5, 0.5), (2.0, 2.9)]):
        s.ring(s.rr(a, b, 0.52, 1.02, 0.03), 0.010, SEAM, 0.6)
    s.fill(s.cov(s.rr(*((-3.30, -3.10) if s.body is C.B_VE else (6.00, 6.20)), 1.05, 1.15, 0.01)), 0xb0302c)       # (its red reflector beside a door)
    s.fill(s.cov(y - 0.50), 0x2b2e33)
    s.door(0.05, 0x24272b, 0.018)
    street(s, 0.42, 1.3, 0.9)


def cluster(s):
    """The dark corner its lamps stand in: it leans outwards upwards."""
    e = (s.y - 1.14) / 0.72
    return np.maximum(np.maximum(0.80 + 0.22 * np.clip(e, 0, 1) - s.x, s.x - (1.06 + 0.24 * np.clip(e, 0, 1.2))), np.maximum(1.13 - s.y, s.y - 1.86 + 0.45 * np.maximum(0, s.x - 1.05)))


def vglass(s):
    a, y, x = s.a, s.y, s.x
    s.on(np.ones_like(y), 1.0, 0.5)
    if s.front:                                           # (the tall black windscreen from the bumper to the brow, the cheeks yellow beside it)
        w = 0.80 + 0.17 * np.clip((y - 1.2) / 1.1, 0, 1) - 0.14 * np.clip((y - 2.5) / 1.0, 0, 1) ** 1.5
        s.on(np.ones_like(y), 1.0, 1.0)
        s.on(s.cov(cluster(s)), 0.05)
        s.on(s.cov(x - w), 0.05)
        s.pane(np.maximum(x - w + 0.06, np.maximum(1.62 - y, y - 3.08)), 0, 0.06)
        s.stripe(np.where(x < w, y - 1.58, 1.0), 0.010, 0.22)
        s.stripe(np.where(x < w, y - 3.40, 1.0), 0.012, 0.18)
        return s.done()
    s.on(s.cov(yellow(s)), 1.0, 1.0)
    for d in s.body.doors[s.o]:
        s.on(s.cov(np.abs(s.rr(d - C.VD[0], d + C.VD[0], 0.4, C.VD[2], 0.02)) - 0.012), 0.06)
    for p0, p1, y0, y1, flap in VWIN[s.body.name]:
        p0, p1 = min(p0, p1), max(p0, p1)
        d = s.rr(p0, p1, y0, y1, 0.11)
        if flap:
            s.on(s.cov(d - 0.050), 0.05); s.on(s.cov(d - 0.036), 0.40); s.pane(d + 0.004, 0.0, 0.03)
            m = y0 + (y1 - y0) * 0.68
            s.on(s.cov(np.abs(y - m) - 0.020) * s.cov(d), 0.40)
        else:
            s.pane(d, 0.036, 0.04)
    if s.body is C.B_VE:                                  # (the driver's window, cut slantwise by the nose; the cab's door)
        s.pane(poly(s, [(12.42, 2.02), (12.38, 2.90), (13.02, 2.90), (13.36, 2.02)], 0.03), 0.035, 0.03)
        s.on(s.cov(np.abs(s.rr(11.46, 12.10, 1.0, 2.96, 0.05)) - 0.006), 0.10)
    return s.done()


def vdoor(s, h):
    """Yellow leaves, a tall round-cornered pane in each, thin dark joints."""
    a, y = s.a, s.y
    s.on(np.ones_like(y), 1.0, 0.5)
    s.on(s.cov(s.rr(-h, h, 0.4, C.VD[2], 0.02)), 1.0, 1.0)
    for w in (-1, 1):
        s.pane(s.rr(w * 0.335 - 0.165, w * 0.335 + 0.165, 1.36, 2.46, 0.12), 0.036, 0.03)
        s.on(s.cov(np.abs(s.rr(w * 0.345 - 0.285, w * 0.345 + 0.285, 0.66, 2.76, 0.03)) - 0.004), 0.66, 1.0, 0.6)
    s.stripe(a, 0.022, 0.06); s.stripe(np.abs(a) - h, 0.030, 0.05); s.stripe(y - C.VD[2], 0.026, 0.06)
    q = np.hypot(np.abs(a) - 0.08, y - 1.24)
    s.on(s.cov(q - 0.040), 0.08); s.on(s.cov(q - 0.026), 0.70)
    s.on(s.cov(y - 0.60), 0.30); s.on(s.cov(np.abs(y - 0.61) - 0.012), 0.75)
    return s.done()


def vroof(s):
    """Its edge yellow, the middle dark; at the nose the black hood over the windscreen."""
    y, a = s.y, s.a
    s.fill(np.ones_like(y), C.SLATE)
    s.fill(s.cov(np.minimum(yellow(s), 3.26 - y)), C.YELLOW)
    s.line(y - 3.30, 0.012, 0x8a6a14, 0.7)                # (the gutter)
    top = 3.80
    s.fill(s.cov(top - y), 0x565a60)
    s.line(y - top, 0.016, 0x2b2c30, 0.8)
    if s.body is C.B_VE:
        s.fill(s.cov((np.abs(s.v) - 0.86) * 0.9) * ramp(a, 11.9, 12.0), 0x1e2024)
    for u in np.arange(-13.5, 12.0, 1.7):
        s.line(np.where(y > top, a - u, 1.0), 0.012, 0x2b2c30, 0.5)
    dirt(s, 1.0, 3.74, 0x8b8478)


# ---------------------------------------------------------------- the older one
OWIN = {'OE': [-6.02 + 1.56 * i for i in range(7)], 'OM': [-5.82 + 1.56 * i for i in range(8)]}       # (each one's from, 1.12 wide)


def opaint(s):
    """Dark blue ribs below, a white line, yellow round the windows; its front red, white and blue under the yellow."""
    a, y, x = s.a, s.y, s.x
    s.fill(np.ones_like(y), C.NAVY)
    if s.front:
        s.fill(s.cov(1.80 - y), C.STRAW)
        s.fill(s.cov(np.maximum(1.64 - y, y - 1.80)), C.SCARLET); s.line(y - 1.80, 0.022, C.CREAM); s.line(y - 1.64, 0.030, C.CREAM)
        s.fill(s.cov(y - 1.27), C.SCARLET); s.line(y - 1.27, 0.030, C.CREAM)
        for q in (1.02, 1.13): s.line(y - q, 0.020, 0x8c2a22, 0.6)
        s.fill(s.cov(np.abs(x - 0.80) - 0.32) * s.cov(np.abs(y - 1.46) - 0.135), 0x2a3368)     # (the plate its lamps stand on)
        street(s, 0.86, 1.4, 1.0)
        return
    end = s.body is C.B_OE
    if end:                                               # (a silver field towards the cab, cut slantwise)
        s.fill(s.cov(np.maximum(np.maximum(1.85 - a + 0.9 * (y - 0.9), y - 1.40), a - 4.62)), 0xb7b6ba)
    s.fill(s.cov(1.84 - y), C.STRAW)
    s.fill(s.cov(np.abs(y - 1.755) - 0.085), C.CREAM)
    s.line(y - 1.67, 0.012, 0x20284f, 0.6)
    for q in np.arange(0.98, 1.62, 0.125):                # (its ribs: a dark groove, light on the edge under it)
        s.line(y - q, 0.026, 0x1c2349, 0.55); s.line(y - q + 0.026, 0.016, 0x7f89bd, 0.45)
    s.seams([-8.9, -4.0, -0.2, 3.6, 8.9] if not end else [-8.9, -4.0, -0.2, 3.6], 0x1c2349, 0.12)
    if end:
        s.fill(s.cov(s.rr(6.55, 7.15, 0.80, 3.3, 0.02)), C.NAVY)
        s.ring(s.rr(6.55, 7.15, 0.80, 3.3, 0.02), 0.022, 0x161c3c)
    s.fill(s.cov(y - 0.90), 0x3a3436)
    s.door(0.03, 0x161c3c, 0.024)
    street(s, 0.86, 1.6, 1.4)


def oglass(s):
    a, y, x, end = s.a, s.y, s.x, s.body is C.B_OE
    s.on(np.ones_like(y), 1.0, 1.0)
    if s.front:                                           # (two windows, a post between them, a dark rubber round each)
        d = s.rr(0.09, 0.99, 2.14, 2.94, 0.13, a=x)
        s.on(s.cov(d - 0.085), 0.80); s.pane(d, 0.050, 0.04)
        s.on(s.cov(y - 2.03), 0.985)
        return s.done()
    for u in OWIN[s.body.name]:
        d = s.rr(u, u + 1.12, 2.06, 2.98, 0.07)
        s.on(s.cov(d - 0.060), 0.62); s.on(s.cov(np.abs(d - 0.060) - 0.005), 0.30); s.pane(d, 0.020, 0.03)
        if round((u - OWIN[s.body.name][0]) / 1.56) % 2 == 1: s.on(s.cov(np.abs(y - 2.64) - 0.020) * s.cov(d), 0.62)
    if end:                                               # (the narrow window by the door, the driver's door, the cab's window)
        s.on(s.cov(s.rr(6.55, 7.15, 0.80, 3.2, 0.02)), 1.0, 0.5)
        s.on(s.cov(np.abs(s.rr(6.55, 7.15, 0.80, 3.2, 0.02)) - 0.011), 0.06)
        s.pane(s.rr(6.70, 7.00, 2.06, 2.84, 0.06), 0.030, 0.03)
        d = poly(s, [(7.62, 2.08), (7.62, 2.90), (8.42, 2.90), (8.60, 2.08)], 0.04)
        s.on(s.cov(d - 0.050), 0.62); s.pane(d, 0.020, 0.03)
    for d in s.body.doors[s.o]:
        s.on(s.cov(np.abs(s.rr(d - C.OD[0], d + C.OD[0], 0.4, C.OD[2], 0.02)) - 0.014), 0.05)
    return s.done()


def odoor(s, h):
    """Dark blue leaves with their grooves, a tall pane high up in each."""
    a, y = s.a, s.y
    s.on(np.ones_like(y), 1.0, 0.5)
    for w in (-1, 1):
        s.pane(s.rr(w * 0.325 - 0.18, w * 0.325 + 0.18, 2.02, 2.86, 0.09), 0.034, 0.03)
        s.on(s.cov(np.abs(s.rr(w * 0.335 - 0.27, w * 0.335 + 0.27, 1.10, 1.86, 0.03)) - 0.007), 0.55, 0.5)
        s.stripe(np.where(np.abs(y - 1.95) < 0.16, a - w * 0.075, 1.0), 0.022, 0.55)
    s.stripe(a, 0.030, 0.04); s.stripe(np.abs(a) - h, 0.040, 0.04); s.stripe(y - C.OD[2], 0.030, 0.05)
    s.on(s.cov(y - 0.96), 0.22)
    return s.done()


def oroof(s):
    """A white line under the edge, brown over it, its long ribs, soot."""
    y, a, end = s.y, s.a, s.body is C.B_OE
    s.fill(np.ones_like(y), C.STRAW)
    s.fill(s.cov(np.abs(y - 3.225) - 0.080), C.CREAM)
    edge = 3.33 + (0.34 * ramp(a, 7.7, 8.7) if end else 0.0)
    s.fill(s.cov(edge - y), C.BROWN)
    s.line(y - edge, 0.024, 0x3a2f2b, 0.8)
    for q in (3.46, 3.60, 3.74, 3.86, 3.97, 4.06):
        s.line(np.where(s.y > edge, y - q, 1.0), 0.022, 0x3f3430, 0.55); s.line(np.where(s.y > edge, y - q + 0.022, 1.0), 0.014, 0x9a857c, 0.35)
    for u in np.arange(-9.2, 9.0, 1.95):
        s.line(np.where(y > edge, a - u, 1.0), 0.016, 0x3f3430, 0.5)
    for u in ((-9.1, -8.3), (8.3, 9.1)) if not end else ((-9.1, -8.3),):          # (dark grilles at its ends)
        d = s.rr(*u, 3.44, 3.66, 0.02)
        s.fill(s.cov(d), 0x231d1b); s.ring(d, 0.02, 0x8d7a72)
    dirt(s, 1.5, 3.34, 0x4a403c)


KINDS = {'V': (vpaint, vglass, vdoor, vroof), 'O': (opaint, oglass, odoor, oroof)}


# ---------------------------------------------------------------- together
def sets():
    """What stands beside what while the shade is worked out."""
    return [[(C.vend(2), 0.0)], [(C.vmid(2), 0.0)], [(C.eend(2), 0.0)], [(C.emid(2), 0.0)]]


VIEWS = {'v': {'v': ((22.5, 5.5, 2.0), (12.0, 0.4, 2.0), 40), 'vside': ((8.5, 15, 2.1), (8.5, 0, 2.05), 30), 'vback': ((-6.5, 15, 2.1), (-6.5, 0, 2.05), 30), 'vroof': ((18, 9, 7.5), (7, 0, 2.9), 34), 'vnose': ((19.6, 2.6, 2.0), (13.2, 0.1, 1.9), 34), 'vmid': ((-26, 15, 2.1), (-26, 0, 2.05), 34)},
         'o': {'o': ((17.5, 5.5, 2.0), (8.0, 0.4, 2.1), 40), 'oside': ((0.5, 14, 2.1), (0.5, 0, 2.1), 24), 'oroof': ((13.5, 9, 7.5), (3.5, 0, 2.9), 34), 'onose': ((15.3, 2.8, 2.2), (9.0, 0.1, 2.1), 34), 'omid': ((-10, 10, 2.4), (-20, 0, 2.2), 28)}}


def cars(q, g):
    """What stands in the studio of a kind."""
    return {'v': lambda: [(C.vend(2), 0, 0, 1, g), (C.vmid(2), -27.1, 0, 1, g)], 'o': lambda: [(C.eend(2), 0, 0, 1, g), (C.emid(2), -20.1, 0, 1, g)]}[q]()


def main(args):
    K.main(args, C, KINDS, OUT, sets, VIEWS, cars)

