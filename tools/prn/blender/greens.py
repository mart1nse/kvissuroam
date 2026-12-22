"""Pärnu's green, modelled leaf by leaf in Blender and rendered into the one picture the game draws it with (Martin,
22 Dec 2026: "greenery aswell, make it rich. use blender in all steps"): the beach's lyme grass, dog roses and sea
buckthorn, the coastal meadow's reeds, what grows in the gardens of the wooden houses, hedges' shoots, a vine up a wall.

  greens.webp  1024 wide, five rows of cells of 256 (CELLS below), its smaller copies under it (tools/fin/blender/plants.py
               `save`: a copy keeps as much of each leaf as the first)

A cell is a plant from the side, its foot at the bottom, or (the sprigs) the end of a bough, a bush being a dozen of
them in the game. Flowers are painted KEY, a magenta no leaf has: the game gives each copy its flowers' colour there
(src/world/prn/greens.js), so one phlox is white, rose or violet.

  /tmp/work/bv/bin/python tools/prn/blender/greens.py [--samples 64] [--only 12,13] [--sheet out.png]

Everything is made here from numbers: no photograph, no scan, no bought model.
"""
import argparse, math, os, sys, tempfile
import numpy as np
import bpy                                                                # noqa: F401  (mathutils comes with it)
from mathutils import Vector
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools/fin/blender'))
import plants as F                                                        # noqa: E402
from plants import Plant, hsl, blade, edge                                # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--samples', type=int, default=64)
ap.add_argument('--out', default=os.path.join(ROOT, 'public/data/prn/bake'))
ap.add_argument('--only', default='')
ap.add_argument('--sheet', default='')
A = ap.parse_args(); F.A.samples = A.samples
UP = Vector((0, 0, 1))
key = lambda r, a=0.62, b=0.34: (a + b * r.random(), 0.02, a + b * r.random())
rnd = lambda r: Vector((r.random() - 0.5, r.random() - 0.5, r.random() - 0.5))
way = lambda a, z=0.0: Vector((math.cos(a), math.sin(a), z))


def flower(P, o, f, R, n=5, w=0.9, cup=0.25, heart=None, col=None):
    """n petals round o, facing f"""
    r = P.r; f = f.normalized(); s = f.cross(Vector((0.13, 0.3, 1))).normalized(); u = s.cross(f); a0 = r.random() * 6.28
    for m in range(n):
        a = a0 + m * 6.2832 / n; d = s * math.cos(a) + u * math.sin(a)
        P.leaf(o, d + f * cup, f, R, R * w, col or key(r), belly=0.62)
    if heart: P.ball(o + f * R * 0.12, R * 0.2, heart)


def stem(P, o, a, lean, H, r0, r1, col, wob=0.02, n=10, sides=4):
    r = P.r; w = r.random() * 6.28
    at = lambda t: o + way(a) * (lean * H * t * t + wob * math.sin(4 * t + w) * t) + UP * (H * t)
    P.stalk([at(j / n) for j in range(n + 1)], r0, r1, col, sides)
    return at


def lyme(seed):
    """Lyme grass, vareskaer: stiff blue-green blades of a hand's width of light, a few straw ears standing over them."""
    P = Plant(seed); r = P.r
    for k in range(150):
        x = edge(r, 0.42); o = Vector((x, 0.2 * (r.random() - 0.5), -0.01)); dry = r.random() < 0.16; L = 0.42 + 0.5 * r.random()
        c0 = hsl(48, 0.28, 0.42) if dry else hsl(128, 0.12, 0.3); c1 = hsl(46, 0.34, 0.62) if dry else hsl(118 + 40 * r.random(), 0.13 + 0.08 * r.random(), 0.5 + 0.12 * r.random())
        blade(P, o, (0 if x > 0 else math.pi) + (r.random() - 0.5) * 3.6, 0.05 + 0.34 * r.random() + 0.3 * abs(x), L, 0.014 + 0.008 * r.random(), c0, c1, 0.3 + 1.1 * r.random())
    for k in range(9):
        x = edge(r, 0.36); H = 0.78 + 0.3 * r.random(); at = stem(P, Vector((x, 0.1 * (r.random() - 0.5), 0)), r.random() * 6.28, 0.12 * r.random(), H, 0.004, 0.003, hsl(50, 0.3, 0.58))
        for j in range(44):
            t = 0.8 + 0.2 * j / 44; b = j * 2.4; P.leaf(at(t), way(b, 1.7), way(b, 0.2), 0.034, 0.011, hsl(42 + 8 * r.random(), 0.36, 0.6 + 0.12 * r.random()))
    return P


