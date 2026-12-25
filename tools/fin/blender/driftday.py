"""What a drift event brings to Ahvenisto, made in Blender (Martin, 25 Dec 2026, with four recordings and three pictures of the
drift days there: "go frame by frame and ad all the detail of the ddirft track additions. so that both drift and track are
dirvable at the same time"): the blown-up arches, the coaches with their tents and tiled floors, the crowd's
fences, cones, the start light, recovery trucks, the scaffold stand, marquees and boxes.

    /path/to/python-with-bpy tools/fin/blender/driftday.py [--samples 48] [--only arch,coach] [--look out.png]

Made as life.py's things are (its head says how a unit lies and what its corners take) into public/data/hml/bake/driftday.bin;
src/world/hml/driftday.js sets them down and has what is written on them. Kinds of things, never a real one: no team's livery, no name, no
maker's badge, no sponsor of the recordings; nothing traced off them. No people. (The drift cars themselves are the game's own parked ones:
src/cars/models/legends.)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from life import (A, B2, STEEL, DARK, RUBBER, GLASS, WHITE, tube, side, wheel, lights, pane, main)                 # noqa: E402
from build import lathe                           # noqa: E402

BLACK, YELLOW, ORANGE, RED, GALV = 0x23242a, 0xe2c53c, 0xe06a35, 0xc2403a, 0xb4b9bf


# ------------------------------------------------------------------ blown-up things
def blown(k, path, a, b, col, n=16):
    """A blown-up tube along points (u, y) in the plane v = 0, square with round corners, mitred where it bends, each length a
    skin of its own (so its seams stay sharp)."""
    ring = [(abs(math.cos(q)) ** 0.5 * math.copysign(1, math.cos(q)), abs(math.sin(q)) ** 0.5 * math.copysign(1, math.sin(q))) for q in (2 * math.pi * (i + 0.5) / n for i in range(n))]
    way = [(lambda dx, dy: (dx / math.hypot(dx, dy), dy / math.hypot(dx, dy)))(path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1]) for i in range(len(path) - 1)]
    def cut(i):                                   # the way across the tube at a joint, and how much wider the mitre is
        s, t = way[max(0, i - 1)], way[min(len(way) - 1, i)]
        x, y = s[0] + t[0], s[1] + t[1]; l = math.hypot(x, y); x /= l; y /= l
        return (-y, x), 1 / max(0.4, x * s[0] + y * s[1])
    for i in range(len(way)):
        p, q = path[i], path[i + 1]; (n0, m0), (n1, m1) = cut(i), cut(i + 1)
        verts, faces, outs = [], [], []
        rows = 4
        for j in range(rows + 1):
            f = j / rows; c = (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f); belly = 1 + 0.05 * math.sin(math.pi * f)
            nx, ny, m = n0[0] + (n1[0] - n0[0]) * f, n0[1] + (n1[1] - n0[1]) * f, m0 + (m1 - m0) * f
            l = math.hypot(nx, ny); nx, ny = nx / l, ny / l
            for e, w in ring: verts.append((c[0] + nx * e * a * m * belly, w * b * belly, c[1] + ny * e * a * m * belly))
        for j in range(rows):
            for h in range(n):
                g = (j * n + h, j * n + (h + 1) % n, (j + 1) * n + (h + 1) % n, (j + 1) * n + h); f = (j + 0.5) / rows
                mid = [sum(verts[x][c] for x in g) / 4 for c in range(3)]
                faces.append(g); outs.append((mid[0] - (p[0] + (q[0] - p[0]) * f), mid[1], mid[2] - (p[1] + (q[1] - p[1]) * f)))
        k.parts['wall'].append(('smooth', (verts, faces, outs), col))


def bars(k, u, a, b, y0, n, h=0.34, gap=0.2, lean=0.26):
    """The slanted yellow bars at a leg's foot, on both its broad sides."""
    w = a * 0.66
    for s in (-1, 1):
        for i in range(n):
            y = y0 + i * (h + gap)
            k.poly('slats', [[(u - w, s * (b * 1.055 + 0.012), y + lean), (u + w, s * (b * 1.055 + 0.012), y), (u + w, s * (b * 1.055 + 0.012), y + h), (u - w, s * (b * 1.055 + 0.012), y + h + lean)]], YELLOW, (0, s, 0))


def guys(k, u, y, out, feet):
    for v in (-1, 1):
        tube(k, [(u, v * 0.3, y), (u + out, v * feet, 0.12)], 0.012, 3, 0xc9c6bd, 'slats')
        k.box('wall', u + out - 0.24, u + out + 0.24, v * feet - 0.16, v * feet + 0.16, 0, 0.16, 0x8f8672); k.box('wall', u + out - 0.2, u + out + 0.2, v * feet - 0.13, v * feet + 0.13, 0.16, 0.25, 0x9a917b)


def arch(k):
    """The arch over the main straight: 18.5 m from leg to leg, 6.9 m high, so that all of the road goes under it."""
    S, H, a, b = 18.5, 6.2, 0.68, 0.62
    blown(k, [(-S / 2, 0), (-S / 2, 3.7), (-S / 2 + 2.7, H), (S / 2 - 2.7, H), (S / 2, 3.7), (S / 2, 0)], a, b, BLACK)
    for s in (-1, 1): bars(k, s * S / 2, a, b, 0.35, 3); guys(k, s * (S / 2 - 0.4), 5.0, s * 1.6, 3.4)
    k.box('wall', -S / 2 - 1.5, -S / 2 - 0.95, -0.9, -0.4, 0, 0.5, 0xc7ccd1); lathe(k, 'wall', -S / 2 - 1.22, -0.4, [(0.17, 0.08), (0.19, 0.25), (0.17, 0.42)], 9, DARK)      # (its blower)


