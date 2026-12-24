"""Street art for the walls everybody paints on (Suvilahti's skate park, the long wall by the net company's halls, the containers): fat leaning words with
their outline, block and light, and animals between them. All of it is the game's own: the words are common ones, nothing is copied from a real wall. Flat
shapes in one plane, each cut out of those behind it, so nothing lies on anything and nothing flickers. `mural` in blocks.py lays it on a wall.

    paint(length, height, seed) -> [(polygon in metres, colour below, colour above)], and the grounds alone the same way (what is seen from afar)
"""
import math
import random

import bpy
from shapely import constrained_delaunay_triangles, coverage_simplify, set_precision
from shapely.affinity import rotate, scale, skew, translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

WORDS = ('LINNA', 'RING', 'KAASU', 'NEON', 'VOLT', 'HILA', 'TURBO', 'SUVI', 'KOLO', 'BOOST', 'APEX', 'RUMBA', 'SLIDE', 'KUMI', 'YÖ', 'LOKKI', 'MERI', 'GRIP', 'KIPINÄ', 'DRIFT')
# a ground below and above, the letters' two colours, their block, a light one
PALETTES = ((0x6fc4c2, 0xb9e2d4, 0xe2574f, 0xf6b04c, 0x2f2a3a, 0xfbf4e2), (0x4a4f86, 0x8e6fb0, 0xf3d54e, 0xf79a4a, 0x241f33, 0xfff6df), (0xf0d9b0, 0xf7ead0, 0x3a7fb8, 0x7ad0c4, 0x232d44, 0xffffff),
            (0x2e3340, 0x545b70, 0xee7fae, 0xf9c3d2, 0x15161d, 0xfdf3f0), (0xe88f6c, 0xf4c79a, 0x5a3f8c, 0x9b6fc4, 0x2a1d3d, 0xfbe9d8), (0x86b872, 0xcfe0a2, 0xf4f1ea, 0xd9d3e6, 0x2c3a34, 0xffffff),
            (0xb8c4d6, 0xe2e6ec, 0x4fa36a, 0xb9d85e, 0x1f3329, 0xfafde8), (0x9c4b5c, 0xd9828a, 0x5fc0d0, 0xbfeadf, 0x2b1a26, 0xf4fffb))
HAND = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
_glyphs = {}


def glyph(ch):
    """A letter a metre high, blown up a little so that its corners are round."""
    if ch not in _glyphs:
        cu = bpy.data.curves.new('g', 'FONT'); cu.body = ch; cu.size = 1 / 0.727; cu.resolution_u = 2; cu.font = bpy.data.fonts.load(HAND, check_existing=True); ob = bpy.data.objects.new('g', cu)
        bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.update(); ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh()
        g = unary_union([Polygon([me.vertices[i].co[:2] for i in f.vertices]).buffer(0.001) for f in me.polygons]); ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
        _glyphs[ch] = g.buffer(0.055, 2).simplify(0.018)
    return _glyphs[ch]


def word(text, r, pal):
    """A leaning word one high: letters over one another, an outline, its block down to one side, splashes and drips."""
    low, high, block, light = pal[2:]; x = 0.0; L = []
    for ch in text:
        g = glyph(ch); x0, y0, x1, y1 = g.bounds; q = r.uniform(0.86, 1.12); g = scale(translate(g, -x0, 0), r.uniform(0.95, 1.2), q, origin=(0, 0)); g = rotate(g, r.uniform(-7, 7), 'center')
        g = translate(g, x, r.uniform(-0.05, 0.05)); L.append(g); x += (x1 - x0) * 1.07 - 0.03
    L = [skew(g, 10, 0, origin=(0, 0)) for g in L]; body = unary_union(L); out = body.buffer(0.075, 2).simplify(0.02); s = r.choice((-1, 1)); deep = unary_union([translate(out, s * 0.035 * i, -0.03 * i) for i in range(5)]).simplify(0.02)
    F = []
    for i, g in enumerate(L):
        x0, y0, x1, y1 = g.bounds; t = translate(g, 0.05, -0.06); F.append((g.difference(t).buffer(-0.012).intersection(box(x0, y0 + (y1 - y0) * 0.55, x1, y1)), light, light))        # (light from the upper left)
        for g2 in L[i + 1:]: g = g.difference(g2.buffer(0.05, 2))
        F.append((g, low, high))
    F += [(out, block, block), (deep.difference(out).buffer(0), light if r.random() < 0.35 else block, block), (deep.buffer(0.07, 2).simplify(0.03), light, light)]
    for _ in range(3): q = r.uniform(*body.bounds[::2]); F.append((LineString([(q, 0.0), (q, -r.uniform(0.15, 0.45))]).buffer(0.022, 1), block, block))
    return F


def blob(pts, w=0.0): return Polygon(pts).buffer(w, 3) if w else Polygon(pts)


