"""What stands round Vantaa's kart track, made in Blender (Martin, 24 Dec 2026: "It has elevation changes and nice scenery and also quite a
lot of trackside elements ... Build again everything in blender").

    /path/to/python-with-bpy tools/hel/vantaa/blender/things.py [small] [houses]        # half a minute each

-> public/data/hel/bake/vantaa.bin (small things, set down as copies) and vantaahouses.bin (one of each, in a frame of its own: u along
its front, v out to the track, y up from its floor). Where each stands is src/world/hel/vantaathings.json (../things.py). Looked up in
Martin's onboard video of September 2026 and the city's air photos of 2023 and 2026; none of them is in the repository. No people, no
firm's name.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
WHAT = [a for a in sys.argv[1:] if not a.startswith('-')] or ['small', 'houses']; sys.argv = sys.argv[:1]
sys.path.insert(0, os.path.join(ROOT, 'tools', 'rpl', 'blender'))
import tracks as T                                                # noqa: E402  (Rapla's paddock: its helpers and Ahvenisto's units)
import fk                                                         # noqa: E402
from tracks import LF, Kit, dim, hull, join, letters, lid, life, mixed, opening, parts, rbox, shaded, sheet, write      # noqa: E402

parts.OUT = os.path.join(ROOT, 'public', 'data', 'hel', 'bake')
parts.hold(0.45)                                                  # (the containers and kerbs keep most of their real colour)
R = random.Random(2026)
WHITE, BLACK, STEEL, RED = 0xe6e8e6, 0x292a30, 0x9aa1a8, 0xb8322e
BLUE, SKY, ORANGE, GREY = 0x2f6d9e, 0x3f97cf, 0xc0583a, 0x8f959b
WOOD, PLANK, CLAP = 0xa89a88, 0x8d8a84, 0x6b4438
RUB, DUST = 0x33353b, 0x8a857b


# ---------------------------------------------------------------- tyres
def stack(n=5, m=16, seed=1, r=0.31, h=0.2, low=False):
    """Car tyres lying one on another, n high: each a little off the one under it, its tread in blocks, its wall dull and ringed, dust on
    what lies upward, the top one's throat full of leaves and old rain."""
    k = Kit(); q = random.Random(seed); soft = parts.soft
    for i in range(n):
        cu, cv = (0.0, 0.0) if i == 0 else (q.uniform(-0.022, 0.022), q.uniform(-0.022, 0.022)); y = i * h; top = i == n - 1; own = q.uniform(0.86, 1.16); g = q.uniform(0.1, 0.4); rr = r * q.uniform(0.965, 1.0); turn = q.uniform(0, 6.28)
        # (radius, height, dust, darkness)
        P = [(rr - 0.055, y - 0.012 * (i > 0), 0.05, 0.4), (rr - 0.018, y + 0.026, 0.1, 0.7), (rr, y + 0.052, 0.15, 1.0), (rr, y + h - 0.052, 0.22, 1.0), (rr - 0.018, y + h - 0.026, 0.45, 1.0), (rr - 0.055, y + h - 0.004, 0.6, 0.95)]
        if low: P = [(rr - 0.05, y - 0.012 * (i > 0), 0.05, 0.4), (rr, y + 0.05, 0.12, 0.95), (rr, y + h - 0.05, 0.25, 1.0), (rr - 0.05, y + h - 0.004, 0.6, 0.95)]
        P += [(rr - 0.1, y + h, 0.5, 0.8), (0.19, y + h - 0.012, 0.35, 0.6), (0.17, y + h - 0.05, 0.1, 0.3)] if top else [(rr - 0.12, y + h - 0.012, 0.3, 0.4)]
        N = []
        for a in range(len(P)):
            s = [0.0, 0.0]
            for b, c in ((a - 1, a), (a, a + 1)):
                if b < 0 or c >= len(P): continue
                dr, dh = P[c][0] - P[b][0], P[c][1] - P[b][1]; l = math.hypot(dr, dh) or 1; s[0] += dh / l; s[1] -= dr / l
            l = math.hypot(*s) or 1; N.append((s[0] / l, s[1] / l))
        for a in range(len(P) - 1):
            tread = a == (1 if low else 2)
            for j in range(m):
                t0, t1 = turn + 2 * math.pi * j / m, turn + 2 * math.pi * (j + 1) / m
                f = lambda p, t: (cu + p[0] * math.cos(t), cv + p[0] * math.sin(t), p[1])
                w = lambda p: soft(mixed(dim(RUB, own * p[3] * (0.66 if tread and j % 2 else 1.0)), DUST, min(0.8, p[2] * (0.5 + g) + q.uniform(-0.05, 0.05))))
                k._smooth('paint', [f(P[a], t0), f(P[a], t1), f(P[a + 1], t1), f(P[a + 1], t0)], [(N[a][0] * math.cos(t0), N[a][0] * math.sin(t0), N[a][1]), (N[a][0] * math.cos(t1), N[a][0] * math.sin(t1), N[a][1]), (N[a + 1][0] * math.cos(t1), N[a + 1][0] * math.sin(t1), N[a + 1][1]), (N[a + 1][0] * math.cos(t0), N[a + 1][0] * math.sin(t0), N[a + 1][1])], [w(P[a]), w(P[a]), w(P[a + 1]), w(P[a + 1])])
        if top:
            for j in range(m):
                t0, t1 = turn + 2 * math.pi * j / m, turn + 2 * math.pi * (j + 1) / m; p = P[-1]
                k.face('paint', [(cu + p[0] * math.cos(t0), cv + p[0] * math.sin(t0), p[1]), (cu + p[0] * math.cos(t1), cv + p[0] * math.sin(t1), p[1]), (cu, cv, p[1] - 0.02)], mixed(0x4b4636, 0x6d6a42, q.random()), (0, 0, 1))
    return k.shade(reach=0.45, rays=30, strength=0.75, ground=0.0)


def stackfar(n=5, m=7, r=0.305, h=0.2):
    """The same stack from some 25 m on: seven sides, a groove between two tyres as a line of shade."""
    k = Kit()
    for i in range(n):
        y = i * h; P = [(r - 0.05, y), (r, y + h * 0.36), (r - 0.05, y + h)]
        for (r0, y0), (r1, y1), c0, c1 in ((P[0], P[1], 0.45, 1.1), (P[1], P[2], 1.1, 0.75)):
            for j in range(m):
                t0, t1 = 2 * math.pi * j / m, 2 * math.pi * (j + 1) / m; f = lambda r, y, t: (r * math.cos(t), r * math.sin(t), y); nr = lambda t: (math.cos(t), math.sin(t), 0.0)
                a, b = parts.soft(mixed(dim(RUB, c0), DUST, 0.1)), parts.soft(mixed(dim(RUB, c1), DUST, 0.2))
                k._smooth('paint', [f(r0, y0, t0), f(r0, y0, t1), f(r1, y1, t1), f(r1, y1, t0)], [nr(t0), nr(t1), nr(t1), nr(t0)], [a, a, b, b])
    f = lambda t: ((r - 0.05) * math.cos(t), (r - 0.05) * math.sin(t), n * h)
    for j in range(m): k.face('paint', [f(2 * math.pi * j / m), f(2 * math.pi * (j + 1) / m), (0, 0, n * h - 0.12)], mixed(RUB, 0x5c5848, 0.45), (0, 0, 1))
    return k


def column(n=5, m=5, r=0.3, h=0.2):
    """And from some 70 m on: a post of five sides, darker at its foot."""
    k = Kit(); f = lambda t, y: (r * math.cos(t), r * math.sin(t), y)
    for j in range(m):
        t0, t1 = 2 * math.pi * j / m, 2 * math.pi * (j + 1) / m; a, b = parts.soft(dim(RUB, 0.66)), parts.soft(mixed(RUB, DUST, 0.16)); nr = lambda t: (math.cos(t), math.sin(t), 0.0)
        k._smooth('paint', [f(t0, 0), f(t1, 0), f(t1, n * h), f(t0, n * h)], [nr(t0), nr(t1), nr(t1), nr(t0)], [a, a, b, b]); k.face('paint', [f(t0, n * h), f(t1, n * h), (0, 0, n * h - 0.06)], mixed(RUB, 0x5c5848, 0.35), (0, 0, 1))
    return k


