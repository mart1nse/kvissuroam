"""What Riga's landmarks are made with: Helsinki's kit (tools/hel/blender/hel.py: Site, Turn, Leaf, slabs, walls, columns, domes) pointed at Riga's map, and
the shapes Riga's own recipes share. A recipe is a file beside this one:

    from riga import Site, WHITE, STONE, ...
    S = Site('melngalvji', (497, 498), 6.1)       # the game's x, z and the ground there (tools/riga/README.md: x = E - 506000, z = 312000 - N, y LAS-2000.5)
    ...
    S.save(dict(main=k, fine=kf))

It writes public/data/riga/bake/<name>.bin, its line in src/world/riga/remaster.json and its line in src/world/riga/plan.json, which src/world/riga/marks.js
lays. Bake coordinates reach 163 m from a Site's middle at most. Two recipes may run side by side: the two lists are written one at a time (`Site.save`).
"""
import fcntl
import os
import sys

os.environ['MARKS'] = 'riga'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'hel', 'blender'))
from hel import *                                                 # noqa: E402,F401,F403
from hel import M, PLAN, R2, ROOT, TOWN                           # noqa: E402,F401
from hel import Site as _Site                                     # noqa: E402

assert TOWN == 'riga'


class Site(_Site):
    def save(self, kits, name=None, **o):
        with open(os.path.join(os.environ.get('TMPDIR', '/tmp'), 'riga-marks.lock'), 'w') as fh:
            fcntl.flock(fh, fcntl.LOCK_EX); super().save(kits, name, **o)
