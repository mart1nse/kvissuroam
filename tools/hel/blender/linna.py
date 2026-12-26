"""What Linnanmäki's recipes share (linnanmaki.py the coasters and towers, linnagate.py, linnayard.py, linnasouth.py, linnaeast.py the rest of the park, a part
each, so that what is behind the car or far off is left out by the piece): striped tents, rows of bulbs, rounding boards, dots, little horses and cars.

Everything is drawn in a `Turn` (hel.py): u along, v to its right, y the map's height. Its colours are painted tin's, stronger than a town's (`hold`)."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hel import Kit, M, Site, Turn, dim, mixed  # noqa: E402,F401
from parts import hold, soft  # noqa: E402
from shapes import flat, skin  # noqa: E402,F401

hold(0.42)                                                             # (a funfair's paint: less of the town's pastel pass)
TAU = 2 * math.pi
PLAN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'linnanmaki-plan.json')))          # (outlines off OpenStreetMap, ODbL)
FONT = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'; SCRIPT = '/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf'; SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
WHITE, CREAM, RED, YELLOW, BLUE, GREEN, TEAL, PINK, VIOLET, ORANGE = 0xf2f0ea, 0xf0e4c6, 0xc23a34, 0xf0c22e, 0x2f6fb2, 0x4f9a48, 0x2f9c9c, 0xe26f9c, 0x7a5cae, 0xe77f2c
GOLD, BLACK, IRON, GREY, WOOD, BULB, WARM = 0xe0ae3a, 0x26252b, 0x4a4c55, 0xa7a8ab, 0x8a6a4e, 0xffe9b8, 0xffd48a
RAINBOW = (0xd23c3c, 0xee8a2e, 0xf2cc38, 0x55a84c, 0x3a86c8, 0x7a5cb4, 0xd65a9a)
G = M.ground


class Zone:
    """A part of the park: its site, its two kits (`k` seen from everywhere, `f` from near) and frames set down by the map's own x, z."""

    def __init__(self, name, at, y0=40.0): self.S = Site(name, at, y0); self.k, self.f = Kit(y0), Kit(y0); self.o = at; self.posts = []
    def at(self, x, z, deg=0.0): return self.S.turn(self.k, (x, z), deg, self.f)
    def face_to(self, x, z, tx, tz): return self.at(x, z, math.degrees(math.atan2(-(tx - x), tz - z)))          # (a frame whose +v looks at that spot: signs read from there)
    def post(self, x, z, r, h): self.S.post(x, z, r, G(x, z) + h)

    def save(self, reach=(2.2, 0.7), rays=(12, 8), dark=(0.62, 0.45)):
        self.k.shade(reach[0], rays[0], dark[0]); self.f.shade(reach[1], rays[1], dark[1]); self.S.save({'main': self.k, 'fine': self.f})


def low(t, r=0.0, n=8, high=False):
    """The lowest (or highest) ground round a frame's middle, r metres out."""
    p = [t.P(0, 0)] + [t.P(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n)) for i in range(n)] if r else [t.P(0, 0)]
    y = [G(OF[0] + a, OF[1] + b) for a, b in p]; return max(y) if high else min(y)


OF = [0.0, 0.0]                                                        # (the zone's own spot: set by `zone`)


HERE = []                                                              # (the zone being made: what the furniture below is set down in)


def zone(name, at, y0=40.0): OF[:] = at; HERE[:] = [Zone(name, at, y0)]; return HERE[0]
def gy(t, u=0.0, v=0.0): a, b = t.P(u, v); return G(OF[0] + a, OF[1] + b)


# ---------------------------------------------------------------- round things
ON = lambda u, v, r, a, y: (u + r * math.cos(a), v + r * math.sin(a), y)


def hoop(t, part, u, v, r0, y0, r1, y1, n, cols, a0=0.0, lit=False, inside=False, span=TAU):
    """A ring of flat panels between two circles, each its own colour of `cols` in turn."""
    cols = cols if isinstance(cols, (list, tuple)) else (cols,); l = math.hypot(r1 - r0, y1 - y0) or 1; nr, ny = (y1 - y0) / l, (r0 - r1) / l; g = -1 if inside else 1
    if nr == 0 and ny < 0 and not inside: ny = 1.0
    for i in range(n):
        a, b = a0 + span * i / n, a0 + span * (i + 1) / n; m = (a + b) / 2; c = cols[i % len(cols)]
        if c is None: continue
        p = [ON(u, v, r0, a, y0), ON(u, v, r0, b, y0), ON(u, v, r1, b, y1), ON(u, v, r1, a, y1)]
        if r1 < 1e-3: p = p[:3]
        elif r0 < 1e-3: p = [p[0], p[2], p[3]]
        t.face(part, p, c, (nr * math.cos(m) * g, nr * math.sin(m) * g, ny * g), lit)


def barrel(t, part, u, v, r, y0, y1, col, n=60, rows=(), foot=0.8):
    """A round wall in courses: its stones run on from facet to facet, its foot darker."""
    from parts import Face, normal_of
    Y = [y0, *rows, y1]; k = t.k; cs = [tuple(dim(col, foot + (1 - foot) * min(1, i / 1.0)) for i in (j, j + 1)) for j in range(len(Y) - 1)]
    for j in range(len(Y) - 1):
        for i in range(n):
            a, b = TAU * i / n, TAU * (i + 1) / n; q = [(a, Y[j], 0), (b, Y[j], 0), (b, Y[j + 1], 1), (a, Y[j + 1], 1)]
            P = [(*t.P(u + r * math.cos(w), v + r * math.sin(w)), y) for w, y, _ in q]; N = [t.D((math.cos(w), math.sin(w), 0)) for w, _, _ in q]; U = [(-w * r, y) for w, y, _ in q]; C = [soft(cs[j][e]) for _, _, e in q]
            p = [(x[0], x[2] - k.y0, x[1]) for x in P]; m = [(x[0], x[2], x[1]) for x in N]; nn = normal_of(p)
            if sum(x * y for x, y in zip(nn, m[0])) < 0: p.reverse(); m.reverse(); U.reverse(); C.reverse(); nn = tuple(-x for x in nn)
            k.f.append(Face(part, p, C, nn, m, uv=U))


