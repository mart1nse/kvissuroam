"""Things that stand in many of Tallinn's places (Martin, 22 Dec 2026: "use blender in all steps if possible"): benches,
picnic tables, bins, boulders, a basketball hoop, a table-tennis table, old concrete lamp posts, a notice board. Each a model
of its own, its foot at 0 0 0, its front to +v; the game sets copies of them down (src/world/tln/bake.js bakedCopies).

    /path/to/python-with-bpy tools/tln/blender/things.py        (writes public/data/tln/bake/things.bin; a minute)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy                                    # (before bmesh: it brings it)
import bmesh
from mathutils import Vector, noise
from parts import PAINT, Kit, dim, mixed, write

WOOD, WOOD_OLD, WOOD_GREY, IRON, STEEL, CONC = 0x9a6b45, 0x7d5638, 0xa59c90, 0x4b5057, 0xb9bcc0, 0xb4b0a8


def rounded(name, x, y, z, r, seg=1):
    """A Blender box x by y by z, its edges rounded by r."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = (v.co.x * x, v.co.y * y, v.co.z * z)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new('b', 'BEVEL'); m.width = r; m.segments = seg; m.harden_normals = True
    return ob


def grainof(col, k=0.07): return lambda u, v, y: dim(col, 1 - k / 2 + k * math.sin(u * 3.1 + v * 23 + y * 11))


def plank(k, u0, u1, v0, v1, y0, y1, col, r=0.01):
    ob = rounded('plank', u1 - u0, v1 - v0, y1 - y0, r); k.mesh('wood', ob, grainof(col), ((u0 + u1) / 2, (v0 + v1) / 2, (y0 + y1) / 2))


def picnic():
    """A park's table with its two benches in one: planks on two trestles of timber."""
    k = Kit(seed=3); L = 0.95
    for i in range(5): v = -0.36 + 0.18 * i; plank(k, -L, L, v - 0.083, v + 0.083, 0.72, 0.765, dim(WOOD, k.rnd.uniform(0.9, 1.08)))
    for s in (-1, 1):
        for i in range(2): v = s * (0.62 + 0.15 * i); plank(k, -L, L, v - 0.07, v + 0.07, 0.43, 0.47, dim(WOOD, k.rnd.uniform(0.88, 1.05)))
        for u in (-0.68, 0.68): k.bar('wood', (u, s * 0.6, 0.0), (u, s * 0.24, 0.72), 0.045, 0.1, WOOD_OLD, 'z')
    for u in (-0.68, 0.68):
        k.bar('wood', (u + 0.05, -0.78, 0.38), (u + 0.05, 0.78, 0.38), 0.045, 0.1, WOOD_OLD); k.bar('wood', (u, -0.42, 0.69), (u, 0.42, 0.69), 0.045, 0.07, WOOD_OLD)
        k.bar('wood', (u, 0, 0.4), (u * 0.35, 0, 0.7), 0.045, 0.07, WOOD_OLD, 'az')
    return k.shade(0.9, 28, 0.85, ground=0.0)


def bench():
    """A park bench: slats on two cast sides, a back."""
    k = Kit(seed=4); L = 0.9
    for i in range(4): v = -0.15 + 0.125 * i; plank(k, -L, L, v - 0.05, v + 0.05, 0.43, 0.465, dim(WOOD, k.rnd.uniform(0.92, 1.06)))
    for i in range(3): y = 0.58 + 0.125 * i; v = -0.24 - 0.028 * i; plank(k, -L, L, v - 0.018, v + 0.018, y - 0.05, y + 0.05, dim(WOOD, k.rnd.uniform(0.92, 1.06)))
    for u in (-0.72, 0.72):
        k.tube('metal', [(u, 0.27, 0), (u, 0.22, 0.4), (u, -0.2, 0.42), (u, -0.27, 0.6), (u, -0.33, 0.92)], 0.026, IRON, 6)
        k.tube('metal', [(u, -0.34, 0), (u, -0.12, 0.41)], 0.026, IRON, 6)
        k.tube('metal', [(u, 0.22, 0.41), (u, 0.2, 0.62), (u, -0.26, 0.64)], 0.02, IRON, 6)
    return k.shade(0.8, 28, 0.85, ground=0.0)


def bin_():
    """A town's litter bin: a round sheet-metal drum in a frame, its lid over a gap."""
    k = Kit()
    k.lathe('metal', 0, 0, [(0.16, 0.0), (0.16, 0.05), (0.21, 0.07), (0.22, 0.12), (0.22, 0.72), (0.23, 0.74)], 0x59615f, 12, cap=False)
    k.lathe('metal', 0, 0, [(0.12, 0.74), (0.12, 0.84)], 0x2e3233, 10, cap=False)
    k.lathe('metal', 0, 0, [(0.25, 0.84), (0.25, 0.87), (0.16, 0.93), (0.0, 0.95)], 0x6b7471, 12)
    k.face('metal', [(0.2 * math.cos(a), 0.2 * math.sin(a), 0.725) for a in (0.78, 2.36, 3.93, 5.5)], 0x232627, (0, 0, 1))
    for h in (0.24, 0.6): k.lathe('metal', 0, 0, [(0.222, h - 0.012), (0.228, h), (0.222, h + 0.012)], 0x7a827f, 12, cap=False)
    return k.shade(0.6, 24, 0.8, ground=0.0)