def lying(r=0.5, w=0.27, m=20, seed=2, low=False, both=False):
    """A lorry's tyre lying flat, sunk a little, gravel and grass in its middle: the rows of them in the run-offs."""
    k = Kit(); q = random.Random(seed); m = 11 if low else m; soft = parts.soft
    P = [(r - 0.05, 0.0, 0.05, 0.5), (r, 0.05, 0.2, 0.9), (r, w - 0.06, 0.3, 1.0), (r - 0.04, w - 0.01, 0.6, 1.0), (r - 0.13, w, 0.55, 0.95), (0.3, w - 0.03, 0.4, 0.7), (0.275, w - 0.12, 0.1, 0.35)]
    if low: P = [P[0], P[2], P[4], P[6]]
    for a in range(len(P) - 1):
        for j in range(m):
            t0, t1 = 2 * math.pi * j / m, 2 * math.pi * (j + 1) / m; f = lambda p, t: (p[0] * math.cos(t), p[0] * math.sin(t), p[1]); dr, dh = P[a + 1][0] - P[a][0], P[a + 1][1] - P[a][1]; l = math.hypot(dr, dh); n = lambda t: (dh / l * math.cos(t), dh / l * math.sin(t), -dr / l)
            w_ = lambda p: soft(mixed(dim(RUB, p[3] * (0.72 if not low and a in (0, 1) and j % 2 else 1.0)), DUST, max(0, min(0.8, p[2] + q.uniform(-0.12, 0.12)))))
            k._smooth('paint', [f(P[a], t0), f(P[a], t1), f(P[a + 1], t1), f(P[a + 1], t0)], [n(t0), n(t1), n(t1), n(t0)], [w_(P[a]), w_(P[a]), w_(P[a + 1]), w_(P[a + 1])])
    for j in range(m): t0, t1 = 2 * math.pi * j / m, 2 * math.pi * (j + 1) / m; k.face('paint', [(0.28 * math.cos(t0), 0.28 * math.sin(t0), w - 0.121), (0.28 * math.cos(t1), 0.28 * math.sin(t1), w - 0.121), (0, 0, w - 0.1)], 0x232428 if both else mixed(0x8d8674, 0x6f7a48, q.random()), (0, 0, 1))
    if both:                                                      # (thrown down on its side or its back: the other wall too)
        for f in list(k.f):
            if max(p[1] for p in f.p) > w * 0.5 and all(p[1] > w * 0.4 for p in f.p): k.f.append(parts.Face(f.part, [(p[0], w - p[1], p[2]) for p in reversed(f.p)], list(reversed(f.c)) if isinstance(f.c, list) else f.c, (f.n[0], -f.n[1], f.n[2]), [(n[0], -n[1], n[2]) for n in reversed(f.smooth)] if f.smooth else None))
        return k
    return k.shade(reach=0.5, rays=26, strength=0.7, ground=-0.02)


def heap():
    """The heap of big tyres thrown down in the gap of the wall by the start."""
    k = Kit(); q = random.Random(12); big = lying(0.52, 0.3, 14, 5, both=True)
    import mathutils
    for i, (u, v, y, ax, ay, tn, s) in enumerate(((-0.7, 0.1, 0.0, 0.08, 0.05, 0.4, 1), (0.45, 0.2, 0.0, -0.06, 0.1, 1.1, 1.05), (0.0, -0.75, 0.0, 0.1, -0.05, 2.0, 0.9), (-0.15, 0.1, 0.32, 0.3, -0.22, 0.2, 1), (1.15, -0.35, 0.42, 1.25, 0.2, 0.9, 1), (-1.35, -0.3, 0.45, 1.32, 0.0, -0.8, 0.95), (0.3, -0.5, 0.36, -0.35, 0.3, 0.0, 0.9), (0.05, -0.1, 0.72, 0.5, 0.4, 1.4, 0.85))):
        M = mathutils.Euler((ax, tn, ay), 'YXZ').to_matrix(); at = mathutils.Vector((u, y, v))
        for f in big.f: k.f.append(parts.Face(f.part, [tuple(M @ (mathutils.Vector(p) * s) + at) for p in f.p], f.c, tuple(M @ mathutils.Vector(f.n)), [tuple(M @ mathutils.Vector(n)) for n in f.smooth] if f.smooth else None))
    return k.shade(reach=0.8, rays=24, strength=0.6, ground=0.0)


# ---------------------------------------------------------------- the blocks along the pit lane, the posts, the masts
def block(col, seed, L=1.68, low=False):
    """One of the red and white concrete blocks, 60 cm high, wider at its foot: paint rubbed off its edges, black tyre marks low on it."""
    k = Kit(); q = random.Random(seed); prof = [(0.2, 0.0), (0.2, 0.09), (0.15, 0.17), (0.125, 0.55), (0.105, 0.585)]; n = 1 if low else 7; C = 0xb9b3a8
    prof = [prof[0], prof[1], prof[3], prof[4]] if low else prof; W = [[q.random() for _ in range(9)] for _ in range(6)]
    def tone(u, v, y):
        i = (u / L + 0.5) * 7; j = y * 8; a = W[min(5, int(j))][min(8, int(i + 0.5))]; c = mixed(dim(col, 0.9 + 0.16 * a), C, 0.55 if a > 0.86 else 0.12 * a)
        return mixed(c, 0x3a3a3f, max(0, 0.5 - abs(y - 0.2) * 2.6) * (0.35 + 0.6 * a))
    for s in (-1, 1):
        for (v0, y0), (v1, y1) in zip(prof, prof[1:]):
            for i in range(n): a, b = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n; k.face('concrete', [(a, s * v0, y0), (b, s * v0, y0), (b, s * v1, y1), (a, s * v1, y1)], tone, (0, s * (y1 - y0), v0 - v1))
        k.face('concrete', [(s * L / 2, v, y) for v, y in prof] + [], tone, (s, 0, 0)) if len(prof) <= 4 else [k.face('concrete', [(s * L / 2, -v0, y0), (s * L / 2, v0, y0), (s * L / 2, v1, y1), (s * L / 2, -v1, y1)], tone, (s, 0, 0)) for (v0, y0), (v1, y1) in zip(prof, prof[1:])]
    for i in range(n): a, b = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n; k.face('concrete', [(a, -0.105, 0.585), (b, -0.105, 0.585), (b, 0.105, 0.585), (a, 0.105, 0.585)], lambda u, v, y: mixed(col, C, 0.2 + 0.25 * W[1][min(8, int((u / L + 0.5) * 7 + 0.5))]), (0, 0, 1))
    if not low:
        for a in (-0.45, 0.45): k.box('concrete', a - 0.11, a + 0.11, -0.203, 0.203, 0.0, 0.07, 0x26262a, skip='tb')       # (the lifting fork's slots)
    return k.shade(reach=0.5, rays=24, strength=0.55, ground=0.0)


