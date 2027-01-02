"""The drift loop's long concrete wall as it stands in July 2026 (Martin, 2 Jan 2027, with five pictures and a recording: "there is no fence inside the concrete barrier long clip zone. however
on top of the concrete barrier there is a fence ... redo this in high precision and realism in blender. also the long conrete barrier in the clipping zone has quite a bit of tire marks and
rubber laying inthe corner etc."):

    /path/to/python-with-bpy tools/riga/bikernieki/blender/loop.py        -> public/data/riga/bake/bikloop.bin      (loopmarks.py first: it paints what these shapes wear)

    loopclean, loopfleck, loopstreak, loopsmear, loopblack 1, 2     3.8   one block of the wall, 0.95 m high and 0.375 thick, from nearly clean to black with rubber
    loopheap1 .. 6, loopthin1 .. 3     3.8   crumbled rubber heaped along its foot, a hand high and creeping up the face; the thin ones where hardly anybody touches it
    loopfence1, 2, 3     3.8   the fence on its top: a square zinc post over the joint on a bolted plate, bent in over the track, chain link, eight ropes of twisted wire, two pipes; loopfencez goes on from a post and ends with one
    loopend     the post that closes a stretch        loopbits1, 2, 3     soft cones left standing up there, one stuck through the net        loopplate     a number on the net

A bay lies as walls.py's do (u along, v away from the track, v = 0 the wall's face), and whatever stands on a block is a bay of its own laid over that block's, so it sinks and leans with it. Measured off his pictures: posts 3.8 m apart,
the bend 1.9 m over the concrete, the arms half a metre in and as much up. No lettering: the words on the real cones are a firm's."""
import random
from functools import lru_cache
from bik import *
from dress import pipe, slab, tint
from loopmarks import ROPE, WIRE, row
parts.GRAIN['bikloop'] = parts.GRAIN['bikwire'] = parts.GRAIN['bikrope'] = 1.0
L, H, T = 3.8, 0.95, 0.375; E = L / 2
ZINC, ZINC2, DARK = 0xaab6c0, 0x8c98a3, 0x4d545c


def put(k, part, pts, nors, tones, uvs, lit=False):
    n = len(k.f); k._smooth(part, list(pts), list(nors), [(t,) * 3 if isinstance(t, (int, float)) else tuple(t) for t in tones])
    if len(k.f) == n: return
    f = k.f[-1]; f.lit = lit; q = pts[0]; same = all(abs(a - b) < 1e-9 for a, b in zip(f.p[0], (q[0], q[2] - k.y0, q[1]))); f.uv = list(uvs) if same else list(uvs)[::-1]
def unit(*v): l = math.sqrt(sum(x * x for x in v)) or 1; return tuple(x / l for x in v)


