"""What stood along the Helsinki Thunder circuit in 1997, made in Blender (Martin, 23 Dec 2026: "use the same streets and barriers and
logos etc and buidl them on the current houses/facades ... go frame by frame and pick up again as many details as possible ... use
blender"): the concrete wall in its slabs, the mesh fence and the hoardings behind it, tyre stacks with their yellow and black belts,
the boards and banners, the two footbridges in white cloth, the stands, the big screen, tents, the lattice gantry, the crane, the lorries.

    /path/to/python-with-bpy tools/hel/thunder/blender/things.py [names of models]     # a minute; with names: only looks, writes nothing

-> public/data/hel/bake/thunder.bin, set down as copies by src/world/hel/thunder.js. The boards' faces take their places in
thunder-ads (tools/hel/thunder/boards.py). Looked up in his recording of the race; no frame of it is in the repository. No people.

A thing along the track stands with u along the wall and v away from the track: the wall's face the cars see is v = 0 and looks to -v.
Kinds that are seen near and far have a second shape, <name>far, of a tenth of the triangles.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
ONLY = [a for a in sys.argv[1:] if not a.startswith('-')]; sys.argv = sys.argv[:1]
sys.path[:0] = [os.path.join(ROOT, 'tools', 'rpl', 'blender'), os.path.join(ROOT, 'tools', 'hel', 'thunder')]
import tracks as T                                                # noqa: E402  (Rapla's paddock: its helpers and Ahvenisto's units)
from tracks import LF, Kit, Vector, dim, life, mixed, parts, rbox, shaded, truss, write      # noqa: E402
from boards import ADS, S                                         # noqa: E402

parts.OUT = os.path.join(ROOT, 'public', 'data', 'hel', 'bake'); parts.hold(0.35)
parts.GRAIN.update(ads=1.0, adslit=1.0)
R = random.Random(97)
WHITE, CLOTH, STEEL, GALV, BLACK, DARK = 0xffffff, 0xe6e6e2, 0x8d949b, 0xa7adb2, 0x26272c, 0x3a3c42
CONC, SHADE = 0xb9b4aa, 0x8f8b84
YELLOW, RED, BLUE, NAVY, ORANGE, WOOD = 0xe0b83c, 0xb83a34, 0x3f6fae, 0x2f3a6c, 0xd9713a, 0xa88f70
BAY = 2.4                                                         # (a wall slab's length, and of all that stands in step with it)


# ---------------------------------------------------------------- faces out of the boards' picture
def ad(k, name, at, out, nu=1, nv=1, col=WHITE, part='ads', cut=(0, 1, 0, 1), bulge=None):
    """The board `name` on a face: at(s, t) its point s of the way from the left as it is read, t from its foot; cut: only so much of
    it (s0, s1, t0, t1); bulge(s, t): metres it stands out there (cloth)."""
    x, y, w, h = ADS[name]; e = 1.5; uv = lambda s, t: ((x + e + (w - 2 * e) * (cut[0] + (cut[1] - cut[0]) * s)) / S, 1 - (y + e + (h - 2 * e) * (1 - (cut[2] + (cut[3] - cut[2]) * t))) / S)
    o = Vector(out).normalized(); p = lambda s, t: tuple(Vector(at(s, t)) + o * (bulge(s, t) if bulge else 0))
    def nor(s, t):
        a, b, c, d = (Vector(p(min(1, s + 0.02), t)), Vector(p(max(0, s - 0.02), t)), Vector(p(s, min(1, t + 0.02))), Vector(p(s, max(0, t - 0.02)))); n = (a - b).cross(c - d); n = n.normalized() if n.length else o; return tuple(n if n.dot(o) > 0 else -n)
    for i in range(nu):
        for j in range(nv):
            q = [(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)]
            if not bulge: k.face(part, [p(*c) for c in q], col, tuple(o), uv=[uv(*c) for c in q], lit=part == 'adslit'); continue
            P = [p(*c) for c in q]; N = [nor(*c) for c in q]; U = [uv(*c) for c in q]; n0 = len(k.f); k._smooth(part, P, N, [parts.soft(col)] * 4)
            if len(k.f) > n0: k.f[-1].uv = U if [round(v, 5) for v in k.f[-1].p[0]] == [round(P[0][0], 5), round(P[0][2] - k.y0, 5), round(P[0][1], 5)] else U[::-1]


def folds(seed, deep, pole=0.25):
    """How cloth lashed to poles every `pole` of its length stands out between them, blown a little."""
    q = random.Random(seed); a, b, c = q.uniform(0, 6), q.uniform(0, 6), q.uniform(0.7, 1.3)
    return lambda s, t: deep * (abs(math.sin(math.pi * s / pole)) ** 0.8 * (0.55 + 0.45 * math.sin(3.1 * t * c + a)) + 0.25 * math.sin(17 * s + 5 * t + b)) * min(1, 4 * min(t, 1 - t) + 0.25)


def facing(u0, u1, v, y0, y1, lean=0.0):
    """A face towards the track (-v), its left as read at u1; one from behind: facing(u1, u0, ...) with out (0, 1, 0)."""
    return lambda s, t: (u1 + (u0 - u1) * s, v + lean * t, y0 + (y1 - y0) * t)


FRONT, BACK = (0, -1, 0), (0, 1, 0)


# ---------------------------------------------------------------- the wall
def slab(seed, H=1.1, L=BAY, D=0.32):
    """A slab of the wall: cast concrete standing on its own foot, two holes through it at the ground for the fork, edges broken off a
    little, the form's streaks down it and tyre rubber along it."""
    k = Kit(); q = random.Random(seed); h = L / 2 - 0.012; c = 0.022; us = [-h, -0.78, -0.6, -0.42, 0.0, 0.42, 0.6, 0.78, h]; ys = [0.0, 0.085, 0.42, 0.78, H - c]; hole = lambda i: i in (1, 2, 5, 6)
    wash = [q.uniform(-0.05, 0.05) for _ in us]; rub = q.random() < 0.5
    def tint(u, v, y):
        i = min(range(len(us)), key=lambda j: abs(us[j] - u)); d = 1 + wash[i] * (0.4 + y) + 0.02 * math.sin(u * 5 + seed)
        d *= 0.78 + 0.22 * min(1, y / 0.35) ** 0.7
        if rub and 0.3 < y < 0.6 and abs(u) < 0.7: d *= 0.86
        return dim(mixed(CONC, 0xa89f8e, max(0, min(1, 0.35 - y))), d)
    for i in range(len(us) - 1):
        for j in range(len(ys) - 1):
            if j == 0 and hole(i):
                if i in (1, 5):
                    a, b = us[i], us[i + 2]; k.face('concrete', [(a, 0.1, 0), (b, 0.1, 0), (b, 0.1, 0.085), (a, 0.1, 0.085)], 0x1b1b1e, FRONT); k.face('concrete', [(a, 0, 0.085), (b, 0, 0.085), (b, 0.1, 0.085), (a, 0.1, 0.085)], 0x4a4844, (0, 0, -1))
                    for s, w in ((a, 1), (b, -1)): k.face('concrete', [(s, 0, 0), (s, 0.1, 0), (s, 0.1, 0.085), (s, 0, 0.085)], 0x57544f, (w, 0, 0))
                continue
            k.face('concrete', [(us[i], 0, ys[j]), (us[i + 1], 0, ys[j]), (us[i + 1], 0, ys[j + 1]), (us[i], 0, ys[j + 1])], tint, FRONT)
    top = dim(CONC, 1.13)
    k.face('concrete', [(-h, 0, H - c), (h, 0, H - c), (h, c, H), (-h, c, H)], dim(CONC, 1.1), (0, -1, 1)); k.face('concrete', [(-h, c, H), (h, c, H), (h, D - c, H), (-h, D - c, H)], top, (0, 0, 1))
    k.face('concrete', [(-h, D, H - c), (h, D, H - c), (h, D - c, H), (-h, D - c, H)], CONC, (0, 1, 1))
    for y0, y1, d in ((0, 0.42, 0.8), (0.42, H - c, 0.95)): k.face('concrete', [(-h, D, y0), (h, D, y0), (h, D, y1), (-h, D, y1)], dim(CONC, d), BACK)
    for s in (-1, 1): k.face('concrete', [(s * h, 0, 0), (s * h, D, 0), (s * h, D, H - c), (s * h, D - c, H), (s * h, c, H), (s * h, 0, H - c)][:4], dim(CONC, 0.72), (s, 0, 0)); k.face('concrete', [(s * h, 0, 0), (s * h, D - c, H), (s * h, c, H), (s * h, 0, H - c)], dim(CONC, 0.72), (s, 0, 0))
    return k.shade(reach=0.7, rays=30, strength=0.6, ground=0.0)


