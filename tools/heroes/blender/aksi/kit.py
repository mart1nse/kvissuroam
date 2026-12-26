"""What the houses of Angerja tänav in Äksi share (Martin, 26 Dec 2026: "runners in äksi and the houses aeround them ... do it all in blender"):
Rõngu's house kit (tools/rongu/blender/homes.py) with the ground of this street, and the few parts these houses have that
Rõngu's have not: solar panels, roof windows, planks laid to any outline, a gable seen from its own frame.

Every wall was read square on from the Land Board's slanted air photos of 2024 and every roof from the laser flight; the photos are not in the
repository. A house is written in metres of the game: s along its front to the right as seen from before it, r out towards
the viewer, y up from its own ground (`Lot`). The outlines are the roofs' edges, as measured; a wall stands `inset` metres in.
"""
import json
import math
import os
import sys

MINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MINE, '..', '..', '..', 'rongu', 'blender'))
import homes                                                        # noqa: E402
from homes import *                                                 # noqa: F401,F403,E402
from homes import S, T, At, Face, Ground, beam, clip, door, fence, gable, lap, lerp, marks, plaster, post, quad, rnd, shade, shed, slope, top, trough, tube, turned, unit, upright, wall, win      # noqa: E402

box4 = marks.box4
S.OUT = os.path.join(S.ROOT, 'public', 'data', 'tartu', 'bake')
CELL, RIM = 0x343a55, 0xb9bcc4                                      # (a solar panel's cells and the bright frame round them)


class Street(Ground):
    """The game's own ground (ground.json: every 2 m, centimetres) round a file's middle."""
    def __init__(g, C, y0=23.0):
        g.d = json.load(open(os.path.join(MINE, 'ground.json'))); g.C, g.t, g.n, g.y0, g.name = C, (1.0, 0.0), (0.0, 1.0), y0, 'aksi'


class Lot:
    """Where a house stands: its front's ends O and E on the map (the roof's edge), and the height of its ground."""
    def __init__(l, g, O, E, base):
        l.at = At(g, O, (E[0] - O[0], E[1] - O[1]), base); l.base = base

    def h(l, s0, s1, y0, y1, inset=0.3):
        """An opening as it was measured: metres from the roof's corner and heights over the sea of the map, on a wall's own line."""
        return (s0 - inset, s1 - inset, y0 - l.base, y1 - l.base)


def low(k, f, more=0.35):
    """How deep a wall has to reach to stand in the ground all along."""
    return min(k.ground(*f.at(f.len * i / 6, 0.15, 0)[:2]) for i in range(7)) - more


def under(roof, f, *rs):
    """The line a gable wall ends at under a roof whose height is roof(r); rs: where the roof breaks."""
    a, b = f.at(0, 0, 0)[1], f.at(f.len, 0, 0)[1]
    return top(lambda s: roof(f.at(s, 0, 0)[1]), *sorted(f.len * (r - a) / (b - a) for r in rs))


def shell(k, f, hi, lay, foot=None, line=0.45, holes=(), lo=None, d=0.0, y0=None):
    """One wall from the ground to hi: its foot up to `line`, `lay` over it."""
    g = low(k, f) if y0 is None else y0
    if foot and g < line:                                                                                           # (it stands 2 cm out, with a ledge on it and closed corners)
        low_ = sorted(h for h in holes if h[2] < line); wall(k, f, -0.02, f.len + 0.02, [(g, line, foot)], low_, None, d + 0.02); x = -0.02
        for a, b in [(h[0], h[1]) for h in low_ if h[3] > line] + [(f.len + 0.02,) * 2]:
            if a > x: f.quad(k, 'wall', [(x, d + 0.02, line), (a, d + 0.02, line), (a, d, line), (x, d, line)], shade(0xa59d97, 0.95), (0, 0, 1))
            x = b
        g = line
    wall(k, f, 0, f.len, [(g, hi, lay)], holes, lo, d)


