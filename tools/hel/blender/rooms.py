"""The rooms behind the windows of Helsinki's and Hämeenlinna's houses (26 Dec 2026, Martin, of the northern lights look of both: "life
behind windows", "warm windows and lanterns definitely, not too dramatic with the gold and red").

    <venv python with bpy 5.3.1, numpy, pillow> tools/hel/blender/rooms.py [workdir] [only=home3,shop1,...]      # some 6 minutes

One picture for both cities, public/data/hel/rooms.webp (2048 x 1024; rooms-s.webp half of it for phones), read by src/world/rooms.js:
  rows 0, 1   sixteen rooms at home, 256 px each, as they are seen through a wall that is not there, from 3.2 m before it
  row 2       four shops, 512 x 256, from 4 m before them
  row 3       what hangs and stands in the window itself. Not colours but three figures a pixel: red how much of the room's light comes
              through it, green how much of the glass it covers, blue how it looks by the sky's light with the room dark. Four pairs of
              curtains (256 px, drawn out over a window), then eight things on a sill (256 x 128 px, 1.4 by 0.7 m).
Each room is a box and the camera stands at a known place before it, so the game's program can work out what any other eye sees of it
(where its way meets the box, and where that point stands in this picture): a room with depth for one read of a picture.
Nobody is at home: no people anywhere."""
import math
import os
import random
import sys

import bpy
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '..', 'public', 'data', 'hel')
WORK = next((a for a in sys.argv[1:] if not a.startswith('only=')), '/tmp/rooms')
ONLY = next((a[5:].split(',') for a in sys.argv[1:] if a.startswith('only=')), None)
os.makedirs(WORK, exist_ok=True)

HOME = dict(w=3.0, h=3.0, d=3.8, cam=3.2)                      # (the same figures in src/world/rooms.js)
SHOP = dict(w=6.0, h=3.0, d=5.0, cam=4.0)
rnd = random.Random(7)


# ------------------------------------------------------------------ the kit: x across, y into the room, z up; the window's wall at y 0
def lin(h):
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return [f((h >> s & 255) / 255) for s in (16, 8, 0)]


MATS = {}


def mat(col, rough=0.7, emit=0.0, metal=0.0, glass=0.0, thin=0.0):
    key = (col, rough, emit, metal, glass, thin)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(str(key)); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; c = (*lin(col), 1)
    b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Transmission Weight'].default_value = glass
    if thin:                                                    # (a lamp's shade, a curtain: lets light through)
        t = m.node_tree.nodes.new('ShaderNodeBsdfTranslucent'); t.inputs['Color'].default_value = c
        mx = m.node_tree.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = thin
        o = m.node_tree.nodes['Material Output']
        m.node_tree.links.new(b.outputs[0], mx.inputs[1]); m.node_tree.links.new(t.outputs[0], mx.inputs[2]); m.node_tree.links.new(mx.outputs[0], o.inputs[0])
    if emit: b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emit
    MATS[key] = m
    return m


def mesh(verts, faces, m, smooth=False, at=(0, 0, 0), yaw=0.0):
    me = bpy.data.meshes.new('m'); me.from_pydata(verts, [], faces); me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new('o', me); bpy.context.scene.collection.objects.link(o)
    o.location = at; o.rotation_euler = (0, 0, yaw)
    return o


def box(x0, x1, y0, y1, z0, z1, col, rough=0.7, soft=0.0, at=(0, 0, 0), yaw=0.0, **k):
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh(v, f, mat(col, rough, **k), at=at, yaw=yaw)
    if soft:
        b = o.modifiers.new('b', 'BEVEL'); b.width = min(soft, (x1 - x0) * 0.49, (y1 - y0) * 0.49, (z1 - z0) * 0.49); b.segments = 3
        o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    return o


def lathe(x, y, prof, col, n=28, rough=0.5, **k):
    """prof: (radius, height) from below"""
    v, f = [], []
    for r, z in prof:
        for i in range(n): a = i / n * math.tau; v.append((x + math.cos(a) * r, y + math.sin(a) * r, z))
    for j in range(len(prof) - 1):
        for i in range(n): f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    return mesh(v, f, mat(col, rough, **k), smooth=True)


def tube(pts, r, col, n=8, rough=0.4, **k):
    from mathutils import Vector
    v, f = [], []
    for i, p in enumerate(pts):
        a, b = Vector(pts[max(0, i - 1)]), Vector(pts[min(len(pts) - 1, i + 1)]); d = (b - a).normalized()
        u = d.cross(Vector((0.13, 0.37, 0.92) if abs(d.z) < 0.9 else (1, 0.1, 0))).normalized(); w = d.cross(u)
        for j in range(n): q = j / n * math.tau; e = Vector(p) + (u * math.cos(q) + w * math.sin(q)) * r; v.append(tuple(e))
    for i in range(len(pts) - 1):
        for j in range(n): f.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    return mesh(v, f, mat(col, rough, **k), smooth=True)


def ball(x, y, z, r, col, rough=0.5, sq=1.0, **k):
    return lathe(x, y, [(max(1e-4, r * math.sin(a)), z - r * sq * math.cos(a)) for a in [math.pi * i / 12 for i in range(13)]], col, 20, rough, **k)


def light(x, y, z, watt, col=0xffb060, r=0.05):
    d = bpy.data.lights.new('l', 'POINT'); d.energy = watt; d.color = lin(col); d.shadow_soft_size = r
    o = bpy.data.objects.new('l', d); o.location = (x, y, z); bpy.context.scene.collection.objects.link(o)


WARM, STRAW, WHITE = 0xffae62, 0xffc489, 0xffe0bd


def floor_lamp(x, y, h=1.55, shade=0xf4e3c2, watt=26, col=WARM):
    lathe(x, y, [(0.0, 0.0), (0.14, 0.0), (0.14, 0.02), (0.012, 0.03), (0.012, h - 0.1), (0.0, h - 0.1)], 0x2a2522, metal=0.6)
    lathe(x, y, [(0.2, h - 0.14), (0.13, h + 0.16)], shade, thin=0.7, emit=0.5); light(x, y, h, watt, col)


def table_lamp(x, y, z, shade=0xf0dcb8, body=0x5b7f86, watt=14, col=WARM, s=1.0):
    lathe(x, y, [(0, z), (0.06 * s, z), (0.075 * s, z + 0.08 * s), (0.02 * s, z + 0.2 * s), (0.0, z + 0.2 * s)], body, rough=0.25)
    lathe(x, y, [(0.14 * s, z + 0.19 * s), (0.08 * s, z + 0.37 * s)], shade, thin=0.7, emit=0.6); light(x, y, z + 0.27 * s, watt, col)


def pendant(x, y, z, r=0.22, col=0xc8573a, kind='dome', watt=30, tone=WARM):
    tube([(x, y, 3.0), (x, y, z + r * 0.6)], 0.006, 0x1a1a1a)
    if kind == 'dome': lathe(x, y, [(r, z - r * 0.15), (r * 0.93, z + r * 0.2), (r * 0.62, z + r * 0.5), (r * 0.12, z + r * 0.66)], col, rough=0.35, thin=0.12)
    elif kind == 'paper': ball(x, y, z, r, 0xfff1d8, thin=0.8, emit=0.9)
    elif kind == 'leaves':                                       # (rings one over another, each hiding the lamp)
        for i in range(5): q = i / 4; lathe(x, y, [(r * (1 - 0.62 * q), z - r * 0.3 + q * r * 0.9), (r * (0.62 - 0.4 * q), z + q * r * 0.95)], col, rough=0.5, thin=0.25)
    ball(x, y, z, 0.035, 0xffe8c0, emit=30); light(x, y, z - 0.06, watt, tone, 0.04)


