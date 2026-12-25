"""What lies along a street in late summer, made in Blender (Martin, 26 Dec 2026, of the Helsinki Thunder circuit: "do 1, 2, 3, 4 in blender of
course": leaves and litter along the walls that swirl up as you pass, and splinters of plastic under the scrapes): dry leaves of a birch, a lime and
a maple, a paper cup, a length of barrier tape, a handbill, three splinters of a bumper, a chunk of concrete.

    /path/to/python-with-bpy tools/race/blender/street.py [--look <dir>]

-> public/data/litter/street.bin, laid out as units.bin beside it (litter.py says how), for src/race/litter.js. Nobody's name on any of it.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import litter as L                                                            # noqa: E402
from litter import join, lump, moved, rgb, shard, sweep                       # noqa: E402


def blade_of(rnd, outline, length, curl, cup, wave, brown):
    """A dry leaf: `outline(q)` says how wide it is at a share q of its length, to each side. Curled along its middle and across, its edge browner than
    its heart, its middle rib paler; its foot at the origin, its colour the copy's own."""
    n = 9; m = 2; V, F, C = [], [], []; bend = rnd.uniform(0.7, 1.2); tone = []
    for i in range(n + 1):
        q = i / n; w = outline(q)
        for j in range(-m, m + 1):
            u = j / m; saw = 1 + (0.08 * (1 if i % 2 else -1) if abs(j) == m else 0)
            V.append((length * (q + 0.05 * abs(u) * (0.5 - q)), length * w * u * saw, length * (curl * math.sin(math.pi * min(1, q * bend)) + cup * abs(u) ** 1.6 * (0.6 + 0.8 * q) + wave * math.sin(9 * q + 2.6 * u) * abs(u))))
            # (a colour a point: pale along the middle rib, browner to the edge and the tip, a dead spot here and there)
            k = 1.0 - brown * u * u * rnd.uniform(0.5, 1.2) - 0.25 * (q > 0.8) * rnd.uniform(0.3, 1.0); k *= rnd.uniform(0.4, 0.65) if rnd.uniform() < 0.1 else rnd.uniform(0.9, 1.0)
            tone.append(np.clip((np.array([1.0, 0.95, 0.8]) if j == 0 else np.array([0.92, 0.9, 0.9])) * k, 0.1, 1))
    for i in range(n):
        for j in range(2 * m):
            a = i * (2 * m + 1) + j; q = [a, a + 2 * m + 1, a + 2 * m + 2, a + 1]; F.append(q); C.append(np.array([tone[p] for p in q]))
    stem = sweep([(0, 0, length * 0.02), (-length * 0.16, length * 0.02, length * 0.05), (-length * 0.34, length * 0.07, length * 0.02)], [0.0009, 0.0008, 0.0011], 3, np.array([0.62, 0.45, 0.35]), caps=False)
    v, f, c = join([(np.array(V), F, C), stem]); v = v - np.array([length * 0.45, 0, 0]); v[:, 2] -= v[:, 2].min()
    return v, f, c


def u_birch(rnd): return blade_of(rnd, lambda q: 0.33 * math.sin(math.pi * min(1, 0.04 + q ** 0.62 * 0.96)) ** 0.8 * (1.05 - 0.25 * q), 0.052, 0.10, 0.17, 0.03, 0.35)


def u_lime(rnd): return blade_of(rnd, lambda q: 0.44 * max(0, math.sin(math.pi * min(1, 0.16 + q ** 0.7 * 0.84))) ** 0.7 * (1.05 - 0.3 * q), 0.068, 0.16, 0.24, 0.05, 0.45)


