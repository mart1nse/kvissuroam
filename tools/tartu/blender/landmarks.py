"""Tartu's landmarks on the Toomemägi lap that no recipe draws well, each modelled in Blender from its photographs (Martin,
22 Dec 2026: "review all the elements that have been created by hand earlier, and use blender to convert these ... start with
the toomemägi lap"). A page with TOOME_PREVIEW alone (?city=tartu&fin=1); src/world/tartu/landmarks.js sets them down.

    /path/to/python-with-bpy tools/tartu/blender/landmarks.py [--file kuuni7] [--samples 48] [--only south]

Each landmark is a file of its own, public/data/tartu/bake/lm-<file>.bin, in street.py's form (see its head). Frame: u along
the front to the right as seen from the street, y up, v out of the front towards the street, 0 the map's own wall: what a
car meets is that wall and stays it, so nothing low stands out more than a hand's width. A unit too far from the middle for
the file's 16 m keeps its own middle (`k.at`), and the game adds it back.

Pieces: `wall` (concrete, panels, metal: the game's concrete grain), `stone` (rough stone, its own grain), `brick` (the brick grain), `glass` (panes that mirror the street, src/glass.js),
`lit` (what shines of its own: a shop behind its window, letters, lamps).
"""
import hashlib
import math
import sys

import street as S
from street import bar, pipe, shade, turned

import bpy                                        # noqa: E402  (street.py found it)

PIECES = ('wall', 'stone', 'brick', 'glass', 'lit')
rnd = lambda *a: int(hashlib.md5(repr(a).encode()).hexdigest()[:8], 16) / 2 ** 32
mix = lambda a, b, t: sum(round(((a >> s) & 255) * (1 - t) + ((b >> s) & 255) * t) << s for s in (16, 8, 0))


# ------------------------------------------------------------------ what fronts are made of
def quad(k, to, pts, col, out): k.parts[to].append(('quads', [pts], col, out))


def cuts(a, b, holes, pad=0.14):
    """Where a wall is cut: at each opening's edges and a hand's width off them, so the corners' shade stays by them."""
    s = {a, b}
    for p, q in holes:
        for x in (p, q, p - pad, q + pad):
            if a < x < b: s.add(x)
    s, o = sorted(s), []
    for x in s:
        if not o or x - o[-1] > 0.015: o.append(x)
    return o


def sheet(k, u0, u1, y0, y1, v, col, holes=(), to='wall', side=0, more_y=()):
    """A wall's face with openings left out. side: 0 looks to the street; 1 or -1 a wall across, at u = v, looking to
    greater or smaller u, its own way along being v (u0 to u1)."""
    us, ys = cuts(u0, u1, [(h[0], h[1]) for h in holes]), cuts(y0, y1, [(h[2], h[3]) for h in holes] + [(y, y) for y in more_y])
    P = (lambda u, y: (u, v, y)) if not side else (lambda u, y: (v, u, y))
    for a, b in zip(us, us[1:]):
        for c, d in zip(ys, ys[1:]):
            m, n = (a + b) / 2, (c + d) / 2
            if any(h[0] < m < h[1] and h[2] < n < h[3] for h in holes): continue
            quad(k, to, [P(a, c), P(b, c), P(b, d), P(a, d)], col, (side, 0 if side else 1, 0))


def lath(k, u0, u1, y0, y1, v0, v1, col, to='wall'):
    """A frame's bar before a pane: its face and the two long sides that can be seen."""
    quad(k, to, [(u0, v1, y0), (u1, v1, y0), (u1, v1, y1), (u0, v1, y1)], col, (0, 1, 0))
    if u1 - u0 < y1 - y0:
        for u, s in ((u0, -1), (u1, 1)): quad(k, to, [(u, v0, y0), (u, v1, y0), (u, v1, y1), (u, v0, y1)], shade(col, 0.86), (s, 0, 0))
    else:
        for y, s in ((y0, -1), (y1, 1)): quad(k, to, [(u0, v0, y), (u1, v0, y), (u1, v1, y), (u0, v1, y)], shade(col, 0.86), (0, 0, s))


def reveal(k, u0, u1, y0, y1, v, d, col, sill=None):
    """The four sides of an opening, d deep."""
    for u, s in ((u0, 1), (u1, -1)): quad(k, 'wall', [(u, v, y0), (u, v - d, y0), (u, v - d, y1), (u, v, y1)], col, (s, 0, 0))
    quad(k, 'wall', [(u0, v, y1), (u1, v, y1), (u1, v - d, y1), (u0, v - d, y1)], col, (0, 0, -1))
    quad(k, 'wall', [(u0, v, y0), (u1, v, y0), (u1, v - d, y0), (u0, v - d, y0)], sill or col, (0, 0, 1))


GLASS = 0x47586c


def grid(k, u0, u1, y0, y1, v, nu, ys, frame, pane, w=0.05, t=0.05, edge=0.07):
    """Panes in a frame: nu across (or the places of the bars), ys the heights of its rails; pane(i, j) -> (piece, colour, colour at the top)."""
    us = nu if isinstance(nu, (list, tuple)) else [u0 + (u1 - u0) * i / nu for i in range(nu + 1)]
    ys = [y0, *ys, y1]
    for i, (a, b) in enumerate(zip(us, us[1:])):
        for j, (c, d) in enumerate(zip(ys, ys[1:])):
            to, lo, hi = pane(i, j)
            if to is None: continue
            if hi is None or hi == lo: quad(k, to, [(a, v, c), (b, v, c), (b, v, d), (a, v, d)], lo, (0, 1, 0))
            else:                                             # a shop's room: dim at the floor, bright under its lamps
                m = c + (d - c) * 0.55
                for p, q, x, z in ((c, m, lo, mix(lo, hi, 0.42)), (m, d, mix(lo, hi, 0.42), hi)):
                    quad(k, to, [(a, v, p), (b, v, p), (b, v, q), (a, v, q)], [x, x, z, z], (0, 1, 0))
    for i, u in enumerate(us):
        e = edge if i in (0, len(us) - 1) else w
        a, b = (u, u + e) if i == 0 else (u - e, u) if i == len(us) - 1 else (u - e / 2, u + e / 2)
        lath(k, a, b, y0, y1, v, v + t, frame)
    for j, y in enumerate(ys):
        e = edge if j in (0, len(ys) - 1) else w
        a, b = (y, y + e) if j == 0 else (y - e, y) if j == len(ys) - 1 else (y - e / 2, y + e / 2)
        lath(k, u0, u1, a, b, v, v + t - 0.006, frame)


def panes(seed, bright=0.0, warm=(0x7a5856, 0xecc6aa), tone=GLASS):
    """Panes of a front: glass, each a touch its own tone, a share of them lit from inside."""
    def f(i, j):
        r = rnd(seed, i, j)
        if r < bright: q = 0.8 + 0.25 * rnd(seed, i, j, 1); return 'lit', shade(warm[0], q), shade(warm[1], q)
        c = shade(tone, 0.86 + 0.28 * rnd(seed, i, j, 2)); return 'glass', c, None
    return f


def ribs(k, u0, u1, y0, y1, v, col, pitch=0.41, w=0.22, d=0.09):
    """Fluted concrete: ribs with eased edges cast on a wall."""
    n = max(1, round((u1 - u0) / pitch))
    sheet(k, u0, u1, y0, y1, v, shade(col, 0.8), more_y=(y0 + 0.5, y1 - 0.4))
    for i in range(n):
        u = u0 + (u1 - u0) * (i + 0.5) / n
        c = shade(col, 0.96 + 0.08 * rnd(u, y0))
        for a, b in ((y0, y0 + 0.5), (y0 + 0.5, y1 - 0.4), (y1 - 0.4, y1)):          # (cut near its ends, or the shade at the foot runs up it)
            e = 0.03
            q = [(u - w / 2, v), (u - w / 2, v + d - e), (u - w / 2 + e, v + d), (u + w / 2 - e, v + d), (u + w / 2, v + d - e), (u + w / 2, v)]
            for (p, r), o in zip(zip(q, q[1:]), ((-1, 0, 0), (-1, 1, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0))):
                quad(k, 'wall', [(*p, a), (*r, a), (*r, b), (*p, b)], c, o)


def coping(k, a, b, v0, v1, t, col, to='wall'):
    """A flat cap along a wall's top from a to b, (u, y) each, v0 to v1 deep: its face, its underside's edge and its top."""
    (ua, ya), (ub, yb) = a, b
    n = (-(yb - ya), ub - ua); L = math.hypot(*n); n = (n[0] / L, n[1] / L)
    n = n if n[1] > 0 else (-n[0], -n[1])
    A, B, C, D = (ua, ya), (ub, yb), (ub + n[0] * t, yb + n[1] * t), (ua + n[0] * t, ya + n[1] * t)
    p = lambda q, v: (q[0], v, q[1])
    quad(k, to, [p(A, v1), p(B, v1), p(C, v1), p(D, v1)], col, (0, 1, 0))
    quad(k, to, [p(D, v0), p(C, v0), p(C, v1), p(D, v1)], shade(col, 1.08), (n[0], 0, n[1]))
    quad(k, to, [p(A, v0), p(B, v0), p(B, v1), p(A, v1)], shade(col, 0.8), (-n[0], 0, -n[1]))
    for q, r, s in ((A, D, -1), (B, C, 1)): quad(k, to, [p(q, v0), p(q, v1), p(r, v1), p(r, v0)], col, ((ub - ua) * s, 0, (yb - ya) * s))


def letters(k, text, u, y, v, size, col, depth=0.05, font='/usr/share/fonts/opentype/inter/Inter-Bold.otf', to='lit', rim=None, side=0, width=None, middle=False, slant=0.0):
    """Raised letters: u, y their foot at the left (or their middle), v the wall they stand on, size a capital's height
    times 1.37. rim: the colour of their sides. side: 0 to the street, 1 or -1 on a board across it."""
    cu = bpy.data.curves.new('t', 'FONT')
    cu.body, cu.size, cu.resolution_u, cu.shear = text, size, 1, slant
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.extrude = depth / 2
    ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob)
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    xs = [p.co.x for p in me.vertices]
    f = width / (max(xs) - min(xs)) if width else 1.0
    x0 = (min(xs) + max(xs)) / 2 if middle else min(xs)
    for p in me.polygons:
        n = p.normal
        if n.z < -0.5 or (depth < 0.02 and n.z < 0.5): continue                  # their backs, and the sides of what is only painted on
        pts = [((me.vertices[i].co.x - x0) * f, me.vertices[i].co.y, me.vertices[i].co.z + depth / 2) for i in p.vertices]
        q = [(u + a, v + c, y + b) if not side else (v + c * side, u - a * side, y + b) for a, b, c in pts]
        o = (n.x, n.z, n.y) if not side else (n.z * side, -n.x * side, n.y)
        k.parts[to].append(('quads', [q], col if n.z > 0.5 else (rim or shade(col, 0.6)), o))
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me)


# ------------------------------------------------------------------ Küüni 7, the Kesklinna centre by the start line
# t (metres from its north corner) = 25.3 - u; y 0 at world 4.65. Front from the photographs of 30 April 2018 and the map's own
# walls: a gabled tower at each end, ribbed concrete; a shop front of glass between with a terrace on it, its upper wall
# 3.2 m back; grey stone with the shops' names over two storeys of coloured glass; the open stair in the south tower.
CONC, CONCD, STONE, FRAME, DARK, BLACK, COPE = 0x8b7a6d, 0x7a6a5f, 0x9a9da7, 0xd6d7de, 0x3b3a44, 0x24232b, 0x6a6872
SHOP = (0x6e4c4e, 0xf7d3b6)
TINT = lambda c: mix(c, 0xb9b2c6, 0.38)                              # (coloured glass, a little milky)


def goods(k, u0, u1, y0, y1, v, seed, kind):
    """What stands in a lit shop window: shelves with their goods, or a pub's lamps and bottles."""
    if kind == 'shelf':
        for j in range(3):
            y = y0 + 0.35 + j * 0.62
            quad(k, 'lit', [(u0 + 0.12, v, y - 0.04), (u1 - 0.12, v, y - 0.04), (u1 - 0.12, v, y), (u0 + 0.12, v, y)], 0x4a3a34, (0, 1, 0))
            u = u0 + 0.16
            while u < u1 - 0.3:
                w, h = 0.08 + 0.16 * rnd(seed, u, j), 0.14 + 0.28 * rnd(seed, u, j, 1)
                c = (0xb5533f, 0xd8a24a, 0x6f8f5e, 0x8a5f86, 0xe0d2b4, 0x55799a)[int(6 * rnd(seed, u, j, 2))]
                quad(k, 'lit', [(u, v, y), (u + w, v, y), (u + w, v, y + h), (u, v, y + h)], shade(c, 0.72 + 0.12 * j), (0, 1, 0))
                u += w + 0.03 + 0.07 * rnd(seed, u, j, 3)
    else:
        quad(k, 'lit', [(u0 + 0.1, v, y0 + 0.05), (u1 - 0.1, v, y0 + 0.05), (u1 - 0.1, v, y0 + 0.8), (u0 + 0.1, v, y0 + 0.8)], 0x3a2a26, (0, 1, 0))       # the backs of its benches
        for i in range(2):
            u, y = u0 + (u1 - u0) * (0.3 + 0.4 * i) + 0.1 * (rnd(seed, i) - 0.5), y1 - 0.75 - 0.2 * rnd(seed, i, 1)
            k.parts['lit'].append(('quads', [[(u - 0.02, v, y + 0.1), (u + 0.02, v, y + 0.1), (u + 0.02, v, y1), (u - 0.02, v, y1)]], 0x3a2a26, (0, 1, 0)))
            k.parts['lit'].append(('quads', [[(u - 0.17, v, y), (u + 0.17, v, y), (u + 0.05, v, y + 0.16), (u - 0.05, v, y + 0.16)]], 0xfff0c8, (0, 1, 0)))


def gable(k, u0, u1, ye0, um, yr, ye1, yb, v, col):
    """A gable's field over yb with its raised coping: eaves ye0 at u0 and ye1 at u1, the ridge yr at um."""
    top = lambda u: ye0 + (yr - ye0) * (u - u0) / (um - u0) if u < um else yr + (ye1 - yr) * (u - um) / (u1 - um)
    us = sorted({u0, u0 + 0.6, um - 1.3, um - 0.62, um, um + 0.62, um + 1.3, u1 - 0.6, u1})
    a0, a1 = yb + 0.9, yb + 2.2                                # its arched window
    for a, b in zip(us, us[1:]):
        if um - 0.63 < (a + b) / 2 < um + 0.63:
            quad(k, 'wall', [(a, v, yb), (b, v, yb), (b, v, a0), (a, v, a0)], col, (0, 1, 0))
            arc = [(um + (0.62 if a >= um else -0.62) * math.sin(q), a1 + 0.62 * math.cos(q)) for q in (0, math.pi / 6, math.pi / 3, math.pi / 2)]
            for p, q in zip(arc, arc[1:]): quad(k, 'wall', [(p[0], v, p[1]), (q[0], v, q[1]), (q[0], v, top(q[0])), (p[0], v, top(p[0]))], col, (0, 1, 0))
        else: quad(k, 'wall', [(a, v, yb), (b, v, yb), (b, v, top(b)), (a, v, top(a))], col, (0, 1, 0))
    d, n = 0.1, 8
    ring = [(um - 0.62, a0), *[(um - 0.62 * math.cos(math.pi * i / n), a1 + 0.62 * math.sin(math.pi * i / n)) for i in range(n + 1)], (um + 0.62, a0)]
    k.parts['glass'].append(('quads', [[(p[0], v - d, p[1]) for p in ring]], shade(GLASS, 0.9), (0, 1, 0)))
    for p, q in zip(ring, ring[1:] + ring[:1]):
        m = ((p[0] + q[0]) / 2 - um, 0, (p[1] + q[1]) / 2 - (a0 + a1) / 2)
        quad(k, 'wall', [(p[0], v, p[1]), (q[0], v, q[1]), (q[0], v - d, q[1]), (p[0], v - d, p[1])], shade(col, 0.9), tuple(-x for x in m))
    lath(k, um - 0.03, um + 0.03, a0, a1 + 0.62, v - d, v - 0.05, FRAME)
    for y in (a0 + 0.02, a1 - 0.02): lath(k, um - 0.62, um + 0.62, y - 0.03, y + 0.03, v - d, v - 0.055, FRAME)
    coping(k, (u0 - 0.06, ye0), (um, yr), v - 0.5, v + 0.12, 0.16, COPE)
    coping(k, (um, yr), (u1 + 0.06, ye1), v - 0.5, v + 0.12, 0.16, COPE)


def lantern(k, u, y, v):
    """A wall lamp: a globe under a small hood on an arm."""
    pipe(k, [(u, v, y), (u, v + 0.28, y + 0.05), (u, v + 0.34, y - 0.04)], 0.018, 5, DARK, 'wall')
    turned(k, [(0.16, y - 0.12), (0.13, y - 0.07), (0.03, y - 0.03)], 8, DARK, u, v + 0.34, to='wall')
    turned(k, [(0.0001, y - 0.33), (0.08, y - 0.3), (0.115, y - 0.22), (0.1, y - 0.12)], 8, 0xffe9c8, u, v + 0.34, to='lit')


def k7_north(k):
    """The north tower and the piece that joins it to the shop front."""
    k.at = (18.5, 8.0, 0.0)
    U0, U1, UM, V = 17.87, 25.3, 21.585, 0.04
    ribs(k, U0 + 0.04, 20.4, -0.4, 13.2, V, CONC); ribs(k, 22.8, U1 - 0.04, -0.4, 13.2, V, CONC)
    for a, b in ((U0, 20.4), (22.8, U1)): bar(k, a, b, V, V + 0.14, 13.05, 13.35, CONC, 0.03, 'wall')
    gable(k, U0, U1, 13.9, UM, 17.2, 13.9, 13.2, V + 0.1, CONC)
    # between the ribs: a glass door and window on the street, a lintel, a stair window of coloured panes up to the gable
    sheet(k, 20.4, 22.8, 3.1, 3.7, V + 0.04, CONCD); bar(k, 20.4, 22.8, V, V + 0.12, 12.85, 13.2, CONC, 0.02, 'wall')
    grid(k, 20.4, 22.8, 0.12, 3.1, V, [20.4, 21.15, 22.05, 22.8], [2.3], FRAME, panes('n0', 0.45, SHOP), t=0.05)
    k.box('wall', 20.4, 22.8, V - 0.02, V + 0.05, -0.4, 0.12, CONCD)
    colours = {(0, 0): 0xd98a3e, (1, 0): 0xc2503c, (2, 0): 0xe0b64a, (0, 1): 0x9c4a86, (1, 1): 0xc65a8e, (2, 1): 0x8a5aa6, (0, 2): 0xb9a8cf, (1, 2): 0xd9d2e2, (2, 2): 0xa892c4}
    p = panes('n1')
    grid(k, 20.4, 22.8, 3.7, 12.85, V, 3, [3.7 + 9.15 * i / 7 for i in range(1, 7)], FRAME, lambda i, j: ('lit', shade(TINT(colours[i, j]), 0.85), None) if (i, j) in colours else p(i, j))
    lantern(k, 23.0 + 0.2, 3.9, V + 0.08)
    # the joining piece: glass on the street, a plain wall with one window and the pub's hanging sign over it
    A, B, T = 11.75, 17.87, 10.66
    hole = (15.3, 16.7, 5.6, 7.7)
    sheet(k, A - 0.05, B, 3.35, T, V + 0.06, CONC, [hole], more_y=(3.5, T - 0.2))
    reveal(k, *hole, V + 0.06, 0.09, shade(CONC, 0.92), COPE)
    grid(k, *hole, V - 0.02, 2, [6.9], FRAME, panes('n2', 0.3))
    bar(k, hole[0] - 0.08, hole[1] + 0.08, V + 0.05, V + 0.16, hole[2] - 0.07, hole[2], COPE, 0.012, 'wall')
    for u in (11.95, 17.65): bar(k, u - 0.22, u + 0.22, V - 0.02, V + 0.07, -0.4, 3.4, CONC, 0.02, 'wall', along='y')
    us = [12.17, 13.5, 14.85, 16.15, 17.43]
    grid(k, us[0], us[-1], 0.15, 3.35, V, us, [2.35], FRAME, panes('n3', 0.6, SHOP))
    k.box('wall', us[0], us[-1], V - 0.02, V + 0.05, -0.4, 0.15, DARK)
    for i, (a, b) in enumerate(zip(us, us[1:])):
        if rnd('n3', i, 0) < 0.6: goods(k, a, b, 0.15, 2.35, V + 0.014, ('n3', i), 'pub')
    coping(k, (A - 0.1, T), (B, T), V - 0.5, V + 0.2, 0.14, COPE)
    # its side over the terrace, the roof's slope its top: a tall grille and a window
    side = A - 0.05
    slope = lambda v: T + (13.55 - T) * -v / 3.2
    hs = [(-2.75, -1.75, 5.9, 10.4), (-1.05, -0.35, 7.6, 9.4)]
    sheet(k, -3.2, V + 0.06, 4.9, T, side, CONC, hs, side=-1)
    quad(k, 'wall', [(side, -3.2, T), (side, V + 0.06, T), (side, -3.2, slope(-3.2))], CONC, (-1, 0, 0))
    for h in hs:
        louvre = h is hs[0]
        quad(k, 'wall' if louvre else 'glass', [(side + 0.08, h[0], h[2]), (side + 0.08, h[1], h[2]), (side + 0.08, h[1], h[3]), (side + 0.08, h[0], h[3])], DARK if louvre else GLASS, (-1, 0, 0))
        nx, ny = (2, 6) if louvre else (1, 2)
        for i in range(nx + 1): v = h[0] + (h[1] - h[0]) * i / nx; k.box('wall', side - 0.01, side + 0.08, v - 0.035, v + 0.035, h[2], h[3], shade(FRAME, 0.8 if louvre else 1))
        for j in range(ny + 1): y = h[2] + (h[3] - h[2]) * j / ny; k.box('wall', side - 0.005, side + 0.08, h[0], h[1], y - 0.035, y + 0.035, shade(FRAME, 0.8 if louvre else 1))
    # the pub's sign, a board on an iron arm
    u, y = 14.2, 4.3
    pipe(k, [(u, V, y + 1.55), (u, V + 1.35, y + 1.55)], 0.022, 6, BLACK, 'wall'); pipe(k, [(u, V, y + 2.05), (u, V + 0.9, y + 1.56)], 0.014, 5, BLACK, 'wall')
    bar(k, u - 0.05, u + 0.05, V + 0.3, V + 1.3, y, y + 1.4, 0x3a2a26, 0.012, 'wall')
    for s in (-1, 1):
        x = u + s * 0.054
        quad(k, 'lit', [(x, V + 0.37, y + 0.07), (x, V + 1.23, y + 0.07), (x, V + 1.23, y + 1.33), (x, V + 0.37, y + 1.33)], 0x6a5648, (s, 0, 0))
        for yy, w, h, c in ((0.62, 0.3, 0.3, 0xd9b48e), (0.86, 0.36, 0.05, 0x2a2326), (0.9, 0.2, 0.14, 0x2a2326), (0.4, 0.5, 0.2, 0x2f2a30)):       # (a face in a hat, as its picture has)
            m = V + 0.8
            quad(k, 'lit', [(x + s * 0.006, m - w / 2, y + yy), (x + s * 0.006, m + w / 2, y + yy), (x + s * 0.006, m + w / 2 * 0.86, y + yy + h), (x + s * 0.006, m - w / 2 * 0.86, y + yy + h)], c, (s, 0, 0))
        letters(k, 'PUBI', V + 0.8, y + 0.14, x, 0.24, 0xe8d2a6, 0.012, side=s, middle=True)