def hut(low=False):
    """A marshal's post: a flat roof of sheet on four white posts, 2.4 m up, a shelf at the front, a flag's pipe, a fire bottle, a stool."""
    k = Kit(); w, d = 0.95, 0.78; W2 = 0xdcdcd6
    for a in (-w, w):
        for b in (-d, d): y1 = 2.42 + 0.06 * b; k.box('plaster', a - 0.05, a + 0.05, b - 0.05, b + 0.05, -0.3, y1, W2, skip='b')
    for b in (-d, d): k.box('wood', -w - 0.36, w + 0.36, b - 0.035, b + 0.035, 2.36 + 0.06 * b, 2.5 + 0.06 * b, dim(W2, 0.9), skip='')
    if low: k.box('metal', -w - 0.45, w + 0.45, -d - 0.45, d + 0.5, 2.5, 2.62, 0x83878c, skip=''); return shaded(k, 1.0, 0.6)
    for a in (-1.15, -0.4, 0.4, 1.15): k.box('wood', a - 0.03, a + 0.03, -d - 0.4, d + 0.45, 2.48, 2.56, 0xc9c5ba, skip='')
    lid(k, -w - 0.48, w + 0.48, -d - 0.45, d + 0.5, 2.54, 2.63, 0x777c82, pitch=0.18, dep=0.018, trim=0xe0e0db, h=0.16, stain=0.3)
    k.box('wood', -w - 0.04, w + 0.04, d - 0.22, d + 0.1, 0.98, 1.02, 0xbab3a6, skip=''); k.box('wood', -w, w, d + 0.02, d + 0.05, 0.5, 0.58, W2, skip=''); k.box('wood', -w, w, -d - 0.05, -d - 0.02, 0.86, 0.94, W2, skip='')
    for s in (-1, 1): k.bar('plaster', (s * w, d, 2.0), (s * (w - 0.42), d, 2.4), 0.04, 0.06, W2); k.box('wood', s * w - 0.02, s * w + 0.02, -d, d, 0.86, 0.94, W2, skip='')
    k.tube('paint', [(-0.8, d - 0.12, 0.62), (-0.8, d - 0.12, 1.08)], 0.05, 0x7e858c, 8)       # (the flags rolled up in a pipe)
    for (a, b), c in zip(((0.0, 0.0), (0.025, 0.02), (-0.025, 0.015), (0.01, -0.03)), (0xe6e8e6, 0xe0b93e, 0xb8322e, 0x3f6db0)): k.tube('paint', [(-0.8 + a, d - 0.12 + b, 0.7), (-0.8 + a * 4, d - 0.12 + b * 3, 1.72)], 0.01, 0xb79f7e, 4); k.tube('paint', [(-0.8 + a * 2.2, d - 0.12 + b * 2, 1.2), (-0.8 + a * 3.8, d - 0.12 + b * 3, 1.68)], 0.032, c, 6)
    k.lathe('paint', 0.78, -d + 0.12, [(0.07, 0.0), (0.075, 0.04), (0.075, 0.44), (0.045, 0.52), (0.02, 0.54), (0.02, 0.6)], 0xb8322e, 9)
    k.lathe('paint', 0.1, -0.25, [(0.15, 0.0), (0.16, 0.02), (0.13, 0.42), (0.17, 0.43), (0.17, 0.46)], 0x8a8f95, 10)
    k.box('paint', 0.35, 0.72, d - 0.18, d + 0.02, 1.02, 1.05, 0x2b2c31, skip=''); k.box('paint', -0.35, 0.1, -d + 0.02, -d + 0.36, 0.0, 0.32, 0x55708c, skip='b')
    return shaded(aged(k), 1.2, 0.65)


def number(n):
    """The post's number on a white board on its own stake."""
    k = Kit(); k.box('wood', -0.035, 0.035, -0.055, -0.02, -0.3, 1.5, 0xb7b0a2, skip='b'); k.box('paint', -0.24, 0.24, -0.02, 0.0, 1.34, 1.94, 0xf0f1ee, skip='')
    letters(k, str(n), 0, 1.44, 0.4, 0x1d1e23, lambda a, y: (a, 0.004, y), (0, 1, 0), 0.0, 'paint'); letters(k, str(n), 0, 1.44, 0.4, 0x1d1e23, lambda a, y: (-a, -0.024, y), (0, -1, 0), 0.0, 'paint')
    for a, b, c, d in ((-0.24, 0.24, 1.33, 1.35), (-0.24, 0.24, 1.93, 1.95), (-0.25, -0.23, 1.33, 1.95), (0.23, 0.25, 1.33, 1.95)): k.box('paint', a, b, -0.026, 0.006, c, d, 0xc8cac8, skip='')
    return shaded(k, 0.5, 0.5)


def mast(h=9.0, heads=2, r0=0.085, r1=0.045):
    """A lamp mast of galvanised steel, its door, its foot plate, its flood lights on a cross arm."""
    k = Kit(); G = 0xb9c0c6; n = 9
    k.lathe('metal', 0, 0, [(r0 + 0.09, -0.02), (r0 + 0.09, 0.03), (r0 + 0.012, 0.05), (r0, 0.3), (r0 * 0.96, 1.4)] + [(r0 + (r1 - r0) * i / 4, 1.4 + (h - 1.4) * i / 4) for i in (1, 2, 3, 4)], G, n)
    k.box('metal', -0.04, 0.04, r0 - 0.02, r0 + 0.012, 0.5, 0.85, dim(G, 0.86), skip='')
    for a in (0.7, 2.3, 3.9, 5.5): k.lathe('metal', (r0 + 0.055) * math.cos(a), (r0 + 0.055) * math.sin(a), [(0.014, 0.03), (0.014, 0.075)], 0x858b91, 5)
    s = 0.55 * (heads - 1); k.box('metal', -s - 0.15, s + 0.15, -0.03, 0.03, h - 0.12, h - 0.05, dim(G, 0.9), skip='')
    for i in range(heads):
        u = -s + 1.1 * i; c, sn = math.cos(0.5), math.sin(0.5); f = lambda a, b, d: (u + a, 0.12 + b * c + d * sn, h - 0.02 - b * sn + d * c)       # (tilted down to the track)
        P = [(-0.21, -0.14), (0.21, -0.14), (0.21, 0.14), (-0.21, 0.14)]
        k.face('metal', [f(a, b, -0.05) for a, b in P], 0xd9dde0, (0, -sn, -c)); k.face('metal', [f(a, b, 0.05) for a, b in P], 0x6d7379, (0, sn, c))
        for (a, b), (e, g) in zip(P, P[1:] + P[:1]): k.face('metal', [f(a, b, -0.05), f(e, g, -0.05), f(e, g, 0.05), f(a, b, 0.05)], 0x7a8086, ((a + e), (b + g) * c, -(b + g) * sn))
    return k.shade(reach=0.8, rays=20, strength=0.5, ground=0.0)


def screen(low=False, W=2.5, H=2.2):
    """A bay of the paddock's fence: steel posts, welded wire, a dark green windbreak tied to it."""
    k = Kit(); k.lathe('metal', -W / 2, 0, [(0.028, -0.2), (0.028, H + 0.05), (0.0, H + 0.08)], 0x6d747b, 6)
    if low: k.face('sheet', [(-W / 2, 0, 0.08), (W / 2, 0, 0.08), (W / 2, 0, H - 0.05), (-W / 2, 0, H - 0.05)], 0x47524c, (0, 1, 0)); return k.shade(reach=0.6, rays=16, strength=0.4, ground=0.0)
    n, m = 7, 3; b = lambda i, j: 0.035 * math.sin(i * 2.1 + j) * math.sin(math.pi * i / n)
    for i in range(n):
        for j in range(m):
            a0, a1, y0, y1 = -W / 2 + W * i / n, -W / 2 + W * (i + 1) / n, 0.08 + (H - 0.14) * j / m, 0.08 + (H - 0.14) * (j + 1) / m
            k.face('sheet', [(a0, b(i, j), y0), (a1, b(i + 1, j), y0), (a1, b(i + 1, j + 1), y1), (a0, b(i, j + 1), y1)], dim(mixed(0x46534b, 0x5d655c, 0.5 + 0.5 * math.sin(i * 1.9 + j)), 1.0), (0, 1, 0))
    for y in (0.09, H * 0.5, H - 0.04): k.tube('metal', [(-W / 2, 0.03, y), (W / 2, 0.03, y)], 0.006, 0x8d9499, 4)
    return k.shade(reach=0.6, rays=16, strength=0.45, ground=0.0)