# ---------------------------------------------------------------- the blocks
def block(name, shift, seed, near=True):
    """A precast block between two joints: its face, its worn upper edge and its top out of the sheet, smears running along it; its corners cut, the joint dark."""
    k = Kit(); r = random.Random(seed); g, c, e = 0.013, 0.024, 0.036; a, b = -E + g, E - g; lean = lambda: r.uniform(-0.004, 0.004); top = H + lean(); S = lambda u: shift + (u + E) / L; Y = lambda y: (H - y) / H
    if not near:
        put(k, 'bikloop', [(-E, 0, 0), (E, 0, 0), (E, 0.01, H), (-E, 0.01, H)], [FRONT] * 4, [0.66, 0.66, 1, 1], [row(name, S(u), t) for u, t in ((-E, 1), (E, 1), (E, 0), (-E, 0))])
        put(k, 'bikloop', [(-E, 0.01, H), (E, 0.01, H), (E, T, H), (-E, T, H)], [UP] * 4, [1] * 4, [row('top', S(u), t) for u, t in ((-E, 0), (E, 0), (E, 1), (-E, 1))])
        put(k, 'bikloop', [(E, T, 0), (-E, T, 0), (-E, T, H), (E, T, H)], [BACK] * 4, [0.66, 0.66, 1, 1], [row('clean', -S(u), t) for u, t in ((E, 1), (-E, 1), (-E, 0), (E, 0))])
        for s in (-1, 1): put(k, 'bikloop', [(s * E, 0, 0), (s * E, T, 0), (s * E, T, H), (s * E, 0, H)], [(s, 0, 0)] * 4, [0.4, 0.4, 0.5, 0.5], [row('clean', x, t) for x, t in ((0, 1), (0.1, 1), (0.1, 0), (0, 0))])
        return k
    # its face from the left corner cut to the right one, the edge at the top rounded off in two steps
    us = [a, a + c, *[a + c + (b - a - 2 * c) * i / 4 for i in (1, 2, 3)], b - c, b]; off = [c, *[0.0] * 5, c]; turn = [(-0.75, -0.66), *[(0, -1)] * 5, (0.75, -0.66)]
    ys = [(0.0, 0.0, 0), (0.06, 0.0, 0), (0.33, 0.0, 0), (top - e, 0.0, 0), (top - 0.3 * e, 0.3 * e, 0.7), (top, e, 1)]
    for i in range(len(us) - 1):
        for j in range(len(ys) - 1):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            put(k, 'bikloop', [(us[m], off[m] + ys[n][1], ys[n][0]) for m, n in q], [unit(turn[m][0] * (1 - ys[n][2]), turn[m][1] * (1 - 0.72 * ys[n][2]), ys[n][2]) for m, n in q],
                [(0.62 if m in (0, 6) else 1.0) * (0.72 if n == 0 else 1.0) for m, n in q], [row(name, S(us[m]), min(1, Y(ys[n][0]) + (0.012 if n == 5 else 0.0))) for m, n in q])
    V = [e, 0.13, 0.25, T - 0.02]
    for i in range(1, 5):
        for j in range(3): q = [(us[i], V[j]), (us[i + 1], V[j]), (us[i + 1], V[j + 1]), (us[i], V[j + 1])]; put(k, 'bikloop', [(u, v, top) for u, v in q], [UP if v > e else unit(0, -0.28, 1) for u, v in q], [1.0] * 4, [row('top', S(u), (v - e) / (T - e)) for u, v in q])
    for m, n in ((0, 1), (5, 6)): q = [(us[m], off[m] + e), (us[n], off[n] + e), (us[n], T - 0.02), (us[m], T - 0.02)]; put(k, 'bikloop', [(u, v, top) for u, v in q], [UP] * 4, [0.8 if u in (a, b) else 1 for u, v in q], [row('top', S(u), (v - e) / (T - e)) for u, v in q])
    # behind: cast smooth, seldom looked at
    for i in range(2):
        u0, u1 = a + (b - a) * i / 2, a + (b - a) * (i + 1) / 2
        put(k, 'bikloop', [(u1, T, 0), (u0, T, 0), (u0, T, top - 0.02), (u1, T, top - 0.02)], [BACK] * 4, [0.7, 0.7, 1, 1], [row('clean', 0.37 - S(u), Y(y)) for u, y in ((u1, 0), (u0, 0), (u0, H), (u1, H))])
        put(k, 'bikloop', [(u1, T, top - 0.02), (u0, T, top - 0.02), (u0, T - 0.02, top), (u1, T - 0.02, top)], [unit(0, 1, 1)] * 4, [1.0] * 4, [row('top', S(u), 1) for u in (u1, u0, u0, u1)])
    # the joint: both blocks' ends, and the dark between them
    for s, u in ((-1, a), (1, b)):
        for v0, v1, t0, t1 in ((c, 0.09, 0.55, 0.30), (0.09, T, 0.30, 0.42)): put(k, 'bikloop', [(u, v0, 0), (u, v1, 0), (u, v1, top - 0.01), (u, v0, top - 0.01)], [(s, 0, 0)] * 4, [0.5 * t0, 0.5 * t1, t1, t0], [row('clean', x, t) for x, t in ((v0, 1), (v1, 1), (v1, 0), (v0, 0))])
        put(k, 'bikloop', [(s * E, 0.15, 0), (u, 0.15, 0), (u, 0.15, top - 0.06), (s * E, 0.15, top - 0.06)], [FRONT] * 4, [0.16] * 4, [row('clean', 0.2, 0.4)] * 4, lit=True)
    return shaded(k, reach=0.5, strength=0.45, ground=0.0)