def boulder(seed, sx, sy, sz):
    """A field stone: a ball squashed, dented and worn, sunk a little."""
    k = Kit(); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
    for v in bm.verts:
        d = v.co.normalized(); n = noise.noise(d * 1.1 + Vector((seed, 0, 0))) * 0.42 + noise.noise(d * 2.6 + Vector((0, seed, 0))) * 0.16
        f = 1 + n
        # (split faces: where a plane cut it)
        for p in range(4):
            q = Vector((math.sin(seed * 3 + p * 2.1), math.cos(seed * 5 + p * 1.7), math.sin(seed + p * 3.3) * 0.6)).normalized(); c = d.dot(q) * f
            if c > 0.82: f *= 0.82 / c
        v.co = Vector((d.x * f * sx, d.y * f * sy, d.z * f * sz))
    me = bpy.data.meshes.new('rock'); bm.normal_update(); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new('rock', me); bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = 0.3
    k.mesh('stone', ob, lambda u, v, y: mixed(dim(0x9a9790, 0.95 + 0.25 * noise.noise(Vector((u * 5, v * 5, y * 5 + seed)))), 0x8b9470, max(0, min(0.45, noise.noise(Vector((u * 2, v * 2, y * 2 - seed))) + 0.1 + y * 0.25))), (0, 0, sz * 0.45))
    return k.shade(0.8, 24, 0.9, ground=0.0)


def hoop():
    """A street court's basket: a green steel post bent over the court, a white board with its black square, an orange ring, a
    chain net; it hangs over +v, the ring's middle 1.5 m before the post's foot."""
    k = Kit(); G = 0x4f8468
    k.lathe('concrete', 0, 0, [(0.32, -0.2), (0.32, 0.03), (0.28, 0.05)], CONC, 10)
    k.tube('metal', [(0, 0, 0.02), (0, 0, 2.7), (0, 0.06, 3.05), (0, 0.26, 3.3), (0, 0.98, 3.42)], 0.07, G, 8)
    k.bar('metal', (0, 0.07, 2.45), (0, 0.98, 3.12), 0.07, 0.07, G)
    k.lathe('metal', 0, 0, [(0.17, 0.05), (0.17, 0.07), (0.075, 0.08)], dim(G, 0.8), 8, cap=False)
    V, W, H, Y = 1.05, 0.9, 1.05, 2.9
    k.box('metal', -W, W, V, V + 0.035, Y, Y + H, 0xe9e9e4, skip='')
    for a, b, c, d in ((-W, W, Y, Y + 0.05), (-W, W, Y + H - 0.05, Y + H), (-W, -W + 0.05, Y, Y + H), (W - 0.05, W, Y, Y + H), (-0.3, 0.3, Y + 0.15, Y + 0.2), (-0.3, 0.3, Y + 0.55, Y + 0.6), (-0.3, -0.25, Y + 0.2, Y + 0.55), (0.25, 0.3, Y + 0.2, Y + 0.55)):
        k.face('metal', [(a, V + 0.038, c), (b, V + 0.038, c), (b, V + 0.038, d), (a, V + 0.038, d)], 0x4a4f55, (0, 1, 0))
    for u in (-0.5, 0.5): k.bar('metal', (u, V, Y + 0.25), (0, 0.98, Y + 0.35), 0.04, 0.04, G, 'az')
    r, vy = 0.225, V + 0.04 + 0.15 + 0.225; ring = [(r * math.cos(a), vy + r * math.sin(a), 3.05) for a in (2 * math.pi * i / 14 for i in range(15))]
    k.tube('metal', ring, 0.011, 0xd9794a, 5); k.box('metal', -0.08, 0.08, V + 0.03, vy - r + 0.01, 3.0, 3.06, 0xd9794a, skip='')
    # the net: chains in lozenges
    lv = [(3.045, r), (2.93, 0.19), (2.8, 0.155), (2.65, 0.14)]
    for (y0, r0), (y1, r1) in zip(lv, lv[1:]):
        for i in range(10):
            for s in (-1, 1):
                a = 2 * math.pi * i / 10 + (0.31 if y0 in (2.93, 2.65) else 0); b = a + s * 0.314
                A, B = Vector((r0 * math.cos(a), vy + r0 * math.sin(a), y0)), Vector((r1 * math.cos(b), vy + r1 * math.sin(b), y1)); t = Vector((-math.sin(a), math.cos(a), 0)) * 0.005
                k.face('net', [tuple(A - t), tuple(B - t), tuple(B + t), tuple(A + t)], 0xd8dad6, (math.cos(a), math.sin(a), 0), lit=True)
    return k.shade(0.8, 24, 0.75, ground=0.0)


