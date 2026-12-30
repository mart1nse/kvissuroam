"""What the recipes of Biķernieki's things share (Martin, 24 Dec 2026: "create the bikernieki racing track ... go frame by frame to add all
the details in blender, as much as you can see"). Each recipe beside this file writes one page of models:

    /path/to/python-with-bpy tools/riga/bikernieki/blender/<page>.py [names of models]      # with names: only those are made, nothing written

-> public/data/riga/bake/bik<page>.bin, read by src/world/tln/bake.js and set down by src/world/riga/bikernieki.js as copies.

A thing beside the track has u along the track and v away from it: the face a driver sees is v = 0 and looks to -v (south in the kit's
own frame), its middle along the track u = 0, its foot y = 0. What is repeated along the lap is one bay whose ends meet the next bay's.
Kinds seen near and far have a second shape, <name>far, of a tenth of the triangles. The near shapes wear one picture rendered in Blender
(gear.py, dress.py: worn paint, zinc, old boards, cloth); photographs and the two videos are looked at only. No people, no real firm's name.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
ONLY = [a for a in sys.argv[1:] if not a.startswith('-')]; sys.argv = sys.argv[:1]
sys.path[:0] = [os.path.join(ROOT, 'tools', 'tln', 'blender')]
import bpy                                                        # noqa: E402,F401
from mathutils import Vector                                      # noqa: E402,F401
import parts                                                      # noqa: E402
from parts import PAINT, Face, Kit, dim, facade, mixed, opening, soft, write      # noqa: E402,F401

parts.OUT = os.path.join(ROOT, 'public', 'data', 'riga', 'bake'); os.makedirs(parts.OUT, exist_ok=True)
parts.hold(0.55)                                                  # (how far a strong colour is drawn towards the game's pastel: 1 all the way)
FRONT, BACK, UP, DOWN = (0, -1, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1)
# the circuit's own colours: light enough to read under the wood's shade (dark steel of the part `metal` goes near black there)
CONC, CONC2, MOSS, MOSS2, WHITEW = 0xb4b0a6, 0x9b978d, 0x7f8a5c, 0x5f6b48, 0xe9e8e3
RUST, RUST2, GALV, STEEL = 0x9a6148, 0x7c4c3b, 0xaeb4b9, 0x8f979e
RUBBER, BELT, BELT2, RED, WHITE = 0x3a3b41, 0x33343a, 0x6e4a42, 0xc25049, 0xeeece7
WOOD, OLDWOOD, YELLOW, BLUE, GREEN = 0xa88f70, 0x8d8478, 0xe2bd4a, 0x5f8fbe, 0x6f9a6a


def shaded(k, reach=1.0, strength=0.65, ground=0.0, rays=28): return k.shade(reach=reach, rays=rays, strength=strength, ground=ground)


def tris(k): return sum(len(f.p) - 2 for f in k.f)


def bake(page, makers):
    """makers: {name: a function that gives its Kit}. All of them written; or with names on the command line only those made and weighed."""
    kits = {}
    for name, fn in makers.items():
        if ONLY and name not in ONLY: continue
        k = kits[name] = fn()
        if page in ('pit', 'posts', 'more', 'fences', 'back', 'stands') and not name.endswith('far'): import dress; dress.wear(k, name)
        print(f'{name:22s} {tris(kits[name]):6d} triangles')
    if not ONLY: write('bik' + page, kits)
