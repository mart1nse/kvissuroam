"""The metro's viaduct between Soernaeinen and Kalasatama and the station over Tyoepajankatu, made in Blender: it runs beside the
Helsinki Thunder course for 80 m and crosses it twice, in 1997 as today (the station is of 2007). Shapes from street photographs, heights and the line
itself from the National Land Survey's laser flight of 2008 (src/world/hel/metro.js has the line).

    /path/to/python-with-bpy tools/hel/thunder/blender/metro.py [names]          # half a minute; with names: only looks, writes nothing

-> public/data/hel/bake/metro.bin. A bay stands with u along the line, v across it, its height 0 the top of the track's bed; a bay is 10 m long.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
ONLY = [a for a in sys.argv[1:] if not a.startswith('-')]; sys.argv = sys.argv[:1]
sys.path[:0] = [os.path.join(ROOT, 'tools', 'rpl', 'blender')]
from tracks import Kit, dim, mixed, parts, write                  # noqa: E402

parts.OUT = os.path.join(ROOT, 'public', 'data', 'hel', 'bake'); parts.hold(0.35)
CONC, DARKC, RIB, STEEL, BROWN, TEAL, FRAME, ORANGE = 0x9d9990, 0x77746e, 0x6e7378, 0x9aa1a7, 0x4a322c, 0x5d8a90, 0x4a5258, 0xd85f34
L, H = 10.0, 5.0                                                  # a bay, and half of it
HALF, IN = 4.85, 4.6                                              # m from the middle: the deck's edge, the parapet's inner face
UNDER = [(HALF, -0.42), (3.4, -0.66), (2.35, -0.95), (2.05, -1.5)]  # the slab's underside from its edge to the beam's bottom



def weather(seed, top, foot):
    """Concrete that rain has run down: darker in streaks from the top edge and at joints."""
    q = random.Random(seed); a = [q.uniform(0, 6.3) for _ in range(4)]
    return lambda c: (lambda u, v, y: dim(c, 0.86 + 0.1 * math.sin(u * 1.7 + a[0]) * math.sin(u * 0.61 + a[1]) + 0.12 * max(0.0, min(1.0, (top - y) / max(0.1, top - foot))) - (0.12 if abs(abs(u) - H) < 0.15 else 0)))


def bed(k, fine=True):
    """The track's bed on top: two tracks, their rails, the covered live rail beside each."""
    k.face('concrete', [(-H, -IN, 0), (H, -IN, 0), (H, IN, 0), (-H, IN, 0)], 0x6f6a63, (0, 0, 1))
    if not fine: return
    for t in (-2.05, 2.05):
        for g in (-0.76, 0.76): k.box('metal', -H, H, t + g - 0.035, t + g + 0.035, 0, 0.16, 0x8b7f76, skip='wed')
        for i in range(14): u = -H + 0.36 + i * (L / 14); k.box('concrete', u - 0.12, u + 0.12, t - 1.2, t + 1.2, 0, 0.05, 0x8a867d, skip='d')
        s = 1 if t > 0 else -1; k.box('metal', -H, H, t + s * 1.35 - 0.06, t + s * 1.35 + 0.06, 0.1, 0.28, 0xb9a25a, skip='we')


def under(k, tint, n=5):
    """The beam seen from below: its bottom, the web's slope, the cantilever out to the edge, cut along its length so the shade can lie in it."""
    us = [-H + L * i / n for i in range(n + 1)]
    for a, b in zip(us[:-1], us[1:]):
        k.face('concrete', [(a, -UNDER[-1][0], UNDER[-1][1]), (b, -UNDER[-1][0], UNDER[-1][1]), (b, UNDER[-1][0], UNDER[-1][1]), (a, UNDER[-1][0], UNDER[-1][1])], tint(dim(CONC, 0.72)), (0, 0, -1))
        for s in (-1, 1):
            for (v0, y0), (v1, y1), c in zip(UNDER[:-1], UNDER[1:], (0.86, 0.78, 0.8)):
                k.face('concrete', [(a, s * v0, y0), (b, s * v0, y0), (b, s * v1, y1), (a, s * v1, y1)], tint(dim(CONC, c)), (0, s * abs(y1 - y0), -abs(v1 - v0)))