def on(P, x, y, up=0.0):
    """A point of a slope P (eave left, eave right, top right, top left): x along it, y up it, 0 to 1, lifted off it."""
    A, B, C, D = P; p = lerp(lerp(A, B, x), lerp(D, C, x), y)
    u, v = [b - a for a, b in zip(A, B)], [d - a for a, d in zip(A, D)]; o = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); l = math.sqrt(sum(c * c for c in o)); o = tuple(c / l * (1 if o[2] > 0 else -1) for c in o)
    return tuple(a + b * up for a, b in zip(p, o)), o


def panels(k, P, cols, rows, seed='sol', up=0.09, skip=()):
    """Solar panels laid on a slope P in cols by rows: dark glass that mirrors the sky, thin bright frames."""
    A, B, C, D = P; wide, high = math.dist(A, B), math.dist(lerp(A, B, 0.5), lerp(D, C, 0.5)); gx, gy = 0.012 / wide * cols, 0.012 / high * rows
    for j in range(rows):
        for i in range(cols):
            if (i, j) in skip: continue
            q = [on(P, (i + a) / cols, (j + b) / rows, up) for a, b in ((gx, gy), (1 - gx, gy), (1 - gx, 1 - gy), (gx, 1 - gy))]; o = q[0][1]; t = 0.92 + 0.16 * rnd(seed, i, j)
            quad(k, 'glass', [p for p, _ in q], shade(CELL, t), o)
            for a, b in (((0.5, 0), (0.5, 1)), ((0, 0.5), (1, 0.5))):                               # (its two halves, its middle rail)
                p, r = on(P, (i + a[0]) / cols, (j + a[1]) / rows, up + 0.004)[0], on(P, (i + b[0]) / cols, (j + b[1]) / rows, up + 0.004)[0]
                w = (0.006 / wide, 0) if a[0] == 0.5 else (0, 0.006 / high)
                quad(k, 'trim', [on(P, (i + a[0]) / cols - w[0], (j + a[1]) / rows - w[1], up + 0.004)[0], on(P, (i + a[0]) / cols + w[0], (j + a[1]) / rows + w[1], up + 0.004)[0],
                                 on(P, (i + b[0]) / cols + w[0], (j + b[1]) / rows + w[1], up + 0.004)[0], on(P, (i + b[0]) / cols - w[0], (j + b[1]) / rows - w[1], up + 0.004)[0]], 0x6e7690, o)
    for i in range(cols + 1):
        w = 0.012 / wide; x = i / cols; quad(k, 'trim', [on(P, a, b, up + 0.006)[0] for a, b in ((x - w, 0), (x + w, 0), (x + w, 1), (x - w, 1))], RIM, on(P, 0, 0)[1])
    for j in range(rows + 1):
        w = 0.012 / high; y = j / rows; quad(k, 'trim', [on(P, a, b, up + 0.006)[0] for a, b in ((0, y - w), (1, y - w), (1, y + w), (0, y + w))], RIM, on(P, 0, 0)[1])
    for a, b in (((0, 0), (1, 0)), ((1, 0), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0))):             # (its edge down to the roof)
        p, q = on(P, *a, up)[0], on(P, *b, up)[0]; m = on(P, 0.5, 0.5, up)[0]; quad(k, 'trim', [on(P, *a, 0.02)[0], on(P, *b, 0.02)[0], q, p], 0x8b8e98, tuple((u + v) / 2 - w for u, v, w in zip(p, q, m)))


def patch(P, s0, s1, r0, r1):
    """The piece of a slope over s0..s1 along the house and r0 (its lower edge) to r1."""
    A, B, C, D = P; k = (D[2] - A[2]) / (D[1] - A[1]); y = lambda r: A[2] + (r - A[1]) * k
    return [(s0, r0, y(r0)), (s1, r0, y(r0)), (s1, r1, y(r1)), (s0, r1, y(r1))]


