"""Old houses with thick walls that a car drives into: churches, spas, a theatre (27 Dec 2026, Martin: "find 5-10 places/buildkings/landmarks in every
city ... and make them possible to drive into"). halls.py is the kit (its frame, its light, what a car meets); here is what such a house has that a
shopping centre has not: walls a metre thick with arched windows seen from both sides, wooden doors, vaults, steep roofs, pews, rows of seats.

Such a sight is either made whole (Pärnu's St Elizabeth's), or its outside stays as the game has it and only its doors are cut into that (`kept()`: the
doorways go into the plan as `cuts`, src/world/tartu/hollow.js): then a recipe is the doors' own frames and what is behind them.

A side is a Line of halls.py. s runs along it, o out of it (o = -H.T is its inner face), y the map's height."""
from halls import *                                                     # noqa: F401,F403

LIME, WOOD, BRASS, STONE, TILE = 0xf3efe6, 0x6b4a34, 0xd2ab5c, 0xb9b3a8, 0xb5644a
DUSK = (0xf6cfa8, 0xeab9c4, 0xb9b7dc)                                    # (what stands in a window seen from inside: the evening sky, from its foot up)


def thick(t):
    """The walls' thickness: H.inn the rooms' own outline, H.span[side] = where along a side its inner face begins and ends."""
    H.T = t; H.inn = inset(H.out, t); H.inside = Polygon(H.inn); H.span = {}
    for l, a, b in zip(H.F, H.inn, H.inn[1:] + H.inn[:1]): H.span[id(l)] = (l.at(*a), l.at(*b))


H.kept, H.skin = False, 0.0
def kept(skin=0.1):
    """The house stays as it stands on the map: a door's frame lies `skin` before its wall (a painted front hangs 7 cm out), and its opening is cut into it."""
    H.kept, H.skin = True, skin


def roof_over(base, x, z, r=70):
    """The map's own roof over a kept house: f(u, v) -> its lowest height there (None: none), for `under`."""
    Q, _, K_ = mapdata.house(base, x, z, r); T = [([uv(p[0], p[2]) for p in q], [p[1] for p in q]) for q, k in zip(Q, K_) if k == 1]
    def f(u, v):
        low = None
        for (a, b, c), y in T:
            d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(d) < 1e-6: continue
            p = ((b[1] - c[1]) * (u - c[0]) + (c[0] - b[0]) * (v - c[1])) / d; q = ((c[1] - a[1]) * (u - c[0]) + (a[0] - c[0]) * (v - c[1])) / d
            if min(p, q, 1 - p - q) > -1e-6: h = p * y[0] + q * y[1] + (1 - p - q) * y[2]; low = h if low is None else min(low, h)
        return low
    return f
def under(over, name, poly, y, step=1.5):
    """Says where a ceiling (y: a height or f(u, v)) would stick out of the map's roof over it."""
    a0, b0, a1, b1 = poly.bounds; y = flat(y); bad = []
    for u in np.arange(a0 + 0.3, a1, step):
        for v in np.arange(b0 + 0.3, b1, step):
            if poly.contains(Point(u, v)):
                h = over(u, v)
                if h is None or h < y(u, v) + 0.1: bad.append((round(float(u), 1), round(float(v), 1), None if h is None else round(float(h), 1)))
    lows = [h for h in (over(u, v) for u in np.arange(a0 + 0.3, a1, step) for v in np.arange(b0 + 0.3, b1, step) if poly.contains(Point(u, v))) if h is not None]
    print(f'{name}: the roof over it from {min(lows, default=0):.1f} m' + (f', the ceiling through it at {len(bad)} places: {bad[:6]}' if bad else ''), flush=True)


class Op:
    """An opening in a wall: s its middle, w its width, y0 its foot, y1 its crown. kind: 'round' a half circle on top, 'flat', or a figure: how high its flat arch rises."""

    def __init__(self, s, w, y0, y1, kind='round', n=8): self.s, self.w, self.y0, self.y1, self.kind, self.n = s, w, y0, y1, kind, n
    def pts(self, d=0.0, foot=0.0):
        """Its outline, d larger all round but for its foot (foot: how much there)."""
        a, b, y0, y1 = self.s - self.w / 2 - d, self.s + self.w / 2 + d, self.y0 - foot, self.y1 + d; r = (b - a) / 2
        if self.kind == 'flat': return [(a, y0), (b, y0), (b, y1), (a, y1)]
        if self.kind == 'disc': c = (self.y0 + self.y1) / 2; q = (self.y1 - self.y0) / 2 + d; return [(self.s + q * math.cos(2 * math.pi * i / (2 * self.n)), c + q * math.sin(2 * math.pi * i / (2 * self.n))) for i in range(2 * self.n)]
        h = r if self.kind == 'round' else self.kind
        return [(a, y0), (b, y0)] + [(self.s + r * math.cos(math.pi * i / self.n), y1 - h + h * math.sin(math.pi * i / self.n)) for i in range(self.n + 1)]
    def poly(self, d=0.0, foot=0.0): return Polygon(self.pts(d, foot))
    @property
    def spring(self): return self.y1 - (0 if self.kind == 'flat' else self.w / 2 if self.kind == 'round' else (self.y1 - self.y0) / 2 if self.kind == 'disc' else self.kind)