def tent(t, u, v, r, y0, y1, cols, n=16, drop=0.0, val=None, part='paint', hollow=0.0, tip=0.05, under=None, scallop=False):
    """A striped tent roof: its cloth drawn in by `hollow` half way up, a valance `drop` deep in its own colours, its underside."""
    f = 0.45; h = y1 - y0
    if hollow: hoop(t, part, u, v, r, y0, r * (1 - f), y0 + h * (f - hollow), n, cols); hoop(t, part, u, v, r * (1 - f), y0 + h * (f - hollow), tip, y1, n, cols)
    else: hoop(t, part, u, v, r, y0, tip, y1, n, cols)
    if drop:
        val = val or cols; val = val if isinstance(val, (list, tuple)) else (val,)
        for i in range(n):
            a, b = TAU * i / n, TAU * (i + 1) / n; m = (a + b) / 2; c = val[i % len(val)]; o = (math.cos(m), math.sin(m), 0)
            if scallop:
                q = [ON(u, v, r, a, y0), ON(u, v, r, b, y0), ON(u, v, r, b, y0 - drop * 0.55), ON(u, v, r * 1.0, m, y0 - drop), ON(u, v, r, a, y0 - drop * 0.55)]
                t.face(part, [q[0], q[1], q[2], q[4]], c, o); t.face(part, [q[4], q[2], q[3]], c, o)
            else: t.face(part, [ON(u, v, r, a, y0), ON(u, v, r, b, y0), ON(u, v, r, b, y0 - drop), ON(u, v, r, a, y0 - drop)], c, o)
    if under is not None: ceiling(t, [ON(u, v, r, TAU * i / n, y0 - 0.02) for i in range(n)], (u, v, y0 + h * 0.3), under)


def ceiling(t, P, c, col, edge=0.42, mid=0.86):
    """The underside of a roof with its lamps on, drawn as lit (nothing in the scene lights a face that looks down): brightest at c, the outline P dim."""
    for a, b in zip(P, P[1:] + P[:1]): t.face('lamp', [a, b, c], lambda u, v, y, q=t.P(c[0], c[1]): dim(mixed(col, 0xffb96a, 0.35), mid if math.dist((u, v), q) < 0.05 else edge), (0, 0, -1), True)


def posy(t, c, r, cols, n=9, leaf=0x4a7a40):
    """A clump of leaves spraying out of its middle, the flowers standing over them."""
    blob(t, 'paint', c, (r * 0.78, r * 0.78, r * 0.4), dim(leaf, 0.5), 6, 2, -0.5)
    for i in range(18):
        a = 2.4 * i; h = 0.1 + 0.8 * ((i * 0.382) % 1); q = math.sqrt(1 - h * h * 0.7); d = (q * math.cos(a), q * math.sin(a), h); P = lambda k, w, y: (c[0] + d[0] * r * k - math.sin(a) * r * w, c[1] + d[1] * r * k + math.cos(a) * r * w, c[2] + r * y)
        t.face('paint', [P(0.3, 0, h * 0.3), P(0.75, -0.17, h * 0.75 + 0.06), P(1.15, 0, h * 0.85 - 0.04), P(0.75, 0.17, h * 0.75 + 0.06)], dim(leaf, (0.8, 1.15, 0.95)[i % 3]), (d[0] * 0.5, d[1] * 0.5, 1))
    for i in range(2 * n): a = 2.4 * i + 1; h = 0.2 + 0.8 * ((i * 0.618) % 1); q = math.sqrt(1 - h * h * 0.8); d = (q * math.cos(a), q * math.sin(a), h); disc(t, 'paint', tuple(c[j] + d[j] * r * (0.98 if j < 2 else 0.95 + 0.1 * (i % 3)) for j in range(3)), (d[0], d[1], d[2] + 0.4), r * (0.13 + 0.04 * (i % 2)), cols[i % len(cols)], 5, a0=i)


def disc(t, part, c, n, r, col, m=8, lit=False, a0=0.0, star=0.0):
    """A flat round (or a star, its inner points at `star` of r) at c, looking along n."""
    l = math.sqrt(sum(q * q for q in n)); n = tuple(q / l for q in n); h = (-n[1], n[0], 0.0) if abs(n[2]) < 0.95 else (1.0, 0.0, 0.0); q = math.sqrt(sum(x * x for x in h)); h = tuple(x / q for x in h)
    w = (n[1] * h[2] - n[2] * h[1], n[2] * h[0] - n[0] * h[2], n[0] * h[1] - n[1] * h[0]); w = w if w[2] >= 0 else tuple(-x for x in w)
    P = lambda a, r: tuple(c[j] + (h[j] * math.cos(a) + w[j] * math.sin(a)) * r for j in range(3))
    if star:
        for i in range(m): a = a0 + math.pi / 2 + TAU * i / m; d = math.pi / m; t.face(part, [c, P(a - d, r * star), P(a, r), P(a + d, r * star)], col, n, lit)
    else: t.face(part, [P(a0 + TAU * i / m, r) for i in range(m)], col, n, lit)


