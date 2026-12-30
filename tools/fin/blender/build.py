"""Ahvenisto's stadium buildings made in Blender with real depth and baked contact shade (Martin, 22 Dec 2026, of
ChatGPT's brief in agents/from-chatgpt.md: "Target is to increase film like realism"; stage one: race control (FID 8334)
and the long garage row (FID 8466)).

    /path/to/python-with-bpy tools/fin/blender/build.py [--pilot stadium] [--samples 32]

(bpy 5.3 from PyPI runs Blender headless; `pip install bpy==5.3.1` in a Python 3.13 venv.) Footprints come from
src/world/hml/paddock.js itself (TOWER, GARAGES): each building is made in its own frame, u metres along its face a -> b,
v across (+v out of the face, the building on -v), y up from its foot, and the game puts it where paddock.js put its
boxes (`frame(a, b)`, the foot's height), so footprints, heights and collisions are the shipped ones.
Writes public/data/hml/bake/<name>.bin (meshes) and <name>-ao.png (the contact shade, a picture under a megapixel),
and manifest.json (sizes, hashes, triangles, the recipe's version). Seeded: the same input gives the same files.
"""
import hashlib
import json
import math
import os
import re
import struct
import sys

import bpy
import numpy as np
import bmesh

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
OUT = os.path.join(ROOT, 'public', 'data', 'hml', 'bake')
RECIPE = 1
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SAMPLES = int(args[args.index('--samples') + 1]) if '--samples' in args else 32

src = open(os.path.join(ROOT, 'src', 'world', 'hml', 'paddock.js')).read()
def outline(name):
    m = re.search(r'const %s = \[\[([-\d.]+), ([-\d.]+)\], \[([-\d.]+), ([-\d.]+)\], ([-\d.]+)\]' % name, src)
    ax, az, bx, bz, d = map(float, m.groups())
    return math.hypot(bx - ax, bz - az), d

COL = {  # the shipped colours of paddock.js (sRGB hex), so the baked buildings keep its look
    'wall': 0xe6e3df, 'wallGrey': 0xc9c7c6, 'base': 0x8d8c90, 'glass': 0x232b35, 'door': 0x6f7a86, 'doorDark': 0x4d5560,
    'roofLight': 0xd4d4d2, 'blue': 0x4f78b8, 'white': 0xeef0f2, 'steel': 0x9aa0a8, 'steelDark': 0x55595f,
    'frame': 0x3a3e44, 'inside': 0x3c3f44, 'concrete': 0xb5b2b0,
    'roof': 0x77787c, 'green': 0x5f8c63, 'greenDark': 0x4c7350, 'teal': 0x3e9aa6, 'tealLight': 0x7cc3c9,
    'seatBlue': 0x6b8fc8, 'alu': 0xbfc4c9, 'gutter': 0x8e959c,
    'dark': 0x43484e, 'darkBase': 0x35393f, 'sheet': 0x9fa4a8, 'sheetLine': 0x8b9095, 'roofPale': 0x93aa92, 'roofLine': 0x7f977f, 'eave': 0xe4e5e3,
}


class Kit:
    """Boxes and prisms in a building's frame, kept as two groups (walls: plaster grain, metal: metal grain)."""
    def __init__(self):
        self.parts = {'wall': [], 'metal': [], 'slats': []}   # (slats: too fine for the shade's picture, not baked)

    def box(self, kind, u0, u1, v0, v1, y0, y1, col):
        self.parts[kind].append(('box', (min(u0, u1), max(u0, u1), min(v0, v1), max(v0, v1), min(y0, y1), max(y0, y1)), col))

    def poly(self, kind, quads, col, out=None):
        # out: which way the faces look (u, v, y), for strips and sheets that have no inside to go by
        self.parts[kind].append(('quads', quads, col, out))


def race_control(k, L, D):
    # (dark sheet with white window frames, as it stands in September 2026: Martin's in-car recordings of 23 Dec 2026)
    # ground floor: a concrete body set back 0.25 m behind piers, so the doors stand in real reveals
    k.box('wall', 0, L, -D, -0.25, -0.5, 2.9, COL['dark'])
    doors = [u for u in [2.0 + 4.5 * i for i in range(10)] if u < L - 1]
    edges = [0.0]
    for u in doors: edges += [u - 0.55, u + 0.55]
    edges.append(L)
    for i in range(0, len(edges), 2):
        if edges[i + 1] - edges[i] > 0.02: k.box('wall', edges[i], edges[i + 1], -0.25, 0, -0.5, 2.9, COL['dark'])
    for u in doors:
        k.box('wall', u - 0.55, u + 0.55, -0.25, 0, 2.2, 2.9, COL['dark'])                   # the lintel
        k.box('metal', u - 0.5, u + 0.5, -0.22, -0.18, -0.02, 2.2, COL['door'])                     # the door in its reveal
        k.box('metal', u + 0.3, u + 0.38, -0.18, -0.12, 0.95, 1.05, COL['steel'])                   # its handle
        k.box('metal', u - 0.75, u + 0.75, -0.02, 0.6, 2.45, 2.55, COL['steelDark'])                # a small hood over it
    k.box('wall', -0.02, L + 0.02, -D - 0.02, 0.02, -0.5, 0.35, COL['darkBase'])                        # the plinth
    # the floor's edge: a slab that runs out over the balcony
    k.box('wall', -0.1, L + 0.1, -D - 0.1, 0.15, 2.9, 3.15, COL['darkBase'])
    # upper floor: white walls, the glazing set 0.35 m back behind a head band and a sill, mullions in front of it
    k.box('wall', 0.2, L - 0.2, -D + 0.2, -0.6, 3.15, 5.65, COL['dark'])
    k.box('metal', 0.45, L - 0.45, -0.36, -0.34, 3.35, 5.35, COL['glass'])
    k.box('metal', 0.45, L - 0.45, -0.6, -0.36, 3.35, 5.35, COL['inside'])                          # the room behind
    k.box('wall', 0.2, L - 0.2, -0.6, -0.2, 3.15, 3.35, COL['white'])                               # sill
    k.box('wall', 0.2, L - 0.2, -0.6, -0.2, 5.35, 5.65, COL['white'])                               # head
    for u in (0.2, L - 0.45): k.box('wall', u, u + 0.25, -0.6, -0.2, 3.35, 5.35, COL['white'])
    n = max(2, round((L - 0.9) / 1.25))
    for i in range(1, n): u = 0.45 + (L - 0.9) * i / n; k.box('metal', u - 0.05, u + 0.05, -0.34, -0.26, 3.35, 5.35, COL['white'])
    k.box('metal', 0.45, L - 0.45, -0.34, -0.27, 4.55, 4.61, COL['white'])                         # a transom
    # windows on the back and the ends, in frames standing out of the wall
    for u in [1.5 + 3.0 * i for i in range(8) if 1.5 + 3.0 * i < L - 1.5]:
        k.box('metal', u - 0.6, u + 0.6, -D + 0.16, -D + 0.2, 3.6, 4.8, COL['glass'])
        for (a, b, c, d) in ((u - 0.66, u + 0.66, 4.8, 4.88), (u - 0.66, u + 0.66, 3.52, 3.6)): k.box('metal', a, b, -D + 0.14, -D + 0.22, c, d, COL['white'])
    # the roof: a slab with a deep fascia, a low parapet and two boxes of plant on it
    k.box('wall', -0.4, L + 0.4, -D - 0.4, 0.4, 5.65, 6.0, COL['darkBase'])
    k.box('wall', -0.4, L + 0.4, -D - 0.4, 0.4, 5.6, 5.65, COL['darkBase'])                            # the fascia's shadow line
    for (a, b, c, d) in ((-0.4, L + 0.4, 0.3, 0.4), (-0.4, L + 0.4, -D - 0.4, -D - 0.3), (-0.4, -0.3, -D - 0.4, 0.4), (L + 0.3, L + 0.4, -D - 0.4, 0.4)):
        k.box('wall', a, b, c, d, 6.0, 6.25, COL['dark'])
    k.box('metal', L * 0.3, L * 0.3 + 1.6, -D * 0.6, -D * 0.6 + 1.0, 6.0, 6.8, COL['steel'])
    k.box('metal', L * 0.65, L * 0.65 + 1.0, -D * 0.5, -D * 0.5 + 1.0, 6.0, 6.5, COL['steel'])
    # the balcony over the pit wall: a slab on brackets, posts, a top rail, a mid rail and glass between
    k.box('metal', 0, L, 0, 1.1, 2.95, 3.07, COL['steel'])
    k.box('metal', 0, L, 1.02, 1.1, 2.88, 3.07, COL['steelDark'])                                   # its edge
    u = 0.6
    while u < L:
        k.box('metal', u - 0.03, u + 0.03, 1.02, 1.08, 3.07, 4.07, COL['steelDark'])
        u += 1.6
    for u in [0.8 + 3.2 * i for i in range(8) if 0.8 + 3.2 * i < L]:
        k.poly('metal', [[(u - 0.04, 0.02, 2.95), (u + 0.04, 0.02, 2.95), (u + 0.04, 0.02, 2.3), (u - 0.04, 0.02, 2.3)]], COL['steelDark'], (0, 1, 0))
        k.poly('metal', [[(u - 0.04, 1.0, 2.95), (u + 0.04, 1.0, 2.95), (u + 0.04, 0.02, 2.3), (u - 0.04, 0.02, 2.3)]], COL['steelDark'], (0, 1, -1))
    k.box('metal', 0, L, 1.0, 1.1, 4.04, 4.1, COL['steel'])
    k.box('metal', 0, L, 1.03, 1.07, 3.5, 3.54, COL['steel'])


