"""What whole houses are built of (Martin, 23 Dec 2026: "ill add some houses / parts of rõngu which are important to be with good
detail ... use of course blender as previously"): walls of boards, bricks, panels and plaster laid course by course round
their windows, casements and doors, roofs of eternit, folded sheet, steel tiles and clay with their eaves, gutters and
chimneys, railings, steps, fences. places.py beside this puts the houses together.

A house is written in a frame of its own: s along its front to the right as seen from before it, r out towards the viewer,
y up from its own ground; `placed` turns it to where it stands (world metres) in its file's frame. The corners, the shade and
the files are tools/tartu/blender/street.py's; src/world/tartu/landmarks.js sets a file down.

Pieces: what landmarks.py has, `render` (clean new plaster: a fine even grain without spots, half the shade in its corners), `wood` (boards: the wood's grain), `clear` (a railing's tinted glass) and `trim`: glazing bars, waves of eternit, folds, gutters,
handles, what nobody sees from across the field. The game draws it near the car alone.
"""
import importlib.util
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('rongumarks', os.path.join(HERE, 'landmarks.py'))      # (by its path: Tartu's has the same name)
marks = importlib.util.module_from_spec(spec); spec.loader.exec_module(marks)
R, S, T, noise, dense = marks.R, marks.S, marks.T, marks.noise, marks.dense
from landmarks import GLASS, Face, bar_on, cuts, mix, mould, quad, rnd      # noqa: E402
from street import pipe, shade, turned                            # noqa: E402

PIECES = ('wall', 'render', 'wood', 'board', 'stone', 'brick', 'glass', 'clear', 'lit', 'trim')


class Ground:
    """The game's own ground round a file's middle (ground.json: world.heightAt every 2 m, centimetres), and the file's frame."""
    def __init__(g, name, C, t=(1.0, 0.0), y0=0.0):
        d = json.load(open(os.path.join(HERE, 'ground.json')))[name]; g.d, g.C, g.t, g.n, g.y0, g.name = d, C, t, (-t[1], t[0]), y0, name

    def world(g, x, z):
        d = g.d; i, j = (x - d['x0']) / d['step'], (z - d['z0']) / d['step']; N, M = len(d['cm'][0]) - 2, len(d['cm']) - 2
        a, b = max(0, min(N, int(i))), max(0, min(M, int(j))); f, h, c = min(1, max(0, i - a)), min(1, max(0, j - b)), d['cm']
        return ((c[b][a] * (1 - f) + c[b][a + 1] * f) * (1 - h) + (c[b + 1][a] * (1 - f) + c[b + 1][a + 1] * f) * h) / 100

    def uv(g, x, z): dx, dz = x - g.C[0], z - g.C[1]; return dx * g.t[0] + dz * g.t[1], dx * g.n[0] + dz * g.n[1]


class At:
    """A house's own frame: its corner O and the way t its front runs to the right (world), its y 0 at y (world)."""
    def __init__(s, g, O, t, y):
        l = math.hypot(*t); s.g, s.O, s.t, s.y = g, O, (t[0] / l, t[1] / l), y; s.n = (-s.t[1], s.t[0])
        s.c, s.s = s.t[0] * g.t[0] + s.t[1] * g.t[1], s.t[0] * g.n[0] + s.t[1] * g.n[1]; s.u, s.v = g.uv(*O)

    def xz(s, a, r): return s.O[0] + s.t[0] * a + s.n[0] * r, s.O[1] + s.t[1] * a + s.n[1] * r
    def ground(s, a, r): return s.g.world(*s.xz(a, r)) - s.y
    def point(s, p): return s.u + p[0] * s.c - p[1] * s.s, s.v + p[0] * s.s + p[1] * s.c, p[2] + s.y - s.g.y0
    def way(s, o): return o[0] * s.c - o[1] * s.s, o[0] * s.s + o[1] * s.c, o[2]

    def floor(s, k, a0, a1, r0, r1, st=2.0):
        """The ground under it, for the shade."""
        A, B = dense([a0, a1], st), dense([r0, r1], st)
        k.floor = (k.floor or []) + [[s.point((a, c, s.ground(a, c))), s.point((b, c, s.ground(b, c))), s.point((b, d, s.ground(b, d))), s.point((a, d, s.ground(a, d)))] for a, b in zip(A, A[1:]) for c, d in zip(B, B[1:])]


BOX = [((0, 2, 4), (1, 2, 4), (1, 3, 4), (0, 3, 4), (0, 0, -1)), ((0, 2, 5), (1, 2, 5), (1, 3, 5), (0, 3, 5), (0, 0, 1)), ((0, 2, 4), (1, 2, 4), (1, 2, 5), (0, 2, 5), (0, -1, 0)),
       ((0, 3, 4), (1, 3, 4), (1, 3, 5), (0, 3, 5), (0, 1, 0)), ((0, 2, 4), (0, 3, 4), (0, 3, 5), (0, 2, 5), (-1, 0, 0)), ((1, 2, 4), (1, 3, 4), (1, 3, 5), (1, 2, 5), (1, 0, 0))]


def cut(P, C, a, w):
    """A face cut off at s = a (kept: where w * (s - a) >= 0), its corners' colours with it."""
    out, col = [], []
    for i in range(len(P)):
        p, q = P[i], P[(i + 1) % len(P)]; x, y = w * (p[0] - a), w * (q[0] - a)
        if x >= 0: out.append(p); col.append(C[i])
        if x * y < 0: t = x / (x - y); out.append(lerp(p, q, t)); col.append(mix(C[i], C[(i + 1) % len(P)], t))
    return out, col