def animal(kind, r, pal):
    """Beasts one high, each in the wall's colours, from the front layer to the back."""
    low, high, block, light = pal[2:]; E = lambda x, y, a, b=None, n=5: scale(Point(0, 0).buffer(1, n), a, b or a, origin=(0, 0)).__class__(translate(scale(Point(0, 0).buffer(1, n), a, b or a, origin=(0, 0)), x, y)); eye = lambda x, y, a: [(E(x + a * 0.25, y + a * 0.3, a * 0.3), 0xffffff, 0xffffff), (E(x, y, a * 0.62), 0x1b1a20, 0x1b1a20), (E(x, y, a), light, light)]
    F = []
    if kind == 'owl':
        F += [(Polygon([(0.5, 0.62), (0.42, 0.72), (0.58, 0.72)]), 0xf0a23c, 0xf0a23c)] + eye(0.33, 0.76, 0.15) + eye(0.67, 0.76, 0.15)
        F += [(E(0.3 + 0.2 * (i % 3) + (0.1 if i > 2 else 0), 0.42 - 0.13 * (i // 3), 0.075, 0.05, 3), light, light) for i in range(5)]
        F += [(E(0.5, 0.3, 0.27, 0.32), high, high), (E(0.1, 0.35, 0.12, 0.33), block, low), (E(0.9, 0.35, 0.12, 0.33), block, low), (unary_union([E(0.5, 0.42, 0.42, 0.46), Polygon([(0.12, 0.66), (0.1, 1.05), (0.42, 0.86)]), Polygon([(0.88, 0.66), (0.9, 1.05), (0.58, 0.86)])]), low, high)]
    elif kind == 'seal':
        F += eye(0.33, 0.66, 0.085) + eye(0.67, 0.66, 0.085) + [(E(0.5, 0.53, 0.07, 0.045), 0x1b1a20, 0x1b1a20)] + [(LineString([(0.5 + s * 0.12, 0.47 - i * 0.04), (0.5 + s * 0.42, 0.5 - i * 0.07)]).buffer(0.008, 1), block, block) for s in (-1, 1) for i in range(3)]
        F += [(E(0.5, 0.46, 0.2, 0.12), light, light)] + [(E(x, y, 0.05, 0.035, 3).difference(E(x, y, 0.025, 0.016, 3)), light, light) for x, y in ((0.2, 0.25), (0.38, 0.14), (0.62, 0.17), (0.8, 0.27), (0.5, 0.9))]
        F += [(unary_union([E(0.5, 0.6, 0.34, 0.33), E(0.5, 0.12, 0.52, 0.32)]).intersection(box(-1, 0, 2, 2)), low, high)]
    elif kind == 'hare':
        F += eye(0.36, 0.42, 0.095) + eye(0.64, 0.42, 0.095) + [(Polygon([(0.5, 0.24), (0.45, 0.31), (0.55, 0.31)]), 0xee7fae, 0xee7fae), (box(0.46, 0.09, 0.497, 0.19), 0xffffff, 0xffffff), (box(0.503, 0.09, 0.54, 0.19), 0xffffff, 0xffffff)]
        F += [(rotate(E(0.3, 0.86, 0.045, 0.2), 8), 0xee7fae, 0xf9c3d2), (rotate(E(0.72, 0.84, 0.045, 0.2), -20), 0xee7fae, 0xf9c3d2), (unary_union([E(0.5, 0.33, 0.33, 0.31), rotate(E(0.3, 0.84, 0.095, 0.29), 8), rotate(E(0.72, 0.82, 0.095, 0.29), -20)]), low, high)]
    elif kind == 'fish':
        F += eye(0.3, 0.58, 0.1) + [(LineString([(0.52 + i * 0.17, 0.72 - i * 0.03), (0.6 + i * 0.17, 0.5), (0.52 + i * 0.17, 0.28 + i * 0.03)]).buffer(0.022, 1), light, light) for i in range(4)] + [(Polygon([(0.03, 0.46), (0.2, 0.4), (0.22, 0.44), (0.05, 0.5)]), block, block)]
        F += [(unary_union([scale(E(0, 0, 1), 0.62, 0.34).intersection(box(-1, -1, 1, 1)).__class__(translate(scale(E(0, 0, 1), 0.62, 0.34), 0.62, 0.5)), Polygon([(1.12, 0.5), (1.55, 0.92), (1.42, 0.5), (1.55, 0.08)]), Polygon([(0.45, 0.78), (0.75, 1.02), (0.95, 0.72)])]), low, high)]
    else:                                                             # (a touring car in full slide, smoke behind it)
        wheel = lambda x: [(E(x, 0.2, 0.08), light, light), (E(x, 0.2, 0.18), 0x1b1a20, 0x1b1a20)]
        F += wheel(0.42) + wheel(1.42) + [(Polygon([(0.62, 0.62), (0.72, 0.84), (0.95, 0.84), (0.95, 0.62)]), 0xbfeadf, 0xffffff), (Polygon([(1.0, 0.62), (1.0, 0.84), (1.2, 0.84), (1.36, 0.62)]), 0xbfeadf, 0xffffff), (Polygon([(0.12, 0.42), (1.8, 0.42), (1.8, 0.5), (0.12, 0.5)]), light, light)]
        F += [(Polygon([(0.08, 0.2), (0.1, 0.52), (0.5, 0.6), (0.68, 0.92), (1.24, 0.92), (1.48, 0.62), (1.84, 0.58), (1.86, 0.2)]).buffer(0.03, 2), low, high), (box(1.66, 0.66, 1.98, 0.71), block, block), (box(1.76, 0.55, 1.8, 0.68), block, block)]
        F += [(unary_union([E(2.05 + i * 0.22, 0.2 + 0.1 * (i % 2) + i * 0.03, 0.18 + 0.03 * i, n=3) for i in range(4)]), 0xf4f1ea, 0xffffff)]
    body = unary_union([f[0] for f in F]).buffer(0)
    return F + [(body.buffer(0.045, 2).simplify(0.015), block, block), (body.buffer(0.1, 2).simplify(0.03), light, light)]


def put(F, x, y, s): return [(translate(scale(g, s, s, origin=(0, 0)), x, y), a, b) for g, a, b in F]


def paint(L, H, seed):
    r = random.Random(f'art {seed}'); W = box(0, 0, L, H); s = 0.0; out = []; last = None; words = list(WORDS); r.shuffle(words); beasts = ['owl', 'seal', 'car', 'hare', 'fish']; r.shuffle(beasts); turn = r.randrange(3); back = []
    while s < L - 0.3:
        pal = r.choice([p for p in PALETTES if p is not last]); last = pal; turn += 1; top = []
        if turn % 3 == 0: k = beasts[turn // 3 % 5]; q = H * r.uniform(0.78, 0.86); F = animal(k, r, pal); f = 1.0
        else: q = H * r.uniform(0.56, 0.66); F = word(words[turn % len(words)], r, pal); f = 1.0
        x0, y0, x1, y1 = unary_union([g for g, *_ in F]).bounds; w = (x1 - x0) * q + H * 0.35
        if s + w > L: w = L - s
        if (x1 - x0) * q > w * 0.98: q = max(H * 0.3, w * 0.96 / (x1 - x0))
        if (x1 - x0) * q > w: F = []
        if F: top = put(F, s + (w - (x1 - x0) * q) / 2 - x0 * q, max(0.03, (H - (y1 - y0) * q) / 2) - y0 * q, q)
        C = box(s, 0, s + w, H); back.append((C, pal[0], pal[1])); n = max(3, round(w / (H * 0.5)))
        top += [(unary_union([Point(s + w * (i + 0.5) / n, H * r.uniform(0.35, 0.6)).buffer(H * r.uniform(0.26, 0.42), 3) for i in range(n)]), pal[1], pal[0])]                          # (a cloud behind it)
        top += [(Point(s + r.uniform(0.1, w), r.uniform(0.1, H * 0.95)).buffer(H * r.uniform(0.012, 0.035), 2), pal[5], pal[5]) for _ in range(5)]
        done = Polygon()
        mine = []
        for g, a, b in top:
            v = g.buffer(0).intersection(C).difference(done)
            if v.area > 1e-4: mine.append((v, a, b)); done = unary_union([done, v]).buffer(0)
        mine.append((C.difference(done), pal[0], pal[1])); s += w
        # one plane cut in pieces without a gap: their shared edges are made plainer together
        G = [(p, a, b) for g, a, b in mine for p in getattr(set_precision(g, 0.004), 'geoms', [set_precision(g, 0.004)]) if p.geom_type == 'Polygon' and p.area > 2e-4]
        out += [(q, a, b) for g, (_, a, b) in zip(coverage_simplify([p for p, *_ in G], H * 0.022), G) for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 1e-4]
    return out, back


def triangles(p): return [list(t.exterior.coords)[:3] for t in constrained_delaunay_triangles(p).geoms]


if __name__ == '__main__':                                            # (a look at it: streetart.py out.png)
    import sys
    from PIL import Image, ImageDraw
    Z = 90; im = Image.new('RGB', (24 * Z, 5 * 2 * Z), (90, 90, 90)); d = ImageDraw.Draw(im); n = 0
    for row in range(5):
        for g, a, b in paint(23.6, 1.75, f's{row}')[0]:
            for t in triangles(g):
                n += 1; y = sum(p[1] for p in t) / 3 / 1.75; c = tuple(int(((a >> s) & 255) * (1 - y) + ((b >> s) & 255) * y) for s in (16, 8, 0)); d.polygon([(p[0] * Z + 9, (row * 2 + 1.9 - p[1]) * Z) for p in t], fill=c)
    im.save(sys.argv[1]); print(n, 'triangles over', 5 * 23.6, 'm')