def bay():
    """Ten metres of the viaduct: the beam, its edge, and the grey ribbed panels that stand along both sides."""
    k = Kit(); tint = weather(3, 0.1, -1.5); bed(k); under(k, tint)
    for s in (-1, 1):
        o = (0, s, 0)
        k.face('concrete', [(-H, s * HALF, -0.42), (H, s * HALF, -0.42), (H, s * HALF, 0.1), (-H, s * HALF, 0.1)], tint(CONC), o)
        k.box('concrete', -H, H, min(s * IN, s * HALF), max(s * IN, s * HALF), 0.0, 0.1, dim(CONC, 1.05), skip='wed')
        for i in range(5):
            u = -H + 2 * i
            k.box('metal', u - 0.05, u + 0.05, min(s * 4.62, s * 4.8), max(s * 4.62, s * 4.8), 0.1, 1.24, FRAME, skip='d')
            # (a panel's ribs: shut and open by turns, 25 cm each)
            for j in range(8):
                a = u + 0.05 + j * 0.2375; b = a + 0.2375; v = s * (4.77 if j % 2 else 4.73); c = dim(RIB, 1.04 if j % 2 else 0.86)
                k.face('metal', [(a, v, 0.13), (b, v, 0.13), (b, v, 1.18), (a, v, 1.18)], c, o)
            k.face('metal', [(u + 0.05, s * 4.72, 0.13), (u + 1.95, s * 4.72, 0.13), (u + 1.95, s * 4.72, 1.18), (u + 0.05, s * 4.72, 1.18)], dim(RIB, 0.6), o)     # (what shows between them)
            k.face('metal', [(u + 0.05, s * 4.68, 0.13), (u + 1.95, s * 4.68, 0.13), (u + 1.95, s * 4.68, 1.18), (u + 0.05, s * 4.68, 1.18)], dim(RIB, 0.9), (0, -s, 0))
        k.box('metal', -H, H, min(s * 4.64, s * 4.8), max(s * 4.64, s * 4.8), 1.18, 1.24, STEEL, skip='we')
    return k.shade(reach=2.2, rays=26, strength=0.7)


def bayfar():
    k = Kit(); bed(k, False); tint = weather(3, 0.1, -1.5); under(k, tint, 1)
    for s in (-1, 1):
        o = (0, s, 0); k.face('concrete', [(-H, s * HALF, -0.42), (H, s * HALF, -0.42), (H, s * HALF, 0.12), (-H, s * HALF, 0.12)], CONC, o)
        k.face('metal', [(-H, s * 4.77, 0.12), (H, s * 4.77, 0.12), (H, s * 4.77, 1.24), (-H, s * 4.77, 1.24)], dim(RIB, 0.95), o); k.face('metal', [(-H, s * 4.7, 0.12), (H, s * 4.7, 0.12), (H, s * 4.7, 1.24), (-H, s * 4.7, 1.24)], dim(RIB, 0.85), (0, -s, 0))
    return k.shade(reach=2.2, rays=16, strength=0.6)


def track():
    """Ten metres of the line down in its cutting: the two tracks on a bed of ballast that lies on the ground."""
    k = Kit(); q = random.Random(8); bed(k); n = 5
    for i in range(n):                                            # (the ballast over the bed's plain top, lighter and browner by turns, and its slopes)
        a, b = -H + L * i / n, -H + L * (i + 1) / n
        for v0, v1 in ((-3.7, -0.9), (-0.9, 0.9), (0.9, 3.7)): k.face('stone', [(a, v0, 0.015), (b, v0, 0.015), (b, v1, 0.015), (a, v1, 0.015)], dim(0x7a736b, q.uniform(0.85, 1.12)), (0, 0, 1))
        for s in (-1, 1): k.face('stone', [(a, s * 3.7, 0.015), (b, s * 3.7, 0.015), (b, s * 5.0, -0.75), (a, s * 5.0, -0.75)], dim(0x7a736b, q.uniform(0.8, 1.0)), (0, s * 0.5, 0.86))
    k.f = [f for f in k.f if not (f.part == 'concrete' and len(f.p) == 4 and max(abs(c[1]) for c in f.p) > 4.5)]
    return k.shade(reach=0.6, rays=12, strength=0.5)