def skylight(k, Q, frame=0x8d8a8c, seed=0):
    """A roof window in the slope's piece Q: a frame that stands off the roof, its pane."""
    A, B, C, D = Q; w, h = math.dist(A, B), math.dist(A, D); a, b = 0.09 / w, 0.09 / h; o = on(Q, 0, 0)[1]
    for (x0, y0), (x1, y1) in (((0, 0), (1, b)), ((0, 1 - b), (1, 1)), ((0, b), (a, 1 - b)), ((1 - a, b), (1, 1 - b))): quad(k, 'wall', [on(Q, x, y, 0.09)[0] for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], frame, o)
    quad(k, 'glass', [on(Q, x, y, 0.07)[0] for x, y in ((a, b), (1 - a, b), (1 - a, 1 - b), (a, 1 - b))], shade(0x8fa0bb, 0.95 + 0.1 * rnd(seed)), o)
    m = on(Q, 0.5, 0.5, 0.05)[0]
    for p, q in (((0, 0), (1, 0)), ((1, 0), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0))): u, v = on(Q, *p, 0.09)[0], on(Q, *q, 0.09)[0]; quad(k, 'wall', [on(Q, *p, -0.02)[0], on(Q, *q, -0.02)[0], v, u], shade(frame, 0.8), tuple((c + d) / 2 - e for c, d, e in zip(u, v, m)))


def convex(P, line):
    """A flat outline P (s, r) cut by a half plane: kept where line(p) >= 0."""
    out = []
    for i in range(len(P)):
        p, q = P[i], P[(i + 1) % len(P)]; a, b = line(p), line(q)
        if a >= 0: out.append(p)
        if a * b < 0: t = a / (a - b); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def planks(k, P, y, col, way=(1.0, 0.0), w=0.145, gap=0.006, seed=0, to='wood', skirt=None, dark=None):
    """A wooden deck with the convex outline P (s, r) at height y: its planks run along `way`; skirt: how far down its sides are boarded."""
    n = (-way[1], way[0]); D = [p[0] * n[0] + p[1] * n[1] for p in P]; a, b = min(D), max(D); m = max(1, round((b - a) / w)); w = (b - a) / m
    quad(k, 'wall', [(*p, y - 0.03) for p in P], shade(col, 0.35), (0, 0, 1)) if len(P) == 4 else S.poly(k, [(*p, y - 0.03) for p in P], shade(col, 0.35), (0, 0, 1), 'wall')
    for i in range(m):
        lo, hi = a + w * i + gap / 2, a + w * (i + 1) - gap / 2; d = lambda p: p[0] * n[0] + p[1] * n[1]
        q = convex(convex(P, lambda p: d(p) - lo), lambda p: hi - d(p)); q = [p for j, p in enumerate(q) if math.dist(p, q[j - 1]) > 1e-4]
        if len(q) > 2: k.parts[to].append(('quads', [[(*p, y) for p in q]], shade(col, 0.92 + 0.16 * rnd(seed, i)), (0, 0, 1)))
    if skirt:
        c = [sum(p[i] for p in P) / len(P) for i in (0, 1)]
        for p, q in zip(P, P[1:] + P[:1]):
            o = ((p[0] + q[0]) / 2 - c[0], (p[1] + q[1]) / 2 - c[1], 0); nb = max(1, round(skirt / 0.16))
            for j in range(nb): y1 = y - skirt * j / nb; quad(k, to, [(*p, y1 - skirt / nb + 0.012), (*q, y1 - skirt / nb + 0.012), (*q, y1), (*p, y1)], shade(dark or col, 0.82 + 0.1 * rnd(seed, 'k', j)), o)


