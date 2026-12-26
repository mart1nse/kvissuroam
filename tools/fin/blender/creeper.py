"""What climbs the old walls and stands in the shallows of Hämeenlinna and Helsinki (Martin, 25 Dec 2026, of the ideas for the northern lights
look, "10 also perfect": reeds at the shores, ivy and creeper on old brick and stone; "Start building, use blender"), modelled leaf by leaf and rendered into one
picture with the plants' own tools (plants.py: `Plant`, `shoot`, `save`).

  public/data/nature/creeper.webp   1024 wide, cells of 256, its smaller copies under it:
      row 0   ivy: two thick clumps, a shoot that hangs off the wall, the tips it climbs with
      row 1   creeper as it turns: the same four
      row 2-3 (two cells high each) reeds with their plumes, reeds gone straw, reedmace, willowherb gone to seed

    /tmp/work/bv/bin/python -W ignore tools/fin/blender/creeper.py [--samples 48] [--only 0,5] [--sheet out.png]

Laid by src/world/fin/creeper.js and src/world/fin/shore.js. The colours are calm on purpose (he, of the autumn: "not too dramatic with the gold and red"): ochre,
brick and a dull wine among green, never a flame. No photograph, no scan, no bought model.
"""
import argparse, math, os, sys, tempfile
import numpy as np
import bpy                                                                # noqa: F401
from mathutils import Vector
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
ap = argparse.ArgumentParser()
ap.add_argument('--samples', type=int, default=48)
ap.add_argument('--only', default='')
ap.add_argument('--sheet', default='')
A = ap.parse_args(); sys.argv = sys.argv[:1]; sys.path.insert(0, HERE)
import plants as F                                                        # noqa: E402
from plants import Plant, hsl, blade, edge                                # noqa: E402
F.A.samples = A.samples
UP = Vector((0, 0, 1))
way = lambda a, z=0.0: Vector((math.cos(a), math.sin(a), z))


def wavy(x, z): return 0.5 + 0.5 * math.sin(5.1 * x + 1.7 * z + 0.6) * math.cos(3.9 * z - 2.1 * x)


# ---- one leaf at o, its tip towards the angle a in the wall's plane, its face out of the wall (-y)
def ivy(P, o, a, s, lit):
    r = P.r; old = r.random(); c = hsl(76 + 24 * r.random(), 0.24 + 0.12 * r.random(), 0.17 + 0.15 * lit * r.random() + (0.08 if old > 0.86 else 0)); vein = hsl(74, 0.2, 0.4)
    n = Vector((0.7 * (r.random() - 0.5), -1, 0.5 * r.random() + 0.05)); d0 = lambda q: Vector((math.cos(a + q), -0.1, math.sin(a + q)))
    for q, L, W in ((0, 1.0, 0.62), (0.86, 0.76, 0.5), (-0.86, 0.76, 0.5), (1.85, 0.42, 0.42), (-1.85, 0.42, 0.42)):
        P.leaf(o, d0(q), n, s * L, s * W, c, belly=0.42, bend=0.12)
        if abs(q) < 1: P.leaf(o + n.normalized() * 0.004, d0(q), n, s * L * 0.86, 0.0045, vein, belly=0.3, bend=0.12)


def virginia(P, o, a, s, lit):
    r = P.r; t = wavy(o.x * 1.7, o.z * 1.7) + 0.5 * (r.random() - 0.5)
    c = hsl(74 + 18 * r.random(), 0.27, 0.2 + 0.14 * lit) if t < 0.56 else hsl(42 + 12 * r.random(), 0.3, 0.31 + 0.12 * lit) if t < 0.7 else hsl(17 + 12 * r.random(), 0.29, 0.26 + 0.12 * lit) if t < 0.95 else hsl(354 + 12 * r.random(), 0.25, 0.22 + 0.1 * lit)
    n = Vector((0.6 * (r.random() - 0.5), -1, 0.45)); pale = tuple(min(1, v * 1.35 + 0.03) for v in c)
    for m in range(5):
        b = a + (m - 2) * 0.7; d = Vector((math.cos(b), -0.12, math.sin(b))); L = s * (1.12 - 0.17 * abs(m - 2))
        P.leaf(o, d, n, L, s * 0.46, c, belly=0.58, bend=0.12); P.leaf(o + n.normalized() * 0.003, d, n, L * 0.85, 0.004, pale, belly=0.4, bend=0.12)


