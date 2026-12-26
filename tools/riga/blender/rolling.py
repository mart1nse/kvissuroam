"""Riga's trains, trams, trolleybus and bus, made in Blender, as units for copies: u along the way (the nose along + u), v to its right, nought on the rails'
tops or on the street. Shapes, doors and colours after street photographs of 2023 to 2025 (for looking at only); no operator's name, number or mark.

    /tmp/bv/bin/python tools/riga/blender/rolling.py         (any Python with bpy; half a minute; writes public/data/riga/bake/rolling.bin)

  vend vmid   the electric trains of 2023: dark grey, a yellow line that runs along the roof's edge, comes down beside a door and goes on under the windows
  eend emid   the older ones (ER2): yellow round the windows, dark blue doors, a grey ribbed foot, the round lamp over the driver's two windows, a red foot
  tram        the three part low floor tram: blue foot, white line, all the windows one dark band, white roof
  tatra       the old four axle tram: white, its foot and its windows' band blue; two of them make a set
  trolley     the jointed trolleybus, its poles up to the wires; bus: the twelve metre one. White, the blue foot climbing to the tail
  cistern hopper gondola   goods wagons (Tapa's, tools/tapa/blender/rails.py), in each copy's own colour
  bench timetable clock lamp buffer   the platforms' things (Helsinki's, tools/hel/blender/rolling.py)
(the trams and trains in the game are trams.py's and trains.py's since 26 Dec 2026; these stand there on a page with `&lines=0` alone)
each vehicle with a form for afar: its name and `far`. src/world/hel/stations.js sets them down by tools/riga/platforms.py's list.
"""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
s_ = importlib.util.spec_from_file_location('hel_rolling', os.path.join(HERE, '..', '..', 'hel', 'blender', 'rolling.py'))
H = importlib.util.module_from_spec(s_)
s_.loader.exec_module(H)
import parts  # noqa: E402
from parts import Kit, dim, hold  # noqa: E402
from station import disc  # noqa: E402

T = H.T
INK, DARK, GLASS, TYRE, HUB = 0x2b2a31, 0x4a494e, 0x4d5563, 0x35343a, 0x9b989c
# (which part a sign's face, a red lamp and a far form's row of windows go into)
SIGN, RED, BAND = 'lamp', 'paint', 'paint'
SOFT = 0.42                                               # (how much of the game's pastel these take: a yellow and a blue the city is known by)
STEPS = ((1.25, 0.0), (0.75, 0.62), (0.34, 0.86), (0.1, 0.96))          # (a rounded nose in plan: metres from its tip, how far it has come in)