def garages(k, L, D):
    H = 2.55
    # the body set back 0.3 m on the paddock side (-D): piers between the doors and a lintel over them
    k.box('wall', 0, L, -D + 0.3, 0, -0.4, H, COL['wall'])
    doors, u = [], 2.4
    while u < L - 2: doors.append(u); u += 4.35
    edges = [0.0]
    for u in doors: edges += [u - 1.65, u + 1.65]
    edges.append(L)
    for i in range(0, len(edges), 2):
        if edges[i + 1] - edges[i] > 0.02: k.box('wall', edges[i], edges[i + 1], -D, -D + 0.3, -0.4, H, COL['wall'])
    for i, u in enumerate(doors):
        k.box('wall', u - 1.65, u + 1.65, -D, -D + 0.3, 2.2, H, COL['wall'])
        k.box('metal', u - 1.68, u + 1.68, -D - 0.05, -D, 2.2, 2.34, COL['blue'])                      # the blue band
        # a roller door 0.22 m in, its slats as a fine ridged surface (75 mm pitch)
        col = COL['door'] if i % 2 else COL['doorDark']
        y, quads = 0.0, []
        while y < 2.2 - 1e-6:
            y1 = min(2.2, y + 0.075)
            ym = (y + y1) / 2
            quads.append([(u - 1.6, -D + 0.2, y), (u + 1.6, -D + 0.2, y), (u + 1.6, -D + 0.17, ym), (u - 1.6, -D + 0.17, ym)])
            quads.append([(u - 1.6, -D + 0.17, ym), (u + 1.6, -D + 0.17, ym), (u + 1.6, -D + 0.2, y1), (u - 1.6, -D + 0.2, y1)])
            y = y1
        k.poly('slats', quads, col, (0, -1, 0))
        k.box('metal', u - 1.6, u + 1.6, -D + 0.17, -D + 0.24, 2.05, 2.2, COL['steelDark'])          # the roll's box
        k.box('metal', u - 0.25, u + 0.25, -D + 0.14, -D + 0.17, 0.02, 0.1, COL['steelDark'])          # the bottom rail's grip
    k.box('wall', -0.02, L + 0.02, -D - 0.02, 0.02, -0.4, 0.25, COL['base'])                           # the plinth
    # the roof: a slab with a fascia, out 0.25 m at the ends and 0.6 over the doors
    k.box('wall', -0.25, L + 0.25, -D - 0.6, 0.3, H, H + 0.18, COL['roofLight'])
    k.box('wall', -0.25, L + 0.25, -D - 0.6, 0.3, H + 0.18, H + 0.24, COL['white'])
    # downpipes at every third pier
    for u in doors[1::3]:
        p = u - 2.17
        k.box('metal', p - 0.05, p + 0.05, -D - 0.12, -D - 0.02, -0.02, H, COL['steelDark'])
    # windows on the back (+v, to the stadium), set in frames
    u = 6.0
    while u < L - 4:
        k.box('metal', u - 0.8, u + 0.8, -0.02, 0.0, 0.8, 1.6, COL['glass'])
        for (a, b, c, d) in ((u - 0.86, u + 0.86, 1.6, 1.68), (u - 0.86, u + 0.86, 0.72, 0.8), (u - 0.86, u - 0.8, 0.8, 1.6), (u + 0.8, u + 0.86, 0.8, 1.6)):
            k.box('metal', a, b, 0.0, 0.06, c, d, COL['frame'])
        k.box('metal', u - 0.9, u + 0.9, 0.0, 0.12, 0.66, 0.72, COL['white'])                           # sill
        u += 9


def slats_u(k, face_u, out, v0, v1, y0, y1, col, pitch=0.075, depth=0.03):
    """A roller door's slats on a face looking along u (out -1 or +1), across v0..v1, y0..y1."""
    quads, y = [], y0
    while y < y1 - 1e-6:
        ya = min(y1, y + pitch); ym = (y + ya) / 2
        quads.append([(face_u, v0, y), (face_u, v1, y), (face_u + out * depth, v1, ym), (face_u + out * depth, v0, ym)])
        quads.append([(face_u + out * depth, v0, ym), (face_u + out * depth, v1, ym), (face_u, v1, ya), (face_u, v0, ya)])
        y = ya
    k.poly('slats', quads, col, (out, 0, 0))