def slabfar(H=1.1, D=0.32):
    k = Kit(); h = BAY / 2; f = lambda u, v, y: dim(CONC, 0.8 if y < 0.05 else 1.0)
    k.face('concrete', [(-h, 0, 0), (h, 0, 0), (h, 0, H), (-h, 0, H)], f, FRONT); k.face('concrete', [(-h, 0, H), (h, 0, H), (h, D, H), (-h, D, H)], dim(CONC, 1.12), (0, 0, 1)); k.face('concrete', [(-h, D, 0), (h, D, 0), (h, D, H), (-h, D, H)], f, BACK)
    return k


# ---------------------------------------------------------------- what stands on and behind it
def fence(H=3.55):
    """A bay of the mesh fence behind the wall: a post with its brace, two rails, welded mesh."""
    k = Kit(); h = BAY / 2; v = 0.44
    k.tube('metal', [(-h, v, 0), (-h, v, H + 0.04)], 0.03, GALV, 6); k.tube('metal', [(-h, v, 1.9), (-h, v + 1.0, 0.0)], 0.02, STEEL, 4)
    for y in (0.95, H): k.tube('metal', [(-h, v, y), (h, v, y)], 0.019, GALV, 5)
    k.face('mesh', [(-h, v - 0.02, 0.95), (h, v - 0.02, 0.95), (h, v - 0.02, H), (-h, v - 0.02, H)], 0xb4bac0, FRONT, uv=[(0, 0), (BAY, 0), (BAY, H - 0.95), (0, H - 0.95)])
    return k.shade(reach=0.5, rays=16, strength=0.4)


def hoard(H=3.5):
    """The tall sheets of clear corrugated plastic along the start straight, on posts and rails."""
    k = Kit(); h = BAY / 2; v = 0.5; f = folds(3, 0.012, 0.5)
    ad(k, 'slats', facing(-h, h, v, 0.95, H), FRONT, 6, 3, bulge=f); ad(k, 'slats', facing(h, -h, v + 0.03, 0.95, H), BACK, 2, 1, col=0xd8dcda)
    k.face('metal', [(-h, v, H), (h, v, H), (h, v + 0.03, H), (-h, v + 0.03, H)], GALV, (0, 0, 1))
    for u in (-h, 0): k.box('wood', u - 0.035, u + 0.035, v + 0.06, v + 0.14, 0, H - 0.08, WOOD)
    for y in (1.3, 2.9): k.box('wood', -h, h, v + 0.03, v + 0.08, y - 0.05, y + 0.05, dim(WOOD, 1.05), skip='we')
    k.bar('wood', (-h, v + 0.14, 2.6), (-h, v + 1.5, 0.0), 0.06, 0.08, dim(WOOD, 0.9)); return k.shade(reach=0.8, rays=20, strength=0.55, ground=0.0)


def planks(H=2.45):
    """The hoarding of upright pale planks with gaps, by the houses on Soernaisten rantatie."""
    k = Kit(); q = random.Random(8); h = BAY / 2; v = 0.55
    for i in range(6):
        u = -h + 0.2 + 0.4 * i; c = dim(0xc4c5c0, q.uniform(0.9, 1.06)); w = 0.135 + q.uniform(-0.008, 0.008); t = H + q.uniform(-0.03, 0.03)
        k.face('wood', [(u - w, v, 0.02), (u + w, v, 0.02), (u + w, v, t), (u - w, v, t)], lambda a, b, y, c=c: dim(c, 0.82 + 0.18 * min(1, y / 0.8)), FRONT); k.face('wood', [(u - w, v + 0.025, 0.02), (u + w, v + 0.025, 0.02), (u + w, v + 0.025, t), (u - w, v + 0.025, t)], dim(c, 0.85), BACK)
        for s in (-1, 1): k.face('wood', [(u + s * w, v, 0.02), (u + s * w, v + 0.025, 0.02), (u + s * w, v + 0.025, t), (u + s * w, v, t)], dim(c, 0.8), (s, 0, 0))
        k.face('wood', [(u - w, v, t), (u + w, v, t), (u + w, v + 0.025, t), (u - w, v + 0.025, t)], c, (0, 0, 1))
    for y in (0.5, 1.9): k.box('wood', -h, h, v + 0.026, v + 0.075, y - 0.05, y + 0.05, WOOD, skip='we')
    k.box('wood', -h - 0.045, -h + 0.045, v + 0.075, v + 0.165, 0, H - 0.1, WOOD); return k.shade(reach=0.7, rays=18, strength=0.5, ground=0.0)


