"""Helsinki's trains and trams, made in Blender, as units for copies, u along the track (its nose along + u), v across it, nought on the rails' tops: the
commuter train of the capital's region (its end car and its middle one, four to a train) and the city's three part tram on fixed bogies, each with a form
for afar; the platforms' and the stops' own things are elsewhere (src/world/hel/rolling.js sets them down). No operator's name or mark.

    /path/to/python-with-bpy tools/hel/blender/rolling.py

The train is of the same maker's family as Tapa's (tools/tapa/blender/rails.py: its outline, doors and roof), here in the purple the region's trains
have had since 2015, 75.2 m long, 3.2 wide, 4.4 high, its floor 0.6 m over the rails. The tram: 27.6 m, 2.4 wide, green under a cream band.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tapa', 'blender'))
import rails as T  # noqa: E402  (Tapa's: its shell, doors, wheels)
from parts import Kit, dim, hold  # noqa: E402
from station import disc  # noqa: E402

PURPLE, LILAC, SILVER = 0x8a4c96, 0xb79ac0, 0xdcdadd
T.CARROT, T.SILVER, T.W = PURPLE, SILVER, 1.6

GREEN, CREAM, INK, GREY, DARK = 0x3f7f58, 0xefe0a8, 0x2b2a31, 0x9c9ba1, 0x4a494e
W = 1.2                                                               # (half the tram's width)
# its outline from the sill up: (height, share of W), and how far each height stands back from its nose's tip
RING = [(0.28, 0.97), (0.62, 1.0), (1.0, 1.0), (1.42, 1.0), (2.62, 0.985), (2.95, 0.95), (3.12, 0.86), (3.2, 0.0)]
NOSE = [0.30, 0.06, 0.0, 0.10, 0.62, 0.86, 1.06, 1.2]


def shell(k, a, b, nose, tail, fine=True):
    """One part of the tram from a to b (a < b): green to the windows' foot, the dark band of the windows, cream over it; its nose rounded in plan."""
    ring = RING if fine else [RING[i] for i in (0, 3, 4, 6, 7)]
    tip = [NOSE[RING.index(r)] for r in ring]
    turn = (1.15, 0.72, 0.38, 0.14, 0.0) if fine else (0.9, 0.0)

    def row(i, o):
        y, w = ring[i][1] and ring[i][0], ring[i][1] * W
        y = ring[i][0]
        head = [(b - tip[i] - d, o * w * (0.66 + 0.34 * math.sin(math.pi / 2 * d / turn[0])), y) for d in turn] + [(b - tip[i] + 0.07, 0.0, y)] if nose else [(b, o * w, y)]
        back = [(a + tip[i] - 0.07, 0.0, y)] + [(a + tip[i] + d, o * w * (0.66 + 0.34 * math.sin(math.pi / 2 * d / turn[0])), y) for d in reversed(turn)] if tail else [(a, o * w, y)]
        return back + head
    for o in (-1, 1):
        R = [row(i, o) for i in range(len(ring))]
        n = len(R[0])
        for i in range(len(ring) - 1):
            y = (ring[i][0] + ring[i + 1][0]) / 2
            for j in range(n - 1):
                q = [R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j]]
                if q[2] == q[3] or math.dist(q[2], q[3]) < 1e-6:
                    q = q[:3]
                mu = sum(p[0] for p in q) / len(q)
                end = 1.0 if nose and mu > b - 1.25 else -1.0 if tail and mu < a + 1.25 else 0.0
                front = (nose and j >= n - (3 if fine else 2)) or (tail and j < (2 if fine else 1))
                col = GREEN if y < 1.42 else INK if y < 2.62 else CREAM if y < 3.05 else GREY
                if front and y < 1.42:
                    col = GREEN if y < 1.0 or not fine else INK
                k.face('paint', q, col, (end * 1.2, o * (0.3 if front else 1.0), 0.0 if y < 2.7 else 0.5 if y < 3.05 else 1.6))
    for x, w in ((a, -1), (b, 1)):
        if (w < 0 and not tail) or (w > 0 and not nose):
            k.face('paint', [(x, -1.1, 0.3), (x, 1.1, 0.3), (x, 1.05, 3.05), (x, -1.05, 3.05)], INK, (w, 0, 0))
    k.face('paint', [(a + 0.3, -1.05, 0.28), (b - 0.3, -1.05, 0.28), (b - 0.3, 1.05, 0.28), (a + 0.3, 1.05, 0.28)], DARK, (0, 0, -1))