class Body:
    """One closed shell from a to b: `ring` its outline from the sill up as (height, half width as a share of w), `tip` how far each height of a nose
    stands back from its tip, `col(y, front)` its paint."""

    def __init__(self, k, a, b, w, ring, col, tip=None, nose=False, tail=False, fine=None, blunt=1.0):
        self.k, self.w, self.ring = k, w, ring
        keep = range(len(ring)) if fine is None else fine
        R, tips = [ring[i] for i in keep], [tip[i] if tip else 0.0 for i in keep]
        steps = STEPS if fine is None else (STEPS[0], STEPS[2])
        wide = lambda t: 1 - (1 - 0.62) * blunt * t ** 2.2                 # (half its width left at the tip)

        def row(i, o):
            y, s = R[i]
            half = o * w * s
            head = [(b - tips[i] - d, half * wide(t), y) for d, t in steps] + [(b - tips[i] + 0.03, 0.0, y)] if nose else [(b, half, y)]
            back = [(a + tips[i] - 0.03, 0.0, y)] + [(a + tips[i] + d, half * wide(t), y) for d, t in reversed(steps)] if tail else [(a, half, y)]
            return back + head
        nh, nt = len(steps), len(steps)
        for o in (-1, 1):
            rows = [row(i, o) for i in range(len(R))]
            n = len(rows[0])
            for i in range(len(R) - 1):
                y = (R[i][0] + R[i + 1][0]) / 2
                for j in range(n - 1):
                    q = [rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]]
                    q = [p for e, p in enumerate(q) if all(math.dist(p, x) > 1e-5 for x in q[:e])]
                    if len(q) < 3:
                        continue
                    f = 1 if nose and j >= n - 1 - nh else -1 if tail and j < nt else 0
                    deep = (n - 1 - j if f > 0 else j + 1) if f else 0        # (1 the tip's own faces, up to nh its first turn)
                    k.face('paint', q, col(y, f, deep), (f * (1.4 if deep < 3 else 0.5), o * (0.4 if deep and deep < 3 else 1.0), 0.0 if y < R[-1][0] - 0.6 else 1.0))
        top, low = R[-1][0], R[0][0]
        for x, way, open_ in ((a, -1, tail), (b, 1, nose)):
            if not open_:
                k.face('paint', [(x, -w * 0.93, low), (x, w * 0.93, low), (x, w * 0.88, top - 0.35), (x, -w * 0.88, top - 0.35)], INK, (way, 0, 0))
        k.face('paint', [(a + 0.3, -w * 0.9, low), (b - 0.3, -w * 0.9, low), (b - 0.3, w * 0.9, low), (a + 0.3, w * 0.9, low)], DARK, (0, 0, -1))

    def at(self, y):
        for (y0, s0), (y1, s1) in zip(self.ring, self.ring[1:]):
            if y0 <= y <= y1:
                return self.w * (s0 + (s1 - s0) * (y - y0) / (y1 - y0))
        return self.w * self.ring[0][1]

    def skin(self, o, poly, col, out, part='paint', lit=False):
        """A flat shape of (u, height) laid on the body's side, cut where its outline bends."""
        lo, hi = min(p[1] for p in poly), max(p[1] for p in poly)
        cuts = [lo, *[y for y, _ in self.ring if lo + 0.02 < y < hi - 0.02], hi]

        def half(q, y, up):
            r = []
            for (a, b) in zip(q, q[1:] + q[:1]):
                ina, inb = ((p[1] - y) * up >= -1e-9 for p in (a, b))
                if ina:
                    r.append(a)
                if ina != inb:
                    t = (y - a[1]) / (b[1] - a[1])
                    r.append((a[0] + (b[0] - a[0]) * t, y))
            return r
        for y0, y1 in zip(cuts, cuts[1:]):
            q = half(half(list(poly), y0, 1), y1, -1) if len(cuts) > 2 else list(poly)
            q = [p for e, p in enumerate(q) if all(math.dist(p, x) > 1e-4 for x in q[:e])]
            if len(q) > 2:
                for i in range(1, len(q) - 1, 2):
                    f = [q[0], q[i], q[i + 1]] + ([q[i + 2]] if i + 2 < len(q) else [])
                    self.k.face(part, [(x, o * (self.at(y) + out), y) for x, y in f], col, (0, o, 0), lit=lit)

    def pane(self, o, u0, u1, y0, y1, col, out=0.006, part='paint', lit=False):
        self.skin(o, [(u0, y0), (u1, y0), (u1, y1), (u0, y1)], col, out, part, lit)

    def band(self, o, u, lo, hi, col, out=0.007):
        """A painted band between two lines: heights lo and hi at each u."""
        for i in range(len(u) - 1):
            self.skin(o, [(u[i], lo[i]), (u[i + 1], lo[i + 1]), (u[i + 1], hi[i + 1]), (u[i], hi[i])], col, out)

    def windows(self, o, u0, u1, y0, y1, size, gap=0.08, col=GLASS, out=0.01, frame=None, part='glass'):
        n = max(1, round((u1 - u0) / size))
        w = (u1 - u0) / n
        for i in range(n):
            a, b = u0 + w * i + gap / 2, u0 + w * (i + 1) - gap / 2
            if frame is not None:
                self.pane(o, a - 0.05, b + 0.05, y0 - 0.05, y1 + 0.05, frame, out - 0.003)
            self.pane(o, a, b, y0, y1, col, out, part)


def wheels(k, axles, gauge, r, col=0x86807c, box=0.62):
    """Steel wheels in their bogies' frames."""
    for c in axles:
        for o in (-1, 1):
            v = gauge * o
            f = v + 0.07 * o
            disc(k, 'paint', c, f, r, r, col, o, 12, r * 0.82)
            disc(k, 'paint', c, f - 0.015 * o, r, r * 0.82, 0x5b5350, o, 12)
            a, b = sorted((v + 0.1 * o, v + 0.24 * o))
            k.box('paint', c - box, c + box, a, b, r + 0.02, r + 0.26, DARK, 't')
        k.box('paint', c - box, c + box, -gauge + 0.06, gauge - 0.06, 0.18, r + 0.24, INK, 't')


def tyres(k, axles, w, r=0.48):
    """A bus's wheels, each in its dark arch."""
    for c in axles:
        for o in (-1, 1):
            v = o * (w - 0.02)
            n = 10
            arch = [(c + (r + 0.1) * math.cos(math.pi * i / n), o * (w + 0.005), r + (r + 0.1) * math.sin(math.pi * i / n)) for i in range(n + 1)]
            for i in range(n):
                k.face('paint', [(c, o * (w + 0.005), 0.3), arch[i], arch[i + 1]], INK, (0, o, 0))
            for a in (c - r - 0.1, c + r + 0.1):
                k.face('paint', [(c, o * (w + 0.005), 0.3), (a, o * (w + 0.005), 0.3), (a, o * (w + 0.005), r)], INK, (0, o, 0))
            disc(k, 'paint', c, v + 0.035 * o, r, r, TYRE, o, 14, 0.27)
            disc(k, 'paint', c, v + 0.03 * o, r, 0.27, HUB, o, 12)
            disc(k, 'paint', c, v + 0.045 * o, r, 0.1, DARK, o, 8)
            a, b = sorted((o * (w - 0.32), v))
            for i in range(14):
                p, q = 2 * math.pi * i / 14, 2 * math.pi * (i + 1) / 14
                if min(math.sin(p), math.sin(q)) < 0.35:
                    k.face('paint', [(c + r * math.cos(p), a, r + r * math.sin(p)), (c + r * math.cos(q), a, r + r * math.sin(q)), (c + r * math.cos(q), b, r + r * math.sin(q)), (c + r * math.cos(p), b, r + r * math.sin(p))], TYRE, (math.cos((p + q) / 2), 0, math.sin((p + q) / 2)))