def framed_window(k, u, face_v, out, y0, y1, w, glass=COL['glass'], frame=COL['frame'], sill=COL['white']):
    """A window on a face looking along v (out +1 or -1): glass on the face, a frame standing 6 cm out, a sill."""
    a, b = (face_v, face_v + 0.02 * out), (face_v, face_v + 0.06 * out)
    k.box('metal', u - w / 2, u + w / 2, *a, y0, y1, glass)
    for (p, q, c, d) in ((u - w / 2 - 0.06, u + w / 2 + 0.06, y1, y1 + 0.08), (u - w / 2 - 0.06, u + w / 2 + 0.06, y0 - 0.08, y0),
                         (u - w / 2 - 0.06, u - w / 2, y0, y1), (u + w / 2, u + w / 2 + 0.06, y0, y1)):
        k.box('metal', p, q, *b, c, d, frame)
    if w > 0.9: k.box('metal', u - 0.03, u + 0.03, *b, y0, y1, frame)
    k.box('metal', u - w / 2 - 0.1, u + w / 2 + 0.1, face_v, face_v + 0.14 * out, y0 - 0.14, y0 - 0.08, sill)


def hall(k, L, D):
    # (grey sheet metal under a pale green roof with a white eave, as it stands in September 2026)
    eave, rise, over = 4.1, 1.1, 0.45
    k.box('wall', 0, L, -D, 0, -0.6, eave, COL['sheet'])
    k.box('wall', -0.03, L + 0.03, -D - 0.03, 0.03, -0.6, 0.4, COL['base'])                        # the plinth
    # the gables: triangles over the eaves, with a verge board
    for u, out in ((0.0, -1), (L, 1)):
        k.poly('wall', [[(u, 0, eave), (u, -D / 2, eave + rise), (u, -D, eave)]], COL['sheet'], (out, 0, 0))
    # grey sheet metal in cassettes: a joint every metre along the long sides and up the gables, two courses
    for v, s in ((0.012, 1), (-D - 0.012, -1)):
        u = 1.0
        while u < L - 0.5: k.poly('slats', [[(u - 0.02, v, 0.4), (u + 0.02, v, 0.4), (u + 0.02, v, eave), (u - 0.02, v, eave)]], COL['sheetLine'], (0, s, 0)); u += 1.0
        k.poly('slats', [[(0, v, 2.23), (L, v, 2.23), (L, v, 2.27), (0, v, 2.27)]], COL['sheetLine'], (0, s, 0))
    for u, s in ((-0.012, -1), (L + 0.012, 1)):
        v = -1.0
        while v > -D + 0.5:
            t = eave + rise * (1 - abs(v + D / 2) / (D / 2)); k.poly('slats', [[(u, v - 0.02, 0.4), (u, v + 0.02, 0.4), (u, v + 0.02, t), (u, v - 0.02, t)]], COL['sheetLine'], (s, 0, 0)); v -= 1.0
    # wide doors in both gable ends: a steel frame standing out 15 cm, slats in it
    for u, out in ((0.0, -1), (L, 1)):
        fu = u + out * 0.15
        for (a, b) in ((-D / 2 - 2.7, -D / 2 - 2.5), (-D / 2 + 2.5, -D / 2 + 2.7)):
            k.box('metal', min(u, fu), max(u, fu), a, b, -0.02, 3.8, COL['steelDark'])
        k.box('metal', min(u, fu), max(u, fu), -D / 2 - 2.7, -D / 2 + 2.7, 3.6, 3.8, COL['steelDark'])
        k.box('metal', min(u, fu) + (0.1 if out < 0 else 0), max(u, fu) - (0.1 if out > 0 else 0), -D / 2 - 2.5, -D / 2 + 2.5, 3.2, 3.6, COL['steelDark'])   # the roll's box
        slats_u(k, u + out * 0.04, out, -D / 2 - 2.5, -D / 2 + 2.5, 0.0, 3.2, COL['door'])
    # windows and a door along the far side (-v)
    for u in [4.0 + 5.0 * i for i in range(10) if 4.0 + 5.0 * i < L - 3]:
        framed_window(k, u, -D, -1, 1.6, 2.7, 2.2)
    k.box('metal', L - 2.6, L - 1.6, -D - 0.04, -D, 0.0, 2.1, COL['door'])
    k.box('metal', L - 2.8, L - 1.4, -D - 0.9, -D, 2.25, 2.33, COL['steelDark'])                # a small hood over it
    # the roof: two slopes of green sheet with an overhang, a fascia, standing seams every 0.6 m, gutters and downpipes
    slope = rise / (D / 2)
    ye = eave - over * slope
    for side in (1, -1):
        v_e = over if side > 0 else -D - over
        top = [(-over, v_e, ye), (L + over, v_e, ye), (L + over, -D / 2, eave + rise), (-over, -D / 2, eave + rise)]
        k.poly('metal', [top], COL['roofPale'], (0, side * slope, 1))
        bot = [(p[0], p[1], p[2] - 0.12) for p in top]
        k.poly('metal', [bot], COL['roofLine'], (0, -side * slope, -1))
        k.poly('metal', [[top[0], top[1], bot[1], bot[0]]], COL['eave'], (0, side, 0))          # the fascia
        for u0, uo in ((-over, -1), (L + over, 1)):
            k.poly('metal', [[(u0, v_e, ye), (u0, -D / 2, eave + rise), (u0, -D / 2, eave + rise - 0.12), (u0, v_e, ye - 0.12)]], COL['eave'], (uo, 0, 0))
        u = -over + 0.3
        nv, ny = side * slope, 1.0
        nl = math.hypot(nv, ny); nv, ny = nv / nl, ny / nl
        while u < L + over - 0.2:
            h, w = 0.05, 0.02
            a, b = (v_e, ye), (-D / 2, eave + rise)
            def at(p, du, dh): return (u + du, p[0] + nv * dh, p[1] + ny * dh)
            k.poly('slats', [[at(a, -w, h), at(a, w, h), at(b, w, h), at(b, -w, h)]], COL['roofLine'], (0, nv, ny))
            k.poly('slats', [[at(a, -w, 0), at(a, -w, h), at(b, -w, h), at(b, -w, 0)]], COL['roofLine'], (-1, 0, 0))
            k.poly('slats', [[at(a, w, h), at(a, w, 0), at(b, w, 0), at(b, w, h)]], COL['roofLine'], (1, 0, 0))
            u += 0.6
        # a ridge cap, the gutter and two downpipes
        k.box('metal', -over, L + over, -D / 2 - 0.15, -D / 2 + 0.15, eave + rise - 0.02, eave + rise + 0.06, COL['roofLine'])
        gv = (over, over + 0.14) if side > 0 else (-D - over - 0.14, -D - over)
        k.box('metal', -over, L + over, *gv, ye - 0.2, ye - 0.04, COL['gutter'])
        for pu in (0.3, L - 0.3):
            pv = (0.05, 0.15) if side > 0 else (-D - 0.15, -D - 0.05)
            k.box('metal', pu - 0.05, pu + 0.05, *pv, -0.02, ye - 0.1, COL['gutter'])
            k.box('metal', pu - 0.05, pu + 0.05, min(pv[0], gv[0]), max(pv[1], gv[1]), ye - 0.3, ye - 0.2, COL['gutter'])