def placed(k, at, fn, keep=None):
    """fn builds in the house's own frame. keep (s from, to): only that stretch of it."""
    q = S.Kit(); q.parts = {p: [] for p in k.parts}; q.ground = at.ground
    fn(q)
    for p, parts in q.parts.items():
        for kind, geo, col, *rest in parts:
            if kind == 'smooth':
                V, F, O = geo
                if keep: F = [f for f in F if keep[0] <= sum(V[i][0] for i in f) / len(f) < keep[1]]; used = sorted({i for f in F for i in f}); to = {i: j for j, i in enumerate(used)}; O = O if len(O) != len(V) else [O[i] for i in used]; V, F = [V[i] for i in used], [tuple(to[i] for i in f) for f in F]
                if F: k.parts[p].append(('smooth', ([at.point(v) for v in V], F, [at.way(o) for o in O]), col))
                continue
            for faces, o in ([([[tuple(geo[i] for i in x) for x in (a, b, c, d)]], o) for a, b, c, d, o in BOX] if kind == 'box' else [(geo, rest[0])]):
                if not keep: k.parts[p].append(('quads', [[at.point(v) for v in x] for x in faces], col, at.way(o))); continue
                for x in faces:
                    c = list(col) if isinstance(col, (list, tuple)) else [col] * len(x); x = list(x)
                    if min(v[0] for v in x) < keep[0]: x, c = cut(x, c, keep[0], 1)
                    if len(x) > 2 and max(v[0] for v in x) > keep[1]: x, c = cut(x, c, keep[1], -1)
                    if len(x) > 2: k.parts[p].append(('quads', [[at.point(v) for v in x]], c, at.way(o)))


def unit(name, at, fn, mid, size, low=-0.7, kinds=('house',), keep=None):
    """A unit of a file: one house. mid (s, r, y): its middle; size (s0, s1, r0, r1): the ground shown under it."""
    def make(k):
        p = at.point(mid); k.at = (p[0], p[2], p[1]); k.low = at.y - at.g.y0 + low; at.floor(k, *size); placed(k, at, fn, keep)
    return (name, list(kinds), make, PIECES)


def split(name, at, fn, cuts, r, y, **how):
    """A house longer than a unit may be (its corners reach 16 m from the unit's middle): the same house once a stretch of its front, cut at `cuts`. r (from, to): how far it reaches back and out."""
    return [unit(f'{name}{i}', at, fn, ((a + b) / 2, (r[0] + r[1]) / 2, y), (a - 1.5, b + 1.5, r[0] - 1.5, r[1] + 1.5), keep=(a, b), **how) for i, (a, b) in enumerate(zip(cuts, cuts[1:]))]


# ------------------------------------------------------------------ walls, each a way to lay a stretch of a Face: fn(k, f, s0, s1, y0, y1, holes, lo, d)
def clip(P, lo): return R.under(P, lo) if lo else P


def apart(a, b, holes):
    """A stretch a to b without the holes (from, to)."""
    out, x = [], a
    for p, q in sorted(holes):
        if p > x + 0.01: out.append((x, min(p, b)))
        x = max(x, q)
        if x >= b: break
    if b > x + 0.01: out.append((x, b))
    return out


def worn(col, old, seed, amt=0.9):
    def tone(f, s, y, j=0):
        p = f.at(s, 0, 0); x = p[0] * 0.8 + p[1] * 1.2; w = 0.55 * noise((seed, 1), x / 2.7, y / 1.9) + 0.45 * noise((seed, 2), x / 0.6, y / 3.0)
        return mix(col, old, min(1.0, amt * max(0.0, w - 0.35) * 1.6))
    return tone


def plaster(col, old=None, seed=0, amt=0.8, foot=0.7, to='wall', step=1.6):
    """Render, roughcast, bricks: one face, each corner its own tone, darker at its foot."""
    skin = marks.Skin(col, old if old is not None else shade(col, 0.86), seed, amt, foot)
    return lambda k, f, s0, s1, y0, y1, holes, lo, d: marks.plaster(k, f, s0, s1, y0, y1, skin, [(*h[:4],) for h in holes], lo, d, step, to)


def lap(col, old=None, seed=0, pitch=0.16, tone=0.12, to='wood', amt=0.8, lean=0.014, under=0.45):
    """Boards laid level, each leaning out over the one under it (`under`: how dark its foot is, lighter on pale boards, or it is a row of dots from afar)."""
    t = worn(col, old if old is not None else shade(col, 0.82), seed, amt)

    def fn(k, f, s0, s1, y0, y1, holes, lo, d):
        n = max(1, round((y1 - y0) / pitch)); h = (y1 - y0) / n
        for j in range(n):
            a, b = y0 + h * j, y0 + h * (j + 1); m = (a + b) / 2
            for p, q in apart(s0, s1, [(x[0], x[1]) for x in holes if x[2] < m < x[3]]):
                if lean and (not lo or a < min(lo(p), lo(q))): f.quad(k, 'trim', [(p, d, a), (q, d, a), (q, d + lean, a), (p, d + lean, a)], shade(col, under), (0, 0.3, -1))
                x = p
                while x < q - 1e-6:                                              # (boards 2 to 5 m long, their joints never over one another)
                    e = x + 2.2 + 3.0 * rnd(seed, j, round(x, 2)); e = q if q - e < 1.2 else e
                    P = clip([(x, a), (e, a), (e, b), (x, b)], lo); c = 1 - tone / 2 + tone * rnd(seed, j, round(x, 2), 1)
                    if len(P) > 2: f.quad(k, to, [(s, d + lean * (1 - (y - a) / h), y) for s, y in P], [shade(t(f, s, y), c * (0.9 if y < a + 0.02 else 1.02)) for s, y in P], (0, 1, 0.1))
                    x = e
    return fn