# ---------------------------------------------------------------- tyres
def tyre(k, q, u, v, y, top, r=0.3, seg=10):
    """One tyre lying at (u, v, y); its hole and bead only where it is the top one."""
    prof = ((0.86, 0.0), (0.99, 0.045), (1.0, 0.1), (0.99, 0.155), (0.86, 0.2)); c = dim(0x3a3b40, q.uniform(0.85, 1.15)); a0 = q.uniform(0, 0.6)
    for s in range(seg):
        a, b = a0 + 2 * math.pi * s / seg, a0 + 2 * math.pi * (s + 1) / seg
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]) if top else ((prof[0], prof[1]), (prof[1], prof[3]), (prof[3], prof[4])):
            P = [(u + r * r0 * math.cos(a), v + r * r0 * math.sin(a), y + y0), (u + r * r0 * math.cos(b), v + r * r0 * math.sin(b), y + y0), (u + r * r1 * math.cos(b), v + r * r1 * math.sin(b), y + y1), (u + r * r1 * math.cos(a), v + r * r1 * math.sin(a), y + y1)]
            l = math.hypot(y1 - y0, (r0 - r1) * r) or 1; nr, ny = (y1 - y0) / l, (r0 - r1) * r / l; k._smooth('paint', P, [(nr * math.cos(t), nr * math.sin(t), ny) for t in (a, b, b, a)], [parts.soft(c)] * 4)
        if top: k.face('paint', [(u + r * 0.86 * math.cos(a), v + r * 0.86 * math.sin(a), y + 0.2), (u + r * 0.86 * math.cos(b), v + r * 0.86 * math.sin(b), y + 0.2), (u + r * 0.55 * math.cos(b), v + r * 0.55 * math.sin(b), y + 0.17), (u + r * 0.55 * math.cos(a), v + r * 0.55 * math.sin(a), y + 0.17)], dim(c, 1.1), (0, 0, 1)); k.face('paint', [(u + r * 0.55 * math.cos(a), v + r * 0.55 * math.sin(a), y + 0.17), (u + r * 0.55 * math.cos(b), v + r * 0.55 * math.sin(b), y + 0.17), (u, v, y - 0.05)], 0x17181a, (0, 0, 1))


def stack(cut, seed, high=5):
    """A stack of the tyre wall by itself, its middle at the origin, five tyres slewed on one another, its own 0.6 m of the belt screwed along its foot (cut: which
    part of the belt's picture, its yellow length or its black one): a car shoves each stack by itself (src/world/hel/thundertyres.js)."""
    k = Kit(); q = random.Random(seed)
    for j in range(high): tyre(k, q, q.uniform(-0.03, 0.03), q.uniform(-0.03, 0.03), 0.2 * j, j == high - 1)
    f = folds(seed, 0.018, 0.5); ad(k, 'belt', facing(-0.3, 0.3, -0.34, 0.05, 0.58), FRONT, 3, 2, cut=(*cut, 0, 1), bulge=f)
    k.face('paint', [(-0.3, -0.34, 0.58), (0.3, -0.34, 0.58), (0.3, -0.31, 0.58), (-0.3, -0.31, 0.58)], 0x6b6040, (0, 0, 1)); return k.shade(reach=0.5, rays=26, strength=0.75, ground=0.0)


def stackfar(belt):
    """The same from afar: six sides, the belt a plain colour."""
    k = Kit(); H = 1.0; P = [(0.3 * math.cos(math.pi * i / 3), 0.3 * math.sin(math.pi * i / 3)) for i in range(6)]
    for i in range(6):
        a, b = P[i], P[(i + 1) % 6]; n = (a[0] + b[0], a[1] + b[1], 0)
        for j in range(5): k.face('paint', [(*a, 0.2 * j), (*b, 0.2 * j), (*b, 0.2 * j + 0.2), (*a, 0.2 * j + 0.2)], lambda uu, v, y, j=j: 0x1d1e20 if abs(y - 0.2 * j) < 0.01 else 0x3a3b40, n)
    k.face('paint', [(*p, H) for p in P], 0x2c2d30, (0, 0, 1)); k.face('paint', [(-0.3, -0.34, 0.05), (0.3, -0.34, 0.05), (0.3, -0.34, 0.58), (-0.3, -0.34, 0.58)], belt, FRONT); return k


def onetyre():
    """A tyre off the top of a stack, its middle at the origin."""
    k = Kit(); tyre(k, random.Random(5), 0, 0, -0.1, True); k.lathe('paint', 0, 0, [(0.17, -0.07), (0.258, -0.1)], 0x2a2b2e, 10, cap=False); return k.shade(reach=0.3, rays=12, strength=0.5)


# ---------------------------------------------------------------- boards and banners
def onwall(name, w, h=0.96, y0=0.09):
    """A board screwed on the wall's face, or a cloth hung over a fence: seen from the track alone."""
    k = Kit(); n = max(2, round(w / 0.8)); ad(k, name, facing(-w / 2, w / 2, -0.028, y0, y0 + h), FRONT, n, 1, bulge=folds(len(name), 0.007, 0.5)); t = 0xb9b6ae
    for y, o in ((y0 + h, 1), (y0, -1)): k.face('paint', [(-w / 2, -0.03, y), (w / 2, -0.03, y), (w / 2, 0.0, y), (-w / 2, 0.0, y)], t, (0, 0, o))
    for s in (-1, 1): k.face('paint', [(s * w / 2, -0.03, y0), (s * w / 2, 0, y0), (s * w / 2, 0, y0 + h), (s * w / 2, -0.03, y0 + h)], t, (s, 0, 0))
    return k


def hung(name, w, h, y0, v=0.38):
    """A big board hung on the fence, read from the track; plywood behind."""
    k = Kit(); ad(k, name, facing(-w / 2, w / 2, v, y0, y0 + h), FRONT, max(3, round(w / 1.2)), 2, bulge=folds(5, 0.012, 1 / 3)); k.box('wood', -w / 2, w / 2, v + 0.004, v + 0.03, y0, y0 + h, 0xb7a68a, skip='n')
    return k.shade(reach=0.5, rays=14, strength=0.35)


def standing(name, w, h, y0):
    """A board on its own legs on the grass, stays behind it."""
    k = Kit(); ad(k, name, facing(-w / 2, w / 2, 0.0, y0, y0 + h), FRONT, max(2, round(w / 1.2)), 2, bulge=folds(9, 0.008, 1 / 3)); k.box('wood', -w / 2, w / 2, 0.004, 0.03, y0, y0 + h, 0xc3b397, skip='n'); n = max(2, round(w / 1.6) + 1)
    for i in range(n): u = -w / 2 + 0.12 + (w - 0.24) * i / (n - 1); k.box('wood', u - 0.045, u + 0.045, 0.03, 0.09, -0.3, y0 + h - 0.05, WOOD); k.bar('wood', (u, 0.09, y0 + h * 0.8), (u, 1.1, -0.1), 0.05, 0.07, dim(WOOD, 0.92))
    return k.shade(reach=0.9, rays=22, strength=0.55, ground=0.0)


def painted(name, w, h):
    """A mark painted on the grass, read from the track: white ground and the name."""
    k = Kit(); k.face('paint', [(-w / 2 - 0.35, -0.3, 0.05), (w / 2 + 0.35, -0.3, 0.05), (w / 2 + 0.35, h + 0.3, 0.05), (-w / 2 - 0.35, h + 0.3, 0.05)], 0xd9d8d3, (0, 0, 1))
    ad(k, name, lambda s, t: (w / 2 - w * s, h * t, 0.07), (0, 0, 1), 2, 2); return k


# ---------------------------------------------------------------- the footbridges
DECK, PARA = 5.1, 1.9


def pole(k, a, b, r=0.024, c=GALV, n=5): k.tube('metal', [a, b], r, c, n)


