"""The two ambulances that stand ready by the speedway's riders' gate (Martin, 1 Jan 2027: "details the ambulances aswell in blender"): a high roofed van of today's kind, no maker's,
5.75 m long. Called by speedthings.py (`van` closed, `vanopen` with its rear doors open on a lit room, each with a far form); by itself: speedthings.py van vanopen.

The body is one skin in three sheets: the SPINE (up the nose, over the screen and the roof, down the back: s along it, q across, its edges rounded) and the two SIDES. What is painted on it
(panes, joints, lamps, chequers, words) is cut INTO the sheets, never laid over them, so nothing flickers; `bend` then gives all three the van's real curves at once.
u forwards, v to its left, y up. No real service's name or sign: a star of six arms and the emergency number."""
import math
import bpy  # noqa (mathutils comes with it)
import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from oval_kit import Kit, dim, mixed, outline, parts, shaded

W, NOSE, TAIL, FA, RA, R = .99, 2.87, -2.87, 1.85, -1.80, .345
YEL, RED_, LIMEY, GREY, DARK, BLACK, SILVER, BLUE_ = 0xf0cf3c, 0xc63f38, 0xdfe36a, 0x4a4d52, 0x2c2e33, 0x1f2125, 0xb9bec3, 0x3f6fc4
PANE, FROST, FRIT, JOINT, WHITE_ = 0x46566a, 0xcfd8de, 0x22252b, 0x6b5c24, 0xf1f0ea
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))

# ---------------------------------------------------------------- the spine's line: corners (u, y, how round)
CORNERS = [(2.80, .27, 0), (2.865, .36, .06), (2.875, .70, .3), (2.80, 1.00, .22), (2.58, 1.16, .2), (1.98, 1.37, .05), (1.17, 2.20, .5), (.45, 2.55, .7), (-.6, 2.62, 1.5), (-2.80, 2.60, .11), (-2.87, 1.2, 1), (-2.86, .46, .05), (-2.82, .30, 0)]


def rounded(C, fine):
    out = [C[0][:2]]
    for (a, b, r), p, q in zip(C[1:-1], C, C[2:]):
        o = Vector((a, b)); d, e = Vector(p[:2]) - o, Vector(q[:2]) - o; l, m = d.length, e.length; d /= l; e /= m; half = math.acos(max(-1, min(1, d.dot(e)))) / 2
        t = min(r / math.tan(half), .46 * l, .46 * m); n = max(2, round((math.pi - 2 * half) / fine) + 1); A, B = o + d * t, o + e * t
        for i in range(n + 1): x = i / n; z = A * (1 - x) ** 2 + o * 2 * x * (1 - x) + B * x * x; out.append((z.x, z.y))
    return np.array(out + [C[-1][:2]])


class Skin:
    def __init__(self, far):
        L = rounded(CORNERS, .7 if far else .20); keep = [0] + [i for i in range(1, len(L)) if np.hypot(*(L[i] - L[i - 1])) > .004]; L = L[keep]
        L = shapely.get_coordinates(shapely.segmentize(LineString(L), .55 if far else .24)); self.L = L   # (a straight piece has corners too: `bend` curves it)
        d = np.hypot(*np.diff(L, axis=0).T); self.S = np.r_[0, np.cumsum(d)]; T = np.gradient(L, self.S, axis=0); T /= np.hypot(*T.T)[:, None]; self.N = np.c_[T[:, 1], -T[:, 0]]
        r = np.interp(L[:, 0], [-2.87, -2.6, -1.5, 1.2, 1.9, 2.5, 2.87], [.045, .07, .10, .10, .09, .12, .15]); r = np.minimum(r, np.interp(L[:, 1], [.30, .45, .75, 1.0], [.03, .05, .11, .15])); self.r = r; self.E = L - self.N * r[:, None]
        top = int(np.argmax(L[:, 1])); self.sf = lambda y: float(np.interp(y, L[:top + 1, 1], self.S[:top + 1])); self.sb = lambda y: float(np.interp(-y, -L[top:, 1], self.S[top:])); self.Q = W - .1 + .1 * math.pi / 2

    def spine(self, s, q):
        """q: metres across; its last 0.157 on each side go round the edge."""
        p = [np.interp(s, self.S, a) for a in (*self.L.T, *self.N.T, self.r)]; k = W - .1; a = max(0, min(1, (abs(q) - k) / (self.Q - k))) * math.pi / 2; r = p[4]; g = -1 if q < 0 else 1
        flat = min(abs(q), k) / k * (W - r); return self.bend(p[0] - p[2] * r * (1 - math.cos(a)), g * (flat + r * math.sin(a)), p[1] - p[3] * r * (1 - math.cos(a)))

    def side(self, g, u, y, out=0.0): return self.bend(u, g * (W + out), y)

    @staticmethod
    def bend(u, v, y):
        t = v / W; k = 1 - .088 * step(1.1, 2.9, y) * 1.25 - .020 * step(.62, .2, y) * 1 - .095 * max(0, (u - 1.75) / 1.12) ** 2 - .02 * max(0, (-2.0 - u) / .87) ** 2
        k += .010 * math.exp(-((y - .80) / .16) ** 2)                  # (a soft shoulder along the side's lower third)
        return (u - .20 * step(.75, 2.5, u) * t * t * (1 + .25 * t * t) + .035 * step(-2.2, -2.87, u) * t * t, v * k, y)


