"""What Tartu's five spots of 26 Dec 2026 are made with (the cathedral's ruins, St John's, the Town Hall Square, the Snail Tower, the railway station): Helsinki's kit
(tools/hel/blender/hel.py: Site, Turn, Leaf, slabs, walls, columns, domes) pointed at Tartu's map, with the brick and stone tools of Riga's churches (brickwork.py) beside it.

    from tartu import Site, B, dim, ...
    S = Site('toomkirik', (990, 2850), 32.4)      # the game's x, z and the ground there (tools/tartu/README.md: x = E - 657800, z = 6477150 - N, y LAS - 34)
    ...
    S.save(dict(main=k, fine=kf))

It writes public/data/tartu/bake/<name>.bin, its line in src/world/tartu/remaster.json and its line in src/world/tartu/plan.json, which src/world/tartu/places.js lays.
Bake coordinates reach 163 m from a Site's middle at most.
"""
import os
import sys

os.environ['MARKS'] = 'tartu'
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.join(HERE, '..', '..')
for q in (('riga', 'blender'), ('tln', 'blender'), ('hel', 'blender')): sys.path.insert(1, os.path.join(TOOLS, *q))
from hel import *                                                 # noqa: E402,F401,F403
from hel import M, PLAN, R2, ROOT, TOWN, Site                     # noqa: E402,F401

assert TOWN == 'tartu'
sys.modules['riga'] = sys.modules[__name__]                       # (brickwork.py and skykit.py ask `riga` for the kit: here it is this one)
import mathutils                                                  # noqa: E402,F401
