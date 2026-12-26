"""Riga's trams and trains that drive and its boats that sail (src/world/lines.js, src/world/riga/lines.js), the trams and trains by the section, with the parts told apart that are lit.

    /tmp/bv/bin/python tools/riga/blender/lines.py         (some seconds; writes public/data/riga/bake/lines.bin)

  thead ttail tmid  the low floor tram: its nose with its joint at u 0, its other end (stands turned round), its middle with both joints (+-5.2)
  tatra             the old four axle tram, two of them a set. Both trams are trams.py's, which paints them too (trams.webp: run it after a change there)
  vend vmid         the electric trains of 2023; eend emid the older ones: trains.py's, painted as the trams are (trains.webp: run it after a change there)
  launch            the canal's open wooden boat, its roof low enough for every bridge there (1.8 m at the lowest), a string of lanterns under its edge
  cruiser           the river's white boat with its saloon lit and strings of lights over the open deck; motor a motorboat. y 0 the water, u 0 amidships
each with a form for afar: its name and `far`; a tram and a train with one between, its name and `mid`. The parts: paint, lacquer that mirrors; matt, what does not (wood,
steel, rubber); glass, a window whose lit room the program draws behind it; screen, the driver's; lamp, white in front and red behind by the copy's own word, a
boat's amber; red, always red, on a boat red to port and green to starboard; sign, dark glass on which the program writes the line's number; folds, a joint's
bellows, and truck, truckmatt, an old tram's bogies, which the program turns as the tram bends. Every corner says where it lies in the game's one picture, the
trams' with the trains' under it (src/world/riga/lines.js lays them so); what is not painted there lies on a white dot of it, or on one of clear glass.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import river as B  # noqa: E402
import trams as T  # noqa: E402
import trains as V  # noqa: E402
import parts  # noqa: E402

AMBER, INK = 0xffc46a, 0x2b3340


def string(t, a, b, sag, n, fine, r=0.055, wire=True):
    """Lanterns on a wire from a to b (u, v, y), hung through by `sag`: round ones near by, a spark each from afar."""
    q = lambda e: tuple(a[i] + (b[i] - a[i]) * e - (4 * sag * e * (1 - e) if i == 2 else 0) for i in range(3))
    if fine and wire: t.tube('paint', [q(i / 8) for i in range(9)], 0.012, 0x4a4038, 3)
    for i in range(n):
        u, v, y = q((i + 0.5) / n)
        if fine: t.lathe('lamp', u, v, [(0.0, y - 0.17), (r, y - 0.13), (r, y - 0.06), (0.0, y - 0.02)], AMBER, 6)
        else:
            for o in ((0, 1), (0, -1)): t.face('lamp', [(u - r, v + o[1] * 0.01, y - 0.17), (u + r, v + o[1] * 0.01, y - 0.17), (u + r, v + o[1] * 0.01, y - 0.02), (u - r, v + o[1] * 0.01, y - 0.02)], AMBER, (0, o[1], 0), lit=True)


def sides(t, u, v, y, s=0.07):
    """The lights a boat shows to its sides, red to port and green to starboard, told apart by the program."""
    for g in (-1, 1): t.box('red', u - s, u + s, *sorted((g * v, g * (v + 0.05))), y, y + 2 * s, 0xffffff, '', lit=True)


def launch(fine):
    k, f, t = B.pair()
    L, W, wood, top = 9.6, 2.5, 0x7c5440, 1.68
    B.hull(t, L, W, 0.78, wood, [(0.2, 0x3b2c28), (0.86, wood), (0.99, 0xd9c49a)], bow=0.36, rake=0.7, sheer=0.4, deck=0xb98a5e, n=8 if fine else 3)
    h, a, b = W * 0.42, -L * 0.4, L * 0.17
    for g in (-1, 1): t.box('wood', a, b, *sorted((g * h, g * (h - 0.09))), 0.7, 0.98, wood, 'b')
    for g in (-1, 1): t.face('paint', [(a - 0.1, g * (h + 0.1), top - 0.1), (b + 0.12, g * (h + 0.1), top - 0.1), (b + 0.12, 0, top), (a - 0.1, 0, top)], 0xefe9dc, (0, 0, 1))
    t.face('paint', [(a - 0.1, -h - 0.1, top - 0.12), (b + 0.12, -h - 0.1, top - 0.12), (b + 0.12, h + 0.1, top - 0.12), (a - 0.1, h + 0.1, top - 0.12)], 0xcfc0a4, (0, 0, -1))
    if fine:
        for g in (-1, 1): f.box('wood', a - 0.1, b + 0.12, *sorted((g * (h + 0.1), g * (h + 0.06))), top - 0.17, top - 0.09, 0x9a6a4c, '')
        for i in range(6):
            u = a + 0.08 + (b - a - 0.16) * i / 5
            for g in (-1, 1): f.bar('wood', (u, g * (h - 0.05), 0.96), (u, g * (h - 0.05), top - 0.1), 0.05, 0.05, wood, 'az')
            if i < 5: f.box('wood', u + 0.2, u + 0.62, -h + 0.25, h - 0.25, 0.56, 0.62, 0xb98a5e, ''); f.box('wood', u + 0.12, u + 0.2, -h + 0.25, h - 0.25, 0.62, 1.0, 0x9a6a4c, '')
        f.face('paint', [(b, -h, 0.98), (b, h, 0.98), (b - 0.2, h * 0.96, top - 0.12), (b - 0.2, -h * 0.96, top - 0.12)], 0x343b42, (1, 0, 0.2))
        f.lathe('paint', L * 0.1, 0.0, [(0.0, 1.02), (0.17, 1.04), (0.17, 1.09), (0.0, 1.11)], 0x4a3a34, 8)
        B.rings(t, L * 0.7, h + 0.02, 0.86, 1)
        f.lathe('paint', L * 0.4, 0.0, [(0.045, 0.95), (0.045, 1.3), (0.0, 1.3)], 0x4a3a34, 5); f.lathe('lamp', L * 0.4, 0.0, [(0.0, 1.3), (0.07, 1.33), (0.07, 1.45), (0.0, 1.5)], AMBER, 6)
        k.shade(1.0, 16, 0.5, others=[f])
    for g in (-1, 1): string(f, (a - 0.05, g * (h + 0.13), top - 0.07), (b + 0.08, g * (h + 0.13), top - 0.07), 0.0, 10 if fine else 6, fine, 0.05 if fine else 0.07, False)
    string(f, (a - 0.12, -h, top - 0.07), (a - 0.12, h, top - 0.07), 0.0, 4 if fine else 2, fine, 0.05, False)
    sides(f, L * 0.3, W * 0.4, 0.82)
    return B.together(k, f)


def cruiser(fine):
    k, f, t = B.pair()
    L, W, stripe = 37.0, 6.4, 0x4f86b4
    B.hull(t, L, W, 1.55, B.WHITE, [(0.16, 0x7a3a34), (0.62, B.WHITE), (0.8, stripe)], bow=0.24, rake=1.4, sheer=0.75, deck=0xa88f74, n=9 if fine else 4)
    B.house(t, -L * 0.44, L * 0.24, W * 0.86, 1.5, 3.85, B.WHITE, front=0.6, win=(2.05, 3.5), w=None, gap=1.7, nose=1.0, over=0.25)
    m = len(k.f); n = len(f.f)
    B.house(t, L * 0.08, L * 0.19, W * 0.46, 3.95, 6.1, B.WHITE, front=0.6, back=0.2, win=(4.9, 5.75), w=None, gap=0.9)
    for fc in k.f[m:] + f.f[n:]:                             # (the wheelhouse is dark at night)
        if fc.part == 'glass': fc.part = 'paint'; fc.c = [tuple(c * 0.55 for c in q) for q in fc.c]
    h = W * 0.43; a, b = -L * 0.42, -L * 0.1
    B.rail(t, [(L * 0.07, -h), (-L * 0.44, -h), (-L * 0.44, h), (L * 0.07, h)], 3.95, 1.0, col=0xe4e6e8)
    for i in range(int(L * 0.44 / 1.5)):
        u = -L * 0.41 + 1.5 * i
        for g in (-1, 1): f.box('wood', u - 0.22, u + 0.22, *sorted((g * 0.4, g * (h - 0.35))), 4.3, 4.38, 0x46759c, ''); f.box('wood', u - 0.27, u - 0.2, *sorted((g * 0.4, g * (h - 0.35))), 4.38, 4.86, 0x46759c, '')
    t.box('paint', a, b, -h, h, 6.15, 6.25, 0xe9e6de, '')
    for i in range(4):
        for g in (-1, 1): f.bar('metal', (a + (b - a) * i / 3, g * (h - 0.1), 3.95), (a + (b - a) * i / 3, g * (h - 0.1), 6.15), 0.06, 0.06, 0xdfe2e4, 'az')
    t.tube('metal', [(L * 0.12, 0, 6.1), (L * 0.1, 0, 8.8)], 0.05, 0xd8dadb, 5)
    B.rings(t, L, W * 0.43 + 0.06, 2.0, 3)
    if fine: k.shade(1.6, 16, 0.5, others=[f])
    else: f.f = []
    # strings of lights from the mast to the awning, to the bow and round the awning's edge
    mast = (L * 0.1, 0.0, 8.7)
    for g in (-1, 1): string(f, mast, (b, g * h, 6.35), 0.35, 11 if fine else 6, fine, 0.07 if fine else 0.11)
    string(f, mast, (L * 0.5, 0.0, 2.7), 0.6, 18 if fine else 8, fine, 0.07 if fine else 0.11)
    for g in (-1, 1): string(f, (a, g * (h + 0.05), 6.2), (b, g * (h + 0.05), 6.2), 0.0, 14 if fine else 7, fine, 0.06 if fine else 0.1, False)
    string(f, (a - 0.05, -h, 6.2), (a - 0.05, h, 6.2), 0.0, 6 if fine else 3, fine, 0.06 if fine else 0.1, False)
    sides(f, L * 0.17, W * 0.24, 5.0, 0.1)
    return B.together(k, f)


def motor(fine):
    k = B.motorboat(fine)
    for fc in k.f:
        if fc.part == 'glass': fc.part = 'paint'
    t = B.Turn(k, (0, 0), 0.0, k)
    sides(t, 2.2, 0.86, 1.0, 0.06)
    t.bar('metal', (-0.3, 0, 2.1), (-0.45, 0, 2.75), 0.04, 0.04, 0xd8dadb); t.lathe('lamp', -0.45, 0.0, [(0.0, 2.74), (0.06, 2.77), (0.06, 2.87), (0.0, 2.9)], AMBER, 6)
    return k


def told(k):
    """What of a boat is no lacquer: its wood."""
    for fc in k.f:
        if fc.part == 'wood': fc.part = 'matt'
        elif fc.part == 'metal': fc.part = 'paint'
    return k


def sheet(k, spot, top, tall):
    """The whole kit's places in the game's picture: `spot` its white and its clear dot, its own part of it from `top` down, `tall` dots high."""
    T.plainuv(k, spot); k.atlas = True
    for f in k.f: f.uv = [(u, (top + v * tall) / (T.SIZE + V.TALL)) for u, v in f.uv]
    return k


def main():
    parts.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'data', 'riga', 'bake')
    kits = {}
    T.Chart.wide = T.Chart.tall = T.SIZE
    for fine, q in ((2, ''), (1, 'mid'), (0, 'far')):
        kits['thead' + q] = T.lowhead(fine)
        kits['ttail' + q] = T.mirrored(T.lowhead(fine))
        kits['tmid' + q] = T.lowmid(fine)
        kits['tatra' + q] = T.tatra(fine)
    for q in ('', 'far'):
        kits['launch' + q] = told(launch(not q))
        kits['cruiser' + q] = told(cruiser(not q))
        kits['motor' + q] = told(motor(not q))
    for k in kits.values(): sheet(k, T.SPOT, 0, T.SIZE)
    for fine, q in ((2, ''), (1, 'mid'), (0, 'far')):
        for name in ('vend', 'vmid', 'eend', 'emid'): kits[name + q] = sheet(getattr(V, name)(fine), V.SPOT, T.SIZE, V.TALL)
    for name, k in kits.items():
        print(name, sum(len(f.p) - 2 for f in k.f), sorted({f.part for f in k.f}))
    parts.write('lines', kits)


if __name__ == '__main__':
    main()