def picture(x, z, w, h, d=None, wall='back', col=None, R=None):
    d = (R or HOME)['d'] if d is None else d; c = col or rnd.choice((0x3f6f7d, 0xb9683f, 0xd8c39a, 0x6d7f5a, 0x8b4a4f, 0x2f4a63))
    if wall == 'back':
        box(x - w / 2, x + w / 2, d - 0.03, d, z - h / 2, z + h / 2, rnd.choice((0x2b211b, 0xe9e2d4, 0x8a6a3e)))
        box(x - w / 2 + 0.03, x + w / 2 - 0.03, d - 0.035, d - 0.03, z - h / 2 + 0.03, z + h / 2 - 0.03, 0xeee8da)
        for i in range(5): a, b = sorted((rnd.uniform(-0.38, 0.38), rnd.uniform(-0.38, 0.38))); e, f = sorted((rnd.uniform(-0.38, 0.38), rnd.uniform(-0.38, 0.38))); box(x + a * w, x + b * w + 0.01, d - 0.036 - i * 0.001, d - 0.035, z + e * h, z + f * h + 0.01, c if i % 2 == 0 else rnd.choice((0xd8b26a, 0x33505e, 0xc9785a, 0x9fb0a0)))
    else:
        s = -1 if wall == 'left' else 1; X = s * (R or HOME)['w'] / 2; xs = sorted((X, X - s * 0.03))
        box(xs[0], xs[1], x - w / 2, x + w / 2, z - h / 2, z + h / 2, 0x2b211b); xs = sorted((X - s * 0.03, X - s * 0.036)); box(xs[0], xs[1], x - w / 2 + 0.03, x + w / 2 - 0.03, z - h / 2 + 0.03, z + h / 2 - 0.03, c)


def books(x0, x1, y0, z, h, face='back', tones=None):
    x = x0; T = tones or (0x7d2f2a, 0x2f4a63, 0xd9cdb4, 0x4e6b4a, 0xb98a3c, 0x8f8f88, 0x32302f, 0xc7694a, 0xe8e0cf)
    while x < x1 - 0.02:
        w = rnd.uniform(0.018, 0.05); q = h * rnd.uniform(0.72, 0.96)
        if rnd.random() < 0.06: x += rnd.uniform(0.05, 0.16); continue
        box(x, min(x + w, x1), y0, y0 + 0.16, z, z + q, rnd.choice(T)); x += w + 0.002


def bookcase(x0, x1, d, y=None, h=2.3, col=0x6b4a30, n=6, fill=1.0, R=None):
    y1 = (R or HOME)['d'] if y is None else y; y0 = y1 - d
    box(x0, x0 + 0.03, y0, y1, 0, h, col); box(x1 - 0.03, x1, y0, y1, 0, h, col); box(x0, x1, y1 - 0.02, y1, 0, h, col)
    for i in range(n + 1):
        z = 0.06 + (h - 0.09) * i / n; box(x0, x1, y0, y1, z, z + 0.025, col)
        if i < n and rnd.random() < fill: books(x0 + 0.05, x1 - 0.05, y0 + 0.03, z + 0.025, (h - 0.09) / n - 0.05)


def plant(x, y, z, s=1.0, pot=0xb5643f, leaf=0x3f6b35, n=26, up=0.6):
    lathe(x, y, [(0, z), (0.08 * s, z), (0.11 * s, z + 0.16 * s), (0.1 * s, z + 0.16 * s), (0.0, z + 0.14 * s)], pot)
    v, f = [], []
    for i in range(n):
        a, l, t = rnd.uniform(0, math.tau), rnd.uniform(0.25, 0.5) * s, rnd.uniform(up - 0.35, up + 0.4); w = 0.05 * s
        dx, dy = math.cos(a), math.sin(a); z0 = z + 0.15 * s + rnd.uniform(0, 0.25) * s
        P = [(x, y, z0), (x + dx * l * 0.5 * math.cos(t) - dy * w, y + dy * l * 0.5 * math.cos(t) + dx * w, z0 + l * 0.6 * math.sin(t)), (x + dx * l * math.cos(t), y + dy * l * math.cos(t), z0 + l * math.sin(t) * 0.85), (x + dx * l * 0.5 * math.cos(t) + dy * w, y + dy * l * 0.5 * math.cos(t) - dx * w, z0 + l * 0.6 * math.sin(t))]
        k = len(v); v += P; f.append((k, k + 1, k + 2, k + 3))
    mesh(v, f, mat(leaf, 0.5, thin=0.35))


def sofa(x, y, w=1.7, col=0x4f6b6e, yaw=0.0):
    A = dict(at=(x, y, 0), yaw=yaw, soft=0.06, rough=0.95)
    box(-w / 2, w / 2, -0.42, 0.42, 0.14, 0.42, col, **A); box(-w / 2, w / 2, 0.2, 0.44, 0.36, 0.84, col, **A)
    for s in (-1, 1): a, b = sorted((s * w / 2, s * (w / 2 - 0.17))); box(a, b, -0.42, 0.42, 0.14, 0.6, col, **A)
    for i in range(3): box(-w / 2 + 0.2 + i * (w - 0.4) / 3, -w / 2 + 0.2 + (i + 0.92) * (w - 0.4) / 3, 0.02, 0.2, 0.44, 0.72, rnd.choice((0xd8a24a, 0xe7dcc6, 0xb4553d, col)), at=(x, y, 0), yaw=yaw, soft=0.05, rough=0.95)


def chair(x, y, yaw=0.0, col=0xb98a55, seat=0x7d3f33, h=0.84):
    A = dict(at=(x, y, 0), yaw=yaw)
    for sx in (-1, 1):
        for sy in (-1, 1): box(sx * 0.19 - 0.015, sx * 0.19 + 0.015, sy * 0.19 - 0.015, sy * 0.19 + 0.015, 0, 0.45 if sy < 0 else h, col, **A)
    box(-0.21, 0.21, -0.21, 0.21, 0.43, 0.47, seat, **A); box(-0.19, 0.19, 0.18, 0.2, h - 0.2, h, col, **A)


def table(x, y, w, d, h=0.74, col=0x9a6b3e, top=0.035, round_=False):
    if round_: lathe(x, y, [(0, h - top), (w / 2, h - top), (w / 2, h), (0, h)], col, 40, rough=0.35); lathe(x, y, [(0.22, 0), (0.05, 0.05), (0.04, h - top)], col)
    else:
        box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, h - top, h, col, 0.35)
        for sx in (-1, 1):
            for sy in (-1, 1): box(x + sx * (w / 2 - 0.05) - 0.02, x + sx * (w / 2 - 0.05) + 0.02, y + sy * (d / 2 - 0.05) - 0.02, y + sy * (d / 2 - 0.05) + 0.02, 0, h - top, col)