def upright(col, old=None, seed=0, pitch=0.15, tone=0.16, to='board', amt=0.8, joint=0.009):
    """Boards standing side by side, a dark line where two meet (board: wood whose grain runs upwards)."""
    t = worn(col, old if old is not None else shade(col, 0.82), seed, amt)

    def fn(k, f, s0, s1, y0, y1, holes, lo, d):
        n = max(1, round((s1 - s0) / pitch)); w = (s1 - s0) / n
        for i in range(n):
            a, b = s0 + w * i, s0 + w * (i + 1)
            C = sorted({a, b, *(x for h in holes for x in h[:2] if a < x < b)})                    # (a board a window cuts is cut there)
            for a_, b_ in zip(C, C[1:]):
                for p, q in apart(y0, y1, [(x[2], x[3]) for x in holes if x[0] < (a_ + b_) / 2 < x[1]]):
                    P = clip([(a_, p), (b_, p), (b_, q), (a_, q)], lo); c = 1 - tone / 2 + tone * rnd(seed, i, round(p, 1))
                    if len(P) > 2: f.quad(k, to, [(s, d, y) for s, y in P], [shade(t(f, s, y), c * (0.86 if y < y0 + 0.02 else 1)) for s, y in P])
            if i and joint:
                for p, q in apart(y0, y1, [(x[2], x[3]) for x in holes if x[0] - 0.02 < a < x[1] + 0.02]):
                    P = clip([(a - joint / 2, p), (a + joint / 2, p), (a + joint / 2, q), (a - joint / 2, q)], lo)
                    if len(P) > 2: f.quad(k, 'trim', [(s, d + 0.003, y) for s, y in P], shade(col, 0.5))
    return fn


def slabs(col, w=2.4, h=3.0, seed=0, tone=0.04, joint=0.012, dark=0.72, to='wall', off=0.0, old=None, amt=0.7, ring=0.0):
    """Big panels with thin joints between them. ring: metres in from its edges a panel is cut once more, or one with no opening in it has all
    its corners where the shade is and is dark from end to end."""
    t = worn(col, old if old is not None else shade(col, 0.9), seed, amt); rim = lambda u, v: [(u + ring, v - ring)] if ring and v - u > 3 * ring else []; edge = max(0.15, 1.7 * ring)

    def fn(k, f, s0, s1, y0, y1, holes, lo, d):
        g = joint / 2; S0 = [s0] + [x for x in (off + w * i for i in range(-40, 80)) if s0 + edge < x < s1 - edge] + [s1]; n = max(1, round((y1 - y0) / h))
        ys = [y0 + (y1 - y0) * i / n for i in range(n + 1)]
        for i, (a, b) in enumerate(zip(S0, S0[1:])):
            for j, (c, e) in enumerate(zip(ys, ys[1:])):
                q = 1 - tone / 2 + tone * rnd(seed, i, j); H = [x for x in holes if x[0] < b and x[1] > a and x[2] < e and x[3] > c]
                ss, yy = cuts(a + g * (i > 0), b - g * (b < s1), [(x[0], x[1]) for x in H] + rim(a, b), 0.2), cuts(c + g * (j > 0), e - g * (e < y1), [(x[2], x[3]) for x in H] + rim(c, e), 0.2)
                for p, r in zip(ss, ss[1:]):
                    for u, v in zip(yy, yy[1:]):
                        if any(x[0] < (p + r) / 2 < x[1] and x[2] < (u + v) / 2 < x[3] for x in H): continue
                        P = clip([(p, u), (r, u), (r, v), (p, v)], lo)
                        if len(P) > 2: f.quad(k, to, [(s, d, y) for s, y in P], [shade(t(f, s, y), q) for s, y in P])
            if i:
                for p, q in apart(y0, min(y1, lo(a)) if lo else y1, [(x[2], x[3]) for x in holes if x[0] < a < x[1]]): f.rect(k, to, a - g, a + g, p, q, d, shade(col, dark))
        for y in ys[1:-1]:
            for p, q in apart(s0, s1, [(x[0], x[1]) for x in holes if x[2] < y < x[3]]): f.rect(k, to, p, q, y - g, y + g, d, shade(col, dark))
    return fn


def top(fn, *kinks):
    """The line a wall ends at, fn(s), and where along it that line breaks (under a ridge)."""
    fn.kinks = kinks; return fn


def wall(k, f, s0, s1, bands, holes=(), lo=None, d=0.0):
    """A wall as bands one over the other: bands (y0, y1, how it is laid); holes: (s0, s1, y0, y1)."""
    S0 = [s0, *(x for x in getattr(lo, 'kinks', ()) if s0 < x < s1), s1]
    for y0, y1, lay in bands:
        for a, b in zip(S0, S0[1:]): lay(k, f, a, b, y0, y1, [h for h in holes if h[2] < y1 and h[3] > y0 and h[0] < b and h[1] > a], lo, d)


# ------------------------------------------------------------------ what goes into them
WHITE, WHITED = 0xe4e0da, 0xc9c5c0


def beam(k, to, a, b, w, h, col, ends=True, c=0.0):
    """A plank from a to b (s, r, y), w thick across and h high, its foot at a and b."""
    l = math.hypot(b[0] - a[0], b[1] - a[1])
    if l < 1e-6: x = (1.0, 0.0)
    else: x = (-(b[1] - a[1]) / l, (b[0] - a[0]) / l)
    P = lambda p, i, j: (p[0] + x[0] * i * w / 2, p[1] + x[1] * i * w / 2, p[2] + j * h)
    for (i, j), (e, g), o, t in (((-1, 0), (-1, 1), (-x[0], -x[1], 0), 0.97), ((1, 0), (1, 1), (x[0], x[1], 0), 0.97), ((-1, 1), (1, 1), (0, 0, 1), 1.04), ((-1, 0), (1, 0), (0, 0, -1), 0.8)):
        quad(k, to, [P(a, i, j), P(b, i, j), P(b, e, g), P(a, e, g)], shade(col, t), o)
    if ends:
        for p, q in ((a, b), (b, a)): quad(k, to, [P(p, -1, 0), P(p, 1, 0), P(p, 1, 1), P(p, -1, 1)], shade(col, 0.94), tuple((p[i] - q[i]) if i < 2 else 0 for i in range(3)))