def deck(L=4.0, W=2.2):
    """Four metres of a bridge over the track (u across the track): cloth along both sides, planks, and under them the scaffold's truss.
    v from -W/2 to W/2, the way over it at DECK."""
    k = Kit(); q = random.Random(4)
    for s in (-1, 1): ad(k, 'cloth', (lambda a, t, s=s: (-s * -L / 2 * (1 - 2 * a) * (1 if s < 0 else 1) * (1 if s < 0 else -1) * -1, s * W / 2, DECK - 0.45 + (PARA + 0.45) * t)), (0, s, 0), 8, 3, bulge=folds(11 + s, 0.05, 0.25)); ad(k, 'cloth', (lambda a, t, s=s: (-L / 2 + L * a, s * (W / 2 - 0.03), DECK + PARA * t)), (0, -s, 0), 2, 1, col=0xd9dad8)
    for i in range(10): v = -W / 2 + 0.11 + 0.22 * i; k.face('wood', [(-L / 2, v - 0.1, DECK), (L / 2, v - 0.1, DECK), (L / 2, v + 0.1, DECK), (-L / 2, v + 0.1, DECK)], dim(0xb39c7d, q.uniform(0.85, 1.05)), (0, 0, 1))
    k.face('wood', [(-L / 2, -W / 2, DECK - 0.05), (L / 2, -W / 2, DECK - 0.05), (L / 2, W / 2, DECK - 0.05), (-L / 2, W / 2, DECK - 0.05)], 0x6f6354, (0, 0, -1)); return k.shade(reach=1.4, rays=24, strength=0.6)


def deckin(L=4.0, W=2.2):
    """The poles of that bay: rails, ledgers, diagonals."""
    k = Kit(); lo, hi = DECK - 0.42, DECK + PARA
    for s in (-1, 1):
        v = s * (W / 2 - 0.05)
        for y in (lo, DECK - 0.08, hi - 0.02): pole(k, (-L / 2, v, y), (L / 2, v, y))
        for i in range(4): u = -L / 2 + L * i / 4; pole(k, (u, v, lo), (u, v, hi)); pole(k, (u, v, lo if i % 2 else DECK - 0.08), (u + L / 4, v, DECK - 0.08 if i % 2 else lo), 0.018)
    for i in range(4): u = -L / 2 + L * i / 4; pole(k, (u, -W / 2, lo), (u, W / 2, lo)); pole(k, (u, -W / 2, DECK - 0.1), (u, W / 2, DECK - 0.1), 0.03)
    return k


def tower(U=2.4, W=2.2):
    """What the bridge stands on beside the wall: four lifts of scaffold, cloth down two of its sides."""
    k = Kit(); hi = DECK + PARA
    for u in (-U / 2, U / 2):
        for v in (-W / 2, W / 2): pole(k, (u, v, 0), (u, v, hi), 0.026, n=6); k.box('metal', u - 0.08, u + 0.08, v - 0.08, v + 0.08, 0, 0.02, STEEL)
    for y in (0.3, 2.0, 3.7, DECK - 0.1, DECK + 1.0, hi - 0.02):
        for v in (-W / 2, W / 2): pole(k, (-U / 2, v, y), (U / 2, v, y), 0.022)
        for u in (-U / 2, U / 2): pole(k, (u, -W / 2, y), (u, W / 2, y), 0.022)
    for j, (a, b) in enumerate(((0.3, 2.0), (2.0, 3.7), (3.7, DECK - 0.1))):
        for v in (-W / 2, W / 2): e = 1 if (j + (v > 0)) % 2 else -1; pole(k, (-e * U / 2, v, a), (e * U / 2, v, b), 0.018)
    k.face('wood', [(-U / 2, -W / 2, DECK), (U / 2, -W / 2, DECK), (U / 2, W / 2, DECK), (-U / 2, W / 2, DECK)], 0xa58f72, (0, 0, 1)); k.face('wood', [(-U / 2, -W / 2, DECK - 0.05), (U / 2, -W / 2, DECK - 0.05), (U / 2, W / 2, DECK - 0.05), (-U / 2, W / 2, DECK - 0.05)], 0x6f6354, (0, 0, -1))
    for s in (-1, 1): ad(k, 'cloth', (lambda a, t, s=s: (s * (-U / 2 + U * a), s * (W / 2 + 0.03), 1.1 + (hi - 1.1) * t)), (0, s, 0), 4, 6, bulge=folds(21 + s, 0.05, 0.5), cut=(0.1, 0.6, 0, 1))
    return k.shade(reach=1.6, rays=24, strength=0.6, ground=0.0)


def stairs(run=8.4, W=2.0, U0=0.0):
    """Down from the tower along u: treads, strings, the cloth going down with them (the white slope at each bridge's end)."""
    k = Kit(); n = 26; at = lambda i: (U0 + run * i / n, DECK * (1 - i / n)); q = random.Random(6)
    for i in range(n): (u0, y0), (u1, y1) = at(i), at(i + 1); k.face('wood', [(u0, -W / 2, y0 - 0.02), (u1 + 0.03, -W / 2, y0 - 0.02), (u1 + 0.03, W / 2, y0 - 0.02), (u0, W / 2, y0 - 0.02)], dim(0xb09a7c, q.uniform(0.88, 1.05)), (0, 0, 1)); k.face('wood', [(u1 + 0.03, -W / 2, y0 - 0.02), (u1 + 0.03, W / 2, y0 - 0.02), (u1 + 0.03, W / 2, y0 - 0.07), (u1 + 0.03, -W / 2, y0 - 0.07)], 0x7d6d58, (1, 0, 0))
    k.face('wood', [(U0, -W / 2, DECK - 0.2), (U0 + run, -W / 2, -0.12), (U0 + run, W / 2, -0.12), (U0, W / 2, DECK - 0.2)], 0x5f5548, (-0.4, 0, -1))
    for s in (-1, 1):
        g = lambda a, t, s=s: ((lambda x: (U0 + run * x, s * (W / 2 + 0.03), DECK * (1 - x) - 0.35 * (1 - x) + (1.45 + 0.3 * (1 - x)) * t))(a if s > 0 else 1 - a))
        ad(k, 'cloth', g, (0, s, 0), 10, 3, bulge=folds(31 + s, 0.05, 0.2)); ad(k, 'cloth', (lambda a, t, s=s: ((lambda x: (U0 + run * x, s * W / 2, DECK * (1 - x) + (1.1 + 0.3 * (1 - x)) * t))(1 - a if s > 0 else a))), (0, -s, 0), 4, 1, col=0xd9dad8)
        for i in (0, 7, 14, 20, 26): u, y = at(i); pole(k, (u, s * (W / 2 - 0.02), 0), (u, s * (W / 2 - 0.02), y + 1.4 - 0.25 * i / n), 0.024)
        pole(k, (U0, s * (W / 2 - 0.02), 1.6), (U0 + run * 0.62, s * (W / 2 - 0.02), 1.6), 0.02); pole(k, (U0, s * (W / 2 - 0.02), 0.2), (U0 + run * 0.27, s * (W / 2 - 0.02), DECK * 0.6), 0.018)
    return k.shade(reach=1.4, rays=22, strength=0.6, ground=0.0)