def sheet(k, part, line, shape, col, o=0.0, inside=False, size=1.7, lit=False):
    """An upright face of any outline (a polygon in s, y), in squares small enough for its light."""
    N = line.I if inside else line.N; a0, b0, a1, b1 = shape.bounds
    for i in range(math.floor(a0 / size), math.ceil(a1 / size)):
        for j in range(math.floor(b0 / size), math.ceil(b1 / size)):
            c = shape.intersection(box(i * size, j * size, (i + 1) * size, (j + 1) * size))
            for g in getattr(c, 'geoms', [c]):
                if g.geom_type != 'Polygon' or g.area < 0.003: continue
                for m in convexes(g.simplify(0.004)):
                    m = [line.P(q[0], o, q[1]) for q in m]
                    for n in range(1, len(m) - 1, 2): k.face(part, [m[0], m[n], m[n + 1]] + ([m[n + 2]] if n + 2 < len(m) else []), col, N, lit)


def edge(k, part, line, pts, o0, o1, col, into=True, foot=True, lit=False):
    """The band between o0 and o1 round an outline: a window's reveal (into: it looks into the opening) or a frame's own edge."""
    cs, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    for i, (p, q) in enumerate(zip(pts, pts[1:] + pts[:1])):
        if math.dist(p, q) < 0.004 or (i == 0 and not foot): continue
        n = (q[1] - p[1], p[0] - q[0]); m = ((p[0] + q[0]) / 2 - cs, (p[1] + q[1]) / 2 - cy)
        if (n[0] * m[0] + n[1] * m[1] > 0) == into: n = (-n[0], -n[1])
        k.face(part, [line.P(p[0], o0, p[1]), line.P(q[0], o0, q[1]), line.P(q[0], o1, q[1]), line.P(p[0], o1, p[1])], col, (line.d[0] * n[0], line.d[1] * n[0], n[1]), lit)


def bars(k, line, op, o, col, across=3, rows=0.62, w=0.05, deep=0.05, part='paint', back=False, first=None):
    """A window's bars: `across` panes wide, a bar every `rows` m (back: seen from inside)."""
    a, b = op.s - op.w / 2, op.s + op.w / 2; P = op.poly(); skip = ('o' if back else 'i') + 'tbaz'
    for i in range(1, across):
        s = a + (b - a) * i / across; g = P.intersection(LineString([(s, op.y0 - 1), (s, op.y1 + 1)]))
        if g.length > 0.1: line.block(k, part, s - w / 2, s + w / 2, o - deep / 2, o + deep / 2, op.y0, op.y0 + g.length, col, skip)
    y = op.y0 + (first or rows)
    while y < op.y1 - 0.15:
        g = P.intersection(LineString([(a - 1, y), (b + 1, y)]))
        if g.length > 0.1: line.block(k, part, g.bounds[0], g.bounds[2], o - deep / 2, o + deep / 2, y - w / 2, y + w / 2, col, skip)
        y += rows


def window(line, op, wall, deep=0.28, frame=0x7a3f30, trim=None, across=3, rows=0.62, band=0.32, glass=WIN, sill=True, day=1.0, inwall=LIME, seen=True, din=0.45, wpart='concrete', bar=0.055, power=0.55, out=True):
    """A window in a thick wall: from the street its reveal, its glass and bars (and a painted band round it: trim); from inside the evening sky behind the same bars.
    seen: it has an inner side (a loft's or a tower's window has none); out: it has a side to the street (a kept house has its own there)."""
    if out: _window(line, op, wall, deep, frame, trim, across, rows, band, glass, sill, wpart, bar)
    if not seen: return
    i, T = kit('in'), H.T; edge(i, 'lit render', line, op.pts(), -T, -T + din, inwall); h = op.y1 - op.y0
    sky = lambda u, v, y: dim(mixed(DUSK[0], DUSK[1], 2 * (y - op.y0) / h) if y < op.y0 + h / 2 else mixed(DUSK[1], DUSK[2], 2 * (y - op.y0) / h - 1), day)
    sheet(i, 'lamp', line, op.poly(), sky, -T + din, True, max(1.2, h / 3), True); bars(i, line, op, -T + din - 0.05, dim(frame, 0.8), across, rows, bar, 0.05, 'lit render', True)
    n = max(1, round(h / 2.2))
    for j in range(n): H.lamps.append((*line.p(op.s, -T - 0.25), op.y0 + h * (j + 0.5) / n, power * op.w * h / n))
def _window(line, op, wall, deep, frame, trim, across, rows, band, glass, sill, wpart, bar):
    k = kit('shell'); edge(k, wpart, line, op.pts(), 0.0, -deep, dim(trim or wall, 0.9), foot=True)
    sheet(k, 'glass', line, op.poly(), dim(glass, 0.9 + 0.2 * rnd.random()), -deep, size=40); bars(k, line, op, -deep + 0.03, frame, across, rows, bar)
    f = [op.pts(), op.pts(-0.07, -0.07)]; ring_ = Polygon(f[0]).difference(Polygon(f[1])); sheet(k, 'paint', line, ring_, frame, -deep + 0.05, size=40)
    if trim is not None:
        g = op.poly(band).difference(op.poly()); sheet(k, wpart, line, g, trim, 0.035, size=40); edge(k, wpart, line, op.pts(band), 0.0, 0.035, dim(trim, 0.92), into=False, foot=False)
    if sill: line.block(k, wpart, op.s - op.w / 2 - band, op.s + op.w / 2 + band, 0.0, 0.1, op.y0 - 0.14, op.y0, trim or PALE, 'i')