def post(k, to, s, r, y0, y1, w, col, d=None):
    """A square post."""
    d = d or w; k.box(to, s - w / 2, s + w / 2, r - d / 2, r + d / 2, y0, y1, col)


def tube(k, path, r, col, n=6, to='trim'): pipe(k, path, r, n, col, to)


def casing(k, f, h, w, d0, d1, col, foot=True, head=None, to='wall'):
    """Boards round an opening."""
    a, b, y0, y1 = h
    for s0, s1, p, q in ((a - w, a, y0 - (w if foot else 0), y1), (b, b + w, y0 - (w if foot else 0), y1), (a - w, b + w, y1, y1 + (head or w)), *(((a, b, y0 - w, y0),) if foot else ())):
        f.block(k, to, s0, s1, d0, d1, p, q, col, 0.006, flat=True)


def win(k, f, h, frame=WHITE, cas=None, casw=0.1, deep=0.09, us=1, ys=(), sill=None, seed=0, d=0.0, bar=0.05, edge=0.07, pane=None, foot=True, rev=None, blind=0.0, head=None, inner=None, to='glass'):
    """A window in its hole h (s0, s1, y0, y1): us leaves side by side (or where its bars stand, 0 to 1), ys its rails (0 to 1). cas: the colour of the boards round it.
    blind: how far down a blind hangs behind the glass; inner: the leaves have frames of their own of this colour."""
    a, b, y0, y1 = h; g = d - deep; tone = pane or T.sky(seed)
    T.hollow(k, f, a, b, y0, y1, d, deep, rev or (cas if cas is not None else frame))
    U = [a + (b - a) * i / us for i in range(us + 1)] if isinstance(us, int) else [a, *(a + (b - a) * x for x in us), b]; Y = [y0, *(y0 + (y1 - y0) * y for y in ys), y1]
    for i, (p, q) in enumerate(zip(U, U[1:])):
        for j, (u, v) in enumerate(zip(Y, Y[1:])):
            kind, lo, hi = tone(i, j); kind = to if kind == 'glass' else kind
            f.quad(k, kind, [(p, g, u), (q, g, u), (q, g, v), (p, g, v)], lo if hi is None else [lo, lo, hi, hi])
            if inner is not None or us == 1 or q - p > 0.3:
                w = 0.035
                for s0, s1, t0, t1 in ((p + edge * 0.7, p + edge * 0.7 + w, u + edge * 0.7, v - edge * 0.7), (q - edge * 0.7 - w, q - edge * 0.7, u + edge * 0.7, v - edge * 0.7), (p + edge * 0.7, q - edge * 0.7, u + edge * 0.7, u + edge * 0.7 + w), (p + edge * 0.7, q - edge * 0.7, v - edge * 0.7 - w, v - edge * 0.7)):
                    f.rect(k, 'trim', s0, s1, t0, t1, g + 0.012, shade(inner if inner is not None else frame, 0.9))
    if blind: f.rect(k, 'wall', a + edge, b - edge, y1 - (y1 - y0) * blind, y1 - edge, g + 0.004, 0xd6d0c4)
    for i, u in enumerate(U):
        e = edge if i in (0, len(U) - 1) else bar; x = u if i == 0 else u - e if i == len(U) - 1 else u - e / 2; bar_on(k, f, x, x + e, y0, y1, g, g + 0.045, frame, 'wall' if e == edge else 'trim' if bar < 0.04 else 'wall')
    for j, y in enumerate(Y):
        e = edge if j in (0, len(Y) - 1) else bar; x = y if j == 0 else y - e if j == len(Y) - 1 else y - e / 2; bar_on(k, f, a, b, x, x + e, g, g + 0.04, frame, 'wall' if e == edge else 'trim' if bar < 0.04 else 'wall')
    if cas is not None: casing(k, f, h, casw, d, d + 0.025, cas, foot and sill is None, head)
    if sill is not None: f.block(k, 'wall', a - 0.05, b + 0.05, d - 0.01, d + 0.07, y0 - 0.045, y0, sill, 0.008)
    return h


