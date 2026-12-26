"""The yards one looks into through the gateways of Riga's Old Town (26 Dec 2026, Martin, of twenty ideas for the city: "open gateways into lit courtyards"): two yards built in
Blender (a galleried house with ivy, a timbered one over a vaulted cellar; a side with a stair, one of old brick; setts; a table under a vine, a lime in a tub of stones, a bicycle by
barrels) and photographed square on, each wall once under the sky alone and once by its lamps alone. No yard stands in the game: src/world/riga/oldtown.js draws a flat arch on
the wall whose program looks into a passage and a yard made of these pictures, so a gateway costs some thirty triangles and one picture for all of them.

    /path/to/python-with-bpy tools/riga/blender/courtyard.py [only=back0,...]      (bpy==5.3.1, a minute) -> public/data/riga/bake/courtyard.webp

The picture is 1024 x 1024 (SPOTS below, which oldtown.js knows too). Walls, floor, passage: the colours under the sky, and in the alpha what the lamps give, 0.2 none to 1. The
three things that stand in the yard: their colours, and in the alpha 1 where they are, 0 where one looks past.
"""
import math
import os
import random
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '..', 'public', 'data', 'riga', 'bake', 'courtyard.webp')
TMP = os.environ.get('YARD_TMP', '/tmp/yard')
W, D, H = 9.0, 8.0, 6.75                                         # m: the yard's width, depth, and as much of its height as is ever seen
TW, TD = 2.8, 4.0                                                # the passage: width and length
SIZE = 1024
# name: (x, y from the top, width, height in dots, metres wide, metres high)
SPOTS = {'back0': (0, 0, 512, 384, W, H), 'back1': (512, 0, 512, 384, W, H), 'left': (0, 384, 384, 320, D, H), 'right': (384, 384, 384, 320, D, H), 'vault': (768, 384, 256, 320, TD, 5.0),
         'floor': (0, 704, 384, 320, W, D), 'tree': (384, 704, 224, 320, 3.5, 5.0), 'table': (608, 704, 224, 320, 3.5, 5.0), 'bike': (832, 704, 192, 320, 3.0, 5.0)}

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
R = random.Random(5)
lin = lambda h: tuple((((h >> s) & 255) / 255) ** 2.2 for s in (16, 8, 0))


# ---------------------------------------------------------------- stuff (the game's own axes: x right, y up, d away from the street; Blender's x, y = d, z = up)
MATS = {}