def dots(t, u, v, r, y, k, col, size=0.12, n=12, a0=0.0, m=6, lit=False, part='paint'):
    """Round dots on a drum of radius r, k rows given by their heights."""
    for j, h in enumerate(y if isinstance(y, (list, tuple)) else [y]):
        for i in range(n): a = a0 + TAU * (i + 0.5 * (j % 2)) / n; disc(t, part, ON(u, v, r + 0.012, a, h), (math.cos(a), math.sin(a), 0), size, col[i % len(col)] if isinstance(col, (list, tuple)) else col, m, lit)


def bulbs(t, P, col=BULB, r=0.055, out=None):
    """Lit bulbs at P: a diamond each, looking along `out` (one way, or a way each); without: a small body seen from every side."""
    for i, p in enumerate(P):
        c = col[i % len(col)] if isinstance(col, (list, tuple)) else col
        if out is None:
            q = [(p[0] + r, p[1], p[2]), (p[0], p[1] + r, p[2]), (p[0] - r, p[1], p[2]), (p[0], p[1] - r, p[2])]
            for a in range(4): b = (a + 1) % 4; t.face('lamp', [q[a], q[b], (p[0], p[1], p[2] - r * 1.25)], c, (q[a][0] + q[b][0] - 2 * p[0], q[a][1] + q[b][1] - 2 * p[1], -r), True)
        else: disc(t, 'lamp', p, out[i] if isinstance(out, list) else out, r, c, 4, True)


def bulbring(t, u, v, r, y, n, col=BULB, size=0.06, a0=0.0): bulbs(t, [ON(u, v, r, a0 + TAU * i / n, y) for i in range(n)], col, size, [(math.cos(a0 + TAU * i / n), math.sin(a0 + TAU * i / n), 0.0) for i in range(n)])