def reeds(seed):
    """Common reed, pilliroog, 2.3 m: a close stand of canes, long leaves all blown to one side, brown-violet plumes."""
    P = Plant(seed); r = P.r
    for k in range(44):
        x = edge(r, 0.7); out = abs(x) / 0.7; H = (1.45 + 0.8 * r.random()) * (1 - 0.5 * out ** 2.4); young = r.random() < 0.7      # (lower towards its sides: a stand's edge, not a sheaf's)
        at = stem(P, Vector((x, 0.3 * (r.random() - 0.5), 0)), (0 if x > 0 else math.pi) + (r.random() - 0.5) * 3, 0.05 * r.random() + 0.08 * out, H, 0.006, 0.003, hsl(62, 0.28, 0.42) if young else hsl(44, 0.34, 0.6), 0.03)
        for j in range(11):
            t = 0.12 + 0.76 * j / 11 + 0.03 * r.random(); a = (0 if r.random() < 0.72 else math.pi) + (r.random() - 0.5) * 1.3; c = hsl(76 + 22 * r.random(), 0.3 + 0.1 * r.random(), 0.34 + 0.14 * r.random()) if young or r.random() < 0.3 else hsl(46, 0.36, 0.56 + 0.08 * r.random())
            blade(P, at(t), a, 0.5 + 0.35 * r.random(), 0.3 + 0.2 * r.random(), 0.022 + 0.007 * r.random(), c, c, 0.5 + 0.8 * r.random())
        if r.random() < 0.72:
            tip = at(1.0)
            for j in range(70):
                t = r.random(); q = tip + UP * (-0.04 + 0.24 * t) + Vector((0.05 * t, 0, 0)); b = r.random() * 6.28; l = (0.1 * (1 - t) + 0.02) * (0.6 + 0.6 * r.random())
                P.leaf(q, Vector((math.cos(b) + 0.7, math.sin(b), 0.5)), Vector((r.random() - 0.5, -1, 0.2)), l, 0.012, hsl(8 + 22 * r.random(), 0.2, 0.38 + 0.2 * r.random()), bend=0.5)
    return P


def bulrush(seed):
    """Reedmace, hundinui: flat upright leaves and the brown clubs."""
    P = Plant(seed); r = P.r
    for k in range(64):
        x = edge(r, 0.42); c = hsl(82 + 24 * r.random(), 0.3, 0.36 + 0.14 * r.random())
        blade(P, Vector((x, 0.2 * (r.random() - 0.5), 0)), r.random() * 6.28, 0.02 + 0.16 * r.random(), 1.0 + 0.75 * r.random(), 0.018 + 0.007 * r.random(), hsl(84, 0.3, 0.28), c, 0.1 + 0.5 * r.random())
    for k in range(9):
        x = edge(r, 0.34); H = 1.35 + 0.4 * r.random(); at = stem(P, Vector((x, 0.12 * (r.random() - 0.5), 0)), r.random() * 6.28, 0.05 * r.random(), H, 0.006, 0.004, hsl(74, 0.3, 0.42), 0.01)
        q = at(0.86); P.stalk([q + UP * (0.16 * j / 6) for j in range(7)], 0.0125, 0.0125, hsl(20, 0.42, 0.24 + 0.05 * r.random()), 8); P.ball(q + UP * 0.16, 0.0125, hsl(20, 0.4, 0.26)); P.stalk([q + UP * 0.17, q + UP * 0.3], 0.004, 0.002, hsl(44, 0.4, 0.6), 4)
    return P