def cut(k, field, regions, pts, P, out, e=.004, most=.30):
    """field: the sheet's outline; regions [(shape, part, colour, lit)] the first wins; pts: more points inside; P(a, b) -> (u, v, y)."""
    left, parts_ = field, []
    for g, part, col, lit in regions:
        g = g.buffer(0).intersection(left); g = unary_union([x for x in getattr(g, 'geoms', [g]) if x.geom_type == 'Polygon' and x.area > 2e-5])
        if g.is_empty: continue
        parts_.append((g, part, col, lit)); left = left.difference(g.buffer(1e-6))
    parts_.append((left, 'paint', YEL, False)); parts_ = [(shapely.segmentize(g, most), *o) for g, *o in parts_]; V, E, seen = [], [], {}
    def at(p):
        key = (round(p[0], 4), round(p[1], 4))
        if key not in seen: seen[key] = len(V); V.append(Vector(key))
        return seen[key]
    for g, *_ in parts_:
        for poly in getattr(g, 'geoms', [g]):
            if poly.geom_type != 'Polygon': continue
            for ring in (poly.exterior, *poly.interiors):
                I = [at(p) for p in ring.coords]; E += [(a, b) for a, b in zip(I, I[1:]) if a != b]
    edge = unary_union([g.boundary for g, *_ in parts_]); inside = shapely.points(np.array(pts)) if len(pts) else []
    for p, far_ in zip(pts, shapely.distance(edge, inside) if len(pts) else []):
        if far_ > .012 and field.contains(Point(p)): at(p)
    v, _, F, *_ = delaunay_2d_cdt(V, E, [], 0, 1e-5); mids = np.array([[sum(v[i][j] for i in f) / 3 for j in (0, 1)] for f in F]); C = shapely.points(mids); what = np.full(len(F), -1)
    for i, (g, *_) in enumerate(parts_): shapely.prepare(g); what[(what < 0) & shapely.contains(g, C)] = i
    memo = {}
    def look(i):
        if i in memo: return memo[i]
        a, b = v[i]; X = [Vector(P(*x)) for x in ((a + e, b), (a - e, b), (a, b + e), (a, b - e))]; n = (X[0] - X[1]).cross(X[2] - X[3]); n.normalize(); memo[i] = (P(a, b), n); return memo[i]
    for f, w in zip(F, what):
        if w < 0: continue
        g, part, col, lit = parts_[w]; A = [look(i) for i in f]; p = [x[0] for x in A]; nn = [-x[1] if out is None else x[1] if x[1].dot(Vector(out(*x[0]))) > 0 else -x[1] for x in A]
        if part == 'glass': k.face(part, p, col, tuple(sum(nn, Vector()))); continue
        n0 = len(k.f); k._smooth(part, p, [tuple(x) for x in nn], [parts.soft(col)] * 3)
        if len(k.f) > n0: k.f[-1].lit = lit


rnd = lambda P, r=.05: Polygon(P).buffer(-r).buffer(r, quad_segs=3)
line = lambda *P, w=.011, close=False: (LineString([*P, P[0]] if close else P)).buffer(w / 2, cap_style='flat', join_style='mitre')
ring = lambda g, w=.011: g.buffer(w / 2, join_style='mitre').difference(g.buffer(-w / 2, join_style='mitre'))


def star(x, y, r):
    a = box(-r * .17, -r, r * .17, r); return affinity.translate(unary_union([affinity.rotate(a, d, origin=(0, 0)) for d in (0, 60, 120)]), x, y)


def words(text, x, y, h, flip=1, wide=1.0, lean=.0):
    """As one reads it, its middle x; flip -1 where the sheet's own x runs to the reader's left."""
    T, w = outline(text, lean=lean); return unary_union([Polygon([(x + flip * (a - w / 2) * h * wide, y + b * h) for a, b in t]).buffer(1e-4) for t in T]).simplify(.007)