def dusky(line, a, b, y, head, o):
    """What a doorway shows from afar: a dim hall."""
    m = y + (head - y) * 0.4
    for z0, z1, c0, c1 in ((y, m, 0x4a4038, 0x7f6f5f), (m, head, 0x7f6f5f, 0xa8927a)): line.sheet(kit('far'), 'lit render', a, b, z0, z1, lambda u, v, w_, z0=z0, c0=c0, c1=c1: c0 if w_ < z0 + 0.01 else c1, o)
def folded(k, line, a, b, y, head, o, col):
    """A door's two leaves, boards on a frame, back against the wall inside."""
    for x, e in ((a, -1), (b, 1)):
        s0, s1 = sorted((x + e * 0.03, x + e * ((b - a) / 2 + 0.03))); q = o - 0.03
        line.block(k, 'lit boards', s0, s1, q - 0.07, q, y + 0.03, head - 0.03, col, 't' if head > 6 else '')
        for z in (y + 0.25, (y + head) / 2, head - 0.35): line.block(k, 'lit wood', s0 + 0.04, s1 - 0.04, q - 0.11, q - 0.07, z, z + 0.16, dim(col, 0.82), 'o')
def way_in(line, op, T, patch, wall, trim, inwall, wood=WOOD, band=0.26, leaf=True):
    """The street's side of a door behind a portico: its wall is no front of the house, so the ramp and its gap are said by themselves (`door`). patch: what
    of that wall is drawn here round the opening, where the old one was taken out (an outline in (s, y))."""
    k, i = kit('shell'), kit('in'); a, b = op.s - op.w / 2, op.s + op.w / 2; head = op.spring
    sheet(k, 'concrete', line, patch.difference(op.poly()), wall, 0.0, size=40); edge(k, 'concrete', line, op.pts(), 0.06, -T * 0.6, dim(trim, 0.94), foot=False); edge(i, 'lit render', line, op.pts(), -T * 0.6, -T, inwall, foot=False)
    sheet(k, 'concrete', line, op.poly(band).difference(op.poly()).intersection(patch), trim, 0.06, size=40); edge(k, 'concrete', line, op.pts(band), 0.0, 0.06, dim(trim, 0.92), into=False, foot=False)
    dusky(line, a, b, op.y0, op.y1 - 0.02, -T * 0.6 - 0.05)
    if leaf: folded(i, line, a, b, op.y0, head, -T, wood)
def ramp(line, s0, s1, far, y, g, col=0xb4aea6, side=0x9c958c, part='flags', n=6):
    """A ramp of stone down from a front, laid over its steps."""
    k = kit('shell'); f = lambda t: (far * t, y + (g - y) * t)
    for j in range(n): (o0, y0), (o1, y1) = f(j / n), f((j + 1) / n); k.face(part, [line.P(s0, o0, y0), line.P(s1, o0, y0), line.P(s1, o1, y1), line.P(s0, o1, y1)], dim(col, 0.95 + 0.1 * rnd.random()), (0, 0, 1))
    for s, n_ in ((s0, line.W), (s1, line.E)): k.face('concrete', [line.P(s, 0, y), line.P(s, far, g), line.P(s, far, g - 0.3), line.P(s, 0, g - 0.3)], side, n_)