def cloth(txt, face, ink, w=2.9, h=0.85):
    """An advert banner without an advertiser, laced to a rail."""
    k = Kit(); n = 9; f = lambda i: 0.045 * math.sin(i * 1.9) * math.sin(math.pi * i / n)
    for s in (-1, 1): k.tube('metal', [(s * w / 2, -0.03, -0.25), (s * w / 2, -0.03, h + 0.42)], 0.024, 0x7e858c, 6)
    for y in (0.24, h + 0.36): k.tube('metal', [(-w / 2, -0.03, y), (w / 2, -0.03, y)], 0.016, 0x7e858c, 5)
    for i in range(n):
        a, b = -w / 2 + 0.05 + (w - 0.1) * i / n, -w / 2 + 0.05 + (w - 0.1) * (i + 1) / n
        for s in (1, -1): k.face('paint', [(a, f(i) + s * 0.004, 0.28), (b, f(i + 1) + s * 0.004, 0.28), (b, f(i + 1) + s * 0.004, 0.28 + h), (a, f(i) + s * 0.004, 0.28 + h)], dim(face, 0.94 + 0.09 * (i % 2)), (0, s, 0))
    letters(k, txt, 0, 0.28 + h * 0.27, h * 0.46, ink, lambda a, y: (a, f((a + w / 2 - 0.05) / (w - 0.1) * n) + 0.03, y), (0, 1, 0), 0.0, 'paint', w * 0.86)
    return shaded(k, 0.6, 0.5)


def small():
    K = {}
    K['stack'], K['stackb'], K['stacklow'] = stack(5, 16, 1), stack(5, 16, 2), stack(5, 10, 3, low=True)
    K['stackfar'], K['column'] = stackfar(), column()
    K['lorry'], K['lorryfar'], K['heap'] = lying(), lying(low=True), heap()
    K['blockred'], K['blockwhite'], K['blockredfar'], K['blockwhitefar'] = block(RED, 1), block(WHITE, 2), block(RED, 1, low=True), block(WHITE, 2, low=True)
    K['hut'], K['hutfar'] = hut(), hut(True)
    for n in range(1, 10): K[f'no{n}'] = number(n)
    K['mast'], K['mastbig'] = mast(), mast(17.0, 4, 0.15, 0.07)
    K['screen'], K['screenfar'] = screen(), screen(True)
    K['cloth1'], K['cloth2'], K['cloth3'], K['cloth4'] = cloth('VANTAA', 0xb8322e, 0xf2f1ec), cloth('LINNARING', 0x2b2d3b, 0xe59ac0), cloth('KARTING', 0xe9e9e4, 0x2b4d78), cloth('HELSINKI', 0x3a6ea5, 0xf2f1ec)
    # the karts standing about, black, red and white as in the video, and one yellow; a trolley with one on it
    paint = (0x2a2b30, 0xe6e8e6, 0xb5332e)
    for i, p in enumerate((paint, paint, (0x2a2b30, 0xe3b93f, 0x2a2b30))): K[f'kart{i + 1}'] = shaded(T.rental(4 + i * 9, 1, 0.0, p), 0.8, 0.65)
    K['kartfar'] = shaded(T.rental(4, 0, 0.0, paint), 0.8, 0.6); K['kartup'] = T.onstand(12, paint)
    K['picnic'] = shaded(aged(picnic(Kit(), 0, 0)), 1.0, 0.65)
    write('vantaa', K)


# ---------------------------------------------------------------- the houses
def cont(col, name='', l=6.06, ribs=0.28, h=2.6, w=2.44, front=(), text=None):
    """A sea container with its long side open to be cut: corrugated sheet, corner posts and castings, rust where it runs."""
    k = Kit(); u, v = l / 2, w / 2; e = 0.05
    sheet(k, (-u, v - e), (u, v - e), (0, 1), 0.14, h - 0.1, h - 0.1, front, col=col, pitch=ribs, dep=0.034, part='paint', foot=0.5)
    for p, q, o in (((u, -v + e), (-u, -v + e), (0, -1)), ((-u + e, -v), (-u + e, v), (-1, 0)), ((u - e, v), (u - e, -v), (1, 0))): sheet(k, p, q, o, 0.14, h - 0.1, h - 0.1, col=col, pitch=ribs, dep=0.03, part='paint', foot=0.5)
    for a in (-u, u):
        for b in (-v, v): k.box('paint', a - 0.07, a + 0.07, b - 0.07, b + 0.07, 0.03, h, dim(col, 0.9)); [k.box('metal', a - 0.09, a + 0.09, b - 0.085, b + 0.085, y, y + 0.11, 0x596069, skip='') for y in (0.02, h - 0.1)]
    for y0, y1 in ((0.03, 0.16), (h - 0.12, h)): [k.box('paint', -u, u, b - 0.045, b + 0.045, y0, y1, dim(col, 0.9), skip='') for b in (-v, v)]; [k.box('paint', a - 0.045, a + 0.045, -v, v, y0, y1, dim(col, 0.9), skip='') for a in (-u, u)]
    lid(k, -u, u, -v, v, h - 0.03, h - 0.03, mixed(col, 0x8a7a70, 0.35), pitch=0.3, trim=dim(col, 0.9), h=0.05, part='paint', stain=0.6)
    if text: letters(k, text[0], text[1], text[2], text[3], 0xe9ebea, lambda a, y: (a, v + 0.004, y), (0, 1, 0), 0.0, 'paint')
    return k


def tent(col=0xeceeec, w=3.0, d=3.0): u = Kit(); life(u, LF.tent3, col); return u


def boards(k, a, b, out, y0, y1, col, step=0.16, part='wood', rnd=None, lean=0.0):
    """Upright planks from a to b ((u, v) each), each its own age."""
    q = rnd or R; L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / step)); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    for e, s in ((-0.004, 1), (-0.026, -1)): P = [(p[0] + out[0] * e, p[1] + out[1] * e, y) for p, y in ((a, y0), (b, y0), (b, y1), (a, y1))]; k.face(part, P, dim(col, 0.42), (out[0] * s, out[1] * s, 0))        # (dark between them)
    for i in range(n):
        s0, s1 = L * i / n + 0.006, L * (i + 1) / n - 0.006; o = 0.012 * (i % 2); c = dim(mixed(col, 0xb9b2a4, 0.4 * q.random()), q.uniform(0.86, 1.08)); t = y1 + lean * (s0 + s1) / 2; f = q.uniform(-0.03, 0.02)
        P = [(a[0] + d[0] * s + out[0] * o, a[1] + d[1] * s + out[1] * o, y) for s, y in ((s0, y0 + f), (s1, y0 + f), (s1, t), (s0, t))]; k.face(part, P, c, (*out, 0)); k.face(part, [(p[0] - out[0] * 0.03, p[1] - out[1] * 0.03, p[2]) for p in P], dim(c, 0.6), (-out[0], -out[1], 0))


def picnic(k, u, v, y=0.0, turn=0.0):
    """A picnic table with its two benches, planks on two trestles."""
    t = Kit(); C = 0xab8f6d
    for i in range(5): t.box('wood', -0.95, 0.95, -0.36 + 0.146 * i, -0.36 + 0.146 * i + 0.136, 0.71, 0.745, dim(C, 0.94 + 0.03 * (i * 7 % 5)), skip='b')
    for s in (-1, 1):
        for i in (0, 1): t.box('wood', -0.95, 0.95, *sorted((s * (0.62 + 0.14 * i), s * (0.75 + 0.14 * i))), 0.42, 0.455, dim(C, 0.98 - 0.05 * i), skip='b')
        t.bar('wood', (s * 0.68, -0.86, 0.39), (s * 0.68, 0.86, 0.39), 0.045, 0.09, dim(C, 0.86)); t.bar('wood', (s * 0.68, -0.34, 0.68), (s * 0.68, 0.34, 0.68), 0.045, 0.07, dim(C, 0.86))
        for e in (-1, 1): t.bar('wood', (s * 0.63, e * 0.72, 0.0), (s * 0.63, e * 0.26, 0.7), 0.045, 0.09, dim(C, 0.9))
    join(k, t, u, v, turn, y); return k