# a thick clump, ragged all round, 0.9 m: hung like slates, the lower over the upper
def clump(leaf, n, size):
    def make(seed):
        P = Plant(seed); r = P.r; f = [r.random() * 6.28 for _ in range(4)]
        for k in range(n):
            u = (r.random() - 0.5) * 0.9; v = (r.random() - 0.5) * 0.9; a = math.atan2(v, u); R = 0.375 + 0.035 * math.sin(3 * a + f[0]) + 0.03 * math.sin(5 * a + f[1]) + 0.02 * math.sin(11 * a + f[2])
            d = math.hypot(u, v) / R
            if d > 1 or r.random() < max(0, d - 0.8) * 2.2: continue
            lit = r.random(); leaf(P, Vector((u, -0.02 - 0.1 * lit * (1.1 - d), v + 0.45)), -math.pi / 2 + (r.random() - 0.5) * 1.3 + 0.5 * u, size * (0.75 + 0.5 * r.random()), lit)
        return P
    return make


# shoots that hang free, 0.7 m: from the top of the cell
def hanging(leaf, shoots, size):
    def make(seed):
        P = Plant(seed); r = P.r
        for k in range(shoots):
            x0 = (r.random() - 0.5) * 0.34; lean = (r.random() - 0.5) * 0.5; L = (0.36 + 0.28 * r.random()); w = r.random() * 6
            at = lambda t: Vector((x0 + lean * t * L + 0.03 * math.sin(6 * t + w), -0.03 - 0.1 * math.sin(math.pi * min(1, t * 1.2)), 0.69 - 0.03 * k / shoots - L * t))
            P.stalk([at(j / 9) for j in range(10)], 0.004, 0.0018, hsl(24, 0.25, 0.27))
            m = int(L / 0.021)
            for j in range(m):
                t = (j + 0.4 * r.random()) / m; s = 1 if j % 2 else -1
                leaf(P, at(t) + Vector((s * 0.022, -0.02 * r.random(), 0)), -math.pi / 2 + s * (0.5 + 0.6 * r.random()), size * (1.12 - 0.55 * t) * (0.8 + 0.4 * r.random()), 0.4 + 0.6 * r.random())
        return P
    return make


# what it climbs with, 0.9 m: thick at the foot, single shoots above
def climbing(leaf, size):
    def make(seed):
        P = Plant(seed); r = P.r
        for k in range(9):
            x0 = -0.31 + 0.62 * k / 8 + 0.05 * (r.random() - 0.5); H = (0.42 + 0.44 * r.random()) * (1 - 0.35 * abs(x0) / 0.35); w = r.random() * 6; lean = (r.random() - 0.5) * 0.24
            at = lambda t: Vector((x0 + lean * t + 0.03 * math.sin(7 * t + w), -0.01, H * t))
            P.stalk([at(j / 11) for j in range(12)], 0.005, 0.0016, hsl(22, 0.25, 0.27))
            m = int(H / 0.013)
            for j in range(m):
                t = (j + r.random()) / m; s = 1 if j % 2 else -1; far = (0.075 * (1 - t) ** 0.7 + 0.012) * r.random()
                leaf(P, at(t) + Vector((s * far, -0.015 - 0.05 * (1 - t) * r.random(), 0)), math.pi / 2 + s * (0.6 + 1.1 * r.random()) if t > 0.75 else s * (0.2 + 1.2 * r.random()) - math.pi / 2, size * (1.1 - 0.65 * t) * (0.8 + 0.4 * r.random()), 0.3 + 0.7 * r.random())
        return P
    return make