def cupboards(x0, x1, y0, y1, z0, z1, col, n, knob=0x3a3a3a):
    box(x0, x1, y0, y1, z0, z1, col, 0.5); w = (x1 - x0) / n
    for i in range(n): box(x0 + i * w + 0.012, x0 + (i + 1) * w - 0.012, y0 - 0.018, y0, z0 + 0.012, z1 - 0.012, col, 0.45, soft=0.006); box(x0 + (i + 0.82) * w - 0.012, x0 + (i + 0.82) * w + 0.012, y0 - 0.04, y0 - 0.018, (z0 + z1) / 2 - 0.05, (z0 + z1) / 2 + 0.05, knob)


def cups(x0, x1, y, z, n, tones):
    for i in range(n):
        x, r, h = x0 + (x1 - x0) * (i + 0.5) / n + rnd.uniform(-0.02, 0.02), rnd.uniform(0.03, 0.055), rnd.uniform(0.06, 0.2)
        lathe(x, y, [(0, z), (r * 0.7, z), (r, z + h * 0.6), (r * rnd.uniform(0.35, 1), z + h)], rnd.choice(tones), 16, rough=0.2)


def rug(x, y, w, d, col, col2):
    box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, 0.0, 0.012, col, 1.0)
    for i in range(5): box(x - w / 2 + 0.05, x + w / 2 - 0.05, y - d / 2 + d * (i + 0.3) / 5, y - d / 2 + d * (i + 0.55) / 5, 0.012, 0.014, col2, 1.0)


def shell(R, wall, floor=0xa27748, ceil=0xece6da, skirt=0xe9e2d4, paper=None, planks=True, band=None):
    """The room itself: floor boards, a cornice, a wallpaper's stripes or a panel below."""
    w, h, d = R['w'] / 2, R['h'], R['d']
    box(-w, w, 0, d, -0.05, 0.0, floor, 0.35)
    if planks:
        n = int(R['w'] / 0.16)
        for i in range(n): box(-w + i * 0.16 + 0.003, -w + (i + 1) * 0.16 - 0.003, 0, d, 0.0, 0.002, rnd.choice((floor, floor - 0x080705, floor + 0x070504)), 0.32)
    box(-w, w, 0, d, h, h + 0.05, ceil, 0.9)
    box(-w - 0.05, -w, 0, d, 0, h, wall, 0.9); box(w, w + 0.05, 0, d, 0, h, wall, 0.9); box(-w, w, d, d + 0.05, 0, h, wall, 0.9)
    box(-w, w, d - 0.02, d, 0, 0.14, skirt); box(-w, -w + 0.02, -0.6, d, 0, 0.14, skirt); box(w - 0.02, w, -0.6, d, 0, 0.14, skirt)       # (on past the picture's own edge: no cut end shows)
    box(-w, w, d - 0.07, d, h - 0.09, h, ceil); box(-w, -w + 0.07, -0.6, d, h - 0.09, h, ceil); box(w - 0.07, w, -0.6, d, h - 0.09, h, ceil)
    if paper:
        for i in range(int(R['w'] / 0.24) + 1): x = -w + i * 0.24; box(x, x + 0.1, d - 0.004, d, 0.14, h - 0.09, paper, 0.95)
        for i in range(int(d / 0.24)): y = i * 0.24; box(-w, -w + 0.004, y, y + 0.1, 0.14, h - 0.09, paper, 0.95); box(w - 0.004, w, y, y + 0.1, 0.14, h - 0.09, paper, 0.95)
    if band: box(-w, w, d - 0.012, d, 0.14, 1.05, band); box(-w, -w + 0.012, -0.6, d, 0.14, 1.05, band); box(w - 0.012, w, -0.6, d, 0.14, 1.05, band); box(-w, w, d - 0.03, d, 1.05, 1.09, band)


def door(x, R=HOME, col=0xe9e2d4, open_=False):
    d = R['d']; box(x - 0.5, x + 0.5, d - 0.03, d, 0, 2.2, col); box(x - 0.42, x + 0.42, d - 0.04, d - 0.02, 0, 2.1, col - 0x101010, 0.4)
    for z0, z1 in ((0.2, 0.9), (1.05, 1.95)): box(x - 0.3, x + 0.3, d - 0.05, d - 0.04, z0, z1, col, 0.4, soft=0.01)
    ball(x + 0.35, d - 0.08, 1.02, 0.03, 0xb8954a, metal=0.9, rough=0.25)
    if open_: box(x - 0.4, x + 0.4, d - 0.045, d - 0.04, 0.02, 2.08, 0xffc078, emit=0.5)


# ------------------------------------------------------------------ the rooms
def home0():
    shell(HOME, 0xc9b48e); rug(0, 1.9, 2.2, 1.5, 0x8a4a3a, 0xd8c4a0); sofa(-0.25, 3.0, 1.8, 0x47656b); floor_lamp(1.12, 3.2)
    picture(-0.55, 1.75, 0.7, 0.5); picture(0.25, 1.8, 0.5, 0.65); table(-0.2, 1.95, 0.95, 0.5, 0.42, 0x6b4a30); plant(-1.2, 3.35, 0, 1.6, up=0.9); cups(-0.45, 0.1, 1.95, 0.42, 3, (0xe8e0cf, 0x4a7a88))


def home1():
    shell(HOME, 0x7f8f7a, floor=0x8a5f38); bookcase(-1.5, 0.35, 0.3, h=2.5, n=7); sofa(0.85, 2.3, 0.95, 0xa8603c, yaw=-0.6); floor_lamp(1.25, 3.2, 1.6); rug(0.2, 1.9, 1.7, 1.3, 0x5a6b70, 0xc9b48e); picture(1.0, 1.75, 0.55, 0.75)
    table(-0.35, 1.6, 0.6, 0.6, 0.45, round_=True); table_lamp(-0.35, 1.6, 0.45, watt=7, s=0.8)


def home2():
    shell(HOME, 0xd9cfb6, floor=0x7d7467, planks=False); cupboards(-1.5, 1.0, 3.25, 3.8, 0, 0.88, 0x6f8a86, 4); box(-1.5, 1.0, 3.2, 3.8, 0.88, 0.92, 0x8d6a45, 0.3); cupboards(-1.5, 0.1, 3.45, 3.8, 1.5, 2.3, 0xe6decb, 3)
    box(-1.5, 1.0, 3.785, 3.8, 0.92, 1.5, 0xf0ece0, 0.15); box(0.3, 0.95, 3.6, 3.8, 1.5, 1.53, 0x8d6a45); cups(0.32, 0.93, 3.7, 1.53, 6, (0xe8e0cf, 0x4a7a88, 0xc8573a)); cups(-1.3, -0.2, 3.55, 0.92, 5, (0xb5643f, 0xe8e0cf, 0x3a3a3a))
    table(0.05, 1.85, 1.1, 0.75); chair(-0.35, 1.4, 3.1); chair(0.4, 1.4, 3.2); chair(-0.3, 2.4); chair(0.4, 2.4); pendant(0.05, 1.85, 1.65, 0.23, 0xd9a13c, watt=34); box(1.02, 1.5, 3.2, 3.8, 0, 1.85, 0xe9e7e0, 0.3)
    light(-0.6, 3.5, 1.45, 5, STRAW)