def south(k, L, D):
    # the one-storey part, glazed to the paddock (+v): a curtain wall in a recess under the roof's deep edge
    top = 3.7
    k.box('wall', 0, L, -D, -0.25, -0.6, top, COL['wall'])
    k.box('wall', -0.02, L + 0.02, -D - 0.02, 0.02, -0.6, 0.35, COL['base'])
    k.box('metal', 0.3, L - 0.3, -0.25, -0.22, 0.35, 3.1, COL['glass'])
    k.box('metal', 0.3, L - 0.3, -0.6, -0.25, 0.35, 3.1, COL['inside'])
    n = max(2, round((L - 0.6) / 1.3))
    for i in range(n + 1):
        u = 0.3 + (L - 0.6) * i / n
        k.box('metal', u - 0.04, u + 0.04, -0.22, -0.14, 0.35, 3.1, COL['frame'])
    for y in (0.35, 2.2, 3.05): k.box('metal', 0.3, L - 0.3, -0.22, -0.15, y, y + 0.06, COL['frame'])
    for u in (0.0, L - 0.3): k.box('wall', u, u + 0.3, -0.25, 0, -0.6, top, COL['wall'])
    k.box('wall', 0.3, L - 0.3, -0.25, 0, 3.1, top, COL['wall'])
    # the roof slab with a dark fascia and a parapet cap
    k.box('wall', -0.2, L + 0.2, -D - 0.2, 0.2, top, top + 0.2, COL['roof'])
    k.box('wall', -0.2, L + 0.2, -D - 0.2, 0.2, top + 0.2, top + 0.28, COL['gutter'])
    # the canopy over the paddock on slim posts with braces
    k.box('metal', 1.0, L - 1.0, 0, 2.8, 2.95, 3.07, COL['steel'])
    k.box('metal', 1.0, L - 1.0, 2.72, 2.8, 2.85, 3.07, COL['steelDark'])
    u = 1.5
    while u < L:
        k.box('metal', u - 0.06, u + 0.06, 2.54, 2.66, -0.02, 2.95, COL['steelDark'])
        k.poly('metal', [[(u - 0.03, 2.6, 2.4), (u + 0.03, 2.6, 2.4), (u + 0.03, 1.4, 2.95), (u - 0.03, 1.4, 2.95)]], COL['steelDark'], (0, 1, 1))
        u += 4.5
    # windows on the back
    for u in [2.0 + 3.0 * i for i in range(12) if 2.0 + 3.0 * i < L - 1.5]:
        framed_window(k, u, -D, -1, 1.0, 2.2, 1.4)


def south_hi(k, L, D):
    top = 5.8
    k.box('wall', 0, L, -D, 0, -0.6, top, COL['wallGrey'])
    k.box('wall', -0.02, L + 0.02, -D - 0.02, 0.02, -0.6, 0.35, COL['base'])
    k.box('wall', -0.03, L + 0.03, -D - 0.03, 0.03, 2.85, 3.0, COL['white'])                         # a floor band
    k.box('wall', -0.2, L + 0.2, -D - 0.2, 0.2, top, top + 0.25, COL['roof'])
    k.box('wall', -0.2, L + 0.2, -D - 0.2, 0.2, top + 0.25, top + 0.32, COL['gutter'])
    for face, out in ((0.0, 1), (-D, -1)):
        for u in [1.4 + 2.2 * i for i in range(10) if 1.4 + 2.2 * i < L - 1]:
            framed_window(k, u, face, out, 3.5, 4.8, 1.5)
            if out > 0: framed_window(k, u, face, out, 1.0, 2.2, 1.5)
    for u in [2.0 + 5.0 * i for i in range(5) if 2.0 + 5.0 * i < L - 1]:
        k.box('metal', u - 0.6, u + 0.6, -D - 0.04, -D, 0.0, 2.2, COL['door'])
        k.box('metal', u - 0.8, u + 0.8, -D - 0.8, -D, 2.4, 2.48, COL['steelDark'])


def stand_bay(k, L, D):
    """One bay of the grandstand (its width bw is L here), from its front wall to the walkway's rail: ten rows of
    benches on treads and risers, the steel frame under it (legs run 2.5 m into the ground: each bay stands on its own
    ground in the game)."""
    ROWS, TREAD, RISE, FRONT = 10, 0.9, 0.42, 0.7
    bw = L
    k.box('wall', 0, bw, -0.3, 0.0, -0.3, FRONT + 0.25, COL['white'])
    k.box('wall', 0, bw, -0.34, -0.3, FRONT - 0.05, FRONT + 0.25, COL['blue'])
    for r in range(ROWS):
        v = -(0.6 + r * TREAD + TREAD / 2); topy = FRONT + r * RISE
        k.box('metal', 0.01, bw - 0.01, v - TREAD / 2, v + TREAD / 2, topy, topy + 0.08, COL['alu'])
        k.box('metal', 0.01, bw - 0.01, v - TREAD / 2, v - TREAD / 2 + 0.04, topy, topy + RISE + 0.08, COL['steel'])
        # the bench: a seat and a low back of moulded plastic, on two brackets
        k.box('metal', 0.06, bw - 0.06, v - 0.31, v + 0.07, topy + 0.38, topy + 0.44, COL['seatBlue'])
        k.box('metal', 0.06, bw - 0.06, v - 0.33, v - 0.27, topy + 0.44, topy + 0.7, COL['seatBlue'])
        for u in (0.3, bw - 0.3):
            k.box('metal', u - 0.03, u + 0.03, v - 0.25, v + 0.0, topy + 0.08, topy + 0.38, COL['steelDark'])
    back = -(0.6 + ROWS * TREAD); topB = FRONT + ROWS * RISE
    k.box('metal', 0.01, bw - 0.01, -D, back, topB, topB + 0.1, COL['alu'])
    k.box('metal', 0, bw, -D + 0.02, -D + 0.08, topB + 0.6, topB + 0.65, COL['steel'])
    k.box('metal', 0, bw, -D + 0.02, -D + 0.08, topB + 1.08, topB + 1.14, COL['steel'])
    for u in (0.03, bw * 0.5):
        k.box('metal', u - 0.025, u + 0.025, -D + 0.03, -D + 0.08, topB + 0.1, topB + 1.14, COL['steel'])
    for v, t in ((-0.6, FRONT), (-0.6 - ROWS * TREAD / 2, FRONT + ROWS * RISE / 2), (back, topB), (-D + 0.1, topB)):
        k.box('metal', 0.01, 0.11, v - 0.05, v + 0.05, -2.5, t, COL['steelDark'])
    # braces: a beam under each row's line at the back, and a diagonal in the bay's end plane
    k.box('metal', 0, bw, -D + 0.06, -D + 0.14, topB - 1.6, topB - 1.52, COL['steelDark'])
    k.poly('metal', [[(0.04, -0.6, 0.2), (0.08, -0.6, 0.2), (0.08, back, topB - 0.4), (0.04, back, topB - 0.4)]], COL['steelDark'], (-1, 0, 0))
    k.poly('metal', [[(0.08, -0.6, 0.2), (0.04, -0.6, 0.2), (0.04, back, topB - 0.4), (0.08, back, topB - 0.4)]], COL['steelDark'], (1, 0, 0))