def k7_shop(k):
    """The long shop front, its canopy and way in, the terrace's edge, the upper wall behind it."""
    A, B, V = -12.3, 11.75, 0.035
    # the way in under the canopy: a board of black stone with the shops' names, two pairs of doors, an orange panel
    bar(k, -12.2, -10.75, V - 0.02, V + 0.06, -0.4, 4.35, BLACK, 0.015, 'wall', along='y')
    for i, (t, s) in enumerate((('myfitness', 0.2), ('coffee', 0.2), ('pagaripoisid', 0.2), ('Betta', 0.24), ('Erik', 0.2), ('ANU FOTO', 0.17), ('ASSOR', 0.19))):
        letters(k, t, -12.05, 3.55 - i * 0.44, V + 0.06, s, 0xe4e2ec, 0.012)
    grid(k, -10.7, -8.65, 0.08, 4.35, V, [-10.7, -10.0, -9.68, -9.36, -8.65], [2.35], 0xb9bbc4, panes('in', 0.8, SHOP), t=0.06)
    for u in (-9.86, -9.5): pipe(k, [(u, V + 0.05, 0.85), (u, V + 0.1, 0.9), (u, V + 0.1, 1.5), (u, V + 0.05, 1.55)], 0.013, 5, 0xc9ccd4, 'wall')
    bar(k, -8.6, -7.35, V - 0.02, V + 0.055, -0.4, 4.35, 0xd18f66, 0.012, 'wall', along='y')
    k.box('wall', -12.3, -7.0, 0, 2.6, 4.42, 4.98, DARK)                   # the canopy
    k.box('wall', -12.34, -6.96, 0, 2.64, 4.98, 5.04, COPE)
    for i in range(4): k.box('lit', -11.7 + i * 1.33, -11.4 + i * 1.33, 1.2, 1.5, 4.405, 4.42, 0xffe9c8)
    letters(k, 'KESKLINNA KESKUS', -9.65, 4.6, 2.64, 0.3, 0xf0efe8, 0.03, middle=True, width=4.3)
    # sixteen metres and more of glass: every third post a broad one; a pub to the north, shops to the south
    us, u = [-7.3], -7.3
    n = 13
    us = [-7.3 + (B + 7.3 - 0.1) * i / n for i in range(n + 1)]
    kinds = ['shelf'] * 5 + ['pub'] * 8
    look = {i: rnd('s', i) < 0.72 for i in range(n)}
    door = (2, 7, 11)
    p = panes('s0')
    warm = lambda i, j: ('lit', shade(SHOP[0], 0.8 + 0.3 * rnd('w', i)), shade(SHOP[1], 0.72 + 0.3 * rnd('w', i)))
    grid(k, us[0], us[-1], 0.14, 4.2, V, us, [2.95], FRAME, lambda i, j: warm(i, j) if look[i] and j == 0 else p(i, j))
    for i, (a, b) in enumerate(zip(us, us[1:])):
        if i % 3 == 0: bar(k, a - 0.11, a + 0.11, V, V + 0.075, 0.0, 4.2, 0xc4c5cd, 0.015, 'wall', along='y')
        if i in door:
            for w in (a + 0.12, (a + b) / 2, b - 0.12): lath(k, w - 0.05, w + 0.05, 0.14, 2.35, V + 0.02, V + 0.07, FRAME)
            for y in (0.2, 2.35): lath(k, a + 0.1, b - 0.1, y - 0.06, y + 0.06, V + 0.02, V + 0.065, FRAME)
            pipe(k, [((a + b) / 2 - 0.12, V + 0.06, 0.95), ((a + b) / 2 - 0.12, V + 0.1, 1.0), ((a + b) / 2 - 0.12, V + 0.1, 1.45), ((a + b) / 2 - 0.12, V + 0.06, 1.5)], 0.013, 5, 0xc9ccd4, 'wall')
        elif look[i]: goods(k, a, b, 0.14, 2.95, V + 0.014, ('s', i), kinds[i])
    k.box('wall', us[0], B, V - 0.02, V + 0.05, -0.4, 0.14, DARK)
    # the band over it and the terrace's edge
    sheet(k, -7.0, B, 4.2, 5.12, V + 0.05, CONC, more_y=(4.34,)); bar(k, A, B, V - 0.3, V + 0.16, 5.12, 5.28, COPE, 0.02, 'wall')
    quad(k, 'wall', [(-7.0, V, 4.2), (B, V, 4.2), (B, V + 0.05, 4.2), (-7.0, V + 0.05, 4.2)], shade(CONC, 0.7), (0, 0, -1))
    for a, b in ((-3.6, 0.9),): letters(k, 'PAGARIPOISID', a, 4.42, V + 0.05, 0.42, 0xe88a4a, 0.05, width=b - a)
    letters(k, 'RISTIISA PUBI', 5.2, 4.42, V + 0.05, 0.42, 0xf2dca8, 0.05, width=4.6)
    # the upper wall, 3.2 m back: a row of windows over the terrace and a row of tall ones, white frames, brown concrete
    W, T = -3.2 + 0.06, 13.6
    u, wins = A + 0.9, []
    for w in (1.6, 3.2, 3.2, 3.2, 3.2, 1.6): wins.append((u, u + w)); u += w + 1.3
    holes = [(a, b, y0, y1) for a, b in wins for y0, y1 in ((5.95, 8.0), (9.45, 12.6))]
    sheet(k, A, B, 4.9, T, W, CONC, holes, more_y=(T - 0.25,))
    for i, (a, b, y0, y1) in enumerate(holes):
        reveal(k, a, b, y0, y1, W, 0.05, shade(CONC, 0.9), COPE)
        grid(k, a, b, y0, y1, W - 0.045, round((b - a) / 0.8), [y1 - 0.75], 0xe6e6ec, panes(('u', i), 0.16, (0x9a746a, 0xecc6aa)), w=0.07, t=0.05, edge=0.09)
        bar(k, a - 0.06, b + 0.06, W, W + 0.1, y0 - 0.06, y0, COPE, 0.012, 'wall')
    for (a, b), (c, d) in zip(wins, wins[1:]):                             # a flat rib up each pier, as cast
        m = (b + c) / 2
        bar(k, m - 0.16, m + 0.16, W, W + 0.07, 4.95, T - 0.1, shade(CONC, 1.05), 0.02, 'wall', along='y')
    bar(k, A, B, W, W + 0.22, T - 0.12, T + 0.06, COPE, 0.02, 'wall')
    pipe(k, [(A + 0.3, W + 0.12, 5.0), (A + 0.3, W + 0.12, T - 0.1)], 0.05, 6, COPE, 'wall')
    pipe(k, [(B - 0.3, W + 0.12, 5.0), (B - 0.3, W + 0.12, T - 0.1)], 0.05, 6, COPE, 'wall')
    # and what stands on the terrace: an air handler and its ducts, half hidden by the edge
    for a, b, h in ((-4.6, -2.4, 1.0), (6.0, 7.2, 0.8)):
        bar(k, a, b, -2.3, -1.2, 5.1, 5.1 + h, 0xa7a9b2, 0.03, 'wall')
        for i in range(6): lath(k, a + 0.15, b - 0.15, 5.25 + i * (h - 0.3) / 6, 5.25 + (i + 0.55) * (h - 0.3) / 6, -1.2, -1.17, 0x7d7f8a)


def k7_south(k):
    """Grey stone and the shops' names over two storeys of coloured glass; the south tower with the open stair."""
    k.at = (-18.5, 8.0, 0.0)
    A, B, V, T = -17.9, -12.3, 0.035, 10.66
    gy = 6.3
    us = [A + 0.05 + (B - A - 0.1) * i / 5 for i in range(6)]
    colours = {(1, 0): 0x3f6f8c, (2, 0): 0xd8b24a, (3, 0): 0xb8553f, (4, 0): 0x3a8d92, (0, 1): 0xc9764a, (2, 1): 0x5d7fae, (4, 1): 0xd6a83e, (1, 2): 0x9fb8c8, (3, 2): 0x8a5a94}
    p = panes('g', 0.12, SHOP)
    grid(k, us[0], us[-1], 0.12, gy, V, us, [2.5, 4.4], FRAME, lambda i, j: ('glass' if (i, j) in ((1, 0), (2, 1)) else 'lit', shade(TINT(colours[i, j]), 0.88), None) if (i, j) in colours else p(i, j))
    k.box('wall', A, B, V - 0.02, V + 0.05, -0.4, 0.12, DARK)
    # the baker's door at the left end under its small white hood
    lath(k, us[0] + 0.1, us[1] - 0.06, 2.2, 2.3, V + 0.02, V + 0.07, FRAME)
    k.box('wall', us[0] - 0.05, us[1] + 0.35, 0, 0.95, 2.62, 3.12, 0xe6e4ea)
    letters(k, 'pagaripoisid', us[0] + 0.02, 2.77, 0.95, 0.24, 0xe07a3a, 0.02, width=1.3)
    # the stone: slabs with open joints, in three rows
    sheet(k, A, B, gy, T, V + 0.02, 0x55565f)
    rows, cols = [gy, gy + 1.45, gy + 2.9, T], 4
    for y0, y1 in zip(rows, rows[1:]):
        for i in range(cols):
            a, b = A + (B - A) * i / cols, A + (B - A) * (i + 1) / cols
            c = shade(STONE, 0.95 + 0.09 * rnd('st', i, y0))
            e, f = 0.012, 0.02
            q0, q1 = [(a + e, y0 + e), (b - e, y0 + e), (b - e, y1 - e), (a + e, y1 - e)], [(a + e + f, y0 + e + f), (b - e - f, y0 + e + f), (b - e - f, y1 - e - f), (a + e + f, y1 - e - f)]
            quad(k, 'wall', [(u, V + 0.09, y) for u, y in q1], c, (0, 1, 0))
            for j, o in enumerate(((0, 1, -1), (1, 1, 0), (0, 1, 1), (-1, 1, 0))):
                j2 = (j + 1) % 4
                quad(k, 'wall', [(q0[j][0], V + 0.065, q0[j][1]), (q0[j2][0], V + 0.065, q0[j2][1]), (q1[j2][0], V + 0.09, q1[j2][1]), (q1[j][0], V + 0.09, q1[j][1])], c, o)
    W = V + 0.09
    letters(k, 'myfitness', A + 0.55, 9.35, W, 0.92, 0xe9e7ee, 0.09, width=4.4, slant=0.18, rim=0xb0405a)
    letters(k, 'BIOMARKET', A + 2.55, 8.35, W, 0.5, 0x5cb676, 0.07, width=2.75)
    letters(k, 'Apteek', A + 0.6, 8.3, W, 0.5, 0xd9505a, 0.07, width=1.55)
    letters(k, 'Rimi', A + 1.55, 6.75, W, 1.2, 0xdfe9f6, 0.1, width=2.4, slant=0.12, rim=0x3f74b4)
    coping(k, (A, T), (B + 0.1, T), V - 0.5, V + 0.2, 0.14, COPE)
    for i in range(4):
        u = A + 0.8 + i * 1.33
        pipe(k, [(u, V, T + 0.1), (u, V + 0.35, T + 0.5), (u, V + 1.0, T + 0.5)], 0.02, 5, DARK, 'wall')
        bar(k, u - 0.16, u + 0.16, V + 0.9, V + 1.1, T + 0.36, T + 0.48, DARK, 0.015, 'wall'); k.box('lit', u - 0.13, u + 0.13, V + 0.92, V + 1.08, T + 0.35, T + 0.362, 0xffe9c8)
    # its side over the terrace and the canopy
    side = B + 0.05
    sheet(k, -3.2, V + 0.06, 4.9, T, side, CONC, side=1)
    quad(k, 'wall', [(side, -3.2, T), (side, V + 0.06, T), (side, -3.2, 13.55)], CONC, (1, 0, 0))
    # the tower: a narrow ribbed pier, the niche with the stair, a broad ribbed pier, a gable that hangs over the niche
    P0, P1, N0, N1 = -25.3, -22.6, -18.85, -17.9                      # the broad pier, the narrow one
    ribs(k, N0, N1, -0.4, 13.2, V, CONC); ribs(k, P0 + 0.04, P1, -0.4, 13.2, V - 0.03, CONC)
    for a, b in ((N0, N1), (P0, P1)): bar(k, a, b, V, V + 0.14, 13.05, 13.35, CONC, 0.03, 'wall')
    for u, s in ((P1, 1), (N0, -1)):                                     # the niche's sides
        for y0, y1 in ((0.3, 4.5), (4.5, 13.2)): quad(k, 'wall', [(u, -0.66, y0), (u, V, y0), (u, V, y1), (u, -0.66, y1)], shade(CONC, 0.86), (s, 0, 0))
    # (the house's own south edge steps out to 0.2 m behind the line, so the back of the niche follows the map's wall)
    back = lambda u: -0.62 if u > -21.6 else -0.62 + (-21.6 - u) * 0.139
    bu = [P1, -21.6, -20.2, N0]
    steps = [(0.33, V + 0.01), (0.47, -0.12), (0.62, -0.25), (0.77, -0.38), (0.92, -0.5)]
    v0 = V + 0.01
    for i, (y, v) in enumerate(steps):                                   # granite steps up into the house
        lo = -0.3 if i == 0 else steps[i - 1][0]
        nx = steps[i + 1][1] if i + 1 < len(steps) else -0.62
        c = shade(0xa89a92, 0.96 + 0.08 * rnd('step', i))
        for a, b in zip(bu, bu[1:]):
            quad(k, 'wall', [(a, v, lo), (b, v, lo), (b, v, y), (a, v, y)], shade(c, 0.86), (0, 1, 0))
            quad(k, 'wall', [(a, v, y), (b, v, y), (b, nx, y), (a, nx, y)], c, (0, 0, 1))
    k.box('wall', P1, N0, v0 - 0.01, v0 + 0.005, 0.155, 0.175, 0x6f645f)
    for a, b in zip(bu, bu[1:]):                                         # the way in: dark, its far wall lit by one lamp inside
        for j in range(4):
            y0, y1 = 0.92 + j * 0.87, 0.92 + (j + 1) * 0.87
            quad(k, 'lit', [(a, back(a), y0), (b, back(b), y0), (b, back(b), y1), (a, back(a), y1)], mix(0x2a2228, 0x6a5044, j / 3 * (0.4 + 0.6 * (a > -21.7))), (0, 1, 0))
    for i in range(5):                                                   # the flight going on up behind
        y = 1.05 + i * 0.3
        quad(k, 'lit', [(-22.3 + i * 0.12, -0.45, y), (-19.2, -0.45, y), (-19.2, -0.45, y + 0.05), (-22.3 + i * 0.12, -0.45, y + 0.05)], 0x7d6a5c, (0, 1, 0))
    pipe(k, [(-20.7, 0.0, 0.33), (-20.7, 0.0, 1.25), (-20.7, -0.5, 1.8), (-20.7, -0.56, 1.8)], 0.022, 6, 0xb9bcc6, 'wall')
    k.box('wall', P1, N0, -0.66, V, 4.4, 5.25, CONCD)                    # the box over it, slatted
    for i in range(6): lath(k, P1, N0, 4.45 + i * 0.13, 4.54 + i * 0.13, V, V + 0.04, shade(CONC, 0.95))
    for a, b in ((P1, -20.7), (-20.7, N0)):
        grid(k, a, b, 5.25, 11.6, -0.16, 2, [5.25 + 6.35 * i / 5 for i in range(1, 5)], 0xb4b5be, panes(('t', a), 0.12), t=0.06)
    quad(k, 'wall', [(P1, -0.66, 11.6), (N0, -0.66, 11.6), (N0, V, 11.6), (P1, V, 11.6)], shade(CONC, 0.7), (0, 0, -1))
    sheet(k, P1, N0, 11.6, 13.3, V + 0.02, CONC)
    gable(k, P0, N1, 14.05, -21.7, 17.35, 14.5, 13.3, V + 0.1, CONC)
    lantern(k, N1 - 0.45, 4.1, V + 0.08); lantern(k, P1 - 0.3, 4.1, V + 0.05)
    # the round pink sign on its bracket
    u, y, v = -24.7, 3.5, 0.62
    pipe(k, [(u, V, y + 0.5), (u, v + 0.3, y + 0.5)], 0.016, 5, DARK, 'wall')
    for s in (-1, 1):
        q = [(u + s * 0.05, v + 0.42 * math.cos(math.pi * i / 10), y + 0.42 * math.sin(math.pi * i / 10)) for i in range(20)]
        k.parts['lit'].append(('quads', [q], 0xd8408c, (s, 0, 0)))
        letters(k, 'JAM', v, y - 0.11, u + s * 0.05, 0.3, 0xffe6f2, 0.012, side=s, middle=True)
    for i in range(20):
        a, b = math.pi * i / 10, math.pi * (i + 1) / 10
        k.parts['wall'].append(('quads', [[(u - 0.05, v + 0.42 * math.cos(a), y + 0.42 * math.sin(a)), (u + 0.05, v + 0.42 * math.cos(a), y + 0.42 * math.sin(a)), (u + 0.05, v + 0.42 * math.cos(b), y + 0.42 * math.sin(b)), (u - 0.05, v + 0.42 * math.cos(b), y + 0.42 * math.sin(b))]], 0xe4d6e0, (0, math.cos(a), math.sin(a))))


# ------------------------------------------------------------------ the Vanemuine concert house, Vanemuise 6
# From the street photographs of April 2018 and February 2022 and the game's own measures (src/world/kontserdimaja.js: what a
# car drives on and meets stays there, this is drawn over it to the centimetre). s (metres from its north-west corner towards
# the park) = 20.5 - u, how far into the house = -v, y 0 the terrace (world 20).
LIME = (0xb9b09c, 0xaaa18e, 0xc6bda8, 0x9c9483, 0xb3a68c, 0xd0c8b4, 0x8f897c)
CAPS, PAN, PAND, TILE, TEAL = 0xd8d0c0, 0x787c84, 0x4a4d54, 0x5b5d64, 0x4fa6c2
KS0, KS1, KBACK, KSOF, KTOP, KG = -0.4, 40.7, -19.4, 3.9, 8.9, -5.6
Us = lambda s: 20.5 - s
GY = [(-4, -.29), (0, -.6), (4, -.97), (10, -1.31), (20, -2.09), (30, -2.85), (36, -3.34), (40, -3.65), (44, -3.93), (48, -4.3), (50, -4.6), (52, -5.0), (54, -4.9), (60, -5.0)]


def line(pts, x):
    for (a, p), (b, q) in zip(pts, pts[1:]):
        if x <= b: return p + (q - p) * max(0.0, min(1.0, (x - a) / (b - a)))
    return pts[-1][1]