def gate(name, line, s, w, h, kind='round', far=2.6, wood=WOOD, trim=LIME, wall=LIME, g=None, stone=0xa9a49b, leaf=True, fan=True, col2=None, band=0.35, inwall=LIME, deep=0.32, T=None, at=None):
    """An open door in a thick wall, w wide and h high to its crown, its wooden leaves folded back on the inner side of the wall, a ramp of stone down to the ground.
    Returns its opening (for the wall's faces)."""
    T = H.T if T is None else T; op = Op(s, w, H.floor, H.floor + h, kind); head = op.spring if fan and kind != 'flat' else op.y1
    d = door(name, line.p(s), w, far, head, line=line, g=g); d['op'] = op; op.s = d['s']; s = op.s; a, b, y = s - w / 2, s + w / 2, H.floor; k, i = kit('shell'), kit('in')
    q = H.skin if H.kept else 0.0; P = op.pts(); edge(k, 'concrete', line, P, q, -deep, dim(wall if trim is None else trim, 0.94), foot=False);
    if H.kept and kind != 'flat': sheet(k, 'concrete', line, box(a, op.spring - 0.02, b, op.y1).difference(op.poly()), trim or wall, q, size=40)      # (the cut is square, its crown round)
    edge(i, 'lit render', line, P, -deep, -T, inwall, foot=False)
    if trim is not None: sheet(k, 'concrete', line, op.poly(band).difference(op.poly()), trim, q + 0.05, size=40); edge(k, 'concrete', line, op.pts(band), 0.0, q + 0.05, dim(trim, 0.92), into=False, foot=False)
    if fan and kind != 'flat':                                             # (over the leaves: a beam and a fanlight)
        z = op.spring; line.block(k, 'wood', a, b, -deep - 0.12, -deep, z, z + 0.14, wood); r = w / 2; top = op.y1 - z
        fanlight = op.poly().intersection(box(a, z + 0.14, b, op.y1 + 1)); sheet(kit('near'), 'clear', line, fanlight, 0x5a6f74, -deep - 0.06, size=40); sheet(kit('far'), 'lit render', line, fanlight, 0xb59f86, -deep - 0.08, size=40)
        for t in (0.25, 0.5, 0.75): c, q = math.cos(math.pi * t), math.sin(math.pi * t); k.bar('wood', line.P(s, -deep - 0.06, z + 0.1), line.P(s + c * r, -deep - 0.06, z + q * top), 0.05, 0.05, wood)
    dusky(line, a, b, y, head, -deep - 0.1)
    if leaf: folded(i, line, a, b, y, head, -T, col2 or wood)
    fl = Polygon([line.p(a, 0.0), line.p(b, 0.0), line.p(b, -T - 0.01), line.p(a, -T - 0.01)]); tiles(i, 'lit slabs', fl, y, 1.2, STONE, 1)
    q0 = d['g'] - 0.04; A = [line.P(a - 0.1, 0.0, y), line.P(b + 0.1, 0.0, y)]; B = [line.P(b + 0.1, far, q0), line.P(a - 0.1, far, q0)]
    for j in range(5): p, q = j / 5, (j + 1) / 5; k.face('flags', [lerp(A[0], B[1], p), lerp(A[1], B[0], p), lerp(A[1], B[0], q), lerp(A[0], B[1], q)], dim(stone, 0.94 + 0.12 * rnd.random()), (0, 0, 1))
    for x, n in ((a - 0.1, line.W), (b + 0.1, line.E)): k.face('concrete', [line.P(x, 0, y), line.P(x, far, q0), line.P(x, far, q0 - 0.3), line.P(x, 0, q0 - 0.3)], dim(stone, 0.8), n)
    d['T'] = T; return op


def solid(top=None):
    """The rooms' own side of the walls, open at the doors, and each door's two cheeks (halls.py has the street's side)."""
    for l in H.F:
        p, q = H.span[id(l)]; ds = sorted((d for d in H.doors if d['line'] is l), key=lambda d: d['s']); x = p
        for d in ds:
            a, b = d['s'] - d['w'] / 2, d['s'] + d['w'] / 2; wall(l.p(x, -H.T), l.p(a, -H.T), l.I, top or H.ceil); x = b; wall(l.p(a, -H.T), l.p(b, -H.T), l.I, top or H.ceil, d['head'] + 0.12)
            wall(l.p(a, 0.0), l.p(a, -H.T), l.E, top or H.ceil); wall(l.p(b, 0.0), l.p(b, -H.T), l.W, top or H.ceil)
        wall(l.p(x, -H.T), l.p(q, -H.T), l.I, top or H.ceil)


def face(line, ops, y0, top, bands, part='concrete', o=0.0, size=4.0, s0=0.0, s1=None, k=None):
    """A wall's street side: top a height or the points (s, y) of its upper edge from its one end to the other; bands [(from which height, colour, part or None)...] from the foot up."""
    s1 = line.L if s1 is None else s1; up = [(s0, top), (s1, top)] if not isinstance(top, (list, tuple)) else list(top)
    shape = Polygon([(s1, y0), (s0, y0)] + up).buffer(0).difference(unary_union([p.poly() for p in ops]) if ops else Polygon()); H_ = max(p[1] for p in up)
    for i, (y, col, *q) in enumerate(bands):
        y2 = bands[i + 1][0] if i + 1 < len(bands) else H_ + 1; b = shape.intersection(box(s0 - 1, y if i else y0 - 1, s1 + 1, y2))
        if not b.is_empty: sheet(k or kit('shell'), (q and q[0]) or part, line, b, col, o, size=size)


def lining(line, ops, y0, top, col=LIME, part='lit render', size=1.7, dado=None, s0=None, s1=None, T=None):
    """The same wall from inside: plaster, with a dado of another colour if (height, colour, part) is given. top as in `face`."""
    p, q = H.span[id(line)] if s0 is None else (s0, s1); up = [(p, top), (q, top)] if not isinstance(top, (list, tuple)) else list(top); T = H.T if T is None else T
    shape = Polygon([(q, y0), (p, y0)] + up).buffer(0).difference(unary_union([w.poly() for w in ops]) if ops else Polygon()); k = kit('in')
    if dado:                                                              # (how high it is, its colour, and its own surface if it has one)
        sheet(k, dado[2] if len(dado) > 2 else part, line, shape.intersection(box(p - 1, y0 - 1, q + 1, y0 + dado[0])), dado[1], -T, True, size)
        shape = shape.intersection(box(p - 1, y0 + dado[0], q + 1, 99))
    sheet(k, part, line, shape, col, -T, True, size)