# ---------------------------------------------------------------- rubber at its foot
def heap(name, shift, seed, near=True, thin=False):
    """Crumbs swept against the wall by every car that slides past: up its face by a hand or two, a ridge, then thinner out over the tarmac. Both ends are alike, so bays run on."""
    k = Kit(); r = random.Random(seed); p = [(r.random() * 6.28, n, 1 / n ** 0.6) for n in (1, 2, 3, 5)]; wave = lambda u, o: sum(h * math.sin(2 * math.pi * n * (u + E) / L + f + o) for f, n, h in p) / 2.2
    z0 = [wave(-E, o) for o in (0, 2.1, 4.0)]; size, out = (0.45, 0.62) if thin else (1.0, 1.0)
    def at(u, j):
        w = [wave(u, o) - z for o, z in zip((0, 2.1, 4.0), z0)]; m = size * (1 + 0.42 * w[0]); o = out * (1 + 0.16 * w[1]); d = 0.020 * w[2]
        return [(-0.005, 0.11 + 0.17 * m), (-0.013, 0.05 + 0.105 * m), (-0.055, 0.020 + 0.098 * m + 0.3 * d), (-0.13 * o, 0.016 + 0.095 * m + d), (-0.23 * o, 0.014 + 0.064 * m + d), (-0.35 * o, 0.012 + 0.026 * m + 0.4 * d), (-0.47 * o, 0.014 + 0.004 * m), (-0.60 * o, 0.011)][j]
    nu = 14 if near else 3; J = range(8) if near else (0, 1, 3, 5, 7); far = [0.0, 0.14, 0.24, 0.35, 0.49, 0.66, 0.83, 1.0]; us = [-E + L * i / nu for i in range(nu + 1)]
    P = [[(u, *at(u, j)) for j in J] for u in us]
    def N(i, j): a, b = Vector(P[max(i - 1, 0)][j]), Vector(P[min(i + 1, nu)][j]); c, d = Vector(P[i][max(j - 1, 0)]), Vector(P[i][min(j + 1, len(J) - 1)]); n = (b - a).cross(d - c); n = n if n[2] > 0 or n[1] < 0 and abs(n[1]) > abs(n[2]) else -n; return tuple((n.normalized() + Vector((0, -0.15, 0.35))).normalized())
    for i in range(nu):
        for j in range(len(J) - 1): q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; put(k, 'bikloop', [P[a][b] for a, b in q], [N(a, b) for a, b in q], [0.82 if b == 0 else 0.9 if b == 1 else 1.0 for a, b in q], [row(name, shift + (us[a] + E) / L, far[J[b]]) for a, b in q], lit=True)
    return k