def swag(t, a, b, sag=0.6, step=0.7, col=BULB, size=0.055, wire=True):
    """A string of bulbs from a to b, hanging."""
    l = math.dist(a, b); n = max(2, round(l / step)); P = [tuple(a[j] + (b[j] - a[j]) * i / n - (sag * 4 * (i / n) * (1 - i / n) if j == 2 else 0) for j in range(3)) for i in range(n + 1)]; s = t.small()
    if wire: s.tube('paint', P[::max(1, n // 6)] + ([P[-1]] if (n % max(1, n // 6)) else []), 0.012, 0x3a3a40, 3)
    bulbs(s, [(p[0], p[1], p[2] - 0.05) for p in P[1:-1]], col, size)


def blob(t, part, c, r, col, n=10, m=6, a0=-math.pi / 2, a1=math.pi / 2, squash=1.0):
    """A rounded body: half axes r = (u, v, y); col a colour or of (i, j); squash under 1: boxier."""
    e = lambda x: math.copysign(abs(x) ** squash, x); H = [a0 + (a1 - a0) * j / m for j in range(m + 1)]
    net = [[(c[0] + r[0] * e(math.cos(TAU * i / n)) * e(math.cos(h)), c[1] + r[1] * e(math.sin(TAU * i / n)) * e(math.cos(h)), c[2] + r[2] * e(math.sin(h))) for h in H] for i in range(n)]
    skin(t, part, net, col, lambda i, j: tuple(net[i][j][q] - c[q] for q in range(3)) if j else (math.cos(TAU * i / n), math.sin(TAU * i / n), math.sin((H[0] + H[1]) / 2) * 2), True)


def pole(t, u, v, y0, y1, r, cols, n=8, band=0.5, part='paint'):
    """A round pole in bands of colour."""
    m = max(1, round((y1 - y0) / band))
    for i in range(m): t.lathe(part, u, v, [(r, y0 + (y1 - y0) * i / m), (r, y0 + (y1 - y0) * (i + 1) / m)], cols[i % len(cols)], n, False)


def flag(t, u, v, y, h, col, w=1.5, cloth=0.9, mast=WHITE, r=0.045, cross=None):
    """A mast with its flag (the wind moves it: 'sheet')."""
    t.tube('paint', [(u, v, y), (u, v, y + h)], r, mast, 5); s = t; n = 4; P = lambda i, q: (u + r + w * i / n, v + 0.1 * math.sin(i * 1.4), y + h - 0.1 - cloth * q)
    for i in range(n): s.face('sheet', [P(i, 0), P(i + 1, 0), P(i + 1, 1), P(i, 1)], col, (0, 1, 0))
    if cross is not None:                                                                       # (its cross on both sides of the waving cloth)
        for o in (0.02, -0.02):
            Q = lambda i, q: (P(i, q)[0], P(i, q)[1] + o, P(i, q)[2])
            for i in range(n): s.face('sheet', [Q(i, 0.38), Q(i + 1, 0.38), Q(i + 1, 0.62), Q(i, 0.62)], cross, (0, o, 0))
            s.face('sheet', [Q(1.05, 0), Q(1.9, 0), Q(1.9, 1), Q(1.05, 1)], cross, (0, o * 1.2, 0))


# ---------------------------------------------------------------- letters
def word(t, text, u, v, y, h, col, lit=True, depth=0.0, font=FONT, both=False, space=1.0, back=0.0):
    """Letters standing at v, their middle at u, read from +v (both: from behind too); col one colour or one a letter."""
    F = t.front((u - 1, v), (u + 1, v), y + 1, y, WHITE, part='paint', proud=0.0, yg=lambda s: y); part = 'lamp' if lit else 'paint'
    if isinstance(col, (list, tuple)):
        from bpy import context, data
        cu = data.curves.new('w', 'FONT'); cu.size = h / 0.72; cu.font = data.fonts.load(font, check_existing=True); cu.space_character = space; ob = data.objects.new('w', cu); context.scene.collection.objects.link(ob); W = [0.0]
        for i in range(1, len(text) + 1): cu.body = text[:i]; context.view_layer.update(); W.append(ob.dimensions.x)
        data.objects.remove(ob); data.curves.remove(cu)
        for i, ch in enumerate(text):
            if ch != ' ': F.sign(1 + (W[i] + W[i + 1]) / 2 - W[-1] / 2, y, ch, h, col[i % len(col)], depth, part, back, lit, font)
    else: F.sign(1.0, y, text, h, col, depth, part, back, lit, font, space)
    if both: B = t.turn((u, v), 180.0); word(B, text, 0.0, 0.02, y, h, col, lit, depth, font, False, space, back)


def around(t, text, u, v, r, y, h, col, mid=0.0, step=None, lit=True, font=FONT, depth=0.0):
    """Letters round a drum of radius r, read from outside, their middle at the angle `mid` (degrees, 0 along +u, 90 along +v)."""
    step = step or math.degrees(h * 0.86 / r)
    for i, ch in enumerate(text):
        if ch == ' ': continue
        a = mid - (i - (len(text) - 1) / 2) * step; e = t.turn((u + r * math.cos(math.radians(a)), v + r * math.sin(math.radians(a))), a - 90.0)
        word(e, ch, 0.0, 0.0, y, h, col[i % len(col)] if isinstance(col, (list, tuple)) else col, lit, depth, font)


# ---------------------------------------------------------------- built things
def mast(t, u, v, w, y0, y1, col, step=3.0, r=0.12, tie=0.07, w1=None, sides=4, dcol=None, a0=None):
    """A lattice mast: `sides` chords, w across, crossed bars between (those only near)."""
    s = t.small(); w1 = w if w1 is None else w1; n = max(1, round((y1 - y0) / step)); a0 = math.pi / sides if a0 is None else a0; dcol = dcol or col
    P = lambda i, f: ON(u, v, (w + (w1 - w) * f) / (2 * math.sin(math.pi / sides)), a0 + TAU * (i % sides) / sides, y0 + (y1 - y0) * f)
    for i in range(sides): t.bar('paint', P(i, 0), P(i, 1), r * 2, r * 2, col, 'a')
    for j in range(n):
        for i in range(sides): f, g = j / n, (j + 1) / n; a, b = (P(i, f), P(i + 1, g)) if (i + j) % 2 else (P(i + 1, f), P(i, g)); t.tube('paint', [a, b], tie, dcol, 3); s.tube('paint', [P(i, g), P(i + 1, g)], tie, dcol, 3)


def barrier(t, path, h, y=None, dev=0.12):
    """What a car meets of a railing: a wall from both sides along its path, in as few straight pieces as keep within `dev` metres of it."""
    i = 0
    while i < len(path) - 1:
        j = i + 1
        while j + 1 < len(path) and math.dist(path[i], path[j + 1]) < 9 and all(off(path[q], path[i], path[j + 1]) < dev for q in range(i + 1, j + 1)): j += 1
        Y = [gy(t, *p) if y is None else y for p in path[i:j + 1]]; p, q = t.P(*path[i]), t.P(*path[j]); i = j
        HERE[0].S.wall((p[0] + OF[0], p[1] + OF[1]), (q[0] + OF[0], q[1] + OF[1]), top=max(Y) + h, low=min(Y) - 1.2, both=True)


def off(p, a, b): l = math.dist(a, b) or 1; return abs((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / l       # (how far p stands from the line a to b)


def rail(t, path, h=1.05, col=WHITE, step=1.6, bars=2, r=0.03, pick=0.0, y=None, close=False, main=False, stop=False):
    """A railing along a path [(u, v)] on the ground (or at y): posts, bars, pickets `pick` metres apart. Near only, unless `main`; stop: a car meets it too."""
    s = t if main else t.small(); path = path + [path[0]] if close else path
    if stop: barrier(t, path, h, y)
    for a, b in zip(path, path[1:]):
        l = math.dist(a, b); n = max(1, round(l / step)); at = lambda f: (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f); Y = lambda f: gy(t, *at(f)) if y is None else y
        for i in range(n):
            f, g = i / n, (i + 1) / n; s.bar('paint', (*at(f), Y(f)), (*at(f), Y(f) + h), 0.06, 0.06, col, 'a')
            for q in range(bars): e = h * (1 - 0.75 * q / max(1, bars - 1)) if bars > 1 else h; s.bar('paint', (*at(f), Y(f) + e), (*at(g), Y(g) + e), 0.05, 0.05, col, 'az')
            if pick:
                m = max(1, round(l / n / pick))
                for q in range(1, m): e = f + (g - f) * q / m; s.bar('paint', (*at(e), Y(e) + h * 0.25), (*at(e), Y(e) + h), 0.025, 0.025, col, 'az')


def outline(z, name): return [(x - z.o[0], q - z.o[1]) for x, q in (PLAN[name] if isinstance(name, str) else name)]


def ccw(P):
    """An outline with its house to the left of its way (as shapes.inset and `walls` take it)."""
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(P, P[1:] + P[:1])); return P if a > 0 else P[::-1]


def walls(z, P, y1, col, part='plaster', foot=None, roof=None, roofpart='concrete', lip=0.35, trim=None, skip=(), over=0.0, cut=None, rows=()):
    """A house over an outline (the zone's own u, v): its walls from the ground up to y1, a parapet `lip` high with its trim, a flat roof; `skip`: walls by number that
    somebody else draws; cut(i, a, b, L): what each wall's Front is given before it is closed. Returns the walls as [(a, b)], a on the left from the street."""
    t = Turn(z.k, (0, 0), 0.0, z.f); P = ccw(P); n = len(P); W = []; g = lambda p: G(z.o[0] + p[0], z.o[1] + p[1]); trim = trim if trim is not None else dim(col, 1.06)
    for i in range(n):
        b, a = P[i], P[(i + 1) % n]; L = math.dist(a, b); W.append((a, b))                 # (seen from outside: the way back)
        if i in skip or L < 0.05: continue
        y0 = min(g(a), g(b), g(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))) - 0.4 if foot is None else foot; yg = lambda s, a=a, b=b, L=L: g((a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L))
        F = t.front(a, b, y1 + lip, y0, col, part=part, proud=0.0, yg=yg, seed=i + 3)
        if cut: cut(F, i, L)
        F.done(rows, ends='', cap=False)
        if trim is not False: F.box('paint', -over, L + over, -0.25, 0.09, y1 + lip - 0.02, y1 + lip + 0.1, trim, 'b')
    if roof is not None: flat(t, P, y1, roof, roofpart, 9.0)
    return W


def front(z, a, b, top, col, part='boards', out=0.0, foot=None, seed=1, **o):
    """A wall from a to b (the map's own x, z; a on the left as one stands before it), `out` metres before its line, from under the ground up to `top` (a height, or
    its line [(metres along, height)]): a Front to put windows on; `done` closes it."""
    a, b = (a[0] - z.o[0], a[1] - z.o[1]), (b[0] - z.o[0], b[1] - z.o[1]); L = math.dist(a, b); n = (-(b[1] - a[1]) / L * out, (b[0] - a[0]) / L * out)
    g = lambda s: G(z.o[0] + a[0] + (b[0] - a[0]) * s / L, z.o[1] + a[1] + (b[1] - a[1]) * s / L); foot = min(g(L * i / 6) for i in range(7)) - 0.4 if foot is None else foot
    return z.at(*z.o).front(a, b, top, foot, col, part=part, proud=out, yg=g, seed=seed, lit=0.0, **o)


def done(F, ends='', cap=False): F.done((), ends=ends, cap=cap)


def along(a, b, s): l = math.dist(a, b); return (a[0] + (b[0] - a[0]) * s / l, a[1] + (b[1] - a[1]) * s / l)


def pieces(poly):
    """A polygon of any outline as triangles and convex pieces."""
    from shapely.geometry import MultiPoint, Polygon
    from shapely.ops import triangulate
    out = []
    for g in getattr(poly, 'geoms', [poly]):
        if g.geom_type != 'Polygon' or g.area < 0.02: continue
        c = list(g.exterior.coords)[:-1]
        if not g.interiors and abs(MultiPoint(c).convex_hull.area - g.area) < 1e-3 * g.area and len(c) < 9: out.append(c); continue
        for t in triangulate(g):                                       # (its corners' own triangles; one that crosses the outline is cut to it)
            q = t.intersection(g)
            if q.area > 0.01: out += [list(e.exterior.coords)[:-1] for e in getattr(q, 'geoms', [q]) if e.geom_type == 'Polygon' and e.area > 0.01]
    return out


def slab(t, P, y0, y1, top, side=None, under=None, part='paint', toppart='concrete'):
    """A flat roof or a canopy over an outline (u, v): its top, its edge, its underside."""
    from shapely.geometry import Polygon
    P = ccw(P); n = len(P)
    for c in pieces(Polygon(P).buffer(0)):
        t.face(toppart, [(*p, y1) for p in c], top, (0, 0, 1))
        if under is not None: t.face('lamp', [(*p, y0) for p in c], under, (0, 0, -1), True)          # (lit from its own lamps: `ceiling`)
    if side is not None:
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]; l = math.dist(a, b)
            if l > 0.02: t.face(part, [(*a, y0), (*b, y0), (*b, y1), (*a, y1)], side, ((b[1] - a[1]) / l, -(b[0] - a[0]) / l, 0))


def carpet(z, poly, cols, wide=1.6, deg=45.0, lift=0.045, part='pavers', cell=2.0, fine=True):
    """Paving in stripes over a piece of ground (map x, z), laid on the ground's own squares: cut where the map's heights stand."""
    from shapely import affinity
    from shapely.geometry import Polygon, box as sbox
    from shapely.prepared import prep
    P = (poly if hasattr(poly, 'bounds') else Polygon(poly)).buffer(0); k = z.f if fine else z.k; x0, z0, x1, z1 = P.bounds; c = P.centroid; R = math.hypot(x1 - x0, z1 - z0) / 2 + wide; m = math.ceil(R / wide) if len(cols) > 1 else 0
    S = [(cols[i % len(cols)], affinity.rotate(sbox(c.x - R, c.y + i * wide, c.x + R, c.y + (i + 1) * wide), deg, origin=(c.x, c.y))) for i in range(-m, m)] if m else [(cols[0], P)]
    for i in range(math.floor(x0 / cell), math.ceil(x1 / cell)):
        for j in range(math.floor(z0 / cell), math.ceil(z1 / cell)):
            q = P.intersection(sbox(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell))
            if q.is_empty or q.area < 0.02: continue
            for col, s in S:
                e = q.intersection(s) if m else q
                if e.is_empty: continue
                for p in pieces(e): k.face(part, [(x - z.o[0], y - z.o[1], G(x, y) + lift) for x, y in p], dim(col, 0.95 + 0.1 * (((i * 7 + j * 5) % 9) / 9)), (0, 0, 1))


def gabled(t, u0, u1, v0, v1, y0, eave, ridge, col, roof=0x8a4a3e, part='boards', roofpart='paint', over=0.35, trim=WHITE, along='u', front=None, skip='', th=0.12):
    """A small house with a pitched roof, its ridge along u or v; front(F, which): what each wall ('w', 'e', 'n', 's' by where it looks) is given."""
    if along == 'v': t = t.turn(((u0 + u1) / 2, (v0 + v1) / 2), 90.0); a, b = (v1 - v0) / 2, (u1 - u0) / 2; names = dict(s='w', n='e', w='n', e='s')
    else: t = t.turn(((u0 + u1) / 2, (v0 + v1) / 2), 0.0); a, b = (u1 - u0) / 2, (v1 - v0) / 2; names = dict(s='s', n='n', w='w', e='e')
    Q = dict(s=((-a, b), (a, b)), n=((a, -b), (-a, -b)), w=((-a, -b), (-a, b)), e=((a, b), (a, -b)))
    for q, (p0, p1) in Q.items():
        if names[q] in skip: continue
        top = eave if q in 'sn' else [(0, eave), (b, ridge), (2 * b, eave)]; F = t.front(p0, p1, top, y0, col, part=part, proud=0.0, yg=lambda s: y0 + 0.4)
        if front: front(F, names[q])
        F.done((), ends='', cap=False)
    h = ridge - eave; l = math.hypot(b, h); dn = over * h / l; dv = over * b / l
    for s in (-1, 1):
        q = lambda e, f, o: (e * (a + over), s * (b + dv) * f, ridge + (eave - dn - ridge) * f + o); N = (0, s * h, b)
        t.face(roofpart, [q(-1, 0, th), q(1, 0, th), q(1, 1, th), q(-1, 1, th)], roof, N); t.face('paint', [q(-1, 0, 0), q(1, 0, 0), q(1, 1, 0), q(-1, 1, 0)], dim(trim, 0.8), tuple(-x for x in N)); t.face('paint', [q(-1, 1, 0), q(1, 1, 0), q(1, 1, th), q(-1, 1, th)], trim, (0, s, 0))
        for e in (-1, 1): t.face('paint', [q(e, 0, -0.1), q(e, 1, -0.1), q(e, 1, th), q(e, 0, th)], trim, (e, 0, 0))
    return t


def stall(t, w, d, h, col, trim=WHITE, roof=RED, stripe=WHITE, sign=None, sc=YELLOW, part='boards', counter=1.0, awn=1.1, goods=True, seed=1):
    """A funfair's stall, open to +v over its counter: its board walls, a lit back with prizes on shelves, a striped awning, a lit name board."""
    y = min(gy(t, a, b) for a in (-w / 2, w / 2) for b in (-d / 2, d / 2)) - 0.3; g = gy(t, 0, d / 2); top = g + h; s = t.small(); import random; R = random.Random(seed)
    t.box(part, -w / 2, w / 2, -d / 2, d / 2, y, top, col, 'bts'); t.box('paint', -w / 2 - 0.12, w / 2 + 0.12, -d / 2 - 0.12, d / 2 + 0.12, top, top + 0.16, dim(trim, 0.95), '')
    t.box(part, -w / 2, w / 2, d / 2 - 0.25, d / 2, y, g + counter, col, 'bn'); t.box('paint', -w / 2, w / 2, d / 2 - 0.45, d / 2 + 0.12, g + counter, g + counter + 0.07, trim, '')
    t.box(part, -w / 2, w / 2, d / 2 - 0.12, d / 2, top - 0.75, top, col, 'nt')
    for e in (-1, 1): t.box('paint', e * w / 2 - 0.07, e * w / 2 + 0.07, d / 2 - 0.12, d / 2 + 0.05, g, top, trim, 'bt')
    b0 = -d / 2 + 0.12; t.face('lamp', [(-w / 2 + 0.05, b0, g + counter * 0.6), (w / 2 - 0.05, b0, g + counter * 0.6), (w / 2 - 0.05, b0, top - 0.3), (-w / 2 + 0.05, b0, top - 0.3)], lambda u, v, y_: 0xc08a52 if y_ < g + counter else 0xe9bd84, (0, 1, 0), True)
    if goods:
        for r_ in range(2):
            y_ = g + counter + 0.12 + 0.62 * r_; s.box('paint', -w / 2 + 0.1, w / 2 - 0.1, b0, b0 + 0.3, y_ - 0.05, y_, trim, 'bn')
            x = -w / 2 + 0.3
            while x < w / 2 - 0.3: c = R.choice(RAINBOW + (0xf0e4d0, 0xb88a5c)); q = R.uniform(0.13, 0.2); s.lathe('paint', x, b0 + 0.2, [(q * 0.8, y_), (q, y_ + q), (q * 0.55, y_ + q * 1.9), (q * 0.6, y_ + q * 2.3), (0.02, y_ + q * 2.9)], c, 5, False); x += q * 2 + R.uniform(0.04, 0.2)
    if awn:
        n = max(4, round(w / 0.5)); ya, yb = top - 0.12, top - 0.62
        for i in range(n):
            a, b = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n; c = roof if i % 2 == 0 else stripe
            t.face('sheet', [(a, d / 2 + 0.03, ya), (b, d / 2 + 0.03, ya), (b, d / 2 + awn, yb), (a, d / 2 + awn, yb)], c, (0, 1, 2)); t.face('sheet', [(a, d / 2 + awn, yb), (b, d / 2 + awn, yb), ((a + b) / 2, d / 2 + awn, yb - 0.3)], c, (0, 1, 0))
        bulbs(s, [(-w / 2 + w * i / (2 * n), d / 2 + awn + 0.03, yb + 0.02) for i in range(2 * n + 1)], BULB, 0.045, (0, 1, 0))
    if sign:
        q = min(0.5, 1.45 * w / len(sign)); t.box('paint', -min(w / 2, len(sign) * q * 0.42 + 0.35), min(w / 2, len(sign) * q * 0.42 + 0.35), d / 2 - 0.02, d / 2 + 0.1, top + 0.18, top + 0.42 + q, dim(roof, 0.8), 'b'); word(t, sign, 0, d / 2 + 0.115, top + 0.3, q, sc)


def horse(t, u, v, y, deg, col, saddle=RED, mane=None, k=1.0, pole_=None, leap=True):
    """A carousel's horse, its nose along the way deg points to; k its size; pole_: (foot, top) of its brass rod."""
    e = t.turn((u, v), deg); mane = mane or dim(col, 0.6); s = e
    blob(s, 'paint', (0, 0, y), (0.52 * k, 0.17 * k, 0.21 * k), col, 7, 4)
    s.bar('paint', (0.34 * k, 0, y + 0.05 * k), (0.62 * k, 0, y + 0.52 * k), 0.17 * k, 0.24 * k, col, 'a'); s.bar('paint', (0.56 * k, 0, y + 0.5 * k), (0.88 * k, 0, y + 0.3 * k), 0.14 * k, 0.17 * k, col, 'a')
    s.bar('paint', (0.24 * k, 0, y + 0.2 * k), (0.5 * k, 0, y + 0.62 * k), 0.07 * k, 0.1 * k, mane, ''); s.bar('paint', (-0.48 * k, 0, y + 0.1 * k), (-0.74 * k, 0, y - 0.28 * k), 0.08 * k, 0.12 * k, mane, '')
    for a, b, q in (((0.36, -0.1), (0.66, -0.3), (0.5, -0.56)), ((0.34, -0.1), (0.5, -0.4), (0.74, -0.5)), ((-0.36, -0.1), (-0.52, -0.36), (-0.7, -0.6)), ((-0.38, -0.1), (-0.3, -0.38), (-0.52, -0.6))) if leap else (((0.36, -0.1), (0.38, -0.38), (0.36, -0.68)), ((0.3, -0.1), (0.3, -0.38), (0.32, -0.68)), ((-0.36, -0.1), (-0.42, -0.38), (-0.38, -0.68)), ((-0.42, -0.1), (-0.46, -0.38), (-0.44, -0.68))):
        w = 0.09 * (1 if (a[0] * 100) % 4 < 2 else -1); s.tube('paint', [(p[0] * k, w * k, y + p[1] * k) for p in (a, b, q)], 0.05 * k, col, 4)
    s.box('paint', -0.2 * k, 0.16 * k, -0.18 * k, 0.18 * k, y + 0.1 * k, y + 0.25 * k, saddle)
    if pole_: s.tube('paint', [(0, 0, pole_[0]), (0, 0, pole_[1])], 0.022, GOLD, 4)


def toycar(t, u, v, y, deg, col, l=1.5, w=0.8, seat=BLACK, bump=IRON, dot=None):
    """A small round car: bumper cars, the children's rides."""
    e = t.turn((u, v), deg); blob(e, 'paint', (0, 0, y + 0.34), (l / 2, w / 2, 0.3), col, 10, 4, -0.9, 1.1, 0.6); e.lathe('paint', 0, 0, [(0.1, y + 0.1), (0.12, y + 0.15)], bump, 4)
    ring_ = [(l * 0.53 * math.copysign(abs(math.cos(TAU * i / 10)) ** 0.6, math.cos(TAU * i / 10)), w * 0.56 * math.copysign(abs(math.sin(TAU * i / 10)) ** 0.6, math.sin(TAU * i / 10)), y + 0.24) for i in range(10)]; e.tube('paint', ring_ + [ring_[0]], 0.06, bump, 4)
    e.box('paint', -l * 0.24, l * 0.02, -w * 0.32, w * 0.32, y + 0.4, y + 0.62, seat); e.bar('paint', (-l * 0.24, 0, y + 0.55), (-l * 0.36, 0, y + 1.0), w * 0.66, 0.1, seat); e.bar('paint', (l * 0.18, 0, y + 0.6), (l * 0.08, 0, y + 0.8), 0.26, 0.05, seat)
    for s in (-1, 1): disc(e, 'lamp', (l * 0.47, s * w * 0.26, y + 0.42), (1, 0, 0.1), 0.06, 0xfff3d0, 6, True)
    if dot:
        for s in (-1, 1):
            for x in (-0.3, 0.05, 0.36): disc(e, 'paint', (l * x, s * w * 0.49, y + 0.36), (0, s, 0.2), 0.09, dot, 6)


def lamppost(z, x, z_, h=4.2, col=0xa83a34, globe=0xffe6b4):
    """One of the park's red lamp posts with an onion cap over its globe."""
    t = z.at(x, z_); y = gy(t); t.lathe('paint', 0, 0, [(0.17, y - 0.2), (0.17, y + 0.5), (0.1, y + 0.62), (0.075, y + 0.9), (0.06, y + h - 0.5), (0.13, y + h - 0.42)], col, 6, False)
    t.lathe('lamp', 0, 0, [(0.1, y + h - 0.42), (0.21, y + h - 0.26), (0.22, y + h - 0.1), (0.14, y + h + 0.02)], globe, 7, False); t.lathe('paint', 0, 0, [(0.24, y + h - 0.03), (0.2, y + h + 0.1), (0.07, y + h + 0.24), (0.02, y + h + 0.45)], col, 6, False); z.post(x, z_, 0.17, h)


# ---------------------------------------------------------------- a flat house and the park's furniture
def house(P, top, col, part='boards', what=None, roof=0x5d6066, lip=0.3, trim=None, over=0.06, foot=None):
    """A flat-roofed house round P (map x, z: north, west, south, east); what[i](W, L, g) is given the wall from P[i] to the next, P[i] on the left from outside."""
    n = len(P); H = top if isinstance(top, (list, tuple)) else [top] * n
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; l = math.dist(a, b); W = front(HERE[0], a, b, [(0, H[i] + lip), (l, H[(i + 1) % n] + lip)] if H[i] != H[(i + 1) % n] else H[i] + lip, col, part, seed=i + 3, foot=foot); g = min(W.yg(0), W.yg(l))
        if what and i in what: what[i](W, l, g)
        if trim is not None and H[i] == H[(i + 1) % n]: W.box('paint', -over, l + over, -0.25, 0.1, H[i] + lip - 0.16, H[i] + lip + 0.05, trim, 'b')
        done(W)
    if roof is not None and not isinstance(top, (list, tuple)): flat(HERE[0].at(*OF), [(p[0] - OF[0], p[1] - OF[1]) for p in P], top, roof, 'concrete', 9.0)


def crate(t, part, c, X, Y, N, h, col, skip=''):
    """A box in any position: its middle, its three ways and half sizes; skip: 't' (its +N side), 'b'."""
    P = lambda a, b, e: tuple(c[j] + X[j] * a * h[0] + Y[j] * b * h[1] + N[j] * e * h[2] for j in range(3)); neg = lambda v: tuple(-q for q in v)
    for Q, out, k in (([(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)], X, 'x'), ([(-1, -1, -1), (-1, 1, -1), (-1, 1, 1), (-1, -1, 1)], neg(X), 'x'), ([(-1, 1, -1), (1, 1, -1), (1, 1, 1), (-1, 1, 1)], Y, 'y'),
                      ([(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)], neg(Y), 'y'), ([(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], N, 't'), ([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1)], neg(N), 'b')):
        if k not in skip: t.face(part, [P(*q) for q in Q], col, out)


def bench(x, z, deg, col=0x3f6fb8, l=1.8):
    """One of the park's blue perforated benches."""
    t = HERE[0].at(x, z, deg).small(); g = gy(t); t.box('paint', -l / 2, l / 2, -0.24, 0.24, g + 0.42, g + 0.48, col, ''); t.bar('paint', (-l / 2, -0.27, g + 0.72), (l / 2, -0.27, g + 0.72), 0.04, 0.34, col, '')
    for u in (-l / 2 + 0.15, l / 2 - 0.15): t.box('paint', u - 0.03, u + 0.03, -0.27, 0.22, g - 0.1, g + 0.42, dim(col, 0.6), 'bt'); t.box('paint', u - 0.03, u + 0.03, -0.27, -0.22, g + 0.42, g + 0.88, dim(col, 0.6), 'b')


def table(x, z, col=ORANGE, y=None, chairs=4, seat=0x3f6fb8):
    """A round table and its chairs."""
    t = HERE[0].at(x, z, (x * 37 + z * 11) % 90).small(); g = gy(t) if y is None else y; t.lathe('paint', 0, 0, [(0.05, g), (0.05, g + 0.72), (0.5, g + 0.72), (0.5, g + 0.76), (0.0, g + 0.77)], col, 9, False)
    for i in range(chairs): e = t.turn((0, 0), 360.0 * i / chairs); e.box('paint', -0.2, 0.2, 0.55, 0.95, g + 0.42, g + 0.47, seat, 'b'); e.box('paint', -0.2, 0.2, 0.93, 0.97, g + 0.47, g + 0.86, seat, 'b'); [e.tube('paint', [(x, y_, g), (x, y_, g + 0.43)], 0.022, 0x6a6e74, 3) for x in (-0.17, 0.17) for y_ in (0.58, 0.93)]


def planter(x, z, r=0.75, cols=(PINK, 0xf4d84a, 0xf2f0ea), y=None, box=0x7a7a80):
    """A round tub of flowers."""
    t = HERE[0].at(x, z); g = gy(t) if y is None else y; t.lathe('concrete', 0, 0, [(r * 0.86, g - 0.2), (r, g + 0.5), (r * 0.9, g + 0.5), (0.0, g + 0.44)], box, 9, False); posy(t.small(), (0, 0, g + 0.46), r * 0.92, cols, 11)
    if y is None: HERE[0].post(x, z, r, 0.7)


def treebench(x, z, r=1.25, h=0.45):
    """A round bench about a tree, its boards in all colours."""
    t = HERE[0].at(x, z); g = gy(t); hoop(t, 'paint', 0, 0, r, g - 0.2, r, g + h - 0.05, 14, 0x3c3a3e); hoop(t, 'paint', 0, 0, r + 0.06, g + h, r - 0.55, g + h + 0.02, 14, RAINBOW); hoop(t, 'paint', 0, 0, r + 0.06, g + h - 0.07, r + 0.06, g + h, 14, RAINBOW); HERE[0].post(x, z, r, 0.5)