def inner(line, ops, y0, top, col=LIME, dado=None, part='lit render', size=1.7):
    """One face of a wall inside the house, with its openings (`arches` lays a wall whose both faces are alike)."""
    shape = Polygon([(line.L, y0), (0, y0)] + ([(0, top), (line.L, top)] if not isinstance(top, (list, tuple)) else list(top))).buffer(0)
    if ops: shape = shape.difference(unary_union([o.poly() for o in ops]))
    if dado: sheet(kit('in'), dado[2] if len(dado) > 2 else part, line, shape.intersection(box(-1, y0 - 1, line.L + 1, y0 + dado[0])), dado[1], size=size); shape = shape.intersection(box(-1, y0 + dado[0], line.L + 1, 99))
    sheet(kit('in'), part, line, shape, col, size=size)


def course(line, y, prof, col, s0=0.0, s1=None, part='concrete', k=None, ends=''):
    """A cornice or a belt: prof [(how far out, how high)...] one on another from y up."""
    s1 = line.L if s1 is None else s1; k = k or kit('shell')
    for i, (o, h) in enumerate(prof): n = max(1, round((s1 - s0) / 8)); [line.block(k, part, s0 + (s1 - s0) * j / n, s0 + (s1 - s0) * (j + 1) / n, 0.0, o, y, y + h, col, 'i' + ('a' if j else '') + ('z' if j < n - 1 else '') + ends) for j in range(n)]; y += h
def quoins(line, s, way, y0, y1, col, w=(0.62, 0.42), h=0.42, part='concrete', out=0.04):
    """A corner's stones, long and short in turn (way 1: along the line from s, -1 back)."""
    n = max(2, round((y1 - y0) / h)); h = (y1 - y0) / n; k = kit('shell')
    for i in range(n): a, b = sorted((s, s + way * w[i % 2])); line.block(k, part, a, b, 0, out, y0 + i * h + 0.012, y0 + (i + 1) * h - 0.012, dim(col, 0.96 + 0.08 * rnd.random()), 'i')


def pitch(pts, col=TILE, part='pantiles', k=None, under=None, stand=True, size=6.0):
    """A roof's plane over its points (u, v, y), its underside `under` (a colour) and what a car could stand on up there."""
    k = k or kit('shell'); poly = Polygon([p[:2] for p in pts]); spread = lambda t: abs(area([p[:2] for p in t]))
    f = slope(*max(([p, q, r] for i, p in enumerate(pts) for j, q in enumerate(pts[:i]) for r in pts[:j]), key=spread))      # (through the three points that lie widest apart)
    tiles(k, part, poly, f, size, col, 1)
    if under is not None: tiles(k, 'concrete', poly, lambda u, v: f(u, v) - 0.12, 9, under, -1)
    if stand: H.roofs.append(dict(p=[p[:2] for p in pts], y=f))
    return f


def vault(poly, f, size=1.5, col=LIME, part='lit render', k=None): tiles(k or kit('in'), part, poly, f, size, col, -1)
def rib(k, path, w, h, col, part='lit render'): [k.bar(part, a, b, w, h, col, 'az') for a, b in zip(path, path[1:])]


def arches(line, t, ops, y0, top, back=None, col=LIME, part='lit render', trim=None, band=0.25, bcol=None, stop=None):
    """A wall inside the house with ways through it: line its one face, t how thick; top and back how high each face goes (a height or its points (s, y)).
    What stands between its openings stops a car."""
    i = kit('in'); lo = unary_union([o.poly() for o in ops]) if ops else Polygon(); other = Line(line.p(0, -t), line.p(line.L, -t), (-line.n[0], -line.n[1])); pts = lambda y: [(0, y), (line.L, y)] if not isinstance(y, (list, tuple)) else list(y)
    for l, y, c in ((line, top, col), (other, top if back is None else back, bcol or col)):
        sheet(i, part, l, Polygon([(line.L, y0), (0, y0)] + pts(y)).buffer(0).difference(lo), c)
        for o in ops if trim is not None else (): sheet(i, 'lit render', l, o.poly(band).difference(o.poly()), trim, 0.04, size=3); edge(i, 'lit render', l, o.pts(band), 0.0, 0.04, dim(trim, 0.92), into=False, foot=False)
    x, H_ = 0.0, max(q[1] for q in pts(top))
    for o in ops: edge(i, part, line, o.pts(), 0, -t, dim(col, 0.96), foot=False)
    for a, b in sorted((o.s - o.w / 2, o.s + o.w / 2) for o in ops if o.y0 < y0 + 0.5) + [(line.L, line.L)]:
        if a - x > 0.05: post(*line.p((x + a) / 2, -t / 2), (a - x) / 2, t / 2, stop or H_, line.d)
        x = b