def wheel(k, u, g, far):
    """Tyre, steel wheel with its round holes, hub cap and bolts."""
    n = 10 if far else 18; v0 = g * .935; c = lambda r, a, d: (u + r * math.cos(a), v0 - g * d, R + r * math.sin(a))
    prof = [(R - .005, .20), (R, .03), (.322, .0), (.245, .0), (.232, .012)] if far else [(R - .012, .225), (R - .002, .20), (R, .11), (R - .002, .03), (R - .014, .006), (.305, -.008), (.262, -.003), (.240, .006)]
    rim = [(.232, .012), (.10, .03), (.0, .02)] if far else [(.240, .006), (.232, -.002), (.222, .004), (.210, .055), (.196, .062)]
    dish = [] if far else [(.196, .062), (.166, .036), (.108, .030), (.094, .046), (.074, .046), (.070, .020), (.055, .008), (0, .004)]
    for P, col in ((prof, 0x33353b), (rim, SILVER), (dish, 0xc4c8cc)):
        for (r0, d0), (r1, d1) in zip(P, P[1:]):
            l = math.hypot(r0 - r1, d0 - d1); nr, nv = (d0 - d1) / l, (r0 - r1) / l
            for i in range(n):
                a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; q = [c(r0, a, d0), c(r0, b, d0), c(r1, b, d1), c(r1, a, d1)] if r1 else [c(r0, a, d0), c(r0, b, d0), c(0, a, d1)]
                N = [(nr * math.cos(x), g * nv, nr * math.sin(x)) for x in ((a, b, b, a) if r1 else (a, b, a))]; k._smooth('paint', q, N, [parts.soft(dim(col, 1 if i % 2 or col != 0x33353b or r0 < .34 else .9))] * len(q))
    a_ = [2 * math.pi * i / n for i in range(n)]
    for i in range(1, n - 1): k.face('paint', [c(.345 if far else .33, a_[j], .215) for j in (0, i, i + 1)], BLACK, (0, -g, 0))      # (its inner side)
    if far: return
    for i in range(10):
        a = 2 * math.pi * (i + .5) / 10; o = c(.137, a, .0265); H = [(o[0] + .017 * math.cos(t), o[1], o[2] + .017 * math.sin(t)) for t in (2 * math.pi * j / 6 for j in range(6))]
        for j in range(1, 5): k.face('paint', [H[0], H[j], H[j + 1]], 0x24262a, (0, g, 0))


def along(k, B, path, h, d, col, skip=()):
    """A strip h high that stands d out of the side, along (u, y) points."""
    for g in (-1, 1):
        for i, (a, b) in enumerate(zip(path, path[1:])):
            X = lambda p, y, o: B.side(g, p[0], p[1] + y, o)
            k.face('paint', [X(a, 0, d), X(b, 0, d), X(b, h, d), X(a, h, d)], col, (0, g, 0)); k.face('paint', [X(a, h, -.01), X(b, h, -.01), X(b, h, d), X(a, h, d)], dim(col, 1.1), (0, 0, 1)); k.face('paint', [X(a, 0, -.01), X(b, 0, -.01), X(b, 0, d), X(a, 0, d)], dim(col, .7), (0, 0, -1))
            for p, e, on in ((a, -1, i == 0), (b, 1, i == len(path) - 2)):
                if on: k.face('paint', [X(p, 0, -.01), X(p, h, -.01), X(p, h, d), X(p, 0, d)], col, (e if b[0] > a[0] else -e, 0, 0))


def pod(k, at, s, col, part='paint', n=8, m=5, lit=False, pw=.45):
    """A soft cushion of a shape: half sizes s."""
    f = lambda x: math.copysign(abs(x) ** pw, x); X = lambda a, b: tuple(o + h * e for o, h, e in zip(at, s, (f(math.cos(b)) * f(math.cos(a)), f(math.cos(b)) * f(math.sin(a)), f(math.sin(b)))))
    N = lambda p: tuple((x - o) / (h * h) for x, o, h in zip(p, at, s))
    for j in range(m):
        b0, b1 = (-math.pi / 2 + math.pi * (j + i) / m for i in (0, 1))
        for i in range(n):
            a0, a1 = (2 * math.pi * (i + x + .5) / n for x in (0, 1)); q = [X(a0, b0), X(a1, b0), X(a1, b1), X(a0, b1)]; q = q[1:] if j == 0 else q[:3] if j == m - 1 else q
            k0 = len(k.f); k._smooth(part, q, [N(p) for p in q], [parts.soft(col)] * len(q))
            for z in k.f[k0:]: z.lit = lit


def beacon(k, far):
    """The blue bar over the screen, its two domes and the plain middle, and two small ones at the back."""
    B = (1.02, 2.335)
    k.box('paint', B[0] - .13, B[0] + .13, -.70, .70, B[1] - .06, B[1] + .035, 0x8e9398, skip='b')
    for g in (-1, 1): pod(k, (B[0], g * .44, B[1] + .085), (.135, .25, .065), BLUE_, n=6 if far else 14, m=3 if far else 6, pw=.5)
    pod(k, (B[0], 0, B[1] + .075), (.115, .17, .05), WHITE_, n=6 if far else 12, m=3 if far else 5, pw=.5)
    if far: return
    for g in (-1, 1):
        k.box('lamp', B[0] + .132, B[0] + .137, g * .44 - .10, g * .44 + .10, B[1] + .07, B[1] + .095, 0x8fb8ff, lit=True); pod(k, (-2.66, g * .70, 2.625), (.075, .11, .06), BLUE_, n=12, m=5, pw=.6); k.box('paint', -2.74, -2.58, g * .70 - .12, g * .70 + .12, 2.54, 2.60, GREY)