def railing(k, path, y, col, h=0.95, pitch=1.5, rails=(0.32, 0.62), to='wood', seed=0):
    """A wooden railing along path (s, r): posts, a hand rail, thinner rails under it."""
    for p, q in zip(path, path[1:]):
        l = math.dist(p, q); m = max(1, round(l / pitch))
        for i in range(m + 1): x = (p[0] + (q[0] - p[0]) * i / m, p[1] + (q[1] - p[1]) * i / m); post(k, to, *x, y - 0.1, y + h, 0.08, shade(col, 0.95))
        beam(k, to, (*p, y + h), (*q, y + h), 0.12, 0.04, shade(col, 1.05))
        for e in rails: beam(k, to, (*p, y + e), (*q, y + e), 0.035, 0.1, col)


def flight(k, P, Q, w, n, col, to='wood', thick=0.045):
    """Open wooden steps from P down to Q (s, r, y): n treads between two strings, w wide."""
    l = math.hypot(Q[0] - P[0], Q[1] - P[1]); t = ((Q[0] - P[0]) / l, (Q[1] - P[1]) / l); x = (-t[1], t[0])
    for i in range(n):
        f = (i + 0.5) / n; c = lerp(P, Q, f); d = l / n * 0.52; q = [(c[0] + t[0] * a + x[0] * b, c[1] + t[1] * a + x[1] * b) for a, b in ((-d, -w / 2), (d, -w / 2), (d, w / 2), (-d, w / 2))]; y = P[2] + (Q[2] - P[2]) * (i + 1) / n
        quad(k, to, [(*p, y) for p in q], shade(col, 0.95 + 0.1 * rnd('fl', i)), (0, 0, 1)); quad(k, to, [(*q[1], y - thick), (*q[2], y - thick), (*q[2], y), (*q[1], y)], shade(col, 0.8), (*t, 0))
    for s in (-1, 1): a = (P[0] + x[0] * w / 2 * s, P[1] + x[1] * w / 2 * s, P[2] - 0.26); b = (Q[0] + x[0] * w / 2 * s, Q[1] + x[1] * w / 2 * s, Q[2] - 0.12); beam(k, to, a, b, 0.05, 0.24, shade(col, 0.85))


def triangle(k, f, pts, d, col, to):
    """A piece of a wall with any outline (s, y) on a Face."""
    f.quad(k, to, [(s, d, y) for s, y in pts], col)


def dish(k, c, out, R=0.4, col=0xd9d6d2):
    """A satellite dish at c, looking along out."""
    l = math.sqrt(sum(v * v for v in out)); o = [v / l for v in out]; u = (-o[1], o[0], 0.0); m = math.hypot(*u[:2]) or 1; u = (u[0] / m, u[1] / m, 0.0); v = (o[1] * u[2] - o[2] * u[1], o[2] * u[0] - o[0] * u[2], o[0] * u[1] - o[1] * u[0]); n = 12
    ring = lambda q, h: [tuple(c[i] + o[i] * h + (u[i] * math.cos(2 * math.pi * j / n) + v[i] * math.sin(2 * math.pi * j / n)) * q for i in range(3)) for j in range(n)]
    A, B = ring(R, 0.0), ring(R * 0.55, -0.07)
    for j in range(n): quad(k, 'wall', [A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]], shade(col, 0.96), tuple(o)); quad(k, 'wall', [A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]], shade(col, 0.7), tuple(-x for x in o))
    S.poly(k, B, shade(col, 0.9), tuple(o), 'wall'); S.poly(k, B, shade(col, 0.65), tuple(-x for x in o), 'wall'); e = tuple(c[i] + o[i] * R * 1.1 for i in range(3)); tube(k, [tuple(c[i] - v[i] * R for i in range(3)), e], 0.012, 0x6f7078, 5)


