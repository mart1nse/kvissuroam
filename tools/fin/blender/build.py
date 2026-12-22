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
    # ground floor: a concrete body set back 0.25 m behind piers, so the doors stand in real reveals
    k.box('wall', 0, L, -D, -0.25, -0.5, 2.9, COL['wallGrey'])
    doors = [u for u in [2.0 + 4.5 * i for i in range(10)] if u < L - 1]
    edges = [0.0]
    for u in doors: edges += [u - 0.55, u + 0.55]
    edges.append(L)
    for i in range(0, len(edges), 2):
        if edges[i + 1] - edges[i] > 0.02: k.box('wall', edges[i], edges[i + 1], -0.25, 0, -0.5, 2.9, COL['wallGrey'])
    for u in doors:
        k.box('wall', u - 0.55, u + 0.55, -0.25, 0, 2.2, 2.9, COL['wallGrey'])                   # the lintel
        k.box('metal', u - 0.5, u + 0.5, -0.22, -0.18, -0.02, 2.2, COL['door'])                     # the door in its reveal
        k.box('metal', u + 0.3, u + 0.38, -0.18, -0.12, 0.95, 1.05, COL['steel'])                   # its handle
        k.box('metal', u - 0.75, u + 0.75, -0.02, 0.6, 2.45, 2.55, COL['steelDark'])                # a small hood over it
    k.box('wall', -0.02, L + 0.02, -D - 0.02, 0.02, -0.5, 0.35, COL['base'])                        # the plinth
    # the floor's edge: a slab that runs out over the balcony
    k.box('wall', -0.1, L + 0.1, -D - 0.1, 0.15, 2.9, 3.15, COL['base'])
    # upper floor: white walls, the glazing set 0.35 m back behind a head band and a sill, mullions in front of it
    k.box('wall', 0.2, L - 0.2, -D + 0.2, -0.6, 3.15, 5.65, COL['wall'])
    k.box('metal', 0.45, L - 0.45, -0.36, -0.34, 3.35, 5.35, COL['glass'])
    k.box('metal', 0.45, L - 0.45, -0.6, -0.36, 3.35, 5.35, COL['inside'])                          # the room behind
    k.box('wall', 0.2, L - 0.2, -0.6, -0.2, 3.15, 3.35, COL['white'])                               # sill
    k.box('wall', 0.2, L - 0.2, -0.6, -0.2, 5.35, 5.65, COL['white'])                               # head
    for u in (0.2, L - 0.45): k.box('wall', u, u + 0.25, -0.6, -0.2, 3.35, 5.35, COL['white'])
    n = max(2, round((L - 0.9) / 1.25))
    for i in range(1, n): u = 0.45 + (L - 0.9) * i / n; k.box('metal', u - 0.04, u + 0.04, -0.34, -0.26, 3.35, 5.35, COL['frame'])
    k.box('metal', 0.45, L - 0.45, -0.34, -0.27, 4.55, 4.61, COL['frame'])                         # a transom
    # windows on the back and the ends, in frames standing out of the wall
    for u in [1.5 + 3.0 * i for i in range(8) if 1.5 + 3.0 * i < L - 1.5]:
        k.box('metal', u - 0.6, u + 0.6, -D + 0.16, -D + 0.2, 3.6, 4.8, COL['glass'])
        for (a, b, c, d) in ((u - 0.66, u + 0.66, 4.8, 4.88), (u - 0.66, u + 0.66, 3.52, 3.6)): k.box('metal', a, b, -D + 0.14, -D + 0.22, c, d, COL['white'])
    # the roof: a slab with a deep fascia, a low parapet and two boxes of plant on it
    k.box('wall', -0.4, L + 0.4, -D - 0.4, 0.4, 5.65, 6.0, COL['white'])
    k.box('wall', -0.4, L + 0.4, -D - 0.4, 0.4, 5.6, 5.65, COL['base'])                            # the fascia's shadow line
    for (a, b, c, d) in ((-0.4, L + 0.4, 0.3, 0.4), (-0.4, L + 0.4, -D - 0.4, -D - 0.3), (-0.4, -0.3, -D - 0.4, 0.4), (L + 0.3, L + 0.4, -D - 0.4, 0.4)):
        k.box('wall', a, b, c, d, 6.0, 6.25, COL['white'])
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
    eave, rise, over = 4.1, 1.1, 0.45
    k.box('wall', 0, L, -D, 0, -0.6, eave, COL['wallGrey'])
    for v in ((-0.04, 0.0), (-D, -D + 0.04)): pass
    k.box('wall', -0.03, L + 0.03, -D - 0.03, 0.03, -0.6, 0.4, COL['base'])                        # the plinth
    # the gables: triangles over the eaves, with a verge board
    for u, out in ((0.0, -1), (L, 1)):
        k.poly('wall', [[(u, 0, eave), (u, -D / 2, eave + rise), (u, -D, eave)]], COL['wallGrey'], (out, 0, 0))
    # the teal band on the long side to the track (+v), proud of the wall, with its light stripe
    k.box('wall', 0.5, L - 0.5, 0, 0.06, 1.9, 3.4, COL['teal'])
    k.box('wall', 3.0, L - 3.0, 0.06, 0.08, 2.45, 2.85, COL['tealLight'])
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
        k.poly('metal', [top], COL['green'], (0, side * slope, 1))
        bot = [(p[0], p[1], p[2] - 0.12) for p in top]
        k.poly('metal', [bot], COL['greenDark'], (0, -side * slope, -1))
        k.poly('metal', [[top[0], top[1], bot[1], bot[0]]], COL['greenDark'], (0, side, 0))          # the fascia
        for u0, uo in ((-over, -1), (L + over, 1)):
            k.poly('metal', [[(u0, v_e, ye), (u0, -D / 2, eave + rise), (u0, -D / 2, eave + rise - 0.12), (u0, v_e, ye - 0.12)]], COL['greenDark'], (uo, 0, 0))
        u = -over + 0.3
        nv, ny = side * slope, 1.0
        nl = math.hypot(nv, ny); nv, ny = nv / nl, ny / nl
        while u < L + over - 0.2:
            h, w = 0.05, 0.02
            a, b = (v_e, ye), (-D / 2, eave + rise)
            def at(p, du, dh): return (u + du, p[0] + nv * dh, p[1] + ny * dh)
            k.poly('slats', [[at(a, -w, h), at(a, w, h), at(b, w, h), at(b, -w, h)]], COL['greenDark'], (0, nv, ny))
            k.poly('slats', [[at(a, -w, 0), at(a, -w, h), at(b, -w, h), at(b, -w, 0)]], COL['greenDark'], (-1, 0, 0))
            k.poly('slats', [[at(a, w, h), at(a, w, 0), at(b, w, 0), at(b, w, h)]], COL['greenDark'], (1, 0, 0))
            u += 0.6
        # a ridge cap, the gutter and two downpipes
        k.box('metal', -over, L + over, -D / 2 - 0.15, -D / 2 + 0.15, eave + rise - 0.02, eave + rise + 0.06, COL['greenDark'])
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