def aged(k):
    """The grain of every piece of timber along its length, each from another place of the board."""
    q = random.Random(5)
    for f in k.f:
        if f.part != 'wood' or f.uv: continue
        a, b = max(zip(f.p, f.p[1:] + f.p[:1]), key=lambda e: math.dist(*e)); l = math.dist(a, b) or 1; d = [(y - x) / l for x, y in zip(a, b)]; n = f.n
        c = (n[1] * d[2] - n[2] * d[1], n[2] * d[0] - n[0] * d[2], n[0] * d[1] - n[1] * d[0]); o0, o1 = q.uniform(0, 1.4), q.uniform(0, 1.4); m0, m1 = min(sum(x * y for x, y in zip(p, d)) for p in f.p), min(sum(x * y for x, y in zip(p, c)) for p in f.p)
        f.uv = [(sum(x * y for x, y in zip(p, d)) - m0 + o0, sum(x * y for x, y in zip(p, c)) - m1 + o1) for p in f.p]
    return k


def rails(k, pts, h=1.05, col=STEEL): life(k, lambda s: LF.handrail(s, pts, 1.4, h, col), part='metal')


def tower():
    """Race control: two blue containers side by side, a storey of brown boards with a band of windows on them, a roof reaching out over all of
    it, a steel stair up its far end."""
    k = Kit(); H, u, v = 2.6, 3.03, 2.5
    door = opening(3.55, 4.5, 0.16, 2.18, 1, 1, frame=0xd9dcdc, panel=1.0, door=0xd3d8da, trim=0xc9cdd0)
    join(k, cont(SKY, front=[door]), 0, 1.22, 0.0); join(k, cont(SKY), 0, -1.24, math.pi)
    y0, y1, w0, w1 = H, 5.05, 3.62, 4.62                          # (the boards' foot and top, the windows' band)
    for a, b, o in (((-u, v), (u, v), (0, 1)), ((u, v), (u, -v), (1, 0)), ((u, -v), (-u, -v), (0, -1)), ((-u, -v), (-u, v), (-1, 0))):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); P = lambda s, q, y: (a[0] + d[0] * s + o[0] * q, a[1] + d[1] * s + o[1] * q, y); back = o == (0, -1)
        rows = [(y, min(y + 0.145, y1)) for y in [y0 + 0.145 * i for i in range(17)] if y < y1 - 0.02]
        for ya, yb in rows:                                       # (clapboards, each leaning over the one under it)
            if not back and ya >= w0 - 0.07 and yb <= w1 + 0.08: continue
            c = dim(CLAP, R.uniform(0.9, 1.08)); k.face('wood', [P(0, 0.028, ya), P(L, 0.028, ya), P(L, 0.006, yb), P(0, 0.006, yb)], c, (*o, 0.1)); k.face('wood', [P(0, 0.028, ya), P(L, 0.028, ya), P(L, 0.0, ya), P(0, 0.0, ya)], dim(c, 0.5), (0, 0, -1))
        if back: continue
        n = 4 if L > 5.5 else 3
        k.face('glass', [P(0.08, -0.05, w0), P(L - 0.08, -0.05, w0), P(L - 0.08, -0.05, w1), P(0.08, -0.05, w1)], 0x526575, (*o, 0))
        for i in range(n + 1): s = 0.05 + (L - 0.1) * i / n; k.face('paint', [P(s - 0.045, 0.02, w0), P(s + 0.045, 0.02, w0), P(s + 0.045, 0.02, w1), P(s - 0.045, 0.02, w1)], 0xe4e5e2, (*o, 0)); [k.face('paint', [P(s + e * 0.045, 0.02, w0), P(s + e * 0.045, -0.05, w0), P(s + e * 0.045, -0.05, w1), P(s + e * 0.045, 0.02, w1)], 0xcfd1cf, (d[0] * e, d[1] * e, 0)) for e in (-1, 1)]
        for ya, yb in ((w0 - 0.06, w0), (w1, w1 + 0.07)): k.face('paint', [P(0, 0.035, ya), P(L, 0.035, ya), P(L, 0.035, yb), P(0, 0.035, yb)], 0xe4e5e2, (*o, 0)); k.face('paint', [P(0, 0.035, yb), P(L, 0.035, yb), P(L, -0.05, yb), P(0, -0.05, yb)], 0xe4e5e2, (0, 0, 1)); k.face('paint', [P(0, 0.035, ya), P(L, 0.035, ya), P(L, -0.05, ya), P(0, -0.05, ya)], 0xb9bbb9, (0, 0, -1))
    k.box('wood', -u, u, -v, v, w0 - 0.95, w0 - 0.92, 0x7d756a, skip='nsew'); k.box('paint', -u + 0.1, u - 0.1, v - 0.7, v - 0.12, w0 - 0.16, w0 - 0.12, 0xc9c4b8, skip='')       # (the floor, the desk under the windows)
    k.box('paint', 0.35, 2.35, v + 0.035, v + 0.06, 3.0, 3.42, 0xf0f1ee, skip='n'); letters(k, 'VANTAA', 1.35, 3.1, 0.22, 0x1f2026, lambda a, y: (a, v + 0.064, y), (0, 1, 0), 0.0, 'paint', 1.6)
    lid(k, -u - 0.55, u + 0.6, -v - 0.5, v + 0.85, 5.22, 5.44, 0x6e737a, pitch=0.24, trim=0xb9bdbf, h=0.26, stain=0.2, under=False); k.face('wood', [(-u - 0.55, -v - 0.5, 5.12), (u + 0.6, -v - 0.5, 5.12), (u + 0.6, v + 0.85, 5.26), (-u - 0.55, v + 0.85, 5.26)], 0xb9b2a4, (0, 0, -1)); fk.gutter(k, -u - 0.55, u + 0.6, -v - 0.52, 5.12, 0.1, -1, (-u - 0.4,))
    for a in (-u - 0.42, u + 0.46): k.bar('metal', (a, -v, 5.1), (a, v + 0.7, 5.28), 0.06, 0.1, 0x8a9097)
    # the landing and the stair at the -u end, down along the wall to the back
    k.box('metal', -u - 1.25, -u, 0.4, v, H - 0.02, H + 0.03, 0x888e95, skip=''); life(k, lambda s: LF.stairs(s, 0.0, 4.0, -0.5, 0.5, 0.0, H), at=(-u - 0.65, -3.6, math.pi / 2 * -1), part='metal')
    rails(k, [(-u - 0.05, v, H + 0.03), (-u - 1.25, v, H + 0.03), (-u - 1.25, 0.4, H + 0.03)]); [k.tube('metal', [(-u - 1.2, b, 0.0), (-u - 1.2, b, H)], 0.035, 0x8a9097, 6) for b in (0.45, v - 0.05)]
    k.box('paint', -u - 0.012, -u + 0.02, 0.75, 1.65, H + 0.05, H + 2.1, 0xd3d6d6, skip=''); k.box('paint', -u - 0.03, -u, 1.5, 1.56, H + 1.02, H + 1.08, 0x4a4d55, skip='')
    k.tube('metal', [(u - 0.6, -v + 0.4, 5.3), (u - 0.6, -v + 0.4, 7.6)], 0.022, 0xb9bfc4, 6); k.box('metal', u - 1.1, u - 0.1, -v + 0.385, -v + 0.415, 7.1, 7.14, 0xb9bfc4, skip='')        # (an aerial, two loudspeakers)
    for a in (-1.9, 1.9): k.box('paint', a - 0.18, a + 0.18, v + 0.55, v + 0.8, 4.95, 5.15, 0x3a3c42, skip='')
    return shaded(aged(k), 1.8, 0.75, paint=False)