def mat(kind, col, glow=0.0):
    key = kind, col, glow
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(str(key)); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(q for q in n if q.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = 0.85
    c = (*lin(col), 1)
    at = n.new('ShaderNodeTexCoord').outputs['Object']
    def mix(f, a, q):
        x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'
        l.new(f, x.inputs[0]); x.inputs[6].default_value = a if isinstance(a, tuple) else (0, 0, 0, 1); x.inputs[7].default_value = q
        if not isinstance(a, tuple): l.new(a, x.inputs[6])
        return x.outputs[2]
    def noise(s, d=4):
        x = n.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = s; x.inputs['Detail'].default_value = d; l.new(at, x.inputs['Vector']); return x.outputs['Fac']
    def ramp(f, a, q):
        x = n.new('ShaderNodeMapRange'); x.inputs[1].default_value = a; x.inputs[2].default_value = q; l.new(f, x.inputs[0]); return x.outputs[0]
    dark = lambda q: tuple(v * q for v in c[:3]) + (1,)
    if kind == 'plaster': out = mix(ramp(noise(2.2), 0.42, 0.75), mix(ramp(noise(14), 0.4, 0.7), c, dark(0.9)), dark(0.78))
    elif kind == 'stone' or kind == 'setts' or kind == 'brick':
        if kind == 'brick':
            t = n.new('ShaderNodeTexBrick'); t.inputs['Scale'].default_value = 1; t.inputs['Brick Width'].default_value = 0.27; t.inputs['Row Height'].default_value = 0.082; t.inputs['Mortar Size'].default_value = 0.009
            t.inputs['Color1'].default_value = c; t.inputs['Color2'].default_value = dark(0.62); t.inputs['Mortar'].default_value = (*lin(0xb9ab9b), 1)
            # (a wall's own way round: its width, then its height)
            sp, cb, ad = n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeCombineXYZ'), n.new('ShaderNodeMath')
            l.new(at, sp.inputs[0]); l.new(sp.outputs[0], ad.inputs[0]); l.new(sp.outputs[1], ad.inputs[1]); l.new(ad.outputs[0], cb.inputs[0]); l.new(sp.outputs[2], cb.inputs[1]); l.new(cb.outputs[0], t.inputs['Vector'])
            out = t.outputs['Color']
        else:
            v = n.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 7.0 if kind == 'setts' else 2.6; v.inputs['Randomness'].default_value = 0.55 if kind == 'setts' else 0.85; l.new(at, v.inputs['Vector'])
            q = n.new('ShaderNodeTexVoronoi'); q.inputs['Scale'].default_value = v.inputs['Scale'].default_value; q.inputs['Randomness'].default_value = v.inputs['Randomness'].default_value; l.new(at, q.inputs['Vector'])
            hv = n.new('ShaderNodeSeparateColor'); l.new(q.outputs['Color'], hv.inputs[0])
            out = mix(ramp(v.outputs['Distance'], 0.09, 0.02), mix(hv.outputs[0], c, dark(0.6)), dark(0.3))
    elif kind == 'wood': out = mix(ramp(noise(9), 0.35, 0.7), c, dark(0.6))
    else: out = None
    if out: l.new(out, b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = c
    if glow: b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = glow
    MATS[key] = m; m['glow'] = glow
    return m


GROUPS = {}


def mesh(group, verts, faces, m, smooth=False):
    me = bpy.data.meshes.new('m'); me.from_pydata([(x, d, y) for x, y, d in verts], [], faces); me.update()
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new('o', me); o.data.materials.append(m); S.collection.objects.link(o); GROUPS.setdefault(group, []).append(o)
    return o


def box(g, x0, x1, y0, y1, d0, d1, m):
    v = [(x, y, d) for x in (x0, x1) for y in (y0, y1) for d in (d0, d1)]
    mesh(g, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)


def tube(g, P, r, m, n=6):
    v, f = [], []
    for i, p in enumerate(P):
        a, b = np.array(P[max(0, i - 1)], float), np.array(P[min(len(P) - 1, i + 1)], float)
        t = (b - a) / (np.linalg.norm(b - a) or 1)
        s = np.cross(t, (0, 1, 0) if abs(t[1]) < 0.9 else (1, 0, 0)); s /= np.linalg.norm(s); q = np.cross(t, s)
        v += [tuple(np.array(p) + (s * math.cos(2 * math.pi * j / n) + q * math.sin(2 * math.pi * j / n)) * (r[i] if isinstance(r, list) else r)) for j in range(n)]
        if i: f += [((i - 1) * n + j, (i - 1) * n + (j + 1) % n, i * n + (j + 1) % n, i * n + j) for j in range(n)]
    mesh(g, v, f, m, True)


def turned(g, x, d, prof, m, n=16):
    v = [(x + r * math.cos(2 * math.pi * j / n), y, d + r * math.sin(2 * math.pi * j / n)) for r, y in prof for j in range(n)]
    mesh(g, v, [((i - 1) * n + j, (i - 1) * n + (j + 1) % n, i * n + (j + 1) % n, i * n + j) for i in range(1, len(prof)) for j in range(n)], m, True)


def leaves(g, spots, size, cols):
    """A quad a leaf, each its own way round."""
    by = {}
    for x, y, d in spots:
        a, b = R.uniform(0, 6.28), R.uniform(-0.8, 0.8); s = size * R.uniform(0.7, 1.3)
        u = np.array((math.cos(a), math.sin(a), b * 0.5)) * s; w = np.array((-math.sin(a), math.cos(a), R.uniform(-0.6, 0.6))) * s * 0.7
        V, F = by.setdefault(R.choice(cols), ([], []))
        p = np.array((x, y, d)); n = len(V); V += [tuple(p - u), tuple(p - w), tuple(p + u), tuple(p + w)]; F.append((n, n + 1, n + 2, n + 3))
    for c, (V, F) in by.items(): mesh(g, V, F, mat('leaf', c))


# a wall's own frame: at(u along it, y, out of it) -> the yard's x, y, d
FACES = {'back': lambda u, y, o: (u - W / 2, y, D - o), 'left': lambda u, y, o: (-W / 2 + o, y, u), 'right': lambda u, y, o: (W / 2 - o, y, D - u)}


def slab(g, at, u0, u1, y0, y1, o0, o1, m):
    v = [at(u, y, o) for u in (u0, u1) for y in (y0, y1) for o in (o0, o1)]
    mesh(g, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)


WHITE, OAK, SLATE, IRON = 0xe9e1d2, 0x6d4a34, 0x3c3a44, 0x25242a
GREENS = (0x4f7440, 0x61894a, 0x3f6238, 0x779b55, 0x55803f)


def window(g, at, u, y, w=0.95, h=1.5, lit=False, frame=WHITE, shutters=None, flowers=None):
    slab(g, at, u - w / 2 - 0.12, u + w / 2 + 0.12, y - 0.1, y + h + 0.12, -0.02, 0.05, mat('plaster', frame))
    slab(g, at, u - w / 2, u + w / 2, y, y + h, 0.0, 0.056, mat('pane', 0xf2c78a, 1.5) if lit else mat('pane', 0x39414f))
    if lit:                                                      # (curtains drawn aside, a lamp's shade further in)
        for q in (-1, 1): slab(g, at, *sorted((u + q * w / 2, u + q * w * 0.31)), y, y + h, 0.05, 0.062, mat('pane', 0xe0a566, 1.0))
        slab(g, at, u + w * 0.05, u + w * 0.24, y + h * 0.42, y + h * 0.56, 0.05, 0.06, mat('pane', 0xffe9c0, 2.4))
    for a in (-w / 2 + 0.03, 0, w / 2 - 0.03): slab(g, at, u + a - 0.03, u + a + 0.03, y, y + h, 0.05, 0.08, mat('paint', WHITE))
    for a in (0.03, h * 0.62, h - 0.03): slab(g, at, u - w / 2, u + w / 2, y + a - 0.025, y + a + 0.025, 0.05, 0.08, mat('paint', WHITE))
    slab(g, at, u - w / 2 - 0.17, u + w / 2 + 0.17, y - 0.15, y - 0.08, 0, 0.15, mat('stone', 0xb8aea2))
    if shutters:
        for s in (-1, 1):
            a = u + s * (w / 2 + 0.14 + 0.24)
            slab(g, at, a - 0.24, a + 0.24, y - 0.02, y + h + 0.02, 0.03, 0.08, mat('wood', shutters))
            for q in range(7): slab(g, at, a - 0.18, a + 0.18, y + 0.1 + q * h / 7.6, y + 0.16 + q * h / 7.6, 0.08, 0.1, mat('wood', shutters))
    if flowers:
        slab(g, at, u - w / 2, u + w / 2, y - 0.08, y + 0.1, 0.1, 0.3, mat('wood', 0x7a5136))
        leaves(g, [at(u + R.uniform(-w / 2, w / 2), y + 0.1 + R.uniform(-0.1, 0.16), R.uniform(0.12, 0.36)) for _ in range(90)], 0.05, GREENS)
        leaves(g, [at(u + R.uniform(-w / 2, w / 2), y + 0.12 + R.uniform(-0.06, 0.2), R.uniform(0.2, 0.4)) for _ in range(60)], 0.04, flowers)


def door(g, at, u, w, h, col, y0=0.0, arch=True):
    n = 12
    P = [(u - w / 2, y0), (u - w / 2, h - w / 2 if arch else h)] + ([(u - w / 2 * math.cos(math.pi * i / n), h - w / 2 + w / 2 * math.sin(math.pi * i / n)) for i in range(1, n)] if arch else []) + [(u + w / 2, h - w / 2 if arch else h), (u + w / 2, y0)]
    big = [(u + (a - u) * (1 + 0.4 / w), y0 + (b - y0) * (1 + 0.2 / h)) for a, b in P]
    for q, o, m in ((big, 0.11, mat('stone', 0xb0a498)), (P, 0.13, mat('wood', col))): mesh(g, [at(a, b, o) for a, b in q] + [at(a, b, 0) for a, b in q], [tuple(range(len(q)))] + [(i, (i + 1) % len(q), len(q) + (i + 1) % len(q), len(q) + i) for i in range(len(q))], m)
    for i in range(1, 6): slab(g, at, u - w / 2 + i * w / 6 - 0.008, u - w / 2 + i * w / 6 + 0.008, y0, h - w * (0.3 if arch else 0), 0.13, 0.138, mat('paint', 0x2a2019))
    for q in (0.35, h - w * 0.75): slab(g, at, u - w / 2 + 0.04, u + w / 2 - 0.1, y0 + q, y0 + q + 0.05, 0.135, 0.145, mat('paint', IRON))


LAMPS = {}


def lantern(g, at, u, y, power=60):
    slab(g, at, u - 0.02, u + 0.02, y + 0.2, y + 0.24, 0, 0.3, mat('paint', IRON))
    slab(g, at, u - 0.08, u + 0.08, y - 0.14, y + 0.12, 0.2, 0.36, mat('pane', 0xffd48a, 9.0)); slab(g, at, u - 0.11, u + 0.11, y + 0.12, y + 0.17, 0.17, 0.39, mat('paint', IRON))
    x, q, d = at(u, y - 0.05, 0.5)
    L = bpy.data.lights.new('l', 'POINT'); L.energy = power; L.color = (1, 1, 1); L.shadow_soft_size = 0.12
    o = bpy.data.objects.new('l', L); o.location = (x, d, q); S.collection.objects.link(o); LAMPS.setdefault(g, []).append(o)


def ivy(g, at, u0, u1, top, many, foot=0.0, cols=GREENS):
    P = []
    for _ in range(many):
        u, y = R.uniform(u0, u1), foot + (top - foot) * R.random() ** 0.8
        edge = (top - foot) * (0.55 + 0.25 * math.sin(u * 2.1 + 1) + 0.2 * math.sin(u * 5.3)) + foot
        if y > edge or abs((u - u0) / (u1 - u0) - 0.5) > 0.5 - 0.12 * math.sin(y * 2.7) ** 2: continue
        P.append(at(u, y, R.uniform(0.03, 0.2)))
    leaves(g, P, 0.075, cols)


# ---------------------------------------------------------------- the walls
def yard():
    b = FACES['back']
    g = 'back0'                                                  # the galleried house
    slab(g, b, 0, W, 0, H, -0.3, 0, mat('plaster', 0xe2b878)); slab(g, b, 0, W, 0, 0.55, -0.1, 0.07, mat('stone', 0x9a9088))
    for i, u in enumerate((1.1, 5.7, 7.7)): window(g, b, u, 1.05, lit=i != 0, flowers=(0xd23d50, 0xe0566a) if i == 1 else None)
    door(g, b, 3.4, 1.35, 2.45, 0x4d6a58); lantern(g, b, 4.45, 2.35, 55)
    for i, u in enumerate((1.1, 3.3, 5.6, 7.8)): window(g, b, u, 3.95, h=1.55, lit=i in (1, 3))
    for u in (0.1, 2.25, 4.55, 6.75, 8.85): slab(g, b, u - 0.07, u + 0.07, 0, 6.6, 1.1, 1.24, mat('wood', OAK))
    slab(g, b, 0, W, 3.05, 3.2, 0, 1.3, mat('wood', 0x7a563c)); slab(g, b, 0, W, 4.12, 4.2, 1.12, 1.22, mat('wood', OAK)); slab(g, b, 0, W, 3.32, 3.38, 1.14, 1.2, mat('wood', OAK))
    for i in range(60): slab(g, b, 0.15 + i * 0.148, 0.2 + i * 0.148, 3.35, 4.13, 1.15, 1.19, mat('wood', OAK))
    for u in (2.25, 4.55, 6.75):
        for s in (-1, 1): mesh(g, [b(u + s * 0.05, 2.5, 1.15), b(u + s * 0.12, 2.5, 1.15), b(u + s * 0.6, 3.05, 1.15), b(u + s * 0.5, 3.05, 1.15)], [(0, 1, 2, 3)], mat('wood', OAK))
    for u in (1.2, 3.4, 5.65): leaves(g, [b(u + R.uniform(-0.75, 0.75), 4.15 + R.uniform(-0.28, 0.14), 1.2 + R.uniform(0.0, 0.2)) for _ in range(170)], 0.05, GREENS); leaves(g, [b(u + R.uniform(-0.75, 0.75), 4.18 + R.uniform(-0.26, 0.16), 1.3 + R.uniform(0, 0.12)) for _ in range(110)], 0.045, (0xd23d50, 0xe58a9c, 0xc02f48))
    ivy(g, b, 6.6, 9.0, 6.6, 3600)
    g = 'back1'                                                  # the timbered one over its cellar
    slab(g, b, 0, W, 0, H, -0.3, 0, mat('plaster', 0xe9dcc6)); slab(g, b, 0, W, 0, 2.95, -0.1, 0.04, mat('stone', 0xa89c8e))
    door(g, b, 5.9, 2.0, 2.35, 0x5e4130); door(g, b, 2.0, 1.05, 2.2, 0x7d3b36); lantern(g, b, 3.05, 2.3, 60); lantern(g, b, 7.6, 2.3, 40); window(g, b, 4.0, 1.15, 0.7, 0.95, True)
    slab(g, b, 0, W, 2.95, 3.2, 0, 0.2, mat('wood', OAK)); slab(g, b, 0, W, 5.95, 6.12, 0, 0.12, mat('wood', OAK)); slab(g, b, 0, W, 4.55, 4.68, 0, 0.1, mat('wood', OAK))
    for i in range(9): slab(g, b, 0.03 + i * 1.11, 0.17 + i * 1.11, 3.2, H, 0, 0.11, mat('wood', OAK))
    for i in (0, 3, 4, 7):
        q = 0.1 + i * 1.11
        mesh(g, [b(q, 3.2, 0.105), b(q + 0.16, 3.2, 0.105), b(q + 1.11, 4.55, 0.105), b(q + 0.95, 4.55, 0.105)], [(0, 1, 2, 3)], mat('wood', OAK))
    for i, u in ((1, 1.77), (2, 2.88), (5, 6.2), (6, 7.32)): window(g, b, u, 3.62, 0.78, 1.25, i in (1, 5, 6), flowers=(0xf0a3c0, 0xd0508a) if i in (2, 5) else None)
    ivy(g, b, 0.0, 1.5, 5.6, 1500, cols=(0xa84a38, 0xc4683f, 0x7f3a34, 0x8a7a3a))
    a = FACES['left']; g = 'left'                                # brick, a wooden stair up to a door
    slab(g, a, 0, D, 0, H, -0.3, 0, mat('brick', 0xb0654a)); slab(g, a, 0, D, 0, 0.4, 0, 0.06, mat('stone', 0x94897f))
    for i in range(12): slab(g, a, 1.0 + i * 0.27, 1.32 + i * 0.27, 0.2 + i * 0.245, 0.26 + i * 0.245, 0.05, 1.05, mat('wood', 0x7f5b40))
    for o in (0.08, 1.02): mesh(g, [a(0.95, 0, o), a(1.3, 0, o), a(4.35, 3.0, o), a(4.0, 3.0, o)], [(0, 1, 2, 3)], mat('wood', OAK))
    for i in range(7): slab(g, a, 1.1 + i * 0.5, 1.15 + i * 0.5, 0.2 + i * 0.454, 1.15 + i * 0.454, 1.0, 1.05, mat('wood', OAK))
    mesh(g, [a(1.0, 1.1, 1.03), a(1.0, 1.2, 1.03), a(4.3, 4.2, 1.03), a(4.3, 4.1, 1.03)], [(0, 1, 2, 3)], mat('wood', OAK))
    slab(g, a, 4.1, 5.9, 2.98, 3.1, 0, 1.1, mat('wood', 0x7a563c)); door(g, a, 5.1, 0.95, 5.1, 0x3f5d6e, 3.1, False); lantern(g, a, 4.35, 4.7, 40)
    window(g, a, 6.7, 1.2, lit=True, shutters=0x4f7466); window(g, a, 2.0, 4.6, 0.85, 1.2, False); window(g, a, 7.0, 4.2, 0.9, 1.4, True)
    a = FACES['right']; g = 'right'                              # pale plaster, shutters, a vine
    slab(g, a, 0, D, 0, H, -0.3, 0, mat('plaster', 0xd9a891)); slab(g, a, 0, D, 0, 0.5, 0, 0.06, mat('stone', 0x9a9088))
    for i, u in enumerate((1.4, 3.9)): window(g, a, u, 1.15, lit=i == 1, shutters=0x54707e, flowers=(0xf4ece6, 0xb79ad6) if i else (0xd23d50, 0xe0566a))
    door(g, a, 6.2, 1.1, 2.3, 0x70503a); lantern(g, a, 5.2, 2.35, 55)
    for i, u in enumerate((1.4, 3.9, 6.4)): window(g, a, u, 4.0, lit=i == 2, shutters=0x54707e)
    ivy(g, a, 6.7, 8.0, 6.4, 1700)
    g = 'floor'
    mesh(g, [(-W / 2, 0, -TD), (W / 2, 0, -TD), (W / 2, 0, D), (-W / 2, 0, D)], [(0, 1, 2, 3)], mat('setts', 0xa49a94))
    g = 'front'                                                  # the yard's side towards the street, with the passage through it: only shade
    m = mat('plaster', 0xd8c8b0)
    box(g, -W / 2, -TW / 2, 0, H, -0.1, 0, m); box(g, TW / 2, W / 2, 0, H, -0.1, 0, m); box(g, -TW / 2, TW / 2, 3.3, H, -0.1, 0, m)
    vault('vault')
    # ---- what stands in the yard
    g = 'tree'                                                   # a young lime in a ring of stones, a bench round it
    turned(g, 0, 0, [(0.62, 0), (0.62, 0.42), (0.5, 0.44), (0.5, 0.36), (0.01, 0.36)], mat('stone', 0xa59a8d))
    tube(g, [(0, 0.3, 0), (0.04, 1.2, 0.02), (-0.03, 2.1, 0), (0.02, 3.1, 0), (0, 4.0, 0)], [0.085, 0.07, 0.06, 0.04, 0.015], mat('wood', 0x6f5c4b))
    P = []
    for q in range(26):
        t, y = R.uniform(0, 6.28), R.uniform(1.75, 4.2); r = 1.45 * math.sqrt(max(0.05, 1 - ((y - 3.0) / 1.6) ** 2)) * R.uniform(0.45, 0.95)
        e = (r * math.cos(t), y + 0.25, r * math.sin(t)); tube(g, [(0, y - 0.5, 0), (e[0] * 0.5, y - 0.1, e[2] * 0.5), e], [0.03, 0.02, 0.008], mat('wood', 0x6f5c4b), 4)
        P += [tuple(np.array(e) + np.array([R.gauss(0, 0.21), R.gauss(0, 0.19), R.gauss(0, 0.21)])) for _ in range(95)]
    leaves(g, P, 0.062, GREENS + (0x8fae5d,))
    tube(g, [(1.2 * math.sin(t * 0.7) * (1 - t * 0.02), 1.9 + t * 0.28, 0.9 * math.cos(t * 0.7) - 0.4) for t in range(9)], 0.007, mat('paint', IRON), 4)
    for t in range(34): bulb(g, 1.32 * math.sin(t * 0.42), 1.85 + t * 0.066, -1.0 - 0.25 * math.cos(t * 0.42))
    g = 'table'                                                  # a table for two under lines of lights
    for y, r in ((0.74, 0.42),): turned(g, 0, 0, [(0.01, y + 0.03), (r, y + 0.03), (r, y), (0.01, y)], mat('wood', 0xa97f55)); turned(g, 0, 0, [(0.28, 0), (0.05, 0.04), (0.035, y)], mat('paint', IRON))
    for s in (-1, 1): chair(g, s * 0.78, 0.05, s)
    turned(g, 0.05, -0.05, [(0.045, 0.77), (0.05, 0.9), (0.04, 0.91)], mat('pane', 0xffd48a, 7.0), 10); turned(g, -0.2, 0, [(0.035, 0.77), (0.038, 0.95), (0.014, 1.0), (0.013, 1.07)], mat('paint', 0x36513c), 10)
    for q, (ya, yb, dip) in enumerate(((3.0, 3.25, 0.42), (3.35, 3.0, 0.5), (3.7, 3.6, 0.36))):
        f = lambda t: (-1.75 + 3.5 * t, ya + (yb - ya) * t - dip * 4 * t * (1 - t), 0.4 * q)
        tube(g, [f(t / 16) for t in range(17)], 0.008, mat('paint', IRON), 4)
        for t in range(9): x, y, d = f((t + 0.5) / 9); bulb(g, x, y - 0.06, d)
    pot(g, -1.45, 0.3, 0.24, (0xd23d50, 0xe0566a)); pot(g, 1.5, 0.4, 0.28, None)
    g = 'bike'                                                   # a bicycle against barrels and flower pots
    for x, d, h in ((0.55, 0.45, 0.9), (1.12, 0.5, 0.9), (0.85, 0.7, 0.9)):
        turned(g, x, d, [(0.01, 0), (0.24, 0), (0.29, h * 0.3), (0.3, h * 0.5), (0.29, h * 0.7), (0.24, h), (0.21, h), (0.21, h - 0.05), (0.01, h - 0.05)], mat('wood', 0x8d6442))
        for y in (0.12, 0.32, 0.62, 0.8): turned(g, x, d, [(0.265 + 0.036 * math.sin(math.pi * y / h), y * h - 0.02), (0.275 + 0.036 * math.sin(math.pi * y / h), y * h + 0.02)], mat('paint', IRON))
    leaves(g, [(0.85 + R.gauss(0, 0.3), 1.0 + abs(R.gauss(0, 0.17)), 0.5 + R.gauss(0, 0.1)) for _ in range(420)], 0.05, GREENS); leaves(g, [(0.85 + R.gauss(0, 0.3), 1.08 + abs(R.gauss(0, 0.17)), 0.4 + R.gauss(0, 0.1)) for _ in range(200)], 0.042, (0xf0a3c0, 0xd0508a, 0xf6d3df))
    for c in (-1.05, -0.02):
        tube(g, [(c + 0.33 * math.cos(t * math.pi / 14), 0.35 + 0.33 * math.sin(t * math.pi / 14), 0.05) for t in range(29)], 0.017, mat('paint', 0x26262c), 5)
        for t in range(12): tube(g, [(c, 0.35, 0.05), (c + 0.32 * math.cos(t * math.pi / 6), 0.35 + 0.32 * math.sin(t * math.pi / 6), 0.05)], 0.003, mat('paint', 0xb8b8c0), 3)
    red = mat('paint', 0x3f8c86)
    for A, B in (((-1.05, 0.35), (-0.62, 0.35)), ((-1.05, 0.35), (-0.78, 0.86)), ((-0.62, 0.35), (-0.8, 0.95)), ((-0.62, 0.35), (-0.18, 0.84)), ((-0.79, 0.84), (-0.2, 0.92)), ((-0.02, 0.35), (-0.22, 1.02))): tube(g, [(*A, 0.05), (*B, 0.05)], 0.017, red, 6)
    tube(g, [(-0.22, 1.0, 0.05), (-0.2, 1.08, -0.18), (-0.32, 1.06, -0.26)], 0.012, mat('paint', IRON), 5); tube(g, [(-0.22, 1.0, 0.05), (-0.2, 1.08, 0.25)], 0.012, mat('paint', IRON), 5); box(g, -0.92, -0.68, 0.94, 0.99, -0.02, 0.12, mat('paint', 0x5b3a2a))
    box(g, -0.12, 0.16, 0.78, 1.02, -0.14, 0.2, mat('wood', 0xb48a5a)); pot(g, -1.32, 0.55, 0.22, (0xf4ece6, 0xf0c94c))


def bulb(g, x, y, d): turned(g, x, d, [(0.001, y - 0.035), (0.028, y - 0.01), (0.026, y + 0.015), (0.001, y + 0.035)], mat('pane', 0xffe2a8, 9.0), 8)


def pot(g, x, d, r, blooms):
    turned(g, x, d, [(0.01, 0), (r * 0.7, 0), (r, r * 1.7), (r * 1.08, r * 1.7), (r * 1.08, r * 1.9), (r * 0.9, r * 1.9), (0.01, r * 1.75)], mat('plaster', 0xb8694a))
    h = 0.35 if blooms else 0.9
    leaves(g, [(x + R.gauss(0, r * 0.55), r * 1.9 + abs(R.gauss(0, h * 0.5)), d + R.gauss(0, r * 0.4)) for _ in range(330)], 0.05, GREENS)
    if blooms: leaves(g, [(x + R.gauss(0, r * 0.6), r * 2.2 + abs(R.gauss(0, h * 0.5)), d - 0.1 + R.gauss(0, r * 0.4)) for _ in range(120)], 0.042, blooms)


def chair(g, x, d, s):
    m = mat('paint', 0x2f4a42)
    box(g, x - 0.21, x + 0.21, 0.43, 0.46, d - 0.2, d + 0.2, mat('wood', 0xa97f55))
    for a in (-0.19, 0.19):
        for b in (-0.18, 0.18): tube(g, [(x + a, 0, d + b), (x + a, 0.92 if a * s > 0 else 0.44, d + b)], 0.013, m, 5)
    for y in (0.62, 0.76, 0.9): box(g, x + s * 0.19 - 0.012, x + s * 0.19 + 0.012, y - 0.03, y + 0.03, d - 0.19, d + 0.19, mat('wood', 0xa97f55))
    box(g, x + s * 0.2 - 0.03, x + s * 0.2 + 0.03, 0.5, 0.93, d - 0.17, d + 0.06, mat('leaf', 0xb9566a))


def vault(g):
    """The passage laid flat is one picture: from the foot of its left wall up over the vault and down again, along its length."""
    P = section()
    v = [(x, y, d) for x, y in P for d in (-TD, 0)]
    mesh(g, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)], mat('plaster', 0xdcc9ac))