def wall_unit(k, L, D):
    """A 2 m concrete block of the stadium's wall: the safety profile (a toe, a slope, a steep upper face), chamfered
    ends with a joint between blocks, two round lifting holes through its upper part."""
    prof = [(-0.3, 0.30), (0.08, 0.30), (0.33, 0.20), (1.06, 0.15), (1.1, 0.12)]     # (height, half thickness)
    g = 0.012                          # half the joint
    u0, u1 = g, L - g
    ch = 0.025                         # the ends' chamfer
    for sg in (-1, 1):
        quads = []
        for (ya, ta), (yb, tb) in zip(prof, prof[1:]):
            quads.append([(u0 + ch, sg * ta, ya), (u1 - ch, sg * ta, ya), (u1 - ch, sg * tb, yb), (u0 + ch, sg * tb, yb)])
            # the chamfers at both ends
            quads.append([(u0, sg * (ta - ch), ya), (u0 + ch, sg * ta, ya), (u0 + ch, sg * tb, yb), (u0, sg * (tb - ch), yb)])
            quads.append([(u1 - ch, sg * ta, ya), (u1, sg * (ta - ch), ya), (u1, sg * (tb - ch), yb), (u1 - ch, sg * tb, yb)])
        k.poly('wall', quads, PAINT, (0, sg, 0))
    top = prof[-1]
    k.poly('wall', [[(u0 + ch, -top[1], top[0]), (u1 - ch, -top[1], top[0]), (u1 - ch, top[1], top[0]), (u0 + ch, top[1], top[0])],
                    [(u0, -(top[1] - ch), top[0]), (u0 + ch, -top[1], top[0]), (u0 + ch, top[1], top[0]), (u0, top[1] - ch, top[0])],
                    [(u1 - ch, -top[1], top[0]), (u1, -(top[1] - ch), top[0]), (u1, top[1] - ch, top[0]), (u1 - ch, top[1], top[0])]], COL['concrete'], (0, 0, 1))
    for uu, so in ((u0, -1), (u1, 1)):
        quads = []
        for (ya, ta), (yb, tb) in zip(prof, prof[1:]):
            quads.append([(uu, -(ta - ch), ya), (uu, ta - ch, ya), (uu, tb - ch, yb), (uu, -(tb - ch), yb)])
        k.poly('wall', quads, COL['concrete'], (so, 0, 0))
    # the lifting holes: a round recess on each face of the steep part, 7 cm across, 4 cm deep, dark at its back
    for uc in (L * 0.3, L * 0.7):
        for sg in (-1, 1):
            yc, r, n = 0.82, 0.07, 10
            t = 0.20 + (0.15 - 0.20) * (yc - 0.33) / (1.06 - 0.33)
            ring = [(uc + r * math.cos(2 * math.pi * i / n), yc + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
            for i in range(n):
                (ua, ya), (ub, yb) = ring[i], ring[(i + 1) % n]
                k.poly('wall', [[(ua, sg * t, ya), (ub, sg * t, yb), (ub, sg * (t - 0.04), yb), (ua, sg * (t - 0.04), ya)]], COL['concrete'], (uc - (ua + ub) / 2, 0, yc - (ya + yb) / 2))
            k.poly('slats', [[(u, sg * (t - 0.04), y) for u, y in (ring if sg > 0 else ring[::-1])]], 0x30343a, (0, sg, 0))


FURNITURE = [('rail', rail_unit, 2.0, 256), ('wallblock', wall_unit, 2.0, 256)]


def srgb(hexv):
    c = [((hexv >> s) & 255) / 255 for s in (16, 8, 0)]
    return c


def make_object(name, parts):
    bm = bmesh.new()
    colours = bm.loops.layers.color.new('col')
    closed, open_ = [], []
    for kind, geo, col, *rest in parts:
        c = srgb(col) + [1.0]
        if kind == 'box':
            u0, u1, v0, v1, y0, y1 = geo
            P = lambda u, v, y: bm.verts.new((u, -v, y))       # Blender: x = u, y = -v, z = up
            vs = [P(u0, v0, y0), P(u1, v0, y0), P(u1, v1, y0), P(u0, v1, y0), P(u0, v0, y1), P(u1, v0, y1), P(u1, v1, y1), P(u0, v1, y1)]
            faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
            for f in faces:
                face = bm.faces.new([vs[i] for i in f])
                for l in face.loops: l[colours] = c
                closed.append(face)
        else:
            out = rest[0] if rest else None
            for q in geo:
                vs = [bm.verts.new((u, -v, y)) for u, v, y in q]
                face = bm.faces.new(vs)
                for l in face.loops: l[colours] = c
                (open_ if out else closed).append((face, out) if out else face)
    # nothing that can never be seen takes room in the shade's picture: faces wholly under the ground, and undersides
    # at the foot
    bmesh.ops.recalc_face_normals(bm, faces=closed)
    bm.normal_update()
    for f, (ou, ov, oy) in open_:
        if f.normal.x * ou - f.normal.y * ov + f.normal.z * oy < 0: f.normal_flip()
    bm.normal_update()
    gone = [f for f in bm.faces if max(v.co.z for v in f.verts) < 0.02 or (f.normal.z < -0.9 and f.calc_center_median().z < 0.1)]
    bmesh.ops.delete(bm, geom=gone, context='FACES_ONLY')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def bake(obs, size, name):
    """Short-range ambient occlusion (1.2 m) into one shared lightmap UV of the building's pieces."""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = SAMPLES
    sc.cycles.seed = 42
    sc.world = sc.world or bpy.data.worlds.new('w')
    sc.world.light_settings.distance = 1.2
    # the ground under it, as an occluder only (contact shade at the foot)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
    ground = bpy.context.active_object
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
    bpy.data.objects.remove(ground)
    return path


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
            n = t.normal
            for li in t.loops:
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
    man['furniture'] = {}
    for name, fn, unit, size in FURNITURE:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        k = Kit(); fn(k, unit, 1)
        obs = [make_object(name + '-' + kind, k.parts[kind]) for kind in ('wall', 'metal') if k.parts[kind]]
        fine = [make_object(name + '-slats', k.parts['slats'])] if k.parts['slats'] else []
        ao = bake(obs, size, name)
        bin_path = os.path.join(OUT, name + '.bin')
        for ob in fine: ob.data.uv_layers.new(name='bake')
        tris = export(obs + fine, bin_path)
        h = hashlib.sha1(open(bin_path, 'rb').read() + open(ao, 'rb').read()).hexdigest()[:12]
        man['furniture'][name] = {'unit': unit, 'pieces': len(obs) + len(fine), 'tris': tris, 'bin': os.path.getsize(bin_path), 'ao': os.path.getsize(ao), 'aoSize': size, 'hash': h}
        print(name, man['furniture'][name], flush=True)
    json.dump(man, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1)


main()