def sheet(k, P, way, y, col, old=None, pitch=0.5, tone=0.07, seed=0, seam=0.032, wide=0.016):
    """A slope of pressed sheet with any convex outline P (s, r), as an L's roofs have: y(s, r) its height, `way` the way its eave runs. A seam stands at every sheet's edge, square to the eave."""
    n = (-way[1], way[0]); d = lambda p: p[0] * way[0] + p[1] * way[1]; D = [d(p) for p in P]; a, b = min(D), max(D); m = max(1, round((b - a) / pitch)); w = (b - a) / m; old = old if old is not None else shade(col, 0.82)
    g = (y(P[0][0] + 1, P[0][1]) - y(*P[0]), y(P[0][0], P[0][1] + 1) - y(*P[0])); o = (-g[0], -g[1], 1.0); at = lambda p, up=0.0: (p[0], p[1], y(*p) + up)
    for i in range(m):
        q = convex(convex(P, lambda p: d(p) - a - w * i), lambda p: a + w * (i + 1) - d(p)); q = [p for j, p in enumerate(q) if math.dist(p, q[j - 1]) > 1e-4]
        if len(q) > 2: k.parts['wall'].append(('quads', [[at(p) for p in q]], homes.mix(col, shade(old, 1.0), 0.5 * rnd(seed, i, 'o')), o)) if len(q) < 5 else S.poly(k, [at(p) for p in q], col, o, 'wall')
        if not i: continue
        x = a + w * i; E = []                                                                                            # (where the seam's line enters and leaves the outline)
        for p, r in zip(P, P[1:] + P[:1]):
            u, v = d(p) - x, d(r) - x
            if u * v < 0: t = u / (u - v); E.append((p[0] + (r[0] - p[0]) * t, p[1] + (r[1] - p[1]) * t))
        if len(E) == 2 and math.dist(*E) > 0.25:
            off = lambda p, j: (p[0] + way[0] * wide * j, p[1] + way[1] * wide * j); e, f = E
            for j in (-1, 1): quad(k, 'trim', [at(off(e, j)), at(off(f, j)), at(off(f, j), seam), at(off(e, j), seam)], shade(col, 0.86 if j < 0 else 1.04), (way[0] * j, way[1] * j, 0))
            quad(k, 'trim', [at(off(e, -1), seam), at(off(e, 1), seam), at(off(f, 1), seam), at(off(f, -1), seam)], shade(col, 1.16), o)


def four(k, s0, s1, r0, r1, roof, lay, H=((), (), (), ()), foot=None, line=0.45, only=(0, 1, 2, 3), kinks=()):
    """The four walls under a gable roof whose height is roof(r): front, right, back, left. lay: how they are laid, one for all or one each; H: each wall's openings; kinks: where the roof breaks (r)."""
    F = box4(s0, s1, r0, r1); L = lay if isinstance(lay, (list, tuple)) else [lay] * 4
    for i in only:
        f = F[i]
        if i % 2: shell(k, f, max(roof(x) for x in (r0, r1, *kinks)) + 0.05, L[i], foot, line, H[i], under(roof, f, *kinks))
        else: shell(k, f, roof(r1 if i == 0 else r0) + 0.03, L[i], foot, line, H[i])
    return F


def dormer(k, roof, s0, s1, r, back, y1, y2, lay, h, side, how='folds', over=0.16, eave=0.22, trim=WHITE, window=None, **kw):
    """A dormer under a roof of its own slope: its front at r from s0 to s1, y1 high there, y2 where it runs into the house's roof at `back`. h: its window, from its own left corner; side: the colour of its cheeks."""
    w = 1 if r > back else -1; f = Face((s0, r), (s1, r)) if w > 0 else Face((s1, r), (s0, r)); g = (y2 - y1) / abs(back - r)
    wall(k, f, 0, f.len, [(roof(r) - 0.1, y1, lay)], [h]); window(f) if window else win(k, f, h, seed=('dw', s0, r))
    for s, o in ((s0, -1), (s1, 1)):
        n = 4                                                                                                             # (its cheeks, in steps so the shade at their foot stays there)
        for i in range(n):
            a, b = r + (back - r) * i / n, r + (back - r) * (i + 1) / n; ya, yb = y1 + g * abs(a - r), y1 + g * abs(b - r); P = [(s, a, roof(a) - 0.05), (s, b, min(roof(b) - 0.05, yb)), (s, b, yb), (s, a, ya)]
            quad(k, 'wall', [p for j, p in enumerate(P) if math.dist(p, P[j - 1]) > 1e-3], shade(side, 0.96), (o, 0, 0))
    a, b = (s0 - over, s1 + over) if w > 0 else (s1 + over, s0 - over); shed(k, [(a, r + eave * w, y1 - g * eave), (b, r + eave * w, y1 - g * eave), (b, back, y2), (a, back, y2)], how, 0.1, trim, sides=(1, 1, 0, 1), seed=('dr', s0, r), **kw)