# ---------------------------------------------------------------- the fence on its top
V, BEND, IN, HIGH = 0.245, H + 1.90, 0.47, 0.46                       # (the net's plane; where it bends; how far in over the track and up from there)
ROPES = [H + y for y in (0.24, 0.45, 0.66, 0.88, 1.09, 1.31, 1.52, 1.72)]
def post(k, u, near=True):
    """Square tube, 10 cm, zinc gone blue grey; a plate with four bolts; its arm leans in over the track, dark plates over the bend; a bolt at every rope."""
    v0, v1 = V + 0.012, V + 0.102; w = 0.05
    if near: slab(k, 'zinc', u - w, u + w, v0, v1, H + 0.012, BEND + 0.03, ZINC, skip='b'); slab(k, 'zinc', u - 0.10, u + 0.10, V - 0.045, V + 0.128, H, H + 0.014, ZINC2, skip='b')
    else:
        for a, b, c, d, n in ((u + w, v0, u - w, v0, FRONT), (u - w, v0, u - w, v1, (-1, 0, 0)), (u + w, v1, u + w, v0, (1, 0, 0)), (u - w, v1, u + w, v1, BACK)): k.face('paint', [(a, b, H), (c, d, H), (c, d, BEND), (a, b, BEND)], dim(ZINC, 0.94), n)
    a, b = (u, V + 0.06, BEND - 0.02), (u, V + 0.03 - IN, BEND + HIGH + 0.01)
    if not near: k.bar('paint', a, b, 0.08, 0.06, dim(ZINC, 0.94)); return
    k.bar('paint', a, b, 0.08, 0.065, ZINC, skip=''); k.box('paint', u - 0.036, u + 0.036, V + 0.01 - IN, V + 0.05 - IN, BEND + HIGH - 0.005, BEND + HIGH + 0.045, dim(DARK, 1.1), skip='')
    for s in (-1, 1):
        x = u + s * (w + 0.004); q = [(x, v1 - 0.005, BEND - 0.24), (x, v0 + 0.004, BEND - 0.24), (x, v0 - 0.02, BEND - 0.10), (x, V - 0.17, BEND + 0.115), (x, V - 0.10, BEND + 0.19), (x, v1 - 0.005, BEND + 0.025)]
        for f in ([q[0], q[1], q[2], q[5]], [q[5], q[2], q[3], q[4]]): k.face('paint', f, DARK, (s, 0, 0))
        for v, y in ((V + 0.055, BEND - 0.18), (V + 0.055, BEND - 0.07), (V - 0.10, BEND + 0.13)): k.box('paint', x - 0.006, x + 0.006, v - 0.011, v + 0.011, y - 0.011, y + 0.011, ZINC2, skip='')
        for v in (V - 0.025, V + 0.115): k.box('paint', u + s * 0.078 - 0.012, u + s * 0.078 + 0.012, v - 0.008, v + 0.008, H + 0.014, H + 0.04, ZINC2, skip='b')
    for y in ROPES: k.box('paint', u - 0.014, u + 0.014, v0 - 0.022, v0, y - 0.014, y + 0.014, dim(ZINC2, 0.9), skip='')
    for y in [(p + q) / 2 for p, q in zip(ROPES, ROPES[1:])]: k.box('paint', u - 0.009, u + 0.009, v0 - 0.008, v0, y - 0.009, y + 0.009, dim(DARK, 1.15), skip='')


def wires(k, us, rows, tone=1.0, at=0.0):
    """Chain link over a grid: rows of (height along the net in metres, a function of u that gives v and y)."""
    for a, b in zip(us, us[1:]):
        for (s0, f), (s1, g) in zip(rows, rows[1:]):
            pts = [(a, *f(a)), (b, *f(b)), (b, *g(b)), (a, *g(a))]; n = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[3]) - Vector(pts[0])).normalized(); n = n if n[1] < 0 else -n
            put(k, 'bikwire', pts, [tuple(n)] * 4, [tone] * 4, [((u + E) / WIRE, (s + at) / WIRE) for u, s in ((a, s0), (b, s0), (b, s1), (a, s1))], lit=True)


def band(k, path, over, tone=1.0, tube=False):
    """A rope, or the pipe's far form, along a path: its picture on a strip a hand high (ROPE / 4), which fades with distance where a thin thing would blink. over: the way across it."""
    w, l = (ROPE / 4, 2 * ROPE) if tube else (ROPE / 8, ROPE); o = Vector(over); n = (Vector((1, 0, 0)).cross(o)).normalized(); n = tuple(n if n[1] < 0 else -n); t = (0.5, 0.0) if tube else (1.0, 0.5)
    for a, b in zip(path, path[1:]): put(k, 'bikrope', [tuple(Vector(a) + o * w), tuple(Vector(b) + o * w), tuple(Vector(b) - o * w), tuple(Vector(a) - o * w)], [n] * 4, [tone] * 4, [((u + E) / l, v) for u, v in ((a[0], t[0]), (b[0], t[0]), (b[0], t[1]), (a[0], t[1]))], lit=True)