def home3():
    shell(HOME, 0xb6c3bd, floor=0x9b8a72, planks=False); cupboards(-1.5, -0.95, 0.9, 3.8, 0, 0.9, 0xf0ebdf, 1); box(-1.5, -0.9, 0.9, 3.8, 0.9, 0.94, 0x35302c, 0.2); cupboards(-0.9, 1.5, 3.22, 3.8, 0, 0.9, 0xf0ebdf, 4); box(-0.9, 1.5, 3.18, 3.8, 0.9, 0.94, 0x35302c, 0.2)
    box(0.05, 0.65, 3.4, 3.8, 1.75, 2.0, 0xb9bcbd, 0.25, metal=0.8); box(0.2, 0.5, 3.6, 3.8, 2.0, 3.0, 0xb9bcbd, 0.25, metal=0.8); light(0.35, 3.5, 1.7, 7, STRAW); box(0.05, 0.65, 3.21, 3.22, 0.1, 0.75, 0x1d1d1f, 0.1)
    lathe(0.3, 3.5, [(0, 0.94), (0.11, 0.94), (0.11, 1.08), (0, 1.09)], 0xc8573a); table(0.35, 1.7, 0.85, 0.85, round_=True, col=0xe9e2d4); chair(-0.2, 1.6, 1.8, seat=0x4a7a88); chair(0.95, 1.75, -1.5, seat=0x4a7a88)
    pendant(0.35, 1.7, 1.75, 0.27, 0xf1ead8, 'leaves', 32, STRAW); plant(0.35, 1.7, 0.74, 0.6); box(-0.9, -0.05, 3.76, 3.8, 1.55, 1.59, 0x8d6a45); cups(-0.88, -0.07, 3.72, 1.59, 7, (0xe8e0cf, 0x6d7f5a, 0xb5643f))


def home4():
    shell(HOME, 0x8d98a6, floor=0x9a7046, paper=0x98a3af); box(-0.95, 0.75, 1.75, 3.7, 0.18, 0.5, 0xe9e2d4, soft=0.08); box(-0.97, 0.77, 1.7, 3.0, 0.42, 0.6, 0x7a4d56, soft=0.07, rough=1.0); box(-1.0, 0.8, 3.7, 3.79, 0, 1.15, 0x6b4a30)
    for x in (-0.55, 0.35): box(x - 0.32, x + 0.32, 3.2, 3.6, 0.52, 0.72, 0xf4efe4, soft=0.08, rough=1.0)
    for x in (-1.27, 1.1): box(x - 0.2, x + 0.2, 3.3, 3.75, 0, 0.5, 0x6b4a30)
    table_lamp(-1.27, 3.5, 0.5, watt=16); table_lamp(1.1, 3.5, 0.5, watt=16); picture(-0.1, 1.95, 1.0, 0.55); rug(0.4, 1.0, 1.6, 0.8, 0xd8c4a0, 0x7a4d56)


def home5():
    shell(HOME, 0xbfae95); table(-0.2, 3.3, 1.7, 0.7, col=0x6b4a30); box(-0.5, 0.2, 3.5, 3.53, 0.95, 1.4, 0x111214); box(-0.47, 0.17, 3.49, 3.5, 0.98, 1.37, 0x9fc4dd, emit=1.1); table_lamp(0.45, 3.4, 0.74, body=0x35302c, watt=15); chair(-0.2, 2.7, 3.3, col=0x2a2a2c, seat=0x2a2a2c)
    for z in (1.75, 2.1, 2.45): box(-1.3, 0.8, 3.55, 3.8, z, z + 0.03, 0x8d6a45); books(-1.2 + (z - 1.7), 0.7, 3.6, z + 0.03, 0.27)
    plant(-0.95, 3.35, 0.74, 0.7); picture(2.4, 1.7, 0.7, 0.9, wall='right'); picture(2.6, 1.7, 0.8, 0.6, wall='left'); sofa(1.0, 1.7, 0.9, 0x6d7f5a, yaw=-1.2)


def home6():
    shell(HOME, 0xa9623f, floor=0x8a5f38, band=0xe0d6c2); table(0, 2.1, 1.35, 1.35, round_=True, col=0x7d5432); [chair(math.sin(a) * 0.95, 2.1 + math.cos(a) * 0.95, -a, seat=0xe0d6c2) for a in (0.5, 1.8, 3.1, 4.4, 5.6)]
    pendant(0, 2.1, 1.7, 0.32, 0xf4ecd8, 'leaves', 40); cups(-0.3, 0.35, 2.1, 0.74, 4, (0xe8e0cf, 0x8b4a4f)); cupboards(-0.9, 0.9, 3.35, 3.8, 0.1, 0.85, 0x6b4a30, 3); cups(-0.8, 0.0, 3.6, 0.85, 5, (0x4a7a88, 0x9fb8a8, 0xd8a24a)); picture(0.0, 1.8, 1.0, 0.7); table_lamp(0.65, 3.6, 0.85, watt=8, s=0.9)


def home7():
    shell(HOME, 0x75808a); box(-0.75, 0.75, 3.72, 3.78, 0.85, 1.7, 0x0c0d10); box(-0.72, 0.72, 3.71, 3.72, 0.88, 1.67, 0x7fb0d8, emit=1.8); box(-1.1, 1.1, 3.35, 3.8, 0.12, 0.5, 0xe9e2d4); light(0, 3.4, 1.3, 9, 0x9cc4e8, 0.4)
    sofa(0.1, 1.3, 1.7, 0x5b4b52, yaw=math.pi); floor_lamp(-1.2, 2.9, 1.5, watt=9); rug(0, 2.4, 1.9, 1.1, 0x9a8a72, 0x5a6b70); plant(1.2, 3.3, 0, 1.5); picture(1.9, 1.8, 0.9, 0.7, wall='left')


def home8():
    shell(HOME, 0xd8b9a4, floor=0xb48a58); box(-1.5, -0.55, 1.9, 3.8, 0.15, 0.45, 0xe9e2d4); box(-1.5, -0.55, 1.9, 3.8, 0.4, 0.55, 0x5f8f96, soft=0.05); box(-1.5, -0.55, 1.9, 3.8, 1.5, 1.62, 0xe9e2d4); box(-1.5, -0.55, 1.9, 3.8, 1.6, 1.74, 0xd8a24a, soft=0.05)
    for x, y in ((-1.47, 1.93), (-0.58, 1.93)): box(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0, 2.0, 0xe9e2d4)
    for i, (x, z, c) in enumerate(((0.1, 2.2, 0xfff1d8), (0.6, 2.45, 0xffd9a8), (1.0, 2.05, 0xffe6cc))): pendant(x, 2.4, z, 0.17, kind='paper', watt=11, tone=STRAW)
    for i in range(16): t = i / 15; ball(-0.4 + 1.8 * t, 3.76, 1.75 - 0.5 * 4 * t * (1 - t) * 0.5, 0.022, rnd.choice((0xffc070, 0xffe0a8, 0xffa860)), emit=16)
    cupboards(0.2, 1.3, 3.4, 3.8, 0, 0.8, 0xf0ebdf, 3); cups(0.25, 1.25, 3.6, 0.8, 5, (0xc8573a, 0x5f8f96, 0xd8a24a)); rug(0.4, 2.0, 1.3, 1.3, 0xe7dcc6, 0xc8573a)