def band(name, w, h=1.5, y0=DECK + 0.05, W=2.2):
    """The bridge's name along its cloth, on the side the cars come from."""
    k = Kit(); ad(k, name, facing(-w / 2, w / 2, -W / 2 - 0.075, y0, y0 + h), FRONT, max(4, round(w / 0.7)), 3, bulge=folds(14, 0.03, 4 / max(8, round(w)))); return k


# ---------------------------------------------------------------- the stands
ROWS, DEEP, RISE, LOW, WIDE = 11, 0.78, 0.36, 1.25, 4.8


def stand():
    """Five metres of an open stand: rows of blue shells on boards over scaffold, a rail before and behind. Empty: nobody sits there."""
    k = Kit(); q = random.Random(12); h = WIDE / 2; n = 9; w = WIDE / n
    for r in range(ROWS):
        v, y = 0.9 + r * DEEP, LOW + r * RISE
        k.face('metal', [(-h, v - 0.2, y), (h, v - 0.2, y), (h, v + DEEP - 0.2, y), (-h, v + DEEP - 0.2, y)], dim(0x9b9d9e, q.uniform(0.92, 1.04)), (0, 0, 1)); k.face('metal', [(-h, v - 0.2, y - 0.06), (h, v - 0.2, y - 0.06), (h, v - 0.2, y), (-h, v - 0.2, y)], 0x6f7376, FRONT)
        for i in range(n):
            a, b = -h + w * i + 0.035, -h + w * (i + 1) - 0.035; c = dim(BLUE, q.uniform(0.86, 1.1)); s, t = v + 0.1, y + 0.4
            k.face('paint', [(a, s, t), (b, s, t), (b, s + 0.36, t - 0.03), (a, s + 0.36, t - 0.03)], c, (0, 0, 1)); k.face('paint', [(a, s, t), (b, s, t), (b, s + 0.02, t - 0.1), (a, s + 0.02, t - 0.1)], dim(c, 0.8), FRONT)
            k.face('paint', [(a, s + 0.36, t - 0.03), (b, s + 0.36, t - 0.03), (b, s + 0.44, t + 0.3), (a, s + 0.44, t + 0.3)], dim(c, 1.06), (0, -1, 0.25)); k.face('paint', [(a, s + 0.38, t - 0.03), (b, s + 0.38, t - 0.03), (b, s + 0.46, t + 0.3), (a, s + 0.46, t + 0.3)], dim(c, 0.7), BACK)
        k.box('metal', -h, h, v + 0.24, v + 0.3, y + 0.24, y + 0.3, 0x6c7074, skip='web')
    return k.shade(reach=0.7, rays=16, strength=0.6)


def standfar():
    k = Kit(); h = WIDE / 2
    for r in range(ROWS):
        v, y = 0.9 + r * DEEP, LOW + r * RISE; k.face('metal', [(-h, v - 0.2, y), (h, v - 0.2, y), (h, v + 0.35, y), (-h, v + 0.35, y)], 0x5c5f63, (0, 0, 1)); k.face('paint', [(-h, v + 0.1, y + 0.32), (h, v + 0.1, y + 0.32), (h, v + 0.52, y + 0.68), (-h, v + 0.52, y + 0.68)], dim(BLUE, 0.82), (0, -1, 1))
    return k


def standunder():
    """Its scaffold, its rails and the white cloth across its front and back."""
    k = Kit(); h = WIDE / 2; D = ROWS * DEEP; top = LOW + (ROWS - 1) * RISE
    for j, r in enumerate((0, 3, 6, 9, ROWS - 1)):
        v, y = 0.8 + r * DEEP, LOW + r * RISE
        for u in (-h, 0): pole(k, (u, v, 0), (u, v, y), 0.026)
        pole(k, (-h, v, max(0.4, y * 0.5)), (h, v, max(0.4, y * 0.5)), 0.02)
        if j: pole(k, (-h, v, 0.2), (0, v, y - 0.1), 0.018)
    for u in (-h, 0): pole(k, (u, 0.8, 0.3), (u, 0.8 + D - 0.3, top - 0.1), 0.022); pole(k, (u, 0.8, 0.4), (u, 0.8 + D - DEEP, 0.4), 0.02)
    for v, y in ((0.55, LOW), (0.8 + D, top)):
        for u in (-h, -h / 2, 0, h / 2): pole(k, (u, v, y - 0.1), (u, v, y + 1.1), 0.02)
        for q in (0.55, 1.1): pole(k, (-h, v, y + q), (h, v, y + q), 0.02)
    ad(k, 'cloth', facing(-h, h, 0.5, 0.05, LOW + 0.35), FRONT, 8, 2, bulge=folds(41, 0.03, 0.25)); ad(k, 'cloth', facing(h, -h, 0.9 + D, 0.9, top + 1.05), BACK, 8, 4, bulge=folds(42, 0.05, 0.25)); return k.shade(reach=1.0, rays=14, strength=0.45, ground=0.0)


# ---------------------------------------------------------------- tents
def marquee(W=10.0, L=5.0, eaves=2.7, ridge=4.6, col=WHITE):
    """Five metres of a long white tent (u along it): a roof sagging between its frames, walls of cloth to one side, open to the other."""
    k = Kit(); h = L / 2
    for s in (-1, 1): ad(k, 'cloth', (lambda a, t, s=s: (s * (-h + L * a), s * (W / 2 + 0.12) * (1 - t), eaves + (ridge - eaves) * t)), (0, s, W / 2 / (ridge - eaves)), 6, 5, col=col, bulge=lambda s_, t: -0.09 * math.sin(math.pi * s_) * math.sin(math.pi * t)); ad(k, 'cloth', (lambda a, t, s=s: (-s * (-h + L * a), s * W / 2 * (1 - t), eaves - 0.03 + (ridge - eaves) * t)), (0, -s, -W / 2 / (ridge - eaves)), 1, 1, col=0xc9cac8)
    for s in (-1, 1): ad(k, 'cloth', (lambda a, t, s=s: (s * (-h + L * a), s * (W / 2 + 0.13), eaves - 0.35 + 0.4 * t)), (0, s, 0), 4, 1, col=col, cut=(0, 1, 0.7, 1), bulge=folds(5, 0.02, 0.25))
    ad(k, 'cloth', (lambda a, t: (-h + L * a, W / 2, 0.03 + (eaves - 0.03) * t)), BACK, 6, 3, col=0xf4f4f2, bulge=folds(6, 0.05, 0.5)); ad(k, 'cloth', (lambda a, t: (h - L * a, W / 2 - 0.02, 0.03 + (eaves - 0.03) * t)), FRONT, 1, 1, col=0xb9bab8)
    for s in (-1, 1): k.box('metal', -h - 0.05, -h + 0.05, s * W / 2 - 0.06, s * W / 2 + 0.06, 0, eaves, 0xc4c8ca); k.bar('metal', (-h, s * W / 2, eaves), (-h, 0, ridge), 0.08, 0.12, 0xc4c8ca)
    return k.shade(reach=2.0, rays=22, strength=0.5, ground=0.0)