def rough(k, s0, s1, lo, hi, v, seed, out=1, mean=0.62, ends=False):
    """Limestone laid in courses, each stone rock-faced: from s0 to s1 along the front at v, between lo(s) and hi(s) (or, ends,
    along v at s = v, the wall's end). out: 1 looks to the street, -1 into the house."""
    P = (lambda s, y, d: (Us(s), v + out * d, y)) if not ends else (lambda s, y, d: (Us(v) + out * d, s, y))
    O = lambda a, b, c: ((-a, out * b, c) if not ends else (out * b, a, c))
    n = max(1, round((s1 - s0) / 1.0))
    for i in range(n):                                        # the mortar behind them
        a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
        quad(k, 'stone', [P(a, lo(a), 0), P(b, lo(b), 0), P(b, hi(b), 0), P(a, hi(a), 0)], 0x6d675e, O(0, 1, 0))
    y, j = -5.6, 0
    top = max(hi(s0 + (s1 - s0) * i / 20) for i in range(21))
    while y < top:
        h = 0.17 + 0.13 * rnd(seed, j)
        s = s0 - 0.5 * rnd(seed, j, 'a')
        while s < s1:
            w = mean * (0.55 + 0.9 * rnd(seed, j, round(s, 2)))
            a, b = max(s0, s), min(s1, s + w); s += w
            if b - a < 0.07: continue
            y0 = y; ta, tb = min(y + h, hi(a)), min(y + h, hi(b))
            if min(ta, tb) - y0 < 0.05 or max(ta, tb) < min(lo(a), lo(b)) + 0.02: continue
            r = lambda *q: rnd(seed, j, round(a, 2), *q)
            g, e, d = 0.008, 0.035, 0.022 + 0.018 * r(0)
            c = shade(LIME[int(r(1) * len(LIME))], 0.92 + 0.14 * r(2))
            A = [(a + g, y0 + g), (b - g, y0 + g), (b - g, tb - g), (a + g, ta - g)]
            B = [(a + g + e * (0.6 + r(3)), y0 + g + e * (0.5 + r(4))), (b - g - e * (0.6 + r(5)), y0 + g + e * (0.5 + r(6))), (b - g - e * (0.6 + r(7)), tb - g - e * (0.5 + r(8))), (a + g + e * (0.6 + r(9)), ta - g - e * (0.5 + r(10)))]
            D = [d * (0.75 + 0.5 * r(11 + i)) for i in range(4)]
            quad(k, 'stone', [P(*B[0], D[0]), P(*B[1], D[1]), P(*B[2], D[2])], c, O(0, 1, 0)); quad(k, 'stone', [P(*B[0], D[0]), P(*B[2], D[2]), P(*B[3], D[3])], shade(c, 0.97), O(0, 1, 0))
            for i, o in enumerate(((0, .6, -1), (1, .6, 0), (0, .6, 1), (-1, .6, 0))):
                i2 = (i + 1) % 4
                quad(k, 'stone', [P(*A[i], 0.004), P(*A[i2], 0.004), P(*B[i2], D[i2]), P(*B[i], D[i])], shade(c, 0.9 if i else 0.78), O(*o))
        y += h; j += 1


def caps(k, keys, y, v0, v1, t=0.1, w=0.95):
    """Coping slabs along keys (places along s where the line bends), y(s) their foot, a joint between each two."""
    for a, b in zip(keys, keys[1:]):
        n = max(1, round((b - a) / w))
        for i in range(n):
            p, q = a + (b - a) * i / n + 0.005, a + (b - a) * (i + 1) / n - 0.005
            c, e = shade(CAPS, 0.95 + 0.09 * rnd('cap', round(p, 2), v0)), 0.012
            f = lambda s: y(min(max(s, a + 1e-4), b - 1e-4))
            for (va, ya), (vb, yb), o in (((v0, 0), (v0, t - e), (0, -1, 0)), ((v0, t - e), (v0 + e, t), (0, -1, 1)), ((v0 + e, t), (v1 - e, t), (0, 0, 1)), ((v1 - e, t), (v1, t - e), (0, 1, 1)), ((v1, t - e), (v1, 0), (0, 1, 0)), ((v1, 0), (v0, 0), (0, 0, -1))):
                quad(k, 'stone', [(Us(p), va, f(p) + ya), (Us(q), va, f(q) + ya), (Us(q), vb, f(q) + yb), (Us(p), vb, f(p) + yb)], c, o)
            for s, d in ((p, 1), (q, -1)): quad(k, 'stone', [(Us(s), v0, f(s)), (Us(s), v1, f(s)), (Us(s), v1, f(s) + t), (Us(s), v0, f(s) + t)], c, (d, 0, 0))


def panels(k, a0, a1, y0, y1, v, w, h, col, side=0, to='wall', d=0.018, g=0.007, skip=(), tone=0.1):
    """Flat cladding panels with open joints over a dark ground. side as in `sheet` (a along v there, at u = v)."""
    n, m = max(1, round((a1 - a0) / w)), max(1, round((y1 - y0) / h))
    sheet(k, a0, a1, y0, y1, v, 0x35363c, skip, to=to, side=side)
    P = (lambda a, y, o: (a, v + o, y)) if not side else (lambda a, y, o: (v + side * o, a, y))
    for i in range(n):
        for j in range(m):
            p, q, r, t = a0 + (a1 - a0) * i / n + g, a0 + (a1 - a0) * (i + 1) / n - g, y0 + (y1 - y0) * j / m + g, y0 + (y1 - y0) * (j + 1) / m - g
            if any(s[0] < q and s[1] > p and s[2] < t and s[3] > r for s in skip): continue
            quad(k, to, [P(p, r, d), P(q, r, d), P(q, t, d), P(p, t, d)], shade(col, 1 - tone / 2 + tone * rnd('pan', i, j, round(a0, 1), col)), (side, 0 if side else 1, 0))


def column(k, s, v, y0, y1, r=0.33):
    turned(k, [(r + 0.05, y0), (r + 0.05, y0 + 0.05), (r, y0 + 0.07), (r, y0 + 0.5), (r, y1 - 0.45), (r, y1 - 0.02)], 16, 0xb4b1aa, Us(s), v, to='wall')