def home9():                                                     # (an old Helsinki flat: a stove of white tiles, a chandelier, a panelled wall)
    shell(HOME, 0x9aa894, floor=0x8a5f38, band=0xe7e0d0); lathe(-1.02, 3.25, [(0.44, 0), (0.44, 0.35), (0.38, 0.38), (0.38, 2.45), (0.46, 2.52), (0.46, 2.66), (0.4, 2.7), (0, 2.75)], 0xf0ece2, 40, rough=0.12)
    for z in [0.38 + i * 0.23 for i in range(10)]: lathe(-1.02, 3.25, [(0.383, z), (0.386, z + 0.006), (0.383, z + 0.012)], 0xb5ada0, 40)
    box(-1.17, -0.87, 2.85, 2.88, 0.72, 1.06, 0xb8954a, metal=0.9, rough=0.25); tube([(0.25, 2.2, 3.0), (0.25, 2.2, 2.3)], 0.012, 0xb8954a, metal=0.9)
    for i in range(8): a = i / 8 * math.tau; tube([(0.25, 2.2, 2.2), (0.25 + math.cos(a) * 0.2, 2.2 + math.sin(a) * 0.2, 2.1), (0.25 + math.cos(a) * 0.34, 2.2 + math.sin(a) * 0.34, 2.24)], 0.009, 0xb8954a, metal=0.9); ball(0.25 + math.cos(a) * 0.34, 2.2 + math.sin(a) * 0.34, 2.3, 0.03, 0xffd9a0, sq=1.6, emit=22)
    light(0.25, 2.2, 2.15, 44, STRAW, 0.3); sofa(0.5, 3.15, 1.4, 0x8b4a4f); picture(0.5, 1.95, 0.9, 0.7); table(0.35, 2.0, 0.9, 0.9, round_=True); rug(0.2, 2.0, 2.2, 1.7, 0x7d3f33, 0xc9b48e); plant(1.25, 3.5, 0, 1.4)


def home10():
    shell(HOME, 0xc7bfa9); box(-1.05, 0.45, 3.2, 3.78, 0, 1.2, 0x241a15, 0.12, soft=0.02); box(-1.0, 0.4, 2.98, 3.2, 0.62, 0.72, 0x241a15, 0.12); box(-0.96, 0.36, 2.99, 3.18, 0.72, 0.735, 0xf0ece2, 0.2)
    for i in range(22): box(-0.94 + i * 0.058, -0.92 + i * 0.058, 3.06, 3.18, 0.735, 0.75, 0x111111)
    lathe(-0.3, 2.55, [(0.2, 0), (0.04, 0.05), (0.04, 0.45), (0.19, 0.48), (0.18, 0.54), (0, 0.55)], 0x5a2f28); table_lamp(0.25, 3.5, 1.2, watt=16, s=0.9); picture(-0.45, 2.05, 0.6, 0.8); picture(0.35, 2.15, 0.45, 0.45); floor_lamp(1.15, 3.2, 1.6, watt=20); rug(-0.2, 2.2, 1.9, 1.3, 0x33505e, 0xd8b26a); chair(1.05, 2.3, -0.9)
    cups(-0.95, -0.5, 3.5, 1.2, 3, (0xd8a24a, 0x9fb8a8))


def home11():
    shell(HOME, 0xdcd2bd, floor=0x9a7046)
    for i, (x, y, s) in enumerate(((-1.2, 3.4, 2.0), (-0.75, 3.5, 1.4), (1.2, 3.4, 2.2), (0.75, 3.55, 1.3), (-1.25, 2.3, 1.5), (1.25, 2.4, 1.2))): plant(x, y, 0, s, pot=rnd.choice((0xb5643f, 0xe8e0cf, 0x4a7a88)), leaf=rnd.choice((0x3f6b35, 0x4f7f42, 0x2f5a3a)), n=40, up=0.9)
    pendant(0, 2.3, 2.0, 0.3, kind='paper', watt=42, tone=STRAW); sofa(0, 2.9, 1.1, 0xcaa36a); table(0, 1.9, 0.7, 0.7, 0.4, round_=True)
    for x in (-0.6, 0.6): tube([(x, 3.5, 3.0), (x, 3.5, 2.35)], 0.006, 0x2a2a2a); plant(x, 3.5, 2.1, 0.8, up=-0.2)
    picture(0.0, 1.75, 0.8, 0.6)


def home12():
    shell(HOME, 0xcfc8ba, floor=0x7d6a50); mesh([(-1.5, 0, 3.0), (-1.5, 3.8, 3.0), (-1.5, 3.8, 1.9), (-1.5, 0, 1.9), (-0.6, 0, 3.0), (-0.6, 3.8, 3.0)], [(3, 2, 5, 4)], mat(0xd9d2c4, 0.9))
    for x, y, h, c in ((-0.9, 3.5, 1.0, 0xc8573a), (-0.45, 3.6, 0.8, 0x3f6f7d), (-1.1, 3.0, 0.7, 0xd8a24a)): box(x - 0.35, x + 0.35, y, y + 0.03, 0.05, h, 0xeee8da, yaw=0.12); box(x - 0.25, x + 0.22, y - 0.004, y, 0.15, h - 0.12, c)
    for s in (-1, 1): tube([(0.5 + s * 0.35, 2.5, 0), (0.5, 2.7, 1.9)], 0.018, 0xb98a55)
    tube([(0.5, 3.1, 0), (0.5, 2.7, 1.9)], 0.018, 0xb98a55); box(0.1, 0.9, 2.52, 2.55, 0.8, 1.6, 0xf2eee4); box(0.2, 0.75, 2.51, 2.52, 0.95, 1.3, 0x33505e); box(0.35, 0.8, 2.505, 2.51, 1.2, 1.5, 0xd8b26a)
    pendant(0.2, 1.9, 2.2, 0.2, 0x35302c, watt=40, tone=STRAW); table(1.1, 3.4, 0.7, 0.6, col=0x8d6a45); cups(0.8, 1.4, 3.4, 0.74, 5, (0xc8573a, 0xe8e0cf, 0x3f6f7d)); picture(1.0, 1.9, 0.6, 0.8)


def home13():                                                    # (an office: light tubes, binders)
    shell(HOME, 0xd9dad4, floor=0x6f7478, planks=False, skirt=0x8f9294)
    for y in (1.0, 2.6): box(-0.75, 0.75, y - 0.12, y + 0.12, 2.93, 2.97, 0xfff0dc, emit=5.5)
    light(0, 1.8, 2.8, 34, WHITE, 0.4); bookcase(-1.45, -0.1, 0.35, h=2.0, n=5, col=0xb9bcbd); table(0.6, 2.8, 1.5, 0.75, col=0xd9d2c4); box(0.35, 0.95, 2.95, 2.98, 0.92, 1.32, 0x141518); chair(0.55, 2.2, 3.3, col=0x2a2a2c, seat=0x33505e); picture(0.75, 1.9, 0.8, 0.8); plant(1.3, 3.45, 0, 1.5); table(-0.7, 1.7, 1.3, 0.7, col=0xd9d2c4); box(-1.0, -0.45, 1.8, 1.83, 0.9, 1.25, 0x141518)


def home14():                                                    # (a hall: coats, a lamp on the wall, the light of the next room)
    shell(HOME, 0xb8a27e, band=0x6f8a86); door(0.65, open_=True); door(-1.5 + 0.55); box(-0.35, 0.05, 3.74, 3.8, 1.7, 1.78, 0x6b4a30)
    for i in range(3): box(-0.36 + i * 0.15, -0.22 + i * 0.15, 3.62, 3.74, 0.85, 1.68, (0x33505e, 0x8b4a4f, 0x4f5a45)[i], soft=0.04, rough=1.0)
    ball(-0.15, 3.65, 2.25, 0.1, 0xffe6c0, emit=5); light(-0.15, 3.4, 2.25, 16, STRAW, 0.1); light(0.0, 1.6, 2.7, 14, STRAW, 0.15); lathe(0.0, 1.6, [(0.0, 2.8), (0.17, 2.86), (0.19, 2.98)], 0xfff1d8, thin=0.6, emit=1.8); rug(0.1, 2.2, 0.9, 2.6, 0x8a4a3a, 0xd8c4a0); picture(2.3, 1.8, 0.6, 0.8, wall='left'); box(1.1, 1.5, 1.6, 2.6, 0, 0.82, 0x6b4a30); table_lamp(1.3, 2.1, 0.82, watt=8)