def outer(k, B, far):
    for g in (-1, 1):                                              # mirrors on their arms
        c = (1.70, g * 1.075, 1.60); k.bar('paint', (1.68, g * .90, 1.47), (1.69, g * 1.03, 1.50), .07, .04, DARK); pod(k, (c[0], c[1] + g * .02, c[2]), (.075, .115, .185), DARK, n=6 if far else 12, m=4 if far else 6, pw=.55)
        if not far: k.face('glass', [(1.624, g * 1.01, 1.50), (1.624, g * 1.17, 1.50), (1.624, g * 1.17, 1.73), (1.624, g * 1.01, 1.73)], 0x8a98a8, (-1, 0, 0)); pod(k, (1.755, g * 1.13, 1.56), (.02, .05, .015), 0xe0913c, n=8, m=4)
    arch = lambda c: [(c + .435 * math.cos(a), .36 + .435 * math.sin(a)) for a in np.linspace(-.14, math.pi + .14, 7 if far else 19)]
    for c in (FA, RA):                                             # the arches: their lip, the dark house behind it
        A = arch(c)
        for g in (-1, 1):
            for (a, b), (d, e) in zip(A, A[1:]):
                n = lambda x, y: (c - x, 0, .36 - y); q = [B.side(g, a, b), B.side(g, d, e), (d, g * .64, e), (a, g * .64, b)]; k._smooth('paint', q, [n(a, b), n(d, e), n(d, e), n(a, b)], [parts.soft(BLACK)] * 4)
                if not far:
                    O = lambda x, y, r, o: B.side(g, c + (x - c) * r, .36 + (y - .36) * r, o); k.face('paint', [O(a, b, 1, .014), O(d, e, 1, .014), O(d, e, 1.085, .012), O(a, b, 1.085, .012)], GREY, (0, g, 0)); k.face('paint', [O(a, b, 1.085, .012), O(d, e, 1.085, .012), O(d, e, 1.1, -.005), O(a, b, 1.1, -.005)], GREY, (a - c, g, b - .36)); k.face('paint', [O(a, b, 1, .014), O(d, e, 1, .014), O(d, e, 1, -.01), O(a, b, 1, -.01)], DARK, (c - a, 0, .36 - b))
            k.face('paint', [(c - .45, g * .64, .1), (c + .45, g * .64, .1), (c + .45, g * .64, .80), (c - .45, g * .64, .80)], BLACK, (0, g, 0))
            wheel(k, c, g, far)
    k.box('paint', -2.78, 2.40, -.84, .84, .29, .34, BLACK, skip='t')
    k.box('paint', -2.985, -2.80, -.80, .80, .40, .50, GREY, skip='')                       # the step under the back doors
    if far: return
    for j in range(4): k.box('paint', -2.975 + j * .042, -2.96 + j * .042, -.76, .76, .50, .507, 0x6a6e73)
    for g in (-1, 1): k.box('paint', -2.99, -2.984, g * .74 - .05, g * .74 + .05, .425, .475, 0xb3352f, skip='')
    along(k, B, [(-1.34, .70), (-.4, .70), (.50, .70), (1.38, .70)], .055, .022, GREY); along(k, B, [(-2.72, .70), (-2.26, .70)], .055, .022, GREY)
    for g in (-1, 1):                                              # handles, the sliding door's rail, hinges
        for u, y in ((.80, 1.06), (.34 if g < 0 else 9, 1.06)):
            if u < 9: X = lambda a, b, o: B.side(g, a, b, o); k.box('paint', u - .085, u + .085, min(X(u, y, .0)[1], X(u, y, .03)[1]), max(X(u, y, 0)[1], X(u, y, .03)[1]), y, y + .032, DARK, skip='')
        if g < 0: a, b = B.side(-1, -.80, 1.345, .012), B.side(-1, -2.55, 1.345, .012); k.bar('paint', a, b, .022, .03, 0x55585c)
        for y in (.72, 1.25, 1.9): k.box('paint', -2.86, -2.79, *sorted((B.side(g, -2.8, y, .016)[1], B.side(g, -2.8, y, -.02)[1])), y, y + .07, mixed(YEL, GREY, .3), skip='')
        for u in (-2.2, -.9, .58): X = B.side(g, u, 2.36, .01); pod(k, (u, X[1], 2.36), (.06, .016, .022), 0xe0913c if u > -2 else 0xb3352f, n=10, m=4)       # small lamps under the roof
        k.box('paint', -1.95, -1.35, *sorted((B.side(g, -1.6, 2.40, .03)[1], B.side(g, -1.6, 2.40, -.03)[1])), 2.37, 2.43, 0xcfd3d6, skip='')                          # a work lamp
    for g in (-1, 1):                                              # wipers, washers
        k.bar('paint', (2.00, g * .10 - .32, 1.405), (1.80, g * .10 + .28, 1.60), .014, .014, BLACK); k.bar('paint', (2.01, g * .10 - .36, 1.395), (1.90, g * .10 - .02, 1.50), .018, .02, BLACK)
    for j in range(4): k.box('paint', 2.845 - .0 - j * .012, 2.885 - j * .012, -.47, .47, .695 + j * .062, .714 + j * .062, 0x8b9095 if j else GREY, skip='')
    k.box('paint', -1.35, -.45, -.38, .38, 2.60, 2.70, 0xd9dad6); k.box('paint', -1.30, -.50, -.33, .33, 2.70, 2.715, GREY)               # the cooler on the roof, its grille
    for j in range(9): k.box('paint', -1.26 + j * .085, -1.24 + j * .085, -.31, .31, 2.715, 2.725, 0x8b9095)
    k.box('paint', .05, .35, -.22, .22, 2.58, 2.64, DARK); k.tube('paint', [(.72, .5, 2.42), (.60, .5, 2.86)], .006, BLACK, 4); k.tube('paint', [(-2.3, .55, .30), (-2.90, .55, .27)], .032, 0x777b80, 8)