def hall():
    """The karts' shed: a low dark roof on white posts, open to the pit lane, black boards behind."""
    k = Kit(); u, v = 6.7, 4.5; y0, y1 = 2.55, 3.05; D = 0x4b4e54
    boards(k, (-u, -v), (u, -v), (0, 1), 0.0, y1 - 0.1, 0x6a665f); boards(k, (-u, -v), (-u, 1.0), (1, 0), 0.0, 2.72, 0x6a665f); boards(k, (u, -v), (u, 1.0), (-1, 0), 0.0, 2.72, 0x6a665f)
    for p, q, o in (((-u, -v), (u, -v), (0, -1)), ((-u, -v), (-u, 1.0), (-1, 0)), ((u, -v), (u, 1.0), (1, 0))): sheet(k, (p[0] + o[0] * 0.05, p[1] + o[1] * 0.05), (q[0] + o[0] * 0.05, q[1] + o[1] * 0.05), o, 0.05, 2.7, 2.7, col=D, pitch=0.24, foot=0.4)
    for i in range(5):
        a = -u + 0.1 + (2 * u - 0.2) * i / 4
        for b in (v - 0.25, 0.4, -v + 0.15): t = y0 + (y1 - y0) * (v - b) / (2 * v); k.box('wood', a - 0.065, a + 0.065, b - 0.065, b + 0.065, 0.0, t, 0xdadbd6, skip='b')
        k.bar('wood', (a, v + 0.3, y0 - 0.06), (a, -v, y1 - 0.06), 0.09, 0.18, 0xc9c8c0)
        for s in (-1, 1):
            if -u < a + s * 0.6 < u: k.bar('wood', (a, v - 0.25, y0 - 0.65), (a + s * 0.55, v - 0.25, y0 - 0.12), 0.05, 0.08, 0xdadbd6)
    k.box('wood', -u, u, v - 0.31, v - 0.19, y0 - 0.16, y0, 0xdadbd6, skip=''); lid(k, -u - 0.4, u + 0.4, -v - 0.4, v + 0.55, y1 + 0.02, y0 + 0.0, 0x575b62, pitch=0.26, trim=0x3d4047, h=0.26, stain=0.25)
    k.box('concrete', -u, u, -v, v, -0.3, 0.06, 0xa29f99, skip='b')
    # the karts inside, two rows, nose out; the work bench, tyres on their rack, drums
    paint = (0x2a2b30, 0xe6e8e6, 0xb5332e)
    for r, b in ((0, 1.9), (1, -1.2)):
        for i in range(6): join(k, T.rental(3 + 7 * i + r, 0, 0.0, paint), -5.4 + i * 1.75 + 0.2 * r, b, -math.pi / 2, 0.06)
    k.box('wood', 5.2, 6.5, -4.2, 0.4, 0.86, 0.92, 0xa58f74, skip=''); [k.box('wood', a, a + 0.08, b, b + 0.08, 0.06, 0.86, 0x8a755e) for a in (5.25, 6.35) for b in (-4.1, -1.9, 0.2)]; life(k, LF.kitpile, at=(4.5, -3.4, 0.4), y=0.06)
    for i in range(3): life(k, LF.barrel, (0x3f6db0, 0xb8322e, 0x53585f)[i], 0x55565c, at=(-6.0 + i * 0.75, -3.8, 0.0), y=0.06)
    return shaded(aged(k), 2.2, 0.8, paint=False)


def boxhouse():
    """The store by the pit entry: a red container under a low grey roof, a lean-to beside it."""
    k = Kit(); join(k, cont(RED), 0.0, 1.2, 0.0); join(k, cont(GREY), 0.0, -1.3, math.pi)
    for a in (-3.1, 3.1):
        for b in (2.62, -2.72): k.box('wood', a - 0.06, a + 0.06, b - 0.06, b + 0.06, 0.0, 2.85, 0x77716a, skip='b')
    for s in (-1, 1): lid(k, -3.5, 3.5, *((-0.02, 3.1) if s > 0 else (-3.2, 0.02)), *((3.45, 2.82) if s > 0 else (2.82, 3.45)), 0x7f848a, pitch=0.24, trim=0x595d63, h=0.18, stain=0.35)
    k.box('metal', -3.55, 3.55, -0.12, 0.12, 3.5, 3.54, 0x6c7177, skip='')
    for s in (-1, 1): k.face('wood', [(s * 3.12, -2.7, 2.6), (s * 3.12, 2.7, 2.6), (s * 3.12, 2.7, 2.86), (s * 3.12, 0.0, 3.42)], 0x8b857b, (s, 0, 0)); k.face('wood', [(s * 3.12, -2.7, 2.6), (s * 3.12, 0.0, 3.42), (s * 3.12, -2.7, 2.86)], 0x8b857b, (s, 0, 0))
    return shaded(aged(k), 1.6, 0.75, paint=False)


def terrace():
    """The wooden terrace along the pit's fence, 18 m: a floor of planks a step up, a rail, tables with benches, flower tubs."""
    k = Kit(); u, v = 9.1, 1.5
    for i in range(20): a = -v + 0.15 * i; k.box('wood', -u, u, a + 0.006, a + 0.144, 0.22, 0.26, dim(mixed(0xa79a88, 0x8f8374, R.random()), R.uniform(0.9, 1.06)), skip='b')
    k.box('wood', -u, u, v - 0.02, v + 0.02, 0.0, 0.26, 0x857a6b, skip='b'); k.box('wood', -u, u, -v - 0.02, -v + 0.02, 0.0, 0.26, 0x857a6b, skip='b'); [k.box('wood', s * u - 0.02, s * u + 0.02, -v, v, 0.0, 0.26, 0x857a6b, skip='b') for s in (-1, 1)]
    for i in range(11): a = -u + 0.1 + (2 * u - 0.2) * i / 10; k.box('wood', a - 0.05, a + 0.05, v - 0.1, v, 0.0, 1.28, 0x978a78, skip='b')
    for y, w in ((1.24, 0.14), (0.92, 0.03), (0.6, 0.03)): k.box('wood', -u, u, v - 0.05 - w / 2, v - 0.05 + w / 2, y, y + (0.04 if w > 0.1 else 0.1), 0xa79a88, skip='')
    for a in (-7.2, -4.0, 0.0, 3.9, 7.1): picnic(k, a, -0.4, 0.26)
    for a in (-8.6, 2.0, 8.6): k.lathe('wood', a, -1.1, [(0.2, 0.26), (0.24, 0.62), (0.22, 0.62), (0.2, 0.56)], 0x8d7a66, 10); [k.lathe('paint', a + 0.12 * math.cos(j * 2.4), -1.1 + 0.12 * math.sin(j * 2.4), [(0.05, 0.58), (0.09, 0.68), (0.05, 0.78), (0.0, 0.8)], (0x7f9a58, 0xd987a8, 0xe9e4e0, 0x6f8a4c)[j % 4], 5) for j in range(6)]
    return shaded(aged(k), 1.4, 0.7, paint=False)


def blue():
    """Two containers side by side by the fence, one blue, one the orange of old rust, their doors to the yard."""
    k = Kit(); join(k, cont(0x2d5f96), 0.4, 1.25, 0.0); join(k, cont(ORANGE), -0.3, -1.3, 0.0)
    for i in range(4): join(k, stackfar(3 + i % 2, 9), 3.9 + 0.05 * i, -1.9 + 0.75 * i, 0.4 * i)
    return shaded(aged(k), 1.6, 0.72, paint=False)