def tram(fine=True):
    hold(0.5)
    k = Kit(0.0, 231)
    parts = [(-13.8, -5.0, False, True), (-4.45, 4.45, False, False), (5.0, 13.8, True, False)]
    for a, b, nose, tail in parts:
        shell(k, a, b, nose, tail, fine)
    for x in (-4.72, 4.72):                                           # (the bellows)
        k.box('paint', x - 0.3, x + 0.3, -1.06, 1.06, 0.42, 3.0, 0x37363c, '')
        if fine:
            for d in (-0.18, 0.0, 0.18):
                k.box('paint', x + d - 0.03, x + d + 0.03, -1.1, 1.1, 0.4, 3.04, 0x47464d, '')
    axles = (-10.35, -8.55, -2.7 + 1.8, 0.9, 8.55, 10.35)
    if not fine:
        for c in (-9.45, 0.0, 9.45):
            k.box('paint', c - 1.3, c + 1.3, -0.8, 0.8, 0.02, 0.4, DARK, 'b')
        for a, b in ((-11.0, -6.5), (-3.0, 3.0), (6.5, 11.0)):
            k.box('paint', a, b, -0.85, 0.85, 3.05, 3.5, 0xb9b8bd, 'b')
        k.shade(1.0, 12, 0.7)
        return k
    # doors: single by the drivers, double ones between; panes; the thin cream line under the windows
    doors = {(-13.8, -5.0): (-6.35,), (-4.45, 4.45): (-3.3, 3.3), (5.0, 13.8): (6.35, 11.35)}
    for o in (-1, 1):
        def pane(u0, u1, y0, y1, col, out=0.006, part='paint', lit=False):
            k.face(part, [(u0, o * (W + out), y0), (u1, o * (W + out), y0), (u1, o * (W * 0.988 + out), y1), (u0, o * (W * 0.988 + out), y1)], col, (0, o, 0), lit=lit)
        for (a, b), dd in doors.items():
            lo, hi = a + (1.9 if a < -10 else 0.18), b - (1.9 if b > 10 else 0.18)
            for d in dd:
                w = 0.42 if abs(d) > 11 else 0.68
                pane(d - w - 0.05, d + w + 0.05, 0.36, 2.58, INK, 0.004)
                for q in ((-w, -0.015), (0.015, w)) if w > 0.5 else ((-w, w),):
                    pane(d + q[0], d + q[1], 0.38, 1.0, GREEN, 0.012)
                    pane(d + q[0] + 0.05, d + q[1] - 0.05, 1.04, 2.5, 0x4d5563, 0.014, 'glass')
            u = lo
            for e in [d - 0.82 for d in sorted(dd)] + [hi]:
                if e - u > 0.5:
                    n = max(1, round((e - u) / 1.5))
                    s = (e - u) / n
                    for i in range(n):
                        pane(u + s * i + 0.04, u + s * (i + 1) - 0.04, 1.47, 2.56, 0x4d5563, 0.008, 'glass')
                    pane(u, e, 1.3, 1.37, CREAM, 0.005, lit=True)
                u = e + 1.64
        for c in axles:
            v = 0.5 * o
            f = v + 0.07 * o
            disc(k, 'paint', c, f, 0.3, 0.3, 0x86807c, o, 12, 0.24)
            disc(k, 'paint', c, f - 0.015 * o, 0.3, 0.24, 0x5b5350, o, 12)
        for c in (-9.45, 0.0, 9.45):                                  # (the skirts over the bogies)
            a, b = sorted((o * 1.13, o * 1.2))
            k.box('paint', c - 1.75, c + 1.75, a, b, 0.2, 0.36, dim(GREEN, 0.8), 't')
    for c in (-9.45, 0.0, 9.45):
        k.box('paint', c - 1.35, c + 1.35, -0.45, 0.45, 0.1, 0.4, DARK, 't')
    # the nose's lamps and the tail's, the driver's wiper, the sign over his window
    for w, lampc in ((1, 0xf6f1e2), (-1, 0xb8353a)):
        x = w * 13.8
        for v in (-0.62, 0.62):
            q = x - w * 0.2
            k.face('lamp' if w > 0 else 'paint', [(q + 0.012 * w, v - 0.14, 0.74), (q + 0.012 * w, v + 0.14, 0.74), (q + 0.0 * w, v + 0.14, 0.9), (q + 0.0 * w, v - 0.14, 0.9)], lampc, (w, 0, 0), lit=True)
        k.face('lamp', [(x - w * 0.73, -0.5, 2.68), (x - w * 0.73, 0.5, 2.68), (x - w * 0.83, 0.5, 2.88), (x - w * 0.83, -0.5, 2.88)], 0xd9a24a, (w, 0, 0.3), lit=True)
        k.tube('paint', [(x - w * 0.12, -0.15 * w, 1.5), (x - w * 0.42, 0.32 * w, 2.2)], 0.012, 0x17161c, 3)
        k.box('paint', *sorted((x - w * 0.5, x - w * 0.02)), -0.5, 0.5, 0.18, 0.34, DARK, '')
        for o in (-1, 1):                                             # (its mirrors)
            k.box('paint', *sorted((x - w * 1.15, x - w * 1.0)), *sorted((o * 1.24, o * 1.4)), 2.2, 2.5, INK, '')
    # its roof: boxes for the air and the current, the bow
    for a, b, y in ((-12.0, -9.6, 3.52), (-9.2, -6.2, 3.46), (-3.6, -1.4, 3.5), (0.6, 3.6, 3.46), (6.2, 9.0, 3.46), (9.4, 12.0, 3.52)):
        k.box('paint', a, b, -0.86, 0.86, 3.05, y, 0xbfbdc1, 'b')
        for s in range(3):
            u = a + (b - a) * (s + 0.5) / 3
            k.box('paint', u - 0.02, u + 0.02, -0.78, 0.78, y, y + 0.025, 0x85848b, 'b')
    for v in (-0.35, 0.35):
        k.tube('paint', [(-0.9, v, 3.25), (0.55, v * 0.8, 4.35), (-0.6, v * 0.7, 5.42)], 0.022, 0x6d6c73, 5)
    k.box('paint', -0.72, -0.5, -0.75, 0.75, 5.4, 5.46, INK, '')
    k.box('paint', -1.2, 0.2, -0.5, 0.5, 3.15, 3.32, 0x6d6c73, 'b')
    k.shade(1.0, 24, 0.7)
    return k