def gatearch(k):
    """The smaller one over the paddock's way out to the course."""
    S, H, a, b = 7.0, 4.7, 0.48, 0.45
    blown(k, [(-S / 2, 0), (-S / 2, 3.0), (-S / 2 + 1.5, H), (S / 2 - 1.5, H), (S / 2, 3.0), (S / 2, 0)], a, b, BLACK)
    for s in (-1, 1): bars(k, s * S / 2, a, b, 0.3, 3, 0.27, 0.16, 0.2)


# ------------------------------------------------------------------ the start and what stands along the road
def startlight(k):
    """The start's post: a black column on a heavy foot, three ambers and a green in two rows."""
    k.box('wall', -0.34, 0.34, -0.3, 0.3, 0, 0.2, DARK); k.box('wall', -0.13, 0.13, -0.11, 0.11, 0.2, 2.15, BLACK); k.box('wall', -0.16, 0.16, -0.13, 0.13, 2.15, 2.2, YELLOW)
    for s in (-1, 1):
        k.box('wall', s * 0.13, s * 0.35, -0.09, 0.09, 1.0, 2.1, BLACK)
        for i, c in enumerate((0x4fd07a, 0xf0a63a, 0xf0a63a, 0xf0a63a)):
            q = [(s * 0.24 + 0.075 * math.cos(6.2832 * j / 10), 0.095, 1.17 + 0.25 * i + 0.075 * math.sin(6.2832 * j / 10)) for j in range(10)]
            k.poly('slats', [q], c, (0, 1, 0)); k.box('slats', s * 0.24 - 0.09, s * 0.24 + 0.09, 0.09, 0.2, 1.25 + 0.25 * i, 1.262 + 0.25 * i, BLACK)


def cone(k):
    """A tall road cone, two white bands."""
    k.box('wall', -0.21, 0.21, -0.21, 0.21, 0, 0.045, 0xb84f2b)
    for y0, y1, c in ((0.045, 0.25, ORANGE), (0.25, 0.39, WHITE), (0.39, 0.5, ORANGE), (0.5, 0.61, WHITE), (0.61, 0.75, ORANGE)):
        r = lambda y: 0.15 - 0.155 * (y - 0.045) / 0.75
        lathe(k, 'wall', 0, 0, [(r(y0), y0), (r(y1), y1)], 10, c)


def conelow(k):
    k.box('wall', -0.13, 0.13, -0.13, 0.13, 0, 0.03, 0xb84f2b); lathe(k, 'wall', 0, 0, [(0.095, 0.03), (0.02, 0.44), (0.001, 0.45)], 8, 0xe0592f)


def crowdfence(k):
    """One length of the crowd's fence, 2.2 m: a galvanised frame, its bars, two flat feet."""
    h0, h1 = 0.17, 1.08
    tube(k, [(-1.1, 0, h0), (-1.1, 0, h1), (1.1, 0, h1), (1.1, 0, h0), (-1.1, 0, h0)], 0.019, 5, GALV, 'slats')
    for i in range(1, 15): u = -1.1 + 2.2 * i / 15; k.box('slats', u - 0.007, u + 0.007, -0.007, 0.007, h0, h1, GALV)
    for u in (-0.75, 0.75): k.box('wall', u - 0.025, u + 0.025, -0.33, 0.33, 0, 0.035, 0x9ba0a6); k.box('slats', u - 0.02, u + 0.02, -0.02, 0.02, 0.03, h0, GALV)


def leanboard(k):
    """A white board on the grass leaning back on its struts, 2.4 by 1.1 m; nothing on it."""
    t = 0.3
    f = lambda u, y, d: (u, -t * y / 1.3 + d, y)
    k.poly('wall', [[f(-1.2, 0.2, 0), f(1.2, 0.2, 0), f(1.2, 1.3, 0), f(-1.2, 1.3, 0)]], 0xdedfdd, (0, 1, 0.2)); k.poly('wall', [[f(-1.2, 0.2, -0.02), f(1.2, 0.2, -0.02), f(1.2, 1.3, -0.02), f(-1.2, 1.3, -0.02)]], 0xa9abaa, (0, -1, -0.2))
    for u in (-0.95, 0, 0.95): tube(k, [(u, 0.05, 0), (u, -0.3, 1.32)], 0.022, 4, 0x8c7a66, 'slats'); tube(k, [(u, -0.28, 1.2), (u, -0.95, 0)], 0.022, 4, 0x8c7a66, 'slats')


def plasticnet(k):
    """Two metres of orange plastic netting between its rods."""
    for u in (0, 2): k.box('slats', u - 0.013, u + 0.013, -0.013, 0.013, 0, 1.18, STEEL)
    q = [[(2 * i / 4, 0.05 * math.sin(i * 1.9), 0.06 + 0.02 * (i % 2)), (2 * (i + 1) / 4, 0.05 * math.sin((i + 1) * 1.9), 0.06 + 0.02 * ((i + 1) % 2)), (2 * (i + 1) / 4, 0.05 * math.sin((i + 1) * 1.9 + 0.6), 1.08 - 0.05 * ((i + 1) % 2)), (2 * i / 4, 0.05 * math.sin(i * 1.9 + 0.6), 1.08 - 0.05 * (i % 2))] for i in range(4)]
    k.poly('wall', q, 0xd2562f, (0, 1, 0)); k.poly('wall', [[(u, v - 0.012, y) for u, v, y in f] for f in q], 0xc24c28, (0, -1, 0))