# ---------------------------------------------------------------- what stands in such a hall
def rows(k, u0, u1, v0, v1, look, n=None, step=0.95, kind='pew', col=WOOD, cloth=None, plane=None, seat=0.56, solid=True):
    """Rows of pews or seats over a block, those who sit there looking `look` (a way along u or v). plane: the floor's height f(u, v)."""
    f = plane or (lambda u, v: H.floor); along = abs(look[0]) > 0.5; L, W = ((u1 - u0), (v1 - v0)) if along else ((v1 - v0), (u1 - u0)); n = n or max(1, int((L + 0.1) / step)); w = (1 if (look[0] if along else look[1]) > 0 else -1)
    for i in range(n):
        x = (0.35 + step * i) if w > 0 else L - 0.35 - step * i
        a, b = ((u0 + x, v0), (u0 + x, v1)) if along else ((u0, v0 + x), (u1, v0 + x)); l = Line(a, b, look); y = f(*l.p(l.L / 2))
        if kind == 'pew':
            l.block(k, 'lit wood', 0.04, l.L - 0.04, -0.2, 0.2, y + 0.42, y + 0.47, col, 'baz'); l.block(k, 'lit wood', 0.04, l.L - 0.04, -0.27, -0.22, y + 0.1, y + 0.95, col, 'baz'); l.block(k, 'lit wood', 0.0, l.L, -0.31, -0.18, y + 0.95, y + 1.0, dim(col, 1.15), 'az')
            for s in (0.0, l.L - 0.05): l.block(k, 'lit wood', s, s + 0.05, -0.3, 0.22, y, y + 0.98, dim(col, 1.08), 'b')
        else:
            m = max(1, round(l.L / seat)); q = l.L / m
            for j in range(m):
                c = dim(cloth, 0.93 + 0.14 * rnd.random()); s0, s1 = j * q + 0.035, (j + 1) * q - 0.035
                k.face('lit render', [l.P(s0, -0.2, y + 0.46), l.P(s1, -0.2, y + 0.46), l.P(s1, 0.24, y + 0.48), l.P(s0, 0.24, y + 0.48)], c, (0, 0, 1)); k.face('lit render', [l.P(s0, 0.24, y + 0.3), l.P(s1, 0.24, y + 0.3), l.P(s1, 0.24, y + 0.48), l.P(s0, 0.24, y + 0.48)], dim(c, 0.9), l.N)
                l.block(k, 'lit render', s0, s1, -0.3, -0.2, y + 0.42, y + 1.0, c, 'baz')
            l.block(k, 'lit render', 0, l.L, -0.12, -0.02, y, y + 0.32, STEEL, 'tb')
            for s in (0.0, l.L - 0.05): l.block(k, 'lit wood', s, s + 0.05, -0.28, 0.24, y, y + 0.66, col, 'b')
    if solid: post((u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2, (v1 - v0) / 2, max(f(u, v) for u in (u0, u1) for v in (v0, v1)) + 0.95)


def chandelier(k, u, v, y, r=0.9, arms=10, up=None, col=BRASS, power=1.4):
    """A brass crown of candles on a chain."""
    up = up or H.ceil; k.lathe('lit render', u, v, [(0.0, y - 0.42), (0.16, y - 0.3), (0.2, y - 0.16), (0.08, y), (0.06, y + 0.5), (0.0, y + 0.62)], col, 8, cap=False); k.bar('lit render', (u, v, y + 0.55), (u, v, up), 0.02, 0.02, dim(col, 0.6), 'az')
    for i in range(arms):
        a = 2 * math.pi * i / arms; c, s = math.cos(a), math.sin(a); k.tube('lit render', [(u + c * 0.12, v + s * 0.12, y - 0.1), (u + c * r * 0.55, v + s * r * 0.55, y - 0.26), (u + c * r, v + s * r, y)], 0.022, col, 4)
        k.box('lamp', u + c * r - 0.025, u + c * r + 0.025, v + s * r - 0.025, v + s * r + 0.025, y, y + 0.2, 0xfff0d2, 'b')
    for i in range(3): a = 2.1 * i; H.lamps.append((u + r * 0.6 * math.cos(a), v + r * 0.6 * math.sin(a), y - 0.5, power))


def organ(k, line, s, y, w, h, col=0xe9e2d2, gold=BRASS, deep=1.3, o=0.0, pipes=0xc9ccd2):
    """An organ's front on a line: three towers of pipes and the fields between them in a painted case."""
    line.block(k, 'lit boards', s - w / 2, s + w / 2, o, o + deep, y, y + h * 0.28, col, 'ib'); line.block(k, 'lit render', s - w / 2, s + w / 2, o, o + deep - 0.35, y + h * 0.28, y + h * 0.8, dim(col, 0.35), 'ib')
    part = [(-0.5, 0.17, 0.95), (-0.33, 0.21, 0.72), (-0.12, 0.24, 1.0), (0.12, 0.21, 0.72), (0.33, 0.17, 0.95)]
    for a, b, t in part:
        s0, s1 = s + a * w, s + (a + b) * w; z0, z1 = y + h * 0.28, y + h * t; n = max(4, round((s1 - s0) / 0.16)); m = (s0 + s1) / 2
        for i in range(n): x = s0 + (s1 - s0) * (i + 0.5) / n; q = abs(x - m) / (s1 - s0) * 2; p = line.p(x, o + deep - 0.17); r = (s1 - s0) / n * 0.44; top = z1 - 0.35 - q * (z1 - z0) * 0.22; k.lathe('lit render', *p, [(r * 0.4, z0 + 0.02), (r, z0 + 0.3), (r, top), (r * 0.7, top)], pipes, 6, cap=False)
        for x in (s0, s1 - 0.09): line.block(k, 'lit render', x, x + 0.09, o + deep - 0.4, o + deep, z0, z1, col, 'ib')
        line.block(k, 'lit render', s0 - 0.06, s1 + 0.06, o + 0.3, o + deep + 0.08, z1 - 0.28, z1, col, 'i'); line.block(k, 'lit render', s0, s1, o + deep, o + deep + 0.02, z1 - 0.36, z1 - 0.28, gold, 'i')


def panel(k, line, s, y, w, h, col, frame=BRASS, o=0.0, kind='flat', pic=None):
    """A painting or a tablet in its frame (pic: f(a, b) -> colour over its face, 0 to 1 each way)."""
    op = Op(s, w, y, y + h, kind); sheet(k, 'lit render', line, op.poly(0.12, 0.12).difference(op.poly()), frame, o + 0.09, size=9); edge(k, 'lit render', line, op.pts(0.12, 0.12), o, o + 0.09, dim(frame, 0.85), into=False)
    if pic is None: sheet(k, 'lit render', line, op.poly(), col, o + 0.05, size=9); return
    n, m = max(3, round(w / 0.35)), max(4, round(h / 0.35))
    for i in range(n):
        for j in range(m):
            c = op.poly().intersection(box(s - w / 2 + w * i / n, y + h * j / m, s - w / 2 + w * (i + 1) / n, y + h * (j + 1) / m))
            if not c.is_empty and c.geom_type == 'Polygon':
                for q in convexes(c):
                    P = [line.P(a, o + 0.05, b) for a, b in q]
                    for t in range(1, len(P) - 1, 2): k.face('lit render', [P[0], P[t], P[t + 1]] + ([P[t + 2]] if t + 2 < len(P) else []), pic((i + 0.5) / n, (j + 0.5) / m), line.N)

def tables(k, u0, u1, v0, v1, step=2.3, col=OAK, along='v', bench=WOOD, w=0.85, cloth=None):
    """Long tables with a bench each side over a block, their length along v (or u)."""
    L, W = ((u1 - u0), (v1 - v0)) if along == 'v' else ((v1 - v0), (u1 - u0)); n = max(1, int((L + 0.6) / step)); y = H.floor
    for i in range(n):
        x = (L - (n - 1) * step) / 2 + i * step; l = Line(*(((u0 + x, v0), (u0 + x, v1), (1, 0)) if along == 'v' else ((u0, v0 + x), (u1, v0 + x), (0, 1))))
        l.block(k, 'lit boards', 0, l.L, -w / 2, w / 2, y + 0.7, y + 0.77, cloth or col, 'b' if cloth is None else '')
        for s in (0.35, l.L - 0.45): l.block(k, 'lit wood', s, s + 0.1, -w / 2 + 0.08, w / 2 - 0.08, y, y + 0.7, dim(col, 0.8), 'tb')
        for o in (-w / 2 - 0.36, w / 2 + 0.36):
            l.block(k, 'lit wood', 0.05, l.L - 0.05, o - 0.15, o + 0.15, y + 0.42, y + 0.48, bench, '')
            for s in (0.4, l.L - 0.5): l.block(k, 'lit wood', s, s + 0.08, o - 0.12, o + 0.12, y, y + 0.42, dim(bench, 0.85), 'tb')
        for j in range(int(l.L / 0.9)):                                   # (mugs and plates, a few)
            if rnd.random() < 0.45: p = l.p(0.5 + j * 0.9 + rnd.random() * 0.3, (rnd.random() - 0.5) * w * 0.6); k.lathe('lit render', *p, [(0.05, y + 0.77), (0.055, y + 0.95), (0.04, y + 0.95)], rnd.choice((0xe8d9a8, 0xf3efe6, 0xd2ab5c)), 6, cap=False)
    post((u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2, (v1 - v0) / 2, y + 0.8)


def drape(k, line, s0, s1, y0, y1, col, o=0.0, fold=0.34, deep=0.16, part='lit render'):
    """A curtain in folds."""
    n = max(2, round((s1 - s0) / fold)); n += n % 2; q = [(s0 + (s1 - s0) * i / n, o + (deep if i % 2 else 0.0)) for i in range(n + 1)]; m = max(1, round((y1 - y0) / 2.5))
    for i, ((a, c), (b, d)) in enumerate(zip(q, q[1:])):
        t = (d - c) / (b - a); w = (line.n[0] - line.d[0] * t, line.n[1] - line.d[1] * t); l = math.hypot(*w)
        for j in range(m): z0, z1 = y0 + (y1 - y0) * j / m, y0 + (y1 - y0) * (j + 1) / m; k.face(part, [line.P(a, c, z0), line.P(b, d, z0), line.P(b, d, z1), line.P(a, c, z1)], dim(col, 0.86 if i % 2 else 1.04), (w[0] / l, w[1] / l, 0))


def stage(k, line, s0, s1, deep, h=1.0, top=None, cloth=0x9a3f4c, wood=OAK2, back=0x4a3f52, o=0.0, side=1.3, val=1.0, front_=0xe9e0cd, power=2.2):
    """A stage before a wall (line, looking into the hall): its boards h up and `deep` out, a back cloth, two drawn curtains and the strip over them."""
    y = H.floor + h; top = top or H.ceil; tiles(k, 'lit boards', Polygon([line.p(s0, o), line.p(s1, o), line.p(s1, o + deep), line.p(s0, o + deep)]), y, 1.6, wood, 1)
    line.block(k, 'lit boards', s0, s1, o, o + deep, H.floor, y, front_, 'itb'); line.block(k, 'lit wood', s0, s1, o + deep - 0.05, o + deep + 0.05, y - 0.08, y + 0.02, BRASS, 'i')
    drape(k, line, s0, s1, y, top, back, o + 0.05, 0.6, 0.12)
    for a, b in ((s0, s0 + side), (s1 - side, s1)): drape(k, line, a, b, y, top - 0.3, cloth, o + deep - 0.6)
    drape(k, line, s0, s1, top - val, top, dim(cloth, 1.08), o + deep - 0.4, 0.5)
    n = max(2, round((s1 - s0) / 3))
    for i in range(n): H.lamps.append((*line.p(s0 + (s1 - s0) * (i + 0.5) / n, o + deep * 0.6), top - 0.6, power))
    p = line.p((s0 + s1) / 2, o + deep / 2); post(*p, (s1 - s0) / 2, deep / 2, top, line.d)


def truss(k, a, b, y, rise, col=WOOD, w=0.2, king=True, part='lit wood', foot=0.0):
    """A roof's timber across a hall from a to b (u, v): the tie beam at y, two rafters up to `rise` over it, a king post and struts."""
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); A, B, M = (*a, y), (*b, y), (*m, y + rise); q = lambda p, r, t: lerp(p, r, t)
    k.bar(part, A, B, w, w * 1.2, col, 'az'); k.bar(part, (*a, y + foot), M, w, w, col, 'az'); k.bar(part, (*b, y + foot), M, w, w, col, 'az')
    if king: k.bar(part, (*m, y), M, w * 0.8, w * 0.8, col, 'az'); [k.bar(part, (*m, y + 0.1), q((*p, y + foot), M, 0.55), w * 0.6, w * 0.6, col, 'az') for p in (a, b)]


def case(k, u, v, way, w=1.8, d=0.7, foot=0x8f8a84, h=0.85, top=2.0, col=0xefe9dc):
    """A museum's glass case: a plinth, its back edge of steel, a pane before and what lies in it (small things in calm colours)."""
    l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (-way[1], way[0])); y = H.floor
    l.block(k, 'lit render', 0, w, -d / 2, d / 2, y, y + h, foot, 'b'); l.block(k, 'lit render', 0.05, w - 0.05, -d / 2 + 0.05, d / 2 - 0.05, y + h, y + h + 0.02, col, 'b')
    for a in (0, w - 0.04):
        for b in (-d / 2, d / 2 - 0.04): l.block(k, 'lit render', a, a + 0.04, b, b + 0.04, y + h, y + top, STEEL, 'tb')
    l.block(k, 'lamp', 0, w, -d / 2, d / 2, y + top - 0.05, y + top, 0xfff1d8, '', lit=True); H.lamps.append((u, v, y + top - 0.15, 0.5))
    for n in (l.n, (-l.n[0], -l.n[1])): q = Line(l.p(0, d / 2 * (1 if n is l.n else -1)), l.p(w, d / 2 * (1 if n is l.n else -1)), n); q.sheet(kit('near'), 'clear', 0, w, y + h, y + top - 0.05, 0x5a6f74, 0.0)
    for i in range(int(w / 0.4)):
        p, c = l.p(0.3 + i * 0.4, (rnd.random() - 0.5) * d * 0.4), rnd.choice((0xb98a5e, 0x8c7a68, 0xc9b08a, 0x7f8f93, 0xd8c9a8, 0xa8685a)); r, z = 0.06 + 0.07 * rnd.random(), 0.12 + 0.4 * rnd.random(); f = y + h + 0.02
        k.lathe('lit render', *p, [(r * 0.7, f), (r * 1.1, f + z * 0.5), (r * 0.5, f + z * 0.85), (r * 0.65, f + z)], c, 7, cap=False)
    post(u, v, w / 2, d / 2, y + top, way)


def cutout(k, line, pts, col, o=0.0, t=0.08, part='lit render', back=True):
    """A flat figure on its foot: an outline (s, y over the floor) t thick, seen from both sides."""
    P = Polygon([(s, H.floor + y) for s, y in pts]).buffer(0); q = [(s, y) for s, y in P.exterior.coords[:-1]]
    for g in P.geoms if P.geom_type == 'MultiPolygon' else [P]: sheet(k, part, line, g, col, o + t / 2, size=9); [sheet(k, part, line, g, dim(col, 0.8), o - t / 2, True, 9)] if back else None
    edge(k, part, line, q, o - t / 2, o + t / 2, dim(col, 0.88), into=False, foot=True)