def back(far, B, opened):
    """What is on the back: doors, panes, slanted stripes, lamps. Returned in (v, y) of the leaf seen from behind."""
    R_ = [(rnd([(g * .09, 1.50), (g * .74, 1.50), (g * .72, 2.14), (g * .09, 2.14)], .05), 'paint', FROST, False) for g in (-1, 1)]
    if not far: R_ = [(words('113', 0 + g * .41, 1.24, .16, 1), 'paint', BLUE_, False) for g in (-1, 1)] + [(ring(r[0].buffer(.012, join_style='mitre'), .02), 'paint', FRIT, False) for r in R_] + R_
    S = [Polygon([(g * .025, y), (g * .80, y - .55), (g * .80, y - .33), (g * .025, y + .22)]) for g in (-1, 1) for y in np.arange(.55, 2.0, .44)]; lo = box(-.80, .56, .80, 1.18)
    return R_ + [(unary_union([x.intersection(lo) for x in S]), 'paint', RED_, False), (lo, 'paint', LIMEY, False)]


def body(k, B, far, opened):
    L, Q = B.L, B.Q; sf, sb = B.sf, B.sb; q_ = [0, .30, .60, W - .1, *(W - .1 + (Q - W + .1) * i / (1 if far else 4) for i in range(1, 2 if far else 5))]; q_ = [0, .45, *q_[4:]] if far else q_
    field = Polygon([*((s, -Q) for s in B.S), *((s, Q) for s in B.S[::-1])]); pts = [(s, g * q) for s in B.S for q in q_ for g in (-1, 1)]
    F = lambda P: Polygon([(sf(y), v) for v, y in P]); fl = lambda P, w=.011: LineString([(sf(y), v) for v, y in P]).buffer(w / 2, cap_style='flat', join_style='mitre'); G = []; add = lambda g, col, part='paint', lit=False: G.append((g, part, col, lit))
    if opened: hole = box(sb(2.33), -.80, sb(.53), .80); field = field.difference(hole)
    lampf = lambda g: F([(g * .50, .72), (g * (Q + .01), .80), (g * (Q + .01), 1.05), (g * .74, 1.02), (g * .55, .90)]).buffer(-.02).buffer(.02, quad_segs=2)
    if not far:
        add(F([(-.25, .405), (.25, .405), (.25, .50), (-.25, .50)]).difference(affinity.rotate(words('00113', 0, 0, .066), 0)) if False else F([(-.25, .405), (.25, .405), (.25, .50), (-.25, .50)]), WHITE_)
        for g in (-1, 1): add(Point(sf(.885), g * .70).buffer(.072, quad_segs=5), 0xf4f2e6); add(Point(sf(.90), g * .86).buffer(.05, quad_segs=5), 0xe9eaea); add(ring(Point(sf(.885), g * .70).buffer(.082, quad_segs=5), .016), 0x5b6066); add(Point(sf(.47), g * .68).buffer(.05, quad_segs=4), 0xe8e8e0); add(ring(lampf(g), .012), JOINT)
    for g in (-1, 1): add(lampf(g), 0xa9b0b8)
    add(F([(-.50, .68), (.50, .68), (.55, .93), (-.55, .93)]).buffer(-.02).buffer(.02, quad_segs=2), BLACK); add(F([(-.60, .33), (.60, .33), (.52, .40), (-.52, .40)]), BLACK)
    if not far: add(F([(-.52, .52), (.52, .52), (.60, .62), (-.60, .62)]), BLACK); add(fl([(-Q, .645), (Q, .645)]), JOINT); add(fl([(-.90, 1.065), (-.5, 1.04), (.5, 1.04), (.90, 1.065)]), JOINT); [add(fl([(g * .87, 1.065), (g * .82, 1.355)]), JOINT) for g in (-1, 1)]
    if far: add(F([(-.5, 1.20), (.5, 1.20), (.46, 1.29), (-.46, 1.29)]), RED_)
    else:
        T, w = outline('AMBULANCE', lean=0); h = .155
        s0 = sf(1.175); add(unary_union([Polygon([(s0 + b * h, (w / 2 - a) * h * .82) for a, b in t]).buffer(1e-4) for t in T]).simplify(.007), RED_)
    add(F([(-Q, .20), (Q, .20), (Q, .62), (-Q, .62)]), GREY)
    scr = F([(-.86, 1.43), (.86, 1.43), (.84, 2.145), (-.84, 2.145)]).buffer(-.07).buffer(.07, quad_segs=4)
    if not far: add(F([(-.10, 1.99), (.10, 1.99), (.08, 2.145), (-.08, 2.145)]), FRIT)
    add(scr.buffer(-.045), PANE, 'glass'); add(scr, FRIT); add(F([(-.86, 1.355), (.86, 1.355), (.86, 1.43), (-.86, 1.43)]), DARK)
    roof = [B.sf(2.27), B.sb(2.56)]
    if not far: [add(box(roof[0] + .35, g * .52 - .012, roof[1] - .1, g * .52 + .012), dim(YEL, .8)) for g in (-1, 1)]; add(star((roof[0] + roof[1]) / 2 + 1.0, 0, .34), BLUE_)
    # the back
    K = lambda g: shapely.transform(g, lambda a: np.c_[[sb(y) for y in a[:, 1]], a[:, 0]])
    for g in (-1, 1):
        for y0, y1, c in ((.95, 1.13, 0xb3352f), (1.13, 1.22, 0xe0913c), (1.22, 1.38, 0xb3352f), (1.38, 1.45, 0xe9e6dc)): add(K(box(*sorted((g * .845, g * .955))[:1], y0 + .004, sorted((g * .845, g * .955))[1], y1)), c)
        add(K(box(min(g * .84, g * .965), .945, max(g * .84, g * .965), 1.455)), 0x6a2724)
    if not opened:
        if not far:
            add(K(line((0, .53), (0, 2.34))), DARK); add(K(ring(box(-.82, .53, .82, 2.34), .013)), DARK); add(K(box(.06, .98, .20, 1.03)), DARK); add(K(box(-.24, .64, .24, .75)), WHITE_)
        for g, part, col, lit in back(far, B, opened): add(K(g), col, part, lit)
    add(box(sb(.53), -Q, B.S[-1] + 1, Q), GREY)
    cut(k, field, G, pts, B.spine, None, most=.6 if far else .30)
    # (behind the seam between the sheets, so no light comes through a hair of it)
    for i in range(0 if far else len(B.L) - 1):
        for g in (-1, 1):
            P = lambda j, d: B.bend(*(B.E[j] + B.N[j] * d * B.r[j])[:1], g * (W - .6 * B.r[j]), (B.E[j] + B.N[j] * d * B.r[j])[1]); k.face('paint', [P(i, -.35), P(i + 1, -.35), P(i + 1, .35), P(i, .35)], YEL if B.L[i][1] > .55 else GREY, (0, g, 0))
    # ---- the sides
    E = Polygon([*map(tuple, B.E), (TAIL + .04, .30), (2.74, .27)]).buffer(0); hou = unary_union([Point(c, .36).buffer(.435, quad_segs=3 if far else 10) for c in (FA, RA)]); hou = unary_union([hou, *(box(c - .43, .1, c + .43, .36) for c in (FA, RA))])
    for g in (-1, 1):
        G = []; X = lambda a, b: B.side(g, a, b); f = 1 if g > 0 else -1; cab = rnd([(1.63, 1.43), (.74, 1.43), (.74, 2.06), (1.15, 2.06)], .05); slide = rnd([(.34, 1.50), (-.56, 1.50), (-.56, 2.08), (.34, 2.08)], .06); rear = rnd([(-1.0, 1.50), (-2.45, 1.50), (-2.45, 2.08), (-1.0, 2.08)], .06)
        if not far:
            door = rnd([(1.80, 1.36), (1.72, 1.50), (1.17, 2.13), (.62, 2.13), (.62, .46), (1.33, .46), (1.47, .78), (1.80, .84)], .04); add(ring(door), JOINT); add(ring(cab.buffer(.012, join_style='mitre'), .024), FRIT); add(line((1.41, 1.44), (1.41, 1.80), w=.03), FRIT)
            if g < 0: add(ring(rnd([(.54, .46), (-.74, .46), (-.74, 2.28), (.54, 2.28)], .05)), JOINT)
            else: add(ring(rnd([(-.90, .60), (-1.28, .60), (-1.28, 1.25), (-.90, 1.25)], .03)), JOINT); add(ring(rnd([(.50, .66), (.30, .66), (.30, .86), (.50, .86)], .03)), JOINT)
            add(ring(slide.buffer(.01, join_style='mitre'), .02), FRIT); add(star(-1.55, 1.80, .27), BLUE_); add(words('113', -2.22, 1.68, .24, f), RED_); add(words('AMBULANCE', -.72, 2.17, .145, f), RED_)
            add(line((1.95, 1.0), (1.95, .80)), JOINT)
            add(unary_union([box(1.88 if g > 0 else 1.88, 1.10, 1.98, 1.13)]), 0xe0913c)
        else: add(star(-1.55, 1.80, .27), BLUE_)
        add(cab, PANE, 'glass'); add(slide, FROST)
        if far: add(box(-2.8, .88, 2.2, 1.22), 0xd48a42)
        else:
            for i in range(-8, 7):
                for j in (0, 1): add(box(i * .36 + (.0), .87 + j * .175, i * .36 + .36, 1.045 + j * .175), RED_ if (i + j) % 2 else LIMEY) if i * .36 + .36 < 2.2 else None
        add(box(-9, 0, 9, .50), GREY)
        gr = [(a, b) for a in np.arange(-2.8, 2.9, .9 if far else .36) for b in ((.8, 1.5, 2.1) if far else (.4, .72, .80, .88, 1.3, 1.6, 1.9, 2.2, 2.4))]
        cut(k, E.difference(hou), [*G], gr, X, lambda u, v, y: (0, g, 0), most=.9 if far else .30)


