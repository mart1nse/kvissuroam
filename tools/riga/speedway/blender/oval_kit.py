"""What the recipes of the Biķernieki speedway share (Martin, 27 Dec 2026: "build also the speedway track. go frame by frame and all in blender").
The circuit's own kit (tools/riga/bikernieki/blender/bik.py) and its concrete stands (stands.py), written to files of this track's own:

    /path/to/python-with-bpy tools/riga/speedway/blender/<page>.py [names]      # with names: only those are made, nothing written

A thing has u along its front and v away from who looks at it: the face seen is v = 0 and looks to -v, +u is the looker's LEFT, its foot y = 0.
A kind seen far too has a second shape, <name>far, of a tenth of the triangles. No picture, nobody, no real firm's name: the boards say what
speedway people say.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path[:0] = [HERE, os.path.join(HERE, '..'), os.path.join(ROOT, 'tools', 'riga', 'bikernieki', 'blender')]
import bpy                                                        # noqa: E402
import bik                                                        # noqa: E402
bik.bake = lambda *a: None                                        # (the circuit's own stands are only read from)
from bik import *                                                 # noqa: E402,F401,F403
from bik import ONLY, tris, write                                 # noqa: E402

LIME, INK, INK2, CREAM = 0xcfe04a, 0x2f323a, 0x3d414a, 0xf0ead2


def bake(page, makers):
    kits = {}
    for name, fn in makers.items():
        if ONLY and name not in ONLY: continue
        kits[name] = fn(); print(f'{name:18s} {tris(kits[name]):6d} triangles')
    if not ONLY: write('speedway' + page, kits)


_words = {}


_face = bpy.data.fonts.load(os.path.join(ROOT, 'public', 'fonts', 'russo-one-latin.woff2'))      # (the game's own lettering, Russo One, OFL)


def outline(text, bold=0, lean=.16):
    """A line of capitals as flat triangles, 1 high, from 0 on."""
    key = (text, bold, lean)
    if key in _words: return _words[key]
    c = bpy.data.curves.new('t', 'FONT'); c.font = _face; c.body = text; c.resolution_u = 1; c.offset = bold; c.shear = lean; c.space_character = 1.06; c.fill_mode = 'FRONT'
    o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update()
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
    V = [(v.co.x, v.co.y) for v in me.vertices]; T = [[V[i] for i in t.vertices] for t in me.loop_triangles]
    xs = [p[0] for t in T for p in t]; ys = [p[1] for t in T for p in t]; x0, y0, h = min(xs), min(ys), max(ys) - min(ys)
    T = [[((x - x0) / h, (y - y0) / h) for x, y in t] for t in T]
    bpy.data.objects.remove(o); bpy.data.curves.remove(c)
    _words[key] = (T, (max(xs) - x0) / h); return _words[key]


def say(k, text, u, y, h, col, v=-.012, wide=1.0, place=None, part='paint', out=FRONT, fit=None, **kw):
    """text with its middle at u, its foot at y, h high, on a face at v. place(a, b): where a point a metres left of the middle and b up lies
    (a bent face); fit: no longer than this."""
    T, w = outline(text, **kw)
    if fit and w * h * wide > fit: wide = fit / (w * h)
    for t in T:
        p = [((w / 2 - x) * h * wide, y + b * h) for x, b in t]
        k.face(part, [place(u + a, b) if place else (u + a, v, b) for a, b in p], col, out)


def pic(k, polys, u, y, s, col, v=-.012):
    """A sign cut out of the face: polys of [(x, y)...] with x to the looker's right, s their size."""
    for p in polys:
        for i in range(1, len(p) - 1, 2): k.face('paint', [(u - a * s, v, y + b * s) for a, b in ([p[0], *p[i:i + 3]])], col, FRONT)


def disc(x, y, r, n=10, hole=0.0):
    a = [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    if not hole: return [a]
    b = [(x + hole * math.cos(2 * math.pi * i / n), y + hole * math.sin(2 * math.pi * i / n)) for i in range(n)]
    return [[a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]] for i in range(n)]


BIKE = [*disc(-.55, .3, .3, 10, .22), *disc(.55, .32, .32, 10, .24), [(-.55, .3), (-.1, .22), (.1, .3), (-.1, .62)], [(-.1, .62), (.22, .7), (.3, .62), (.05, .34)], [(.22, .78), (.3, .8), (.58, .34), (.5, .32)], [(.1, .86), (.34, .84), (.34, .78), (.1, .8)]]
CARP = [[(-.9, .18), (.9, .18), (.92, .42), (-.92, .46)], [(-.55, .45), (.42, .45), (.18, .72), (-.36, .72)], *disc(-.52, .17, .17, 8), *disc(.55, .17, .17, 8)]
CUP = [[(-.3, .9), (.3, .9), (.16, .42), (-.16, .42)], [(-.05, .42), (.05, .42), (.05, .16), (-.05, .16)], [(-.2, .16), (.2, .16), (.2, .05), (-.2, .05)]]
FLAG = [[(-.42, .02), (-.36, .02), (-.36, .95), (-.42, .95)], *[[(-.34 + i * .2, .45 + j * .16), (-.14 + i * .2, .45 + j * .16), (-.14 + i * .2, .61 + j * .16), (-.34 + i * .2, .61 + j * .16)] for i in range(4) for j in range(3) if (i + j) % 2 == 0]]
HELM = [[(-.4, .2), (.12, .2), (.12, .5), (-.45, .55)], [(-.45, .55), (.12, .5), (.4, .62), (-.2, .88)], [(-.2, .88), (.4, .62), (.3, .8), (.06, .92)]]