def section(n=20):
    return [(-TW / 2, 0), (-TW / 2, 2.0)] + [(-TW / 2 * math.cos(math.pi * i / n), 2.0 + 1.3 * math.sin(math.pi * i / n)) for i in range(1, n)] + [(TW / 2, 2.0), (TW / 2, 0)]


def flat_vault():
    """One wall of the passage as a flat thing to photograph: the foot at the bottom, the crown at the top (its other half is the same, mirrored)."""
    g = 'vflat'
    a = lambda u, y, o: (u, y, 60 - o)
    slab(g, a, 0, TD, 0, 5, -0.2, 0, mat('plaster', 0xdcc9ac)); slab(g, a, 0, TD, 0, 0.75, 0, 0.05, mat('stone', 0x9a9088))
    for u in (0.12, 1.98, 3.85): slab(g, a, u - 0.14, u + 0.14, 0, 5, 0, 0.07, mat('stone', 0xb4a694))
    slab(g, a, 0, TD, 1.95, 2.07, 0, 0.09, mat('stone', 0xb4a694))
    door(g, a, 1.05, 0.95, 1.9, 0x55402f, 0.0, False)
    slab(g, a, 2.55, 3.3, 1.15, 1.85, 0, 0.06, mat('wood', 0x6d4a34)); slab(g, a, 2.6, 3.25, 1.2, 1.8, 0.05, 0.07, mat('leaf', 0xe9dfcc))
    for i in range(3): slab(g, a, 2.66 + i * 0.2, 2.8 + i * 0.2, 1.3 + 0.1 * (i % 2), 1.68, 0.07, 0.075, mat('leaf', (0xc86a5a, 0x5f8a9a, 0xd9a94a)[i]))
    lantern(g, a, 2.0, 3.2, 38)