def gable(W=10.0, eaves=2.7, ridge=4.6):
    """Its end wall."""
    k = Kit(); lay = lambda a: ridge - abs(2 * a - 1) * (ridge - eaves); ad(k, 'cloth', lambda a, t: (0.0, W / 2 - W * a, 0.03 + (lay(a) - 0.03) * t), (1, 0, 0), 8, 3, bulge=folds(7, 0.05, 0.25)); ad(k, 'cloth', lambda a, t: (-0.02, -W / 2 + W * a, 0.03 + (lay(a) - 0.03) * t), (-1, 0, 0), 4, 1, col=0xc4c5c3); return k.shade(reach=1.0, rays=14, strength=0.35, ground=0.0)


def popup(fn, c): k = Kit(); life(k, fn, c, GALV); return shaded(k, 1.4, 0.6)


# ---------------------------------------------------------------- the big screen, the gantry, the lights
def vision(W=7.2, H=4.85, y0=3.2):
    """The big screen on its scaffold: a deep dark box, its picture alight, its maker's name over it."""
    k = Kit(); h = W / 2; k.box('metal', -h - 0.25, h + 0.25, 0.0, 1.1, y0 - 0.25, y0 + H + 0.95, 0x43464e, skip='n')
    ad(k, 'screen', facing(-h, h, 0.05, y0, y0 + H), FRONT, part='adslit')
    ad(k, 'vision', facing(-h - 0.25, h + 0.25, -0.02, y0 + H + 0.12, y0 + H + 0.95), FRONT, 4, 1)
    for a, b, c, d in ((-h - 0.25, h + 0.25, y0 - 0.25, y0), (-h - 0.25, h + 0.25, y0 + H, y0 + H + 0.12), (-h - 0.25, -h, y0, y0 + H), (h, h + 0.25, y0, y0 + H)): k.face('metal', [(a, 0, c), (b, 0, c), (b, 0, d), (a, 0, d)], 0x33363d, FRONT)
    for i in range(5):
        u = -h + W * i / 4
        for v in (0.1, 1.0, 2.6): pole(k, (u, v, 0), (u, v, y0 - 0.25 if v < 2 else y0 + H * 0.5), 0.03)
        pole(k, (u, 2.6, y0 + H * 0.5), (u, 1.05, y0 + H * 0.7), 0.024); pole(k, (u, 2.6, 0.2), (u, 0.1, y0 - 0.4), 0.02)
        if i < 4: pole(k, (u, 0.1, 0.2 if i % 2 else y0 - 0.4), (u + W / 4, 0.1, y0 - 0.4 if i % 2 else 0.2), 0.02)
    for y in (0.3, 1.7, y0 - 0.35):
        for v in (0.1, 2.6): pole(k, (-h, v, y), (h, v, y), 0.022)
    for s in (-1, 1): k.box('concrete', s * 2.4 - 0.6, s * 2.4 + 0.6, 1.5, 2.4, 0, 0.6, CONC)
    return k.shade(reach=1.6, rays=22, strength=0.6, ground=0.0)


def lattice(L=4.0, h=0.9, w=0.6, y=6.1):
    """Four metres of the lattice beam that carried the Poseidon banner over Soernaisten rantatie."""
    k = Kit(); truss(k, (-L / 2, 0, y), (L / 2, 0, y), w, h, 1.0, r=0.035, col=GALV, thin=0.016); return k


def leg(H=6.5):
    k = Kit(); truss(k, (0, 0, 0.05), (0, 0, H), 0.55, 0.55, 0.95, r=0.035, col=GALV, thin=0.016, up=(1, 0, 0)); k.box('concrete', -0.7, 0.7, -0.7, 0.7, 0, 0.45, CONC); return k.shade(reach=0.8, rays=16, strength=0.5, ground=0.0)


def sign(name, w, h, y0): k = Kit(); ad(k, name, facing(-w / 2, w / 2, -0.34, y0, y0 + h), FRONT, max(4, round(w)), 2, bulge=folds(15, 0.03, 0.25)); ad(k, 'cloth', lambda a, t: (-w / 2 + w * a, -0.32, y0 + h * t), BACK, 2, 1, col=0xc9cac8); return k


def lampboard():
    """The black board of lamps by the last corner, a yellow box beside it."""
    k = Kit(); k.box('metal', -0.62, 0.62, 0.0, 0.1, 1.2, 2.2, 0x1d1e22, skip='')
    for i in range(7):
        for j in range(5): y = 1.32 + 0.19 * j; u = -0.51 + 0.17 * i; P = [(u + 0.05 * math.cos(a), -0.006, y + 0.05 * math.sin(a)) for a in (0.4, 1.45, 2.5, 3.54, 4.59, 5.64)]; [k.face('paint', [P[0], P[m], P[m + 1]], 0x6d6a55, FRONT) for m in range(1, 5)]
    for u in (-0.5, 0.5): k.tube('metal', [(u, 0.08, 0), (u, 0.08, 2.1)], 0.025, STEEL, 5)
    rbox(k, 'paint', 0.85, 1.75, 0.0, 0.7, 1.15, 2.1, YELLOW, 0.05); k.box('metal', 0.95, 1.65, 0.1, 0.6, 0, 1.15, STEEL); return k.shade(reach=0.7, rays=20, strength=0.6, ground=0.0)


def startlights():
    """The start's lamps: three over two, on a mast that leans over the wall; what is lit is the game's own."""
    k = Kit(); k.tube('metal', [(0, 0.6, 0), (0, 0.6, 5.6), (0, 0.45, 5.9), (0, -1.5, 6.0)], 0.06, GALV, 8); k.box('concrete', -0.5, 0.5, 0.15, 1.05, 0, 0.5, CONC); q = [(-0.45, 5.35), (0, 5.35), (0.45, 5.35), (-0.225 + 0.225, 4.85), (0.45, 4.85)]
    for u, y in q:
        k.box('metal', u - 0.215, u + 0.215, -1.75, -1.45, y - 0.24, y + 0.24, 0x1b1c20, skip=''); red = y > 5
        P = [(u + 0.15 * math.cos(a * 0.785), -1.756, y + 0.15 * math.sin(a * 0.785)) for a in range(8)]; [k.face('paint', [P[0], P[m], P[m + 1]], 0x6a2320 if red else 0x223a2a, FRONT) for m in range(1, 7)]
        k.face('metal', [(u - 0.19, -1.75, y + 0.2), (u + 0.19, -1.75, y + 0.2), (u + 0.15, -1.98, y + 0.14), (u - 0.15, -1.98, y + 0.14)], 0x26272c, (0, 0, 1)); k.face('metal', [(u - 0.19, -1.75, y + 0.197), (u + 0.19, -1.75, y + 0.197), (u + 0.15, -1.98, y + 0.137), (u - 0.15, -1.98, y + 0.137)], 0x101114, (0, 0, -1))
    k.bar('metal', (-0.66, -1.42, 5.62), (0.66, -1.42, 5.62), 0.05, 0.05, GALV); return k.shade(reach=0.9, rays=20, strength=0.55, ground=0.0)