def waterblock(k):
    """One of the red and white plastic blocks outside the loop's left bend, filled with water (Martin, 25 Dec 2026, with four pictures:
    "more like a plastic one and a bit smaller"): 0.86 m long, half a metre high, a ridge at the foot, a lip along the top, a dark
    slot for the fork, the filling hole's cap. Its colour is the copy's."""
    prof = [(0.198, 0.0), (0.203, 0.085), (0.176, 0.112), (0.122, 0.415), (0.142, 0.436), (0.142, 0.492), (0.124, 0.512)]
    ends = [(-0.432, 0.024), (-0.4, 0.0), (0.4, 0.0), (0.432, 0.024)]            # (its corners round from above, so a joint is a dark line)
    for s in (-1, 1):
        for (w0, y0), (w1, y1) in zip(prof, prof[1:]):
            verts = [(u, s * (w - d), y) for u, d in ends for w, y in ((w0, y0), (w1, y1))]
            k.parts['wall'].append(('smooth', (verts, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(3)], [((-0.5, 0, 0.5)[i], s * (y1 - y0), w0 - w1) for i in range(3)]), A))
        k.poly('slats', [[(-0.09, s * 0.206, 0.0), (0.09, s * 0.206, 0.0), (0.075, s * 0.206, 0.055), (-0.075, s * 0.206, 0.055)]], 0x35292b, (0, s, 0))
    w, y = prof[-1]
    k.poly('wall', [[(a, -(w - d), y), (a, w - d, y), (b, w - e, y), (b, -(w - e), y)] for (a, d), (b, e) in zip(ends, ends[1:])], A, (0, 0, 1))
    for u, d in (ends[0], ends[-1]): k.poly('wall', [[(u, -(w0 - d), y0), (u, w0 - d, y0), (u, w1 - d, y1), (u, -(w1 - d), y1)] for (w0, y0), (w1, y1) in zip(prof, prof[1:])], A, (u, 0, 0))
    cap = [(0.27 + 0.05 * math.cos(math.pi * i / 3), 0.05 * math.sin(math.pi * i / 3), 0.529) for i in range(6)]
    lathe(k, 'wall', 0.27, 0, [(0.05, 0.51), (0.05, 0.529)], 6, A); k.poly('wall', [cap], A, (0, 0, 1))


def tyreroll(k):
    """The black drum of old tyres bolted together that ends a wall of blocks."""
    prof = []
    for t in range(5): y = t * 0.21; prof += [(0.46, y), (0.52, y + 0.05), (0.525, y + 0.105), (0.52, y + 0.16)]
    lathe(k, 'wall', 0, 0, prof + [(0.46, 1.05)], 14, RUBBER); lathe(k, 'wall', 0, 0, [(0.46, 1.05), (0.27, 1.03), (0.25, 0.8), (0.001, 0.8)], 14, 0x17181a)


def speaker(k):
    """A loudspeaker box on two short legs, on the grass of the hillside."""
    for u in (-0.22, 0.22): k.box('wall', u - 0.025, u + 0.025, -0.03, 0.03, 0, 0.75, DARK)
    k.box('wall', -0.32, 0.32, -0.26, 0.22, 0.75, 1.6, BLACK); k.box('slats', -0.27, 0.27, 0.22, 0.228, 0.8, 1.55, 0x3a3b42)
    for y, r in ((1.0, 0.17), (1.36, 0.1)): k.poly('slats', [[(r * math.cos(6.2832 * i / 12), 0.232, y + r * math.sin(6.2832 * i / 12)) for i in range(12)]], 0x15161a, (0, 1, 0))


def flood(k):
    """A slim lamp post of 9 m, two floodlights on its cross arm."""
    lathe(k, 'wall', 0, 0, [(0.13, -0.3), (0.12, 0.0), (0.11, 0.4), (0.07, 9.0), (0.001, 9.02)], 8, 0x8b9096); k.box('wall', -0.8, 0.8, -0.04, 0.04, 8.75, 8.83, STEEL)
    for s in (-1, 1): k.box('wall', s * 0.42, s * 0.86, -0.02, 0.26, 8.86, 9.16, DARK); k.poly('slats', [[(s * 0.45, 0.265, 8.9), (s * 0.83, 0.265, 8.9), (s * 0.83, 0.235, 9.13), (s * 0.45, 0.235, 9.13)]], 0xf6eed4, (0, 1, -0.2))


def truss(k):
    """The red gantry of lattice by race control: two towers and a beam, 8 m wide, 4.4 m high."""
    def lattice(p, q, r, n):
        ax = 0 if abs(q[0] - p[0]) > 0.1 else 2
        off = [(0, -r, -r), (0, -r, r), (0, r, r), (0, r, -r)] if ax == 0 else [(-r, -r, 0), (-r, r, 0), (r, r, 0), (r, -r, 0)]
        at = lambda f, o: tuple(p[c] + (q[c] - p[c]) * f + o[c] for c in range(3))
        for o in off: tube(k, [at(0, o), at(1, o)], 0.025, 4, RED)
        for i in range(n):
            for j in range(4): tube(k, [at(i / n, off[j]), at((i + 1) / n, off[(j + 1) % 4])], 0.012, 3, RED, 'slats')
    for s in (-1, 1): lattice((s * 4, 0, 0), (s * 4, 0, 4.4), 0.17, 7); k.box('wall', s * 4 - 0.5, s * 4 + 0.5, -0.5, 0.5, 0, 0.08, DARK)
    lattice((-4.17, 0, 4.2), (4.17, 0, 4.2), 0.17, 13)
    for u in (-0.5, 0, 0.5): k.box('wall', u - 0.16, u + 0.16, 0.14, 0.4, 3.7, 4.02, BLACK); k.poly('slats', [[(u + 0.11 * math.cos(6.2832 * i / 10), 0.405, 3.86 + 0.11 * math.sin(6.2832 * i / 10)) for i in range(10)]], 0xc9483c, (0, 1, 0))