def bow(k, u, y0, y1, w=0.8):
    """The bow that takes the current off the wire, half up."""
    k.box('paint', u - 0.7, u + 0.9, -0.55, 0.55, y0, y0 + 0.14, 0x6d6c73, 'b')
    m = y0 + (y1 - y0) * 0.5
    for v in (-0.42, 0.42):
        k.tube('paint', [(u + 0.6, v, y0 + 0.12), (u - 0.75, v * 0.7, m), (u + 0.45, v * 0.6, y1 - 0.05)], 0.026, 0x6d6c73, 5)
    k.box('paint', u + 0.36, u + 0.54, -w, w, y1 - 0.06, y1, INK, '')


def boxes(k, list_, y0, w, col=0xb3b1b6):
    for a, b, y in list_:
        k.box('paint', a, b, -w, w, y0, y, col, 'b')
        n = max(2, round((b - a) / 0.7))
        for i in range(n):
            u = a + (b - a) * (i + 0.5) / n
            k.box('paint', u - 0.02, u + 0.02, -w + 0.08, w - 0.08, y, y + 0.025, 0x7d7c83, 'b')


def lamps(k, x, way, list_, y, r, lean=0.0):
    """Round lamps on a front: x where the front is at v 0; list_ of (v, x behind it, colour, lit part?)."""
    for v, back, col, lit in list_:
        c = x - way * back
        pts = [(c + way * (0.012 - lean * r * math.sin(2 * math.pi * i / 10)), v + r * math.cos(2 * math.pi * i / 10), y + r * math.sin(2 * math.pi * i / 10)) for i in range(10)]
        k.face('lamp' if lit else RED, pts, col, (way, 0, 0), lit=True)


# ---------------------------------------------------------------- the electric train of 2023
GREY, YELLOW = 0x43464d, 0xf2bd1d
VRING = [(0.55, 0.965), (1.0, 0.995), (1.35, 1.0), (1.72, 1.0), (2.0, 1.0), (3.0, 0.985), (3.3, 0.97), (3.62, 0.9), (3.92, 0.68), (4.05, 0.0)]
VTIP = [0.42, 0.1, 0.0, 0.04, 0.16, 0.78, 1.0, 1.35, 1.9, 2.3]
VW = 1.42


def vivi(nose, L, doors, fine=True):
    hold(SOFT)
    k = Kit(0.0, 301 + nose)
    h = L / 2

    def col(y, f, deep):
        if f and deep < 3:
            return YELLOW if y < 1.72 or y > 3.3 else INK
        if f:
            return YELLOW
        return GREY if y < 3.3 else YELLOW if y < 3.62 else 0x5b5a61
    B = Body(k, -h, h, VW, VRING, col, VTIP, nose=nose, fine=None if fine else (0, 3, 6, 7, 9))
    ease = lambda t: t * t * (3 - 2 * t)
    for o in (-1, 1):
        # the yellow line: from the roof's edge beside a door down to under the windows, and along there to the car's end
        for d, w, end in ([(doors[0], -1, -h)] if nose else [(doors[0], -1, -h), (doors[1], 1, h)]):
            a = d + w * 0.72
            n = 7 if fine else 3
            us = [a + w * 3.4 * i / n for i in range(n + 1)]
            mid = [3.18 - 1.75 * ease(i / n) for i in range(n + 1)]
            B.band(o, [a - w * 1.6, *us, end], [3.16, *[m - 0.2 for m in mid], 1.23], [3.36, *[m + 0.2 for m in mid], 1.63], YELLOW)
        if nose:                                              # (the flash behind the driver's window)
            B.band(o, [h - 4.9, h - 3.2, h - 1.55], [0.98, 1.2, 1.2], [0.98, 1.62, 3.3], YELLOW, 0.006)
            if fine:
                B.pane(o, h - 3.3, h - 2.05, 2.02, 2.92, GLASS, 0.011, 'glass')
    if not fine:
        for o in (-1, 1):
            B.pane(o, -h + 0.6, h - (4.0 if nose else 0.6), 2.0, 2.95, INK if BAND == 'paint' else GLASS, 0.004, BAND)
            for d in doors:
                B.pane(o, d - 0.7, d + 0.7, 0.72, 3.0, YELLOW, 0.012)
        k.box('paint', -h + 0.8, h - (4.5 if nose else 1.0), -0.95, 0.95, 3.9, 4.3, 0x6f6e75, 'b')
        for c in (-h + 1.9, h - 2.6) if nose else (-h + 1.9, h - 1.9):
            k.box('paint', c - 1.6, c + 1.6, -0.95, 0.95, 0.05, 0.6, DARK, 'b')
        k.shade(1.0, 12, 0.7)
        return k
    for o in (-1, 1):
        for d in doors:
            B.pane(o, d - 0.78, d + 0.78, 0.62, 3.12, INK, 0.012)
            for q in (-0.375, 0.375):
                B.pane(o, d + q - 0.355, d + q + 0.355, 0.66, 3.06, YELLOW, 0.017)
                B.pane(o, d + q - 0.2, d + q + 0.2, 1.62, 2.72, GLASS, 0.022, 'glass')
        cuts = [-h + 0.5, *[x for d in sorted(doors) for x in (d - 1.1, d + 1.1)], h - (5.0 if nose else 0.5)]
        for a, b in zip(cuts[::2], cuts[1::2]):
            if b - a > 1.0:
                B.windows(o, a, b, 2.0, 2.88, 1.9, 0.42)
        for a, b in ((-h + 3.4, h - 4.6),):
            c, d = sorted((o * VW * 0.93, o * VW * 0.99))
            k.box('paint', a, b, c, d, 0.24, 0.56, 0x4c4b52, 't')
    ax = (-h + 0.95, -h + 2.85, h - 3.6, h - 1.7) if nose else (-h + 0.95, -h + 2.85, h - 2.85, h - 0.95)
    wheels(k, ax, 0.76, 0.42)
    k.box('paint', -h - 0.32, -h + 0.02, -1.15, 1.15, 0.7, 3.55, INK, '')                       # (the bellows)
    boxes(k, [(-h + 1.0, -h + 4.6, 4.34), (-h + 5.4, -h + 8.0, 4.26), (1.0, 5.2, 4.34)] if nose else [(-h + 0.9, -h + 4.0, 4.32), (h - 5.4, h - 1.0, 4.34)], 3.9, 0.92, 0x87868d)
    if nose:
        lamps(k, h, 1, [(o * v, b, c, True) for o in (-1, 1) for v, b, c in ((0.62, 0.02, 0xf6f1e2), (0.86, 0.12, 0xf6f1e2))], 1.5, 0.085, 0.05)
        k.box('paint', h - 0.2, h + 0.1, -0.3, 0.3, 0.72, 1.06, INK, '')
        k.box('paint', h - 1.3, h - 0.35, -1.0, 1.0, 0.2, 0.55, 0x4c4b52, 't')
        k.face(SIGN, [(h - 0.815, -0.45, 3.12), (h - 0.815, 0.45, 3.12), (h - 0.965, 0.45, 3.32), (h - 0.965, -0.45, 3.32)], 0xf0a53a, (1, 0, 0.3), lit=True)
    else:
        bow(k, -1.6, 3.98, 5.5)
    k.shade(1.0, 24, 0.7)
    return k