def portal():
    """The mouth of the tunnel to Soernaeinen: a frame of concrete round the dark (it looks to +u)."""
    k = Kit(); o = (1, 0, 0)
    k.face('paint', [(-0.8, -5.0, -0.8), (-0.8, 5.0, -0.8), (-0.8, 5.0, 5.4), (-0.8, -5.0, 5.4)], 0x15181b, o)
    for a, b, c, d in ((-8.0, -4.8, -1.5, 5.2), (4.8, 8.0, -1.5, 5.2), (-8.0, 8.0, 5.2, 9.6)): k.box('concrete', -1.0, 0, a, b, c, d, dim(CONC, 0.86), skip='wd')
    k.box('concrete', -1.0, 0.25, -8.2, 8.2, 9.6, 9.85, CONC, skip='w')
    for v in range(-8, 9): k.box('metal', -0.4, -0.35, v - 0.025, v + 0.025, 9.85, 10.95, STEEL, skip='d')
    k.box('metal', -0.41, -0.34, -8, 8, 10.9, 10.96, STEEL)
    return k.shade(reach=2.0, rays=18, strength=0.6)


def pier(foot=-9.5):
    """A round pillar under the beam's middle, spreading to the beam at its head."""
    k = Kit(); prof = [(0.95, foot), (0.95, -7.0), (0.95, -5.6), (0.95, -3.2), (1.02, -2.5), (1.3, -1.95), (1.85, -1.56), (1.95, -1.49)]
    for a, b, c in zip(prof[:-1], prof[1:], (0.8, 0.88, 0.95, 0.93, 0.88, 0.8, 0.76)): k.lathe('concrete', 0, 0, [a, b], dim(CONC, c), 14, cap=False)
    return k.shade(reach=1.6, rays=20, strength=0.6)


def abut():
    """Where the viaduct comes out of the hill: a wall of concrete across it, its wings back along the bank."""
    k = Kit(); tint = weather(9, 0.0, -7)
    k.box('concrete', -1.2, 0.4, -5.4, 5.4, -9.5, -0.5, tint(dim(CONC, 0.95)), skip='d')
    for s in (-1, 1): k.box('concrete', -14, 0.4, min(s * 5.0, s * 5.5), max(s * 5.0, s * 5.5), -9.5, 0.5, tint(CONC), skip='d')
    return k.shade(reach=2.0, rays=18, strength=0.6)


# ---------------------------------------------------------------- the station
W0 = 9.3