def door(k, f, h, col, cas=None, casw=0.1, deep=0.07, seed=0, d=0.0, style='planks', glass=None, handle=1, to='wood', leaves=1, light=0.0, frame=None):
    """A door in its hole: style planks (upright boards), panel (a leaf with raised fields) or plain. glass (s0, s1, y0, y1), 0 to 1 of each leaf: its pane. light: the
    height of a fanlight over it. handle: the side it is on (1 right, 0 none)."""
    a, b, y0, y1 = h; g = d - deep; T.hollow(k, f, a, b, y0, y1, d, deep, frame if frame is not None else cas if cas is not None else col)
    if light:
        win(k, f, (a, b, y1 - light, y1), frame if frame is not None else col, None, deep=deep - 0.01, us=max(1, round((b - a) / 0.45)), seed=(seed, 'l'), d=d, edge=0.05); y1 -= light
    w = (b - a) / leaves; f.rect(k, 'wall', a, b, y0, y1, g, shade(col, 0.22))                                   # (dark between the leaves)
    for i in range(leaves):
        p, q = a + w * i + 0.012, a + w * (i + 1) - 0.012; G = [(p + (q - p) * glass[0], p + (q - p) * glass[1], y0 + (y1 - y0) * glass[2], y0 + (y1 - y0) * glass[3])] if glass else []
        if style == 'planks': upright(col, seed=(seed, i), pitch=0.13, tone=0.14, to='board' if to == 'wood' else to, amt=0.5)(k, f, p, q, y0, y1, G, None, g + 0.02)
        else: T.plain(k, f, p, q, y0, y1, g + 0.02, col, G, to, 0.0, (seed, i), 9.0)
        if style == 'panel':
            for c, e in ((0.07, 0.4), (0.5, 0.92)):
                if glass and glass[2] < e and glass[3] > c: continue
                f.block(k, to, p + (q - p) * 0.16, q - (q - p) * 0.16, g + 0.02, g + 0.04, y0 + (y1 - y0) * c, y0 + (y1 - y0) * e, shade(col, 1.05), 0.03, flat=True)
        for x in G:
            f.rect(k, 'glass', *x, g + 0.012, shade(GLASS, 0.9)); casing(k, f, (x[0] + 0.03, x[1] - 0.03, x[2] + 0.03, x[3] - 0.03), 0.05, g + 0.02, g + 0.04, shade(col, 1.05))
        if handle:
            s = (q - 0.09 if (handle > 0) != (leaves == 2 and i == 1) else p + 0.09); f.block(k, 'trim', s - 0.02, s + 0.02, g + 0.02, g + 0.035, y0 + 0.92, y0 + 1.12, 0x8b8b90, 0.004); f.block(k, 'trim', s - (0.1 if handle > 0 else 0), s + (0 if handle > 0 else 0.1), g + 0.05, g + 0.07, y0 + 1.02, y0 + 1.045, 0xa7a7ad, 0.004)
    if cas is not None: casing(k, f, h if not light else (a, b, y0, y1 + light), casw, d, d + 0.025, cas, False)
    return h


# ------------------------------------------------------------------ roofs: a slope is its eave from left to right as seen from before it, then its top right and top left, (s, r, y) each
def lerp(p, q, t): return tuple(a + (b - a) * t for a, b in zip(p, q))


def slope(k, P, how, out, seed=0, col=0x8d8a8c, old=None, tone=0.1, rows=1.15, cols=1.12, amt=0.8, waves=0.2, to='wall', fine='trim'):
    """how: eternit (waved sheets, lichen on them), folds (sheet with standing seams), tiles (pressed steel or clay: courses and waves), felt (tarred strips) or flat."""
    A, B, C, D = P; up = math.dist(lerp(A, D, 0.5), lerp(B, C, 0.5)) and math.dist(lerp(A, B, 0.5), lerp(D, C, 0.5)); wide = math.dist(A, B); old = old if old is not None else shade(col, 0.8)
    at = lambda x, y: lerp(lerp(A, B, x), lerp(D, C, x), y)
    N = math.sqrt(sum(o * o for o in out)); o_ = [o / N for o in out]; lift = lambda p, h: tuple(a + o_[i] * h for i, a in enumerate(p))
    pt = lambda x, y: mix(col, old, min(1.0, amt * max(0.0, 0.5 * noise((seed, 1), x * wide / 1.9, y * up / 1.4) + 0.3 * noise((seed, 2), x * wide / 0.7, y * up / 0.6) + 0.2 * noise((seed, 3), x * wide / 5, y * up / 4) - 0.3) * 2.0))
    clean = lambda q: [x for m, x in enumerate(q) if sum(abs(u - v) for u, v in zip(x, q[m - 1])) > 1e-4]
    if how in ('eternit', 'tiles', 'felt', 'flat'):
        n, m = (max(1, round(up / rows)), max(1, round(wide / cols))) if how != 'tiles' else (max(1, round(up / 0.36)), max(1, round(wide / 2.6)))
        step = {'eternit': 0.012, 'tiles': 0.026, 'felt': 0.004, 'flat': 0}[how]
        for j in range(n):
            for i in range(m):
                x0, x1, y0, y1 = i / m, (i + 1) / m, j / n, (j + 1) / n; g = 1 - tone / 2 + tone * rnd(seed, i, j)
                q = [(x0, y0, step), (x1, y0, step), (x1, y1, 0), (x0, y1, 0)]; pts = [lift(at(x, y), h) for x, y, h in q]; cs = [shade(pt(x, y), g * (0.93 if h and how == 'tiles' else 1)) for x, y, h in q]
                keep = [a for a in range(4) if sum(abs(u - v) for u, v in zip(pts[a], pts[a - 1])) > 1e-4]
                if len(keep) > 2: quad(k, to, [pts[a] for a in keep], [cs[a] for a in keep], out)
            if step and j: quad(k, fine, [at(0, j / n), at(1, j / n), lift(at(1, j / n), step), lift(at(0, j / n), step)], shade(col, 0.55), tuple(a - b for a, b in zip(at(0.5, j / n), at(0.5, min(1, j / n + 0.1)))))
        if waves and how in ('eternit', 'tiles'):
            w = max(1, round(wide / waves)); h = 0.032 if how == 'eternit' else 0.03
            for i in range(w):
                a, b, c = (i + 0.12) / w, (i + 0.5) / w, (i + 0.88) / w
                for p, q, g in ((a, b, 1.07), (b, c, 0.9)):
                    for y0, y1 in ((0, 0.5), (0.5, 1)):
                        e = lambda x, y: lift(at(x, y), step + 0.002 + (h if x == b else 0)); X = clean([e(p, y0), e(q, y0), e(q, y1), e(p, y1)]); m_ = lerp(at(p, 0.5), at(q, 0.5), 0.5); mid = at(b, 0.5)
                        side = tuple((u - v) for u, v in zip(m_, mid)); l = math.sqrt(sum(s * s for s in side)) or 1
                        if len(X) == 4: quad(k, fine, X, [shade(pt(p, y0), g), shade(pt(q, y0), g), shade(pt(q, y1), g), shade(pt(p, y1), g)], tuple(o_[z] + side[z] / l for z in range(3)))
    else:
        n = max(1, round(wide / (cols if cols != 1.12 else 0.52)))
        for i in range(n):
            q = clean([at(i / n, 0), at((i + 1) / n, 0), at((i + 1) / n, 1), at(i / n, 1)])
            if len(q) > 2: quad(k, to, q, shade(mix(col, old, amt * 0.5 * rnd(seed, i, 'o')), 1 - tone / 2 + tone * rnd(seed, i)), out)
            if i:
                a, b = at(i / n, 0), at(i / n, 1); w = 0.018; sd = tuple((q_ - p_) / wide * w for p_, q_ in zip(A, B))
                if math.dist(a, b) > 0.3:
                    p = lambda x, j, h: lift(tuple(u + v * j for u, v in zip(x, sd)), h)
                    for j, o in ((-1, -1), (1, 1)): quad(k, fine, [p(a, j, 0), p(b, j, 0), p(b, j, 0.035), p(a, j, 0.035)], shade(col, 0.86 if j < 0 else 1.02), tuple(v * o for v in sd))
                    quad(k, fine, [p(a, -1, 0.035), p(a, 1, 0.035), p(b, 1, 0.035), p(b, -1, 0.035)], shade(col, 1.12), out)