# ---------------------------------------------------------------- the older one
STRAW, NAVY, RIBS, ROOF, SCARLET, CREAM = 0xf0c23a, 0x33407e, 0xb4b0b4, 0x8b7d77, 0xd8453c, 0xf1ead6
ERING = [(0.92, 0.97), (1.25, 0.995), (1.62, 1.0), (1.95, 1.0), (3.12, 0.995), (3.32, 0.985), (3.62, 0.93), (3.92, 0.74), (4.12, 0.4), (4.18, 0.0)]
ETIP = [0.16, 0.05, 0.0, 0.03, 0.42, 0.5, 0.72, 1.2, 1.9, 2.4]
EW = 1.72


def er2(nose, fine=True):
    hold(SOFT)
    k = Kit(0.0, 311 + nose)
    h = 9.8

    def col(y, f, deep):
        if f and deep < 3:
            return SCARLET if y < 1.25 else NAVY if y < 1.62 else SCARLET if y < 1.95 else STRAW if y < 3.62 else ROOF
        return RIBS if y < 1.25 else NAVY if y < 1.62 else STRAW if y < 3.32 else ROOF
    B = Body(k, -h, h, EW, ERING, col, ETIP, nose=nose, fine=None if fine else (0, 1, 3, 5, 7, 9), blunt=0.75)
    doors = (-7.6, 5.4) if nose else (-7.6, 7.6)
    lo, hi = -6.6, (4.4 if nose else 6.6)
    for o in (-1, 1):
        if fine:
            B.band(o, [-h, h - (2.4 if nose else 0)], [1.62, 1.62], [1.7, 1.7], CREAM, 0.005)
            B.band(o, [-h, h - (2.6 if nose else 0)], [3.2, 3.2], [3.3, 3.3], CREAM, 0.005)
            for q in range(4):                                # (its foot's ribs)
                y = 0.98 + 0.075 * q
                B.pane(o, -h + 0.1, h - (1.6 if nose else 0.1), y, y + 0.022, dim(RIBS, 0.72), 0.004, lit=True)
            B.windows(o, lo, hi, 2.05, 2.98, 1.32, 0.34, frame=CREAM)
        else:
            B.windows(o, lo, hi, 2.05, 2.98, 2.7, 0.5, col=INK, part='glass' if BAND == 'paint' else BAND)
        for d in doors:
            B.pane(o, d - 0.68, d + 0.68, 0.98, 3.1, NAVY, 0.012)
            if fine:
                for q in (-0.32, 0.32):
                    B.pane(o, d + q - 0.3, d + q + 0.3, 1.02, 3.04, dim(NAVY, 0.88), 0.016)
                    B.pane(o, d + q - 0.17, d + q + 0.17, 2.05, 2.85, GLASS, 0.02, 'glass')
        if nose and fine:                                     # (the driver's own door and window)
            B.pane(o, 6.55, 7.15, 0.98, 3.05, NAVY, 0.012)
            B.pane(o, 6.68, 7.02, 2.1, 2.9, GLASS, 0.016, 'glass')
            B.pane(o, 7.5, 8.3, 2.1, 2.92, GLASS, 0.01, 'glass')
    if not fine:
        for c in (-6.6, 6.6):
            k.box('paint', c - 1.6, c + 1.6, -1.0, 1.0, 0.08, 0.95, DARK, 'b')
        k.shade(1.0, 12, 0.7)
        return k
    for c in (-6.65, 6.65):
        wheels(k, (c - 1.25, c + 1.25), 0.76, 0.47)
        k.box('paint', c - 1.75, c + 1.75, -1.02, 1.02, 0.5, 0.78, DARK, '')
    for a, b in ((-4.4, -1.6), (-1.0, 2.2), (2.7, 4.3)):
        k.box('paint', a, b, -1.3, 1.3, 0.42, 0.94, 0x55535a, 't')
    k.box('paint', -h - 0.28, -h + 0.02, -0.75, 0.75, 1.05, 3.4, INK, '')
    for u in (-7.0, -4.0, -1.0, 2.0, 5.0):                    # (the roof's vents)
        for o in (-1, 1):
            k.box('paint', u - 0.35, u + 0.35, *sorted((o * 0.55, o * 0.95)), 3.96, 4.2, dim(ROOF, 0.85), 'b')
    if nose:
        for o in (-1, 1):                                     # (two windows, a post between them; its lamps; the round one above)
            q = lambda v, y: (h - 0.03 - (0.03 + 0.39 * (y - 1.95) / 1.17) - 0.32 * max(0.0, abs(v) - 0.05) ** 2 * 0.4 + 0.075, v, y)
            pts = [q(o * 0.07, 2.14), q(o * 0.86, 2.14), q(o * 0.86, 2.98), q(o * 0.07, 2.98)]
            k.face('paint', [q(o * 0.02, 2.08), q(o * 0.92, 2.08), q(o * 0.92, 3.04), q(o * 0.02, 3.04)], INK, (1, 0, 0.3))
            k.face('glass', [(x + 0.012, v, y) for x, v, y in pts], GLASS, (1, 0, 0.3))
        lamps(k, h, 1, [(o * 0.78, 0.08, 0xf6f1e2, True) for o in (-1, 1)], 1.44, 0.12)
        disc(k, 'paint', h - 0.62, 0.0, 3.52, 0.21, DARK, (1, 0), 12)
        disc(k, 'lamp', h - 0.6, 0.0, 3.52, 0.15, 0xf6f1e2, (1, 0), 12)
        k.box('paint', h - 0.35, h + 0.18, -0.16, 0.16, 0.86, 1.14, INK, '')
        k.box('paint', h - 0.5, h - 0.12, -1.1, 1.1, 0.4, 0.92, SCARLET, 'b')
    else:
        k.box('paint', h - 0.02, h + 0.28, -0.75, 0.75, 1.05, 3.4, INK, '')
        bow(k, -5.0, 4.12, 5.5)
    k.shade(1.0, 24, 0.7)
    return k