def hall():
    """Ten metres of the station: the dark band of its floor, glass walls in steel frames, the canopy out over them."""
    k = Kit(); q = random.Random(6); lo, hi, eaves = -1.55, 0.25, 5.7
    for i in range(10):                                           # (seen from below: beams across it)
        u = -H + 0.5 + i; k.box('concrete', u - 0.17, u + 0.17, -W0 + 0.3, W0 - 0.3, lo - 0.02, lo + 0.45, dim(CONC, 0.78), skip='u')
    k.face('concrete', [(-H, -W0, lo + 0.45), (H, -W0, lo + 0.45), (H, W0, lo + 0.45), (-H, W0, lo + 0.45)], dim(CONC, 0.6), (0, 0, -1))
    for s in (-1, 1):
        o = (0, s, 0); k.face('metal', [(-H, s * W0, lo), (H, s * W0, lo), (H, s * W0, hi), (-H, s * W0, hi)], lambda u, v, y: dim(0x565a5d, 0.9 + 0.1 * (y - lo) / 1.8), o)
        k.box('metal', -H, H, min(s * W0, s * (W0 - 0.3)), max(s * W0, s * (W0 - 0.3)), lo - 0.1, lo, 0x46494c, skip='weu'); k.box('metal', -H, H, min(s * W0, s * (W0 + 0.12)), max(s * W0, s * (W0 + 0.12)), hi, hi + 0.12, STEEL, skip='we')
        for i in range(8):
            a = -H + 1.25 * i; b = a + 1.25
            for y0, y1 in ((hi + 0.12, 2.0), (2.0, 3.8), (3.8, eaves)):
                c = mixed(TEAL, 0x2f4a52, q.uniform(0.0, 0.75)); k.face('glass', [(a, s * (W0 - 0.05), y0), (b, s * (W0 - 0.05), y0), (b, s * (W0 - 0.05), y1), (a, s * (W0 - 0.05), y1)], c, o)
            k.box('metal', a - 0.04, a + 0.04, min(s * (W0 - 0.05), s * (W0 + 0.1)), max(s * (W0 - 0.05), s * (W0 + 0.1)), hi, eaves, FRAME, skip='ud')
        for y in (2.0, 3.8): k.box('metal', -H, H, min(s * (W0 - 0.05), s * (W0 + 0.06)), max(s * (W0 - 0.05), s * (W0 + 0.06)), y - 0.035, y + 0.035, FRAME, skip='we')
        # the canopy: a thin steel edge and brackets
        k.box('metal', -H, H, min(s * (W0 - 0.4), s * (W0 + 0.95)), max(s * (W0 - 0.4), s * (W0 + 0.95)), eaves + 0.42, eaves + 0.56, STEEL, skip='we')
        for i in range(4): u = -H + 1.25 + 2.5 * i; k.bar('metal', (u, s * (W0 + 0.02), eaves - 0.35), (u, s * (W0 + 0.85), eaves + 0.42), 0.07, 0.1, FRAME)
        k.face('metal', [(-H, s * W0, eaves), (H, s * W0, eaves), (H, s * W0, eaves + 0.42), (-H, s * W0, eaves + 0.42)], FRAME, o)
    for s in (-1, 1): k.face('metal', [(-H, s * (W0 + 0.95), eaves + 0.56), (H, s * (W0 + 0.95), eaves + 0.56), (H, 0, eaves + 1.0), (-H, 0, eaves + 1.0)], 0x7d8489, (0, s * 0.05, 1))
    for u in (-2.5, 2.5): k.box('metal', u - 0.9, u + 0.9, -1.1, 1.1, eaves + 0.9, eaves + 1.25, 0x8d9398, skip='d')
    return k.shade(reach=1.6, rays=20, strength=0.6)


def hallend():
    """The station's end wall round the trains' way in (it looks to -u)."""
    k = Kit(); o = (-1, 0, 0)
    for a, b in ((-W0, -4.7), (4.7, W0)):
        k.face('metal', [(0, a, -1.55), (0, b, -1.55), (0, b, 0.3), (0, a, 0.3)], 0x55595c, o)
        for y0, y1 in ((0.3, 2.9), (2.9, 5.7)): k.face('glass', [(0, a, y0), (0, b, y0), (0, b, y1), (0, a, y1)], mixed(TEAL, 0x2f4a52, 0.4), o)
        for i in range(5): v = a + (b - a) * i / 4; k.box('metal', -0.08, 0.05, v - 0.04, v + 0.04, 0.3, 5.7, FRAME, skip='ud')
        k.box('metal', -0.06, 0.05, a, b, 2.86, 2.94, FRAME, skip='sn')
    k.face('metal', [(0, -4.7, 4.6), (0, 4.7, 4.6), (0, 4.7, 5.7), (0, -4.7, 5.7)], 0x55595c, o); k.face('metal', [(0, -W0, 5.7), (0, W0, 5.7), (0, 0, 6.7)], 0x767d82, o)
    k.face('paint', [(0.6, -4.7, 0), (0.6, 4.7, 0), (0.6, 4.7, 4.6), (0.6, -4.7, 4.6)], 0x202428, o)
    for v in (-4.7, 4.7): k.box('metal', -0.1, 0.6, v - 0.1, v + 0.1, 0, 4.7, FRAME, skip='d')
    return k.shade(reach=1.2, rays=16, strength=0.5)