# ---- the shallows. Common reed as it stands in autumn, 2.6 m: canes, long leaves blown one way, silver-brown plumes; straw: last year's among it
def reed(straw):
    def make(seed):
        P = Plant(seed); r = P.r
        for k in range(38):
            x = edge(r, 0.52); out = abs(x) / 0.52; H = (1.65 + 0.75 * r.random()) * (1 - 0.42 * out ** 2.4); dry = r.random() < straw
            a = (0 if x > 0 else math.pi) + (r.random() - 0.5) * 3; o = Vector((x, 0.3 * (r.random() - 0.5), 0)); lean = 0.05 * r.random() + 0.06 * out; w = r.random() * 6.28
            at = lambda t: o + way(a) * (lean * H * t * t + 0.03 * math.sin(4 * t + w) * t) + Vector((0.12 * t * t, 0, 0)) + UP * (H * t)
            cane = hsl(43, 0.36, 0.58 + 0.08 * r.random()) if dry else hsl(58, 0.32, 0.45)
            P.stalk([at(j / 10) for j in range(11)], 0.0065, 0.003, cane, 4)
            for j in range(4 if dry else 10):
                t = 0.14 + 0.72 * j / 10 + 0.05 * r.random(); b = (0 if r.random() < 0.76 else math.pi) + (r.random() - 0.5) * 1.2
                c = hsl(45 + 6 * r.random(), 0.38, 0.54 + 0.12 * r.random()) if dry or r.random() < 0.3 else hsl(62 + 18 * r.random(), 0.32, 0.35 + 0.14 * r.random())
                blade(P, at(t), b, 0.5 + 0.35 * r.random(), 0.32 + 0.22 * r.random(), 0.022 + 0.008 * r.random(), c, hsl(44, 0.38, 0.56) if r.random() < 0.5 else c, 0.5 + 0.8 * r.random())
            if r.random() < 0.8:
                tip = at(1.0)
                for j in range(90):
                    t = r.random(); q = tip + UP * (-0.05 + 0.26 * t) + Vector((0.09 * t * t, 0, 0)); b = r.random() * 6.28; l = (0.11 * (1 - t) + 0.02) * (0.6 + 0.6 * r.random())
                    P.leaf(q, Vector((math.cos(b) * 0.7 + 0.75, math.sin(b), 0.42)), Vector((r.random() - 0.5, -1, 0.2)), l, 0.011, hsl(24 + 16 * r.random(), 0.17, 0.44 + 0.24 * r.random()), bend=0.6)
        return P
    return make


def mace(seed):
    """Reedmace, hundinui, 2 m: flat upright leaves going yellow from their tips, the brown clubs, some burst into down."""
    P = Plant(seed); r = P.r
    for k in range(70):
        x = edge(r, 0.5); c = hsl(76 + 20 * r.random(), 0.3, 0.32 + 0.12 * r.random()); old = r.random() < 0.55
        blade(P, Vector((x, 0.2 * (r.random() - 0.5), 0)), r.random() * 6.28, 0.02 + 0.17 * r.random(), 1.15 + 0.85 * r.random(), 0.02 + 0.008 * r.random(), c, hsl(45, 0.4, 0.55) if old else c, 0.1 + 0.6 * r.random())
    for k in range(10):
        x = edge(r, 0.42); H = 1.5 + 0.45 * r.random(); a = r.random() * 6.28; o = Vector((x, 0.12 * (r.random() - 0.5), 0)); lean = 0.05 * r.random()
        at = lambda t: o + way(a) * (lean * H * t * t) + UP * (H * t)
        P.stalk([at(j / 8) for j in range(9)], 0.007, 0.0045, hsl(68, 0.3, 0.42), 5); q = at(0.88)
        P.stalk([q + UP * (0.19 * j / 6) for j in range(7)], 0.0145, 0.0145, hsl(21, 0.42, 0.23 + 0.05 * r.random()), 8); P.ball(q + UP * 0.19, 0.0145, hsl(21, 0.4, 0.26)); P.stalk([q + UP * 0.2, q + UP * 0.35], 0.004, 0.002, hsl(44, 0.4, 0.6), 4)
        if r.random() < 0.35:
            for j in range(60): b = r.random() * 6.28; P.leaf(q + UP * (0.05 + 0.12 * r.random()), way(b, 0.2 + 0.5 * r.random()), way(b + 1.5, 0.4), 0.035, 0.008, hsl(40, 0.2, 0.72))
    return P