def gable(k, s0, s1, r0, r1, e0, e1, rm, yr, how, over=0.35, eave=0.4, thick=0.1, trim=WHITE, under=None, verge=0.17, ridge=None, seed=0, gutter=None, gut=(True, True), ends=(True, True), ov=None, **kw):
    """A gable roof with its ridge along s: walls s0 to s1 and r0 to r1, its top at the walls' lines e0 (at r0) and e1 (at r1), the ridge yr at rm; over: past the gable walls (ov: each its own), eave: past
    the eaves. trim: the boards at its edges. Gives back its height at r, as the walls under it end."""
    a, b = s0 - (ov[0] if ov else over), s1 + (ov[1] if ov else over)
    k0, k1 = (yr - e0) / (rm - r0), (yr - e1) / (r1 - rm); y = lambda r: e0 + (r - r0) * k0 if r < rm else e1 + (r1 - r) * k1
    R0, R1 = r0 - eave, r1 + eave; under = under if under is not None else shade(trim, 0.86)
    slope(k, [(b, R0, y(R0)), (a, R0, y(R0)), (a, rm, yr), (b, rm, yr)], how, (0, -k0, 1), (seed, 0), **kw); slope(k, [(a, R1, y(R1)), (b, R1, y(R1)), (b, rm, yr), (a, rm, yr)], how, (0, k1, 1), (seed, 1), **kw)
    t = thick
    for r, w, g in ((R0, -1, gut[0]), (R1, 1, gut[1])):
        q = r0 if w < 0 else r1
        quad(k, 'wall', [(a, r, y(r) - t), (b, r, y(r) - t), (b, q, y(q) - t), (a, q, y(q) - t)], under, (0, 0, -1))                                     # (the boards under the eaves)
        quad(k, 'wall', [(a, r, y(r) - t - 0.05), (b, r, y(r) - t - 0.05), (b, r, y(r)), (a, r, y(r))], trim, (0, w, 0)); quad(k, 'wall', [(a, r, y(r) - t - 0.05), (b, r, y(r) - t - 0.05), (b, r - 0.03 * w, y(r) - t - 0.05), (a, r - 0.03 * w, y(r) - t - 0.05)], shade(trim, 0.8), (0, 0, -1))
        if gutter is not None and g: trough(k, (a + 0.02, r + 0.065 * w, y(r) - 0.05), (b - 0.02, r + 0.065 * w, y(r) - 0.05), gutter)
    for s, w, wallat, on in ((a, -1, s0, ends[0]), (b, 1, s1, ends[1])):
        if not on: continue
        for p, q in ((R0, rm), (rm, R1)):
            A, B = (s, p, y(p) + 0.012), (s, q, y(q) + 0.012)
            quad(k, 'wall', [(s, p, y(p) - verge), (s, q, y(q) - verge), B, A], trim, (w, 0, 0)); quad(k, 'wall', [(s - 0.03 * w, p, y(p) - verge), (s - 0.03 * w, q, y(q) - verge), (s, q, y(q) - verge), (s, p, y(p) - verge)], shade(trim, 0.8), (0, 0, -1))
            quad(k, 'wall', [(s - 0.09 * w, p, y(p) + 0.03), (s - 0.09 * w, q, y(q) + 0.03), (s + 0.012 * w, q, y(q) + 0.03), (s + 0.012 * w, p, y(p) + 0.03)], shade(trim, 1.02), (0, 0, 1))
            quad(k, 'wall', [(s, p, y(p) - t), (s, q, y(q) - t), (wallat, q, y(q) - t), (wallat, p, y(p) - t)], under, (0, 0, -1))
    c = ridge if ridge is not None else shade(kw.get('col', 0x8d8a8c), 0.92)
    for w, m in ((-1, k0), (1, k1)): quad(k, 'wall', [(a, rm, yr + 0.055), (b, rm, yr + 0.055), (b, rm + 0.17 * w, yr + 0.045 - 0.17 * m), (a, rm + 0.17 * w, yr + 0.045 - 0.17 * m)], shade(c, 1.0 if w > 0 else 0.94), (0, w * m, 1))
    return lambda r: y(r) - t