def column(foot=-10.5):
    """One of the pale round pillars the station stands on."""
    k = Kit()
    for a, b, c in ((foot, -8.5, 0.82), (-8.5, -4.0, 0.95), (-4.0, -1.57, 0.88)): k.lathe('concrete', 0, 0, [(0.55, a), (0.55, b)], dim(0xb6b5b0, c), 12, cap=False)
    return k.shade(reach=1.0, rays=14, strength=0.5)


def car():
    """Half of a metro train's pair, 22 m: orange, its windows and doors in dark glass."""
    k = Kit(); a, w, y0, y1 = 10.95, 1.6, 0.95, 3.55; doors = (-7.4, 0.0, 7.4)
    for s in (-1, 1):
        o = (0, s, 0); at = lambda u0, u1, h0, h1, c, part='paint', d=0.0: k.face(part, [(u0, s * (w + d), h0), (u1, s * (w + d), h0), (u1, s * (w + d), h1), (u0, s * (w + d), h1)], c, o)
        at(-a, a, y0, 1.85, ORANGE); at(-a, a, 2.75, y1, dim(ORANGE, 1.04)); at(-a, a, 1.85, 2.75, 0x23282d, 'glass')
        for u in (-9.6, -5.2, -3.7, -2.2, 2.2, 3.7, 5.2, 9.6): at(u - 0.12, u + 0.12, 1.85, 2.75, ORANGE, d=0.012)
        for u in doors:
            at(u - 0.72, u + 0.72, y0 + 0.02, 3.2, dim(ORANGE, 0.9), d=0.015)
            for e in (-0.35, 0.35): at(u + e - 0.24, u + e + 0.24, 1.75, 2.9, 0x23282d, 'glass', 0.03)
        k.face('paint', [(-a, s * w, y1), (a, s * w, y1), (a, s * 1.15, y1 + 0.32), (-a, s * 1.15, y1 + 0.32)], 0xb9bab6, (0, s, 1.2)); k.face('paint', [(-a, s * w, y0), (a, s * w, y0), (a, s * 1.35, 0.6), (-a, s * 1.35, 0.6)], 0x3a3d41, (0, s, -0.4))
    k.face('paint', [(-a, -1.15, y1 + 0.32), (a, -1.15, y1 + 0.32), (a, 1.15, y1 + 0.32), (-a, 1.15, y1 + 0.32)], 0xb4b5b1, (0, 0, 1))
    for e in (-1, 1): k.face('paint', [(e * a, -w, y0), (e * a, w, y0), (e * a, w, y1), (e * a, -w, y1)], dim(ORANGE, 0.94), (e, 0, 0)); k.face('glass', [(e * (a + 0.02), -1.3, 1.9), (e * (a + 0.02), 1.3, 1.9), (e * (a + 0.02), 1.3, 3.1), (e * (a + 0.02), -1.3, 3.1)], 0x20262b, (e, 0, 0))
    for u in (-7.2, 7.2): k.box('metal', u - 1.6, u + 1.6, -1.15, 1.15, 0.2, 0.75, 0x2c2e32, skip='')
    return k.shade(reach=0.9, rays=16, strength=0.45)


def models(): return dict(metrobay=bay, metrobayfar=bayfar, metrotrack=track, metroportal=portal, metropier=pier, metroabut=abut, metrohall=hall, metrohallend=hallend, metrocolumn=column, metrocar=car)


if __name__ == '__main__':
    M = {}
    for n, f in models().items():
        if ONLY and n not in ONLY: continue
        k = f(); M[n] = k; print(f'{n:14s} {sum(len(q.p) - 2 for q in k.f):6d} triangles  {sorted({q.part for q in k.f})}', flush=True)
    write('metro' if not ONLY else 'metro-look', M)