# ------------------------------------------------------------------ the teams
# ------------------------------------------------------------------ what drove here
def body(k, prof, w, col, lean):
    """A big vehicle's body: its side's outline (v, y), front end first, drawn across `w`, its sides leaning in by `lean`, (height, how far)
    points. Every face is told which way it looks, and the sides are cut where the lean changes, so windows and stripes laid by the
    same figures (`inset`) lie on them."""
    ys = [y for y, _ in lean]
    pts = []
    for i, (v, y) in enumerate(prof):
        v1, y1 = prof[(i + 1) % len(prof)]; pts.append((v, y))
        cuts = sorted((q for q in ys if min(y, y1) + 1e-6 < q < max(y, y1) - 1e-6), reverse=y > y1)
        pts += [(v + (v1 - v) * (q - y) / (y1 - y), q) for q in cuts]
    n = len(pts); area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)); turn = 1 if area > 0 else -1
    at = lambda s, v, y: (s * (w / 2 - inset(lean, y)), v, y)
    for i in range(n):
        (v, y), (v1, y1) = pts[i], pts[(i + 1) % n]
        k.poly('wall', [[at(-1, v, y), at(-1, v1, y1), at(1, v1, y1), at(1, v, y)]], col, (0, (y1 - y) * turn, (v - v1) * turn))
    # the sides: upright slices from the under edge to the upper one, each cut at the heights where the lean changes
    first = max(range(n), key=lambda i: pts[i][0]); ring = pts[first:] + pts[:first]
    top = [ring[0]]
    for q in ring[1:]:
        if q[0] > top[-1][0] + 1e-6: break
        top.append(q)
    under = [ring[0]] + [q for q in reversed(ring[len(top) - 1:])]
    def height(chain, v0, v1, v):
        for p, q in zip(chain, chain[1:]):
            if q[0] <= v0 + 1e-6 and p[0] >= v1 - 1e-6 and p[0] - q[0] > 1e-6: return p[1] + (q[1] - p[1]) * (p[0] - v) / (p[0] - q[0])
        return None
    vs = sorted({round(q[0], 5) for q in pts})
    for v0, v1 in zip(vs, vs[1:]):
        a0, a1, b0, b1 = height(under, v0, v1, v0), height(under, v0, v1, v1), height(top, v0, v1, v0), height(top, v0, v1, v1)
        if None in (a0, a1, b0, b1): continue
        if a0 > b0: a0, a1, b0, b1 = b0, b1, a0, a1
        rows = [(a0, a1)] + [(q, q) for q in ys if max(a0, a1) + 1e-6 < q < min(b0, b1) - 1e-6] + [(b0, b1)]
        for s in (-1, 1): k.poly('wall', [[at(s, v0, p[0]), at(s, v1, p[1]), at(s, v1, q[1]), at(s, v0, q[0])] for p, q in zip(rows, rows[1:])], col, (s, 0, 0))


def inset(lean, y):
    if y <= lean[0][0]: return lean[0][1]
    for (y0, a), (y1, b) in zip(lean, lean[1:]):
        if y <= y1: return a + (b - a) * (y - y0) / (y1 - y0)
    return lean[-1][1]


def coach(k):
    """A team's coach, 12 m: its paint the copy's colour, a sweep of the second one along it, its luggage flaps up on the right."""
    w = 2.5
    prof = [(5.9, 0.42), (6.02, 0.8), (6.0, 1.4), (5.55, 3.1), (5.2, 3.5), (-5.8, 3.56), (-6.0, 3.3), (-6.05, 0.9), (-5.95, 0.42)]
    lean = [(0.42, 0.03), (0.6, 0), (1.5, 0), (3.1, 0.1), (3.56, 0.26)]; body(k, prof, w, A, lean)
    for s in (-1, 1):
        x = s * (w / 2 + 0.006); e = lambda y: x - s * inset(lean, y)
        pane(k, [(e(1.72), 5.35, 1.72), (e(2.95), 4.95, 2.95), (e(2.95), -5.6, 2.95), (e(1.72), -5.6, 1.72)], (s, 0, 0))
        for v in (3.3, 1.6, -0.1, -1.8, -3.5): k.box('slats', e(2.3) - 0.02, e(2.3) + 0.02, v - 0.05, v + 0.05, 1.72, 2.95, 0x15171b)
        # (the sweep of the second colour: from the front wheel up over the back)
        k.poly('slats', [[(x, 4.6, 0.62), (x, 1.2, 0.62), (x, -2.4, 1.66), (x, 0.8, 1.66)]], B2, (s, 0, 0)); k.poly('slats', [[(x, -0.2, 0.62), (x, -1.2, 0.62), (x, -4.8, 1.66), (x, -3.7, 1.66)]], B2, (s, 0, 0))
        k.box('slats', s * (w / 2 - 0.02), s * (w / 2 + 0.012), -5.8, 5.7, 0.42, 0.52, DARK)
        k.box('wall', s * (w / 2 + 0.05), s * (w / 2 + 0.24), 5.75, 6.1, 2.4, 2.95, DARK)
        for v in (3.9, -2.9, -4.2):
            n = 10; k.poly('slats', [[(s * (w / 2 + 0.008), v + 0.56 * math.cos(math.pi * i / n), 0.46 + 0.56 * math.sin(math.pi * i / n)) for i in range(n + 1)]], 0x141518, (s, 0, 0)); wheel(k, s * (w / 2 + 0.02), v, 0.48, 0.28, 0xc4c8cc)
    pane(k, [(-1.1, 6.03, 1.45), (1.1, 6.03, 1.45), (1.0, 5.59, 3.05), (-1.0, 5.59, 3.05)], (0, 1, 0.3)); pane(k, [(-0.95, -6.04, 2.1), (0.95, -6.04, 2.1), (0.9, -6.02, 3.1), (-0.9, -6.02, 3.1)], (0, -1, 0))
    for v in (2.2, 0.4, -1.2):
        k.box('slats', w / 2, w / 2 + 0.014, v - 0.72, v + 0.72, 0.6, 1.45, 0x1b1c20)
        k.poly('wall', [[(w / 2, v - 0.72, 1.5), (w / 2, v + 0.72, 1.5), (w / 2 + 0.85, v + 0.72, 1.86), (w / 2 + 0.85, v - 0.72, 1.86)]], A, (0, 0, 1)); k.poly('wall', [[(w / 2, v - 0.72, 1.485), (w / 2, v + 0.72, 1.485), (w / 2 + 0.85, v + 0.72, 1.845), (w / 2 + 0.85, v - 0.72, 1.845)]], 0x4a4c52, (0, 0, -1))
    lights(k, w, 6.0, -6.05, 0.85, 1.05); k.box('wall', -0.9, 0.9, -4.8, -3.0, 3.5, 3.74, 0xd0d3d6)