# ---------------------------------------------------------------- the trams
BLUE, WHITE = 0x2f56b0, 0xf0f0f2
TRING = [(0.2, 0.96), (0.62, 1.0), (1.02, 1.0), (1.3, 1.0), (2.7, 0.985), (3.02, 0.95), (3.26, 0.84), (3.36, 0.0)]
TTIP = [0.35, 0.06, 0.0, 0.16, 1.3, 1.75, 2.15, 2.6]
TW = 1.24


JOINT = 5.2                                               # (how far the low floor tram's joints are from its middle)


def lowfloor(fine=True, only=None):
    """The whole tram, or `only` its 'head' (the nose's section, moved so that its joint is at u 0) or its 'mid' with both joints: lines.py's, which bend."""
    hold(SOFT)
    k = Kit(0.0, 321)

    def col(y, f, deep):
        if f and deep < 3:
            return BLUE if y < 0.62 else WHITE if y < 1.02 else INK if y < 3.02 else 0x8f8e95
        return BLUE if y < 0.62 else WHITE if y < 1.02 else INK if y < 2.7 else WHITE if y < 3.26 else 0xb9b8bd
    P = [(-15.7, -5.5, False, True), (-4.9, 4.9, False, False), (5.5, 15.7, True, False)]
    has = lambda u: only is None or (u > 5.3 if only == 'head' else abs(u) < 5.3)
    P = [q for q in P if has((q[0] + q[1]) / 2)]
    S = [Body(k, a, b, TW, TRING, col, TTIP, nose=n, tail=t, fine=None if fine else (0, 1, 2, 4, 6, 7)) for a, b, n, t in P]
    for x in filter(has, (-5.2, 5.2)):
        k.box('paint', x - 0.32, x + 0.32, -1.08, 1.08, 0.36, 3.1, 0x5e5550, '')
        if fine:
            for d in (-0.2, 0.0, 0.2):
                k.box('paint', x + d - 0.03, x + d + 0.03, -1.13, 1.13, 0.34, 3.14, 0x74685f, '')
    bog = list(filter(has, (-12.6, -5.2, 5.2, 12.6)))
    if not fine:
        for c in bog:
            k.box('paint', c - 1.2, c + 1.2, -0.9, 0.9, 0.02, 0.3, DARK, 'b')
        for a, b in ((-11.5, -6.5), (-3.8, 3.8), (6.5, 11.5)):
            if has((a + b) / 2):
                k.box('paint', a, b, -0.85, 0.85, 3.2, 3.6, 0xc4c3c8, 'b')
        if BAND != 'paint':
            for o in (-1, 1):
                for B, (a, b, n, t) in zip(S, P):
                    B.pane(o, a + (2.6 if t else 0.25), b - (2.6 if n else 0.25), 1.1, 2.6, GLASS, 0.01, BAND)
        k.shade(1.0, 12, 0.7)
        return moved(k, only)
    doors = [d for d in ((-10.2, -7.2), (-2.4, 2.4), (7.2, 10.2)) if has(sum(d) / 2)]
    for o in (-1, 1):
        for B, (a, b, n, t), dd in zip(S, P, doors):
            for d in dd:
                B.pane(o, d - 0.76, d + 0.76, 0.28, 2.66, INK, 0.006)
                for q in (-0.36, 0.36):
                    B.pane(o, d + q - 0.32, d + q + 0.32, 0.36, 2.58, GLASS, 0.012, 'glass')
                B.pane(o, d - 0.78, d - 0.72, 0.3, 2.64, WHITE, 0.012, lit=True)
                B.pane(o, d + 0.72, d + 0.78, 0.3, 2.64, WHITE, 0.012, lit=True)
            cuts = [a + (3.0 if t else 0.25), *[x for d in dd for x in (d - 0.85, d + 0.85)], b - (3.0 if n else 0.25)]
            for q, e in zip(cuts[::2], cuts[1::2]):
                if e - q > 0.5:
                    B.windows(o, q, e, 1.1, 2.6, 1.5, 0.07)
    for c in bog:
        wheels(k, (c - 0.9, c + 0.9), 0.76, 0.31, box=0.4)
    for w in [w for w in (1, -1) if has(w * 15.0)]:
        x = w * 15.7
        lamps(k, x, w, [(o * 0.72, 0.1, 0xf6f1e2 if w > 0 else 0xc23c3e, w > 0) for o in (-1, 1)], 0.82, 0.1)
        z = x - w * 1.42
        k.face(SIGN, [(z + 0.26 * w, -0.5, 2.62), (z + 0.26 * w, 0.5, 2.62), (z + 0.02 * w, 0.5, 2.82), (z + 0.02 * w, -0.5, 2.82)], 0xf08c3a, (w, 0, 0.6), lit=True)
        k.box('paint', *sorted((x - w * 0.55, x - w * 0.04)), -0.55, 0.55, 0.1, 0.26, DARK, '')
        for o in (-1, 1):
            k.box('paint', *sorted((x - w * 2.2, x - w * 2.05)), *sorted((o * 1.25, o * 1.42)), 2.15, 2.5, INK, '')
    boxes(k, [q for q in ((-12.4, -9.4, 3.68), (-9.0, -6.4, 3.62), (-4.2, -1.9, 3.66), (2.0, 4.3, 3.62), (6.4, 9.2, 3.62), (9.6, 12.4, 3.68)) if has(q[0])], 3.22, 0.86, 0xd2d1d5)
    if has(0.0):
        bow(k, 0.0, 3.32, 5.45, 0.78)
    k.shade(1.0, 24, 0.7)
    return moved(k, only)