def u_maple(rnd):
    """Five lobes, each a leaf's point of its own, one sheet: the edge goes in and out round the middle."""
    R = 0.046; n = 40; tips = [(0, 1.0), (0.85, 0.9), (-0.85, 0.9), (1.75, 0.62), (-1.75, 0.62)]; V, F, C = [(0, 0, 0)], [], []
    def far(a):
        r = 0.42
        for t, l in tips:
            d = abs((a - t + math.pi) % (2 * math.pi) - math.pi); r = max(r, l * max(0, 1 - d / 0.56) ** 0.62 * (1 + 0.09 * math.sin(d * 34)))
        return r
    for ring in (0.38, 0.72, 1.0):
        for i in range(n):
            a = 2 * math.pi * i / n; r = far(a) if ring > 0.5 else 0.34 + 0.3 * (far(a) - 0.34); r *= ring if ring > 0.5 else 1
            z = R * (0.34 * (r * ring) ** 2 + 0.1 * math.sin(3 * a + 1) * r - 0.14 * r * math.cos(a)); V.append((R * r * math.cos(a), R * r * math.sin(a), z))
    ribbed = lambda i: min(abs((2 * math.pi * (i + 0.5) / n - t + math.pi) % (2 * math.pi) - math.pi) for t, _ in tips) < 0.1
    for i in range(n):
        j = (i + 1) % n; k = 1.0 if ribbed(i) else 0.84
        F.append([0, 1 + i, 1 + j]); C.append(np.array([k, 0.92 * k, 0.82 * k]))
        for g in range(2):
            a, b = 1 + g * n, 1 + (g + 1) * n; e = k * (1 - 0.2 * g * rnd.uniform(0.3, 1.4)); F.append([a + i, b + i, b + j, a + j]); C.append(np.clip(np.array([e, 0.9 * e, 0.86 * e]), 0.1, 1))
    stem = sweep([(-0.004, 0, 0), (-0.03, 0.004, 0.004), (-0.062, -0.004, 0.0)], [0.0011, 0.0009, 0.0013], 3, np.array([0.7, 0.42, 0.34]), caps=False)
    v, f, c = join([(np.array(V), F, C), stem]); v[:, 2] -= v[:, 2].min()
    return v, f, c


def u_cup(rnd):
    """A paper cup on its side, stepped on once: a teal band round it, a ring of old coffee inside its lip."""
    n = 16; h = 0.105; white, band, inside, coffee = rgb(0xe6e1d6), rgb(0x2f7f7a), rgb(0xd2cabb), rgb(0x6d4a30)
    rings = [(0.0, 0.028, white), (0.028, 0.0305, band), (0.066, 0.034, white), (0.097, 0.0372, white), (0.1005, 0.0398, white), (h, 0.0398, white), (h, 0.0362, inside), (0.097, 0.0342, coffee), (0.066, 0.0308, inside), (0.028, 0.0275, inside), (0.007, 0.0258, inside)]
    dent = lambda x, a: 1 - 0.34 * math.exp(-((x - 0.07) / 0.03) ** 2) * max(0, math.cos(a - 1.1)) ** 2 - 0.1 * math.exp(-((x - 0.1) / 0.02) ** 2) * (1 + math.cos(2 * a + 0.5))
    V, F, C = [], [], []
    for x, r, _ in rings:
        for i in range(n):
            a = 2 * math.pi * i / n; q = r * dent(x, a); V.append((x - h / 2, q * math.cos(a), q * math.sin(a)))
    for k in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n; F.append([k * n + i, (k + 1) * n + i, (k + 1) * n + j, k * n + j]); c = rings[k][2]
            if k == 1 and i % 4 == 1: c = rgb(0x255f63)                         # (a printed wave)
            C.append(c * (1 - 0.1 * (rnd.uniform() < 0.3)))
    for k, c in ((0, white * 0.85), (len(rings) - 1, coffee * 0.8)):
        o = len(V); V.append((rings[k][0] - h / 2, 0, 0))
        for i in range(n):
            j = (i + 1) % n; F.append([o, k * n + j, k * n + i] if k == 0 else [o, k * n + i, k * n + j]); C.append(c)
    # (it lies on its side, on lip and foot)
    v = np.array(V); t = math.atan2(0.0398 - 0.028, h); v = v @ np.array([[math.cos(t), 0, -math.sin(t)], [0, 1, 0], [math.sin(t), 0, math.cos(t)]]); v[:, 2] -= v[:, 2].min()
    return v, F, C