# ---------------------------------------------------------------- small things
def cone(): k = Kit(); k.box('paint', -0.2, 0.2, -0.2, 0.2, 0, 0.035, ORANGE); k.lathe('paint', 0, 0, [(0.145, 0.035), (0.108, 0.22)], ORANGE, 10, cap=False); k.lathe('paint', 0, 0, [(0.108, 0.22), (0.076, 0.38)], 0xe8e6e0, 10, cap=False); k.lathe('paint', 0, 0, [(0.076, 0.38), (0.032, 0.6)], ORANGE, 10, cap=True); return k.shade(reach=0.3, rays=16, strength=0.5, ground=0.0)


def bottle():
    """The tall yellow bottle of air by the ice cream, 6 m."""
    k = Kit(); k.lathe('paint', 0, 0, [(1.0, 0), (1.12, 0.3), (1.15, 1.8), (1.12, 3.2), (0.95, 3.9), (0.55, 4.5), (0.4, 4.9), (0.38, 5.7)], YELLOW, 16, cap=False); k.lathe('paint', 0, 0, [(0.46, 5.7), (0.47, 6.1), (0.4, 6.2)], RED, 14); k.lathe('paint', 0, 0, [(1.165, 1.2), (1.175, 1.8), (1.155, 2.5)], 0xe9e6da, 16, cap=False); return k.shade(reach=1.0, rays=16, strength=0.45, ground=0.0)


def wheels(k, us, v, r=0.5, w=0.34, rim=0xb9bcc0):
    for u in us:
        for s in (-1, 1):
            c = s * v; n = 14; P = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
            for i in range(n):
                a, b = P[i], P[(i + 1) % n]; k._smooth('paint', [(u + r * a[0], c - w / 2, r + r * a[1]), (u + r * b[0], c - w / 2, r + r * b[1]), (u + r * b[0], c + w / 2, r + r * b[1]), (u + r * a[0], c + w / 2, r + r * a[1])], [(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], 0, b[1]), (a[0], 0, a[1])], [parts.soft(0x2c2d31)] * 4)
                o = c + s * w / 2; k.face('paint', [(u + r * a[0], o, r + r * a[1]), (u + r * b[0], o, r + r * b[1]), (u + r * 0.58 * b[0], o, r + r * 0.58 * b[1]), (u + r * 0.58 * a[0], o, r + r * 0.58 * a[1])], 0x303136, (0, s, 0)); k.face('paint', [(u + r * 0.58 * a[0], o, r + r * 0.58 * a[1]), (u + r * 0.58 * b[0], o, r + r * 0.58 * b[1]), (u, o - s * 0.08, r)], dim(rim, 0.75), (0, s, 0))


def cab(k, u0, col, H=2.95, L=2.1, W=2.45):
    """A lorry's cab over its engine, its nose at u0 + L."""
    h = W / 2; u1 = u0 + L; prof = [(u0, 0.75), (u1 - 0.04, 0.55), (u1, 1.0), (u1 - 0.02, 1.65), (u1 - 0.3, 2.65), (u1 - 0.55, H), (u0 + 0.1, H), (u0, H - 0.1)]
    for a, b in zip(prof, prof[1:] + prof[:1]):
        n = (b[1] - a[1], 0, -(b[0] - a[0])); n = n if (a[0] + b[0]) / 2 - (u0 + L / 2) * 1.0 == 0 or n[0] * ((a[0] + b[0]) / 2 - (u0 + L / 2)) + n[2] * ((a[1] + b[1]) / 2 - 1.75) > 0 else (-n[0], 0, -n[2]); k.face('paint', [(a[0], -h, a[1]), (a[0], h, a[1]), (b[0], h, b[1]), (b[0], -h, b[1])], col, n)
    for s in (-1, 1): [k.face('paint', [(prof[0][0], s * h, prof[0][1]), (prof[i][0], s * h, prof[i][1]), (prof[i + 1][0], s * h, prof[i + 1][1])], col, (0, s, 0)) for i in range(1, len(prof) - 1)]; k.face('glass', [(u0 + 0.55, s * (h + 0.006), 1.75), (u1 - 0.16, s * (h + 0.006), 1.72), (u1 - 0.37, s * (h + 0.006), 2.5), (u0 + 0.6, s * (h + 0.006), 2.5)], 0x2e3a46, (0, s, 0)); k.box('paint', u1 - 0.2, u1 - 0.02, s * (h + 0.05), s * (h + 0.27), 1.7, 2.35, BLACK)
    k.face('glass', [(u1 + 0.0, -h + 0.13, 1.72), (u1 + 0.0, h - 0.13, 1.72), (u1 - 0.262, h - 0.2, 2.56), (u1 - 0.262, -h + 0.2, 2.56)], 0x2e3a46, (1, 0, 0.3)); k.box('paint', u1 - 0.2, u1 + 0.05, -h, h, 0.4, 0.85, 0x3a3b40); k.box('paint', u1 - 0.02, u1 + 0.012, -0.75, 0.75, 1.0, 1.5, dim(col, 0.45), skip='w')
    for s in (-1, 1): k.box('paint', u1 + 0.04, u1 + 0.06, s * 0.95 - 0.2, s * 0.95 + 0.2, 0.55, 0.75, 0xdfe2e4, skip='w')


def lorry(col, side):
    """A team's lorry: a smooth box trailer behind its cab, an awning rolled along its roof."""
    k = Kit(); h = 1.24; k.box('paint', -8.0, 5.3, -h, h, 1.15, 3.95, side, skip=''); k.box('paint', -7.9, 5.2, -h + 0.15, h - 0.15, 0.85, 1.15, 0x33343a); k.box('paint', -8.02, 5.32, -h - 0.02, h + 0.02, 1.13, 1.45, col, skip='bt'); k.box('paint', -8.02, 5.32, -h - 0.02, h + 0.02, 3.72, 3.97, col, skip='b')
    k.tube('paint', [(-7.4, -h - 0.12, 3.8), (4.6, -h - 0.12, 3.8)], 0.1, 0xe4e4e0, 8); cab(k, 5.75, col); k.box('paint', 5.0, 7.7, -0.45, 0.45, 0.6, 0.95, 0x2b2c30); wheels(k, (-6.2, -4.9, -3.6, 5.1, 7.05), 1.05)
    for i in range(3): k.box('paint', -8.06, -8.0, -1.0 + 0.95 * i - 0.02, -1.0 + 0.95 * i + 0.02, 1.2, 3.9, STEEL)
    for s in (-1, 1): k.box('paint', -2.4, 3.4, s * (h - 0.05), s * h, 0.55, 1.1, 0xb9bcbf)
    return shaded(k, 1.6, 0.6)