def goldenrod(seed):
    """Goldenrod, kuldvits, on a plot nobody mows: leafy stems of every height, the outer ones lower and leaning out, yellow
    plumes that arch over, and the grass they stand in. (Its first form, stems of one height from one spot, read as a pot.)"""
    P = F.sward(seed, 0.35, 4); r = P.r
    for k in range(30):
        x = edge(r, 0.44); o = Vector((x, 0.26 * (r.random() - 0.5), 0)); out = abs(x) / 0.44
        a = (0 if x > 0 else math.pi) + (r.random() - 0.5) * 2.2; H = (0.62 + 0.42 * r.random()) * (1 - 0.42 * out * out)
        at = stem(P, o, a, 0.05 + 0.16 * r.random() + 0.14 * out, H, 0.004, 0.002, hsl(60, 0.3, 0.42), 0.03)
        for j in range(44):
            t = 0.16 + 0.62 * (j / 44) ** 0.8; b = j * 2.4 + r.random(); old = r.random() < 0.4 * (1 - t)
            P.leaf(at(t), way(b, 0.7 * r.random()), UP + Vector((0, -0.9, 0)) + rnd(r) * 0.9, 0.1 * (1.1 - 0.5 * t), 0.018, hsl(56 + 16 * r.random(), 0.34, 0.46) if old else hsl(82 + 16 * r.random(), 0.32, 0.38 + 0.13 * r.random()), bend=0.5 + 0.7 * r.random())
        for j in range(16):
            t = 0.74 + 0.26 * j / 16; b = j * 2.4; L = 0.17 * (1.02 - t) / 0.26 + 0.03; d = way(b, 0.55).normalized()
            for m in range(26):
                s = r.random(); q = at(t) + d * (L * s) - UP * (0.35 * L * s * s); P.leaf(q, UP + rnd(r) * 1.3, Vector((r.random() - 0.5, -1, 0.4)), 0.017, 0.012, hsl(45 + 8 * r.random(), 0.82, 0.5 + 0.14 * r.random()))
    return P


def meadow(seed):
    """A strip of flowering verge, 1.2 m: grass, yarrow's white plates, ox-eye daisies, knapweed in KEY."""
    P = F.sward(seed, 0.2, 8); r = P.r
    for k in range(34):
        x = edge(r, 0.52); H = 0.24 + 0.3 * r.random(); at = stem(P, Vector((x, 0.16 * (r.random() - 0.5), 0)), r.random() * 6.28, 0.14 * r.random(), H, 0.003, 0.0022, hsl(84, 0.3, 0.38)); t = at(1.0); kind = r.random()
        for j in range(12): b = j * 2.4; P.leaf(at(0.1 + 0.6 * j / 12), way(b, 0.6), UP, 0.05, 0.01, hsl(90, 0.32, 0.36 + 0.1 * r.random()), bend=0.3)
        if kind < 0.36:
            for m in range(40): a = r.random() * 6.28; q = 0.045 * math.sqrt(r.random()); P.leaf(t + way(a) * q + UP * (0.008 * r.random()), rnd(r) + UP * 0.6, Vector((0, -0.7, 1)), 0.012, 0.012, hsl(50, 0.14, 0.9))
        elif kind < 0.6: flower(P, t, Vector((r.random() - 0.5, -0.8, 0.7)), 0.027, 11, 0.36, 0.05, hsl(46, 0.9, 0.52), hsl(60, 0.1, 0.95))
        else:
            P.ball(t, 0.009, hsl(70, 0.24, 0.3), 1.3)
            for m in range(34): P.leaf(t + UP * 0.006, rnd(r) * 1.4 + UP * 0.8, Vector((0, -1, 0.4)), 0.026, 0.008, key(r))
    return P