def shed(k, P, how, thick=0.12, trim=WHITE, under=None, seed=0, gutter=None, sides=(1, 1, 1, 1), **kw):
    """A roof of one slope: P eave left, eave right, top right, top left (s, r, y), its edges boarded."""
    A, B, C, D = P; u, v = [b - a for a, b in zip(A, B)], [d - a for a, d in zip(A, D)]
    o = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); o = o if o[2] > 0 else tuple(-x for x in o)
    slope(k, P, how, o, seed, **kw); dn = lambda p: (p[0], p[1], p[2] - thick); m = [sum(p[i] for p in P) / 4 for i in range(3)]
    quad(k, 'wall', [dn(p) for p in P], under if under is not None else shade(trim, 0.8), (0, 0, -1))
    for i, (p, q) in enumerate(zip(P, P[1:] + P[:1])):
        if sides[i]: quad(k, 'wall', [dn(p), dn(q), (q[0], q[1], q[2] + 0.012), (p[0], p[1], p[2] + 0.012)], trim, ((p[0] + q[0]) / 2 - m[0], (p[1] + q[1]) / 2 - m[1], 0))
    if gutter is not None:
        c = [(A[i] + B[i]) / 2 - m[i] for i in range(2)]; l = math.hypot(*c); c = [x / l * 0.065 for x in c]; trough(k, (A[0] + c[0], A[1] + c[1], A[2] - 0.05), (B[0] + c[0], B[1] + c[1], B[2] - 0.05), gutter)


def trough(k, a, b, col, r=0.062, to='trim'):
    """A gutter: half a pipe from a to b, its rim at their height."""
    l = math.hypot(b[0] - a[0], b[1] - a[1]); x = (-(b[1] - a[1]) / l, (b[0] - a[0]) / l); n = 5
    P = lambda p, i, q=r: (p[0] + x[0] * q * math.cos(math.pi * i / n), p[1] + x[1] * q * math.cos(math.pi * i / n), p[2] - q * math.sin(math.pi * i / n))
    for i in range(n):
        m = math.pi * (i + 0.5) / n; quad(k, to, [P(a, i), P(b, i), P(b, i + 1), P(a, i + 1)], shade(col, 0.98), (x[0] * math.cos(m), x[1] * math.cos(m), -math.sin(m)))
        quad(k, to, [P(a, i, r - 0.006), P(b, i, r - 0.006), P(b, i + 1, r - 0.006), P(a, i + 1, r - 0.006)], shade(col, 0.6), (-x[0] * math.cos(m), -x[1] * math.cos(m), math.sin(m)))
    for p, w in ((a, -1), (b, 1)): S.poly(k, [P(p, i) for i in range(n + 1)], shade(col, 0.95), ((b[0] - a[0]) * w, (b[1] - a[1]) * w, 0), to)


def spout(k, s, r, y1, y0, col, wallat, out=(0, 1), rr=0.042, foot=True, to='trim'):
    """A down pipe from a gutter over (s, r) at y1 back to the wall's line and down it to y0. out: the way the wall looks."""
    x, z = wallat; p = [(s, r, y1 - 0.05), (s, r, y1 - 0.16), (x, z, y1 - 0.5), (x, z, y0 + 0.16)]
    if foot: p += [(x + out[0] * 0.05, z + out[1] * 0.05, y0 + 0.08), (x + out[0] * 0.2, z + out[1] * 0.2, y0 + 0.03)]
    pipe(k, p, rr, 7, col, to)
    y = y1 - 0.8
    while y > y0 + 0.5: k.box(to, x - 0.055, x + 0.055, z - 0.055, z + 0.055, y, y + 0.03, shade(col, 0.85)); y -= 1.6


def chimney(k, s, r, w, d, y0, y1, col=0xa0604f, cap=0x8f8c8a, to='brick', pots=0, plate=False):
    for f in marks.box4(s - w / 2, s + w / 2, r - d / 2, r + d / 2):
        f.rect(k, to, 0, f.len, y0, y1 - 0.16, 0, col); f.block(k, to, -0.03, f.len + 0.03, 0, 0.035, y1 - 0.3, y1 - 0.1, shade(col, 0.94), 0.005)
    k.box('wall', s - w / 2 - 0.06, s + w / 2 + 0.06, r - d / 2 - 0.06, r + d / 2 + 0.06, y1 - 0.1, y1, cap); k.box('wall', s - w * 0.28, s + w * 0.28, r - d * 0.28, r + d * 0.28, y1, y1 + 0.012, 0x2a2628)
    for i in range(pots): turned(k, [(0.09, y1), (0.075, y1 + 0.3)], 8, shade(col, 1.05), s + (i - (pots - 1) / 2) * w * 0.5, r, to='wall')
    if plate:
        for i, j in ((-1, -1), (1, -1), (-1, 1), (1, 1)): k.box('trim', s + i * w * 0.4 - 0.012, s + i * w * 0.4 + 0.012, r + j * d * 0.4 - 0.012, r + j * d * 0.4 + 0.012, y1, y1 + 0.26, 0x77757a)
        k.box('wall', s - w / 2 - 0.08, s + w / 2 + 0.08, r - d / 2 - 0.08, r + d / 2 + 0.08, y1 + 0.26, y1 + 0.285, 0x8b898e)


# ------------------------------------------------------------------ round the house
def glassrail(k, path, y, h=1.0, post_=0x7b7068, glass=0x8d7763, pitch=1.15, foot=0.09, closed=False, out=1):
    """A railing of tinted panes between steel posts, along path (s, r) as seen from outside, left to right."""
    n = len(path)
    for i in range(n if closed else n - 1):
        f = Face(path[i], path[(i + 1) % n]); m = max(1, round(f.len / pitch))
        for j in range(m + 1):
            s = f.len * j / m
            if j == m and i < n - 2 and not closed: continue
            q = f.at(s, 0, 0); post(k, 'wall', q[0], q[1], y, y + h, 0.045, post_)
        for j in range(m):
            a, b = f.len * j / m + 0.05, f.len * (j + 1) / m - 0.05
            f.quad(k, 'clear', [(a, 0, y + foot), (b, 0, y + foot), (b, 0, y + h - 0.05), (a, 0, y + h - 0.05)], [shade(glass, 0.86), shade(glass, 0.9), shade(glass, 1.12), shade(glass, 1.08)])
        for yy, t in ((y + h - 0.045, 0.045), (y + foot - 0.035, 0.03)): beam(k, 'wall', f.at(0, 0, yy), f.at(f.len, 0, yy), 0.04, t, post_, ends=False)