def leaf(k, B, g):
    """A back door swung open: the same paint outside, white inside. g: whose."""
    a = math.radians(105); h = (-2.86, g * .83); d = (-math.sin(a), g * -math.cos(a)); n = (-math.cos(a) * -1, g * -math.sin(a) * -1); th = .045
    P = lambda o: (lambda w, y: (h[0] + d[0] * w + o * n[0], h[1] + d[1] * w + o * n[1], y))
    F = box(.01, .53, .80, 2.33).buffer(-.05).buffer(.05, quad_segs=3); pane = box(.08, 1.50, .72, 2.14).buffer(-.05).buffer(.05, quad_segs=3)
    move = lambda q: shapely.transform(q, lambda A: np.c_[.82 - np.abs(A[:, 0]), A[:, 1]]); outs = [(move(q.intersection(box(0, 0, 1, 3) if g > 0 else box(-1, 0, 0, 3))), part, c, l) for q, part, c, l in back(False, B, True)]
    front = (n[0], n[1], 0); rear = (-n[0], -n[1], 0)
    cut(k, F, outs, [], P(0 + th), lambda *_: front); cut(k, F, [(pane, 'paint', FROST, False), (ring(pane, .03), 'paint', FRIT, False), (ring(F.buffer(-.06), .014), 'paint', 0xa9adb0, False), (box(.14, .75, .66, 1.3), 'paint', 0xc9ccce, False), (F, 'paint', WHITE_, False)], [], P(0), lambda *_: rear)
    C = list(F.exterior.coords)
    for p, q in zip(C, C[1:]): k.face('paint', [P(0)(*p), P(0)(*q), P(th)(*q), P(th)(*p)], DARK, (*[x * ((p[0] + q[0]) / 2 - .4) for x in d], (p[1] + q[1]) / 2 - 1.4))
    k.box('paint', *sorted((P(-.02)(.7, 0)[0], P(-.05)(.64, 0)[0])), *sorted((P(-.02)(.7, 0)[1], P(-.05)(.64, 0)[1])), 1.0, 1.35, 0xe2bd4a, skip='')