def home15():                                                    # (a woven ryijy rug on the wall, two lamps)
    shell(HOME, 0xcdc3b0, floor=0x9a7046); w = 0.05
    for i in range(24):
        for j in range(30):
            q = math.hypot(i - 11.5, (j - 15) * 0.8); c = (0x7d2f2a, 0xc8573a, 0xd8a24a, 0x5a3a48, 0x33505e)[int(q / 2.6 + rnd.uniform(0, 0.9)) % 5]
            box(-0.6 + i * w, -0.6 + (i + 1) * w, 3.76, 3.79 + 0, 0.95 + j * w, 0.95 + (j + 1) * w, c, 1.0)
    sofa(0, 3.0, 1.9, 0xb9ae98); floor_lamp(-1.22, 3.1, 1.6, watt=24); floor_lamp(1.22, 3.1, 1.5, watt=18); table(0, 1.9, 1.0, 0.6, 0.42, 0xb98a55); cups(-0.3, 0.3, 1.9, 0.42, 3, (0x4a7a88, 0xe8e0cf)); rug(0, 1.9, 2.0, 1.4, 0xe0d6c2, 0x9a8a72)


def shop_shelves(x0, x1, zs, tones, R=SHOP, per=9, col=0x6b4a30, lit=True):
    d = R['d']
    for z in zs:
        box(x0, x1, d - 0.35, d, z, z + 0.03, col); cups(x0 + 0.05, x1 - 0.05, d - 0.18, z + 0.03, int((x1 - x0) * per), tones)
        if lit: box(x0, x1, d - 0.05, d - 0.03, z - 0.02, z, 0xffd9a8, emit=3)


def shop0():                                                     # (a café)
    shell(SHOP, 0x7b8d83, floor=0x8a5f38, band=0x5b4334); box(-2.9, 0.9, 3.4, 4.0, 0, 1.1, 0x5b4334); box(-2.95, 0.95, 3.35, 4.05, 1.1, 1.14, 0xd9d2c4, 0.15); box(-0.9, 0.8, 3.45, 3.9, 1.14, 1.5, 0xe6f0ee, 0.02, glass=0.9)
    cups(-0.8, 0.7, 3.65, 1.14, 9, (0xb98a55, 0xd8a24a, 0x8b4a2f)); shop_shelves(-2.8, 0.8, (1.6, 2.0, 2.4), (0xe8e0cf, 0xf4efe4, 0x4a7a88, 0xb5643f)); box(-2.3, -1.6, 3.5, 3.95, 1.14, 1.6, 0xb9bcbd, 0.15, metal=0.9)
    for i in range(5): pendant(-2.4 + i * 0.8, 3.3, 2.05, 0.15, 0x35302c, watt=15)
    for x, y in ((1.7, 1.8), (2.3, 3.6), (-1.6, 1.7), (0.1, 1.6)): table(x, y, 0.65, 0.65, round_=True); chair(x - 0.5, y, 1.6); chair(x + 0.5, y, -1.6); lathe(x, y, [(0, 0.74), (0.03, 0.74), (0.03, 0.8), (0, 0.81)], 0xffc070, emit=9)
    pendant(1.9, 2.4, 2.1, 0.25, 0xd9a13c, watt=26); box(1.3, 2.7, 4.95, 5.0, 1.3, 2.3, 0x23282a); [box(1.4, 1.4 + rnd.uniform(0.5, 1.1), 4.94, 4.95, z, z + 0.05, 0xe9e2d4) for z in (2.1, 1.95, 1.8, 1.65, 1.5)]