def stand_len():
    L, D = outline('STAND')
    bays = round(L / 3)
    return L / bays, D


BUILDINGS = [('racecontrol', 'TOWER', race_control, 512), ('garages', 'GARAGES', garages, 1024),
             ('hall', 'HALL', hall, 1024), ('south', 'SOUTH', south, 512), ('southhi', 'SOUTH_HI', south_hi, 512),
             ('standbay', stand_len, stand_bay, 512)]


# ---- the track's furniture (stage three): one unit of each kind, swept along the rail and wall runs by the game
# (src/world/hml/kitsweep.js), so a unit is made at the origin: u 0..unit along the run, v across (both faces alike),
# y up from the ground. PAINT is no colour of its own: the game puts each section's colour there (blue, white,
# galvanised), so one unit serves every run.
PAINT = 0xff00ff


def w_beam(k, u0, u1, y0, h, base, sg):
    # a three-wave beam's face as a W: flange, ridge, valley, ridge, flange (depth out from the post line)
    ys = [0, 0.14, 0.34, 0.5, 0.66, 0.86, 1]
    ds = [0, 0.035, 0.042, 0.016, 0.042, 0.035, 0]
    quads = []
    for i in range(6):
        a, b = y0 + ys[i] * h, y0 + ys[i + 1] * h
        da, db = (base + ds[i]) * sg, (base + ds[i + 1]) * sg
        quads.append([(u0, da, a), (u1, da, a), (u1, db, b), (u0, db, b)])
    k.poly('metal', quads, PAINT, (0, sg, 0))


def rail_unit(k, L, D):
    """A 2 m piece of the circuit's three-beam rail: beams on both faces of a sigma post at u 0, spacer blocks."""
    for y0 in (0.28, 0.52, 0.76):
        for sg in (-1, 1):
            w_beam(k, 0, L, y0, 0.22, 0.075, sg)
    # the post: a sigma of steel 0.1 by 0.1 from under the ground to 1.0 m (one box: its folds are under 4 cm), its cap,
    # and a spacer through it behind each beam
    k.box('wall', -0.05, 0.05, -0.05, 0.05, -0.3, 1.0, COL['steel'])
    k.box('wall', -0.055, 0.055, -0.056, 0.056, 1.0, 1.012, COL['steelDark'])
    for y0 in (0.28, 0.52, 0.76):
        k.box('wall', -0.04, 0.04, -0.076, 0.076, y0 + 0.05, y0 + 0.17, COL['steelDark'])