def shutters(k, f, h, w, col, d=0.0):
    """Board shutters standing open on both sides of a window."""
    for a, b in ((h[0] - 0.08 - w, h[0] - 0.08), (h[1] + 0.08, h[1] + 0.08 + w)):
        f.block(k, 'board', a, b, d, d + 0.035, h[2] - 0.05, h[3] + 0.05, col, 0.006)
        for y in (h[2] + 0.12, h[3] - 0.22): f.block(k, 'trim', a + 0.02, b - 0.02, d + 0.035, d + 0.055, y, y + 0.1, shade(col, 0.88), 0.0)


def lamp(k, f, s, y, d=0.0, col=0x5a5458):
    """A small lantern on a wall by a door."""
    f.block(k, 'trim', s - 0.03, s + 0.03, d, d + 0.03, y - 0.05, y + 0.1, col, 0.0); p = f.at(s, d + 0.13, 0); tube(k, [f.at(s, d + 0.02, y + 0.06), (p[0], p[1], y + 0.1)], 0.01, col, 4)
    turned(k, [(0.0, y + 0.1), (0.075, y + 0.06), (0.05, y + 0.05)], 6, col, p[0], p[1], to='trim'); turned(k, [(0.05, y + 0.05), (0.038, y - 0.1), (0.0, y - 0.11)], 6, 0xf6dfae, p[0], p[1], to='lit')


def pitched(k, a, b, R0, R1, rm, yr, y0, y1, how, holes=(), walls=None, trim=WHITE, thick=0.14, verge=0.18, seed=0, under_=None, ends=(True, True), gutter=None, **kw):
    """A gable roof whose eaves reach out differently on its two sides, with openings cut into it: from s a to b, its eaves at R0 (behind, y0 high) and R1 (before, y1), the ridge yr at rm.
    holes: (s0, s1, r0, r1) each, r0 further back. walls (r back, r front, s left, s right): how far its underside shows. Gives back its height at r less its thickness."""
    k0, k1 = (yr - y0) / (rm - R0), (yr - y1) / (R1 - rm); y = lambda r: yr - (rm - r) * k0 if r < rm else yr - (r - rm) * k1; un = under_ if under_ is not None else shade(trim, 0.8); W = walls or (R0 + 0.3, R1 - 0.3, a + 0.3, b - 0.3)
    for w, E, o in ((-1, R0, (0, -k0, 1)), (1, R1, (0, k1, 1))):
        H = sorted(h for h in holes if (h[2] + h[3]) / 2 * w > rm * w); P = []; x = a
        for s0, s1, r0, r1 in H: lo, hi = (r1, r0) if w > 0 else (r0, r1); P += [(x, s0, E, rm), (s0, s1, E, lo), (s0, s1, hi, rm)]; x = s1
        P.append((x, b, E, rm))
        for i, (s0, s1, e, t) in enumerate(P):
            if s1 - s0 > 0.02 and abs(e - t) > 0.02: l, r = (s0, s1) if w > 0 else (s1, s0); slope(k, [(l, e, y(e)), (r, e, y(e)), (r, t, y(t)), (l, t, y(t))], how, o, (seed, w, i), **kw)
        q, x, free = W[0] if w < 0 else W[1], a, []
        for s0, s1, r0, r1 in H:                                                                                   # (an opening that reaches the eaves cuts them too)
            if abs((r1 if w > 0 else r0) - E) < 0.02: free.append((x, s0)); x = s1
        for l, r in free + [(x, b)]:
            quad(k, 'wall', [(l, E, y(E) - thick), (r, E, y(E) - thick), (r, q, y(q) - thick), (l, q, y(q) - thick)], un, (0, 0, -1)); quad(k, 'wall', [(l, E, y(E) - thick - 0.05), (r, E, y(E) - thick - 0.05), (r, E, y(E)), (l, E, y(E))], trim, (0, w, 0))
            if gutter is not None: trough(k, (l + 0.02, E + 0.065 * w, y(E) - 0.05), (r - 0.02, E + 0.065 * w, y(E) - 0.05), gutter)
        for s, v, q_, on_ in ((a, -1, W[2], ends[0]), (b, 1, W[3], ends[1])):
            if not on_: continue
            quad(k, 'wall', [(s, E, y(E) - verge), (s, rm, yr - verge), (s, rm, yr + 0.012), (s, E, y(E) + 0.012)], trim, (v, 0, 0)); quad(k, 'wall', [(s - 0.09 * v, E, y(E) + 0.03), (s - 0.09 * v, rm, yr + 0.03), (s + 0.012 * v, rm, yr + 0.03), (s + 0.012 * v, E, y(E) + 0.03)], shade(trim, 1.02), (0, 0, 1))
            quad(k, 'wall', [(s, E, y(E) - thick), (s, rm, yr - thick), (q_, rm, yr - thick), (q_, E, y(E) - thick)], un, (0, 0, -1))
        m = k0 if w < 0 else k1; quad(k, 'wall', [(a, rm, yr + 0.055), (b, rm, yr + 0.055), (b, rm + 0.17 * w, yr + 0.045 - 0.17 * m), (a, rm + 0.17 * w, yr + 0.045 - 0.17 * m)], shade(kw.get('col', 0x8d8a8c), 0.92), (0, w * m, 1))
    return lambda r: y(r) - thick