def pingpong():
    """An outdoor table of terrazzo: a pale top with its lines, a steel net, two concrete feet."""
    k = Kit(); L, W, T = 1.37, 0.7625, 0.76
    k.box('concrete', -L, L, -W, W, T - 0.06, T, 0x9fb0bb, skip='')
    for a, b, c, d in ((-L, L, -W, -W + 0.02), (-L, L, W - 0.02, W), (-L, -L + 0.02, -W, W), (L - 0.02, L, -W, W), (-L, L, -0.005, 0.005)):
        k.face('concrete', [(a, c, T + 0.003), (b, c, T + 0.003), (b, d, T + 0.003), (a, d, T + 0.003)], 0xf0f0ec, (0, 0, 1))
    k.box('metal', -0.008, 0.008, -W - 0.1, W + 0.1, T + 0.005, T + 0.155, 0x7f868b, skip='')
    for u in (-0.75, 0.75):
        k.box('concrete', u - 0.07, u + 0.07, -0.5, 0.5, -0.1, T - 0.06, 0xaaa79f, skip='bt'); k.box('concrete', u - 0.12, u + 0.12, -0.55, 0.55, -0.1, 0.06, 0xa19e96)
    return k.shade(1.0, 28, 0.85, ground=0.0)


def pole(H=8.6):
    """An old concrete street-light post: a tapering post, a bracket of steel tube with a flat lamp over +v, a wire's clamp."""
    k = Kit(); C = 0xa9a59b
    k.lathe('concrete', 0, 0, [(0.17, -0.4), (0.165, 0.1), (0.15, 2.0), (0.125, 5.0), (0.1, H)], C, 8)
    k.lathe('metal', 0, 0, [(0.115, H - 0.75), (0.115, H - 0.68)], IRON, 8, cap=False); k.lathe('metal', 0, 0, [(0.112, H - 0.2), (0.112, H - 0.13)], IRON, 8, cap=False)
    k.tube('metal', [(0, 0.11, H - 0.72), (0, 0.14, H - 0.1), (0, 0.4, H + 0.22), (0, 1.5, H + 0.42)], 0.024, 0x8d9196, 6)
    k.box('metal', -0.11, 0.11, 1.42, 1.98, H + 0.38, H + 0.46, 0xc3c7ca, skip='')
    k.face('lamp', [(-0.08, 1.5, H + 0.376), (0.08, 1.5, H + 0.376), (0.08, 1.93, H + 0.376), (-0.08, 1.93, H + 0.376)], 0xffedc4, (0, 0, -1), lit=True)
    k.box('metal', -0.09, 0.09, 0.13, 0.2, 1.2, 1.5, 0x8d9196)
    return k.shade(0.8, 20, 0.6, ground=0.0)


def board():
    """A park's notice board: two round posts, a little roof, a pale map with its frame."""
    k = Kit(); B = 0x8a5a3a
    for u in (-0.72, 0.72): k.lathe('wood', u, 0, [(0.055, -0.1), (0.055, 2.2), (0.03, 2.24)], B, 8)
    k.box('wood', -0.66, 0.66, -0.03, 0.03, 0.75, 2.02, dim(B, 0.9), skip='')
    k.face('plaster', [(-0.6, 0.034, 0.81), (0.6, 0.034, 0.81), (0.6, 0.034, 1.96), (-0.6, 0.034, 1.96)], 0xeeeee6, (0, 1, 0))
    for (a, b, c, d, col) in ((-0.54, 0.1, 1.12, 1.9, 0xb9cfae), (-0.44, -0.12, 1.3, 1.62, 0xd9c7a8), (-0.3, 0.02, 1.62, 1.8, 0xa9c2d6), (0.17, 0.54, 1.62, 1.88, 0xd7dbe0), (0.17, 0.54, 1.3, 1.34, 0x9aa0a6), (0.17, 0.5, 1.4, 1.44, 0x9aa0a6), (0.17, 0.52, 1.5, 1.54, 0x9aa0a6), (-0.54, 0.54, 0.88, 0.98, 0x7fa08c)):
        k.face('plaster', [(a, 0.038, c), (b, 0.038, c), (b, 0.038, d), (a, 0.038, d)], col, (0, 1, 0))
    for s in (-1, 1):
        k.face('wood', [(-0.95, 0, 2.42), (0.95, 0, 2.42), (0.95, s * 0.36, 2.2), (-0.95, s * 0.36, 2.2)], 0x7d5638, (0, s * 0.3, 1))
        k.face('wood', [(-0.95, 0, 2.38), (0.95, 0, 2.38), (0.95, s * 0.36, 2.16), (-0.95, s * 0.36, 2.16)], 0x5d4029, (0, 0, -1))
        k.face('wood', [(-0.95, s * 0.36, 2.16), (0.95, s * 0.36, 2.16), (0.95, s * 0.36, 2.2), (-0.95, s * 0.36, 2.2)], 0x7d5638, (0, s, 0))
    return k.shade(0.8, 24, 0.8, ground=0.0)


if __name__ == '__main__':
    write('things', dict(picnic=picnic(), bench=bench(), bin=bin_(), rock1=boulder(1.3, 0.62, 0.5, 0.42), rock2=boulder(4.1, 0.55, 0.6, 0.5), hoop=hoop(), pingpong=pingpong(), pole=pole(), board=board()))