def crane():
    """The red and white mobile crane that stood behind the wall at Lautatarhankatu, its boom up."""
    k = Kit(); RD = 0xb23a32; k.box('paint', -5.2, 4.8, -1.25, 1.25, 0.85, 1.45, RD); k.box('paint', -5.3, -4.4, -1.3, 1.3, 0.5, 1.7, RD); cab(k, 4.4, RD, H=2.6, L=1.8); wheels(k, (-3.9, -2.6, 1.6, 3.0, 5.4), 1.05, 0.56, 0.42, 0xb5483e)
    for u in (-4.6, 0.2):
        for s in (-1, 1): k.box('paint', u - 0.18, u + 0.18, s * 1.2, s * 2.6, 0.75, 1.05, 0xe0dcd4); k.box('paint', u - 0.08, u + 0.08, s * 2.5 - 0.08, s * 2.5 + 0.08, 0.12, 1.1, STEEL); k.box('paint', u - 0.35, u + 0.35, s * 2.5 - 0.35, s * 2.5 + 0.35, 0.0, 0.12, 0x5c5550)
    k.box('paint', -3.6, 0.6, -1.0, 1.0, 1.6, 2.7, 0xe4e1da); k.box('paint', -4.4, -3.3, -1.25, 1.25, 1.6, 2.9, 0x55585f); k.box('paint', 0.0, 1.5, 0.5, 1.35, 1.65, 3.2, 0xe4e1da)
    k.box('glass', 0.1, 1.52, 0.55, 1.36, 2.3, 3.05, 0x2e3a46, skip='bt'); a, b = Vector((-2.2, -0.1, 2.5)), Vector((6.8, -0.1, 14.5)); d = b - a
    for i, (s0, s1, w, c) in enumerate(((0, 0.4, 0.78, RD), (0.38, 0.7, 0.62, 0xe4e1da), (0.68, 1.0, 0.48, 0xe4e1da))): k.bar('paint', tuple(a + d * s0), tuple(a + d * s1), w, w * 1.15, c)
    k.tube('metal', [(-0.4, -0.1, 2.3), tuple(a + d * 0.36)], 0.13, 0xc2c6ca, 8); e = b + Vector((0.25, 0, 0.1)); k.tube('metal', [tuple(e), (e.x, e.y, 9.4)], 0.02, 0x2a2b30, 4); k.box('paint', e.x - 0.22, e.x + 0.22, e.y - 0.16, e.y + 0.16, 8.5, 9.4, ORANGE, skip='')
    for i in range(3): k.box('paint', e.x - 0.225, e.x + 0.225, e.y - 0.165, e.y + 0.165, 8.62 + 0.27 * i, 8.75 + 0.27 * i, 0x222327, skip='bt')
    k.tube('metal', [(e.x, e.y, 8.5), (e.x, e.y, 8.25), (e.x + 0.12, e.y, 8.12), (e.x + 0.02, e.y, 8.0), (e.x - 0.1, e.y, 8.08)], 0.035, 0x4a4b50, 6); return shaded(k, 1.8, 0.6)


def cart():
    """The little white utility cart that stood on the grass by the stand."""
    k = Kit(); k.box('paint', -1.3, 0.35, -0.62, 0.62, 0.42, 1.0, 0xe6e6e2); k.box('paint', 0.35, 1.35, -0.6, 0.6, 0.36, 0.8, 0xe6e6e2); k.box('paint', -0.35, 0.95, -0.64, 0.64, 1.78, 1.86, 0xe9e9e5, skip=''); wheels(k, (-0.85, 0.95), 0.52, 0.25, 0.18, 0xd0d2d4)
    for u in (-0.3, 0.9):
        for s in (-1, 1): k.tube('paint', [(u + (0.18 if u > 0 else 0), s * 0.58, 0.8), (u, s * 0.6, 1.8)], 0.022, 0x3a3b40, 5)
    k.box('paint', -0.2, 0.25, -0.5, 0.5, 0.8, 0.95, 0x33343a); k.box('paint', -0.3, -0.18, -0.5, 0.5, 0.9, 1.35, 0x33343a); k.box('glass', 1.0, 1.02, -0.5, 0.5, 0.85, 1.6, 0x5b6a74, skip=''); return shaded(k, 0.8, 0.6)


def models():
    return dict(slab=lambda: slab(1), slabb=lambda: slab(5), slabfar=slabfar, fence=fence, hoard=hoard, planks=planks, stacky=lambda: stack((0.02, 0.24), 1), stackb=lambda: stack((0.53, 0.75), 4), stackyfar=lambda: stackfar(0xc9ab46), stackbfar=lambda: stackfar(0x2e2e33), onetyre=onetyre,
                wanders=lambda: onwall('anders', 4.7), wd2=lambda: onwall('d2row', 3.15), wpartek=lambda: onwall('partek', 3.1), werics=lambda: onwall('erics', 6.6), wsmall=lambda: onwall('small', 2.2),
                wandersG=lambda: onwall('andersG', 4.7), wsmallG=lambda: onwall('smallG', 2.2), handersG=lambda: hung('andersG', 6.2, 1.19, 1.62), sandersG=lambda: standing('andersG', 6.0, 1.15, 0.5), bandersG=lambda: band('andersG', 7.8),
                handers=lambda: hung('anders', 6.2, 1.19, 1.62), hd2=lambda: hung('d2big', 5.4, 2.66, 2.0, 0.5), hd2row=lambda: hung('d2row', 4.6, 1.4, 1.6), herics=lambda: hung('erics', 8.0, 1.16, 1.7),
                sanders=lambda: standing('anders', 6.0, 1.15, 0.5), sd2=lambda: standing('d2row', 3.6, 1.1, 0.5), gd2=lambda: painted('d2big', 5.0, 3.4), spartek=lambda: standing('partek', 3.0, 0.92, 0.5),
                deck=deck, deckin=deckin, tower=tower, stairs=stairs, banders=lambda: band('anders', 7.8), berics=lambda: band('erics', 10.4), bd2=lambda: band('d2row', 4.9),
                stand=stand, standfar=standfar, standunder=standunder, marquee=marquee, gable=gable, tentblue=lambda: popup(LF.tent3, 0x4a78b4), tentyellow=lambda: popup(LF.tent3, 0xe2c056), tentwhite=lambda: popup(LF.tent3, 0xe9eae6), tentlong=lambda: popup(LF.tent6, 0xe9eae6), tentred=lambda: popup(LF.tent6, 0xb9443c),
                vision=vision, lattice=lattice, leg=leg, sposeidon=lambda: sign('poseidon', 15.6, 1.4, 5.35), lampboard=lampboard, startlights=startlights, cone=cone, bottle=bottle,
                lorrya=lambda: lorry(NAVY, 0x33457c), lorryb=lambda: lorry(0xd8d9d6, 0xe6e6e2), lorryc=lambda: lorry(0xb9443c, 0xe6e4de), crane=crane, cart=cart)


if __name__ == '__main__':
    M = {}
    for n, f in models().items():
        if ONLY and n not in ONLY: continue
        k = f(); M[n] = k; print(f'{n:12s} {sum(len(q.p) - 2 for q in k.f):6d} triangles  {sorted({q.part for q in k.f})}', flush=True)
    write('thunder' if not ONLY else 'thunder-look', M)