def semitrailer(k):
    """A white box trailer of 12 m standing on its legs, its long side open to the awning beside it."""
    w = 2.5
    body(k, [(6.0, 1.05), (6.0, 3.85), (-6.0, 3.85), (-6.0, 1.05)], w, A, [(1.05, 0)])
    k.box('wall', -1.0, 1.0, -5.9, 5.9, 0.85, 1.05, DARK)
    for s in (-1, 1):
        for v in (-2.6, -3.75, -4.9): wheel(k, s * (w / 2 - 0.04), v, 0.46, 0.3)
        k.box('wall', s * 0.8, s * 1.0, 3.3, 3.5, 0, 0.9, STEEL); k.box('slats', s * (w / 2), s * (w / 2 + 0.012), -5.9, 5.9, 1.06, 1.2, B2)
        k.box('slats', s * (w / 2 - 0.03), s * (w / 2 + 0.02), -2.2, 3.0, 0.45, 0.9, 0x8f9499)
    k.box('slats', w / 2, w / 2 + 0.013, 1.0, 1.9, 1.15, 3.1, 0x23252a)
    for i in range(4): k.box('wall', w / 2 + 0.05 + 0.26 * (3 - i), w / 2 + 0.31 + 0.26 * (3 - i), 1.0, 1.9, 0.0, 0.25 * (i + 1), 0x7d8287)
    k.box('slats', -0.012, 0.012, -6.03, -6.0, 1.1, 3.8, DARK)


def awning(k):
    """A team's flat awning, 9 by 4.6 m, from a coach's side (at -v) to its poles, with a hanging edge and one wall."""
    L, D, h0, h1 = 9.0, 4.6, 3.05, 2.6
    n = 8; V, F, O = [], [], []
    for j in range(5):
        f = j / 4
        for i in range(n + 1): V.append((-L / 2 + L * i / n, -D / 2 + D * f, h0 + (h1 - h0) * f - 0.07 * math.sin(math.pi * f) * (0.6 + 0.4 * abs(math.cos(math.pi * i / 2)))))
    for j in range(4):
        for i in range(n): q = j * (n + 1) + i; F.append((q, q + 1, q + n + 2, q + n + 1)); O.append((0, 0.1, 1))
    k.parts['wall'].append(('smooth', (V, F, O), A)); k.parts['wall'].append(('smooth', ([(u, v, y - 0.02) for u, v, y in V], F, [(0, 0, -1)] * len(F)), A))
    k.box('wall', -L / 2, L / 2, D / 2 - 0.012, D / 2 + 0.012, h1 - 0.42, h1, B2)
    for s in (-1, 1): k.poly('wall', [[(s * L / 2, -D / 2, h0 - 0.4), (s * L / 2, D / 2, h1 - 0.4), (s * L / 2, D / 2, h1), (s * L / 2, -D / 2, h0)]], B2, (s, 0, 0)); k.poly('wall', [[(s * (L / 2 - 0.02), -D / 2, h0 - 0.4), (s * (L / 2 - 0.02), D / 2, h1 - 0.4), (s * (L / 2 - 0.02), D / 2, h1), (s * (L / 2 - 0.02), -D / 2, h0)]], B2, (-s, 0, 0))
    for u in (-L / 2 + 0.06, -1.5, 1.5, L / 2 - 0.06): k.box('wall', u - 0.025, u + 0.025, D / 2 - 0.07, D / 2 - 0.02, 0, h1, STEEL); k.box('wall', u - 0.12, u + 0.12, D / 2 - 0.18, D / 2 + 0.08, 0, 0.1, DARK)