def yard():
    """The yard behind: containers round it, karts on their trolleys, pallets, tyres in piles."""
    k = Kit()
    for col, u, v, t in ((ORANGE, -4.6, 5.0, 0.02), (0x3a6ea5, 1.9, 5.05, -0.01), (0xd9dcd8, 6.4, 1.2, math.pi / 2), (0x4d7f73, 6.3, -5.0 + 0.6, math.pi / 2 + 0.02), (ORANGE, -6.3, -1.8, math.pi / 2), (0x59616b, -0.4, -5.1, math.pi)): join(k, cont(col), u, v, t)
    paint = (0x2a2b30, 0xe6e8e6, 0xb5332e)
    for u, v, t in ((-2.6, 1.6, 0.4), (-0.7, 1.7, 0.2), (1.2, 1.4, 0.35)): join(k, T.onstand(8 + int(u * 3), paint, 0), u, v, t)
    for u, v, n in ((3.4, -2.2, 5), (3.42, -1.5, 4), (4.1, -1.9, 5), (2.7, -1.9, 3), (-3.6, -3.0, 4), (-3.0, -3.3, 2)): join(k, stackfar(n, 9), u, v, u)
    for i in range(5): k.box('wood', -0.6, 0.6, -2.9, -2.1, 0.145 * i, 0.145 * i + 0.022, dim(0xb39f85, R.uniform(0.88, 1.06)), skip=''); [k.box('wood', a - 0.05, a + 0.05, -2.9, -2.1, 0.145 * i + 0.022, 0.145 * i + 0.12, 0x97836a, skip='') for a in (-0.54, 0.0, 0.54)]
    return shaded(aged(k), 1.8, 0.72, paint=False)


def mainhouse():
    """The clubhouse: rows of blue containers under one low roof of grey sheet with a pale saw-toothed edge; a white tent and a pale green
    container at its near end, a lean-to of raw timber before it where people look on, windows in blue frames."""
    k = Kit(); C = 0x2b6493; u = 7.1; v = 1.9; wo = dict(frame=0x2d78c4, sill=0xcfd4d6, glass=0x5b7388, trim=0xe4e7e8)
    door = opening(2.75, 3.65, 0.16, 2.15, 1, 1, frame=0xe4e7e8, panel=0.45, door=0x9fb2bd)
    l1 = cont(C, l=6.06, front=[opening(0.45, 2.1, 0.95, 1.95, 2, 1, **wo), door, opening(4.0, 5.6, 0.95, 1.95, 2, 1, **wo)]); l2 = cont(C, l=8.0, text=('45', 1.1, 1.0, 0.62))
    join(k, l1, -4.05, v, 0.0); join(k, l2, 3.05, v, 0.0)
    for a in (-1.0, 2.6, 6.2): k.tube('paint', [(a + 0.05, v + 1.32, 0.0), (a + 0.05, v + 1.32, 2.7)], 0.03, 0xe6e8e6, 6)       # (rain pipes, white)
    for j, col in enumerate((C, 0x59616b)): join(k, cont(col, l=6.9), -3.5 + 7.05 * j, -3.7, math.pi)
    sheet(k, (-u - 0.05, -2.4), (-u - 0.05, v - 1.2), (-1, 0), 0.05, 2.6, 2.6, [opening(0.9, 2.3, 0.1, 2.2, 2, 1, frame=0xc9cdd0, panel=1.0, door=0xb9bfc4)], col=0xc7cbcc, pitch=0.24)
    sheet(k, (u + 0.05, v - 1.2), (u + 0.05, -2.4), (1, 0), 0.05, 2.6, 2.6, col=0xc7cbcc, pitch=0.24)
    y0, y1 = 3.0, 2.72; lid(k, -u - 0.35, u + 0.35, -5.2, v + 1.75, y0, y1, 0x8b9096, pitch=0.2, dep=0.035, trim=0xd7dadb, h=0.1, stain=0.28)
    n = 74; w = (2 * u + 0.7) / n                                 # (the sheets' ends under the eaves: a saw's edge against the blue)
    for i in range(n): a = -u - 0.35 + w * i; k.face('metal', [(a, v + 1.76, y1 + 0.03), (a + w, v + 1.76, y1 + 0.03), (a + w * 0.5, v + 1.76, y1 - 0.1)], 0xe2e5e5, (0, 1, 0))
    # the lean-to: raw posts, a slanting roof of boards and felt, a bar to lean on, a bench
    W0, W1, F = -2.3, 1.9, 0xb48c5e; a0 = v + 1.45; a1 = v + 4.1
    for a in (W0 + 0.15, W1 - 0.15):
        k.box('wood', a - 0.07, a + 0.07, a1 - 0.5, a1 - 0.36, 0.0, 2.62, F, skip='b'); k.box('wood', a - 0.07, a + 0.07, a0, a0 + 0.14, 0.0, 3.1, F, skip='b')
        k.bar('wood', (a, a1 - 0.43, 1.75), (a, a1 - 1.25, 2.72), 0.08, 0.1, dim(F, 0.95)); k.bar('wood', (a, a0, 3.18), (a, a1 + 0.1, 2.6), 0.08, 0.16, dim(F, 0.92))
        for s in ((1,) if a < 0 else (-1,)): k.bar('wood', (a, a1 - 0.43, 1.85), (a + s * 0.75, a1 - 0.43, 2.55), 0.07, 0.09, dim(F, 0.95))
    k.box('wood', W0, W1, a1 - 0.5, a1 - 0.36, 2.52, 2.68, F, skip=''); m = 15
    for i in range(m): b0, b1 = a0 - 0.1 + (a1 - a0 + 0.45) * i / m, a0 - 0.1 + (a1 - a0 + 0.45) * (i + 1) / m; f = lambda b: 3.3 - 0.215 * (b - a0 + 0.1); k.face('wood', [(W0 - 0.3, b0 + 0.006, f(b0)), (W1 + 0.3, b0 + 0.006, f(b0)), (W1 + 0.3, b1, f(b1)), (W0 - 0.3, b1, f(b1))], dim(0xc09a6c, R.uniform(0.82, 1.05)), (0, 0, -1))
    f = lambda b: 3.33 - 0.215 * (b - a0 + 0.1); b0, b1 = a0 - 0.15, a1 + 0.4; k.face('concrete', [(W0 - 0.33, b0, f(b0)), (W1 + 0.33, b0, f(b0)), (W1 + 0.33, b1, f(b1)), (W0 - 0.33, b1, f(b1))], 0x5a5b5c, (0, 0.2, 1)); k.face('wood', [(W0 - 0.33, b1, f(b1)), (W1 + 0.33, b1, f(b1)), (W1 + 0.33, b1, f(b1) - 0.13), (W0 - 0.33, b1, f(b1) - 0.13)], 0xa9855a, (0, 1, 0))
    for s, a in ((-1, W0 - 0.33), (1, W1 + 0.33)): k.face('wood', [(a, b0, f(b0)), (a, b1, f(b1)), (a, b1, f(b1) - 0.13), (a, b0, f(b0) - 0.13)], 0xa9855a, (s, 0, 0))
    k.box('wood', W0, W1, a1 - 0.62, a1 - 0.24, 1.12, 1.17, dim(F, 1.05), skip=''); k.box('wood', W0, W1, a1 - 0.47, a1 - 0.39, 0.62, 0.74, F, skip=''); k.box('wood', W0, W1, a1 - 0.47, a1 - 0.39, 0.2, 0.32, F, skip='')
    b = Kit(); T.bench(b, 2.0); join(k, b, -0.2, a0 + 0.8, 0.0); life(k, LF.acunit, at=(0, 0, 0)) if False else None
    join(k, tent(), -5.4, v + 3.1, 0.0); join(k, tent(0xf0f1f0), -8.6, v + 2.9, 0.05); join(k, cont(0xb9cdc4), -10.2, -0.6, 0.0)
    return shaded(aged(k), 2.2, 0.76, paint=False)