def moved(k, only):
    if only == 'head':
        for f in k.f:
            f.p = [(u - JOINT, y, v) for u, y, v in f.p]
    return k


RRING = [(0.38, 0.9), (0.62, 0.975), (0.9, 1.0), (1.48, 1.0), (1.58, 1.0), (2.42, 0.965), (2.62, 0.95), (2.86, 0.84), (3.02, 0.5), (3.05, 0.0)]
RTIP = [0.42, 0.16, 0.0, 0.06, 0.14, 0.86, 0.98, 1.25, 1.9, 2.4]
RW = 1.25


def tatra(fine=True):
    hold(SOFT)
    k = Kit(0.0, 331)

    def col(y, f, deep):
        if f and deep < 3 and 1.58 < y < 2.42:
            return INK
        return BLUE if y < 0.62 else WHITE if y < 1.48 else BLUE
    B = Body(k, -7.0, 7.0, RW, RRING, col, RTIP, nose=True, tail=True, fine=None if fine else (0, 1, 3, 5, 7, 9), blunt=1.35)
    doors = (4.5, 0.1, -4.3)                                  # (on its right alone)
    if not fine:
        for o in (-1, 1):
            B.pane(o, -5.2, 5.2, 1.6, 2.36, INK if BAND == 'paint' else GLASS, 0.006, BAND)
        for d in doors:
            B.pane(1, d - 0.6, d + 0.6, 0.45, 2.42, WHITE, 0.012)
        for c in (-3.2, 3.2):
            k.box('paint', c - 1.3, c + 1.3, -0.9, 0.9, 0.02, 0.42, DARK, 'b')
        k.shade(1.0, 12, 0.7)
        return k
    for o in (-1, 1):
        cuts = [-5.3, *[x for d in sorted(doors) for x in (d - 0.72, d + 0.72)], 5.3] if o > 0 else [-5.3, 5.3]
        for a, b in zip(cuts[::2], cuts[1::2]):
            if b - a > 0.4:
                B.windows(o, a, b, 1.62, 2.36, 1.32, 0.16)
        for x in (-5.42, 5.42):                               # (the slanted panes by the drivers)
            a, b = sorted((x, x + math.copysign(0.42, x)))
            B.pane(o, a, b, 1.64, 2.34, GLASS, 0.008, 'glass')
        B.band(o, [-6.2, 6.2], [1.0, 1.0], [1.03, 1.03], dim(WHITE, 0.86), 0.004)
    for d in doors:
        B.pane(1, d - 0.68, d + 0.68, 0.44, 2.46, BLUE, 0.008)
        for i in range(4):
            u = d - 0.62 + 0.31 * i
            B.pane(1, u + 0.015, u + 0.295, 0.48, 2.42, WHITE, 0.014)
            B.pane(1, u + 0.055, u + 0.255, 1.3, 2.32, GLASS, 0.018, 'glass')
            B.pane(1, u + 0.055, u + 0.255, 0.62, 1.12, GLASS, 0.018, 'glass')
    for c in (-3.2, 3.2):
        wheels(k, (c - 0.95, c + 0.95), 0.76, 0.35, box=0.42)
    for a, b in ((-1.6, 1.6),):
        k.box('paint', a, b, -1.05, 1.05, 0.16, 0.4, DARK, 't')
    for w, l in ((1, [(-0.62, 0.0, 0xf6f1e2, True), (0.62, 0.0, 0xf6f1e2, True)]), (-1, [(-0.72, 0.05, 0xc23c3e, False), (0.72, 0.05, 0xc23c3e, False)])):
        x = w * 7.0
        lamps(k, x, w, [(v, 0.1 + b, c, t) for v, b, c, t in l], 1.02, 0.12)
        z = x - w * 0.8
        k.face(SIGN, [(z - 0.02 * w, -0.42, 2.46), (z - 0.02 * w, 0.42, 2.46), (z - 0.17 * w, 0.42, 2.66), (z - 0.17 * w, -0.42, 2.66)], 0x4fae7c, (w, 0, 0.4), lit=True)
        k.box('paint', *sorted((x - w * 0.3, x + w * 0.12)), -0.09, 0.09, 0.42, 0.56, INK, '')
    for o in (-1, 1):
        k.box('paint', 5.75, 5.85, *sorted((o * 1.3, o * 1.48)), 1.9, 2.25, INK, '')
    boxes(k, [(-2.6, -0.9, 3.26), (3.0, 4.6, 3.22)], 2.98, 0.6, 0xa9a8ad)
    bow(k, 1.4, 3.04, 5.45, 0.78)
    k.shade(1.0, 24, 0.7)
    return k