def shop1():                                                     # (books)
    shell(SHOP, 0xb9a27c, floor=0x9a7046); [bookcase(-3.0 + i * 1.2, -1.8 + i * 1.2, 0.32, h=2.6, n=7, R=SHOP) for i in range(5)]
    for s in (-1, 1):
        for i in range(3): x = s * 2.85; box(x - 0.15, x + 0.15, 1.0 + i * 1.15, 2.05 + i * 1.15, 0, 2.4, 0x6b4a30); [[box(x - s * 0.17 - 0.02, x - s * 0.17 + 0.02, 1.03 + i * 1.15 + j * 0.05, 1.07 + i * 1.15 + j * 0.05, z, z + rnd.uniform(0.2, 0.28), rnd.choice((0x7d2f2a, 0x2f4a63, 0xd9cdb4, 0x4e6b4a, 0xb98a3c))) for j in range(20)] for z in (0.1, 0.45, 0.8, 1.15, 1.5, 1.85)]
    for x, y in ((-1.1, 2.6), (1.0, 2.9), (0.0, 1.4)):
        table(x, y, 1.3, 0.8, 0.8, col=0x8d6a45)
        for i in range(8): box(-0.09, 0.09, -0.12, 0.12, 0, rnd.uniform(0.03, 0.2), rnd.choice((0x7d2f2a, 0x2f4a63, 0xd9cdb4, 0xc7694a, 0xd8a24a)), at=(x - 0.5 + (i % 4) * 0.33, y - 0.2 + (i // 4) * 0.38, 0.8), yaw=rnd.uniform(-0.2, 0.2))
    for x in (-1.6, 0, 1.6): pendant(x, 2.4, 2.2, 0.24, 0x2f5a4a, watt=38)


def shop2():                                                     # (a bakery)
    shell(SHOP, 0xe0d3b8, floor=0x7d7467, planks=False, band=0xf0ece0); box(-2.6, 2.0, 2.9, 3.5, 0, 0.85, 0x9a6b3e); box(-2.6, 2.0, 2.95, 3.45, 0.85, 1.3, 0xe6f0ee, 0.02, glass=0.92); box(-2.65, 2.05, 2.85, 3.55, 1.3, 1.34, 0xd9d2c4, 0.2)
    def loaves(x0, x1, y, z, n):
        for i in range(n): x = x0 + (x1 - x0) * (i + 0.5) / n; ball(x, y + rnd.uniform(-0.03, 0.03), z + 0.06, rnd.uniform(0.08, 0.13), rnd.choice((0xb0713a, 0x8a4f26, 0xc98d4e, 0x5f3a22)), sq=0.55, rough=0.8)
    loaves(-2.5, 1.9, 3.2, 0.87, 18)
    for z in (1.15, 1.55, 1.95): box(-2.6, 2.0, 4.6, 5.0, z, z + 0.04, 0x9a6b3e); loaves(-2.5, 1.9, 4.8, z + 0.04, 17); box(-2.6, 2.0, 4.58, 4.6, z - 0.025, z, 0xffcf90, emit=3)
    for i in range(4): pendant(-2.0 + i * 1.2, 3.1, 2.15, 0.19, 0xf1ead8, watt=22, tone=STRAW)
    table(2.4, 1.8, 0.7, 0.7, round_=True); chair(2.0, 1.5, 2.5); picture(2.5, 1.9, 0.7, 0.9, R=SHOP); box(-1.4, 1.0, 4.96, 5.0, 2.35, 2.8, 0x2f4a45)


def shop3():                                                     # (coloured glass and bowls on lit shelves)
    shell(SHOP, 0xd3cfc4, floor=0xb08a5c); T = (0x3f8f9a, 0xd8843a, 0x7fae6a, 0xc94f4a, 0xe8e0cf, 0x5a6fa8, 0xd8b24a, 0x9ac4c0)
    for x0, x1 in ((-2.9, -1.1), (-0.9, 0.9), (1.1, 2.9)): box(x0, x1, 4.6, 4.98, 0, 0.5, 0xf0ebdf); shop_shelves(x0, x1, (0.75, 1.15, 1.55, 1.95, 2.35), T, per=8, col=0xf0ebdf)
    for x, y in ((-1.6, 2.3), (1.4, 2.5), (0, 3.4), (-0.2, 1.3)): box(x - 0.45, x + 0.45, y - 0.3, y + 0.3, 0, 0.85, 0xf0ebdf); cups(x - 0.4, x + 0.4, y, 0.85, 5, T)
    for i in range(6): x = -2.5 + i; box(x - 0.05, x + 0.05, 2.2, 2.3, 2.75, 2.95, 0x2a2a2c); ball(x, 2.25, 2.72, 0.04, 0xffe6c0, emit=20); light(x, 2.3, 2.6, 14, WHITE, 0.05)


# ------------------------------------------------------------------ what stands in the window: seen twice, by the room's light behind it and by the sky's before it
def drape(x0, x1, z0, z1, folds, deep, y=0.0, col=0xe9e2d4, gather=0.0, thin=0.75, wave=0.0):
    nx, nz = 160, 60; v, f = [], []
    for j in range(nz + 1):
        t = j / nz; z = z1 + (z0 - z1) * t; pull = gather * math.exp(-((t - 0.62) / 0.13) ** 2)
        for i in range(nx + 1):
            s = i / nx; X = x0 + (x1 - x0) * s; X = X + ((x0 if gather > 0 else x1) - X) * abs(pull) if gather else X
            v.append((X + 0.01 * math.sin(s * folds * 2.3 + t * 3), y + deep * (0.5 + 0.5 * t) * math.sin(s * folds * math.tau + 1.3 * math.sin(t * 2.0 + s * 9)), z + wave * math.sin(s * folds * math.tau * 0.5) * (t > 0.97)))
    for j in range(nz):
        for i in range(nx): k = j * (nx + 1) + i; f.append((k, k + 1, k + nx + 2, k + nx + 1))
    mesh(v, f, mat(col, 1.0, thin=thin), smooth=True)


def cloth0(): drape(-0.78, -0.4, 0, 1.5, 5, 0.028); drape(0.4, 0.78, 0, 1.5, 5, 0.028)                             # (two at the sides)
def cloth1(): drape(-0.78, -0.05, 0, 1.5, 8, 0.026, gather=0.45); drape(0.05, 0.78, 0, 1.5, 8, 0.026, gather=-0.45)   # (tied back)
def cloth2(): drape(-0.76, 0.76, 0, 1.5, 15, 0.02, thin=0.95, col=0xf6f2ea)                                          # (a thin one drawn right over)
def cloth3():                                                                                                        # (a blind, its cord; short curtains under it)
    drape(-0.76, 0.76, 0.98, 1.5, 0, 0.0, thin=0.6, col=0xe0d3b8)
    for z in (0.98, 1.1, 1.22, 1.34): box(-0.76, 0.76, -0.012, 0.004, z, z + 0.012, 0xb9a27c)


def flowers(x, z, s, col, n=26):
    for i in range(n): a, r = rnd.uniform(0, math.tau), rnd.uniform(0, 0.13) * s; ball(x + math.cos(a) * r, -0.03 - rnd.uniform(0, 0.05), z + math.sin(a) * r * 0.7, 0.016 * s, col, thin=0.4)


def sill0(): plant(-0.38, 0, 0, 0.75); plant(0.05, 0, 0, 0.6, pot=0xe8e0cf, leaf=0x4f7f42); flowers(0.05, 0.32, 1.0, 0xe88a90); plant(0.42, 0, 0, 0.8, pot=0x4a7a88)
def sill1():                                                                                                          # (seven candles on an arch: the electric one of every Nordic window in December)
    for i in range(7):
        x = (i - 3) * 0.105; h = 0.26 - 0.022 * (i - 3) ** 2; box(x - 0.011, x + 0.011, -0.011, 0.011, 0.03, 0.06 + h, 0x9a5a34); box(x - 0.009, x + 0.009, -0.009, 0.009, 0.06 + h, 0.13 + h, 0xf4efe4); ball(x, 0, 0.155 + h, 0.014, 0xffd090, sq=1.7, emit=60)
    for s in (-1, 1): tube([(0, 0, 0.3)] + [(s * (0.33 * math.sin(a)), 0, 0.3 * math.cos(a) + 0.02) for a in [i / 14 * math.pi / 2 for i in range(15)]], 0.012, 0x9a5a34)
    box(-0.36, 0.36, -0.03, 0.03, 0, 0.03, 0x9a5a34)
def sill2(): table_lamp(-0.18, 0, 0, body=0xe8e0cf, watt=6, s=1.35); plant(0.32, 0, 0, 0.7)
def sill3(): [lathe(x, 0, [(0, 0), (r, 0), (r * 1.15, h * 0.45), (r * 0.4, h * 0.8), (r * 0.55, h)], c, 24, 0.1, thin=0.75) for x, r, h, c in ((-0.42, 0.06, 0.3, 0x3f8f9a), (-0.24, 0.045, 0.2, 0xd8843a), (0.02, 0.075, 0.24, 0x7fae6a), (0.26, 0.05, 0.34, 0xc94f4a), (0.44, 0.06, 0.18, 0x5a6fa8))]
def sill4():                                                                                                          # (an orchid and a pile of books)
    lathe(-0.25, 0, [(0, 0), (0.07, 0), (0.09, 0.14), (0, 0.14)], 0xe8e0cf); P = [(-0.25, 0, 0.12), (-0.24, 0, 0.35), (-0.16, 0, 0.52), (-0.02, 0, 0.58), (0.1, 0, 0.54)]; tube(P, 0.006, 0x4f6b3a)
    for x, z in ((-0.2, 0.5), (-0.1, 0.575), (0.0, 0.585), (0.09, 0.55)):
        for i in range(5): a = i / 5 * math.tau; ball(x + math.cos(a) * 0.026, -0.02, z + math.sin(a) * 0.026, 0.022, 0xf0c8dc, thin=0.6)
    for s in (-1, 1): tube([(-0.25, 0, 0.13), (-0.25 + s * 0.12, 0, 0.2), (-0.25 + s * 0.22, 0, 0.14)], 0.022, 0x3f6b35, thin=0.3)
    for i in range(5): box(-0.13 + rnd.uniform(-0.02, 0.02), 0.12, -0.08, 0.08, i * 0.035, i * 0.035 + 0.032, rnd.choice((0x7d2f2a, 0x2f4a63, 0xd9cdb4, 0x4e6b4a)), at=(0.35, 0, 0))
def sill5():                                                                                                          # (a cat asleep between two pots)
    ball(0.05, 0, 0.1, 0.13, 0x2a2624, sq=0.8, rough=1.0); ball(-0.06, 0, 0.1, 0.11, 0x2a2624, sq=0.85, rough=1.0); ball(-0.2, 0, 0.13, 0.068, 0x2a2624, rough=1.0)
    for s in (-1, 1): mesh([(-0.2 + s * 0.055, -0.02, 0.16), (-0.2 + s * 0.012, -0.02, 0.19), (-0.2 + s * 0.05, 0, 0.225)], [(0, 1, 2)], mat(0x2a2624))
    tube([(0.16, 0, 0.04), (0.27, 0, 0.03), (0.33, 0, 0.05), (0.36, 0, 0.1)], 0.018, 0x2a2624); plant(0.52, 0, 0, 0.7); plant(-0.5, 0, 0, 0.55, pot=0x4a7a88)
def sill6():                                                                                                          # (bulbs on a cord, hung in the window)
    for i in range(13): t = i / 12; ball(-0.62 + 1.24 * t, 0, 0.62 - 0.55 * t * (1 - t) * 1.6 + 0.01 * (i % 2), 0.017, 0xffcf90, emit=45)
    tube([(-0.68 + 1.36 * i / 24, 0, 0.645 - 0.55 * (i / 24) * (1 - i / 24) * 1.6) for i in range(25)], 0.004, 0x2a2a2a)
def sill7():                                                                                                          # (a paper star with a lamp in it)
    v = [(0, -0.05, 0.42), (0, 0.05, 0.42)] + [((0.24 if i % 2 == 0 else 0.095) * math.sin(i / 14 * math.tau), 0, 0.42 + (0.24 if i % 2 == 0 else 0.095) * math.cos(i / 14 * math.tau)) for i in range(14)]
    mesh(v, [(0, 2 + i, 2 + (i + 1) % 14) for i in range(14)] + [(1, 2 + (i + 1) % 14, 2 + i) for i in range(14)], mat(0xffe0a8, thin=0.9, emit=1.6)); light(0, 0, 0.42, 2.5, STRAW, 0.03); tube([(0, 0, 0.66), (0, 0, 0.72)], 0.004, 0x2a2a2a)


# ------------------------------------------------------------------ taking them
S = None


def clean():
    global S, MATS
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS = {}; S = bpy.context.scene
    S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.cycles.sample_clamp_indirect = 4
    S.view_settings.view_transform = 'Raw'; S.render.image_settings.file_format = 'OPEN_EXR'; S.render.image_settings.color_depth = '16'; S.render.image_settings.color_mode = 'RGBA'
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0.0


def take(name, w, h, eye, half, px, samples):
    """From `eye` metres before the window's wall, the picture's edges on that wall `half` to each side."""
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); S.collection.objects.link(o); o.location = (0, -eye, h); o.rotation_euler = (math.pi / 2, 0, 0)
    c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 36; c.lens = 36 * eye / (2 * half); c.clip_start = 0.05; S.camera = o
    S.render.resolution_x, S.render.resolution_y = px; S.cycles.samples = samples; S.render.filepath = os.path.join(WORK, name + '.exr'); bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(S.render.filepath); a = np.array(im.pixels[:], np.float32).reshape(px[1], px[0], 4)[::-1]; bpy.data.images.remove(im)
    return a


def shown(a, k):                                                   # (light to paint, its brightest parts rolled off)
    x = 1 - np.exp(-np.maximum(a[..., :3], 0) * k); x = np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)
    return x


def half(a): return (a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4


def save(name, a): np.save(os.path.join(WORK, name + '.npy'), a.astype(np.float32)); Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(WORK, name + '.png'))


G = globals()
JOBS = [f'home{i}' for i in range(16)] + [f'shop{i}' for i in range(4)] + [f'cloth{i}' for i in range(4)] + [f'sill{i}' for i in range(8)]
for name in JOBS:
    if ONLY and name not in ONLY: continue
    if not ONLY and os.path.exists(os.path.join(WORK, name + '.npy')): continue
    rnd.seed(name); kind = name.rstrip('0123456789')
    if kind in ('home', 'shop'):
        R = HOME if kind == 'home' else SHOP; clean(); G[name]()
        a = take(name, 0, R['h'] / 2, R['cam'], R['w'] / 2, (512 * (2 if kind == 'shop' else 1), 512), 72)
        lum = float(np.mean(1 - np.exp(-a[..., :3] * 1.0))); k = 0.27 / max(0.02, lum)            # (every room about as bright as the others)
        save(name, half(shown(a, min(3.0, max(0.4, k)))))
    else:
        wide = kind == 'sill'; px = (512, 256) if wide else (512, 512); hx, mid = (0.7, 0.35) if wide else (0.75, 0.75); L = []
        for behind in (True, False):
            clean(); rnd.seed(name); G[name](); S.render.film_transparent = True
            if not behind:                                          # (the sky before it: soft, and nothing of its own lamps)
                for m in bpy.data.materials:
                    b = m.node_tree.nodes.get('Principled BSDF'); b.inputs['Emission Strength'].default_value = 0
                for l in bpy.data.lights: l.energy = 0
            d = bpy.data.lights.new('s', 'AREA'); d.size = 3.0; d.energy = 260 if behind else 120; q = bpy.data.objects.new('s', d); S.collection.objects.link(q)
            q.location = (0.5, 2.6 if behind else -3.0, mid + 0.9); q.rotation_euler = ((-math.pi / 2 - 0.3) if behind else (math.pi / 2 - 0.3), 0, 0)
            L.append(take(name + ('b' if behind else 'f'), 0, mid, 4.0, hx, px, 96))
        b, f = L; al = f[..., 3]; g = lambda a: np.mean(a[..., :3], -1)
        save(name, half(np.dstack([np.clip(shown(np.repeat(g(b)[..., None], 3, -1), 1.0)[..., 0], 0, 1), al, np.clip(shown(np.repeat(g(f)[..., None], 3, -1), 1.0)[..., 0], 0, 1)])))
    print('ROOM', name, flush=True)

A = np.zeros((1024, 2048, 3), np.float32)
def put(name, x, y):
    f = os.path.join(WORK, name + '.npy')
    if os.path.exists(f): a = np.load(f); A[y:y + a.shape[0], x:x + a.shape[1]] = a
for i in range(16): put(f'home{i}', i % 8 * 256, i // 8 * 256)
for i in range(4): put(f'shop{i}', i * 512, 512)
for i in range(4): put(f'cloth{i}', i * 256, 768)
for i in range(8): put(f'sill{i}', 1024 + i % 4 * 256, 768 + i // 4 * 128)
g = np.clip(A[768:, :, 1], 0, 1); A[768:, :, 1] = np.where(g <= 0.0031308, g * 12.92, 1.055 * np.power(g, 1 / 2.4) - 0.055)      # (the card reads the picture as light: the cover too)
im = Image.fromarray((np.clip(A, 0, 1) * 255 + 0.5).astype(np.uint8))
im.save(os.path.join(OUT, 'rooms.webp'), quality=84, method=6); im.resize((1024, 512), Image.BOX).save(os.path.join(OUT, 'rooms-s.webp'), quality=84, method=6)
im.save(os.path.join(WORK, 'rooms.png'))
print('ROOMS', os.path.getsize(os.path.join(OUT, 'rooms.webp')) // 1024, 'KB', os.path.getsize(os.path.join(OUT, 'rooms-s.webp')) // 1024, 'KB')