def foyer(seed, share, tone=GLASS):
    """The long ribbon's panes: the foyer lit behind a run of them, the rest the sky's."""
    p = panes(seed, 0.0, tone=tone)
    def f(i, j):
        if rnd(seed, i // 5) < share: q = 0.86 + 0.2 * rnd(seed, i, j); return 'lit', shade(0x8a6a62, q), shade(0xf6d6b6, q)
        return p(i, j)
    return f


def kh_block(k, s0, s1, first, last):
    """The front block from s0 to s1: panels, the ribbon of glass, its overhang with the round lights, the columns and the dark
    wall with its doors under it, the terrace and its limestone wall."""
    k.at, k.low = (Us((s0 + s1) / 2), 2.0, -9.3), -99.0
    k.floor = [[(Us(a), 0.62, line(GY, a)), (Us(a), 14, line(GY, a)), (Us(b), 14, line(GY, b)), (Us(b), 0.62, line(GY, b))] for (a, _), (b, _) in zip(GY, GY[1:])] + [[(Us(-4), 0.55, 0), (Us(41), 0.55, 0), (Us(41), -6, 0), (Us(-4), -6, 0)]]
    e0, e1 = (KS0 if first else s0), (KS1 if last else s1)
    a, b, V = Us(e1), Us(e0), 0.8
    # grey panels over and under the glass, the flashing round the top
    panels(k, a, b, KSOF - 0.06, 5.0, V, 0.8, 0.55, PAN); panels(k, a, b, 7.72, KTOP, V, 0.8, 0.6, PAN)
    bar(k, a - (0.06 if last else 0), b + (0.06 if first else 0), V - 0.4, V + 0.06, KTOP - 0.05, KTOP + 0.12, PAND, 0.015, 'wall')
    n = round((e1 - e0) / 0.82)
    for y0, y1 in ((4.94, 5.0), (7.72, 7.78)): bar(k, a, b, V - 0.12, V + 0.07, y0, y1, 0xa9adb4, 0.012, 'wall')
    grid(k, a, b, 5.0, 7.72, V - 0.11, n, [5.55], 0xdfe1e6, foyer(('kh', first), 0.42), w=0.06, t=0.09, edge=0.08)
    quad(k, 'wall', [(a, KBACK, KTOP + 0.1), (b, KBACK, KTOP + 0.1), (b, V, KTOP + 0.1), (a, V, KTOP + 0.1)], 0x5d5e63, (0, 0, 1))
    # the overhang, seen from under it: pale boards, the round lights each a dark well with its lamp
    y = KSOF - 0.06
    cut = [s for s in [KS0] + [3.3 + 4.5 * i for i in range(9)] + [KS1] if e0 <= s <= e1]
    cut = sorted({e0, *cut, e1})
    for p, q in zip(cut, cut[1:]):
        for v0, v1 in ((V, -1.2), (-1.2, -3.4), (-3.4, KG)): quad(k, 'wall', [(Us(p), v0, y), (Us(q), v0, y), (Us(q), v1, y), (Us(p), v1, y)], shade(0xd4d2ce, 0.97 + 0.05 * rnd(p, v0)), (0, 0, -1))
    for i in range(8):
        s = 5.55 + 4.5 * i
        if not e0 < s < e1: continue
        for v in (-0.05, -3.4):
            C = [(Us(s) + 0.45 * math.cos(math.pi * t / 9), v + 0.45 * math.sin(math.pi * t / 9)) for t in range(18)]
            D = [(Us(s) + 0.52 * math.cos(math.pi * t / 9), v + 0.52 * math.sin(math.pi * t / 9)) for t in range(18)]
            E = [(Us(s) + 0.24 * math.cos(math.pi * t / 9), v + 0.24 * math.sin(math.pi * t / 9)) for t in range(18)]
            for t in range(18):
                m = (t + 1) % 18
                quad(k, 'wall', [(*C[t], y - 0.03), (*C[m], y - 0.03), (*D[m], y - 0.005), (*D[t], y - 0.005)], 0xe8e6e2, (0, 0, -1))
                quad(k, 'lit', [(*C[t], y - 0.022), (*C[m], y - 0.022), (*E[m], y - 0.022), (*E[t], y - 0.022)], [0x9a7c70, 0x9a7c70, 0xffe6c6, 0xffe6c6], (0, 0, -1))
            k.parts['lit'].append(('quads', [[(*q, y - 0.024) for q in E]], 0xfff0d8, (0, 0, -1)))
    for i in range(9):
        s = 3.3 + 4.5 * i
        if e0 <= s < e1: column(k, s, -1.2, 0 if s > 9 else -0.9, y)
    # under it: a wall of dark tiles, three wide doors with the foyer behind them, posters in cases between
    doors = [d for d in ((13.5, 18.3), (24.0, 29.6), (33.6, 37.4)) if e0 <= (d[0] + d[1]) / 2 < e1]
    if any(d[1] > e1 or d[0] < e0 for d in doors): raise ValueError('a door over the cut')
    g0 = -0.86
    panels(k, a, b, g0 if first else 0.0, y, KG, 0.9, 0.66, TILE, skip=[(Us(q), Us(p), 0.0, 2.98) for p, q in doors])
    if first: panels(k, Us(3.65), Us(0.75), g0, 2.4, KG + 0.03, 2.9, 0.2, 0x73767c)
    for p, q in doors:
        n = round((q - p) / 1.2)
        quad(k, 'wall', [(Us(q), KG - 0.02, 0), (Us(p), KG - 0.02, 0), (Us(p), KG - 0.02, 2.98), (Us(q), KG - 0.02, 2.98)], 0x2a2c30, (0, 1, 0))
        grid(k, Us(q), Us(p), 0.02, 2.92, KG, n, [2.25], 0x34363c, lambda i, j: ('lit', 0x8a6458, 0xf2cda6) if rnd('kd', p, i) < 0.7 else ('glass', GLASS, None), w=0.09, t=0.07, edge=0.09)
        for i in range(n):
            u = Us(q) + (q - p) * (i + (0.82 if i % 2 == 0 else 0.18)) / n
            pipe(k, [(u, KG + 0.07, 0.95), (u, KG + 0.12, 1.0), (u, KG + 0.12, 1.5), (u, KG + 0.07, 1.55)], 0.014, 5, 0xc9ccd4, 'wall')
        bar(k, Us(q) - 0.1, Us(p) + 0.1, KG, KG + 0.12, 2.92, 3.06, PAND, 0.012, 'wall')
    for s in (11.4, 21.2, 31.6, 39.2):
        if not e0 < s < e1: continue
        u = Us(s)
        bar(k, u - 0.55, u + 0.55, KG, KG + 0.08, 0.7, 2.35, 0x2f4d3b, 0.015, 'wall')
        c = (0xc65a6a, 0x3f7fa6, 0xd9a24a, 0x6a5aa0)[int(4 * rnd('po', s))]
        quad(k, 'lit', [(u - 0.48, KG + 0.085, 0.78), (u + 0.48, KG + 0.085, 0.78), (u + 0.48, KG + 0.085, 2.27), (u - 0.48, KG + 0.085, 2.27)], [shade(c, 0.6), shade(c, 0.6), mix(c, 0xffe6d0, 0.35), mix(c, 0xffe6d0, 0.35)], (0, 1, 0))
        letters(k, ('OOPER', 'BALLETT', 'KONTSERT', 'TEATER')[int(4 * rnd('pt', s))], u, 0.95, KG + 0.085, 0.24, 0xfff2e2, 0.006, middle=True, width=0.8)
    # the terrace's floor, slabs of 1.2 m
    for i in range(int(9 / 1.2), 35):
        for j in range(5):
            p, q = max(9.0, e0, i * 1.2), min(S_(e1, last), (i + 1) * 1.2)
            if q - p < 0.05: continue
            v1, v0 = 0.05 - j * 1.13, 0.05 - (j + 1) * 1.13
            quad(k, 'wall', [(Us(q) + 0.006, v0 + 0.006, 0.0), (Us(p) - 0.006, v0 + 0.006, 0.0), (Us(p) - 0.006, v1 - 0.006, 0.0), (Us(q) + 0.006, v1 - 0.006, 0.0)], shade(0xaaa59d, 0.93 + 0.13 * rnd('fl', i, j)), (0, 0, 1))
    p, q = max(9.0, e0), S_(e1, last)
    quad(k, 'wall', [(Us(q), KG, -0.012), (Us(p), KG, -0.012), (Us(p), 0.6, -0.012), (Us(q), 0.6, -0.012)], 0x77736d, (0, 0, 1))
    if first:                                                 # the ramp up from the yard, its wall and railing
        ry = lambda s: -0.85 + 0.85 * (s - 4) / 5
        for i in range(5): quad(k, 'wall', [(Us(4 + i), KG, ry(4 + i)), (Us(5 + i), KG, ry(5 + i)), (Us(5 + i), 0.3, ry(5 + i)), (Us(4 + i), 0.3, ry(4 + i))], shade(0xa29e97, 0.95 + 0.1 * rnd('r', i)), (0, 0, 1))
        rough(k, 4, 9, lambda s: line(GY, s) - 0.25, lambda s: ry(s) + 0.3, 0.6, 'ramp')
        rough(k, 0.06, 0.6, lambda s: line(GY, 4) - 0.25, lambda s: ry(4) + 0.3, 4, 'rampend', ends=True)
        caps(k, [4, 9], lambda s: ry(s) + 0.3, 0.04, 0.65)
        for i in range(5):
            s = 4.3 + i * 1.12
            pipe(k, [(Us(s), 0.35, ry(s) + 0.38), (Us(s), 0.35, ry(s) + 1.4)], 0.022, 6, 0xb3b7bf, 'wall')
        for h, r in ((1.4, 0.026), (1.15, 0.012), (0.95, 0.012), (0.75, 0.012)): pipe(k, [(Us(4.1), 0.35, ry(4.1) + h), (Us(9), 0.35, ry(9) + h)], r, 6, 0xb3b7bf, 'wall', ends=True)
        # the yard's end: panels, the ribbon's return, a plain wall under it
        x = Us(KS0)
        for y0, y1 in ((KSOF - 0.06, 5.0), (7.72, KTOP)): panels(k, KBACK, V, y0, y1, x, 0.9, 0.58, PAN, side=1)
        panels(k, KBACK, -8.0, 5.0, 7.72, x, 0.9, 0.68, PAN, side=1)
        side_glass(k, x, 1, -8.0, V - 0.1, 5.0, 7.72, [5.55], foyer('khy', 0.3))
        panels(k, KBACK, KG, -0.9, KSOF - 0.06, x, 1.3, 0.8, 0x8b8e92, side=1)
    if last:                                                  # the park's end: glass on both floors, the banner under the overhang
        x = Us(KS1)
        for y0, y1 in ((KSOF - 0.06, 5.0), (7.72, KTOP)): panels(k, KBACK, V, y0, y1, x, 0.9, 0.58, PAN, side=-1)
        side_glass(k, x, -1, KBACK + 0.1, V - 0.1, 5.0, 7.72, [5.55], foyer('khp', 0.4))
        side_glass(k, x, -1, KBACK + 0.1, KG - 0.25, 0.05, KSOF - 0.1, [2.6], foyer('khg', 0.5))
        rough(k, KBACK, KG, lambda s: -1.6, lambda s: 0.0, KS1, 'plinth', out=-1, ends=True)
        quad(k, 'wall', [(x, KG - 0.3, 0), (x, KG, 0), (x, KG, KSOF), (x, KG - 0.3, KSOF)], TILE, (-1, 0, 0))
        bx = x + 0.5
        for s in (-1, 1): quad(k, 'lit', [(bx + s * 0.01, -5.0, 2.45), (bx + s * 0.01, -1.55, 2.45), (bx + s * 0.01, -1.55, 3.45), (bx + s * 0.01, -5.0, 3.45)], [0x3f8ea8, 0x3f8ea8, 0x66b4c8, 0x66b4c8], (s, 0, 0))
        for i, (t, h, w) in enumerate((('Vanemuise Sümfooniaorkestri', 0.24, 2.5), ('ja Vanemuise kontserdimaja', 0.24, 2.4), ('hooaja lõppkontsert', 0.24, 1.7))): letters(k, t, -3.0, 3.1 - i * 0.27, bx - 0.01, h, 0xf4fafc, 0.006, side=-1, middle=True, width=w)
        for v in (-5.0, -1.55): pipe(k, [(bx, v, 3.45), (bx, v, KSOF - 0.05)], 0.012, 5, 0xb3b7bf, 'wall')
    # its limestone wall over the pavement
    p, q = max(9.0, e0), S_(e1, last)
    rough(k, p, q, lambda s: line(GY, s) - 0.25, lambda s: 0.1, 0.6, ('terrace', first))
    caps(k, [p, q], lambda s: 0.1, 0.04, 0.65)
    quad(k, 'wall', [(Us(q), 0.05, 0), (Us(p), 0.05, 0), (Us(p), 0.05, 0.1), (Us(q), 0.05, 0.1)], 0x9d9688, (0, -1, 0))
    quad(k, 'wall', [(a, KBACK, -0.9), (b, KBACK, -0.9), (b, KBACK, KTOP), (a, KBACK, KTOP)], 0x8b8e92, (0, -1, 0))


S_ = lambda e, last: 41.0 if last else e


def side_glass(k, x, way, v0, v1, y0, y1, rails, pane, w=0.85):
    """A wall of panes across the front, at u = x, looking to greater (way 1) or smaller u."""
    n = round((v1 - v0) / w)
    ys = [y0, *rails, y1]
    d = 0.03 * way
    for i in range(n):
        a, b = v0 + (v1 - v0) * i / n, v0 + (v1 - v0) * (i + 1) / n
        for j, (c, e) in enumerate(zip(ys, ys[1:])):
            to, lo, hi = pane(i, j)
            quad(k, to, [(x + d, a, c), (x + d, b, c), (x + d, b, e), (x + d, a, e)], lo if hi is None else [lo, lo, hi, hi], (way, 0, 0))
    for i in range(n + 1): v = v0 + (v1 - v0) * i / n; k.box('wall', x, x + 0.1 * way, v - 0.035, v + 0.035, y0, y1, 0xdfe1e6)
    for y in ys: k.box('wall', x, x + 0.09 * way, v0, v1, y - 0.04, y + 0.04, 0xdfe1e6)


def kh_steps(k):
    """The 29 steps up from the park, their cheeks, handrails, the lamp and the poster cases."""
    k.at, k.low = (Us(48.5), -2.0, -3.0), -99.0
    R, TR, Y0 = 4.8 / 29, 5.5 / 14, -4.8
    FOOT, L0, L1 = 54.0, 48.5, 46.6                             # (kontserdimaja.js's figures: the foot, the landing's two ends)
    top = lambda s: line([(L1 - 14 * TR, 0.0), (L1, Y0 + 15 * R), (L1 + 0.4, Y0 + 14 * R), (L0 + TR, Y0 + 14 * R), (FOOT, Y0 + R), (FOOT + 0.4, Y0), (60, Y0)], s)
    k.floor = [[(Us(a), 9, line(GY, a)), (Us(a), -9, line(GY, a) if a > 53 else line(GY, a) + 0.2), (Us(b), -9, line(GY, b) if b > 53 else line(GY, b) + 0.2), (Us(b), 9, line(GY, b))] for (a, _), (b, _) in zip(GY[6:], GY[7:])]
    V0, V1 = 0.1, -5.25
    def tread(sa, sb, y, seed):                                 # one step: from its nose at sb back to sa
        n = 4
        quad(k, 'stone', [(Us(sb) + 0.03, V1, y - R - 0.01), (Us(sb) + 0.03, V0, y - R - 0.01), (Us(sb) + 0.03, V0, y - 0.03), (Us(sb) + 0.03, V1, y - 0.03)], 0x4c4a48, (-1, 0, 0))
        quad(k, 'stone', [(Us(sb) + 0.03, V1, y - 0.03), (Us(sa), V1, y - 0.03), (Us(sa), V0, y - 0.03), (Us(sb) + 0.03, V0, y - 0.03)], 0x4c4a48, (0, 0, 1))   # (what the joints show)
        for i in range(n):
            p, q = V1 + (V0 - V1) * (i + 0.35 * (seed % 2) * (0 < i < n)) / n, V1 + (V0 - V1) * (i + 1 + 0.35 * (seed % 2) * (i + 1 < n)) / n
            c = shade(0xaaa69f, 0.93 + 0.13 * rnd('tr', seed, i))
            u, w = Us(sb), Us(sa)
            quad(k, 'stone', [(u + 0.022, p + 0.004, y), (w, p + 0.004, y), (w, q - 0.004, y), (u + 0.022, q - 0.004, y)], c, (0, 0, 1))
            quad(k, 'stone', [(u, p + 0.004, y - 0.022), (u + 0.022, p + 0.004, y), (u + 0.022, q - 0.004, y), (u, q - 0.004, y - 0.022)], shade(c, 1.14), (-1, 0, 1))
            quad(k, 'stone', [(u, p + 0.004, y - R - 0.01), (u, q - 0.004, y - R - 0.01), (u, q - 0.004, y - 0.022), (u, p + 0.004, y - 0.022)], shade(c, 0.86), (-1, 0, 0))
    for i in range(14): tread(FOOT - (i + 1) * TR, FOOT - i * TR, Y0 + (i + 1) * R, i)
    for i in range(3): tread(L1 + (L0 - L1) * i / 3, L1 + (L0 - L1) * (i + 1) / 3, Y0 + 14 * R, 40 + i) if i == 2 else quad(k, 'stone', [(Us(L1 + (L0 - L1) * i / 3), V1, Y0 + 14 * R), (Us(L1 + (L0 - L1) * i / 3), V0, Y0 + 14 * R), (Us(L1 + (L0 - L1) * (i + 1) / 3) + 0.008, V0, Y0 + 14 * R), (Us(L1 + (L0 - L1) * (i + 1) / 3) + 0.008, V1, Y0 + 14 * R)], shade(0xaaa69f, 0.95 + 0.06 * i), (0, 0, 1))
    for i in range(15): tread(L1 - (i + 1) * TR, L1 - i * TR, Y0 + (15 + i) * R, 20 + i)
    quad(k, 'stone', [(Us(41.0), V1, 0), (Us(41.0), V0, 0), (Us(L1 - 15 * TR), V0, 0), (Us(L1 - 15 * TR), V1, 0)], 0xaaa69f, (0, 0, 1))
    # the cheeks: rough stone outside and in, pale slabs on top that bend with the flights
    CH = 0.45
    ch = lambda s: (0.0 if s <= L1 - 14 * TR else top(s)) + CH
    keys = [41.0, L1 - 14 * TR, L1, L1 + 0.4, L0 + TR, FOOT, FOOT + 0.4]
    rough(k, 41.0, FOOT + 0.4, lambda s: line(GY, s) - 0.25, ch, 0.6, 'cheek')
    rough(k, 41.0, FOOT + 0.4, lambda s: top(s) - 0.3, ch, 0.1, 'cheekin', out=-1, mean=0.85)
    rough(k, 0.1, 0.6, lambda v: Y0 - 0.4, lambda v: ch(FOOT + 0.39), FOOT + 0.4, 'cheekend', out=-1, ends=True)
    caps(k, keys, ch, 0.04, 0.66, w=0.9)
    rough(k, 41.0, FOOT + 0.4, lambda s: top(s) - 0.3, ch, -5.25, 'park', out=1, mean=0.85)
    rough(k, 41.0, FOOT + 0.4, lambda s: min(-0.4, line(GY, s) + 0.0), ch, -5.9, 'parkout', out=-1, mean=0.85)
    rough(k, -5.9, -5.25, lambda v: Y0 - 0.4, lambda v: ch(FOOT + 0.39), FOOT + 0.4, 'parkend', out=-1, ends=True)
    caps(k, keys, ch, -5.96, -5.19, w=0.9)
    # steel handrails: round tubes, four bars under each
    ST = 0xc0c4cc
    runs = [(41.5, L1), (L1, L0 + TR), (L0 + TR, FOOT - 0.25)]
    for v, bars in ((-2.44, True), (-2.56, False), (-5.05, True)):
        pts = [41.5, L1 - 14 * TR, L1, L1 + 0.4, L0 + TR, FOOT - 0.25]
        pipe(k, [(Us(s), v, top(s) + 0.94) for s in pts], 0.024, 7, ST, 'wall', ends=True)
        if not bars: continue
        for h in (0.24, 0.41, 0.58, 0.75): pipe(k, [(Us(s), v, top(s) + h) for s in pts], 0.009, 5, ST, 'wall')
        s = 41.6
        while s < FOOT:
            pipe(k, [(Us(s), v, top(s) - 0.12), (Us(s), v, top(s) + 0.92)], 0.019, 6, ST, 'wall'); s += 1.36
    # the lamp by the top of the steps, a fluted mast with four globes
    u, v, y = Us(42.5), -7.6, -1.45
    turned(k, [(0.19, y - 0.4), (0.19, y + 0.1), (0.12, y + 0.18), (0.085, y + 0.6), (0.06, y + 3.5), (0.075, y + 3.55), (0.04, y + 3.62), (0.03, y + 4.05)], 10, 0x2f3038, u, v, to='wall')
    for i in range(3):
        a = i * math.pi * 2 / 3
        c, d = u + 0.3 * math.cos(a), v + 0.3 * math.sin(a)
        pipe(k, [(u, v, y + 3.5), ((u + c) / 2, (v + d) / 2, y + 3.62), (c, d, y + 3.75)], 0.02, 5, 0x2f3038, 'wall')
        turned(k, [(0.0001, y + 3.76), (0.13, y + 3.82), (0.21, y + 3.98), (0.2, y + 4.1), (0.12, y + 4.23), (0.0001, y + 4.27)], 10, 0xffeed6, c, d, to='lit')
    turned(k, [(0.0001, y + 4.05), (0.14, y + 4.1), (0.23, y + 4.28), (0.21, y + 4.42), (0.12, y + 4.55), (0.0001, y + 4.58)], 10, 0xffeed6, u, v, to='lit')
    for s, y in ((56.4, -4.83), (57.1, -4.83)): case(k, s, -4.6, y)


def case(k, s, v, y):
    """A poster case on two legs under a small roof, a poster lit in it."""
    u, G = Us(s), 0x2c4637
    for e in (-0.62, 0.62): bar(k, u + e - 0.04, u + e + 0.04, v - 0.04, v + 0.04, y - 0.2, y + 2.2, G, 0.01, 'wall', along='y')
    bar(k, u - 0.6, u + 0.6, v - 0.08, v + 0.08, y + 0.45, y + 2.1, shade(G, 1.25), 0.015, 'wall')
    for a, b, o in (((-0.74, 2.18), (0.0, 2.36), -1), ((0.74, 2.18), (0.0, 2.36), 1)):
        k.poly('wall', [[(u + a[0], v - 0.24, y + a[1]), (u + a[0], v + 0.24, y + a[1]), (u + b[0], v + 0.24, y + b[1]), (u + b[0], v - 0.24, y + b[1])]], G, (o * 0.3, 0, 1))
        for w in (-1, 1): k.poly('wall', [[(u + a[0], v + w * 0.24, y + a[1]), (u + b[0], v + w * 0.24, y + b[1]), (u + b[0], v + w * 0.24, y + a[1])]], shade(G, 0.9), (0, w, 0))
    quad(k, 'wall', [(u - 0.74, v - 0.24, y + 2.18), (u + 0.74, v - 0.24, y + 2.18), (u + 0.74, v + 0.24, y + 2.18), (u - 0.74, v + 0.24, y + 2.18)], shade(G, 0.7), (0, 0, -1))
    for w in (-1, 1):
        c = (0xb85068, 0x4a7fa8, 0xcf9a4c, 0x7560a6)[int(4 * rnd('case', s, w))]
        quad(k, 'lit', [(u - 0.5, v + w * 0.085, y + 0.58), (u + 0.5, v + w * 0.085, y + 0.58), (u + 0.5, v + w * 0.085, y + 1.98), (u - 0.5, v + w * 0.085, y + 1.98)], [shade(c, 0.6), shade(c, 0.6), mix(c, 0xffe6d0, 0.4), mix(c, 0xffe6d0, 0.4)], (0, w, 0))
        quad(k, 'lit', [(u - 0.38, v + w * 0.09, y + 1.0), (u + 0.1, v + w * 0.09, y + 1.0), (u + 0.32, v + w * 0.09, y + 1.6), (u - 0.2, v + w * 0.09, y + 1.6)], mix(c, 0xffffff, 0.5), (0, w, 0))
        quad(k, 'lit', [(u - 0.38, v + w * 0.09, y + 0.72), (u + 0.38, v + w * 0.09, y + 0.72), (u + 0.38, v + w * 0.09, y + 0.82), (u - 0.38, v + w * 0.09, y + 0.82)], 0xf6e8dc, (0, w, 0))


def kh_yard(k):
    """The poster cases on the terrace."""
    for s in (10.4, 11.8): case(k, s, -0.5, 0.0)


# ------------------------------------------------------------------ St Mary's church (Maarja kirik), Pepleri 1
# The nave from street photographs of 2015 to 2022, the west front and the tower, built again since, after the game's own
# (src/world/pepleri.js, from Martin's street views of August 2024). u = -b, v = -a of that file's church frame, y 0 its G.
MB, MBD, MW, MRED, MREDD, MST, MROOF, MSP, MGOLD, MOAK = 0x9db6e0, 0x7f9bcc, 0xf0f0f4, 0xb9716a, 0xa15f59, 0xb7afa4, 0x646879, 0x5b6a82, 0xe8c45a, 0x8f5a38


class Face:
    """A wall seen from outside: from p to q, (u, v) each, left to right. at(s, d, y): s along it, d out of it."""
    def __init__(f, p, q):
        f.len = math.hypot(q[0] - p[0], q[1] - p[1]); f.t = ((q[0] - p[0]) / f.len, (q[1] - p[1]) / f.len); f.n = (-f.t[1], f.t[0]); f.p = p
    lift = 0.0                                                # (everything on it that much higher)
    def at(f, s, d, y): return (f.p[0] + f.t[0] * s + f.n[0] * d, f.p[1] + f.t[1] * s + f.n[1] * d, y + f.lift)
    def out(f, s, d, y): return (f.t[0] * s + f.n[0] * d, f.t[1] * s + f.n[1] * d, y)
    def quad(f, k, to, pts, col, o=(0, 1, 0)): quad(k, to, [f.at(*q) for q in pts], col, f.out(*o))
    def rect(f, k, to, s0, s1, y0, y1, d, col): f.quad(k, to, [(s0, d, y0), (s1, d, y0), (s1, d, y1), (s0, d, y1)], col)
    def block(f, k, to, s0, s1, d0, d1, y0, y1, col, c=0.012, flat=False):
        """A box standing out of the wall: its face with eased edges and its four sides (flat: the edges lean to the wall, no sides)."""
        c = min(c, (s1 - s0) / 3, (y1 - y0) / 3, (d1 - d0) / 2)
        f.rect(k, to, s0 + c, s1 - c, y0 + c, y1 - c, d1, col)
        for (a, b), (e, g), o in ((((s0, y0), (s1, y0)), ((s1 - c, y0 + c), (s0 + c, y0 + c)), (0, 1, -1)), (((s1, y0), (s1, y1)), ((s1 - c, y1 - c), (s1 - c, y0 + c)), (1, 1, 0)),
                                   (((s1, y1), (s0, y1)), ((s0 + c, y1 - c), (s1 - c, y1 - c)), (0, 1, 1)), (((s0, y1), (s0, y0)), ((s0 + c, y0 + c), (s0 + c, y1 - c)), (-1, 1, 0))):
            h = d0 if flat else d1 - c
            f.quad(k, to, [(a[0], h, a[1]), (b[0], h, b[1]), (e[0], d1, e[1]), (g[0], d1, g[1])], shade(col, 1.04), o)
            if not flat: f.quad(k, to, [(a[0], d0, a[1]), (b[0], d0, b[1]), (b[0], d1 - c, b[1]), (a[0], d1 - c, a[1])], col, (o[0], 0, o[2]))


def arc(c, y, r, n=10): return [(c - r * math.cos(math.pi * i / n), y + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def pierced(k, f, s0, s1, y0, y1, d, col, wins, more=(), tone=0.0, seed=0, to='wall', trim=0.3, pad=0.32, head=lambda c, y, r, t: arc(c, y, r + t)):
    """A wall's face with arched openings left out of it: wins (middle, sill, where the arch springs, half width). It ends
    under their trim, with a band of its own round each, so the shade beside the trim stays there. head: the arch's outline
    over a half width r, t further out."""
    R0, R1 = trim - 0.04, trim - 0.04 + pad
    ys, tint = cuts(y0, y1, [(w[1] - 0.3, w[2]) for w in wins] + [(y, y) for y in more], 0.3), lambda *q: shade(col, 1 - tone / 2 + tone * rnd(seed, *q))
    edge = s0
    for w in [*sorted(wins), None]:
        a, b = edge, (w[0] - w[3] - R1 if w else s1)
        ss = cuts(a, b, [(a, b)], 0.3) if b - a > 0.9 else [a, b]
        n = max(1, round((b - a) / 3))
        if n > 1: ss = sorted({*ss, *(a + (b - a) * i / n for i in range(1, n))})
        for p, q in zip(ss, ss[1:]):
            for e, g in zip(ys, ys[1:]): f.quad(k, to, [(p, d, e), (q, d, e), (q, d, g), (p, d, g)], tint(round(p), round(e)))
        if not w: break
        c, lo, sp, r = w; edge = c + r + R1; lo -= 0.3
        yl = [y for y in ys if y < lo - 0.02] + [lo]
        for p, q in ((c - r - R1, c - r), (c - r, c), (c, c + r), (c + r, c + r + R1)):
            for e, g in zip(yl, yl[1:]): f.quad(k, to, [(p, d, e), (q, d, e), (q, d, g), (p, d, g)], tint(round(c), 'u'))
        f.rect(k, to, c - r - R0, c + r + R0, lo, lo + 0.2, d, tint(round(c), 'u'))
        A = head(c, sp, r, R1); top = max(p[1] for p in A); m = min(y1, top + 0.5)
        for p, q in zip(A, A[1:]): f.quad(k, to, [(p[0], d, p[1]), (q[0], d, q[1]), (q[0], d, m), (p[0], d, m)], tint(round(c), 'o'))
        if y1 - m > 0.05:
            for p, q in ((A[0][0], c), (c, A[-1][0])): f.rect(k, to, p, q, m, y1, d, tint(round(c), 'o'))
        A, B = [(c - r - R0, lo), *head(c, sp, r, R0), (c + r + R0, lo)], [(c - r - R1, lo), *A, (c + r + R1, lo)]
        for (p, q), (g, h) in zip(zip(A, A[1:]), zip(B, B[1:])): f.quad(k, to, [(p[0], d, p[1]), (q[0], d, q[1]), (h[0], d, h[1]), (g[0], d, g[1])], tint(round(c), 'o'))


def ring_band(k, f, c, lo, sp, r0, r1, d0, d1, col, to='wall', n=10, inner=False):
    """A flat band round an arched opening, from its half width r0 out to r1, standing from d0 to d1."""
    A = [(c - r0, lo), *arc(c, sp, r0, n), (c + r0, lo)]; B = [(c - r1, lo), *arc(c, sp, r1, n), (c + r1, lo)]
    for (p, q), (g, h) in zip(zip(A, A[1:]), zip(B, B[1:])):
        f.quad(k, to, [(p[0], d1, p[1]), (q[0], d1, q[1]), (h[0], d1, h[1]), (g[0], d1, g[1])], col)
        m = ((g[0] + h[0]) / 2 - c, 0, max(0.0, (g[1] + h[1]) / 2 - sp))
        f.quad(k, to, [(g[0], d0, g[1]), (h[0], d0, h[1]), (h[0], d1, h[1]), (g[0], d1, g[1])], shade(col, 0.95), m)
        if inner: f.quad(k, to, [(p[0], d0, p[1]), (q[0], d0, q[1]), (q[0], d1, q[1]), (p[0], d1, p[1])], shade(col, 0.95), (-m[0], 0, -m[2]))


def archwin(k, f, c, lo, sp, r, d, col, seed, nx=4, ny=7, deep=0.3, trim=0.3, lit=0.0, key=True, sill=True, louvre=None, bars=None):
    """An arched window in the wall face at d: reveal, trim round it, sill, key stone, and its many small panes or slats."""
    g = d - deep
    A = [(c - r, lo), *arc(c, sp, r), (c + r, lo)]
    for p, q in zip(A, A[1:]):
        m = (c - (p[0] + q[0]) / 2, 0, -max(0.0, (p[1] + q[1]) / 2 - sp))
        f.quad(k, 'wall', [(p[0], g, p[1]), (q[0], g, q[1]), (q[0], d + 0.02, q[1]), (p[0], d + 0.02, p[1])], shade(col, 0.96), m)
    f.quad(k, 'wall', [(c - r, g, lo), (c + r, g, lo), (c + r, d, lo + 0.0), (c - r, d, lo)], shade(col, 0.95), (0, 0, 1))
    if trim:
        ring_band(k, f, c, lo - 0.02, sp, r, r + trim * 0.62, d, d + 0.045, col); ring_band(k, f, c, lo - 0.02, sp, r + trim * 0.62, r + trim, d, d + 0.08, shade(col, 1.02), inner=True)
    if key: f.block(k, 'wall', c - 0.13, c + 0.13, d, d + 0.13, sp + r - 0.04, sp + r + trim + 0.1, col)
    if sill:
        e = r + trim + 0.06
        f.block(k, 'wall', c - e, c + e, d, d + 0.16, lo - 0.14, lo - 0.02, col, 0.02); f.block(k, 'wall', c - e + 0.08, c + e - 0.08, d, d + 0.09, lo - 0.24, lo - 0.14, col, 0.02)
    top = lambda s: sp + math.sqrt(max(0.0, r * r - (s - c) ** 2))
    if louvre is not None:                                    # a belfry's slats, each leaning out at its foot
        f.quad(k, 'wall', [(c - r, g, lo), (c + r, g, lo), (c + r, g, sp), (c - r, g, sp)], 0x20232c)
        k.parts['wall'].append(('quads', [[f.at(p, g, q) for p, q in arc(c, sp, r)]], 0x20232c, f.out(0, 1, 0)))
        n = round((sp + r - lo) / 0.24)
        for i in range(n):
            y = lo + (sp + r - lo) * i / n
            h = r if y <= sp else math.sqrt(max(0.0, r * r - (y - sp) ** 2))
            if h < 0.15: continue
            q = shade(louvre, 0.92 + 0.14 * rnd(seed, i))
            f.quad(k, 'wall', [(c - h, d - 0.07, y + 0.02), (c + h, d - 0.07, y + 0.02), (c + h, g + 0.04, y + 0.2), (c - h, g + 0.04, y + 0.2)], q, (0, 1, 1))
        f.block(k, 'wall', c - 0.04, c + 0.04, g, d - 0.05, lo, sp + r - 0.05, louvre)
        return
    g += 0.02
    X = [c - r + 2 * r * i / nx for i in range(nx + 1)]; Y = [lo + (sp - lo) * j / ny for j in range(ny + 1)]
    for i in range(nx):
        for j in range(ny):
            q = rnd(seed, i, j)
            if rnd(seed, 'l') < lit: f.quad(k, 'lit', [(X[i], g, Y[j]), (X[i + 1], g, Y[j]), (X[i + 1], g, Y[j + 1]), (X[i], g, Y[j + 1])], shade(mix(0x8a5a4a, 0xf4cd9a, j / ny), 0.92 + 0.16 * q))
            else: f.quad(k, 'glass', [(X[i], g, Y[j]), (X[i + 1], g, Y[j]), (X[i + 1], g, Y[j + 1]), (X[i], g, Y[j + 1])], shade(GLASS, 0.82 + 0.34 * q))
    k.parts['lit' if rnd(seed, 'l') < lit else 'glass'].append(('quads', [[f.at(p, g, q) for p, q in arc(c, sp, r)]], 0xf4cd9a if rnd(seed, 'l') < lit else shade(GLASS, 0.95), f.out(0, 1, 0)))
    bc = bars or MW
    ring_band(k, f, c, lo, sp, r - 0.07, r, g, g + 0.06, bc, inner=False)
    for i in range(1, nx): bar_on(k, f, X[i] - 0.022, X[i] + 0.022, lo, top(X[i]) - 0.02, g, g + 0.045, bc)
    for j in [*range(ny + 1), 'x']:
        y = sp + r * 0.5 if j == 'x' else Y[j]
        h = r if j != 'x' else math.sqrt(r * r - (0.5 * r) ** 2)
        w = 0.05 if j in (0, ny) else 0.022
        bar_on(k, f, c - h, c + h, y - w * (j != 0), y + w, g, g + (0.055 if w > 0.03 else 0.04), bc)


def bar_on(k, f, s0, s1, y0, y1, d0, d1, col, to='wall'):
    f.rect(k, to, s0, s1, y0, y1, d1, col)
    if s1 - s0 < y1 - y0:
        for s, o in ((s0, -1), (s1, 1)): f.quad(k, to, [(s, d0, y0), (s, d1, y0), (s, d1, y1), (s, d0, y1)], shade(col, 0.86), (o, 0, 0))
    else:
        for y, o in ((y0, -1), (y1, 1)): f.quad(k, to, [(s0, d0, y), (s1, d0, y), (s1, d1, y), (s0, d1, y)], shade(col, 0.86), (0, 0, o))


def mould(k, path, prof, col, closed=False, to='wall', step=4.0, tone=0.0):
    """A moulding: prof, (out, y) from its foot up, run along path, (u, v) corners left to right as seen from outside, its
    corners mitred."""
    n, N = len(path), []
    for i in range(n if closed else n - 1):
        p, q = path[i], path[(i + 1) % n]; L = math.hypot(q[0] - p[0], q[1] - p[1]); N.append((-(q[1] - p[1]) / L, (q[0] - p[0]) / L))
    M = []
    for i in range(n):
        a, b = (N[i - 1] if closed or i else N[0]), (N[i] if i < len(N) else N[-1])
        w = 1 + a[0] * b[0] + a[1] * b[1]; M.append(((a[0] + b[0]) / w, (a[1] + b[1]) / w))
    for i, o in enumerate(N):
        j = (i + 1) % n; p, q = path[i], path[j]; L = math.hypot(q[0] - p[0], q[1] - p[1])
        m = max(1, round(L / step)); T = sorted({0.0, 1.0, *(x / m for x in range(1, m)), *((0.25 / L, 1 - 0.25 / L) if L > 1.2 else ())})
        P = lambda t, d: (p[0] + M[i][0] * d + (q[0] + M[j][0] * d - p[0] - M[i][0] * d) * t, p[1] + M[i][1] * d + (q[1] + M[j][1] * d - p[1] - M[i][1] * d) * t)
        for (d0, y0), (d1, y1) in zip(prof, prof[1:]):
            for t0, t1 in zip(T, T[1:]): quad(k, to, [(*P(t0, d0), y0), (*P(t1, d0), y0), (*P(t1, d1), y1), (*P(t0, d1), y1)], shade(col, 1 - tone / 2 + tone * rnd(i, round(t0, 3))), (o[0] * (y1 - y0), o[1] * (y1 - y0), -(d1 - d0)) if abs(y1 - y0) + abs(d1 - d0) > 1e-6 else (o[0], o[1], 0))


def cornice(y, out, h, col=None):
    """The profile of a cornice whose top is at y: a fillet, a hollow, a flat face and a round over it."""
    return [(0, y - h), (out * .14, y - h), (out * .14, y - h * .86), (out * .3, y - h * .74), (out * .42, y - h * .56), (out * .74, y - h * .5), (out * .74, y - h * .26), (out * .84, y - h * .2), (out * .97, y - h * .1), (out, y), (0, y + h * .1)]


def dentils(k, f, s0, s1, y0, y1, d0, d1, col, pitch=0.36, w=0.2):
    n = max(1, round((s1 - s0) / pitch))
    for i in range(n):
        s = s0 + (s1 - s0) * (i + 0.5) / n
        f.rect(k, 'wall', s - w / 2, s + w / 2, y0, y1, d1, col)
        for e in (-1, 1): f.quad(k, 'wall', [(s + e * w / 2, d0, y0), (s + e * w / 2, d1, y0), (s + e * w / 2, d1, y1), (s + e * w / 2, d0, y1)], shade(col, 0.9), (e, 0, 0))
        f.quad(k, 'wall', [(s - w / 2, d0, y0), (s + w / 2, d0, y0), (s + w / 2, d1, y0), (s - w / 2, d1, y0)], shade(col, 0.8), (0, 0, -1))


def pilaster(k, f, s0, s1, y0, y1, d, col, far=False):
    """A flat pilaster: a stepped foot, a shaft, a neck ring and a moulded head (far: high up, three plain pieces)."""
    if far:
        f.block(k, 'wall', s0, s1, 0, d, y0 + 0.4, y1 - 0.3, col, 0.03, True); f.block(k, 'wall', s0 - 0.06, s1 + 0.06, 0, d + 0.06, y0, y0 + 0.4, col, 0.05, True); f.block(k, 'wall', s0 - 0.08, s1 + 0.08, 0, d + 0.08, y1 - 0.3, y1, col, 0.06, True)
        return
    base = True
    f.block(k, 'wall', s0, s1, 0, d, y0 + (0.45 if base else 0), y1 - 0.42, col)
    if base: f.block(k, 'wall', s0 - 0.07, s1 + 0.07, 0, d + 0.07, y0, y0 + 0.3, col, 0.02); f.block(k, 'wall', s0 - 0.035, s1 + 0.035, 0, d + 0.035, y0 + 0.3, y0 + 0.45, col, 0.03)
    f.block(k, 'wall', s0 - 0.03, s1 + 0.03, 0, d + 0.03, y1 - 0.42, y1 - 0.34, col, 0.02); f.block(k, 'wall', s0, s1, 0, d, y1 - 0.34, y1 - 0.2, col, 0.005)
    f.block(k, 'wall', s0 - 0.05, s1 + 0.05, 0, d + 0.05, y1 - 0.2, y1 - 0.1, col, 0.03); f.block(k, 'wall', s0 - 0.09, s1 + 0.09, 0, d + 0.09, y1 - 0.1, y1, col, 0.02)


def framed(k, f, s0, s1, y0, y1, d, col, inside, w=0.12):
    """A sunk panel in a raised frame."""
    f.rect(k, 'wall', s0, s1, y0, y1, d + 0.01, inside)
    for a, b, c, e in ((s0, s1, y0, y0 + w), (s0, s1, y1 - w, y1), (s0, s0 + w, y0 + w, y1 - w), (s1 - w, s1, y0 + w, y1 - w)): f.block(k, 'wall', a, b, d, d + 0.06, c, e, col, 0.03, True)


def banner(k, f, s, y, stripes, seed, L=2.35, d0=0.0):
    """A flag hanging from a staff that leans out from the wall, its stripes across the staff, in slack folds."""
    A = lambda t: (s, d0 + 0.74 * t, y + 0.67 * t)
    pipe(k, [f.at(*A(0)), f.at(*A(L))], 0.024, 6, 0xd9dbe3, 'wall', ends=True); f.block(k, 'wall', s - 0.07, s + 0.07, d0, d0 + 0.08, y - 0.12, y + 0.16, 0x4a4b55)
    n, m, w = 2 * len(stripes), 6, 0.95 / (2 * len(stripes))
    def P(i, j):
        t, e = L - 0.06 - w * i, 1.35 * j / m
        x, d, yy = A(t)
        return (x + 0.11 * e * math.sin(i * 1.5 + e * 2.1 + seed), d - 0.16 * e * (1 - i / n) + 0.05 * e * math.cos(i * 1.7 + seed), yy - e)
    for i in range(n):
        c = stripes[i // 2]
        for j in range(m):
            q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
            q0 = shade(c, 0.88 + 0.2 * (0.5 + 0.5 * math.cos(i * 1.7 + j * 0.9 + seed)))
            for e in (-1, 1): f.quad(k, 'wall', [(a + e * 0.004, b, h) for a, b, h in q], q0, (e, 0, 0))


W0, FWX, FBACK, FTOP = 0.4, 11.3, -8.0, 11.5                    # (the front block: its face, half its width, its back, its height)
BAYV, BAYX, TV = 1.3, 4.7, -3.4                                  # the middle bay's face and half width, the tower's middle


# (the ground there, metres over the same 0, at u -12 to 12 along v 1.5, 3 and 6: it stands higher than the map's block had it)
GU, GF = (-12, -9, -6, -3, 0, 3, 6, 9, 12), {1.5: (1.09, 1.18, 1.22, 1.77, 1.86, 1.86, 1.55, 1.45, 1.40), 3.0: (1.08, 1.18, 1.24, 1.62, 1.76, 1.69, 1.47, 1.43, 1.41), 6.0: (1.04, 1.12, 1.23, 1.30, 1.27, 1.33, 1.36, 1.39, 1.41)}


def ground_at(u, v):
    at = lambda r: line(list(zip(GU, GF[r])), u)
    return at(1.5) + (at(3.0) - at(1.5)) * min(1, max(0, (v - 1.5) / 1.5)) if v < 3 else at(3.0) + (at(6.0) - at(3.0)) * min(1, (v - 3) / 3)


def front_ground():
    q = []
    for a, b in zip(GU, GU[1:]):
        for v0, v1 in ((0.2, 3), (3, 9)): q.append([(a, v0, ground_at(a, v0)), (b, v0, ground_at(b, v0)), (b, v1, ground_at(b, v1)), (a, v1, ground_at(a, v1))])
    return q + [[(-20, 0.2, 1.04), (-FWX, 0.2, 1.04), (-FWX, -12, 1.0), (-20, -12, 1.0)], [(FWX, 0.2, 1.4), (20, 0.2, 1.4), (20, -12, 1.2), (FWX, -12, 1.25)]]


def nave_ground():
    q = []
    for side, pts in ((-1, [(0, 1.04), (24, 0.97), (28, 0.72), (36, 0.7), (48, 0.4), (52, -0.06)]), (1, [(0, 1.42), (8, 1.31), (16, .89), (24, .62), (32, .41), (52, .2)])):
        for (a, g), (b, h) in zip(pts, pts[1:]): q.append([(side * NX, -a, g), (side * 22, -a, g), (side * 22, -b, h), (side * NX, -b, h)])
    return q + [[(-22, -50.9, .15), (22, -50.9, .15), (22, -62, 0), (-22, -62, 0)]]


def mk_front(k):
    """The west front: a broad block with a bay under the tower, white dressings on blue plaster."""
    k.at, k.low = (0.0, 6.5, -2.5), 0.8
    k.floor = front_ground()
    path = [(-FWX, FBACK), (-FWX, W0), (-BAYX, W0), (-BAYX, BAYV), (BAYX, BAYV), (BAYX, W0), (FWX, W0), (FWX, FBACK)]
    Lf, Rt, B = Face((-FWX, W0), (-BAYX, W0)), Face((BAYX, W0), (FWX, W0)), Face((-BAYX, BAYV), (BAYX, BAYV))
    Ls, Rs = Face((-FWX, FBACK), (-FWX, W0)), Face((FWX, W0), (FWX, FBACK))
    top = FTOP - 1.25
    for f, c, seed in ((Lf, FWX - 7.2, 'l'), (Rt, 7.2 - BAYX, 'r')):
        w = (c, 3.15, 7.0, 0.85)
        pierced(k, f, 0, f.len, 1.7, top, 0, MB, [w], more=(2.2,), tone=0.05, seed=seed)
        archwin(k, f, *w, 0, MW, ('mf', seed), lit=0.6)
        framed(k, f, c - 1.0, c + 1.0, 8.7, 9.65, 0, MW, shade(MB, 0.94))
    for f, c, seed in ((Ls, -3.8 - FBACK, 'ls'), (Rs, W0 + 3.8, 'rs')):
        w = (c, 3.15, 7.0, 0.85)
        pierced(k, f, 0, f.len, 1.7, top, 0, MB, [w], more=(2.2,), tone=0.05, seed=seed)
        archwin(k, f, *w, 0, MW, ('mf', seed), lit=0.6)
        framed(k, f, c - 1.0, c + 1.0, 8.7, 9.65, 0, MW, shade(MB, 0.94))
        pilaster(k, f, 0.12, 1.1, 1.95, top, 0.12, MW); pilaster(k, f, f.len - 1.1, f.len - 0.12, 1.95, top, 0.12, MW)
    pilaster(k, Lf, 0.12, 1.32, 1.95, top, 0.12, MW); pilaster(k, Rt, Rt.len - 1.32, Rt.len - 0.12, 1.95, top, 0.12, MW)
    # the middle bay: its door in a pedimented porch, the framed tablet over it
    pierced(k, B, 0, B.len, 1.7, top, 0, MB, [], more=(6.0, 7.4), tone=0.05, seed='b')
    for x in (0, B.len):
        f = Face((-BAYX, W0), (-BAYX, BAYV)) if not x else Face((BAYX, BAYV), (BAYX, W0))
        pierced(k, f, 0, f.len, 1.7, top, 0, MB, [], seed='bs'); pilaster(k, f, 0.1, f.len - 0.05, 1.95, top, 0.1, MW)
        pilaster(k, B, *((0.05, 1.15) if not x else (B.len - 1.15, B.len - 0.05)), 1.95, top, 0.12, MW)
    c = B.len / 2
    framed(k, B, c - 1.15, c + 1.15, 7.85, 9.25, 0, MW, 0xe6e6ec, 0.16)
    B = Face((-BAYX, BAYV), (BAYX, BAYV)); B.lift = 1.9
    for e in (-1, 1):
        s0, s1 = sorted((c + e * 1.12, c + e * 1.62)); pilaster(k, B, s0, s1, 0.1, 4.05, 0.2, MW)
        s0, s1 = sorted((c + e * 1.05, c + e * 1.12)); B.block(k, 'wall', s0, s1, 0, 0.1, 0.1, 3.72, MW)
    B.block(k, 'wall', c - 1.12, c + 1.12, 0, 0.1, 3.7, 4.05, MW)
    B.rect(k, 'wall', c - 1.72, c + 1.72, 4.05, 4.3, 0.2, MW); B.block(k, 'wall', c - 1.72, c + 1.72, 0, 0.21, 4.05, 4.3, MW)
    B.block(k, 'wall', c - 1.95, c + 1.95, 0, 0.36, 4.3, 4.46, MW, 0.03)
    A, D = [(c - 2.05, 4.46), (c, 5.5)], [(c, 5.5), (c + 2.05, 4.46)]
    k.parts['wall'].append(('quads', [[B.at(c - 1.8, 0.12, 4.46), B.at(c + 1.8, 0.12, 4.46), B.at(c, 0.12, 5.38)]], shade(MB, 1.03), B.out(0, 1, 0)))
    for p, q in (A, D):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); n = (-(q[1] - p[1]) / L * 0.17, (q[0] - p[0]) / L * 0.17)
        P, Q = (p[0] + n[0] * 0, p[1]), (q[0], q[1]); P2, Q2 = (p[0], p[1] + 0.19), (q[0], q[1] + 0.19)
        B.quad(k, 'wall', [(P[0], 0.4, P[1]), (Q[0], 0.4, Q[1]), (Q2[0], 0.4, Q2[1]), (P2[0], 0.4, P2[1])], MW)
        B.quad(k, 'wall', [(P2[0], 0, P2[1]), (Q2[0], 0, Q2[1]), (Q2[0], 0.4, Q2[1]), (P2[0], 0.4, P2[1])], shade(MSP, 1.05), (n[0], 0, n[1]))
        B.quad(k, 'wall', [(P[0], 0, P[1]), (Q[0], 0, Q[1]), (Q[0], 0.4, Q[1]), (P[0], 0.4, P[1])], shade(MW, 0.9), (-n[0], 0, -n[1]))
    # the oak door: two leaves of three panels, a light of small panes over it
    B.rect(k, 'wall', c - 1.05, c + 1.05, 0.1, 3.02, 0.012, shade(MOAK, 0.75))
    for e in (-1, 1):
        for y0, y1 in ((0.3, 1.0), (1.12, 2.0), (2.12, 2.9)):
            s0, s1 = sorted((c + e * 0.14, c + e * 0.92)); B.block(k, 'wall', s0, s1, 0, 0.05, y0, y1, shade(MOAK, 0.95 + 0.12 * rnd('od', e, y0)), 0.03)
        s0, s1 = sorted((c + e * 0.02, c + e * 0.1)); B.block(k, 'wall', s0, s1, 0, 0.06, 0.12, 3.0, MOAK); s0, s1 = sorted((c + e * 0.96, c + e * 1.05)); B.block(k, 'wall', s0, s1, 0, 0.06, 0.12, 3.0, MOAK)
        pipe(k, [B.at(c + e * 0.06, 0.06, 1.3), B.at(c + e * 0.06, 0.13, 1.33), B.at(c + e * 0.06, 0.13, 1.62), B.at(c + e * 0.06, 0.06, 1.65)], 0.014, 5, 0xc9a24e, 'wall')
    for i in range(5): B.rect(k, 'lit', c - 1.03 + 0.412 * i, c - 1.03 + 0.412 * (i + 1), 3.06, 3.7, 0.015, shade(0xf2c994, 0.9 + 0.15 * rnd('fl', i)))
    for i in range(6): bar_on(k, B, c - 1.05 + 0.41 * i, c - 1.0 + 0.41 * i, 3.04, 3.7, 0.01, 0.06, shade(MOAK, 0.9))
    for y in (3.02, 3.36): bar_on(k, B, c - 1.05, c + 1.05, y, y + 0.045, 0.01, 0.06, shade(MOAK, 0.9))
    for e in (-1, 1): lantern(k, e * 2.15, 5.3, BAYV)
    # its doorstep, and slabs laid as the ground lies before it
    B = Face((-BAYX, BAYV), (BAYX, BAYV))
    for i in range(3): B.block(k, 'stone', c - 1.8 + 1.2 * i + 0.004, c - 0.6 + 1.2 * i - 0.004, 0, 0.36, 1.2, 1.99, shade(0xb4b0ab, 0.95 + 0.1 * rnd('mst', i)), 0.02)
    G = lambda u, v: ground_at(u, v) + 0.03
    for j in range(3):
        for i in range(5):
            a, b, v0, v1 = -2.5 + i + .006, -1.5 + i - .006, BAYV + .36 + .75 * j + .006, BAYV + .36 + .75 * (j + 1) - .006
            quad(k, 'stone', [(a, v0, G(a, v0)), (b, v0, G(b, v0)), (b, v1, G(b, v1)), (a, v1, G(a, v1))], shade(0xaaa6a2, 0.93 + 0.14 * rnd('msl', i, j)), (0, 0, 1))
    # plinth, architrave, frieze, dentils and cornice right round it
    mould(k, path, [(0.1, 0.5), (0.1, 1.74), (0.06, 1.84), (0.06, 1.9), (0, 1.96)], 0xd6d4d6, tone=0.06)
    mould(k, path, [(0, top), (0.13, top), (0.13, top + 0.16), (0.17, top + 0.17), (0.17, top + 0.32), (0.22, top + 0.36), (0, top + 0.38)], MW)
    mould(k, path, [(0.02, top + 0.36), (0.02, FTOP - 0.5)], MBD)
    mould(k, path, cornice(FTOP, 0.46, 0.5), MW)
    for p, q in zip(path, path[1:]):
        f = Face(p, q)
        if f.len > 1: dentils(k, f, 0.1, f.len - 0.1, FTOP - 0.5, FTOP - 0.33, 0, 0.17, MW)
    mould(k, path, [(0.4, FTOP), (0.1, FTOP + 0.22), (0.02, FTOP + 0.3)], MSP)
    quad(k, 'wall', [(-FWX, FBACK, FTOP + 0.28), (FWX, FBACK, FTOP + 0.28), (FWX, W0, FTOP + 0.28), (-FWX, W0, FTOP + 0.28)], MROOF, (0, 0, 1))
    # the flags by the door, the tricolour and the town's, and the one on the corner to the street
    banner(k, B, c - 2.5, 5.0, [0x3f77d6, 0x24242c, 0xf4f4f6], 0.4, d0=0.12); banner(k, B, c + 2.5, 5.0, [0xf4f4f6, 0xd8453f, 0xf4f4f6], 2.1, d0=0.12)
    # rain pipes where the bay meets the block
    for e in (-1, 1): pipe(k, [(e * (BAYX + 0.14), W0 + 0.1, top + 0.2), (e * (BAYX + 0.14), W0 + 0.1, 9.9), (e * (BAYX + 0.14), W0 + 0.1, 2.1), (e * (BAYX + 0.14), W0 + 0.16, 1.95), (e * (BAYX + 0.14), W0 + 0.16, 1.3)], 0.055, 7, shade(MW, 0.92), 'wall')


def square(h, v=TV): return [(-h, v + h), (h, v + h), (h, v - h), (-h, v - h)]


def mk_tower(k):
    """The tower's square stages, each stepping in under its cornice: a plain base, the belfry, the lantern stage."""
    k.at, k.low = (0.0, 21.0, TV), -99.0
    k.floor = [[(-14, -20, FTOP + 0.28), (14, -20, FTOP + 0.28), (14, 14, FTOP + 0.28), (-14, 14, FTOP + 0.28)]]
    def sides(h):
        q = square(h); return [Face(q[i], q[(i + 1) % 4]) for i in range(4)]
    # the base
    for i, f in enumerate(sides(4.75)):
        pierced(k, f, 0, f.len, FTOP + 0.2, 14.3, 0, MB, [], tone=0.05, seed=('t0', i))
        for a, b in ((0.35, 2.9), (3.2, f.len - 3.2), (f.len - 2.9, f.len - 0.35)): framed(k, f, a, b, 12.25, 13.75, 0, shade(MB, 1.06), shade(MB, 0.95), 0.1)
    mould(k, square(4.75), [(0.1, FTOP + 0.2), (0.1, FTOP + 0.55), (0, FTOP + 0.62)], MW, True)
    mould(k, square(4.75), cornice(14.75, 0.42, 0.45), MW, True); mould(k, square(4.75), [(0.38, 14.75), (-0.85, 14.98)], MSP, True)
    # the belfry: louvred sound openings between corner pilasters
    for i, f in enumerate(sides(3.9)):
        w = (f.len / 2, 16.4, 19.0, 1.0)
        pierced(k, f, 0, f.len, 14.75, 21.2, 0, MB, [w], tone=0.05, seed=('t1', i)); archwin(k, f, *w, 0, MW, ('tb', i), louvre=0x6d6f7c, deep=0.32)
        for a, b in ((0.06, 0.95), (f.len - 0.95, f.len - 0.06)): pilaster(k, f, a, b, 15.0, 21.2, 0.12, MW, True)
        for a, b in ((1.25, 2.45), (f.len - 2.45, f.len - 1.25)): framed(k, f, a, b, 16.4, 19.6, 0, shade(MB, 1.06), shade(MB, 0.95), 0.09)
        dentils(k, f, 0.1, f.len - 0.1, 21.85, 21.99, 0, 0.15, MW, 0.55, 0.28)
    mould(k, square(3.9), [(0, 21.2), (0.13, 21.2), (0.13, 21.36), (0.18, 21.4), (0.18, 21.5), (0, 21.53)], MW, True); mould(k, square(3.9), [(0.02, 21.5), (0.02, 21.86)], MBD, True)
    mould(k, square(3.9), cornice(22.3, 0.42, 0.45), MW, True); mould(k, square(3.9), [(0.38, 22.3), (-0.7, 22.52)], MSP, True)
    # the lantern stage, a lit window a side
    for i, f in enumerate(sides(3.2)):
        w = (f.len / 2, 23.7, 25.6, 0.8)
        pierced(k, f, 0, f.len, 22.3, 27.3, 0, MB, [w], tone=0.05, seed=('t2', i)); archwin(k, f, *w, 0, MW, ('tl', i), nx=3, ny=4, lit=1.0, deep=0.26)
        for a, b in ((0.05, 0.75), (f.len - 0.75, f.len - 0.05)): pilaster(k, f, a, b, 22.55, 27.3, 0.11, MW, True)
        dentils(k, f, 0.1, f.len - 0.1, 27.86, 27.99, 0, 0.14, MW, 0.5, 0.26)
    mould(k, square(3.2), [(0, 27.3), (0.12, 27.3), (0.12, 27.44), (0.16, 27.47), (0.16, 27.56), (0, 27.6)], MW, True); mould(k, square(3.2), [(0.02, 27.55), (0.02, 27.87)], MBD, True)
    mould(k, square(3.2), cornice(28.3, 0.4, 0.42), MW, True)
    mould(k, square(3.2), [(0.36, 28.3), (-0.1, 28.45), (-0.75, 28.85)], MSP, True); quad(k, 'wall', [(-2.45, TV - 2.45, 28.85), (2.45, TV - 2.45, 28.85), (2.45, TV + 2.45, 28.85), (-2.45, TV + 2.45, 28.85)], MSP, (0, 0, 1))


def mk_spire(k):
    """The eight-sided drum with its small louvres, the spire that swells at its foot, clad in sheets with standing seams,
    the gilded ball and cross."""
    k.at, k.low = (0.0, 37.5, TV), -99.0
    k.floor = [[(-3.4, TV - 3.4, 28.4), (3.4, TV - 3.4, 28.4), (3.4, TV + 3.4, 28.4), (-3.4, TV + 3.4, 28.4)]]
    O = lambda r: [(r * math.sin(math.pi / 8 + math.pi * i / 4 - math.pi / 4), TV + r * math.cos(math.pi / 8 + math.pi * i / 4 - math.pi / 4)) for i in range(8)]
    q = O(2.36)
    for i in range(8):
        f = Face(q[i], q[(i + 1) % 8]); w = (f.len / 2, 28.95, 29.75, 0.4)
        pierced(k, f, 0, f.len, 28.3, 30.4, 0, MB, [w], seed=('sp', i), trim=0.14, pad=0.06); archwin(k, f, *w, 0, MW, ('sd', i), louvre=0x6d6f7c, deep=0.12, trim=0.14, key=False)
        for a, b in ((0.02, 0.2), (f.len - 0.2, f.len - 0.02)): f.block(k, 'wall', a, b, 0, 0.06, 28.4, 30.4, MW)
    mould(k, q, cornice(30.95, 0.4, 0.55), MW, True)
    R = [(2.72, 30.95), (2.5, 31.1), (2.05, 31.45), (1.68, 32.0), (1.42, 32.8), (1.27, 33.8), (0.98, 36.6), (0.66, 39.8), (0.33, 43.0), (0.14, 44.6)]
    for j, ((r0, y0), (r1, y1)) in enumerate(zip(R, R[1:])):
        A, B = O(r0), O(r1)
        for i in range(8):
            m = (i + 1) % 8; c = shade(MSP, 0.92 + 0.17 * rnd('ss', i, j)); o = (A[i][0] + A[m][0], A[i][1] + A[m][1] - 2 * TV, (r0 - r1) * 1.6)
            h = lambda P, Q, t: (P[0] + (Q[0] - P[0]) * t, P[1] + (Q[1] - P[1]) * t)
            for t0, t1, e in ((0, .5, 1), (.5, 1, 0.94)): quad(k, 'wall', [(*h(A[i], A[m], t0), y0), (*h(A[i], A[m], t1), y0), (*h(B[i], B[m], t1), y1), (*h(B[i], B[m], t0), y1)], shade(c, e), o)
    for i in range(8): pipe(k, [(*O(r + 0.015)[i], y) for r, y in R], 0.035, 5, shade(MSP, 1.2), 'wall')
    for y in (33.8, 36.6, 39.8, 43.0):
        r = dict((b, a) for a, b in R)[y]; mould(k, O(r), [(0.0, y - 0.04), (0.035, y - 0.02), (0.035, y + 0.02), (0, y + 0.04)], shade(MSP, 1.15), True)
    turned(k, [(0.14, 44.55), (0.2, 44.62), (0.1, 44.74)], 10, MGOLD, 0, TV, to='wall')
    turned(k, [(0.0001, 44.7), (0.2, 44.78), (0.31, 44.95), (0.34, 45.08), (0.31, 45.22), (0.2, 45.38), (0.0001, 45.44)], 12, MGOLD, 0, TV, to='lit')
    f = Face((-1, TV), (1, TV))
    for s0, s1, y0, y1 in ((0.95, 1.05, 45.4, 47.1), (0.58, 1.42, 46.35, 46.45)):
        for e in (-1, 1):
            quad(k, 'lit', [(s0 - 1, TV + e * 0.045, y0), (s1 - 1, TV + e * 0.045, y0), (s1 - 1, TV + e * 0.045, y1), (s0 - 1, TV + e * 0.045, y1)], MGOLD, (0, e, 0))
        for u, e in ((s0 - 1, -1), (s1 - 1, 1)): quad(k, 'lit', [(u, TV - .045, y0), (u, TV + .045, y0), (u, TV + .045, y1), (u, TV - .045, y1)], shade(MGOLD, 0.8), (e, 0, 0))
        for y, e in ((y0, -1), (y1, 1)): quad(k, 'lit', [(s0 - 1, TV - .045, y), (s1 - 1, TV - .045, y), (s1 - 1, TV + .045, y), (s0 - 1, TV + .045, y)], shade(MGOLD, 0.9), (0, 0, e))


NX, NA, NZ, EV, RG = 10.55, 7.6, 50.9, 11.1, 16.8                # the nave: half its width, its ends along, eaves and ridge


def mk_nave(k, a0, a1, east):
    """A half of the nave: red plaster over a limestone foot, a string course under tall round-headed windows, white cornice."""
    mid = (a0 + a1) / 2
    k.at, k.low = (0.0, 7.5, -mid), -0.35
    k.floor = nave_ground()
    top = EV - 0.8
    for side in (-1, 1):                                      # -1: the side to the street (b > 0), 1: to the yard
        f = Face((-NX, -a1), (-NX, -a0)) if side < 0 else Face((NX, -a0), (NX, -a1))
        S = (lambda a: a1 - a) if side < 0 else (lambda a: a - a0)
        cs = [12.2 + 5.6 * i for i in range(7) if a0 < 12.2 + 5.6 * i < a1]
        wins = [(S(c), 2.85, 7.5, 0.98) for c in cs]
        pierced(k, f, 0, f.len, 1.3, top, 0, MRED, wins, more=(1.65, 2.28, top - 0.3), tone=0.09, seed=('nv', side, east), trim=0.36)
        for c, w in zip(cs, wins):
            archwin(k, f, *w, 0, 0xe4e0dc, ('nw', side, c), nx=4, ny=8, trim=0.36, key=False, bars=0xc9c7c8, lit=0.3)
            f.block(k, 'wall', w[0] - 1.5, w[0] + 1.5, 0, 0.1, 9.35, 9.45, MREDD, 0.02)
        mouldline = [(f.p[0], f.p[1]), f.at(f.len, 0, 0)[:2]]
        mould(k, mouldline, [(0, 2.2), (0.09, 2.22), (0.09, 2.36), (0.03, 2.44), (0, 2.46)], MREDD, tone=0.06)
        mould(k, mouldline, [(0.06, 1.24), (0.06, 1.38), (0, 1.45)], shade(MRED, 0.92), tone=0.06)
        stones(k, f, 0, f.len, -0.6, 1.27, 0.07, ('ns', side, east))
        mould(k, mouldline, [(0, top), (0.1, top), (0.1, top + 0.2), (0.03, top + 0.22)], 0xe9e6e4)
        mould(k, mouldline, cornice(EV, 0.45, 0.5), 0xe9e6e4)
        dentils(k, f, 0, f.len, EV - 0.5, EV - 0.34, 0, 0.16, 0xe9e6e4, 0.62, 0.32)
        mould(k, mouldline, [(0.4, EV - 0.02), (0.54, EV - 0.02), (0.56, EV + 0.1), (0.5, EV + 0.1), (0.48, EV + 0.03)], shade(MROOF, 1.25))          # its gutter
        for a in ([9.35, 26.2] if not east else [43.0]):
            pipe(k, [f.at(S(a), d, y) for d, y in ((0.5, EV), (0.42, EV - 0.3), (0.13, EV - 0.95), (0.13, 1.4), (0.13, 0.9), (0.13, 0.2))], 0.06, 7, shade(MRED, 0.88), 'wall')
            for y in (2.6, 5.2, 7.8): f.block(k, 'wall', S(a) - 0.09, S(a) + 0.09, 0, 0.1, y - 0.03, y + 0.03, shade(MRED, 0.8))
        if east and side < 0:                                 # the side door under the second window from the east end
            c = S(40.2); f.block(k, 'wall', c - 0.95, c + 0.95, 0, 0.14, 0.2, 2.58, 0xb9b2a8, 0.02); f.rect(k, 'wall', c - 0.6, c + 0.6, 0.3, 2.4, 0.15, 0x6d5a4c)
            for y0, y1 in ((0.62, 1.35), (1.45, 2.32)):
                for e in (-1, 1): s0, s1 = sorted((c + e * 0.06, c + e * 0.52)); f.block(k, 'wall', s0, s1, 0.14, 0.18, y0, y1, 0x7a6656, 0.02)
        # its slope of the roof, laid in sheets
        n = round((a1 - a0) / 0.62); h1 = NZ - 8.5
        for i in range(n):
            p, q = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            E = lambda a, t: (side * (NX + 0.5) * (1 - t), -a, EV + 0.03 + (RG - EV) * t)
            c = shade(MROOF, 0.93 + 0.14 * rnd('rf', i, side, east))
            tp, tq = (1.0 if a <= h1 else max(0.0, (NZ + 0.5 - a) / (NZ + 0.5 - h1)) for a in (p, q))
            for t0, t1 in ((0, .5), (.5, 1)): quad(k, 'wall', [E(p, tp * t0), E(q, tq * t0), E(q, tq * t1), E(p, tp * t1)], shade(c, 1.0 if t0 else 0.96), (side * 5.7, 0, 11))
    if not east:                                              # the gable over the front, its slopes capped
        f = Face((-NX, -a0), (NX, -a0))
        G = lambda s: EV + (RG - EV) * (1 - abs(s - NX) / NX)
        for p, q in ((0, 3.4), (3.4, 5.6), (5.6, NX), (NX, 2 * NX - 5.6), (2 * NX - 5.6, 2 * NX - 3.4), (2 * NX - 3.4, 2 * NX)): f.quad(k, 'wall', [(p, 0, EV), (q, 0, EV), (q, 0, G(q)), (p, 0, G(p))], shade(MW, 0.97))
        for s, e in ((0, 1), (2 * NX, -1)): coping(k, *(((-NX - .3, EV - .1), (0, RG + .02)) if e > 0 else ((0, RG + .02), (NX + .3, EV - .1))), -a0 - 0.35, -a0 + 0.14, 0.2, MW)
        return
    # the east end: three windows, the one to the street with a door and its steps under it
    f = Face((NX, -a1), (-NX, -a1))
    wins = [(NX - 6, 2.85, 7.3, 0.95), (NX, 2.85, 7.3, 0.95), (NX + 6, 2.85, 7.3, 0.95)]
    pierced(k, f, 0, f.len, 1.3, top, 0, MRED, wins, more=(1.65, 2.28, top - 0.3), tone=0.09, seed='ee', trim=0.36)
    for i, w in enumerate(wins): archwin(k, f, *w, 0, 0xe4e0dc, ('ne', i), nx=4, ny=8, trim=0.36, key=False, bars=0xc9c7c8, lit=0.3)
    ml = [f.p, f.at(f.len, 0, 0)[:2]]
    for prof, c in (([(0, 2.2), (0.09, 2.22), (0.09, 2.36), (0.03, 2.44), (0, 2.46)], MREDD), ([(0.06, 1.24), (0.06, 1.38), (0, 1.45)], shade(MRED, 0.92)), ([(0, top), (0.1, top), (0.1, top + 0.2), (0.03, top + 0.22)], 0xe9e6e4), (cornice(EV, 0.45, 0.5), 0xe9e6e4)): mould(k, ml, prof, c)
    dentils(k, f, 0, f.len, EV - 0.5, EV - 0.34, 0, 0.16, 0xe9e6e4, 0.62, 0.32)
    stones(k, f, 0, f.len, -0.6, 1.27, 0.07, 'es')
    h1, n = NZ - 8.5, 34
    for i in range(n):
        p, q = -1 + 2 * i / n, -1 + 2 * (i + 1) / n; H = lambda x, t: (x * (NX + .5) * (1 - t), -(NZ + .5 + (h1 - NZ - .5) * t), EV + .03 + (RG - EV) * t)
        if abs(p) > 0.999 or abs(q) > 0.999 or True: quad(k, 'wall', [H(p, 0), H(q, 0), H(q, .5), H(p, .5)], shade(MROOF, 0.9 + 0.14 * rnd('rh', i)), (0, -5.7, 8.5)); quad(k, 'wall', [H(p, .5), H(q, .5), H(q, .98), H(p, .98)], shade(MROOF, 0.94 + 0.14 * rnd('rh', i)), (0, -5.7, 8.5))


def stones(k, f, s0, s1, y0, y1, d, seed):
    """A foot of limestone blocks in courses, their faces hardly proud."""
    f.rect(k, 'stone', s0, s1, y0, y1, d - 0.03, 0x77716a)
    f.quad(k, 'stone', [(s0, 0, y1), (s1, 0, y1), (s1, d, y1), (s0, d, y1)], MST, (0, 0, 1))
    y, j = y0, 0
    while y < y1 - 0.05:
        h = 0.3 + 0.12 * rnd(seed, j); h = y1 - y if y + h > y1 - 0.2 else h; s = s0
        while s < s1 - 0.02:
            w = 0.5 + 0.7 * rnd(seed, j, round(s, 2)); w = s1 - s if s + w > s1 - 0.3 else w
            f.rect(k, 'stone', s + 0.01, s + w - 0.01, y + 0.01, y + h - 0.01, d + 0.012 * rnd(seed, s, j), shade(mix(MST, 0x9f8f86, rnd(seed, s, j, 1) * 0.7), 0.88 + 0.2 * rnd(seed, s, j, 2)))
            s += w
        y += h; j += 1


# ------------------------------------------------------------------ the two office houses at the start of the lap: Playtech
# (Uueturu 4) and SEB (Vanemuise 4) with the white house beside it (src/race/playtech.js). Measured on street photographs of
# April 2018 and May 2022 drawn square on. Their map walls are taken out of the town's houses (src/world/tartu/bare.js), so
# windows stand as deep in them as they do. Walls as the map has them, (x, z), left to right as seen from the street.
def framed_by(a, b):
    """The kit's (u, v) of a place on the map, for a landmark whose front runs from a to b."""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); t = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    return lambda p: ((p[0] - m[0]) * t[0] + (p[1] - m[1]) * t[1], -(p[0] - m[0]) * t[1] + (p[1] - m[1]) * t[0])


def minus(r, holes):
    """A rectangle (s0, s1, y0, y1) without the holes that cut into it: what is left, in rectangles."""
    out = [r]
    for h in holes:
        nxt = []
        for a, b, c, d in out:
            if h[0] >= b - 1e-6 or h[1] <= a + 1e-6 or h[2] >= d - 1e-6 or h[3] <= c + 1e-6: nxt.append((a, b, c, d)); continue
            if h[2] > c: nxt.append((a, b, c, h[2]))
            if h[3] < d: nxt.append((a, b, h[3], d))
            e, g = max(c, h[2]), min(d, h[3])
            if h[0] > a: nxt.append((a, h[0], e, g))
            if h[1] < b: nxt.append((h[1], b, e, g))
        out = nxt
    return [q for q in out if q[1] - q[0] > 0.03 and q[3] - q[2] > 0.03]


def plain(k, f, s0, s1, y0, y1, d, col, holes=(), to='wall', tone=0.05, seed=0, step=4.0, more=(), pad=0.14):
    """A wall's face on a Face, its openings left out, each piece of it a hair its own tone."""
    ss, ys = cuts(s0, s1, [(h[0], h[1]) for h in holes], pad), cuts(y0, y1, [(h[2], h[3]) for h in holes] + [(y, y) for y in more], pad)
    for a, b in list(zip(ss, ss[1:])):
        if b - a > step * 1.5: n = round((b - a) / step); ss += [a + (b - a) * i / n for i in range(1, n)]
    ss = sorted(ss)
    for a, b in zip(ss, ss[1:]):
        for c, e in zip(ys, ys[1:]):
            m, n = (a + b) / 2, (c + e) / 2
            if any(h[0] < m < h[1] and h[2] < n < h[3] for h in holes): continue
            f.rect(k, to, a, b, c, e, d, shade(col, 1 - tone / 2 + tone * rnd(seed, round(m / 2), round(n / 2))))


def hollow(k, f, s0, s1, y0, y1, d, deep, col, to='wall', sill=None, foot=True):
    """The four sides of an opening."""
    g = d - deep
    for s, o in ((s0, 1), (s1, -1)): f.quad(k, to, [(s, d, y0), (s, g, y0), (s, g, y1), (s, d, y1)], shade(col, 0.96), (o, 0, 0))
    f.quad(k, to, [(s0, d, y1), (s1, d, y1), (s1, g, y1), (s0, g, y1)], shade(col, 0.9), (0, 0, -1))
    if foot: f.quad(k, 'wall' if sill else to, [(s0, d, y0), (s1, d, y0), (s1, g, y0), (s0, g, y0)], sill or col, (0, 0, 1))


def panes_on(k, f, us, ys, d, frame, pane, w=0.05, t=0.05, edge=0.07):
    """`grid` on a Face: us and ys the places of its bars and rails."""
    for i, (a, b) in enumerate(zip(us, us[1:])):
        for j, (c, e) in enumerate(zip(ys, ys[1:])):
            to, lo, hi = pane(i, j)
            if to is None: continue
            f.quad(k, to, [(a, d, c), (b, d, c), (b, d, e), (a, d, e)], lo if hi is None else [lo, lo, hi, hi])
    for i, u in enumerate(us):
        e = edge if i in (0, len(us) - 1) else w
        a = u if i == 0 else u - e if i == len(us) - 1 else u - e / 2
        bar_on(k, f, a, a + e, ys[0], ys[-1], d, d + t, frame)
    for j, y in enumerate(ys):
        e = edge if j in (0, len(ys) - 1) else w
        a = y if j == 0 else y - e if j == len(ys) - 1 else y - e / 2
        bar_on(k, f, us[0], us[-1], a, a + e, d, d + t - 0.006, frame)


def cap(k, path, y, col, out=0.05, h=0.12, back=0.3):
    """The metal edge along a flat roof's rim, its top seen from above."""
    mould(k, path, [(0, y - h), (out, y - h), (out, y + 0.02), (-back, y + 0.03)], col)


def spot(k, f, s, y, col, lit=0xffe2b8, w=0.2):
    """A small square lamp on a wall that shines down it."""
    f.block(k, 'wall', s - w / 2, s + w / 2, 0.0, w * 1.05, y, y + w * 0.9, col)
    f.quad(k, 'lit', [(s - w * 0.36, 0.03, y - 0.004), (s + w * 0.36, 0.03, y - 0.004), (s + w * 0.36, w * 0.9, y - 0.004), (s - w * 0.36, w * 0.9, y - 0.004)], lit, (0, 0, -1))


def sky(seed, bright=0.0, warm=(0xb98f78, 0xffdfba), tone=0x56658a):
    """`panes` that hold the evening's sky: dark at the foot, paler at the head."""
    p = panes(seed, bright, warm, tone)
    def f(i, j):
        to, lo, hi = p(i, j)
        return (to, lo, hi) if to == 'lit' else (to, shade(lo, 0.92), mix(lo, 0xa9b9e6, 0.55))
    return f


# ---- Playtech: y 0 at world 9.0
PW = {'N': ((1565.8, 3100.2), (1560.5, 3105.15)), 'U': ((1560.5, 3105.15), (1577.95, 3123.4)), 'C': ((1577.95, 3123.4), (1585.55, 3118.4)),
      'E': ((1585.55, 3118.4), (1590.75, 3127.25)), 'F': ((1590.75, 3127.25), (1613.55, 3104.05)), 'T': ((1594.75, 3123.15), (1585.4, 3112.4))}
PK = framed_by(*PW['F'])
pt = lambda w: Face(PK(PW[w][0]), PK(PW[w][1]))
SLATE, SEAM, ALU, ALUD, PALE, STEEL = 0x6b6a6c, 0x59575c, 0xc3c3ca, 0x8b8b93, 0xd4d1d6, 0x9b9ba3
GFLOOR = [(0, -.5), (4, -.72), (8, -.97), (12, -1.27), (16, -1.55), (20, -1.85), (24, -2.2), (28, -2.6), (32.6, -3.45)]           # (the ground along Uueturu)


def slates(k, f, s0, s1, y0, y1, holes, seed, lo=None):
    """Stone tiles, 120 by 60 cm in a running bond, with open joints over a dark ground. lo(s): the ground, nothing is laid under it."""
    plain(k, f, s0, s1, y0, y1, 0.0, SEAM, holes, tone=0)
    g, d, j = 0.008, 0.014, math.floor(y0 / 0.6)
    while j * 0.6 < y1:
        s = math.floor(s0 / 1.2) * 1.2 - (0.6 if j % 2 else 0)
        while s < s1:
            a, b, c, e = max(s0, s), min(s1, s + 1.2), max(y0, j * 0.6), min(y1, j * 0.6 + 0.6)
            s += 1.2
            if b - a < 0.05 or e - c < 0.05 or (lo and e < lo((a + b) / 2) - 0.25): continue
            col = shade(SLATE, 0.93 + 0.13 * rnd(seed, j, round(a, 1)))
            for p, q, r, t in minus((a + g, b - g, c + g, e - g), holes): f.rect(k, 'wall', p, q, r, t, d, col)
        j += 1


def alu_window(k, f, s0, s1, y0, y1, seed, sash=None, deep=0.28, bright=0.12, rails=()):
    """A window deep in the tiles: a pale metal frame, a narrow opening sash at one side, a thin bright sill."""
    hollow(k, f, s0, s1, y0, y1, 0.014, deep, shade(SLATE, 0.92), sill=ALU)
    us = [s0, s0 + sash, s1] if sash else [s0, s1]
    panes_on(k, f, us, [y0, *rails, y1], 0.014 - deep, ALU, sky(seed, bright, (0xb98f78, 0xffdfba), tone=0x505e80), t=0.06, edge=0.08)
    f.block(k, 'wall', s0 - 0.03, s1 + 0.03, 0.0, 0.06, y0 - 0.035, y0, ALU, 0.008)


def pl_front(k):
    """The long front on Uueturu: three rows of six wide windows, deep in the tiles; the street falls away along it."""
    k.at = (2.9, 4.0, 0.0); f = pt('F')
    lo = lambda s: line(GFLOOR, s)
    k.floor = [[f.at(a, -0.2, p), f.at(b, -0.2, q), f.at(b, 6, q), f.at(a, 6, p)] for (a, p), (b, q) in zip(GFLOOR, GFLOOR[1:])]
    S0, S1, T = 5.73, f.len, 11.2
    xs = [7.15 + 4.15 * i for i in range(6)]
    holes = [(x, x + 3.25, a, b) for a, b in ((0.25, 2.65), (4.05, 5.9), (7.55, 9.35)) for x in xs]
    vents = [(a, a + 1.0, -1.5, -0.65) for a in (24.0, 25.3)]
    slates(k, f, S0, S1, -3.9, T, holes + vents, 'pf', lo)
    for i, h in enumerate(holes): alu_window(k, f, *h, ('pf', i), sash=1.05, bright=0.14 if i > 5 else 0.3)
    for a, b, c, e in vents:
        hollow(k, f, a, b, c, e, 0.014, 0.08, ALUD); f.rect(k, 'wall', a, b, c, e, -0.066, 0x2b2a30)
        for i in range(6): y = c + (e - c) * i / 6; f.quad(k, 'wall', [(a, -0.01, y), (b, -0.01, y), (b, -0.06, y + 0.12), (a, -0.06, y + 0.12)], ALUD, (0, 1, 1))
    cap(k, [f.at(S0, 0.014, 0)[:2], f.at(S1, 0.014, 0)[:2]], T, ALUD)
    # the tower's side over this roof
    t = pt('T'); slates(k, t, 0.0, t.len, T, 15.4, [], 'pt'); cap(k, [t.at(0, 0.014, 0)[:2], t.at(t.len, 0.014, 0)[:2]], 15.4, ALUD)


def pl_corner(k):
    """The entrance corner: the tower's end with the blue name, the way in under its canopy, the glazed stair."""
    k.at = (-15.6, 8.0, 0.0); F, E, C = pt('F'), pt('E'), pt('C')
    P = 0.6                                                     # (the podium's top)
    q = lambda f, s0, s1, d, y: [f.at(s0, -0.6, y), f.at(s1, -0.6, y), f.at(s1, d, y), f.at(s0, d, y)]
    k.floor = [q(C, 2.6, C.len, 6.4, P), q(C, -2, 2.6, 6, 0.1), q(E, 6.4, E.len + 4, 6, -0.1), [F.at(-3, 0, -0.45), F.at(9, 0, -1.0), F.at(9, 5, -1.0), F.at(-3, 5, -0.45)]]
    # ---- the tower's end on Uueturu
    slates(k, F, 0.0, 5.73, -1.6, 15.4, [], 'pf0', lambda s: line(GFLOOR, s)); cap(k, [E.at(0, 0.014, 0)[:2], F.at(0, 0.014, 0)[:2], F.at(5.73, 0.014, 0)[:2]], 15.4, ALUD)
    B = 0x3f74e6
    for i in range(6): F.block(k, 'wall', 0.5 + i * 0.95, 0.56 + i * 0.95, 0.0, 0.16, 13.9, 15.0, 0x3c3b44)
    for y in (14.1, 14.8): F.block(k, 'wall', 0.3, 5.5, 0.1, 0.15, y, y + 0.05, 0x3c3b44)
    n = len(k.parts['lit'])
    letters(k, 'playtech', 0, 0, 0, 1.25, B, 0.12, font='/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf', width=4.15, rim=0x27479a)
    # (set on the wall by hand: `letters` writes along u at v)
    for i in range(n, len(k.parts['lit'])):
        kind, polys, col, o = k.parts['lit'][i]
        k.parts['lit'][i] = (kind, [[F.at(1.45 + u, 0.18 + v, 14.05 + y) for u, v, y in p] for p in polys], col, F.out(*o))
    for rx, ry, y, w in ((0.58, 0.42, 0.0, 0.1), (0.36, 0.24, -0.05, 0.08), (0.15, 0.09, -0.08, 0.06)):               # its swirl
        ring = [(0.82 + rx * math.cos(a) * 0.98 - ry * math.sin(a) * 0.16, 14.45 + y + ry * math.sin(a) + rx * math.cos(a) * 0.2) for a in (2 * math.pi * i / 20 + 0.6 for i in range(18))]
        for (a, b), (c, e) in zip(ring, ring[1:]):
            L = math.hypot(c - a, e - b); nx, ny = -(e - b) / L * w / 2, (c - a) / L * w / 2
            F.quad(k, 'lit', [(a - nx, 0.3, b - ny), (c - nx, 0.3, e - ny), (c + nx, 0.3, e + ny), (a + nx, 0.3, b + ny)], B)
    # ---- the entrance wall: glass doors in a dark recess, three French windows with their rails, a roller door
    way, gate, wins = (0.0, 4.9, P, 3.35), (5.05, 6.1, P, 2.6), [(1.3, 3.35, a, a + 2.4) for a in (4.5, 7.62, 10.78)]
    slates(k, E, 0.0, E.len, -0.6, 15.4, [way, gate, *wins], 'pe')
    D = -0.4
    hollow(k, E, *way, 0.014, 0.414, 0x4b464b); plain(k, E, way[0], way[1], way[2], way[3], D, 0x3a363b, [(1.2, 3.75, P, 2.85)], tone=0.04)
    x = [1.2, 1.62, 2.47, 3.32, 3.75]
    panes_on(k, E, x, [P, 2.85], D - 0.05, ALU, lambda i, j: ('lit', 0xa87f66, 0xffe0b8), w=0.09, t=0.09, edge=0.08)
    for s in (2.37, 2.57): pipe(k, [E.at(s, D + 0.04, P + 0.85), E.at(s, D + 0.1, P + 0.9), E.at(s, D + 0.1, P + 1.45), E.at(s, D + 0.04, P + 1.5)], 0.014, 5, STEEL, 'wall')
    E.block(k, 'wall', 4.78, 4.9, -0.38, 0.05, P, 3.35, 0x2b2a30)
    hollow(k, E, *gate, 0.014, 0.1, ALUD); n = 14
    for i in range(n): y = gate[2] + (gate[3] - gate[2]) * i / n; E.quad(k, 'wall', [(gate[0], -0.07, y), (gate[1], -0.07, y), (gate[1], -0.085, y + 2.0 / n - 0.02), (gate[0], -0.085, y + 2.0 / n - 0.02)], shade(0xa3a3ab, 0.96 + 0.06 * (i % 2)), (0, 1, 0.2))
    E.quad(k, 'wall', [(gate[0], -0.088, gate[2]), (gate[1], -0.088, gate[2]), (gate[1], -0.088, gate[3]), (gate[0], -0.088, gate[3])], 0x6d6d75)
    for i, w in enumerate(wins):
        alu_window(k, E, *w, ('pe', i), sash=0.5, bright=0.0 if i else 1.0)
        for y in (0.3, 0.58, 0.86, 1.14): pipe(k, [E.at(w[0] - 0.12, 0.17, w[2] + y), E.at(w[1] + 0.12, 0.17, w[2] + y)], 0.014, 5, STEEL, 'wall', ends=True)
        for s in (w[0] - 0.06, w[1] + 0.06):
            E.block(k, 'wall', s - 0.02, s + 0.02, 0.15, 0.19, w[2] + 0.2, w[2] + 1.17, STEEL)
            for y in (0.32, 1.1): E.block(k, 'wall', s - 0.015, s + 0.015, 0.0, 0.16, w[2] + y, w[2] + y + 0.03, STEEL)
    # the canopy with the name on its edge
    y0, y1, V = 3.35, 4.2, 1.7
    E.block(k, 'wall', 0.0, 4.35, 0.0, V, y0, y1, 0x86868d, 0.02)
    E.quad(k, 'wall', [(0.0, 0.0, y0), (4.35, 0.0, y0), (4.35, V, y0), (0.0, V, y0)], 0x77767e, (0, 0, -1)); E.quad(k, 'wall', [(0.0, 0.0, y1), (4.35, 0.0, y1), (4.35, V, y1), (0.0, V, y1)], 0x6f6e76, (0, 0, 1))
    for s in (1.0, 2.2, 3.4): E.quad(k, 'lit', [(s - 0.12, 0.7, y0 - 0.006), (s + 0.12, 0.7, y0 - 0.006), (s + 0.12, 0.94, y0 - 0.006), (s - 0.12, 0.94, y0 - 0.006)], 0xffe9c8, (0, 0, -1))
    n = len(k.parts['wall'])
    letters(k, 'playtech', 0, 0, 0, 0.62, 0x2f2e36, 0.05, font='/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf', width=2.1, to='wall', rim=0x1f1e25)
    for i in range(n, len(k.parts['wall'])):
        kind, polys, col, o = k.parts['wall'][i]
        k.parts['wall'][i] = (kind, [[E.at(1.45 + u, V + 0.02 + v, 3.62 + y) for u, v, y in p] for p in polys], col, E.out(*o))
    # ---- the stair's wall: tiles, and in them four floors of dark glass between pale bands
    s0, s1, top = 1.85, 7.6, 13.2
    slates(k, C, 0.0, C.len, -0.4, 15.4, [(s0, s1, -0.4, top)], 'pc'); cap(k, [C.at(0, 0.014, 0)[:2], C.at(C.len, 0.014, 0)[:2]], 15.4, ALUD)
    hollow(k, C, s0, s1, -0.4, top, 0.014, 0.12, ALUD, foot=False)
    C.block(k, 'wall', s0, s1, -0.1, 0.0, -0.4, P - 0.02, 0x3a383f)
    G, fl = -0.09, [(P, 3.5), (4.5, 6.75), (7.62, 9.9), (10.78, top)]
    x = [s0, 3.95, 5.85, s1]
    for j, (a, b) in enumerate(fl):
        p = sky(('pc', j), 0.0, tone=0x454f6a)
        warm = lambda i, _, j=j: ('lit', 0x86695a, 0xf0c69a) if (i, j) in ((0, 1), (2, 1), (1, 0)) else p(i, 0)
        if j:
            panes_on(k, C, x, [a, b], G, ALU, warm, w=0.08, t=0.07, edge=0.09)
            C.block(k, 'wall', s0, s1, G, G + 0.075, fl[j - 1][1], a, PALE, 0.01)
            for u in x[1:3]: bar_on(k, C, u - 0.02, u + 0.02, fl[j - 1][1], a, G + 0.075, G + 0.085, ALUD)
        else:
            for i in (0, 2): panes_on(k, C, [x[i], x[i + 1]], [a, a + 0.62, b], G, ALU, lambda _, q, i=i: warm(i, q), w=0.08, t=0.07, edge=0.08)
            panes_on(k, C, [x[1], (x[1] + x[2]) / 2, x[2]], [a, 2.65, b], G - 0.03, ALU, lambda i, q: ('lit', 0xa87f66, 0xffe0b8) if not q else p(1, 0), w=0.12, t=0.11, edge=0.12)
            for s in (4.76, 5.04): pipe(k, [C.at(s, 0.04, P + 0.85), C.at(s, 0.1, P + 0.9), C.at(s, 0.1, P + 1.45), C.at(s, 0.04, P + 1.5)], 0.014, 5, STEEL, 'wall')
    C.block(k, 'wall', s1 - 0.26, s1, -0.08, 0.06, P, top, ALU, 0.02)
    # cameras and lamps on the corners
    for f, s, y in ((C, 0.35, 7.2), (C, 0.55, 3.0), (E, 9.4, 3.2)): f.block(k, 'wall', s - 0.05, s + 0.05, 0.0, 0.12, y, y + 0.1, PALE); pipe(k, [f.at(s, 0.1, y + 0.02), f.at(s + 0.1, 0.36, y - 0.08)], 0.05, 8, PALE, 'wall', ends=True)


def pl_wing(k):
    """The wing along Ülikooli: narrow windows in the tiles, tall ones on the street, a pale floor set back over them."""
    f, n = pt('U'), pt('N')
    mid = f.at(f.len / 2, 0, 0); k.at = (mid[0], 7.0, mid[1])
    k.floor = [[f.at(-8, -0.2, 0.1), f.at(f.len + 3, -0.2, 0.05), f.at(f.len + 3, 6, 0.05), f.at(-8, 6, 0.1)], [n.at(-3, -0.2, 0.12), n.at(n.len + 6, -0.2, 0.12), n.at(n.len + 6, 6, 0.12), n.at(-3, 6, 0.12)]]
    T, X = 10.75, 22.4                                          # (the tiles' top; the end by the corner goes higher)
    xs = [1.87 * (i + 1) for i in range(11)]
    holes = [(x, x + 1.03, a, a + 1.5) for a in (4.55, 7.68) for x in xs] + [(x, x + 1.03, 1.0, 3.05) for x in xs]
    slates(k, f, 0.0, X, -0.9, T, holes, 'pu'); slates(k, f, X, f.len, -0.9, 15.2, [], 'pu2')
    for i, h in enumerate(holes):
        low = h[2] < 2
        alu_window(k, f, *h, ('pu', i), sash=None if low else 0.36, deep=0.2, bright=0.35 if low else 0.14, rails=(2.35,) if low else ())
    cap(k, [n.at(0, 0.014, 0)[:2], f.at(0, 0.014, 0)[:2], f.at(X, 0.014, 0)[:2]], T, ALUD, back=0.42); cap(k, [f.at(X, 0.014, 0)[:2], f.at(f.len, 0.014, 0)[:2]], 15.2, ALUD)
    f.quad(k, 'wall', [(X, -0.4, T), (X, 0.014, T), (X, 0.014, 15.2), (X, -0.4, 15.2)], SLATE, (-1, 0, 0))
    # the top floor, its pale panels 0.4 m behind the tiles
    D, H = -0.4, 14.0
    for g, L, seed in ((f, X, 'top'), (n, n.len, 'topn')):
        w = [(a, a + 2.35, T + 0.85, T + 2.45) for a in (0.9 + 3.35 * i for i in range(int((L - 1.2) / 3.35)))]
        a0 = 0.4 if g is f else 0.0; a1 = L if g is f else L - 0.4
        plain(k, g, a0, a1, T, H, D, shade(PALE, 0.8), w, tone=0)
        m = round((a1 - a0) / 1.68)
        for i in range(m):
            for c, e in ((T + 0.02, T + 0.85), (T + 0.85, T + 2.45), (T + 2.45, H)):
                for p in minus((a0 + (a1 - a0) * i / m + 0.008, a0 + (a1 - a0) * (i + 1) / m - 0.008, c + 0.008, e - 0.008), w): g.rect(k, 'wall', *p, D + 0.012, shade(PALE, 0.95 + 0.08 * rnd(seed, i, c)))
        for i, h in enumerate(w):
            if h[1] > a1: continue
            hollow(k, g, *h, D + 0.012, 0.1, PALE); panes_on(k, g, [h[0], (h[0] + h[1]) / 2, h[1]], [h[2], h[3]], D - 0.09, 0xeceaf0, sky((seed, i), 0.16, (0xb98f78, 0xffdfba)), t=0.06, edge=0.08)
        g.quad(k, 'wall', [(a0, D, H), (a1, D, H), (a1, 0.1, H), (a0, 0.1, H)], shade(PALE, 0.9), (0, 0, -1)); g.rect(k, 'wall', -0.1 if g is f else 0, L if g is f else L + 0.1, H, H + 0.22, 0.1, 0xe6e4ea)
        g.quad(k, 'wall', [(0, 0.1, H + 0.22), (L, 0.1, H + 0.22), (L, -0.4, H + 0.25), (0, -0.4, H + 0.25)], 0xa9a7ae, (0, 0, 1))
    # the end towards the old town
    nh = [(2.8, 4.4, a, a + 1.6) for a in (4.55, 7.68)] + [(1.2, 2.2, 1.0, 3.05), (5.1, 6.1, 1.0, 3.05)]
    slates(k, n, 0.0, n.len, -0.9, T, nh, 'pn')
    for i, h in enumerate(nh): alu_window(k, n, *h, ('pn', i), sash=0.55 if h[2] > 2 else None, deep=0.2)


# ---- SEB, dark brick in a square grid of windows, and the white house beside it: y 0 at world 9.3
SW = {'V': ((1547.35, 3168.25), (1572.65, 3147.95)), 'N': ((1572.65, 3147.95), (1551.8, 3125.0)), 'W': ((1528.85, 3145.2), (1547.35, 3168.25)), 'L': ((1551.8, 3125.0), (1530.15, 3101.3))}
SK = framed_by(*SW['V'])
sb = lambda w: Face(SK(SW[w][0]), SK(SW[w][1]))
CLINK, INKY, STOP = 0x5a565b, 0x211f25, 21.6
SV_G = [(0, 3.04), (4, 2.5), (8, 2.13), (12, 1.73), (16, 1.33), (20, 1.01), (24, 0.7), (28, 0.34), (32.4, 0.03)]                # (the pavement's fall down Vanemuise)
FLOORS = [4.6, 7.8, 11.0, 14.2, 17.4]                          # (the foot of each floor's openings; each 2.42 square)


def clinker(k, f, s0, s1, y0, y1, holes, seed, d=0.0, more=()): plain(k, f, s0, s1, y0, y1, d, CLINK, holes, 'brick', 0.09, seed, 3.0, more)


def office(k, f, h, seed, bright=0.1, blind=0.25):
    """A big square pane 0.34 m deep in the brick, a dark metal head over it; some with a blind half down."""
    a, b, c, e = h; g = -0.34
    hollow(k, f, a, b, c, e, 0.0, 0.34, CLINK, 'brick', sill=0x2f2c32)
    panes_on(k, f, [a, b], [c, e], g, INKY, sky(seed, bright, (0xb98f78, 0xffdfba), tone=0x5b6a90), t=0.06, edge=0.07)
    f.quad(k, 'wall', [(a, g + 0.065, e - 0.13), (b, g + 0.065, e - 0.13), (b, g + 0.065, e), (a, g + 0.065, e)], INKY)
    r = rnd(seed, 'b')
    if r < blind:
        y = e - 0.5 - 1.2 * rnd(seed, 'c'); m = 6
        f.rect(k, 'glass', a + 0.07, b - 0.07, y, e - 0.07, g + 0.012, 0x76809a); f.rect(k, 'wall', a + 0.07, b - 0.07, y - 0.03, y, g + 0.016, 0xb9bccb)


def terrace(k, f, h):
    """An opening of the roof terrace at a corner: nothing behind the brick but the sky, a glass rail; its back seen through the next one."""
    a, b, c, e = h
    hollow(k, f, a, b, c, e, 0.0, 0.34, CLINK, 'brick', sill=0x3a363a)
    f.rect(k, 'glass', a, b, c, c + 1.05, -0.2, 0x59657c); f.block(k, 'wall', a, b, -0.22, -0.18, c + 1.03, c + 1.08, 0x55525a, 0.008)
    f.quad(k, 'glass', [(a, -0.21, c), (b, -0.21, c), (b, -0.21, c + 1.05), (a, -0.21, c + 1.05)], 0x59657c, (0, -1, 0))


def behind(k, f, s0, s1, y0, y1, holes):
    """The inner side of the brick by a terrace."""
    for p in minus((s0, s1, y0, y1), holes): f.quad(k, 'brick', [(p[0], -0.34, p[2]), (p[1], -0.34, p[2]), (p[1], -0.34, p[3]), (p[0], -0.34, p[3])], CLINK, (0, -1, 0))
    f.quad(k, 'wall', [(s0, -0.34, y1), (s1, -0.34, y1), (s1, 0, y1), (s0, 0, y1)], 0x45414a, (0, 0, 1))


def loggia(k, f, h, seed, deep=1.15):
    """An open balcony in the grid: brick sides, dark glass at its back behind slim posts, a rail."""
    a, b, c, e = h
    hollow(k, f, a, b, c, e, 0.0, deep, CLINK, 'brick', sill=0x3a363a)
    us = [a + (b - a) * i / 4 for i in range(5)]
    warm = rnd(seed) < 0.5
    panes_on(k, f, us, [c, e], -deep, INKY, lambda i, j: ('lit', shade(0x59443e, 0.8 + 0.4 * rnd(seed, i)), shade(0xb98f66, 0.8 + 0.3 * rnd(seed, i))) if warm and rnd(seed, i, 7) < 0.6 else ('glass', shade(0x3a4252, 0.85 + 0.3 * rnd(seed, i)), None), w=0.06, t=0.06)
    f.block(k, 'wall', a, b, -0.16, -0.12, c + 1.02, c + 1.07, 0x55525a, 0.01)


def shopfront(k, f, a, b, y0, y1, deep, seed, posts, share=0.75, band=None, sides=True):
    """Tall dark-framed glass on the street, lit from inside."""
    if sides: hollow(k, f, a, b, y0, y1, 0.0, deep, CLINK, 'brick', sill=0x4a464b)
    us = [a + (b - a) * i / posts for i in range(posts + 1)]
    lit = lambda i, j: ('lit', shade(0x3a2c2a, 0.8 + 0.4 * rnd(seed, i)), shade(0xd9a57a, 0.72 + 0.3 * rnd(seed, i))) if rnd(seed, i, 'l') < share else ('glass', 0x3f4656, None)
    panes_on(k, f, us, [y0, y1 - 0.75, y1], -deep, INKY, lit, w=0.07, t=0.07, edge=0.08)
    if band is not None: f.block(k, 'lit', a + 0.1, b - 0.1, -deep + 0.03, -deep + 0.09, y1 - 0.7, y1 - 0.08, band)


def seb_name(k, f, s, y, h, col, rim, d, wide, rules=False, to='lit'):
    """The three white letters with a thin rule between each two."""
    n = len(k.parts[to]); w = wide / 3
    for i, c in enumerate('SEB'): letters(k, c, wide * (i + 0.5) / 3, 0, 0, h * 1.38, col, 0.08, font='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', to=to, rim=rim, middle=True)
    for i in range(n, len(k.parts[to])):
        kind, polys, cc, o = k.parts[to][i]
        k.parts[to][i] = (kind, [[f.at(s + u, d + v, y + q) for u, v, q in p] for p in polys], cc, f.out(*o))
    if rules:
        for i in (1, 2): f.block(k, to, s + w * i - 0.025, s + w * i + 0.025, d, d + 0.06, y - 0.12, y + h + 0.12, col, 0.005)


def sb_vanemuise(k):
    """Its side up Vanemuise: eight windows a floor, open balconies by the corner, blind panels of brick on the climbing street."""
    k.at = (0.0, 7.0, 0.0); f = sb('V'); lo = lambda s: line(SV_G, s)
    k.floor = [[f.at(a, -0.6, p), f.at(b, -0.6, q), f.at(b, 6, q), f.at(a, 6, p)] for (a, p), (b, q) in zip(SV_G, SV_G[1:])]
    xs = [1.0 + 3.836 * i for i in range(8)]
    up = [(x, x + 2.42, y, y + 2.42) for y in FLOORS for x in xs]
    CUT, doors, blind = (29.3, f.len, -0.4, 3.8), [(xs[5], xs[5] + 2.42, -0.4, 3.75), (xs[6], xs[6] + 2.42, -0.4, 3.75)], [(x, x + 2.42, -0.6, 3.45) for x in xs[:5]]
    clinker(k, f, 0.0, f.len, -0.4, STOP, up + doors + blind + [CUT], 'sv', more=(4.2, 21.0))
    for i, h in enumerate(up):
        if i in (5, 6, 7): loggia(k, f, h, ('svl', i))
        elif i in (32, 39): terrace(k, f, h)
        else: office(k, f, h, ('sv', i))
    behind(k, f, 0.2, 3.9, 17.0, STOP, [up[32]]); behind(k, f, 27.0, f.len - 0.34, 17.0, STOP, [up[39]])
    for i, h in enumerate(blind): hollow(k, f, *h, 0.0, 0.1, CLINK, 'brick', foot=False); clinker(k, f, h[0], h[1], h[2], h[3], [], ('svb', i), -0.1)
    for i, h in enumerate(doors): shopfront(k, f, h[0], h[1], lo(h[1]) - 0.1, h[3], 0.62, ('svd', i), 2, 0.5)
    shopfront(k, f, CUT[0], CUT[1] + 0.02, 0.0, CUT[3], 0.5, 'svc', 3, 0.8, sides=False)
    f.quad(k, 'brick', [(CUT[0], 0.0, -0.4), (CUT[0], -0.5, -0.4), (CUT[0], -0.5, CUT[3]), (CUT[0], 0.0, CUT[3])], CLINK, (1, 0, 0)); f.quad(k, 'wall', [(CUT[0], 0.0, CUT[3]), (CUT[1], 0.0, CUT[3]), (CUT[1], -0.5, CUT[3]), (CUT[0], -0.5, CUT[3])], 0x4a464b, (0, 0, -1))
    for i, x in enumerate(xs[:-1]): spot(k, f, x + 2.42 + 0.71, 7.25 if i < 4 else 4.0, 0x37343a)
    cap(k, [f.at(0, 0, 0)[:2], f.at(f.len, 0, 0)[:2]], STOP, 0x45414a, 0.04)
    seb_name(k, f, 23.5, 20.35, 0.98, 0xf4f3f8, 0xa9a8b4, 0.12, 3.4, True)


def sb_ulikooli(k):
    """Its side on Ülikooli: the same grid, shops between the brick piers, the corner cut back under it."""
    f = sb('N'); m = f.at(f.len / 2, 0, 0); k.at = (m[0], 7.0, m[1])
    k.floor = [[f.at(-3, -0.6, 0), f.at(f.len + 3, -0.6, 0), f.at(f.len + 3, 6, -0.1), f.at(-3, 6, -0.1)]]
    xs = [0.85 + 3.82 * i for i in range(8)]
    up = [(x, x + 2.42, y, y + 2.42) for y in FLOORS for x in xs]
    CUT, shops = (0.0, 2.72, -0.5, 3.8), [(x - 0.1, x + 2.42, -0.5, 3.7) for x in xs[1:]]
    clinker(k, f, 0.0, f.len, -0.5, STOP, up + shops + [CUT], 'sn', more=(4.2, 21.0))
    for i, h in enumerate(up):
        if i in (0, 1, 2): loggia(k, f, h, ('snl', i))
        elif i == 32: terrace(k, f, h)
        else: office(k, f, h, ('sn', i))
    behind(k, f, 0.34, 4.6, 17.0, STOP, [up[32]])
    for i, h in enumerate(shops): shopfront(k, f, h[0], h[1], -0.12, h[3], 0.36, ('sns', i), 3, 0.45, 0xd9b04a if i == 2 else None)
    shopfront(k, f, CUT[0] - 0.02, CUT[1], 0.0, CUT[3], 0.5, 'snc', 3, 0.85, sides=False)
    f.quad(k, 'brick', [(CUT[1], 0.0, -0.4), (CUT[1], -0.5, -0.4), (CUT[1], -0.5, CUT[3]), (CUT[1], 0.0, CUT[3])], CLINK, (-1, 0, 0)); f.quad(k, 'wall', [(CUT[0], 0.0, CUT[3]), (CUT[1], 0.0, CUT[3]), (CUT[1], -0.5, CUT[3]), (CUT[0], -0.5, CUT[3])], 0x4a464b, (0, 0, -1))
    for x in xs[:-1]: spot(k, f, x + 2.42 + 0.7, 4.0, 0x37343a)
    cap(k, [f.at(0, 0, 0)[:2], f.at(f.len, 0, 0)[:2]], STOP, 0x45414a, 0.04)
    seb_name(k, f, 0.42, 20.35, 0.98, 0xf4f3f8, 0xa9a8b4, 0.12, 3.4, True); seb_name(k, f, 1.05, 4.0, 0.42, 0x8d8a93, 0x55525a, 0.1, 1.3, to='wall')
    f.block(k, 'wall', 3.1, 3.75, 0.0, 0.025, 3.05, 3.2, 0xe9e9ee, 0.004)                        # (the street's plate)
    for s in (8.0, 11.75): banner(k, f, s, 4.1, [0x6aa544, 0x6aa544, 0x78b34e, 0x6aa544], s, 1.9)


def sb_uphill(k):
    """Its end over the retaining wall, half behind the hillside."""
    f = sb('W'); m = f.at(f.len / 2, 0, 0); k.at = (m[0], 14.0, m[1]); k.low = 2.5
    k.floor = [[f.at(-1, -0.4, 7.2), f.at(f.len - 2.5, -0.4, 7.2), f.at(f.len - 2.5, 5, 7.6), f.at(-1, 5, 7.6)]]
    xs = [1.3 + 4.1 * i for i in range(7)]
    up = [(x, x + 2.42, y, y + 2.42) for y in FLOORS[1:] for x in xs]
    clinker(k, f, 0.0, f.len, 2.6, STOP, up, 'sw')
    for i, h in enumerate(up):
        if i == 27: terrace(k, f, h)
        else: office(k, f, h, ('sw', i))
    behind(k, f, f.len - 6.0, f.len - 0.34, 17.0, STOP, [up[27]])
    cap(k, [f.at(0, 0, 0)[:2], f.at(f.len, 0, 0)[:2]], STOP, 0x45414a, 0.04)


def sb_white(k):
    """The white house next door on Ülikooli: a grid of pale concrete, wide windows in two, a glazed street floor."""
    f = sb('L'); m = f.at(f.len / 2, 0, 0); k.at = (m[0], 7.0, m[1]); W, T = 0xe9e7ec, 21.7
    k.floor = [[f.at(-3, -0.6, -0.1), f.at(f.len + 3, -0.6, -0.1), f.at(f.len + 3, 6, -0.15), f.at(-3, 6, -0.15)]]
    n, P = 9, f.len / 9
    holes = [(P * i + 0.34, P * (i + 1) - 0.34, 3.6 * j + (0.5 if j else -0.05), 3.6 * j + 3.05) for j in range(6) for i in range(n)]
    plain(k, f, 0.0, f.len, -0.6, T, 0.0, W, holes, tone=0.05, seed='l', more=(0.0, T - 0.4))
    for i, h in enumerate(holes):
        hollow(k, f, *h, 0.0, 0.26, shade(W, 0.97), sill=0xb9b8c0); low = h[2] < 0.4; a, b = h[0], h[1]
        warm = sky(('l', i), 0.5 if low else 0.13, (0xa87f66, 0xffdcb2), tone=0x5a688c)
        panes_on(k, f, [a, a + (b - a) * 0.5, b] if low else [a, a + (b - a) * 0.36, b], [h[2], 2.35, h[3]] if low else [h[2], h[3]], -0.26, 0x4d4b54 if low else 0xdad8e0, warm, t=0.06, edge=0.07)
        if not low: f.block(k, 'wall', a - 0.02, b + 0.02, -0.02, 0.05, h[2] - 0.04, h[2], 0xb9b8c0, 0.008)
    for i in range(1, n): f.block(k, 'wall', P * i - 0.012, P * i + 0.012, 0.0, 0.006, 0.0, T, shade(W, 0.8), 0.002)              # (the joints between its cast frames)
    for j in range(1, 6): f.block(k, 'wall', 0.0, f.len, 0.0, 0.006, 3.6 * j - 0.012, 3.6 * j + 0.012, shade(W, 0.8), 0.002)
    cap(k, [f.at(0, 0, 0)[:2], f.at(f.len, 0, 0)[:2]], T, 0xc9c7cf, 0.05)
    for t, s, y, size, w, c, font in (('LHV', 1.2, 17.68, 0.78, 1.9, 0x1f1e25, 'truetype/liberation/LiberationSans-Bold.ttf'), ('Postimees', 4.5, 17.72, 0.68, 3.7, 0x2f66c4, 'truetype/liberation/LiberationSerif-Bold.ttf')):
        q = len(k.parts['lit']); letters(k, t, 0, 0, 0, size, c, 0.06, font='/usr/share/fonts/' + font, width=w)
        for i in range(q, len(k.parts['lit'])):
            kind, polys, cc, o = k.parts['lit'][i]; k.parts['lit'][i] = (kind, [[f.at(s + u, 0.02 + v, y + z) for u, v, z in p] for p in polys], cc, f.out(*o))


# ------------------------------------------------------------------ the retaining wall up Vanemuise beside SEB (STONE in
# src/race/playtech.js): granite boulders of every colour in brown mortar, stepping up with the street, a thin cast cap; from
# photographs of April 2018 and May 2022. s runs up the street from SEB, y 0 at world 16; every 4 m the foot of its face and its top.
WALL_L, WALL_V = 96.0, 0.36
WALL_FOOT = [12.02, 12.33, 12.67, 13.0, 13.33, 13.64, 13.97, 14.34, 14.64, 14.98, 15.3, 15.64, 15.98, 16.31, 16.64, 16.96, 17.28, 17.6, 17.92, 18.23, 18.5, 18.81, 19.1, 19.4, 19.7]
WALL_TOP = [16.63, 16.95, 17.29, 17.62, 17.93, 18.26, 18.61, 18.93, 19.28, 19.58, 19.93, 20.27, 20.6, 20.93, 21.25, 21.58, 21.89, 22.2, 22.38, 22.57, 22.73, 22.81, 22.85, 22.97]
BOULDER = (0x7c736d, 0x6e6762, 0x7d6a64, 0x918577, 0x5f5d62, 0x696a65, 0x857570, 0x746b67, 0x9a8f83, 0x645f5b, 0x77635e, 0x716f73, 0x807a75, 0x6a625e)
MORTAR = 0x6b645e


def boulders():
    """Stones thrown at the wall, big ones first, each where it touches none: (s, y, half its width)."""
    out, cell = [], {}
    y0 = lambda s: line([(4.0 * i, y - 16) for i, y in enumerate(WALL_FOOT)], s)
    top = lambda s: WALL_TOP[min(23, int(s // 4))] - 16
    for q, (r0, r1, n) in enumerate(((0.28, 0.38, 2200), (0.2, 0.27, 9000), (0.11, 0.16, 12000))):
        for i in range(n):
            s, h, r = WALL_L * rnd('bs', q, i), rnd('by', q, i), r0 + (r1 - r0) * rnd('br', q, i)
            a, b = y0(s) - 0.12, top(s) - r * 0.8
            y = a + (b - a) * h
            if s < r or s > WALL_L - r or min(top(s - r * 0.9), top(s + r * 0.9)) < y + r * 0.8: continue
            c = (int(s // 1), int(y // 1))
            if any(((s - p[0]) / 1.12) ** 2 + (y - p[1]) ** 2 < ((r + p[2]) * 0.84) ** 2 for dx in (-1, 0, 1) for dy in (-1, 0, 1) for p in cell.get((c[0] + dx, c[1] + dy), ())): continue
            out.append((s, y, r)); cell.setdefault(c, []).append((s, y, r))
    return out, cell


def vane_wall(k, i):
    """One 16 m stretch of it, the i-th from SEB."""
    global STONES
    if 'STONES' not in globals(): STONES = boulders()
    many, cell = STONES
    s0, s1 = 16.0 * i, 16.0 * (i + 1); U = lambda s: WALL_L / 2 - s
    foot, tops = lambda s: line([(4.0 * j, y - 16) for j, y in enumerate(WALL_FOOT)], s), WALL_TOP[i * 4:i * 4 + 4]
    k.at = (U((s0 + s1) / 2), (foot(s0) + tops[-1] - 16) / 2, 0.0); k.low = -9.0
    k.floor = [[(U(s0 + 4 * j), 0.3, foot(s0 + 4 * j)), (U(s0 + 4 * j + 4), 0.3, foot(s0 + 4 * j + 4)), (U(s0 + 4 * j + 4), 5, foot(s0 + 4 * j + 4)), (U(s0 + 4 * j), 5, foot(s0 + 4 * j))] for j in range(4)]
    for j, t in enumerate(tops):
        a, b, y1 = s0 + 4 * j, s0 + 4 * j + 4, t - 16
        for c, d in ((a, a + 1.33), (a + 1.33, a + 2.67), (a + 2.67, b)):
            ys = [(foot(c) - 0.4, foot(d) - 0.4), (foot(c) + 0.25, foot(d) + 0.25), (y1 - 0.25, y1 - 0.25), (y1, y1)]
            for (p, q), (r, t2) in zip(ys, ys[1:]): quad(k, 'stone', [(U(c), WALL_V, p), (U(d), WALL_V, q), (U(d), WALL_V, t2), (U(c), WALL_V, r)], shade(MORTAR, 0.94 + 0.12 * rnd('m', round(c, 1), round(r, 1))), (0, 1, 0))
        # its cap, cast in lengths of two metres
        for c in (a, a + 2):
            col = shade(0x8d8478, 0.92 + 0.16 * rnd('cap', c))
            bar(k, U(c + 2) + 0.012, U(c) - 0.012, -0.36, WALL_V + 0.05, y1 - 0.02, y1 + 0.09, col, 0.02, 'stone')
        prev = WALL_TOP[i * 4 + j - 1] - 16 if i * 4 + j else None
        if prev is not None and y1 > prev: quad(k, 'stone', [(U(a), -0.36, prev), (U(a), WALL_V, prev), (U(a), WALL_V, y1), (U(a), -0.36, y1)], MORTAR, (1, 0, 0))
        elif prev is None: quad(k, 'stone', [(U(a), -0.36, foot(a) - 0.4), (U(a), WALL_V, foot(a) - 0.4), (U(a), WALL_V, y1), (U(a), -0.36, y1)], MORTAR, (1, 0, 0))
    N = 7
    for s, y, r in many:
        if not s0 <= s < s1: continue
        near = [p for dx in (-1, 0, 1) for dy in (-1, 0, 1) for p in cell.get((int(s // 1) + dx, int(y // 1) + dy), ()) if p != (s, y, r)]
        turn, wide, tall = 6.283 * rnd('t', s), 1.12 + 0.2 * (rnd('w', s) - 0.3), 0.98 + 0.16 * (rnd('h', s) - 0.5)
        n = N if r > 0.22 else 6 if r > 0.17 else 5
        rim = []
        for j in range(n):
            a = turn + 2 * math.pi * (j + 0.5 * (rnd('j', s, j) - 0.5)) / n; dx, dy = math.cos(a) * wide, math.sin(a) * tall
            R = r * (1.12 + 0.2 * rnd('q', s, j))
            for p in near:                                     # (never into its neighbour: half way to it, by their sizes)
                ex, ey = p[0] - s, p[1] - y; L = math.hypot(ex, ey); g = (dx * ex + dy * ey) / L
                if g > 0.05: R = min(R, (L * r / (r + p[2]) - 0.012) / g)
            rim.append((dx * max(R, r * 0.5), dy * max(R, r * 0.5)))
        d = min(0.11, 0.07 + 0.16 * r * rnd('d', s)); e = 0.035 * (rnd('e', s) - 0.5)
        col = shade(BOULDER[int(len(BOULDER) * rnd('c', s))], 0.86 + 0.26 * rnd('k', s))
        V = [(U(s + a), WALL_V - 0.02, y + b) for a, b in rim] + [(U(s + a * 0.74), WALL_V + d * (0.62 + 0.3 * rnd('i', s, j)) + e * b / r, y + b * 0.74) for j, (a, b) in enumerate(rim)]
        if r < 0.17:                                           # (a small one: a low point)
            k.parts['stone'].append(('smooth', (V[:n] + [(U(s), WALL_V + d * 0.8, y)], [(j, (j + 1) % n, n) for j in range(n)], [(0, 1, 0)] * n), col)); continue
        F = [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)]; O = [(-(rim[j][0] + rim[(j + 1) % n][0]) * 3, 0.8, (rim[j][1] + rim[(j + 1) % n][1]) * 3) for j in range(n)]
        for j in range(1, n - 1): F.append((n, n + j, n + j + 1)); O.append((0, 1, 0))
        k.parts['stone'].append(('smooth', (V, F, O), col))


FILES = {'kuuni7': [('north', ['north'], k7_north, PIECES), ('shop', ['shop'], k7_shop, PIECES), ('south', ['south'], k7_south, PIECES)],
         'kontserdimaja': [('west', ['west'], lambda k: kh_block(k, KS0, 21.3, True, False), PIECES), ('east', ['east'], lambda k: kh_block(k, 21.3, KS1, False, True), PIECES),
                           ('steps', ['steps'], kh_steps, PIECES), ('cases', ['cases'], kh_yard, PIECES)],
         'maarja': [('front', ['front'], mk_front, PIECES), ('tower', ['tower'], mk_tower, PIECES), ('spire', ['spire'], mk_spire, PIECES),
                    ('nave', ['nave'], lambda k: mk_nave(k, NA, 29.25, False), PIECES), ('east', ['east'], lambda k: mk_nave(k, 29.25, NZ, True), PIECES)],
         'playtech': [('front', ['front'], pl_front, PIECES), ('corner', ['corner'], pl_corner, PIECES), ('wing', ['wing'], pl_wing, PIECES)],
         'seb': [('vanemuise', ['vanemuise'], sb_vanemuise, PIECES), ('ulikooli', ['ulikooli'], sb_ulikooli, PIECES), ('uphill', ['uphill'], sb_uphill, PIECES), ('white', ['white'], sb_white, PIECES)],
         'vanemuise': [(f'wall{i}', [f'wall{i}'], lambda k, i=i: vane_wall(k, i), PIECES) for i in range(6)]}

if __name__ == '__main__':
    want = sys.argv[sys.argv.index('--file') + 1] if '--file' in sys.argv else None
    for name, units in FILES.items():
        if want in (None, name): S.main(units, f'lm-{name}')