def phlox(seed):
    """Garden phlox: straight stems with leaves in pairs and round heads of flowers."""
    P = Plant(seed); r = P.r
    for k in range(17):
        o = Vector((edge(r, 0.26), 0.22 * (r.random() - 0.5), 0)); H = 0.5 + 0.3 * r.random(); at = stem(P, o, math.atan2(0, o.x) + r.random() - 0.5, 0.05 + 0.22 * r.random(), H, 0.004, 0.003, hsl(80, 0.3, 0.38), 0.03)
        for j in range(26):
            b = (j // 2) * 1.571 + (j % 2) * 3.1416 + r.random() * 0.4; t = 0.08 + 0.84 * (j // 2) / 13; P.leaf(at(t), way(b, 0.55 * r.random()), UP + Vector((0, -0.9, 0)) + rnd(r) * 0.8, 0.085 + 0.03 * r.random(), 0.028, hsl(94 + 12 * r.random(), 0.36, 0.3 + 0.12 * r.random()), bend=0.3 + 0.7 * r.random())
        t = at(1.0)
        for m in range(46): d = (rnd(r) * 2 + UP * 0.55).normalized(); flower(P, t + Vector((d.x * 0.075, d.y * 0.075, d.z * 0.055)), d + Vector((0, -0.3, 0)), 0.0165, 5, 0.95)
    return P


def hollyhock(seed):
    """Hollyhocks, tokkroosid, by a wooden wall: spires of two metres with open flowers, buds above, big round leaves below."""
    P = Plant(seed); r = P.r
    for k in range(6):
        o = Vector(((k - 2.5) * 0.12 + 0.05 * (r.random() - 0.5), 0.16 * (r.random() - 0.5), 0)); H = 1.45 + 0.55 * r.random(); at = stem(P, o, r.random() * 6.28, 0.03 + 0.09 * r.random(), H, 0.011, 0.004, hsl(78, 0.26, 0.4), 0.035)
        for j in range(20):
            t = 0.03 + 0.5 * j / 20; b = j * 2.4 + r.random(); L = 0.12 * (1.25 - 1.3 * t); q = at(t) + way(b, 0.5) * L * 0.9; P.stalk([at(t), q], 0.003, 0.002, hsl(80, 0.28, 0.4), 3)
            n = (UP * 0.6 + Vector((0, -0.8, 0)) + way(b) * 0.5 + rnd(r) * 0.9).normalized(); d0 = (way(b, -0.5) - n * way(b, -0.5).dot(n)).normalized(); e0 = n.cross(d0)
            for m in range(5): a = (m - 2) * 0.66; P.leaf(q, d0 * math.cos(a) + e0 * math.sin(a), n, L * (1.05 - 0.08 * abs(m - 2)), L * 0.8, hsl(88 + 14 * r.random(), 0.32, 0.32 + 0.13 * r.random()), belly=0.62, bend=0.25)
        for j in range(26):
            t = 0.32 + 0.66 * j / 26; b = j * 2.4; f = (way(b, 0.12) + Vector((0, -0.55, 0))).normalized(); q = at(t) + way(b) * 0.022
            if t < 0.8: flower(P, q, f, 0.052 * (1.12 - 0.5 * t), 5, 1.15, 0.45, hsl(52, 0.7, 0.7))
            else: P.ball(q, 0.012 * (1.5 - t), hsl(84, 0.3, 0.42), 1.2)
    return P


def dahlia(seed):
    """Dahlias: a leafy bush with full round heads."""
    P = Plant(seed); r = P.r
    for k in range(20):
        o = Vector((edge(r, 0.16), 0.2 * (r.random() - 0.5), 0)); a = 0 if o.x > 0 else math.pi; H = 0.5 + 0.42 * r.random(); at = stem(P, o, a, 0.36 * r.random(), H, 0.006, 0.003, hsl(70, 0.26, 0.36))
        for j in range(24):
            b = j * 2.4 + r.random(); t = 0.08 + 0.8 * j / 24
            for m in range(3): P.leaf(at(t) + way(b, 0.2) * 0.03, way(b + (m - 1) * 0.7, 0.1), UP + Vector((0, -0.5, 0)), 0.1, 0.046, hsl(98 + 14 * r.random(), 0.34, 0.27 + 0.12 * r.random()), bend=0.35)
        if k < 13:
            t = at(1.0); f = Vector((r.random() - 0.5, -0.9, 0.5)).normalized(); s = f.cross(UP).normalized(); u = s.cross(f)
            for m in range(56):
                q = m / 56; an = m * 2.4; d = (s * math.cos(an) + u * math.sin(an)) * (1 - q) + f * (0.15 + q * 0.9); P.leaf(t + f * 0.006 * q, d, f + d * 0.4, 0.05, 0.02, key(r, 0.5 + 0.24 * (1 - q), 0.3), belly=0.6)
    return P


def hosta(seed):
    """Hostas and ferns in a wall's shade: broad ribbed leaves in a low dome."""
    P = Plant(seed); r = P.r
    for k in range(120):
        a = r.random() * 6.28; q = r.random(); L = 0.12 + 0.06 * r.random(); o = Vector((math.cos(a) * 0.05, math.sin(a) * 0.05, 0)); H = 0.12 + 0.24 * (1 - q); R = 0.05 + 0.22 * q
        b = o + way(a) * R + UP * H; P.stalk([o, (o + b) / 2 + UP * 0.03, b], 0.003, 0.002, hsl(84, 0.3, 0.4), 3); pale = r.random() < 0.3
        P.leaf(b, way(a, 0.1 - 0.5 * q), UP + way(a) * 0.6 + Vector((0, -0.5, 0)) + rnd(r) * 0.5, L, L * 0.7, hsl(96 + 18 * r.random(), 0.3, 0.32 + 0.1 * r.random()) if not pale else hsl(82, 0.34, 0.46 + 0.08 * r.random()), belly=0.4, bend=0.5)
    for k in range(5):
        at = stem(P, Vector((0.16 * (r.random() - 0.5), 0, 0.1)), r.random() * 6.28, 0.2 * r.random(), 0.36, 0.003, 0.002, hsl(84, 0.24, 0.46))
        for j in range(12): P.leaf(at(0.6 + 0.4 * j / 12), way(j * 2.4, -0.4), UP, 0.024, 0.012, key(r, 0.72, 0.2))
    return P


def aster(seed):
    """September's asters, and lavender by another colour: a mound all over small flowers."""
    P = Plant(seed); r = P.r
    for k in range(70):
        x = edge(r, 0.24); a = 0 if x > 0 else math.pi; H = 0.28 + 0.24 * r.random() * (1 - abs(x) * 1.6); at = stem(P, Vector((x * 0.6, 0.2 * (r.random() - 0.5), 0)), a + (r.random() - 0.5), 0.45 * r.random(), H, 0.0026, 0.0018, hsl(74, 0.24, 0.36), n=6, sides=3)
        for j in range(30): P.leaf(at(0.03 + 0.88 * j / 30), way(j * 2.4 + r.random(), 0.6), UP + Vector((0, -0.8, 0)) + rnd(r), 0.044, 0.0125, hsl(92 + 14 * r.random(), 0.28, 0.31 + 0.13 * r.random()), bend=0.3)
        for m in range(4): t = at(0.86 + 0.14 * r.random()) + rnd(r) * 0.05; flower(P, t, Vector((r.random() - 0.5, -0.7, 0.9)), 0.0185, 9, 0.42, 0.1, hsl(46, 0.86, 0.55))
    return P


def border(seed):
    """A town border's low row, 0.9 m: marigolds or begonias, more flower than leaf."""
    P = Plant(seed); r = P.r
    for k in range(1500):
        x = edge(r, 0.43); z = 0.2 * r.random() ** 0.8 * (1 - 0.4 * abs(x)); P.leaf(Vector((x, 0.14 * (r.random() - 0.5), z)), way(r.random() * 6.28, 0.3), UP + Vector((0, -0.6, 0)), 0.036, 0.017, hsl(98 + 16 * r.random(), 0.36, 0.26 + 0.14 * r.random()), bend=0.2)
    for k in range(76):
        x = edge(r, 0.42); z = (0.13 + 0.13 * r.random()) * (1 - 0.3 * abs(x)); o = Vector((x, -0.08 - 0.03 * r.random(), z)); f = Vector((r.random() - 0.5, -0.9, 0.8))
        flower(P, o, f, 0.027, 8, 0.6, 0.2); flower(P, o + f * 0.006, f, 0.017, 6, 0.7, 0.5)
    return P


def plume(seed):
    """Tall garden grass, siidpööris: a fountain of narrow leaves and silver-rose plumes."""
    P = Plant(seed); r = P.r
    for k in range(170):
        a = r.random() * 6.28; L = 0.8 + 0.7 * r.random(); c = hsl(76 + 20 * r.random(), 0.28, 0.42 + 0.14 * r.random()) if r.random() < 0.84 else hsl(44, 0.36, 0.62)
        blade(P, way(a) * 0.09 * r.random(), a, 0.04 + 0.24 * r.random(), L, 0.011 + 0.004 * r.random(), hsl(78, 0.28, 0.3), c, 0.6 + 1.5 * r.random())
    for k in range(20):
        a = r.random() * 6.28; at = stem(P, way(a) * 0.05, a, 0.22 * r.random(), 1.25 + 0.4 * r.random(), 0.004, 0.002, hsl(46, 0.3, 0.56))
        for j in range(60): q = r.random(); P.leaf(at(0.84 + 0.16 * q), way(a, 1.1) + rnd(r) * 1.5, Vector((r.random() - 0.5, -1, 0)), 0.09 * (1.1 - 0.6 * q), 0.009, hsl(14 + 24 * r.random(), 0.2, 0.68 + 0.12 * r.random()), bend=0.5)
    return P


def bough(P, L=0.52, n=9, spread=0.62, rad=0.0055, col=None, lean=0.1):
    """A bough's end: a stem from the cell's foot, side shoots in turn; gives the shoots as (at, length)"""
    r = P.r; col = col or hsl(26, 0.2, 0.36); main = stem(P, Vector((0, 0, 0)), r.random() * 6.28, lean, L, rad, rad * 0.4, col); out = [(main, L, 0.25)]
    for k in range(n):
        t = 0.14 + 0.78 * k / n; s = 1 if k % 2 else -1; d = Vector((s * (0.85 + 0.3 * r.random()), 0.8 * (r.random() - 0.62), 0.65 + 0.5 * t)).normalized(); l = L * spread * (1.02 - 0.55 * t) * (0.85 + 0.3 * r.random()); o = main(t)
        at = (lambda o, d, l: lambda q: o + d * (l * q) + UP * (0.1 * l * q * q))(o, d, l); P.stalk([at(j / 5) for j in range(6)], rad * 0.55, rad * 0.25, col, 3); out.append((at, l, 0.0))
    return out


def dress(P, shoots, step, leafat, pack=2):
    r = P.r
    for at, l, t0 in shoots:
        n = max(2, int(l / step))
        for j in range(n):
            t = t0 + (1 - t0) * (j + 0.5) / n
            for m in range(pack): leafat(at(t), (at(min(1, t + 0.05)) - at(t - 0.05)).normalized(), t, j * 2.4 + m * 6.283 / pack)


def rugosa(seed):
    """Dog rose, kurdlehine kibuvits, all along Pärnu's beach: deep green ribbed leaflets, open flowers, orange-red hips."""
    P = Plant(seed); r = P.r; S = bough(P, 0.5, 11)
    def leaf(p, d, t, a):
        b = (way(a, 0.3) + Vector((0, -0.35, 0))).normalized()
        for m in range(4):
            q = p + b * (0.018 + 0.021 * m); side = b.cross(UP).normalized(); g = hsl(94 + 16 * r.random(), 0.42, 0.24 + 0.13 * r.random())
            for s in ((-1, 1) if m < 3 else (0,)): P.leaf(q, side * s * 0.9 + b * 0.55, UP + Vector((0, -0.8, 0)) + rnd(r) * 0.7, 0.036, 0.024, g, belly=0.5, bend=0.12)
    dress(P, S, 0.05, leaf)
    for k in range(6): at, l, _ = S[1 + (k * 5) % 11]; flower(P, at(0.94) + Vector((0, -0.05, 0.01)), Vector((r.random() - 0.5, -1, 0.5)), 0.041, 5, 1.12, 0.25, hsl(48, 0.85, 0.56))
    for k in range(9): at, l, _ = S[1 + (k * 7) % 11]; P.ball(at(0.5 + 0.4 * r.random()) + Vector((0, -0.06, -0.02)), 0.0125, hsl(8 + 8 * r.random(), 0.82, 0.46), 0.85)
    return P


def hydrangea(seed):
    """Hydrangea: big toothed leaves and round heads of flowers."""
    P = Plant(seed); r = P.r; S = bough(P, 0.4, 7, 0.7)
    dress(P, S, 0.055, lambda p, d, t, a: P.leaf(p, (way(a, 0.25) + Vector((0, -0.4, 0))).normalized(), UP + Vector((0, -0.8, 0)) + rnd(r) * 0.6, 0.105, 0.062, hsl(94 + 14 * r.random(), 0.38, 0.28 + 0.12 * r.random()), belly=0.45, bend=0.25))
    for k in range(5):
        at, l, _ = S[[0, 2, 3, 5, 6][k]]; o = at(1.0) + Vector((0, -0.06, 0.03)); R = 0.074 if k else 0.09
        for m in range(120): d = (rnd(r) * 2 + Vector((0, -0.35, 0.25))).normalized(); flower(P, o + d * R * (0.92 + 0.12 * r.random()), d, 0.0145, 4, 1.05, 0.1)
    return P


def shrub(seed):
    """A garden shrub's bough, lilac or jasmine: smooth oval leaves in pairs."""
    P = Plant(seed); r = P.r; S = bough(P, 0.52, 11)
    dress(P, S, 0.036, lambda p, d, t, a: P.leaf(p, (way(a, 0.25) + d * 0.5 + Vector((0, -0.35, 0))).normalized(), UP + Vector((0, -0.9, 0)) + rnd(r) * 0.8, 0.066 + 0.016 * r.random(), 0.038 + 0.01 * r.random(), hsl(90 + 18 * r.random(), 0.36, 0.28 + 0.15 * r.random()), belly=0.4, bend=0.18))
    return P


def fine(seed):
    """A clipped hedge's or a spirea's shoots: many thin twigs, leaves of two or three centimetres."""
    P = Plant(seed); r = P.r
    for k in range(3):
        S = bough(P, 0.4 + 0.14 * r.random(), 13, 0.66, 0.004, lean=0.5)
        dress(P, S, 0.017, lambda p, d, t, a: P.leaf(p, (way(a, 0.35) + d * 0.7 + Vector((0, -0.3, 0))).normalized(), UP + Vector((0, -0.9, 0)) + rnd(r) * 0.9, 0.03 + 0.008 * r.random(), 0.016, hsl(86 + 22 * r.random(), 0.38, 0.29 + 0.17 * r.random()), belly=0.45, bend=0.1))
    return P


def buckthorn(seed):
    """Sea buckthorn, astelpaju: narrow silver leaves, orange berries packed along the wood."""
    P = Plant(seed); r = P.r; S = bough(P, 0.54, 12, 0.7)
    dress(P, S, 0.017, lambda p, d, t, a: P.leaf(p, (way(a, 0.4) + d * 0.9 + Vector((0, -0.3, 0))).normalized(), UP + Vector((0, -0.9, 0)) + rnd(r) * 0.8, 0.056 + 0.014 * r.random(), 0.0105, hsl(96 + 40 * r.random(), 0.13, 0.44 + 0.18 * r.random()), bend=0.15))
    for at, l, t0 in S:
        for m in range(int(l * 130)): P.ball(at(0.1 + 0.5 * r.random()) + Vector((0.03 * (r.random() - 0.5), -0.012 - 0.02 * r.random(), 0.03 * (r.random() - 0.5))), 0.0066, hsl(26 + 8 * r.random(), 0.92, 0.5))
    return P


def vine(seed):
    """Wild vine up a wall, 1.6 m: leaves of five leaflets lying over one another like slates, ragged at the sides, the
    first of them crimson."""
    P = Plant(seed); r = P.r; hue = lambda x, z: 0.5 + 0.5 * math.sin(3.1 * x + 1.7 * z + 0.6) * math.cos(2.3 * z - 1.1 * x)
    for k in range(14): x = (r.random() - 0.5) * 0.8; at = stem(P, Vector((x, 0, 0)), 0 if x > 0 else math.pi, 0.25 * r.random(), 1.2 + 0.35 * r.random(), 0.006, 0.002, hsl(16, 0.2, 0.3), 0.1, 14)
    for k in range(1150):
        x = (r.random() - 0.5) * 1.6; z = r.random() * 1.58; rag = 0.79 - 0.16 * abs(math.sin(5 * z + 1)) - 0.12 * abs(math.sin(13 * z)) - 0.25 * max(0, z - 1.1)
        if abs(x) > rag or z > 1.56 - 0.2 * abs(math.sin(7 * x + 2)): continue
        o = Vector((x, -0.02 - 0.05 * r.random(), z)); red = r.random() < 0.12 + 0.75 * max(0, hue(x, z) - 0.45); s = 0.06 + 0.025 * r.random(); turn = (r.random() - 0.5) * 0.9; g = hsl(352 + 22 * r.random(), 0.56, 0.3 + 0.13 * r.random()) if red else hsl(88 + 16 * r.random(), 0.36, 0.27 + 0.15 * r.random())
        for m in range(5): a = -math.pi / 2 + turn + (m - 2) * 0.72; P.leaf(o, Vector((math.cos(a), -0.12, math.sin(a))), Vector((0.3 * (r.random() - 0.5), -1, 0.35)), s * (1.15 - 0.16 * abs(m - 2)), s * 0.5, g, belly=0.58, bend=0.1)
    return P


def spray(seed):
    """Thuja and yew: flat sprays, every twig forked and forked again."""
    P = Plant(seed); r = P.r
    for k in range(3):
        S = bough(P, 0.42 + 0.14 * r.random(), 15, 0.6, 0.0045, hsl(24, 0.24, 0.32), 0.42)
        for at, l, t0 in S:
            for j in range(max(4, int(l / 0.011))):
                t = t0 + (1 - t0) * r.random(); s = 1 if j % 2 else -1; b = (at(min(1, t + 0.05)) - at(t - 0.05)).normalized(); d = (b + Vector((s * 0.8, 0.3 * (r.random() - 0.7), 0.1))).normalized(); m = 0.05 * (1.15 - 0.6 * t); c = hsl(98 + 16 * r.random(), 0.3, 0.25 + 0.15 * r.random())
                P.leaf(at(t), d, Vector((0, -1, 0.35)), m, 0.0095, c, belly=0.5, bend=0.1)
                for q in (-1, 1): P.leaf(at(t) + d * m * 0.4, (d + b * 0.5 * q + Vector((0, -0.2, 0))).normalized(), Vector((0, -1, 0.35)), m * 0.55, 0.0075, c)
    return P


def petunia(seed):
    """A full hanging pot of petunias, or a tub's top: a cushion of flowers that trails over the rim."""
    P = Plant(seed); r = P.r
    for k in range(900):
        d = (rnd(r) * 2).normalized(); q = Vector((d.x * 0.3, d.y * 0.24, 0.33 + d.z * (0.22 if d.z > 0 else 0.31))) * (0.96 + 0.08 * r.random()); P.leaf(q, d + rnd(r) * 1.4 - UP * 0.3, d + rnd(r) * 0.5, 0.042, 0.021, hsl(92 + 14 * r.random(), 0.34, 0.27 + 0.16 * r.random()), bend=0.2)
    for k in range(190):
        d = (rnd(r) * 2 + Vector((0, -0.4, 0))).normalized(); q = Vector((d.x * 0.32, d.y * 0.26, 0.33 + d.z * (0.23 if d.z > 0 else 0.31))); flower(P, q, d, 0.032, 5, 1.2, 0.3)
    return P


# name, builder, seed, the box in metres (w, h), how much its cover is thickened
CELLS = [
    ('lyme grass', lyme, 3, 1.4, 1.14, 1.3), ('reeds', reeds, 5, 1.7, 2.5, 1.35), ('bulrush', bulrush, 7, 1.24, 1.9, 1.35), ('goldenrod', goldenrod, 9, 1.3, 1.16, 1.3),
    ('meadow flowers', meadow, 11, 1.24, 0.6, 1.35), ('phlox', phlox, 13, 0.86, 0.94, 1.2), ('hollyhock', hollyhock, 15, 0.92, 2.1, 1.25), ('dahlia', dahlia, 17, 1.02, 1.08, 1.2),
    ('hosta', hosta, 19, 0.98, 0.52, 1.1), ('aster', aster, 21, 0.84, 0.6, 1.25), ('border', border, 23, 0.94, 0.33, 1.1), ('plume grass', plume, 25, 1.6, 1.84, 1.4),
    ('rugosa sprig', rugosa, 27, 0.68, 0.66, 1.15), ('hydrangea sprig', hydrangea, 29, 0.66, 0.6, 1.1), ('shrub sprig', shrub, 31, 0.72, 0.68, 1.15), ('fine sprig', fine, 33, 0.66, 0.64, 1.2),
    ('buckthorn sprig', buckthorn, 35, 0.74, 0.72, 1.25), ('vine', vine, 37, 1.62, 1.6, 1.1), ('conifer sprig', spray, 39, 0.7, 0.68, 1.2), ('petunias', petunia, 41, 0.72, 0.62, 1.1),
]


def level(rgb, al, target=0.2):
    """The leaves brought to one mean brightness (linear) and the KEY flowers to theirs, each by itself."""
    L = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    S = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)
    x = L(rgb); k = np.clip((np.minimum(x[..., 0], x[..., 2]) - x[..., 1] * 1.3) * 14, 0, 1); leaf = (al > 0.5) & (k < 0.1); flo = (al > 0.5) & (k > 0.9)
    a = target / max(1e-4, float((x[leaf] @ np.array([0.2126, 0.7152, 0.0722])).mean()))
    b = 0.5 / float(np.maximum(x[flo][:, 0], x[flo][:, 2]).mean()) if flo.sum() > 60 else a
    return np.clip(S(np.clip(x * (a + (b - a) * k)[..., None], 0, 1)), 0, 1)