def steps(k, s0, s1, r0, n, rise, run, col, y=0.0, to='wall', out=1):
    """n steps down from r0 outwards, the top one at y."""
    for i in range(n): k.box(to, s0, s1, r0, r0 + out * run * (i + 1), y - rise * (i + 1) - (0.5 if i == n - 1 else 0), y - rise * i, shade(col, 1 - 0.03 * i))


def fence(k, pts, ground, h, col, how='level', seed=0, pitch=2.2, postc=None, to='wood', board=0.095, gap=0.035, dep=0.024, posts=True, wave=0.0, over=0.05, foot=0.06):
    """A fence along pts (s, r): level (boards from post to post), pales (upright boards, their heads square, `peak` pointed) on two rails, each bay as the ground goes."""
    postc = postc if postc is not None else shade(col, 0.8)
    for a, b in zip(pts, pts[1:]):
        f = Face(a, b); m = max(1, round(f.len / pitch)); Y = [ground(*f.at(f.len * i / m, 0, 0)[:2]) for i in range(m + 1)]
        for i in range(m + 1):
            q = f.at(f.len * i / m, -0.05, 0)
            if posts: post(k, to, q[0], q[1], Y[i] - 0.3, Y[i] + h + over, 0.09, postc)
        for i in range(m):
            s0, s1, y0, y1 = f.len * i / m, f.len * (i + 1) / m, Y[i], Y[i + 1]; L = lambda s: y0 + (y1 - y0) * (s - s0) / (s1 - s0)
            if how == 'level':
                n = max(1, int((h - foot + gap) / (board + gap)))
                for j in range(n):
                    y = foot + (board + gap) * j; c = shade(col, 0.92 + 0.16 * rnd(seed, i, j))
                    for d, o in ((dep, 1), (0, -1)): f.quad(k, to, [(s0, d, L(s0) + y), (s1, d, L(s1) + y), (s1, d, L(s1) + y + board), (s0, d, L(s0) + y + board)], shade(c, 1 if o > 0 else 0.9), (0, o, 0))
                    f.quad(k, to, [(s0, 0, L(s0) + y + board), (s1, 0, L(s1) + y + board), (s1, dep, L(s1) + y + board), (s0, dep, L(s0) + y + board)], shade(c, 1.06), (0, 0, 1))
            else:
                n = max(1, round((s1 - s0) / (board + gap))); w = (s1 - s0) / n
                for j in range(n):
                    p = s0 + w * j + gap / 2; q = p + w - gap; c = shade(col, 0.9 + 0.2 * rnd(seed, i, j)); g = L((p + q) / 2); t = g + h + wave * math.sin(math.pi * (j + 0.5) / n) + 0.02 * (rnd(seed, i, j, 1) - 0.5); m_ = (p + q) / 2
                    head = [(q, t - 0.06), (m_, t), (p, t - 0.06)] if how == 'peak' else [(q, t), (p, t)]
                    for d, o in ((dep, 1), (0, -1)): k.parts[to].append(('quads', [[f.at(s, d, y) for s, y in [(p, g + foot), (q, g + foot), *head]]], shade(c, 1 if o > 0 else 0.88), f.out(0, o, 0)))
                for y in (0.3, h - 0.3): beam(k, to, f.at(s0, -0.03, L(s0) + y), f.at(s1, -0.03, L(s1) + y), 0.04, 0.08, postc, ends=False)


def slab(k, pts, ground, col, lift=0.03, to='wall', tone=0.06, seed=0, w=None, edge=0.12):
    """Paving on the ground: pts (s, r) of a quad, in pieces w each way, following the ground."""
    A, B, C, D = pts; n = max(1, round(max(math.dist(A, B), math.dist(D, C)) / (w or 1.5))); m = max(1, round(max(math.dist(A, D), math.dist(B, C)) / (w or 1.5))); g = 0.008 if w else 0
    P = lambda x, y: tuple((a + (b - a) * x) * (1 - y) + (d + (c - d) * x) * y for a, b, c, d in zip(A, B, C, D))
    for i in range(n):
        for j in range(m):
            q = [P((i + (g and 0.012)) / n, (j + (g and 0.012)) / m), P((i + 1 - (g and 0.012)) / n, (j + (g and 0.012)) / m), P((i + 1 - (g and 0.012)) / n, (j + 1 - (g and 0.012)) / m), P((i + (g and 0.012)) / n, (j + 1 - (g and 0.012)) / m)]
            quad(k, to, [(*p, ground(*p) + lift) for p in q], shade(col, 1 - tone / 2 + tone * rnd(seed, i, j)), (0, 0, 1))
    c = [sum(p[i] for p in pts) / 4 for i in (0, 1)]
    for p, q in zip(pts, pts[1:] + pts[:1]):
        N = max(1, round(math.dist(p, q) / 1.5))
        for i in range(N):
            a, b = [tuple(u + (v - u) * t / N for u, v in zip(p, q)) for t in (i, i + 1)]
            quad(k, to, [(*a, ground(*a) - edge), (*b, ground(*b) - edge), (*b, ground(*b) + lift), (*a, ground(*a) + lift)], shade(col, 0.9), ((a[0] + b[0]) / 2 - c[0], (a[1] + b[1]) / 2 - c[1], 0))


def pot(k, s, r, y, h, col, plant=None, rr=0.13):
    turned(k, [(rr * 0.72, y), (rr, y + h), (rr * 0.86, y + h), (rr * 0.8, y + h * 0.85), (0.0001, y + h * 0.86)], 9, col, s, r, to='trim')