def tiles(k):
    """A team's floor of plastic tiles, 6 by 5 m, two colours in checks, a sloped edge."""
    for i in range(12):
        for j in range(10):
            u, v = -3 + 0.5 * i, -2.5 + 0.5 * j; second = (i + j) % 2 and (i // 3 + j // 3) % 2
            k.poly('wall', [[(u, v, 0.022), (u + 0.5, v, 0.022), (u + 0.5, v + 0.5, 0.022), (u, v + 0.5, 0.022)]], B2 if second else A, (0, 0, 1))
    for a, b, c in (((-3, -2.5), (3, -2.5), (0, -1)), ((3, -2.5), (3, 2.5), (1, 0)), ((3, 2.5), (-3, 2.5), (0, 1)), ((-3, 2.5), (-3, -2.5), (-1, 0))):
        k.poly('wall', [[(*a, 0.022), (*b, 0.022), (b[0] + 0.06 * c[0], b[1] + 0.06 * c[1], 0), (a[0] + 0.06 * c[0], a[1] + 0.06 * c[1], 0)]], B2, (*c, 1))


# ------------------------------------------------------------------ recovery
def recovery(k):
    """A flatbed recovery truck, 7.4 m, orange, its beacons on the cab."""
    w, lean = 2.2, [(0.5, 0.02), (1.5, 0.02), (2.35, 0.09), (2.5, 0.2)]
    body(k, [(3.6, 0.45), (3.66, 1.0), (3.45, 1.55), (3.0, 2.35), (2.75, 2.5), (1.85, 2.5), (1.75, 2.3), (1.75, 0.5)], w, A, lean)
    pane(k, [(-0.94, 3.49, 1.52), (0.94, 3.49, 1.52), (0.84, 3.06, 2.3), (-0.84, 3.06, 2.3)], (0, 1, 0.5))
    for s in (-1, 1):
        x = s * (w / 2 - 0.006); pane(k, [(x, 3.25, 1.5), (x - s * 0.058, 2.92, 2.2), (x - s * 0.058, 2.0, 2.2), (x, 2.0, 1.5)], (s, 0, 0))
        k.box('wall', s * (w / 2 + 0.03), s * (w / 2 + 0.2), 3.3, 3.45, 1.5, 2.0, DARK); k.box('wall', s * 1.06, s * 1.14, -3.8, 1.6, 0.98, 1.16, A)
        for v in (2.7, -1.6): wheel(k, s * (w / 2), v, 0.4, 0.26)
        k.box('slats', s * 0.75, s * 1.0, -3.86, -3.82, 0.72, 0.86, 0xa8362f); k.box('slats', s * 0.65, s * 0.95, 3.64, 3.68, 0.82, 1.0, 0xf1ecd8); k.box('slats', s * 1.0, s * 1.1, -1.0, 1.2, 0.5, 0.92, 0x7d8287)
    k.box('wall', -1.06, 1.06, -3.8, 1.6, 0.92, 1.02, 0x83888e); k.box('wall', -0.45, 0.45, -3.6, 1.7, 0.6, 0.9, DARK); k.box('wall', -1.0, 1.0, 1.5, 1.6, 1.02, 1.75, A)
    k.box('wall', -0.75, 0.75, 2.2, 2.45, 2.5, 2.6, DARK)
    for s in (-1, 1): lathe(k, 'wall', s * 0.6, 2.32, [(0.11, 2.6), (0.11, 2.74), (0.05, 2.78), (0.001, 2.78)], 8, 0xf0a63a)
    k.box('slats', -0.8, 0.8, 3.655, 3.7, 0.6, 0.74, DARK); k.box('wall', -1.04, 1.04, 3.5, 3.74, 0.38, 0.56, DARK)


def loader(k):
    """A yellow wheel loader, its bucket down."""
    k.box('wall', -0.75, 0.75, -2.5, -0.7, 0.75, 1.75, YELLOW); k.box('wall', -0.6, 0.6, -0.7, 0.9, 0.7, 1.15, YELLOW); k.box('wall', -0.7, 0.7, -2.62, -2.5, 0.6, 1.5, DARK)
    k.box('wall', -0.62, 0.62, -1.0, 0.25, 1.75, 2.95, 0x2a3038); k.box('wall', -0.7, 0.7, -1.1, 0.35, 2.95, 3.05, YELLOW)
    for s in (-1, 1):
        for v in (0.75, -1.65): wheel(k, s * 1.12, v, 0.66, 0.46, YELLOW)
        tube(k, [(s * 0.42, 0.3, 1.35), (s * 0.42, 1.3, 1.1), (s * 0.42, 2.1, 0.45)], 0.09, 5, YELLOW)
        k.box('slats', s * 0.62, s * 0.635, -0.85, 0.12, 1.9, 2.85, GLASS)
    k.box('slats', -0.52, 0.52, 0.25, 0.262, 1.85, 2.85, GLASS)
    b = [(2.05, 0.75), (2.0, 0.1), (2.75, 0.04), (2.8, 0.09), (2.15, 0.2), (2.18, 0.8)]; side(k, b, 2.3, 0x7f848a)
    lathe(k, 'wall', 0.4, -0.4, [(0.09, 3.05), (0.09, 3.2), (0.001, 3.22)], 8, 0xf0a63a); lathe(k, 'wall', -0.4, -1.9, [(0.05, 1.75), (0.05, 2.35)], 6, DARK)


def picker(k):
    """A white van chassis with its lift arm up, the basket for the cameras empty over the wall."""
    w, lean = 2.0, [(0.5, 0.02), (1.2, 0.02), (2.0, 0.1), (2.12, 0.18)]
    body(k, [(2.9, 0.45), (2.95, 0.9), (2.55, 1.2), (1.95, 2.0), (1.6, 2.12), (0.9, 2.12), (0.85, 0.5)], w, WHITE, lean)
    pane(k, [(-0.84, 2.56, 1.24), (0.84, 2.56, 1.24), (0.74, 2.0, 1.96), (-0.74, 2.0, 1.96)], (0, 1, 1))
    for s in (-1, 1):
        x = s * (w / 2 - 0.006); pane(k, [(x, 2.35, 1.22), (x - s * 0.07, 1.9, 1.9), (x - s * 0.07, 1.1, 1.9), (x, 1.1, 1.22)], (s, 0, 0))
        for v in (2.05, -1.5): wheel(k, s * w / 2, v, 0.35, 0.24)
        k.box('wall', s * 1.0, s * 1.45, -2.2, -2.05, 0.35, 0.45, STEEL); k.box('wall', s * 1.36, s * 1.44, -2.17, -2.08, 0.02, 0.4, STEEL); k.box('wall', s * 1.25, s * 1.55, -2.27, -1.98, 0, 0.03, DARK)
    k.box('wall', -0.95, 0.95, -2.6, 0.8, 0.7, 0.9, 0xc9cdd1); lathe(k, 'wall', 0, -1.2, [(0.4, 0.9), (0.36, 1.4), (0.3, 1.55), (0.001, 1.55)], 10, 0x8d9298)
    tube(k, [(0, -1.2, 1.5), (0, -2.1, 5.2)], 0.15, 6, WHITE); tube(k, [(0, -2.1, 5.2), (0, 2.9, 9.0)], 0.12, 6, WHITE); tube(k, [(0, -1.9, 5.0), (0, 0.6, 7.1)], 0.05, 5, STEEL)
    k.box('wall', -0.55, 0.55, 2.9, 3.6, 8.6, 8.66, DARK)
    for y in (9.15, 9.65): tube(k, [(-0.55, 2.9, y), (0.55, 2.9, y), (0.55, 3.6, y), (-0.55, 3.6, y), (-0.55, 2.9, y)], 0.02, 4, YELLOW, 'slats')
    for u in (-0.55, 0.55):
        for v in (2.9, 3.6): k.box('slats', u - 0.02, u + 0.02, v - 0.02, v + 0.02, 8.6, 9.65, YELLOW)


# ------------------------------------------------------------------ the stands and the stalls
def block(k):
    """A concrete block, 2 by 0.6 by 0.7 m, its edges worn round, two lifting hooks."""
    k.box('wall', -0.99, 0.99, -0.3, 0.3, 0, 0.62, 0xa9a69e); k.poly('wall', [[(-0.99, s * 0.3, 0.62), (0.99, s * 0.3, 0.62), (0.94, s * 0.24, 0.69), (-0.94, s * 0.24, 0.69)] for s in (1,)], 0xb3b0a8, (0, 1, 1)); k.poly('wall', [[(-0.99, -0.3, 0.62), (0.99, -0.3, 0.62), (0.94, -0.24, 0.69), (-0.94, -0.24, 0.69)]], 0xb3b0a8, (0, -1, 1))
    k.poly('wall', [[(-0.94, -0.24, 0.69), (0.94, -0.24, 0.69), (0.94, 0.24, 0.69), (-0.94, 0.24, 0.69)]], 0xb9b6ad, (0, 0, 1))
    for u in (-0.5, 0.5): tube(k, [(u - 0.06, 0, 0.68), (u - 0.04, 0, 0.75), (u + 0.04, 0, 0.75), (u + 0.06, 0, 0.68)], 0.012, 4, 0x7d6a58, 'slats')
    for v in (-0.31, 0.31): k.box('slats', -0.7, 0.7, min(v, v * 0.99), max(v, v * 0.99), 0.28, 0.31, 0x8b8880)


def tier(k):
    """Three metres of a scaffold stand: four rows of seats' planks on steel, a rail behind and before."""
    for i in range(4):
        y, v = 0.5 + 0.42 * i, 1.35 - 0.8 * i
        k.box('wall', 0, 3, v - 0.42, v + 0.36, y - 0.05, y, 0x7d8288); k.box('wall', 0, 3, v - 0.4, v - 0.12, y + 0.38, y + 0.42, 0x9c8a74)
        for u in (0.04, 2.96): k.box('slats', u - 0.024, u + 0.024, v - 0.28, v - 0.23, y, y + 0.38, STEEL)
    for u in (0.03, 1.5, 2.97):
        for i in range(4): y, v = 0.5 + 0.42 * i, 1.7 - 0.8 * i; k.box('wall', u - 0.025, u + 0.025, v - 0.025, v + 0.025, -0.9, y, STEEL)
        k.box('wall', u - 0.025, u + 0.025, -1.5, -1.45, -0.9, 2.85, STEEL); tube(k, [(u, 1.7, 0.1), (u, -1.47, 1.7)], 0.02, 4, STEEL, 'slats'); tube(k, [(u, 1.7, 0.45), (u, -1.47, -0.6)], 0.02, 4, STEEL, 'slats')
        k.box('slats', u - 0.022, u + 0.022, 1.72, 1.764, 0.4, 1.5, STEEL)
    for y in (2.3, 2.83): tube(k, [(0, -1.47, y), (3, -1.47, y)], 0.022, 4, STEEL, 'slats')
    for y in (0.95, 1.5): tube(k, [(0, 1.74, y), (3, 1.74, y)], 0.022, 4, STEEL, 'slats')
    tube(k, [(0.03, -1.47, -0.4), (2.97, -1.47, 1.7)], 0.02, 4, STEEL, 'slats')


def marquee(k):
    """A striped marquee, 6 by 4 m, a pitched roof and three walls, its front open."""
    L, D, h, H, n = 6.0, 4.0, 2.2, 3.35, 12
    for i in range(n):
        u0, u1, c = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n, A if i % 2 else 0xe9e7e1
        for s in (-1, 1):
            R = [[(u0, s * (D / 2 + 0.15) * (1 - f / 3), h + (H - h) * f / 3 - 0.06 * math.sin(math.pi * f / 3)), (u1, s * (D / 2 + 0.15) * (1 - f / 3), h + (H - h) * f / 3 - 0.06 * math.sin(math.pi * f / 3)),
                  (u1, s * (D / 2 + 0.15) * (1 - (f + 1) / 3), h + (H - h) * (f + 1) / 3 - 0.06 * math.sin(math.pi * (f + 1) / 3)), (u0, s * (D / 2 + 0.15) * (1 - (f + 1) / 3), h + (H - h) * (f + 1) / 3 - 0.06 * math.sin(math.pi * (f + 1) / 3))] for f in range(3)]
            k.poly('wall', R, c, (0, s, 1.5)); k.poly('wall', [[(a, b, y - 0.02) for a, b, y in q] for q in R], c, (0, -s, -1.5))
            k.poly('wall', [[(u0, s * (D / 2 + 0.15), h), (u1, s * (D / 2 + 0.15), h), (u1, s * (D / 2 + 0.15), h - 0.25), ((u0 + u1) / 2, s * (D / 2 + 0.15), h - 0.33), (u0, s * (D / 2 + 0.15), h - 0.25)]], c, (0, s, 0))
        k.poly('wall', [[(u0, -D / 2, 0.02), (u1, -D / 2, 0.02), (u1, -D / 2, h), (u0, -D / 2, h)]], c, (0, -1, 0)); k.poly('wall', [[(u0, -D / 2 + 0.02, 0.02), (u1, -D / 2 + 0.02, 0.02), (u1, -D / 2 + 0.02, h), (u0, -D / 2 + 0.02, h)]], c, (0, 1, 0))
    for s in (-1, 1):
        for t in (0, 0.02): k.poly('wall', [[(s * (L / 2 - t), -D / 2, 0.02), (s * (L / 2 - t), D / 2, 0.02), (s * (L / 2 - t), D / 2, h), (s * (L / 2 - t), 0, H), (s * (L / 2 - t), -D / 2, h)]], A, (s if t == 0 else -s, 0, 0))
        k.box('wall', s * (L / 2) - 0.03, s * (L / 2) + 0.03, D / 2 - 0.03, D / 2 + 0.03, 0, h, STEEL)
    k.box('wall', -2.4, 2.4, 0.9, 1.45, 0.72, 0.77, 0xcfcac0); k.poly('wall', [[(-2.4, 1.452, 0.05), (2.4, 1.452, 0.05), (2.4, 1.452, 0.74), (-2.4, 1.452, 0.74)]], 0xe4e1d8, (0, 1, 0))


def barbox(k):
    """A black box bar, 4.2 by 2.4 m: its hatch up, a yellow ring on its broad side, a lit counter."""
    w, d = 4.2, 2.4
    k.box('wall', -w / 2, w / 2, -d / 2, d / 2, 0.12, 1.05, BLACK); k.box('wall', -w / 2, w / 2, -d / 2, d / 2, 2.35, 2.6, BLACK); k.box('wall', -w / 2, w / 2, -d / 2, -d / 2 + 0.06, 1.05, 2.35, BLACK)
    for s in (-1, 1): k.box('wall', s * (w / 2 - 0.3), s * w / 2, -d / 2, d / 2, 1.05, 2.35, BLACK); k.box('slats', s * (w / 2 - 0.04), s * (w / 2 + 0.01), d / 2 - 0.04, d / 2 + 0.012, 0.12, 2.6, YELLOW)
    k.box('slats', -w / 2 - 0.01, w / 2 + 0.01, d / 2, d / 2 + 0.014, 2.52, 2.6, YELLOW); k.box('wall', -w / 2 + 0.3, w / 2 - 0.3, d / 2, d / 2 + 0.36, 1.03, 1.08, 0x8d7d6c)
    k.poly('wall', [[(-1.78, d / 2, 2.35), (1.78, d / 2, 2.35), (1.78, d / 2 + 1.1, 2.62), (-1.78, d / 2 + 1.1, 2.62)]], BLACK, (0, 0, 1)); k.poly('wall', [[(-1.78, d / 2, 2.33), (1.78, d / 2, 2.33), (1.78, d / 2 + 1.1, 2.6), (-1.78, d / 2 + 1.1, 2.6)]], 0xe8e2d2, (0, 0, -1))
    k.box('slats', -1.7, 1.7, -d / 2 + 0.06, -d / 2 + 0.075, 1.35, 2.25, 0xffe3ae); k.box('slats', -1.5, 1.5, -0.2, 0.3, 2.3, 2.33, 0xfff1cf)
    for u in (-1.0, 0.2): k.box('wall', u, u + 0.8, -d / 2 + 0.08, -d / 2 + 0.55, 1.05, 1.45, STEEL)
    n = 20; ring = lambda r: [(r * math.cos(6.2832 * i / n), r * math.sin(6.2832 * i / n)) for i in range(n)]; a, b = ring(0.62), ring(0.5)
    k.poly('slats', [[(a[i][0], -d / 2 - 0.012, 1.4 + a[i][1]), (a[(i + 1) % n][0], -d / 2 - 0.012, 1.4 + a[(i + 1) % n][1]), (b[(i + 1) % n][0], -d / 2 - 0.012, 1.4 + b[(i + 1) % n][1]), (b[i][0], -d / 2 - 0.012, 1.4 + b[i][1])] for i in range(n) if i % 5], YELLOW, (0, -1, 0))


def parasol(k):
    """A bar's parasol over a standing table."""
    lathe(k, 'wall', 0, 0, [(0.3, 0), (0.3, 0.08), (0.03, 0.1), (0.025, 2.5)], 8, STEEL); n = 8; P = lambda i, r, y: (r * math.cos(6.2832 * i / n), r * math.sin(6.2832 * i / n), y)
    k.poly('wall', [[P(i, 1.4, 2.12), P(i + 1, 1.4, 2.12), (0, 0, 2.62)] for i in range(n)], A, (0, 0, 1)); k.poly('wall', [[P(i, 1.39, 2.11), P(i + 1, 1.39, 2.11), (0, 0, 2.6)] for i in range(n)], A, (0, 0, -1))
    lathe(k, 'wall', 0, 0, [(0.4, 1.06), (0.4, 1.1), (0.001, 1.1)], 12, 0xcfcac0)


def screen(k):
    """The big screen on its trailer, 4.6 by 2.7 m, its face to +v (the picture on it is the game's)."""
    k.box('wall', -1.1, 1.1, -2.6, 1.0, 0.55, 0.75, DARK); k.box('wall', -1.0, 1.0, -2.4, -0.6, 0.75, 2.3, WHITE)
    for s in (-1, 1): wheel(k, s * 1.15, -0.7, 0.34, 0.22); k.box('wall', s * 1.1, s * 1.9, 0.75, 0.9, 0.5, 0.62, STEEL); k.box('wall', s * 1.8, s * 1.9, 0.76, 0.88, 0.02, 0.55, STEEL); k.box('wall', s * 0.5, s * 0.66, 0.1, 0.26, 0.75, 3.0, STEEL)
    k.box('wall', -2.42, 2.42, 0.3, 0.62, 2.6, 5.46, BLACK); k.box('wall', -2.46, 2.46, 0.28, 0.66, 5.46, 5.52, DARK)
    for s in (-1, 1): k.box('wall', s * 2.5, s * 2.95, 0.36, 0.72, 3.9, 5.4, BLACK)


UNITS = [arch, gatearch, startlight, cone, conelow, crowdfence, leanboard, plasticnet, tyreroll, speaker, flood, truss, coach, semitrailer, awning, tiles,
         recovery, loader, picker, block, tier, marquee, barbox, parasol, screen, waterblock]

if __name__ == '__main__': main(UNITS, 'driftday', 26.0)