def seeded(seed):
    """Willowherb gone to seed, põdrakanep, 1.7 m: red stems, leaves gone ochre and wine, the split pods with their white down."""
    P = Plant(seed); r = P.r
    for k in range(17):
        x = edge(r, 0.46); H = (1.05 + 0.5 * r.random()) * (1 - 0.3 * abs(x) / 0.46); a = r.random() * 6.28; o = Vector((x, 0.25 * (r.random() - 0.5), 0)); lean = 0.1 * r.random(); w = r.random() * 6
        at = lambda t: o + way(a) * (lean * H * t * t + 0.02 * math.sin(5 * t + w) * t) + UP * (H * t)
        P.stalk([at(j / 10) for j in range(11)], 0.006, 0.002, hsl(8, 0.3, 0.34), 4)
        for j in range(30):
            t = 0.1 + 0.5 * j / 30; b = j * 2.4; c = hsl(74, 0.3, 0.36) if r.random() < 0.3 else hsl(34 + 14 * r.random(), 0.44, 0.45) if r.random() < 0.6 else hsl(6 + 10 * r.random(), 0.36, 0.36)
            P.leaf(at(t), way(b, 0.35), way(b, 2), 0.12 * (1.1 - 0.6 * t), 0.021, c, bend=0.35)
        for j in range(46):
            t = 0.6 + 0.4 * j / 46; b = j * 2.4; q = at(t); d = way(b, 0.75).normalized(); P.leaf(q, d, way(b, 2), 0.06, 0.005, hsl(10, 0.26, 0.4))
            if r.random() < 0.7:
                for m in range(7): P.leaf(q + d * (0.02 + 0.045 * r.random()), Vector((r.random() - 0.3, r.random() - 0.5, r.random() - 0.35)), Vector((0.2, -1, 0.1)), 0.036, 0.006, hsl(42, 0.12, 0.78), bend=0.4)
    return P


# name, builder, seed, the box in metres (w, h), rows it takes, how much its cover is thickened, its mean brightness (linear)
CELLS = [
    ('ivy clump', clump(ivy, 820, 0.062), 3, 0.9, 0.9, 1, 1.1, 0.1), ('ivy clump 2', clump(ivy, 820, 0.062), 8, 0.9, 0.9, 1, 1.1, 0.1), ('ivy hanging', hanging(ivy, 9, 0.066), 5, 0.72, 0.72, 1, 1.1, 0.115), ('ivy climbing', climbing(ivy, 0.062), 7, 0.9, 0.9, 1, 1.1, 0.105),
    ('creeper clump', clump(virginia, 620, 0.066), 13, 0.9, 0.9, 1, 1.1, 0.14), ('creeper clump 2', clump(virginia, 620, 0.066), 18, 0.9, 0.9, 1, 1.1, 0.14), ('creeper hanging', hanging(virginia, 8, 0.07), 15, 0.72, 0.72, 1, 1.1, 0.155), ('creeper climbing', climbing(virginia, 0.066), 17, 0.9, 0.9, 1, 1.1, 0.145),
    ('reeds', reed(0.3), 21, 1.36, 2.72, 2, 1.35, 0.25), ('reeds, straw', reed(0.75), 22, 1.36, 2.72, 2, 1.35, 0.3), ('reedmace', mace, 23, 1.1, 2.2, 2, 1.3, 0.2), ('willowherb', seeded, 24, 1.06, 1.72, 2, 1.35, 0.24),
]


def main():
    sc = F.setup(); tmp = os.path.join(tempfile.mkdtemp(), 'shot.png'); part = os.path.join(tempfile.gettempdir(), 'creeper.npz'); only = [int(v) for v in A.only.split(',') if v]
    rgb = np.zeros((1024, 1024, 3)); al = np.zeros((1024, 1024))
    if only: d = np.load(part); rgb, al = d['rgb'], d['al']
    for i, (name, fn, seed, w, h, rows, thick, bright) in enumerate(CELLS):
        if only and i not in only: continue
        P = fn(seed); ob = P.build(name); print(name, len(P.f), 'faces', flush=True)
        c, a = F.shoot(sc, ob, 'side', w, h, 256, 256 * rows, tmp)
        a[:2] = 0; a[:, :2] = 0; a[:, -2:] = 0
        if rows == 1 and 'climbing' not in name: a[-2:] = 0
        a = np.clip(a * thick, 0, 1)
        if rows == 2: c, a = F.footless(c, a, seed)
        y, x = (i // 4) * 256, (i % 4) * 256; rgb[y:y + 256 * rows, x:x + 256] = F.level_out(c, a, bright); al[y:y + 256 * rows, x:x + 256] = a
    np.savez(part, rgb=rgb, al=al)
    F.save(rgb, al, os.path.join(ROOT, 'public/data/nature/creeper.webp'), 256, 256)
    if A.sheet:
        back = np.full((1024, 1024, 3), 0.42); Image.fromarray(((rgb * al[..., None] + back * (1 - al[..., None])) * 255).astype(np.uint8)).save(A.sheet)


if __name__ == '__main__': main()