def main():
    sc = F.setup(); tmp = os.path.join(tempfile.mkdtemp(), 'shot.png'); R = (len(CELLS) + 3) // 4
    part = os.path.join(tempfile.gettempdir(), 'greens.npz'); only = [int(v) for v in A.only.split(',') if v]
    rgb = np.zeros((256 * R, 1024, 3)); al = np.zeros((256 * R, 1024))
    if only: d = np.load(part); rgb, al = d['rgb'], d['al']
    for i, (name, fn, seed, w, h, thick) in enumerate(CELLS):
        if only and i not in only: continue
        P = fn(seed); ob = P.build(name); print(name, len(P.f), 'faces', flush=True)
        c, a = F.shoot(sc, ob, 'side', w, h, 256, 256, tmp)
        a[:2] = 0; a[:, :2] = 0; a[:, -2:] = 0; a = np.clip(a * thick, 0, 1)      # (nothing may touch the sides or the top: it would show in the next cell)
        if name in ('lyme grass', 'meadow flowers', 'reeds', 'goldenrod'): c, a = F.footless(c, a, seed)
        y, x = (i // 4) * 256, (i % 4) * 256; rgb[y:y + 256, x:x + 256] = level(c, a); al[y:y + 256, x:x + 256] = a
    np.savez(part, rgb=rgb, al=al)
    F.save(rgb, al, os.path.join(A.out, 'greens.webp'), 256, 256)
    if A.sheet:
        back = np.full((256 * R, 1024, 3), 0.42); Image.fromarray(((rgb * al[..., None] + back * (1 - al[..., None])) * 255).astype(np.uint8)).save(A.sheet)


if __name__ == '__main__': main()