def timing():
    """The timekeepers' stand by the line: a hut of grey upright boards up on posts, its own weathered ladder stair and a landing."""
    k = Kit(); G = 0x9d978c; u0, u1, v0, v1, F, H = 0.2, 2.8, -1.3, 1.3, 1.75, 4.1
    for a in (u0 + 0.35, u1 - 0.35):
        for b in (v0 + 0.3, v1 - 0.3): k.box('wood', a - 0.08, a + 0.08, b - 0.08, b + 0.08, -0.2, F - 0.1, dim(G, 0.9), skip='b'); s = 1 if a < 1.5 else -1; k.bar('wood', (a, b, F - 0.8), (a + s * 0.55, b, F - 0.12), 0.07, 0.09, dim(G, 0.85))
    k.box('wood', u0, u1, v0, v1, F - 0.14, F, 0x77726a, skip='')
    boards(k, (u0 + 0.75, v0 + 0.55), (u1 - 0.75, v0 + 0.55), (0, -1), 0.0, F - 0.14, G); boards(k, (u0 + 0.75, v1 - 0.55), (u1 - 0.75, v1 - 0.55), (0, 1), 0.0, F - 0.14, G); [boards(k, (a, v0 + 0.55), (a, v1 - 0.55), (s, 0), 0.0, F - 0.14, G) for a, s in ((u0 + 0.75, -1), (u1 - 0.75, 1))]
    # the hut: boards to the sill, the band of windows under a flap, the roof falling to the back
    w0, w1 = F + 1.0, F + 1.75
    for a, b, o in (((u0, v1), (u1, v1), (0, 1)), ((u1, v1), (u1, v0), (1, 0)), ((u1, v0), (u0, v0), (0, -1))):
        if o == (0, -1): boards(k, a, b, o, F, H - 0.25, G); continue
        boards(k, a, b, o, F, w0, G); boards(k, a, b, o, w1, H - (0.0 if o[1] else 0.12), G); L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); P = lambda s, q, y: (a[0] + d[0] * s + o[0] * q, a[1] + d[1] * s + o[1] * q, y)
        k.face('glass', [P(0.05, -0.05, w0), P(L - 0.05, -0.05, w0), P(L - 0.05, -0.05, w1), P(0.05, -0.05, w1)], 0x4d5b66, (*o, 0))
        for i in range(4): s = 0.05 + (L - 0.1) * i / 3; k.face('wood', [P(s - 0.045, 0.015, w0), P(s + 0.045, 0.015, w0), P(s + 0.045, 0.015, w1), P(s - 0.045, 0.015, w1)], dim(G, 0.95), (*o, 0))
        k.face('wood', [P(0, 0.12, w0 - 0.02), P(L, 0.12, w0 - 0.02), P(L, -0.05, w0 + 0.01), P(0, -0.05, w0 + 0.01)], dim(G, 1.05), (0, 0, 1)); k.face('wood', [P(0, 0.12, w0 - 0.02), P(L, 0.12, w0 - 0.02), P(L, 0.12, w0 - 0.07), P(0, 0.12, w0 - 0.07)], G, (*o, 0))
    boards(k, (u0, v0), (u0, 0.2), (-1, 0), F, H - 0.15, G); boards(k, (u0, 1.05), (u0, v1), (-1, 0), F, H - 0.05, G); boards(k, (u0 - 0.02, 0.2), (u0 - 0.02, 1.05), (-1, 0), F + 0.02, F + 1.95, dim(G, 0.88))
    lid(k, u0 - 0.3, u1 + 0.3, v0 - 0.3, v1 + 0.45, H - 0.22, H + 0.08, 0x74787e, pitch=0.2, trim=dim(G, 0.9), h=0.16, stain=0.4)
    # the landing with its rails, the steep stair of planks down towards -u
    L0 = u0 - 1.05
    for i in range(7): k.box('wood', L0 + 0.15 * i, L0 + 0.15 * i + 0.138, -0.15, 1.25, F - 0.04, F, dim(G, R.uniform(0.9, 1.08)), skip='')
    for a, b in ((L0 + 0.06, -0.08), (L0 + 0.06, 1.18), (u0 - 0.08, 1.18), (u0 - 0.08, -0.08)): k.box('wood', a - 0.045, a + 0.045, b - 0.045, b + 0.045, -0.2, F + 1.02, G, skip='b')
    for b in (-0.08, 1.18): [k.box('wood', L0, u0, b - 0.022, b + 0.022, F + y, F + y + 0.09, G, skip='') for y in (0.45, 0.95)]; k.bar('wood', (L0 + 0.06, b, 0.2), (u0 - 0.08, b, F - 0.1), 0.04, 0.09, dim(G, 0.9)); k.bar('wood', (u0 - 0.08, b, 0.2), (L0 + 0.06, b, F - 0.1), 0.04, 0.09, dim(G, 0.9))
    S = L0 - 1.35
    for b in (0.12, 0.98):
        k.bar('wood', (S, b, 0.0), (L0, b, F - 0.02), 0.05, 0.2, G); k.bar('wood', (S + 0.02, b, 0.95), (L0 + 0.04, b, F + 0.98), 0.045, 0.09, G); [k.box('wood', a - 0.04, a + 0.04, b - 0.035, b + 0.035, 0.0 + (F * (a - S) / (L0 - S)), 0.95 + (F * (a - S) / (L0 - S)), G, skip='b') for a in (S + 0.1, S + 0.75)]
    for i in range(7): t = (i + 0.7) / 7.4; k.box('wood', S + (L0 - S) * t - 0.13, S + (L0 - S) * t + 0.13, 0.14, 0.96, F * t - 0.02, F * t + 0.02, dim(G, R.uniform(0.95, 1.1)), skip='')
    k.box('paint', 1.0, 1.4, v1 + 0.3, v1 + 0.34, F + 0.35, F + 0.7, 0x26272c, skip=''); k.tube('paint', [(u1 + 0.18, 0.9, -0.2), (u1 + 0.18, 0.9, H + 1.4)], 0.03, 0xb9bfc4, 6)
    return shaded(aged(k), 1.8, 0.76, paint=False)


def deck():
    """The stand to look on from: three steps of steel grating, its rails, a stair at its side."""
    k = Kit(); u = 2.8
    for i in range(3):
        y, a = 0.55 + 0.42 * i, 1.7 - 1.5 * i
        k.box('metal', -u, u, a - 1.5, a, y - 0.05, y, 0x9da4aa, skip=''); k.box('metal', -u, u, a - 0.02, a + 0.02, y - 0.42, y - 0.05, 0x7e858c, skip='')
        k.box('wood', -u, u, a - 1.42, a - 1.08, y + 0.4, y + 0.44, dim(0xa79a88, R.uniform(0.92, 1.06)), skip=''); [k.box('metal', b - 0.025, b + 0.025, a - 1.3, a - 1.2, y, y + 0.4, 0x7e858c, skip='') for b in (-2.5, 0.0, 2.5)]
        for b in (-u + 0.05, 0.0, u - 0.05): k.tube('metal', [(b, a - 0.1, -0.2), (b, a - 0.1, y - 0.04)], 0.03, 0x8a9097, 6)
    for b in (-u + 0.05, 0.0, u - 0.05): k.tube('metal', [(b, -2.75, -0.2), (b, -2.75, 1.36)], 0.03, 0x8a9097, 6)
    rails(k, [(-u, 1.68, 0.55), (u, 1.68, 0.55)]); rails(k, [(-u, -2.78, 1.39), (u, -2.78, 1.39)]); rails(k, [(-u, 1.68, 0.55), (-u, -2.78, 1.39)]); rails(k, [(u, -2.78, 1.39), (u, 0.2, 0.8)])
    life(k, lambda s: LF.stairs(s, 0.0, 0.9, -0.45, 0.45, 0.0, 0.55), at=(u + 0.9, 1.1, math.pi), part='metal')
    return shaded(aged(k), 1.2, 0.7, paint=False)


def houses(): write('vantaahouses', dict(tower=tower(), hall=hall(), box=boxhouse(), terrace=terrace(), blue=blue(), yard=yard(), main=mainhouse(), timing=timing(), deck=deck()))


if __name__ == '__main__':
    if 'small' in WHAT: small()
    if 'houses' in WHAT: houses()