def fence(seed, near=True, last=False):
    k = Kit(); r = random.Random(seed); u0 = E if last else -E; post(k, u0, near); n = 8 if near else 2; us = [-E + L * i / n for i in range(n + 1)]; bow = lambda u: 1 - (u / E) ** 2
    out = [r.uniform(0.006, 0.024) for _ in range(5)]; f = [r.random() * 6.28 for _ in range(12)]; drop = 0.05 + 0.03 * r.random()                                                    # (it has been leaned on: bulges, no two fields alike)
    net = lambda y, i: (lambda u: (V - (out[i] * bow(u) * (1 + 0.5 * math.sin(3 * u + f[i])) if near else 0.01), y + (0.006 * math.sin(2.3 * u + f[i + 5]) * bow(u) if near and 0 < i < 4 else 0)))
    up = lambda t: (lambda u: (V - IN * t, BEND + HIGH * t - drop * t * bow(u)))
    y0, y1 = H + 0.035, BEND
    low = [(y - H, net(y, i)) for i, y in enumerate([y0, H + 0.5, H + 1.0, H + 1.45, y1] if near else [y0, y1])]; l = BEND - H; arm = math.hypot(IN, HIGH); wires(k, us, low + [(l + arm * t, up(t)) for t in ((0.5, 1.0) if near else (1.0,))])
    lean = unit(0, -IN, HIGH); stand = (0, 0, 1)
    if not near:
        for y, v in ((BEND, V + 0.02), (H + 0.05, V + 0.015)): band(k, [(-E, v, y), (E, v, y)], stand, 1.0, True)
        band(k, [(-E, V - IN, BEND + HIGH), (0, V - IN, BEND + HIGH - drop), (E, V - IN, BEND + HIGH)], lean); return k
    # the pipe at the bend and the bright one on the concrete, the net's ends wound round it
    pipe(k, [(-E, V + 0.028, BEND - 0.004), (E, V + 0.028, BEND - 0.004)], 0.025, ZINC, 'zinc', 7); pipe(k, [(-E, V + 0.012, H + 0.045), (E, V + 0.012, H + 0.045)], 0.018, 0xc3ccd3, 'zinc', 6)
    for v in (V - 0.012, V + 0.036):
        q = [(-E, v, H + 0.022), (E, v, H + 0.022), (E, v, H + 0.068), (-E, v, H + 0.068)]; put(k, 'bikwire', q, [FRONT] * 4, [0.9] * 4, [(a / WIRE * 1.9, b / WIRE * 1.1) for a, b in ((0, 0.01), (L, 0.01), (L, 0.05), (0, 0.05))], lit=True)
    # eight ropes of twisted wire before the net, and two along the arms: each hangs its own way
    for i, y in enumerate(ROPES + [None, None]):
        if y: s, a, h = r.uniform(0.006, 0.05), r.uniform(0.002, 0.008), r.random() * 6.28; path = [(u, V - 0.02 - out[min(4, i // 2)] * bow(u), y - s * bow(u) + a * math.sin(4.1 * u + h) * bow(u)) for u in us]
        else: t = 0.52 if i == len(ROPES) else 1.0; path = [(u, V - IN * t - 0.01, BEND + HIGH * t - (drop * t + (0.012 if t < 1 else 0)) * bow(u) + 0.004) for u in us]
        band(k, path, stand if y else lean, 1.0 if i % 3 else 0.86)
    return shaded(k, reach=0.35, strength=0.4)


def endpost(near=True): k = Kit(); post(k, E, near); return shaded(k, reach=0.35, strength=0.4) if near else k


# ---------------------------------------------------------------- what stands about on it
def cone(col, near=True, seed=1.0, stuck=False):
    """A soft cone as high as a table, a square black foot, a black tip, tyre marks on it; the stuck one went half through the net, its tip over the track."""
    k = Kit(); C = 1.02; n = 14 if near else 6; lean = lambda y: (0.03 * (y / C) ** 2 * math.sin(seed), 0.025 * (y / C) ** 2 * math.cos(seed)); R = lambda y: 0.215 * (1 - y / C) + 0.045
    k.box('paint', -0.27, 0.27, -0.20, 0.20, 0.0, 0.035, 0x2f3036); ys = [0.035, 0.09, 0.32, 0.6, 0.86, 0.94] if near else [0.035, 0.94]
    if near: pipe(k, [(*lean(y), y) for y in ys], [R(y) + (0.02 if y < 0.05 else 0) for y in ys], col, 'plastic', n); pipe(k, [(*lean(y), y) for y in (0.94, 1.0, C)], [R(0.94) + 0.003, R(1.0) + 0.002, 0.02], 0x2f3036, 'plastic', n, caps=True)
    else: k.tube('paint', [(0, 0, 0.035), (*lean(0.94), 0.94)], 0.14, col, 6)
    if near: shaded(k, reach=0.4, strength=0.5)
    if stuck:
        # (lying along -v and a little down, its foot behind the net, 1 m over the concrete)
        d = unit(0.55, -0.80, -0.22); a = Vector(d); b = a.cross(Vector((0, 0, 1))).normalized(); c = b.cross(a); o = Vector((0, V + 0.34, H + 1.16))
        for f in k.f:
            g = lambda p: o + b * p[0] + c * p[2] + a * p[1]; h = lambda p: b * p[0] + c * p[2] + a * p[1]; f.p = [(q[0], q[2], q[1]) for q in map(g, f.p)]
            if f.smooth: f.smooth = [(q[0], q[2], q[1]) for q in map(h, f.smooth)]
            x = h(f.n); f.n = (x[0], x[2], x[1])
    return k


def bits(*those, near=True):
    """Such cones on one block: (colour, its lean, where along it, how far in, turned, stuck in the net)."""
    k = Kit()
    for col, seed, u, v, turn, stuck in those:
        o = cone(col, near, seed, stuck); c, s = math.cos(turn), math.sin(turn); g = lambda p: (p[0] * c + p[2] * s, p[1], p[2] * c - p[0] * s)
        for f in o.f:
            f.p = [(a + u, b + (0 if stuck else H), e + v) for a, b, e in (f.p if stuck else map(g, f.p))]
            if not stuck:
                f.n = g(f.n)
                if f.smooth: f.smooth = [g(q) for q in f.smooth]
        k.f.extend(o.f)
    return k


def plate():
    """A number in a plastic sleeve, tied to the net."""
    k = Kit(); k.box('paint', -0.105, 0.105, V - 0.045, V - 0.037, H + 0.98, H + 1.28, 0xf2f2ee, skip=''); y = H + 1.05
    for u0, u1, a, b in ((-0.05, 0.05, 0.14, 0.165), (-0.05, 0.05, 0.07, 0.092), (-0.05, 0.05, 0.0, 0.025), (0.026, 0.05, 0.08, 0.16), (-0.05, -0.026, 0.0, 0.16), (0.026, 0.05, 0.0, 0.08)): k.face('paint', [(u1, V - 0.047, y + a), (u0, V - 0.047, y + a), (u0, V - 0.047, y + b), (u1, V - 0.047, y + b)], 0x2c2e36, FRONT)
    return k


if __name__ == '__main__':
    M = {}
    for i, n in enumerate(('clean', 'fleck', 'streak', 'smear', 'black')):
        for j in (1, 2):
            for near in (True, False): M[f'loop{n}{j}' + ('' if near else 'far')] = lambda n=n, j=j, near=near, s=10 * i + j: block(n, 0.47 * (j - 1), s, near)
    for j in range(6):
        for near in (True, False): M[f'loopheap{j + 1}' + ('' if near else 'far')] = lambda j=j, near=near: heap(f'heap{j % 3 + 1}', 0.5 * (j // 3), 60 + j, near)
    for j in range(3):
        for near in (True, False): M[f'loopthin{j + 1}' + ('' if near else 'far')] = lambda j=j, near=near: heap(f'heap{j + 1}', 0.25, 80 + j, near, True); M[f'loopfence{j + 1}' + ('' if near else 'far')] = lambda j=j, near=near: fence(90 + j, near)
    YELLOW, RED, ORANGE = 0xe4d33a, 0xd2483a, 0xe2713c
    for near in (True, False):
        x = '' if near else 'far'; M['loopfencez' + x] = lambda near=near: fence(95, near, True); M['loopend' + x] = lambda near=near: endpost(near)
        for i, those in enumerate((((YELLOW, 1.0, -E + 0.36, 0.14, 0.12, False), (RED, 3.1, E - 0.38, 0.15, -0.2, False)), ((ORANGE, 2.4, E - 0.5, 0.17, 0.3, False),), ((YELLOW, 1.7, E - 0.36, 0.13, -0.1, False), (YELLOW, 2.0, -0.55, 0.0, 0.0, True)))):
            M[f'loopbits{i + 1}{x}'] = lambda near=near, those=those: bits(*those, near=near)
    M['loopplate'] = plate; bake('loop', M)