def cross(k, roof, s0, s1, r, yr, ye, lay, h, side, how='tiles', over=0.24, eave=0.2, trim=WHITE, window=None, seed=0, thick=0.1, **kw):
    """A gabled dormer over the back wall: its front at r from s0 to s1, its ridge yr and eaves ye high, run into the slope roof(r) behind it (rising towards the ridge). h: its window from its own left corner as seen."""
    m = (s0 + s1) / 2; H = (s1 - s0) / 2; g = (yr - ye) / H; back = lambda y: next((x for x in [r + 0.01 * i for i in range(600)] if roof(x) >= y), r + 6); lo = ye - g * eave; F = r - over
    for w in (-1, 1):
        s = m + (H + eave) * w; a, b = (s, F, lo), (s, max(back(lo), r), lo); c, d = (m, back(yr), yr), (m, F, yr); slope(k, [a, b, c, d] if w < 0 else [b, a, d, c], how, (w * g, 0, 1), (seed, w), **kw)
        quad(k, 'wall', [(s, F, lo - thick), (m, F, yr - thick), (m, F, yr + 0.02), (s, F, lo + 0.02)], trim, (0, -1, 0)); quad(k, 'wall', [(s, F, lo - thick), (m, F, yr - thick), (m, r, yr - thick), (s, r, lo - thick)], shade(trim, 0.8), (0, 0, -1))
        quad(k, 'wall', [a, b, (*b[:2], lo - thick), (*a[:2], lo - thick)], trim, (w, 0, 0)); q = m + H * w; e = back(ye)
        quad(k, 'wall', [(q, r, roof(r) - 0.05), (q, e, ye), (q, r, ye)] , side, (w, 0, 0)) if e > r + 0.05 else None
    f = Face((s1, r), (s0, r)); wall(k, f, 0, f.len, [(roof(r) - 0.12, yr, lay)], [h] if h else [], lambda s: yr - thick * 0.6 - g * abs(s - H)); window and window(f)