# ---------------------------------------------------------------- the trolleybus and the bus
BRING = [(0.3, 0.965), (0.72, 1.0), (1.18, 1.0), (1.3, 1.0), (2.62, 0.985), (2.86, 0.96), (3.06, 0.86), (3.12, 0.0)]
BTIP = [0.2, 0.03, 0.0, 0.02, 0.2, 0.34, 0.6, 0.9]
BW = 1.27


def coach(joint, fine=True):
    """The jointed trolleybus (18 m) or the plain bus (12 m)."""
    hold(SOFT)
    k = Kit(0.0, 341 + joint)

    def col(y, f, deep):
        if f and deep < 3:
            return WHITE if y < 1.3 or y > 2.86 else INK
        return WHITE if y < 1.3 else INK if y < 2.62 else WHITE
    P = [(-9.0, -1.75, False, True), (-1.05, 9.0, True, False)] if joint else [(-6.0, 6.0, True, True)]
    S = [Body(k, a, b, BW, BRING, col, BTIP, nose=n, tail=t, fine=None if fine else (0, 3, 4, 6, 7), blunt=0.55) for a, b, n, t in P]
    end = P[-1][1]
    tail = P[0][0]
    ease = lambda t: t * t * (3 - 2 * t)
    for o in (-1, 1):                                         # (the blue foot, climbing towards the tail)
        for B, (a, b, n, t) in zip(S, P):
            u0, u1 = a + (0.55 if t else 0.0), b - (0.5 if n else 0.0)
            m = 9 if fine else 3
            us = [u0 + (u1 - u0) * i / m for i in range(m + 1)]
            top = lambda u: 0.62 + 0.66 * ease(min(1, max(0, (end - 2.0 - u) / (end - tail - 3.5))))
            B.band(o, us, [0.31] * (m + 1), [top(u) for u in us], BLUE, 0.004)
            if t:
                B.band(o, [u0, u0 + 1.5], [1.24, 1.24], [2.6, 1.24], BLUE, 0.005)
    if joint:
        k.box('paint', -1.77, -1.03, -1.12, 1.12, 0.34, 2.98, 0x3f3e45, '')
        if fine:
            for d in (-0.24, -0.08, 0.08, 0.24):
                k.box('paint', -1.4 + d - 0.03, -1.4 + d + 0.03, -1.17, 1.17, 0.32, 3.02, 0x55545b, '')
    ax = (6.3, 0.35, -5.7) if joint else (3.3, -2.65)
    doors = (7.75, 3.2, -3.35, -7.4) if joint else (4.75, 0.35, -4.5)
    if not fine:
        for c in ax:
            for o in (-1, 1):
                disc(k, 'paint', c, o * (BW + 0.01), 0.48, 0.48, TYRE, o, 8)
        k.box('paint', *((-0.6, 5.6) if joint else (-4.6, 0.5)), -0.95, 0.95, 3.05, 3.4 if joint else 3.3, 0xdddce0, 'b')
        k.shade(1.0, 12, 0.7)
        return k
    tyres(k, ax, BW)
    for o in (-1, 1):
        for B, (a, b, n, t) in zip(S, P):
            dd = sorted(d for d in doors if a < d < b) if o > 0 else []
            for d in dd:
                w = 0.6
                B.pane(o, d - w - 0.05, d + w + 0.05, 0.32, 2.6, INK, 0.007)
                for q in (-0.3, 0.3):
                    B.pane(o, d + q - 0.27, d + q + 0.27, 0.42, 2.52, GLASS, 0.012, 'glass')
            cuts = [a + (0.7 if t else 0.12), *[x for d in dd for x in (d - 0.72, d + 0.72)], b - (0.75 if n else 0.12)]
            for q, e in zip(cuts[::2], cuts[1::2]):
                if e - q > 0.4:
                    B.windows(o, q, e, 1.34, 2.56, 1.5, 0.06)
    for w, x in ((1, end), (-1, tail)):
        lamps(k, x, w, [(o * v, b, c, w > 0) for o in (-1, 1) for v, b, c in (((0.92, 0.12, 0xf6f1e2), (0.7, 0.05, 0xf6f1e2)) if w > 0 else ((0.95, 0.13, 0xc23c3e),))], 0.62 if w > 0 else 0.95, 0.09)
        z = x - w * 0.21
        k.face(SIGN, [(z + 0.045 * w, -0.72, 2.66), (z + 0.045 * w, 0.72, 2.66), (z + 0.02 * w, 0.72, 2.83), (z + 0.02 * w, -0.72, 2.83)], 0xf08c3a, (w, 0, 0.2), lit=True)
    for o in (-1, 1):
        k.box('paint', end - 0.18, end + 0.06, *sorted((o * 1.3, o * 1.46)), 2.0, 2.45, INK, '')
    k.face('paint', [(end - 0.02, -0.28, 0.42), (end - 0.02, 0.28, 0.42), (end - 0.0, 0.28, 0.54), (end - 0.0, -0.28, 0.54)], WHITE, (1, 0, 0), lit=True)
    if joint:
        boxes(k, [(1.2, 5.6, 3.44), (-0.6, 0.9, 3.36), (-6.0, -4.2, 3.38)], 3.04, 0.95, 0xdddce0)
        for v, e in ((-0.3, -1.3), (0.3, -0.7)):              # (its poles, to the wires over the lane's inner side)
            k.tube('paint', [(-3.1, v, 3.25), (-9.4, e, 5.5)], 0.028, 0x55545b, 5)
            k.box('paint', -9.55, -9.3, e - 0.035, e + 0.035, 5.46, 5.56, INK, '')
        k.box('paint', -3.5, -2.6, -0.5, 0.5, 3.08, 3.3, 0x55545b, 'b')
    else:
        boxes(k, [(-4.8, -2.4, 3.34), (-0.6, 1.4, 3.28)], 3.04, 0.92, 0xdddce0)
    k.shade(1.0, 24, 0.7)
    return k


def main():
    parts.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'data', 'riga', 'bake')
    L = 28.2, 26.0
    D = (8.4, -1.2), (-4.6, 4.6)
    dv = lambda nose, fine: vivi(nose, L[not nose], D[not nose] if not nose else (D[0][1], D[0][0]), fine)
    kits = dict(vend=dv(True, True), vmid=dv(False, True), eend=er2(True), emid=er2(False), tram=lowfloor(), tatra=tatra(), trolley=coach(1), bus=coach(0),
                vendfar=dv(True, False), vmidfar=dv(False, False), eendfar=er2(True, False), emidfar=er2(False, False), tramfar=lowfloor(False), tatrafar=tatra(False), trolleyfar=coach(1, False), busfar=coach(0, False))
    hold(0.8)
    kits.update(cistern=T.cistern(), hopper=T.hopper(), gondola=T.gondola(), cisternfar=T.afar(12.0, T.far_tank), hopperfar=T.afar(14.6, T.far_hopper), gondolafar=T.afar(13.9, T.far_gondola))
    kits.update(bench=H.bench(), timetable=H.timetable(), clock=H.clock(), lamp=H.lamp(), buffer=H.buffer())
    parts.write('rolling', kits)


if __name__ == '__main__':
    main()