def bench():
    """A platform's bench: slats on two frames, a back between its two sides."""
    k = Kit(0.0, 232)
    for u in (-0.85, 0.85):
        k.box('paint', u - 0.03, u + 0.03, -0.42, 0.42, 0.0, 0.42, DARK, 'b')
        k.box('paint', u - 0.03, u + 0.03, -0.04, 0.04, 0.42, 0.9, DARK, 'b')
    for v in (-0.36, -0.24, -0.12, 0.12, 0.24, 0.36):
        k.box('wood', -1.05, 1.05, v - 0.05, v + 0.05, 0.42, 0.46, 0xa9825c, '')
    for y in (0.6, 0.74, 0.88):
        k.box('wood', -1.05, 1.05, -0.035, 0.035, y - 0.05, y + 0.05, 0xa9825c, '')
    k.shade(0.5, 24, 0.7)
    return k


def timetable():
    """The blue framed boards with the timetables, two beside one another, lit a little."""
    k = Kit(0.0, 233)
    B = 0x33538f
    for u in (-1.3, 0.0, 1.3):
        k.box('paint', u - 0.045, u + 0.045, -0.045, 0.045, 0.0, 2.3, B, 'b')
    k.box('paint', -1.4, 1.4, -0.1, 0.1, 2.3, 2.42, B, '')
    for a in (-1.25, 0.05):
        k.box('paint', a, a + 1.2, -0.05, 0.05, 0.72, 2.18, B, '')
        for o in (-1, 1):
            face = lambda u0, u1, y0, y1, col, out, lit=False, part='paint': k.face(part, [(u0, o * out, y0), (u1, o * out, y0), (u1, o * out, y1), (u0, o * out, y1)], col, (0, o, 0), lit=lit)
            face(a + 0.06, a + 1.14, 0.78, 2.12, 0xe9e6dc, 0.054, True)
            for i in range(3):                                       # (columns of print, a map)
                u = a + 0.12 + 0.34 * i
                for j in range(7):
                    if i < 2 or a > 0:
                        face(u, u + 0.27 - 0.05 * ((i + j) % 3), 0.9 + 0.16 * j, 0.96 + 0.16 * j, 0x8d8f99, 0.057, True)
            if a < 0:
                face(a + 0.8, a + 1.08, 0.9, 1.9, 0xb9cfd0, 0.057, True)
    k.shade(0.5, 24, 0.75)
    return k