def u_tape(rnd):
    """Barrier tape torn off somewhere: red and white on the slant, twisted once, one end curled up."""
    n = 44; W = 0.07; at = np.zeros(3); a = 0.4; V, F, C = [], [], []; red, white = rgb(0xc23a34), rgb(0xe4e0d8)
    for i in range(n + 1):
        q = i / n; a += 0.085 * math.sin(q * 11 + 0.7) + 0.02; roll_ = 1.3 * math.exp(-((q - 0.42) / 0.12) ** 2) * math.pi / 1.3 + 0.5 * math.sin(q * 17) * 0.4 + 2.2 * max(0, q - 0.86) / 0.14
        s = np.array([-math.sin(a) * math.cos(roll_), math.cos(a) * math.cos(roll_), math.sin(roll_)]); lift = W / 2 * abs(math.sin(roll_)) + 0.012 * max(0, math.sin(q * 23)) + 0.03 * max(0, q - 0.86) / 0.14
        for j in range(5): V.append(at + np.array([0, 0, lift]) + s * W * (j / 4 - 0.5))
        at = at + np.array([math.cos(a), math.sin(a), 0]) * 0.024
    for i in range(n):
        for j in range(4):
            p = i * 5 + j; F.append([p, p + 5, p + 6, p + 1]); C.append((red if ((i + j) // 4) % 2 else white) * rnd.uniform(0.86, 1.0))
    v = np.array(V); v[:, :2] -= v[:, :2].mean(0); v[:, 2] = np.maximum(v[:, 2], 0.0006)
    return v, F, C


def u_flyer(rnd):
    """A handbill for a race day, folded once and rained on: a dark head with an orange line and a pale one, lines of print. No name."""
    nx, ny = 12, 16; W, H = 0.148, 0.21; paper = rgb(0xe2dccd); V, F, C = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = (i / nx - 0.5) * W, (j / ny - 0.5) * H
            z = 0.018 * abs(y / H * 2) ** 1.4 + 0.012 * math.sin(x * 38 + y * 14) * (x / W + 0.5) + 0.03 * max(0, x / W + y / H - 0.62) ** 1.3 * 3; V.append((x, y, z))
    for j in range(ny):
        for i in range(nx):
            c = paper; u, v = (i + 0.5) / nx, (j + 0.5) / ny
            if v > 0.62: c = rgb(0x2c3a5e)
            if j == 10: c = rgb(0x3f8f8c)
            if j in (11, 13) and 0.1 < u < (0.9 if j == 13 else 0.6): c = rgb(0xe08a5c) if j == 13 else rgb(0xd9d4c6)
            if v < 0.56 and j % 2 == 0 and 0.1 < u < (0.9 if j % 4 else 0.62): c = paper * 0.62
            p = j * (nx + 1) + i; F.append([p, p + 1, p + nx + 2, p + nx + 1]); C.append(c * rnd.uniform(0.9, 1.0))
    v = np.array(V); v[:, 2] -= v[:, 2].min() - 0.0008
    return v, F, C


def splinter(rnd, n, long, wide, bow):
    """A piece broken out of a bumper: its painted face the copy's own colour, black plastic behind, the break pale; it lies as it fell, a little hollow."""
    a = np.sort(rnd.uniform(0, 2 * math.pi, n) * 0.35 + np.arange(n) * 2 * math.pi / n * 0.65 + rnd.uniform(0, 1)); r = rnd.uniform(0.55, 1.0, n)
    p = np.stack([np.cos(a) * r * long / 2, np.sin(a) * r * wide / 2], 1); z = lambda q: bow * long * (1 - (2 * q[0] / long) ** 2) - 0.2 * bow * long * (2 * q[1] / wide) ** 2
    t = 0.0028; V = [(*q, z(q) + t) for q in p] + [(*q, z(q)) for q in p] + [(*(0.45 * q), z(0.45 * q) + t) for q in p] + [(*(0.45 * q), z(0.45 * q)) for q in p]; V += [(0, 0, z((0, 0)) + t), (0, 0, z((0, 0)))]
    F, C = [], []; paint, black, broken = np.array([1.0, 1, 1]), np.array([0.16, 0.16, 0.17]), np.array([0.72, 0.72, 0.72])
    for i in range(n):
        j = (i + 1) % n
        F += [[2 * n + i, i, j, 2 * n + j], [4 * n, 2 * n + i, 2 * n + j], [n + i, 3 * n + i, 3 * n + j, n + j], [4 * n + 1, 3 * n + j, 3 * n + i], [i, n + i, n + j, j]]
        C += [paint * rnd.uniform(0.8, 1.0), paint * rnd.uniform(0.9, 1.0), black, black, broken]
    v = np.array(V); v[:, 2] -= v[:, 2].min()
    return v, F, C


def u_chunk(rnd): return moved(shard(rnd, 12, rgb(0xd8d4cc)), 0.019)


UNITS = [('birch', u_birch, 4, 1), ('lime', u_lime, 7, 1), ('maple', u_maple, 9, 1), ('cup', u_cup, 13, 0), ('tape', u_tape, 17, 0), ('flyer', u_flyer, 19, 0),
         ('splinta', lambda r: splinter(r, 8, 0.12, 0.06, 0.07), 23, 1), ('splintb', lambda r: splinter(r, 7, 0.07, 0.045, 0.1), 29, 1), ('splintc', lambda r: splinter(r, 5, 0.06, 0.024, 0.05), 37, 1), ('chunk', u_chunk, 43, 1)]


def look(made, out):
    """All of them side by side under the evening's sun, each as big as the next."""
    import bpy
    from mathutils import Vector
    sc = L.fresh(); sc.view_settings.view_transform = 'Standard'; lit, gr = L.mat('lit', 'lit'), L.mat('ground', 'ground'); warm = {'birch': 0xc99a35, 'lime': 0x9a6f35, 'maple': 0xb8592a, 'splinta': 0x3a5f9e, 'splintb': 0xb8352f, 'splintc': 0xd9b13c}
    for i, (name, (v, F, C)) in enumerate(made.items()):
        s = 0.105 / max(np.ptp(v, axis=0)); me = bpy.data.meshes.new(name); me.from_pydata((v * s + np.array([0.13 * (i % 5), -0.13 * (i // 5), 0])).tolist(), [], F); a = me.attributes.new('col', 'FLOAT_COLOR', 'CORNER')
        q = np.ones((len(F) * 3, 4), np.float32); q[:, :3] = L.lin(np.concatenate([np.broadcast_to(c, (3, 3)) for c in C])) * L.lin(rgb(warm.get(name, 0xffffff))); a.data.foreach_set('color', q.ravel()); me.materials.append(lit); sc.collection.objects.link(bpy.data.objects.new(name, me))
    g = bpy.data.meshes.new('g'); g.from_pydata([(-5, -5, 0), (5, -5, 0), (5, 5, 0), (-5, 5, 0)], [], [(0, 1, 2, 3)]); g.materials.append(gr); sc.collection.objects.link(bpy.data.objects.new('g', g))
    L.sun_and_sky(sc); cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 0.68; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); d = Vector((0, -0.55, 1)); co.location = Vector((0.26, -0.065, 0)) + d; co.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); sc.camera = co
    sc.render.image_settings.file_format = 'PNG'; sc.render.resolution_x, sc.render.resolution_y = 1700, 700; sc.cycles.samples = 40; sc.render.filepath = os.path.join(out, 'street.png'); bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    made = L.units(UNITS, 'street.bin')
    if L.LOOK: look(made, L.LOOK)