def room(k):
    """What the open doors show: a white room under its lamps, cupboards, a seat, the stretcher on its rails."""
    u0, u1, w, y0, y1 = -2.84, .30, .80, .53, 2.33; n = len(k.f); inn = lambda c: lambda u, v, y: dim(c, .62 + .36 * (y - y0) / (y1 - y0))
    for p, c, o in (([(u0, -w, y0), (u1, -w, y0), (u1, w, y0), (u0, w, y0)], 0x77889a, (0, 0, 1)), ([(u0, -w, y1), (u1, -w, y1), (u1, w, y1), (u0, w, y1)], 0xf3f4f2, (0, 0, -1)), ([(u1, -w, y0), (u1, w, y0), (u1, w, y1), (u1, -w, y1)], 0xe6e9ea, (-1, 0, 0)),
        ([(u0, -w, y0), (u1, -w, y0), (u1, -w, y1), (u0, -w, y1)], 0xe9ecec, (0, 1, 0)), ([(u0, w, y0), (u1, w, y0), (u1, w, y1), (u0, w, y1)], 0xe9ecec, (0, -1, 0))): k.face('paint', p, inn(c), o)
    for g in (-1, 1): k.face('lamp', [(-2.6, g * .30 - .05, y1 - .02), (0, g * .30 - .05, y1 - .02), (0, g * .30 + .05, y1 - .02), (-2.6, g * .30 + .05, y1 - .02)], 0xfff4dc, (0, 0, -1), lit=True)
    for a in (-2.75, -1.85, -.95):                                  # cupboards on the left, sliding doors with rounded pulls
        k.box('paint', a, a + .86, -w, -.47, 1.62, 2.22, 0xd5dadd, skip='n'); k.box('paint', a + .02, a + .41, -.47, -.452, 1.66, 2.18, 0x9fb4c4, skip='s' if 0 else ''); k.box('paint', a + .45, a + .84, -.47, -.452, 1.66, 2.18, 0xaec0cd, skip=''); k.box('paint', a + .36, a + .39, -.452, -.435, 1.85, 2.0, GREY, skip='')
        k.box('paint', a, a + .86, -w, -.42, y0, 1.28, 0xdfe3e4, skip='nb'); [k.box('paint', a + .03, a + .83, -.42, -.402, y, y + .20, 0xc3ccd2, skip='') for y in (.58, .81, 1.04)]; [k.box('paint', a + .33, a + .53, -.402, -.382, y, y + .025, GREY, skip='') for y in (.70, .93, 1.16)]
    k.box('paint', -2.75, -.09, -w, -.40, 1.28, 1.31, 0x8fa3b2)
    for u, c, h in ((-2.5, 0xe08a3c, .26), (-2.05, 0xc63f38, .22), (-1.5, 0x3f6fc4, .30), (-.9, 0xe2bd4a, .2)): k.box('paint', u - .15, u + .15, -.72, -.48, 1.31, 1.31 + h, c); k.box('paint', u - .06, u + .06, -.62, -.58, 1.31 + h, 1.35 + h, DARK)
    # the stretcher
    k.box('paint', -2.72, -.72, .02, .60, .78, .83, 0xe2a23c, skip='')
    for v in (.06, .56): k.tube('paint', [(-2.78, v, .74), (-.70, v, .74)], .018, SILVER, 6); k.tube('paint', [(-2.5, v, .86), (-2.5, v, 1.04), (-1.5, v, 1.04), (-1.5, v, .86)], .012, SILVER, 5); [k.tube('paint', [(u, v, .74), (u + .2, v, .60)], .015, SILVER, 5) for u in (-2.55, -1.2)]; [pod(k, (u + .2, v, .585), (.055, .018, .055), BLACK, n=8, m=4, pw=1) for u in (-2.55, -1.2)]
    pod(k, (-1.95, .31, .885), (.72, .26, .06), 0x3d5a88, n=16, m=6, pw=.35); pod(k, (-.98, .31, .965), (.28, .25, .06), 0x3d5a88, n=12, m=6, pw=.35); pod(k, (-1.0, .31, 1.045), (.16, .2, .05), WHITE_, n=12, m=6); pod(k, (-2.45, .31, .965), (.18, .24, .05), 0xd86a3c, n=12, m=5, pw=.35)
    for u in (-2.15, -1.55): k.box('paint', u - .025, u + .025, .045, .575, .94, .95, 0xc63f38)
    # the seat against the front wall, bottles, a monitor, hoses
    pod(k, (-.20, .33, 1.0), (.23, .24, .07), 0x3f5068, n=12, m=5, pw=.4); pod(k, (.05, .33, 1.35), (.07, .24, .36), 0x3f5068, n=12, m=6, pw=.4); k.box('paint', -.3, .0, .2, .46, y0, .94, 0x7d868e)
    for u in (-.35, -.55): k.tube('paint', [(u, .70, .56), (u, .70, 1.12)], .07, 0xe9ecec, 10); k.tube('paint', [(u, .70, 1.12), (u, .70, 1.22)], .028, 0x3f8f6a, 8)
    k.box('paint', -1.35, -1.05, .66, .78, 1.45, 1.70, DARK, skip='s'); k.face('lamp', [(-1.33, .655, 1.48), (-1.07, .655, 1.48), (-1.07, .655, 1.67), (-1.33, .655, 1.67)], 0x5fb08a, (0, -1, 0), lit=True)
    for u in (-2.3, -1.9, -1.6): k.tube('paint', [(u, .78, 1.9), (u - .04, .70, 1.7), (u + .05, .72, 1.45), (u, .78, 1.30)], .01, 0x3f8f6a if u < -2 else 0xd9dcdc, 5)
    k.tube('paint', [(-2.4, .0, 2.27), (-.4, .0, 2.27)], .016, 0xe2bd4a, 6)
    for (a, b), o in (((u0, u0 - .03), 0),):                            # the door frame's rubber
        for p in ([(a, -w, y0), (a, w, y0)], [(a, w, y0), (a, w, y1)], [(a, w, y1), (a, -w, y1)], [(a, -w, y1), (a, -w, y0)]): k.bar('paint', p[0], p[1], .035, .035, BLACK)


def ambulance(opened=False, far=False):
    parts.hold(.30); k = Kit(seed=72); B = Skin(far); body(k, B, far, opened and not far); n = len(k.f); q = Kit(seed=74); outer(q, B, far); beacon(q, far)
    shaded(k, reach=.7, strength=.5, ground=0, rays=12 if far else 32); q.shade(reach=.5, rays=12 if far else 32, strength=.5, ground=0, others=(k,)); k.f += q.f
    if opened and not far:
        n = len(k.f); r = Kit(seed=73); room(r)
        for g in (-1, 1): leaf(r, B, g)
        shaded(r, reach=.5, strength=.4, rays=24); k.f += r.f
    elif opened: k.box('paint', -3.62, -2.88, .84, .88, .53, 2.33, 0xd48a42, skip=''); k.box('paint', -3.62, -2.88, -.88, -.84, .53, 2.33, 0xd48a42, skip='')
    parts.hold(.55); return k