def clock():
    """A post with a clock on both sides and the platform's blue sign under it."""
    k = Kit(0.0, 234)
    k.tube('paint', [(0, 0, 0.0), (0, 0, 3.9)], 0.06, DARK, 8)
    k.box('paint', -0.05, 0.05, -0.62, 0.62, 3.62, 3.7, DARK, '')
    k.box('paint', -0.05, 0.05, -0.75, 0.75, 2.75, 3.3, 0x33538f, '')
    for o in (-1, 1):
        k.face('lamp', [(o * 0.056, -0.62, 2.92), (o * 0.056, 0.2, 2.92), (o * 0.056, 0.2, 3.14), (o * 0.056, -0.62, 3.14)], 0xe8ecf2, (o, 0, 0), lit=True)
        k.face('lamp', [(o * 0.056, 0.34, 2.86), (o * 0.056, 0.66, 2.86), (o * 0.056, 0.66, 3.2), (o * 0.056, 0.34, 3.2)], 0xf3f4f6, (o, 0, 0), lit=True)
        n = 16
        ring = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
        for i in range(n):
            a, b = ring[i], ring[(i + 1) % n]
            k.face('paint', [(0, a[0] * 0.4, 4.25 + a[1] * 0.4), (0, b[0] * 0.4, 4.25 + b[1] * 0.4), (o * 0.09, b[0] * 0.4, 4.25 + b[1] * 0.4), (o * 0.09, a[0] * 0.4, 4.25 + a[1] * 0.4)], DARK, (0, a[0] + b[0], a[1] + b[1]))
            if 0 < i < n - 1:
                k.face('lamp', [(o * 0.09, ring[0][0] * 0.4, 4.25 + ring[0][1] * 0.4), (o * 0.09, a[0] * 0.4, 4.25 + a[1] * 0.4), (o * 0.09, b[0] * 0.4, 4.25 + b[1] * 0.4)], 0xfbf4e2, (o, 0, 0), lit=True)
        for v, y, w in ((0.0, 0.3, 0.022), (0.2, 0.12, 0.03)):        # (its hands: some minutes past ten)
            q = math.hypot(v, y)
            c = (y / q * w, -v / q * w)
            k.face('lamp', [(o * 0.094, -c[0], 4.25 - c[1]), (o * 0.094, c[0], 4.25 + c[1]), (o * 0.094, v + c[0], 4.25 + y + c[1]), (o * 0.094, v - c[0], 4.25 + y - c[1])], INK, (o, 0, 0), lit=True)
    k.shade(0.5, 24, 0.8)
    return k


def lamp():
    """A platform's lamp: a slim mast with a flat head to each side."""
    k = Kit(0.0, 235)
    k.tube('paint', [(0, 0, 0.0), (0, 0, 1.2)], 0.075, 0x6c7274, 8)
    k.tube('paint', [(0, 0, 1.2), (0, 0, 5.6)], 0.05, 0x83898b, 8)
    k.box('paint', -0.035, 0.035, -0.75, 0.75, 5.52, 5.6, 0x83898b, '')
    for o in (-1, 1):
        a, b = sorted((o * 0.42, o * 1.02))
        k.box('paint', -0.14, 0.14, a, b, 5.5, 5.62, 0x5c6163, 'b')
        k.face('lamp', [(-0.11, a + 0.04, 5.498), (0.11, a + 0.04, 5.498), (0.11, b - 0.04, 5.498), (-0.11, b - 0.04, 5.498)], 0xffe7bd, (0, 0, -1), lit=True)
    k.shade(0.5, 24, 0.8)
    return k


def buffer():
    """A buffer stop, yellow: two raked frames on the rails, the beam with its two buffers towards the train that comes from - u."""
    k = Kit(0.0, 236)
    Y, YD = 0xe9b93c, 0xc39a34
    for v in (-0.76, 0.76):
        k.tube('paint', [(-0.1, v, 0.02), (-0.1, v, 1.18)], 0.075, Y, 6)
        k.tube('paint', [(1.5, v, 0.02), (-0.05, v, 1.08)], 0.07, Y, 6)
        k.box('paint', -0.35, 1.7, v - 0.06, v + 0.06, -0.02, 0.1, YD, 'b')
    k.box('paint', -0.24, 0.0, -1.25, 1.25, 0.86, 1.2, Y, '')
    k.box('paint', 0.62, 0.74, -0.8, 0.8, 0.5, 0.62, YD, '')
    for v in (-0.88, 0.88):
        k.tube('paint', [(-0.24, v, 1.03), (-0.55, v, 1.03)], 0.09, DARK, 8)
        k.box('paint', -0.62, -0.55, v - 0.2, v + 0.2, 0.86, 1.2, DARK, '')
    k.face('paint', [(-0.246, -0.3, 0.9), (-0.246, 0.3, 0.9), (-0.246, 0.3, 1.16), (-0.246, -0.3, 1.16)], 0xb8353a, (-1, 0, 0))
    k.face('paint', [(-0.25, -0.24, 0.98), (-0.25, 0.24, 0.98), (-0.25, 0.24, 1.08), (-0.25, -0.24, 1.08)], 0xf1efe8, (-1, 0, 0))
    k.shade(0.6, 24, 0.75)
    return k


if __name__ == '__main__':
    import parts
    parts.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'data', 'hel', 'bake')
    parts.write('rolling', dict(tram=tram(), tramfar=tram(False), endcar=T.endcar(), middlecar=T.middlecar(), endcarfar=T.afar(20.2, T.far_car(20.2, True)), middlecarfar=T.afar(17.2, T.far_car(17.2, False)),
                                bench=bench(), timetable=timetable(), clock=clock(), lamp=lamp(), buffer=buffer()))