# ---------------------------------------------------------------- the pictures
def camera(x, y, d, look, wide, dots):
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.clip_start = 0.01; c.clip_end = 30
    # (a square camera as wide as the longer side; the picture's own shape does the rest)
    c.ortho_scale = max(wide)
    c.sensor_fit = 'AUTO'
    o = bpy.data.objects.new('c', c); o.location = (x, d, y); o.rotation_euler = look; S.collection.objects.link(o); S.camera = o
    S.render.resolution_x, S.render.resolution_y = dots
    q = (wide[0] / dots[0]) / (wide[1] / dots[1])                # (its dots need not be square on the wall)
    S.render.pixel_aspect_x, S.render.pixel_aspect_y = (q, 1) if q >= 1 else (1, 1 / q)
    r = [dots[0] * S.render.pixel_aspect_x, dots[1] * S.render.pixel_aspect_y]
    c.ortho_scale = wide[0] if r[0] >= r[1] else wide[1]


def shoot(name, lamps):
    f = os.path.join(TMP, f'{name}{"-l" if lamps else ""}.png')
    S.render.filepath = f
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(f, check_existing=False); im.colorspace_settings.name = 'Non-Color'
    a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a)
    return a.reshape(im.size[1], im.size[0], 4)[::-1]


def main():
    os.makedirs(TMP, exist_ok=True)
    only = next((a[5:].split(',') for a in sys.argv[1:] if a.startswith('only=')), None)
    yard(); flat_vault()
    S.render.engine = 'CYCLES'; S.cycles.samples = int(os.environ.get("YARD_SAMPLES", 40)); S.cycles.use_denoising = True; S.cycles.device = 'CPU'; S.cycles.max_bounces = 5
    S.view_settings.view_transform = 'Standard'; S.render.film_transparent = True; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.render.dither_intensity = 0
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True
    bg = next(q for q in w.node_tree.nodes if q.type == 'BACKGROUND')
    A = np.zeros((SIZE, SIZE, 4), np.float32)
    up, back, left, right = (0, 0, 0), (math.pi / 2, 0, 0), (math.pi / 2, 0, math.pi / 2), (math.pi / 2, 0, -math.pi / 2)
    VIEW = {'back0': (0, H / 2, 0.05, back), 'back1': (0, H / 2, 0.05, back), 'left': (1.2, H / 2, D / 2, left), 'right': (-1.2, H / 2, D / 2, right), 'vault': (TD / 2, 2.5, 57, back), 'floor': (0, H, D / 2, up), 'tree': (0, 2.5, -8, back), 'table': (0, 2.5, -8, back), 'bike': (0, 2.5, -8, back)}
    for name, (px, py, w_, h_, mw, mh) in SPOTS.items():
        if only and name not in only: continue
        thing = name in ('tree', 'table', 'bike')
        show = {name} if thing else {'vflat'} if name == 'vault' else {'left', 'right', 'floor', 'front', 'back0' if name == 'back0' else 'back1'}      # (the gallery's posts would stand in the side walls' pictures as black marks)
        for g, L in GROUPS.items():
            for o in L: o.hide_render = g not in show; o.visible_camera = thing or name == 'vault' or g == name       # (its neighbours only shade it: they are pictures of their own)
        for g, L in LAMPS.items():
            for o in L: o.hide_render = g not in show
        x, y, d, look = VIEW[name]
        camera(x, y, d, look, (mw, mh), (w_, h_))
        got = []
        for lamps in (False, True):
            if thing and lamps: continue
            bg.inputs[0].default_value = (0.86, 0.93, 1.0, 1); bg.inputs[1].default_value = 0.0 if lamps else 1.0 if thing or name == 'vault' else 2.3
            for (k, c, gl), m in MATS.items():
                if gl: next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = gl if lamps or thing else min(gl, 0.9) * 0.42
            for L in LAMPS.values():
                for o in L: o.data.energy = o.data.energy if lamps else o.data.energy
            for L in LAMPS.values():
                for o in L: o.hide_render = not lamps or not any(o in LAMPS.get(q, []) for q in show)
            got.append(shoot(name, lamps))
        a = got[0].copy()
        if thing: a[..., 3] = np.clip(a[..., 3], 0, 1)
        else:
            lum = got[1][..., :3] @ np.array([0.3, 0.59, 0.11], np.float32)
            a[..., 3] = 0.2 + 0.8 * np.clip(lum, 0, 1)
        if name == 'floor': pass
        A[py:py + h_, px:px + w_] = a
        print(name, a[..., :3].mean().round(3), a[..., 3].mean().round(3), flush=True)
    # (behind a cut-out's edge its own colour goes on, or a dark rim shows)
    import cv2
    for name in ('tree', 'table', 'bike'):
        px, py, w_, h_ = SPOTS[name][:4]
        a = A[py:py + h_, px:px + w_]
        q, k = a[..., :3] * a[..., 3:], a[..., 3:].copy()
        for r in (3, 9, 31):
            b, c = cv2.blur(q, (r, r)), cv2.blur(k, (r, r))[..., None]
            m = (a[..., 3] < 0.02) & (c[..., 0] > 1e-4)
            a[..., :3][m] = np.where(a[..., :3][m].sum(-1, keepdims=True) > 0, a[..., :3][m], (b / np.maximum(c, 1e-5))[m])
    from PIL import Image
    im = Image.fromarray((np.clip(A, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA')
    im.save(os.path.join(TMP, 'all.png'))
    if not only: im.save(OUT, quality=82, alpha_quality=80, method=6, exact=True); print(os.path.getsize(OUT))


main()