def crash_unit(k, L, D, m=1):
    """An old crash in the rail that nobody mended rightly (Martin, 30 Dec 2026: "a small opening that is sticking out, like an old crash site which is not mended
    rightly"): two metres of it, its middle at u 0, the road at +v, cars coming from -u (m -1: the other way). The beams end there, their ends pushed in; what was
    bolted on after them is another piece, never painted, that stands 10 cm further out on blocks of timber. That edge is what catches a car (src/cars/snag.js)."""
    ys, ds = [0, 0.14, 0.34, 0.5, 0.66, 0.86, 1], [0, 0.035, 0.042, 0.016, 0.042, 0.035, 0]
    GALV, GALV2, RUST, RUSTD, TIMBER, SPRAY = 0x878e93, 0x767b7e, 0x8a5238, 0x54382d, 0x8f7a60, 0xd87a3c
    JAG = [0.012, -0.02, 0.018, 0.03, -0.012, 0.022, -0.016]          # (how an end is torn, fold by fold)
    def beam(y0, at, cols, sg=1, h=0.22, inner=False, torn=None):
        # at: [(u, how far out of its place, how much of its folds is left, how much lower)], a colour a length between them
        for (u0, o0, f0, d0), (u1, o1, f1, d1), col in zip(at, at[1:], cols):
            quads = []
            for i in range(6):
                P = lambda u, o, f, d, j: ((u + (JAG[j] if u == torn else 0)) * m, (0.075 + o + 0.02 * (1 - f) + ds[j] * f) * sg - (0.004 * sg if inner else 0), y0 - d + ys[j] * h)
                quads.append([P(u0, o0, f0, d0, i), P(u1, o1, f1, d1, i), P(u1, o1, f1, d1, i + 1), P(u0, o0, f0, d0, i + 1)])
            k.poly('metal', quads, col, (0, -sg if inner else sg, 0))
    for n, y0 in enumerate((0.28, 0.52, 0.76)):
        e, sag = (-0.10, -0.07, -0.13)[n], (0.0, 0.012, 0.02)[n]
        beam(y0, [(-1.03, 0, 1, 0), (-0.5, 0, 1, 0), (-0.28, -0.006, 0.9, sag * 0.3), (-0.17, -0.03, 0.55, sag), (e, -0.062, 0.3, sag * 1.6)], [PAINT, PAINT, PAINT, RUST], torn=e)
        s, lift = (0.0, 0.02, 0.008)[n], (0.006, -0.012, 0.014)[n]
        out = [(s, 0.10, 0.7, -lift), (s + 0.035, 0.10, 0.8, -lift), (0.2, 0.094, 1, -lift), (0.46, 0.066, 1, -lift * 0.6), (0.74, 0.022, 1, -lift * 0.3), (1.03, 0, 1, 0)]
        out[2:2] = [(0.1, 0.098, 1, -lift)]                              # (rust, a stroke of the marker's paint, then the bare steel, no length of it like the next)
        beam(y0, out, [RUST, SPRAY if n != 1 else RUST, SPRAY if n == 2 else GALV2, GALV if n else GALV2, GALV2 if n == 1 else GALV, GALV], torn=s); beam(y0, out[:6], [RUSTD, 0x5c6063, 0x5c6063, 0x5c6063, 0x5c6063], inner=True, torn=s)
        # (its edge, turned in as a sheet is that was cut with a torch)
        f = lambda j: 0.075 + 0.10 + 0.006 + ds[j] * 0.7
        k.poly('slats', [[((s + JAG[i]) * m, f(i), y0 + lift + ys[i] * 0.22), ((s + JAG[i + 1]) * m, f(i + 1), y0 + lift + ys[i + 1] * 0.22), ((s + 0.02) * m, 0.105, y0 + lift + ys[i + 1] * 0.22), ((s + 0.02) * m, 0.105, y0 + lift + ys[i] * 0.22)] for i in range(6)], RUSTD, (-m, 0, 0))
        # the back's beams: torn open too, but for the middle one
        back = [(-1.03, 0, 1, 0), (-0.32, 0, 1, 0), (-0.2, 0.02, 0.7, 0.01)], [(0.24, 0.03, 0.7, 0), (0.4, 0, 1, 0), (1, 0, 1, 0)]
        if n == 1: beam(y0, [(-1.03, 0, 1, 0), (1.03, 0, 1, 0)], [PAINT], -1)
        else: beam(y0, back[0], [PAINT, RUST], -1); beam(y0, back[1], [GALV, GALV], -1)
        # timber between the new post and the piece that stands out, no two blocks alike
        k.box('wall', 0.05 * m, (0.21 + 0.03 * n) * m, 0.035, 0.168, y0 + 0.055 + lift, y0 + 0.165 + lift, TIMBER)
        # bolts: two where the old beam was held, three in the new one, one hole left empty
        for u, o, c in ((-0.42, 0, 0x5b6067), (-0.36, 0, 0x5b6067), (0.12, 0.099, 0x4c5056), (0.3, 0.084, 0x7a5544), (0.66, 0.034, 0x5b6067)):
            v, y = 0.075 + 0.016 + o + 0.012, y0 + 0.11 + (lift if u > 0 else 0)
            k.box('slats', (u - 0.017) * m, (u + 0.017) * m, v - 0.02, v + 0.012, y - 0.017, y + 0.017, c)
    # a flat iron that was to hold both together, bolted over them and bent
    for y, a, b, tilt in ((0.505, -0.52, 0.56, 0.03), (0.75, -0.3, 0.36, -0.025)):
        off = lambda u: 0.13 + (0 if u < -0.2 else 0.1 * min(1, (u + 0.2) / 0.24) if u < 0.1 else 0.1 - 0.075 * max(0, (u - 0.2)) / 0.36)
        us = [a, -0.2, -0.06, 0.05, 0.2, b]; t = lambda u: y + tilt * u
        for q0, q1 in zip(us, us[1:]):
            k.poly('metal', [[(q0 * m, off(q0), t(q0) - 0.022), (q1 * m, off(q1), t(q1) - 0.022), (q1 * m, off(q1), t(q1) + 0.022), (q0 * m, off(q0), t(q0) + 0.022)]], RUST if y < 0.6 else 0x5f666b, (0, 1, 0))
        for u in (a + 0.05, b - 0.05): k.box('slats', (u - 0.014) * m, (u + 0.014) * m, off(u) - 0.01, off(u) + 0.014, t(u) - 0.014, t(u) + 0.014, 0x4c5056)
    # posts: the old one before it, the new one behind the edge, driven in askew, and one after it
    for u in (-0.62, 0.7):
        k.box('wall', (u - 0.05) * m, (u + 0.05) * m, -0.05, 0.05, -0.3, 1.0, COL['steel']); k.box('wall', (u - 0.055) * m, (u + 0.055) * m, -0.056, 0.056, 1.0, 1.012, COL['steelDark'])
        for y0 in (0.28, 0.52, 0.76): k.box('wall', (u - 0.04) * m, (u + 0.04) * m, -0.076, 0.076, y0 + 0.05, y0 + 0.17, COL['steelDark'])
    c0, c1, w = (0.13, -0.02), (0.165, 0.005), 0.05
    foot = [(c0[0] + a * w, c0[1] + b * w, -0.3) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; top = [(c1[0] + a * w, c1[1] + b * w, 1.1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    M = lambda p: (p[0] * m, p[1], p[2])
    for i, o in enumerate(((0, -1, 0), (m, 0, 0), (0, 1, 0), (-m, 0, 0))): j = (i + 1) % 4; k.poly('wall', [[M(foot[i]), M(foot[j]), M(top[j]), M(top[i])]], 0x7e8386, o)
    k.poly('wall', [[M(p) for p in top]], 0x7d6555, (0, 0, 1))


def crash_unit_l(k, L, D): crash_unit(k, L, D, -1)


def wall_unit(k, L, D):
    """One 3 m panel of the stadium's wall as Martin's photos of the circuit show it (47225010, b18a660c in his
    references, looked at only): three upright concrete slabs side by side, painted in one colour, two round holes high
    up in each, a hair's joint between slabs, a wider one between panels, small notches at the foot, bare concrete on top."""
    H, T = 1.1, 0.2
    W = L / 3
    for i in range(3):
        g0, g1 = (0.012 if i == 0 else 0.004), (0.012 if i == 2 else 0.004)
        u0, u1, ch = i * W + g0, (i + 1) * W - g1, 0.015
        for sg in (-1, 1):
            k.poly('wall', [
                [(u0 + ch, sg * T, -0.3), (u1 - ch, sg * T, -0.3), (u1 - ch, sg * T, H - ch), (u0 + ch, sg * T, H - ch)],
                [(u0, sg * (T - ch), -0.3), (u0 + ch, sg * T, -0.3), (u0 + ch, sg * T, H - ch), (u0, sg * (T - ch), H - ch)],
                [(u1 - ch, sg * T, -0.3), (u1, sg * (T - ch), -0.3), (u1, sg * (T - ch), H - ch), (u1 - ch, sg * T, H - ch)],
                [(u0 + ch, sg * T, H - ch), (u1 - ch, sg * T, H - ch), (u1 - ch, sg * (T - ch), H), (u0 + ch, sg * (T - ch), H)]], PAINT, (0, sg, 0.01))
            for f in (0.27, 0.73):
                uc, yc, r, n = u0 + (u1 - u0) * f, 0.84, 0.055, 8
                ring = [(uc + r * math.cos(2 * math.pi * (q + 0.5) / n), yc + r * 1.25 * math.sin(2 * math.pi * (q + 0.5) / n)) for q in range(n)]
                k.poly('slats', [[(u, sg * (T + 0.003), y) for u, y in ring]], 0x23262c, (0, sg, 0))
                # (the hole's lit lower lip)
                k.poly('slats', [[(uc - r * 0.75, sg * (T + 0.005), yc - r * 1.05), (uc + r * 0.75, sg * (T + 0.005), yc - r * 1.05), (uc + r * 0.55, sg * (T + 0.005), yc - r * 0.7), (uc - r * 0.55, sg * (T + 0.005), yc - r * 0.7)]], 0x8d8c90, (0, sg, 0))
            # the notch at the foot, by the slab's middle
            um = (u0 + u1) / 2
            k.poly('slats', [[(um - 0.07, sg * (T + 0.003), -0.05), (um + 0.07, sg * (T + 0.003), -0.05), (um + 0.05, sg * (T + 0.003), 0.07), (um - 0.05, sg * (T + 0.003), 0.07)]], 0x23262c, (0, sg, 0))
        k.poly('wall', [[(u0, -(T - ch), H), (u1, -(T - ch), H), (u1, T - ch, H), (u0, T - ch, H)]], COL['concrete'], (0, 0, 1))
        for uu, so in ((u0, -1), (u1, 1)):
            if (i == 0 and so < 0) or (i == 2 and so > 0):
                k.poly('wall', [[(uu, -(T - ch), -0.3), (uu, T - ch, -0.3), (uu, T - ch, H), (uu, -(T - ch), H)]], COL['concrete'], (so, 0, 0))


def lathe(k, kind, cu, cv, prof, n, col, turn=0.0):
    """A round thing about an upright axis at (cu, cv): prof is (radius, height) from the foot up, smooth across."""
    verts = [(cu + r * math.cos(2 * math.pi * i / n + turn), cv + r * math.sin(2 * math.pi * i / n + turn), y) for r, y in prof for i in range(n)]
    faces, outs = [], []
    for j in range(len(prof) - 1):
        dr, dy = prof[j + 1][0] - prof[j][0], prof[j + 1][1] - prof[j][1]
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n + turn
            faces.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
            outs.append((math.cos(a) * dy, math.sin(a) * dy, -dr))
    k.parts[kind].append(('smooth', (verts, faces, outs), col))


def tyre_unit(k, L, D):
    """A stack of four road tyres 0.62 m across: each a round shoulder and tread, a deep crease between two."""
    prof = []
    for t in range(4):
        y = t * 0.22
        prof += [(0.262, y), (0.305, y + 0.045), (0.31, y + 0.11), (0.305, y + 0.175)]
    prof.append((0.262, 0.88))
    lathe(k, 'wall', 0, 0, prof, 10, PAINT)
    lathe(k, 'wall', 0, 0, [(0.262, 0.88), (0.19, 0.872), (0.185, 0.80), (0.24, 0.74)], 10, PAINT)
    lathe(k, 'slats', 0, 0, [(0.24, 0.74), (0.001, 0.70)], 10, 0x17181b)


def fence_unit(k, L, D):
    """A post of the catch fence behind the pit wall: a galvanised angle 3.3 m tall on a foot plate, clamps for the mesh."""
    k.box('metal', -0.03, 0.03, -0.006, 0.006, -0.3, 3.3, COL['steel'])
    k.box('metal', -0.03, -0.018, -0.045, 0.006, -0.3, 3.3, COL['steel'])
    k.box('wall', -0.09, 0.09, -0.09, 0.09, -0.1, 0.03, COL['concrete'])
    for y in (0.3, 1.25, 2.2, 3.15):
        k.box('slats', -0.036, 0.036, 0.004, 0.02, y, y + 0.05, COL['steelDark'])


def lamp_unit(k, L, D):
    """The paddock's lamp post as in his photo of the grid: a round brown pole, a thin pale arm curving out of its top
    over the wall (+v, towards the track), a flat head."""
    lathe(k, 'wall', 0, 0, [(0.17, -0.3), (0.165, 0.0), (0.10, 10.0)], 10, 0x8a6b5c)
    lathe(k, 'wall', 0, 0, [(0.10, 10.0), (0.001, 10.05)], 10, 0x6d5449)
    lathe(k, 'metal', 0, 0, [(0.12, 9.45), (0.12, 9.6)], 10, COL['alu'])
    # the arm: a tube up out of the pole and over in a quarter bend, then level
    path = [(0.0, 9.6), (0.02, 10.35), (0.12, 10.62), (0.35, 10.78), (0.7, 10.84), (1.9, 10.9)]
    n, r = 6, 0.035
    verts, faces, outs = [], [], []
    for j, (v, y) in enumerate(path):
        a, b = path[max(0, j - 1)], path[min(len(path) - 1, j + 1)]
        tv, ty = b[0] - a[0], b[1] - a[1]; l = math.hypot(tv, ty); tv /= l; ty /= l
        for i in range(n):
            q = 2 * math.pi * i / n
            verts.append((r * math.cos(q), v - ty * r * math.sin(q), y + tv * r * math.sin(q)))
    for j in range(len(path) - 1):
        cv, cy = (path[j][0] + path[j + 1][0]) / 2, (path[j][1] + path[j + 1][1]) / 2
        for i in range(n):
            f = (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
            m = [sum(verts[x][c] for x in f) / 4 for c in range(3)]
            faces.append(f); outs.append((m[0], m[1] - cv, m[2] - cy))
    k.parts['metal'].append(('smooth', (verts, faces, outs), COL['alu']))
    k.box('metal', -0.14, 0.14, 1.75, 2.45, 10.86, 10.96, COL['alu'])
    k.box('slats', -0.11, 0.11, 1.8, 2.38, 10.845, 10.86, 0xf4efdc)


# name, recipe, the metres of a unit, its shade's picture, what stands beside it as an occluder. `--furniture railcrash railcrashl` bakes those alone
# (this list had been lost in a merge: the shade of `tyres` was baked with neighbours, so give it its own before it is baked again)
FURNITURE = [('rail', rail_unit, 2.0, 256, ()), ('railcrash', crash_unit, 2.0, 256, ()), ('railcrashl', crash_unit_l, 2.0, 256, ()), ('wallblock', wall_unit, 3.0, 256, ()),
             ('tyres', tyre_unit, 0.64, 256, ()), ('fencepost', fence_unit, 2.0, 128, ()), ('lamppost', lamp_unit, 1.0, 256, ())]


def srgb(hexv):
    c = [((hexv >> s) & 255) / 255 for s in (16, 8, 0)]
    return c


def make_object(name, parts, ground=0.0):
    bm = bmesh.new()
    colours = bm.loops.layers.color.new('col')
    closed, open_ = [], []
    for kind, geo, col, *rest in parts:
        c = srgb(col) + [1.0] if not isinstance(col, (list, tuple)) else None
        if kind == 'box':
            u0, u1, v0, v1, y0, y1 = geo
            P = lambda u, v, y: bm.verts.new((u, -v, y))       # Blender: x = u, y = -v, z = up
            vs = [P(u0, v0, y0), P(u1, v0, y0), P(u1, v1, y0), P(u0, v1, y0), P(u0, v0, y1), P(u1, v0, y1), P(u1, v1, y1), P(u0, v1, y1)]
            faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
            for f in faces:
                face = bm.faces.new([vs[i] for i in f])
                for l in face.loops: l[colours] = c
                closed.append(face)
        elif kind == 'smooth':
            verts, fs, outs = geo
            vs = [bm.verts.new((u, -v, y)) for u, v, y in verts]
            for f, out in zip(fs, outs):
                face = bm.faces.new([vs[i] for i in f])
                face.smooth = True
                for l in face.loops: l[colours] = c
                open_.append((face, out))
        else:
            out = rest[0] if rest else None
            for q in geo:
                vs = [bm.verts.new((u, -v, y)) for u, v, y in q]
                face = bm.faces.new(vs)
                for l, h in zip(face.loops, col if c is None else [None] * len(q)): l[colours] = c or srgb(h) + [1.0]       # (a colour a corner, where a list is given)
                (open_ if out else closed).append((face, out) if out else face)
    # nothing that can never be seen takes room in the shade's picture: faces wholly under the ground, and undersides
    # at the foot
    bmesh.ops.recalc_face_normals(bm, faces=closed)
    bm.normal_update()
    for f, (ou, ov, oy) in open_:
        if f.normal.x * ou - f.normal.y * ov + f.normal.z * oy < 0: f.normal_flip()
    bm.normal_update()
    gone = [f for f in bm.faces if max(v.co.z for v in f.verts) < ground + 0.02 or (f.normal.z < -0.9 and f.calc_center_median().z < ground + 0.1)]
    bmesh.ops.delete(bm, geom=gone, context='FACES_ONLY')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def bake_ao(obs, size, name, reach=1.2):
    """Ambient occlusion over `reach` metres into one shared lightmap UV of these objects, whatever stands in the scene
    throwing shade; the picture's path."""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = SAMPLES
    sc.cycles.seed = 42
    sc.world = sc.world or bpy.data.worlds.new('w')
    sc.world.light_settings.distance = reach
    for ob in obs:
        ob.data.uv_layers.new(name='bake')
    bpy.ops.object.select_all(action='DESELECT')
    for ob in obs: ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.lightmap_pack(PREF_CONTEXT='ALL_FACES', PREF_PACK_IN_ONE=True, PREF_NEW_UVLAYER=False, PREF_MARGIN_DIV=0.3)
    bpy.ops.object.mode_set(mode='OBJECT')
    img = bpy.data.images.new(name + '-ao', size, size, alpha=False, float_buffer=False)
    img.colorspace_settings.name = 'Non-Color'
    for ob in obs:
        mat = bpy.data.materials.new(ob.name + '-m'); mat.use_nodes = True
        node = mat.node_tree.nodes.new('ShaderNodeTexImage'); node.image = img
        mat.node_tree.nodes.active = node
        ob.data.materials.append(mat)
        ob.data.uv_layers.active = ob.data.uv_layers['bake']
    bpy.ops.object.select_all(action='DESELECT')
    for ob in obs: ob.select_set(True)
    sc.render.bake.margin = 6
    sc.render.bake.use_clear = True
    bpy.ops.object.bake(type='AO')
    path = os.path.join(OUT, name + '-ao.png')
    img.filepath_raw = path; img.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'BW'
    img.save()
    return path


def bake(obs, size, name, near=()):
    """Short-range ambient occlusion (1.2 m) into one shared lightmap UV of the building's pieces."""
    # the ground under it, as an occluder only (contact shade at the foot)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
    ground = [bpy.context.active_object]
    for u, v, r, h in near:                      # (what stands beside it, an occluder only)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=r, depth=h, location=(u, -v, h / 2))
        ground.append(bpy.context.active_object)
    path = bake_ao(obs, size, name)
    for o in ground: bpy.data.objects.remove(o)
    return path


def open_spot(path):
    """The middle of the shade picture's lightest 5 by 5 pixels (u, v from the foot)."""
    img = bpy.data.images.load(path)
    w, h = img.size
    px = np.array(img.pixels[:]).reshape(h, w, 4)[:, :, 0]
    low = np.min([px[2 + dy:h - 2 + dy, 2 + dx:w - 2 + dx] for dy in range(-2, 3) for dx in range(-2, 3)], axis=0)
    y, x = np.unravel_index(int(np.argmax(low)), low.shape)
    return ((x + 2.5) / w, (y + 2.5) / h)


def export(obs, path):
    """Triangles as the game reads them: per piece a count, then per corner Int16 position (1/200 m: u, y, v),
    Int8 normal, Uint8 colour (sRGB), Uint16 bake UV."""
    out = bytearray(struct.pack('<I', len(obs)))
    tris = 0
    for ob in obs:
        me = ob.data
        me.calc_loop_triangles()
        uv = me.uv_layers['bake'].data
        col = me.color_attributes['col'].data
        rows = []
        for t in me.loop_triangles:
            for li in t.loops:
                n = me.corner_normals[li].vector          # (a flat face's own, a round thing's smooth one)
                l = me.loops[li]; p = me.vertices[l.vertex_index].co
                c = col[li].color
                q = uv[li].uv
                rows.append(struct.pack('<hhhh bbbb BBBB HH',
                    round(p.x * 200), round(p.z * 200), round(-p.y * 200), 0,
                    round(n.x * 127), round(n.z * 127), round(-n.y * 127), 0,
                    *(round(min(1, max(0, x)) * 255) for x in (c[0], c[1], c[2])), 255,
                    round(min(1, max(0, q.x)) * 65535), round(min(1, max(0, q.y)) * 65535)))
        tris += len(me.loop_triangles)
        out += struct.pack('<I', len(rows)) + b''.join(rows)
    open(path, 'wb').write(out)
    return tris


def main():
    os.makedirs(OUT, exist_ok=True)
    man = {'recipe': RECIPE, 'samples': SAMPLES, 'blender': bpy.app.version_string, 'buildings': {}}
    if '--furniture' in args: man = json.load(open(os.path.join(OUT, 'manifest.json')))
    for name, const, fn, size in ([] if '--furniture' in args else BUILDINGS):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        L, D = const() if callable(const) else outline(const)
        k = Kit(); fn(k, L, D)
        obs = [make_object(name + '-' + kind, k.parts[kind]) for kind in ('wall', 'metal')]
        fine = [make_object(name + '-slats', k.parts['slats'])] if k.parts['slats'] else []
        # (Blender's colour attribute keeps the sRGB numbers as given: the game reads them as paddock.js's hex)
        ao = bake(obs, size, name)
        bin_path = os.path.join(OUT, name + '.bin')
        for ob in fine: ob.data.uv_layers.new(name='bake')
        tris = export(obs + fine, bin_path)
        h = hashlib.sha1(open(bin_path, 'rb').read() + open(ao, 'rb').read()).hexdigest()[:12]
        man['buildings'][name] = {'len': round(L, 3), 'depth': D, 'tris': tris, 'bin': os.path.getsize(bin_path), 'ao': os.path.getsize(ao), 'aoSize': size, 'hash': h}
        print(name, man['buildings'][name], flush=True)
    some = [n for n, *_ in FURNITURE if n in args]
    if not some: man['furniture'] = {}
    for name, fn, unit, size, near in [f for f in FURNITURE if not some or f[0] in some]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        k = Kit(); fn(k, unit, 1)
        obs = [make_object(name + '-' + kind, k.parts[kind]) for kind in ('wall', 'metal') if k.parts[kind]]
        fine = [make_object(name + '-slats', k.parts['slats'])] if k.parts['slats'] else []
        ao = bake(obs, size, name, near)
        bin_path = os.path.join(OUT, name + '.bin')
        # (what is too fine for the shade reads one open spot of it: the game draws a unit's own colours as one piece)
        lit = open_spot(ao)
        for ob in fine:
            layer = ob.data.uv_layers.new(name='bake')
            for d in layer.data: d.uv = lit
        tris = export(obs + fine, bin_path)
        h = hashlib.sha1(open(bin_path, 'rb').read() + open(ao, 'rb').read()).hexdigest()[:12]
        man['furniture'][name] = {'unit': unit, 'pieces': len(obs) + len(fine), 'tris': tris, 'bin': os.path.getsize(bin_path), 'ao': os.path.getsize(ao), 'aoSize': size, 'hash': h}
        print(name, man['furniture'][name], flush=True)
    json.dump(man, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
